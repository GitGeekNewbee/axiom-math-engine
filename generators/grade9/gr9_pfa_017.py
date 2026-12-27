"""Standalone micro-generator for gr9_pfa_017: Sketching and Interpreting Straight-Line Graphs.

Covers a 4-KP Grade 9 CAPS mastery progression using the Stage 0 deterministic
Cartesian Plane Renderer (``kind: "cartesian"`` v1.0):
  - KP 1: Sketching with the table method (ordered pairs to line, missing table outputs
          including exact SA decimal commas, and reading a point on the sketched line)
  - KP 2: Sketching with the dual-intercept method (matching a slope-intercept or
          standard-form equation to labelled lines A/B/C, or finding the exact second
          intercept in SA (x ; y) form)
  - KP 3: Sketching with the gradient-intercept method (stepping from (0 ; c) by run Δx
          and rise Δy to the next plotted point) and interpreting special horizontal (y = c)
          and vertical (x = k) line pairs on the same Cartesian plane
  - KP 4: Reading and interpreting points of intersection (MOTS / HOTS) — two slanted lines
          or a slanted line with a special line, giving the exact intersection (x ; y) or the
          x-value where f(x) = g(x), with graphical and algebraic verification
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
    MultipleChoiceOption,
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

NODE_ID = "gr9_pfa_017"

_RULE_SUMMARY_BY_KP: dict[int, str] = {
    1: (
        "**Sketching With the Table Method (Ordered Pairs to Line):**\n"
        "1. Substitute each domain value $x$ into $y = mx + c$ on paper to calculate its matching output $y$.\n"
        "2. Plot each ordered pair $(x\\ ;\\ y)$ — moving **horizontally ($x$) first**, then **vertically ($y$) second**.\n"
        "3. Rule a straight line through the plotted points and check that every table entry lies on the line."
    ),
    2: (
        "**Sketching With the Dual-Intercept Method:**\n"
        "1. Find the **$y$-intercept** $(0\\ ;\\ y_{\\text{int}})$ by substituting $x = 0$ into the equation.\n"
        "2. Find the **$x$-intercept** $(x_{\\text{int}}\\ ;\\ 0)$ by substituting $y = 0$ and solving for $x$.\n"
        "3. Plot both intercepts on the axes and rule a straight line through them."
    ),
    3: (
        "**Gradient–Intercept Method and Special Lines:**\n"
        "1. From $y = mx + c$, plot the $y$-intercept $(0\\ ;\\ c)$ first, then step right by $\\Delta x$ (run) and up/down by $\\Delta y$ (rise) from $m = \\dfrac{\\Delta y}{\\Delta x}$.\n"
        "2. A **horizontal line** has constant $y$-value ($y = c$, gradient $0$); a **vertical line** has constant $x$-value ($x = k$, undefined gradient).\n"
        "3. A horizontal line $y = c$ and vertical line $x = k$ always intersect at $(k\\ ;\\ c)$."
    ),
    4: (
        "**Reading and Interpreting Points of Intersection:**\n"
        "1. Locate where the two straight lines cross on the Cartesian plane and read the **horizontal $x$-value first**, then the **vertical $y$-value second** in $(x\\ ;\\ y)$ form.\n"
        "2. At the point of intersection, both equations produce the same $y$-value for the same $x$-value: $f(x) = g(x)$.\n"
        "3. Always verify your graphical reading algebraically on paper with one equals sign per line."
    ),
}

_TIER_SLOTS: dict[int, list[tuple[str, str]]] = {
    1: [
        ("pfa_sketch_table_method", "table_missing_y_int"),
        ("pfa_sketch_table_method", "table_missing_y_half"),
        ("pfa_sketch_table_method", "table_point_on_sketched_line"),
    ],
    2: [
        ("pfa_dual_intercept_match_graph", "match_line_slope_int"),
        ("pfa_dual_intercept_second_intercept", "second_intercept_slope_int"),
        ("pfa_dual_intercept_match_graph", "match_line_std_form"),
        ("pfa_dual_intercept_second_intercept", "second_intercept_std_form"),
    ],
    3: [
        ("pfa_gradient_intercept_and_special", "grad_int_next_point"),
        ("pfa_gradient_intercept_and_special", "special_lines_intersection"),
        ("pfa_gradient_intercept_and_special", "special_lines_write_eq"),
    ],
    4: [
        ("pfa_intersection_interpretation", "intersect_two_slanted_coord"),
        ("pfa_intersection_interpretation", "intersect_slanted_special_coord"),
        ("pfa_intersection_interpretation", "intersect_solve_x_equal"),
    ],
}


# ---------------------------------------------------------------------------
# Formatting Helpers (Decimal + Fraction, Zero Raw Python round())
# ---------------------------------------------------------------------------


def _frac_to_latex(frac: Fraction) -> str:
    if frac.denominator == 1:
        return str(frac.numerator)
    if frac.numerator < 0:
        return f"-\\dfrac{{{abs(frac.numerator)}}}{{{frac.denominator}}}"
    return f"\\dfrac{{{frac.numerator}}}{{{frac.denominator}}}"


def _frac_to_sa_str(frac: Fraction) -> str:
    """Format an exact integer or terminating half/quarter/fifth Fraction in SA decimal comma form."""
    if frac.denominator == 1:
        return str(frac.numerator)
    val = dec(frac.numerator) / dec(frac.denominator)
    return format_sa_number(val, max_decimals=2)


def _format_slope_intercept_latex(m: Fraction, c: int, lhs: str = "y") -> str:
    """Format ``y = mx + c`` cleanly in LaTeX."""
    if m == Fraction(1):
        m_part = "x"
    elif m == Fraction(-1):
        m_part = "-x"
    elif m.denominator == 1:
        m_part = f"{m.numerator}x"
    else:
        m_part = f"{_frac_to_latex(m)}x"

    if c == 0:
        return f"{lhs} = {m_part}"
    if c > 0:
        return f"{lhs} = {m_part} + {c}"
    return f"{lhs} = {m_part} - {abs(c)}"


def _format_slope_intercept_plain(m: Fraction, c: int) -> str:
    """Format ``y = mx + c`` in plain text for Cartesian line labels (SA notation)."""
    if m.denominator == 1:
        return format_sa_linear_equation(slope=m.numerator, y_intercept=c)
    if m.numerator < 0:
        m_part = f"-({abs(m.numerator)}/{m.denominator})x"
    else:
        m_part = f"({m.numerator}/{m.denominator})x"
    if c == 0:
        return f"y = {m_part}"
    if c > 0:
        return f"y = {m_part} + {c}"
    return f"y = {m_part} - {abs(c)}"


def _format_standard_form_latex(a: int, b: int, rhs: int) -> str:
    """Format ``ax + by = rhs`` cleanly in LaTeX with ``a > 0``."""
    a_term = "x" if a == 1 else f"{a}x"
    if b == 1:
        b_term = " + y"
    elif b == -1:
        b_term = " - y"
    elif b > 0:
        b_term = f" + {b}y"
    else:
        b_term = f" - {abs(b)}y"
    return f"{a_term}{b_term} = {rhs}"


def _format_table_with_missing_markdown(
    xs: list[int],
    ys_display: list[str],
) -> str:
    """Format a compact 4-column Markdown table of (x ; y) values."""
    x_cells = " | ".join(f"${v}$" for v in xs)
    y_cells = " | ".join(f"${v}$" if v != "?" else "$\\mathbf{?}$" for v in ys_display)
    return (
        f"| $x$ (input) | {x_cells} |\n"
        f"| :--- | :---: | :---: | :---: | :---: |\n"
        f"| $y$ (output) | {y_cells} |"
    )


def _sa_coord_latex(x_str: str, y_str: str) -> str:
    lx = x_str.replace(",", "{,}")
    ly = y_str.replace(",", "{,}")
    return f"({lx}\\ ;\\ {ly})"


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


def _build_kp1_pools() -> tuple[
    list[tuple[int, int, list[int], list[int], int]],
    list[tuple[Fraction, int, list[int], list[Fraction], int]],
    list[tuple[int, int, list[int], list[int], int]],
]:
    # 1a: integer table missing y
    int_pool: list[tuple[int, int, list[int], list[int], int]] = []
    for m in (-3, -2, -1, 1, 2, 3):
        for c in (-3, -2, -1, 1, 2, 3):
            if m == 2 and c == -1:
                continue  # Exclude lesson.md Worked Example 1
            xs = [-1, 0, 1, 2] if m in (-2, 2, -1, 1) else [-1, 0, 1, 2]
            ys = [m * x + c for x in xs]
            if all(-5 <= y <= 5 for y in ys):
                for miss_idx in (0, 2, 3):
                    int_pool.append((m, c, xs, ys, miss_idx))

    # 1b: half-integer table missing y (SA decimal comma)
    half_pool: list[tuple[Fraction, int, list[int], list[Fraction], int]] = []
    for m in (Fraction(-1, 2), Fraction(1, 2), Fraction(-3, 2), Fraction(3, 2)):
        for c in (-3, -2, -1, 1, 2, 3):
            xs = [-2, 0, 1, 2]
            ys = [m * x + c for x in xs]
            if all(abs(y) <= 5 for y in ys) and ys[2].denominator == 2:
                half_pool.append((m, c, xs, ys, 2))
            xs2 = [-2, -1, 0, 2]
            ys2 = [m * x + c for x in xs2]
            if all(abs(y) <= 5 for y in ys2) and ys2[1].denominator == 2:
                half_pool.append((m, c, xs2, ys2, 1))

    # 1c: point on sketched line (tx != ty so swapped slip detection is active)
    pt_pool: list[tuple[int, int, list[int], list[int], int]] = []
    for m in (-2, -1, 1, 2):
        for c in (-3, -2, -1, 1, 2, 3):
            if m == 2 and c == -1:
                continue
            xs = [-2, -1, 0, 2] if m in (-1, 1) else [-1, 0, 1, 2]
            ys = [m * x + c for x in xs]
            if all(-4 <= y <= 4 for y in ys):
                for target_idx in range(4):
                    if xs[target_idx] != ys[target_idx] and xs[target_idx] != 0:
                        pt_pool.append((m, c, xs, ys, target_idx))

    return int_pool, half_pool, pt_pool


_KP1_INT_POOL, _KP1_HALF_POOL, _KP1_PT_POOL = _build_kp1_pools()


def _build_kp2_pools() -> tuple[
    list[tuple[tuple[int, int], tuple[int, int], tuple[int, int], int]],
    list[tuple[int, int, int, int, int]],
    list[tuple[int, int, int, int, int, str]],
]:
    """Build dual-intercept pools.

    - match_triples: 3 distinct non-parallel lines specified by (x_int, y_int),
      all cleanly inside [-4, 4], with target_idx in {0, 1, 2}.
    - second_slope_int: (m, c, x_int, y_int) for y = mx + c where x_int is integer != 0, c != 0.
    - second_std_form: (a, b, rhs, x_int, y_int, ask_axis) for ax + by = rhs.
    """
    # Curated diverse triples of (x_int, y_int) with distinct slopes and clear visual separation
    base_triples: list[tuple[tuple[int, int], tuple[int, int], tuple[int, int]]] = [
        ((3, 3), (-3, 3), (3, -3)),
        ((2, 4), (-2, 4), (4, -2)),
        ((4, 2), (-4, 2), (2, -4)),
        ((2, -4), (-2, -4), (4, 2)),
        ((3, -3), (-3, -3), (-3, 3)),
        ((4, -4), (-2, 4), (2, 4)),
        ((-4, 2), (4, -2), (2, 4)),
        ((-3, -3), (3, 3), (-3, 3)),
        ((2, 2), (-4, 4), (4, -2)),
        ((-2, 4), (2, -4), (4, 4)),
        ((3, -3), (-4, 2), (2, 4)),
        ((-2, -2), (4, -4), (-4, 2)),
    ]
    match_triples: list[tuple[tuple[int, int], tuple[int, int], tuple[int, int], int]] = []
    for l0, l1, l2 in base_triples:
        for target_idx in (0, 1, 2):
            match_triples.append((l0, l1, l2, target_idx))

    second_slope_int: list[tuple[int, int, int, int, int]] = []
    # (m, c, x_int, y_int, ask_flag: 0=ask x-int, 1=ask y-int)
    for m in (-3, -2, -1, 1, 2, 3):
        for x_int in (-4, -3, -2, -1, 1, 2, 3, 4):
            c = -m * x_int
            if c != 0 and -4 <= c <= 4:
                second_slope_int.append((m, c, x_int, c, 0))
                second_slope_int.append((m, c, x_int, c, 1))

    second_std_form: list[tuple[int, int, int, int, int, str]] = []
    for a in (1, 2, 3, 4):
        for b in (-4, -3, -2, -1, 1, 2, 3, 4):
            if a == 2 and b == 3:
                pass  # filter rhs == 6 below
            for x_int in (-4, -3, -2, -1, 1, 2, 3, 4):
                rhs = a * x_int
                if rhs != 0 and rhs % b == 0:
                    y_int = rhs // b
                    if y_int != 0 and -4 <= y_int <= 4:
                        if a == 2 and b == 3 and rhs == 6:
                            continue  # Exclude lesson.md Worked Example 2
                        second_std_form.append((a, b, rhs, x_int, y_int, "x"))
                        second_std_form.append((a, b, rhs, x_int, y_int, "y"))

    return match_triples, second_slope_int, second_std_form


_KP2_MATCH_POOL, _KP2_SECOND_SLOPE_POOL, _KP2_SECOND_STD_POOL = _build_kp2_pools()


def _build_kp3_pools() -> tuple[
    list[tuple[Fraction, int, int, int]],
    list[tuple[int, int]],
    list[tuple[int, int, str, str]],
]:
    # 3a: grad_int_next_point: (m_frac, c, next_x, next_y) with next_x = run > 0, next_y = c + rise, next_x != next_y
    grad_int_pool: list[tuple[Fraction, int, int, int]] = []
    m_choices = (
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
        Fraction(-2, 3),
        Fraction(2, 3),
        Fraction(-1, 3),
        Fraction(1, 3),
    )
    for m in m_choices:
        run = m.denominator
        rise = m.numerator
        for c in (-4, -3, -2, -1, 0, 1, 2, 3, 4):
            if m == Fraction(2, 3) and c == -1:
                continue  # Exclude lesson.md Worked Example 3
            nx = run
            ny = c + rise
            if -4 <= ny <= 4 and nx != ny:
                grad_int_pool.append((m, c, nx, ny))

    # 3b: special_lines_intersection: (k, c) where vertical x = k and horizontal y = c, k != c
    spec_inter_pool: list[tuple[int, int]] = [
        (k, c)
        for k in (-4, -3, -2, -1, 1, 2, 3, 4)
        for c in (-4, -3, -2, -1, 1, 2, 3, 4)
        if k != c and not (k == -3 and c == 2)  # Exclude lesson.md Worked Example 4
    ]

    # 3c: special_lines_write_eq: (k, c, target_letter, ask_orientation)
    spec_eq_pool: list[tuple[int, int, str, str]] = []
    for k in (-4, -3, -2, -1, 1, 2, 3, 4):
        for c in (-4, -3, -2, -1, 1, 2, 3, 4):
            if k == c or (k == -3 and c == 2):
                continue
            spec_eq_pool.append((k, c, "A", "horiz"))
            spec_eq_pool.append((k, c, "B", "vert"))

    return grad_int_pool, spec_inter_pool, spec_eq_pool


_KP3_GRAD_INT_POOL, _KP3_SPEC_INTER_POOL, _KP3_SPEC_EQ_POOL = _build_kp3_pools()


def _build_kp4_pools() -> tuple[
    list[tuple[int, int, int, int, int, int]],
    list[tuple[int, int, str, int, int, int]],
    list[tuple[int, int, int, int, int, int]],
]:
    """Build intersection pools with strictly non-parallel lines and clean integer intersections."""
    # 4a: intersect_two_slanted_coord: (m1, c1, m2, c2, ix, iy) with m1 != m2, ix != iy
    slanted_pairs: list[tuple[int, int, int, int, int, int]] = []
    for ix in (-3, -2, -1, 1, 2, 3):
        for iy in (-3, -2, -1, 1, 2, 3):
            if ix == iy:
                continue
            for m1 in (-2, -1, 1, 2):
                for m2 in (-2, -1, 1, 2):
                    if m1 == m2 or m1 * m2 > 0:
                        continue  # Opposite slopes give crisp visual crossing angle
                    c1 = iy - m1 * ix
                    c2 = iy - m2 * ix
                    if -5 <= c1 <= 5 and -5 <= c2 <= 5 and c1 != c2:
                        if m1 == 1 and c1 == 1 and m2 == -1 and c2 == 5:
                            continue  # Exclude lesson.md Worked Example 5
                        if m1 < m2:  # Avoid duplicate unordered pairs
                            slanted_pairs.append((m1, c1, m2, c2, ix, iy))

    # 4b: intersect_slanted_special_coord: (m, c, orient, const_val, ix, iy) with ix != iy
    slanted_special: list[tuple[int, int, str, int, int, int]] = []
    for ix in (-3, -2, -1, 1, 2, 3):
        for iy in (-3, -2, -1, 1, 2, 3):
            if ix == iy:
                continue
            for m in (-2, -1, 1, 2):
                c = iy - m * ix
                if -4 <= c <= 4 and c != iy:
                    slanted_special.append((m, c, "horiz", iy, ix, iy))
                    slanted_special.append((m, c, "vert", ix, ix, iy))

    # 4c: intersect_solve_x_equal: (m1, c1, m2, c2, ix, iy)
    solve_x_pairs = list(slanted_pairs)

    return slanted_pairs, slanted_special, solve_x_pairs


_KP4_SLANTED_POOL, _KP4_SLANTED_SPEC_POOL, _KP4_SOLVE_X_POOL = _build_kp4_pools()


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
def _build_kp1_line_diagram_cached(
    m_num: int,
    m_den: int,
    c: int,
    target_x: int,
    target_y_num: int,
    target_y_den: int,
    show_target_point: bool,
    show_target_coords: bool,
) -> dict[str, Any]:
    domain = {"xMin": -5, "xMax": 5, "yMin": -5, "yMax": 5, "xStep": 1, "yStep": 1}
    axes = _make_axes_config(1, 1)
    m_frac = Fraction(m_num, m_den)
    slope_f = float(m_frac)
    eq_label = _format_slope_intercept_plain(m_frac, c)

    lines = [
        make_cartesian_line(
            "line_main",
            domain=domain,
            slope=slope_f,
            y_intercept=float(c),
            label=eq_label,
            style="solid",
            color_role="primary",
            arrows=True,
            highlight_id="line_main",
        )
    ]
    points: list[dict[str, Any]] = []
    if show_target_point:
        ty_val = dec(target_y_num) / dec(target_y_den)
        points.append(
            make_cartesian_point(
                "pt_p",
                target_x,
                ty_val,
                prefix="P",
                show_coords=show_target_coords,
                marker="filled",
                color_role="accent",
                highlight_id="pt_p",
            )
        )
    else:
        # Show the y-intercept (0 ; c) as a reference point on the sketched line
        points.append(
            make_cartesian_point(
                "pt_c",
                0,
                c,
                show_coords=True,
                marker="filled",
                color_role="secondary",
                highlight_id="pt_c",
            )
        )

    alt_text = (
        f"Cartesian plane showing the straight line {eq_label} "
        f"with plotted reference point for sketching with the table method."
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
        raise ValueError(f"Invalid KP1 Cartesian spec in {NODE_ID}: {errors}")
    return spec


def _build_kp1_line_diagram(
    m_frac: Fraction,
    c: int,
    target_x: int,
    target_y: Fraction,
    *,
    show_target_point: bool,
    show_target_coords: bool,
) -> dict[str, Any]:
    return copy.deepcopy(
        _build_kp1_line_diagram_cached(
            m_frac.numerator,
            m_frac.denominator,
            c,
            target_x,
            target_y.numerator,
            target_y.denominator,
            show_target_point,
            show_target_coords,
        )
    )


@lru_cache(maxsize=256)
def _build_kp2_match_three_lines_cached(
    l0: tuple[int, int],
    l1: tuple[int, int],
    l2: tuple[int, int],
) -> dict[str, Any]:
    """Build a collision-free Cartesian diagram with 3 clearly labelled lines A, B, C."""
    domain = {"xMin": -5, "xMax": 5, "yMin": -5, "yMax": 5, "xStep": 1, "yStep": 1}
    axes = _make_axes_config(1, 1)
    color_roles = ("primary", "secondary", "accent")
    labels = ("A", "B", "C")
    lines = []
    for idx, (xi, yi) in enumerate((l0, l1, l2)):
        lines.append(
            make_cartesian_line(
                f"line_{labels[idx].lower()}",
                domain=domain,
                points=((float(xi), 0.0), (0.0, float(yi))),
                label=labels[idx],
                style="solid",
                color_role=color_roles[idx],
                arrows=True,
                highlight_id=f"line_{labels[idx].lower()}",
            )
        )
    spec = build_cartesian_spec(
        domain=domain,
        axes=axes,
        lines=lines,
        points=[],
        alt_text=(
            "Cartesian plane showing three straight lines labelled A, B, and C "
            "with distinct x- and y-intercepts for dual-intercept matching."
        ),
    )
    errors = validate_cartesian_spec(spec)
    if errors:
        raise ValueError(f"Invalid KP2 3-line Cartesian spec in {NODE_ID}: {errors}")
    return spec


def _build_kp2_match_three_lines(
    l0: tuple[int, int],
    l1: tuple[int, int],
    l2: tuple[int, int],
) -> dict[str, Any]:
    return copy.deepcopy(_build_kp2_match_three_lines_cached(l0, l1, l2))


@lru_cache(maxsize=256)
def _build_kp2_intercept_sketch_cached(
    x_int: int,
    y_int: int,
    given_axis: str,
    reveal_both: bool,
) -> dict[str, Any]:
    """Build a dual-intercept sketch diagram showing one given intercept (or both in WE)."""
    domain = {"xMin": -5, "xMax": 5, "yMin": -5, "yMax": 5, "xStep": 1, "yStep": 1}
    axes = _make_axes_config(1, 1)
    lines = (
        [
            make_cartesian_line(
                "line_dual",
                domain=domain,
                points=((float(x_int), 0.0), (0.0, float(y_int))),
                style="solid",
                color_role="primary",
                arrows=True,
                highlight_id="line_dual",
            )
        ]
        if reveal_both
        else []
    )
    points = []
    if given_axis == "y" or reveal_both:
        points.append(
            make_cartesian_point(
                "pt_yint",
                0,
                y_int,
                show_coords=True,
                color_role="secondary",
                highlight_id="pt_yint",
            )
        )
    if given_axis == "x" or reveal_both:
        points.append(
            make_cartesian_point(
                "pt_xint",
                x_int,
                0,
                show_coords=True,
                color_role="primary",
                highlight_id="pt_xint",
            )
        )
    alt_text = (
        "Cartesian plane illustrating the dual-intercept sketching method with "
        "intercept coordinates marked on the axes."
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
        raise ValueError(f"Invalid KP2 intercept sketch spec in {NODE_ID}: {errors}")
    return spec


def _build_kp2_intercept_sketch(
    x_int: int,
    y_int: int,
    *,
    given_axis: str,
    reveal_both: bool,
) -> dict[str, Any]:
    return copy.deepcopy(_build_kp2_intercept_sketch_cached(x_int, y_int, given_axis, reveal_both))


@lru_cache(maxsize=256)
def _build_kp3_grad_int_diagram_cached(
    m_num: int,
    m_den: int,
    c: int,
    nx: int,
    ny: int,
    reveal_step: bool,
) -> dict[str, Any]:
    domain = {"xMin": -5, "xMax": 5, "yMin": -5, "yMax": 5, "xStep": 1, "yStep": 1}
    axes = _make_axes_config(1, 1)
    lines = (
        [
            make_cartesian_line(
                "line_gi",
                domain=domain,
                points=((0.0, float(c)), (float(nx), float(ny))),
                style="solid",
                color_role="primary",
                arrows=True,
                highlight_id="line_gi",
            )
        ]
        if reveal_step
        else []
    )
    points = [
        make_cartesian_point(
            "pt_start",
            0,
            c,
            show_coords=True,
            color_role="secondary",
            highlight_id="pt_start",
        )
    ]
    annotations = []
    if reveal_step:
        points.append(
            make_cartesian_point(
                "pt_next",
                nx,
                ny,
                show_coords=True,
                color_role="primary",
                highlight_id="pt_next",
            )
        )
        annotations.append(
            make_gradient_triangle(
                "tri_step",
                (0, c),
                (nx, ny),
                corner="horizontal_first",
                highlight_id="tri_step",
            )
        )
    spec = build_cartesian_spec(
        domain=domain,
        axes=axes,
        lines=lines,
        points=points,
        annotations=annotations,
        alt_text=(
            f"Cartesian plane starting at y-intercept {format_sa_coord(0, c)} "
            f"for sketching with the gradient-intercept method."
        ),
    )
    errors = validate_cartesian_spec(spec)
    if errors:
        raise ValueError(f"Invalid KP3 grad-intercept spec in {NODE_ID}: {errors}")
    return spec


def _build_kp3_grad_int_diagram(
    m_frac: Fraction,
    c: int,
    nx: int,
    ny: int,
    *,
    reveal_step: bool,
) -> dict[str, Any]:
    return copy.deepcopy(
        _build_kp3_grad_int_diagram_cached(m_frac.numerator, m_frac.denominator, c, nx, ny, reveal_step)
    )


@lru_cache(maxsize=256)
def _build_kp3_special_pair_diagram_cached(
    k: int,
    c: int,
    show_eq_labels: bool,
    show_intersection_coords: bool,
) -> dict[str, Any]:
    domain = {"xMin": -5, "xMax": 5, "yMin": -5, "yMax": 5, "xStep": 1, "yStep": 1}
    axes = _make_axes_config(1, 1)
    h_label = format_sa_linear_equation(slope=0, y_intercept=c) if show_eq_labels else "Line A"
    v_label = format_sa_linear_equation(vertical_x=k) if show_eq_labels else "Line B"
    lines = [
        make_cartesian_line(
            "line_h",
            domain=domain,
            slope=0,
            y_intercept=c,
            label=h_label,
            style="solid",
            color_role="primary",
            arrows=True,
            highlight_id="line_h",
        ),
        make_cartesian_line(
            "line_v",
            domain=domain,
            vertical_x=k,
            label=v_label,
            style="solid",
            color_role="secondary",
            arrows=True,
            highlight_id="line_v",
        ),
    ]
    points = [
        make_cartesian_point(
            "pt_int",
            k,
            c,
            prefix="P",
            show_coords=show_intersection_coords,
            color_role="accent",
            highlight_id="pt_int",
        )
    ]
    spec = build_cartesian_spec(
        domain=domain,
        axes=axes,
        lines=lines,
        points=points,
        alt_text=(
            "Cartesian plane showing a horizontal line and a vertical line intersecting "
            "at point P."
        ),
    )
    errors = validate_cartesian_spec(spec)
    if errors:
        raise ValueError(f"Invalid KP3 special-pair spec in {NODE_ID}: {errors}")
    return spec


def _build_kp3_special_pair_diagram(
    k: int,
    c: int,
    *,
    show_eq_labels: bool,
    show_intersection_coords: bool,
) -> dict[str, Any]:
    return copy.deepcopy(
        _build_kp3_special_pair_diagram_cached(k, c, show_eq_labels, show_intersection_coords)
    )


@lru_cache(maxsize=512)
def _build_kp4_two_slanted_diagram_cached(
    m1: int,
    c1: int,
    m2: int,
    c2: int,
    ix: int,
    iy: int,
    show_coords: bool,
) -> dict[str, Any]:
    domain = {"xMin": -5, "xMax": 5, "yMin": -5, "yMax": 5, "xStep": 1, "yStep": 1}
    axes = _make_axes_config(1, 1)
    lbl1 = format_sa_linear_equation(slope=m1, y_intercept=c1)
    lbl2 = format_sa_linear_equation(slope=m2, y_intercept=c2)
    lines = [
        make_cartesian_line(
            "line_f",
            domain=domain,
            slope=m1,
            y_intercept=c1,
            label=lbl1,
            style="solid",
            color_role="primary",
            arrows=True,
            highlight_id="line_f",
        ),
        make_cartesian_line(
            "line_g",
            domain=domain,
            slope=m2,
            y_intercept=c2,
            label=lbl2,
            style="solid",
            color_role="secondary",
            arrows=True,
            highlight_id="line_g",
        ),
    ]
    points = [
        make_cartesian_point(
            "pt_p",
            ix,
            iy,
            prefix="P",
            show_coords=show_coords,
            color_role="accent",
            highlight_id="pt_p",
        )
    ]
    spec = build_cartesian_spec(
        domain=domain,
        axes=axes,
        lines=lines,
        points=points,
        alt_text=(
            f"Cartesian plane showing straight lines {lbl1} and {lbl2} intersecting "
            f"at marked point P."
        ),
    )
    errors = validate_cartesian_spec(spec)
    if errors:
        raise ValueError(f"Invalid KP4 two-slanted intersection spec in {NODE_ID}: {errors}")
    return spec


def _build_kp4_two_slanted_diagram(
    m1: int,
    c1: int,
    m2: int,
    c2: int,
    ix: int,
    iy: int,
    *,
    show_coords: bool,
) -> dict[str, Any]:
    return copy.deepcopy(
        _build_kp4_two_slanted_diagram_cached(m1, c1, m2, c2, ix, iy, show_coords)
    )


@lru_cache(maxsize=512)
def _build_kp4_slanted_special_diagram_cached(
    m: int,
    c: int,
    orient: str,
    const_val: int,
    ix: int,
    iy: int,
    show_coords: bool,
) -> dict[str, Any]:
    domain = {"xMin": -5, "xMax": 5, "yMin": -5, "yMax": 5, "xStep": 1, "yStep": 1}
    axes = _make_axes_config(1, 1)
    lbl_s = format_sa_linear_equation(slope=m, y_intercept=c)
    if orient == "horiz":
        lbl_sp = format_sa_linear_equation(slope=0, y_intercept=const_val)
        line_sp = make_cartesian_line(
            "line_sp",
            domain=domain,
            slope=0,
            y_intercept=const_val,
            label=lbl_sp,
            style="solid",
            color_role="secondary",
            arrows=True,
            highlight_id="line_sp",
        )
    else:
        lbl_sp = format_sa_linear_equation(vertical_x=const_val)
        line_sp = make_cartesian_line(
            "line_sp",
            domain=domain,
            vertical_x=const_val,
            label=lbl_sp,
            style="solid",
            color_role="secondary",
            arrows=True,
            highlight_id="line_sp",
        )
    lines = [
        make_cartesian_line(
            "line_s",
            domain=domain,
            slope=m,
            y_intercept=c,
            label=lbl_s,
            style="solid",
            color_role="primary",
            arrows=True,
            highlight_id="line_s",
        ),
        line_sp,
    ]
    points = [
        make_cartesian_point(
            "pt_p",
            ix,
            iy,
            prefix="P",
            show_coords=show_coords,
            color_role="accent",
            highlight_id="pt_p",
        )
    ]
    spec = build_cartesian_spec(
        domain=domain,
        axes=axes,
        lines=lines,
        points=points,
        alt_text=(
            f"Cartesian plane showing straight line {lbl_s} and special line {lbl_sp} "
            f"intersecting at marked point P."
        ),
    )
    errors = validate_cartesian_spec(spec)
    if errors:
        raise ValueError(f"Invalid KP4 slanted-special intersection spec in {NODE_ID}: {errors}")
    return spec


def _build_kp4_slanted_special_diagram(
    m: int,
    c: int,
    orient: str,
    const_val: int,
    ix: int,
    iy: int,
    *,
    show_coords: bool,
) -> dict[str, Any]:
    return copy.deepcopy(
        _build_kp4_slanted_special_diagram_cached(m, c, orient, const_val, ix, iy, show_coords)
    )


# ---------------------------------------------------------------------------
# Parameter Sampling for All 4 KPs
# ---------------------------------------------------------------------------


def _sample_params(
    task_id: str,
    sub_variant: str,
    seed: int | None,
    rng: random.Random,
) -> dict[str, Any]:
    if task_id == "pfa_sketch_table_method":
        if sub_variant == "table_missing_y_int":
            m, c, xs, ys, miss_idx = _pick_from_pool(_KP1_INT_POOL, seed, rng, salt=101)
            tx = xs[miss_idx]
            ty = ys[miss_idx]
            return {
                "sub_variant": sub_variant,
                "m_frac": Fraction(m, 1),
                "c": c,
                "xs": list(xs),
                "ys": [Fraction(y, 1) for y in ys],
                "miss_idx": miss_idx,
                "target_x": tx,
                "target_y": Fraction(ty, 1),
                "eq_display": _format_slope_intercept_latex(Fraction(m, 1), c),
                "ans_display": str(ty),
            }
        if sub_variant == "table_missing_y_half":
            m_frac, c, xs, ys, miss_idx = _pick_from_pool(_KP1_HALF_POOL, seed, rng, salt=107)
            tx = xs[miss_idx]
            ty_frac = ys[miss_idx]
            return {
                "sub_variant": sub_variant,
                "m_frac": m_frac,
                "c": c,
                "xs": list(xs),
                "ys": list(ys),
                "miss_idx": miss_idx,
                "target_x": tx,
                "target_y": ty_frac,
                "eq_display": _format_slope_intercept_latex(m_frac, c),
                "ans_display": _frac_to_sa_str(ty_frac),
            }
        # table_point_on_sketched_line
        m, c, xs, ys, target_idx = _pick_from_pool(_KP1_PT_POOL, seed, rng, salt=113)
        tx = xs[target_idx]
        ty = ys[target_idx]
        return {
            "sub_variant": sub_variant,
            "m_frac": Fraction(m, 1),
            "c": c,
            "xs": list(xs),
            "ys": [Fraction(y, 1) for y in ys],
            "miss_idx": target_idx,
            "target_x": tx,
            "target_y": Fraction(ty, 1),
            "eq_display": _format_slope_intercept_latex(Fraction(m, 1), c),
            "ans_display": format_sa_coord(tx, ty),
        }

    if task_id == "pfa_dual_intercept_match_graph":
        l0, l1, l2, target_idx = _pick_from_pool(_KP2_MATCH_POOL, seed, rng, salt=201 if sub_variant == "match_line_slope_int" else 207)
        letters = ("A", "B", "C")
        target_letter = letters[target_idx]
        xi, yi = (l0, l1, l2)[target_idx]
        m_frac = Fraction(-yi, xi)
        if sub_variant == "match_line_slope_int":
            eq_display = _format_slope_intercept_latex(m_frac, yi)
            a_coef, b_coef, rhs = 0, 0, 0
        else:
            # Standard form: yi*x + xi*y = xi*yi, normalized so a > 0 and gcd(a,b,rhs) == 1
            a_raw = yi
            b_raw = xi
            rhs_raw = xi * yi
            if a_raw < 0:
                a_raw, b_raw, rhs_raw = -a_raw, -b_raw, -rhs_raw
            g = Fraction(abs(a_raw), abs(b_raw))
            div = abs(a_raw) // g.numerator
            a_coef, b_coef, rhs = a_raw // div, b_raw // div, rhs_raw // div
            eq_display = _format_standard_form_latex(a_coef, b_coef, rhs)
        return {
            "sub_variant": sub_variant,
            "l0": l0,
            "l1": l1,
            "l2": l2,
            "target_idx": target_idx,
            "target_letter": target_letter,
            "x_int": xi,
            "y_int": yi,
            "m_frac": m_frac,
            "a_coef": a_coef,
            "b_coef": b_coef,
            "rhs": rhs,
            "eq_display": eq_display,
            "ans_display": target_letter,
        }

    if task_id == "pfa_dual_intercept_second_intercept":
        if sub_variant == "second_intercept_slope_int":
            m, c, xi, yi, ask_flag = _pick_from_pool(_KP2_SECOND_SLOPE_POOL, seed, rng, salt=213)
            ask_axis = "x" if ask_flag == 0 else "y"
            tx, ty = (xi, 0) if ask_axis == "x" else (0, yi)
            return {
                "sub_variant": sub_variant,
                "m_frac": Fraction(m, 1),
                "c": c,
                "x_int": xi,
                "y_int": yi,
                "ask_axis": ask_axis,
                "target_x": tx,
                "target_y": ty,
                "eq_display": _format_slope_intercept_latex(Fraction(m, 1), c),
                "ans_display": format_sa_coord(tx, ty),
            }
        a, b, rhs, xi, yi, ask_axis = _pick_from_pool(_KP2_SECOND_STD_POOL, seed, rng, salt=223)
        tx, ty = (xi, 0) if ask_axis == "x" else (0, yi)
        return {
            "sub_variant": sub_variant,
            "a_coef": a,
            "b_coef": b,
            "rhs": rhs,
            "x_int": xi,
            "y_int": yi,
            "ask_axis": ask_axis,
            "target_x": tx,
            "target_y": ty,
            "eq_display": _format_standard_form_latex(a, b, rhs),
            "ans_display": format_sa_coord(tx, ty),
        }

    if task_id == "pfa_gradient_intercept_and_special":
        if sub_variant == "grad_int_next_point":
            m_frac, c, nx, ny = _pick_from_pool(_KP3_GRAD_INT_POOL, seed, rng, salt=301)
            return {
                "sub_variant": sub_variant,
                "m_frac": m_frac,
                "c": c,
                "run": m_frac.denominator,
                "rise": m_frac.numerator,
                "target_x": nx,
                "target_y": ny,
                "eq_display": _format_slope_intercept_latex(m_frac, c),
                "ans_display": format_sa_coord(nx, ny),
            }
        if sub_variant == "special_lines_intersection":
            k, c = _pick_from_pool(_KP3_SPEC_INTER_POOL, seed, rng, salt=307)
            return {
                "sub_variant": sub_variant,
                "k": k,
                "c": c,
                "target_x": k,
                "target_y": c,
                "ans_display": format_sa_coord(k, c),
            }
        # special_lines_write_eq
        k, c, target_letter, orient = _pick_from_pool(_KP3_SPEC_EQ_POOL, seed, rng, salt=313)
        ans_eq = f"y = {c}" if orient == "horiz" else f"x = {k}"
        return {
            "sub_variant": sub_variant,
            "k": k,
            "c": c,
            "target_letter": target_letter,
            "orient": orient,
            "ans_display": ans_eq,
        }

    # KP 4: pfa_intersection_interpretation
    if sub_variant == "intersect_two_slanted_coord":
        m1, c1, m2, c2, ix, iy = _pick_from_pool(_KP4_SLANTED_POOL, seed, rng, salt=401)
        return {
            "sub_variant": sub_variant,
            "m1": m1,
            "c1": c1,
            "m2": m2,
            "c2": c2,
            "target_x": ix,
            "target_y": iy,
            "eq1_display": _format_slope_intercept_latex(Fraction(m1, 1), c1, lhs="f(x)"),
            "eq2_display": _format_slope_intercept_latex(Fraction(m2, 1), c2, lhs="g(x)"),
            "ans_display": format_sa_coord(ix, iy),
        }
    if sub_variant == "intersect_slanted_special_coord":
        m, c, orient, const_val, ix, iy = _pick_from_pool(_KP4_SLANTED_SPEC_POOL, seed, rng, salt=407)
        sp_eq = f"y = {const_val}" if orient == "horiz" else f"x = {const_val}"
        return {
            "sub_variant": sub_variant,
            "m": m,
            "c": c,
            "orient": orient,
            "const_val": const_val,
            "target_x": ix,
            "target_y": iy,
            "eq1_display": _format_slope_intercept_latex(Fraction(m, 1), c),
            "eq2_display": sp_eq,
            "ans_display": format_sa_coord(ix, iy),
        }
    # intersect_solve_x_equal
    m1, c1, m2, c2, ix, iy = _pick_from_pool(_KP4_SOLVE_X_POOL, seed, rng, salt=413)
    return {
        "sub_variant": sub_variant,
        "m1": m1,
        "c1": c1,
        "m2": m2,
        "c2": c2,
        "target_x": ix,
        "target_y": iy,
        "eq1_display": _format_slope_intercept_latex(Fraction(m1, 1), c1, lhs="f(x)"),
        "eq2_display": _format_slope_intercept_latex(Fraction(m2, 1), c2, lhs="g(x)"),
        "ans_display": str(ix),
    }


# ---------------------------------------------------------------------------
# Rendering Problem Prompt, Solutions, Worked Example Steps & Diagrams
# ---------------------------------------------------------------------------


def _render_problem_parts(
    task_id: str,
    params: dict[str, Any],
    *,
    is_worked_example: bool,
) -> dict[str, Any]:
    sv = params["sub_variant"]

    # ---------------- KP 1: Table Method ----------------
    if task_id == "pfa_sketch_table_method":
        m_frac: Fraction = params["m_frac"]
        c: int = params["c"]
        xs: list[int] = params["xs"]
        ys: list[Fraction] = params["ys"]
        miss_idx: int = params["miss_idx"]
        tx: int = params["target_x"]
        ty_frac: Fraction = params["target_y"]
        eq_disp: str = params["eq_display"]
        ty_sa = _frac_to_sa_str(ty_frac)
        ty_latex = ty_sa.replace(",", "{,}")

        ys_disp = [
            "?" if i == miss_idx else _frac_to_sa_str(y).replace(",", "{,}")
            for i, y in enumerate(ys)
        ]
        table_md = _format_table_with_missing_markdown(xs, ys_disp)

        prod = m_frac * tx
        prod_sa = _frac_to_sa_str(prod).replace(",", "{,}")
        m_tex = _frac_to_latex(m_frac)
        c_part = f" + {c}" if c > 0 else f" - {abs(c)}"

        if sv in ("table_missing_y_int", "table_missing_y_half"):
            fmt_note = (
                "Give your answer as a single number using a South African decimal comma (for example, $1{,}5$ or $-2{,}5$)."
                if sv == "table_missing_y_half"
                else "Give your answer as a single integer."
            )
            prompt_sa = (
                f"Sketch the straight line ${eq_disp}$ in your exercise book by completing the table of values below. "
                f"Calculate the missing output value $y$ when $x = {tx}$. {fmt_note}\n\n"
                f"{table_md}"
            )
            steps_sa = [
                f"Substitute the domain value $x = {tx}$ into ${eq_disp}$:",
                f"$y = {m_tex}({tx}){c_part}$",
                f"$y = {prod_sa}{c_part}$",
                f"$y = {ty_latex}$",
                f"Plot the completed ordered pair ${_sa_coord_latex(str(tx), ty_sa)}$ on your sketch to verify it lies on the straight line.",
            ]
            modelled_steps = [
                WorkedExampleStep(
                    step_latex=f"$y = {m_tex}({tx}){c_part}$",
                    explanation_short=f"Substitute $x = {tx}$ into the rule ${eq_disp}$.",
                ),
                WorkedExampleStep(
                    step_latex=f"$y = {prod_sa}{c_part}$",
                    explanation_short="Multiply first, watching signs carefully.",
                ),
            ]
            diagram = _build_kp1_line_diagram(
                m_frac,
                c,
                tx,
                ty_frac,
                show_target_point=is_worked_example,
                show_target_coords=is_worked_example,
            )
            return {
                "prompt_sa": prompt_sa,
                "target_list": [ty_sa],
                "steps_sa": steps_sa,
                "modelled_steps": modelled_steps,
                "faded_prompt": r"$y = \square$",
                "faded_canonical": ty_sa,
                "diagram_spec": diagram,
            }

        # table_point_on_sketched_line -> (x ; y)
        prompt_sa = (
            f"The straight line ${eq_disp}$ is sketched on the Cartesian plane below with a partial table of values. "
            f"Verify on paper and write down the exact coordinates of the marked point $P$ (at $x = {tx}$) in South African $(x\\ ;\\ y)$ form.\n\n"
            f"{table_md}"
        )
        steps_sa = [
            f"Read the horizontal coordinate of point $P$ from the $x$-axis and table: $x = {tx}$.",
            f"Verify the vertical $y$-coordinate by substituting $x = {tx}$ into ${eq_disp}$:",
            f"$y = {m_tex}({tx}){c_part}$",
            f"$y = {ty_latex}$",
            f"Write the ordered pair with $x$ first and $y$ second: ${_sa_coord_latex(str(tx), ty_sa)}$.",
        ]
        modelled_steps = [
            WorkedExampleStep(
                step_latex=f"$x = {tx}$",
                explanation_short="Read the horizontal $x$-coordinate of point $P$ first.",
            ),
            WorkedExampleStep(
                step_latex=f"$y = {prod_sa}{c_part}$",
                explanation_short=f"Substitute $x = {tx}$ into the equation and simplify to find $y$.",
            ),
        ]
        diagram = _build_kp1_line_diagram(
            m_frac,
            c,
            tx,
            ty_frac,
            show_target_point=True,
            show_target_coords=is_worked_example,
        )
        return {
            "prompt_sa": prompt_sa,
            "target_list": [str(tx), ty_sa],
            "steps_sa": steps_sa,
            "modelled_steps": modelled_steps,
            "faded_prompt": r"$y = \square$",
            "faded_canonical": ty_sa,
            "diagram_spec": diagram,
        }

    # ---------------- KP 2: Dual-Intercept Method ----------------
    if task_id == "pfa_dual_intercept_match_graph":
        l0, l1, l2 = params["l0"], params["l1"], params["l2"]
        target_letter: str = params["target_letter"]
        xi: int = params["x_int"]
        yi: int = params["y_int"]
        eq_disp: str = params["eq_display"]

        prompt_sa = (
            f"Sketch the straight line ${eq_disp}$ in your exercise book using the **dual-intercept method** "
            f"(find both the $x$- and $y$-intercepts). Which labelled straight line ($A$, $B$, or $C$) on the Cartesian plane below matches ${eq_disp}$?"
        )
        steps_sa = [
            f"Substitute $x = 0$ into ${eq_disp}$ to find the $y$-intercept: $(0\\ ;\\ {yi})$.",
            f"Substitute $y = 0$ into ${eq_disp}$ to find the $x$-intercept: $({xi}\\ ;\\ 0)$.",
            f"Check which graphed line passes through both $(0\\ ;\\ {yi})$ and $({xi}\\ ;\\ 0)$: **Line ${target_letter}$**.",
        ]
        if sv == "match_line_slope_int":
            m_frac = params["m_frac"]
            m_num = m_frac.numerator
            m_den = m_frac.denominator
            if m_num == 1:
                const_term = yi * m_den
                x_step_latex = f"$x + {const_term} = 0$" if const_term > 0 else f"$x - {abs(const_term)} = 0$"
            else:
                x_step_latex = f"${m_num}x = {-yi * m_den}$"
        else:
            a_coef = params["a_coef"]
            rhs_val = params["rhs"]
            if a_coef == 1:
                x_step_latex = f"$x - {rhs_val} = 0$" if rhs_val > 0 else f"$x + {abs(rhs_val)} = 0$"
            else:
                x_step_latex = f"${a_coef}x = {rhs_val}$"

        modelled_steps = [
            WorkedExampleStep(
                step_latex=f"$y_{{\\text{{int}}}} = {yi}$",
                explanation_short=f"Substitute $x = 0$ into ${eq_disp}$ to locate the $y$-intercept $(0\\ ;\\ {yi})$.",
            ),
            WorkedExampleStep(
                step_latex=x_step_latex,
                explanation_short="Substitute $y = 0$ and isolate the $x$-term to find the $x$-intercept.",
            ),
        ]
        diagram = _build_kp2_match_three_lines(l0, l1, l2)
        return {
            "prompt_sa": prompt_sa,
            "target_list": [target_letter],
            "steps_sa": steps_sa,
            "modelled_steps": modelled_steps,
            "faded_prompt": r"$x = \square$",
            "faded_canonical": str(xi),
            "diagram_spec": diagram,
        }

    if task_id == "pfa_dual_intercept_second_intercept":
        xi = params["x_int"]
        yi = params["y_int"]
        ask_axis: str = params["ask_axis"]
        tx, ty = params["target_x"], params["target_y"]
        eq_disp = params["eq_display"]
        given_axis = "y" if ask_axis == "x" else "x"
        given_coord_tex = f"(0\\ ;\\ {yi})" if given_axis == "y" else f"({xi}\\ ;\\ 0)"

        prompt_sa = (
            f"You are sketching the straight line ${eq_disp}$ in your exercise book using the **dual-intercept method**. "
            f"The ${given_axis}$-intercept ${given_coord_tex}$ is already plotted below. "
            f"Calculate the exact **${ask_axis}$-intercept** needed to draw the line, in South African $(x\\ ;\\ y)$ form."
        )
        if ask_axis == "x":
            if sv == "second_intercept_slope_int":
                m_val = params["m_frac"].numerator
                c_val = params["c"]
                c_part = f" + {c_val}" if c_val > 0 else f" - {abs(c_val)}"
                steps_sa = [
                    f"To find the $x$-intercept, substitute $y = 0$ into ${eq_disp}$:",
                    f"$0 = {m_val}x{c_part}$",
                    f"${-c_val} = {m_val}x$",
                    f"$x = {xi}$",
                    f"Write the $x$-intercept as an ordered pair $(x\\ ;\\ y)$: $({xi}\\ ;\\ 0)$.",
                ]
                if m_val == 1:
                    modelled_steps = [
                        WorkedExampleStep(
                            step_latex=f"$0 = x{c_part}$",
                            explanation_short=f"Substitute $y = 0$ into ${eq_disp}$ and isolate $x$.",
                        ),
                    ]
                else:
                    modelled_steps = [
                        WorkedExampleStep(
                            step_latex=f"$0 = {m_val}x{c_part}$",
                            explanation_short=f"Substitute $y = 0$ into ${eq_disp}$.",
                        ),
                        WorkedExampleStep(
                            step_latex=f"${-c_val} = {m_val}x$",
                            explanation_short="Isolate the $x$-term on one side.",
                        ),
                    ]
            else:
                a, rhs = params["a_coef"], params["rhs"]
                steps_sa = [
                    f"To find the $x$-intercept, substitute $y = 0$ into ${eq_disp}$:",
                    f"${a}x = {rhs}$",
                    f"$x = {xi}$",
                    f"Write the $x$-intercept as an ordered pair $(x\\ ;\\ y)$: $({xi}\\ ;\\ 0)$.",
                ]
                if a == 1:
                    x_std_step = f"$x - {rhs} = 0$" if rhs > 0 else f"$x + {abs(rhs)} = 0$"
                    modelled_steps = [
                        WorkedExampleStep(
                            step_latex=x_std_step,
                            explanation_short=f"Substitute $y = 0$ into ${eq_disp}$ and solve for $x$.",
                        ),
                    ]
                else:
                    modelled_steps = [
                        WorkedExampleStep(
                            step_latex=f"${a}x + 0 = {rhs}$",
                            explanation_short=f"Substitute $y = 0$ into ${eq_disp}$.",
                        ),
                        WorkedExampleStep(
                            step_latex=f"${a}x = {rhs}$",
                            explanation_short=f"Divide both sides by ${a}$ to find $x$.",
                        ),
                    ]
            faded_prompt = r"$x = \square$"
            faded_canonical = str(xi)
        else:
            if sv == "second_intercept_slope_int":
                yi_expr = f"0 - {abs(yi)}" if yi < 0 else f"0 + {yi}"
                steps_sa = [
                    f"To find the $y$-intercept, substitute $x = 0$ into ${eq_disp}$:",
                    f"$y = {yi}$",
                    f"Write the $y$-intercept as an ordered pair $(x\\ ;\\ y)$: $(0\\ ;\\ {yi})$.",
                ]
                modelled_steps = [
                    WorkedExampleStep(
                        step_latex=f"$y = {yi_expr}$",
                        explanation_short="Substitute $x = 0$ on the $y$-axis to evaluate the constant term.",
                    ),
                ]
            else:
                b, rhs = params["b_coef"], params["rhs"]
                steps_sa = [
                    f"To find the $y$-intercept, substitute $x = 0$ into ${eq_disp}$:",
                    f"${b}y = {rhs}$",
                    f"$y = {yi}$",
                    f"Write the $y$-intercept as an ordered pair $(x\\ ;\\ y)$: $(0\\ ;\\ {yi})$.",
                ]
                if b == 1:
                    y_std_step = f"$y - {rhs} = 0$" if rhs > 0 else f"$y + {abs(rhs)} = 0$"
                    modelled_steps = [
                        WorkedExampleStep(
                            step_latex=y_std_step,
                            explanation_short="Substitute $x = 0$ and isolate $y$.",
                        ),
                    ]
                else:
                    modelled_steps = [
                        WorkedExampleStep(
                            step_latex=f"${b}y = {rhs}$",
                            explanation_short=f"Substitute $x = 0$ and divide both sides by ${b}$.",
                        ),
                    ]
            faded_prompt = r"$y = \square$"
            faded_canonical = str(yi)

        diagram = _build_kp2_intercept_sketch(
            xi, yi, given_axis=given_axis, reveal_both=is_worked_example
        )
        return {
            "prompt_sa": prompt_sa,
            "target_list": [str(tx), str(ty)],
            "steps_sa": steps_sa,
            "modelled_steps": modelled_steps,
            "faded_prompt": faded_prompt,
            "faded_canonical": faded_canonical,
            "diagram_spec": diagram,
        }

    # ---------------- KP 3: Gradient-Intercept & Special Lines ----------------
    if task_id == "pfa_gradient_intercept_and_special":
        if sv == "grad_int_next_point":
            m_frac = params["m_frac"]
            c = params["c"]
            run = params["run"]
            rise = params["rise"]
            nx, ny = params["target_x"], params["target_y"]
            eq_disp = params["eq_display"]
            dir_word = "up" if rise > 0 else "down"

            prompt_sa = (
                f"Sketch the straight line ${eq_disp}$ in your exercise book using the **gradient–intercept method**. "
                f"Start at the plotted $y$-intercept $(0\\ ;\\ {c})$ and step right by the horizontal run $\\Delta x = {run}$ "
                f"and {dir_word} by $|\\Delta y| = {abs(rise)}$ (using gradient $m = {_frac_to_latex(m_frac)}$). "
                f"Write down the exact coordinates of this next plotted point in South African $(x\\ ;\\ y)$ form."
            )
            rise_op = f"+ {rise}" if rise > 0 else f"- {abs(rise)}"
            steps_sa = [
                f"Start at the $y$-intercept $(0\\ ;\\ {c})$.",
                f"Apply the horizontal run $\\Delta x = {run}$ to the $x$-coordinate:",
                f"$x = 0 + {run}$",
                f"$x = {nx}$",
                f"Apply the vertical rise $\\Delta y = {rise}$ to the $y$-coordinate:",
                f"$y = {c} {rise_op}$",
                f"$y = {ny}$",
                f"The next plotted point on the line is $({nx}\\ ;\\ {ny})$.",
            ]
            modelled_steps = [
                WorkedExampleStep(
                    step_latex=f"$x = 0 + {run}$",
                    explanation_short=f"Step right by run $\\Delta x = {run}$ from $(0\\ ;\\ {c})$ to get $x = {nx}$.",
                ),
                WorkedExampleStep(
                    step_latex=f"$y = {c} {rise_op}$",
                    explanation_short=f"Now step {dir_word} by ${abs(rise)}$ units from the starting $y$-value.",
                ),
            ]
            diagram = _build_kp3_grad_int_diagram(
                m_frac, c, nx, ny, reveal_step=is_worked_example
            )
            return {
                "prompt_sa": prompt_sa,
                "target_list": [str(nx), str(ny)],
                "steps_sa": steps_sa,
                "modelled_steps": modelled_steps,
                "faded_prompt": r"$y = \square$",
                "faded_canonical": str(ny),
                "diagram_spec": diagram,
            }

        if sv == "special_lines_intersection":
            k, c = params["k"], params["c"]
            c_expr = f"0 - {abs(c)}" if c < 0 else f"0 + {c}"
            prompt_sa = (
                f"The horizontal line $y = {c}$ and the vertical line $x = {k}$ are sketched on the same Cartesian plane below. "
                f"Sketch them in your exercise book to confirm, then write down the exact coordinates of their point of intersection $P$ in South African $(x\\ ;\\ y)$ form."
            )
            steps_sa = [
                f"Every point on the vertical line $x = {k}$ has $x$-coordinate $x = {k}$.",
                f"Every point on the horizontal line $y = {c}$ has $y$-coordinate $y = {c}$.",
                f"Write the intersection in $(x\\ ;\\ y)$ order ($x$ first, $y$ second): $({k}\\ ;\\ {c})$.",
            ]
            modelled_steps = [
                WorkedExampleStep(
                    step_latex=f"$x = {k}$",
                    explanation_short=f"Point $P$ lies on the vertical line $x = {k}$, so its horizontal coordinate is ${k}$.",
                ),
                WorkedExampleStep(
                    step_latex=f"$y = {c_expr}$",
                    explanation_short="Read the constant $y$-value along the horizontal line passing through $P$.",
                ),
            ]
            diagram = _build_kp3_special_pair_diagram(
                k, c, show_eq_labels=True, show_intersection_coords=is_worked_example
            )
            return {
                "prompt_sa": prompt_sa,
                "target_list": [str(k), str(c)],
                "steps_sa": steps_sa,
                "modelled_steps": modelled_steps,
                "faded_prompt": r"$y = \square$",
                "faded_canonical": str(c),
                "diagram_spec": diagram,
            }

        # special_lines_write_eq
        k, c = params["k"], params["c"]
        target_letter = params["target_letter"]
        orient = params["orient"]
        ans_eq = params["ans_display"]
        prompt_sa = (
            f"Two special straight lines, **Line $A$** (horizontal) and **Line $B$** (vertical), are sketched on the Cartesian plane below. "
            f"Write down the equation of **Line ${target_letter}$** (in the form $y = c$ or $x = k$)."
        )
        if orient == "horiz":
            c_expr = f"0 - {abs(c)}" if c < 0 else f"0 + {c}"
            steps_sa = [
                f"Line ${target_letter}$ is parallel to the $x$-axis (horizontal), so every point on it has the same $y$-value.",
                f"Read where Line ${target_letter}$ crosses the $y$-axis: $y = {c}$.",
                f"The equation of Line ${target_letter}$ is ${ans_eq}$.",
            ]
            modelled_steps = [
                WorkedExampleStep(
                    step_latex=f"$y = {c_expr}$",
                    explanation_short=f"Line ${target_letter}$ is horizontal (gradient $0$), so read its constant $y$-value.",
                ),
            ]
            faded_prompt = r"$y = \square$"
            faded_canonical = str(c)
        else:
            k_expr = f"0 - {abs(k)}" if k < 0 else f"0 + {k}"
            steps_sa = [
                f"Line ${target_letter}$ is parallel to the $y$-axis (vertical), so every point on it has the same $x$-value.",
                f"Read where Line ${target_letter}$ crosses the $x$-axis: $x = {k}$.",
                f"The equation of Line ${target_letter}$ is ${ans_eq}$.",
            ]
            modelled_steps = [
                WorkedExampleStep(
                    step_latex=f"$x = {k_expr}$",
                    explanation_short=f"Line ${target_letter}$ is vertical (undefined gradient), so read its constant $x$-value.",
                ),
            ]
            faded_prompt = r"$x = \square$"
            faded_canonical = str(k)

        diagram = _build_kp3_special_pair_diagram(
            k, c, show_eq_labels=False, show_intersection_coords=is_worked_example
        )
        return {
            "prompt_sa": prompt_sa,
            "target_list": [ans_eq],
            "steps_sa": steps_sa,
            "modelled_steps": modelled_steps,
            "faded_prompt": faded_prompt,
            "faded_canonical": faded_canonical,
            "diagram_spec": diagram,
        }

    # ---------------- KP 4: Points of Intersection (MOTS / HOTS) ----------------
    if sv == "intersect_two_slanted_coord":
        m1, c1, m2, c2 = params["m1"], params["c1"], params["m2"], params["c2"]
        ix, iy = params["target_x"], params["target_y"]
        eq1, eq2 = params["eq1_display"], params["eq2_display"]
        rhs1 = eq1.split("=", 1)[1].strip()
        rhs2 = eq2.split("=", 1)[1].strip()
        dm = m1 - m2
        dc = c2 - c1
        prod1 = m1 * ix
        if c1 > 0:
            y_sub_latex = f"$y = {prod1} + {c1}$"
        elif c1 < 0:
            y_sub_latex = f"$y = {prod1} - {abs(c1)}$"
        else:
            y_sub_latex = f"$y = {m1} \\times ({ix})$"

        prompt_sa = (
            f"The straight lines ${eq1}$ and ${eq2}$ are sketched on the same Cartesian plane below. "
            f"Read their exact **point of intersection $P$** from the graph (and verify algebraically in your exercise book). "
            f"Give your answer in South African $(x\\ ;\\ y)$ form."
        )
        steps_sa = [
            f"From the graph, point $P$ aligns with $x = {ix}$ on the horizontal axis and $y = {iy}$ on the vertical axis.",
            "Verify algebraically by setting $f(x) = g(x)$:",
            f"${rhs1} = {rhs2}$",
            f"${dm}x = {dc}$",
            f"$x = {ix}$",
            f"Substitute $x = {ix}$ into ${eq1}$ to confirm $y = {iy}$.",
            f"The exact point of intersection is $({ix}\\ ;\\ {iy})$.",
        ]
        modelled_steps = [
            WorkedExampleStep(
                step_latex=f"${rhs1} = {rhs2}$",
                explanation_short="Set $f(x) = g(x)$ to verify the graphical crossing point algebraically.",
            ),
            WorkedExampleStep(
                step_latex=f"${dm}x = {dc}$",
                explanation_short=f"Group $x$-terms and constants to confirm $x = {ix}$.",
            ),
            WorkedExampleStep(
                step_latex=y_sub_latex,
                explanation_short=f"Substitute $x = {ix}$ back into $f(x)$ to calculate $y$.",
            ),
        ]
        diagram = _build_kp4_two_slanted_diagram(
            m1, c1, m2, c2, ix, iy, show_coords=is_worked_example
        )
        return {
            "prompt_sa": prompt_sa,
            "target_list": [str(ix), str(iy)],
            "steps_sa": steps_sa,
            "modelled_steps": modelled_steps,
            "faded_prompt": r"$y = \square$",
            "faded_canonical": str(iy),
            "diagram_spec": diagram,
        }

    if sv == "intersect_slanted_special_coord":
        m, c = params["m"], params["c"]
        orient, const_val = params["orient"], params["const_val"]
        ix, iy = params["target_x"], params["target_y"]
        eq1, eq2 = params["eq1_display"], params["eq2_display"]
        c_part = f" + {c}" if c > 0 else (f" - {abs(c)}" if c < 0 else "")

        prompt_sa = (
            f"The straight line ${eq1}$ and the special line ${eq2}$ are sketched on the same Cartesian plane below. "
            f"Read their exact **point of intersection $P$** and verify it on paper. "
            f"Give your answer in South African $(x\\ ;\\ y)$ form."
        )
        if orient == "horiz":
            steps_sa = [
                f"Because $P$ lies on ${eq2}$, its vertical coordinate is $y = {iy}$.",
                f"Substitute $y = {iy}$ into ${eq1}$ to verify $x$:",
                f"${iy} = {m}x{c_part}$",
                f"${iy - c} = {m}x$",
                f"$x = {ix}$",
                f"The point of intersection is $({ix}\\ ;\\ {iy})$.",
            ]
            modelled_steps = [
                WorkedExampleStep(
                    step_latex=f"${iy} = {m}x{c_part}$",
                    explanation_short=f"Substitute $y = {iy}$ from the horizontal line into the slanted line equation.",
                ),
                WorkedExampleStep(
                    step_latex=f"${iy - c} = {m}x$",
                    explanation_short=f"Divide both sides by ${m}$ to verify $x$.",
                ),
            ]
            faded_prompt = r"$x = \square$"
            faded_canonical = str(ix)
        else:
            prod_m = m * ix
            if c > 0:
                y_eval_latex = f"$y = {prod_m} + {c}$"
            elif c < 0:
                y_eval_latex = f"$y = {prod_m} - {abs(c)}$"
            else:
                y_eval_latex = f"$y = {m} \\times ({ix})$"
            steps_sa = [
                f"Because $P$ lies on ${eq2}$, its horizontal coordinate is $x = {ix}$.",
                f"Substitute $x = {ix}$ into ${eq1}$ to verify $y$:",
                f"$y = {m}({ix}){c_part}$",
                f"$y = {iy}$",
                f"The point of intersection is $({ix}\\ ;\\ {iy})$.",
            ]
            modelled_steps = [
                WorkedExampleStep(
                    step_latex=f"$x = {ix}$",
                    explanation_short=f"Point $P$ lies on the vertical line ${eq2}$.",
                ),
                WorkedExampleStep(
                    step_latex=y_eval_latex,
                    explanation_short=f"Substitute $x = {ix}$ into the slanted line equation to calculate $y$.",
                ),
            ]
            faded_prompt = r"$y = \square$"
            faded_canonical = str(iy)

        diagram = _build_kp4_slanted_special_diagram(
            m, c, orient, const_val, ix, iy, show_coords=is_worked_example
        )
        return {
            "prompt_sa": prompt_sa,
            "target_list": [str(ix), str(iy)],
            "steps_sa": steps_sa,
            "modelled_steps": modelled_steps,
            "faded_prompt": faded_prompt,
            "faded_canonical": faded_canonical,
            "diagram_spec": diagram,
        }

    # intersect_solve_x_equal
    m1, c1, m2, c2 = params["m1"], params["c1"], params["m2"], params["c2"]
    ix, iy = params["target_x"], params["target_y"]
    eq1, eq2 = params["eq1_display"], params["eq2_display"]
    rhs1 = eq1.split("=", 1)[1].strip()
    rhs2 = eq2.split("=", 1)[1].strip()
    dm = m1 - m2
    dc = c2 - c1

    prompt_sa = (
        f"The straight lines ${eq1}$ and ${eq2}$ are sketched on the Cartesian plane below. "
        f"Determine the exact **$x$-value** where the two graphs are equal (that is, where $f(x) = g(x)$). "
        f"Give your answer as a single number."
    )
    steps_sa = [
        "Two graphs are equal ($f(x) = g(x)$) at their point of intersection $P$.",
        "Verify the $x$-coordinate algebraically on paper:",
        f"${rhs1} = {rhs2}$",
        f"${dm}x = {dc}$",
        f"$x = {ix}$",
    ]
    modelled_steps = [
        WorkedExampleStep(
            step_latex=f"${rhs1} = {rhs2}$",
            explanation_short="Set $f(x) = g(x)$ at the crossing point $P$.",
        ),
        WorkedExampleStep(
            step_latex=f"${dm}x = {dc}$",
            explanation_short=f"Collect $x$-terms on the left and constants on the right, then divide by ${dm}$.",
        ),
    ]
    diagram = _build_kp4_two_slanted_diagram(
        m1, c1, m2, c2, ix, iy, show_coords=is_worked_example
    )
    return {
        "prompt_sa": prompt_sa,
        "target_list": [str(ix)],
        "steps_sa": steps_sa,
        "modelled_steps": modelled_steps,
        "faded_prompt": r"$x = \square$",
        "faded_canonical": str(ix),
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
    task_id: str,
    params: dict[str, Any],
    target_list: list[str],
    rng: random.Random,
) -> tuple[list[Any], str, dict[str, str], list[SocraticStepServerOnly]]:
    sv = params["sub_variant"]
    misconceptions: dict[str, str] = {}

    # 1. Single-select MCQ: KP 2 Dual-Intercept Graph Match (Lines A, B, C + None)
    if task_id == "pfa_dual_intercept_match_graph":
        target_letter: str = params["target_letter"]
        mc_options = [
            MultipleChoiceOption(option_id="A", label_sa_latex="Line $A$"),
            MultipleChoiceOption(option_id="B", label_sa_latex="Line $B$"),
            MultipleChoiceOption(option_id="C", label_sa_latex="Line $C$"),
            MultipleChoiceOption(option_id="D", label_sa_latex="None of the graphed lines"),
        ]
        for ltr in ("A", "B", "C"):
            if ltr != target_letter:
                misconceptions[ltr] = (
                    "Check both intercepts of the equation: set $x = 0$ to check where the line crosses the $y$-axis, "
                    "and set $y = 0$ to check where it crosses the $x$-axis."
                )
        misconceptions["D"] = (
            "One of the three labelled lines passes through both exact intercepts — re-check the signs of your $x$- and $y$-intercepts."
        )
        hint1 = (
            "Find the $y$-intercept first by substituting $x = 0$ into the equation, "
            "then check which labelled lines cross the $y$-axis at that value."
        )
        hint2 = (
            "Now find the $x$-intercept by substituting $y = 0$ and solving for $x$ to identify the unique matching line."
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
        return mc_options, target_letter, misconceptions, socratic_steps

    # 2. Coordinate-pair answers (arity 2)
    if len(target_list) == 2:
        tx_s, ty_s = target_list[0], target_list[1]
        correct_coord = _sa_coord_latex(tx_s, ty_s)
        swapped_coord = _sa_coord_latex(ty_s, tx_s)
        tx_i = int(tx_s)
        ty_i = int(ty_s)

        raw_distractors = [
            swapped_coord,
            _sa_coord_latex(str(-tx_i), str(ty_i)),
            _sa_coord_latex(str(tx_i), str(-ty_i)),
            _sa_coord_latex(str(tx_i + 1), str(ty_i)),
            _sa_coord_latex(str(tx_i), str(ty_i + 1)),
            _sa_coord_latex(str(-tx_i), str(-ty_i)),
        ]
        mc_options, correct_opt = build_mc_options(
            correct_coord,
            [d for d in raw_distractors if d != correct_coord],
            rng,
            wrap_math=True,
        )

        if tx_s != ty_s:
            misconceptions[f"{ty_s};{tx_s}"] = (
                "Check the order of your coordinates: always write the horizontal $x$-value first "
                "and the vertical $y$-value second in $(x\\ ;\\ y)$ form."
            )
        misconceptions[f"{-tx_i};{ty_i}"] = (
            "Check the sign of your $x$-coordinate carefully."
        )
        misconceptions[f"{tx_i};{-ty_i}"] = (
            "Check the sign of your $y$-coordinate carefully."
        )

        if sv == "table_point_on_sketched_line":
            hint1 = "Start at the origin and read the horizontal $x$-value of point $P$ first, then substitute into the equation to verify $y$."
            hint2 = "Write the ordered pair in South African $(x\\ ;\\ y)$ form with a semicolon between $x$ and $y$."
        elif task_id == "pfa_dual_intercept_second_intercept":
            ask_axis = params["ask_axis"]
            zero_var = "y" if ask_axis == "x" else "x"
            hint1 = f"To find the ${ask_axis}$-intercept, substitute ${zero_var} = 0$ into the equation and solve on paper."
            hint2 = "Write the intercept as an ordered pair $(x\\ ;\\ y)$, placing $0$ in the coordinate of the other axis."
        elif sv == "grad_int_next_point":
            hint1 = "Start at the $y$-intercept $(0\\ ;\\ c)$ and add the horizontal run $\\Delta x$ (denominator of $m$) to $x$."
            hint2 = "Add the vertical rise $\\Delta y$ (numerator of $m$, keeping its sign) to $c$, then write the point as $(x\\ ;\\ y)$."
        elif sv == "special_lines_intersection":
            hint1 = "The vertical line fixes the $x$-coordinate and the horizontal line fixes the $y$-coordinate."
            hint2 = "Combine both fixed values in $(x\\ ;\\ y)$ order — horizontal $x$ first, vertical $y$ second."
        else:
            hint1 = "Locate where the two straight lines cross at point $P$ and read the horizontal $x$-coordinate first, then the vertical $y$-coordinate."
            hint2 = "Verify your reading on paper by substituting $x$ into both equations to confirm they give the same $y$-value."

        socratic_steps = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex=hint1,
                expected_sub_answer_exprs=target_list,
                expected_arity=2,
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex=hint2,
                expected_sub_answer_exprs=target_list,
                expected_arity=2,
            ),
        ]
        return mc_options, correct_opt, misconceptions, socratic_steps

    # 3. Special-line equation answer (y = c or x = k)
    if sv == "special_lines_write_eq":
        ans_eq = target_list[0]
        k, c = params["k"], params["c"]
        if params["orient"] == "horiz":
            distractors = [f"x = {c}", f"y = {-c}", f"x = {k}", f"y = {k}"]
            misconceptions[f"x = {c}"] = (
                "A horizontal line has constant $y$-value, so its equation starts with $y = \\dots$, not $x = \\dots$."
            )
            misconceptions[f"y = {-c}"] = "Check the sign of the $y$-intercept on the vertical axis."
            hint1 = "Check which coordinate stays constant along a horizontal line parallel to the $x$-axis."
            hint2 = "Read where the horizontal line crosses the $y$-axis and write the equation in the form $y = c$."
        else:
            distractors = [f"y = {k}", f"x = {-k}", f"y = {c}", f"x = {c}"]
            misconceptions[f"y = {k}"] = (
                "A vertical line has constant $x$-value, so its equation starts with $x = \\dots$, not $y = \\dots$."
            )
            misconceptions[f"x = {-k}"] = "Check the sign of the $x$-intercept on the horizontal axis."
            hint1 = "Check which coordinate stays constant along a vertical line parallel to the $y$-axis."
            hint2 = "Read where the vertical line crosses the $x$-axis and write the equation in the form $x = k$."

        mc_options, correct_opt = build_mc_options(
            ans_eq, [d for d in distractors if d != ans_eq], rng, wrap_math=True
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

    # 4. Single numeric answer (KP 1 table missing y or KP 4 solve f(x) = g(x))
    ans_sa = target_list[0]
    ans_dec = Decimal(ans_sa.replace(",", "."))
    neg_sa = format_sa_number(-ans_dec, max_decimals=2)
    plus1_sa = format_sa_number(ans_dec + Decimal("1"), max_decimals=2)
    minus1_sa = format_sa_number(ans_dec - Decimal("1"), max_decimals=2)
    plus2_sa = format_sa_number(ans_dec + Decimal("2"), max_decimals=2)

    raw_dists = [neg_sa, plus1_sa, minus1_sa, plus2_sa]
    if sv == "intersect_solve_x_equal":
        iy_str = str(params["target_y"])
        raw_dists.insert(0, iy_str)
        if iy_str != ans_sa:
            misconceptions[iy_str] = (
                "That is the $y$-coordinate of the intersection! The question asks for the **$x$-value** where $f(x) = g(x)$."
            )
        hint1 = "Look at the point of intersection $P$ on the graph — read its **horizontal $x$-coordinate** first."
        hint2 = "Verify on paper by setting the right-hand sides equal ($f(x) = g(x)$) and solving for $x$."
    else:
        hint1 = "Substitute the given domain value $x$ directly into the linear equation on paper."
        hint2 = "Multiply by the gradient first (watching negative signs), then add or subtract the constant term."

    if neg_sa != ans_sa:
        misconceptions[neg_sa] = (
            "Check your signs carefully when multiplying negative numbers or moving terms across the equals sign."
        )

    ans_tex = ans_sa.replace(",", "{,}")
    dist_tex = [d.replace(",", "{,}") for d in raw_dists if d != ans_sa]
    mc_options, correct_opt = build_mc_options(ans_tex, dist_tex, rng, wrap_math=True)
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
class SketchingAndInterpretingLinearGraphsGenerator(QuestionGenerator):
    """Atomic micro-generator for gr9_pfa_017: Sketching and Interpreting Straight-Line Graphs."""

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
            task_id, params, rendered["target_list"], rng
        )

        for c_str in rendered["target_list"]:
            misconceptions.pop(c_str, None)

        fallback_idx = 1
        while len(misconceptions) < 2:
            alt_key = str(fallback_idx + 10)
            if alt_key not in rendered["target_list"] and alt_key not in misconceptions:
                misconceptions[alt_key] = (
                    "Check your working on paper with one equals sign per line and verify your coordinate order $(x\\ ;\\ y)$."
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

        seed_params_safe.setdefault("target_x", None)
        seed_params_safe.setdefault("target_y", None)

        if len(rendered["target_list"]) == 1:
            t0 = rendered["target_list"][0]
            if t0 not in ("A", "B", "C", "D") and "=" not in t0:
                seed_params_safe["ans_float"] = float(Decimal(t0.replace(",", ".")))
            else:
                seed_params_safe["ans_float"] = None
        else:
            seed_params_safe["ans_float"] = None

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
