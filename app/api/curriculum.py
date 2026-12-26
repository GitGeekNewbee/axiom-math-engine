"""Curriculum frontier and mastery overlay endpoint (/v1/curriculum/frontier)."""

import uuid
from datetime import UTC, datetime

from fastapi import APIRouter, Depends, HTTPException, Query, Request, status
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.adaptive.fsrs_fire import compute_retrievability
from app.adaptive.router import (
    StrandCeilingStatusEnum,
    compute_strand_ceiling_statuses,
    get_effective_grade_ceilings,
)
from app.api.practice import (
    _get_incomplete_prerequisite_ids,
    _load_or_init_learner_states,
    _load_teacher_unlocked_node_ids,
)
from app.config import get_settings
from app.core.auth import (
    AuthenticatedUser,
    enforce_learner_access,
    get_optional_current_user,
)
from app.curriculum.atp import get_atp_metadata, get_atp_sort_key, get_strand_label
from app.curriculum.graph import ImmutableCAPSGraph
from app.db.models import (
    LearnerStrandOverride,
    MacroStrandEnum,
    NodeStatusEnum,
    Profile,
)
from app.db.session import get_db_session

router = APIRouter(prefix="/v1/curriculum", tags=["curriculum"])


class StrandFrontierStatus(BaseModel):
    macro_strand: MacroStrandEnum
    strand: str
    effective_grade_ceiling: int
    ceiling_status: StrandCeilingStatusEnum
    mastered_count: int
    total_eligible_nodes: int


class LearnerNodeOverlay(BaseModel):
    node_id: str
    grade: int
    macro_strand: MacroStrandEnum
    strand: str
    atp_term: int | None = None
    atp_unit: str | None = None
    atp_order: int | None = None
    status: NodeStatusEnum
    retrievability: float
    fsrs_stability: float
    implicit_credit_buffer: float
    teacher_unlocked: bool = False
    has_incomplete_prerequisites: bool = False
    incomplete_prerequisite_ids: list[str] = Field(default_factory=list)


class CurriculumFrontierResponse(BaseModel):
    learner_id: uuid.UUID
    enrolled_grade: int
    strands: list[StrandFrontierStatus]
    nodes: list[LearnerNodeOverlay]


class CompiledBlueprintSummary(BaseModel):
    node_id: str
    title: str
    grade: int
    term: int
    atp_term: int | None = None
    atp_unit: str | None = None
    atp_order: int | None = None
    topic: str
    macro_strand: MacroStrandEnum
    strand: str
    generator_module: str
    working_mode: str
    calculator_policy: str
    mastery_streak_required: int
    streak_reset_policy: str
    review_reps_required: int
    is_diagnostic_anchor: bool
    prerequisite_ids: list[str]
    prerequisite_weights: dict[str, float] = Field(default_factory=dict)
    fire_credit_weights: dict[str, float]
    unlocks: list[str]
    target_seconds_per_item: float | None = None
    display_order: int | None = None
    is_compiled: bool = True
    has_lesson_markdown: bool


class BlueprintCatalogResponse(BaseModel):
    node_count: int
    nodes: list[CompiledBlueprintSummary]


class NodeLessonResponse(BaseModel):
    node_id: str
    title: str
    grade: int
    term: int
    atp_term: int | None = None
    atp_unit: str | None = None
    atp_order: int | None = None
    topic: str
    macro_strand: MacroStrandEnum
    strand: str
    working_mode: str
    calculator_policy: str
    mastery_streak_required: int
    streak_reset_policy: str
    prerequisite_ids: list[str]
    prerequisite_weights: dict[str, float] = Field(default_factory=dict)
    fire_credit_weights: dict[str, float]
    unlocks: list[str]
    target_seconds_per_item: float | None = None
    display_order: int | None = None
    lesson_markdown: str


def _require_curriculum_read_access(
    current_user: AuthenticatedUser | None,
) -> None:
    """Enforce school-domain authentication on curriculum metadata and lesson notes when auth is required."""
    settings = get_settings()
    if not settings.effective_require_auth:
        return
    if current_user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required.",
        )
    allowed_domain = settings.allowed_email_domain.strip().lower()
    email = (current_user.email or "").strip().lower()
    if allowed_domain and (not email or not email.endswith(f"@{allowed_domain}")):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f"Curriculum access is restricted to @{allowed_domain} accounts.",
        )


@router.get("/blueprints", response_model=BlueprintCatalogResponse)
async def list_compiled_blueprints(
    request: Request,
    current_user: AuthenticatedUser | None = Depends(get_optional_current_user),
) -> BlueprintCatalogResponse:
    """Return all compiled Wave 1+ curriculum blueprints with prerequisites and FIRe weights."""
    _require_curriculum_read_access(current_user)
    graph: ImmutableCAPSGraph = request.app.state.caps_graph
    sorted_bps = sorted(
        graph.all_blueprint_nodes,
        key=lambda bp: get_atp_sort_key(
            bp.node.id,
            grade=bp.node.grade,
            term=bp.term,
            display_order=bp.display_order,
        ),
    )
    items = []
    for bp in sorted_bps:
        atp = get_atp_metadata(bp.node.id)
        items.append(
            CompiledBlueprintSummary(
                node_id=bp.node.id,
                title=bp.title,
                grade=bp.node.grade,
                term=bp.term,
                atp_term=atp.atp_term if atp is not None else bp.term,
                atp_unit=atp.atp_unit if atp is not None else bp.node.topic,
                atp_order=atp.atp_order if atp is not None else bp.display_order,
                topic=bp.node.topic,
                macro_strand=bp.node.macro_strand,
                strand=get_strand_label(bp.node.macro_strand, grade=bp.node.grade),
                generator_module=bp.generator_module,
                working_mode=bp.working_mode,
                calculator_policy=bp.calculator_policy,
                mastery_streak_required=bp.mastery_streak_required,
                streak_reset_policy=bp.streak_reset_policy,
                review_reps_required=bp.review_reps_required,
                is_diagnostic_anchor=bp.is_diagnostic_anchor,
                prerequisite_ids=list(bp.prerequisite_ids),
                prerequisite_weights=dict(bp.prerequisite_weights),
                fire_credit_weights=dict(bp.fire_credit_weights),
                unlocks=list(bp.unlocks),
                target_seconds_per_item=bp.target_seconds_per_item,
                display_order=bp.display_order,
                is_compiled=bp.is_compiled,
                has_lesson_markdown=bool(bp.lesson_markdown),
            )
        )
    return BlueprintCatalogResponse(node_count=len(items), nodes=items)


@router.get("/nodes/{node_id}/lesson", response_model=NodeLessonResponse)
async def get_node_lesson(
    node_id: str,
    request: Request,
    current_user: AuthenticatedUser | None = Depends(get_optional_current_user),
) -> NodeLessonResponse:
    """Return full lesson.md content, prerequisites, and FIRe weights for a compiled blueprint node."""
    _require_curriculum_read_access(current_user)
    graph: ImmutableCAPSGraph = request.app.state.caps_graph
    if not graph.has_blueprint_node(node_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Blueprint lesson not found for node '{node_id}'.",
        )
    bp = graph.get_blueprint_node(node_id)
    if not bp.lesson_markdown:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Lesson markdown file missing for node '{node_id}'.",
        )
    atp = get_atp_metadata(bp.node.id)
    return NodeLessonResponse(
        node_id=bp.node.id,
        title=bp.title,
        grade=bp.node.grade,
        term=bp.term,
        atp_term=atp.atp_term if atp is not None else bp.term,
        atp_unit=atp.atp_unit if atp is not None else bp.node.topic,
        atp_order=atp.atp_order if atp is not None else bp.display_order,
        topic=bp.node.topic,
        macro_strand=bp.node.macro_strand,
        strand=get_strand_label(bp.node.macro_strand, grade=bp.node.grade),
        working_mode=bp.working_mode,
        calculator_policy=bp.calculator_policy,
        mastery_streak_required=bp.mastery_streak_required,
        streak_reset_policy=bp.streak_reset_policy,
        prerequisite_ids=list(bp.prerequisite_ids),
        prerequisite_weights=dict(bp.prerequisite_weights),
        fire_credit_weights=dict(bp.fire_credit_weights),
        unlocks=list(bp.unlocks),
        target_seconds_per_item=bp.target_seconds_per_item,
        display_order=bp.display_order,
        lesson_markdown=bp.lesson_markdown,
    )


@router.get("/frontier", response_model=CurriculumFrontierResponse)
async def get_curriculum_frontier(
    request: Request,
    learner_id: uuid.UUID = Query(...),
    current_user: AuthenticatedUser | None = Depends(get_optional_current_user),
    db: AsyncSession = Depends(get_db_session),
) -> CurriculumFrontierResponse:
    """Return per-strand Enrolled Grade Ceiling status and node mastery/retrievability overlay."""
    enforce_learner_access(learner_id, current_user)
    graph: ImmutableCAPSGraph = request.app.state.caps_graph
    profile = await db.get(Profile, learner_id)
    if profile is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Learner profile {learner_id} not found",
        )

    ov_result = await db.execute(
        select(LearnerStrandOverride).where(LearnerStrandOverride.learner_id == learner_id)
    )
    overrides = list(ov_result.scalars().all())
    ceilings = get_effective_grade_ceilings(profile.enrolled_grade, overrides)
    states = await _load_or_init_learner_states(db, graph, learner_id, ceilings)
    teacher_unlocked_ids = await _load_teacher_unlocked_node_ids(
        db, profile.enrolled_grade, profile.cohort_key
    )
    strand_statuses = compute_strand_ceiling_statuses(graph, states, ceilings)

    now = datetime.now(UTC)
    strand_summaries: list[StrandFrontierStatus] = []
    for strand in MacroStrandEnum:
        ceiling = ceilings[strand]
        eligible_ids = graph.get_strand_subgraph_nodes(strand, ceiling)
        mastered_cnt = sum(
            1
            for nid in eligible_ids
            if states.get(nid) is not None
            and states[nid].status == NodeStatusEnum.MASTERED.value
        )
        strand_summaries.append(
            StrandFrontierStatus(
                macro_strand=strand,
                strand=get_strand_label(strand, grade=profile.enrolled_grade),
                effective_grade_ceiling=ceiling,
                ceiling_status=strand_statuses[strand],
                mastered_count=mastered_cnt,
                total_eligible_nodes=len(eligible_ids),
            )
        )

    overlays: list[LearnerNodeOverlay] = []
    seen_overlay_ids: set[str] = set()
    sorted_bp_nodes = sorted(
        graph.all_blueprint_nodes,
        key=lambda bp: get_atp_sort_key(
            bp.node.id,
            grade=bp.node.grade,
            term=bp.term,
            display_order=bp.display_order,
        ),
    )
    ordered_nodes = [
        *(bp.node for bp in sorted_bp_nodes),
        *graph.all_nodes,
    ]
    for node in ordered_nodes:
        if node.id in seen_overlay_ids:
            continue
        seen_overlay_ids.add(node.id)
        st = states.get(node.id)
        if st is None:
            continue
        bp_rec = graph.get_blueprint_node(node.id) if graph.has_blueprint_node(node.id) else None
        effective_strand = bp_rec.node.macro_strand if bp_rec is not None else node.macro_strand
        atp = get_atp_metadata(node.id)
        r_val = 0.0
        if st.last_reviewed_at is not None and st.fsrs_stability > 0.0:
            last_rev = st.last_reviewed_at
            if last_rev.tzinfo is None:
                last_rev = last_rev.replace(tzinfo=UTC)
            elapsed = max(0.0, (now - last_rev).total_seconds() / 86400.0)
            r_val = compute_retrievability(st.fsrs_stability, elapsed)
        is_teacher_unlocked = (
            node.id in teacher_unlocked_ids
            and node.grade <= ceilings.get(effective_strand, 12)
        )
        incomplete_prereqs = _get_incomplete_prerequisite_ids(
            graph,
            node.id,
            states,
            compiled_only=graph.has_blueprint_node(node.id),
        )
        effective_status = (
            NodeStatusEnum.UNLOCKED
            if st.status == NodeStatusEnum.LOCKED.value and is_teacher_unlocked
            else NodeStatusEnum(st.status)
        )
        overlays.append(
            LearnerNodeOverlay(
                node_id=node.id,
                grade=node.grade,
                macro_strand=effective_strand,
                strand=get_strand_label(effective_strand, grade=node.grade),
                atp_term=atp.atp_term if atp is not None else (bp_rec.term if bp_rec is not None else None),
                atp_unit=atp.atp_unit if atp is not None else node.topic,
                atp_order=atp.atp_order if atp is not None else (bp_rec.display_order if bp_rec is not None else None),
                status=effective_status,
                retrievability=r_val,
                fsrs_stability=st.fsrs_stability,
                implicit_credit_buffer=st.implicit_credit_buffer,
                teacher_unlocked=is_teacher_unlocked,
                has_incomplete_prerequisites=bool(incomplete_prereqs),
                incomplete_prerequisite_ids=incomplete_prereqs,
            )
        )

    return CurriculumFrontierResponse(
        learner_id=learner_id,
        enrolled_grade=profile.enrolled_grade,
        strands=strand_summaries,
        nodes=overlays,
    )
