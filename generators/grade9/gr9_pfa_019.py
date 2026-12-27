"""Standalone micro-generator for gr9_pfa_019: Parallel and Perpendicular Lines.

Covers a 4-KP Grade 9 CAPS mastery progression using the Stage 0 deterministic
Cartesian Plane Renderer (``kind: "cartesian"`` v1.0):
  - KP 1: Identifying parallel, perpendicular, or neither from pairs of linear
          equations (standard y = mx + c, rearranged 2y = 4x - 6 / ax + by = c,
          and horizontal/vertical special-line pairs) and identifying parallel
          or perpendicular labelled lines (A, B, C) on a Cartesian plane
  - KP 2: Finding parallel or perpendicular gradients (integers and clean
          fractions) from standard or rearranged equations, and solving for an
          unknown gradient parameter k
  - KP 3: Determining the equation of a line parallel to a given line (from an
          equation, a validated Cartesian diagram, or a special horizontal /
          vertical line) passing through a given point P(x_1 ; y_1)
  - KP 4: Determining the equation of a line perpendicular to a given line
          (from an equation, two points A and B, a validated Cartesian diagram,
          or a special horizontal/vertical line) passing through P(x_1 ; y_1)
"""

from __future__ import annotations

import copy
import random
from decimal import Decimal
from fractions import Fraction
from functools import lru_cache
from typing import Any

from app.curriculum.loader import NodeRecord
from app.generators.base import (
    GeneratedProblemBundle,
    InteractiveWorkedExample,
    QuestionGenerator,
    SocraticStepServerOnly,
    WorkedExampleStep,
)
from app.generators.registry import register_node_generator
from app.generators.spec_engine import load_node_spec
from app.notation.ast_forms import RequiredASTForm

from generators.grade9._cartesian import (
    build_cartesian_spec,
    format_sa_coord,
    format_sa_number,
    make_cartesian_line,
    make_cartesian_point,
)
from generators.grade9._cartesian_layout import validate_cartesian_spec
from generators.grade9._common import (
    build_mc_options,
    build_spec_bundle,
    dec,
    make_rng,
)

NODE_ID = "gr9_pfa_019"

_RULE_SUMMARY_BY_KP: dict[int, str] = {
    1: (
        "**Identifying Parallel, Perpendicular, or Neither:**\n"
        "1. Rearrange each equation into standard form $y = mx + c$ on paper before reading its gradient.\n"
        "2. **Parallel lines** have equal gradients ($m_1 = m_2$, with $c_1 \\neq c_2$), or both are vertical ($x = k_1$ and $x = k_2$).\n"
        "3. **Perpendicular lines** satisfy $m_1 \\times m_2 = -1$, or consist of one horizontal line ($y = c$) and one vertical line ($x = k$)."
    ),
    2: (
        "**Finding Parallel/Perpendicular Gradients and Unknown $k$:**\n"
        "1. Isolate $y$ in $y = mx + c$ form to read the gradient $m_1$ accurately.\n"
        "2. For a **parallel** line, keep $m_2 = m_1$; for a **perpendicular** line, take the negative reciprocal ($m_1 \\times m_2 = -1$).\n"
        "3. When solving for an unknown parameter $k$, set up $m_1 = m_2$ or $m_1 \\times m_2 = -1$ and solve with one equals sign per line."
    ),
    3: (
        "**Determining the Equation of a Parallel Line Through a Point:**\n"
        "1. Identify $m_1$ from the reference line (rearranging to $y = mx + c$ or calculating from two marked grid points) and set $m_2 = m_1$.\n"
        "2. Substitute $m_2$ and the given point $P(x_1\\ ;\\ y_1)$ into $y = mx + c$ to solve for $c$ on paper.\n"
        "3. For special lines: a line parallel to $y = c_1$ through $(a\\ ;\\ b)$ is $y = b$; a line parallel to $x = k_1$ through $(a\\ ;\\ b)$ is $x = a$."
    ),
    4: (
        "**Determining the Equation of a Perpendicular Line Through a Point:**\n"
        "1. Find $m_1$ from the reference line (equation, two points, or graph) and compute $m_2 = -\\dfrac{1}{m_1}$ so that $m_1 \\times m_2 = -1$.\n"
        "2. Substitute $m_2$ and $P(x_1\\ ;\\ y_1)$ into $y = mx + c$ to solve for $c$ with one equals sign per line.\n"
        "3. For special lines: a line perpendicular to horizontal $y = c_1$ through $(a\\ ;\\ b)$ is vertical $x = a$, and a line perpendicular to vertical $x = k_1$ is horizontal $y = b$."
    ),
}

_TIER_SLOTS: dict[int, list[tuple[str, str]]] = {
    1: [
        ("pfa_par_perp_classify", "classify_standard_pair"),
        ("pfa_par_perp_classify", "classify_rearranged_pair"),
        ("pfa_par_perp_classify", "classify_special_pair"),
        ("pfa_par_perp_graph_match", "graph_identify_par_perp"),
    ],
    2: [
        ("pfa_par_perp_gradient_and_k", "grad_from_standard_eq"),
        ("pfa_par_perp_gradient_and_k", "grad_from_rearranged_eq"),
        ("pfa_par_perp_gradient_and_k", "solve_unknown_k"),
    ],
    3: [
        ("pfa_eq_parallel_line", "parallel_from_eq"),
        ("pfa_eq_parallel_line", "parallel_from_diagram"),
        ("pfa_eq_parallel_line", "parallel_special_line"),
    ],
    4: [
        ("pfa_eq_perpendicular_line", "perp_from_eq"),
        ("pfa_eq_perpendicular_line", "perp_from_two_points"),
        ("pfa_eq_perpendicular_line", "perp_from_diagram"),
        ("pfa_eq_perpendicular_line", "perp_special_line"),
    ],
}


# ---------------------------------------------------------------------------
# SA CAPS Formatting Helpers (Decimal + Fraction, Zero Raw Python round())
# ---------------------------------------------------------------------------


def _frac_to_dec(frac: Fraction) -> Decimal:
    return dec(frac.numerator) / dec(frac.denominator)


def _is_terminating_sa(frac: Fraction) -> bool:
    return frac.denominator in (1, 2, 4, 5)


def _frac_to_sa_str(frac: Fraction) -> str:
    """Canonical SA CAPS scalar string: integer, terminating comma decimal, or simplified fraction."""
    if frac.denominator == 1:
        return str(frac.numerator)
    if _is_terminating_sa(frac):
        return format_sa_number(_frac_to_dec(frac), max_decimals=2)
    return f"{frac.numerator}/{frac.denominator}"


def _frac_to_dfrac_latex(frac: Fraction) -> str:
    if frac.denominator == 1:
        return str(frac.numerator)
    if frac.numerator < 0:
        return f"-\\dfrac{{{abs(frac.numerator)}}}{{{frac.denominator}}}"
    return f"\\dfrac{{{frac.numerator}}}{{{frac.denominator}}}"


def _frac_to_sa_latex(frac: Fraction) -> str:
    if frac.denominator == 1:
        return str(frac.numerator)
    if _is_terminating_sa(frac):
        return _frac_to_sa_str(frac).replace(",", "{,}")
    return _frac_to_dfrac_latex(frac)


def _format_eq_canonical(m: Fraction, c: Fraction) -> str:
    """Canonical SA CAPS linear equation string accepted by grade_symbolic_exact."""
    if m == 0:
        return f"y = {_frac_to_sa_str(c)}"
    if m == 1:
        mx_part = "x"
    elif m == -1:
        mx_part = "-x"
    elif _is_terminating_sa(m):
        mx_part = f"{_frac_to_sa_str(m)}x"
    elif m < 0:
        mx_part = f"-({abs(m.numerator)}/{m.denominator})x"
    else:
        mx_part = f"({m.numerator}/{m.denominator})x"

    if c == 0:
        return f"y = {mx_part}"
    if c > 0:
        return f"y = {mx_part} + {_frac_to_sa_str(c)}"
    return f"y = {mx_part} - {_frac_to_sa_str(abs(c))}"


def _format_eq_rhs_canonical(m: Fraction, c: Fraction) -> str:
    full = _format_eq_canonical(m, c)
    return full.split("=", 1)[1].strip()


def _format_eq_latex(m: Fraction, c: Fraction) -> str:
    """Clean LaTeX linear equation string with SA decimal commas '{,}' or \\dfrac."""
    if m == 0:
        return f"y = {_frac_to_sa_latex(c)}"
    if m == 1:
        mx_part = "x"
    elif m == -1:
        mx_part = "-x"
    else:
        mx_part = f"{_frac_to_sa_latex(m)}x"

    if c == 0:
        return f"y = {mx_part}"
    if c > 0:
        return f"y = {mx_part} + {_frac_to_sa_latex(c)}"
    return f"y = {mx_part} - {_frac_to_sa_latex(abs(c))}"


def _format_eq_diagram_label(m: Fraction, c: Fraction) -> str:
    """Diagram label string (SA comma decimals or parenthesised fractions, zero Anglo dots)."""
    return _format_eq_canonical(m, c)


def _format_rearranged_eq_latex(m: Fraction, c: Fraction, style: str, mult: int = 2) -> str:
    """Format y = mx + c in rearranged form: 'by_eq_ax_c' (e.g. 2y = 4x - 6) or 'ax_by_eq_d' (e.g. 2x + y = 5)."""
    # Clear denominators using lcm-like product with mult
    den = m.denominator
    if c.denominator != 1:
        den = den * c.denominator if den != c.denominator else den
    by = den * (mult if den == 1 else 1)
    ax_rhs = int(m * by)  # by * y = ax_rhs * x + d_rhs
    d_rhs = int(c * by)

    def _term(coeff: int, var: str, first: bool = True) -> str:
        if coeff == 0:
            return ""
        sign = "" if first and coeff > 0 else (" - " if not first and coeff < 0 else (" + " if not first else "-"))
        mag = abs(coeff)
        body = var if mag == 1 else f"{mag}{var}"
        return f"{sign}{body}"

    if style == "by_eq_ax_c":
        lhs = f"{by}y" if by != 1 else "y"
        rhs_x = _term(ax_rhs, "x", first=True)
        if d_rhs == 0:
            rhs = rhs_x
        elif d_rhs > 0:
            rhs = f"{rhs_x} + {d_rhs}"
        else:
            rhs = f"{rhs_x} - {abs(d_rhs)}"
        return f"{lhs} = {rhs}"

    # style == "ax_by_eq_d": move x term to LHS -> (-ax_rhs)x + by*y = d_rhs
    # Keep leading x coefficient positive when possible
    lhs_x_coeff = -ax_rhs
    lhs_y_coeff = by
    rhs_const = d_rhs
    if lhs_x_coeff < 0:
        lhs_x_coeff = -lhs_x_coeff
        lhs_y_coeff = -lhs_y_coeff
        rhs_const = -rhs_const
    lhs = _term(lhs_x_coeff, "x", first=True) + _term(lhs_y_coeff, "y", first=False)
    return f"{lhs} = {rhs_const}"


def _sa_coord_latex(x_val: int | Fraction, y_val: int | Fraction) -> str:
    xs = str(x_val) if isinstance(x_val, int) else _frac_to_sa_latex(x_val)
    ys = str(y_val) if isinstance(y_val, int) else _frac_to_sa_latex(y_val)
    return f"({xs}\\ ;\\ {ys})"


def _bracket_neg(val: int | Fraction) -> str:
    s = str(val) if isinstance(val, int) else _frac_to_sa_latex(val)
    if val < 0:
        return f"({s})"
    return s


def _perp_setup_latex(m1: Fraction) -> str:
    """Unsimplified LaTeX setup for m2 = -1 / m1 that evaluates exactly without spoiling '-1/3'."""
    if m1.denominator == 1:
        return f"(-1) \\times \\dfrac{{1}}{{{_bracket_neg(m1.numerator)}}}"
    return f"-1 \\div {_bracket_neg(m1)}"


def _make_axes_config(x_tick_step: int = 1, y_tick_step: int = 1) -> dict[str, Any]:
    return {
        "xLabel": "x",
        "yLabel": "y",
        "originLabel": "0",
        "arrows": True,
        "showGrid": True,
        "showMinorGrid": False,
        "showTickLabels": True,
        "tickLabelHalo": True,
        "xTickStep": x_tick_step,
        "yTickStep": y_tick_step,
    }


def _compute_tight_domain(points: list[tuple[int, int]]) -> dict[str, int]:
    xs = [p[0] for p in points] + [0]
    ys = [p[1] for p in points] + [0]
    x_min = min(-4, min(xs) - 1)
    x_max = max(4, max(xs) + 1)
    y_min = min(-4, min(ys) - 1)
    y_max = max(4, max(ys) + 1)
    x_step = 1 if (x_max - x_min) <= 10 else 2
    y_step = 1 if (y_max - y_min) <= 10 else 2
    return {
        "xMin": x_min,
        "xMax": x_max,
        "yMin": y_min,
        "yMax": y_max,
        "xStep": x_step,
        "yStep": y_step,
    }


def _safe_build_pair_diagram(
    *,
    domain: dict[str, int],
    lines: list[dict[str, Any]],
    points: list[dict[str, Any]],
    alt_text: str,
) -> dict[str, Any]:
    """Build a Cartesian diagram and fall back cleanly to unlabelled lines if needed for zero collisions."""
    axes = _make_axes_config(domain["xStep"], domain["yStep"])
    spec = build_cartesian_spec(
        domain=domain,
        axes=axes,
        lines=lines,
        points=points,
        alt_text=alt_text,
    )
    if validate_cartesian_spec(spec) == []:
        return spec

    # Fallback: widen domain by 1 unit on all sides
    wider = {
        "xMin": domain["xMin"] - 1,
        "xMax": domain["xMax"] + 1,
        "yMin": domain["yMin"] - 1,
        "yMax": domain["yMax"] + 1,
        "xStep": 2 if (domain["xMax"] - domain["xMin"] + 2) > 10 else 1,
        "yStep": 2 if (domain["yMax"] - domain["yMin"] + 2) > 10 else 1,
    }
    rebuilt_lines: list[dict[str, Any]] = []
    for ln in lines:
        if ln.get("verticalX") is not None:
            rebuilt_lines.append(
                make_cartesian_line(
                    ln["id"],
                    domain=wider,
                    vertical_x=ln["verticalX"],
                    label=ln.get("label"),
                    style=ln.get("style", "solid"),
                    color_role=ln.get("colorRole", "primary"),
                )
            )
        else:
            rebuilt_lines.append(
                make_cartesian_line(
                    ln["id"],
                    domain=wider,
                    slope=ln["slope"],
                    y_intercept=ln["yIntercept"],
                    label=ln.get("label"),
                    style=ln.get("style", "solid"),
                    color_role=ln.get("colorRole", "primary"),
                )
            )
    spec_wide = build_cartesian_spec(
        domain=wider,
        axes=_make_axes_config(wider["xStep"], wider["yStep"]),
        lines=rebuilt_lines,
        points=points,
        alt_text=alt_text,
    )
    if validate_cartesian_spec(spec_wide) == []:
        return spec_wide

    # Second fallback: shorten line labels to L1 / L2 while preserving all points
    short_lines: list[dict[str, Any]] = []
    for idx, ln in enumerate(rebuilt_lines, start=1):
        short_lbl = ln.get("label") if ln.get("label") in ("A", "B", "C") else f"L{idx}"
        if ln.get("verticalX") is not None:
            short_lines.append(
                make_cartesian_line(
                    ln["id"],
                    domain=wider,
                    vertical_x=ln["verticalX"],
                    label=short_lbl,
                    style=ln.get("style", "solid"),
                    color_role=ln.get("colorRole", "primary"),
                )
            )
        else:
            short_lines.append(
                make_cartesian_line(
                    ln["id"],
                    domain=wider,
                    slope=ln["slope"],
                    y_intercept=ln["yIntercept"],
                    label=short_lbl,
                    style=ln.get("style", "solid"),
                    color_role=ln.get("colorRole", "primary"),
                )
            )
    return build_cartesian_spec(
        domain=wider,
        axes=_make_axes_config(wider["xStep"], wider["yStep"]),
        lines=short_lines,
        points=points,
        alt_text=alt_text,
    )


# ---------------------------------------------------------------------------
# Precomputed Deterministic Parameter Pools (Collision-Free & Non-Degenerate)
# ---------------------------------------------------------------------------


@lru_cache(maxsize=1)
def _kp1_graph_match_pool() -> list[dict[str, Any]]:
    """Pre-validated 3-line Cartesian diagrams (lines A, B, C) for KP 1 graph matching."""
    pool: list[dict[str, Any]] = []
    # (m_ref, c_ref, m_neither, c_par, c_perp, c_neither)
    templates = [
        (Fraction(2), Fraction(1), Fraction(-2), Fraction(-2), Fraction(3), Fraction(0)),
        (Fraction(-2), Fraction(1), Fraction(2), Fraction(-3), Fraction(2), Fraction(0)),
        (Fraction(1), Fraction(-2), Fraction(2), Fraction(2), Fraction(1), Fraction(-1)),
        (Fraction(-1), Fraction(2), Fraction(-2), Fraction(-2), Fraction(1), Fraction(0)),
        (Fraction(1, 2), Fraction(1), Fraction(-1, 2), Fraction(-2), Fraction(2), Fraction(0)),
        (Fraction(-1, 2), Fraction(-1), Fraction(1, 2), Fraction(2), Fraction(-2), Fraction(0)),
        (Fraction(3), Fraction(-1), Fraction(-3), Fraction(2), Fraction(1), Fraction(0)),
        (Fraction(-3), Fraction(1), Fraction(3), Fraction(-2), Fraction(-1), Fraction(0)),
    ]
    domain = {"xMin": -5, "xMax": 5, "yMin": -5, "yMax": 5, "xStep": 1, "yStep": 1}
    axes = _make_axes_config(1, 1)
    perms = [
        ("A", "B", "C"),
        ("B", "C", "A"),
        ("C", "A", "B"),
        ("A", "C", "B"),
        ("B", "A", "C"),
        ("C", "B", "A"),
    ]
    for m_ref, c_ref, m_nei, c_par, c_perp, c_nei in templates:
        m_perp = Fraction(-1, 1) / m_ref
        for ask_rel in ("parallel", "perpendicular"):
            for lbl_par, lbl_perp, lbl_nei in perms:
                lines_meta = [
                    (lbl_par, m_ref, c_par, "primary"),
                    (lbl_perp, m_perp, c_perp, "secondary"),
                    (lbl_nei, m_nei, c_nei, "accent"),
                ]
                lines_meta.sort(key=lambda item: item[0])
                c_lines = [
                    make_cartesian_line(
                        f"line_{lbl.lower()}",
                        domain=domain,
                        slope=float(m_v),
                        y_intercept=float(c_v),
                        label=lbl,
                        color_role=role,
                    )
                    for lbl, m_v, c_v, role in lines_meta
                ]
                spec = build_cartesian_spec(
                    domain=domain,
                    axes=axes,
                    lines=c_lines,
                    points=[],
                    alt_text=(
                        "Cartesian plane showing three labelled straight lines A, B, and C "
                        f"for identifying which line is {ask_rel} to {_format_eq_diagram_label(m_ref, c_ref)}."
                    ),
                )
                if validate_cartesian_spec(spec) == []:
                    target_letter = lbl_par if ask_rel == "parallel" else lbl_perp
                    pool.append(
                        {
                            "m_ref": m_ref,
                            "c_ref": c_ref,
                            "m_par": m_ref,
                            "c_par": c_par,
                            "m_perp": m_perp,
                            "c_perp": c_perp,
                            "m_nei": m_nei,
                            "c_nei": c_nei,
                            "ask_rel": ask_rel,
                            "target_letter": target_letter,
                            "lbl_par": lbl_par,
                            "lbl_perp": lbl_perp,
                            "lbl_nei": lbl_nei,
                            "diagram_spec": spec,
                        }
                    )
    return pool


@lru_cache(maxsize=1)
def _kp3_diagram_pool() -> list[dict[str, Any]]:
    """Pre-validated Cartesian diagrams for KP 3 (reference line L with 2 points + point P off L)."""
    pool: list[dict[str, Any]] = []
    candidates = [
        # (m, c1, (x_a, y_a), (x_b, y_b), (px, py))
        (Fraction(2), Fraction(-1), (0, -1), (2, 3), (-2, 1)),
        (Fraction(2), Fraction(1), (0, 1), (1, 3), (2, -1)),
        (Fraction(-2), Fraction(1), (0, 1), (2, -3), (-1, -2)),
        (Fraction(-2), Fraction(-2), (0, -2), (-2, 2), (2, 1)),
        (Fraction(1), Fraction(-2), (0, -2), (3, 1), (-2, 2)),
        (Fraction(-1), Fraction(2), (0, 2), (3, -1), (-2, -1)),
        (Fraction(3), Fraction(-2), (0, -2), (1, 1), (-1, 2)),
        (Fraction(-3), Fraction(1), (0, 1), (1, -2), (-1, -1)),
        (Fraction(1, 2), Fraction(-1), (0, -1), (2, 0), (-2, 2)),
        (Fraction(-1, 2), Fraction(2), (0, 2), (2, 1), (-2, -1)),
        (Fraction(1, 2), Fraction(2), (0, 2), (-2, 1), (2, -1)),
        (Fraction(-1, 2), Fraction(-2), (0, -2), (-2, -1), (2, 2)),
    ]
    for m, c1, pt_a, pt_b, pt_p in candidates:
        c2 = Fraction(pt_p[1]) - m * Fraction(pt_p[0])
        if c2 == c1:
            continue
        domain = _compute_tight_domain([pt_a, pt_b, pt_p])
        axes = _make_axes_config(domain["xStep"], domain["yStep"])
        spec = build_cartesian_spec(
            domain=domain,
            axes=axes,
            lines=[
                make_cartesian_line(
                    "line_ref",
                    domain=domain,
                    slope=float(m),
                    y_intercept=float(c1),
                    label="L",
                    color_role="secondary",
                )
            ],
            points=[
                make_cartesian_point("pt_a", pt_a[0], pt_a[1], label=format_sa_coord(pt_a[0], pt_a[1]), show_coords=True, color_role="secondary"),
                make_cartesian_point("pt_b", pt_b[0], pt_b[1], label=format_sa_coord(pt_b[0], pt_b[1]), show_coords=True, color_role="secondary"),
                make_cartesian_point("pt_p", pt_p[0], pt_p[1], label=f"P{format_sa_coord(pt_p[0], pt_p[1])}", show_coords=True, color_role="accent"),
            ],
            alt_text=(
                f"Cartesian plane showing reference line L through {format_sa_coord(*pt_a)} and "
                f"{format_sa_coord(*pt_b)}, and point P{format_sa_coord(*pt_p)}."
            ),
        )
        if validate_cartesian_spec(spec) == []:
            pool.append(
                {
                    "m1": m,
                    "c1": c1,
                    "m2": m,
                    "c2": c2,
                    "pt_a": pt_a,
                    "pt_b": pt_b,
                    "pt_p": pt_p,
                    "diagram_spec": spec,
                }
            )
    return pool


@lru_cache(maxsize=1)
def _kp4_diagram_pool() -> list[dict[str, Any]]:
    """Pre-validated Cartesian diagrams for KP 4 (reference line L with 2 points + point P)."""
    pool: list[dict[str, Any]] = []
    candidates = [
        # (m1, c1, (x_a, y_a), (x_b, y_b), (px, py)) -> m2 = -1/m1, c2 integer
        (Fraction(2), Fraction(-1), (0, -1), (2, 3), (2, -2)),
        (Fraction(2), Fraction(1), (0, 1), (-2, -3), (2, 2)),
        (Fraction(-2), Fraction(2), (0, 2), (2, -2), (-2, -1)),
        (Fraction(-2), Fraction(-1), (0, -1), (-2, 3), (2, -2)),
        (Fraction(1), Fraction(-2), (0, -2), (3, 1), (-2, 3)),
        (Fraction(1), Fraction(1), (0, 1), (-3, -2), (2, -1)),
        (Fraction(-1), Fraction(2), (0, 2), (3, -1), (-2, -2)),
        (Fraction(-1), Fraction(-1), (0, -1), (-3, 2), (2, 3)),
        (Fraction(1, 2), Fraction(-1), (0, -1), (2, 0), (-1, 3)),
        (Fraction(1, 2), Fraction(1), (0, 1), (-2, 0), (1, -3)),
        (Fraction(-1, 2), Fraction(2), (0, 2), (2, 1), (-1, -3)),
        (Fraction(-1, 2), Fraction(-1), (0, -1), (-2, 0), (1, 3)),
    ]
    for m1, c1, pt_a, pt_b, pt_p in candidates:
        m2 = Fraction(-1, 1) / m1
        c2 = Fraction(pt_p[1]) - m2 * Fraction(pt_p[0])
        domain = _compute_tight_domain([pt_a, pt_b, pt_p])
        axes = _make_axes_config(domain["xStep"], domain["yStep"])
        spec = build_cartesian_spec(
            domain=domain,
            axes=axes,
            lines=[
                make_cartesian_line(
                    "line_ref",
                    domain=domain,
                    slope=float(m1),
                    y_intercept=float(c1),
                    label="L",
                    color_role="secondary",
                )
            ],
            points=[
                make_cartesian_point("pt_a", pt_a[0], pt_a[1], label=format_sa_coord(pt_a[0], pt_a[1]), show_coords=True, color_role="secondary"),
                make_cartesian_point("pt_b", pt_b[0], pt_b[1], label=format_sa_coord(pt_b[0], pt_b[1]), show_coords=True, color_role="secondary"),
                make_cartesian_point("pt_p", pt_p[0], pt_p[1], label=f"P{format_sa_coord(pt_p[0], pt_p[1])}", show_coords=True, color_role="accent"),
            ],
            alt_text=(
                f"Cartesian plane showing reference line L through {format_sa_coord(*pt_a)} and "
                f"{format_sa_coord(*pt_b)}, and point P{format_sa_coord(*pt_p)}."
            ),
        )
        if validate_cartesian_spec(spec) == []:
            pool.append(
                {
                    "m1": m1,
                    "c1": c1,
                    "m2": m2,
                    "c2": c2,
                    "pt_a": pt_a,
                    "pt_b": pt_b,
                    "pt_p": pt_p,
                    "diagram_spec": spec,
                }
            )
    return pool


# ---------------------------------------------------------------------------
# Slot Selection & Parameter Sampling
# ---------------------------------------------------------------------------


def _select_cycled_slot(kp_level: int, seed: int | None, rng: random.Random) -> tuple[str, str]:
    slots = _TIER_SLOTS[kp_level]
    if seed is not None:
        return slots[(seed - 1) % len(slots)]
    return rng.choice(slots)


def _find_task_by_id(spec: dict[str, Any], task_id: str) -> dict[str, Any]:
    for tier in spec.get("difficulty_ladder", {}).values():
        for task in tier.get("tasks", []):
            if task.get("task_id") == task_id:
                return task
    raise KeyError(f"Task '{task_id}' not found in {NODE_ID} spec.json")


def _sample_params(
    task_id: str,
    sub_variant: str,
    seed: int | None,
    rng: random.Random,
) -> dict[str, Any]:
    # ------------------------------------------------------------------
    # KP 1 — Identifying Parallel, Perpendicular, or Neither
    # ------------------------------------------------------------------
    if sub_variant == "classify_standard_pair":
        rel = rng.choice(["parallel", "perpendicular", "neither"])
        m1_choices = [
            Fraction(2), Fraction(-2), Fraction(3), Fraction(-3),
            Fraction(1), Fraction(-1), Fraction(1, 2), Fraction(-1, 2),
            Fraction(2, 3), Fraction(-2, 3), Fraction(3, 2), Fraction(-3, 2),
        ]
        m1 = rng.choice(m1_choices)
        c1 = Fraction(rng.choice([-4, -3, -2, -1, 1, 2, 3, 4]))
        if rel == "parallel":
            m2 = m1
            c2 = Fraction(rng.choice([v for v in (-4, -3, -2, -1, 1, 2, 3, 4) if v != c1]))
        elif rel == "perpendicular":
            m2 = Fraction(-1, 1) / m1
            c2 = Fraction(rng.choice([-4, -3, -2, -1, 0, 1, 2, 3, 4]))
        else:
            # Deliberate traps: same sign reciprocal (1/m1) or negative same (-m1 when |m1| != 1)
            nei_cands = []
            if abs(m1) != 1:
                nei_cands.append(-m1)
                nei_cands.append(Fraction(1, 1) / m1)
            else:
                nei_cands.extend([Fraction(2), Fraction(-2), Fraction(1, 2), Fraction(-1, 2)])
            m2 = rng.choice(nei_cands)
            c2 = Fraction(rng.choice([-3, -2, -1, 1, 2, 3]))
        return {
            "task_id": task_id,
            "sub_variant": sub_variant,
            "rel": rel,
            "m1": m1,
            "c1": c1,
            "m2": m2,
            "c2": c2,
            "ans_display": rel,
        }

    if sub_variant == "classify_rearranged_pair":
        rel = rng.choice(["parallel", "perpendicular", "neither"])
        m1 = rng.choice([Fraction(2), Fraction(-2), Fraction(3), Fraction(-3), Fraction(1, 2), Fraction(-1, 2)])
        c1 = Fraction(rng.choice([-3, -2, -1, 1, 2, 3]))
        if rel == "parallel":
            m2 = m1
            c2 = Fraction(rng.choice([v for v in (-3, -2, -1, 1, 2, 3) if v != c1]))
        elif rel == "perpendicular":
            m2 = Fraction(-1, 1) / m1
            c2 = Fraction(rng.choice([-3, -2, -1, 1, 2, 3]))
        else:
            m2 = rng.choice([-m1, Fraction(1, 1) / m1])
            c2 = Fraction(rng.choice([-3, -2, -1, 1, 2, 3]))
        style2 = rng.choice(["by_eq_ax_c", "ax_by_eq_d"])
        mult2 = rng.choice([2, 3])
        return {
            "task_id": task_id,
            "sub_variant": sub_variant,
            "rel": rel,
            "m1": m1,
            "c1": c1,
            "m2": m2,
            "c2": c2,
            "style2": style2,
            "mult2": mult2,
            "ans_display": rel,
        }

    if sub_variant == "classify_special_pair":
        case = rng.choice(["hh_par", "vv_par", "hv_perp", "vh_perp", "h_slanted_nei", "v_slanted_nei"])
        if case == "hh_par":
            c1 = rng.choice([-4, -3, -2, -1, 1, 2, 3, 4])
            c2 = rng.choice([v for v in (-4, -3, -2, -1, 1, 2, 3, 4) if v != c1])
            return {"task_id": task_id, "sub_variant": sub_variant, "case": case, "rel": "parallel", "val1": c1, "val2": c2, "ans_display": "parallel"}
        if case == "vv_par":
            k1 = rng.choice([-4, -3, -2, -1, 1, 2, 3, 4])
            k2 = rng.choice([v for v in (-4, -3, -2, -1, 1, 2, 3, 4) if v != k1])
            return {"task_id": task_id, "sub_variant": sub_variant, "case": case, "rel": "parallel", "val1": k1, "val2": k2, "ans_display": "parallel"}
        if case in ("hv_perp", "vh_perp"):
            c_v = rng.choice([-4, -3, -2, -1, 1, 2, 3, 4])
            k_v = rng.choice([-4, -3, -2, -1, 1, 2, 3, 4])
            return {"task_id": task_id, "sub_variant": sub_variant, "case": case, "rel": "perpendicular", "val1": c_v, "val2": k_v, "ans_display": "perpendicular"}
        if case == "h_slanted_nei":
            c_v = rng.choice([-3, -2, 1, 2, 3])
            m2 = Fraction(rng.choice([-2, -1, 1, 2]))
            c2 = Fraction(rng.choice([-2, -1, 1, 2]))
            return {"task_id": task_id, "sub_variant": sub_variant, "case": case, "rel": "neither", "val1": c_v, "m2": m2, "c2": c2, "ans_display": "neither"}
        k_v = rng.choice([-3, -2, 1, 2, 3])
        m2 = Fraction(rng.choice([-2, -1, 1, 2]))
        c2 = Fraction(rng.choice([-2, -1, 1, 2]))
        return {"task_id": task_id, "sub_variant": sub_variant, "case": case, "rel": "neither", "val1": k_v, "m2": m2, "c2": c2, "ans_display": "neither"}

    if sub_variant == "graph_identify_par_perp":
        pool = _kp1_graph_match_pool()
        chosen = copy.deepcopy(rng.choice(pool))
        chosen["task_id"] = task_id
        chosen["sub_variant"] = sub_variant
        chosen["ans_display"] = chosen["target_letter"]
        return chosen

    # ------------------------------------------------------------------
    # KP 2 — Finding Parallel/Perpendicular Gradients & Unknown Parameter k
    # ------------------------------------------------------------------
    if sub_variant == "grad_from_standard_eq":
        ask_rel = rng.choice(["parallel", "perpendicular"])
        m1_pool = [
            Fraction(2), Fraction(-2), Fraction(3), Fraction(-3), Fraction(4), Fraction(-4),
            Fraction(1), Fraction(-1), Fraction(1, 2), Fraction(-1, 2),
            Fraction(2, 3), Fraction(-2, 3), Fraction(3, 2), Fraction(-3, 2),
            Fraction(1, 3), Fraction(-1, 3), Fraction(1, 4), Fraction(-1, 4),
        ]
        m1 = rng.choice(m1_pool)
        c1 = Fraction(rng.choice([-5, -4, -3, -2, -1, 1, 2, 3, 4, 5]))
        ans_m = m1 if ask_rel == "parallel" else (Fraction(-1, 1) / m1)
        return {
            "task_id": task_id,
            "sub_variant": sub_variant,
            "ask_rel": ask_rel,
            "m1": m1,
            "c1": c1,
            "ans_m": ans_m,
            "ans_display": _frac_to_sa_str(ans_m),
        }

    if sub_variant == "grad_from_rearranged_eq":
        ask_rel = rng.choice(["parallel", "perpendicular"])
        m1 = rng.choice([
            Fraction(2), Fraction(-2), Fraction(3), Fraction(-3),
            Fraction(1, 2), Fraction(-1, 2), Fraction(3, 2), Fraction(-3, 2),
            Fraction(2, 3), Fraction(-2, 3),
        ])
        c1 = Fraction(rng.choice([-4, -3, -2, -1, 1, 2, 3, 4]))
        style = rng.choice(["by_eq_ax_c", "ax_by_eq_d"])
        mult = rng.choice([2, 3])
        ans_m = m1 if ask_rel == "parallel" else (Fraction(-1, 1) / m1)
        return {
            "task_id": task_id,
            "sub_variant": sub_variant,
            "ask_rel": ask_rel,
            "m1": m1,
            "c1": c1,
            "style": style,
            "mult": mult,
            "ans_m": ans_m,
            "ans_display": _frac_to_sa_str(ans_m),
        }

    if sub_variant == "solve_unknown_k":
        ask_rel = rng.choice(["parallel", "perpendicular"])
        form = rng.choice(["direct_kx", "scaled_by_kx"])
        if form == "direct_kx":
            m1 = rng.choice([
                Fraction(2), Fraction(-2), Fraction(3), Fraction(-3), Fraction(4), Fraction(-4),
                Fraction(1, 2), Fraction(-1, 2), Fraction(2, 3), Fraction(-2, 3), Fraction(3, 2), Fraction(-3, 2),
            ])
            c1 = Fraction(rng.choice([-4, -3, -2, -1, 1, 2, 3, 4]))
            c2 = Fraction(rng.choice([v for v in (-4, -3, -2, -1, 1, 2, 3, 4) if v != c1]))
            target_m2 = m1 if ask_rel == "parallel" else (Fraction(-1, 1) / m1)
            k_val = target_m2
            b_coeff = 1
        else:
            # b_coeff * y = kx + d2  -> m2 = k / b_coeff -> k = b_coeff * target_m2
            b_coeff = rng.choice([2, 3])
            m1 = rng.choice([Fraction(2), Fraction(-2), Fraction(1, 2), Fraction(-1, 2), Fraction(1), Fraction(-1)])
            if b_coeff == 3:
                m1 = rng.choice([Fraction(3), Fraction(-3), Fraction(1, 3), Fraction(-1, 3), Fraction(2, 3), Fraction(-2, 3)])
            c1 = Fraction(rng.choice([-3, -2, -1, 1, 2, 3]))
            c2 = Fraction(rng.choice([v for v in (-3, -2, -1, 1, 2, 3) if v != c1]))
            target_m2 = m1 if ask_rel == "parallel" else (Fraction(-1, 1) / m1)
            k_val = target_m2 * b_coeff
        return {
            "task_id": task_id,
            "sub_variant": sub_variant,
            "ask_rel": ask_rel,
            "form": form,
            "b_coeff": b_coeff,
            "m1": m1,
            "c1": c1,
            "c2": c2,
            "target_m2": target_m2,
            "ans_m": k_val,
            "ans_display": _frac_to_sa_str(k_val),
        }

    # ------------------------------------------------------------------
    # KP 3 — Determining the Equation of a Parallel Line Through a Point
    # ------------------------------------------------------------------
    if sub_variant == "parallel_from_eq":
        is_rearranged = rng.choice([False, True])
        m1 = rng.choice([
            Fraction(2), Fraction(-2), Fraction(3), Fraction(-3),
            Fraction(1), Fraction(-1), Fraction(1, 2), Fraction(-1, 2),
            Fraction(3, 2), Fraction(-3, 2), Fraction(2, 3), Fraction(-2, 3),
        ])
        c1 = Fraction(rng.choice([-4, -3, -2, -1, 1, 2, 3, 4]))
        # Choose px as a multiple of m1.denominator so c2 is a clean integer
        step = m1.denominator
        px_choices = [k * step for k in (-2, -1, 1, 2) if -4 <= k * step <= 4]
        px = rng.choice(px_choices)
        c2_choices = [v for v in (-5, -4, -3, -2, -1, 0, 1, 2, 3, 4, 5) if v != c1 and -6 <= int(m1 * px) + v <= 6]
        c2 = Fraction(rng.choice(c2_choices))
        py = int(m1 * px + c2)
        style = rng.choice(["by_eq_ax_c", "ax_by_eq_d"]) if is_rearranged else "standard"
        mult = rng.choice([2, 3])
        return {
            "task_id": task_id,
            "sub_variant": sub_variant,
            "m1": m1,
            "c1": c1,
            "m2": m1,
            "c2": c2,
            "pt_p": (px, py),
            "style": style,
            "mult": mult,
            "ans_display": _format_eq_canonical(m1, c2),
        }

    if sub_variant == "parallel_from_diagram":
        pool = _kp3_diagram_pool()
        chosen = copy.deepcopy(rng.choice(pool))
        chosen["task_id"] = task_id
        chosen["sub_variant"] = sub_variant
        chosen["ans_display"] = _format_eq_canonical(chosen["m2"], chosen["c2"])
        return chosen

    if sub_variant == "parallel_special_line":
        orient = rng.choice(["horizontal", "vertical"])
        px = rng.choice([-4, -3, -2, -1, 1, 2, 3, 4])
        py = rng.choice([-4, -3, -2, -1, 1, 2, 3, 4])
        if orient == "horizontal":
            ref_val = rng.choice([v for v in (-4, -3, -2, -1, 1, 2, 3, 4) if v != py])
            ans = f"y = {py}"
        else:
            ref_val = rng.choice([v for v in (-4, -3, -2, -1, 1, 2, 3, 4) if v != px])
            ans = f"x = {px}"
        return {
            "task_id": task_id,
            "sub_variant": sub_variant,
            "orient": orient,
            "ref_val": ref_val,
            "pt_p": (px, py),
            "ans_display": ans,
        }

    # ------------------------------------------------------------------
    # KP 4 — Determining the Equation of a Perpendicular Line Through a Point
    # ------------------------------------------------------------------
    if sub_variant == "perp_from_eq":
        is_rearranged = rng.choice([False, True])
        m1 = rng.choice([
            Fraction(2), Fraction(-2), Fraction(1), Fraction(-1),
            Fraction(1, 2), Fraction(-1, 2),
            Fraction(2, 3), Fraction(-2, 3), Fraction(3, 2), Fraction(-3, 2),
        ])
        m2 = Fraction(-1, 1) / m1
        c1 = Fraction(rng.choice([-4, -3, -2, -1, 1, 2, 3, 4]))
        step = m2.denominator
        px_choices = [k * step for k in (-2, -1, 1, 2) if -4 <= k * step <= 4]
        px = rng.choice(px_choices)
        c2_choices = [v for v in (-5, -4, -3, -2, -1, 0, 1, 2, 3, 4, 5) if -6 <= int(m2 * px) + v <= 6]
        c2 = Fraction(rng.choice(c2_choices))
        py = int(m2 * px + c2)
        style = rng.choice(["by_eq_ax_c", "ax_by_eq_d"]) if is_rearranged else "standard"
        mult = 2
        return {
            "task_id": task_id,
            "sub_variant": sub_variant,
            "m1": m1,
            "c1": c1,
            "m2": m2,
            "c2": c2,
            "pt_p": (px, py),
            "style": style,
            "mult": mult,
            "ans_display": _format_eq_canonical(m2, c2),
        }

    if sub_variant == "perp_from_two_points":
        m1 = rng.choice([Fraction(2), Fraction(-2), Fraction(1), Fraction(-1), Fraction(1, 2), Fraction(-1, 2)])
        m2 = Fraction(-1, 1) / m1
        dx = m1.denominator * rng.choice([1, 2])
        dy = int(m1 * dx)
        xa = rng.choice([-3, -2, -1, 0, 1])
        ya = rng.choice([-3, -2, -1, 0, 1, 2])
        xb = xa + dx
        yb = ya + dy
        c1 = Fraction(ya) - m1 * Fraction(xa)
        step = m2.denominator
        px_choices = [k * step for k in (-2, -1, 1, 2) if -4 <= k * step <= 4]
        px = rng.choice(px_choices)
        c2_choices = [v for v in (-4, -3, -2, -1, 0, 1, 2, 3, 4) if -6 <= int(m2 * px) + v <= 6]
        c2 = Fraction(rng.choice(c2_choices))
        py = int(m2 * px + c2)
        return {
            "task_id": task_id,
            "sub_variant": sub_variant,
            "m1": m1,
            "c1": c1,
            "m2": m2,
            "c2": c2,
            "pt_a": (xa, ya),
            "pt_b": (xb, yb),
            "pt_p": (px, py),
            "ans_display": _format_eq_canonical(m2, c2),
        }

    if sub_variant == "perp_from_diagram":
        pool = _kp4_diagram_pool()
        chosen = copy.deepcopy(rng.choice(pool))
        chosen["task_id"] = task_id
        chosen["sub_variant"] = sub_variant
        chosen["ans_display"] = _format_eq_canonical(chosen["m2"], chosen["c2"])
        return chosen

    # perp_special_line
    orient = rng.choice(["horizontal", "vertical"])
    px = rng.choice([-4, -3, -2, -1, 1, 2, 3, 4])
    py = rng.choice([-4, -3, -2, -1, 1, 2, 3, 4])
    ref_val = rng.choice([-4, -3, -2, -1, 1, 2, 3, 4])
    if orient == "horizontal":
        ans = f"x = {px}"
    else:
        ans = f"y = {py}"
    return {
        "task_id": task_id,
        "sub_variant": sub_variant,
        "orient": orient,
        "ref_val": ref_val,
        "pt_p": (px, py),
        "ans_display": ans,
    }


# ---------------------------------------------------------------------------
# Rendering Prompts, Solution Steps, Worked Examples & Diagrams
# ---------------------------------------------------------------------------


def _render_problem_parts(
    task_id: str,
    params: dict[str, Any],
    *,
    is_worked_example: bool,
) -> dict[str, Any]:
    sv = params["sub_variant"]
    diagram_spec: dict[str, Any] | None = None
    faded_prompt: str
    faded_canonical: str
    modelled: list[WorkedExampleStep] = []

    # ------------------------------------------------------------------
    # KP 1
    # ------------------------------------------------------------------
    if sv == "classify_standard_pair":
        m1, c1, m2, c2, rel = params["m1"], params["c1"], params["m2"], params["c2"], params["rel"]
        eq1 = _format_eq_latex(m1, c1)
        eq2 = _format_eq_latex(m2, c2)
        prompt_sa = (
            f"Compare the gradients of the two straight lines ${eq1}$ and ${eq2}$. "
            "Classify the relationship between the two lines as **parallel**, **perpendicular**, or **neither**. "
            "Type only one word: `parallel`, `perpendicular`, or `neither`."
        )
        m1_s = _frac_to_sa_latex(m1)
        m2_s = _frac_to_sa_latex(m2)
        prod = m1 * m2
        prod_s = _frac_to_sa_latex(prod)
        steps_sa = [
            f"Read both gradients directly from $y = mx + c$: $m_1 = {m1_s}$ and $m_2 = {m2_s}$.",
            f"Compare the gradients: $m_1 \\times m_2 = {prod_s}$.",
            f"Therefore, the two lines are **{rel}**.",
        ]
        modelled = [
            WorkedExampleStep(
                step_latex=f"$m_1 = {m1_s}$",
                explanation_short="Read the gradient of the first line directly from $y = mx + c$.",
            ),
            WorkedExampleStep(
                step_latex=f"$m_2 = {m2_s}$",
                explanation_short="Read the gradient of the second line directly from $y = mx + c$.",
            ),
            WorkedExampleStep(
                step_latex=f"$p = {m1_s} \\times {_bracket_neg(m2)}$",
                explanation_short="Multiply $m_1$ and $m_2$ to find their product $p$ (check if $p = -1$ for perpendicular, or $m_1 = m_2$ for parallel).",
            ),
        ]
        faded_prompt = r"$p = \square$"
        faded_canonical = _frac_to_sa_str(prod)
        if is_worked_example:
            dom = {"xMin": -5, "xMax": 5, "yMin": -5, "yMax": 5, "xStep": 1, "yStep": 1}
            diagram_spec = _safe_build_pair_diagram(
                domain=dom,
                lines=[
                    make_cartesian_line("l1", domain=dom, slope=float(m1), y_intercept=float(c1), label=_format_eq_diagram_label(m1, c1), color_role="primary"),
                    make_cartesian_line("l2", domain=dom, slope=float(m2), y_intercept=float(c2), label=_format_eq_diagram_label(m2, c2), color_role="secondary"),
                ],
                points=[],
                alt_text=f"Cartesian plane showing lines {_format_eq_diagram_label(m1, c1)} and {_format_eq_diagram_label(m2, c2)}.",
            )
        return {
            "prompt_sa": prompt_sa,
            "target_list": [rel],
            "steps_sa": steps_sa,
            "modelled": modelled,
            "faded_prompt": faded_prompt,
            "faded_canonical": faded_canonical,
            "diagram_spec": diagram_spec,
        }

    if sv == "classify_rearranged_pair":
        m1, c1, m2, c2, rel = params["m1"], params["c1"], params["m2"], params["c2"], params["rel"]
        eq1 = _format_eq_latex(m1, c1)
        eq2_raw = _format_rearranged_eq_latex(m2, c2, params["style2"], params["mult2"])
        eq2_std = _format_eq_latex(m2, c2)
        prompt_sa = (
            f"Rearrange into $y = mx + c$ form on paper if needed, then classify the relationship between "
            f"${eq1}$ and ${eq2_raw}$ as **parallel**, **perpendicular**, or **neither**. "
            "Type only one word: `parallel`, `perpendicular`, or `neither`."
        )
        m1_s = _frac_to_sa_latex(m1)
        m2_s = _frac_to_sa_latex(m2)
        prod = m1 * m2
        prod_s = _frac_to_sa_latex(prod)
        steps_sa = [
            f"The first line is already in standard form: $m_1 = {m1_s}$.",
            f"Rearrange ${eq2_raw}$ into standard form: ${eq2_std}$, so $m_2 = {m2_s}$.",
            f"Compare $m_1$ and $m_2$ ($m_1 \\times m_2 = {prod_s}$): the two lines are **{rel}**.",
        ]
        modelled = [
            WorkedExampleStep(
                step_latex=f"${eq2_std}$",
                explanation_short="Rearrange the second equation into $y = mx + c$ form to isolate $y$.",
            ),
            WorkedExampleStep(
                step_latex=f"$m_1 = {m1_s}$",
                explanation_short="Read the gradient of the first line and compare with $m_2$.",
            ),
            WorkedExampleStep(
                step_latex=f"$p = {m1_s} \\times {_bracket_neg(m2)}$",
                explanation_short="Multiply the two gradients to find their product $p$ (verify whether $p = -1$ or $m_1 = m_2$).",
            ),
        ]
        faded_prompt = r"$p = \square$"
        faded_canonical = _frac_to_sa_str(prod)
        if is_worked_example:
            dom = {"xMin": -5, "xMax": 5, "yMin": -5, "yMax": 5, "xStep": 1, "yStep": 1}
            diagram_spec = _safe_build_pair_diagram(
                domain=dom,
                lines=[
                    make_cartesian_line("l1", domain=dom, slope=float(m1), y_intercept=float(c1), label=_format_eq_diagram_label(m1, c1), color_role="primary"),
                    make_cartesian_line("l2", domain=dom, slope=float(m2), y_intercept=float(c2), label=_format_eq_diagram_label(m2, c2), color_role="secondary"),
                ],
                points=[],
                alt_text=f"Cartesian plane showing lines {_format_eq_diagram_label(m1, c1)} and {_format_eq_diagram_label(m2, c2)}.",
            )
        return {
            "prompt_sa": prompt_sa,
            "target_list": [rel],
            "steps_sa": steps_sa,
            "modelled": modelled,
            "faded_prompt": faded_prompt,
            "faded_canonical": faded_canonical,
            "diagram_spec": diagram_spec,
        }

    if sv == "classify_special_pair":
        case, rel = params["case"], params["rel"]
        dom = {"xMin": -5, "xMax": 5, "yMin": -5, "yMax": 5, "xStep": 1, "yStep": 1}
        if case == "hh_par":
            v1, v2 = params["val1"], params["val2"]
            eq1_s, eq2_s = f"y = {v1}", f"y = {v2}"
            desc = "Both lines are horizontal ($m = 0$) with different $y$-intercepts."
            we_lines = [
                make_cartesian_line("l1", domain=dom, slope=0, y_intercept=v1, label=eq1_s, color_role="primary"),
                make_cartesian_line("l2", domain=dom, slope=0, y_intercept=v2, label=eq2_s, color_role="secondary"),
            ]
            hi, lo = max(v1, v2), min(v1, v2)
            last_step_latex = f"$d = {hi} - {_bracket_neg(lo)}$"
            last_expl = "Both horizontal lines are parallel and stay a constant vertical distance apart."
            faded_prompt = r"$d = \square$"
            faded_canonical = str(hi - lo)
        elif case == "vv_par":
            v1, v2 = params["val1"], params["val2"]
            eq1_s, eq2_s = f"x = {v1}", f"x = {v2}"
            desc = "Both lines are vertical (undefined gradient) at distinct $x$-values."
            we_lines = [
                make_cartesian_line("l1", domain=dom, vertical_x=v1, label=eq1_s, color_role="primary"),
                make_cartesian_line("l2", domain=dom, vertical_x=v2, label=eq2_s, color_role="secondary"),
            ]
            hi, lo = max(v1, v2), min(v1, v2)
            last_step_latex = f"$d = {hi} - {_bracket_neg(lo)}$"
            last_expl = "Both vertical lines are parallel and stay a constant horizontal distance apart."
            faded_prompt = r"$d = \square$"
            faded_canonical = str(hi - lo)
        elif case in ("hv_perp", "vh_perp"):
            v1, v2 = params["val1"], params["val2"]
            eq1_s = f"y = {v1}" if case == "hv_perp" else f"x = {v2}"
            eq2_s = f"x = {v2}" if case == "hv_perp" else f"y = {v1}"
            desc = "One line is horizontal ($y = c$) and the other is vertical ($x = k$), so they meet at $90^\\circ$."
            we_lines = [
                make_cartesian_line("l1", domain=dom, slope=0, y_intercept=v1, label=f"y = {v1}", color_role="primary"),
                make_cartesian_line("l2", domain=dom, vertical_x=v2, label=f"x = {v2}", color_role="secondary"),
            ]
            v1_expr = f"0 - {abs(v1)}" if v1 < 0 else f"0 + {v1}"
            last_step_latex = f"$y = {v1_expr}$"
            last_expl = "A horizontal line and a vertical line are perpendicular; complete the $y$-coordinate of their intersection."
            faded_prompt = r"$y = \square$"
            faded_canonical = str(v1)
        elif case == "h_slanted_nei":
            v1, m2, c2 = params["val1"], params["m2"], params["c2"]
            eq1_s, eq2_s = f"y = {v1}", _format_eq_latex(m2, c2)
            desc = f"The first line is horizontal ($m_1 = 0$) while the second is slanted ($m_2 = {_frac_to_sa_latex(m2)}$)."
            we_lines = [
                make_cartesian_line("l1", domain=dom, slope=0, y_intercept=v1, label=eq1_s, color_role="primary"),
                make_cartesian_line("l2", domain=dom, slope=float(m2), y_intercept=float(c2), label=_format_eq_diagram_label(m2, c2), color_role="secondary"),
            ]
            m2_expr = f"0 - {abs(int(m2))}" if m2 < 0 else f"0 + {int(m2)}"
            last_step_latex = f"$m_2 = {m2_expr}$"
            last_expl = "The slanted line has a non-zero gradient, so this pair is neither parallel nor perpendicular."
            faded_prompt = r"$m_2 = \square$"
            faded_canonical = _frac_to_sa_str(m2)
        else:
            v1, m2, c2 = params["val1"], params["m2"], params["c2"]
            eq1_s, eq2_s = f"x = {v1}", _format_eq_latex(m2, c2)
            desc = f"The first line is vertical (undefined gradient) while the second is slanted ($m_2 = {_frac_to_sa_latex(m2)}$)."
            we_lines = [
                make_cartesian_line("l1", domain=dom, vertical_x=v1, label=eq1_s, color_role="primary"),
                make_cartesian_line("l2", domain=dom, slope=float(m2), y_intercept=float(c2), label=_format_eq_diagram_label(m2, c2), color_role="secondary"),
            ]
            m2_expr = f"0 - {abs(int(m2))}" if m2 < 0 else f"0 + {int(m2)}"
            last_step_latex = f"$m_2 = {m2_expr}$"
            last_expl = "The slanted line has a finite gradient, so this pair is neither parallel nor perpendicular."
            faded_prompt = r"$m_2 = \square$"
            faded_canonical = _frac_to_sa_str(m2)

        prompt_sa = (
            f"Analyse the two straight lines ${eq1_s}$ and ${eq2_s}$. "
            "Classify the relationship between them as **parallel**, **perpendicular**, or **neither**. "
            "Type only one word: `parallel`, `perpendicular`, or `neither`."
        )
        steps_sa = [
            f"Identify the orientation of each line: ${eq1_s}$ and ${eq2_s}$.",
            desc,
            f"Therefore, the two lines are **{rel}**.",
        ]
        modelled = [
            WorkedExampleStep(
                step_latex=f"${eq1_s}$",
                explanation_short="Identify whether the first line is horizontal ($y = c$), vertical ($x = k$), or slanted.",
            ),
            WorkedExampleStep(
                step_latex=last_step_latex,
                explanation_short=last_expl,
            ),
        ]
        if is_worked_example:
            diagram_spec = _safe_build_pair_diagram(
                domain=dom,
                lines=we_lines,
                points=[],
                alt_text=f"Cartesian plane showing lines {eq1_s} and {eq2_s}.",
            )
        return {
            "prompt_sa": prompt_sa,
            "target_list": [rel],
            "steps_sa": steps_sa,
            "modelled": modelled,
            "faded_prompt": faded_prompt,
            "faded_canonical": faded_canonical,
            "diagram_spec": diagram_spec,
        }

    if sv == "graph_identify_par_perp":
        m_ref, c_ref = params["m_ref"], params["c_ref"]
        ask_rel = params["ask_rel"]
        target_letter = params["target_letter"]
        req_m = m_ref if ask_rel == "parallel" else params["m_perp"]
        eq_ref_l = _format_eq_latex(m_ref, c_ref)
        prompt_sa = (
            f"Consider the reference line $L$: ${eq_ref_l}$. "
            f"Analyse the three labelled straight lines ($A$, $B$, and $C$) on the Cartesian plane below and identify which line is **{ask_rel}** to Line $L$."
        )
        steps_sa = [
            f"Read the gradient of the reference line $L$: $m_1 = {_frac_to_sa_latex(m_ref)}$.",
            f"For a {ask_rel} line, the required gradient is $m_2 = {_frac_to_sa_latex(req_m)}$.",
            f"Checking the slopes on the Cartesian plane shows that **Line {target_letter}** has gradient ${_frac_to_sa_latex(req_m)}$.",
        ]
        if ask_rel == "parallel":
            m_setup = f"$m_2 = 0 + {_bracket_neg(req_m)}$"
        else:
            m_setup = f"$m_2 = {_perp_setup_latex(m_ref)}$"
        modelled = [
            WorkedExampleStep(
                step_latex=f"$m_1 = {_frac_to_sa_latex(m_ref)}$",
                explanation_short="Read the gradient of the reference line $L$ from its equation.",
            ),
            WorkedExampleStep(
                step_latex=m_setup,
                explanation_short=f"Calculate the required gradient for a {ask_rel} line, then match that slope to Line $A$, $B$, or $C$.",
            ),
        ]
        faded_prompt = r"$m_2 = \square$"
        faded_canonical = _frac_to_sa_str(req_m)
        diagram_spec = copy.deepcopy(params["diagram_spec"])
        return {
            "prompt_sa": prompt_sa,
            "target_list": [target_letter],
            "steps_sa": steps_sa,
            "modelled": modelled,
            "faded_prompt": faded_prompt,
            "faded_canonical": faded_canonical,
            "diagram_spec": diagram_spec,
        }

    # ------------------------------------------------------------------
    # KP 2
    # ------------------------------------------------------------------
    if sv in ("grad_from_standard_eq", "grad_from_rearranged_eq"):
        ask_rel = params["ask_rel"]
        m1, c1, ans_m = params["m1"], params["c1"], params["ans_m"]
        eq_std = _format_eq_latex(m1, c1)
        if sv == "grad_from_rearranged_eq":
            eq_given = _format_rearranged_eq_latex(m1, c1, params["style"], params["mult"])
        else:
            eq_given = eq_std

        prompt_sa = (
            f"Determine the gradient $m_2$ of a straight line **{ask_rel}** to ${eq_given}$. "
            "Give your answer as an integer, a simplified fraction (for example, $-2/3$ or $-1/2$), "
            "or a terminating decimal using a decimal comma (for example, $-0{,}5$)."
        )
        m1_l = _frac_to_sa_latex(m1)
        ans_l = _frac_to_sa_latex(ans_m)
        m2_setup = (
            f"$m_2 = 0 + {_bracket_neg(ans_m)}$"
            if ask_rel == "parallel"
            else f"$m_2 = {_perp_setup_latex(m1)}$"
        )
        if sv == "grad_from_rearranged_eq":
            steps_sa = [
                f"Rearrange ${eq_given}$ into standard form: ${eq_std}$, so $m_1 = {m1_l}$.",
                (
                    f"Parallel lines share equal gradients: $m_2 = {ans_l}$."
                    if ask_rel == "parallel"
                    else f"Apply $m_1 \\times m_2 = -1$ (negative reciprocal): $m_2 = {ans_l}$."
                ),
            ]
            modelled = [
                WorkedExampleStep(
                    step_latex=f"${eq_std}$",
                    explanation_short="Rearrange the given equation into standard $y = mx + c$ form.",
                ),
                WorkedExampleStep(
                    step_latex=m2_setup,
                    explanation_short=f"Use $m_1 = {m1_l}$ and apply the {ask_rel} gradient rule to calculate $m_2$.",
                ),
            ]
        else:
            steps_sa = [
                f"Read the gradient directly from ${eq_given}$: $m_1 = {m1_l}$.",
                (
                    f"Parallel lines have equal gradients: $m_2 = {ans_l}$."
                    if ask_rel == "parallel"
                    else f"Perpendicular lines satisfy $m_1 \\times m_2 = -1$: $m_2 = {ans_l}$."
                ),
            ]
            modelled = [
                WorkedExampleStep(
                    step_latex=f"$m_1 = {m1_l}$",
                    explanation_short="Read the gradient $m_1$ directly from $y = mx + c$.",
                ),
                WorkedExampleStep(
                    step_latex=m2_setup,
                    explanation_short=f"Apply the {ask_rel} gradient rule to compute $m_2$.",
                ),
            ]
        faded_prompt = r"$m_2 = \square$"
        faded_canonical = _frac_to_sa_str(ans_m)
        if is_worked_example:
            dom = {"xMin": -5, "xMax": 5, "yMin": -5, "yMax": 5, "xStep": 1, "yStep": 1}
            c_demo = Fraction(0) if c1 != 0 else Fraction(2)
            diagram_spec = _safe_build_pair_diagram(
                domain=dom,
                lines=[
                    make_cartesian_line("l1", domain=dom, slope=float(m1), y_intercept=float(c1), label="L1", style="dashed", color_role="secondary"),
                    make_cartesian_line("l2", domain=dom, slope=float(ans_m), y_intercept=float(c_demo), label="L2", style="solid", color_role="primary"),
                ],
                points=[],
                alt_text=f"Cartesian plane comparing reference line L1 and {ask_rel} line L2.",
            )
        return {
            "prompt_sa": prompt_sa,
            "target_list": [_frac_to_sa_str(ans_m)],
            "steps_sa": steps_sa,
            "modelled": modelled,
            "faded_prompt": faded_prompt,
            "faded_canonical": faded_canonical,
            "diagram_spec": diagram_spec,
        }

    if sv == "solve_unknown_k":
        ask_rel = params["ask_rel"]
        m1, c1, c2 = params["m1"], params["c1"], params["c2"]
        b_coeff = params["b_coeff"]
        k_val = params["ans_m"]
        target_m2 = params["target_m2"]
        eq1 = _format_eq_latex(m1, c1)
        c2_int = int(c2)
        d2 = c2_int * b_coeff
        d2_term = f" + {d2}" if d2 > 0 else f" - {abs(d2)}"
        eq2 = f"y = kx{d2_term}" if b_coeff == 1 else f"{b_coeff}y = kx{d2_term}"

        prompt_sa = (
            f"The straight lines ${eq1}$ and ${eq2}$ are **{ask_rel}**. "
            "Determine the exact value of $k$. "
            "Give only the value (for example, $-3$, $1/2$, or $-0{,}5$)."
        )
        m1_l = _frac_to_sa_latex(m1)
        m2_l = _frac_to_sa_latex(target_m2)
        k_l = _frac_to_sa_latex(k_val)
        if b_coeff == 1:
            steps_sa = [
                f"Read the gradients of both lines: $m_1 = {m1_l}$ and $m_2 = k$.",
                (
                    f"Since the lines are parallel ($m_1 = m_2$), $k = {k_l}$."
                    if ask_rel == "parallel"
                    else f"Since the lines are perpendicular ($m_1 \\times m_2 = -1$), $k = {k_l}$."
                ),
            ]
            k_setup = (
                f"$k = 0 + {_bracket_neg(k_val)}$"
                if ask_rel == "parallel"
                else f"$k = {_perp_setup_latex(m1)}$"
            )
            modelled = [
                WorkedExampleStep(
                    step_latex=f"$m_1 = {m1_l}$",
                    explanation_short="Read $m_1$ from the first line in $y = mx + c$ form.",
                ),
                WorkedExampleStep(
                    step_latex=k_setup,
                    explanation_short=f"Apply the {ask_rel} gradient condition to solve for $k$.",
                ),
            ]
        else:
            steps_sa = [
                f"Rearrange ${eq2}$ by dividing by ${b_coeff}$ to get $m_2 = \\dfrac{{k}}{{{b_coeff}}}$.",
                f"From ${eq1}$, $m_1 = {m1_l}$, so the required {ask_rel} gradient is $m_2 = {m2_l}$.",
                f"Solve $\\dfrac{{k}}{{{b_coeff}}} = {m2_l}$ to obtain $k = {k_l}$.",
            ]
            modelled = [
                WorkedExampleStep(
                    step_latex=f"$m_2 = \\dfrac{{k}}{{{b_coeff}}}$",
                    explanation_short=f"Divide ${eq2}$ by ${b_coeff}$ to express $m_2$ in terms of $k$.",
                ),
                WorkedExampleStep(
                    step_latex=f"$k = {b_coeff} \\times {_bracket_neg(target_m2)}$",
                    explanation_short=f"Multiply the required {ask_rel} gradient $m_2 = {m2_l}$ by ${b_coeff}$ to solve for $k$.",
                ),
            ]
        faded_prompt = r"$k = \square$"
        faded_canonical = _frac_to_sa_str(k_val)
        if is_worked_example:
            dom = {"xMin": -5, "xMax": 5, "yMin": -5, "yMax": 5, "xStep": 1, "yStep": 1}
            diagram_spec = _safe_build_pair_diagram(
                domain=dom,
                lines=[
                    make_cartesian_line("l1", domain=dom, slope=float(m1), y_intercept=float(c1), label="L1", style="dashed", color_role="secondary"),
                    make_cartesian_line("l2", domain=dom, slope=float(target_m2), y_intercept=float(c2), label="L2", style="solid", color_role="primary"),
                ],
                points=[],
                alt_text=f"Cartesian plane showing {ask_rel} lines L1 and L2.",
            )
        return {
            "prompt_sa": prompt_sa,
            "target_list": [_frac_to_sa_str(k_val)],
            "steps_sa": steps_sa,
            "modelled": modelled,
            "faded_prompt": faded_prompt,
            "faded_canonical": faded_canonical,
            "diagram_spec": diagram_spec,
        }

    # ------------------------------------------------------------------
    # KP 3 — Equation of a Parallel Line Through a Point
    # ------------------------------------------------------------------
    if sv == "parallel_from_eq":
        m1, c1, m2, c2 = params["m1"], params["c1"], params["m2"], params["c2"]
        px, py = params["pt_p"]
        eq_std = _format_eq_latex(m1, c1)
        eq_given = eq_std if params["style"] == "standard" else _format_rearranged_eq_latex(m1, c1, params["style"], params["mult"])
        ans_can = _format_eq_canonical(m2, c2)
        ans_lat = _format_eq_latex(m2, c2)
        m2_l = _frac_to_sa_latex(m2)
        prod_px = _frac_to_sa_latex(m2 * px)
        c2_l = _frac_to_sa_latex(c2)

        prompt_sa = (
            f"Determine the equation of the straight line **parallel** to ${eq_given}$ "
            f"that passes through the point $P{_sa_coord_latex(px, py)}$. "
            "Write your final answer in the form $y = mx + c$."
        )
        steps_sa = [
            (
                f"Read the gradient directly from ${eq_given}$: $m_1 = {m2_l}$."
                if params["style"] == "standard"
                else f"Rearrange ${eq_given}$ into standard form ${eq_std}$ to read $m_1 = {m2_l}$."
            ),
            f"Parallel lines share the same gradient: $m_2 = {m2_l}$.",
            f"Substitute $P{_sa_coord_latex(px, py)}$ into $y = {m2_l}x + c$: ${py} = {m2_l}({_bracket_neg(px)}) + c$, so ${py} = {prod_px} + c$, giving $c = {c2_l}$.",
            f"Write the final equation: ${ans_lat}$.",
        ]
        mx_val = int(m2 * px)
        modelled = [
            WorkedExampleStep(
                step_latex=f"$m_2 = {m2_l}$",
                explanation_short="Parallel lines have equal gradients ($m_2 = m_1$).",
            ),
            WorkedExampleStep(
                step_latex=f"${py} = {m2_l}({_bracket_neg(px)}) + c$",
                explanation_short=f"Substitute $P{_sa_coord_latex(px, py)}$ into $y = mx + c$.",
            ),
            WorkedExampleStep(
                step_latex=f"$c = {py} - {_bracket_neg(mx_val)}$",
                explanation_short="Isolate $c$ to find the $y$-intercept and finish writing $y = mx + c$.",
            ),
        ]
        faded_prompt = r"$c = \square$"
        faded_canonical = str(int(c2))
        if is_worked_example:
            dom = _compute_tight_domain([(px, py), (0, int(c1)), (0, int(c2))])
            diagram_spec = _safe_build_pair_diagram(
                domain=dom,
                lines=[
                    make_cartesian_line("l_ref", domain=dom, slope=float(m1), y_intercept=float(c1), label="L1", style="dashed", color_role="secondary"),
                    make_cartesian_line("l_par", domain=dom, slope=float(m2), y_intercept=float(c2), label="L2", style="solid", color_role="primary"),
                ],
                points=[
                    make_cartesian_point("pt_p", px, py, label=f"P{format_sa_coord(px, py)}", show_coords=True, color_role="accent"),
                ],
                alt_text=f"Cartesian plane showing reference line L1 and parallel line L2 passing through P{format_sa_coord(px, py)}.",
            )
        return {
            "prompt_sa": prompt_sa,
            "target_list": [ans_can],
            "steps_sa": steps_sa,
            "modelled": modelled,
            "faded_prompt": faded_prompt,
            "faded_canonical": faded_canonical,
            "diagram_spec": diagram_spec,
        }

    if sv == "parallel_from_diagram":
        m2, c2 = params["m2"], params["c2"]
        pt_a, pt_b, pt_p = params["pt_a"], params["pt_b"], params["pt_p"]
        ans_can = _format_eq_canonical(m2, c2)
        ans_lat = _format_eq_latex(m2, c2)
        m2_l = _frac_to_sa_latex(m2)
        c2_l = _frac_to_sa_latex(c2)
        px, py = pt_p
        mx_val = int(m2 * px)
        prompt_sa = (
            f"Analyse the reference line $L$ on the Cartesian plane below. "
            f"Determine the equation of the straight line **parallel** to Line $L$ that passes through $P{_sa_coord_latex(px, py)}$. "
            "Write your answer in the form $y = mx + c$."
        )
        steps_sa = [
            f"Calculate the gradient of Line $L$ using ${_sa_coord_latex(*pt_a)}$ and ${_sa_coord_latex(*pt_b)}$: $m_1 = \\dfrac{{{pt_b[1]} - {_bracket_neg(pt_a[1])}}}{{{pt_b[0]} - {_bracket_neg(pt_a[0])}}} = {m2_l}$.",
            f"Because the required line is parallel to $L$, $m_2 = {m2_l}$.",
            f"Substitute $P{_sa_coord_latex(px, py)}$ into $y = {m2_l}x + c$ to solve for $c$: $c = {c2_l}$.",
            f"Write the final equation: ${ans_lat}$.",
        ]
        modelled = [
            WorkedExampleStep(
                step_latex=f"$m_1 = {m2_l}$",
                explanation_short="Calculate the gradient of reference line $L$ from the two marked points.",
            ),
            WorkedExampleStep(
                step_latex=f"${py} = {m2_l}({_bracket_neg(px)}) + c$",
                explanation_short=f"Use $m_2 = m_1$ and substitute $P{_sa_coord_latex(px, py)}$ into $y = mx + c$.",
            ),
            WorkedExampleStep(
                step_latex=f"$c = {py} - {_bracket_neg(mx_val)}$",
                explanation_short="Isolate $c$ to finish writing $y = mx + c$.",
            ),
        ]
        faded_prompt = r"$c = \square$"
        faded_canonical = str(int(c2))
        diagram_spec = copy.deepcopy(params["diagram_spec"])
        return {
            "prompt_sa": prompt_sa,
            "target_list": [ans_can],
            "steps_sa": steps_sa,
            "modelled": modelled,
            "faded_prompt": faded_prompt,
            "faded_canonical": faded_canonical,
            "diagram_spec": diagram_spec,
        }

    if sv == "parallel_special_line":
        orient, ref_val = params["orient"], params["ref_val"]
        px, py = params["pt_p"]
        ans_can = params["ans_display"]
        if orient == "horizontal":
            ref_eq = f"y = {ref_val}"
            prompt_sa = (
                f"Determine the equation of the straight line **parallel** to the horizontal line ${ref_eq}$ "
                f"that passes through $P{_sa_coord_latex(px, py)}$. Write the full equation."
            )
            steps_sa = [
                f"${ref_eq}$ is a horizontal line, so any line parallel to it is also horizontal ($y = c$).",
                f"Since the line passes through $P{_sa_coord_latex(px, py)}$, its constant $y$-coordinate is ${py}$.",
                f"Write the final equation: ${ans_can}$.",
            ]
            py_expr = f"0 - {abs(py)}" if py < 0 else f"0 + {py}"
            modelled = [
                WorkedExampleStep(
                    step_latex=f"${ref_eq}$",
                    explanation_short="Recognise that the reference line is horizontal, so the parallel line is also horizontal.",
                ),
                WorkedExampleStep(
                    step_latex=f"$y = {py_expr}$",
                    explanation_short=f"Read the constant $y$-coordinate of $P{_sa_coord_latex(px, py)}$ to form $y = c$.",
                ),
            ]
            faded_prompt = r"$y = \square$"
            faded_canonical = str(py)
        else:
            ref_eq = f"x = {ref_val}"
            prompt_sa = (
                f"Determine the equation of the straight line **parallel** to the vertical line ${ref_eq}$ "
                f"that passes through $P{_sa_coord_latex(px, py)}$. Write the full equation."
            )
            steps_sa = [
                f"${ref_eq}$ is a vertical line, so any line parallel to it is also vertical ($x = k$).",
                f"Since the line passes through $P{_sa_coord_latex(px, py)}$, its constant $x$-coordinate is ${px}$.",
                f"Write the final equation: ${ans_can}$.",
            ]
            px_expr = f"0 - {abs(px)}" if px < 0 else f"0 + {px}"
            modelled = [
                WorkedExampleStep(
                    step_latex=f"${ref_eq}$",
                    explanation_short="Recognise that the reference line is vertical, so the parallel line is also vertical.",
                ),
                WorkedExampleStep(
                    step_latex=f"$x = {px_expr}$",
                    explanation_short=f"Read the constant $x$-coordinate of $P{_sa_coord_latex(px, py)}$ to form $x = k$.",
                ),
            ]
            faded_prompt = r"$x = \square$"
            faded_canonical = str(px)

        if is_worked_example:
            dom = _compute_tight_domain([(px, py), (ref_val if orient == "vertical" else 0, ref_val if orient == "horizontal" else 0)])
            if orient == "horizontal":
                we_lines = [
                    make_cartesian_line("l_ref", domain=dom, slope=0, y_intercept=ref_val, label=ref_eq, style="dashed", color_role="secondary"),
                    make_cartesian_line("l_ans", domain=dom, slope=0, y_intercept=py, label=ans_can, style="solid", color_role="primary"),
                ]
            else:
                we_lines = [
                    make_cartesian_line("l_ref", domain=dom, vertical_x=ref_val, label=ref_eq, style="dashed", color_role="secondary"),
                    make_cartesian_line("l_ans", domain=dom, vertical_x=px, label=ans_can, style="solid", color_role="primary"),
                ]
            diagram_spec = _safe_build_pair_diagram(
                domain=dom,
                lines=we_lines,
                points=[
                    make_cartesian_point("pt_p", px, py, label=f"P{format_sa_coord(px, py)}", show_coords=True, color_role="accent"),
                ],
                alt_text=f"Cartesian plane showing parallel special lines {ref_eq} and {ans_can} through P{format_sa_coord(px, py)}.",
            )
        return {
            "prompt_sa": prompt_sa,
            "target_list": [ans_can],
            "steps_sa": steps_sa,
            "modelled": modelled,
            "faded_prompt": faded_prompt,
            "faded_canonical": faded_canonical,
            "diagram_spec": diagram_spec,
        }

    # ------------------------------------------------------------------
    # KP 4 — Equation of a Perpendicular Line Through a Point
    # ------------------------------------------------------------------
    if sv == "perp_from_eq":
        m1, c1, m2, c2 = params["m1"], params["c1"], params["m2"], params["c2"]
        px, py = params["pt_p"]
        eq_std = _format_eq_latex(m1, c1)
        eq_given = eq_std if params["style"] == "standard" else _format_rearranged_eq_latex(m1, c1, params["style"], params["mult"])
        ans_can = _format_eq_canonical(m2, c2)
        ans_lat = _format_eq_latex(m2, c2)
        m1_l = _frac_to_sa_latex(m1)
        m2_l = _frac_to_sa_latex(m2)
        mx_val = int(m2 * px)
        prod_px = _frac_to_sa_latex(m2 * px)
        c2_l = _frac_to_sa_latex(c2)

        prompt_sa = (
            f"Determine the equation of the straight line **perpendicular** to ${eq_given}$ "
            f"that passes through the point $P{_sa_coord_latex(px, py)}$. "
            "Write your final answer in the form $y = mx + c$."
        )
        steps_sa = [
            (
                f"Read the gradient of the given line: $m_1 = {m1_l}$."
                if params["style"] == "standard"
                else f"Rearrange ${eq_given}$ into standard form ${eq_std}$ to read $m_1 = {m1_l}$."
            ),
            f"Apply $m_1 \\times m_2 = -1$ (negative reciprocal): $m_2 = {m2_l}$.",
            f"Substitute $P{_sa_coord_latex(px, py)}$ into $y = {m2_l}x + c$: ${py} = {m2_l}({_bracket_neg(px)}) + c$, so ${py} = {prod_px} + c$, giving $c = {c2_l}$.",
            f"Write the final equation: ${ans_lat}$.",
        ]
        modelled = [
            WorkedExampleStep(
                step_latex=f"$m_1 = {m1_l}$",
                explanation_short="Read $m_1$ from the reference line in $y = mx + c$ form.",
            ),
            WorkedExampleStep(
                step_latex=f"$m_2 = {m2_l}$",
                explanation_short="Compute the negative reciprocal so that $m_1 \\times m_2 = -1$.",
            ),
            WorkedExampleStep(
                step_latex=f"$c = {py} - {_bracket_neg(mx_val)}$",
                explanation_short=f"Substitute $P{_sa_coord_latex(px, py)}$ into $y = mx + c$ and isolate $c$.",
            ),
        ]
        faded_prompt = r"$c = \square$"
        faded_canonical = str(int(c2))
        if is_worked_example:
            dom = _compute_tight_domain([(px, py), (0, int(c1)), (0, int(c2))])
            diagram_spec = _safe_build_pair_diagram(
                domain=dom,
                lines=[
                    make_cartesian_line("l_ref", domain=dom, slope=float(m1), y_intercept=float(c1), label="L1", style="dashed", color_role="secondary"),
                    make_cartesian_line("l_perp", domain=dom, slope=float(m2), y_intercept=float(c2), label="L2", style="solid", color_role="primary"),
                ],
                points=[
                    make_cartesian_point("pt_p", px, py, label=f"P{format_sa_coord(px, py)}", show_coords=True, color_role="accent"),
                ],
                alt_text=f"Cartesian plane showing reference line L1 and perpendicular line L2 passing through P{format_sa_coord(px, py)}.",
            )
        return {
            "prompt_sa": prompt_sa,
            "target_list": [ans_can],
            "steps_sa": steps_sa,
            "modelled": modelled,
            "faded_prompt": faded_prompt,
            "faded_canonical": faded_canonical,
            "diagram_spec": diagram_spec,
        }

    if sv == "perp_from_two_points":
        m1, c1, m2, c2 = params["m1"], params["c1"], params["m2"], params["c2"]
        pt_a, pt_b, pt_p = params["pt_a"], params["pt_b"], params["pt_p"]
        px, py = pt_p
        mx_val = int(m2 * px)
        ans_can = _format_eq_canonical(m2, c2)
        ans_lat = _format_eq_latex(m2, c2)
        m1_l = _frac_to_sa_latex(m1)
        m2_l = _frac_to_sa_latex(m2)
        c2_l = _frac_to_sa_latex(c2)

        prompt_sa = (
            f"Line $AB$ passes through $A{_sa_coord_latex(*pt_a)}$ and $B{_sa_coord_latex(*pt_b)}$. "
            f"Determine the equation of the straight line **perpendicular** to $AB$ that passes through $P{_sa_coord_latex(px, py)}$. "
            "Write your answer in the form $y = mx + c$."
        )
        steps_sa = [
            f"Calculate the gradient of $AB$: $m_1 = \\dfrac{{{pt_b[1]} - {_bracket_neg(pt_a[1])}}}{{{pt_b[0]} - {_bracket_neg(pt_a[0])}}} = {m1_l}$.",
            f"Calculate the perpendicular gradient using $m_1 \\times m_2 = -1$: $m_2 = {m2_l}$.",
            f"Substitute $P{_sa_coord_latex(px, py)}$ into $y = {m2_l}x + c$ to solve for $c$: $c = {c2_l}$.",
            f"Write the final equation: ${ans_lat}$.",
        ]
        modelled = [
            WorkedExampleStep(
                step_latex=f"$m_1 = {m1_l}$",
                explanation_short="Calculate the gradient of line $AB$ using $m = \\dfrac{y_2 - y_1}{x_2 - x_1}$.",
            ),
            WorkedExampleStep(
                step_latex=f"$m_2 = {m2_l}$",
                explanation_short="Take the negative reciprocal so that $m_1 \\times m_2 = -1$.",
            ),
            WorkedExampleStep(
                step_latex=f"$c = {py} - {_bracket_neg(mx_val)}$",
                explanation_short=f"Substitute $P{_sa_coord_latex(px, py)}$ into $y = mx + c$ and isolate $c$.",
            ),
        ]
        faded_prompt = r"$c = \square$"
        faded_canonical = str(int(c2))
        if is_worked_example:
            dom = _compute_tight_domain([pt_a, pt_b, pt_p])
            diagram_spec = _safe_build_pair_diagram(
                domain=dom,
                lines=[
                    make_cartesian_line("l_ab", domain=dom, slope=float(m1), y_intercept=float(c1), label="AB", style="dashed", color_role="secondary"),
                    make_cartesian_line("l_perp", domain=dom, slope=float(m2), y_intercept=float(c2), label="L2", style="solid", color_role="primary"),
                ],
                points=[
                    make_cartesian_point("pt_p", px, py, label=f"P{format_sa_coord(px, py)}", show_coords=True, color_role="accent"),
                ],
                alt_text=f"Cartesian plane showing line AB and perpendicular line L2 through P{format_sa_coord(px, py)}.",
            )
        return {
            "prompt_sa": prompt_sa,
            "target_list": [ans_can],
            "steps_sa": steps_sa,
            "modelled": modelled,
            "faded_prompt": faded_prompt,
            "faded_canonical": faded_canonical,
            "diagram_spec": diagram_spec,
        }

    if sv == "perp_from_diagram":
        m1, m2, c2 = params["m1"], params["m2"], params["c2"]
        pt_a, pt_b, pt_p = params["pt_a"], params["pt_b"], params["pt_p"]
        px, py = pt_p
        mx_val = int(m2 * px)
        ans_can = _format_eq_canonical(m2, c2)
        ans_lat = _format_eq_latex(m2, c2)
        m1_l = _frac_to_sa_latex(m1)
        m2_l = _frac_to_sa_latex(m2)
        c2_l = _frac_to_sa_latex(c2)

        prompt_sa = (
            f"Analyse the reference line $L$ on the Cartesian plane below. "
            f"Determine the equation of the straight line **perpendicular** to Line $L$ that passes through $P{_sa_coord_latex(px, py)}$. "
            "Write your answer in the form $y = mx + c$."
        )
        steps_sa = [
            f"Calculate the gradient of Line $L$ from ${_sa_coord_latex(*pt_a)}$ and ${_sa_coord_latex(*pt_b)}$: $m_1 = {m1_l}$.",
            f"Apply $m_1 \\times m_2 = -1$ to find the perpendicular gradient: $m_2 = {m2_l}$.",
            f"Substitute $P{_sa_coord_latex(px, py)}$ into $y = {m2_l}x + c$ to solve for $c$: $c = {c2_l}$.",
            f"Write the final equation: ${ans_lat}$.",
        ]
        modelled = [
            WorkedExampleStep(
                step_latex=f"$m_1 = {m1_l}$",
                explanation_short="Calculate $m_1$ from the two marked points on reference line $L$.",
            ),
            WorkedExampleStep(
                step_latex=f"$m_2 = {m2_l}$",
                explanation_short="Apply the negative reciprocal rule ($m_1 \\times m_2 = -1$).",
            ),
            WorkedExampleStep(
                step_latex=f"$c = {py} - {_bracket_neg(mx_val)}$",
                explanation_short=f"Substitute $P{_sa_coord_latex(px, py)}$ into $y = mx + c$ and isolate $c$.",
            ),
        ]
        faded_prompt = r"$c = \square$"
        faded_canonical = str(int(c2))
        diagram_spec = copy.deepcopy(params["diagram_spec"])
        return {
            "prompt_sa": prompt_sa,
            "target_list": [ans_can],
            "steps_sa": steps_sa,
            "modelled": modelled,
            "faded_prompt": faded_prompt,
            "faded_canonical": faded_canonical,
            "diagram_spec": diagram_spec,
        }

    # perp_special_line
    orient, ref_val = params["orient"], params["ref_val"]
    px, py = params["pt_p"]
    ans_can = params["ans_display"]
    if orient == "horizontal":
        ref_eq = f"y = {ref_val}"
        prompt_sa = (
            f"Determine the equation of the straight line **perpendicular** to the horizontal line ${ref_eq}$ "
            f"that passes through $P{_sa_coord_latex(px, py)}$. Write the full equation."
        )
        steps_sa = [
            f"${ref_eq}$ is a horizontal line, so any line perpendicular to it must be **vertical** ($x = k$).",
            f"Passing through $P{_sa_coord_latex(px, py)}$ fixes the $x$-coordinate at ${px}$.",
            f"Write the final equation: ${ans_can}$.",
        ]
        px_expr = f"0 - {abs(px)}" if px < 0 else f"0 + {px}"
        modelled = [
            WorkedExampleStep(
                step_latex=f"${ref_eq}$",
                explanation_short="A line perpendicular to a horizontal line is vertical ($x = k$).",
            ),
            WorkedExampleStep(
                step_latex=f"$x = {px_expr}$",
                explanation_short=f"Read the constant $x$-coordinate of $P{_sa_coord_latex(px, py)}$ to form $x = k$.",
            ),
        ]
        faded_prompt = r"$x = \square$"
        faded_canonical = str(px)
    else:
        ref_eq = f"x = {ref_val}"
        prompt_sa = (
            f"Determine the equation of the straight line **perpendicular** to the vertical line ${ref_eq}$ "
            f"that passes through $P{_sa_coord_latex(px, py)}$. Write the full equation."
        )
        steps_sa = [
            f"${ref_eq}$ is a vertical line, so any line perpendicular to it must be **horizontal** ($y = c$).",
            f"Passing through $P{_sa_coord_latex(px, py)}$ fixes the $y$-coordinate at ${py}$.",
            f"Write the final equation: ${ans_can}$.",
        ]
        py_expr = f"0 - {abs(py)}" if py < 0 else f"0 + {py}"
        modelled = [
            WorkedExampleStep(
                step_latex=f"${ref_eq}$",
                explanation_short="A line perpendicular to a vertical line is horizontal ($y = c$).",
            ),
            WorkedExampleStep(
                step_latex=f"$y = {py_expr}$",
                explanation_short=f"Read the constant $y$-coordinate of $P{_sa_coord_latex(px, py)}$ to form $y = c$.",
            ),
        ]
        faded_prompt = r"$y = \square$"
        faded_canonical = str(py)

    if is_worked_example:
        dom = _compute_tight_domain([(px, py), (ref_val if orient == "vertical" else 0, ref_val if orient == "horizontal" else 0)])
        if orient == "horizontal":
            we_lines = [
                make_cartesian_line("l_ref", domain=dom, slope=0, y_intercept=ref_val, label=ref_eq, style="dashed", color_role="secondary"),
                make_cartesian_line("l_ans", domain=dom, vertical_x=px, label=ans_can, style="solid", color_role="primary"),
            ]
        else:
            we_lines = [
                make_cartesian_line("l_ref", domain=dom, vertical_x=ref_val, label=ref_eq, style="dashed", color_role="secondary"),
                make_cartesian_line("l_ans", domain=dom, slope=0, y_intercept=py, label=ans_can, style="solid", color_role="primary"),
            ]
        diagram_spec = _safe_build_pair_diagram(
            domain=dom,
            lines=we_lines,
            points=[
                make_cartesian_point("pt_p", px, py, label=f"P{format_sa_coord(px, py)}", show_coords=True, color_role="accent"),
            ],
            alt_text=f"Cartesian plane showing perpendicular special lines {ref_eq} and {ans_can} through P{format_sa_coord(px, py)}.",
        )
    return {
        "prompt_sa": prompt_sa,
        "target_list": [ans_can],
        "steps_sa": steps_sa,
        "modelled": modelled,
        "faded_prompt": faded_prompt,
        "faded_canonical": faded_canonical,
        "diagram_spec": diagram_spec,
    }


def _build_worked_example(kp_level: int, we_rendered: dict[str, Any]) -> InteractiveWorkedExample:
    return InteractiveWorkedExample(
        rule_summary_sa_latex=_RULE_SUMMARY_BY_KP[kp_level],
        example_prompt_sa_latex=we_rendered["prompt_sa"],
        modelled_steps=we_rendered["modelled"],
        faded_step_prompt_latex=we_rendered["faded_prompt"],
        faded_step_canonical_answer=we_rendered["faded_canonical"],
        diagram_spec=we_rendered["diagram_spec"],
    )


# ---------------------------------------------------------------------------
# Distractors, Misconceptions & Spoiler-Free Socratic Hints
# ---------------------------------------------------------------------------


def _build_distractors_and_misconceptions(
    params: dict[str, Any],
    target_list: list[str],
    rng: random.Random,
) -> tuple[list[dict[str, str]], str, dict[str, str], list[SocraticStepServerOnly]]:
    sv = params["sub_variant"]
    target = target_list[0]
    misconceptions: dict[str, str] = {}

    if sv in ("classify_standard_pair", "classify_rearranged_pair", "classify_special_pair"):
        choices = ["parallel", "perpendicular", "neither"]
        distractors = [c for c in choices if c != target] + ["coincident"]
        mc_options, correct_opt = build_mc_options(target, distractors[:3], rng)
        misconceptions["parallel"] = (
            "Check whether both lines truly share the exact same gradient ($m_1 = m_2$) after rearranging into $y = mx + c$."
        )
        misconceptions["perpendicular"] = (
            "Verify whether $m_1 \\times m_2 = -1$ (negative reciprocals), or whether one line is horizontal and the other is vertical."
        )
        misconceptions["neither"] = (
            "Double-check the gradients in $y = mx + c$ form: test both $m_1 = m_2$ and $m_1 \\times m_2 = -1$."
        )
        hint1 = (
            "First write both equations in standard form $y = mx + c$ (or identify horizontal/vertical special lines) so you can compare $m_1$ and $m_2$."
        )
        hint2 = (
            "Test whether $m_1 = m_2$ (parallel), $m_1 \\times m_2 = -1$ (perpendicular), or neither condition holds."
        )

    elif sv == "graph_identify_par_perp":
        mc_options = [
            {"option_id": "A", "label_sa_latex": "Line A"},
            {"option_id": "B", "label_sa_latex": "Line B"},
            {"option_id": "C", "label_sa_latex": "Line C"},
            {"option_id": "D", "label_sa_latex": "None of the lines"},
        ]
        correct_opt = target
        for opt_lbl in ("A", "B", "C"):
            if opt_lbl != target:
                misconceptions[opt_lbl] = (
                    f"Compare the gradient of Line {opt_lbl} against the required {params['ask_rel']} gradient."
                )
        misconceptions["D"] = "One of the labelled lines A, B, or C has the exact required gradient."
        hint1 = (
            "Read the gradient $m_1$ of the reference line $L$ from its equation, then decide what gradient $m_2$ is needed."
        )
        hint2 = (
            "Use two clear grid points on each labelled line ($A$, $B$, and $C$) to check which line matches the required gradient."
        )

    elif sv in ("grad_from_standard_eq", "grad_from_rearranged_eq", "solve_unknown_k"):
        ans_m: Fraction = params["ans_m"]
        m1: Fraction = params["m1"]
        cands: list[str] = []
        for alt in (-ans_m, m1, -m1, Fraction(1, 1) / m1, ans_m + 1, ans_m - 1, ans_m + 2):
            s = _frac_to_sa_str(alt)
            if s != target and s not in cands:
                cands.append(s)
        mc_options, correct_opt = build_mc_options(target, cands[:3], rng)
        neg_ans = _frac_to_sa_str(-ans_m)
        if neg_ans != target:
            misconceptions[neg_ans] = (
                "Check the sign carefully: for perpendicular lines, you must invert the gradient AND change its sign ($m_1 \\times m_2 = -1$)."
            )
        m1_s = _frac_to_sa_str(m1)
        if m1_s != target:
            misconceptions[m1_s] = (
                "Remember that $m_2 = m_1$ applies to parallel lines, whereas perpendicular lines require $m_1 \\times m_2 = -1$."
            )
        neg_m1_s = _frac_to_sa_str(-m1)
        if neg_m1_s != target:
            misconceptions[neg_m1_s] = (
                "Changing the sign alone is not enough for perpendicular lines: you must also invert the gradient (negative reciprocal)."
            )
        hint1 = (
            "Rearrange any given equation into $y = mx + c$ form on paper first so you can read $m_1$ accurately."
        )
        hint2 = (
            "Apply $m_2 = m_1$ for parallel lines, or $m_1 \\times m_2 = -1$ (negative reciprocal) for perpendicular lines."
        )

    elif sv in ("parallel_special_line", "perp_special_line"):
        px, py = params["pt_p"]
        swapped = f"x = {py}" if target.startswith("y") else f"y = {px}"
        other_coord = f"y = {px}" if target.startswith("y") else f"x = {py}"
        other_var = f"x = {px}" if target.startswith("y") else f"y = {py}"
        cands = []
        for cand in (
            swapped,
            other_coord,
            other_var,
            f"y = {params['ref_val']}",
            f"x = {params['ref_val']}",
            f"y = {py + 2}",
            f"x = {px + 2}",
        ):
            if cand != target and cand not in cands:
                cands.append(cand)
        mc_options, correct_opt = build_mc_options(target, cands[:3], rng)
        misconceptions[swapped] = (
            "Check whether the required line is horizontal ($y = c$) or vertical ($x = k$) and match the correct coordinate of $P$."
        )
        misconceptions[other_var] = (
            "Remember: parallel keeps the same orientation (horizontal $\\parallel$ horizontal), while perpendicular switches between horizontal and vertical."
        )
        hint1 = (
            "First decide whether the required line is horizontal ($y = c$) or vertical ($x = k$)."
        )
        hint2 = (
            "Match the constant coordinate of point $P(x\\ ;\\ y)$ to write either $y = b$ (horizontal) or $x = a$ (vertical)."
        )

    else:
        # Slanted equation targets (KP 3 & KP 4)
        m1: Fraction = params["m1"]
        m2: Fraction = params["m2"]
        c2: Fraction = params["c2"]
        cands = []
        for alt_m, alt_c in (
            (-m2, c2),
            (m2, -c2 if c2 != 0 else c2 + 2),
            (m1 if m1 != m2 else m2 + 1, c2),
            (m2, params["c1"] if params.get("c1") != c2 else c2 + 1),
            (Fraction(1, 1) / m1 if abs(m1) != 1 else -m2, c2),
            (m2, c2 + 2),
            (m2, c2 - 2),
            (-m2, c2 + 1),
            (m2 + 1, c2),
        ):
            eq_s = _format_eq_canonical(alt_m, alt_c)
            if eq_s != target and eq_s not in cands:
                cands.append(eq_s)
        mc_options, correct_opt = build_mc_options(target, cands[:3], rng)
        neg_m_eq = _format_eq_canonical(-m2, c2)
        if neg_m_eq != target:
            misconceptions[neg_m_eq] = (
                "Check the sign of your gradient $m_2$: verify whether you applied $m_2 = m_1$ (parallel) or $m_1 \\times m_2 = -1$ (perpendicular)."
            )
        if params.get("c1") is not None and params["c1"] != c2:
            old_c_eq = _format_eq_canonical(m2, params["c1"])
            if old_c_eq != target:
                misconceptions[old_c_eq] = (
                    "Do not keep the $y$-intercept from the original line: substitute the given point $P(x_1\\ ;\\ y_1)$ into $y = m_2 x + c$ to solve for the new $c$."
                )
        if sv.startswith("parallel"):
            hint1 = (
                "Find the gradient $m_1$ of the reference line first, then set $m_2 = m_1$ because parallel lines have equal gradients."
            )
        else:
            hint1 = (
                "Find the gradient $m_1$ of the reference line first, then apply $m_1 \\times m_2 = -1$ (negative reciprocal) to get $m_2$."
            )
        hint2 = (
            "Substitute $m_2$ and the coordinates of point $P(x_1\\ ;\\ y_1)$ into $y = mx + c$ on paper to solve for $c$, then write the complete equation."
        )

    socratic_steps = [
        SocraticStepServerOnly(
            step_index=0,
            hint_sa_latex=hint1,
            expected_sub_answer_exprs=target_list,
            expected_arity=1,
        ),
        SocraticStepServerOnly(
            step_index=1,
            hint_sa_latex=hint2,
            expected_sub_answer_exprs=target_list,
            expected_arity=1,
        ),
    ]
    return mc_options, correct_opt, misconceptions, socratic_steps


# ---------------------------------------------------------------------------
# Distinct Worked Example Sampling
# ---------------------------------------------------------------------------


def _sample_distinct_worked_example_params(
    task_id: str,
    sub_variant: str,
    kp_level: int,
    seed: int | None,
    *,
    active_params: dict[str, Any],
    active_target: tuple[str, ...],
    active_prompt: str,
) -> dict[str, Any]:
    for retry in range(80):
        cand_seed = (seed + 11 + retry * 3) if seed is not None else None
        cand_rng = make_rng(NODE_ID, kp_level, seed, salt=811 + retry)
        cand_params = _sample_params(task_id, sub_variant, cand_seed, cand_rng)
        cand_rendered = _render_problem_parts(task_id, cand_params, is_worked_example=True)
        if (
            cand_params != active_params
            and tuple(cand_rendered["target_list"]) != active_target
            and cand_rendered["faded_canonical"] not in active_target
            and cand_rendered["prompt_sa"] != active_prompt
        ):
            return cand_params

    return _sample_params(task_id, sub_variant, None, make_rng(NODE_ID, kp_level, seed, salt=997))


# ---------------------------------------------------------------------------
# Registered Generator Class
# ---------------------------------------------------------------------------


@register_node_generator(NODE_ID)
class ParallelAndPerpendicularLinesGenerator(QuestionGenerator):
    """Atomic micro-generator for gr9_pfa_019: Parallel and Perpendicular Lines."""

    def generate(
        self,
        node: NodeRecord,
        cognitive_level: int = 2,
        seed: int | None = None,
        is_placement_mc: bool = False,
    ) -> GeneratedProblemBundle:
        spec = load_node_spec(NODE_ID)
        kp_level = max(1, min(4, int(cognitive_level)))
        rng = make_rng(NODE_ID, kp_level, seed)
        task_id, sub_variant = _select_cycled_slot(kp_level, seed, rng)
        task = _find_task_by_id(spec, task_id)

        params = _sample_params(task_id, sub_variant, seed, rng)
        rendered = _render_problem_parts(task_id, params, is_worked_example=False)

        we_params = _sample_distinct_worked_example_params(
            task_id,
            sub_variant,
            kp_level,
            seed,
            active_params=params,
            active_target=tuple(rendered["target_list"]),
            active_prompt=rendered["prompt_sa"],
        )
        we_rendered = _render_problem_parts(task_id, we_params, is_worked_example=True)
        worked_example = _build_worked_example(kp_level, we_rendered)

        mc_options, correct_opt, misconceptions, socratic_steps = _build_distractors_and_misconceptions(
            params, rendered["target_list"], rng
        )

        for c_str in rendered["target_list"]:
            misconceptions.pop(c_str, None)

        fallback_idx = 1
        while len(misconceptions) < 2:
            alt_key = f"fallback_choice_{fallback_idx}"
            if alt_key not in rendered["target_list"] and alt_key not in misconceptions:
                misconceptions[alt_key] = (
                    "Check the gradient relationship ($m_1 = m_2$ for parallel or $m_1 \\times m_2 = -1$ for perpendicular) and recheck your substitution on paper."
                )
            fallback_idx += 1

        seed_params_safe: dict[str, Any] = {}
        for k, v in params.items():
            if k == "diagram_spec":
                continue
            if isinstance(v, Fraction):
                seed_params_safe[k] = _frac_to_sa_str(v)
            elif isinstance(v, tuple):
                seed_params_safe[k] = list(v)
            else:
                seed_params_safe[k] = v

        m1_raw = params.get("m1")
        ans_m_raw = params.get("ans_m")
        seed_params_safe["m1_val"] = float(m1_raw) if isinstance(m1_raw, Fraction) else None
        seed_params_safe["ans_float"] = float(ans_m_raw) if isinstance(ans_m_raw, Fraction) else None

        return build_spec_bundle(
            node_id=NODE_ID,
            cognitive_level=kp_level,
            seed=seed,
            task=task,
            params=seed_params_safe,
            prompt_sa_latex=rendered["prompt_sa"],
            canonical_expr_strings=rendered["target_list"],
            solution_steps_sa_latex=rendered["steps_sa"],
            variable_ledger=None,
            mc_options=mc_options,
            correct_option_id=correct_opt,
            worked_example=worked_example,
            misconception_diagnostics=misconceptions,
            socratic_steps=socratic_steps,
            required_ast_form=RequiredASTForm.ANY_EQUIVALENT,
            expect_integer=False,
            diagram_spec=rendered["diagram_spec"],
        )
