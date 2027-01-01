"""Practice routing (/v1/practice/next), submission grading (/v1/practice/submit), and Learner Dashboard (/v1/practice/dashboard)."""

import logging
import re
import uuid
from collections.abc import Iterable
from dataclasses import asdict
from datetime import UTC, date, datetime, timedelta, timezone
from typing import Any, Literal

import sympy
from fastapi import APIRouter, Depends, HTTPException, Query, Request, status
from pydantic import BaseModel, Field, field_validator
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.adaptive.fsrs_fire import compute_retrievability
from app.adaptive.perseverance_fsm import (
    KP_MASTERY_STREAK,
    KpMasteryState,
    advance_perseverance_fsm,
    compute_kp_mastery_state,
    get_mastery_policy_for_node,
)
from app.adaptive.router import (
    StrandCeilingStatusEnum,
    get_due_review_node_ids,
    get_effective_grade_ceilings,
    select_next_practice_node,
    unlock_eligible_successors,
)
from app.config import get_settings
from app.core.auth import (
    AuthenticatedUser,
    enforce_learner_access,
    get_optional_current_user,
    require_inspector_access,
)
from app.curriculum.atp import get_atp_metadata, get_atp_sort_key, get_strand_label
from app.curriculum.graph import ImmutableCAPSGraph
from app.curriculum.loader import BlueprintNodeRecord
from app.db.models import (
    ActiveProblemSession,
    AssessmentModalityEnum,
    ClassNodeUnlock,
    EvaluationStatusEnum,
    FSMStateEnum,
    FSRSReviewEvent,
    LearnerNodeState,
    LearnerStrandOverride,
    MacroStrandEnum,
    NodeStatusEnum,
    Profile,
    utc_now,
)
from app.db.session import get_db_session
from app.generators.base import (
    EalToken,
    EuclideanProofLinePrompt,
    GeneratedProblemBundle,
    InteractiveWorkedExample,
    MultipleChoiceOption,
    SketchAnchorAnswerInput,
    SketchAnchorResult,
    SketchPromptSpec,
    SketchSelfCheckItem,
    SketchTaskSpec,
    StatementReasonSpec,
    VerifiedEuclideanProofLine,
    VisualPayload,
)
from app.generators.geometry_proofs.templates import (
    DBE_REASONS,
    grade_proof_line,
    render_single_line_proof_step,
)
from app.generators.grading import (
    GradingMode,
    _split_multi_line_steps,
    build_client_safe_retry_working_prompt,
    build_multiline_retry_working_prompt,
    detect_off_grade_caps_probe,
    grade_sketch_anchors,
    grade_submission,
    is_direct_final_answer_opted_out,
    is_geometry_angle_math_task,
    is_transformation_mapping_rule_target,
    normalize_scientific_input,
    validate_raw_symbolic_guards,
)
from app.generators.registry import generate_problem_for_node
from app.generators.socratic_diagnostics import (
    diagnose_socratic_error_diff,
    evaluate_multiline_diagnostics,
    extract_problem_expression_context,
)
from app.generators.spec_engine import evaluate_trap_diagnostics
from app.generators.sympy_pool import verify_symbolic_equivalence
from app.notation.ast_forms import RequiredASTForm
from app.notation.sa_lexer import parse_sa_input

router = APIRouter(prefix="/v1/practice", tags=["practice"])
logger = logging.getLogger(__name__)

INSPECTOR_UUID_PREFIX = "00000000-0000-4000-8000-"
_LEADING_VAR_EQ_RE = re.compile(r"^(?:T_\{?[a-zA-Z0-9]+\}?|Tn|[a-zA-Z])\s*=\s*(.+)$")
_TRAILING_VAR_EQ_RE = re.compile(r"^(.+?)\s*=\s*(?:T_\{?[a-zA-Z0-9]+\}?|Tn|[a-zA-Z])$")
SAST_TZ = timezone(timedelta(hours=2))

# Scientific-notation diagnostics (e.g. "recount how many places the comma moved")
# must only ever fire on these nodes, never on algebraic exponent nodes.
SCI_NOTATION_NODE_IDS: frozenset[str] = frozenset(
    {"gr8_nor_012", "gr9_nor_009", "gr9_nor_010", "gr9_exp_001"}
)
EXPONENTIAL_EQUATION_NODE_IDS: frozenset[str] = frozenset(
    {"gr8_pfa_009", "gr9_exp_004"}
)
# Sent in the existing optional ``reason_code`` field when a hint was revealed
# before a correct answer, so the server can treat the pass as assisted.
HINT_ASSISTED_REASON_CODE = "HINT_ASSISTED"

# Classroom UX Policy 1: Capped 1-Slip Retry Fork (typed/non-MCQ Attempt 1 only)
SLIP_RETRY_BANNER = (
    "Not quite yet. Did you make a quick slip, or would you like to work through it step by step?"
)
MCQ_UI_INPUT_TYPES: frozenset[str] = frozenset(
    {"single_select_mcq", "multi_select_chips"}
)
TYPED_STRUCTURED_UI_INPUT_TYPES: frozenset[str] = frozenset(
    {
        "multi_line_steps",
        "multi_part_inputs",
        "statement_reason_picker",
        "two_box_bounds",
        "sketch_with_self_check",
    }
)
_ATTEMPT1_FRESH_FSM_STATES: frozenset[FSMStateEnum] = frozenset(
    {
        FSMStateEnum.S0_ACTIVE,
        FSMStateEnum.S3_TRANSFER_PROBLEM,
        FSMStateEnum.S4_DOWNGRADE_L1,
    }
)
DEFAULT_COHORT_KEY = "default"
_SIMPLE_EXP_EQ_RE = re.compile(
    r"\$\s*(\d+)\s*\^\s*\{?\s*([a-zA-Z])\s*\}?\s*=\s*(\d+)\s*\$"
)
_SA_DECIMAL_POINT_CHECK_RE = re.compile(r"\d+\.\d+")
_BROKEN_OPERATOR_RE = re.compile(
    r"\^\^|\+\+\s*=|--\s*=|\*\*\s*=|//\s*=|(?<![<>!=])\+\s*=|(?<![<>!=])-\s*=|(?<![<>!=])\*\s*=|(?<![<>!=])/\s*="
)
_EXTREME_EXPONENT_RE = re.compile(r"(?:\^|\*\*)\s*\{?\s*-?\d{3,}\s*\}?")
_LITERAL_DIV_ZERO_RE = re.compile(r"/\s*0(?=$|[^\d,])")
_LATEX_CMD_RE = re.compile(r"\\[A-Za-z]+")
_MALFORMED_KNOWN_GIBBERISH: frozenset[str] = frozenset(
    {
        "idk",
        "dunno",
        "asdf",
        "qwerty",
        "qwert",
        "zxcv",
        "hjkl",
        "blah",
        "nope",
        "nah",
        "lol",
        "lmao",
        "wtf",
        "bruh",
        "meh",
        "help",
        "skip",
        "pass",
        "null",
        "nan",
        "test",
        "hello",
        "hi",
        "bye",
        "abcd",
        "abcde",
        "xyzzy",
        "foo",
        "bar",
        "spam",
        "gibberish",
    }
)
_SET_CHIP_VALID_TOKENS: frozenset[str] = frozenset(
    {
        "n",
        "n0",
        "n_0",
        "z",
        "q",
        "q'",
        "q’",
        "r",
        "non-real",
        "nonreal",
        "undefined",
        "natural",
        "whole",
        "integer",
        "integers",
        "rational",
        "irrational",
        "real",
    }
)
_ALLOWED_MATH_WORDS: frozenset[str] = frozenset(
    {
        "or",
        "and",
        "not",
        "yes",
        "no",
        "true",
        "false",
        "sqrt",
        "cbrt",
        "pi",
        "cm",
        "mm",
        "km",
        "ml",
        "rand",
        "rands",
        "usd",
        "eur",
        "gbp",
        "min",
        "mins",
        "minutes",
        "hr",
        "hrs",
        "hour",
        "hours",
        "sec",
        "secs",
        "day",
        "days",
        "yr",
        "yrs",
        "year",
        "years",
        "litre",
        "litres",
        "kpa",
        "undefined",
        "nonreal",
        "real",
        "rational",
        "irrational",
        "integer",
        "integers",
        "natural",
        "whole",
        "parallel",
        "perpendicular",
        "neither",
        "linear",
        "nonlinear",
        "quadratic",
        "geometric",
        "arithmetic",
        "constant",
        "difference",
        "ratio",
        "direct",
        "indirect",
        "inverse",
        "proportion",
        "increasing",
        "decreasing",
        "horizontal",
        "vertical",
        "origin",
        "quadrant",
        "acute",
        "obtuse",
        "right",
        "reflex",
        "isosceles",
        "equilateral",
        "scalene",
        "congruent",
        "similar",
        "parallelogram",
        "rhombus",
        "kite",
        "trapezium",
        "rectangle",
        "square",
        "positive",
        "negative",
        "zero",
        "lhs",
        "rhs",
        "tn",
    }
)
_TRIG_OFF_GRADE_WORDS: frozenset[str] = frozenset(
    {"sin", "cos", "tan", "csc", "sec", "cot"}
)
_PROGRESSIVE_SOCRATIC_FALLBACKS: dict[str, tuple[str, str]] = {
    "set_classification": (
        "Simplify the value first, find the smallest number set it fits, then include every larger set up to $\\mathbb{R}$.",
        "Check whether the simplified value is a counting number, integer, fraction, non-terminating surd, Non-Real, or Undefined.",
    ),
    "integer_bounds": (
        "List the perfect squares close to the number inside the root, then take the square root of each bound.",
        "Check that your lower and upper answers are consecutive whole numbers whose squares enclose the value inside the root.",
    ),
    "multi_line_steps": (
        "Write your first mathematical step clearly on line 1, check every sign carefully, and simplify one step per line.",
        "Check each line from top to bottom and verify that every inverse operation was applied to both sides.",
    ),
    "statement_reason_picker": (
        "Write the geometric equation linking the given angles or sides first, then pair it with its matching CAPS reason.",
        "Check which geometric property applies to the labelled diagram, then match that exact property to a CAPS reason.",
    ),
    "single_select_mcq": (
        "Work out the first step on paper, eliminate any option that breaks the rule, and check the remaining choices.",
        "Test each remaining option carefully against the rule in the question before selecting your final choice.",
    ),
    "default": (
        "Break the calculation into one small step at a time, check each sign carefully, and verify your working.",
        "Re-read the values given in the question and check each arithmetic operation one step at a time.",
    ),
}


def _has_unbalanced_brackets(text: str) -> bool:
    """Return True if parentheses or square brackets are unbalanced."""
    stack: list[str] = []
    pairs = {")": "(", "]": "["}
    for ch in text:
        if ch in "([":
            stack.append(ch)
        elif ch in ")]":
            if not stack or stack[-1] != pairs[ch]:
                return True
            stack.pop()
    return bool(stack)


def _format_nudge_for_ui_type(ui_input_type: str, *, blank: bool = False) -> str:
    """Return a brief (<25 words), calm, zero-spoiler input-format nudge in SA/British English."""
    if ui_input_type == "multi_select_chips":
        if blank:
            return "Please select one or more number-set options before submitting."
        return "Please select from the listed number-set options rather than typing unrelated text."
    if ui_input_type == "single_select_mcq":
        return "Please choose one of the listed options (A, B, C, or D) before submitting."
    if ui_input_type == "two_box_bounds":
        return "Please enter two whole numbers separated by a semicolon, for example 3; 4."
    if ui_input_type == "statement_reason_picker":
        return "Please enter a valid mathematical statement and choose a CAPS reason before submitting."
    if blank:
        return "Please enter a mathematical answer before submitting."
    return "Please enter a valid mathematical expression using numbers and maths symbols."


def _detect_malformed_input(
    *,
    raw_input: str,
    ui_input_type: str,
    grading_mode: str,
    canonical_strs: list[str],
    mc_options: list[dict[str, Any]] | None,
    is_sketch_session: bool = False,
    anchor_answers: list[SketchAnchorAnswerInput] | None = None,
    node_grade: int = 9,
    node_id: str | None = None,
) -> str | None:
    """Return a calm (<25 words) format nudge for blank/malformed gibberish, or None for earnest attempts."""
    stripped = (raw_input or "").strip()
    if stripped == "SKIPPED_DIAGNOSTIC":
        return None
    if detect_off_grade_caps_probe(stripped) is not None:
        return None

    if is_sketch_session and anchor_answers:
        has_any_anchor_val = any(
            (a.x or "").strip() or (a.y or "").strip() for a in anchor_answers
        )
        if not has_any_anchor_val:
            return "Please enter coordinates for the required points before submitting."
        return None

    if not stripped:
        return _format_nudge_for_ui_type(ui_input_type, blank=True)

    # Preserve SA decimal-comma FORMAT_INTERCEPT wording when a decimal point is used.
    if _SA_DECIMAL_POINT_CHECK_RE.search(stripped):
        return None

    # Pure punctuation / symbols with no alphanumeric content (e.g. "???", "!!!", "---").
    if not re.search(r"[A-Za-z0-9]", stripped):
        return _format_nudge_for_ui_type(ui_input_type, blank=False)

    is_json_like = stripped.startswith("{") or stripped.startswith("[")
    if (
        (ui_input_type != "statement_reason_picker" or not is_json_like)
        and not (ui_input_type == "multi_line_steps" and "\n" in stripped)
    ):
        if _has_unbalanced_brackets(stripped):
            return _format_nudge_for_ui_type(ui_input_type, blank=False)

    if ui_input_type != "statement_reason_picker" and _BROKEN_OPERATOR_RE.search(stripped):
        return _format_nudge_for_ui_type(ui_input_type, blank=False)

    if _EXTREME_EXPONENT_RE.search(stripped):
        return "That exponent is too large. Please check your mathematical expression and try again."

    option_ids = {
        str(opt.get("option_id", "")).strip().upper()
        for opt in (mc_options or [])
        if str(opt.get("option_id", "")).strip()
    }
    option_labels_low = {
        re.sub(r"\s+", " ", str(opt.get("label_sa_latex", "")).strip()).lower()
        for opt in (mc_options or [])
        if str(opt.get("label_sa_latex", "")).strip()
    }

    if ui_input_type == "multi_select_chips" or grading_mode == GradingMode.SET_CLASSIFICATION.value:
        norm_stripped = re.sub(r"\s+", " ", stripped).lower()
        if stripped.upper() in option_ids or norm_stripped in option_labels_low:
            return None
        if _LITERAL_DIV_ZERO_RE.search(stripped):
            return _format_nudge_for_ui_type(ui_input_type, blank=False)
        cleaned_chips = stripped.replace("\\mathbb{", "").replace("}", "")
        tokens = [tok.strip().lower() for tok in re.split(r"[;,\s]+", cleaned_chips) if tok.strip()]
        has_valid_chip_or_num = any(
            tok in _SET_CHIP_VALID_TOKENS
            or re.fullmatch(r"-?\d+", tok) is not None
            for tok in tokens
        )
        if not has_valid_chip_or_num:
            return _format_nudge_for_ui_type(ui_input_type, blank=False)
        return None

    if _LITERAL_DIV_ZERO_RE.search(stripped):
        return "Division by zero is undefined. Please check your mathematical expression and try again."

    if ui_input_type == "single_select_mcq":
        norm_stripped = re.sub(r"\s+", " ", stripped).lower()
        if stripped.upper() in option_ids or norm_stripped in option_labels_low:
            return None
        if stripped.lower() in _MALFORMED_KNOWN_GIBBERISH:
            return _format_nudge_for_ui_type(ui_input_type, blank=False)
        stripped_no_latex = _LATEX_CMD_RE.sub(" ", stripped)
        mcq_words = [w.lower() for w in re.findall(r"[A-Za-z]+", stripped_no_latex)]
        allowed_mcq_words = set(_ALLOWED_MATH_WORDS)
        for src in [*canonical_strs, *option_labels_low]:
            for w in re.findall(r"[A-Za-z]+", _LATEX_CMD_RE.sub(" ", str(src))):
                allowed_mcq_words.add(w.lower())
        if mcq_words and any(
            w in _MALFORMED_KNOWN_GIBBERISH
            or (w in _TRIG_OFF_GRADE_WORDS and node_grade <= 9)
            or (len(w) >= 3 and w not in allowed_mcq_words)
            for w in mcq_words
        ):
            return _format_nudge_for_ui_type(ui_input_type, blank=False)
        return None

    # Statement-reason picker carries valid CAPS geometry abbreviations (e.g. "alt. ∠s; AB // CD").
    if ui_input_type == "statement_reason_picker":
        if is_json_like or any(sym in stripped for sym in ("|", "//", "∥", "∠", "△", "°", "=")):
            return None
        if stripped.lower() in _MALFORMED_KNOWN_GIBBERISH:
            return _format_nudge_for_ui_type(ui_input_type, blank=False)
        return None

    stripped_no_latex = _LATEX_CMD_RE.sub(" ", stripped)
    words = [w.lower() for w in re.findall(r"[A-Za-z]+", stripped_no_latex)]
    if not words:
        return None

    allowed_words = set(_ALLOWED_MATH_WORDS)
    allowed_var_letters: set[str] = set()
    for src in [*canonical_strs, *option_labels_low]:
        no_cmd = _LATEX_CMD_RE.sub(" ", str(src))
        for w in re.findall(r"[A-Za-z]+", no_cmd):
            w_l = w.lower()
            allowed_words.add(w_l)
            if len(w_l) <= 3:
                allowed_var_letters.update(w_l)

    has_digit_or_op = bool(re.search(r"[\d=+\-*/^<>]", stripped))
    is_trig_node = bool(node_id and "_trg_" in node_id)

    for w in words:
        if w in _MALFORMED_KNOWN_GIBBERISH:
            return _format_nudge_for_ui_type(ui_input_type, blank=False)
        if w in _TRIG_OFF_GRADE_WORDS and node_grade <= 9 and not is_trig_node:
            return _format_nudge_for_ui_type(ui_input_type, blank=False)
        if (
            len(w) >= 3
            and w not in allowed_words
            and not (allowed_var_letters and set(w).issubset(allowed_var_letters))
            and (not has_digit_or_op or ui_input_type == "two_box_bounds")
        ):
            return _format_nudge_for_ui_type(ui_input_type, blank=False)

    return None


def _is_spoiler_free_socratic_hint(
    hint: str,
    canonical_strs: list[str],
) -> bool:
    """Return True iff ``hint`` does not directly reveal the final canonical answer."""
    text = (hint or "").strip()
    if not text:
        return False
    if not canonical_strs:
        return True
    final_raw = str(canonical_strs[-1]).strip().strip("$")
    if not final_raw:
        return True
    low = text.lower()
    norm_text = re.sub(r"\s+", "", low)

    # Multi-root quadratic check (e.g. "x = -2 or x = 3"): reject if both roots appear.
    if " or " in final_raw.lower():
        parts = [re.sub(r"\s+", "", p.strip()).lower() for p in re.split(r"\bor\b", final_raw, flags=re.IGNORECASE) if p.strip()]
        if len(parts) >= 2 and all(p in norm_text for p in parts):
            return False
        return True

    clean_final = final_raw.split("=")[-1].strip() if "=" in final_raw else final_raw
    clean_final_low = clean_final.lower()
    if len(clean_final_low) >= 2:
        if f"answer is {clean_final_low}" in low or f"has: {clean_final_low}" in low:
            return False
        if re.search(
            rf"=\s*{re.escape(clean_final)}(?:\$|\b|\s*[.,;!?)])",
            text,
        ):
            return False
    return True


def _select_progressive_socratic_prompt(
    *,
    socratic_steps: list[dict[str, Any]],
    emitted_prompts: list[str],
    canonical_strs: list[str],
    ui_input_type: str,
    grading_mode: str,
    preferred_index: int = 0,
    lock_step_zero_anti_spoiler: bool = False,
) -> str | None:
    """Select a progressive, spoiler-free Socratic prompt that never repeats verbatim back-to-back."""
    if not socratic_steps and not emitted_prompts:
        return None

    if lock_step_zero_anti_spoiler and socratic_steps:
        step0 = str(socratic_steps[0].get("hint_sa_latex", "")).strip()
        return step0 or None

    prior_set = {p.strip() for p in emitted_prompts if p and p.strip()}
    last_emitted = emitted_prompts[-1].strip() if emitted_prompts else None

    # Turn 1: emit concise conceptual nudge (socratic_steps[0] or preferred_index) with zero spoiler.
    if not prior_set and socratic_steps:
        idx = max(0, min(int(preferred_index), len(socratic_steps) - 1))
        first_hint = str(socratic_steps[idx].get("hint_sa_latex", "")).strip()
        if first_hint:
            return first_hint

    # Turn 2+: advance to a distinct, spoiler-free concrete next-step scaffold from socratic_steps.
    start_idx = min(len(prior_set), max(0, len(socratic_steps) - 1)) if socratic_steps else 0
    candidate_indices = list(range(start_idx, len(socratic_steps))) + list(range(0, start_idx))
    for idx in candidate_indices:
        cand = str(socratic_steps[idx].get("hint_sa_latex", "")).strip()
        if not cand or cand in prior_set or cand == last_emitted:
            continue
        if _is_spoiler_free_socratic_hint(cand, canonical_strs):
            return cand

    # Fallback: concise, concrete, neutral SA/British English method scaffold distinct from prior turns.
    if ui_input_type == "multi_select_chips" or grading_mode == GradingMode.SET_CLASSIFICATION.value:
        pool = _PROGRESSIVE_SOCRATIC_FALLBACKS["set_classification"]
    elif ui_input_type == "two_box_bounds" or grading_mode == GradingMode.INTEGER_BOUNDS.value:
        pool = _PROGRESSIVE_SOCRATIC_FALLBACKS["integer_bounds"]
    elif ui_input_type in _PROGRESSIVE_SOCRATIC_FALLBACKS:
        pool = _PROGRESSIVE_SOCRATIC_FALLBACKS[ui_input_type]
    else:
        pool = _PROGRESSIVE_SOCRATIC_FALLBACKS["default"]

    for cand in pool:
        if cand not in prior_set and cand != last_emitted:
            return cand
    for cand in pool:
        if cand != last_emitted:
            return cand
    return pool[0]

NODE_DISPLAY_TITLES: dict[str, str] = {
    "gr7_nor_012": "Grade 7 Exponential Notation & Powers",
    "gr8_pfa_008": "Linear Equations Using Additive & Multiplicative Inverses",
    "gr8_nor_008": "Product Rule of Exponents",
    "gr8_nor_009": "Quotient Rule of Exponents",
    "gr8_nor_010": "Power of a Power & Power of a Product",
    "gr8_nor_011": "Zero-Exponent Rule",
    "gr8_nor_012": "Scientific Notation — Large Numbers",
    "gr8_pfa_009": "Grade 8 Exponential Equations",
    "gr9_nor_007": "Negative Exponent Law",
    "gr9_nor_008": "Combined Operations with Exponent Laws",
    "gr9_nor_009": "Scientific Notation — Small Decimals",
    "gr9_nor_010": "Calculations in Scientific Notation",
}


def _get_node_display_title(node: object) -> str:
    node_id = getattr(node, "id", "")
    if node_id in NODE_DISPLAY_TITLES:
        return NODE_DISPLAY_TITLES[node_id]
    micro = getattr(node, "micro_concept", None)
    if micro and str(micro).strip():
        return str(micro).strip()
    topic = getattr(node, "topic", None)
    if topic and str(topic).strip():
        return str(topic).strip()
    return str(node_id)


def _simplify_efal_feedback(msg: str) -> str:
    """Replace formal vocabulary in diagnostic feedback with clear Grade 8-9 EFAL phrasing."""
    if not msg:
        return msg
    out = msg.replace(
        "You omitted the unwritten exponent on",
        "You left out the hidden exponent $1$ on",
    )
    out = out.replace(
        "a base with no written exponent has an exponent of",
        "a number or letter with no written exponent has an exponent of",
    )
    out = out.replace(
        "the coefficient 'a' must satisfy 1 <= |a| < 10",
        "there must be 1 digit before the comma (1 to 9)",
    )
    out = out.replace(
        "1 <= |a| < 10",
        "there is 1 digit before the comma (1 to 9)",
    )
    return out


def _friendly_parse_error(
    raw_input: str, exc: Exception, node_id: str | None = None
) -> str:
    """Return plain Grade 8 feedback instead of leaking raw SymPy/AST exceptions."""
    scope_msg = detect_off_grade_caps_probe(raw_input)
    if scope_msg is not None:
        return scope_msg
    if "Exponent magnitude" in str(exc):
        if node_id in SCI_NOTATION_NODE_IDS:
            return "That exponent is too large — recount how many places the comma moved."
        return "That exponent is too large — check the exponent you typed."
    if "^" in raw_input or "**" in raw_input:
        return "Check your symbols — did you finish typing the exponent?"
    return "Check your symbols — did you finish typing your answer? Use * for multiply and ^ for powers."


def _flatten_mul_factors_local(expr: sympy.Expr) -> list[sympy.Expr]:
    if isinstance(expr, sympy.Mul):
        out: list[sympy.Expr] = []
        for arg in expr.args:
            out.extend(_flatten_mul_factors_local(arg))
        return out
    return [expr]


def _extract_sci_parts(expr: sympy.Expr) -> tuple[float, int] | None:
    """Extract (coeff_float, int_exp) from an unevaluated scientific-notation expression a * 10^n."""
    if not isinstance(expr, sympy.Mul):
        return None
    factors = _flatten_mul_factors_local(expr)
    pow10 = [
        f
        for f in factors
        if isinstance(f, sympy.Pow)
        and f.args[0] == 10
        and isinstance(f.args[1], sympy.Integer)
    ]
    if len(pow10) != 1:
        return None
    coeff_factors = [f for f in factors if f is not pow10[0]]
    if not coeff_factors:
        return None
    try:
        coeff_val = float(sympy.N(sympy.Mul(*coeff_factors)))
    except Exception:
        return None
    return coeff_val, int(pow10[0].args[1])


def _off_by_one_exponent_feedback(
    prompt_latex: str | None, user_item: sympy.Expr
) -> str | None:
    """Diagnose an answer one away from the exponent in ``b^x = N`` (e.g. 3^x = 243, input 6)."""
    if not prompt_latex or not isinstance(user_item, sympy.Integer):
        return None
    m = _SIMPLE_EXP_EQ_RE.search(prompt_latex)
    if m is None:
        return None
    base, target = int(m.group(1)), int(m.group(3))
    n = int(user_item)
    if base < 2 or not 0 < n <= 40:
        return None
    exact = next((k for k in range(0, 41) if base**k == target), None)
    if exact is None or abs(n - exact) != 1:
        return None
    value = f"{base**n:,}".replace(",", r"\,")
    target_txt = f"{target:,}".replace(",", r"\,")
    direction = "lower" if n > exact else "higher"
    return (
        f"Close — ${base}^{{{n}}}$ is ${value}$, not ${target_txt}$. "
        f"Try one exponent {direction}."
    )


def _normalise_latex_key(text: str | None) -> str:
    return re.sub(r"\s+", "", text or "")


def _extract_normalised_mc_option_labels(mc_options: Any) -> list[str]:
    """Return sorted normalised option label strings from MultipleChoiceOption or dict items."""
    if not mc_options:
        return []
    labels: list[str] = []
    for opt in mc_options:
        if isinstance(opt, dict):
            raw = opt.get("label_sa_latex")
        else:
            raw = getattr(opt, "label_sa_latex", None)
        if raw is not None:
            norm = _normalise_latex_key(str(raw))
            if norm:
                labels.append(norm)
    return sorted(labels)


def _problem_dedup_key(
    prompt_sa_latex: str | None,
    *,
    ui_input_type: str | None = None,
    mc_options: Any = None,
) -> str:
    """Build a canonical deduplication fingerprint for a problem or active session.

    For MCQ items (``single_select_mcq`` / ``multi_select_chips``) with ``mc_options``,
    incorporates sorted normalised option labels alongside the normalised prompt stem so
    fixed-stem MCQs (e.g. ``fails_origin_mcq``) distinguish distinct option/equation sets
    while still rejecting order-only shuffles of the same options. For non-MCQ items,
    returns ``_normalise_latex_key(prompt_sa_latex)`` unchanged so hidden placement
    ``mc_options`` never mask identical typed or sketching prompts.
    """
    prompt_key = _normalise_latex_key(prompt_sa_latex)
    if ui_input_type in MCQ_UI_INPUT_TYPES:
        option_labels = _extract_normalised_mc_option_labels(mc_options)
        if option_labels:
            return f"{prompt_key}||{'|'.join(option_labels)}"
    return prompt_key


def _bundle_dedup_key(bundle: GeneratedProblemBundle) -> str:
    """Canonical deduplication fingerprint for a generated problem bundle."""
    return _problem_dedup_key(
        bundle.prompt_sa_latex,
        ui_input_type=bundle.ui_input_type,
        mc_options=bundle.mc_options,
    )


def _session_dedup_key(sol_data: dict[str, Any] | None) -> str:
    """Canonical deduplication fingerprint for an ``ActiveProblemSession`` server blob."""
    blob = sol_data or {}
    return _problem_dedup_key(
        blob.get("prompt_sa_latex"),
        ui_input_type=blob.get("ui_input_type"),
        mc_options=blob.get("mc_options"),
    )


async def _load_seen_problem_latex(
    db: AsyncSession, learner_id: uuid.UUID, node_id: str, cognitive_level: int
) -> set[str]:
    """Fingerprints of problems already answered by this learner at this node/KP."""
    ev = await db.execute(
        select(FSRSReviewEvent.problem_instance_id).where(
            FSRSReviewEvent.learner_id == learner_id,
            FSRSReviewEvent.node_id == node_id,
            FSRSReviewEvent.cognitive_level == cognitive_level,
        )
    )
    ids = {row for row in ev.scalars().all() if row is not None}
    if not ids:
        return set()
    rows = await db.execute(
        select(ActiveProblemSession.canonical_solution_server_only).where(
            ActiveProblemSession.problem_instance_id.in_(ids)
        )
    )
    return {
        key
        for blob in rows.scalars().all()
        if (key := _session_dedup_key(blob))
    }


def _template_key_parts(
    task_id: str | None,
    sub_variant: str | None,
) -> tuple[str | None, str | None]:
    """Return canonical ``(task_id, template_key)`` identifiers for within-pool cooldown."""
    tid = str(task_id).strip() if task_id is not None and str(task_id).strip() else None
    sv = (
        str(sub_variant).strip()
        if sub_variant is not None and str(sub_variant).strip()
        else None
    )
    if tid is None:
        return None, None
    return tid, (f"{tid}:{sv}" if sv else tid)


def _bundle_template_parts(
    bundle: GeneratedProblemBundle,
) -> tuple[str | None, str | None]:
    return _template_key_parts(bundle.task_id, _extract_sub_variant(bundle))


def _session_template_parts(
    sol_data: dict[str, Any] | None,
) -> tuple[str | None, str | None]:
    blob = sol_data or {}
    return _template_key_parts(blob.get("task_id"), blob.get("sub_variant"))


async def _load_last_served_in_pool(
    db: AsyncSession,
    learner_id: uuid.UUID,
    node_id: str,
    cognitive_level: int,
) -> tuple[str | None, str | None, str | None, tuple[str, ...], int]:
    """Return ``(last_task_id, last_template_key, last_stem_key, last_prompt_nums, next_pool_seq)`` for a learner's (node, KP) pool."""
    rows = (
        await db.execute(
            select(
                ActiveProblemSession.created_at,
                ActiveProblemSession.fsm_state,
                ActiveProblemSession.error_count_in_state,
                ActiveProblemSession.canonical_solution_server_only,
            )
            .where(
                ActiveProblemSession.learner_id == learner_id,
                ActiveProblemSession.node_id == node_id,
                ActiveProblemSession.cognitive_level == int(cognitive_level),
            )
            .order_by(ActiveProblemSession.created_at.desc())
            .limit(25)
        )
    ).all()
    if not rows:
        return None, None, None, (), 1

    best_key: tuple[datetime, int] | None = None
    best_blob: dict[str, Any] | None = None
    max_seq = 0
    for created_at, fsm_state_val, err_cnt, raw_blob in rows:
        blob = raw_blob or {}
        seq_val = int(blob.get("pool_seq") or 0)
        if seq_val > max_seq:
            max_seq = seq_val
        # Only apply cooldown from completed sessions or untouched fresh sessions in this KP pool
        # (never let an abandoned mid-retry session hijack an explicit seeded test probe).
        is_eligible_prev = (
            fsm_state_val == FSMStateEnum.COMPLETED.value
            or (fsm_state_val == FSMStateEnum.S0_ACTIVE.value and int(err_cnt or 0) == 0)
        )
        if not is_eligible_prev:
            continue
        ts = created_at
        if ts.tzinfo is None:
            ts = ts.replace(tzinfo=UTC)
        rank = (ts, seq_val)
        if best_key is None or rank > best_key:
            best_key = rank
            best_blob = blob

    if best_blob is None:
        return None, None, None, (), max_seq + 1

    last_tid, last_tpl = _session_template_parts(best_blob)
    last_stem = _session_dedup_key(best_blob) or None
    last_nums = _prompt_number_signature(
        str(best_blob.get("prompt_sa_latex") or "")
    )
    return last_tid, last_tpl, last_stem, last_nums, max_seq + 1


def _generate_deduped_bundle(
    node,
    cognitive_level: int,
    seed: int,
    seen_problem_latex: set[str],
    extra_avoid: str | None = None,
    required_sub_variant: str | None = None,
    required_task_id: str | None = None,
    avoid_task_id: str | None = None,
    avoid_template_key: str | None = None,
    avoid_prompt_numbers: tuple[str, ...] | None = None,
) -> GeneratedProblemBundle:
    """Generate a bundle with within-pool template cooldown and identical-stem protection.

    - When ``required_sub_variant`` / ``required_task_id`` is set (e.g. twin-locked
      remediation or explicit sub-variant practice), preserves the required template
      while avoiding identical rendered stems.
    - Otherwise, when ``avoid_task_id`` / ``avoid_template_key`` is provided and at least
      two distinct templates exist in the current KP pool, excludes the immediately
      preceding template identifier without ever skipping Direct Instruction KP order.
    - When a KP genuinely has only one template, stays on that KP and re-rolls within a
      bounded retry window so identical rendered stems/numbers are never served back-to-back.
    """
    avoid = set(seen_problem_latex)
    if extra_avoid:
        avoid.add(_normalise_latex_key(extra_avoid))
    req_sv = required_sub_variant.strip() if required_sub_variant else None
    req_tid = required_task_id.strip() if required_task_id else None
    avoid_tid = (
        avoid_task_id.strip()
        if (avoid_task_id and not req_sv and not req_tid)
        else None
    )
    avoid_tpl = (
        avoid_template_key.strip()
        if (avoid_template_key and not req_sv and not req_tid)
        else None
    )
    avoid_nums = tuple(avoid_prompt_numbers) if avoid_prompt_numbers else ()

    first: GeneratedProblemBundle | None = None
    first_unseen_any: GeneratedProblemBundle | None = None
    first_unseen_diff_nums: GeneratedProblemBundle | None = None
    first_diff_tpl_unseen: GeneratedProblemBundle | None = None
    first_diff_task_unseen: GeneratedProblemBundle | None = None
    first_matching_sv: GeneratedProblemBundle | None = None
    first_matching_task: GeneratedProblemBundle | None = None

    has_cooldown = bool(avoid_tid or avoid_tpl)
    cooldown_probe_limit = 8
    max_attempts = 80 if (req_sv or req_tid) else 40
    for attempt in range(max_attempts):
        # Step sequentially (+attempt) when twin-locking or searching adjacent slots for
        # template cooldown so deterministic modulo slots `(seed - 1) % len(slots)` are
        # explored immediately; fall back to prime stride for wider unseen-pool probing.
        if req_sv or req_tid or (has_cooldown and attempt < 16):
            cand_seed = seed + attempt
        else:
            cand_seed = seed + attempt * 7919
        bundle = generate_problem_for_node(
            node,
            cognitive_level=cognitive_level,
            seed=cand_seed,
            is_placement_mc=False,
        )
        if first is None:
            first = bundle
        bundle_key = _bundle_dedup_key(bundle)
        we_key = (
            _problem_dedup_key(
                bundle.worked_example.example_prompt_sa_latex,
                ui_input_type=bundle.ui_input_type,
                mc_options=bundle.worked_example.faded_step_options,
            )
            if bundle.worked_example is not None
            else ""
        )
        is_distinct = bundle_key not in avoid and bundle_key != we_key
        cand_nums = _prompt_number_signature(bundle.prompt_sa_latex or "")
        has_diff_nums = not avoid_nums or not cand_nums or cand_nums != avoid_nums
        if is_distinct:
            if first_unseen_any is None:
                first_unseen_any = bundle
            if has_diff_nums and first_unseen_diff_nums is None:
                first_unseen_diff_nums = bundle

        if req_sv is not None:
            cand_sv = _extract_sub_variant(bundle)
            if cand_sv == req_sv:
                if first_matching_sv is None:
                    first_matching_sv = bundle
                if is_distinct:
                    return bundle
            continue

        if req_tid is not None:
            if bundle.task_id == req_tid:
                if first_matching_task is None:
                    first_matching_task = bundle
                if is_distinct:
                    return bundle
            continue

        if has_cooldown:
            cand_tid, cand_tpl = _bundle_template_parts(bundle)
            diff_task = avoid_tid is None or (cand_tid is not None and cand_tid != avoid_tid)
            diff_tpl = avoid_tpl is None or (cand_tpl is not None and cand_tpl != avoid_tpl)
            if is_distinct:
                if diff_task and diff_tpl:
                    if has_diff_nums:
                        return bundle
                    if first_diff_task_unseen is None:
                        first_diff_task_unseen = bundle
                elif diff_tpl and first_diff_tpl_unseen is None:
                    first_diff_tpl_unseen = bundle
            # Bounded probe: if this KP genuinely has only one template (e.g. gr9_num_002
            # KP1/KP2), stop searching for a second template once we have a distinct stem.
            if attempt + 1 >= cooldown_probe_limit and (
                first_diff_task_unseen is not None
                or first_diff_tpl_unseen is not None
                or first_unseen_diff_nums is not None
                or (attempt + 1 >= 5 and first_unseen_any is not None and not avoid_nums)
            ):
                break
            continue

        if is_distinct:
            if has_diff_nums or attempt >= 5:
                return bundle

    result = (
        first_matching_sv
        or first_matching_task
        or first_diff_task_unseen
        or first_diff_tpl_unseen
        or first_unseen_diff_nums
        or first_unseen_any
        or first
    )
    assert result is not None
    return result


async def _load_kp_mastery(
    db: AsyncSession,
    learner_id: uuid.UUID,
    node_ids: Iterable[str] | None = None,
) -> dict[str, dict[int, KpMasteryState]]:
    """Fold each node/KP review history into a strict consecutive-unassisted streak."""
    stmt = select(
        FSRSReviewEvent.node_id,
        FSRSReviewEvent.cognitive_level,
        FSRSReviewEvent.evaluation_status,
        FSRSReviewEvent.fsm_state,
        FSRSReviewEvent.problem_instance_id,
        FSRSReviewEvent.hint_assisted,
    ).where(FSRSReviewEvent.learner_id == learner_id)
    if node_ids is not None:
        stmt = stmt.where(FSRSReviewEvent.node_id.in_(list(node_ids)))
    stmt = stmt.order_by(FSRSReviewEvent.server_received_at, FSRSReviewEvent.event_id)
    rows = (await db.execute(stmt)).all()
    grouped: dict[tuple[str, int], list[tuple[str, str, uuid.UUID | None]]] = {}
    for nid, lvl, status_val, fsm_val, prob_id, is_hint in rows:
        effective_fsm = (
            FSMStateEnum.S3_TRANSFER_PROBLEM.value
            if is_hint
            and status_val == EvaluationStatusEnum.CORRECT.value
            and fsm_val == FSMStateEnum.COMPLETED.value
            else fsm_val
        )
        grouped.setdefault((nid, int(lvl)), []).append(
            (status_val, effective_fsm, prob_id)
        )
    out: dict[str, dict[int, KpMasteryState]] = {}
    for (nid, lvl), evs in grouped.items():
        policy = get_mastery_policy_for_node(nid)
        out.setdefault(nid, {})[lvl] = compute_kp_mastery_state(evs, mastery_policy=policy)
    return out


def _first_unmastered_kp(kp_states: dict[int, KpMasteryState] | None) -> int:
    for kp in (1, 2, 3, 4):
        st = (kp_states or {}).get(kp)
        if st is None or not st.mastered:
            return kp
    return 4


def _is_inspector_learner(learner_id: uuid.UUID) -> bool:
    if not get_settings().effective_enable_inspector_endpoints:
        return False
    return str(learner_id).startswith(INSPECTOR_UUID_PREFIX)


def _required_streak_for_node(node_id: str) -> int:
    """Resolve locked mastery streak target (5 for single_answer/guided_steps, 3 for multi_part_scenario/legacy)."""
    policy = get_mastery_policy_for_node(node_id)
    return policy.streak_required if policy is not None else KP_MASTERY_STREAK


def _is_mcq_question(
    ui_input_type: str,
    assessment_modality: str | None = None,
) -> bool:
    """Return True for multiple-choice / chip-selection tasks where 1-slip retry is disabled."""
    if ui_input_type in MCQ_UI_INPUT_TYPES:
        return True
    if ui_input_type in TYPED_STRUCTURED_UI_INPUT_TYPES:
        return False
    return assessment_modality == AssessmentModalityEnum.CONCEPTUAL_MC.value


async def _load_teacher_unlocked_node_ids(
    db: AsyncSession,
    enrolled_grade: int,
    cohort_key: str | None = None,
) -> set[str]:
    """Return active class-level teacher-unlocked node IDs for a learner's grade and cohort."""
    cohort_keys = {DEFAULT_COHORT_KEY}
    if cohort_key and cohort_key.strip():
        cohort_keys.add(cohort_key.strip())
    res = await db.execute(
        select(ClassNodeUnlock.node_id).where(
            ClassNodeUnlock.enrolled_grade == int(enrolled_grade),
            ClassNodeUnlock.cohort_key.in_(sorted(cohort_keys)),
            ClassNodeUnlock.is_unlocked.is_(True),
        )
    )
    return {str(nid) for nid in res.scalars().all()}


def _get_incomplete_prerequisite_ids(
    graph: ImmutableCAPSGraph,
    node_id: str,
    states: dict[str, LearnerNodeState],
    *,
    compiled_only: bool = False,
) -> list[str]:
    """Return prerequisite node IDs for ``node_id`` that are not yet MASTERED."""
    if graph.has_blueprint_node(node_id):
        bp = graph.get_blueprint_node(node_id)
        if compiled_only:
            compiled_ids = {b.node.id for b in graph.compiled_blueprint_nodes}
            prereq_ids = [p for p in bp.prerequisite_ids if p in compiled_ids]
        else:
            prereq_ids = list(bp.prerequisite_ids)
    elif graph.has_node(node_id):
        prereq_ids = list(graph.get_prerequisites(node_id))
    else:
        return []

    return [
        pid
        for pid in prereq_ids
        if states.get(pid) is None
        or states[pid].status != NodeStatusEnum.MASTERED.value
    ]


def _enforce_node_access_guard(
    *,
    learner_id: uuid.UUID,
    node,
    states: dict[str, LearnerNodeState],
    ceilings: dict[MacroStrandEnum, int],
    macro_strand_override: MacroStrandEnum | None = None,
    current_user: AuthenticatedUser | None = None,
    teacher_unlocked_node_ids: set[str] | None = None,
) -> None:
    """Reject access to LOCKED nodes or nodes exceeding the learner's effective grade ceiling."""
    if _is_inspector_learner(learner_id):
        return
    if current_user is not None and current_user.role in {"teacher", "admin"}:
        return
    node_state = states.get(node.id)
    effective_strand = (
        macro_strand_override if macro_strand_override is not None else node.macro_strand
    )
    effective_ceiling = ceilings.get(effective_strand, 12)
    is_teacher_unlocked = bool(
        teacher_unlocked_node_ids and node.id in teacher_unlocked_node_ids
    )
    if is_teacher_unlocked and node.grade <= effective_ceiling:
        return
    if (
        node_state is None
        or node_state.status == NodeStatusEnum.LOCKED.value
        or node.grade > effective_ceiling
    ):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="This topic is currently locked. Complete its prerequisites first.",
        )


def _dashboard_bp_sort_key(bp: BlueprintNodeRecord) -> tuple[int, int, int, str]:
    """Deterministic DBE CAPS ATP ordering across compiled blueprints."""
    return get_atp_sort_key(
        bp.node.id,
        grade=bp.node.grade,
        term=bp.term,
        display_order=bp.display_order,
    )


def _is_mastered_node_due_for_review(
    node_state: LearnerNodeState,
    now_utc: datetime,
) -> bool:
    """Return True iff a MASTERED node is currently due for scheduled FSRS spaced review."""
    if node_state.status != NodeStatusEnum.MASTERED.value:
        return False
    if node_state.next_due_at is not None:
        due_dt = node_state.next_due_at
        if due_dt.tzinfo is None:
            due_dt = due_dt.replace(tzinfo=UTC)
        if due_dt <= now_utc:
            return True
    if node_state.last_reviewed_at is not None and (node_state.fsrs_stability or 0.0) > 0.0:
        last_rev = node_state.last_reviewed_at
        if last_rev.tzinfo is None:
            last_rev = last_rev.replace(tzinfo=UTC)
        elapsed_days = max(0.0, (now_utc - last_rev).total_seconds() / 86400.0)
        retrievability = compute_retrievability(float(node_state.fsrs_stability), elapsed_days)
        if retrievability < get_settings().fsrs_retention_threshold:
            return True
    return False


class PracticeNextResponse(BaseModel):
    problem_instance_id: uuid.UUID | None
    node_id: str | None
    macro_strand: MacroStrandEnum | None
    strand: str | None = None
    atp_term: int | None = None
    atp_unit: str | None = None
    atp_order: int | None = None
    cognitive_level: int
    fsm_state: FSMStateEnum
    prompt_sa_latex: str | None
    required_ast_form: RequiredASTForm | None = None
    expected_arity: int = 1
    visual_payload: VisualPayload | None = None
    diagram_spec: dict[str, Any] | None = None
    statement_reason_spec: StatementReasonSpec | None = None
    proof_line_prompt: EuclideanProofLinePrompt | None = None
    mc_options: list[MultipleChoiceOption] | None = None
    worked_example: InteractiveWorkedExample | None = None
    # Additive, optional notebook extras (never required by older clients).
    twin_example: InteractiveWorkedExample | None = None
    eal_tokens: list[EalToken] | None = None
    lesson_markdown: str | None = None
    # Additive Wave 1+ spec.json metadata (safe defaults for legacy clients/nodes).
    response_type: str | None = None
    ui_input_type: str = "math_input"
    grading_mode: str | None = None
    working_mode: str | None = None
    calculator_policy: str | None = None
    mastery_streak_required: int | None = None
    streak_reset_policy: str | None = None
    task_id: str | None = None
    sub_variant: str | None = None
    part_grading_modes: list[str] | None = None
    variable_ledger: list[str] | None = None
    allow_direct_final_answer: bool = False
    teacher_unlocked: bool = False
    has_incomplete_prerequisites: bool = False
    incomplete_prerequisite_ids: list[str] = Field(default_factory=list)
    # Wave 6 Phase 2A: Option B pen-and-paper sketching (strictly spoiler-free on /next).
    sketch_prompt: SketchPromptSpec | None = None
    solution_visual_spec: dict[str, Any] | None = None
    task_type: str = "LESSON"
    is_spaced_repetition_review: bool = False
    strand_ceiling_status: dict[MacroStrandEnum, StrandCeilingStatusEnum]


TWIN_SEED_OFFSET = 500

EAL_GLOSSARY: dict[str, tuple[str, str | None]] = {
    "scientific notation": (
        "A short way to write very big or small numbers as a × 10ⁿ, with 1 ≤ a < 10.",
        r"$3\,200 = 3{,}2 \times 10^{3}$",
    ),
    "co-interior": (
        "Angles between two parallel lines on the same side of the transversal; they add up to 180°.",
        None,
    ),
    "deduce": ("Work out a new fact from facts you already know.", None),
    "evaluate": ("Find the number value of an expression.", None),
    "simplify": ("Rewrite in a shorter, neater form with the same value.", None),
    "exponent": (
        "The small raised number that says how many times to multiply the base.",
        r"$2^{3} = 2 \times 2 \times 2$",
    ),
    "base": ("The number that is being multiplied by itself.", None),
    "coefficient": ("The number in front of a letter, e.g. 3 in 3x.", None),
    "product": ("The answer when numbers are multiplied.", None),
    "quotient": ("The answer when numbers are divided.", None),
}


def _extract_eal_tokens(prompt: str | None) -> list[EalToken] | None:
    if not prompt:
        return None
    low = prompt.lower()
    found = [
        EalToken(term=term, definition=d, visual_cue_latex=cue)
        for term, (d, cue) in EAL_GLOSSARY.items()
        if term in low
    ]
    return found or None


class PracticeExampleResponse(BaseModel):
    """Read-only Teacher's Notebook example payload for on-demand KP tab fetching."""

    node_id: str
    cognitive_level: int
    topic_title: str
    worked_example: InteractiveWorkedExample | None = None
    twin_example: InteractiveWorkedExample | None = None
    diagram_spec: dict[str, Any] | None = None
    eal_tokens: list[EalToken] | None = None
    lesson_markdown: str | None = None


def _template_signature(bundle: GeneratedProblemBundle) -> tuple:
    """Signature of the active problem's template/sub-variant for matching twin examples."""
    params = bundle.seed_parameters or {}
    sig: list[tuple[str, object]] = []
    for key in ("variant", "shift", "borrow", "plus", "minus", "sign_mode"):
        if key in params:
            sig.append((key, params[key]))
    if "a" in params and "kp" in params:
        a_str = str(params["a"])
        sig.append(("a_dec_places", len(a_str.split(",")[1]) if "," in a_str else 0))
    if "c" in params and "k" in params and "shift" not in params:
        sig.append(("c_digits", len(str(params["c"]))))
    sig.append(("we_steps", len(bundle.worked_example.modelled_steps) if bundle.worked_example else 0))
    return tuple(sig)


def _leading_nonzero_digit(prompt_latex: str) -> str | None:
    """Return the first non-zero digit inside the first $...$ math span of a prompt."""
    m = re.search(r"\$([^$]+)\$", prompt_latex)
    text = m.group(1) if m else prompt_latex
    d = re.search(r"[1-9]", text)
    return d.group(0) if d else None


def _extract_sub_variant(bundle: GeneratedProblemBundle) -> str | None:
    """Return normalized sub_variant / variant key from seed_parameters when present."""
    params = bundle.seed_parameters or {}
    raw = params.get("sub_variant") or params.get("variant")
    if raw is None:
        return None
    text = str(raw).strip()
    return text or None


def _normalize_answer_key(raw: str) -> str:
    """Normalize a canonical answer string for anti-spoiler comparison."""
    return re.sub(r"\s+", "", (raw or "").strip().strip("$")).lower()


def _prompt_number_signature(prompt_latex: str) -> tuple[str, ...]:
    """Return the sequence of numeric literals appearing in a prompt."""
    return tuple(re.findall(r"\d+(?:[.,]\d+)?", prompt_latex or ""))


def _notebook_extras(node, bundle: GeneratedProblemBundle, seed: int) -> dict:
    """Concept-matched, anti-spoiler twin worked example and EAL tokens."""
    twin: InteractiveWorkedExample | None = None
    if bundle.worked_example is not None:
        target_sig = _template_signature(bundle)
        active_sv = _extract_sub_variant(bundle)
        active_prompt = (bundle.prompt_sa_latex or "").strip()
        ido_prompt = bundle.worked_example.example_prompt_sa_latex.strip()
        active_lead = _leading_nonzero_digit(active_prompt)
        active_nums = _prompt_number_signature(active_prompt)
        ido_nums = _prompt_number_signature(ido_prompt)
        ui_type = bundle.ui_input_type or "math_input"
        if ui_type == "multi_line_steps" and bundle.canonical_expr_strings:
            active_canonical_raw = bundle.canonical_expr_strings[-1]
        else:
            active_canonical_raw = "; ".join(bundle.canonical_expr_strings)
        active_canonical = _normalize_answer_key(active_canonical_raw)
        ido_canonical = _normalize_answer_key(
            bundle.worked_example.faded_step_canonical_answer or ""
        )
        is_spec_node = bundle.task_id is not None
        best_rank = 999
        best_twin: InteractiveWorkedExample | None = None
        for offset in range(TWIN_SEED_OFFSET, TWIN_SEED_OFFSET + 80):
            try:
                twin_bundle = generate_problem_for_node(
                    node,
                    cognitive_level=bundle.cognitive_level,
                    seed=seed + offset,
                    is_placement_mc=False,
                )
            except Exception:
                continue
            cand = twin_bundle.worked_example
            if cand is None:
                continue
            cand_prompt = cand.example_prompt_sa_latex.strip()
            diff_prompt = bool(cand_prompt) and cand_prompt != active_prompt
            if not diff_prompt:
                continue
            cand_ans = _normalize_answer_key(cand.faded_step_canonical_answer or "")
            diff_active_ans = (not active_canonical) or (cand_ans != active_canonical)
            diff_ido_ans = (not ido_canonical) or (cand_ans != ido_canonical)
            diff_answer = diff_active_ans and diff_ido_ans
            diff_ido = cand_prompt != ido_prompt
            same_task = is_spec_node and twin_bundle.task_id == bundle.task_id
            cand_sv = _extract_sub_variant(twin_bundle)
            same_sub_variant = active_sv is None or cand_sv == active_sv
            same_variant = _template_signature(twin_bundle) == target_sig
            cand_lead = _leading_nonzero_digit(cand_prompt)
            diff_lead = (
                active_lead is None
                or cand_lead is None
                or cand_lead != active_lead
            )
            cand_nums = _prompt_number_signature(cand_prompt)
            diff_nums = (
                (not active_nums or cand_nums != active_nums)
                and (not ido_nums or cand_nums != ido_nums)
            )
            if is_spec_node:
                # Anti-spoiler: never duplicate the active question's or worked_example's
                # prompt or canonical answer. Prefer a concept-matched same-task (and
                # same-sub_variant when present) example with distinct numbers; fall back
                # to diff_task only if no distinct same-task candidate exists.
                if not diff_ido or not diff_answer:
                    continue
                if same_task and same_sub_variant and diff_nums and diff_lead:
                    best_twin = cand
                    break
                rank = (
                    (0 if same_task else 8)
                    + (0 if same_sub_variant else 4)
                    + (0 if diff_nums else 2)
                    + (0 if diff_lead else 1)
                )
            else:
                if same_variant and diff_ido and diff_lead:
                    best_twin = cand
                    break
                rank = (
                    (0 if diff_lead else 4)
                    + (0 if same_variant else 2)
                    + (0 if diff_ido else 1)
                )
            if rank < best_rank:
                best_rank = rank
                best_twin = cand
        twin = best_twin
    return {
        "twin_example": twin,
        "eal_tokens": _extract_eal_tokens(bundle.prompt_sa_latex),
    }


def compute_streak(
    active_dates: set, today_date, freeze_weekends: bool = True
) -> tuple[int, bool]:
    """Consecutive active days ending today (or yesterday, if today is still open).

    Rules (AX-008):
    - Passive weekend grace: an inactive Saturday/Sunday never breaks the streak and does
      not consume a streak protector (active weekends still count +1).
    - 6-day consistency streak protector: every 6 consecutive active days earns 1 weekday
      grace day, preventing a single missed weekday from wiping out a sustained streak
      (two consecutive missed weekdays still reset the streak).
    - Today is still open: if today has no activity yet, it does not break the streak or
      consume a protector.

    Returns ``(streak_days, streak_freeze_active)``.
    """
    valid_dates = sorted(d for d in active_dates if d <= today_date)
    if not valid_dates:
        return 0, False

    streak = 0
    active_since_protector = 0
    protectors = 0
    froze = False
    consecutive_missed_non_weekend = 0

    d = valid_dates[0]
    while d <= today_date:
        if d in active_dates:
            streak += 1
            active_since_protector += 1
            consecutive_missed_non_weekend = 0
            if active_since_protector >= 6:
                protectors += 1
                active_since_protector = 0
        elif d == today_date:
            if freeze_weekends and d.weekday() >= 5 and streak > 0:
                froze = True
        elif freeze_weekends and d.weekday() >= 5:
            if streak > 0:
                froze = True
        else:
            if streak > 0 and protectors > 0 and consecutive_missed_non_weekend == 0:
                protectors -= 1
                consecutive_missed_non_weekend = 1
                froze = True
            else:
                streak = 0
                active_since_protector = 0
                protectors = 0
                froze = False
                consecutive_missed_non_weekend = 0
        d = d + timedelta(days=1)

    if streak == 0:
        return 0, False
    return streak, froze


class PracticeSubmitRequest(BaseModel):
    learner_id: uuid.UUID
    problem_instance_id: uuid.UUID
    raw_input: str = ""
    anchor_answers: list[SketchAnchorAnswerInput] | None = None
    reason_code: str | None = None
    hint_assisted: bool = False
    is_slip_retry: bool = False
    retry_mode: Literal["default", "step_by_step", "slip_retry"] | None = None
    response_time_ms: int | None = Field(default=None, ge=0)
    event_id: uuid.UUID
    client_timestamp: datetime

    @field_validator("response_time_ms", mode="before")
    @classmethod
    def _reject_bool_response_time(cls, value: object) -> object:
        if isinstance(value, bool):
            raise ValueError("response_time_ms must be a non-negative integer, not a boolean")
        return value


class LineDiagnosticResponse(BaseModel):
    line_index: int
    step_number: int
    submitted_line: str
    status: str
    feedback_sa_latex: str
    error_category: str | None = None


class PracticeSubmitResponse(BaseModel):
    event_id: uuid.UUID
    evaluation_status: EvaluationStatusEnum
    is_correct: bool = False
    fsm_state: FSMStateEnum
    feedback_sa_latex: str
    socratic_prompt: str | None = None
    verified_proof_line: VerifiedEuclideanProofLine | None = None
    next_problem: PracticeNextResponse | None = None
    xp_delta: int
    total_xp: int
    counted_for_mastery: bool = False
    sub_step_verified: bool = False
    node_mastered: bool = False
    trap_diagnostic_triggered: bool = False
    solution_steps_sa_latex: list[str] | None = None
    retry_working_prompt: dict[str, Any] | None = None
    line_diagnostics: list[LineDiagnosticResponse] | None = None
    error_category: str | None = None
    retry_fork_active: bool = False
    slip_retry_available: bool = False
    used_slip_retry: bool = False
    slip_retry_banner: str | None = None
    # Wave 6 Phase 2A: Option B Pen-and-Paper Sketching post-submit fields
    awaiting_self_check: bool = False
    reveal_sketch: bool = False
    anchor_results: list[SketchAnchorResult] | None = None
    solution_visual_spec: dict[str, Any] | None = None
    self_check_items: list[SketchSelfCheckItem] = Field(default_factory=list)
    sub_variant: str | None = None


class SketchSelfCheckRequest(BaseModel):
    session_id: uuid.UUID
    attempt_id: uuid.UUID
    outcome: Literal["matched", "mismatch"]
    checked_ids: list[str] = Field(default_factory=list)
    failed_check_ids: list[str] = Field(default_factory=list)
    learner_id: uuid.UUID | None = None


class SketchSelfCheckResponse(BaseModel):
    session_id: uuid.UUID
    attempt_id: uuid.UUID
    outcome: Literal["matched", "mismatch"]
    checked_ids: list[str]
    failed_check_ids: list[str]
    next_action: Literal["advance", "spawn_twin_sub_variant"]
    recommended_sub_variant: str | None = None
    next_problem: PracticeNextResponse | None = None


class PracticeRetryChoiceRequest(BaseModel):
    learner_id: uuid.UUID
    problem_instance_id: uuid.UUID
    choice: Literal["step_by_step"] = "step_by_step"


class PracticeRetryChoiceResponse(BaseModel):
    problem_instance_id: uuid.UUID
    fsm_state: FSMStateEnum
    retry_fork_active: bool = False
    slip_retry_available: bool = False
    used_slip_retry: bool = False
    slip_retry_banner: str | None = None
    socratic_prompt: str | None = None
    retry_working_prompt: dict[str, Any] | None = None


class DailyXPPoint(BaseModel):
    day_short: str
    date_iso: str
    xp_earned: int
    active_minutes: float
    questions_answered: int


class LeagueMemberEntry(BaseModel):
    rank: int
    display_name: str
    weekly_xp: int
    is_current_learner: bool = False


class PrerequisiteSummary(BaseModel):
    node_id: str
    topic_title: str
    is_mastered: bool


class ModuleLessonCard(BaseModel):
    node_id: str
    grade: int
    topic_title: str
    macro_strand: str
    strand: str | None = None
    atp_term: int | None = None
    atp_unit: str | None = None
    atp_order: int | None = None
    status: str  # "MASTERED", "IN_PROGRESS", "UNLOCKED", "LOCKED"
    progress_pct: int
    consecutive_passes: int
    passes_target: int
    xp_reward: int
    prerequisites: list[PrerequisiteSummary]
    teacher_unlocked: bool = False
    has_incomplete_prerequisites: bool = False
    incomplete_prerequisite_ids: list[str] = Field(default_factory=list)


class PersonalStandingResponse(BaseModel):
    rank: int | None
    mastered_nodes: int
    xp: int
    accuracy: float | None
    nodes_behind_top_5: int
    xp_behind_top_5: int
    in_top_5: bool


class LearnerLeaderboardEntry(BaseModel):
    rank: int
    display_name: str
    mastered_nodes: int
    xp: int
    xp_sa: str
    accuracy: float | None
    accuracy_sa: str
    streak_days: int
    daily_streak: int
    socratic_recoveries: int
    is_current_learner: bool = False


class LearnerLeaderboardResponse(BaseModel):
    grade: int
    window: str
    window_days: int
    sort_by: str
    generated_at: str
    total_students: int
    entries: list[LearnerLeaderboardEntry]
    personal_standing: PersonalStandingResponse


class LearnerDashboardResponse(BaseModel):
    learner_id: uuid.UUID
    display_name: str
    enrolled_grade: int
    module_title: str
    module_completion_pct: int
    total_xp: int
    today_xp: int
    daily_goal_xp: int
    week_total_xp: int
    weekly_series: list[DailyXPPoint]
    league_name: str
    league_days_left: int
    league_entries: list[LeagueMemberEntry]
    lessons: list[ModuleLessonCard]
    kp_passes_by_node: dict[str, dict[int, int]] = {}
    kp_targets_by_node: dict[str, dict[int, int]] = {}
    streak_days: int = 0
    streak_freeze_active: bool = False
    due_reviews_count: int = 0
    due_review_node_ids: list[str] = Field(default_factory=list)
    next_up_node_id: str | None = None
    next_up_task_type: str = "LESSON"


async def _load_or_init_learner_states(
    db: AsyncSession,
    graph: ImmutableCAPSGraph,
    learner_id: uuid.UUID,
    grade_ceilings: dict[MacroStrandEnum, int],
) -> dict[str, LearnerNodeState]:
    compiled_bps = graph.compiled_blueprint_nodes
    compiled_ids = {bp.node.id for bp in compiled_bps}
    res = await db.execute(
        select(LearnerNodeState).where(LearnerNodeState.learner_id == learner_id)
    )
    existing = {row.node_id: row for row in res.scalars().all()}
    if existing:
        added_bp = False
        for bp in graph.all_blueprint_nodes:
            if bp.node.id not in existing:
                compiled_prereqs = [p for p in bp.prerequisite_ids if p in compiled_ids]
                can_unlock_bp = (
                    bp.is_compiled
                    and len(compiled_prereqs) == 0
                    and bp.node.grade <= grade_ceilings.get(bp.node.macro_strand, 12)
                )
                st = LearnerNodeState(
                    learner_id=learner_id,
                    node_id=bp.node.id,
                    status=(
                        NodeStatusEnum.UNLOCKED.value
                        if can_unlock_bp
                        else NodeStatusEnum.LOCKED.value
                    ),
                    fsrs_stability=0.0,
                    fsrs_difficulty=5.0,
                    last_reviewed_at=None,
                    next_due_at=None,
                    implicit_credit_buffer=0.0,
                    consecutive_unassisted_passes=0,
                )
                db.add(st)
                existing[bp.node.id] = st
                added_bp = True
        newly_unlocked = unlock_eligible_successors(
            graph, existing, grade_ceilings, compiled_only=True
        )
        if newly_unlocked or added_bp:
            await db.flush()
        return existing

    states: dict[str, LearnerNodeState] = {}
    for bp in graph.all_blueprint_nodes:
        compiled_prereqs = [p for p in bp.prerequisite_ids if p in compiled_ids]
        can_unlock_bp = (
            bp.is_compiled
            and len(compiled_prereqs) == 0
            and bp.node.grade <= grade_ceilings.get(bp.node.macro_strand, 12)
        )
        st = LearnerNodeState(
            learner_id=learner_id,
            node_id=bp.node.id,
            status=(
                NodeStatusEnum.UNLOCKED.value
                if can_unlock_bp
                else NodeStatusEnum.LOCKED.value
            ),
            fsrs_stability=0.0,
            fsrs_difficulty=5.0,
            last_reviewed_at=None,
            next_due_at=None,
            implicit_credit_buffer=0.0,
            consecutive_unassisted_passes=0,
        )
        db.add(st)
        states[bp.node.id] = st

    for node in graph.all_nodes:
        if node.id in states:
            continue
        prereqs = graph.get_prerequisites(node.id)
        can_unlock = len(prereqs) == 0 and node.grade <= grade_ceilings.get(
            node.macro_strand, 12
        )
        st = LearnerNodeState(
            learner_id=learner_id,
            node_id=node.id,
            status=(
                NodeStatusEnum.UNLOCKED.value
                if can_unlock
                else NodeStatusEnum.LOCKED.value
            ),
            fsrs_stability=0.0,
            fsrs_difficulty=5.0,
            last_reviewed_at=None,
            next_due_at=None,
            implicit_credit_buffer=0.0,
            consecutive_unassisted_passes=0,
        )
        db.add(st)
        states[node.id] = st

    unlock_eligible_successors(graph, states, grade_ceilings, compiled_only=True)
    await db.flush()
    return states


def _create_active_session_from_bundle(
    learner_id: uuid.UUID,
    bundle: GeneratedProblemBundle,
    fsm_state: FSMStateEnum = FSMStateEnum.S0_ACTIVE,
    parent_problem_id: uuid.UUID | None = None,
    *,
    is_due_review_session: bool = False,
    pool_seq: int = 1,
    inherited_socratic_prompts: list[str] | None = None,
) -> ActiveProblemSession:
    return ActiveProblemSession(
        problem_instance_id=uuid.uuid4(),
        learner_id=learner_id,
        node_id=bundle.node_id,
        cognitive_level=bundle.cognitive_level,
        fsm_state=fsm_state.value,
        socratic_step_index=0,
        error_count_in_state=0,
        seed_parameters=bundle.seed_parameters,
        canonical_solution_server_only={
            "canonical_expr_strings": bundle.canonical_expr_strings,
            "misconception_diagnostics": bundle.misconception_diagnostics,
            "expected_arity": bundle.expected_arity,
            "expect_integer": bundle.expect_integer,
            "expected_reason_code": bundle.expected_reason_code,
            "correct_option_id": bundle.correct_option_id,
            "socratic_steps": [s.model_dump(mode="json") for s in bundle.socratic_steps],
            "prompt_sa_latex": bundle.prompt_sa_latex,
            "visual_payload": (
                bundle.visual_payload.model_dump(mode="json")
                if bundle.visual_payload
                else None
            ),
            "proof_line_prompt": (
                bundle.proof_line_prompt.model_dump(mode="json")
                if bundle.proof_line_prompt
                else None
            ),
            "statement_reason_spec": (
                bundle.statement_reason_spec.model_dump(mode="json")
                if bundle.statement_reason_spec
                else None
            ),
            "mc_options": (
                [o.model_dump(mode="json") for o in bundle.mc_options]
                if bundle.mc_options
                else None
            ),
            "grading_mode": bundle.grading_mode,
            "response_type": bundle.response_type,
            "ui_input_type": bundle.ui_input_type,
            "rounding": bundle.rounding,
            "part_grading_modes": bundle.part_grading_modes,
            "task_id": bundle.task_id,
            "sub_variant": _extract_sub_variant(bundle),
            "working_mode": bundle.working_mode,
            "mastery_streak_required": bundle.mastery_streak_required,
            "streak_reset_policy": bundle.streak_reset_policy,
            "calculator_policy": bundle.calculator_policy,
            "solution_steps_sa_latex": bundle.solution_steps_sa_latex,
            "trap_diagnostics_spec": bundle.trap_diagnostics_spec,
            "retry_working_spec": bundle.retry_working_spec,
            "accepted_setups": bundle.accepted_setups,
            "accepted_reasons": bundle.accepted_reasons,
            "sketch_task": (
                bundle.sketch_task.model_dump(mode="json")
                if bundle.sketch_task is not None
                else None
            ),
            "is_due_review_session": bool(is_due_review_session),
            "pool_seq": int(pool_seq),
            "emitted_socratic_prompts": list(inherited_socratic_prompts or ()),
            "earnest_wrong_attempts": 0,
        },
        required_ast_form=bundle.required_ast_form.value,
        parent_problem_id=parent_problem_id,
    )


def _client_safe_statement_reason_spec(
    spec: StatementReasonSpec | None,
) -> StatementReasonSpec | None:
    """Strip server-only grading metadata from StatementReasonSpec before returning to clients."""
    if spec is None:
        return None
    safe_rows = [
        row.model_copy(update={"accepted_reasons": None, "accepted_setups": None})
        for row in spec.rows
    ]
    return spec.model_copy(
        update={
            "rows": safe_rows,
            "proof_header_latex": spec.proof_header_latex,
            "accepted_reasons": None,
            "accepted_setups": None,
            "accepted_paths": None,
            "retry_working_spec": None,
            "unordered_proof_groups": None,
        }
    )


def _build_practice_next_response(
    *,
    graph: ImmutableCAPSGraph,
    target_node,
    bundle: GeneratedProblemBundle,
    problem_instance_id: uuid.UUID,
    fsm_state: FSMStateEnum,
    strand_ceiling_status: dict[MacroStrandEnum, StrandCeilingStatusEnum],
    seed: int,
    task_type: str | None = None,
    is_spaced_repetition_review: bool = False,
    teacher_unlocked: bool = False,
    incomplete_prerequisite_ids: list[str] | None = None,
) -> PracticeNextResponse:
    bp = (
        graph.get_blueprint_node(target_node.id)
        if graph.has_blueprint_node(target_node.id)
        else None
    )
    eff_ui_input_type = bundle.ui_input_type or "math_input"
    allow_direct = (
        eff_ui_input_type == "multi_line_steps"
        and fsm_state in _ATTEMPT1_FRESH_FSM_STATES
        and not is_direct_final_answer_opted_out(
            node_id=target_node.id,
            task_id=bundle.task_id,
            statement_reason_spec=bundle.statement_reason_spec,
            assessment_modality=target_node.assessment_modality.value,
        )
    )
    resolved_task_type = task_type
    if resolved_task_type is None:
        if fsm_state == FSMStateEnum.S4_DOWNGRADE_L1:
            resolved_task_type = "REMEDIATION"
        elif is_spaced_repetition_review:
            resolved_task_type = "REVIEW"
        else:
            resolved_task_type = "LESSON"
    resolved_macro_strand = (
        bp.node.macro_strand if bp is not None else target_node.macro_strand
    )
    resolved_grade = getattr(
        target_node,
        "grade",
        bp.node.grade if bp is not None else None,
    )
    resolved_topic = getattr(
        target_node,
        "topic",
        bp.node.topic if bp is not None else None,
    )
    atp = get_atp_metadata(target_node.id)
    sketch_prompt_out = (
        bundle.sketch_task.to_client_prompt()
        if bundle.sketch_task is not None
        else None
    )
    # Strict pre-submit spoiler gate: never send plotted graph or solution_visual_spec on /next.
    client_diagram_spec = None if bundle.sketch_task is not None else bundle.diagram_spec
    return PracticeNextResponse(
        problem_instance_id=problem_instance_id,
        node_id=target_node.id,
        macro_strand=resolved_macro_strand,
        strand=get_strand_label(resolved_macro_strand, grade=resolved_grade),
        atp_term=atp.atp_term if atp is not None else (bp.term if bp is not None else None),
        atp_unit=atp.atp_unit if atp is not None else resolved_topic,
        atp_order=atp.atp_order if atp is not None else (bp.display_order if bp is not None else None),
        cognitive_level=bundle.cognitive_level,
        fsm_state=fsm_state,
        prompt_sa_latex=bundle.prompt_sa_latex,
        required_ast_form=bundle.required_ast_form,
        expected_arity=bundle.expected_arity,
        visual_payload=bundle.visual_payload,
        diagram_spec=client_diagram_spec,
        statement_reason_spec=_client_safe_statement_reason_spec(
            bundle.statement_reason_spec
        ),
        proof_line_prompt=bundle.proof_line_prompt,
        mc_options=bundle.mc_options,
        worked_example=bundle.worked_example,
        lesson_markdown=graph.get_lesson_markdown(target_node.id),
        response_type=bundle.response_type,
        ui_input_type=eff_ui_input_type,
        grading_mode=bundle.grading_mode,
        working_mode=bundle.working_mode or (bp.working_mode if bp else None),
        calculator_policy=bundle.calculator_policy or (bp.calculator_policy if bp else None),
        mastery_streak_required=(
            bundle.mastery_streak_required
            if bundle.mastery_streak_required is not None
            else (bp.mastery_streak_required if bp else None)
        ),
        streak_reset_policy=(
            bundle.streak_reset_policy
            or (bp.streak_reset_policy if bp else None)
        ),
        task_id=bundle.task_id,
        sub_variant=_extract_sub_variant(bundle),
        part_grading_modes=bundle.part_grading_modes,
        variable_ledger=bundle.variable_ledger,
        allow_direct_final_answer=allow_direct,
        teacher_unlocked=teacher_unlocked,
        has_incomplete_prerequisites=bool(incomplete_prerequisite_ids),
        incomplete_prerequisite_ids=list(incomplete_prerequisite_ids or ()),
        sketch_prompt=sketch_prompt_out,
        solution_visual_spec=None,
        task_type=resolved_task_type,
        is_spaced_repetition_review=is_spaced_repetition_review,
        strand_ceiling_status=strand_ceiling_status,
        **_notebook_extras(target_node, bundle, seed),
    )


def match_student_misconception(
    user_expr: sympy.Expr,
    misconception_map: dict[str, str],
) -> str | None:
    """Match a student AST against misconception keys without collapsing positive numerical powers."""
    if not misconception_map:
        return None
    raw_u_str = str(user_expr)
    if raw_u_str in misconception_map:
        return misconception_map[raw_u_str]

    is_pure_pos_num_pow = (
        isinstance(user_expr, sympy.Pow)
        and not user_expr.free_symbols
        and user_expr.args[1].is_number
        and float(user_expr.args[1]) > 1
    )
    if not is_pure_pos_num_pow:
        try:
            simp_u_str = str(sympy.simplify(user_expr))
            if simp_u_str in misconception_map:
                return misconception_map[simp_u_str]
        except Exception:
            pass

    for key_str, msg in misconception_map.items():
        try:
            key_parse = parse_sa_input(key_str, expected_arity=1, allow_decimal_point=True)
            if key_parse.parsed_items and key_parse.parsed_items[0] == user_expr:
                return msg
        except Exception:
            continue

    return None


@router.get("/dashboard", response_model=LearnerDashboardResponse)
async def get_learner_dashboard(
    request: Request,
    learner_id: uuid.UUID = Query(...),
    current_user: AuthenticatedUser | None = Depends(get_optional_current_user),
    db: AsyncSession = Depends(get_db_session),
) -> LearnerDashboardResponse:
    """Return real-time XP velocity, rolling 7-day bar chart, league standings, and module prerequisite cards."""
    enforce_learner_access(learner_id, current_user)
    graph: ImmutableCAPSGraph = request.app.state.caps_graph
    profile = await db.get(Profile, learner_id)

    if (
        profile is None
        and not get_settings().effective_require_auth
        and _is_inspector_learner(learner_id)
    ):
        suffix = str(learner_id)[-1]
        label_map = {
            "1": "Learner 1 (Primary)",
            "2": "Learner 2 (LAN Tester)",
            "3": "Learner 3 (Sandbox)",
        }
        profile = Profile(
            id=learner_id,
            display_name=label_map.get(suffix, f"Learner ({str(learner_id)[-4:]})"),
            enrolled_grade=9,
            total_xp=0,
            placement_completed=False,
        )
        db.add(profile)
        await db.flush()

    if profile is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Learner profile {learner_id} not found",
        )

    ov_result = await db.execute(
        select(LearnerStrandOverride).where(
            LearnerStrandOverride.learner_id == learner_id
        )
    )
    overrides = list(ov_result.scalars().all())
    ceilings = get_effective_grade_ceilings(profile.enrolled_grade, overrides)
    states = await _load_or_init_learner_states(db, graph, learner_id, ceilings)
    teacher_unlocked_ids = await _load_teacher_unlocked_node_ids(
        db, profile.enrolled_grade, profile.cohort_key
    )

    # Query all review events for this learner
    ev_result = await db.execute(
        select(FSRSReviewEvent).where(FSRSReviewEvent.learner_id == learner_id)
    )
    all_events = list(ev_result.scalars().all())

    now_sast = utc_now().astimezone(SAST_TZ)
    today_date = now_sast.date()
    start_7d_date = today_date - timedelta(days=6)
    weekday_short_map = ("M", "T", "W", "T", "F", "S", "S")

    daily_xp_map: dict[str, int] = {}
    daily_ms_map: dict[str, int] = {}
    daily_count_map: dict[str, int] = {}
    active_dates: set[date] = set()
    distinct_kps_passed_by_node: dict[str, set[int]] = {}
    correct_count_by_node: dict[str, int] = {}
    kp_passes_by_node: dict[str, dict[int, int]] = {}
    kp_targets_by_node: dict[str, dict[int, int]] = {}
    streak_days: int = 0
    streak_freeze_active: bool = False
    latest_7d_event_date_iso: str | None = None

    for ev in all_events:
        ev_dt = ev.server_received_at or ev.client_timestamp
        if ev_dt.tzinfo is None:
            ev_dt = ev_dt.replace(tzinfo=UTC)
        ev_sast = ev_dt.astimezone(SAST_TZ)
        ev_date = ev_sast.date()
        d_iso = ev_date.isoformat()

        xp_val = int(ev.xp_awarded or 0)
        daily_xp_map[d_iso] = daily_xp_map.get(d_iso, 0) + xp_val
        daily_ms_map[d_iso] = daily_ms_map.get(d_iso, 0) + int(ev.response_time_ms or 0)
        daily_count_map[d_iso] = daily_count_map.get(d_iso, 0) + 1

        if xp_val > 0 or ev.evaluation_status == EvaluationStatusEnum.CORRECT.value:
            active_dates.add(ev_date)

        if start_7d_date <= ev_date <= today_date:
            if latest_7d_event_date_iso is None or d_iso > latest_7d_event_date_iso:
                latest_7d_event_date_iso = d_iso

        if ev.evaluation_status == EvaluationStatusEnum.CORRECT.value:
            kp_lvl = int(ev.cognitive_level)
            distinct_kps_passed_by_node.setdefault(ev.node_id, set()).add(kp_lvl)
            correct_count_by_node[ev.node_id] = (
                correct_count_by_node.get(ev.node_id, 0) + 1
            )

    kp_mastery_map = await _load_kp_mastery(db, learner_id)
    for nid_k, kp_states in kp_mastery_map.items():
        for kp_lvl, kp_state in kp_states.items():
            kp_passes_by_node.setdefault(nid_k, {})[kp_lvl] = (
                kp_state.required if kp_state.mastered else kp_state.streak
            )
            kp_targets_by_node.setdefault(nid_k, {})[kp_lvl] = kp_state.required

    # Restore MASTERED status if a compiled blueprint was regressed during sandbox error testing
    # despite having already completed all 4 KPs (or having mastered successors)
    compiled_bps = sorted(graph.compiled_blueprint_nodes, key=_dashboard_bp_sort_key)
    compiled_bp_map = {bp.node.id: bp for bp in compiled_bps}
    state_fixed = False
    for bp in compiled_bps:
        nid = bp.node.id
        st = states.get(nid)
        if not st:
            continue
        node_kp_states = kp_mastery_map.get(nid, {})
        all_kps_mastered = all(
            node_kp_states.get(k) is not None and node_kp_states[k].mastered
            for k in (1, 2, 3, 4)
        )
        has_mastered_child = any(
            succ_id not in teacher_unlocked_ids
            and states.get(succ_id)
            and states[succ_id].status == NodeStatusEnum.MASTERED.value
            for succ_id in bp.unlocks
        )
        if st.status != NodeStatusEnum.MASTERED.value and (
            all_kps_mastered or has_mastered_child
        ):
            target_passes = _required_streak_for_node(nid)
            st.status = NodeStatusEnum.MASTERED.value
            st.consecutive_unassisted_passes = max(
                target_passes, int(st.consecutive_unassisted_passes or 0)
            )
            state_fixed = True

    newly_unlocked = unlock_eligible_successors(
        graph, states, ceilings, compiled_only=True
    )
    if newly_unlocked or state_fixed:
        await db.flush()

    server_now = utc_now()
    due_review_node_ids = get_due_review_node_ids(
        graph, states, ceilings, server_now, compiled_only=True
    )
    next_decision = select_next_practice_node(
        graph, states, ceilings, server_now, compiled_only=True
    )
    next_up_node_id = next_decision.selected_node_id
    next_up_task_type = (
        "REVIEW" if next_decision.is_spaced_repetition_review else "LESSON"
    )

    # Reconcile only genuinely unlogged profile.total_xp (never historical XP older than 7 days)
    raw_all_time_xp = sum(daily_xp_map.values())
    unlogged_xp = int(profile.total_xp) - raw_all_time_xp
    if unlogged_xp > 0:
        target_iso = latest_7d_event_date_iso or today_date.isoformat()
        daily_xp_map[target_iso] = daily_xp_map.get(target_iso, 0) + unlogged_xp
        active_dates.add(date.fromisoformat(target_iso))

    weekly_series: list[DailyXPPoint] = []
    week_total_xp = 0
    for offset in range(7):
        d = start_7d_date + timedelta(days=offset)
        d_iso = d.isoformat()
        xp_val = daily_xp_map.get(d_iso, 0)
        ms_val = daily_ms_map.get(d_iso, 0)
        cnt_val = daily_count_map.get(d_iso, 0)
        week_total_xp += xp_val
        weekly_series.append(
            DailyXPPoint(
                day_short=weekday_short_map[d.weekday()],
                date_iso=d_iso,
                xp_earned=xp_val,
                active_minutes=round(ms_val / 60000.0, 1),
                questions_answered=cnt_val,
            )
        )

    today_xp = daily_xp_map.get(today_date.isoformat(), 0)
    streak_days, streak_freeze_active = compute_streak(active_dates, today_date)
    days_left = max(1, 7 - today_date.weekday())

    # Build cohort leaderboard (matching week_total_xp)
    prof_res = await db.execute(select(Profile))
    all_profiles = list(prof_res.scalars().all())

    cohort_peers: list[tuple[str, int, bool]] = [
        ("T. Nkosi", 520, False),
        ("L. van der Merwe", 410, False),
        ("A. Naidoo", 290, False),
        ("K. Dlamini", 175, False),
        ("S. Botha", 95, False),
    ]
    for p in all_profiles:
        is_curr = p.id == learner_id
        p_xp = week_total_xp if is_curr else int(p.total_xp)
        disp_name = p.display_name
        if is_curr and str(learner_id).endswith("0001"):
            disp_name = "Learner 1 (Primary)"
        elif is_curr and str(learner_id).endswith("0002"):
            disp_name = "Learner 2 (LAN Tester)"
        if is_curr or p_xp > 0:
            cohort_peers.append((disp_name, p_xp, is_curr))

    cohort_peers.sort(key=lambda item: (-item[1], not item[2], item[0]))
    league_entries = [
        LeagueMemberEntry(
            rank=idx + 1,
            display_name=name,
            weekly_xp=wxp,
            is_current_learner=is_curr,
        )
        for idx, (name, wxp, is_curr) in enumerate(cohort_peers[:6])
    ]

    # Build unified compiled blueprint catalog cards
    lessons: list[ModuleLessonCard] = []
    mastered_or_partial_score = 0.0

    for bp in compiled_bps:
        node = bp.node
        nid = node.id
        st = states.get(nid)
        status_str = st.status if st else NodeStatusEnum.LOCKED.value
        consec_passes = int(st.consecutive_unassisted_passes or 0) if st else 0

        target_passes = _required_streak_for_node(nid)
        has_all_four_kps = all(
            (kp_mastery_map.get(nid, {}).get(k) is not None)
            and kp_mastery_map[nid][k].mastered
            for k in (1, 2, 3, 4)
        )
        if status_str == NodeStatusEnum.MASTERED.value:
            progress_pct = 100
            mastered_or_partial_score += 1.0
            # Only hydrate full targets across all 4 KPs for pre-mastered/placement nodes or true 4-KP mastery;
            # never clobber partial KP 1..3 progress mid-lesson after the FSM's promotion.
            if has_all_four_kps or nid not in kp_passes_by_node:
                kp_passes_by_node[nid] = {
                    1: target_passes,
                    2: target_passes,
                    3: target_passes,
                    4: target_passes,
                }
                kp_targets_by_node[nid] = {
                    1: target_passes,
                    2: target_passes,
                    3: target_passes,
                    4: target_passes,
                }
        else:
            kp_units = 0.0
            for k in (1, 2, 3, 4):
                k_state = kp_mastery_map.get(nid, {}).get(k)
                if k_state is None:
                    continue
                kp_units += 1.0 if k_state.mastered else min(
                    0.99, k_state.streak / max(1, k_state.required)
                )
            progress_pct = min(95, int(round(kp_units / 4.0 * 100)))
            mastered_or_partial_score += progress_pct / 100.0

        prereq_summaries: list[PrerequisiteSummary] = []
        for pid in bp.prerequisite_ids:
            if pid in compiled_bp_map:
                p_node = compiled_bp_map[pid].node
                p_st = states.get(pid)
                p_mastered = bool(
                    p_st and p_st.status == NodeStatusEnum.MASTERED.value
                )
            elif graph.has_node(pid):
                p_node = graph.get_node(pid)
                p_mastered = True
            else:
                continue
            prereq_summaries.append(
                PrerequisiteSummary(
                    node_id=pid,
                    topic_title=_get_node_display_title(p_node),
                    is_mastered=p_mastered,
                )
            )

        is_teacher_unlocked = (
            nid in teacher_unlocked_ids
            and node.grade <= ceilings.get(node.macro_strand, 12)
        )
        incomplete_prereq_ids = [
            p.node_id for p in prereq_summaries if not p.is_mastered
        ]
        effective_status_str = (
            NodeStatusEnum.UNLOCKED.value
            if status_str == NodeStatusEnum.LOCKED.value and is_teacher_unlocked
            else status_str
        )

        atp = get_atp_metadata(nid)
        lessons.append(
            ModuleLessonCard(
                node_id=nid,
                grade=node.grade,
                topic_title=_get_node_display_title(node),
                macro_strand=node.macro_strand.value,
                strand=get_strand_label(node.macro_strand, grade=node.grade),
                atp_term=atp.atp_term if atp is not None else bp.term,
                atp_unit=atp.atp_unit if atp is not None else node.topic,
                atp_order=atp.atp_order if atp is not None else bp.display_order,
                status=effective_status_str,
                progress_pct=progress_pct,
                consecutive_passes=min(target_passes, consec_passes),
                passes_target=target_passes,
                xp_reward=30 if node.grade == 9 else 25,
                prerequisites=prereq_summaries,
                teacher_unlocked=is_teacher_unlocked,
                has_incomplete_prerequisites=bool(incomplete_prereq_ids),
                incomplete_prerequisite_ids=incomplete_prereq_ids,
            )
        )

    module_completion_pct = int(
        round((mastered_or_partial_score / max(1, len(lessons))) * 100)
    )

    return LearnerDashboardResponse(
        learner_id=learner_id,
        display_name=profile.display_name,
        enrolled_grade=profile.enrolled_grade,
        module_title=f"Grade {profile.enrolled_grade} CAPS Mathematics",
        module_completion_pct=module_completion_pct,
        total_xp=profile.total_xp,
        today_xp=today_xp,
        daily_goal_xp=30,
        week_total_xp=week_total_xp,
        weekly_series=weekly_series,
        league_name="Theorem Division",
        league_days_left=days_left,
        league_entries=league_entries,
        lessons=lessons,
        kp_passes_by_node=kp_passes_by_node,
        kp_targets_by_node=kp_targets_by_node,
        streak_days=streak_days,
        streak_freeze_active=streak_freeze_active,
        due_reviews_count=len(due_review_node_ids),
        due_review_node_ids=due_review_node_ids,
        next_up_node_id=next_up_node_id,
        next_up_task_type=next_up_task_type,
    )


@router.get("/leaderboard", response_model=LearnerLeaderboardResponse)
async def get_practice_leaderboard(
    learner_id: uuid.UUID = Query(...),
    window: Literal["week", "weekly", "term", "year"] = Query(default="weekly"),
    sort_by: Literal[
        "mastered_nodes", "socratic_recoveries", "streak_days", "daily_streak", "xp"
    ]
    | None = Query(default=None),
    rank_by: Literal[
        "mastered_nodes", "socratic_recoveries", "streak_days", "daily_streak", "xp"
    ]
    | None = Query(default=None),
    current_user: AuthenticatedUser | None = Depends(get_optional_current_user),
    db: AsyncSession = Depends(get_db_session),
) -> LearnerLeaderboardResponse:
    """Return Top 5 student standings and private personal_standing across weekly, term, or year windows."""
    enforce_learner_access(learner_id, current_user)
    profile = await db.get(Profile, learner_id)
    if profile is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Learner profile {learner_id} not found",
        )
    from app.services.teacher_analytics import get_learner_leaderboard

    payload = await get_learner_leaderboard(
        db,
        learner_id=learner_id,
        window=window,
        sort_by=sort_by,
        rank_by=rank_by,
        grade=int(profile.enrolled_grade),
    )
    return LearnerLeaderboardResponse(**payload)


@router.get("/example", response_model=PracticeExampleResponse)
async def get_practice_example(
    request: Request,
    node_id: str = Query(...),
    cognitive_level: int = Query(..., ge=1, le=4),
    seed: int = Query(1),
    current_user: AuthenticatedUser | None = Depends(get_optional_current_user),
) -> PracticeExampleResponse:
    """Read-only endpoint returning a KP's worked example and template-matched twin (no DB writes)."""
    if get_settings().effective_require_auth and current_user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required.",
        )
    graph: ImmutableCAPSGraph = request.app.state.caps_graph
    if not graph.has_node(node_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Node '{node_id}' not found in CAPS graph.",
        )
    target_node = graph.get_node(node_id)
    bundle = generate_problem_for_node(
        target_node,
        cognitive_level=cognitive_level,
        seed=seed,
        is_placement_mc=False,
    )
    extras = _notebook_extras(target_node, bundle, seed)
    return PracticeExampleResponse(
        node_id=target_node.id,
        cognitive_level=bundle.cognitive_level,
        topic_title=_get_node_display_title(target_node),
        worked_example=bundle.worked_example,
        twin_example=extras["twin_example"],
        diagram_spec=bundle.diagram_spec,
        eal_tokens=extras["eal_tokens"],
        lesson_markdown=graph.get_lesson_markdown(target_node.id),
    )


@router.get("/next", response_model=PracticeNextResponse)
async def get_next_practice_problem(
    request: Request,
    learner_id: uuid.UUID = Query(...),
    node_id: str | None = Query(None),
    cognitive_level: int | None = Query(None),
    seed: int = Query(1),
    sub_variant: str | None = Query(None),
    current_user: AuthenticatedUser | None = Depends(get_optional_current_user),
    db: AsyncSession = Depends(get_db_session),
) -> PracticeNextResponse:
    """Select the next adaptive practice node or serve a direct Inspector node override."""
    enforce_learner_access(learner_id, current_user)
    settings = get_settings()
    graph: ImmutableCAPSGraph = request.app.state.caps_graph
    profile = await db.get(Profile, learner_id)

    if (
        profile is None
        and not settings.effective_require_auth
        and (
            _is_inspector_learner(learner_id)
            or (node_id is not None and settings.effective_enable_inspector_endpoints)
        )
    ):
        suffix = str(learner_id)[-1]
        label_map = {
            "1": "Learner 1 (Primary)",
            "2": "Learner 2 (LAN Tester)",
            "3": "Learner 3 (Sandbox)",
        }
        profile = Profile(
            id=learner_id,
            display_name=label_map.get(suffix, f"Learner ({str(learner_id)[-4:]})"),
            enrolled_grade=9,
            total_xp=0,
            placement_completed=False,
        )
        db.add(profile)
        await db.flush()

    if profile is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Learner profile {learner_id} not found",
        )

    ov_result = await db.execute(
        select(LearnerStrandOverride).where(
            LearnerStrandOverride.learner_id == learner_id
        )
    )
    overrides = list(ov_result.scalars().all())
    ceilings = get_effective_grade_ceilings(profile.enrolled_grade, overrides)
    states = await _load_or_init_learner_states(db, graph, learner_id, ceilings)
    teacher_unlocked_ids = await _load_teacher_unlocked_node_ids(
        db, profile.enrolled_grade, profile.cohort_key
    )

    server_now = utc_now()
    if node_id is not None:
        if not graph.has_node(node_id):
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Node '{node_id}' not found in CAPS graph.",
            )
        target_node = graph.get_node(node_id)
        bp_override_strand = (
            graph.get_blueprint_node(node_id).node.macro_strand
            if graph.has_blueprint_node(node_id)
            else None
        )
        _enforce_node_access_guard(
            learner_id=learner_id,
            node=target_node,
            states=states,
            ceilings=ceilings,
            macro_strand_override=bp_override_strand,
            current_user=current_user,
            teacher_unlocked_node_ids=teacher_unlocked_ids,
        )
        effective_strand = (
            bp_override_strand
            if bp_override_strand is not None
            else target_node.macro_strand
        )
        is_teacher_unlocked = (
            target_node.id in teacher_unlocked_ids
            and target_node.grade <= ceilings.get(effective_strand, 12)
        )
        incomplete_prereq_ids = _get_incomplete_prerequisite_ids(
            graph, target_node.id, states, compiled_only=True
        )
        due_review_ids = get_due_review_node_ids(
            graph, states, ceilings, server_now, compiled_only=True
        )
        target_state = states.get(target_node.id)
        is_due_review = (
            target_state is not None
            and target_state.status == NodeStatusEnum.MASTERED.value
            and target_node.id in due_review_ids
        )
        if is_due_review:
            c_level = (
                max(1, min(4, cognitive_level))
                if cognitive_level is not None
                else 3
            )
            resolved_task_type = "REVIEW"
        else:
            c_level = max(1, min(4, cognitive_level if cognitive_level is not None else 1))
            resolved_task_type = "LESSON"
        seen_latex = await _load_seen_problem_latex(
            db, learner_id, target_node.id, c_level
        )
        (
            last_tid,
            last_tpl,
            last_stem,
            last_nums,
            next_pool_seq,
        ) = await _load_last_served_in_pool(db, learner_id, target_node.id, c_level)
        bundle = _generate_deduped_bundle(
            target_node,
            c_level,
            seed,
            seen_latex,
            extra_avoid=last_stem,
            required_sub_variant=sub_variant,
            avoid_task_id=None if sub_variant else last_tid,
            avoid_template_key=None if sub_variant else last_tpl,
            avoid_prompt_numbers=last_nums,
        )
        session_row = _create_active_session_from_bundle(
            learner_id=learner_id,
            bundle=bundle,
            fsm_state=FSMStateEnum.S0_ACTIVE,
            is_due_review_session=is_due_review,
            pool_seq=next_pool_seq,
        )
        db.add(session_row)
        await db.flush()

        return _build_practice_next_response(
            graph=graph,
            target_node=target_node,
            bundle=bundle,
            problem_instance_id=session_row.problem_instance_id,
            fsm_state=FSMStateEnum.S0_ACTIVE,
            strand_ceiling_status={},
            seed=seed,
            task_type=resolved_task_type,
            is_spaced_repetition_review=is_due_review,
            teacher_unlocked=is_teacher_unlocked,
            incomplete_prerequisite_ids=incomplete_prereq_ids,
        )

    decision = select_next_practice_node(
        graph, states, ceilings, server_now, compiled_only=True
    )

    if decision.selected_node_id is None:
        return PracticeNextResponse(
            problem_instance_id=None,
            node_id=None,
            macro_strand=None,
            cognitive_level=2,
            fsm_state=FSMStateEnum.COMPLETED,
            prompt_sa_latex=None,
            task_type="LESSON",
            is_spaced_repetition_review=False,
            strand_ceiling_status=decision.strand_statuses,
        )

    routed_node_id = decision.selected_node_id
    target_node = graph.get_node(routed_node_id)
    if decision.is_spaced_repetition_review:
        routed_level = decision.cognitive_level
        resolved_task_type = "REVIEW"
    else:
        kp_map = await _load_kp_mastery(db, learner_id, [routed_node_id])
        routed_level = _first_unmastered_kp(kp_map.get(routed_node_id))
        resolved_task_type = "LESSON"
    seen_latex = await _load_seen_problem_latex(
        db, learner_id, target_node.id, routed_level
    )
    (
        last_tid,
        last_tpl,
        last_stem,
        last_nums,
        next_pool_seq,
    ) = await _load_last_served_in_pool(db, learner_id, target_node.id, routed_level)
    bundle = _generate_deduped_bundle(
        target_node,
        routed_level,
        seed,
        seen_latex,
        extra_avoid=last_stem,
        avoid_task_id=last_tid,
        avoid_template_key=last_tpl,
        avoid_prompt_numbers=last_nums,
    )
    session_row = _create_active_session_from_bundle(
        learner_id=learner_id,
        bundle=bundle,
        fsm_state=FSMStateEnum.S0_ACTIVE,
        is_due_review_session=decision.is_spaced_repetition_review,
        pool_seq=next_pool_seq,
    )
    db.add(session_row)
    await db.flush()

    routed_bp_strand = (
        graph.get_blueprint_node(target_node.id).node.macro_strand
        if graph.has_blueprint_node(target_node.id)
        else target_node.macro_strand
    )
    routed_teacher_unlocked = (
        target_node.id in teacher_unlocked_ids
        and target_node.grade <= ceilings.get(routed_bp_strand, 12)
    )
    routed_incomplete_prereqs = _get_incomplete_prerequisite_ids(
        graph, target_node.id, states, compiled_only=True
    )

    return _build_practice_next_response(
        graph=graph,
        target_node=target_node,
        bundle=bundle,
        problem_instance_id=session_row.problem_instance_id,
        fsm_state=FSMStateEnum.S0_ACTIVE,
        strand_ceiling_status=decision.strand_statuses,
        seed=seed,
        task_type=resolved_task_type,
        is_spaced_repetition_review=decision.is_spaced_repetition_review,
        teacher_unlocked=routed_teacher_unlocked,
        incomplete_prerequisite_ids=routed_incomplete_prereqs,
    )


async def submit_practice_attempt(
    payload: PracticeSubmitRequest,
    graph: ImmutableCAPSGraph,
    db: AsyncSession,
    *,
    server_received_at: datetime | None = None,
    current_user: AuthenticatedUser | None = None,
) -> tuple[PracticeSubmitResponse, bool]:
    """Server-authoritative grading, Misconception Diagnostics, Socratic Sub-Steps, and FIRe/FSRS."""
    profile = await db.get(Profile, payload.learner_id)
    if (
        profile is None
        and not get_settings().effective_require_auth
        and _is_inspector_learner(payload.learner_id)
    ):
        suffix = str(payload.learner_id)[-1]
        label_map = {
            "1": "Learner 1 (Primary)",
            "2": "Learner 2 (LAN Tester)",
            "3": "Learner 3 (Sandbox)",
        }
        profile = Profile(
            id=payload.learner_id,
            display_name=label_map.get(
                suffix, f"Learner ({str(payload.learner_id)[-4:]})"
            ),
            enrolled_grade=9,
            total_xp=0,
            placement_completed=False,
        )
        db.add(profile)
        await db.flush()

    if profile is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Learner profile {payload.learner_id} not found",
        )

    server_now = server_received_at if server_received_at is not None else utc_now()
    if server_now.tzinfo is None:
        server_now = server_now.replace(tzinfo=UTC)

    existing_event = await db.get(FSRSReviewEvent, payload.event_id)
    if existing_event is not None:
        return (
            PracticeSubmitResponse(
                event_id=existing_event.event_id,
                evaluation_status=EvaluationStatusEnum(
                    existing_event.evaluation_status
                ),
                is_correct=(
                    existing_event.evaluation_status
                    == EvaluationStatusEnum.CORRECT.value
                ),
                fsm_state=FSMStateEnum(existing_event.fsm_state),
                feedback_sa_latex="Duplicate submission event (idempotently acknowledged).",
                xp_delta=existing_event.xp_awarded,
                total_xp=profile.total_xp,
                counted_for_mastery=False,
                sub_step_verified=False,
                used_slip_retry=bool(existing_event.used_slip_retry),
            ),
            True,
        )

    session_row = await db.get(ActiveProblemSession, payload.problem_instance_id)
    if session_row is None or session_row.learner_id != payload.learner_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Active problem session {payload.problem_instance_id} not found",
        )

    expires_at = session_row.expires_at
    if expires_at is not None and expires_at.tzinfo is None:
        expires_at = expires_at.replace(tzinfo=UTC)
    if (
        session_row.fsm_state == FSMStateEnum.COMPLETED.value
        or (expires_at is not None and expires_at <= server_now)
    ):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Practice session is already completed or expired.",
        )

    ov_result = await db.execute(
        select(LearnerStrandOverride).where(
            LearnerStrandOverride.learner_id == payload.learner_id
        )
    )
    overrides = list(ov_result.scalars().all())
    ceilings = get_effective_grade_ceilings(profile.enrolled_grade, overrides)
    states = await _load_or_init_learner_states(db, graph, payload.learner_id, ceilings)
    teacher_unlocked_ids = await _load_teacher_unlocked_node_ids(
        db, profile.enrolled_grade, profile.cohort_key
    )

    node_record = graph.get_node(session_row.node_id)
    bp_override_strand = (
        graph.get_blueprint_node(session_row.node_id).node.macro_strand
        if graph.has_blueprint_node(session_row.node_id)
        else None
    )
    _enforce_node_access_guard(
        learner_id=payload.learner_id,
        node=node_record,
        states=states,
        ceilings=ceilings,
        macro_strand_override=bp_override_strand,
        current_user=current_user,
        teacher_unlocked_node_ids=teacher_unlocked_ids,
    )
    node_state = states[session_row.node_id]

    prior_fsm_state = FSMStateEnum(session_row.fsm_state)
    prior_error_count = int(session_row.error_count_in_state)
    was_already_mastered = node_state.status == NodeStatusEnum.MASTERED.value
    was_due_review_now = _is_mastered_node_due_for_review(node_state, server_now)

    sol_data = dict(session_row.canonical_solution_server_only)
    is_due_recovery_chain = bool(
        sol_data.get("is_due_review_session")
        and session_row.parent_problem_id is not None
        and prior_fsm_state
        in {FSMStateEnum.S3_TRANSFER_PROBLEM, FSMStateEnum.S4_DOWNGRADE_L1}
    )
    expected_arity = int(sol_data.get("expected_arity", 1))
    expect_integer = bool(sol_data.get("expect_integer", False))
    canonical_strs: list[str] = list(sol_data.get("canonical_expr_strings", []))
    misconception_map: dict[str, str] = dict(
        sol_data.get("misconception_diagnostics") or {}
    )
    expected_reason_code: str | None = sol_data.get("expected_reason_code")
    socratic_steps: list[dict] = list(sol_data.get("socratic_steps", []))
    required_form = RequiredASTForm(session_row.required_ast_form)
    grading_mode_str: str = str(sol_data.get("grading_mode") or GradingMode.SYMBOLIC_EXACT.value)
    ui_input_type_str: str = str(sol_data.get("ui_input_type") or "math_input")
    rounding_cfg: dict | None = sol_data.get("rounding")
    part_grading_modes: list[str] | None = sol_data.get("part_grading_modes")
    correct_option_id: str | None = sol_data.get("correct_option_id")

    eval_status: EvaluationStatusEnum
    feedback_msg: str
    verified_proof: VerifiedEuclideanProofLine | None = None
    has_specific_misconception = False
    has_working_steps_required = False
    line_diagnostics_out: list[LineDiagnosticResponse] | None = None
    error_category_out: str | None = None
    anchor_results_out: list[SketchAnchorResult] | None = None

    raw_sketch_task = sol_data.get("sketch_task")
    is_sketch_session = bool(
        raw_sketch_task
        and (
            sol_data.get("response_type") == "sketch_with_self_check"
            or ui_input_type_str == "sketch_with_self_check"
        )
    )
    sketch_task_obj = (
        SketchTaskSpec.model_validate(raw_sketch_task) if is_sketch_session else None
    )
    logged_raw_input = payload.raw_input
    if is_sketch_session and not logged_raw_input.strip() and payload.anchor_answers:
        logged_raw_input = " | ".join(
            f"({a.x} ; {a.y})" for a in payload.anchor_answers
        )

    is_mcq_question = _is_mcq_question(
        ui_input_type_str, node_record.assessment_modality.value
    )
    requested_slip_retry = bool(
        payload.is_slip_retry or payload.retry_mode == "slip_retry"
    )
    is_attempt1_fresh = (
        prior_fsm_state in _ATTEMPT1_FRESH_FSM_STATES
        and prior_error_count == 0
    )
    effective_slip_retry = bool(
        requested_slip_retry
        and not is_mcq_question
        and prior_fsm_state
        in {
            FSMStateEnum.S0_ACTIVE,
            FSMStateEnum.S1_SOCRATIC_RETRY,
            FSMStateEnum.S3_TRANSFER_PROBLEM,
            FSMStateEnum.S4_DOWNGRADE_L1,
        }
        and bool(session_row.slip_retry_available)
        and not bool(session_row.used_slip_retry)
    )
    is_implicit_step_retry = bool(
        prior_fsm_state in _ATTEMPT1_FRESH_FSM_STATES
        and prior_error_count > 0
        and not effective_slip_retry
    )

    is_direct_opted_out = is_direct_final_answer_opted_out(
        node_id=session_row.node_id,
        task_id=sol_data.get("task_id"),
        statement_reason_spec=sol_data.get("statement_reason_spec"),
        assessment_modality=node_record.assessment_modality.value,
    )
    allow_direct = (
        is_attempt1_fresh or effective_slip_retry
    ) and not is_direct_opted_out
    if effective_slip_retry or is_attempt1_fresh:
        grading_fsm_state = FSMStateEnum.S0_ACTIVE.value
    elif is_implicit_step_retry:
        grading_fsm_state = FSMStateEnum.S1_SOCRATIC_RETRY.value
    else:
        grading_fsm_state = prior_fsm_state.value

    raw_retry_spec = sol_data.get("retry_working_spec") or (
        session_row.seed_parameters.get("retry_working_spec")
        if isinstance(session_row.seed_parameters, dict)
        else None
    )
    use_spec_grader = (
        grading_mode_str != GradingMode.SYMBOLIC_EXACT.value
        or ui_input_type_str != "math_input"
        or bool(raw_retry_spec)
        or any("=" in str(c) for c in canonical_strs)
        or is_transformation_mapping_rule_target(canonical_strs)
        or is_geometry_angle_math_task(
            canonical_strs,
            task_id=sol_data.get("task_id"),
            seed_parameters=session_row.seed_parameters,
        )
    )

    target_exprs: tuple[sympy.Expr, ...] = ()
    if not use_spec_grader:
        target_parse = parse_sa_input(
            "; ".join(canonical_strs),
            expected_arity=len(canonical_strs),
        )
        target_exprs = target_parse.parsed_items or ()

    malformed_nudge = _detect_malformed_input(
        raw_input=payload.raw_input,
        ui_input_type=ui_input_type_str,
        grading_mode=grading_mode_str,
        canonical_strs=canonical_strs,
        mc_options=sol_data.get("mc_options"),
        is_sketch_session=is_sketch_session,
        anchor_answers=payload.anchor_answers,
        node_grade=int(getattr(node_record, "grade", 9)),
        node_id=session_row.node_id,
    )

    if payload.raw_input.strip() == "SKIPPED_DIAGNOSTIC":
        eval_status = EvaluationStatusEnum.INCORRECT
        feedback_msg = (
            "No problem — let's break this down step by step using the guided hint below."
        )
    elif malformed_nudge is not None:
        eval_status = EvaluationStatusEnum.FORMAT_INTERCEPT
        feedback_msg = malformed_nudge
    elif is_sketch_session and sketch_task_obj is not None:
        sketch_outcome = grade_sketch_anchors(
            sketch_task_obj,
            anchor_answers=payload.anchor_answers,
            raw_input=payload.raw_input,
        )
        anchor_results_out = sketch_outcome.anchor_results
        if sketch_outcome.is_correct:
            eval_status = EvaluationStatusEnum.CORRECT
            feedback_msg = sketch_outcome.feedback_sa_latex
        else:
            eval_status = EvaluationStatusEnum.INCORRECT
            has_specific_misconception = True
            feedback_msg = sketch_outcome.feedback_sa_latex
            error_category_out = sketch_outcome.misconception_code
    elif use_spec_grader:
        spec_outcome = grade_submission(
            raw_input=payload.raw_input,
            target_answers=canonical_strs,
            grading_mode=grading_mode_str,
            required_form=required_form,
            rounding=rounding_cfg,
            ui_input_type=ui_input_type_str,
            correct_option_id=correct_option_id,
            mc_options=sol_data.get("mc_options"),
            part_grading_modes=part_grading_modes,
            task_id=sol_data.get("task_id"),
            seed_parameters=session_row.seed_parameters,
            statement_reason_spec=sol_data.get("statement_reason_spec"),
            accepted_setups=sol_data.get("accepted_setups"),
            accepted_reasons=sol_data.get("accepted_reasons"),
            fsm_state=grading_fsm_state,
            retry_working_spec=raw_retry_spec,
            allow_direct_final_answer=allow_direct,
            node_id=session_row.node_id,
            assessment_modality=node_record.assessment_modality.value,
        )
        if spec_outcome.is_correct:
            eval_status = EvaluationStatusEnum.CORRECT
            feedback_msg = "Correct!"
        elif spec_outcome.reason == "FORMAT_INTERCEPT":
            eval_status = EvaluationStatusEnum.FORMAT_INTERCEPT
            feedback_msg = (
                spec_outcome.detail_message or "Use South African CAPS notation."
            )
        elif spec_outcome.reason in {"MISSING_DEGREE_SYMBOL", "WORKING_STEPS_REQUIRED"}:
            eval_status = EvaluationStatusEnum.INCORRECT
            has_specific_misconception = True
            if spec_outcome.reason == "WORKING_STEPS_REQUIRED":
                has_working_steps_required = True
            feedback_msg = (
                spec_outcome.detail_message
                or "Check your working steps and include the degree symbol (°) on angle answers."
            )
        else:
            eval_status = EvaluationStatusEnum.INCORRECT
            trap_raw_input = payload.raw_input
            selected_opt_id_key: str | None = None
            if ui_input_type_str == "single_select_mcq":
                raw_opt_key = payload.raw_input.strip().upper()
                for opt in sol_data.get("mc_options") or []:
                    opt_id_s = str(opt.get("option_id", "")).strip()
                    opt_lbl_s = str(opt.get("label_sa_latex", "")).strip()
                    if opt_id_s.upper() == raw_opt_key or opt_lbl_s.lower() == payload.raw_input.strip().lower():
                        trap_raw_input = opt_lbl_s or payload.raw_input
                        selected_opt_id_key = opt_id_s
                        break
            spec_trap_msg = evaluate_trap_diagnostics(
                sol_data.get("trap_diagnostics_spec"),
                task_id=sol_data.get("task_id"),
                raw_input=trap_raw_input,
                seed_parameters=session_row.seed_parameters,
            )
            scope_probe_msg = detect_off_grade_caps_probe(payload.raw_input)
            if scope_probe_msg is not None:
                has_specific_misconception = True
                feedback_msg = scope_probe_msg
            elif spec_trap_msg is not None:
                has_specific_misconception = True
                feedback_msg = spec_trap_msg
            else:
                raw_key = payload.raw_input.strip()
                matched_misc_key = next(
                    (
                        cand
                        for cand in (raw_key, selected_opt_id_key, trap_raw_input.strip())
                        if cand and cand in misconception_map
                    ),
                    None,
                )
                if matched_misc_key is not None:
                    has_specific_misconception = True
                    feedback_msg = misconception_map[matched_misc_key]
                else:
                    feedback_msg = _simplify_efal_feedback(
                        spec_outcome.detail_message
                        or "Not quite — check your numbers and working, then try again."
                    )

            if ui_input_type_str == "multi_line_steps":
                submitted_lines = _split_multi_line_steps(payload.raw_input)
                if len(submitted_lines) >= 2 and scope_probe_msg is None:
                    diag_list = evaluate_multiline_diagnostics(
                        submitted_lines,
                        canonical_strs,
                        task_id=sol_data.get("task_id"),
                        seed_parameters=session_row.seed_parameters,
                    )
                    line_diagnostics_out = [
                        LineDiagnosticResponse(**asdict(d)) for d in diag_list
                    ]
                    first_bad = next(
                        (d for d in diag_list if d.status == "incorrect"), None
                    ) or next((d for d in diag_list if d.status == "incomplete"), None)
                    if first_bad is not None:
                        is_earlier_line_root_cause = (
                            first_bad.line_index < len(submitted_lines) - 1
                            and first_bad.error_category is not None
                        )
                        is_retry_targeted_socratic = (
                            grading_fsm_state
                            in {
                                FSMStateEnum.S1_SOCRATIC_RETRY.value,
                                FSMStateEnum.S2_SOCRATIC_GUIDED.value,
                            }
                            and first_bad.error_category is not None
                        )
                        if (
                            not has_specific_misconception
                            or is_earlier_line_root_cause
                            or is_retry_targeted_socratic
                        ):
                            feedback_msg = first_bad.feedback_sa_latex
                            error_category_out = first_bad.error_category
                            if first_bad.error_category is not None:
                                has_specific_misconception = True
                        elif error_category_out is None:
                            error_category_out = first_bad.error_category
                elif (
                    len(submitted_lines) == 1
                    and not has_specific_misconception
                    and canonical_strs
                    and spec_outcome.reason == "VALUE_MISMATCH"
                ):
                    prompt_latex_ctx = sol_data.get("prompt_sa_latex")
                    problem_ctx = extract_problem_expression_context(
                        str(prompt_latex_ctx or ""),
                        session_row.seed_parameters,
                    )
                    socratic_diff = diagnose_socratic_error_diff(
                        submitted_lines[0],
                        canonical_strs[-1],
                        previous_valid_raw=problem_ctx,
                        prompt_context=prompt_latex_ctx,
                    )
                    if socratic_diff is not None:
                        feedback_msg = socratic_diff.socratic_question_sa_latex
                        error_category_out = socratic_diff.error_category
                        has_specific_misconception = True
            elif (
                ui_input_type_str == "math_input"
                and not has_specific_misconception
                and canonical_strs
                and spec_outcome.reason == "VALUE_MISMATCH"
            ):
                prompt_latex_ctx = sol_data.get("prompt_sa_latex")
                problem_ctx = extract_problem_expression_context(
                    str(prompt_latex_ctx or ""),
                    session_row.seed_parameters,
                )
                socratic_diff = diagnose_socratic_error_diff(
                    payload.raw_input.strip(),
                    canonical_strs[-1],
                    previous_valid_raw=problem_ctx,
                    prompt_context=prompt_latex_ctx,
                )
                if socratic_diff is not None:
                    feedback_msg = socratic_diff.socratic_question_sa_latex
                    error_category_out = socratic_diff.error_category
                    has_specific_misconception = True
    elif (
        node_record.assessment_modality
        == AssessmentModalityEnum.EUCLIDEAN_INLINE_PROOF
    ):
        rhs_text = payload.raw_input.split("=")[-1].strip()
        try:
            parse_res = parse_sa_input(rhs_text, expected_arity=1)
        except ValueError as exc:
            parse_res = None
            feedback_msg = _friendly_parse_error(rhs_text, exc, session_row.node_id)

        if parse_res is not None and parse_res.is_format_intercept:
            eval_status = EvaluationStatusEnum.FORMAT_INTERCEPT
            feedback_msg = (
                parse_res.format_hint_message or "Use South African CAPS notation."
            )
        elif parse_res is None:
            eval_status = (
                EvaluationStatusEnum.INCORRECT
                if detect_off_grade_caps_probe(rhs_text) is not None
                else EvaluationStatusEnum.FORMAT_INTERCEPT
            )
        else:
            outcome = grade_proof_line(
                raw_statement=payload.raw_input,
                selected_reason_code=payload.reason_code,
                expected_ast=target_exprs[0],
                expected_reason_code=expected_reason_code or "",
            )
            if outcome.is_correct:
                eval_status = EvaluationStatusEnum.CORRECT
                reason_code = expected_reason_code or "ANGLE_AT_CENTRE"
                stmt_latex = (
                    r"\hat{A}_1 = \hat{D}_1"
                    if reason_code == "ALT_ANGLES_PARALLEL"
                    else r"\hat{O}_1 = 2\hat{C}"
                )
                rendered_line = render_single_line_proof_step(stmt_latex, reason_code)
                verified_proof = VerifiedEuclideanProofLine(
                    line_number=1,
                    statement_latex=stmt_latex,
                    reason_display_sa=f"[{DBE_REASONS.get(reason_code, reason_code)}]",
                    rendered_single_line_latex=rendered_line,
                )
                feedback_msg = f"Correct single-line proof step: ${rendered_line}$"
            else:
                eval_status = EvaluationStatusEnum.INCORRECT
                feedback_msg = (
                    outcome.detail_message or "Incorrect proof statement or reason."
                )
    else:
        cleaned_input = payload.raw_input.strip()
        if expected_arity == 1:
            m_eq = _LEADING_VAR_EQ_RE.match(cleaned_input)
            if m_eq:
                cleaned_input = m_eq.group(1).strip()
            else:
                m_trail = _TRAILING_VAR_EQ_RE.match(cleaned_input)
                if m_trail:
                    cleaned_input = m_trail.group(1).strip()
        if required_form == RequiredASTForm.SCIENTIFIC_NOTATION:
            cleaned_input = normalize_scientific_input(cleaned_input)

        try:
            parse_res = parse_sa_input(
                cleaned_input,
                expected_arity=expected_arity,
                expect_integer=expect_integer,
                allow_decimal_point=False,
            )
        except ValueError as exc:
            parse_res = None
            eval_status = (
                EvaluationStatusEnum.INCORRECT
                if detect_off_grade_caps_probe(cleaned_input) is not None
                else EvaluationStatusEnum.FORMAT_INTERCEPT
            )
            feedback_msg = _friendly_parse_error(
                cleaned_input, exc, session_row.node_id
            )

        if parse_res is not None:
            if parse_res.is_format_intercept:
                eval_status = EvaluationStatusEnum.FORMAT_INTERCEPT
                feedback_msg = (
                    parse_res.format_hint_message or "Use South African CAPS notation."
                )
            else:
                user_items = parse_res.parsed_items or ()
                guard_outcome = validate_raw_symbolic_guards(
                    cleaned_input,
                    required_form=required_form,
                    task_id=sol_data.get("task_id"),
                    parsed_exprs=user_items,
                )
                if guard_outcome is not None:
                    outcome = guard_outcome
                else:
                    outcome = verify_symbolic_equivalence(
                        user_exprs=user_items,
                        target_exprs=target_exprs,
                        required_form=required_form,
                    )
                if outcome.is_correct:
                    eval_status = EvaluationStatusEnum.CORRECT
                    feedback_msg = "Correct!"
                else:
                    spec_trap_msg = evaluate_trap_diagnostics(
                        sol_data.get("trap_diagnostics_spec"),
                        task_id=sol_data.get("task_id"),
                        raw_input=payload.raw_input,
                        seed_parameters=session_row.seed_parameters,
                    )
                    matched_misconception_msg: str | None = None
                    if spec_trap_msg is None and len(user_items) == 1:
                        matched_misconception_msg = match_student_misconception(
                            user_items[0], misconception_map
                        )

                    if spec_trap_msg is not None:
                        eval_status = EvaluationStatusEnum.INCORRECT
                        has_specific_misconception = True
                        feedback_msg = spec_trap_msg
                    elif matched_misconception_msg is not None:
                        eval_status = EvaluationStatusEnum.INCORRECT
                        has_specific_misconception = True
                        feedback_msg = _simplify_efal_feedback(
                            matched_misconception_msg
                        )
                    else:
                        matched_sub_step = False
                        if (
                            not effective_slip_retry
                            and grading_fsm_state
                            in {
                                FSMStateEnum.S1_SOCRATIC_RETRY.value,
                                FSMStateEnum.S2_SOCRATIC_GUIDED.value,
                            }
                            and socratic_steps
                            and len(user_items) == 1
                        ):
                            cur_idx = min(
                                int(session_row.socratic_step_index),
                                len(socratic_steps) - 1,
                            )
                            sub_expr_strs = list(
                                socratic_steps[cur_idx].get(
                                    "expected_sub_answer_exprs", []
                                )
                            )
                            canonical_set = set(canonical_strs)
                            for sub_str in sub_expr_strs:
                                if sub_str in canonical_set:
                                    continue
                                try:
                                    sub_parse = parse_sa_input(
                                        sub_str, expected_arity=1
                                    )
                                    if sub_parse.parsed_items:
                                        sub_check = verify_symbolic_equivalence(
                                            user_exprs=user_items,
                                            target_exprs=sub_parse.parsed_items,
                                            required_form=RequiredASTForm.ANY_EQUIVALENT,
                                        )
                                        if sub_check.is_correct:
                                            matched_sub_step = True
                                            break
                                except ValueError:
                                    continue

                        if matched_sub_step:
                            next_idx = min(
                                int(session_row.socratic_step_index) + 1,
                                len(socratic_steps) - 1,
                            )
                            session_row.socratic_step_index = next_idx
                            session_row.fsm_state = (
                                FSMStateEnum.S2_SOCRATIC_GUIDED.value
                            )
                            next_hint_str = str(
                                socratic_steps[next_idx].get("hint_sa_latex", "")
                            )
                            await db.flush()
                            return (
                                PracticeSubmitResponse(
                                    event_id=payload.event_id,
                                    evaluation_status=EvaluationStatusEnum.FORMAT_INTERCEPT,
                                    fsm_state=FSMStateEnum.S2_SOCRATIC_GUIDED,
                                    feedback_sa_latex=(
                                        f"**Spot on!** That intermediate step $( {cleaned_input} )$ is correct. "
                                        f"Now use the final step below to write the complete simplified expression."
                                    ),
                                    socratic_prompt=next_hint_str,
                                    xp_delta=0,
                                    total_xp=profile.total_xp,
                                    counted_for_mastery=False,
                                    sub_step_verified=True,
                                ),
                                False,
                            )

                        eval_status = EvaluationStatusEnum.INCORRECT
                        if outcome.reason == "VALUE_MISMATCH":
                            off_by_one_msg = (
                                _off_by_one_exponent_feedback(
                                    sol_data.get("prompt_sa_latex"), user_items[0]
                                )
                                if session_row.node_id in EXPONENTIAL_EQUATION_NODE_IDS
                                and len(user_items) == 1
                                else None
                            )
                            if off_by_one_msg is not None:
                                has_specific_misconception = True
                                feedback_msg = off_by_one_msg
                            elif (
                                session_row.node_id in SCI_NOTATION_NODE_IDS
                                and required_form == RequiredASTForm.SCIENTIFIC_NOTATION
                                and len(user_items) == 1
                                and len(target_exprs) == 1
                            ):
                                u_sci = _extract_sci_parts(user_items[0])
                                t_sci = _extract_sci_parts(target_exprs[0])
                                if (
                                    u_sci is not None
                                    and t_sci is not None
                                    and abs(u_sci[0] - t_sci[0]) <= 1e-9
                                    and u_sci[1] != t_sci[1]
                                ):
                                    has_specific_misconception = True
                                    feedback_msg = "Your front number is right, but recount how many places the comma moved."
                                else:
                                    prompt_latex_ctx = sol_data.get("prompt_sa_latex")
                                    problem_ctx = extract_problem_expression_context(
                                        str(prompt_latex_ctx or ""),
                                        session_row.seed_parameters,
                                    )
                                    socratic_diff = (
                                        diagnose_socratic_error_diff(
                                            cleaned_input,
                                            canonical_strs[-1],
                                            previous_valid_raw=problem_ctx,
                                            prompt_context=prompt_latex_ctx,
                                        )
                                        if canonical_strs and expected_arity == 1
                                        else None
                                    )
                                    if socratic_diff is not None:
                                        has_specific_misconception = True
                                        feedback_msg = (
                                            socratic_diff.socratic_question_sa_latex
                                        )
                                        error_category_out = socratic_diff.error_category
                                    else:
                                        feedback_msg = "Not quite — check your numbers and working, then try again."
                            else:
                                prompt_latex_ctx = sol_data.get("prompt_sa_latex")
                                problem_ctx = extract_problem_expression_context(
                                    str(prompt_latex_ctx or ""),
                                    session_row.seed_parameters,
                                )
                                socratic_diff = (
                                    diagnose_socratic_error_diff(
                                        cleaned_input,
                                        canonical_strs[-1],
                                        previous_valid_raw=problem_ctx,
                                        prompt_context=prompt_latex_ctx,
                                    )
                                    if canonical_strs and expected_arity == 1
                                    else None
                                )
                                if socratic_diff is not None:
                                    has_specific_misconception = True
                                    feedback_msg = (
                                        socratic_diff.socratic_question_sa_latex
                                    )
                                    error_category_out = socratic_diff.error_category
                                else:
                                    feedback_msg = "Not quite — check your numbers and working, then try again."
                        else:
                            feedback_msg = _simplify_efal_feedback(
                                outcome.detail_message
                                or "Not quite — check your numbers and working, then try again."
                            )

    client_ts = payload.client_timestamp
    if client_ts.tzinfo is None:
        client_ts = client_ts.replace(tzinfo=UTC)

    is_hint_assisted = bool(
        payload.hint_assisted
        or payload.reason_code == HINT_ASSISTED_REASON_CODE
    )

    # A hint revealed before a correct S0 or S3 attempt makes the pass assisted: it is
    # handled as a scaffolded pass (5 XP, no streak credit, fresh transfer rep follows)
    # without colliding with DBE Euclidean proof reason_codes.
    if (
        eval_status == EvaluationStatusEnum.CORRECT
        and is_hint_assisted
        and prior_fsm_state
        in {FSMStateEnum.S0_ACTIVE, FSMStateEnum.S3_TRANSFER_PROBLEM}
    ):
        policy = get_mastery_policy_for_node(session_row.node_id)
        if policy is not None:
            node_state.consecutive_unassisted_passes = policy.apply_miss(
                node_state.consecutive_unassisted_passes or 0
            )
        else:
            node_state.consecutive_unassisted_passes = 0
        prior_fsm_state = FSMStateEnum.S1_SOCRATIC_RETRY
        session_row.fsm_state = FSMStateEnum.S1_SOCRATIC_RETRY.value
        session_row.error_count_in_state = 1
        prior_error_count = 1

    prior_kp_state = (
        (await _load_kp_mastery(db, payload.learner_id, [session_row.node_id]))
        .get(session_row.node_id, {})
        .get(int(session_row.cognitive_level))
    )

    prior_earnest_wrong_attempts = int(sol_data.get("earnest_wrong_attempts") or 0)
    is_earnest_wrong_math = bool(
        eval_status == EvaluationStatusEnum.INCORRECT
        and not has_working_steps_required
    )
    next_earnest_wrong_attempts = (
        prior_earnest_wrong_attempts + 1
        if is_earnest_wrong_math
        else prior_earnest_wrong_attempts
    )

    has_actionable_line_diagnostics = bool(
        line_diagnostics_out
        and any(d.status in {"incorrect", "incomplete"} for d in line_diagnostics_out)
    )
    # Turn 3 earnest struggle cap: after 3 genuine mathematical misses on the same question,
    # break the deadlock with a worked step-through and fresh twin (0 XP, 0 mastery).
    allow_guided_correction = bool(
        has_working_steps_required
        or (has_actionable_line_diagnostics and next_earnest_wrong_attempts < 3)
    )

    effective_slip_retry_fsm = bool(
        effective_slip_retry
        and not (eval_status == EvaluationStatusEnum.CORRECT and is_hint_assisted)
    )
    can_offer_slip = bool(
        is_attempt1_fresh
        and eval_status == EvaluationStatusEnum.INCORRECT
        and not is_mcq_question
        and payload.raw_input.strip() != "SKIPPED_DIAGNOSTIC"
        and not bool(session_row.used_slip_retry)
    )

    fsm_result = advance_perseverance_fsm(
        session=session_row,
        node_state=node_state,
        eval_status=eval_status,
        graph=graph,
        ancestor_states=states,
        review_time=server_now,
        total_socratic_steps=max(1, len(socratic_steps)),
        guided_retry_in_streak=bool(prior_kp_state and prior_kp_state.guided_retry),
        allow_guided_correction=allow_guided_correction,
        is_slip_retry=effective_slip_retry_fsm,
        offer_slip_retry=can_offer_slip,
    )

    # Policy 1: Capped 1-Slip Retry Fork session bookkeeping
    event_used_slip_retry = False
    if eval_status == EvaluationStatusEnum.FORMAT_INTERCEPT:
        # Zero-penalty SA CAPS notation intercept: preserve existing slip availability.
        event_used_slip_retry = False
    elif can_offer_slip:
        session_row.slip_retry_available = True
        session_row.used_slip_retry = False
    elif effective_slip_retry:
        session_row.slip_retry_available = False
        session_row.used_slip_retry = True
        event_used_slip_retry = True
    else:
        # Learner proceeded via Path A (step by step), MCQ, or moved past Attempt 1.
        session_row.slip_retry_available = False

    resp_slip_retry_available = bool(
        session_row.slip_retry_available and not is_mcq_question
    )
    resp_retry_fork_active = bool(resp_slip_retry_available and can_offer_slip)
    resp_used_slip_retry = bool(session_row.used_slip_retry)
    resp_slip_retry_banner = (
        SLIP_RETRY_BANNER if resp_slip_retry_available else None
    )

    # Preserve MASTERED status if the learner was already mastered and is practicing/testing
    if was_already_mastered and node_state.status != NodeStatusEnum.MASTERED.value:
        node_state.status = NodeStatusEnum.MASTERED.value

    # XP Anti-Farming Guard: award full XP for unmastered progression, honest Socratic
    # recoveries on unmastered nodes, and genuinely due spaced-repetition reviews (including
    # a due review's recovery chain). Award 0 XP for voluntary non-due replays of already-mastered nodes.
    if was_already_mastered and not (was_due_review_now or is_due_recovery_chain):
        effective_xp_awarded = 0
    else:
        effective_xp_awarded = fsm_result.xp_awarded

    profile.total_xp += effective_xp_awarded

    counted_for_mastery = bool(
        eval_status == EvaluationStatusEnum.CORRECT
        and not is_hint_assisted
        and prior_fsm_state
        in {FSMStateEnum.S0_ACTIVE, FSMStateEnum.S3_TRANSFER_PROBLEM}
        and prior_error_count == 0
    )

    persisted_response_time_ms = (
        int(payload.response_time_ms) if payload.response_time_ms is not None else 0
    )
    bp_record = (
        graph.get_blueprint_node(session_row.node_id)
        if graph.has_blueprint_node(session_row.node_id)
        else None
    )
    target_seconds_per_item = (
        bp_record.target_seconds_per_item if bp_record is not None else None
    )
    logger.info(
        "practice_submit_telemetry event_id=%s learner_id=%s node_id=%s cognitive_level=%s "
        "evaluation_status=%s used_slip_retry=%s response_time_ms=%s target_seconds_per_item=%s",
        payload.event_id,
        payload.learner_id,
        session_row.node_id,
        session_row.cognitive_level,
        eval_status.value,
        event_used_slip_retry,
        payload.response_time_ms,
        target_seconds_per_item,
    )

    review_event = FSRSReviewEvent(
        event_id=payload.event_id,
        learner_id=payload.learner_id,
        node_id=session_row.node_id,
        problem_instance_id=session_row.problem_instance_id,
        cognitive_level=session_row.cognitive_level,
        fsm_state=fsm_result.next_fsm_state.value,
        raw_input=logged_raw_input,
        evaluation_status=eval_status.value,
        fsrs_rating=fsm_result.fsrs_rating,
        xp_awarded=effective_xp_awarded,
        hint_assisted=is_hint_assisted,
        used_slip_retry=event_used_slip_retry,
        response_time_ms=persisted_response_time_ms,
        client_timestamp=client_ts,
        server_received_at=server_now,
    )
    db.add(review_event)

    node_mastered = False
    if eval_status == EvaluationStatusEnum.CORRECT:
        await db.flush()
        node_kp_states = (
            (await _load_kp_mastery(db, payload.learner_id, [session_row.node_id]))
            .get(session_row.node_id, {})
        )
        node_mastered = all(
            node_kp_states.get(kp) is not None and node_kp_states[kp].mastered
            for kp in (1, 2, 3, 4)
        )
    if node_mastered:
        node_state.status = NodeStatusEnum.MASTERED.value
    elif fsm_result.promoted_to_mastered and not was_already_mastered:
        # Mastery is per node = all four KPs; one stage's streak never masters the node.
        node_state.status = NodeStatusEnum.IN_PROGRESS.value
    if node_mastered or was_already_mastered:
        unlock_eligible_successors(graph, states, ceilings, compiled_only=True)

    # Graduated scaffolding with progressive Socratic anti-looping:
    # - Malformed / blank inputs (FORMAT_INTERCEPT) never escalate or emit Socratic turns.
    # - On the very first error (1-slip fork or S1_SOCRATIC_RETRY), if a specific misconception
    #   diagnostic was triggered, let the learner read the diagnostic first.
    # - On Turn 2+, never repeat the previous Socratic prompt verbatim (while preserving AX-017
    #   Hint-1 anti-spoiler when WORKING_STEPS_REQUIRED transitions S1 -> S2).
    # - On Turn 3 struggle cap (spawn_remediation_rep), reveal the worked step-through and omit
    #   any repeated Socratic prompt so the learner moves cleanly to the fresh twin problem.
    emitted_socratic_prompts: list[str] = [
        str(p) for p in (sol_data.get("emitted_socratic_prompts") or []) if str(p).strip()
    ]
    socratic_prompt_str: str | None = None
    if (
        eval_status == EvaluationStatusEnum.INCORRECT
        and not fsm_result.spawn_remediation_rep
        and (socratic_steps or emitted_socratic_prompts)
    ):
        show_socratic_box = not (
            has_specific_misconception
            and (
                fsm_result.next_fsm_state == FSMStateEnum.S1_SOCRATIC_RETRY
                or resp_retry_fork_active
            )
        )
        if show_socratic_box:
            lock_ax017_step0 = bool(
                has_working_steps_required
                and fsm_result.next_fsm_state == FSMStateEnum.S2_SOCRATIC_GUIDED
            )
            socratic_prompt_str = _select_progressive_socratic_prompt(
                socratic_steps=socratic_steps,
                emitted_prompts=emitted_socratic_prompts,
                canonical_strs=canonical_strs,
                ui_input_type=ui_input_type_str,
                grading_mode=grading_mode_str,
                preferred_index=fsm_result.socratic_step_index,
                lock_step_zero_anti_spoiler=lock_ax017_step0,
            )
            if socratic_prompt_str:
                emitted_socratic_prompts = [*emitted_socratic_prompts, socratic_prompt_str]

    updated_sol_data = dict(sol_data)
    if (
        next_earnest_wrong_attempts != prior_earnest_wrong_attempts
        or emitted_socratic_prompts != list(sol_data.get("emitted_socratic_prompts") or [])
    ):
        updated_sol_data["earnest_wrong_attempts"] = next_earnest_wrong_attempts
        updated_sol_data["emitted_socratic_prompts"] = emitted_socratic_prompts
        session_row.canonical_solution_server_only = updated_sol_data
        sol_data = updated_sol_data

    next_problem_resp: PracticeNextResponse | None = None
    decision = select_next_practice_node(
        graph, states, ceilings, server_now, compiled_only=True
    )
    node_eff_strand = (
        bp_override_strand if bp_override_strand is not None else node_record.macro_strand
    )
    node_teacher_unlocked = (
        node_record.id in teacher_unlocked_ids
        and node_record.grade <= ceilings.get(node_eff_strand, 12)
    )
    node_incomplete_prereqs = _get_incomplete_prerequisite_ids(
        graph, node_record.id, states, compiled_only=True
    )

    prior_sub_variant_raw = (
        (session_row.seed_parameters or {}).get("sub_variant")
        or (session_row.seed_parameters or {}).get("variant")
        or sol_data.get("sub_variant")
    )
    prior_sub_variant = (
        str(prior_sub_variant_raw).strip()
        if prior_sub_variant_raw is not None and str(prior_sub_variant_raw).strip()
        else None
    )
    prior_task_id, prior_template_key = _template_key_parts(
        sol_data.get("task_id"), prior_sub_variant
    )
    prior_prompt_nums = _prompt_number_signature(
        str(sol_data.get("prompt_sa_latex") or "")
    )
    next_spawn_pool_seq = int(sol_data.get("pool_seq") or 1) + 1

    if fsm_result.spawn_sibling_transfer:
        sib_seed = int(session_row.seed_parameters.get("seed", 0)) + 101
        seen_latex = await _load_seen_problem_latex(
            db, payload.learner_id, node_record.id, int(session_row.cognitive_level)
        )
        sibling_bundle = _generate_deduped_bundle(
            node_record,
            int(session_row.cognitive_level),
            sib_seed,
            seen_latex,
            extra_avoid=_session_dedup_key(sol_data),
            required_sub_variant=prior_sub_variant,
            required_task_id=prior_task_id,
            avoid_prompt_numbers=prior_prompt_nums,
        )
        sibling_session = _create_active_session_from_bundle(
            learner_id=payload.learner_id,
            bundle=sibling_bundle,
            fsm_state=FSMStateEnum.S3_TRANSFER_PROBLEM,
            parent_problem_id=session_row.problem_instance_id,
            is_due_review_session=bool(was_due_review_now or is_due_recovery_chain),
            pool_seq=next_spawn_pool_seq,
        )
        session_row.fsm_state = FSMStateEnum.COMPLETED.value
        db.add(sibling_session)
        next_problem_resp = _build_practice_next_response(
            graph=graph,
            target_node=node_record,
            bundle=sibling_bundle,
            problem_instance_id=sibling_session.problem_instance_id,
            fsm_state=FSMStateEnum.S3_TRANSFER_PROBLEM,
            strand_ceiling_status=decision.strand_statuses,
            seed=sib_seed,
            teacher_unlocked=node_teacher_unlocked,
            incomplete_prerequisite_ids=node_incomplete_prereqs,
        )
    elif fsm_result.spawn_remediation_rep:
        # Earnest struggle cap (or failed MCQ): reveal worked step-through, award 0 XP/mastery,
        # and spawn a fresh twin rep at the same KP inheriting recent Socratic prompt history.
        l1_seed = int(session_row.seed_parameters.get("seed", 0)) + 202
        seen_latex = await _load_seen_problem_latex(
            db, payload.learner_id, node_record.id, int(session_row.cognitive_level)
        )
        l1_bundle = _generate_deduped_bundle(
            node_record,
            int(session_row.cognitive_level),
            l1_seed,
            seen_latex,
            extra_avoid=_session_dedup_key(sol_data),
            required_sub_variant=prior_sub_variant,
            required_task_id=prior_task_id,
            avoid_prompt_numbers=prior_prompt_nums,
        )
        l1_session = _create_active_session_from_bundle(
            learner_id=payload.learner_id,
            bundle=l1_bundle,
            fsm_state=FSMStateEnum.S4_DOWNGRADE_L1,
            parent_problem_id=session_row.problem_instance_id,
            is_due_review_session=bool(was_due_review_now or is_due_recovery_chain),
            pool_seq=next_spawn_pool_seq,
            inherited_socratic_prompts=emitted_socratic_prompts[-4:],
        )
        session_row.fsm_state = FSMStateEnum.COMPLETED.value
        db.add(l1_session)
        next_problem_resp = _build_practice_next_response(
            graph=graph,
            target_node=node_record,
            bundle=l1_bundle,
            problem_instance_id=l1_session.problem_instance_id,
            fsm_state=FSMStateEnum.S4_DOWNGRADE_L1,
            strand_ceiling_status=decision.strand_statuses,
            seed=l1_seed,
            task_type="REMEDIATION",
            teacher_unlocked=node_teacher_unlocked,
            incomplete_prerequisite_ids=node_incomplete_prereqs,
        )
    elif fsm_result.spawn_fresh_rep:
        l2_seed = int(session_row.seed_parameters.get("seed", 0)) + 303
        seen_latex = await _load_seen_problem_latex(
            db, payload.learner_id, node_record.id, int(session_row.cognitive_level)
        )
        l2_bundle = _generate_deduped_bundle(
            node_record,
            int(session_row.cognitive_level),
            l2_seed,
            seen_latex,
            extra_avoid=_session_dedup_key(sol_data),
            avoid_task_id=prior_task_id,
            avoid_template_key=prior_template_key,
            avoid_prompt_numbers=prior_prompt_nums,
        )
        l2_session = _create_active_session_from_bundle(
            learner_id=payload.learner_id,
            bundle=l2_bundle,
            fsm_state=FSMStateEnum.S0_ACTIVE,
            parent_problem_id=session_row.problem_instance_id,
            pool_seq=next_spawn_pool_seq,
        )
        session_row.fsm_state = FSMStateEnum.COMPLETED.value
        db.add(l2_session)
        next_problem_resp = _build_practice_next_response(
            graph=graph,
            target_node=node_record,
            bundle=l2_bundle,
            problem_instance_id=l2_session.problem_instance_id,
            fsm_state=FSMStateEnum.S0_ACTIVE,
            strand_ceiling_status=decision.strand_statuses,
            seed=l2_seed,
            teacher_unlocked=node_teacher_unlocked,
            incomplete_prerequisite_ids=node_incomplete_prereqs,
        )

    worked_solution_steps: list[str] | None = None
    if eval_status == EvaluationStatusEnum.CORRECT or fsm_result.spawn_remediation_rep:
        raw_steps = sol_data.get("solution_steps_sa_latex")
        if isinstance(raw_steps, list) and raw_steps:
            worked_solution_steps = [str(s) for s in raw_steps]

    retry_working_prompt_out: dict[str, Any] | None = None
    sr_spec_data = sol_data.get("statement_reason_spec")
    is_two_part_proof_session = (
        isinstance(sr_spec_data, dict)
        and str(sr_spec_data.get("mode") or "").strip() == "two_part_proof"
    )
    if (
        not is_two_part_proof_session
        and eval_status in {EvaluationStatusEnum.INCORRECT, EvaluationStatusEnum.FORMAT_INTERCEPT}
        and fsm_result.next_fsm_state
        in {FSMStateEnum.S1_SOCRATIC_RETRY, FSMStateEnum.S2_SOCRATIC_GUIDED}
    ):
        retry_working_prompt_out = build_client_safe_retry_working_prompt(
            raw_retry_spec,
            sr_spec_data,
        )
        if (
            retry_working_prompt_out is None
            and ui_input_type_str == "multi_line_steps"
            and not is_direct_opted_out
        ):
            retry_working_prompt_out = build_multiline_retry_working_prompt(
                {**sol_data, "node_id": session_row.node_id}
            )

    awaiting_self_check_out = False
    reveal_sketch_out = False
    solution_visual_spec_out: dict[str, Any] | None = None
    self_check_items_out: list[SketchSelfCheckItem] = []

    if is_sketch_session and sketch_task_obj is not None:
        if eval_status == EvaluationStatusEnum.CORRECT:
            awaiting_self_check_out = True
            reveal_sketch_out = True
            solution_visual_spec_out = sketch_task_obj.solution_visual_spec
            self_check_items_out = list(sketch_task_obj.self_check_items)
            session_row.canonical_solution_server_only = {
                **sol_data,
                "sketch_state": {
                    "anchor_gate_passed": True,
                    "awaiting_self_check": True,
                    "passed_attempt_id": str(payload.event_id),
                    "self_check_outcome": None,
                },
            }
        elif fsm_result.spawn_remediation_rep:
            awaiting_self_check_out = False
            reveal_sketch_out = True
            solution_visual_spec_out = sketch_task_obj.solution_visual_spec
            self_check_items_out = []
            session_row.canonical_solution_server_only = {
                **sol_data,
                "sketch_state": {
                    "anchor_gate_passed": False,
                    "awaiting_self_check": False,
                    "revealed_on_exhaustion": True,
                },
            }
        else:
            awaiting_self_check_out = False
            reveal_sketch_out = False
            solution_visual_spec_out = None
            self_check_items_out = []

    await db.flush()
    return (
        PracticeSubmitResponse(
            event_id=payload.event_id,
            evaluation_status=eval_status,
            is_correct=(eval_status == EvaluationStatusEnum.CORRECT),
            fsm_state=fsm_result.next_fsm_state,
            feedback_sa_latex=feedback_msg,
            socratic_prompt=socratic_prompt_str,
            verified_proof_line=verified_proof,
            next_problem=next_problem_resp,
            xp_delta=effective_xp_awarded,
            total_xp=profile.total_xp,
            counted_for_mastery=counted_for_mastery,
            sub_step_verified=False,
            node_mastered=node_mastered,
            trap_diagnostic_triggered=has_specific_misconception,
            solution_steps_sa_latex=worked_solution_steps,
            retry_working_prompt=retry_working_prompt_out,
            line_diagnostics=line_diagnostics_out,
            error_category=error_category_out,
            retry_fork_active=resp_retry_fork_active,
            slip_retry_available=resp_slip_retry_available,
            used_slip_retry=resp_used_slip_retry,
            slip_retry_banner=resp_slip_retry_banner,
            awaiting_self_check=awaiting_self_check_out,
            reveal_sketch=reveal_sketch_out,
            anchor_results=anchor_results_out,
            solution_visual_spec=solution_visual_spec_out,
            self_check_items=self_check_items_out,
            sub_variant=prior_sub_variant,
        ),
        False,
    )


@router.post("/retry-choice", response_model=PracticeRetryChoiceResponse)
async def select_practice_retry_choice(
    payload: PracticeRetryChoiceRequest,
    request: Request,
    current_user: AuthenticatedUser | None = Depends(get_optional_current_user),
    db: AsyncSession = Depends(get_db_session),
) -> PracticeRetryChoiceResponse:
    """Explicit Path A transition from the 1-slip fork into S1_SOCRATIC_RETRY step-by-step working."""
    enforce_learner_access(payload.learner_id, current_user)
    graph: ImmutableCAPSGraph = request.app.state.caps_graph
    session_row = await db.get(ActiveProblemSession, payload.problem_instance_id)
    if session_row is None or session_row.learner_id != payload.learner_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Active problem session {payload.problem_instance_id} not found",
        )

    server_now = utc_now()
    expires_at = session_row.expires_at
    if expires_at is not None and expires_at.tzinfo is None:
        expires_at = expires_at.replace(tzinfo=UTC)
    if (
        session_row.fsm_state == FSMStateEnum.COMPLETED.value
        or (expires_at is not None and expires_at <= server_now)
    ):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Practice session is already completed or expired.",
        )

    session_row.slip_retry_available = False
    if session_row.fsm_state in {
        FSMStateEnum.S0_ACTIVE.value,
        FSMStateEnum.S3_TRANSFER_PROBLEM.value,
        FSMStateEnum.S4_DOWNGRADE_L1.value,
    }:
        session_row.fsm_state = FSMStateEnum.S1_SOCRATIC_RETRY.value
        session_row.error_count_in_state = max(1, int(session_row.error_count_in_state or 0))
        session_row.socratic_step_index = 0

    sol_data = dict(session_row.canonical_solution_server_only or {})
    socratic_steps: list[dict] = list(sol_data.get("socratic_steps") or [])
    emitted_prompts: list[str] = [
        str(p) for p in (sol_data.get("emitted_socratic_prompts") or []) if str(p).strip()
    ]
    ui_input_type_rc = str(sol_data.get("ui_input_type") or "math_input")
    grading_mode_rc = str(sol_data.get("grading_mode") or GradingMode.SYMBOLIC_EXACT.value)
    canonical_strs_rc = [str(c) for c in (sol_data.get("canonical_expr_strings") or [])]
    socratic_prompt_str: str | None = None
    if socratic_steps or emitted_prompts:
        socratic_prompt_str = _select_progressive_socratic_prompt(
            socratic_steps=socratic_steps,
            emitted_prompts=emitted_prompts,
            canonical_strs=canonical_strs_rc,
            ui_input_type=ui_input_type_rc,
            grading_mode=grading_mode_rc,
            preferred_index=int(session_row.socratic_step_index or 0),
        )
        if socratic_prompt_str:
            session_row.canonical_solution_server_only = {
                **sol_data,
                "emitted_socratic_prompts": [*emitted_prompts, socratic_prompt_str],
            }

    raw_retry_spec = sol_data.get("retry_working_spec") or (
        session_row.seed_parameters.get("retry_working_spec")
        if isinstance(session_row.seed_parameters, dict)
        else None
    )
    sr_spec_data = sol_data.get("statement_reason_spec")
    is_two_part_proof_session = (
        isinstance(sr_spec_data, dict)
        and str(sr_spec_data.get("mode") or "").strip() == "two_part_proof"
    )
    ui_input_type_str = str(sol_data.get("ui_input_type") or "math_input")
    node_record = graph.get_node(session_row.node_id) if graph.has_node(session_row.node_id) else None
    is_direct_opted_out = is_direct_final_answer_opted_out(
        node_id=session_row.node_id,
        task_id=sol_data.get("task_id"),
        statement_reason_spec=sr_spec_data,
        assessment_modality=(
            node_record.assessment_modality.value if node_record is not None else None
        ),
    )

    retry_working_prompt_out: dict[str, Any] | None = None
    if not is_two_part_proof_session:
        retry_working_prompt_out = build_client_safe_retry_working_prompt(
            raw_retry_spec,
            sr_spec_data,
        )
        if (
            retry_working_prompt_out is None
            and ui_input_type_str == "multi_line_steps"
            and not is_direct_opted_out
        ):
            retry_working_prompt_out = build_multiline_retry_working_prompt(
                {**sol_data, "node_id": session_row.node_id}
            )

    await db.flush()
    return PracticeRetryChoiceResponse(
        problem_instance_id=session_row.problem_instance_id,
        fsm_state=FSMStateEnum(session_row.fsm_state),
        retry_fork_active=False,
        slip_retry_available=False,
        used_slip_retry=bool(session_row.used_slip_retry),
        slip_retry_banner=None,
        socratic_prompt=socratic_prompt_str,
        retry_working_prompt=retry_working_prompt_out,
    )


@router.post("/submit", response_model=PracticeSubmitResponse)
async def submit_practice(
    payload: PracticeSubmitRequest,
    request: Request,
    current_user: AuthenticatedUser | None = Depends(get_optional_current_user),
    db: AsyncSession = Depends(get_db_session),
) -> PracticeSubmitResponse:
    """Evaluate a learner submission via Stage 1/2 grading, Perseverance FSM, and 24h-gated FIRe."""
    enforce_learner_access(payload.learner_id, current_user)
    graph: ImmutableCAPSGraph = request.app.state.caps_graph
    resp, _ = await submit_practice_attempt(
        payload, graph, db, current_user=current_user
    )
    return resp


@router.post("/sketch-self-check", response_model=SketchSelfCheckResponse)
async def submit_sketch_self_check(
    payload: SketchSelfCheckRequest,
    request: Request,
    current_user: AuthenticatedUser | None = Depends(get_optional_current_user),
    db: AsyncSession = Depends(get_db_session),
) -> SketchSelfCheckResponse:
    """Record the Option B 3-point pen-and-paper sketch self-check outcome and route next action."""
    graph: ImmutableCAPSGraph = request.app.state.caps_graph
    session_row = await db.get(ActiveProblemSession, payload.session_id)
    if session_row is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Practice session {payload.session_id} not found",
        )
    if payload.learner_id is not None and session_row.learner_id != payload.learner_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Practice session {payload.session_id} not found",
        )
    enforce_learner_access(session_row.learner_id, current_user)

    sol_data = dict(session_row.canonical_solution_server_only or {})
    raw_sketch_task = sol_data.get("sketch_task")
    if not raw_sketch_task:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="This session is not an Option B sketching task.",
        )

    sketch_task_obj = SketchTaskSpec.model_validate(raw_sketch_task)
    sketch_state = dict(sol_data.get("sketch_state") or {})
    if not sketch_state.get("anchor_gate_passed"):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Self-check cannot be submitted before the anchor-point gate is passed.",
        )

    valid_check_ids = {item.check_id for item in sketch_task_obj.self_check_items}
    unknown_ids = (set(payload.checked_ids) | set(payload.failed_check_ids)) - valid_check_ids
    if unknown_ids:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"Unknown self-check item ID(s): {sorted(unknown_ids)}",
        )

    prior_sub_variant_raw = (
        (session_row.seed_parameters or {}).get("sub_variant")
        or (session_row.seed_parameters or {}).get("variant")
        or sol_data.get("sub_variant")
    )
    prior_sub_variant = (
        str(prior_sub_variant_raw).strip()
        if prior_sub_variant_raw is not None and str(prior_sub_variant_raw).strip()
        else None
    )
    prior_task_id = (
        str(sol_data.get("task_id")).strip()
        if sol_data.get("task_id") is not None and str(sol_data.get("task_id")).strip()
        else None
    )

    session_row.canonical_solution_server_only = {
        **sol_data,
        "sketch_state": {
            **sketch_state,
            "awaiting_self_check": False,
            "self_check_outcome": payload.outcome,
            "self_check_attempt_id": str(payload.attempt_id),
            "checked_ids": list(payload.checked_ids),
            "failed_check_ids": list(payload.failed_check_ids),
            "recorded_at": utc_now().isoformat(),
        },
    }

    if payload.outcome == "matched":
        await db.flush()
        return SketchSelfCheckResponse(
            session_id=payload.session_id,
            attempt_id=payload.attempt_id,
            outcome="matched",
            checked_ids=list(payload.checked_ids),
            failed_check_ids=list(payload.failed_check_ids),
            next_action="advance",
            recommended_sub_variant=None,
            next_problem=None,
        )

    # Outcome == "mismatch": spawn sub_variant-locked twin remediation rep on the same KP
    server_now = utc_now()
    profile = await db.get(Profile, session_row.learner_id)
    if profile is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Learner profile {session_row.learner_id} not found",
        )
    ov_result = await db.execute(
        select(LearnerStrandOverride).where(
            LearnerStrandOverride.learner_id == session_row.learner_id
        )
    )
    overrides = list(ov_result.scalars().all())
    ceilings = get_effective_grade_ceilings(profile.enrolled_grade, overrides)
    states = await _load_or_init_learner_states(db, graph, session_row.learner_id, ceilings)
    teacher_unlocked_ids = await _load_teacher_unlocked_node_ids(
        db, profile.enrolled_grade, profile.cohort_key
    )
    decision = select_next_practice_node(
        graph, states, ceilings, server_now, compiled_only=True
    )
    node_record = graph.get_node(session_row.node_id)
    bp_override_strand = (
        graph.get_blueprint_node(session_row.node_id).node.macro_strand
        if graph.has_blueprint_node(session_row.node_id)
        else None
    )
    node_eff_strand = (
        bp_override_strand if bp_override_strand is not None else node_record.macro_strand
    )
    node_teacher_unlocked = (
        node_record.id in teacher_unlocked_ids
        and node_record.grade <= ceilings.get(node_eff_strand, 12)
    )
    node_incomplete_prereqs = _get_incomplete_prerequisite_ids(
        graph, node_record.id, states, compiled_only=True
    )

    twin_seed = int((session_row.seed_parameters or {}).get("seed", 0)) + 202
    seen_latex = await _load_seen_problem_latex(
        db, session_row.learner_id, node_record.id, int(session_row.cognitive_level)
    )
    twin_bundle = _generate_deduped_bundle(
        node_record,
        int(session_row.cognitive_level),
        twin_seed,
        seen_latex,
        extra_avoid=_session_dedup_key(sol_data),
        required_sub_variant=prior_sub_variant,
        required_task_id=prior_task_id,
    )
    twin_session = _create_active_session_from_bundle(
        learner_id=session_row.learner_id,
        bundle=twin_bundle,
        fsm_state=FSMStateEnum.S4_DOWNGRADE_L1,
        parent_problem_id=session_row.problem_instance_id,
        is_due_review_session=bool(sol_data.get("is_due_review_session")),
    )
    db.add(twin_session)
    twin_next_resp = _build_practice_next_response(
        graph=graph,
        target_node=node_record,
        bundle=twin_bundle,
        problem_instance_id=twin_session.problem_instance_id,
        fsm_state=FSMStateEnum.S4_DOWNGRADE_L1,
        strand_ceiling_status=decision.strand_statuses,
        seed=twin_seed,
        task_type="REMEDIATION",
        teacher_unlocked=node_teacher_unlocked,
        incomplete_prerequisite_ids=node_incomplete_prereqs,
    )
    await db.flush()

    return SketchSelfCheckResponse(
        session_id=payload.session_id,
        attempt_id=payload.attempt_id,
        outcome="mismatch",
        checked_ids=list(payload.checked_ids),
        failed_check_ids=list(payload.failed_check_ids),
        next_action="spawn_twin_sub_variant",
        recommended_sub_variant=prior_sub_variant,
        next_problem=twin_next_resp,
    )


class InspectorAnswerResponse(BaseModel):
    problem_instance_id: uuid.UUID
    ui_input_type: str
    canonical_answers: list[str]
    raw_input: str
    correct_option_id: str | None = None
    correct_option_label: str | None = None
    expected_reason_code: str | None = None
    canonical_anchors: list[dict[str, Any]] | None = None
    solution_visual_spec: dict[str, Any] | None = None


class InspectorMasterRequest(BaseModel):
    learner_id: uuid.UUID
    node_id: str


class InspectorMasterResponse(BaseModel):
    node_id: str
    status: str
    unlocked_nodes: list[str]


@router.get("/inspector/answer", response_model=InspectorAnswerResponse)
async def get_inspector_canonical_answer(
    problem_instance_id: uuid.UUID = Query(...),
    _inspector: AuthenticatedUser | None = Depends(require_inspector_access),
    db: AsyncSession = Depends(get_db_session),
) -> InspectorAnswerResponse:
    """Inspector God Mode helper: fetch the canonical answer for an active problem session."""
    session_row = await db.get(ActiveProblemSession, problem_instance_id)
    if session_row is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Active problem session {problem_instance_id} not found",
        )
    sol_data = dict(session_row.canonical_solution_server_only or {})
    ui_input_type = str(sol_data.get("ui_input_type") or "math_input")
    raw_canonical_answers = [str(x) for x in sol_data.get("canonical_expr_strings", [])]
    canonical_anchors_out: list[dict[str, Any]] | None = None
    solution_visual_spec_out: dict[str, Any] | None = None
    raw_sketch_task = sol_data.get("sketch_task")
    if raw_sketch_task:
        sketch_obj = SketchTaskSpec.model_validate(raw_sketch_task)
        canonical_anchors_out = [
            {
                "anchor_id": a.anchor_id,
                "label_sa_latex": a.label_sa_latex,
                "rule": a.rule,
                "canonical_x": a.canonical_x,
                "canonical_y": a.canonical_y,
                "x_fixed": a.x_fixed,
                "y_fixed": a.y_fixed,
            }
            for a in sketch_obj.anchors
        ]
        solution_visual_spec_out = sketch_obj.solution_visual_spec

    if ui_input_type == "single_select_mcq":
        canonical_answers = raw_canonical_answers
    elif canonical_anchors_out is not None:
        canonical_answers = [
            f"({a['canonical_x']} ; {a['canonical_y']})" for a in canonical_anchors_out
        ]
    else:
        canonical_answers = [
            re.sub(r"(\d)\.(?=\d)", r"\1,", ans.replace("**", "^"))
            for ans in raw_canonical_answers
        ]
    correct_opt_id: str | None = sol_data.get("correct_option_id")
    mc_options: list[dict] = list(sol_data.get("mc_options") or [])
    correct_opt_label: str | None = None
    if correct_opt_id and mc_options:
        for opt in mc_options:
            if str(opt.get("option_id", "")).upper() == correct_opt_id.upper():
                correct_opt_label = str(opt.get("label_sa_latex", ""))
                break
    if ui_input_type == "single_select_mcq" and correct_opt_id:
        raw_input = correct_opt_id
    elif ui_input_type == "single_select_mcq" and correct_opt_label:
        raw_input = correct_opt_label
    elif canonical_anchors_out is not None:
        raw_input = " | ".join(canonical_answers)
    elif ui_input_type == "multi_line_steps":
        lines = [ans.strip() for ans in canonical_answers if ans.strip()]
        if lines and "=" not in lines[-1]:
            lines[-1] = f"x = {lines[-1]}"
        raw_input = "\n".join(lines)
    else:
        raw_input = "; ".join(canonical_answers)

    return InspectorAnswerResponse(
        problem_instance_id=problem_instance_id,
        ui_input_type=ui_input_type,
        canonical_answers=canonical_answers,
        raw_input=raw_input,
        correct_option_id=correct_opt_id,
        correct_option_label=correct_opt_label,
        expected_reason_code=sol_data.get("expected_reason_code"),
        canonical_anchors=canonical_anchors_out,
        solution_visual_spec=solution_visual_spec_out,
    )


async def master_node_for_learner(
    db: AsyncSession,
    graph: ImmutableCAPSGraph,
    profile: Profile,
    node_id: str,
    *,
    synthetic_raw_input: str = "INSPECTOR_MASTER",
) -> list[str]:
    """Mark ``node_id`` as MASTERED for ``profile``, record synthetic KP passes, and unlock successors."""
    ov_result = await db.execute(
        select(LearnerStrandOverride).where(
            LearnerStrandOverride.learner_id == profile.id
        )
    )
    overrides = list(ov_result.scalars().all())
    ceilings = get_effective_grade_ceilings(profile.enrolled_grade, overrides)
    states = await _load_or_init_learner_states(db, graph, profile.id, ceilings)

    node_state = states.get(node_id)
    if node_state is None:
        node_state = LearnerNodeState(
            learner_id=profile.id,
            node_id=node_id,
            status=NodeStatusEnum.UNLOCKED.value,
            fsrs_stability=0.0,
            fsrs_difficulty=5.0,
            last_reviewed_at=None,
            next_due_at=None,
            implicit_credit_buffer=0.0,
            consecutive_unassisted_passes=0,
        )
        db.add(node_state)
        states[node_id] = node_state
    policy = get_mastery_policy_for_node(node_id)
    required = policy.mastery_streak_required if policy is not None else 3
    now = utc_now()

    node_state.status = NodeStatusEnum.MASTERED.value
    node_state.consecutive_unassisted_passes = max(
        required, int(node_state.consecutive_unassisted_passes or 0)
    )
    node_state.last_reviewed_at = now
    node_state.fsrs_stability = max(14.0, float(node_state.fsrs_stability or 0.0))

    # Anchor synthetic passes strictly after any prior event timestamps for this node
    # so chronological KP folding always sees the mastered streak even under clock skew.
    max_ts_res = await db.execute(
        select(func.max(FSRSReviewEvent.server_received_at)).where(
            FSRSReviewEvent.learner_id == profile.id,
            FSRSReviewEvent.node_id == node_id,
        )
    )
    max_existing_ts = max_ts_res.scalar_one_or_none()
    base_ts = now
    if max_existing_ts is not None:
        if max_existing_ts.tzinfo is None:
            max_existing_ts = max_existing_ts.replace(tzinfo=UTC)
        if max_existing_ts >= base_ts:
            base_ts = max_existing_ts + timedelta(seconds=1)

    # Record synthetic unassisted passes for any unmastered KPs so _load_kp_mastery
    # and the dashboard stay 100% consistent with MASTERED status.
    kp_map = (await _load_kp_mastery(db, profile.id, [node_id])).get(node_id, {})
    for kp in (1, 2, 3, 4):
        kp_st = kp_map.get(kp)
        if kp_st is not None and kp_st.mastered:
            continue
        needed = required - (kp_st.streak if kp_st is not None else 0)
        for idx in range(max(1, needed)):
            ts = base_ts + timedelta(milliseconds=kp * 100 + idx)
            db.add(
                FSRSReviewEvent(
                    event_id=uuid.uuid4(),
                    learner_id=profile.id,
                    node_id=node_id,
                    problem_instance_id=uuid.uuid4(),
                    cognitive_level=kp,
                    fsm_state=FSMStateEnum.COMPLETED.value,
                    raw_input=synthetic_raw_input,
                    evaluation_status=EvaluationStatusEnum.CORRECT.value,
                    fsrs_rating=3,
                    xp_awarded=0,
                    hint_assisted=False,
                    response_time_ms=100,
                    client_timestamp=ts,
                    server_received_at=ts,
                )
            )

    prev_unlocked = {
        nid
        for nid, st in states.items()
        if st.status != NodeStatusEnum.LOCKED.value
    }
    unlock_eligible_successors(graph, states, ceilings, compiled_only=True)
    await db.flush()

    return sorted(
        nid
        for nid, st in states.items()
        if st.status != NodeStatusEnum.LOCKED.value and nid not in prev_unlocked
    )


@router.post("/inspector/master", response_model=InspectorMasterResponse)
async def inspector_master_node(
    payload: InspectorMasterRequest,
    request: Request,
    _inspector: AuthenticatedUser | None = Depends(require_inspector_access),
    db: AsyncSession = Depends(get_db_session),
) -> InspectorMasterResponse:
    """Inspector God Mode helper: instantly master a node and unlock eligible successors."""
    graph: ImmutableCAPSGraph = request.app.state.caps_graph
    if not graph.has_node(payload.node_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Node '{payload.node_id}' not found in CAPS graph.",
        )

    profile = await db.get(Profile, payload.learner_id)
    if (
        profile is None
        and not get_settings().effective_require_auth
        and _is_inspector_learner(payload.learner_id)
    ):
        suffix = str(payload.learner_id)[-1]
        label_map = {
            "1": "Learner 1 (Primary)",
            "2": "Learner 2 (LAN Tester)",
            "3": "Learner 3 (Sandbox)",
        }
        profile = Profile(
            id=payload.learner_id,
            display_name=label_map.get(
                suffix, f"Learner ({str(payload.learner_id)[-4:]})"
            ),
            enrolled_grade=9,
            total_xp=0,
            placement_completed=False,
        )
        db.add(profile)
        await db.flush()
    if profile is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Learner profile {payload.learner_id} not found",
        )

    newly_unlocked = await master_node_for_learner(
        db,
        graph,
        profile,
        payload.node_id,
        synthetic_raw_input="INSPECTOR_MASTER",
    )
    return InspectorMasterResponse(
        node_id=payload.node_id,
        status=NodeStatusEnum.MASTERED.value,
        unlocked_nodes=newly_unlocked,
    )