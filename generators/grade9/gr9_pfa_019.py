"""Standalone micro-generator for gr9_pfa_019: Determining the Equation of a Straight Line (Wave 6 Capstone).

Covers a 4-KP Grade 9 CAPS mastery progression using the Stage 0 deterministic
Cartesian Plane Renderer (``kind: "cartesian"`` v1.0):
  - KP 1: Method 1 — Determining y = mx + c from a validated Cartesian graph
          with y-intercept (0 ; c) and a second grid point, origin line y = mx,
          half-integer gradient, or two intercepts (a ; 0) and (0 ; b)
  - KP 2: Method 2 — Determining y = mx + c given gradient m (integer or clean
          half-integer/fraction) and one point (x_1 ; y_1) across any quadrant
  - KP 3: Method 3 — Determining y = mx + c from two general points (neither on
          the y-axis) or a 4-column linear table of values
  - KP 4: Capstone MOTS/HOTS — Determining the equation (y = mx + c, y = c, or
          x = k) of a line parallel or perpendicular to a given line through
          P(x_1 ; y_1), AND integrated multi-line Cartesian exam graphs showing
          parallel lines f and g plus a horizontal/vertical special line h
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
        "**Method 1 — Equation From a Graph, $y$-Intercept + Point, or Two Intercepts:**\n"
        "1. Read $c$ directly from the $y$-intercept $(0\\ ;\\ c)$ on the Cartesian plane.\n"
        "2. Calculate the gradient $m = \\dfrac{y_2 - y_1}{x_2 - x_1}$ using $(0\\ ;\\ c)$ and the second marked point.\n"
        "3. Substitute $m$ and $c$ into standard form $y = mx + c$."
    ),
    2: (
        "**Method 2 — Equation Given Gradient $m$ and One Point $(x_1\\ ;\\ y_1)$:**\n"
        "1. Write standard form $y = mx + c$ and substitute the given gradient $m$.\n"
        "2. Substitute $(x_1\\ ;\\ y_1)$ using brackets around negative numbers and solve for $c$ with one equals sign per line.\n"
        "3. Write the complete equation in standard form $y = mx + c$."
    ),
    3: (
        "**Method 3 — Equation From Two General Points or a Table of Values:**\n"
        "1. Choose two distinct points $(x_1\\ ;\\ y_1)$ and $(x_2\\ ;\\ y_2)$ and calculate $m = \\dfrac{y_2 - y_1}{x_2 - x_1}$.\n"
        "2. Substitute $m$ and either point into $y = mx + c$ to solve for $c$ with one equals sign per line.\n"
        "3. Write the final equation clearly in standard form $y = mx + c$."
    ),
    4: (
        "**Capstone — Parallel/Perpendicular Lines Through a Point and Integrated Multi-Line Graphs:**\n"
        "1. Rewrite any equation not yet in standard form into $y = mx + c$ first, then apply $m_2 = m_1$ (parallel) or $m_1 \\times m_2 = -1$ (perpendicular).\n"
        "2. Substitute $m_2$ and $P(x_1\\ ;\\ y_1)$ into $y = mx + c$ to solve for $c$ (or write $y = b$ / $x = a$ for horizontal/vertical special lines).\n"
        "3. On integrated multi-line graphs, use $m_g = m_f$ for parallel lines and set $y = 0$ to find $x$-intercepts in $(x\\ ;\\ y)$ form."
    ),
}

_TIER_SLOTS: dict[int, list[tuple[str, str]]] = {
    1: [
        ("pfa_eq_method1_graph_or_intercepts", "method1_graph_int"),
        ("pfa_eq_method1_graph_or_intercepts", "method1_graph_origin"),
        ("pfa_eq_method1_graph_or_intercepts", "method1_graph_half"),
        ("pfa_eq_method1_graph_or_intercepts", "method1_two_intercepts"),
    ],
    2: [
        ("pfa_eq_method2_grad_and_point", "method2_grad_point_int"),
        ("pfa_eq_method2_grad_and_point", "method2_grad_point_frac"),
    ],
    3: [
        ("pfa_eq_method3_two_points_table", "method3_two_points_int"),
        ("pfa_eq_method3_two_points_table", "method3_table_of_values"),
        ("pfa_eq_method3_two_points_table", "method3_two_points_half"),
        ("pfa_eq_method3_two_points_table", "method3_table_of_values"),
    ],
    4: [
        ("pfa_eq_capstone_par_perp", "capstone_parallel_through_pt"),
        ("pfa_eq_capstone_par_perp", "capstone_perp_through_pt"),
        ("pfa_eq_capstone_multiline_eq", "capstone_multiline_eq_g"),
        ("pfa_eq_capstone_multiline_intercept", "capstone_multiline_intercept_a"),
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
    if frac.denominator == 1:
        return str(frac.numerator)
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
    return _frac_to_dfrac_latex(frac)


def _format_eq_canonical(m: Fraction, c: Fraction) -> str:
    if m == 0:
        return f"y = {_frac_to_sa_str(c)}"
    if m == 1:
        mx_part = "x"
    elif m == -1:
        mx_part = "-x"
    elif m.denominator == 1:
        mx_part = f"{m.numerator}x"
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
    return _format_eq_canonical(m, c)


def _format_rearranged_eq_latex(m: Fraction, c: Fraction, style: str, mult: int = 2) -> str:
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


def _format_table_markdown(xs: list[int], ys: list[Fraction]) -> str:
    x_cells = " | ".join(f"${v}$" for v in xs)
    y_cells = " | ".join(f"${_frac_to_sa_latex(v)}$" for v in ys)
    return (
        f"| $x$ (input) | {x_cells} |\n"
        f"| :--- | :---: | :---: | :---: | :---: |\n"
        f"| $y$ (output) | {y_cells} |"
    )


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


def _safe_build_single_line_diagram(
    *,
    m: Fraction | None,
    c: Fraction | None,
    vertical_x: int | None,
    line_label: str | None,
    points_data: list[tuple[str, int, int, str, str]],
    alt_text: str,
) -> dict[str, Any]:
    """Build a guaranteed-valid 1-line Cartesian diagram spec with fallback domains."""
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
        {
            "xMin": min(-6, base_dom["xMin"]),
            "xMax": max(6, base_dom["xMax"]),
            "yMin": min(-6, base_dom["yMin"]),
            "yMax": max(6, base_dom["yMax"]),
            "xStep": 1,
            "yStep": 1,
        },
    ]
    for dom in candidates:
        x_span = dom["xMax"] - dom["xMin"]
        y_span = dom["yMax"] - dom["yMin"]
        if x_span > 20 or y_span > 20:
            continue
        axes = _make_axes_config(
            x_tick_step=2 if x_span > 10 else 1,
            y_tick_step=2 if y_span > 10 else 1,
        )
        if vertical_x is not None:
            line = make_cartesian_line(
                "line_1", domain=dom, vertical_x=vertical_x, label=line_label, color_role="primary"
            )
        else:
            assert m is not None and c is not None
            line = make_cartesian_line(
                "line_1",
                domain=dom,
                slope=float(m),
                y_intercept=float(c),
                label=line_label,
                color_role="primary",
            )
        points = [
            make_cartesian_point(pid, px, py, label=plbl, show_coords=True, color_role=prole)
            for pid, px, py, plbl, prole in points_data
        ]
        try:
            spec = build_cartesian_spec(
                domain=dom, axes=axes, lines=[line], points=points, alt_text=alt_text
            )
            if validate_cartesian_spec(spec) == []:
                return spec
        except Exception:
            pass

    # Clean unlabeled-line fallback
    dom = base_dom
    x_span = dom["xMax"] - dom["xMin"]
    y_span = dom["yMax"] - dom["yMin"]
    axes = _make_axes_config(
        x_tick_step=2 if x_span > 10 else 1,
        y_tick_step=2 if y_span > 10 else 1,
    )
    if vertical_x is not None:
        line = make_cartesian_line("line_1", domain=dom, vertical_x=vertical_x, color_role="primary")
    else:
        assert m is not None and c is not None
        line = make_cartesian_line(
            "line_1", domain=dom, slope=float(m), y_intercept=float(c), color_role="primary"
        )
    points = [
        make_cartesian_point(pid, px, py, label=plbl, show_coords=True, color_role=prole)
        for pid, px, py, plbl, prole in points_data
    ]
    return build_cartesian_spec(
        domain=dom, axes=axes, lines=[line], points=points, alt_text=alt_text
    )


def _safe_build_pair_diagram(
    *,
    line1_spec: tuple[str, Fraction | None, Fraction | None, int | None, str],
    line2_spec: tuple[str, Fraction | None, Fraction | None, int | None, str],
    highlight_points: list[tuple[str, int, int, str, str]],
    alt_text: str,
) -> dict[str, Any]:
    pts_for_dom = [(p[1], p[2]) for p in highlight_points]
    base_dom = _compute_tight_domain(pts_for_dom)
    candidates = [
        base_dom,
        {
            "xMin": min(-6, base_dom["xMin"]),
            "xMax": max(6, base_dom["xMax"]),
            "yMin": min(-6, base_dom["yMin"]),
            "yMax": max(6, base_dom["yMax"]),
            "xStep": 1,
            "yStep": 1,
        },
    ]
    for dom in candidates:
        x_span = dom["xMax"] - dom["xMin"]
        y_span = dom["yMax"] - dom["yMin"]
        if x_span > 20 or y_span > 20:
            continue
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
                        lid, domain=dom, slope=float(m), y_intercept=float(c), label=lbl, color_role=role
                    )
                )
        points = [
            make_cartesian_point(pid, px, py, label=plbl, show_coords=True, color_role=prole)
            for pid, px, py, plbl, prole in highlight_points
        ]
        try:
            spec = build_cartesian_spec(
                domain=dom, axes=axes, lines=lines, points=points, alt_text=alt_text
            )
            if validate_cartesian_spec(spec) == []:
                return spec
        except Exception:
            pass

    dom = base_dom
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
        domain=dom, axes=axes, lines=lines, points=points, alt_text=alt_text
    )


# ---------------------------------------------------------------------------
# Pre-Validated Integrated Multi-Line Exam Graph Pool (KP 4 Capstone)
# ---------------------------------------------------------------------------


@lru_cache(maxsize=1)
def _kp4_multiline_pool() -> list[dict[str, Any]]:
    """Pre-validated integrated multi-line Cartesian exam graphs with parallel f & g plus special line h."""
    raw_configs = [
        # (m, c_f, c_g, h_kind, h_val) where -c_g / m is an integer x-intercept A(ax ; 0)
        (Fraction(2), Fraction(2), Fraction(-4), "horiz", 4),
        (Fraction(2), Fraction(4), Fraction(-2), "horiz", -4),
        (Fraction(-2), Fraction(4), Fraction(-2), "horiz", 3),
        (Fraction(-2), Fraction(2), Fraction(-4), "vert", -3),
        (Fraction(1), Fraction(3), Fraction(-2), "horiz", 4),
        (Fraction(-1), Fraction(3), Fraction(-3), "vert", 4),
        (Fraction(1), Fraction(-1), Fraction(3), "horiz", -4),
        (Fraction(-1), Fraction(-2), Fraction(4), "horiz", -4),
        (Fraction(2), Fraction(-2), Fraction(4), "vert", 3),
        (Fraction(-2), Fraction(-2), Fraction(4), "horiz", -4),
    ]
    dom = {"xMin": -5, "xMax": 5, "yMin": -6, "yMax": 6, "xStep": 1, "yStep": 1}
    axes = _make_axes_config(2, 2)
    validated: list[dict[str, Any]] = []
    for m, c_f, c_g, h_kind, h_val in raw_configs:
        ax_frac = -c_g / m
        assert ax_frac.denominator == 1
        ax = int(ax_frac)
        if abs(ax) > 4:
            continue
        line_f = make_cartesian_line("line_f", domain=dom, slope=float(m), y_intercept=float(c_f), label="f", color_role="primary")
        line_g = make_cartesian_line("line_g", domain=dom, slope=float(m), y_intercept=float(c_g), label="g", color_role="secondary")
        if h_kind == "horiz":
            line_h = make_cartesian_line("line_h", domain=dom, slope=0.0, y_intercept=float(h_val), label="h", color_role="accent")
            h_eq = f"y = {h_val}"
        else:
            line_h = make_cartesian_line("line_h", domain=dom, vertical_x=h_val, label="h", color_role="accent")
            h_eq = f"x = {h_val}"

        pts = [
            make_cartesian_point("pt_f0", 0, int(c_f), label=format_sa_coord(0, int(c_f)), show_coords=True, color_role="primary"),
            make_cartesian_point("pt_g0", 0, int(c_g), label=format_sa_coord(0, int(c_g)), show_coords=True, color_role="secondary"),
            make_cartesian_point("pt_a", ax, 0, label="A", show_coords=False, color_role="accent"),
        ]
        alt = (
            f"Integrated Cartesian plane showing parallel lines f ({_format_eq_diagram_label(m, c_f)}) "
            f"and g (y-intercept {format_sa_coord(0, int(c_g))} and x-intercept A), plus special line h ({h_eq})."
        )
        spec = build_cartesian_spec(domain=dom, axes=axes, lines=[line_f, line_g, line_h], points=pts, alt_text=alt)
        if validate_cartesian_spec(spec) == []:
            validated.append(
                {
                    "m": m,
                    "c_f": c_f,
                    "c_g": c_g,
                    "h_kind": h_kind,
                    "h_val": h_val,
                    "h_eq": h_eq,
                    "ax": ax,
                    "ay": 0,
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


@lru_cache(maxsize=64)
def _shuffled_indices(length: int, salt: int) -> tuple[int, ...]:
    indices = list(range(length))
    random.Random(f"{NODE_ID}:pool:{salt}").shuffle(indices)
    return tuple(indices)


def _pick_from_pool(pool: list[Any], seed: int | None, rng: random.Random, salt: int) -> Any:
    if seed is None:
        return rng.choice(pool)
    order = _shuffled_indices(len(pool), salt)
    return pool[order[(int(seed) - 1) % len(pool)]]


_KP1_GRAPH_INT_POOL: list[tuple[Fraction, Fraction, int, int]] = [
    (Fraction(m), Fraction(c), x2, m * x2 + c)
    for m in (-4, -3, -2, -1, 1, 2, 3, 4)
    for c in (-4, -3, -2, -1, 1, 2, 3, 4)
    for x2 in (-3, -2, -1, 1, 2, 3)
    if abs(m * x2 + c) <= 6
]

_KP1_GRAPH_ORIGIN_POOL: list[tuple[Fraction, int, int]] = [
    (Fraction(m), x2, m * x2)
    for m in (-4, -3, -2, -1, 1, 2, 3, 4)
    for x2 in (-4, -3, -2, -1, 1, 2, 3, 4)
    if 1 <= abs(m * x2) <= 6
]

_KP1_GRAPH_HALF_POOL: list[tuple[Fraction, Fraction, int, int]] = [
    (m, Fraction(c), x2, int(m * x2 + c))
    for m in (Fraction(1, 2), Fraction(-1, 2), Fraction(3, 2), Fraction(-3, 2))
    for c in (-4, -3, -2, -1, 1, 2, 3, 4)
    for x2 in (-4, -2, 2, 4)
    if abs(int(m * x2 + c)) <= 6
]

_KP1_TWO_INTERCEPTS_POOL: list[tuple[int, int]] = [
    (a, b)
    for a in (-6, -5, -4, -3, -2, -1, 1, 2, 3, 4, 5, 6)
    for b in (-6, -5, -4, -3, -2, -1, 1, 2, 3, 4, 5, 6)
    if Fraction(-b, a).denominator in (1, 2) and abs(Fraction(-b, a)) <= 4
]


def _sample_params(
    kp_level: int,
    task_id: str,
    sub_variant: str,
    rng: random.Random,
    seed: int | None,
) -> dict[str, Any]:
    # ------------------------------------------------------------------
    # KP 1: Method 1 — Graph, y-intercept + point, or two intercepts
    # ------------------------------------------------------------------
    if sub_variant == "method1_graph_int":
        m, c, x2, y2 = _pick_from_pool(_KP1_GRAPH_INT_POOL, seed, rng, salt=101)
        return {
            "task_id": task_id,
            "sub_variant": sub_variant,
            "m": m,
            "c": c,
            "x1": 0,
            "y1": int(c),
            "x2": x2,
            "y2": y2,
        }

    if sub_variant == "method1_graph_origin":
        m, x2, y2 = _pick_from_pool(_KP1_GRAPH_ORIGIN_POOL, seed, rng, salt=109)
        c = Fraction(0)
        return {
            "task_id": task_id,
            "sub_variant": sub_variant,
            "m": m,
            "c": c,
            "x1": 0,
            "y1": 0,
            "x2": x2,
            "y2": y2,
        }

    if sub_variant == "method1_graph_half":
        m, c, x2, y2 = _pick_from_pool(_KP1_GRAPH_HALF_POOL, seed, rng, salt=117)
        return {
            "task_id": task_id,
            "sub_variant": sub_variant,
            "m": m,
            "c": c,
            "x1": 0,
            "y1": int(c),
            "x2": x2,
            "y2": y2,
        }

    if sub_variant == "method1_two_intercepts":
        a, b = _pick_from_pool(_KP1_TWO_INTERCEPTS_POOL, seed, rng, salt=127)
        m = Fraction(-b, a)
        c = Fraction(b)
        return {
            "task_id": task_id,
            "sub_variant": sub_variant,
            "m": m,
            "c": c,
            "x1": 0,
            "y1": b,
            "x2": a,
            "y2": 0,
        }

    # ------------------------------------------------------------------
    # KP 2: Method 2 — Gradient m and one point (x_1 ; y_1)
    # ------------------------------------------------------------------
    if sub_variant == "method2_grad_point_int":
        m = Fraction(rng.choice([-4, -3, -2, -1, 1, 2, 3, 4]))
        c = Fraction(rng.choice([-6, -5, -4, -3, -2, -1, 1, 2, 3, 4, 5, 6]))
        x1 = rng.choice([-3, -2, -1, 1, 2, 3])
        y1 = int(m * x1 + c)
        while abs(y1) > 9:
            x1 = rng.choice([-2, -1, 1, 2])
            y1 = int(m * x1 + c)
        return {
            "task_id": task_id,
            "sub_variant": sub_variant,
            "m": m,
            "c": c,
            "x1": x1,
            "y1": y1,
        }

    if sub_variant == "method2_grad_point_frac":
        m = rng.choice(
            [
                Fraction(1, 2), Fraction(-1, 2),
                Fraction(3, 2), Fraction(-3, 2),
                Fraction(1, 3), Fraction(-1, 3),
                Fraction(2, 3), Fraction(-2, 3),
            ]
        )
        c = Fraction(rng.choice([-5, -4, -3, -2, -1, 1, 2, 3, 4, 5]))
        step = m.denominator
        x1 = rng.choice([-2 * step, -step, step, 2 * step])
        y1 = int(m * x1 + c)
        while abs(y1) > 9:
            x1 = rng.choice([-step, step])
            y1 = int(m * x1 + c)
        return {
            "task_id": task_id,
            "sub_variant": sub_variant,
            "m": m,
            "c": c,
            "x1": x1,
            "y1": y1,
        }

    # ------------------------------------------------------------------
    # KP 3: Method 3 — Two general points or 4-column table of values
    # ------------------------------------------------------------------
    if sub_variant == "method3_two_points_int":
        m = Fraction(rng.choice([-3, -2, -1, 1, 2, 3]))
        c = Fraction(rng.choice([-5, -4, -3, -2, -1, 1, 2, 3, 4, 5]))
        valid_xs = [x for x in (-4, -3, -2, -1, 1, 2, 3, 4) if abs(int(m * x + c)) <= 8]
        x1, x2 = sorted(rng.sample(valid_xs, 2))
        y1, y2 = int(m * x1 + c), int(m * x2 + c)
        return {
            "task_id": task_id,
            "sub_variant": sub_variant,
            "m": m,
            "c": c,
            "x1": x1,
            "y1": y1,
            "x2": x2,
            "y2": y2,
        }

    if sub_variant == "method3_two_points_half":
        m = rng.choice([Fraction(1, 2), Fraction(-1, 2), Fraction(3, 2), Fraction(-3, 2)])
        c = Fraction(rng.choice([-4, -3, -2, -1, 1, 2, 3, 4]))
        valid_xs = [x for x in (-4, -2, 2, 4) if abs(int(m * x + c)) <= 7]
        x1, x2 = sorted(rng.sample(valid_xs, 2))
        y1, y2 = int(m * x1 + c), int(m * x2 + c)
        return {
            "task_id": task_id,
            "sub_variant": sub_variant,
            "m": m,
            "c": c,
            "x1": x1,
            "y1": y1,
            "x2": x2,
            "y2": y2,
        }

    if sub_variant == "method3_table_of_values":
        m = rng.choice([Fraction(-2), Fraction(-1), Fraction(1), Fraction(2), Fraction(1, 2), Fraction(-1, 2)])
        c = Fraction(rng.choice([-3, -2, -1, 1, 2, 3]))
        if m.denominator == 2:
            xs = [-2, 0, 2, 4]
        else:
            start = rng.choice([-2, -1, 0])
            xs = [start, start + 1, start + 2, start + 3]
        ys = [m * x + c for x in xs]
        return {
            "task_id": task_id,
            "sub_variant": sub_variant,
            "m": m,
            "c": c,
            "xs": xs,
            "ys": ys,
            "x1": xs[0],
            "y1": int(ys[0]),
            "x2": xs[-1],
            "y2": int(ys[-1]),
        }

    # ------------------------------------------------------------------
    # KP 4: Capstone — Parallel/Perp through point & Integrated multi-line
    # ------------------------------------------------------------------
    if sub_variant in ("capstone_parallel_through_pt", "capstone_perp_through_pt"):
        rel = "parallel" if sub_variant == "capstone_parallel_through_pt" else "perpendicular"
        is_special = rng.random() < 0.25
        if is_special:
            ref_kind = rng.choice(["horiz", "vert"])
            ref_val = rng.choice([-4, -3, -2, -1, 1, 2, 3, 4])
            px = rng.choice([v for v in (-4, -3, -2, -1, 1, 2, 3, 4) if v != ref_val])
            py = rng.choice([v for v in (-4, -3, -2, -1, 1, 2, 3, 4) if v != ref_val])
            ans_kind = ref_kind if rel == "parallel" else ("vert" if ref_kind == "horiz" else "horiz")
            return {
                "task_id": task_id,
                "sub_variant": sub_variant,
                "rel": rel,
                "is_special": True,
                "ref_kind": ref_kind,
                "ref_val": ref_val,
                "ans_kind": ans_kind,
                "px": px,
                "py": py,
            }

        m1 = rng.choice([Fraction(2), Fraction(-2), Fraction(3), Fraction(-3), Fraction(1), Fraction(-1), Fraction(1, 2), Fraction(-1, 2)])
        c1 = Fraction(rng.choice([-4, -3, -2, -1, 1, 2, 3, 4]))
        m2 = m1 if rel == "parallel" else -Fraction(1, 1) / m1
        step = m2.denominator
        px = rng.choice([-2 * step, -step, step, 2 * step])
        c2 = Fraction(rng.choice([v for v in (-5, -4, -3, -2, -1, 1, 2, 3, 4, 5) if v != int(c1)]))
        py = int(m2 * px + c2)
        while abs(py) > 7:
            px = rng.choice([-step, step])
            py = int(m2 * px + c2)
        use_rearranged = rng.choice([False, True])
        style = rng.choice(["by_plus_ax", "by_equals"])
        mult = 2
        return {
            "task_id": task_id,
            "sub_variant": sub_variant,
            "rel": rel,
            "is_special": False,
            "m1": m1,
            "c1": c1,
            "m2": m2,
            "c2": c2,
            "px": px,
            "py": py,
            "use_rearranged": use_rearranged,
            "style": style,
            "mult": mult,
        }

    # Integrated multi-line graph (eq_g or intercept_a)
    pool = _kp4_multiline_pool()
    idx = ((seed - 1) // len(_TIER_SLOTS[kp_level])) % len(pool) if seed is not None else rng.randrange(len(pool))
    item = pool[idx]
    return {
        "task_id": task_id,
        "sub_variant": sub_variant,
        **item,
    }


# ---------------------------------------------------------------------------
# Problem Rendering
# ---------------------------------------------------------------------------


def _render_problem_parts(params: dict[str, Any]) -> dict[str, Any]:
    sv = params["sub_variant"]

    # ------------------------------------------------------------------
    # KP 1: Method 1 — Graph, y-intercept + point, or two intercepts
    # ------------------------------------------------------------------
    if sv in ("method1_graph_int", "method1_graph_origin", "method1_graph_half", "method1_two_intercepts"):
        m: Fraction = params["m"]
        c: Fraction = params["c"]
        x1, y1, x2, y2 = params["x1"], params["y1"], params["x2"], params["y2"]
        ans_eq = _format_eq_canonical(m, c)
        ans_eq_l = _format_eq_latex(m, c)
        m_l = _frac_to_sa_latex(m)
        c_l = _frac_to_sa_latex(c)

        if sv == "method1_two_intercepts":
            prompt = (
                f"Analyse the straight-line graph on the Cartesian plane below, which crosses the axes at "
                f"${_sa_coord_latex(x2, y2)}$ and ${_sa_coord_latex(x1, y1)}$.\n\n"
                f"Determine the equation of the straight line in standard form $y = mx + c$."
            )
        else:
            prompt = (
                f"Analyse the straight-line graph on the Cartesian plane below, passing through "
                f"${_sa_coord_latex(x1, y1)}$ and ${_sa_coord_latex(x2, y2)}$.\n\n"
                f"Determine the equation of the straight line in standard form $y = mx + c$."
            )

        diag = _safe_build_single_line_diagram(
            m=m,
            c=c,
            vertical_x=None,
            line_label=None,
            points_data=[
                ("p1", x1, y1, format_sa_coord(x1, y1), "accent"),
                ("p2", x2, y2, format_sa_coord(x2, y2), "primary"),
            ],
            alt_text=f"Cartesian plane showing a straight line passing through {format_sa_coord(x1, y1)} and {format_sa_coord(x2, y2)}.",
        )
        modelled = [
            WorkedExampleStep(
                step_latex=f"$c = {c_l}$",
                explanation_short=f"Read the $y$-intercept directly from ${_sa_coord_latex(x1, y1)}$.",
            ),
            WorkedExampleStep(
                step_latex=f"$m = \\dfrac{{{y2} - {_bracket_neg(y1)}}}{{{x2} - {_bracket_neg(x1)}}}$",
                explanation_short="Calculate $m$, then substitute $m$ and $c$ into standard form $y = mx + c$.",
            ),
        ]
        sol = [
            f"Read the $y$-intercept from ${_sa_coord_latex(x1, y1)}$: $c = {c_l}$.",
            "Calculate the gradient using the two marked points:",
            f"$m = \\dfrac{{{y2} - {_bracket_neg(y1)}}}{{{x2} - {_bracket_neg(x1)}}}$",
            f"$m = {m_l}$",
            "Substitute $m$ and $c$ into standard form:",
            f"${ans_eq_l}$",
        ]
        return {
            "prompt_sa": prompt,
            "target_list": [ans_eq],
            "ans_display": ans_eq,
            "modelled": modelled,
            "faded_prompt": r"$\text{Equation}:\ \square$",
            "faded_canonical": ans_eq,
            "faded_input_type": "equation",
            "faded_options": None,
            "solution_steps": sol,
            "diagram_spec": diag,
            "we_diagram_spec": copy.deepcopy(diag),
            "seed_extra": {"m_val": float(m), "c_val": float(c)},
        }

    # ------------------------------------------------------------------
    # KP 2: Method 2 — Gradient m and one point (x_1 ; y_1)
    # ------------------------------------------------------------------
    if sv in ("method2_grad_point_int", "method2_grad_point_frac"):
        m: Fraction = params["m"]
        c: Fraction = params["c"]
        x1, y1 = params["x1"], params["y1"]
        ans_eq = _format_eq_canonical(m, c)
        ans_eq_l = _format_eq_latex(m, c)
        m_l = _frac_to_sa_latex(m)
        c_l = _frac_to_sa_latex(c)
        mx1 = int(m * x1)

        prompt = (
            f"A straight line has gradient $m = {m_l}$ and passes through the point ${_sa_coord_latex(x1, y1)}$.\n\n"
            f"Determine the equation of the straight line in standard form $y = mx + c$."
        )
        modelled = [
            WorkedExampleStep(
                step_latex=f"${y1} = {m_l}({x1}) + c$",
                explanation_short=f"Substitute $m = {m_l}$ and the point ${_sa_coord_latex(x1, y1)}$ into $y = mx + c$.",
            ),
            WorkedExampleStep(
                step_latex=f"$c = {y1} - {_bracket_neg(mx1)}$",
                explanation_short="Solve for $c$, then write the complete equation in standard form $y = mx + c$.",
            ),
        ]
        sol = [
            f"Substitute $m = {m_l}$ and ${_sa_coord_latex(x1, y1)}$ into standard form:",
            f"${y1} = {m_l}({x1}) + c$",
            f"${y1} = {mx1} + c$",
            f"$c = {c_l}$",
            "Write the final equation in standard form:",
            f"${ans_eq_l}$",
        ]
        # Spoiler-free worked-example diagram: unlabeled line with ONLY the given point (x1 ; y1)
        we_diag = _safe_build_single_line_diagram(
            m=m,
            c=c,
            vertical_x=None,
            line_label=None,
            points_data=[
                ("p1", x1, y1, format_sa_coord(x1, y1), "accent"),
            ],
            alt_text=f"Cartesian plane showing the straight line passing through {format_sa_coord(x1, y1)}.",
        )
        return {
            "prompt_sa": prompt,
            "target_list": [ans_eq],
            "ans_display": ans_eq,
            "modelled": modelled,
            "faded_prompt": r"$\text{Equation}:\ \square$",
            "faded_canonical": ans_eq,
            "faded_input_type": "equation",
            "faded_options": None,
            "solution_steps": sol,
            "diagram_spec": None,
            "we_diagram_spec": we_diag,
            "seed_extra": {"m_val": float(m), "c_val": float(c)},
        }

    # ------------------------------------------------------------------
    # KP 3: Method 3 — Two general points or 4-column table of values
    # ------------------------------------------------------------------
    if sv in ("method3_two_points_int", "method3_two_points_half", "method3_table_of_values"):
        m: Fraction = params["m"]
        c: Fraction = params["c"]
        x1, y1, x2, y2 = params["x1"], params["y1"], params["x2"], params["y2"]
        ans_eq = _format_eq_canonical(m, c)
        ans_eq_l = _format_eq_latex(m, c)
        m_l = _frac_to_sa_latex(m)
        c_l = _frac_to_sa_latex(c)
        mx1 = int(m * x1)

        if sv == "method3_table_of_values":
            table_md = _format_table_markdown(params["xs"], params["ys"])
            prompt = (
                f"The table below gives ordered pairs lying on a straight line:\n\n"
                f"{table_md}\n\n"
                f"Determine the equation of the straight line in standard form $y = mx + c$."
            )
        else:
            prompt = (
                f"A straight line passes through the two points $A{_sa_coord_latex(x1, y1)}$ and $B{_sa_coord_latex(x2, y2)}$.\n\n"
                f"Determine the equation of the straight line in standard form $y = mx + c$."
            )

        modelled = [
            WorkedExampleStep(
                step_latex=f"$m = \\dfrac{{{y2} - {_bracket_neg(y1)}}}{{{x2} - {_bracket_neg(x1)}}}$",
                explanation_short=f"Calculate the gradient between ${_sa_coord_latex(x1, y1)}$ and ${_sa_coord_latex(x2, y2)}$ to get $m = {m_l}$.",
            ),
            WorkedExampleStep(
                step_latex=f"${y1} = {m_l}({x1}) + c$",
                explanation_short=f"Substitute $m = {m_l}$ and ${_sa_coord_latex(x1, y1)}$ into $y = mx + c$.",
            ),
            WorkedExampleStep(
                step_latex=f"$c = {y1} - {_bracket_neg(mx1)}$",
                explanation_short="Isolate $c$, then write the complete equation in standard form $y = mx + c$.",
            ),
        ]
        sol = [
            "Calculate the gradient using two points on the line:",
            f"$m = \\dfrac{{{y2} - {_bracket_neg(y1)}}}{{{x2} - {_bracket_neg(x1)}}}$",
            f"$m = {m_l}$",
            f"Substitute $m = {m_l}$ and ${_sa_coord_latex(x1, y1)}$ into standard form:",
            f"${y1} = {m_l}({x1}) + c$",
            f"${y1} = {mx1} + c$",
            f"$c = {c_l}$",
            "Write the final equation in standard form:",
            f"${ans_eq_l}$",
        ]
        # Spoiler-free worked-example diagram: unlabeled line with ONLY the two given points
        we_diag = _safe_build_single_line_diagram(
            m=m,
            c=c,
            vertical_x=None,
            line_label=None,
            points_data=[
                ("p1", x1, y1, format_sa_coord(x1, y1), "primary"),
                ("p2", x2, y2, format_sa_coord(x2, y2), "accent"),
            ],
            alt_text=f"Cartesian plane showing the straight line through {format_sa_coord(x1, y1)} and {format_sa_coord(x2, y2)}.",
        )
        return {
            "prompt_sa": prompt,
            "target_list": [ans_eq],
            "ans_display": ans_eq,
            "modelled": modelled,
            "faded_prompt": r"$\text{Equation}:\ \square$",
            "faded_canonical": ans_eq,
            "faded_input_type": "equation",
            "faded_options": None,
            "solution_steps": sol,
            "diagram_spec": None,
            "we_diagram_spec": we_diag,
            "seed_extra": {"m_val": float(m), "c_val": float(c)},
        }

    # ------------------------------------------------------------------
    # KP 4: Capstone — Parallel/Perp through point & Integrated multi-line
    # ------------------------------------------------------------------
    if sv in ("capstone_parallel_through_pt", "capstone_perp_through_pt"):
        rel = params["rel"]
        px, py = params["px"], params["py"]
        pt_l = _sa_coord_latex(px, py)
        if params["is_special"]:
            ref_kind, ref_val = params["ref_kind"], params["ref_val"]
            ans_kind = params["ans_kind"]
            ref_eq = f"y = {ref_val}" if ref_kind == "horiz" else f"x = {ref_val}"
            ans_eq = f"y = {py}" if ans_kind == "horiz" else f"x = {px}"
            prompt = (
                f"Determine the exact equation of the straight line {rel} to ${ref_eq}$ "
                f"that passes through the point $P{pt_l}$."
            )
            l2_spec = (
                ("l2", Fraction(0), Fraction(py), None, "Target line")
                if ans_kind == "horiz"
                else ("l2", None, None, px, "Target line")
            )
            l1_spec = (
                ("l1", Fraction(0), Fraction(ref_val), None, "Reference line")
                if ref_kind == "horiz"
                else ("l1", None, None, ref_val, "Reference line")
            )
            modelled = [
                WorkedExampleStep(
                    step_latex=f"${ref_eq}$",
                    explanation_short=(
                        "Recognise the reference line as horizontal (parallel to the $x$-axis)."
                        if ref_kind == "horiz"
                        else "Recognise the reference line as vertical (parallel to the $y$-axis)."
                    ),
                ),
                WorkedExampleStep(
                    step_latex=(
                        f"A line {rel} to it through $P{pt_l}$ is "
                        f"{'horizontal' if ans_kind == 'horiz' else 'vertical'}."
                    ),
                    explanation_short=f"Use the constant coordinate of $P{pt_l}$ to write the complete equation.",
                ),
            ]
            sol = [
                f"The reference line ${ref_eq}$ is {'horizontal' if ref_kind == 'horiz' else 'vertical'}.",
                f"A line {rel} to it through $P{pt_l}$ is {'horizontal' if ans_kind == 'horiz' else 'vertical'}: ${ans_eq}$.",
            ]
            we_diag = _safe_build_pair_diagram(
                line1_spec=l1_spec,
                line2_spec=l2_spec,
                highlight_points=[("p1", px, py, f"P{format_sa_coord(px, py)}", "accent")],
                alt_text=f"Cartesian plane showing the reference line and target line passing through P{format_sa_coord(px, py)}.",
            )
            return {
                "prompt_sa": prompt,
                "target_list": [ans_eq],
                "ans_display": ans_eq,
                "modelled": modelled,
                "faded_prompt": r"$\text{Equation}:\ \square$",
                "faded_canonical": ans_eq,
                "faded_input_type": "equation",
                "faded_options": None,
                "solution_steps": sol,
                "diagram_spec": None,
                "we_diagram_spec": we_diag,
                "seed_extra": {"rel": rel, "is_special": True, "m_val": None, "c_val": None},
            }

        m1: Fraction = params["m1"]
        c1: Fraction = params["c1"]
        m2: Fraction = params["m2"]
        c2: Fraction = params["c2"]
        eq_given = (
            _format_rearranged_eq_latex(m1, c1, params["style"], params["mult"])
            if params["use_rearranged"]
            else _format_eq_latex(m1, c1)
        )
        eq_std = _format_eq_latex(m1, c1)
        ans_eq = _format_eq_canonical(m2, c2)
        ans_eq_l = _format_eq_latex(m2, c2)
        m1_l = _frac_to_sa_latex(m1)
        m2_l = _frac_to_sa_latex(m2)
        c2_l = _frac_to_sa_latex(c2)
        m2x = int(m2 * px)
        prompt = (
            f"Determine the equation in standard form $y = mx + c$ of the straight line {rel} to "
            f"${eq_given}$ that passes through the point $P{pt_l}$."
        )
        modelled = [
            WorkedExampleStep(
                step_latex=f"$m_2 = {m2_l}$",
                explanation_short=(
                    f"From ${eq_std}$, $m_1 = {m1_l}$; parallel lines share $m_2 = m_1$."
                    if rel == "parallel"
                    else f"From ${eq_std}$, $m_1 = {m1_l}$; perpendicular lines satisfy $m_1 \\times m_2 = -1$."
                ),
            ),
            WorkedExampleStep(
                step_latex=f"${py} = {m2_l}({px}) + c$",
                explanation_short=f"Substitute $m_2 = {m2_l}$ and $P{pt_l}$ into $y = mx + c$.",
            ),
            WorkedExampleStep(
                step_latex=f"$c = {py} - {_bracket_neg(m2x)}$",
                explanation_short="Isolate $c$, then write the complete equation in standard form $y = mx + c$.",
            ),
        ]
        sol = [
            f"In standard form, the reference line is ${eq_std}$.",
            f"Its gradient is $m_1 = {m1_l}$.",
            f"Therefore, the required {rel} gradient is $m_2 = {m2_l}$.",
            f"Substitute $m_2 = {m2_l}$ and $P{pt_l}$ into standard form:",
            f"${py} = {m2_l}({px}) + c$",
            f"${py} = {m2x} + c$",
            f"$c = {c2_l}$",
            "Write the final equation in standard form:",
            f"${ans_eq_l}$",
        ]
        # Spoiler-free diagram: label lines neutrally without printing the solved target equation
        we_diag = _safe_build_pair_diagram(
            line1_spec=("l1", m1, c1, None, "Reference line"),
            line2_spec=("l2", m2, c2, None, "Target line"),
            highlight_points=[("p1", px, py, f"P{format_sa_coord(px, py)}", "accent")],
            alt_text=f"Cartesian plane showing the reference line and {rel} target line through P{format_sa_coord(px, py)}.",
        )
        return {
            "prompt_sa": prompt,
            "target_list": [ans_eq],
            "ans_display": ans_eq,
            "modelled": modelled,
            "faded_prompt": r"$\text{Equation}:\ \square$",
            "faded_canonical": ans_eq,
            "faded_input_type": "equation",
            "faded_options": None,
            "solution_steps": sol,
            "diagram_spec": None,
            "we_diagram_spec": we_diag,
            "seed_extra": {"m_val": float(m2), "c_val": float(c2), "rel": rel},
        }

    # Integrated multi-line graph: eq of g OR coordinates of intercept A
    m: Fraction = params["m"]
    c_f: Fraction = params["c_f"]
    c_g: Fraction = params["c_g"]
    h_eq: str = params["h_eq"]
    ax: int = params["ax"]
    ay: int = params["ay"]
    eq_f_l = _format_eq_latex(m, c_f)
    eq_g_can = _format_eq_canonical(m, c_g)
    eq_g_l = _format_eq_latex(m, c_g)
    m_l = _frac_to_sa_latex(m)
    c_g_int = int(c_g)
    spec_copy = copy.deepcopy(params["diagram_spec"])

    if sv == "capstone_multiline_eq_g":
        prompt = (
            f"In the integrated Cartesian plane below, line $f$ has equation ${eq_f_l}$, "
            f"line $g$ is parallel to line $f$ and crosses the $y$-axis at ${_sa_coord_latex(0, c_g_int)}$, "
            f"and line $h$ is the special line ${h_eq}$.\n\n"
            f"Determine the equation of line $g$ in standard form $y = mx + c$."
        )
        modelled = [
            WorkedExampleStep(
                step_latex=f"$m_g = {m_l}$",
                explanation_short="Because $g \\parallel f$, line $g$ has the exact same gradient as line $f$.",
            ),
            WorkedExampleStep(
                step_latex=f"Read the $y$-intercept of line $g$ from the graph: ${_sa_coord_latex(0, c_g_int)}$.",
                explanation_short="Combine $m_g$ and $c$ into standard form $y = mx + c$.",
            ),
        ]
        sol = [
            f"Line $f$ has equation ${eq_f_l}$.",
            f"Since $g \\parallel f$, the gradient of line $g$ is $m_g = {m_l}$.",
            f"Read the $y$-intercept of $g$ from the graph: $c = {c_g_int}$.",
            f"Therefore, the equation of line $g$ is ${eq_g_l}$.",
        ]
        return {
            "prompt_sa": prompt,
            "target_list": [eq_g_can],
            "ans_display": eq_g_can,
            "modelled": modelled,
            "faded_prompt": r"$\text{Equation of } g:\ \square$",
            "faded_canonical": eq_g_can,
            "faded_input_type": "equation",
            "faded_options": None,
            "solution_steps": sol,
            "diagram_spec": spec_copy,
            "we_diagram_spec": copy.deepcopy(params["diagram_spec"]),
            "seed_extra": {"m_val": float(m), "c_val": float(c_g)},
        }

    # capstone_multiline_intercept_a
    prompt = (
        f"In the integrated Cartesian plane below, line $f$ has equation ${eq_f_l}$, "
        f"line $g$ is parallel to line $f$ with $y$-intercept ${_sa_coord_latex(0, c_g_int)}$, "
        f"and line $h$ is the special line ${h_eq}$.\n\n"
        f"Determine the exact coordinates of point $A$ (the $x$-intercept of line $g$) in South African $(x\\ ;\\ y)$ form."
    )
    modelled = [
        WorkedExampleStep(
            step_latex=f"${eq_g_l}$",
            explanation_short=f"Since $g \\parallel f$ and $g$ passes through ${_sa_coord_latex(0, c_g_int)}$, write the equation of $g$.",
        ),
        WorkedExampleStep(
            step_latex=f"$0 = {eq_g_l.split('=', 1)[1].strip()}$",
            explanation_short="At the $x$-intercept $A$, substitute $y = 0$, solve for $x$, and write $A$ in $(x\\ ;\\ 0)$ form.",
        ),
    ]
    sol = [
        f"Since $g \\parallel f$ with $y$-intercept ${_sa_coord_latex(0, c_g_int)}$, line $g$ has equation ${eq_g_l}$.",
        "At the $x$-intercept $A$, substitute $y = 0$:",
        f"$0 = {eq_g_l.split('=', 1)[1].strip()}$",
        f"$x = {ax}$",
        f"Therefore, point $A$ has coordinates ${_sa_coord_latex(ax, ay)}$.",
    ]
    return {
        "prompt_sa": prompt,
        "target_list": [str(ax), str(ay)],
        "ans_display": format_sa_coord(ax, ay),
        "modelled": modelled,
        "faded_prompt": r"$\text{Coordinates of } A:\ \square$",
        "faded_canonical": format_sa_coord(ax, ay),
        "faded_input_type": "coordinate",
        "faded_options": None,
        "solution_steps": sol,
        "diagram_spec": spec_copy,
        "we_diagram_spec": copy.deepcopy(params["diagram_spec"]),
        "seed_extra": {"target_x": ax, "target_y": ay},
    }


def _build_worked_example(kp_level: int, we_rendered: dict[str, Any]) -> InteractiveWorkedExample:
    return InteractiveWorkedExample(
        rule_summary_sa_latex=_RULE_SUMMARY_BY_KP[kp_level],
        example_prompt_sa_latex=we_rendered["prompt_sa"],
        modelled_steps=we_rendered["modelled"],
        faded_step_prompt_latex=we_rendered["faded_prompt"],
        faded_step_canonical_answer=we_rendered["faded_canonical"],
        faded_step_input_type=we_rendered.get("faded_input_type"),
        faded_step_options=we_rendered.get("faded_options"),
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
    misconceptions: dict[str, str] = {}

    if sv == "capstone_multiline_intercept_a":
        ax, ay = params["ax"], params["ay"]
        target_str = format_sa_coord(ax, ay)
        cands = [
            format_sa_coord(ay, ax),
            format_sa_coord(-ax, ay),
            format_sa_coord(ax, int(params["c_g"])),
            format_sa_coord(0, int(params["c_g"])),
        ]
        uniq = []
        for s in cands:
            if s != target_str and s not in uniq:
                uniq.append(s)
        mc_options, correct_opt = build_mc_options(target_str, uniq[:3], rng)
        misconceptions[format_sa_coord(ay, ax)] = (
            "Check coordinate order: write the horizontal $x$-value first and $y = 0$ second in $(x\\ ;\\ y)$ form."
        )
        misconceptions[format_sa_coord(-ax, ay)] = (
            "Check the sign when isolating $x$ from $0 = mx + c$."
        )
        hint1 = (
            "First write the equation of line $g$ using the gradient of parallel line $f$ and the $y$-intercept of $g$."
        )
        hint2 = (
            "At the $x$-intercept $A$, substitute $y = 0$ into the equation of line $g$ and solve for $x$, then write $(x\\ ;\\ 0)$."
        )
    elif sv in ("capstone_parallel_through_pt", "capstone_perp_through_pt") and params.get("is_special"):
        px, py = params["px"], params["py"]
        target = target_list[0]
        cands = [f"y = {py}", f"x = {px}", f"y = {px}", f"x = {py}", f"y = {-py}", f"x = {-px}", f"y = {py + 1}", f"x = {px + 1}"]
        uniq: list[str] = []
        for s in cands:
            if s != target and s not in uniq:
                uniq.append(s)
        mc_options, correct_opt = build_mc_options(target, uniq[:3], rng)
        swapped = f"x = {py}" if target.startswith("y") else f"y = {px}"
        misconceptions[swapped] = (
            "Check horizontal vs vertical special lines: horizontal lines have equation $y = c$ and vertical lines have equation $x = k$."
        )
        hint1 = (
            "Identify whether the reference line is horizontal ($y = c$) or vertical ($x = k$), and whether the required line has the same or perpendicular orientation."
        )
        hint2 = (
            "Use the constant $y$-coordinate for a horizontal line or the constant $x$-coordinate for a vertical line through the given point."
        )
    else:
        target = target_list[0]
        m: Fraction = params.get("m2") if "m2" in params else params["m"]
        c: Fraction = params.get("c2") if "c2" in params else (params.get("c_g") if "c_g" in params else params["c"])
        cands_eq: list[str] = []
        for alt_m, alt_c in (
            (-m, c),
            (m, -c),
            (c, m),
            (m, c + 1),
            (m, c - 1),
            (-m, -c),
        ):
            eq_s = _format_eq_canonical(alt_m, alt_c)
            if eq_s != target and eq_s not in cands_eq:
                cands_eq.append(eq_s)
        mc_options, correct_opt = build_mc_options(target, cands_eq[:3], rng)
        neg_m_eq = _format_eq_canonical(-m, c)
        if neg_m_eq != target:
            misconceptions[neg_m_eq] = (
                "Check the sign of your gradient $m$: rising lines have positive gradient and falling lines have negative gradient."
            )
        neg_c_eq = _format_eq_canonical(m, -c)
        if neg_c_eq != target:
            misconceptions[neg_c_eq] = (
                "Check the sign of $c$ when solving $y = mx + c$ on paper."
            )
        if sv.startswith("method1"):
            hint1 = "Read the $y$-intercept $c$ directly where the line crosses the $y$-axis, then compute $m = \\dfrac{y_2 - y_1}{x_2 - x_1}$."
            hint2 = "Substitute both $m$ and $c$ into standard form $y = mx + c$."
        elif sv.startswith("method2"):
            hint1 = "Start with standard form $y = mx + c$ and substitute the given gradient $m$ and point $(x_1\\ ;\\ y_1)$."
            hint2 = "Solve for $c$ with one equals sign per line, then write the complete equation $y = mx + c$."
        elif sv.startswith("method3"):
            hint1 = "First choose two distinct points $(x_1\\ ;\\ y_1)$ and $(x_2\\ ;\\ y_2)$ and calculate $m = \\dfrac{y_2 - y_1}{x_2 - x_1}$."
            hint2 = "Substitute $m$ and either point into $y = mx + c$ to solve for $c$, then write the full equation."
        elif sv == "capstone_multiline_eq_g":
            hint1 = "Parallel lines $f$ and $g$ share the exact same gradient. Read $m_f$ from the equation of $f$."
            hint2 = "Combine $m_g = m_f$ with the $y$-intercept of $g$ from the graph to write $y = mx + c$."
        else:
            hint1 = "Rewrite the reference line into standard form $y = mx + c$ first if needed, then find $m_2$ using the parallel or perpendicular rule."
            hint2 = "Substitute $m_2$ and the given point $P(x_1\\ ;\\ y_1)$ into $y = mx + c$ to solve for $c$."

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
class Gr9Pfa019Generator(QuestionGenerator):
    """Atomic micro-generator for gr9_pfa_019: Determining the Equation of a Straight Line (Wave 6 Capstone)."""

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
                    "Double-check your gradient $m$ and $y$-intercept $c$ substitution in $y = mx + c$ with one equals sign per line."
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
