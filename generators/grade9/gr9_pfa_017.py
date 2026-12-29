"""Standalone micro-generator for gr9_pfa_017: Special Lines and Points of Intersection.

Covers a 4-KP Grade 9 CAPS mastery progression using the Stage 0 deterministic
Cartesian Plane Renderer (``kind: "cartesian"`` v1.0):
  - KP 1: Lines through the origin (y = mx) and the 45-degree diagonal lines
          (y = x and y = -x): identifying equations, gradients, and points on the line
  - KP 2: Horizontal lines (y = c, gradient 0, parallel to the x-axis) and
          vertical lines (x = k, undefined gradient, parallel to the y-axis)
  - KP 3: Reading mixed special lines on one Cartesian plane (3 clearly labelled
          lines A, B, C combining a diagonal y = x / y = -x / y = mx, a horizontal
          y = c, and a vertical x = k) — writing equations or matching by letter
  - KP 4: Points of intersection on the Cartesian plane (MOTS / HOTS) — mixing
          y = x / y = -x with slanted lines, horizontal y = c with vertical x = k,
          and two slanted lines, giving exact (x ; y) coordinates (with swapped
          (y ; x) 1-slip detection) or the x-coordinate where two lines intersect
"""

from __future__ import annotations

import copy
import random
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
    make_cartesian_line,
    make_cartesian_point,
)
from generators.grade9._cartesian_layout import validate_cartesian_spec
from generators.grade9._common import (
    build_mc_options,
    build_spec_bundle,
    make_rng,
)

NODE_ID = "gr9_pfa_017"

_RULE_SUMMARY_BY_KP: dict[int, str] = {
    1: (
        "**Lines Through the Origin ($y = mx$) and $45^\\circ$ Diagonal Lines ($y = x$ and $y = -x$):**\n"
        "1. Every line of the form $y = mx$ has $c = 0$ and passes through the origin $(0\\ ;\\ 0)$.\n"
        "2. $y = x$ rises at $45^\\circ$ with gradient $m = 1$; $y = -x$ falls at $45^\\circ$ with gradient $m = -1$.\n"
        "3. From $(0\\ ;\\ 0)$ to any point $(x\\ ;\\ y)$ on the line, the gradient is $m = \\dfrac{y}{x}$."
    ),
    2: (
        "**Horizontal Lines ($y = c$) and Vertical Lines ($x = k$):**\n"
        "1. A **horizontal line** is parallel to the $x$-axis, has constant $y$-value ($y = c$), and has gradient **$0$**.\n"
        "2. A **vertical line** is parallel to the $y$-axis, has constant $x$-value ($x = k$), and has an **undefined** gradient.\n"
        "3. Never confuse a horizontal line's gradient ($0$) with a vertical line's gradient (undefined)."
    ),
    3: (
        "**Reading Mixed Special Lines on One Cartesian Plane:**\n"
        "1. Diagonal line through $(0\\ ;\\ 0)$: check $(1\\ ;\\ m)$ to write $y = x$, $y = -x$, or $y = mx$.\n"
        "2. Flat horizontal line cutting the $y$-axis at $c$: write $y = c$.\n"
        "3. Upright vertical line cutting the $x$-axis at $k$: write $x = k$."
    ),
    4: (
        "**Points of Intersection on the Cartesian Plane:**\n"
        "1. Locate where the two straight lines cross and read the horizontal $x$-value first and vertical $y$-value second in $(x\\ ;\\ y)$ form.\n"
        "2. A horizontal line $y = c$ and vertical line $x = k$ always intersect at $(k\\ ;\\ c)$.\n"
        "3. Verify algebraically by setting the two $y$-expressions equal with strictly one equals sign per line."
    ),
}

_TIER_SLOTS: dict[int, list[tuple[str, str]]] = {
    1: [
        ("pfa_origin_and_45_deg_lines", "origin_45_write_eq"),
        ("pfa_origin_and_45_deg_lines", "origin_45_state_gradient"),
        ("pfa_origin_and_45_deg_lines", "origin_45_point_on_line"),
    ],
    2: [
        ("pfa_horizontal_and_vertical_lines", "horiz_write_eq_graph"),
        ("pfa_horizontal_and_vertical_lines", "vert_write_eq_graph"),
        ("pfa_horizontal_and_vertical_lines", "parallel_axis_write_eq"),
        ("pfa_horizontal_and_vertical_lines", "special_line_gradient"),
    ],
    3: [
        ("pfa_mixed_special_lines_eq", "mixed_special_write_eq"),
        ("pfa_mixed_special_lines_match", "mixed_special_match_mcq"),
    ],
    4: [
        ("pfa_intersection_point", "intersect_diag_and_slanted"),
        ("pfa_intersection_point", "intersect_horiz_and_vert"),
        ("pfa_intersection_point", "intersect_two_slanted"),
        ("pfa_intersection_x_equal", "intersect_x_equal"),
        ("pfa_sketch_special_lines", "sketch_proportional_line"),
        ("pfa_sketch_special_lines", "sketch_horiz_vert_line"),
        ("pfa_sketch_special_lines", "sketch_two_lines_intersection"),
    ],
}

# 50/50 Pen-and-Paper Sketching mix for KP 4: even seeds -> sketching (3 sub-variants),
# odd seeds -> answer-only intersections (4 sub-variants).
_SKETCH_MIX_SLOTS: dict[int, tuple[list[tuple[str, str]], list[tuple[str, str]]]] = {
    4: (
        [
            ("pfa_intersection_point", "intersect_diag_and_slanted"),
            ("pfa_intersection_point", "intersect_horiz_and_vert"),
            ("pfa_intersection_point", "intersect_two_slanted"),
            ("pfa_intersection_x_equal", "intersect_x_equal"),
        ],
        [
            ("pfa_sketch_special_lines", "sketch_proportional_line"),
            ("pfa_sketch_special_lines", "sketch_horiz_vert_line"),
            ("pfa_sketch_special_lines", "sketch_two_lines_intersection"),
        ],
    ),
}


# ---------------------------------------------------------------------------
# Formatting & Spec Helpers
# ---------------------------------------------------------------------------


def _format_origin_eq(m: int) -> str:
    if m == 1:
        return "y = x"
    if m == -1:
        return "y = -x"
    return f"y = {m}x"


def _format_std_eq(m: int, c: int) -> str:
    if m == 0:
        return f"y = {c}"
    mx = "x" if m == 1 else ("-x" if m == -1 else f"{m}x")
    if c == 0:
        return f"y = {mx}"
    if c > 0:
        return f"y = {mx} + {c}"
    return f"y = {mx} - {abs(c)}"


def _sa_coord_latex(x: int, y: int) -> str:
    return f"({x}\\ ;\\ {y})"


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
    if seed is not None:
        return slots[(int(seed) - 1) % len(slots)]
    return rng.choice(slots)


def _find_task_by_id(spec: dict[str, Any], task_id: str) -> dict[str, Any]:
    for tier in spec["difficulty_ladder"].values():
        for task in tier["tasks"]:
            if task["task_id"] == task_id:
                return task
    raise ValueError(f"Task {task_id!r} not found in {NODE_ID} spec.json")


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


# ---------------------------------------------------------------------------
# Deterministic Pools (Clean Integer Intersections & Special Lines)
# ---------------------------------------------------------------------------

_ORIGIN_SLOPES: list[int] = [1, -1, 2, -2, 3, -3, 4, -4]
_KP1_ORIGIN_POINT_POOL: list[tuple[int, int, int]] = [
    (m, px, m * px)
    for m in _ORIGIN_SLOPES
    for px in (-4, -3, -2, -1, 1, 2, 3, 4)
    if 1 <= abs(m * px) <= 4
]
_KP1_POINT_ON_LINE_POOL: list[tuple[int, int]] = [
    (m, x_val)
    for m in _ORIGIN_SLOPES
    for x_val in (-5, -4, -3, -2, 2, 3, 4, 5)
    if abs(m * x_val) <= 16
]
_NONZERO_COORDS: list[int] = [-4, -3, -2, -1, 1, 2, 3, 4]

# KP 4a: y = x or y = -x intersecting a slanted line at clean integer (ix, iy) inside [-4, 4]
# Tuple: (m1, c1, m2, c2, ix, iy)
_KP4_DIAG_INTERSECT_POOL: list[tuple[int, int, int, int, int, int]] = [
    (1, 0, -1, 4, 2, 2),       # y = x and y = -x + 4 -> (2 ; 2)
    (1, 0, -1, -4, -2, -2),    # y = x and y = -x - 4 -> (-2 ; -2)
    (1, 0, 2, -3, 3, 3),       # y = x and y = 2x - 3 -> (3 ; 3)
    (1, 0, -2, 3, 1, 1),       # y = x and y = -2x + 3 -> (1 ; 1)
    (1, 0, -2, -3, -1, -1),    # y = x and y = -2x - 3 -> (-1 ; -1)
    (1, 0, 2, 2, -2, -2),      # y = x and y = 2x + 2 -> (-2 ; -2)
    (-1, 0, 1, 4, -2, 2),      # y = -x and y = x + 4 -> (-2 ; 2)
    (-1, 0, 1, -4, 2, -2),     # y = -x and y = x - 4 -> (2 ; -2)
    (-1, 0, 2, 3, -1, 1),      # y = -x and y = 2x + 3 -> (-1 ; 1)
    (-1, 0, 2, -3, 1, -1),     # y = -x and y = 2x - 3 -> (1 ; -1)
    (-1, 0, -2, 2, 2, -2),     # y = -x and y = -2x + 2 -> (2 ; -2)
    (-1, 0, -2, -2, -2, 2),    # y = -x and y = -2x - 2 -> (-2 ; 2)
]

# KP 4c: Two slanted lines meeting at clean integer (ix, iy) with ix != iy
_KP4_SLANTED_INTERSECT_POOL: list[tuple[int, int, int, int, int, int]] = [
    (1, 2, -1, 4, 1, 3),       # y = x + 2 and y = -x + 4 -> (1 ; 3)
    (2, -1, -1, 2, 1, 1),      # excluded below if ix == iy; keep only ix != iy
    (2, 1, -1, 4, 1, 3),       # y = 2x + 1 and y = -x + 4 -> (1 ; 3)
    (1, 3, -2, 0, -1, 2),      # y = x + 3 and y = -2x -> (-1 ; 2)
    (2, -2, -1, 4, 2, 2),      # skip ix==iy
    (1, -2, -1, 4, 3, 1),      # y = x - 2 and y = -x + 4 -> (3 ; 1)
    (1, -3, -1, 1, 2, -1),     # y = x - 3 and y = -x + 1 -> (2 ; -1)
    (2, 2, -1, -1, -1, 0),     # y = 2x + 2 and y = -x - 1 -> (-1 ; 0)
    (2, -3, -1, 3, 2, 1),      # y = 2x - 3 and y = -x + 3 -> (2 ; 1)
    (1, 1, -2, -2, -1, 0),     # y = x + 1 and y = -2x - 2 -> (-1 ; 0)
    (2, 3, 1, 1, -2, -1),      # y = 2x + 3 and y = x + 1 -> (-2 ; -1)
    (-2, 1, 1, -2, 1, -1),     # y = -2x + 1 and y = x - 2 -> (1 ; -1)
    (2, -4, -1, 2, 2, 0),      # y = 2x - 4 and y = -x + 2 -> (2 ; 0)
    (-1, 3, 2, -3, 2, 1),      # y = -x + 3 and y = 2x - 3 -> (2 ; 1)
    (1, 2, 2, 3, -1, 1),       # y = x + 2 and y = 2x + 3 -> (-1 ; 1)
    (-1, -1, 2, 2, -1, 0),     # y = -x - 1 and y = 2x + 2 -> (-1 ; 0)
    (1, -1, -2, 5, 2, 1),      # y = x - 1 and y = -2x + 5 -> (2 ; 1)
    (-2, -1, 1, 2, -1, 1),     # y = -2x - 1 and y = x + 2 -> (-1 ; 1)
]
_KP4_SLANTED_INTERSECT_POOL = [t for t in _KP4_SLANTED_INTERSECT_POOL if t[4] != t[5]]


# ---------------------------------------------------------------------------
# Cached Validated Cartesian Diagram Builders
# ---------------------------------------------------------------------------


@lru_cache(maxsize=128)
def _cached_origin_line_diagram(m: int, px: int = 1, py: int | None = None) -> dict[str, Any]:
    mark_y = m * px if py is None else py
    domain = {"xMin": -5, "xMax": 5, "yMin": -5, "yMax": 5, "xStep": 1, "yStep": 1}
    pts = [
        make_cartesian_point("origin", 0, 0, show_coords=False, color_role="accent"),
        make_cartesian_point("step_pt", px, mark_y, show_coords=False, color_role="secondary"),
    ]
    spec = build_cartesian_spec(
        domain=domain,
        axes=_make_axes_config(1, 1),
        lines=[
            make_cartesian_line("line_origin", slope=m, y_intercept=0, domain=domain, color_role="primary"),
        ],
        points=pts,
        alt_text=f"Straight line passing through the origin (0 ; 0) and ({px} ; {mark_y}).",
    )
    assert validate_cartesian_spec(spec) == [], f"Invalid origin diagram for m={m}, pt=({px},{mark_y})"
    return spec


@lru_cache(maxsize=128)
def _cached_single_special_line_diagram(orientation: str, value: int) -> dict[str, Any]:
    domain = {"xMin": -5, "xMax": 5, "yMin": -5, "yMax": 5, "xStep": 1, "yStep": 1}
    if orientation == "horizontal":
        line = make_cartesian_line("line_h", slope=0, y_intercept=value, domain=domain, color_role="primary")
        alt = f"Horizontal straight line parallel to the x-axis crossing the y-axis at (0 ; {value})."
    else:
        line = make_cartesian_line("line_v", vertical_x=value, domain=domain, color_role="primary")
        alt = f"Vertical straight line parallel to the y-axis crossing the x-axis at ({value} ; 0)."
    spec = build_cartesian_spec(
        domain=domain,
        axes=_make_axes_config(1, 1),
        lines=[line],
        points=[],
        alt_text=alt,
    )
    assert validate_cartesian_spec(spec) == [], f"Invalid special diagram for {orientation} {value}"
    return spec


@lru_cache(maxsize=256)
def _cached_mixed_special_lines_diagram(
    lines_key: tuple[tuple[str, str, int], ...],
) -> dict[str, Any]:
    """Plot 3 labelled special lines A, B, C: one diagonal (origin), one horizontal, one vertical."""
    domain = {"xMin": -5, "xMax": 5, "yMin": -5, "yMax": 5, "xStep": 1, "yStep": 1}
    color_roles = ["primary", "secondary", "accent"]
    lines = []
    for idx, (letter, kind, val) in enumerate(lines_key):
        if kind == "origin":
            lines.append(
                make_cartesian_line(
                    f"line_{letter.lower()}",
                    slope=val,
                    y_intercept=0,
                    domain=domain,
                    label=letter,
                    color_role=color_roles[idx % 3],
                )
            )
        elif kind == "horizontal":
            lines.append(
                make_cartesian_line(
                    f"line_{letter.lower()}",
                    slope=0,
                    y_intercept=val,
                    domain=domain,
                    label=letter,
                    color_role=color_roles[idx % 3],
                )
            )
        else:
            lines.append(
                make_cartesian_line(
                    f"line_{letter.lower()}",
                    vertical_x=val,
                    domain=domain,
                    label=letter,
                    color_role=color_roles[idx % 3],
                )
            )
    spec = build_cartesian_spec(
        domain=domain,
        axes=_make_axes_config(1, 1),
        lines=lines,
        points=[],
        alt_text="Cartesian plane displaying three labelled special lines A, B, and C.",
    )
    assert validate_cartesian_spec(spec) == [], f"Invalid mixed special diagram for {lines_key}"
    return spec


@lru_cache(maxsize=128)
def _cached_sketch_prop_diagram(m: int, x_fix: int, y_fix: int) -> dict[str, Any]:
    domain = {"xMin": -5, "xMax": 5, "yMin": -5, "yMax": 5, "xStep": 1, "yStep": 1}
    eq_str = _format_origin_eq(m)
    spec = build_cartesian_spec(
        domain=domain,
        axes=_make_axes_config(1, 1),
        lines=[
            make_cartesian_line(
                "line_prop",
                slope=m,
                y_intercept=0,
                domain=domain,
                label=eq_str,
                color_role="primary",
            ),
        ],
        points=[
            make_cartesian_point("pt_origin", 0, 0, show_coords=True, color_role="accent"),
            make_cartesian_point("pt_check", x_fix, y_fix, show_coords=True, color_role="secondary"),
        ],
        alt_text=f"Proportional straight line {eq_str} through (0 ; 0) and ({x_fix} ; {y_fix}).",
    )
    assert validate_cartesian_spec(spec) == [], f"Invalid sketch prop diagram for {eq_str}"
    return spec


@lru_cache(maxsize=128)
def _cached_sketch_hv_diagram(
    orientation: str,
    val: int,
    p1x: int,
    p1y: int,
    p2x: int,
    p2y: int,
) -> dict[str, Any]:
    domain = {"xMin": -5, "xMax": 5, "yMin": -5, "yMax": 5, "xStep": 1, "yStep": 1}
    if orientation == "horizontal":
        eq_str = f"y = {val}"
        line = make_cartesian_line(
            "line_h", slope=0, y_intercept=val, domain=domain, label=eq_str, color_role="primary"
        )
    else:
        eq_str = f"x = {val}"
        line = make_cartesian_line(
            "line_v", vertical_x=val, domain=domain, label=eq_str, color_role="primary"
        )
    spec = build_cartesian_spec(
        domain=domain,
        axes=_make_axes_config(1, 1),
        lines=[line],
        points=[
            make_cartesian_point("pt_1", p1x, p1y, show_coords=True, color_role="primary"),
            make_cartesian_point("pt_2", p2x, p2y, show_coords=True, color_role="secondary"),
        ],
        alt_text=(
            f"Special straight line {eq_str} plotted through ({p1x} ; {p1y}) and ({p2x} ; {p2y})."
        ),
    )
    assert validate_cartesian_spec(spec) == [], f"Invalid sketch hv diagram for {eq_str}"
    return spec


@lru_cache(maxsize=256)
def _cached_sketch_two_lines_diagram(
    m1: int,
    c1: int,
    m2: int,
    c2: int,
    ix: int,
    iy: int,
) -> dict[str, Any]:
    domain = {"xMin": -5, "xMax": 5, "yMin": -5, "yMax": 5, "xStep": 1, "yStep": 1}
    eq1 = _format_std_eq(m1, c1)
    eq2 = _format_std_eq(m2, c2)
    l1 = make_cartesian_line(
        "line_f", slope=m1, y_intercept=c1, domain=domain, label=f"f: {eq1}", color_role="primary"
    )
    l2 = make_cartesian_line(
        "line_g", slope=m2, y_intercept=c2, domain=domain, label=f"g: {eq2}", color_role="secondary"
    )
    spec = build_cartesian_spec(
        domain=domain,
        axes=_make_axes_config(1, 1),
        lines=[l1, l2],
        points=[
            make_cartesian_point("pt_inter", ix, iy, show_coords=True, color_role="accent"),
        ],
        alt_text=(
            f"Line f ({eq1}) and Line g ({eq2}) intersecting at ({ix} ; {iy})."
        ),
    )
    assert validate_cartesian_spec(spec) == [], f"Invalid sketch two-lines diagram for {eq1}, {eq2}"
    return spec


@lru_cache(maxsize=256)
def _cached_intersection_diagram(
    kind: str,
    a1: int,
    b1: int,
    a2: int,
    b2: int,
    ix: int,
    iy: int,
) -> dict[str, Any]:
    domain = {"xMin": -5, "xMax": 5, "yMin": -5, "yMax": 5, "xStep": 1, "yStep": 1}
    if kind == "hv":
        # a1 is vertical x = k, b2 is horizontal y = c
        l1 = make_cartesian_line("line_1", vertical_x=a1, domain=domain, label=f"x = {a1}", color_role="primary")
        l2 = make_cartesian_line("line_2", slope=0, y_intercept=b2, domain=domain, label=f"y = {b2}", color_role="secondary")
        alt = f"Vertical line x = {a1} and horizontal line y = {b2} intersecting at ({ix} ; {iy})."
    else:
        lbl1 = _format_std_eq(a1, b1)
        lbl2 = _format_std_eq(a2, b2)
        l1 = make_cartesian_line("line_1", slope=a1, y_intercept=b1, domain=domain, label=lbl1, color_role="primary")
        l2 = make_cartesian_line("line_2", slope=a2, y_intercept=b2, domain=domain, label=lbl2, color_role="secondary")
        alt = f"Straight lines {lbl1} and {lbl2} intersecting at ({ix} ; {iy})."
    spec = build_cartesian_spec(
        domain=domain,
        axes=_make_axes_config(1, 1),
        lines=[l1, l2],
        points=[
            make_cartesian_point("pt_inter", ix, iy, show_coords=False, color_role="accent"),
        ],
        alt_text=alt,
    )
    assert validate_cartesian_spec(spec) == [], f"Invalid intersection diagram for {kind} {(a1, b1, a2, b2)}"
    return spec


# ---------------------------------------------------------------------------
# Parameter Sampling & Rendering
# ---------------------------------------------------------------------------


def _sample_params(
    task_id: str,
    sub_variant: str,
    seed: int | None,
    rng: random.Random,
) -> dict[str, Any]:
    if sub_variant == "origin_45_write_eq":
        m, mark_x, mark_y = _pick_from_pool(_KP1_ORIGIN_POINT_POOL, seed, rng, salt=101)
        eq_str = _format_origin_eq(m)
        return {
            "task_id": task_id,
            "sub_variant": sub_variant,
            "m": m,
            "mark_x": mark_x,
            "mark_y": mark_y,
            "ans_display": eq_str,
            "ans_float": float(m),
        }

    if sub_variant == "origin_45_state_gradient":
        m, mark_x, mark_y = _pick_from_pool(_KP1_ORIGIN_POINT_POOL, seed, rng, salt=109)
        return {
            "task_id": task_id,
            "sub_variant": sub_variant,
            "m": m,
            "mark_x": mark_x,
            "mark_y": mark_y,
            "ans_display": str(m),
            "ans_float": float(m),
        }

    if sub_variant == "origin_45_point_on_line":
        m, x_val = _pick_from_pool(_KP1_POINT_ON_LINE_POOL, seed, rng, salt=117)
        y_val = m * x_val
        return {
            "task_id": task_id,
            "sub_variant": sub_variant,
            "m": m,
            "x_val": x_val,
            "y_val": y_val,
            "eq_display": _format_origin_eq(m),
            "ans_display": str(y_val),
            "ans_float": float(y_val),
        }

    if sub_variant == "horiz_write_eq_graph":
        c = _pick_from_pool(_NONZERO_COORDS, seed, rng, salt=201)
        return {
            "task_id": task_id,
            "sub_variant": sub_variant,
            "orientation": "horizontal",
            "val": c,
            "ans_display": f"y = {c}",
        }

    if sub_variant == "vert_write_eq_graph":
        k = _pick_from_pool(_NONZERO_COORDS, seed, rng, salt=209)
        return {
            "task_id": task_id,
            "sub_variant": sub_variant,
            "orientation": "vertical",
            "val": k,
            "ans_display": f"x = {k}",
        }

    if sub_variant == "parallel_axis_write_eq":
        orientation = rng.choice(["horizontal", "vertical"])
        px = rng.choice([-5, -4, -3, -2, -1, 1, 2, 3, 4, 5])
        py = rng.choice([v for v in (-5, -4, -3, -2, -1, 1, 2, 3, 4, 5) if v != px])
        if orientation == "horizontal":
            ans_eq = f"y = {py}"
            val = py
        else:
            ans_eq = f"x = {px}"
            val = px
        return {
            "task_id": task_id,
            "sub_variant": sub_variant,
            "orientation": orientation,
            "px": px,
            "py": py,
            "val": val,
            "ans_display": ans_eq,
        }

    if sub_variant == "special_line_gradient":
        orientation = rng.choice(["horizontal", "vertical"])
        val = rng.choice(_NONZERO_COORDS)
        ans = "0" if orientation == "horizontal" else "undefined"
        return {
            "task_id": task_id,
            "sub_variant": sub_variant,
            "orientation": orientation,
            "val": val,
            "ans_display": ans,
        }

    if sub_variant in {"mixed_special_write_eq", "mixed_special_match_mcq"}:
        diag_m = rng.choice([1, -1, 2, -2])
        horiz_c = rng.choice([-4, -3, -2, 2, 3, 4])
        vert_k = rng.choice([-4, -3, -2, 2, 3, 4])
        items = [
            ("origin", diag_m, _format_origin_eq(diag_m)),
            ("horizontal", horiz_c, f"y = {horiz_c}"),
            ("vertical", vert_k, f"x = {vert_k}"),
        ]
        rng.shuffle(items)
        letters = ["A", "B", "C"]
        assigned = [(letters[i], items[i][0], items[i][1], items[i][2]) for i in range(3)]
        target_idx = rng.randrange(3)
        t_letter, t_kind, t_val, t_eq = assigned[target_idx]
        lines_key = tuple((lt, knd, v) for lt, knd, v, _ in assigned)
        return {
            "task_id": task_id,
            "sub_variant": sub_variant,
            "lines_key": lines_key,
            "assigned": assigned,
            "target_letter": t_letter,
            "target_kind": t_kind,
            "target_val": t_val,
            "target_eq": t_eq,
            "ans_display": t_eq if sub_variant == "mixed_special_write_eq" else t_letter,
        }

    if sub_variant == "intersect_diag_and_slanted":
        m1, c1, m2, c2, ix, iy = rng.choice(_KP4_DIAG_INTERSECT_POOL)
        return {
            "task_id": task_id,
            "sub_variant": sub_variant,
            "kind": "slanted",
            "m1": m1,
            "c1": c1,
            "m2": m2,
            "c2": c2,
            "target_x": ix,
            "target_y": iy,
        }

    if sub_variant == "intersect_horiz_and_vert":
        k = rng.choice(_NONZERO_COORDS)
        c = rng.choice([v for v in _NONZERO_COORDS if v != k])
        return {
            "task_id": task_id,
            "sub_variant": sub_variant,
            "kind": "hv",
            "k": k,
            "c": c,
            "target_x": k,
            "target_y": c,
        }

    if sub_variant == "intersect_two_slanted":
        m1, c1, m2, c2, ix, iy = rng.choice(_KP4_SLANTED_INTERSECT_POOL)
        return {
            "task_id": task_id,
            "sub_variant": sub_variant,
            "kind": "slanted",
            "m1": m1,
            "c1": c1,
            "m2": m2,
            "c2": c2,
            "target_x": ix,
            "target_y": iy,
        }

    if sub_variant == "sketch_proportional_line":
        m = rng.choice(_ORIGIN_SLOPES)
        if abs(m) == 1:
            x_fix = rng.choice([-3, -2, 2, 3])
        elif abs(m) == 2:
            x_fix = rng.choice([-2, -1, 1, 2])
        else:
            x_fix = rng.choice([-1, 1])
        y_fix = m * x_fix
        eq_str = _format_origin_eq(m)
        return {
            "task_id": task_id,
            "sub_variant": sub_variant,
            "m": m,
            "x_fix": x_fix,
            "y_fix": y_fix,
            "eq_display": eq_str,
            "anchor1_coord": f"({x_fix} ; {y_fix})",
            "target_x": x_fix,
            "target_y": y_fix,
        }

    if sub_variant == "sketch_horiz_vert_line":
        orientation = rng.choice(["horizontal", "vertical"])
        val = rng.choice(_NONZERO_COORDS)
        other_coord = 2 if val != 2 else -2
        if orientation == "horizontal":
            p1x, p1y = 0, val
            p2x, p2y = other_coord, val
            eq_str = f"y = {val}"
        else:
            p1x, p1y = val, 0
            p2x, p2y = val, other_coord
            eq_str = f"x = {val}"
        return {
            "task_id": task_id,
            "sub_variant": sub_variant,
            "orientation": orientation,
            "val": val,
            "p1x": p1x,
            "p1y": p1y,
            "p2x": p2x,
            "p2y": p2y,
            "eq_display": eq_str,
            "anchor1_coord": f"({p1x} ; {p1y})",
            "anchor2_coord": f"({p2x} ; {p2y})",
            "target_x": p1x,
            "target_y": p1y,
        }

    if sub_variant == "sketch_two_lines_intersection":
        m1, c1, m2, c2, ix, iy = rng.choice(_KP4_SLANTED_INTERSECT_POOL)
        return {
            "task_id": task_id,
            "sub_variant": sub_variant,
            "m1": m1,
            "c1": c1,
            "m2": m2,
            "c2": c2,
            "eq1": _format_std_eq(m1, c1),
            "eq2": _format_std_eq(m2, c2),
            "anchor1_coord": f"({ix} ; {iy})",
            "target_x": ix,
            "target_y": iy,
        }

    # intersect_x_equal
    m1, c1, m2, c2, ix, iy = rng.choice(_KP4_DIAG_INTERSECT_POOL + _KP4_SLANTED_INTERSECT_POOL)
    return {
        "task_id": task_id,
        "sub_variant": sub_variant,
        "kind": "slanted",
        "m1": m1,
        "c1": c1,
        "m2": m2,
        "c2": c2,
        "target_x": ix,
        "target_y": iy,
        "ans_float": float(ix),
    }


def _target_key_from_params(task_id: str, params: dict[str, Any]) -> tuple[str, ...]:
    if task_id == "pfa_sketch_special_lines":
        sv = params["sub_variant"]
        if sv == "sketch_proportional_line":
            return (str(params["x_fix"]), str(params["y_fix"]))
        if sv == "sketch_horiz_vert_line":
            return (str(params["p2x"]), str(params["p2y"]))
        return (str(params["target_x"]), str(params["target_y"]))
    if task_id == "pfa_intersection_point":
        return (str(params["target_x"]), str(params["target_y"]))
    if task_id == "pfa_intersection_x_equal":
        return (str(params["target_x"]),)
    return (str(params["ans_display"]),)


def _render_problem_parts(
    task_id: str,
    params: dict[str, Any],
    *,
    is_worked_example: bool,
) -> dict[str, Any]:
    sv = params["sub_variant"]

    if sv == "sketch_proportional_line":
        m = int(params["m"])
        x_fix = int(params["x_fix"])
        y_fix = int(params["y_fix"])
        eq_str = str(params["eq_display"])
        pt_latex = _sa_coord_latex(x_fix, y_fix)
        solution_diagram = copy.deepcopy(_cached_sketch_prop_diagram(m, x_fix, y_fix))
        if is_worked_example:
            prompt_sa = (
                f"Sketch the proportional straight line ${eq_str}$ through the origin $(0\\ ;\\ 0)$ "
                f"and determine the check point at $x = {x_fix}$ in $(x\\ ;\\ y)$ form."
            )
        else:
            prompt_sa = (
                f"Sketch the proportional straight line ${eq_str}$ on paper (axes from $-5$ to $5$). "
                f"First enter the non-origin check point on the line at $x = {x_fix}$ in South African $(x\\ ;\\ y)$ form."
            )
        steps_sa = [
            f"Since ${eq_str}$ has $c = 0$, the line passes through the origin $(0\\ ;\\ 0)$.",
            f"Substitute $x = {x_fix}$ into ${eq_str}$:",
            f"$y = {m}({x_fix})$",
            f"$y = {y_fix}$",
            f"Plot $(0\\ ;\\ 0)$ and ${pt_latex}$ on labelled $x$- and $y$-axes.",
            f"Draw one straight ruler line with arrowheads and label it ${eq_str}$.",
        ]
        sketch_task = SketchTaskSpec(
            anchor_mode="single",
            grid_hint=SketchBoundsSpec(x_min=-5, x_max=5, y_min=-5, y_max=5, step=1),
            anchors=[
                SketchAnchorSpec(
                    anchor_id="pt_check",
                    label_sa_latex=f"Non-origin point on the line at $x = {x_fix}$",
                    rule="on_line_not_origin",
                    canonical_x=str(x_fix),
                    canonical_y=str(y_fix),
                    x_fixed=str(x_fix),
                    error_hint_sa_latex=(
                        f"Substitute $x = {x_fix}$ into ${eq_str}$ carefully, watching negative signs, "
                        "and write $(x\\ ;\\ y)$."
                    ),
                ),
            ],
            self_check_items=[
                SketchSelfCheckItem(
                    check_id="prop_origin",
                    label_sa_latex="The line passes cleanly through the origin $(0\\ ;\\ 0)$.",
                    category="points",
                ),
                SketchSelfCheckItem(
                    check_id="prop_quadrants_point",
                    label_sa_latex=(
                        "The line enters the right quadrants and passes through your plotted check point."
                    ),
                    category="orientation",
                ),
                SketchSelfCheckItem(
                    check_id="prop_ruler_axes_eq",
                    label_sa_latex=(
                        "One straight ruler line extends with arrowheads, labelled $x$- and $y$-axes, "
                        "and its equation written clearly."
                    ),
                    category="line",
                ),
            ],
            server_line_equations=[eq_str],
            solution_visual_spec=solution_diagram,
        )
        return {
            "prompt_sa": prompt_sa,
            "target_list": [f"({x_fix} ; {y_fix})"],
            "steps_sa": steps_sa,
            "diagram_spec": solution_diagram if is_worked_example else None,
            "modelled_steps": [
                WorkedExampleStep(
                    step_latex="Every line of the form $y = mx$ passes through the origin $(0\\ ;\\ 0)$.",
                    explanation_short="Mark the origin $(0\\ ;\\ 0)$ first on your Cartesian plane.",
                ),
                WorkedExampleStep(
                    step_latex=f"Substitute $x = {x_fix}$ into ${eq_str}$: $y = {m}({x_fix})$.",
                    explanation_short="Calculate $y$ and write the second point in $(x\\ ;\\ y)$ form.",
                ),
            ],
            "faded_prompt": rf"$\text{{Point at }} x = {x_fix}:\ \square$",
            "faded_answer": f"({x_fix} ; {y_fix})",
            "faded_input_type": "coordinate",
            "faded_options": None,
            "sketch_task": None if is_worked_example else sketch_task,
        }

    if sv == "sketch_horiz_vert_line":
        orientation = str(params["orientation"])
        val = int(params["val"])
        p1x, p1y = int(params["p1x"]), int(params["p1y"])
        p2x, p2y = int(params["p2x"]), int(params["p2y"])
        eq_str = str(params["eq_display"])
        solution_diagram = copy.deepcopy(
            _cached_sketch_hv_diagram(orientation, val, p1x, p1y, p2x, p2y)
        )
        if orientation == "horizontal":
            desc = "horizontal line (parallel to the $x$-axis)"
            const_hint = f"Every point on ${eq_str}$ keeps $y = {val}$ constant while $x$ can change."
        else:
            desc = "vertical line (parallel to the $y$-axis)"
            const_hint = f"Every point on ${eq_str}$ keeps $x = {val}$ constant while $y$ can change."
        if is_worked_example:
            prompt_sa = (
                f"Sketch the special straight line ${eq_str}$ by identifying two distinct points "
                "on the line inside $-5 \\le x \\le 5$, $-5 \\le y \\le 5$."
            )
        else:
            prompt_sa = (
                f"Sketch the special straight line ${eq_str}$ on paper (axes from $-5$ to $5$). "
                "First enter any two distinct points $(x\\ ;\\ y)$ that lie on this line inside the grid."
            )
        steps_sa = [
            f"Recognise that ${eq_str}$ is a {desc}.",
            const_hint,
            f"Two distinct grid points on the line are ${_sa_coord_latex(p1x, p1y)}$ and ${_sa_coord_latex(p2x, p2y)}$.",
            f"Plot both points and draw one straight ruler line with arrowheads labelled ${eq_str}$.",
        ]
        sketch_task = SketchTaskSpec(
            anchor_mode="pair",
            grid_hint=SketchBoundsSpec(x_min=-5, x_max=5, y_min=-5, y_max=5, step=1),
            anchors=[
                SketchAnchorSpec(
                    anchor_id="pt_1",
                    label_sa_latex="First point on the line $(x\\ ;\\ y)$",
                    rule="on_line_distinct",
                    canonical_x=str(p1x),
                    canonical_y=str(p1y),
                    error_hint_sa_latex=const_hint,
                ),
                SketchAnchorSpec(
                    anchor_id="pt_2",
                    label_sa_latex="Second distinct point on the line $(x\\ ;\\ y)$",
                    rule="on_line_distinct",
                    canonical_x=str(p2x),
                    canonical_y=str(p2y),
                    must_differ_from_anchor_id="pt_1",
                    error_hint_sa_latex=(
                        f"{const_hint} Choose a different point from your first point."
                    ),
                ),
            ],
            self_check_items=[
                SketchSelfCheckItem(
                    check_id="hv_orientation",
                    label_sa_latex=(
                        "The line has the right orientation: flat horizontal for $y = c$, "
                        "or upright vertical for $x = k$."
                    ),
                    category="orientation",
                ),
                SketchSelfCheckItem(
                    check_id="hv_axis_cut",
                    label_sa_latex=(
                        "The line cuts the right axis at the constant value with its coordinate "
                        "$(x\\ ;\\ y)$ clearly marked."
                    ),
                    category="axes",
                ),
                SketchSelfCheckItem(
                    check_id="hv_ruler_eq",
                    label_sa_latex=(
                        "One straight ruler line is drawn with arrowheads at both ends "
                        "and its equation written clearly."
                    ),
                    category="line",
                ),
            ],
            server_line_equations=[eq_str],
            solution_visual_spec=solution_diagram,
        )
        return {
            "prompt_sa": prompt_sa,
            "target_list": [f"({p1x} ; {p1y})", f"({p2x} ; {p2y})"],
            "steps_sa": steps_sa,
            "diagram_spec": solution_diagram if is_worked_example else None,
            "modelled_steps": [
                WorkedExampleStep(
                    step_latex=f"Identify that ${eq_str}$ is a {desc}.",
                    explanation_short="Keep the constant coordinate fixed and vary the other coordinate.",
                ),
                WorkedExampleStep(
                    step_latex=f"First point on the line: ${_sa_coord_latex(p1x, p1y)}$.",
                    explanation_short="Choose a second distinct point keeping the constant coordinate unchanged.",
                ),
            ],
            "faded_prompt": r"$\text{Second point}:\ \square$",
            "faded_answer": f"({p2x} ; {p2y})",
            "faded_input_type": "coordinate",
            "faded_options": None,
            "sketch_task": None if is_worked_example else sketch_task,
        }

    if sv == "sketch_two_lines_intersection":
        m1, c1 = int(params["m1"]), int(params["c1"])
        m2, c2 = int(params["m2"]), int(params["c2"])
        ix, iy = int(params["target_x"]), int(params["target_y"])
        eq1 = str(params["eq1"])
        eq2 = str(params["eq2"])
        rhs1 = eq1.split("=", 1)[1].strip()
        rhs2 = eq2.split("=", 1)[1].strip()
        dm = m1 - m2
        dc = c2 - c1
        coord_latex = _sa_coord_latex(ix, iy)
        c1_op = f" + {c1}" if c1 > 0 else (f" - {abs(c1)}" if c1 < 0 else "")
        solution_diagram = copy.deepcopy(
            _cached_sketch_two_lines_diagram(m1, c1, m2, c2, ix, iy)
        )
        if is_worked_example:
            prompt_sa = (
                f"Sketch Line $f$ (${eq1}$) and Line $g$ (${eq2}$) on the same Cartesian plane "
                "and calculate their point of intersection in $(x\\ ;\\ y)$ form."
            )
        else:
            prompt_sa = (
                f"Sketch Line $f$ (${eq1}$) and Line $g$ (${eq2}$) on the same set of axes on paper "
                "(axes from $-5$ to $5$). First calculate and enter their exact point of intersection "
                "in South African $(x\\ ;\\ y)$ form."
            )
        steps_sa = [
            "Set the two $y$-expressions equal to find where Line $f$ and Line $g$ cross:",
            f"${rhs1} = {rhs2}$",
            f"${dm}x = {dc}$",
            f"$x = {ix}$",
            f"Substitute $x = {ix}$ into Line $f$ (${eq1}$):",
            f"$y = {m1}({ix}){c1_op}$",
            f"$y = {iy}$",
            f"The point of intersection is ${coord_latex}$.",
            f"Sketch Line $f$ (${eq1}$) with a straight ruler line and arrowheads.",
            f"Sketch Line $g$ (${eq2}$) on the same axes and mark ${coord_latex}$.",
        ]
        sketch_task = SketchTaskSpec(
            anchor_mode="single",
            grid_hint=SketchBoundsSpec(x_min=-5, x_max=5, y_min=-5, y_max=5, step=1),
            anchors=[
                SketchAnchorSpec(
                    anchor_id="intersection",
                    label_sa_latex="Point of intersection $(x\\ ;\\ y)$ of Line $f$ and Line $g$",
                    rule="exact_coordinate",
                    canonical_x=str(ix),
                    canonical_y=str(iy),
                    error_hint_sa_latex=(
                        "Set the two $y$-expressions equal to solve for $x$, then substitute back "
                        "to find $y$ and check that your point satisfies both equations."
                    ),
                ),
            ],
            self_check_items=[
                SketchSelfCheckItem(
                    check_id="two_lines_labelled",
                    label_sa_latex=(
                        "Both Line $f$ and Line $g$ are plotted and labelled clearly with "
                        "their $y = mx + c$ equations."
                    ),
                    category="line",
                ),
                SketchSelfCheckItem(
                    check_id="intersection_match",
                    label_sa_latex=(
                        "The crossing point of Line $f$ and Line $g$ matches your calculated "
                        "point of intersection $(x\\ ;\\ y)$."
                    ),
                    category="intersection",
                ),
                SketchSelfCheckItem(
                    check_id="axes_ruler_arrows",
                    label_sa_latex=(
                        "Both axes are labelled $x$ and $y$ with an even scale, and both "
                        "straight ruler lines have arrowheads."
                    ),
                    category="axes",
                ),
            ],
            server_line_equations=[eq1, eq2],
            solution_visual_spec=solution_diagram,
        )
        return {
            "prompt_sa": prompt_sa,
            "target_list": [f"({ix} ; {iy})"],
            "steps_sa": steps_sa,
            "diagram_spec": solution_diagram if is_worked_example else None,
            "modelled_steps": [
                WorkedExampleStep(
                    step_latex=f"${rhs1} = {rhs2}$",
                    explanation_short="Set the two $y$-expressions equal to find the $x$-coordinate where the lines cross.",
                ),
                WorkedExampleStep(
                    step_latex=f"$x = {ix}$",
                    explanation_short="Substitute this $x$-value into either equation to calculate $y$ and write $(x\\ ;\\ y)$.",
                ),
            ],
            "faded_prompt": r"$\text{Point of intersection}:\ \square$",
            "faded_answer": f"({ix} ; {iy})",
            "faded_input_type": "coordinate",
            "faded_options": None,
            "sketch_task": None if is_worked_example else sketch_task,
        }

    if sv == "origin_45_write_eq":
        m: int = params["m"]
        mark_x: int = int(params.get("mark_x", 1))
        mark_y: int = int(params.get("mark_y", m))
        eq_str: str = params["ans_display"]
        diagram = copy.deepcopy(_cached_origin_line_diagram(m, mark_x, mark_y))
        if is_worked_example:
            prompt_sa = (
                "Inspect the straight line passing through the origin $(0\\ ;\\ 0)$ below and "
                "determine its equation in the form $y = mx$."
            )
        else:
            prompt_sa = (
                "Analyse the straight line passing through the origin $(0\\ ;\\ 0)$ on the Cartesian plane below. "
                "Write the exact equation of this line (for example, $y = x$, $y = -x$, or $y = 2x$)."
            )
        steps_sa = [
            "The line passes through the origin $(0\\ ;\\ 0)$, so the $y$-intercept is $c = 0$.",
            "Its equation has the form $y = mx$.",
            f"Use $(0\\ ;\\ 0)$ and the marked point $({mark_x}\\ ;\\ {mark_y})$ to find the gradient:",
            f"$m = \\dfrac{{{mark_y} - 0}}{{{mark_x} - 0}}$",
            f"$m = {m}$",
            f"Therefore, the equation of the line is ${eq_str}$.",
        ]
        return {
            "prompt_sa": prompt_sa,
            "target_list": [eq_str],
            "steps_sa": steps_sa,
            "diagram_spec": diagram,
            "modelled_steps": [
                WorkedExampleStep(
                    step_latex="Since the line passes through $(0\\ ;\\ 0)$, its equation has the form $y = mx$.",
                    explanation_short="Any line through the origin has $y$-intercept $c = 0$.",
                ),
                WorkedExampleStep(
                    step_latex=f"$m = \\dfrac{{{mark_y} - 0}}{{{mark_x} - 0}}$",
                    explanation_short=f"Calculate the gradient $m$ from $(0\\ ;\\ 0)$ to $({mark_x}\\ ;\\ {mark_y})$, then write $y = mx$.",
                ),
            ],
            "faded_prompt": r"$\text{Equation}:\ \square$",
            "faded_answer": eq_str,
            "faded_input_type": "equation",
            "faded_options": None,
        }

    if sv == "origin_45_state_gradient":
        m = params["m"]
        mark_x = int(params.get("mark_x", 1))
        mark_y = int(params.get("mark_y", m))
        diagram = copy.deepcopy(_cached_origin_line_diagram(m, mark_x, mark_y))
        if is_worked_example:
            prompt_sa = (
                "Inspect the straight line through the origin $(0\\ ;\\ 0)$ below and calculate its gradient $m$."
            )
        else:
            prompt_sa = (
                "Analyse the straight line passing through the origin $(0\\ ;\\ 0)$ on the Cartesian plane below. "
                "State its exact gradient $m$."
            )
        steps_sa = [
            f"Read two points on the line: $(0\\ ;\\ 0)$ and the marked point $({mark_x}\\ ;\\ {mark_y})$.",
            f"$m = \\dfrac{{{mark_y} - 0}}{{{mark_x} - 0}}$",
            f"$m = {m}$",
        ]
        return {
            "prompt_sa": prompt_sa,
            "target_list": [str(m)],
            "steps_sa": steps_sa,
            "diagram_spec": diagram,
            "modelled_steps": [
                WorkedExampleStep(
                    step_latex=f"Identify the origin $(0\\ ;\\ 0)$ and the marked point $({mark_x}\\ ;\\ {mark_y})$ on the line.",
                    explanation_short="Use $m = \\dfrac{y_2 - y_1}{x_2 - x_1}$ to find the gradient.",
                ),
                WorkedExampleStep(
                    step_latex=f"$m = \\dfrac{{{mark_y} - 0}}{{{mark_x} - 0}}$",
                    explanation_short="Simplify the fraction to find $m$.",
                ),
            ],
            "faded_prompt": r"$m = \square$",
            "faded_answer": str(m),
            "faded_input_type": "numeric",
            "faded_options": None,
        }

    if sv == "origin_45_point_on_line":
        m = params["m"]
        x_val: int = params["x_val"]
        y_val: int = params["y_val"]
        eq_display: str = params["eq_display"]
        prompt_sa = (
            f"The point $P({x_val}\\ ;\\ k)$ lies on the straight line ${eq_display}$. "
            "Calculate the exact value of $k$."
        )
        steps_sa = [
            f"Substitute $x = {x_val}$ into the given equation:",
            f"$k = {m}({x_val})$",
            f"$k = {y_val}$",
        ]
        return {
            "prompt_sa": prompt_sa,
            "target_list": [str(y_val)],
            "steps_sa": steps_sa,
            "diagram_spec": None,
            "modelled_steps": [
                WorkedExampleStep(
                    step_latex=f"Substitute $x = {x_val}$ into the given equation.",
                    explanation_short="Every point $(x\\ ;\\ y)$ on the line satisfies its equation.",
                ),
                WorkedExampleStep(
                    step_latex=f"$k = {m}({x_val})$",
                    explanation_short="Multiply carefully, watching negative signs.",
                ),
            ],
            "faded_prompt": r"$k = \square$",
            "faded_answer": str(y_val),
            "faded_input_type": "numeric",
            "faded_options": None,
        }

    if sv in {"horiz_write_eq_graph", "vert_write_eq_graph"}:
        orientation: str = params["orientation"]
        val: int = params["val"]
        ans_eq: str = params["ans_display"]
        diagram = copy.deepcopy(_cached_single_special_line_diagram(orientation, val))
        if orientation == "horizontal":
            if is_worked_example:
                prompt_sa = "Inspect the horizontal straight line on the Cartesian plane below and write its equation."
            else:
                prompt_sa = (
                    "Analyse the special straight line on the Cartesian plane below. "
                    "Write its exact equation (for example, $y = 3$ or $x = -2$)."
                )
            steps_sa = [
                "This horizontal line (parallel to the $x$-axis) has a constant $y$-coordinate.",
                f"It cuts the $y$-axis at $(0\\ ;\\ {val})$, so the constant $y$-value is ${val}$.",
                f"Therefore, the equation is ${ans_eq}$.",
            ]
            modelled = [
                WorkedExampleStep(
                    step_latex="Recognise that a horizontal line (parallel to the $x$-axis) has the form $y = c$.",
                    explanation_short="Every point on a horizontal line shares the same $y$-coordinate.",
                ),
                WorkedExampleStep(
                    step_latex=f"Read where the horizontal line crosses the vertical $y$-axis: $(0\\ ;\\ {val})$.",
                    explanation_short="Write the full horizontal line equation in the form $y = c$.",
                ),
            ]
        else:
            if is_worked_example:
                prompt_sa = "Inspect the vertical straight line on the Cartesian plane below and write its equation."
            else:
                prompt_sa = (
                    "Analyse the special straight line on the Cartesian plane below. "
                    "Write its exact equation (for example, $y = 3$ or $x = -2$)."
                )
            steps_sa = [
                "This vertical line (parallel to the $y$-axis) has a constant $x$-coordinate.",
                f"It cuts the $x$-axis at $({val}\\ ;\\ 0)$, so the constant $x$-value is ${val}$.",
                f"Therefore, the equation is ${ans_eq}$.",
            ]
            modelled = [
                WorkedExampleStep(
                    step_latex="Recognise that a vertical line (parallel to the $y$-axis) has the form $x = k$.",
                    explanation_short="Every point on a vertical line shares the same $x$-coordinate.",
                ),
                WorkedExampleStep(
                    step_latex=f"Read where the vertical line crosses the horizontal $x$-axis: $({val}\\ ;\\ 0)$.",
                    explanation_short="Write the full vertical line equation in the form $x = k$.",
                ),
            ]

        return {
            "prompt_sa": prompt_sa,
            "target_list": [ans_eq],
            "steps_sa": steps_sa,
            "diagram_spec": diagram,
            "modelled_steps": modelled,
            "faded_prompt": r"$\text{Equation}:\ \square$",
            "faded_answer": ans_eq,
            "faded_input_type": "equation",
            "faded_options": None,
        }

    if sv == "parallel_axis_write_eq":
        orientation = params["orientation"]
        px: int = params["px"]
        py: int = params["py"]
        ans_eq = params["ans_display"]
        axis_name = "$x$-axis" if orientation == "horizontal" else "$y$-axis"
        prompt_sa = (
            f"Write the exact equation of the straight line that is parallel to the {axis_name} "
            f"and passes through the point $({px}\\ ;\\ {py})$."
        )
        if orientation == "horizontal":
            steps_sa = [
                "A line parallel to the $x$-axis is horizontal, so its equation has the form $y = c$.",
                f"Since it passes through $({px}\\ ;\\ {py})$, every point on the line has $y = {py}$.",
                f"Therefore, the equation is ${ans_eq}$.",
            ]
            modelled = [
                WorkedExampleStep(
                    step_latex="Parallel to the $x$-axis means horizontal ($y = c$).",
                    explanation_short="Every point on a horizontal line shares the same $y$-coordinate.",
                ),
                WorkedExampleStep(
                    step_latex=f"Read the $y$-coordinate from the given point $({px}\\ ;\\ {py})$.",
                    explanation_short="Write the complete equation in the form $y = c$.",
                ),
            ]
        else:
            steps_sa = [
                "A line parallel to the $y$-axis is vertical, so its equation has the form $x = k$.",
                f"Since it passes through $({px}\\ ;\\ {py})$, every point on the line has $x = {px}$.",
                f"Therefore, the equation is ${ans_eq}$.",
            ]
            modelled = [
                WorkedExampleStep(
                    step_latex="Parallel to the $y$-axis means vertical ($x = k$).",
                    explanation_short="Every point on a vertical line shares the same $x$-coordinate.",
                ),
                WorkedExampleStep(
                    step_latex=f"Read the $x$-coordinate from the given point $({px}\\ ;\\ {py})$.",
                    explanation_short="Write the complete equation in the form $x = k$.",
                ),
            ]

        return {
            "prompt_sa": prompt_sa,
            "target_list": [ans_eq],
            "steps_sa": steps_sa,
            "diagram_spec": None,
            "modelled_steps": modelled,
            "faded_prompt": r"$\text{Equation}:\ \square$",
            "faded_answer": ans_eq,
            "faded_input_type": "equation",
            "faded_options": None,
        }

    if sv == "special_line_gradient":
        orientation = params["orientation"]
        val = params["val"]
        ans = params["ans_display"]
        diagram = copy.deepcopy(_cached_single_special_line_diagram(orientation, val))
        if is_worked_example:
            prompt_sa = (
                "Inspect the special straight line on the Cartesian plane below and state its gradient "
                "(0 or undefined)."
            )
        else:
            prompt_sa = (
                "Analyse the special straight line on the Cartesian plane below. "
                "State its exact gradient (write $0$ or `undefined`)."
            )
        faded_options = [
            MultipleChoiceOption(option_id="A", label_sa_latex="$0$"),
            MultipleChoiceOption(option_id="B", label_sa_latex="Undefined"),
            MultipleChoiceOption(option_id="C", label_sa_latex="$1$"),
            MultipleChoiceOption(option_id="D", label_sa_latex="$-1$"),
        ]
        if orientation == "horizontal":
            steps_sa = [
                f"The line is horizontal ($y = {val}$).",
                "Every point has the same $y$-value, so the vertical change is $\\Delta y = 0$.",
                "$m = \\dfrac{0}{\\Delta x}$",
                "$m = 0$",
            ]
            modelled = [
                WorkedExampleStep(
                    step_latex=f"The line $y = {val}$ is completely flat (horizontal).",
                    explanation_short="Every point on a horizontal line shares the same $y$-value.",
                ),
                WorkedExampleStep(
                    step_latex="The vertical change between any two points is $\\Delta y = 0$.",
                    explanation_short="Dividing zero rise by any non-zero run gives the gradient of a horizontal line.",
                ),
            ]
            faded_answer = "A"
        else:
            steps_sa = [
                f"The line is vertical ($x = {val}$).",
                "Every point has the same $x$-value, so the horizontal change is $\\Delta x = 0$.",
                "Because division by $0$ is not possible, the gradient is undefined.",
            ]
            modelled = [
                WorkedExampleStep(
                    step_latex=f"The line $x = {val}$ is completely upright (vertical).",
                    explanation_short="Every point on a vertical line shares the same $x$-value.",
                ),
                WorkedExampleStep(
                    step_latex="The horizontal run between any two points is $\\Delta x = 0$.",
                    explanation_short="Because the gradient formula divides by $\\Delta x = 0$, determine the gradient.",
                ),
            ]
            faded_answer = "B"

        return {
            "prompt_sa": prompt_sa,
            "target_list": [ans],
            "steps_sa": steps_sa,
            "diagram_spec": diagram,
            "modelled_steps": modelled,
            "faded_prompt": r"$\text{Gradient}:\ \square$",
            "faded_answer": faded_answer,
            "faded_input_type": "mcq",
            "faded_options": faded_options,
        }

    if sv == "mixed_special_write_eq":
        t_letter: str = params["target_letter"]
        t_kind: str = params["target_kind"]
        t_val: int = params["target_val"]
        t_eq: str = params["target_eq"]
        diagram = copy.deepcopy(_cached_mixed_special_lines_diagram(params["lines_key"]))
        if is_worked_example:
            prompt_sa = (
                f"Inspect the three labelled special lines ($A$, $B$, and $C$) below and determine the exact equation of Line ${t_letter}$."
            )
        else:
            prompt_sa = (
                f"Analyse the three labelled special lines ($A$, $B$, and $C$) on the Cartesian plane below. "
                f"Write the exact equation of Line ${t_letter}$."
            )
        if t_kind == "origin":
            steps_sa = [
                f"Line ${t_letter}$ passes through the origin $(0\\ ;\\ 0)$ and the grid point $(1\\ ;\\ {t_val})$.",
                f"Its gradient is $m = {t_val}$.",
                f"Therefore, its equation is ${t_eq}$.",
            ]
            modelled = [
                WorkedExampleStep(
                    step_latex=f"Line ${t_letter}$ passes through $(0\\ ;\\ 0)$ and $(1\\ ;\\ {t_val})$.",
                    explanation_short="A line through the origin has the form $y = mx$.",
                    active_highlight_ids=[f"line_{t_letter.lower()}"],
                ),
                WorkedExampleStep(
                    step_latex=f"$m = \\dfrac{{{t_val} - 0}}{{1 - 0}}$",
                    explanation_short="Calculate $m$ and write the complete equation $y = mx$.",
                    active_highlight_ids=[f"line_{t_letter.lower()}"],
                ),
            ]
        elif t_kind == "horizontal":
            steps_sa = [
                f"Line ${t_letter}$ is horizontal and cuts the $y$-axis at $(0\\ ;\\ {t_val})$.",
                f"Therefore, its equation is ${t_eq}$.",
            ]
            modelled = [
                WorkedExampleStep(
                    step_latex=f"Line ${t_letter}$ is horizontal, so its equation has the form $y = c$.",
                    explanation_short="Every point on a horizontal line shares the same $y$-value.",
                    active_highlight_ids=[f"line_{t_letter.lower()}"],
                ),
                WorkedExampleStep(
                    step_latex=f"Line ${t_letter}$ cuts the vertical $y$-axis at $(0\\ ;\\ {t_val})$.",
                    explanation_short="Write the complete equation in the form $y = c$.",
                    active_highlight_ids=[f"line_{t_letter.lower()}"],
                ),
            ]
        else:
            steps_sa = [
                f"Line ${t_letter}$ is vertical and cuts the $x$-axis at $({t_val}\\ ;\\ 0)$.",
                f"Therefore, its equation is ${t_eq}$.",
            ]
            modelled = [
                WorkedExampleStep(
                    step_latex=f"Line ${t_letter}$ is vertical, so its equation has the form $x = k$.",
                    explanation_short="Every point on a vertical line shares the same $x$-value.",
                    active_highlight_ids=[f"line_{t_letter.lower()}"],
                ),
                WorkedExampleStep(
                    step_latex=f"Line ${t_letter}$ cuts the horizontal $x$-axis at $({t_val}\\ ;\\ 0)$.",
                    explanation_short="Write the complete equation in the form $x = k$.",
                    active_highlight_ids=[f"line_{t_letter.lower()}"],
                ),
            ]

        return {
            "prompt_sa": prompt_sa,
            "target_list": [t_eq],
            "steps_sa": steps_sa,
            "diagram_spec": diagram,
            "modelled_steps": modelled,
            "faded_prompt": r"$\text{Equation}:\ \square$",
            "faded_answer": t_eq,
            "faded_input_type": "equation",
            "faded_options": None,
        }

    if sv == "mixed_special_match_mcq":
        t_letter = params["target_letter"]
        t_kind = params["target_kind"]
        t_val = params["target_val"]
        t_eq = params["target_eq"]
        diagram = copy.deepcopy(_cached_mixed_special_lines_diagram(params["lines_key"]))
        if is_worked_example:
            prompt_sa = (
                f"Inspect the three labelled special lines ($A$, $B$, and $C$) below and identify which line represents ${t_eq}$."
            )
        else:
            prompt_sa = (
                f"Analyse the three labelled special lines ($A$, $B$, and $C$) on the Cartesian plane below. "
                f"Which labelled line matches the equation ${t_eq}$?"
            )
        if t_kind == "origin":
            desc = f"passes through $(0\\ ;\\ 0)$ and $(1\\ ;\\ {t_val})$"
            step2 = f"Its gradient is $m = {t_val}$, rising if positive and falling if negative."
        elif t_kind == "horizontal":
            desc = f"is horizontal and crosses the $y$-axis at $(0\\ ;\\ {t_val})$"
            step2 = f"Look for the flat horizontal line cutting the $y$-axis at $(0\\ ;\\ {t_val})$."
        else:
            desc = f"is vertical and crosses the $x$-axis at $({t_val}\\ ;\\ 0)$"
            step2 = f"Look for the upright vertical line cutting the $x$-axis at $({t_val}\\ ;\\ 0)$."

        steps_sa = [
            f"The equation ${t_eq}$ {desc}.",
            f"Matching this property to the Cartesian plane gives Line ${t_letter}$.",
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
            "diagram_spec": diagram,
            "modelled_steps": [
                WorkedExampleStep(
                    step_latex=f"The equation ${t_eq}$ {desc}.",
                    explanation_short="Identify the special-line family first (origin diagonal, horizontal, or vertical).",
                ),
                WorkedExampleStep(
                    step_latex=step2,
                    explanation_short="Match this position and direction to one of the labelled lines on the grid.",
                ),
            ],
            "faded_prompt": r"$\text{Matching line}:\ \square$",
            "faded_answer": t_letter,
            "faded_input_type": "mcq",
            "faded_options": faded_options,
        }

    # KP 4: Points of Intersection
    ix: int = params["target_x"]
    iy: int = params["target_y"]
    coord_latex = _sa_coord_latex(ix, iy)
    coord_plain = f"({ix} ; {iy})"

    if sv == "intersect_horiz_and_vert":
        k: int = params["k"]
        c: int = params["c"]
        diagram = copy.deepcopy(_cached_intersection_diagram("hv", k, 0, 0, c, ix, iy))
        if is_worked_example:
            prompt_sa = (
                f"Inspect the intersecting lines $x = {k}$ and $y = {c}$ below and state their point of intersection in $(x\\ ;\\ y)$ form."
            )
        else:
            prompt_sa = (
                f"Analyse the vertical line $x = {k}$ and the horizontal line $y = {c}$ on the Cartesian plane below. "
                "Write their exact point of intersection in South African $(x\\ ;\\ y)$ form."
            )
        steps_sa = [
            f"Every point on the vertical line has $x = {k}$.",
            f"Every point on the horizontal line has $y = {c}$.",
            f"Therefore, the point of intersection is ${coord_latex}$.",
        ]
        return {
            "prompt_sa": prompt_sa,
            "target_list": [str(ix), str(iy)],
            "steps_sa": steps_sa,
            "diagram_spec": diagram,
            "modelled_steps": [
                WorkedExampleStep(
                    step_latex=f"Every point on the vertical line has $x = {k}$.",
                    explanation_short="Write the horizontal $x$-coordinate first.",
                    active_highlight_ids=["pt_inter"],
                ),
                WorkedExampleStep(
                    step_latex=f"Every point on the horizontal line has $y = {c}$.",
                    explanation_short="Combine the $x$- and $y$-coordinates into South African $(x\\ ;\\ y)$ form.",
                    active_highlight_ids=["pt_inter"],
                ),
            ],
            "faded_prompt": r"$\text{Point of intersection}:\ \square$",
            "faded_answer": coord_plain,
            "faded_input_type": "coordinate",
            "faded_options": None,
        }

    # Slanted / Diagonal intersection (intersect_diag_and_slanted, intersect_two_slanted, intersect_x_equal)
    m1, c1, m2, c2 = params["m1"], params["c1"], params["m2"], params["c2"]
    eq1 = _format_std_eq(m1, c1)
    eq2 = _format_std_eq(m2, c2)
    rhs1 = eq1.split("=", 1)[1].strip()
    rhs2 = eq2.split("=", 1)[1].strip()
    diagram = copy.deepcopy(_cached_intersection_diagram("slanted", m1, c1, m2, c2, ix, iy))
    dm = m1 - m2
    dc = c2 - c1

    if sv == "intersect_x_equal":
        if is_worked_example:
            prompt_sa = (
                f"Inspect the intersecting straight lines Line $f$ (${eq1}$) and Line $g$ (${eq2}$) below "
                "and find the $x$-coordinate of their point of intersection."
            )
        else:
            prompt_sa = (
                f"Analyse the two intersecting straight lines, Line $f$ (${eq1}$) and Line $g$ (${eq2}$), "
                "on the Cartesian plane below. Determine the exact $x$-coordinate where the two lines intersect."
            )
        steps_sa = [
            f"Locate where Line $f$ and Line $g$ cross on the Cartesian plane: ${coord_latex}$.",
            "Verify algebraically by setting the two $y$-expressions equal:",
            f"${rhs1} = {rhs2}$",
            f"${dm}x = {dc}$",
            f"$x = {ix}$",
        ]
        if dm == 1:
            step1_latex = "At the point of intersection, both lines share the exact same $y$-value."
            step2_latex = f"${rhs1} = {rhs2}$"
        else:
            step1_latex = f"${rhs1} = {rhs2}$"
            step2_latex = f"$-x = {dc}$" if dm == -1 else f"${dm}x = {dc}$"
        return {
            "prompt_sa": prompt_sa,
            "target_list": [str(ix)],
            "steps_sa": steps_sa,
            "diagram_spec": diagram,
            "modelled_steps": [
                WorkedExampleStep(
                    step_latex=step1_latex,
                    explanation_short="Set the two $y$-expressions equal because both lines meet at the same point.",
                    active_highlight_ids=["pt_inter"],
                ),
                WorkedExampleStep(
                    step_latex=step2_latex,
                    explanation_short="Collect $x$-terms on one side and constants on the other, then solve for $x$.",
                    active_highlight_ids=["pt_inter"],
                ),
            ],
            "faded_prompt": r"$x = \square$",
            "faded_answer": str(ix),
            "faded_input_type": "numeric",
            "faded_options": None,
        }

    # intersect_diag_and_slanted or intersect_two_slanted
    if is_worked_example:
        prompt_sa = (
            f"Inspect the two intersecting lines ${eq1}$ and ${eq2}$ below and determine their point of intersection in $(x\\ ;\\ y)$ form."
        )
    else:
        prompt_sa = (
            f"Analyse the two intersecting straight lines ${eq1}$ and ${eq2}$ on the Cartesian plane below. "
            "Determine their exact point of intersection in South African $(x\\ ;\\ y)$ form."
        )
    c1_op = f" + {c1}" if c1 > 0 else (f" - {abs(c1)}" if c1 < 0 else "")
    steps_sa = [
        f"Locate where the two straight lines cross on the Cartesian plane: ${coord_latex}$.",
        "Verify algebraically by setting the two $y$-expressions equal:",
        f"${rhs1} = {rhs2}$",
        f"${dm}x = {dc}$",
        f"$x = {ix}$",
        f"Substitute $x = {ix}$ into the first equation:",
        f"$y = {m1}({ix}){c1_op}$",
        f"$y = {iy}$",
        f"Therefore, the point of intersection is ${coord_latex}$.",
    ]
    return {
        "prompt_sa": prompt_sa,
        "target_list": [str(ix), str(iy)],
        "steps_sa": steps_sa,
        "diagram_spec": diagram,
        "modelled_steps": [
            WorkedExampleStep(
                step_latex=f"${rhs1} = {rhs2}$",
                explanation_short="Set the two $y$-expressions equal to find the $x$-coordinate of the intersection.",
                active_highlight_ids=["pt_inter"],
            ),
            WorkedExampleStep(
                step_latex=f"$x = {ix}$",
                explanation_short="Substitute this $x$-value into either equation to find $y$, then write the point $(x\\ ;\\ y)$.",
                active_highlight_ids=["pt_inter"],
            ),
        ],
        "faded_prompt": r"$\text{Point of intersection}:\ \square$",
        "faded_answer": coord_plain,
        "faded_input_type": "coordinate",
        "faded_options": None,
    }


def _build_worked_example(
    kp_level: int,
    we_rendered: dict[str, Any],
) -> InteractiveWorkedExample:
    return InteractiveWorkedExample(
        rule_summary_sa_latex=_RULE_SUMMARY_BY_KP[kp_level],
        example_prompt_sa_latex=we_rendered["prompt_sa"],
        modelled_steps=we_rendered["modelled_steps"],
        faded_step_prompt_latex=we_rendered["faded_prompt"],
        faded_step_canonical_answer=we_rendered["faded_answer"],
        faded_step_input_type=we_rendered.get("faded_input_type"),
        faded_step_options=we_rendered.get("faded_options"),
        diagram_spec=we_rendered["diagram_spec"],
    )


def _build_distractors_and_misconceptions(
    task_id: str,
    params: dict[str, Any],
    rng: random.Random,
) -> tuple[list[MultipleChoiceOption], str, dict[str, str], list[SocraticStepServerOnly]]:
    sv = params["sub_variant"]
    misconceptions: dict[str, str] = {}

    if task_id == "pfa_sketch_special_lines":
        if sv == "sketch_proportional_line":
            x_fix, y_fix = int(params["x_fix"]), int(params["y_fix"])
            correct_lbl = _sa_coord_latex(x_fix, y_fix)
            distractors = [
                _sa_coord_latex(y_fix, x_fix),
                _sa_coord_latex(x_fix, -y_fix),
                _sa_coord_latex(x_fix, y_fix + 1),
                _sa_coord_latex(0, 0),
                _sa_coord_latex(-x_fix, y_fix),
            ]
            mc_options, correct_opt = build_mc_options(correct_lbl, distractors, rng, wrap_math=True)
            misconceptions["(0 ; 0)"] = (
                "The origin $(0\\ ;\\ 0)$ is already known — calculate the non-origin check point at the stated $x$-value."
            )
            misconceptions[f"({x_fix} ; {-y_fix})"] = (
                "Check the sign of $y$ when multiplying the gradient by $x$."
            )
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=(
                        "Substitute the stated $x$-value into the proportional equation $y = mx$."
                    ),
                    expected_sub_answer_exprs=[f"({x_fix} ; {y_fix})"],
                    expected_arity=1,
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=(
                        "Write the check point with the horizontal $x$-value first and vertical $y$-value second in $(x\\ ;\\ y)$ form."
                    ),
                    expected_sub_answer_exprs=[f"({x_fix} ; {y_fix})"],
                    expected_arity=1,
                ),
            ]
            return mc_options, correct_opt, misconceptions, socratic_steps

        if sv == "sketch_horiz_vert_line":
            p1x, p1y = int(params["p1x"]), int(params["p1y"])
            p2x, p2y = int(params["p2x"]), int(params["p2y"])
            correct_lbl = f"{_sa_coord_latex(p1x, p1y)}\\text{{ and }}{_sa_coord_latex(p2x, p2y)}"
            distractors = [
                f"{_sa_coord_latex(p1y, p1x)}\\text{{ and }}{_sa_coord_latex(p2y, p2x)}",
                f"{_sa_coord_latex(p1x, p1y)}\\text{{ and }}{_sa_coord_latex(p1x, p1y)}",
                f"{_sa_coord_latex(-p1x, -p1y)}\\text{{ and }}{_sa_coord_latex(-p2x, -p2y)}",
                f"{_sa_coord_latex(p1x + 1, p1y + 1)}\\text{{ and }}{_sa_coord_latex(p2x + 1, p2y + 1)}",
            ]
            mc_options, correct_opt = build_mc_options(correct_lbl, distractors, rng, wrap_math=True)
            misconceptions[f"({p1x} ; {p1y}) | ({p1x} ; {p1y})"] = (
                "Choose two different points on the line so you can place your ruler accurately across both points."
            )
            misconceptions[f"({p1y} ; {p1x}) | ({p2y} ; {p2x})"] = (
                "Check which coordinate stays constant: horizontal $y = c$ keeps $y$ constant, while vertical $x = k$ keeps $x$ constant."
            )
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=(
                        "Identify which coordinate stays constant for the equation ($y$ for horizontal, $x$ for vertical)."
                    ),
                    expected_sub_answer_exprs=[f"({p1x} ; {p1y})", f"({p2x} ; {p2y})"],
                    expected_arity=2,
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=(
                        "Pick two different values inside the grid for the changing coordinate so both points are distinct."
                    ),
                    expected_sub_answer_exprs=[f"({p1x} ; {p1y})", f"({p2x} ; {p2y})"],
                    expected_arity=2,
                ),
            ]
            return mc_options, correct_opt, misconceptions, socratic_steps

        # sketch_two_lines_intersection
        ix, iy = int(params["target_x"]), int(params["target_y"])
        correct_lbl = _sa_coord_latex(ix, iy)
        distractors = [
            _sa_coord_latex(iy, ix),
            _sa_coord_latex(-ix, iy),
            _sa_coord_latex(ix, -iy),
            _sa_coord_latex(ix + 1, iy),
            _sa_coord_latex(ix, iy + 1),
        ]
        mc_options, correct_opt = build_mc_options(correct_lbl, distractors, rng, wrap_math=True)
        misconceptions[f"({iy} ; {ix})"] = (
            "Check coordinate order: write the horizontal $x$-value first and vertical $y$-value second in $(x\\ ;\\ y)$ form."
        )
        misconceptions[f"({ix} ; {-iy})"] = (
            "Check your substitution back into both Line $f$ and Line $g$ to confirm the sign of $y$."
        )
        socratic_steps = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex=(
                    "At the point of intersection, both lines share the same $y$-value. Set the two right-hand sides equal to solve for $x$."
                ),
                expected_sub_answer_exprs=[f"({ix} ; {iy})"],
                expected_arity=1,
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex=(
                    "Substitute your $x$-value into either equation to calculate $y$, then write the point as $(x\\ ;\\ y)$."
                ),
                expected_sub_answer_exprs=[f"({ix} ; {iy})"],
                expected_arity=1,
            ),
        ]
        return mc_options, correct_opt, misconceptions, socratic_steps

    if sv == "mixed_special_match_mcq":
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
                    "Check the family of the equation: $y = mx$ passes through $(0\\ ;\\ 0)$, $y = c$ is horizontal, and $x = k$ is vertical."
                )
        socratic_steps = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex="First classify the equation: is it a diagonal line through the origin ($y = mx$), a horizontal line ($y = c$), or a vertical line ($x = k$)?",
                expected_sub_answer_exprs=[t_letter],
                expected_arity=1,
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex="Now check where the line crosses the axis or whether it rises/falls through the origin to identify its letter.",
                expected_sub_answer_exprs=[t_letter],
                expected_arity=1,
            ),
        ]
        return mc_options, t_letter, misconceptions, socratic_steps

    if task_id == "pfa_intersection_point":
        ix: int = params["target_x"]
        iy: int = params["target_y"]
        correct_lbl = _sa_coord_latex(ix, iy)
        distractor_pairs = [
            (iy, ix),
            (-ix, iy),
            (ix, -iy),
            (ix + 1, iy),
            (ix, iy + 1),
            (ix - 1, iy),
            (ix, iy - 1),
        ]
        mc_options, correct_opt = build_mc_options(
            correct_lbl,
            [_sa_coord_latex(px, py) for px, py in distractor_pairs],
            rng,
            wrap_math=True,
        )
        if ix != iy:
            swap_msg = (
                "Check the order of your coordinates: always write the horizontal $x$-value first "
                "and the vertical $y$-value second in South African $(x\\ ;\\ y)$ form."
            )
            misconceptions[f"{iy};{ix}"] = swap_msg
            misconceptions[f"({iy} ; {ix})"] = swap_msg
        if iy != 0:
            misconceptions[f"{ix};{-iy}"] = "Check the sign of the vertical $y$-coordinate where the lines cross."
        socratic_steps = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex="Locate the exact grid point where the two straight lines cross on the Cartesian plane.",
                expected_sub_answer_exprs=[str(ix), str(iy)],
                expected_arity=2,
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex="Read the horizontal $x$-coordinate first and the vertical $y$-coordinate second, then verify in both equations.",
                expected_sub_answer_exprs=[str(ix), str(iy)],
                expected_arity=2,
            ),
        ]
        return mc_options, correct_opt, misconceptions, socratic_steps

    if sv == "special_line_gradient":
        ans: str = params["ans_display"]
        val: int = params["val"]
        mc_options, correct_opt = build_mc_options(
            ans if ans == "0" else r"\text{undefined}",
            [
                r"\text{undefined}" if ans == "0" else "0",
                str(val),
                str(-val),
                "1",
                "-1",
            ],
            rng,
            wrap_math=True,
        )
        if ans == "0":
            misconceptions["undefined"] = (
                "A horizontal line is completely flat ($\\Delta y = 0$), so its gradient is $0$ — not undefined."
            )
            misconceptions[str(val)] = (
                "The value on the $y$-axis is the $y$-intercept $c$, not the gradient of a horizontal line."
            )
            hint1 = "Check whether the line is horizontal (flat) or vertical (straight up and down)."
            hint2 = "A flat horizontal line has zero rise ($\\Delta y = 0$), so what is its gradient?"
        else:
            misconceptions["0"] = (
                "A vertical line has zero horizontal run ($\\Delta x = 0$), and division by $0$ is undefined — not $0$."
            )
            misconceptions[str(val)] = (
                "The value on the $x$-axis is the constant $x$-intercept $k$, not the gradient of a vertical line."
            )
            hint1 = "Check whether the line is horizontal (flat) or vertical (straight up and down)."
            hint2 = "For a vertical line, $\\Delta x = 0$. What happens when you divide by $0$ in $m = \\dfrac{\\Delta y}{\\Delta x}$?"
        socratic_steps = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex=hint1,
                expected_sub_answer_exprs=[ans],
                expected_arity=1,
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex=hint2,
                expected_sub_answer_exprs=[ans],
                expected_arity=1,
            ),
        ]
        return mc_options, correct_opt, misconceptions, socratic_steps

    if sv in {
        "origin_45_write_eq",
        "horiz_write_eq_graph",
        "vert_write_eq_graph",
        "parallel_axis_write_eq",
        "mixed_special_write_eq",
    }:
        ans_eq: str = params["ans_display"]
        if sv == "origin_45_write_eq":
            m: int = params["m"]
            distractors = [
                _format_origin_eq(-m),
                f"y = x + {m}" if m > 0 else f"y = x - {abs(m)}",
                f"y = {m}",
                f"x = {m}",
                _format_origin_eq(2 if m == 1 else 1),
            ]
            misconceptions[_format_origin_eq(-m)] = (
                "Check the direction of the line from left to right: rising is positive $m$, falling is negative $m$."
            )
            misconceptions[f"y = {m}"] = (
                "This line passes through the origin $(0\\ ;\\ 0)$ and slopes diagonally, so its equation must include $x$ ($y = mx$)."
            )
            hint1 = "Since the line passes through the origin $(0\\ ;\\ 0)$, its equation has the form $y = mx$."
            hint2 = "Find the gradient $m$ using the marked grid point $(x\\ ;\\ y)$ and write the full equation starting with $y =$."
        elif sv in {"horiz_write_eq_graph", "vert_write_eq_graph", "parallel_axis_write_eq"}:
            val = params["val"]
            if params["orientation"] == "horizontal":
                distractors = [f"x = {val}", f"y = {-val}", f"y = {val}x", f"y = x + {val}" if val > 0 else f"y = x - {abs(val)}"]
                misconceptions[f"x = {val}"] = (
                    "Careful: a horizontal line is parallel to the $x$-axis, so its $y$-coordinate stays constant ($y = c$, not $x = c$)."
                )
                misconceptions[f"y = {-val}"] = "Check the sign of the $y$-coordinate carefully."
                hint1 = "A horizontal line (parallel to the $x$-axis) has the same $y$-value at every point."
                hint2 = "Write the full equation in the form $y = c$."
            else:
                distractors = [f"y = {val}", f"x = {-val}", f"y = {val}x", f"y = x + {val}" if val > 0 else f"y = x - {abs(val)}"]
                misconceptions[f"y = {val}"] = (
                    "Careful: a vertical line is parallel to the $y$-axis, so its $x$-coordinate stays constant ($x = k$, not $y = k$)."
                )
                misconceptions[f"x = {-val}"] = "Check the sign of the $x$-coordinate carefully."
                hint1 = "A vertical line (parallel to the $y$-axis) has the same $x$-value at every point."
                hint2 = "Write the full equation in the form $x = k$."
        else:  # mixed_special_write_eq
            t_kind: str = params["target_kind"]
            t_val: int = params["target_val"]
            if t_kind == "origin":
                distractors = [_format_origin_eq(-t_val), f"y = {t_val}", f"x = {t_val}", "y = x + 1"]
                misconceptions[_format_origin_eq(-t_val)] = "Check whether the diagonal line rises or falls from left to right."
            elif t_kind == "horizontal":
                distractors = [f"x = {t_val}", f"y = {-t_val}", f"y = {t_val}x", "y = x"]
                misconceptions[f"x = {t_val}"] = "A horizontal line has constant $y$-coordinate ($y = c$), not $x = c$."
            else:
                distractors = [f"y = {t_val}", f"x = {-t_val}", f"y = {t_val}x", "y = -x"]
                misconceptions[f"y = {t_val}"] = "A vertical line has constant $x$-coordinate ($x = k$), not $y = k$."
            hint1 = f"First identify whether Line ${params['target_letter']}$ is diagonal through the origin, horizontal, or vertical."
            hint2 = "Then read its gradient or constant intercept and write the full equation ($y = mx$, $y = c$, or $x = k$)."

        mc_options, correct_opt = build_mc_options(ans_eq, distractors, rng, wrap_math=True)
        socratic_steps = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex=hint1,
                expected_sub_answer_exprs=[ans_eq],
                expected_arity=1,
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex=hint2,
                expected_sub_answer_exprs=[ans_eq],
                expected_arity=1,
            ),
        ]
        return mc_options, correct_opt, misconceptions, socratic_steps

    # Single integer answer: origin_45_state_gradient, origin_45_point_on_line, intersect_x_equal
    ans_val = int(params["target_x"] if sv == "intersect_x_equal" else params["ans_display"])
    ans_str = str(ans_val)
    distractor_ints = [-ans_val, ans_val + 1, ans_val - 1, ans_val + 2, 0]
    mc_options, correct_opt = build_mc_options(
        ans_str,
        [str(v) for v in distractor_ints],
        rng,
        wrap_math=True,
    )
    if ans_val != 0:
        misconceptions[str(-ans_val)] = "Check your sign carefully when multiplying or moving terms across the equals sign."
    if sv == "origin_45_state_gradient":
        hint1 = "Use the origin $(0\\ ;\\ 0)$ and the marked grid point $(x\\ ;\\ y)$ in $m = \\dfrac{y_2 - y_1}{x_2 - x_1}$."
        hint2 = "Remember: rising left-to-right is positive; falling left-to-right is negative."
    elif sv == "origin_45_point_on_line":
        hint1 = f"Substitute the given $x$-coordinate into ${params['eq_display']}$."
        hint2 = "Multiply carefully, keeping track of negative signs."
    else:  # intersect_x_equal
        hint1 = "Locate where the two straight lines cross on the Cartesian plane and read the horizontal $x$-value."
        hint2 = "You can also verify algebraically by setting the two $y$-expressions equal and solving for $x$."
    socratic_steps = [
        SocraticStepServerOnly(
            step_index=0,
            hint_sa_latex=hint1,
            expected_sub_answer_exprs=[ans_str],
            expected_arity=1,
        ),
        SocraticStepServerOnly(
            step_index=1,
            hint_sa_latex=hint2,
            expected_sub_answer_exprs=[ans_str],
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
class SpecialLinesAndIntersectionsGenerator(QuestionGenerator):
    """Atomic micro-generator for gr9_pfa_017: Special Lines and Points of Intersection."""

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
            tx_i = int(params["target_x"])
            ty_i = int(params["target_y"])
            for cand_k in (f"{tx_i + 1};{ty_i}", f"{tx_i};{ty_i + 1}", f"{tx_i - 1};{ty_i}"):
                if len(misconceptions) >= 2:
                    break
                if cand_k not in misconceptions:
                    misconceptions[cand_k] = (
                        "Check both the horizontal $x$-value (first) and vertical $y$-value (second) carefully."
                    )
        elif sub_variant == "mixed_special_write_eq":
            for alt_eq in ("y = x", "y = -x", "y = 0", "x = 0", "y = 1", "x = 1"):
                if len(misconceptions) >= 2:
                    break
                if alt_eq not in rendered["target_list"] and alt_eq not in misconceptions:
                    misconceptions[alt_eq] = (
                        "Check whether the line is diagonal through $(0\\ ;\\ 0)$, horizontal ($y = c$), or vertical ($x = k$)."
                    )
        elif sub_variant != "mixed_special_match_mcq":
            for alt_key in ("0", "1", "-1", "2", "-2"):
                if len(misconceptions) >= 2:
                    break
                if alt_key not in rendered["target_list"] and alt_key not in misconceptions:
                    misconceptions[alt_key] = (
                        "Double-check your sign and arithmetic step by step with one equals sign per line."
                    )

        seed_params_safe: dict[str, Any] = {
            "ans_float": params.get("ans_float"),
            "target_x": float(params["target_x"]) if params.get("target_x") is not None else None,
            "target_y": float(params["target_y"]) if params.get("target_y") is not None else None,
        }
        for k, v in params.items():
            if k in seed_params_safe:
                continue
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
