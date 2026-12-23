"""Educator Dashboard, Print Studio pack generator, grade-override, and Teacher God Mode routes."""

from __future__ import annotations

import re
import uuid
from datetime import date
from typing import Any, Literal

import jwt
from fastapi import APIRouter, Depends, Header, HTTPException, Path, Query, Request, status
from pydantic import BaseModel, Field
from sqlalchemy import delete, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.adaptive.router import get_effective_grade_ceilings, unlock_eligible_successors
from app.api.practice import (
    _client_safe_statement_reason_spec,
    _load_or_init_learner_states,
)
from app.config import get_settings
from app.curriculum.graph import ImmutableCAPSGraph
from app.db.models import (
    ActiveProblemSession,
    FSRSReviewEvent,
    LearnerNodeState,
    LearnerStrandOverride,
    MacroStrandEnum,
    Profile,
)
from app.db.session import get_db_session
from app.generators.geometry_proofs.templates import DBE_REASONS, render_single_line_proof_step
from app.services.problem_generator import generate_problem_for_node
from app.services.teacher_analytics import (
    get_activity_and_integrity,
    get_educator_leaderboard,
    get_learner_detail_and_parent_email,
    get_mastery_and_trouble_spots,
    get_morning_overview,
)

router = APIRouter(prefix="/v1/teacher", tags=["teacher"])

_SA_LARGE_INT_RE = re.compile(r"(?<![\\^_{A-Za-z0-9,])(\d{4,})(?![A-Za-z0-9_}])")


class TeacherGradeOverrideRequest(BaseModel):
    macro_strand: MacroStrandEnum
    override_max_grade: int = Field(ge=4, le=12)
    teacher_id: uuid.UUID | None = None


class TeacherGradeOverrideResponse(BaseModel):
    learner_id: uuid.UUID
    macro_strand: MacroStrandEnum
    effective_grade_ceiling: int
    newly_unlocked_node_ids: list[str]


class PrintStudioWorksheetItem(BaseModel):
    item_number: int
    seed: int
    prompt_sa_latex: str
    ui_input_type: str
    diagram_spec: dict[str, Any] | None = None
    visual_payload: dict[str, Any] | None = None
    mc_options: list[dict[str, Any]] | None = None
    statement_reason_spec: dict[str, Any] | None = None
    proof_line_prompt: dict[str, Any] | None = None


class PrintStudioMemoItem(BaseModel):
    item_number: int
    seed: int
    canonical_answers_sa: list[str]
    final_answer_sa: str
    worked_steps_sa: list[str]
    socratic_steps: list[dict[str, Any]]
    expected_reason_code: str | None = None
    expected_reason_sa: str | None = None
    correct_option_id: str | None = None
    correct_option_label: str | None = None


class PrintStudioPackResponse(BaseModel):
    node_id: str
    title: str
    topic: str
    grade: int
    macro_strand: MacroStrandEnum
    kp: int
    count: int
    seed: int
    working_mode: str | None = None
    calculator_policy: str | None = None
    lesson_markdown: str | None = None
    worksheet_items: list[PrintStudioWorksheetItem]
    memo_items: list[PrintStudioMemoItem]


class TeacherGodModeAnswerResponse(BaseModel):
    problem_instance_id: uuid.UUID
    node_id: str
    cognitive_level: int
    ui_input_type: str
    canonical_answers: list[str]
    raw_input: str
    correct_option_id: str | None = None
    correct_option_label: str | None = None
    expected_reason_code: str | None = None
    expected_reason_sa: str | None = None
    solution_steps_sa_latex: list[str] | None = None


class TeacherGodModeResetSelfResponse(BaseModel):
    educator_id: uuid.UUID
    cleared_active_sessions: int
    cleared_review_events: int
    cleared_node_states: int
    total_xp: int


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
            detail="Educator or admin role required to access teacher endpoints",
        )
    return claims


def _format_sa_thousands_in_text(text: str) -> str:
    """Insert SA space thousands separators into plain 4+ digit integers without disturbing LaTeX commands."""

    def _space_digits(match: re.Match[str]) -> str:
        digits = match.group(1)
        groups: list[str] = []
        while digits:
            groups.append(digits[-3:])
            digits = digits[:-3]
        groups.reverse()
        return " ".join(groups)

    return _SA_LARGE_INT_RE.sub(_space_digits, text)


def _format_sa_canonical_answer(raw: str, ui_input_type: str) -> str:
    """Format a canonical answer string using SA CAPS conventions (decimal comma, ^ powers, triad spaces)."""
    if ui_input_type == "single_select_mcq":
        return raw
    converted = re.sub(r"(\d)\.(?=\d)", r"\1,", raw.replace("**", "^"))
    return _format_sa_thousands_in_text(converted)


def _format_single_equals_steps(raw_steps: list[str]) -> list[str]:
    """Ensure worked memo lines use SA decimal commas and at most one equals sign per line."""
    out: list[str] = []
    for step in raw_steps:
        cleaned = re.sub(r"(\d)\.(?=\d)", r"\1,", step.strip())
        if not cleaned:
            continue
        # Only split chained equals outside LaTeX \text{...} / inequalities (<=, >=, !=, \neq)
        if cleaned.count("=") > 1 and "\\text{" not in cleaned and "<=" not in cleaned and ">=" not in cleaned:
            parts = [p.strip() for p in cleaned.split("=") if p.strip()]
            if len(parts) >= 2:
                out.append(f"{parts[0]} = {parts[1]}")
                for extra in parts[2:]:
                    out.append(f"= {extra}")
                continue
        out.append(cleaned)
    return out


def _resolve_reason_sa(
    expected_reason_code: str | None,
    accepted_reasons: list[str] | None = None,
) -> str | None:
    if expected_reason_code:
        return DBE_REASONS.get(expected_reason_code, expected_reason_code)
    if accepted_reasons:
        return str(accepted_reasons[0])
    return None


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


@router.get("/overview")
async def get_teacher_overview(
    request: Request,
    target_date: date | None = Query(default=None, alias="date"),
    grade: int = Query(default=9, ge=4, le=12),
    _claims: dict = Depends(require_teacher_role),
    db: AsyncSession = Depends(get_db_session),
) -> dict[str, Any]:
    """Return the Morning Door-Check, Needs Attention Today triage queue, and top bottleneck."""
    graph: ImmutableCAPSGraph = request.app.state.caps_graph
    return await get_morning_overview(db, target_date=target_date, grade=grade, graph=graph)


@router.get("/mastery")
async def get_teacher_mastery(
    request: Request,
    grade: int = Query(default=9, ge=4, le=12),
    _claims: dict = Depends(require_teacher_role),
    db: AsyncSession = Depends(get_db_session),
) -> dict[str, Any]:
    """Return macro-strand progress, class-by-node mastery matrix, and IXL-style trouble spots."""
    graph: ImmutableCAPSGraph = request.app.state.caps_graph
    return await get_mastery_and_trouble_spots(db, grade=grade, graph=graph)


@router.get("/activity")
async def get_teacher_activity(
    request: Request,
    days: int = Query(default=7, ge=1, le=90),
    grade: int = Query(default=9, ge=4, le=12),
    _claims: dict = Depends(require_teacher_role),
    db: AsyncSession = Depends(get_db_session),
) -> dict[str, Any]:
    """Return engagement metrics, Time vs Accuracy quadrants, soft integrity context, and spot-checks."""
    graph: ImmutableCAPSGraph = request.app.state.caps_graph
    return await get_activity_and_integrity(db, days=days, grade=grade, graph=graph)


@router.get("/leaderboard")
async def get_teacher_leaderboard(
    request: Request,
    window: Literal["week", "term"] = Query(default="week"),
    sort_by: Literal["mastered_nodes", "socratic_recoveries", "streak_days", "xp"] = Query(
        default="mastered_nodes"
    ),
    grade: int = Query(default=9, ge=4, le=12),
    _claims: dict = Depends(require_teacher_role),
    db: AsyncSession = Depends(get_db_session),
) -> dict[str, Any]:
    """Return the student-only educator leaderboard across a week (7 days) or term (90 days)."""
    graph: ImmutableCAPSGraph = request.app.state.caps_graph
    return await get_educator_leaderboard(
        db, window=window, sort_by=sort_by, grade=grade, graph=graph
    )


@router.get("/learners/{learner_id}")
async def get_teacher_learner_detail(
    request: Request,
    learner_id: uuid.UUID = Path(...),
    days: int = Query(default=7, ge=1, le=90),
    _claims: dict = Depends(require_teacher_role),
    db: AsyncSession = Depends(get_db_session),
) -> dict[str, Any]:
    """Return detailed learner diagnostics, 60-item attempt timeline, and email-ready parent summary."""
    graph: ImmutableCAPSGraph = request.app.state.caps_graph
    detail = await get_learner_detail_and_parent_email(
        db, learner_id=learner_id, days=days, graph=graph
    )
    if detail is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Learner profile {learner_id} not found",
        )
    return detail


@router.get(
    "/curriculum/nodes/{node_id}/pack",
    response_model=PrintStudioPackResponse,
)
async def generate_print_studio_pack(
    request: Request,
    node_id: str = Path(...),
    kp: int = Query(default=1, ge=1, le=4),
    count: int = Query(default=6, ge=1, le=12),
    seed: int = Query(default=101),
    _claims: dict = Depends(require_teacher_role),
) -> PrintStudioPackResponse:
    """Generate a printable lesson, worksheet (no answers), and SA CAPS memorandum pack for any node."""
    graph: ImmutableCAPSGraph = request.app.state.caps_graph
    if not graph.has_node(node_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Curriculum node '{node_id}' not found",
        )

    bp = graph.get_blueprint_node(node_id) if graph.has_blueprint_node(node_id) else None
    node = bp.node if bp is not None else graph.get_node(node_id)
    lesson_markdown = graph.get_lesson_markdown(node_id)

    selected_variants: list[tuple[int, Any]] = []
    seen_prompt_keys: set[str] = set()
    fallback_variants: list[tuple[int, Any]] = []

    max_attempts = max(count * 25, 100)
    for attempt in range(max_attempts):
        if len(selected_variants) >= count:
            break
        cand_seed = seed + attempt
        try:
            bundle = generate_problem_for_node(
                node,
                cognitive_level=kp,
                seed=cand_seed,
                is_placement_mc=False,
            )
        except NotImplementedError as exc:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail=str(exc),
            ) from exc

        prompt_key = re.sub(r"\s+", "", bundle.prompt_sa_latex or "")
        if prompt_key not in seen_prompt_keys:
            seen_prompt_keys.add(prompt_key)
            selected_variants.append((cand_seed, bundle))
        elif len(fallback_variants) < count:
            fallback_variants.append((cand_seed, bundle))

    while len(selected_variants) < count and fallback_variants:
        selected_variants.append(fallback_variants.pop(0))

    worksheet_items: list[PrintStudioWorksheetItem] = []
    memo_items: list[PrintStudioMemoItem] = []

    for item_idx, (used_seed, bundle) in enumerate(selected_variants, start=1):
        ui_type = str(bundle.ui_input_type or "math_input")
        safe_sr_spec = _client_safe_statement_reason_spec(bundle.statement_reason_spec)
        worksheet_items.append(
            PrintStudioWorksheetItem(
                item_number=item_idx,
                seed=used_seed,
                prompt_sa_latex=bundle.prompt_sa_latex,
                ui_input_type=ui_type,
                diagram_spec=bundle.diagram_spec,
                visual_payload=(
                    bundle.visual_payload.model_dump(mode="json")
                    if bundle.visual_payload is not None
                    else None
                ),
                mc_options=(
                    [opt.model_dump(mode="json") for opt in bundle.mc_options]
                    if bundle.mc_options
                    else None
                ),
                statement_reason_spec=(
                    safe_sr_spec.model_dump(mode="json") if safe_sr_spec is not None else None
                ),
                proof_line_prompt=(
                    bundle.proof_line_prompt.model_dump(mode="json")
                    if bundle.proof_line_prompt is not None
                    else None
                ),
            )
        )

        canonical_sa = [
            _format_sa_canonical_answer(str(ans), ui_type)
            for ans in (bundle.canonical_expr_strings or [])
        ]
        correct_opt_id = bundle.correct_option_id
        correct_opt_label: str | None = None
        if correct_opt_id and bundle.mc_options:
            for opt in bundle.mc_options:
                if opt.option_id.upper() == correct_opt_id.upper():
                    correct_opt_label = opt.label_sa_latex
                    break

        reason_sa = _resolve_reason_sa(bundle.expected_reason_code, bundle.accepted_reasons)

        if ui_type == "single_select_mcq" and correct_opt_label:
            final_answer_sa = f"{correct_opt_id}: {correct_opt_label}"
        elif ui_type == "multi_line_steps" and canonical_sa:
            final_answer_sa = canonical_sa[-1]
        else:
            final_answer_sa = "; ".join(canonical_sa)

        if bundle.expected_reason_code and final_answer_sa:
            final_answer_sa = render_single_line_proof_step(
                final_answer_sa, bundle.expected_reason_code
            )
        elif reason_sa and final_answer_sa and reason_sa not in final_answer_sa:
            final_answer_sa = f"{final_answer_sa}  [{reason_sa}]"

        raw_steps = list(bundle.solution_steps_sa_latex or [])
        if raw_steps:
            worked_steps_sa = _format_single_equals_steps(raw_steps)
        elif ui_type == "multi_line_steps" and canonical_sa:
            worked_steps_sa = _format_single_equals_steps(canonical_sa)
        elif final_answer_sa:
            worked_steps_sa = [final_answer_sa]
        else:
            worked_steps_sa = []

        socratic_payload = [
            {
                "step_index": step.step_index,
                "hint_sa_latex": step.hint_sa_latex,
                "expected_sub_answer_exprs": [
                    _format_sa_canonical_answer(str(expr), "math_input")
                    for expr in step.expected_sub_answer_exprs
                ],
            }
            for step in (bundle.socratic_steps or [])
        ]

        memo_items.append(
            PrintStudioMemoItem(
                item_number=item_idx,
                seed=used_seed,
                canonical_answers_sa=canonical_sa,
                final_answer_sa=final_answer_sa,
                worked_steps_sa=worked_steps_sa,
                socratic_steps=socratic_payload,
                expected_reason_code=bundle.expected_reason_code,
                expected_reason_sa=reason_sa,
                correct_option_id=correct_opt_id,
                correct_option_label=correct_opt_label,
            )
        )

    return PrintStudioPackResponse(
        node_id=node.id,
        title=bp.title if bp is not None else (node.micro_concept or node.topic),
        topic=node.topic,
        grade=int(node.grade),
        macro_strand=node.macro_strand,
        kp=kp,
        count=len(worksheet_items),
        seed=seed,
        working_mode=bp.working_mode if bp is not None else None,
        calculator_policy=bp.calculator_policy if bp is not None else None,
        lesson_markdown=lesson_markdown,
        worksheet_items=worksheet_items,
        memo_items=memo_items,
    )


@router.get("/god-mode/answer", response_model=TeacherGodModeAnswerResponse)
async def teacher_god_mode_answer(
    problem_instance_id: uuid.UUID = Query(...),
    _claims: dict = Depends(require_teacher_role),
    db: AsyncSession = Depends(get_db_session),
) -> TeacherGodModeAnswerResponse:
    """Return the canonical SA-formatted answer for an active problem session (educators only)."""
    session_row = await db.get(ActiveProblemSession, problem_instance_id)
    if session_row is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Active problem session {problem_instance_id} not found",
        )

    sol_data = dict(session_row.canonical_solution_server_only or {})
    ui_input_type = str(sol_data.get("ui_input_type") or "math_input")
    raw_canonical_answers = [str(x) for x in sol_data.get("canonical_expr_strings", [])]
    canonical_answers = [
        _format_sa_canonical_answer(ans, ui_input_type) for ans in raw_canonical_answers
    ]

    correct_opt_id: str | None = sol_data.get("correct_option_id")
    mc_options: list[dict[str, Any]] = list(sol_data.get("mc_options") or [])
    correct_opt_label: str | None = None
    if correct_opt_id and mc_options:
        for opt in mc_options:
            if str(opt.get("option_id", "")).upper() == correct_opt_id.upper():
                correct_opt_label = str(opt.get("label_sa_latex", ""))
                break

    if ui_input_type == "single_select_mcq" and correct_opt_label:
        raw_input = correct_opt_label
    elif ui_input_type == "multi_line_steps":
        lines = [ans.strip() for ans in canonical_answers if ans.strip()]
        if lines and "=" not in lines[-1]:
            lines[-1] = f"x = {lines[-1]}"
        raw_input = "\n".join(lines)
    else:
        raw_input = "; ".join(canonical_answers)

    expected_reason_code = sol_data.get("expected_reason_code")
    expected_reason_sa = _resolve_reason_sa(
        expected_reason_code,
        sol_data.get("accepted_reasons"),
    )
    raw_steps = sol_data.get("solution_steps_sa_latex")
    formatted_steps = (
        _format_single_equals_steps([str(s) for s in raw_steps])
        if isinstance(raw_steps, list)
        else None
    )

    return TeacherGodModeAnswerResponse(
        problem_instance_id=problem_instance_id,
        node_id=session_row.node_id,
        cognitive_level=int(session_row.cognitive_level),
        ui_input_type=ui_input_type,
        canonical_answers=canonical_answers,
        raw_input=raw_input,
        correct_option_id=correct_opt_id,
        correct_option_label=correct_opt_label,
        expected_reason_code=expected_reason_code,
        expected_reason_sa=expected_reason_sa,
        solution_steps_sa_latex=formatted_steps,
    )


@router.post("/god-mode/reset-self", response_model=TeacherGodModeResetSelfResponse)
async def teacher_god_mode_reset_self(
    claims: dict = Depends(require_teacher_role),
    db: AsyncSession = Depends(get_db_session),
) -> TeacherGodModeResetSelfResponse:
    """Reset only the authenticated educator's own practice sessions, review events, node states, and XP."""
    raw_sub = claims.get("sub")
    if raw_sub is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Educator identity missing from JWT sub claim",
        )
    try:
        educator_id = uuid.UUID(str(raw_sub))
    except (ValueError, TypeError) as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid JWT subject claim",
        ) from exc

    profile = await db.get(Profile, educator_id)
    if profile is not None and profile.role == "student":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Teacher God Mode reset cannot operate on a student profile",
        )

    # Clear self-referencing parent_problem_id pointers before deleting ActiveProblemSession rows
    await db.execute(
        update(ActiveProblemSession)
        .where(ActiveProblemSession.learner_id == educator_id)
        .values(parent_problem_id=None)
    )
    res_sessions = await db.execute(
        delete(ActiveProblemSession).where(ActiveProblemSession.learner_id == educator_id)
    )
    res_events = await db.execute(
        delete(FSRSReviewEvent).where(FSRSReviewEvent.learner_id == educator_id)
    )
    res_states = await db.execute(
        delete(LearnerNodeState).where(LearnerNodeState.learner_id == educator_id)
    )

    if profile is not None:
        profile.total_xp = 0

    await db.flush()

    return TeacherGodModeResetSelfResponse(
        educator_id=educator_id,
        cleared_active_sessions=int(res_sessions.rowcount or 0),
        cleared_review_events=int(res_events.rowcount or 0),
        cleared_node_states=int(res_states.rowcount or 0),
        total_xp=0,
    )
