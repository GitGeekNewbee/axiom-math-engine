"""Standalone micro-generator for gr9_pfa_014: The Cartesian Plane, Plotting Points, and the Table Method.

Wave 6 Entry Bridge Node using the Stage 0 deterministic Cartesian Plane Renderer
(``kind: "cartesian"`` v1.0) across a 4-KP Grade 9 CAPS mastery progression:
  - KP 1: Axes, origin, Quadrants I–IV, and reading coordinates (x ; y) from a Cartesian plane
  - KP 2: Plotting points and identifying quadrants / axes (Quadrant I–IV, x-axis, y-axis, origin)
          or matching an ordered pair (x ; y) to a labelled plotted point (A, B, C, D)
  - KP 3: The Table Method for integer linear equations (equations with y isolated and
          rearranged equations such as y - 3x = -2), finding missing y-values or ordered pairs (x ; y)
  - KP 4: The Table Method for fractional gradients using multiples of the denominator
          (e.g. y = (1/2)x + 2, y = (1/3)x + 1, y = (x - 4)/2) and matching a completed table
          to the correct plotted straight line (A, B, C) on a validated Cartesian diagram
"""

from __future__ import annotations

import copy
import random
from decimal import Decimal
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
    format_sa_linear_equation,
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

NODE_ID = "gr9_pfa_014"

_RULE_SUMMARY_BY_KP: dict[int, str] = {
    1: (
        "**Axes, Origin, Quadrants I–IV, and Reading Coordinates $(x\\ ;\\ y)$:**\n"
        "1. Always start at the origin $O(0\\ ;\\ 0)$ and move **horizontally ($x$-value / domain) first**, then **vertically ($y$-value / range) second**.\n"
        "2. Points on the $x$-axis have $y = 0$, written $(a\\ ;\\ 0)$; points on the $y$-axis have $x = 0$, written $(0\\ ;\\ b)$.\n"
        "3. Write coordinates in South African semicolon form $(x\\ ;\\ y)$ — never swap $(x\\ ;\\ y)$ into $(y\\ ;\\ x)$."
    ),
    2: (
        "**Plotting Points and Quadrant / Axis Identification:**\n"
        "1. Check the signs of $(x\\ ;\\ y)$: Quadrant I is $(+\\ ;\\ +)$, Quadrant II is $(-\\ ;\\ +)$, Quadrant III is $(-\\ ;\\ -)$, and Quadrant IV is $(+\\ ;\\ -)$.\n"
        "2. If $y = 0$ (with $x \\neq 0$), the point lies on the **$x$-axis**; if $x = 0$ (with $y \\neq 0$), it lies on the **$y$-axis**; $(0\\ ;\\ 0)$ is the **origin**.\n"
        "3. When plotting or matching a labelled point, move horizontally ($x$) first and vertically ($y$) second."
    ),
    3: (
        "**The Table Method for Integer Linear Equations:**\n"
        "1. If $y$ is not yet alone on the left-hand side (for example, $y - 3x = -2$), isolate $y$ first.\n"
        "2. Substitute each domain value $x$ in brackets into the equation and calculate the range value $y$ with one equals sign per line.\n"
        "3. Pair the horizontal input first and the vertical output second as $(x\\ ;\\ y)$ ready for plotting."
    ),
    4: (
        "**The Table Method for Fractional Gradients and Graph Matching:**\n"
        "1. When an equation has a fractional gradient (such as $y = \\dfrac{1}{2}x + 2$ or $y = \\dfrac{x - 4}{2}$), choose domain $x$-values that are **multiples of the denominator** so $y$ simplifies cleanly to an integer.\n"
        "2. Substitute the chosen $x$-value carefully, simplify the fraction first, then add or subtract the constant term.\n"
        "3. To match a completed table to a graphed straight line, verify that every ordered pair $(x\\ ;\\ y)$ from the table lies on that line."
    ),
}

_TIER_SLOTS: dict[int, list[tuple[str, str]]] = {
    1: [
        ("pfa_read_coords_all_quadrants", "quadrant_point"),
        ("pfa_read_coords_all_quadrants", "axis_or_origin_point"),
    ],
    2: [
        ("pfa_identify_quadrant_or_axis", "identify_quadrant"),
        ("pfa_identify_quadrant_or_axis", "identify_axis_or_origin"),
        ("pfa_identify_plotted_point", "match_coord_to_letter"),
    ],
    3: [
        ("pfa_table_method_integer", "table_missing_y_int"),
        ("pfa_table_method_integer", "table_to_ordered_pair_int"),
        ("pfa_table_method_integer", "table_rearranged_eq_int"),
        ("pfa_sketch_table_method", "sketch_table_method"),
    ],
    4: [
        ("pfa_table_method_fraction", "table_frac_missing_y"),
        ("pfa_table_method_fraction", "table_frac_single_expr_pair"),
        ("pfa_match_table_to_line", "match_table_to_line"),
    ],
}

# 50/50 Pen-and-Paper Sketching mix for KP 3: even seeds -> sketching, odd seeds -> answer-only.
_SKETCH_MIX_SLOTS: dict[int, tuple[list[tuple[str, str]], list[tuple[str, str]]]] = {
    3: (
        [
            ("pfa_table_method_integer", "table_missing_y_int"),
            ("pfa_table_method_integer", "table_to_ordered_pair_int"),
            ("pfa_table_method_integer", "table_rearranged_eq_int"),
        ],
        [
            ("pfa_sketch_table_method", "sketch_table_method"),
        ],
    ),
}


# ---------------------------------------------------------------------------
# Helpers: Formatting, Deterministic Pooling & Markdown Tables
# ---------------------------------------------------------------------------


def _sa_latex_num(value: int | Decimal) -> str:
    """Format a number for LaTeX math mode with SA decimal comma ``{,}``."""
    return format_sa_number(value, max_decimals=2).replace(",", "{,}")


def _sa_plain_num(value: int | Decimal) -> str:
    """Format a number as plain SA text with decimal comma (canonical answers & prose)."""
    return format_sa_number(value, max_decimals=2)


def _sa_coord_latex(x: int | Decimal, y: int | Decimal) -> str:
    """Format an ordered pair for LaTeX math mode: ``(x\\ ;\\ y)``."""
    return f"({_sa_latex_num(x)}\\ ;\\ {_sa_latex_num(y)})"


def _format_m_sub_x(m_val: int | Decimal, x_val: int) -> str:
    """Format ``m(x)`` substitution without an explicit ``1`` coefficient."""
    m_int = int(m_val)
    if m_int == 1:
        return f"({x_val})"
    if m_int == -1:
        return f"-({x_val})"
    return f"{_sa_latex_num(m_val)}({x_val})"


def _dist_sq(p1: tuple[int, int], p2: tuple[int, int]) -> int:
    return (p1[0] - p2[0]) ** 2 + (p1[1] - p2[1]) ** 2


def _make_axes_config(
    x_tick_step: int = 1,
    y_tick_step: int = 1,
) -> dict[str, Any]:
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


def _format_xy_markdown_table(
    xs: list[int],
    ys: list[int | Decimal | None],
) -> str:
    """Render a compact Markdown input–output table with domain (x) and range (y) rows."""
    x_cells = " | ".join(f"${_sa_latex_num(x)}$" for x in xs)
    y_cells = " | ".join(
        "?" if y is None else f"${_sa_latex_num(y)}$" for y in ys
    )
    sep = " | ".join([":---"] + [":---:"] * len(xs))
    return (
        f"| $x$ (domain) | {x_cells} |\n"
        f"| {sep} |\n"
        f"| $y$ (range) | {y_cells} |"
    )


def _format_rearranged_eq(m: int, c: int) -> str:
    """Format a linear equation where y is not yet isolated, e.g. ``y - 3x = -2`` or ``y + 2x = 5``."""
    neg_m = -m
    if neg_m == 1:
        x_part = "+ x"
    elif neg_m == -1:
        x_part = "- x"
    elif neg_m > 0:
        x_part = f"+ {neg_m}x"
    else:
        x_part = f"- {abs(neg_m)}x"
    return f"y {x_part} = {c}"


def _format_frac_eq_latex(num: int, den: int, c: int) -> str:
    """Format ``y = (num/den)x + c`` in clean LaTeX."""
    sign = "-" if num < 0 else ""
    frac_str = f"{sign}\\dfrac{{{abs(num)}}}{{{den}}}x"
    if c == 0:
        return f"y = {frac_str}"
    if c > 0:
        return f"y = {frac_str} + {c}"
    return f"y = {frac_str} - {abs(c)}"


def _format_single_frac_eq_latex(b: int, den: int) -> str:
    """Format ``y = (x + b) / den`` cleanly in LaTeX."""
    b_part = f"+ {b}" if b > 0 else f"- {abs(b)}"
    return f"y = \\dfrac{{x {b_part}}}{{{den}}}"


def _quadrant_or_axis_name(x: int, y: int) -> str:
    if x == 0 and y == 0:
        return "origin"
    if y == 0:
        return "x-axis"
    if x == 0:
        return "y-axis"
    if x > 0 and y > 0:
        return "Quadrant I"
    if x < 0 and y > 0:
        return "Quadrant II"
    if x < 0 and y < 0:
        return "Quadrant III"
    return "Quadrant IV"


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


def _build_kp1_quadrant_pool() -> list[tuple[tuple[int, int], tuple[int, int], tuple[int, int], int]]:
    """Triples of well-separated points (A, B, C) across quadrants with target_idx in {0, 1, 2}."""
    quad_pts: dict[int, list[tuple[int, int]]] = {1: [], 2: [], 3: [], 4: []}
    for x in (-4, -3, -2, -1, 1, 2, 3, 4):
        for y in (-4, -3, -2, -1, 1, 2, 3, 4):
            if abs(x) == abs(y):
                continue
            if (x, y) in {(-3, 2), (2, -3)}:
                continue  # Reserve lesson.md Worked Example 1 points
            if x > 0 and y > 0:
                quad_pts[1].append((x, y))
            elif x < 0 and y > 0:
                quad_pts[2].append((x, y))
            elif x < 0 and y < 0:
                quad_pts[3].append((x, y))
            else:
                quad_pts[4].append((x, y))

    pool: list[tuple[tuple[int, int], tuple[int, int], tuple[int, int], int]] = []
    quad_triples = ((1, 2, 3), (2, 3, 4), (3, 4, 1), (4, 1, 2))
    for q_idx, (q1, q2, q3) in enumerate(quad_triples):
        l1, l2, l3 = quad_pts[q1], quad_pts[q2], quad_pts[q3]
        for i in range(min(len(l1), len(l2), len(l3))):
            p1 = l1[i]
            p2 = l2[(i * 3 + 1) % len(l2)]
            p3 = l3[(i * 5 + 2) % len(l3)]
            if _dist_sq(p1, p2) >= 13 and _dist_sq(p1, p3) >= 13 and _dist_sq(p2, p3) >= 13:
                pool.append((p1, p2, p3, (i + q_idx) % 3))
    return pool


def _build_kp1_axis_pool() -> list[tuple[tuple[int, int], tuple[int, int], tuple[int, int], int]]:
    """Triples where target lies on the x-axis (a ; 0), y-axis (0 ; b), or origin (0 ; 0)."""
    axis_targets: list[tuple[int, int]] = [
        (-4, 0), (-3, 0), (-2, 0), (-1, 0), (1, 0), (2, 0), (3, 0),
        (0, -3), (0, -2), (0, -1), (0, 1), (0, 2), (0, 3), (0, 4),
        (0, 0),
    ]
    companions: list[tuple[tuple[int, int], tuple[int, int]]] = [
        ((-3, 3), (3, -3)),
        ((3, 3), (-3, -3)),
        ((-4, -2), (3, 4)),
        ((4, -2), (-3, 4)),
        ((-2, 4), (4, -3)),
        ((2, -4), (-4, 3)),
    ]
    pool: list[tuple[tuple[int, int], tuple[int, int], tuple[int, int], int]] = []
    for idx, target in enumerate(axis_targets):
        for c_idx, (c1, c2) in enumerate(companions):
            if _dist_sq(target, c1) >= 13 and _dist_sq(target, c2) >= 13 and _dist_sq(c1, c2) >= 16:
                t_pos = (idx + c_idx) % 3
                pts = [c1, c2]
                pts.insert(t_pos, target)
                pool.append((pts[0], pts[1], pts[2], t_pos))
    return pool


_KP1_QUAD_POOL = _build_kp1_quadrant_pool()
_KP1_AXIS_POOL = _build_kp1_axis_pool()

# KP 2 pools
_KP2_QUADRANT_POOL: list[tuple[int, int]] = [
    (x, y)
    for x in (-7, -6, -5, -4, -3, -2, -1, 1, 2, 3, 4, 5, 6, 7)
    for y in (-7, -6, -5, -4, -3, -2, -1, 1, 2, 3, 4, 5, 6, 7)
    if abs(x) != abs(y) and (x, y) not in {(-3, 2), (2, -3), (3, 2), (-3, -2), (3, -2)}
]

_KP2_AXIS_POOL: list[tuple[int, int]] = [
    (-6, 0), (-5, 0), (-4, 0), (-3, 0), (-2, 0), (-1, 0),
    (1, 0), (2, 0), (3, 0), (5, 0), (6, 0),
    (0, -6), (0, -5), (0, -3), (0, -2), (0, -1),
    (0, 1), (0, 2), (0, 3), (0, 4), (0, 5), (0, 6),
    (0, 0),
]

_KP2_MATCH_POOL: list[tuple[int, int, int]] = [
    (tx, ty, perm_idx)
    for tx in (-4, -3, -2, -1, 1, 2, 3, 4)
    for ty in (-4, -3, -2, -1, 1, 2, 3, 4)
    if abs(tx) != abs(ty)
    and abs(tx - ty) >= 2
    and min(abs(tx), abs(ty)) >= 1
    and all(
        _dist_sq(p1, p2) >= 8
        for i, p1 in enumerate([(tx, ty), (ty, tx), (-tx, ty), (tx, -ty)])
        for p2 in [(tx, ty), (ty, tx), (-tx, ty), (tx, -ty)][i + 1 :]
    )
    for perm_idx in range(4)
]

# KP 3 pools: (m, c, xs, missing_idx)
_KP3_INT_POOL: list[tuple[int, int, tuple[int, int, int, int], int]] = [
    (m, c, xs, miss_idx)
    for m in (-3, -2, -1, 1, 2, 3)
    for c in (-4, -3, -2, -1, 1, 2, 3, 4)
    if not (m == 2 and c == -1)  # Reserve lesson.md Worked Example 2
    for xs in ((-2, -1, 0, 1), (-1, 0, 1, 2), (-2, 0, 1, 2), (-1, 0, 2, 3))
    for miss_idx in (0, 1, 2, 3)
    if all(-10 <= m * x + c <= 10 for x in xs)
    and xs[miss_idx] != m * xs[miss_idx] + c  # Ensure x != y so swapped (y ; x) is distinguishable
]

_KP3_REARRANGED_POOL: list[tuple[int, int, tuple[int, int, int, int], int]] = [
    (m, c, xs, miss_idx)
    for m in (-3, -2, -1, 1, 2, 3)
    for c in (-4, -3, -2, -1, 1, 2, 3, 4)
    if not (m == 3 and c == -2)  # Reserve lesson.md example y - 3x = -2
    for xs in ((-2, -1, 0, 1), (-1, 0, 1, 2), (-2, 0, 1, 2))
    for miss_idx in (0, 1, 2, 3)
    if all(-10 <= m * x + c <= 10 for x in xs)
    and xs[miss_idx] != m * xs[miss_idx] + c
]

# KP 3d Option B Sketching pool: (m, c, x1, x2) inside [-4, 4] with x_i != y_i
_KP3_SKETCH_TABLE_POOL: list[tuple[int, int, int, int]] = [
    (m, c, x1, x2)
    for m in (-2, -1, 1, 2)
    for c in (-3, -2, -1, 1, 2, 3)
    if not (m == 2 and c == -1)
    for x1, x2 in ((-2, 0), (-2, 2), (-1, 0), (-1, 2), (0, 2))
    if -4 <= m * x1 + c <= 4
    and -4 <= m * x2 + c <= 4
    and x1 != m * x1 + c
    and x2 != m * x2 + c
    and _dist_sq((x1, m * x1 + c), (x2, m * x2 + c)) >= 4
]

# KP 4a pool: fractional gradients with multiples of denominator as x-values
# (num, den, c, xs, miss_idx)
_KP4_FRAC_POOL: list[tuple[int, int, int, tuple[int, int, int, int], int]] = []
for _num, _den, _xs_opts in (
    (1, 2, ((-4, -2, 0, 2), (-2, 0, 2, 4))),
    (-1, 2, ((-4, -2, 0, 2), (-2, 0, 2, 4))),
    (3, 2, ((-4, -2, 0, 2), (-2, 0, 2, 4))),
    (-3, 2, ((-4, -2, 0, 2), (-2, 0, 2, 4))),
    (1, 3, ((-6, -3, 0, 3), (-3, 0, 3, 6))),
    (-1, 3, ((-6, -3, 0, 3), (-3, 0, 3, 6))),
    (2, 3, ((-6, -3, 0, 3), (-3, 0, 3, 6))),
    (-2, 3, ((-6, -3, 0, 3), (-3, 0, 3, 6))),
):
    for _c in (-4, -3, -2, -1, 1, 2, 3, 4):
        if _num == 1 and _den == 2 and _c == 2:
            continue  # Reserve lesson.md Worked Example 3
        for _xs in _xs_opts:
            _ys = [(_num * x) // _den + _c for x in _xs]
            if not all(-9 <= y <= 9 for y in _ys):
                continue
            for _miss_idx in (0, 1, 2, 3):
                if _xs[_miss_idx] != _ys[_miss_idx] and _ys[_miss_idx] != 0:
                    _KP4_FRAC_POOL.append((_num, _den, _c, _xs, _miss_idx))

# KP 4b pool: single-fraction equations y = (x + b) / den with multiples of den -> ordered pair (x ; y)
_KP4_SINGLE_FRAC_POOL: list[tuple[int, int, tuple[int, int, int, int], int]] = []
for _den, _bs, _xs_opts in (
    (2, (-6, -2, 2, 4, 6), ((-4, -2, 0, 2), (-2, 0, 2, 4))),  # Reserve b = -4 for lesson.md
    (3, (-6, -3, 3, 6), ((-6, -3, 0, 3), (-3, 0, 3, 6))),
):
    for _b in _bs:
        for _xs in _xs_opts:
            _ys = [(x + _b) // _den for x in _xs]
            if not all(-6 <= y <= 6 for y in _ys):
                continue
            for _miss_idx in (0, 1, 2, 3):
                if _xs[_miss_idx] != _ys[_miss_idx]:
                    _KP4_SINGLE_FRAC_POOL.append((_b, _den, _xs, _miss_idx))

# KP 4c pool: match completed table to one of 3 plotted straight lines (A, B, C)
# Each entry: (target_m, target_c, dist1_m, dist1_c, dist2_m, dist2_c, xs, perm_idx)
_KP4_LINE_MATCH_POOL: list[tuple[Decimal, int, Decimal, int, Decimal, int, tuple[int, int, int], int]] = []
for _m_dec, _xs in (
    (dec("2"), (-1, 0, 1)),
    (dec("-2"), (-1, 0, 1)),
    (dec("1"), (-2, 0, 2)),
    (dec("-1"), (-2, 0, 2)),
    (dec("0.5"), (-2, 0, 2)),
    (dec("-0.5"), (-2, 0, 2)),
):
    for _c in (-3, -2, -1, 1, 2, 3):
        _ys = [_m_dec * dec(x) + dec(_c) for x in _xs]
        if not all(abs(y) <= dec("4") for y in _ys):
            continue
        # Distractor 1: opposite gradient sign, same c
        d1_m, d1_c = -_m_dec, _c
        # Distractor 2: same gradient, opposite y-intercept sign
        d2_m, d2_c = _m_dec, -_c
        for _perm_idx in range(3):
            _KP4_LINE_MATCH_POOL.append((_m_dec, _c, d1_m, d1_c, d2_m, d2_c, _xs, _perm_idx))


# ---------------------------------------------------------------------------
# Validated Cartesian Diagram Builders (Cached & Zero-Collision)
# ---------------------------------------------------------------------------


@lru_cache(maxsize=512)
def _build_points_diagram_cached(
    points_tuple: tuple[tuple[str, int, int, str, bool, str], ...],
    line_spec_tuple: tuple[str, int, str, str] | None,
    alt_text: str,
) -> dict[str, Any]:
    """Build and validate a ``kind='cartesian'`` diagram on ``[-5, 5] x [-5, 5]``."""
    domain = {"xMin": -5, "xMax": 5, "yMin": -5, "yMax": 5, "xStep": 1, "yStep": 1}
    axes = _make_axes_config(x_tick_step=1, y_tick_step=1)

    lines: list[dict[str, Any]] = []
    if line_spec_tuple is not None:
        slope_str, y_int, line_label, line_style = line_spec_tuple
        lines.append(
            make_cartesian_line(
                "line_main",
                domain=domain,
                slope=Decimal(slope_str),
                y_intercept=y_int,
                label=line_label if line_label else None,
                style=line_style,  # type: ignore[arg-type]
                color_role="muted" if line_style == "dashed" else "primary",
                arrows=True,
                highlight_id="line_main",
            )
        )

    pts = [
        make_cartesian_point(
            pid,
            x,
            y,
            prefix=prefix,
            show_coords=show_coords,
            marker="filled",
            color_role=color_role,  # type: ignore[arg-type]
            highlight_id=pid,
        )
        for pid, x, y, prefix, show_coords, color_role in points_tuple
    ]

    spec = build_cartesian_spec(
        domain=domain,
        axes=axes,
        lines=lines,
        points=pts,
        alt_text=alt_text,
    )
    errors = validate_cartesian_spec(spec)
    if errors:
        raise ValueError(f"Invalid Cartesian diagram spec in {NODE_ID}: {errors}")
    return spec


def _build_points_diagram(
    points: list[tuple[str, int, int, str, bool, str]],
    *,
    line_spec: tuple[Decimal | int, int, str, str] | None = None,
    alt_text: str,
) -> dict[str, Any]:
    norm_line = (
        (str(line_spec[0]), line_spec[1], line_spec[2], line_spec[3])
        if line_spec is not None
        else None
    )
    return copy.deepcopy(
        _build_points_diagram_cached(tuple(points), norm_line, alt_text)
    )


@lru_cache(maxsize=256)
def _build_three_lines_diagram_cached(
    lines_tuple: tuple[tuple[str, str, int, str, str], ...],
    alt_text: str,
) -> dict[str, Any]:
    """Build and validate a ``kind='cartesian'`` diagram with three labelled lines A, B, C."""
    domain = {"xMin": -5, "xMax": 5, "yMin": -5, "yMax": 5, "xStep": 1, "yStep": 1}
    axes = _make_axes_config(x_tick_step=1, y_tick_step=1)
    lines = [
        make_cartesian_line(
            lid,
            domain=domain,
            slope=Decimal(m_str),
            y_intercept=c_val,
            label=lbl,
            style="solid",
            color_role=color_role,  # type: ignore[arg-type]
            arrows=True,
            highlight_id=lid,
        )
        for lid, m_str, c_val, lbl, color_role in lines_tuple
    ]
    spec = build_cartesian_spec(
        domain=domain,
        axes=axes,
        lines=lines,
        points=[],
        alt_text=alt_text,
    )
    errors = validate_cartesian_spec(spec)
    if errors:
        raise ValueError(f"Invalid 3-line Cartesian diagram spec in {NODE_ID}: {errors}")
    return spec


def _build_three_lines_diagram(
    lines_spec: list[tuple[str, Decimal, int, str, str]],
    *,
    alt_text: str,
) -> dict[str, Any]:
    norm = tuple((lid, str(m), c, lbl, role) for lid, m, c, lbl, role in lines_spec)
    return copy.deepcopy(_build_three_lines_diagram_cached(norm, alt_text))


# ---------------------------------------------------------------------------
# Parameter Sampling for All 4 KPs
# ---------------------------------------------------------------------------


def _sample_params(
    task_id: str,
    sub_variant: str,
    seed: int | None,
    rng: random.Random,
) -> dict[str, Any]:
    # KP 1
    if task_id == "pfa_read_coords_all_quadrants":
        pool = _KP1_QUAD_POOL if sub_variant == "quadrant_point" else _KP1_AXIS_POOL
        salt = 101 if sub_variant == "quadrant_point" else 109
        p_a, p_b, p_c, t_idx = _pick_from_pool(pool, seed, rng, salt=salt)
        pts = [p_a, p_b, p_c]
        labels = ["A", "B", "C"]
        tx, ty = pts[t_idx]
        return {
            "sub_variant": sub_variant,
            "pts": pts,
            "labels": labels,
            "target_idx": t_idx,
            "point_label": labels[t_idx],
            "target_x": tx,
            "target_y": ty,
        }

    # KP 2a / 2b: Quadrant or axis identification
    if task_id == "pfa_identify_quadrant_or_axis":
        if sub_variant == "identify_quadrant":
            tx, ty = _pick_from_pool(_KP2_QUADRANT_POOL, seed, rng, salt=201)
        else:
            tx, ty = _pick_from_pool(_KP2_AXIS_POOL, seed, rng, salt=209)
        loc = _quadrant_or_axis_name(tx, ty)
        return {
            "sub_variant": sub_variant,
            "target_x": tx,
            "target_y": ty,
            "target_location": loc,
        }

    # KP 2c: Match ordered pair to labelled plotted point A/B/C/D
    if task_id == "pfa_identify_plotted_point":
        tx, ty, perm_idx = _pick_from_pool(_KP2_MATCH_POOL, seed, rng, salt=217)
        raw_pts = [(tx, ty), (ty, tx), (-tx, ty), (tx, -ty)]
        rotated = raw_pts[perm_idx:] + raw_pts[:perm_idx]
        target_pos = rotated.index((tx, ty))
        letters = ["A", "B", "C", "D"]
        return {
            "sub_variant": sub_variant,
            "pts": rotated,
            "letters": letters,
            "target_idx": target_pos,
            "target_letter": letters[target_pos],
            "target_x": tx,
            "target_y": ty,
        }

    # KP 3d: Option B Table Method pen-and-paper sketching
    if task_id == "pfa_sketch_table_method":
        m, c, x1, x2 = _pick_from_pool(_KP3_SKETCH_TABLE_POOL, seed, rng, salt=331)
        y1 = m * x1 + c
        y2 = m * x2 + c
        eq_display = format_sa_linear_equation(slope=m, y_intercept=c)
        xs_tbl = sorted({x1, 0, x2})
        if len(xs_tbl) < 3:
            extra_x = 1 if (1 not in xs_tbl and -4 <= m + c <= 4) else -1
            xs_tbl = sorted(set(xs_tbl) | {extra_x})
        return {
            "sub_variant": sub_variant,
            "m": dec(m),
            "c": c,
            "x1": x1,
            "y1": y1,
            "x2": x2,
            "y2": y2,
            "xs": xs_tbl,
            "eq_display": eq_display,
            "anchor1_coord": f"({x1} ; {y1})",
            "anchor2_coord": f"({x2} ; {y2})",
            "target_x": dec(x2),
            "target_y": dec(y2),
        }

    # KP 3: Table method for integer linear equations
    if task_id == "pfa_table_method_integer":
        if sub_variant == "table_rearranged_eq_int":
            m, c, xs, miss_idx = _pick_from_pool(_KP3_REARRANGED_POOL, seed, rng, salt=313)
            eq_display = _format_rearranged_eq(m, c)
            std_eq = format_sa_linear_equation(slope=m, y_intercept=c)
        else:
            salt = 301 if sub_variant == "table_missing_y_int" else 307
            m, c, xs, miss_idx = _pick_from_pool(_KP3_INT_POOL, seed, rng, salt=salt)
            eq_display = format_sa_linear_equation(slope=m, y_intercept=c)
            std_eq = eq_display
        ys_full = [dec(m * x + c) for x in xs]
        tx = xs[miss_idx]
        ty = ys_full[miss_idx]
        return {
            "sub_variant": sub_variant,
            "m": dec(m),
            "c": c,
            "xs": list(xs),
            "ys_full": ys_full,
            "miss_idx": miss_idx,
            "target_x": dec(tx),
            "target_y": ty,
            "ans_dec": ty,
            "ans_display": _sa_plain_num(ty),
            "eq_display": eq_display,
            "std_eq": std_eq,
        }

    # KP 4a / 4b: Table method for fractional gradients
    if task_id == "pfa_table_method_fraction":
        if sub_variant == "table_frac_missing_y":
            num, den, c, xs, miss_idx = _pick_from_pool(_KP4_FRAC_POOL, seed, rng, salt=401)
            ys_full = [dec((num * x) // den + c) for x in xs]
            tx = xs[miss_idx]
            ty = ys_full[miss_idx]
            eq_latex = _format_frac_eq_latex(num, den, c)
            return {
                "sub_variant": sub_variant,
                "num": num,
                "den": den,
                "c": c,
                "xs": list(xs),
                "ys_full": ys_full,
                "miss_idx": miss_idx,
                "target_x": dec(tx),
                "target_y": ty,
                "ans_dec": ty,
                "ans_display": _sa_plain_num(ty),
                "eq_display": eq_latex,
            }

        # table_frac_single_expr_pair
        b, den, xs, miss_idx = _pick_from_pool(_KP4_SINGLE_FRAC_POOL, seed, rng, salt=409)
        ys_full = [dec((x + b) // den) for x in xs]
        tx = xs[miss_idx]
        ty = ys_full[miss_idx]
        eq_latex = _format_single_frac_eq_latex(b, den)
        return {
            "sub_variant": sub_variant,
            "b": b,
            "den": den,
            "xs": list(xs),
            "ys_full": ys_full,
            "miss_idx": miss_idx,
            "target_x": dec(tx),
            "target_y": ty,
            "ans_dec": ty,
            "ans_display": _sa_plain_num(ty),
            "eq_display": eq_latex,
        }

    # KP 4c: Match completed table to graphed line A/B/C
    tm, tc, d1m, d1c, d2m, d2c, xs, perm_idx = _pick_from_pool(
        _KP4_LINE_MATCH_POOL, seed, rng, salt=419
    )
    raw_lines = [(tm, tc), (d1m, d1c), (d2m, d2c)]
    rotated = raw_lines[perm_idx:] + raw_lines[:perm_idx]
    target_idx = rotated.index((tm, tc))
    letters = ["A", "B", "C"]
    ys_full = [tm * dec(x) + dec(tc) for x in xs]
    return {
        "sub_variant": sub_variant,
        "lines_mc": rotated,
        "letters": letters,
        "target_idx": target_idx,
        "target_letter": letters[target_idx],
        "target_m": tm,
        "target_c": tc,
        "xs": list(xs),
        "ys_full": ys_full,
    }


def _target_key_from_params(task_id: str, params: dict[str, Any]) -> tuple[str, ...]:
    sv = params["sub_variant"]
    if task_id == "pfa_sketch_table_method":
        return (str(params["x2"]), str(params["y2"]))
    if sv in {
        "quadrant_point",
        "axis_or_origin_point",
        "table_to_ordered_pair_int",
        "table_frac_single_expr_pair",
    }:
        return (_sa_plain_num(params["target_x"]), _sa_plain_num(params["target_y"]))
    if task_id == "pfa_identify_quadrant_or_axis":
        return (str(params["target_location"]), str(params["target_x"]), str(params["target_y"]))
    if task_id == "pfa_identify_plotted_point":
        return (str(params["target_x"]), str(params["target_y"]))
    if task_id == "pfa_match_table_to_line":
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

    if task_id == "pfa_sketch_table_method":
        m_int = int(params["m"])
        c_int = int(params["c"])
        x1 = int(params["x1"])
        y1 = int(params["y1"])
        x2 = int(params["x2"])
        y2 = int(params["y2"])
        eq_display: str = params["eq_display"]
        c1_latex = _sa_coord_latex(x1, y1)
        c2_latex = _sa_coord_latex(x2, y2)
        solution_diagram = _build_points_diagram(
            [
                ("pt_1", x1, y1, "", True, "primary"),
                ("pt_2", x2, y2, "", True, "secondary"),
            ],
            line_spec=(dec(m_int), c_int, eq_display, "solid"),
            alt_text=(
                f"Straight line {eq_display} plotted through ({x1} ; {y1}) and ({x2} ; {y2})."
            ),
        )
        c_op = f"+ {c_int}" if c_int > 0 else f"- {abs(c_int)}"
        if is_worked_example:
            prompt_sa = (
                f"Sketch the straight line ${eq_display}$ using the Table Method by calculating "
                f"the ordered pairs at $x = {x1}$ and $x = {x2}$ on the grid $-5 \\le x \\le 5$, $-5 \\le y \\le 5$."
            )
        else:
            prompt_sa = (
                f"Sketch the straight line ${eq_display}$ on paper using the Table Method "
                f"(axes from $-5$ to $5$). First calculate and enter the two table anchor points "
                f"at $x = {x1}$ and $x = {x2}$ in South African $(x\\ ;\\ y)$ form."
            )
        steps_sa = [
            f"Substitute $x = {x1}$ into ${eq_display}$:",
            f"$y = {_format_m_sub_x(m_int, x1)} {c_op}$",
            f"$y = {y1}$",
            f"First table point: ${c1_latex}$.",
            f"Substitute $x = {x2}$ into ${eq_display}$:",
            f"$y = {_format_m_sub_x(m_int, x2)} {c_op}$",
            f"$y = {y2}$",
            f"Second table point: ${c2_latex}$.",
            "Plot both points on labelled $x$- and $y$-axes with an even scale.",
            f"Draw one straight ruler line with arrowheads and label it ${eq_display}$.",
        ]
        modelled_steps = [
            WorkedExampleStep(
                step_latex=f"At $x = {x1}$, $y = {_format_m_sub_x(m_int, x1)} {c_op}$, giving ${c1_latex}$.",
                explanation_short="Substitute the first domain value in brackets to find the first plotted point.",
                active_highlight_ids=["pt_1"],
            ),
            WorkedExampleStep(
                step_latex=f"Substitute $x = {x2}$ into the equation: $y = {_format_m_sub_x(m_int, x2)} {c_op}$.",
                explanation_short="Calculate the second range value and write the ordered pair in $(x\\ ;\\ y)$ form.",
                active_highlight_ids=["pt_2"],
            ),
        ]
        sketch_task = SketchTaskSpec(
            anchor_mode="pair",
            grid_hint=SketchBoundsSpec(x_min=-5, x_max=5, y_min=-5, y_max=5, step=1),
            anchors=[
                SketchAnchorSpec(
                    anchor_id="pt_1",
                    label_sa_latex=f"Table point at $x = {x1}$",
                    rule="exact_coordinate",
                    canonical_x=str(x1),
                    canonical_y=str(y1),
                    x_fixed=str(x1),
                    error_hint_sa_latex=(
                        f"Substitute $x = {x1}$ in brackets into ${eq_display}$ to calculate $y$, "
                        "watching negative signs carefully."
                    ),
                ),
                SketchAnchorSpec(
                    anchor_id="pt_2",
                    label_sa_latex=f"Table point at $x = {x2}$",
                    rule="exact_coordinate",
                    canonical_x=str(x2),
                    canonical_y=str(y2),
                    x_fixed=str(x2),
                    error_hint_sa_latex=(
                        f"Substitute $x = {x2}$ in brackets into ${eq_display}$ to calculate $y$, "
                        "then check both signs."
                    ),
                ),
            ],
            self_check_items=[
                SketchSelfCheckItem(
                    check_id="axes_scale",
                    label_sa_latex=(
                        "Axes are labelled $x$ and $y$ with arrowheads, origin $0$, "
                        "and an even scale on both axes."
                    ),
                    category="axes",
                ),
                SketchSelfCheckItem(
                    check_id="table_points",
                    label_sa_latex=(
                        "The required table points are plotted accurately in the right quadrants "
                        "and labelled as $(x\\ ;\\ y)$."
                    ),
                    category="points",
                ),
                SketchSelfCheckItem(
                    check_id="ruler_line",
                    label_sa_latex=(
                        "One straight ruler line passes through all plotted points with arrowheads "
                        "at both ends and its equation written clearly."
                    ),
                    category="line",
                ),
            ],
            server_line_equations=[eq_display],
            solution_visual_spec=solution_diagram,
        )
        return {
            "prompt_sa": prompt_sa,
            "target_list": [f"({x1} ; {y1})", f"({x2} ; {y2})"],
            "steps_sa": steps_sa,
            "modelled_steps": modelled_steps,
            "faded_prompt": rf"$\text{{Point at }} x = {x2}:\ \square$",
            "faded_canonical": f"({x2} ; {y2})",
            "faded_input_type": "coordinate",
            "faded_options": None,
            "diagram_spec": solution_diagram if is_worked_example else None,
            "sketch_task": None if is_worked_example else sketch_task,
        }

    # ---- KP 1 ----
    if task_id == "pfa_read_coords_all_quadrants":
        pts: list[tuple[int, int]] = params["pts"]
        labels: list[str] = params["labels"]
        t_idx: int = params["target_idx"]
        lbl: str = params["point_label"]
        tx: int = params["target_x"]
        ty: int = params["target_y"]
        coord_latex = _sa_coord_latex(tx, ty)

        color_roles = ["primary", "secondary", "accent"]
        diag_pts = [
            (
                f"pt_{labels[i].lower()}",
                pts[i][0],
                pts[i][1],
                labels[i],
                False,
                "secondary" if i == t_idx else color_roles[i % len(color_roles)],
            )
            for i in range(3)
        ]
        alt_text = f"Cartesian plane with labelled points A, B, and C, highlighting point {lbl}."
        diagram_spec = _build_points_diagram(diag_pts, alt_text=alt_text)

        if is_worked_example:
            prompt_sa = (
                f"Locate point ${lbl}$ on the Cartesian plane below and determine its coordinates "
                "in South African $(x\\ ;\\ y)$ form (read horizontal $x$ first, then vertical $y$)."
            )
        else:
            prompt_sa = (
                f"Use the Cartesian plane below to write down the exact coordinates of point ${lbl}$ "
                "in South African $(x\\ ;\\ y)$ form (horizontal $x$-value first, vertical $y$-value second)."
            )
        h_dir = "right" if tx > 0 else ("left" if tx < 0 else "0 units horizontally")
        v_dir = "up" if ty > 0 else ("down" if ty < 0 else "0 units vertically")
        h_desc = (
            f"move ${abs(tx)}$ unit{'s' if abs(tx) != 1 else ''} {h_dir} along the $x$-axis ($x = {tx}$)"
            if tx != 0
            else "stay at $x = 0$ on the $y$-axis"
        )
        v_desc = (
            f"move ${abs(ty)}$ unit{'s' if abs(ty) != 1 else ''} {v_dir} parallel to the $y$-axis ($y = {ty}$)"
            if ty != 0
            else "stay at $y = 0$ on the $x$-axis"
        )
        steps_sa = [
            f"Start at the origin $O(0\\ ;\\ 0)$ and {h_desc}.",
            f"Then {v_desc} to reach point ${lbl}$.",
            f"Write the horizontal $x$-value first and the vertical $y$-value second: ${lbl}{coord_latex}$.",
        ]
        modelled_steps = [
            WorkedExampleStep(
                step_latex=f"Move horizontally from $O(0\\ ;\\ 0)$ to reach point ${lbl}$: $x = {tx}$.",
                explanation_short="Always read the horizontal $x$-coordinate (domain) before the vertical $y$-coordinate.",
                active_highlight_ids=[f"pt_{lbl.lower()}"],
            ),
            WorkedExampleStep(
                step_latex=f"Move vertically from the $x$-axis to point ${lbl}$: $y = {ty}$.",
                explanation_short="Read the vertical $y$-coordinate second, then combine into $(x\\ ;\\ y)$ form.",
                active_highlight_ids=[f"pt_{lbl.lower()}"],
            ),
        ]
        return {
            "prompt_sa": prompt_sa,
            "target_list": [str(tx), str(ty)],
            "steps_sa": steps_sa,
            "modelled_steps": modelled_steps,
            "faded_prompt": rf"$\text{{Coordinates of }} {lbl}:\ \square$",
            "faded_canonical": format_sa_coord(tx, ty),
            "faded_input_type": "coordinate",
            "faded_options": None,
            "diagram_spec": diagram_spec,
        }

    # ---- KP 2a / 2b: Identify Quadrant or Axis ----
    if task_id == "pfa_identify_quadrant_or_axis":
        tx = params["target_x"]
        ty = params["target_y"]
        loc = params["target_location"]
        coord_latex = _sa_coord_latex(tx, ty)

        # Keep worked example spoiler-free: no diagram revealing the quadrant/axis visually
        diagram_spec = None

        if sv == "identify_quadrant":
            quad_map = {
                "Quadrant I": "A",
                "Quadrant II": "B",
                "Quadrant III": "C",
                "Quadrant IV": "D",
            }
            correct_letter = quad_map[loc]
            faded_options = [
                MultipleChoiceOption(option_id="A", label_sa_latex="Quadrant I"),
                MultipleChoiceOption(option_id="B", label_sa_latex="Quadrant II"),
                MultipleChoiceOption(option_id="C", label_sa_latex="Quadrant III"),
                MultipleChoiceOption(option_id="D", label_sa_latex="Quadrant IV"),
            ]
            prompt_sa = (
                f"In which quadrant of the Cartesian plane does the point $P{coord_latex}$ lie?"
            )
            x_sign = "positive ($x > 0$, right of the $y$-axis)" if tx > 0 else "negative ($x < 0$, left of the $y$-axis)"
            y_sign = "positive ($y > 0$, above the $x$-axis)" if ty > 0 else "negative ($y < 0$, below the $x$-axis)"
            steps_sa = [
                f"Check the horizontal $x$-coordinate: $x = {tx}$ is {x_sign}.",
                f"Check the vertical $y$-coordinate: $y = {ty}$ is {y_sign}.",
                f"Therefore, $P{coord_latex}$ lies in {loc}.",
            ]
            modelled_steps = [
                WorkedExampleStep(
                    step_latex=f"Check the sign of the horizontal coordinate: $x = {tx}$ ({'positive, right' if tx > 0 else 'negative, left'}).",
                    explanation_short="The sign of $x$ tells you whether the point is left or right of the $y$-axis.",
                ),
                WorkedExampleStep(
                    step_latex=f"Check the sign of the vertical coordinate: $y = {ty}$ ({'positive, up' if ty > 0 else 'negative, down'}).",
                    explanation_short="Combine the sign pair $(x\\ ;\\ y)$ moving anticlockwise from top-right.",
                ),
            ]
        else:
            axis_map = {
                "x-axis": "A",
                "y-axis": "B",
                "origin": "C",
                "Quadrant I": "D",
            }
            correct_letter = axis_map[loc]
            faded_options = [
                MultipleChoiceOption(option_id="A", label_sa_latex="$x$-axis"),
                MultipleChoiceOption(option_id="B", label_sa_latex="$y$-axis"),
                MultipleChoiceOption(option_id="C", label_sa_latex="Origin $(0\\ ;\\ 0)$"),
                MultipleChoiceOption(option_id="D", label_sa_latex="Quadrant I"),
            ]
            prompt_sa = (
                f"Where on the Cartesian plane does the point $P{coord_latex}$ lie?"
            )
            if loc == "origin":
                steps_sa = [
                    "The horizontal coordinate is $x = 0$.",
                    "The vertical coordinate is also $y = 0$.",
                    "Therefore, $P(0\\ ;\\ 0)$ lies at the origin.",
                ]
                step2_txt = "Notice that the vertical coordinate is also $y = 0$."
            elif loc == "x-axis":
                steps_sa = [
                    f"The horizontal coordinate is $x = {tx}$ (non-zero).",
                    "The vertical coordinate is $y = 0$.",
                    "Every point with $y = 0$ lies directly on the $x$-axis.",
                ]
                step2_txt = "Notice that the vertical coordinate is $y = 0$."
            else:
                steps_sa = [
                    "The horizontal coordinate is $x = 0$.",
                    f"The vertical coordinate is $y = {ty}$ (non-zero).",
                    "Every point with $x = 0$ lies directly on the $y$-axis.",
                ]
                step2_txt = f"Notice that the vertical coordinate is $y = {ty}$ (non-zero)."
            modelled_steps = [
                WorkedExampleStep(
                    step_latex=f"Read the horizontal coordinate first: $x = {tx}$.",
                    explanation_short="Check whether $x$ is zero or non-zero.",
                ),
                WorkedExampleStep(
                    step_latex=step2_txt,
                    explanation_short="A zero coordinate places the point on an axis or at the origin.",
                ),
            ]

        return {
            "prompt_sa": prompt_sa,
            "target_list": [correct_letter],
            "steps_sa": steps_sa,
            "modelled_steps": modelled_steps,
            "faded_prompt": r"$\text{Location}:\ \square$",
            "faded_canonical": correct_letter,
            "faded_input_type": "mcq",
            "faded_options": faded_options,
            "diagram_spec": diagram_spec,
        }

    # ---- KP 2c: Identify Labelled Plotted Point (A/B/C/D) ----
    if task_id == "pfa_identify_plotted_point":
        pts = params["pts"]
        letters = params["letters"]
        t_letter = params["target_letter"]
        tx = params["target_x"]
        ty = params["target_y"]
        coord_latex = _sa_coord_latex(tx, ty)

        color_roles = ["primary", "secondary", "accent", "primary"]
        diag_pts = [
            (
                f"pt_{letters[i].lower()}",
                pts[i][0],
                pts[i][1],
                letters[i],
                False,
                color_roles[i],
            )
            for i in range(4)
        ]
        diagram_spec = _build_points_diagram(
            diag_pts,
            alt_text="Cartesian plane showing four labelled points A, B, C, and D across the four quadrants.",
        )
        if is_worked_example:
            prompt_sa = (
                "Locate the plotted point on the Cartesian plane below that matches this ordered pair.\n\n"
                f"Identify which labelled point ($A$, $B$, $C$, or $D$) corresponds to ${coord_latex}$."
            )
        else:
            prompt_sa = (
                "Use the Cartesian plane below to locate the plotted point for the given ordered pair.\n\n"
                f"Which labelled point ($A$, $B$, $C$, or $D$) represents ${coord_latex}$?"
            )
        h_dir = "right" if tx > 0 else "left"
        v_dir = "up" if ty > 0 else "down"
        steps_sa = [
            f"Start at the origin $O(0\\ ;\\ 0)$ and move ${abs(tx)}$ unit{'s' if abs(tx) != 1 else ''} {h_dir} along the $x$-axis to $x = {tx}$.",
            f"Then move ${abs(ty)}$ unit{'s' if abs(ty) != 1 else ''} {v_dir} parallel to the $y$-axis to $y = {ty}$.",
            f"The plotted point at ${coord_latex}$ is Point ${t_letter}$.",
        ]
        modelled_steps = [
            WorkedExampleStep(
                step_latex=f"Start at $O(0\\ ;\\ 0)$ and move ${abs(tx)}$ units {h_dir} along the $x$-axis to $x = {tx}$.",
                explanation_short="Always use the horizontal $x$-coordinate first.",
            ),
            WorkedExampleStep(
                step_latex=f"From $x = {tx}$, move ${abs(ty)}$ units {v_dir} parallel to the $y$-axis to $y = {ty}$.",
                explanation_short="Identify which plotted letter sits at this exact grid intersection.",
            ),
        ]
        faded_options = [
            MultipleChoiceOption(option_id=ltr, label_sa_latex=f"Point ${ltr}$")
            for ltr in letters
        ]
        return {
            "prompt_sa": prompt_sa,
            "target_list": [t_letter],
            "steps_sa": steps_sa,
            "modelled_steps": modelled_steps,
            "faded_prompt": r"$\text{Matching point}:\ \square$",
            "faded_canonical": t_letter,
            "faded_input_type": "mcq",
            "faded_options": faded_options,
            "diagram_spec": diagram_spec,
        }

    # ---- KP 3: Table Method for Integer Linear Equations ----
    if task_id == "pfa_table_method_integer":
        m_dec: Decimal = params["m"]
        c: int = params["c"]
        xs: list[int] = params["xs"]
        ys_full: list[Decimal] = params["ys_full"]
        miss_idx: int = params["miss_idx"]
        tx_int: int = int(params["target_x"])
        ty_dec: Decimal = params["target_y"]
        eq_display: str = params["eq_display"]
        std_eq: str = params["std_eq"]
        m_sub_x = _format_m_sub_x(m_dec, tx_int)
        ty_latex = _sa_latex_num(ty_dec)
        ty_plain = _sa_plain_num(ty_dec)
        prod_dec = m_dec * dec(tx_int)
        prod_latex = _sa_latex_num(prod_dec)
        c_part = f"+ {abs(c)}" if c > 0 else f"- {abs(c)}"

        ys_table: list[int | Decimal | None] = [
            None if i == miss_idx else ys_full[i] for i in range(len(xs))
        ]
        table_md = _format_xy_markdown_table(xs, ys_table)

        # Plot only the already-known table points (never the missing target point) to prevent spoilers
        diagram_spec = None
        if is_worked_example:
            known_in_bounds = [
                (xs[i], int(ys_full[i]))
                for i in range(len(xs))
                if i != miss_idx and -5 <= xs[i] <= 5 and -5 <= int(ys_full[i]) <= 5
            ]
            if len(known_in_bounds) >= 2:
                diag_pts = [
                    (f"tbl_p{i}", px, py, "", True, "primary")
                    for i, (px, py) in enumerate(known_in_bounds[:3])
                ]
                diagram_spec = _build_points_diagram(
                    diag_pts,
                    line_spec=None,
                    alt_text="Cartesian plane showing the already-known ordered pairs from the table.",
                )

        if sv == "table_to_ordered_pair_int":
            prompt_sa = (
                f"Use the Table Method for the linear equation ${eq_display}$.\n\n"
                f"{table_md}\n\n"
                f"Calculate the missing range value for $x = {tx_int}$ and write the completed "
                "ordered pair ready for plotting in South African $(x\\ ;\\ y)$ form."
            )
            steps_sa = [
                f"Substitute the domain value $x = {tx_int}$ into ${eq_display}$:",
                f"$y = {m_sub_x} {c_part}$",
                f"$y = {prod_latex} {c_part}$",
                f"$y = {ty_latex}$",
                f"Write the horizontal input $x$ first and vertical output $y$ second: ${_sa_coord_latex(tx_int, ty_dec)}$.",
            ]
            target_list = [str(tx_int), ty_plain]
            modelled_steps = [
                WorkedExampleStep(
                    step_latex=f"$y = {m_sub_x} {c_part}$",
                    explanation_short="Substitute the domain value $x$ in brackets into the linear equation.",
                ),
                WorkedExampleStep(
                    step_latex=f"$y = {prod_latex} {c_part}$",
                    explanation_short="Multiply first, then combine with the constant term and pair as $(x\\ ;\\ y)$.",
                ),
            ]
            faded_prompt = r"$\text{Ordered pair}:\ \square$"
            faded_canonical = format_sa_coord(tx_int, ty_dec)
            faded_input_type = "coordinate"
        elif sv == "table_rearranged_eq_int":
            prompt_sa = (
                f"Use the Table Method to complete the table below for the equation ${eq_display}$.\n\n"
                f"{table_md}\n\n"
                f"Isolate $y$ first if needed, then calculate the missing range value $y$ when $x = {tx_int}$. "
                "Give your answer as a single number."
            )
            steps_sa = [
                f"Isolate $y$ on the left-hand side of ${eq_display}$:",
                f"${std_eq}$",
                f"Substitute $x = {tx_int}$ into ${std_eq}$:",
                f"$y = {m_sub_x} {c_part}$",
                f"$y = {prod_latex} {c_part}$",
                f"$y = {ty_latex}$",
            ]
            target_list = [ty_plain]
            modelled_steps = [
                WorkedExampleStep(
                    step_latex=f"${std_eq}$",
                    explanation_short=f"Isolate $y$ on the left-hand side of ${eq_display}$ before substituting.",
                ),
                WorkedExampleStep(
                    step_latex=f"$y = {prod_latex} {c_part}$",
                    explanation_short=f"Substitute $x = {tx_int}$ into ${std_eq}$ and simplify the product first.",
                ),
            ]
            faded_prompt = r"$y = \square$"
            faded_canonical = ty_plain
            faded_input_type = "numeric"
        else:
            prompt_sa = (
                f"Use the Table Method for the linear equation ${eq_display}$.\n\n"
                f"{table_md}\n\n"
                f"Calculate the missing output (range) value $y$ when $x = {tx_int}$. Give your answer as a single number."
            )
            steps_sa = [
                f"Substitute the domain value $x = {tx_int}$ into ${eq_display}$:",
                f"$y = {m_sub_x} {c_part}$",
                f"$y = {prod_latex} {c_part}$",
                f"$y = {ty_latex}$",
            ]
            target_list = [ty_plain]
            modelled_steps = [
                WorkedExampleStep(
                    step_latex=f"$y = {m_sub_x} {c_part}$",
                    explanation_short="Substitute the domain value $x$ in brackets into the linear equation.",
                ),
                WorkedExampleStep(
                    step_latex=f"$y = {prod_latex} {c_part}$",
                    explanation_short="Evaluate the product first, then add or subtract the constant term.",
                ),
            ]
            faded_prompt = r"$y = \square$"
            faded_canonical = ty_plain
            faded_input_type = "numeric"

        return {
            "prompt_sa": prompt_sa,
            "target_list": target_list,
            "steps_sa": steps_sa,
            "modelled_steps": modelled_steps,
            "faded_prompt": faded_prompt,
            "faded_canonical": faded_canonical,
            "faded_input_type": faded_input_type,
            "faded_options": None,
            "diagram_spec": diagram_spec,
        }

    # ---- KP 4a / 4b: Table Method for Fractional Gradients ----
    if task_id == "pfa_table_method_fraction":
        den: int = params["den"]
        xs = params["xs"]
        ys_full = params["ys_full"]
        miss_idx = params["miss_idx"]
        tx_int = int(params["target_x"])
        ty_dec = params["target_y"]
        eq_latex = params["eq_display"]
        ty_plain = _sa_plain_num(ty_dec)
        ty_latex = _sa_latex_num(ty_dec)

        ys_table = [None if i == miss_idx else ys_full[i] for i in range(len(xs))]
        table_md = _format_xy_markdown_table(xs, ys_table)

        if sv == "table_frac_missing_y":
            num: int = params["num"]
            c = params["c"]
            sign = "-" if num < 0 else ""
            frac_sub = f"{sign}\\dfrac{{{abs(num)}}}{{{den}}}({tx_int})"
            prod_int = (num * tx_int) // den
            c_part = f"+ {c}" if c > 0 else f"- {abs(c)}"
            prompt_sa = (
                f"The input–output table below uses multiples of the denominator ${den}$ for the linear equation ${eq_latex}$.\n\n"
                f"{table_md}\n\n"
                f"Calculate the missing range value $y$ when $x = {tx_int}$. Give your answer as a single integer."
            )
            steps_sa = [
                f"Substitute $x = {tx_int}$ (a multiple of ${den}$) into ${eq_latex}$:",
                f"$y = {frac_sub} {c_part}$",
                f"$y = {prod_int} {c_part}$",
                f"$y = {ty_latex}$",
            ]
            modelled_steps = [
                WorkedExampleStep(
                    step_latex=f"$y = {frac_sub} {c_part}$",
                    explanation_short=f"Substitute $x = {tx_int}$ (a multiple of the denominator ${den}$) so the fraction simplifies cleanly.",
                ),
                WorkedExampleStep(
                    step_latex=f"$y = {prod_int} {c_part}$",
                    explanation_short="Simplify the fraction first to get an integer, then add or subtract the constant term.",
                ),
            ]
            target_list = [ty_plain]
            faded_prompt = r"$y = \square$"
            faded_canonical = ty_plain
            faded_input_type = "numeric"
        else:
            b: int = params["b"]
            b_part = f"+ {b}" if b > 0 else f"- {abs(b)}"
            num_val = tx_int + b
            prompt_sa = (
                f"The input–output table below uses multiples of the denominator ${den}$ for the equation ${eq_latex}$.\n\n"
                f"{table_md}\n\n"
                f"Calculate the missing output when $x = {tx_int}$ and write the completed ordered pair in South African $(x\\ ;\\ y)$ form."
            )
            steps_sa = [
                f"Substitute $x = {tx_int}$ into ${eq_latex}$:",
                f"$y = \\dfrac{{{tx_int} {b_part}}}{{{den}}}$",
                f"$y = \\dfrac{{{num_val}}}{{{den}}}$",
                f"$y = {ty_latex}$",
                f"Write the completed ordered pair with $x$ first and $y$ second: ${_sa_coord_latex(tx_int, ty_dec)}$.",
            ]
            modelled_steps = [
                WorkedExampleStep(
                    step_latex=f"$y = \\dfrac{{{tx_int} {b_part}}}{{{den}}}$",
                    explanation_short="Substitute the domain value $x$ into the numerator first.",
                ),
                WorkedExampleStep(
                    step_latex=f"$y = \\dfrac{{{num_val}}}{{{den}}}$",
                    explanation_short=f"Divide by ${den}$ to find $y$, then pair $x$ and $y$ as $(x\\ ;\\ y)$.",
                ),
            ]
            target_list = [str(tx_int), ty_plain]
            faded_prompt = r"$\text{Ordered pair}:\ \square$"
            faded_canonical = format_sa_coord(tx_int, ty_dec)
            faded_input_type = "coordinate"

        return {
            "prompt_sa": prompt_sa,
            "target_list": target_list,
            "steps_sa": steps_sa,
            "modelled_steps": modelled_steps,
            "faded_prompt": faded_prompt,
            "faded_canonical": faded_canonical,
            "faded_input_type": faded_input_type,
            "faded_options": None,
            "diagram_spec": None,
        }

    # ---- KP 4c: Match Completed Table to Plotted Line (A, B, C) ----
    lines_mc: list[tuple[Decimal, int]] = params["lines_mc"]
    letters = params["letters"]
    t_letter = params["target_letter"]
    xs = params["xs"]
    ys_full = params["ys_full"]
    table_md = _format_xy_markdown_table(xs, ys_full)

    color_roles = ["primary", "secondary", "accent"]
    lines_spec = [
        (f"line_{letters[i].lower()}", lines_mc[i][0], lines_mc[i][1], letters[i], color_roles[i])
        for i in range(3)
    ]
    diagram_spec = _build_three_lines_diagram(
        lines_spec,
        alt_text="Cartesian plane showing three labelled straight lines A, B, and C.",
    )
    prompt_sa = (
        "The completed input–output table below represents one of the three straight lines ($A$, $B$, or $C$) "
        "plotted on the Cartesian plane.\n\n"
        f"{table_md}\n\n"
        "Which plotted straight line ($A$, $B$, or $C$) matches this table of values?"
    )
    p0_latex = _sa_coord_latex(xs[1], ys_full[1])
    p2_latex = _sa_coord_latex(xs[2], ys_full[2])
    steps_sa = [
        f"At $x = 0$, the table shows the line cuts the $y$-axis at ${p0_latex}$.",
        f"Check a second ordered pair from the table, ${p2_latex}$, to confirm the direction of the line.",
        f"Only Line ${t_letter}$ passes through every ordered pair in the table.",
    ]
    modelled_steps = [
        WorkedExampleStep(
            step_latex=f"Read the column where $x = 0$: the line must pass through ${p0_latex}$ on the $y$-axis.",
            explanation_short="Use the $x = 0$ column first to eliminate any line with a different $y$-intercept.",
        ),
        WorkedExampleStep(
            step_latex=f"Test a second ordered pair from the table: the matching line must also pass through ${p2_latex}$.",
            explanation_short="Identify which plotted line passes directly through both points.",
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

    # 0. Option B Sketching: Table Method
    if task_id == "pfa_sketch_table_method":
        x1, y1 = int(params["x1"]), int(params["y1"])
        x2, y2 = int(params["x2"]), int(params["y2"])
        correct_lbl = f"{_sa_coord_latex(x1, y1)}\\text{{ and }}{_sa_coord_latex(x2, y2)}"
        distractors = [
            f"{_sa_coord_latex(y1, x1)}\\text{{ and }}{_sa_coord_latex(y2, x2)}",
            f"{_sa_coord_latex(x1, -y1)}\\text{{ and }}{_sa_coord_latex(x2, y2)}",
            f"{_sa_coord_latex(x1, y1 + 1)}\\text{{ and }}{_sa_coord_latex(x2, y2 + 1)}",
            f"{_sa_coord_latex(x1, y1 - 1)}\\text{{ and }}{_sa_coord_latex(x2, y2)}",
        ]
        mc_options, correct_opt = build_mc_options(correct_lbl, distractors, rng, wrap_math=True)
        misconceptions[f"({y1} ; {x1}) | ({y2} ; {x2})"] = (
            "Check the order of your coordinates: always write the horizontal $x$-value first "
            "and the vertical $y$-value second in $(x\\ ;\\ y)$ form."
        )
        misconceptions[f"({x1} ; {-y1}) | ({x2} ; {-y2})"] = (
            "Check your negative signs carefully when substituting each $x$-value into the equation."
        )
        socratic_steps = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex=(
                    "Substitute each given $x$-value in brackets into the linear equation and simplify with one equals sign per line."
                ),
                expected_sub_answer_exprs=[f"({x1} ; {y1})", f"({x2} ; {y2})"],
                expected_arity=2,
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex=(
                    "Write each table point in South African $(x\\ ;\\ y)$ form with the horizontal input $x$ first and vertical output $y$ second."
                ),
                expected_sub_answer_exprs=[f"({x1} ; {y1})", f"({x2} ; {y2})"],
                expected_arity=2,
            ),
        ]
        return mc_options, correct_opt, misconceptions, socratic_steps

    # 1. Single-select MCQ: KP 2a/2b (Quadrant / Axis)
    if task_id == "pfa_identify_quadrant_or_axis":
        loc: str = params["target_location"]
        if sv == "identify_quadrant":
            choices = [
                ("A", "Quadrant I", "Quadrant I"),
                ("B", "Quadrant II", "Quadrant II"),
                ("C", "Quadrant III", "Quadrant III"),
                ("D", "Quadrant IV", "Quadrant IV"),
            ]
            mc_options = [
                MultipleChoiceOption(option_id=oid, label_sa_latex=lbl)
                for oid, _key, lbl in choices
            ]
            correct_letter = next(oid for oid, key, _lbl in choices if key == loc)
            for oid, _key, _lbl in choices:
                if oid != correct_letter:
                    misconceptions[oid] = (
                        "Check the signs of $x$ (positive right, negative left) and $y$ (positive up, negative down). "
                        "Quadrants are numbered I, II, III, IV anticlockwise from the top-right."
                    )
            hint1 = (
                "Check the sign of the first coordinate ($x$: left is negative, right is positive) "
                "and the sign of the second coordinate ($y$: down is negative, up is positive)."
            )
            hint2 = (
                "Match the sign pattern $(+\\ ;\\ +)$, $(-\\ ;\\ +)$, $(-\\ ;\\ -)$, or $(+\\ ;\\ -)$ "
                "moving anticlockwise from Quadrant I in the top-right."
            )
        else:
            choices = [
                ("A", "x-axis", "$x$-axis"),
                ("B", "y-axis", "$y$-axis"),
                ("C", "origin", "Origin $(0\\ ;\\ 0)$"),
                ("D", "Quadrant I", "Quadrant I"),
            ]
            mc_options = [
                MultipleChoiceOption(option_id=oid, label_sa_latex=lbl)
                for oid, _key, lbl in choices
            ]
            correct_letter = next(oid for oid, key, _lbl in choices if key == loc)
            for oid, _key, _lbl in choices:
                if oid != correct_letter:
                    misconceptions[oid] = (
                        "Remember: points on the $x$-axis have $y = 0$, points on the $y$-axis have $x = 0$, "
                        "and $(0\\ ;\\ 0)$ is the origin."
                    )
            hint1 = (
                "Check whether $x = 0$, $y = 0$, or both are zero. A point with a zero coordinate lies on an axis or at the origin, never inside a quadrant."
            )
            hint2 = (
                "Remember: $(a\\ ;\\ 0)$ lies on the horizontal $x$-axis, $(0\\ ;\\ b)$ lies on the vertical $y$-axis, and $(0\\ ;\\ 0)$ is the origin."
            )

        socratic_steps = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex=hint1,
                expected_sub_answer_exprs=[correct_letter],
                expected_arity=1,
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex=hint2,
                expected_sub_answer_exprs=[correct_letter],
                expected_arity=1,
            ),
        ]
        return mc_options, correct_letter, misconceptions, socratic_steps

    # 2. Single-select MCQ: KP 2c (Point A/B/C/D)
    if task_id == "pfa_identify_plotted_point":
        t_letter: str = params["target_letter"]
        pts: list[tuple[int, int]] = params["pts"]
        letters: list[str] = params["letters"]
        tx, ty = params["target_x"], params["target_y"]
        mc_options = [
            MultipleChoiceOption(option_id=ltr, label_sa_latex=f"Point ${ltr}$")
            for ltr in letters
        ]
        for idx, ltr in enumerate(letters):
            if ltr == t_letter:
                continue
            px, py = pts[idx]
            if px == ty and py == tx:
                misconceptions[ltr] = (
                    "That point has the $x$- and $y$-coordinates swapped! Always move horizontally ($x$) first and vertically ($y$) second."
                )
            else:
                misconceptions[ltr] = (
                    "Check the signs of $x$ (left is negative, right is positive) and $y$ (down is negative, up is positive)."
                )
        socratic_steps = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex=(
                    "Start at the origin $O(0\\ ;\\ 0)$. Use the first number ($x$) to move horizontally first, "
                    "then use the second number ($y$) to move vertically."
                ),
                expected_sub_answer_exprs=[t_letter],
                expected_arity=1,
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex=(
                    "Check the quadrant carefully: negative $x$ is to the left of the $y$-axis and negative $y$ is below the $x$-axis."
                ),
                expected_sub_answer_exprs=[t_letter],
                expected_arity=1,
            ),
        ]
        return mc_options, t_letter, misconceptions, socratic_steps

    # 3. Single-select MCQ: KP 4c (Match Table to Line A/B/C)
    if task_id == "pfa_match_table_to_line":
        t_letter = params["target_letter"]
        mc_options = [
            MultipleChoiceOption(option_id="A", label_sa_latex="Line $A$"),
            MultipleChoiceOption(option_id="B", label_sa_latex="Line $B$"),
            MultipleChoiceOption(option_id="C", label_sa_latex="Line $C$"),
            MultipleChoiceOption(option_id="D", label_sa_latex="None of the lines"),
        ]
        for opt_id in ("A", "B", "C", "D"):
            if opt_id != t_letter:
                misconceptions[opt_id] = (
                    "Test at least two ordered pairs $(x\\ ;\\ y)$ from the table on the graph, starting with the column where $x = 0$."
                )
        socratic_steps = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex=(
                    "Start with the column where $x = 0$ in the table to see where the matching line must cross the vertical $y$-axis."
                ),
                expected_sub_answer_exprs=[t_letter],
                expected_arity=1,
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex=(
                    "Test a second column $(x\\ ;\\ y)$ from the table to see which of the remaining lines passes directly through that point."
                ),
                expected_sub_answer_exprs=[t_letter],
                expected_arity=1,
            ),
        ]
        return mc_options, t_letter, misconceptions, socratic_steps

    # 4. Coordinate-pair tasks (arity 2): KP 1, KP 3 (ordered pair), KP 4b (single-fraction ordered pair)
    if sv in {
        "quadrant_point",
        "axis_or_origin_point",
        "table_to_ordered_pair_int",
        "table_frac_single_expr_pair",
    }:
        tx = int(params["target_x"])
        ty = int(params["target_y"])
        correct_lbl = _sa_coord_latex(tx, ty)
        distractor_pairs = [
            (ty, tx),
            (-tx, ty),
            (tx, -ty),
            (-tx, -ty),
            (tx + 1, ty),
            (tx, ty + 1),
            (1, 1),
            (-1, 0),
            (0, -1),
        ]
        distractor_strs = [_sa_coord_latex(px, py) for px, py in distractor_pairs]
        mc_options, correct_opt = build_mc_options(
            correct_lbl,
            distractor_strs,
            rng,
            wrap_math=True,
        )
        if tx != ty:
            swapped_msg = (
                "Check the order of your coordinates: always write the horizontal $x$-value (input) first "
                "and the vertical $y$-value (output) second in $(x\\ ;\\ y)$ form."
            )
            misconceptions[f"{ty};{tx}"] = swapped_msg
            misconceptions[f"({ty} ; {tx})"] = swapped_msg
        if tx != 0:
            misconceptions[f"{-tx};{ty}"] = (
                "Check the sign of your horizontal $x$-coordinate (left of the $y$-axis is negative, right is positive)."
            )
        if ty != 0:
            misconceptions[f"{tx};{-ty}"] = (
                "Check the sign of your vertical $y$-coordinate (below the $x$-axis is negative, above is positive)."
            )

        if sv in {"quadrant_point", "axis_or_origin_point"}:
            hint1 = (
                f"Locate point ${params['point_label']}$ on the grid. Start at $O(0\\ ;\\ 0)$ and read the "
                "horizontal $x$-value first, then the vertical $y$-value second."
            )
            hint2 = (
                "Write your answer in South African semicolon form $(x\\ ;\\ y)$, checking both signs carefully."
            )
        elif sv == "table_to_ordered_pair_int":
            hint1 = (
                "Substitute the given domain value $x$ in brackets into the linear equation to calculate $y$, "
                "then pair them in $(x\\ ;\\ y)$ form."
            )
            hint2 = (
                "Remember: the input $x$ goes first and the calculated output $y$ goes second, separated by a semicolon."
            )
        else:
            hint1 = (
                "Substitute the chosen multiple-of-denominator $x$-value into the numerator first, then divide by the denominator to find $y$."
            )
            hint2 = (
                "Write the completed ordered pair with $x$ first and $y$ second in South African $(x\\ ;\\ y)$ form."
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

    # 5. Single-value numeric tasks (arity 1): KP 3 (missing y / rearranged), KP 4a (fractional gradient)
    ans_dec: Decimal = params["ans_dec"]
    ans_plain: str = params["ans_display"]
    ans_latex = _sa_latex_num(ans_dec)
    tx_dec = dec(params["target_x"])
    c_dec = dec(params["c"])
    raw_distractors: list[Decimal] = [
        -ans_dec,
        ans_dec + dec(1),
        ans_dec - dec(1),
        ans_dec + dec(2),
        tx_dec,
        ans_dec - dec(2) * c_dec,
        c_dec,
    ]
    misconceptions[_sa_plain_num(-ans_dec)] = (
        "Check your sign carefully when multiplying by a negative number or combining the constant term."
    )
    misconceptions[_sa_plain_num(tx_dec)] = (
        "That is the input (domain) value $x$. Substitute $x$ into the equation to calculate the output (range) value $y$."
    )

    if sv == "table_rearranged_eq_int":
        hint1 = (
            "Isolate $y$ on the left-hand side first by moving the $x$-term to the right-hand side (flipping its sign)."
        )
        hint2 = (
            "Now substitute the given domain value $x$ in brackets into the isolated equation for $y$ and simplify with one equals sign per line."
        )
    elif sv == "table_frac_missing_y":
        hint1 = (
            "Substitute the given $x$-value (a multiple of the denominator) into the fractional term and simplify it to an integer first."
        )
        hint2 = (
            "After simplifying the fraction, add or subtract the constant term carefully (watching negative signs)."
        )
    else:
        hint1 = (
            "Substitute the given domain value $x$ in brackets into the linear rule and evaluate step by step."
        )
        hint2 = (
            "Multiply the gradient by $x$ first (watching negative signs), then add or subtract the constant term."
        )

    distractor_strs = [_sa_latex_num(d) for d in raw_distractors]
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
class CartesianCoordinatesTablesGenerator(QuestionGenerator):
    """Atomic micro-generator for gr9_pfa_014: The Cartesian Plane, Plotting Points, and the Table Method."""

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
        elif "ans_dec" in params:
            for delta in (dec(1), dec(-1), dec(2)):
                if len(misconceptions) >= 2:
                    break
                alt_key = _sa_plain_num(params["ans_dec"] + delta)
                if alt_key not in rendered["target_list"] and alt_key not in misconceptions:
                    misconceptions[alt_key] = (
                        "Double-check your substitution and arithmetic step by step with one equals sign per line."
                    )

        seed_params_safe: dict[str, Any] = {
            "ans_float": None,
            "target_x": None,
            "target_y": None,
        }
        for k, v in params.items():
            if isinstance(v, Decimal):
                seed_params_safe[k] = _sa_plain_num(v)
            elif isinstance(v, list) and v and isinstance(v[0], Decimal):
                seed_params_safe[k] = [_sa_plain_num(x) for x in v]
            elif isinstance(v, list) and v and isinstance(v[0], tuple) and isinstance(v[0][0], Decimal):
                seed_params_safe[k] = [(_sa_plain_num(a), b) for a, b in v]
            else:
                seed_params_safe[k] = v
        if "ans_dec" in params and len(rendered["target_list"]) == 1:
            seed_params_safe["ans_float"] = float(params["ans_dec"])
        if "target_x" in params and params["target_x"] is not None:
            seed_params_safe["target_x"] = float(params["target_x"])
        if "target_y" in params and params["target_y"] is not None:
            seed_params_safe["target_y"] = float(params["target_y"])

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
