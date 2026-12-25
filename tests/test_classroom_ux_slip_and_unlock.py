"""Unit and integration tests for Classroom UX Policies 1 & 2.

Policy 1: Capped 1-Slip Retry Fork (typed/non-MCQ Attempt 1 only).
Policy 2: Class-Level Teacher Unlock (separating node access from mastery).
"""

from __future__ import annotations

import uuid
from collections.abc import Generator
from datetime import UTC, datetime
from pathlib import Path
from types import SimpleNamespace

import pytest
from alembic import command as alembic_command
from alembic.config import Config as AlembicConfig
from app.adaptive.perseverance_fsm import advance_perseverance_fsm
from app.api.practice import SLIP_RETRY_BANNER, _is_mcq_question
from app.config import get_settings
from app.core.auth import create_access_token
from app.curriculum.graph import ImmutableCAPSGraph
from app.db.models import (
    ActiveProblemSession,
    AssessmentModalityEnum,
    EvaluationStatusEnum,
    FSMStateEnum,
    FSRSReviewEvent,
    LearnerNodeState,
    NodeStatusEnum,
    Profile,
    utc_now,
)
from app.generators.registry import generate_problem_for_node
from httpx import AsyncClient
from sqlalchemy import create_engine, inspect
from sqlalchemy.ext.asyncio import AsyncSession

EXACT_SLIP_BANNER = (
    "Not quite yet. Did you make a quick slip, or would you like to work through it step by step?"
)


@pytest.fixture(autouse=True)
def _reset_settings_cache() -> Generator[None, None, None]:
    """Ensure cached Settings never leak across tests."""
    get_settings.cache_clear()
    yield
    get_settings.cache_clear()


def _configure_settings(monkeypatch: pytest.MonkeyPatch, **env_vars: str) -> None:
    for key, value in env_vars.items():
        monkeypatch.setenv(key, value)
    get_settings.cache_clear()


def _make_token(user_id: uuid.UUID, role: str, name: str = "User") -> str:
    return create_access_token(
        user_id=user_id,
        email=f"{role}.{str(user_id)[:8]}@harvestschools.org.za",
        role=role,
        display_name=name,
    )


async def _create_unlocked_student(
    db_session: AsyncSession,
    unlocked_node_ids: list[str],
    *,
    display_name: str = "Classroom UX Student",
    enrolled_grade: int = 9,
    cohort_key: str | None = None,
) -> uuid.UUID:
    learner_id = uuid.uuid4()
    db_session.add(
        Profile(
            id=learner_id,
            display_name=display_name,
            enrolled_grade=enrolled_grade,
            total_xp=0,
            placement_completed=True,
            email=f"student.{str(learner_id)[:8]}@harvestschools.org.za",
            role="student",
            cohort_key=cohort_key,
        )
    )
    await db_session.flush()
    for nid in unlocked_node_ids:
        db_session.add(
            LearnerNodeState(
                learner_id=learner_id,
                node_id=nid,
                status=NodeStatusEnum.UNLOCKED.value,
                fsrs_stability=0.0,
                fsrs_difficulty=5.0,
                consecutive_unassisted_passes=0,
            )
        )
    await db_session.commit()
    return learner_id


def _find_seed_for_ui_type(
    node_id: str,
    ui_input_type: str,
    *,
    kps: tuple[int, ...] = (1, 2, 3, 4),
    max_seed: int = 40,
) -> tuple[int, int]:
    stub = SimpleNamespace(id=node_id)
    for kp in kps:
        for seed in range(1, max_seed + 1):
            bundle = generate_problem_for_node(
                stub, cognitive_level=kp, seed=seed, is_placement_mc=False
            )
            if bundle.ui_input_type == ui_input_type:
                return kp, seed
    raise AssertionError(f"Could not find {ui_input_type} for {node_id}")


# ---------------------------------------------------------------------------
# 1. Unit Tests — Policy 1 Helpers & FSM Slip Transitions
# ---------------------------------------------------------------------------


def test_slip_banner_text_and_mcq_detection_helper() -> None:
    """Verify exact spoiler-free banner text and MCQ/chip detection."""
    assert SLIP_RETRY_BANNER == EXACT_SLIP_BANNER

    assert _is_mcq_question("single_select_mcq") is True
    assert _is_mcq_question("multi_select_chips") is True
    assert (
        _is_mcq_question("math_input", AssessmentModalityEnum.CONCEPTUAL_MC.value)
        is True
    )
    assert _is_mcq_question("math_input") is False
    assert _is_mcq_question("multi_line_steps") is False
    assert _is_mcq_question("multi_part_inputs") is False
    assert _is_mcq_question("statement_reason_picker") is False


def test_fsm_slip_retry_correct_and_wrong_transitions(
    caps_graph: ImmutableCAPSGraph,
) -> None:
    """Unit test: FSM slip retry correct completes cleanly; slip retry wrong forces S1_SOCRATIC_RETRY."""
    now = utc_now()
    learner_id = uuid.uuid4()

    # Case A: Slip retry CORRECT -> COMPLETED, used_slip_retry=True, slip_retry_available=False
    node_state_a = LearnerNodeState(
        learner_id=learner_id,
        node_id="gr9_equ_001",
        status=NodeStatusEnum.UNLOCKED.value,
        fsrs_stability=0.0,
        fsrs_difficulty=5.0,
        consecutive_unassisted_passes=2,
    )
    session_a = ActiveProblemSession(
        problem_instance_id=uuid.uuid4(),
        learner_id=learner_id,
        node_id="gr9_equ_001",
        cognitive_level=1,
        fsm_state=FSMStateEnum.S1_SOCRATIC_RETRY.value,
        socratic_step_index=0,
        error_count_in_state=1,
        slip_retry_available=True,
        used_slip_retry=False,
        seed_parameters={"seed": 1},
        canonical_solution_server_only={"canonical_expr_strings": ["x = 4"]},
        required_ast_form="ANY_EQUIVALENT",
    )
    res_ok = advance_perseverance_fsm(
        session=session_a,
        node_state=node_state_a,
        eval_status=EvaluationStatusEnum.CORRECT,
        graph=caps_graph,
        ancestor_states={"gr9_equ_001": node_state_a},
        review_time=now,
        is_slip_retry=True,
    )
    assert res_ok.next_fsm_state == FSMStateEnum.COMPLETED
    assert res_ok.fsrs_rating == 2
    assert res_ok.spawn_sibling_transfer is False
    assert session_a.fsm_state == FSMStateEnum.COMPLETED.value
    assert session_a.slip_retry_available is False
    assert session_a.used_slip_retry is True

    # Case B: Slip retry WRONG -> S1_SOCRATIC_RETRY (no S4 lapse yet, no hint escalation, cap reached)
    node_state_b = LearnerNodeState(
        learner_id=learner_id,
        node_id="gr9_equ_001",
        status=NodeStatusEnum.LOCKED.value,
        fsrs_stability=0.0,
        fsrs_difficulty=5.0,
        consecutive_unassisted_passes=0,
    )
    session_b = ActiveProblemSession(
        problem_instance_id=uuid.uuid4(),
        learner_id=learner_id,
        node_id="gr9_equ_001",
        cognitive_level=1,
        fsm_state=FSMStateEnum.S1_SOCRATIC_RETRY.value,
        socratic_step_index=0,
        error_count_in_state=1,
        slip_retry_available=True,
        used_slip_retry=False,
        seed_parameters={"seed": 2},
        canonical_solution_server_only={"canonical_expr_strings": ["x = 4"]},
        required_ast_form="ANY_EQUIVALENT",
    )
    res_miss = advance_perseverance_fsm(
        session=session_b,
        node_state=node_state_b,
        eval_status=EvaluationStatusEnum.INCORRECT,
        graph=caps_graph,
        ancestor_states={"gr9_equ_001": node_state_b},
        review_time=now,
        is_slip_retry=True,
    )
    assert res_miss.next_fsm_state == FSMStateEnum.S1_SOCRATIC_RETRY
    assert res_miss.spawn_remediation_rep is False
    assert res_miss.fsrs_rating is None
    assert res_miss.socratic_step_index == 0
    assert session_b.fsm_state == FSMStateEnum.S1_SOCRATIC_RETRY.value
    assert session_b.slip_retry_available is False
    assert session_b.used_slip_retry is True
    assert node_state_b.status == NodeStatusEnum.IN_PROGRESS.value


# ---------------------------------------------------------------------------
# 2. Integration Tests — Policy 1: Capped 1-Slip Retry Fork
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_typed_attempt1_wrong_offers_fork_and_slip_retry_correct_logs_telemetry(
    async_client: AsyncClient,
    db_session: AsyncSession,
) -> None:
    """Typed Attempt 1 wrong -> fork offered -> slip retry correct completes cleanly with used_slip_retry=True."""
    learner_id = await _create_unlocked_student(db_session, ["gr9_equ_001"])
    teacher_id = uuid.uuid4()
    db_session.add(
        Profile(
            id=teacher_id,
            display_name="Telemetry Teacher",
            enrolled_grade=9,
            role="teacher",
            email="teacher.slip@harvestschools.org.za",
        )
    )
    await db_session.commit()

    nxt = await async_client.get(
        "/v1/practice/next",
        params={
            "learner_id": str(learner_id),
            "node_id": "gr9_equ_001",
            "cognitive_level": 1,
            "seed": 3,
        },
    )
    assert nxt.status_code == 200
    prob = nxt.json()
    assert prob["ui_input_type"] == "multi_line_steps"

    sess = await db_session.get(ActiveProblemSession, uuid.UUID(prob["problem_instance_id"]))
    assert sess is not None
    final_ans = sess.canonical_solution_server_only["canonical_expr_strings"][-1]

    # Attempt 1: wrong typed answer -> fork state offered
    ev1_id = uuid.uuid4()
    r1 = await async_client.post(
        "/v1/practice/submit",
        json={
            "learner_id": str(learner_id),
            "problem_instance_id": prob["problem_instance_id"],
            "raw_input": "x = 999",
            "response_time_ms": 12_000,
            "event_id": str(ev1_id),
            "client_timestamp": datetime.now(UTC).isoformat(),
        },
    )
    assert r1.status_code == 200
    b1 = r1.json()
    assert b1["evaluation_status"] == EvaluationStatusEnum.INCORRECT.value
    assert b1["retry_fork_active"] is True
    assert b1["slip_retry_available"] is True
    assert b1["used_slip_retry"] is False
    assert b1["slip_retry_banner"] == EXACT_SLIP_BANNER
    assert b1["solution_steps_sa_latex"] is None
    assert final_ans not in (b1["feedback_sa_latex"] or "")

    # Path B: quick slip re-entry of final answer WITHOUT step-by-step form -> CORRECT
    ev2_id = uuid.uuid4()
    r2 = await async_client.post(
        "/v1/practice/submit",
        json={
            "learner_id": str(learner_id),
            "problem_instance_id": prob["problem_instance_id"],
            "raw_input": final_ans,
            "is_slip_retry": True,
            "response_time_ms": 4_000,
            "event_id": str(ev2_id),
            "client_timestamp": datetime.now(UTC).isoformat(),
        },
    )
    assert r2.status_code == 200
    b2 = r2.json()
    assert b2["evaluation_status"] == EvaluationStatusEnum.CORRECT.value
    assert b2["fsm_state"] == FSMStateEnum.COMPLETED.value
    assert b2["retry_fork_active"] is False
    assert b2["slip_retry_available"] is False
    assert b2["used_slip_retry"] is True
    assert b2["slip_retry_banner"] is None
    assert b2["next_problem"] is None

    # Silent telemetry verification in DB
    ev1_row = await db_session.get(FSRSReviewEvent, ev1_id)
    ev2_row = await db_session.get(FSRSReviewEvent, ev2_id)
    assert ev1_row is not None and ev1_row.used_slip_retry is False
    assert ev2_row is not None and ev2_row.used_slip_retry is True

    await db_session.refresh(sess)
    assert sess.used_slip_retry is True
    assert sess.slip_retry_available is False

    # Teacher analytics silently surfaces slip_retries_used telemetry
    teacher_headers = {
        "Authorization": f"Bearer {_make_token(teacher_id, 'teacher', 'Telemetry Teacher')}"
    }
    detail_resp = await async_client.get(
        f"/v1/teacher/learners/{learner_id}",
        headers=teacher_headers,
    )
    assert detail_resp.status_code == 200
    detail = detail_resp.json()
    assert detail["summary"]["slip_retries_used"] == 1
    timeline_by_id = {row["event_id"]: row for row in detail["recent_timeline"]}
    assert timeline_by_id[str(ev1_id)]["used_slip_retry"] is False
    assert timeline_by_id[str(ev2_id)]["used_slip_retry"] is True


@pytest.mark.asyncio
async def test_typed_attempt1_wrong_slip_retry_wrong_forces_s1_and_caps_at_one_slip(
    async_client: AsyncClient,
    db_session: AsyncSession,
) -> None:
    """Typed Attempt 1 wrong -> slip retry wrong -> forced straight into S1_SOCRATIC_RETRY (no second slip)."""
    learner_id = await _create_unlocked_student(db_session, ["gr9_equ_001"])

    nxt = await async_client.get(
        "/v1/practice/next",
        params={
            "learner_id": str(learner_id),
            "node_id": "gr9_equ_001",
            "cognitive_level": 1,
            "seed": 4,
        },
    )
    assert nxt.status_code == 200
    prob = nxt.json()
    sess = await db_session.get(ActiveProblemSession, uuid.UUID(prob["problem_instance_id"]))
    assert sess is not None
    canon_steps = sess.canonical_solution_server_only["canonical_expr_strings"]
    final_ans = canon_steps[-1]

    # 1. Wrong Attempt 1 -> fork offered
    r1 = await async_client.post(
        "/v1/practice/submit",
        json={
            "learner_id": str(learner_id),
            "problem_instance_id": prob["problem_instance_id"],
            "raw_input": "x = 999",
            "event_id": str(uuid.uuid4()),
            "client_timestamp": datetime.now(UTC).isoformat(),
        },
    )
    assert r1.status_code == 200
    b1 = r1.json()
    assert b1["slip_retry_available"] is True
    assert b1["used_slip_retry"] is False
    assert b1["slip_retry_banner"] == EXACT_SLIP_BANNER

    # 2. Slip retry ALSO wrong -> forced straight into S1_SOCRATIC_RETRY with slip_retry_available=False
    ev_slip_wrong = uuid.uuid4()
    r2 = await async_client.post(
        "/v1/practice/submit",
        json={
            "learner_id": str(learner_id),
            "problem_instance_id": prob["problem_instance_id"],
            "raw_input": "x = 888",
            "is_slip_retry": True,
            "event_id": str(ev_slip_wrong),
            "client_timestamp": datetime.now(UTC).isoformat(),
        },
    )
    assert r2.status_code == 200
    b2 = r2.json()
    assert b2["evaluation_status"] == EvaluationStatusEnum.INCORRECT.value
    assert b2["fsm_state"] == FSMStateEnum.S1_SOCRATIC_RETRY.value
    assert b2["retry_fork_active"] is False
    assert b2["slip_retry_available"] is False
    assert b2["used_slip_retry"] is True
    assert b2["slip_retry_banner"] is None
    assert b2["retry_working_prompt"] is not None
    assert b2["next_problem"] is None
    assert b2["solution_steps_sa_latex"] is None
    assert final_ans not in (b2["feedback_sa_latex"] or "")

    ev_slip_row = await db_session.get(FSRSReviewEvent, ev_slip_wrong)
    assert ev_slip_row is not None and ev_slip_row.used_slip_retry is True

    # 3. Attempting a SECOND slip retry with bare final answer MUST be blocked (WORKING_STEPS_REQUIRED)
    ev_second_slip = uuid.uuid4()
    r3 = await async_client.post(
        "/v1/practice/submit",
        json={
            "learner_id": str(learner_id),
            "problem_instance_id": prob["problem_instance_id"],
            "raw_input": final_ans,
            "is_slip_retry": True,
            "event_id": str(ev_second_slip),
            "client_timestamp": datetime.now(UTC).isoformat(),
        },
    )
    assert r3.status_code == 200
    b3 = r3.json()
    assert b3["evaluation_status"] == EvaluationStatusEnum.INCORRECT.value
    assert b3["slip_retry_available"] is False
    assert b3["slip_retry_banner"] is None
    assert "step by step" in b3["feedback_sa_latex"].lower()

    ev3_row = await db_session.get(FSRSReviewEvent, ev_second_slip)
    assert ev3_row is not None and ev3_row.used_slip_retry is False

    # 4. Submitting full multi-line working steps in S2_SOCRATIC_GUIDED succeeds
    r4 = await async_client.post(
        "/v1/practice/submit",
        json={
            "learner_id": str(learner_id),
            "problem_instance_id": prob["problem_instance_id"],
            "raw_input": "\n".join(canon_steps),
            "event_id": str(uuid.uuid4()),
            "client_timestamp": datetime.now(UTC).isoformat(),
        },
    )
    assert r4.status_code == 200
    assert r4.json()["evaluation_status"] == EvaluationStatusEnum.CORRECT.value


@pytest.mark.asyncio
async def test_typed_attempt1_wrong_path_a_retry_choice_enters_s1_and_disables_slip(
    async_client: AsyncClient,
    db_session: AsyncSession,
) -> None:
    """Path A (Primary — step by step) clears slip availability and enforces working steps."""
    learner_id = await _create_unlocked_student(db_session, ["gr9_equ_001"])

    nxt = await async_client.get(
        "/v1/practice/next",
        params={
            "learner_id": str(learner_id),
            "node_id": "gr9_equ_001",
            "cognitive_level": 1,
            "seed": 5,
        },
    )
    assert nxt.status_code == 200
    prob = nxt.json()
    sess = await db_session.get(ActiveProblemSession, uuid.UUID(prob["problem_instance_id"]))
    assert sess is not None
    final_ans = sess.canonical_solution_server_only["canonical_expr_strings"][-1]

    # Wrong Attempt 1 -> fork offered
    r1 = await async_client.post(
        "/v1/practice/submit",
        json={
            "learner_id": str(learner_id),
            "problem_instance_id": prob["problem_instance_id"],
            "raw_input": "x = 777",
            "event_id": str(uuid.uuid4()),
            "client_timestamp": datetime.now(UTC).isoformat(),
        },
    )
    assert r1.status_code == 200
    assert r1.json()["slip_retry_available"] is True

    # Learner selects Path A ("step_by_step")
    choice_resp = await async_client.post(
        "/v1/practice/retry-choice",
        json={
            "learner_id": str(learner_id),
            "problem_instance_id": prob["problem_instance_id"],
            "choice": "step_by_step",
        },
    )
    assert choice_resp.status_code == 200
    choice_body = choice_resp.json()
    assert choice_body["fsm_state"] == FSMStateEnum.S1_SOCRATIC_RETRY.value
    assert choice_body["retry_fork_active"] is False
    assert choice_body["slip_retry_available"] is False
    assert choice_body["used_slip_retry"] is False
    assert choice_body["slip_retry_banner"] is None
    assert choice_body["retry_working_prompt"] is not None

    # Trying to submit bare answer with is_slip_retry=True after Path A is rejected
    r_denied = await async_client.post(
        "/v1/practice/submit",
        json={
            "learner_id": str(learner_id),
            "problem_instance_id": prob["problem_instance_id"],
            "raw_input": final_ans,
            "is_slip_retry": True,
            "event_id": str(uuid.uuid4()),
            "client_timestamp": datetime.now(UTC).isoformat(),
        },
    )
    assert r_denied.status_code == 200
    assert r_denied.json()["evaluation_status"] == EvaluationStatusEnum.INCORRECT.value
    assert "step by step" in r_denied.json()["feedback_sa_latex"].lower()


@pytest.mark.asyncio
async def test_slip_retry_enforces_sa_decimal_comma_and_no_raw_input_echo(
    async_client: AsyncClient,
    db_session: AsyncSession,
) -> None:
    """Slip retry preserves strict SA decimal-comma rejection and zero raw input echo."""
    learner_id = await _create_unlocked_student(db_session, ["gr9_pat_001"])

    nxt = await async_client.get(
        "/v1/practice/next",
        params={
            "learner_id": str(learner_id),
            "node_id": "gr9_pat_001",
            "cognitive_level": 1,
            "seed": 1,
        },
    )
    assert nxt.status_code == 200
    prob = nxt.json()
    sess = await db_session.get(ActiveProblemSession, uuid.UUID(prob["problem_instance_id"]))
    assert sess is not None
    canonical = sess.canonical_solution_server_only["canonical_expr_strings"][0]

    # Wrong Attempt 1 -> fork offered
    r1 = await async_client.post(
        "/v1/practice/submit",
        json={
            "learner_id": str(learner_id),
            "problem_instance_id": prob["problem_instance_id"],
            "raw_input": "999999",
            "event_id": str(uuid.uuid4()),
            "client_timestamp": datetime.now(UTC).isoformat(),
        },
    )
    assert r1.status_code == 200
    assert r1.json()["slip_retry_available"] is True

    # Slip retry with Anglo decimal point -> FORMAT_INTERCEPT, calm decimal comma reminder, zero penalty
    r_dot = await async_client.post(
        "/v1/practice/submit",
        json={
            "learner_id": str(learner_id),
            "problem_instance_id": prob["problem_instance_id"],
            "raw_input": f"{canonical}.0",
            "is_slip_retry": True,
            "event_id": str(uuid.uuid4()),
            "client_timestamp": datetime.now(UTC).isoformat(),
        },
    )
    assert r_dot.status_code == 200
    b_dot = r_dot.json()
    assert b_dot["evaluation_status"] == EvaluationStatusEnum.FORMAT_INTERCEPT.value
    assert "decimal comma" in b_dot["feedback_sa_latex"].lower()
    assert b_dot["counted_for_mastery"] is False
    assert b_dot["slip_retry_available"] is True
    assert b_dot["used_slip_retry"] is False

    # Slip retry with off-grade probe -> calm CAPS message, zero raw input echo, transitions to S1
    r_probe = await async_client.post(
        "/v1/practice/submit",
        json={
            "learner_id": str(learner_id),
            "problem_instance_id": prob["problem_instance_id"],
            "raw_input": "Use the discriminant b^2 - 4ac",
            "is_slip_retry": True,
            "event_id": str(uuid.uuid4()),
            "client_timestamp": datetime.now(UTC).isoformat(),
        },
    )
    assert r_probe.status_code == 200
    b_probe = r_probe.json()
    assert b_probe["evaluation_status"] == EvaluationStatusEnum.INCORRECT.value
    assert b_probe["fsm_state"] == FSMStateEnum.S1_SOCRATIC_RETRY.value
    assert b_probe["slip_retry_available"] is False
    assert b_probe["used_slip_retry"] is True
    fb_low = b_probe["feedback_sa_latex"].lower()
    assert "discriminant" not in fb_low
    assert "b^2 - 4ac" not in fb_low
    assert "grade 9" in fb_low


@pytest.mark.asyncio
async def test_mcq_and_chips_attempt1_wrong_always_disable_slip_retry(
    async_client: AsyncClient,
    db_session: AsyncSession,
) -> None:
    """MCQ (single_select_mcq and multi_select_chips) Attempt 1 wrong ALWAYS returns slip_retry_available=False."""
    learner_id = await _create_unlocked_student(db_session, ["gr9_pat_001", "gr9_num_001"])

    # A. single_select_mcq (gr9_pat_001 KP 2 seed 2)
    nxt_mcq = await async_client.get(
        "/v1/practice/next",
        params={
            "learner_id": str(learner_id),
            "node_id": "gr9_pat_001",
            "cognitive_level": 2,
            "seed": 2,
        },
    )
    assert nxt_mcq.status_code == 200
    mcq_prob = nxt_mcq.json()
    assert mcq_prob["ui_input_type"] == "single_select_mcq"

    mcq_sess = await db_session.get(
        ActiveProblemSession, uuid.UUID(mcq_prob["problem_instance_id"])
    )
    assert mcq_sess is not None
    correct_opt = str(mcq_sess.canonical_solution_server_only["correct_option_id"]).upper()
    wrong_opt = next(
        opt["option_id"]
        for opt in mcq_prob["mc_options"]
        if str(opt["option_id"]).upper() != correct_opt
    )

    r_mcq1 = await async_client.post(
        "/v1/practice/submit",
        json={
            "learner_id": str(learner_id),
            "problem_instance_id": mcq_prob["problem_instance_id"],
            "raw_input": wrong_opt,
            "event_id": str(uuid.uuid4()),
            "client_timestamp": datetime.now(UTC).isoformat(),
        },
    )
    assert r_mcq1.status_code == 200
    b_mcq1 = r_mcq1.json()
    assert b_mcq1["evaluation_status"] == EvaluationStatusEnum.INCORRECT.value
    assert b_mcq1["fsm_state"] == FSMStateEnum.S1_SOCRATIC_RETRY.value
    assert b_mcq1["retry_fork_active"] is False
    assert b_mcq1["slip_retry_available"] is False
    assert b_mcq1["used_slip_retry"] is False
    assert b_mcq1["slip_retry_banner"] is None

    # Forcing is_slip_retry=True on MCQ Attempt 2 must never activate slip retry
    ev_mcq2 = uuid.uuid4()
    r_mcq2 = await async_client.post(
        "/v1/practice/submit",
        json={
            "learner_id": str(learner_id),
            "problem_instance_id": mcq_prob["problem_instance_id"],
            "raw_input": wrong_opt,
            "is_slip_retry": True,
            "event_id": str(ev_mcq2),
            "client_timestamp": datetime.now(UTC).isoformat(),
        },
    )
    assert r_mcq2.status_code == 200
    b_mcq2 = r_mcq2.json()
    assert b_mcq2["slip_retry_available"] is False
    assert b_mcq2["used_slip_retry"] is False
    assert b_mcq2["slip_retry_banner"] is None
    ev_mcq2_row = await db_session.get(FSRSReviewEvent, ev_mcq2)
    assert ev_mcq2_row is not None and ev_mcq2_row.used_slip_retry is False

    # B. multi_select_chips (gr9_num_001)
    chips_kp, chips_seed = _find_seed_for_ui_type("gr9_num_001", "multi_select_chips")
    nxt_chips = await async_client.get(
        "/v1/practice/next",
        params={
            "learner_id": str(learner_id),
            "node_id": "gr9_num_001",
            "cognitive_level": chips_kp,
            "seed": chips_seed,
        },
    )
    assert nxt_chips.status_code == 200
    chips_prob = nxt_chips.json()
    assert chips_prob["ui_input_type"] == "multi_select_chips"

    chips_sess = await db_session.get(
        ActiveProblemSession, uuid.UUID(chips_prob["problem_instance_id"])
    )
    assert chips_sess is not None
    chips_canon = set(chips_sess.canonical_solution_server_only["canonical_expr_strings"])
    wrong_chip = "Undefined" if "Undefined" not in chips_canon else "N"

    r_chips = await async_client.post(
        "/v1/practice/submit",
        json={
            "learner_id": str(learner_id),
            "problem_instance_id": chips_prob["problem_instance_id"],
            "raw_input": wrong_chip,
            "event_id": str(uuid.uuid4()),
            "client_timestamp": datetime.now(UTC).isoformat(),
        },
    )
    assert r_chips.status_code == 200
    b_chips = r_chips.json()
    assert b_chips["evaluation_status"] == EvaluationStatusEnum.INCORRECT.value
    assert b_chips["slip_retry_available"] is False
    assert b_chips["retry_fork_active"] is False
    assert b_chips["used_slip_retry"] is False
    assert b_chips["slip_retry_banner"] is None


# ---------------------------------------------------------------------------
# 3. Integration Tests — Policy 2: Class-Level Teacher Unlock
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_class_unlock_endpoints_enforce_teacher_role_and_404(
    async_client: AsyncClient,
) -> None:
    """Class unlock endpoints require teacher/admin role (401/403) and validate node existence (404)."""
    student_headers = {
        "Authorization": f"Bearer {_make_token(uuid.uuid4(), 'student', 'Learner')}"
    }
    teacher_headers = {
        "Authorization": f"Bearer {_make_token(uuid.uuid4(), 'teacher', 'Teacher')}"
    }

    for method, url, body in [
        ("GET", "/v1/teacher/class-unlocks", None),
        ("PUT", "/v1/teacher/class-unlocks/gr9_pat_002", {"unlocked": True, "grade": 9}),
    ]:
        r_unauth = await async_client.request(method, url, json=body)
        assert r_unauth.status_code == 401
        r_student = await async_client.request(
            method, url, headers=student_headers, json=body
        )
        assert r_student.status_code == 403

    r_missing = await async_client.put(
        "/v1/teacher/class-unlocks/nonexistent_node_999",
        headers=teacher_headers,
        json={"unlocked": True, "grade": 9},
    )
    assert r_missing.status_code == 404


@pytest.mark.asyncio
async def test_teacher_class_unlock_grants_access_preserves_in_progress_prereqs_and_isolates_god_mode(
    async_client: AsyncClient,
    db_session: AsyncSession,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Teacher class unlock grants node access while leaving prerequisites visibly IN_PROGRESS and Teacher God Mode isolated."""
    _configure_settings(
        monkeypatch,
        REQUIRE_AUTH="true",
        ENABLE_INSPECTOR_ENDPOINTS="false",
    )

    teacher_id = uuid.uuid4()
    student_a_id = uuid.uuid4()
    student_b_id = uuid.uuid4()

    db_session.add_all(
        [
            Profile(
                id=teacher_id,
                display_name="Ms Dlamini",
                enrolled_grade=9,
                role="teacher",
                email="ms.dlamini@harvestschools.org.za",
            ),
            Profile(
                id=student_a_id,
                display_name="Sipho Khumalo",
                enrolled_grade=9,
                role="student",
                email="sipho@harvestschools.org.za",
            ),
            Profile(
                id=student_b_id,
                display_name="Naledi Mokoena",
                enrolled_grade=9,
                role="student",
                email="naledi@harvestschools.org.za",
            ),
        ]
    )
    await db_session.flush()

    # Prerequisite gr9_pat_001 is IN_PROGRESS (unmastered) for Student A; gr9_pat_002 & gr9_pat_003 are LOCKED
    db_session.add_all(
        [
            LearnerNodeState(
                learner_id=student_a_id,
                node_id="gr9_pat_001",
                status=NodeStatusEnum.IN_PROGRESS.value,
                consecutive_unassisted_passes=1,
            ),
            LearnerNodeState(
                learner_id=student_a_id,
                node_id="gr9_pat_002",
                status=NodeStatusEnum.LOCKED.value,
            ),
            LearnerNodeState(
                learner_id=student_a_id,
                node_id="gr9_pat_003",
                status=NodeStatusEnum.LOCKED.value,
            ),
            LearnerNodeState(
                learner_id=student_b_id,
                node_id="gr9_pat_001",
                status=NodeStatusEnum.IN_PROGRESS.value,
            ),
            LearnerNodeState(
                learner_id=student_b_id,
                node_id="gr9_pat_002",
                status=NodeStatusEnum.LOCKED.value,
            ),
        ]
    )
    await db_session.commit()

    teacher_headers = {
        "Authorization": f"Bearer {_make_token(teacher_id, 'teacher', 'Ms Dlamini')}"
    }
    student_a_headers = {
        "Authorization": f"Bearer {_make_token(student_a_id, 'student', 'Sipho Khumalo')}"
    }
    student_b_headers = {
        "Authorization": f"Bearer {_make_token(student_b_id, 'student', 'Naledi Mokoena')}"
    }

    # 1. Before class unlock: Student A is strictly 403-blocked on gr9_pat_002
    blocked_before = await async_client.get(
        "/v1/practice/next",
        headers=student_a_headers,
        params={
            "learner_id": str(student_a_id),
            "node_id": "gr9_pat_002",
            "cognitive_level": 1,
            "seed": 1,
        },
    )
    assert blocked_before.status_code == 403

    # 2. Teacher toggles "Unlock for Class" on gr9_pat_002 for Grade 9
    unlock_resp = await async_client.put(
        "/v1/teacher/class-unlocks/gr9_pat_002",
        headers=teacher_headers,
        json={"unlocked": True, "grade": 9},
    )
    assert unlock_resp.status_code == 200
    unlock_body = unlock_resp.json()
    assert unlock_body["node_id"] == "gr9_pat_002"
    assert unlock_body["grade"] == 9
    assert unlock_body["cohort_key"] == "default"
    assert unlock_body["teacher_unlocked"] is True

    list_resp = await async_client.get(
        "/v1/teacher/class-unlocks",
        headers=teacher_headers,
        params={"grade": 9},
    )
    assert list_resp.status_code == 200
    assert "gr9_pat_002" in list_resp.json()["unlocked_node_ids"]

    # 3. Prerequisite mastery records in DB are NEVER mutated
    prereq_state = await db_session.get(LearnerNodeState, (student_a_id, "gr9_pat_001"))
    assert prereq_state is not None
    assert prereq_state.status == NodeStatusEnum.IN_PROGRESS.value

    # 4. Learner curriculum/frontier exposes teacher_unlocked + has_incomplete_prerequisites
    frontier_resp = await async_client.get(
        "/v1/curriculum/frontier",
        headers=student_a_headers,
        params={"learner_id": str(student_a_id)},
    )
    assert frontier_resp.status_code == 200
    frontier_by_id = {n["node_id"]: n for n in frontier_resp.json()["nodes"]}
    assert frontier_by_id["gr9_pat_001"]["status"] == NodeStatusEnum.IN_PROGRESS.value
    assert frontier_by_id["gr9_pat_001"]["teacher_unlocked"] is False
    assert frontier_by_id["gr9_pat_002"]["status"] == NodeStatusEnum.UNLOCKED.value
    assert frontier_by_id["gr9_pat_002"]["teacher_unlocked"] is True
    assert frontier_by_id["gr9_pat_002"]["has_incomplete_prerequisites"] is True
    assert "gr9_pat_001" in frontier_by_id["gr9_pat_002"]["incomplete_prerequisite_ids"]
    assert frontier_by_id["gr9_pat_003"]["status"] == NodeStatusEnum.LOCKED.value
    assert frontier_by_id["gr9_pat_003"]["teacher_unlocked"] is False

    # 5. Learner dashboard exposes same metadata and keeps gr9_pat_001 IN_PROGRESS
    dash_resp = await async_client.get(
        "/v1/practice/dashboard",
        headers=student_a_headers,
        params={"learner_id": str(student_a_id)},
    )
    assert dash_resp.status_code == 200
    cards_by_id = {c["node_id"]: c for c in dash_resp.json()["lessons"]}
    assert cards_by_id["gr9_pat_001"]["status"] == NodeStatusEnum.IN_PROGRESS.value
    assert cards_by_id["gr9_pat_001"]["teacher_unlocked"] is False
    assert cards_by_id["gr9_pat_002"]["status"] == NodeStatusEnum.UNLOCKED.value
    assert cards_by_id["gr9_pat_002"]["teacher_unlocked"] is True
    assert cards_by_id["gr9_pat_002"]["has_incomplete_prerequisites"] is True
    assert "gr9_pat_001" in cards_by_id["gr9_pat_002"]["incomplete_prerequisite_ids"]
    assert cards_by_id["gr9_pat_002"]["prerequisites"][0]["is_mastered"] is False

    # 6. Server-side session start honours teacher_unlocked WITHOUT Teacher God Mode
    started = await async_client.get(
        "/v1/practice/next",
        headers=student_a_headers,
        params={
            "learner_id": str(student_a_id),
            "node_id": "gr9_pat_002",
            "cognitive_level": 1,
            "seed": 1,
        },
    )
    assert started.status_code == 200
    started_body = started.json()
    assert started_body["node_id"] == "gr9_pat_002"
    assert started_body["problem_instance_id"] is not None
    assert started_body["teacher_unlocked"] is True
    assert started_body["has_incomplete_prerequisites"] is True
    assert "gr9_pat_001" in started_body["incomplete_prerequisite_ids"]

    # Student A can submit on the teacher-unlocked node
    sub_resp = await async_client.post(
        "/v1/practice/submit",
        headers=student_a_headers,
        json={
            "learner_id": str(student_a_id),
            "problem_instance_id": started_body["problem_instance_id"],
            "raw_input": "999999",
            "event_id": str(uuid.uuid4()),
            "client_timestamp": datetime.now(UTC).isoformat(),
        },
    )
    assert sub_resp.status_code == 200

    # Prerequisite gr9_pat_001 is STILL IN_PROGRESS
    await db_session.refresh(prereq_state)
    assert prereq_state.status == NodeStatusEnum.IN_PROGRESS.value

    # 7. Teacher God Mode isolation: student stays blocked on other locked nodes, FET ceiling, and God Mode endpoints
    blocked_other = await async_client.get(
        "/v1/practice/next",
        headers=student_a_headers,
        params={
            "learner_id": str(student_a_id),
            "node_id": "gr9_pat_003",
            "cognitive_level": 1,
            "seed": 1,
        },
    )
    assert blocked_other.status_code == 403

    blocked_god_ans = await async_client.get(
        "/v1/teacher/god-mode/answer",
        headers=student_a_headers,
        params={"problem_instance_id": started_body["problem_instance_id"]},
    )
    assert blocked_god_ans.status_code == 403

    blocked_god_reset = await async_client.post(
        "/v1/teacher/god-mode/reset-self",
        headers=student_a_headers,
    )
    assert blocked_god_reset.status_code == 403

    # 8. Teacher mastery matrix reflects teacher_unlocked on gr9_pat_002 while keeping gr9_pat_001 in_progress
    mastery_resp = await async_client.get(
        "/v1/teacher/mastery",
        headers=teacher_headers,
        params={"grade": 9},
    )
    assert mastery_resp.status_code == 200
    mastery_data = mastery_resp.json()
    node_meta_by_id = {n["node_id"]: n for n in mastery_data["nodes"]}
    assert node_meta_by_id["gr9_pat_002"]["teacher_unlocked"] is True
    assert node_meta_by_id["gr9_pat_001"]["teacher_unlocked"] is False
    matrix_by_learner = {row["learner_id"]: row for row in mastery_data["matrix"]}
    assert matrix_by_learner[str(student_a_id)]["cells"]["gr9_pat_001"] == "in_progress"

    # 9. Even if Student A masters teacher-unlocked gr9_pat_002, dashboard MUST NOT auto-master gr9_pat_001
    pat2_state = await db_session.get(LearnerNodeState, (student_a_id, "gr9_pat_002"))
    assert pat2_state is not None
    pat2_state.status = NodeStatusEnum.MASTERED.value
    await db_session.commit()

    dash_after_master = await async_client.get(
        "/v1/practice/dashboard",
        headers=student_a_headers,
        params={"learner_id": str(student_a_id)},
    )
    assert dash_after_master.status_code == 200
    cards_after = {c["node_id"]: c for c in dash_after_master.json()["lessons"]}
    assert cards_after["gr9_pat_001"]["status"] == NodeStatusEnum.IN_PROGRESS.value
    assert cards_after["gr9_pat_002"]["has_incomplete_prerequisites"] is True

    # 10. Re-locking revokes class access cleanly for unstarted Student B
    relock_resp = await async_client.put(
        "/v1/teacher/class-unlocks/gr9_pat_002",
        headers=teacher_headers,
        json={"unlocked": False, "grade": 9},
    )
    assert relock_resp.status_code == 200
    assert relock_resp.json()["teacher_unlocked"] is False

    blocked_b = await async_client.get(
        "/v1/practice/next",
        headers=student_b_headers,
        params={
            "learner_id": str(student_b_id),
            "node_id": "gr9_pat_002",
            "cognitive_level": 1,
            "seed": 1,
        },
    )
    assert blocked_b.status_code == 403


@pytest.mark.asyncio
async def test_class_unlock_scopes_by_cohort_key(
    async_client: AsyncClient,
    db_session: AsyncSession,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Unlocking a node for cohort '9A' grants access to 9A students while keeping '9B' students blocked."""
    _configure_settings(
        monkeypatch,
        REQUIRE_AUTH="true",
        ENABLE_INSPECTOR_ENDPOINTS="false",
    )

    teacher_id = uuid.uuid4()
    db_session.add(
        Profile(
            id=teacher_id,
            display_name="Mr Botha",
            enrolled_grade=9,
            role="teacher",
            email="mr.botha@harvestschools.org.za",
        )
    )
    await db_session.commit()

    student_9a = await _create_unlocked_student(
        db_session, ["gr9_pat_001"], display_name="Learner 9A", cohort_key="9A"
    )
    student_9b = await _create_unlocked_student(
        db_session, ["gr9_pat_001"], display_name="Learner 9B", cohort_key="9B"
    )

    teacher_headers = {
        "Authorization": f"Bearer {_make_token(teacher_id, 'teacher', 'Mr Botha')}"
    }
    headers_9a = {
        "Authorization": f"Bearer {_make_token(student_9a, 'student', 'Learner 9A')}"
    }
    headers_9b = {
        "Authorization": f"Bearer {_make_token(student_9b, 'student', 'Learner 9B')}"
    }

    r_unlock = await async_client.put(
        "/v1/teacher/class-unlocks/gr9_pat_002",
        headers=teacher_headers,
        json={"unlocked": True, "grade": 9, "cohort_key": "9A"},
    )
    assert r_unlock.status_code == 200
    assert r_unlock.json()["cohort_key"] == "9A"

    ok_9a = await async_client.get(
        "/v1/practice/next",
        headers=headers_9a,
        params={
            "learner_id": str(student_9a),
            "node_id": "gr9_pat_002",
            "cognitive_level": 1,
            "seed": 1,
        },
    )
    assert ok_9a.status_code == 200
    assert ok_9a.json()["teacher_unlocked"] is True

    blocked_9b = await async_client.get(
        "/v1/practice/next",
        headers=headers_9b,
        params={
            "learner_id": str(student_9b),
            "node_id": "gr9_pat_002",
            "cognitive_level": 1,
            "seed": 1,
        },
    )
    assert blocked_9b.status_code == 403


# ---------------------------------------------------------------------------
# 4. Migration Verification — Alembic 003 Upgrade & Downgrade
# ---------------------------------------------------------------------------


def test_alembic_003_upgrade_and_downgrade_roundtrip(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Verify Alembic migration 003 upgrades from 001 -> 003, downgrades cleanly to 002, and re-upgrades."""
    db_file = tmp_path / "alembic_003_test.db"
    async_db_url = f"sqlite+aiosqlite:///{db_file.as_posix()}"
    sync_db_url = f"sqlite:///{db_file.as_posix()}"
    monkeypatch.setenv("DATABASE_URL", async_db_url)
    get_settings.cache_clear()

    repo_root = Path(__file__).resolve().parent.parent
    cfg = AlembicConfig(str(repo_root / "alembic.ini"))
    cfg.attributes["configure_logger"] = False
    cfg.set_main_option("script_location", str(repo_root / "alembic"))
    cfg.set_main_option("sqlalchemy.url", async_db_url)

    alembic_command.upgrade(cfg, "head")
    engine = create_engine(sync_db_url)
    try:
        insp = inspect(engine)
        assert "class_node_unlocks" in set(insp.get_table_names())
        assert "cohort_key" in {c["name"] for c in insp.get_columns("profiles")}
        sess_cols = {c["name"] for c in insp.get_columns("active_problem_sessions")}
        assert {"slip_retry_available", "used_slip_retry"}.issubset(sess_cols)
        ev_cols = {c["name"] for c in insp.get_columns("fsrs_review_events")}
        assert "used_slip_retry" in ev_cols
    finally:
        engine.dispose()

    alembic_command.downgrade(cfg, "002_pre_beta_hardening")
    engine = create_engine(sync_db_url)
    try:
        insp = inspect(engine)
        assert "class_node_unlocks" not in set(insp.get_table_names())
        assert "cohort_key" not in {c["name"] for c in insp.get_columns("profiles")}
        sess_cols = {c["name"] for c in insp.get_columns("active_problem_sessions")}
        assert "slip_retry_available" not in sess_cols
        assert "used_slip_retry" not in sess_cols
        ev_cols = {c["name"] for c in insp.get_columns("fsrs_review_events")}
        assert "used_slip_retry" not in ev_cols
    finally:
        engine.dispose()

    alembic_command.upgrade(cfg, "head")
    engine = create_engine(sync_db_url)
    try:
        insp = inspect(engine)
        assert "class_node_unlocks" in set(insp.get_table_names())
    finally:
        engine.dispose()
