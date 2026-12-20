"""Teacher Enrolled Grade Ceiling override endpoint (/v1/teacher/learners/{learner_id}/grade-override)."""

import uuid

import jwt
from fastapi import APIRouter, Depends, Header, HTTPException, Path, Request, status
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.adaptive.router import get_effective_grade_ceilings, unlock_eligible_successors
from app.api.practice import _load_or_init_learner_states
from app.config import get_settings
from app.curriculum.graph import ImmutableCAPSGraph
from app.db.models import LearnerStrandOverride, MacroStrandEnum, Profile
from app.db.session import get_db_session

router = APIRouter(prefix="/v1/teacher", tags=["teacher"])


class TeacherGradeOverrideRequest(BaseModel):
    macro_strand: MacroStrandEnum
    override_max_grade: int = Field(ge=4, le=12)
    teacher_id: uuid.UUID | None = None


class TeacherGradeOverrideResponse(BaseModel):
    learner_id: uuid.UUID
    macro_strand: MacroStrandEnum
    effective_grade_ceiling: int
    newly_unlocked_node_ids: list[str]


def require_teacher_role(
    authorization: str | None = Header(default=None),
) -> dict:
    """Verify that the caller supplies a valid Bearer JWT with role in {'teacher', 'admin'}."""
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing Bearer authorization token",
        )
    token = authorization.removeprefix("Bearer ").strip()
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
            detail=f"Invalid JWT token: {exc}",
        ) from exc

    if claims.get("role") not in {"teacher", "admin"}:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Teacher role required to override learner grade ceiling",
        )
    return claims


@router.put(
    "/learners/{learner_id}/grade-override",
    response_model=TeacherGradeOverrideResponse,
)
async def set_teacher_grade_override(
    payload: TeacherGradeOverrideRequest,
    request: Request,
    learner_id: uuid.UUID = Path(...),
    claims: dict = Depends(require_teacher_role),
    db: AsyncSession = Depends(get_db_session),
) -> TeacherGradeOverrideResponse:
    """Grant or update a teacher grade-ceiling override for a learner and macro-strand."""
    graph: ImmutableCAPSGraph = request.app.state.caps_graph
    profile = await db.get(Profile, learner_id)
    if profile is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Learner profile {learner_id} not found",
        )

    sub_claim = claims.get("sub")
    granted_by_teacher_id: uuid.UUID | None = None
    if sub_claim is not None:
        try:
            granted_by_teacher_id = uuid.UUID(str(sub_claim))
        except (ValueError, TypeError) as exc:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid JWT subject claim",
            ) from exc
    if granted_by_teacher_id is None:
        granted_by_teacher_id = payload.teacher_id
    if granted_by_teacher_id is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Teacher identity missing from JWT sub claim",
        )

    override_row = LearnerStrandOverride(
        learner_id=learner_id,
        macro_strand=payload.macro_strand.value,
        override_max_grade=payload.override_max_grade,
        granted_by_teacher_id=granted_by_teacher_id,
    )
    await db.merge(override_row)
    await db.flush()

    ov_result = await db.execute(
        select(LearnerStrandOverride).where(LearnerStrandOverride.learner_id == learner_id)
    )
    overrides = list(ov_result.scalars().all())
    ceilings = get_effective_grade_ceilings(profile.enrolled_grade, overrides)
    states = await _load_or_init_learner_states(db, graph, learner_id, ceilings)
    newly_unlocked = unlock_eligible_successors(graph, states, ceilings)
    await db.flush()

    return TeacherGradeOverrideResponse(
        learner_id=learner_id,
        macro_strand=payload.macro_strand,
        effective_grade_ceiling=ceilings[payload.macro_strand],
        newly_unlocked_node_ids=newly_unlocked,
    )
