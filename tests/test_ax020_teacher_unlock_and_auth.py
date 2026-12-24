"""AX-020 regression tests: Teacher/Admin prerequisite bypass and Stay-Signed-In JWT duration."""

from __future__ import annotations

import uuid
from collections.abc import Generator
from typing import Any

import jwt
import pytest
from app.config import get_settings
from app.core import auth as auth_core
from app.core.auth import create_access_token, decode_access_token
from app.db.models import ActiveProblemSession, FSMStateEnum, Profile, utc_now
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession


@pytest.fixture(autouse=True)
def _reset_settings_cache() -> Generator[None, None, None]:
    """Ensure cached Settings never leak across tests."""
    get_settings.cache_clear()
    yield
    get_settings.cache_clear()


def _configure_settings(monkeypatch: pytest.MonkeyPatch, **env_vars: str) -> None:
    """Set environment overrides and refresh the Settings singleton."""
    for key, value in env_vars.items():
        monkeypatch.setenv(key, value)
    get_settings.cache_clear()


@pytest.mark.asyncio
async def test_teacher_and_admin_bypass_locked_prerequisites_while_student_remains_blocked(
    async_client: AsyncClient,
    db_session: AsyncSession,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Authenticated teacher/admin bypasses LOCKED prerequisite guard; student stays 403-blocked."""
    _configure_settings(
        monkeypatch,
        REQUIRE_AUTH="true",
        ENABLE_INSPECTOR_ENDPOINTS="false",
    )

    student_id = uuid.uuid4()
    teacher_id = uuid.uuid4()
    admin_id = uuid.uuid4()

    db_session.add_all(
        [
            Profile(
                id=student_id,
                display_name="Grade 9 Learner",
                enrolled_grade=9,
                total_xp=0,
                email="learner@harvestschools.org.za",
                role="student",
            ),
            Profile(
                id=teacher_id,
                display_name="Maths Teacher",
                enrolled_grade=9,
                total_xp=0,
                email="teacher@harvestschools.org.za",
                role="teacher",
            ),
            Profile(
                id=admin_id,
                display_name="Principal Admin",
                enrolled_grade=9,
                total_xp=0,
                email="principal@harvestschools.org.za",
                role="admin",
            ),
        ]
    )
    await db_session.commit()

    student_jwt = create_access_token(
        student_id, "learner@harvestschools.org.za", "student", "Grade 9 Learner"
    )
    teacher_jwt = create_access_token(
        teacher_id, "teacher@harvestschools.org.za", "teacher", "Maths Teacher"
    )
    admin_jwt = create_access_token(
        admin_id, "principal@harvestschools.org.za", "admin", "Principal Admin"
    )

    # 1. Student is strictly blocked on gr9_pat_002 when gr9_pat_001 is not mastered
    student_next = await async_client.get(
        "/v1/practice/next",
        headers={"Authorization": f"Bearer {student_jwt}"},
        params={
            "learner_id": str(student_id),
            "node_id": "gr9_pat_002",
            "cognitive_level": 1,
            "seed": 1,
        },
    )
    assert student_next.status_code == 403
    assert (
        student_next.json()["detail"]
        == "This topic is currently locked. Complete its prerequisites first."
    )

    # Student submit against a forged session on locked gr9_pat_002 is also blocked
    forged_session = ActiveProblemSession(
        problem_instance_id=uuid.uuid4(),
        learner_id=student_id,
        node_id="gr9_pat_002",
        cognitive_level=1,
        fsm_state=FSMStateEnum.S0_ACTIVE.value,
        socratic_step_index=0,
        error_count_in_state=0,
        seed_parameters={"seed": 1},
        canonical_solution_server_only={"canonical_expr_strings": ["10"]},
        required_ast_form="ANY_EQUIVALENT",
    )
    db_session.add(forged_session)
    await db_session.commit()

    student_submit = await async_client.post(
        "/v1/practice/submit",
        headers={"Authorization": f"Bearer {student_jwt}"},
        json={
            "learner_id": str(student_id),
            "problem_instance_id": str(forged_session.problem_instance_id),
            "raw_input": "10",
            "response_time_ms": 1000,
            "event_id": str(uuid.uuid4()),
            "client_timestamp": utc_now().isoformat(),
        },
    )
    assert student_submit.status_code == 403
    assert (
        student_submit.json()["detail"]
        == "This topic is currently locked. Complete its prerequisites first."
    )

    # 2. Authenticated teacher can jump directly to gr9_pat_002 and submit without mastering gr9_pat_001
    teacher_next = await async_client.get(
        "/v1/practice/next",
        headers={"Authorization": f"Bearer {teacher_jwt}"},
        params={
            "learner_id": str(teacher_id),
            "node_id": "gr9_pat_002",
            "cognitive_level": 1,
            "seed": 1,
        },
    )
    assert teacher_next.status_code == 200
    t_body = teacher_next.json()
    assert t_body["node_id"] == "gr9_pat_002"
    assert t_body["problem_instance_id"] is not None

    teacher_submit = await async_client.post(
        "/v1/practice/submit",
        headers={"Authorization": f"Bearer {teacher_jwt}"},
        json={
            "learner_id": str(teacher_id),
            "problem_instance_id": t_body["problem_instance_id"],
            "raw_input": "999999",
            "response_time_ms": 1200,
            "event_id": str(uuid.uuid4()),
            "client_timestamp": utc_now().isoformat(),
        },
    )
    assert teacher_submit.status_code == 200

    # 3. Authenticated admin (e.g., principal@harvestschools.org.za) can jump directly to gr9_pat_002
    admin_next = await async_client.get(
        "/v1/practice/next",
        headers={"Authorization": f"Bearer {admin_jwt}"},
        params={
            "learner_id": str(admin_id),
            "node_id": "gr9_pat_002",
            "cognitive_level": 1,
            "seed": 1,
        },
    )
    assert admin_next.status_code == 200
    assert admin_next.json()["node_id"] == "gr9_pat_002"
    assert admin_next.json()["problem_instance_id"] is not None

    # Admin can also fetch the read-only example for gr9_pat_002
    admin_example = await async_client.get(
        "/v1/practice/example",
        headers={"Authorization": f"Bearer {admin_jwt}"},
        params={"node_id": "gr9_pat_002", "cognitive_level": 1, "seed": 1},
    )
    assert admin_example.status_code == 200
    assert admin_example.json()["node_id"] == "gr9_pat_002"


@pytest.mark.asyncio
async def test_google_auth_remember_me_issues_14_day_jwt_and_defaults_to_short_session(
    async_client: AsyncClient,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """POST /v1/auth/google honors optional remember_me with 14-day exp vs standard short exp."""
    _configure_settings(
        monkeypatch,
        GOOGLE_OAUTH_CLIENT_ID="test-client-id.apps.googleusercontent.com",
        ALLOWED_EMAIL_DOMAIN="harvestschools.org.za",
    )

    claims: dict[str, Any] = {
        "sub": "google-sub-remember-me-001",
        "email": "principal@harvestschools.org.za",
        "email_verified": True,
        "hd": "harvestschools.org.za",
        "name": "Principal Admin",
    }
    monkeypatch.setattr(auth_core, "verify_google_id_token", lambda _tok: claims)

    settings = get_settings()
    standard_seconds = settings.jwt_expire_minutes * 60
    fourteen_days_seconds = 14 * 24 * 60 * 60

    # 1. Backwards-compatible payload omitting remember_me -> standard shorter expiry
    omitted_resp = await async_client.post(
        "/v1/auth/google",
        json={"id_token": "tok-omitted"},
    )
    assert omitted_resp.status_code == 200
    omitted_data = omitted_resp.json()
    assert omitted_data["expires_in"] == standard_seconds
    omitted_claims = jwt.decode(
        omitted_data["access_token"],
        settings.jwt_secret_key,
        algorithms=[settings.jwt_algorithm],
    )
    assert omitted_claims["exp"] - omitted_claims["iat"] == standard_seconds

    # 2. Explicit remember_me=False -> standard shorter expiry
    short_resp = await async_client.post(
        "/v1/auth/google",
        json={"id_token": "tok-short", "remember_me": False},
    )
    assert short_resp.status_code == 200
    short_data = short_resp.json()
    assert short_data["expires_in"] == standard_seconds
    short_claims = jwt.decode(
        short_data["access_token"],
        settings.jwt_secret_key,
        algorithms=[settings.jwt_algorithm],
    )
    assert short_claims["exp"] - short_claims["iat"] == standard_seconds

    # 3. remember_me=True -> 14-day JWT expiry
    long_resp = await async_client.post(
        "/v1/auth/google",
        json={"id_token": "tok-long", "remember_me": True},
    )
    assert long_resp.status_code == 200
    long_data = long_resp.json()
    assert long_data["expires_in"] == fourteen_days_seconds
    long_claims = jwt.decode(
        long_data["access_token"],
        settings.jwt_secret_key,
        algorithms=[settings.jwt_algorithm],
    )
    assert long_claims["exp"] - long_claims["iat"] == fourteen_days_seconds
    assert long_claims["exp"] > short_claims["exp"]

    # Returned 14-day token decodes cleanly and authenticates against /v1/auth/me
    decoded = decode_access_token(long_data["access_token"])
    assert str(decoded.user_id) == long_data["user"]["learner_id"]
    me_resp = await async_client.get(
        "/v1/auth/me",
        headers={"Authorization": f"Bearer {long_data['access_token']}"},
    )
    assert me_resp.status_code == 200
    assert me_resp.json()["email"] == "principal@harvestschools.org.za"

    # 4. Env override JWT_REMEMBER_ME_EXPIRE_MINUTES is respected when remember_me=True
    _configure_settings(
        monkeypatch,
        GOOGLE_OAUTH_CLIENT_ID="test-client-id.apps.googleusercontent.com",
        ALLOWED_EMAIL_DOMAIN="harvestschools.org.za",
        JWT_REMEMBER_ME_EXPIRE_MINUTES="10080",
    )
    custom_resp = await async_client.post(
        "/v1/auth/google",
        json={"id_token": "tok-custom", "remember_me": True},
    )
    assert custom_resp.status_code == 200
    custom_data = custom_resp.json()
    assert custom_data["expires_in"] == 10080 * 60
    custom_claims = jwt.decode(
        custom_data["access_token"],
        get_settings().jwt_secret_key,
        algorithms=[get_settings().jwt_algorithm],
    )
    assert custom_claims["exp"] - custom_claims["iat"] == 10080 * 60
