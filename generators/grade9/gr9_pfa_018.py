"""Standalone micro-generator for gr9_pfa_018: Determining the Equation of a Straight Line.

Covers a 4-KP Grade 9 CAPS mastery progression using the Stage 0 deterministic
Cartesian Plane Renderer (``kind: "cartesian"`` v1.0):
  - KP 1: Determining y = mx + c directly from a straight-line graph (with clear
          y-intercept (0 ; c) and a second marked grid point, origin lines y = mx,
          and clean half-integer gradients in SA decimal-comma form)
  - KP 2: Determining y = mx + c given gradient m (integer or clean half-integer)
          and one point P(x_1 ; y_1) across all four quadrants
  - KP 3: Determining y = mx + c from two distinct points A(x_1 ; y_1) and B(x_2 ; y_2)
          or from a 4-column table of domain (x) and range (y) values
  - KP 4: Special lines through a point (horizontal y = c and vertical x = k, both
          verbally and from validated Cartesian diagrams) and multi-step MOTS/HOTS
          equation problems (from two intercepts or from a graph with an unlabelled
          y-intercept)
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

NODE_ID = "gr9_pfa_018"

_RULE_SUMMARY_BY_KP: dict[int, str] = {
    1: (
        "**Determining $y = mx + c$ Directly From a Graph:**\n"
        "1. Read the $y$-intercept $(0\\ ;\\ c)$ directly where the line crosses the $y$-axis.\n"
        "2. Calculate the gradient $m = \\dfrac{y_2 - y_1}{x_2 - x_1}$ using $(0\\ ;\\ c)$ and the second marked grid point.\n"
        "3. Substitute $m$ and $c$ into $y = mx + c$ (when $c = 0$, the equation simplifies to $y = mx$)."
    ),
    2: (
        "**Determining $y = mx + c$ Given Gradient $m$ and One Point:**\n"
        "1. Write $y = mx + c$ on paper and substitute the given gradient $m$.\n"
        "2. Substitute the coordinates of the given point $(x_1\\ ;\\ y_1)$ using brackets around negative values.\n"
        "3. Solve for $c$ with one equals sign per line, then write the final equation $y = mx + c$."
    ),
    3: (
        "**Determining $y = mx + c$ From Two Points or a Table of Values:**\n"
        "1. Choose two distinct ordered pairs $(x_1\\ ;\\ y_1)$ and $(x_2\\ ;\\ y_2)$ and calculate $m = \\dfrac{y_2 - y_1}{x_2 - x_1}$.\n"
        "2. Substitute $m$ and either point into $y = mx + c$ to solve for $c$ with one equals sign per line.\n"
        "3. Write the complete straight-line equation in the form $y = mx + c$."
    ),
    4: (
        "**Special Lines Through a Point and Multi-Step Equation Problems:**\n"
        "1. A **horizontal line** through $(a\\ ;\\ b)$ is parallel to the $x$-axis and has equation $y = b$; a **vertical line** is parallel to the $y$-axis and has equation $x = a$.\n"
        "2. From two intercepts $(a\\ ;\\ 0)$ and $(0\\ ;\\ b)$, $c = b$ and $m = \\dfrac{b - 0}{0 - a}$.\n"
        "3. When the $y$-intercept is not labelled on a graph, calculate $m$ from two marked grid points and substitute a point into $y = mx + c$ to solve for $c$."
    ),
}

_TIER_SLOTS: dict[int, list[tuple[str, str]]] = {
    1: [
        ("pfa_eq_from_graph", "graph_int_yint"),
        ("pfa_eq_from_graph", "graph_origin_line"),
        ("pfa_eq_from_graph", "graph_half_grad"),
    ],
    2: [
        ("pfa_eq_from_gradient_and_point", "grad_point_int"),
        ("pfa_eq_from_gradient_and_point", "grad_point_half"),
    ],
    3: [
        ("pfa_eq_from_two_points_or_table", "two_points_int"),
        ("pfa_eq_from_two_points_or_table", "table_of_values"),
        ("pfa_eq_from_two_points_or_table", "two_points_half"),
    ],
    4: [
        ("pfa_eq_special_and_multistep", "special_line_verbal"),
        ("pfa_eq_special_and_multistep", "special_line_diagram"),
        ("pfa_eq_special_and_multistep", "two_intercepts_diagram"),
        ("pfa_eq_special_and_multistep", "unlabelled_yint_graph"),
    ],
}


# ---------------------------------------------------------------------------
# SA CAPS Formatting Helpers (Decimal + Fraction, Zero Raw Python round())
# ---------------------------------------------------------------------------


def _frac_to_dec(frac: Fraction) -> Decimal:
    return dec(frac.numerator) / dec(frac.denominator)


def _frac_to_sa_str(frac: Fraction) -> str:
    if frac.denominator == 1:
        return str(frac.numerator)
    return format_sa_number(_frac_to_dec(frac), max_decimals=2)


def _frac_to_sa_latex(frac: Fraction) -> str:
    return _frac_to_sa_str(frac).replace(",", "{,}")


def _frac_to_dfrac_latex(frac: Fraction) -> str:
    if frac.denominator == 1:
        return str(frac.numerator)
    if frac.numerator < 0:
        return f"-\\dfrac{{{abs(frac.numerator)}}}{{{frac.denominator}}}"
    return f"\\dfrac{{{frac.numerator}}}{{{frac.denominator}}}"


def _format_eq_canonical(m: Fraction, c: Fraction) -> str:
    """Canonical SA CAPS equation string (e.g. 'y = 2x - 3', 'y = -0,5x + 1', 'y = -3x')."""
    return format_sa_linear_equation(
        slope=_frac_to_dec(m),
        y_intercept=_frac_to_dec(c),
        max_decimals=2,
    )


def _format_eq_rhs_canonical(m: Fraction, c: Fraction) -> str:
    """Right-hand side of canonical SA equation (e.g. '2x - 3', '-0,5x + 1', '-3x')."""
    full = _format_eq_canonical(m, c)
    return full.split("=", 1)[1].strip()


def _format_eq_latex(m: Fraction, c: Fraction) -> str:
    """LaTeX equation string with SA decimal commas '{,}'."""
    return _format_eq_canonical(m, c).replace(",", "{,}")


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
    """Choose a clean Cartesian domain enclosing all marked points with comfortable margin."""
    xs = [p[0] for p in points] + [0]
    ys = [p[1] for p in points] + [0]
    x_min = min(-4, min(xs) - 1)
    x_max = max(4, max(xs) + 1)
    y_min = min(-4, min(ys) - 1)
    y_max = max(4, max(ys) + 1)
    # Keep tick step clean (1 for span <= 10, 2 for wider spans)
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


# ---------------------------------------------------------------------------
# Precomputed Deterministic Parameter Pools (Non-Degenerate & Collision-Free)
# ---------------------------------------------------------------------------


def _build_kp1_pools() -> tuple[
    list[tuple[Fraction, Fraction, int, int]],
    list[tuple[Fraction, Fraction, int, int]],
    list[tuple[Fraction, Fraction, int, int]],
]:
    # 1a: graph_int_yint -> (m, c, x2, y2) with c != 0, x2 != 0, inside [-4, 4]
    int_pool: list[tuple[Fraction, Fraction, int, int]] = []
    for m_i in (-3, -2, -1, 1, 2, 3):
        for c_i in (-4, -3, -2, -1, 1, 2, 3, 4):
            if m_i == 3 and c_i == -2:
                continue  # Exclude lesson.md Worked Example 1
            for x2 in (-3, -2, -1, 1, 2, 3):
                y2 = m_i * x2 + c_i
                if -4 <= y2 <= 4 and abs(x2) >= 1 and abs(y2 - c_i) >= 1:
                    if abs(x2) == 1 and abs(y2 - c_i) == 1 and abs(c_i) <= 1:
                        continue  # Avoid overly tight point spacing near origin
                    int_pool.append((Fraction(m_i), Fraction(c_i), x2, y2))

    # 1b: graph_origin_line -> (m, 0, x2, y2) passing through (0 ; 0)
    origin_pool: list[tuple[Fraction, Fraction, int, int]] = []
    for m_f in (
        Fraction(-3, 1),
        Fraction(-2, 1),
        Fraction(-1, 1),
        Fraction(1, 1),
        Fraction(2, 1),
        Fraction(3, 1),
        Fraction(-1, 2),
        Fraction(1, 2),
        Fraction(-3, 2),
        Fraction(3, 2),
    ):
        for x2 in (-4, -3, -2, -1, 1, 2, 3, 4):
            y2_f = m_f * x2
            if y2_f.denominator == 1 and -4 <= y2_f.numerator <= 4 and abs(x2) >= 1:
                if abs(x2) == 1 and abs(y2_f.numerator) == 1:
                    continue
                origin_pool.append((m_f, Fraction(0), x2, y2_f.numerator))

    # 1c: graph_half_grad -> (m_half, c != 0, x2 even, y2 int)
    half_pool: list[tuple[Fraction, Fraction, int, int]] = []
    for m_f in (Fraction(-1, 2), Fraction(1, 2), Fraction(-3, 2), Fraction(3, 2)):
        for c_i in (-3, -2, -1, 1, 2, 3):
            for x2 in (-4, -2, 2, 4):
                y2_f = m_f * x2 + c_i
                if y2_f.denominator == 1 and -4 <= y2_f.numerator <= 4:
                    if m_f == Fraction(-1, 2) and c_i == 2 and x2 == 4:
                        continue  # Exclude lesson.md Worked Example 5
                    half_pool.append((m_f, Fraction(c_i), x2, y2_f.numerator))

    return int_pool, origin_pool, half_pool


_KP1_INT_POOL, _KP1_ORIGIN_POOL, _KP1_HALF_POOL = _build_kp1_pools()


def _build_kp2_pools() -> tuple[
    list[tuple[Fraction, Fraction, int, int]],
    list[tuple[Fraction, Fraction, int, int]],
]:
    # 2a: grad_point_int -> (m, c, x1, y1) with x1 != 0
    int_pool: list[tuple[Fraction, Fraction, int, int]] = []
    for m_i in (-3, -2, -1, 1, 2, 3):
        for x1 in (-4, -3, -2, -1, 1, 2, 3, 4):
            for c_i in (-5, -4, -3, -2, -1, 0, 1, 2, 3, 4, 5):
                if m_i == -2 and c_i == 5 and x1 == 1:
                    continue  # Exclude lesson.md Worked Example 2
                y1 = m_i * x1 + c_i
                if -6 <= y1 <= 6 and x1 != y1:
                    int_pool.append((Fraction(m_i), Fraction(c_i), x1, y1))

    # 2b: grad_point_half -> (m_half, c_int, x1_even, y1_int)
    half_pool: list[tuple[Fraction, Fraction, int, int]] = []
    for m_f in (Fraction(-1, 2), Fraction(1, 2), Fraction(-3, 2), Fraction(3, 2)):
        for x1 in (-4, -2, 2, 4):
            for c_i in (-4, -3, -2, -1, 1, 2, 3, 4):
                y1_f = m_f * x1 + c_i
                if y1_f.denominator == 1 and -6 <= y1_f.numerator <= 6:
                    half_pool.append((m_f, Fraction(c_i), x1, y1_f.numerator))

    return int_pool, half_pool


_KP2_INT_POOL, _KP2_HALF_POOL = _build_kp2_pools()


def _build_kp3_pools() -> tuple[
    list[tuple[Fraction, Fraction, int, int, int, int]],
    list[tuple[Fraction, Fraction, int, int, int, int]],
    list[tuple[Fraction, Fraction, list[int], list[Fraction]]],
]:
    # 3a: two_points_int -> (m, c, x1, y1, x2, y2) with x1 < x2, neither x == 0
    two_int: list[tuple[Fraction, Fraction, int, int, int, int]] = []
    for m_i in (-3, -2, -1, 1, 2, 3):
        for c_i in (-4, -3, -2, -1, 0, 1, 2, 3, 4):
            for x1 in (-3, -2, -1, 1):
                for x2 in (x1 + 2, x1 + 3):
                    if x2 == 0 or x2 > 4:
                        continue
                    y1 = m_i * x1 + c_i
                    y2 = m_i * x2 + c_i
                    if -6 <= y1 <= 6 and -6 <= y2 <= 6:
                        if m_i == -2 and c_i == 1 and x1 == -2 and x2 == 2:
                            continue  # Exclude lesson.md Worked Example 3
                        two_int.append((Fraction(m_i), Fraction(c_i), x1, y1, x2, y2))

    # 3b: two_points_half -> (m_half, c_int, x1, y1, x2, y2)
    two_half: list[tuple[Fraction, Fraction, int, int, int, int]] = []
    for m_f in (Fraction(-1, 2), Fraction(1, 2), Fraction(-3, 2), Fraction(3, 2)):
        for c_i in (-4, -3, -2, -1, 1, 2, 3, 4):
            for x1, x2 in ((-4, 2), (-2, 2), (-2, 4), (2, 4), (-4, -2)):
                y1_f = m_f * x1 + c_i
                y2_f = m_f * x2 + c_i
                if (
                    y1_f.denominator == 1
                    and y2_f.denominator == 1
                    and -6 <= y1_f.numerator <= 6
                    and -6 <= y2_f.numerator <= 6
                ):
                    two_half.append((m_f, Fraction(c_i), x1, y1_f.numerator, x2, y2_f.numerator))

    # 3c: table_of_values -> (m, c, xs, ys)
    table_pool: list[tuple[Fraction, Fraction, list[int], list[Fraction]]] = []
    x_sets = (
        [-2, -1, 1, 2],
        [-1, 1, 2, 3],
        [-2, 0, 1, 2],
        [-2, 0, 2, 4],
    )
    for m_f in (
        Fraction(-3, 1),
        Fraction(-2, 1),
        Fraction(-1, 1),
        Fraction(1, 1),
        Fraction(2, 1),
        Fraction(3, 1),
        Fraction(-1, 2),
        Fraction(1, 2),
        Fraction(-3, 2),
        Fraction(3, 2),
    ):
        for c_i in (-4, -3, -2, -1, 1, 2, 3, 4):
            for xs in x_sets:
                if m_f.denominator == 2 and xs != [-2, 0, 2, 4]:
                    continue
                ys = [m_f * x + c_i for x in xs]
                if all(-8 <= y <= 8 for y in ys):
                    if m_f == Fraction(-2, 1) and c_i == 1 and xs == [-2, 0, 1, 2]:
                        continue
                    table_pool.append((m_f, Fraction(c_i), xs, ys))

    return two_int, two_half, table_pool


_KP3_TWO_INT_POOL, _KP3_TWO_HALF_POOL, _KP3_TABLE_POOL = _build_kp3_pools()


def _build_kp4_pools() -> tuple[
    list[tuple[int, int, str]],
    list[tuple[int, int, str]],
    list[tuple[int, int, Fraction]],
    list[tuple[Fraction, Fraction, int, int, int, int]],
]:
    # 4a & 4b: special_line_verbal / special_line_diagram -> (a, b, orient)
    spec_pool: list[tuple[int, int, str]] = []
    for a in (-4, -3, -2, -1, 1, 2, 3, 4):
        for b in (-4, -3, -2, -1, 1, 2, 3, 4):
            if a == b or (a == 2 and b == -3):
                continue  # Exclude lesson.md WE4 & avoid ambiguous a == b
            spec_pool.append((a, b, "horiz"))
            spec_pool.append((a, b, "vert"))

    # 4c: two_intercepts_diagram -> (x_int, y_int, m_frac) where m = -y_int / x_int is int or half-int
    two_int_pool: list[tuple[int, int, Fraction]] = []
    for a in (-4, -3, -2, -1, 1, 2, 3, 4):
        for b in (-4, -3, -2, -1, 1, 2, 3, 4):
            if a == 4 and b == 2:
                continue  # Exclude lesson.md Worked Example 5
            m_f = Fraction(-b, a)
            if m_f.denominator in (1, 2) and abs(m_f) <= 3:
                two_int_pool.append((a, b, m_f))

    # 4d: unlabelled_yint_graph -> (m, c, x1, y1, x2, y2) with both points off y-axis inside [-4, 4]
    unlabelled_pool: list[tuple[Fraction, Fraction, int, int, int, int]] = []
    for m_f in (
        Fraction(-2, 1),
        Fraction(-1, 1),
        Fraction(1, 1),
        Fraction(2, 1),
        Fraction(-1, 2),
        Fraction(1, 2),
    ):
        for c_i in (-3, -2, -1, 1, 2, 3):
            for x1 in (-4, -3, -2, -1):
                for x2 in (1, 2, 3, 4):
                    if x2 - x1 < 2:
                        continue
                    y1_f = m_f * x1 + c_i
                    y2_f = m_f * x2 + c_i
                    if (
                        y1_f.denominator == 1
                        and y2_f.denominator == 1
                        and -4 <= y1_f.numerator <= 4
                        and -4 <= y2_f.numerator <= 4
                        and y1_f.numerator != 0
                        and y2_f.numerator != 0
                    ):
                        unlabelled_pool.append(
                            (m_f, Fraction(c_i), x1, y1_f.numerator, x2, y2_f.numerator)
                        )

    return spec_pool, list(spec_pool), two_int_pool, unlabelled_pool


_KP4_SPEC_VERBAL_POOL, _KP4_SPEC_DIAG_POOL, _KP4_INTERCEPTS_POOL, _KP4_UNLABELLED_POOL = (
    _build_kp4_pools()
)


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
def _build_two_point_line_diagram_cached(
    m_num: int,
    m_den: int,
    c_num: int,
    c_den: int,
    p1x: int,
    p1y: int,
    p2x: int,
    p2y: int,
    p1_prefix: str,
    p2_prefix: str,
    show_triangle: bool,
    show_eq_label: bool,
) -> dict[str, Any]:
    domain = _compute_tight_domain([(p1x, p1y), (p2x, p2y)])
    axes = _make_axes_config(domain["xStep"], domain["yStep"])
    m_frac = Fraction(m_num, m_den)
    c_frac = Fraction(c_num, c_den)
    eq_label = _format_eq_canonical(m_frac, c_frac) if show_eq_label else None

    lines = [
        make_cartesian_line(
            "line_main",
            domain=domain,
            slope=float(m_frac),
            y_intercept=float(c_frac),
            label=eq_label,
            style="solid",
            color_role="primary",
            arrows=True,
            highlight_id="line_main",
        )
    ]
    points = [
        make_cartesian_point(
            "pt_1",
            p1x,
            p1y,
            prefix=p1_prefix,
            show_coords=True,
            marker="filled",
            color_role="secondary" if p1x == 0 else "primary",
            highlight_id="pt_1",
        ),
        make_cartesian_point(
            "pt_2",
            p2x,
            p2y,
            prefix=p2_prefix,
            show_coords=True,
            marker="filled",
            color_role="primary",
            highlight_id="pt_2",
        ),
    ]
    annotations = []
    if show_triangle and abs(p2x - p1x) >= 1 and abs(p2y - p1y) >= 1:
        annotations.append(
            make_gradient_triangle(
                "tri_grad",
                (p1x, p1y),
                (p2x, p2y),
                corner="horizontal_first",
                highlight_id="tri_grad",
            )
        )
    alt_text = (
        f"Cartesian plane showing a straight line passing through "
        f"{format_sa_coord(p1x, p1y)} and {format_sa_coord(p2x, p2y)}."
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
        # Retry cleanly without gradient triangle if a tight worked-example triangle collided
        if annotations:
            spec = build_cartesian_spec(
                domain=domain,
                axes=axes,
                lines=lines,
                points=points,
                annotations=[],
                alt_text=alt_text,
            )
            errors = validate_cartesian_spec(spec)
    if errors:
        raise ValueError(f"Invalid line Cartesian spec in {NODE_ID}: {errors}")
    return spec


def _build_two_point_line_diagram(
    m_frac: Fraction,
    c_frac: Fraction,
    p1: tuple[int, int],
    p2: tuple[int, int],
    *,
    p1_prefix: str = "",
    p2_prefix: str = "",
    show_triangle: bool = False,
    show_eq_label: bool = False,
) -> dict[str, Any]:
    return copy.deepcopy(
        _build_two_point_line_diagram_cached(
            m_frac.numerator,
            m_frac.denominator,
            c_frac.numerator,
            c_frac.denominator,
            p1[0],
            p1[1],
            p2[0],
            p2[1],
            p1_prefix,
            p2_prefix,
            show_triangle,
            show_eq_label,
        )
    )


@lru_cache(maxsize=256)
def _build_special_line_diagram_cached(
    a: int,
    b: int,
    orient: str,
    show_eq_label: bool,
) -> dict[str, Any]:
    domain = {"xMin": -5, "xMax": 5, "yMin": -5, "yMax": 5, "xStep": 1, "yStep": 1}
    axes = _make_axes_config(1, 1)
    if orient == "horiz":
        lbl = format_sa_linear_equation(slope=0, y_intercept=b) if show_eq_label else None
        line = make_cartesian_line(
            "line_spec",
            domain=domain,
            slope=0.0,
            y_intercept=float(b),
            label=lbl,
            style="solid",
            color_role="primary",
            arrows=True,
            highlight_id="line_spec",
        )
        desc = "horizontal straight line"
    else:
        lbl = format_sa_linear_equation(vertical_x=a) if show_eq_label else None
        line = make_cartesian_line(
            "line_spec",
            domain=domain,
            vertical_x=float(a),
            label=lbl,
            style="solid",
            color_role="secondary",
            arrows=True,
            highlight_id="line_spec",
        )
        desc = "vertical straight line"

    points = [
        make_cartesian_point(
            "pt_p",
            a,
            b,
            prefix="P",
            show_coords=True,
            marker="filled",
            color_role="accent",
            highlight_id="pt_p",
        )
    ]
    spec = build_cartesian_spec(
        domain=domain,
        axes=axes,
        lines=[line],
        points=points,
        alt_text=f"Cartesian plane showing a {desc} passing through P{format_sa_coord(a, b)}.",
    )
    errors = validate_cartesian_spec(spec)
    if errors:
        raise ValueError(f"Invalid special-line Cartesian spec in {NODE_ID}: {errors}")
    return spec


def _build_special_line_diagram(
    a: int,
    b: int,
    orient: str,
    *,
    show_eq_label: bool,
) -> dict[str, Any]:
    return copy.deepcopy(_build_special_line_diagram_cached(a, b, orient, show_eq_label))


# ---------------------------------------------------------------------------
# Parameter Sampling
# ---------------------------------------------------------------------------


def _sample_params(
    task_id: str,
    sub_variant: str,
    seed: int | None,
    rng: random.Random,
) -> dict[str, Any]:
    if sub_variant == "graph_int_yint":
        m_f, c_f, x2, y2 = _pick_from_pool(_KP1_INT_POOL, seed, rng, salt=101)
        return {
            "task_id": task_id,
            "sub_variant": sub_variant,
            "m": m_f,
            "c": c_f,
            "x1": 0,
            "y1": int(c_f),
            "x2": x2,
            "y2": y2,
            "ans_display": _format_eq_canonical(m_f, c_f),
        }

    if sub_variant == "graph_origin_line":
        m_f, c_f, x2, y2 = _pick_from_pool(_KP1_ORIGIN_POOL, seed, rng, salt=102)
        return {
            "task_id": task_id,
            "sub_variant": sub_variant,
            "m": m_f,
            "c": c_f,
            "x1": 0,
            "y1": 0,
            "x2": x2,
            "y2": y2,
            "ans_display": _format_eq_canonical(m_f, c_f),
        }

    if sub_variant == "graph_half_grad":
        m_f, c_f, x2, y2 = _pick_from_pool(_KP1_HALF_POOL, seed, rng, salt=103)
        return {
            "task_id": task_id,
            "sub_variant": sub_variant,
            "m": m_f,
            "c": c_f,
            "x1": 0,
            "y1": int(c_f),
            "x2": x2,
            "y2": y2,
            "ans_display": _format_eq_canonical(m_f, c_f),
        }

    if sub_variant == "grad_point_int":
        m_f, c_f, x1, y1 = _pick_from_pool(_KP2_INT_POOL, seed, rng, salt=201)
        return {
            "task_id": task_id,
            "sub_variant": sub_variant,
            "m": m_f,
            "c": c_f,
            "x1": x1,
            "y1": y1,
            "ans_display": _format_eq_canonical(m_f, c_f),
        }

    if sub_variant == "grad_point_half":
        m_f, c_f, x1, y1 = _pick_from_pool(_KP2_HALF_POOL, seed, rng, salt=202)
        return {
            "task_id": task_id,
            "sub_variant": sub_variant,
            "m": m_f,
            "c": c_f,
            "x1": x1,
            "y1": y1,
            "ans_display": _format_eq_canonical(m_f, c_f),
        }

    if sub_variant == "two_points_int":
        m_f, c_f, x1, y1, x2, y2 = _pick_from_pool(_KP3_TWO_INT_POOL, seed, rng, salt=301)
        return {
            "task_id": task_id,
            "sub_variant": sub_variant,
            "m": m_f,
            "c": c_f,
            "x1": x1,
            "y1": y1,
            "x2": x2,
            "y2": y2,
            "ans_display": _format_eq_canonical(m_f, c_f),
        }

    if sub_variant == "two_points_half":
        m_f, c_f, x1, y1, x2, y2 = _pick_from_pool(_KP3_TWO_HALF_POOL, seed, rng, salt=302)
        return {
            "task_id": task_id,
            "sub_variant": sub_variant,
            "m": m_f,
            "c": c_f,
            "x1": x1,
            "y1": y1,
            "x2": x2,
            "y2": y2,
            "ans_display": _format_eq_canonical(m_f, c_f),
        }

    if sub_variant == "table_of_values":
        m_f, c_f, xs, ys = _pick_from_pool(_KP3_TABLE_POOL, seed, rng, salt=303)
        return {
            "task_id": task_id,
            "sub_variant": sub_variant,
            "m": m_f,
            "c": c_f,
            "xs": list(xs),
            "ys": list(ys),
            "x1": xs[0],
            "y1": int(ys[0]),
            "x2": xs[-1],
            "y2": int(ys[-1]),
            "ans_display": _format_eq_canonical(m_f, c_f),
        }

    if sub_variant in ("special_line_verbal", "special_line_diagram"):
        pool = _KP4_SPEC_VERBAL_POOL if sub_variant == "special_line_verbal" else _KP4_SPEC_DIAG_POOL
        salt = 401 if sub_variant == "special_line_verbal" else 402
        a, b, orient = _pick_from_pool(pool, seed, rng, salt=salt)
        ans = (
            format_sa_linear_equation(slope=0, y_intercept=b)
            if orient == "horiz"
            else format_sa_linear_equation(vertical_x=a)
        )
        return {
            "task_id": task_id,
            "sub_variant": sub_variant,
            "a": a,
            "b": b,
            "orient": orient,
            "m": Fraction(0) if orient == "horiz" else None,
            "c": Fraction(b) if orient == "horiz" else None,
            "ans_display": ans,
        }

    if sub_variant == "two_intercepts_diagram":
        x_int, y_int, m_f = _pick_from_pool(_KP4_INTERCEPTS_POOL, seed, rng, salt=403)
        c_f = Fraction(y_int)
        return {
            "task_id": task_id,
            "sub_variant": sub_variant,
            "m": m_f,
            "c": c_f,
            "x_int": x_int,
            "y_int": y_int,
            "ans_display": _format_eq_canonical(m_f, c_f),
        }

    # unlabelled_yint_graph
    m_f, c_f, x1, y1, x2, y2 = _pick_from_pool(_KP4_UNLABELLED_POOL, seed, rng, salt=404)
    return {
        "task_id": task_id,
        "sub_variant": sub_variant,
        "m": m_f,
        "c": c_f,
        "x1": x1,
        "y1": y1,
        "x2": x2,
        "y2": y2,
        "ans_display": _format_eq_canonical(m_f, c_f),
    }


# ---------------------------------------------------------------------------
# Problem & Worked-Example Rendering (One '=' Per Line, SA CAPS Notation)
# ---------------------------------------------------------------------------


def _render_problem_parts(
    task_id: str,
    params: dict[str, Any],
    *,
    is_worked_example: bool,
) -> dict[str, Any]:
    sv = params["sub_variant"]

    # ---------------- KP 1: Directly From a Straight-Line Graph ----------------
    if sv in ("graph_int_yint", "graph_origin_line", "graph_half_grad"):
        m_f: Fraction = params["m"]
        c_f: Fraction = params["c"]
        x1, y1 = params["x1"], params["y1"]
        x2, y2 = params["x2"], params["y2"]
        dy = y2 - y1
        dx = x2 - x1
        m_sa = _frac_to_sa_latex(m_f)
        c_i = int(c_f)
        eq_canon = params["ans_display"]
        eq_latex = _format_eq_latex(m_f, c_f)

        p1_str = _sa_coord_latex(x1, y1)
        p2_str = _sa_coord_latex(x2, y2)

        if sv == "graph_origin_line":
            prompt_sa = (
                f"Analyse the straight-line graph passing through the origin ${p1_str}$ and ${p2_str}$ "
                f"on the Cartesian plane below. Write the equation of the line in the form $y = mx + c$ "
                f"(or $y = mx$ when $c = 0$)."
            )
        else:
            prompt_sa = (
                f"Analyse the straight-line graph passing through ${p1_str}$ and ${p2_str}$ "
                f"on the Cartesian plane below. Write the equation of the line in the form $y = mx + c$."
            )

        steps_sa = [
            f"Read the $y$-intercept directly from the $y$-axis: the line crosses at ${p1_str}$, so $c = {c_i}$.",
            f"Calculate the gradient $m$ between ${p1_str}$ and ${p2_str}$:",
            f"$m = \\dfrac{{{y2} - {_bracket_neg(y1)}}}{{{x2} - {_bracket_neg(x1)}}}$",
            f"$m = \\dfrac{{{dy}}}{{{dx}}}$",
            f"$m = {m_sa}$",
            "Substitute $m$ and $c$ into $y = mx + c$:",
            f"${eq_latex}$",
        ]
        modelled_steps = [
            WorkedExampleStep(
                step_latex=f"$c = {c_i}$",
                explanation_short=f"Read the $y$-intercept directly where the line crosses the $y$-axis at ${p1_str}$.",
            ),
            WorkedExampleStep(
                step_latex=f"$m = \\dfrac{{{y2} - {_bracket_neg(y1)}}}{{{x2} - {_bracket_neg(x1)}}}$",
                explanation_short=f"Set up the gradient formula using ${p1_str}$ and ${p2_str}$, then simplify to find $m$ and write $y = mx + c$.",
            ),
        ]
        diagram = _build_two_point_line_diagram(
            m_f,
            c_f,
            (x1, y1),
            (x2, y2),
            show_triangle=is_worked_example,
            show_eq_label=False,
        )
        return {
            "prompt_sa": prompt_sa,
            "target_list": [eq_canon],
            "steps_sa": steps_sa,
            "modelled_steps": modelled_steps,
            "faded_prompt": r"$m = \square$",
            "faded_canonical": _frac_to_sa_str(m_f),
            "diagram_spec": diagram,
        }

    # ---------------- KP 2: Given Gradient m and One Point ----------------
    if sv in ("grad_point_int", "grad_point_half"):
        m_f = params["m"]
        c_f = params["c"]
        x1, y1 = params["x1"], params["y1"]
        c_i = int(c_f)
        mx1_i = int(m_f * x1)
        m_disp = _frac_to_sa_latex(m_f) if m_f.denominator == 1 else _frac_to_dfrac_latex(m_f)
        m_sa = _frac_to_sa_latex(m_f)
        eq_canon = params["ans_display"]
        eq_latex = _format_eq_latex(m_f, c_f)
        pt_str = _sa_coord_latex(x1, y1)

        if sv == "grad_point_half":
            prompt_sa = (
                f"A straight line has gradient $m = {m_disp}$ (or ${m_sa}$) and passes through the point "
                f"$P{pt_str}$. Show your substitution on paper to solve for $c$, then write the equation "
                f"of the line in the form $y = mx + c$."
            )
        else:
            prompt_sa = (
                f"A straight line has gradient $m = {m_disp}$ and passes through the point $P{pt_str}$. "
                f"Work in your exercise book to solve for $c$, then write the equation of the line "
                f"in the form $y = mx + c$."
            )

        steps_sa = [
            f"Write the standard equation $y = mx + c$ and substitute $m = {m_sa}$:",
            f"$y = {m_sa}x + c$" if m_f not in (1, -1) else (
                "$y = x + c$" if m_f == 1 else "$y = -x + c$"
            ),
            f"Substitute the point $P{pt_str}$ into the equation:",
            f"${y1} = {m_sa}({x1}) + c$",
            f"${y1} = {mx1_i} + c$",
            f"$c = {c_i}$",
            "Write the final equation in $y = mx + c$ form:",
            f"${eq_latex}$",
        ]
        modelled_steps = [
            WorkedExampleStep(
                step_latex=f"${y1} = {m_sa}({x1}) + c$",
                explanation_short=f"Substitute $m = {m_sa}$ and the coordinates of $P{pt_str}$ into $y = mx + c$.",
            ),
            WorkedExampleStep(
                step_latex=f"$c = {y1} - {_bracket_neg(mx1_i)}$",
                explanation_short=f"Simplify ${m_sa}({x1})$ to ${mx1_i}$ and isolate $c$ to finish writing $y = mx + c$.",
            ),
        ]
        diagram = (
            _build_two_point_line_diagram(
                m_f,
                c_f,
                (0, c_i),
                (x1, y1),
                p2_prefix="P",
                show_triangle=False,
                show_eq_label=False,
            )
            if is_worked_example
            else None
        )
        return {
            "prompt_sa": prompt_sa,
            "target_list": [eq_canon],
            "steps_sa": steps_sa,
            "modelled_steps": modelled_steps,
            "faded_prompt": r"$c = \square$",
            "faded_canonical": str(c_i),
            "diagram_spec": diagram,
        }

    # ---------------- KP 3: Two Points or Table of Values ----------------
    if sv in ("two_points_int", "two_points_half", "table_of_values"):
        m_f = params["m"]
        c_f = params["c"]
        x1, y1 = params["x1"], params["y1"]
        x2, y2 = params["x2"], params["y2"]
        dy = y2 - y1
        dx = x2 - x1
        c_i = int(c_f)
        mx2_i = int(m_f * x2)
        m_sa = _frac_to_sa_latex(m_f)
        eq_canon = params["ans_display"]
        eq_latex = _format_eq_latex(m_f, c_f)
        p1_str = _sa_coord_latex(x1, y1)
        p2_str = _sa_coord_latex(x2, y2)

        if sv == "table_of_values":
            table_md = _format_table_markdown(params["xs"], params["ys"])
            prompt_sa = (
                "The table below shows ordered pairs $(x\\ ;\\ y)$ lying on a straight line.\n\n"
                f"{table_md}\n\n"
                "Calculate the gradient $m$ and the $y$-intercept $c$ on paper, then write the equation "
                "of the straight line in the form $y = mx + c$."
            )
            pt_intro = f"Select two ordered pairs from the table, ${p1_str}$ and ${p2_str}$, and calculate $m$:"
        else:
            prompt_sa = (
                f"A straight line passes through the points $A{p1_str}$ and $B{p2_str}$. "
                f"Calculate the gradient $m$ and solve for $c$ on paper, then write the equation "
                f"of the line in the form $y = mx + c$."
            )
            pt_intro = f"Calculate the gradient $m$ using $A{p1_str}$ and $B{p2_str}$:"

        steps_sa = [
            pt_intro,
            f"$m = \\dfrac{{{y2} - {_bracket_neg(y1)}}}{{{x2} - {_bracket_neg(x1)}}}$",
            f"$m = \\dfrac{{{dy}}}{{{dx}}}$",
            f"$m = {m_sa}$",
            f"Substitute $m = {m_sa}$ and ${p2_str}$ into $y = mx + c$ to solve for $c$:",
            f"${y2} = {m_sa}({x2}) + c$",
            f"${y2} = {mx2_i} + c$",
            f"$c = {c_i}$",
            f"Write the final equation: ${eq_latex}$.",
        ]
        modelled_steps = [
            WorkedExampleStep(
                step_latex=f"$m = {m_sa}$",
                explanation_short=f"Use $m = \\dfrac{{y_2 - y_1}}{{x_2 - x_1}}$ with ${p1_str}$ and ${p2_str}$ to obtain the gradient.",
            ),
            WorkedExampleStep(
                step_latex=f"$c = {y2} - {_bracket_neg(mx2_i)}$",
                explanation_short=f"Substitute $m = {m_sa}$ and ${p2_str}$ into $y = mx + c$ and isolate $c$.",
            ),
        ]
        diagram = (
            _build_two_point_line_diagram(
                m_f,
                c_f,
                (x1, y1),
                (x2, y2),
                p1_prefix="A",
                p2_prefix="B",
                show_triangle=False,
                show_eq_label=False,
            )
            if is_worked_example
            else None
        )
        return {
            "prompt_sa": prompt_sa,
            "target_list": [eq_canon],
            "steps_sa": steps_sa,
            "modelled_steps": modelled_steps,
            "faded_prompt": r"$c = \square$",
            "faded_canonical": str(c_i),
            "diagram_spec": diagram,
        }

    # ---------------- KP 4a & 4b: Special Lines (Verbal & Diagram) ----------------
    if sv in ("special_line_verbal", "special_line_diagram"):
        a, b = params["a"], params["b"]
        orient = params["orient"]
        ans = params["ans_display"]
        pt_str = _sa_coord_latex(a, b)

        if orient == "horiz":
            if sv == "special_line_verbal":
                prompt_sa = (
                    f"Determine the equation of the **horizontal** straight line (parallel to the $x$-axis) "
                    f"that passes through the point $P{pt_str}$. "
                    f"Write the equation of the line in the form $y = c$ or $x = k$."
                )
            else:
                prompt_sa = (
                    f"The Cartesian plane below shows a **horizontal** straight line passing through $P{pt_str}$. "
                    f"Write the equation of this line in the form $y = c$ or $x = k$."
                )
            steps_sa = [
                "A horizontal line is parallel to the $x$-axis, so its gradient is $m = 0$ and its $y$-coordinate stays constant.",
                f"Because the line passes through $P{pt_str}$, every point on the line has $y = {b}$.",
                f"The equation of the line is ${ans}$.",
            ]
            b_expr = f"0 - {abs(b)}" if b < 0 else f"0 + {b}"
            modelled_steps = [
                WorkedExampleStep(
                    step_latex="$m = 0$",
                    explanation_short="A horizontal line parallel to the $x$-axis has gradient $0$ and constant $y$-coordinate.",
                ),
                WorkedExampleStep(
                    step_latex=f"$y = {b_expr}$",
                    explanation_short=f"Read the vertical $y$-coordinate from $P{pt_str}$ to write the constant $y$-value.",
                ),
            ]
            faded_prompt = r"$y = \square$"
            faded_canonical = str(b)
        else:
            if sv == "special_line_verbal":
                prompt_sa = (
                    f"Determine the equation of the **vertical** straight line (parallel to the $y$-axis) "
                    f"that passes through the point $P{pt_str}$. "
                    f"Write the equation of the line in the form $y = c$ or $x = k$."
                )
            else:
                prompt_sa = (
                    f"The Cartesian plane below shows a **vertical** straight line passing through $P{pt_str}$. "
                    f"Write the equation of this line in the form $y = c$ or $x = k$."
                )
            steps_sa = [
                "A vertical line is parallel to the $y$-axis, so its gradient is undefined and its $x$-coordinate stays constant.",
                f"Because the line passes through $P{pt_str}$, every point on the line has $x = {a}$.",
                f"The equation of the line is ${ans}$.",
            ]
            a_expr = f"0 - {abs(a)}" if a < 0 else f"0 + {a}"
            modelled_steps = [
                WorkedExampleStep(
                    step_latex=f"$x = {a_expr}$",
                    explanation_short=f"A vertical line parallel to the $y$-axis keeps the horizontal $x$-coordinate of $P{pt_str}$ constant.",
                ),
            ]
            faded_prompt = r"$x = \square$"
            faded_canonical = str(a)

        diagram = (
            _build_special_line_diagram(a, b, orient, show_eq_label=False)
            if (sv == "special_line_diagram" or is_worked_example)
            else None
        )
        return {
            "prompt_sa": prompt_sa,
            "target_list": [ans],
            "steps_sa": steps_sa,
            "modelled_steps": modelled_steps,
            "faded_prompt": faded_prompt,
            "faded_canonical": faded_canonical,
            "diagram_spec": diagram,
        }

    # ---------------- KP 4c: Two Intercepts Diagram ----------------
    if sv == "two_intercepts_diagram":
        x_int, y_int = params["x_int"], params["y_int"]
        m_f = params["m"]
        c_f = params["c"]
        m_sa = _frac_to_sa_latex(m_f)
        eq_canon = params["ans_display"]
        eq_latex = _format_eq_latex(m_f, c_f)
        px_str = _sa_coord_latex(x_int, 0)
        py_str = _sa_coord_latex(0, y_int)

        prompt_sa = (
            f"The straight line shown on the Cartesian plane below crosses the $x$-axis at ${px_str}$ "
            f"and the $y$-axis at ${py_str}$. Determine the equation of the line in the form $y = mx + c$."
        )
        steps_sa = [
            f"Read the $y$-intercept directly from ${py_str}$: $c = {y_int}$.",
            f"Calculate the gradient $m$ using ${px_str}$ and ${py_str}$:",
            f"$m = \\dfrac{{{y_int} - 0}}{{0 - {_bracket_neg(x_int)}}}$",
            f"$m = \\dfrac{{{y_int}}}{{{-x_int}}}$",
            f"$m = {m_sa}$",
            f"Substitute $m$ and $c$ into $y = mx + c$: ${eq_latex}$.",
        ]
        modelled_steps = [
            WorkedExampleStep(
                step_latex=f"$c = {y_int}$",
                explanation_short=f"The $y$-intercept ${py_str}$ gives the constant term $c$ directly.",
            ),
            WorkedExampleStep(
                step_latex=f"$m = \\dfrac{{{y_int} - 0}}{{0 - {_bracket_neg(x_int)}}}$",
                explanation_short=f"Set up the gradient formula using ${px_str}$ and ${py_str}$, then simplify to find $m$.",
            ),
        ]
        diagram = _build_two_point_line_diagram(
            m_f,
            c_f,
            (0, y_int),
            (x_int, 0),
            show_triangle=False,
            show_eq_label=False,
        )
        return {
            "prompt_sa": prompt_sa,
            "target_list": [eq_canon],
            "steps_sa": steps_sa,
            "modelled_steps": modelled_steps,
            "faded_prompt": r"$m = \square$",
            "faded_canonical": _frac_to_sa_str(m_f),
            "diagram_spec": diagram,
        }

    # ---------------- KP 4d: Unlabelled y-Intercept Graph (Algebraic Solve) ----------------
    m_f = params["m"]
    c_f = params["c"]
    x1, y1 = params["x1"], params["y1"]
    x2, y2 = params["x2"], params["y2"]
    dy = y2 - y1
    dx = x2 - x1
    c_i = int(c_f)
    mx2_i = int(m_f * x2)
    m_sa = _frac_to_sa_latex(m_f)
    eq_canon = params["ans_display"]
    eq_latex = _format_eq_latex(m_f, c_f)
    p1_str = _sa_coord_latex(x1, y1)
    p2_str = _sa_coord_latex(x2, y2)

    prompt_sa = (
        f"The straight line shown on the Cartesian plane below passes through $A{p1_str}$ and $B{p2_str}$ "
        f"(the $y$-intercept is not labelled). Calculate $m$ and solve algebraically for $c$ on paper, "
        f"then write the equation of the line in the form $y = mx + c$."
    )
    steps_sa = [
        f"Calculate the gradient $m$ using $A{p1_str}$ and $B{p2_str}$:",
        f"$m = \\dfrac{{{y2} - {_bracket_neg(y1)}}}{{{x2} - {_bracket_neg(x1)}}}$",
        f"$m = \\dfrac{{{dy}}}{{{dx}}}$",
        f"$m = {m_sa}$",
        f"Substitute $m = {m_sa}$ and point $B{p2_str}$ into $y = mx + c$:",
        f"${y2} = {m_sa}({x2}) + c$",
        f"${y2} = {mx2_i} + c$",
        f"$c = {c_i}$",
        f"Write the final equation: ${eq_latex}$.",
    ]
    modelled_steps = [
        WorkedExampleStep(
            step_latex=f"$m = {m_sa}$",
            explanation_short=f"Calculate the gradient from $A{p1_str}$ and $B{p2_str}$.",
        ),
        WorkedExampleStep(
            step_latex=f"$c = {y2} - {_bracket_neg(mx2_i)}$",
            explanation_short=f"Substitute $m = {m_sa}$ and $B{p2_str}$ into $y = mx + c$ and isolate $c$.",
        ),
    ]
    diagram = _build_two_point_line_diagram(
        m_f,
        c_f,
        (x1, y1),
        (x2, y2),
        p1_prefix="A",
        p2_prefix="B",
        show_triangle=False,
        show_eq_label=False,
    )
    return {
        "prompt_sa": prompt_sa,
        "target_list": [eq_canon],
        "steps_sa": steps_sa,
        "modelled_steps": modelled_steps,
        "faded_prompt": r"$c = \square$",
        "faded_canonical": str(c_i),
        "diagram_spec": diagram,
    }


def _build_worked_example(kp_level: int, we_rendered: dict[str, Any]) -> InteractiveWorkedExample:
    return InteractiveWorkedExample(
        rule_summary_sa_latex=_RULE_SUMMARY_BY_KP[kp_level],
        example_prompt_sa_latex=we_rendered["prompt_sa"],
        modelled_steps=we_rendered["modelled_steps"],
        faded_step_prompt_latex=we_rendered["faded_prompt"],
        faded_step_canonical_answer=we_rendered["faded_canonical"],
        diagram_spec=we_rendered["diagram_spec"],
    )


# ---------------------------------------------------------------------------
# Distractors, Misconceptions & Spoiler-Free Socratic Steps
# ---------------------------------------------------------------------------


def _build_distractors_and_misconceptions(
    params: dict[str, Any],
    target_list: list[str],
    rng: random.Random,
) -> tuple[list[Any], str, dict[str, str], list[SocraticStepServerOnly]]:
    sv = params["sub_variant"]
    ans = target_list[0]
    misconceptions: dict[str, str] = {}

    if sv in ("special_line_verbal", "special_line_diagram"):
        a, b = params["a"], params["b"]
        orient = params["orient"]
        if orient == "horiz":
            raw_dists = [f"x = {b}", f"y = {a}", f"y = {-b}", f"x = {a}"]
            misconceptions[f"x = {b}"] = (
                "A horizontal line has constant $y$-value, so its equation has the form $y = c$, not $x = k$."
            )
            misconceptions[f"y = {a}"] = (
                "Check which coordinate of the point is the vertical $y$-value — always read $(x\\ ;\\ y)$ carefully."
            )
            hint1 = "Remember that a horizontal line parallel to the $x$-axis keeps its vertical $y$-coordinate constant at every point."
            hint2 = "Read the $y$-coordinate of the given point $P(x\\ ;\\ y)$ and write the equation in the form $y = c$."
        else:
            raw_dists = [f"y = {a}", f"x = {b}", f"x = {-a}", f"y = {b}"]
            misconceptions[f"y = {a}"] = (
                "A vertical line has constant $x$-value, so its equation has the form $x = k$, not $y = c$."
            )
            misconceptions[f"x = {b}"] = (
                "Check which coordinate of the point is the horizontal $x$-value — always read $(x\\ ;\\ y)$ carefully."
            )
            hint1 = "Remember that a vertical line parallel to the $y$-axis keeps its horizontal $x$-coordinate constant at every point."
            hint2 = "Read the $x$-coordinate of the given point $P(x\\ ;\\ y)$ and write the equation in the form $x = k$."

        unique_dists = []
        for d in raw_dists:
            if d != ans and d not in unique_dists:
                unique_dists.append(d)
        mc_options, correct_opt = build_mc_options(ans, unique_dists, rng, wrap_math=True)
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

    # Slanted y = mx + c tasks
    m_f: Fraction = params["m"]
    c_f: Fraction = params["c"]

    candidates: list[str] = []
    # 1. Swapped m and c (when c != 0 and m != c)
    if c_f != 0 and m_f != c_f:
        swapped = _format_eq_canonical(c_f, m_f)
        candidates.append(swapped)
        misconceptions[swapped] = (
            "Check which value is the gradient ($m$, multiplying $x$) and which value is the $y$-intercept ($c$, the constant term) in $y = mx + c$."
        )
    # 2. Opposite sign on gradient m
    neg_m = _format_eq_canonical(-m_f, c_f)
    candidates.append(neg_m)
    misconceptions[neg_m] = (
        "Check the sign of your gradient ($m$): verify whether the line slopes upward (positive) or downward (negative) from left to right."
    )
    # 3. Opposite sign on y-intercept c (when c != 0)
    if c_f != 0:
        neg_c = _format_eq_canonical(m_f, -c_f)
        candidates.append(neg_c)
        misconceptions[neg_c] = (
            "Check the sign of your $y$-intercept ($c$): recheck where the line crosses the $y$-axis or your substitution when solving for $c$."
        )
    # 4. Additional clean distractors
    for dm, dc in ((Fraction(1), Fraction(0)), (Fraction(0), Fraction(1)), (Fraction(-1), Fraction(1))):
        alt_m = m_f + dm
        if alt_m == 0:
            alt_m = m_f + Fraction(2)
        alt_eq = _format_eq_canonical(alt_m, c_f + dc)
        candidates.append(alt_eq)

    unique_dists_tex: list[str] = []
    ans_tex = ans.replace(",", "{,}")
    for d in candidates:
        d_tex = d.replace(",", "{,}")
        if d != ans and d_tex != ans_tex and d_tex not in unique_dists_tex:
            unique_dists_tex.append(d_tex)

    mc_options, correct_opt = build_mc_options(ans_tex, unique_dists_tex, rng, wrap_math=True)

    if sv in ("graph_int_yint", "graph_origin_line", "graph_half_grad"):
        hint1 = "Start by reading where the line crosses the $y$-axis to identify $c$, then use the two marked points to calculate the gradient $m = \\dfrac{\\Delta y}{\\Delta x}$."
        hint2 = "Substitute your values of $m$ and $c$ into $y = mx + c$ (remembering that $m$ multiplies $x$ and $c$ is the constant term)."
    elif sv in ("grad_point_int", "grad_point_half"):
        hint1 = "Write $y = mx + c$ on paper, substitute the given gradient $m$ and the coordinates $(x\\ ;\\ y)$ of point $P$, and solve for $c$."
        hint2 = "Once you have solved for $c$ (watching negative signs carefully), write the complete equation in the form $y = mx + c$."
    elif sv == "table_of_values":
        hint1 = "Pick any two $(x\\ ;\\ y)$ columns from the table and calculate the gradient using $m = \\dfrac{y_2 - y_1}{x_2 - x_1}$."
        hint2 = "Substitute $m$ and one $(x\\ ;\\ y)$ pair from the table into $y = mx + c$ to solve for $c$, then write the full equation."
    elif sv == "two_intercepts_diagram":
        hint1 = "Use the $y$-intercept $(0\\ ;\\ b)$ directly for $c$, and use both intercepts to calculate the gradient $m = \\dfrac{y_2 - y_1}{x_2 - x_1}$."
        hint2 = "Check whether the line slopes upward (positive $m$) or downward (negative $m$), then write the full equation $y = mx + c$."
    else:
        hint1 = "First calculate the gradient $m = \\dfrac{y_2 - y_1}{x_2 - x_1}$ from the two given points $A$ and $B$, using brackets around negative coordinates."
        hint2 = "Substitute $m$ and either point into $y = mx + c$ on paper to solve for $c$, then write the complete equation $y = mx + c$."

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
        cand_seed = (seed + 7 + retry * 3) if seed is not None else None
        cand_rng = make_rng(NODE_ID, kp_level, seed, salt=701 + retry)
        cand_params = _sample_params(task_id, sub_variant, cand_seed, cand_rng)
        cand_rendered = _render_problem_parts(task_id, cand_params, is_worked_example=True)
        if (
            cand_params != active_params
            and tuple(cand_rendered["target_list"]) != active_target
            and cand_rendered["faded_canonical"] not in active_target
            and cand_rendered["prompt_sa"] != active_prompt
        ):
            return cand_params

    return _sample_params(task_id, sub_variant, None, make_rng(NODE_ID, kp_level, seed, salt=999))


# ---------------------------------------------------------------------------
# Registered Generator Class
# ---------------------------------------------------------------------------


@register_node_generator(NODE_ID)
class DeterminingEquationOfStraightLineGenerator(QuestionGenerator):
    """Atomic micro-generator for gr9_pfa_018: Determining the Equation of a Straight Line."""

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
            alt_key = f"y = {fallback_idx + 5}x + {fallback_idx + 7}"
            if alt_key not in rendered["target_list"] and alt_key not in misconceptions:
                misconceptions[alt_key] = (
                    "Write $y = mx + c$ on paper, recheck your gradient $m$, and verify $c$ by substituting a known point."
                )
            fallback_idx += 1

        seed_params_safe: dict[str, Any] = {}
        for k, v in params.items():
            if isinstance(v, Fraction):
                seed_params_safe[k] = _frac_to_sa_str(v)
            elif isinstance(v, list) and v and isinstance(v[0], Fraction):
                seed_params_safe[k] = [_frac_to_sa_str(item) for item in v]
            elif isinstance(v, tuple):
                seed_params_safe[k] = list(v)
            else:
                seed_params_safe[k] = v

        m_raw = params.get("m")
        c_raw = params.get("c")
        seed_params_safe["m_val"] = float(m_raw) if m_raw is not None else None
        seed_params_safe["c_val"] = float(c_raw) if c_raw is not None else None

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
