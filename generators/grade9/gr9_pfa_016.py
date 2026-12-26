"""Standalone micro-generator for gr9_pfa_016: Gradient and Special Lines.

Covers a 4-KP Grade 9 CAPS mastery progression using the Stage 0 deterministic
Cartesian Plane Renderer (``kind: "cartesian"`` v1.0):
  - KP 1: Reading (x ; y) coordinates & calculating gradient from a straight-line graph
          (positive/negative integers and clean fractions; worked examples include
          gradient_triangle annotations with Δy rise and Δx run)
  - KP 2: Calculating gradient from two ordered pairs or a table of values
          (m = (y2 - y1) / (x2 - x1), modelling negative-coordinate subtraction)
  - KP 3: Special lines — horizontal (y = c, m = 0) and vertical (x = k, undefined gradient)
          across Cartesian graphs, ordered pairs, and tables of values
  - KP 4: Steepness, direction, and finding an unknown coordinate k (MOTS / HOTS)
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
from app.generators.spec_engine import load_node_spec, to_display_latex
from app.notation.ast_forms import RequiredASTForm

from generators.grade9._cartesian import (
    build_cartesian_spec,
    format_sa_coord,
    format_sa_linear_equation,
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

NODE_ID = "gr9_pfa_016"

_RULE_SUMMARY_BY_KP: dict[int, str] = {
    1: (
        "**Reading Coordinates and Calculating Gradient From a Straight-Line Graph:**\n"
        "1. Read each plotted point in South African $(x\\ ;\\ y)$ form: horizontal **$x$-value first**, vertical **$y$-value second**.\n"
        "2. Apply the gradient formula $m = \\dfrac{y_2 - y_1}{x_2 - x_1}$ (vertical rise $\\Delta y$ over horizontal run $\\Delta x$).\n"
        "3. Check direction: a line rising left-to-right has $m > 0$; a line falling left-to-right has $m < 0$."
    ),
    2: (
        "**Calculating Gradient From Two Points or a Table of Values:**\n"
        "1. In a table of values, each column gives one ordered pair $(x\\ ;\\ y)$ — take the input $x$-value (domain) first and the output $y$-value (range) second.\n"
        "2. Substitute $(x_1\\ ;\\ y_1)$ and $(x_2\\ ;\\ y_2)$ into $m = \\dfrac{y_2 - y_1}{x_2 - x_1}$, placing negative numbers in brackets when subtracting.\n"
        "3. Simplify completely as an integer, simplified fraction, or exact SA decimal comma."
    ),
    3: (
        "**Special Lines — Horizontal ($y = c$) and Vertical ($x = k$):**\n"
        "1. **Horizontal line:** Every point shares the same $y$-value $c$, so $\\Delta y = 0$, the gradient is $m = 0$, and the equation is $y = c$.\n"
        "2. **Vertical line:** Every point shares the same $x$-value $k$, so $\\Delta x = 0$, the gradient is **undefined** (division by $0$ is undefined), and the equation is $x = k$.\n"
        "3. Never confuse a gradient of $0$ (flat horizontal line) with an undefined gradient (upright vertical line)."
    ),
    4: (
        "**Steepness, Direction, and Finding an Unknown Coordinate:**\n"
        "1. Steepness depends on $|m|$: a larger absolute value $|m|$ means a steeper line, whether $m$ is positive or negative.\n"
        "2. To find an unknown coordinate $k$, substitute the known gradient $m$ and coordinates into $m = \\dfrac{y_2 - y_1}{x_2 - x_1}$ and solve step by step.\n"
        "3. Three points $A$, $B$, and $C$ lie on the same straight line (are collinear) when $m_{AB} = m_{BC}$."
    ),
}

_TIER_SLOTS: dict[int, list[tuple[str, str]]] = {
    1: [
        ("pfa_gradient_from_graph", "graph_grad_pos_int"),
        ("pfa_gradient_from_graph", "graph_grad_neg_int"),
        ("pfa_gradient_from_graph", "graph_grad_frac"),
    ],
    2: [
        ("pfa_gradient_from_points_or_table", "two_points_int"),
        ("pfa_gradient_from_points_or_table", "two_points_frac"),
        ("pfa_gradient_from_points_or_table", "table_of_values"),
    ],
    3: [
        ("pfa_special_lines_horiz_vert", "horiz_graph_grad"),
        ("pfa_special_lines_horiz_vert", "vert_graph_grad"),
        ("pfa_special_lines_horiz_vert", "horiz_points_eq"),
        ("pfa_special_lines_horiz_vert", "vert_points_eq"),
        ("pfa_special_lines_horiz_vert", "special_table_grad"),
    ],
    4: [
        ("pfa_gradient_unknown_and_steepness", "unknown_y2"),
        ("pfa_gradient_unknown_and_steepness", "unknown_x2"),
        ("pfa_gradient_unknown_and_steepness", "compare_steepness_graph"),
        ("pfa_gradient_unknown_and_steepness", "collinear_unknown_y"),
    ],
}


# ---------------------------------------------------------------------------
# Formatting Helpers (Decimal + Fraction, Zero Raw Python round())
# ---------------------------------------------------------------------------


def _frac_to_plain(frac: Fraction) -> str:
    """Format a simplified Fraction as an exact plain answer ('2', '-3', '-1/2', '2/3')."""
    if frac.denominator == 1:
        return str(frac.numerator)
    return f"{frac.numerator}/{frac.denominator}"


def _frac_to_latex(frac: Fraction) -> str:
    """Format a simplified Fraction in clean LaTeX math mode."""
    if frac.denominator == 1:
        return str(frac.numerator)
    if frac.numerator < 0:
        return f"-\\dfrac{{{abs(frac.numerator)}}}{{{frac.denominator}}}"
    return f"\\dfrac{{{frac.numerator}}}{{{frac.denominator}}}"


def _frac_to_sa_decimal_or_none(frac: Fraction) -> str | None:
    """Return SA decimal-comma representation if frac terminates in <= 2 decimal places."""
    if frac.denominator in (2, 4, 5):
        val = dec(frac.numerator) / dec(frac.denominator)
        return format_sa_number(val, max_decimals=2)
    return None


def _sub_expr(a: int, b: int) -> str:
    """Format ``a - b`` with explicit brackets around negative ``b`` (e.g., ``4 - (-2)``)."""
    return f"{a} - ({b})" if b < 0 else f"{a} - {b}"


def _format_table_markdown(xs: list[int], ys: list[int]) -> str:
    """Format a compact 4-column Markdown table of (x ; y) values."""
    x_cells = " | ".join(f"${v}$" for v in xs)
    y_cells = " | ".join(f"${v}$" for v in ys)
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


# ---------------------------------------------------------------------------
# Precomputed Deterministic Parameter Pools (Non-Degenerate & Validated)
# ---------------------------------------------------------------------------


def _build_kp1_graph_pools() -> tuple[
    list[tuple[int, int, int, int, Fraction]],
    list[tuple[int, int, int, int, Fraction]],
    list[tuple[int, int, int, int, Fraction]],
]:
    pos_int: list[tuple[int, int, int, int, Fraction]] = []
    neg_int: list[tuple[int, int, int, int, Fraction]] = []
    frac_pool: list[tuple[int, int, int, int, Fraction]] = []
    allowed_fracs = {
        Fraction(-3, 2),
        Fraction(-1, 2),
        Fraction(1, 2),
        Fraction(3, 2),
        Fraction(-2, 3),
        Fraction(2, 3),
    }

    for x1 in range(-4, 2):
        for x2 in range(x1 + 2, 5):
            for y1 in range(-4, 5):
                for y2 in range(-4, 5):
                    if y1 == y2:
                        continue
                    # Exclude lesson.md Worked Examples 1 & 2 exact pairs
                    if (x1, y1, x2, y2) in {(-1, -2, 2, 4), (-2, 3, 2, 1)}:
                        continue
                    dx = x2 - x1
                    dy = y2 - y1
                    m = Fraction(dy, dx)
                    # Require points to span across quadrants or clear separation
                    if dx > 6 or abs(dy) > 7:
                        continue
                    if m.denominator == 1 and m in (Fraction(1), Fraction(2), Fraction(3)):
                        if x1 < 0 < x2 or y1 < 0 < y2:
                            pos_int.append((x1, y1, x2, y2, m))
                    elif m.denominator == 1 and m in (Fraction(-1), Fraction(-2), Fraction(-3)):
                        if x1 < 0 < x2 or y2 < 0 < y1:
                            neg_int.append((x1, y1, x2, y2, m))
                    elif m in allowed_fracs and abs(dy) >= 2:
                        frac_pool.append((x1, y1, x2, y2, m))

    return pos_int, neg_int, frac_pool


_KP1_POS_INT_POOL, _KP1_NEG_INT_POOL, _KP1_FRAC_POOL = _build_kp1_graph_pools()


def _build_kp2_pools() -> tuple[
    list[tuple[int, int, int, int, Fraction]],
    list[tuple[int, int, int, int, Fraction]],
    list[tuple[list[int], list[int], Fraction]],
]:
    pts_int: list[tuple[int, int, int, int, Fraction]] = []
    pts_frac: list[tuple[int, int, int, int, Fraction]] = []
    allowed_fracs = {
        Fraction(-3, 2),
        Fraction(-1, 2),
        Fraction(1, 2),
        Fraction(3, 2),
        Fraction(-2, 3),
        Fraction(2, 3),
    }

    for x1 in range(-6, 5):
        for x2 in range(x1 + 2, 7):
            for y1 in range(-8, 9):
                for y2 in range(-8, 9):
                    if y1 == y2:
                        continue
                    if not (x1 < 0 or y1 < 0 or x2 < 0 or y2 < 0):
                        continue
                    m = Fraction(y2 - y1, x2 - x1)
                    if m.denominator == 1 and m in (
                        Fraction(-4),
                        Fraction(-3),
                        Fraction(-2),
                        Fraction(-1),
                        Fraction(1),
                        Fraction(2),
                        Fraction(3),
                        Fraction(4),
                    ):
                        if len(pts_int) < 180 and (x1 < 0 and (y1 < 0 or y2 < 0)):
                            pts_int.append((x1, y1, x2, y2, m))
                    elif m in allowed_fracs and len(pts_frac) < 180:
                        if x1 < 0 or y1 < 0:
                            pts_frac.append((x1, y1, x2, y2, m))

    tables: list[tuple[list[int], list[int], Fraction]] = []
    for m_num, m_den in (
        (-3, 1),
        (-2, 1),
        (-1, 1),
        (1, 1),
        (2, 1),
        (3, 1),
        (-1, 2),
        (1, 2),
        (-3, 2),
        (3, 2),
    ):
        step_x = m_den if m_den > 1 else 2
        m = Fraction(m_num, m_den)
        for x0 in (-4, -2, -1, 0):
            for c in (-5, -3, -2, -1, 1, 2, 4, 5):
                if m == Fraction(-2) and c == 3 and x0 == -2:
                    continue  # Exclude lesson.md Worked Example 3
                xs = [x0 + i * step_x for i in range(4)]
                ys_frac = [m * x + c for x in xs]
                if all(yf.denominator == 1 and abs(yf.numerator) <= 15 for yf in ys_frac):
                    tables.append((xs, [yf.numerator for yf in ys_frac], m))

    return pts_int, pts_frac, tables


_KP2_INT_POOL, _KP2_FRAC_POOL, _KP2_TABLE_POOL = _build_kp2_pools()

_KP3_HORIZ_POOL: list[tuple[int, int, int]] = [
    (x1, x2, c)
    for c in (-4, -3, -2, -1, 1, 2, 3, 4)
    for x1 in (-4, -3, -2, -1)
    for x2 in (1, 2, 3, 4)
    if not (c == 3 and x1 == -3 and x2 == 2)
]

_KP3_VERT_POOL: list[tuple[int, int, int]] = [
    (k, y1, y2)
    for k in (-4, -3, -2, -1, 1, 2, 3, 4)
    for y1 in (-4, -3, -2, -1)
    for y2 in (1, 2, 3, 4)
    if not (k == -2 and y1 == -3 and y2 == 2)
]

_KP3_TABLE_POOL: list[tuple[str, list[int], list[int], int]] = [
    ("horiz", [-3, -1, 1, 3], [c, c, c, c], c) for c in (-5, -4, -2, -1, 1, 2, 4, 5)
] + [
    ("vert", [k, k, k, k], [-3, -1, 2, 4], k) for k in (-5, -4, -3, -1, 1, 2, 3, 5)
]


def _build_kp4_pools() -> tuple[
    list[tuple[int, int, int, int, int]],
    list[tuple[int, int, int, int, int]],
    list[tuple[tuple[int, int, int, int, int], tuple[int, int, int, int, int], str, int]],
    list[tuple[int, int, int, int, int, int, int]],
]:
    # unknown_y2: (x1, y1, x2, m, k=y2)
    unk_y2: list[tuple[int, int, int, int, int]] = []
    for x1 in (-3, -2, -1, 1, 2):
        for dx in (2, 3, 4):
            x2 = x1 + dx
            for y1 in (-4, -2, -1, 1, 2, 3):
                for m in (-3, -2, -1, 1, 2, 3):
                    k = y1 + m * dx
                    if abs(k) <= 14 and not (x1 == 1 and y1 == 2 and x2 == 4 and m == 3):
                        unk_y2.append((x1, y1, x2, m, k))

    # unknown_x2: (x1, y1, y2, m, k=x2)
    unk_x2: list[tuple[int, int, int, int, int]] = []
    for x1 in (-4, -3, -2, -1, 0, 1, 2):
        for dx in (-4, -3, -2, 2, 3, 4):
            k = x1 + dx
            if abs(k) > 8 or k == x1:
                continue
            for y1 in (-4, -2, -1, 1, 2, 3):
                for m in (-3, -2, 2, 3):
                    y2 = y1 + m * dx
                    if abs(y2) <= 12:
                        unk_x2.append((x1, y1, y2, m, k))

    # compare_steepness_graph: two lines (m_a, c_a) vs (m_b, c_b) with |m_a| != |m_b|
    steep_pairs: list[
        tuple[tuple[int, int, int, int, int], tuple[int, int, int, int, int], str, int]
    ] = [
        # (ax1, ay1, ax2, ay2, ma), (bx1, by1, bx2, by2, mb), steeper_name, steeper_m
        ((-1, -2, 1, 4, 3), (-2, 2, 2, -2, -1), "Line A", 3),
        ((-2, 2, 2, -2, -1), (-1, 4, 1, -2, -3), "Line B", -3),
        ((-2, -3, 2, 1, 1), (-1, 3, 1, -3, -3), "Line B", -3),
        ((-1, -4, 1, 2, 3), (-3, -1, 3, 5, 1), "Line A", 3),
        ((-2, -4, 1, 2, 2), (-3, 2, 3, -4, -1), "Line A", 2),
        ((-3, -2, 3, 4, 1), (-1, 4, 2, -2, -2), "Line B", -2),
        ((-2, 4, 1, -2, -2), (-2, -1, 2, 3, 1), "Line A", -2),
        ((-2, 1, 2, -3, -1), (-1, -3, 1, 3, 3), "Line B", 3),
        ((-1, 2, 1, -4, -3), (-3, -4, 3, 2, 1), "Line A", -3),
        ((-2, -2, 2, 2, 1), (-2, 5, 1, -1, -2), "Line B", -2),
        ((-1, -3, 2, 3, 2), (-3, 4, 3, -2, -1), "Line A", 2),
        ((-3, 1, 3, -5, -1), (-1, -4, 2, 2, 2), "Line B", 2),
    ]

    # collinear_unknown_y: A(x1, y1), B(x2, y2), C(x3, k) on same line with gradient m
    collinear: list[tuple[int, int, int, int, int, int, int]] = []
    for x1 in (-3, -2, -1, 0):
        for d1 in (2, 3):
            for d2 in (2, 3):
                x2 = x1 + d1
                x3 = x2 + d2
                for y1 in (-4, -2, -1, 1, 2):
                    for m in (-3, -2, -1, 1, 2, 3):
                        y2 = y1 + m * d1
                        k = y1 + m * (d1 + d2)
                        if abs(y2) <= 10 and abs(k) <= 15:
                            collinear.append((x1, y1, x2, y2, x3, m, k))

    return unk_y2, unk_x2, steep_pairs, collinear


_KP4_UNK_Y2_POOL, _KP4_UNK_X2_POOL, _KP4_STEEP_POOL, _KP4_COLLINEAR_POOL = _build_kp4_pools()


# ---------------------------------------------------------------------------
# Deterministic Pool Selection Helpers
# ---------------------------------------------------------------------------


def _select_cycled_slot(
    cognitive_level: int,
    seed: int | None,
    rng: random.Random,
) -> tuple[str, str]:
    lvl = max(1, min(4, int(cognitive_level)))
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
# Validated Deterministic Cartesian Diagram Builders (Cached)
# ---------------------------------------------------------------------------


@lru_cache(maxsize=512)
def _build_two_point_gradient_diagram_cached(
    x1: int,
    y1: int,
    x2: int,
    y2: int,
    show_coords: bool,
    include_triangle: bool,
) -> dict[str, Any]:
    """Cached builder for a validated Cartesian straight-line gradient diagram."""
    max_abs = max(abs(x1), abs(x2), abs(y1), abs(y2))
    if max_abs <= 4:
        bound = 5
        step = 1
    else:
        bound = max(6, max_abs + 2)
        if bound % 2 != 0:
            bound += 1
        step = 2

    domain = {
        "xMin": -bound,
        "xMax": bound,
        "yMin": -bound,
        "yMax": bound,
        "xStep": step,
        "yStep": step,
    }
    axes = _make_axes_config(x_tick_step=step, y_tick_step=step)
    lines = [
        make_cartesian_line(
            "line_main",
            domain=domain,
            points=((float(x1), float(y1)), (float(x2), float(y2))),
            style="solid",
            color_role="primary",
            arrows=True,
            highlight_id="line_main",
        )
    ]
    points = [
        make_cartesian_point(
            "pt_a",
            x1,
            y1,
            prefix="A",
            show_coords=show_coords,
            marker="filled",
            color_role="primary",
            highlight_id="pt_a",
        ),
        make_cartesian_point(
            "pt_b",
            x2,
            y2,
            prefix="B",
            show_coords=show_coords,
            marker="filled",
            color_role="secondary",
            highlight_id="pt_b",
        ),
    ]
    annotations = (
        [
            make_gradient_triangle(
                "tri_grad",
                (x1, y1),
                (x2, y2),
                corner="horizontal_first",
                highlight_id="grad_tri",
            )
        ]
        if include_triangle
        else []
    )
    if show_coords:
        alt_text = (
            f"Cartesian plane showing a straight line through A{format_sa_coord(x1, y1)} "
            f"and B{format_sa_coord(x2, y2)} with a gradient triangle showing Δx and Δy."
        )
    else:
        alt_text = (
            "Cartesian plane showing a straight line with two marked grid points A and B "
            "for reading coordinates and calculating the gradient."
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
        raise ValueError(f"Invalid gradient Cartesian spec in {NODE_ID}: {errors}")
    return spec


def _build_two_point_gradient_diagram(
    x1: int,
    y1: int,
    x2: int,
    y2: int,
    *,
    show_coords: bool,
    include_triangle: bool,
) -> dict[str, Any]:
    return copy.deepcopy(
        _build_two_point_gradient_diagram_cached(
            x1, y1, x2, y2, show_coords, include_triangle
        )
    )


@lru_cache(maxsize=256)
def _build_special_line_diagram_cached(
    orientation: str,
    const_val: int,
    a_other: int,
    b_other: int,
    show_coords: bool,
    show_eq_label: bool,
) -> dict[str, Any]:
    """Cached builder for horizontal (y = c) or vertical (x = k) Cartesian diagram."""
    domain = {
        "xMin": -5,
        "xMax": 5,
        "yMin": -5,
        "yMax": 5,
        "xStep": 1,
        "yStep": 1,
    }
    axes = _make_axes_config(x_tick_step=1, y_tick_step=1)

    if orientation == "horiz":
        eq_label = format_sa_linear_equation(slope=0, y_intercept=const_val)
        lines = [
            make_cartesian_line(
                "line_special",
                domain=domain,
                slope=0,
                y_intercept=const_val,
                label=eq_label if show_eq_label else None,
                style="solid",
                color_role="primary",
                arrows=True,
                highlight_id="line_special",
            )
        ]
        points = [
            make_cartesian_point(
                "pt_a",
                a_other,
                const_val,
                prefix="A",
                show_coords=show_coords,
                color_role="primary",
                highlight_id="pt_a",
            ),
            make_cartesian_point(
                "pt_b",
                b_other,
                const_val,
                prefix="B",
                show_coords=show_coords,
                color_role="secondary",
                highlight_id="pt_b",
            ),
        ]
        alt_text = (
            f"Cartesian plane showing a horizontal straight line parallel to the x-axis "
            f"passing through points A and B at constant y-value {const_val}."
        )
    else:
        eq_label = format_sa_linear_equation(vertical_x=const_val)
        lines = [
            make_cartesian_line(
                "line_special",
                domain=domain,
                vertical_x=const_val,
                label=eq_label if show_eq_label else None,
                style="solid",
                color_role="secondary",
                arrows=True,
                highlight_id="line_special",
            )
        ]
        points = [
            make_cartesian_point(
                "pt_a",
                const_val,
                a_other,
                prefix="P",
                show_coords=show_coords,
                color_role="primary",
                highlight_id="pt_a",
            ),
            make_cartesian_point(
                "pt_b",
                const_val,
                b_other,
                prefix="Q",
                show_coords=show_coords,
                color_role="secondary",
                highlight_id="pt_b",
            ),
        ]
        alt_text = (
            f"Cartesian plane showing a vertical straight line parallel to the y-axis "
            f"passing through points P and Q at constant x-value {const_val}."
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
        raise ValueError(f"Invalid special-line Cartesian spec in {NODE_ID}: {errors}")
    return spec


def _build_special_line_diagram(
    orientation: str,
    const_val: int,
    a_other: int,
    b_other: int,
    *,
    show_coords: bool,
    show_eq_label: bool,
) -> dict[str, Any]:
    return copy.deepcopy(
        _build_special_line_diagram_cached(
            orientation, const_val, a_other, b_other, show_coords, show_eq_label
        )
    )


@lru_cache(maxsize=128)
def _build_steepness_comparison_diagram_cached(
    ax1: int,
    ay1: int,
    ax2: int,
    ay2: int,
    bx1: int,
    by1: int,
    bx2: int,
    by2: int,
    show_coords: bool,
) -> dict[str, Any]:
    """Cached builder for two straight lines on one Cartesian plane (steepness comparison)."""
    domain = {
        "xMin": -5,
        "xMax": 5,
        "yMin": -6,
        "yMax": 6,
        "xStep": 1,
        "yStep": 2,
    }
    axes = _make_axes_config(x_tick_step=1, y_tick_step=2)
    lines = [
        make_cartesian_line(
            "line_a",
            domain=domain,
            points=((float(ax1), float(ay1)), (float(ax2), float(ay2))),
            label="Line A",
            style="solid",
            color_role="primary",
            arrows=True,
            highlight_id="line_a",
        ),
        make_cartesian_line(
            "line_b",
            domain=domain,
            points=((float(bx1), float(by1)), (float(bx2), float(by2))),
            label="Line B",
            style="solid",
            color_role="secondary",
            arrows=True,
            highlight_id="line_b",
        ),
    ]
    points = [
        make_cartesian_point(
            "pt_a1", ax1, ay1, show_coords=show_coords, color_role="primary", highlight_id="line_a"
        ),
        make_cartesian_point(
            "pt_a2", ax2, ay2, show_coords=show_coords, color_role="primary", highlight_id="line_a"
        ),
        make_cartesian_point(
            "pt_b1", bx1, by1, show_coords=show_coords, color_role="secondary", highlight_id="line_b"
        ),
        make_cartesian_point(
            "pt_b2", bx2, by2, show_coords=show_coords, color_role="secondary", highlight_id="line_b"
        ),
    ]
    spec = build_cartesian_spec(
        domain=domain,
        axes=axes,
        lines=lines,
        points=points,
        alt_text=(
            "Cartesian plane showing two straight lines labelled Line A and Line B with "
            "marked grid points to compare steepness and calculate gradients."
        ),
    )
    errors = validate_cartesian_spec(spec)
    if errors:
        raise ValueError(f"Invalid steepness comparison Cartesian spec in {NODE_ID}: {errors}")
    return spec


def _build_steepness_comparison_diagram(
    line_a: tuple[int, int, int, int, int],
    line_b: tuple[int, int, int, int, int],
    *,
    show_coords: bool,
) -> dict[str, Any]:
    ax1, ay1, ax2, ay2, _ = line_a
    bx1, by1, bx2, by2, _ = line_b
    return copy.deepcopy(
        _build_steepness_comparison_diagram_cached(
            ax1, ay1, ax2, ay2, bx1, by1, bx2, by2, show_coords
        )
    )


# ---------------------------------------------------------------------------
# Parameter Sampling for All 4 KPs
# ---------------------------------------------------------------------------


def _sample_kp1_params(
    sub_variant: str,
    seed: int | None,
    rng: random.Random,
) -> dict[str, Any]:
    if sub_variant == "graph_grad_pos_int":
        x1, y1, x2, y2, m = _pick_from_pool(_KP1_POS_INT_POOL, seed, rng, salt=101)
    elif sub_variant == "graph_grad_neg_int":
        x1, y1, x2, y2, m = _pick_from_pool(_KP1_NEG_INT_POOL, seed, rng, salt=107)
    else:
        x1, y1, x2, y2, m = _pick_from_pool(_KP1_FRAC_POOL, seed, rng, salt=113)

    inv_m = Fraction(x2 - x1, y2 - y1)
    return {
        "x1": x1,
        "y1": y1,
        "x2": x2,
        "y2": y2,
        "m_frac": m,
        "inv_frac": inv_m,
        "ans_display": _frac_to_plain(m),
        "sub_variant": sub_variant,
    }


def _sample_kp2_params(
    sub_variant: str,
    seed: int | None,
    rng: random.Random,
) -> dict[str, Any]:
    if sub_variant == "two_points_int":
        x1, y1, x2, y2, m = _pick_from_pool(_KP2_INT_POOL, seed, rng, salt=201)
        inv_m = Fraction(x2 - x1, y2 - y1)
        return {
            "x1": x1,
            "y1": y1,
            "x2": x2,
            "y2": y2,
            "m_frac": m,
            "inv_frac": inv_m,
            "ans_display": _frac_to_plain(m),
            "sub_variant": sub_variant,
        }
    if sub_variant == "two_points_frac":
        x1, y1, x2, y2, m = _pick_from_pool(_KP2_FRAC_POOL, seed, rng, salt=207)
        inv_m = Fraction(x2 - x1, y2 - y1)
        return {
            "x1": x1,
            "y1": y1,
            "x2": x2,
            "y2": y2,
            "m_frac": m,
            "inv_frac": inv_m,
            "ans_display": _frac_to_plain(m),
            "sub_variant": sub_variant,
        }

    xs, ys, m = _pick_from_pool(_KP2_TABLE_POOL, seed, rng, salt=213)
    x1, y1 = xs[0], ys[0]
    x2, y2 = xs[2], ys[2]
    inv_m = Fraction(x2 - x1, y2 - y1)
    return {
        "xs": xs,
        "ys": ys,
        "x1": x1,
        "y1": y1,
        "x2": x2,
        "y2": y2,
        "m_frac": m,
        "inv_frac": inv_m,
        "ans_display": _frac_to_plain(m),
        "sub_variant": sub_variant,
    }


def _sample_kp3_params(
    sub_variant: str,
    seed: int | None,
    rng: random.Random,
) -> dict[str, Any]:
    if sub_variant == "horiz_graph_grad":
        x1, x2, c = _pick_from_pool(_KP3_HORIZ_POOL, seed, rng, salt=301)
        return {
            "orientation": "horiz",
            "const_val": c,
            "a_other": x1,
            "b_other": x2,
            "ans_display": "0",
            "sub_variant": sub_variant,
        }
    if sub_variant == "vert_graph_grad":
        k, y1, y2 = _pick_from_pool(_KP3_VERT_POOL, seed, rng, salt=307)
        return {
            "orientation": "vert",
            "const_val": k,
            "a_other": y1,
            "b_other": y2,
            "ans_display": "undefined",
            "sub_variant": sub_variant,
        }
    if sub_variant == "horiz_points_eq":
        x1, x2, c = _pick_from_pool(_KP3_HORIZ_POOL, seed, rng, salt=311)
        return {
            "orientation": "horiz",
            "const_val": c,
            "a_other": x1,
            "b_other": x2,
            "ans_display": f"y = {c}",
            "sub_variant": sub_variant,
        }
    if sub_variant == "vert_points_eq":
        k, y1, y2 = _pick_from_pool(_KP3_VERT_POOL, seed, rng, salt=317)
        return {
            "orientation": "vert",
            "const_val": k,
            "a_other": y1,
            "b_other": y2,
            "ans_display": f"x = {k}",
            "sub_variant": sub_variant,
        }

    orientation, xs, ys, const_val = _pick_from_pool(_KP3_TABLE_POOL, seed, rng, salt=323)
    return {
        "orientation": orientation,
        "xs": xs,
        "ys": ys,
        "const_val": const_val,
        "ans_display": "0" if orientation == "horiz" else "undefined",
        "sub_variant": sub_variant,
    }


def _sample_kp4_params(
    sub_variant: str,
    seed: int | None,
    rng: random.Random,
) -> dict[str, Any]:
    if sub_variant == "unknown_y2":
        x1, y1, x2, m, k = _pick_from_pool(_KP4_UNK_Y2_POOL, seed, rng, salt=401)
        return {
            "x1": x1,
            "y1": y1,
            "x2": x2,
            "m": m,
            "k": k,
            "ans_display": str(k),
            "sub_variant": sub_variant,
        }
    if sub_variant == "unknown_x2":
        x1, y1, y2, m, k = _pick_from_pool(_KP4_UNK_X2_POOL, seed, rng, salt=407)
        return {
            "x1": x1,
            "y1": y1,
            "y2": y2,
            "m": m,
            "k": k,
            "ans_display": str(k),
            "sub_variant": sub_variant,
        }
    if sub_variant == "compare_steepness_graph":
        line_a, line_b, steeper_name, steeper_m = _pick_from_pool(
            _KP4_STEEP_POOL, seed, rng, salt=413
        )
        return {
            "line_a": line_a,
            "line_b": line_b,
            "steeper_name": steeper_name,
            "steeper_m": steeper_m,
            "ans_display": str(steeper_m),
            "sub_variant": sub_variant,
        }

    x1, y1, x2, y2, x3, m, k = _pick_from_pool(_KP4_COLLINEAR_POOL, seed, rng, salt=419)
    return {
        "x1": x1,
        "y1": y1,
        "x2": x2,
        "y2": y2,
        "x3": x3,
        "m": m,
        "k": k,
        "ans_display": str(k),
        "sub_variant": sub_variant,
    }


def _sample_params(
    task_id: str,
    sub_variant: str,
    seed: int | None,
    rng: random.Random,
) -> dict[str, Any]:
    if task_id == "pfa_gradient_from_graph":
        return _sample_kp1_params(sub_variant, seed, rng)
    if task_id == "pfa_gradient_from_points_or_table":
        return _sample_kp2_params(sub_variant, seed, rng)
    if task_id == "pfa_special_lines_horiz_vert":
        return _sample_kp3_params(sub_variant, seed, rng)
    if task_id == "pfa_gradient_unknown_and_steepness":
        return _sample_kp4_params(sub_variant, seed, rng)
    raise ValueError(f"Unsupported task_id '{task_id}' in {NODE_ID}")


# ---------------------------------------------------------------------------
# Problem Rendering (Prompts, Steps, Worked Examples, Diagrams)
# ---------------------------------------------------------------------------


def _render_problem_parts(
    task_id: str,
    params: dict[str, Any],
    *,
    is_worked_example: bool = False,
) -> dict[str, Any]:
    sub_variant = params["sub_variant"]

    # ---- KP 1: Reading Coordinates & Calculating Gradient From a Graph ----
    if task_id == "pfa_gradient_from_graph":
        x1, y1, x2, y2 = params["x1"], params["y1"], params["x2"], params["y2"]
        m_frac: Fraction = params["m_frac"]
        dy, dx = y2 - y1, x2 - x1
        ans_plain = params["ans_display"]
        ans_latex = _frac_to_latex(m_frac)
        sa_dec = _frac_to_sa_decimal_or_none(m_frac)

        if is_worked_example:
            prompt_sa = (
                f"Use the straight-line graph below passing through $A({x1}\\ ;\\ {y1})$ and "
                f"$B({x2}\\ ;\\ {y2})$ (reading horizontal $x$ first, vertical $y$ second) "
                "to calculate the gradient $m$."
            )
        elif sub_variant == "graph_grad_pos_int":
            prompt_sa = (
                "Read the coordinates of points $A$ and $B$ from the straight-line graph below "
                "(horizontal $x$-value first, vertical $y$-value second) and calculate the gradient $m$ of the line. "
                "Give your answer as an integer."
            )
        elif sub_variant == "graph_grad_neg_int":
            prompt_sa = (
                "Points $A$ and $B$ lie on the straight line shown on the Cartesian plane below. "
                "Read each coordinate pair in $(x\\ ;\\ y)$ order ($x$ first, $y$ second) and determine the gradient $m$."
            )
        else:
            prompt_sa = (
                "Use the marked grid points $A$ and $B$ on the straight-line graph below "
                "(horizontal $x$ first, vertical $y$ second) to find the gradient $m$. "
                "Give your answer as a simplified fraction (for example, $-1/2$) "
                "or a terminating decimal using a decimal comma (for example, $-0{,}5$)."
            )
        steps_sa = [
            f"Read each point in South African $(x\\ ;\\ y)$ form (horizontal $x$ first, vertical $y$ second): $A({x1}\\ ;\\ {y1})$ and $B({x2}\\ ;\\ {y2})$.",
            "$m = \\dfrac{y_2 - y_1}{x_2 - x_1}$",
            f"$m = \\dfrac{{{_sub_expr(y2, y1)}}}{{{_sub_expr(x2, x1)}}}$",
            f"$m = \\dfrac{{{dy}}}{{{dx}}}$",
            f"$m = {ans_latex}$",
        ]
        if sa_dec is not None:
            steps_sa.append(f"$m = {sa_dec.replace(',', '{,}')}$")

        modelled_steps = [
            WorkedExampleStep(
                step_latex=f"Read horizontal $x$ first, vertical $y$ second: $A({x1}\\ ;\\ {y1})$ and $B({x2}\\ ;\\ {y2})$.",
                explanation_short="Always read the horizontal $x$-coordinate first and the vertical $y$-coordinate second.",
                active_highlight_ids=["pt_a", "pt_b"],
            ),
            WorkedExampleStep(
                step_latex=f"$m = \\dfrac{{{_sub_expr(y2, y1)}}}{{{_sub_expr(x2, x1)}}}$",
                explanation_short="Substitute vertical rise $\\Delta y$ into the numerator and horizontal run $\\Delta x$ into the denominator.",
                active_highlight_ids=["grad_tri"],
            ),
        ]
        diagram_spec = _build_two_point_gradient_diagram(
            x1,
            y1,
            x2,
            y2,
            show_coords=is_worked_example,
            include_triangle=is_worked_example,
        )
        return {
            "prompt_sa": prompt_sa,
            "target_list": [ans_plain],
            "steps_sa": steps_sa,
            "modelled_steps": modelled_steps,
            "faded_prompt": r"$m = \square$",
            "faded_canonical": ans_plain,
            "diagram_spec": diagram_spec,
        }

    # ---- KP 2: Gradient From Two Ordered Pairs or Table of Values ----
    if task_id == "pfa_gradient_from_points_or_table":
        x1, y1, x2, y2 = params["x1"], params["y1"], params["x2"], params["y2"]
        m_frac = params["m_frac"]
        dy, dx = y2 - y1, x2 - x1
        ans_plain = params["ans_display"]
        ans_latex = _frac_to_latex(m_frac)
        sa_dec = _frac_to_sa_decimal_or_none(m_frac)

        if sub_variant == "table_of_values":
            table_md = _format_table_markdown(params["xs"], params["ys"])
            prompt_sa = (
                "The table below shows input ($x$-values) and output ($y$-values) for a straight line. "
                "Choose two ordered pairs $(x\\ ;\\ y)$ — horizontal $x$-value first, vertical $y$-value second — "
                "and calculate the gradient $m$. Give your answer as an integer, a simplified fraction, "
                "or a terminating decimal with a decimal comma.\n\n"
                f"{table_md}"
            )
            step1_text = (
                f"Extract two ordered pairs $(x\\ ;\\ y)$ from the columns ($x$ first, $y$ second): "
                f"$({x1}\\ ;\\ {y1})$ and $({x2}\\ ;\\ {y2})$."
            )
            mod1_expl = "Each column of the table gives one ordered pair $(x\\ ;\\ y)$ with input $x$ first and output $y$ second."
        else:
            prompt_sa = (
                f"Calculate the gradient $m$ of the straight line passing through $A({x1}\\ ;\\ {y1})$ "
                f"and $B({x2}\\ ;\\ {y2})$. Give your answer as an integer, a simplified fraction "
                "(for example, $-1/2$), or a terminating decimal using a decimal comma (for example, $-0{,}5$)."
            )
            step1_text = f"Identify $(x_1\\ ;\\ y_1) = ({x1}\\ ;\\ {y1})$ and $(x_2\\ ;\\ y_2) = ({x2}\\ ;\\ {y2})$."
            mod1_expl = "Keep the horizontal $x$-value first and the vertical $y$-value second for each point."

        steps_sa = [
            step1_text,
            "$m = \\dfrac{y_2 - y_1}{x_2 - x_1}$",
            f"$m = \\dfrac{{{_sub_expr(y2, y1)}}}{{{_sub_expr(x2, x1)}}}$",
            f"$m = \\dfrac{{{dy}}}{{{dx}}}$",
            f"$m = {ans_latex}$",
        ]
        if sa_dec is not None:
            steps_sa.append(f"$m = {sa_dec.replace(',', '{,}')}$")

        modelled_steps = [
            WorkedExampleStep(
                step_latex=step1_text,
                explanation_short=mod1_expl,
            ),
            WorkedExampleStep(
                step_latex=f"$m = \\dfrac{{{_sub_expr(y2, y1)}}}{{{_sub_expr(x2, x1)}}}$",
                explanation_short="Substitute into $m = \\dfrac{y_2 - y_1}{x_2 - x_1}$, placing negative numbers in brackets when subtracting.",
            ),
        ]
        return {
            "prompt_sa": prompt_sa,
            "target_list": [ans_plain],
            "steps_sa": steps_sa,
            "modelled_steps": modelled_steps,
            "faded_prompt": r"$m = \square$",
            "faded_canonical": ans_plain,
            "diagram_spec": None,
        }

    # ---- KP 3: Special Lines (Horizontal & Vertical) ----
    if task_id == "pfa_special_lines_horiz_vert":
        orientation = params["orientation"]
        const_val = params["const_val"]
        ans_plain = params["ans_display"]

        if sub_variant == "horiz_graph_grad":
            x1, x2 = params["a_other"], params["b_other"]
            if is_worked_example:
                prompt_sa = (
                    f"Use the horizontal straight-line graph below passing through $A({x1}\\ ;\\ {const_val})$ "
                    f"and $B({x2}\\ ;\\ {const_val})$ to determine its gradient $m$."
                )
            else:
                prompt_sa = (
                    "Use the straight-line graph below to determine the gradient $m$ of the line. "
                    "Give your answer as a number, or type `undefined` if the gradient is undefined."
                )
            steps_sa = [
                f"Read the two points on the horizontal line: $A({x1}\\ ;\\ {const_val})$ and $B({x2}\\ ;\\ {const_val})$.",
                f"Both points have the same $y$-value ($y = {const_val}$), so $\\Delta y = {const_val} - ({const_val})$ gives $0$."
                if const_val < 0
                else f"Both points have the same $y$-value ($y = {const_val}$), so $\\Delta y = {const_val} - {const_val}$ gives $0$.",
                f"$m = \\dfrac{{0}}{{{x2 - x1}}}$",
                "$m = 0$",
            ]
            modelled_steps = [
                WorkedExampleStep(
                    step_latex=f"Read both points on the line: $A({x1}\\ ;\\ {const_val})$ and $B({x2}\\ ;\\ {const_val})$.",
                    explanation_short="Notice that every point on a horizontal line has the exact same $y$-value.",
                    active_highlight_ids=["pt_a", "pt_b"],
                ),
                WorkedExampleStep(
                    step_latex=f"$m = \\dfrac{{{_sub_expr(const_val, const_val)}}}{{{_sub_expr(x2, x1)}}}$",
                    explanation_short="The vertical change $\\Delta y$ is zero while the horizontal change $\\Delta x$ is non-zero.",
                    active_highlight_ids=["line_special"],
                ),
            ]
            diagram_spec = _build_special_line_diagram(
                "horiz",
                const_val,
                x1,
                x2,
                show_coords=is_worked_example,
                show_eq_label=is_worked_example,
            )
            return {
                "prompt_sa": prompt_sa,
                "target_list": ["0"],
                "steps_sa": steps_sa,
                "modelled_steps": modelled_steps,
                "faded_prompt": r"$m = \square$",
                "faded_canonical": "0",
                "diagram_spec": diagram_spec,
            }

        if sub_variant == "vert_graph_grad":
            y1, y2 = params["a_other"], params["b_other"]
            if is_worked_example:
                prompt_sa = (
                    f"Use the vertical straight-line graph below passing through $P({const_val}\\ ;\\ {y1})$ "
                    f"and $Q({const_val}\\ ;\\ {y2})$ to determine its constant $x$-equation value."
                )
            else:
                prompt_sa = (
                    "Examine the straight-line graph below and find its gradient $m$. "
                    "Give your answer as a number, or type `undefined` if the gradient is undefined."
                )
            steps_sa = [
                f"Read the two points on the vertical line: $P({const_val}\\ ;\\ {y1})$ and $Q({const_val}\\ ;\\ {y2})$.",
                f"Both points have the same $x$-value ($x = {const_val}$), so $\\Delta x = 0$.",
                f"$m = \\dfrac{{{y2 - y1}}}{{0}}$",
                "Because division by $0$ is undefined, the gradient is undefined.",
            ]
            const_expr = f"0 - {abs(const_val)}" if const_val < 0 else f"0 + {const_val}"
            modelled_steps = [
                WorkedExampleStep(
                    step_latex=f"Read both points on the vertical line: $P({const_val}\\ ;\\ {y1})$ and $Q({const_val}\\ ;\\ {y2})$.",
                    explanation_short="Every point on a vertical line has the same $x$-value (so $\\Delta x = 0$ and the gradient is undefined).",
                    active_highlight_ids=["pt_a", "pt_b"],
                ),
                WorkedExampleStep(
                    step_latex=f"$x = {const_expr}$",
                    explanation_short="Write the constant $x$-value that defines this vertical line.",
                    active_highlight_ids=["line_special"],
                ),
            ]
            diagram_spec = _build_special_line_diagram(
                "vert",
                const_val,
                y1,
                y2,
                show_coords=is_worked_example,
                show_eq_label=is_worked_example,
            )
            return {
                "prompt_sa": prompt_sa,
                "target_list": ["undefined"],
                "steps_sa": steps_sa,
                "modelled_steps": modelled_steps,
                "faded_prompt": r"$x = \square$",
                "faded_canonical": str(const_val),
                "diagram_spec": diagram_spec,
            }

        if sub_variant == "horiz_points_eq":
            x1, x2 = params["a_other"], params["b_other"]
            prompt_sa = (
                f"A straight line passes through $A({x1}\\ ;\\ {const_val})$ and $B({x2}\\ ;\\ {const_val})$. "
                "Write the equation of this special line (for example, `y = 3` or `x = -2`)."
            )
            steps_sa = [
                f"Compare the coordinates of $A({x1}\\ ;\\ {const_val})$ and $B({x2}\\ ;\\ {const_val})$.",
                f"The $y$-value stays constant at ${const_val}$ while $x$ changes, so the line is horizontal.",
                f"$y = {const_val}$",
            ]
            const_expr = f"0 - {abs(const_val)}" if const_val < 0 else f"0 + {const_val}"
            modelled_steps = [
                WorkedExampleStep(
                    step_latex=f"Compare $A({x1}\\ ;\\ {const_val})$ and $B({x2}\\ ;\\ {const_val})$: the $y$-coordinate stays constant, so $m = 0$.",
                    explanation_short="When all $y$-coordinates are identical, the line is horizontal (parallel to the $x$-axis).",
                ),
                WorkedExampleStep(
                    step_latex=f"$y = {const_expr}$",
                    explanation_short="Substitute $m = 0$ into $y = mx + c$ to leave the constant $y$-value.",
                ),
            ]
            return {
                "prompt_sa": prompt_sa,
                "target_list": [ans_plain],
                "steps_sa": steps_sa,
                "modelled_steps": modelled_steps,
                "faded_prompt": r"$y = \square$",
                "faded_canonical": str(const_val),
                "diagram_spec": None,
            }

        if sub_variant == "vert_points_eq":
            y1, y2 = params["a_other"], params["b_other"]
            prompt_sa = (
                f"A straight line passes through $P({const_val}\\ ;\\ {y1})$ and $Q({const_val}\\ ;\\ {y2})$. "
                "Write the equation of this special line (for example, `y = 3` or `x = -2`)."
            )
            steps_sa = [
                f"Compare the coordinates of $P({const_val}\\ ;\\ {y1})$ and $Q({const_val}\\ ;\\ {y2})$.",
                f"The $x$-value stays constant at ${const_val}$ while $y$ changes, so the line is vertical.",
                f"$x = {const_val}$",
            ]
            const_expr = f"0 - {abs(const_val)}" if const_val < 0 else f"0 + {const_val}"
            modelled_steps = [
                WorkedExampleStep(
                    step_latex=f"Compare $P({const_val}\\ ;\\ {y1})$ and $Q({const_val}\\ ;\\ {y2})$: the $x$-coordinate stays constant, so the line is vertical.",
                    explanation_short="When all $x$-coordinates are identical, the line is vertical (parallel to the $y$-axis).",
                ),
                WorkedExampleStep(
                    step_latex=f"$x = {const_expr}$",
                    explanation_short="A vertical line has the equation $x = k$, where $k$ is the constant $x$-value.",
                ),
            ]
            return {
                "prompt_sa": prompt_sa,
                "target_list": [ans_plain],
                "steps_sa": steps_sa,
                "modelled_steps": modelled_steps,
                "faded_prompt": r"$x = \square$",
                "faded_canonical": str(const_val),
                "diagram_spec": None,
            }

        # special_table_grad
        xs, ys = params["xs"], params["ys"]
        table_md = _format_table_markdown(xs, ys)
        prompt_sa = (
            "Analyse the table of $(x\\ ;\\ y)$ values below for a special straight line and determine its gradient $m$. "
            "Give your answer as a number, or type `undefined` if the gradient is undefined.\n\n"
            f"{table_md}"
        )
        if orientation == "horiz":
            steps_sa = [
                f"Notice that every column has the same output $y$-value ($y = {const_val}$), so the line is horizontal.",
                f"Pick two pairs $({xs[0]}\\ ;\\ {const_val})$ and $({xs[2]}\\ ;\\ {const_val})$.",
                f"$m = \\dfrac{{{_sub_expr(const_val, const_val)}}}{{{_sub_expr(xs[2], xs[0])}}}$",
                "$m = 0$",
            ]
            modelled_steps = [
                WorkedExampleStep(
                    step_latex=f"All output $y$-values equal ${const_val}$ while the input $x$-values change.",
                    explanation_short="A constant $y$-value means $\\Delta y = 0$ (a horizontal line).",
                ),
                WorkedExampleStep(
                    step_latex=f"$m = \\dfrac{{{_sub_expr(const_val, const_val)}}}{{{_sub_expr(xs[2], xs[0])}}}$",
                    explanation_short="Zero divided by a non-zero horizontal run simplifies to $0$.",
                ),
            ]
            return {
                "prompt_sa": prompt_sa,
                "target_list": [ans_plain],
                "steps_sa": steps_sa,
                "modelled_steps": modelled_steps,
                "faded_prompt": r"$m = \square$",
                "faded_canonical": "0",
                "diagram_spec": None,
            }
        else:
            steps_sa = [
                f"Notice that every column has the same input $x$-value ($x = {const_val}$), so the line is vertical.",
                f"Pick two pairs $({const_val}\\ ;\\ {ys[0]})$ and $({const_val}\\ ;\\ {ys[2]})$.",
                f"$m = \\dfrac{{{_sub_expr(ys[2], ys[0])}}}{{{_sub_expr(const_val, const_val)}}}$",
                "Because the denominator is $0$, the gradient is undefined.",
            ]
            const_expr = f"0 - {abs(const_val)}" if const_val < 0 else f"0 + {const_val}"
            modelled_steps = [
                WorkedExampleStep(
                    step_latex=f"All input $x$-values equal ${const_val}$ while the output $y$-values change (so $\\Delta x = 0$ and the gradient is undefined).",
                    explanation_short="A constant $x$-value means $\\Delta x = 0$ (a vertical line with undefined gradient).",
                ),
                WorkedExampleStep(
                    step_latex=f"$x = {const_expr}$",
                    explanation_short="Identify the constant $x$-value for this vertical line.",
                ),
            ]
            return {
                "prompt_sa": prompt_sa,
                "target_list": [ans_plain],
                "steps_sa": steps_sa,
                "modelled_steps": modelled_steps,
                "faded_prompt": r"$x = \square$",
                "faded_canonical": str(const_val),
                "diagram_spec": None,
            }

    # ---- KP 4: Steepness, Direction, and Unknown Coordinate (MOTS / HOTS) ----
    ans_plain = params["ans_display"]

    if sub_variant == "unknown_y2":
        x1, y1, x2, m, k = params["x1"], params["y1"], params["x2"], params["m"], params["k"]
        dx = x2 - x1
        rhs_prod = m * dx
        prompt_sa = (
            f"The straight line passing through $A({x1}\\ ;\\ {y1})$ and $B({x2}\\ ;\\ k)$ "
            f"has a gradient of ${m}$. Calculate the value of $k$."
        )
        steps_sa = [
            "Substitute the coordinates and gradient into $m = \\dfrac{y_2 - y_1}{x_2 - x_1}$:",
            f"${m} = \\dfrac{{k - ({y1})}}{{{_sub_expr(x2, x1)}}}$"
            if y1 < 0
            else f"${m} = \\dfrac{{k - {y1}}}{{{_sub_expr(x2, x1)}}}$",
            f"${m} = \\dfrac{{k + {abs(y1)}}}{{{dx}}}$"
            if y1 < 0
            else f"${m} = \\dfrac{{k - {y1}}}{{{dx}}}$",
            f"${rhs_prod} = k + {abs(y1)}$" if y1 < 0 else f"${rhs_prod} = k - {y1}$",
            f"$k = {k}$",
        ]
        modelled_steps = [
            WorkedExampleStep(
                step_latex=(
                    f"${m} = \\dfrac{{k + {abs(y1)}}}{{{dx}}}$"
                    if y1 < 0
                    else f"${m} = \\dfrac{{k - {y1}}}{{{dx}}}$"
                ),
                explanation_short="Substitute $(x_1\\ ;\\ y_1)$, $(x_2\\ ;\\ k)$, and $m$ into the gradient formula and simplify the denominator.",
            ),
            WorkedExampleStep(
                step_latex=(
                    f"${rhs_prod} = k + {abs(y1)}$" if y1 < 0 else f"${rhs_prod} = k - {y1}$"
                ),
                explanation_short=f"Multiply both sides by ${dx}$ to clear the denominator.",
            ),
        ]
        return {
            "prompt_sa": prompt_sa,
            "target_list": [ans_plain],
            "steps_sa": steps_sa,
            "modelled_steps": modelled_steps,
            "faded_prompt": r"$k = \square$",
            "faded_canonical": ans_plain,
            "diagram_spec": None,
        }

    if sub_variant == "unknown_x2":
        x1, y1, y2, m, k = params["x1"], params["y1"], params["y2"], params["m"], params["k"]
        dy = y2 - y1
        dx_val = dy // m
        prompt_sa = (
            f"The straight line passing through $A({x1}\\ ;\\ {y1})$ and $B(k\\ ;\\ {y2})$ "
            f"has a gradient of ${m}$. Calculate the value of $k$."
        )
        denom_expr = f"k + {abs(x1)}" if x1 < 0 else (f"k - {x1}" if x1 > 0 else "k")
        steps_sa = [
            "Substitute the coordinates and gradient into $m = \\dfrac{y_2 - y_1}{x_2 - x_1}$:",
            f"${m} = \\dfrac{{{_sub_expr(y2, y1)}}}{{{denom_expr}}}$",
            f"${m} = \\dfrac{{{dy}}}{{{denom_expr}}}$",
            f"${denom_expr} = {dx_val}$",
            f"$k = {k}$",
        ]
        modelled_steps = [
            WorkedExampleStep(
                step_latex=f"${m} = \\dfrac{{{dy}}}{{{denom_expr}}}$",
                explanation_short="Substitute the points and simplify the numerator $y_2 - y_1$.",
            ),
            WorkedExampleStep(
                step_latex=f"${denom_expr} = \\dfrac{{{dy}}}{{{m}}}$",
                explanation_short="Rearrange to isolate the denominator expression containing $k$.",
            ),
        ]
        return {
            "prompt_sa": prompt_sa,
            "target_list": [ans_plain],
            "steps_sa": steps_sa,
            "modelled_steps": modelled_steps,
            "faded_prompt": r"$k = \square$",
            "faded_canonical": ans_plain,
            "diagram_spec": None,
        }

    if sub_variant == "compare_steepness_graph":
        line_a = params["line_a"]
        line_b = params["line_b"]
        ax1, ay1, ax2, ay2, ma = line_a
        bx1, by1, bx2, by2, mb = line_b
        steeper_name = params["steeper_name"]
        steeper_m = params["steeper_m"]
        sx1, sy1, sx2, sy2, _ = line_a if steeper_name == "Line A" else line_b

        if is_worked_example:
            prompt_sa = (
                f"Compare Line $A$ through $({ax1}\\ ;\\ {ay1})$ and $({ax2}\\ ;\\ {ay2})$ "
                f"with Line $B$ through $({bx1}\\ ;\\ {by1})$ and $({bx2}\\ ;\\ {by2})$ on the Cartesian plane below. "
                "Calculate the gradient of the steeper line."
            )
        else:
            prompt_sa = (
                "Two straight lines, Line $A$ and Line $B$, are drawn on the Cartesian plane below. "
                "Calculate the gradient of the **steeper** line. Give your answer as an integer."
            )
        steps_sa = [
            f"For Line $A$ through $({ax1}\\ ;\\ {ay1})$ and $({ax2}\\ ;\\ {ay2})$: $m_A = \\dfrac{{{ay2 - ay1}}}{{{ax2 - ax1}}}$ gives $m_A = {ma}$.",
            f"For Line $B$ through $({bx1}\\ ;\\ {by1})$ and $({bx2}\\ ;\\ {by2})$: $m_B = \\dfrac{{{by2 - by1}}}{{{bx2 - bx1}}}$ gives $m_B = {mb}$.",
            f"Compare steepness using absolute values: $|{ma}| = {abs(ma)}$ and $|{mb}| = {abs(mb)}$.",
            f"{steeper_name} is steeper, with gradient $m = {steeper_m}$.",
        ]
        modelled_steps = [
            WorkedExampleStep(
                step_latex=(
                    f"Compare steepness using $|m|$: {steeper_name} has the larger vertical change per unit run."
                ),
                explanation_short="Steepness depends on $|m|$, whether the line slopes upwards or downwards.",
                active_highlight_ids=["line_a", "line_b"],
            ),
            WorkedExampleStep(
                step_latex=f"$m = \\dfrac{{{_sub_expr(sy2, sy1)}}}{{{_sub_expr(sx2, sx1)}}}$",
                explanation_short=f"Substitute the two points on {steeper_name} into the gradient formula.",
                active_highlight_ids=["line_a" if steeper_name == "Line A" else "line_b"],
            ),
        ]
        diagram_spec = _build_steepness_comparison_diagram(
            line_a, line_b, show_coords=is_worked_example
        )
        return {
            "prompt_sa": prompt_sa,
            "target_list": [ans_plain],
            "steps_sa": steps_sa,
            "modelled_steps": modelled_steps,
            "faded_prompt": r"$m = \square$",
            "faded_canonical": ans_plain,
            "diagram_spec": diagram_spec,
        }

    # collinear_unknown_y
    x1, y1, x2, y2, x3, m, k = (
        params["x1"],
        params["y1"],
        params["x2"],
        params["y2"],
        params["x3"],
        params["m"],
        params["k"],
    )
    dx23 = x3 - x2
    prod = m * dx23
    prompt_sa = (
        f"The three points $A({x1}\\ ;\\ {y1})$, $B({x2}\\ ;\\ {y2})$, and $C({x3}\\ ;\\ k)$ "
        "lie on the same straight line. Calculate the value of $k$."
    )
    steps_sa = [
        f"First calculate the gradient between $A({x1}\\ ;\\ {y1})$ and $B({x2}\\ ;\\ {y2})$:",
        f"$m = \\dfrac{{{_sub_expr(y2, y1)}}}{{{_sub_expr(x2, x1)}}}$",
        f"$m = {m}$",
        f"Because $B({x2}\\ ;\\ {y2})$ and $C({x3}\\ ;\\ k)$ lie on the same straight line, $m_{{BC}} = {m}$:",
        f"${m} = \\dfrac{{k - ({y2})}}{{{_sub_expr(x3, x2)}}}$"
        if y2 < 0
        else f"${m} = \\dfrac{{k - {y2}}}{{{_sub_expr(x3, x2)}}}$",
        f"${prod} = k + {abs(y2)}$" if y2 < 0 else f"${prod} = k - {y2}$",
        f"$k = {k}$",
    ]
    modelled_steps = [
        WorkedExampleStep(
            step_latex=f"$m_{{AB}} = \\dfrac{{{_sub_expr(y2, y1)}}}{{{_sub_expr(x2, x1)}}}$ gives $m = {m}$.",
            explanation_short="Find the constant gradient of the straight line using points $A$ and $B$.",
        ),
        WorkedExampleStep(
            step_latex=(
                f"${prod} = k + {abs(y2)}$" if y2 < 0 else f"${prod} = k - {y2}$"
            ),
            explanation_short=f"Set $m_{{BC}} = {m}$ and multiply both sides by ${dx23}$ to solve for $k$.",
        ),
    ]
    return {
        "prompt_sa": prompt_sa,
        "target_list": [ans_plain],
        "steps_sa": steps_sa,
        "modelled_steps": modelled_steps,
        "faded_prompt": r"$k = \square$",
        "faded_canonical": ans_plain,
        "diagram_spec": None,
    }


def _build_worked_example(
    kp_level: int,
    rendered: dict[str, Any],
) -> InteractiveWorkedExample:
    return InteractiveWorkedExample(
        rule_summary_sa_latex=_RULE_SUMMARY_BY_KP[kp_level],
        example_prompt_sa_latex=to_display_latex(rendered["prompt_sa"]),
        modelled_steps=rendered["modelled_steps"],
        faded_step_prompt_latex=to_display_latex(rendered["faded_prompt"]),
        faded_step_canonical_answer=rendered["faded_canonical"],
        diagram_spec=rendered["diagram_spec"],
    )


# ---------------------------------------------------------------------------
# Distractors, Misconceptions & Spoiler-Free Socratic Hints
# ---------------------------------------------------------------------------


def _build_distractors_and_misconceptions(
    task_id: str,
    params: dict[str, Any],
    rng: random.Random,
) -> tuple[list[Any], str, dict[str, str], list[SocraticStepServerOnly]]:
    sub_variant = params["sub_variant"]
    ans_plain: str = params["ans_display"]
    misconceptions: dict[str, str] = {}

    if task_id in ("pfa_gradient_from_graph", "pfa_gradient_from_points_or_table"):
        m_frac: Fraction = params["m_frac"]
        inv_frac: Fraction = params["inv_frac"]
        ans_latex = _frac_to_latex(m_frac)

        cand_fracs = [
            -m_frac,
            inv_frac,
            -inv_frac,
            m_frac + Fraction(1),
            m_frac - Fraction(1),
            m_frac + Fraction(2),
        ]
        distractor_strs = [_frac_to_latex(f) for f in cand_fracs if f != m_frac]
        mc_options, correct_opt = build_mc_options(
            ans_latex, distractor_strs, rng, wrap_math=True
        )

        if inv_frac != m_frac:
            misconceptions[_frac_to_plain(inv_frac)] = (
                "Check the order in the gradient formula: vertical change $\\Delta y$ goes on top "
                "and horizontal change $\\Delta x$ goes on the bottom ($m = \\dfrac{y_2 - y_1}{x_2 - x_1}$, not $\\dfrac{\\Delta x}{\\Delta y}$)."
            )
        if -m_frac != m_frac:
            misconceptions[_frac_to_plain(-m_frac)] = (
                "Check the sign of your gradient: subtract the coordinates in the same order "
                "and watch subtracting a negative number."
            )

        if task_id == "pfa_gradient_from_graph":
            hint1 = (
                "First read the coordinates of $A$ and $B$ in $(x\\ ;\\ y)$ form — horizontal $x$-value first, "
                "vertical $y$-value second — then substitute them into $m = \\dfrac{y_2 - y_1}{x_2 - x_1}$."
            )
            hint2 = (
                "Divide the vertical rise ($y_2 - y_1$) by the horizontal run ($x_2 - x_1$) and check "
                "whether the line rises (positive) or falls (negative) from left to right."
            )
        elif sub_variant == "table_of_values":
            hint1 = (
                "Pick any two columns from the table as ordered pairs $(x\\ ;\\ y)$ — input $x$ first, "
                "output $y$ second — and substitute them into $m = \\dfrac{y_2 - y_1}{x_2 - x_1}$."
            )
            hint2 = (
                "Place negative numbers in brackets when subtracting, then simplify $\\dfrac{\\Delta y}{\\Delta x}$."
            )
        else:
            hint1 = (
                "Use the gradient formula $m = \\dfrac{y_2 - y_1}{x_2 - x_1}$, keeping vertical $y$-values in the numerator "
                "and horizontal $x$-values in the denominator."
            )
            hint2 = (
                "Place negative coordinates inside brackets when subtracting (for example, $a - (-b)$ becomes $a + b$), then simplify."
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

    if task_id == "pfa_special_lines_horiz_vert":
        const_val = params["const_val"]
        if sub_variant in ("horiz_graph_grad", "vert_graph_grad", "special_table_grad"):
            if ans_plain == "0":
                mc_options, correct_opt = build_mc_options(
                    "0",
                    ["\\text{undefined}", str(const_val), str(-const_val), "1"],
                    rng,
                    wrap_math=True,
                )
                misconceptions["undefined"] = (
                    "An undefined gradient belongs to a vertical line where the horizontal change $\\Delta x$ is zero. "
                    "Here the $y$-value stays constant, so check the vertical change $\\Delta y$ in the numerator."
                )
                misconceptions[str(const_val)] = (
                    "That is the constant $y$-value of the line, not its gradient. "
                    "Calculate $\\dfrac{\\Delta y}{\\Delta x}$ when $y$ does not change."
                )
                hint1 = (
                    "Check which coordinate stays constant along the line. "
                    "When $y$ does not change, what is the vertical rise $\\Delta y$?"
                )
                hint2 = (
                    "A horizontal line has zero vertical change $\\Delta y$ and a non-zero horizontal run $\\Delta x$. "
                    "Divide that vertical change by the horizontal run."
                )
            else:
                mc_options, correct_opt = build_mc_options(
                    "undefined",
                    ["0", str(const_val), str(-const_val), "1"],
                    rng,
                    wrap_math=False,
                )
                misconceptions["0"] = (
                    "A gradient of zero belongs to a horizontal line where $\\Delta y$ is zero. "
                    "Here the $x$-value stays constant, so check what happens to the denominator $\\Delta x$."
                )
                misconceptions[str(const_val)] = (
                    "That is the constant $x$-value of the line, not its gradient. "
                    "Check what happens when the horizontal change $\\Delta x$ in the denominator is zero."
                )
                hint1 = (
                    "Check which coordinate stays constant along the line. "
                    "When $x$ does not change, what is the horizontal run $\\Delta x$ in the denominator?"
                )
                hint2 = (
                    "Remember that division by zero is not possible in mathematics — how do we describe the gradient of a vertical line?"
                )
        elif sub_variant == "horiz_points_eq":
            mc_options, correct_opt = build_mc_options(
                f"y = {const_val}",
                [f"x = {const_val}", f"y = {-const_val}", f"x = {-const_val}", f"y = {const_val}x"],
                rng,
                wrap_math=True,
            )
            misconceptions[f"x = {const_val}"] = (
                "Check which variable stays constant: here the $y$-coordinates match, so the equation starts with $y = \\dots$, not $x = \\dots$."
            )
            misconceptions[f"y = {-const_val}"] = (
                "Check the sign of the constant $y$-coordinate."
            )
            hint1 = (
                "Compare the two ordered pairs $(x\\ ;\\ y)$: which coordinate ($x$ or $y$) stays identical?"
            )
            hint2 = (
                "A horizontal line where every point has the same $y$-value is written in the form $y = c$."
            )
        else:
            mc_options, correct_opt = build_mc_options(
                f"x = {const_val}",
                [f"y = {const_val}", f"x = {-const_val}", f"y = {-const_val}", f"y = {const_val}x"],
                rng,
                wrap_math=True,
            )
            misconceptions[f"y = {const_val}"] = (
                "Check which variable stays constant: here the $x$-coordinates match, so the equation starts with $x = \\dots$, not $y = \\dots$."
            )
            misconceptions[f"x = {-const_val}"] = (
                "Check the sign of the constant $x$-coordinate."
            )
            hint1 = (
                "Compare the two ordered pairs $(x\\ ;\\ y)$: which coordinate ($x$ or $y$) stays identical?"
            )
            hint2 = (
                "A vertical line where every point has the same $x$-value is written in the form $x = k$."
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

    # KP 4: MOTS / HOTS
    ans_int = int(ans_plain)
    raw_dists: list[int] = [-ans_int, ans_int + 1, ans_int - 1, ans_int + 2, ans_int - 2]

    if sub_variant == "unknown_y2":
        raw_dists.insert(0, params["m"] * (params["x2"] - params["x1"]))
        misconceptions[str(-ans_int)] = (
            "Check your sign when moving the constant term across the equals sign."
        )
        hint1 = (
            "Substitute the two points and the given gradient $m$ into $m = \\dfrac{y_2 - y_1}{x_2 - x_1}$."
        )
        hint2 = (
            "Simplify the denominator $x_2 - x_1$ first, multiply both sides by it, and then isolate $k$."
        )
    elif sub_variant == "unknown_x2":
        raw_dists.insert(0, (params["y2"] - params["y1"]) // params["m"])
        misconceptions[str(-ans_int)] = (
            "Check your sign when isolating $k$ after clearing the denominator."
        )
        hint1 = (
            "Substitute the two points and the given gradient $m$ into $m = \\dfrac{y_2 - y_1}{x_2 - x_1}$."
        )
        hint2 = (
            "Simplify the numerator $y_2 - y_1$, divide by $m$ to find $x_2 - x_1$, and then solve for $k$."
        )
    elif sub_variant == "compare_steepness_graph":
        ma, mb = params["line_a"][4], params["line_b"][4]
        other_m = mb if ans_int == ma else ma
        raw_dists = [other_m, -ans_int, -other_m, ans_int + 1, ans_int - 1]
        misconceptions[str(other_m)] = (
            "That is the gradient of the less steep line! Compare steepness using the absolute value $|m|$."
        )
        misconceptions[str(-ans_int)] = (
            "You chose the steeper line, but check its direction: does it slope upwards ($m > 0$) or downwards ($m < 0$) from left to right?"
        )
        hint1 = (
            "Calculate the gradient of both Line $A$ and Line $B$ by reading two grid points ($x$ first, $y$ second) on each line."
        )
        hint2 = (
            "Compare $|m_A|$ and $|m_B|$ to identify the steeper line, and give its exact signed gradient."
        )
    else:
        raw_dists.insert(0, params["m"])
        misconceptions[str(params["m"])] = (
            "That is the gradient $m$ of the line. Now use $m_{BC} = m$ to solve for the unknown coordinate $k$."
        )
        hint1 = (
            "First calculate the gradient $m$ of the straight line using points $A$ and $B$."
        )
        hint2 = (
            "Because all three points lie on the same straight line, set the gradient between $B$ and $C$ equal to $m$ and solve for $k$."
        )

    mc_options, correct_opt = build_mc_options(
        str(ans_int), [str(d) for d in raw_dists if d != ans_int], rng, wrap_math=True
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
) -> dict[str, Any]:
    """Sample concept-aligned worked-example parameters with a strictly distinct answer."""
    # For KP 3 gradient variants whose answers are fixed ("0" vs "undefined"),
    # pair horizontal active problems with a vertical worked example (and vice versa)
    # so the worked example never leaks the active canonical answer.
    we_sub_variant = sub_variant
    if task_id == "pfa_special_lines_horiz_vert":
        if sub_variant == "horiz_graph_grad":
            we_sub_variant = "vert_graph_grad"
        elif sub_variant == "vert_graph_grad":
            we_sub_variant = "horiz_graph_grad"

    for retry in range(40):
        cand_seed = (seed + 7 + retry * 3) if seed is not None else None
        cand_rng = make_rng(NODE_ID, kp_level, seed, salt=701 + retry)
        cand_params = _sample_params(task_id, we_sub_variant, cand_seed, cand_rng)
        if cand_params != active_params and (cand_params["ans_display"],) != active_target:
            return cand_params

    return _sample_params(task_id, we_sub_variant, None, make_rng(NODE_ID, kp_level, seed, salt=999))


# ---------------------------------------------------------------------------
# Registered Generator Class
# ---------------------------------------------------------------------------


@register_node_generator(NODE_ID)
class GradientAndSpecialLinesGenerator(QuestionGenerator):
    """Atomic micro-generator for gr9_pfa_016: Gradient and Special Lines."""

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
        )
        we_rendered = _render_problem_parts(task_id, we_params, is_worked_example=True)
        worked_example = _build_worked_example(kp_level, we_rendered)

        mc_options, correct_opt, misconceptions, socratic_steps = _build_distractors_and_misconceptions(
            task_id, params, rng
        )

        for c_str in rendered["target_list"]:
            misconceptions.pop(c_str, None)

        fallback_idx = 1
        while len(misconceptions) < 2:
            if "m_frac" in params:
                alt_key = _frac_to_plain(params["m_frac"] + Fraction(fallback_idx))
            elif params["ans_display"] not in ("undefined",) and "=" not in params["ans_display"]:
                alt_key = str(int(params["ans_display"]) + fallback_idx)
            else:
                alt_key = str(fallback_idx)
            if alt_key not in rendered["target_list"] and alt_key not in misconceptions:
                misconceptions[alt_key] = (
                    "Check your coordinate order $(x\\ ;\\ y)$ and arithmetic step by step with one equals sign per line."
                )
            fallback_idx += 1

        seed_params_safe: dict[str, Any] = {}
        for k, v in params.items():
            if isinstance(v, Fraction):
                seed_params_safe[k] = _frac_to_plain(v)
            elif isinstance(v, Decimal):
                seed_params_safe[k] = format_sa_number(v, max_decimals=2)
            elif isinstance(v, tuple):
                seed_params_safe[k] = list(v)
            else:
                seed_params_safe[k] = v

        if "m_frac" in params:
            seed_params_safe["ans_float"] = float(params["m_frac"])
        elif params["ans_display"] not in ("undefined",) and "=" not in params["ans_display"]:
            seed_params_safe["ans_float"] = float(Decimal(params["ans_display"].replace(",", ".")))
        else:
            seed_params_safe["ans_float"] = None

        if "inv_frac" in params:
            seed_params_safe["inv_float"] = float(params["inv_frac"])
        else:
            seed_params_safe["inv_float"] = None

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
