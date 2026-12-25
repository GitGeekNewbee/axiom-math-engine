"""Batch 3.5 (Pre-Frontend Audit Gap Closure) regression & hardening tests."""

from __future__ import annotations

import json
import uuid
from collections.abc import Generator
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest
import sqlalchemy as sa
from alembic.migration import MigrationContext
from alembic.operations import Operations
from app.adaptive.perseverance_fsm import advance_perseverance_fsm
from app.config import Settings, get_settings
from app.core import auth as auth_core
from app.core.auth import create_access_token
from app.curriculum.graph import ImmutableCAPSGraph
from app.curriculum.loader import load_compiled_blueprints
from app.db.models import (
    ActiveProblemSession,
    EvaluationStatusEnum,
    FSMStateEnum,
    FSRSReviewEvent,
    LearnerNodeState,
    NodeStatusEnum,
    Profile,
    utc_now,
)
from app.generators.socratic_diagnostics import (
    diagnose_socratic_error_diff,
    extract_problem_expression_context,
)
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession


@pytest.fixture(autouse=True)
def _reset_settings_cache() -> Generator[None, None, None]:
    get_settings.cache_clear()
    yield
    get_settings.cache_clear()


def _configure_settings(monkeypatch: pytest.MonkeyPatch, **env_vars: str) -> None:
    for key, value in env_vars.items():
        monkeypatch.setenv(key, value)
    get_settings.cache_clear()


async def _create_unlocked_learner(
    db_session: AsyncSession,
    node_ids: list[str],
    *,
    email: str | None = None,
    role: str = "student",
) -> uuid.UUID:
    learner_id = uuid.uuid4()
    db_session.add(
        Profile(
            id=learner_id,
            display_name="Audit Hardening Learner",
            enrolled_grade=9,
            total_xp=0,
            placement_completed=True,
            email=email,
            role=role,
        )
    )
    await db_session.flush()
    for nid in node_ids:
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


# ---------------------------------------------------------------------------
# 1. Per-Line Socratic Guided Retry Flow (Audit Gap #1)
# ---------------------------------------------------------------------------


def test_fsm_s1_guided_correction_unit(caps_graph: ImmutableCAPSGraph) -> None:
    """advance_perseverance_fsm defaults to S1->S4, and transitions S1->S2->S3/S4 when allow_guided_correction=True."""
    learner_id = uuid.uuid4()
    now = datetime.now(UTC)

    # Default (allow_guided_correction=False): S1 miss -> S4 immediately
    state_default = LearnerNodeState(
        learner_id=learner_id,
        node_id="gr9_equ_001",
        status=NodeStatusEnum.IN_PROGRESS.value,
        fsrs_stability=10.0,
        fsrs_difficulty=5.0,
        last_reviewed_at=now - timedelta(days=5),
    )
    sess_default = ActiveProblemSession(
        problem_instance_id=uuid.uuid4(),
        learner_id=learner_id,
        node_id="gr9_equ_001",
        cognitive_level=1,
        fsm_state=FSMStateEnum.S1_SOCRATIC_RETRY.value,
        socratic_step_index=0,
        error_count_in_state=1,
        seed_parameters={},
        canonical_solution_server_only={},
        required_ast_form="ANY_EQUIVALENT",
    )
    res_default = advance_perseverance_fsm(
        sess_default,
        state_default,
        EvaluationStatusEnum.INCORRECT,
        caps_graph,
        {},
        now,
    )
    assert res_default.next_fsm_state == FSMStateEnum.S4_DOWNGRADE_L1
    assert res_default.fsrs_rating == 1
    assert res_default.spawn_remediation_rep is True

    # Guided correction (allow_guided_correction=True): S1 miss -> S2 (1 attempt), then S2 miss -> S4 (rating=1)
    state_guided = LearnerNodeState(
        learner_id=learner_id,
        node_id="gr9_equ_001",
        status=NodeStatusEnum.IN_PROGRESS.value,
        fsrs_stability=10.0,
        fsrs_difficulty=5.0,
        last_reviewed_at=now - timedelta(days=5),
    )
    sess_guided = ActiveProblemSession(
        problem_instance_id=uuid.uuid4(),
        learner_id=learner_id,
        node_id="gr9_equ_001",
        cognitive_level=1,
        fsm_state=FSMStateEnum.S1_SOCRATIC_RETRY.value,
        socratic_step_index=0,
        error_count_in_state=1,
        seed_parameters={},
        canonical_solution_server_only={},
        required_ast_form="ANY_EQUIVALENT",
    )
    r_s1_to_s2 = advance_perseverance_fsm(
        sess_guided,
        state_guided,
        EvaluationStatusEnum.INCORRECT,
        caps_graph,
        {},
        now,
        total_socratic_steps=2,
        allow_guided_correction=True,
    )
    assert r_s1_to_s2.next_fsm_state == FSMStateEnum.S2_SOCRATIC_GUIDED
    assert r_s1_to_s2.fsrs_rating is None
    assert r_s1_to_s2.spawn_remediation_rep is False
    assert r_s1_to_s2.socratic_step_index == 0
    assert sess_guided.socratic_step_index == 0
    assert sess_guided.error_count_in_state == 1
    assert state_guided.fsrs_stability == 10.0  # No lapse decay yet

    # Second failure in S2 -> S4_DOWNGRADE_L1 with rating=1 lapse decay
    r_s2_to_s4 = advance_perseverance_fsm(
        sess_guided,
        state_guided,
        EvaluationStatusEnum.INCORRECT,
        caps_graph,
        {},
        now,
        total_socratic_steps=2,
        allow_guided_correction=True,
    )
    assert r_s2_to_s4.next_fsm_state == FSMStateEnum.S4_DOWNGRADE_L1
    assert r_s2_to_s4.fsrs_rating == 1
    assert r_s2_to_s4.spawn_remediation_rep is True
    assert state_guided.fsrs_stability < 5.0

    # Passing in S2 -> S3_TRANSFER_PROBLEM (5 XP, rating=2) even when total_socratic_steps=2
    sess_pass = ActiveProblemSession(
        problem_instance_id=uuid.uuid4(),
        learner_id=learner_id,
        node_id="gr9_equ_001",
        cognitive_level=1,
        fsm_state=FSMStateEnum.S1_SOCRATIC_RETRY.value,
        socratic_step_index=0,
        error_count_in_state=1,
        seed_parameters={},
        canonical_solution_server_only={},
        required_ast_form="ANY_EQUIVALENT",
    )
    advance_perseverance_fsm(
        sess_pass,
        state_guided,
        EvaluationStatusEnum.INCORRECT,
        caps_graph,
        {},
        now,
        total_socratic_steps=2,
        allow_guided_correction=True,
    )
    assert sess_pass.fsm_state == FSMStateEnum.S2_SOCRATIC_GUIDED.value
    assert sess_pass.socratic_step_index == 0
    r_s2_pass = advance_perseverance_fsm(
        sess_pass,
        state_guided,
        EvaluationStatusEnum.CORRECT,
        caps_graph,
        {},
        now,
        total_socratic_steps=2,
    )
    assert r_s2_pass.next_fsm_state == FSMStateEnum.S3_TRANSFER_PROBLEM
    assert r_s2_pass.xp_awarded == 5
    assert r_s2_pass.fsrs_rating == 2
    assert r_s2_pass.spawn_sibling_transfer is True


@pytest.mark.asyncio
async def test_api_multiline_s1_failure_grants_s2_guided_correction_and_second_miss_lapses(
    async_client: AsyncClient,
    db_session: AsyncSession,
) -> None:
    """S0 miss -> S1 multi-line miss with line_diagnostics enters S2_SOCRATIC_GUIDED; 2nd miss -> S4 with rating=1."""
    learner_id = await _create_unlocked_learner(db_session, ["gr9_equ_001"])

    # Path A: S0 miss -> S1 multi-line miss (line_diagnostics) -> S2_SOCRATIC_GUIDED -> S2 miss -> S4 (rating=1)
    nxt = await async_client.get(
        "/v1/practice/next",
        params={"learner_id": str(learner_id), "node_id": "gr9_equ_001", "cognitive_level": 1, "seed": 5},
    )
    assert nxt.status_code == 200
    pid = nxt.json()["problem_instance_id"]
    sess = await db_session.get(ActiveProblemSession, uuid.UUID(pid))
    assert sess is not None
    p = sess.seed_parameters
    a_val, b_val, c_val, d_val = int(p["a"]), int(p["b"]), int(p["c"]), int(p["d"])
    coeff = a_val - c_val
    rhs_val = d_val - b_val

    # Attempt 1 (S0 wrong -> 1-slip retry fork; explicit Path A enters S1_SOCRATIC_RETRY)
    r1 = await async_client.post(
        "/v1/practice/submit",
        json={
            "learner_id": str(learner_id),
            "problem_instance_id": pid,
            "raw_input": "x = 999",
            "event_id": str(uuid.uuid4()),
            "client_timestamp": utc_now().isoformat(),
        },
    )
    assert r1.status_code == 200
    assert r1.json()["fsm_state"] == FSMStateEnum.S0_ACTIVE.value
    assert r1.json()["retry_fork_active"] is True
    assert r1.json()["slip_retry_available"] is True
    ch1 = await async_client.post(
        "/v1/practice/retry-choice",
        json={"learner_id": str(learner_id), "problem_instance_id": pid, "choice": "step_by_step"},
    )
    assert ch1.status_code == 200
    assert ch1.json()["fsm_state"] == FSMStateEnum.S1_SOCRATIC_RETRY.value

    # Attempt 2 (S1 -> S2_SOCRATIC_GUIDED with inline line_diagnostics, same problem kept open)
    bad_ml = (
        f"{a_val}x - {c_val}x = {d_val} - ({b_val})\n"
        f"{coeff}x = {-rhs_val}\n"
        f"x = {-rhs_val}/{coeff}"
    )
    ev2 = uuid.uuid4()
    r2 = await async_client.post(
        "/v1/practice/submit",
        json={
            "learner_id": str(learner_id),
            "problem_instance_id": pid,
            "raw_input": bad_ml,
            "event_id": str(ev2),
            "client_timestamp": utc_now().isoformat(),
        },
    )
    assert r2.status_code == 200
    body2 = r2.json()
    assert body2["evaluation_status"] == EvaluationStatusEnum.INCORRECT.value
    assert body2["fsm_state"] == FSMStateEnum.S2_SOCRATIC_GUIDED.value
    assert body2["next_problem"] is None
    assert body2["solution_steps_sa_latex"] is None
    assert body2["line_diagnostics"] is not None
    assert [d["status"] for d in body2["line_diagnostics"]] == [
        "correct",
        "incorrect",
        "carry_through",
    ]
    ev2_row = await db_session.get(FSRSReviewEvent, ev2)
    assert ev2_row is not None and ev2_row.fsrs_rating is None
    await db_session.refresh(sess)
    assert sess.socratic_step_index == 0

    # Attempt 3 (S2 miss -> S4_DOWNGRADE_L1 with rating=1, solution revealed, remediation spawned)
    ev3 = uuid.uuid4()
    r3 = await async_client.post(
        "/v1/practice/submit",
        json={
            "learner_id": str(learner_id),
            "problem_instance_id": pid,
            "raw_input": bad_ml,
            "event_id": str(ev3),
            "client_timestamp": utc_now().isoformat(),
        },
    )
    assert r3.status_code == 200
    body3 = r3.json()
    assert body3["fsm_state"] == FSMStateEnum.S4_DOWNGRADE_L1.value
    assert body3["next_problem"] is not None
    assert body3["next_problem"]["task_type"] == "REMEDIATION"
    assert body3["solution_steps_sa_latex"] is not None
    ev3_row = await db_session.get(FSRSReviewEvent, ev3)
    assert ev3_row is not None and ev3_row.fsrs_rating == 1

    # Path B: S0 miss -> S1 multi-line miss -> S2_SOCRATIC_GUIDED -> learner fixes Line 2 -> S3_TRANSFER_PROBLEM (+5 XP, rating=2)
    nxt_b = await async_client.get(
        "/v1/practice/next",
        params={"learner_id": str(learner_id), "node_id": "gr9_equ_001", "cognitive_level": 1, "seed": 6},
    )
    assert nxt_b.status_code == 200
    pid_b = nxt_b.json()["problem_instance_id"]
    sess_b = await db_session.get(ActiveProblemSession, uuid.UUID(pid_b))
    assert sess_b is not None
    canon_b = sess_b.canonical_solution_server_only["canonical_expr_strings"]
    pb = sess_b.seed_parameters
    ab, bb, cb, db_v = int(pb["a"]), int(pb["b"]), int(pb["c"]), int(pb["d"])

    # S0 miss -> 1-slip fork -> Path A -> S1
    r_b1 = await async_client.post(
        "/v1/practice/submit",
        json={
            "learner_id": str(learner_id),
            "problem_instance_id": pid_b,
            "raw_input": "x = 999",
            "event_id": str(uuid.uuid4()),
            "client_timestamp": utc_now().isoformat(),
        },
    )
    assert r_b1.json()["fsm_state"] == FSMStateEnum.S0_ACTIVE.value
    assert r_b1.json()["retry_fork_active"] is True
    ch_b = await async_client.post(
        "/v1/practice/retry-choice",
        json={"learner_id": str(learner_id), "problem_instance_id": pid_b, "choice": "step_by_step"},
    )
    assert ch_b.status_code == 200
    assert ch_b.json()["fsm_state"] == FSMStateEnum.S1_SOCRATIC_RETRY.value

    # S1 multi-line miss -> S2_SOCRATIC_GUIDED
    r_b2 = await async_client.post(
        "/v1/practice/submit",
        json={
            "learner_id": str(learner_id),
            "problem_instance_id": pid_b,
            "raw_input": f"{ab}x - {cb}x = {db_v} - ({bb})\n{ab - cb}x = {-(db_v - bb)}",
            "event_id": str(uuid.uuid4()),
            "client_timestamp": utc_now().isoformat(),
        },
    )
    assert r_b2.json()["fsm_state"] == FSMStateEnum.S2_SOCRATIC_GUIDED.value

    # S2 guided correction pass -> S3_TRANSFER_PROBLEM (5 XP, rating=2)
    ev_b3 = uuid.uuid4()
    r_b3 = await async_client.post(
        "/v1/practice/submit",
        json={
            "learner_id": str(learner_id),
            "problem_instance_id": pid_b,
            "raw_input": "\n".join(canon_b),
            "event_id": str(ev_b3),
            "client_timestamp": utc_now().isoformat(),
        },
    )
    assert r_b3.status_code == 200
    body_b3 = r_b3.json()
    assert body_b3["evaluation_status"] == EvaluationStatusEnum.CORRECT.value
    assert body_b3["fsm_state"] == FSMStateEnum.S3_TRANSFER_PROBLEM.value
    assert body_b3["xp_delta"] == 5
    assert body_b3["next_problem"] is not None
    ev_b3_row = await db_session.get(FSRSReviewEvent, ev_b3)
    assert ev_b3_row is not None and ev_b3_row.fsrs_rating == 2


# ---------------------------------------------------------------------------
# 2. Auth/Ownership Enforcement on Placement, Sync, and Curriculum (Audit Gap #2)
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_placement_sync_and_curriculum_enforce_auth_and_ownership(
    async_client: AsyncClient,
    db_session: AsyncSession,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """When REQUIRE_AUTH=True, placement, sync, and curriculum endpoints enforce JWT auth & ownership."""
    student_a = await _create_unlocked_learner(
        db_session, ["gr9_num_001"], email="a@harvestschools.org.za", role="student"
    )
    student_b = await _create_unlocked_learner(
        db_session, ["gr9_num_001"], email="b@harvestschools.org.za", role="student"
    )
    teacher_id = uuid.uuid4()

    _configure_settings(monkeypatch, REQUIRE_AUTH="true")

    token_a = create_access_token(student_a, "a@harvestschools.org.za", "student", "Student A")
    token_b = create_access_token(student_b, "b@harvestschools.org.za", "student", "Student B")
    token_teacher = create_access_token(
        teacher_id, "teacher@harvestschools.org.za", "teacher", "Teacher"
    )
    token_external = create_access_token(
        uuid.uuid4(), "outsider@gmail.com", "student", "External"
    )

    # A. /v1/placement/session & /v1/placement/answer
    assert (
        await async_client.post("/v1/placement/session", json={"learner_id": str(student_a)})
    ).status_code == 401
    assert (
        await async_client.post(
            "/v1/placement/session",
            headers={"Authorization": f"Bearer {token_b}"},
            json={"learner_id": str(student_a)},
        )
    ).status_code == 403

    start_ok = await async_client.post(
        "/v1/placement/session",
        headers={"Authorization": f"Bearer {token_a}"},
        json={"learner_id": str(student_a)},
    )
    assert start_ok.status_code == 200
    placement_data = start_ok.json()
    session_id = placement_data["session_id"]
    pivot_node_id = placement_data["question_payload"]["node_id"]

    # Unauthenticated /answer -> 401; Student B -> 403; Student A -> 200
    assert (
        await async_client.post(
            "/v1/placement/answer",
            json={
                "session_id": session_id,
                "node_id": pivot_node_id,
                "selected_option_id": "A",
                "response_time_ms": 1500,
            },
        )
    ).status_code == 401
    assert (
        await async_client.post(
            "/v1/placement/answer",
            headers={"Authorization": f"Bearer {token_b}"},
            json={
                "session_id": session_id,
                "node_id": pivot_node_id,
                "selected_option_id": "A",
                "response_time_ms": 1500,
            },
        )
    ).status_code == 403
    ans_ok = await async_client.post(
        "/v1/placement/answer",
        headers={"Authorization": f"Bearer {token_a}"},
        json={
            "session_id": session_id,
            "node_id": pivot_node_id,
            "selected_option_id": "A",
            "response_time_ms": 1500,
        },
    )
    assert ans_ok.status_code == 200

    # B. /v1/sync/events: auth, per-event ownership, and authoritative server_received_at
    nxt_a = await async_client.get(
        "/v1/practice/next",
        headers={"Authorization": f"Bearer {token_a}"},
        params={"learner_id": str(student_a), "node_id": "gr9_num_001", "cognitive_level": 1, "seed": 1},
    )
    assert nxt_a.status_code == 200
    prob_a_id = nxt_a.json()["problem_instance_id"]

    spoofed_future_ts = datetime(2035, 1, 1, 12, 0, tzinfo=UTC)
    ev_sync_id = uuid.uuid4()
    sync_event = {
        "learner_id": str(student_a),
        "problem_instance_id": prob_a_id,
        "raw_input": "999999",
        "response_time_ms": 1200,
        "event_id": str(ev_sync_id),
        "client_timestamp": spoofed_future_ts.isoformat(),
    }

    assert (
        await async_client.post(
            "/v1/sync/events",
            json={"learner_id": str(student_a), "events": [sync_event]},
        )
    ).status_code == 401
    assert (
        await async_client.post(
            "/v1/sync/events",
            headers={"Authorization": f"Bearer {token_b}"},
            json={"learner_id": str(student_a), "events": [sync_event]},
        )
    ).status_code == 403
    # Student B trying to smuggle Student A's event inside Student B's batch -> 403
    assert (
        await async_client.post(
            "/v1/sync/events",
            headers={"Authorization": f"Bearer {token_b}"},
            json={"learner_id": str(student_b), "events": [sync_event]},
        )
    ).status_code == 403

    before_sync = utc_now()
    sync_ok = await async_client.post(
        "/v1/sync/events",
        headers={"Authorization": f"Bearer {token_a}"},
        json={"learner_id": str(student_a), "events": [sync_event]},
    )
    after_sync = utc_now()
    assert sync_ok.status_code == 200
    sync_body = sync_ok.json()
    assert str(ev_sync_id) in sync_body["acked_event_ids"]
    assert "server_received_at" in sync_body

    ev_row = await db_session.get(FSRSReviewEvent, ev_sync_id)
    assert ev_row is not None
    srv_ts = (
        ev_row.server_received_at.replace(tzinfo=UTC)
        if ev_row.server_received_at.tzinfo is None
        else ev_row.server_received_at
    )
    assert before_sync - timedelta(seconds=2) <= srv_ts <= after_sync + timedelta(seconds=2)
    assert srv_ts.year != 2035

    # C. /v1/curriculum/frontier, /v1/curriculum/blueprints, /v1/curriculum/nodes/{node_id}/lesson
    assert (
        await async_client.get("/v1/curriculum/frontier", params={"learner_id": str(student_a)})
    ).status_code == 401
    assert (
        await async_client.get(
            "/v1/curriculum/frontier",
            headers={"Authorization": f"Bearer {token_b}"},
            params={"learner_id": str(student_a)},
        )
    ).status_code == 403
    assert (
        await async_client.get(
            "/v1/curriculum/frontier",
            headers={"Authorization": f"Bearer {token_a}"},
            params={"learner_id": str(student_a)},
        )
    ).status_code == 200
    assert (
        await async_client.get(
            "/v1/curriculum/frontier",
            headers={"Authorization": f"Bearer {token_teacher}"},
            params={"learner_id": str(student_a)},
        )
    ).status_code == 200

    # Curriculum metadata & lesson notes behind auth wall (401 unauth, 403 non-school, 200 school user)
    assert (await async_client.get("/v1/curriculum/blueprints")).status_code == 401
    assert (await async_client.get("/v1/curriculum/nodes/gr9_num_001/lesson")).status_code == 401

    assert (
        await async_client.get(
            "/v1/curriculum/blueprints",
            headers={"Authorization": f"Bearer {token_external}"},
        )
    ).status_code == 403
    assert (
        await async_client.get(
            "/v1/curriculum/nodes/gr9_num_001/lesson",
            headers={"Authorization": f"Bearer {token_external}"},
        )
    ).status_code == 403

    assert (
        await async_client.get(
            "/v1/curriculum/blueprints",
            headers={"Authorization": f"Bearer {token_a}"},
        )
    ).status_code == 200
    assert (
        await async_client.get(
            "/v1/curriculum/nodes/gr9_num_001/lesson",
            headers={"Authorization": f"Bearer {token_a}"},
        )
    ).status_code == 200


# ---------------------------------------------------------------------------
# 3. Grade 9 Default, Production CORS Validation & Alembic 002 Migration (Audit Gap #3)
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_google_auth_uses_default_enrolled_grade_9(
    async_client: AsyncClient,
    db_session: AsyncSession,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """POST /v1/auth/google sets new student enrolled_grade == 9 using settings.default_enrolled_grade."""
    _configure_settings(
        monkeypatch,
        GOOGLE_OAUTH_CLIENT_ID="test-client-id.apps.googleusercontent.com",
        ALLOWED_EMAIL_DOMAIN="harvestschools.org.za",
    )
    assert get_settings().default_enrolled_grade == 9

    monkeypatch.setattr(
        auth_core,
        "verify_google_id_token",
        lambda _raw: {
            "sub": "google-sub-grade9-default",
            "email": "lerato.nkosi@harvestschools.org.za",
            "email_verified": True,
            "hd": "harvestschools.org.za",
            "name": "Lerato Nkosi",
        },
    )

    resp = await async_client.post("/v1/auth/google", json={"id_token": "tok"})
    assert resp.status_code == 200
    body = resp.json()
    assert body["user"]["enrolled_grade"] == 9

    profile = await db_session.get(Profile, uuid.UUID(body["user"]["learner_id"]))
    assert profile is not None
    assert profile.enrolled_grade == 9


def test_production_runtime_security_rejects_empty_and_wildcard_cors() -> None:
    """validate_runtime_security() raises RuntimeError in production when CORS is empty or contains '*'."""
    strong_secret = "prod-super-strong-random-secret-key-at-least-32-chars"

    with pytest.raises(RuntimeError, match="CORS_ALLOWED_ORIGINS"):
        Settings(
            _env_file=None,
            app_env="production",
            jwt_secret_key=strong_secret,
            cors_allowed_origins="",
        ).validate_runtime_security()

    with pytest.raises(RuntimeError, match="CORS_ALLOWED_ORIGINS"):
        Settings(
            _env_file=None,
            app_env="production",
            jwt_secret_key=strong_secret,
            cors_allowed_origins="*",
        ).validate_runtime_security()

    with pytest.raises(RuntimeError, match="CORS_ALLOWED_ORIGINS"):
        Settings(
            _env_file=None,
            app_env="production",
            jwt_secret_key=strong_secret,
            cors_allowed_origins="https://axiom.harvestschools.org.za, *",
        ).validate_runtime_security()

    # Valid explicit origin passes cleanly
    Settings(
        _env_file=None,
        app_env="production",
        jwt_secret_key=strong_secret,
        cors_allowed_origins="https://axiom.harvestschools.org.za",
    ).validate_runtime_security()


def test_alembic_002_pre_beta_hardening_upgrade_and_downgrade() -> None:
    """Alembic 002_pre_beta_hardening cleanly upgrades from 001_initial_schema and downgrades back."""
    import importlib.util

    root = Path(__file__).resolve().parent.parent
    spec1 = importlib.util.spec_from_file_location(
        "mig_001", root / "alembic" / "versions" / "001_initial_schema.py"
    )
    spec2 = importlib.util.spec_from_file_location(
        "mig_002", root / "alembic" / "versions" / "002_pre_beta_hardening.py"
    )
    assert spec1 is not None and spec1.loader is not None
    assert spec2 is not None and spec2.loader is not None
    mig1 = importlib.util.module_from_spec(spec1)
    mig2 = importlib.util.module_from_spec(spec2)
    spec1.loader.exec_module(mig1)
    spec2.loader.exec_module(mig2)

    assert mig2.revision == "002_pre_beta_hardening"
    assert mig2.down_revision == "001_initial_schema"

    engine = sa.create_engine("sqlite:///:memory:")
    with engine.begin() as conn:
        ctx = MigrationContext.configure(conn)
        with Operations.context(ctx):
            mig1.upgrade()
            mig2.upgrade()

        insp = sa.inspect(conn)
        prof_cols = {c["name"]: c for c in insp.get_columns("profiles")}
        prof_idxs = {idx["name"]: idx for idx in insp.get_indexes("profiles")}
        assert "email" in prof_cols and prof_cols["email"]["nullable"] is True
        assert "google_sub" in prof_cols and prof_cols["google_sub"]["nullable"] is True
        assert "role" in prof_cols and prof_cols["role"]["nullable"] is False
        assert "ix_profiles_email" in prof_idxs and prof_idxs["ix_profiles_email"]["unique"]
        assert "ix_profiles_google_sub" in prof_idxs and prof_idxs["ix_profiles_google_sub"]["unique"]

        ev_cols = {c["name"]: c for c in insp.get_columns("fsrs_review_events")}
        ev_idxs = {idx["name"] for idx in insp.get_indexes("fsrs_review_events")}
        assert "problem_instance_id" in ev_cols and ev_cols["problem_instance_id"]["nullable"] is True
        assert "ix_fsrs_review_events_problem_instance_id" in ev_idxs
        assert "hint_assisted" in ev_cols and ev_cols["hint_assisted"]["nullable"] is False

        with Operations.context(ctx):
            mig2.downgrade()

        insp_after = sa.inspect(conn)
        prof_cols_after = {c["name"] for c in insp_after.get_columns("profiles")}
        ev_cols_after = {c["name"] for c in insp_after.get_columns("fsrs_review_events")}
        assert "email" not in prof_cols_after
        assert "google_sub" not in prof_cols_after
        assert "role" not in prof_cols_after
        assert "hint_assisted" not in ev_cols_after
    engine.dispose()


# ---------------------------------------------------------------------------
# 4. Reconcile fire_credit_weights as Canonical implicit_weight (Audit Gap #4)
# ---------------------------------------------------------------------------


def test_load_compiled_blueprints_uses_fire_credit_weights_as_canonical_implicit_weight(
    caps_graph: ImmutableCAPSGraph,
    tmp_path: Path,
) -> None:
    """load_compiled_blueprints resolves implicit_weight with fire_credit_weights taking precedence."""
    _, edges = load_compiled_blueprints()
    edge_map = {(e.prerequisite_id, e.target_id): e.implicit_weight for e in edges}

    # gr9_num_002: fire_credit_weights={'gr9_num_001': 0.25} overrides prerequisite_edges=0.5
    assert edge_map[("gr9_num_001", "gr9_num_002")] == pytest.approx(0.25)
    assert caps_graph.get_edge_weight("gr9_num_001", "gr9_num_002") == pytest.approx(0.25)

    # gr9_int_002: fire_credit_weights={'gr9_int_001': 0.3, 'gr9_num_002': 0.2}
    assert edge_map[("gr9_int_001", "gr9_int_002")] == pytest.approx(0.3)
    assert edge_map[("gr9_num_002", "gr9_int_002")] == pytest.approx(0.2)
    assert caps_graph.get_fire_ancestor_credits("gr9_int_002", gamma=0.5, max_hops=1) == {
        "gr9_int_001": pytest.approx(0.5 * 0.3),
        "gr9_num_002": pytest.approx(0.5 * 0.2),
    }

    # Verify full 5-tier priority: fire_credit_weights -> prerequisite_weights -> prerequisite_edges -> top-level edges -> 1.0
    synth = {
        "edges": [
            {"prerequisite_id": "gr9_num_900", "target_id": "gr9_num_904", "weight": 0.6},
        ],
        "nodes": {
            "gr9_num_900": {
                "title": "Root",
                "grade": 9,
                "term": 1,
                "topic": "Numbers",
                "working_mode": "single_answer",
                "calculator_policy": "forbidden",
                "mastery_streak_required": 5,
                "streak_reset_policy": "hard_reset",
                "prerequisite_ids": [],
                "fire_credit_weights": {},
                "unlocks": ["gr9_num_901", "gr9_num_902", "gr9_num_903", "gr9_num_904", "gr9_num_905"],
            },
            "gr9_num_901": {
                "title": "FCW",
                "grade": 9,
                "term": 1,
                "topic": "Numbers",
                "working_mode": "single_answer",
                "calculator_policy": "forbidden",
                "mastery_streak_required": 5,
                "streak_reset_policy": "hard_reset",
                "prerequisite_ids": ["gr9_num_900"],
                "fire_credit_weights": {"gr9_num_900": 0.22},
                "prerequisite_weights": {"gr9_num_900": 0.44},
                "prerequisite_edges": [{"prerequisite_id": "gr9_num_900", "weight": 0.88}],
                "unlocks": [],
            },
            "gr9_num_902": {
                "title": "PW",
                "grade": 9,
                "term": 1,
                "topic": "Numbers",
                "working_mode": "single_answer",
                "calculator_policy": "forbidden",
                "mastery_streak_required": 5,
                "streak_reset_policy": "hard_reset",
                "prerequisite_ids": ["gr9_num_900"],
                "fire_credit_weights": {},
                "prerequisite_weights": {"gr9_num_900": 0.44},
                "prerequisite_edges": [{"prerequisite_id": "gr9_num_900", "weight": 0.88}],
                "unlocks": [],
            },
            "gr9_num_903": {
                "title": "PE",
                "grade": 9,
                "term": 1,
                "topic": "Numbers",
                "working_mode": "single_answer",
                "calculator_policy": "forbidden",
                "mastery_streak_required": 5,
                "streak_reset_policy": "hard_reset",
                "prerequisite_ids": ["gr9_num_900"],
                "fire_credit_weights": {},
                "prerequisite_edges": [{"prerequisite_id": "gr9_num_900", "weight": 0.77}],
                "unlocks": [],
            },
            "gr9_num_904": {
                "title": "TOP",
                "grade": 9,
                "term": 1,
                "topic": "Numbers",
                "working_mode": "single_answer",
                "calculator_policy": "forbidden",
                "mastery_streak_required": 5,
                "streak_reset_policy": "hard_reset",
                "prerequisite_ids": ["gr9_num_900"],
                "fire_credit_weights": {},
                "unlocks": [],
            },
            "gr9_num_905": {
                "title": "DEF",
                "grade": 9,
                "term": 1,
                "topic": "Numbers",
                "working_mode": "single_answer",
                "calculator_policy": "forbidden",
                "mastery_streak_required": 5,
                "streak_reset_policy": "hard_reset",
                "prerequisite_ids": ["gr9_num_900"],
                "fire_credit_weights": {},
                "unlocks": [],
            },
        },
    }
    (tmp_path / "curriculum_graph.json").write_text(json.dumps(synth), encoding="utf-8")
    _, synth_edges = load_compiled_blueprints(tmp_path)
    s_map = {(e.prerequisite_id, e.target_id): e.implicit_weight for e in synth_edges}
    assert s_map[("gr9_num_900", "gr9_num_901")] == pytest.approx(0.22)
    assert s_map[("gr9_num_900", "gr9_num_902")] == pytest.approx(0.44)
    assert s_map[("gr9_num_900", "gr9_num_903")] == pytest.approx(0.77)
    assert s_map[("gr9_num_900", "gr9_num_904")] == pytest.approx(0.6)
    assert s_map[("gr9_num_900", "gr9_num_905")] == pytest.approx(1.0)


# ---------------------------------------------------------------------------
# 5. Attempt 1 Prompt Context Extraction & Live Error-Diff (Audit Gap #5)
# ---------------------------------------------------------------------------


def test_extract_problem_expression_context_helper() -> None:
    """extract_problem_expression_context extracts equations & bracket expressions cleanly from SA LaTeX prompts."""
    assert (
        extract_problem_expression_context("Solve for $x$ step by step: $9x - 7 = 4x + 13$")
        == "9x - 7 = 4x + 13"
    )
    assert (
        extract_problem_expression_context(
            "Expand the brackets and solve for $x$ step by step: $6(x + 2) = 3(x + 3)$"
        )
        == "6(x + 2) = 3(x + 3)"
    )
    assert extract_problem_expression_context("Expand and simplify: $-5x(4x + 3)$") == "-5x(4x + 3)"
    assert extract_problem_expression_context("Expand and simplify: $3(x + 4)$") == "3(x + 4)"
    assert extract_problem_expression_context("No math expression here") is None

    # Verify extracted context feeds diagnose_socratic_error_diff for both target categories
    eq_ctx = extract_problem_expression_context("Solve for $x$: $3x + 4 = 19$")
    assert eq_ctx == "3x + 4 = 19"
    inv_diff = diagnose_socratic_error_diff("x = 23/3", "x = 5", previous_valid_raw=eq_ctx)
    assert inv_diff is not None and inv_diff.error_category == "INVERSE_OPERATION_SWAP"

    dist_ctx = extract_problem_expression_context("Expand and simplify: $3(x + 4)$")
    assert dist_ctx == "3(x + 4)"
    dist_diff = diagnose_socratic_error_diff("3x + 4", "3x + 12", previous_valid_raw=dist_ctx)
    assert dist_diff is not None and dist_diff.error_category == "INCOMPLETE_DISTRIBUTION"


@pytest.mark.asyncio
async def test_live_attempt1_inverse_swap_and_incomplete_distribution_trigger_socratic_diff(
    async_client: AsyncClient,
    db_session: AsyncSession,
) -> None:
    """Live 1-line Attempt 1 failures on real practice problems trigger INVERSE_OPERATION_SWAP & INCOMPLETE_DISTRIBUTION."""
    learner_id = await _create_unlocked_learner(db_session, ["gr9_equ_001"])

    # A. Live INVERSE_OPERATION_SWAP on gr9_equ_001 KP 1: ax + b = cx + d
    nxt1 = await async_client.get(
        "/v1/practice/next",
        params={"learner_id": str(learner_id), "node_id": "gr9_equ_001", "cognitive_level": 1, "seed": 1},
    )
    assert nxt1.status_code == 200
    p1_data = nxt1.json()
    sess1 = await db_session.get(ActiveProblemSession, uuid.UUID(p1_data["problem_instance_id"]))
    assert sess1 is not None
    sp1 = sess1.seed_parameters
    a1, b1, c1, d1 = int(sp1["a"]), int(sp1["b"]), int(sp1["c"]), int(sp1["d"])
    # Learner added c1*x to a1*x instead of subtracting -> (a1 + c1)x = d1 - b1
    from fractions import Fraction

    wrong_inv_frac = Fraction(d1 - b1, a1 + c1)
    wrong_inv_str = (
        f"x = {wrong_inv_frac.numerator}"
        if wrong_inv_frac.denominator == 1
        else f"x = {wrong_inv_frac.numerator}/{wrong_inv_frac.denominator}"
    )

    sub1 = await async_client.post(
        "/v1/practice/submit",
        json={
            "learner_id": str(learner_id),
            "problem_instance_id": p1_data["problem_instance_id"],
            "raw_input": wrong_inv_str,
            "event_id": str(uuid.uuid4()),
            "client_timestamp": utc_now().isoformat(),
        },
    )
    assert sub1.status_code == 200
    body1 = sub1.json()
    assert body1["evaluation_status"] == EvaluationStatusEnum.INCORRECT.value
    assert body1["fsm_state"] == FSMStateEnum.S0_ACTIVE.value
    assert body1["retry_fork_active"] is True
    assert body1["slip_retry_available"] is True
    assert body1["error_category"] == "INVERSE_OPERATION_SWAP"
    assert "?" in body1["feedback_sa_latex"]

    # B. Live INCOMPLETE_DISTRIBUTION on gr9_equ_001 KP 2: k1(x + m1) = k2(x + m2)
    nxt2 = await async_client.get(
        "/v1/practice/next",
        params={"learner_id": str(learner_id), "node_id": "gr9_equ_001", "cognitive_level": 2, "seed": 1},
    )
    assert nxt2.status_code == 200
    p2_data = nxt2.json()
    sess2 = await db_session.get(ActiveProblemSession, uuid.UUID(p2_data["problem_instance_id"]))
    assert sess2 is not None
    # Prompt for seed=1 is: 6(x + 2) = 3(x + 3) -> forgetting to multiply 6*2 gives 6x + 2 = 3x + 9 -> x = 7/3
    prompt2 = str(sess2.canonical_solution_server_only.get("prompt_sa_latex") or "")
    ctx2 = extract_problem_expression_context(prompt2, sess2.seed_parameters)
    assert ctx2 is not None and "(" in ctx2 and "=" in ctx2

    # Compute exact root resulting from incomplete LHS distribution on this generated equation
    import sympy
    from app.generators.socratic_diagnostics import (
        _extract_single_var_linear_root_any,
        _generate_incomplete_dist_variants,
        _safe_parse_eq_or_expr,
    )

    _, eq2 = _safe_parse_eq_or_expr(ctx2)
    assert eq2 is not None
    lhs2, rhs2 = eq2
    true_rp = _extract_single_var_linear_root_any(lhs2, rhs2)
    assert true_rp is not None
    wrong_dist_root: sympy.Expr | None = None
    for cand_lhs in _generate_incomplete_dist_variants(lhs2):
        rp = _extract_single_var_linear_root_any(cand_lhs, rhs2)
        if rp is not None and sympy.simplify(rp[1] - true_rp[1]) != 0:
            wrong_dist_root = rp[1]
            break
    assert wrong_dist_root is not None

    sub2 = await async_client.post(
        "/v1/practice/submit",
        json={
            "learner_id": str(learner_id),
            "problem_instance_id": p2_data["problem_instance_id"],
            "raw_input": f"x = {wrong_dist_root}",
            "event_id": str(uuid.uuid4()),
            "client_timestamp": utc_now().isoformat(),
        },
    )
    assert sub2.status_code == 200
    body2 = sub2.json()
    assert body2["evaluation_status"] == EvaluationStatusEnum.INCORRECT.value
    assert body2["fsm_state"] == FSMStateEnum.S0_ACTIVE.value
    assert body2["retry_fork_active"] is True
    assert body2["slip_retry_available"] is True
    assert body2["error_category"] == "INCOMPLETE_DISTRIBUTION"
    assert "?" in body2["feedback_sa_latex"]


# ---------------------------------------------------------------------------
# 6. Pre-Beta Smoke-Test Polish Pass 1 Regressions (AX-014 & AX-017)
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_ax014_dashboard_streak_when_today_has_genuine_xp_and_historical_xp_not_dumped(
    async_client: AsyncClient,
    db_session: AsyncSession,
) -> None:
    """AX-014: Historical >7d XP is never dumped into today_xp, and genuine XP earned today yields streak_days >= 1."""
    learner_id = await _create_unlocked_learner(db_session, ["gr9_equ_001"])
    profile = await db_session.get(Profile, learner_id)
    assert profile is not None

    now_utc = utc_now()
    old_ts = now_utc - timedelta(days=22)

    # 1. Reproduce pre-smoke-test state: 855 XP logged > 7 days ago, 0 events today
    profile.total_xp = 855
    db_session.add(
        FSRSReviewEvent(
            event_id=uuid.uuid4(),
            learner_id=learner_id,
            node_id="gr9_equ_001",
            problem_instance_id=uuid.uuid4(),
            cognitive_level=1,
            fsm_state=FSMStateEnum.COMPLETED.value,
            raw_input="x = 4",
            evaluation_status=EvaluationStatusEnum.CORRECT.value,
            fsrs_rating=3,
            xp_awarded=855,
            hint_assisted=False,
            response_time_ms=12000,
            client_timestamp=old_ts,
            server_received_at=old_ts,
        )
    )
    await db_session.commit()

    dash_hist = await async_client.get(
        "/v1/practice/dashboard",
        params={"learner_id": str(learner_id)},
    )
    assert dash_hist.status_code == 200
    d_hist = dash_hist.json()
    assert d_hist["total_xp"] == 855
    assert d_hist["today_xp"] == 0
    assert d_hist["week_total_xp"] == 0
    assert d_hist["streak_days"] == 0

    # 2. Genuine XP earned today (SAST) must immediately produce today_xp == 15 and streak_days >= 1
    profile.total_xp = 870
    db_session.add(
        FSRSReviewEvent(
            event_id=uuid.uuid4(),
            learner_id=learner_id,
            node_id="gr9_equ_001",
            problem_instance_id=uuid.uuid4(),
            cognitive_level=1,
            fsm_state=FSMStateEnum.COMPLETED.value,
            raw_input="x = 4",
            evaluation_status=EvaluationStatusEnum.CORRECT.value,
            fsrs_rating=3,
            xp_awarded=15,
            hint_assisted=False,
            response_time_ms=2500,
            client_timestamp=now_utc,
            server_received_at=now_utc,
        )
    )
    await db_session.commit()

    dash_today = await async_client.get(
        "/v1/practice/dashboard",
        params={"learner_id": str(learner_id)},
    )
    assert dash_today.status_code == 200
    d_today = dash_today.json()
    assert d_today["total_xp"] == 870
    assert d_today["today_xp"] == 15
    assert d_today["week_total_xp"] == 15
    assert d_today["streak_days"] >= 1
    assert d_today["streak_days"] == 1

    # 3. Truly unlogged XP in profile.total_xp attributed to today also keeps streak_days >= 1
    unlogged_learner = await _create_unlocked_learner(db_session, ["gr9_equ_001"])
    unlogged_prof = await db_session.get(Profile, unlogged_learner)
    assert unlogged_prof is not None
    unlogged_prof.total_xp = 45
    await db_session.commit()

    dash_unlogged = await async_client.get(
        "/v1/practice/dashboard",
        params={"learner_id": str(unlogged_learner)},
    )
    assert dash_unlogged.status_code == 200
    d_unlogged = dash_unlogged.json()
    assert d_unlogged["today_xp"] == 45
    assert d_unlogged["streak_days"] == 1


@pytest.mark.asyncio
async def test_ax017_s1_to_s2_guided_correction_anti_spoiler_and_s2_pass_to_s3(
    async_client: AsyncClient,
    db_session: AsyncSession,
) -> None:
    """AX-017: S1->S2 guided correction keeps socratic_step_index==0 (Hint 1, never spoiling Hint 2) and S2 pass -> S3 (+5 XP, rating=2)."""
    learner_id = await _create_unlocked_learner(db_session, ["gr9_equ_001"])

    nxt = await async_client.get(
        "/v1/practice/next",
        params={
            "learner_id": str(learner_id),
            "node_id": "gr9_equ_001",
            "cognitive_level": 1,
            "seed": 2,
        },
    )
    assert nxt.status_code == 200
    pid = nxt.json()["problem_instance_id"]
    sess = await db_session.get(ActiveProblemSession, uuid.UUID(pid))
    assert sess is not None
    socratic_steps = list(sess.canonical_solution_server_only.get("socratic_steps") or [])
    assert len(socratic_steps) >= 2
    hint_1 = str(socratic_steps[0]["hint_sa_latex"])
    hint_2 = str(socratic_steps[1]["hint_sa_latex"])
    assert hint_1 != hint_2
    canon_lines = list(sess.canonical_solution_server_only["canonical_expr_strings"])
    final_val = str(sess.seed_parameters["x_sol"])

    # Attempt 1 (S0 wrong -> 1-slip retry fork; explicit Path A enters S1_SOCRATIC_RETRY)
    r1 = await async_client.post(
        "/v1/practice/submit",
        json={
            "learner_id": str(learner_id),
            "problem_instance_id": pid,
            "raw_input": "999",
            "event_id": str(uuid.uuid4()),
            "client_timestamp": utc_now().isoformat(),
        },
    )
    assert r1.status_code == 200
    assert r1.json()["fsm_state"] == FSMStateEnum.S0_ACTIVE.value
    assert r1.json()["retry_fork_active"] is True
    assert r1.json()["slip_retry_available"] is True
    ch_ax = await async_client.post(
        "/v1/practice/retry-choice",
        json={"learner_id": str(learner_id), "problem_instance_id": pid, "choice": "step_by_step"},
    )
    assert ch_ax.status_code == 200
    assert ch_ax.json()["fsm_state"] == FSMStateEnum.S1_SOCRATIC_RETRY.value

    # Attempt 2 (S1 -> S2 via WORKING_STEPS_REQUIRED): submit final answer only without working steps
    r2 = await async_client.post(
        "/v1/practice/submit",
        json={
            "learner_id": str(learner_id),
            "problem_instance_id": pid,
            "raw_input": final_val,
            "event_id": str(uuid.uuid4()),
            "client_timestamp": utc_now().isoformat(),
        },
    )
    assert r2.status_code == 200
    body2 = r2.json()
    assert body2["evaluation_status"] == EvaluationStatusEnum.INCORRECT.value
    assert body2["fsm_state"] == FSMStateEnum.S2_SOCRATIC_GUIDED.value
    assert body2["socratic_prompt"] == hint_1
    assert body2["socratic_prompt"] != hint_2

    await db_session.refresh(sess)
    assert sess.socratic_step_index == 0

    # Attempt 3 (S2 -> S3): submit full valid working -> S3_TRANSFER_PROBLEM (+5 XP, rating=2)
    ev3 = uuid.uuid4()
    r3 = await async_client.post(
        "/v1/practice/submit",
        json={
            "learner_id": str(learner_id),
            "problem_instance_id": pid,
            "raw_input": "\n".join(canon_lines),
            "event_id": str(ev3),
            "client_timestamp": utc_now().isoformat(),
        },
    )
    assert r3.status_code == 200
    body3 = r3.json()
    assert body3["evaluation_status"] == EvaluationStatusEnum.CORRECT.value
    assert body3["fsm_state"] == FSMStateEnum.S3_TRANSFER_PROBLEM.value
    assert body3["xp_delta"] == 5
    assert body3["next_problem"] is not None
    ev3_row = await db_session.get(FSRSReviewEvent, ev3)
    assert ev3_row is not None and ev3_row.fsrs_rating == 2
