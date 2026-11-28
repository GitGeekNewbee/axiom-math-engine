"""Multi-mode grading registry supporting all Wave 1+ spec.json grading modes.

Registered modes:
- ``symbolic_exact`` (delegates math equivalence to protected ``sympy_pool``)
- ``currency_rounded``
- ``numeric_rounded``
- ``ratio_exact``
- ``set_classification``
- ``integer_bounds``
- ``per_task`` (delegates per-task or per-part for multi-part inputs)
"""

from __future__ import annotations

import json
import math
import re
from collections.abc import Callable, Sequence
from enum import StrEnum
from typing import Any

from app.generators.sympy_pool import GradingOutcome, verify_symbolic_equivalence
from app.notation.ast_forms import RequiredASTForm
from app.notation.sa_lexer import parse_sa_input

_DECIMAL_POINT_RE = re.compile(r"\d+\.\d+")
_UNIT_SUFFIX_RE = re.compile(
    r"\s*(?:%|km/h|km|kpa|min|minutes|hours|hrs|hr|h|years|year|yrs|yr|days|day|litres|litre|l|ml|m\\ell|\\ell|rands|rand|usd|eur|gbp)\s*$",
    flags=re.IGNORECASE,
)
_CURRENCY_PREFIX_RE = re.compile(
    r"^\s*(?:\\text\{\s*(?:R|USD|EUR|GBP)\s*\}|\\\$|R|\$|€|£|USD|EUR|GBP)\s*",
    flags=re.IGNORECASE,
)

_SET_TOKEN_ALIASES: dict[str, str] = {
    "n": "N",
    r"\mathbb{n}": "N",
    "natural": "N",
    "n0": "N0",
    "n_0": "N0",
    r"\mathbb{n}_0": "N0",
    r"\mathbb{n}_{0}": "N0",
    "whole": "N0",
    "z": "Z",
    r"\mathbb{z}": "Z",
    "integer": "Z",
    "integers": "Z",
    "q": "Q",
    r"\mathbb{q}": "Q",
    "rational": "Q",
    "q'": "Q'",
    "q’": "Q'",
    r"\mathbb{q}'": "Q'",
    r"\mathbb{q}^{\prime}": "Q'",
    "irrational": "Q'",
    "r": "R",
    r"\mathbb{r}": "R",
    "real": "R",
    "non-real": "Non-Real",
    "nonreal": "Non-Real",
    "non real": "Non-Real",
    "undefined": "Undefined",
}


class GradingMode(StrEnum):
    """Canonical grading modes defined by the spec.json schema."""

    SYMBOLIC_EXACT = "symbolic_exact"
    CURRENCY_ROUNDED = "currency_rounded"
    NUMERIC_ROUNDED = "numeric_rounded"
    RATIO_EXACT = "ratio_exact"
    SET_CLASSIFICATION = "set_classification"
    INTEGER_BOUNDS = "integer_bounds"
    PER_TASK = "per_task"


def _split_multi_part(raw_input: str | Sequence[str], expected_count: int) -> list[str]:
    """Normalize a single or multi-part student response into a list of stripped parts."""
    if not isinstance(raw_input, str):
        return [str(item).strip() for item in raw_input]
    cleaned = raw_input.strip()
    if expected_count <= 1:
        return [cleaned]
    if cleaned.startswith("[") and cleaned.endswith("]"):
        try:
            parsed = json.loads(cleaned)
            if isinstance(parsed, list):
                return [str(item).strip() for item in parsed]
        except json.JSONDecodeError:
            pass
    if ";" in cleaned:
        return [seg.strip() for seg in cleaned.split(";") if seg.strip()]
    return [cleaned]


def _normalize_text_choice(raw: str) -> str:
    """Normalize conceptual / MCQ choice labels for comparison without losing math operators."""
    s = raw.strip()
    s = re.sub(r"^\$+|\$+$", "", s).strip()
    s = s.replace(r"\dfrac", r"\frac")
    s = re.sub(r"\s+", " ", s)
    # Normalize spacing around unary/binary minus and inequality operators inside math
    s = re.sub(r"-\s+(\d)", r"-\1", s)
    s = re.sub(r"\s*([<>])\s*", r" \1 ", s)
    return s.strip().lower()


def _parse_sa_numeric_scalar(
    raw: str,
    *,
    allow_currency_prefix: bool = False,
) -> tuple[float | None, GradingOutcome | None]:
    """Parse a numeric or currency scalar accepting both SA decimal comma (,) and dot (.)."""
    s = raw.strip()
    s = re.sub(r"^\$+|\$+$", "", s).strip()
    if allow_currency_prefix:
        s = _CURRENCY_PREFIX_RE.sub("", s).strip()
    s = _UNIT_SUFFIX_RE.sub("", s).strip()
    if not s:
        return None, GradingOutcome(
            is_correct=False,
            reason="VALUE_MISMATCH",
            detail_message="Please enter a numeric value.",
        )
    # Remove SA thousands spaces and thin spaces
    s_clean = s.replace(r"\,", "").replace(r"\ ", "").replace(" ", "")
    s_clean = s_clean.replace("{,}", ".")
    # Support both SA decimal comma (1 250,50) and dot (1250.50 or 1,250.50)
    if "," in s_clean and "." in s_clean:
        s_clean = s_clean.replace(",", "")
    elif "," in s_clean:
        s_clean = s_clean.replace(",", ".")
    try:
        return float(s_clean), None
    except ValueError:
        pass
    # Fallback: allow exact fractions like "3/4" via SA lexer
    try:
        parsed = parse_sa_input(s.replace(".", ","), expected_arity=1)
        if parsed.is_format_intercept:
            return None, GradingOutcome(
                is_correct=False,
                reason="FORMAT_INTERCEPT",
                detail_message=parsed.format_hint_message,
            )
        if parsed.parsed_items:
            return float(parsed.parsed_items[0].evalf()), None
    except Exception:
        pass
    return None, GradingOutcome(
        is_correct=False,
        reason="VALUE_MISMATCH",
        detail_message=f"Could not interpret '{raw}' as a number.",
    )


def _is_plain_text_or_inequality_target(target: str) -> bool:
    """Return True if target is a conceptual label, MCQ text, or inequality rather than a SymPy expr."""
    stripped = target.strip().strip("$").strip()
    if not stripped:
        return True
    if any(op in stripped for op in ("<", ">", r"\lt", r"\gt", r"\leq", r"\geq")):
        return True
    if stripped.lower() in {
        "undefined",
        "non-real",
        "straight line",
        "hyperbola",
        "surplus",
        "deficit",
        "option a (simple interest)",
        "option b (compound interest)",
        "commutative property",
        "associative property",
        "distributive property",
        "identity element for addition",
    }:
        return True
    # Multi-word English text without math operators
    words = re.findall(r"[A-Za-z]{2,}", re.sub(r"\\[a-zA-Z]+", "", stripped))
    return any(w.lower() not in {"sqrt", "pi"} for w in words)


def grade_symbolic_exact(
    raw_input: str | Sequence[str],
    target_answers: Sequence[str],
    *,
    required_form: RequiredASTForm = RequiredASTForm.ANY_EQUIVALENT,
    rounding: dict[str, Any] | None = None,
    ui_input_type: str = "math_input",
    correct_option_id: str | None = None,
    part_grading_modes: Sequence[str] | None = None,
) -> GradingOutcome:
    """Grade symbolic math equivalence (via ``sympy_pool``) or exact MCQ choice matching."""
    _ = rounding, part_grading_modes
    if not target_answers:
        return GradingOutcome(False, "VALUE_MISMATCH", "No target answer configured.")

    # Single-select MCQ or conceptual/inequality label check
    if ui_input_type == "single_select_mcq" or (
        len(target_answers) == 1 and _is_plain_text_or_inequality_target(target_answers[0])
    ):
        user_str = raw_input if isinstance(raw_input, str) else "; ".join(raw_input)
        user_clean = user_str.strip()
        if correct_option_id and user_clean.upper() == correct_option_id.upper():
            return GradingOutcome(True, "MATCH")
        if _normalize_text_choice(user_clean) == _normalize_text_choice(target_answers[0]):
            return GradingOutcome(True, "MATCH")
        return GradingOutcome(
            False,
            "VALUE_MISMATCH",
            "That choice does not match the correct answer.",
        )

    user_str = raw_input if isinstance(raw_input, str) else "; ".join(raw_input)
    expected_arity = len(target_answers)
    try:
        user_parse = parse_sa_input(user_str, expected_arity=expected_arity)
    except ValueError as exc:
        return GradingOutcome(False, "VALUE_MISMATCH", str(exc))

    if user_parse.is_format_intercept:
        return GradingOutcome(
            False,
            "FORMAT_INTERCEPT",
            user_parse.format_hint_message or "Use South African CAPS notation.",
        )

    try:
        target_parse = parse_sa_input("; ".join(target_answers), expected_arity=expected_arity)
    except ValueError as exc:
        return GradingOutcome(False, "VALUE_MISMATCH", f"Invalid canonical target: {exc}")

    return verify_symbolic_equivalence(
        user_exprs=user_parse.parsed_items or (),
        target_exprs=target_parse.parsed_items or (),
        required_form=required_form,
    )


def grade_numeric_rounded(
    raw_input: str | Sequence[str],
    target_answers: Sequence[str],
    *,
    required_form: RequiredASTForm = RequiredASTForm.ANY_EQUIVALENT,
    rounding: dict[str, Any] | None = None,
    ui_input_type: str = "math_input",
    correct_option_id: str | None = None,
    part_grading_modes: Sequence[str] | None = None,
) -> GradingOutcome:
    """Grade one or more South African numeric values within configured rounding tolerance."""
    _ = required_form, ui_input_type, correct_option_id, part_grading_modes
    tol = float((rounding or {}).get("tolerance", 0.01)) + 1e-9
    parts = _split_multi_part(raw_input, len(target_answers))
    if len(parts) != len(target_answers):
        return GradingOutcome(
            False,
            "FORMAT_INTERCEPT",
            f"Expected {len(target_answers)} value(s) separated by a semicolon (;), got {len(parts)}.",
        )
    for u_part, t_part in zip(parts, target_answers, strict=True):
        u_val, err = _parse_sa_numeric_scalar(u_part, allow_currency_prefix=False)
        if err is not None:
            return err
        t_val, t_err = _parse_sa_numeric_scalar(t_part, allow_currency_prefix=False)
        if t_err is not None or u_val is None or t_val is None:
            return GradingOutcome(False, "VALUE_MISMATCH", "Could not compare numeric answer.")
        if abs(u_val - t_val) > tol:
            return GradingOutcome(
                False,
                "VALUE_MISMATCH",
                "Numeric value is outside the allowed rounding tolerance.",
            )
    return GradingOutcome(True, "MATCH")


def grade_currency_rounded(
    raw_input: str | Sequence[str],
    target_answers: Sequence[str],
    *,
    required_form: RequiredASTForm = RequiredASTForm.ANY_EQUIVALENT,
    rounding: dict[str, Any] | None = None,
    ui_input_type: str = "math_input",
    correct_option_id: str | None = None,
    part_grading_modes: Sequence[str] | None = None,
) -> GradingOutcome:
    """Grade South African Rand currency values (optional 'R' prefix) within tolerance."""
    _ = required_form, ui_input_type, correct_option_id, part_grading_modes
    tol = float((rounding or {}).get("tolerance", 0.02)) + 1e-9
    parts = _split_multi_part(raw_input, len(target_answers))
    if len(parts) != len(target_answers):
        return GradingOutcome(
            False,
            "FORMAT_INTERCEPT",
            f"Expected {len(target_answers)} value(s) separated by a semicolon (;), got {len(parts)}.",
        )
    for u_part, t_part in zip(parts, target_answers, strict=True):
        u_val, err = _parse_sa_numeric_scalar(u_part, allow_currency_prefix=True)
        if err is not None:
            return err
        t_val, t_err = _parse_sa_numeric_scalar(t_part, allow_currency_prefix=True)
        if t_err is not None or u_val is None or t_val is None:
            return GradingOutcome(False, "VALUE_MISMATCH", "Could not compare currency answer.")
        if abs(u_val - t_val) > tol:
            return GradingOutcome(
                False,
                "VALUE_MISMATCH",
                "Currency amount is outside the allowed rounding tolerance.",
            )
    return GradingOutcome(True, "MATCH")


def _parse_ratio_ints(raw: str) -> list[int] | None:
    cleaned = re.sub(r"^\$+|\$+$", "", raw.strip()).replace(" ", "")
    if ":" not in cleaned:
        return None
    segs = cleaned.split(":")
    if len(segs) < 2:
        return None
    out: list[int] = []
    for seg in segs:
        if not re.fullmatch(r"\d+", seg):
            return None
        val = int(seg)
        if val <= 0:
            return None
        out.append(val)
    return out


def grade_ratio_exact(
    raw_input: str | Sequence[str],
    target_answers: Sequence[str],
    *,
    required_form: RequiredASTForm = RequiredASTForm.ANY_EQUIVALENT,
    rounding: dict[str, Any] | None = None,
    ui_input_type: str = "math_input",
    correct_option_id: str | None = None,
    part_grading_modes: Sequence[str] | None = None,
) -> GradingOutcome:
    """Grade simplified whole-number ratios ``a:b`` (or ``a:b:c``), rejecting unreduced ratios."""
    _ = required_form, rounding, ui_input_type, correct_option_id, part_grading_modes
    user_str = raw_input if isinstance(raw_input, str) else ":".join(raw_input)
    if not target_answers:
        return GradingOutcome(False, "VALUE_MISMATCH", "Missing target ratio.")
    u_parts = _parse_ratio_ints(user_str)
    t_parts = _parse_ratio_ints(target_answers[0])
    if u_parts is None:
        return GradingOutcome(
            False,
            "FORMAT_INTERCEPT",
            "Write your ratio using whole numbers separated by a colon (e.g. 3:5).",
        )
    if t_parts is None or len(u_parts) != len(t_parts):
        return GradingOutcome(
            False,
            "VALUE_MISMATCH",
            "The number of terms in your ratio does not match the question.",
        )
    if u_parts == t_parts:
        return GradingOutcome(True, "MATCH")
    # Check if proportional but unsimplified
    g = math.gcd(*u_parts)
    if g > 1 and [p // g for p in u_parts] == t_parts:
        return GradingOutcome(
            False,
            "FORM_MISMATCH",
            "Your ratio is equivalent, but not yet in simplest whole-number form. Divide by the HCF.",
        )
    return GradingOutcome(
        False,
        "VALUE_MISMATCH",
        "Ratio does not match the simplified whole-number ratio.",
    )


def _normalize_set_selection(raw_input: str | Sequence[str]) -> set[str]:
    if not isinstance(raw_input, str):
        tokens = [str(item) for item in raw_input]
    else:
        cleaned = raw_input.strip()
        if cleaned.startswith("[") and cleaned.endswith("]"):
            try:
                parsed = json.loads(cleaned)
                if isinstance(parsed, list):
                    tokens = [str(item) for item in parsed]
                else:
                    tokens = [cleaned]
            except json.JSONDecodeError:
                tokens = re.split(r"[;,]", cleaned)
        else:
            tokens = re.split(r"[;,]", cleaned)

    result: set[str] = set()
    for tok in tokens:
        t = re.sub(r"^\$+|\$+$", "", tok.strip()).strip()
        if not t:
            continue
        mapped = _SET_TOKEN_ALIASES.get(t.lower(), t)
        result.add(mapped)
    return result


def grade_set_classification(
    raw_input: str | Sequence[str],
    target_answers: Sequence[str],
    *,
    required_form: RequiredASTForm = RequiredASTForm.ANY_EQUIVALENT,
    rounding: dict[str, Any] | None = None,
    ui_input_type: str = "multi_select_chips",
    correct_option_id: str | None = None,
    part_grading_modes: Sequence[str] | None = None,
) -> GradingOutcome:
    """Grade multi-select number-system classification chips via exact set equality."""
    _ = required_form, rounding, ui_input_type, correct_option_id, part_grading_modes
    user_set = _normalize_set_selection(raw_input)
    target_set = _normalize_set_selection(target_answers)
    if not user_set:
        return GradingOutcome(
            False,
            "FORMAT_INTERCEPT",
            "Select at least one number set classification.",
        )
    if user_set == target_set:
        return GradingOutcome(True, "MATCH")
    return GradingOutcome(
        False,
        "VALUE_MISMATCH",
        "Your selected number sets do not match all sets to which this number belongs.",
    )


def _parse_int_pair(raw_input: str | Sequence[str]) -> tuple[int, int] | None:
    if not isinstance(raw_input, str):
        parts = [str(x).strip() for x in raw_input]
    else:
        cleaned = raw_input.strip()
        if cleaned.startswith("[") and cleaned.endswith("]"):
            try:
                parsed = json.loads(cleaned)
                if isinstance(parsed, list):
                    parts = [str(x).strip() for x in parsed]
                else:
                    parts = []
            except json.JSONDecodeError:
                parts = []
        elif ";" in cleaned:
            parts = [seg.strip() for seg in cleaned.split(";") if seg.strip()]
        elif "," in cleaned:
            parts = [seg.strip() for seg in cleaned.split(",") if seg.strip()]
        else:
            parts = cleaned.split()
    if len(parts) != 2:
        return None
    ints: list[int] = []
    for p in parts:
        p_clean = re.sub(r"^\$+|\$+$", "", p).strip()
        if not re.fullmatch(r"-?\d+", p_clean):
            return None
        ints.append(int(p_clean))
    return ints[0], ints[1]


def grade_integer_bounds(
    raw_input: str | Sequence[str],
    target_answers: Sequence[str],
    *,
    required_form: RequiredASTForm = RequiredASTForm.ANY_EQUIVALENT,
    rounding: dict[str, Any] | None = None,
    ui_input_type: str = "two_box_bounds",
    correct_option_id: str | None = None,
    part_grading_modes: Sequence[str] | None = None,
) -> GradingOutcome:
    """Grade two consecutive integer bounds ``[lower, upper]`` for irrational surds."""
    _ = required_form, rounding, ui_input_type, correct_option_id, part_grading_modes
    if isinstance(raw_input, str) and _DECIMAL_POINT_RE.search(raw_input):
        return GradingOutcome(
            False,
            "FORMAT_INTERCEPT",
            "Enter two whole integers separated by a semicolon (;), not decimals.",
        )
    u_pair = _parse_int_pair(raw_input)
    t_pair = _parse_int_pair(list(target_answers))
    if u_pair is None:
        return GradingOutcome(
            False,
            "FORMAT_INTERCEPT",
            "Enter two whole integers for the lower and upper bounds (e.g. 3; 4).",
        )
    if t_pair is None:
        return GradingOutcome(False, "VALUE_MISMATCH", "Invalid target bounds.")
    if u_pair == t_pair:
        return GradingOutcome(True, "MATCH")
    if u_pair[1] - u_pair[0] != 1:
        return GradingOutcome(
            False,
            "VALUE_MISMATCH",
            "The two bounds must be consecutive integers (differing by 1).",
        )
    return GradingOutcome(
        False,
        "VALUE_MISMATCH",
        "Those consecutive integers do not bracket the given surd.",
    )


def _infer_part_mode(target: str) -> GradingMode:
    if _is_plain_text_or_inequality_target(target):
        return GradingMode.SYMBOLIC_EXACT
    if ":" in target and _parse_ratio_ints(target) is not None:
        return GradingMode.RATIO_EXACT
    if _CURRENCY_PREFIX_RE.match(target):
        return GradingMode.CURRENCY_ROUNDED
    return GradingMode.NUMERIC_ROUNDED


def grade_per_task(
    raw_input: str | Sequence[str],
    target_answers: Sequence[str],
    *,
    required_form: RequiredASTForm = RequiredASTForm.ANY_EQUIVALENT,
    rounding: dict[str, Any] | None = None,
    ui_input_type: str = "multi_part_inputs",
    correct_option_id: str | None = None,
    part_grading_modes: Sequence[str] | None = None,
) -> GradingOutcome:
    """Delegate each part of a multi-part scenario input to its corresponding grader."""
    parts = _split_multi_part(raw_input, len(target_answers))
    if len(parts) != len(target_answers):
        return GradingOutcome(
            False,
            "FORMAT_INTERCEPT",
            f"Expected {len(target_answers)} answers separated by a semicolon (;), got {len(parts)}.",
        )

    modes: list[GradingMode] = []
    if part_grading_modes and len(part_grading_modes) == len(target_answers):
        modes = [GradingMode(m) for m in part_grading_modes]
    else:
        modes = [_infer_part_mode(t) for t in target_answers]

    for idx, (u_part, t_part, p_mode) in enumerate(
        zip(parts, target_answers, modes, strict=True), start=1
    ):
        if p_mode == GradingMode.PER_TASK:
            p_mode = _infer_part_mode(t_part)
        grader = GRADING_MODE_REGISTRY[p_mode]
        outcome = grader(
            u_part,
            [t_part],
            required_form=required_form,
            rounding=rounding,
            ui_input_type=(
                "single_select_mcq"
                if p_mode == GradingMode.SYMBOLIC_EXACT
                and _is_plain_text_or_inequality_target(t_part)
                else ui_input_type
            ),
            correct_option_id=correct_option_id if len(target_answers) == 1 else None,
            part_grading_modes=None,
        )
        if not outcome.is_correct:
            prefix = f"Part ({chr(96 + idx)}): " if len(target_answers) > 1 else ""
            return GradingOutcome(
                is_correct=False,
                reason=outcome.reason,
                detail_message=f"{prefix}{outcome.detail_message or 'Incorrect answer.'}",
            )
    return GradingOutcome(True, "MATCH")


GraderFn = Callable[..., GradingOutcome]

GRADING_MODE_REGISTRY: dict[GradingMode, GraderFn] = {
    GradingMode.SYMBOLIC_EXACT: grade_symbolic_exact,
    GradingMode.CURRENCY_ROUNDED: grade_currency_rounded,
    GradingMode.NUMERIC_ROUNDED: grade_numeric_rounded,
    GradingMode.RATIO_EXACT: grade_ratio_exact,
    GradingMode.SET_CLASSIFICATION: grade_set_classification,
    GradingMode.INTEGER_BOUNDS: grade_integer_bounds,
    GradingMode.PER_TASK: grade_per_task,
}


def grade_submission(
    raw_input: str | Sequence[str],
    target_answers: Sequence[str],
    grading_mode: str | GradingMode = GradingMode.SYMBOLIC_EXACT,
    *,
    required_form: RequiredASTForm = RequiredASTForm.ANY_EQUIVALENT,
    rounding: dict[str, Any] | None = None,
    ui_input_type: str = "math_input",
    correct_option_id: str | None = None,
    part_grading_modes: Sequence[str] | None = None,
) -> GradingOutcome:
    """Dispatch grading to the registered handler for ``grading_mode``."""
    mode = grading_mode if isinstance(grading_mode, GradingMode) else GradingMode(grading_mode)
    grader = GRADING_MODE_REGISTRY[mode]
    return grader(
        raw_input,
        target_answers,
        required_form=required_form,
        rounding=rounding,
        ui_input_type=ui_input_type,
        correct_option_id=correct_option_id,
        part_grading_modes=part_grading_modes,
    )
