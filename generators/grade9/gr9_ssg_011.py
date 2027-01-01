"""Standalone micro-generator for gr9_ssg_011: Translations and Reflections on the Cartesian Plane.

Wave 9 Transformation Geometry node using the Phase 0 deterministic Cartesian Plane Renderer
(``kind: "cartesian"`` v1.0 with polygons, vectors, dashed mirror lines, and prime vertex labels)
across a 4-KP Grade 9 CAPS mastery progression:
  - KP 1 (Foundational): Translations of points and figures, applying (x ; y) -> (x + a ; y + b)
    and describing translations in words from a Cartesian diagram.
  - KP 2 (Standard): Reflections in the x-axis (x ; -y) and y-axis (-x ; y), finding image
    coordinates and applying the equal-distance-from-axis property.
  - KP 3 (Extended): Reflections in diagonal mirror lines y = x and y = -x, and in vertical or
    horizontal mirror lines x = k and y = k.
  - KP 4 (Synthesis): Combined rigid transformations — two-step reflections (A -> A' -> A'')
    and glide reflections (translate then reflect or reflect then translate), finding final
    coordinates or writing the combined symbolic coordinate mapping rule.
"""

from __future__ import annotations

import copy
import random
from collections.abc import Sequence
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
    make_cartesian_polygon,
    make_cartesian_vector,
)
from generators.grade9._cartesian_layout import validate_cartesian_spec
from generators.grade9._common import (
    build_mc_options,
    build_spec_bundle,
    make_rng,
)

NODE_ID = "gr9_ssg_011"

# ---------------------------------------------------------------------------
# Import-Time Anti-Spoiler Disjointness Sets (blueprints/gr9_ssg_011/lesson.md)
# ---------------------------------------------------------------------------
_LESSON_FORBIDDEN_POINTS: frozenset[tuple[int, int]] = frozenset(
    {
        (-3, 1),
        (-1, 1),
        (-2, 4),
        (1, 2),
        (4, 1),
        (2, 4),
        (1, 4),
        (3, 4),
        (2, 5),
        (-4, 3),
        (-2, 3),
        (3, -2),
        (1, 3),
    }
)
_LESSON_FORBIDDEN_TRANSLATIONS: frozenset[tuple[int, int]] = frozenset(
    {
        (5, -3),
        (-4, -2),
        (6, 0),
    }
)
_LESSON_FORBIDDEN_MIRROR_K: frozenset[tuple[str, int]] = frozenset(
    {
        ("y", 2),
    }
)

_RULE_SUMMARY_BY_KP: dict[int, str] = {
    1: (
        "**Translations on the Cartesian Plane:**\n"
        "1. A translation slides every point by the same horizontal shift $a$ and vertical shift $b$: $(x\\ ;\\ y) \\to (x + a\\ ;\\ y + b)$.\n"
        "2. Moving right adds to $x$, moving left subtracts from $x$, moving up adds to $y$, and moving down subtracts from $y$.\n"
        "3. Every translated image $A'B'C'$ is congruent to the pre-image $ABC$."
    ),
    2: (
        "**Reflections in the $x$-Axis and $y$-Axis:**\n"
        "1. Reflecting in the horizontal $x$-axis keeps $x$ unchanged and negates $y$: $(x\\ ;\\ y) \\to (x\\ ;\\ -y)$.\n"
        "2. Reflecting in the vertical $y$-axis keeps $y$ unchanged and negates $x$: $(x\\ ;\\ y) \\to (-x\\ ;\\ y)$.\n"
        "3. Every image point lies at the exact same perpendicular distance on the opposite side of the mirror axis."
    ),
    3: (
        "**Reflections in Diagonal and Horizontal/Vertical Mirror Lines:**\n"
        "1. Reflecting in $y = x$ swaps the coordinates: $(x\\ ;\\ y) \\to (y\\ ;\\ x)$.\n"
        "2. Reflecting in $y = -x$ swaps and negates both coordinates: $(x\\ ;\\ y) \\to (-y\\ ;\\ -x)$.\n"
        "3. For a vertical mirror line $x = k$, use $(2k - x\\ ;\\ y)$; for a horizontal mirror line $y = k$, use $(x\\ ;\\ 2k - y)$."
    ),
    4: (
        "**Combined Rigid Transformations (Two-Step Reflections and Glide Reflections):**\n"
        "1. Apply the first transformation to $P(x\\ ;\\ y)$ to obtain the intermediate image $P'(x'\\ ;\\ y')$.\n"
        "2. Apply the second transformation to $P'(x'\\ ;\\ y')$ to obtain the final image $P''(x''\\ ;\\ y'')$.\n"
        "3. Track general coordinates $(x\\ ;\\ y) \\to (x'\\ ;\\ y') \\to (x''\\ ;\\ y'')$ in order to write the single combined mapping rule."
    ),
}

_TIER_SLOTS: dict[int, list[tuple[str, str]]] = {
    1: [
        ("trans_point_image_coord", "translate_from_words"),
        ("trans_describe_words_mcq", "describe_triangle_shift"),
        ("trans_point_image_coord", "translate_from_rule"),
        ("trans_point_image_coord", "translate_diagram_vertex"),
    ],
    2: [
        ("refl_axis_image_coord", "reflect_x_axis"),
        ("refl_axis_property_mcq", "axis_rule_or_distance"),
        ("refl_axis_image_coord", "reflect_y_axis"),
        ("refl_axis_image_coord", "reflect_triangle_vertex"),
    ],
    3: [
        ("refl_diag_image_coord", "reflect_y_eq_x"),
        ("refl_line_k_image_coord", "reflect_vert_x_k"),
        ("refl_diag_image_coord", "reflect_y_eq_neg_x"),
        ("refl_line_k_image_coord", "reflect_horiz_y_k"),
    ],
    4: [
        ("comb_two_step_image_coord", "double_reflection_axes"),
        ("comb_mapping_rule", "glide_rule_symbolic"),
        ("comb_two_step_image_coord", "glide_reflection_coord"),
        ("comb_mapping_rule", "reflect_then_translate_rule"),
    ],
}

_POINT_LABELS: tuple[str, ...] = ("A", "B", "C", "P", "Q", "R", "K", "L", "M", "S", "T")


# ---------------------------------------------------------------------------
# Formatting & Pool Selection Helpers
# ---------------------------------------------------------------------------


def _coord_latex(x: int, y: int) -> str:
    return f"({x}\\ ;\\ {y})"


def _shift_expr_x(a: int) -> str:
    if a == 0:
        return "x"
    return f"x + {a}" if a > 0 else f"x - {abs(a)}"


def _shift_expr_y(b: int) -> str:
    if b == 0:
        return "y"
    return f"y + {b}" if b > 0 else f"y - {abs(b)}"


def _shift_words(a: int, b: int) -> str:
    h_dir = "right" if a > 0 else "left"
    v_dir = "up" if b > 0 else "down"
    h_unit = "unit" if abs(a) == 1 else "units"
    v_unit = "unit" if abs(b) == 1 else "units"
    return f"{abs(a)} {h_unit} {h_dir} and {abs(b)} {v_unit} {v_dir}"


def _shift_words_latex(a: int, b: int) -> str:
    h_dir = "right" if a > 0 else "left"
    v_dir = "up" if b > 0 else "down"
    h_unit = "unit" if abs(a) == 1 else "units"
    v_unit = "unit" if abs(b) == 1 else "units"
    return f"${abs(a)}$ {h_unit} {h_dir} and ${abs(b)}$ {v_unit} {v_dir}"


def _single_axis_shift_words(axis: str, delta: int) -> str:
    unit = "unit" if abs(delta) == 1 else "units"
    if axis == "x":
        direction = "right" if delta > 0 else "left"
    else:
        direction = "up" if delta > 0 else "down"
    return f"{abs(delta)} {unit} {direction}"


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

# KP 1a: Point translation pool (x, y, a, b) -> (x + a, y + b), all in [-6, 6]
_KP1_POINT_TRANS_POOL: tuple[tuple[int, int, int, int], ...] = tuple(
    (x, y, a, b)
    for x in range(-5, 6)
    for y in range(-5, 6)
    if x != 0 and y != 0 and (x, y) not in _LESSON_FORBIDDEN_POINTS
    for a in (-4, -3, -2, 2, 3, 4)
    for b in (-4, -3, -2, 2, 3, 4)
    if (a, b) not in _LESSON_FORBIDDEN_TRANSLATIONS
    and abs(a) != abs(b)
    and -6 <= x + a <= 6
    and -6 <= y + b <= 6
    and (x + a) != (y + b)
    and (x + a) != 0
    and (y + b) != 0
)

# KP 1b / 1c: Triangle translation pool (verts_3, a, b, target_v_idx) inside [-6, 6]
_BASE_TRIANGLES_TRANS: tuple[tuple[tuple[int, int], tuple[int, int], tuple[int, int]], ...] = (
    ((-5, 2), (-3, 2), (-4, 5)),
    ((-5, -1), (-2, -1), (-4, -4)),
    ((1, 1), (3, 1), (2, 3)),
    ((2, -2), (5, -2), (3, -5)),
    ((-4, 1), (-2, 2), (-3, 4)),
    ((1, -4), (4, -4), (2, -1)),
    ((-5, -4), (-2, -4), (-3, -1)),
    ((2, 2), (5, 2), (4, 5)),
)
_KP1_TRI_TRANS_POOL: tuple[
    tuple[tuple[tuple[int, int], tuple[int, int], tuple[int, int]], int, int, int], ...
] = tuple(
    (tri, a, b, v_idx)
    for tri in _BASE_TRIANGLES_TRANS
    if all(pt not in _LESSON_FORBIDDEN_POINTS for pt in tri)
    for a in (-5, -4, -3, -2, 2, 3, 4, 5)
    for b in (-5, -4, -3, -2, 2, 3, 4, 5)
    if (a, b) not in _LESSON_FORBIDDEN_TRANSLATIONS
    and abs(a) != abs(b)
    and all(-6 <= vx + a <= 6 and -6 <= vy + b <= 6 for vx, vy in tri)
    for v_idx in (0, 1, 2)
    if (tri[v_idx][0] + a) != (tri[v_idx][1] + b)
)

# KP 2a: Axis reflection point pool (x, y) with |x| != |y|, x != 0, y != 0, disjoint from lesson
_KP2_AXIS_POINT_POOL: tuple[tuple[int, int], ...] = tuple(
    (x, y)
    for x in range(-7, 8)
    for y in range(-7, 8)
    if x != 0
    and y != 0
    and abs(x) != abs(y)
    and (x, y) not in _LESSON_FORBIDDEN_POINTS
)

# KP 2b / 2c: Triangle reflection in x-axis or y-axis, all vertices inside [-5, 5] and disjoint
_KP2_TRI_REFL_POOL: tuple[
    tuple[tuple[tuple[int, int], tuple[int, int], tuple[int, int]], str, int], ...
] = tuple(
    (tri, axis, v_idx)
    for tri in (
        ((1, 5), (4, 2), (2, 1)),
        ((-5, 2), (-2, 1), (-4, 5)),
        ((-5, -2), (-2, -1), (-3, -5)),
        ((2, -1), (5, -2), (3, -5)),
        ((1, 5), (5, 3), (3, 1)),
        ((-4, 5), (-1, 2), (-5, 1)),
        ((-4, -1), (-1, -3), (-5, -4)),
        ((1, -2), (4, -5), (5, -1)),
    )
    if all(
        pt not in _LESSON_FORBIDDEN_POINTS and abs(pt[0]) != abs(pt[1])
        for pt in tri
    )
    for axis in ("x", "y")
    for v_idx in (0, 1, 2)
)

# KP 3a: Diagonal reflection points (x, y) in [-6, 6] with |x| != |y|, x != 0, y != 0
_KP3_DIAG_POINT_POOL: tuple[tuple[int, int], ...] = tuple(
    (x, y)
    for x in range(-6, 7)
    for y in range(-6, 7)
    if x != 0
    and y != 0
    and abs(x) != abs(y)
    and (x, y) not in _LESSON_FORBIDDEN_POINTS
)

# KP 3b: Horizontal/Vertical line reflection pool (x, y, axis, k)
# For axis == "x": mirror line x = k -> (2k - x ; y)
# For axis == "y": mirror line y = k -> (x ; 2k - y)
_KP3_LINE_K_POOL: tuple[tuple[int, int, str, int], ...] = tuple(
    (x, y, axis, k)
    for axis in ("x", "y")
    for k in (-3, -2, -1, 1, 2, 3)
    if (axis, k) not in _LESSON_FORBIDDEN_MIRROR_K
    for x in range(-5, 6)
    for y in range(-5, 6)
    if x != 0
    and y != 0
    and (x, y) not in _LESSON_FORBIDDEN_POINTS
    and (
        (
            axis == "x"
            and 1 <= abs(x - k) <= 4
            and -6 <= 2 * k - x <= 6
            and (2 * k - x) != y
            and (2 * k - x) != -x
        )
        or (
            axis == "y"
            and 1 <= abs(y - k) <= 4
            and -6 <= 2 * k - y <= 6
            and x != (2 * k - y)
            and (2 * k - y) != -y
        )
    )
)

# KP 4a: Double-reflection sequences (x, y, seq_key)
# seq_key in {"x_then_y", "y_then_x", "yx_then_x", "yx_then_y"}
_KP4_DOUBLE_REFL_POOL: tuple[tuple[int, int, str], ...] = tuple(
    (x, y, seq)
    for x in range(-5, 6)
    for y in range(-5, 6)
    if x != 0
    and y != 0
    and abs(x) != abs(y)
    and (x, y) not in _LESSON_FORBIDDEN_POINTS
    for seq in ("x_then_y", "y_then_x", "yx_then_x", "yx_then_y")
)

# KP 4b: Glide reflection coordinates (x, y, mode, delta)
# mode: "trans_x_then_refl_x", "trans_y_then_refl_y", "refl_x_then_trans_y", "refl_y_then_trans_x"
_KP4_GLIDE_COORD_POOL: tuple[tuple[int, int, str, int], ...] = tuple(
    (x, y, mode, delta)
    for x in range(-5, 6)
    for y in range(-5, 6)
    if x != 0
    and y != 0
    and abs(x) != abs(y)
    and (x, y) not in _LESSON_FORBIDDEN_POINTS
    for mode in (
        "trans_x_then_refl_x",
        "trans_y_then_refl_y",
        "refl_x_then_trans_y",
        "refl_y_then_trans_x",
    )
    for delta in (-5, -4, -3, -2, 2, 3, 4, 5)
    if not (mode == "trans_x_then_refl_x" and (delta, 0) in _LESSON_FORBIDDEN_TRANSLATIONS)
    and (
        (mode == "trans_x_then_refl_x" and -6 <= x + delta <= 6 and (x + delta) != -y and (x + delta) != 0)
        or (mode == "trans_y_then_refl_y" and -6 <= y + delta <= 6 and -x != (y + delta) and (y + delta) != 0)
        or (mode == "refl_x_then_trans_y" and -6 <= -y + delta <= 6 and x != (-y + delta) and (-y + delta) != 0)
        or (mode == "refl_y_then_trans_x" and -6 <= -x + delta <= 6 and (-x + delta) != y and (-x + delta) != 0)
    )
)

# KP 4c: Combined symbolic mapping rules (mode, a, b)
# Rich pool of 60+ distinct symbolic rules so max answer share << 12%
_KP4_GLIDE_RULE_POOL: tuple[tuple[str, int, int], ...] = tuple(
    (mode, a, b)
    for mode in ("trans_then_refl_x", "trans_then_refl_y")
    for a in (-5, -4, -3, -2, -1, 1, 2, 3, 4, 5)
    for b in (-5, -4, -3, -2, 0, 2, 3, 4, 5)
    if (a, b) not in _LESSON_FORBIDDEN_TRANSLATIONS
    and not (a == 0 and b == 0)
    and abs(a) != abs(b)
)

_KP4_REFL_THEN_TRANS_RULE_POOL: tuple[tuple[str, int, int], ...] = tuple(
    (mode, a, b)
    for mode in ("refl_x_then_trans", "refl_y_then_trans")
    for a in (-5, -4, -3, -2, 1, 2, 3, 4, 5)
    for b in (-5, -4, -3, -2, 1, 2, 3, 4, 5)
    if (a, b) not in _LESSON_FORBIDDEN_TRANSLATIONS
    and abs(a) != abs(b)
)

# Import-time Anti-Spoiler Disjointness Assertions
assert all((x, y) not in _LESSON_FORBIDDEN_POINTS and (a, b) not in _LESSON_FORBIDDEN_TRANSLATIONS for x, y, a, b in _KP1_POINT_TRANS_POOL)
assert all(
    all(v not in _LESSON_FORBIDDEN_POINTS for v in tri) and (a, b) not in _LESSON_FORBIDDEN_TRANSLATIONS
    for tri, a, b, _ in _KP1_TRI_TRANS_POOL
)
assert all(pt not in _LESSON_FORBIDDEN_POINTS for pt in _KP2_AXIS_POINT_POOL)
assert all(all(v not in _LESSON_FORBIDDEN_POINTS for v in tri) for tri, _, _ in _KP2_TRI_REFL_POOL)
assert all(pt not in _LESSON_FORBIDDEN_POINTS for pt in _KP3_DIAG_POINT_POOL)
assert all(
    (x, y) not in _LESSON_FORBIDDEN_POINTS and (axis, k) not in _LESSON_FORBIDDEN_MIRROR_K
    for x, y, axis, k in _KP3_LINE_K_POOL
)
assert all((x, y) not in _LESSON_FORBIDDEN_POINTS for x, y, _ in _KP4_DOUBLE_REFL_POOL)
assert all((x, y) not in _LESSON_FORBIDDEN_POINTS for x, y, _, _ in _KP4_GLIDE_COORD_POOL)
assert all((a, b) not in _LESSON_FORBIDDEN_TRANSLATIONS for _, a, b in _KP4_GLIDE_RULE_POOL)
assert all((a, b) not in _LESSON_FORBIDDEN_TRANSLATIONS for _, a, b in _KP4_REFL_THEN_TRANS_RULE_POOL)


# ---------------------------------------------------------------------------
# Validated Cartesian Diagram Builders (Cached & Zero-Collision)
# ---------------------------------------------------------------------------


@lru_cache(maxsize=512)
def _build_diagram_cached(
    bound: int,
    tick_step: int,
    lines_tuple: tuple[tuple[str, str, int, int, str, str], ...],
    polys_tuple: tuple[tuple[str, tuple[tuple[int, int], ...], str, str], ...],
    vecs_tuple: tuple[tuple[str, int, int, int, int, str, str, bool], ...],
    pts_tuple: tuple[tuple[str, int, int, str, bool, str, str], ...],
    alt_text: str,
) -> dict[str, Any]:
    domain = {
        "xMin": -bound,
        "xMax": bound,
        "yMin": -bound,
        "yMax": bound,
        "xStep": 1,
        "yStep": 1,
    }
    axes = _axes_cfg(tick_step)
    lines: list[dict[str, Any]] = []
    for lid, kind, p1, p2, lbl, role in lines_tuple:
        if kind == "vertical":
            lines.append(
                make_cartesian_line(
                    lid,
                    domain=domain,
                    vertical_x=p1,
                    label=lbl or None,
                    style="dashed",
                    color_role=role,  # type: ignore[arg-type]
                    arrows=True,
                )
            )
        else:
            lines.append(
                make_cartesian_line(
                    lid,
                    domain=domain,
                    slope=p1,
                    y_intercept=p2,
                    label=lbl or None,
                    style="dashed",
                    color_role=role,  # type: ignore[arg-type]
                    arrows=True,
                )
            )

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
        lines=lines,
        polygons=polygons,
        vectors=vectors,
        points=points,
        alt_text=alt_text,
    )
    errs = validate_cartesian_spec(spec)
    if errs:
        raise ValueError(f"Invalid Cartesian diagram spec in {NODE_ID}: {errs}")
    return spec


def _build_diagram(
    *,
    bound: int = 6,
    tick_step: int = 2,
    lines: list[tuple[str, str, int, int, str, str]] | None = None,
    polygons: list[tuple[str, tuple[tuple[int, int], ...], str, str]] | None = None,
    vectors: list[tuple[str, int, int, int, int, str, str, bool]] | None = None,
    points: list[tuple[str, int, int, str, bool, str, str]] | None = None,
    alt_text: str,
) -> dict[str, Any]:
    return copy.deepcopy(
        _build_diagram_cached(
            bound,
            tick_step,
            tuple(lines or ()),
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

    if task_id == "trans_point_image_coord":
        if sub_variant in ("translate_from_words", "translate_from_rule"):
            salt = 101 if sub_variant == "translate_from_words" else 107
            x, y, a, b = _pick_from_pool(_KP1_POINT_TRANS_POOL, pool_seed, rng, salt=salt)
            lbl = _POINT_LABELS[eff_s % len(_POINT_LABELS)]
            tx, ty = x + a, y + b
            return {
                "sub_variant": sub_variant,
                "point_label": lbl,
                "x": x,
                "y": y,
                "a": a,
                "b": b,
                "target_x": tx,
                "target_y": ty,
                "trap_x": x - a,
                "trap_y": y - b,
            }

        # translate_diagram_vertex
        tri, a, b, v_idx = _pick_from_pool(_KP1_TRI_TRANS_POOL, pool_seed, rng, salt=113)
        vx, vy = tri[v_idx]
        lbls = ("A", "B", "C")
        tx, ty = vx + a, vy + b
        return {
            "sub_variant": sub_variant,
            "tri": tri,
            "v_idx": v_idx,
            "point_label": lbls[v_idx],
            "x": vx,
            "y": vy,
            "a": a,
            "b": b,
            "target_x": tx,
            "target_y": ty,
            "trap_x": vx - a,
            "trap_y": vy - b,
        }

    if task_id == "trans_describe_words_mcq":
        tri, a, b, _ = _pick_from_pool(_KP1_TRI_TRANS_POOL, pool_seed, rng, salt=127)
        target_label = _shift_words_latex(a, b)
        return {
            "sub_variant": sub_variant,
            "tri": tri,
            "a": a,
            "b": b,
            "target_label": target_label,
        }

    if task_id == "refl_axis_image_coord":
        if sub_variant in ("reflect_x_axis", "reflect_y_axis"):
            axis = "x" if sub_variant == "reflect_x_axis" else "y"
            salt = 201 if axis == "x" else 207
            x, y = _pick_from_pool(_KP2_AXIS_POINT_POOL, pool_seed, rng, salt=salt)
            lbl = _POINT_LABELS[eff_s % len(_POINT_LABELS)]
            tx, ty = (x, -y) if axis == "x" else (-x, y)
            trap_x, trap_y = (-x, y) if axis == "x" else (x, -y)
            return {
                "sub_variant": sub_variant,
                "axis": axis,
                "point_label": lbl,
                "x": x,
                "y": y,
                "target_x": tx,
                "target_y": ty,
                "trap_x": trap_x,
                "trap_y": trap_y,
            }

        # reflect_triangle_vertex
        tri, axis, v_idx = _pick_from_pool(_KP2_TRI_REFL_POOL, pool_seed, rng, salt=211)
        vx, vy = tri[v_idx]
        lbls = ("A", "B", "C")
        tx, ty = (vx, -vy) if axis == "x" else (-vx, vy)
        trap_x, trap_y = (-vx, vy) if axis == "x" else (vx, -vy)
        return {
            "sub_variant": sub_variant,
            "tri": tri,
            "axis": axis,
            "v_idx": v_idx,
            "point_label": lbls[v_idx],
            "x": vx,
            "y": vy,
            "target_x": tx,
            "target_y": ty,
            "trap_x": trap_x,
            "trap_y": trap_y,
        }

    if task_id == "refl_axis_property_mcq":
        tri, axis, v_idx = _pick_from_pool(_KP2_TRI_REFL_POOL, pool_seed, rng, salt=223)
        q_style = "rule" if (eff_s % 2 == 0) else "distance"
        vx, vy = tri[v_idx]
        lbls = ("A", "B", "C")
        if q_style == "rule":
            if axis == "x":
                target_label = r"Reflection in the $x$-axis: $(x\ ;\ y) \to (x\ ;\ -y)$"
            else:
                target_label = r"Reflection in the $y$-axis: $(x\ ;\ y) \to (-x\ ;\ y)$"
        else:
            dist = abs(vy) if axis == "x" else abs(vx)
            axis_latex = "$x$-axis" if axis == "x" else "$y$-axis"
            u_word = "unit" if dist == 1 else "units"
            target_label = (
                f"Both ${lbls[v_idx]}$ and ${lbls[v_idx]}'$ lie ${dist}$ {u_word} from the {axis_latex} on opposite sides"
            )
        return {
            "sub_variant": f"axis_{q_style}",
            "tri": tri,
            "axis": axis,
            "v_idx": v_idx,
            "point_label": lbls[v_idx],
            "q_style": q_style,
            "target_label": target_label,
        }

    if task_id == "refl_diag_image_coord":
        line_kind = "y_eq_x" if sub_variant == "reflect_y_eq_x" else "y_eq_neg_x"
        salt = 307 if line_kind == "y_eq_x" else 311
        x, y = _pick_from_pool(_KP3_DIAG_POINT_POOL, pool_seed, rng, salt=salt)
        lbl = _POINT_LABELS[eff_s % len(_POINT_LABELS)]
        if line_kind == "y_eq_x":
            tx, ty = y, x
            trap_x, trap_y = -y, -x
        else:
            tx, ty = -y, -x
            trap_x, trap_y = y, x
        return {
            "sub_variant": sub_variant,
            "line_kind": line_kind,
            "point_label": lbl,
            "x": x,
            "y": y,
            "target_x": tx,
            "target_y": ty,
            "trap_x": trap_x,
            "trap_y": trap_y,
        }

    if task_id == "refl_line_k_image_coord":
        wanted_axis = "x" if sub_variant == "reflect_vert_x_k" else "y"
        sub_pool = [item for item in _KP3_LINE_K_POOL if item[2] == wanted_axis]
        salt = 317 if wanted_axis == "x" else 331
        x, y, axis, k = _pick_from_pool(sub_pool, pool_seed, rng, salt=salt)
        lbl = _POINT_LABELS[eff_s % len(_POINT_LABELS)]
        if axis == "x":
            tx, ty = 2 * k - x, y
            trap_x, trap_y = -x, y
        else:
            tx, ty = x, 2 * k - y
            trap_x, trap_y = x, -y
        return {
            "sub_variant": sub_variant,
            "axis": axis,
            "k": k,
            "point_label": lbl,
            "x": x,
            "y": y,
            "target_x": tx,
            "target_y": ty,
            "trap_x": trap_x,
            "trap_y": trap_y,
        }

    if task_id == "comb_two_step_image_coord":
        if sub_variant == "double_reflection_axes":
            x, y, seq = _pick_from_pool(_KP4_DOUBLE_REFL_POOL, pool_seed, rng, salt=401)
            lbl = _POINT_LABELS[eff_s % len(_POINT_LABELS)]
            if seq == "x_then_y":
                mid_x, mid_y = x, -y
                tx, ty = -x, -y
                trap_x, trap_y = x, -y
            elif seq == "y_then_x":
                mid_x, mid_y = -x, y
                tx, ty = -x, -y
                trap_x, trap_y = -x, y
            elif seq == "yx_then_x":
                mid_x, mid_y = y, x
                tx, ty = y, -x
                trap_x, trap_y = -y, x
            else:  # yx_then_y
                mid_x, mid_y = y, x
                tx, ty = -y, x
                trap_x, trap_y = y, -x
            return {
                "sub_variant": sub_variant,
                "seq": seq,
                "point_label": lbl,
                "x": x,
                "y": y,
                "mid_x": mid_x,
                "mid_y": mid_y,
                "target_x": tx,
                "target_y": ty,
                "trap_x": trap_x,
                "trap_y": trap_y,
            }

        # glide_reflection_coord
        x, y, mode, delta = _pick_from_pool(_KP4_GLIDE_COORD_POOL, pool_seed, rng, salt=409)
        lbl = _POINT_LABELS[eff_s % len(_POINT_LABELS)]
        if mode == "trans_x_then_refl_x":
            mid_x, mid_y = x + delta, y
            tx, ty = x + delta, -y
            trap_x, trap_y = -(x + delta), y
        elif mode == "trans_y_then_refl_y":
            mid_x, mid_y = x, y + delta
            tx, ty = -x, y + delta
            trap_x, trap_y = x, -(y + delta)
        elif mode == "refl_x_then_trans_y":
            mid_x, mid_y = x, -y
            tx, ty = x, -y + delta
            trap_x, trap_y = x, -(y + delta)
        else:  # refl_y_then_trans_x
            mid_x, mid_y = -x, y
            tx, ty = -x + delta, y
            trap_x, trap_y = -(x + delta), y
        return {
            "sub_variant": sub_variant,
            "mode": mode,
            "delta": delta,
            "point_label": lbl,
            "x": x,
            "y": y,
            "mid_x": mid_x,
            "mid_y": mid_y,
            "target_x": tx,
            "target_y": ty,
            "trap_x": trap_x,
            "trap_y": trap_y,
        }

    # comb_mapping_rule
    if sub_variant == "glide_rule_symbolic":
        mode, a, b = _pick_from_pool(_KP4_GLIDE_RULE_POOL, pool_seed, rng, salt=419)
        if mode == "trans_then_refl_x":
            expr_x = _shift_expr_x(a)
            if b == 0:
                expr_y = "-y"
            else:
                expr_y = f"-y - {b}" if b > 0 else f"-y + {abs(b)}"
        else:  # trans_then_refl_y
            if a == 0:
                expr_x = "-x"
            else:
                expr_x = f"-x - {a}" if a > 0 else f"-x + {abs(a)}"
            expr_y = _shift_expr_y(b)
        return {
            "sub_variant": sub_variant,
            "mode": mode,
            "a": a,
            "b": b,
            "expr_x": expr_x,
            "expr_y": expr_y,
        }

    mode, a, b = _pick_from_pool(_KP4_REFL_THEN_TRANS_RULE_POOL, pool_seed, rng, salt=431)
    if mode == "refl_x_then_trans":
        expr_x = _shift_expr_x(a)
        expr_y = f"-y + {b}" if b > 0 else f"-y - {abs(b)}"
    else:  # refl_y_then_trans
        expr_x = f"-x + {a}" if a > 0 else f"-x - {abs(a)}"
        expr_y = _shift_expr_y(b)
    return {
        "sub_variant": sub_variant,
        "mode": mode,
        "a": a,
        "b": b,
        "expr_x": expr_x,
        "expr_y": expr_y,
    }


def _target_key(task_id: str, params: dict[str, Any]) -> tuple[str, ...]:
    if task_id in ("trans_describe_words_mcq", "refl_axis_property_mcq"):
        return (str(params["target_label"]),)
    if task_id == "comb_mapping_rule":
        return (str(params["expr_x"]), str(params["expr_y"]))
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

    # ---- KP 1a: Translations -> image coordinates ----
    if task_id == "trans_point_image_coord":
        lbl = params["point_label"]
        x, y = int(params["x"]), int(params["y"])
        a, b = int(params["a"]), int(params["b"])
        tx, ty = int(params["target_x"]), int(params["target_y"])
        x_step = f"{x} + {a}" if a > 0 else f"{x} - {abs(a)}"
        y_step = f"{y} + {b}" if b > 0 else f"{y} - {abs(b)}"
        rule_latex = f"(x\\ ;\\ y) \\to ({_shift_expr_x(a)}\\ ;\\ {_shift_expr_y(b)})"
        words = _shift_words(a, b)

        if sv == "translate_from_words":
            pts = [
                ("pt_pre", x, y, format_sa_coord(x, y, prefix=lbl), True, "filled", "primary"),
            ]
            vecs: list[tuple[str, int, int, int, int, str, str, bool]] = []
            if is_worked_example:
                pts.append(("pt_img", tx, ty, f"{lbl}'", False, "ring", "secondary"))
                vecs.append(("vec_shift", x, y, tx, ty, "dashed", "accent", True))
            diagram = _build_diagram(
                bound=6,
                tick_step=2,
                vectors=vecs,
                points=pts,
                alt_text=f"Cartesian plane showing pre-image point {lbl}({x} ; {y}).",
            )
            prompt = (
                f"Point ${lbl}{_coord_latex(x, y)}$ is translated {words} on the Cartesian plane. "
                f"Determine the exact image coordinates ${lbl}'$ in South African $(x\\ ;\\ y)$ form."
            )
            steps = [
                f"Translate {words}: ${rule_latex}$.",
                f"$x' = {x_step}$",
                f"$x' = {tx}$",
                f"$y' = {y_step}$",
                f"$y' = {ty}$",
                f"Therefore ${lbl}'{_coord_latex(tx, ty)}$.",
            ]
        elif sv == "translate_from_rule":
            diagram = None
            prompt = (
                f"Apply the translation rule ${rule_latex}$ to point ${lbl}{_coord_latex(x, y)}$. "
                f"Write the coordinates of the image ${lbl}'$ in South African $(x\\ ;\\ y)$ form."
            )
            steps = [
                f"Substitute ${lbl}{_coord_latex(x, y)}$ into ${rule_latex}$.",
                f"$x' = {x_step}$",
                f"$x' = {tx}$",
                f"$y' = {y_step}$",
                f"$y' = {ty}$",
                f"Therefore ${lbl}'{_coord_latex(tx, ty)}$.",
            ]
        else:  # translate_diagram_vertex
            tri: tuple[tuple[int, int], tuple[int, int], tuple[int, int]] = params["tri"]
            img_tri = tuple((vx + a, vy + b) for vx, vy in tri)
            v_idx = int(params["v_idx"])
            ref_idx = (v_idx + 1) % 3
            tri_lbls = ("A", "B", "C")
            pts = [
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
                for i in range(3)
            ]
            pts.extend(
                (
                    f"img_{i}",
                    img_tri[i][0],
                    img_tri[i][1],
                    f"{tri_lbls[i]}'",
                    False,
                    "ring",
                    "secondary",
                )
                for i in range(3)
            )
            diagram = _build_diagram(
                bound=6,
                tick_step=2,
                polygons=[
                    ("poly_pre", tri, "solid", "primary"),
                    ("poly_img", img_tri, "dashed", "secondary"),
                ],
                vectors=[
                    (
                        "vec_ref",
                        tri[ref_idx][0],
                        tri[ref_idx][1],
                        img_tri[ref_idx][0],
                        img_tri[ref_idx][1],
                        "dashed",
                        "accent",
                        True,
                    ),
                ],
                points=pts,
                alt_text=(
                    f"Triangle ABC translated {words} to dashed image triangle A'B'C', "
                    f"with translation arrow shown on {tri_lbls[ref_idx]} to {tri_lbls[ref_idx]}'."
                ),
            )
            prompt = (
                f"On the Cartesian plane, $\\triangle ABC$ is translated {words} to its dashed image $\\triangle A'B'C'$. "
                f"Given ${lbl}{_coord_latex(x, y)}$, write the exact coordinates of image vertex ${lbl}'$ in $(x\\ ;\\ y)$ form."
            )
            steps = [
                f"Apply the shift {words}: ${rule_latex}$.",
                f"$x' = {x_step}$",
                f"$x' = {tx}$",
                f"$y' = {y_step}$",
                f"$y' = {ty}$",
                f"Image vertex: ${lbl}'{_coord_latex(tx, ty)}$.",
            ]

        modelled = [
            WorkedExampleStep(
                step_latex=f"$x' = {x_step}$",
                explanation_short="Apply the horizontal translation shift to the x-coordinate.",
            ),
            WorkedExampleStep(
                step_latex=f"$y' = {y_step}$",
                explanation_short="Apply the vertical translation shift to the y-coordinate and pair as (x' ; y').",
            ),
        ]
        distractor_pairs = [
            (x - a, y - b),
            (x + a, y - b),
            (x - a, y + b),
            (x + b, y + a),
            (ty, tx),
            (tx + 1, ty),
        ]
        mc_options, correct_opt = build_mc_options(
            _coord_latex(tx, ty),
            [_coord_latex(px, py) for px, py in distractor_pairs],
            rng,
            wrap_math=True,
        )
        misconceptions = {
            f"{x - a};{y - b}": "Check the direction of the shift: right adds to x, left subtracts from x, up adds to y, and down subtracts from y.",
            f"{ty};{tx}": "Write the horizontal x-coordinate first and the vertical y-coordinate second in (x ; y) form.",
            f"{x + a};{y - b}": "Check the sign of the vertical shift carefully: up adds to y and down subtracts from y.",
        }
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex="Identify whether the horizontal shift adds to or subtracts from $x$, and whether the vertical shift adds to or subtracts from $y$.",
                expected_sub_answer_exprs=[str(tx), str(ty)],
                expected_arity=2,
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex="Compute $x'$ and $y'$ separately on paper, then write the image pair in South African $(x\\ ;\\ y)$ form.",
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

    # ---- KP 1b: Describe translation in words MCQ ----
    if task_id == "trans_describe_words_mcq":
        tri = params["tri"]
        a, b = int(params["a"]), int(params["b"])
        img_tri = tuple((vx + a, vy + b) for vx, vy in tri)
        ax, ay = tri[0]
        apx, apy = img_tri[0]
        correct = params["target_label"]
        distractors = [
            _shift_words_latex(-a, -b),
            _shift_words_latex(b, a),
            _shift_words_latex(a, -b),
            _shift_words_latex(-a, b),
        ]
        mc_options, correct_opt = build_mc_options(correct, distractors, rng, wrap_math=False)
        pts = [
            ("pt_a", ax, ay, format_sa_coord(ax, ay, prefix="A"), True, "filled", "primary"),
            ("pt_b", tri[1][0], tri[1][1], "B", False, "filled", "primary"),
            ("pt_c", tri[2][0], tri[2][1], "C", False, "filled", "primary"),
            ("pt_ap", apx, apy, format_sa_coord(apx, apy, prefix="A'"), True, "ring", "secondary"),
            ("pt_bp", img_tri[1][0], img_tri[1][1], "B'", False, "ring", "secondary"),
            ("pt_cp", img_tri[2][0], img_tri[2][1], "C'", False, "ring", "secondary"),
        ]
        diagram = _build_diagram(
            bound=6,
            tick_step=2,
            polygons=[
                ("poly_pre", tri, "solid", "primary"),
                ("poly_img", img_tri, "dashed", "secondary"),
            ],
            vectors=[
                ("vec_a", ax, ay, apx, apy, "dashed", "accent", True),
            ],
            points=pts,
            alt_text=f"Solid triangle ABC translated to dashed triangle A'B'C' with arrow from A({ax} ; {ay}) to A'({apx} ; {apy}).",
        )
        prompt = (
            f"Solid $\\triangle ABC$ with $A{_coord_latex(ax, ay)}$ is translated onto its dashed image $\\triangle A'B'C'$ "
            f"with $A'{_coord_latex(apx, apy)}$. Which description states the exact translation rule in words?"
        )
        dx_expr = f"{apx} - ({ax})" if ax < 0 else f"{apx} - {ax}"
        dy_expr = f"{apy} - ({ay})" if ay < 0 else f"{apy} - {ay}"
        steps = [
            f"Horizontal change from $A$ to $A'$: $a = {dx_expr}$",
            f"$a = {a}$",
            f"Vertical change from $A$ to $A'$: $b = {dy_expr}$",
            f"$b = {b}$",
            f"Translation in words: {correct}.",
        ]
        modelled = [
            WorkedExampleStep(
                step_latex=f"Horizontal change from $A$ to $A'$: $a = {dx_expr}$",
                explanation_short="Subtract pre-image x from image x to find the horizontal shift.",
            ),
            WorkedExampleStep(
                step_latex=f"Vertical change from $A$ to $A'$: $b = {dy_expr}$",
                explanation_short="Subtract pre-image y from image y and match the direction words.",
            ),
        ]
        misconceptions = {
            opt.option_id: "Compare pre-image A to image A' in order (image minus pre-image), checking horizontal shift first and vertical shift second."
            for opt in mc_options
            if opt.option_id != correct_opt
        }
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex="Count the horizontal steps from pre-image $A$ to image $A'$ first (right is positive, left is negative).",
                expected_sub_answer_exprs=[correct_opt],
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex="Now count the vertical steps from $A$ to $A'$ (up is positive, down is negative) to match the full description.",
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
            "faded_prompt": r"$\text{Translation description}:\ \square$",
            "faded_canonical": correct_opt,
            "faded_input_type": "mcq",
            "faded_options": list(mc_options),
        }

    # ---- KP 2a: Axis reflection coordinates ----
    if task_id == "refl_axis_image_coord":
        axis = params["axis"]
        axis_name = "$x$-axis" if axis == "x" else "$y$-axis"
        rule_latex = "(x\\ ;\\ y) \\to (x\\ ;\\ -y)" if axis == "x" else "(x\\ ;\\ y) \\to (-x\\ ;\\ y)"
        lbl = params["point_label"]
        x, y = int(params["x"]), int(params["y"])
        tx, ty = int(params["target_x"]), int(params["target_y"])
        trap_x, trap_y = int(params["trap_x"]), int(params["trap_y"])

        if sv == "reflect_triangle_vertex":
            tri = params["tri"]
            img_tri = tuple((vx, -vy) if axis == "x" else (-vx, vy) for vx, vy in tri)
            v_idx = int(params["v_idx"])
            tri_lbls = ("A", "B", "C")
            pts = [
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
                for i in range(3)
            ]
            pts.extend(
                (
                    f"img_{i}",
                    img_tri[i][0],
                    img_tri[i][1],
                    f"{tri_lbls[i]}'",
                    False,
                    "ring",
                    "secondary",
                )
                for i in range(3)
            )
            diagram = _build_diagram(
                bound=5,
                tick_step=1,
                polygons=[
                    ("poly_pre", tri, "solid", "primary"),
                    ("poly_img", img_tri, "dashed", "secondary"),
                ],
                points=pts,
                alt_text=f"Triangle ABC reflected across the {axis}-axis to dashed image triangle A'B'C'.",
            )
            prompt = (
                f"Solid $\\triangle ABC$ is reflected across the {axis_name} to form its dashed image $\\triangle A'B'C'$. "
                f"Given vertex ${lbl}{_coord_latex(x, y)}$, write the exact image coordinates ${lbl}'$ in $(x\\ ;\\ y)$ form."
            )
        else:
            bound = 6 if max(abs(x), abs(y)) <= 5 else 8
            pts = [
                ("pt_pre", x, y, format_sa_coord(x, y, prefix=lbl), True, "filled", "primary"),
            ]
            if is_worked_example and max(abs(tx), abs(ty)) <= bound:
                pts.append(("pt_img", tx, ty, f"{lbl}'", False, "ring", "secondary"))
            diagram = _build_diagram(
                bound=bound,
                tick_step=2,
                points=pts,
                alt_text=f"Cartesian plane showing pre-image point {lbl}({x} ; {y}) to be reflected in the {axis}-axis.",
            )
            prompt = (
                f"Point ${lbl}{_coord_latex(x, y)}$ is reflected in the {axis_name}. "
                f"Write the exact coordinates of its image ${lbl}'$ in South African $(x\\ ;\\ y)$ form."
            )

        steps = [
            f"Reflection in the {axis_name} uses ${rule_latex}$.",
            f"$x' = {tx}$",
            f"$y' = {ty}$",
            f"Therefore ${lbl}'{_coord_latex(tx, ty)}$.",
        ]
        keep_desc = (
            f"Reflection in the {axis_name} keeps $x$ unchanged and negates $y$."
            if axis == "x"
            else f"Reflection in the {axis_name} keeps $y$ unchanged and negates $x$."
        )
        modelled = [
            WorkedExampleStep(
                step_latex=f"${rule_latex}$",
                explanation_short=keep_desc,
            ),
            WorkedExampleStep(
                step_latex=(
                    f"Keep $x' = {tx}$ and negate $y = {y}$."
                    if axis == "x"
                    else f"Negate $x = {x}$ and keep $y' = {ty}$."
                ),
                explanation_short="Check that the image lies at the same distance on the opposite side of the axis.",
            ),
        ]
        distractor_pairs = [
            (trap_x, trap_y),
            (-x, -y),
            (y, x),
            (ty, tx),
            (x, y),
        ]
        mc_options, correct_opt = build_mc_options(
            _coord_latex(tx, ty),
            [_coord_latex(px, py) for px, py in distractor_pairs],
            rng,
            wrap_math=True,
        )
        misconceptions = {
            f"{trap_x};{trap_y}": f"Check which coordinate flips: reflecting in the {axis_name} uses ${rule_latex}$.",
            f"{-x};{-y}": "Negating both coordinates is a 180-degree rotation about the origin, not a reflection in a single axis.",
            f"{ty};{tx}": "Do not swap x and y when reflecting in an axis; write the horizontal x-value first.",
        }
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex=f"When reflecting across the {axis_name}, decide which coordinate stays fixed and which coordinate changes sign.",
                expected_sub_answer_exprs=[str(tx), str(ty)],
                expected_arity=2,
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex="Check that your image point sits the exact same perpendicular distance on the opposite side of the mirror axis.",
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

    # ---- KP 2b: Axis reflection property MCQ ----
    if task_id == "refl_axis_property_mcq":
        tri = params["tri"]
        axis = params["axis"]
        v_idx = int(params["v_idx"])
        lbl = params["point_label"]
        q_style = params["q_style"]
        img_tri = tuple((vx, -vy) if axis == "x" else (-vx, vy) for vx, vy in tri)
        tri_lbls = ("A", "B", "C")
        vx, vy = tri[v_idx]
        ivx, ivy = img_tri[v_idx]

        pts = [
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
            for i in range(3)
        ]
        pts.extend(
            (
                f"img_{i}",
                img_tri[i][0],
                img_tri[i][1],
                format_sa_coord(img_tri[i][0], img_tri[i][1], prefix=f"{tri_lbls[i]}'")
                if i == v_idx
                else f"{tri_lbls[i]}'",
                i == v_idx,
                "ring",
                "secondary",
            )
            for i in range(3)
        )
        diagram = _build_diagram(
            bound=5,
            tick_step=1,
            polygons=[
                ("poly_pre", tri, "solid", "primary"),
                ("poly_img", img_tri, "dashed", "secondary"),
            ],
            points=pts,
            alt_text=f"Triangle ABC and its reflected image A'B'C' across the {axis}-axis.",
        )
        correct = params["target_label"]
        if q_style == "rule":
            all_choices = [
                r"Reflection in the $x$-axis: $(x\ ;\ y) \to (x\ ;\ -y)$",
                r"Reflection in the $y$-axis: $(x\ ;\ y) \to (-x\ ;\ y)$",
                r"Reflection in the line $y = x$: $(x\ ;\ y) \to (y\ ;\ x)$",
                r"Reflection in the line $y = -x$: $(x\ ;\ y) \to (-y\ ;\ -x)$",
            ]
            distractors = [c for c in all_choices if c != correct]
            prompt = (
                f"Study $\\triangle ABC$ and its dashed image $\\triangle A'B'C'$ showing "
                f"${lbl}{_coord_latex(vx, vy)} \\to {lbl}'{_coord_latex(ivx, ivy)}$. "
                "Which reflection and coordinate rule maps $\\triangle ABC$ onto $\\triangle A'B'C'$?"
            )
            steps = [
                f"Compare ${lbl}{_coord_latex(vx, vy)}$ with ${lbl}'{_coord_latex(ivx, ivy)}$.",
                (
                    "The $x$-coordinate stays fixed while $y$ changes sign."
                    if axis == "x"
                    else "The $y$-coordinate stays fixed while $x$ changes sign."
                ),
                f"Matching rule: {correct}.",
            ]
        else:
            dist = abs(vy) if axis == "x" else abs(vx)
            other_dist = abs(vx) if axis == "x" else abs(vy)
            axis_latex = "$x$-axis" if axis == "x" else "$y$-axis"
            other_axis_latex = "$y$-axis" if axis == "x" else "$x$-axis"
            u1 = "unit" if dist == 1 else "units"
            u2 = "unit" if other_dist == 1 else "units"
            distractors = [
                f"Both ${lbl}$ and ${lbl}'$ lie ${other_dist}$ {u2} from the {axis_latex} on opposite sides",
                f"Both ${lbl}$ and ${lbl}'$ lie ${dist}$ {u1} from the {other_axis_latex} on opposite sides",
                f"Point ${lbl}'$ lies twice as far from the {axis_latex} as point ${lbl}$",
            ]
            prompt = (
                f"Examine $\\triangle ABC$ reflected across the ${axis}$-axis onto dashed $\\triangle A'B'C'$, "
                f"with ${lbl}{_coord_latex(vx, vy)}$ and ${lbl}'{_coord_latex(ivx, ivy)}$. "
                f"Which statement accurately describes the equal-distance property for ${lbl}$ and ${lbl}'$?"
            )
            steps = [
                f"Measure the perpendicular distance from ${lbl}{_coord_latex(vx, vy)}$ to the ${axis}$-axis.",
                f"Both ${lbl}$ and ${lbl}'$ sit ${dist}$ {u1} from the ${axis}$-axis on opposite sides.",
            ]

        mc_options, correct_opt = build_mc_options(correct, distractors, rng, wrap_math=False)
        modelled = [
            WorkedExampleStep(
                step_latex=f"Compare ${lbl}{_coord_latex(vx, vy)}$ and ${lbl}'{_coord_latex(ivx, ivy)}$.",
                explanation_short="Identify which coordinate stayed fixed and which coordinate changed sign.",
            ),
            WorkedExampleStep(
                step_latex=f"Check the perpendicular distance from the ${axis}$-axis on both sides.",
                explanation_short="Match your observation to the exact reflection rule or distance statement.",
            ),
        ]
        misconceptions = {
            opt.option_id: "Check which axis acts as the mirror line and verify the perpendicular distance from each vertex to that mirror axis."
            for opt in mc_options
            if opt.option_id != correct_opt
        }
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex="Compare the coordinates of the pre-image vertex and its primed image to see which coordinate changed sign.",
                expected_sub_answer_exprs=[correct_opt],
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex="Check the perpendicular distance from the pre-image and image to the mirror axis separating the two triangles.",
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
            "faded_prompt": r"$\text{Reflection property}:\ \square$",
            "faded_canonical": correct_opt,
            "faded_input_type": "mcq",
            "faded_options": list(mc_options),
        }

    # ---- KP 3a: Diagonal reflection (y = x or y = -x) ----
    if task_id == "refl_diag_image_coord":
        line_kind = params["line_kind"]
        lbl = params["point_label"]
        x, y = int(params["x"]), int(params["y"])
        tx, ty = int(params["target_x"]), int(params["target_y"])
        trap_x, trap_y = int(params["trap_x"]), int(params["trap_y"])
        is_pos = line_kind == "y_eq_x"
        line_eq = "y = x" if is_pos else "y = -x"
        rule_latex = "(x\\ ;\\ y) \\to (y\\ ;\\ x)" if is_pos else "(x\\ ;\\ y) \\to (-y\\ ;\\ -x)"

        pts = [
            ("pt_pre", x, y, format_sa_coord(x, y, prefix=lbl), True, "filled", "primary"),
        ]
        if is_worked_example:
            pts.append(("pt_img", tx, ty, f"{lbl}'", False, "ring", "secondary"))
        diagram = _build_diagram(
            bound=6,
            tick_step=2,
            lines=[
                ("mirror_diag", "slope", 1 if is_pos else -1, 0, line_eq, "accent"),
            ],
            points=pts,
            alt_text=f"Cartesian plane showing point {lbl}({x} ; {y}) and the dashed diagonal mirror line {line_eq}.",
        )
        prompt = (
            f"Point ${lbl}{_coord_latex(x, y)}$ is reflected in the dashed diagonal mirror line ${line_eq}$. "
            f"Write the exact coordinates of its image ${lbl}'$ in South African $(x\\ ;\\ y)$ form."
        )
        steps = [
            f"Reflection in ${line_eq}$ uses ${rule_latex}$.",
            f"$x' = {tx}$",
            f"$y' = {ty}$",
            f"Therefore ${lbl}'{_coord_latex(tx, ty)}$.",
        ]
        modelled = [
            WorkedExampleStep(
                step_latex=f"${rule_latex}$",
                explanation_short=(
                    "Reflection in y = x swaps the x- and y-coordinates."
                    if is_pos
                    else "Reflection in y = -x swaps both coordinates and negates each one."
                ),
            ),
            WorkedExampleStep(
                step_latex=(
                    f"Swap $x = {x}$ and $y = {y}$ into the image pair."
                    if is_pos
                    else f"Swap $x = {x}$ and $y = {y}$ and change both signs."
                ),
                explanation_short="Write the final image coordinates in (x' ; y') form.",
            ),
        ]
        distractor_pairs = [
            (trap_x, trap_y),
            (-x, -y),
            (x, -y),
            (-x, y),
            (y, -x),
            (-y, x),
        ]
        mc_options, correct_opt = build_mc_options(
            _coord_latex(tx, ty),
            [_coord_latex(px, py) for px, py in distractor_pairs],
            rng,
            wrap_math=True,
        )
        misconceptions = {
            f"{trap_x};{trap_y}": f"Check the sign rule carefully: reflection in ${line_eq}$ uses ${rule_latex}$.",
            f"{-x};{-y}": "Remember to swap the positions of x and y when reflecting in a diagonal mirror line.",
            f"{x};{-y}": f"That reflects in the x-axis rather than the diagonal line ${line_eq}$.",
        }
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex=f"Recall the diagonal mirror rule for ${line_eq}$: do the coordinates swap only, or swap and negate?",
                expected_sub_answer_exprs=[str(tx), str(ty)],
                expected_arity=2,
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex="Substitute $x$ and $y$ carefully into the diagonal reflection rule and write $(x'\\ ;\\ y')$.",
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

    # ---- KP 3b: Vertical x = k or Horizontal y = k reflection ----
    if task_id == "refl_line_k_image_coord":
        axis = params["axis"]
        k = int(params["k"])
        lbl = params["point_label"]
        x, y = int(params["x"]), int(params["y"])
        tx, ty = int(params["target_x"]), int(params["target_y"])
        trap_x, trap_y = int(params["trap_x"]), int(params["trap_y"])

        line_eq = f"x = {k}" if axis == "x" else f"y = {k}"
        line_desc = "vertical" if axis == "x" else "horizontal"
        dist = abs(x - k) if axis == "x" else abs(y - k)
        line_entry = (
            ("mirror_k", "vertical", k, 0, line_eq, "accent")
            if axis == "x"
            else ("mirror_k", "slope", 0, k, line_eq, "accent")
        )
        pts = [
            ("pt_pre", x, y, format_sa_coord(x, y, prefix=lbl), True, "filled", "primary"),
        ]
        if is_worked_example:
            pts.append(("pt_img", tx, ty, f"{lbl}'", False, "ring", "secondary"))
        diagram = _build_diagram(
            bound=6,
            tick_step=2,
            lines=[line_entry],
            points=pts,
            alt_text=f"Cartesian plane showing point {lbl}({x} ; {y}) and the dashed {line_desc} mirror line {line_eq}.",
        )
        prompt = (
            f"Point ${lbl}{_coord_latex(x, y)}$ is reflected in the dashed {line_desc} mirror line ${line_eq}$. "
            f"Using equal perpendicular distance to the mirror line, find ${lbl}'$ in $(x\\ ;\\ y)$ form."
        )
        if axis == "x":
            calc_expr = f"2({k}) - ({x})" if x < 0 else f"2({k}) - {x}"
            steps = [
                f"Across vertical mirror ${line_eq}$, keep the $y$-coordinate fixed.",
                f"$y' = {y}$",
                f"Horizontal distance to ${line_eq}$ is ${dist}$ units.",
                f"$x' = {calc_expr}$",
                f"$x' = {tx}$",
                f"Therefore ${lbl}'{_coord_latex(tx, ty)}$.",
            ]
            modelled = [
                WorkedExampleStep(
                    step_latex=f"Across vertical line ${line_eq}$, keep the $y$-coordinate fixed.",
                    explanation_short="Reflecting across a vertical mirror line only changes the x-coordinate.",
                ),
                WorkedExampleStep(
                    step_latex=f"$x' = {calc_expr}$",
                    explanation_short="Place the image the same horizontal distance on the opposite side of x = k.",
                ),
            ]
            distractor_pairs = [(trap_x, trap_y), (x, 2 * k - y), (x + dist, y), (x - dist, y), (ty, tx)]
        else:
            calc_expr = f"2({k}) - ({y})" if y < 0 else f"2({k}) - {y}"
            steps = [
                f"Across horizontal mirror ${line_eq}$, keep the $x$-coordinate fixed.",
                f"$x' = {x}$",
                f"Vertical distance to ${line_eq}$ is ${dist}$ units.",
                f"$y' = {calc_expr}$",
                f"$y' = {ty}$",
                f"Therefore ${lbl}'{_coord_latex(tx, ty)}$.",
            ]
            modelled = [
                WorkedExampleStep(
                    step_latex=f"Across horizontal line ${line_eq}$, keep the $x$-coordinate fixed.",
                    explanation_short="Reflecting across a horizontal mirror line only changes the y-coordinate.",
                ),
                WorkedExampleStep(
                    step_latex=f"$y' = {calc_expr}$",
                    explanation_short="Place the image the same vertical distance on the opposite side of y = k.",
                ),
            ]
            distractor_pairs = [(trap_x, trap_y), (2 * k - x, y), (x, y + dist), (x, y - dist), (ty, tx)]

        mc_options, correct_opt = build_mc_options(
            _coord_latex(tx, ty),
            [_coord_latex(px, py) for px, py in distractor_pairs],
            rng,
            wrap_math=True,
        )
        misconceptions = {
            f"{trap_x};{trap_y}": f"That reflects in the axis rather than ${line_eq}$. Count the perpendicular distance from ${lbl}$ to ${line_eq}$.",
            f"{ty};{tx}": "Write the horizontal x-coordinate first and vertical y-coordinate second in (x ; y) form.",
        }
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex=f"Identify which coordinate stays fixed across the {line_desc} line ${line_eq}$, then measure the perpendicular distance to ${line_eq}$.",
                expected_sub_answer_exprs=[str(tx), str(ty)],
                expected_arity=2,
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex=f"Step that exact same distance onto the opposite side of ${line_eq}$ (or apply $2k - \\text{{coord}}$) and write $(x'\\ ;\\ y')$.",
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

    # ---- KP 4a: Combined two-step rigid transformations -> coordinates ----
    if task_id == "comb_two_step_image_coord":
        lbl = params["point_label"]
        x, y = int(params["x"]), int(params["y"])
        mid_x, mid_y = int(params["mid_x"]), int(params["mid_y"])
        tx, ty = int(params["target_x"]), int(params["target_y"])
        trap_x, trap_y = int(params["trap_x"]), int(params["trap_y"])

        if sv == "double_reflection_axes":
            seq = params["seq"]
            seq_desc = {
                "x_then_y": ("the $x$-axis", "the $y$-axis"),
                "y_then_x": ("the $y$-axis", "the $x$-axis"),
                "yx_then_x": ("the line $y = x$", "the $x$-axis"),
                "yx_then_y": ("the line $y = x$", "the $y$-axis"),
            }[seq]
            step1_desc, step2_desc = seq_desc
            lines_d = (
                [("mirror_yx", "slope", 1, 0, "y = x", "accent")]
                if seq.startswith("yx_")
                else []
            )
            pts = [
                ("pt_pre", x, y, format_sa_coord(x, y, prefix=lbl), True, "filled", "primary"),
            ]
            if is_worked_example:
                pts.append(("pt_mid", mid_x, mid_y, f"{lbl}'", False, "hollow", "accent"))
            diagram = _build_diagram(
                bound=6,
                tick_step=2,
                lines=lines_d,
                points=pts,
                alt_text=f"Cartesian plane showing pre-image point {lbl}({x} ; {y}) for a two-step reflection.",
            )
            prompt = (
                f"Point ${lbl}{_coord_latex(x, y)}$ is first reflected in {step1_desc} to form ${lbl}'$, "
                f"and then ${lbl}'$ is reflected in {step2_desc} to form ${lbl}''$. "
                f"Write the final image coordinates ${lbl}''$ in South African $(x\\ ;\\ y)$ form."
            )
            steps = [
                f"First reflect ${lbl}{_coord_latex(x, y)}$ in {step1_desc}: ${lbl}'{_coord_latex(mid_x, mid_y)}$.",
                f"Next reflect ${lbl}'{_coord_latex(mid_x, mid_y)}$ in {step2_desc}.",
                f"$x'' = {tx}$",
                f"$y'' = {ty}$",
                f"Final image: ${lbl}''{_coord_latex(tx, ty)}$.",
            ]
            modelled = [
                WorkedExampleStep(
                    step_latex=f"First reflection in {step1_desc}: ${lbl}'{_coord_latex(mid_x, mid_y)}$.",
                    explanation_short="Find the intermediate image after the first reflection.",
                ),
                WorkedExampleStep(
                    step_latex=f"Now reflect ${lbl}'{_coord_latex(mid_x, mid_y)}$ in {step2_desc}.",
                    explanation_short="Apply the second reflection to the intermediate image coordinates.",
                ),
            ]
        else:  # glide_reflection_coord
            mode = params["mode"]
            delta = int(params["delta"])
            if mode == "trans_x_then_refl_x":
                s1 = f"translated {_single_axis_shift_words('x', delta)}"
                s2 = "reflected in the $x$-axis"
            elif mode == "trans_y_then_refl_y":
                s1 = f"translated {_single_axis_shift_words('y', delta)}"
                s2 = "reflected in the $y$-axis"
            elif mode == "refl_x_then_trans_y":
                s1 = "reflected in the $x$-axis"
                s2 = f"translated {_single_axis_shift_words('y', delta)}"
            else:
                s1 = "reflected in the $y$-axis"
                s2 = f"translated {_single_axis_shift_words('x', delta)}"

            pts = [
                ("pt_pre", x, y, format_sa_coord(x, y, prefix=lbl), True, "filled", "primary"),
            ]
            vecs: list[tuple[str, int, int, int, int, str, str, bool]] = []
            if is_worked_example:
                pts.append(("pt_mid", mid_x, mid_y, f"{lbl}'", False, "hollow", "accent"))
                vecs.append(("vec_s1", x, y, mid_x, mid_y, "dashed", "accent", True))
            diagram = _build_diagram(
                bound=6,
                tick_step=2,
                vectors=vecs,
                points=pts,
                alt_text=f"Cartesian plane showing pre-image point {lbl}({x} ; {y}) for a glide reflection.",
            )
            prompt = (
                f"Point ${lbl}{_coord_latex(x, y)}$ is first {s1} to obtain ${lbl}'$, "
                f"and then ${lbl}'$ is {s2} to obtain ${lbl}''$. "
                f"Calculate the final coordinates ${lbl}''$ in South African $(x\\ ;\\ y)$ form."
            )
            steps = [
                f"First step ({s1}): ${lbl}'{_coord_latex(mid_x, mid_y)}$.",
                f"Second step ({s2}) applied to ${lbl}'{_coord_latex(mid_x, mid_y)}$.",
                f"$x'' = {tx}$",
                f"$y'' = {ty}$",
                f"Final image: ${lbl}''{_coord_latex(tx, ty)}$.",
            ]
            modelled = [
                WorkedExampleStep(
                    step_latex=f"Apply Step 1 ({s1}): ${lbl}'{_coord_latex(mid_x, mid_y)}$.",
                    explanation_short="Calculate the intermediate coordinates after the first transformation.",
                ),
                WorkedExampleStep(
                    step_latex=f"Apply Step 2 ({s2}) to ${lbl}'{_coord_latex(mid_x, mid_y)}$.",
                    explanation_short="Apply the second transformation to the intermediate image (not to the original point).",
                ),
            ]

        distractor_pairs = [
            (trap_x, trap_y),
            (mid_x, mid_y),
            (ty, tx),
            (-tx, ty),
            (tx, -ty),
        ]
        mc_options, correct_opt = build_mc_options(
            _coord_latex(tx, ty),
            [_coord_latex(px, py) for px, py in distractor_pairs],
            rng,
            wrap_math=True,
        )
        misconceptions = {
            f"{mid_x};{mid_y}": "That is only the intermediate image after the first step. Remember to apply the second transformation too.",
            f"{trap_x};{trap_y}": "Check the order and signs of the two steps carefully: apply Step 2 directly to the intermediate image.",
            f"{ty};{tx}": "Write the horizontal x-coordinate first and the vertical y-coordinate second in (x ; y) form.",
        }
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex="Apply only the first transformation to find the intermediate image coordinates $(x'\\ ;\\ y')$ first.",
                expected_sub_answer_exprs=[str(tx), str(ty)],
                expected_arity=2,
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex="Now apply the second transformation directly to your intermediate image $(x'\\ ;\\ y')$ to obtain $(x''\\ ;\\ y'')$.",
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
            "faded_prompt": r"$\text{Final image coordinates}:\ \square$",
            "faded_canonical": format_sa_coord(tx, ty),
            "faded_input_type": "coordinate",
            "faded_options": None,
        }

    # ---- KP 4b: Combined symbolic mapping rule ----
    mode = params["mode"]
    a, b = int(params["a"]), int(params["b"])
    expr_x, expr_y = params["expr_x"], params["expr_y"]

    if mode == "trans_then_refl_x":
        shift_desc = (
            _single_axis_shift_words("x", a) if b == 0 else _shift_words(a, b)
        )
        mid_x, mid_y = _shift_expr_x(a), _shift_expr_y(b)
        prompt = (
            f"A general point $(x\\ ;\\ y)$ is first translated {shift_desc} and then reflected in the $x$-axis. "
            "Write the single combined coordinate mapping rule in $(x\\ ;\\ y) \\to (x''\\ ;\\ y'')$ form."
        )
        step1_txt = f"After translation: $(x'\\ ;\\ y')$ is $({mid_x}\\ ;\\ {mid_y})$."
        step2_txt = "Reflect in the $x$-axis by negating the entire $y'$-expression."
        trap_rules = [
            f"({mid_x} ; {mid_y})",
            f"(-{mid_x} ; {mid_y})" if a == 0 else f"(-x + {a} ; {mid_y})",
            f"({mid_x} ; -y + {b})" if b > 0 else f"({mid_x} ; -y - {abs(b)})",
            f"({expr_y} ; {expr_x})",
        ]
    elif mode == "trans_then_refl_y":
        shift_desc = (
            _single_axis_shift_words("y", b) if a == 0 else _shift_words(a, b)
        )
        mid_x, mid_y = _shift_expr_x(a), _shift_expr_y(b)
        prompt = (
            f"A general point $(x\\ ;\\ y)$ is first translated {shift_desc} and then reflected in the $y$-axis. "
            "Write the single combined coordinate mapping rule in $(x\\ ;\\ y) \\to (x''\\ ;\\ y'')$ form."
        )
        step1_txt = f"After translation: $(x'\\ ;\\ y')$ is $({mid_x}\\ ;\\ {mid_y})$."
        step2_txt = "Reflect in the $y$-axis by negating the entire $x'$-expression."
        trap_rules = [
            f"({mid_x} ; {mid_y})",
            f"(-x + {a} ; {mid_y})" if a > 0 else f"(-x - {abs(a)} ; {mid_y})",
            f"({mid_x} ; -y)",
            f"({expr_y} ; {expr_x})",
        ]
    elif mode == "refl_x_then_trans":
        shift_desc = _shift_words(a, b)
        mid_x, mid_y = "x", "-y"
        prompt = (
            f"A general point $(x\\ ;\\ y)$ is first reflected in the $x$-axis and then translated {shift_desc}. "
            "Write the single combined coordinate mapping rule in $(x\\ ;\\ y) \\to (x''\\ ;\\ y'')$ form."
        )
        step1_txt = "After reflecting in the $x$-axis: $(x'\\ ;\\ y')$ is $(x\\ ;\\ -y)$."
        step2_txt = f"Then translate {shift_desc} on $(x\\ ;\\ -y)$."
        trap_rules = [
            f"({expr_x} ; -y - {b})" if b > 0 else f"({expr_x} ; -y + {abs(b)})",
            f"(-x + {a} ; {_shift_expr_y(b)})" if a > 0 else f"(-x - {abs(a)} ; {_shift_expr_y(b)})",
            f"({_shift_expr_x(a)} ; {_shift_expr_y(b)})",
            f"({expr_y} ; {expr_x})",
        ]
    else:  # refl_y_then_trans
        shift_desc = _shift_words(a, b)
        mid_x, mid_y = "-x", "y"
        prompt = (
            f"A general point $(x\\ ;\\ y)$ is first reflected in the $y$-axis and then translated {shift_desc}. "
            "Write the single combined coordinate mapping rule in $(x\\ ;\\ y) \\to (x''\\ ;\\ y'')$ form."
        )
        step1_txt = "After reflecting in the $y$-axis: $(x'\\ ;\\ y')$ is $(-x\\ ;\\ y)$."
        step2_txt = f"Then translate {shift_desc} on $(-x\\ ;\\ y)$."
        trap_rules = [
            f"(-x - {a} ; {expr_y})" if a > 0 else f"(-x + {abs(a)} ; {expr_y})",
            f"({_shift_expr_x(a)} ; -y + {b})" if b > 0 else f"({_shift_expr_x(a)} ; -y - {abs(b)})",
            f"({_shift_expr_x(a)} ; {_shift_expr_y(b)})",
            f"({expr_y} ; {expr_x})",
        ]

    rule_full_latex = f"(x\\ ;\\ y) \\to ({expr_x}\\ ;\\ {expr_y})"
    steps = [
        step1_txt,
        step2_txt,
        f"Combined rule: ${rule_full_latex}$.",
    ]
    modelled = [
        WorkedExampleStep(
            step_latex=step1_txt,
            explanation_short="Apply the first transformation to a general point (x ; y).",
        ),
        WorkedExampleStep(
            step_latex=step2_txt,
            explanation_short="Apply the second transformation to the intermediate expression and simplify.",
        ),
    ]
    distractor_latex = [
        f"(x\\ ;\\ y) \\to {r.replace(';', '\\ ;\\ ')}" for r in trap_rules
    ]
    mc_options, correct_opt = build_mc_options(
        rule_full_latex,
        distractor_latex,
        rng,
        wrap_math=True,
    )
    misconceptions = {
        f"{mid_x};{mid_y}": "That only represents the first transformation. Apply the second step to obtain the combined rule.",
        f"{expr_y};{expr_x}": "Check the coordinate order: keep the x-image expression first and the y-image expression second.",
    }
    socratic = [
        SocraticStepServerOnly(
            step_index=0,
            hint_sa_latex="Write the intermediate pair $(x'\\ ;\\ y')$ after the first transformation before applying the second step.",
            expected_sub_answer_exprs=[expr_x, expr_y],
            expected_arity=2,
        ),
        SocraticStepServerOnly(
            step_index=1,
            hint_sa_latex="Watch brackets carefully when reflecting after a translation: negating $(y + b)$ negates both $y$ and $b$.",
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
        "faded_prompt": r"$\text{Image expression } (x''\ ;\ y''):\ \square$",
        "faded_canonical": f"({expr_x} ; {expr_y})",
        "faded_input_type": "coordinate",
        "faded_options": None,
    }


def _sample_distinct_we_params(
    task_id: str,
    sub_variant: str,
    kp_level: int,
    seed: int | None,
    active_params: dict[str, Any],
    active_key: tuple[str, ...],
) -> dict[str, Any]:
    for attempt in range(1, 50):
        cand_seed = (seed + attempt * 7 + 5) if seed is not None else None
        cand_rng = make_rng(NODE_ID, kp_level, cand_seed, salt=701 + attempt)
        cand = _sample_params(task_id, sub_variant, cand_seed, cand_rng)
        if cand != active_params and _target_key(task_id, cand) != active_key:
            return cand
    return _sample_params(task_id, sub_variant, None, make_rng(NODE_ID, kp_level, seed, salt=997))


@register_node_generator(NODE_ID)
class TranslationsReflectionsCartesianGenerator(QuestionGenerator):
    """Atomic micro-generator for gr9_ssg_011: Translations and Reflections on the Cartesian Plane."""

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
            if "target_x" in params and "target_y" in params:
                tx, ty = int(params["target_x"]), int(params["target_y"])
                for cand_k in (f"{tx + 1};{ty}", f"{tx};{ty + 1}", f"{tx - 1};{ty}"):
                    if len(misconceptions) >= 2:
                        break
                    if cand_k != canon_joined and cand_k not in misconceptions:
                        misconceptions[cand_k] = (
                            "Check both the horizontal x-coordinate (first) and vertical y-coordinate (second) carefully."
                        )

        seed_params_safe: dict[str, Any] = {
            "target_x": None,
            "target_y": None,
            "trap_x": None,
            "trap_y": None,
        }
        for k, v in params.items():
            if k == "tri":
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
            expect_integer=False,
            diagram_spec=rendered["diagram"],
        )
