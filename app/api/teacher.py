"""Educator Dashboard, Print Studio pack generator, grade-override, and Teacher God Mode routes."""

from __future__ import annotations

import json
import re
import uuid
from datetime import date, datetime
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
    master_node_for_learner,
)
from app.config import get_settings
from app.curriculum.atp import get_atp_metadata, get_atp_sort_key, get_strand_label
from app.curriculum.graph import ImmutableCAPSGraph
from app.db.models import (
    ActiveProblemSession,
    ClassNodeUnlock,
    FSRSReviewEvent,
    LearnerNodeState,
    LearnerStrandOverride,
    MacroStrandEnum,
    NodeStatusEnum,
    Profile,
    utc_now,
)
from app.db.session import get_db_session
from app.generators.geometry_proofs.templates import DBE_REASONS, render_single_line_proof_step
from app.services.print_studio_normaliser import (
    is_number_set_classification_item,
    normalise_print_memo_text,
    normalise_print_prompt,
    standardise_number_set_memo_answers,
)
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


class TeacherClassUnlockRequest(BaseModel):
    unlocked: bool = True
    grade: int = Field(default=9, ge=4, le=12)
    cohort_key: str = Field(default="default", min_length=1, max_length=64)


class TeacherClassUnlockResponse(BaseModel):
    node_id: str
    title: str | None = None
    grade: int
    cohort_key: str
    atp_term: int | None = None
    atp_unit: str | None = None
    atp_order: int | None = None
    strand: str | None = None
    teacher_unlocked: bool
    unlocked_by_teacher_id: uuid.UUID
    updated_at: datetime


class ClassUnlockTopicItem(BaseModel):
    node_id: str
    title: str
    grade: int
    term: int | None = None
    atp_term: int | None = None
    atp_unit: str | None = None
    atp_order: int | None = None
    macro_strand: str
    strand: str
    teacher_unlocked: bool
    unlocked_by_teacher_id: uuid.UUID | None = None
    updated_at: datetime | None = None


class ClassUnlockListResponse(BaseModel):
    grade: int
    cohort_key: str
    unlocked_node_ids: list[str]
    unlocks: list[TeacherClassUnlockResponse]
    topics: list[ClassUnlockTopicItem] = Field(default_factory=list)


class PrintStudioWorksheetItem(BaseModel):
    item_number: int
    kp: int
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
    kp: int
    seed: int
    canonical_answers_sa: list[str]
    final_answer_sa: str
    worked_steps_sa: list[str]
    socratic_steps: list[dict[str, Any]]
    expected_reason_code: str | None = None
    expected_reason_sa: str | None = None
    correct_option_id: str | None = None
    correct_option_label: str | None = None
    solution_visual_spec: dict[str, Any] | None = None


class PrintStudioPackResponse(BaseModel):
    node_id: str
    title: str
    topic: str
    grade: int
    atp_term: int | None = None
    atp_unit: str | None = None
    atp_order: int | None = None
    macro_strand: MacroStrandEnum
    strand: str | None = None
    kp: int
    kp_counts: dict[str, int]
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


class TeacherGodModeMasterSelfRequest(BaseModel):
    node_id: str = Field(..., min_length=1)


class TeacherGodModeMasterSelfResponse(BaseModel):
    node_id: str
    status: str
    unlocked_nodes: list[str]


LOCAL_DEV_TEACHER_SUB = "00000000-0000-4000-9000-000000000001"


def require_teacher_role(
    authorization: str | None = Header(default=None),
) -> dict[str, Any]:
    """Verify Bearer JWT with role in {'teacher', 'admin'}, with local-dev fallback when auth is disabled."""
    settings = get_settings()
    if authorization is None or not authorization.strip():
        if not settings.effective_require_auth:
            return {
                "sub": LOCAL_DEV_TEACHER_SUB,
                "role": "teacher",
                "email": "local-dev-teacher@harvestschools.org.za",
                "display_name": "Local Dev Teacher",
            }
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing Bearer authorization token",
        )

    if not authorization.startswith("Bearer "):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing Bearer authorization token",
        )
    token = authorization.removeprefix("Bearer ").strip()
    if not token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing Bearer authorization token",
        )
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


_LATEX_TEXT_CMD_RE = re.compile(r"\\(?:text|mathrm|operatorname|textbf|textit)\{([^{}]*)\}")
_TRAILING_GEOMETRY_REASON_RE = re.compile(r"\s+(?:\([^()]+\)|\[[^\[\]]+\])\.?$")
_COMMON_TWO_LETTER_PROSE_WORDS = frozenset(
    {
        "am", "an", "as", "at", "be", "by", "do", "go", "he", "if",
        "in", "is", "it", "me", "my", "no", "of", "on", "or", "so",
        "to", "up", "us", "we",
    }
)
_MATH_TOKEN_WORDS = frozenset(
    {
        "sin", "cos", "tan", "cot", "sec", "csc", "log", "exp", "sqrt",
        "abs", "mod", "lcm", "hcf", "gcd", "min", "max", "lhs", "rhs",
        "cm", "mm", "km", "kg", "ml", "mg",
    }
)


def _format_sa_canonical_answer(raw: str, ui_input_type: str) -> str:
    """Format a canonical answer string using SA CAPS conventions (decimal comma, ^ powers, triad spaces)."""
    if ui_input_type == "single_select_mcq":
        return raw
    converted = re.sub(r"(\d)\.(?=\d)", r"\1,", raw.replace("**", "^"))
    return _format_sa_thousands_in_text(converted)


_SA_COORD_SCALAR_RE = re.compile(
    r"^[+-]?(?:\d+(?:,\d+)?(?:/\d+)?|\d{1,3}(?: \d{3})+(?:,\d+)?)$"
)
_SA_SINGLE_COORD_STR_RE = re.compile(
    r"^\(?\s*([+-]?(?:\d+(?:,\d+)?(?:/\d+)?|\d{1,3}(?: \d{3})+(?:,\d+)?))\s*;\s*"
    r"([+-]?(?:\d+(?:,\d+)?(?:/\d+)?|\d{1,3}(?: \d{3})+(?:,\d+)?))\s*\)?$"
)
_COORD_PROMPT_SIGNAL_RE = re.compile(
    r"(?:\(\s*x\s*(?:\\\s*)?;\s*(?:\\\s*)?y\s*\)|"
    r"\(\s*[a-z]\s*(?:\\\s*)?;\s*(?:\\\s*)?0\s*\)|"
    r"\(\s*0\s*(?:\\\s*)?;\s*(?:\\\s*)?[a-z]\s*\)|"
    r"\bcoordinates?\b|\bordered pair\b|\b[xy]-intercept\b|\bpoint of intersection\b)",
    re.IGNORECASE,
)


def _format_mcq_final_answer(option_id: str | None, option_label: str | None) -> str:
    """Format a single-select MCQ memo answer cleanly as 'Option X: <label>' without duplicating X."""
    opt_id = (option_id or "").strip().upper()
    label = (option_label or "").strip()
    if opt_id and label:
        redundant_prefix = re.compile(
            rf"^(?:Option\s+)?{re.escape(opt_id)}\s*:\s*",
            re.IGNORECASE,
        )
        clean_label = redundant_prefix.sub("", label).strip()
        return f"Option {opt_id}: {clean_label}" if clean_label else f"Option {opt_id}"
    if opt_id:
        return f"Option {opt_id}"
    return label


def _has_coordinate_pair_signal(bundle: Any) -> bool:
    """Return True when bundle metadata or prompt indicates a single Cartesian coordinate-pair answer."""
    seed_params = getattr(bundle, "seed_parameters", None) or {}
    if seed_params.get("target_x") is not None and seed_params.get("target_y") is not None:
        return True
    worked_example = getattr(bundle, "worked_example", None)
    if worked_example is not None and getattr(worked_example, "faded_step_input_type", None) == "coordinate":
        return True
    prompt = getattr(bundle, "prompt_sa_latex", None) or ""
    return bool(_COORD_PROMPT_SIGNAL_RE.search(prompt))


def _format_single_coordinate_pair_answer(
    canonical_sa: list[str],
    *,
    ui_input_type: str,
    bundle: Any,
) -> str | None:
    """Format a single Cartesian coordinate pair in SA '(x ; y)' notation without affecting multi-part answers."""
    if ui_input_type != "math_input":
        return None
    if len(canonical_sa) == 2:
        x_part = canonical_sa[0].strip()
        y_part = canonical_sa[1].strip()
        if (
            _SA_COORD_SCALAR_RE.match(x_part)
            and _SA_COORD_SCALAR_RE.match(y_part)
            and _has_coordinate_pair_signal(bundle)
        ):
            return f"({x_part} ; {y_part})"
    elif len(canonical_sa) == 1:
        raw_pair = canonical_sa[0].strip()
        match = _SA_SINGLE_COORD_STR_RE.match(raw_pair)
        if match and (
            (raw_pair.startswith("(") and raw_pair.endswith(")"))
            or _has_coordinate_pair_signal(bundle)
        ):
            return f"({match.group(1)} ; {match.group(2)})"
    return None


def _normalise_parenthesised_coord_spacing(raw: str) -> str:
    """Normalise '(x;y)' spacing to SA '(x ; y)' for already-parenthesised coordinate strings."""
    stripped = raw.strip()
    if stripped.startswith("(") and stripped.endswith(")"):
        match = _SA_SINGLE_COORD_STR_RE.match(stripped)
        if match:
            return f"({match.group(1)} ; {match.group(2)})"
    return raw


def _is_proof_rows_json(raw: str) -> bool:
    """Return True if raw is a JSON array of geometry proof-row dicts (statement/reason)."""
    stripped = raw.strip()
    if not stripped.startswith("["):
        return False
    try:
        parsed = json.loads(stripped)
    except (ValueError, TypeError):
        return False
    return (
        isinstance(parsed, list)
        and len(parsed) > 0
        and all(isinstance(row, dict) for row in parsed)
        and any("statement" in row or "reason" in row for row in parsed)
    )


def _format_sa_reason_part(raw_reason: str) -> str:
    """Format a geometric reason token cleanly in SA CAPS notation with no raw '|' characters."""
    reason = " ".join(raw_reason.strip().split())
    reason = re.sub(r"(\d)\.(?=\d)", r"\1,", reason)
    reason = _format_sa_thousands_in_text(reason)
    if "|||" in reason:
        if "$" in reason:
            reason = reason.replace("|||", r"\mid\mid\mid")
        else:
            reason = reason.replace("|||", r"$\mid\mid\mid$")
    if "|" in reason:
        reason = " ".join(reason.replace("|", " ").split())
    if "\\" in reason and "$" not in reason:
        reason = f"${reason}$"
    return reason


def _split_and_format_pipe_answer(raw: str, ui_input_type: str) -> tuple[str, bool]:
    """Split a pipe-delimited 'value|reason' canonical answer into clean SA CAPS same-line form."""
    if "|" not in raw:
        return _format_sa_canonical_answer(raw, ui_input_type), False

    left, right = raw.split("|", 1)
    value_part = left.strip()
    reason_part = right.strip()
    if value_part and reason_part:
        formatted_value = _format_sa_canonical_answer(value_part, ui_input_type)
        formatted_reason = _format_sa_reason_part(reason_part)
        return f"{formatted_value}  ({formatted_reason})", True

    cleaned = " ".join(raw.replace("|", " ").split())
    return _format_sa_canonical_answer(cleaned, ui_input_type), False


def _normalise_reason_for_dedup(text: str) -> str:
    """Normalise an answer or reason string for duplicate-reason detection."""
    s = text
    for _ in range(4):
        updated = _LATEX_TEXT_CMD_RE.sub(r"\1", s)
        if updated == s:
            break
        s = updated
    replacements = (
        (r"\equiv", "≡"),
        (r"\triangle", "△"),
        (r"\angle", "∠"),
        (r"\parallel", "∥"),
        (r"\mid\mid\mid", "|||"),
        (r"\perp", "⊥"),
        (r"\quad", " "),
        (r"^\circ", "°"),
        (r"\circ", "°"),
        ("$", ""),
    )
    for src, dst in replacements:
        s = s.replace(src, dst)
    return re.sub(r"[\s()\[\]{},;.:]+", "", s).lower()


def _final_answer_has_reason(
    final_answer: str,
    reason_text: str | None,
    expected_reason_code: str | None = None,
) -> bool:
    """Return True when final_answer already contains the geometric reason."""
    norm_answer = _normalise_reason_for_dedup(final_answer)
    candidates: list[str] = []
    if reason_text:
        candidates.append(reason_text)
    if expected_reason_code:
        candidates.append(expected_reason_code)
        mapped = DBE_REASONS.get(expected_reason_code)
        if mapped:
            candidates.append(mapped)
    for cand in candidates:
        norm_cand = _normalise_reason_for_dedup(cand)
        if norm_cand and norm_cand in norm_answer:
            return True
    return False


def _unescaped_dollar_positions(text: str) -> list[int]:
    """Return indices of all unescaped '$' delimiters in text."""
    positions: list[int] = []
    i = 0
    while i < len(text):
        if text[i] == "\\":
            i += 2
            continue
        if text[i] == "$":
            positions.append(i)
        i += 1
    return positions


def _is_prose_explanation_line(text: str) -> bool:
    """Return True if text has multiple natural-language words outside LaTeX commands and \\text{...}."""
    stripped = text
    for _ in range(4):
        updated = _LATEX_TEXT_CMD_RE.sub(" ", stripped)
        if updated == stripped:
            break
        stripped = updated
    stripped = re.sub(r"\\[A-Za-z]+", " ", stripped)
    tokens = re.findall(r"[A-Za-z]{2,}", stripped)
    prose_words = 0
    for tok in tokens:
        if tok.isupper():
            continue
        lower = tok.lower()
        if lower in _MATH_TOKEN_WORDS:
            continue
        if len(tok) >= 3 or lower in _COMMON_TWO_LETTER_PROSE_WORDS:
            prose_words += 1
    return prose_words >= 2


def _split_top_level_equals(expr: str) -> list[str]:
    """Split a purely mathematical expression on top-level '=' operators."""
    split_indices: list[int] = []
    paren_depth = 0
    bracket_depth = 0
    brace_depth = 0
    n = len(expr)
    i = 0
    while i < n:
        ch = expr[i]
        if ch == "\\":
            i += 2
            continue
        if ch == "(":
            paren_depth += 1
        elif ch == ")":
            paren_depth = max(0, paren_depth - 1)
        elif ch == "[":
            bracket_depth += 1
        elif ch == "]":
            bracket_depth = max(0, bracket_depth - 1)
        elif ch == "{":
            brace_depth += 1
        elif ch == "}":
            brace_depth = max(0, brace_depth - 1)
        elif ch == "=" and paren_depth == 0 and bracket_depth == 0 and brace_depth == 0:
            prev_ch = expr[i - 1] if i > 0 else ""
            next_ch = expr[i + 1] if i + 1 < n else ""
            if prev_ch not in {"<", ">", "!", ":", "="} and next_ch != "=":
                split_indices.append(i)
        i += 1

    if len(split_indices) < 2:
        return [expr]

    parts: list[str] = []
    start = 0
    for idx in split_indices:
        parts.append(expr[start:idx].strip())
        start = idx + 1
    parts.append(expr[start:].strip())
    if any(not part for part in parts):
        return [expr]
    return parts


def _format_single_equals_steps(raw_steps: list[str]) -> list[str]:
    """Ensure worked memo lines use SA decimal commas and at most one equals sign per line.

    Prose explanation sentences, geometry proof lines with same-line reasons, and inline
    `$ ... $` math spans are kept intact so LaTeX delimiters never break.
    """
    out: list[str] = []
    for step in raw_steps:
        cleaned = re.sub(r"(\d)\.(?=\d)", r"\1,", step.strip())
        if not cleaned:
            continue

        dollar_positions = _unescaped_dollar_positions(cleaned)
        if len(dollar_positions) % 2 != 0:
            out.append(cleaned)
            continue

        if (
            "\\text{" in cleaned
            or "\\quad" in cleaned
            or "<=" in cleaned
            or ">=" in cleaned
            or "!=" in cleaned
            or "\\neq" in cleaned
            or "\\le" in cleaned
            or "\\ge" in cleaned
        ):
            out.append(cleaned)
            continue

        if _is_prose_explanation_line(cleaned) or _TRAILING_GEOMETRY_REASON_RE.search(cleaned):
            out.append(cleaned)
            continue

        if len(dollar_positions) == 0:
            wrapped_in_dollars = False
            math_body = cleaned
        elif (
            len(dollar_positions) == 2
            and dollar_positions[0] == 0
            and dollar_positions[1] == len(cleaned) - 1
        ):
            wrapped_in_dollars = True
            math_body = cleaned[1:-1].strip()
            if _TRAILING_GEOMETRY_REASON_RE.search(math_body):
                out.append(cleaned)
                continue
        else:
            out.append(cleaned)
            continue

        if ", " in math_body or "; " in math_body or ":" in math_body:
            out.append(cleaned)
            continue

        parts = _split_top_level_equals(math_body)
        if len(parts) >= 3:
            if wrapped_in_dollars:
                out.append(f"${parts[0]} = {parts[1]}$")
                for extra in parts[2:]:
                    out.append(f"$= {extra}$")
            else:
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


@router.get("/class-unlocks", response_model=ClassUnlockListResponse)
async def list_class_node_unlocks(
    request: Request,
    grade: int = Query(default=9, ge=4, le=12),
    cohort_key: str = Query(default="default", min_length=1, max_length=64),
    _claims: dict = Depends(require_teacher_role),
    db: AsyncSession = Depends(get_db_session),
) -> ClassUnlockListResponse:
    """List active class-level teacher node unlocks and ATP-ordered grade topics (separate from Teacher God Mode)."""
    graph: ImmutableCAPSGraph = request.app.state.caps_graph
    normalized_cohort = cohort_key.strip() or "default"
    res = await db.execute(
        select(ClassNodeUnlock).where(
            ClassNodeUnlock.enrolled_grade == grade,
            ClassNodeUnlock.cohort_key == normalized_cohort,
            ClassNodeUnlock.is_unlocked.is_(True),
        )
    )
    rows = list(res.scalars().all())
    rows.sort(key=lambda r: get_atp_sort_key(r.node_id, grade=int(r.enrolled_grade)))
    unlock_by_node = {row.node_id: row for row in rows}

    items: list[TeacherClassUnlockResponse] = []
    for row in rows:
        bp = graph.get_blueprint_node(row.node_id) if graph.has_blueprint_node(row.node_id) else None
        node = bp.node if bp is not None else (graph.get_node(row.node_id) if graph.has_node(row.node_id) else None)
        atp = get_atp_metadata(row.node_id)
        items.append(
            TeacherClassUnlockResponse(
                node_id=row.node_id,
                title=bp.title if bp is not None else (node.micro_concept if node is not None else row.node_id),
                grade=int(row.enrolled_grade),
                cohort_key=row.cohort_key,
                atp_term=atp.atp_term if atp is not None else (bp.term if bp is not None else None),
                atp_unit=atp.atp_unit if atp is not None else (node.topic if node is not None else None),
                atp_order=atp.atp_order if atp is not None else (bp.display_order if bp is not None else None),
                strand=(
                    get_strand_label(node.macro_strand, grade=int(row.enrolled_grade))
                    if node is not None
                    else None
                ),
                teacher_unlocked=bool(row.is_unlocked),
                unlocked_by_teacher_id=row.unlocked_by_teacher_id,
                updated_at=row.updated_at,
            )
        )

    grade_bps = sorted(
        (bp for bp in graph.compiled_blueprint_nodes if bp.node.grade == grade),
        key=lambda bp: get_atp_sort_key(
            bp.node.id,
            grade=bp.node.grade,
            term=bp.term,
            display_order=bp.display_order,
        ),
    )
    topics: list[ClassUnlockTopicItem] = []
    for bp in grade_bps:
        nid = bp.node.id
        atp = get_atp_metadata(nid)
        unlock_row = unlock_by_node.get(nid)
        topics.append(
            ClassUnlockTopicItem(
                node_id=nid,
                title=bp.title,
                grade=bp.node.grade,
                term=bp.term,
                atp_term=atp.atp_term if atp is not None else bp.term,
                atp_unit=atp.atp_unit if atp is not None else bp.node.topic,
                atp_order=atp.atp_order if atp is not None else bp.display_order,
                macro_strand=bp.node.macro_strand.value,
                strand=get_strand_label(bp.node.macro_strand, grade=bp.node.grade),
                teacher_unlocked=unlock_row is not None,
                unlocked_by_teacher_id=(
                    unlock_row.unlocked_by_teacher_id if unlock_row is not None else None
                ),
                updated_at=unlock_row.updated_at if unlock_row is not None else None,
            )
        )

    return ClassUnlockListResponse(
        grade=grade,
        cohort_key=normalized_cohort,
        unlocked_node_ids=[item.node_id for item in items],
        unlocks=items,
        topics=topics,
    )


@router.put("/class-unlocks/{node_id}", response_model=TeacherClassUnlockResponse)
async def set_class_node_unlock(
    payload: TeacherClassUnlockRequest,
    request: Request,
    node_id: str = Path(...),
    claims: dict = Depends(require_teacher_role),
    db: AsyncSession = Depends(get_db_session),
) -> TeacherClassUnlockResponse:
    """Toggle 'Unlock for Class' on any curriculum node (grants access only, never mutates mastery)."""
    graph: ImmutableCAPSGraph = request.app.state.caps_graph
    if not graph.has_node(node_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Curriculum node '{node_id}' not found",
        )

    sub_claim = claims.get("sub")
    if sub_claim is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Teacher identity missing from JWT sub claim",
        )
    try:
        teacher_id = uuid.UUID(str(sub_claim))
    except (ValueError, TypeError) as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid JWT subject claim",
        ) from exc

    normalized_cohort = payload.cohort_key.strip() or "default"
    now = utc_now()
    existing = await db.get(
        ClassNodeUnlock,
        (node_id, payload.grade, normalized_cohort),
    )
    if existing is None:
        row = ClassNodeUnlock(
            node_id=node_id,
            enrolled_grade=payload.grade,
            cohort_key=normalized_cohort,
            is_unlocked=payload.unlocked,
            unlocked_by_teacher_id=teacher_id,
            unlocked_at=now,
            updated_at=now,
        )
        db.add(row)
    else:
        existing.is_unlocked = payload.unlocked
        existing.unlocked_by_teacher_id = teacher_id
        existing.updated_at = now
        if payload.unlocked:
            existing.unlocked_at = now
        row = existing

    await db.flush()
    bp = graph.get_blueprint_node(row.node_id) if graph.has_blueprint_node(row.node_id) else None
    node = bp.node if bp is not None else graph.get_node(row.node_id)
    atp = get_atp_metadata(row.node_id)
    return TeacherClassUnlockResponse(
        node_id=row.node_id,
        title=bp.title if bp is not None else node.micro_concept,
        grade=int(row.enrolled_grade),
        cohort_key=row.cohort_key,
        atp_term=atp.atp_term if atp is not None else (bp.term if bp is not None else None),
        atp_unit=atp.atp_unit if atp is not None else node.topic,
        atp_order=atp.atp_order if atp is not None else (bp.display_order if bp is not None else None),
        strand=get_strand_label(node.macro_strand, grade=int(row.enrolled_grade)),
        teacher_unlocked=bool(row.is_unlocked),
        unlocked_by_teacher_id=row.unlocked_by_teacher_id,
        updated_at=row.updated_at,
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
    window: Literal["week", "weekly", "term", "year"] = Query(default="weekly"),
    sort_by: Literal[
        "mastered_nodes", "socratic_recoveries", "streak_days", "daily_streak", "xp"
    ]
    | None = Query(default=None),
    rank_by: Literal[
        "mastered_nodes", "socratic_recoveries", "streak_days", "daily_streak", "xp"
    ]
    | None = Query(default=None),
    grade: int = Query(default=9, ge=4, le=12),
    _claims: dict = Depends(require_teacher_role),
    db: AsyncSession = Depends(get_db_session),
) -> dict[str, Any]:
    """Return the student-only educator leaderboard across weekly (7d), term (90d), or year (365d) windows."""
    graph: ImmutableCAPSGraph = request.app.state.caps_graph
    return await get_educator_leaderboard(
        db,
        window=window,
        sort_by=sort_by,
        rank_by=rank_by,
        grade=grade,
        graph=graph,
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
    count: int = Query(default=6, ge=1, le=20),
    seed: int = Query(default=101),
    kp1: int | None = Query(default=None, ge=0, le=20),
    kp2: int | None = Query(default=None, ge=0, le=20),
    kp3: int | None = Query(default=None, ge=0, le=20),
    kp4: int | None = Query(default=None, ge=0, le=20),
    _claims: dict = Depends(require_teacher_role),
) -> PrintStudioPackResponse:
    """Generate a printable lesson, worksheet (no answers), and SA CAPS memorandum pack for any node."""
    graph: ImmutableCAPSGraph = request.app.state.caps_graph
    if not graph.has_node(node_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Curriculum node '{node_id}' not found",
        )

    if any(val is not None for val in (kp1, kp2, kp3, kp4)):
        generation_plan: list[tuple[int, int]] = [
            (1, kp1 or 0),
            (2, kp2 or 0),
            (3, kp3 or 0),
            (4, kp4 or 0),
        ]
        total_requested = sum(target_count for _, target_count in generation_plan)
        if total_requested < 1:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Select at least 1 question across KP 1 to KP 4.",
            )
        if total_requested > 40:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="A Print Studio pack can include at most 40 questions across KP 1 to KP 4.",
            )
    else:
        generation_plan = [(kp, count)]

    bp = graph.get_blueprint_node(node_id) if graph.has_blueprint_node(node_id) else None
    node = bp.node if bp is not None else graph.get_node(node_id)
    lesson_markdown = graph.get_lesson_markdown(node_id)

    selected_variants: list[tuple[int, int, Any]] = []
    seen_prompt_keys: set[str] = set()

    for kp_level, target_count in generation_plan:
        if target_count <= 0:
            continue
        kp_base_seed = seed + (kp_level - 1) * 1000
        kp_selected: list[tuple[int, int, Any]] = []
        kp_fallback: list[tuple[int, int, Any]] = []

        max_attempts = max(target_count * 25, 100)
        for attempt in range(max_attempts):
            if len(kp_selected) >= target_count:
                break
            cand_seed = kp_base_seed + attempt
            try:
                bundle = generate_problem_for_node(
                    node,
                    cognitive_level=kp_level,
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
                kp_selected.append((kp_level, cand_seed, bundle))
            elif len(kp_fallback) < target_count:
                kp_fallback.append((kp_level, cand_seed, bundle))

        while len(kp_selected) < target_count and kp_fallback:
            kp_selected.append(kp_fallback.pop(0))

        selected_variants.extend(kp_selected)

    worksheet_items: list[PrintStudioWorksheetItem] = []
    memo_items: list[PrintStudioMemoItem] = []
    kp_counts: dict[str, int] = {"1": 0, "2": 0, "3": 0, "4": 0}

    for item_idx, (kp_level, used_seed, bundle) in enumerate(selected_variants, start=1):
        kp_counts[str(kp_level)] += 1
        ui_type = str(bundle.ui_input_type or "math_input")
        is_mcq = ui_type == "single_select_mcq"
        printed_mc_options = (
            [opt.model_dump(mode="json") for opt in bundle.mc_options]
            if is_mcq and bundle.mc_options
            else None
        )
        has_printed_mc = bool(printed_mc_options)
        print_safe_prompt = normalise_print_prompt(
            bundle.prompt_sa_latex,
            ui_input_type=ui_type,
            has_printed_mc_options=has_printed_mc,
        )
        has_sketch_solution_visual = bool(
            bundle.sketch_task is not None and bundle.sketch_task.solution_visual_spec
        )
        safe_sr_spec = _client_safe_statement_reason_spec(bundle.statement_reason_spec)
        worksheet_items.append(
            PrintStudioWorksheetItem(
                item_number=item_idx,
                kp=kp_level,
                seed=used_seed,
                prompt_sa_latex=print_safe_prompt,
                ui_input_type=ui_type,
                diagram_spec=None if has_sketch_solution_visual else bundle.diagram_spec,
                visual_payload=(
                    bundle.visual_payload.model_dump(mode="json")
                    if bundle.visual_payload is not None
                    else None
                ),
                mc_options=printed_mc_options,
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

        raw_canonical_list = [str(ans) for ans in (bundle.canonical_expr_strings or [])]
        is_num_set_item = is_number_set_classification_item(
            raw_canonical_list,
            grading_mode=bundle.grading_mode,
            node_id=node.id,
        )
        raw_steps = list(bundle.solution_steps_sa_latex or [])
        worked_steps_sa = _format_single_equals_steps(raw_steps) if raw_steps else []
        worked_steps_sa = [
            normalise_print_memo_text(
                step,
                ui_input_type=ui_type,
                has_printed_mc_options=has_printed_mc,
                is_number_set_item=is_num_set_item,
            )
            for step in worked_steps_sa
        ]

        has_json_proof = False
        has_embedded_reason = False
        canonical_sa: list[str] = []
        number_set_std = standardise_number_set_memo_answers(
            raw_canonical_list,
            grading_mode=bundle.grading_mode,
            node_id=node.id,
        )
        if number_set_std is not None:
            canonical_sa, number_set_final_sa = number_set_std
        else:
            number_set_final_sa = None
            for raw_ans in raw_canonical_list:
                if _is_proof_rows_json(raw_ans):
                    has_json_proof = True
                    continue
                formatted_ans, embedded_reason = _split_and_format_pipe_answer(raw_ans, ui_type)
                if embedded_reason:
                    has_embedded_reason = True
                canonical_sa.append(formatted_ans)

        is_json_proof_only = has_json_proof and not canonical_sa

        correct_opt_id = bundle.correct_option_id if is_mcq else None
        correct_opt_label: str | None = None
        if is_mcq and correct_opt_id and bundle.mc_options:
            for opt in bundle.mc_options:
                if opt.option_id.upper() == correct_opt_id.upper():
                    correct_opt_label = opt.label_sa_latex
                    break

        reason_sa = _resolve_reason_sa(bundle.expected_reason_code, bundle.accepted_reasons)

        if number_set_final_sa is not None:
            final_answer_sa = number_set_final_sa
        elif is_json_proof_only:
            final_answer_sa = worked_steps_sa[-1] if worked_steps_sa else "See worked proof above."
            canonical_sa = [final_answer_sa]
        elif is_mcq and (correct_opt_id or correct_opt_label):
            final_answer_sa = _format_mcq_final_answer(correct_opt_id, correct_opt_label)
        elif ui_type == "multi_line_steps" and canonical_sa:
            final_answer_sa = canonical_sa[-1]
        else:
            coord_pair_sa = _format_single_coordinate_pair_answer(
                canonical_sa,
                ui_input_type=ui_type,
                bundle=bundle,
            )
            if coord_pair_sa is not None:
                canonical_sa = [coord_pair_sa]
                final_answer_sa = coord_pair_sa
            else:
                if ui_type == "sketch_with_self_check":
                    canonical_sa = [
                        _normalise_parenthesised_coord_spacing(ans) for ans in canonical_sa
                    ]
                final_answer_sa = "; ".join(canonical_sa)

        if not is_json_proof_only and not has_embedded_reason and final_answer_sa:
            if bundle.expected_reason_code and not _final_answer_has_reason(
                final_answer_sa, reason_sa, bundle.expected_reason_code
            ):
                final_answer_sa = render_single_line_proof_step(
                    final_answer_sa, bundle.expected_reason_code
                )
            elif reason_sa and not _final_answer_has_reason(final_answer_sa, reason_sa, None):
                formatted_reason = _format_sa_reason_part(reason_sa)
                final_answer_sa = f"{final_answer_sa}  ({formatted_reason})"

        if not worked_steps_sa:
            if ui_type == "multi_line_steps" and canonical_sa:
                worked_steps_sa = _format_single_equals_steps(canonical_sa)
            elif final_answer_sa:
                worked_steps_sa = [final_answer_sa]

        socratic_payload = []
        for step in bundle.socratic_steps or []:
            formatted_sub_answers: list[str] = []
            for expr in step.expected_sub_answer_exprs:
                expr_str = str(expr)
                if is_num_set_item:
                    sub_std = standardise_number_set_memo_answers(
                        [expr_str],
                        grading_mode=bundle.grading_mode,
                        node_id=node.id,
                    )
                    if sub_std is not None:
                        formatted_sub_answers.append(sub_std[1])
                        continue
                formatted_sub_answers.append(_format_sa_canonical_answer(expr_str, "math_input"))
            socratic_payload.append(
                {
                    "step_index": step.step_index,
                    "hint_sa_latex": normalise_print_memo_text(
                        step.hint_sa_latex,
                        ui_input_type=ui_type,
                        has_printed_mc_options=has_printed_mc,
                        is_number_set_item=is_num_set_item,
                    ),
                    "expected_sub_answer_exprs": formatted_sub_answers,
                }
            )

        memo_items.append(
            PrintStudioMemoItem(
                item_number=item_idx,
                kp=kp_level,
                seed=used_seed,
                canonical_answers_sa=canonical_sa,
                final_answer_sa=final_answer_sa,
                worked_steps_sa=worked_steps_sa,
                socratic_steps=socratic_payload,
                expected_reason_code=bundle.expected_reason_code,
                expected_reason_sa=reason_sa,
                correct_option_id=correct_opt_id,
                correct_option_label=correct_opt_label,
                solution_visual_spec=(
                    bundle.sketch_task.solution_visual_spec if has_sketch_solution_visual else None
                ),
            )
        )

    first_active_kp = next((lvl for lvl, cnt in generation_plan if cnt > 0), kp)
    atp = get_atp_metadata(node.id)

    return PrintStudioPackResponse(
        node_id=node.id,
        title=bp.title if bp is not None else (node.micro_concept or node.topic),
        topic=node.topic,
        grade=int(node.grade),
        atp_term=atp.atp_term if atp is not None else (bp.term if bp is not None else None),
        atp_unit=atp.atp_unit if atp is not None else node.topic,
        atp_order=atp.atp_order if atp is not None else (bp.display_order if bp is not None else None),
        macro_strand=node.macro_strand,
        strand=get_strand_label(node.macro_strand, grade=int(node.grade)),
        kp=first_active_kp,
        kp_counts=kp_counts,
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


@router.post("/god-mode/master-self", response_model=TeacherGodModeMasterSelfResponse)
async def teacher_god_mode_master_self(
    payload: TeacherGodModeMasterSelfRequest,
    request: Request,
    claims: dict = Depends(require_teacher_role),
    db: AsyncSession = Depends(get_db_session),
) -> TeacherGodModeMasterSelfResponse:
    """Instantly master ``node_id`` strictly in the authenticated educator's own sandbox."""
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

    graph: ImmutableCAPSGraph = request.app.state.caps_graph
    if not graph.has_node(payload.node_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Node '{payload.node_id}' not found in CAPS graph.",
        )

    profile = await db.get(Profile, educator_id)
    if profile is not None and profile.role == "student":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Teacher God Mode master-self cannot operate on a student profile",
        )
    if profile is None:
        if not get_settings().effective_require_auth:
            profile = Profile(
                id=educator_id,
                display_name=str(claims.get("display_name") or "Local Dev Teacher"),
                enrolled_grade=get_settings().default_enrolled_grade,
                total_xp=0,
                role="teacher",
                email=str(claims.get("email") or "local-dev-teacher@harvestschools.org.za"),
                placement_completed=False,
            )
            db.add(profile)
            await db.flush()
        else:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Educator profile {educator_id} not found",
            )

    newly_unlocked = await master_node_for_learner(
        db,
        graph,
        profile,
        payload.node_id,
        synthetic_raw_input="TEACHER_GOD_MODE_MASTER",
    )
    return TeacherGodModeMasterSelfResponse(
        node_id=payload.node_id,
        status=NodeStatusEnum.MASTERED.value,
        unlocked_nodes=newly_unlocked,
    )
