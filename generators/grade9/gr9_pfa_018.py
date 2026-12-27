"""Standalone micro-generator for gr9_pfa_018: Parallel Lines, Perpendicular Lines, and Testing Points (LHS = RHS).

Covers a 4-KP Grade 9 CAPS mastery progression using the Stage 0 deterministic
Cartesian Plane Renderer (``kind: "cartesian"`` v1.0):
  - KP 1: Parallel and perpendicular lines from standard form y = mx + c &
          special horizontal/vertical lines, plus identifying parallel or
          perpendicular labelled lines (A, B, C) on a Cartesian plane
  - KP 2: Rewriting equations not yet in standard form (e.g. 3y + 2x = 6,
          2y = 4x - 6, 4y - 3x = 8) into y = mx + c first to classify pairs
          as parallel, perpendicular, or neither
  - KP 3: Parallel/perpendicular gradients (including fractions like -3/4 <-> 4/3),
          solving for an unknown gradient parameter k, and writing the equation
          y = mx + c of a parallel line with a given y-intercept (0 ; c)
  - KP 4: Testing whether a point (x ; y) lies on a line by computing LHS and
          RHS separately (yes / no, or MCQ among points A, B, C, D), and solving
          for a missing coordinate k so that (k ; y_1) or (x_1 ; k) lies on the line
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

NODE_ID = "gr9_pfa_018"

_RULE_SUMMARY_BY_KP: dict[int, str] = {
    1: (
        "**Parallel and Perpendicular Lines From Standard Form ($y = mx + c$) and Special Lines:**\n"
        "1. Read the gradient $m$ directly from each equation in standard form $y = mx + c$.\n"
        "2. **Parallel lines** have equal gradients ($m_1 = m_2$, $c_1 \\neq c_2$), or both are vertical ($x = k_1$ and $x = k_2$).\n"
        "3. **Perpendicular lines** satisfy $m_1 \\times m_2 = -1$, or consist of one horizontal line ($y = c$) and one vertical line ($x = k$)."
    ),
    2: (
        "**Rewriting Into Standard Form ($y = mx + c$) First to Classify Lines:**\n"
        "1. Never read the gradient before $y$ is completely isolated on its own.\n"
        "2. Rewrite any equation not yet in standard form into $y = mx + c$ with one equals sign per line.\n"
        "3. Compare $m_1$ and $m_2$: parallel if $m_1 = m_2$ ($c_1 \\neq c_2$), perpendicular if $m_1 \\times m_2 = -1$, otherwise neither."
    ),
    3: (
        "**Parallel/Perpendicular Gradients, Unknown $k$, and Parallel Line With Given $y$-Intercept:**\n"
        "1. For a **parallel** line, keep $m_2 = m_1$; for a **perpendicular** line, switch the sign and flip the fraction ($m_1 \\times m_2 = -1$).\n"
        "2. To solve for $k$, set up $m_1 = m_2$ (parallel) or $m_1 \\times m_2 = -1$ (perpendicular) with one equals sign per line.\n"
        "3. To write a parallel line with a new $y$-intercept $(0\\ ;\\ c)$, keep $m$ and substitute $c$ into $y = mx + c$."
    ),
    4: (
        "**Testing Whether a Point Lies on a Line ($\\text{LHS} = \\text{RHS}$) and Missing Coordinate $k$:**\n"
        "1. Substitute $x$ and $y$ into the Left-Hand Side ($\\text{LHS}$) and Right-Hand Side ($\\text{RHS}$) **separately**.\n"
        "2. If $\\text{LHS} = \\text{RHS}$, the point satisfies the equation and lies on the line (`yes`); if $\\text{LHS} \\neq \\text{RHS}$, it does not (`no`).\n"
        "3. When told a point $(k\\ ;\\ y_1)$ or $(x_1\\ ;\\ k)$ lies on the line, set $\\text{LHS} = \\text{RHS}$ and solve for $k$ with one equals sign per line."
    ),
}

_TIER_SLOTS: dict[int, list[tuple[str, str]]] = {
    1: [
        ("pfa_par_perp_classify_std", "classify_standard_pair"),
        ("pfa_par_perp_classify_std", "classify_special_pair"),
        ("pfa_par_perp_classify_std", "classify_standard_pair"),
        ("pfa_par_perp_graph_match", "graph_identify_par_perp"),
    ],
    2: [
        ("pfa_par_perp_classify_rearranged", "classify_one_rearranged"),
        ("pfa_par_perp_classify_rearranged", "classify_both_rearranged"),
    ],
    3: [
        ("pfa_par_perp_gradient_and_k", "grad_from_eq"),
        ("pfa_par_perp_gradient_and_k", "solve_unknown_k"),
        ("pfa_par_eq_given_yint", "parallel_line_with_yint"),
        ("pfa_par_perp_gradient_and_k", "grad_from_eq"),
    ],
    4: [
        ("pfa_test_point_lhs_rhs", "test_point_yes_no"),
        ("pfa_test_point_mcq", "test_point_which_lies_on"),
        ("pfa_solve_missing_coord_k", "solve_missing_coord_k"),
        ("pfa_test_point_lhs_rhs", "test_point_yes_no"),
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


def _format_eq_latex(m: Fraction, c: Fraction) -> str:
    """Clean LaTeX linear equation string with SA decimal commas or \\dfrac."""
    if m == 0:
        return f"y = {_frac_to_sa_latex(c)}"
    if m == 1:
        mx_part = "x"
    elif m == -1:
        mx_part = "-x"
    else:
        mx_part = f"{_frac_to_dfrac_latex(m)}x"

    if c == 0:
        return f"y = {mx_part}"
    if c > 0:
        return f"y = {mx_part} + {_frac_to_sa_latex(c)}"
    return f"y = {mx_part} - {_frac_to_sa_latex(abs(c))}"


def _format_eq_diagram_label(m: Fraction, c: Fraction) -> str:
    """Plain-text SA CAPS label for Cartesian diagrams (never LaTeX)."""
    return _format_eq_canonical(m, c)


def _format_rearranged_eq_latex(m: Fraction, c: Fraction, style: str, mult: int = 2) -> str:
    """Format y = mx + c as a rearranged linear equation not yet in standard form.

    Styles:
      - ``by_equals``: ``by = ax + d``
      - ``by_plus_ax``: ``by + (-a)x = d`` (e.g. ``3y + 2x = 6`` or ``4y - 3x = 8``)
    """
    denom = m.denominator
    b = denom * mult if denom == 1 else denom
    a = int(m * b)
    d = int(c * b)

    def _term(coeff: int, var: str, first: bool = True) -> str:
        if first:
            if coeff == 1:
                return var
            if coeff == -1:
                return f"-{var}"
            return f"{coeff}{var}"
        if coeff == 1:
            return f"+ {var}"
        if coeff == -1:
            return f"- {var}"
        if coeff > 0:
            return f"+ {coeff}{var}"
        return f"- {abs(coeff)}{var}"

    if style == "by_equals":
        lhs = _term(b, "y", first=True)
        rhs_x = _term(a, "x", first=True)
        if d == 0:
            rhs = rhs_x
        elif d > 0:
            rhs = f"{rhs_x} + {d}"
        else:
            rhs = f"{rhs_x} - {abs(d)}"
        return f"{lhs} = {rhs}"

    lhs_y = _term(b, "y", first=True)
    lhs_x = _term(-a, "x", first=False)
    return f"{lhs_y} {lhs_x} = {d}"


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
    x_min = min(-4, min(xs) - 2)
    x_max = max(4, max(xs) + 2)
    y_min = min(-4, min(ys) - 2)
    y_max = max(4, max(ys) + 2)
    return {
        "xMin": x_min,
        "xMax": x_max,
        "yMin": y_min,
        "yMax": y_max,
        "xStep": 1,
        "yStep": 1,
    }


def _safe_build_pair_diagram(
    *,
    line1_spec: tuple[str, Fraction | None, Fraction | None, int | None, str],
    line2_spec: tuple[str, Fraction | None, Fraction | None, int | None, str],
    highlight_points: list[tuple[str, int, int, str, str]],
    alt_text: str,
    domain: dict[str, int] | None = None,
) -> dict[str, Any]:
    """Build a guaranteed-valid 2-line Cartesian diagram spec with fallback domains."""
    pts_for_dom = [(p[1], p[2]) for p in highlight_points]
    base_dom = domain if domain is not None else _compute_tight_domain(pts_for_dom)

    candidates = [
        base_dom,
        {
            "xMin": base_dom["xMin"] - 1,
            "xMax": base_dom["xMax"] + 1,
            "yMin": base_dom["yMin"] - 1,
            "yMax": base_dom["yMax"] + 1,
            "xStep": 1,
            "yStep": 1,
        },
        {"xMin": -6, "xMax": 6, "yMin": -6, "yMax": 6, "xStep": 1, "yStep": 1},
    ]

    for dom in candidates:
        x_span = dom["xMax"] - dom["xMin"]
        y_span = dom["yMax"] - dom["yMin"]
        axes = _make_axes_config(
            x_tick_step=2 if x_span > 10 else 1,
            y_tick_step=2 if y_span > 10 else 1,
        )
        lines = []
        for idx, (lid, m, c, vx, lbl) in enumerate((line1_spec, line2_spec)):
            role = "primary" if idx == 0 else "secondary"
            if vx is not None:
                lines.append(
                    make_cartesian_line(lid, domain=dom, vertical_x=vx, label=lbl, color_role=role)
                )
            else:
                assert m is not None and c is not None
                lines.append(
                    make_cartesian_line(
                        lid,
                        domain=dom,
                        slope=float(m),
                        y_intercept=float(c),
                        label=lbl,
                        color_role=role,
                    )
                )

        points = [
            make_cartesian_point(pid, px, py, label=plbl, show_coords=True, color_role=prole)
            for pid, px, py, plbl, prole in highlight_points
        ]

        try:
            spec = build_cartesian_spec(
                domain=dom,
                axes=axes,
                lines=lines,
                points=points,
                alt_text=alt_text,
            )
            if validate_cartesian_spec(spec) == []:
                return spec
        except Exception:
            pass

    # Clean unlabeled-line fallback (still 100% validated)
    dom = {"xMin": -6, "xMax": 6, "yMin": -6, "yMax": 6, "xStep": 1, "yStep": 1}
    axes = _make_axes_config(x_tick_step=2, y_tick_step=2)
    lines = []
    for idx, (lid, m, c, vx, _lbl) in enumerate((line1_spec, line2_spec)):
        role = "primary" if idx == 0 else "secondary"
        if vx is not None:
            lines.append(make_cartesian_line(lid, domain=dom, vertical_x=vx, color_role=role))
        else:
            assert m is not None and c is not None
            lines.append(
                make_cartesian_line(
                    lid, domain=dom, slope=float(m), y_intercept=float(c), color_role=role
                )
            )
    points = [
        make_cartesian_point(pid, px, py, label=plbl, show_coords=True, color_role=prole)
        for pid, px, py, plbl, prole in highlight_points
    ]
    return build_cartesian_spec(
        domain=dom,
        axes=axes,
        lines=lines,
        points=points,
        alt_text=alt_text,
    )


def _safe_build_point_test_diagram(
    *,
    m: Fraction,
    c: Fraction,
    line_label: str,
    points_data: list[tuple[str, int, int, str, str, str]],
    alt_text: str,
) -> dict[str, Any]:
    """Build a guaranteed-valid 1-line + points Cartesian diagram for KP 4 point testing."""
    pts_for_dom = [(p[1], p[2]) for p in points_data]
    base_dom = _compute_tight_domain(pts_for_dom)
    candidates = [
        base_dom,
        {
            "xMin": base_dom["xMin"] - 1,
            "xMax": base_dom["xMax"] + 1,
            "yMin": base_dom["yMin"] - 1,
            "yMax": base_dom["yMax"] + 1,
            "xStep": 1,
            "yStep": 1,
        },
        {"xMin": -6, "xMax": 6, "yMin": -8, "yMax": 8, "xStep": 1, "yStep": 1},
    ]
    for dom in candidates:
        x_span = dom["xMax"] - dom["xMin"]
        y_span = dom["yMax"] - dom["yMin"]
        axes = _make_axes_config(
            x_tick_step=2 if x_span > 10 else 1,
            y_tick_step=2 if y_span > 10 else 1,
        )
        lines = [
            make_cartesian_line(
                "line_1",
                domain=dom,
                slope=float(m),
                y_intercept=float(c),
                label=line_label,
                color_role="primary",
            )
        ]
        points = [
            make_cartesian_point(
                pid,
                px,
                py,
                label=plbl,
                show_coords=True,
                marker=pmarker,
                color_role=prole,
            )
            for pid, px, py, plbl, pmarker, prole in points_data
        ]
        try:
            spec = build_cartesian_spec(
                domain=dom,
                axes=axes,
                lines=lines,
                points=points,
                alt_text=alt_text,
            )
            if validate_cartesian_spec(spec) == []:
                return spec
        except Exception:
            pass

    dom = base_dom
    x_span = dom["xMax"] - dom["xMin"]
    y_span = dom["yMax"] - dom["yMin"]
    axes = _make_axes_config(
        x_tick_step=2 if x_span > 10 else 1,
        y_tick_step=2 if y_span > 10 else 1,
    )
    lines = [
        make_cartesian_line(
            "line_1", domain=dom, slope=float(m), y_intercept=float(c), color_role="primary"
        )
    ]
    points = [
        make_cartesian_point(
            pid, px, py, label=plbl, show_coords=True, marker=pmarker, color_role=prole
        )
        for pid, px, py, plbl, pmarker, prole in points_data
    ]
    return build_cartesian_spec(
        domain=dom, axes=axes, lines=lines, points=points, alt_text=alt_text
    )


# ---------------------------------------------------------------------------
# Pre-Validated Cartesian Diagram Pools
# ---------------------------------------------------------------------------


@lru_cache(maxsize=1)
def _kp1_graph_match_pool() -> list[dict[str, Any]]:
    """Pre-validated 3-line (A, B, C) Cartesian graph match items for KP 1."""
    raw_configs = [
        # (ask_rel, m_ref, c_ref, lines=[(letter, m, c)], target_letter)
        ("parallel", Fraction(2), Fraction(1), [("A", Fraction(2), Fraction(-2)), ("B", Fraction(-2), Fraction(1)), ("C", Fraction(-1, 2), Fraction(2))], "A"),
        ("perpendicular", Fraction(2), Fraction(-1), [("A", Fraction(2), Fraction(2)), ("B", Fraction(-1, 2), Fraction(1)), ("C", Fraction(1, 2), Fraction(-2))], "B"),
        ("parallel", Fraction(-1), Fraction(3), [("A", Fraction(1), Fraction(-1)), ("B", Fraction(-2), Fraction(1)), ("C", Fraction(-1), Fraction(-2))], "C"),
        ("perpendicular", Fraction(-1), Fraction(2), [("A", Fraction(1), Fraction(-2)), ("B", Fraction(-1), Fraction(-1)), ("C", Fraction(-2), Fraction(2))], "A"),
        ("parallel", Fraction(1, 2), Fraction(-1), [("A", Fraction(-2), Fraction(1)), ("B", Fraction(1, 2), Fraction(2)), ("C", Fraction(-1, 2), Fraction(-2))], "B"),
        ("perpendicular", Fraction(1, 2), Fraction(1), [("A", Fraction(1, 2), Fraction(-2)), ("B", Fraction(2), Fraction(1)), ("C", Fraction(-2), Fraction(2))], "C"),
        ("parallel", Fraction(-2), Fraction(-1), [("A", Fraction(-2), Fraction(2)), ("B", Fraction(1, 2), Fraction(-2)), ("C", Fraction(2), Fraction(1))], "A"),
        ("perpendicular", Fraction(-2), Fraction(1), [("A", Fraction(-2), Fraction(-2)), ("B", Fraction(1, 2), Fraction(-1)), ("C", Fraction(-1, 2), Fraction(2))], "B"),
        ("parallel", Fraction(1), Fraction(-2), [("A", Fraction(-1), Fraction(2)), ("B", Fraction(2), Fraction(-1)), ("C", Fraction(1), Fraction(2))], "C"),
        ("perpendicular", Fraction(1), Fraction(1), [("A", Fraction(-1), Fraction(-1)), ("B", Fraction(1), Fraction(-2)), ("C", Fraction(2), Fraction(1))], "A"),
    ]
    dom = {"xMin": -5, "xMax": 5, "yMin": -5, "yMax": 5, "xStep": 1, "yStep": 1}
    axes = _make_axes_config(1, 1)
    roles = ["primary", "secondary", "accent"]
    validated: list[dict[str, Any]] = []
    for ask_rel, m_ref, c_ref, line_defs, target_letter in raw_configs:
        lines = []
        for idx, (letter, m_val, c_val) in enumerate(line_defs):
            lines.append(
                make_cartesian_line(
                    f"line_{letter.lower()}",
                    domain=dom,
                    slope=float(m_val),
                    y_intercept=float(c_val),
                    label=letter,
                    color_role=roles[idx],
                )
            )
        alt = (
            f"Cartesian plane showing three labelled straight lines A, B, and C "
            f"to compare against the reference line {_format_eq_diagram_label(m_ref, c_ref)}."
        )
        spec = build_cartesian_spec(
            domain=dom,
            axes=axes,
            lines=lines,
            points=[],
            alt_text=alt,
        )
        if validate_cartesian_spec(spec) == []:
            validated.append(
                {
                    "ask_rel": ask_rel,
                    "m_ref": m_ref,
                    "c_ref": c_ref,
                    "line_defs": line_defs,
                    "target_letter": target_letter,
                    "diagram_spec": spec,
                }
            )
    assert len(validated) >= 6
    return validated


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
            if task["task_id"] == task_id:
                return task
    raise KeyError(f"Task {task_id!r} not found in {NODE_ID} spec.json")


def _sample_params(
    kp_level: int,
    task_id: str,
    sub_variant: str,
    rng: random.Random,
    seed: int | None,
) -> dict[str, Any]:
    # ------------------------------------------------------------------
    # KP 1: Classify standard form, special lines, and Cartesian match
    # ------------------------------------------------------------------
    if sub_variant == "classify_standard_pair":
        rel = rng.choice(["parallel", "perpendicular", "neither"])
        m1 = rng.choice(
            [
                Fraction(2),
                Fraction(-2),
                Fraction(3),
                Fraction(-3),
                Fraction(1, 2),
                Fraction(-1, 2),
                Fraction(2, 3),
                Fraction(-2, 3),
                Fraction(3, 4),
                Fraction(-3, 4),
            ]
        )
        c1 = Fraction(rng.choice([-4, -3, -2, -1, 1, 2, 3, 4]))
        c2 = Fraction(rng.choice([v for v in (-4, -3, -2, -1, 1, 2, 3, 4) if v != int(c1)]))
        if rel == "parallel":
            m2 = m1
        elif rel == "perpendicular":
            m2 = -Fraction(1, 1) / m1
        else:
            neither_choices = [
                -m1,
                Fraction(1, 1) / m1,
                m1 + 1 if m1 + 1 != 0 else m1 - 1,
            ]
            m2 = rng.choice([m for m in neither_choices if m != m1 and m * m1 != -1 and m != 0])
        return {
            "task_id": task_id,
            "sub_variant": sub_variant,
            "rel": rel,
            "m1": m1,
            "c1": c1,
            "m2": m2,
            "c2": c2,
        }

    if sub_variant == "classify_special_pair":
        case_kind = rng.choice(["horiz_vert", "two_vert", "two_horiz", "horiz_slanted", "vert_slanted"])
        k1 = rng.choice([-4, -3, -2, -1, 1, 2, 3, 4])
        k2 = rng.choice([v for v in (-4, -3, -2, -1, 1, 2, 3, 4) if v != k1])
        m_s = Fraction(rng.choice([-3, -2, -1, 1, 2, 3]))
        c_s = Fraction(rng.choice([-3, -2, -1, 1, 2, 3]))
        if case_kind == "horiz_vert":
            rel = "perpendicular"
        elif case_kind in ("two_vert", "two_horiz"):
            rel = "parallel"
        else:
            rel = "neither"
        return {
            "task_id": task_id,
            "sub_variant": sub_variant,
            "case_kind": case_kind,
            "rel": rel,
            "k1": k1,
            "k2": k2,
            "m_s": m_s,
            "c_s": c_s,
        }

    if sub_variant == "graph_identify_par_perp":
        pool = _kp1_graph_match_pool()
        idx = ((seed - 1) // len(_TIER_SLOTS[kp_level])) % len(pool) if seed is not None else rng.randrange(len(pool))
        item = pool[idx]
        return {
            "task_id": task_id,
            "sub_variant": sub_variant,
            **item,
        }

    # ------------------------------------------------------------------
    # KP 2: Rewriting equations not yet in standard form into y = mx + c
    # ------------------------------------------------------------------
    if sub_variant in ("classify_one_rearranged", "classify_both_rearranged"):
        rel = rng.choice(["parallel", "perpendicular", "neither"])
        m1 = rng.choice(
            [
                Fraction(2),
                Fraction(-2),
                Fraction(3),
                Fraction(-3),
                Fraction(1, 2),
                Fraction(-1, 2),
                Fraction(2, 3),
                Fraction(-2, 3),
                Fraction(3, 4),
                Fraction(-3, 4),
            ]
        )
        c1 = Fraction(rng.choice([-3, -2, -1, 1, 2, 3]))
        c2 = Fraction(rng.choice([v for v in (-3, -2, -1, 1, 2, 3) if v != int(c1)]))
        if rel == "parallel":
            m2 = m1
        elif rel == "perpendicular":
            m2 = -Fraction(1, 1) / m1
        else:
            neither_choices = [-m1, Fraction(1, 1) / m1]
            m2 = rng.choice([m for m in neither_choices if m != m1 and m * m1 != -1 and m != 0])
        style1 = rng.choice(["by_plus_ax", "by_equals"])
        style2 = rng.choice(["by_plus_ax", "by_equals"])
        mult1 = rng.choice([2, 3])
        mult2 = rng.choice([2, 3])
        return {
            "task_id": task_id,
            "sub_variant": sub_variant,
            "rel": rel,
            "m1": m1,
            "c1": c1,
            "m2": m2,
            "c2": c2,
            "style1": style1,
            "style2": style2,
            "mult1": mult1,
            "mult2": mult2,
        }

    # ------------------------------------------------------------------
    # KP 3: Gradients (incl. fractions), unknown k, parallel line w/ y-int
    # ------------------------------------------------------------------
    if sub_variant == "grad_from_eq":
        ask_rel = rng.choice(["parallel", "perpendicular"])
        use_rearranged = rng.choice([False, True])
        m1 = rng.choice(
            [
                Fraction(2),
                Fraction(-2),
                Fraction(3),
                Fraction(-3),
                Fraction(4),
                Fraction(-4),
                Fraction(1, 2),
                Fraction(-1, 2),
                Fraction(2, 3),
                Fraction(-2, 3),
                Fraction(3, 4),
                Fraction(-3, 4),
                Fraction(2, 5),
                Fraction(-2, 5),
            ]
        )
        c1 = Fraction(rng.choice([-4, -3, -2, -1, 1, 2, 3, 4]))
        ans_m = m1 if ask_rel == "parallel" else -Fraction(1, 1) / m1
        style = rng.choice(["by_plus_ax", "by_equals"])
        mult = rng.choice([2, 3])
        return {
            "task_id": task_id,
            "sub_variant": sub_variant,
            "ask_rel": ask_rel,
            "use_rearranged": use_rearranged,
            "m1": m1,
            "c1": c1,
            "ans_m": ans_m,
            "style": style,
            "mult": mult,
        }

    if sub_variant == "solve_unknown_k":
        ask_rel = rng.choice(["parallel", "perpendicular"])
        m1 = rng.choice(
            [
                Fraction(2),
                Fraction(-2),
                Fraction(3),
                Fraction(-3),
                Fraction(4),
                Fraction(-4),
                Fraction(1, 2),
                Fraction(-1, 2),
                Fraction(2, 3),
                Fraction(-2, 3),
                Fraction(3, 4),
                Fraction(-3, 4),
            ]
        )
        c1 = Fraction(rng.choice([-4, -3, -2, -1, 1, 2, 3, 4]))
        c2 = Fraction(rng.choice([v for v in (-4, -3, -2, -1, 1, 2, 3, 4) if v != int(c1)]))
        ans_m = m1 if ask_rel == "parallel" else -Fraction(1, 1) / m1
        return {
            "task_id": task_id,
            "sub_variant": sub_variant,
            "ask_rel": ask_rel,
            "m1": m1,
            "c1": c1,
            "c2": c2,
            "ans_m": ans_m,
        }

    if sub_variant == "parallel_line_with_yint":
        use_rearranged = rng.choice([False, True])
        m1 = rng.choice(
            [
                Fraction(2),
                Fraction(-2),
                Fraction(3),
                Fraction(-3),
                Fraction(1),
                Fraction(-1),
                Fraction(1, 2),
                Fraction(-1, 2),
                Fraction(2, 3),
                Fraction(-2, 3),
            ]
        )
        c1 = Fraction(rng.choice([-4, -3, -2, -1, 1, 2, 3, 4]))
        c2 = Fraction(rng.choice([v for v in (-5, -4, -3, -2, -1, 1, 2, 3, 4, 5) if v != int(c1)]))
        style = rng.choice(["by_plus_ax", "by_equals"])
        mult = rng.choice([2, 3])
        return {
            "task_id": task_id,
            "sub_variant": sub_variant,
            "use_rearranged": use_rearranged,
            "m1": m1,
            "c1": c1,
            "c2": c2,
            "style": style,
            "mult": mult,
        }

    # ------------------------------------------------------------------
    # KP 4: Testing points (LHS = RHS) & solving for missing coordinate k
    # ------------------------------------------------------------------
    if sub_variant == "test_point_yes_no":
        is_on = rng.choice([True, False])
        use_rearranged = rng.choice([False, True])
        m = Fraction(rng.choice([-3, -2, -1, 1, 2, 3]))
        c = Fraction(rng.choice([-5, -4, -3, -2, -1, 1, 2, 3, 4, 5]))
        px = rng.choice([-3, -2, -1, 1, 2, 3, 4])
        true_y = int(m * px + c)
        # Keep true_y within clean visual range
        while abs(true_y) > 8:
            px = rng.choice([-2, -1, 1, 2])
            true_y = int(m * px + c)
        if is_on:
            py = true_y
        else:
            offset = rng.choice([-3, -2, -1, 1, 2, 3])
            py = true_y + offset
            if abs(py) > 9:
                py = true_y - offset
        style = rng.choice(["by_plus_ax", "by_equals"])
        mult = 2
        return {
            "task_id": task_id,
            "sub_variant": sub_variant,
            "is_on": is_on,
            "use_rearranged": use_rearranged,
            "m": m,
            "c": c,
            "px": px,
            "py": py,
            "true_y": true_y,
            "style": style,
            "mult": mult,
        }

    if sub_variant == "test_point_which_lies_on":
        m = Fraction(rng.choice([-2, -1, 1, 2]))
        c = Fraction(rng.choice([-3, -2, -1, 1, 2, 3]))
        valid_xs = [x for x in (-3, -2, -1, 1, 2, 3, 4) if abs(int(m * x + c)) <= 6]
        xs = rng.sample(valid_xs, 4)
        correct_idx = rng.randrange(4)
        letters = ["A", "B", "C", "D"]
        pts: list[tuple[str, int, int]] = []
        for idx, x_val in enumerate(xs):
            y_on = int(m * x_val + c)
            if idx == correct_idx:
                pts.append((letters[idx], x_val, y_on))
            else:
                delta = rng.choice([-2, -1, 1, 2])
                pts.append((letters[idx], x_val, y_on + delta))
        return {
            "task_id": task_id,
            "sub_variant": sub_variant,
            "m": m,
            "c": c,
            "points": pts,
            "target_letter": letters[correct_idx],
            "correct_idx": correct_idx,
        }

    # sub_variant == "solve_missing_coord_k"
    missing_var = rng.choice(["x", "y"])
    m = Fraction(rng.choice([-3, -2, -1, 1, 2, 3]))
    c = Fraction(rng.choice([-5, -4, -3, -2, -1, 1, 2, 3, 4, 5]))
    px = rng.choice([-4, -3, -2, -1, 1, 2, 3, 4])
    py = int(m * px + c)
    while abs(py) > 9:
        px = rng.choice([-2, -1, 1, 2])
        py = int(m * px + c)
    ans_k = Fraction(px) if missing_var == "x" else Fraction(py)
    return {
        "task_id": task_id,
        "sub_variant": sub_variant,
        "missing_var": missing_var,
        "m": m,
        "c": c,
        "px": px,
        "py": py,
        "ans_k": ans_k,
    }


# ---------------------------------------------------------------------------
# Problem Rendering (Prompt, Worked Example, Diagram, Solution Steps)
# ---------------------------------------------------------------------------


def _render_problem_parts(params: dict[str, Any]) -> dict[str, Any]:
    sv = params["sub_variant"]

    # ------------------------------------------------------------------
    # KP 1
    # ------------------------------------------------------------------
    if sv == "classify_standard_pair":
        m1, c1, m2, c2 = params["m1"], params["c1"], params["m2"], params["c2"]
        rel = params["rel"]
        eq1 = _format_eq_latex(m1, c1)
        eq2 = _format_eq_latex(m2, c2)
        prompt = (
            f"Consider the two straight lines in standard form:\n\n"
            f"- Line 1: ${eq1}$\n"
            f"- Line 2: ${eq2}$\n\n"
            f"Compare their gradients and classify the two lines as `parallel`, `perpendicular`, or `neither`."
        )
        m1_l = _frac_to_sa_latex(m1)
        m2_l = _frac_to_sa_latex(m2)
        prod = m1 * m2
        prod_l = _frac_to_sa_latex(prod)
        modelled = [
            WorkedExampleStep(
                step_latex=f"$m_1 = {m1_l}$",
                explanation_short="Read the gradient of Line 1 directly from standard form $y = mx + c$.",
            ),
            WorkedExampleStep(
                step_latex=f"$m_2 = {m2_l}$",
                explanation_short="Read the gradient of Line 2 directly from standard form $y = mx + c$.",
            ),
            WorkedExampleStep(
                step_latex=f"$p = {m1_l} \\times {_bracket_neg(m2)}$",
                explanation_short="Multiply $m_1$ and $m_2$ to find their product $p$ (check if $p = -1$ for perpendicular, or $m_1 = m_2$ for parallel).",
            ),
        ]
        faded_prompt = r"$p = \square$"
        faded_canonical = _frac_to_sa_str(prod)
        sol = [
            f"Read both gradients from standard form $y = mx + c$: $m_1 = {m1_l}$ and $m_2 = {m2_l}$.",
            f"Check equal gradients ($m_1 = m_2$) and the gradient product: $m_1 \\times m_2 = {prod_l}$.",
            f"Therefore, the two lines are **{rel}**.",
        ]
        diag = _safe_build_pair_diagram(
            line1_spec=("l1", m1, c1, None, _format_eq_diagram_label(m1, c1)),
            line2_spec=("l2", m2, c2, None, _format_eq_diagram_label(m2, c2)),
            highlight_points=[
                ("p1", 0, int(c1), format_sa_coord(0, int(c1)), "primary"),
                ("p2", 0, int(c2), format_sa_coord(0, int(c2)), "secondary"),
            ],
            alt_text=f"Cartesian plane comparing {_format_eq_diagram_label(m1, c1)} and {_format_eq_diagram_label(m2, c2)}.",
        )
        return {
            "prompt_sa": prompt,
            "target_list": [rel],
            "ans_display": rel,
            "modelled": modelled,
            "faded_prompt": faded_prompt,
            "faded_canonical": faded_canonical,
            "solution_steps": sol,
            "diagram_spec": None,
            "we_diagram_spec": diag,
            "seed_extra": {"rel": rel, "m1_val": float(m1), "m2_val": float(m2)},
        }

    if sv == "classify_special_pair":
        ck = params["case_kind"]
        rel = params["rel"]
        k1, k2 = params["k1"], params["k2"]
        m_s, c_s = params["m_s"], params["c_s"]
        if ck == "horiz_vert":
            eq1, eq2 = f"y = {k1}", f"x = {k2}"
            l1 = ("l1", Fraction(0), Fraction(k1), None, eq1)
            l2 = ("l2", None, None, k2, eq2)
            pts = [("p1", k2, k1, format_sa_coord(k2, k1), "accent")]
            step1 = f"Line 1 (${eq1}$) is horizontal (gradient $0$)."
            step2 = f"Line 2 (${eq2}$) is vertical (undefined gradient)."
            k1_expr = f"0 - {abs(k1)}" if k1 < 0 else f"0 + {k1}"
            last_latex = f"$y = {k1_expr}$"
            last_expl = "A horizontal line and a vertical line are perpendicular; complete the $y$-coordinate of their intersection."
            faded_prompt = r"$y = \square$"
            faded_canonical = str(k1)
        elif ck == "two_vert":
            eq1, eq2 = f"x = {k1}", f"x = {k2}"
            l1 = ("l1", None, None, k1, eq1)
            l2 = ("l2", None, None, k2, eq2)
            pts = [
                ("p1", k1, 0, format_sa_coord(k1, 0), "primary"),
                ("p2", k2, 0, format_sa_coord(k2, 0), "secondary"),
            ]
            step1 = f"Line 1 (${eq1}$) is vertical (parallel to the $y$-axis)."
            step2 = f"Line 2 (${eq2}$) is also vertical (parallel to the $y$-axis) with ${k1} \\neq {k2}$."
            hi, lo = max(k1, k2), min(k1, k2)
            last_latex = f"$d = {hi} - {_bracket_neg(lo)}$"
            last_expl = "Both vertical lines are parallel and stay a constant horizontal distance $d$ apart."
            faded_prompt = r"$d = \square$"
            faded_canonical = str(hi - lo)
        elif ck == "two_horiz":
            eq1, eq2 = f"y = {k1}", f"y = {k2}"
            l1 = ("l1", Fraction(0), Fraction(k1), None, eq1)
            l2 = ("l2", Fraction(0), Fraction(k2), None, eq2)
            pts = [
                ("p1", 0, k1, format_sa_coord(0, k1), "primary"),
                ("p2", 0, k2, format_sa_coord(0, k2), "secondary"),
            ]
            step1 = f"Line 1 (${eq1}$) is horizontal ($m_1 = 0$)."
            step2 = f"Line 2 (${eq2}$) is horizontal ($m_2 = 0$) with ${k1} \\neq {k2}$."
            hi, lo = max(k1, k2), min(k1, k2)
            last_latex = f"$d = {hi} - {_bracket_neg(lo)}$"
            last_expl = "Both horizontal lines are parallel and stay a constant vertical distance $d$ apart."
            faded_prompt = r"$d = \square$"
            faded_canonical = str(hi - lo)
        elif ck == "horiz_slanted":
            eq1 = f"y = {k1}"
            eq2 = _format_eq_latex(m_s, c_s)
            l1 = ("l1", Fraction(0), Fraction(k1), None, eq1)
            l2 = ("l2", m_s, c_s, None, _format_eq_diagram_label(m_s, c_s))
            pts = [("p1", 0, k1, format_sa_coord(0, k1), "primary")]
            step1 = f"Line 1 (${eq1}$) is horizontal ($m_1 = 0$)."
            step2 = f"Line 2 (${eq2}$) is slanted with non-zero gradient $m_2 = {_frac_to_sa_latex(m_s)}$."
            m_expr = f"0 - {abs(int(m_s))}" if m_s < 0 else f"0 + {int(m_s)}"
            last_latex = f"$m_2 = {m_expr}$"
            last_expl = "The slanted line has a non-zero gradient, so this pair is neither parallel nor perpendicular."
            faded_prompt = r"$m_2 = \square$"
            faded_canonical = _frac_to_sa_str(m_s)
        else:
            eq1 = f"x = {k1}"
            eq2 = _format_eq_latex(m_s, c_s)
            l1 = ("l1", None, None, k1, eq1)
            l2 = ("l2", m_s, c_s, None, _format_eq_diagram_label(m_s, c_s))
            pts = [("p1", k1, 0, format_sa_coord(k1, 0), "primary")]
            step1 = f"Line 1 (${eq1}$) is vertical (undefined gradient)."
            step2 = f"Line 2 (${eq2}$) is slanted with non-zero gradient $m_2 = {_frac_to_sa_latex(m_s)}$."
            m_expr = f"0 - {abs(int(m_s))}" if m_s < 0 else f"0 + {int(m_s)}"
            last_latex = f"$m_2 = {m_expr}$"
            last_expl = "The slanted line has a finite gradient, so this pair is neither parallel nor perpendicular."
            faded_prompt = r"$m_2 = \square$"
            faded_canonical = _frac_to_sa_str(m_s)

        prompt = (
            f"Consider the two straight lines:\n\n"
            f"- Line 1: ${eq1}$\n"
            f"- Line 2: ${eq2}$\n\n"
            f"Classify the two lines as `parallel`, `perpendicular`, or `neither`."
        )
        modelled = [
            WorkedExampleStep(step_latex=f"${eq1}$", explanation_short=step1),
            WorkedExampleStep(step_latex=f"${eq2}$", explanation_short=step2),
            WorkedExampleStep(step_latex=last_latex, explanation_short=last_expl),
        ]
        sol = [step1, step2, f"Therefore, the two lines are **{rel}**."]
        diag = _safe_build_pair_diagram(
            line1_spec=l1,
            line2_spec=l2,
            highlight_points=pts,
            alt_text=f"Cartesian plane showing {eq1} and {eq2}.",
        )
        return {
            "prompt_sa": prompt,
            "target_list": [rel],
            "ans_display": rel,
            "modelled": modelled,
            "faded_prompt": faded_prompt,
            "faded_canonical": faded_canonical,
            "solution_steps": sol,
            "diagram_spec": None,
            "we_diagram_spec": diag,
            "seed_extra": {"rel": rel},
        }

    if sv == "graph_identify_par_perp":
        ask_rel = params["ask_rel"]
        m_ref: Fraction = params["m_ref"]
        c_ref: Fraction = params["c_ref"]
        target_letter: str = params["target_letter"]
        target_m = m_ref if ask_rel == "parallel" else -Fraction(1, 1) / m_ref
        eq_ref = _format_eq_latex(m_ref, c_ref)
        prompt = (
            f"Analyse the three labelled straight lines ($A$, $B$, and $C$) on the Cartesian plane below.\n\n"
            f"Which labelled line is **{ask_rel}** to the reference line ${eq_ref}$?"
        )
        if ask_rel == "parallel":
            m2_setup = (
                f"$m_2 = 0 + {_frac_to_sa_latex(m_ref)}$"
                if m_ref > 0
                else f"$m_2 = 0 - {_frac_to_sa_latex(abs(m_ref))}$"
            )
        else:
            m2_setup = f"$m_2 = -\\dfrac{{1}}{{{_bracket_neg(m_ref)}}}$"
        modelled = [
            WorkedExampleStep(
                step_latex=f"$m_1 = {_frac_to_sa_latex(m_ref)}$",
                explanation_short="Read the gradient $m_1$ of the reference line from standard form $y = mx + c$.",
            ),
            WorkedExampleStep(
                step_latex=m2_setup,
                explanation_short=(
                    "For a parallel line keep $m_2 = m_1$, then match this gradient on the plane."
                    if ask_rel == "parallel"
                    else "For a perpendicular line switch the sign and flip the fraction ($m_1 \\times m_2 = -1$)."
                ),
            ),
        ]
        faded_prompt = r"$m_2 = \square$"
        faded_canonical = _frac_to_sa_str(target_m)
        sol = [
            f"The reference line ${eq_ref}$ has gradient $m_1 = {_frac_to_sa_latex(m_ref)}$.",
            f"The required {ask_rel} gradient is $m_2 = {_frac_to_sa_latex(target_m)}$.",
            f"Checking the slopes on the Cartesian plane shows that **Line {target_letter}** has gradient ${_frac_to_sa_latex(target_m)}$.",
        ]
        spec_copy = copy.deepcopy(params["diagram_spec"])
        return {
            "prompt_sa": prompt,
            "target_list": [target_letter],
            "ans_display": target_letter,
            "modelled": modelled,
            "faded_prompt": faded_prompt,
            "faded_canonical": faded_canonical,
            "solution_steps": sol,
            "diagram_spec": spec_copy,
            "we_diagram_spec": copy.deepcopy(params["diagram_spec"]),
            "seed_extra": {"target_letter": target_letter, "ask_rel": ask_rel},
        }

    # ------------------------------------------------------------------
    # KP 2: Rewriting equations not yet in standard form into y = mx + c
    # ------------------------------------------------------------------
    if sv in ("classify_one_rearranged", "classify_both_rearranged"):
        m1, c1, m2, c2 = params["m1"], params["c1"], params["m2"], params["c2"]
        rel = params["rel"]
        eq1_raw = _format_rearranged_eq_latex(m1, c1, params["style1"], params["mult1"])
        eq1_std = _format_eq_latex(m1, c1)
        if sv == "classify_both_rearranged":
            eq2_raw = _format_rearranged_eq_latex(m2, c2, params["style2"], params["mult2"])
        else:
            eq2_raw = _format_eq_latex(m2, c2)
        eq2_std = _format_eq_latex(m2, c2)

        prompt = (
            f"Consider the two straight lines:\n\n"
            f"- Line 1: ${eq1_raw}$\n"
            f"- Line 2: ${eq2_raw}$\n\n"
            f"Rewrite any equation not yet in standard form into $y = mx + c$ first, then classify the two lines as `parallel`, `perpendicular`, or `neither`."
        )
        m1_l = _frac_to_sa_latex(m1)
        m2_l = _frac_to_sa_latex(m2)
        prod = m1 * m2
        prod_l = _frac_to_sa_latex(prod)
        modelled = [
            WorkedExampleStep(
                step_latex=f"${eq1_std}$",
                explanation_short=f"Rewrite Line 1 (${eq1_raw}$) into standard form $y = mx + c$ to read $m_1 = {m1_l}$.",
            ),
            WorkedExampleStep(
                step_latex=f"${eq2_std}$",
                explanation_short=(
                    f"Rewrite Line 2 (${eq2_raw}$) into standard form $y = mx + c$ to read $m_2 = {m2_l}$."
                    if sv == "classify_both_rearranged"
                    else f"Read the gradient of Line 2 directly from standard form: $m_2 = {m2_l}$."
                ),
            ),
            WorkedExampleStep(
                step_latex=f"$p = {m1_l} \\times {_bracket_neg(m2)}$",
                explanation_short="Multiply $m_1$ and $m_2$ to find their product $p$ (verify whether $p = -1$ or $m_1 = m_2$).",
            ),
        ]
        faded_prompt = r"$p = \square$"
        faded_canonical = _frac_to_sa_str(prod)
        sol = [
            f"Rewrite Line 1 into standard form: ${eq1_std}$, so $m_1 = {m1_l}$.",
            f"Line 2 in standard form is ${eq2_std}$, so $m_2 = {m2_l}$.",
            f"Since $m_1 \\times m_2 = {prod_l}$, the two lines are **{rel}**.",
        ]
        diag = _safe_build_pair_diagram(
            line1_spec=("l1", m1, c1, None, _format_eq_diagram_label(m1, c1)),
            line2_spec=("l2", m2, c2, None, _format_eq_diagram_label(m2, c2)),
            highlight_points=[
                ("p1", 0, int(c1), format_sa_coord(0, int(c1)), "primary"),
                ("p2", 0, int(c2), format_sa_coord(0, int(c2)), "secondary"),
            ],
            alt_text=f"Cartesian plane comparing {_format_eq_diagram_label(m1, c1)} and {_format_eq_diagram_label(m2, c2)}.",
        )
        return {
            "prompt_sa": prompt,
            "target_list": [rel],
            "ans_display": rel,
            "modelled": modelled,
            "faded_prompt": faded_prompt,
            "faded_canonical": faded_canonical,
            "solution_steps": sol,
            "diagram_spec": None,
            "we_diagram_spec": diag,
            "seed_extra": {"rel": rel, "m1_val": float(m1), "m2_val": float(m2)},
        }

    # ------------------------------------------------------------------
    # KP 3: Gradients, unknown k, and parallel line with given y-intercept
    # ------------------------------------------------------------------
    if sv == "grad_from_eq":
        ask_rel = params["ask_rel"]
        m1: Fraction = params["m1"]
        c1: Fraction = params["c1"]
        ans_m: Fraction = params["ans_m"]
        eq_given = (
            _format_rearranged_eq_latex(m1, c1, params["style"], params["mult"])
            if params["use_rearranged"]
            else _format_eq_latex(m1, c1)
        )
        eq_std = _format_eq_latex(m1, c1)
        ans_str = _frac_to_sa_str(ans_m)
        ans_l = _frac_to_sa_latex(ans_m)
        m1_l = _frac_to_sa_latex(m1)
        prompt = (
            f"Determine the gradient of any straight line **{ask_rel}** to the line ${eq_given}$."
        )
        if ask_rel == "parallel":
            m2_setup = (
                f"$m_2 = 0 + {_frac_to_sa_latex(m1)}$"
                if m1 > 0
                else f"$m_2 = 0 - {_frac_to_sa_latex(abs(m1))}$"
            )
        else:
            m2_setup = f"$m_2 = {_perp_setup_latex(m1)}$"
        modelled = [
            WorkedExampleStep(
                step_latex=f"${eq_std}$",
                explanation_short=(
                    "Rewrite the equation into standard form $y = mx + c$ first."
                    if params["use_rearranged"]
                    else "The equation is already in standard form $y = mx + c$."
                ),
            ),
            WorkedExampleStep(
                step_latex=f"$m_1 = {m1_l}$",
                explanation_short="Read the gradient $m_1$ of the given line.",
            ),
            WorkedExampleStep(
                step_latex=m2_setup,
                explanation_short=(
                    "Parallel lines share equal gradients ($m_2 = m_1$)."
                    if ask_rel == "parallel"
                    else "Switch the sign and flip the fraction ($m_1 \\times m_2 = -1$)."
                ),
            ),
        ]
        faded_prompt = r"$m_2 = \square$"
        faded_canonical = ans_str
        sol = [
            f"In standard form $y = mx + c$, the given line is ${eq_std}$, so $m_1 = {m1_l}$.",
            (
                f"Parallel lines have equal gradients: $m_2 = {ans_l}$."
                if ask_rel == "parallel"
                else f"Perpendicular lines satisfy $m_1 \\times m_2 = -1$, so switch the sign and flip the fraction: $m_2 = {ans_l}$."
            ),
        ]
        c2 = Fraction(int(c1) + 2 if int(c1) <= 2 else int(c1) - 2)
        diag = _safe_build_pair_diagram(
            line1_spec=("l1", m1, c1, None, _format_eq_diagram_label(m1, c1)),
            line2_spec=("l2", ans_m, c2, None, _format_eq_diagram_label(ans_m, c2)),
            highlight_points=[("p1", 0, int(c1), format_sa_coord(0, int(c1)), "primary")],
            alt_text=f"Cartesian plane showing a line {ask_rel} to {_format_eq_diagram_label(m1, c1)}.",
        )
        return {
            "prompt_sa": prompt,
            "target_list": [ans_str],
            "ans_display": ans_str,
            "modelled": modelled,
            "faded_prompt": faded_prompt,
            "faded_canonical": faded_canonical,
            "solution_steps": sol,
            "diagram_spec": None,
            "we_diagram_spec": diag,
            "seed_extra": {"m1_val": float(m1), "ans_float": float(ans_m), "ask_rel": ask_rel},
        }

    if sv == "solve_unknown_k":
        ask_rel = params["ask_rel"]
        m1: Fraction = params["m1"]
        c1: Fraction = params["c1"]
        c2: Fraction = params["c2"]
        ans_m: Fraction = params["ans_m"]
        eq1 = _format_eq_latex(m1, c1)
        c2_part = f"+ {int(c2)}" if c2 > 0 else f"- {abs(int(c2))}"
        eq2 = f"y = kx {c2_part}"
        ans_str = _frac_to_sa_str(ans_m)
        ans_l = _frac_to_sa_latex(ans_m)
        m1_l = _frac_to_sa_latex(m1)
        prompt = (
            f"The straight line ${eq1}$ is **{ask_rel}** to the straight line ${eq2}$.\n\n"
            f"Determine the exact value of $k$."
        )
        rule_eq = f"k = {m1_l}" if ask_rel == "parallel" else f"{_bracket_neg(m1)} \\times k = -1"
        if ask_rel == "parallel":
            k_setup = (
                f"$k = 0 + {_frac_to_sa_latex(m1)}$"
                if m1 > 0
                else f"$k = 0 - {_frac_to_sa_latex(abs(m1))}$"
            )
        else:
            k_setup = f"$k = {_perp_setup_latex(m1)}$"
        modelled = [
            WorkedExampleStep(
                step_latex=f"$m_1 = {m1_l}$",
                explanation_short="Read the gradient $m_1$ from the first equation in standard form.",
            ),
            WorkedExampleStep(
                step_latex=f"${rule_eq}$",
                explanation_short=(
                    "Set the two gradients equal for parallel lines."
                    if ask_rel == "parallel"
                    else "Apply the perpendicular rule $m_1 \\times m_2 = -1$."
                ),
            ),
            WorkedExampleStep(
                step_latex=k_setup,
                explanation_short="Isolate $k$ to determine its exact value.",
            ),
        ]
        faded_prompt = r"$k = \square$"
        faded_canonical = ans_str
        sol = [
            f"Read both gradients: $m_1 = {m1_l}$ and $m_2 = k$.",
            f"Set up the {ask_rel} condition: ${rule_eq}$.",
            f"$k = {ans_l}$",
        ]
        diag = _safe_build_pair_diagram(
            line1_spec=("l1", m1, c1, None, _format_eq_diagram_label(m1, c1)),
            line2_spec=("l2", ans_m, c2, None, _format_eq_diagram_label(ans_m, c2)),
            highlight_points=[
                ("p1", 0, int(c1), format_sa_coord(0, int(c1)), "primary"),
                ("p2", 0, int(c2), format_sa_coord(0, int(c2)), "secondary"),
            ],
            alt_text=f"Cartesian plane showing {_format_eq_diagram_label(m1, c1)} and {_format_eq_diagram_label(ans_m, c2)}.",
        )
        return {
            "prompt_sa": prompt,
            "target_list": [ans_str],
            "ans_display": ans_str,
            "modelled": modelled,
            "faded_prompt": faded_prompt,
            "faded_canonical": faded_canonical,
            "solution_steps": sol,
            "diagram_spec": None,
            "we_diagram_spec": diag,
            "seed_extra": {"m1_val": float(m1), "ans_float": float(ans_m), "ask_rel": ask_rel},
        }

    if sv == "parallel_line_with_yint":
        m1: Fraction = params["m1"]
        c1: Fraction = params["c1"]
        c2: Fraction = params["c2"]
        eq_given = (
            _format_rearranged_eq_latex(m1, c1, params["style"], params["mult"])
            if params["use_rearranged"]
            else _format_eq_latex(m1, c1)
        )
        eq_std = _format_eq_latex(m1, c1)
        ans_eq = _format_eq_canonical(m1, c2)
        ans_eq_l = _format_eq_latex(m1, c2)
        m1_l = _frac_to_sa_latex(m1)
        c2_l = _frac_to_sa_latex(c2)
        yint_coord = _sa_coord_latex(0, c2)
        prompt = (
            f"Write the equation in standard form $y = mx + c$ of the straight line **parallel** to ${eq_given}$ "
            f"that has $y$-intercept ${yint_coord}$."
        )
        c_setup = f"$c = 0 + {int(c2)}$" if c2 > 0 else f"$c = 0 - {abs(int(c2))}$"
        modelled = [
            WorkedExampleStep(
                step_latex=f"${eq_std}$",
                explanation_short=(
                    "Rewrite the given equation into standard form $y = mx + c$ first."
                    if params["use_rearranged"]
                    else "The given equation is already in standard form $y = mx + c$."
                ),
            ),
            WorkedExampleStep(
                step_latex=f"$m = {m1_l}$",
                explanation_short="Parallel lines have the exact same gradient.",
            ),
            WorkedExampleStep(
                step_latex=c_setup,
                explanation_short=f"Identify the new $y$-intercept $c$ from ${yint_coord}$ to complete $y = mx + c$.",
            ),
        ]
        faded_prompt = r"$c = \square$"
        faded_canonical = _frac_to_sa_str(c2)
        sol = [
            f"From ${eq_std}$, the gradient is $m = {m1_l}$.",
            f"Because the new line is parallel, its gradient is also $m = {m1_l}$, and its $y$-intercept is $c = {c2_l}$.",
            f"The equation in standard form is ${ans_eq_l}$.",
        ]
        diag = _safe_build_pair_diagram(
            line1_spec=("l1", m1, c1, None, _format_eq_diagram_label(m1, c1)),
            line2_spec=("l2", m1, c2, None, _format_eq_diagram_label(m1, c2)),
            highlight_points=[
                ("p1", 0, int(c1), format_sa_coord(0, int(c1)), "primary"),
                ("p2", 0, int(c2), format_sa_coord(0, int(c2)), "accent"),
            ],
            alt_text=f"Cartesian plane showing parallel lines {_format_eq_diagram_label(m1, c1)} and {_format_eq_diagram_label(m1, c2)}.",
        )
        return {
            "prompt_sa": prompt,
            "target_list": [ans_eq],
            "ans_display": ans_eq,
            "modelled": modelled,
            "faded_prompt": faded_prompt,
            "faded_canonical": faded_canonical,
            "solution_steps": sol,
            "diagram_spec": None,
            "we_diagram_spec": diag,
            "seed_extra": {"m_val": float(m1), "c_val": float(c2)},
        }

    # ------------------------------------------------------------------
    # KP 4: Testing points (LHS = RHS) and missing coordinate k
    # ------------------------------------------------------------------
    if sv == "test_point_yes_no":
        m: Fraction = params["m"]
        c: Fraction = params["c"]
        px: int = params["px"]
        py: int = params["py"]
        true_y: int = params["true_y"]
        is_on: bool = params["is_on"]
        ans = "yes" if is_on else "no"
        eq_l = _format_eq_latex(m, c)
        eq_given = (
            _format_rearranged_eq_latex(m, c, params["style"], params["mult"])
            if params["use_rearranged"]
            else eq_l
        )
        pt_l = _sa_coord_latex(px, py)
        m_int = int(m)
        c_int = int(c)
        mx_val = m_int * px
        c_part = f"+ {c_int}" if c_int > 0 else f"- {abs(c_int)}"

        prompt = (
            f"Test whether the point $P{pt_l}$ lies on the straight line ${eq_given}$ "
            f"by calculating the Left-Hand Side ($\\text{{LHS}}$) and Right-Hand Side ($\\text{{RHS}}$) separately.\n\n"
            f"Does $P{pt_l}$ lie on the line? Answer `yes` or `no`."
        )
        if params["use_rearranged"]:
            b = params["mult"]
            a = int(m * b)
            d = int(c * b)
            if params["style"] == "by_equals":
                lhs_val = b * py
                rhs_val = a * px + d
                lhs_expr = f"{b}({py})"
                rhs_expr = f"{a}({px}) {'+' if d >= 0 else '-'} {abs(d)}"
                modelled = [
                    WorkedExampleStep(
                        step_latex=f"$\\text{{LHS}} = {lhs_expr}$",
                        explanation_short=f"Substitute $y = {py}$ into the Left-Hand Side ($\\text{{LHS}}$) alone to get ${lhs_val}$.",
                    ),
                    WorkedExampleStep(
                        step_latex=f"$\\text{{RHS}} = {rhs_expr}$",
                        explanation_short=f"Substitute $x = {px}$ into the Right-Hand Side ($\\text{{RHS}}$) separately.",
                    ),
                    WorkedExampleStep(
                        step_latex=f"$r = {a * px} {'+' if d >= 0 else '-'} {abs(d)}$",
                        explanation_short="Simplify the Right-Hand Side $r$ and compare it with $\\text{LHS}$.",
                    ),
                ]
                faded_prompt = r"$r = \square$"
                faded_canonical = str(rhs_val)
            else:
                lhs_val = b * py - a * px
                rhs_val = d
                lhs_expr = f"{b}({py}) {'-' if a > 0 else '+'} {abs(a)}({px})"
                rhs_expr = f"{d}"
                second_term = -a * px
                modelled = [
                    WorkedExampleStep(
                        step_latex=f"$\\text{{RHS}} = {rhs_val}$",
                        explanation_short="Read the Right-Hand Side ($\\text{RHS}$) directly from the equation.",
                    ),
                    WorkedExampleStep(
                        step_latex=f"$\\text{{LHS}} = {lhs_expr}$",
                        explanation_short=f"Substitute $x = {px}$ and $y = {py}$ into the Left-Hand Side ($\\text{{LHS}}$) separately.",
                    ),
                    WorkedExampleStep(
                        step_latex=f"$l = {b * py} {'+' if second_term >= 0 else '-'} {abs(second_term)}$",
                        explanation_short="Simplify the Left-Hand Side $l$ and compare it with $\\text{RHS}$.",
                    ),
                ]
                faded_prompt = r"$l = \square$"
                faded_canonical = str(lhs_val)
            sol = [
                f"Evaluate $\\text{{LHS}}$ separately: $\\text{{LHS}} = {lhs_expr}$, so $\\text{{LHS}} = {lhs_val}$.",
                f"Evaluate $\\text{{RHS}}$ separately: $\\text{{RHS}} = {rhs_expr}$, so $\\text{{RHS}} = {rhs_val}$.",
                (
                    f"Since $\\text{{LHS}} = \\text{{RHS}}$ (${lhs_val} = {rhs_val}$), the point lies on the line: **yes**."
                    if is_on
                    else f"Since $\\text{{LHS}} \\neq \\text{{RHS}}$ (${lhs_val} \\neq {rhs_val}$), the point does not lie on the line: **no**."
                ),
            ]
        else:
            modelled = [
                WorkedExampleStep(
                    step_latex=f"$\\text{{LHS}} = {py}$",
                    explanation_short=f"Substitute $y = {py}$ into the Left-Hand Side ($\\text{{LHS}}$) alone.",
                ),
                WorkedExampleStep(
                    step_latex=f"$\\text{{RHS}} = {m_int}({px}) {c_part}$",
                    explanation_short=f"Substitute $x = {px}$ into the Right-Hand Side ($\\text{{RHS}}$) separately.",
                ),
                WorkedExampleStep(
                    step_latex=f"$r = {mx_val} {c_part}$",
                    explanation_short="Finish evaluating the Right-Hand Side $r$ and compare it with $\\text{LHS}$.",
                ),
            ]
            faded_prompt = r"$r = \square$"
            faded_canonical = str(true_y)
            sol = [
                f"Evaluate $\\text{{LHS}}$ separately: $\\text{{LHS}} = {py}$.",
                f"Evaluate $\\text{{RHS}}$ separately: $\\text{{RHS}} = {m_int}({px}) {c_part}$, so $\\text{{RHS}} = {true_y}$.",
                (
                    f"Since $\\text{{LHS}} = \\text{{RHS}}$ (${py} = {true_y}$), the point lies on the line: **yes**."
                    if is_on
                    else f"Since $\\text{{LHS}} \\neq \\text{{RHS}}$ (${py} \\neq {true_y}$), the point does not lie on the line: **no**."
                ),
            ]
        diag = _safe_build_point_test_diagram(
            m=m,
            c=c,
            line_label=_format_eq_diagram_label(m, c),
            points_data=[
                (
                    "p_test",
                    px,
                    py,
                    f"P{format_sa_coord(px, py)}",
                    "filled" if is_on else "hollow",
                    "accent" if is_on else "secondary",
                )
            ],
            alt_text=f"Cartesian plane showing {_format_eq_diagram_label(m, c)} and test point P{format_sa_coord(px, py)}.",
        )
        return {
            "prompt_sa": prompt,
            "target_list": [ans],
            "ans_display": ans,
            "modelled": modelled,
            "faded_prompt": faded_prompt,
            "faded_canonical": faded_canonical,
            "solution_steps": sol,
            "diagram_spec": None,
            "we_diagram_spec": diag,
            "seed_extra": {"is_on": is_on},
        }

    if sv == "test_point_which_lies_on":
        m: Fraction = params["m"]
        c: Fraction = params["c"]
        pts: list[tuple[str, int, int]] = params["points"]
        target_letter: str = params["target_letter"]
        correct_idx: int = params["correct_idx"]
        eq_l = _format_eq_latex(m, c)
        m_int, c_int = int(m), int(c)
        c_part = f"+ {c_int}" if c_int > 0 else f"- {abs(c_int)}"
        bullets = "\n".join(f"- ${lbl}{_sa_coord_latex(px, py)}$" for lbl, px, py in pts)
        prompt = (
            f"Consider the straight line ${eq_l}$ and the four points below:\n\n"
            f"{bullets}\n\n"
            f"Test $\\text{{LHS}}$ and $\\text{{RHS}}$ separately to identify which point ($A$, $B$, $C$, or $D$) lies on the line."
        )
        _, tx, ty = pts[correct_idx]
        modelled = [
            WorkedExampleStep(
                step_latex=f"$\\text{{LHS}} = {ty}$",
                explanation_short=f"Test the coordinates ${_sa_coord_latex(tx, ty)}$ on the Left-Hand Side.",
            ),
            WorkedExampleStep(
                step_latex=f"$\\text{{RHS}} = {m_int}({tx}) {c_part}$",
                explanation_short="Evaluate the Right-Hand Side separately.",
            ),
            WorkedExampleStep(
                step_latex=f"$r = {m_int * tx} {c_part}$",
                explanation_short="Finish evaluating $r$ to confirm whether $\\text{LHS} = \\text{RHS}$.",
            ),
        ]
        faded_prompt = r"$r = \square$"
        faded_canonical = str(ty)
        sol = [
            f"Test each point in ${eq_l}$ by calculating $\\text{{LHS}}$ and $\\text{{RHS}}$ separately.",
            f"For Point ${target_letter}{_sa_coord_latex(tx, ty)}$: $\\text{{LHS}} = {ty}$ and $\\text{{RHS}} = {m_int}({tx}) {c_part}$, which equals ${ty}$.",
            f"Only **Point {target_letter}** satisfies $\\text{{LHS}} = \\text{{RHS}}$.",
        ]
        diag = _safe_build_point_test_diagram(
            m=m,
            c=c,
            line_label=_format_eq_diagram_label(m, c),
            points_data=[
                (
                    "p_correct",
                    tx,
                    ty,
                    f"{target_letter}{format_sa_coord(tx, ty)}",
                    "filled",
                    "accent",
                )
            ],
            alt_text=f"Cartesian plane showing {_format_eq_diagram_label(m, c)} with point {target_letter}{format_sa_coord(tx, ty)} on the line.",
        )
        return {
            "prompt_sa": prompt,
            "target_list": [target_letter],
            "ans_display": target_letter,
            "modelled": modelled,
            "faded_prompt": faded_prompt,
            "faded_canonical": faded_canonical,
            "solution_steps": sol,
            "diagram_spec": None,
            "we_diagram_spec": diag,
            "seed_extra": {"target_letter": target_letter},
        }

    # sub_variant == "solve_missing_coord_k"
    missing_var: str = params["missing_var"]
    m: Fraction = params["m"]
    c: Fraction = params["c"]
    px: int = params["px"]
    py: int = params["py"]
    ans_k: Fraction = params["ans_k"]
    ans_str = _frac_to_sa_str(ans_k)
    m_int, c_int = int(m), int(c)
    c_part = f"+ {c_int}" if c_int > 0 else f"- {abs(c_int)}"
    eq_l = _format_eq_latex(m, c)
    if missing_var == "x":
        pt_str = f"(k\\ ;\\ {py})"
        sub_eq = f"{py} = {m_int}k {c_part}"
        rhs_diff = py - c_int
        next_eq = f"{rhs_diff} = {m_int}k"
        last_step = f"$k = \\dfrac{{{rhs_diff}}}{{{m_int}}}$"
    else:
        pt_str = f"({px}\\ ;\\ k)"
        sub_eq = f"k = {m_int}({px}) {c_part}"
        next_eq = f"k = {m_int * px} {c_part}"
        last_step = f"${next_eq}$"

    prompt = (
        f"The point ${pt_str}$ lies on the straight line ${eq_l}$.\n\n"
        f"Using $\\text{{LHS}} = \\text{{RHS}}$, determine the exact value of $k$."
    )
    modelled = [
        WorkedExampleStep(
            step_latex=f"${sub_eq}$",
            explanation_short=f"Since ${pt_str}$ lies on the line, substitute its coordinates into ${eq_l}$.",
        ),
        WorkedExampleStep(
            step_latex=last_step,
            explanation_short="Isolate $k$ with strictly one equals sign per line.",
        ),
    ]
    faded_prompt = r"$k = \square$"
    faded_canonical = ans_str
    sol = [
        f"Substitute ${pt_str}$ into ${eq_l}$: ${sub_eq}$.",
        f"Simplify: ${next_eq}$.",
        f"$k = {ans_str}$",
    ]
    diag = _safe_build_point_test_diagram(
        m=m,
        c=c,
        line_label=_format_eq_diagram_label(m, c),
        points_data=[("p_k", px, py, format_sa_coord(px, py), "filled", "accent")],
        alt_text=f"Cartesian plane showing {_format_eq_diagram_label(m, c)} passing through {format_sa_coord(px, py)}.",
    )
    return {
        "prompt_sa": prompt,
        "target_list": [ans_str],
        "ans_display": ans_str,
        "modelled": modelled,
        "faded_prompt": faded_prompt,
        "faded_canonical": faded_canonical,
        "solution_steps": sol,
        "diagram_spec": None,
        "we_diagram_spec": diag,
        "seed_extra": {"ans_float": float(ans_k)},
    }


def _build_worked_example(kp_level: int, we_rendered: dict[str, Any]) -> InteractiveWorkedExample:
    return InteractiveWorkedExample(
        rule_summary_sa_latex=_RULE_SUMMARY_BY_KP[kp_level],
        example_prompt_sa_latex=we_rendered["prompt_sa"],
        modelled_steps=we_rendered["modelled"],
        faded_step_prompt_latex=we_rendered["faded_prompt"],
        faded_step_canonical_answer=we_rendered["faded_canonical"],
        diagram_spec=we_rendered["we_diagram_spec"],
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

    if sv in (
        "classify_standard_pair",
        "classify_special_pair",
        "classify_one_rearranged",
        "classify_both_rearranged",
    ):
        choices = ["parallel", "perpendicular", "neither"]
        distractors = [c for c in choices if c != target] + ["coincident"]
        mc_options, correct_opt = build_mc_options(target, distractors[:3], rng)
        misconceptions["parallel"] = (
            "Check whether both lines truly share the exact same gradient ($m_1 = m_2$) after writing both in standard form $y = mx + c$."
        )
        misconceptions["perpendicular"] = (
            "Verify whether $m_1 \\times m_2 = -1$ (switch the sign and flip the fraction), or whether one line is horizontal and the other is vertical."
        )
        misconceptions["neither"] = (
            "Double-check both gradients in standard form $y = mx + c$: test both $m_1 = m_2$ and $m_1 \\times m_2 = -1$."
        )
        hint1 = (
            "First make sure both equations are in standard form $y = mx + c$ (or note whether either is horizontal/vertical) so you can compare $m_1$ and $m_2$."
        )
        hint2 = (
            "Check whether $m_1 = m_2$ (same gradient), $m_1 \\times m_2 = -1$ (negative reciprocals), or whether both tests fail."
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
            "Read the gradient $m_1$ of the reference line from its equation, then determine the required target gradient $m_2$."
        )
        hint2 = (
            "Use two clear grid points on each labelled line ($A$, $B$, and $C$) to check which line matches $m_2$."
        )

    elif sv in ("grad_from_eq", "solve_unknown_k"):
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
                "Check the sign carefully: for perpendicular lines, switch the sign AND flip the fraction ($m_1 \\times m_2 = -1$)."
            )
        m1_s = _frac_to_sa_str(m1)
        if m1_s != target:
            misconceptions[m1_s] = (
                "Equal gradients ($m_2 = m_1$) apply to parallel lines; perpendicular lines satisfy $m_1 \\times m_2 = -1$."
            )
        hint1 = (
            "First isolate $y$ in standard form $y = mx + c$ if needed so you can read $m_1$ accurately."
        )
        hint2 = (
            "Apply $m_2 = m_1$ for parallel lines, or switch the sign and flip the fraction ($m_1 \\times m_2 = -1$) for perpendicular lines."
        )

    elif sv == "parallel_line_with_yint":
        m1: Fraction = params["m1"]
        c1: Fraction = params["c1"]
        c2: Fraction = params["c2"]
        cands = []
        for alt_m, alt_c in (
            (-m1, c2),
            (m1, -c2),
            (m1, c1),
            (-Fraction(1, 1) / m1, c2),
            (c2, m1),
        ):
            eq_s = _format_eq_canonical(alt_m, alt_c)
            if eq_s != target and eq_s not in cands:
                cands.append(eq_s)
        mc_options, correct_opt = build_mc_options(target, cands[:3], rng)
        hint1 = (
            "Rewrite the given equation into standard form $y = mx + c$ first if needed, then identify the gradient $m$."
        )
        hint2 = (
            "Keep the same gradient $m$ for a parallel line and substitute the new $y$-intercept $c$ into $y = mx + c$."
        )

    elif sv == "test_point_yes_no":
        distractors = ["no" if target == "yes" else "yes", "cannot be determined", "only when x = 0"]
        mc_options, correct_opt = build_mc_options(target, distractors, rng)
        misconceptions["yes"] = (
            "Recalculate $\\text{LHS}$ and $\\text{RHS}$ separately: a point lies on the line only when $\\text{LHS} = \\text{RHS}$."
        )
        misconceptions["no"] = (
            "Recalculate $\\text{LHS}$ and $\\text{RHS}$ separately, watching brackets around negative coordinates."
        )
        hint1 = (
            "Substitute the $x$-coordinate and $y$-coordinate into the Left-Hand Side ($\\text{LHS}$) and Right-Hand Side ($\\text{RHS}$) separately."
        )
        hint2 = (
            "Compare your final values for $\\text{LHS}$ and $\\text{RHS}$: if they match, the point lies on the line; if they differ, it does not."
        )

    elif sv == "test_point_which_lies_on":
        pts: list[tuple[str, int, int]] = params["points"]
        mc_options = [
            {"option_id": lbl, "label_sa_latex": f"${lbl}{_sa_coord_latex(px, py)}$"}
            for lbl, px, py in pts
        ]
        correct_opt = target
        for lbl, _, _ in pts:
            if lbl != target:
                misconceptions[lbl] = (
                    f"Substitute Point {lbl} into $\\text{{LHS}}$ and $\\text{{RHS}}$ separately to verify whether they are equal."
                )
        hint1 = (
            "Remember that $(x\\ ;\\ y)$ lists $x$ first and $y$ second. Substitute each point into $\\text{LHS}$ and $\\text{RHS}$ separately."
        )
        hint2 = (
            "Only one of the four points makes $\\text{LHS} = \\text{RHS}$."
        )

    else:  # solve_missing_coord_k
        ans_k: Fraction = params["ans_k"]
        cands = []
        for alt in (-ans_k, ans_k + 1, ans_k - 1, ans_k + 2, ans_k - 2):
            s = _frac_to_sa_str(alt)
            if s != target and s not in cands:
                cands.append(s)
        mc_options, correct_opt = build_mc_options(target, cands[:3], rng)
        hint1 = (
            "Because the point lies on the line, substitute its coordinates into the equation so that $\\text{LHS} = \\text{RHS}$."
        )
        hint2 = (
            "Isolate $k$ step by step with strictly one equals sign per line, watching signs carefully."
        )

    socratic_steps = [
        SocraticStepServerOnly(
            step_index=1,
            hint_sa_latex=hint1,
            expected_sub_answer_exprs=target_list,
        ),
        SocraticStepServerOnly(
            step_index=2,
            hint_sa_latex=hint2,
            expected_sub_answer_exprs=target_list,
        ),
    ]
    def _fmt_mc_label(lbl: str) -> str:
        if "$" in lbl:
            return lbl
        if all(ch.isalpha() or ch.isspace() for ch in lbl):
            return f"$\\text{{{lbl}}}$"
        return f"${lbl.replace(',', '{,}')}$"

    mc_options = [
        {
            "option_id": opt["option_id"] if isinstance(opt, dict) else opt.option_id,
            "label_sa_latex": _fmt_mc_label(
                opt["label_sa_latex"] if isinstance(opt, dict) else opt.label_sa_latex
            ),
        }
        for opt in mc_options
    ]
    return mc_options, correct_opt, misconceptions, socratic_steps


def _sample_distinct_worked_example_params(
    kp_level: int,
    task_id: str,
    sub_variant: str,
    active_target: list[str],
    active_prompt: str,
    seed: int | None,
    salt: int,
) -> dict[str, Any]:
    we_rng = make_rng(f"{NODE_ID}_we_{salt}", kp_level, seed)
    for attempt in range(40):
        cand_seed = None if seed is None else seed + salt * 100 + attempt + 1
        cand = _sample_params(kp_level, task_id, sub_variant, we_rng, cand_seed)
        rendered = _render_problem_parts(cand)
        if rendered["prompt_sa"] != active_prompt and rendered["target_list"] != active_target:
            return rendered
    cand = _sample_params(kp_level, task_id, sub_variant, we_rng, None)
    return _render_problem_parts(cand)


@register_node_generator(NODE_ID)
class Gr9Pfa018Generator(QuestionGenerator):
    """Atomic micro-generator for gr9_pfa_018: Parallel Lines, Perpendicular Lines, and Testing Points (LHS = RHS)."""

    def generate(
        self,
        node: NodeRecord,
        cognitive_level: int = 1,
        seed: int | None = None,
        is_placement_mc: bool = False,
    ) -> GeneratedProblemBundle:
        kp_level = max(1, min(4, int(cognitive_level)))
        rng = make_rng(NODE_ID, kp_level, seed)
        spec = load_node_spec(NODE_ID)

        task_id, sub_variant = _select_cycled_slot(kp_level, seed, rng)
        task_def = _find_task_by_id(spec, task_id)

        params = _sample_params(kp_level, task_id, sub_variant, rng, seed)
        rendered = _render_problem_parts(params)
        target_list = rendered["target_list"]

        mc_options, correct_opt, misconceptions, socratic_steps = _build_distractors_and_misconceptions(
            params, target_list, rng
        )
        for c_str in target_list:
            misconceptions.pop(c_str, None)
        fallback_idx = 1
        while len(misconceptions) < 2:
            alt_key = f"fallback_choice_{fallback_idx}"
            if alt_key not in target_list and alt_key not in misconceptions:
                misconceptions[alt_key] = (
                    "Check the gradient rule ($m_1 = m_2$ for parallel or $m_1 \\times m_2 = -1$ for perpendicular) or verify $\\text{LHS}$ and $\\text{RHS}$ separately."
                )
            fallback_idx += 1

        we_rendered = _sample_distinct_worked_example_params(
            kp_level, task_id, sub_variant, target_list, rendered["prompt_sa"], seed, salt=1
        )
        worked_example = _build_worked_example(kp_level, we_rendered)

        seed_parameters: dict[str, Any] = {
            "task_id": task_id,
            "sub_variant": sub_variant,
            "ans_display": rendered["ans_display"],
            **rendered["seed_extra"],
        }

        return build_spec_bundle(
            node_id=NODE_ID,
            cognitive_level=kp_level,
            seed=seed,
            task=task_def,
            params=seed_parameters,
            prompt_sa_latex=rendered["prompt_sa"],
            canonical_expr_strings=target_list,
            solution_steps_sa_latex=rendered["solution_steps"],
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
