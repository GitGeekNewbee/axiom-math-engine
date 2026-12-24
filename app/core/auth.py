"""Authentication, Google Workspace OIDC verification, and role/ownership FastAPI guards."""

from __future__ import annotations

import uuid
from datetime import UTC, datetime, timedelta
from typing import Any

import jwt
from fastapi import Depends, Header, HTTPException, status
from google.auth.transport import requests as google_requests
from google.oauth2 import id_token as google_id_token
from pydantic import BaseModel

from app.config import get_settings


class AuthenticatedUser(BaseModel):
    """Verified identity extracted from an Axiom Bearer JWT."""

    user_id: uuid.UUID
    email: str | None = None
    role: str = "student"
    display_name: str | None = None


def create_access_token(
    user_id: uuid.UUID,
    email: str | None,
    role: str,
    display_name: str | None,
    *,
    expires_minutes: int | None = None,
) -> str:
    """Mint a signed Axiom JWT containing sub, email, role, display_name, iat, and exp."""
    settings = get_settings()
    ttl_minutes = (
        expires_minutes if expires_minutes is not None else settings.jwt_expire_minutes
    )
    now = datetime.now(UTC)
    expires_at = now + timedelta(minutes=ttl_minutes)
    payload: dict[str, Any] = {
        "sub": str(user_id),
        "email": email,
        "role": role,
        "display_name": display_name,
        "iat": int(now.timestamp()),
        "exp": int(expires_at.timestamp()),
    }
    return jwt.encode(
        payload,
        settings.jwt_secret_key,
        algorithm=settings.jwt_algorithm,
    )


def decode_access_token(token: str) -> AuthenticatedUser:
    """Validate and decode an Axiom Bearer JWT into an AuthenticatedUser."""
    settings = get_settings()
    try:
        claims = jwt.decode(
            token,
            settings.jwt_secret_key,
            algorithms=[settings.jwt_algorithm],
        )
    except jwt.PyJWTError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"Invalid or expired JWT token: {exc}",
        ) from exc

    raw_sub = claims.get("sub")
    if raw_sub is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="JWT token missing subject claim.",
        )
    try:
        user_id = uuid.UUID(str(raw_sub))
    except (ValueError, TypeError) as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid JWT subject claim.",
        ) from exc

    return AuthenticatedUser(
        user_id=user_id,
        email=claims.get("email"),
        role=str(claims.get("role") or "student"),
        display_name=claims.get("display_name"),
    )


def verify_google_id_token(raw_token: str) -> dict[str, Any]:
    """Verify a Google OIDC ID token against the configured OAuth Client ID."""
    settings = get_settings()
    request_adapter = google_requests.Request()
    claims = google_id_token.verify_oauth2_token(
        raw_token,
        request_adapter,
        audience=settings.google_oauth_client_id,
    )
    return dict(claims)


def get_optional_current_user(
    authorization: str | None = Header(default=None),
) -> AuthenticatedUser | None:
    """Extract and validate Bearer JWT if present; return None when no header is supplied."""
    if authorization is None or not authorization.strip():
        return None
    if not authorization.startswith("Bearer "):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authorization header format.",
        )
    token = authorization.removeprefix("Bearer ").strip()
    if not token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing Bearer authorization token.",
        )
    return decode_access_token(token)


def require_authenticated_user(
    current_user: AuthenticatedUser | None = Depends(get_optional_current_user),
) -> AuthenticatedUser:
    """Require a valid authenticated Axiom user or raise 401 Unauthorized."""
    if current_user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required.",
        )
    return current_user


def enforce_learner_access(
    requested_learner_id: uuid.UUID,
    current_user: AuthenticatedUser | None,
) -> None:
    """Enforce authentication (when required) and learner ownership/role authorization."""
    settings = get_settings()
    if settings.effective_require_auth and current_user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required.",
        )
    if (
        current_user is not None
        and current_user.role not in {"teacher", "admin"}
        and current_user.user_id != requested_learner_id
    ):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only access your own learner profile.",
        )


def require_inspector_access(
    current_user: AuthenticatedUser | None = Depends(get_optional_current_user),
) -> AuthenticatedUser | None:
    """Gate /inspector/* routes by environment toggle and teacher/admin role when auth is enabled."""
    settings = get_settings()
    if not settings.effective_enable_inspector_endpoints:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Inspector endpoints are disabled in this environment.",
        )
    if settings.effective_require_auth and (
        current_user is None or current_user.role not in {"teacher", "admin"}
    ):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Teacher or admin role required for inspector endpoints.",
        )
    return current_user
