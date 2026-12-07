"""Shared SymPy primitives and deterministic helpers for Grade 9 Algebraic Fractions (gr9_alg_010–013).

Provides modular, tested utilities shared across all four Wave 3E generators:
- Reduced-form & factored-cancellation checks (no residual numeric HCF or common polynomial factor).
- Sign-change normalisation & equivalence (e.g. ``-x - 3`` == ``-(x + 3)``,
  ``-(x + 2)/(x - 3)`` == ``(-x - 2)/(x - 3)`` == ``(x + 2)/(3 - x)``).
- Domain restriction computation and SA CAPS LaTeX formatting (``x \\neq a``).
- Monomial and simple binomial LCD construction (preserving factored denominators on ``gr9_alg_013``).
- Degeneracy guards and deterministic slot/pool selection helpers for 200+ collision-free seeds.
"""

from __future__ import annotations

import math
import random
from collections.abc import Sequence
from typing import Any

import sympy
from app.notation.ast_forms import (
    _flatten_mul_factors,
    _split_unevaluated_fraction,
    is_completely_factored_ast,
    is_simplified_rational_ast,
)
from app.notation.sa_lexer import parse_sa_input


def _parse_expr(expr_or_str: sympy.Expr | str) -> sympy.Expr:
    """Parse an SA math string or return a SymPy Expr directly (preserving unevaluated AST)."""
    if isinstance(expr_or_str, sympy.Expr):
        return expr_or_str
    parsed = parse_sa_input(expr_or_str.strip().strip("$"), expected_arity=1, allow_decimal_point=True)
    if parsed.is_format_intercept or not parsed.parsed_items:
        raise ValueError(f"Could not parse algebraic expression: {expr_or_str!r}")
    return parsed.parsed_items[0]


# ---------------------------------------------------------------------------
# 1. Reduced-Form & Factored-Cancellation Checks
# ---------------------------------------------------------------------------


def has_residual_common_factor(
    num_expr: sympy.Expr | str,
    den_expr: sympy.Expr | str,
) -> bool:
    """Return True if ``num_expr`` and ``den_expr`` share a non-trivial numeric HCF or polynomial factor."""
    num = sympy.expand(_parse_expr(num_expr).doit())
    den = sympy.expand(_parse_expr(den_expr).doit())
    if den == 0:
        raise ValueError("Denominator cannot be identically zero.")
    if not num.free_symbols and not den.free_symbols:
        if isinstance(num, sympy.Integer) and isinstance(den, sympy.Integer):
            return abs(int(den)) == 1 or math.gcd(abs(int(num)), abs(int(den))) > 1
        return False
    gcd_expr = sympy.gcd(num, den)
    return bool(
        gcd_expr.free_symbols
        or (isinstance(gcd_expr, sympy.Integer) and abs(int(gcd_expr)) > 1)
    )


def assert_reduced_fraction(
    num_expr: sympy.Expr | str,
    den_expr: sympy.Expr | str,
    *,
    context: str = "",
) -> None:
    """Assert that ``num_expr / den_expr`` has no residual numeric or algebraic common factor."""
    if has_residual_common_factor(num_expr, den_expr):
        prefix = f"[{context}] " if context else ""
        raise ValueError(
            f"{prefix}Residual common factor detected between numerator {num_expr!r} and denominator {den_expr!r}."
        )


def is_reduced_algebraic_fraction(
    expr_or_str: sympy.Expr | str,
    *,
    require_expanded_numerator: bool = False,
) -> tuple[bool, str | None]:
    """Validate that an algebraic fraction (or polynomial result) is in completely reduced AST form."""
    try:
        raw_expr = _parse_expr(expr_or_str)
    except ValueError as exc:
        return False, str(exc)
    return is_simplified_rational_ast(
        raw_expr,
        require_expanded_numerator=require_expanded_numerator,
    )


# ---------------------------------------------------------------------------
# 2. Sign-Change Normalisation & Equivalence
# ---------------------------------------------------------------------------


def is_sign_change_pair(
    binom_a: sympy.Expr | str,
    binom_b: sympy.Expr | str,
) -> bool:
    """Return True iff ``binom_a`` and ``binom_b`` are exact non-zero additive opposites (e.g. ``a - x`` and ``x - a``)."""
    ea = sympy.expand(_parse_expr(binom_a).doit())
    eb = sympy.expand(_parse_expr(binom_b).doit())
    if ea == 0 or eb == 0:
        return False
    return bool(sympy.simplify(ea + eb) == 0)


def format_sign_change_rewrite(const_a: int, var: str = "x") -> str:
    """Return canonical sign-change rewrite ``-(x - a)`` for reversed binomial ``a - x``."""
    return f"-({var} - {const_a})"


def normalize_sign_change_equivalence(
    expr_a: sympy.Expr | str,
    expr_b: sympy.Expr | str,
) -> bool:
    """Return True iff two algebraic expressions/fractions are mathematically equivalent under sign-change placements.

    Handles equivalent placements such as ``-x - 3``, ``-(x + 3)``, ``(-x - 3)``,
    and ``-(x + 2)/(x - 3)`` vs ``(-x - 2)/(x - 3)`` vs ``(x + 2)/(3 - x)``.
    """
    try:
        ea = _parse_expr(expr_a).doit()
        eb = _parse_expr(expr_b).doit()
        return bool(sympy.simplify(sympy.cancel(ea - eb)) == 0)
    except Exception:
        return False


# ---------------------------------------------------------------------------
# 3. Domain Restriction Helper (x != a)
# ---------------------------------------------------------------------------


def find_excluded_values(
    denominators: Sequence[sympy.Expr | str],
    *,
    var: str = "x",
) -> list[sympy.Expr]:
    """Solve every original uncancelled denominator == 0 and return sorted unique excluded values."""
    sym = sympy.Symbol(var)
    roots: set[sympy.Expr] = set()
    for raw_den in denominators:
        den_expr = sympy.expand(_parse_expr(raw_den).doit())
        if den_expr == 0:
            raise ValueError(f"Degenerate identically-zero denominator: {raw_den!r}")
        if sym not in den_expr.free_symbols:
            continue
        for sol in sympy.solve(sympy.Eq(den_expr, 0), sym):
            if sol.is_real is not False:
                roots.add(sympy.simplify(sol))
    return sorted(roots, key=lambda v: float(sympy.N(v)))


def format_restrictions_latex(
    excluded_values: Sequence[int | sympy.Expr],
    *,
    var: str = "x",
) -> str:
    """Format excluded values cleanly in SA CAPS notation (e.g. ``x \\neq 0, \\pm 3, -2``)."""
    vals = [sympy.nsimplify(v) for v in excluded_values]
    seen: set[sympy.Expr] = set()
    tokens: list[str] = []

    # Group 0 first, then +/- pairs, then remaining values
    val_set = set(vals)
    if sympy.Integer(0) in val_set:
        tokens.append("0")
        seen.add(sympy.Integer(0))

    for v in vals:
        if v in seen:
            continue
        if v != 0 and (-v) in val_set:
            pos = abs(v)
            tokens.append(rf"\pm {sympy.latex(pos)}")
            seen.add(pos)
            seen.add(-pos)
        else:
            tokens.append(sympy.latex(v))
            seen.add(v)

    if not tokens:
        return ""
    return rf"{var} \neq {', '.join(tokens)}"


def verify_restrictions(
    denominators: Sequence[sympy.Expr | str],
    expected_values: Sequence[int | sympy.Expr],
    *,
    var: str = "x",
) -> bool:
    """Return True iff the excluded values from ``denominators`` exactly match ``expected_values``."""
    actual = set(find_excluded_values(denominators, var=var))
    expected = {sympy.nsimplify(v) for v in expected_values}
    return actual == expected


# ---------------------------------------------------------------------------
# 4. Monomial & Simple Binomial LCD Helpers
# ---------------------------------------------------------------------------


def monomial_lcd(
    den1: tuple[int, int],
    den2: tuple[int, int],
) -> tuple[int, int]:
    """Compute exact monomial LCD ``(lcm_coeff, max_power)`` for ``(c1, p1)`` and ``(c2, p2)``."""
    c1, p1 = int(den1[0]), int(den1[1])
    c2, p2 = int(den2[0]), int(den2[1])
    if c1 <= 0 or c2 <= 0 or p1 < 0 or p2 < 0:
        raise ValueError(f"Monomial denominators must have positive coefficients and non-negative powers: {den1}, {den2}")
    return math.lcm(c1, c2), max(p1, p2)


def monomial_lcd_expr(
    den1: sympy.Expr | str,
    den2: sympy.Expr | str,
) -> tuple[sympy.Expr, sympy.Expr, sympy.Expr]:
    """Return ``(lcd, mult1, mult2)`` for two monomial algebraic denominators."""
    e1 = sympy.expand(_parse_expr(den1).doit())
    e2 = sympy.expand(_parse_expr(den2).doit())
    if e1 == 0 or e2 == 0:
        raise ValueError("Monomial denominators cannot be zero.")
    lcd = sympy.lcm(e1, e2)
    mult1 = sympy.simplify(lcd / e1)
    mult2 = sympy.simplify(lcd / e2)
    return lcd, mult1, mult2


def simple_binomial_lcd(
    den1: sympy.Expr | str,
    den2: sympy.Expr | str,
    *,
    var: str = "x",
) -> tuple[sympy.Expr, sympy.Expr, sympy.Expr, bool]:
    """Construct the smallest factored LCD for simple linear binomial denominators.

    Returns ``(lcd_factored, mult1, mult2, has_shared_or_opposite_factor)`` where
    ``lcd_factored`` preserves factored form (e.g. ``(x + 2)*(x - 1)`` or ``2*(x - 3)``
    or ``(x - 4)`` when ``den2 == 4 - x`` is an opposite sign-change denominator).
    """
    sym = sympy.Symbol(var)
    e1 = sympy.expand(_parse_expr(den1).doit())
    e2 = sympy.expand(_parse_expr(den2).doit())
    if e1 == 0 or e2 == 0:
        raise ValueError("Binomial denominators cannot be zero.")

    p1 = sympy.Poly(e1, sym, domain="ZZ")
    p2 = sympy.Poly(e2, sym, domain="ZZ")
    c1, f1_list = p1.factor_list()
    c2, f2_list = p2.factor_list()

    # Normalise leading coefficient of each linear factor to positive (captures sign-change a - x = -(x - a))
    def _normalise(content: Any, flist: list[tuple[sympy.Poly, int]]) -> tuple[int, list[tuple[sympy.Expr, int]]]:
        sign = 1 if int(content) >= 0 else -1
        abs_c = abs(int(content))
        norm_factors: list[tuple[sympy.Expr, int]] = []
        for poly_f, exp in flist:
            expr_f = poly_f.as_expr()
            if int(poly_f.LC()) < 0:
                expr_f = sympy.expand(-expr_f)
                if exp % 2 == 1:
                    sign = -sign
            norm_factors.append((expr_f, int(exp)))
        return sign * abs_c, norm_factors

    sc1, nf1 = _normalise(c1, f1_list)
    sc2, nf2 = _normalise(c2, f2_list)

    lcd_coeff = math.lcm(abs(sc1), abs(sc2))
    factor_powers: dict[sympy.Expr, int] = {}
    for f_expr, exp in nf1 + nf2:
        factor_powers[f_expr] = max(factor_powers.get(f_expr, 0), exp)

    # Preserve input order of distinct factors in the unevaluated factored LCD product
    ordered_factors: list[sympy.Expr] = []
    if lcd_coeff > 1:
        ordered_factors.append(sympy.Integer(lcd_coeff))
    seen_f: set[sympy.Expr] = set()
    for f_expr, _ in nf1 + nf2:
        if f_expr in seen_f:
            continue
        seen_f.add(f_expr)
        exp = factor_powers[f_expr]
        ordered_factors.append(f_expr if exp == 1 else sympy.Pow(f_expr, sympy.Integer(exp), evaluate=False))

    lcd_factored = (
        ordered_factors[0]
        if len(ordered_factors) == 1
        else sympy.Mul(*ordered_factors, evaluate=False)
    )
    mult1 = sympy.simplify(sympy.cancel(lcd_factored / e1))
    mult2 = sympy.simplify(sympy.cancel(lcd_factored / e2))
    shared_or_opp = bool({f for f, _ in nf1} & {f for f, _ in nf2})
    return lcd_factored, mult1, mult2, shared_or_opp


def has_factored_binomial_denominator(
    expr_or_str: sympy.Expr | str,
    *,
    require_multi_factor: bool = True,
) -> tuple[bool, str | None]:
    """Check that a fraction preserves its factored binomial denominator (used by ``gr9_alg_013``).

    Accepts any commutative order of denominator factors (e.g. ``(x - 1)(x + 2)`` or ``2(x - 3)``),
    while rejecting expanded denominators like ``x^2 + x - 2`` or ``2x - 6``.
    """
    try:
        raw_expr = _parse_expr(expr_or_str)
    except ValueError as exc:
        return False, str(exc)

    if isinstance(raw_expr, sympy.Add):
        return False, "Write the answer as a single fraction with a factored denominator."

    _, den_factors = _split_unevaluated_fraction(raw_expr)
    if not den_factors:
        return False, "Keep the factored denominator underneath your expression."

    den_expr = (
        den_factors[0]
        if len(den_factors) == 1
        else sympy.Mul(*den_factors, evaluate=False)
    )
    if require_multi_factor:
        ok, msg = is_completely_factored_ast(den_expr)
        if not ok:
            return (
                False,
                msg or "Keep the denominator in completely factored form (do not expand the LCD).",
            )
    else:
        for factor in _flatten_mul_factors(den_expr):
            if isinstance(factor, sympy.Add) and factor.free_symbols:
                syms = sorted(factor.free_symbols, key=lambda s: s.name)
                try:
                    poly = sympy.Poly(sympy.expand(factor.doit()), *syms, domain="ZZ")
                    content, flist = poly.factor_list()
                    if abs(int(content)) > 1 or sum(int(e) for _, e in flist) > 1:
                        return False, "Keep the denominator completely factorised."
                except Exception:
                    return False, "Write the denominator in clean factored form."
    return True, None


# ---------------------------------------------------------------------------
# 5. Degeneracy Guards & Deterministic Pool Selection
# ---------------------------------------------------------------------------


def assert_non_degenerate_pool(
    pool: Sequence[Any],
    *,
    min_size: int = 5,
    label: str = "",
) -> None:
    """Guard against empty, duplicate, or low-diversity parameter pools."""
    if len(pool) < min_size:
        raise ValueError(
            f"Degenerate parameter pool '{label}': expected at least {min_size} entries, got {len(pool)}."
        )
    if len(set(pool)) != len(pool):
        raise ValueError(f"Duplicate entries detected in parameter pool '{label}'.")


def select_cycled_slot(
    tier_slots: dict[int, list[tuple[str, str | None]]],
    cognitive_level: int,
    seed: int | None,
    rng: random.Random,
) -> tuple[str, str | None, int]:
    """Deterministically cycle across tier slots with strict occurrence-count incrementing."""
    lvl = max(1, min(4, int(cognitive_level)))
    slots = tier_slots[lvl]
    if seed is None:
        slot = rng.choice(slots)
        return slot[0], slot[1], 0
    idx = (seed - 1) % len(slots)
    slot = slots[idx]
    occ = (seed - 1) // len(slots) * slots.count(slot) + slots[:idx].count(slot)
    return slot[0], slot[1], occ


def find_task_by_id(
    spec: dict[str, Any],
    task_id: str,
    node_id: str,
) -> dict[str, Any]:
    """Locate a task definition by ``task_id`` inside ``spec['difficulty_ladder']``."""
    for tier in spec["difficulty_ladder"].values():
        for task in tier["tasks"]:
            if task["task_id"] == task_id:
                return task
    raise KeyError(f"Task '{task_id}' not found in {node_id} spec.json")


def pick_from_pool(
    pool: Sequence[Any],
    node_id: str,
    seed: int | None,
    rng: random.Random,
    salt: int,
    occ: int = 0,
) -> Any:
    """Deterministically pick an item from a non-degenerate parameter pool without 5-streak repeats."""
    assert_non_degenerate_pool(pool, min_size=5, label=f"{node_id}:salt={salt}")
    if seed is None:
        return rng.choice(pool)
    order = list(pool)
    random.Random(f"{node_id}:pool:{salt}").shuffle(order)
    return order[(occ + salt) % len(order)]


def fmt_signed_const(val: int) -> str:
    """Format a non-zero integer constant with spaced sign (``+ 3`` or ``- 3``)."""
    return f"+ {val}" if val > 0 else f"- {-val}"


def fmt_signed_x(val: int) -> str:
    """Format a non-zero linear ``x`` term with spaced sign (``+ x``, ``- x``, ``+ 3x``, ``- 3x``)."""
    if val == 1:
        return "+ x"
    if val == -1:
        return "- x"
    return f"+ {val}x" if val > 0 else f"- {-val}x"
