"""Standalone micro-generator for gr9_pfa_014: Plotting Coordinates From Tables on the Cartesian Plane.

Wave 6 Entry Bridge Node using the Stage 0 deterministic Cartesian Plane Renderer
(``kind: "cartesian"`` v1.0) across a 4-KP Grade 9 CAPS mastery progression:
  - KP 1: Reading coordinates across all four quadrants, the x- and y-axes, and the origin in SA (x ; y) form
  - KP 2: From input–output tables (domain & range) to missing y-values and ordered pairs (x ; y)
  - KP 3: Connecting plotted points on a Cartesian plane with tables & equations (reading missing table
          values, reading exact (x ; y) for a given domain x, and identifying labelled point A/B/C/D)
  - KP 4: Checking whether a point lies on a line (missing coordinate k) and translating points on the
          Cartesian plane (MOTS / HOTS)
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
        "**Reading Coordinates on the Cartesian Plane:**\n"
        "1. Always start at the origin $O(0\\ ;\\ 0)$ and move **horizontally ($x$-value) first**, then **vertically ($y$-value) second**.\n"
        "2. Points on the $x$-axis have $y = 0$, written $(a\\ ;\\ 0)$; points on the $y$-axis have $x = 0$, written $(0\\ ;\\ b)$.\n"
        "3. Write coordinates in South African semicolon form $(x\\ ;\\ y)$ — never swap $(x\\ ;\\ y)$ into $(y\\ ;\\ x)$."
    ),
    2: (
        "**From Input–Output Tables to Ordered Pairs $(x\\ ;\\ y)$:**\n"
        "1. Each column links a **domain input ($x$)** in the top row to a **range output ($y$)** in the bottom row.\n"
        "2. Substitute the given $x$-value into the linear rule (using brackets for negative inputs) and calculate $y$ with one equals sign per line.\n"
        "3. Pair the horizontal input first and the vertical output second as $(x\\ ;\\ y)$."
    ),
    3: (
        "**Connecting Plotted Points, Tables, and Equations:**\n"
        "1. Locate the given domain value $x$ on the horizontal $x$-axis.\n"
        "2. Move vertically to the plotted point and read its vertical $y$-value on the $y$-axis.\n"
        "3. Always check that $x$ (horizontal) matches the top table row and $y$ (vertical) matches the bottom table row."
    ),
    4: (
        "**Points on a Line and Cartesian Translations:**\n"
        "1. A point $(x\\ ;\\ y)$ lies on a straight line $y = mx + c$ when substituting $x$ and $y$ makes both sides equal.\n"
        "2. To find a missing coordinate $k$, substitute the known coordinate into the equation and solve with one equals sign per line.\n"
        "3. For a translation, add horizontal shifts to $x$ (right $+$, left $-$) and vertical shifts to $y$ (up $+$, down $-$)."
    ),
}

_TIER_SLOTS: dict[int, list[tuple[str, str]]] = {
    1: [
        ("pfa_read_coords_all_quadrants", "quadrant_point"),
        ("pfa_read_coords_all_quadrants", "axis_or_origin_point"),
    ],
    2: [
        ("pfa_table_to_ordered_pair", "table_missing_y_int"),
        ("pfa_table_to_ordered_pair", "table_to_ordered_pair"),
        ("pfa_table_to_ordered_pair", "table_missing_y_half"),
    ],
    3: [
        ("pfa_read_table_from_graph", "graph_missing_table_y"),
        ("pfa_read_table_from_graph", "graph_coord_for_domain_x"),
        ("pfa_identify_plotted_point", "match_table_entry_to_letter"),
    ],
    4: [
        ("pfa_point_on_line_and_translation", "missing_x_on_line"),
        ("pfa_point_on_line_and_translation", "missing_y_on_line"),
        ("pfa_point_on_line_and_translation", "translate_point_on_plane"),
    ],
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
# Precomputed Deterministic Parameter Pools (Zero Collisions / Non-Degenerate)
# ---------------------------------------------------------------------------

def _build_kp1_quadrant_pool() -> list[tuple[tuple[int, int], tuple[int, int], tuple[int, int], int]]:
    """Triples of well-separated points (A, B, C) across quadrants with target_idx in {0, 1, 2}."""
    quad_pts: dict[int, list[tuple[int, int]]] = {1: [], 2: [], 3: [], 4: []}
    for x in (-4, -3, -2, -1, 1, 2, 3, 4):
        for y in (-4, -3, -2, -1, 1, 2, 3, 4):
            if abs(x) == abs(y):
                continue
            if x == -3 and y == 2:
                continue  # Reserve lesson.md Worked Example 1 point A(-3 ; 2)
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

# KP 2 pools: (m, c, xs, missing_idx)
_KP2_INT_POOL: list[tuple[int, int, tuple[int, int, int, int], int]] = [
    (m, c, xs, miss_idx)
    for m in (-3, -2, -1, 1, 2, 3)
    for c in (-4, -3, -2, -1, 1, 2, 3, 4)
    if not (m == 2 and c == -1)  # Reserve lesson.md Worked Example 2
    for xs in ((-2, -1, 0, 1), (-1, 0, 1, 2), (-2, 0, 1, 2), (-1, 0, 2, 3))
    for miss_idx in (0, 1, 2, 3)
    if all(-10 <= m * x + c <= 10 for x in xs)
    and xs[miss_idx] != m * xs[miss_idx] + c  # Ensure x != y so swapped (y ; x) is distinguishable
]

_KP2_HALF_POOL: list[tuple[Decimal, int, tuple[int, int, int, int], int]] = [
    (m_dec, c, xs, miss_idx)
    for m_dec in (dec("-1.5"), dec("-0.5"), dec("0.5"), dec("1.5"))
    for c in (-3, -2, -1, 1, 2, 3)
    for xs in ((-3, -1, 0, 2), (-2, -1, 0, 3), (-3, 0, 1, 2), (-2, 0, 1, 3))
    for miss_idx in (0, 1, 2, 3)
    if (m_dec * dec(xs[miss_idx]) + dec(c)) != int(m_dec * dec(xs[miss_idx]) + dec(c))
    and abs(m_dec * dec(xs[miss_idx]) + dec(c)) <= dec("8")
]

# KP 3a/3b pool: collinear points cleanly inside [-5, 5] x [-5, 5] with 4 integer points
def _build_kp3_line_pool() -> list[tuple[int, int, tuple[int, int, int, int], int]]:
    pool: list[tuple[int, int, tuple[int, int, int, int], int]] = []
    for m in (-2, -1, 1, 2):
        for c in (-3, -2, -1, 0, 1, 2, 3):
            if m == -1 and c == 2:
                continue  # Reserve lesson.md Worked Example 3
            valid_xs = [x for x in range(-4, 5) if -4 <= m * x + c <= 4]
            if len(valid_xs) < 4:
                continue
            # Pick 4 well-spaced x-values (prefer stride 2 if possible, else consecutive)
            if len(valid_xs) >= 7:
                xs_choice = (valid_xs[0], valid_xs[2], valid_xs[4], valid_xs[6])
            else:
                start = (len(valid_xs) - 4) // 2
                xs_choice = tuple(valid_xs[start : start + 4])  # type: ignore[assignment]
            for target_idx in range(4):
                tx = xs_choice[target_idx]
                ty = m * tx + c
                if tx != ty:
                    pool.append((m, c, xs_choice, target_idx))
    return pool


_KP3_LINE_POOL = _build_kp3_line_pool()

# KP 3c pool: (tx, ty) with |tx| != |ty|, tx != 0, ty != 0, and min distance >= 2 between all 4
# of (tx, ty), (ty, tx), (-tx, ty), (tx, -ty).
_KP3_MATCH_POOL: list[tuple[int, int, int]] = [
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

# KP 4 pools
_KP4_MISSING_X_POOL: list[tuple[int, int, Decimal, Decimal]] = []
for _m in (-4, -3, -2, -1, 1, 2, 3, 4):
    for _c in (-6, -5, -4, -3, -2, -1, 1, 2, 3, 4, 5, 6):
        if _m == 2 and _c == -1:
            continue  # Reserve lesson.md Worked Example 4A
        for _k2 in range(-10, 11):
            if _k2 == 0:
                continue
            _k = dec(_k2) / dec(2)
            _y = dec(_m) * _k + dec(_c)
            if _y == int(_y) and -12 <= int(_y) <= 12 and _k != _y:
                _KP4_MISSING_X_POOL.append((_m, _c, _k, _y))

_KP4_MISSING_Y_POOL: list[tuple[Decimal, int, int, Decimal]] = []
for _m_dec in (dec("-3"), dec("-2"), dec("-1.5"), dec("-0.5"), dec("0.5"), dec("1.5"), dec("2"), dec("3")):
    for _c in (-5, -4, -3, -2, -1, 1, 2, 3, 4, 5):
        for _x in (-4, -3, -2, -1, 1, 2, 3, 4):
            _y = _m_dec * dec(_x) + dec(_c)
            if abs(_y) <= dec("12") and _y != dec(_x):
                _KP4_MISSING_Y_POOL.append((_m_dec, _c, _x, _y))

_KP4_TRANSLATE_POOL: list[tuple[int, int, int, int]] = [
    (x0, y0, dx, dy)
    for x0 in (-4, -3, -2, -1, 1, 2, 3, 4)
    for y0 in (-4, -3, -2, -1, 1, 2, 3, 4)
    for dx in (-5, -4, -3, -2, 2, 3, 4, 5)
    for dy in (-5, -4, -3, -2, 2, 3, 4, 5)
    if -4 <= x0 + dx <= 4
    and -4 <= y0 + dy <= 4
    and (x0 + dx) != (y0 + dy)
    and abs(dx) != abs(dy)
    and _dist_sq((x0, y0), (x0 + dx, y0 + dy)) >= 13
    and not (x0 == -2 and y0 == 3 and dx == 4 and dy == -5)  # Reserve lesson.md Worked Example 4B
]


# ---------------------------------------------------------------------------
# Validated Cartesian Diagram Builders (Cached & Zero-Collision)
# ---------------------------------------------------------------------------


@lru_cache(maxsize=512)
def _build_points_diagram_cached(
    points_tuple: tuple[tuple[str, int, int, str, bool, str], ...],
    line_spec_tuple: tuple[int, int, str, str] | None,
    alt_text: str,
) -> dict[str, Any]:
    """Build and validate a ``kind='cartesian'`` diagram on ``[-5, 5] x [-5, 5]``."""
    domain = {"xMin": -5, "xMax": 5, "yMin": -5, "yMax": 5, "xStep": 1, "yStep": 1}
    axes = _make_axes_config(x_tick_step=1, y_tick_step=1)

    lines: list[dict[str, Any]] = []
    if line_spec_tuple is not None:
        slope, y_int, line_label, line_style = line_spec_tuple
        lines.append(
            make_cartesian_line(
                "line_main",
                domain=domain,
                slope=slope,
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
    line_spec: tuple[int, int, str, str] | None = None,
    alt_text: str,
) -> dict[str, Any]:
    return copy.deepcopy(
        _build_points_diagram_cached(tuple(points), line_spec, alt_text)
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

    if task_id == "pfa_table_to_ordered_pair":
        if sub_variant == "table_missing_y_half":
            m_dec, c, xs, miss_idx = _pick_from_pool(_KP2_HALF_POOL, seed, rng, salt=211)
            ys_full = [m_dec * dec(x) + dec(c) for x in xs]
            tx = xs[miss_idx]
            ty = ys_full[miss_idx]
            return {
                "sub_variant": sub_variant,
                "m": m_dec,
                "c": c,
                "xs": list(xs),
                "ys_full": ys_full,
                "miss_idx": miss_idx,
                "target_x": dec(tx),
                "target_y": ty,
                "ans_dec": ty,
                "ans_display": _sa_plain_num(ty),
                "eq_display": format_sa_linear_equation(slope=m_dec, y_intercept=c),
            }

        salt = 201 if sub_variant == "table_missing_y_int" else 207
        m, c, xs, miss_idx = _pick_from_pool(_KP2_INT_POOL, seed, rng, salt=salt)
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
            "eq_display": format_sa_linear_equation(slope=m, y_intercept=c),
        }

    if task_id == "pfa_read_table_from_graph":
        salt = 301 if sub_variant == "graph_missing_table_y" else 307
        m, c, xs, target_idx = _pick_from_pool(_KP3_LINE_POOL, seed, rng, salt=salt)
        ys_full = [m * x + c for x in xs]
        tx = xs[target_idx]
        ty = ys_full[target_idx]
        return {
            "sub_variant": sub_variant,
            "m": m,
            "c": c,
            "xs": list(xs),
            "ys_full": ys_full,
            "target_idx": target_idx,
            "target_x": tx,
            "target_y": ty,
            "ans_dec": dec(ty),
            "ans_display": _sa_plain_num(ty),
            "eq_display": format_sa_linear_equation(slope=m, y_intercept=c),
        }

    if task_id == "pfa_identify_plotted_point":
        tx, ty, perm_idx = _pick_from_pool(_KP3_MATCH_POOL, seed, rng, salt=313)
        raw_pts = [(tx, ty), (ty, tx), (-tx, ty), (tx, -ty)]
        # Deterministic rotation based on perm_idx so A, B, C, D are equally balanced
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

    # KP 4: pfa_point_on_line_and_translation
    if sub_variant == "missing_x_on_line":
        m, c, k_dec, y_dec = _pick_from_pool(_KP4_MISSING_X_POOL, seed, rng, salt=401)
        return {
            "sub_variant": sub_variant,
            "m": m,
            "c": c,
            "k_dec": k_dec,
            "y_dec": y_dec,
            "ans_dec": k_dec,
            "ans_display": _sa_plain_num(k_dec),
            "eq_display": format_sa_linear_equation(slope=m, y_intercept=c),
        }

    if sub_variant == "missing_y_on_line":
        m_dec, c, x_val, k_dec = _pick_from_pool(_KP4_MISSING_Y_POOL, seed, rng, salt=407)
        return {
            "sub_variant": sub_variant,
            "m": m_dec,
            "c": c,
            "x_val": x_val,
            "k_dec": k_dec,
            "ans_dec": k_dec,
            "ans_display": _sa_plain_num(k_dec),
            "eq_display": format_sa_linear_equation(slope=m_dec, y_intercept=c),
        }

    # translate_point_on_plane
    x0, y0, dx, dy = _pick_from_pool(_KP4_TRANSLATE_POOL, seed, rng, salt=413)
    return {
        "sub_variant": sub_variant,
        "x0": x0,
        "y0": y0,
        "dx": dx,
        "dy": dy,
        "target_x": x0 + dx,
        "target_y": y0 + dy,
    }


def _target_key_from_params(task_id: str, params: dict[str, Any]) -> tuple[str, ...]:
    sv = params["sub_variant"]
    if sv in {
        "quadrant_point",
        "axis_or_origin_point",
        "table_to_ordered_pair",
        "graph_coord_for_domain_x",
        "translate_point_on_plane",
    }:
        return (_sa_plain_num(params["target_x"]), _sa_plain_num(params["target_y"]))
    if task_id == "pfa_identify_plotted_point":
        return (str(params["target_letter"]), str(params["target_x"]), str(params["target_y"]))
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
                is_worked_example and i == t_idx,
                "secondary" if i == t_idx else color_roles[i % len(color_roles)],
            )
            for i in range(3)
        ]
        alt_text = (
            f"Cartesian plane with labelled points A, B, and C, highlighting point {lbl}"
            + (f" at {format_sa_coord(tx, ty)}." if is_worked_example else ".")
        )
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
        y_step_expr = f"$y = 0 + {ty}$" if ty >= 0 else f"$y = 0 - {abs(ty)}$"
        modelled_steps = [
            WorkedExampleStep(
                step_latex=f"From $O(0\\ ;\\ 0)$, read the horizontal position along the $x$-axis first: $x = {tx}$.",
                explanation_short="Always read the horizontal $x$-coordinate (input) before the vertical $y$-coordinate.",
                active_highlight_ids=[f"pt_{lbl.lower()}"],
            ),
            WorkedExampleStep(
                step_latex=y_step_expr,
                explanation_short=f"From $y = 0$ on the $x$-axis, move vertically to point ${lbl}$ to read its $y$-coordinate.",
                active_highlight_ids=[f"pt_{lbl.lower()}"],
            ),
        ]
        return {
            "prompt_sa": prompt_sa,
            "target_list": [str(tx), str(ty)],
            "steps_sa": steps_sa,
            "modelled_steps": modelled_steps,
            "faded_prompt": r"$y = \square$",
            "faded_canonical": str(ty),
            "diagram_spec": diagram_spec,
        }

    # ---- KP 2 ----
    if task_id == "pfa_table_to_ordered_pair":
        m_dec: Decimal = params["m"]
        c: int = params["c"]
        xs: list[int] = params["xs"]
        ys_full: list[Decimal] = params["ys_full"]
        miss_idx: int = params["miss_idx"]
        tx_int: int = int(params["target_x"])
        ty_dec: Decimal = params["target_y"]
        eq_display: str = params["eq_display"]
        m_latex = _sa_latex_num(m_dec)
        ty_latex = _sa_latex_num(ty_dec)
        ty_plain = _sa_plain_num(ty_dec)
        prod_dec = m_dec * dec(tx_int)
        prod_latex = _sa_latex_num(prod_dec)
        c_part = f"+ {abs(c)}" if c > 0 else f"- {abs(c)}"

        ys_table: list[int | Decimal | None] = [
            None if i == miss_idx else ys_full[i] for i in range(len(xs))
        ]
        table_md = _format_xy_markdown_table(xs, ys_table)

        # Build a clean Cartesian diagram for the worked example if all points fit in [-5, 5]
        diagram_spec = None
        if is_worked_example and m_dec == int(m_dec):
            in_bounds = [
                (xs[i], int(ys_full[i]))
                for i in range(len(xs))
                if -5 <= xs[i] <= 5 and -5 <= int(ys_full[i]) <= 5
            ]
            if len(in_bounds) >= 2:
                diag_pts = [
                    (
                        f"tbl_p{i}",
                        px,
                        py,
                        "",
                        True,
                        "secondary" if px == tx_int else "primary",
                    )
                    for i, (px, py) in enumerate(in_bounds[:3])
                ]
                diagram_spec = _build_points_diagram(
                    diag_pts,
                    line_spec=(int(m_dec), c, eq_display, "dashed"),
                    alt_text=f"Cartesian plane showing plotted table points along {eq_display}.",
                )

        if sv == "table_to_ordered_pair":
            prompt_sa = (
                f"The input–output table below follows the linear rule ${eq_display}$.\n\n"
                f"{table_md}\n\n"
                f"Calculate the missing range value for $x = {tx_int}$ and write the completed "
                "ordered pair ready for plotting in South African $(x\\ ;\\ y)$ form."
            )
            steps_sa = [
                f"Substitute the domain input $x = {tx_int}$ into ${eq_display}$:",
                f"$y = {m_latex}({tx_int}) {c_part}$",
                f"$y = {prod_latex} {c_part}$",
                f"$y = {ty_latex}$",
                f"Write the input $x$ first and output $y$ second: ${_sa_coord_latex(tx_int, ty_dec)}$.",
            ]
            target_list = [str(tx_int), ty_plain]
        else:
            dec_note = (
                " Use a South African decimal comma (for example, $1{,}5$)."
                if sv == "table_missing_y_half"
                else " Give your answer as a single number."
            )
            prompt_sa = (
                f"The input–output table below follows the linear rule ${eq_display}$.\n\n"
                f"{table_md}\n\n"
                f"Calculate the missing output (range) value $y$ when $x = {tx_int}$.{dec_note}"
            )
            steps_sa = [
                f"Substitute the domain input $x = {tx_int}$ into ${eq_display}$:",
                f"$y = {m_latex}({tx_int}) {c_part}$",
                f"$y = {prod_latex} {c_part}$",
                f"$y = {ty_latex}$",
            ]
            target_list = [ty_plain]

        modelled_steps = [
            WorkedExampleStep(
                step_latex=f"$y = {m_latex}({tx_int}) {c_part}$",
                explanation_short="Substitute the domain value $x$ in brackets into the linear rule.",
                active_highlight_ids=["line_main"] if diagram_spec else None,
            ),
            WorkedExampleStep(
                step_latex=f"$y = {prod_latex} {c_part}$",
                explanation_short="Multiply first, checking the sign carefully, then combine with the constant term.",
                active_highlight_ids=None,
            ),
        ]
        return {
            "prompt_sa": prompt_sa,
            "target_list": target_list,
            "steps_sa": steps_sa,
            "modelled_steps": modelled_steps,
            "faded_prompt": r"$y = \square$",
            "faded_canonical": ty_plain,
            "diagram_spec": diagram_spec,
        }

    # ---- KP 3a & 3b: Read Table / Coord From Graph ----
    if task_id == "pfa_read_table_from_graph":
        m: int = params["m"]
        c: int = params["c"]
        xs: list[int] = params["xs"]
        ys_full: list[int] = params["ys_full"]
        target_idx: int = params["target_idx"]
        tx: int = params["target_x"]
        ty: int = params["target_y"]
        eq_display: str = params["eq_display"]

        diag_pts = [
            (
                f"gp_{i}",
                xs[i],
                ys_full[i],
                "",
                is_worked_example and i == target_idx,
                "secondary" if i == target_idx else "primary",
            )
            for i in range(len(xs))
        ]
        diagram_spec = _build_points_diagram(
            diag_pts,
            line_spec=(m, c, "", "dashed"),
            alt_text=(
                "Cartesian plane showing four collinear plotted points along a straight-line pattern."
            ),
        )

        if sv == "graph_missing_table_y":
            ys_table: list[int | Decimal | None] = [
                None if i == target_idx else ys_full[i] for i in range(len(xs))
            ]
            table_md = _format_xy_markdown_table(xs, ys_table)
            prompt_sa = (
                "The Cartesian plane below shows four plotted points that match the input–output table.\n\n"
                f"{table_md}\n\n"
                f"Use the plotted points on the graph to find the missing $y$-value when $x = {tx}$. "
                "Give your answer as a single number."
            )
            steps_sa = [
                f"Locate the domain value $x = {tx}$ on the horizontal $x$-axis.",
                f"Move vertically to the plotted point at $x = {tx}$ and read across to the vertical $y$-axis.",
                f"$y = {ty}$",
            ]
            target_list = [str(ty)]
        else:
            if is_worked_example:
                prompt_sa = (
                    f"Four points along the linear pattern ${eq_display}$ are plotted on the Cartesian plane below. "
                    f"Determine the exact coordinates of the plotted point with domain value $x = {tx}$ "
                    "in South African $(x\\ ;\\ y)$ form."
                )
            else:
                prompt_sa = (
                    "Four points from a linear pattern are plotted on the Cartesian plane below. "
                    f"Write down the exact coordinates of the plotted point whose domain value is $x = {tx}$ "
                    "in South African $(x\\ ;\\ y)$ form."
                )
            steps_sa = [
                f"Locate $x = {tx}$ on the horizontal $x$-axis.",
                f"Move vertically to the plotted point and read its vertical coordinate: $y = {ty}$.",
                f"Write the ordered pair with $x$ first and $y$ second: ${_sa_coord_latex(tx, ty)}$.",
            ]
            target_list = [str(tx), str(ty)]

        y_step_expr = f"$y = 0 + {ty}$" if ty >= 0 else f"$y = 0 - {abs(ty)}$"
        modelled_steps = [
            WorkedExampleStep(
                step_latex=f"Find $x = {tx}$ on the horizontal $x$-axis and follow the vertical grid line to the plotted point on ${eq_display}$.",
                explanation_short="The domain value $x$ always tells you where to look horizontally.",
                active_highlight_ids=[f"gp_{target_idx}"],
            ),
            WorkedExampleStep(
                step_latex=y_step_expr,
                explanation_short="From the $x$-axis ($y = 0$), read vertically to the plotted point to find its range output $y$.",
                active_highlight_ids=[f"gp_{target_idx}"],
            ),
        ]
        return {
            "prompt_sa": prompt_sa,
            "target_list": target_list,
            "steps_sa": steps_sa,
            "modelled_steps": modelled_steps,
            "faded_prompt": r"$y = \square$",
            "faded_canonical": str(ty),
            "diagram_spec": diagram_spec,
        }

    # ---- KP 3c: Identify Labelled Point (A/B/C/D) ----
    if task_id == "pfa_identify_plotted_point":
        pts = params["pts"]
        letters = params["letters"]
        t_idx = params["target_idx"]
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
                is_worked_example and i == t_idx,
                color_roles[i],
            )
            for i in range(4)
        ]
        diagram_spec = _build_points_diagram(
            diag_pts,
            alt_text="Cartesian plane showing four labelled points A, B, C, and D across the four quadrants.",
        )
        table_md = (
            f"| $x$ (domain) | ${tx}$ |\n"
            "| :--- | :---: |\n"
            f"| $y$ (range) | ${ty}$ |"
        )
        if is_worked_example:
            prompt_sa = (
                "Locate the plotted point on the Cartesian plane below that matches this table entry.\n\n"
                f"{table_md}\n\n"
                f"Identify which labelled point ($A$, $B$, $C$, or $D$) corresponds to ${coord_latex}$."
            )
        else:
            prompt_sa = (
                "Use the Cartesian plane below to match the table entry to its plotted point.\n\n"
                f"{table_md}\n\n"
                f"Which labelled point ($A$, $B$, $C$, or $D$) represents the ordered pair ${coord_latex}$?"
            )
        h_dir = "right" if tx > 0 else "left"
        v_dir = "up" if ty > 0 else "down"
        steps_sa = [
            f"Start at the origin $O(0\\ ;\\ 0)$ and move ${abs(tx)}$ unit{'s' if abs(tx) != 1 else ''} {h_dir} along the $x$-axis to $x = {tx}$.",
            f"Then move ${abs(ty)}$ unit{'s' if abs(ty) != 1 else ''} {v_dir} parallel to the $y$-axis to $y = {ty}$.",
            f"The plotted point at ${coord_latex}$ is point ${t_letter}$.",
        ]
        y_step_expr = f"$y = 0 + {ty}$" if ty >= 0 else f"$y = 0 - {abs(ty)}$"
        modelled_steps = [
            WorkedExampleStep(
                step_latex=f"From $O(0\\ ;\\ 0)$, move horizontally first to $x = {tx}$ ({abs(tx)} units {h_dir}).",
                explanation_short="Always use the domain value $x$ for the horizontal movement first.",
                active_highlight_ids=[f"pt_{t_letter.lower()}"],
            ),
            WorkedExampleStep(
                step_latex=y_step_expr,
                explanation_short=f"Move vertically {abs(ty)} units {v_dir} from $y = 0$ to land on point ${t_letter}$.",
                active_highlight_ids=[f"pt_{t_letter.lower()}"],
            ),
        ]
        return {
            "prompt_sa": prompt_sa,
            "target_list": [t_letter],
            "steps_sa": steps_sa,
            "modelled_steps": modelled_steps,
            "faded_prompt": r"$y = \square$",
            "faded_canonical": str(ty),
            "diagram_spec": diagram_spec,
        }

    # ---- KP 4: Missing Coordinate on a Line & Translation ----
    if sv == "missing_x_on_line":
        m = params["m"]
        c = params["c"]
        k_dec = params["k_dec"]
        y_dec = params["y_dec"]
        eq_display = params["eq_display"]
        rhs_eq = eq_display.split("=", 1)[1].strip()
        rhs_k = rhs_eq.replace("x", "k")
        y_minus_c = int(y_dec) - c
        k_latex = _sa_latex_num(k_dec)
        k_plain = _sa_plain_num(k_dec)
        y_int_val = int(y_dec)
        dec_note = (
            " Use a South African decimal comma if your answer is a decimal (for example, $1{,}5$)."
            if "," in k_plain
            else " Give your answer as a single number."
        )
        prompt_sa = (
            f"The point $(k\\ ;\\ {y_int_val})$ lies on the straight line ${eq_display}$. "
            f"Calculate the value of $k$.{dec_note}"
        )
        mk_lhs = "k" if m == 1 else ("-k" if m == -1 else f"{m}k")
        steps_sa = [
            f"Substitute $x = k$ and $y = {y_int_val}$ into ${eq_display}$:",
            f"${y_int_val} = {rhs_k}$",
            f"${mk_lhs} = {y_minus_c}$",
            f"$k = {k_latex}$",
        ]
        if m == 1:
            modelled_steps = [
                WorkedExampleStep(
                    step_latex=f"Since $(k\\ ;\\ {y_int_val})$ lies on ${eq_display}$, substitute $x = k$ and $y = {y_int_val}$.",
                    explanation_short="Every point on a line satisfies its equation.",
                ),
                WorkedExampleStep(
                    step_latex=f"${y_int_val} = {rhs_k}$",
                    explanation_short="Isolate $k$ using the inverse operation on the constant term.",
                ),
            ]
        else:
            modelled_steps = [
                WorkedExampleStep(
                    step_latex=f"${y_int_val} = {rhs_k}$",
                    explanation_short=f"Substitute $x = k$ and $y = {y_int_val}$ into the line equation.",
                ),
                WorkedExampleStep(
                    step_latex=f"${mk_lhs} = {y_minus_c}$",
                    explanation_short="Isolate the $k$-term, then divide both sides by the coefficient of $k$.",
                ),
            ]
        return {
            "prompt_sa": prompt_sa,
            "target_list": [k_plain],
            "steps_sa": steps_sa,
            "modelled_steps": modelled_steps,
            "faded_prompt": r"$k = \square$",
            "faded_canonical": k_plain,
            "diagram_spec": None,
        }

    if sv == "missing_y_on_line":
        m_dec = params["m"]
        c = params["c"]
        x_val = params["x_val"]
        k_dec = params["k_dec"]
        eq_display = params["eq_display"]
        m_latex = _sa_latex_num(m_dec)
        prod_dec = m_dec * dec(x_val)
        prod_latex = _sa_latex_num(prod_dec)
        k_latex = _sa_latex_num(k_dec)
        k_plain = _sa_plain_num(k_dec)
        c_part = f"+ {abs(c)}" if c > 0 else f"- {abs(c)}"
        dec_note = (
            " Use a South African decimal comma (for example, $-1{,}5$)."
            if "," in k_plain
            else " Give your answer as a single number."
        )
        prompt_sa = (
            f"The point $({x_val}\\ ;\\ k)$ lies on the straight line ${eq_display}$. "
            f"Calculate the value of $k$.{dec_note}"
        )
        steps_sa = [
            f"Substitute $x = {x_val}$ and $y = k$ into ${eq_display}$:",
            f"$k = {m_latex}({x_val}) {c_part}$",
            f"$k = {prod_latex} {c_part}$",
            f"$k = {k_latex}$",
        ]
        modelled_steps = [
            WorkedExampleStep(
                step_latex=f"$k = {m_latex}({x_val}) {c_part}$",
                explanation_short="Substitute the known $x$-coordinate in brackets and replace $y$ with $k$.",
            ),
            WorkedExampleStep(
                step_latex=f"$k = {prod_latex} {c_part}$",
                explanation_short="Simplify the product first, then add or subtract the constant term.",
            ),
        ]
        return {
            "prompt_sa": prompt_sa,
            "target_list": [k_plain],
            "steps_sa": steps_sa,
            "modelled_steps": modelled_steps,
            "faded_prompt": r"$k = \square$",
            "faded_canonical": k_plain,
            "diagram_spec": None,
        }

    # translate_point_on_plane
    x0 = params["x0"]
    y0 = params["y0"]
    dx = params["dx"]
    dy = params["dy"]
    tx = params["target_x"]
    ty = params["target_y"]
    h_word = "right" if dx > 0 else "left"
    v_word = "up" if dy > 0 else "down"
    h_op = f"+ {dx}" if dx > 0 else f"- {abs(dx)}"
    v_op = f"+ {dy}" if dy > 0 else f"- {abs(dy)}"

    if is_worked_example:
        diag_pts = [
            ("pt_p", x0, y0, "P", True, "primary"),
            ("pt_p_img", tx, ty, "P'", True, "secondary"),
        ]
        alt_text = (
            f"Cartesian plane showing point P{format_sa_coord(x0, y0)} translated to "
            f"image point P'{format_sa_coord(tx, ty)}."
        )
    else:
        diag_pts = [
            ("pt_p", x0, y0, "P", False, "primary"),
        ]
        alt_text = "Cartesian plane showing plotted point P ready to be translated."

    diagram_spec = _build_points_diagram(diag_pts, alt_text=alt_text)
    if is_worked_example:
        prompt_sa = (
            f"Point $P{_sa_coord_latex(x0, y0)}$ is shown on the Cartesian plane below. It is translated "
            f"${abs(dx)}$ units {h_word} and ${abs(dy)}$ units {v_word} to form its image $P'$. "
            "Determine the coordinates of $P'$ in South African $(x\\ ;\\ y)$ form."
        )
    else:
        prompt_sa = (
            f"Point $P$ is shown on the Cartesian plane below. It is translated ${abs(dx)}$ units {h_word} "
            f"and ${abs(dy)}$ units {v_word} to form its image $P'$. "
            "Write down the coordinates of $P'$ in South African $(x\\ ;\\ y)$ form."
        )
    steps_sa = [
        f"Read the starting coordinates of $P$ (horizontal $x$ first, vertical $y$ second): $P{_sa_coord_latex(x0, y0)}$.",
        f"Apply the horizontal shift (${abs(dx)}$ units {h_word}): $x' = {x0} {h_op}$",
        f"$x' = {tx}$",
        f"Apply the vertical shift (${abs(dy)}$ units {v_word}): $y' = {y0} {v_op}$",
        f"$y' = {ty}$",
        f"Write the image coordinates in South African form: $P'{_sa_coord_latex(tx, ty)}$.",
    ]
    modelled_steps = [
        WorkedExampleStep(
            step_latex=f"$x' = {x0} {h_op}$",
            explanation_short=f"Read $P{_sa_coord_latex(x0, y0)}$ and apply the horizontal shift (${abs(dx)}$ units {h_word}) to $x$.",
            active_highlight_ids=["pt_p", "pt_p_img"],
        ),
        WorkedExampleStep(
            step_latex=f"$y' = {y0} {v_op}$",
            explanation_short=f"Apply the vertical shift (${abs(dy)}$ units {v_word}) to $y$ (up adds, down subtracts).",
            active_highlight_ids=["pt_p_img"],
        ),
    ]
    return {
        "prompt_sa": prompt_sa,
        "target_list": [str(tx), str(ty)],
        "steps_sa": steps_sa,
        "modelled_steps": modelled_steps,
        "faded_prompt": r"$y' = \square$",
        "faded_canonical": str(ty),
        "diagram_spec": diagram_spec,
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
    rng: random.Random,
) -> tuple[list[Any], str, dict[str, str], list[SocraticStepServerOnly]]:
    sv = params["sub_variant"]
    misconceptions: dict[str, str] = {}

    # 1. Single-select MCQ task: KP 3c (Point A/B/C/D)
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
                    "Start at the origin $O(0\\ ;\\ 0)$. Use the top table value ($x$) to move horizontally first, "
                    "then use the bottom table value ($y$) to move vertically."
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

    # 2. Coordinate-pair tasks (arity 2): KP 1, KP 2 (ordered pair), KP 3b, KP 4 (translation)
    if sv in {
        "quadrant_point",
        "axis_or_origin_point",
        "table_to_ordered_pair",
        "graph_coord_for_domain_x",
        "translate_point_on_plane",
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
        elif sv == "table_to_ordered_pair":
            hint1 = (
                "Substitute the given domain value $x$ into the linear rule to calculate $y$, then pair them in $(x\\ ;\\ y)$ form."
            )
            hint2 = (
                "Remember: the input $x$ goes first and the calculated output $y$ goes second, separated by a semicolon."
            )
        elif sv == "graph_coord_for_domain_x":
            hint1 = (
                f"Find $x = {tx}$ on the horizontal $x$-axis, then move vertically to the plotted point to read its $y$-coordinate."
            )
            hint2 = (
                "Pair the horizontal $x$-value first and the vertical $y$-value second in South African $(x\\ ;\\ y)$ form."
            )
        else:
            hint1 = (
                "Read the starting coordinates of $P(x\\ ;\\ y)$ first. Apply the horizontal shift to $x$ "
                "(right adds, left subtracts) and the vertical shift to $y$ (up adds, down subtracts)."
            )
            hint2 = (
                "Check each new coordinate separately before writing $P'$ in South African $(x\\ ;\\ y)$ form."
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

    # 3. Single-value numeric tasks (arity 1): KP 2 (missing y), KP 3a (graph table y), KP 4 (missing k)
    ans_dec: Decimal = params["ans_dec"]
    ans_plain: str = params["ans_display"]
    ans_latex = _sa_latex_num(ans_dec)
    raw_distractors: list[Decimal] = [-ans_dec, ans_dec + dec(1), ans_dec - dec(1), ans_dec + dec(2)]

    if task_id == "pfa_table_to_ordered_pair":
        tx_dec = dec(params["target_x"])
        c_dec = dec(params["c"])
        raw_distractors.extend([tx_dec, ans_dec - dec(2) * c_dec, c_dec])
        misconceptions[_sa_plain_num(-ans_dec)] = (
            "Check your sign when multiplying by a negative number or adding/subtracting the constant term."
        )
        misconceptions[_sa_plain_num(tx_dec)] = (
            "That is the input (domain) value $x$. Substitute $x$ into the rule to calculate the output $y$."
        )
        hint1 = (
            "Substitute the given domain value $x$ in brackets into the linear rule and evaluate step by step."
        )
        hint2 = (
            "Multiply the gradient by $x$ first (watching negative signs), then add or subtract the constant term."
        )
    elif task_id == "pfa_read_table_from_graph":
        tx_dec = dec(params["target_x"])
        raw_distractors.extend([tx_dec, -tx_dec])
        misconceptions[_sa_plain_num(tx_dec)] = (
            "That is the horizontal $x$-value. Move vertically from $x$ to the plotted point and read across to the $y$-axis."
        )
        misconceptions[_sa_plain_num(-ans_dec)] = (
            "Check whether the plotted point lies above the $x$-axis (positive $y$) or below the $x$-axis (negative $y$)."
        )
        hint1 = (
            "Locate the given $x$-value on the horizontal $x$-axis, then move straight up or down to the plotted point."
        )
        hint2 = (
            "From the plotted point, read horizontally across to the vertical $y$-axis to find the missing range value."
        )
    elif sv == "missing_x_on_line":
        y_dec = params["y_dec"]
        raw_distractors.extend([y_dec, dec(params["c"]), ans_dec + dec("0.5")])
        misconceptions[_sa_plain_num(-ans_dec)] = (
            "Check the sign when you move the constant term across the equals sign or divide by the coefficient of $k$."
        )
        misconceptions[_sa_plain_num(y_dec)] = (
            "That is the given $y$-coordinate. Substitute $x = k$ and $y$ into the equation, then solve for $k$."
        )
        hint1 = (
            "Substitute $x = k$ and the given $y$-value into the straight-line equation to form a linear equation in $k$."
        )
        hint2 = (
            "Move the constant term to the other side (flipping its sign), then divide by the coefficient of $k$."
        )
    else:  # missing_y_on_line
        x_dec = dec(params["x_val"])
        raw_distractors.extend([x_dec, dec(params["c"]), ans_dec - dec(2) * dec(params["c"])])
        misconceptions[_sa_plain_num(-ans_dec)] = (
            "Check your signs carefully when multiplying and combining the constant term."
        )
        misconceptions[_sa_plain_num(x_dec)] = (
            "That is the given $x$-coordinate. Substitute it into the equation to calculate $y = k$."
        )
        hint1 = (
            "Substitute the given $x$-coordinate in brackets into the equation and replace $y$ with $k$."
        )
        hint2 = (
            "Evaluate the product first (watching negative signs), then add or subtract the constant term."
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
    """Atomic micro-generator for gr9_pfa_014: Plotting Coordinates From Tables on the Cartesian Plane."""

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

        if len(rendered["target_list"]) == 2:
            tx_f = int(params["target_x"])
            ty_f = int(params["target_y"])
            for cand_k in (f"{tx_f + 1};{ty_f}", f"{tx_f};{ty_f + 1}", f"{tx_f - 1};{ty_f}"):
                if len(misconceptions) >= 2:
                    break
                if cand_k not in misconceptions:
                    misconceptions[cand_k] = (
                        "Check both the horizontal $x$-value (first) and vertical $y$-value (second) carefully on the grid."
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
            else:
                seed_params_safe[k] = v
        if "ans_dec" in params and len(rendered["target_list"]) == 1:
            seed_params_safe["ans_float"] = float(params["ans_dec"])
        if "target_x" in params and params["target_x"] is not None:
            seed_params_safe["target_x"] = float(params["target_x"])
        if "target_y" in params and params["target_y"] is not None:
            seed_params_safe["target_y"] = float(params["target_y"])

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
