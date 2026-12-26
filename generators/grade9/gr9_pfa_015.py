"""Standalone micro-generator for gr9_pfa_015: Intercepts of Straight-Line Graphs.

Covers a 4-KP Grade 9 CAPS mastery progression using the Stage 0 deterministic
Cartesian Plane Renderer (``kind: "cartesian"`` v1.0):
  - KP 1: Reading x- and y-intercepts from a straight-line graph in SA (x ; y) form
  - KP 2: Calculating x- and y-intercepts from y = mx + c (integers & half-integer decimal commas)
  - KP 3: Calculating intercepts from standard / rearranged form (ax + by = c and ax + by + d = 0)
  - KP 4: Applying and interpreting intercepts (unknown parameter, origin distance / triangle area,
          and linear context graph)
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
        "**Reading Intercepts From a Straight-Line Graph:**\n"
        "1. The **$x$-intercept** is where the line crosses the horizontal $x$-axis; its $y$-coordinate is always $0$, written $(x\\ ;\\ 0)$.\n"
        "2. The **$y$-intercept** is where the line crosses the vertical $y$-axis; its $x$-coordinate is always $0$, written $(0\\ ;\\ y)$.\n"
        "3. Always write coordinates in South African form $(x\\ ;\\ y)$ with a semicolon."
    ),
    2: (
        "**Calculating Intercepts From $y = mx + c$:**\n"
        "1. **For the $y$-intercept:** Substitute $x = 0$ into $y = mx + c$, which gives $y = c$.\n"
        "2. **For the $x$-intercept:** Substitute $y = 0$ into $y = mx + c$ and solve $0 = mx + c$ for $x$.\n"
        "3. Write one equals sign per line and use a South African decimal comma (for example, $1{,}5$) when needed."
    ),
    3: (
        "**Calculating Intercepts From Standard Form ($ax + by = c$ or $ax + by + d = 0$):**\n"
        "1. **For the $x$-intercept:** Set $y = 0$ directly so the $y$-term disappears, then solve for $x$.\n"
        "2. **For the $y$-intercept:** Set $x = 0$ directly so the $x$-term disappears, then solve for $y$.\n"
        "3. Watch negative coefficients carefully when moving terms across $=$ or dividing."
    ),
    4: (
        "**Applying and Interpreting Intercepts:**\n"
        "1. If a line has an $x$-intercept of $a$, substitute $(a\\ ;\\ 0)$ into the equation; if it has a $y$-intercept of $b$, substitute $(0\\ ;\\ b)$.\n"
        "2. Distances from the origin $O(0\\ ;\\ 0)$ to intercepts are always positive: $OA = |x\\text{-intercept}|$ and $OB = |y\\text{-intercept}|$.\n"
        "3. In real-life linear graphs, the $y$-intercept gives the starting value ($x = 0$) and the $x$-intercept gives when the quantity reaches $0$ ($y = 0$)."
    ),
}

_TIER_SLOTS: dict[int, list[tuple[str, str]]] = {
    1: [
        ("pfa_read_intercept_from_graph", "read_x_coord"),
        ("pfa_read_intercept_from_graph", "read_y_coord"),
    ],
    2: [
        ("pfa_intercept_from_slope_intercept", "calc_x_int_integer"),
        ("pfa_intercept_from_slope_intercept", "calc_x_int_half"),
        ("pfa_intercept_from_slope_intercept", "calc_y_int_from_eq"),
    ],
    3: [
        ("pfa_intercept_from_standard_form", "std_ax_by_c_x"),
        ("pfa_intercept_from_standard_form", "std_ax_by_c_y"),
        ("pfa_intercept_from_standard_form", "std_zero_rhs_x"),
        ("pfa_intercept_from_standard_form", "std_zero_rhs_y"),
    ],
    4: [
        ("pfa_intercepts_application_hots", "find_unknown_c"),
        ("pfa_intercepts_application_hots", "triangle_area_oab"),
        ("pfa_intercepts_application_hots", "context_empty_x_int"),
        ("pfa_intercepts_application_hots", "find_unknown_k"),
        ("pfa_intercepts_application_hots", "origin_distance"),
    ],
}

_CONTEXT_TEMPLATES: tuple[tuple[str, str, str, str], ...] = (
    ("water tank", "volume of water (in litres) left", "hours", "tank is completely empty"),
    ("prepaid data bundle", "data (in gigabytes) remaining", "days", "data bundle runs out"),
    ("solar battery", "stored energy (in units) remaining", "hours", "battery reaches 0 units"),
)


# ---------------------------------------------------------------------------
# Precomputed Deterministic Parameter Pools (Fast & Zero-Collision)
# ---------------------------------------------------------------------------

_KP1_POOL: list[tuple[int, int]] = [
    (x_int, y_int)
    for x_int in (-4, -3, -2, -1, 1, 2, 3, 4)
    for y_int in (-4, -3, -2, -1, 1, 2, 3, 4)
    if not (x_int == 2 and y_int == -4) and abs(x_int) + abs(y_int) >= 3
]

_KP2_INT_POOL: list[tuple[int, int]] = [
    (m, -m * x_int)
    for m in (-4, -3, -2, -1, 1, 2, 3, 4)
    for x_int in (-5, -4, -3, -2, -1, 1, 2, 3, 4, 5)
    if abs(-m * x_int) <= 8 and not (m == 2 and -m * x_int == -6)
]

_KP2_HALF_POOL: list[tuple[int, int, Decimal]] = [
    (m, int(-dec(m) * (dec(half_num) / dec(2))), dec(half_num) / dec(2))
    for m in (-4, -2, 2, 4)
    for half_num in (-9, -7, -5, -3, -1, 1, 3, 5, 7, 9)
    if (-dec(m) * (dec(half_num) / dec(2))) == int(-dec(m) * (dec(half_num) / dec(2)))
    and abs(int(-dec(m) * (dec(half_num) / dec(2)))) <= 8
    and not (m == 2 and int(-dec(m) * (dec(half_num) / dec(2))) == -3)
]

_KP2_Y_POOL: list[tuple[int, int]] = [
    (m, c)
    for m in (-4, -3, -2, -1, 1, 2, 3, 4)
    for c in (-8, -7, -6, -5, -4, -3, -2, -1, 1, 2, 3, 4, 5, 6, 7, 8)
    if abs(c) != abs(m) and abs(dec(c) / dec(m)) <= dec("6") and not (m == 2 and c == -6)
]


def _build_kp3_pool(zero_rhs: bool) -> list[tuple[int, int, int, Decimal, Decimal]]:
    pool: list[tuple[int, int, int, Decimal, Decimal]] = []
    for a in (-4, -3, -2, 2, 3, 4):
        for b in (-4, -3, -2, 2, 3, 4):
            if abs(a) == abs(b):
                continue
            for c in range(-16, 17):
                if c == 0:
                    continue
                if zero_rhs and a == 2 and b == 4 and c == 10:
                    continue
                if not zero_rhs and a == 3 and b == -2 and c == 12:
                    continue
                if (2 * c) % abs(a) != 0 or (2 * c) % abs(b) != 0:
                    continue
                x_int = dec(c) / dec(a)
                y_int = dec(c) / dec(b)
                if not (dec("0.5") <= abs(x_int) <= dec("6") and dec("0.5") <= abs(y_int) <= dec("6")):
                    continue
                if a > 0 and b > 0 and c > 0 and not zero_rhs:
                    continue
                pool.append((a, b, c, x_int, y_int))
    return pool


_KP3_POOL_STD = _build_kp3_pool(zero_rhs=False)
_KP3_POOL_ZERO = _build_kp3_pool(zero_rhs=True)

_KP4_C_POOL: list[tuple[int, int]] = [
    (m, x_int)
    for m in (-4, -3, -2, 2, 3, 4)
    for x_int in (-5, -4, -3, -2, -1, 1, 2, 3, 4, 5)
    if abs(m * x_int) <= 15 and not (m == 2 and x_int == 3)
]

_KP4_K_POOL: list[tuple[int, int, int, int]] = [
    (k, b, x_int, k * x_int)
    for k in (-4, -3, -2, 2, 3, 4)
    for b in (-3, -2, 2, 3)
    for x_int in (-4, -3, -2, 2, 3, 4)
    if abs(k * x_int) <= 16 and abs(k) != abs(b)
]

_KP4_AREA_POOL: list[tuple[int, int, int, Decimal]] = [
    (m, x_int, -m * x_int, (dec(abs(x_int)) * dec(abs(-m * x_int))) / dec(2))
    for m in (-3, -2, -1, 1, 2, 3)
    for x_int in (-5, -4, -3, -2, 2, 3, 4, 5)
    if 2 <= abs(-m * x_int) <= 6 and not (m == -2 and -m * x_int == 6)
]

_KP4_DIST_POOL: list[tuple[int, int, int, Decimal, Decimal]] = [
    (a, b, a * x_int, dec(x_int), dec(a * x_int) / dec(b))
    for a in (-3, -2, 2, 3)
    for b in (-3, -2, 2, 3)
    if abs(a) != abs(b)
    for x_int in (-6, -5, -4, -3, -2)
    if abs(a * x_int) <= 18
    and (2 * a * x_int) % abs(b) == 0
    and dec("1") <= abs(dec(a * x_int) / dec(b)) <= dec("6")
]

_KP4_CTX_POOL: list[tuple[int, int, int, int]] = [
    (rate, x_empty, rate * x_empty, ctx_idx)
    for rate in (2, 3, 4, 5)
    for x_empty in (3, 4, 5, 6, 7)
    for ctx_idx in range(len(_CONTEXT_TEMPLATES))
    if 12 <= rate * x_empty <= 28 and not (rate == 4 and x_empty == 5)
]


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


def _make_axes_config(
    x_min: int,
    x_max: int,
    y_min: int,
    y_max: int,
    *,
    x_label: str = "x",
    y_label: str = "y",
    x_tick_step: int,
    y_tick_step: int,
) -> dict[str, Any]:
    return {
        "xLabel": x_label,
        "yLabel": y_label,
        "originLabel": "0",
        "arrows": True,
        "showGrid": True,
        "showMinorGrid": False,
        "showTickLabels": True,
        "tickLabelHalo": True,
        "xTickStep": x_tick_step,
        "yTickStep": y_tick_step,
    }


def _sa_latex_num(value: int | Decimal) -> str:
    """Format a number for LaTeX math mode with SA decimal comma ``{,}``."""
    return format_sa_number(value, max_decimals=2).replace(",", "{,}")


def _sa_plain_num(value: int | Decimal) -> str:
    """Format a number as plain SA text with decimal comma (for canonical answers and prose)."""
    return format_sa_number(value, max_decimals=2)


def _format_standard_equation(a: int, b: int, c: int, *, zero_rhs: bool = False) -> str:
    """Format ``ax + by = c`` or ``ax + by + d = 0`` cleanly with SA spacing."""
    if a == 1:
        x_term = "x"
    elif a == -1:
        x_term = "-x"
    else:
        x_term = f"{a}x"

    if b == 1:
        y_term = " + y"
    elif b == -1:
        y_term = " - y"
    elif b > 0:
        y_term = f" + {b}y"
    else:
        y_term = f" - {abs(b)}y"

    if not zero_rhs:
        return f"{x_term}{y_term} = {c}"

    d = -c
    d_term = f" + {d}" if d > 0 else f" - {abs(d)}"
    return f"{x_term}{y_term}{d_term} = 0"


@lru_cache(maxsize=512)
def _build_line_intercepts_diagram_cached(
    x_int_str: str,
    y_int_str: str,
    show_equation_label: bool,
    equation_label: str | None,
    show_point_coords: bool,
    x_point_prefix: str,
    y_point_prefix: str,
) -> dict[str, Any]:
    """Cached builder for a validated ``kind='cartesian'`` straight-line intercept diagram."""
    x_int = Decimal(x_int_str)
    y_int = Decimal(y_int_str)
    slope = -y_int / x_int
    abs_x = int(abs(x_int).to_integral_value(rounding="ROUND_CEILING"))
    abs_y = int(abs(y_int).to_integral_value(rounding="ROUND_CEILING"))

    if abs_x <= 4 and abs_y <= 4:
        max_x, max_y = 5, 5
        x_step, y_step = 1, 1
        x_tick, y_tick = 1, 1
    else:
        max_x = max(6, abs_x + 2)
        max_y = max(6, abs_y + 2)
        if max_x % 2 != 0:
            max_x += 1
        if max_y % 2 != 0:
            max_y += 1
        x_step = 2
        y_step = 2
        x_tick = 2 if max_x <= 10 else 4
        y_tick = 2 if max_y <= 10 else 4

    domain = {
        "xMin": -max_x,
        "xMax": max_x,
        "yMin": -max_y,
        "yMax": max_y,
        "xStep": x_step,
        "yStep": y_step,
    }
    axes = _make_axes_config(-max_x, max_x, -max_y, max_y, x_tick_step=x_tick, y_tick_step=y_tick)

    eq_text = (
        equation_label
        if equation_label is not None
        else format_sa_linear_equation(slope=slope, y_intercept=y_int)
    )
    lines = [
        make_cartesian_line(
            "line_main",
            domain=domain,
            slope=slope,
            y_intercept=y_int,
            label=eq_text if show_equation_label else None,
            style="solid",
            color_role="primary",
            arrows=True,
            highlight_id="line_main",
        )
    ]
    points = [
        make_cartesian_point(
            "pt_x_int",
            x_int,
            Decimal("0"),
            prefix=x_point_prefix,
            show_coords=show_point_coords,
            marker="filled",
            color_role="primary",
            highlight_id="x_intercept",
        ),
        make_cartesian_point(
            "pt_y_int",
            Decimal("0"),
            y_int,
            prefix=y_point_prefix,
            show_coords=show_point_coords,
            marker="filled",
            color_role="secondary",
            highlight_id="y_intercept",
        ),
    ]

    if show_point_coords:
        alt_text = (
            f"Cartesian plane showing a straight line crossing the x-axis at "
            f"{format_sa_coord(x_int, 0)} and the y-axis at {format_sa_coord(0, y_int)}."
        )
    else:
        alt_text = (
            "Cartesian plane showing a straight line with plotted dots at its "
            "x-intercept on the x-axis and its y-intercept on the y-axis."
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
        raise ValueError(f"Invalid Cartesian diagram spec in {NODE_ID}: {errors}")
    return spec


def _build_line_intercepts_diagram(
    *,
    x_int: Decimal,
    y_int: Decimal,
    show_equation_label: bool = True,
    equation_label: str | None = None,
    show_point_coords: bool = True,
    x_point_prefix: str = "",
    y_point_prefix: str = "",
) -> dict[str, Any]:
    """Return a fresh copy of a validated ``kind='cartesian'`` intercept diagram."""
    return copy.deepcopy(
        _build_line_intercepts_diagram_cached(
            str(x_int),
            str(y_int),
            show_equation_label,
            equation_label,
            show_point_coords,
            x_point_prefix,
            y_point_prefix,
        )
    )


@lru_cache(maxsize=256)
def _build_context_graph_diagram_cached(
    x_empty: int,
    y_start: int,
    y_step: int,
    eq_label: str,
    context_label: str,
    show_coords: bool,
) -> dict[str, Any]:
    """Cached builder for a validated Quadrant-1-focused Cartesian context diagram."""
    x_max = x_empty + 2
    y_max = y_start + y_step
    x_min = -1
    y_min = -y_step
    slope = -dec(y_start) / dec(x_empty)

    domain = {
        "xMin": x_min,
        "xMax": x_max,
        "yMin": y_min,
        "yMax": y_max,
        "xStep": 1,
        "yStep": y_step,
    }
    x_tick = 1 if (x_max - x_min) <= 10 else 2
    axes = _make_axes_config(
        x_min,
        x_max,
        y_min,
        y_max,
        x_tick_step=x_tick,
        y_tick_step=y_step,
    )
    lines = [
        make_cartesian_line(
            "line_main",
            domain=domain,
            slope=slope,
            y_intercept=y_start,
            label=eq_label,
            style="solid",
            color_role="primary",
            arrows=True,
            highlight_id="line_main",
        )
    ]
    points = [
        make_cartesian_point(
            "pt_y_int",
            0,
            y_start,
            show_coords=show_coords,
            marker="filled",
            color_role="secondary",
            highlight_id="y_intercept",
        ),
        make_cartesian_point(
            "pt_x_int",
            x_empty,
            0,
            show_coords=show_coords,
            marker="filled",
            color_role="primary",
            highlight_id="x_intercept",
        ),
    ]
    spec = build_cartesian_spec(
        domain=domain,
        axes=axes,
        lines=lines,
        points=points,
        alt_text=(
            f"Cartesian plane showing the linear {context_label} graph {eq_label} "
            f"starting on the y-axis and meeting the x-axis."
        ),
    )
    errors = validate_cartesian_spec(spec)
    if errors:
        raise ValueError(f"Invalid context Cartesian diagram spec in {NODE_ID}: {errors}")
    return spec


def _build_context_graph_diagram(
    *,
    x_empty: int,
    y_start: int,
    y_step: int,
    eq_label: str,
    context_label: str,
    show_coords: bool = False,
) -> dict[str, Any]:
    return copy.deepcopy(
        _build_context_graph_diagram_cached(
            x_empty, y_start, y_step, eq_label, context_label, show_coords
        )
    )


# ---------------------------------------------------------------------------
# Parameter Sampling & Problem Rendering for All 4 KPs
# ---------------------------------------------------------------------------


def _sample_kp1_params(
    sub_variant: str,
    seed: int | None,
    rng: random.Random,
) -> dict[str, Any]:
    x_int, y_int = _pick_from_pool(
        _KP1_POOL, seed, rng, salt=101 if sub_variant == "read_x_coord" else 107
    )
    axis = "x" if sub_variant == "read_x_coord" else "y"
    return {
        "axis": axis,
        "x_int": x_int,
        "y_int": y_int,
        "target_x": x_int if axis == "x" else 0,
        "target_y": 0 if axis == "x" else y_int,
        "sub_variant": sub_variant,
    }


def _sample_kp2_params(
    sub_variant: str,
    seed: int | None,
    rng: random.Random,
) -> dict[str, Any]:
    if sub_variant == "calc_x_int_integer":
        m, c = _pick_from_pool(_KP2_INT_POOL, seed, rng, salt=201)
        x_int = dec(-c) / dec(m)
        return {
            "axis": "x",
            "m": m,
            "c": c,
            "x_int": x_int,
            "y_int": dec(c),
            "ans_dec": x_int,
            "eq_display": format_sa_linear_equation(slope=m, y_intercept=c),
            "ans_display": _sa_plain_num(x_int),
            "sub_variant": sub_variant,
        }

    if sub_variant == "calc_x_int_half":
        m, c, x_int = _pick_from_pool(_KP2_HALF_POOL, seed, rng, salt=207)
        return {
            "axis": "x",
            "m": m,
            "c": c,
            "x_int": x_int,
            "y_int": dec(c),
            "ans_dec": x_int,
            "eq_display": format_sa_linear_equation(slope=m, y_intercept=c),
            "ans_display": _sa_plain_num(x_int),
            "sub_variant": sub_variant,
        }

    m, c = _pick_from_pool(_KP2_Y_POOL, seed, rng, salt=213)
    x_int = dec(-c) / dec(m)
    return {
        "axis": "y",
        "m": m,
        "c": c,
        "x_int": x_int,
        "y_int": dec(c),
        "ans_dec": dec(c),
        "eq_display": format_sa_linear_equation(slope=m, y_intercept=c),
        "ans_display": _sa_plain_num(dec(c)),
        "sub_variant": sub_variant,
    }


def _sample_kp3_params(
    sub_variant: str,
    seed: int | None,
    rng: random.Random,
) -> dict[str, Any]:
    zero_rhs = sub_variant.startswith("std_zero_rhs")
    axis = "x" if sub_variant.endswith("_x") else "y"
    pool = _KP3_POOL_ZERO if zero_rhs else _KP3_POOL_STD
    salt_map = {
        "std_ax_by_c_x": 301,
        "std_ax_by_c_y": 307,
        "std_zero_rhs_x": 311,
        "std_zero_rhs_y": 317,
    }
    a, b, c, x_int, y_int = _pick_from_pool(pool, seed, rng, salt=salt_map[sub_variant])
    ans_dec = x_int if axis == "x" else y_int
    eq_display = _format_standard_equation(a, b, c, zero_rhs=zero_rhs)
    return {
        "axis": axis,
        "a": a,
        "b": b,
        "c": c,
        "d": -c,
        "zero_rhs": zero_rhs,
        "x_int": x_int,
        "y_int": y_int,
        "ans_dec": ans_dec,
        "eq_display": eq_display,
        "ans_display": _sa_plain_num(ans_dec),
        "sub_variant": sub_variant,
    }


def _sample_kp4_params(
    sub_variant: str,
    seed: int | None,
    rng: random.Random,
) -> dict[str, Any]:
    if sub_variant == "find_unknown_c":
        m, x_int = _pick_from_pool(_KP4_C_POOL, seed, rng, salt=401)
        c_val = -m * x_int
        return {
            "m": m,
            "x_int": dec(x_int),
            "y_int": dec(c_val),
            "c_val": c_val,
            "ans_dec": dec(c_val),
            "ans_display": _sa_plain_num(c_val),
            "sub_variant": sub_variant,
        }

    if sub_variant == "find_unknown_k":
        k, b, x_int, c_val = _pick_from_pool(_KP4_K_POOL, seed, rng, salt=407)
        y_int = dec(c_val) / dec(b)
        return {
            "k": k,
            "b": b,
            "c_val": c_val,
            "x_int": dec(x_int),
            "y_int": y_int,
            "ans_dec": dec(k),
            "ans_display": _sa_plain_num(k),
            "sub_variant": sub_variant,
        }

    if sub_variant == "triangle_area_oab":
        m, x_int, y_int, area = _pick_from_pool(_KP4_AREA_POOL, seed, rng, salt=413)
        return {
            "m": m,
            "x_int": dec(x_int),
            "y_int": dec(y_int),
            "area": area,
            "ans_dec": area,
            "eq_display": format_sa_linear_equation(slope=m, y_intercept=y_int),
            "ans_display": _sa_plain_num(area),
            "sub_variant": sub_variant,
        }

    if sub_variant == "origin_distance":
        a, b, c, x_int, y_int = _pick_from_pool(_KP4_DIST_POOL, seed, rng, salt=419)
        dist = abs(x_int)
        return {
            "a": a,
            "b": b,
            "c": c,
            "x_int": x_int,
            "y_int": y_int,
            "dist": dist,
            "ans_dec": dist,
            "eq_display": _format_standard_equation(a, b, c, zero_rhs=False),
            "ans_display": _sa_plain_num(dist),
            "sub_variant": sub_variant,
        }

    rate, x_empty, y_start, ctx_idx = _pick_from_pool(_KP4_CTX_POOL, seed, rng, salt=423)
    obj_name, y_desc, x_unit, empty_phrase = _CONTEXT_TEMPLATES[ctx_idx]
    y_step = 4 if y_start <= 20 else 5
    if y_start % y_step != 0:
        y_step = rate
    if y_start // y_step > 7:
        y_step = y_step * 2
    return {
        "rate": rate,
        "x_empty": x_empty,
        "y_start": y_start,
        "y_step": y_step,
        "obj_name": obj_name,
        "y_desc": y_desc,
        "x_unit": x_unit,
        "empty_phrase": empty_phrase,
        "x_int": dec(x_empty),
        "y_int": dec(y_start),
        "ans_dec": dec(x_empty),
        "eq_display": format_sa_linear_equation(slope=-rate, y_intercept=y_start),
        "ans_display": _sa_plain_num(x_empty),
        "sub_variant": sub_variant,
    }


def _sample_params(
    task_id: str,
    sub_variant: str,
    seed: int | None,
    rng: random.Random,
) -> dict[str, Any]:
    if task_id == "pfa_read_intercept_from_graph":
        return _sample_kp1_params(sub_variant, seed, rng)
    if task_id == "pfa_intercept_from_slope_intercept":
        return _sample_kp2_params(sub_variant, seed, rng)
    if task_id == "pfa_intercept_from_standard_form":
        return _sample_kp3_params(sub_variant, seed, rng)
    if task_id == "pfa_intercepts_application_hots":
        return _sample_kp4_params(sub_variant, seed, rng)
    raise ValueError(f"Unsupported task_id '{task_id}' in {NODE_ID}")


def _target_key_from_params(task_id: str, params: dict[str, Any]) -> tuple[str, ...]:
    if task_id == "pfa_read_intercept_from_graph":
        return (str(params["target_x"]), str(params["target_y"]))
    return (str(params["ans_display"]),)


def _render_problem_parts(
    task_id: str,
    params: dict[str, Any],
    *,
    is_worked_example: bool = False,
) -> dict[str, Any]:
    """Render prompt, target_list, steps, worked-example steps, faded prompt, and diagram_spec."""
    sub_variant = params["sub_variant"]

    if task_id == "pfa_read_intercept_from_graph":
        axis = params["axis"]
        x_int = dec(params["x_int"])
        y_int = dec(params["y_int"])
        tx, ty = params["target_x"], params["target_y"]
        coord_latex = f"({tx}\\ ;\\ {ty})"
        slope = -y_int / x_int
        we_eq = format_sa_linear_equation(slope=slope, y_intercept=y_int)
        rhs_eq = we_eq.split("=", 1)[1].strip()
        m_str = _sa_latex_num(slope)
        c_part = f"+ {abs(int(y_int))}" if y_int > 0 else f"- {abs(int(y_int))}"

        if axis == "x":
            if is_worked_example:
                prompt_sa = (
                    f"Use the straight-line graph below (line ${we_eq}$) to find the "
                    "$x$-intercept value (written in South African $(x\\ ;\\ y)$ form as $(x\\ ;\\ 0)$)."
                )
            else:
                prompt_sa = (
                    "Use the straight-line graph below to find the $x$-intercept in "
                    "South African $(x\\ ;\\ y)$ form."
                )
            steps_sa = [
                "Locate the point where the straight line crosses the horizontal $x$-axis.",
                f"At this point, $x = {tx}$ and $y = 0$.",
                f"Write the $x$-intercept in South African coordinate form: ${coord_latex}$.",
            ]
            modelled_steps = [
                WorkedExampleStep(
                    step_latex="Follow the straight line until it crosses the horizontal $x$-axis (where $y = 0$).",
                    explanation_short="The $x$-intercept always lies on the horizontal $x$-axis.",
                    active_highlight_ids=["line_main", "x_intercept"],
                ),
                WorkedExampleStep(
                    step_latex=f"$0 = {rhs_eq}$",
                    explanation_short="Read the horizontal $x$-coordinate on the graph where $y = 0$.",
                    active_highlight_ids=["x_intercept"],
                ),
            ]
            faded_prompt = r"$x = \square$"
            faded_canonical = str(tx)
        else:
            if is_worked_example:
                prompt_sa = (
                    f"Use the straight-line graph below (line ${we_eq}$) to find the "
                    "$y$-intercept value (written in South African $(x\\ ;\\ y)$ form as $(0\\ ;\\ y)$)."
                )
            else:
                prompt_sa = (
                    "Use the straight-line graph below to find the $y$-intercept in "
                    "South African $(x\\ ;\\ y)$ form."
                )
            steps_sa = [
                "Locate the point where the straight line crosses the vertical $y$-axis.",
                f"At this point, $x = 0$ and $y = {ty}$.",
                f"Write the $y$-intercept in South African coordinate form: ${coord_latex}$.",
            ]
            modelled_steps = [
                WorkedExampleStep(
                    step_latex="Follow the straight line until it crosses the vertical $y$-axis (where $x = 0$).",
                    explanation_short="The $y$-intercept always lies on the vertical $y$-axis.",
                    active_highlight_ids=["line_main", "y_intercept"],
                ),
                WorkedExampleStep(
                    step_latex=f"$y = {m_str}(0) {c_part}$",
                    explanation_short="Read the vertical $y$-coordinate on the graph where $x = 0$.",
                    active_highlight_ids=["y_intercept"],
                ),
            ]
            faded_prompt = r"$y = \square$"
            faded_canonical = str(ty)

        diagram_spec = _build_line_intercepts_diagram(
            x_int=x_int,
            y_int=y_int,
            show_equation_label=False,
            show_point_coords=is_worked_example,
        )
        return {
            "prompt_sa": prompt_sa,
            "target_list": [str(tx), str(ty)],
            "steps_sa": steps_sa,
            "modelled_steps": modelled_steps,
            "faded_prompt": faded_prompt,
            "faded_canonical": faded_canonical,
            "diagram_spec": diagram_spec,
        }

    if task_id == "pfa_intercept_from_slope_intercept":
        axis = params["axis"]
        m = params["m"]
        c = params["c"]
        eq_display = params["eq_display"]
        ans_dec = params["ans_dec"]
        ans_plain = params["ans_display"]
        ans_latex = _sa_latex_num(ans_dec)

        diagram_spec = (
            _build_line_intercepts_diagram(
                x_int=params["x_int"],
                y_int=params["y_int"],
                show_equation_label=True,
                equation_label=eq_display,
                show_point_coords=True,
            )
            if is_worked_example
            else None
        )

        if axis == "x":
            if sub_variant == "calc_x_int_half":
                prompt_sa = (
                    f"Calculate the $x$-intercept of the straight line ${eq_display}$. "
                    "Give your answer as a single number using a South African decimal comma (for example, $1{,}5$)."
                )
            else:
                prompt_sa = (
                    f"Calculate the $x$-intercept of the straight line ${eq_display}$. "
                    "Give your answer as a single number."
                )
            rhs_eq = eq_display.split("=", 1)[1].strip()
            neg_c = -c
            steps_sa = [
                f"For the $x$-intercept, substitute $y = 0$ into ${eq_display}$:",
                f"$0 = {rhs_eq}$",
                f"${m}x = {neg_c}$" if m not in (1, -1) else (f"$x = {neg_c}$" if m == 1 else f"$-x = {neg_c}$"),
                f"$x = {ans_latex}$",
            ]
            if m == 1:
                modelled_steps = [
                    WorkedExampleStep(
                        step_latex="Substitute $y = 0$ because every point on the $x$-axis has $y = 0$.",
                        explanation_short="Set $y = 0$ to locate where the line meets the $x$-axis.",
                        active_highlight_ids=["line_main"] if diagram_spec else None,
                    ),
                    WorkedExampleStep(
                        step_latex=f"$0 = {rhs_eq}$",
                        explanation_short="Isolate $x$ by applying the inverse operation to the constant term.",
                        active_highlight_ids=["x_intercept"] if diagram_spec else None,
                    ),
                ]
            else:
                mx_lhs = "-x" if m == -1 else f"{m}x"
                modelled_steps = [
                    WorkedExampleStep(
                        step_latex=f"$0 = {rhs_eq}$",
                        explanation_short="Substitute $y = 0$ because every point on the $x$-axis has $y = 0$.",
                        active_highlight_ids=["line_main"] if diagram_spec else None,
                    ),
                    WorkedExampleStep(
                        step_latex=f"${mx_lhs} = {neg_c}$",
                        explanation_short="Isolate the $x$-term on one side of the equation.",
                        active_highlight_ids=["x_intercept"] if diagram_spec else None,
                    ),
                ]
            faded_prompt = r"$x = \square$"
        else:
            prompt_sa = (
                f"Calculate the $y$-intercept of the straight line ${eq_display}$. "
                "Give your answer as a single number."
            )
            c_part = f"+ {c}" if c > 0 else f"- {abs(c)}"
            steps_sa = [
                f"For the $y$-intercept, substitute $x = 0$ into ${eq_display}$:",
                f"$y = {m}(0) {c_part}$",
                f"$y = {ans_latex}$",
            ]
            modelled_steps = [
                WorkedExampleStep(
                    step_latex="Substitute $x = 0$ because every point on the $y$-axis has $x = 0$.",
                    explanation_short="Set $x = 0$ to locate where the line meets the $y$-axis.",
                    active_highlight_ids=["line_main"] if diagram_spec else None,
                ),
                WorkedExampleStep(
                    step_latex=f"$y = {m}(0) {c_part}$",
                    explanation_short="Evaluate the product with zero and simplify to find $y$.",
                    active_highlight_ids=["y_intercept"] if diagram_spec else None,
                ),
            ]
            faded_prompt = r"$y = \square$"

        return {
            "prompt_sa": prompt_sa,
            "target_list": [ans_plain],
            "steps_sa": steps_sa,
            "modelled_steps": modelled_steps,
            "faded_prompt": faded_prompt,
            "faded_canonical": ans_plain,
            "diagram_spec": diagram_spec,
        }

    if task_id == "pfa_intercept_from_standard_form":
        axis = params["axis"]
        a, b, c, d = params["a"], params["b"], params["c"], params["d"]
        zero_rhs = params["zero_rhs"]
        eq_display = params["eq_display"]
        ans_dec = params["ans_dec"]
        ans_plain = params["ans_display"]
        ans_latex = _sa_latex_num(ans_dec)

        diagram_spec = (
            _build_line_intercepts_diagram(
                x_int=params["x_int"],
                y_int=params["y_int"],
                show_equation_label=True,
                equation_label=eq_display,
                show_point_coords=True,
            )
            if is_worked_example
            else None
        )

        prompt_sa = (
            f"Given the standard-form equation ${eq_display}$, determine the ${axis}$-intercept "
            "as a single number (use a decimal comma if needed)."
        )

        if axis == "x":
            if zero_rhs:
                d_part = f"+ {d}" if d > 0 else f"- {abs(d)}"
                sub_line = f"${a}x + {b}(0) {d_part} = 0$" if b > 0 else f"${a}x - {abs(b)}(0) {d_part} = 0$"
            else:
                sub_line = f"${a}x + {b}(0) = {c}$" if b > 0 else f"${a}x - {abs(b)}(0) = {c}$"
            steps_sa = [
                f"Substitute $y = 0$ into ${eq_display}$:",
                sub_line,
                f"${a}x = {c}$",
                f"$x = {ans_latex}$",
            ]
            modelled_steps = [
                WorkedExampleStep(
                    step_latex=sub_line,
                    explanation_short="Substitute $y = 0$ to eliminate the $y$-term.",
                    active_highlight_ids=["line_main"] if diagram_spec else None,
                ),
                WorkedExampleStep(
                    step_latex=f"${a}x = {c}$",
                    explanation_short="Simplify and isolate the $x$-term before dividing.",
                    active_highlight_ids=["x_intercept"] if diagram_spec else None,
                ),
            ]
            faded_prompt = r"$x = \square$"
        else:
            if zero_rhs:
                d_part = f"+ {d}" if d > 0 else f"- {abs(d)}"
                sub_line = f"${a}(0) + {b}y {d_part} = 0$" if b > 0 else f"${a}(0) - {abs(b)}y {d_part} = 0$"
            else:
                sub_line = f"${a}(0) + {b}y = {c}$" if b > 0 else f"${a}(0) - {abs(b)}y = {c}$"
            steps_sa = [
                f"Substitute $x = 0$ into ${eq_display}$:",
                sub_line,
                f"${b}y = {c}$",
                f"$y = {ans_latex}$",
            ]
            modelled_steps = [
                WorkedExampleStep(
                    step_latex=sub_line,
                    explanation_short="Substitute $x = 0$ to eliminate the $x$-term.",
                    active_highlight_ids=["line_main"] if diagram_spec else None,
                ),
                WorkedExampleStep(
                    step_latex=f"${b}y = {c}$",
                    explanation_short="Simplify and isolate the $y$-term before dividing.",
                    active_highlight_ids=["y_intercept"] if diagram_spec else None,
                ),
            ]
            faded_prompt = r"$y = \square$"

        return {
            "prompt_sa": prompt_sa,
            "target_list": [ans_plain],
            "steps_sa": steps_sa,
            "modelled_steps": modelled_steps,
            "faded_prompt": faded_prompt,
            "faded_canonical": ans_plain,
            "diagram_spec": diagram_spec,
        }

    # KP 4: MOTS / HOTS applications
    ans_plain = params["ans_display"]
    ans_latex = _sa_latex_num(params["ans_dec"])

    if sub_variant == "find_unknown_c":
        m = params["m"]
        x_int_i = int(params["x_int"])
        prod = m * x_int_i
        prompt_sa = (
            f"Apply straight-line intercepts: The straight line $y = {m}x + c$ has an $x$-intercept of ${x_int_i}$. "
            "Calculate the value of $c$."
        )
        steps_sa = [
            f"An $x$-intercept of ${x_int_i}$ means the line passes through $({x_int_i}\\ ;\\ 0)$.",
            f"Substitute $x = {x_int_i}$ and $y = 0$ into $y = {m}x + c$:",
            f"$0 = {m}({x_int_i}) + c$",
            f"$0 = {prod} + c$",
            f"$c = {ans_latex}$",
        ]
        modelled_steps = [
            WorkedExampleStep(
                step_latex=f"$0 = {m}({x_int_i}) + c$",
                explanation_short=f"Substitute the $x$-intercept point $({x_int_i}\\ ;\\ 0)$ into the equation.",
            ),
            WorkedExampleStep(
                step_latex=f"$0 = {prod} + c$",
                explanation_short="Multiply the gradient by the $x$-intercept value.",
            ),
        ]
        faded_prompt = r"$c = \square$"
        return {
            "prompt_sa": prompt_sa,
            "target_list": [ans_plain],
            "steps_sa": steps_sa,
            "modelled_steps": modelled_steps,
            "faded_prompt": faded_prompt,
            "faded_canonical": ans_plain,
            "diagram_spec": None,
        }

    if sub_variant == "find_unknown_k":
        b = params["b"]
        c_val = params["c_val"]
        x_int_i = int(params["x_int"])
        b_term = f"+ {b}y" if b > 0 else f"- {abs(b)}y"
        prompt_sa = (
            f"Apply straight-line intercepts: The straight line $kx {b_term} = {c_val}$ cuts the $x$-axis at $({x_int_i}\\ ;\\ 0)$. "
            "Calculate the value of $k$."
        )
        steps_sa = [
            f"Substitute $x = {x_int_i}$ and $y = 0$ into $kx {b_term} = {c_val}$:",
            f"$k({x_int_i}) {b_term.replace('y', '(0)')} = {c_val}$",
            f"${x_int_i}k = {c_val}$",
            f"$k = {ans_latex}$",
        ]
        modelled_steps = [
            WorkedExampleStep(
                step_latex=f"$k({x_int_i}) {b_term.replace('y', '(0)')} = {c_val}$",
                explanation_short="Substitute $x$ and $y = 0$ from the $x$-intercept point.",
            ),
            WorkedExampleStep(
                step_latex=f"${x_int_i}k = {c_val}$",
                explanation_short="Eliminate the zero $y$-term to obtain a linear equation in $k$.",
            ),
        ]
        faded_prompt = r"$k = \square$"
        return {
            "prompt_sa": prompt_sa,
            "target_list": [ans_plain],
            "steps_sa": steps_sa,
            "modelled_steps": modelled_steps,
            "faded_prompt": faded_prompt,
            "faded_canonical": ans_plain,
            "diagram_spec": None,
        }

    if sub_variant == "triangle_area_oab":
        eq_display = params["eq_display"]
        x_int = params["x_int"]
        y_int = params["y_int"]
        oa = abs(x_int)
        ob = abs(y_int)
        prompt_sa = (
            f"Apply straight-line intercepts: The straight line ${eq_display}$ cuts the $x$-axis at $A$ and the $y$-axis at $B$. "
            "Calculate the area of right-angled $\\triangle OAB$ (in square units), where $O$ is the origin $(0\\ ;\\ 0)$. "
            "Give your answer as a single number (use a decimal comma if needed)."
        )
        steps_sa = [
            f"Find the $x$-intercept $A$ by setting $y = 0$: $x = {_sa_latex_num(x_int)}$, so $OA = {_sa_latex_num(oa)}$ units.",
            f"Find the $y$-intercept $B$ by setting $x = 0$: $y = {_sa_latex_num(y_int)}$, so $OB = {_sa_latex_num(ob)}$ units.",
            f"$\\text{{Area of }}\\triangle OAB = \\dfrac{{1}}{{2}} \\times {_sa_latex_num(oa)} \\times {_sa_latex_num(ob)}$",
            f"$\\text{{Area}} = {ans_latex}$",
        ]
        diagram_spec = _build_line_intercepts_diagram(
            x_int=x_int,
            y_int=y_int,
            show_equation_label=True,
            equation_label=eq_display,
            show_point_coords=is_worked_example,
            x_point_prefix="A",
            y_point_prefix="B",
        )
        modelled_steps = [
            WorkedExampleStep(
                step_latex=f"Find both intercepts: $A({_sa_latex_num(x_int)}\\ ;\\ 0)$ gives $OA = {_sa_latex_num(oa)}$ and $B(0\\ ;\\ {_sa_latex_num(y_int)})$ gives $OB = {_sa_latex_num(ob)}$.",
                explanation_short="Use positive lengths from the origin $O$ to each intercept.",
                active_highlight_ids=["x_intercept", "y_intercept"],
            ),
            WorkedExampleStep(
                step_latex=f"$\\text{{Area}} = \\dfrac{{1}}{{2}} \\times {_sa_latex_num(oa)} \\times {_sa_latex_num(ob)}$",
                explanation_short="Apply the area formula for a right-angled triangle along the axes.",
                active_highlight_ids=["line_main"],
            ),
        ]
        faded_prompt = r"$\text{Area} = \square$"
        return {
            "prompt_sa": prompt_sa,
            "target_list": [ans_plain],
            "steps_sa": steps_sa,
            "modelled_steps": modelled_steps,
            "faded_prompt": faded_prompt,
            "faded_canonical": ans_plain,
            "diagram_spec": diagram_spec,
        }

    if sub_variant == "origin_distance":
        eq_display = params["eq_display"]
        a, c = params["a"], params["c"]
        x_int = params["x_int"]
        prompt_sa = (
            f"Apply straight-line intercepts: Calculate the positive distance (in units) from the origin $O(0\\ ;\\ 0)$ to the "
            f"$x$-intercept of the straight line ${eq_display}$."
        )
        steps_sa = [
            f"Substitute $y = 0$ into ${eq_display}$:",
            f"${a}x = {c}$",
            f"$x = {_sa_latex_num(x_int)}$",
            f"Distance from $O(0\\ ;\\ 0)$ to $({_sa_latex_num(x_int)}\\ ;\\ 0)$ is $|{_sa_latex_num(x_int)}| = {ans_latex}$ units.",
        ]
        modelled_steps = [
            WorkedExampleStep(
                step_latex=f"${a}x = {c}$",
                explanation_short="Substitute $y = 0$ to isolate the $x$-term.",
            ),
            WorkedExampleStep(
                step_latex=f"$d = 0 - ({_sa_latex_num(x_int)})$",
                explanation_short="Subtract the negative $x$-intercept from $0$ to find the positive distance from the origin.",
            ),
        ]
        faded_prompt = r"$d = \square$"
        return {
            "prompt_sa": prompt_sa,
            "target_list": [ans_plain],
            "steps_sa": steps_sa,
            "modelled_steps": modelled_steps,
            "faded_prompt": faded_prompt,
            "faded_canonical": ans_plain,
            "diagram_spec": None,
        }

    # context_empty_x_int
    rate = params["rate"]
    y_start = params["y_start"]
    y_step = params["y_step"]
    x_empty = params["x_empty"]
    obj_name = params["obj_name"]
    y_desc = params["y_desc"]
    x_unit = params["x_unit"]
    empty_phrase = params["empty_phrase"]
    eq_display = params["eq_display"]

    prompt_sa = (
        f"Apply straight-line intercepts: The graph models a {obj_name} using ${eq_display}$, where $y$ is the {y_desc} "
        f"after $x$ {x_unit}. After how many {x_unit} does the {empty_phrase} (the $x$-intercept)? "
        "Give your answer as a single number."
    )
    steps_sa = [
        f"When the {empty_phrase}, the remaining amount is $y = 0$.",
        f"Substitute $y = 0$ into ${eq_display}$:",
        f"$0 = -{rate}x + {y_start}$",
        f"${rate}x = {y_start}$",
        f"$x = {ans_latex}$",
    ]
    diagram_spec = _build_context_graph_diagram(
        x_empty=x_empty,
        y_start=y_start,
        y_step=y_step,
        eq_label=eq_display,
        context_label=obj_name,
        show_coords=is_worked_example,
    )
    modelled_steps = [
        WorkedExampleStep(
            step_latex=f"$0 = -{rate}x + {y_start}$",
            explanation_short="Set $y = 0$ because the $x$-intercept represents when zero remains.",
            active_highlight_ids=["line_main"],
        ),
        WorkedExampleStep(
            step_latex=f"${rate}x = {y_start}$",
            explanation_short=f"Add ${rate}x$ to both sides to isolate the $x$-term.",
            active_highlight_ids=["x_intercept"],
        ),
    ]
    faded_prompt = r"$x = \square$"
    return {
        "prompt_sa": prompt_sa,
        "target_list": [ans_plain],
        "steps_sa": steps_sa,
        "modelled_steps": modelled_steps,
        "faded_prompt": faded_prompt,
        "faded_canonical": ans_plain,
        "diagram_spec": diagram_spec,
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


def _build_distractors_and_misconceptions(
    task_id: str,
    params: dict[str, Any],
    rng: random.Random,
) -> tuple[list[Any], str, dict[str, str], list[SocraticStepServerOnly]]:
    """Build 4 unique MC options, misconception lookup map, and spoiler-free Socratic steps."""
    sub_variant = params["sub_variant"]
    misconceptions: dict[str, str] = {}

    if task_id == "pfa_read_intercept_from_graph":
        axis = params["axis"]
        x_int = params["x_int"]
        y_int = params["y_int"]
        tx, ty = params["target_x"], params["target_y"]
        correct_lbl = f"({tx}\\ ;\\ {ty})"
        other_coord = f"(0\\ ;\\ {y_int})" if axis == "x" else f"({x_int}\\ ;\\ 0)"
        swapped_lbl = f"({ty}\\ ;\\ {tx})"
        sign_flip_lbl = f"({-tx}\\ ;\\ {ty})" if axis == "x" else f"({tx}\\ ;\\ {-ty})"
        both_lbl = f"({x_int}\\ ;\\ {y_int})"
        fallback_lbl = f"({tx + 1 if tx != -1 else 2}\\ ;\\ {ty})"

        mc_options, correct_opt = build_mc_options(
            correct_lbl,
            [swapped_lbl, other_coord, sign_flip_lbl, both_lbl, fallback_lbl],
            rng,
            wrap_math=True,
        )
        misconceptions[f"{ty};{tx}"] = (
            "Check the order of your coordinates: always write the horizontal $x$-value first and the vertical $y$-value second in $(x\\ ;\\ y)$ form."
        )
        sign_key = f"{-tx};{ty}" if axis == "x" else f"{tx};{-ty}"
        misconceptions[sign_key] = (
            "Check whether the intercept lies on the positive or negative side of the origin."
        )
        if axis == "x":
            misconceptions[f"0;{y_int}"] = (
                "That point lies on the vertical $y$-axis. Look where the straight line crosses the horizontal $x$-axis."
            )
            hint1 = (
                "Find the point where the straight line crosses the horizontal $x$-axis. "
                "Remember that every point on the $x$-axis has $y = 0$, written in $(x\\ ;\\ y)$ form."
            )
        else:
            misconceptions[f"{x_int};0"] = (
                "That point lies on the horizontal $x$-axis. Look where the straight line crosses the vertical $y$-axis."
            )
            hint1 = (
                "Find the point where the straight line crosses the vertical $y$-axis. "
                "Remember that every point on the $y$-axis has $x = 0$, written in $(x\\ ;\\ y)$ form."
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
                hint_sa_latex=(
                    f"Read the value on the ${axis}$-axis carefully and pair it with $0$ in $(x\\ ;\\ y)$ form."
                ),
                expected_sub_answer_exprs=[str(tx), str(ty)],
                expected_arity=2,
            ),
        ]
        return mc_options, correct_opt, misconceptions, socratic_steps

    ans_dec: Decimal = params["ans_dec"]
    ans_plain: str = params["ans_display"]
    ans_latex = _sa_latex_num(ans_dec)

    raw_distractors: list[Decimal] = [-ans_dec]
    if task_id == "pfa_intercept_from_slope_intercept":
        m, c = params["m"], params["c"]
        raw_distractors.extend([dec(c), dec(m), dec(-c), ans_dec + dec(1), ans_dec - dec(1)])
        if params["axis"] == "x":
            misconceptions[_sa_plain_num(-ans_dec)] = (
                "Check the sign when you move the constant term across the equals sign or divide by the gradient."
            )
            misconceptions[str(c)] = (
                "The constant term $c$ gives the $y$-intercept (where $x = 0$). "
                "For the $x$-intercept, substitute $y = 0$ and solve for $x$."
            )
            misconceptions[str(m)] = (
                "The coefficient $m$ is the gradient (steepness), not an intercept. "
                "Substitute $y = 0$ into the equation and solve for $x$."
            )
            hint1 = (
                "To find the $x$-intercept, substitute $y = 0$ into the equation and isolate the $x$-term."
            )
            hint2 = (
                "Move the constant term across the equals sign (flipping its sign), then divide by the coefficient of $x$."
            )
        else:
            misconceptions[str(m)] = (
                "The coefficient $m$ is the gradient. For the $y$-intercept, substitute $x = 0$ into $y = mx + c$."
            )
            misconceptions[str(-c)] = (
                "Check the sign of the constant term $c$ when you substitute $x = 0$."
            )
            hint1 = (
                "To find the $y$-intercept, substitute $x = 0$ into the equation and simplify."
            )
            hint2 = (
                "Multiplying by $0$ removes the $x$-term, leaving only the constant term with its sign."
            )
    elif task_id == "pfa_intercept_from_standard_form":
        other_int = params["y_int"] if params["axis"] == "x" else params["x_int"]
        raw_distractors.extend(
            [other_int, dec(params["c"]), ans_dec + dec(1), ans_dec - dec(1), ans_dec + dec(2)]
        )
        misconceptions[_sa_plain_num(-ans_dec)] = (
            "Check your sign carefully when moving the constant term across $=$ or dividing by a negative coefficient."
        )
        if other_int != ans_dec:
            misconceptions[_sa_plain_num(other_int)] = (
                f"You found the other intercept! For the ${params['axis']}$-intercept, set the other variable equal to $0$."
            )
        misconceptions[str(params["c"])] = (
            "Remember to divide by the coefficient of the variable after substituting $0$."
        )
        other_var = "y" if params["axis"] == "x" else "x"
        hint1 = (
            f"For the ${params['axis']}$-intercept, substitute ${other_var} = 0$ directly into the equation so the ${other_var}$-term disappears."
        )
        hint2 = (
            f"Isolate the ${params['axis']}$-term on one side, then divide both sides by its coefficient (checking the sign)."
        )
    else:
        if sub_variant == "find_unknown_c":
            raw_distractors.extend(
                [dec(params["m"]), params["x_int"], ans_dec + dec(2), ans_dec - dec(2)]
            )
            misconceptions[_sa_plain_num(params["x_int"])] = (
                "Substitute the $x$-intercept into $y = mx + c$ with $y = 0$, then solve for $c$."
            )
            misconceptions[str(params["m"])] = (
                "That is the gradient $m$, not the constant $c$. Substitute $y = 0$ and the given $x$-value to solve for $c$."
            )
            hint1 = (
                "An $x$-intercept lies on the $x$-axis, where $y = 0$. "
                "Substitute the given $x$-value and $y = 0$ into $y = mx + c$."
            )
            hint2 = (
                "Multiply the gradient by the $x$-intercept value, then move that number across the equals sign to solve for $c$."
            )
        elif sub_variant == "find_unknown_k":
            raw_distractors.extend(
                [dec(params["b"]), params["x_int"], ans_dec + dec(1), ans_dec - dec(1)]
            )
            misconceptions[str(params["b"])] = (
                "That is the coefficient of $y$. Substitute $y = 0$ and the given $x$-value, then divide to find $k$."
            )
            misconceptions[str(params["c_val"])] = (
                "Remember to divide both sides by the $x$-intercept value to isolate $k$."
            )
            hint1 = (
                "Substitute the coordinates of the $x$-intercept (where $y = 0$) into the equation so the $y$-term becomes $0$."
            )
            hint2 = (
                "Divide both sides by the $x$-value of the intercept, watching negative signs carefully."
            )
        elif sub_variant == "triangle_area_oab":
            oa = abs(params["x_int"])
            ob = abs(params["y_int"])
            raw_distractors.extend([oa * ob, oa + ob, ans_dec + dec(2), ans_dec + dec(1)])
            misconceptions[_sa_plain_num(oa * ob)] = (
                "Remember the factor $\\dfrac{1}{2}$ in the area of a triangle: $\\text{Area} = \\dfrac{1}{2} \\times OA \\times OB$."
            )
            misconceptions[_sa_plain_num(oa + ob)] = (
                "Multiply the base $OA$ and height $OB$ and halve the product rather than adding them."
            )
            hint1 = (
                "First find both the $x$-intercept (set $y = 0$) and the $y$-intercept (set $x = 0$) to get the positive lengths $OA$ and $OB$."
            )
            hint2 = (
                "Because the axes meet at $90^\\circ$, use $\\text{Area of }\\triangle OAB = \\dfrac{1}{2} \\times OA \\times OB$."
            )
        elif sub_variant == "origin_distance":
            raw_distractors.extend(
                [params["x_int"], abs(params["y_int"]), ans_dec + dec(1), ans_dec + dec(2)]
            )
            misconceptions[_sa_plain_num(params["x_int"])] = (
                "Distance from the origin is always positive! Take the positive size of the $x$-intercept."
            )
            misconceptions[_sa_plain_num(abs(params["y_int"]))] = (
                "That is the distance to the $y$-intercept. Set $y = 0$ to find the $x$-intercept first."
            )
            hint1 = "Substitute $y = 0$ to calculate the $x$-intercept first."
            hint2 = (
                "Distance is always positive, so drop any negative sign to measure how many units the intercept is from $O(0\\ ;\\ 0)$."
            )
        else:
            raw_distractors.extend(
                [dec(params["y_start"]), dec(params["rate"]), ans_dec + dec(1), ans_dec + dec(2)]
            )
            misconceptions[str(params["y_start"])] = (
                "That is the $y$-intercept (the starting value when $x = 0$). Set $y = 0$ to find when zero remains."
            )
            misconceptions[str(params["rate"])] = (
                "That is the constant rate of decrease per unit time. Divide the starting value by the rate to find the $x$-intercept."
            )
            hint1 = (
                "When the quantity reaches zero, $y = 0$. Substitute $y = 0$ into the equation and solve for $x$."
            )
            hint2 = (
                "Isolate the $x$-term on one side, then divide the starting value by the constant rate."
            )
        misconceptions[_sa_plain_num(-ans_dec)] = (
            "Check your sign carefully before finalising your answer."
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
    """Sample concept-aligned worked-example parameters with distinct answer (before building diagrams)."""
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
class StraightLineInterceptsGenerator(QuestionGenerator):
    """Atomic micro-generator for gr9_pfa_015: Intercepts of Straight-Line Graphs."""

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

        if len(misconceptions) < 2 and "ans_dec" in params:
            alt_key = _sa_plain_num(params["ans_dec"] + dec(1))
            if alt_key not in rendered["target_list"]:
                misconceptions[alt_key] = (
                    "Double-check your substitution and arithmetic step by step with one equals sign per line."
                )

        seed_params_safe: dict[str, Any] = {
            k: (_sa_plain_num(v) if isinstance(v, Decimal) else v)
            for k, v in params.items()
        }
        if "ans_dec" in params:
            seed_params_safe["ans_float"] = float(params["ans_dec"])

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
