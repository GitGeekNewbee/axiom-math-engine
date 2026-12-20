"""Batch 1B (P0.1) tests: @harvestschools.org.za Google OIDC auth, guards, gating, and fail-closed config."""

from __future__ import annotations

import uuid
from collections.abc import Generator
from typing import Any

import jwt
import pytest
from app.config import DEFAULT_DEV_JWT_SECRET, Settings, get_settings
from app.core import auth as auth_core
from app.core.auth import create_access_token, decode_access_token
from app.db.models import (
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


# ---------------------------------------------------------------------------
# 1 & 2. POST /v1/auth/google — Domain Enforcement, Role Assignment & Upsert
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_google_auth_student_and_teacher_role_assignment_and_upsert(
    async_client: AsyncClient,
    db_session: AsyncSession,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """POST /v1/auth/google creates student/teacher Profiles, preserves admin role, and issues valid JWTs."""
    _configure_settings(
        monkeypatch,
        GOOGLE_OAUTH_CLIENT_ID="test-client-id.apps.googleusercontent.com",
        ALLOWED_EMAIL_DOMAIN="harvestschools.org.za",
        TEACHER_EMAILS="ms.naidoo@harvestschools.org.za, mr.botha@harvestschools.org.za",
    )

    claims_by_token: dict[str, dict[str, Any]] = {
        "student-tok": {
            "sub": "google-sub-student-001",
            "email": "Thabo.Mokoena@harvestschools.org.za",
            "email_verified": True,
            "hd": "harvestschools.org.za",
            "name": "Thabo Mokoena",
        },
        "teacher-tok": {
            "sub": "google-sub-teacher-001",
            "email": "Ms.Naidoo@harvestschools.org.za",
            "email_verified": True,
            "hd": "harvestschools.org.za",
            "name": "Ms Naidoo",
        },
        "admin-tok": {
            "sub": "google-sub-admin-001",
            "email": "principal@harvestschools.org.za",
            "email_verified": True,
            "hd": "harvestschools.org.za",
            "name": "Principal Admin",
        },
    }

    monkeypatch.setattr(
        auth_core,
        "verify_google_id_token",
        lambda raw_token: claims_by_token[raw_token],
    )

    # 1. Student sign-in creates Profile with role="student" and valid Axiom JWT
    student_resp = await async_client.post(
        "/v1/auth/google",
        json={"id_token": "student-tok"},
    )
    assert student_resp.status_code == 200
    assert student_resp.headers.get("x-robots-tag") == "noindex, nofollow"
    s_data = student_resp.json()
    assert s_data["token_type"] == "bearer"
    assert s_data["expires_in"] == get_settings().jwt_expire_minutes * 60
    assert s_data["user"]["role"] == "student"
    assert s_data["user"]["email"] == "thabo.mokoena@harvestschools.org.za"
    assert s_data["user"]["display_name"] == "Thabo Mokoena"
    assert s_data["user"]["enrolled_grade"] == 9

    decoded_student = decode_access_token(s_data["access_token"])
    assert str(decoded_student.user_id) == s_data["user"]["learner_id"]
    assert decoded_student.role == "student"
    assert decoded_student.email == "thabo.mokoena@harvestschools.org.za"

    student_profile = await db_session.get(Profile, uuid.UUID(s_data["user"]["learner_id"]))
    assert student_profile is not None
    assert student_profile.role == "student"
    assert student_profile.google_sub == "google-sub-student-001"

    # Re-login returns the same learner_id (upsert by google_sub)
    student_relogin = await async_client.post(
        "/v1/auth/google",
        json={"id_token": "student-tok"},
    )
    assert student_relogin.status_code == 200
    assert student_relogin.json()["user"]["learner_id"] == s_data["user"]["learner_id"]

    # 2. Teacher sign-in assigns role="teacher" via TEACHER_EMAILS
    teacher_resp = await async_client.post(
        "/v1/auth/google",
        json={"id_token": "teacher-tok"},
    )
    assert teacher_resp.status_code == 200
    t_data = teacher_resp.json()
    assert t_data["user"]["role"] == "teacher"
    assert t_data["user"]["email"] == "ms.naidoo@harvestschools.org.za"
    decoded_teacher = decode_access_token(t_data["access_token"])
    assert decoded_teacher.role == "teacher"

    # 3. Existing admin profile matched by email preserves role="admin"
    admin_id = uuid.uuid4()
    db_session.add(
        Profile(
            id=admin_id,
            display_name="Principal",
            enrolled_grade=12,
            total_xp=0,
            email="principal@harvestschools.org.za",
            role="admin",
        )
    )
    await db_session.commit()

    admin_resp = await async_client.post(
        "/v1/auth/google",
        json={"id_token": "admin-tok"},
    )
    assert admin_resp.status_code == 200
    assert admin_resp.json()["user"]["learner_id"] == str(admin_id)
    assert admin_resp.json()["user"]["role"] == "admin"


@pytest.mark.asyncio
async def test_google_auth_rejects_non_school_domain_bad_hd_unverified_and_unconfigured(
    async_client: AsyncClient,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """POST /v1/auth/google returns 503 when unconfigured and 403 for non-school/unverified claims."""
    # Unconfigured client ID -> 503
    _configure_settings(monkeypatch, GOOGLE_OAUTH_CLIENT_ID="")
    unconfigured = await async_client.post(
        "/v1/auth/google",
        json={"id_token": "any-token"},
    )
    assert unconfigured.status_code == 503

    _configure_settings(
        monkeypatch,
        GOOGLE_OAUTH_CLIENT_ID="test-client-id.apps.googleusercontent.com",
        ALLOWED_EMAIL_DOMAIN="harvestschools.org.za",
    )

    bad_cases = [
        # Personal Gmail account
        {
            "sub": "sub-gmail",
            "email": "learner@gmail.com",
            "email_verified": True,
            "hd": "gmail.com",
        },
        # Mismatched hd even with school email
        {
            "sub": "sub-bad-hd",
            "email": "learner@harvestschools.org.za",
            "email_verified": True,
            "hd": "other-school.org.za",
        },
        # Missing hd
        {
            "sub": "sub-missing-hd",
            "email": "learner@harvestschools.org.za",
            "email_verified": True,
        },
        # Unverified email
        {
            "sub": "sub-unverified",
            "email": "learner@harvestschools.org.za",
            "email_verified": False,
            "hd": "harvestschools.org.za",
        },
    ]

    for idx, bad_claims in enumerate(bad_cases):
        monkeypatch.setattr(
            auth_core,
            "verify_google_id_token",
            lambda _tok, c=bad_claims: c,
        )
        resp = await async_client.post(
            "/v1/auth/google",
            json={"id_token": f"bad-{idx}"},
        )
        assert resp.status_code == 403
        assert resp.json()["detail"] == "Sign-in is restricted to @harvestschools.org.za accounts."


# ---------------------------------------------------------------------------
# 3. GET /v1/auth/me
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_auth_me_requires_valid_jwt(
    async_client: AsyncClient,
    db_session: AsyncSession,
) -> None:
    """GET /v1/auth/me returns 401 without/invalid JWT and 200 with a valid Axiom JWT."""
    no_auth = await async_client.get("/v1/auth/me")
    assert no_auth.status_code == 401
    assert no_auth.headers.get("x-robots-tag") == "noindex, nofollow"

    bad_auth = await async_client.get(
        "/v1/auth/me",
        headers={"Authorization": "Bearer not-a-valid-jwt"},
    )
    assert bad_auth.status_code == 401

    learner_id = uuid.uuid4()
    db_session.add(
        Profile(
            id=learner_id,
            display_name="Sipho Khumalo",
            enrolled_grade=9,
            total_xp=0,
            email="sipho@harvestschools.org.za",
            role="student",
        )
    )
    await db_session.commit()

    token = create_access_token(
        user_id=learner_id,
        email="sipho@harvestschools.org.za",
        role="student",
        display_name="Sipho Khumalo",
    )
    ok_resp = await async_client.get(
        "/v1/auth/me",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert ok_resp.status_code == 200
    body = ok_resp.json()
    assert body["learner_id"] == str(learner_id)
    assert body["email"] == "sipho@harvestschools.org.za"
    assert body["display_name"] == "Sipho Khumalo"
    assert body["role"] == "student"
    assert body["enrolled_grade"] == 9


# ---------------------------------------------------------------------------
# 4. Inspector Gating & Inspector UUID Bypass Disabled
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_inspector_endpoints_and_uuid_bypass_disabled_when_flag_false(
    async_client: AsyncClient,
    db_session: AsyncSession,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """When ENABLE_INSPECTOR_ENDPOINTS=False, /inspector/* return 403 and inspector UUID bypass is off."""
    inspector_uuid = uuid.UUID("00000000-0000-4000-8000-000000000042")
    db_session.add(
        Profile(
            id=inspector_uuid,
            display_name="Inspector Sandbox",
            enrolled_grade=9,
            total_xp=0,
        )
    )
    await db_session.commit()

    _configure_settings(
        monkeypatch,
        ENABLE_INSPECTOR_ENDPOINTS="false",
        REQUIRE_AUTH="false",
    )

    ans_resp = await async_client.get(
        "/v1/practice/inspector/answer",
        params={"problem_instance_id": str(uuid.uuid4())},
    )
    assert ans_resp.status_code == 403

    master_resp = await async_client.post(
        "/v1/practice/inspector/master",
        json={"learner_id": str(inspector_uuid), "node_id": "gr9_fin_001"},
    )
    assert master_resp.status_code == 403

    # Inspector UUID must NOT bypass locked-node access guard when inspector endpoints are disabled
    locked_next = await async_client.get(
        "/v1/practice/next",
        params={
            "learner_id": str(inspector_uuid),
            "node_id": "gr9_fin_001",
            "cognitive_level": 1,
            "seed": 1,
        },
    )
    assert locked_next.status_code == 403


@pytest.mark.asyncio
async def test_inspector_endpoints_require_teacher_role_when_auth_enabled(
    async_client: AsyncClient,
    db_session: AsyncSession,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """When ENABLE_INSPECTOR_ENDPOINTS=True and REQUIRE_AUTH=True, only teacher/admin can call /inspector/*."""
    learner_id = uuid.uuid4()
    teacher_id = uuid.uuid4()
    db_session.add(
        Profile(id=learner_id, display_name="Learner", enrolled_grade=9, total_xp=0)
    )
    await db_session.commit()

    _configure_settings(
        monkeypatch,
        ENABLE_INSPECTOR_ENDPOINTS="true",
        REQUIRE_AUTH="true",
    )

    unauth = await async_client.post(
        "/v1/practice/inspector/master",
        json={"learner_id": str(learner_id), "node_id": "gr8_nor_008"},
    )
    assert unauth.status_code == 403

    student_jwt = create_access_token(learner_id, "s@harvestschools.org.za", "student", "Learner")
    as_student = await async_client.post(
        "/v1/practice/inspector/master",
        headers={"Authorization": f"Bearer {student_jwt}"},
        json={"learner_id": str(learner_id), "node_id": "gr8_nor_008"},
    )
    assert as_student.status_code == 403

    teacher_jwt = create_access_token(teacher_id, "t@harvestschools.org.za", "teacher", "Teacher")
    as_teacher = await async_client.post(
        "/v1/practice/inspector/master",
        headers={"Authorization": f"Bearer {teacher_jwt}"},
        json={"learner_id": str(learner_id), "node_id": "gr8_nor_008"},
    )
    assert as_teacher.status_code == 200
    assert as_teacher.json()["status"] == NodeStatusEnum.MASTERED.value


# ---------------------------------------------------------------------------
# 5. Dev Routes Gating (/v1/dev/*)
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_dev_routes_return_404_when_disabled(
    async_client: AsyncClient,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """When ENABLE_DEV_ROUTES=False, /v1/dev/geometry-preview and /sheet return 404."""
    _configure_settings(monkeypatch, ENABLE_DEV_ROUTES="false")

    preview_resp = await async_client.get("/v1/dev/geometry-preview", params={"seed": 1})
    assert preview_resp.status_code == 404

    sheet_resp = await async_client.get(
        "/v1/dev/geometry-preview/sheet",
        params={"concept_id": "parallel_lines", "start_seed": 1, "count": 4},
    )
    assert sheet_resp.status_code == 404


# ---------------------------------------------------------------------------
# 6. Practice Auth Wall & Ownership Guards (REQUIRE_AUTH=True)
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_practice_routes_enforce_auth_ownership_and_no_auto_provisioning(
    async_client: AsyncClient,
    db_session: AsyncSession,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """With REQUIRE_AUTH=True: unauthenticated->401, other-student->403, own/teacher->200, unknown profile->404."""
    student_a = uuid.uuid4()
    student_b = uuid.uuid4()
    teacher_id = uuid.uuid4()
    db_session.add_all(
        [
            Profile(
                id=student_a,
                display_name="Student A",
                enrolled_grade=9,
                total_xp=0,
                email="a@harvestschools.org.za",
                role="student",
            ),
            Profile(
                id=student_b,
                display_name="Student B",
                enrolled_grade=9,
                total_xp=0,
                email="b@harvestschools.org.za",
                role="student",
            ),
            LearnerNodeState(
                learner_id=student_a,
                node_id="gr8_nor_008",
                status=NodeStatusEnum.UNLOCKED.value,
            ),
        ]
    )
    await db_session.commit()

    _configure_settings(monkeypatch, REQUIRE_AUTH="true")

    # 1. Unauthenticated calls to dashboard, next, submit, example all return 401
    assert (
        await async_client.get("/v1/practice/dashboard", params={"learner_id": str(student_a)})
    ).status_code == 401
    assert (
        await async_client.get("/v1/practice/next", params={"learner_id": str(student_a)})
    ).status_code == 401
    assert (
        await async_client.post(
            "/v1/practice/submit",
            json={
                "learner_id": str(student_a),
                "problem_instance_id": str(uuid.uuid4()),
                "raw_input": "x^2",
                "response_time_ms": 1200,
                "event_id": str(uuid.uuid4()),
                "client_timestamp": utc_now().isoformat(),
            },
        )
    ).status_code == 401
    assert (
        await async_client.get(
            "/v1/practice/example",
            params={"node_id": "gr8_nor_008", "cognitive_level": 1, "seed": 1},
        )
    ).status_code == 401

    token_a = create_access_token(student_a, "a@harvestschools.org.za", "student", "Student A")
    token_b = create_access_token(student_b, "b@harvestschools.org.za", "student", "Student B")
    token_teacher = create_access_token(
        teacher_id, "teacher@harvestschools.org.za", "teacher", "Teacher"
    )

    # 2. Student A can access own dashboard, example, next, and submit
    dash_a = await async_client.get(
        "/v1/practice/dashboard",
        headers={"Authorization": f"Bearer {token_a}"},
        params={"learner_id": str(student_a)},
    )
    assert dash_a.status_code == 200

    ex_a = await async_client.get(
        "/v1/practice/example",
        headers={"Authorization": f"Bearer {token_a}"},
        params={"node_id": "gr8_nor_008", "cognitive_level": 1, "seed": 1},
    )
    assert ex_a.status_code == 200

    next_a = await async_client.get(
        "/v1/practice/next",
        headers={"Authorization": f"Bearer {token_a}"},
        params={"learner_id": str(student_a), "node_id": "gr8_nor_008", "cognitive_level": 1},
    )
    assert next_a.status_code == 200
    problem_id = next_a.json()["problem_instance_id"]

    # 3. Student B gets 403 trying to access Student A's dashboard, next, or submit
    assert (
        await async_client.get(
            "/v1/practice/dashboard",
            headers={"Authorization": f"Bearer {token_b}"},
            params={"learner_id": str(student_a)},
        )
    ).status_code == 403
    assert (
        await async_client.get(
            "/v1/practice/next",
            headers={"Authorization": f"Bearer {token_b}"},
            params={"learner_id": str(student_a)},
        )
    ).status_code == 403
    assert (
        await async_client.post(
            "/v1/practice/submit",
            headers={"Authorization": f"Bearer {token_b}"},
            json={
                "learner_id": str(student_a),
                "problem_instance_id": problem_id,
                "raw_input": "x^2",
                "response_time_ms": 1000,
                "event_id": str(uuid.uuid4()),
                "client_timestamp": utc_now().isoformat(),
            },
        )
    ).status_code == 403

    # 4. Teacher JWT is permitted to access Student A's dashboard and next
    assert (
        await async_client.get(
            "/v1/practice/dashboard",
            headers={"Authorization": f"Bearer {token_teacher}"},
            params={"learner_id": str(student_a)},
        )
    ).status_code == 200
    assert (
        await async_client.get(
            "/v1/practice/next",
            headers={"Authorization": f"Bearer {token_teacher}"},
            params={"learner_id": str(student_a), "node_id": "gr8_nor_008", "cognitive_level": 1},
        )
    ).status_code == 200

    # 5. Unknown Profile is NOT auto-provisioned on /v1/practice/next when REQUIRE_AUTH=True -> 404
    unknown_id = uuid.uuid4()
    unknown_next = await async_client.get(
        "/v1/practice/next",
        headers={"Authorization": f"Bearer {token_teacher}"},
        params={"learner_id": str(unknown_id), "node_id": "gr8_nor_008", "cognitive_level": 1},
    )
    assert unknown_next.status_code == 404
    assert await db_session.get(Profile, unknown_id) is None


# ---------------------------------------------------------------------------
# 7. Teacher Grade Override Uses Verified JWT sub Instead of Spoofed teacher_id
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_teacher_grade_override_uses_jwt_sub_not_spoofed_payload_teacher_id(
    async_client: AsyncClient,
    db_session: AsyncSession,
) -> None:
    """PUT /v1/teacher/learners/{learner_id}/grade-override records granted_by_teacher_id from JWT sub."""
    learner_id = uuid.uuid4()
    real_teacher_id = uuid.uuid4()
    spoofed_teacher_id = uuid.uuid4()
    db_session.add(
        Profile(id=learner_id, display_name="Naledi", enrolled_grade=9, total_xp=0)
    )
    await db_session.commit()

    settings = get_settings()
    teacher_token = jwt.encode(
        {"sub": str(real_teacher_id), "role": "teacher"},
        settings.jwt_secret_key,
        algorithm=settings.jwt_algorithm,
    )

    resp = await async_client.put(
        f"/v1/teacher/learners/{learner_id}/grade-override",
        headers={"Authorization": f"Bearer {teacher_token}"},
        json={
            "macro_strand": MacroStrandEnum.FUNCTIONS_PATTERNS_CALCULUS.value,
            "override_max_grade": 10,
            "teacher_id": str(spoofed_teacher_id),
        },
    )
    assert resp.status_code == 200
    assert resp.json()["effective_grade_ceiling"] == 10

    override_row = (
        await db_session.execute(
            select(LearnerStrandOverride).where(
                LearnerStrandOverride.learner_id == learner_id,
                LearnerStrandOverride.macro_strand
                == MacroStrandEnum.FUNCTIONS_PATTERNS_CALCULUS.value,
            )
        )
    ).scalar_one()
    assert override_row.granted_by_teacher_id == real_teacher_id
    assert override_row.granted_by_teacher_id != spoofed_teacher_id

    # Also succeeds when payload omits optional teacher_id completely
    resp_no_body_id = await async_client.put(
        f"/v1/teacher/learners/{learner_id}/grade-override",
        headers={"Authorization": f"Bearer {teacher_token}"},
        json={
            "macro_strand": MacroStrandEnum.NUMBERS_ALGEBRA.value,
            "override_max_grade": 11,
        },
    )
    assert resp_no_body_id.status_code == 200
    override_row_2 = (
        await db_session.execute(
            select(LearnerStrandOverride).where(
                LearnerStrandOverride.learner_id == learner_id,
                LearnerStrandOverride.macro_strand == MacroStrandEnum.NUMBERS_ALGEBRA.value,
            )
        )
    ).scalar_one()
    assert override_row_2.granted_by_teacher_id == real_teacher_id


# ---------------------------------------------------------------------------
# 8. Fail-Closed Production Config & X-Robots-Tag Middleware
# ---------------------------------------------------------------------------


def test_production_settings_fail_closed_and_validate_runtime_security() -> None:
    """Production defaults fail closed and reject default/empty/short JWT secrets."""
    prod_default = Settings(
        _env_file=None,
        app_env="production",
        jwt_secret_key=DEFAULT_DEV_JWT_SECRET,
    )
    assert prod_default.effective_require_auth is True
    assert prod_default.effective_enable_inspector_endpoints is False
    assert prod_default.effective_enable_dev_routes is False

    with pytest.raises(RuntimeError, match="JWT_SECRET_KEY"):
        prod_default.validate_runtime_security()

    with pytest.raises(RuntimeError, match="JWT_SECRET_KEY"):
        Settings(_env_file=None, app_env="production", jwt_secret_key="").validate_runtime_security()

    with pytest.raises(RuntimeError, match="JWT_SECRET_KEY"):
        Settings(
            _env_file=None,
            app_env="production",
            jwt_secret_key="too-short-secret",
        ).validate_runtime_security()

    # Strong production secret with explicit CORS origins passes
    prod_strong = Settings(
        _env_file=None,
        app_env="production",
        jwt_secret_key="prod-super-strong-random-secret-key-at-least-32-chars",
        cors_allowed_origins="https://axiom.harvestschools.org.za",
    )
    prod_strong.validate_runtime_security()

    # Development defaults stay open and accept dev secret
    dev_default = Settings(_env_file=None, app_env="development")
    assert dev_default.effective_require_auth is False
    assert dev_default.effective_enable_inspector_endpoints is True
    assert dev_default.effective_enable_dev_routes is True
    dev_default.validate_runtime_security()


@pytest.mark.asyncio
async def test_x_robots_tag_header_present_on_responses(
    async_client: AsyncClient,
) -> None:
    """All HTTP responses include X-Robots-Tag: noindex, nofollow (AX-006)."""
    health_resp = await async_client.get("/healthz")
    assert health_resp.status_code == 200
    assert health_resp.headers.get("x-robots-tag") == "noindex, nofollow"
