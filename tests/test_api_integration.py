"""Phase 4 integration tests: FastAPI endpoints, teacher JWT auth, and idempotent offline sync."""

import uuid
from datetime import UTC, datetime

import jwt
import pytest
from app.config import get_settings
from app.db.models import (
    EvaluationStatusEnum,
    FSMStateEnum,
    LearnerNodeState,
    MacroStrandEnum,
    NodeStatusEnum,
    Profile,
)
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession


def _mint_jwt(role: str) -> str:
    settings = get_settings()
    return jwt.encode(
        {"sub": str(uuid.uuid4()), "role": role},
        settings.jwt_secret_key,
        algorithm=settings.jwt_algorithm,
    )


@pytest.mark.asyncio
async def test_healthcheck_and_placement_endpoints(
    async_client: AsyncClient,
    db_session: AsyncSession,
) -> None:
    """Verify /healthz and /v1/placement/* endpoints never leak correct_option_id."""
    health = await async_client.get("/healthz")
    assert health.status_code == 200
    assert health.json()["nodes_loaded"] == 605

    learner_id = uuid.uuid4()
    db_session.add(
        Profile(id=learner_id, display_name="Thabo", enrolled_grade=10, total_xp=0)
    )
    await db_session.commit()

    start_resp = await async_client.post(
        "/v1/placement/session",
        json={"learner_id": str(learner_id)},
    )
    assert start_resp.status_code == 200
    data = start_resp.json()
    assert "current_correct_option_id" not in str(data)
    assert data["enrolled_grade_ceiling"] == 10

    ans_resp = await async_client.post(
        "/v1/placement/answer",
        json={
            "session_id": data["session_id"],
            "node_id": data["question_payload"]["node_id"],
            "selected_option_id": "A",
            "response_time_ms": 2100,
        },
    )
    assert ans_resp.status_code == 200
    assert ans_resp.json()["questions_asked"] == 1


@pytest.mark.asyncio
async def test_practice_submit_and_idempotent_offline_sync(
    async_client: AsyncClient,
    db_session: AsyncSession,
) -> None:
    """Verify server-authoritative practice grading and idempotent /v1/sync/events replay."""
    learner_id = uuid.uuid4()
    db_session.add_all(
        [
            Profile(id=learner_id, display_name="Lerato", enrolled_grade=9, total_xp=0),
            LearnerNodeState(
                learner_id=learner_id,
                node_id="gr8_nor_008",
                status=NodeStatusEnum.UNLOCKED.value,
            ),
        ]
    )
    await db_session.commit()

    next_resp = await async_client.get(
        "/v1/practice/next",
        params={"learner_id": str(learner_id), "node_id": "gr8_nor_008"},
    )
    assert next_resp.status_code == 200
    next_data = next_resp.json()
    assert "canonical_solution" not in str(next_data)
    problem_id = next_data["problem_instance_id"]

    # 1. Submit Anglo decimal point -> FORMAT_INTERCEPT with 0 XP and S0_ACTIVE unchanged
    fmt_event_id = uuid.uuid4()
    fmt_resp = await async_client.post(
        "/v1/practice/submit",
        json={
            "learner_id": str(learner_id),
            "problem_instance_id": problem_id,
            "raw_input": "3.14",
            "response_time_ms": 1500,
            "event_id": str(fmt_event_id),
            "client_timestamp": datetime.now(UTC).isoformat(),
        },
    )
    assert fmt_resp.status_code == 200
    assert fmt_resp.json()["evaluation_status"] == EvaluationStatusEnum.FORMAT_INTERCEPT.value
    assert fmt_resp.json()["fsm_state"] == FSMStateEnum.S0_ACTIVE.value
    assert fmt_resp.json()["xp_delta"] == 0

    # 2. Replay the same event_id via /v1/sync/events twice -> idempotently deduplicated
    sync_payload = {
        "learner_id": str(learner_id),
        "events": [
            {
                "learner_id": str(learner_id),
                "problem_instance_id": problem_id,
                "raw_input": "3.14",
                "response_time_ms": 1500,
                "event_id": str(fmt_event_id),
                "client_timestamp": datetime.now(UTC).isoformat(),
            }
        ],
    }
    sync_resp = await async_client.post("/v1/sync/events", json=sync_payload)
    assert sync_resp.status_code == 200
    assert str(fmt_event_id) in sync_resp.json()["skipped_duplicate_ids"]


@pytest.mark.asyncio
async def test_teacher_grade_override_requires_teacher_jwt(
    async_client: AsyncClient,
    db_session: AsyncSession,
) -> None:
    """Verify learner JWT is rejected (403) and teacher JWT unlocks override ceiling."""
    learner_id = uuid.uuid4()
    teacher_id = uuid.uuid4()
    db_session.add(
        Profile(id=learner_id, display_name="Sipho", enrolled_grade=9, total_xp=0)
    )
    await db_session.commit()

    student_token = _mint_jwt("student")
    forbidden_resp = await async_client.put(
        f"/v1/teacher/learners/{learner_id}/grade-override",
        headers={"Authorization": f"Bearer {student_token}"},
        json={
            "macro_strand": MacroStrandEnum.FUNCTIONS_PATTERNS_CALCULUS.value,
            "override_max_grade": 10,
            "teacher_id": str(teacher_id),
        },
    )
    assert forbidden_resp.status_code == 403

    teacher_token = _mint_jwt("teacher")
    ok_resp = await async_client.put(
        f"/v1/teacher/learners/{learner_id}/grade-override",
        headers={"Authorization": f"Bearer {teacher_token}"},
        json={
            "macro_strand": MacroStrandEnum.FUNCTIONS_PATTERNS_CALCULUS.value,
            "override_max_grade": 10,
            "teacher_id": str(teacher_id),
        },
    )
    assert ok_resp.status_code == 200
    assert ok_resp.json()["effective_grade_ceiling"] == 10
