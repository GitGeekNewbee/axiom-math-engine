"""Unit and integration tests for Classroom UX Policies 1 & 2.

Policy 1: Capped 1-Slip Retry Fork (typed/non-MCQ Attempt 1 only).
Policy 2: Class-Level Teacher Unlock (separating node access from mastery).
"""

from __future__ import annotations

import json
import re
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
    assert (
        _is_mcq_question(
            "statement_reason_picker", AssessmentModalityEnum.CONCEPTUAL_MC.value
        )
        is False
    )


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
    assert b1["fsm_state"] == FSMStateEnum.S0_ACTIVE.value
    assert b1["retry_fork_active"] is True
    assert b1["slip_retry_available"] is True
    assert b1["used_slip_retry"] is False
    assert b1["slip_retry_banner"] == EXACT_SLIP_BANNER
    assert b1["retry_working_prompt"] is None
    assert b1["next_problem"] is None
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
    assert b1["fsm_state"] == FSMStateEnum.S0_ACTIVE.value
    assert b1["retry_fork_active"] is True
    assert b1["slip_retry_available"] is True
    assert b1["used_slip_retry"] is False
    assert b1["slip_retry_banner"] == EXACT_SLIP_BANNER
    assert b1["retry_working_prompt"] is None
    assert b1["next_problem"] is None
    assert b1["solution_steps_sa_latex"] is None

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
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Class unlock endpoints require teacher/admin role (401/403) when auth is enabled and validate node existence (404)."""
    _configure_settings(monkeypatch, REQUIRE_AUTH="true")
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


# ---------------------------------------------------------------------------
# 5. Explicit gr9_equ_001 Regressions (multi_line_steps, Traps, & L1 Builder)
# ---------------------------------------------------------------------------


def _build_bare_correct_input(node_id: str, sol_data: dict) -> str:
    """Build a paper-first bare final answer for any compiled Grade 9 node session."""
    ui = str(sol_data.get("ui_input_type") or "math_input")
    canon = [str(x) for x in (sol_data.get("canonical_expr_strings") or [])]
    if ui == "single_select_mcq":
        return str(sol_data.get("correct_option_id") or (canon[0] if canon else "A"))
    if ui == "multi_select_chips":
        return "; ".join(canon)
    if ui == "multi_line_steps":
        if node_id == "gr9_equ_003" and len(canon) >= 2:
            # Domain restriction on Line 1 + bare final answer on Line 2 (zero intermediate steps)
            return f"{canon[0]}\n{canon[-1]}"
        return canon[-1]
    if ui == "multi_part_inputs":
        if node_id == "gr9_equ_005" and len(canon) >= 3:
            # Part 1 equation + Part 2 bare final value of x (no intermediate steps) + Part 3..N context
            part2_bare = canon[1].splitlines()[-1].strip()
            return "; ".join([canon[0], part2_bare, *canon[2:]])
        return "; ".join(canon)
    if ui == "statement_reason_picker":
        return canon[0]
    if ui == "two_box_bounds":
        return "; ".join(canon)
    return "; ".join(canon)


def _build_typed_wrong_input(
    node_id: str,
    sol_data: dict,
    *,
    required_ast_form: str | None = None,
    variant: int = 0,
) -> str:
    """Build a syntactically valid WRONG input (triggering INCORRECT, never FORMAT_INTERCEPT)."""
    ui = str(sol_data.get("ui_input_type") or "math_input")
    grading_mode = str(sol_data.get("grading_mode") or "symbolic_exact")
    canon = [str(x) for x in (sol_data.get("canonical_expr_strings") or [])]
    val = 999991 if variant == 0 else 888883

    if ui == "two_box_bounds":
        lo = 95 if variant == 0 else 87
        return f"{lo}; {lo + 1}"
    if ui == "statement_reason_picker":
        c0 = canon[0] if canon else ""
        if c0.strip().startswith("["):
            rows = json.loads(c0)
            bad_rows = [
                {
                    "row_id": str(r.get("row_id") or f"r{i}"),
                    "statement": f"{val}°",
                    "reason": "Given",
                }
                for i, r in enumerate(rows, start=1)
            ]
            return json.dumps(bad_rows, ensure_ascii=False)
        return f"{val}° | Given"
    if ui == "multi_part_inputs":
        if node_id == "gr9_equ_005" and len(canon) >= 3:
            tail = [str(val)] * (len(canon) - 2)
            return "; ".join([f"2x + 1 = {val}", f"x = {val}", *tail])
        return "; ".join([str(val)] * max(1, len(canon)))
    if ui == "multi_line_steps":
        if node_id == "gr9_equ_004":
            return f"x = {val} or x = {-val}"
        if node_id == "gr9_equ_003":
            return f"x != {val}\nx = {val}"
        if node_id in {"gr9_equ_001", "gr9_equ_002"}:
            return f"x = {val}"
        return str(val)
    if grading_mode == "ratio_exact":
        return "97:99" if variant == 0 else "83:89"
    if required_ast_form == "SCIENTIFIC_NOTATION":
        return "9,7 * 10^9" if variant == 0 else "8,3 * 10^9"
    if len(canon) > 1:
        return "; ".join([str(val)] * len(canon))
    return str(val)


def _extract_spoiler_target(node_id: str, sol_data: dict) -> str | None:
    """Return a clean final-answer snippet (e.g. 'x = 6') to check for Attempt-1 spoiler leaks."""
    ui = str(sol_data.get("ui_input_type") or "math_input")
    canon = [str(x) for x in (sol_data.get("canonical_expr_strings") or [])]
    if not canon:
        return None
    if ui == "multi_line_steps" and node_id in {"gr9_equ_001", "gr9_equ_002", "gr9_equ_003"}:
        return canon[-1].strip()
    return None


@pytest.mark.asyncio
async def test_gr9_equ_001_paper_first_bare_formats_attempt1_and_slip_retry(
    async_client: AsyncClient,
    db_session: AsyncSession,
) -> None:
    """gr9_equ_001 (multi_line_steps, L1 & standard): bare 'x = k', 'x=k', and 'k' grade CORRECT on Attempt 1, S4 L1, and 1-slip retry."""
    learner_id = await _create_unlocked_student(db_session, ["gr9_equ_001"])

    for kp, seed, fmt_style in [
        (1, 10, "spaced"),
        (1, 11, "compact"),
        (1, 12, "bare_number"),
        (2, 13, "spaced"),
        (2, 14, "bare_number"),
    ]:
        nxt = await async_client.get(
            "/v1/practice/next",
            params={
                "learner_id": str(learner_id),
                "node_id": "gr9_equ_001",
                "cognitive_level": kp,
                "seed": seed,
            },
        )
        assert nxt.status_code == 200
        prob = nxt.json()
        assert prob["ui_input_type"] == "multi_line_steps"
        assert prob["allow_direct_final_answer"] is True

        sess = await db_session.get(
            ActiveProblemSession, uuid.UUID(prob["problem_instance_id"])
        )
        assert sess is not None
        final_eq = sess.canonical_solution_server_only["canonical_expr_strings"][-1]
        val_only = final_eq.split("=")[-1].strip()
        if fmt_style == "spaced":
            bare_ans = f"x = {val_only}"
        elif fmt_style == "compact":
            bare_ans = f"x={val_only}"
        else:
            bare_ans = val_only

        # Attempt 1 (S0_ACTIVE) bare final answer -> CORRECT immediately
        r_ok = await async_client.post(
            "/v1/practice/submit",
            json={
                "learner_id": str(learner_id),
                "problem_instance_id": prob["problem_instance_id"],
                "raw_input": bare_ans,
                "event_id": str(uuid.uuid4()),
                "client_timestamp": datetime.now(UTC).isoformat(),
            },
        )
        assert r_ok.status_code == 200
        b_ok = r_ok.json()
        assert b_ok["evaluation_status"] == EvaluationStatusEnum.CORRECT.value, (
            f"gr9_equ_001 KP{kp} seed={seed} bare '{bare_ans}' rejected: {b_ok['feedback_sa_latex']}"
        )
        assert "intermediate" not in b_ok["feedback_sa_latex"].lower()

    # Verify 1-slip retry via both is_slip_retry=True and retry_mode='slip_retry' with bare numeric value
    for seed, slip_payload in [
        (20, {"is_slip_retry": True}),
        (21, {"retry_mode": "slip_retry"}),
    ]:
        nxt = await async_client.get(
            "/v1/practice/next",
            params={
                "learner_id": str(learner_id),
                "node_id": "gr9_equ_001",
                "cognitive_level": 1,
                "seed": seed,
            },
        )
        assert nxt.status_code == 200
        prob = nxt.json()
        sess = await db_session.get(
            ActiveProblemSession, uuid.UUID(prob["problem_instance_id"])
        )
        assert sess is not None
        val_only = (
            sess.canonical_solution_server_only["canonical_expr_strings"][-1]
            .split("=")[-1]
            .strip()
        )

        # Wrong Attempt 1 -> 1-slip retry fork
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
        assert b1["fsm_state"] == FSMStateEnum.S0_ACTIVE.value
        assert b1["retry_fork_active"] is True
        assert b1["slip_retry_available"] is True

        # 1-slip retry with bare numeric value (no 'x =', no intermediate steps) -> CORRECT
        r2 = await async_client.post(
            "/v1/practice/submit",
            json={
                "learner_id": str(learner_id),
                "problem_instance_id": prob["problem_instance_id"],
                "raw_input": val_only,
                **slip_payload,
                "event_id": str(uuid.uuid4()),
                "client_timestamp": datetime.now(UTC).isoformat(),
            },
        )
        assert r2.status_code == 200
        b2 = r2.json()
        assert b2["evaluation_status"] == EvaluationStatusEnum.CORRECT.value
        assert b2["used_slip_retry"] is True
        assert b2["slip_retry_available"] is False
        assert "intermediate" not in b2["feedback_sa_latex"].lower()


@pytest.mark.asyncio
async def test_gr9_equ_001_diagnostic_trap_and_l1_foundational_builder_never_lock_or_spoil(
    async_client: AsyncClient,
    db_session: AsyncSession,
) -> None:
    """gr9_equ_001: diagnostic trap catches and L1 Foundational Builder (S0, S3, S4) offer 1-slip fork and never lock/spoil Attempt 1."""
    learner_id = await _create_unlocked_student(db_session, ["gr9_equ_001"])

    # A. Diagnostic trap catch on Attempt 1 (opposite-sign misconception x = -x_sol, e.g. 6x + 8 = 2x - 12 with x = 5)
    nxt_trap = await async_client.get(
        "/v1/practice/next",
        params={
            "learner_id": str(learner_id),
            "node_id": "gr9_equ_001",
            "cognitive_level": 1,
            "seed": 30,
        },
    )
    assert nxt_trap.status_code == 200
    prob_trap = nxt_trap.json()
    sess_trap = await db_session.get(
        ActiveProblemSession, uuid.UUID(prob_trap["problem_instance_id"])
    )
    assert sess_trap is not None
    x_sol = int(sess_trap.seed_parameters["x_sol"])
    final_ans = f"x = {x_sol}"

    r_trap = await async_client.post(
        "/v1/practice/submit",
        json={
            "learner_id": str(learner_id),
            "problem_instance_id": prob_trap["problem_instance_id"],
            "raw_input": f"x = {-x_sol}",
            "event_id": str(uuid.uuid4()),
            "client_timestamp": datetime.now(UTC).isoformat(),
        },
    )
    assert r_trap.status_code == 200
    b_trap = r_trap.json()
    assert b_trap["evaluation_status"] == EvaluationStatusEnum.INCORRECT.value
    assert b_trap["trap_diagnostic_triggered"] is True
    assert b_trap["fsm_state"] == FSMStateEnum.S0_ACTIVE.value
    assert b_trap["retry_fork_active"] is True
    assert b_trap["slip_retry_available"] is True
    assert b_trap["used_slip_retry"] is False
    assert b_trap["slip_retry_banner"] == EXACT_SLIP_BANNER
    assert b_trap["solution_steps_sa_latex"] is None
    assert b_trap["next_problem"] is None
    assert final_ans not in (b_trap["feedback_sa_latex"] or "")

    # B. Fresh S4_DOWNGRADE_L1 (Foundational Builder remediation rep) & S3_TRANSFER_PROBLEM:
    #    1) Wrong Attempt 1 MUST offer 1-slip retry fork, NOT lock, NOT reveal solution
    #    2) Correct bare final answer on Attempt 1 OR via is_slip_retry=True MUST grade CORRECT
    for initial_fsm in (FSMStateEnum.S4_DOWNGRADE_L1, FSMStateEnum.S3_TRANSFER_PROBLEM):
        # Case B1: Wrong Attempt 1 -> 1-slip fork -> Slip wrong -> S1_SOCRATIC_RETRY (still unlocked & spoiler-free)
        nxt = await async_client.get(
            "/v1/practice/next",
            params={
                "learner_id": str(learner_id),
                "node_id": "gr9_equ_001",
                "cognitive_level": 1,
                "seed": 40 if initial_fsm == FSMStateEnum.S4_DOWNGRADE_L1 else 41,
            },
        )
        assert nxt.status_code == 200
        pid = nxt.json()["problem_instance_id"]
        sess = await db_session.get(ActiveProblemSession, uuid.UUID(pid))
        assert sess is not None
        sess.fsm_state = initial_fsm.value
        sess.error_count_in_state = 0
        await db_session.commit()
        target_eq = sess.canonical_solution_server_only["canonical_expr_strings"][-1]

        r_miss1 = await async_client.post(
            "/v1/practice/submit",
            json={
                "learner_id": str(learner_id),
                "problem_instance_id": pid,
                "raw_input": "x = 999",
                "event_id": str(uuid.uuid4()),
                "client_timestamp": datetime.now(UTC).isoformat(),
            },
        )
        assert r_miss1.status_code == 200
        bm1 = r_miss1.json()
        assert bm1["evaluation_status"] == EvaluationStatusEnum.INCORRECT.value
        assert bm1["fsm_state"] == initial_fsm.value
        assert bm1["retry_fork_active"] is True
        assert bm1["slip_retry_available"] is True
        assert bm1["used_slip_retry"] is False
        assert bm1["slip_retry_banner"] == EXACT_SLIP_BANNER
        assert bm1["solution_steps_sa_latex"] is None
        assert bm1["next_problem"] is None
        assert target_eq not in (bm1["feedback_sa_latex"] or "")

        # Slip retry ALSO wrong -> transitions to S1_SOCRATIC_RETRY (still NOT locked / NOT spoiled)
        r_miss2 = await async_client.post(
            "/v1/practice/submit",
            json={
                "learner_id": str(learner_id),
                "problem_instance_id": pid,
                "raw_input": "x = 888",
                "is_slip_retry": True,
                "event_id": str(uuid.uuid4()),
                "client_timestamp": datetime.now(UTC).isoformat(),
            },
        )
        assert r_miss2.status_code == 200
        bm2 = r_miss2.json()
        assert bm2["evaluation_status"] == EvaluationStatusEnum.INCORRECT.value
        assert bm2["fsm_state"] == FSMStateEnum.S1_SOCRATIC_RETRY.value
        assert bm2["retry_fork_active"] is False
        assert bm2["slip_retry_available"] is False
        assert bm2["used_slip_retry"] is True
        assert bm2["solution_steps_sa_latex"] is None
        assert bm2["next_problem"] is None
        assert bm2["retry_working_prompt"] is not None

        # Case B2: Attempt 1 bare final answer directly on S4_DOWNGRADE_L1 / S3_TRANSFER_PROBLEM -> CORRECT
        nxt2 = await async_client.get(
            "/v1/practice/next",
            params={
                "learner_id": str(learner_id),
                "node_id": "gr9_equ_001",
                "cognitive_level": 1,
                "seed": 42 if initial_fsm == FSMStateEnum.S4_DOWNGRADE_L1 else 43,
            },
        )
        assert nxt2.status_code == 200
        pid2 = nxt2.json()["problem_instance_id"]
        sess2 = await db_session.get(ActiveProblemSession, uuid.UUID(pid2))
        assert sess2 is not None
        sess2.fsm_state = initial_fsm.value
        sess2.error_count_in_state = 0
        await db_session.commit()
        bare_val2 = (
            sess2.canonical_solution_server_only["canonical_expr_strings"][-1]
            .split("=")[-1]
            .strip()
        )

        r_direct = await async_client.post(
            "/v1/practice/submit",
            json={
                "learner_id": str(learner_id),
                "problem_instance_id": pid2,
                "raw_input": bare_val2,
                "event_id": str(uuid.uuid4()),
                "client_timestamp": datetime.now(UTC).isoformat(),
            },
        )
        assert r_direct.status_code == 200
        bd = r_direct.json()
        assert bd["evaluation_status"] == EvaluationStatusEnum.CORRECT.value, (
            f"{initial_fsm.value} rejected bare '{bare_val2}': {bd['feedback_sa_latex']}"
        )
        assert "intermediate" not in bd["feedback_sa_latex"].lower()


# ---------------------------------------------------------------------------
# 6. Full 53-Node Deterministic Regression Sweep (All Compiled Grade 9 Nodes)
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_all_53_grade9_nodes_paper_first_slip_fork_and_mcq_contract(
    async_client: AsyncClient,
    db_session: AsyncSession,
    caps_graph: ImmutableCAPSGraph,
) -> None:
    """Deterministic sweep across ALL 53 compiled Grade 9 nodes (L1 Foundational Builder + standard practice + MCQs).

    Asserts:
    (a) Every typed node grades a correct bare final answer on Attempt 1 (S0_ACTIVE) as CORRECT (zero missing-steps rejections).
    (b) Every typed node wrong Attempt 1 returns retry_fork_active=True, slip_retry_available=True, exact calm banner,
        stays unlocked (fsm_state == S0_ACTIVE, next_problem is None), and does NOT reveal worked solution or final answer.
    (c) Wrong Attempt 1 followed by correct bare final answer with is_slip_retry=True grades CORRECT with used_slip_retry=True.
    (d) Wrong Attempt 1 followed by second wrong answer with is_slip_retry=True transitions immediately to S1_SOCRATIC_RETRY
        with slip_retry_available=False and used_slip_retry=True.
    (e) Every MCQ node/item (single_select_mcq, multi_select_chips, CONCEPTUAL_MC) keeps slip_retry_available=False.
    """
    compiled_gr9 = sorted(
        [bp for bp in caps_graph.compiled_blueprint_nodes if bp.node.grade == 9],
        key=lambda bp: bp.node.id,
    )
    assert len(compiled_gr9) == 65, f"Expected 65 compiled Grade 9 nodes, found {len(compiled_gr9)}"

    all_node_ids = [bp.node.id for bp in compiled_gr9]
    learner_id = await _create_unlocked_student(
        db_session, all_node_ids, display_name="53-Node Sweep Learner"
    )

    typed_cases_checked = 0
    mcq_cases_checked = 0
    nodes_covered: set[str] = set()

    for bp in compiled_gr9:
        nid = bp.node.id
        # Collect representative KPs per node:
        # - Always include cognitive_level=1 (Foundational Builder)
        # - Include a standard practice KP (first typed KP in (2, 3, 4) if distinct, plus any MCQ KP)
        kp_bundles = {
            kp: generate_problem_for_node(bp.node, cognitive_level=kp, seed=1)
            for kp in (1, 2, 3, 4)
        }
        selected_kps: list[int] = [1]
        for kp in (2, 3, 4):
            ui = kp_bundles[kp].ui_input_type or "math_input"
            if not _is_mcq_question(ui, bp.node.assessment_modality.value):
                selected_kps.append(kp)
                break
        for kp in (1, 2, 3, 4):
            ui = kp_bundles[kp].ui_input_type or "math_input"
            if _is_mcq_question(ui, bp.node.assessment_modality.value) and kp not in selected_kps:
                selected_kps.append(kp)

        for kp in selected_kps:
            nodes_covered.add(nid)
            probe_bundle = kp_bundles[kp]
            probe_ui = probe_bundle.ui_input_type or "math_input"
            is_mcq = _is_mcq_question(probe_ui, bp.node.assessment_modality.value)

            if is_mcq:
                # (e) MCQ node/item: wrong Attempt 1 MUST return slip_retry_available=False
                nxt_mcq = await async_client.get(
                    "/v1/practice/next",
                    params={
                        "learner_id": str(learner_id),
                        "node_id": nid,
                        "cognitive_level": kp,
                        "seed": 1,
                    },
                )
                assert nxt_mcq.status_code == 200, f"{nid} KP{kp} /next failed"
                prob_mcq = nxt_mcq.json()
                sess_mcq = await db_session.get(
                    ActiveProblemSession, uuid.UUID(prob_mcq["problem_instance_id"])
                )
                assert sess_mcq is not None
                sol_mcq = sess_mcq.canonical_solution_server_only
                ui_mcq = str(sol_mcq.get("ui_input_type") or "math_input")

                if ui_mcq == "single_select_mcq":
                    correct_opt = str(sol_mcq.get("correct_option_id") or "").upper()
                    wrong_mcq = next(
                        opt["option_id"]
                        for opt in (prob_mcq.get("mc_options") or [])
                        if str(opt["option_id"]).upper() != correct_opt
                    )
                else:
                    canon_set = set(sol_mcq.get("canonical_expr_strings") or [])
                    wrong_mcq = "Undefined" if "Undefined" not in canon_set else "N"

                r_mcq = await async_client.post(
                    "/v1/practice/submit",
                    json={
                        "learner_id": str(learner_id),
                        "problem_instance_id": prob_mcq["problem_instance_id"],
                        "raw_input": wrong_mcq,
                        "event_id": str(uuid.uuid4()),
                        "client_timestamp": datetime.now(UTC).isoformat(),
                    },
                )
                assert r_mcq.status_code == 200
                b_mcq = r_mcq.json()
                assert b_mcq["evaluation_status"] == EvaluationStatusEnum.INCORRECT.value, (
                    f"{nid} KP{kp} MCQ wrong input '{wrong_mcq}' did not grade INCORRECT: {b_mcq}"
                )
                assert b_mcq["slip_retry_available"] is False, (
                    f"{nid} KP{kp} MCQ leaked slip_retry_available=True"
                )
                assert b_mcq["retry_fork_active"] is False
                assert b_mcq["slip_retry_banner"] is None
                mcq_cases_checked += 1
                continue

            # --- Typed (non-MCQ) node flow ---

            # (a) Attempt 1 (S0_ACTIVE) with correct bare final answer -> CORRECT immediately
            nxt_a = await async_client.get(
                "/v1/practice/next",
                params={
                    "learner_id": str(learner_id),
                    "node_id": nid,
                    "cognitive_level": kp,
                    "seed": 1,
                },
            )
            assert nxt_a.status_code == 200, f"{nid} KP{kp} /next (a) failed"
            prob_a = nxt_a.json()
            sess_a = await db_session.get(
                ActiveProblemSession, uuid.UUID(prob_a["problem_instance_id"])
            )
            assert sess_a is not None
            bare_a = _build_bare_correct_input(nid, sess_a.canonical_solution_server_only)

            r_a = await async_client.post(
                "/v1/practice/submit",
                json={
                    "learner_id": str(learner_id),
                    "problem_instance_id": prob_a["problem_instance_id"],
                    "raw_input": bare_a,
                    "event_id": str(uuid.uuid4()),
                    "client_timestamp": datetime.now(UTC).isoformat(),
                },
            )
            assert r_a.status_code == 200
            ba = r_a.json()
            assert ba["evaluation_status"] == EvaluationStatusEnum.CORRECT.value, (
                f"(a) {nid} KP{kp} ({prob_a['ui_input_type']}) Attempt-1 bare '{bare_a}' "
                f"failed: status={ba['evaluation_status']} feedback={ba['feedback_sa_latex']!r}"
            )
            assert "intermediate" not in (ba["feedback_sa_latex"] or "").lower()

            # (b) + (c) Wrong Attempt 1 -> 1-slip fork (unlocked, spoiler-free) -> slip retry CORRECT with bare final answer
            nxt_bc = await async_client.get(
                "/v1/practice/next",
                params={
                    "learner_id": str(learner_id),
                    "node_id": nid,
                    "cognitive_level": kp,
                    "seed": 11,
                },
            )
            assert nxt_bc.status_code == 200, f"{nid} KP{kp} /next (b/c) failed"
            prob_bc = nxt_bc.json()
            sess_bc = await db_session.get(
                ActiveProblemSession, uuid.UUID(prob_bc["problem_instance_id"])
            )
            assert sess_bc is not None
            sol_bc = sess_bc.canonical_solution_server_only
            if _is_mcq_question(
                str(sol_bc.get("ui_input_type") or "math_input"),
                bp.node.assessment_modality.value,
            ):
                # Dedup rotated to an MCQ variant on this seed; skip typed check for this seed
                continue
            wrong_bc = _build_typed_wrong_input(
                nid, sol_bc, required_ast_form=sess_bc.required_ast_form, variant=0
            )
            bare_bc = _build_bare_correct_input(nid, sol_bc)
            spoiler_bc = _extract_spoiler_target(nid, sol_bc)

            r_b = await async_client.post(
                "/v1/practice/submit",
                json={
                    "learner_id": str(learner_id),
                    "problem_instance_id": prob_bc["problem_instance_id"],
                    "raw_input": wrong_bc,
                    "event_id": str(uuid.uuid4()),
                    "client_timestamp": datetime.now(UTC).isoformat(),
                },
            )
            assert r_b.status_code == 200
            bb = r_b.json()
            assert bb["evaluation_status"] == EvaluationStatusEnum.INCORRECT.value, (
                f"(b) {nid} KP{kp} wrong input '{wrong_bc}' graded {bb['evaluation_status']}: {bb['feedback_sa_latex']!r}"
            )
            assert bb["fsm_state"] == FSMStateEnum.S0_ACTIVE.value, (
                f"(b) {nid} KP{kp} transitioned straight to {bb['fsm_state']} on typed wrong Attempt 1"
            )
            assert bb["retry_fork_active"] is True, f"(b) {nid} KP{kp} missing retry_fork_active=True"
            assert bb["slip_retry_available"] is True, f"(b) {nid} KP{kp} missing slip_retry_available=True"
            assert bb["used_slip_retry"] is False
            assert bb["slip_retry_banner"] == EXACT_SLIP_BANNER
            assert bb["next_problem"] is None, f"(b) {nid} KP{kp} locked/spawned next problem on Attempt 1"
            assert bb["solution_steps_sa_latex"] is None, f"(b) {nid} KP{kp} spoiled worked solution on Attempt 1"
            if spoiler_bc:
                assert spoiler_bc not in (bb["feedback_sa_latex"] or ""), (
                    f"(b) {nid} KP{kp} leaked final answer '{spoiler_bc}' in feedback: {bb['feedback_sa_latex']!r}"
                )

            # (c) 1-slip retry with correct bare final answer -> CORRECT, used_slip_retry=True
            r_c = await async_client.post(
                "/v1/practice/submit",
                json={
                    "learner_id": str(learner_id),
                    "problem_instance_id": prob_bc["problem_instance_id"],
                    "raw_input": bare_bc,
                    "is_slip_retry": True,
                    "event_id": str(uuid.uuid4()),
                    "client_timestamp": datetime.now(UTC).isoformat(),
                },
            )
            assert r_c.status_code == 200
            bc = r_c.json()
            assert bc["evaluation_status"] == EvaluationStatusEnum.CORRECT.value, (
                f"(c) {nid} KP{kp} 1-slip bare '{bare_bc}' failed: "
                f"status={bc['evaluation_status']} feedback={bc['feedback_sa_latex']!r}"
            )
            assert bc["used_slip_retry"] is True
            assert bc["slip_retry_available"] is False
            assert bc["retry_fork_active"] is False

            # (d) Wrong Attempt 1 followed by second wrong answer with is_slip_retry=True -> S1_SOCRATIC_RETRY
            nxt_d = await async_client.get(
                "/v1/practice/next",
                params={
                    "learner_id": str(learner_id),
                    "node_id": nid,
                    "cognitive_level": kp,
                    "seed": 21,
                },
            )
            assert nxt_d.status_code == 200, f"{nid} KP{kp} /next (d) failed"
            prob_d = nxt_d.json()
            sess_d = await db_session.get(
                ActiveProblemSession, uuid.UUID(prob_d["problem_instance_id"])
            )
            assert sess_d is not None
            sol_d = sess_d.canonical_solution_server_only
            if _is_mcq_question(
                str(sol_d.get("ui_input_type") or "math_input"),
                bp.node.assessment_modality.value,
            ):
                continue
            wrong_d1 = _build_typed_wrong_input(
                nid, sol_d, required_ast_form=sess_d.required_ast_form, variant=0
            )
            wrong_d2 = _build_typed_wrong_input(
                nid, sol_d, required_ast_form=sess_d.required_ast_form, variant=1
            )

            r_d1 = await async_client.post(
                "/v1/practice/submit",
                json={
                    "learner_id": str(learner_id),
                    "problem_instance_id": prob_d["problem_instance_id"],
                    "raw_input": wrong_d1,
                    "event_id": str(uuid.uuid4()),
                    "client_timestamp": datetime.now(UTC).isoformat(),
                },
            )
            assert r_d1.status_code == 200
            assert r_d1.json()["retry_fork_active"] is True
            assert r_d1.json()["slip_retry_available"] is True

            r_d2 = await async_client.post(
                "/v1/practice/submit",
                json={
                    "learner_id": str(learner_id),
                    "problem_instance_id": prob_d["problem_instance_id"],
                    "raw_input": wrong_d2,
                    "is_slip_retry": True,
                    "event_id": str(uuid.uuid4()),
                    "client_timestamp": datetime.now(UTC).isoformat(),
                },
            )
            assert r_d2.status_code == 200
            bd2 = r_d2.json()
            assert bd2["evaluation_status"] == EvaluationStatusEnum.INCORRECT.value, (
                f"(d) {nid} KP{kp} slip wrong '{wrong_d2}' graded {bd2['evaluation_status']}"
            )
            assert bd2["fsm_state"] == FSMStateEnum.S1_SOCRATIC_RETRY.value, (
                f"(d) {nid} KP{kp} failed slip did not enter S1_SOCRATIC_RETRY: {bd2['fsm_state']}"
            )
            assert bd2["slip_retry_available"] is False
            assert bd2["used_slip_retry"] is True
            assert bd2["retry_fork_active"] is False
            assert bd2["slip_retry_banner"] is None
            assert bd2["next_problem"] is None
            assert bd2["solution_steps_sa_latex"] is None

            typed_cases_checked += 1

    assert len(nodes_covered) == 65, f"Expected all 65 nodes covered, got {len(nodes_covered)}"
    assert typed_cases_checked >= 80
    assert mcq_cases_checked >= 12
    # Sanity-check no raw regex leaks
    assert re.search(r"quick slip", EXACT_SLIP_BANNER) is not None
