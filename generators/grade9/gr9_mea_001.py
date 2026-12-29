"""Standalone micro-generator for gr9_mea_001: Area and Perimeter of a Parallelogram."""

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
    PARALLELOGRAM_VERTEX_SETS,
    build_numeric_mc_options,
    build_parallelogram_diagram,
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

NODE_ID = "gr9_mea_001"

_RULE_SUMMARY_BY_KP: dict[int, str] = {
    1: (
        "**Area of a Parallelogram ($A = b \\times h$):**\n"
        "1. Multiply the **base** ($b$) by the **perpendicular height** ($h$) marked with a $90^\\circ$ right-angle square.\n"
        "2. The altitude $h$ may be drawn inside or outside the parallelogram — never multiply by the slanted side $s$."
    ),
    2: (
        "**Perimeter and Unit Conversion:**\n"
        "1. Opposite sides are equal, so **perimeter** $P = 2(b + s)$ uses only the outer sides (ignore internal height $h$).\n"
        "2. Convert all measurements to the **same unit** before substituting ($10\\text{ mm} = 1\\text{ cm}$; $100\\text{ cm} = 1\\text{ m}$)."
    ),
    3: (
        "**Reverse-Solving and Two-Altitude Equivalence:**\n"
        "1. Given area $A$, divide to find a missing dimension: $h = \\dfrac{A}{b}$ or $b = \\dfrac{A}{h}$.\n"
        "2. Both base-height pairs of the same parallelogram give the same area: $b_1 \\times h_1 = b_2 \\times h_2$."
    ),
    4: (
        "**Parallelograms With Pythagoras and Flooring Cost:**\n"
        "1. When $h$ is unknown, apply Pythagoras ($h^2 + \\text{leg}^2 = s^2$) in the right-angled altitude triangle first.\n"
        "2. For tiling or flooring cost, compute $A = b \\times h$ in $\\text{m}^2$, then multiply by the Rand rate per $\\text{m}^2$."
    ),
}

_TIER_SLOTS: dict[int, list[tuple[str, str | None]]] = {
    1: [
        ("para_area_internal_alt", None),
        ("para_area_external_alt", None),
    ],
    2: [
        ("para_perimeter_with_height_distractor", None),
        ("para_area_unit_conversion", "mm_to_cm"),
        ("para_perimeter_with_height_distractor", None),
        ("para_area_unit_conversion", "cm_to_m"),
    ],
    3: [
        ("para_reverse_missing_dim", "find_h"),
        ("para_two_altitudes", None),
        ("para_reverse_missing_dim", "find_b"),
        ("para_two_altitudes", None),
    ],
    4: [
        ("para_pythagoras_area", None),
        ("para_flooring_cost", None),
    ],
}

# Curated non-degenerate pools (excluding lesson.md worked example dimensions).
# Each (b, h, s, unit) satisfies s > h and b * h != 2 * (b + s).
_KP1_INTERNAL_POOL: tuple[tuple[int, int, int, str], ...] = (
    (9, 4, 6, "cm"),
    (12, 5, 7, "cm"),
    (14, 6, 8, "cm"),
    (15, 7, 9, "cm"),
    (16, 5, 8, "cm"),
    (13, 6, 9, "m"),
    (18, 7, 10, "cm"),
    (11, 5, 7, "m"),
    (17, 6, 9, "cm"),
    (10, 4, 7, "m"),
    (19, 8, 11, "cm"),
    (21, 6, 9, "cm"),
    (14, 5, 9, "m"),
    (16, 7, 10, "cm"),
    (12, 8, 11, "m"),
    (15, 4, 7, "cm"),
)

_KP1_EXTERNAL_POOL: tuple[tuple[int, int, int, str], ...] = (
    (8, 5, 7, "cm"),
    (10, 6, 9, "cm"),
    (12, 7, 10, "cm"),
    (13, 5, 8, "cm"),
    (14, 8, 11, "cm"),
    (11, 6, 8, "m"),
    (15, 8, 11, "cm"),
    (16, 6, 9, "m"),
    (9, 6, 8, "cm"),
    (17, 5, 8, "cm"),
    (12, 5, 8, "m"),
    (18, 6, 10, "cm"),
    (7, 5, 8, "m"),
    (14, 7, 10, "cm"),
    (11, 4, 7, "cm"),
    (16, 8, 12, "m"),
)

# KP 2a: Perimeter with height distractor: (b, s, h, unit) with s > h and 2*(b+s) != b*h
_KP2_PERIM_POOL: tuple[tuple[int, int, int, str], ...] = (
    (12, 7, 5, "cm"),
    (15, 8, 6, "cm"),
    (16, 9, 7, "cm"),
    (11, 8, 5, "m"),
    (18, 7, 5, "cm"),
    (13, 9, 6, "cm"),
    (17, 10, 8, "cm"),
    (19, 8, 6, "m"),
    (14, 11, 8, "cm"),
    (20, 9, 7, "cm"),
    (15, 11, 9, "m"),
    (22, 9, 6, "cm"),
    (13, 7, 4, "m"),
    (16, 12, 9, "cm"),
    (21, 10, 7, "cm"),
    (17, 8, 5, "m"),
)

# KP 2b: Unit conversion area: (b_conv, h_conv, s_conv, conv_target, raw_unit, target_unit)
# conv_target == 'h' means h is given in raw_unit; 'b' means b is given in raw_unit.
_KP2_UNIT_MM_CM_POOL: tuple[tuple[Decimal, Decimal, Decimal, str], ...] = (
    (Decimal("14"), Decimal("6"), Decimal("8"), "h"),
    (Decimal("15"), Decimal("4"), Decimal("7"), "h"),
    (Decimal("12"), Decimal("7"), Decimal("9"), "h"),
    (Decimal("16"), Decimal("5"), Decimal("8"), "h"),
    (Decimal("18"), Decimal("6"), Decimal("9"), "h"),
    (Decimal("11"), Decimal("8"), Decimal("10"), "h"),
    (Decimal("10"), Decimal("4.5"), Decimal("7"), "h"),
    (Decimal("14"), Decimal("5.5"), Decimal("8"), "h"),
    (Decimal("12"), Decimal("6.5"), Decimal("9"), "h"),
    (Decimal("16"), Decimal("3.5"), Decimal("6"), "h"),
    (Decimal("8.5"), Decimal("6"), Decimal("9"), "b"),
    (Decimal("9.5"), Decimal("4"), Decimal("7"), "b"),
)

_KP2_UNIT_CM_M_POOL: tuple[tuple[Decimal, Decimal, Decimal, str], ...] = (
    (Decimal("6"), Decimal("2.5"), Decimal("4"), "h"),
    (Decimal("8"), Decimal("3.5"), Decimal("5"), "h"),
    (Decimal("10"), Decimal("4.5"), Decimal("6"), "h"),
    (Decimal("12"), Decimal("3.5"), Decimal("5"), "h"),
    (Decimal("7"), Decimal("2.4"), Decimal("4"), "h"),
    (Decimal("9"), Decimal("3.2"), Decimal("5"), "h"),
    (Decimal("5"), Decimal("1.8"), Decimal("3"), "h"),
    (Decimal("14"), Decimal("2.5"), Decimal("4"), "h"),
    (Decimal("4.5"), Decimal("3"), Decimal("5"), "b"),
    (Decimal("6.5"), Decimal("4"), Decimal("6"), "b"),
    (Decimal("7.5"), Decimal("4"), Decimal("6"), "b"),
    (Decimal("8.5"), Decimal("6"), Decimal("8"), "b"),
)

# KP 3a: Reverse missing dimension: (b, h, s, unit) -> A = b * h
_KP3_REVERSE_POOL: tuple[tuple[int, int, int, str], ...] = (
    (14, 6, 9, "cm"),
    (15, 7, 10, "cm"),
    (16, 9, 11, "cm"),
    (18, 5, 8, "cm"),
    (13, 8, 10, "m"),
    (11, 7, 9, "cm"),
    (19, 6, 9, "cm"),
    (17, 8, 11, "m"),
    (14, 9, 12, "cm"),
    (15, 8, 11, "cm"),
    (16, 7, 10, "m"),
    (21, 6, 9, "cm"),
    (12, 9, 11, "cm"),
    (18, 7, 10, "m"),
    (13, 6, 9, "cm"),
    (20, 8, 11, "cm"),
)

# KP 3b: Two-altitude equivalence (b1, h1, b2, h2, unit) with b1*h1 == b2*h2, h1 < b2, h2 < b1, h1 != h2
_KP3_TWO_ALT_POOL: tuple[tuple[int, int, int, Decimal, str], ...] = (
    (12, 6, 8, Decimal("9"), "cm"),
    (16, 6, 12, Decimal("8"), "cm"),
    (18, 6, 12, Decimal("9"), "cm"),
    (20, 6, 15, Decimal("8"), "cm"),
    (15, 8, 12, Decimal("10"), "cm"),
    (14, 6, 12, Decimal("7"), "m"),
    (18, 8, 12, Decimal("12"), "cm"),
    (16, 9, 12, Decimal("12"), "cm"),
    (20, 9, 15, Decimal("12"), "cm"),
    (12, 5, 10, Decimal("6"), "m"),
    (15, 4, 10, Decimal("6"), "cm"),
    (16, 5, 10, Decimal("8"), "cm"),
    (18, 5, 12, Decimal("7.5"), "cm"),
    (14, 9, 12, Decimal("10.5"), "m"),
    (21, 4, 14, Decimal("6"), "cm"),
    (24, 5, 15, Decimal("8"), "cm"),
)

# KP 4a: Pythagoras + Area: (base, leg, height, slant, unit) with leg^2 + height^2 = slant^2 and base > leg
_KP4_PYTH_POOL: tuple[tuple[int, int, int, int, str], ...] = (
    (10, 3, 4, 5, "cm"),
    (12, 3, 4, 5, "cm"),
    (15, 4, 3, 5, "cm"),
    (16, 5, 12, 13, "cm"),
    (18, 5, 12, 13, "cm"),
    (20, 6, 8, 10, "cm"),
    (14, 6, 8, 10, "m"),
    (18, 8, 6, 10, "cm"),
    (22, 8, 15, 17, "cm"),
    (24, 8, 15, 17, "cm"),
    (20, 9, 12, 15, "cm"),
    (25, 9, 12, 15, "m"),
    (16, 12, 9, 15, "cm"),
    (22, 12, 5, 13, "cm"),
    (24, 12, 16, 20, "cm"),
    (26, 7, 24, 25, "m"),
)

# KP 4b: Flooring / tiling cost: (base_m, height_m, slant_m, rate_rand, context_noun)
_KP4_TILING_POOL: tuple[tuple[int, int, int, int, str], ...] = (
    (9, 4, 6, 110, "school courtyard"),
    (11, 5, 7, 95, "patio"),
    (12, 6, 8, 125, "hallway floor"),
    (10, 4, 7, 135, "veranda"),
    (14, 5, 8, 115, "garden walkway"),
    (8, 5, 7, 145, "braai area"),
    (13, 6, 9, 90, "driveway apron"),
    (15, 4, 7, 105, "pavilion deck"),
    (7, 4, 6, 160, "entrance lobby"),
    (12, 5, 8, 130, "covered stoep"),
    (11, 6, 9, 85, "community stage"),
    (9, 5, 7, 150, "classroom display bay"),
    (16, 5, 8, 120, "courtyard path"),
    (10, 6, 8, 140, "outdoor patio"),
    (14, 6, 9, 100, "workshop floor"),
    (13, 5, 8, 110, "shaded stoep"),
)

# Validate geometric guards at module load time so no trap can ever equal canonical answer.
for _b, _h, _s, _ in _KP1_INTERNAL_POOL + _KP1_EXTERNAL_POOL:
    assert _s > _h and _b * _h != 2 * (_b + _s) and _b * _h != _b * _s
for _b, _s, _h, _ in _KP2_PERIM_POOL:
    assert _s > _h and 2 * (_b + _s) != _b * _h
for _b, _l, _h, _s, _ in _KP4_PYTH_POOL:
    assert _l * _l + _h * _h == _s * _s and _b > _l and _s > _h
    assert _b * _h != _b * _s and _b * _h != 2 * (_b + _s)
for _b, _h, _s, _r, _ in _KP4_TILING_POOL:
    assert _s > _h and _b * _h != 2 * (_b + _s)


def _pick_vertices(seed: int | None, occ: int, salt: int) -> tuple[str, str, str, str]:
    idx = ((seed or 1) * 5 + occ * 3 + salt) % len(PARALLELOGRAM_VERTEX_SETS)
    v0, v1, v2, v3, _ = PARALLELOGRAM_VERTEX_SETS[idx]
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

    if task_id == "para_area_internal_alt":
        b, h, s, unit = pick_from_pool(_KP1_INTERNAL_POOL, NODE_ID, seed, rng, salt=11, occ=occ)
        area = b * h
        return {
            "verts": verts,
            "qname": qname,
            "b": b,
            "h": h,
            "s": s,
            "unit": unit,
            "area_val": area,
            "ans_dec": to_dec(area),
            "sub_variant": "internal",
        }

    if task_id == "para_area_external_alt":
        b, h, s, unit = pick_from_pool(_KP1_EXTERNAL_POOL, NODE_ID, seed, rng, salt=17, occ=occ)
        area = b * h
        return {
            "verts": verts,
            "qname": qname,
            "b": b,
            "h": h,
            "s": s,
            "unit": unit,
            "area_val": area,
            "ans_dec": to_dec(area),
            "sub_variant": "external",
        }

    if task_id == "para_perimeter_with_height_distractor":
        b, s, h, unit = pick_from_pool(_KP2_PERIM_POOL, NODE_ID, seed, rng, salt=23, occ=occ)
        perim = 2 * (b + s)
        return {
            "verts": verts,
            "qname": qname,
            "b": b,
            "s": s,
            "h": h,
            "unit": unit,
            "perim_val": perim,
            "ans_dec": to_dec(perim),
            "sub_variant": "perimeter",
        }

    if task_id == "para_area_unit_conversion":
        mode = sub_variant if sub_variant in ("mm_to_cm", "cm_to_m") else "mm_to_cm"
        if mode == "mm_to_cm":
            b_c, h_c, s_c, conv_field = pick_from_pool(
                _KP2_UNIT_MM_CM_POOL, NODE_ID, seed, rng, salt=29, occ=occ
            )
            raw_u, tgt_u = "mm", "cm"
        else:
            b_c, h_c, s_c, conv_field = pick_from_pool(
                _KP2_UNIT_CM_M_POOL, NODE_ID, seed, rng, salt=31, occ=occ
            )
            raw_u, tgt_u = "cm", "m"

        b_raw = convert_length(b_c, tgt_u, raw_u) if conv_field == "b" else b_c
        h_raw = convert_length(h_c, tgt_u, raw_u) if conv_field == "h" else h_c
        b_u = raw_u if conv_field == "b" else tgt_u
        h_u = raw_u if conv_field == "h" else tgt_u
        area_dec = b_c * h_c
        return {
            "verts": verts,
            "qname": qname,
            "sub_variant": mode,
            "conv_field": conv_field,
            "raw_unit": raw_u,
            "unit": tgt_u,
            "b_unit": b_u,
            "h_unit": h_u,
            "b_raw": float(b_raw),
            "h_raw": float(h_raw),
            "b_raw_dec": b_raw,
            "h_raw_dec": h_raw,
            "b_conv": float(b_c),
            "h_conv": float(h_c),
            "s_conv": float(s_c),
            "b_conv_dec": b_c,
            "h_conv_dec": h_c,
            "s_conv_dec": s_c,
            "area_val": float(area_dec),
            "ans_dec": area_dec,
        }

    if task_id == "para_reverse_missing_dim":
        sv = sub_variant if sub_variant in ("find_h", "find_b") else "find_h"
        b, h, s, unit = pick_from_pool(
            _KP3_REVERSE_POOL, NODE_ID, seed, rng, salt=37 if sv == "find_h" else 41, occ=occ
        )
        area = b * h
        known_dim = b if sv == "find_h" else h
        ans = h if sv == "find_h" else b
        return {
            "verts": verts,
            "qname": qname,
            "sub_variant": sv,
            "b": b,
            "h": h,
            "s": s,
            "unit": unit,
            "area_val": area,
            "known_dim": known_dim,
            "ans_val": ans,
            "ans_dec": to_dec(ans),
        }

    if task_id == "para_two_altitudes":
        b1, h1, b2, h2_dec, unit = pick_from_pool(
            _KP3_TWO_ALT_POOL, NODE_ID, seed, rng, salt=43, occ=occ
        )
        area = b1 * h1
        return {
            "verts": verts,
            "qname": qname,
            "sub_variant": "two_alt",
            "b1": b1,
            "h1": h1,
            "b2": b2,
            "h2": float(h2_dec),
            "h2_dec": h2_dec,
            "area_val": area,
            "unit": unit,
            "ans_dec": h2_dec,
        }

    if task_id == "para_pythagoras_area":
        b, leg, h, s, unit = pick_from_pool(_KP4_PYTH_POOL, NODE_ID, seed, rng, salt=47, occ=occ)
        area = b * h
        return {
            "verts": verts,
            "qname": qname,
            "sub_variant": "pythagoras",
            "b": b,
            "leg": leg,
            "h": h,
            "s": s,
            "unit": unit,
            "area_val": area,
            "ans_dec": to_dec(area),
        }

    if task_id == "para_flooring_cost":
        b, h, s, rate, noun = pick_from_pool(_KP4_TILING_POOL, NODE_ID, seed, rng, salt=53, occ=occ)
        area = b * h
        cost = area * rate
        return {
            "verts": verts,
            "qname": qname,
            "sub_variant": "flooring_cost",
            "b": b,
            "h": h,
            "s": s,
            "rate": rate,
            "noun": noun,
            "unit": "m",
            "area_val": area,
            "cost_val": cost,
            "ans_dec": to_dec(cost),
        }

    raise ValueError(f"Unsupported task_id '{task_id}' in {NODE_ID}")


def _build_diagram(task_id: str, params: dict[str, Any], seed: int) -> dict[str, Any]:
    verts = params["verts"]
    unit = params["unit"]
    qname = params["qname"]

    if task_id == "para_area_internal_alt":
        return build_parallelogram_diagram(
            seed=seed,
            vertices=verts,
            altitude_mode="internal",
            base_label=format_diagram_length(params["b"], unit),
            height_label=format_diagram_length(params["h"], unit),
            slant_label=format_diagram_length(params["s"], unit),
            alt_text=(
                f"Parallelogram {qname} with base {params['b']} {unit}, internal dashed "
                f"perpendicular height {params['h']} {unit}, and slant side {params['s']} {unit}."
            ),
        )

    if task_id == "para_area_external_alt":
        return build_parallelogram_diagram(
            seed=seed,
            vertices=verts,
            altitude_mode="external",
            base_label=format_diagram_length(params["b"], unit),
            height_label=format_diagram_length(params["h"], unit),
            slant_label=format_diagram_length(params["s"], unit),
            alt_text=(
                f"Parallelogram {qname} with base {params['b']} {unit}, external dashed "
                f"perpendicular height {params['h']} {unit}, and slant side {params['s']} {unit}."
            ),
        )

    if task_id == "para_perimeter_with_height_distractor":
        return build_parallelogram_diagram(
            seed=seed,
            vertices=verts,
            altitude_mode="internal",
            base_label=format_diagram_length(params["b"], unit),
            height_label=format_diagram_length(params["h"], unit),
            slant_label=format_diagram_length(params["s"], unit),
            alt_text=(
                f"Parallelogram {qname} with outer base {params['b']} {unit}, slant side "
                f"{params['s']} {unit}, and internal dashed height {params['h']} {unit}."
            ),
        )

    if task_id == "para_area_unit_conversion":
        b_lbl = format_diagram_length(params["b_raw_dec"], params["b_unit"])
        h_lbl = format_diagram_length(params["h_raw_dec"], params["h_unit"])
        s_lbl = format_diagram_length(params["s_conv_dec"], unit)
        return build_parallelogram_diagram(
            seed=seed,
            vertices=verts,
            altitude_mode="internal",
            base_label=b_lbl,
            height_label=h_lbl,
            slant_label=s_lbl,
            alt_text=(
                f"Parallelogram {qname} with base {b_lbl}, perpendicular height {h_lbl}, "
                f"and slant side {s_lbl}."
            ),
        )

    if task_id == "para_reverse_missing_dim":
        sv = params["sub_variant"]
        b_lbl = format_diagram_length(params["b"], unit) if sv == "find_h" else "b"
        h_lbl = "h" if sv == "find_h" else format_diagram_length(params["h"], unit)
        return build_parallelogram_diagram(
            seed=seed,
            vertices=verts,
            altitude_mode="internal",
            base_label=b_lbl,
            height_label=h_lbl,
            slant_label=format_diagram_length(params["s"], unit),
            alt_text=(
                f"Parallelogram {qname} with known area, base {b_lbl}, perpendicular height "
                f"{h_lbl}, and slant side {params['s']} {unit}."
            ),
        )

    if task_id == "para_two_altitudes":
        return build_parallelogram_diagram(
            seed=seed,
            vertices=verts,
            altitude_mode="dual",
            base_label=format_diagram_length(params["b1"], unit),
            height_label=format_diagram_length(params["h1"], unit),
            slant_label=format_diagram_length(params["b2"], unit),
            second_height_label="x",
            alt_text=(
                f"Parallelogram {qname} with two perpendicular heights: {params['h1']} {unit} "
                f"to base {params['b1']} {unit} and unknown height x to side {params['b2']} {unit}."
            ),
        )

    if task_id == "para_pythagoras_area":
        return build_parallelogram_diagram(
            seed=seed,
            vertices=verts,
            altitude_mode="internal",
            base_label=format_diagram_length(params["b"], unit),
            height_label="h",
            slant_label=format_diagram_length(params["s"], unit),
            base_leg_label=format_diagram_length(params["leg"], unit),
            alt_text=(
                f"Parallelogram {qname} with base {params['b']} {unit}, slant side {params['s']} "
                f"{unit}, base right-triangle leg {params['leg']} {unit}, and unknown height h."
            ),
        )

    # para_flooring_cost
    return build_parallelogram_diagram(
        seed=seed,
        vertices=verts,
        altitude_mode="internal",
        base_label=format_diagram_length(params["b"], "m"),
        height_label=format_diagram_length(params["h"], "m"),
        slant_label=format_diagram_length(params["s"], "m"),
        alt_text=(
            f"Parallelogram {params['noun']} {qname} with base {params['b']} m, perpendicular "
            f"height {params['h']} m, and slant edge {params['s']} m."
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

    if task_id in ("para_area_internal_alt", "para_area_external_alt"):
        b, h, s, area = params["b"], params["h"], params["s"], params["area_val"]
        alt_desc = "external perpendicular height" if task_id == "para_area_external_alt" else "perpendicular height"
        prompt = (
            f"Parallelogram ${qname}$ has base $b = {b}\\text{{ {unit}}}$, {alt_desc} "
            f"$h = {h}\\text{{ {unit}}}$, and slant side $s = {s}\\text{{ {unit}}}$. "
            f"Calculate the area (in $\\text{{{unit}}}^2$). Enter the numeric value only."
        )
        steps = [
            "$A = b \\times h$",
            f"$A = {b} \\times {h}$",
            f"$A = {format_sa_latex(area)}\\text{{ {unit}}}^2$",
        ]
        mc_options, correct_opt = build_numeric_mc_options(
            ans_dec,
            [b * s, 2 * (b + s), b + h],
            rng,
            unit_latex=f"\\text{{ {unit}}}^2",
        )
        misconceptions = {
            format_sa_canonical(b * s): "Multiply the base by the perpendicular height marked with $90^\\circ$, not the slant side.",
            format_sa_canonical(2 * (b + s)): "That is the perimeter around the outside. Use $A = b \\times h$ for the area.",
        }
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex="Identify which length meets the base at $90^\\circ$: use $A = b \\times h$ and ignore the slant side.",
                expected_sub_answer_exprs=[canon],
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex=f"Multiply base ${b}$ by perpendicular height ${h}$.",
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

    if task_id == "para_perimeter_with_height_distractor":
        b, s, h, perim = params["b"], params["s"], params["h"], params["perim_val"]
        prompt = (
            f"Parallelogram ${qname}$ has base $b = {b}\\text{{ {unit}}}$, slant side "
            f"$s = {s}\\text{{ {unit}}}$, and perpendicular height $h = {h}\\text{{ {unit}}}$. "
            f"Calculate the perimeter (in $\\text{{{unit}}}$). Enter the numeric value only."
        )
        steps = [
            "$P = 2(b + s)$",
            f"$P = 2({b} + {s})$",
            f"$P = 2 \\times {b + s}$",
            f"$P = {format_sa_latex(perim)}\\text{{ {unit}}}$",
        ]
        mc_options, correct_opt = build_numeric_mc_options(
            ans_dec,
            [b * h, b + s, 2 * (b + h)],
            rng,
            unit_latex=unit,
        )
        misconceptions = {
            format_sa_canonical(b * h): "That is the area ($b \\times h$). Perimeter adds all four outer sides: $P = 2(b + s)$.",
            format_sa_canonical(b + s): "A parallelogram has two pairs of opposite equal sides, so double $(b + s)$.",
        }
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex="Perimeter uses only the outer sides ($b$ and $s$), not the internal height $h$. Add $b + s$ first.",
                expected_sub_answer_exprs=[canon],
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex=f"Multiply ${b + s}$ by $2$ because opposite sides are equal.",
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

    if task_id == "para_area_unit_conversion":
        b_raw_dec: Decimal = params["b_raw_dec"]
        h_raw_dec: Decimal = params["h_raw_dec"]
        b_c: Decimal = params["b_conv_dec"]
        h_c: Decimal = params["h_conv_dec"]
        s_c: Decimal = params["s_conv_dec"]
        b_u, h_u = params["b_unit"], params["h_unit"]
        conv_step = (
            unit_conversion_step_latex(b_raw_dec, b_u, b_c, unit)
            if params["conv_field"] == "b"
            else unit_conversion_step_latex(h_raw_dec, h_u, h_c, unit)
        )
        prompt = (
            f"Parallelogram ${qname}$ has base $b = {format_sa_latex(b_raw_dec)}\\text{{ {b_u}}}$, "
            f"perpendicular height $h = {format_sa_latex(h_raw_dec)}\\text{{ {h_u}}}$, and slant side "
            f"$s = {format_sa_latex(s_c)}\\text{{ {unit}}}$. Convert to matching units and calculate "
            f"the area (in $\\text{{{unit}}}^2$). Enter the numeric value only."
        )
        steps = [
            conv_step,
            "$A = b \\times h$",
            f"$A = {format_sa_latex(b_c)} \\times {format_sa_latex(h_c)}$",
            f"$A = {format_sa_latex(ans_dec)}\\text{{ {unit}}}^2$",
        ]
        mc_options, correct_opt = build_numeric_mc_options(
            ans_dec,
            [b_raw_dec * h_raw_dec, b_c * s_c, Decimal("2") * (b_c + s_c)],
            rng,
            unit_latex=f"\\text{{ {unit}}}^2",
        )
        misconceptions = {
            format_sa_canonical(b_raw_dec * h_raw_dec): "Convert both measurements to the same unit before multiplying.",
            format_sa_canonical(b_c * s_c): "Use the perpendicular height $h$ after converting units, not the slant side $s$.",
        }
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex=f"First convert all measurements to $\\text{{{unit}}}$ ($10\\text{{ mm}} = 1\\text{{ cm}}$; $100\\text{{ cm}} = 1\\text{{ m}}$).",
                expected_sub_answer_exprs=[canon],
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex=f"Now calculate $A = {format_sa_latex(b_c)} \\times {format_sa_latex(h_c)}$.",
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

    if task_id == "para_reverse_missing_dim":
        sv = params["sub_variant"]
        area, known, s = params["area_val"], params["known_dim"], params["s"]
        if sv == "find_h":
            prompt = (
                f"Parallelogram ${qname}$ has area $A = {format_sa_latex(area)}\\text{{ {unit}}}^2$, "
                f"base $b = {known}\\text{{ {unit}}}$, and slant side $s = {s}\\text{{ {unit}}}$. "
                f"Calculate the perpendicular height $h$ (in $\\text{{{unit}}}$). Enter the numeric value only."
            )
            steps = [
                "$A = b \\times h$",
                f"${format_sa_latex(area)} = {known} \\times h$",
                f"$h = \\dfrac{{{format_sa_latex(area)}}}{{{known}}}$",
                f"$h = {canon}\\text{{ {unit}}}$",
            ]
            target_sym = "h"
        else:
            prompt = (
                f"Parallelogram ${qname}$ has area $A = {format_sa_latex(area)}\\text{{ {unit}}}^2$, "
                f"perpendicular height $h = {known}\\text{{ {unit}}}$, and slant side $s = {s}\\text{{ {unit}}}$. "
                f"Calculate the base $b$ (in $\\text{{{unit}}}$). Enter the numeric value only."
            )
            steps = [
                "$A = b \\times h$",
                f"${format_sa_latex(area)} = b \\times {known}$",
                f"$b = \\dfrac{{{format_sa_latex(area)}}}{{{known}}}$",
                f"$b = {canon}\\text{{ {unit}}}$",
            ]
            target_sym = "b"
        mc_options, correct_opt = build_numeric_mc_options(
            ans_dec,
            [area * known, area - known, s],
            rng,
            unit_latex=unit,
        )
        misconceptions = {
            format_sa_canonical(area * known): f"Since $A = b \\times h$, divide the area by ${known}$ instead of multiplying.",
            format_sa_canonical(s): "The slant side is not equal to the unknown base or perpendicular height.",
        }
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex=f"Substitute into $A = b \\times h$: divide area ${format_sa_latex(area)}$ by ${known}$.",
                expected_sub_answer_exprs=[canon],
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex=f"Compute ${target_sym} = \\dfrac{{{format_sa_latex(area)}}}{{{known}}}$.",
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

    if task_id == "para_two_altitudes":
        b1, h1, b2, area = params["b1"], params["h1"], params["b2"], params["area_val"]
        prompt = (
            f"In parallelogram ${qname}$, base ${b1}\\text{{ {unit}}}$ has perpendicular height "
            f"${h1}\\text{{ {unit}}}$, and the adjacent side ${b2}\\text{{ {unit}}}$ has perpendicular "
            f"height $x$. Calculate $x$ (in $\\text{{{unit}}}$). Enter the numeric value only."
        )
        steps = [
            "$b_1 \\times h_1 = b_2 \\times h_2$",
            f"$A = {b1} \\times {h1}$",
            f"$A = {format_sa_latex(area)}\\text{{ {unit}}}^2$",
            f"$x = \\dfrac{{{format_sa_latex(area)}}}{{{b2}}}$",
            f"$x = {format_sa_latex(ans_dec)}\\text{{ {unit}}}$",
        ]
        mc_options, correct_opt = build_numeric_mc_options(
            ans_dec,
            [area * b2, area, h1],
            rng,
            unit_latex=unit,
        )
        misconceptions = {
            format_sa_canonical(area * b2): f"Once you find area ${format_sa_latex(area)}$, divide by ${b2}$ instead of multiplying.",
            format_sa_canonical(area): f"${format_sa_latex(area)}$ is the area. Now divide by the second base ${b2}$ to find $x$.",
        }
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex=f"First calculate the area using the known base-height pair: $A = {b1} \\times {h1}$.",
                expected_sub_answer_exprs=[canon],
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex=f"Since the area is the same for both bases, divide ${format_sa_latex(area)}$ by ${b2}$.",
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

    if task_id == "para_pythagoras_area":
        b, leg, h, s, area = params["b"], params["leg"], params["h"], params["s"], params["area_val"]
        prompt = (
            f"Parallelogram ${qname}$ has base $b = {b}\\text{{ {unit}}}$ and slant side "
            f"$s = {s}\\text{{ {unit}}}$. The dashed perpendicular height $h$ forms a right-angled "
            f"triangle with horizontal base leg ${leg}\\text{{ {unit}}}$. Use Pythagoras to find $h$, "
            f"then calculate the area (in $\\text{{{unit}}}^2$). Enter the numeric value only."
        )
        steps = [
            f"$h^2 + {leg}^2 = {s}^2 \\quad (\\text{{Pythagoras}})$",
            f"$h^2 = {s * s} - {leg * leg}$",
            f"$h^2 = {h * h}$",
            f"$h = {h}\\text{{ {unit}}}$",
            f"$A = {b} \\times {h}$",
            f"$A = {format_sa_latex(area)}\\text{{ {unit}}}^2$",
        ]
        mc_options, correct_opt = build_numeric_mc_options(
            ans_dec,
            [b * s, 2 * (b + s), b * leg],
            rng,
            unit_latex=f"\\text{{ {unit}}}^2",
        )
        misconceptions = {
            format_sa_canonical(b * s): "Find perpendicular height $h$ using Pythagoras first; do not multiply base by slant side $s$.",
            format_sa_canonical(2 * (b + s)): "That is the perimeter. After finding $h$ with Pythagoras, calculate $A = b \\times h$.",
        }
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex=f"Use Pythagoras on the right-angled triangle first: $h^2 = {s}^2 - {leg}^2$.",
                expected_sub_answer_exprs=[canon],
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex=f"Now multiply full base ${b}$ by perpendicular height ${h}$.",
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

    # para_flooring_cost
    b, h, s, rate = params["b"], params["h"], params["s"], params["rate"]
    area, cost, noun = params["area_val"], params["cost_val"], params["noun"]
    prompt = (
        f"A parallelogram {noun} ${qname}$ has base $b = {b}\\text{{ m}}$, perpendicular height "
        f"$h = {h}\\text{{ m}}$, and slant edge $s = {s}\\text{{ m}}$. Tiling costs "
        f"$\\text{{R}}{rate}$ per $\\text{{m}}^2$. Calculate the total tiling cost (in Rand). "
        f"Enter the numeric value only."
    )
    steps = [
        "$A = b \\times h$",
        f"$A = {b} \\times {h}$",
        f"$A = {format_sa_latex(area)}\\text{{ m}}^2$",
        f"$\\text{{Cost}} = {format_sa_latex(area)} \\times {rate}$",
        f"$\\text{{Cost}} = \\text{{R}}{format_sa_latex(cost)}$",
    ]
    mc_options, correct_opt = build_numeric_mc_options(
        ans_dec,
        [b * s * rate, 2 * (b + s) * rate, area],
        rng,
        currency_prefix=True,
        decimals=0,
    )
    misconceptions = {
        format_sa_canonical(b * s * rate): "Use perpendicular height $h$, not slant edge $s$, when computing the tiled area.",
        format_sa_canonical(2 * (b + s) * rate): "Tiling covers the area ($b \\times h$), not the perimeter around the border.",
    }
    socratic = [
        SocraticStepServerOnly(
            step_index=0,
            hint_sa_latex=f"First calculate the area in square metres: $A = {b} \\times {h}$ (ignore the slant edge).",
            expected_sub_answer_exprs=[canon],
        ),
        SocraticStepServerOnly(
            step_index=1,
            hint_sa_latex=f"Multiply the area (${area}\\text{{ m}}^2$) by $\\text{{R}}{rate}$ per $\\text{{m}}^2$.",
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

    if task_id in ("para_area_internal_alt", "para_area_external_alt"):
        b, h, s = we_params["b"], we_params["h"], we_params["s"]
        alt_word = "external perpendicular height" if task_id == "para_area_external_alt" else "perpendicular height"
        return build_geometry_worked_example(
            rule_summary_sa_latex=rule_summary,
            example_prompt_sa_latex=(
                f"Parallelogram ${qname}$ has base $b = {b}\\text{{ {unit}}}$, {alt_word} "
                f"$h = {h}\\text{{ {unit}}}$, and slant side $s = {s}\\text{{ {unit}}}$. "
                f"Calculate the area $A$ (in $\\text{{{unit}}}^2$)."
            ),
            solution_steps=[
                "$A = b \\times h$",
                f"$A = {b} \\times {h}$",
            ],
            step_labels=[
                "Write the parallelogram area formula using perpendicular height",
                "Substitute base and perpendicular height (ignore the slant side)",
            ],
            step_highlight_ids=[["seg_base", "seg_altitude", "ang_right"], ["seg_base", "seg_altitude"]],
            faded_step_prompt_latex="$A = \\square$",
            faded_step_canonical_answer=canon,
            notebook_title=spec_title,
            diagram_spec=diagram,
        )

    if task_id == "para_perimeter_with_height_distractor":
        b, s, h = we_params["b"], we_params["s"], we_params["h"]
        return build_geometry_worked_example(
            rule_summary_sa_latex=rule_summary,
            example_prompt_sa_latex=(
                f"Parallelogram ${qname}$ has base $b = {b}\\text{{ {unit}}}$, slant side "
                f"$s = {s}\\text{{ {unit}}}$, and perpendicular height $h = {h}\\text{{ {unit}}}$. "
                f"Calculate the perimeter $P$ (in $\\text{{{unit}}}$)."
            ),
            solution_steps=[
                "$P = 2(b + s)$",
                f"$P = 2({b} + {s})$",
                f"$P = 2 \\times {b + s}$",
            ],
            step_labels=[
                "Write the perimeter formula using the two distinct outer sides",
                "Substitute base and slant side (ignore internal height)",
                "Add inside the brackets before doubling",
            ],
            step_highlight_ids=[
                ["seg_base", "seg_slant_right"],
                ["seg_base", "seg_slant_right"],
                ["seg_base", "seg_top", "seg_slant_left", "seg_slant_right"],
            ],
            faded_step_prompt_latex="$P = \\square$",
            faded_step_canonical_answer=canon,
            notebook_title=spec_title,
            diagram_spec=diagram,
        )

    if task_id == "para_area_unit_conversion":
        b_raw_dec: Decimal = we_params["b_raw_dec"]
        h_raw_dec: Decimal = we_params["h_raw_dec"]
        b_c: Decimal = we_params["b_conv_dec"]
        h_c: Decimal = we_params["h_conv_dec"]
        s_c: Decimal = we_params["s_conv_dec"]
        b_u, h_u = we_params["b_unit"], we_params["h_unit"]
        conv_step = (
            unit_conversion_step_latex(b_raw_dec, b_u, b_c, unit)
            if we_params["conv_field"] == "b"
            else unit_conversion_step_latex(h_raw_dec, h_u, h_c, unit)
        )
        return build_geometry_worked_example(
            rule_summary_sa_latex=rule_summary,
            example_prompt_sa_latex=(
                f"Parallelogram ${qname}$ has base $b = {format_sa_latex(b_raw_dec)}\\text{{ {b_u}}}$, "
                f"perpendicular height $h = {format_sa_latex(h_raw_dec)}\\text{{ {h_u}}}$, and slant side "
                f"$s = {format_sa_latex(s_c)}\\text{{ {unit}}}$. Calculate the area $A$ (in $\\text{{{unit}}}^2$)."
            ),
            solution_steps=[
                conv_step,
                "$A = b \\times h$",
                f"$A = {format_sa_latex(b_c)} \\times {format_sa_latex(h_c)}$",
            ],
            step_labels=[
                f"Convert both dimensions to matching {unit} units",
                "Write the parallelogram area formula",
                "Multiply base by perpendicular height",
            ],
            step_highlight_ids=[
                ["seg_altitude" if we_params["conv_field"] == "h" else "seg_base"],
                ["seg_base", "seg_altitude", "ang_right"],
                ["seg_base", "seg_altitude"],
            ],
            faded_step_prompt_latex="$A = \\square$",
            faded_step_canonical_answer=canon,
            notebook_title=spec_title,
            diagram_spec=diagram,
        )

    if task_id == "para_reverse_missing_dim":
        sv = we_params["sub_variant"]
        area, known, s = we_params["area_val"], we_params["known_dim"], we_params["s"]
        sym = "h" if sv == "find_h" else "b"
        known_lbl = f"base $b = {known}\\text{{ {unit}}}$" if sv == "find_h" else f"perpendicular height $h = {known}\\text{{ {unit}}}$"
        find_lbl = "perpendicular height $h$" if sv == "find_h" else "base $b$"
        return build_geometry_worked_example(
            rule_summary_sa_latex=rule_summary,
            example_prompt_sa_latex=(
                f"Parallelogram ${qname}$ has area $A = {format_sa_latex(area)}\\text{{ {unit}}}^2$, "
                f"{known_lbl}, and slant side $s = {s}\\text{{ {unit}}}$. Calculate the {find_lbl}."
            ),
            solution_steps=[
                "$A = b \\times h$",
                f"${format_sa_latex(area)} = {known} \\times {sym}$" if sv == "find_h" else f"${format_sa_latex(area)} = {sym} \\times {known}$",
                f"${sym} = \\dfrac{{{format_sa_latex(area)}}}{{{known}}}$",
            ],
            step_labels=[
                "Write the parallelogram area formula",
                "Substitute the given area and known dimension",
                f"Divide both sides by {known} to isolate {sym}",
            ],
            step_highlight_ids=[
                ["seg_base", "seg_altitude"],
                ["seg_base", "seg_altitude"],
                ["seg_altitude" if sv == "find_h" else "seg_base"],
            ],
            faded_step_prompt_latex=f"${sym} = \\square$",
            faded_step_canonical_answer=canon,
            notebook_title=spec_title,
            diagram_spec=diagram,
        )

    if task_id == "para_two_altitudes":
        b1, h1, b2, area = we_params["b1"], we_params["h1"], we_params["b2"], we_params["area_val"]
        return build_geometry_worked_example(
            rule_summary_sa_latex=rule_summary,
            example_prompt_sa_latex=(
                f"Parallelogram ${qname}$ has base ${b1}\\text{{ {unit}}}$ with height "
                f"${h1}\\text{{ {unit}}}$, and side ${b2}\\text{{ {unit}}}$ with perpendicular "
                f"height $x$. Calculate $x$ (in $\\text{{{unit}}}$)."
            ),
            solution_steps=[
                f"$A = {b1} \\times {h1}$",
                f"$A = {format_sa_latex(area)}\\text{{ {unit}}}^2$",
                f"$x = \\dfrac{{{format_sa_latex(area)}}}{{{b2}}}$",
            ],
            step_labels=[
                "Calculate area using the known base-height pair",
                "Evaluate the parallelogram area",
                "Divide the same area by the second base to find x",
            ],
            step_highlight_ids=[
                ["seg_base", "seg_altitude", "ang_right"],
                ["seg_base", "seg_altitude"],
                ["seg_slant_right", "seg_altitude_2", "ang_right_2"],
            ],
            faded_step_prompt_latex="$x = \\square$",
            faded_step_canonical_answer=canon,
            notebook_title=spec_title,
            diagram_spec=diagram,
        )

    if task_id == "para_pythagoras_area":
        b, leg, h, s = we_params["b"], we_params["leg"], we_params["h"], we_params["s"]
        return build_geometry_worked_example(
            rule_summary_sa_latex=rule_summary,
            example_prompt_sa_latex=(
                f"Parallelogram ${qname}$ has base $b = {b}\\text{{ {unit}}}$, slant side "
                f"$s = {s}\\text{{ {unit}}}$, and horizontal right-triangle leg ${leg}\\text{{ {unit}}}$. "
                f"Use Pythagoras to find $h$, then calculate the area $A$ (in $\\text{{{unit}}}^2$)."
            ),
            solution_steps=[
                f"$h^2 + {leg}^2 = {s}^2 \\quad (\\text{{Pythagoras}})$",
                f"$h^2 = {s * s} - {leg * leg}$",
                f"$h = {h}\\text{{ {unit}}}$",
                f"$A = {b} \\times {h}$",
            ],
            step_labels=[
                "Apply Pythagoras in the right-angled altitude triangle",
                "Subtract the leg squared from the hypotenuse squared",
                "Take the positive square root to get perpendicular height h",
                "Multiply full base by perpendicular height",
            ],
            step_highlight_ids=[
                ["seg_slant_left", "seg_base_leg", "seg_altitude", "ang_right"],
                ["seg_slant_left", "seg_base_leg"],
                ["seg_altitude"],
                ["seg_top", "seg_altitude"],
            ],
            faded_step_prompt_latex="$A = \\square$",
            faded_step_canonical_answer=canon,
            notebook_title=spec_title,
            diagram_spec=diagram,
        )

    # para_flooring_cost
    b, h, s, rate = we_params["b"], we_params["h"], we_params["s"], we_params["rate"]
    area, noun = we_params["area_val"], we_params["noun"]
    return build_geometry_worked_example(
        rule_summary_sa_latex=rule_summary,
        example_prompt_sa_latex=(
            f"A parallelogram {noun} ${qname}$ has base $b = {b}\\text{{ m}}$, perpendicular height "
            f"$h = {h}\\text{{ m}}$, and slant edge $s = {s}\\text{{ m}}$. Tiling costs "
            f"$\\text{{R}}{rate}$ per $\\text{{m}}^2$. Calculate the total cost (in Rand)."
        ),
        solution_steps=[
            f"$A = {b} \\times {h}$",
            f"$A = {format_sa_latex(area)}\\text{{ m}}^2$",
            f"$\\text{{Cost}} = {format_sa_latex(area)} \\times {rate}$",
        ],
        step_labels=[
            "Multiply base by perpendicular height (ignore slant edge)",
            "Evaluate the area to be tiled in square metres",
            "Multiply area by the Rand cost per square metre",
        ],
        step_highlight_ids=[
            ["seg_base", "seg_altitude", "ang_right"],
            ["seg_base", "seg_altitude"],
            ["seg_base", "seg_altitude"],
        ],
        faded_step_prompt_latex="$\\text{Cost} = \\square$",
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
        cand_seed = base_seed + attempt * 7 + 3
        cand_rng = make_rng(NODE_ID, kp_level, cand_seed, salt=700 + attempt)
        cand = _sample_params(task_id, sub_variant, cand_seed, cand_rng, occ=occ + attempt)
        cand_ans = format_sa_canonical(cand["ans_dec"], decimals=2, strip_trailing_zeros=True)
        if cand_ans != active_ans:
            return cand, cand_seed
    return _sample_params(task_id, sub_variant, base_seed + 99, make_rng(NODE_ID, kp_level, base_seed + 99, salt=999), occ=occ + 5), base_seed + 99


@register_node_generator(NODE_ID)
class AreaPerimeterParallelogramGenerator(QuestionGenerator):
    """Atomic micro-generator for gr9_mea_001: Area and Perimeter of a Parallelogram."""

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

        # Strip non-JSON Decimal / tuple helpers from seed_parameters while keeping trap scalars.
        seed_params_safe: dict[str, Any] = {}
        for k, v in params.items():
            if k in ("verts", "ans_dec", "b_raw_dec", "h_raw_dec", "b_conv_dec", "h_conv_dec", "s_conv_dec", "h2_dec"):
                continue
            seed_params_safe[k] = float(v) if isinstance(v, Decimal) else v

        misconceptions = sanitize_geometry_misconceptions(
            rendered["misconceptions"],
            canonical_expr_strings=rendered["target_list"],
            socratic_steps=rendered["socratic"],
            fallback_base=max(10, int(params["ans_dec"])),
            fallback_msg="Check your base, perpendicular height, and units carefully before recalculating.",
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
