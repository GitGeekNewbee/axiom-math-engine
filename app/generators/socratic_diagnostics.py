"""Tier 1 Deterministic SymPy/AST Error-Diff Socratic Engine (AX-002) and Per-Line Diagnostics (AX-003).

100% deterministic, zero LLM calls, safe against malformed learner input.
"""

from __future__ import annotations

import re
from collections.abc import Sequence
from dataclasses import dataclass
from typing import Any

import sympy

from app.generators.grading import (
    _ALG_FACTOR_MULTILINE_TASKS,
    _ALG_FRAC_FACTOR_CANCEL_TASKS,
    _ALG_FRAC_FACTORED_DENOM_TASKS,
    _ALG_FRAC_MULTILINE_TASKS,
    _ALG_MULTILINE_TASKS,
    _LEADING_EQ_VAR_RE,
    _LINEAR_EQUATION_MULTILINE_TASKS,
    _OR_CLAUSE_SPLIT_RE,
    _QUAD_EQUATION_MULTILINE_TASKS,
    _RAW_NEGATIVE_EXPONENT_RE,
    _TRAILING_EQ_VAR_RE,
    _VAR_DENOM_RESTRICTION_TASKS,
    _check_bracket_balance,
    _extract_single_fraction_parts,
    _has_unreduced_monomial_fraction,
    _is_simplified_numeric_root,
    _is_trivial_solved_equation,
    _linear_equation_unique_root,
    _parse_equation_sides,
    _parse_quad_roots_line,
    _parse_restriction_line,
    _strip_math_decorations,
)
from app.notation.ast_forms import (
    RequiredASTForm,
    _flatten_add_terms,
    _flatten_mul_factors,
    is_completely_factored_ast,
    is_simplified_rational_ast,
    validate_ast_form,
)
from app.notation.sa_lexer import parse_sa_input

_MATH_SPAN_RE = re.compile(r"\${1,2}([^$]+)\${1,2}")
_FRAC_LATEX_RE = re.compile(
    r"\\d?frac\{([^{}]+(?:\{[^{}]*\}[^{}]*)*)\}\{([^{}]+(?:\{[^{}]*\}[^{}]*)*)\}"
)
_BARE_SINGLE_ATOM_RE = re.compile(r"^[a-zA-Z]$|^-?\d+(?:[.,]\d+)?$")
_RESTRICTION_SPAN_RE = re.compile(r"\\neq|!=|≠")
_HAS_MATH_OP_RE = re.compile(r"[=+\-*/^()]")


@dataclass(frozen=True)
class LineDiagnostic:
    """Per-line evaluation result for a multi-line learner submission."""

    line_index: int
    step_number: int
    submitted_line: str
    status: str  # "correct" | "incorrect" | "carry_through" | "incomplete"
    feedback_sa_latex: str
    error_category: str | None = None


@dataclass(frozen=True)
class SocraticErrorDiff:
    """Deterministic Tier 1 operation-diff diagnosis pairing an error category with a Socratic question."""

    error_category: str
    socratic_question_sa_latex: str


_SOCRATIC_QUESTIONS: dict[str, str] = {
    "SIGN_ERROR": (
        "Check your signs — your value has the opposite sign. "
        "What happens to the sign when you move a term across the equals sign or multiply by a negative?"
    ),
    "RECIPROCAL_FLIP": (
        "Your fraction is flipped upside down. "
        "Which value should be in the numerator and which should be in the denominator?"
    ),
    "INVERSE_OPERATION_SWAP": (
        "Look at how that number is attached to the variable. "
        "Did you use the opposite (inverse) operation to undo it?"
    ),
    "INCOMPLETE_DISTRIBUTION": (
        "Check your bracket expansion — did you multiply the outside term by every term inside the bracket, "
        "or only the first one?"
    ),
    "EXPONENT_OR_LIKE_TERMS_CONFUSION": (
        "Check your exponent rule: when do exponents change, "
        "and when do you only combine the coefficients?"
    ),
    "CONSTANT_ARITHMETIC_SLIP": (
        "Your variable terms are on track — double-check your arithmetic on the constant term. "
        "How did you combine the numbers?"
    ),
    "COEFFICIENT_SLIP": (
        "Your variable part looks right — check how you calculated the coefficient in front of it. "
        "How did you combine the numbers multiplying the variable?"
    ),
}


def _safe_parse_expr(raw: str) -> sympy.Expr | None:
    """Safely parse a single expression string using ``parse_sa_input`` without raising."""
    cleaned = _strip_math_decorations(raw)
    if not cleaned:
        return None
    if cleaned.startswith("="):
        cleaned = cleaned[1:].strip()
    if "=" in cleaned:
        return None
    try:
        res = parse_sa_input(cleaned, expected_arity=1, allow_decimal_point=True)
    except Exception:
        return None
    if res.is_format_intercept or not res.parsed_items:
        return None
    return res.parsed_items[0]


def _safe_parse_eq_or_expr(
    raw: str,
) -> tuple[sympy.Expr | None, tuple[sympy.Expr, sympy.Expr] | None]:
    """Parse ``raw`` into ``(expr, eq_sides)``; exactly one is populated when parseable."""
    cleaned = _strip_math_decorations(raw)
    if not cleaned:
        return None, None
    if cleaned.startswith("="):
        expr = _safe_parse_expr(cleaned[1:].strip())
        return expr, None
    if "=" in cleaned:
        sides = _parse_equation_sides(cleaned)
        if sides is not None:
            return None, sides
        return None, None
    return _safe_parse_expr(cleaned), None


def _extract_single_var_linear_root_any(
    lhs: sympy.Expr, rhs: sympy.Expr
) -> tuple[sympy.Symbol, sympy.Expr] | None:
    """Return ``(symbol, unique_root)`` if ``lhs = rhs`` is a linear equation in one symbol."""
    all_syms = lhs.free_symbols | rhs.free_symbols
    if len(all_syms) != 1:
        return None
    sym = next(iter(all_syms))
    try:
        diff = sympy.cancel(lhs.doit() - rhs.doit())
        num, den = sympy.fraction(diff)
        poly = sympy.Poly(sympy.expand(num), sym)
        if poly.degree() != 1:
            return None
        a_coeff = poly.nth(1)
        b_const = poly.nth(0)
        if a_coeff == 0:
            return None
        root = sympy.simplify(-b_const / a_coeff)
        if sympy.simplify(den.subs(sym, root)) == 0:
            return None
        return sym, root
    except Exception:
        return None


def _extract_value_from_assignment(
    lhs: sympy.Expr, rhs: sympy.Expr
) -> sympy.Expr | None:
    """If equation is ``var = expr`` or ``expr = var`` (with ``var`` absent from ``expr``), return ``expr``."""
    if isinstance(lhs, sympy.Symbol) and lhs not in rhs.free_symbols:
        return rhs
    if isinstance(rhs, sympy.Symbol) and rhs not in lhs.free_symbols:
        return lhs
    return None


def _normalize_latex_span_to_ascii(span: str) -> str:
    """Convert a LaTeX math span into clean ASCII parseable by ``parse_sa_input``."""
    s = _strip_math_decorations(span)
    s = s.replace("{,}", ",")
    s = re.sub(r"(?<=\d)(?:\\ |\\,)(?=\d)", "", s)
    s = s.replace(r"\left(", "(").replace(r"\right)", ")")
    s = s.replace(r"\left[", "(").replace(r"\right]", ")")
    s = s.replace(r"\left", "").replace(r"\right", "")
    for _ in range(6):
        if not _FRAC_LATEX_RE.search(s):
            break
        s = _FRAC_LATEX_RE.sub(r"((\1)/(\2))", s)
    s = s.replace(r"\times", "*").replace(r"\cdot", "*").replace(r"\div", "/")
    s = re.sub(r"\s+", " ", s).strip()
    return s.rstrip(".,;:")


def extract_problem_expression_context(
    prompt_sa_latex: str,
    seed_parameters: dict[str, Any] | None = None,
) -> str | None:
    """Extract the core equation or algebraic expression from a practice prompt for Attempt 1 error-diff.

    Returns a clean equation (e.g. ``3x + 4 = 19``) or algebraic expression (e.g. ``3(x + 4)``)
    parseable by ``_safe_parse_eq_or_expr``, or ``None`` when no suitable math context is found.
    """
    candidates: list[tuple[tuple[int, int, int], str]] = []

    if prompt_sa_latex and prompt_sa_latex.strip():
        for raw_span in _MATH_SPAN_RE.findall(prompt_sa_latex):
            if not raw_span or _RESTRICTION_SPAN_RE.search(raw_span):
                continue
            if r"\text{" in raw_span:
                continue
            cleaned = _normalize_latex_span_to_ascii(raw_span)
            if not cleaned or _BARE_SINGLE_ATOM_RE.fullmatch(cleaned):
                continue
            if not _HAS_MATH_OP_RE.search(cleaned):
                continue
            expr, eq = _safe_parse_eq_or_expr(cleaned)
            if eq is not None:
                candidates.append(((0, 0 if "(" in cleaned else 1, -len(cleaned)), cleaned))
            elif expr is not None:
                has_brackets = 0 if "(" in cleaned else 1
                candidates.append(((1, has_brackets, -len(cleaned)), cleaned))

    if candidates:
        candidates.sort(key=lambda item: item[0])
        return candidates[0][1]

    if isinstance(seed_parameters, dict):
        for key in ("equation", "equation_latex", "expression", "expr", "prompt_expr"):
            raw_val = seed_parameters.get(key)
            if isinstance(raw_val, str) and raw_val.strip():
                cleaned = _normalize_latex_span_to_ascii(raw_val)
                expr, eq = _safe_parse_eq_or_expr(cleaned)
                if eq is not None or expr is not None:
                    return cleaned
        raw_lhs = seed_parameters.get("lhs")
        raw_rhs = seed_parameters.get("rhs")
        if isinstance(raw_lhs, str) and isinstance(raw_rhs, str):
            combined = _normalize_latex_span_to_ascii(f"{raw_lhs} = {raw_rhs}")
            _, eq = _safe_parse_eq_or_expr(combined)
            if eq is not None:
                return combined

    return None


def _extract_context_math_candidates(
    previous_valid_raw: str | None,
    prompt_context: str | None,
) -> list[str]:
    """Collect candidate raw math strings (equations or expressions) from previous step or prompt."""
    out: list[str] = []
    if previous_valid_raw and previous_valid_raw.strip():
        out.append(_normalize_latex_span_to_ascii(previous_valid_raw))
    if prompt_context and prompt_context.strip():
        extracted = extract_problem_expression_context(prompt_context)
        if extracted and extracted not in out:
            out.append(extracted)
        spans = _MATH_SPAN_RE.findall(prompt_context)
        # Prefer spans containing '=' or brackets '(' first
        spans_sorted = sorted(
            spans,
            key=lambda s: (0 if "=" in s else 1, 0 if "(" in s else 1, -len(s)),
        )
        for sp in spans_sorted:
            cleaned = _normalize_latex_span_to_ascii(sp)
            if cleaned and len(cleaned) >= 2 and cleaned not in out:
                out.append(cleaned)
    return out


def _safe_simplify_zero(expr: sympy.Expr) -> bool:
    """Return True if ``expr`` provably simplifies to 0 without raising."""
    try:
        return bool(sympy.simplify(sympy.cancel(sympy.expand(expr.doit()))) == 0)
    except Exception:
        try:
            return bool(sympy.simplify(expr.doit()) == 0)
        except Exception:
            return False


def _exprs_equivalent(a: sympy.Expr, b: sympy.Expr) -> bool:
    """Return True if two SymPy expressions are algebraically equivalent."""
    if a == b:
        return True
    return _safe_simplify_zero(a.doit() - b.doit())


def _is_nonzero_expr(expr: sympy.Expr) -> bool:
    """Return True if ``expr`` does not simplify to zero."""
    return not _safe_simplify_zero(expr)


def _check_inverse_operation_swap(
    u_val: sympy.Expr,
    ref_eq: tuple[sympy.Expr, sympy.Expr],
) -> bool:
    """Detect classic linear inverse-operation swaps against a reference equation ``lhs = rhs``."""
    p_lhs, p_rhs = ref_eq
    all_syms = p_lhs.free_symbols | p_rhs.free_symbols
    if len(all_syms) != 1:
        return False
    sym = next(iter(all_syms))
    try:
        lhs_d = sympy.expand(p_lhs.doit())
        rhs_d = sympy.expand(p_rhs.doit())
        # Ensure variable appears on LHS when only one side has it
        if sym not in lhs_d.free_symbols and sym in rhs_d.free_symbols:
            lhs_d, rhs_d = rhs_d, lhs_d

        poly_l = sympy.Poly(lhs_d, sym)
        poly_r = sympy.Poly(rhs_d, sym)
        if poly_l.degree() > 1 or poly_r.degree() > 1:
            return False

        a = poly_l.nth(1)  # coeff of x on LHS
        c = poly_l.nth(0)  # const on LHS
        e = poly_r.nth(1)  # coeff of x on RHS
        d = poly_r.nth(0)  # const on RHS

        # Case A: a * x = d  (c == 0, e == 0, a != 0, 1, -1, d != 0)
        if c == 0 and e == 0 and a != 0 and d != 0:
            # Fraction coefficient x / k = d  (a = 1/k with |k| > 1): wrong is d / k = d * a
            if isinstance(a, sympy.Rational) and not isinstance(a, sympy.Integer):
                if abs(int(a.p)) == 1 and abs(int(a.q)) > 1:
                    wrong_div = sympy.simplify(d * a)
                    if _exprs_equivalent(u_val, wrong_div):
                        return True
            if a not in (1, -1):
                # Multiplied instead of divided (a * d)
                if _exprs_equivalent(u_val, sympy.simplify(a * d)):
                    return True
                # Subtracted or added coefficient instead of dividing (d - a or d + a)
                if _exprs_equivalent(u_val, sympy.simplify(d - a)) or _exprs_equivalent(
                    u_val, sympy.simplify(d + a)
                ):
                    return True

        # Case B: a * x + c = d  (e == 0, c != 0, a != 0): wrong did d + c instead of d - c
        if e == 0 and c != 0 and a != 0:
            wrong_root = sympy.simplify((d + c) / a)
            if _exprs_equivalent(u_val, wrong_root):
                return True
            # Also check if they added/subtracted c AND swapped division for multiplication on a
            if a not in (1, -1):
                if _exprs_equivalent(u_val, sympy.simplify((d - c) * a)):
                    return True

        # Case C: a * x + c = e * x + d (variables on both sides, a != 0, e != 0)
        if a != 0 and e != 0:
            # Added e*x instead of subtracting e*x -> (a + e)*x = d - c
            if (a + e) != 0 and (d - c) != 0:
                if _exprs_equivalent(u_val, sympy.simplify((d - c) / (a + e))):
                    return True
            # Added c instead of subtracting c -> (a - e)*x = d + c
            if (a - e) != 0 and c != 0:
                if _exprs_equivalent(u_val, sympy.simplify((d + c) / (a - e))):
                    return True
    except Exception:
        return False
    return False


def _generate_incomplete_dist_variants(expr: sympy.Expr) -> list[sympy.Expr]:
    """Generate expressions resulting from incomplete distribution of bracket products in ``expr``."""
    variants: list[sympy.Expr] = []
    try:
        # Walk additive terms so we preserve surrounding terms cleanly
        top_terms = _flatten_add_terms(expr)
        for idx, term in enumerate(top_terms):
            if not isinstance(term, sympy.Mul):
                continue
            factors = _flatten_mul_factors(term)
            add_factors = [f for f in factors if isinstance(f, sympy.Add)]
            if len(add_factors) != 1:
                continue
            inner_add = add_factors[0]
            outer_factors = [f for f in factors if f is not inner_add]
            if not outer_factors:
                continue
            outer_expr = sympy.Mul(*outer_factors)
            inner_terms = list(inner_add.args)
            if len(inner_terms) < 2:
                continue

            # Order inner terms so higher-degree / variable term is first (matching learner reading order)
            def _term_order_key(t: sympy.Expr) -> tuple[int, int]:
                has_sym = 0 if t.free_symbols else 1
                try:
                    deg = (
                        -int(sympy.Poly(t.doit()).total_degree())
                        if t.free_symbols
                        else 0
                    )
                except Exception:
                    deg = 0
                return (has_sym, deg)

            ordered = sorted(inner_terms, key=_term_order_key)
            first_t = ordered[0]
            rest_terms = ordered[1:]

            other_top = [t.doit() for j, t in enumerate(top_terms) if j != idx]
            base_other = sympy.Add(*other_top) if other_top else sympy.Integer(0)

            # Variant 1: multiplied only the first term inside the bracket, left remaining terms untouched
            v1 = sympy.expand(base_other + outer_expr.doit() * first_t.doit() + sympy.Add(*[r.doit() for r in rest_terms]))
            variants.append(v1)

            # Variant 2: when outer is negative, multiplied magnitude but forgot to flip sign on remaining terms
            outer_val = outer_expr.doit()
            outer_coeff = outer_val.as_coeff_Mul()[0]
            if outer_coeff.is_number and float(outer_coeff) < 0:
                abs_outer = -outer_val
                v2 = sympy.expand(
                    base_other
                    + outer_val * first_t.doit()
                    + abs_outer * sympy.Add(*[r.doit() for r in rest_terms])
                )
                variants.append(v2)
            # Variant 3: forgot to distribute across a specific inner term (when >= 3 terms)
            if len(ordered) >= 3:
                v3 = sympy.expand(
                    base_other
                    + outer_val * sympy.Add(*[t.doit() for t in ordered[:-1]])
                    + ordered[-1].doit()
                )
                variants.append(v3)
    except Exception:
        return []
    return variants


def _check_incomplete_distribution(
    u_expr: sympy.Expr | None,
    u_eq: tuple[sympy.Expr, sympy.Expr] | None,
    t_expr: sympy.Expr | None,
    t_eq: tuple[sympy.Expr, sympy.Expr] | None,
    context_strings: Sequence[str],
) -> bool:
    """Detect incomplete bracket distribution against previous/prompt bracket expressions."""
    for ctx_str in context_strings:
        ctx_expr, ctx_eq = _safe_parse_eq_or_expr(ctx_str)
        if ctx_expr is not None and u_expr is not None:
            for cand in _generate_incomplete_dist_variants(ctx_expr):
                if t_expr is not None and _exprs_equivalent(cand, t_expr):
                    continue
                if _exprs_equivalent(u_expr, cand):
                    return True
        if ctx_eq is not None and u_eq is not None:
            c_lhs, c_rhs = ctx_eq
            u_lhs, u_rhs = u_eq
            for cand_l in _generate_incomplete_dist_variants(c_lhs):
                if _exprs_equivalent(u_lhs, cand_l) and _exprs_equivalent(u_rhs, c_rhs):
                    return True
                if _exprs_equivalent(u_rhs, cand_l) and _exprs_equivalent(u_lhs, c_rhs):
                    return True
            for cand_r in _generate_incomplete_dist_variants(c_rhs):
                if _exprs_equivalent(u_rhs, cand_r) and _exprs_equivalent(u_lhs, c_lhs):
                    return True
                if _exprs_equivalent(u_lhs, cand_r) and _exprs_equivalent(u_rhs, c_lhs):
                    return True
            # Also check root match if learner solved using the incompletely expanded equation
            u_root_pair = _extract_single_var_linear_root_any(u_lhs, u_rhs)
            t_root_pair = (
                _extract_single_var_linear_root_any(t_eq[0], t_eq[1])
                if t_eq is not None
                else None
            )
            if u_root_pair is not None:
                for cand_l in _generate_incomplete_dist_variants(c_lhs):
                    cand_rp = _extract_single_var_linear_root_any(cand_l, c_rhs)
                    if (
                        cand_rp is not None
                        and _exprs_equivalent(u_root_pair[1], cand_rp[1])
                        and (
                            t_root_pair is None
                            or not _exprs_equivalent(cand_rp[1], t_root_pair[1])
                        )
                    ):
                        return True
                for cand_r in _generate_incomplete_dist_variants(c_rhs):
                    cand_rp = _extract_single_var_linear_root_any(c_lhs, cand_r)
                    if (
                        cand_rp is not None
                        and _exprs_equivalent(u_root_pair[1], cand_rp[1])
                        and (
                            t_root_pair is None
                            or not _exprs_equivalent(cand_rp[1], t_root_pair[1])
                        )
                    ):
                        return True
        if ctx_eq is not None and u_expr is not None and not u_expr.free_symbols:
            # Learner submitted bare final value solved from incomplete distribution of equation
            c_lhs, c_rhs = ctx_eq
            for cand_l in _generate_incomplete_dist_variants(c_lhs):
                cand_rp = _extract_single_var_linear_root_any(cand_l, c_rhs)
                if cand_rp is not None and _exprs_equivalent(u_expr, cand_rp[1]):
                    return True
            for cand_r in _generate_incomplete_dist_variants(c_rhs):
                cand_rp = _extract_single_var_linear_root_any(c_lhs, cand_r)
                if cand_rp is not None and _exprs_equivalent(u_expr, cand_rp[1]):
                    return True
    return False


def _extract_single_power_base_exp(
    expr: sympy.Expr,
) -> tuple[sympy.Expr, sympy.Expr] | None:
    """Return ``(base, exponent)`` from a single-base power or monomial ``c * base^exp``."""
    if isinstance(expr, sympy.Pow) and expr.args[1].is_number:
        return expr.args[0], expr.args[1]
    if isinstance(expr, sympy.Symbol):
        return expr, sympy.Integer(1)
    if isinstance(expr, sympy.Mul):
        factors = _flatten_mul_factors(expr)
        pow_parts: list[tuple[sympy.Expr, sympy.Expr]] = []
        for f in factors:
            if isinstance(f, sympy.Pow) and f.args[1].is_number:
                pow_parts.append((f.args[0], f.args[1]))
            elif isinstance(f, sympy.Symbol):
                pow_parts.append((f, sympy.Integer(1)))
            elif isinstance(f, (sympy.Integer, sympy.Rational)):
                continue
            else:
                return None
        if len(pow_parts) == 1:
            return pow_parts[0]
    return None


def _check_exponent_or_like_terms_confusion(
    u_expr: sympy.Expr, t_expr: sympy.Expr
) -> bool:
    """Detect degree mismatch on like terms (e.g. ``x^2`` vs ``2x``) or same-base exponent errors (e.g. ``x^6`` vs ``x^5``)."""
    # 1. Unevaluated same-base power with different exponent (handles numeric bases like 2^6 vs 2^5 too)
    u_pe = _extract_single_power_base_exp(u_expr)
    t_pe = _extract_single_power_base_exp(t_expr)
    if u_pe is not None and t_pe is not None:
        u_base, u_exp = u_pe
        t_base, t_exp = t_pe
        try:
            if (
                _exprs_equivalent(u_base, t_base)
                and not _exprs_equivalent(u_exp, t_exp)
                and u_exp.is_number
                and t_exp.is_number
            ):
                return True
        except Exception:
            pass

    # 2. Polynomials in the exact same non-empty variable set with different total degrees
    try:
        u_d = sympy.expand(u_expr.doit())
        t_d = sympy.expand(t_expr.doit())
        if u_d.free_symbols and u_d.free_symbols == t_d.free_symbols:
            syms = sorted(u_d.free_symbols, key=lambda s: s.name)
            u_poly = sympy.Poly(u_d, *syms)
            t_poly = sympy.Poly(t_d, *syms)
            if (
                u_poly.total_degree() >= 1
                and t_poly.total_degree() >= 1
                and u_poly.total_degree() != t_poly.total_degree()
            ):
                return True
    except Exception:
        pass
    return False


def _check_constant_arithmetic_slip(
    u_expr: sympy.Expr, t_expr: sympy.Expr
) -> bool:
    """Return True if ``u`` and ``t`` share the same variable symbols and ``u - t`` is a non-zero constant."""
    try:
        u_d = sympy.expand(u_expr.doit())
        t_d = sympy.expand(t_expr.doit())
        if not u_d.free_symbols or u_d.free_symbols != t_d.free_symbols:
            return False
        diff = sympy.simplify(u_d - t_d)
        return bool(diff != 0 and not diff.free_symbols and diff.is_number)
    except Exception:
        return False


def _check_coefficient_slip(
    u_expr: sympy.Expr, t_expr: sympy.Expr
) -> bool:
    """Return True if ``u`` and ``t`` share the same variable structure and differ only by a rational coefficient."""
    try:
        u_d = sympy.expand(u_expr.doit())
        t_d = sympy.expand(t_expr.doit())
        if not u_d.free_symbols or u_d.free_symbols != t_d.free_symbols:
            return False
        if t_d == 0 or u_d == 0:
            return False
        ratio = sympy.cancel(u_d / t_d)
        if (
            not ratio.free_symbols
            and ratio.is_rational
            and ratio not in (0, 1, -1)
        ):
            return True
        # Secondary check: same constant term, variable parts are non-unit rational multiples (e.g. 5x + 3 vs 4x + 3)
        zero_subs = {s: 0 for s in u_d.free_symbols}
        u_const = sympy.simplify(u_d.subs(zero_subs))
        t_const = sympy.simplify(t_d.subs(zero_subs))
        if u_const == t_const:
            u_var = sympy.expand(u_d - u_const)
            t_var = sympy.expand(t_d - t_const)
            if u_var != 0 and t_var != 0:
                v_ratio = sympy.cancel(u_var / t_var)
                if (
                    not v_ratio.free_symbols
                    and v_ratio.is_rational
                    and v_ratio not in (0, 1, -1)
                ):
                    return True
    except Exception:
        return False
    return False


def diagnose_socratic_error_diff(
    submitted_raw: str,
    target_raw: str,
    *,
    previous_valid_raw: str | None = None,
    prompt_context: str | None = None,
) -> SocraticErrorDiff | None:
    """Run Tier 1 deterministic SymPy/AST operation-diff classifiers in priority order.

    Returns a ``SocraticErrorDiff`` with a concise, EFAL-friendly Grade 9 Socratic question
    (never leaking the canonical answer), or ``None`` if equivalent or unclassified.
    """
    if not submitted_raw or not target_raw:
        return None

    u_expr, u_eq = _safe_parse_eq_or_expr(submitted_raw)
    t_expr, t_eq = _safe_parse_eq_or_expr(target_raw)

    # Extract scalar/root values when equations are involved
    u_root: sympy.Expr | None = None
    t_root: sympy.Expr | None = None
    if u_eq is not None:
        rp = _extract_single_var_linear_root_any(u_eq[0], u_eq[1])
        if rp is not None:
            u_root = rp[1]
        else:
            u_val_assign = _extract_value_from_assignment(u_eq[0], u_eq[1])
            if u_val_assign is not None:
                u_expr = u_val_assign
    if t_eq is not None:
        rp = _extract_single_var_linear_root_any(t_eq[0], t_eq[1])
        if rp is not None:
            t_root = rp[1]
        else:
            t_val_assign = _extract_value_from_assignment(t_eq[0], t_eq[1])
            if t_val_assign is not None:
                t_expr = t_val_assign

    # Pair for scalar/root comparisons (e.g. submitted="x = -4" vs target="x = 4" OR submitted="-4" vs target="x = 4")
    u_cmp: sympy.Expr | None = u_root if u_root is not None else u_expr
    t_cmp: sympy.Expr | None = t_root if t_root is not None else t_expr

    # Quadratic root-set sign check (e.g. "x = 2 or x = -3" vs "x = -2 or x = 3")
    if u_cmp is None and t_cmp is None and (
        _OR_CLAUSE_SPLIT_RE.search(submitted_raw) or _OR_CLAUSE_SPLIT_RE.search(target_raw)
    ):
        u_qroots, _ = _parse_quad_roots_line(submitted_raw, allow_decimal_point=True)
        t_qroots, _ = _parse_quad_roots_line(target_raw, allow_decimal_point=True)
        if u_qroots and t_qroots:
            u_set = {sympy.simplify(r.doit()) for r in u_qroots}
            t_set = {sympy.simplify(r.doit()) for r in t_qroots}
            if u_set == t_set:
                return None
            if {-r for r in u_set} == t_set and any(r != 0 for r in t_set):
                return SocraticErrorDiff(
                    error_category="SIGN_ERROR",
                    socratic_question_sa_latex=_SOCRATIC_QUESTIONS["SIGN_ERROR"],
                )
        return None

    if u_cmp is None or t_cmp is None:
        return None

    # Never classify an already-equivalent answer as an error
    if _exprs_equivalent(u_cmp, t_cmp):
        return None

    # Priority 1: SIGN_ERROR
    if _is_nonzero_expr(t_cmp) and _safe_simplify_zero(u_cmp.doit() + t_cmp.doit()):
        return SocraticErrorDiff(
            error_category="SIGN_ERROR",
            socratic_question_sa_latex=_SOCRATIC_QUESTIONS["SIGN_ERROR"],
        )

    # Priority 2: RECIPROCAL_FLIP
    try:
        if (
            _is_nonzero_expr(u_cmp)
            and _is_nonzero_expr(t_cmp)
            and not _exprs_equivalent(t_cmp, sympy.Integer(1))
            and not _exprs_equivalent(t_cmp, sympy.Integer(-1))
            and _safe_simplify_zero(u_cmp.doit() * t_cmp.doit() - 1)
        ):
            return SocraticErrorDiff(
                error_category="RECIPROCAL_FLIP",
                socratic_question_sa_latex=_SOCRATIC_QUESTIONS["RECIPROCAL_FLIP"],
            )
    except Exception:
        pass

    context_strings = _extract_context_math_candidates(previous_valid_raw, prompt_context)

    # Priority 3: INVERSE_OPERATION_SWAP
    if not u_cmp.free_symbols:
        ref_eqs: list[tuple[sympy.Expr, sympy.Expr]] = []
        for ctx_str in context_strings:
            _, c_eq = _safe_parse_eq_or_expr(ctx_str)
            if c_eq is not None:
                ref_eqs.append(c_eq)
        if t_eq is not None:
            ref_eqs.append(t_eq)
        for ref_eq in ref_eqs:
            if _check_inverse_operation_swap(u_cmp, ref_eq):
                return SocraticErrorDiff(
                    error_category="INVERSE_OPERATION_SWAP",
                    socratic_question_sa_latex=_SOCRATIC_QUESTIONS["INVERSE_OPERATION_SWAP"],
                )

    # Priority 4: INCOMPLETE_DISTRIBUTION
    if context_strings and _check_incomplete_distribution(
        u_expr, u_eq, t_expr, t_eq, context_strings
    ):
        return SocraticErrorDiff(
            error_category="INCOMPLETE_DISTRIBUTION",
            socratic_question_sa_latex=_SOCRATIC_QUESTIONS["INCOMPLETE_DISTRIBUTION"],
        )

    # Priority 5: EXPONENT_OR_LIKE_TERMS_CONFUSION
    if u_expr is not None and t_expr is not None:
        if _check_exponent_or_like_terms_confusion(u_expr, t_expr):
            return SocraticErrorDiff(
                error_category="EXPONENT_OR_LIKE_TERMS_CONFUSION",
                socratic_question_sa_latex=_SOCRATIC_QUESTIONS["EXPONENT_OR_LIKE_TERMS_CONFUSION"],
            )
    elif u_eq is not None and t_eq is not None:
        if _check_exponent_or_like_terms_confusion(
            u_eq[0] - u_eq[1], t_eq[0] - t_eq[1]
        ):
            return SocraticErrorDiff(
                error_category="EXPONENT_OR_LIKE_TERMS_CONFUSION",
                socratic_question_sa_latex=_SOCRATIC_QUESTIONS["EXPONENT_OR_LIKE_TERMS_CONFUSION"],
            )

    # Priority 6: CONSTANT_ARITHMETIC_SLIP
    if u_expr is not None and t_expr is not None:
        if _check_constant_arithmetic_slip(u_expr, t_expr):
            return SocraticErrorDiff(
                error_category="CONSTANT_ARITHMETIC_SLIP",
                socratic_question_sa_latex=_SOCRATIC_QUESTIONS["CONSTANT_ARITHMETIC_SLIP"],
            )
    elif u_eq is not None and t_eq is not None:
        if _check_constant_arithmetic_slip(u_eq[0] - u_eq[1], t_eq[0] - t_eq[1]):
            return SocraticErrorDiff(
                error_category="CONSTANT_ARITHMETIC_SLIP",
                socratic_question_sa_latex=_SOCRATIC_QUESTIONS["CONSTANT_ARITHMETIC_SLIP"],
            )

    # Priority 7: COEFFICIENT_SLIP
    if u_expr is not None and t_expr is not None:
        if _check_coefficient_slip(u_expr, t_expr):
            return SocraticErrorDiff(
                error_category="COEFFICIENT_SLIP",
                socratic_question_sa_latex=_SOCRATIC_QUESTIONS["COEFFICIENT_SLIP"],
            )

    return None


def _extract_quad_line_root_set(raw_line: str) -> set[sympy.Expr] | None:
    """Extract the set of roots in ``x`` represented by a quadratic equation or zero-product/roots line."""
    x_sym = sympy.Symbol("x")
    cleaned = _strip_math_decorations(raw_line)
    if not cleaned:
        return None
    if _OR_CLAUSE_SPLIT_RE.search(cleaned):
        clauses = [c.strip() for c in _OR_CLAUSE_SPLIT_RE.split(cleaned) if c.strip()]
        roots: set[sympy.Expr] = set()
        for cl in clauses:
            sides = _parse_equation_sides(cl, allow_decimal_point=True)
            if sides is not None:
                r = _linear_equation_unique_root(sides[0], sides[1])
                if r is None:
                    return None
                roots.add(sympy.simplify(r))
            else:
                val = _safe_parse_expr(cl)
                if val is None or val.free_symbols:
                    return None
                roots.add(sympy.simplify(val.doit()))
        return roots if roots else None

    if "=" in cleaned:
        sides = _parse_equation_sides(cleaned, allow_decimal_point=True)
        if sides is None:
            return None
        try:
            diff = sympy.expand(sides[0].doit() - sides[1].doit())
            if x_sym not in diff.free_symbols:
                return None
            sols = sympy.solve(diff, x_sym)
            if not sols:
                return None
            return {sympy.simplify(s) for s in sols}
        except Exception:
            return None

    q_roots, _ = _parse_quad_roots_line(cleaned, allow_decimal_point=True)
    if q_roots:
        return {sympy.simplify(r.doit()) for r in q_roots}
    return None


def _has_quadratic_factor_structure(expr: sympy.Expr) -> bool:
    """Return True if ``expr`` is structured as a factorised product involving ``x``."""
    x_sym = sympy.Symbol("x")
    if not isinstance(expr, sympy.Mul):
        return False
    factors = _flatten_mul_factors(expr)
    x_factors = [f for f in factors if x_sym in f.free_symbols]
    return len(x_factors) >= 2


def _line_sets_rhs_or_lhs_to_zero(raw_line: str) -> bool:
    """Return True if ``raw_line`` is an equation with 0 literally on one side."""
    cleaned = _strip_math_decorations(raw_line)
    if "=" not in cleaned or _OR_CLAUSE_SPLIT_RE.search(cleaned):
        return False
    sides = _parse_equation_sides(cleaned, allow_decimal_point=True)
    if sides is None:
        return False
    return (sides[0] == 0 and sides[1] != 0) or (sides[1] == 0 and sides[0] != 0)


def _check_alg_final_form(
    u_expr: sympy.Expr,
    u_val_str: str,
    task_id: str | None,
) -> tuple[bool, str | None]:
    """Check whether the final line of an algebraic multi-line task satisfies its required AST form."""
    if task_id in _ALG_FACTOR_MULTILINE_TASKS:
        return validate_ast_form(u_expr, RequiredASTForm.FACTORED_PRODUCT)
    if task_id in _ALG_FRAC_FACTOR_CANCEL_TASKS:
        return is_simplified_rational_ast(u_expr, require_expanded_numerator=False)
    if task_id in _ALG_FRAC_MULTILINE_TASKS:
        ok, msg = is_simplified_rational_ast(u_expr, require_expanded_numerator=True)
        if not ok:
            return False, msg
        if task_id in _ALG_FRAC_FACTORED_DENOM_TASKS:
            parts = _extract_single_fraction_parts(u_expr)
            if parts is None:
                return False, "Keep the factored LCD in the denominator."
            return is_completely_factored_ast(parts[1])
        return True, None
    if task_id in _ALG_MULTILINE_TASKS:
        if task_id == "div_poly_leaving_positive_denom" and _RAW_NEGATIVE_EXPONENT_RE.search(
            u_val_str
        ):
            return (
                False,
                "Leave all exponents positive (keep powers of x in the denominator).",
            )
        ok, msg = validate_ast_form(u_expr, RequiredASTForm.EXPANDED_POLYNOMIAL)
        if not ok:
            return False, msg
        if _has_unreduced_monomial_fraction(u_expr):
            return (
                False,
                "Simplify each fraction completely by dividing coefficients and cancelling common variables.",
            )
        return True, None
    return True, None


def _extract_alg_expr_from_line(
    raw_line: str,
    *,
    is_alg_multiline: bool,
) -> tuple[sympy.Expr | None, str]:
    """Strip optional leading ``=`` or ``var =`` or ``LHS = RHS`` to extract an expression."""
    u_line = _strip_math_decorations(raw_line)
    u_val_str = u_line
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
                    u_val_str = eq_parts[1]
    return _safe_parse_expr(u_val_str), u_val_str


def _classify_error_with_fallback(
    u_line: str,
    target_refs: Sequence[str],
    *,
    previous_valid_raw: str | None,
    step_number: int,
    fallback_msg: str,
) -> tuple[str, str | None]:
    """Try ``diagnose_socratic_error_diff`` against ordered target references; return ``(feedback, category)``."""
    for t_ref in target_refs:
        if not t_ref:
            continue
        diff = diagnose_socratic_error_diff(
            u_line,
            t_ref,
            previous_valid_raw=previous_valid_raw,
        )
        if diff is not None:
            return diff.socratic_question_sa_latex, diff.error_category
    _ = step_number
    return fallback_msg, None


def evaluate_multiline_diagnostics(
    user_steps: Sequence[str],
    target_answers: Sequence[str],
    *,
    task_id: str | None = None,
    seed_parameters: dict[str, Any] | None = None,
) -> list[LineDiagnostic]:
    """Evaluate every submitted line in ``user_steps`` without stopping at the first error.

    Produces a ``LineDiagnostic`` for each line with status ``"correct"``, ``"incorrect"``,
    ``"carry_through"``, or ``"incomplete"``.
    """
    _ = seed_parameters
    if not user_steps:
        return []

    is_quad = task_id in _QUAD_EQUATION_MULTILINE_TASKS
    is_alg_multiline = task_id in _ALG_MULTILINE_TASKS
    is_linear_eq = task_id in _LINEAR_EQUATION_MULTILINE_TASKS
    is_var_denom = task_id in _VAR_DENOM_RESTRICTION_TASKS
    is_equation_task = is_linear_eq or is_quad or (
        not is_alg_multiline
        and bool(target_answers)
        and any("=" in str(t) for t in target_answers)
    )

    # Pre-extract canonical target references
    x_sym = sympy.Symbol("x")
    target_root: sympy.Expr | None = None
    target_quad_roots: set[sympy.Expr] | None = None
    target_alg_expr: sympy.Expr | None = None

    if target_answers:
        if is_quad:
            target_quad_roots = _extract_quad_line_root_set(str(target_answers[-1]))
        elif is_equation_task:
            t_last = _strip_math_decorations(str(target_answers[-1]))
            if "=" in t_last:
                t_sides = _parse_equation_sides(t_last, allow_decimal_point=True)
                if t_sides is not None:
                    rp = _extract_single_var_linear_root_any(t_sides[0], t_sides[1])
                    if rp is not None:
                        target_root = rp[1]
            else:
                t_val = _safe_parse_expr(t_last)
                if t_val is not None:
                    target_root = sympy.simplify(t_val.doit())
        else:
            target_alg_expr, _ = _extract_alg_expr_from_line(
                str(target_answers[-1]), is_alg_multiline=is_alg_multiline
            )

    diagnostics: list[LineDiagnostic] = []
    first_error_seen = False
    prev_valid_raw: str | None = None
    prev_line_raw: str | None = None
    prev_line_root: sympy.Expr | None = None
    prev_line_quad_roots: set[sympy.Expr] | None = None
    prev_line_expr: sympy.Expr | None = None
    quad_requires_std_zero = is_quad and task_id != "quad_prefactored_roots"
    quad_seen_std_zero = not quad_requires_std_zero
    quad_seen_fact_zero = not quad_requires_std_zero

    total_lines = len(user_steps)

    for idx, raw_step in enumerate(user_steps):
        step_num = idx + 1
        u_line = str(raw_step).strip()
        is_last_line = idx == total_lines - 1

        # Bracket balance check first (never crash on bad syntax)
        bracket_err = _check_bracket_balance(u_line, step_num)
        if bracket_err is not None:
            first_error_seen = True
            diagnostics.append(
                LineDiagnostic(
                    line_index=idx,
                    step_number=step_num,
                    submitted_line=u_line,
                    status="incorrect",
                    feedback_sa_latex=bracket_err,
                    error_category="SYNTAX_ERROR",
                )
            )
            prev_line_raw = u_line
            prev_line_root = None
            prev_line_quad_roots = None
            prev_line_expr = None
            continue

        # Target reference candidates for Socratic diff on this line
        ordered_targets: list[str] = []
        if target_answers:
            t_at_idx = str(target_answers[min(idx, len(target_answers) - 1)])
            ordered_targets.append(t_at_idx)
            t_last_str = str(target_answers[-1])
            if t_last_str != t_at_idx:
                ordered_targets.append(t_last_str)

        # Special Line 1 domain restriction for gr9_equ_003
        if is_var_denom and idx == 0 and target_answers:
            exp_restr, _ = _parse_restriction_line(str(target_answers[0]))
            u_restr, u_err = _parse_restriction_line(u_line)
            if u_restr is not None and exp_restr is not None and _exprs_equivalent(u_restr, exp_restr):
                diagnostics.append(
                    LineDiagnostic(
                        line_index=idx,
                        step_number=step_num,
                        submitted_line=u_line,
                        status="correct",
                        feedback_sa_latex="Line 1 is correct — good domain restriction.",
                        error_category=None,
                    )
                )
                prev_valid_raw = u_line
                prev_line_raw = u_line
                continue
            first_error_seen = True
            diagnostics.append(
                LineDiagnostic(
                    line_index=idx,
                    step_number=step_num,
                    submitted_line=u_line,
                    status="incorrect",
                    feedback_sa_latex=(
                        u_err
                        or "Check your domain restriction on Line 1 — which value of $x$ makes the denominator equal to zero?"
                    ),
                    error_category="DOMAIN_RESTRICTION_ERROR",
                )
            )
            prev_line_raw = u_line
            continue

        # Branch 1: Quadratic multi-line steps (gr9_equ_004)
        if is_quad and target_quad_roots is not None:
            line_roots = _extract_quad_line_root_set(u_line)
            if line_roots is None:
                first_error_seen = True
                diagnostics.append(
                    LineDiagnostic(
                        line_index=idx,
                        step_number=step_num,
                        submitted_line=u_line,
                        status="incorrect",
                        feedback_sa_latex=(
                            f"Check the mathematical notation on Line {step_num} — "
                            f"did you write a complete equation set equal to $0$ or both roots separated by 'or'?"
                        ),
                        error_category="SYNTAX_ERROR",
                    )
                )
                prev_line_raw = u_line
                prev_line_quad_roots = None
                continue

            cleaned_q = _strip_math_decorations(u_line)
            is_or_line = bool(_OR_CLAUSE_SPLIT_RE.search(cleaned_q))
            q_sides = (
                _parse_equation_sides(cleaned_q, allow_decimal_point=True)
                if ("=" in cleaned_q and not is_or_line)
                else None
            )

            # Check Step 1 / missing standard form '= 0' (NON_ZERO_RHS) before accepting equivalent roots
            if (
                not quad_seen_std_zero
                and not first_error_seen
                and q_sides is not None
                and q_sides[0] != 0
                and q_sides[1] != 0
            ):
                # Allow an optional leading bracket-expansion line on quad_expand_non_zero_rhs
                # when a subsequent line sets the equation to 0.
                has_later_zero_line = any(
                    _line_sets_rhs_or_lhs_to_zero(str(later))
                    for later in user_steps[idx + 1 :]
                )
                lhs_expanded_ok, _ = validate_ast_form(
                    q_sides[0], RequiredASTForm.EXPANDED_POLYNOMIAL
                )
                if (
                    task_id == "quad_expand_non_zero_rhs"
                    and idx == 0
                    and lhs_expanded_ok
                    and line_roots == target_quad_roots
                    and has_later_zero_line
                ):
                    diagnostics.append(
                        LineDiagnostic(
                            line_index=idx,
                            step_number=step_num,
                            submitted_line=u_line,
                            status="correct",
                            feedback_sa_latex="Line 1 is correct — good bracket expansion.",
                            error_category=None,
                        )
                    )
                    prev_valid_raw = u_line
                    prev_line_raw = u_line
                    prev_line_quad_roots = line_roots
                    continue

                first_error_seen = True
                diagnostics.append(
                    LineDiagnostic(
                        line_index=idx,
                        step_number=step_num,
                        submitted_line=u_line,
                        status="incorrect",
                        feedback_sa_latex=(
                            f"Line {step_num} does not have $0$ on one side yet. "
                            f"Before you factorise and use the Zero-Product Property, how should you move all terms to one side so the $\\text{{RHS}}$ equals $0$?"
                        ),
                        error_category="NON_ZERO_RHS",
                    )
                )
                prev_line_raw = u_line
                prev_line_quad_roots = line_roots
                continue

            if line_roots == target_quad_roots:
                if q_sides is not None and (q_sides[0] == 0 or q_sides[1] == 0):
                    u_poly = q_sides[0] if q_sides[1] == 0 else q_sides[1]
                    is_factored, _ = is_completely_factored_ast(u_poly)
                    is_expanded, _ = validate_ast_form(
                        u_poly, RequiredASTForm.EXPANDED_POLYNOMIAL
                    )
                    if not quad_seen_std_zero:
                        if is_factored and not is_expanded:
                            quad_seen_std_zero = True
                            quad_seen_fact_zero = True
                            first_error_seen = True
                            diagnostics.append(
                                LineDiagnostic(
                                    line_index=idx,
                                    step_number=step_num,
                                    submitted_line=u_line,
                                    status="incomplete",
                                    feedback_sa_latex=(
                                        f"Line {step_num} jumped straight to factorised form — "
                                        f"what is the expanded standard form set equal to $0$ first?"
                                    ),
                                    error_category="NON_ZERO_RHS",
                                )
                            )
                            prev_valid_raw = u_line
                            prev_line_raw = u_line
                            prev_line_quad_roots = line_roots
                            continue
                        quad_seen_std_zero = True
                    elif not quad_seen_fact_zero:
                        if is_factored:
                            quad_seen_fact_zero = True
                        else:
                            first_error_seen = True
                            diagnostics.append(
                                LineDiagnostic(
                                    line_index=idx,
                                    step_number=step_num,
                                    submitted_line=u_line,
                                    status="incomplete",
                                    feedback_sa_latex=(
                                        f"Line {step_num} is still not completely factorised. "
                                        f"How can you rewrite this quadratic as a product of factors equal to $0$?"
                                    ),
                                    error_category="UNFACTORED_QUADRATIC",
                                )
                            )
                            prev_valid_raw = u_line
                            prev_line_raw = u_line
                            prev_line_quad_roots = line_roots
                            continue

                msg = (
                    "Line 1 is correct — good setup."
                    if idx == 0
                    else f"Line {step_num} is mathematically equivalent — nice work."
                )
                diagnostics.append(
                    LineDiagnostic(
                        line_index=idx,
                        step_number=step_num,
                        submitted_line=u_line,
                        status="correct",
                        feedback_sa_latex=msg,
                        error_category=None,
                    )
                )
                prev_valid_raw = u_line
                prev_line_raw = u_line
                prev_line_quad_roots = line_roots
                continue

            if (
                first_error_seen
                and prev_line_quad_roots is not None
                and line_roots == prev_line_quad_roots
            ):
                diagnostics.append(
                    LineDiagnostic(
                        line_index=idx,
                        step_number=step_num,
                        submitted_line=u_line,
                        status="carry_through",
                        feedback_sa_latex=(
                            "This line follows correctly from your previous line — fix the earlier error first."
                        ),
                        error_category=None,
                    )
                )
                prev_line_raw = u_line
                prev_line_quad_roots = line_roots
                continue

            first_error_seen = True

            # Targeted spoiler-free Socratic diagnostics for specific quadratic step breakdowns:
            # 1) Dropped root (e.g. divided by x losing x = 0, or omitted negative DOTS root)
            if (
                len(target_quad_roots) == 2
                and len(line_roots) == 1
                and line_roots.issubset(target_quad_roots)
            ):
                diagnostics.append(
                    LineDiagnostic(
                        line_index=idx,
                        step_number=step_num,
                        submitted_line=u_line,
                        status="incorrect",
                        feedback_sa_latex=(
                            f"Line {step_num} only shows one solution, but this quadratic equation has two distinct roots. "
                            f"Check both factors in your factorised equation — what value of $x$ makes the other factor equal to $0$?"
                        ),
                        error_category="MISSING_ROOT",
                    )
                )
                prev_line_raw = u_line
                prev_line_quad_roots = line_roots
                continue

            # 2) Wrong sign(s) during factorisation (e.g. (x - 7)(x + 2) = 0 instead of (x + 7)(x - 2) = 0)
            if q_sides is not None and (q_sides[0] == 0 or q_sides[1] == 0):
                u_poly = q_sides[0] if q_sides[1] == 0 else q_sides[1]
                if _has_quadratic_factor_structure(u_poly):
                    diagnostics.append(
                        LineDiagnostic(
                            line_index=idx,
                            step_number=step_num,
                            submitted_line=u_line,
                            status="incorrect",
                            feedback_sa_latex=(
                                f"Check the signs in your factorisation on Line {step_num} — "
                                f"if you multiply your brackets back out, do the middle $x$-term and constant term match your standard equation?"
                            ),
                            error_category="FACTORISATION_SIGN_ERROR",
                        )
                    )
                    prev_line_raw = u_line
                    prev_line_quad_roots = line_roots
                    continue

                # Wrong sign when rearranging into standard form (e.g. x^2 + 5x + 14 = 0 instead of - 14 = 0)
                diagnostics.append(
                    LineDiagnostic(
                        line_index=idx,
                        step_number=step_num,
                        submitted_line=u_line,
                        status="incorrect",
                        feedback_sa_latex=(
                            f"Check the signs of your terms on Line {step_num} — "
                            f"what happens to a term's sign when you move it across the equals sign to set the $\\text{{RHS}}$ to $0$?"
                        ),
                        error_category="SIGN_ERROR",
                    )
                )
                prev_line_raw = u_line
                prev_line_quad_roots = line_roots
                continue

            # 3) Forgot to flip one or both signs when solving x + a = 0 -> x = a (on 'or' / final roots line)
            has_flipped_root_sign = any(
                (-r in target_quad_roots and r not in target_quad_roots and r != 0)
                for r in line_roots
            )
            if has_flipped_root_sign:
                diagnostics.append(
                    LineDiagnostic(
                        line_index=idx,
                        step_number=step_num,
                        submitted_line=u_line,
                        status="incorrect",
                        feedback_sa_latex=(
                            f"Check your signs on Line {step_num} — "
                            f"when you solve a bracket like $x + a = 0$ by moving the constant across the equals sign, what happens to its sign?"
                        ),
                        error_category="SIGN_ERROR",
                    )
                )
                prev_line_raw = u_line
                prev_line_quad_roots = line_roots
                continue

            ref_prev = prev_line_raw if prev_line_raw is not None else prev_valid_raw
            fb, err_cat = _classify_error_with_fallback(
                u_line,
                ordered_targets,
                previous_valid_raw=ref_prev,
                step_number=step_num,
                fallback_msg=(
                    f"Check Line {step_num} carefully — do your factors or roots match the quadratic equation?"
                ),
            )
            diagnostics.append(
                LineDiagnostic(
                    line_index=idx,
                    step_number=step_num,
                    submitted_line=u_line,
                    status="incorrect",
                    feedback_sa_latex=fb,
                    error_category=err_cat,
                )
            )
            prev_line_raw = u_line
            prev_line_quad_roots = line_roots
            continue

        # Branch 2: Linear / general equation multi-line steps
        if is_equation_task and target_root is not None:
            cleaned = _strip_math_decorations(u_line)
            line_root: sympy.Expr | None = None
            is_isolated_final = False
            parsed_ok = False

            if "=" in cleaned:
                sides = _parse_equation_sides(cleaned)
                if sides is not None:
                    parsed_ok = True
                    rp = _extract_single_var_linear_root_any(sides[0], sides[1])
                    if rp is not None:
                        line_root = rp[1]
                    is_isolated_final = _is_trivial_solved_equation(sides[0], sides[1])
                    if is_isolated_final:
                        val_e = sides[1] if sides[0] == x_sym else sides[0]
                        simp_ok, _ = _is_simplified_numeric_root(val_e)
                        is_isolated_final = simp_ok
            else:
                val_e = _safe_parse_expr(cleaned)
                if val_e is not None and not val_e.free_symbols:
                    parsed_ok = True
                    line_root = sympy.simplify(val_e.doit())
                    simp_ok, _ = _is_simplified_numeric_root(val_e)
                    is_isolated_final = simp_ok

            if not parsed_ok or line_root is None:
                first_error_seen = True
                diagnostics.append(
                    LineDiagnostic(
                        line_index=idx,
                        step_number=step_num,
                        submitted_line=u_line,
                        status="incorrect",
                        feedback_sa_latex=(
                            f"Check the symbols on Line {step_num} — write a balanced equation with one '=' sign."
                        ),
                        error_category="SYNTAX_ERROR",
                    )
                )
                prev_line_raw = u_line
                prev_line_root = None
                continue

            if _exprs_equivalent(line_root, target_root):
                if is_last_line and not is_isolated_final:
                    diagnostics.append(
                        LineDiagnostic(
                            line_index=idx,
                            step_number=step_num,
                            submitted_line=u_line,
                            status="incomplete",
                            feedback_sa_latex=(
                                f"Line {step_num} is equivalent, but isolate the variable and simplify completely on your final line."
                            ),
                            error_category=None,
                        )
                    )
                else:
                    msg = (
                        "Line 1 is correct — good setup."
                        if idx == 0
                        else f"Line {step_num} is mathematically equivalent — nice work."
                    )
                    diagnostics.append(
                        LineDiagnostic(
                            line_index=idx,
                            step_number=step_num,
                            submitted_line=u_line,
                            status="correct",
                            feedback_sa_latex=msg,
                            error_category=None,
                        )
                    )
                prev_valid_raw = u_line
                prev_line_raw = u_line
                prev_line_root = line_root
                continue

            if (
                first_error_seen
                and prev_line_root is not None
                and _exprs_equivalent(line_root, prev_line_root)
            ):
                diagnostics.append(
                    LineDiagnostic(
                        line_index=idx,
                        step_number=step_num,
                        submitted_line=u_line,
                        status="carry_through",
                        feedback_sa_latex=(
                            "This line follows correctly from your previous line — fix the earlier error first."
                        ),
                        error_category=None,
                    )
                )
                prev_line_raw = u_line
                prev_line_root = line_root
                continue

            first_error_seen = True
            ref_prev = prev_line_raw if prev_line_raw is not None else prev_valid_raw
            fb, err_cat = _classify_error_with_fallback(
                u_line,
                ordered_targets,
                previous_valid_raw=ref_prev,
                step_number=step_num,
                fallback_msg=(
                    f"Check Line {step_num} — how did you balance both sides of the equation from the previous step?"
                    if idx > 0
                    else "Check Line 1 — how did you rewrite the given equation on both sides of '='?"
                ),
            )
            diagnostics.append(
                LineDiagnostic(
                    line_index=idx,
                    step_number=step_num,
                    submitted_line=u_line,
                    status="incorrect",
                    feedback_sa_latex=fb,
                    error_category=err_cat,
                )
            )
            prev_line_raw = u_line
            prev_line_root = line_root
            continue

        # Branch 3: Algebraic / expression multi-line steps
        u_expr, u_val_str = _extract_alg_expr_from_line(
            u_line, is_alg_multiline=is_alg_multiline
        )
        if u_expr is None:
            first_error_seen = True
            diagnostics.append(
                LineDiagnostic(
                    line_index=idx,
                    step_number=step_num,
                    submitted_line=u_line,
                    status="incorrect",
                    feedback_sa_latex=(
                        f"Check the mathematical symbols on Line {step_num} — "
                        f"did you finish typing every term and operator?"
                    ),
                    error_category="SYNTAX_ERROR",
                )
            )
            prev_line_raw = u_line
            prev_line_expr = None
            continue

        if target_alg_expr is not None and _exprs_equivalent(u_expr, target_alg_expr):
            if is_last_line and is_alg_multiline:
                form_ok, form_msg = _check_alg_final_form(u_expr, u_val_str, task_id)
                if not form_ok:
                    diagnostics.append(
                        LineDiagnostic(
                            line_index=idx,
                            step_number=step_num,
                            submitted_line=u_line,
                            status="incomplete",
                            feedback_sa_latex=(
                                form_msg
                                or f"Line {step_num} is equivalent, but simplify or factorise it completely on your final line."
                            ),
                            error_category=None,
                        )
                    )
                    prev_valid_raw = u_val_str
                    prev_line_raw = u_val_str
                    prev_line_expr = u_expr
                    continue
            msg = (
                "Line 1 is correct — good setup."
                if idx == 0
                else f"Line {step_num} is mathematically equivalent — nice work."
            )
            diagnostics.append(
                LineDiagnostic(
                    line_index=idx,
                    step_number=step_num,
                    submitted_line=u_line,
                    status="correct",
                    feedback_sa_latex=msg,
                    error_category=None,
                )
            )
            prev_valid_raw = u_val_str
            prev_line_raw = u_val_str
            prev_line_expr = u_expr
            continue

        if (
            first_error_seen
            and prev_line_expr is not None
            and _exprs_equivalent(u_expr, prev_line_expr)
        ):
            diagnostics.append(
                LineDiagnostic(
                    line_index=idx,
                    step_number=step_num,
                    submitted_line=u_line,
                    status="carry_through",
                    feedback_sa_latex=(
                        "This line follows correctly from your previous line — fix the earlier error first."
                    ),
                    error_category=None,
                )
            )
            prev_line_raw = u_val_str
            prev_line_expr = u_expr
            continue

        first_error_seen = True
        ref_prev = prev_line_raw if prev_line_raw is not None else prev_valid_raw
        fb, err_cat = _classify_error_with_fallback(
            u_val_str,
            ordered_targets,
            previous_valid_raw=ref_prev,
            step_number=step_num,
            fallback_msg=(
                f"Check Line {step_num} carefully — how does this step follow from the line before it?"
                if idx > 0
                else "Check Line 1 carefully — how did you set up this first step from the given expression?"
            ),
        )
        diagnostics.append(
            LineDiagnostic(
                line_index=idx,
                step_number=step_num,
                submitted_line=u_line,
                status="incorrect",
                feedback_sa_latex=fb,
                error_category=err_cat,
            )
        )
        prev_line_raw = u_val_str
        prev_line_expr = u_expr

    return diagnostics
