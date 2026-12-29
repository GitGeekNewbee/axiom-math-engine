"""Standalone micro-generator for gr9_mea_004: Area and Perimeter of a Trapezium."""

from __future__ import annotations

import random
from decimal import Decimal
from typing import Any

from app.curriculum.loader import NodeRecord
from app.generators.base import (
    GeneratedProblemBundle,
    InteractiveWorkedExample,
    QuestionGenerator,
    SocraticStepServerOnly,
)
from app.generators.registry import register_node_generator
from app.generators.spec_engine import load_node_spec
from app.notation.ast_forms import RequiredASTForm

from generators.grade9._common import (
    build_geometry_worked_example,
    build_spec_bundle,
    make_rng,
    sanitize_geometry_misconceptions,
)
from generators.grade9._measurement_2d import (
    TRAPEZIUM_VERTEX_SETS,
    build_numeric_mc_options,
    build_trapezium_diagram,
    convert_length,
    find_task_by_id,
    format_diagram_length,
    format_sa_canonical,
    format_sa_latex,
    pick_from_pool,
    select_cycled_slot,
    to_dec,
    unit_conversion_step_latex,
)

NODE_ID = "gr9_mea_004"

_RULE_SUMMARY_BY_KP: dict[int, str] = {
    1: (
        "**Area of a Trapezium ($A = \\dfrac{1}{2}(a + b)h$):**\n"
        "1. Identify the two **parallel sides** ($a$ and $b$, marked with arrows) and **add them inside brackets** first.\n"
        "2. Multiply by the **perpendicular height** ($h$, marked with $90^\\circ$) and halve — never use a slanted side."
    ),
    2: (
        "**Rotated Trapeziums, Perimeter, and Unit Conversion:**\n"
        "1. Follow the **parallel arrows** even when the trapezium is rotated vertically to find $a$ and $b$, and the $90^\\circ$ square for $h$.\n"
        "2. Convert all measurements to the same unit first ($10\\text{ mm} = 1\\text{ cm}$; $100\\text{ cm} = 1\\text{ m}$). Perimeter adds all four outer sides."
    ),
    3: (
        "**Reverse-Solving Height or an Unknown Parallel Side:**\n"
        "1. Double area $A$ first to clear $\\dfrac{1}{2}$: $2A = (a + b)h$.\n"
        "2. Solve for height $h = \\dfrac{2A}{a + b}$, or find the sum $a + b = \\dfrac{2A}{h}$ and subtract the known parallel side."
    ),
    4: (
        "**Trapezium + Pythagoras:**\n"
        "1. Drop a perpendicular height to form a right-angled triangle (base $= b - a$ in a right-angled trapezium, or $\\dfrac{b - a}{2}$ in an isosceles trapezium).\n"
        "2. Use Pythagoras to find $h$, then substitute into $A = \\dfrac{1}{2}(a + b)h$."
    ),
}

_TIER_SLOTS: dict[int, list[tuple[str, str | None]]] = {
    1: [
        ("trap_area_general_horizontal", None),
        ("trap_area_right_angled", None),
    ],
    2: [
        ("trap_area_rotated_vertical", "same_unit"),
        ("trap_perimeter_rotated_unit_conv", "mm_to_cm"),
        ("trap_area_rotated_vertical", "unit_conv"),
        ("trap_perimeter_rotated_unit_conv", "cm_to_m"),
    ],
    3: [
        ("trap_reverse_height", None),
        ("trap_reverse_parallel_side", None),
    ],
    4: [
        ("trap_pythagoras_right_area", None),
        ("trap_pythagoras_isosceles_area", None),
    ],
}

# KP 1a: General horizontal trapezium (a, b, h, s, unit)
# Strict guards: b > a >= 4, s > h >= 4, A distinct from ALL 4 traps.
_KP1_GENERAL_POOL: tuple[tuple[int, int, int, int, str], ...] = (
    (6, 12, 5, 7, "cm"),
    (8, 14, 6, 8, "cm"),
    (7, 15, 6, 9, "cm"),
    (9, 17, 4, 6, "cm"),
    (5, 13, 6, 8, "cm"),
    (10, 16, 7, 9, "m"),
    (6, 14, 7, 10, "cm"),
    (8, 18, 5, 8, "cm"),
    (9, 15, 8, 11, "m"),
    (11, 19, 6, 9, "cm"),
    (7, 13, 8, 10, "cm"),
    (10, 18, 5, 8, "m"),
    (12, 20, 7, 10, "cm"),
    (5, 11, 8, 10, "cm"),
    (8, 16, 9, 12, "cm"),
    (9, 19, 6, 9, "m"),
)

# KP 1b: Right-angled trapezium (a, b, h, s, unit)
_KP1_RIGHT_POOL: tuple[tuple[int, int, int, int, str], ...] = (
    (6, 10, 5, 7, "cm"),
    (7, 13, 4, 7, "cm"),
    (9, 15, 6, 9, "cm"),
    (5, 11, 8, 10, "cm"),
    (8, 16, 6, 10, "cm"),
    (10, 18, 7, 11, "m"),
    (6, 14, 6, 10, "cm"),
    (9, 17, 6, 10, "cm"),
    (11, 17, 8, 10, "m"),
    (7, 15, 6, 10, "cm"),
    (10, 16, 8, 10, "cm"),
    (12, 18, 8, 10, "m"),
    (8, 14, 8, 10, "cm"),
    (6, 16, 5, 11, "cm"),
    (9, 19, 5, 11, "cm"),
    (11, 19, 6, 10, "m"),
)

# KP 2a: Rotated vertical trapezium (a, b, h, s, unit) — parallel sides run vertically!
_KP2_ROTATED_SAME_POOL: tuple[tuple[int, int, int, int, str], ...] = (
    (5, 11, 6, 8, "cm"),
    (7, 13, 6, 9, "cm"),
    (8, 14, 5, 7, "cm"),
    (6, 16, 7, 10, "cm"),
    (9, 15, 6, 8, "m"),
    (10, 18, 6, 9, "cm"),
    (7, 15, 8, 11, "cm"),
    (8, 16, 7, 10, "m"),
    (9, 17, 5, 8, "cm"),
    (11, 19, 8, 11, "cm"),
    (6, 14, 8, 10, "m"),
    (10, 16, 9, 12, "cm"),
)

# KP 2a unit-conversion sub-variant: (a_conv, b_conv, h_conv, s_conv, raw_unit, tgt_unit) where h is in raw_unit
_KP2_ROTATED_CONV_POOL: tuple[tuple[Decimal, Decimal, Decimal, Decimal, str, str], ...] = (
    (Decimal("6"), Decimal("14"), Decimal("5"), Decimal("7"), "mm", "cm"),
    (Decimal("8"), Decimal("16"), Decimal("6"), Decimal("9"), "mm", "cm"),
    (Decimal("7"), Decimal("13"), Decimal("8"), Decimal("11"), "mm", "cm"),
    (Decimal("9"), Decimal("15"), Decimal("4"), Decimal("7"), "mm", "cm"),
    (Decimal("10"), Decimal("18"), Decimal("5"), Decimal("8"), "mm", "cm"),
    (Decimal("5"), Decimal("15"), Decimal("7"), Decimal("10"), "mm", "cm"),
    (Decimal("4"), Decimal("10"), Decimal("3"), Decimal("5"), "cm", "m"),
    (Decimal("6"), Decimal("12"), Decimal("4"), Decimal("6"), "cm", "m"),
    (Decimal("5"), Decimal("11"), Decimal("2.5"), Decimal("4"), "cm", "m"),
    (Decimal("7"), Decimal("13"), Decimal("3.5"), Decimal("5"), "cm", "m"),
    (Decimal("8"), Decimal("14"), Decimal("4.5"), Decimal("6"), "cm", "m"),
    (Decimal("6"), Decimal("10"), Decimal("3.5"), Decimal("5"), "cm", "m"),
)

# KP 2b: Perimeter with unit conversion (a_conv, b_conv, s1, s2, h_distractor, raw_unit, tgt_unit)
_KP2_PERIM_MM_CM_POOL: tuple[tuple[Decimal, Decimal, Decimal, Decimal, Decimal], ...] = (
    (Decimal("6"), Decimal("14"), Decimal("7"), Decimal("8"), Decimal("5")),
    (Decimal("8"), Decimal("16"), Decimal("7"), Decimal("9"), Decimal("6")),
    (Decimal("9"), Decimal("15"), Decimal("6"), Decimal("8"), Decimal("5")),
    (Decimal("7"), Decimal("17"), Decimal("8"), Decimal("9"), Decimal("6")),
    (Decimal("10"), Decimal("18"), Decimal("7"), Decimal("10"), Decimal("6")),
    (Decimal("5.5"), Decimal("13.5"), Decimal("7"), Decimal("8"), Decimal("5")),
    (Decimal("6.5"), Decimal("14.5"), Decimal("8"), Decimal("9"), Decimal("6")),
    (Decimal("8.5"), Decimal("15.5"), Decimal("6"), Decimal("7"), Decimal("5")),
    (Decimal("9.5"), Decimal("17.5"), Decimal("7"), Decimal("9"), Decimal("6")),
    (Decimal("11"), Decimal("19"), Decimal("8"), Decimal("10"), Decimal("7")),
    (Decimal("7.5"), Decimal("16.5"), Decimal("8"), Decimal("10"), Decimal("6")),
    (Decimal("12"), Decimal("20"), Decimal("7"), Decimal("9"), Decimal("6")),
)

_KP2_PERIM_CM_M_POOL: tuple[tuple[Decimal, Decimal, Decimal, Decimal, Decimal], ...] = (
    (Decimal("3.5"), Decimal("7.5"), Decimal("4"), Decimal("5"), Decimal("3")),
    (Decimal("4.5"), Decimal("9.5"), Decimal("5"), Decimal("6"), Decimal("4")),
    (Decimal("2.5"), Decimal("6.5"), Decimal("4"), Decimal("5"), Decimal("3")),
    (Decimal("5.5"), Decimal("10.5"), Decimal("6"), Decimal("7"), Decimal("5")),
    (Decimal("3.2"), Decimal("8.8"), Decimal("5"), Decimal("6"), Decimal("4")),
    (Decimal("4.2"), Decimal("9.8"), Decimal("6"), Decimal("7"), Decimal("5")),
    (Decimal("6.5"), Decimal("12.5"), Decimal("5"), Decimal("7"), Decimal("4")),
    (Decimal("5.2"), Decimal("11.8"), Decimal("6"), Decimal("8"), Decimal("5")),
    (Decimal("3.8"), Decimal("8.2"), Decimal("4"), Decimal("5"), Decimal("3")),
    (Decimal("4.8"), Decimal("10.2"), Decimal("5"), Decimal("6"), Decimal("4")),
    (Decimal("6.2"), Decimal("13.8"), Decimal("6"), Decimal("7"), Decimal("5")),
    (Decimal("7.5"), Decimal("14.5"), Decimal("7"), Decimal("8"), Decimal("6")),
)

# KP 3a: Reverse height (a, b, h, unit) -> A = ((a + b) * h) // 2
_KP3_REV_HEIGHT_POOL: tuple[tuple[int, int, int, str], ...] = (
    (6, 14, 7, "cm"),
    (8, 12, 9, "cm"),
    (7, 15, 8, "cm"),
    (9, 17, 6, "cm"),
    (10, 18, 7, "cm"),
    (5, 15, 9, "m"),
    (8, 16, 11, "cm"),
    (11, 19, 8, "cm"),
    (6, 18, 7, "m"),
    (9, 15, 10, "cm"),
    (7, 17, 9, "cm"),
    (12, 20, 6, "m"),
    (10, 14, 11, "cm"),
    (8, 18, 10, "cm"),
    (11, 17, 9, "cm"),
    (13, 19, 7, "m"),
)

# KP 3b: Reverse parallel side (a, b, h, unit) with h even so (a+b) integer cleanly
_KP3_REV_SIDE_POOL: tuple[tuple[int, int, int, str], ...] = (
    (6, 14, 6, "cm"),
    (8, 16, 8, "cm"),
    (5, 13, 10, "cm"),
    (9, 17, 6, "cm"),
    (7, 19, 8, "cm"),
    (10, 18, 10, "m"),
    (6, 15, 8, "cm"),
    (8, 19, 6, "cm"),
    (11, 21, 8, "m"),
    (7, 16, 10, "cm"),
    (9, 20, 6, "cm"),
    (12, 22, 8, "m"),
    (5, 14, 12, "cm"),
    (8, 17, 10, "cm"),
    (10, 21, 6, "cm"),
    (9, 18, 12, "m"),
)

# KP 4a: Right-angled trapezium + Pythagoras: (a, b, leg, h, s, unit) where b - a == leg and leg^2 + h^2 == s^2
_KP4_RIGHT_PYTH_POOL: tuple[tuple[int, int, int, int, int, str], ...] = (
    (6, 9, 3, 4, 5, "cm"),
    (8, 12, 4, 3, 5, "cm"),
    (9, 14, 5, 12, 13, "cm"),
    (7, 19, 12, 5, 13, "cm"),
    (8, 14, 6, 8, 10, "cm"),
    (10, 18, 8, 6, 10, "m"),
    (9, 17, 8, 15, 17, "cm"),
    (6, 21, 15, 8, 17, "cm"),
    (10, 19, 9, 12, 15, "cm"),
    (11, 23, 12, 9, 15, "m"),
    (12, 19, 7, 24, 25, "cm"),
    (10, 22, 12, 16, 20, "cm"),
    (14, 29, 15, 20, 25, "m"),
    (11, 21, 10, 24, 26, "cm"),
    (8, 11, 3, 4, 5, "m"),
    (12, 18, 6, 8, 10, "cm"),
)

# KP 4b: Isosceles trapezium + Pythagoras: (a, b, leg, h, s, unit) where (b - a)/2 == leg and leg^2 + h^2 == s^2
_KP4_ISO_PYTH_POOL: tuple[tuple[int, int, int, int, int, str], ...] = (
    (6, 12, 3, 4, 5, "cm"),
    (8, 16, 4, 3, 5, "cm"),
    (10, 20, 5, 12, 13, "cm"),
    (7, 19, 6, 8, 10, "cm"),
    (9, 25, 8, 6, 10, "cm"),
    (8, 24, 8, 15, 17, "m"),
    (10, 28, 9, 12, 15, "cm"),
    (6, 30, 12, 5, 13, "cm"),
    (8, 32, 12, 9, 15, "m"),
    (12, 26, 7, 24, 25, "cm"),
    (10, 34, 12, 16, 20, "cm"),
    (12, 32, 10, 24, 26, "m"),
    (14, 26, 6, 8, 10, "cm"),
    (9, 15, 3, 4, 5, "m"),
    (11, 21, 5, 12, 13, "cm"),
    (12, 28, 8, 15, 17, "cm"),
)


def _assert_trap_area_guards(a: Decimal, b: Decimal, h: Decimal, s: Decimal) -> None:
    area = (a + b) * h / Decimal("2")
    assert b > a and s > h
    assert area != (a * b * h) / Decimal("2")
    assert area != a * b * h
    assert area != (a + b) * h
    assert area != a / Decimal("2") + b * h
    assert area != a + b * h / Decimal("2")
    assert area != (a + b) * s / Decimal("2")


for _a, _b, _h, _s, _ in _KP1_GENERAL_POOL + _KP1_RIGHT_POOL + _KP2_ROTATED_SAME_POOL:
    _assert_trap_area_guards(to_dec(_a), to_dec(_b), to_dec(_h), to_dec(_s))
for _a_d, _b_d, _h_d, _s_d, _, _ in _KP2_ROTATED_CONV_POOL:
    _assert_trap_area_guards(_a_d, _b_d, _h_d, _s_d)
for _a, _b, _l, _h, _s, _ in _KP4_RIGHT_PYTH_POOL:
    assert _b - _a == _l and _l * _l + _h * _h == _s * _s
    _assert_trap_area_guards(to_dec(_a), to_dec(_b), to_dec(_h), to_dec(_s))
for _a, _b, _l, _h, _s, _ in _KP4_ISO_PYTH_POOL:
    assert (_b - _a) == 2 * _l and _l * _l + _h * _h == _s * _s
    _assert_trap_area_guards(to_dec(_a), to_dec(_b), to_dec(_h), to_dec(_s))


def _pick_vertices(seed: int | None, occ: int, salt: int) -> tuple[str, str, str, str]:
    idx = ((seed or 1) * 5 + occ * 3 + salt) % len(TRAPEZIUM_VERTEX_SETS)
    v0, v1, v2, v3, _ = TRAPEZIUM_VERTEX_SETS[idx]
    return (v0, v1, v2, v3)


def _sample_params(
    task_id: str,
    sub_variant: str | None,
    seed: int | None,
    rng: random.Random,
    occ: int,
) -> dict[str, Any]:
    verts = _pick_vertices(seed, occ, salt=len(task_id))
    qname = "".join(verts)

    if task_id in ("trap_area_general_horizontal", "trap_area_right_angled"):
        pool = _KP1_GENERAL_POOL if task_id == "trap_area_general_horizontal" else _KP1_RIGHT_POOL
        salt = 11 if task_id == "trap_area_general_horizontal" else 17
        a, b, h, s, unit = pick_from_pool(pool, NODE_ID, seed, rng, salt=salt, occ=occ)
        area_dec = to_dec((a + b) * h) / Decimal("2")
        return {
            "verts": verts,
            "qname": qname,
            "a": a,
            "b": b,
            "h": h,
            "s": s,
            "unit": unit,
            "area_val": float(area_dec),
            "ans_dec": area_dec,
            "sub_variant": "general" if task_id == "trap_area_general_horizontal" else "right_angled",
        }

    if task_id == "trap_area_rotated_vertical":
        sv = sub_variant if sub_variant in ("same_unit", "unit_conv") else "same_unit"
        if sv == "same_unit":
            a_i, b_i, h_i, s_i, unit = pick_from_pool(
                _KP2_ROTATED_SAME_POOL, NODE_ID, seed, rng, salt=23, occ=occ
            )
            a_d, b_d, h_d, s_d = to_dec(a_i), to_dec(b_i), to_dec(h_i), to_dec(s_i)
            raw_h_d, raw_u = h_d, unit
        else:
            a_d, b_d, h_d, s_d, raw_u, unit = pick_from_pool(
                _KP2_ROTATED_CONV_POOL, NODE_ID, seed, rng, salt=29, occ=occ
            )
            raw_h_d = convert_length(h_d, unit, raw_u)
        area_dec = (a_d + b_d) * h_d / Decimal("2")
        return {
            "verts": verts,
            "qname": qname,
            "sub_variant": sv,
            "a": float(a_d),
            "b": float(b_d),
            "h": float(h_d),
            "s": float(s_d),
            "a_dec": a_d,
            "b_dec": b_d,
            "h_dec": h_d,
            "s_dec": s_d,
            "raw_h_dec": raw_h_d,
            "raw_unit": raw_u,
            "unit": unit,
            "area_val": float(area_dec),
            "ans_dec": area_dec,
        }

    if task_id == "trap_perimeter_rotated_unit_conv":
        sv = sub_variant if sub_variant in ("mm_to_cm", "cm_to_m") else "mm_to_cm"
        if sv == "mm_to_cm":
            a_d, b_d, s1_d, s2_d, h_d = pick_from_pool(
                _KP2_PERIM_MM_CM_POOL, NODE_ID, seed, rng, salt=31, occ=occ
            )
            raw_u, unit = "mm", "cm"
        else:
            a_d, b_d, s1_d, s2_d, h_d = pick_from_pool(
                _KP2_PERIM_CM_M_POOL, NODE_ID, seed, rng, salt=37, occ=occ
            )
            raw_u, unit = "cm", "m"
        a_raw_d = convert_length(a_d, unit, raw_u)
        perim_dec = a_d + b_d + s1_d + s2_d
        return {
            "verts": verts,
            "qname": qname,
            "sub_variant": sv,
            "a": float(a_d),
            "b": float(b_d),
            "s1": float(s1_d),
            "s2": float(s2_d),
            "h": float(h_d),
            "a_dec": a_d,
            "b_dec": b_d,
            "s1_dec": s1_d,
            "s2_dec": s2_d,
            "h_dec": h_d,
            "a_raw": float(a_raw_d),
            "a_raw_dec": a_raw_d,
            "raw_unit": raw_u,
            "unit": unit,
            "perim_val": float(perim_dec),
            "ans_dec": perim_dec,
        }

    if task_id == "trap_reverse_height":
        a, b, h, unit = pick_from_pool(_KP3_REV_HEIGHT_POOL, NODE_ID, seed, rng, salt=41, occ=occ)
        area = ((a + b) * h) // 2
        return {
            "verts": verts,
            "qname": qname,
            "a": a,
            "b": b,
            "h": h,
            "unit": unit,
            "area_val": area,
            "ans_dec": to_dec(h),
            "sub_variant": "rev_h",
        }

    if task_id == "trap_reverse_parallel_side":
        a, b, h, unit = pick_from_pool(_KP3_REV_SIDE_POOL, NODE_ID, seed, rng, salt=43, occ=occ)
        area = ((a + b) * h) // 2
        return {
            "verts": verts,
            "qname": qname,
            "a": a,
            "b": b,
            "h": h,
            "unit": unit,
            "area_val": area,
            "ans_dec": to_dec(b),
            "sub_variant": "rev_b",
        }

    if task_id == "trap_pythagoras_right_area":
        a, b, leg, h, s, unit = pick_from_pool(_KP4_RIGHT_PYTH_POOL, NODE_ID, seed, rng, salt=47, occ=occ)
        area_dec = to_dec((a + b) * h) / Decimal("2")
        return {
            "verts": verts,
            "qname": qname,
            "a": a,
            "b": b,
            "leg": leg,
            "h": h,
            "s": s,
            "unit": unit,
            "area_val": float(area_dec),
            "ans_dec": area_dec,
            "sub_variant": "right_pyth",
        }

    if task_id == "trap_pythagoras_isosceles_area":
        a, b, leg, h, s, unit = pick_from_pool(_KP4_ISO_PYTH_POOL, NODE_ID, seed, rng, salt=53, occ=occ)
        area_dec = to_dec((a + b) * h) / Decimal("2")
        return {
            "verts": verts,
            "qname": qname,
            "a": a,
            "b": b,
            "leg": leg,
            "h": h,
            "s": s,
            "unit": unit,
            "area_val": float(area_dec),
            "ans_dec": area_dec,
            "sub_variant": "iso_pyth",
        }

    raise ValueError(f"Unsupported task_id '{task_id}' in {NODE_ID}")


def _build_diagram(task_id: str, params: dict[str, Any], seed: int) -> dict[str, Any]:
    verts = params["verts"]
    unit = params["unit"]
    qname = params["qname"]

    if task_id == "trap_area_general_horizontal":
        return build_trapezium_diagram(
            seed=seed,
            vertices=verts,
            orientation="horizontal",
            shape_variant="general",
            top_label=format_diagram_length(params["a"], unit),
            bottom_label=format_diagram_length(params["b"], unit),
            height_label=format_diagram_length(params["h"], unit),
            right_slant_label=format_diagram_length(params["s"], unit),
            alt_text=(
                f"Trapezium {qname} with horizontal parallel sides {params['a']} {unit} and "
                f"{params['b']} {unit}, dashed height {params['h']} {unit}, and slant side {params['s']} {unit}."
            ),
        )

    if task_id == "trap_area_right_angled":
        return build_trapezium_diagram(
            seed=seed,
            vertices=verts,
            orientation="horizontal",
            shape_variant="right_angled",
            top_label=format_diagram_length(params["a"], unit),
            bottom_label=format_diagram_length(params["b"], unit),
            height_label=format_diagram_length(params["h"], unit),
            right_slant_label=format_diagram_length(params["s"], unit),
            alt_text=(
                f"Right-angled trapezium {qname} with parallel sides {params['a']} {unit} and "
                f"{params['b']} {unit}, perpendicular side {params['h']} {unit}, and slant side {params['s']} {unit}."
            ),
        )

    if task_id == "trap_area_rotated_vertical":
        h_lbl = format_diagram_length(params["raw_h_dec"], params["raw_unit"])
        return build_trapezium_diagram(
            seed=seed,
            vertices=verts,
            orientation="vertical",
            shape_variant="general",
            top_label=format_diagram_length(params["a_dec"], unit),
            bottom_label=format_diagram_length(params["b_dec"], unit),
            height_label=h_lbl,
            right_slant_label=format_diagram_length(params["s_dec"], unit),
            alt_text=(
                f"Rotated trapezium {qname} with vertical parallel sides {params['a_dec']} {unit} "
                f"and {params['b_dec']} {unit}, horizontal perpendicular height {h_lbl}, and slant side {params['s_dec']} {unit}."
            ),
        )

    if task_id == "trap_perimeter_rotated_unit_conv":
        a_lbl = format_diagram_length(params["a_raw_dec"], params["raw_unit"])
        return build_trapezium_diagram(
            seed=seed,
            vertices=verts,
            orientation="vertical" if seed % 2 == 0 else "horizontal",
            shape_variant="general",
            top_label=a_lbl,
            bottom_label=format_diagram_length(params["b_dec"], unit),
            height_label=format_diagram_length(params["h_dec"], unit),
            left_slant_label=format_diagram_length(params["s1_dec"], unit),
            right_slant_label=format_diagram_length(params["s2_dec"], unit),
            alt_text=(
                f"Trapezium {qname} with outer sides {a_lbl}, {params['b_dec']} {unit}, "
                f"{params['s1_dec']} {unit}, and {params['s2_dec']} {unit}."
            ),
        )

    if task_id == "trap_reverse_height":
        return build_trapezium_diagram(
            seed=seed,
            vertices=verts,
            orientation="horizontal",
            shape_variant="general",
            top_label=format_diagram_length(params["a"], unit),
            bottom_label=format_diagram_length(params["b"], unit),
            height_label="h",
            alt_text=(
                f"Trapezium {qname} with parallel sides {params['a']} {unit} and {params['b']} "
                f"{unit}, and unknown perpendicular height h."
            ),
        )

    if task_id == "trap_reverse_parallel_side":
        return build_trapezium_diagram(
            seed=seed,
            vertices=verts,
            orientation="horizontal",
            shape_variant="general",
            top_label=format_diagram_length(params["a"], unit),
            bottom_label="b",
            height_label=format_diagram_length(params["h"], unit),
            alt_text=(
                f"Trapezium {qname} with top parallel side {params['a']} {unit}, height "
                f"{params['h']} {unit}, and unknown bottom parallel side b."
            ),
        )

    if task_id == "trap_pythagoras_right_area":
        return build_trapezium_diagram(
            seed=seed,
            vertices=verts,
            orientation="horizontal",
            shape_variant="right_angled",
            top_label=format_diagram_length(params["a"], unit),
            bottom_label=format_diagram_length(params["b"], unit),
            height_label="h",
            right_slant_label=format_diagram_length(params["s"], unit),
            show_right_drop_altitude=True,
            alt_text=(
                f"Right-angled trapezium {qname} with parallel sides {params['a']} {unit} and "
                f"{params['b']} {unit}, slant side {params['s']} {unit}, and dashed dropped height h."
            ),
        )

    # trap_pythagoras_isosceles_area
    return build_trapezium_diagram(
        seed=seed,
        vertices=verts,
        orientation="horizontal",
        shape_variant="isosceles",
        top_label=format_diagram_length(params["a"], unit),
        bottom_label=format_diagram_length(params["b"], unit),
        height_label="h",
        right_slant_label=format_diagram_length(params["s"], unit),
        alt_text=(
            f"Isosceles trapezium {qname} with parallel sides {params['a']} {unit} and "
            f"{params['b']} {unit}, equal slant sides {params['s']} {unit}, and dashed height h."
        ),
    )


def _render_problem(
    task_id: str,
    params: dict[str, Any],
    rng: random.Random,
    *,
    seed: int,
) -> dict[str, Any]:
    diagram = _build_diagram(task_id, params, seed)
    qname = params["qname"]
    unit = params["unit"]
    ans_dec: Decimal = params["ans_dec"]
    canon = format_sa_canonical(ans_dec, decimals=2, strip_trailing_zeros=True)

    if task_id in ("trap_area_general_horizontal", "trap_area_right_angled"):
        a, b, h, s = params["a"], params["b"], params["h"], params["s"]
        shape_prefix = "Right-angled trapezium" if task_id == "trap_area_right_angled" else "Trapezium"
        height_word = "perpendicular side" if task_id == "trap_area_right_angled" else "perpendicular height"
        prompt = (
            f"{shape_prefix} ${qname}$ has parallel sides $a = {a}\\text{{ {unit}}}$ and "
            f"$b = {b}\\text{{ {unit}}}$, {height_word} $h = {h}\\text{{ {unit}}}$, and slant "
            f"side $s = {s}\\text{{ {unit}}}$. Calculate the area (in $\\text{{{unit}}}^2$). "
            f"Enter the numeric value only."
        )
        steps = [
            "$A = \\dfrac{1}{2}(a + b)h$",
            f"$A = \\dfrac{{1}}{{2}}({a} + {b}) \\times {h}$",
            f"$A = \\dfrac{{1}}{{2}} \\times {a + b} \\times {h}$",
            f"$A = {format_sa_latex(ans_dec)}\\text{{ {unit}}}^2$",
        ]
        mc_options, correct_opt = build_numeric_mc_options(
            ans_dec,
            [(a + b) * h, to_dec((a + b) * s) / Decimal("2"), to_dec(a * b * h) / Decimal("2")],
            rng,
            unit_latex=f"\\text{{ {unit}}}^2",
        )
        misconceptions = {
            format_sa_canonical((a + b) * h): "Remember the $\\dfrac{1}{2}$ in $A = \\dfrac{1}{2}(a + b)h$.",
            format_sa_canonical(to_dec((a + b) * s) / Decimal("2")): "Use perpendicular height $h$, not slant side $s$.",
            format_sa_canonical(to_dec(a * b * h) / Decimal("2")): "Add parallel sides $(a + b)$; do not multiply $a \\times b$.",
        }
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex=f"Add the two parallel sides inside brackets first: $a + b = {a} + {b}$.",
                expected_sub_answer_exprs=[canon],
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex=f"Now compute $A = \\dfrac{{1}}{{2}} \\times {a + b} \\times {h}$ (using perpendicular height $h$, not slant side $s$).",
                expected_sub_answer_exprs=[canon],
            ),
        ]
        return {
            "prompt": prompt,
            "target_list": [canon],
            "steps": steps,
            "diagram": diagram,
            "mc_options": mc_options,
            "correct_opt": correct_opt,
            "misconceptions": misconceptions,
            "socratic": socratic,
        }

    if task_id == "trap_area_rotated_vertical":
        a_d: Decimal = params["a_dec"]
        b_d: Decimal = params["b_dec"]
        h_d: Decimal = params["h_dec"]
        s_d: Decimal = params["s_dec"]
        raw_h_d: Decimal = params["raw_h_dec"]
        raw_u = params["raw_unit"]
        if params["sub_variant"] == "unit_conv":
            prompt = (
                f"Rotated trapezium ${qname}$ has vertical parallel sides "
                f"$a = {format_sa_latex(a_d)}\\text{{ {unit}}}$ and $b = {format_sa_latex(b_d)}\\text{{ {unit}}}$, "
                f"horizontal perpendicular height $h = {format_sa_latex(raw_h_d)}\\text{{ {raw_u}}}$, and "
                f"slant side $s = {format_sa_latex(s_d)}\\text{{ {unit}}}$. Convert to matching units and "
                f"calculate the area (in $\\text{{{unit}}}^2$). Enter the numeric value only."
            )
            steps = [
                unit_conversion_step_latex(raw_h_d, raw_u, h_d, unit),
                "$A = \\dfrac{1}{2}(a + b)h$",
                f"$A = \\dfrac{{1}}{{2}}({format_sa_latex(a_d)} + {format_sa_latex(b_d)}) \\times {format_sa_latex(h_d)}$",
                f"$A = \\dfrac{{1}}{{2}} \\times {format_sa_latex(a_d + b_d)} \\times {format_sa_latex(h_d)}$",
                f"$A = {format_sa_latex(ans_dec)}\\text{{ {unit}}}^2$",
            ]
        else:
            prompt = (
                f"Rotated trapezium ${qname}$ has vertical parallel sides "
                f"$a = {format_sa_latex(a_d)}\\text{{ {unit}}}$ and $b = {format_sa_latex(b_d)}\\text{{ {unit}}}$, "
                f"horizontal perpendicular height $h = {format_sa_latex(h_d)}\\text{{ {unit}}}$, and "
                f"slant side $s = {format_sa_latex(s_d)}\\text{{ {unit}}}$. Calculate the area "
                f"(in $\\text{{{unit}}}^2$). Enter the numeric value only."
            )
            steps = [
                "$A = \\dfrac{1}{2}(a + b)h$",
                f"$A = \\dfrac{{1}}{{2}}({format_sa_latex(a_d)} + {format_sa_latex(b_d)}) \\times {format_sa_latex(h_d)}$",
                f"$A = \\dfrac{{1}}{{2}} \\times {format_sa_latex(a_d + b_d)} \\times {format_sa_latex(h_d)}$",
                f"$A = {format_sa_latex(ans_dec)}\\text{{ {unit}}}^2$",
            ]
        mc_options, correct_opt = build_numeric_mc_options(
            ans_dec,
            [(a_d + b_d) * h_d, (a_d + b_d) * s_d / Decimal("2"), a_d * b_d * h_d / Decimal("2")],
            rng,
            unit_latex=f"\\text{{ {unit}}}^2",
        )
        misconceptions = {
            format_sa_canonical((a_d + b_d) * h_d): "Remember the $\\dfrac{1}{2}$ in $A = \\dfrac{1}{2}(a + b)h$.",
            format_sa_canonical((a_d + b_d) * s_d / Decimal("2")): "Use the perpendicular height marked with $90^\\circ$, not the slant side.",
        }
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex=f"Follow the parallel arrows to pick $a$ and $b$, convert units to $\\text{{{unit}}}$ if needed, and add $a + b$.",
                expected_sub_answer_exprs=[canon],
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex=f"Now compute $A = \\dfrac{{1}}{{2}} \\times {format_sa_latex(a_d + b_d)} \\times {format_sa_latex(h_d)}$.",
                expected_sub_answer_exprs=[canon],
            ),
        ]
        return {
            "prompt": prompt,
            "target_list": [canon],
            "steps": steps,
            "diagram": diagram,
            "mc_options": mc_options,
            "correct_opt": correct_opt,
            "misconceptions": misconceptions,
            "socratic": socratic,
        }

    if task_id == "trap_perimeter_rotated_unit_conv":
        a_d: Decimal = params["a_dec"]
        b_d: Decimal = params["b_dec"]
        s1_d: Decimal = params["s1_dec"]
        s2_d: Decimal = params["s2_dec"]
        h_d: Decimal = params["h_dec"]
        a_raw_d: Decimal = params["a_raw_dec"]
        raw_u = params["raw_unit"]
        prompt = (
            f"Trapezium ${qname}$ has outer sides $a = {format_sa_latex(a_raw_d)}\\text{{ {raw_u}}}$, "
            f"$b = {format_sa_latex(b_d)}\\text{{ {unit}}}$, ${format_sa_latex(s1_d)}\\text{{ {unit}}}$, "
            f"and ${format_sa_latex(s2_d)}\\text{{ {unit}}}$ (with internal height "
            f"$h = {format_sa_latex(h_d)}\\text{{ {unit}}}$). Convert to $\\text{{{unit}}}$ and "
            f"calculate the perimeter (in $\\text{{{unit}}}$). Enter the numeric value only."
        )
        steps = [
            unit_conversion_step_latex(a_raw_d, raw_u, a_d, unit),
            "$P = a + b + s_1 + s_2$",
            f"$P = {format_sa_latex(a_d)} + {format_sa_latex(b_d)} + {format_sa_latex(s1_d)} + {format_sa_latex(s2_d)}$",
            f"$P = {format_sa_latex(ans_dec)}\\text{{ {unit}}}$",
        ]
        mc_options, correct_opt = build_numeric_mc_options(
            ans_dec,
            [a_raw_d + b_d + s1_d + s2_d, ans_dec + h_d, (a_d + b_d) * h_d / Decimal("2")],
            rng,
            unit_latex=unit,
        )
        misconceptions = {
            format_sa_canonical(a_raw_d + b_d + s1_d + s2_d): f"Convert ${format_sa_latex(a_raw_d)}\\text{{ {raw_u}}}$ to $\\text{{{unit}}}$ before adding the sides.",
            format_sa_canonical(ans_dec + h_d): "Perimeter adds only the four outer sides — do not include the internal height $h$.",
        }
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex=f"First convert ${format_sa_latex(a_raw_d)}\\text{{ {raw_u}}}$ to $\\text{{{unit}}}$.",
                expected_sub_answer_exprs=[canon],
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex="Add only the four outer sides in matching units (ignore the internal height).",
                expected_sub_answer_exprs=[canon],
            ),
        ]
        return {
            "prompt": prompt,
            "target_list": [canon],
            "steps": steps,
            "diagram": diagram,
            "mc_options": mc_options,
            "correct_opt": correct_opt,
            "misconceptions": misconceptions,
            "socratic": socratic,
        }

    if task_id == "trap_reverse_height":
        a, b, h, area = params["a"], params["b"], params["h"], params["area_val"]
        prompt = (
            f"Trapezium ${qname}$ has area $A = {format_sa_latex(area)}\\text{{ {unit}}}^2$ and "
            f"parallel sides $a = {a}\\text{{ {unit}}}$ and $b = {b}\\text{{ {unit}}}$. "
            f"Calculate the perpendicular height $h$ (in $\\text{{{unit}}}$). "
            f"Enter the numeric value only."
        )
        steps = [
            "$A = \\dfrac{1}{2}(a + b)h$",
            f"${format_sa_latex(area)} = \\dfrac{{1}}{{2}}({a} + {b})h$",
            f"${format_sa_latex(2 * area)} = {a + b}h$",
            f"$h = \\dfrac{{{format_sa_latex(2 * area)}}}{{{a + b}}}$",
            f"$h = {h}\\text{{ {unit}}}$",
        ]
        mc_options, correct_opt = build_numeric_mc_options(
            ans_dec,
            [Decimal(area) / Decimal(a + b), a + b, h + 3],
            rng,
            unit_latex=unit,
        )
        misconceptions = {
            format_sa_canonical(Decimal(area) / Decimal(a + b)): "Remember to double the area ($2A$) before dividing by $(a + b)$.",
            format_sa_canonical(a + b): f"${a + b}$ is the sum $a + b$. Divide $2A = {2 * area}$ by ${a + b}$.",
        }
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex=f"Double the area ($2A = {2 * area}$) and find the sum of parallel sides ($a + b = {a + b}$).",
                expected_sub_answer_exprs=[canon],
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex=f"Now divide ${2 * area}$ by ${a + b}$ to find $h$.",
                expected_sub_answer_exprs=[canon],
            ),
        ]
        return {
            "prompt": prompt,
            "target_list": [canon],
            "steps": steps,
            "diagram": diagram,
            "mc_options": mc_options,
            "correct_opt": correct_opt,
            "misconceptions": misconceptions,
            "socratic": socratic,
        }

    if task_id == "trap_reverse_parallel_side":
        a, b, h, area = params["a"], params["b"], params["h"], params["area_val"]
        prompt = (
            f"Trapezium ${qname}$ has area $A = {format_sa_latex(area)}\\text{{ {unit}}}^2$, "
            f"perpendicular height $h = {h}\\text{{ {unit}}}$, and top parallel side "
            f"$a = {a}\\text{{ {unit}}}$. Calculate bottom parallel side $b$ (in $\\text{{{unit}}}$). "
            f"Enter the numeric value only."
        )
        steps = [
            "$A = \\dfrac{1}{2}(a + b)h$",
            f"${format_sa_latex(area)} = \\dfrac{{1}}{{2}}({a} + b) \\times {h}$",
            f"$a + b = \\dfrac{{{format_sa_latex(2 * area)}}}{{{h}}}$",
            f"${a} + b = {a + b}$",
            f"$b = {a + b} - {a}$",
            f"$b = {b}\\text{{ {unit}}}$",
        ]
        mc_options, correct_opt = build_numeric_mc_options(
            ans_dec,
            [a + b, Decimal(area) / Decimal(h) - a, a + b + a],
            rng,
            unit_latex=unit,
        )
        misconceptions = {
            format_sa_canonical(a + b): f"${a + b}$ is the sum $(a + b)$. Subtract $a = {a}$ to isolate $b$.",
            format_sa_canonical(Decimal(area) / Decimal(h) - a): "Double the area first ($2A$) before dividing by height $h$.",
        }
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex=f"First find the sum of parallel sides: $a + b = \\dfrac{{2 \\times {area}}}{{{h}}}$.",
                expected_sub_answer_exprs=[canon],
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex=f"Subtract the known parallel side $a = {a}$ from ${a + b}$.",
                expected_sub_answer_exprs=[canon],
            ),
        ]
        return {
            "prompt": prompt,
            "target_list": [canon],
            "steps": steps,
            "diagram": diagram,
            "mc_options": mc_options,
            "correct_opt": correct_opt,
            "misconceptions": misconceptions,
            "socratic": socratic,
        }

    # KP 4: Trapezium + Pythagoras (right-angled OR isosceles)
    a, b, leg, h, s = params["a"], params["b"], params["leg"], params["h"], params["s"]
    if task_id == "trap_pythagoras_right_area":
        prompt = (
            f"Right-angled trapezium ${qname}$ has parallel sides $a = {a}\\text{{ {unit}}}$ and "
            f"$b = {b}\\text{{ {unit}}}$, and slant side $s = {s}\\text{{ {unit}}}$. Drop a "
            f"perpendicular altitude to find height $h$ using Pythagoras, then calculate the area "
            f"(in $\\text{{{unit}}}^2$). Enter the numeric value only."
        )
        leg_step = f"$\\text{{Triangle base}} = {b} - {a}$"
        hint_leg = f"Drop a perpendicular altitude to form a right-angled triangle with base ${b} - {a} = {leg}$ and hypotenuse ${s}$."
    else:
        prompt = (
            f"Isosceles trapezium ${qname}$ has parallel sides $a = {a}\\text{{ {unit}}}$ and "
            f"$b = {b}\\text{{ {unit}}}$, and equal slant sides $s = {s}\\text{{ {unit}}}$. Drop a "
            f"perpendicular altitude to find height $h$ using Pythagoras, then calculate the area "
            f"(in $\\text{{{unit}}}^2$). Enter the numeric value only."
        )
        leg_step = f"$\\text{{Triangle base}} = \\dfrac{{{b} - {a}}}{{2}}$"
        hint_leg = f"In an isosceles trapezium, each end triangle has base $\\dfrac{{{b} - {a}}}{{2}} = {leg}$ and hypotenuse ${s}$."

    steps = [
        leg_step,
        f"$h^2 + {leg}^2 = {s}^2 \\quad (\\text{{Pythagoras}})$",
        f"$h^2 = {s * s} - {leg * leg}$",
        f"$h = {h}\\text{{ {unit}}}$",
        f"$A = \\dfrac{{1}}{{2}}({a} + {b}) \\times {h}$",
        f"$A = {format_sa_latex(ans_dec)}\\text{{ {unit}}}^2$",
    ]
    mc_options, correct_opt = build_numeric_mc_options(
        ans_dec,
        [(a + b) * h, to_dec((a + b) * s) / Decimal("2"), to_dec(a * b * h) / Decimal("2")],
        rng,
        unit_latex=f"\\text{{ {unit}}}^2",
    )
    misconceptions = {
        format_sa_canonical(to_dec((a + b) * s) / Decimal("2")): "Use Pythagoras to find perpendicular height $h$ first; do not substitute slant side $s$.",
        format_sa_canonical((a + b) * h): "Remember the $\\dfrac{1}{2}$ in $A = \\dfrac{1}{2}(a + b)h$.",
    }
    socratic = [
        SocraticStepServerOnly(
            step_index=0,
            hint_sa_latex=hint_leg,
            expected_sub_answer_exprs=[canon],
        ),
        SocraticStepServerOnly(
            step_index=1,
            hint_sa_latex=f"With $h = {h}$, compute $A = \\dfrac{{1}}{{2}}({a} + {b}) \\times {h}$.",
            expected_sub_answer_exprs=[canon],
        ),
    ]
    return {
        "prompt": prompt,
        "target_list": [canon],
        "steps": steps,
        "diagram": diagram,
        "mc_options": mc_options,
        "correct_opt": correct_opt,
        "misconceptions": misconceptions,
        "socratic": socratic,
    }


def _build_worked_example(
    task_id: str,
    kp_level: int,
    we_params: dict[str, Any],
    seed: int,
    spec_title: str,
) -> InteractiveWorkedExample:
    diagram = _build_diagram(task_id, we_params, seed)
    qname = we_params["qname"]
    unit = we_params["unit"]
    ans_dec: Decimal = we_params["ans_dec"]
    canon = format_sa_canonical(ans_dec, decimals=2, strip_trailing_zeros=True)
    rule_summary = _RULE_SUMMARY_BY_KP[kp_level]

    if task_id in ("trap_area_general_horizontal", "trap_area_right_angled"):
        a, b, h, s = we_params["a"], we_params["b"], we_params["h"], we_params["s"]
        hl_h = "seg_left" if task_id == "trap_area_right_angled" else "seg_altitude"
        hl_ang = "ang_right_left" if task_id == "trap_area_right_angled" else "ang_right"
        return build_geometry_worked_example(
            rule_summary_sa_latex=rule_summary,
            example_prompt_sa_latex=(
                f"Trapezium ${qname}$ has parallel sides $a = {a}\\text{{ {unit}}}$ and "
                f"$b = {b}\\text{{ {unit}}}$, perpendicular height $h = {h}\\text{{ {unit}}}$, and "
                f"slant side $s = {s}\\text{{ {unit}}}$. Calculate the area $A$ (in $\\text{{{unit}}}^2$)."
            ),
            solution_steps=[
                "$A = \\dfrac{1}{2}(a + b)h$",
                f"$A = \\dfrac{{1}}{{2}}({a} + {b}) \\times {h}$",
                f"$A = \\dfrac{{1}}{{2}} \\times {a + b} \\times {h}$",
            ],
            step_labels=[
                "Write the trapezium area formula with brackets around (a + b)",
                "Substitute parallel sides and perpendicular height (ignore slant side)",
                "Add the parallel sides inside the brackets first",
            ],
            step_highlight_ids=[
                ["seg_par_top", "seg_par_bottom"],
                ["seg_par_top", "seg_par_bottom", hl_h, hl_ang],
                ["seg_par_top", "seg_par_bottom", hl_h],
            ],
            faded_step_prompt_latex="$A = \\square$",
            faded_step_canonical_answer=canon,
            notebook_title=spec_title,
            diagram_spec=diagram,
        )

    if task_id == "trap_area_rotated_vertical":
        a_d: Decimal = we_params["a_dec"]
        b_d: Decimal = we_params["b_dec"]
        h_d: Decimal = we_params["h_dec"]
        s_d: Decimal = we_params["s_dec"]
        raw_h_d: Decimal = we_params["raw_h_dec"]
        raw_u = we_params["raw_unit"]
        we_steps: list[str] = []
        we_labels: list[str] = []
        we_hl: list[list[str] | None] = []
        if we_params["sub_variant"] == "unit_conv":
            we_steps.append(unit_conversion_step_latex(raw_h_d, raw_u, h_d, unit))
            we_labels.append(f"Convert height to matching {unit} units")
            we_hl.append(["seg_altitude"])
        we_steps.extend(
            [
                "$A = \\dfrac{1}{2}(a + b)h$",
                f"$A = \\dfrac{{1}}{{2}}({format_sa_latex(a_d)} + {format_sa_latex(b_d)}) \\times {format_sa_latex(h_d)}$",
                f"$A = \\dfrac{{1}}{{2}} \\times {format_sa_latex(a_d + b_d)} \\times {format_sa_latex(h_d)}$",
            ]
        )
        we_labels.extend(
            [
                "Identify parallel sides from the arrows (even when rotated)",
                "Substitute parallel sides and perpendicular height",
                "Add inside the brackets before multiplying",
            ]
        )
        we_hl.extend(
            [
                ["seg_par_top", "seg_par_bottom"],
                ["seg_par_top", "seg_par_bottom", "seg_altitude", "ang_right"],
                ["seg_par_top", "seg_par_bottom", "seg_altitude"],
            ]
        )
        return build_geometry_worked_example(
            rule_summary_sa_latex=rule_summary,
            example_prompt_sa_latex=(
                f"Rotated trapezium ${qname}$ has vertical parallel sides "
                f"$a = {format_sa_latex(a_d)}\\text{{ {unit}}}$ and $b = {format_sa_latex(b_d)}\\text{{ {unit}}}$, "
                f"perpendicular height $h = {format_sa_latex(raw_h_d)}\\text{{ {raw_u}}}$, and slant side "
                f"$s = {format_sa_latex(s_d)}\\text{{ {unit}}}$. Calculate the area $A$ (in $\\text{{{unit}}}^2$)."
            ),
            solution_steps=we_steps,
            step_labels=we_labels,
            step_highlight_ids=we_hl,
            faded_step_prompt_latex="$A = \\square$",
            faded_step_canonical_answer=canon,
            notebook_title=spec_title,
            diagram_spec=diagram,
        )

    if task_id == "trap_perimeter_rotated_unit_conv":
        a_d = we_params["a_dec"]
        b_d = we_params["b_dec"]
        s1_d = we_params["s1_dec"]
        s2_d = we_params["s2_dec"]
        a_raw_d = we_params["a_raw_dec"]
        raw_u = we_params["raw_unit"]
        return build_geometry_worked_example(
            rule_summary_sa_latex=rule_summary,
            example_prompt_sa_latex=(
                f"Trapezium ${qname}$ has outer sides ${format_sa_latex(a_raw_d)}\\text{{ {raw_u}}}$, "
                f"${format_sa_latex(b_d)}\\text{{ {unit}}}$, ${format_sa_latex(s1_d)}\\text{{ {unit}}}$, "
                f"and ${format_sa_latex(s2_d)}\\text{{ {unit}}}$. Calculate the perimeter $P$ (in $\\text{{{unit}}}$)."
            ),
            solution_steps=[
                unit_conversion_step_latex(a_raw_d, raw_u, a_d, unit),
                f"$P = {format_sa_latex(a_d)} + {format_sa_latex(b_d)} + {format_sa_latex(s1_d)} + {format_sa_latex(s2_d)}$",
            ],
            step_labels=[
                f"Convert {raw_u} to {unit} so all sides share the same unit",
                "Add all four outer sides (ignore internal height)",
            ],
            step_highlight_ids=[
                ["seg_par_top"],
                ["seg_par_top", "seg_par_bottom", "seg_left", "seg_right"],
            ],
            faded_step_prompt_latex="$P = \\square$",
            faded_step_canonical_answer=canon,
            notebook_title=spec_title,
            diagram_spec=diagram,
        )

    if task_id == "trap_reverse_height":
        a, b, area = we_params["a"], we_params["b"], we_params["area_val"]
        return build_geometry_worked_example(
            rule_summary_sa_latex=rule_summary,
            example_prompt_sa_latex=(
                f"Trapezium ${qname}$ has area $A = {format_sa_latex(area)}\\text{{ {unit}}}^2$ and "
                f"parallel sides $a = {a}\\text{{ {unit}}}$ and $b = {b}\\text{{ {unit}}}$. "
                f"Calculate perpendicular height $h$ (in $\\text{{{unit}}}$)."
            ),
            solution_steps=[
                f"${format_sa_latex(area)} = \\dfrac{{1}}{{2}}({a} + {b})h$",
                f"${format_sa_latex(2 * area)} = {a + b}h$",
                f"$h = \\dfrac{{{format_sa_latex(2 * area)}}}{{{a + b}}}$",
            ],
            step_labels=[
                "Substitute area and parallel sides into the formula",
                "Double both sides and add a + b inside the brackets",
                "Divide by the sum of parallel sides to isolate h",
            ],
            step_highlight_ids=[
                ["seg_par_top", "seg_par_bottom"],
                ["seg_par_top", "seg_par_bottom"],
                ["seg_altitude", "ang_right"],
            ],
            faded_step_prompt_latex="$h = \\square$",
            faded_step_canonical_answer=canon,
            notebook_title=spec_title,
            diagram_spec=diagram,
        )

    if task_id == "trap_reverse_parallel_side":
        a, b, h, area = we_params["a"], we_params["b"], we_params["h"], we_params["area_val"]
        return build_geometry_worked_example(
            rule_summary_sa_latex=rule_summary,
            example_prompt_sa_latex=(
                f"Trapezium ${qname}$ has area $A = {format_sa_latex(area)}\\text{{ {unit}}}^2$, "
                f"height $h = {h}\\text{{ {unit}}}$, and top parallel side $a = {a}\\text{{ {unit}}}$. "
                f"Calculate bottom parallel side $b$ (in $\\text{{{unit}}}$)."
            ),
            solution_steps=[
                f"${format_sa_latex(area)} = \\dfrac{{1}}{{2}}({a} + b) \\times {h}$",
                f"${a} + b = \\dfrac{{{format_sa_latex(2 * area)}}}{{{h}}}$",
                f"$b = {a + b} - {a}$",
            ],
            step_labels=[
                "Substitute area, height, and known parallel side",
                f"Double area and divide by h to get a + b = {a + b}",
                "Subtract known parallel side a to isolate b",
            ],
            step_highlight_ids=[
                ["seg_par_top", "seg_altitude"],
                ["seg_par_top", "seg_par_bottom"],
                ["seg_par_bottom"],
            ],
            faded_step_prompt_latex="$b = \\square$",
            faded_step_canonical_answer=canon,
            notebook_title=spec_title,
            diagram_spec=diagram,
        )

    # KP 4 Pythagoras worked examples
    a, b, leg, h, s = we_params["a"], we_params["b"], we_params["leg"], we_params["h"], we_params["s"]
    leg_step = (
        f"$\\text{{Triangle base}} = {b} - {a}$"
        if task_id == "trap_pythagoras_right_area"
        else f"$\\text{{Triangle base}} = \\dfrac{{{b} - {a}}}{{2}}$"
    )
    hl_right = "ang_right_drop" if task_id == "trap_pythagoras_right_area" else "ang_right"
    return build_geometry_worked_example(
        rule_summary_sa_latex=rule_summary,
        example_prompt_sa_latex=(
            f"Trapezium ${qname}$ has parallel sides $a = {a}\\text{{ {unit}}}$ and "
            f"$b = {b}\\text{{ {unit}}}$, and slant side $s = {s}\\text{{ {unit}}}$. "
            f"Find perpendicular height $h$ by Pythagoras, then calculate area $A$ (in $\\text{{{unit}}}^2$)."
        ),
        solution_steps=[
            leg_step,
            f"$h^2 + {leg}^2 = {s}^2 \\quad (\\text{{Pythagoras}})$",
            f"$h = {h}\\text{{ {unit}}}$",
            f"$A = \\dfrac{{1}}{{2}}({a} + {b}) \\times {h}$",
        ],
        step_labels=[
            f"Find the base of the right-angled triangle ({leg} {unit})",
            "Apply Pythagoras with slant side s as hypotenuse",
            "Take the positive square root to get perpendicular height h",
            "Substitute parallel sides and h into the trapezium area formula",
        ],
        step_highlight_ids=[
            ["seg_par_top", "seg_par_bottom"],
            ["seg_right", "seg_altitude", hl_right],
            ["seg_altitude"],
            ["seg_par_top", "seg_par_bottom", "seg_altitude"],
        ],
        faded_step_prompt_latex="$A = \\square$",
        faded_step_canonical_answer=canon,
        notebook_title=spec_title,
        diagram_spec=diagram,
    )


def _sample_distinct_we_params(
    task_id: str,
    sub_variant: str | None,
    kp_level: int,
    seed: int | None,
    occ: int,
    active_ans: str,
) -> tuple[dict[str, Any], int]:
    base_seed = seed if seed is not None else 1
    for attempt in range(1, 30):
        cand_seed = base_seed + attempt * 7 + 5
        cand_rng = make_rng(NODE_ID, kp_level, cand_seed, salt=700 + attempt)
        cand = _sample_params(task_id, sub_variant, cand_seed, cand_rng, occ=occ + attempt)
        cand_ans = format_sa_canonical(cand["ans_dec"], decimals=2, strip_trailing_zeros=True)
        if cand_ans != active_ans:
            return cand, cand_seed
    return _sample_params(task_id, sub_variant, base_seed + 99, make_rng(NODE_ID, kp_level, base_seed + 99, salt=999), occ=occ + 5), base_seed + 99


@register_node_generator(NODE_ID)
class AreaPerimeterTrapeziumGenerator(QuestionGenerator):
    """Atomic micro-generator for gr9_mea_004: Area and Perimeter of a Trapezium."""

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
        task_id, sub_variant, occ = select_cycled_slot(_TIER_SLOTS, kp_level, seed, rng)
        task = find_task_by_id(spec, task_id, NODE_ID)

        params = _sample_params(task_id, sub_variant, seed, rng, occ=occ)
        eff_seed = seed if seed is not None else rng.randint(1, 9999)
        rendered = _render_problem(task_id, params, rng, seed=eff_seed)

        active_ans = rendered["target_list"][0]
        we_params, we_seed = _sample_distinct_we_params(
            task_id, sub_variant, kp_level, seed, occ, active_ans
        )
        worked_example = _build_worked_example(
            task_id, kp_level, we_params, we_seed, str(spec["title"])
        )

        seed_params_safe: dict[str, Any] = {}
        for k, v in params.items():
            if k in ("verts", "ans_dec", "a_dec", "b_dec", "h_dec", "s_dec", "raw_h_dec", "s1_dec", "s2_dec", "a_raw_dec"):
                continue
            seed_params_safe[k] = float(v) if isinstance(v, Decimal) else v

        misconceptions = sanitize_geometry_misconceptions(
            rendered["misconceptions"],
            canonical_expr_strings=rendered["target_list"],
            socratic_steps=rendered["socratic"],
            fallback_base=max(10, int(params["ans_dec"])),
            fallback_msg="Check your parallel sides (a + b) inside brackets and perpendicular height h carefully.",
        )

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
            format_caps_thousands=True,
            diagram_spec=rendered["diagram"],
        )
