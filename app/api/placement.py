"""Diagnostic placement endpoints (/v1/placement/session and /v1/placement/answer)."""

import uuid
from datetime import UTC, datetime

from fastapi import APIRouter, Depends, HTTPException, Request, status
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.adaptive.router import get_effective_grade_ceilings
from app.config import get_settings
from app.core.auth import (
    AuthenticatedUser,
    enforce_learner_access,
    get_optional_current_user,
)
from app.curriculum.graph import ImmutableCAPSGraph
from app.db.models import (
    LearnerStrandOverride,
    MacroStrandEnum,
    NodeStatusEnum,
    PlacementSession,
    PlacementStatusEnum,
    Profile,
)
from app.db.session import get_db_session
from app.generators.base import MultipleChoiceOption, VisualPayload
from app.generators.registry import generate_problem_for_node
from app.services.placement import (
    ROUTINE_COGNITIVE_LEVEL,
    build_initial_learner_states_from_priors,
    initialize_placement_priors,
    select_next_placement_node,
    select_next_placement_step,
    update_placement_priors,
)

router = APIRouter(prefix="/v1/placement", tags=["placement"])


class PlacementSessionStartRequest(BaseModel):
    learner_id: uuid.UUID


class PlacementQuestionPayload(BaseModel):
    node_id: str
    macro_strand: MacroStrandEnum
    grade: int
    cognitive_level: int = ROUTINE_COGNITIVE_LEVEL
    prompt_sa_latex: str
    options: list[MultipleChoiceOption]
    visual_payload: VisualPayload | None = None


class PlacementSessionStartResponse(BaseModel):
    session_id: uuid.UUID
    macro_strand: MacroStrandEnum
    enrolled_grade_ceiling: int
    question_payload: PlacementQuestionPayload


class PlacementAnswerRequest(BaseModel):
    session_id: uuid.UUID
    node_id: str
    selected_option_id: str
    response_time_ms: int


class PlacementFrontierSummary(BaseModel):
    mastered_count: int
    unlocked_frontier_node_ids: list[str]


class PlacementAnswerResponse(BaseModel):
    status: PlacementStatusEnum
    is_correct: bool
    questions_asked: int
    next_question: PlacementQuestionPayload | None = None
    frontier_summary: PlacementFrontierSummary | None = None


def _get_graph(request: Request) -> ImmutableCAPSGraph:
    return request.app.state.caps_graph


@router.post("/session", response_model=PlacementSessionStartResponse)
async def start_placement_session(
    payload: PlacementSessionStartRequest,
    request: Request,
    current_user: AuthenticatedUser | None = Depends(get_optional_current_user),
    db: AsyncSession = Depends(get_db_session),
) -> PlacementSessionStartResponse:
    """Initialize a multi-strand DAG-bisection placement diagnostic session."""
    enforce_learner_access(payload.learner_id, current_user)
    graph = _get_graph(request)
    profile = await db.get(Profile, payload.learner_id)
    if profile is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Learner profile {payload.learner_id} not found",
        )

    enrolled_grade = int(profile.enrolled_grade)
    ov_result = await db.execute(
        select(LearnerStrandOverride).where(
            LearnerStrandOverride.learner_id == payload.learner_id
        )
    )
    overrides = list(ov_result.scalars().all())
    ceilings = {
        strand: min(ceiling, enrolled_grade)
        for strand, ceiling in get_effective_grade_ceilings(
            enrolled_grade, overrides
        ).items()
    }

    priors = initialize_placement_priors(
        graph, ceilings, enrolled_grade=enrolled_grade
    )
    pivot_id = select_next_placement_node(
        graph,
        priors,
        ceilings,
        questions_asked=0,
        enrolled_grade=enrolled_grade,
    )
    if pivot_id is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No eligible curriculum nodes found for placement",
        )

    pivot_node = graph.get_node(pivot_id)
    bundle = generate_problem_for_node(
        pivot_node,
        cognitive_level=ROUTINE_COGNITIVE_LEVEL,
        seed=1,
        is_placement_mc=True,
    )
    question_payload = PlacementQuestionPayload(
        node_id=pivot_node.id,
        macro_strand=pivot_node.macro_strand,
        grade=pivot_node.grade,
        cognitive_level=ROUTINE_COGNITIVE_LEVEL,
        prompt_sa_latex=bundle.prompt_sa_latex,
        options=bundle.mc_options or [],
        visual_payload=bundle.visual_payload,
    )

    session_row = PlacementSession(
        session_id=uuid.uuid4(),
        learner_id=payload.learner_id,
        status=PlacementStatusEnum.IN_PROGRESS.value,
        questions_asked=0,
        node_priors=priors,
        current_pivot_node_id=pivot_node.id,
        current_question_payload=question_payload.model_dump(mode="json"),
        current_correct_option_id=bundle.correct_option_id,
    )
    db.add(session_row)
    await db.flush()

    return PlacementSessionStartResponse(
        session_id=session_row.session_id,
        macro_strand=pivot_node.macro_strand,
        enrolled_grade_ceiling=ceilings[pivot_node.macro_strand],
        question_payload=question_payload,
    )


@router.post("/answer", response_model=PlacementAnswerResponse)
async def submit_placement_answer(
    payload: PlacementAnswerRequest,
    request: Request,
    current_user: AuthenticatedUser | None = Depends(get_optional_current_user),
    db: AsyncSession = Depends(get_db_session),
) -> PlacementAnswerResponse:
    """Grade a diagnostic pivot answer, update strand priors, and advance or finalize placement."""
    if get_settings().effective_require_auth and current_user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required.",
        )
    graph = _get_graph(request)
    session_row = await db.get(PlacementSession, payload.session_id)
    if session_row is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Placement session {payload.session_id} not found",
        )
    enforce_learner_access(session_row.learner_id, current_user)
    if session_row.status == PlacementStatusEnum.COMPLETED.value:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Placement session is already completed",
        )
    if session_row.current_pivot_node_id != payload.node_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Expected answer for pivot node {session_row.current_pivot_node_id}",
        )

    profile = await db.get(Profile, session_row.learner_id)
    if profile is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Learner profile not found",
        )

    enrolled_grade = int(profile.enrolled_grade)
    ov_result = await db.execute(
        select(LearnerStrandOverride).where(
            LearnerStrandOverride.learner_id == session_row.learner_id
        )
    )
    overrides = list(ov_result.scalars().all())
    ceilings = {
        strand: min(ceiling, enrolled_grade)
        for strand, ceiling in get_effective_grade_ceilings(
            enrolled_grade, overrides
        ).items()
    }

    prev_cognitive_level = int(
        (session_row.current_question_payload or {}).get(
            "cognitive_level", ROUTINE_COGNITIVE_LEVEL
        )
    )
    is_correct = (
        payload.selected_option_id.strip().upper()
        == (session_row.current_correct_option_id or "").strip().upper()
    )
    updated_priors = update_placement_priors(
        graph=graph,
        node_priors=dict(session_row.node_priors),
        pivot_node_id=payload.node_id,
        is_correct=is_correct,
        grade_ceilings=ceilings,
        enrolled_grade=enrolled_grade,
        current_cognitive_level=prev_cognitive_level,
    )
    questions_asked = int(session_row.questions_asked) + 1
    session_row.node_priors = dict(updated_priors)
    session_row.questions_asked = questions_asked

    next_pivot_id, next_cognitive_level = select_next_placement_step(
        graph=graph,
        node_priors=updated_priors,
        grade_ceilings=ceilings,
        questions_asked=questions_asked,
        enrolled_grade=enrolled_grade,
        last_pivot_node_id=payload.node_id,
        last_is_correct=is_correct,
        current_cognitive_level=prev_cognitive_level,
    )

    if next_pivot_id is not None:
        next_node = graph.get_node(next_pivot_id)
        bundle = generate_problem_for_node(
            next_node,
            cognitive_level=next_cognitive_level,
            seed=questions_asked + 1,
            is_placement_mc=True,
        )
        next_question = PlacementQuestionPayload(
            node_id=next_node.id,
            macro_strand=next_node.macro_strand,
            grade=next_node.grade,
            cognitive_level=next_cognitive_level,
            prompt_sa_latex=bundle.prompt_sa_latex,
            options=bundle.mc_options or [],
            visual_payload=bundle.visual_payload,
        )
        session_row.current_pivot_node_id = next_node.id
        session_row.current_question_payload = next_question.model_dump(mode="json")
        session_row.current_correct_option_id = bundle.correct_option_id
        await db.flush()
        return PlacementAnswerResponse(
            status=PlacementStatusEnum.IN_PROGRESS,
            is_correct=is_correct,
            questions_asked=questions_asked,
            next_question=next_question,
            frontier_summary=None,
        )

    # Finalize placement session and seed LearnerNodeState rows
    now = datetime.now(UTC)
    session_row.status = PlacementStatusEnum.COMPLETED.value
    session_row.current_pivot_node_id = None
    session_row.current_question_payload = None
    session_row.current_correct_option_id = None
    profile.placement_completed = True

    seeded_states = build_initial_learner_states_from_priors(
        graph=graph,
        learner_id=session_row.learner_id,
        node_priors=updated_priors,
        grade_ceilings=ceilings,
        now=now,
        enrolled_grade=enrolled_grade,
    )
    mastered_count = 0
    unlocked_ids: list[str] = []
    for st in seeded_states:
        if st.status == NodeStatusEnum.MASTERED.value:
            mastered_count += 1
        elif st.status == NodeStatusEnum.UNLOCKED.value:
            unlocked_ids.append(st.node_id)
        await db.merge(st)

    await db.flush()
    return PlacementAnswerResponse(
        status=PlacementStatusEnum.COMPLETED,
        is_correct=is_correct,
        questions_asked=questions_asked,
        next_question=None,
        frontier_summary=PlacementFrontierSummary(
            mastered_count=mastered_count,
            unlocked_frontier_node_ids=unlocked_ids,
        ),
    )
