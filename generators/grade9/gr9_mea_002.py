"""Standalone micro-generator for gr9_mea_002: Area and Perimeter of a Rhombus."""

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
    RHOMBUS_VERTEX_SETS,
    build_numeric_mc_options,
    build_rhombus_diagram,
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

NODE_ID = "gr9_mea_002"

_RULE_SUMMARY_BY_KP: dict[int, str] = {
    1: (
        "**Area of a Rhombus:**\n"
        "1. Using full diagonals: $A = \\dfrac{1}{2} d_1 d_2$ (diagonals cross at $90^\\circ$).\n"
        "2. Using side (base) and perpendicular height: $A = b \\times h$ (never $s \\times s$)."
    ),
    2: (
        "**Half-Diagonals and Perimeter of a Rhombus:**\n"
        "1. Diagonals bisect each other: double each half-diagonal first ($d_1 = 2 \\times \\text{half}_1$, $d_2 = 2 \\times \\text{half}_2$).\n"
        "2. All four sides are equal, so perimeter $P = 4s$ (convert units first if needed)."
    ),
    3: (
        "**Reverse-Solving Diagonals and Equating Area Formulas:**\n"
        "1. From $A = \\dfrac{1}{2} d_1 d_2$, double the area before dividing: $d_2 = \\dfrac{2A}{d_1}$.\n"
        "2. Both area formulas give the same area: $\\dfrac{1}{2} d_1 d_2 = s \\times h$, so $h = \\dfrac{A}{s}$."
    ),
    4: (
        "**Rhombus + Pythagoras:**\n"
        "1. Diagonals bisect at $90^\\circ$, forming right-angled triangles with hypotenuse $s$ and legs $\\dfrac{d_1}{2}$ and $\\dfrac{d_2}{2}$.\n"
        "2. Find the unknown half-diagonal by Pythagoras, **double it** to get full diagonal $d_2$, then compute $A = \\dfrac{1}{2} d_1 d_2$."
    ),
}

_TIER_SLOTS: dict[int, list[tuple[str, str | None]]] = {
    1: [
        ("rhomb_area_full_diagonals", None),
        ("rhomb_area_base_height", None),
    ],
    2: [
        ("rhomb_area_half_diagonals", None),
        ("rhomb_perimeter_from_side", "direct"),
        ("rhomb_area_half_diagonals", None),
        ("rhomb_perimeter_from_side", "unit_conv"),
    ],
    3: [
        ("rhomb_reverse_diagonal", None),
        ("rhomb_equate_formulas_height", None),
    ],
    4: [
        ("rhomb_pythagoras_area", None),
        ("rhomb_pythagoras_second_diag", None),
    ],
}

# KP 1a: Full diagonals (d1, d2, side_distractor, unit) with A != side^2, A != 4*side, A != d1*d2
# Geometrically valid rhombus sides: side = round(hypot(d1/2, d2/2)) or exact triple!
_KP1_FULL_DIAG_POOL: tuple[tuple[int, int, int, str], ...] = (
    (6, 8, 5, "cm"),
    (10, 24, 13, "cm"),
    (12, 16, 10, "cm"),
    (16, 30, 17, "cm"),
    (18, 24, 15, "cm"),
    (14, 48, 25, "cm"),
    (24, 32, 20, "cm"),
    (30, 40, 25, "cm"),
    (12, 16, 10, "m"),
    (10, 24, 13, "m"),
    (18, 24, 15, "m"),
    (20, 48, 26, "cm"),
    (16, 30, 17, "m"),
    (24, 70, 37, "cm"),
    (40, 42, 29, "cm"),
    (36, 48, 30, "cm"),
)

# KP 1b: Base and perpendicular height (side, h, unit) with side > h and side*h != 4*side and != side*side
_KP1_BASE_HEIGHT_POOL: tuple[tuple[int, int, str], ...] = (
    (8, 5, "cm"),
    (9, 7, "cm"),
    (10, 6, "cm"),
    (11, 8, "cm"),
    (12, 7, "cm"),
    (13, 9, "cm"),
    (14, 8, "cm"),
    (15, 11, "cm"),
    (16, 9, "m"),
    (10, 7, "m"),
    (12, 9, "m"),
    (14, 11, "cm"),
    (17, 10, "cm"),
    (18, 11, "cm"),
    (13, 8, "m"),
    (15, 9, "m"),
)

# KP 2a: Half-diagonals (half_d1, half_d2, unit) with half_d1 != half_d2
_KP2_HALF_DIAG_POOL: tuple[tuple[int, int, str], ...] = (
    (3, 5, "cm"),
    (4, 6, "cm"),
    (5, 7, "cm"),
    (5, 8, "cm"),
    (6, 8, "cm"),
    (6, 9, "cm"),
    (7, 9, "cm"),
    (4, 9, "m"),
    (8, 11, "cm"),
    (7, 10, "cm"),
    (5, 12, "cm"),
    (9, 12, "cm"),
    (6, 11, "m"),
    (8, 15, "cm"),
    (7, 12, "m"),
    (9, 14, "cm"),
)

# KP 2b: Perimeter from side: (side_conv, raw_unit, tgt_unit)
_KP2_PERIM_DIRECT_POOL: tuple[tuple[Decimal, str], ...] = (
    (Decimal("7"), "cm"),
    (Decimal("9"), "cm"),
    (Decimal("12"), "cm"),
    (Decimal("14"), "cm"),
    (Decimal("16"), "cm"),
    (Decimal("13"), "m"),
    (Decimal("17"), "cm"),
    (Decimal("19"), "cm"),
    (Decimal("8.5"), "cm"),
    (Decimal("11.5"), "m"),
    (Decimal("12.5"), "cm"),
    (Decimal("15.5"), "cm"),
)

_KP2_PERIM_CONV_POOL: tuple[tuple[Decimal, str, str], ...] = (
    (Decimal("6"), "mm", "cm"),
    (Decimal("8"), "mm", "cm"),
    (Decimal("9.5"), "mm", "cm"),
    (Decimal("12.5"), "mm", "cm"),
    (Decimal("14"), "mm", "cm"),
    (Decimal("7.5"), "mm", "cm"),
    (Decimal("2.5"), "cm", "m"),
    (Decimal("3.5"), "cm", "m"),
    (Decimal("4.2"), "cm", "m"),
    (Decimal("5.5"), "cm", "m"),
    (Decimal("6.4"), "cm", "m"),
    (Decimal("8.5"), "cm", "m"),
)

# KP 3a: Reverse diagonal: (d1, d2, unit) with d1 != d2 and d1*d2 even
_KP3_REVERSE_POOL: tuple[tuple[int, int, str], ...] = (
    (8, 12, "cm"),
    (10, 16, "cm"),
    (12, 18, "cm"),
    (14, 20, "cm"),
    (16, 10, "cm"),
    (18, 14, "cm"),
    (12, 22, "m"),
    (10, 18, "m"),
    (14, 16, "cm"),
    (16, 22, "cm"),
    (20, 14, "m"),
    (18, 24, "cm"),
    (10, 26, "cm"),
    (12, 20, "m"),
    (15, 18, "cm"),
    (16, 24, "cm"),
)

# KP 3b: Equate formulas (1/2)d1*d2 = s*h -> exact terminating height h!
# Every entry satisfies (d1/2)^2 + (d2/2)^2 == s^2 AND exact Decimal h = (d1*d2)/(2*s).
_KP3_EQUATE_POOL: tuple[tuple[int, int, int, Decimal, str], ...] = (
    (12, 16, 10, Decimal("9.6"), "cm"),
    (18, 24, 15, Decimal("14.4"), "cm"),
    (24, 32, 20, Decimal("19.2"), "cm"),
    (30, 40, 25, Decimal("24"), "cm"),
    (14, 48, 25, Decimal("13.44"), "cm"),
    (36, 48, 30, Decimal("28.8"), "cm"),
    (42, 56, 35, Decimal("33.6"), "cm"),
    (48, 64, 40, Decimal("38.4"), "cm"),
    (28, 96, 50, Decimal("26.88"), "cm"),
    (60, 80, 50, Decimal("48"), "m"),
    (12, 16, 10, Decimal("9.6"), "m"),
    (18, 24, 15, Decimal("14.4"), "m"),
)

# KP 4: Rhombus + Pythagoras: (half_d1, half_d2, side, unit) where half_d1^2 + half_d2^2 = side^2
_KP4_PYTH_POOL: tuple[tuple[int, int, int, str], ...] = (
    (3, 4, 5, "cm"),
    (4, 3, 5, "cm"),
    (6, 8, 10, "cm"),
    (8, 6, 10, "m"),
    (12, 5, 13, "cm"),
    (8, 15, 17, "cm"),
    (15, 8, 17, "cm"),
    (9, 12, 15, "cm"),
    (12, 9, 15, "m"),
    (7, 24, 25, "cm"),
    (24, 7, 25, "cm"),
    (12, 16, 20, "cm"),
    (16, 12, 20, "m"),
    (15, 20, 25, "cm"),
    (10, 24, 26, "cm"),
    (16, 30, 34, "cm"),
)

# Compile-time geometric & trap-separation assertions.
for _d1, _d2, _s, _ in _KP1_FULL_DIAG_POOL:
    _a = (_d1 * _d2) // 2
    assert _a != _s * _s and _a != 4 * _s and _a != _d1 * _d2
for _s, _h, _ in _KP1_BASE_HEIGHT_POOL:
    assert _s > _h and _s * _h != _s * _s and _s * _h != 4 * _s
for _d1, _d2, _s, _h_dec, _ in _KP3_EQUATE_POOL:
    assert (_d1 // 2) ** 2 + (_d2 // 2) ** 2 == _s * _s
    assert to_dec(_d1 * _d2) / (Decimal("2") * to_dec(_s)) == _h_dec
    assert _h_dec < to_dec(_s)
for _h1, _h2, _s, _ in _KP4_PYTH_POOL:
    assert _h1 * _h1 + _h2 * _h2 == _s * _s and _h1 != _h2


def _pick_vertices(seed: int | None, occ: int, salt: int) -> tuple[str, str, str, str, str]:
    idx = ((seed or 1) * 5 + occ * 3 + salt) % len(RHOMBUS_VERTEX_SETS)
    return RHOMBUS_VERTEX_SETS[idx]


def _sample_params(
    task_id: str,
    sub_variant: str | None,
    seed: int | None,
    rng: random.Random,
    occ: int,
) -> dict[str, Any]:
    verts = _pick_vertices(seed, occ, salt=len(task_id))
    v0, v1, v2, v3, o_id = verts
    qname = f"{v0}{v1}{v2}{v3}"

    if task_id == "rhomb_area_full_diagonals":
        d1, d2, side, unit = pick_from_pool(_KP1_FULL_DIAG_POOL, NODE_ID, seed, rng, salt=11, occ=occ)
        area = (d1 * d2) // 2
        return {
            "verts": verts,
            "qname": qname,
            "diag1_name": f"{v0}{v2}",
            "diag2_name": f"{v1}{v3}",
            "d1": d1,
            "d2": d2,
            "side": side,
            "unit": unit,
            "area_val": area,
            "ans_dec": to_dec(area),
            "sub_variant": "full_diags",
        }

    if task_id == "rhomb_area_base_height":
        side, h, unit = pick_from_pool(_KP1_BASE_HEIGHT_POOL, NODE_ID, seed, rng, salt=17, occ=occ)
        area = side * h
        return {
            "verts": verts,
            "qname": qname,
            "side": side,
            "h": h,
            "unit": unit,
            "area_val": area,
            "ans_dec": to_dec(area),
            "sub_variant": "base_height",
        }

    if task_id == "rhomb_area_half_diagonals":
        h1, h2, unit = pick_from_pool(_KP2_HALF_DIAG_POOL, NODE_ID, seed, rng, salt=23, occ=occ)
        d1, d2 = 2 * h1, 2 * h2
        area = (d1 * d2) // 2
        return {
            "verts": verts,
            "qname": qname,
            "o_id": o_id,
            "seg1_name": f"{v0}{o_id}",
            "seg2_name": f"{v1}{o_id}",
            "half_d1": h1,
            "half_d2": h2,
            "d1": d1,
            "d2": d2,
            "unit": unit,
            "area_val": area,
            "ans_dec": to_dec(area),
            "sub_variant": "half_diags",
        }

    if task_id == "rhomb_perimeter_from_side":
        sv = sub_variant if sub_variant in ("direct", "unit_conv") else "direct"
        if sv == "direct":
            side_dec, unit = pick_from_pool(_KP2_PERIM_DIRECT_POOL, NODE_ID, seed, rng, salt=29, occ=occ)
            raw_unit = unit
            raw_side_dec = side_dec
        else:
            side_dec, raw_unit, unit = pick_from_pool(
                _KP2_PERIM_CONV_POOL, NODE_ID, seed, rng, salt=31, occ=occ
            )
            raw_side_dec = convert_length(side_dec, unit, raw_unit)
        perim_dec = Decimal("4") * side_dec
        return {
            "verts": verts,
            "qname": qname,
            "sub_variant": sv,
            "side": float(side_dec),
            "side_dec": side_dec,
            "raw_side_dec": raw_side_dec,
            "raw_unit": raw_unit,
            "unit": unit,
            "perim_val": float(perim_dec),
            "ans_dec": perim_dec,
        }

    if task_id == "rhomb_reverse_diagonal":
        d1, d2, unit = pick_from_pool(_KP3_REVERSE_POOL, NODE_ID, seed, rng, salt=37, occ=occ)
        area = (d1 * d2) // 2
        return {
            "verts": verts,
            "qname": qname,
            "diag1_name": f"{v0}{v2}",
            "diag2_name": f"{v1}{v3}",
            "d1": d1,
            "d2": d2,
            "unit": unit,
            "area_val": area,
            "ans_dec": to_dec(d2),
            "sub_variant": "reverse_diag",
        }

    if task_id == "rhomb_equate_formulas_height":
        d1, d2, side, h_dec, unit = pick_from_pool(
            _KP3_EQUATE_POOL, NODE_ID, seed, rng, salt=41, occ=occ
        )
        area = (d1 * d2) // 2
        return {
            "verts": verts,
            "qname": qname,
            "diag1_name": f"{v0}{v2}",
            "diag2_name": f"{v1}{v3}",
            "d1": d1,
            "d2": d2,
            "side": side,
            "area_val": area,
            "h_val": float(h_dec),
            "unit": unit,
            "ans_dec": h_dec,
            "sub_variant": "equate_height",
        }

    if task_id in ("rhomb_pythagoras_area", "rhomb_pythagoras_second_diag"):
        salt = 47 if task_id == "rhomb_pythagoras_area" else 53
        h1, h2, side, unit = pick_from_pool(_KP4_PYTH_POOL, NODE_ID, seed, rng, salt=salt, occ=occ)
        d1, d2 = 2 * h1, 2 * h2
        area = (d1 * d2) // 2
        ans_dec = to_dec(area) if task_id == "rhomb_pythagoras_area" else to_dec(d2)
        return {
            "verts": verts,
            "qname": qname,
            "o_id": o_id,
            "diag1_name": f"{v0}{v2}",
            "diag2_name": f"{v1}{v3}",
            "half_d1": h1,
            "half_d2": h2,
            "d1": d1,
            "d2": d2,
            "side": side,
            "unit": unit,
            "area_val": area,
            "ans_dec": ans_dec,
            "sub_variant": "pyth_area" if task_id == "rhomb_pythagoras_area" else "pyth_diag",
        }

    raise ValueError(f"Unsupported task_id '{task_id}' in {NODE_ID}")


def _build_diagram(task_id: str, params: dict[str, Any], seed: int) -> dict[str, Any]:
    verts = params["verts"]
    unit = params["unit"]
    qname = params["qname"]

    if task_id == "rhomb_area_full_diagonals":
        return build_rhombus_diagram(
            seed=seed,
            vertices=verts,
            mode="diagonals",
            side_label=format_diagram_length(params["side"], unit),
            alt_text=(
                f"Rhombus {qname} with equal sides of {params['side']} {unit} and dashed "
                f"perpendicular diagonals {params['diag1_name']} and {params['diag2_name']}."
            ),
        )

    if task_id == "rhomb_area_base_height":
        return build_rhombus_diagram(
            seed=seed,
            vertices=verts,
            mode="base_height",
            side_label=format_diagram_length(params["side"], unit),
            height_label=format_diagram_length(params["h"], unit),
            alt_text=(
                f"Rhombus {qname} resting on side {params['side']} {unit} with dashed "
                f"perpendicular height {params['h']} {unit}."
            ),
        )

    if task_id == "rhomb_area_half_diagonals":
        return build_rhombus_diagram(
            seed=seed,
            vertices=verts,
            mode="diagonals",
            half_d1_label=format_diagram_length(params["half_d1"], unit),
            half_d2_label=format_diagram_length(params["half_d2"], unit),
            alt_text=(
                f"Rhombus {qname} with diagonals bisecting at {params['o_id']} and labelled "
                f"half-diagonals {params['half_d1']} {unit} and {params['half_d2']} {unit}."
            ),
        )

    if task_id == "rhomb_perimeter_from_side":
        s_lbl = format_diagram_length(params["raw_side_dec"], params["raw_unit"])
        return build_rhombus_diagram(
            seed=seed,
            vertices=verts,
            mode="diagonals",
            side_label=s_lbl,
            show_centre_label=False,
            alt_text=f"Rhombus {qname} with four equal sides marked and side length {s_lbl}.",
        )

    if task_id == "rhomb_reverse_diagonal":
        return build_rhombus_diagram(
            seed=seed,
            vertices=verts,
            mode="diagonals",
            alt_text=(
                f"Rhombus {qname} with dashed perpendicular diagonals {params['diag1_name']} "
                f"and {params['diag2_name']}."
            ),
        )

    if task_id == "rhomb_equate_formulas_height":
        return build_rhombus_diagram(
            seed=seed,
            vertices=verts,
            mode="base_height",
            side_label=format_diagram_length(params["side"], unit),
            height_label="h",
            alt_text=(
                f"Rhombus {qname} with side length {params['side']} {unit} and unknown "
                f"perpendicular height h."
            ),
        )

    # KP 4 Pythagoras tasks
    return build_rhombus_diagram(
        seed=seed,
        vertices=verts,
        mode="diagonals",
        side_label=format_diagram_length(params["side"], unit),
        half_d2_label="x",
        alt_text=(
            f"Rhombus {qname} with equal sides of {params['side']} {unit} and dashed "
            f"perpendicular diagonals meeting at {params['o_id']}."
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

    if task_id == "rhomb_area_full_diagonals":
        d1, d2, side, area = params["d1"], params["d2"], params["side"], params["area_val"]
        prompt = (
            f"Rhombus ${qname}$ has full diagonals ${params['diag1_name']} = {d1}\\text{{ {unit}}}$ "
            f"and ${params['diag2_name']} = {d2}\\text{{ {unit}}}$, with side length "
            f"$s = {side}\\text{{ {unit}}}$. Calculate the area (in $\\text{{{unit}}}^2$). "
            f"Enter the numeric value only."
        )
        steps = [
            "$A = \\dfrac{1}{2} d_1 d_2$",
            f"$A = \\dfrac{{1}}{{2}} \\times {d1} \\times {d2}$",
            f"$A = {format_sa_latex(area)}\\text{{ {unit}}}^2$",
        ]
        mc_options, correct_opt = build_numeric_mc_options(
            ans_dec,
            [d1 * d2, side * side, 4 * side],
            rng,
            unit_latex=f"\\text{{ {unit}}}^2",
        )
        misconceptions = {
            format_sa_canonical(d1 * d2): "Remember the $\\dfrac{1}{2}$ in $A = \\dfrac{1}{2} d_1 d_2$.",
            format_sa_canonical(side * side): "A rhombus is slanted, so its area is not $s \\times s$. Use $A = \\dfrac{1}{2} d_1 d_2$.",
        }
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex=f"Use the diagonal area formula $A = \\dfrac{{1}}{{2}} d_1 d_2$ with full diagonals ${d1}$ and ${d2}$.",
                expected_sub_answer_exprs=[canon],
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex=f"Halve the product ${d1} \\times {d2} = {d1 * d2}$.",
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

    if task_id == "rhomb_area_base_height":
        side, h, area = params["side"], params["h"], params["area_val"]
        prompt = (
            f"Rhombus ${qname}$ has side length $b = {side}\\text{{ {unit}}}$ and perpendicular "
            f"height $h = {h}\\text{{ {unit}}}$. Calculate the area (in $\\text{{{unit}}}^2$). "
            f"Enter the numeric value only."
        )
        steps = [
            "$A = b \\times h$",
            f"$A = {side} \\times {h}$",
            f"$A = {format_sa_latex(area)}\\text{{ {unit}}}^2$",
        ]
        mc_options, correct_opt = build_numeric_mc_options(
            ans_dec,
            [side * side, 4 * side, (side * h) // 2],
            rng,
            unit_latex=f"\\text{{ {unit}}}^2",
        )
        misconceptions = {
            format_sa_canonical(side * side): "Multiply side length by perpendicular height $h$, not $s \\times s$.",
            format_sa_canonical(4 * side): "That is the perimeter ($4s$). Use $A = b \\times h$ for the area.",
        }
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex="A rhombus is a special parallelogram, so $A = b \\times h$ applies using the $90^\\circ$ height.",
                expected_sub_answer_exprs=[canon],
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex=f"Multiply base ${side}$ by perpendicular height ${h}$.",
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

    if task_id == "rhomb_area_half_diagonals":
        h1, h2, d1, d2, area = params["half_d1"], params["half_d2"], params["d1"], params["d2"], params["area_val"]
        prompt = (
            f"In rhombus ${qname}$, the diagonals bisect each other at ${params['o_id']}$ with "
            f"half-diagonals ${params['seg1_name']} = {h1}\\text{{ {unit}}}$ and "
            f"${params['seg2_name']} = {h2}\\text{{ {unit}}}$. Calculate the area "
            f"(in $\\text{{{unit}}}^2$). Enter the numeric value only."
        )
        steps = [
            f"$d_1 = 2 \\times {h1}$",
            f"$d_1 = {d1}\\text{{ {unit}}}$",
            f"$d_2 = 2 \\times {h2}$",
            f"$d_2 = {d2}\\text{{ {unit}}}$",
            f"$A = \\dfrac{{1}}{{2}} \\times {d1} \\times {d2}$",
            f"$A = {format_sa_latex(area)}\\text{{ {unit}}}^2$",
        ]
        mc_options, correct_opt = build_numeric_mc_options(
            ans_dec,
            [d1 * d2, h1 * h2, Decimal(h1 * h2) / Decimal("2")],
            rng,
            unit_latex=f"\\text{{ {unit}}}^2",
        )
        misconceptions = {
            format_sa_canonical(h1 * h2): "Double both half-diagonals first to get $d_1$ and $d_2$, then apply $A = \\dfrac{1}{2} d_1 d_2$.",
            format_sa_canonical(d1 * d2): "Remember to multiply by $\\dfrac{1}{2}$ in $A = \\dfrac{1}{2} d_1 d_2$.",
        }
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex=f"The given segments are half-diagonals. Double ${h1}$ and ${h2}$ to find full diagonals $d_1$ and $d_2$.",
                expected_sub_answer_exprs=[canon],
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex=f"Now compute $A = \\dfrac{{1}}{{2}} \\times {d1} \\times {d2}$.",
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

    if task_id == "rhomb_perimeter_from_side":
        side_dec: Decimal = params["side_dec"]
        raw_side_dec: Decimal = params["raw_side_dec"]
        raw_u = params["raw_unit"]
        if params["sub_variant"] == "unit_conv":
            prompt = (
                f"Rhombus ${qname}$ has side length $s = {format_sa_latex(raw_side_dec)}\\text{{ {raw_u}}}$. "
                f"Convert to $\\text{{{unit}}}$ and calculate the perimeter (in $\\text{{{unit}}}$). "
                f"Enter the numeric value only."
            )
            steps = [
                unit_conversion_step_latex(raw_side_dec, raw_u, side_dec, unit),
                "$P = 4s$",
                f"$P = 4 \\times {format_sa_latex(side_dec)}$",
                f"$P = {format_sa_latex(ans_dec)}\\text{{ {unit}}}$",
            ]
            d_list = [Decimal("4") * raw_side_dec, side_dec * side_dec, Decimal("2") * side_dec]
        else:
            prompt = (
                f"Rhombus ${qname}$ has four equal sides with side length "
                f"$s = {format_sa_latex(side_dec)}\\text{{ {unit}}}$. Calculate the perimeter "
                f"(in $\\text{{{unit}}}$). Enter the numeric value only."
            )
            steps = [
                "$P = 4s$",
                f"$P = 4 \\times {format_sa_latex(side_dec)}$",
                f"$P = {format_sa_latex(ans_dec)}\\text{{ {unit}}}$",
            ]
            d_list = [Decimal("2") * side_dec, side_dec * side_dec, Decimal("3") * side_dec]
        mc_options, correct_opt = build_numeric_mc_options(ans_dec, d_list, rng, unit_latex=unit)
        misconceptions = {
            format_sa_canonical(Decimal("2") * side_dec): "A rhombus has $4$ equal sides, so multiply the side length by $4$.",
            format_sa_canonical(side_dec * side_dec): "Perimeter adds the four outer sides ($P = 4s$); do not square the side length.",
        }
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex=f"All four sides of a rhombus are equal. Convert to $\\text{{{unit}}}$ if needed, then use $P = 4s$.",
                expected_sub_answer_exprs=[canon],
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex=f"Multiply ${format_sa_latex(side_dec)}$ by $4$.",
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

    if task_id == "rhomb_reverse_diagonal":
        d1, d2, area = params["d1"], params["d2"], params["area_val"]
        prompt = (
            f"Rhombus ${qname}$ has area $A = {format_sa_latex(area)}\\text{{ {unit}}}^2$ and "
            f"full diagonal ${params['diag1_name']} = {d1}\\text{{ {unit}}}$. Calculate the full "
            f"length of the other diagonal ${params['diag2_name']}$ (in $\\text{{{unit}}}$). "
            f"Enter the numeric value only."
        )
        steps = [
            "$A = \\dfrac{1}{2} d_1 d_2$",
            f"${format_sa_latex(area)} = \\dfrac{{1}}{{2}} \\times {d1} \\times d_2$",
            f"$2 \\times {format_sa_latex(area)} = {d1} \\times d_2$",
            f"$d_2 = \\dfrac{{{format_sa_latex(2 * area)}}}{{{d1}}}$",
            f"$d_2 = {d2}\\text{{ {unit}}}$",
        ]
        mc_options, correct_opt = build_numeric_mc_options(
            ans_dec,
            [Decimal(area) / Decimal(d1), d2 // 2, area - d1],
            rng,
            unit_latex=unit,
        )
        misconceptions = {
            format_sa_canonical(Decimal(area) / Decimal(d1)): "Remember the $\\dfrac{1}{2}$ in $A = \\dfrac{1}{2} d_1 d_2$: double the area first, then divide by $d_1$.",
            format_sa_canonical(area - d1): "Use inverse multiplication and division ($d_2 = \\dfrac{2A}{d_1}$), not subtraction.",
        }
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex=f"In $A = \\dfrac{{1}}{{2}} d_1 d_2$, double the area first ($2A = {2 * area}$) before dividing by $d_1 = {d1}$.",
                expected_sub_answer_exprs=[canon],
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex=f"Now divide ${2 * area}$ by ${d1}$.",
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

    if task_id == "rhomb_equate_formulas_height":
        d1, d2, side, area = params["d1"], params["d2"], params["side"], params["area_val"]
        prompt = (
            f"Rhombus ${qname}$ has diagonals $d_1 = {d1}\\text{{ {unit}}}$, "
            f"$d_2 = {d2}\\text{{ {unit}}}$, and side length $s = {side}\\text{{ {unit}}}$. "
            f"Equate $A = \\dfrac{{1}}{{2}} d_1 d_2$ and $A = b \\times h$ to calculate perpendicular "
            f"height $h$ (in $\\text{{{unit}}}$). Enter the numeric value only."
        )
        steps = [
            "$A = \\dfrac{1}{2} d_1 d_2$",
            f"$A = \\dfrac{{1}}{{2}} \\times {d1} \\times {d2}$",
            f"$A = {format_sa_latex(area)}\\text{{ {unit}}}^2$",
            f"${format_sa_latex(area)} = {side} \\times h$",
            f"$h = \\dfrac{{{format_sa_latex(area)}}}{{{side}}}$",
            f"$h = {format_sa_latex(ans_dec)}\\text{{ {unit}}}$",
        ]
        mc_options, correct_opt = build_numeric_mc_options(
            ans_dec,
            [side, Decimal(d1 * d2) / Decimal(side), area],
            rng,
            unit_latex=unit,
        )
        misconceptions = {
            format_sa_canonical(side): "The perpendicular height $h$ of a rhombus is shorter than its slanted side $s$.",
            format_sa_canonical(Decimal(d1 * d2) / Decimal(side)): "Remember the $\\dfrac{1}{2}$ when computing the area from the diagonals first.",
        }
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex=f"First calculate the area from the diagonals: $A = \\dfrac{{1}}{{2}} \\times {d1} \\times {d2}$.",
                expected_sub_answer_exprs=[canon],
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex=f"Now equate $A = s \\times h$ and divide ${format_sa_latex(area)}$ by side ${side}$.",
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

    # KP 4: Rhombus + Pythagoras (area OR second diagonal)
    h1, h2, d1, d2, side, area = (
        params["half_d1"],
        params["half_d2"],
        params["d1"],
        params["d2"],
        params["side"],
        params["area_val"],
    )
    if task_id == "rhomb_pythagoras_area":
        prompt = (
            f"Rhombus ${qname}$ has side $s = {side}\\text{{ {unit}}}$ and full diagonal "
            f"${params['diag1_name']} = {d1}\\text{{ {unit}}}$. Diagonals bisect at $90^\\circ$ at "
            f"${params['o_id']}$. Use Pythagoras to find the second diagonal, then calculate the "
            f"area (in $\\text{{{unit}}}^2$). Enter the numeric value only."
        )
        steps = [
            f"$\\text{{Half-diagonal}} = \\dfrac{{{d1}}}{{2}}$",
            f"$x^2 + {h1}^2 = {side}^2 \\quad (\\text{{Pythagoras}})$",
            f"$x^2 = {side * side} - {h1 * h1}$",
            f"$x = {h2}\\text{{ {unit}}}$",
            f"$d_2 = 2 \\times {h2}$",
            f"$A = \\dfrac{{1}}{{2}} \\times {d1} \\times {d2}$",
            f"$A = {format_sa_latex(area)}\\text{{ {unit}}}^2$",
        ]
        mc_options, correct_opt = build_numeric_mc_options(
            ans_dec,
            [(d1 * h2) // 2, d1 * d2, side * side],
            rng,
            unit_latex=f"\\text{{ {unit}}}^2",
        )
        misconceptions = {
            format_sa_canonical((d1 * h2) // 2): "Pythagoras gives only half of $d_2$. Double it before computing $A = \\dfrac{1}{2} d_1 d_2$.",
            format_sa_canonical(d1 * d2): "Remember to multiply by $\\dfrac{1}{2}$ in $A = \\dfrac{1}{2} d_1 d_2$.",
        }
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex=f"Halve ${d1}$ to get ${h1}$, then use Pythagoras: $x^2 = {side}^2 - {h1}^2$.",
                expected_sub_answer_exprs=[canon],
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex=f"Double $x = {h2}$ to get full diagonal $d_2 = {d2}$, then calculate $A = \\dfrac{{1}}{{2}} \\times {d1} \\times {d2}$.",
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

    # rhomb_pythagoras_second_diag
    prompt = (
        f"Rhombus ${qname}$ has side $s = {side}\\text{{ {unit}}}$ and full diagonal "
        f"${params['diag1_name']} = {d1}\\text{{ {unit}}}$. Diagonals bisect at $90^\\circ$ at "
        f"${params['o_id']}$. Use Pythagoras to calculate the full length of the second diagonal "
        f"${params['diag2_name']}$ (in $\\text{{{unit}}}$). Enter the numeric value only."
    )
    steps = [
        f"$\\text{{Half-diagonal}} = \\dfrac{{{d1}}}{{2}}$",
        f"$x^2 + {h1}^2 = {side}^2 \\quad (\\text{{Pythagoras}})$",
        f"$x^2 = {side * side} - {h1 * h1}$",
        f"$x = {h2}\\text{{ {unit}}}$",
        f"$d_2 = 2 \\times {h2}$",
        f"$d_2 = {d2}\\text{{ {unit}}}$",
    ]
    mc_options, correct_opt = build_numeric_mc_options(
        ans_dec,
        [h2, side, side - h1],
        rng,
        unit_latex=unit,
    )
    misconceptions = {
        format_sa_canonical(h2): "Pythagoras gives half of the second diagonal ($x$). Double it to find the full diagonal $d_2$.",
        format_sa_canonical(side): "The diagonal is not equal to the side length. Apply Pythagoras to find the half-diagonal first.",
    }
    socratic = [
        SocraticStepServerOnly(
            step_index=0,
            hint_sa_latex=f"Halve ${d1}$ to get ${h1}$, then apply Pythagoras: $x^2 = {side}^2 - {h1}^2$.",
            expected_sub_answer_exprs=[canon],
        ),
        SocraticStepServerOnly(
            step_index=1,
            hint_sa_latex=f"Double half-diagonal $x = {h2}$ to find full diagonal $d_2$.",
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

    if task_id == "rhomb_area_full_diagonals":
        d1, d2, side = we_params["d1"], we_params["d2"], we_params["side"]
        return build_geometry_worked_example(
            rule_summary_sa_latex=rule_summary,
            example_prompt_sa_latex=(
                f"Rhombus ${qname}$ has full diagonals ${we_params['diag1_name']} = {d1}\\text{{ {unit}}}$ "
                f"and ${we_params['diag2_name']} = {d2}\\text{{ {unit}}}$ (side $s = {side}\\text{{ {unit}}}$). "
                f"Calculate the area $A$ (in $\\text{{{unit}}}^2$)."
            ),
            solution_steps=[
                "$A = \\dfrac{1}{2} d_1 d_2$",
                f"$A = \\dfrac{{1}}{{2}} \\times {d1} \\times {d2}$",
            ],
            step_labels=[
                "Write the rhombus diagonal area formula",
                "Substitute both full diagonals (do not square the side)",
            ],
            step_highlight_ids=[
                ["seg_diag_top", "seg_diag_bot", "seg_diag_left", "seg_diag_right", "ang_centre_right"],
                ["seg_diag_top", "seg_diag_right"],
            ],
            faded_step_prompt_latex="$A = \\square$",
            faded_step_canonical_answer=canon,
            notebook_title=spec_title,
            diagram_spec=diagram,
        )

    if task_id == "rhomb_area_base_height":
        side, h = we_params["side"], we_params["h"]
        return build_geometry_worked_example(
            rule_summary_sa_latex=rule_summary,
            example_prompt_sa_latex=(
                f"Rhombus ${qname}$ has side length $b = {side}\\text{{ {unit}}}$ and perpendicular "
                f"height $h = {h}\\text{{ {unit}}}$. Calculate the area $A$ (in $\\text{{{unit}}}^2$)."
            ),
            solution_steps=[
                "$A = b \\times h$",
                f"$A = {side} \\times {h}$",
            ],
            step_labels=[
                "Use base times perpendicular height",
                "Substitute side length and perpendicular height",
            ],
            step_highlight_ids=[["seg_base", "seg_altitude", "ang_right"], ["seg_base", "seg_altitude"]],
            faded_step_prompt_latex="$A = \\square$",
            faded_step_canonical_answer=canon,
            notebook_title=spec_title,
            diagram_spec=diagram,
        )

    if task_id == "rhomb_area_half_diagonals":
        h1, h2, d1, d2 = we_params["half_d1"], we_params["half_d2"], we_params["d1"], we_params["d2"]
        return build_geometry_worked_example(
            rule_summary_sa_latex=rule_summary,
            example_prompt_sa_latex=(
                f"In rhombus ${qname}$, diagonals bisect at ${we_params['o_id']}$ with half-diagonals "
                f"${we_params['seg1_name']} = {h1}\\text{{ {unit}}}$ and "
                f"${we_params['seg2_name']} = {h2}\\text{{ {unit}}}$. Calculate the area $A$ (in $\\text{{{unit}}}^2$)."
            ),
            solution_steps=[
                f"$d_1 = 2 \\times {h1}$",
                f"$d_2 = 2 \\times {h2}$",
                f"$A = \\dfrac{{1}}{{2}} \\times {d1} \\times {d2}$",
            ],
            step_labels=[
                "Double the first half-diagonal to get full diagonal d1",
                "Double the second half-diagonal to get full diagonal d2",
                "Substitute both full diagonals into the area formula",
            ],
            step_highlight_ids=[
                ["seg_diag_top", "seg_diag_bot"],
                ["seg_diag_left", "seg_diag_right"],
                ["ang_centre_right"],
            ],
            faded_step_prompt_latex="$A = \\square$",
            faded_step_canonical_answer=canon,
            notebook_title=spec_title,
            diagram_spec=diagram,
        )

    if task_id == "rhomb_perimeter_from_side":
        side_dec: Decimal = we_params["side_dec"]
        raw_side_dec: Decimal = we_params["raw_side_dec"]
        raw_u = we_params["raw_unit"]
        if we_params["sub_variant"] == "unit_conv":
            we_steps = [
                unit_conversion_step_latex(raw_side_dec, raw_u, side_dec, unit),
                "$P = 4s$",
                f"$P = 4 \\times {format_sa_latex(side_dec)}$",
            ]
            we_labels = [
                f"Convert side length to {unit}",
                "Write the perimeter formula for four equal sides",
                "Multiply side length by 4",
            ]
            we_hl = [["seg_side_tr"], ["seg_side_tr", "seg_side_br", "seg_side_bl", "seg_side_tl"], ["seg_side_tr"]]
        else:
            we_steps = [
                "$P = 4s$",
                f"$P = 4 \\times {format_sa_latex(side_dec)}$",
            ]
            we_labels = [
                "All four sides of a rhombus are equal",
                "Multiply the side length by 4",
            ]
            we_hl = [["seg_side_tr", "seg_side_br", "seg_side_bl", "seg_side_tl"], ["seg_side_tr"]]
        return build_geometry_worked_example(
            rule_summary_sa_latex=rule_summary,
            example_prompt_sa_latex=(
                f"Rhombus ${qname}$ has side length $s = {format_sa_latex(raw_side_dec)}\\text{{ {raw_u}}}$. "
                f"Calculate the perimeter $P$ (in $\\text{{{unit}}}$)."
            ),
            solution_steps=we_steps,
            step_labels=we_labels,
            step_highlight_ids=we_hl,
            faded_step_prompt_latex="$P = \\square$",
            faded_step_canonical_answer=canon,
            notebook_title=spec_title,
            diagram_spec=diagram,
        )

    if task_id == "rhomb_reverse_diagonal":
        d1, area = we_params["d1"], we_params["area_val"]
        return build_geometry_worked_example(
            rule_summary_sa_latex=rule_summary,
            example_prompt_sa_latex=(
                f"Rhombus ${qname}$ has area $A = {format_sa_latex(area)}\\text{{ {unit}}}^2$ and "
                f"full diagonal ${we_params['diag1_name']} = {d1}\\text{{ {unit}}}$. "
                f"Calculate the other full diagonal $d_2$ (in $\\text{{{unit}}}$)."
            ),
            solution_steps=[
                f"${format_sa_latex(area)} = \\dfrac{{1}}{{2}} \\times {d1} \\times d_2$",
                f"$d_2 = \\dfrac{{{format_sa_latex(2 * area)}}}{{{d1}}}$",
            ],
            step_labels=[
                "Substitute area and known diagonal into A = (1/2) d1 d2",
                "Double the area and divide by the known diagonal",
            ],
            step_highlight_ids=[
                ["seg_diag_top", "seg_diag_bot"],
                ["seg_diag_left", "seg_diag_right"],
            ],
            faded_step_prompt_latex="$d_2 = \\square$",
            faded_step_canonical_answer=canon,
            notebook_title=spec_title,
            diagram_spec=diagram,
        )

    if task_id == "rhomb_equate_formulas_height":
        d1, d2, side, area = we_params["d1"], we_params["d2"], we_params["side"], we_params["area_val"]
        return build_geometry_worked_example(
            rule_summary_sa_latex=rule_summary,
            example_prompt_sa_latex=(
                f"Rhombus ${qname}$ has diagonals $d_1 = {d1}\\text{{ {unit}}}$, "
                f"$d_2 = {d2}\\text{{ {unit}}}$, and side $s = {side}\\text{{ {unit}}}$. "
                f"Calculate the perpendicular height $h$ (in $\\text{{{unit}}}$)."
            ),
            solution_steps=[
                f"$A = \\dfrac{{1}}{{2}} \\times {d1} \\times {d2}$",
                f"$A = {format_sa_latex(area)}\\text{{ {unit}}}^2$",
                f"$h = \\dfrac{{{format_sa_latex(area)}}}{{{side}}}$",
            ],
            step_labels=[
                "Compute the area from the two diagonals",
                "Evaluate the rhombus area",
                "Equate A = s x h and divide by side length",
            ],
            step_highlight_ids=[["seg_base"], ["seg_base"], ["seg_base", "seg_altitude", "ang_right"]],
            faded_step_prompt_latex="$h = \\square$",
            faded_step_canonical_answer=canon,
            notebook_title=spec_title,
            diagram_spec=diagram,
        )

    # KP 4 Pythagoras worked examples
    h1, h2, d1, d2, side = (
        we_params["half_d1"],
        we_params["half_d2"],
        we_params["d1"],
        we_params["d2"],
        we_params["side"],
    )
    if task_id == "rhomb_pythagoras_area":
        return build_geometry_worked_example(
            rule_summary_sa_latex=rule_summary,
            example_prompt_sa_latex=(
                f"Rhombus ${qname}$ has side $s = {side}\\text{{ {unit}}}$ and diagonal "
                f"${we_params['diag1_name']} = {d1}\\text{{ {unit}}}$. Use Pythagoras to find "
                f"the second diagonal and calculate the area $A$ (in $\\text{{{unit}}}^2$)."
            ),
            solution_steps=[
                f"$x^2 + {h1}^2 = {side}^2 \\quad (\\text{{Pythagoras}})$",
                f"$x = {h2}\\text{{ {unit}}}$",
                f"$d_2 = 2 \\times {h2}$",
                f"$A = \\dfrac{{1}}{{2}} \\times {d1} \\times {d2}$",
            ],
            step_labels=[
                "Halve the given diagonal and apply Pythagoras",
                "Solve for half of the second diagonal",
                "Double the half-diagonal to get full diagonal d2",
                "Substitute both full diagonals into the area formula",
            ],
            step_highlight_ids=[
                ["seg_side_tr", "seg_diag_top", "seg_diag_right", "ang_centre_right"],
                ["seg_diag_right"],
                ["seg_diag_left", "seg_diag_right"],
                ["seg_diag_top", "seg_diag_bot", "seg_diag_left", "seg_diag_right"],
            ],
            faded_step_prompt_latex="$A = \\square$",
            faded_step_canonical_answer=canon,
            notebook_title=spec_title,
            diagram_spec=diagram,
        )

    return build_geometry_worked_example(
        rule_summary_sa_latex=rule_summary,
        example_prompt_sa_latex=(
            f"Rhombus ${qname}$ has side $s = {side}\\text{{ {unit}}}$ and diagonal "
            f"${we_params['diag1_name']} = {d1}\\text{{ {unit}}}$. Use Pythagoras to find "
            f"the full length of the second diagonal $d_2$ (in $\\text{{{unit}}}$)."
        ),
        solution_steps=[
            f"$x^2 + {h1}^2 = {side}^2 \\quad (\\text{{Pythagoras}})$",
            f"$x^2 = {side * side} - {h1 * h1}$",
            f"$x = {h2}\\text{{ {unit}}}$",
            f"$d_2 = 2 \\times {h2}$",
        ],
        step_labels=[
            "Halve the known diagonal and apply Pythagoras",
            "Subtract squares to isolate x squared",
            "Take the positive square root to get half-diagonal x",
            "Double x to obtain the full second diagonal",
        ],
        step_highlight_ids=[
            ["seg_side_tr", "seg_diag_top", "seg_diag_right", "ang_centre_right"],
            ["seg_side_tr", "seg_diag_top"],
            ["seg_diag_right"],
            ["seg_diag_left", "seg_diag_right"],
        ],
        faded_step_prompt_latex="$d_2 = \\square$",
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
class AreaPerimeterRhombusGenerator(QuestionGenerator):
    """Atomic micro-generator for gr9_mea_002: Area and Perimeter of a Rhombus."""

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
            if k in ("verts", "ans_dec", "side_dec", "raw_side_dec"):
                continue
            seed_params_safe[k] = float(v) if isinstance(v, Decimal) else v

        misconceptions = sanitize_geometry_misconceptions(
            rendered["misconceptions"],
            canonical_expr_strings=rendered["target_list"],
            socratic_steps=rendered["socratic"],
            fallback_base=max(10, int(params["ans_dec"])),
            fallback_msg="Check whether you used full diagonals and the factor of 1/2 carefully.",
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
