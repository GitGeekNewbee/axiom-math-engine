"""Multi-mode grading registry supporting all Wave 1+ spec.json grading modes.

Registered modes:
- ``symbolic_exact`` (delegates math equivalence to protected ``sympy_pool``)
- ``currency_rounded``
- ``numeric_rounded``
- ``ratio_exact``
- ``set_classification``
- ``integer_bounds``
- ``geometry_statement_reason``
- ``per_task`` (delegates per-task or per-part for multi-part inputs)
"""

from __future__ import annotations

import json
import math
import re
from collections import Counter
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from decimal import ROUND_HALF_UP, Decimal, InvalidOperation
from enum import StrEnum
from fractions import Fraction
from typing import Any

import sympy

from app.generators.base import (
    SketchAnchorAnswerInput,
    SketchAnchorResult,
    SketchAnchorSpec,
    SketchTaskSpec,
)
from app.generators.spec_engine import parse_scientific_notation_raw
from app.generators.sympy_pool import GradingOutcome, verify_symbolic_equivalence
from app.notation.ast_forms import (
    RequiredASTForm,
    _flatten_add_terms,
    _flatten_mul_factors,
    _split_unevaluated_fraction,
    is_completely_factored_ast,
    is_simplified_rational_ast,
    validate_ast_form,
)
from app.notation.sa_lexer import parse_sa_input

_DECIMAL_POINT_RE = re.compile(r"\d+\.\d+")
_SA_DECIMAL_COMMA_HINT = (
    "In South African CAPS notation, use a decimal comma (,) instead of a decimal point (.)."
)
_OFF_GRADE_CAPS_METHOD_RE = re.compile(
    r"\b(?:quadratic\s+formula|discriminant|sigma|derivative|derivatives|calculus|integral|integrals|l'?h[oô]pital)\b"
    r"|b\s*\^\s*2\s*-\s*4\s*a\s*c|\\sum\b|\bd\s*/\s*d\s*[a-zA-Z]\b",
    flags=re.IGNORECASE,
)
_GRADE9_CAPS_SCOPE_MSG = (
    "That method is beyond South African CAPS Grade 9. "
    "Use Grade 9 CAPS techniques (such as factorisation, balancing equations, or checking term differences and ratios) "
    "and enter your mathematical working below."
)


def detect_off_grade_caps_probe(raw_text: str) -> str | None:
    """Return a calm Grade 9 CAPS scope-boundary message if ``raw_text`` asks for off-grade FET methods."""
    if not raw_text:
        return None
    if _OFF_GRADE_CAPS_METHOD_RE.search(raw_text):
        return _GRADE9_CAPS_SCOPE_MSG
    return None
_RAW_NEGATIVE_EXPONENT_RE = re.compile(r"(?:\^|\*\*)\s*(?:\{\s*-|\(\s*-|-)")
_LEADING_EQ_VAR_RE = re.compile(r"^(?:T_\{?[a-zA-Z0-9]+\}?|Tn|[a-zA-Z])\s*=\s*(.+)$")
_TRAILING_EQ_VAR_RE = re.compile(r"^(.+?)\s*=\s*(?:T_\{?[a-zA-Z0-9]+\}?|Tn|[a-zA-Z])$")
_GEOM_RULE_TASKS = frozenset(
    {
        "geom_find_general_rule",
        "geom_unit_fraction_general_term",
    }
)
_SCI_NOTATION_TASKS = frozenset(
    {
        "std_to_sci_large",
        "std_to_sci_small_decimal",
        "std_to_sci_three_sig_figs_or_zero_exp",
        "sci_fix_invalid_mantissa",
    }
)
_STD_NOTATION_TASKS = frozenset(
    {
        "sci_to_std_large",
        "sci_to_std_small_decimal",
    }
)
_POS_EXP_ONLY_TASKS = frozenset(
    {
        "neg_exp_coeff_and_reciprocal",
        "neg_exp_fraction_flip",
        "neg_exp_product_simplify",
        "neg_exp_quotient_sign_trap",
    }
)
_PRIME_FACTORISATION_TASKS = frozenset(
    {
        "prime_factorise_exponential",
        "prime_factorise_with_larger_primes",
    }
)
_STANDARD_INT_EVAL_TASKS = frozenset(
    {
        "evaluate_identity_or_zero_rule",
    }
)
_EXPANDED_COLLECT_TASKS = frozenset(
    {
        "simplify_addition_outside_bracket",
    }
)
_ALG_EXPANSION_STEP_TASKS = frozenset(
    {
        "alg_subtract_poly_from_poly",
        "alg_combined_two_brackets_neg",
        "foil_monic_binomials",
        "foil_leading_coeff_binomials",
        "foil_two_variable_binomials",
        "double_distribution_binomial_trinomial",
        "mixed_div_and_neg_distribution",
    }
)
_ALG_NESTED_BRACKET_TASKS = frozenset(
    {
        "alg_nested_bracket_minus_trap",
    }
)
_ALG_BUTTERFLY_SPLIT_TASKS = frozenset(
    {
        "div_binomial_by_monomial_self_cancel",
        "div_trinomial_two_var_monomial",
        "div_poly_leaving_positive_denom",
    }
)
_ALG_FACTOR_GROUPING_BRACKET_TASKS = frozenset(
    {
        "grp_sign_change_bracket",
        "grp_four_terms_in_pairs",
        "grp_commutative_addition_trap",
    }
)
_ALG_FACTOR_HCF_STEP_TASKS = frozenset(
    {
        "dots_hcf_first_steps",
        "tri_hcf_first_monic",
    }
)
_ALG_FACTOR_DOTS_STEP_TASKS = frozenset(
    {
        "dots_repeated_fourth_power",
    }
)
_ALG_FACTOR_NEG_REORDER_TASKS = frozenset(
    {
        "tri_neg_leading_reordered",
    }
)
_ALG_FACTOR_MULTILINE_TASKS = (
    _ALG_FACTOR_GROUPING_BRACKET_TASKS
    | _ALG_FACTOR_HCF_STEP_TASKS
    | _ALG_FACTOR_DOTS_STEP_TASKS
    | _ALG_FACTOR_NEG_REORDER_TASKS
)
_ALG_FRAC_FACTOR_CANCEL_TASKS = frozenset(
    {
        "simp_hcf_over_monomial",
        "simp_trinomial_over_dots",
        "simp_hcf_trinomial_over_hcf_dots",
        "simp_dots_over_sign_change",
        "div_dots_hcf_invert",
        "mul_trinomial_sign_change",
        "div_hcf_trinomial_dots_exp",
    }
)
_ALG_FRAC_LCD_2STEP_TASKS = frozenset(
    {
        "add_num_denom_binomial",
        "add_distinct_binomial_denom",
    }
)
_ALG_FRAC_LCD_3STEP_TASKS = frozenset(
    {
        "sub_num_denom_bracket_trap",
        "sub_monomial_denom_hcf_reduce",
        "sub_distinct_binomial_denom",
        "sub_hcf_shared_binomial_denom",
    }
)
_ALG_FRAC_SIGN_CHANGE_2STEP_TASKS = frozenset(
    {
        "add_sub_sign_change_denom",
    }
)
_ALG_FRAC_FACTORED_DENOM_TASKS = frozenset(
    {
        "add_distinct_binomial_denom",
        "sub_distinct_binomial_denom",
        "sub_hcf_shared_binomial_denom",
    }
)
_ALG_FRAC_MULTILINE_TASKS = (
    _ALG_FRAC_FACTOR_CANCEL_TASKS
    | _ALG_FRAC_LCD_2STEP_TASKS
    | _ALG_FRAC_LCD_3STEP_TASKS
    | _ALG_FRAC_SIGN_CHANGE_2STEP_TASKS
)
_ALG_FRAC_EXPANDED_NUM_SINGLE_TASKS = frozenset(
    {
        "sub_monomial_alg_denom",
    }
)
_ALG_MULTILINE_TASKS = (
    _ALG_EXPANSION_STEP_TASKS
    | _ALG_NESTED_BRACKET_TASKS
    | _ALG_BUTTERFLY_SPLIT_TASKS
    | _ALG_FACTOR_MULTILINE_TASKS
    | _ALG_FRAC_MULTILINE_TASKS
)
_VAR_DENOM_RESTRICTION_TASKS = frozenset(
    {
        "solve_var_denom_monomial",
        "solve_var_denom_monomial_lcd",
        "solve_var_denom_binomial_valid",
    }
)
_LINEAR_EQUATION_CLEAR_DENOM_TASKS = frozenset(
    {
        "solve_frac_sum_const",
        "solve_frac_cross_binomial",
        "solve_frac_binomial_sub_const",
        "solve_frac_three_terms_mixed",
        "solve_var_denom_monomial",
        "solve_var_denom_monomial_lcd",
        "solve_var_denom_binomial_valid",
    }
)
_LINEAR_EQUATION_BRACKET_EXPAND_TASKS = frozenset(
    {
        "solve_linear_single_brackets",
        "solve_linear_negative_bracket",
    }
)
_LINEAR_EQUATION_MULTILINE_TASKS = (
    frozenset(
        {
            "solve_linear_both_sides",
            "solve_linear_nested_brackets",
        }
    )
    | _LINEAR_EQUATION_BRACKET_EXPAND_TASKS
    | _LINEAR_EQUATION_CLEAR_DENOM_TASKS
)
_QUAD_EQUATION_MULTILINE_TASKS = frozenset(
    {
        "quad_prefactored_roots",
        "quad_hcf_rearrange",
        "quad_dots_rearrange",
        "quad_trinomial_rearrange",
        "quad_expand_non_zero_rhs",
    }
)
_QUAD_EQUATION_PART_ROLES: dict[str, tuple[str, ...]] = {
    "quad_prefactored_roots": ("root", "root"),
    "quad_hcf_rearrange": ("std_zero", "fact_zero", "root", "root"),
    "quad_dots_rearrange": ("fact_zero", "root", "root"),
    "quad_trinomial_rearrange": ("std_zero", "fact_zero", "root", "root"),
    "quad_expand_non_zero_rhs": ("std_zero", "fact_zero", "root", "root"),
}
_WORD_PROBLEM_MULTIPART_TASKS = frozenset(
    {
        "word_consecutive_integers",
        "word_number_translation",
        "word_rectangle_perimeter",
        "word_consecutive_even_odd",
        "word_age_future_ratio",
    }
)
_WORD_CONSECUTIVE_LIST_TASKS = frozenset(
    {
        "word_consecutive_integers",
        "word_consecutive_even_odd",
    }
)
_GEOMETRY_ANGLE_MATH_TASKS = frozenset(
    {
        "complementary_right_angle_calc",
        "complementary_right_angle_algebraic_calc",
        "parallel_triangle_between_calc",
        "parallel_zigzag_crook_calc",
        "triangle_isosceles_find_base_calc",
        "kite_diag_perp_triangle_calc",
        "kite_full_quad_angle_calc",
    }
)
_GEOM_RETRY_FSM_STATES = frozenset({"S1_SOCRATIC_RETRY", "S2_SOCRATIC_GUIDED"})
_GEOM_LEADING_LHS_EQ_RE = re.compile(
    r"^\s*(?:"
    r"(?:\\(?:measured)?angle|∠)\s*[A-Za-z]{1,3}(?:_\{?[0-9]+\}?)?"
    r"|\\(?:wide)?hat\{[A-Za-z]\}(?:_\{?[0-9]+\}?)?"
    r"|[A-Z]_[0-9]+"
    r"|[A-Z]{2}"
    r"|[a-zA-Z]"
    r")\s*=\s*(.+)$"
)
_GEOM_TRAILING_RHS_EQ_RE = re.compile(
    r"^(.+?)\s*=\s*(?:"
    r"(?:\\(?:measured)?angle|∠)\s*[A-Za-z]{1,3}(?:_\{?[0-9]+\}?)?"
    r"|\\(?:wide)?hat\{[A-Za-z]\}(?:_\{?[0-9]+\}?)?"
    r"|[A-Z]_[0-9]+"
    r"|[A-Z]{2}"
    r"|[a-zA-Z]"
    r")\s*$"
)
_SCI_X_TIMES_RE = re.compile(r"(?<=\d)\s*[xX]\s*(?=10\s*(?:\^|\*\*))")
_UNIT_SUFFIX_RE = re.compile(
    r"\s*(?:\\text\{\s*(?:cm|mm|m|km|years|year|yrs|yr)\s*\}|%|km/h|km|kpa|cm|mm|min|minutes|hours|hrs|hr|h|years|year|yrs|yr|days|day|litres|litre|l|ml|m\\ell|\\ell|rands|rand|usd|eur|gbp)\s*$",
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
    GEOMETRY_STATEMENT_REASON = "geometry_statement_reason"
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
    # Normalize spacing around unary/binary minus, equals, and inequality operators inside math
    s = re.sub(r"-\s+(\d)", r"-\1", s)
    s = re.sub(r"\s*([<>=])\s*", r" \1 ", s)
    return s.strip().lower()


def _normalize_mcq_label_compare(raw: str) -> str:
    """Normalize an MCQ display label (stripping inline $ and \\text{} wrappers) for fallback matching."""
    s = (raw or "").strip()
    s = s.replace("$", "")
    s = re.sub(r"\\(?:text|textrm|mathrm)\{([^{}]*)\}", r"\1", s)
    s = s.replace(r"\dfrac", r"\frac")
    s = s.replace("{,}", ",")
    s = s.replace(r"\;", " ").replace(r"\,", " ")
    s = re.sub(r"\s+", " ", s)
    s = re.sub(r"-\s+(\d)", r"-\1", s)
    s = re.sub(r"\s*([<>=;])\s*", r" \1 ", s)
    return s.strip().lower()


def _extract_mc_option_pair(opt: Any) -> tuple[str, str]:
    """Extract (option_id, label_sa_latex) from a MultipleChoiceOption or dict."""
    if isinstance(opt, dict):
        return str(opt.get("option_id", "")).strip(), str(opt.get("label_sa_latex", "")).strip()
    return (
        str(getattr(opt, "option_id", "")).strip(),
        str(getattr(opt, "label_sa_latex", "")).strip(),
    )


def _grade_single_select_mcq(
    raw_input: str | Sequence[str],
    target_answers: Sequence[str],
    *,
    correct_option_id: str | None = None,
    mc_options: Sequence[Any] | None = None,
) -> GradingOutcome:
    """Canonical grader for single_select_mcq: option_id first, then matched option label fallback."""
    user_str = raw_input if isinstance(raw_input, str) else "; ".join(raw_input)
    user_clean = user_str.strip()
    if not user_clean:
        return GradingOutcome(
            False,
            "VALUE_MISMATCH",
            "Please select an option before submitting.",
        )

    correct_id_clean = correct_option_id.strip() if correct_option_id else None
    option_pairs = [_extract_mc_option_pair(opt) for opt in (mc_options or ())]
    correct_opt_label: str | None = None
    distractor_ids_upper: set[str] = set()
    if correct_id_clean and option_pairs:
        for opt_id, opt_label in option_pairs:
            if opt_id.upper() == correct_id_clean.upper():
                correct_opt_label = opt_label
            elif opt_id:
                distractor_ids_upper.add(opt_id.upper())

    # 1. Canonical option_id match (e.g. "A"-"F")
    if correct_id_clean and user_clean.upper() == correct_id_clean.upper():
        return GradingOutcome(True, "MATCH")

    # 2. If user submitted an explicit distractor option_id, reject immediately
    if user_clean.upper() in distractor_ids_upper:
        return GradingOutcome(
            False,
            "VALUE_MISMATCH",
            "That choice does not match the correct answer.",
        )

    # 3. Backwards-compatible display-label match against the declared correct option
    if correct_opt_label is not None:
        if _normalize_text_choice(user_clean) == _normalize_text_choice(correct_opt_label):
            return GradingOutcome(True, "MATCH")
        if _normalize_mcq_label_compare(user_clean) == _normalize_mcq_label_compare(
            correct_opt_label
        ):
            return GradingOutcome(True, "MATCH")
        for opt_id, opt_label in option_pairs:
            if correct_id_clean and opt_id.upper() == correct_id_clean.upper():
                continue
            if _normalize_mcq_label_compare(user_clean) == _normalize_mcq_label_compare(opt_label):
                return GradingOutcome(
                    False,
                    "VALUE_MISMATCH",
                    "That choice does not match the correct answer.",
                )

    # 4. Fallback to canonical target_answers[0] (legacy MCQs without mc_options)
    if target_answers:
        norm_target = _normalize_text_choice(target_answers[0])
        norm_user = _normalize_text_choice(user_clean)
        if norm_user == norm_target:
            return GradingOutcome(True, "MATCH")
        if _normalize_mcq_label_compare(user_clean) == _normalize_mcq_label_compare(
            target_answers[0]
        ):
            return GradingOutcome(True, "MATCH")

    return GradingOutcome(
        False,
        "VALUE_MISMATCH",
        "That choice does not match the correct answer.",
    )


def _parse_sa_numeric_scalar(
    raw: str,
    *,
    allow_currency_prefix: bool = False,
    allow_decimal_point: bool = False,
) -> tuple[float | None, GradingOutcome | None]:
    """Parse a numeric or currency scalar enforcing strict South African decimal commas (,)."""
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
    scope_msg = detect_off_grade_caps_probe(raw)
    if scope_msg is not None:
        return None, GradingOutcome(
            is_correct=False,
            reason="VALUE_MISMATCH",
            detail_message=scope_msg,
        )
    # Remove SA thousands spaces and thin spaces; preserve LaTeX decimal comma {,} as ','
    s_clean = s.replace(r"\,", "").replace(r"\ ", "").replace(" ", "")
    s_clean = s_clean.replace("{,}", ",")
    if not allow_decimal_point and (
        _DECIMAL_POINT_RE.search(s_clean) or re.search(r"(?:^|[-+])\.\d+", s_clean)
    ):
        return None, GradingOutcome(
            is_correct=False,
            reason="FORMAT_INTERCEPT",
            detail_message=_SA_DECIMAL_COMMA_HINT,
        )
    # Support SA decimal comma (1 250,50); only allow dot formats when allow_decimal_point=True (e.g. target parsing)
    if allow_decimal_point and "," in s_clean and "." in s_clean:
        s_clean = s_clean.replace(",", "")
    elif "," in s_clean:
        s_clean = s_clean.replace(",", ".")
    try:
        return float(s_clean), None
    except ValueError:
        pass
    # Fallback: allow exact fractions like "3/4" via SA lexer
    try:
        lex_input = s.replace(".", ",") if allow_decimal_point else s
        parsed = parse_sa_input(
            lex_input,
            expected_arity=1,
            allow_decimal_point=allow_decimal_point,
        )
        if parsed.is_format_intercept:
            return None, GradingOutcome(
                is_correct=False,
                reason="FORMAT_INTERCEPT",
                detail_message=parsed.format_hint_message or _SA_DECIMAL_COMMA_HINT,
            )
        if parsed.parsed_items:
            return float(parsed.parsed_items[0].evalf()), None
    except Exception:
        pass
    return None, GradingOutcome(
        is_correct=False,
        reason="VALUE_MISMATCH",
        detail_message="Please enter a valid number using South African notation (e.g. 12,50).",
    )


def _is_plain_text_or_inequality_target(target: str) -> bool:
    """Return True if target is a conceptual label, MCQ text, or inequality rather than a SymPy expr."""
    stripped = target.strip().strip("$").strip()
    if not stripped:
        return True
    if is_transformation_mapping_rule_str(stripped):
        return False
    if any(op in stripped for op in ("<", ">", r"\lt", r"\gt", r"\leq", r"\geq")):
        return True
    if stripped.lower() in {
        "undefined",
        "non-real",
        "straight line",
        "hyperbola",
        "surplus",
        "deficit",
        "constant difference",
        "constant ratio",
        "neither",
        "yes",
        "no",
        "option a (simple interest)",
        "option b (compound interest)",
        "commutative property",
        "associative property",
        "distributive property",
        "identity element for addition",
    }:
        return True
    # Expressions with algebraic operators or coefficient-variable products (e.g. 8ab - 3a, 5a^2b + ab^2) are symbolic
    if re.search(r"[\^\*\+/]|\\d?frac|\d[a-zA-Z]", stripped):
        return False
    # Multi-word English text without math operators (3+ letter words; avoids 2-letter products like 'ab' or 'xy')
    words = re.findall(r"[A-Za-z]{3,}", re.sub(r"\\[a-zA-Z]+", "", stripped))
    return any(w.lower() not in {"sqrt", "pi"} for w in words)


def normalize_scientific_input(raw: str) -> str:
    """Normalize plain ``a x 10^n`` shorthand into ``a * 10^n`` for scientific notation tasks."""
    return _SCI_X_TIMES_RE.sub(" * ", raw)


def validate_raw_symbolic_guards(
    raw_input: str,
    *,
    required_form: RequiredASTForm = RequiredASTForm.ANY_EQUIVALENT,
    task_id: str | None = None,
    parsed_exprs: Sequence[sympy.Expr] | None = None,
) -> GradingOutcome | None:
    """Run structural raw-input guards BEFORE SymPy equivalence.

    Returns a failing ``GradingOutcome`` if a guard rejects the input, or ``None`` if allowed.
    """
    cleaned = raw_input.strip()
    cleaned_no_dollars = re.sub(r"^\$+|\$+$", "", cleaned).strip()

    # Guard 1 (gr9_exp_001): Structurally validate a x 10^n with 1 <= |a| < 10 BEFORE SymPy equivalence.
    if required_form == RequiredASTForm.SCIENTIFIC_NOTATION or task_id in _SCI_NOTATION_TASKS:
        sci_parts = parse_scientific_notation_raw(cleaned_no_dollars)
        if sci_parts is None:
            return GradingOutcome(
                is_correct=False,
                reason="FORM_MISMATCH",
                detail_message=(
                    "Write your answer in scientific notation (a × 10^n with 1 digit from 1 to 9 before the comma)."
                ),
            )
        mantissa, _ = sci_parts
        if not (1.0 <= abs(mantissa) < 10.0):
            return GradingOutcome(
                is_correct=False,
                reason="FORM_MISMATCH",
                detail_message=(
                    "Check your mantissa! In scientific notation a × 10^n, "
                    "the number a must satisfy 1 ≤ |a| < 10."
                ),
            )

    # Guard 2 (gr9_exp_002): Require exponential form (base^exp) on law_product_numeric_base.
    if task_id == "law_product_numeric_base":
        exprs = parsed_exprs
        if exprs is None:
            try:
                p_res = parse_sa_input(cleaned_no_dollars, expected_arity=1, allow_decimal_point=True)
                exprs = p_res.parsed_items
            except ValueError:
                exprs = None
        if not exprs or len(exprs) != 1:
            return GradingOutcome(
                is_correct=False,
                reason="FORM_MISMATCH",
                detail_message="Leave your answer in exponential form (base^exponent).",
            )
        u_expr = exprs[0]
        if not (
            isinstance(u_expr, sympy.Pow)
            and isinstance(u_expr.args[0], sympy.Integer)
            and isinstance(u_expr.args[1], sympy.Integer)
            and int(u_expr.args[1]) >= 2
        ):
            return GradingOutcome(
                is_correct=False,
                reason="FORM_MISMATCH",
                detail_message=(
                    "Leave your answer as a single power in exponential form (base^exponent), "
                    "not as a fully evaluated whole number or unsimplified product."
                ),
            )

    # Guard 3 (gr9_exp_003): Reject any raw answer still containing a negative exponent (^- or ^{-).
    if required_form == RequiredASTForm.POSITIVE_EXPONENTS_ONLY or task_id in _POS_EXP_ONLY_TASKS:
        if _RAW_NEGATIVE_EXPONENT_RE.search(cleaned_no_dollars):
            return GradingOutcome(
                is_correct=False,
                reason="FORM_MISMATCH",
                detail_message=(
                    "Write your final answer with positive exponents only (no negative exponents remaining)."
                ),
            )

    # Guard 4 (gr9_num_004): Strict prime-factorisation AST guard (reject raw composites and '1 * n').
    if required_form == RequiredASTForm.PRIME_FACTORISATION or task_id in _PRIME_FACTORISATION_TASKS:
        exprs = parsed_exprs
        if exprs is None:
            try:
                p_res = parse_sa_input(cleaned_no_dollars, expected_arity=1, allow_decimal_point=True)
                exprs = p_res.parsed_items
            except ValueError:
                exprs = None
        if exprs and len(exprs) == 1:
            ok, msg = validate_ast_form(exprs[0], RequiredASTForm.PRIME_FACTORISATION)
            if not ok:
                return GradingOutcome(is_correct=False, reason="FORM_MISMATCH", detail_message=msg)

    # Guard 5 (gr9_num_003): Reject unsimplified echo inputs on evaluate_identity_or_zero_rule (e.g. '62 * 1').
    if required_form == RequiredASTForm.STANDARD_DECIMAL_OR_INT or task_id in _STANDARD_INT_EVAL_TASKS:
        exprs = parsed_exprs
        if exprs is None:
            try:
                p_res = parse_sa_input(cleaned_no_dollars, expected_arity=1, allow_decimal_point=True)
                exprs = p_res.parsed_items
            except ValueError:
                exprs = None
        if exprs and len(exprs) == 1:
            ok, msg = validate_ast_form(exprs[0], RequiredASTForm.STANDARD_DECIMAL_OR_INT)
            if not ok:
                return GradingOutcome(is_correct=False, reason="FORM_MISMATCH", detail_message=msg)

    # Guard 6 (gr9_num_003): Reject unsimplified / uncollected like terms (e.g. '4 + (y + 11)').
    if task_id in _EXPANDED_COLLECT_TASKS:
        exprs = parsed_exprs
        if exprs is None:
            try:
                p_res = parse_sa_input(cleaned_no_dollars, expected_arity=1, allow_decimal_point=True)
                exprs = p_res.parsed_items
            except ValueError:
                exprs = None
        if exprs and len(exprs) == 1:
            ok, msg = validate_ast_form(exprs[0], RequiredASTForm.EXPANDED_POLYNOMIAL)
            if not ok:
                return GradingOutcome(is_correct=False, reason="FORM_MISMATCH", detail_message=msg)

    # Guard 6b (gr9_alg_012): Single-fraction algebraic subtraction requires expanded simplified numerator.
    if task_id in _ALG_FRAC_EXPANDED_NUM_SINGLE_TASKS:
        exprs = parsed_exprs
        if exprs is None:
            try:
                p_res = parse_sa_input(cleaned_no_dollars, expected_arity=1, allow_decimal_point=True)
                exprs = p_res.parsed_items
            except ValueError:
                exprs = None
        if exprs and len(exprs) == 1:
            ok, msg = is_simplified_rational_ast(exprs[0], require_expanded_numerator=True)
            if not ok:
                return GradingOutcome(is_correct=False, reason="FORM_MISMATCH", detail_message=msg)

    # Guard 7 (gr9_pat_003): Strict AST echo/simplification guard on geometric general rules a * r^(n - 1).
    if task_id in _GEOM_RULE_TASKS:
        exprs = parsed_exprs
        if exprs is None:
            try:
                p_res = parse_sa_input(cleaned_no_dollars, expected_arity=1, allow_decimal_point=True)
                exprs = p_res.parsed_items
            except ValueError:
                exprs = None
        if exprs and len(exprs) == 1:
            u_expr = exprs[0]
            # Reject top-level additive echoes like 'a * r^(n - 1) + 0'
            if isinstance(u_expr, sympy.Add):
                return GradingOutcome(
                    is_correct=False,
                    reason="FORM_MISMATCH",
                    detail_message="Write the geometric general term cleanly in the form a * r^(n - 1).",
                )
            # Inspect every Pow and Mul in the unevaluated AST for unsimplified echoes
            has_n_pow = False
            for sub in sympy.preorder_traversal(u_expr):
                if isinstance(sub, sympy.Pow):
                    base_arg, exp_arg = sub.args[0], sub.args[1]
                    if exp_arg.free_symbols:
                        has_n_pow = True
                        # Reject unreduced numeric fractions inside the ratio base, e.g. (8/4)^(n-1) or (16/64)^(n-1)
                        if isinstance(base_arg, sympy.Mul):
                            b_nums: list[int] = []
                            b_dens: list[int] = []
                            for bf in base_arg.args:
                                if isinstance(bf, sympy.Integer):
                                    b_nums.append(int(bf))
                                elif (
                                    isinstance(bf, sympy.Pow)
                                    and bf.args[1] == -1
                                    and isinstance(bf.args[0], sympy.Integer)
                                ):
                                    b_dens.append(int(bf.args[0]))
                                else:
                                    return GradingOutcome(
                                        is_correct=False,
                                        reason="FORM_MISMATCH",
                                        detail_message="Simplify the constant ratio r completely before raising it to (n - 1).",
                                    )
                            if len(b_nums) != 1 or len(b_dens) != 1 or b_dens[0] <= 1 or math.gcd(abs(b_nums[0]), abs(b_dens[0])) > 1:
                                return GradingOutcome(
                                    is_correct=False,
                                    reason="FORM_MISMATCH",
                                    detail_message="Simplify the constant ratio r to lowest terms before writing r^(n - 1).",
                                )
                        elif isinstance(base_arg, (sympy.Add, sympy.Pow)):
                            return GradingOutcome(
                                is_correct=False,
                                reason="FORM_MISMATCH",
                                detail_message="Simplify the constant ratio r before writing r^(n - 1).",
                            )
                        # Reject unsimplified constant arithmetic in the exponent (e.g. n - 2 + 1)
                        if isinstance(exp_arg, sympy.Add):
                            const_terms = [t for t in exp_arg.args if not t.free_symbols]
                            if len(const_terms) > 1 or any(t == 0 for t in const_terms):
                                return GradingOutcome(
                                    is_correct=False,
                                    reason="FORM_MISMATCH",
                                    detail_message="Simplify the exponent expression (use n - 1).",
                                )
                    elif exp_arg != -1:
                        # Reject unsimplified numeric power factor outside the n-power, e.g. 2^2 * 2^(n-1)
                        return GradingOutcome(
                            is_correct=False,
                            reason="FORM_MISMATCH",
                            detail_message="Simplify numeric factors cleanly in the form a * r^(n - 1).",
                        )
            if not has_n_pow:
                return GradingOutcome(
                    is_correct=False,
                    reason="FORM_MISMATCH",
                    detail_message="Write the geometric general term using an exponent in n: a * r^(n - 1).",
                )
            # Reject top-level Mul with trivial '* 1', multiple integer coefficients, or division outside the base (e.g. a * r^n / r)
            if isinstance(u_expr, sympy.Mul):
                flat: list[sympy.Expr] = []
                stack = [u_expr]
                while stack:
                    cur = stack.pop()
                    if isinstance(cur, sympy.Mul):
                        stack.extend(cur.args)
                    else:
                        flat.append(cur)
                int_factors = [f for f in flat if isinstance(f, sympy.Integer)]
                inv_factors = [f for f in flat if isinstance(f, sympy.Pow) and f.args[1] == -1]
                if len(int_factors) > 1 or any(int(f) == 1 for f in int_factors) or inv_factors:
                    return GradingOutcome(
                        is_correct=False,
                        reason="FORM_MISMATCH",
                        detail_message="Write the general term cleanly as a * r^(n - 1) without extra unsimplified factors or division.",
                    )

    return None


def _split_multi_line_steps(raw_input: str | Sequence[str]) -> list[str]:
    """Split a multi-line guided-steps response (list, JSON array, newlines, or semicolons)."""
    if not isinstance(raw_input, str):
        return [str(item).strip() for item in raw_input if str(item).strip()]
    cleaned = raw_input.strip()
    if not cleaned:
        return []
    if cleaned.startswith("[") and cleaned.endswith("]"):
        try:
            parsed = json.loads(cleaned)
            if isinstance(parsed, list):
                return [str(item).strip() for item in parsed if str(item).strip()]
        except json.JSONDecodeError:
            pass
    if "\n" in cleaned:
        return [line.strip() for line in cleaned.splitlines() if line.strip()]
    if ";" in cleaned:
        return [seg.strip() for seg in cleaned.split(";") if seg.strip()]
    return [cleaned]


def _check_bracket_balance(raw_line: str, step_num: int) -> str | None:
    """Return a specific 1-based line diagnostic if parentheses or square brackets are unbalanced."""
    stripped = raw_line.replace(r"\left", "").replace(r"\right", "")
    paren_depth = 0
    square_depth = 0
    for ch in stripped:
        if ch == "(":
            paren_depth += 1
        elif ch == ")":
            paren_depth -= 1
            if paren_depth < 0:
                return (
                    f"Step {step_num} has an unmatched ')' bracket — "
                    f"check that every '(' has a matching ')'."
                )
        elif ch == "[":
            square_depth += 1
        elif ch == "]":
            square_depth -= 1
            if square_depth < 0:
                return (
                    f"Step {step_num} has an unmatched ']' bracket — "
                    f"check that every '[' has a matching ']'."
                )
    if paren_depth > 0:
        return (
            f"Step {step_num} has an unmatched '(' bracket (missing ')') — "
            f"check that every '(' has a matching ')'."
        )
    if square_depth > 0:
        return (
            f"Step {step_num} has an unmatched '[' bracket (missing ']') — "
            f"check that every '[' has a matching ']'."
        )
    return None


def _has_pow_in_denominator(expr: sympy.Expr) -> bool:
    """Return True if ``expr`` represents a fraction with an exponential power in its denominator."""
    for sub in sympy.preorder_traversal(expr):
        if isinstance(sub, sympy.Pow) and sub.args[1] == -1:
            inner = sub.args[0]
            if isinstance(inner, sympy.Pow) and inner.args[1] != -1:
                return True
            if any(
                isinstance(child, sympy.Pow) and child.args[1] != -1
                for child in sympy.preorder_traversal(inner)
            ):
                return True
    return False


def _has_direct_neg_exponent(expr: sympy.Expr) -> bool:
    """Return True if ``expr`` is a power with a negative integer exponent (e.g. 5^(-3), not 1/5^3)."""
    return (
        isinstance(expr, sympy.Pow)
        and isinstance(expr.args[1], sympy.Integer)
        and int(expr.args[1]) < 0
        and not _has_pow_in_denominator(expr)
    )


def _has_pos_int_power(expr: sympy.Expr) -> bool:
    """Return True if ``expr`` is a numeric base raised to an integer power >= 2 (e.g. 2^4)."""
    return (
        isinstance(expr, sympy.Pow)
        and isinstance(expr.args[0], sympy.Integer)
        and isinstance(expr.args[1], sympy.Integer)
        and int(expr.args[1]) >= 2
    )


def _extract_numeric_base(expr: sympy.Expr) -> int | None:
    """Return the innermost numeric base of a Pow or nested Pow (e.g. (2^2)^(x+1) -> 2)."""
    cur = expr
    while isinstance(cur, sympy.Pow):
        cur = cur.args[0]
    if isinstance(cur, sympy.Integer):
        return int(cur)
    return None


def _extract_denom_numeric_base(expr: sympy.Expr) -> int | None:
    """Return the numeric base of an exponential power in the denominator (e.g. 1/2^4 -> 2)."""
    for sub in sympy.preorder_traversal(expr):
        if isinstance(sub, sympy.Pow) and sub.args[1] == -1:
            inner = sub.args[0]
            if isinstance(inner, sympy.Pow) and inner.args[1] != -1:
                return _extract_numeric_base(inner)
            for child in sympy.preorder_traversal(inner):
                if isinstance(child, sympy.Pow) and child.args[1] != -1:
                    base = _extract_numeric_base(child)
                    if base is not None:
                        return base
    return None


def _extract_fraction_neg_exp_step1(
    target_answers: Sequence[str],
    seed_parameters: dict[str, Any] | None = None,
) -> str | None:
    """Build the optional Step 1 (``base^x = 1/base^k``) for ``exp_eq_fraction_negative_exponent``."""
    if seed_parameters and "base" in seed_parameters and "k" in seed_parameters:
        try:
            base_v = int(seed_parameters["base"])
            k_v = int(seed_parameters["k"])
            if base_v >= 2 and k_v >= 1:
                return f"{base_v}^x = 1/{base_v}^{k_v}"
        except (TypeError, ValueError):
            pass
    if target_answers and "=" in target_answers[0]:
        sides = [s.strip() for s in re.sub(r"^\$+|\$+$", "", target_answers[0]).split("=")]
        if len(sides) == 2:
            try:
                p_lhs = parse_sa_input(sides[0], expected_arity=1, allow_decimal_point=True)
                p_rhs = parse_sa_input(sides[1], expected_arity=1, allow_decimal_point=True)
                if p_lhs.parsed_items and p_rhs.parsed_items:
                    lhs_e, rhs_e = p_lhs.parsed_items[0], p_rhs.parsed_items[0]
                    if _has_direct_neg_exponent(rhs_e):
                        base_v = _extract_numeric_base(rhs_e)
                        k_v = -int(rhs_e.args[1])
                        if base_v is not None and k_v >= 1:
                            return f"{sides[0]} = 1/{base_v}^{k_v}"
                    elif _has_direct_neg_exponent(lhs_e):
                        base_v = _extract_numeric_base(lhs_e)
                        k_v = -int(lhs_e.args[1])
                        if base_v is not None and k_v >= 1:
                            return f"1/{base_v}^{k_v} = {sides[1]}"
            except ValueError:
                pass
    return None


def _has_exponential_pow(expr: sympy.Expr, raw: str) -> bool:
    """Return True if ``expr`` contains an exponential power, ignoring plain numeric division ``a / b``."""
    has_raw_neg_exp = bool(_RAW_NEGATIVE_EXPONENT_RE.search(raw))
    for sub in sympy.preorder_traversal(expr):
        if isinstance(sub, sympy.Pow):
            # Division like '375/3' parses as Mul(375, Pow(3, -1)) with no negative exponent syntax.
            if sub.args[1] == -1 and not has_raw_neg_exp and not sub.args[0].free_symbols:
                continue
            return True
    return False


def _side_matches_structural_step(
    user_expr: sympy.Expr,
    target_expr: sympy.Expr,
    *,
    user_raw: str,
    target_raw: str,
) -> tuple[bool, str | None]:
    """Validate both structural progress and symbolic equivalence for one side of an equation step."""
    # 1. Target has exponential power in denominator (e.g. 1 / 5^3): reject 1/125 or 5^-3
    if _has_pow_in_denominator(target_expr):
        if not _has_pow_in_denominator(user_expr):
            return False, "Rewrite the denominator in exponential form (e.g. 1 / base^k)."
        t_dbase = _extract_denom_numeric_base(target_expr)
        u_dbase = _extract_denom_numeric_base(user_expr)
        if t_dbase is not None and u_dbase is not None and u_dbase != t_dbase:
            return False, f"Rewrite the denominator using base {t_dbase}."
    # 2. Target has direct negative exponent (e.g. 5^-3): reject fraction 1/5^3 or 1/125
    elif _has_direct_neg_exponent(target_expr):
        if _has_pow_in_denominator(user_expr) or not _RAW_NEGATIVE_EXPONENT_RE.search(user_raw):
            return False, "Use the negative exponent law to write the power with a negative exponent (base^(-k))."
        t_base = _extract_numeric_base(target_expr)
        u_base = _extract_numeric_base(user_expr)
        if t_base is not None and u_base is not None and u_base != t_base:
            return False, f"Rewrite the power using base {t_base} with a negative exponent."
    # 3. Target is a numeric power (e.g. 2^4): reject unevaluated plain integer (16)
    elif _has_pos_int_power(target_expr):
        if not _has_pos_int_power(user_expr):
            return False, "Write the number in exponential form using the common prime base."
    # 4. Target is a power with variable exponent (e.g. (2^2)^(x+1) or 2^(2x+2) or 3^(x+1))
    elif isinstance(target_expr, sympy.Pow):
        if not isinstance(user_expr, sympy.Pow):
            return False, "Isolate the single exponential term on this side."
        t_base = _extract_numeric_base(target_expr)
        u_base = _extract_numeric_base(user_expr)
        if t_base is not None and u_base is not None and u_base != t_base:
            return False, f"Rewrite the base using prime base {t_base}."
        # If target is already simplified (not nested Pow(Pow(...))) and user still has nested Pow, allow only if target is nested
        if not isinstance(target_expr.args[0], sympy.Pow) and isinstance(user_expr.args[0], sympy.Pow):
            return False, "Multiply the exponents together to remove the outer brackets."
    # 5. Target has NO exponential Pow (e.g. equating exponents: x + 1 = 4, or isolated RHS integer 81 or 375/3)
    elif not _has_exponential_pow(target_expr, target_raw):
        if _has_exponential_pow(user_expr, user_raw):
            return False, "Drop the equal bases and equate only the exponents."

    if user_expr == target_expr:
        return True, None

    eq_check = verify_symbolic_equivalence(
        user_exprs=(user_expr,),
        target_exprs=(target_expr,),
        required_form=RequiredASTForm.ANY_EQUIVALENT,
        timeout_ms=2000,
    )
    if not eq_check.is_correct:
        return False, "This side is not mathematically equivalent to the expected step."
    return True, None


def _matches_inverse_first_step(
    u_lhs: sympy.Expr,
    u_rhs: sympy.Expr,
    *,
    target_answers: Sequence[str],
    seed_parameters: dict[str, Any] | None = None,
) -> bool:
    """Allow Step 1 of ``fnc_find_input_inverse_steps`` to show the first inverse-operation line.

    Accepts equations like ``2x = 18 - 4`` (or ``18 - 4 = 2x`` / ``3x = 16 + 5``) where one side
    equals ``m*x`` and the other side is an unsimplified additive expression (``sympy.Add``)
    with no free symbols that evaluates to ``y_val - c`` (``mx_val``). Rejects already-simplified
    Step 2 echoes like ``2x = 14``.
    """
    m_expr: sympy.Expr | None = None
    expected_const: sympy.Expr | None = None

    if seed_parameters and all(k in seed_parameters for k in ("m", "c", "y_val")):
        try:
            m_val = sympy.Integer(int(seed_parameters["m"]))
            c_val = sympy.Integer(int(seed_parameters["c"]))
            y_val = sympy.Integer(int(seed_parameters["y_val"]))
            m_expr = m_val * sympy.Symbol("x")
            expected_const = y_val - c_val
        except Exception:
            m_expr = None
            expected_const = None

    if (m_expr is None or expected_const is None) and len(target_answers) >= 2 and "=" in target_answers[1]:
        step2_sides = [s.strip() for s in re.sub(r"^\$+|\$+$", "", target_answers[1]).split("=")]
        if len(step2_sides) == 2:
            try:
                p0 = parse_sa_input(step2_sides[0], expected_arity=1, allow_decimal_point=True)
                p1 = parse_sa_input(step2_sides[1], expected_arity=1, allow_decimal_point=True)
                if p0.parsed_items and p1.parsed_items:
                    e0, e1 = p0.parsed_items[0], p1.parsed_items[0]
                    if e0.free_symbols and not e1.free_symbols:
                        m_expr, expected_const = e0, e1
                    elif e1.free_symbols and not e0.free_symbols:
                        m_expr, expected_const = e1, e0
            except ValueError:
                pass

    if m_expr is None or expected_const is None:
        return False

    def _pair_matches(var_side: sympy.Expr, const_side: sympy.Expr) -> bool:
        # Require an unsimplified additive inverse-operation expression (e.g. 18 - 4, 16 + 5),
        # never a plain integer echo of Step 2 (e.g. 14).
        if not isinstance(const_side, sympy.Add) or const_side.free_symbols:
            return False
        if not var_side.free_symbols:
            return False
        var_check = verify_symbolic_equivalence(
            user_exprs=(var_side,),
            target_exprs=(m_expr,),
            required_form=RequiredASTForm.ANY_EQUIVALENT,
            timeout_ms=2000,
        )
        if not var_check.is_correct:
            return False
        const_check = verify_symbolic_equivalence(
            user_exprs=(const_side,),
            target_exprs=(expected_const,),
            required_form=RequiredASTForm.ANY_EQUIVALENT,
            timeout_ms=2000,
        )
        return const_check.is_correct

    return _pair_matches(u_lhs, u_rhs) or _pair_matches(u_rhs, u_lhs)


def _has_unexpanded_bracket_product(expr: sympy.Expr) -> bool:
    """Return True if ``expr`` still contains unexpanded bracket products or powers of sums."""
    for sub in sympy.preorder_traversal(expr):
        if isinstance(sub, sympy.Mul):
            if any(isinstance(arg, sympy.Add) and arg.free_symbols for arg in sub.args):
                return True
        if isinstance(sub, sympy.Pow) and isinstance(sub.args[0], sympy.Add):
            if (
                sub.args[0].free_symbols
                and isinstance(sub.args[1], sympy.Integer)
                and int(sub.args[1]) >= 2
            ):
                return True
    return False


def _has_unexpanded_nonunit_product(expr: sympy.Expr) -> bool:
    """Return True if ``expr`` has an unsplit fraction or non-unit factor multiplying an algebraic sum.

    Allows unary negation of a sum like ``-(4x^2 - 12x)`` (intermediate sign-distribution step),
    while still rejecting unexpanded ``-4(x^2 - 3x)``, ``(x + 1)(x + 2)``, or ``(10x^3 - 6x^2)/(2x)``.
    """
    for sub in sympy.preorder_traversal(expr):
        if isinstance(sub, sympy.Mul):
            factors = _flatten_mul_factors(sub)
            has_add = any(isinstance(f, sympy.Add) and f.free_symbols for f in factors)
            if not has_add:
                continue
            other_factors = [f for f in factors if not (isinstance(f, sympy.Add) and f.free_symbols)]
            if len([f for f in factors if isinstance(f, sympy.Add) and f.free_symbols]) >= 2:
                return True
            for of in other_factors:
                if isinstance(of, sympy.Integer) and int(of) in (-1, 1):
                    continue
                return True
        if isinstance(sub, sympy.Pow) and isinstance(sub.args[0], sympy.Add):
            if (
                sub.args[0].free_symbols
                and isinstance(sub.args[1], sympy.Integer)
                and int(sub.args[1]) >= 2
            ):
                return True
    return False


def _has_inner_negated_sum(expr: sympy.Expr) -> bool:
    """Return True if an Add expression still contains an unexpanded negated binomial like -(x + c)."""
    for sub in sympy.preorder_traversal(expr):
        if isinstance(sub, sympy.Add):
            for term in _flatten_add_terms(sub):
                if isinstance(term, sympy.Mul):
                    factors = _flatten_mul_factors(term)
                    has_add = any(isinstance(f, sympy.Add) and f.free_symbols for f in factors)
                    has_neg = any(isinstance(f, sympy.Integer) and int(f) < 0 for f in factors)
                    if has_add and has_neg:
                        return True
    return False


def _extract_nested_bracket_inner_add(expr: sympy.Expr) -> sympy.Add | None:
    """Return the single algebraic additive bracket factor of ``kx[inner]`` (or ``None`` if expanded/invalid)."""
    if not isinstance(expr, sympy.Mul):
        return None
    factors = _flatten_mul_factors(expr)
    add_factors = [f for f in factors if isinstance(f, sympy.Add) and f.free_symbols]
    if len(add_factors) != 1:
        return None
    outside_factors = [f for f in factors if f is not add_factors[0]]
    if not any(f.free_symbols for f in outside_factors):
        return None
    return add_factors[0]


def _has_uncollected_variable_like_terms(expr: sympy.Add) -> bool:
    """Return True if ``expr`` has at least two non-zero terms sharing the same algebraic variable signature."""
    seen_var_sigs: set[sympy.Expr] = set()
    for term in _flatten_add_terms(expr):
        if not term.free_symbols:
            continue
        expanded_t = sympy.expand(term.doit())
        if expanded_t == 0 or isinstance(expanded_t, sympy.Add):
            continue
        _, rest = expanded_t.as_coeff_mul()
        sig = sympy.Mul(*rest)
        if sig in seen_var_sigs:
            return True
        seen_var_sigs.add(sig)
    return False


def _has_unreduced_monomial_fraction(expr: sympy.Expr) -> bool:
    """Return True if any additive term contains an unreduced fraction (common numeric or variable factor)."""
    for term in _flatten_add_terms(expr):
        factors = _flatten_mul_factors(term)
        has_denom = any(isinstance(f, sympy.Pow) and f.args[1] == -1 for f in factors)
        if not has_denom:
            continue
        num_c = 1
        den_c = 1
        num_vars: set[sympy.Symbol] = set()
        den_vars: set[sympy.Symbol] = set()
        for f in factors:
            if isinstance(f, sympy.Pow) and f.args[1] == -1:
                inner = f.args[0]
                if isinstance(inner, sympy.Integer):
                    den_c *= int(inner)
                elif isinstance(inner, sympy.Symbol):
                    den_vars.add(inner)
                elif isinstance(inner, sympy.Pow):
                    if isinstance(inner.args[0], sympy.Integer) and isinstance(inner.args[1], sympy.Integer):
                        den_c *= int(inner.args[0]) ** abs(int(inner.args[1]))
                    else:
                        den_vars.update(inner.free_symbols)
                else:
                    den_vars.update(inner.free_symbols)
            elif isinstance(f, sympy.Integer):
                num_c *= int(f)
            elif isinstance(f, sympy.Symbol):
                num_vars.add(f)
            else:
                num_vars.update(f.free_symbols)
        if abs(den_c) > 1 and math.gcd(abs(num_c), abs(den_c)) > 1:
            return True
        if abs(den_c) == 1 and not den_vars:
            return True
        if num_vars & den_vars:
            return True
    return False


def _has_matching_common_bracket(
    expr: sympy.Expr,
    *,
    exact_term_order: bool = False,
) -> bool:
    """Return True if ``expr`` is a 2-term sum whose terms share a matching binomial/polynomial bracket."""
    if not isinstance(expr, sympy.Add):
        return False
    terms = _flatten_add_terms(expr)
    if len(terms) != 2:
        return False
    term_brackets: list[list[sympy.Add]] = []
    for term in terms:
        brackets = [
            f
            for f in _flatten_mul_factors(term)
            if isinstance(f, sympy.Add) and f.free_symbols
        ]
        if not brackets:
            return False
        term_brackets.append(brackets)
    for b1 in term_brackets[0]:
        for b2 in term_brackets[1]:
            if exact_term_order:
                if _flatten_add_terms(b1) == _flatten_add_terms(b2):
                    return True
            else:
                try:
                    if sympy.simplify(sympy.expand(b1 - b2)) == 0:
                        return True
                except Exception:
                    continue
    return False


def _all_add_factors_primitive(expr: sympy.Expr) -> bool:
    """Return True if every additive bracket factor in ``expr`` has numerical content 1 over ZZ."""
    factors = _flatten_mul_factors(expr)
    add_factors = [f for f in factors if isinstance(f, sympy.Add) and f.free_symbols]
    if not add_factors:
        return False
    for af in add_factors:
        try:
            expanded = sympy.expand(af.doit())
            syms = sorted(expanded.free_symbols, key=lambda s: s.name)
            poly = sympy.Poly(expanded, *syms, domain="ZZ")
            content, _ = poly.factor_list()
            if abs(int(content)) > 1:
                return False
        except Exception:
            return False
    return True


def _extract_single_fraction_parts(
    expr: sympy.Expr,
) -> tuple[sympy.Expr, sympy.Expr, int] | None:
    """If ``expr`` is a single fraction (non-Add with non-empty denominator), return (num, den, den_deg)."""
    if isinstance(expr, sympy.Add):
        return None
    num_factors, den_factors = _split_unevaluated_fraction(expr)
    if not den_factors:
        return None
    num_expr = (
        sympy.Integer(1)
        if not num_factors
        else (num_factors[0] if len(num_factors) == 1 else sympy.Mul(*num_factors, evaluate=False))
    )
    den_expr = (
        den_factors[0] if len(den_factors) == 1 else sympy.Mul(*den_factors, evaluate=False)
    )
    try:
        exp_den = sympy.expand(den_expr.doit())
        syms = sorted(exp_den.free_symbols, key=lambda s: s.name)
        den_deg = int(sympy.Poly(exp_den, *syms).total_degree()) if syms else 0
    except Exception:
        den_deg = 0
    return num_expr, den_expr, den_deg


def _has_unfactored_high_degree_add(expr: sympy.Expr) -> bool:
    """Return True if any additive factor inside ``expr`` is a polynomial of degree >= 2 (unfactored quadratic/higher)."""
    for sub in sympy.preorder_traversal(expr):
        if isinstance(sub, sympy.Add) and sub.free_symbols:
            try:
                expanded = sympy.expand(sub.doit())
                syms = sorted(expanded.free_symbols, key=lambda s: s.name)
                if syms and sympy.Poly(expanded, *syms).total_degree() >= 2:
                    return True
            except Exception:
                continue
    return False


def _has_negative_x_binomial_denominator(expr: sympy.Expr) -> bool:
    """Return True if any denominator factor is an unflipped reversed linear binomial (a - x)."""
    x_sym = sympy.Symbol("x")
    for sub in sympy.preorder_traversal(expr):
        if isinstance(sub, sympy.Pow) and sub.args[1] == -1:
            base = sub.args[0]
            for factor in _flatten_mul_factors(base):
                if isinstance(factor, sympy.Add) and x_sym in factor.free_symbols:
                    try:
                        poly = sympy.Poly(sympy.expand(factor.doit()), x_sym)
                        if poly.degree() == 1 and int(poly.LC()) < 0:
                            return True
                    except Exception:
                        continue
    return False


def _is_hcf_factored_two_fraction_step(expr: sympy.Expr) -> bool:
    """Return True if ``expr`` is a 2-term sum/difference of linear-denominator fractions where HCF extraction is shown.

    Accepts literal Step 1 progressions for ``sub_hcf_shared_binomial_denom`` such as
    ``7x/(2(x - 2)) - (x + 2)/(x - 2)`` (or scaled ``7x/(2(x - 2)) - (2(x + 2))/(2(x - 2))``),
    while rejecting unfactored prompt echoes like ``7x/(2x - 4) - (x + 2)/(x - 2)``
    and quadratic LCD bloat.
    """
    if not isinstance(expr, sympy.Add):
        return False
    terms = _flatten_add_terms(expr)
    if len(terms) != 2:
        return False
    has_factored_hcf_den = False
    for term in terms:
        parts = _extract_single_fraction_parts(term)
        if parts is None:
            return False
        _, den_expr, den_deg = parts
        if den_deg != 1:
            return False
        fact_ok, _ = is_completely_factored_ast(den_expr)
        if fact_ok:
            has_factored_hcf_den = True
        elif isinstance(den_expr, sympy.Add) and den_expr.free_symbols:
            try:
                expanded = sympy.expand(den_expr.doit())
                syms = sorted(expanded.free_symbols, key=lambda s: s.name)
                poly = sympy.Poly(expanded, *syms, domain="ZZ")
                content, _ = poly.factor_list()
                if abs(int(content)) > 1:
                    return False
            except Exception:
                return False
        else:
            return False
    return has_factored_hcf_den


def _has_nested_bracket_product(expr: sympy.Expr) -> bool:
    """Return True if ``expr`` still contains a nested bracket product like ``2(3 - 2(x - 1))``."""
    for sub in sympy.preorder_traversal(expr):
        if isinstance(sub, sympy.Mul):
            for arg in sub.args:
                if isinstance(arg, sympy.Add) and arg.free_symbols:
                    if _has_unexpanded_bracket_product(arg):
                        return True
    return False


def _has_any_fraction_denominator(expr: sympy.Expr) -> bool:
    """Return True if ``expr`` contains any un-cleared fraction or negative-power denominator."""
    for sub in sympy.preorder_traversal(expr):
        if isinstance(sub, sympy.Pow) and sub.args[1].is_number:
            try:
                if float(sub.args[1]) < 0:
                    return True
            except Exception:
                continue
        if isinstance(sub, sympy.Rational) and not isinstance(sub, sympy.Integer):
            return True
    return False


def _is_simplified_numeric_root(expr: sympy.Expr) -> tuple[bool, str | None]:
    """Verify a variable-free numeric root is fully simplified (integer, reduced fraction, or decimal)."""
    if expr.free_symbols:
        return False, "Isolate the variable completely so your final value contains only a number."
    for sub in sympy.preorder_traversal(expr):
        if isinstance(sub, sympy.Pow) and sub.args[1] != -1:
            return False, "Evaluate powers completely to give a simplified final number."
    ok, msg = is_simplified_rational_ast(expr, require_expanded_numerator=False)
    if not ok:
        return False, msg or "Simplify your final fraction to lowest terms."
    return True, None


_THEREFORE_PREFIX_RE = re.compile(
    r"^\s*(?:\\therefore|∴|therefore\b)\s*", flags=re.IGNORECASE
)
_CANCEL_CMD_RE = re.compile(r"\\cancel\{([^{}]+)\}(?:[\^_]\{[^{}]*\})*")
_RESTRICTION_LABEL_RE = re.compile(
    r"^\s*(?:\\text\{\s*(?:domain\s+)?restriction\s*:?\s*\}|(?:domain\s+)?restriction\s*:?)\s*",
    flags=re.IGNORECASE,
)
_NEQ_SPLIT_RE = re.compile(r"(?:\\neq|≠|!=|=/=|<>)", flags=re.IGNORECASE)
_OR_CLAUSE_SPLIT_RE = re.compile(r"(?:\\text\{\s*or\s*\}|\bor\b)", flags=re.IGNORECASE)
_ROOTS_CLAUSE_SPLIT_RE = re.compile(
    r"(?:\\text\{\s*or\s*\}|\bor\b|;|(?<!\d),|,(?!\d))", flags=re.IGNORECASE
)


def _strip_math_decorations(raw: str) -> str:
    """Strip surrounding '$', optional '\\therefore' / '∴', '\\quad', and '\\cancel{...}' markup."""
    s = re.sub(r"^\$+|\$+$", "", raw.strip()).strip()
    s = _THEREFORE_PREFIX_RE.sub("", s).strip()
    s = s.replace(r"\qquad", " ").replace(r"\quad", " ")
    s = _CANCEL_CMD_RE.sub(r"\1", s)
    return s.strip()


def _parse_equation_sides(
    raw_eq: str,
    *,
    allow_decimal_point: bool = False,
) -> tuple[sympy.Expr, sympy.Expr] | None:
    """Parse an equation string containing strictly one '=' into ``(lhs_ast, rhs_ast)``."""
    cleaned = _strip_math_decorations(raw_eq)
    sides = [s.strip() for s in cleaned.split("=")]
    if len(sides) != 2 or not sides[0] or not sides[1]:
        return None
    try:
        lhs_p = parse_sa_input(
            sides[0], expected_arity=1, allow_decimal_point=allow_decimal_point
        )
        rhs_p = parse_sa_input(
            sides[1], expected_arity=1, allow_decimal_point=allow_decimal_point
        )
    except ValueError:
        return None
    if (
        lhs_p.is_format_intercept
        or rhs_p.is_format_intercept
        or not lhs_p.parsed_items
        or not rhs_p.parsed_items
    ):
        return None
    return lhs_p.parsed_items[0], rhs_p.parsed_items[0]


def _parse_restriction_line(raw_line: str) -> tuple[sympy.Expr | None, str | None]:
    """Parse a domain restriction line (e.g. 'x != 2', 'x ≠ 2', 'Restriction: x ≠ 2')."""
    s = re.sub(r"^\$+|\$+$", "", raw_line.strip()).strip()
    s = _RESTRICTION_LABEL_RE.sub("", s).strip()
    s = re.sub(r"^\$+|\$+$", "", s).strip()
    if not _NEQ_SPLIT_RE.search(s):
        return None, "State the domain restriction on Step 1 using 'x != k' or 'x ≠ k'."
    parts = [p.strip() for p in _NEQ_SPLIT_RE.split(s)]
    if len(parts) != 2 or not parts[0] or not parts[1]:
        return None, "Write the domain restriction clearly as 'x != k' (for example, x != 0)."
    try:
        lhs_p = parse_sa_input(parts[0], expected_arity=1, allow_decimal_point=True)
        rhs_p = parse_sa_input(parts[1], expected_arity=1, allow_decimal_point=True)
    except ValueError:
        return None, "Could not parse your domain restriction. Write it as 'x != k'."
    if (
        lhs_p.is_format_intercept
        or rhs_p.is_format_intercept
        or not lhs_p.parsed_items
        or not rhs_p.parsed_items
    ):
        return None, "Write a valid domain restriction such as 'x != 0' or 'x != 2'."
    lhs_e, rhs_e = lhs_p.parsed_items[0], rhs_p.parsed_items[0]
    x_sym = sympy.Symbol("x")
    if lhs_e == x_sym and not rhs_e.free_symbols:
        return sympy.simplify(rhs_e.doit()), None
    if rhs_e == x_sym and not lhs_e.free_symbols:
        return sympy.simplify(lhs_e.doit()), None
    return None, "Solve the domain restriction for x on Step 1 (for example, x != 2 instead of x - 2 != 0)."


def _is_explicit_lcd_clearing_line(lhs: sympy.Expr, rhs: sympy.Expr) -> bool:
    """Return True if every additive term on both sides simplifies to a denominator-free polynomial.

    Accepts explicit South African board-method LCD clearing lines such as
    ``(6/1)*(x/2) + (6/1)*(x/3) = (6/1)*(5/1)`` or ``(x/1)*(4/x) + (x/1)*(2/1) = (x/1)*(10/x)``
    while rejecting un-cleared echoes like ``x/2 + x/3 = 5`` or ``4/x + 2 = 10/x``.
    """
    for side in (lhs, rhs):
        for term in _flatten_add_terms(side):
            try:
                simp = sympy.cancel(term.doit())
                _, den = sympy.fraction(simp)
                if sympy.simplify(den) != 1:
                    return False
                # Ensure all rational numeric coefficients are integers (denominator 1)
                for atom in sympy.preorder_traversal(simp):
                    if isinstance(atom, sympy.Rational) and not isinstance(atom, sympy.Integer):
                        return False
            except Exception:
                return False
    return True


def _linear_equation_unique_root(lhs: sympy.Expr, rhs: sympy.Expr) -> sympy.Expr | None:
    """Return the unique rational/symbolic root in ``x`` if ``lhs = rhs`` is a valid linear equation in ``x``."""
    x_sym = sympy.Symbol("x")
    all_syms = lhs.free_symbols | rhs.free_symbols
    if x_sym not in all_syms or (all_syms - {x_sym}):
        return None
    try:
        diff = sympy.cancel(lhs.doit() - rhs.doit())
        num, den = sympy.fraction(diff)
        poly = sympy.Poly(sympy.expand(num), x_sym)
        if poly.degree() != 1:
            return None
        a_coeff = poly.nth(1)
        b_const = poly.nth(0)
        if a_coeff == 0:
            return None
        root = sympy.simplify(-b_const / a_coeff)
        if sympy.simplify(den.subs(x_sym, root)) == 0:
            return None
        return root
    except Exception:
        return None


def _is_trivial_solved_equation(lhs: sympy.Expr, rhs: sympy.Expr) -> bool:
    """Return True if ``lhs = rhs`` is already in solved form ``x = k`` or ``k = x``."""
    x_sym = sympy.Symbol("x")
    return (lhs == x_sym and not rhs.free_symbols) or (rhs == x_sym and not lhs.free_symbols)


_WORKING_STEPS_REQUIRED_MSG = (
    "Show your working step by step (one step per line) so we can check each line together."
)


def is_direct_final_answer_opted_out(
    *,
    node_id: str | None = None,
    task_id: str | None = None,
    statement_reason_spec: Any | None = None,
    assessment_modality: str | None = None,
) -> bool:
    """Return True for tasks that MUST always require structured multi-line/proof steps even on Attempt 1.

    Explicitly opts out:
    1. Formal Euclidean Geometry proofs (``two_part_proof`` or ``EUCLIDEAN_INLINE_PROOF``).
    2. ``gr9_equ_003`` variable-denominator restriction tasks where Line 1 must always state ``x ≠ k``.
    """
    sr_mode = (
        statement_reason_spec.get("mode")
        if isinstance(statement_reason_spec, dict)
        else getattr(statement_reason_spec, "mode", None)
    )
    if str(sr_mode or "").strip() == "two_part_proof":
        return True
    modality_str = str(getattr(assessment_modality, "value", assessment_modality) or "").strip()
    if modality_str == "EUCLIDEAN_INLINE_PROOF":
        return True
    if node_id == "gr9_equ_003" or task_id in _VAR_DENOM_RESTRICTION_TASKS:
        return True
    return False


def _grade_linear_equation_steps(
    raw_input: str | Sequence[str],
    target_answers: Sequence[str],
    *,
    task_id: str,
    seed_parameters: dict[str, Any] | None = None,
    allow_direct_final_answer: bool = False,
    fsm_state: str | None = None,
    node_id: str | None = None,
    statement_reason_spec: Any | None = None,
    assessment_modality: str | None = None,
) -> GradingOutcome:
    """Grade multi-line linear equation progressions (gr9_equ_001–003) with algebraic-equivalence checks."""
    user_steps = _split_multi_line_steps(raw_input)
    if not user_steps:
        return GradingOutcome(False, "VALUE_MISMATCH", "Please enter your working steps.")
    for b_idx, b_line in enumerate(user_steps, start=1):
        scope_msg = detect_off_grade_caps_probe(b_line)
        if scope_msg is not None:
            return GradingOutcome(False, "VALUE_MISMATCH", scope_msg)
        if _DECIMAL_POINT_RE.search(b_line):
            return GradingOutcome(False, "FORMAT_INTERCEPT", _SA_DECIMAL_COMMA_HINT)
        bracket_err = _check_bracket_balance(b_line, b_idx)
        if bracket_err is not None:
            return GradingOutcome(False, "FORMAT_INTERCEPT", bracket_err)

    opted_out = is_direct_final_answer_opted_out(
        node_id=node_id,
        task_id=task_id,
        statement_reason_spec=statement_reason_spec,
        assessment_modality=assessment_modality,
    )
    is_retry_state = str(fsm_state or "").strip() in _GEOM_RETRY_FSM_STATES
    if len(user_steps) == 1:
        if allow_direct_final_answer and not opted_out:
            t_final_clean = _strip_math_decorations(target_answers[-1])
            mt = _LEADING_EQ_VAR_RE.match(t_final_clean)
            if mt:
                t_final_clean = mt.group(1).strip()
            try:
                t_root_p = parse_sa_input(t_final_clean, expected_arity=1, allow_decimal_point=True)
            except ValueError:
                return GradingOutcome(False, "VALUE_MISMATCH", "Invalid target root configuration.")
            if not t_root_p.parsed_items:
                return GradingOutcome(False, "VALUE_MISMATCH", "Invalid target root configuration.")
            x_target = sympy.simplify(t_root_p.parsed_items[0].doit())
            x_sym = sympy.Symbol("x")
            final_line = _strip_math_decorations(user_steps[0])
            if "=" in final_line:
                f_sides = _parse_equation_sides(final_line)
                if f_sides is None:
                    return GradingOutcome(
                        False,
                        "VALUE_MISMATCH",
                        "Write your final answer as x = <value>.",
                    )
                f_lhs, f_rhs = f_sides
                if f_lhs == x_sym and not f_rhs.free_symbols:
                    final_val_expr = f_rhs
                elif f_rhs == x_sym and not f_lhs.free_symbols:
                    final_val_expr = f_lhs
                else:
                    return GradingOutcome(
                        False,
                        "FORM_MISMATCH",
                        "Isolate x completely for your final answer (e.g. x = 3).",
                    )
            else:
                try:
                    f_parse = parse_sa_input(final_line, expected_arity=1, allow_decimal_point=False)
                except ValueError:
                    return GradingOutcome(
                        False,
                        "VALUE_MISMATCH",
                        "Could not parse your final value for x.",
                    )
                if f_parse.is_format_intercept:
                    return GradingOutcome(
                        False,
                        "FORMAT_INTERCEPT",
                        f_parse.format_hint_message or _SA_DECIMAL_COMMA_HINT,
                    )
                if not f_parse.parsed_items:
                    return GradingOutcome(
                        False,
                        "VALUE_MISMATCH",
                        "Enter a valid simplified value for x.",
                    )
                final_val_expr = f_parse.parsed_items[0]
            simp_ok, simp_msg = _is_simplified_numeric_root(final_val_expr)
            if not simp_ok:
                return GradingOutcome(
                    False,
                    "FORM_MISMATCH",
                    simp_msg or "Simplify your final value for x.",
                )
            if sympy.simplify(final_val_expr.doit() - x_target) != 0:
                return GradingOutcome(
                    False,
                    "VALUE_MISMATCH",
                    "Check your final value for x.",
                )
            return GradingOutcome(True, "MATCH")
        if not allow_direct_final_answer and is_retry_state:
            return GradingOutcome(False, "WORKING_STEPS_REQUIRED", _WORKING_STEPS_REQUIRED_MSG)

    # For gr9_equ_003 variable-denominator tasks, Line 1 MUST state the domain restriction.
    step_offset = 0
    eq_targets = list(target_answers)
    if task_id in _VAR_DENOM_RESTRICTION_TASKS:
        expected_restr, t_restr_err = _parse_restriction_line(target_answers[0])
        if expected_restr is None:
            return GradingOutcome(False, "VALUE_MISMATCH", t_restr_err or "Invalid target restriction.")
        user_restr, u_restr_err = _parse_restriction_line(user_steps[0])
        if user_restr is None:
            return GradingOutcome(False, "FORM_MISMATCH", f"Step 1: {u_restr_err}")
        if sympy.simplify(user_restr - expected_restr) != 0:
            return GradingOutcome(
                False,
                "VALUE_MISMATCH",
                "Step 1: Check your domain restriction! Set the denominator equal to 0 and solve for x.",
            )
        user_steps = user_steps[1:]
        eq_targets = list(target_answers[1:])
        step_offset = 1

    # Extract exact target root from eq_targets[-1] (e.g. "x = 16/5" or "3")
    t_final_clean = _strip_math_decorations(eq_targets[-1])
    mt = _LEADING_EQ_VAR_RE.match(t_final_clean)
    if mt:
        t_final_clean = mt.group(1).strip()
    try:
        t_root_p = parse_sa_input(t_final_clean, expected_arity=1, allow_decimal_point=True)
    except ValueError:
        return GradingOutcome(False, "VALUE_MISMATCH", "Invalid target root configuration.")
    if not t_root_p.parsed_items:
        return GradingOutcome(False, "VALUE_MISMATCH", "Invalid target root configuration.")
    x_target = sympy.simplify(t_root_p.parsed_items[0].doit())
    x_sym = sympy.Symbol("x")

    # On Attempt 1 (S0_ACTIVE) or 1-slip retry of gr9_equ_003 variable-denominator tasks,
    # once Line 1 states the required domain restriction (x != k), allow a bare final answer
    # on Line 2 without demanding intermediate clearing/balancing steps.
    allow_bare_after_restriction = (
        task_id in _VAR_DENOM_RESTRICTION_TASKS
        and len(user_steps) == 1
        and str(fsm_state or "").strip() == "S0_ACTIVE"
    )
    if len(user_steps) < 2 and not allow_bare_after_restriction:
        if is_retry_state:
            return GradingOutcome(False, "WORKING_STEPS_REQUIRED", _WORKING_STEPS_REQUIRED_MSG)
        return GradingOutcome(
            False,
            "VALUE_MISMATCH",
            "Show at least one intermediate clearing/balancing step before writing the final value of x.",
        )

    max_allowed_steps = len(eq_targets) + 4
    if len(user_steps) > max_allowed_steps:
        return GradingOutcome(
            False,
            "VALUE_MISMATCH",
            f"Too many working lines (expected around {len(target_answers)} steps, got {len(user_steps) + step_offset}).",
        )

    is_clear_denom = task_id in _LINEAR_EQUATION_CLEAR_DENOM_TASKS
    saw_denominator_free_step = (not is_clear_denom) or allow_bare_after_restriction

    # 1. Validate every intermediate line (steps 1 .. N-1 of equation working)
    for idx in range(len(user_steps) - 1):
        step_num = idx + 1 + step_offset
        u_line = _strip_math_decorations(user_steps[idx])
        eq_sides = _parse_equation_sides(u_line)
        if eq_sides is None:
            return GradingOutcome(
                False,
                "VALUE_MISMATCH",
                f"Step {step_num}: Write this step as an equation with one '=' sign (LHS = RHS).",
            )
        u_lhs, u_rhs = eq_sides

        # Reject trivial jump to final answer on the first equation step
        if idx == 0 and _is_trivial_solved_equation(u_lhs, u_rhs):
            return GradingOutcome(
                False,
                "FORM_MISMATCH",
                f"Step {step_num}: Show your intermediate algebraic step before stating the final value of x.",
            )

        # Verify solution-set preservation
        step_root = _linear_equation_unique_root(u_lhs, u_rhs)
        if step_root is None or sympy.simplify(step_root - x_target) != 0:
            return GradingOutcome(
                False,
                "VALUE_MISMATCH",
                f"Step {step_num}: This equation is not equivalent to the original equation. Check your signs and balancing.",
            )

        if is_clear_denom:
            has_frac = _has_any_fraction_denominator(u_lhs) or _has_any_fraction_denominator(u_rhs)
            if not has_frac:
                saw_denominator_free_step = True
            elif idx == 0:
                if not _is_explicit_lcd_clearing_line(u_lhs, u_rhs):
                    return GradingOutcome(
                        False,
                        "FORM_MISMATCH",
                        f"Step {step_num}: Clear all denominators first by multiplying every term by the LCD.",
                    )
            elif not saw_denominator_free_step and not _is_explicit_lcd_clearing_line(u_lhs, u_rhs):
                return GradingOutcome(
                    False,
                    "FORM_MISMATCH",
                    f"Step {step_num}: Multiply every term by the LCD so all denominators cancel to 1.",
                )

        # Step 1 structural progress & literal prompt-to-grader alignment
        if idx == 0:
            if task_id == "solve_linear_nested_brackets":
                if _has_nested_bracket_product(u_lhs) or _has_nested_bracket_product(u_rhs):
                    return GradingOutcome(
                        False,
                        "FORM_MISMATCH",
                        f"Step {step_num}: Expand the inner bracket first before simplifying further.",
                    )
            elif task_id in _LINEAR_EQUATION_BRACKET_EXPAND_TASKS:
                if _has_unexpanded_bracket_product(u_lhs) or _has_unexpanded_bracket_product(u_rhs):
                    return GradingOutcome(
                        False,
                        "FORM_MISMATCH",
                        f"Step {step_num}: Expand all brackets first using the Distributive Law.",
                    )
            elif task_id == "solve_linear_both_sides" and seed_parameters:
                try:
                    p_lhs = sympy.Integer(int(seed_parameters["a"])) * x_sym + sympy.Integer(
                        int(seed_parameters["b"])
                    )
                    p_rhs = sympy.Integer(int(seed_parameters["c"])) * x_sym + sympy.Integer(
                        int(seed_parameters["d"])
                    )
                    same_dir = (
                        sympy.simplify(sympy.expand(u_lhs.doit() - p_lhs)) == 0
                        and sympy.simplify(sympy.expand(u_rhs.doit() - p_rhs)) == 0
                    )
                    swap_dir = (
                        sympy.simplify(sympy.expand(u_lhs.doit() - p_rhs)) == 0
                        and sympy.simplify(sympy.expand(u_rhs.doit() - p_lhs)) == 0
                    )
                    if same_dir or swap_dir:
                        return GradingOutcome(
                            False,
                            "FORM_MISMATCH",
                            f"Step {step_num}: Move variable terms to one side and constant terms to the other instead of repeating the given equation.",
                        )
                except Exception:
                    pass

    if is_clear_denom and not saw_denominator_free_step:
        return GradingOutcome(
            False,
            "FORM_MISMATCH",
            "Show the cleared equation without denominators before stating your final value for x.",
        )

    # 2. Validate the final line (must isolate x = <simplified value>, <simplified value> = x, or bare <simplified value>)
    final_step_num = len(user_steps) + step_offset
    final_line = _strip_math_decorations(user_steps[-1])
    if "=" in final_line:
        f_sides = _parse_equation_sides(final_line)
        if f_sides is None:
            return GradingOutcome(
                False,
                "VALUE_MISMATCH",
                f"Step {final_step_num} (Final Answer): Write your final answer as x = <value>.",
            )
        f_lhs, f_rhs = f_sides
        if f_lhs == x_sym and not f_rhs.free_symbols:
            final_val_expr = f_rhs
        elif f_rhs == x_sym and not f_lhs.free_symbols:
            final_val_expr = f_lhs
        else:
            return GradingOutcome(
                False,
                "FORM_MISMATCH",
                f"Step {final_step_num} (Final Answer): Isolate x completely on the final line (e.g. x = 3).",
            )
    else:
        try:
            f_parse = parse_sa_input(final_line, expected_arity=1, allow_decimal_point=False)
        except ValueError:
            return GradingOutcome(
                False,
                "VALUE_MISMATCH",
                f"Step {final_step_num} (Final Answer): Could not parse your final value for x.",
            )
        if f_parse.is_format_intercept:
            return GradingOutcome(
                False,
                "FORMAT_INTERCEPT",
                f_parse.format_hint_message or _SA_DECIMAL_COMMA_HINT,
            )
        if not f_parse.parsed_items:
            return GradingOutcome(
                False,
                "VALUE_MISMATCH",
                f"Step {final_step_num} (Final Answer): Enter a valid simplified value for x.",
            )
        final_val_expr = f_parse.parsed_items[0]

    simp_ok, simp_msg = _is_simplified_numeric_root(final_val_expr)
    if not simp_ok:
        return GradingOutcome(
            False,
            "FORM_MISMATCH",
            f"Step {final_step_num} (Final Answer): {simp_msg}",
        )

    if sympy.simplify(final_val_expr.doit() - x_target) != 0:
        return GradingOutcome(
            False,
            "VALUE_MISMATCH",
            f"Step {final_step_num} (Final Answer): Check your final value for x.",
        )

    return GradingOutcome(True, "MATCH")


def _parse_single_root_expr(
    raw_part: str,
    *,
    allow_decimal_point: bool = False,
) -> tuple[sympy.Expr | None, str | None]:
    """Parse a root or numeric part accepting bare ``r``, ``x = r``, ``r = x``, and optional trailing units."""
    scope_msg = detect_off_grade_caps_probe(raw_part)
    if scope_msg is not None:
        return None, scope_msg
    s = re.sub(r"^\$+|\$+$", "", raw_part.strip()).strip()
    m_lead = _LEADING_EQ_VAR_RE.match(s)
    if m_lead:
        s = m_lead.group(1).strip()
    else:
        m_trail = _TRAILING_EQ_VAR_RE.match(s)
        if m_trail:
            s = m_trail.group(1).strip()
    s = _UNIT_SUFFIX_RE.sub("", s).strip()
    if not s:
        return None, "Please enter a numeric value."
    try:
        parsed = parse_sa_input(
            s, expected_arity=1, allow_decimal_point=allow_decimal_point
        )
    except ValueError:
        return None, "Check your symbols — enter a valid number or fraction (for example, -1/2 or 3)."
    if parsed.is_format_intercept or not parsed.parsed_items:
        return None, parsed.format_hint_message or "Enter a valid number or fraction."
    return parsed.parsed_items[0], None


def _grade_quadratic_multipart(
    raw_input: str | Sequence[str],
    target_answers: Sequence[str],
    *,
    task_id: str,
) -> GradingOutcome:
    """Grade multi-part quadratic factorisation tasks (gr9_equ_004) with standard/factored AST guards."""
    roles = _QUAD_EQUATION_PART_ROLES[task_id]
    parts = _split_multi_part(raw_input, len(target_answers))
    if len(parts) != len(target_answers):
        return GradingOutcome(
            False,
            "FORMAT_INTERCEPT",
            f"Expected {len(target_answers)} answers separated by a semicolon (;), got {len(parts)}.",
        )

    for idx, (u_part, t_part, role) in enumerate(
        zip(parts, target_answers, roles, strict=True), start=1
    ):
        if _DECIMAL_POINT_RE.search(u_part):
            return GradingOutcome(False, "FORMAT_INTERCEPT", _SA_DECIMAL_COMMA_HINT)
        if role in ("std_zero", "fact_zero"):
            u_sides = _parse_equation_sides(u_part)
            t_sides = _parse_equation_sides(t_part, allow_decimal_point=True)
            if u_sides is None:
                return GradingOutcome(
                    False,
                    "VALUE_MISMATCH",
                    f"Part ({idx}): Write a complete equation set equal to zero (... = 0).",
                )
            if t_sides is None:
                return GradingOutcome(False, "VALUE_MISMATCH", f"Part ({idx}): Invalid target equation.")
            u_lhs, u_rhs = u_sides
            t_lhs, t_rhs = t_sides

            # Enforce zero-form: one side must literally be 0
            if u_rhs == 0 and u_lhs != 0:
                u_expr = u_lhs
            elif u_lhs == 0 and u_rhs != 0:
                u_expr = u_rhs
            else:
                return GradingOutcome(
                    False,
                    "FORM_MISMATCH",
                    f"Part ({idx}): Set the equation equal to 0 on one side (for example, ... = 0).",
                )

            t_expr = t_lhs if t_rhs == 0 else t_rhs

            if role == "std_zero":
                exp_ok, exp_msg = validate_ast_form(u_expr, RequiredASTForm.EXPANDED_POLYNOMIAL)
                if not exp_ok:
                    return GradingOutcome(
                        False,
                        "FORM_MISMATCH",
                        f"Part ({idx}): Write the expanded standard form set to zero ({exp_msg}).",
                    )
            else:
                fact_ok, fact_msg = is_completely_factored_ast(u_expr)
                if not fact_ok:
                    return GradingOutcome(
                        False,
                        "FORM_MISMATCH",
                        f"Part ({idx}): {fact_msg or 'Write the quadratic in completely factorised product form equal to zero.'}",
                    )

            diff_same = sympy.simplify(sympy.expand(u_expr.doit() - t_expr.doit()))
            diff_neg = sympy.simplify(sympy.expand(u_expr.doit() + t_expr.doit()))
            if diff_same != 0 and diff_neg != 0:
                return GradingOutcome(
                    False,
                    "VALUE_MISMATCH",
                    f"Part ({idx}): Check the terms and signs of your quadratic equation.",
                )
        else:
            u_root, err_msg = _parse_single_root_expr(u_part)
            if u_root is None:
                return GradingOutcome(False, "VALUE_MISMATCH", f"Part ({idx}): {err_msg}")
            simp_ok, simp_msg = _is_simplified_numeric_root(u_root)
            if not simp_ok:
                return GradingOutcome(False, "FORM_MISMATCH", f"Part ({idx}): {simp_msg}")
            t_root, t_err = _parse_single_root_expr(t_part, allow_decimal_point=True)
            if t_root is None:
                return GradingOutcome(False, "VALUE_MISMATCH", f"Part ({idx}): Invalid target root ({t_err}).")
            if sympy.simplify(u_root.doit() - t_root.doit()) != 0:
                return GradingOutcome(
                    False,
                    "VALUE_MISMATCH",
                    f"Part ({idx}): Check the value and ordering of this root.",
                )

    return GradingOutcome(True, "MATCH")


def _parse_quad_roots_line(
    raw_line: str,
    *,
    allow_decimal_point: bool = False,
) -> tuple[list[sympy.Expr] | None, str | None]:
    """Parse a quadratic final roots line such as 'x = -1/2 or x = 3' (accepting 'or', ',', ';', optional '∴')."""
    scope_msg = detect_off_grade_caps_probe(raw_line)
    if scope_msg is not None:
        return None, scope_msg
    cleaned = _strip_math_decorations(raw_line)
    if not cleaned:
        return None, "Write both roots (for example, x = -1/2 or x = 3)."
    if not allow_decimal_point and _DECIMAL_POINT_RE.search(cleaned):
        return None, _SA_DECIMAL_COMMA_HINT
    clauses = [c.strip() for c in _ROOTS_CLAUSE_SPLIT_RE.split(cleaned) if c.strip()]
    if not clauses or len(clauses) > 2:
        return None, "Write your final roots separated by 'or' (for example, x = -1/2 or x = 3)."
    x_sym = sympy.Symbol("x")
    roots: list[sympy.Expr] = []
    for clause in clauses:
        c_clean = _strip_math_decorations(clause)
        if "=" in c_clean:
            sides = _parse_equation_sides(
                c_clean, allow_decimal_point=allow_decimal_point
            )
            if sides is None:
                return None, "Write each root cleanly as x = <value>."
            lhs_e, rhs_e = sides
            if lhs_e == x_sym and not rhs_e.free_symbols:
                r_expr = rhs_e
            elif rhs_e == x_sym and not lhs_e.free_symbols:
                r_expr = lhs_e
            else:
                return None, "Isolate x completely for each root (for example, x = -1/2 or x = 3)."
        else:
            r_expr, err = _parse_single_root_expr(
                c_clean, allow_decimal_point=allow_decimal_point
            )
            if r_expr is None:
                return None, err or "Enter simplified numeric roots."
        simp_ok, simp_msg = _is_simplified_numeric_root(r_expr)
        if not simp_ok:
            return None, simp_msg or "Simplify each root fraction to lowest terms."
        roots.append(r_expr)
    return roots, None


def _is_proportional_poly(expr_a: sympy.Expr, expr_b: sympy.Expr) -> bool:
    """Return True if ``expand(expr_a)`` is a non-zero constant multiple of ``expand(expr_b)``."""
    try:
        ea = sympy.expand(expr_a.doit())
        eb = sympy.expand(expr_b.doit())
        if ea == 0 or eb == 0:
            return False
        ratio = sympy.cancel(ea / eb)
        return not ratio.free_symbols and sympy.simplify(ratio) != 0
    except Exception:
        return False


def _grade_quadratic_equation_steps(
    raw_input: str | Sequence[str],
    target_answers: Sequence[str],
    *,
    task_id: str,
    seed_parameters: dict[str, Any] | None = None,
    allow_direct_final_answer: bool = False,
    fsm_state: str | None = None,
    node_id: str | None = None,
    statement_reason_spec: Any | None = None,
    assessment_modality: str | None = None,
) -> GradingOutcome:
    """Grade multi-line SA CAPS quadratic factorisation steps (gr9_equ_004)."""
    _ = seed_parameters
    user_steps = _split_multi_line_steps(raw_input)
    if not user_steps:
        return GradingOutcome(False, "VALUE_MISMATCH", "Please enter your working steps.")
    for b_idx, b_line in enumerate(user_steps, start=1):
        scope_msg = detect_off_grade_caps_probe(b_line)
        if scope_msg is not None:
            return GradingOutcome(False, "VALUE_MISMATCH", scope_msg)
        if _DECIMAL_POINT_RE.search(b_line):
            return GradingOutcome(False, "FORMAT_INTERCEPT", _SA_DECIMAL_COMMA_HINT)
        bracket_err = _check_bracket_balance(b_line, b_idx)
        if bracket_err is not None:
            return GradingOutcome(False, "FORMAT_INTERCEPT", bracket_err)

    x_sym = sympy.Symbol("x")
    # 1. Extract expected roots and target polynomial from canonical target_answers
    exp_roots_raw, t_root_err = _parse_quad_roots_line(
        target_answers[-1], allow_decimal_point=True
    )
    if exp_roots_raw is None:
        return GradingOutcome(False, "VALUE_MISMATCH", t_root_err or "Invalid target roots.")
    expected_root_set = {sympy.simplify(r.doit()) for r in exp_roots_raw}

    opted_out = is_direct_final_answer_opted_out(
        node_id=node_id,
        task_id=task_id,
        statement_reason_spec=statement_reason_spec,
        assessment_modality=assessment_modality,
    )
    is_retry_state = str(fsm_state or "").strip() in _GEOM_RETRY_FSM_STATES
    if len(user_steps) == 1:
        if allow_direct_final_answer and not opted_out:
            u_roots, u_err = _parse_quad_roots_line(user_steps[0])
            if u_roots is None:
                return GradingOutcome(
                    False,
                    "VALUE_MISMATCH",
                    u_err or "Write both roots (for example, x = -1/2 or x = 3).",
                )
            user_root_list = [sympy.simplify(r.doit()) for r in u_roots]
            user_root_set = set(user_root_list)
            if len(expected_root_set) == 2:
                if len(user_root_list) != 2 or user_root_set != expected_root_set:
                    return GradingOutcome(
                        False,
                        "VALUE_MISMATCH",
                        "Provide both distinct roots of the quadratic equation (order does not matter).",
                    )
            else:
                if len(user_root_list) not in (1, 2) or user_root_set != expected_root_set:
                    return GradingOutcome(
                        False,
                        "VALUE_MISMATCH",
                        "Check the repeated root value.",
                    )
            return GradingOutcome(True, "MATCH")
        if not allow_direct_final_answer and is_retry_state:
            return GradingOutcome(False, "WORKING_STEPS_REQUIRED", _WORKING_STEPS_REQUIRED_MSG)

    requires_std_zero = task_id != "quad_prefactored_roots"
    requires_fact_zero = task_id != "quad_prefactored_roots"

    target_poly: sympy.Expr | None = None
    if requires_std_zero:
        t0_sides = _parse_equation_sides(target_answers[0], allow_decimal_point=True)
        if t0_sides is None:
            return GradingOutcome(False, "VALUE_MISMATCH", "Invalid target standard equation.")
        target_poly = sympy.expand(t0_sides[0].doit() - t0_sides[1].doit())
    else:
        # Derive target polynomial from canonical zero-product line "factor1 = 0 or factor2 = 0"
        t_zp_clauses = [c.strip() for c in _OR_CLAUSE_SPLIT_RE.split(target_answers[0]) if c.strip()]
        if len(t_zp_clauses) != 2:
            return GradingOutcome(False, "VALUE_MISMATCH", "Invalid target zero-product step.")
        f1 = _parse_equation_sides(t_zp_clauses[0], allow_decimal_point=True)
        f2 = _parse_equation_sides(t_zp_clauses[1], allow_decimal_point=True)
        if f1 is None or f2 is None:
            return GradingOutcome(False, "VALUE_MISMATCH", "Invalid target zero-product factors.")
        target_poly = sympy.expand((f1[0].doit() - f1[1].doit()) * (f2[0].doit() - f2[1].doit()))

    min_lines = 4 if requires_std_zero else 2
    if len(user_steps) < min_lines:
        return GradingOutcome(
            False,
            "FORM_MISMATCH",
            (
                "Show all CAPS steps: standard form (... = 0), factored form (... = 0), "
                "zero-product line (factor1 = 0 or factor2 = 0), and final roots (x = r1 or x = r2)."
                if requires_std_zero
                else "Show the zero-product line (factor1 = 0 or factor2 = 0) and then both final roots (x = r1 or x = r2)."
            ),
        )

    # 2. Validate working lines in strict CAPS progression
    cursor = 0
    work_lines = user_steps[:-1]

    # Optional leading expansion line for quad_expand_non_zero_rhs (e.g. x^2 + 10x = -21)
    if task_id == "quad_expand_non_zero_rhs" and cursor < len(work_lines):
        cand_sides = _parse_equation_sides(work_lines[cursor])
        if cand_sides is not None:
            c_lhs, c_rhs = cand_sides
            if c_lhs != 0 and c_rhs != 0:
                lhs_ok, _ = validate_ast_form(c_lhs, RequiredASTForm.EXPANDED_POLYNOMIAL)
                if lhs_ok and _is_proportional_poly(c_lhs - c_rhs, target_poly):
                    cursor += 1

    # Stage A: Standard form (... = 0)
    if requires_std_zero:
        if cursor >= len(work_lines):
            return GradingOutcome(
                False,
                "FORM_MISMATCH",
                "Write the expanded standard form set equal to zero (... = 0) first.",
            )
        step_num = cursor + 1
        u_sides = _parse_equation_sides(work_lines[cursor])
        if u_sides is None:
            return GradingOutcome(
                False,
                "VALUE_MISMATCH",
                f"Step {step_num}: Write the standard quadratic equation set equal to 0 (... = 0).",
            )
        u_lhs, u_rhs = u_sides
        if u_rhs == 0 and u_lhs != 0:
            u_std = u_lhs
        elif u_lhs == 0 and u_rhs != 0:
            u_std = u_rhs
        else:
            return GradingOutcome(
                False,
                "FORM_MISMATCH",
                f"Step {step_num}: Set the equation equal to 0 on one side (for example, ... = 0).",
            )
        exp_ok, exp_msg = validate_ast_form(u_std, RequiredASTForm.EXPANDED_POLYNOMIAL)
        if not exp_ok:
            return GradingOutcome(
                False,
                "FORM_MISMATCH",
                f"Step {step_num}: Write the expanded standard form set equal to zero ({exp_msg}).",
            )
        if not _is_proportional_poly(u_std, target_poly):
            return GradingOutcome(
                False,
                "VALUE_MISMATCH",
                f"Step {step_num}: Check the terms and signs of your standard quadratic equation.",
            )
        cursor += 1

    # Stage B: Completely factored form (... = 0)
    if requires_fact_zero:
        if cursor >= len(work_lines):
            return GradingOutcome(
                False,
                "FORM_MISMATCH",
                "Show the completely factorised equation (... = 0) before applying the Zero-Product Property.",
            )
        step_num = cursor + 1
        u_sides = _parse_equation_sides(work_lines[cursor])
        if u_sides is None:
            return GradingOutcome(
                False,
                "VALUE_MISMATCH",
                f"Step {step_num}: Write the factorised quadratic equation equal to 0 (... = 0).",
            )
        u_lhs, u_rhs = u_sides
        if u_rhs == 0 and u_lhs != 0:
            u_fact = u_lhs
        elif u_lhs == 0 and u_rhs != 0:
            u_fact = u_rhs
        else:
            return GradingOutcome(
                False,
                "FORM_MISMATCH",
                f"Step {step_num}: Keep the factorised equation set equal to 0 (... = 0).",
            )
        fact_ok, fact_msg = is_completely_factored_ast(u_fact)
        if not fact_ok:
            return GradingOutcome(
                False,
                "FORM_MISMATCH",
                f"Step {step_num}: {fact_msg or 'Write the quadratic in completely factorised product form equal to zero.'}",
            )
        if not _is_proportional_poly(u_fact, target_poly):
            return GradingOutcome(
                False,
                "VALUE_MISMATCH",
                f"Step {step_num}: Your factorised expression does not expand back to the quadratic equation.",
            )
        cursor += 1

    # Stage C: Zero-product line (factor1 = 0 or factor2 = 0, in any order, optional ∴)
    if cursor >= len(work_lines):
        return GradingOutcome(
            False,
            "FORM_MISMATCH",
            "Show the zero-product line (factor1 = 0 or factor2 = 0) before stating the final roots.",
        )
    step_num = cursor + 1
    zp_clean = _strip_math_decorations(work_lines[cursor])
    zp_clauses = [c.strip() for c in _OR_CLAUSE_SPLIT_RE.split(zp_clean) if c.strip()]
    if len(expected_root_set) == 1 and len(zp_clauses) == 1:
        eq0 = _parse_equation_sides(zp_clauses[0])
        if eq0 is None or (eq0[0] != 0 and eq0[1] != 0):
            return GradingOutcome(
                False,
                "FORM_MISMATCH",
                f"Step {step_num}: Set the linear factor equal to 0 (for example, x - 7 = 0).",
            )
        fac = eq0[0] if eq0[1] == 0 else eq0[1]
        if not _is_proportional_poly(fac**2, target_poly):
            return GradingOutcome(
                False,
                "VALUE_MISMATCH",
                f"Step {step_num}: Check your linear factor in the zero-product line.",
            )
    else:
        if len(zp_clauses) != 2:
            return GradingOutcome(
                False,
                "FORM_MISMATCH",
                f"Step {step_num}: Set both factors equal to 0 on one line separated by 'or' (e.g. factor1 = 0 or factor2 = 0).",
            )
        eq1 = _parse_equation_sides(zp_clauses[0])
        eq2 = _parse_equation_sides(zp_clauses[1])
        if eq1 is None or eq2 is None:
            return GradingOutcome(
                False,
                "VALUE_MISMATCH",
                f"Step {step_num}: Write both zero-product factors as equations separated by 'or'.",
            )
        if not ((eq1[0] == 0 or eq1[1] == 0) and (eq2[0] == 0 or eq2[1] == 0)):
            return GradingOutcome(
                False,
                "FORM_MISMATCH",
                f"Step {step_num}: Set each factor literally equal to 0 on the zero-product line (e.g. 2x + 1 = 0 or x - 3 = 0).",
            )
        f1_expr = eq1[0] if eq1[1] == 0 else eq1[1]
        f2_expr = eq2[0] if eq2[1] == 0 else eq2[1]
        try:
            deg1 = sympy.Poly(sympy.expand(f1_expr.doit()), x_sym).degree()
            deg2 = sympy.Poly(sympy.expand(f2_expr.doit()), x_sym).degree()
        except Exception:
            deg1 = deg2 = 0
        if deg1 != 1 or deg2 != 1 or not _is_proportional_poly(f1_expr * f2_expr, target_poly):
            return GradingOutcome(
                False,
                "VALUE_MISMATCH",
                f"Step {step_num}: The factors set to 0 do not match the factorised quadratic equation.",
            )
    cursor += 1

    # Optional Stage D: Intermediate linear balancing line (e.g. ∴ 2x = -1 or x = 3)
    while cursor < len(work_lines):
        step_num = cursor + 1
        lin_clean = _strip_math_decorations(work_lines[cursor])
        lin_clauses = [c.strip() for c in _OR_CLAUSE_SPLIT_RE.split(lin_clean) if c.strip()]
        if len(lin_clauses) not in (1, 2):
            return GradingOutcome(
                False,
                "VALUE_MISMATCH",
                f"Step {step_num}: Write each intermediate linear equation separated by 'or'.",
            )
        lin_roots: set[sympy.Expr] = set()
        for cl in lin_clauses:
            l_sides = _parse_equation_sides(cl)
            if l_sides is None:
                return GradingOutcome(
                    False,
                    "VALUE_MISMATCH",
                    f"Step {step_num}: Check the syntax of your linear equation step.",
                )
            r_val = _linear_equation_unique_root(l_sides[0], l_sides[1])
            if r_val is None:
                return GradingOutcome(
                    False,
                    "VALUE_MISMATCH",
                    f"Step {step_num}: Each equation on this line must be a valid linear equation in x.",
                )
            lin_roots.add(sympy.simplify(r_val))
        if lin_roots != expected_root_set:
            return GradingOutcome(
                False,
                "VALUE_MISMATCH",
                f"Step {step_num}: Check your signs and balancing on this intermediate linear step.",
            )
        cursor += 1

    # 3. Validate the final roots line (order-independent, accepting 'or', ',', ';', optional ∴)
    final_step_num = len(user_steps)
    u_roots, u_err = _parse_quad_roots_line(user_steps[-1])
    if u_roots is None:
        return GradingOutcome(False, "VALUE_MISMATCH", f"Step {final_step_num} (Final Roots): {u_err}")
    user_root_list = [sympy.simplify(r.doit()) for r in u_roots]
    user_root_set = set(user_root_list)
    if len(expected_root_set) == 2:
        if len(user_root_list) != 2 or user_root_set != expected_root_set:
            return GradingOutcome(
                False,
                "VALUE_MISMATCH",
                f"Step {final_step_num} (Final Roots): Provide both distinct roots of the quadratic equation (order does not matter).",
            )
    else:
        if len(user_root_list) not in (1, 2) or user_root_set != expected_root_set:
            return GradingOutcome(
                False,
                "VALUE_MISMATCH",
                f"Step {final_step_num} (Final Roots): Check the repeated root value.",
            )

    return GradingOutcome(True, "MATCH")


def _extract_contextual_integers(raw: str) -> list[int] | None:
    """Extract a list of integers from a contextual answer like '29, 31 and 33' or 'The integers are 29, 31, 33'."""
    s = re.sub(r"^\$+|\$+$", "", raw.strip()).strip()
    if not s:
        return None
    # Reject decimal points or fractions in integer list answers
    if re.search(r"\d\.\d|/", s):
        return None
    # Strip optional leading prose up to 'is' / 'are' (so 'The 3 integers are 29, 31 and 33' -> '29, 31 and 33')
    s = re.sub(r"^.*?\b(?:are|is)\b\s*:?\s*", "", s, flags=re.IGNORECASE).strip()
    s = s.rstrip(".")
    # Replace word separators ('and', '&') with commas and split
    tokens = [tok.strip() for tok in re.split(r"(?:,|\band\b|&|\s+)+", s, flags=re.IGNORECASE) if tok.strip()]
    if not tokens:
        return None
    ints: list[int] = []
    for tok in tokens:
        if not re.fullmatch(r"-?\d+", tok):
            return None
        ints.append(int(tok))
    return ints


def _parse_contextual_scalar(raw_part: str) -> tuple[sympy.Expr | None, str | None]:
    """Parse a contextual numeric answer accepting plain values, 'x = 8', '8 cm', '10 years old', or 'The number is 5'."""
    s = re.sub(r"^\$+|\$+$", "", raw_part.strip()).strip().rstrip(".")
    s = re.sub(r"^.*?\b(?:is|are)\b\s*:?\s*", "", s, flags=re.IGNORECASE).strip()
    s = re.sub(r"\s*years\s+old\s*$", "", s, flags=re.IGNORECASE).strip()
    return _parse_single_root_expr(s)


def _grade_word_problem_multipart(
    raw_input: str | Sequence[str],
    target_answers: Sequence[str],
    *,
    task_id: str | None = None,
    allow_direct_final_answer: bool = False,
) -> GradingOutcome:
    """Grade 3-stage CAPS linear word problems (gr9_equ_005):
    Part (1) Set Up Equation, Part (2) Multi-line Solving Steps, Part (3..N) Final Answer in Context.
    """
    parts = _split_multi_part(raw_input, len(target_answers))
    if len(parts) != len(target_answers):
        return GradingOutcome(
            False,
            "FORMAT_INTERCEPT",
            f"Expected {len(target_answers)} answers separated by a semicolon (;), got {len(parts)}.",
        )

    # Part (1): algebraically equivalent non-trivial linear equation in x
    u_sides = _parse_equation_sides(parts[0])
    t_sides = _parse_equation_sides(target_answers[0])
    if u_sides is None:
        return GradingOutcome(
            False,
            "VALUE_MISMATCH",
            "Part (1) — Set Up the Equation: Write a valid linear equation in x with one '=' sign.",
        )
    if t_sides is None:
        return GradingOutcome(False, "VALUE_MISMATCH", "Part (1): Invalid target equation.")

    u_lhs, u_rhs = u_sides
    t_lhs, t_rhs = t_sides
    if _is_trivial_solved_equation(u_lhs, u_rhs):
        return GradingOutcome(
            False,
            "FORM_MISMATCH",
            "Part (1) — Set Up the Equation: Write the modelling equation from the word problem, not just the final value of x.",
        )

    u_root = _linear_equation_unique_root(u_lhs, u_rhs)
    t_root = _linear_equation_unique_root(t_lhs, t_rhs)
    if u_root is None or t_root is None or sympy.simplify(u_root - t_root) != 0:
        return GradingOutcome(
            False,
            "VALUE_MISMATCH",
            "Part (1) — Set Up the Equation: Your equation in x does not match the relationships given in the word problem.",
        )

    # Part (2): multi-line linear solving steps down to x = k (paper-first bare x = k allowed on Attempt 1 / slip retry)
    solve_lines = [line.strip() for line in parts[1].splitlines() if line.strip()]
    if not solve_lines:
        return GradingOutcome(
            False,
            "FORM_MISMATCH",
            "Part (2) — Solve for x: Enter your solution for x.",
        )
    allow_bare_part2 = bool(allow_direct_final_answer and len(solve_lines) == 1)
    if len(solve_lines) < 2 and not allow_bare_part2:
        return GradingOutcome(
            False,
            "FORM_MISMATCH",
            "Part (2) — Solve Step by Step: Enter at least two lines showing your balancing steps down to x = <value>.",
        )
    if len(solve_lines) > 8:
        return GradingOutcome(
            False,
            "VALUE_MISMATCH",
            f"Part (2) — Solve Step by Step: Too many working lines ({len(solve_lines)}).",
        )
    x_sym = sympy.Symbol("x")
    norm_setup = re.sub(r"\s+", "", _strip_math_decorations(parts[0])).lower()
    saw_progress = allow_bare_part2
    for s_idx in range(len(solve_lines) - 1):
        line_num = s_idx + 1
        line_clean = _strip_math_decorations(solve_lines[s_idx])
        s_sides = _parse_equation_sides(line_clean)
        if s_sides is None:
            return GradingOutcome(
                False,
                "VALUE_MISMATCH",
                f"Part (2) Line {line_num}: Write each solving step as an equation (LHS = RHS).",
            )
        if s_idx == 0 and _is_trivial_solved_equation(s_sides[0], s_sides[1]):
            return GradingOutcome(
                False,
                "FORM_MISMATCH",
                "Part (2) Line 1: Show your intermediate balancing step before writing the final value of x.",
            )
        s_root = _linear_equation_unique_root(s_sides[0], s_sides[1])
        if s_root is None or sympy.simplify(s_root - t_root) != 0:
            return GradingOutcome(
                False,
                "VALUE_MISMATCH",
                f"Part (2) Line {line_num}: This step is not equivalent to the word-problem equation. Check your balancing.",
            )
        if re.sub(r"\s+", "", line_clean).lower() != norm_setup:
            saw_progress = True

    if not saw_progress:
        return GradingOutcome(
            False,
            "FORM_MISMATCH",
            "Part (2) — Solve Step by Step: Show at least one simplified/balanced equation step beyond repeating Part (1).",
        )

    final_solve_line = _strip_math_decorations(solve_lines[-1])
    if "=" in final_solve_line:
        f_sides = _parse_equation_sides(final_solve_line)
        if f_sides is None:
            return GradingOutcome(
                False,
                "VALUE_MISMATCH",
                "Part (2) Final Line: Isolate x cleanly as x = <value>.",
            )
        if f_sides[0] == x_sym and not f_sides[1].free_symbols:
            f_val = f_sides[1]
        elif f_sides[1] == x_sym and not f_sides[0].free_symbols:
            f_val = f_sides[0]
        else:
            return GradingOutcome(
                False,
                "FORM_MISMATCH",
                "Part (2) Final Line: Finish by isolating x = <value>.",
            )
    else:
        f_val, f_err = _parse_single_root_expr(final_solve_line)
        if f_val is None:
            return GradingOutcome(False, "VALUE_MISMATCH", f"Part (2) Final Line: {f_err}")

    simp_ok, simp_msg = _is_simplified_numeric_root(f_val)
    if not simp_ok:
        return GradingOutcome(False, "FORM_MISMATCH", f"Part (2) Final Line: {simp_msg}")
    if sympy.simplify(f_val.doit() - t_root) != 0:
        return GradingOutcome(
            False,
            "VALUE_MISMATCH",
            "Part (2) Final Line: Check your solved value of x.",
        )

    # Parts (3..N): Final Answer in Context
    for idx in range(2, len(target_answers)):
        t_part = target_answers[idx]
        u_part = parts[idx]
        if (task_id in _WORD_CONSECUTIVE_LIST_TASKS) or ("," in t_part):
            t_ints = _extract_contextual_integers(t_part)
            u_ints = _extract_contextual_integers(u_part)
            if t_ints is None:
                return GradingOutcome(False, "VALUE_MISMATCH", f"Part ({idx + 1}): Invalid target integer list.")
            if u_ints is None or len(u_ints) != len(t_ints):
                return GradingOutcome(
                    False,
                    "FORM_MISMATCH",
                    f"Part ({idx + 1}): List all three integers in full (for example, 29, 31, 33 or 29, 31 and 33).",
                )
            if sorted(u_ints) != sorted(t_ints):
                return GradingOutcome(
                    False,
                    "VALUE_MISMATCH",
                    f"Part ({idx + 1}): Check all three consecutive integers carefully.",
                )
        else:
            u_val, err_msg = _parse_contextual_scalar(u_part)
            if u_val is None:
                return GradingOutcome(False, "VALUE_MISMATCH", f"Part ({idx + 1}): {err_msg}")
            if u_val.free_symbols:
                return GradingOutcome(
                    False,
                    "VALUE_MISMATCH",
                    f"Part ({idx + 1}): Enter a numeric value for this contextual answer.",
                )
            t_val, _ = _parse_contextual_scalar(t_part)
            if t_val is None or sympy.simplify(u_val.doit() - t_val.doit()) != 0:
                return GradingOutcome(
                    False,
                    "VALUE_MISMATCH",
                    f"Part ({idx + 1}): Check your calculated value in context.",
                )

    return GradingOutcome(True, "MATCH")


def grade_multi_line_steps(
    raw_input: str | Sequence[str],
    target_answers: Sequence[str],
    *,
    task_id: str | None = None,
    seed_parameters: dict[str, Any] | None = None,
    allow_direct_final_answer: bool = False,
    fsm_state: str | None = None,
    required_form: RequiredASTForm = RequiredASTForm.ANY_EQUIVALENT,
    node_id: str | None = None,
    statement_reason_spec: Any | None = None,
    assessment_modality: str | None = None,
) -> GradingOutcome:
    """Grade guided multi-line equation or algebraic simplification steps with step-level validation."""
    if task_id in _LINEAR_EQUATION_MULTILINE_TASKS:
        return _grade_linear_equation_steps(
            raw_input,
            target_answers,
            task_id=task_id,
            seed_parameters=seed_parameters,
            allow_direct_final_answer=allow_direct_final_answer,
            fsm_state=fsm_state,
            node_id=node_id,
            statement_reason_spec=statement_reason_spec,
            assessment_modality=assessment_modality,
        )
    if task_id in _QUAD_EQUATION_MULTILINE_TASKS:
        return _grade_quadratic_equation_steps(
            raw_input,
            target_answers,
            task_id=task_id,
            seed_parameters=seed_parameters,
            allow_direct_final_answer=allow_direct_final_answer,
            fsm_state=fsm_state,
            node_id=node_id,
            statement_reason_spec=statement_reason_spec,
            assessment_modality=assessment_modality,
        )
    user_steps = _split_multi_line_steps(raw_input)
    if not user_steps:
        return GradingOutcome(False, "VALUE_MISMATCH", "Please enter your working steps.")
    for b_idx, b_line in enumerate(user_steps, start=1):
        scope_msg = detect_off_grade_caps_probe(b_line)
        if scope_msg is not None:
            return GradingOutcome(False, "VALUE_MISMATCH", scope_msg)
        if _DECIMAL_POINT_RE.search(b_line):
            return GradingOutcome(False, "FORMAT_INTERCEPT", _SA_DECIMAL_COMMA_HINT)
        bracket_err = _check_bracket_balance(b_line, b_idx)
        if bracket_err is not None:
            return GradingOutcome(False, "FORMAT_INTERCEPT", bracket_err)

    opted_out = is_direct_final_answer_opted_out(
        node_id=node_id,
        task_id=task_id,
        statement_reason_spec=statement_reason_spec,
        assessment_modality=assessment_modality,
    )
    is_retry_state = str(fsm_state or "").strip() in _GEOM_RETRY_FSM_STATES
    is_alg_multiline = task_id in _ALG_MULTILINE_TASKS
    if len(user_steps) == 1:
        if allow_direct_final_answer and not opted_out:
            u_line = re.sub(r"^\$+|\$+$", "", user_steps[0]).strip()
            t_line = re.sub(r"^\$+|\$+$", "", target_answers[-1]).strip()
            u_val_str = u_line
            alg_identity_lhs_str: str | None = None
            if u_val_str.startswith("="):
                u_val_str = u_val_str[1:].strip()
            else:
                m_lead = _LEADING_EQ_VAR_RE.match(u_val_str)
                if m_lead:
                    u_val_str = m_lead.group(1).strip()
                else:
                    m_trail = _TRAILING_EQ_VAR_RE.match(u_val_str)
                    if m_trail:
                        u_val_str = m_trail.group(1).strip()
                    elif is_alg_multiline and "=" in u_val_str:
                        eq_parts = [p.strip() for p in u_val_str.split("=")]
                        if len(eq_parts) == 2 and eq_parts[0] and eq_parts[1]:
                            alg_identity_lhs_str = eq_parts[0]
                            u_val_str = eq_parts[1]
            t_val_str = t_line
            mt_lead = _LEADING_EQ_VAR_RE.match(t_val_str)
            if mt_lead:
                t_val_str = mt_lead.group(1).strip()
            try:
                u_final_p = parse_sa_input(u_val_str, expected_arity=1, allow_decimal_point=False)
                t_final_p = parse_sa_input(t_val_str, expected_arity=1, allow_decimal_point=True)
                alg_lhs_p = (
                    parse_sa_input(alg_identity_lhs_str, expected_arity=1, allow_decimal_point=False)
                    if alg_identity_lhs_str is not None
                    else None
                )
            except ValueError:
                return GradingOutcome(
                    False,
                    "VALUE_MISMATCH",
                    (
                        "Could not parse your algebraic expression."
                        if is_alg_multiline
                        else "Could not parse your final answer."
                    ),
                )
            if u_final_p.is_format_intercept or (
                alg_lhs_p is not None and alg_lhs_p.is_format_intercept
            ):
                return GradingOutcome(
                    False,
                    "FORMAT_INTERCEPT",
                    u_final_p.format_hint_message
                    or (alg_lhs_p.format_hint_message if alg_lhs_p is not None else None)
                    or _SA_DECIMAL_COMMA_HINT,
                )
            if not u_final_p.parsed_items or not t_final_p.parsed_items:
                return GradingOutcome(
                    False,
                    "VALUE_MISMATCH",
                    (
                        "Enter a valid algebraic expression."
                        if is_alg_multiline
                        else "Enter a valid final answer."
                    ),
                )
            if alg_identity_lhs_str is not None:
                if not alg_lhs_p or not alg_lhs_p.parsed_items:
                    return GradingOutcome(
                        False,
                        "VALUE_MISMATCH",
                        "Could not parse the left-hand side of your simplification.",
                    )
                lhs_check = verify_symbolic_equivalence(
                    user_exprs=alg_lhs_p.parsed_items,
                    target_exprs=t_final_p.parsed_items,
                    required_form=RequiredASTForm.ANY_EQUIVALENT,
                    timeout_ms=2000,
                )
                if not lhs_check.is_correct:
                    return GradingOutcome(
                        False,
                        "VALUE_MISMATCH",
                        "The left-hand side of '=' is not equivalent to the given expression.",
                    )
            u_expr = u_final_p.parsed_items[0]
            t_expr = t_final_p.parsed_items[0]
            if task_id in _ALG_FACTOR_MULTILINE_TASKS or required_form == RequiredASTForm.FACTORED_PRODUCT:
                fact_ok, fact_msg = validate_ast_form(u_expr, RequiredASTForm.FACTORED_PRODUCT)
                if not fact_ok:
                    return GradingOutcome(False, "FORM_MISMATCH", fact_msg)
            elif task_id in _ALG_FRAC_FACTOR_CANCEL_TASKS:
                simp_ok, simp_msg = is_simplified_rational_ast(
                    u_expr, require_expanded_numerator=False
                )
                if not simp_ok:
                    return GradingOutcome(False, "FORM_MISMATCH", simp_msg)
            elif task_id in _ALG_FRAC_MULTILINE_TASKS:
                simp_ok, simp_msg = is_simplified_rational_ast(
                    u_expr, require_expanded_numerator=True
                )
                if not simp_ok:
                    return GradingOutcome(False, "FORM_MISMATCH", simp_msg)
                if task_id in _ALG_FRAC_FACTORED_DENOM_TASKS:
                    f_parts = _extract_single_fraction_parts(u_expr)
                    if f_parts is None:
                        return GradingOutcome(
                            False,
                            "FORM_MISMATCH",
                            "Keep the factored LCD in the denominator.",
                        )
                    den_ok, den_msg = is_completely_factored_ast(f_parts[1])
                    if not den_ok:
                        return GradingOutcome(
                            False,
                            "FORM_MISMATCH",
                            f"Keep the denominator in factored form ({den_msg}).",
                        )
            elif is_alg_multiline:
                if task_id == "div_poly_leaving_positive_denom" and _RAW_NEGATIVE_EXPONENT_RE.search(u_val_str):
                    return GradingOutcome(
                        False,
                        "FORM_MISMATCH",
                        "Leave all exponents positive (keep powers of x in the denominator).",
                    )
                exp_ok, exp_msg = validate_ast_form(u_expr, RequiredASTForm.EXPANDED_POLYNOMIAL)
                if not exp_ok:
                    return GradingOutcome(False, "FORM_MISMATCH", exp_msg)
                if _has_unreduced_monomial_fraction(u_expr):
                    return GradingOutcome(
                        False,
                        "FORM_MISMATCH",
                        "Simplify each fraction completely by dividing coefficients and cancelling common variables.",
                    )
            else:
                guard_outcome = validate_raw_symbolic_guards(
                    u_val_str,
                    required_form=required_form,
                    task_id=task_id,
                    parsed_exprs=(u_expr,),
                )
                if guard_outcome is not None:
                    return guard_outcome
                if required_form != RequiredASTForm.ANY_EQUIVALENT:
                    form_ok, form_msg = validate_ast_form(u_expr, required_form)
                    if not form_ok:
                        return GradingOutcome(False, "FORM_MISMATCH", form_msg)
                elif not t_expr.free_symbols:
                    simp_ok, simp_msg = _is_simplified_numeric_root(u_expr)
                    if not simp_ok:
                        return GradingOutcome(
                            False,
                            "FORM_MISMATCH",
                            simp_msg or "Simplify your final answer completely.",
                        )

            if u_final_p.parsed_items == t_final_p.parsed_items:
                return GradingOutcome(True, "MATCH")
            final_check = verify_symbolic_equivalence(
                user_exprs=u_final_p.parsed_items,
                target_exprs=t_final_p.parsed_items,
                required_form=RequiredASTForm.ANY_EQUIVALENT,
                timeout_ms=2000,
            )
            if final_check.is_correct:
                return GradingOutcome(True, "MATCH")
            return GradingOutcome(
                False,
                "VALUE_MISMATCH",
                (
                    "Check your algebraic simplification."
                    if is_alg_multiline
                    else "Check your final answer."
                ),
            )
        if not allow_direct_final_answer and is_retry_state:
            return GradingOutcome(False, "WORKING_STEPS_REQUIRED", _WORKING_STEPS_REQUIRED_MSG)

    effective_target_answers: Sequence[str] = target_answers
    total_steps = len(target_answers)
    is_hcf_shared_binomial = task_id == "sub_hcf_shared_binomial_denom"
    is_alg_frac_factor_cancel = task_id in _ALG_FRAC_FACTOR_CANCEL_TASKS
    is_exp_frac_neg_exp = task_id == "exp_eq_fraction_negative_exponent"
    if is_exp_frac_neg_exp and total_steps == 2 and len(user_steps) == 3:
        opt_step1 = _extract_fraction_neg_exp_step1(target_answers, seed_parameters)
        if opt_step1 is not None:
            effective_target_answers = [opt_step1, target_answers[0], target_answers[1]]
            effective_total_steps = 3
        else:
            effective_total_steps = total_steps
    elif is_hcf_shared_binomial and len(user_steps) == 4:
        effective_total_steps = 4
    elif is_alg_frac_factor_cancel and total_steps <= len(user_steps) <= total_steps + 2:
        effective_total_steps = len(user_steps)
    else:
        effective_total_steps = total_steps
    hcf_step1_was_factored_split = False
    alg_frac_saw_full_factor_step = False

    # Validate each provided step against its target step so early mistakes give immediate step-level feedback
    # (and allow trap_diagnostics like multiplied_coefficient_into_base to fire even on partial submissions).
    check_count = min(len(user_steps), effective_total_steps)
    for idx in range(check_count):
        step_num = idx + 1
        u_line = re.sub(r"^\$+|\$+$", "", user_steps[idx]).strip()
        t_idx = min(idx, len(effective_target_answers) - 1)
        t_line = re.sub(r"^\$+|\$+$", "", effective_target_answers[t_idx]).strip()
        is_final_step = idx == effective_total_steps - 1

        if not is_final_step and "=" in t_line:
            t_sides = [s.strip() for s in t_line.split("=")]
            try:
                t_lhs_p = parse_sa_input(t_sides[0], expected_arity=1, allow_decimal_point=True)
                t_rhs_p = parse_sa_input(t_sides[1], expected_arity=1, allow_decimal_point=True)
            except ValueError:
                return GradingOutcome(
                    False,
                    "VALUE_MISMATCH",
                    f"Step {step_num}: Invalid target equation step.",
                )
            if not t_lhs_p.parsed_items or not t_rhs_p.parsed_items:
                return GradingOutcome(
                    False,
                    "VALUE_MISMATCH",
                    f"Step {step_num}: Could not parse target equation step.",
                )
            t_lhs, t_rhs = t_lhs_p.parsed_items[0], t_rhs_p.parsed_items[0]

            # For simple parameter-assignment steps like "d = 4" or "c = -2", accept BOTH "d = 4" and bare "4".
            is_simple_var_assignment = isinstance(t_lhs, sympy.Symbol) and not t_rhs.free_symbols
            if "=" not in u_line and is_simple_var_assignment:
                try:
                    u_val_p = parse_sa_input(u_line, expected_arity=1, allow_decimal_point=False)
                except ValueError:
                    return GradingOutcome(
                        False,
                        "VALUE_MISMATCH",
                        f"Step {step_num}: Enter a valid value for {t_sides[0]}.",
                    )
                if u_val_p.is_format_intercept:
                    return GradingOutcome(
                        False,
                        "FORMAT_INTERCEPT",
                        u_val_p.format_hint_message or _SA_DECIMAL_COMMA_HINT,
                    )
                if not u_val_p.parsed_items:
                    return GradingOutcome(
                        False,
                        "VALUE_MISMATCH",
                        f"Step {step_num}: Enter a valid value for {t_sides[0]}.",
                    )
                u_val_expr = u_val_p.parsed_items[0]
                if u_val_expr == t_rhs:
                    continue
                val_check = verify_symbolic_equivalence(
                    user_exprs=(u_val_expr,),
                    target_exprs=(t_rhs,),
                    required_form=RequiredASTForm.ANY_EQUIVALENT,
                    timeout_ms=2000,
                )
                if not val_check.is_correct:
                    return GradingOutcome(
                        False,
                        "VALUE_MISMATCH",
                        f"Step {step_num}: Check your value for {t_sides[0]}.",
                    )
                continue

            u_sides = [s.strip() for s in u_line.split("=")]
            if len(u_sides) != 2 or not u_sides[0] or not u_sides[1]:
                return GradingOutcome(
                    False,
                    "VALUE_MISMATCH",
                    f"Step {step_num}: Write this step as an equation with one '=' sign (left side = right side).",
                )
            try:
                u_lhs_p = parse_sa_input(u_sides[0], expected_arity=1, allow_decimal_point=False)
                u_rhs_p = parse_sa_input(u_sides[1], expected_arity=1, allow_decimal_point=False)
            except ValueError:
                return GradingOutcome(
                    False,
                    "VALUE_MISMATCH",
                    f"Step {step_num}: Check your mathematical syntax on both sides of '='.",
                )
            if u_lhs_p.is_format_intercept or u_rhs_p.is_format_intercept:
                return GradingOutcome(
                    False,
                    "FORMAT_INTERCEPT",
                    u_lhs_p.format_hint_message
                    or u_rhs_p.format_hint_message
                    or _SA_DECIMAL_COMMA_HINT,
                )
            if not u_lhs_p.parsed_items or not u_rhs_p.parsed_items:
                return GradingOutcome(
                    False,
                    "VALUE_MISMATCH",
                    f"Step {step_num}: Could not parse this equation step.",
                )
            u_lhs, u_rhs = u_lhs_p.parsed_items[0], u_rhs_p.parsed_items[0]

            ok_l, msg_l = _side_matches_structural_step(
                u_lhs, t_lhs, user_raw=u_sides[0], target_raw=t_sides[0]
            )
            ok_r, msg_r = _side_matches_structural_step(
                u_rhs, t_rhs, user_raw=u_sides[1], target_raw=t_sides[1]
            )
            if not (ok_l and ok_r):
                # Also accept swapped equation sides (RHS = LHS)
                sw_l, _ = _side_matches_structural_step(
                    u_lhs, t_rhs, user_raw=u_sides[0], target_raw=t_sides[1]
                )
                sw_r, _ = _side_matches_structural_step(
                    u_rhs, t_lhs, user_raw=u_sides[1], target_raw=t_sides[0]
                )
                if not (sw_l and sw_r):
                    # For fnc_find_input_inverse_steps Step 1, also accept the valid first inverse-operation line
                    # (e.g. '2x = 18 - 4' or '18 - 4 = 2x') alongside direct substitution ('18 = 2x + 4').
                    if idx == 0 and task_id == "fnc_find_input_inverse_steps" and _matches_inverse_first_step(
                        u_lhs,
                        u_rhs,
                        target_answers=target_answers,
                        seed_parameters=seed_parameters,
                    ):
                        continue
                    detail = msg_l if not ok_l else msg_r
                    return GradingOutcome(
                        False,
                        "VALUE_MISMATCH",
                        f"Step {step_num}: {detail or 'Check this intermediate equation step.'}",
                    )
        else:
            # Algebraic simplification step or final equation value line:
            # Accept optional leading '=' (e.g. '= 3x^2 + 7x - 7'), optional 'var = <val>' / '<val> = var',
            # and for algebraic multi-line tasks also accept valid identity lines 'LHS = RHS' where LHS is
            # mathematically equivalent to the target and RHS satisfies the step's structural form.
            u_val_str = u_line
            alg_identity_lhs_str: str | None = None
            if u_val_str.startswith("="):
                u_val_str = u_val_str[1:].strip()
            else:
                m_lead = _LEADING_EQ_VAR_RE.match(u_val_str)
                if m_lead:
                    u_val_str = m_lead.group(1).strip()
                else:
                    m_trail = _TRAILING_EQ_VAR_RE.match(u_val_str)
                    if m_trail:
                        u_val_str = m_trail.group(1).strip()
                    elif is_alg_multiline and "=" in u_val_str:
                        eq_parts = [p.strip() for p in u_val_str.split("=")]
                        if len(eq_parts) == 2 and eq_parts[0] and eq_parts[1]:
                            alg_identity_lhs_str = eq_parts[0]
                            u_val_str = eq_parts[1]

            t_val_str = t_line
            mt_lead = _LEADING_EQ_VAR_RE.match(t_val_str)
            if mt_lead:
                t_val_str = mt_lead.group(1).strip()

            try:
                u_final_p = parse_sa_input(u_val_str, expected_arity=1, allow_decimal_point=False)
                t_final_p = parse_sa_input(t_val_str, expected_arity=1, allow_decimal_point=True)
                alg_lhs_p = (
                    parse_sa_input(alg_identity_lhs_str, expected_arity=1, allow_decimal_point=False)
                    if alg_identity_lhs_str is not None
                    else None
                )
            except ValueError:
                return GradingOutcome(
                    False,
                    "VALUE_MISMATCH",
                    (
                        f"Step {step_num}: Could not parse your algebraic expression."
                        if is_alg_multiline
                        else f"Step {step_num} (Final Answer): Could not parse your final value for x."
                    ),
                )
            if u_final_p.is_format_intercept or (
                alg_lhs_p is not None and alg_lhs_p.is_format_intercept
            ):
                return GradingOutcome(
                    False,
                    "FORMAT_INTERCEPT",
                    u_final_p.format_hint_message
                    or (alg_lhs_p.format_hint_message if alg_lhs_p is not None else None)
                    or _SA_DECIMAL_COMMA_HINT,
                )
            if not u_final_p.parsed_items or not t_final_p.parsed_items:
                return GradingOutcome(
                    False,
                    "VALUE_MISMATCH",
                    (
                        f"Step {step_num}: Enter a valid algebraic expression."
                        if is_alg_multiline
                        else f"Step {step_num} (Final Answer): Enter a valid value for x (e.g. x = 3/2 or 1,5)."
                    ),
                )
            if alg_identity_lhs_str is not None:
                if not alg_lhs_p or not alg_lhs_p.parsed_items:
                    return GradingOutcome(
                        False,
                        "VALUE_MISMATCH",
                        f"Step {step_num}: Could not parse the left-hand side of your simplification.",
                    )
                lhs_check = verify_symbolic_equivalence(
                    user_exprs=alg_lhs_p.parsed_items,
                    target_exprs=t_final_p.parsed_items,
                    required_form=RequiredASTForm.ANY_EQUIVALENT,
                    timeout_ms=2000,
                )
                if not lhs_check.is_correct:
                    return GradingOutcome(
                        False,
                        "VALUE_MISMATCH",
                        f"Step {step_num}: The left-hand side of '=' is not equivalent to the given expression.",
                    )
            u_expr = u_final_p.parsed_items[0]
            _t_expr = t_final_p.parsed_items[0]

            if is_alg_multiline:
                if task_id in _ALG_FACTOR_MULTILINE_TASKS:
                    # Step-by-step progression checks for Wave 3D factorisation
                    if not is_final_step:
                        already_factored, _ = is_completely_factored_ast(u_expr)
                        if already_factored:
                            return GradingOutcome(
                                False,
                                "FORM_MISMATCH",
                                f"Step {step_num}: Show the intermediate factorisation step first, then write the final completely factorised product on the last line.",
                            )
                        if task_id == "grp_commutative_addition_trap":
                            if not _has_matching_common_bracket(u_expr, exact_term_order=True):
                                return GradingOutcome(
                                    False,
                                    "FORM_MISMATCH",
                                    f"Step {step_num}: Rewrite the brackets in matching order (for example, (a + b)) before extracting the common bracket.",
                                )
                        elif task_id == "grp_sign_change_bracket":
                            if not _has_matching_common_bracket(u_expr, exact_term_order=False):
                                return GradingOutcome(
                                    False,
                                    "FORM_MISMATCH",
                                    f"Step {step_num}: Apply the sign-change rule so both terms share the exact same bracket before factorising.",
                                )
                        elif task_id == "grp_four_terms_in_pairs":
                            if not _has_matching_common_bracket(u_expr, exact_term_order=False):
                                return GradingOutcome(
                                    False,
                                    "FORM_MISMATCH",
                                    f"Step {step_num}: Group the four terms in pairs and mini-factorise each pair so both terms share a common bracket.",
                                )
                        elif task_id in _ALG_FACTOR_HCF_STEP_TASKS:
                            if not isinstance(u_expr, sympy.Mul) or not _all_add_factors_primitive(u_expr):
                                return GradingOutcome(
                                    False,
                                    "FORM_MISMATCH",
                                    f"Step {step_num}: Extract the full highest common factor first so no common numerical factor remains inside the bracket.",
                                )
                        elif task_id in _ALG_FACTOR_DOTS_STEP_TASKS:
                            alg_factors = [
                                f for f in _flatten_mul_factors(u_expr) if f.free_symbols
                            ]
                            if not isinstance(u_expr, sympy.Mul) or len(alg_factors) < 2:
                                return GradingOutcome(
                                    False,
                                    "FORM_MISMATCH",
                                    f"Step {step_num}: Apply Difference of Two Squares once first before factorising the remaining difference.",
                                )
                        elif task_id in _ALG_FACTOR_NEG_REORDER_TASKS:
                            if not isinstance(u_expr, sympy.Mul):
                                return GradingOutcome(
                                    False,
                                    "FORM_MISMATCH",
                                    f"Step {step_num}: Reorder into descending powers and extract -1 first before factorising the trinomial.",
                                )
                    else:
                        fact_ok, fact_msg = validate_ast_form(
                            u_expr, RequiredASTForm.FACTORED_PRODUCT
                        )
                        if not fact_ok:
                            return GradingOutcome(
                                False,
                                "FORM_MISMATCH",
                                f"Step {step_num} (Final Answer): {fact_msg}",
                            )
                elif task_id in _ALG_FRAC_MULTILINE_TASKS:
                    # Step-by-step progression checks for Wave 3E algebraic fractions
                    if task_id in _ALG_FRAC_FACTOR_CANCEL_TASKS:
                        if not is_final_step:
                            is_last_intermediate = idx == effective_total_steps - 2
                            already_simp, _ = is_simplified_rational_ast(
                                u_expr, require_expanded_numerator=False
                            )
                            if already_simp:
                                return GradingOutcome(
                                    False,
                                    "FORM_MISMATCH",
                                    f"Step {step_num}: Show the factored (and inverted, if dividing) expression before cancelling common factors.",
                                )
                            parts_f = _extract_single_fraction_parts(u_expr)
                            if parts_f is None:
                                return GradingOutcome(
                                    False,
                                    "FORM_MISMATCH",
                                    f"Step {step_num}: Write the factored algebraic fraction before cancelling.",
                                )
                            f_num, f_den, _ = parts_f
                            if task_id == "simp_hcf_over_monomial":
                                if not isinstance(f_num, sympy.Mul):
                                    return GradingOutcome(
                                        False,
                                        "FORM_MISMATCH",
                                        f"Step {step_num}: Factor out the highest common factor (HCF) from the numerator before cancelling.",
                                    )
                                num_full, _ = is_completely_factored_ast(f_num)
                                if num_full:
                                    alg_frac_saw_full_factor_step = True
                                if is_last_intermediate and not alg_frac_saw_full_factor_step:
                                    return GradingOutcome(
                                        False,
                                        "FORM_MISMATCH",
                                        f"Step {step_num}: Extract the full monomial HCF from the numerator before cancelling.",
                                    )
                            elif task_id == "simp_dots_over_sign_change":
                                if not isinstance(f_num, sympy.Mul):
                                    return GradingOutcome(
                                        False,
                                        "FORM_MISMATCH",
                                        f"Step {step_num}: Factorise the numerator using Difference of Two Squares before cancelling.",
                                    )
                            elif task_id in (
                                "simp_trinomial_over_dots",
                                "simp_hcf_trinomial_over_hcf_dots",
                            ):
                                if not isinstance(f_num, sympy.Mul) and not isinstance(
                                    f_den, sympy.Mul
                                ):
                                    return GradingOutcome(
                                        False,
                                        "FORM_MISMATCH",
                                        f"Step {step_num}: Factorise the numerator and denominator before cancelling common factors.",
                                    )
                                if isinstance(f_num, sympy.Mul) and isinstance(
                                    f_den, sympy.Mul
                                ):
                                    num_full, _ = is_completely_factored_ast(f_num)
                                    den_full, _ = is_completely_factored_ast(f_den)
                                    if num_full and den_full:
                                        alg_frac_saw_full_factor_step = True
                                if is_last_intermediate and not alg_frac_saw_full_factor_step:
                                    if not isinstance(f_num, sympy.Mul) or not isinstance(
                                        f_den, sympy.Mul
                                    ):
                                        return GradingOutcome(
                                            False,
                                            "FORM_MISMATCH",
                                            f"Step {step_num}: Factorise both the numerator and the denominator completely before cancelling common factors.",
                                        )
                                    return GradingOutcome(
                                        False,
                                        "FORM_MISMATCH",
                                        f"Step {step_num}: Complete factorising both the numerator and denominator (including any Difference of Two Squares or trinomial) before cancelling.",
                                    )
                            else:
                                # Multiplication / division tasks: allow an earlier invert-only step when
                                # followed by a completely factorised step before the final answer.
                                if not _has_unfactored_high_degree_add(u_expr):
                                    alg_frac_saw_full_factor_step = True
                                elif is_last_intermediate and not alg_frac_saw_full_factor_step:
                                    return GradingOutcome(
                                        False,
                                        "FORM_MISMATCH",
                                        f"Step {step_num}: Invert the divisor (if dividing) and factorise all polynomials completely before cancelling.",
                                    )
                        else:
                            simp_ok, simp_msg = is_simplified_rational_ast(
                                u_expr, require_expanded_numerator=False
                            )
                            if not simp_ok:
                                return GradingOutcome(
                                    False,
                                    "FORM_MISMATCH",
                                    f"Step {step_num} (Final Answer): {simp_msg}",
                                )
                    elif task_id in _ALG_FRAC_LCD_2STEP_TASKS:
                        if not is_final_step:
                            parts_f = _extract_single_fraction_parts(u_expr)
                            if parts_f is None:
                                return GradingOutcome(
                                    False,
                                    "FORM_MISMATCH",
                                    f"Step {step_num}: Combine both fractions over the single LCD first.",
                                )
                            already_simp, _ = is_simplified_rational_ast(
                                u_expr, require_expanded_numerator=True
                            )
                            if already_simp:
                                return GradingOutcome(
                                    False,
                                    "FORM_MISMATCH",
                                    f"Step {step_num}: Show the scaled numerators over the LCD first, then simplify on the final line.",
                                )
                        else:
                            simp_ok, simp_msg = is_simplified_rational_ast(
                                u_expr, require_expanded_numerator=True
                            )
                            if not simp_ok:
                                return GradingOutcome(
                                    False,
                                    "FORM_MISMATCH",
                                    f"Step {step_num} (Final Answer): {simp_msg}",
                                )
                            if task_id in _ALG_FRAC_FACTORED_DENOM_TASKS:
                                f_parts = _extract_single_fraction_parts(u_expr)
                                if f_parts is None:
                                    return GradingOutcome(
                                        False,
                                        "FORM_MISMATCH",
                                        f"Step {step_num} (Final Answer): Keep the factored LCD in the denominator.",
                                    )
                                den_ok, den_msg = is_completely_factored_ast(f_parts[1])
                                if not den_ok:
                                    return GradingOutcome(
                                        False,
                                        "FORM_MISMATCH",
                                        f"Step {step_num} (Final Answer): Keep the denominator in factored form ({den_msg}).",
                                    )
                    elif task_id in _ALG_FRAC_LCD_3STEP_TASKS:
                        if not is_final_step:
                            if is_hcf_shared_binomial and idx == 0:
                                if _is_hcf_factored_two_fraction_step(u_expr):
                                    hcf_step1_was_factored_split = True
                                elif effective_total_steps == 4:
                                    return GradingOutcome(
                                        False,
                                        "FORM_MISMATCH",
                                        f"Step {step_num}: Factor out the HCF from the first denominator first before combining over the smallest LCD.",
                                    )
                                else:
                                    parts_f = _extract_single_fraction_parts(u_expr)
                                    if parts_f is None:
                                        return GradingOutcome(
                                            False,
                                            "FORM_MISMATCH",
                                            f"Step {step_num}: Factor out the HCF from the first denominator or combine the fractions over the smallest LCD first.",
                                        )
                                    f_num, _, den_deg = parts_f
                                    if den_deg >= 2:
                                        return GradingOutcome(
                                            False,
                                            "FORM_MISMATCH",
                                            f"Step {step_num}: Factor out the HCF from the first denominator first so you use the smallest LCD.",
                                        )
                                    if not (
                                        _has_unexpanded_bracket_product(f_num)
                                        or _has_inner_negated_sum(f_num)
                                    ):
                                        return GradingOutcome(
                                            False,
                                            "FORM_MISMATCH",
                                            f"Step {step_num}: Write the scaled numerators over the LCD with protective brackets before expanding.",
                                        )
                            else:
                                parts_f = _extract_single_fraction_parts(u_expr)
                                if parts_f is None:
                                    return GradingOutcome(
                                        False,
                                        "FORM_MISMATCH",
                                        f"Step {step_num}: Combine the fractions over one common denominator first.",
                                    )
                                f_num, _, den_deg = parts_f
                                if is_hcf_shared_binomial and den_deg >= 2:
                                    return GradingOutcome(
                                        False,
                                        "FORM_MISMATCH",
                                        f"Step {step_num}: Factor out the HCF from the first denominator first so you use the smallest LCD.",
                                    )
                                if idx == 0 or (
                                    is_hcf_shared_binomial
                                    and effective_total_steps == 4
                                    and idx == 1
                                ):
                                    if not (
                                        _has_unexpanded_bracket_product(f_num)
                                        or _has_inner_negated_sum(f_num)
                                    ):
                                        return GradingOutcome(
                                            False,
                                            "FORM_MISMATCH",
                                            f"Step {step_num}: Write the scaled numerators over the LCD with protective brackets before expanding.",
                                        )
                                else:
                                    already_simp, _ = is_simplified_rational_ast(
                                        u_expr, require_expanded_numerator=True
                                    )
                                    if already_simp:
                                        return GradingOutcome(
                                            False,
                                            "FORM_MISMATCH",
                                            f"Step {step_num}: Show the intermediate expanded/unreduced step first, then write the final simplified fraction on the last line.",
                                        )
                                    if task_id == "sub_monomial_denom_hcf_reduce":
                                        if _has_inner_negated_sum(f_num):
                                            return GradingOutcome(
                                                False,
                                                "FORM_MISMATCH",
                                                f"Step {step_num}: Distribute the negative sign across the second bracket before reducing by the HCF.",
                                            )
                                    elif (
                                        is_hcf_shared_binomial
                                        and hcf_step1_was_factored_split
                                        and effective_total_steps == 3
                                    ):
                                        # Literal prompt progression: Step 1 factorised the first denominator,
                                        # so Step 2 may show either the bracketed LCD numerator or the expanded numerator.
                                        pass
                                    else:
                                        if _has_unexpanded_bracket_product(
                                            f_num
                                        ) or _has_inner_negated_sum(f_num):
                                            return GradingOutcome(
                                                False,
                                                "FORM_MISMATCH",
                                                f"Step {step_num}: Expand all brackets in the numerator on Step 2 before collecting like terms.",
                                            )
                        else:
                            simp_ok, simp_msg = is_simplified_rational_ast(
                                u_expr, require_expanded_numerator=True
                            )
                            if not simp_ok:
                                return GradingOutcome(
                                    False,
                                    "FORM_MISMATCH",
                                    f"Step {step_num} (Final Answer): {simp_msg}",
                                )
                            if task_id in _ALG_FRAC_FACTORED_DENOM_TASKS:
                                f_parts = _extract_single_fraction_parts(u_expr)
                                if f_parts is None:
                                    return GradingOutcome(
                                        False,
                                        "FORM_MISMATCH",
                                        f"Step {step_num} (Final Answer): Keep the factored LCD in the denominator.",
                                    )
                                den_ok, den_msg = is_completely_factored_ast(f_parts[1])
                                if not den_ok:
                                    return GradingOutcome(
                                        False,
                                        "FORM_MISMATCH",
                                        f"Step {step_num} (Final Answer): Keep the denominator in factored form ({den_msg}).",
                                    )
                    elif task_id in _ALG_FRAC_SIGN_CHANGE_2STEP_TASKS:
                        if not is_final_step:
                            if _has_negative_x_binomial_denominator(u_expr):
                                return GradingOutcome(
                                    False,
                                    "FORM_MISMATCH",
                                    f"Step {step_num}: Apply the sign-change rule (a - x) = -(x - a) first so both fractions share denominator (x - a).",
                                )
                            already_simp, _ = is_simplified_rational_ast(
                                u_expr, require_expanded_numerator=True
                            )
                            if already_simp:
                                return GradingOutcome(
                                    False,
                                    "FORM_MISMATCH",
                                    f"Step {step_num}: Show the sign-changed fractions over (x - a) first, then combine on the final line.",
                                )
                        else:
                            simp_ok, simp_msg = is_simplified_rational_ast(
                                u_expr, require_expanded_numerator=True
                            )
                            if not simp_ok:
                                return GradingOutcome(
                                    False,
                                    "FORM_MISMATCH",
                                    f"Step {step_num} (Final Answer): {simp_msg}",
                                )
                # Step-by-step progression checks for Wave 3C algebraic expressions
                elif not is_final_step:
                    if task_id == "alg_subtract_poly_from_poly":
                        # Prompt is in prose ("Subtract A from B"): accept BOTH the Switch Rule
                        # setup '(B) - (A)' AND the bracket-removed line before collecting like terms.
                        exp_ok, _ = validate_ast_form(u_expr, RequiredASTForm.EXPANDED_POLYNOMIAL)
                        if exp_ok:
                            return GradingOutcome(
                                False,
                                "FORM_MISMATCH",
                                f"Step {step_num}: Show the setup or expanded terms first, then collect like terms on the final line.",
                            )
                    elif task_id in _ALG_EXPANSION_STEP_TASKS:
                        # Reject unexpanded prompt echoes (non-unit multiplier k*(...), binomial*(...), or unsplit fraction)
                        # while accepting valid intermediate bracketed forms like '(4x + 8) - (6x - 18)'
                        # alongside fully expanded uncollected forms like '4x + 8 - 6x + 18'.
                        if _has_unexpanded_nonunit_product(u_expr):
                            return GradingOutcome(
                                False,
                                "FORM_MISMATCH",
                                f"Step {step_num}: Expand all brackets before collecting like terms.",
                            )
                        exp_ok, _ = validate_ast_form(u_expr, RequiredASTForm.EXPANDED_POLYNOMIAL)
                        if exp_ok and not _has_unreduced_monomial_fraction(u_expr):
                            return GradingOutcome(
                                False,
                                "FORM_MISMATCH",
                                f"Step {step_num}: Show the uncollected expanded terms first, then collect like terms on the final line.",
                            )
                    elif task_id in _ALG_NESTED_BRACKET_TASKS:
                        if _has_inner_negated_sum(u_expr):
                            return GradingOutcome(
                                False,
                                "FORM_MISMATCH",
                                f"Step {step_num}: Expand the inner bracket by distributing -1 first.",
                            )
                        inner_add = _extract_nested_bracket_inner_add(u_expr)
                        if inner_add is None or _has_unexpanded_bracket_product(inner_add):
                            return GradingOutcome(
                                False,
                                "FORM_MISMATCH",
                                (
                                    f"Step {step_num}: Keep the outside monomial factored out and expand only the inner bracket on Step 1."
                                    if idx == 0
                                    else f"Step {step_num}: Keep the outside monomial factored out and collect like terms inside the bracket before multiplying out on the final line."
                                ),
                            )
                        if total_steps >= 3 and idx == 0:
                            if not _has_uncollected_variable_like_terms(inner_add):
                                return GradingOutcome(
                                    False,
                                    "FORM_MISMATCH",
                                    f"Step {step_num}: Show the expanded inner bracket (before collecting like terms) on Step 1, then collect like terms on Step 2.",
                                )
                        else:
                            inner_ok, _ = validate_ast_form(
                                inner_add, RequiredASTForm.EXPANDED_POLYNOMIAL
                            )
                            if not inner_ok:
                                return GradingOutcome(
                                    False,
                                    "FORM_MISMATCH",
                                    f"Step {step_num}: Collect all like terms inside the bracket on Step {step_num} before multiplying by the outside monomial.",
                                )
                    elif task_id in _ALG_BUTTERFLY_SPLIT_TASKS:
                        if not isinstance(u_expr, sympy.Add) or _has_unexpanded_bracket_product(u_expr):
                            return GradingOutcome(
                                False,
                                "FORM_MISMATCH",
                                f"Step {step_num}: Split every numerator term into its own fraction over the monomial denominator.",
                            )
                        if not _has_unreduced_monomial_fraction(u_expr):
                            return GradingOutcome(
                                False,
                                "FORM_MISMATCH",
                                f"Step {step_num}: Show the split fractions first, then simplify on the final line.",
                            )
                else:
                    if task_id == "div_poly_leaving_positive_denom" and _RAW_NEGATIVE_EXPONENT_RE.search(u_val_str):
                        return GradingOutcome(
                            False,
                            "FORM_MISMATCH",
                            f"Step {step_num} (Final Answer): Leave all exponents positive (keep powers of x in the denominator).",
                        )
                    exp_ok, exp_msg = validate_ast_form(u_expr, RequiredASTForm.EXPANDED_POLYNOMIAL)
                    if not exp_ok:
                        return GradingOutcome(
                            False,
                            "FORM_MISMATCH",
                            f"Step {step_num} (Final Answer): {exp_msg}",
                        )
                    if _has_unreduced_monomial_fraction(u_expr):
                        return GradingOutcome(
                            False,
                            "FORM_MISMATCH",
                            f"Step {step_num} (Final Answer): Simplify each fraction completely by dividing coefficients and cancelling common variables.",
                        )

            if u_final_p.parsed_items == t_final_p.parsed_items:
                continue
            final_check = verify_symbolic_equivalence(
                user_exprs=u_final_p.parsed_items,
                target_exprs=t_final_p.parsed_items,
                required_form=RequiredASTForm.ANY_EQUIVALENT,
                timeout_ms=2000,
            )
            if not final_check.is_correct:
                return GradingOutcome(
                    False,
                    "VALUE_MISMATCH",
                    (
                        f"Step {step_num}: Check your algebraic simplification on this line."
                        if is_alg_multiline
                        else f"Step {step_num} (Final Answer): Check your final value for x."
                    ),
                )

    if len(user_steps) != effective_total_steps:
        if is_exp_frac_neg_exp and total_steps == 2:
            return GradingOutcome(
                False,
                "VALUE_MISMATCH",
                f"Expected 2 or 3 steps (one per line), got {len(user_steps)}.",
            )
        if is_alg_frac_factor_cancel:
            return GradingOutcome(
                False,
                "VALUE_MISMATCH",
                f"Expected {total_steps} to {total_steps + 2} steps (one per line), got {len(user_steps)}.",
            )
        return GradingOutcome(
            False,
            "VALUE_MISMATCH",
            f"Expected {total_steps} steps (one per line), got {len(user_steps)}.",
        )

    return GradingOutcome(True, "MATCH")


def grade_symbolic_exact(
    raw_input: str | Sequence[str],
    target_answers: Sequence[str],
    *,
    required_form: RequiredASTForm = RequiredASTForm.ANY_EQUIVALENT,
    rounding: dict[str, Any] | None = None,
    ui_input_type: str = "math_input",
    correct_option_id: str | None = None,
    mc_options: Sequence[Any] | None = None,
    part_grading_modes: Sequence[str] | None = None,
    task_id: str | None = None,
    seed_parameters: dict[str, Any] | None = None,
    statement_reason_spec: Any | None = None,
    fsm_state: str | None = None,
    attempt_mode: str | None = None,
    retry_working_spec: dict[str, Any] | None = None,
    accepted_setups: Sequence[Any] | None = None,
    accepted_reasons: Sequence[str] | None = None,
    allow_direct_final_answer: bool = False,
    node_id: str | None = None,
    assessment_modality: str | None = None,
    **_extra: Any,
) -> GradingOutcome:
    """Grade symbolic math equivalence (via ``sympy_pool``), multi-line steps, or MCQ choices."""
    _ = rounding, part_grading_modes
    if not target_answers:
        return GradingOutcome(False, "VALUE_MISMATCH", "No target answer configured.")

    if ui_input_type == "multi_line_steps":
        return grade_multi_line_steps(
            raw_input,
            target_answers,
            task_id=task_id,
            seed_parameters=seed_parameters,
            allow_direct_final_answer=allow_direct_final_answer,
            fsm_state=fsm_state,
            required_form=required_form,
            node_id=node_id,
            statement_reason_spec=statement_reason_spec,
            assessment_modality=assessment_modality,
        )

    if ui_input_type == "multi_part_inputs":
        if task_id in _QUAD_EQUATION_PART_ROLES:
            return _grade_quadratic_multipart(raw_input, target_answers, task_id=task_id)
        if task_id in _WORD_PROBLEM_MULTIPART_TASKS:
            return _grade_word_problem_multipart(
                raw_input,
                target_answers,
                task_id=task_id,
                allow_direct_final_answer=allow_direct_final_answer,
            )

    # Retry structured working steps for math_input geometry tasks when retry_working_spec is configured
    is_retry = (str(attempt_mode or "").strip().lower() == "retry") or (
        str(fsm_state or "").strip() in _GEOM_RETRY_FSM_STATES
    )
    eff_retry_spec = _resolve_retry_working_spec(
        retry_working_spec, statement_reason_spec, seed_parameters
    )
    if is_retry and eff_retry_spec is not None and ui_input_type == "math_input":
        expected_rows = [{"row_id": "r1", "statement": str(target_answers[0]), "reason": ""}]
        return _grade_geometry_retry_working(
            raw_input=raw_input,
            expected_rows=expected_rows,
            retry_spec=eff_retry_spec,
            statement_reason_spec=statement_reason_spec,
            seed_parameters=seed_parameters,
            accepted_setups=accepted_setups,
            accepted_reasons=accepted_reasons,
            force_angle_degree=is_geometry_angle_math_task(
                target_answers, task_id=task_id, seed_parameters=seed_parameters
            ),
        )

    # Single-select MCQ or conceptual/inequality label check
    if ui_input_type == "single_select_mcq":
        return _grade_single_select_mcq(
            raw_input,
            target_answers,
            correct_option_id=correct_option_id,
            mc_options=mc_options,
        )

    # Coordinate transformation mapping rule: "(x ; y) -> (expr_x ; expr_y)" (or RHS-only "(expr_x ; expr_y)")
    if len(target_answers) == 1 and is_transformation_mapping_rule_str(target_answers[0]):
        user_rule_str = raw_input if isinstance(raw_input, str) else "; ".join(raw_input)
        return _grade_transformation_mapping_rule(
            user_rule_str,
            target_answers[0],
            required_form=required_form,
        )

    if len(target_answers) == 1 and _is_plain_text_or_inequality_target(target_answers[0]):
        user_str = raw_input if isinstance(raw_input, str) else "; ".join(raw_input)
        user_clean = user_str.strip()
        scope_msg = detect_off_grade_caps_probe(user_clean)
        if scope_msg is not None:
            return GradingOutcome(False, "VALUE_MISMATCH", scope_msg)
        if re.search(r"\d+\.\d+", user_clean):
            return GradingOutcome(False, "FORMAT_INTERCEPT", _SA_DECIMAL_COMMA_HINT)
        if correct_option_id and user_clean.upper() == correct_option_id.upper():
            return GradingOutcome(True, "MATCH")
        norm_target = _normalize_text_choice(target_answers[0])
        norm_user = _normalize_text_choice(user_clean)
        if norm_user == norm_target:
            return GradingOutcome(True, "MATCH")
        if norm_target == "undefined":
            stripped_prefix = re.sub(r"^(?:m|gradient)\s*=\s*", "", norm_user).strip()
            if stripped_prefix == "undefined":
                return GradingOutcome(True, "MATCH")
        return GradingOutcome(
            False,
            "VALUE_MISMATCH",
            "That choice does not match the correct answer.",
        )

    user_str = raw_input if isinstance(raw_input, str) else "; ".join(raw_input)
    raw_user_for_deg = user_str
    require_deg = is_geometry_angle_math_task(
        target_answers, task_id=task_id, seed_parameters=seed_parameters
    )
    expected_arity = len(target_answers)
    effective_targets = [str(t) for t in target_answers]

    # Allow full arrow mapping rule "(x ; y) -> (expr_x ; expr_y)" and RHS-only "(expr_x ; expr_y)"
    # when target is a 2-element symbolic coordinate-rule pair (containing x or y), while keeping
    # numeric coordinate point targets like ['3', '-2'] strictly point-only.
    if expected_arity == 2 and is_symbolic_coordinate_rule_target(effective_targets):
        return _grade_transformation_mapping_rule(
            user_str,
            f"(x ; y) -> ({effective_targets[0]} ; {effective_targets[1]})",
            required_form=required_form,
        )

    # Single-equation symbolic targets (e.g., y = mx + c, horizontal y = c, vertical x = k)
    if expected_arity == 1 and "=" in effective_targets[0] and not require_deg:
        scope_msg = detect_off_grade_caps_probe(user_str)
        if scope_msg is not None:
            return GradingOutcome(False, "VALUE_MISMATCH", scope_msg)
        if re.search(r"\d+\.\d+", user_str):
            return GradingOutcome(False, "FORMAT_INTERCEPT", _SA_DECIMAL_COMMA_HINT)
        u_clean = _strip_math_decorations(user_str)
        u_parts = [p.strip() for p in u_clean.split("=")]
        if len(u_parts) != 2 or not u_parts[0] or not u_parts[1]:
            return GradingOutcome(
                False,
                "VALUE_MISMATCH",
                "Write the full equation with one '=' sign (for example, y = 2x - 3, y = 4, or x = -2).",
            )
        t_sides = _parse_equation_sides(effective_targets[0], allow_decimal_point=True)
        if t_sides is None:
            return GradingOutcome(False, "VALUE_MISMATCH", "Could not compare equation sides.")
        t_diff = sympy.simplify(t_sides[0] - t_sides[1])
        x_sym, y_sym = sympy.Symbol("x"), sympy.Symbol("y")
        is_linear_xy_target = (
            t_diff != 0
            and t_diff.free_symbols <= {x_sym, y_sym}
            and t_diff.is_polynomial(x_sym, y_sym)
            and sympy.Poly(t_diff, x_sym, y_sym).total_degree() == 1
        )
        u_lhs_raw, u_rhs_raw = u_parts[0], u_parts[1]
        if is_linear_xy_target:
            # In Grade 9 straight-line equations, learners routinely type "y = 1/2x + 1"
            # meaning "y = (1/2)*x + 1" (distinct from "1/(2x)" which retains parentheses).
            _lin_frac_re = re.compile(r"(?<![a-zA-Z0-9_)])(\d+)\s*/\s*(\d+)\s*([xy])\b")
            u_lhs_raw = _lin_frac_re.sub(r"(\1/\2)*\3", u_lhs_raw)
            u_rhs_raw = _lin_frac_re.sub(r"(\1/\2)*\3", u_rhs_raw)
        try:
            u_lhs_p = parse_sa_input(u_lhs_raw, expected_arity=1, allow_decimal_point=False)
            u_rhs_p = parse_sa_input(u_rhs_raw, expected_arity=1, allow_decimal_point=False)
        except ValueError as exc:
            return GradingOutcome(False, "VALUE_MISMATCH", str(exc))
        if u_lhs_p.is_format_intercept or u_rhs_p.is_format_intercept:
            return GradingOutcome(
                False,
                "FORMAT_INTERCEPT",
                u_lhs_p.format_hint_message or u_rhs_p.format_hint_message or _SA_DECIMAL_COMMA_HINT,
            )
        if not u_lhs_p.parsed_items or not u_rhs_p.parsed_items:
            return GradingOutcome(False, "VALUE_MISMATCH", "Could not compare equation sides.")
        u_diff = sympy.simplify(u_lhs_p.parsed_items[0] - u_rhs_p.parsed_items[0])
        if u_diff == 0 or t_diff == 0:
            return GradingOutcome(False, "VALUE_MISMATCH", "Check the variable and value in your equation.")
        if u_diff.free_symbols != t_diff.free_symbols:
            if t_diff.free_symbols in ({x_sym}, {y_sym}) and u_diff.free_symbols in ({x_sym}, {y_sym}):
                return GradingOutcome(
                    False,
                    "VALUE_MISMATCH",
                    "Check the variable in your equation: horizontal lines have the form y = c and vertical lines have the form x = k.",
                )
            return GradingOutcome(False, "VALUE_MISMATCH", "Check the variable and value in your equation.")
        ratio = sympy.simplify(u_diff / t_diff)
        if not ratio.free_symbols and ratio != 0:
            return GradingOutcome(True, "MATCH")
        # Targeted, spoiler-free diagnostics for y = mx + c slips (swapped m/c, sign error on m or c)
        if (
            is_linear_xy_target
            and t_diff.free_symbols == {x_sym, y_sym}
            and u_diff.is_polynomial(x_sym, y_sym)
            and sympy.Poly(u_diff, x_sym, y_sym).total_degree() == 1
        ):
            try:
                t_y_sol = sympy.solve(t_diff, y_sym)
                u_y_sol = sympy.solve(u_diff, y_sym)
                if len(t_y_sol) == 1 and len(u_y_sol) == 1:
                    t_poly = sympy.Poly(t_y_sol[0], x_sym)
                    u_poly = sympy.Poly(u_y_sol[0], x_sym)
                    t_m, t_c = t_poly.nth(1), t_poly.nth(0)
                    u_m, u_c = u_poly.nth(1), u_poly.nth(0)
                    if (
                        sympy.simplify(t_m - t_c) != 0
                        and sympy.simplify(u_m - t_c) == 0
                        and sympy.simplify(u_c - t_m) == 0
                    ):
                        return GradingOutcome(
                            False,
                            "VALUE_MISMATCH",
                            "Check which value is the gradient (m) and which is the y-intercept (c): in y = mx + c, the gradient multiplies x and the y-intercept is the constant term.",
                        )
                    if (
                        sympy.simplify(t_m) != 0
                        and sympy.simplify(u_m + t_m) == 0
                        and sympy.simplify(u_c - t_c) == 0
                    ):
                        return GradingOutcome(
                            False,
                            "VALUE_MISMATCH",
                            "Check the sign of your gradient (m): verify whether the line rises (positive) or falls (negative) from left to right.",
                        )
                    if (
                        sympy.simplify(t_c) != 0
                        and sympy.simplify(u_m - t_m) == 0
                        and sympy.simplify(u_c + t_c) == 0
                    ):
                        return GradingOutcome(
                            False,
                            "VALUE_MISMATCH",
                            "Check the sign of your y-intercept (c): recheck where the line crosses the y-axis or your substitution when solving for c.",
                        )
            except Exception:
                pass
        return GradingOutcome(False, "VALUE_MISMATCH", "Your equation does not match the line.")

    if expected_arity == 1 and "=" not in effective_targets[0]:
        u_stripped = re.sub(r"^\$+|\$+$", "", user_str.strip()).strip()
        m_geom = _GEOM_LEADING_LHS_EQ_RE.match(u_stripped) if require_deg else None
        if m_geom:
            user_str = m_geom.group(1).strip()
        else:
            m_geom_trail = _GEOM_TRAILING_RHS_EQ_RE.match(u_stripped) if require_deg else None
            if m_geom_trail:
                user_str = m_geom_trail.group(1).strip()
            else:
                m_lead = _LEADING_EQ_VAR_RE.match(u_stripped)
                if m_lead:
                    user_str = m_lead.group(1).strip()
                else:
                    m_trail = _TRAILING_EQ_VAR_RE.match(u_stripped)
                    if m_trail:
                        user_str = m_trail.group(1).strip()

    if require_deg:
        user_str = _GEOM_DEGREE_RE.sub("", re.sub(r"^\$+|\$+$", "", user_str.strip())).strip()
        effective_targets = [
            _GEOM_DEGREE_RE.sub("", re.sub(r"^\$+|\$+$", "", t.strip())).strip()
            for t in effective_targets
        ]

    if required_form == RequiredASTForm.SCIENTIFIC_NOTATION or task_id in _SCI_NOTATION_TASKS:
        user_str = normalize_scientific_input(user_str)

    scope_msg = detect_off_grade_caps_probe(user_str)
    if scope_msg is not None:
        return GradingOutcome(False, "VALUE_MISMATCH", scope_msg)

    # Strictly enforce SA decimal comma before structural guards
    try:
        user_parse = parse_sa_input(
            user_str, expected_arity=expected_arity, allow_decimal_point=False
        )
    except ValueError as exc:
        return GradingOutcome(False, "VALUE_MISMATCH", str(exc))

    if user_parse.is_format_intercept:
        return GradingOutcome(
            False,
            "FORMAT_INTERCEPT",
            user_parse.format_hint_message or _SA_DECIMAL_COMMA_HINT,
        )

    # Run structural raw-input guards BEFORE SymPy equivalence
    guard_err = validate_raw_symbolic_guards(
        user_str,
        required_form=required_form,
        task_id=task_id,
        parsed_exprs=user_parse.parsed_items,
    )
    if guard_err is not None:
        return guard_err

    try:
        target_parse = parse_sa_input(
            "; ".join(effective_targets), expected_arity=expected_arity, allow_decimal_point=True
        )
    except ValueError as exc:
        return GradingOutcome(False, "VALUE_MISMATCH", f"Invalid canonical target: {exc}")

    outcome = verify_symbolic_equivalence(
        user_exprs=user_parse.parsed_items or (),
        target_exprs=target_parse.parsed_items or (),
        required_form=required_form,
    )
    if (
        not outcome.is_correct
        and expected_arity == 2
        and user_parse.parsed_items
        and target_parse.parsed_items
        and len(user_parse.parsed_items) == 2
        and len(target_parse.parsed_items) == 2
    ):
        u0, u1 = user_parse.parsed_items
        t0, t1 = target_parse.parsed_items
        try:
            if (
                sympy.simplify(t0 - t1) != 0
                and sympy.simplify(u0 - t1) == 0
                and sympy.simplify(u1 - t0) == 0
            ):
                return GradingOutcome(
                    False,
                    "VALUE_MISMATCH",
                    "Check the order of your coordinates: always write the horizontal x-value first and the vertical y-value second in (x ; y) form.",
                )
        except Exception:
            pass
    if outcome.is_correct and require_deg and not _has_degree_symbol(raw_user_for_deg):
        return _missing_degree_outcome(str(target_answers[0]))
    return outcome


def grade_numeric_rounded(
    raw_input: str | Sequence[str],
    target_answers: Sequence[str],
    *,
    required_form: RequiredASTForm = RequiredASTForm.ANY_EQUIVALENT,
    rounding: dict[str, Any] | None = None,
    ui_input_type: str = "math_input",
    correct_option_id: str | None = None,
    part_grading_modes: Sequence[str] | None = None,
    task_id: str | None = None,
    seed_parameters: dict[str, Any] | None = None,
    statement_reason_spec: Any | None = None,
    fsm_state: str | None = None,
    attempt_mode: str | None = None,
    retry_working_spec: dict[str, Any] | None = None,
    accepted_setups: Sequence[Any] | None = None,
    accepted_reasons: Sequence[str] | None = None,
    **_extra: Any,
) -> GradingOutcome:
    """Grade one or more South African numeric values within configured rounding tolerance."""
    _ = correct_option_id, part_grading_modes
    is_retry = (str(attempt_mode or "").strip().lower() == "retry") or (
        str(fsm_state or "").strip() in _GEOM_RETRY_FSM_STATES
    )
    eff_retry_spec = _resolve_retry_working_spec(
        retry_working_spec, statement_reason_spec, seed_parameters
    )
    if is_retry and eff_retry_spec is not None and ui_input_type == "math_input":
        expected_rows = [{"row_id": "r1", "statement": str(target_answers[0]), "reason": ""}]
        return _grade_geometry_retry_working(
            raw_input=raw_input,
            expected_rows=expected_rows,
            retry_spec=eff_retry_spec,
            statement_reason_spec=statement_reason_spec,
            seed_parameters=seed_parameters,
            accepted_setups=accepted_setups,
            accepted_reasons=accepted_reasons,
            rounding=rounding,
            force_angle_degree=is_geometry_angle_math_task(
                target_answers, task_id=task_id, seed_parameters=seed_parameters
            ),
        )
    tol = float((rounding or {}).get("tolerance", 0.01)) + 1e-9
    parts = _split_multi_part(raw_input, len(target_answers))
    if len(parts) != len(target_answers):
        return GradingOutcome(
            False,
            "FORMAT_INTERCEPT",
            f"Expected {len(target_answers)} value(s) separated by a semicolon (;), got {len(parts)}.",
        )
    require_plain_standard = (
        required_form == RequiredASTForm.STANDARD_DECIMAL_OR_INT
        or task_id in _STD_NOTATION_TASKS
    )
    for u_part, t_part in zip(parts, target_answers, strict=True):
        if require_plain_standard and re.search(r"(\^|\*\*|\\times|\\cdot|[×*])", u_part):
            return GradingOutcome(
                False,
                "FORM_MISMATCH",
                "Write your answer as an ordinary number in standard notation, not in scientific notation.",
            )
        u_val, err = _parse_sa_numeric_scalar(
            u_part, allow_currency_prefix=False, allow_decimal_point=False
        )
        if err is not None:
            return err
        t_val, t_err = _parse_sa_numeric_scalar(
            t_part, allow_currency_prefix=False, allow_decimal_point=True
        )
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
    **_extra: Any,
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
        u_val, err = _parse_sa_numeric_scalar(
            u_part, allow_currency_prefix=True, allow_decimal_point=False
        )
        if err is not None:
            return err
        t_val, t_err = _parse_sa_numeric_scalar(
            t_part, allow_currency_prefix=True, allow_decimal_point=True
        )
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
    **_extra: Any,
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
    mc_options: Sequence[Any] | None = None,
    part_grading_modes: Sequence[str] | None = None,
    **_extra: Any,
) -> GradingOutcome:
    """Grade multi-select number-system classification chips or single-select MCQ choices."""
    _ = required_form, rounding, part_grading_modes
    if ui_input_type == "single_select_mcq":
        return _grade_single_select_mcq(
            raw_input,
            target_answers,
            correct_option_id=correct_option_id,
            mc_options=mc_options,
        )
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
    **_extra: Any,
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


_GEOM_SINGLE_PIPE_RE = re.compile(r"(?<!\|)\|(?!\|)")
_GEOM_DEGREE_RE = re.compile(r"(?:\^\s*\{\s*\\circ\s*\}|\^\s*\\circ|\\circ\b|\\degree\b|°)")
_GEOM_TRAILING_LENGTH_UNIT_RE = re.compile(
    r"(?<=[0-9)])(?:\s*\\text\{\s*(?:mm|cm|km|m)\s*\}|\s*(?:mm|cm|km)|\s+m)\s*$",
    flags=re.IGNORECASE,
)
_GEOM_UNICODE_SQRT_NUM_RE = re.compile(r"√\s*(\d+(?:[.,]\d+)?)")
_GEOM_BARE_NUMERIC_RE = re.compile(r"^[+-]?\d+(?:\s+\d{3})*(?:[.,]\d+)?$")
_GEOM_THEREFORE_RE = re.compile(r"^\s*(?:\\therefore|∴)\s*")
_GEOM_FRAC_RE = re.compile(
    r"\\d?frac\{([^{}]+(?:\{[^{}]*\}[^{}]*)*)\}\{([^{}]+(?:\{[^{}]*\}[^{}]*)*)\}"
)


def _normalise_row_dict(item: dict[str, Any], default_idx: int) -> dict[str, str]:
    row_id = str(item.get("row_id") or f"r{default_idx}").strip()
    statement = "" if item.get("statement") is None else str(item.get("statement")).strip()
    reason = "" if item.get("reason") is None else str(item.get("reason")).strip()
    return {"row_id": row_id, "statement": statement, "reason": reason}


def _split_statement_reason_pipe_line(line: str, default_idx: int) -> dict[str, str]:
    parts = _GEOM_SINGLE_PIPE_RE.split(line, maxsplit=1)
    if len(parts) == 2:
        return {
            "row_id": f"r{default_idx}",
            "statement": parts[0].strip(),
            "reason": parts[1].strip(),
        }
    return {
        "row_id": f"r{default_idx}",
        "statement": line.strip(),
        "reason": "",
    }


def parse_statement_reason_rows(
    payload: str | Sequence[Any],
) -> list[dict[str, str]] | None:
    """Parse JSON or ``'statement | reason'`` payloads into normalised row dicts.

    Returns ``None`` on malformed JSON payloads so callers can emit ``FORMAT_INTERCEPT``.
    """
    if isinstance(payload, str):
        cleaned = payload.strip()
        if not cleaned:
            return []
        if cleaned.startswith(("[", "{")):
            try:
                parsed = json.loads(cleaned)
            except json.JSONDecodeError:
                return None
            if isinstance(parsed, dict):
                return [_normalise_row_dict(parsed, 1)]
            if isinstance(parsed, list):
                rows: list[dict[str, str]] = []
                for idx, entry in enumerate(parsed, start=1):
                    if isinstance(entry, dict):
                        rows.append(_normalise_row_dict(entry, idx))
                    elif isinstance(entry, str):
                        rows.append(_split_statement_reason_pipe_line(entry, idx))
                    else:
                        return None
                return rows
            return None
        lines = [ln.strip() for ln in cleaned.splitlines() if ln.strip()]
        if len(lines) > 1:
            return [
                _split_statement_reason_pipe_line(ln, idx)
                for idx, ln in enumerate(lines, start=1)
            ]
        return [_split_statement_reason_pipe_line(cleaned, 1)]

    items = list(payload)
    if not items:
        return []
    if len(items) == 1 and isinstance(items[0], str):
        return parse_statement_reason_rows(items[0])

    out: list[dict[str, str]] = []
    for idx, entry in enumerate(items, start=1):
        if isinstance(entry, dict):
            out.append(_normalise_row_dict(entry, idx))
        elif isinstance(entry, str):
            stripped = entry.strip()
            if stripped.startswith("{"):
                try:
                    obj = json.loads(stripped)
                except json.JSONDecodeError:
                    return None
                if not isinstance(obj, dict):
                    return None
                out.append(_normalise_row_dict(obj, idx))
            else:
                out.append(_split_statement_reason_pipe_line(stripped, idx))
        else:
            return None
    return out


def _clean_geometry_statement_math(raw: str) -> str:
    """Strip outer ``$``, optional degree symbols, trailing length units, and LaTeX wrappers."""
    s = raw.strip()
    s = re.sub(r"^\$+|\$+$", "", s).strip()
    s = _GEOM_THEREFORE_RE.sub("", s).strip()
    s = _GEOM_DEGREE_RE.sub("", s)
    s = _GEOM_TRAILING_LENGTH_UNIT_RE.sub("", s)
    s = s.replace("{,}", ",")
    s = s.replace("²", "^2").replace("³", "^3")
    s = s.replace("×", "*").replace("÷", "/").replace(r"\div", "/")
    s = s.replace("−", "-").replace("–", "-")
    s = s.replace("√(", "sqrt(")
    s = _GEOM_UNICODE_SQRT_NUM_RE.sub(r"sqrt(\1)", s)
    s = s.replace(r"\left(", "(").replace(r"\right)", ")")
    s = s.replace(r"\left", "").replace(r"\right", "")
    for _ in range(6):
        if not _GEOM_FRAC_RE.search(s):
            break
        s = _GEOM_FRAC_RE.sub(r"((\1)/(\2))", s)
    s = s.replace(r"\times", "*").replace(r"\cdot", "*")
    s = re.sub(r"\s+", " ", s).strip()
    return s


def _normalise_geometry_statement_text(raw: str) -> str:
    """Normalise symbolic geometry statements (e.g. ``△ABC ≡ △DEF``, ``AB = CD``) for fallback matching."""
    s = _clean_geometry_statement_math(raw)
    s = re.sub(r"\\(?:triangle|Delta)(?![a-zA-Z])", "△", s)
    s = re.sub(r"\\equiv(?![a-zA-Z])", "≡", s)
    s = re.sub(r"(?:\\mid\s*){3}|∣\s*∣\s*∣|\|\s*\|\s*\|", "|||", s)
    s = re.sub(r"\\(?:measured)?angle(?![a-zA-Z])", "∠", s)
    s = re.sub(r"\\perp(?![a-zA-Z])", "⊥", s)
    s = re.sub(r"\\parallel(?![a-zA-Z])|∥", "//", s)
    s = re.sub(r"\s*=\s*", " = ", s)
    s = re.sub(r"\s+", " ", s).strip()
    return s


_GEOM_CONG_SIM_RE = re.compile(
    r"^\s*△?\s*([A-Z])\s*([A-Z])\s*([A-Z])\s*(≡|\|\|\|)\s*△?\s*([A-Z])\s*([A-Z])\s*([A-Z])\s*$"
)
_GEOM_ANGLE3_PREFIX_RE = re.compile(
    r"^(?:∠|\\(?:measured)?angle|\\(?:wide)?hat)\s*\{?\s*([A-Z])\s*([A-Z])\s*([A-Z])\s*\}?$"
)
_GEOM_ANGLE3_MIDHAT_RE = re.compile(
    r"^([A-Z])\s*\\(?:wide)?hat\{\s*([A-Z])\s*\}\s*([A-Z])$"
)
_GEOM_ANGLE3_UNICODE_HAT_RE = re.compile(r"^([A-Z])\s*([A-Z])\u0302\s*([A-Z])$")
_GEOM_ANGLE_SUB_PREFIX_RE = re.compile(
    r"^(?:∠|\\(?:measured)?angle)\s*([A-Z])\s*_\s*\{?\s*([0-9]+)\s*\}?$"
)
_GEOM_ANGLE_SUB_HAT_RE = re.compile(
    r"^\\(?:wide)?hat\{\s*([A-Z])\s*\}\s*_\s*\{?\s*([0-9]+)\s*\}?$"
)
_GEOM_ANGLE_SUB_BARE_RE = re.compile(r"^([A-Z])\u0302?\s*_\s*\{?\s*([0-9]+)\s*\}?$")
_GEOM_ANGLE1_PREFIX_RE = re.compile(r"^(?:∠|\\(?:measured)?angle)\s*([A-Z])$")
_GEOM_ANGLE1_HAT_RE = re.compile(r"^\\(?:wide)?hat\{\s*([A-Z])\s*\}$")
_GEOM_ANGLE1_UNICODE_HAT_RE = re.compile(r"^([A-Z])\u0302$")
_GEOM_SEGMENT_RE = re.compile(r"^([A-Z])([A-Z])$")
_GEOM_PURE_NUMBER_RE = re.compile(r"^-?\d+(?:[.,]\d+)?$")


def _strip_balanced_outer_parens(text: str) -> str:
    """Strip matching outer parentheses when the opening '(' pairs with the closing ')'."""
    s = text.strip()
    while len(s) >= 2 and s[0] == "(" and s[-1] == ")":
        depth = 0
        wraps_all = True
        for idx, ch in enumerate(s):
            if ch == "(":
                depth += 1
            elif ch == ")":
                depth -= 1
                if depth == 0 and idx < len(s) - 1:
                    wraps_all = False
                    break
        if wraps_all and depth == 0:
            s = s[1:-1].strip()
        else:
            break
    return s


def _split_top_level_slash(text: str) -> tuple[str, str] | None:
    """Split a ratio expression on a single top-level '/' outside parentheses/braces."""
    paren_depth = 0
    brace_depth = 0
    slash_positions: list[int] = []
    for idx, ch in enumerate(text):
        if ch == "(":
            paren_depth += 1
        elif ch == ")":
            paren_depth -= 1
        elif ch == "{":
            brace_depth += 1
        elif ch == "}":
            brace_depth -= 1
        elif ch == "/" and paren_depth == 0 and brace_depth == 0:
            slash_positions.append(idx)
    if len(slash_positions) != 1:
        return None
    pos = slash_positions[0]
    left = text[:pos].strip()
    right = text[pos + 1 :].strip()
    if not left or not right:
        return None
    return left, right


def _canonical_segment_key(raw: str) -> str | None:
    """Return endpoint-order-invariant canonical key for a 2-vertex segment (e.g. ``'BA'`` -> ``'AB'``)."""
    s = _strip_balanced_outer_parens(raw)
    s = re.sub(r"^\\(?:overline|text)\{\s*([A-Z]{2})\s*\}$", r"\1", s)
    s = s.strip()
    m = _GEOM_SEGMENT_RE.fullmatch(s)
    if m is None or m.group(1) == m.group(2):
        return None
    return "".join(sorted((m.group(1), m.group(2))))


def _canonical_geom_atom(raw: str) -> tuple[str, Any] | None:
    """Canonicalise a single geometric entity (3-letter/1-letter/subscripted angle, segment, or number)."""
    s = _strip_balanced_outer_parens(raw)
    if not s:
        return None

    for pat in (_GEOM_ANGLE3_PREFIX_RE, _GEOM_ANGLE3_MIDHAT_RE, _GEOM_ANGLE3_UNICODE_HAT_RE):
        m = pat.fullmatch(s)
        if m is not None:
            e1, v, e2 = m.group(1), m.group(2), m.group(3)
            if e1 != e2 and v != e1 and v != e2:
                return ("angle3", f"{min(e1, e2)}{v}{max(e1, e2)}")
            return None

    for pat in (_GEOM_ANGLE_SUB_PREFIX_RE, _GEOM_ANGLE_SUB_HAT_RE, _GEOM_ANGLE_SUB_BARE_RE):
        m = pat.fullmatch(s)
        if m is not None:
            return ("angle_sub", f"{m.group(1)}_{m.group(2)}")

    for pat in (_GEOM_ANGLE1_PREFIX_RE, _GEOM_ANGLE1_HAT_RE, _GEOM_ANGLE1_UNICODE_HAT_RE):
        m = pat.fullmatch(s)
        if m is not None:
            return ("angle1", m.group(1))

    seg_key = _canonical_segment_key(s)
    if seg_key is not None:
        return ("segment", seg_key)

    if _GEOM_PURE_NUMBER_RE.fullmatch(s):
        if _DECIMAL_POINT_RE.search(s) or re.search(r"(?:^|[-+])\.\d+", s):
            return None
        try:
            return ("number", sympy.Rational(s.replace(",", ".")))
        except (ValueError, TypeError):
            return None

    return None


def _parse_segment_ratio(raw: str) -> tuple[str, str] | None:
    """Parse a segment ratio like ``AB/DE`` or ``((BA)/(ED))`` into ``('AB', 'DE')``."""
    s = _strip_balanced_outer_parens(raw)
    parts = _split_top_level_slash(s)
    if parts is None:
        return None
    num_k = _canonical_segment_key(parts[0])
    den_k = _canonical_segment_key(parts[1])
    if num_k is not None and den_k is not None:
        return (num_k, den_k)
    return None


def _parse_pure_numeric_expr(
    raw: str,
    *,
    allow_decimal_point: bool = False,
) -> sympy.Expr | None:
    """Parse a purely numeric expression (with no alphabetic symbols) into a simplified SymPy scalar."""
    s = _strip_balanced_outer_parens(raw)
    if not s or re.search(r"[A-Za-z]", s):
        return None
    if not allow_decimal_point and (
        _DECIMAL_POINT_RE.search(s) or re.search(r"(?:^|[-+])\.\d+", s)
    ):
        return None
    try:
        parsed = parse_sa_input(s, expected_arity=1, allow_decimal_point=allow_decimal_point)
        if parsed.is_format_intercept:
            return None
        if parsed.parsed_items and not parsed.parsed_items[0].free_symbols:
            return sympy.simplify(parsed.parsed_items[0])
    except (ValueError, TypeError):
        return None
    return None


def _parse_congruence_or_similarity(raw: str) -> tuple[str, str, str] | None:
    """Parse a congruence (``≡``) or similarity (``|||``) triangle statement into ``(tri1, op, tri2)``."""
    s = _normalise_geometry_statement_text(raw)
    s = re.sub(r"\\text\{\s*([A-Z]{3})\s*\}", r"\1", s)
    m = _GEOM_CONG_SIM_RE.fullmatch(s)
    if m is None:
        return None
    tri1 = f"{m.group(1)}{m.group(2)}{m.group(3)}"
    op = m.group(4)
    tri2 = f"{m.group(5)}{m.group(6)}{m.group(7)}"
    if len(set(tri1)) != 3 or len(set(tri2)) != 3:
        return None
    return tri1, op, tri2


def _is_pure_geometric_relation(raw: str) -> bool:
    """Return True when ``raw`` is a pure geometric congruence, similarity, ratio, or entity equality."""
    if _parse_congruence_or_similarity(raw) is not None:
        return True
    cleaned = _clean_geometry_statement_math(raw)
    if "=" not in cleaned:
        return False
    parts = [p.strip() for p in cleaned.split("=")]
    if len(parts) < 2 or not all(parts):
        return False
    if all(_parse_segment_ratio(p) is not None for p in parts):
        return True
    atoms = [_canonical_geom_atom(p) for p in parts]
    if all(a is not None for a in atoms):
        non_num_count = sum(1 for a in atoms if a is not None and a[0] != "number")
        if non_num_count >= 2:
            return True
    return False


def _geometry_statements_equivalent(submitted: str, expected: str) -> bool:
    """Verify geometric symmetry and strict vertex-order correspondence for Euclidean statements.

    Handles:
    - Triangle congruence (``≡`` / ``\\equiv``) and similarity (``|||`` / ``\\mid\\mid\\mid``)
      with exact 1-to-1 corresponding vertex-order bijection and triangle-side swap while
      rejecting broken vertex correspondence.
    - Segment and angle equalities (``AB = DE`` <-> ``BA = ED`` <-> ``DE = AB``,
      ``∠ABC = ∠DEF`` <-> ``∠CBA = ∠FED``, ``\\hat{B}`` <-> ``∠B``,
      ``\\hat{C}_1`` / ``∠C_1`` / ``C_1`` <-> ``∠C_1``, and chained right-angle equalities).
    - Proportional side ratio equalities (``AB/DE = BC/EF`` <-> ``BA/ED = CB/FE`` <->
      ``BC/EF = AB/DE`` <-> simultaneous inversion ``DE/AB = EF/BC``) while rejecting
      mismatched inversions (``AB/DE = EF/BC``).
    """
    if not submitted.strip() or not expected.strip():
        return False

    # 1. Congruence (≡) and Similarity (|||) with strict vertex-order bijection.
    sub_cs = _parse_congruence_or_similarity(submitted)
    exp_cs = _parse_congruence_or_similarity(expected)
    if sub_cs is not None or exp_cs is not None:
        if sub_cs is None or exp_cs is None:
            return False
        t1, op_sub, t2 = sub_cs
        e1, op_exp, e2 = exp_cs
        if op_sub != op_exp:
            return False
        sub_map = frozenset(zip(t1, t2, strict=True))
        exp_fwd = frozenset(zip(e1, e2, strict=True))
        exp_rev = frozenset(zip(e2, e1, strict=True))
        return sub_map == exp_fwd or sub_map == exp_rev

    u_clean = _clean_geometry_statement_math(submitted)
    t_clean = _clean_geometry_statement_math(expected)
    if "=" not in u_clean or "=" not in t_clean:
        return False

    u_parts = [p.strip() for p in u_clean.split("=")]
    t_parts = [p.strip() for p in t_clean.split("=")]
    if len(u_parts) < 2 or len(t_parts) < 2 or not all(u_parts) or not all(t_parts):
        return False

    # 2. Pure proportional side ratios (e.g. AB/DE = BC/EF or AB/DE = BC/EF = AC/DF).
    u_ratios = [_parse_segment_ratio(p) for p in u_parts]
    t_ratios = [_parse_segment_ratio(p) for p in t_parts]
    if all(r is not None for r in u_ratios) and all(r is not None for r in t_ratios):
        if len(u_ratios) != len(t_ratios):
            return False
        u_rlist = [r for r in u_ratios if r is not None]
        t_rlist = [r for r in t_ratios if r is not None]
        t_inv = [(den, num) for (num, den) in t_rlist]
        return Counter(u_rlist) == Counter(t_rlist) or Counter(u_rlist) == Counter(t_inv)

    # 3. Segment ratio equal to numeric value(s) (e.g. AB/DE = 2 or BA/ED = 6/3).
    u_seg_r: list[tuple[str, str]] = []
    u_num_v: list[sympy.Expr] = []
    u_mixed_ok = True
    for p, r in zip(u_parts, u_ratios, strict=True):
        if r is not None:
            u_seg_r.append(r)
        else:
            nv = _parse_pure_numeric_expr(p)
            if nv is None:
                u_mixed_ok = False
                break
            u_num_v.append(nv)

    t_seg_r: list[tuple[str, str]] = []
    t_num_v: list[sympy.Expr] = []
    t_mixed_ok = True
    for p, r in zip(t_parts, t_ratios, strict=True):
        if r is not None:
            t_seg_r.append(r)
        else:
            nv = _parse_pure_numeric_expr(p)
            if nv is None:
                t_mixed_ok = False
                break
            t_num_v.append(nv)

    if u_mixed_ok and t_mixed_ok and u_seg_r and u_num_v and t_seg_r and t_num_v:
        if Counter(u_seg_r) == Counter(t_seg_r):
            ref_val = t_num_v[0]
            if all(sympy.simplify(v - ref_val) == 0 for v in (*t_num_v, *u_num_v)):
                return True
        return False

    # 4. Segment & angle equalities (order-invariant LHS/RHS, segment reversal, angle reversal/subscripts).
    if len(u_parts) == len(t_parts):
        u_atoms = [_canonical_geom_atom(p) for p in u_parts]
        t_atoms = [_canonical_geom_atom(p) for p in t_parts]
        if all(a is not None for a in u_atoms) and all(a is not None for a in t_atoms):
            u_has_geom = any(a is not None and a[0] != "number" for a in u_atoms)
            t_has_geom = any(a is not None and a[0] != "number" for a in t_atoms)
            if u_has_geom and t_has_geom:
                return Counter(u_atoms) == Counter(t_atoms)

    return False


def _has_degree_symbol(raw: str) -> bool:
    """Return True when ``raw`` contains an explicit degree symbol (``°``, ``^\\circ``, ``\\degree``)."""
    return bool(_GEOM_DEGREE_RE.search(raw or ""))


def _degree_example_hint(expected_stmt: str) -> str:
    """Extract a concise degree-formatted example (e.g. ``'20°'``) from an expected statement."""
    cleaned = _clean_geometry_statement_math(expected_stmt)
    if "=" in cleaned:
        cleaned = cleaned.split("=")[-1].strip()
    if cleaned and re.fullmatch(r"-?\d+(?:[.,]\d+)?", cleaned):
        return f"{cleaned}°"
    return "20°"


def _missing_degree_outcome(expected_stmt: str, *, prefix: str = "") -> GradingOutcome:
    """Return the canonical SA CAPS ``MISSING_DEGREE_SYMBOL`` grading outcome."""
    hint = _degree_example_hint(expected_stmt)
    return GradingOutcome(
        False,
        "MISSING_DEGREE_SYMBOL",
        f"{prefix}Almost there — include the degree symbol (°) on angle answers, e.g. {hint}.",
    )


def is_geometry_angle_math_task(
    target_answers: Sequence[str],
    *,
    task_id: str | None = None,
    seed_parameters: dict[str, Any] | None = None,
) -> bool:
    """Return True when a ``math_input`` geometry task expects an angle answer in degrees."""
    if isinstance(seed_parameters, dict):
        if seed_parameters.get("require_degree_symbol") is True:
            return True
        if seed_parameters.get("require_degree_symbol") is False:
            return False
        raw_unit = str(seed_parameters.get("answer_unit") or "").strip().lower()
        if raw_unit in {"°", "deg", "degree", "degrees"}:
            return True
        if raw_unit in {"cm", "mm", "m", "km", "sides"}:
            return False
    if any(_GEOM_TRAILING_LENGTH_UNIT_RE.search(str(t)) for t in target_answers):
        return False
    if any(_GEOM_DEGREE_RE.search(str(t)) for t in target_answers):
        return True
    return bool(task_id and task_id in _GEOMETRY_ANGLE_MATH_TASKS)


def _normalise_geom_lhs_symbol(raw_lhs: str) -> str:
    atom = _canonical_geom_atom(raw_lhs)
    if atom is not None and atom[0] != "number":
        return f"{atom[0]}:{atom[1]}"
    s = raw_lhs.strip()
    s = re.sub(r"\\(?:measured)?angle\s*", "∠", s)
    s = re.sub(r"\\(?:wide)?hat\{([A-Za-z])\}", r"∠\1", s)
    s = re.sub(r"\s+", "", s)
    return s.lower()


def _is_simple_geom_assignment(stmt: str) -> bool:
    """Return True when ``stmt`` is a single target assignment like ``x = 20°`` or ``∠A = 66°``."""
    return bool(_GEOM_LEADING_LHS_EQ_RE.match(stmt.strip()))


def _is_geometric_setup_equation(stmt: str) -> bool:
    """Return True when ``stmt`` is an algebraic/geometric equation (not a bare ``x = 20°`` value)."""
    cleaned = _clean_geometry_statement_math(stmt)
    return ("=" in cleaned) and not _is_simple_geom_assignment(cleaned)


def _grade_geometry_statement(
    submitted: str,
    expected: str,
) -> tuple[bool, GradingOutcome | None]:
    """Grade one geometry statement value/expression/equation independently of its CAPS reason."""
    if not submitted.strip():
        return False, None

    u_clean = _clean_geometry_statement_math(submitted)
    t_clean = _clean_geometry_statement_math(expected)
    if not u_clean or not t_clean:
        return False, None

    if _DECIMAL_POINT_RE.search(u_clean) or re.search(r"(?:^|[-+])\.\d+", u_clean):
        return False, GradingOutcome(
            False,
            "FORMAT_INTERCEPT",
            _SA_DECIMAL_COMMA_HINT,
        )

    if _normalise_geometry_statement_text(u_clean) == _normalise_geometry_statement_text(t_clean):
        return True, None

    if _geometry_statements_equivalent(submitted, expected):
        return True, None
    if _is_pure_geometric_relation(expected):
        return False, None

    if "=" in u_clean and "=" in t_clean:
        # Handle angle/segment assignment pairs like '\hat{A} = 66°' vs '∠A = 66°' or '66° = ∠A'
        u_m_lead = _GEOM_LEADING_LHS_EQ_RE.match(u_clean)
        u_m_trail = _GEOM_TRAILING_RHS_EQ_RE.match(u_clean) if not u_m_lead else None
        t_m_lead = _GEOM_LEADING_LHS_EQ_RE.match(t_clean)
        t_m_trail = _GEOM_TRAILING_RHS_EQ_RE.match(t_clean) if not t_m_lead else None
        if (u_m_lead or u_m_trail) and (t_m_lead or t_m_trail):
            u_sym_raw, u_val_raw = (
                (u_clean.split("=", 1)[0], u_m_lead.group(1))
                if u_m_lead
                else (u_clean.rsplit("=", 1)[1], u_m_trail.group(1))  # type: ignore[union-attr]
            )
            t_sym_raw, t_val_raw = (
                (t_clean.split("=", 1)[0], t_m_lead.group(1))
                if t_m_lead
                else (t_clean.rsplit("=", 1)[1], t_m_trail.group(1))  # type: ignore[union-attr]
            )
            if _normalise_geom_lhs_symbol(u_sym_raw) == _normalise_geom_lhs_symbol(t_sym_raw):
                return _grade_geometry_statement(u_val_raw, t_val_raw)

        u_sides = [part.strip() for part in u_clean.split("=")]
        t_sides = [part.strip() for part in t_clean.split("=")]
        if len(u_sides) == 2 and len(t_sides) == 2 and all(u_sides) and all(t_sides):
            try:
                u_lhs_p = parse_sa_input(u_sides[0], expected_arity=1, allow_decimal_point=False)
                u_rhs_p = parse_sa_input(u_sides[1], expected_arity=1, allow_decimal_point=False)
                if u_lhs_p.is_format_intercept:
                    return False, GradingOutcome(
                        False,
                        "FORMAT_INTERCEPT",
                        u_lhs_p.format_hint_message or _SA_DECIMAL_COMMA_HINT,
                    )
                if u_rhs_p.is_format_intercept:
                    return False, GradingOutcome(
                        False,
                        "FORMAT_INTERCEPT",
                        u_rhs_p.format_hint_message or _SA_DECIMAL_COMMA_HINT,
                    )
                t_lhs_p = parse_sa_input(t_sides[0], expected_arity=1, allow_decimal_point=True)
                t_rhs_p = parse_sa_input(t_sides[1], expected_arity=1, allow_decimal_point=True)
                if (
                    u_lhs_p.parsed_items
                    and u_rhs_p.parsed_items
                    and t_lhs_p.parsed_items
                    and t_rhs_p.parsed_items
                ):
                    u_diff = u_lhs_p.parsed_items[0] - u_rhs_p.parsed_items[0]
                    t_diff = t_lhs_p.parsed_items[0] - t_rhs_p.parsed_items[0]
                    eq_same = verify_symbolic_equivalence(
                        user_exprs=(u_diff,),
                        target_exprs=(t_diff,),
                        required_form=RequiredASTForm.ANY_EQUIVALENT,
                    )
                    if eq_same.is_correct:
                        return True, None
                    eq_flip = verify_symbolic_equivalence(
                        user_exprs=(u_diff,),
                        target_exprs=(-t_diff,),
                        required_form=RequiredASTForm.ANY_EQUIVALENT,
                    )
                    if eq_flip.is_correct:
                        return True, None
            except ValueError:
                pass
        return False, None

    u_expr_str = u_clean
    t_expr_str = t_clean
    if "=" in u_expr_str and "=" not in t_expr_str:
        m_geom = _GEOM_LEADING_LHS_EQ_RE.match(u_expr_str)
        if m_geom:
            u_expr_str = m_geom.group(1).strip()
        else:
            m_geom_trail = _GEOM_TRAILING_RHS_EQ_RE.match(u_expr_str)
            if m_geom_trail:
                u_expr_str = m_geom_trail.group(1).strip()
            else:
                m_lead = _LEADING_EQ_VAR_RE.match(u_expr_str)
                if m_lead:
                    u_expr_str = m_lead.group(1).strip()
                else:
                    m_trail = _TRAILING_EQ_VAR_RE.match(u_expr_str)
                    if m_trail:
                        u_expr_str = m_trail.group(1).strip()
    elif "=" in t_expr_str and "=" not in u_expr_str:
        m_geom = _GEOM_LEADING_LHS_EQ_RE.match(t_expr_str)
        if m_geom:
            t_expr_str = m_geom.group(1).strip()
        else:
            m_geom_trail = _GEOM_TRAILING_RHS_EQ_RE.match(t_expr_str)
            if m_geom_trail:
                t_expr_str = m_geom_trail.group(1).strip()
            else:
                m_lead = _LEADING_EQ_VAR_RE.match(t_expr_str)
                if m_lead:
                    t_expr_str = m_lead.group(1).strip()

    try:
        u_parse = parse_sa_input(u_expr_str, expected_arity=1, allow_decimal_point=False)
        if u_parse.is_format_intercept:
            return False, GradingOutcome(
                False,
                "FORMAT_INTERCEPT",
                u_parse.format_hint_message or _SA_DECIMAL_COMMA_HINT,
            )
        t_parse = parse_sa_input(t_expr_str, expected_arity=1, allow_decimal_point=True)
        if u_parse.parsed_items and t_parse.parsed_items:
            outcome = verify_symbolic_equivalence(
                user_exprs=u_parse.parsed_items,
                target_exprs=t_parse.parsed_items,
                required_form=RequiredASTForm.ANY_EQUIVALENT,
            )
            if outcome.is_correct:
                return True, None
    except ValueError:
        if _is_plain_text_or_inequality_target(t_expr_str):
            if _normalize_text_choice(u_expr_str) == _normalize_text_choice(t_expr_str):
                return True, None

    return False, None


def _get_row_spec(
    row_id: str,
    row_idx: int,
    statement_reason_spec: Any | None,
) -> Any | None:
    if statement_reason_spec is None:
        return None
    raw_rows = (
        statement_reason_spec.get("rows")
        if isinstance(statement_reason_spec, dict)
        else getattr(statement_reason_spec, "rows", None)
    )
    if not raw_rows:
        return None
    for row_spec in raw_rows:
        rid = (
            row_spec.get("row_id")
            if isinstance(row_spec, dict)
            else getattr(row_spec, "row_id", None)
        )
        if rid == row_id:
            return row_spec
    if 0 <= row_idx < len(raw_rows):
        return raw_rows[row_idx]
    return None


def _row_requires_reason(
    row_id: str,
    expected_reason: str,
    statement_reason_spec: Any | None,
    row_idx: int = 0,
) -> bool:
    """Resolve whether a row requires a SA CAPS reason from spec metadata or canonical data."""
    row_spec = _get_row_spec(row_id, row_idx, statement_reason_spec)
    if row_spec is not None:
        req = (
            row_spec.get("require_reason", True)
            if isinstance(row_spec, dict)
            else getattr(row_spec, "require_reason", True)
        )
        return bool(req)
    return bool(expected_reason.strip())


def _row_requires_degree_symbol(
    row_id: str,
    row_idx: int,
    expected_stmt: str,
    statement_reason_spec: Any | None,
    seed_parameters: dict[str, Any] | None,
) -> bool:
    """Return True when a Statement & Reason row represents an angle requiring ``°``."""
    row_spec = _get_row_spec(row_id, row_idx, statement_reason_spec)
    if row_spec is not None:
        unit_suffix = (
            row_spec.get("unit_suffix")
            if isinstance(row_spec, dict)
            else getattr(row_spec, "unit_suffix", None)
        )
        if isinstance(unit_suffix, str) and unit_suffix.strip():
            u = unit_suffix.strip().lower()
            if u in {"°", "deg", "degree", "degrees"}:
                return True
            if u in {"cm", "mm", "m", "km", "sides"}:
                return False
        prefix = (
            row_spec.get("statement_prefix_latex")
            if isinstance(row_spec, dict)
            else getattr(row_spec, "statement_prefix_latex", "")
        ) or ""
        if re.search(r"^\s*\$?\s*n\s*=\s*\$?\s*$", str(prefix)):
            return False

    if _GEOM_TRAILING_LENGTH_UNIT_RE.search(expected_stmt or ""):
        return False
    if _GEOM_DEGREE_RE.search(expected_stmt or ""):
        return True

    if isinstance(seed_parameters, dict):
        if seed_parameters.get("require_degree_symbol") is True:
            return True
        if seed_parameters.get("require_degree_symbol") is False:
            return False
        raw_unit = str(seed_parameters.get("answer_unit") or "").strip().lower()
        if raw_unit in {"°", "deg", "degree", "degrees"}:
            return True
        if raw_unit in {"cm", "mm", "m", "km", "sides"}:
            return False
    return False


def _normalise_reason_list(raw: Any) -> list[str]:
    if raw is None:
        return []
    if isinstance(raw, str):
        return [raw.strip()] if raw.strip() else []
    if isinstance(raw, Sequence):
        return [str(r).strip() for r in raw if isinstance(r, str) and r.strip()]
    return []


def _normalise_accepted_paths(raw_paths: Any) -> list[tuple[str, list[str]]]:
    """Normalise multi-path ``accepted_setups`` / ``accepted_paths`` into ``[(equation, [reasons])]``."""
    if not raw_paths or not isinstance(raw_paths, Sequence) or isinstance(raw_paths, (str, bytes)):
        return []
    out: list[tuple[str, list[str]]] = []
    for item in raw_paths:
        if isinstance(item, (tuple, list)) and len(item) == 2:
            eq_str = str(item[0] or "").strip()
            reasons = _normalise_reason_list(item[1])
            if eq_str or reasons:
                out.append((eq_str, reasons))
        elif isinstance(item, dict):
            eq_str = str(
                item.get("equation")
                or item.get("setup")
                or item.get("statement")
                or item.get("expr")
                or ""
            ).strip()
            reasons = _normalise_reason_list(
                item.get("reasons") or item.get("valid_reasons") or item.get("reason")
            )
            if eq_str or reasons:
                out.append((eq_str, reasons))
    return out


def _collect_multipath_context(
    *,
    row_id: str,
    row_idx: int,
    statement_reason_spec: Any | None,
    seed_parameters: dict[str, Any] | None,
    accepted_setups: Sequence[Any] | None = None,
    accepted_reasons: Sequence[str] | None = None,
) -> tuple[list[tuple[str, list[str]]], list[str]]:
    """Collect all valid ``(equation_or_expr, valid_reasons)`` paths and extra accepted reasons."""
    paths: list[tuple[str, list[str]]] = []
    extra_reasons: list[str] = []

    paths.extend(_normalise_accepted_paths(accepted_setups))
    extra_reasons.extend(_normalise_reason_list(accepted_reasons))

    def _pull_from_obj(obj: Any) -> None:
        if obj is None:
            return
        is_dict = isinstance(obj, dict)
        for key in ("accepted_setups", "accepted_paths"):
            val = obj.get(key) if is_dict else getattr(obj, key, None)
            paths.extend(_normalise_accepted_paths(val))
        for key in ("accepted_reasons", "alternative_reasons"):
            val = obj.get(key) if is_dict else getattr(obj, key, None)
            extra_reasons.extend(_normalise_reason_list(val))

    _pull_from_obj(statement_reason_spec)
    _pull_from_obj(_get_row_spec(row_id, row_idx, statement_reason_spec))
    _pull_from_obj(seed_parameters)

    return paths, extra_reasons


def _resolve_retry_working_spec(
    retry_working_spec: dict[str, Any] | None,
    statement_reason_spec: Any | None,
    seed_parameters: dict[str, Any] | None,
) -> dict[str, Any] | None:
    """Resolve and normalise a Retry step-working spec (``{'steps': [...], 'min_rows': ...}``) if configured."""
    candidates: list[Any] = [retry_working_spec]
    if statement_reason_spec is not None:
        if isinstance(statement_reason_spec, dict):
            candidates.append(statement_reason_spec.get("retry_working_spec"))
            candidates.append(statement_reason_spec.get("retry_steps"))
        else:
            candidates.append(getattr(statement_reason_spec, "retry_working_spec", None))
            candidates.append(getattr(statement_reason_spec, "retry_steps", None))
    if isinstance(seed_parameters, dict):
        candidates.append(seed_parameters.get("retry_working_spec"))

    for cand in candidates:
        if isinstance(cand, dict):
            steps = cand.get("steps") or cand.get("rows")
            if isinstance(steps, list) and steps:
                raw_min = cand.get("min_rows")
                if len(steps) >= 2:
                    min_rows = (
                        int(raw_min)
                        if isinstance(raw_min, int) and not isinstance(raw_min, bool) and raw_min >= 2
                        else 2
                    )
                    resolved: dict[str, Any] = {"steps": steps, "min_rows": min_rows}
                    if cand.get("reason_bank"):
                        resolved["reason_bank"] = cand["reason_bank"]
                    return resolved
                if len(steps) == 1 and isinstance(steps[0], dict):
                    step0 = steps[0]
                    is_explicit_single = (
                        raw_min == 1
                        or bool(step0.get("require_equation"))
                        or "=" in str(step0.get("equation") or step0.get("setup") or "")
                    )
                    if is_explicit_single:
                        resolved = {"steps": steps, "min_rows": 1}
                        if cand.get("reason_bank"):
                            resolved["reason_bank"] = cand["reason_bank"]
                        return resolved
        elif isinstance(cand, list) and len(cand) >= 2:
            return {"steps": cand, "min_rows": 2}
    return None


def build_client_safe_retry_working_prompt(
    retry_working_spec: dict[str, Any] | None,
    statement_reason_spec: Any | None = None,
) -> dict[str, Any] | None:
    """Build a client-safe Retry guided-working prompt without leaking canonical equations/answers."""
    sr_mode = (
        statement_reason_spec.get("mode")
        if isinstance(statement_reason_spec, dict)
        else getattr(statement_reason_spec, "mode", None)
    )
    if str(sr_mode or "").strip() == "two_part_proof":
        return None
    resolved = _resolve_retry_working_spec(retry_working_spec, statement_reason_spec, None)
    if resolved is None:
        return None
    raw_steps = resolved["steps"]
    min_rows = int(resolved.get("min_rows", 2))
    prompt_steps: list[dict[str, Any]] = []
    total = len(raw_steps)
    for idx, step in enumerate(raw_steps, start=1):
        if not isinstance(step, dict):
            continue
        is_first = idx == 1
        is_last = idx == total
        prompt_steps.append(
            {
                "row_id": str(step.get("row_id") or f"s{idx}"),
                "step_index": idx,
                "label": str(
                    step.get("label")
                    or (
                        "Geometric Equation & Reason"
                        if is_first
                        else ("Final Answer" if is_last else f"Solving Step {idx}")
                    )
                ),
                "statement_prefix_latex": str(step.get("statement_prefix_latex") or ""),
                "statement_placeholder": str(
                    step.get("statement_placeholder")
                    or (
                        "Write geometric equation"
                        if is_first
                        else ("Write final answer" if is_last else "Write next solving step")
                    )
                ),
                "require_equation": bool(step.get("require_equation", is_first)),
                "require_reason": bool(step.get("require_reason", is_first)),
                "unit_suffix": step.get("unit_suffix"),
            }
        )
    if not prompt_steps or len(prompt_steps) < min_rows:
        return None

    reason_bank = None
    if statement_reason_spec is not None:
        raw_bank = (
            statement_reason_spec.get("reason_bank")
            if isinstance(statement_reason_spec, dict)
            else getattr(statement_reason_spec, "reason_bank", None)
        )
        if isinstance(raw_bank, list) and raw_bank:
            reason_bank = [str(r) for r in raw_bank]
    if reason_bank is None and isinstance(retry_working_spec, dict):
        raw_retry_bank = retry_working_spec.get("reason_bank")
        if isinstance(raw_retry_bank, list) and raw_retry_bank:
            reason_bank = [str(r) for r in raw_retry_bank]

    return {
        "mode": "retry_guided_working",
        "min_rows": min_rows,
        "steps": prompt_steps,
        "reason_bank": reason_bank,
    }


def build_multiline_retry_working_prompt(
    bundle_or_sol_data: Any,
) -> dict[str, Any] | None:
    """Build a client-safe Retry working prompt for non-geometry ``multi_line_steps`` nodes.

    Never leaks canonical answers or equations — only communicates the input mode, minimum row
    count, and an EFAL-friendly prompt hint so the frontend opens step-by-step working rows.
    """
    if bundle_or_sol_data is None:
        return None
    if isinstance(bundle_or_sol_data, dict):
        ui_type = str(bundle_or_sol_data.get("ui_input_type") or "")
        sr_spec = bundle_or_sol_data.get("statement_reason_spec")
        task_id = bundle_or_sol_data.get("task_id")
        node_id = bundle_or_sol_data.get("node_id")
        canonical = bundle_or_sol_data.get("canonical_expr_strings")
        expected_arity = bundle_or_sol_data.get("expected_arity")
    else:
        ui_type = str(getattr(bundle_or_sol_data, "ui_input_type", "") or "")
        sr_spec = getattr(bundle_or_sol_data, "statement_reason_spec", None)
        task_id = getattr(bundle_or_sol_data, "task_id", None)
        node_id = getattr(bundle_or_sol_data, "node_id", None)
        canonical = getattr(bundle_or_sol_data, "canonical_expr_strings", None)
        expected_arity = getattr(bundle_or_sol_data, "expected_arity", None)

    if ui_type != "multi_line_steps":
        return None
    if is_direct_final_answer_opted_out(
        node_id=node_id,
        task_id=task_id,
        statement_reason_spec=sr_spec,
    ):
        return None

    if isinstance(canonical, (list, tuple)) and canonical:
        inferred_rows = len(canonical)
    elif isinstance(expected_arity, int) and not isinstance(expected_arity, bool) and expected_arity >= 2:
        inferred_rows = expected_arity
    else:
        inferred_rows = 2

    if task_id in _QUAD_EQUATION_MULTILINE_TASKS:
        min_rows = max(2 if task_id == "quad_prefactored_roots" else 4, inferred_rows)
    else:
        min_rows = max(2, inferred_rows)

    return {
        "mode": "multi_line_steps",
        "min_rows": min_rows,
        "prompt_hint": _WORKING_STEPS_REQUIRED_MSG,
    }


def _is_bare_numeric_assignment(stmt: str) -> bool:
    """Return True if ``stmt`` is a bare ``var = number`` / ``number = var`` assignment with no arithmetic."""
    cleaned = _clean_geometry_statement_math(stmt)
    if "=" not in cleaned:
        return False
    m_lead = _GEOM_LEADING_LHS_EQ_RE.match(cleaned)
    if m_lead:
        return bool(_GEOM_BARE_NUMERIC_RE.fullmatch(m_lead.group(1).strip()))
    m_trail = _GEOM_TRAILING_RHS_EQ_RE.match(cleaned)
    if m_trail:
        return bool(_GEOM_BARE_NUMERIC_RE.fullmatch(m_trail.group(1).strip()))
    return False


def _extract_canonical_solution_value(
    stmt: str,
    *,
    allow_decimal_point: bool = False,
) -> sympy.Expr | None:
    """Parse the numeric/symbolic value from a final answer statement like ``x = 20°`` or ``20°``."""
    cleaned = _clean_geometry_statement_math(stmt)
    if not allow_decimal_point and (
        _DECIMAL_POINT_RE.search(cleaned) or re.search(r"(?:^|[-+])\.\d+", cleaned)
    ):
        return None
    if "=" in cleaned:
        m_geom = _GEOM_LEADING_LHS_EQ_RE.match(cleaned)
        if m_geom:
            cleaned = m_geom.group(1).strip()
        else:
            m_trail = _GEOM_TRAILING_RHS_EQ_RE.match(cleaned)
            if m_trail:
                cleaned = m_trail.group(1).strip()
            else:
                cleaned = cleaned.split("=")[-1].strip()
    try:
        parsed = parse_sa_input(
            cleaned, expected_arity=1, allow_decimal_point=allow_decimal_point
        )
        if parsed.is_format_intercept:
            return None
        if parsed.parsed_items:
            return parsed.parsed_items[0]
    except ValueError:
        pass
    return None


def _is_valid_intermediate_algebra_equation(
    submitted_stmt: str,
    *,
    canonical_val: sympy.Expr | None,
    step1_stmt: str,
    expected_intermediate_eqs: Sequence[str],
    rounding: dict[str, Any] | None = None,
) -> bool:
    """Return True if an intermediate Retry solving step is a valid equation consistent with the solution."""
    cleaned = _clean_geometry_statement_math(submitted_stmt)
    if _DECIMAL_POINT_RE.search(cleaned) or re.search(r"(?:^|[-+])\.\d+", cleaned):
        return False

    for exp_eq in expected_intermediate_eqs:
        ok, _ = _grade_geometry_statement(submitted_stmt, exp_eq)
        if ok:
            return True

    if "=" not in cleaned:
        return False
    sides = [part.strip() for part in cleaned.split("=")]
    if len(sides) != 2 or not all(sides):
        return False

    # Support angle/segment LHS or RHS assignments like '∠A = 180° - 114°' or '180° - 114° = ∠A'
    if canonical_val is not None:
        m_lead = _GEOM_LEADING_LHS_EQ_RE.match(cleaned)
        m_trail = _GEOM_TRAILING_RHS_EQ_RE.match(cleaned) if not m_lead else None
        if m_lead or m_trail:
            val_side = m_lead.group(1).strip() if m_lead else m_trail.group(1).strip()  # type: ignore[union-attr]
            try:
                val_p = parse_sa_input(val_side, expected_arity=1, allow_decimal_point=False)
                if (
                    not val_p.is_format_intercept
                    and val_p.parsed_items
                    and not val_p.parsed_items[0].free_symbols
                ):
                    if sympy.simplify(val_p.parsed_items[0] - canonical_val) == 0:
                        return True
                    if rounding is not None:
                        tol = float(rounding.get("tolerance", 0.01)) + 1e-9
                        if abs(float(val_p.parsed_items[0].evalf()) - float(canonical_val.evalf())) <= tol:
                            return True
            except (ValueError, TypeError):
                pass

    try:
        lhs_p = parse_sa_input(sides[0], expected_arity=1, allow_decimal_point=False)
        rhs_p = parse_sa_input(sides[1], expected_arity=1, allow_decimal_point=False)
    except ValueError:
        return False
    if (
        lhs_p.is_format_intercept
        or rhs_p.is_format_intercept
        or not (lhs_p.parsed_items and rhs_p.parsed_items)
    ):
        return False

    diff = lhs_p.parsed_items[0] - rhs_p.parsed_items[0]
    # Reject tautologies like '0 = 0' or '60 = 60'
    if sympy.simplify(diff) == 0:
        return False

    if canonical_val is not None:
        free_syms = diff.free_symbols
        if len(free_syms) == 1:
            var_sym = next(iter(free_syms))
            try:
                if sympy.simplify(diff.subs(var_sym, canonical_val)) == 0:
                    return True
            except Exception:
                pass
            if rounding is not None:
                tol = float(rounding.get("tolerance", 0.01)) + 1e-9
                try:
                    target_f = float(canonical_val.evalf())
                    for sol in sympy.solve(diff, var_sym):
                        if sol.is_real is False:
                            continue
                        sol_c = complex(sol.evalf())
                        if abs(sol_c.imag) < 1e-9 and abs(sol_c.real - target_f) <= tol:
                            return True
                except Exception:
                    pass
    # Fallback: directly equivalent to Step 1 equation
    ok_step1, _ = _grade_geometry_statement(submitted_stmt, step1_stmt)
    return ok_step1


def _grade_geometry_retry_working(
    *,
    raw_input: str | Sequence[Any],
    expected_rows: list[dict[str, str]],
    retry_spec: dict[str, Any],
    statement_reason_spec: Any | None = None,
    seed_parameters: dict[str, Any] | None = None,
    accepted_setups: Sequence[Any] | None = None,
    accepted_reasons: Sequence[str] | None = None,
    rounding: dict[str, Any] | None = None,
    force_angle_degree: bool | None = None,
) -> GradingOutcome:
    """Grade structured Retry working steps (Step 1 equation + SA CAPS reason; Step 2+ solving/final)."""
    from generators.grade9._caps_reasons import reasons_equivalent

    submitted_rows = parse_statement_reason_rows(raw_input)
    if submitted_rows is None:
        return GradingOutcome(
            False,
            "FORMAT_INTERCEPT",
            "Could not read your working steps. Enter Step 1 (equation + SA CAPS reason) followed by your solving step(s) and final answer.",
        )
    retry_steps: list[dict[str, Any]] = [
        s for s in retry_spec.get("steps", []) if isinstance(s, dict)
    ]
    if not retry_steps:
        return GradingOutcome(False, "VALUE_MISMATCH", "Invalid retry working specification.")

    is_single_step_direct = len(retry_steps) == 1
    raw_min_rows = retry_spec.get("min_rows")
    if is_single_step_direct:
        min_required_rows = 1
    else:
        min_required_rows = (
            int(raw_min_rows)
            if isinstance(raw_min_rows, int)
            and not isinstance(raw_min_rows, bool)
            and raw_min_rows >= 2
            else 2
        )

    # Allow learners to combine algebraic steps by leaving unused intermediate/trailing slots blank.
    active_rows = [
        row
        for row in submitted_rows
        if row["statement"].strip() or row["reason"].strip()
    ]
    if len(active_rows) < min_required_rows:
        if is_single_step_direct:
            return GradingOutcome(
                False,
                "WORKING_STEPS_REQUIRED",
                "On your retry, write the geometric equation (with '=') and select its SA CAPS reason on the same line.",
            )
        return GradingOutcome(
            False,
            "WORKING_STEPS_REQUIRED",
            "On your retry, show your working step by step: Step 1 must give the geometric equation with its SA CAPS reason, followed by your solving step(s) and final answer.",
        )

    step1_cfg = retry_steps[0]
    final_cfg = retry_steps[-1]

    # Collect all valid Step 1 (equation, [reasons]) paths from retry_spec and multi-path metadata.
    multipath_setups, extra_reasons = _collect_multipath_context(
        row_id=expected_rows[0]["row_id"] if expected_rows else "r1",
        row_idx=0,
        statement_reason_spec=statement_reason_spec,
        seed_parameters=seed_parameters,
        accepted_setups=accepted_setups,
        accepted_reasons=accepted_reasons,
    )
    step1_paths: list[tuple[str, list[str]]] = []
    primary_eq = str(step1_cfg.get("equation") or step1_cfg.get("setup") or "").strip()
    primary_reasons = _normalise_reason_list(
        step1_cfg.get("reasons") or step1_cfg.get("reason")
    )
    if not primary_reasons and expected_rows and expected_rows[0].get("reason"):
        primary_reasons = [expected_rows[0]["reason"]]
    if primary_eq:
        step1_paths.append((primary_eq, primary_reasons))

    for path_eq, path_reasons in multipath_setups:
        if path_eq:
            step1_paths.append((path_eq, path_reasons or primary_reasons))

    # --- Grade Step 1: Geometric Equation + Same-Line SA CAPS Reason ---
    sub_step1 = active_rows[0]
    sub_s1_stmt = sub_step1["statement"].strip()
    sub_s1_reason = sub_step1["reason"].strip()

    if "=" not in sub_s1_stmt:
        return GradingOutcome(
            False,
            "WORKING_STEPS_REQUIRED",
            "Step 1: Write the geometric equation (with '=') and select its SA CAPS reason on the same line.",
        )

    sub_s1_is_bare_assign = _is_bare_numeric_assignment(sub_s1_stmt)
    matched_step1 = False
    any_eq_ok = False
    any_reason_ok = False
    bare_step1_blocked = False
    for path_eq, path_reasons in step1_paths:
        if sub_s1_is_bare_assign and not _is_bare_numeric_assignment(path_eq):
            bare_step1_blocked = True
            eq_ok, fmt_err = False, None
        else:
            eq_ok, fmt_err = _grade_geometry_statement(sub_s1_stmt, path_eq)
        if fmt_err is not None:
            return GradingOutcome(
                False,
                "FORMAT_INTERCEPT",
                f"Step 1: {fmt_err.detail_message or 'Use South African CAPS notation.'}",
            )
        reason_ok = bool(sub_s1_reason) and any(
            reasons_equivalent(sub_s1_reason, r) for r in path_reasons
        )
        if eq_ok and reason_ok:
            matched_step1 = True
            break
        if eq_ok:
            any_eq_ok = True
        if reason_ok:
            any_reason_ok = True

    if not matched_step1:
        if bare_step1_blocked and not any_eq_ok:
            return GradingOutcome(
                False,
                "WORKING_STEPS_REQUIRED",
                "Step 1: Write the geometric setup equation from the diagram before solving for the final value.",
            )
        if not any_reason_ok and sub_s1_reason:
            any_reason_ok = any(
                reasons_equivalent(sub_s1_reason, r) for r in extra_reasons
            )
        if any_eq_ok and not sub_s1_reason:
            return GradingOutcome(
                False,
                "REASON_MISMATCH",
                "Step 1: Your geometric equation is correct, but you must also select the matching SA CAPS reason on the same line.",
            )
        if any_eq_ok:
            return GradingOutcome(
                False,
                "REASON_MISMATCH",
                "Step 1: Your geometric equation is valid, but your SA CAPS reason does not justify that setup. Match the reason to the equation you wrote.",
            )
        if any_reason_ok:
            return GradingOutcome(
                False,
                "STATEMENT_MISMATCH",
                "Step 1: Your SA CAPS reason is valid, but your geometric equation does not match the diagram values.",
            )
        return GradingOutcome(
            False,
            "VALUE_MISMATCH",
            "Step 1: Check both your geometric equation and your SA CAPS reason against the diagram markings.",
        )

    # --- Grade Intermediate Solving Step(s) (if present between Step 1 and Final Step) ---
    expected_final_stmt = str(
        final_cfg.get("equation")
        or final_cfg.get("statement")
        or (expected_rows[-1]["statement"] if expected_rows else "")
    ).strip()
    canonical_val = _extract_canonical_solution_value(
        expected_final_stmt, allow_decimal_point=True
    )
    expected_mid_eqs = [
        str(s.get("equation") or s.get("statement") or "").strip()
        for s in retry_steps[1:-1]
        if str(s.get("equation") or s.get("statement") or "").strip()
    ]

    for mid_idx, mid_row in enumerate(active_rows[1:-1], start=2):
        mid_clean = _clean_geometry_statement_math(mid_row["statement"])
        if _DECIMAL_POINT_RE.search(mid_clean) or re.search(r"(?:^|[-+])\.\d+", mid_clean):
            return GradingOutcome(
                False,
                "FORMAT_INTERCEPT",
                f"Step {mid_idx}: {_SA_DECIMAL_COMMA_HINT}",
            )
        if not _is_valid_intermediate_algebra_equation(
            mid_row["statement"],
            canonical_val=canonical_val,
            step1_stmt=sub_s1_stmt,
            expected_intermediate_eqs=expected_mid_eqs,
            rounding=rounding,
        ):
            return GradingOutcome(
                False,
                "STATEMENT_MISMATCH",
                f"Step {mid_idx}: Check your algebraic solving step — it is not equivalent to Step 1.",
            )

    # --- Grade Final Step (Final Value + Strict Degree Symbol Check) ---
    final_row = active_rows[-1]
    final_step_num = len(active_rows)
    final_ok, final_fmt_err = _grade_geometry_statement(
        final_row["statement"], expected_final_stmt
    )
    if final_fmt_err is not None:
        return GradingOutcome(
            False,
            "FORMAT_INTERCEPT",
            f"Step {final_step_num}: {final_fmt_err.detail_message or 'Use South African CAPS notation.'}",
        )
    if not final_ok and rounding is not None:
        has_unwanted_surd = bool(
            re.search(r"sqrt|√", final_row["statement"], re.IGNORECASE)
            and not re.search(r"sqrt|√", expected_final_stmt, re.IGNORECASE)
        )
        if not has_unwanted_surd:
            tol = float(rounding.get("tolerance", 0.01)) + 1e-9
            u_final_expr = _extract_canonical_solution_value(final_row["statement"])
            if (
                u_final_expr is not None
                and canonical_val is not None
                and not u_final_expr.free_symbols
                and not canonical_val.free_symbols
            ):
                try:
                    if abs(float(u_final_expr.evalf()) - float(canonical_val.evalf())) <= tol:
                        final_ok = True
                except (TypeError, ValueError):
                    pass
    if not final_ok:
        return GradingOutcome(
            False,
            "STATEMENT_MISMATCH",
            f"Step {final_step_num}: Your Step 1 setup is right, but check your final answer calculation.",
        )

    final_unit = str(final_cfg.get("unit_suffix") or "").strip().lower()
    if final_unit in {"°", "deg", "degree", "degrees"}:
        need_degree = True
    elif final_unit in {"cm", "mm", "m", "km", "sides"}:
        need_degree = False
    elif force_angle_degree is not None:
        need_degree = force_angle_degree
    else:
        need_degree = _row_requires_degree_symbol(
            expected_rows[-1]["row_id"] if expected_rows else "r1",
            max(0, len(expected_rows) - 1),
            expected_final_stmt,
            statement_reason_spec,
            seed_parameters,
        )

    if need_degree and not _has_degree_symbol(final_row["statement"]):
        return _missing_degree_outcome(expected_final_stmt, prefix=f"Step {final_step_num}: ")

    return GradingOutcome(True, "MATCH")


def _max_bipartite_matching(compat: list[list[bool]]) -> list[int]:
    """Return a maximum 1-to-1 matching (list mapping left index -> right index or -1)."""
    n_left = len(compat)
    n_right = len(compat[0]) if n_left else 0
    match_right = [-1] * n_right

    def _augment(u: int, visited: list[bool]) -> bool:
        for v in range(n_right):
            if compat[u][v] and not visited[v]:
                visited[v] = True
                if match_right[v] == -1 or _augment(match_right[v], visited):
                    match_right[v] = u
                    return True
        return False

    for u in range(n_left):
        _augment(u, [False] * n_right)

    match_left = [-1] * n_left
    for v, u in enumerate(match_right):
        if u != -1:
            match_left[u] = v
    return match_left


def _resolve_unordered_proof_groups(
    statement_reason_spec: Any | None,
    exp_ids: list[str],
) -> list[list[int]]:
    """Extract validated index groups from ``statement_reason_spec.unordered_proof_groups``."""
    if statement_reason_spec is None:
        return []
    raw_groups = (
        statement_reason_spec.get("unordered_proof_groups")
        if isinstance(statement_reason_spec, dict)
        else getattr(statement_reason_spec, "unordered_proof_groups", None)
    )
    if not raw_groups or not isinstance(raw_groups, Sequence) or isinstance(raw_groups, (str, bytes)):
        return []

    id_to_pos = {rid: idx for idx, rid in enumerate(exp_ids)}
    used_positions: set[int] = set()
    resolved: list[list[int]] = []
    for raw_group in raw_groups:
        if not isinstance(raw_group, Sequence) or isinstance(raw_group, (str, bytes)):
            continue
        positions: list[int] = []
        valid = True
        for rid in raw_group:
            if not isinstance(rid, str) or rid not in id_to_pos:
                valid = False
                break
            pos = id_to_pos[rid]
            if pos in used_positions or pos in positions:
                valid = False
                break
            positions.append(pos)
        if valid and len(positions) >= 2:
            used_positions.update(positions)
            resolved.append(positions)
    return resolved


def _grade_single_geometry_row(
    sub_row: dict[str, str],
    exp_row: dict[str, str],
    *,
    exp_idx: int,
    prefix: str,
    statement_reason_spec: Any | None,
    seed_parameters: dict[str, Any] | None,
    accepted_setups: Sequence[Any] | None,
    accepted_reasons: Sequence[str] | None,
    rounding: dict[str, Any] | None,
) -> GradingOutcome:
    """Grade one submitted geometry statement-and-reason row against one expected row."""
    from generators.grade9._caps_reasons import reasons_equivalent

    setup_paths, extra_reasons = _collect_multipath_context(
        row_id=exp_row["row_id"],
        row_idx=exp_idx,
        statement_reason_spec=statement_reason_spec,
        seed_parameters=seed_parameters,
        accepted_setups=accepted_setups,
        accepted_reasons=accepted_reasons,
    )
    need_reason = _row_requires_reason(
        exp_row["row_id"], exp_row["reason"], statement_reason_spec, row_idx=exp_idx
    )
    need_degree = _row_requires_degree_symbol(
        exp_row["row_id"],
        exp_idx,
        exp_row["statement"],
        statement_reason_spec,
        seed_parameters,
    )

    # Paired multi-path setup-equation row (e.g. '2x + 20° = 60° | equilateral △'
    # vs '3(2x + 20°) = 180° | sum of ∠s in △').
    if _is_geometric_setup_equation(exp_row["statement"]) and setup_paths:
        candidate_paths: list[tuple[str, list[str]]] = [
            (exp_row["statement"], [exp_row["reason"], *extra_reasons])
        ]
        for eq_str, reasons in setup_paths:
            if eq_str:
                candidate_paths.append((eq_str, reasons or [exp_row["reason"]]))

        matched_pair = False
        any_stmt_ok = False
        any_reason_ok = False
        sub_reason_clean = sub_row["reason"].strip()
        reason_missing = need_reason and not sub_reason_clean
        for cand_stmt, cand_reasons in candidate_paths:
            s_ok, fmt_err = _grade_geometry_statement(sub_row["statement"], cand_stmt)
            if fmt_err is not None:
                return GradingOutcome(
                    False,
                    "FORMAT_INTERCEPT",
                    f"{prefix}{fmt_err.detail_message or 'Use South African CAPS notation.'}",
                )
            if need_reason:
                r_ok = (not reason_missing) and any(
                    reasons_equivalent(sub_reason_clean, r) for r in cand_reasons if r
                )
            else:
                r_ok = True
            if s_ok and r_ok:
                matched_pair = True
                break
            if s_ok:
                any_stmt_ok = True
            if r_ok:
                any_reason_ok = True

        if matched_pair:
            return GradingOutcome(True, "MATCH")
        if any_stmt_ok and not any_reason_ok:
            if reason_missing:
                return GradingOutcome(
                    False,
                    "REASON_MISMATCH",
                    f"{prefix}Your statement is correct, but you must also select a valid SA CAPS geometric reason.",
                )
            return GradingOutcome(
                False,
                "REASON_MISMATCH",
                f"{prefix}Your statement is correct, but your geometric reason does not match that setup. Check the diagram markings and choose the matching SA CAPS reason.",
            )
        if not any_stmt_ok and any_reason_ok:
            return GradingOutcome(
                False,
                "STATEMENT_MISMATCH",
                f"{prefix}Your geometric reason is correct, but your statement is incorrect. Recalculate using that geometric property.",
            )
        return GradingOutcome(
            False,
            "VALUE_MISMATCH",
            f"{prefix}Both your statement and your geometric reason are incorrect. Check the diagram markings and match the SA CAPS rule to your calculation.",
        )

    stmt_ok, format_err = _grade_geometry_statement(
        sub_row["statement"], exp_row["statement"]
    )
    if format_err is not None:
        return GradingOutcome(
            False,
            "FORMAT_INTERCEPT",
            f"{prefix}{format_err.detail_message or 'Use South African CAPS notation.'}",
        )
    if not stmt_ok and rounding is not None:
        sub_stmt_clean = sub_row["statement"]
        exp_stmt_clean = exp_row["statement"]
        # Require decimal rounding rather than an unevaluated surd when expected target is decimal.
        has_unwanted_surd = bool(
            re.search(r"sqrt|√", sub_stmt_clean, re.IGNORECASE)
            and not re.search(r"sqrt|√", exp_stmt_clean, re.IGNORECASE)
        )
        if not has_unwanted_surd:
            tol = float(rounding.get("tolerance", 0.01)) + 1e-9
            u_val_expr = _extract_canonical_solution_value(
                sub_stmt_clean, allow_decimal_point=False
            )
            t_val_expr = _extract_canonical_solution_value(
                exp_stmt_clean, allow_decimal_point=True
            )
            if (
                u_val_expr is not None
                and t_val_expr is not None
                and not u_val_expr.free_symbols
                and not t_val_expr.free_symbols
            ):
                try:
                    if abs(float(u_val_expr.evalf()) - float(t_val_expr.evalf())) <= tol:
                        stmt_ok = True
                except (TypeError, ValueError):
                    pass

    valid_reasons: list[str] = []
    if exp_row["reason"].strip():
        valid_reasons.append(exp_row["reason"].strip())
    valid_reasons.extend(extra_reasons)
    for _eq_str, path_reasons in setup_paths:
        valid_reasons.extend(path_reasons)

    if need_reason:
        reason_missing = not sub_row["reason"].strip()
        reason_ok = (
            False
            if reason_missing
            else any(reasons_equivalent(sub_row["reason"], vr) for vr in valid_reasons)
        )
    else:
        reason_missing = False
        reason_ok = True

    # Strict degree symbol enforcement on angle answers:
    # If numeric value is right (and reason is valid or missing/not required) except '°' is omitted,
    # grade as INCORRECT with diagnostic code MISSING_DEGREE_SYMBOL.
    if (
        stmt_ok
        and need_degree
        and not _has_degree_symbol(sub_row["statement"])
        and (reason_ok or reason_missing)
    ):
        return _missing_degree_outcome(exp_row["statement"], prefix=prefix)

    if stmt_ok and reason_ok:
        return GradingOutcome(True, "MATCH")
    if stmt_ok and not reason_ok:
        if reason_missing:
            return GradingOutcome(
                False,
                "REASON_MISMATCH",
                f"{prefix}Your statement is correct, but you must also select a valid SA CAPS geometric reason.",
            )
        return GradingOutcome(
            False,
            "REASON_MISMATCH",
            f"{prefix}Your statement is correct, but your geometric reason does not match this step. Check the diagram markings and choose the right SA CAPS reason.",
        )
    if not stmt_ok and reason_ok:
        if need_reason:
            return GradingOutcome(
                False,
                "STATEMENT_MISMATCH",
                f"{prefix}Your geometric reason is correct, but your statement is incorrect. Recalculate using that geometric property.",
            )
        return GradingOutcome(
            False,
            "STATEMENT_MISMATCH",
            f"{prefix}Your statement is incorrect. Check your calculation and try again.",
        )
    return GradingOutcome(
        False,
        "VALUE_MISMATCH",
        f"{prefix}Both your statement and your geometric reason are incorrect. Check the diagram markings and match the SA CAPS rule to your calculation.",
    )


def _grade_unordered_geometry_group(
    group_positions: list[int],
    paired: list[tuple[dict[str, str], dict[str, str]]],
    *,
    statement_reason_spec: Any | None,
    seed_parameters: dict[str, Any] | None,
    accepted_setups: Sequence[Any] | None,
    accepted_reasons: Sequence[str] | None,
    rounding: dict[str, Any] | None,
) -> GradingOutcome:
    """Grade an order-independent proof block via exact 1-to-1 bipartite matching."""
    k = len(group_positions)
    sub_items = [(pos + 1, paired[pos][0]) for pos in group_positions]
    exp_items = [(pos, paired[pos][1]) for pos in group_positions]

    outcomes: list[list[GradingOutcome]] = []
    for display_idx, sub_row in sub_items:
        row_outcomes: list[GradingOutcome] = []
        for exp_idx, exp_row in exp_items:
            row_outcomes.append(
                _grade_single_geometry_row(
                    sub_row,
                    exp_row,
                    exp_idx=exp_idx,
                    prefix=f"Row {display_idx}: ",
                    statement_reason_spec=statement_reason_spec,
                    seed_parameters=seed_parameters,
                    accepted_setups=accepted_setups,
                    accepted_reasons=accepted_reasons,
                    rounding=rounding,
                )
            )
        outcomes.append(row_outcomes)

    full_compat = [[out.is_correct for out in row] for row in outcomes]
    full_match = _max_bipartite_matching(full_compat)
    if all(m != -1 for m in full_match):
        return GradingOutcome(True, "MATCH")

    # Surface FORMAT_INTERCEPT if a submitted row failed notation parsing against every expected row.
    for row_outs in outcomes:
        if all(o.reason == "FORMAT_INTERCEPT" for o in row_outs):
            return row_outs[0]

    # Check statement-only 1-to-1 matching to distinguish reason/degree errors from statement errors.
    stmt_compat = [
        [o.is_correct or o.reason in {"REASON_MISMATCH", "MISSING_DEGREE_SYMBOL"} for o in row]
        for row in outcomes
    ]
    stmt_match = _max_bipartite_matching(stmt_compat)
    if all(m != -1 for m in stmt_match):
        for s_i, e_j in enumerate(stmt_match):
            if outcomes[s_i][e_j].reason == "MISSING_DEGREE_SYMBOL":
                return outcomes[s_i][e_j]
        for s_i, e_j in enumerate(stmt_match):
            if not outcomes[s_i][e_j].is_correct:
                return outcomes[s_i][e_j]

    # Detect duplicate condition submissions (every row matches some expected fact, but not 1-to-1).
    if all(any(row_flags) for row_flags in stmt_compat):
        return GradingOutcome(
            False,
            "STATEMENT_MISMATCH",
            "Each proof statement must be distinct — you repeated a condition instead of stating all required facts.",
        )

    # Return the most informative error for the first unmatched submitted row.
    for s_i in range(k):
        if full_match[s_i] != -1:
            continue
        row_outs = outcomes[s_i]
        for preferred_reason in ("MISSING_DEGREE_SYMBOL", "REASON_MISMATCH", "STATEMENT_MISMATCH"):
            for out in row_outs:
                if out.reason == preferred_reason:
                    return out
        return row_outs[s_i]

    return outcomes[0][0]


def grade_geometry_statement_reason(
    raw_input: str | Sequence[Any],
    target_answers: Sequence[Any],
    *,
    required_form: RequiredASTForm = RequiredASTForm.ANY_EQUIVALENT,
    rounding: dict[str, Any] | None = None,
    ui_input_type: str = "statement_reason_picker",
    correct_option_id: str | None = None,
    part_grading_modes: Sequence[str] | None = None,
    task_id: str | None = None,
    seed_parameters: dict[str, Any] | None = None,
    statement_reason_spec: Any | None = None,
    accepted_setups: Sequence[Any] | None = None,
    accepted_reasons: Sequence[str] | None = None,
    fsm_state: str | None = None,
    attempt_mode: str | None = None,
    retry_working_spec: dict[str, Any] | None = None,
    **_extra: Any,
) -> GradingOutcome:
    """Grade Wave 5+ SA CAPS Euclidean Geometry statement-and-reason submissions.

    Enforces:
    - Strict degree symbol (``°``) on angle answers (returning ``MISSING_DEGREE_SYMBOL``
      when omitted while excluding side lengths ``cm``/``m``/``mm``, ratios, and polygon ``n``).
    - Attempt 1 flexible final-answer + valid SA CAPS reason grading (including multi-path
      ``accepted_setups`` / ``accepted_reasons``).
    - Retry strict guided-working steps grading when in ``S1_SOCRATIC_RETRY`` /
      ``S2_SOCRATIC_GUIDED`` (or ``attempt_mode="retry"``) and ``retry_working_spec`` is set,
      except for ``mode == "two_part_proof"`` (Rule 8) which always grades directly via the
      multi-row formal proof grader.
    - Order-independent bipartite matching for declared ``unordered_proof_groups``.
    """
    _ = required_form, ui_input_type, correct_option_id, part_grading_modes, task_id

    expected_rows = parse_statement_reason_rows(target_answers)
    if not expected_rows:
        return GradingOutcome(False, "VALUE_MISMATCH", "No target statement-and-reason rows configured.")

    sr_mode = (
        statement_reason_spec.get("mode")
        if isinstance(statement_reason_spec, dict)
        else getattr(statement_reason_spec, "mode", None)
    )
    is_two_part_proof = str(sr_mode or "").strip() == "two_part_proof"

    is_retry = (str(attempt_mode or "").strip().lower() == "retry") or (
        str(fsm_state or "").strip() in _GEOM_RETRY_FSM_STATES
    )
    eff_retry_spec = (
        None
        if is_two_part_proof
        else _resolve_retry_working_spec(
            retry_working_spec, statement_reason_spec, seed_parameters
        )
    )
    if is_retry and eff_retry_spec is not None:
        return _grade_geometry_retry_working(
            raw_input=raw_input,
            expected_rows=expected_rows,
            retry_spec=eff_retry_spec,
            statement_reason_spec=statement_reason_spec,
            seed_parameters=seed_parameters,
            accepted_setups=accepted_setups,
            accepted_reasons=accepted_reasons,
            rounding=rounding,
        )

    submitted_rows = parse_statement_reason_rows(raw_input)
    if submitted_rows is None:
        return GradingOutcome(
            False,
            "FORMAT_INTERCEPT",
            "Could not read your statement-and-reason submission. Enter each statement and select its SA CAPS reason.",
        )
    if not submitted_rows:
        return GradingOutcome(
            False,
            "FORMAT_INTERCEPT",
            "Please enter your mathematical statement and select a SA CAPS geometric reason.",
        )
    if len(submitted_rows) != len(expected_rows):
        return GradingOutcome(
            False,
            "FORMAT_INTERCEPT",
            f"Expected {len(expected_rows)} statement-and-reason row(s), got {len(submitted_rows)}.",
        )

    # Align submitted rows by row_id when all expected row_ids are present; else positionally.
    sub_by_id = {row["row_id"]: row for row in submitted_rows if row["row_id"]}
    exp_ids = [row["row_id"] for row in expected_rows]
    if len(sub_by_id) == len(submitted_rows) and all(rid in sub_by_id for rid in exp_ids):
        paired = [(sub_by_id[exp["row_id"]], exp) for exp in expected_rows]
    else:
        paired = list(zip(submitted_rows, expected_rows, strict=True))

    unordered_groups = _resolve_unordered_proof_groups(statement_reason_spec, exp_ids)
    pos_to_group: dict[int, list[int]] = {}
    for grp in unordered_groups:
        for pos in grp:
            pos_to_group[pos] = grp

    multi_row = len(paired) > 1
    processed: set[int] = set()
    for pos in range(len(paired)):
        if pos in processed:
            continue
        if pos in pos_to_group:
            grp = pos_to_group[pos]
            processed.update(grp)
            grp_outcome = _grade_unordered_geometry_group(
                grp,
                paired,
                statement_reason_spec=statement_reason_spec,
                seed_parameters=seed_parameters,
                accepted_setups=accepted_setups,
                accepted_reasons=accepted_reasons,
                rounding=rounding,
            )
            if not grp_outcome.is_correct:
                return grp_outcome
        else:
            processed.add(pos)
            sub_row, exp_row = paired[pos]
            prefix = f"Row {pos + 1}: " if multi_row else ""
            row_outcome = _grade_single_geometry_row(
                sub_row,
                exp_row,
                exp_idx=pos,
                prefix=prefix,
                statement_reason_spec=statement_reason_spec,
                seed_parameters=seed_parameters,
                accepted_setups=accepted_setups,
                accepted_reasons=accepted_reasons,
                rounding=rounding,
            )
            if not row_outcome.is_correct:
                return row_outcome

    return GradingOutcome(True, "MATCH")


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
    mc_options: Sequence[Any] | None = None,
    part_grading_modes: Sequence[str] | None = None,
    task_id: str | None = None,
    seed_parameters: dict[str, Any] | None = None,
    statement_reason_spec: Any | None = None,
    accepted_setups: Sequence[Any] | None = None,
    accepted_reasons: Sequence[str] | None = None,
    fsm_state: str | None = None,
    attempt_mode: str | None = None,
    retry_working_spec: dict[str, Any] | None = None,
    allow_direct_final_answer: bool = False,
    node_id: str | None = None,
    assessment_modality: str | None = None,
) -> GradingOutcome:
    """Delegate each part of a multi-part scenario input to its corresponding grader."""
    if ui_input_type == "single_select_mcq":
        return _grade_single_select_mcq(
            raw_input,
            target_answers,
            correct_option_id=correct_option_id,
            mc_options=mc_options,
        )
    if ui_input_type == "statement_reason_picker":
        return grade_geometry_statement_reason(
            raw_input,
            target_answers,
            required_form=required_form,
            rounding=rounding,
            ui_input_type=ui_input_type,
            correct_option_id=correct_option_id,
            part_grading_modes=part_grading_modes,
            task_id=task_id,
            seed_parameters=seed_parameters,
            statement_reason_spec=statement_reason_spec,
            accepted_setups=accepted_setups,
            accepted_reasons=accepted_reasons,
            fsm_state=fsm_state,
            attempt_mode=attempt_mode,
            retry_working_spec=retry_working_spec,
        )

    if ui_input_type == "multi_line_steps":
        return grade_multi_line_steps(
            raw_input,
            target_answers,
            task_id=task_id,
            seed_parameters=seed_parameters,
            allow_direct_final_answer=allow_direct_final_answer,
            fsm_state=fsm_state,
            required_form=required_form,
            node_id=node_id,
            statement_reason_spec=statement_reason_spec,
            assessment_modality=assessment_modality,
        )

    if ui_input_type == "multi_part_inputs":
        if task_id in _QUAD_EQUATION_PART_ROLES:
            return _grade_quadratic_multipart(raw_input, target_answers, task_id=task_id)
        if task_id in _WORD_PROBLEM_MULTIPART_TASKS:
            return _grade_word_problem_multipart(
                raw_input,
                target_answers,
                task_id=task_id,
                allow_direct_final_answer=allow_direct_final_answer,
            )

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
            task_id=task_id,
            seed_parameters=seed_parameters,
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
    GradingMode.GEOMETRY_STATEMENT_REASON: grade_geometry_statement_reason,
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
    mc_options: Sequence[Any] | None = None,
    part_grading_modes: Sequence[str] | None = None,
    task_id: str | None = None,
    seed_parameters: dict[str, Any] | None = None,
    statement_reason_spec: Any | None = None,
    accepted_setups: Sequence[Any] | None = None,
    accepted_reasons: Sequence[str] | None = None,
    fsm_state: str | None = None,
    attempt_mode: str | None = None,
    retry_working_spec: dict[str, Any] | None = None,
    allow_direct_final_answer: bool = False,
    node_id: str | None = None,
    assessment_modality: str | None = None,
    sketch_task: SketchTaskSpec | dict[str, Any] | None = None,
    anchor_answers: Sequence[SketchAnchorAnswerInput | dict[str, Any]] | None = None,
) -> GradingOutcome:
    """Dispatch grading to the registered handler for ``grading_mode``."""
    if ui_input_type == "sketch_with_self_check" or sketch_task is not None:
        if sketch_task is None:
            return GradingOutcome(
                False,
                "VALUE_MISMATCH",
                "Missing sketching task specification for anchor grading.",
            )
        sketch_outcome = grade_sketch_anchors(
            sketch_task,
            anchor_answers=anchor_answers,
            raw_input=raw_input if isinstance(raw_input, str) else " | ".join(raw_input),
        )
        return GradingOutcome(
            is_correct=sketch_outcome.is_correct,
            reason="MATCH"
            if sketch_outcome.is_correct
            else (sketch_outcome.misconception_code or "VALUE_MISMATCH"),
            detail_message=None
            if sketch_outcome.is_correct
            else sketch_outcome.feedback_sa_latex,
        )

    mode = grading_mode if isinstance(grading_mode, GradingMode) else GradingMode(grading_mode)
    grader = GRADING_MODE_REGISTRY[mode]
    kwargs: dict[str, Any] = {
        "required_form": required_form,
        "rounding": rounding,
        "ui_input_type": ui_input_type,
        "correct_option_id": correct_option_id,
        "part_grading_modes": part_grading_modes,
        "task_id": task_id,
        "seed_parameters": seed_parameters,
    }
    if mode in (
        GradingMode.SYMBOLIC_EXACT,
        GradingMode.SET_CLASSIFICATION,
        GradingMode.PER_TASK,
    ):
        kwargs["mc_options"] = mc_options
    if mode in (
        GradingMode.GEOMETRY_STATEMENT_REASON,
        GradingMode.PER_TASK,
        GradingMode.SYMBOLIC_EXACT,
        GradingMode.NUMERIC_ROUNDED,
    ):
        kwargs["statement_reason_spec"] = statement_reason_spec
        kwargs["accepted_setups"] = accepted_setups
        kwargs["accepted_reasons"] = accepted_reasons
        kwargs["fsm_state"] = fsm_state
        kwargs["attempt_mode"] = attempt_mode
        kwargs["retry_working_spec"] = retry_working_spec
    if mode in (GradingMode.SYMBOLIC_EXACT, GradingMode.PER_TASK):
        kwargs["allow_direct_final_answer"] = allow_direct_final_answer
        kwargs["node_id"] = node_id
        kwargs["assessment_modality"] = assessment_modality
    return grader(raw_input, target_answers, **kwargs)


_SA_COORD_PAIR_RE = re.compile(
    r"^\s*\(\s*([^;()]+?)\s*;\s*([^;()]+?)\s*\)\s*$"
)
_SA_COORD_PREFIX_RE = re.compile(
    r"^[A-Za-z](?:(?:'|’|\\prime|\^\{\s*\\prime\s*\})+|_\{?[0-9]+\}?)?\s*(?=\()"
)
_SA_LATEX_SPACE_RE = re.compile(r"\\(?:qquad|quad)(?![a-zA-Z])|\\[,; ]")
_MAPPING_ARROW_RE = re.compile(r"(?:\\(?:mapsto|rightarrow|to)(?![a-zA-Z])|->|→)")
_MAPPING_LHS_XY_RE = re.compile(r"^\s*\(?\s*x\s*;\s*y\s*\)?\s*$")
_MAPPING_LHS_COMMA_RE = re.compile(r"^\s*\(?\s*x\s*,\s*y\s*\)?\s*$")
_LINEAR_FRAC_VAR_RE = re.compile(r"(?<![a-zA-Z0-9_)])(\d+)\s*/\s*(\d+)\s*([xy])\b")


def _clean_sa_coord_surface(raw: str) -> str:
    """Normalise math delimiters, LaTeX spacing, and optional point-label prefixes around a coordinate pair."""
    cleaned = re.sub(r"^\$+|\$+$", "", (raw or "").strip()).strip()
    cleaned = cleaned.replace(r"\left(", "(").replace(r"\right)", ")")
    cleaned = cleaned.replace(r"\left[", "(").replace(r"\right]", ")")
    cleaned = _SA_LATEX_SPACE_RE.sub(" ", cleaned).replace("{,}", ",").strip()
    m_pref = _SA_COORD_PREFIX_RE.match(cleaned)
    if m_pref:
        candidate = cleaned[m_pref.end() :].strip()
        if candidate.startswith("(") and candidate.endswith(")"):
            cleaned = candidate
    return cleaned


def is_transformation_mapping_rule_str(raw: str) -> bool:
    """Return True if ``raw`` represents a coordinate transformation rule ``(x ; y) -> (expr_x ; expr_y)``."""
    cleaned = re.sub(r"^\$+|\$+$", "", (raw or "").strip()).strip()
    cleaned = cleaned.replace(r"\left(", "(").replace(r"\right)", ")")
    cleaned = _SA_LATEX_SPACE_RE.sub(" ", cleaned).replace("{,}", ",").strip()
    if not cleaned or not _MAPPING_ARROW_RE.search(cleaned):
        return False
    parts = _MAPPING_ARROW_RE.split(cleaned)
    if len(parts) != 2:
        return False
    lhs, rhs = parts[0].strip(), parts[1].strip()
    if not _MAPPING_LHS_XY_RE.match(lhs):
        return False
    return ";" in rhs and bool(rhs.strip("() "))


def is_symbolic_coordinate_rule_target(target_answers: Sequence[str]) -> bool:
    """Return True if ``target_answers`` is a 2-element symbolic coordinate-rule RHS pair in ``x``/``y``."""
    if len(target_answers) != 2:
        return False
    t0, t1 = str(target_answers[0]).strip(), str(target_answers[1]).strip()
    if not t0 or not t1 or "=" in t0 or "=" in t1:
        return False
    combined = f"{t0} {t1}"
    if "x" not in combined and "y" not in combined:
        return False
    try:
        t0_norm = _LINEAR_FRAC_VAR_RE.sub(r"(\1/\2)*\3", t0)
        t1_norm = _LINEAR_FRAC_VAR_RE.sub(r"(\1/\2)*\3", t1)
        parsed = parse_sa_input(
            f"{t0_norm} ; {t1_norm}",
            expected_arity=2,
            allow_decimal_point=True,
        )
    except ValueError:
        return False
    if parsed.is_format_intercept or not parsed.parsed_items or len(parsed.parsed_items) != 2:
        return False
    syms = parsed.parsed_items[0].free_symbols | parsed.parsed_items[1].free_symbols
    return bool(syms) and syms <= {sympy.Symbol("x"), sympy.Symbol("y")}


def is_transformation_mapping_rule_target(target_answers: Sequence[str]) -> bool:
    """Return True if ``target_answers`` is a 1-element mapping rule or 2-element symbolic ``(x ; y)`` rule pair."""
    if len(target_answers) == 1 and is_transformation_mapping_rule_str(str(target_answers[0])):
        return True
    return is_symbolic_coordinate_rule_target(target_answers)


def _parse_transformation_mapping_rule(
    raw: str,
    *,
    allow_decimal_point: bool = False,
) -> tuple[tuple[sympy.Expr, sympy.Expr] | None, GradingOutcome | None]:
    """Parse ``(x ; y) -> (expr_x ; expr_y)`` or RHS-only ``(expr_x ; expr_y)`` into two SymPy expressions."""
    if not raw or not raw.strip():
        return None, GradingOutcome(
            False,
            "VALUE_MISMATCH",
            "Enter a coordinate mapping rule in (x ; y) -> (x' ; y') form.",
        )
    scope_msg = detect_off_grade_caps_probe(raw)
    if scope_msg is not None:
        return None, GradingOutcome(False, "VALUE_MISMATCH", scope_msg)

    cleaned = re.sub(r"^\$+|\$+$", "", raw.strip()).strip()
    cleaned = cleaned.replace(r"\left(", "(").replace(r"\right)", ")")
    cleaned = cleaned.replace(r"\left[", "(").replace(r"\right]", ")")
    cleaned = _SA_LATEX_SPACE_RE.sub(" ", cleaned).replace("{,}", ",").strip()

    if not allow_decimal_point and _DECIMAL_POINT_RE.search(cleaned):
        return None, GradingOutcome(False, "FORMAT_INTERCEPT", _SA_DECIMAL_COMMA_HINT)

    if _MAPPING_ARROW_RE.search(cleaned):
        parts = _MAPPING_ARROW_RE.split(cleaned)
        if len(parts) != 2 or not parts[0].strip() or not parts[1].strip():
            return None, GradingOutcome(
                False,
                "VALUE_MISMATCH",
                "Write the transformation rule with one arrow, for example (x ; y) -> (x + 2 ; y - 3).",
            )
        lhs, rhs = parts[0].strip(), parts[1].strip()
        if _MAPPING_LHS_COMMA_RE.match(lhs):
            return None, GradingOutcome(
                False,
                "FORMAT_INTERCEPT",
                "Use a semicolon (;) inside coordinates: write (x ; y) instead of (x, y).",
            )
        if not _MAPPING_LHS_XY_RE.match(lhs):
            return None, GradingOutcome(
                False,
                "VALUE_MISMATCH",
                "Start the transformation rule with (x ; y) before the arrow.",
            )
        rhs_body = rhs
    else:
        rhs_body = cleaned

    # Allow Grade 9 linear fraction shorthand like "1/3x" meaning "(1/3)*x"
    rhs_norm = _LINEAR_FRAC_VAR_RE.sub(r"(\1/\2)*\3", rhs_body)
    try:
        parsed = parse_sa_input(
            rhs_norm,
            expected_arity=2,
            allow_decimal_point=allow_decimal_point,
        )
    except ValueError as exc:
        return None, GradingOutcome(False, "VALUE_MISMATCH", str(exc))

    if parsed.is_format_intercept:
        return None, GradingOutcome(
            False,
            "FORMAT_INTERCEPT",
            parsed.format_hint_message or _SA_DECIMAL_COMMA_HINT,
        )
    if not parsed.parsed_items or len(parsed.parsed_items) != 2:
        return None, GradingOutcome(
            False,
            "VALUE_MISMATCH",
            "Write both the x- and y-coordinate expressions separated by a semicolon (;).",
        )
    return (parsed.parsed_items[0], parsed.parsed_items[1]), None


def _grade_transformation_mapping_rule_pair(
    raw_input: str,
    target_pair: tuple[sympy.Expr, sympy.Expr],
    *,
    required_form: RequiredASTForm = RequiredASTForm.ANY_EQUIVALENT,
) -> GradingOutcome:
    """Symbolically grade a coordinate transformation mapping rule against a parsed ``(expr_x, expr_y)`` pair."""
    user_pair, u_err = _parse_transformation_mapping_rule(
        raw_input, allow_decimal_point=False
    )
    if u_err is not None or user_pair is None:
        return u_err or GradingOutcome(
            False,
            "VALUE_MISMATCH",
            "Enter a valid transformation rule in (x ; y) -> (x' ; y') form.",
        )

    outcome = verify_symbolic_equivalence(
        user_exprs=user_pair,
        target_exprs=target_pair,
        required_form=required_form,
    )
    if not outcome.is_correct:
        u0, u1 = user_pair
        t0, t1 = target_pair
        try:
            if (
                sympy.simplify(t0 - t1) != 0
                and sympy.simplify(u0 - t1) == 0
                and sympy.simplify(u1 - t0) == 0
            ):
                return GradingOutcome(
                    False,
                    "VALUE_MISMATCH",
                    "Check the order of your coordinates in the rule: always write the x-image first and the y-image second in (x ; y) form.",
                )
        except Exception:
            pass
    return outcome


def _grade_transformation_mapping_rule(
    raw_input: str,
    target_rule: str,
    *,
    required_form: RequiredASTForm = RequiredASTForm.ANY_EQUIVALENT,
) -> GradingOutcome:
    """Symbolically grade a coordinate transformation mapping rule against ``target_rule``."""
    target_pair, t_err = _parse_transformation_mapping_rule(
        target_rule, allow_decimal_point=True
    )
    if t_err is not None or target_pair is None:
        return GradingOutcome(False, "VALUE_MISMATCH", "Invalid canonical transformation rule.")

    return _grade_transformation_mapping_rule_pair(
        raw_input,
        target_pair,
        required_form=required_form,
    )


def is_sa_coordinate_pair_str(raw: str) -> bool:
    """Return True if ``raw`` represents a single SA coordinate pair ``(x ; y)``."""
    cleaned = _clean_sa_coord_surface(raw)
    m = _SA_COORD_PAIR_RE.match(cleaned)
    if not m:
        return False
    x_raw, y_raw = m.group(1).strip(), m.group(2).strip()
    if not x_raw or not y_raw:
        return False
    if re.search(r"[A-Za-z]{2,}", re.sub(r"\\[a-zA-Z]+", "", x_raw + " " + y_raw)):
        return False
    return True


def is_straight_line_equation_str(raw: str) -> bool:
    """Return True if ``raw`` is a single straight-line equation (y=mx+c, y=mx, y=c, x=k)."""
    cleaned = _strip_math_decorations(raw)
    if not cleaned or "=" not in cleaned or cleaned.count("=") != 1:
        return False
    if re.search(r"\bor\b|\\text\{\s*or\s*\}", cleaned, flags=re.IGNORECASE):
        return False
    t_sides = _parse_equation_sides(cleaned, allow_decimal_point=True)
    if t_sides is None:
        return False
    t_diff = sympy.simplify(t_sides[0] - t_sides[1])
    x_sym, y_sym = sympy.Symbol("x"), sympy.Symbol("y")
    if t_diff == 0 or not (t_diff.free_symbols <= {x_sym, y_sym}) or not t_diff.free_symbols:
        return False
    if not t_diff.is_polynomial(x_sym, y_sym):
        return False
    return sympy.Poly(t_diff, x_sym, y_sym).total_degree() == 1


def _parse_sa_coordinate_pair(
    raw: str,
    *,
    allow_decimal_point: bool = False,
) -> tuple[tuple[sympy.Expr, sympy.Expr] | None, GradingOutcome | None]:
    """Parse an SA coordinate pair ``(x ; y)`` (tolerating optional prefixes, ``\\left(``/``\\right)``, and spacing)."""
    if not raw or not raw.strip():
        return None, GradingOutcome(False, "VALUE_MISMATCH", "Enter a coordinate pair in (x ; y) form.")
    if not allow_decimal_point and _DECIMAL_POINT_RE.search(raw):
        return None, GradingOutcome(False, "FORMAT_INTERCEPT", _SA_DECIMAL_COMMA_HINT)
    cleaned = _clean_sa_coord_surface(raw)
    if not cleaned:
        return None, GradingOutcome(False, "VALUE_MISMATCH", "Enter a coordinate pair in (x ; y) form.")
    if not allow_decimal_point and _DECIMAL_POINT_RE.search(cleaned):
        return None, GradingOutcome(False, "FORMAT_INTERCEPT", _SA_DECIMAL_COMMA_HINT)
    inner = cleaned
    if inner.startswith("(") and inner.endswith(")"):
        inner = inner[1:-1].strip()
    if ";" not in inner:
        return None, GradingOutcome(
            False,
            "FORMAT_INTERCEPT",
            "Write coordinates in South African semicolon form (x ; y), using a semicolon (;) between x and y.",
        )
    parts = [p.strip() for p in inner.split(";")]
    if len(parts) != 2 or not parts[0] or not parts[1]:
        return None, GradingOutcome(
            False,
            "VALUE_MISMATCH",
            "Write exactly two coordinates separated by a semicolon: (x ; y).",
        )
    parsed_vals: list[sympy.Expr] = []
    for part in parts:
        try:
            p_res = parse_sa_input(
                part,
                expected_arity=1,
                allow_decimal_point=allow_decimal_point,
            )
        except ValueError as exc:
            return None, GradingOutcome(False, "VALUE_MISMATCH", str(exc))
        if p_res.is_format_intercept:
            return None, GradingOutcome(
                False,
                "FORMAT_INTERCEPT",
                p_res.format_hint_message or _SA_DECIMAL_COMMA_HINT,
            )
        if not p_res.parsed_items:
            return None, GradingOutcome(False, "VALUE_MISMATCH", "Enter valid numeric coordinates (x ; y).")
        parsed_vals.append(p_res.parsed_items[0])
    return (parsed_vals[0], parsed_vals[1]), None


def grade_faded_step(
    raw_input: str,
    canonical_answer: str,
    *,
    faded_step_input_type: str | None = None,
    faded_step_choices: Sequence[str] | None = None,
    faded_step_options: Sequence[Any] | None = None,
    grading_mode: str | None = None,
    ui_input_type: str | None = None,
) -> GradingOutcome:
    """Grade a Worked Example faded step across coordinate, equation, MCQ, and numeric/algebraic inputs."""
    user_clean = (raw_input or "").strip()
    canon_clean = (canonical_answer or "").strip()
    if not user_clean or not canon_clean:
        return GradingOutcome(False, "VALUE_MISMATCH", "Please enter your answer for the final step.")

    inferred_type = (faded_step_input_type or "").strip().lower() or None
    if inferred_type is None:
        if faded_step_options or faded_step_choices:
            inferred_type = "mcq"
        elif is_transformation_mapping_rule_str(canon_clean):
            inferred_type = "mapping_rule"
        elif is_sa_coordinate_pair_str(canon_clean):
            inferred_type = "coordinate"
        elif is_straight_line_equation_str(canon_clean):
            inferred_type = "equation"
        else:
            inferred_type = "numeric"

    if inferred_type == "mapping_rule":
        return grade_symbolic_exact(
            user_clean,
            [canon_clean],
            ui_input_type="math_input",
        )

    if inferred_type == "mcq":
        if faded_step_options:
            option_pairs = [_extract_mc_option_pair(o) for o in faded_step_options]
            correct_opt_id: str | None = None
            for opt_id, opt_lbl in option_pairs:
                if (
                    opt_id.upper() == canon_clean.upper()
                    or _normalize_mcq_label_compare(opt_lbl) == _normalize_mcq_label_compare(canon_clean)
                ):
                    correct_opt_id = opt_id
                    break
            return _grade_single_select_mcq(
                user_clean,
                [canon_clean],
                correct_option_id=correct_opt_id,
                mc_options=faded_step_options,
            )
        if faded_step_choices:
            synth_opts = [
                {"option_id": chr(65 + idx), "label_sa_latex": str(choice)}
                for idx, choice in enumerate(faded_step_choices)
                if idx < 6
            ]
            correct_opt_id = None
            for opt in synth_opts:
                if (
                    opt["option_id"].upper() == canon_clean.upper()
                    or _normalize_mcq_label_compare(opt["label_sa_latex"])
                    == _normalize_mcq_label_compare(canon_clean)
                ):
                    correct_opt_id = opt["option_id"]
                    break
            return _grade_single_select_mcq(
                user_clean,
                [canon_clean],
                correct_option_id=correct_opt_id,
                mc_options=synth_opts,
            )
        return _grade_single_select_mcq(user_clean, [canon_clean])

    if inferred_type == "coordinate":
        target_pair, t_err = _parse_sa_coordinate_pair(canon_clean, allow_decimal_point=True)
        if t_err is not None or target_pair is None:
            return GradingOutcome(False, "VALUE_MISMATCH", "Invalid canonical coordinate pair.")
        xy_syms = {sympy.Symbol("x"), sympy.Symbol("y")}
        target_syms = target_pair[0].free_symbols | target_pair[1].free_symbols
        if target_syms and target_syms <= xy_syms:
            return _grade_transformation_mapping_rule_pair(user_clean, target_pair)
        user_pair, u_err = _parse_sa_coordinate_pair(user_clean, allow_decimal_point=False)
        if u_err is not None or user_pair is None:
            return u_err or GradingOutcome(False, "VALUE_MISMATCH", "Enter coordinates in (x ; y) form.")
        x_ok = sympy.simplify(user_pair[0] - target_pair[0]) == 0
        y_ok = sympy.simplify(user_pair[1] - target_pair[1]) == 0
        if x_ok and y_ok:
            return GradingOutcome(True, "MATCH")
        if (
            sympy.simplify(user_pair[0] - target_pair[1]) == 0
            and sympy.simplify(user_pair[1] - target_pair[0]) == 0
        ):
            return GradingOutcome(
                False,
                "VALUE_MISMATCH",
                "Check coordinate order: always write the horizontal x-value first and the vertical y-value second in (x ; y) form.",
            )
        return GradingOutcome(
            False,
            "VALUE_MISMATCH",
            "Your coordinate pair does not match the worked example.",
        )

    if inferred_type == "equation":
        return grade_symbolic_exact(
            user_clean,
            [canon_clean],
            ui_input_type="math_input",
        )

    eff_mode = (grading_mode or "").strip().lower()
    eff_ui = (ui_input_type or "").strip().lower()
    if eff_mode == "set_classification" or eff_ui == "multi_select_chips":
        return grade_set_classification(user_clean, [canon_clean], ui_input_type="multi_select_chips")
    if eff_mode == "integer_bounds" or eff_ui == "two_box_bounds":
        return grade_integer_bounds(user_clean, [canon_clean])
    if eff_mode in (
        GradingMode.CURRENCY_ROUNDED.value,
        GradingMode.NUMERIC_ROUNDED.value,
        GradingMode.RATIO_EXACT.value,
    ):
        return grade_submission(user_clean, [canon_clean], grading_mode=eff_mode)
    return grade_symbolic_exact(user_clean, [canon_clean], ui_input_type="math_input")


# ---------------------------------------------------------------------------
# Wave 6 Phase 2A: Option B Pen-and-Paper Sketching Anchor Grader
# ---------------------------------------------------------------------------

_SKETCH_PLAIN_NUMBER_RE = re.compile(r"^[+-]?(?:\d+(?:[.,]\d+)?|\d+[.,]\d+)$")
_SKETCH_FRACTION_RE = re.compile(r"^\s*([+-]?\d+)\s*/\s*([+-]?\d+)\s*$")
_SKETCH_LATEX_FRAC_RE = re.compile(
    r"^\s*([+-]?)\s*\\d?frac\{\s*([+-]?\d+)\s*\}\{\s*([+-]?\d+)\s*\}\s*$"
)
_SKETCH_COORDINATE_SWAP_HINT = (
    "Check the order of your coordinates: always write the horizontal $x$-value first "
    "and the vertical $y$-value second in $(x\\ ;\\ y)$ form."
)
_SKETCH_INVALID_NUMBER_HINT = (
    "Enter valid numbers for both the horizontal $x$-value and vertical $y$-value "
    "(for example, $-2$ or $1{,}5$)."
)
_SKETCH_DUPLICATE_POINT_HINT = (
    "Choose two different points on the line so you can place your ruler accurately across both points."
)


@dataclass(frozen=True, slots=True)
class SketchAnchorGradingOutcome:
    """Structured result of grading all anchor points in an Option B sketching task."""

    is_correct: bool
    anchor_results: list[SketchAnchorResult]
    misconception_code: str | None
    feedback_sa_latex: str


def _parse_sketch_anchor_scalar(raw: str | None) -> Fraction | None:
    """Parse an Option B anchor coordinate scalar into an exact ``Fraction``.

    Uses exact ``Decimal`` (``ROUND_HALF_UP``-compatible, zero ``round()``) and
    ``Fraction`` arithmetic. Normalises SA decimal commas (``,``) and decimal
    points (``.``) while rejecting malformed strings, NaN/Inf, and division by zero.
    """
    if raw is None:
        return None
    s = str(raw).strip()
    if not s:
        return None
    s = re.sub(r"^\$+|\$+$", "", s).strip()
    s = s.replace("\u2212", "-").replace("\u2013", "-")
    s = s.replace("{,}", ",")
    s = s.replace(r"\,", "").replace(r"\ ", "")
    s = re.sub(r"\s+", "", s)
    if not s:
        return None
    # Strip balanced outer parentheses, e.g. (-2) or (1/2)
    while s.startswith("(") and s.endswith(")") and len(s) > 2:
        inner = s[1:-1]
        if "(" not in inner and ")" not in inner:
            s = inner
        else:
            break

    # LaTeX fraction: \frac{a}{b} or -\dfrac{a}{b}
    m_tex = _SKETCH_LATEX_FRAC_RE.match(s)
    if m_tex:
        lead_sign, num_s, den_s = m_tex.group(1), m_tex.group(2), m_tex.group(3)
        den = int(den_s)
        if den == 0:
            return None
        num = int(num_s)
        if lead_sign == "-":
            num = -num
        return Fraction(num, den)

    # Plain fraction: a/b
    m_frac = _SKETCH_FRACTION_RE.match(s)
    if m_frac:
        num = int(m_frac.group(1))
        den = int(m_frac.group(2))
        if den == 0:
            return None
        return Fraction(num, den)

    # Reject mixed separators (e.g. "1,2.3") or multiple commas/dots
    if s.count(",") + s.count(".") > 1:
        return None
    if not _SKETCH_PLAIN_NUMBER_RE.match(s):
        return None

    normalised = s.replace(",", ".")
    try:
        dec_val = Decimal(normalised)
    except InvalidOperation:
        return None
    if not dec_val.is_finite():
        return None
    # Preserve exact decimal representation (no binary float conversion)
    quantised = dec_val.quantize(Decimal(10) ** dec_val.as_tuple().exponent, rounding=ROUND_HALF_UP)
    return Fraction(quantised)


def _sympy_coeff_to_fraction(val: sympy.Expr) -> Fraction:
    """Convert a SymPy numeric coefficient into an exact ``Fraction`` without binary float drift."""
    if isinstance(val, sympy.Integer):
        return Fraction(int(val), 1)
    if isinstance(val, sympy.Rational):
        return Fraction(int(val.p), int(val.q))
    dec_val = Decimal(str(val))
    return Fraction(dec_val)


def _parse_linear_equation_exact(
    eq_str: str,
) -> tuple[Fraction, Fraction, Fraction] | None:
    """Parse a straight-line equation into exact ``(a, b, c)`` Fractions for ``a*x + b*y + c = 0``."""
    cleaned = _strip_math_decorations(eq_str)
    if not cleaned or "=" not in cleaned or cleaned.count("=") != 1:
        return None
    sides = _parse_equation_sides(cleaned, allow_decimal_point=True)
    if sides is None:
        return None
    diff = sympy.simplify(sides[0] - sides[1])
    x_sym, y_sym = sympy.Symbol("x"), sympy.Symbol("y")
    if diff == 0 or not (diff.free_symbols <= {x_sym, y_sym}) or not diff.free_symbols:
        return None
    if not diff.is_polynomial(x_sym, y_sym):
        return None
    poly = sympy.Poly(diff, x_sym, y_sym)
    if poly.total_degree() != 1:
        return None
    return (
        _sympy_coeff_to_fraction(poly.coeff_monomial(x_sym)),
        _sympy_coeff_to_fraction(poly.coeff_monomial(y_sym)),
        _sympy_coeff_to_fraction(poly.coeff_monomial(1)),
    )


def _point_satisfies_line(
    px: Fraction,
    py: Fraction,
    line_coeffs: tuple[Fraction, Fraction, Fraction],
) -> bool:
    a, b, c = line_coeffs
    return (a * px + b * py + c) == 0


def _extract_anchor_answer_map(
    anchors: Sequence[SketchAnchorSpec],
    *,
    anchor_answers: Sequence[SketchAnchorAnswerInput | dict[str, Any]] | None = None,
    raw_input: str | None = None,
) -> dict[str, tuple[str, str]]:
    """Normalise structured ``anchor_answers`` or fallback ``raw_input`` into ``{anchor_id: (x, y)}``."""
    mapping: dict[str, tuple[str, str]] = {}

    if anchor_answers:
        for item in anchor_answers:
            if isinstance(item, SketchAnchorAnswerInput):
                aid = item.anchor_id.strip()
                x_val, y_val = item.x, item.y
            elif isinstance(item, dict):
                aid = str(item.get("anchor_id", "")).strip()
                x_val = str(item.get("x", "")) if item.get("x") is not None else ""
                y_val = str(item.get("y", "")) if item.get("y") is not None else ""
            else:
                continue
            if aid:
                mapping[aid] = (x_val, y_val)
        return mapping

    raw = (raw_input or "").strip()
    if not raw:
        return mapping

    # JSON array/object fallback in raw_input
    if raw.startswith("[") or raw.startswith("{"):
        try:
            parsed_json = json.loads(raw)
            if isinstance(parsed_json, dict):
                parsed_json = [parsed_json]
            if isinstance(parsed_json, list):
                for item in parsed_json:
                    if isinstance(item, dict) and item.get("anchor_id"):
                        mapping[str(item["anchor_id"]).strip()] = (
                            str(item.get("x", "")),
                            str(item.get("y", "")),
                        )
                if mapping:
                    return mapping
        except json.JSONDecodeError:
            pass

    # Coordinate pair string(s) fallback: "(x1 ; y1) | (x2 ; y2)" or "(x1 ; y1); (x2 ; y2)"
    if "|" in raw:
        pair_chunks = [c.strip() for c in raw.split("|") if c.strip()]
    else:
        pair_matches = re.findall(r"\([^()]+\)", raw)
        pair_chunks = pair_matches if pair_matches else [raw]

    for anchor, chunk in zip(anchors, pair_chunks, strict=False):
        inner = chunk.strip()
        if inner.startswith("(") and inner.endswith(")"):
            inner = inner[1:-1].strip()
        if ";" in inner:
            parts = inner.split(";")
            if len(parts) == 2:
                mapping[anchor.anchor_id] = (parts[0].strip(), parts[1].strip())
    return mapping


def grade_sketch_anchors(
    sketch_task: SketchTaskSpec | dict[str, Any],
    *,
    anchor_answers: Sequence[SketchAnchorAnswerInput | dict[str, Any]] | None = None,
    raw_input: str | None = None,
) -> SketchAnchorGradingOutcome:
    """Grade Option B pen-and-paper sketching anchor coordinates with exact Fraction math.

    Never reveals canonical answer coordinates in failure hints.
    """
    task = (
        sketch_task
        if isinstance(sketch_task, SketchTaskSpec)
        else SketchTaskSpec.model_validate(sketch_task)
    )
    answer_map = _extract_anchor_answer_map(
        task.anchors,
        anchor_answers=anchor_answers,
        raw_input=raw_input,
    )

    parsed_lines: list[tuple[Fraction, Fraction, Fraction]] = []
    for eq in task.server_line_equations:
        coeffs = _parse_linear_equation_exact(eq)
        if coeffs is not None:
            parsed_lines.append(coeffs)
    primary_line = parsed_lines[0] if parsed_lines else None

    bounds = task.grid_hint
    x_min_f = Fraction(bounds.x_min, 1)
    x_max_f = Fraction(bounds.x_max, 1)
    y_min_f = Fraction(bounds.y_min, 1)
    y_max_f = Fraction(bounds.y_max, 1)

    parsed_points: dict[str, tuple[Fraction, Fraction]] = {}
    results_by_id: dict[str, SketchAnchorResult] = {}

    for anchor in task.anchors:
        raw_x, raw_y = answer_map.get(anchor.anchor_id, ("", ""))
        # If a fixed coordinate is omitted (empty), default to the displayed fixed value.
        if not raw_x.strip() and anchor.x_fixed is not None:
            raw_x = anchor.x_fixed
        if not raw_y.strip() and anchor.y_fixed is not None:
            raw_y = anchor.y_fixed

        scope_msg = detect_off_grade_caps_probe(f"{raw_x} {raw_y}")
        if scope_msg is not None:
            results_by_id[anchor.anchor_id] = SketchAnchorResult(
                anchor_id=anchor.anchor_id,
                is_correct=False,
                misconception_code="OUT_OF_SCOPE",
                hint_sa_latex=scope_msg,
            )
            continue

        px = _parse_sketch_anchor_scalar(raw_x)
        py = _parse_sketch_anchor_scalar(raw_y)
        if px is None or py is None:
            results_by_id[anchor.anchor_id] = SketchAnchorResult(
                anchor_id=anchor.anchor_id,
                is_correct=False,
                misconception_code="INVALID_NUMBER",
                hint_sa_latex=_SKETCH_INVALID_NUMBER_HINT,
            )
            continue

        parsed_points[anchor.anchor_id] = (px, py)
        cx = _parse_sketch_anchor_scalar(anchor.canonical_x)
        cy = _parse_sketch_anchor_scalar(anchor.canonical_y)
        fixed_x = _parse_sketch_anchor_scalar(anchor.x_fixed) if anchor.x_fixed is not None else None
        fixed_y = _parse_sketch_anchor_scalar(anchor.y_fixed) if anchor.y_fixed is not None else None

        if anchor.rule == "exact_coordinate":
            if cx is not None and cy is not None and px == cx and py == cy:
                results_by_id[anchor.anchor_id] = SketchAnchorResult(
                    anchor_id=anchor.anchor_id,
                    is_correct=True,
                )
            elif cx is not None and cy is not None and cx != cy and px == cy and py == cx:
                results_by_id[anchor.anchor_id] = SketchAnchorResult(
                    anchor_id=anchor.anchor_id,
                    is_correct=False,
                    misconception_code="COORDINATE_SWAP",
                    hint_sa_latex=_SKETCH_COORDINATE_SWAP_HINT,
                )
            else:
                results_by_id[anchor.anchor_id] = SketchAnchorResult(
                    anchor_id=anchor.anchor_id,
                    is_correct=False,
                    misconception_code="VALUE_MISMATCH",
                    hint_sa_latex=anchor.error_hint_sa_latex,
                )
            continue

        # Line-based rules: on_line_not_origin | on_line_positive_x | on_line_distinct
        is_exact_swap_of_canonical = (
            cx is not None and cy is not None and cx != cy and px == cy and py == cx
        )
        # Check fixed coordinate mismatch with explicit swap detection first
        if fixed_x is not None and px != fixed_x:
            if is_exact_swap_of_canonical:
                results_by_id[anchor.anchor_id] = SketchAnchorResult(
                    anchor_id=anchor.anchor_id,
                    is_correct=False,
                    misconception_code="COORDINATE_SWAP",
                    hint_sa_latex=_SKETCH_COORDINATE_SWAP_HINT,
                )
            elif anchor.rule == "on_line_not_origin" and px == 0:
                results_by_id[anchor.anchor_id] = SketchAnchorResult(
                    anchor_id=anchor.anchor_id,
                    is_correct=False,
                    misconception_code="ORIGIN_NOT_ALLOWED",
                    hint_sa_latex=(
                        "Choose a point away from the origin $(0\\ ;\\ 0)$ with $x \\neq 0$ "
                        "so you have a second point to guide your ruler."
                    ),
                )
            else:
                results_by_id[anchor.anchor_id] = SketchAnchorResult(
                    anchor_id=anchor.anchor_id,
                    is_correct=False,
                    misconception_code="FIXED_COORDINATE_MISMATCH",
                    hint_sa_latex=anchor.error_hint_sa_latex,
                )
            continue

        if fixed_y is not None and py != fixed_y:
            if is_exact_swap_of_canonical:
                results_by_id[anchor.anchor_id] = SketchAnchorResult(
                    anchor_id=anchor.anchor_id,
                    is_correct=False,
                    misconception_code="COORDINATE_SWAP",
                    hint_sa_latex=_SKETCH_COORDINATE_SWAP_HINT,
                )
            else:
                results_by_id[anchor.anchor_id] = SketchAnchorResult(
                    anchor_id=anchor.anchor_id,
                    is_correct=False,
                    misconception_code="FIXED_COORDINATE_MISMATCH",
                    hint_sa_latex=anchor.error_hint_sa_latex,
                )
            continue

        in_bounds = (x_min_f <= px <= x_max_f) and (y_min_f <= py <= y_max_f)
        if not in_bounds:
            if is_exact_swap_of_canonical:
                results_by_id[anchor.anchor_id] = SketchAnchorResult(
                    anchor_id=anchor.anchor_id,
                    is_correct=False,
                    misconception_code="COORDINATE_SWAP",
                    hint_sa_latex=_SKETCH_COORDINATE_SWAP_HINT,
                )
            else:
                results_by_id[anchor.anchor_id] = SketchAnchorResult(
                    anchor_id=anchor.anchor_id,
                    is_correct=False,
                    misconception_code="OUT_OF_BOUNDS",
                    hint_sa_latex=(
                        f"Choose a point that fits inside the grid from ${bounds.x_min}$ to ${bounds.x_max}$ "
                        f"on the $x$-axis and ${bounds.y_min}$ to ${bounds.y_max}$ on the $y$-axis."
                    ),
                )
            continue

        if anchor.rule == "on_line_not_origin" and px == 0:
            results_by_id[anchor.anchor_id] = SketchAnchorResult(
                anchor_id=anchor.anchor_id,
                is_correct=False,
                misconception_code="ORIGIN_NOT_ALLOWED",
                hint_sa_latex=(
                    "Choose a point away from the origin $(0\\ ;\\ 0)$ with $x \\neq 0$ "
                    "so you have a second point to guide your ruler."
                ),
            )
            continue

        if anchor.rule == "on_line_positive_x" and px <= 0:
            if is_exact_swap_of_canonical:
                results_by_id[anchor.anchor_id] = SketchAnchorResult(
                    anchor_id=anchor.anchor_id,
                    is_correct=False,
                    misconception_code="COORDINATE_SWAP",
                    hint_sa_latex=_SKETCH_COORDINATE_SWAP_HINT,
                )
            else:
                results_by_id[anchor.anchor_id] = SketchAnchorResult(
                    anchor_id=anchor.anchor_id,
                    is_correct=False,
                    misconception_code="NON_POSITIVE_X",
                    hint_sa_latex=(
                        "Step to the right of the $y$-axis so your second point has a positive "
                        "$x$-value ($x > 0$)."
                    ),
                )
            continue

        on_line = (
            primary_line is not None and _point_satisfies_line(px, py, primary_line)
        )
        if not on_line:
            swapped_on_line = (
                px != py
                and primary_line is not None
                and _point_satisfies_line(py, px, primary_line)
            )
            if is_exact_swap_of_canonical or swapped_on_line:
                results_by_id[anchor.anchor_id] = SketchAnchorResult(
                    anchor_id=anchor.anchor_id,
                    is_correct=False,
                    misconception_code="COORDINATE_SWAP",
                    hint_sa_latex=_SKETCH_COORDINATE_SWAP_HINT,
                )
            else:
                results_by_id[anchor.anchor_id] = SketchAnchorResult(
                    anchor_id=anchor.anchor_id,
                    is_correct=False,
                    misconception_code="NOT_ON_LINE",
                    hint_sa_latex=anchor.error_hint_sa_latex,
                )
            continue

        results_by_id[anchor.anchor_id] = SketchAnchorResult(
            anchor_id=anchor.anchor_id,
            is_correct=True,
        )

    # Distinctness check for on_line_distinct (and explicit must_differ_from_anchor_id)
    for idx, anchor in enumerate(task.anchors):
        res = results_by_id[anchor.anchor_id]
        if not res.is_correct or anchor.anchor_id not in parsed_points:
            continue
        if anchor.rule != "on_line_distinct" and not anchor.must_differ_from_anchor_id:
            continue

        other_ids: list[str] = []
        if anchor.must_differ_from_anchor_id:
            other_ids.append(anchor.must_differ_from_anchor_id)
        elif idx > 0:
            # When both anchors are on_line_distinct without explicit reference, flag the later anchor
            other_ids.extend(a.anchor_id for a in task.anchors[:idx])

        pt = parsed_points[anchor.anchor_id]
        for other_id in other_ids:
            if other_id in parsed_points and parsed_points[other_id] == pt:
                results_by_id[anchor.anchor_id] = SketchAnchorResult(
                    anchor_id=anchor.anchor_id,
                    is_correct=False,
                    misconception_code="DUPLICATE_POINT",
                    hint_sa_latex=_SKETCH_DUPLICATE_POINT_HINT,
                )
                break

    ordered_results = [results_by_id[a.anchor_id] for a in task.anchors]
    first_fail = next((r for r in ordered_results if not r.is_correct), None)
    if first_fail is None:
        return SketchAnchorGradingOutcome(
            is_correct=True,
            anchor_results=ordered_results,
            misconception_code=None,
            feedback_sa_latex=(
                "Spot on — your anchor coordinates are right. Compare your paper sketch against "
                "the plotted graph below and tick each item on the 3-point checklist."
            ),
        )

    return SketchAnchorGradingOutcome(
        is_correct=False,
        anchor_results=ordered_results,
        misconception_code=first_fail.misconception_code,
        feedback_sa_latex=first_fail.hint_sa_latex or "Check your anchor coordinates carefully and try again.",
    )
