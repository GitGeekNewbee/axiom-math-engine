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

import sympy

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
_SCI_X_TIMES_RE = re.compile(r"(?<=\d)\s*[xX]\s*(?=10\s*(?:\^|\*\*))")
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
        "constant difference",
        "constant ratio",
        "neither",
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
    # 2. Target has direct negative exponent (e.g. 5^-3): reject fraction 1/5^3 or 1/125
    elif _has_direct_neg_exponent(target_expr):
        if _has_pow_in_denominator(user_expr) or not _RAW_NEGATIVE_EXPONENT_RE.search(user_raw):
            return False, "Use the negative exponent law to write the power with a negative exponent (base^(-k))."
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


def grade_multi_line_steps(
    raw_input: str | Sequence[str],
    target_answers: Sequence[str],
    *,
    task_id: str | None = None,
    seed_parameters: dict[str, Any] | None = None,
) -> GradingOutcome:
    """Grade guided multi-line equation or algebraic simplification steps with step-level validation."""
    user_steps = _split_multi_line_steps(raw_input)
    if not user_steps:
        return GradingOutcome(False, "VALUE_MISMATCH", "Please enter your working steps.")

    total_steps = len(target_answers)
    is_alg_multiline = task_id in _ALG_MULTILINE_TASKS
    is_hcf_shared_binomial = task_id == "sub_hcf_shared_binomial_denom"
    effective_total_steps = (
        4 if (is_hcf_shared_binomial and len(user_steps) == 4) else total_steps
    )
    hcf_step1_was_factored_split = False

    # Validate each provided step against its target step so early mistakes give immediate step-level feedback
    # (and allow trap_diagnostics like multiplied_coefficient_into_base to fire even on partial submissions).
    check_count = min(len(user_steps), effective_total_steps)
    for idx in range(check_count):
        step_num = idx + 1
        u_line = re.sub(r"^\$+|\$+$", "", user_steps[idx]).strip()
        t_idx = min(idx, total_steps - 1)
        t_line = re.sub(r"^\$+|\$+$", "", target_answers[t_idx]).strip()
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
                    u_val_p = parse_sa_input(u_line, expected_arity=1, allow_decimal_point=True)
                except ValueError:
                    return GradingOutcome(
                        False,
                        "VALUE_MISMATCH",
                        f"Step {step_num}: Enter a valid value for {t_sides[0]}.",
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
                u_lhs_p = parse_sa_input(u_sides[0], expected_arity=1, allow_decimal_point=True)
                u_rhs_p = parse_sa_input(u_sides[1], expected_arity=1, allow_decimal_point=True)
            except ValueError:
                return GradingOutcome(
                    False,
                    "VALUE_MISMATCH",
                    f"Step {step_num}: Check your mathematical syntax on both sides of '='.",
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
                u_final_p = parse_sa_input(u_val_str, expected_arity=1, allow_decimal_point=True)
                t_final_p = parse_sa_input(t_val_str, expected_arity=1, allow_decimal_point=True)
                alg_lhs_p = (
                    parse_sa_input(alg_identity_lhs_str, expected_arity=1, allow_decimal_point=True)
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
            t_expr = t_final_p.parsed_items[0]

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
                            if task_id == "simp_dots_over_sign_change":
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
                                if not isinstance(f_num, sympy.Mul) or not isinstance(
                                    f_den, sympy.Mul
                                ):
                                    return GradingOutcome(
                                        False,
                                        "FORM_MISMATCH",
                                        f"Step {step_num}: Factorise both the numerator and the denominator before cancelling common factors.",
                                    )
                            else:
                                # Multiplication / division tasks: ensure quadratics/higher powers are factorised
                                if _has_unfactored_high_degree_add(u_expr):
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
    part_grading_modes: Sequence[str] | None = None,
    task_id: str | None = None,
    seed_parameters: dict[str, Any] | None = None,
) -> GradingOutcome:
    """Grade symbolic math equivalence (via ``sympy_pool``), multi-line steps, or MCQ choices."""
    _ = rounding, part_grading_modes, seed_parameters
    if not target_answers:
        return GradingOutcome(False, "VALUE_MISMATCH", "No target answer configured.")

    if ui_input_type == "multi_line_steps":
        return grade_multi_line_steps(
            raw_input,
            target_answers,
            task_id=task_id,
            seed_parameters=seed_parameters,
        )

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
    if expected_arity == 1 and "=" not in target_answers[0]:
        u_stripped = re.sub(r"^\$+|\$+$", "", user_str.strip()).strip()
        m_lead = _LEADING_EQ_VAR_RE.match(u_stripped)
        if m_lead:
            user_str = m_lead.group(1).strip()
        else:
            m_trail = _TRAILING_EQ_VAR_RE.match(u_stripped)
            if m_trail:
                user_str = m_trail.group(1).strip()

    if required_form == RequiredASTForm.SCIENTIFIC_NOTATION or task_id in _SCI_NOTATION_TASKS:
        user_str = normalize_scientific_input(user_str)

    # Run structural raw-input guards BEFORE SymPy equivalence
    guard_err = validate_raw_symbolic_guards(
        user_str,
        required_form=required_form,
        task_id=task_id,
    )
    if guard_err is not None:
        return guard_err
    try:
        user_parse = parse_sa_input(
            user_str, expected_arity=expected_arity, allow_decimal_point=True
        )
    except ValueError as exc:
        return GradingOutcome(False, "VALUE_MISMATCH", str(exc))

    if user_parse.is_format_intercept:
        return GradingOutcome(
            False,
            "FORMAT_INTERCEPT",
            user_parse.format_hint_message or "Use South African CAPS notation.",
        )

    try:
        target_parse = parse_sa_input(
            "; ".join(target_answers), expected_arity=expected_arity, allow_decimal_point=True
        )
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
    task_id: str | None = None,
    seed_parameters: dict[str, Any] | None = None,
) -> GradingOutcome:
    """Grade one or more South African numeric values within configured rounding tolerance."""
    _ = ui_input_type, correct_option_id, part_grading_modes, seed_parameters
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
    part_grading_modes: Sequence[str] | None = None,
    **_extra: Any,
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
    task_id: str | None = None,
    seed_parameters: dict[str, Any] | None = None,
) -> GradingOutcome:
    """Delegate each part of a multi-part scenario input to its corresponding grader."""
    if ui_input_type == "multi_line_steps":
        return grade_multi_line_steps(
            raw_input,
            target_answers,
            task_id=task_id,
            seed_parameters=seed_parameters,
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
    task_id: str | None = None,
    seed_parameters: dict[str, Any] | None = None,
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
        task_id=task_id,
        seed_parameters=seed_parameters,
    )
