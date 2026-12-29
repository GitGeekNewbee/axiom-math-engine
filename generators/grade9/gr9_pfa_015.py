"""Standalone micro-generator for gr9_pfa_015: Standard Form (y = mx + c), Gradient, and the Gradient-Intercept Method.

Covers a 4-KP Grade 9 CAPS mastery progression using the Stage 0 deterministic
Cartesian Plane Renderer (``kind: "cartesian"`` v1.0):
  - KP 1: Reading m and c from standard form (y = mx + c) and classifying all four
          gradient types (positive, negative, zero, undefined) from a graph
  - KP 2: Calculating exact gradient m = (y2 - y1) / (x2 - x1) from a validated
          Cartesian diagram (with gradient triangle) or two given points (x ; y)
  - KP 3: Rewriting equations not yet in standard form (e.g. 2y = 4x - 6, y - 2x = 3,
          3y = -2x + 9, -4x + 6 + 2y = 0, 4y - x = 8) into y = mx + c to find m, c,
          or the full standard-form equation y = mx + c
  - KP 4: Sketching and interpreting with the Gradient-Intercept Method — stepping
          from (0 ; c) by rise/run to find the next plotted point (x ; y), or matching
          an equation to the correct plotted straight line (A, B, C)
"""

from __future__ import annotations

import copy
import math
import random
from decimal import Decimal
from fractions import Fraction
from functools import lru_cache
from typing import Any

from app.curriculum.loader import NodeRecord
from app.generators.base import (
    GeneratedProblemBundle,
    InteractiveWorkedExample,
    MultipleChoiceOption,
    QuestionGenerator,
    SketchAnchorSpec,
    SketchBoundsSpec,
    SketchSelfCheckItem,
    SketchTaskSpec,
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
    make_gradient_triangle,
)
from generators.grade9._cartesian_layout import validate_cartesian_spec
from generators.grade9._common import (
    build_mc_options,
    build_spec_bundle,
    dec,
    make_rng,
)

NODE_ID = "gr9_pfa_015"

_RULE_SUMMARY_BY_KP: dict[int, str] = {
    1: (
        "**Standard Form ($y = mx + c$) and the Four Gradient Types:**\n"
        "1. In standard form $y = mx + c$, $m$ is the **gradient** (coefficient of $x$) and $c$ is the **$y$-intercept** at $(0\\ ;\\ c)$.\n"
        "2. Trace a graph **from left to right**: rising is **positive**, falling is **negative**, horizontal ($y = c$) is **zero**, and vertical ($x = k$) is **undefined**.\n"
        "3. Write coordinates in South African semicolon form $(x\\ ;\\ y)$."
    ),
    2: (
        "**Calculating Gradient ($m = \\dfrac{y_2 - y_1}{x_2 - x_1}$):**\n"
        "1. Identify two points $A(x_1\\ ;\\ y_1)$ and $B(x_2\\ ;\\ y_2)$ on the straight line.\n"
        "2. Put the vertical rise ($\\Delta y = y_2 - y_1$) in the numerator and the horizontal run ($\\Delta x = x_2 - x_1$) in the denominator.\n"
        "3. Simplify to an exact integer, simplest fraction, or terminating South African decimal comma."
    ),
    3: (
        "**Rewriting Equations Into Standard Form ($y = mx + c$):**\n"
        "1. Always isolate the $y$-term on the left-hand side first (flipping signs when moving terms across $=$).\n"
        "2. Divide **every term** by the coefficient of $y$ so the equation reads $y = mx + c$.\n"
        "3. Only read the gradient $m$ and $y$-intercept $c$ once $y$ is alone with coefficient $1$."
    ),
    4: (
        "**The Gradient-Intercept Method:**\n"
        "1. Write the equation in standard form $y = mx + c$ (rearranging first if necessary).\n"
        "2. Plot the $y$-intercept $(0\\ ;\\ c)$ on the vertical $y$-axis.\n"
        "3. Write $m = \\dfrac{\\Delta y}{\\Delta x}$ and step right by $\\Delta x$ (run) and vertically by $\\Delta y$ (rise) from $(0\\ ;\\ c)$ to locate the next plotted point."
    ),
}

_TIER_SLOTS: dict[int, list[tuple[str, str]]] = {
    1: [
        ("pfa_read_m_c_standard_form", "read_m_from_std"),
        ("pfa_read_m_c_standard_form", "read_y_int_coord_from_std"),
        ("pfa_classify_gradient_type", "classify_gradient_type"),
        ("pfa_read_m_c_standard_form", "read_m_from_std"),
    ],
    2: [
        ("pfa_calc_gradient", "gradient_from_graph_triangle"),
        ("pfa_calc_gradient", "gradient_from_two_points"),
    ],
    3: [
        ("pfa_rewrite_standard_form", "rewrite_find_m"),
        ("pfa_rewrite_standard_form", "rewrite_find_c"),
        ("pfa_rewrite_standard_form", "rewrite_full_std_eq"),
    ],
    4: [
        ("pfa_grad_int_step_point", "step_from_y_int_std"),
        ("pfa_grad_int_step_point", "step_from_y_int_rearranged"),
        ("pfa_match_eq_to_line", "match_eq_to_line"),
        ("pfa_sketch_gradient_intercept", "sketch_gradient_intercept"),
    ],
}

# 50/50 Pen-and-Paper Sketching mix for KP 4: even seeds -> sketching, odd seeds -> answer-only.
_SKETCH_MIX_SLOTS: dict[int, tuple[list[tuple[str, str]], list[tuple[str, str]]]] = {
    4: (
        [
            ("pfa_grad_int_step_point", "step_from_y_int_std"),
            ("pfa_grad_int_step_point", "step_from_y_int_rearranged"),
            ("pfa_match_eq_to_line", "match_eq_to_line"),
        ],
        [
            ("pfa_sketch_gradient_intercept", "sketch_gradient_intercept"),
        ],
    ),
}


# ---------------------------------------------------------------------------
# Helpers: Exact Fraction / SA Number Formatting & Equation Formatters
# ---------------------------------------------------------------------------


def _sa_latex_num(value: int | Decimal) -> str:
    return format_sa_number(value, max_decimals=2).replace(",", "{,}")


def _sa_plain_num(value: int | Decimal) -> str:
    return format_sa_number(value, max_decimals=2)


def _sa_coord_latex(x: int | Decimal, y: int | Decimal) -> str:
    return f"({_sa_latex_num(x)}\\ ;\\ {_sa_latex_num(y)})"


def _frac_to_plain(frac: Fraction) -> str:
    if frac.denominator == 1:
        return str(frac.numerator)
    return f"{frac.numerator}/{frac.denominator}"


def _frac_to_latex(frac: Fraction) -> str:
    if frac.denominator == 1:
        return str(frac.numerator)
    if frac.numerator < 0:
        return f"-\\dfrac{{{abs(frac.numerator)}}}{{{frac.denominator}}}"
    return f"\\dfrac{{{frac.numerator}}}{{{frac.denominator}}}"


def _format_std_eq_latex(m: Fraction, c: int) -> str:
    """Format ``y = mx + c`` in clean LaTeX supporting integer or fractional ``m``."""
    if m == 0:
        return f"y = {c}"
    if m == 1:
        mx = "x"
    elif m == -1:
        mx = "-x"
    elif m.denominator == 1:
        mx = f"{m.numerator}x"
    else:
        mx = f"{_frac_to_latex(m)}x"

    if c == 0:
        return f"y = {mx}"
    if c > 0:
        return f"y = {mx} + {c}"
    return f"y = {mx} - {abs(c)}"


def _format_std_eq_plain(m: Fraction, c: int) -> str:
    """Format ``y = mx + c`` in plain canonical SymPy-friendly SA text."""
    if m == 0:
        return f"y = {c}"
    if m == 1:
        mx = "x"
    elif m == -1:
        mx = "-x"
    elif m.denominator == 1:
        mx = f"{m.numerator}x"
    else:
        mx = f"({m.numerator}/{m.denominator})x"

    if c == 0:
        return f"y = {mx}"
    if c > 0:
        return f"y = {mx} + {c}"
    return f"y = {mx} - {abs(c)}"


def _format_non_std_eq(kind: str, a_y: int, m_num: int, c_val: int) -> str:
    """Format an equation not yet in standard form corresponding to ``a_y * y = m_num * x + a_y * c_val``.

    Kinds:
      - ``"by_eq_ax_c"``:   ``3y = -2x + 9`` or ``2y = 4x - 6``
      - ``"by_minus_ax_c"``: ``4y - x = 8`` or ``y - 2x = 3``
      - ``"ax_c_by_zero"``:  ``-4x + 6 + 2y = 0``
    """
    rhs_c = a_y * c_val
    y_term = "y" if a_y == 1 else f"{a_y}y"

    if kind == "by_eq_ax_c":
        if m_num == 1:
            x_term = "x"
        elif m_num == -1:
            x_term = "-x"
        else:
            x_term = f"{m_num}x"
        if rhs_c == 0:
            return f"{y_term} = {x_term}"
        c_part = f"+ {rhs_c}" if rhs_c > 0 else f"- {abs(rhs_c)}"
        return f"{y_term} = {x_term} {c_part}"

    if kind == "by_minus_ax_c":
        # a_y*y - m_num*x = rhs_c
        neg_m = -m_num
        if neg_m == 1:
            x_part = "+ x"
        elif neg_m == -1:
            x_part = "- x"
        elif neg_m > 0:
            x_part = f"+ {neg_m}x"
        else:
            x_part = f"- {abs(neg_m)}x"
        return f"{y_term} {x_part} = {rhs_c}"

    # ax_c_by_zero: (-m_num)x + (-rhs_c) + a_y*y = 0
    lead_x = -m_num
    const_lhs = -rhs_c
    if lead_x == 1:
        x_str = "x"
    elif lead_x == -1:
        x_str = "-x"
    else:
        x_str = f"{lead_x}x"
    c_str = f" + {const_lhs}" if const_lhs > 0 else (f" - {abs(const_lhs)}" if const_lhs < 0 else "")
    return f"{x_str}{c_str} + {y_term} = 0"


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


def _select_cycled_slot(
    cognitive_level: int,
    seed: int | None,
    rng: random.Random,
) -> tuple[str, str]:
    lvl = max(1, min(4, int(cognitive_level)))
    if lvl in _SKETCH_MIX_SLOTS:
        answer_slots, sketch_slots = _SKETCH_MIX_SLOTS[lvl]
        if seed is None:
            group = sketch_slots if rng.randrange(2) == 0 else answer_slots
            return rng.choice(group)
        s = int(seed)
        if s % 2 == 0:
            return sketch_slots[(s // 2 - 1) % len(sketch_slots)]
        return answer_slots[((s - 1) // 2) % len(answer_slots)]
    slots = _TIER_SLOTS[lvl]
    if seed is None:
        return rng.choice(slots)
    return slots[(seed - 1) % len(slots)]


@lru_cache(maxsize=64)
def _shuffled_indices(length: int, salt: int) -> tuple[int, ...]:
    indices = list(range(length))
    random.Random(f"{NODE_ID}:pool:{salt}").shuffle(indices)
    return tuple(indices)


def _pick_from_pool(pool: list[Any], seed: int | None, rng: random.Random, salt: int) -> Any:
    if seed is None:
        return rng.choice(pool)
    order = _shuffled_indices(len(pool), salt)
    return pool[order[(seed - 1) % len(pool)]]


def _find_task_by_id(spec: dict[str, Any], task_id: str) -> dict[str, Any]:
    for tier in spec["difficulty_ladder"].values():
        for task in tier["tasks"]:
            if task["task_id"] == task_id:
                return task
    raise KeyError(f"Task '{task_id}' not found in {NODE_ID} spec.json")


# ---------------------------------------------------------------------------
# Precomputed Deterministic Parameter Pools (Zero Collisions / Non-Degenerate)
# ---------------------------------------------------------------------------

# KP 1a/1b: (m_frac, c) for standard form y = mx + c
_KP1_STD_POOL: list[tuple[Fraction, int]] = [
    (m, c)
    for m in (
        Fraction(-3, 1),
        Fraction(-2, 1),
        Fraction(-1, 1),
        Fraction(-2, 3),
        Fraction(-1, 2),
        Fraction(-1, 3),
        Fraction(1, 4),
        Fraction(1, 3),
        Fraction(1, 2),
        Fraction(2, 3),
        Fraction(1, 1),
        Fraction(2, 1),
        Fraction(3, 1),
    )
    for c in (-5, -4, -3, -2, -1, 0, 1, 2, 3, 4, 5)
    if not (m == Fraction(-1, 1) and c == 4)  # Reserve lesson.md Worked Example 1a
    and not (m == Fraction(3, 2) and c == 0)  # Reserve lesson.md Worked Example 1b
    and (m != c)  # Ensure m and c are distinct so traps are distinguishable
]

# KP 1c: (grad_type, m_or_none, c_or_x)
_KP1_CLASSIFY_POOL: list[tuple[str, Fraction | None, int]] = [
    ("positive", Fraction(1, 1), -2),
    ("positive", Fraction(2, 1), -1),
    ("positive", Fraction(1, 2), 1),
    ("positive", Fraction(1, 1), 1),
    ("positive", Fraction(2, 1), 1),
    ("positive", Fraction(1, 2), -2),
    ("negative", Fraction(-1, 1), 2),
    ("negative", Fraction(-2, 1), 1),
    ("negative", Fraction(-1, 2), -1),
    ("negative", Fraction(-1, 1), -1),
    ("negative", Fraction(-2, 1), -1),
    ("negative", Fraction(-1, 2), 2),
    ("zero", Fraction(0, 1), -3),
    ("zero", Fraction(0, 1), -2),
    ("zero", Fraction(0, 1), -1),
    ("zero", Fraction(0, 1), 1),
    ("zero", Fraction(0, 1), 2),
    ("zero", Fraction(0, 1), 3),
    ("undefined", None, -3),
    ("undefined", None, -2),
    ("undefined", None, -1),
    ("undefined", None, 1),
    ("undefined", None, 2),
    ("undefined", None, 3),
]

# KP 2a: Graph with gradient triangle inside [-5, 5] x [-5, 5]
# (x1, y1, x2, y2, m_frac, c_frac)
_KP2_GRAPH_POOL: list[tuple[int, int, int, int, Fraction, Fraction]] = []
for _x1 in (-4, -3, -2, -1, 0, 1):
    for _y1 in (-3, -2, -1, 0, 1, 2, 3):
        for _dx in (1, 2, 3, 4):
            for _dy in (-4, -3, -2, -1, 1, 2, 3, 4):
                _x2 = _x1 + _dx
                _y2 = _y1 + _dy
                if not (-4 <= _x2 <= 4 and -4 <= _y2 <= 4):
                    continue
                if _x1 == 0 and _y1 == -1 and _x2 == 3 and _y2 == 1:
                    continue  # Reserve lesson.md Worked Example 2
                if abs(_dx) == abs(_dy) and abs(_dx) == 1:
                    continue  # Keep gradient triangle legible on 360px canvas
                if math.hypot(_dx, _dy) < 2.2:
                    continue
                _m = Fraction(_dy, _dx)
                _c = Fraction(_y1, 1) - _m * _x1
                if abs(_c) <= 4 and _m.denominator in (1, 2, 3, 4):
                    _KP2_GRAPH_POOL.append((_x1, _y1, _x2, _y2, _m, _c))

# KP 2b: Two points (x1, y1) and (x2, y2) with wider integer range
_KP2_POINTS_POOL: list[tuple[int, int, int, int, Fraction]] = []
for _x1 in (-5, -4, -3, -2, -1, 0, 1, 2):
    for _y1 in (-6, -4, -3, -2, -1, 0, 1, 2, 3, 4):
        for _dx in (1, 2, 3, 4, 5):
            for _dy in (-6, -4, -3, -2, -1, 1, 2, 3, 4, 6):
                _x2 = _x1 + _dx
                _y2 = _y1 + _dy
                if not (-6 <= _x2 <= 7 and -8 <= _y2 <= 8):
                    continue
                _m = Fraction(_dy, _dx)
                if _m.denominator in (1, 2, 3, 4) and abs(_m) <= 4 and _dx != _dy:
                    _KP2_POINTS_POOL.append((_x1, _y1, _x2, _y2, _m))

# KP 3a/3b: Equations not yet in standard form -> find m or c
# (kind, a_y, m_num, c_val, m_frac)
_KP3_REWRITE_POOL: list[tuple[str, int, int, int, Fraction]] = []
for _kind in ("by_eq_ax_c", "by_minus_ax_c", "ax_c_by_zero"):
    for _a_y in (1, 2, 3, 4):
        for _m_num in (-6, -5, -4, -3, -2, -1, 1, 2, 3, 4, 5, 6):
            if _kind == "by_eq_ax_c" and _a_y == 1:
                continue  # Already in standard form y = mx + c!
            _m = Fraction(_m_num, _a_y)
            if _m.denominator not in (1, 2, 3, 4) or abs(_m) > 4:
                continue
            for _c_val in (-5, -4, -3, -2, -1, 1, 2, 3, 4, 5):
                # Reserve lesson.md Worked Example 3 equations
                if _a_y == 2 and _m_num == 4 and _c_val == -3:
                    continue
                if _a_y == 3 and _m_num == -2 and _c_val == 3:
                    continue
                if _a_y == 4 and _m_num == 1 and _c_val == 2:
                    continue
                if abs(_a_y * _c_val) > 16:
                    continue
                if _m == _c_val:
                    continue
                _KP3_REWRITE_POOL.append((_kind, _a_y, _m_num, _c_val, _m))

# KP 3c: Rewrite into full standard form y = mx + c (clean integer m & c for exact symbolic entry)
_KP3_FULL_EQ_POOL: list[tuple[str, int, int, int, Fraction]] = [
    item for item in _KP3_REWRITE_POOL if item[4].denominator == 1
]

# KP 4a/4b: Step from (0 ; c) by run = q, rise = p -> (q ; c + p) inside [-4, 4]
_KP4_STEP_STD_POOL: list[tuple[Fraction, int, int, int]] = []
for _p, _q in (
    (1, 2), (-1, 2), (2, 3), (-2, 3), (1, 3), (-1, 3), (3, 2), (-3, 2),
    (1, 4), (-1, 4), (3, 4), (-3, 4),
    (2, 1), (-2, 1), (3, 1), (-3, 1), (1, 1), (-1, 1),
):
    for _c in (-4, -3, -2, -1, 0, 1, 2, 3, 4):
        if _p == -2 and _q == 3 and _c == 3:
            continue  # Reserve lesson.md Worked Example 4
        if _p == 2 and _q == 1 and _c == -3:
            continue  # Reserve lesson.md Worked Example 3A
        _ny = _c + _p
        if -4 <= _ny <= 4 and _q != _ny:
            _KP4_STEP_STD_POOL.append((Fraction(_p, _q), _c, _q, _ny))

_KP4_STEP_REARR_POOL: list[tuple[str, int, int, int, Fraction, int, int]] = []
for _kind in ("by_eq_ax_c", "by_minus_ax_c"):
    for _a_y in (2, 3):
        for _p, _q in ((1, 2), (-1, 2), (2, 3), (-2, 3), (1, 3), (-1, 3), (2, 1), (-2, 1), (1, 1), (-1, 1)):
            if _a_y % _q != 0:
                continue
            _m_num = _p * (_a_y // _q)
            for _c in (-3, -2, -1, 1, 2, 3):
                _ny = _c + _p
                if -4 <= _ny <= 4 and _q != _ny and abs(_a_y * _c) <= 12:
                    if _a_y == 2 and _m_num == 4 and _c == -3:
                        continue
                    if _a_y == 3 and _m_num == -2 and _c == 3:
                        continue
                    _KP4_STEP_REARR_POOL.append((_kind, _a_y, _m_num, _c, Fraction(_p, _q), _q, _ny))

# KP 4d Option B Sketching pool: (m_frac, c_val, step_x, step_y) with c_val != 0
# Also exclude symmetric y = -x + c (c > 1) where swapped (step_y ; step_x) also satisfies on_line_positive_x.
_KP4_SKETCH_GI_POOL: list[tuple[Fraction, int, int, int]] = [
    item
    for item in _KP4_STEP_STD_POOL
    if item[1] != 0
    and item[2] > 0
    and item[2] != item[3]
    and not (item[3] > 0 and item[0] * item[3] + item[1] == item[2])
]

# KP 4c: Match equation to one of 3 plotted lines (A, B, C)
_KP4_LINE_MATCH_POOL: list[tuple[Fraction, int, Fraction, int, Fraction, int, int]] = []
for _m in (Fraction(2, 1), Fraction(-2, 1), Fraction(1, 1), Fraction(-1, 1), Fraction(1, 2), Fraction(-1, 2)):
    for _c in (-3, -2, -1, 1, 2, 3):
        d1_m, d1_c = -_m, _c
        d2_m, d2_c = _m, -_c
        for _perm_idx in range(3):
            _KP4_LINE_MATCH_POOL.append((_m, _c, d1_m, d1_c, d2_m, d2_c, _perm_idx))


# ---------------------------------------------------------------------------
# Validated Cartesian Diagram Builders (Cached & Zero-Collision)
# ---------------------------------------------------------------------------


@lru_cache(maxsize=256)
def _build_single_line_classify_diagram_cached(
    grad_type: str,
    m_num: int | None,
    m_den: int | None,
    c_or_x: int,
) -> dict[str, Any]:
    domain = {"xMin": -5, "xMax": 5, "yMin": -5, "yMax": 5, "xStep": 1, "yStep": 1}
    axes = _make_axes_config(x_tick_step=1, y_tick_step=1)
    if grad_type == "undefined":
        line = make_cartesian_line("line_main", domain=domain, vertical_x=c_or_x, color_role="primary")
        alt_text = "Cartesian plane showing a vertical straight line parallel to the y-axis."
    else:
        slope_dec = dec(m_num or 0) / dec(m_den or 1)
        line = make_cartesian_line("line_main", domain=domain, slope=slope_dec, y_intercept=c_or_x, color_role="primary")
        alt_text = "Cartesian plane showing a straight-line graph for gradient classification."
    spec = build_cartesian_spec(domain=domain, axes=axes, lines=[line], points=[], alt_text=alt_text)
    errors = validate_cartesian_spec(spec)
    if errors:
        raise ValueError(f"Invalid classify Cartesian diagram in {NODE_ID}: {errors}")
    return spec


@lru_cache(maxsize=512)
def _build_gradient_triangle_diagram_cached(
    x1: int,
    y1: int,
    x2: int,
    y2: int,
    show_delta_labels: bool,
    prefix_a: str,
    prefix_b: str,
) -> dict[str, Any]:
    domain = {"xMin": -5, "xMax": 5, "yMin": -5, "yMax": 5, "xStep": 1, "yStep": 1}
    axes = _make_axes_config(x_tick_step=1, y_tick_step=1)
    dx = x2 - x1
    dy = y2 - y1
    slope_dec = dec(dy) / dec(dx)
    y_int_dec = dec(y1) - slope_dec * dec(x1)
    lines = [
        make_cartesian_line(
            "line_main",
            domain=domain,
            slope=slope_dec,
            y_intercept=y_int_dec,
            color_role="primary",
            highlight_id="line_main",
        )
    ]
    points = [
        make_cartesian_point("pt_a", x1, y1, prefix=prefix_a, show_coords=True, color_role="primary", highlight_id="pt_a"),
        make_cartesian_point("pt_b", x2, y2, prefix=prefix_b, show_coords=True, color_role="secondary", highlight_id="pt_b"),
    ]
    annotations = [
        make_gradient_triangle(
            "tri_main",
            (x1, y1),
            (x2, y2),
            rise_label=f"Δy = {dy}" if show_delta_labels else "",
            run_label=f"Δx = {dx}" if show_delta_labels else "",
            color_role="accent",
            highlight_id="tri_main",
        )
    ]
    alt_text = (
        f"Cartesian plane showing a straight line through {prefix_a}{format_sa_coord(x1, y1)} "
        f"and {prefix_b}{format_sa_coord(x2, y2)} with a right-angle gradient triangle."
    )
    spec = build_cartesian_spec(
        domain=domain,
        axes=axes,
        lines=lines,
        points=points,
        annotations=annotations,
        alt_text=alt_text,
    )
    errors = validate_cartesian_spec(spec)
    if errors:
        raise ValueError(f"Invalid gradient-triangle diagram in {NODE_ID}: {errors}")
    return spec


@lru_cache(maxsize=256)
def _build_start_y_intercept_diagram_cached(c_val: int) -> dict[str, Any]:
    """Build a spoiler-free Cartesian diagram showing ONLY the starting y-intercept (0 ; c)."""
    domain = {"xMin": -5, "xMax": 5, "yMin": -5, "yMax": 5, "xStep": 1, "yStep": 1}
    axes = _make_axes_config(x_tick_step=1, y_tick_step=1)
    points = [
        make_cartesian_point(
            "pt_yint",
            0,
            c_val,
            prefix="",
            show_coords=True,
            color_role="primary",
            highlight_id="pt_yint",
        )
    ]
    alt_text = (
        f"Cartesian plane showing only the starting y-intercept {format_sa_coord(0, c_val)} on the y-axis."
    )
    spec = build_cartesian_spec(
        domain=domain,
        axes=axes,
        lines=[],
        points=points,
        alt_text=alt_text,
    )
    errors = validate_cartesian_spec(spec)
    if errors:
        raise ValueError(f"Invalid y-intercept diagram in {NODE_ID}: {errors}")
    return spec


@lru_cache(maxsize=256)
def _build_sketch_gi_diagram_cached(
    m_num: int,
    m_den: int,
    c_val: int,
    step_x: int,
    step_y: int,
    eq_label: str,
) -> dict[str, Any]:
    domain = {"xMin": -5, "xMax": 5, "yMin": -5, "yMax": 5, "xStep": 1, "yStep": 1}
    axes = _make_axes_config(x_tick_step=1, y_tick_step=1)
    slope_dec = dec(m_num) / dec(m_den)
    lines = [
        make_cartesian_line(
            "line_main",
            domain=domain,
            slope=slope_dec,
            y_intercept=c_val,
            label=eq_label,
            style="solid",
            color_role="primary",
            arrows=True,
            highlight_id="line_main",
        )
    ]
    points = [
        make_cartesian_point(
            "pt_yint",
            0,
            c_val,
            prefix="",
            show_coords=True,
            color_role="primary",
            highlight_id="pt_yint",
        ),
        make_cartesian_point(
            "pt_step",
            step_x,
            step_y,
            prefix="",
            show_coords=True,
            color_role="secondary",
            highlight_id="pt_step",
        ),
    ]
    alt_text = (
        f"Straight line {eq_label} plotted through y-intercept {format_sa_coord(0, c_val)} "
        f"and second point {format_sa_coord(step_x, step_y)}."
    )
    spec = build_cartesian_spec(
        domain=domain,
        axes=axes,
        lines=lines,
        points=points,
        alt_text=alt_text,
    )
    errors = validate_cartesian_spec(spec)
    if errors:
        raise ValueError(f"Invalid sketch GI diagram in {NODE_ID}: {errors}")
    return spec


@lru_cache(maxsize=256)
def _build_three_lines_diagram_cached(
    lines_tuple: tuple[tuple[str, int, int, int, str, str], ...],
    alt_text: str,
) -> dict[str, Any]:
    domain = {"xMin": -5, "xMax": 5, "yMin": -5, "yMax": 5, "xStep": 1, "yStep": 1}
    axes = _make_axes_config(x_tick_step=1, y_tick_step=1)
    lines = [
        make_cartesian_line(
            lid,
            domain=domain,
            slope=dec(m_num) / dec(m_den),
            y_intercept=c_val,
            label=lbl,
            style="solid",
            color_role=color_role,  # type: ignore[arg-type]
            arrows=True,
            highlight_id=lid,
        )
        for lid, m_num, m_den, c_val, lbl, color_role in lines_tuple
    ]
    spec = build_cartesian_spec(domain=domain, axes=axes, lines=lines, points=[], alt_text=alt_text)
    errors = validate_cartesian_spec(spec)
    if errors:
        raise ValueError(f"Invalid 3-line diagram in {NODE_ID}: {errors}")
    return spec


# ---------------------------------------------------------------------------
# Parameter Sampling for All 4 KPs
# ---------------------------------------------------------------------------


def _sample_params(
    task_id: str,
    sub_variant: str,
    seed: int | None,
    rng: random.Random,
) -> dict[str, Any]:
    # KP 1a / 1b
    if task_id == "pfa_read_m_c_standard_form":
        salt = 101 if sub_variant == "read_m_from_std" else 109
        m_frac, c = _pick_from_pool(_KP1_STD_POOL, seed, rng, salt=salt)
        eq_latex = _format_std_eq_latex(m_frac, c)
        if sub_variant == "read_m_from_std":
            return {
                "sub_variant": sub_variant,
                "m_frac": m_frac,
                "c": c,
                "eq_display": eq_latex,
                "ans_display": _frac_to_plain(m_frac),
                "ans_float": float(m_frac),
            }
        return {
            "sub_variant": sub_variant,
            "m_frac": m_frac,
            "c": c,
            "eq_display": eq_latex,
            "target_x": 0,
            "target_y": c,
            "ans_display": f"(0 ; {c})",
        }

    # KP 1c
    if task_id == "pfa_classify_gradient_type":
        grad_type, m_frac, c_or_x = _pick_from_pool(_KP1_CLASSIFY_POOL, seed, rng, salt=117)
        return {
            "sub_variant": sub_variant,
            "target_type": grad_type,
            "m_frac": m_frac,
            "c_or_x": c_or_x,
        }

    # KP 2
    if task_id == "pfa_calc_gradient":
        if sub_variant == "gradient_from_graph_triangle":
            x1, y1, x2, y2, m_frac, _c_frac = _pick_from_pool(_KP2_GRAPH_POOL, seed, rng, salt=201)
        else:
            x1, y1, x2, y2, m_frac = _pick_from_pool(_KP2_POINTS_POOL, seed, rng, salt=209)
        inv_float = float(Fraction(x2 - x1, y2 - y1)) if y2 != y1 else None
        return {
            "sub_variant": sub_variant,
            "x1": x1,
            "y1": y1,
            "x2": x2,
            "y2": y2,
            "m_frac": m_frac,
            "ans_display": _frac_to_plain(m_frac),
            "ans_float": float(m_frac),
            "inv_float": inv_float,
        }

    # KP 3
    if task_id == "pfa_rewrite_standard_form":
        if sub_variant == "rewrite_full_std_eq":
            kind, a_y, m_num, c_val, m_frac = _pick_from_pool(_KP3_FULL_EQ_POOL, seed, rng, salt=317)
            eq_raw = _format_non_std_eq(kind, a_y, m_num, c_val)
            std_plain = _format_std_eq_plain(m_frac, c_val)
            std_latex = _format_std_eq_latex(m_frac, c_val)
            return {
                "sub_variant": sub_variant,
                "kind": kind,
                "a_y": a_y,
                "m_num": m_num,
                "c_val": c_val,
                "m_frac": m_frac,
                "eq_display": eq_raw,
                "std_plain": std_plain,
                "std_latex": std_latex,
                "ans_display": std_plain,
            }
        salt = 301 if sub_variant == "rewrite_find_m" else 309
        kind, a_y, m_num, c_val, m_frac = _pick_from_pool(_KP3_REWRITE_POOL, seed, rng, salt=salt)
        eq_raw = _format_non_std_eq(kind, a_y, m_num, c_val)
        std_latex = _format_std_eq_latex(m_frac, c_val)
        ans_str = _frac_to_plain(m_frac) if sub_variant == "rewrite_find_m" else str(c_val)
        ans_fl = float(m_frac) if sub_variant == "rewrite_find_m" else float(c_val)
        return {
            "sub_variant": sub_variant,
            "kind": kind,
            "a_y": a_y,
            "m_num": m_num,
            "c_val": c_val,
            "m_frac": m_frac,
            "eq_display": eq_raw,
            "std_latex": std_latex,
            "ans_display": ans_str,
            "ans_float": ans_fl,
        }

    # KP 4d: Option B Gradient-Intercept pen-and-paper sketching
    if task_id == "pfa_sketch_gradient_intercept":
        m_frac, c_val, step_x, step_y = _pick_from_pool(_KP4_SKETCH_GI_POOL, seed, rng, salt=433)
        eq_latex = _format_std_eq_latex(m_frac, c_val)
        eq_plain = _format_std_eq_plain(m_frac, c_val)
        return {
            "sub_variant": sub_variant,
            "m_frac": m_frac,
            "c_val": c_val,
            "eq_display": eq_latex,
            "eq_plain": eq_plain,
            "anchor1_coord": f"(0 ; {c_val})",
            "anchor2_coord": f"({step_x} ; {step_y})",
            "target_x": step_x,
            "target_y": step_y,
        }

    # KP 4a / 4b
    if task_id == "pfa_grad_int_step_point":
        if sub_variant == "step_from_y_int_std":
            m_frac, c_val, nx, ny = _pick_from_pool(_KP4_STEP_STD_POOL, seed, rng, salt=401)
            eq_latex = _format_std_eq_latex(m_frac, c_val)
            return {
                "sub_variant": sub_variant,
                "m_frac": m_frac,
                "c_val": c_val,
                "eq_display": eq_latex,
                "std_latex": eq_latex,
                "target_x": nx,
                "target_y": ny,
            }
        kind, a_y, m_num, c_val, m_frac, nx, ny = _pick_from_pool(
            _KP4_STEP_REARR_POOL, seed, rng, salt=409
        )
        eq_raw = _format_non_std_eq(kind, a_y, m_num, c_val)
        std_latex = _format_std_eq_latex(m_frac, c_val)
        return {
            "sub_variant": sub_variant,
            "kind": kind,
            "a_y": a_y,
            "m_num": m_num,
            "m_frac": m_frac,
            "c_val": c_val,
            "eq_display": eq_raw,
            "std_latex": std_latex,
            "target_x": nx,
            "target_y": ny,
        }

    # KP 4c: Match equation to line A/B/C
    tm, tc, d1m, d1c, d2m, d2c, perm_idx = _pick_from_pool(_KP4_LINE_MATCH_POOL, seed, rng, salt=419)
    raw_lines = [(tm, tc), (d1m, d1c), (d2m, d2c)]
    rotated = raw_lines[perm_idx:] + raw_lines[:perm_idx]
    target_idx = rotated.index((tm, tc))
    letters = ["A", "B", "C"]
    return {
        "sub_variant": sub_variant,
        "lines_mc": rotated,
        "letters": letters,
        "target_idx": target_idx,
        "target_letter": letters[target_idx],
        "target_m": tm,
        "target_c": tc,
        "eq_display": _format_std_eq_latex(tm, tc),
    }


def _target_key_from_params(task_id: str, params: dict[str, Any]) -> tuple[str, ...]:
    sv = params["sub_variant"]
    if task_id == "pfa_sketch_gradient_intercept":
        return (str(params["target_x"]), str(params["target_y"]))
    if sv in {"read_y_int_coord_from_std", "step_from_y_int_std", "step_from_y_int_rearranged"}:
        return (str(params["target_x"]), str(params["target_y"]))
    if task_id == "pfa_classify_gradient_type":
        return (str(params["target_type"]), str(params["c_or_x"]))
    if task_id == "pfa_match_eq_to_line":
        return (str(params["target_m"]), str(params["target_c"]))
    return (str(params["ans_display"]),)


# ---------------------------------------------------------------------------
# Problem & Worked-Example Rendering
# ---------------------------------------------------------------------------


def _render_problem_parts(
    task_id: str,
    params: dict[str, Any],
    *,
    is_worked_example: bool = False,
) -> dict[str, Any]:
    sv = params["sub_variant"]

    if task_id == "pfa_sketch_gradient_intercept":
        m_frac: Fraction = params["m_frac"]
        c_val: int = params["c_val"]
        step_x: int = params["target_x"]
        step_y: int = params["target_y"]
        eq_latex: str = params["eq_display"]
        eq_plain: str = params["eq_plain"]
        m_latex = _frac_to_latex(m_frac)
        rise = m_frac.numerator
        run = m_frac.denominator
        y_int_latex = _sa_coord_latex(0, c_val)
        step_latex = _sa_coord_latex(step_x, step_y)
        solution_diagram = copy.deepcopy(
            _build_sketch_gi_diagram_cached(
                m_frac.numerator, m_frac.denominator, c_val, step_x, step_y, eq_plain
            )
        )
        vert_dir = "up" if rise > 0 else "down"
        if is_worked_example:
            prompt_sa = (
                f"Use the Gradient-Intercept Method to sketch ${eq_latex}$ by finding the $y$-intercept "
                "and stepping once to the right by run and rise."
            )
        else:
            prompt_sa = (
                f"Sketch the straight line ${eq_latex}$ on paper using the Gradient-Intercept Method "
                "(axes from $-5$ to $5$). First enter the $y$-intercept and a second point to the right "
                "after one rise-over-run step ($x > 0$)."
            )
        rise_op = f"+ {rise}" if rise >= 0 else f"- {abs(rise)}"
        steps_sa = [
            f"From standard form ${eq_latex}$, read the $y$-intercept: ${y_int_latex}$.",
            f"Read the gradient: $m = {m_latex}$.",
            f"From ${y_int_latex}$, move right ${run}$ unit{'s' if run != 1 else ''} and {vert_dir} ${abs(rise)}$ unit{'s' if abs(rise) != 1 else ''}:",
            f"$x = 0 + {run}$",
            f"$y = {c_val} {rise_op}$",
            f"The second plotted point is ${step_latex}$.",
            f"Join ${y_int_latex}$ and ${step_latex}$ with a straight ruler line and arrowheads.",
            f"Label the $x$- and $y$-axes and write ${eq_latex}$ beside the line.",
        ]
        modelled_steps = [
            WorkedExampleStep(
                step_latex=f"Read the starting $y$-intercept from standard form: ${y_int_latex}$.",
                explanation_short="The constant term $c$ gives the starting point $(0\\ ;\\ c)$ on the vertical $y$-axis.",
                active_highlight_ids=["pt_yint"],
            ),
            WorkedExampleStep(
                step_latex=f"Step right by $\\Delta x = {run}$ and {vert_dir} by $\\Delta y = {abs(rise)}$ from ${y_int_latex}$.",
                explanation_short="Add the run to $x$ and the rise to $y$ to obtain the next point $(x\\ ;\\ y)$.",
                active_highlight_ids=["pt_step"],
            ),
        ]
        sketch_task = SketchTaskSpec(
            anchor_mode="pair",
            grid_hint=SketchBoundsSpec(x_min=-5, x_max=5, y_min=-5, y_max=5, step=1),
            anchors=[
                SketchAnchorSpec(
                    anchor_id="y_intercept",
                    label_sa_latex="Starting $y$-intercept on the $y$-axis ($x = 0$)",
                    rule="exact_coordinate",
                    canonical_x="0",
                    canonical_y=str(c_val),
                    x_fixed="0",
                    error_hint_sa_latex=(
                        "Read the constant term $c$ in $y = mx + c$. Every $y$-intercept has $x = 0$ "
                        "and sits on the vertical $y$-axis as $(0\\ ;\\ c)$."
                    ),
                ),
                SketchAnchorSpec(
                    anchor_id="stepped_point",
                    label_sa_latex="Next point to the right after one rise-over-run step ($x > 0$)",
                    rule="on_line_positive_x",
                    canonical_x=str(step_x),
                    canonical_y=str(step_y),
                    error_hint_sa_latex=(
                        "Start at $(0\\ ;\\ c)$, step right by the run ($\\Delta x > 0$), and move "
                        "up or down by the rise ($\\Delta y$) to land on the line."
                    ),
                ),
            ],
            self_check_items=[
                SketchSelfCheckItem(
                    check_id="y_int_marked",
                    label_sa_latex="The starting point is marked on the vertical $y$-axis at $(0\\ ;\\ c)$.",
                    category="points",
                ),
                SketchSelfCheckItem(
                    check_id="slope_and_second_pt",
                    label_sa_latex=(
                        "The line slopes the right way from left to right and passes cleanly "
                        "through your second point."
                    ),
                    category="orientation",
                ),
                SketchSelfCheckItem(
                    check_id="ruler_axes_eq",
                    label_sa_latex=(
                        "One straight ruler line extends past both points with arrowheads, "
                        "labelled $x$- and $y$-axes, and the equation written next to the line."
                    ),
                    category="line",
                ),
            ],
            server_line_equations=[eq_plain],
            solution_visual_spec=solution_diagram,
        )
        return {
            "prompt_sa": prompt_sa,
            "target_list": [f"(0 ; {c_val})", f"({step_x} ; {step_y})"],
            "steps_sa": steps_sa,
            "modelled_steps": modelled_steps,
            "faded_prompt": r"$\text{Second point}:\ \square$",
            "faded_canonical": f"({step_x} ; {step_y})",
            "faded_input_type": "coordinate",
            "faded_options": None,
            "diagram_spec": solution_diagram if is_worked_example else None,
            "sketch_task": None if is_worked_example else sketch_task,
        }

    # ---- KP 1a / 1b: Read m or (0 ; c) from y = mx + c ----
    if task_id == "pfa_read_m_c_standard_form":
        m_frac: Fraction = params["m_frac"]
        c: int = params["c"]
        eq_latex: str = params["eq_display"]
        m_latex = _frac_to_latex(m_frac)
        m_plain = _frac_to_plain(m_frac)

        if sv == "read_m_from_std":
            prompt_sa = (
                f"The straight line ${eq_latex}$ is written in standard form. "
                "Write down the exact gradient $m$ of this line."
            )
            steps_sa = [
                f"The equation ${eq_latex}$ is already in standard form.",
                f"The coefficient multiplying $x$ is the gradient: $m = {m_latex}$.",
            ]
            y_at_den = c + m_frac.numerator
            c_sub = f"({c})" if c < 0 else str(c)
            modelled_steps = [
                WorkedExampleStep(
                    step_latex=f"Inspect the equation ${eq_latex}$ in standard form.",
                    explanation_short="The equation is already in standard form because $y$ is isolated with coefficient $1$.",
                ),
                WorkedExampleStep(
                    step_latex=f"$m = \\dfrac{{{y_at_den} - {c_sub}}}{{{m_frac.denominator} - 0}}$",
                    explanation_short="The coefficient multiplying $x$ equals the rise over run from $(0\\ ;\\ c)$.",
                ),
            ]
            return {
                "prompt_sa": prompt_sa,
                "target_list": [m_plain],
                "steps_sa": steps_sa,
                "modelled_steps": modelled_steps,
                "faded_prompt": r"$m = \square$",
                "faded_canonical": m_plain,
                "faded_input_type": "numeric",
                "faded_options": None,
                "diagram_spec": None,
            }

        # read_y_int_coord_from_std
        prompt_sa = (
            f"The straight line ${eq_latex}$ is written in standard form. "
            "Write down the coordinates of its $y$-intercept in South African $(x\\ ;\\ y)$ form."
        )
        steps_sa = [
            f"The equation ${eq_latex}$ is already in standard form.",
            f"Read the constant term: $c = {c}$.",
            "Every $y$-intercept lies on the vertical $y$-axis where $x = 0$.",
            f"Write the $y$-intercept in South African coordinate form: $(0\\ ;\\ {c})$.",
        ]
        c_expr = f"+ {c}" if c >= 0 else f"- {abs(c)}"
        modelled_steps = [
            WorkedExampleStep(
                step_latex="Every $y$-intercept lies on the vertical $y$-axis, so set $x = 0$.",
                explanation_short="Always put $x = 0$ as the first coordinate of a $y$-intercept.",
            ),
            WorkedExampleStep(
                step_latex=f"$c = {m_latex}(0) {c_expr}$",
                explanation_short="Evaluate $c$ and write the $y$-intercept in $(0\\ ;\\ c)$ form.",
            ),
        ]
        return {
            "prompt_sa": prompt_sa,
            "target_list": ["0", str(c)],
            "steps_sa": steps_sa,
            "modelled_steps": modelled_steps,
            "faded_prompt": r"$y\text{-intercept}:\ \square$",
            "faded_canonical": format_sa_coord(0, c),
            "faded_input_type": "coordinate",
            "faded_options": None,
            "diagram_spec": None,
        }

    # ---- KP 1c: Classify Gradient Type (positive / negative / zero / undefined) ----
    if task_id == "pfa_classify_gradient_type":
        grad_type: str = params["target_type"]
        m_frac = params["m_frac"]
        c_or_x: int = params["c_or_x"]
        type_to_letter = {
            "positive": "A",
            "negative": "B",
            "zero": "C",
            "undefined": "D",
        }
        correct_letter = type_to_letter[grad_type]
        diagram_spec = copy.deepcopy(
            _build_single_line_classify_diagram_cached(
                grad_type,
                m_frac.numerator if m_frac is not None else None,
                m_frac.denominator if m_frac is not None else None,
                c_or_x,
            )
        )
        if is_worked_example:
            if grad_type == "undefined":
                prompt_sa = (
                    f"Inspect the straight-line graph passing through $({c_or_x}\\ ;\\ 0)$ below "
                    "and categorise its gradient $m$ as positive, negative, zero, or undefined."
                )
            else:
                prompt_sa = (
                    f"Inspect the straight-line graph passing through $(0\\ ;\\ {c_or_x})$ below "
                    "from left to right and categorise its gradient $m$ as positive, negative, zero, or undefined."
                )
        else:
            prompt_sa = (
                "Analyse the straight-line graph on the Cartesian plane below. "
                "Is the gradient $m$ of this line positive, negative, zero, or undefined?"
            )
        desc_map = {
            "positive": "As you trace the line from left to right, the $y$-values increase (the line rises upward).",
            "negative": "As you trace the line from left to right, the $y$-values decrease (the line falls downward).",
            "zero": "The line is completely horizontal, so the vertical change is $\\Delta y = 0$.",
            "undefined": "The line is completely vertical, so the horizontal change is $\\Delta x = 0$.",
        }
        step2_map = {
            "positive": "A rising line from left to right has $\\Delta y > 0$ when $\\Delta x > 0$.",
            "negative": "A falling line from left to right has $\\Delta y < 0$ when $\\Delta x > 0$.",
            "zero": "Dividing zero vertical rise by any non-zero run gives $m = 0$.",
            "undefined": "Division by $\\Delta x = 0$ is not possible in mathematics.",
        }
        steps_sa = [
            desc_map[grad_type],
            f"Therefore, the gradient of this straight line is {grad_type}.",
        ]
        modelled_steps = [
            WorkedExampleStep(
                step_latex=desc_map[grad_type],
                explanation_short="Always trace straight lines from left to right to classify the gradient type.",
                active_highlight_ids=["line_main"],
            ),
            WorkedExampleStep(
                step_latex=step2_map[grad_type],
                explanation_short="Match this rise-over-run behaviour to the correct gradient category.",
                active_highlight_ids=["line_main"],
            ),
        ]
        faded_options = [
            MultipleChoiceOption(option_id="A", label_sa_latex="Positive"),
            MultipleChoiceOption(option_id="B", label_sa_latex="Negative"),
            MultipleChoiceOption(option_id="C", label_sa_latex="Zero"),
            MultipleChoiceOption(option_id="D", label_sa_latex="Undefined"),
        ]
        return {
            "prompt_sa": prompt_sa,
            "target_list": [correct_letter],
            "steps_sa": steps_sa,
            "modelled_steps": modelled_steps,
            "faded_prompt": r"$\text{Gradient type}:\ \square$",
            "faded_canonical": correct_letter,
            "faded_input_type": "mcq",
            "faded_options": faded_options,
            "diagram_spec": diagram_spec,
        }

    # ---- KP 2: Calculate Gradient From Graph or Two Points ----
    if task_id == "pfa_calc_gradient":
        x1, y1, x2, y2 = params["x1"], params["y1"], params["x2"], params["y2"]
        m_frac = params["m_frac"]
        dx = x2 - x1
        dy = y2 - y1
        m_plain = _frac_to_plain(m_frac)
        m_latex = _frac_to_latex(m_frac)
        a_coord = _sa_coord_latex(x1, y1)
        b_coord = _sa_coord_latex(x2, y2)

        y1_sub = f"({y1})" if y1 < 0 else str(y1)
        x1_sub = f"({x1})" if x1 < 0 else str(x1)

        diagram_spec = None
        if sv == "gradient_from_graph_triangle":
            diagram_spec = copy.deepcopy(
                _build_gradient_triangle_diagram_cached(
                    x1, y1, x2, y2, show_delta_labels=False, prefix_a="A", prefix_b="B"
                )
            )
            prompt_sa = (
                f"The Cartesian plane below shows a straight line passing through $A{a_coord}$ and $B{b_coord}$. "
                "Calculate the exact gradient $m$ of the line. Give your answer as an integer or simplified fraction (for example, $-2/3$)."
            )
        else:
            prompt_sa = (
                f"Calculate the exact gradient $m$ of the straight line passing through $A{a_coord}$ and $B{b_coord}$. "
                "Give your answer as an integer or simplified fraction (for example, $-2/3$)."
            )

        steps_sa = [
            f"Identify the first point: $(x_1\\ ;\\ y_1) = {a_coord}$.",
            f"Identify the second point: $(x_2\\ ;\\ y_2) = {b_coord}$.",
            "$m = \\dfrac{y_2 - y_1}{x_2 - x_1}$",
            f"$m = \\dfrac{{{y2} - {y1_sub}}}{{{x2} - {x1_sub}}}$",
            f"$m = \\dfrac{{{dy}}}{{{dx}}}$",
            f"$m = {m_latex}$",
        ]
        modelled_steps = [
            WorkedExampleStep(
                step_latex=f"Identify $A{a_coord}$ and $B{b_coord}$ and apply $m = \\dfrac{{y_2 - y_1}}{{x_2 - x_1}}$.",
                explanation_short="Put vertical rise ($y_2 - y_1$) in the numerator and horizontal run ($x_2 - x_1$) in the denominator.",
                active_highlight_ids=["pt_a", "pt_b", "tri_main"] if diagram_spec else None,
            ),
            WorkedExampleStep(
                step_latex=f"$m = \\dfrac{{{y2} - {y1_sub}}}{{{x2} - {x1_sub}}}$",
                explanation_short="Evaluate the numerator and denominator, then simplify to an integer or simplest fraction.",
                active_highlight_ids=["tri_main"] if diagram_spec else None,
            ),
        ]
        return {
            "prompt_sa": prompt_sa,
            "target_list": [m_plain],
            "steps_sa": steps_sa,
            "modelled_steps": modelled_steps,
            "faded_prompt": r"$m = \square$",
            "faded_canonical": m_plain,
            "faded_input_type": "numeric",
            "faded_options": None,
            "diagram_spec": diagram_spec,
        }

    # ---- KP 3: Rewrite Equation Not Yet in Standard Form Into y = mx + c ----
    if task_id == "pfa_rewrite_standard_form":
        a_y: int = params["a_y"]
        m_num: int = params["m_num"]
        c_val: int = params["c_val"]
        m_frac = params["m_frac"]
        eq_raw: str = params["eq_display"]
        std_latex: str = params["std_latex"]
        rhs_c = a_y * c_val
        mx_iso = "x" if m_num == 1 else ("-x" if m_num == -1 else f"{m_num}x")
        c_iso = f"+ {rhs_c}" if rhs_c > 0 else f"- {abs(rhs_c)}"
        iso_eq = f"{a_y}y = {mx_iso} {c_iso}" if a_y > 1 else std_latex
        m_latex = _frac_to_latex(m_frac)
        m_plain = _frac_to_plain(m_frac)

        if sv == "rewrite_find_m":
            prompt_sa = (
                f"The linear equation ${eq_raw}$ is not yet in standard form. "
                "Rewrite it into standard form and determine the exact gradient $m$."
            )
            steps_sa = [
                f"Isolate the $y$-term on the left-hand side: ${iso_eq}$.",
                f"Divide every term by ${a_y}$ to write in standard form: ${std_latex}$." if a_y > 1 else f"The equation in standard form is ${std_latex}$.",
                f"Read the coefficient of $x$: $m = {m_latex}$.",
            ]
            if a_y > 1 and math.gcd(abs(m_num), a_y) > 1:
                m_step_expr = f"$m = \\dfrac{{{m_num}}}{{{a_y}}}$"
            elif a_y > 1:
                m_step_expr = f"${a_y}m = {m_num}$"
            else:
                m_step_expr = f"$m = 0 + {m_num}$" if m_num >= 0 else f"$m = 0 - {abs(m_num)}$"
            modelled_steps = [
                WorkedExampleStep(
                    step_latex=f"${iso_eq}$",
                    explanation_short="Isolate the $y$-term on the left-hand side by applying inverse operations.",
                ),
                WorkedExampleStep(
                    step_latex=m_step_expr,
                    explanation_short=f"Divide the coefficient of $x$ by ${a_y}$ to simplify the gradient $m$." if a_y > 1 else "Simplify to read the coefficient of $x$ for the gradient $m$.",
                ),
            ]
            return {
                "prompt_sa": prompt_sa,
                "target_list": [m_plain],
                "steps_sa": steps_sa,
                "modelled_steps": modelled_steps,
                "faded_prompt": r"$m = \square$",
                "faded_canonical": m_plain,
                "faded_input_type": "numeric",
                "faded_options": None,
                "diagram_spec": None,
            }

        if sv == "rewrite_find_c":
            prompt_sa = (
                f"The linear equation ${eq_raw}$ is not yet in standard form. "
                "Rewrite it into standard form and determine the $y$-intercept value $c$."
            )
            steps_sa = [
                f"Isolate the $y$-term on the left-hand side: ${iso_eq}$.",
                f"Divide every term by ${a_y}$ to write in standard form: ${std_latex}$." if a_y > 1 else f"The equation in standard form is ${std_latex}$.",
                f"Read the constant term: $c = {c_val}$.",
            ]
            c_step_expr = f"$c = \\dfrac{{{rhs_c}}}{{{a_y}}}$" if a_y > 1 else (f"$c = 0 + {c_val}$" if c_val >= 0 else f"$c = 0 - {abs(c_val)}$")
            modelled_steps = [
                WorkedExampleStep(
                    step_latex=f"${iso_eq}$",
                    explanation_short="Move the $x$-term and constant term to the right-hand side first.",
                ),
                WorkedExampleStep(
                    step_latex=c_step_expr,
                    explanation_short=f"Divide the constant term by ${a_y}$ to simplify the $y$-intercept $c$." if a_y > 1 else "Simplify to read the constant term $c$.",
                ),
            ]
            return {
                "prompt_sa": prompt_sa,
                "target_list": [str(c_val)],
                "steps_sa": steps_sa,
                "modelled_steps": modelled_steps,
                "faded_prompt": r"$c = \square$",
                "faded_canonical": str(c_val),
                "faded_input_type": "numeric",
                "faded_options": None,
                "diagram_spec": None,
            }

        # rewrite_full_std_eq
        std_plain: str = params["std_plain"]
        prompt_sa = (
            f"Rewrite the equation ${eq_raw}$ into standard form. "
            "Write your complete equation starting with $y =$."
        )
        steps_sa = [
            f"Isolate the $y$-term on the left-hand side: ${iso_eq}$.",
            f"Divide every term by ${a_y}$ so $y$ has coefficient $1$:" if a_y > 1 else "Write the terms in $mx + c$ order:",
            f"${std_latex}$",
        ]
        step2_full = f"$y = \\dfrac{{{mx_iso} {c_iso}}}{{{a_y}}}$" if a_y > 1 else f"${eq_raw}$"
        modelled_steps = [
            WorkedExampleStep(
                step_latex=f"Start with the equation ${eq_raw}$ (not yet in standard form).",
                explanation_short="Identify which terms need to move to the right-hand side to isolate $y$.",
            ),
            WorkedExampleStep(
                step_latex=step2_full,
                explanation_short=f"Divide every term by ${a_y}$ to simplify into $y = mx + c$." if a_y > 1 else "Move the $x$-term and any constant term across the equals sign (flipping signs) to isolate $y$.",
            ),
        ]
        return {
            "prompt_sa": prompt_sa,
            "target_list": [std_plain],
            "steps_sa": steps_sa,
            "modelled_steps": modelled_steps,
            "faded_prompt": r"$\text{Standard form}:\ \square$",
            "faded_canonical": std_plain,
            "faded_input_type": "equation",
            "faded_options": None,
            "diagram_spec": None,
        }

    # ---- KP 4a / 4b: Gradient-Intercept Method — Step From (0 ; c) ----
    if task_id == "pfa_grad_int_step_point":
        m_frac = params["m_frac"]
        c_val = params["c_val"]
        nx = params["target_x"]
        ny = params["target_y"]
        eq_display = params["eq_display"]
        std_latex = params["std_latex"]
        rise = m_frac.numerator
        run = m_frac.denominator
        rise_dir = "up" if rise > 0 else "down"
        rise_op = f"+ {rise}" if rise > 0 else f"- {abs(rise)}"

        # Spoiler-free worked-example diagram: show ONLY the starting y-intercept (0 ; c)
        diagram_spec = None
        if is_worked_example:
            diagram_spec = copy.deepcopy(_build_start_y_intercept_diagram_cached(c_val))

        if sv == "step_from_y_int_std":
            prompt_sa = (
                f"To sketch ${eq_display}$ using the Gradient-Intercept Method, start at the $y$-intercept $(0\\ ;\\ {c_val})$ "
                f"and step once to the right by run $\\Delta x = {run}$ and vertically by rise $\\Delta y = {rise}$. "
                "Write down the coordinates of the next plotted point in South African $(x\\ ;\\ y)$ form."
            )
            steps_sa = [
                f"Start at the $y$-intercept $(0\\ ;\\ {c_val})$.",
                f"Add the horizontal run of ${run}$: $x = 0 + {run}$",
                f"$x = {nx}$",
                f"Apply the vertical rise (${abs(rise)}$ units {rise_dir}): $y = {c_val} {rise_op}$",
                f"$y = {ny}$",
                f"Write the next plotted point in South African form: ${_sa_coord_latex(nx, ny)}$.",
            ]
            modelled_steps = [
                WorkedExampleStep(
                    step_latex=f"Start at $(0\\ ;\\ {c_val})$ and step right by ${run}$ units to reach $x = {nx}$.",
                    explanation_short="The denominator of $m = \\dfrac{\\Delta y}{\\Delta x}$ gives the horizontal run to the right.",
                    active_highlight_ids=["pt_yint"] if diagram_spec else None,
                ),
                WorkedExampleStep(
                    step_latex=f"$y = {c_val} {rise_op}$",
                    explanation_short=f"Apply the vertical rise ($\\Delta y = {rise}$, moving {rise_dir}), then write the full coordinate $(x\\ ;\\ y)$.",
                    active_highlight_ids=["pt_yint"] if diagram_spec else None,
                ),
            ]
        else:
            prompt_sa = (
                f"Rewrite ${eq_display}$ into standard form ($y = mx + c$), then use the Gradient-Intercept Method: "
                f"start at the $y$-intercept $(0\\ ;\\ c)$ and step once to the right by $\\Delta x = {run}$ using $m = \\dfrac{{\\Delta y}}{{\\Delta x}}$. "
                "Write down the coordinates of the next plotted point in South African $(x\\ ;\\ y)$ form."
            )
            steps_sa = [
                f"Start with ${eq_display}$ and isolate $y$ to write it in standard form:",
                f"${std_latex}$",
                f"Identify the $y$-intercept $(0\\ ;\\ {c_val})$ and gradient $m = \\dfrac{{{rise}}}{{{run}}}$.",
                f"Step right by ${run}$ units to get $x = {nx}$.",
                f"Step vertically by ${rise}$ units: $y = {c_val} {rise_op}$",
                f"$y = {ny}$",
                f"The next plotted point is ${_sa_coord_latex(nx, ny)}$.",
            ]
            modelled_steps = [
                WorkedExampleStep(
                    step_latex=f"${std_latex}$",
                    explanation_short="Rewrite into standard form $y = mx + c$ first to read $(0\\ ;\\ c)$ and $m = \\dfrac{\\Delta y}{\\Delta x}$.",
                    active_highlight_ids=["pt_yint"] if diagram_spec else None,
                ),
                WorkedExampleStep(
                    step_latex=f"$y = {c_val} {rise_op}$",
                    explanation_short=f"From $(0\\ ;\\ {c_val})$, step right by $\\Delta x = {run}$ ($x = {nx}$) and apply vertical rise $\\Delta y = {rise}$ to get $(x\\ ;\\ y)$.",
                    active_highlight_ids=["pt_yint"] if diagram_spec else None,
                ),
            ]

        return {
            "prompt_sa": prompt_sa,
            "target_list": [str(nx), str(ny)],
            "steps_sa": steps_sa,
            "modelled_steps": modelled_steps,
            "faded_prompt": r"$\text{Next point}:\ \square$",
            "faded_canonical": format_sa_coord(nx, ny),
            "faded_input_type": "coordinate",
            "faded_options": None,
            "diagram_spec": diagram_spec,
        }

    # ---- KP 4c: Match Equation to Plotted Straight Line (A, B, C) ----
    lines_mc: list[tuple[Fraction, int]] = params["lines_mc"]
    letters: list[str] = params["letters"]
    t_letter: str = params["target_letter"]
    tm: Fraction = params["target_m"]
    tc: int = params["target_c"]
    eq_display = params["eq_display"]

    color_roles = ["primary", "secondary", "accent"]
    lines_tuple = tuple(
        (f"line_{letters[i].lower()}", lines_mc[i][0].numerator, lines_mc[i][0].denominator, lines_mc[i][1], letters[i], color_roles[i])
        for i in range(3)
    )
    diagram_spec = copy.deepcopy(
        _build_three_lines_diagram_cached(
            lines_tuple,
            "Cartesian plane showing three labelled straight lines A, B, and C.",
        )
    )
    if is_worked_example:
        prompt_sa = (
            f"Use the Gradient-Intercept Method to identify which plotted straight line ($A$, $B$, or $C$) "
            f"on the Cartesian plane below represents ${eq_display}$."
        )
    else:
        prompt_sa = (
            f"Which labelled straight line ($A$, $B$, or $C$) on the Cartesian plane below matches the equation ${eq_display}$?"
        )
    dir_word = "rises from left to right (positive gradient)" if tm > 0 else "falls from left to right (negative gradient)"
    steps_sa = [
        f"From ${eq_display}$, the $y$-intercept is $(0\\ ;\\ {tc})$.",
        f"The gradient is $m = {_frac_to_latex(tm)}$, so the line {dir_word}.",
        f"Only Line ${t_letter}$ cuts the $y$-axis at $(0\\ ;\\ {tc})$ with this gradient.",
    ]
    modelled_steps = [
        WorkedExampleStep(
            step_latex=f"From the coefficient of $x$, the gradient is $m = {_frac_to_latex(tm)}$ ({dir_word}).",
            explanation_short="The sign of $m$ immediately eliminates lines sloping in the opposite direction.",
        ),
        WorkedExampleStep(
            step_latex=f"Read the $y$-intercept: $(0\\ ;\\ {tc})$ on the vertical $y$-axis.",
            explanation_short="Identify which plotted line cuts the $y$-axis at $(0\\ ;\\ c)$ with the matching slope.",
        ),
    ]
    faded_options = [
        MultipleChoiceOption(option_id="A", label_sa_latex="Line $A$"),
        MultipleChoiceOption(option_id="B", label_sa_latex="Line $B$"),
        MultipleChoiceOption(option_id="C", label_sa_latex="Line $C$"),
        MultipleChoiceOption(option_id="D", label_sa_latex="None of the lines"),
    ]
    return {
        "prompt_sa": prompt_sa,
        "target_list": [t_letter],
        "steps_sa": steps_sa,
        "modelled_steps": modelled_steps,
        "faded_prompt": r"$\text{Matching line}:\ \square$",
        "faded_canonical": t_letter,
        "faded_input_type": "mcq",
        "faded_options": faded_options,
        "diagram_spec": diagram_spec,
    }


def _build_worked_example(kp_level: int, we_rendered: dict[str, Any]) -> InteractiveWorkedExample:
    return InteractiveWorkedExample(
        rule_summary_sa_latex=_RULE_SUMMARY_BY_KP[kp_level],
        example_prompt_sa_latex=we_rendered["prompt_sa"],
        modelled_steps=we_rendered["modelled_steps"],
        faded_step_prompt_latex=we_rendered["faded_prompt"],
        faded_step_canonical_answer=we_rendered["faded_canonical"],
        faded_step_input_type=we_rendered.get("faded_input_type"),
        faded_step_options=we_rendered.get("faded_options"),
        diagram_spec=we_rendered["diagram_spec"],
    )


# ---------------------------------------------------------------------------
# Distractors, Misconceptions & Spoiler-Free Socratic Steps
# ---------------------------------------------------------------------------


def _build_distractors_and_misconceptions(
    task_id: str,
    params: dict[str, Any],
    rng: random.Random,
) -> tuple[list[Any], str, dict[str, str], list[SocraticStepServerOnly]]:
    sv = params["sub_variant"]
    misconceptions: dict[str, str] = {}

    # 0. Option B Sketching: Gradient-Intercept Method
    if task_id == "pfa_sketch_gradient_intercept":
        c_val = int(params["c_val"])
        step_x = int(params["target_x"])
        step_y = int(params["target_y"])
        correct_lbl = f"{_sa_coord_latex(0, c_val)}\\text{{ and }}{_sa_coord_latex(step_x, step_y)}"
        distractors = [
            f"{_sa_coord_latex(c_val, 0)}\\text{{ and }}{_sa_coord_latex(step_y, step_x)}",
            f"{_sa_coord_latex(0, -c_val)}\\text{{ and }}{_sa_coord_latex(step_x, step_y)}",
            f"{_sa_coord_latex(0, c_val)}\\text{{ and }}{_sa_coord_latex(step_x, step_y + 1)}",
            f"{_sa_coord_latex(0, c_val)}\\text{{ and }}{_sa_coord_latex(step_x + 1, step_y)}",
        ]
        mc_options, correct_opt = build_mc_options(correct_lbl, distractors, rng, wrap_math=True)
        misconceptions[f"({c_val} ; 0) | ({step_y} ; {step_x})"] = (
            "Check coordinate order: write the horizontal $x$-value first and vertical $y$-value second in $(x\\ ;\\ y)$ form."
        )
        misconceptions[f"(0 ; {-c_val}) | ({step_x} ; {step_y})"] = (
            "Check the sign of the $y$-intercept constant $c$ carefully."
        )
        socratic_steps = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex=(
                    "Start with the constant term $c$ in $y = mx + c$ to write the $y$-intercept $(0\\ ;\\ c)$."
                ),
                expected_sub_answer_exprs=[f"(0 ; {c_val})", f"({step_x} ; {step_y})"],
                expected_arity=2,
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex=(
                    "From $(0\\ ;\\ c)$, step right by the run ($\\Delta x > 0$) and vertically by the rise ($\\Delta y$) to find your second point."
                ),
                expected_sub_answer_exprs=[f"(0 ; {c_val})", f"({step_x} ; {step_y})"],
                expected_arity=2,
            ),
        ]
        return mc_options, correct_opt, misconceptions, socratic_steps

    # 1. Single-select MCQ: Classify Gradient Type
    if task_id == "pfa_classify_gradient_type":
        target_type: str = params["target_type"]
        choices = [
            ("A", "positive", "Positive"),
            ("B", "negative", "Negative"),
            ("C", "zero", "Zero"),
            ("D", "undefined", "Undefined"),
        ]
        mc_options = [
            MultipleChoiceOption(option_id=oid, label_sa_latex=lbl)
            for oid, _key, lbl in choices
        ]
        correct_letter = next(oid for oid, key, _lbl in choices if key == target_type)
        for oid, _key, _lbl in choices:
            if oid != correct_letter:
                misconceptions[oid] = (
                    "Trace the line from left to right: rising is positive, falling is negative, "
                    "horizontal is zero, and vertical is undefined."
                )
        socratic_steps = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex=(
                    "Place your finger on the left side of the line and trace it toward the right. "
                    "Does it rise, fall, stay completely flat, or go straight up and down?"
                ),
                expected_sub_answer_exprs=[correct_letter],
                expected_arity=1,
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex=(
                    "Remember: horizontal lines have gradient zero ($\\Delta y = 0$), while vertical lines have an undefined gradient ($\\Delta x = 0$)."
                ),
                expected_sub_answer_exprs=[correct_letter],
                expected_arity=1,
            ),
        ]
        return mc_options, correct_letter, misconceptions, socratic_steps

    # 2. Single-select MCQ: Match Equation to Plotted Line A/B/C
    if task_id == "pfa_match_eq_to_line":
        t_letter: str = params["target_letter"]
        mc_options = [
            MultipleChoiceOption(option_id="A", label_sa_latex="Line $A$"),
            MultipleChoiceOption(option_id="B", label_sa_latex="Line $B$"),
            MultipleChoiceOption(option_id="C", label_sa_latex="Line $C$"),
            MultipleChoiceOption(option_id="D", label_sa_latex="None of the lines"),
        ]
        for opt_id in ("A", "B", "C", "D"):
            if opt_id != t_letter:
                misconceptions[opt_id] = (
                    "Check both the $y$-intercept $(0\\ ;\\ c)$ on the vertical axis and whether the gradient $m$ rises (positive) or falls (negative) from left to right."
                )
        socratic_steps = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex=(
                    "Read the constant term $c$ from $y = mx + c$ to see where the matching line must cross the vertical $y$-axis."
                ),
                expected_sub_answer_exprs=[t_letter],
                expected_arity=1,
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex=(
                    "Now check the sign of the gradient $m$: positive rises from left to right, negative falls from left to right."
                ),
                expected_sub_answer_exprs=[t_letter],
                expected_arity=1,
            ),
        ]
        return mc_options, t_letter, misconceptions, socratic_steps

    # 3. Coordinate-pair tasks (arity 2): KP 1b (0 ; c) and KP 4a/4b (next stepped point)
    if sv in {"read_y_int_coord_from_std", "step_from_y_int_std", "step_from_y_int_rearranged"}:
        tx = int(params["target_x"])
        ty = int(params["target_y"])
        correct_lbl = _sa_coord_latex(tx, ty)
        distractor_pairs = [
            (ty, tx),
            (-tx, ty),
            (tx, -ty),
            (tx + 1, ty),
            (tx, ty + 1),
            (tx, ty - 1),
            (1, 0),
            (0, 1),
        ]
        mc_options, correct_opt = build_mc_options(
            correct_lbl,
            [_sa_coord_latex(px, py) for px, py in distractor_pairs],
            rng,
            wrap_math=True,
        )
        if tx != ty:
            swapped_msg = (
                "Check the order of your coordinates: always write the horizontal $x$-value first "
                "and the vertical $y$-value second in $(x\\ ;\\ y)$ form."
            )
            misconceptions[f"{ty};{tx}"] = swapped_msg
            misconceptions[f"({ty} ; {tx})"] = swapped_msg
        if ty != 0:
            misconceptions[f"{tx};{-ty}"] = (
                "Check the sign of your vertical $y$-coordinate carefully."
            )

        if sv == "read_y_int_coord_from_std":
            hint1 = (
                "In standard form $y = mx + c$, the constant term $c$ gives the $y$-intercept, and every point on the $y$-axis has $x = 0$."
            )
            hint2 = (
                "Write the $y$-intercept with $x = 0$ first and $c$ second in South African $(0\\ ;\\ c)$ form."
            )
        elif sv == "step_from_y_int_std":
            hint1 = (
                "Start at the $y$-intercept $(0\\ ;\\ c)$. Add the run ($\\Delta x$) to $x = 0$ and add the rise ($\\Delta y$) to $y = c$."
            )
            hint2 = (
                "Write your new horizontal $x$-value first and vertical $y$-value second in South African $(x\\ ;\\ y)$ form."
            )
        else:
            hint1 = (
                "Rewrite the equation into standard form $y = mx + c$ first by isolating $y$, then identify $(0\\ ;\\ c)$ and $m = \\dfrac{\\Delta y}{\\Delta x}$."
            )
            hint2 = (
                "From $(0\\ ;\\ c)$, step right by $\\Delta x$ and vertically by $\\Delta y$, then write $(x\\ ;\\ y)$ with a semicolon."
            )

        socratic_steps = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex=hint1,
                expected_sub_answer_exprs=[str(tx), str(ty)],
                expected_arity=2,
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex=hint2,
                expected_sub_answer_exprs=[str(tx), str(ty)],
                expected_arity=2,
            ),
        ]
        return mc_options, correct_opt, misconceptions, socratic_steps

    # 4. Full equation answer: KP 3c (y = mx + c)
    if sv == "rewrite_full_std_eq":
        m_frac: Fraction = params["m_frac"]
        c_val: int = params["c_val"]
        std_plain: str = params["std_plain"]
        std_latex: str = params["std_latex"]
        distractor_eqs = [
            _format_std_eq_latex(-m_frac, c_val),
            _format_std_eq_latex(m_frac, -c_val),
            _format_std_eq_latex(Fraction(params["m_num"], 1), c_val * params["a_y"]),
            _format_std_eq_latex(m_frac, c_val + 1),
            _format_std_eq_latex(m_frac + 1, c_val),
        ]
        mc_options, correct_opt = build_mc_options(
            std_latex,
            distractor_eqs,
            rng,
            wrap_math=True,
        )
        misconceptions[_format_std_eq_plain(-m_frac, c_val)] = (
            "Check the sign of the $x$-term when moving it across the equals sign."
        )
        misconceptions[_format_std_eq_plain(m_frac, -c_val)] = (
            "Check the sign of the constant term $c$ when isolating $y$."
        )
        socratic_steps = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex=(
                    "Isolate the $y$-term on the left-hand side first, flipping signs cleanly when moving terms across $=$."
                ),
                expected_sub_answer_exprs=[std_plain],
                expected_arity=1,
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex=(
                    "Divide every term on the right-hand side by the coefficient of $y$ and write your final answer starting with $y =$."
                ),
                expected_sub_answer_exprs=[std_plain],
                expected_arity=1,
            ),
        ]
        return mc_options, correct_opt, misconceptions, socratic_steps

    # 5. Single numeric / exact-fraction answer: KP 1a (read m), KP 2 (calc m), KP 3a/3b (rewrite find m / c)
    ans_plain: str = params["ans_display"]
    if sv in {"read_m_from_std", "gradient_from_graph_triangle", "gradient_from_two_points", "rewrite_find_m"}:
        m_frac = params["m_frac"]
        ans_latex = _frac_to_latex(m_frac)
        raw_fracs: list[Fraction] = [-m_frac, m_frac + 1, m_frac - 1]
        if m_frac != 0:
            raw_fracs.append(Fraction(m_frac.denominator, m_frac.numerator))
        if "c" in params:
            raw_fracs.append(Fraction(params["c"], 1))
        if "c_val" in params:
            raw_fracs.append(Fraction(params["c_val"], 1))
        if "m_num" in params:
            raw_fracs.append(Fraction(params["m_num"], 1))
        distractor_strs = [_frac_to_latex(f) for f in raw_fracs]
        if m_frac != 0:
            misconceptions[_frac_to_plain(-m_frac)] = (
                "Check the sign of your gradient carefully (watch negative signs when subtracting or moving terms across $=$)."
            )
            inv_f = Fraction(m_frac.denominator, m_frac.numerator)
            if inv_f != m_frac:
                misconceptions[_frac_to_plain(inv_f)] = (
                    "Check the order of rise and run: gradient is $\\dfrac{\\Delta y}{\\Delta x}$, not $\\dfrac{\\Delta x}{\\Delta y}$."
                )
        if sv == "read_m_from_std":
            hint1 = "Compare the equation directly with standard form $y = mx + c$. Which number multiplies $x$?"
            hint2 = "Remember to keep the sign in front of the $x$-term (and $x$ has coefficient $1$, $-x$ has coefficient $-1$)."
        elif sv in {"gradient_from_graph_triangle", "gradient_from_two_points"}:
            hint1 = "Use the gradient formula $m = \\dfrac{y_2 - y_1}{x_2 - x_1}$, putting vertical change $\\Delta y$ in the numerator and horizontal change $\\Delta x$ in the denominator."
            hint2 = "Watch subtracting negative numbers carefully, then simplify your fraction to lowest terms."
        else:
            hint1 = "First isolate the $y$-term on the left-hand side, then divide every term by the coefficient of $y$ to get $y = mx + c$."
            hint2 = "Once the equation is in standard form $y = mx + c$, read the coefficient of $x$ for the gradient $m$."
    else:  # rewrite_find_c
        c_val = params["c_val"]
        ans_latex = str(c_val)
        raw_ints = [-c_val, c_val * params["a_y"], c_val + 1, c_val - 1, c_val + 2]
        distractor_strs = [str(v) for v in raw_ints]
        if c_val != 0:
            misconceptions[str(-c_val)] = (
                "Check the sign of the constant term when moving terms across the equals sign."
            )
        if params["a_y"] > 1:
            misconceptions[str(c_val * params["a_y"])] = (
                "Remember to divide the constant term by the coefficient of $y$ when rewriting into $y = mx + c$."
            )
        hint1 = "First isolate the $y$-term on the left-hand side, then divide every term by the coefficient of $y$ to reach $y = mx + c$."
        hint2 = "Once in standard form $y = mx + c$, read the constant term $c$ (including its sign)."

    mc_options, correct_opt = build_mc_options(
        ans_latex,
        distractor_strs,
        rng,
        wrap_math=True,
    )
    socratic_steps = [
        SocraticStepServerOnly(
            step_index=0,
            hint_sa_latex=hint1,
            expected_sub_answer_exprs=[ans_plain],
            expected_arity=1,
        ),
        SocraticStepServerOnly(
            step_index=1,
            hint_sa_latex=hint2,
            expected_sub_answer_exprs=[ans_plain],
            expected_arity=1,
        ),
    ]
    return mc_options, correct_opt, misconceptions, socratic_steps


def _sample_distinct_worked_example_params(
    task_id: str,
    sub_variant: str,
    kp_level: int,
    seed: int | None,
    *,
    active_params: dict[str, Any],
    active_target: tuple[str, ...],
) -> dict[str, Any]:
    for retry in range(40):
        cand_seed = (seed + 7 + retry * 3) if seed is not None else None
        cand_rng = make_rng(NODE_ID, kp_level, seed, salt=701 + retry)
        cand_params = _sample_params(task_id, sub_variant, cand_seed, cand_rng)
        if (
            cand_params != active_params
            and _target_key_from_params(task_id, cand_params) != active_target
        ):
            return cand_params
    return _sample_params(task_id, sub_variant, None, make_rng(NODE_ID, kp_level, seed, salt=999))


@register_node_generator(NODE_ID)
class StandardFormGradientMethodGenerator(QuestionGenerator):
    """Atomic micro-generator for gr9_pfa_015: Standard Form (y = mx + c), Gradient, and the Gradient-Intercept Method."""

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
            active_target=_target_key_from_params(task_id, params),
        )
        we_rendered = _render_problem_parts(task_id, we_params, is_worked_example=True)
        worked_example = _build_worked_example(kp_level, we_rendered)

        mc_options, correct_opt, misconceptions, socratic_steps = _build_distractors_and_misconceptions(
            task_id, params, rng
        )

        for c_str in rendered["target_list"]:
            misconceptions.pop(c_str, None)

        if len(rendered["target_list"]) == 2:
            tx_f = int(params["target_x"])
            ty_f = int(params["target_y"])
            for cand_k in (f"{tx_f + 1};{ty_f}", f"{tx_f};{ty_f + 1}", f"{tx_f - 1};{ty_f}"):
                if len(misconceptions) >= 2:
                    break
                if cand_k not in misconceptions:
                    misconceptions[cand_k] = (
                        "Check both the horizontal $x$-value (first) and vertical $y$-value (second) carefully."
                    )
        elif sub_variant not in {"classify_gradient_type", "match_eq_to_line", "rewrite_full_std_eq"}:
            for alt_key in ("0", "1", "-1", "2"):
                if len(misconceptions) >= 2:
                    break
                if alt_key not in rendered["target_list"] and alt_key not in misconceptions:
                    misconceptions[alt_key] = (
                        "Double-check your sign and arithmetic step by step with one equals sign per line."
                    )

        seed_params_safe: dict[str, Any] = {
            "ans_float": params.get("ans_float"),
            "inv_float": params.get("inv_float"),
            "target_x": float(params["target_x"]) if params.get("target_x") is not None else None,
            "target_y": float(params["target_y"]) if params.get("target_y") is not None else None,
        }
        for k, v in params.items():
            if k in seed_params_safe:
                continue
            if isinstance(v, Fraction):
                seed_params_safe[k] = _frac_to_plain(v)
            elif isinstance(v, list) and v and isinstance(v[0], tuple) and isinstance(v[0][0], Fraction):
                seed_params_safe[k] = [(_frac_to_plain(a), b) for a, b in v]
            else:
                seed_params_safe[k] = v

        sketch_task_obj = rendered.get("sketch_task")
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
            response_type="sketch_with_self_check" if sketch_task_obj is not None else None,
            sketch_task=sketch_task_obj,
        )
