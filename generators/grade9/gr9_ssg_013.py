"""Standalone micro-generator for gr9_ssg_013: Enlargements and Reductions on the Cartesian Plane.

Wave 9 Transformation Geometry node using the Phase 0 deterministic Cartesian Plane Renderer
(``kind: "cartesian"`` v1.0 with polygons, dashed rays from the origin, "cross" origin markers,
and prime vertex labels) and the Phase 0 symbolic transformation mapping-rule grader across
a 4-KP Grade 9 CAPS mastery progression:
  - KP 1 (Foundational): Enlargements from the origin O(0 ; 0) by integer scale factor k > 1
    using (x ; y) -> (kx ; ky) for points and polygon vertices.
  - KP 2 (Standard): Reductions from the origin O(0 ; 0) using (x ; y) -> (x/k ; y/k)
    (dividing by 2, 3, 4, or 5) producing clean integer or South African decimal-comma coordinates.
  - KP 3 (Extended): Identifying enlargement vs reduction, determining scale factor k from object
    and image coordinates, and writing the symbolic coordinate mapping rule (x ; y) -> (kx ; ky)
    or (x ; y) -> (x/k ; y/k).
  - KP 4 (Synthesis): Linking coordinate scaling on the Cartesian grid to side lengths, perimeter
    (times k or divided by k), and area (times k^2 or divided by k^2) of plotted right-angled
    triangles and rectangles.
"""

from __future__ import annotations

import copy
import random
from collections.abc import Sequence
from decimal import Decimal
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
    make_cartesian_point,
    make_cartesian_polygon,
    make_cartesian_vector,
)
from generators.grade9._cartesian_layout import validate_cartesian_spec
from generators.grade9._common import (
    build_mc_options,
    build_spec_bundle,
    dec,
    make_rng,
)

NODE_ID = "gr9_ssg_013"

# ---------------------------------------------------------------------------
# Import-Time Anti-Spoiler Disjointness Sets (blueprints/gr9_ssg_013/lesson.md)
# ---------------------------------------------------------------------------
_LESSON_FORBIDDEN_POINTS: frozenset[tuple[int, int]] = frozenset(
    {
        (1, 2),
        (3, 2),
        (1, 3),
        (6, 3),
        (9, 3),
        (9, 6),
        (6, 6),
        (12, 6),
        (18, 6),
        (18, 12),
        (12, 12),
        (-5, 3),
        (-15, 9),
        (16, 8),
        (1, 1),
        (5, 1),
        (1, 4),
        (2, 3),
        (3, 1),
        (3, 4),
        (6, 4),
    }
)
_LESSON_FORBIDDEN_RECT_DIMS: frozenset[tuple[int, int]] = frozenset(
    {
        (2, 3),
        (3, 2),
        (3, 4),
        (4, 3),
    }
)
_LESSON_FORBIDDEN_REDUCTION_FACTORS: frozenset[int] = frozenset({6})

_RULE_SUMMARY_BY_KP: dict[int, str] = {
    1: (
        "**Enlargements From the Origin $O(0\\ ;\\ 0)$:**\n"
        "1. An enlargement with integer scale factor $k > 1$ multiplies both coordinates by $k$: $(x\\ ;\\ y) \\to (kx\\ ;\\ ky)$.\n"
        "2. Every image vertex lies $k$ times as far from the origin along the same ray through $O(0\\ ;\\ 0)$.\n"
        "3. Never add $k$ to the coordinates — adding shifts a figure as a translation."
    ),
    2: (
        "**Reductions Through the Origin $O(0\\ ;\\ 0)$:**\n"
        "1. Reducing by factor $d$ (scale factor $\\dfrac{1}{d}$) divides both coordinates by $d$: $(x\\ ;\\ y) \\to \\left(\\dfrac{x}{d}\\ ;\\ \\dfrac{y}{d}\\right)$.\n"
        "2. Keep the signs of $x$ and $y$ unchanged; only the distance from the origin shrinks.\n"
        "3. Write any terminating decimal coordinate with a South African decimal comma (for example, $-1{,}5$)."
    ),
    3: (
        "**Scale Factor $k$ and Symbolic Mapping Rules:**\n"
        "1. Always calculate the scale factor as image divided by pre-image: $k = \\dfrac{x'}{x}$ (confirmed by $\\dfrac{y'}{y}$).\n"
        "2. If $k > 1$, the scaling is an **enlargement**; if $0 < k < 1$, it is a **reduction**.\n"
        "3. Write the general mapping rule in $(x\\ ;\\ y) \\to (kx\\ ;\\ ky)$ or $(x\\ ;\\ y) \\to \\left(\\dfrac{x}{d}\\ ;\\ \\dfrac{y}{d}\\right)$ form."
    ),
    4: (
        "**Linking Coordinate Scaling to Perimeter and Area on the Grid:**\n"
        "1. Read pre-image base and height directly from the plotted Cartesian coordinates.\n"
        "2. Perimeter scales linearly by the scale factor $k$: $\\text{Perimeter}' = k \\times \\text{Perimeter}$.\n"
        "3. Area scales by the square of the scale factor $k^2$: $\\text{Area}' = k^2 \\times \\text{Area}$."
    ),
}

_TIER_SLOTS: dict[int, list[tuple[str, str]]] = {
    1: [
        ("scale_enlarge_point_coord", "enlarge_point_k"),
        ("scale_enlarge_point_coord", "enlarge_poly_vertex"),
    ],
    2: [
        ("scale_reduce_point_coord", "reduce_int_coord"),
        ("scale_reduce_point_coord", "reduce_decimal_comma_coord"),
        ("scale_reduce_point_coord", "reduce_poly_vertex"),
    ],
    3: [
        ("scale_identify_type_mcq", "identify_diagram_scale"),
        ("scale_find_factor_and_rule", "find_rule_from_coords"),
    ],
    4: [
        ("scale_grid_perimeter_or_area", "rect_enlarge_area"),
        ("scale_grid_perimeter_or_area", "rect_enlarge_perimeter"),
        ("scale_grid_perimeter_or_area", "tri_coords_find_k_area"),
        ("scale_grid_perimeter_or_area", "rect_reduce_area_or_perim"),
    ],
}

_POINT_LABELS: tuple[str, ...] = ("A", "B", "C", "D", "K", "L", "M", "P", "Q", "R", "S", "T")


# ---------------------------------------------------------------------------
# Formatting & Pool Selection Helpers
# ---------------------------------------------------------------------------


def _sa_plain(val: int | Decimal) -> str:
    return format_sa_number(val, max_decimals=2)


def _sa_latex(val: int | Decimal) -> str:
    return format_sa_number(val, max_decimals=2).replace(",", "{,}")


def _coord_latex(x: int | Decimal, y: int | Decimal) -> str:
    return f"({_sa_latex(x)}\\ ;\\ {_sa_latex(y)})"


def _axes_cfg(step: int = 2) -> dict[str, Any]:
    return {
        "xLabel": "x",
        "yLabel": "y",
        "originLabel": "0",
        "arrows": True,
        "showGrid": True,
        "showMinorGrid": False,
        "showTickLabels": True,
        "tickLabelHalo": True,
        "xTickStep": step,
        "yTickStep": step,
    }


@lru_cache(maxsize=64)
def _shuffled_indices(length: int, salt: int) -> tuple[int, ...]:
    indices = list(range(length))
    random.Random(f"{NODE_ID}:pool:{salt}").shuffle(indices)
    return tuple(indices)


def _pick_from_pool(pool: Sequence[Any], seed: int | None, rng: random.Random, salt: int) -> Any:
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


def _select_slot(kp_level: int, seed: int | None, rng: random.Random) -> tuple[str, str, int]:
    slots = _TIER_SLOTS[kp_level]
    if seed is None:
        task_id, sv = rng.choice(slots)
        return task_id, sv, rng.randint(1, 9999)
    idx = (seed - 1) % len(slots)
    occ = (seed - 1) // len(slots) + 1
    task_id, sv = slots[idx]
    return task_id, sv, occ


# ---------------------------------------------------------------------------
# Precomputed Disjoint Parameter Pools (Rich Entropy & Zero Collisions)
# ---------------------------------------------------------------------------

# KP 1a: Enlargement points (x, y, k) -> (kx, ky), disjoint from lesson
_KP1_POINT_ENLARGE_POOL: tuple[tuple[int, int, int], ...] = tuple(
    (x, y, k)
    for x in (-4, -3, -2, -1, 1, 2, 3, 4)
    for y in (-4, -3, -2, -1, 1, 2, 3, 4)
    if abs(x) != abs(y) and (x, y) not in _LESSON_FORBIDDEN_POINTS
    for k in (2, 3, 4, 5)
    if max(abs(k * x), abs(k * y)) <= 16
)

# KP 1b: Pre-image triangles for enlargement by k in (2, 3) staying inside [-10, 10]
_KP1_ENLARGE_TRIANGLES: tuple[
    tuple[tuple[tuple[int, int], tuple[int, int], tuple[int, int]], int, int], ...
] = tuple(
    (tri, k, v_idx)
    for tri in (
        ((1, -2), (3, -2), (2, -4)),
        ((-3, 1), (-1, 1), (-2, 3)),
        ((-4, -1), (-1, -1), (-2, -3)),
        ((2, 1), (4, 1), (3, 4)),
        ((-3, 2), (-1, 2), (-2, 4)),
        ((2, -1), (4, -1), (3, -3)),
        ((-4, -2), (-2, -2), (-3, -4)),
        ((1, 5), (3, 5), (2, 2)),
    )
    if all(pt not in _LESSON_FORBIDDEN_POINTS for pt in tri)
    for k in (2, 3)
    if all(max(abs(k * vx), abs(k * vy)) <= 12 for vx, vy in tri)
    for v_idx in (0, 1, 2)
    if abs(tri[v_idx][0]) != abs(tri[v_idx][1])
)

# KP 2a: Reduction integer coordinates (x, y, d) -> (x/d, y/d) exact integers
_KP2_REDUCE_INT_POOL: tuple[tuple[int, int, int], ...] = tuple(
    (d * qx, d * qy, d)
    for d in (2, 3, 4, 5)
    for qx in (-5, -4, -3, -2, -1, 1, 2, 3, 4, 5)
    for qy in (-5, -4, -3, -2, -1, 1, 2, 3, 4, 5)
    if abs(qx) != abs(qy)
    and max(abs(d * qx), abs(d * qy)) <= 20
    and (d * qx, d * qy) not in _LESSON_FORBIDDEN_POINTS
)

# KP 2b: Reduction giving clean terminating SA decimal-comma coordinates (d in {2, 4, 5})
_KP2_REDUCE_DEC_POOL: tuple[tuple[int, int, int], ...] = tuple(
    (x, y, d)
    for d in (2, 4, 5)
    for x in range(-9, 10)
    for y in range(-9, 10)
    if x != 0
    and y != 0
    and abs(x) != abs(y)
    and (x, y) not in _LESSON_FORBIDDEN_POINTS
    and (x % d != 0 or y % d != 0)
    and (Decimal(x) / Decimal(d)) == (Decimal(x) / Decimal(d)).quantize(Decimal("0.01"))
    and (Decimal(y) / Decimal(d)) == (Decimal(y) / Decimal(d)).quantize(Decimal("0.01"))
)

# KP 2c: Reduction polygons (tri, d, v_idx) inside [-10, 10]
_KP2_REDUCE_POLY_POOL: tuple[
    tuple[tuple[tuple[int, int], tuple[int, int], tuple[int, int]], int, int], ...
] = tuple(
    (tri, d, v_idx)
    for tri, d in (
        (((2, -4), (6, -4), (4, -8)), 2),
        (((-6, 2), (-2, 2), (-4, 8)), 2),
        (((-8, -2), (-2, -2), (-4, -6)), 2),
        (((4, 2), (8, 2), (6, 8)), 2),
        (((3, -6), (9, -6), (6, -9)), 3),
        (((-9, 3), (-3, 3), (-6, 9)), 3),
        (((-9, -3), (-3, -3), (-6, -9)), 3),
        (((4, -8), (8, -8), (8, -4)), 4),
    )
    if all(pt not in _LESSON_FORBIDDEN_POINTS for pt in tri)
    for v_idx in (0, 1, 2)
    if abs(tri[v_idx][0]) != abs(tri[v_idx][1])
)

# KP 3a: Identify enlargement vs reduction + scale factor from diagram
# Each entry: (pre_tri, num, den, label_text, domain_bound)
_KP3_IDENTIFY_POOL: tuple[
    tuple[tuple[tuple[int, int], tuple[int, int], tuple[int, int]], int, int, str, int], ...
] = (
    (((1, -2), (3, -2), (2, -3)), 2, 1, "Enlargement with scale factor $2$", 8),
    (((-3, 1), (-1, 1), (-2, 3)), 2, 1, "Enlargement with scale factor $2$", 8),
    (((1, -2), (3, -2), (2, -3)), 3, 1, "Enlargement with scale factor $3$", 10),
    (((-3, -1), (-1, -1), (-2, -3)), 3, 1, "Enlargement with scale factor $3$", 10),
    (((2, 1), (1, -1), (2, -1)), 4, 1, "Enlargement with scale factor $4$", 10),
    (((-2, 1), (-1, 2), (-2, 2)), 4, 1, "Enlargement with scale factor $4$", 10),
    (((2, -4), (6, -4), (4, -8)), 1, 2, r"Reduction with scale factor $\dfrac{1}{2}$", 10),
    (((-6, 2), (-2, 2), (-4, 8)), 1, 2, r"Reduction with scale factor $\dfrac{1}{2}$", 10),
    (((3, -6), (9, -6), (6, -9)), 1, 3, r"Reduction with scale factor $\dfrac{1}{3}$", 10),
    (((-9, 3), (-3, 3), (-6, 9)), 1, 3, r"Reduction with scale factor $\dfrac{1}{3}$", 10),
    (((4, -8), (8, -8), (4, -4)), 1, 4, r"Reduction with scale factor $\dfrac{1}{4}$", 10),
    (((-8, -4), (-4, -4), (-8, -8)), 1, 4, r"Reduction with scale factor $\dfrac{1}{4}$", 10),
)

# KP 3b: Determine scale factor and write symbolic mapping rule (23 distinct rules -> <= 5% max share!)
# Each entry: (px, py, num, den, expr_x, expr_y, k_latex, kind_word)
_KP3_RULE_POOL: list[tuple[int, int, int, int, str, str, str, str]] = []
# 9 integer enlargements k = 2..10
for _k in range(2, 11):
    for _px, _py in ((-3, 2), (2, -1), (-2, -3), (3, -2), (-1, 4), (4, -3)):
        if (_px, _py) in _LESSON_FORBIDDEN_POINTS:
            continue
        _KP3_RULE_POOL.append((_px, _py, _k, 1, f"{_k}x", f"{_k}y", str(_k), "enlargement"))
# 7 unit-fraction reductions d = 2, 3, 4, 5, 6, 8, 10
for _d in (2, 3, 4, 5, 6, 8, 10):
    for _qx, _qy in ((-3, 2), (2, -1), (-2, -3), (3, -1), (-1, 2), (4, -3)):
        _px, _py = _d * _qx, _d * _qy
        if (_px, _py) in _LESSON_FORBIDDEN_POINTS:
            continue
        _KP3_RULE_POOL.append(
            (_px, _py, 1, _d, f"x/{_d}", f"y/{_d}", f"\\dfrac{{1}}{{{_d}}}", "reduction")
        )
# 7 clean rational scalings (num/den with gcd == 1)
for _num, _den in ((3, 2), (5, 2), (2, 3), (3, 4), (2, 5), (3, 5), (4, 5)):
    _kind_w = "enlargement" if _num > _den else "reduction"
    for _qx, _qy in ((-2, 3), (2, -1), (-3, -1), (3, -2), (-1, 4), (4, -1)):
        _px, _py = _den * _qx, _den * _qy
        if (_px, _py) in _LESSON_FORBIDDEN_POINTS:
            continue
        _KP3_RULE_POOL.append(
            (
                _px,
                _py,
                _num,
                _den,
                f"{_num}x/{_den}",
                f"{_num}y/{_den}",
                f"\\dfrac{{{_num}}}{{{_den}}}",
                _kind_w,
            )
        )

# KP 4: Grid coordinate scaling linked to perimeter (x k) and area (x k^2)
# Rectangles: (x0, y0, w, h, k) with (w, h) disjoint from _LESSON_FORBIDDEN_RECT_DIMS
_KP4_RECT_ENLARGE_POOL: tuple[tuple[int, int, int, int, int], ...] = tuple(
    (x0, y0, w, h, k)
    for w, h in (
        (2, 4), (4, 2), (2, 5), (5, 2), (3, 5), (5, 3),
        (4, 5), (5, 4), (2, 6), (6, 2), (3, 6), (4, 6),
        (5, 6), (2, 7), (3, 7), (4, 7), (3, 8), (5, 7),
    )
    if (w, h) not in _LESSON_FORBIDDEN_RECT_DIMS
    for x0, y0 in ((-2, 1), (1, -5), (-5, -4), (2, 1))
    if all(
        pt not in _LESSON_FORBIDDEN_POINTS and pt != (0, 0)
        for pt in ((x0, y0), (x0 + w, y0), (x0 + w, y0 + h), (x0, y0 + h))
    )
    and -8 <= x0 <= 8
    and -8 <= x0 + w <= 8
    and -8 <= y0 <= 8
    and -8 <= y0 + h <= 8
    for k in (2, 3, 4)
)

# KP 4c: Right-angled triangles on grid where learner finds k from A -> A', then computes image area/perimeter
# (x0, y0, base, height, hyp, k, ask_metric)
_KP4_TRI_FIND_K_POOL: tuple[tuple[int, int, int, int, int, int, str], ...] = tuple(
    (x0, y0, b, h, hyp, k, ask_m)
    for b, h, hyp in (
        (6, 8, 10),
        (8, 6, 10),
        (5, 12, 13),
        (12, 5, 13),
        (9, 12, 15),
        (12, 9, 15),
        (8, 15, 17),
        (3, 6, 0),
        (4, 6, 0),
        (5, 6, 0),
        (4, 8, 0),
        (6, 10, 0),
        (7, 8, 0),
        (5, 8, 0),
    )
    if (b, h) not in _LESSON_FORBIDDEN_RECT_DIMS
    for x0, y0 in ((-4, 1), (2, -2), (-3, -4))
    if (x0, y0) not in _LESSON_FORBIDDEN_POINTS
    and (x0 + b, y0) not in _LESSON_FORBIDDEN_POINTS
    and (x0, y0 + h) not in _LESSON_FORBIDDEN_POINTS
    for k in (2, 3, 4)
    for ask_m in (("area", "perimeter") if hyp > 0 else ("area",))
)

# KP 4d: Reduction rectangles on grid -> exact integer image area or image perimeter
# (x0, y0, w, h, d, ask_metric) where d divides w and h
_KP4_RECT_REDUCE_POOL: tuple[tuple[int, int, int, int, int, str], ...] = tuple(
    (x0, y0, d * qw, d * qh, d, ask_m)
    for d in (2, 3, 4)
    for qw, qh in (
        (2, 4), (4, 2), (2, 5), (5, 2), (3, 5), (5, 3),
        (4, 5), (5, 4), (2, 6), (3, 6), (4, 6), (5, 6),
    )
    if (d * qw, d * qh) not in _LESSON_FORBIDDEN_RECT_DIMS
    and max(d * qw, d * qh) <= 20
    for x0, y0 in ((2, -4), (-4, 2))
    if (x0, y0) not in _LESSON_FORBIDDEN_POINTS
    and (x0 + d * qw, y0) not in _LESSON_FORBIDDEN_POINTS
    and (x0 + d * qw, y0 + d * qh) not in _LESSON_FORBIDDEN_POINTS
    and (x0, y0 + d * qh) not in _LESSON_FORBIDDEN_POINTS
    for ask_m in ("area", "perimeter")
)

# Import-Time Anti-Spoiler Disjointness Assertions
assert all((x, y) not in _LESSON_FORBIDDEN_POINTS for x, y, _ in _KP1_POINT_ENLARGE_POOL)
assert all(all(v not in _LESSON_FORBIDDEN_POINTS for v in tri) for tri, _, _ in _KP1_ENLARGE_TRIANGLES)
assert all(
    (x, y) not in _LESSON_FORBIDDEN_POINTS and d not in _LESSON_FORBIDDEN_REDUCTION_FACTORS
    for x, y, d in _KP2_REDUCE_INT_POOL
)
assert all(
    (x, y) not in _LESSON_FORBIDDEN_POINTS and d not in _LESSON_FORBIDDEN_REDUCTION_FACTORS
    for x, y, d in _KP2_REDUCE_DEC_POOL
)
assert all(
    all(v not in _LESSON_FORBIDDEN_POINTS for v in tri)
    and d not in _LESSON_FORBIDDEN_REDUCTION_FACTORS
    for tri, d, _ in _KP2_REDUCE_POLY_POOL
)
assert all(
    all(v not in _LESSON_FORBIDDEN_POINTS for v in tri)
    and den not in _LESSON_FORBIDDEN_REDUCTION_FACTORS
    for tri, _, den, _, _ in _KP3_IDENTIFY_POOL
)
assert all((px, py) not in _LESSON_FORBIDDEN_POINTS for px, py, *_ in _KP3_RULE_POOL)
assert all((w, h) not in _LESSON_FORBIDDEN_RECT_DIMS for _, _, w, h, _ in _KP4_RECT_ENLARGE_POOL)
assert all((b, h) not in _LESSON_FORBIDDEN_RECT_DIMS for _, _, b, h, *_ in _KP4_TRI_FIND_K_POOL)
assert all(
    (w, h) not in _LESSON_FORBIDDEN_RECT_DIMS and d not in _LESSON_FORBIDDEN_REDUCTION_FACTORS
    for _, _, w, h, d, _ in _KP4_RECT_REDUCE_POOL
)


# ---------------------------------------------------------------------------
# Validated Cartesian Diagram Builders (Cached & Zero-Collision)
# ---------------------------------------------------------------------------


@lru_cache(maxsize=512)
def _build_diagram_cached(
    x_min: int,
    x_max: int,
    y_min: int,
    y_max: int,
    grid_step: int,
    tick_step: int,
    polys_tuple: tuple[tuple[str, tuple[tuple[float, float], ...], str, str], ...],
    vecs_tuple: tuple[tuple[str, float, float, float, float, str, str, bool], ...],
    pts_tuple: tuple[tuple[str, float, float, str, bool, str, str], ...],
    alt_text: str,
) -> dict[str, Any]:
    domain = {
        "xMin": x_min,
        "xMax": x_max,
        "yMin": y_min,
        "yMax": y_max,
        "xStep": grid_step,
        "yStep": grid_step,
    }
    axes = _axes_cfg(tick_step)
    polygons = [
        make_cartesian_polygon(
            pid,
            list(verts),
            style=style,  # type: ignore[arg-type]
            color_role=role,  # type: ignore[arg-type]
            fill_opacity=0.14 if style == "solid" else 0.16,
            stroke_width=2.0,
        )
        for pid, verts, style, role in polys_tuple
    ]
    vectors = [
        make_cartesian_vector(
            vid,
            (x1, y1),
            (x2, y2),
            style=style,  # type: ignore[arg-type]
            color_role=role,  # type: ignore[arg-type]
            arrow_end=arrow_end,
            stroke_width=1.5,
        )
        for vid, x1, y1, x2, y2, style, role, arrow_end in vecs_tuple
    ]
    points = [
        make_cartesian_point(
            pid,
            px,
            py,
            label=lbl if lbl else None,
            show_coords=show_c,
            marker=marker,  # type: ignore[arg-type]
            color_role=role,  # type: ignore[arg-type]
        )
        for pid, px, py, lbl, show_c, marker, role in pts_tuple
    ]
    spec = build_cartesian_spec(
        domain=domain,
        axes=axes,
        polygons=polygons,
        vectors=vectors,
        points=points,
        alt_text=alt_text,
    )
    errs = validate_cartesian_spec(spec)
    if errs:
        raise ValueError(f"Invalid Cartesian diagram spec in {NODE_ID}: {errs}")
    return spec


def _pick_domain(max_coord: float) -> tuple[int, int, int]:
    """Return ``(bound, grid_step, tick_step)`` keeping tick spacing spacious and collision-free."""
    if max_coord <= 6:
        return (6, 1, 2)
    if max_coord <= 12:
        return (12, 2, 4)
    if max_coord <= 16:
        return (16, 4, 4)
    return (20, 5, 5)


def _build_diagram(
    *,
    bound: int,
    grid_step: int,
    tick_step: int,
    polygons: list[tuple[str, tuple[tuple[float, float], ...], str, str]] | None = None,
    vectors: list[tuple[str, float, float, float, float, str, str, bool]] | None = None,
    points: list[tuple[str, float, float, str, bool, str, str]] | None = None,
    alt_text: str,
) -> dict[str, Any]:
    return copy.deepcopy(
        _build_diagram_cached(
            -bound,
            bound,
            -bound,
            bound,
            grid_step,
            tick_step,
            tuple(polygons or ()),
            tuple(vectors or ()),
            tuple(points or ()),
            alt_text,
        )
    )


# ---------------------------------------------------------------------------
# Parameter Sampling for KP1 - KP4
# ---------------------------------------------------------------------------


def _sample_params(
    task_id: str,
    sub_variant: str,
    seed: int | None,
    rng: random.Random,
    *,
    occ: int | None = None,
) -> dict[str, Any]:
    pool_seed = occ if (seed is not None and occ is not None) else seed
    eff_s = pool_seed if pool_seed is not None else rng.randint(1, 9999)

    if task_id == "scale_enlarge_point_coord":
        if sub_variant == "enlarge_point_k":
            x, y, k = _pick_from_pool(_KP1_POINT_ENLARGE_POOL, pool_seed, rng, salt=101)
            lbl = _POINT_LABELS[eff_s % len(_POINT_LABELS)]
            tx, ty = k * x, k * y
            return {
                "sub_variant": sub_variant,
                "point_label": lbl,
                "x": x,
                "y": y,
                "k": k,
                "target_x": _sa_plain(tx),
                "target_y": _sa_plain(ty),
                "target_x_num": float(tx),
                "target_y_num": float(ty),
                "trap_x": float(x + k),
                "trap_y": float(y + k),
            }

        tri, k, v_idx = _pick_from_pool(_KP1_ENLARGE_TRIANGLES, pool_seed, rng, salt=113)
        lbls = ("A", "B", "C")
        vx, vy = tri[v_idx]
        tx, ty = k * vx, k * vy
        return {
            "sub_variant": sub_variant,
            "tri": tri,
            "v_idx": v_idx,
            "point_label": lbls[v_idx],
            "x": vx,
            "y": vy,
            "k": k,
            "target_x": _sa_plain(tx),
            "target_y": _sa_plain(ty),
            "target_x_num": float(tx),
            "target_y_num": float(ty),
            "trap_x": float(vx + k),
            "trap_y": float(vy + k),
        }

    if task_id == "scale_reduce_point_coord":
        if sub_variant in ("reduce_int_coord", "reduce_decimal_comma_coord"):
            pool = (
                _KP2_REDUCE_INT_POOL
                if sub_variant == "reduce_int_coord"
                else _KP2_REDUCE_DEC_POOL
            )
            salt = 201 if sub_variant == "reduce_int_coord" else 209
            x, y, d = _pick_from_pool(pool, pool_seed, rng, salt=salt)
            lbl = _POINT_LABELS[eff_s % len(_POINT_LABELS)]
            tx_dec = dec(x) / dec(d)
            ty_dec = dec(y) / dec(d)
            return {
                "sub_variant": sub_variant,
                "point_label": lbl,
                "x": x,
                "y": y,
                "d": d,
                "tx_dec": tx_dec,
                "ty_dec": ty_dec,
                "target_x": _sa_plain(tx_dec),
                "target_y": _sa_plain(ty_dec),
                "target_x_num": float(tx_dec),
                "target_y_num": float(ty_dec),
                "trap_x": float(x - d),
                "trap_y": float(y - d),
            }

        tri, d, v_idx = _pick_from_pool(_KP2_REDUCE_POLY_POOL, pool_seed, rng, salt=223)
        lbls = ("A", "B", "C")
        vx, vy = tri[v_idx]
        tx_dec = dec(vx) / dec(d)
        ty_dec = dec(vy) / dec(d)
        return {
            "sub_variant": sub_variant,
            "tri": tri,
            "v_idx": v_idx,
            "point_label": lbls[v_idx],
            "x": vx,
            "y": vy,
            "d": d,
            "tx_dec": tx_dec,
            "ty_dec": ty_dec,
            "target_x": _sa_plain(tx_dec),
            "target_y": _sa_plain(ty_dec),
            "target_x_num": float(tx_dec),
            "target_y_num": float(ty_dec),
            "trap_x": float(vx - d),
            "trap_y": float(vy - d),
        }

    if task_id == "scale_identify_type_mcq":
        tri, num, den, target_label, bound = _pick_from_pool(
            _KP3_IDENTIFY_POOL, pool_seed, rng, salt=307
        )
        return {
            "sub_variant": f"scale_{num}_{den}",
            "tri": tri,
            "num": num,
            "den": den,
            "bound": bound,
            "target_label": target_label,
        }

    if task_id == "scale_find_factor_and_rule":
        px, py, num, den, expr_x, expr_y, k_latex, kind_word = _pick_from_pool(
            _KP3_RULE_POOL, pool_seed, rng, salt=317
        )
        lbl = _POINT_LABELS[eff_s % len(_POINT_LABELS)]
        ix = (px * num) // den
        iy = (py * num) // den
        return {
            "sub_variant": f"rule_{kind_word}",
            "point_label": lbl,
            "px": px,
            "py": py,
            "ix": ix,
            "iy": iy,
            "num": num,
            "den": den,
            "expr_x": expr_x,
            "expr_y": expr_y,
            "k_latex": k_latex,
            "kind_word": kind_word,
        }

    # KP 4: scale_grid_perimeter_or_area
    if sub_variant in ("rect_enlarge_area", "rect_enlarge_perimeter"):
        salt = 401 if sub_variant == "rect_enlarge_area" else 409
        x0, y0, w, h, k = _pick_from_pool(_KP4_RECT_ENLARGE_POOL, pool_seed, rng, salt=salt)
        if sub_variant == "rect_enlarge_area":
            orig_val = w * h
            ans_val = orig_val * (k * k)
            trap_linear = orig_val * k
        else:
            orig_val = 2 * (w + h)
            ans_val = orig_val * k
            trap_linear = orig_val * (k * k)
        return {
            "sub_variant": sub_variant,
            "x0": x0,
            "y0": y0,
            "w": w,
            "h": h,
            "k": k,
            "orig_val": orig_val,
            "ans_val": ans_val,
            "trap_linear_area": trap_linear,
            "trap_unscaled": orig_val,
        }

    if sub_variant == "tri_coords_find_k_area":
        x0, y0, b, h, hyp, k, ask_m = _pick_from_pool(
            _KP4_TRI_FIND_K_POOL, pool_seed, rng, salt=419
        )
        if ask_m == "area":
            orig_val = (b * h) // 2
            ans_val = orig_val * (k * k)
            trap_linear = orig_val * k
        else:
            orig_val = b + h + hyp
            ans_val = orig_val * k
            trap_linear = orig_val * (k * k)
        return {
            "sub_variant": f"tri_{ask_m}",
            "x0": x0,
            "y0": y0,
            "b": b,
            "h": h,
            "hyp": hyp,
            "k": k,
            "ask_m": ask_m,
            "orig_val": orig_val,
            "ans_val": ans_val,
            "trap_linear_area": trap_linear,
            "trap_unscaled": orig_val,
        }

    # rect_reduce_area_or_perim
    x0, y0, w, h, d, ask_m = _pick_from_pool(_KP4_RECT_REDUCE_POOL, pool_seed, rng, salt=431)
    if ask_m == "area":
        orig_val = w * h
        ans_val = orig_val // (d * d)
        trap_linear = orig_val // d
    else:
        orig_val = 2 * (w + h)
        ans_val = orig_val // d
        trap_linear = orig_val // (d * d) if orig_val % (d * d) == 0 else orig_val * d
    return {
        "sub_variant": f"rect_reduce_{ask_m}",
        "x0": x0,
        "y0": y0,
        "w": w,
        "h": h,
        "d": d,
        "ask_m": ask_m,
        "orig_val": orig_val,
        "ans_val": ans_val,
        "trap_linear_area": trap_linear,
        "trap_unscaled": orig_val,
    }


def _target_key(task_id: str, params: dict[str, Any]) -> tuple[str, ...]:
    if task_id == "scale_identify_type_mcq":
        return (str(params["target_label"]),)
    if task_id == "scale_find_factor_and_rule":
        return (str(params["expr_x"]), str(params["expr_y"]))
    if task_id == "scale_grid_perimeter_or_area":
        return (str(params["ans_val"]),)
    return (str(params["target_x"]), str(params["target_y"]))


# ---------------------------------------------------------------------------
# Problem & Worked-Example Rendering
# ---------------------------------------------------------------------------


def _render_problem(
    task_id: str,
    params: dict[str, Any],
    rng: random.Random,
    *,
    is_worked_example: bool,
) -> dict[str, Any]:
    sv = params["sub_variant"]

    # ---- KP 1: Enlargements from Origin by Integer k > 1 ----
    if task_id == "scale_enlarge_point_coord":
        lbl = params["point_label"]
        x, y, k = int(params["x"]), int(params["y"]), int(params["k"])
        tx, ty = k * x, k * y

        if sv == "enlarge_point_k":
            max_c = max(abs(tx), abs(ty)) if is_worked_example else max(abs(x), abs(y), 4)
            bound, g_step, t_step = _pick_domain(max_c)
            pts: list[tuple[str, float, float, str, bool, str, str]] = [
                ("centre_o", 0, 0, "", False, "cross", "accent"),
                ("pt_pre", x, y, format_sa_coord(x, y, prefix=lbl), True, "filled", "primary"),
            ]
            vecs: list[tuple[str, float, float, float, float, str, str, bool]] = [
                ("ray_pre", 0, 0, tx if is_worked_example else x, ty if is_worked_example else y, "dashed", "muted", False),
            ]
            if is_worked_example:
                pts.append(("pt_img", tx, ty, f"{lbl}'", False, "ring", "secondary"))
            diagram = _build_diagram(
                bound=bound,
                grid_step=g_step,
                tick_step=t_step,
                vectors=vecs,
                points=pts,
                alt_text=f"Point {lbl}({x} ; {y}) with origin centre marker O(0 ; 0) and dashed ray.",
            )
            prompt = (
                f"Point ${lbl}{_coord_latex(x, y)}$ undergoes an enlargement centred at the origin "
                f"with scale factor $k = {k}$. Calculate the image coordinates ${lbl}'$ in South African $(x\\ ;\\ y)$ form."
            )
        else:
            tri: tuple[tuple[int, int], tuple[int, int], tuple[int, int]] = params["tri"]
            v_idx = int(params["v_idx"])
            tri_lbls = ("A", "B", "C")
            img_tri = tuple((k * vx, k * vy) for vx, vy in tri)
            max_c = max(
                max(abs(vx), abs(vy))
                for vx, vy in (img_tri if is_worked_example else tri)
            )
            bound, g_step, t_step = _pick_domain(max_c)
            pts = [("centre_o", 0, 0, "", False, "cross", "accent")]
            vecs = []
            for i in range(3):
                pts.append(
                    (
                        f"pre_{i}",
                        tri[i][0],
                        tri[i][1],
                        format_sa_coord(tri[i][0], tri[i][1], prefix=tri_lbls[i])
                        if i == v_idx
                        else tri_lbls[i],
                        i == v_idx,
                        "filled",
                        "primary",
                    )
                )
            polys: list[tuple[str, tuple[tuple[float, float], ...], str, str]] = [
                ("poly_pre", tuple((float(vx), float(vy)) for vx, vy in tri), "solid", "primary"),
            ]
            if is_worked_example:
                polys.append(("poly_img", tuple((float(vx), float(vy)) for vx, vy in img_tri), "dashed", "secondary"))
                pts.append(("img_v", tx, ty, f"{lbl}'", False, "ring", "secondary"))
                vecs.append(("ray_v", 0, 0, tx, ty, "dashed", "muted", False))
            else:
                vecs.append(("ray_v", 0, 0, x, y, "dashed", "muted", False))
            diagram = _build_diagram(
                bound=bound,
                grid_step=g_step,
                tick_step=t_step,
                polygons=polys,
                vectors=vecs,
                points=pts,
                alt_text=f"Pre-image triangle ABC and origin centre cross O(0 ; 0) for enlargement by scale factor {k}.",
            )
            prompt = (
                f"Triangle $ABC$ undergoes an enlargement centred at the origin with scale factor $k = {k}$ "
                f"to form $\\triangle A'B'C'$. Given vertex ${lbl}{_coord_latex(x, y)}$, write the "
                f"exact image coordinates ${lbl}'$ in South African $(x\\ ;\\ y)$ form."
            )

        x_sub = f"{k}({x})" if x < 0 else f"{k} \\times {x}"
        y_sub = f"{k}({y})" if y < 0 else f"{k} \\times {y}"
        steps = [
            f"Apply $(x\\ ;\\ y) \\to ({k}x\\ ;\\ {k}y)$ to ${lbl}{_coord_latex(x, y)}$.",
            f"$x' = {x_sub}$",
            f"$x' = {tx}$",
            f"$y' = {y_sub}$",
            f"$y' = {ty}$",
            f"Therefore ${lbl}'{_coord_latex(tx, ty)}$.",
        ]
        modelled = [
            WorkedExampleStep(
                step_latex=f"$x' = {x_sub}$",
                explanation_short=f"Multiply the horizontal x-coordinate by scale factor {k}.",
            ),
            WorkedExampleStep(
                step_latex=f"$y' = {y_sub}$",
                explanation_short=f"Multiply the vertical y-coordinate by {k} and pair as (x' ; y').",
            ),
        ]
        distractor_pairs = [
            (x + k, y + k),
            (ty, tx),
            (k * x, y),
            (x, k * y),
            (-tx, -ty),
        ]
        mc_options, correct_opt = build_mc_options(
            _coord_latex(tx, ty),
            [_coord_latex(px, py) for px, py in distractor_pairs],
            rng,
            wrap_math=True,
        )
        misconceptions = {
            f"{x + k};{y + k}": "Enlargement multiplies both coordinates by k — never add k (adding shifts the point as a translation).",
            f"{ty};{tx}": "Do not swap x and y during an enlargement; write the horizontal x-image first.",
            f"{k * x};{y}": "Multiply both coordinates by the scale factor k, not only the x-coordinate.",
        }
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex=f"Apply the enlargement rule $(x\\ ;\\ y) \\to ({k}x\\ ;\\ {k}y)$ by multiplying both coordinates by ${k}$.",
                expected_sub_answer_exprs=[str(tx), str(ty)],
                expected_arity=2,
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex="Check the signs of $x'$ and $y'$ (multiplying by a positive scale factor keeps the quadrant unchanged) and write $(x'\\ ;\\ y')$.",
                expected_sub_answer_exprs=[str(tx), str(ty)],
                expected_arity=2,
            ),
        ]
        return {
            "prompt": prompt,
            "target_list": [str(tx), str(ty)],
            "steps": steps,
            "diagram": diagram,
            "mc_options": mc_options,
            "correct_opt": correct_opt,
            "misconceptions": misconceptions,
            "socratic": socratic,
            "modelled_steps": modelled,
            "faded_prompt": r"$\text{Image coordinates}:\ \square$",
            "faded_canonical": format_sa_coord(tx, ty),
            "faded_input_type": "coordinate",
            "faded_options": None,
        }

    # ---- KP 2: Reductions Through Origin (Integer & SA Decimal Comma) ----
    if task_id == "scale_reduce_point_coord":
        lbl = params["point_label"]
        x, y, d = int(params["x"]), int(params["y"]), int(params["d"])
        tx_dec: Decimal = params["tx_dec"]
        ty_dec: Decimal = params["ty_dec"]
        tx_str, ty_str = params["target_x"], params["target_y"]
        tx_ltx, ty_ltx = _sa_latex(tx_dec), _sa_latex(ty_dec)

        if sv == "reduce_poly_vertex":
            tri = params["tri"]
            v_idx = int(params["v_idx"])
            tri_lbls = ("A", "B", "C")
            img_tri = tuple((vx / d, vy / d) for vx, vy in tri)
            max_c = max(max(abs(vx), abs(vy)) for vx, vy in tri)
            bound, g_step, t_step = _pick_domain(max_c)
            pts = [("centre_o", 0, 0, "", False, "cross", "accent")]
            for i in range(3):
                pts.append(
                    (
                        f"pre_{i}",
                        tri[i][0],
                        tri[i][1],
                        format_sa_coord(tri[i][0], tri[i][1], prefix=tri_lbls[i])
                        if i == v_idx
                        else tri_lbls[i],
                        i == v_idx,
                        "filled",
                        "primary",
                    )
                )
            polys = [("poly_pre", tuple((float(vx), float(vy)) for vx, vy in tri), "solid", "primary")]
            vecs = [("ray_v", 0, 0, float(x), float(y), "dashed", "muted", False)]
            if is_worked_example:
                polys.append(("poly_img", img_tri, "dashed", "secondary"))
                pts.append(("img_v", float(tx_dec), float(ty_dec), f"{lbl}'", False, "ring", "secondary"))
            diagram = _build_diagram(
                bound=bound,
                grid_step=g_step,
                tick_step=t_step,
                polygons=polys,
                vectors=vecs,
                points=pts,
                alt_text=f"Pre-image triangle ABC and origin cross O(0 ; 0) for reduction by factor {d}.",
            )
            prompt = (
                f"Triangle $ABC$ undergoes a reduction centred at the origin with scale factor "
                f"$k = \\dfrac{{1}}{{{d}}}$ (dividing coordinates by ${d}$). Given ${lbl}{_coord_latex(x, y)}$, "
                f"write the image coordinates ${lbl}'$ in South African $(x\\ ;\\ y)$ form."
            )
        else:
            bound, g_step, t_step = _pick_domain(max(abs(x), abs(y), 4))
            pts = [
                ("centre_o", 0, 0, "", False, "cross", "accent"),
                ("pt_pre", float(x), float(y), format_sa_coord(x, y, prefix=lbl), True, "filled", "primary"),
            ]
            vecs = [("ray_pre", 0, 0, float(x), float(y), "dashed", "muted", False)]
            if is_worked_example:
                pts.append(("pt_img", float(tx_dec), float(ty_dec), f"{lbl}'", False, "ring", "secondary"))
            diagram = _build_diagram(
                bound=bound,
                grid_step=g_step,
                tick_step=t_step,
                vectors=vecs,
                points=pts,
                alt_text=f"Point {lbl}({x} ; {y}) with origin centre cross O(0 ; 0) for reduction through the origin.",
            )
            if sv == "reduce_decimal_comma_coord":
                prompt = (
                    f"Point ${lbl}{_coord_latex(x, y)}$ undergoes a reduction centred at the origin "
                    f"using $(x\\ ;\\ y) \\to \\left(\\dfrac{{x}}{{{d}}}\\ ;\\ \\dfrac{{y}}{{{d}}}\\right)$. "
                    f"Write the exact image coordinates ${lbl}'$ using a South African decimal comma where needed."
                )
            else:
                prompt = (
                    f"Point ${lbl}{_coord_latex(x, y)}$ undergoes a reduction centred at the origin "
                    f"with scale factor $k = \\dfrac{{1}}{{{d}}}$ (dividing by ${d}$). "
                    f"Write the exact image coordinates ${lbl}'$ in South African $(x\\ ;\\ y)$ form."
                )

        steps = [
            f"Divide both coordinates of ${lbl}{_coord_latex(x, y)}$ by ${d}$.",
            f"$x' = \\dfrac{{{x}}}{{{d}}}$",
            f"$x' = {tx_ltx}$",
            f"$y' = \\dfrac{{{y}}}{{{d}}}$",
            f"$y' = {ty_ltx}$",
            f"Therefore ${lbl}'{_coord_latex(tx_dec, ty_dec)}$.",
        ]
        modelled = [
            WorkedExampleStep(
                step_latex=f"$x' = \\dfrac{{{x}}}{{{d}}}$",
                explanation_short=f"Divide the x-coordinate by {d} (keeping its sign).",
            ),
            WorkedExampleStep(
                step_latex=f"$y' = \\dfrac{{{y}}}{{{d}}}$",
                explanation_short=f"Divide the y-coordinate by {d} and write the pair in (x' ; y') form.",
            ),
        ]
        distractor_pairs: list[tuple[Decimal, Decimal]] = [
            (dec(x - d), dec(y - d)),
            (ty_dec, tx_dec),
            (dec(x * d), dec(y * d)),
            (tx_dec, dec(y)),
            (-tx_dec, -ty_dec),
        ]
        mc_options, correct_opt = build_mc_options(
            _coord_latex(tx_dec, ty_dec),
            [_coord_latex(px, py) for px, py in distractor_pairs],
            rng,
            wrap_math=True,
        )
        misconceptions = {
            f"{x - d};{y - d}": "A reduction divides both coordinates by the factor rather than subtracting it.",
            f"{ty_str};{tx_str}": "Keep the horizontal x-value first and vertical y-value second without swapping.",
            f"{x * d};{y * d}": "A reduction shrinks coordinates by dividing rather than multiplying.",
        }
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex=f"Apply $(x\\ ;\\ y) \\to \\left(\\dfrac{{x}}{{{d}}}\\ ;\\ \\dfrac{{y}}{{{d}}}\\right)$ by dividing both coordinates by ${d}$.",
                expected_sub_answer_exprs=[tx_str, ty_str],
                expected_arity=2,
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex="Use a South African decimal comma (,) for any decimal value and separate $x'$ and $y'$ with a semicolon.",
                expected_sub_answer_exprs=[tx_str, ty_str],
                expected_arity=2,
            ),
        ]
        return {
            "prompt": prompt,
            "target_list": [tx_str, ty_str],
            "steps": steps,
            "diagram": diagram,
            "mc_options": mc_options,
            "correct_opt": correct_opt,
            "misconceptions": misconceptions,
            "socratic": socratic,
            "modelled_steps": modelled,
            "faded_prompt": r"$\text{Image coordinates}:\ \square$",
            "faded_canonical": format_sa_coord(tx_dec, ty_dec),
            "faded_input_type": "coordinate",
            "faded_options": None,
        }

    # ---- KP 3a: Identify enlargement vs reduction + scale factor MCQ ----
    if task_id == "scale_identify_type_mcq":
        tri = params["tri"]
        num, den = int(params["num"]), int(params["den"])
        bound = int(params["bound"])
        img_tri = tuple(((vx * num) / den, (vy * num) / den) for vx, vy in tri)
        ax, ay = tri[0]
        apx, apy = int(img_tri[0][0]), int(img_tri[0][1])
        pts = [
            ("centre_o", 0, 0, "", False, "cross", "accent"),
            ("pre_0", float(ax), float(ay), format_sa_coord(ax, ay, prefix="A"), True, "filled", "primary"),
            ("pre_1", float(tri[1][0]), float(tri[1][1]), "B", False, "filled", "primary"),
            ("pre_2", float(tri[2][0]), float(tri[2][1]), "C", False, "filled", "primary"),
            ("img_0", float(apx), float(apy), format_sa_coord(apx, apy, prefix="A'"), True, "ring", "secondary"),
            ("img_1", img_tri[1][0], img_tri[1][1], "B'", False, "ring", "secondary"),
            ("img_2", img_tri[2][0], img_tri[2][1], "C'", False, "ring", "secondary"),
        ]
        far_x = apx if abs(apx) >= abs(ax) else ax
        far_y = apy if abs(apy) >= abs(ay) else ay
        dom_bound, g_step, t_step = _pick_domain(bound)
        diagram = _build_diagram(
            bound=dom_bound,
            grid_step=g_step,
            tick_step=t_step,
            polygons=[
                ("poly_pre", tuple((float(vx), float(vy)) for vx, vy in tri), "solid", "primary"),
                ("poly_img", img_tri, "dashed", "secondary"),
            ],
            vectors=[("ray_a", 0, 0, float(far_x), float(far_y), "dashed", "muted", False)],
            points=pts,
            alt_text="Solid pre-image triangle ABC and dashed scaled image triangle A'B'C' centred at origin O(0 ; 0).",
        )
        correct = params["target_label"]
        all_labels = [
            "Enlargement with scale factor $2$",
            "Enlargement with scale factor $3$",
            "Enlargement with scale factor $4$",
            r"Reduction with scale factor $\dfrac{1}{2}$",
            r"Reduction with scale factor $\dfrac{1}{3}$",
            r"Reduction with scale factor $\dfrac{1}{4}$",
        ]
        distractors = [lbl for lbl in all_labels if lbl != correct]
        rng.shuffle(distractors)
        mc_options, correct_opt = build_mc_options(correct, distractors[:3], rng, wrap_math=False)

        prompt = (
            f"Solid $\\triangle ABC$ with $A{_coord_latex(ax, ay)}$ undergoes a scaling centred at the origin "
            f"to form dashed $\\triangle A'B'C'$ with $A'{_coord_latex(apx, apy)}$. "
            "Identify whether this is an enlargement or a reduction and select its exact scale factor."
        )
        k_val_ltx = str(num) if den == 1 else f"\\dfrac{{{num}}}{{{den}}}"
        steps = [
            f"Divide image $x'$ by pre-image $x$: $k = \\dfrac{{{apx}}}{{{ax}}}$",
            f"$k = {k_val_ltx}$",
            f"Classification: {correct}.",
        ]
        modelled = [
            WorkedExampleStep(
                step_latex=f"Compute $k = \\dfrac{{{apx}}}{{{ax}}}$ (image over pre-image).",
                explanation_short="Always divide the image coordinate by the corresponding pre-image coordinate.",
            ),
            WorkedExampleStep(
                step_latex=f"Check with $y$: $\\dfrac{{{apy}}}{{{ay}}}$ gives the same scale factor.",
                explanation_short="Values above 1 are enlargements; values between 0 and 1 are reductions.",
            ),
        ]
        misconceptions = {
            opt.option_id: "Divide the image coordinate by the pre-image coordinate (image over object): k > 1 is an enlargement and 0 < k < 1 is a reduction."
            for opt in mc_options
            if opt.option_id != correct_opt
        }
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex="Compare the size of dashed image $\\triangle A'B'C'$ to solid pre-image $\\triangle ABC$ to tell enlargement from reduction.",
                expected_sub_answer_exprs=[correct_opt],
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex="Divide an image coordinate by its matching pre-image coordinate ($k = \\dfrac{x'}{x}$) and simplify.",
                expected_sub_answer_exprs=[correct_opt],
            ),
        ]
        return {
            "prompt": prompt,
            "target_list": [correct],
            "steps": steps,
            "diagram": diagram,
            "mc_options": mc_options,
            "correct_opt": correct_opt,
            "misconceptions": misconceptions,
            "socratic": socratic,
            "modelled_steps": modelled,
            "faded_prompt": r"$\text{Scaling classification}:\ \square$",
            "faded_canonical": correct_opt,
            "faded_input_type": "mcq",
            "faded_options": list(mc_options),
        }

    # ---- KP 3b: Find scale factor and write symbolic mapping rule ----
    if task_id == "scale_find_factor_and_rule":
        lbl = params["point_label"]
        px, py = int(params["px"]), int(params["py"])
        ix, iy = int(params["ix"]), int(params["iy"])
        num, den = int(params["num"]), int(params["den"])
        expr_x, expr_y = params["expr_x"], params["expr_y"]
        k_latex = params["k_latex"]
        kind_word = params["kind_word"]

        if den == 1:
            rule_latex = f"(x\\ ;\\ y) \\to ({num}x\\ ;\\ {num}y)"
            inv_rule_latex = f"(x\\ ;\\ y) \\to \\left(\\dfrac{{x}}{{{num}}}\\ ;\\ \\dfrac{{y}}{{{num}}}\\right)"
            inv_key = f"x/{num};y/{num}"
        elif num == 1:
            rule_latex = f"(x\\ ;\\ y) \\to \\left(\\dfrac{{x}}{{{den}}}\\ ;\\ \\dfrac{{y}}{{{den}}}\\right)"
            inv_rule_latex = f"(x\\ ;\\ y) \\to ({den}x\\ ;\\ {den}y)"
            inv_key = f"{den}x;{den}y"
        else:
            rule_latex = f"(x\\ ;\\ y) \\to \\left(\\dfrac{{{num}x}}{{{den}}}\\ ;\\ \\dfrac{{{num}y}}{{{den}}}\\right)"
            inv_rule_latex = f"(x\\ ;\\ y) \\to \\left(\\dfrac{{{den}x}}{{{num}}}\\ ;\\ \\dfrac{{{den}y}}{{{num}}}\\right)"
            inv_key = f"{den}x/{num};{den}y/{num}"

        prompt = (
            f"Under a scaling centred at the origin, pre-image point ${lbl}{_coord_latex(px, py)}$ "
            f"maps to image ${lbl}'{_coord_latex(ix, iy)}$. Write the exact symbolic coordinate "
            "mapping rule in $(x\\ ;\\ y) \\to (x'\\ ;\\ y')$ form, using a simplified fraction "
            "for any non-integer scale factor."
        )
        steps = [
            f"Divide image $x'$ by pre-image $x$: $k = \\dfrac{{{ix}}}{{{px}}}$",
            f"$k = {k_latex}$ ({kind_word})",
            f"Mapping rule: ${rule_latex}$.",
        ]
        modelled = [
            WorkedExampleStep(
                step_latex=f"$k = \\dfrac{{{ix}}}{{{px}}}$",
                explanation_short="Divide the image x-coordinate by the pre-image x-coordinate.",
            ),
            WorkedExampleStep(
                step_latex=f"Scale factor simplifies to $k = {k_latex}$ (confirming {kind_word}).",
                explanation_short="Write the general mapping rule multiplying both x and y by k.",
            ),
        ]
        dx = ix - px
        dy = iy - py
        add_x = f"x + {dx}" if dx > 0 else f"x - {abs(dx)}"
        add_y = f"y + {dy}" if dy > 0 else f"y - {abs(dy)}"
        distractors = [
            inv_rule_latex,
            f"(x\\ ;\\ y) \\to ({add_x}\\ ;\\ {add_y})",
            f"(x\\ ;\\ y) \\to ({expr_y}\\ ;\\ {expr_x})",
            "(x\\ ;\\ y) \\to (-x\\ ;\\ -y)",
        ]
        mc_options, correct_opt = build_mc_options(rule_latex, distractors, rng, wrap_math=True)
        misconceptions = {
            inv_key: "Check the ratio direction: scale factor is image divided by pre-image (not pre-image divided by image).",
            f"{add_x};{add_y}": "Scaling through the origin multiplies x and y by k rather than adding a constant.",
        }
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex="Divide the image coordinate by its matching pre-image coordinate ($k = \\dfrac{x'}{x}$) and simplify the fraction.",
                expected_sub_answer_exprs=[expr_x, expr_y],
                expected_arity=2,
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex="Write the coordinate rule multiplying both $x$ and $y$ by $k$ in $(x\\ ;\\ y) \\to (x'\\ ;\\ y')$ form.",
                expected_sub_answer_exprs=[expr_x, expr_y],
                expected_arity=2,
            ),
        ]
        return {
            "prompt": prompt,
            "target_list": [expr_x, expr_y],
            "steps": steps,
            "diagram": None,
            "mc_options": mc_options,
            "correct_opt": correct_opt,
            "misconceptions": misconceptions,
            "socratic": socratic,
            "modelled_steps": modelled,
            "faded_prompt": r"$\text{Image expression } (x'\ ;\ y'):\ \square$",
            "faded_canonical": f"({expr_x} ; {expr_y})",
            "faded_input_type": "coordinate",
            "faded_options": None,
        }

    # ---- KP 4: Grid Coordinate Scaling Linked to Perimeter (x k) & Area (x k^2) ----
    ans_val = int(params["ans_val"])
    orig_val = int(params["orig_val"])
    trap_linear = int(params["trap_linear_area"])

    if sv in ("rect_enlarge_area", "rect_enlarge_perimeter"):
        x0, y0 = int(params["x0"]), int(params["y0"])
        w, h, k = int(params["w"]), int(params["h"]), int(params["k"])
        rect_v = ((x0, y0), (x0 + w, y0), (x0 + w, y0 + h), (x0, y0 + h))
        max_c = max(max(abs(vx), abs(vy)) for vx, vy in rect_v)
        bound, g_step, t_step = _pick_domain(max_c)
        pts = [
            ("centre_o", 0, 0, "", False, "cross", "accent"),
            ("pt_a", float(rect_v[0][0]), float(rect_v[0][1]), format_sa_coord(rect_v[0][0], rect_v[0][1], prefix="A"), True, "filled", "primary"),
            ("pt_b", float(rect_v[1][0]), float(rect_v[1][1]), "B", False, "filled", "primary"),
            ("pt_c", float(rect_v[2][0]), float(rect_v[2][1]), format_sa_coord(rect_v[2][0], rect_v[2][1], prefix="C"), True, "filled", "primary"),
            ("pt_d", float(rect_v[3][0]), float(rect_v[3][1]), "D", False, "filled", "primary"),
        ]
        diagram = _build_diagram(
            bound=bound,
            grid_step=g_step,
            tick_step=t_step,
            polygons=[("poly_pre", tuple((float(vx), float(vy)) for vx, vy in rect_v), "solid", "primary")],
            vectors=[("ray_c", 0, 0, float(rect_v[2][0]), float(rect_v[2][1]), "dashed", "muted", False)],
            points=pts,
            alt_text=f"Axis-aligned rectangle ABCD on the Cartesian plane with opposite corners A({x0} ; {y0}) and C({x0 + w} ; {y0 + h}).",
        )
        if sv == "rect_enlarge_area":
            prompt = (
                f"Rectangle $ABCD$ on the Cartesian plane has opposite vertices $A{_coord_latex(x0, y0)}$ "
                f"and $C{_coord_latex(x0 + w, y0 + h)}$ (horizontal width ${w}$ units, vertical height ${h}$ units). "
                f"It undergoes an enlargement centred at the origin with scale factor $k = {k}$. "
                "Calculate the area of image rectangle $A'B'C'D'$ (in $\\text{units}^2$). Enter the number only."
            )
            steps = [
                f"Pre-image area: $A = {w} \\times {h}$",
                f"$A = {orig_val}$",
                f"Area scales by $k^2 = {k}^2$ (factor ${k * k}$).",
                f"$A' = {orig_val} \\times {k * k}$",
                f"$A' = {ans_val}$",
            ]
            modelled = [
                WorkedExampleStep(
                    step_latex=f"$A = {w} \\times {h}$",
                    explanation_short="Calculate the pre-image area from the grid width and height.",
                ),
                WorkedExampleStep(
                    step_latex=f"$A' = {orig_val} \\times {k}^2$",
                    explanation_short="Multiply the pre-image area by the square of the scale factor.",
                ),
            ]
            faded_prompt = r"$A' = \square$"
        else:
            prompt = (
                f"Rectangle $ABCD$ on the Cartesian plane has opposite vertices $A{_coord_latex(x0, y0)}$ "
                f"and $C{_coord_latex(x0 + w, y0 + h)}$ (width ${w}$ units, height ${h}$ units). "
                f"It undergoes an enlargement centred at the origin with scale factor $k = {k}$. "
                "Calculate the perimeter of image rectangle $A'B'C'D'$ (in units). Enter the number only."
            )
            steps = [
                f"Pre-image perimeter: $P = 2({w} + {h})$",
                f"$P = {orig_val}$",
                f"Perimeter scales linearly by $k = {k}$.",
                f"$P' = {orig_val} \\times {k}$",
                f"$P' = {ans_val}$",
            ]
            modelled = [
                WorkedExampleStep(
                    step_latex=f"$P = 2({w} + {h})$",
                    explanation_short="Calculate the pre-image perimeter from the grid width and height.",
                ),
                WorkedExampleStep(
                    step_latex=f"$P' = {orig_val} \\times {k}$",
                    explanation_short="Multiply the pre-image perimeter by scale factor k.",
                ),
            ]
            faded_prompt = r"$P' = \square$"
    elif sv.startswith("tri_"):
        x0, y0 = int(params["x0"]), int(params["y0"])
        b, h, hyp, k = int(params["b"]), int(params["h"]), int(params["hyp"]), int(params["k"])
        ask_m = params["ask_m"]
        ax, ay = x0, y0
        apx, apy = k * x0, k * y0
        diagram = None
        if ask_m == "area":
            prompt = (
                f"Right-angled $\\triangle ABC$ has vertices $A{_coord_latex(x0, y0)}$, "
                f"$B{_coord_latex(x0 + b, y0)}$, and $C{_coord_latex(x0, y0 + h)}$. "
                f"Under an enlargement centred at the origin, vertex $A{_coord_latex(ax, ay)}$ maps to "
                f"$A'{_coord_latex(apx, apy)}$. Find the area of $\\triangle A'B'C'$ (in $\\text{{units}}^2$). "
                "Enter the number only."
            )
            steps = [
                f"Find scale factor from $A \\to A'$: $k = \\dfrac{{{apx}}}{{{ax}}}$",
                f"$k = {k}$",
                f"Pre-image area (base ${b}$, height ${h}$): $A = \\dfrac{{1}}{{2}}({b})({h})$",
                f"$A = {orig_val}$",
                f"$A' = {orig_val} \\times {k * k}$",
                f"$A' = {ans_val}$",
            ]
            modelled = [
                WorkedExampleStep(
                    step_latex=f"$k = \\dfrac{{{apx}}}{{{ax}}}$",
                    explanation_short="Find the scale factor k by dividing image A' by pre-image A.",
                ),
                WorkedExampleStep(
                    step_latex=f"$A' = {orig_val} \\times {k}^2$",
                    explanation_short="Multiply the pre-image triangle area by k squared.",
                ),
            ]
            faded_prompt = r"$A' = \square$"
        else:
            prompt = (
                f"Right-angled $\\triangle ABC$ has vertices $A{_coord_latex(x0, y0)}$, "
                f"$B{_coord_latex(x0 + b, y0)}$, and $C{_coord_latex(x0, y0 + h)}$ (hypotenuse $BC = {hyp}$ units). "
                f"Under an enlargement centred at the origin, $A{_coord_latex(ax, ay)}$ maps to $A'{_coord_latex(apx, apy)}$. "
                "Calculate the perimeter of $\\triangle A'B'C'$ (in units). Enter the number only."
            )
            steps = [
                f"Find scale factor from $A \\to A'$: $k = \\dfrac{{{apx}}}{{{ax}}}$",
                f"$k = {k}$",
                f"Pre-image perimeter: $P = {b} + {h} + {hyp}$",
                f"$P = {orig_val}$",
                f"$P' = {orig_val} \\times {k}$",
                f"$P' = {ans_val}$",
            ]
            modelled = [
                WorkedExampleStep(
                    step_latex=f"$k = \\dfrac{{{apx}}}{{{ax}}}$",
                    explanation_short="Determine scale factor k from the given vertex pair.",
                ),
                WorkedExampleStep(
                    step_latex=f"$P' = {orig_val} \\times {k}$",
                    explanation_short="Multiply the pre-image perimeter by scale factor k.",
                ),
            ]
            faded_prompt = r"$P' = \square$"
    else:  # rect_reduce_area or rect_reduce_perimeter
        x0, y0 = int(params["x0"]), int(params["y0"])
        w, h, d = int(params["w"]), int(params["h"]), int(params["d"])
        ask_m = params["ask_m"]
        diagram = None
        if ask_m == "area":
            prompt = (
                f"Rectangle $PQRS$ on the Cartesian plane has opposite vertices $P{_coord_latex(x0, y0)}$ "
                f"and $R{_coord_latex(x0 + w, y0 + h)}$ (width ${w}$ units, height ${h}$ units). "
                f"It undergoes a reduction centred at the origin with scale factor $k = \\dfrac{{1}}{{{d}}}$. "
                "Calculate the area of reduced rectangle $P'Q'R'S'$ (in $\\text{units}^2$). Enter the number only."
            )
            steps = [
                f"Pre-image area: $A = {w} \\times {h}$",
                f"$A = {orig_val}$",
                f"Area reduces by $d^2 = {d}^2$ (divide by ${d * d}$).",
                f"$A' = \\dfrac{{{orig_val}}}{{{d * d}}}$",
                f"$A' = {ans_val}$",
            ]
            modelled = [
                WorkedExampleStep(
                    step_latex=f"$A = {w} \\times {h}$",
                    explanation_short="Calculate the pre-image rectangle area from its grid dimensions.",
                ),
                WorkedExampleStep(
                    step_latex=f"$A' = \\dfrac{{{orig_val}}}{{{d * d}}}$",
                    explanation_short=f"Divide the pre-image area by {d} squared ({d * d}).",
                ),
            ]
            faded_prompt = r"$A' = \square$"
        else:
            prompt = (
                f"Rectangle $PQRS$ on the Cartesian plane has opposite vertices $P{_coord_latex(x0, y0)}$ "
                f"and $R{_coord_latex(x0 + w, y0 + h)}$ (width ${w}$ units, height ${h}$ units). "
                f"It undergoes a reduction centred at the origin with scale factor $k = \\dfrac{{1}}{{{d}}}$. "
                "Calculate the perimeter of reduced rectangle $P'Q'R'S'$ (in units). Enter the number only."
            )
            steps = [
                f"Pre-image perimeter: $P = 2({w} + {h})$",
                f"$P = {orig_val}$",
                f"Perimeter divides by ${d}$.",
                f"$P' = \\dfrac{{{orig_val}}}{{{d}}}$",
                f"$P' = {ans_val}$",
            ]
            modelled = [
                WorkedExampleStep(
                    step_latex=f"$P = 2({w} + {h})$",
                    explanation_short="Calculate the pre-image rectangle perimeter from its grid dimensions.",
                ),
                WorkedExampleStep(
                    step_latex=f"$P' = \\dfrac{{{orig_val}}}{{{d}}}$",
                    explanation_short=f"Divide the pre-image perimeter by {d}.",
                ),
            ]
            faded_prompt = r"$P' = \square$"

    distractor_nums = [trap_linear, orig_val, ans_val + 4, max(1, ans_val - 4), ans_val * 2]
    mc_options, correct_opt = build_mc_options(
        _sa_latex(ans_val),
        [_sa_latex(v) for v in distractor_nums],
        rng,
        wrap_math=True,
    )
    misconceptions = {
        str(trap_linear): "Remember: perimeter scales linearly by k, whereas area scales by k squared (k^2).",
        str(orig_val): "That is the original pre-image measure. Remember to apply the scaling factor to find the image measure.",
    }
    socratic = [
        SocraticStepServerOnly(
            step_index=0,
            hint_sa_latex="Determine the pre-image side lengths from the given coordinates and calculate the pre-image perimeter or area first.",
            expected_sub_answer_exprs=[str(ans_val)],
            expected_arity=1,
        ),
        SocraticStepServerOnly(
            step_index=1,
            hint_sa_latex="Check whether you need perimeter (scale by $k$) or area (scale by $k^2$).",
            expected_sub_answer_exprs=[str(ans_val)],
            expected_arity=1,
        ),
    ]
    return {
        "prompt": prompt,
        "target_list": [str(ans_val)],
        "steps": steps,
        "diagram": diagram,
        "mc_options": mc_options,
        "correct_opt": correct_opt,
        "misconceptions": misconceptions,
        "socratic": socratic,
        "modelled_steps": modelled,
        "faded_prompt": faded_prompt,
        "faded_canonical": str(ans_val),
        "faded_input_type": "numeric",
        "faded_options": None,
    }


def _sample_distinct_we_params(
    task_id: str,
    sub_variant: str,
    kp_level: int,
    seed: int | None,
    occ: int,
    active_params: dict[str, Any],
    active_key: tuple[str, ...],
) -> dict[str, Any]:
    for attempt in range(1, 50):
        cand_occ = occ + attempt * 7 + 3
        cand_seed = (seed + attempt * 7 + 5) if seed is not None else None
        cand_rng = make_rng(NODE_ID, kp_level, cand_seed, salt=701 + attempt)
        cand = _sample_params(task_id, sub_variant, cand_seed, cand_rng, occ=cand_occ)
        if cand != active_params and _target_key(task_id, cand) != active_key:
            return cand
    return _sample_params(task_id, sub_variant, None, make_rng(NODE_ID, kp_level, seed, salt=997))


@register_node_generator(NODE_ID)
class EnlargementsReductionsCartesianGenerator(QuestionGenerator):
    """Atomic micro-generator for gr9_ssg_013: Enlargements and Reductions on the Cartesian Plane."""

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
        task_id, sub_variant, occ = _select_slot(kp_level, seed, rng)
        task = _find_task_by_id(spec, task_id)

        params = _sample_params(task_id, sub_variant, seed, rng, occ=occ)
        rendered = _render_problem(task_id, params, rng, is_worked_example=False)

        we_params = _sample_distinct_we_params(
            task_id,
            sub_variant,
            kp_level,
            seed,
            occ,
            active_params=params,
            active_key=_target_key(task_id, params),
        )
        we_rng = make_rng(NODE_ID, kp_level, seed, salt=811)
        we_rendered = _render_problem(task_id, we_params, we_rng, is_worked_example=True)
        worked_example = InteractiveWorkedExample(
            rule_summary_sa_latex=_RULE_SUMMARY_BY_KP[kp_level],
            example_prompt_sa_latex=we_rendered["prompt"],
            modelled_steps=we_rendered["modelled_steps"],
            faded_step_prompt_latex=we_rendered["faded_prompt"],
            faded_step_canonical_answer=we_rendered["faded_canonical"],
            faded_step_input_type=we_rendered["faded_input_type"],
            faded_step_options=we_rendered["faded_options"],
            diagram_spec=we_rendered["diagram"],
        )

        misconceptions = dict(rendered["misconceptions"])
        canon_joined = ";".join(rendered["target_list"])
        misconceptions.pop(canon_joined, None)
        for c_str in rendered["target_list"]:
            misconceptions.pop(c_str, None)

        if task["ui_input_type"] != "single_select_mcq" and len(misconceptions) < 2:
            if "ans_val" in params:
                av = int(params["ans_val"])
                for delta in (2, -2, 4):
                    if len(misconceptions) >= 2:
                        break
                    cand = str(max(1, av + delta))
                    if cand != str(av) and cand not in misconceptions:
                        misconceptions[cand] = (
                            "Recheck your pre-image dimensions and whether perimeter scales by k or area scales by k squared."
                        )

        seed_params_safe: dict[str, Any] = {
            "target_x_num": None,
            "target_y_num": None,
            "trap_x": None,
            "trap_y": None,
            "trap_linear_area": None,
            "trap_unscaled": None,
        }
        for k, v in params.items():
            if k in ("tri", "tx_dec", "ty_dec"):
                continue
            seed_params_safe[k] = v

        return build_spec_bundle(
            node_id=NODE_ID,
            cognitive_level=kp_level,
            seed=seed,
            task=task,
            params=seed_params_safe,
            prompt_sa_latex=rendered["prompt"],
            canonical_expr_strings=rendered["target_list"],
            solution_steps_sa_latex=rendered["steps"],
            variable_ledger=None,
            mc_options=rendered["mc_options"],
            correct_option_id=rendered["correct_opt"],
            worked_example=worked_example,
            misconception_diagnostics=misconceptions,
            socratic_steps=rendered["socratic"],
            required_ast_form=RequiredASTForm.ANY_EQUIVALENT,
            expect_integer=(task_id == "scale_grid_perimeter_or_area"),
            format_caps_thousands=True,
            diagram_spec=rendered["diagram"],
        )
