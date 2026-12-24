"""Authentication endpoints (/v1/auth/google and /v1/auth/me) for @harvestschools.org.za OIDC."""

from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import get_settings
from app.core import auth as auth_core
from app.core.auth import AuthenticatedUser, require_authenticated_user
from app.db.models import Profile
from app.db.session import get_db_session

router = APIRouter(prefix="/v1/auth", tags=["auth"])


class GoogleAuthRequest(BaseModel):
    """Request payload carrying a Google OIDC ID token."""

    id_token: str = Field(..., min_length=1)
    remember_me: bool = False


class AuthUserSummary(BaseModel):
    """Authenticated Axiom learner/teacher profile summary."""

    learner_id: uuid.UUID
    email: str | None = None
    display_name: str
    role: str
    enrolled_grade: int


class AuthTokenResponse(BaseModel):
    """Signed Axiom access token paired with the authenticated user summary."""

    access_token: str
    token_type: str = "bearer"
    expires_in: int
    user: AuthUserSummary


@router.post("/google", response_model=AuthTokenResponse)
async def sign_in_with_google(
    payload: GoogleAuthRequest,
    db: AsyncSession = Depends(get_db_session),
) -> AuthTokenResponse:
    """Verify a @harvestschools.org.za Google ID token, upsert Profile, and issue an Axiom JWT."""
    settings = get_settings()
    if not settings.google_oauth_client_id.strip():
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Google OAuth is not configured on this server.",
        )

    try:
        claims = auth_core.verify_google_id_token(payload.id_token)
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid Google ID token.",
        ) from exc

    allowed_domain = settings.allowed_email_domain.strip().lower()
    email = str(claims.get("email") or "").strip().lower()
    email_verified = claims.get("email_verified") is True
    hosted_domain = str(claims.get("hd") or "").strip().lower()

    if (
        not email_verified
        or not email
        or hosted_domain != allowed_domain
        or not email.endswith(f"@{allowed_domain}")
    ):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f"Sign-in is restricted to @{allowed_domain} accounts.",
        )

    google_sub = str(claims.get("sub") or "").strip()
    if not google_sub:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Google ID token missing subject claim.",
        )

    sub_result = await db.execute(
        select(Profile).where(Profile.google_sub == google_sub)
    )
    profile = sub_result.scalar_one_or_none()

    if profile is None:
        email_result = await db.execute(
            select(Profile).where(func.lower(Profile.email) == email)
        )
        profile = email_result.scalar_one_or_none()

    if profile is not None and profile.role == "admin":
        resolved_role = "admin"
    elif email in settings.teacher_email_set:
        resolved_role = "teacher"
    else:
        resolved_role = "student"

    raw_name = str(claims.get("name") or "").strip()
    fallback_name = email.split("@", maxsplit=1)[0] or "Learner"
    display_name = raw_name or fallback_name

    if profile is None:
        profile = Profile(
            display_name=display_name,
            enrolled_grade=settings.default_enrolled_grade,
            total_xp=0,
            placement_completed=False,
            email=email,
            google_sub=google_sub,
            role=resolved_role,
        )
        db.add(profile)
    else:
        profile.google_sub = google_sub
        profile.email = email
        profile.role = resolved_role
        if raw_name:
            profile.display_name = raw_name

    await db.flush()

    expire_minutes = (
        settings.jwt_remember_me_expire_minutes
        if payload.remember_me
        else settings.jwt_expire_minutes
    )
    access_token = auth_core.create_access_token(
        user_id=profile.id,
        email=profile.email,
        role=profile.role,
        display_name=profile.display_name,
        expires_minutes=expire_minutes,
    )

    return AuthTokenResponse(
        access_token=access_token,
        token_type="bearer",
        expires_in=expire_minutes * 60,
        user=AuthUserSummary(
            learner_id=profile.id,
            email=profile.email,
            display_name=profile.display_name,
            role=profile.role,
            enrolled_grade=profile.enrolled_grade,
        ),
    )


@router.get("/me", response_model=AuthUserSummary)
async def get_current_user_profile(
    current_user: AuthenticatedUser = Depends(require_authenticated_user),
    db: AsyncSession = Depends(get_db_session),
) -> AuthUserSummary:
    """Return the authenticated user's Axiom profile summary."""
    profile = await db.get(Profile, current_user.user_id)
    if profile is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Learner profile {current_user.user_id} not found",
        )
    return AuthUserSummary(
        learner_id=profile.id,
        email=profile.email or current_user.email,
        display_name=profile.display_name,
        role=profile.role,
        enrolled_grade=profile.enrolled_grade,
    )
