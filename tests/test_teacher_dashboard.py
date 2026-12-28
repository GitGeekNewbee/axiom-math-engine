"""Comprehensive pytest suite for Phase 1 Educator Dashboard, Print Studio, and Teacher God Mode."""

from __future__ import annotations

import re
import uuid
from collections.abc import Generator
from datetime import UTC, datetime, timedelta, timezone

import pytest
from app.config import get_settings
from app.core.auth import create_access_token
from app.db.models import (
    ActiveProblemSession,
    EvaluationStatusEnum,
    FSMStateEnum,
    FSRSReviewEvent,
    LearnerNodeState,
    LearnerStrandOverride,
    MacroStrandEnum,
    NodeStatusEnum,
    Profile,
    utc_now,
)
from httpx import AsyncClient
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

SAST_TZ = timezone(timedelta(hours=2))


@pytest.fixture(autouse=True)
def _reset_settings_cache() -> Generator[None, None, None]:
    get_settings.cache_clear()
    yield
    get_settings.cache_clear()


def _make_token(user_id: uuid.UUID, role: str, name: str = "User") -> str:
    return create_access_token(
        user_id=user_id,
        email=f"{role}@harvestschools.org.za",
        role=role,
        display_name=name,
    )


def _add_event(
    db: AsyncSession,
    *,
    learner_id: uuid.UUID,
    node_id: str,
    ts: datetime,
    evaluation_status: str = EvaluationStatusEnum.CORRECT.value,
    fsm_state: str = FSMStateEnum.COMPLETED.value,
    cognitive_level: int = 1,
    raw_input: str = "42",
    xp_awarded: int = 10,
    hint_assisted: bool = False,
    response_time_ms: int = 30_000,
) -> FSRSReviewEvent:
    ev = FSRSReviewEvent(
        event_id=uuid.uuid4(),
        learner_id=learner_id,
        node_id=node_id,
        problem_instance_id=uuid.uuid4(),
        cognitive_level=cognitive_level,
        fsm_state=fsm_state,
        raw_input=raw_input,
        evaluation_status=evaluation_status,
        fsrs_rating=3 if evaluation_status == EvaluationStatusEnum.CORRECT.value else 1,
        xp_awarded=xp_awarded,
        hint_assisted=hint_assisted,
        response_time_ms=response_time_ms,
        client_timestamp=ts,
        server_received_at=ts,
    )
    db.add(ev)
    return ev


# ---------------------------------------------------------------------------
# 1. Auth & Role Gating (401 unauthenticated, 403 student) on all /v1/teacher/*
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_all_new_teacher_routes_enforce_401_and_403(
    async_client: AsyncClient,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """When effective_require_auth is True, unauthenticated callers receive 401 and student tokens receive 403."""
    monkeypatch.setenv("REQUIRE_AUTH", "true")
    get_settings.cache_clear()

    student_id = uuid.uuid4()
    student_headers = {"Authorization": f"Bearer {_make_token(student_id, 'student', 'Thabo')}"}
    dummy_learner = uuid.uuid4()
    dummy_problem = uuid.uuid4()

    routes: list[tuple[str, str]] = [
        ("GET", "/v1/teacher/overview"),
        ("GET", "/v1/teacher/mastery"),
        ("GET", "/v1/teacher/activity"),
        ("GET", "/v1/teacher/leaderboard"),
        ("GET", f"/v1/teacher/learners/{dummy_learner}"),
        ("GET", "/v1/teacher/curriculum/nodes/gr9_exp_001/pack"),
        ("GET", f"/v1/teacher/god-mode/answer?problem_instance_id={dummy_problem}"),
        ("POST", "/v1/teacher/god-mode/reset-self"),
    ]

    for method, url in routes:
        unauth_resp = await async_client.request(method, url)
        assert unauth_resp.status_code == 401, f"{method} {url} should return 401 without token"

        student_resp = await async_client.request(method, url, headers=student_headers)
        assert student_resp.status_code == 403, f"{method} {url} should return 403 for student"


@pytest.mark.asyncio
async def test_teacher_routes_local_dev_bypass_and_strict_production_fail_closed(
    async_client: AsyncClient,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Local dev (effective_require_auth=False) allows headerless /v1/teacher/* while validating supplied tokens and failing closed in production."""
    monkeypatch.setenv("APP_ENV", "development")
    monkeypatch.setenv("REQUIRE_AUTH", "false")
    get_settings.cache_clear()
    assert get_settings().effective_require_auth is False

    # 1. No Authorization header in local dev -> Teacher Dashboard, Class Unlocks, and Print Studio succeed
    overview_resp = await async_client.get("/v1/teacher/overview")
    assert overview_resp.status_code == 200

    pack_resp = await async_client.get("/v1/teacher/curriculum/nodes/gr9_exp_001/pack")
    assert pack_resp.status_code == 200
    assert pack_resp.json()["node_id"] == "gr9_exp_001"

    unlock_resp = await async_client.put(
        "/v1/teacher/class-unlocks/gr9_pat_002",
        json={"unlocked": True, "grade": 9},
    )
    assert unlock_resp.status_code == 200
    assert unlock_resp.json()["teacher_unlocked"] is True

    # 2. Supplied invalid/forged Bearer token in local dev is still rejected (401)
    forged_resp = await async_client.get(
        "/v1/teacher/overview",
        headers={"Authorization": "Bearer not-a-valid-jwt"},
    )
    assert forged_resp.status_code == 401

    # 3. Supplied student Bearer token in local dev is still rejected (403)
    student_headers = {
        "Authorization": f"Bearer {_make_token(uuid.uuid4(), 'student', 'Thabo')}"
    }
    student_dev_resp = await async_client.get(
        "/v1/teacher/curriculum/nodes/gr9_exp_001/pack",
        headers=student_headers,
    )
    assert student_dev_resp.status_code == 403

    # 4. Production fail-closed (APP_ENV=production, REQUIRE_AUTH unset -> effective_require_auth=True)
    monkeypatch.setenv("APP_ENV", "production")
    monkeypatch.delenv("REQUIRE_AUTH", raising=False)
    get_settings.cache_clear()
    assert get_settings().effective_require_auth is True

    prod_unauth = await async_client.get("/v1/teacher/curriculum/nodes/gr9_exp_001/pack")
    assert prod_unauth.status_code == 401

    prod_student = await async_client.get(
        "/v1/teacher/curriculum/nodes/gr9_exp_001/pack",
        headers=student_headers,
    )
    assert prod_student.status_code == 403


# ---------------------------------------------------------------------------
# 2. Morning Overview, Triage Queue, Bottleneck, and Teacher-Role Exclusion
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_morning_overview_door_check_triage_bottleneck_and_teacher_exclusion(
    async_client: AsyncClient,
    db_session: AsyncSession,
) -> None:
    """GET /v1/teacher/overview computes SAST Door-Check, all 5 triage triggers, top bottleneck, and excludes teachers."""
    teacher_id = uuid.uuid4()
    s_completed = uuid.uuid4()
    s_partial_stuck = uuid.uuid4()
    s_inactive_overdue = uuid.uuid4()

    db_session.add_all(
        [
            Profile(
                id=teacher_id,
                display_name="Ms Naidoo (Educator)",
                enrolled_grade=9,
                total_xp=999,
                role="teacher",
                email="ms.naidoo@harvestschools.org.za",
            ),
            Profile(
                id=s_completed,
                display_name="Amahle Dlamini",
                enrolled_grade=9,
                total_xp=240,
                role="student",
                email="amahle@harvestschools.org.za",
            ),
            Profile(
                id=s_partial_stuck,
                display_name="Bongani Mthembu",
                enrolled_grade=9,
                total_xp=60,
                role="student",
                email="bongani@harvestschools.org.za",
            ),
            Profile(
                id=s_inactive_overdue,
                display_name="Caitlin van der Merwe",
                enrolled_grade=9,
                total_xp=120,
                role="student",
                email="caitlin@harvestschools.org.za",
            ),
        ]
    )

    now_utc = utc_now()
    now_sast = now_utc.astimezone(SAST_TZ)
    yesterday_sast = now_sast.date() - timedelta(days=1)
    yesterday_noon_utc = datetime(
        yesterday_sast.year, yesterday_sast.month, yesterday_sast.day, 12, 0, tzinfo=SAST_TZ
    ).astimezone(UTC)

    # Teacher God Mode activity yesterday (MUST be excluded from every class metric)
    for i in range(6):
        _add_event(
            db_session,
            learner_id=teacher_id,
            node_id="gr9_exp_001",
            ts=yesterday_noon_utc + timedelta(minutes=i),
            xp_awarded=50,
            response_time_ms=5_000,
        )

    # Student 1 (Amahle): 5 questions yesterday -> completed, includes 900 000 ms idle item capped to 300 000 ms
    for i in range(5):
        _add_event(
            db_session,
            learner_id=s_completed,
            node_id="gr9_num_001",
            ts=yesterday_noon_utc + timedelta(minutes=i * 2),
            evaluation_status=EvaluationStatusEnum.CORRECT.value,
            xp_awarded=10,
            response_time_ms=900_000 if i == 0 else 60_000,  # 5 + 1 + 1 + 1 + 1 = 9,0 min
        )

    # Student 2 (Bongani): 4 attempts yesterday (3 INCORRECT on same node/KP, 2 hint_assisted = 50%, 1 FORMAT_INTERCEPT = 25%) -> partial
    for i in range(3):
        _add_event(
            db_session,
            learner_id=s_partial_stuck,
            node_id="gr9_int_001",
            cognitive_level=2,
            ts=yesterday_noon_utc + timedelta(minutes=i),
            evaluation_status=EvaluationStatusEnum.INCORRECT.value,
            raw_input="-12",
            xp_awarded=0,
            hint_assisted=(i < 2),
            response_time_ms=40_000,
        )
    _add_event(
        db_session,
        learner_id=s_partial_stuck,
        node_id="gr9_int_001",
        cognitive_level=2,
        ts=yesterday_noon_utc + timedelta(minutes=4),
        evaluation_status=EvaluationStatusEnum.FORMAT_INTERCEPT.value,
        raw_input="3.5",
        xp_awarded=0,
        hint_assisted=False,
        response_time_ms=20_000,
    )

    # Student 3 (Caitlin): last active 5 days ago -> not_started yesterday + inactive >= 3 days
    # Also has 2 mastered nodes overdue for FIRe spaced review (one past next_due_at, one low retrievability < 0.75)
    five_days_ago = now_utc - timedelta(days=5)
    _add_event(
        db_session,
        learner_id=s_inactive_overdue,
        node_id="gr9_num_001",
        ts=five_days_ago,
        evaluation_status=EvaluationStatusEnum.CORRECT.value,
        xp_awarded=10,
        response_time_ms=30_000,
    )
    db_session.add_all(
        [
            LearnerNodeState(
                learner_id=s_inactive_overdue,
                node_id="gr9_num_001",
                status=NodeStatusEnum.MASTERED.value,
                fsrs_stability=3.0,
                fsrs_difficulty=5.0,
                last_reviewed_at=now_utc - timedelta(days=10),
                next_due_at=now_utc - timedelta(days=2),
            ),
            LearnerNodeState(
                learner_id=s_inactive_overdue,
                node_id="gr9_num_002",
                status=NodeStatusEnum.MASTERED.value,
                fsrs_stability=2.0,
                fsrs_difficulty=5.0,
                last_reviewed_at=now_utc - timedelta(days=12),  # R < 0.75 even if next_due_at future
                next_due_at=now_utc + timedelta(days=5),
            ),
            # Unlock gr9_int_002 as unmastered for all students; lock its many downstream nodes
            LearnerNodeState(
                learner_id=s_completed,
                node_id="gr9_int_002",
                status=NodeStatusEnum.IN_PROGRESS.value,
            ),
            LearnerNodeState(
                learner_id=s_partial_stuck,
                node_id="gr9_int_002",
                status=NodeStatusEnum.UNLOCKED.value,
            ),
            LearnerNodeState(
                learner_id=s_inactive_overdue,
                node_id="gr9_int_002",
                status=NodeStatusEnum.UNLOCKED.value,
            ),
        ]
    )
    await db_session.commit()

    teacher_headers = {"Authorization": f"Bearer {_make_token(teacher_id, 'teacher', 'Ms Naidoo')}"}
    resp = await async_client.get("/v1/teacher/overview", headers=teacher_headers)
    assert resp.status_code == 200
    data = resp.json()

    assert data["grade"] == 9
    assert data["target_date"] == yesterday_sast.isoformat()
    assert data["summary"]["total_students"] == 3  # Teacher excluded!
    assert data["summary"]["completed_count"] == 1
    assert data["summary"]["partial_count"] == 1
    assert data["summary"]["not_started_count"] == 1
    assert data["summary"]["class_xp_earned"] == 50  # Only Amahle's 50 XP, never teacher's 300 XP

    by_name = {row["display_name"]: row for row in data["door_check"]}
    assert "Ms Naidoo (Educator)" not in by_name
    assert by_name["Amahle Dlamini"]["status"] == "completed"
    assert by_name["Amahle Dlamini"]["active_minutes"] == 9.0
    assert by_name["Amahle Dlamini"]["active_minutes_sa"] == "9,0 min"
    assert by_name["Bongani Mthembu"]["status"] == "partial"
    assert by_name["Caitlin van der Merwe"]["status"] == "not_started"

    triage_by_name = {row["display_name"]: set(row["flag_codes"]) for row in data["needs_attention"]}
    assert "Amahle Dlamini" not in triage_by_name
    assert {"repeated_incorrect", "high_hint_dependency", "format_intercept_friction"}.issubset(
        triage_by_name["Bongani Mthembu"]
    )
    assert {"inactive", "fire_review_overdue"}.issubset(
        triage_by_name["Caitlin van der Merwe"]
    )

    # Top upstream prerequisite bottleneck is populated
    assert data["top_bottleneck"] is not None
    assert data["top_bottleneck"]["blocked_learner_node_links"] > 0
    assert data["top_bottleneck"]["affected_learners_count"] >= 1


# ---------------------------------------------------------------------------
# 3. Mastery Matrix, Macro-Strand Progress, and IXL-Style Trouble Spots
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_mastery_matrix_strands_and_trouble_spots(
    async_client: AsyncClient,
    db_session: AsyncSession,
) -> None:
    """GET /v1/teacher/mastery returns strand progress, all 6 matrix cell states, and top wrong answers."""
    teacher_id = uuid.uuid4()
    s1 = uuid.uuid4()
    s2 = uuid.uuid4()

    db_session.add_all(
        [
            Profile(id=teacher_id, display_name="Mr Botha", enrolled_grade=9, role="teacher"),
            Profile(id=s1, display_name="Lerato Molefe", enrolled_grade=9, role="student"),
            Profile(id=s2, display_name="Mpho Ndlovu", enrolled_grade=9, role="student"),
        ]
    )

    now_utc = utc_now()
    db_session.add_all(
        [
            # Teacher mastered state (must be excluded)
            LearnerNodeState(
                learner_id=teacher_id,
                node_id="gr9_exp_001",
                status=NodeStatusEnum.MASTERED.value,
                fsrs_stability=10.0,
                last_reviewed_at=now_utc,
                next_due_at=now_utc + timedelta(days=10),
            ),
            # Lerato: mastered (fresh), due_review, in_progress, unlocked, locked
            LearnerNodeState(
                learner_id=s1,
                node_id="gr9_num_001",
                status=NodeStatusEnum.MASTERED.value,
                fsrs_stability=14.0,
                last_reviewed_at=now_utc - timedelta(days=1),
                next_due_at=now_utc + timedelta(days=13),
            ),
            LearnerNodeState(
                learner_id=s1,
                node_id="gr9_num_002",
                status=NodeStatusEnum.MASTERED.value,
                fsrs_stability=2.0,
                last_reviewed_at=now_utc - timedelta(days=6),
                next_due_at=now_utc - timedelta(days=1),
            ),
            LearnerNodeState(
                learner_id=s1,
                node_id="gr9_num_003",
                status=NodeStatusEnum.IN_PROGRESS.value,
            ),
            LearnerNodeState(
                learner_id=s1,
                node_id="gr9_int_001",
                status=NodeStatusEnum.UNLOCKED.value,
            ),
            LearnerNodeState(
                learner_id=s1,
                node_id="gr9_exp_001",
                status=NodeStatusEnum.LOCKED.value,
            ),
            # Mpho: struggling on gr9_exp_001 (>= 3 incorrect attempts in 30d)
            LearnerNodeState(
                learner_id=s2,
                node_id="gr9_exp_001",
                status=NodeStatusEnum.IN_PROGRESS.value,
            ),
        ]
    )

    # Wrong answers on gr9_exp_001 from students + noise from teacher (excluded)
    for raw in ["2,5*10^4", "2,5*10^4", "2,5*10^4", "25*10^2"]:
        _add_event(
            db_session,
            learner_id=s2,
            node_id="gr9_exp_001",
            ts=now_utc - timedelta(days=2),
            evaluation_status=EvaluationStatusEnum.INCORRECT.value,
            raw_input=raw,
            xp_awarded=0,
        )
    for _ in range(5):
        _add_event(
            db_session,
            learner_id=teacher_id,
            node_id="gr9_exp_001",
            ts=now_utc - timedelta(days=1),
            evaluation_status=EvaluationStatusEnum.INCORRECT.value,
            raw_input="TEACHER_WRONG_SHOULD_NOT_APPEAR",
            xp_awarded=0,
        )

    await db_session.commit()

    teacher_headers = {"Authorization": f"Bearer {_make_token(teacher_id, 'teacher', 'Mr Botha')}"}
    resp = await async_client.get("/v1/teacher/mastery", headers=teacher_headers)
    assert resp.status_code == 200
    data = resp.json()

    assert data["total_students"] == 2
    assert len(data["strand_progress"]) >= 1
    assert len(data["exam_paper_progress"]) >= 1

    matrix_by_name = {row["display_name"]: row["cells"] for row in data["matrix"]}
    assert "Mr Botha" not in matrix_by_name
    assert matrix_by_name["Lerato Molefe"]["gr9_num_001"] == "mastered"
    assert matrix_by_name["Lerato Molefe"]["gr9_num_002"] == "due_review"
    assert matrix_by_name["Lerato Molefe"]["gr9_num_003"] == "in_progress"
    assert matrix_by_name["Lerato Molefe"]["gr9_int_001"] == "unlocked"
    assert matrix_by_name["Lerato Molefe"]["gr9_exp_001"] == "locked"
    assert matrix_by_name["Mpho Ndlovu"]["gr9_exp_001"] == "struggling"

    trouble_by_node = {t["node_id"]: t for t in data["trouble_spots"]}
    assert "gr9_exp_001" in trouble_by_node
    ts_exp = trouble_by_node["gr9_exp_001"]
    assert ts_exp["stuck_learners_count"] == 1
    assert ts_exp["stuck_learners"][0]["display_name"] == "Mpho Ndlovu"
    wrong_inputs = [w["raw_input"] for w in ts_exp["common_wrong_answers"]]
    assert wrong_inputs[0] == "2,5*10^4"
    assert "TEACHER_WRONG_SHOULD_NOT_APPEAR" not in wrong_inputs


# ---------------------------------------------------------------------------
# 4. Activity, Time vs Accuracy Quadrants, Soft Integrity + Batch-Entry Context
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_activity_quadrants_soft_integrity_and_batch_entry_context(
    async_client: AsyncClient,
    db_session: AsyncSession,
) -> None:
    """GET /v1/teacher/activity classifies all 5 quadrants and produces soft integrity + batch-entry context."""
    teacher_id = uuid.uuid4()
    s_fluent_integrity = uuid.uuid4()
    s_methodical = uuid.uuid4()
    s_rushing = uuid.uuid4()
    s_struggling = uuid.uuid4()
    s_insufficient = uuid.uuid4()

    db_session.add_all(
        [
            Profile(id=teacher_id, display_name="Educator", enrolled_grade=9, role="teacher"),
            Profile(id=s_fluent_integrity, display_name="A. Fluent Fast", enrolled_grade=9, role="student"),
            Profile(id=s_methodical, display_name="B. Methodical", enrolled_grade=9, role="student"),
            Profile(id=s_rushing, display_name="C. Rushing", enrolled_grade=9, role="student"),
            Profile(id=s_struggling, display_name="D. Struggling", enrolled_grade=9, role="student"),
            Profile(id=s_insufficient, display_name="E. Insufficient", enrolled_grade=9, role="student"),
        ]
    )

    now_utc = utc_now()
    base_ts = now_utc - timedelta(hours=3)
    # Use gr9_exp_004 which has target_seconds_per_item = 60 s (or multi-student median ~45 s)
    node_id = "gr9_exp_004"

    # A. Fluent + soft integrity review + paper-first batch entry (4 fast unassisted correct, 6s each, 10s apart)
    for i in range(4):
        _add_event(
            db_session,
            learner_id=s_fluent_integrity,
            node_id=node_id,
            ts=base_ts + timedelta(seconds=i * 10),  # 3 batch_entry_bursts (<= 15s apart)
            evaluation_status=EvaluationStatusEnum.CORRECT.value,
            raw_input=f"x^{i + 2}",
            response_time_ms=6_000,  # 6 s < 35% of benchmark (~40-60 s)
            hint_assisted=False,
        )

    # B. Methodical: slow (70s) & high accuracy (100%) + Socratic recovery
    for i in range(4):
        _add_event(
            db_session,
            learner_id=s_methodical,
            node_id=node_id,
            ts=base_ts + timedelta(minutes=i * 3),
            evaluation_status=EvaluationStatusEnum.CORRECT.value,
            fsm_state=(
                FSMStateEnum.S3_TRANSFER_PROBLEM.value
                if i == 3
                else FSMStateEnum.COMPLETED.value
            ),
            response_time_ms=70_000,
        )

    # C. Rushing: fast (15s) & low accuracy (25%)
    for i in range(4):
        _add_event(
            db_session,
            learner_id=s_rushing,
            node_id=node_id,
            ts=base_ts + timedelta(minutes=i * 2),
            evaluation_status=(
                EvaluationStatusEnum.CORRECT.value
                if i == 0
                else EvaluationStatusEnum.INCORRECT.value
            ),
            fsm_state=(
                FSMStateEnum.S1_SOCRATIC_RETRY.value
                if i == 1
                else FSMStateEnum.S0_ACTIVE.value
            ),
            response_time_ms=15_000,
        )

    # D. Struggling: slow (85s) & low accuracy (25%)
    for i in range(4):
        _add_event(
            db_session,
            learner_id=s_struggling,
            node_id=node_id,
            ts=base_ts + timedelta(minutes=i * 3),
            evaluation_status=(
                EvaluationStatusEnum.CORRECT.value
                if i == 0
                else EvaluationStatusEnum.INCORRECT.value
            ),
            fsm_state=(
                FSMStateEnum.S2_SOCRATIC_GUIDED.value
                if i == 2
                else FSMStateEnum.S0_ACTIVE.value
            ),
            response_time_ms=85_000,
            hint_assisted=(i == 2),
        )

    # E. Insufficient data: only 2 attempts
    for i in range(2):
        _add_event(
            db_session,
            learner_id=s_insufficient,
            node_id=node_id,
            ts=base_ts + timedelta(minutes=i),
            evaluation_status=EvaluationStatusEnum.CORRECT.value,
            response_time_ms=40_000,
        )

    # Teacher ultra-fast 1s attempts must NOT skew class median!
    for i in range(20):
        _add_event(
            db_session,
            learner_id=teacher_id,
            node_id=node_id,
            ts=base_ts + timedelta(seconds=i * 5),
            evaluation_status=EvaluationStatusEnum.CORRECT.value,
            response_time_ms=1_000,
        )

    await db_session.commit()

    teacher_headers = {"Authorization": f"Bearer {_make_token(teacher_id, 'teacher', 'Educator')}"}
    resp = await async_client.get(
        "/v1/teacher/activity", params={"days": 7, "grade": 9}, headers=teacher_headers
    )
    assert resp.status_code == 200
    data = resp.json()

    assert data["total_students"] == 5
    by_name = {r["display_name"]: r for r in data["learners"]}
    assert "Educator" not in by_name

    assert by_name["A. Fluent Fast"]["quadrant"] == "fluent"
    assert by_name["B. Methodical"]["quadrant"] == "methodical"
    assert by_name["C. Rushing"]["quadrant"] == "rushing"
    assert by_name["D. Struggling"]["quadrant"] == "struggling"
    assert by_name["E. Insufficient"]["quadrant"] == "insufficient_data"

    # Soft integrity review indicator with paper-first batch entry context
    fluent_row = by_name["A. Fluent Fast"]
    assert fluent_row["integrity_review_suggested"] is True
    assert fluent_row["batch_entry_bursts"] == 3
    assert fluent_row["integrity_context"] is not None
    assert "paper-first batch entry" in fluent_row["integrity_context"].lower()
    assert "exercise-book" in fluent_row["integrity_context"].lower()
    assert "cheat" not in fluent_row["integrity_context"].lower()
    assert len(fluent_row["bookwork_spot_checks"]) == 2
    assert fluent_row["bookwork_spot_checks"][0]["node_id"] == node_id

    # Socratic retries & recoveries verified
    assert by_name["B. Methodical"]["socratic_recoveries"] == 1
    assert by_name["C. Rushing"]["socratic_retries"] == 1
    assert by_name["D. Struggling"]["socratic_retries"] == 1


# ---------------------------------------------------------------------------
# 5. Educator Leaderboard (week vs term, all 4 sort_by modes, teacher excluded)
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_educator_leaderboard_windows_sorts_and_teacher_exclusion(
    async_client: AsyncClient,
    db_session: AsyncSession,
) -> None:
    """GET /v1/teacher/leaderboard ranks only students across week/term and all 4 sort keys."""
    teacher_id = uuid.uuid4()
    s_mastery = uuid.uuid4()
    s_recover = uuid.uuid4()
    s_term_xp = uuid.uuid4()

    db_session.add_all(
        [
            Profile(id=teacher_id, display_name="Teacher Leader", enrolled_grade=9, total_xp=5000, role="teacher"),
            Profile(id=s_mastery, display_name="Zanele", enrolled_grade=9, total_xp=200, role="student"),
            Profile(id=s_recover, display_name="Kabelo", enrolled_grade=9, total_xp=150, role="student"),
            Profile(id=s_term_xp, display_name="Nadia", enrolled_grade=9, total_xp=900, role="student"),
        ]
    )

    now_utc = utc_now()
    # Teacher has 5 mastered nodes + massive XP (must be excluded)
    for nid in ("gr9_num_001", "gr9_num_002", "gr9_num_003", "gr9_int_001", "gr9_int_002"):
        db_session.add(
            LearnerNodeState(
                learner_id=teacher_id, node_id=nid, status=NodeStatusEnum.MASTERED.value
            )
        )
    _add_event(db_session, learner_id=teacher_id, node_id="gr9_num_001", ts=now_utc - timedelta(hours=1), xp_awarded=500)

    # Zanele: 3 mastered nodes, 3-day streak
    for nid in ("gr9_num_001", "gr9_num_002", "gr9_num_003"):
        db_session.add(
            LearnerNodeState(
                learner_id=s_mastery, node_id=nid, status=NodeStatusEnum.MASTERED.value
            )
        )
    for d_off in range(3):
        _add_event(
            db_session,
            learner_id=s_mastery,
            node_id="gr9_num_001",
            ts=now_utc - timedelta(days=d_off),
            xp_awarded=20,
        )

    # Kabelo: 2 Socratic recoveries this week
    for i in range(2):
        _add_event(
            db_session,
            learner_id=s_recover,
            node_id="gr9_int_001",
            ts=now_utc - timedelta(hours=i + 1),
            fsm_state=FSMStateEnum.S3_TRANSFER_PROBLEM.value,
            evaluation_status=EvaluationStatusEnum.CORRECT.value,
            xp_awarded=15,
        )

    # Nadia: huge XP 30 days ago (term window only, 0 XP in week window)
    _add_event(
        db_session,
        learner_id=s_term_xp,
        node_id="gr9_exp_001",
        ts=now_utc - timedelta(days=30),
        xp_awarded=450,
    )

    await db_session.commit()
    teacher_headers = {"Authorization": f"Bearer {_make_token(teacher_id, 'teacher', 'Teacher')}"}

    # Sort by mastered_nodes
    r_m = await async_client.get(
        "/v1/teacher/leaderboard",
        params={"window": "week", "sort_by": "mastered_nodes", "grade": 9},
        headers=teacher_headers,
    )
    assert r_m.status_code == 200
    entries_m = r_m.json()["entries"]
    assert len(entries_m) == 3
    assert all(e["display_name"] != "Teacher Leader" for e in entries_m)
    assert entries_m[0]["display_name"] == "Zanele"

    # Sort by socratic_recoveries
    r_s = await async_client.get(
        "/v1/teacher/leaderboard",
        params={"window": "week", "sort_by": "socratic_recoveries", "grade": 9},
        headers=teacher_headers,
    )
    assert r_s.status_code == 200
    assert r_s.json()["entries"][0]["display_name"] == "Kabelo"

    # Sort by xp across week vs term
    r_xp_week = await async_client.get(
        "/v1/teacher/leaderboard",
        params={"window": "week", "sort_by": "xp", "grade": 9},
        headers=teacher_headers,
    )
    assert r_xp_week.json()["entries"][0]["display_name"] == "Zanele"

    r_xp_term = await async_client.get(
        "/v1/teacher/leaderboard",
        params={"window": "term", "sort_by": "xp", "grade": 9},
        headers=teacher_headers,
    )
    assert r_xp_term.json()["entries"][0]["display_name"] == "Nadia"
    assert r_xp_term.json()["entries"][0]["xp"] == 450


# ---------------------------------------------------------------------------
# 6. Learner Detail + Email-Ready Parent Summary (SA Decimal Commas)
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_learner_detail_and_sa_parent_email(
    async_client: AsyncClient,
    db_session: AsyncSession,
) -> None:
    """GET /v1/teacher/learners/{id} returns timeline, overrides, mastered nodes, and SA CAPS parent email."""
    teacher_id = uuid.uuid4()
    learner_id = uuid.uuid4()

    db_session.add(
        Profile(
            id=learner_id,
            display_name="Sipho Khumalo",
            enrolled_grade=9,
            total_xp=1250,
            role="student",
            email="sipho@harvestschools.org.za",
        )
    )
    db_session.add(
        LearnerNodeState(
            learner_id=learner_id,
            node_id="gr9_num_001",
            status=NodeStatusEnum.MASTERED.value,
            fsrs_stability=12.0,
            last_reviewed_at=utc_now() - timedelta(days=1),
            next_due_at=utc_now() + timedelta(days=11),
        )
    )
    db_session.add(
        LearnerStrandOverride(
            learner_id=learner_id,
            macro_strand=MacroStrandEnum.NUMBERS_ALGEBRA.value,
            override_max_grade=10,
            granted_by_teacher_id=teacher_id,
        )
    )

    now_utc = utc_now()
    # 7 correct + 1 incorrect = 87,5% accuracy; total 8 * 45 000 ms = 6,0 minutes
    for i in range(8):
        _add_event(
            db_session,
            learner_id=learner_id,
            node_id="gr9_exp_001",
            ts=now_utc - timedelta(hours=i + 1),
            evaluation_status=(
                EvaluationStatusEnum.INCORRECT.value
                if i == 0
                else EvaluationStatusEnum.CORRECT.value
            ),
            xp_awarded=0 if i == 0 else 15,
            response_time_ms=45_000,
        )
    await db_session.commit()

    teacher_headers = {"Authorization": f"Bearer {_make_token(teacher_id, 'teacher', 'Ms Naidoo')}"}
    resp = await async_client.get(
        f"/v1/teacher/learners/{learner_id}",
        params={"days": 7},
        headers=teacher_headers,
    )
    assert resp.status_code == 200
    data = resp.json()

    assert data["profile"]["display_name"] == "Sipho Khumalo"
    assert len(data["mastered_nodes"]) == 1
    assert len(data["strand_overrides"]) == 1
    assert data["strand_overrides"][0]["override_max_grade"] == 10
    assert len(data["recent_timeline"]) == 8

    email = data["parent_email"]
    assert email["channel"] == "email"
    assert "Harvest Combined School" in email["subject"]
    assert "Harvest Combined School" in email["body"]
    assert "exercise-book" in email["body"].lower() or "exercise book" in email["body"].lower()
    assert "87,5%" in email["body"]
    assert "6,0 minutes" in email["body"]
    assert "1 250 XP" in email["body"]
    assert "whatsapp" not in email["body"].lower()
    assert "colleague" not in email["body"].lower()


# ---------------------------------------------------------------------------
# 7. Print Studio Pack Generation on Compiled Grade 9 Node
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_print_studio_pack_generation_on_compiled_grade9_node(
    async_client: AsyncClient,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """GET /v1/teacher/curriculum/nodes/{id}/pack works even when inspector endpoints are disabled."""
    monkeypatch.setenv("ENABLE_INSPECTOR_ENDPOINTS", "false")
    monkeypatch.setenv("REQUIRE_AUTH", "true")
    get_settings.cache_clear()

    teacher_id = uuid.uuid4()
    teacher_headers = {"Authorization": f"Bearer {_make_token(teacher_id, 'teacher', 'Ms Naidoo')}"}

    resp = await async_client.get(
        "/v1/teacher/curriculum/nodes/gr9_exp_001/pack",
        params={"kp": 1, "count": 4, "seed": 101},
        headers=teacher_headers,
    )
    assert resp.status_code == 200
    pack = resp.json()

    assert pack["node_id"] == "gr9_exp_001"
    assert pack["kp"] == 1
    assert pack["count"] == 4
    assert pack["lesson_markdown"] is not None
    assert len(pack["lesson_markdown"]) > 50

    assert len(pack["worksheet_items"]) == 4
    assert len(pack["memo_items"]) == 4

    prompts = [item["prompt_sa_latex"] for item in pack["worksheet_items"]]
    assert len(set(prompts)) == 4  # Distinct procedural variants

    # Worksheet items must never leak canonical answers
    for w_item in pack["worksheet_items"]:
        assert "canonical_answers_sa" not in w_item
        assert "final_answer_sa" not in w_item
        assert "correct_option_id" not in w_item

    # Memo items carry canonical SA answers and worked steps
    for m_item in pack["memo_items"]:
        assert len(m_item["canonical_answers_sa"]) >= 1
        assert m_item["final_answer_sa"]


@pytest.mark.asyncio
async def test_print_studio_multi_kp_pack_and_validation(
    async_client: AsyncClient,
) -> None:
    """Multi-KP packs combine KP 1..4 in order with matching item numbering and enforce 1..40 total bounds."""
    teacher_id = uuid.uuid4()
    teacher_headers = {"Authorization": f"Bearer {_make_token(teacher_id, 'teacher', 'Ms Naidoo')}"}

    resp = await async_client.get(
        "/v1/teacher/curriculum/nodes/gr9_exp_001/pack",
        params={"kp1": 2, "kp2": 1, "kp3": 3, "kp4": 1, "seed": 101},
        headers=teacher_headers,
    )
    assert resp.status_code == 200
    pack = resp.json()

    assert pack["count"] == 7
    assert pack["kp"] == 1
    assert pack["kp_counts"] == {"1": 2, "2": 1, "3": 3, "4": 1}
    assert [item["item_number"] for item in pack["worksheet_items"]] == [1, 2, 3, 4, 5, 6, 7]
    assert [item["item_number"] for item in pack["memo_items"]] == [1, 2, 3, 4, 5, 6, 7]
    assert [item["kp"] for item in pack["worksheet_items"]] == [1, 1, 2, 3, 3, 3, 4]
    assert [item["kp"] for item in pack["memo_items"]] == [1, 1, 2, 3, 3, 3, 4]

    # Validation: all-zero multi-KP request returns 422
    zero_resp = await async_client.get(
        "/v1/teacher/curriculum/nodes/gr9_exp_001/pack",
        params={"kp1": 0, "kp2": 0, "kp3": 0, "kp4": 0},
        headers=teacher_headers,
    )
    assert zero_resp.status_code == 422

    # Validation: total > 40 returns 422
    too_many_resp = await async_client.get(
        "/v1/teacher/curriculum/nodes/gr9_exp_001/pack",
        params={"kp1": 15, "kp2": 15, "kp3": 15},
        headers=teacher_headers,
    )
    assert too_many_resp.status_code == 422


@pytest.mark.asyncio
async def test_print_studio_strict_mcq_gating_on_non_mcq_items(
    async_client: AsyncClient,
) -> None:
    """Non-single_select_mcq items never expose mc_options, correct_option_id, or Option prefixes."""
    teacher_id = uuid.uuid4()
    teacher_headers = {"Authorization": f"Bearer {_make_token(teacher_id, 'teacher', 'Ms Naidoo')}"}

    resp = await async_client.get(
        "/v1/teacher/curriculum/nodes/gr9_exp_004/pack",
        params={"kp": 3, "count": 2, "seed": 1},
        headers=teacher_headers,
    )
    assert resp.status_code == 200
    pack = resp.json()
    assert pack["count"] == 2

    for w_item, m_item in zip(pack["worksheet_items"], pack["memo_items"], strict=True):
        assert w_item["ui_input_type"] != "single_select_mcq"
        assert w_item["mc_options"] is None
        assert m_item["correct_option_id"] is None
        assert m_item["correct_option_label"] is None
        assert not re.match(r"^(?:Option\s+)?[A-D]:", m_item["final_answer_sa"])


@pytest.mark.asyncio
async def test_print_studio_balanced_prose_latex_and_genuine_mcq_retention(
    async_client: AsyncClient,
) -> None:
    """Prose steps keep balanced '$' delimiters without breaking inline math, while true MCQs keep mc_options."""
    from app.api.teacher import _format_single_equals_steps, _unescaped_dollar_positions

    teacher_id = uuid.uuid4()
    teacher_headers = {"Authorization": f"Bearer {_make_token(teacher_id, 'teacher', 'Ms Naidoo')}"}

    # Check gr9_num_001 KP 1 and KP 3 for balanced '$' delimiters in every worked step
    for kp_val in (1, 3):
        resp = await async_client.get(
            "/v1/teacher/curriculum/nodes/gr9_num_001/pack",
            params={"kp": kp_val, "count": 6, "seed": 1},
            headers=teacher_headers,
        )
        assert resp.status_code == 200
        pack = resp.json()
        for w_item, m_item in zip(pack["worksheet_items"], pack["memo_items"], strict=True):
            if w_item["ui_input_type"] == "single_select_mcq":
                assert w_item["mc_options"] is not None
                assert len(w_item["mc_options"]) >= 2
            else:
                assert w_item["mc_options"] is None
                assert m_item["correct_option_id"] is None
                assert m_item["correct_option_label"] is None
            for step in m_item["worked_steps_sa"]:
                assert len(_unescaped_dollar_positions(step)) % 2 == 0, f"Unbalanced $: {step!r}"
                assert not step.startswith("= +$"), f"Broken inline math split: {step!r}"

    # Verify genuine single_select_mcq items retain mc_options and correct option fields
    mcq_resp = await async_client.get(
        "/v1/teacher/curriculum/nodes/gr9_ssg_003/pack",
        params={"kp": 1, "count": 4, "seed": 1},
        headers=teacher_headers,
    )
    assert mcq_resp.status_code == 200
    mcq_pack = mcq_resp.json()
    assert any(item["ui_input_type"] == "single_select_mcq" for item in mcq_pack["worksheet_items"])
    for w_item, m_item in zip(mcq_pack["worksheet_items"], mcq_pack["memo_items"], strict=True):
        if w_item["ui_input_type"] == "single_select_mcq":
            assert w_item["mc_options"] is not None and len(w_item["mc_options"]) >= 2
            assert m_item["correct_option_id"] is not None
            assert m_item["correct_option_label"] is not None

    # Direct unit checks for _format_single_equals_steps
    prose_line = (
        "No real number multiplied by itself can give a negative value because "
        "$(-) \\times (-) = +$ and $(+) \\times (+) = +$."
    )
    assert _format_single_equals_steps([prose_line]) == [prose_line]
    assert _format_single_equals_steps(["MT = MS  (Given)"]) == ["MT = MS  (Given)"]
    assert _format_single_equals_steps(["Unmatched $x = 1 = 2"]) == ["Unmatched $x = 1 = 2"]
    assert _format_single_equals_steps(["a = b = c"]) == ["a = b", "= c"]
    assert _format_single_equals_steps(["$2(x + 3) = 2x + 6 = 10$"]) == [
        "$2(x + 3) = 2x + 6$",
        "$= 10$",
    ]


@pytest.mark.asyncio
async def test_print_studio_geometry_proof_json_and_pipe_answers_cleaned(
    async_client: AsyncClient,
) -> None:
    """Geometry proof JSON arrays and pipe-delimited value|reason answers render cleanly without raw JSON, pipes, or duplicate reasons."""
    from app.api.teacher import _final_answer_has_reason, _split_and_format_pipe_answer

    teacher_id = uuid.uuid4()
    teacher_headers = {"Authorization": f"Bearer {_make_token(teacher_id, 'teacher', 'Ms Naidoo')}"}

    for node_id, kp_val in (
        ("gr9_ssg_003", 2),
        ("gr9_ssg_003", 3),
        ("gr9_ssg_003", 4),
        ("gr9_ssg_004", 4),
    ):
        resp = await async_client.get(
            f"/v1/teacher/curriculum/nodes/{node_id}/pack",
            params={"kp": kp_val, "count": 4, "seed": 1},
            headers=teacher_headers,
        )
        assert resp.status_code == 200
        pack = resp.json()
        for m_item in pack["memo_items"]:
            final_ans = m_item["final_answer_sa"]
            assert "row_id" not in final_ans
            assert not final_ans.lstrip().startswith("[{")
            assert "|" not in final_ans
            # Check no duplicated reason in parentheses or brackets
            assert final_ans.count("≡ △s") <= 1
            assert not re.search(r"\(([^()]+)\)\s*[\(\[]\1[\)\]]", final_ans)
            for can_ans in m_item["canonical_answers_sa"]:
                assert "row_id" not in can_ans
                assert not can_ans.lstrip().startswith("[{")
                assert "|" not in can_ans

    # Direct unit checks for pipe formatting and reason deduplication
    formatted_unicode, has_reason = _split_and_format_pipe_answer("11|≡ △s", "statement_reason_picker")
    assert has_reason is True
    assert "|" not in formatted_unicode
    assert _final_answer_has_reason(formatted_unicode, "≡ △s") is True

    formatted_latex, has_latex_reason = _split_and_format_pipe_answer(
        r"11|\equiv \triangle s", "statement_reason_picker"
    )
    assert has_latex_reason is True
    assert "|" not in formatted_latex
    assert _final_answer_has_reason(formatted_latex, "≡ △s") is True

    formatted_sim, has_sim_reason = _split_and_format_pipe_answer(
        "62° | ||| △s", "statement_reason_picker"
    )
    assert has_sim_reason is True
    assert "|" not in formatted_sim
    assert _final_answer_has_reason(formatted_sim, "||| △s") is True


@pytest.mark.asyncio
async def test_print_studio_sketch_solution_visual_mcq_dedup_and_sa_coordinates(
    async_client: AsyncClient,
) -> None:
    """Print Studio exposes sketch solution_visual_spec on Memo only, deduplicates MCQ letters, and wraps SA coordinates."""
    from types import SimpleNamespace

    from app.api.teacher import (
        _format_mcq_final_answer,
        _format_single_coordinate_pair_answer,
    )
    from generators.grade9._cartesian_layout import validate_cartesian_spec

    teacher_id = uuid.uuid4()
    teacher_headers = {"Authorization": f"Bearer {_make_token(teacher_id, 'teacher', 'Ms Naidoo')}"}

    # 1. gr9_pfa_016 multi-KP pack covers coordinate math_input (KP1-4), MCQs (KP4), and Option B sketching (KP4)
    resp = await async_client.get(
        "/v1/teacher/curriculum/nodes/gr9_pfa_016/pack",
        params={"kp1": 2, "kp2": 3, "kp3": 2, "kp4": 6, "seed": 1},
        headers=teacher_headers,
    )
    assert resp.status_code == 200
    pack = resp.json()
    assert pack["count"] == 13

    sketch_count = 0
    mcq_count = 0
    coord_count = 0
    saw_fails_origin = False

    for w_item, m_item in zip(pack["worksheet_items"], pack["memo_items"], strict=True):
        # Worksheet must never expose solution_visual_spec
        assert "solution_visual_spec" not in w_item

        ui_type = w_item["ui_input_type"]
        if ui_type == "sketch_with_self_check":
            sketch_count += 1
            # Worksheet stays 100% spoiler-free; Memo gets validated Cartesian solution graph
            assert w_item["diagram_spec"] is None
            sol_spec = m_item["solution_visual_spec"]
            assert isinstance(sol_spec, dict)
            assert sol_spec.get("kind") == "cartesian"
            assert validate_cartesian_spec(sol_spec) == []
        else:
            # Non-sketching items keep Memo uncluttered
            assert m_item["solution_visual_spec"] is None

        if ui_type == "single_select_mcq":
            mcq_count += 1
            opt_id = m_item["correct_option_id"]
            opt_lbl = m_item["correct_option_label"]
            assert opt_id in {"A", "B", "C", "D"}
            assert opt_lbl is not None
            final_ans = m_item["final_answer_sa"]
            assert final_ans == f"Option {opt_id}: {opt_lbl}"
            # Never duplicate the option letter (e.g. "Option C C: Line C" or "Option C: C:")
            assert not re.match(rf"^Option\s+{opt_id}\s+{opt_id}\b", final_ans)
            assert not re.match(rf"^Option\s+{opt_id}:\s*{opt_id}\s*:", final_ans)
            if "Dual-Intercept Method alone because both intercepts" in w_item["prompt_sa_latex"]:
                saw_fails_origin = True
                assert "- $A$:" not in w_item["prompt_sa_latex"]
                assert "- A:" not in w_item["prompt_sa_latex"]
                assert len(w_item["mc_options"] or []) == 4

        elif ui_type == "math_input":
            coord_count += 1
            final_ans = m_item["final_answer_sa"]
            assert re.fullmatch(r"\([^;]+ ; [^;]+\)", final_ans), (
                f"Expected SA parenthesised coordinate '(x ; y)', got {final_ans!r}"
            )
            assert m_item["canonical_answers_sa"] == [final_ans]

    assert sketch_count >= 1
    assert mcq_count >= 2
    assert coord_count >= 7
    assert saw_fails_origin is True

    # 2. Verify another Wave 6 sketching node (gr9_pfa_015 KP 4) also exposes solution_visual_spec on Memo only
    resp_15 = await async_client.get(
        "/v1/teacher/curriculum/nodes/gr9_pfa_015/pack",
        params={"kp": 4, "count": 4, "seed": 2},
        headers=teacher_headers,
    )
    assert resp_15.status_code == 200
    pack_15 = resp_15.json()
    sketches_15 = [
        (w, m)
        for w, m in zip(pack_15["worksheet_items"], pack_15["memo_items"], strict=True)
        if w["ui_input_type"] == "sketch_with_self_check"
    ]
    assert len(sketches_15) >= 1
    for w_item, m_item in sketches_15:
        assert w_item["diagram_spec"] is None
        assert isinstance(m_item["solution_visual_spec"], dict)
        assert validate_cartesian_spec(m_item["solution_visual_spec"]) == []

    # 3. Non-coordinate multi-part and two-box-bounds answers must NOT be wrapped in coordinate parentheses
    for node_id in ("gr9_num_002", "gr9_rat_001"):
        r_non_coord = await async_client.get(
            f"/v1/teacher/curriculum/nodes/{node_id}/pack",
            params={"kp": 1, "count": 2, "seed": 1},
            headers=teacher_headers,
        )
        assert r_non_coord.status_code == 200
        for m_item in r_non_coord.json()["memo_items"]:
            assert not m_item["final_answer_sa"].startswith("("), (
                f"{node_id} should not be wrapped in coordinate parens: {m_item['final_answer_sa']!r}"
            )
            assert m_item["solution_visual_spec"] is None

    # 4. Direct unit checks for MCQ and coordinate helpers
    assert _format_mcq_final_answer("C", "Line $C$") == "Option C: Line $C$"
    assert _format_mcq_final_answer("C", "C: Line $C$") == "Option C: Line $C$"
    assert _format_mcq_final_answer("A", "Option A: Line $A$") == "Option A: Line $A$"
    assert _format_mcq_final_answer("D", "Option B (Compound Interest)") == (
        "Option D: Option B (Compound Interest)"
    )

    coord_bundle = SimpleNamespace(
        seed_parameters={"target_x": 4, "target_y": -4},
        worked_example=None,
        prompt_sa_latex="Find the intercept in $(x\\ ;\\ y)$ form.",
    )
    assert (
        _format_single_coordinate_pair_answer(
            ["4", "-4"], ui_input_type="math_input", bundle=coord_bundle
        )
        == "(4 ; -4)"
    )
    assert (
        _format_single_coordinate_pair_answer(
            ["3;0"], ui_input_type="math_input", bundle=coord_bundle
        )
        == "(3 ; 0)"
    )
    assert (
        _format_single_coordinate_pair_answer(
            ["-1 ; 1"], ui_input_type="math_input", bundle=coord_bundle
        )
        == "(-1 ; 1)"
    )
    assert (
        _format_single_coordinate_pair_answer(
            ["69", "115"], ui_input_type="multi_part_inputs", bundle=coord_bundle
        )
        is None
    )
    non_coord_bundle = SimpleNamespace(
        seed_parameters={},
        worked_example=None,
        prompt_sa_latex="Solve for both values of $x$.",
    )
    assert (
        _format_single_coordinate_pair_answer(
            ["-2", "5"], ui_input_type="math_input", bundle=non_coord_bundle
        )
        is None
    )


# ---------------------------------------------------------------------------
# 8. Teacher God Mode Answer + Reset-Self (Independent of Inspector Flag)
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_teacher_god_mode_answer_and_reset_self(
    async_client: AsyncClient,
    db_session: AsyncSession,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Teacher God Mode works with inspector disabled and reset-self never touches any student."""
    monkeypatch.setenv("ENABLE_INSPECTOR_ENDPOINTS", "false")
    monkeypatch.setenv("REQUIRE_AUTH", "true")
    get_settings.cache_clear()

    teacher_id = uuid.uuid4()
    student_id = uuid.uuid4()
    db_session.add_all(
        [
            Profile(
                id=teacher_id,
                display_name="Ms Naidoo",
                enrolled_grade=9,
                total_xp=320,
                role="teacher",
                email="ms.naidoo@harvestschools.org.za",
            ),
            Profile(
                id=student_id,
                display_name="Thabo Mokoena",
                enrolled_grade=9,
                total_xp=180,
                role="student",
                email="thabo@harvestschools.org.za",
            ),
        ]
    )

    teacher_prob_id = uuid.uuid4()
    student_prob_id = uuid.uuid4()
    db_session.add_all(
        [
            ActiveProblemSession(
                problem_instance_id=teacher_prob_id,
                learner_id=teacher_id,
                node_id="gr9_exp_001",
                cognitive_level=1,
                fsm_state=FSMStateEnum.S0_ACTIVE.value,
                seed_parameters={"seed": 101},
                canonical_solution_server_only={
                    "canonical_expr_strings": ["3.5*10**4"],
                    "ui_input_type": "math_input",
                    "solution_steps_sa_latex": ["3.5 \\times 10^{4}"],
                },
                required_ast_form="ANY_EQUIVALENT",
            ),
            ActiveProblemSession(
                problem_instance_id=student_prob_id,
                learner_id=student_id,
                node_id="gr9_exp_001",
                cognitive_level=1,
                fsm_state=FSMStateEnum.S0_ACTIVE.value,
                seed_parameters={"seed": 202},
                canonical_solution_server_only={
                    "canonical_expr_strings": ["4.2*10**3"],
                    "ui_input_type": "math_input",
                },
                required_ast_form="ANY_EQUIVALENT",
            ),
            LearnerNodeState(
                learner_id=teacher_id,
                node_id="gr9_num_001",
                status=NodeStatusEnum.MASTERED.value,
            ),
            LearnerNodeState(
                learner_id=student_id,
                node_id="gr9_num_001",
                status=NodeStatusEnum.MASTERED.value,
            ),
        ]
    )
    _add_event(db_session, learner_id=teacher_id, node_id="gr9_num_001", ts=utc_now(), xp_awarded=20)
    _add_event(db_session, learner_id=student_id, node_id="gr9_num_001", ts=utc_now(), xp_awarded=20)
    await db_session.commit()

    teacher_headers = {"Authorization": f"Bearer {_make_token(teacher_id, 'teacher', 'Ms Naidoo')}"}

    # 1. Teacher God Mode answer returns SA-formatted canonical answer (3,5*10^4)
    ans_resp = await async_client.get(
        "/v1/teacher/god-mode/answer",
        params={"problem_instance_id": str(teacher_prob_id)},
        headers=teacher_headers,
    )
    assert ans_resp.status_code == 200
    ans_data = ans_resp.json()
    assert ans_data["canonical_answers"] == ["3,5*10^4"]
    assert ans_data["raw_input"] == "3,5*10^4"

    # 2. Teacher God Mode reset-self clears only teacher rows and resets teacher XP to 0
    reset_resp = await async_client.post(
        "/v1/teacher/god-mode/reset-self",
        headers=teacher_headers,
    )
    assert reset_resp.status_code == 200
    reset_data = reset_resp.json()
    assert reset_data["educator_id"] == str(teacher_id)
    assert reset_data["cleared_active_sessions"] == 1
    assert reset_data["cleared_review_events"] == 1
    assert reset_data["cleared_node_states"] == 1
    assert reset_data["total_xp"] == 0

    db_session.expire_all()
    teacher_profile = await db_session.get(Profile, teacher_id)
    student_profile = await db_session.get(Profile, student_id)
    assert teacher_profile is not None and teacher_profile.total_xp == 0
    assert student_profile is not None and student_profile.total_xp == 180

    # Student session, review event, and mastered state remain completely intact
    assert await db_session.get(ActiveProblemSession, student_prob_id) is not None
    student_events = (
        await db_session.execute(
            select(FSRSReviewEvent).where(FSRSReviewEvent.learner_id == student_id)
        )
    ).scalars().all()
    assert len(student_events) == 1
    student_states = (
        await db_session.execute(
            select(LearnerNodeState).where(LearnerNodeState.learner_id == student_id)
        )
    ).scalars().all()
    assert len(student_states) == 1
