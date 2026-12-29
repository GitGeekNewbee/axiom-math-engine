"""Standalone micro-generator for gr9_mea_003: Area and Perimeter of a Kite."""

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
    KITE_VERTEX_SETS,
    SHARED_LEG_KITE_TRIPLES,
    build_kite_diagram,
    build_numeric_mc_options,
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

NODE_ID = "gr9_mea_003"

_RULE_SUMMARY_BY_KP: dict[int, str] = {
    1: (
        "**Area of a Kite ($A = \\dfrac{1}{2} d_1 d_2$):**\n"
        "1. The diagonals of a kite cross at $90^\\circ$, so $A = \\dfrac{1}{2} d_1 d_2$.\n"
        "2. Always use the two **diagonals** — never multiply the adjacent outer sides $a$ and $b$."
    ),
    2: (
        "**Asymmetric Diagonal Segments and Perimeter:**\n"
        "1. Only the cross diagonal is bisected ($d_2 = 2 \\times \\text{half}$). Add the two unequal main segments: $d_1 = p + q$ (never double $p$ or $q$).\n"
        "2. A kite has two pairs of equal adjacent sides, so perimeter $P = 2(a + b)$."
    ),
    3: (
        "**Reverse-Solving Kite Diagonals and Segments:**\n"
        "1. From $A = \\dfrac{1}{2} d_1 d_2$, double the area before dividing: $d_1 = \\dfrac{2A}{d_2}$.\n"
        "2. Subtract the known upper segment $p$ to find the lower segment: $q = d_1 - p$."
    ),
    4: (
        "**Kite + Double Pythagoras:**\n"
        "1. Perpendicular diagonals create two pairs of right-angled triangles sharing the cross-diagonal half-leg.\n"
        "2. Apply Pythagoras twice to find unequal segments $p$ and $q$, add $d_1 = p + q$, then compute $A = \\dfrac{1}{2} d_1 d_2$."
    ),
}

_TIER_SLOTS: dict[int, list[tuple[str, str | None]]] = {
    1: [
        ("kite_area_full_diagonals", None),
        ("kite_area_full_diagonals_vertical", None),
    ],
    2: [
        ("kite_area_from_segments", None),
        ("kite_perimeter_adjacent_sides", "direct"),
        ("kite_area_from_segments", None),
        ("kite_perimeter_adjacent_sides", "unit_conv"),
    ],
    3: [
        ("kite_reverse_full_diagonal", None),
        ("kite_reverse_lower_segment", None),
    ],
    4: [
        ("kite_double_pythagoras_area", None),
        ("kite_double_pythagoras_main_diag", None),
    ],
}

# KP 1: Full diagonals (d1, d2, side_a, side_b, unit)
# Strict guards: side_a < side_b, A != side_a*side_b, A != 0.5*side_a*side_b, A != d1*d2, A != 2*(side_a+side_b).
_KP1_HORIZ_POOL: tuple[tuple[int, int, int, int, str], ...] = (
    (14, 8, 6, 12, "cm"),
    (16, 10, 7, 13, "cm"),
    (20, 12, 8, 16, "cm"),
    (18, 10, 7, 15, "cm"),
    (22, 14, 9, 17, "cm"),
    (15, 12, 8, 13, "m"),
    (24, 10, 7, 19, "cm"),
    (16, 14, 9, 15, "cm"),
    (20, 14, 10, 17, "m"),
    (19, 12, 8, 16, "cm"),
    (21, 10, 7, 18, "cm"),
    (26, 12, 9, 21, "m"),
    (17, 14, 9, 15, "cm"),
    (22, 10, 8, 18, "cm"),
    (25, 12, 9, 20, "cm"),
    (18, 14, 10, 16, "m"),
)

_KP1_VERT_POOL: tuple[tuple[int, int, int, int, str], ...] = (
    (16, 8, 6, 14, "cm"),
    (20, 10, 7, 17, "cm"),
    (14, 12, 8, 13, "cm"),
    (22, 12, 8, 18, "cm"),
    (18, 14, 9, 16, "cm"),
    (24, 14, 10, 19, "m"),
    (15, 14, 9, 14, "cm"),
    (21, 12, 8, 17, "cm"),
    (26, 10, 7, 22, "cm"),
    (19, 14, 9, 17, "m"),
    (23, 12, 8, 19, "cm"),
    (17, 12, 8, 14, "m"),
    (25, 14, 10, 21, "cm"),
    (20, 16, 11, 17, "cm"),
    (28, 12, 9, 23, "cm"),
    (16, 12, 8, 15, "m"),
)

# KP 2a: Asymmetric segments (p, q, half_cross r, unit) with p < q
_KP2_SEGMENTS_POOL: tuple[tuple[int, int, int, str], ...] = (
    (3, 9, 4, "cm"),
    (4, 11, 6, "cm"),
    (5, 12, 6, "cm"),
    (4, 9, 5, "cm"),
    (6, 13, 5, "cm"),
    (5, 11, 7, "cm"),
    (3, 11, 6, "m"),
    (6, 14, 7, "cm"),
    (4, 13, 8, "cm"),
    (7, 12, 6, "cm"),
    (5, 14, 8, "m"),
    (6, 15, 8, "cm"),
    (7, 15, 9, "cm"),
    (4, 12, 7, "m"),
    (5, 13, 9, "cm"),
    (8, 15, 7, "cm"),
)

# KP 2b: Perimeter (side_a, side_b, unit) with side_a < side_b
_KP2_PERIM_DIRECT_POOL: tuple[tuple[Decimal, Decimal, str], ...] = (
    (Decimal("6"), Decimal("11"), "cm"),
    (Decimal("8"), Decimal("14"), "cm"),
    (Decimal("9"), Decimal("15"), "cm"),
    (Decimal("7"), Decimal("16"), "cm"),
    (Decimal("10"), Decimal("17"), "cm"),
    (Decimal("11"), Decimal("19"), "m"),
    (Decimal("8.5"), Decimal("13.5"), "cm"),
    (Decimal("6.5"), Decimal("12.5"), "cm"),
    (Decimal("9.5"), Decimal("16.5"), "m"),
    (Decimal("12"), Decimal("21"), "cm"),
    (Decimal("7.5"), Decimal("14.5"), "cm"),
    (Decimal("10.5"), Decimal("18.5"), "m"),
)

# Unit conversion perimeter: (side_a_conv, side_b_conv, raw_unit, tgt_unit) where side_a is given in raw_unit
_KP2_PERIM_CONV_POOL: tuple[tuple[Decimal, Decimal, str, str], ...] = (
    (Decimal("6"), Decimal("13"), "mm", "cm"),
    (Decimal("8"), Decimal("15"), "mm", "cm"),
    (Decimal("7.5"), Decimal("14"), "mm", "cm"),
    (Decimal("9.5"), Decimal("17"), "mm", "cm"),
    (Decimal("5.5"), Decimal("12"), "mm", "cm"),
    (Decimal("11"), Decimal("19"), "mm", "cm"),
    (Decimal("2.5"), Decimal("6"), "cm", "m"),
    (Decimal("3.5"), Decimal("7"), "cm", "m"),
    (Decimal("4.2"), Decimal("8"), "cm", "m"),
    (Decimal("3.8"), Decimal("9"), "cm", "m"),
    (Decimal("4.5"), Decimal("10"), "cm", "m"),
    (Decimal("5.5"), Decimal("11"), "cm", "m"),
)

# KP 3a: Reverse full diagonal (d1, d2, unit) -> A = (d1 * d2) // 2
_KP3_REV_DIAG_POOL: tuple[tuple[int, int, str], ...] = (
    (14, 10, "cm"),
    (18, 12, "cm"),
    (20, 14, "cm"),
    (22, 10, "cm"),
    (16, 14, "cm"),
    (24, 12, "m"),
    (19, 10, "cm"),
    (21, 12, "cm"),
    (26, 14, "cm"),
    (17, 16, "m"),
    (23, 12, "cm"),
    (25, 14, "cm"),
    (15, 12, "m"),
    (28, 10, "cm"),
    (20, 16, "cm"),
    (22, 14, "m"),
)

# KP 3b: Reverse lower segment (p, q, d2, unit) with p < q, d1 = p + q, A = (d1 * d2) // 2
_KP3_REV_SEG_POOL: tuple[tuple[int, int, int, str], ...] = (
    (4, 10, 8, "cm"),
    (5, 11, 10, "cm"),
    (6, 13, 12, "cm"),
    (4, 12, 14, "cm"),
    (7, 13, 10, "cm"),
    (5, 14, 12, "m"),
    (6, 15, 14, "cm"),
    (8, 14, 10, "cm"),
    (5, 15, 16, "cm"),
    (7, 16, 12, "m"),
    (4, 15, 10, "cm"),
    (8, 17, 12, "cm"),
    (6, 16, 10, "m"),
    (9, 15, 14, "cm"),
    (7, 14, 16, "cm"),
    (5, 17, 12, "m"),
)

# KP 4: Double Pythagoras kite pairs (derived from verified SHARED_LEG_KITE_TRIPLES)
# Exclude (8, 6, 10, 15, 17) and (12, 5, 13, 9, 15) from one slot? Actually we have 12 triples with unit variation!
_KP4_DOUBLE_PYTH_POOL: tuple[tuple[int, int, int, int, int, str], ...] = tuple(
    (r, p, sa, q, sb, "cm" if idx % 3 != 2 else "m")
    for idx, (r, p, sa, q, sb) in enumerate(SHARED_LEG_KITE_TRIPLES)
)

# Verify strict geometric & trap guards at module import time.
for _d1, _d2, _sa, _sb, _ in _KP1_HORIZ_POOL + _KP1_VERT_POOL:
    _a = (_d1 * _d2) // 2
    assert _sa < _sb and _a != _sa * _sb and _a * 2 != _sa * _sb and _a != _d1 * _d2 and _a != 2 * (_sa + _sb)
for _p, _q, _r, _ in _KP2_SEGMENTS_POOL:
    assert _p < _q
for _r, _p, _sa, _q, _sb, _ in _KP4_DOUBLE_PYTH_POOL:
    _d1 = _p + _q
    _d2 = 2 * _r
    _area = (_d1 * _d2) // 2
    assert _p < _q and _sa < _sb
    assert _area != _sa * _sb and _area * 2 != _sa * _sb and _area != _d1 * _d2
    assert _area != 2 * _p * _r and _area != 2 * _q * _r


def _pick_vertices(seed: int | None, occ: int, salt: int) -> tuple[str, str, str, str, str]:
    idx = ((seed or 1) * 5 + occ * 3 + salt) % len(KITE_VERTEX_SETS)
    return KITE_VERTEX_SETS[idx]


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

    if task_id in ("kite_area_full_diagonals", "kite_area_full_diagonals_vertical"):
        pool = _KP1_HORIZ_POOL if task_id == "kite_area_full_diagonals" else _KP1_VERT_POOL
        salt = 11 if task_id == "kite_area_full_diagonals" else 17
        d1, d2, side_a, side_b, unit = pick_from_pool(pool, NODE_ID, seed, rng, salt=salt, occ=occ)
        area = (d1 * d2) // 2
        return {
            "verts": verts,
            "qname": qname,
            "diag1_name": f"{v0}{v2}",
            "diag2_name": f"{v1}{v3}",
            "d1": d1,
            "d2": d2,
            "side_a": side_a,
            "side_b": side_b,
            "unit": unit,
            "area_val": area,
            "ans_dec": to_dec(area),
            "sub_variant": "horiz" if task_id == "kite_area_full_diagonals" else "vert",
        }

    if task_id == "kite_area_from_segments":
        p, q, r, unit = pick_from_pool(_KP2_SEGMENTS_POOL, NODE_ID, seed, rng, salt=23, occ=occ)
        d1 = p + q
        d2 = 2 * r
        area = (d1 * d2) // 2
        return {
            "verts": verts,
            "qname": qname,
            "o_id": o_id,
            "seg_p_name": f"{v0}{o_id}",
            "seg_q_name": f"{o_id}{v2}",
            "seg_r_name": f"{v1}{o_id}",
            "p": p,
            "q": q,
            "r": r,
            "d1": d1,
            "d2": d2,
            "unit": unit,
            "area_val": area,
            "ans_dec": to_dec(area),
            "sub_variant": "segments",
        }

    if task_id == "kite_perimeter_adjacent_sides":
        sv = sub_variant if sub_variant in ("direct", "unit_conv") else "direct"
        if sv == "direct":
            sa_dec, sb_dec, unit = pick_from_pool(
                _KP2_PERIM_DIRECT_POOL, NODE_ID, seed, rng, salt=29, occ=occ
            )
            raw_unit = unit
            raw_sa_dec = sa_dec
        else:
            sa_dec, sb_dec, raw_unit, unit = pick_from_pool(
                _KP2_PERIM_CONV_POOL, NODE_ID, seed, rng, salt=31, occ=occ
            )
            raw_sa_dec = convert_length(sa_dec, unit, raw_unit)
        perim_dec = Decimal("2") * (sa_dec + sb_dec)
        return {
            "verts": verts,
            "qname": qname,
            "sub_variant": sv,
            "side_a": float(sa_dec),
            "side_b": float(sb_dec),
            "side_a_dec": sa_dec,
            "side_b_dec": sb_dec,
            "raw_sa_dec": raw_sa_dec,
            "raw_unit": raw_unit,
            "unit": unit,
            "perim_val": float(perim_dec),
            "ans_dec": perim_dec,
        }

    if task_id == "kite_reverse_full_diagonal":
        d1, d2, unit = pick_from_pool(_KP3_REV_DIAG_POOL, NODE_ID, seed, rng, salt=37, occ=occ)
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
            "ans_dec": to_dec(d1),
            "sub_variant": "rev_diag",
        }

    if task_id == "kite_reverse_lower_segment":
        p, q, d2, unit = pick_from_pool(_KP3_REV_SEG_POOL, NODE_ID, seed, rng, salt=41, occ=occ)
        d1 = p + q
        area = (d1 * d2) // 2
        return {
            "verts": verts,
            "qname": qname,
            "o_id": o_id,
            "diag2_name": f"{v1}{v3}",
            "seg_p_name": f"{v0}{o_id}",
            "seg_q_name": f"{o_id}{v2}",
            "p": p,
            "q": q,
            "d1": d1,
            "d2": d2,
            "unit": unit,
            "area_val": area,
            "ans_dec": to_dec(q),
            "sub_variant": "rev_seg",
        }

    if task_id in ("kite_double_pythagoras_area", "kite_double_pythagoras_main_diag"):
        salt = 47 if task_id == "kite_double_pythagoras_area" else 53
        r, p, sa, q, sb, unit = pick_from_pool(
            _KP4_DOUBLE_PYTH_POOL, NODE_ID, seed, rng, salt=salt, occ=occ
        )
        d1 = p + q
        d2 = 2 * r
        area = (d1 * d2) // 2
        ans_dec = to_dec(area) if task_id == "kite_double_pythagoras_area" else to_dec(d1)
        return {
            "verts": verts,
            "qname": qname,
            "o_id": o_id,
            "diag1_name": f"{v0}{v2}",
            "diag2_name": f"{v1}{v3}",
            "seg_r_name": f"{v1}{o_id}",
            "r": r,
            "p": p,
            "q": q,
            "side_a": sa,
            "side_b": sb,
            "d1": d1,
            "d2": d2,
            "unit": unit,
            "area_val": area,
            "ans_dec": ans_dec,
            "sub_variant": "dbl_pyth_area" if task_id == "kite_double_pythagoras_area" else "dbl_pyth_diag",
        }

    raise ValueError(f"Unsupported task_id '{task_id}' in {NODE_ID}")


def _build_diagram(task_id: str, params: dict[str, Any], seed: int) -> dict[str, Any]:
    verts = params["verts"]
    unit = params["unit"]
    qname = params["qname"]

    if task_id == "kite_area_full_diagonals":
        return build_kite_diagram(
            seed=seed,
            vertices=verts,
            upper_side_label=format_diagram_length(params["side_a"], unit),
            lower_side_label=format_diagram_length(params["side_b"], unit),
            orientation="horizontal",
            alt_text=(
                f"Kite {qname} with adjacent sides {params['side_a']} {unit} and {params['side_b']} "
                f"{unit}, and dashed perpendicular diagonals {params['diag1_name']} and {params['diag2_name']}."
            ),
        )

    if task_id == "kite_area_full_diagonals_vertical":
        return build_kite_diagram(
            seed=seed,
            vertices=verts,
            upper_side_label=format_diagram_length(params["side_a"], unit),
            lower_side_label=format_diagram_length(params["side_b"], unit),
            orientation="vertical",
            alt_text=(
                f"Vertical kite {qname} with adjacent sides {params['side_a']} {unit} and "
                f"{params['side_b']} {unit}, and dashed perpendicular diagonals."
            ),
        )

    if task_id == "kite_area_from_segments":
        return build_kite_diagram(
            seed=seed,
            vertices=verts,
            upper_main_label=format_diagram_length(params["p"], unit),
            lower_main_label=format_diagram_length(params["q"], unit),
            half_cross_label=format_diagram_length(params["r"], unit),
            orientation="horizontal",
            alt_text=(
                f"Kite {qname} with asymmetric main-diagonal segments {params['p']} {unit} and "
                f"{params['q']} {unit}, and bisected cross-diagonal half {params['r']} {unit}."
            ),
        )

    if task_id == "kite_perimeter_adjacent_sides":
        sa_lbl = format_diagram_length(params["raw_sa_dec"], params["raw_unit"])
        sb_lbl = format_diagram_length(params["side_b_dec"], unit)
        return build_kite_diagram(
            seed=seed,
            vertices=verts,
            upper_side_label=sa_lbl,
            lower_side_label=sb_lbl,
            orientation="horizontal",
            alt_text=(
                f"Kite {qname} with two pairs of equal adjacent sides marked: {sa_lbl} and {sb_lbl}."
            ),
        )

    if task_id == "kite_reverse_full_diagonal":
        return build_kite_diagram(
            seed=seed,
            vertices=verts,
            orientation="horizontal",
            alt_text=(
                f"Kite {qname} with dashed perpendicular diagonals {params['diag1_name']} "
                f"and {params['diag2_name']}."
            ),
        )

    if task_id == "kite_reverse_lower_segment":
        return build_kite_diagram(
            seed=seed,
            vertices=verts,
            upper_main_label=format_diagram_length(params["p"], unit),
            lower_main_label="q",
            orientation="horizontal",
            alt_text=(
                f"Kite {qname} with upper main-diagonal segment {params['p']} {unit} and "
                f"unknown lower segment q."
            ),
        )

    # KP 4 double Pythagoras
    return build_kite_diagram(
        seed=seed,
        vertices=verts,
        upper_main_label="p",
        lower_main_label="q",
        half_cross_label=format_diagram_length(params["r"], unit),
        upper_side_label=format_diagram_length(params["side_a"], unit),
        lower_side_label=format_diagram_length(params["side_b"], unit),
        orientation="horizontal",
        alt_text=(
            f"Kite {qname} with short side {params['side_a']} {unit}, long side {params['side_b']} "
            f"{unit}, cross-diagonal half {params['r']} {unit}, and unknown segments p and q."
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

    if task_id in ("kite_area_full_diagonals", "kite_area_full_diagonals_vertical"):
        d1, d2, sa, sb, area = params["d1"], params["d2"], params["side_a"], params["side_b"], params["area_val"]
        orient_prefix = "Vertical kite" if task_id == "kite_area_full_diagonals_vertical" else "Kite"
        prompt = (
            f"{orient_prefix} ${qname}$ has full diagonals ${params['diag1_name']} = {d1}\\text{{ {unit}}}$ "
            f"and ${params['diag2_name']} = {d2}\\text{{ {unit}}}$, with adjacent sides "
            f"$a = {sa}\\text{{ {unit}}}$ and $b = {sb}\\text{{ {unit}}}$. Calculate the area "
            f"(in $\\text{{{unit}}}^2$). Enter the numeric value only."
        )
        steps = [
            "$A = \\dfrac{1}{2} d_1 d_2$",
            f"$A = \\dfrac{{1}}{{2}} \\times {d1} \\times {d2}$",
            f"$A = {format_sa_latex(area)}\\text{{ {unit}}}^2$",
        ]
        mc_options, correct_opt = build_numeric_mc_options(
            ans_dec,
            [d1 * d2, sa * sb, 2 * (sa + sb)],
            rng,
            unit_latex=f"\\text{{ {unit}}}^2",
        )
        misconceptions = {
            format_sa_canonical(d1 * d2): "Remember to multiply by $\\dfrac{1}{2}$ in $A = \\dfrac{1}{2} d_1 d_2$.",
            format_sa_canonical(sa * sb): "Use the two perpendicular diagonals ($d_1$ and $d_2$), not the outer adjacent sides.",
        }
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex=f"Ignore the outer sides and use $A = \\dfrac{{1}}{{2}} d_1 d_2$ with diagonals ${d1}$ and ${d2}$.",
                expected_sub_answer_exprs=[canon],
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex=f"Calculate half of ${d1} \\times {d2} = {d1 * d2}$.",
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

    if task_id == "kite_area_from_segments":
        p, q, r, d1, d2, area = params["p"], params["q"], params["r"], params["d1"], params["d2"], params["area_val"]
        prompt = (
            f"In kite ${qname}$, the main diagonal is split into unequal segments "
            f"${params['seg_p_name']} = {p}\\text{{ {unit}}}$ and ${params['seg_q_name']} = {q}\\text{{ {unit}}}$, "
            f"while the bisected cross diagonal has half-length ${params['seg_r_name']} = {r}\\text{{ {unit}}}$. "
            f"Calculate the area (in $\\text{{{unit}}}^2$). Enter the numeric value only."
        )
        steps = [
            f"$d_1 = {p} + {q}$",
            f"$d_1 = {d1}\\text{{ {unit}}}$",
            f"$d_2 = 2 \\times {r}$",
            f"$d_2 = {d2}\\text{{ {unit}}}$",
            f"$A = \\dfrac{{1}}{{2}} \\times {d1} \\times {d2}$",
            f"$A = {format_sa_latex(area)}\\text{{ {unit}}}^2$",
        ]
        mc_options, correct_opt = build_numeric_mc_options(
            ans_dec,
            [d1 * d2, 2 * p * r, 2 * q * r],
            rng,
            unit_latex=f"\\text{{ {unit}}}^2",
        )
        misconceptions = {
            format_sa_canonical(2 * p * r): "Do not double the short segment $p$. Add both unequal main segments: $d_1 = p + q$.",
            format_sa_canonical(2 * q * r): "Do not double the long segment $q$. Add both unequal main segments: $d_1 = p + q$.",
            format_sa_canonical(d1 * d2): "Remember to multiply by $\\dfrac{1}{2}$ in $A = \\dfrac{1}{2} d_1 d_2$.",
        }
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex=f"Add the unequal main segments ($d_1 = {p} + {q}$) and double the bisected half ($d_2 = 2 \\times {r}$).",
                expected_sub_answer_exprs=[canon],
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex=f"Substitute into $A = \\dfrac{{1}}{{2}} \\times {d1} \\times {d2}$.",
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

    if task_id == "kite_perimeter_adjacent_sides":
        sa_dec: Decimal = params["side_a_dec"]
        sb_dec: Decimal = params["side_b_dec"]
        raw_sa_dec: Decimal = params["raw_sa_dec"]
        raw_u = params["raw_unit"]
        if params["sub_variant"] == "unit_conv":
            prompt = (
                f"Kite ${qname}$ has short adjacent sides $a = {format_sa_latex(raw_sa_dec)}\\text{{ {raw_u}}}$ "
                f"and long adjacent sides $b = {format_sa_latex(sb_dec)}\\text{{ {unit}}}$. Convert to "
                f"$\\text{{{unit}}}$ and calculate the perimeter (in $\\text{{{unit}}}$). "
                f"Enter the numeric value only."
            )
            steps = [
                unit_conversion_step_latex(raw_sa_dec, raw_u, sa_dec, unit),
                "$P = 2(a + b)$",
                f"$P = 2({format_sa_latex(sa_dec)} + {format_sa_latex(sb_dec)})$",
                f"$P = 2 \\times {format_sa_latex(sa_dec + sb_dec)}$",
                f"$P = {format_sa_latex(ans_dec)}\\text{{ {unit}}}$",
            ]
            d_list = [sa_dec + sb_dec, Decimal("2") * (raw_sa_dec + sb_dec), sa_dec * sb_dec]
        else:
            prompt = (
                f"Kite ${qname}$ has short adjacent sides $a = {format_sa_latex(sa_dec)}\\text{{ {unit}}}$ "
                f"and long adjacent sides $b = {format_sa_latex(sb_dec)}\\text{{ {unit}}}$. "
                f"Calculate the perimeter (in $\\text{{{unit}}}$). Enter the numeric value only."
            )
            steps = [
                "$P = 2(a + b)$",
                f"$P = 2({format_sa_latex(sa_dec)} + {format_sa_latex(sb_dec)})$",
                f"$P = 2 \\times {format_sa_latex(sa_dec + sb_dec)}$",
                f"$P = {format_sa_latex(ans_dec)}\\text{{ {unit}}}$",
            ]
            d_list = [sa_dec + sb_dec, sa_dec * sb_dec, Decimal("4") * sa_dec]
        mc_options, correct_opt = build_numeric_mc_options(ans_dec, d_list, rng, unit_latex=unit)
        misconceptions = {
            format_sa_canonical(sa_dec + sb_dec): "A kite has two pairs of equal adjacent sides, so double $(a + b)$.",
            format_sa_canonical(sa_dec * sb_dec): "Perimeter adds the four outer sides: $P = 2(a + b)$.",
        }
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex=f"Convert to $\\text{{{unit}}}$ if needed, then add one short side and one long side: $a + b$.",
                expected_sub_answer_exprs=[canon],
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex=f"Double ${format_sa_latex(sa_dec + sb_dec)}$ to include all four sides.",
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

    if task_id == "kite_reverse_full_diagonal":
        d1, d2, area = params["d1"], params["d2"], params["area_val"]
        prompt = (
            f"Kite ${qname}$ has area $A = {format_sa_latex(area)}\\text{{ {unit}}}^2$ and "
            f"cross diagonal ${params['diag2_name']} = {d2}\\text{{ {unit}}}$. Calculate the full "
            f"length of the main diagonal ${params['diag1_name']}$ (in $\\text{{{unit}}}$). "
            f"Enter the numeric value only."
        )
        steps = [
            "$A = \\dfrac{1}{2} d_1 d_2$",
            f"${format_sa_latex(area)} = \\dfrac{{1}}{{2}} \\times d_1 \\times {d2}$",
            f"$d_1 = \\dfrac{{{format_sa_latex(2 * area)}}}{{{d2}}}$",
            f"$d_1 = {d1}\\text{{ {unit}}}$",
        ]
        mc_options, correct_opt = build_numeric_mc_options(
            ans_dec,
            [Decimal(area) / Decimal(d2), area - d2, d1 + 4],
            rng,
            unit_latex=unit,
        )
        misconceptions = {
            format_sa_canonical(Decimal(area) / Decimal(d2)): "Remember the $\\dfrac{1}{2}$ in $A = \\dfrac{1}{2} d_1 d_2$: double the area before dividing by $d_2$.",
            format_sa_canonical(area - d2): "Use inverse multiplication/division ($d_1 = \\dfrac{2A}{d_2}$), not subtraction.",
        }
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex=f"Double the area first ($2A = {2 * area}$) to clear the $\\dfrac{{1}}{{2}}$.",
                expected_sub_answer_exprs=[canon],
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex=f"Divide ${2 * area}$ by cross diagonal ${d2}$.",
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

    if task_id == "kite_reverse_lower_segment":
        p, q, d1, d2, area = params["p"], params["q"], params["d1"], params["d2"], params["area_val"]
        prompt = (
            f"Kite ${qname}$ has area $A = {format_sa_latex(area)}\\text{{ {unit}}}^2$, cross diagonal "
            f"${params['diag2_name']} = {d2}\\text{{ {unit}}}$, and upper main segment "
            f"$p = {p}\\text{{ {unit}}}$. Calculate lower segment $q$ (in $\\text{{{unit}}}$). "
            f"Enter the numeric value only."
        )
        steps = [
            "$A = \\dfrac{1}{2} d_1 d_2$",
            f"$d_1 = \\dfrac{{2 \\times {format_sa_latex(area)}}}{{{d2}}}$",
            f"$d_1 = {d1}\\text{{ {unit}}}$",
            f"$q = {d1} - {p}$",
            f"$q = {q}\\text{{ {unit}}}$",
        ]
        mc_options, correct_opt = build_numeric_mc_options(
            ans_dec,
            [d1, p, d1 + p],
            rng,
            unit_latex=unit,
        )
        misconceptions = {
            format_sa_canonical(d1): f"${d1}$ is the full main diagonal $d_1$. Subtract upper segment $p = {p}$ to find $q$.",
            format_sa_canonical(p): "In a kite, the main diagonal segments $p$ and $q$ are unequal.",
        }
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex=f"First find the full main diagonal: $d_1 = \\dfrac{{2 \\times {area}}}{{{d2}}}$.",
                expected_sub_answer_exprs=[canon],
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex=f"Now subtract upper segment $p = {p}$ from full diagonal $d_1 = {d1}$.",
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

    # KP 4: Double Pythagoras (area OR main diagonal)
    r, p, q, sa, sb, d1, d2, area = (
        params["r"],
        params["p"],
        params["q"],
        params["side_a"],
        params["side_b"],
        params["d1"],
        params["d2"],
        params["area_val"],
    )
    if task_id == "kite_double_pythagoras_area":
        prompt = (
            f"Kite ${qname}$ has short side $a = {sa}\\text{{ {unit}}}$, long side "
            f"$b = {sb}\\text{{ {unit}}}$, and half of the cross diagonal "
            f"${params['seg_r_name']} = {r}\\text{{ {unit}}}$. Use Pythagoras twice to find "
            f"$p$ and $q$, then calculate the area (in $\\text{{{unit}}}^2$). "
            f"Enter the numeric value only."
        )
        steps = [
            f"$p^2 = {sa}^2 - {r}^2 \\quad (\\text{{Pythagoras}})$",
            f"$p = {p}\\text{{ {unit}}}$",
            f"$q^2 = {sb}^2 - {r}^2 \\quad (\\text{{Pythagoras}})$",
            f"$q = {q}\\text{{ {unit}}}$",
            f"$d_1 = {p} + {q}$",
            f"$d_2 = 2 \\times {r}$",
            f"$A = \\dfrac{{1}}{{2}} \\times {d1} \\times {d2}$",
            f"$A = {format_sa_latex(area)}\\text{{ {unit}}}^2$",
        ]
        mc_options, correct_opt = build_numeric_mc_options(
            ans_dec,
            [d1 * d2, sa * sb, 2 * p * r],
            rng,
            unit_latex=f"\\text{{ {unit}}}^2",
        )
        misconceptions = {
            format_sa_canonical(d1 * d2): "Remember to multiply by $\\dfrac{1}{2}$ in $A = \\dfrac{1}{2} d_1 d_2$.",
            format_sa_canonical(2 * p * r): "Do not double $p$. Use Pythagoras again on the lower triangle to find $q$, then add $d_1 = p + q$.",
            format_sa_canonical(sa * sb): "Use the perpendicular diagonals for area, not the outer adjacent sides.",
        }
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex=f"Apply Pythagoras twice: $p^2 = {sa}^2 - {r}^2$ and $q^2 = {sb}^2 - {r}^2$.",
                expected_sub_answer_exprs=[canon],
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex=f"Add $d_1 = {p} + {q} = {d1}$ and double $d_2 = 2 \\times {r} = {d2}$, then compute $A = \\dfrac{{1}}{{2}} d_1 d_2$.",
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

    # kite_double_pythagoras_main_diag
    prompt = (
        f"Kite ${qname}$ has short side $a = {sa}\\text{{ {unit}}}$, long side "
        f"$b = {sb}\\text{{ {unit}}}$, and half of the cross diagonal "
        f"${params['seg_r_name']} = {r}\\text{{ {unit}}}$. Use Pythagoras twice to calculate the "
        f"full length of main diagonal ${params['diag1_name']}$ (in $\\text{{{unit}}}$). "
        f"Enter the numeric value only."
    )
    steps = [
        f"$p^2 = {sa}^2 - {r}^2 \\quad (\\text{{Pythagoras}})$",
        f"$p = {p}\\text{{ {unit}}}$",
        f"$q^2 = {sb}^2 - {r}^2 \\quad (\\text{{Pythagoras}})$",
        f"$q = {q}\\text{{ {unit}}}$",
        f"$d_1 = {p} + {q}$",
        f"$d_1 = {d1}\\text{{ {unit}}}$",
    ]
    mc_options, correct_opt = build_numeric_mc_options(
        ans_dec,
        [2 * p, 2 * q, sa + sb],
        rng,
        unit_latex=unit,
    )
    misconceptions = {
        format_sa_canonical(2 * p): "The main diagonal of a kite is not bisected. Find $q$ separately and add $d_1 = p + q$.",
        format_sa_canonical(2 * q): "The main diagonal of a kite is not bisected. Find $p$ separately and add $d_1 = p + q$.",
    }
    socratic = [
        SocraticStepServerOnly(
            step_index=0,
            hint_sa_latex=f"Apply Pythagoras to both right-angled triangles: $p^2 = {sa}^2 - {r}^2$ and $q^2 = {sb}^2 - {r}^2$.",
            expected_sub_answer_exprs=[canon],
        ),
        SocraticStepServerOnly(
            step_index=1,
            hint_sa_latex=f"Add the two unequal segments: $d_1 = {p} + {q}$.",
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

    if task_id in ("kite_area_full_diagonals", "kite_area_full_diagonals_vertical"):
        d1, d2, sa, sb = we_params["d1"], we_params["d2"], we_params["side_a"], we_params["side_b"]
        return build_geometry_worked_example(
            rule_summary_sa_latex=rule_summary,
            example_prompt_sa_latex=(
                f"Kite ${qname}$ has full diagonals ${we_params['diag1_name']} = {d1}\\text{{ {unit}}}$ "
                f"and ${we_params['diag2_name']} = {d2}\\text{{ {unit}}}$ (sides $a = {sa}\\text{{ {unit}}}$, "
                f"$b = {sb}\\text{{ {unit}}}$). Calculate the area $A$ (in $\\text{{{unit}}}^2$)."
            ),
            solution_steps=[
                "$A = \\dfrac{1}{2} d_1 d_2$",
                f"$A = \\dfrac{{1}}{{2}} \\times {d1} \\times {d2}$",
            ],
            step_labels=[
                "Write the kite diagonal area formula",
                "Substitute both full diagonals (ignore outer side lengths)",
            ],
            step_highlight_ids=[
                ["seg_main_short", "seg_main_long", "seg_cross_top", "seg_cross_bot", "ang_centre_right"],
                ["seg_main_short", "seg_main_long", "seg_cross_top", "seg_cross_bot"],
            ],
            faded_step_prompt_latex="$A = \\square$",
            faded_step_canonical_answer=canon,
            notebook_title=spec_title,
            diagram_spec=diagram,
        )

    if task_id == "kite_area_from_segments":
        p, q, r, d1, d2 = we_params["p"], we_params["q"], we_params["r"], we_params["d1"], we_params["d2"]
        return build_geometry_worked_example(
            rule_summary_sa_latex=rule_summary,
            example_prompt_sa_latex=(
                f"In kite ${qname}$, the main diagonal has unequal segments "
                f"$p = {p}\\text{{ {unit}}}$ and $q = {q}\\text{{ {unit}}}$, and half of the "
                f"bisected cross diagonal is ${r}\\text{{ {unit}}}$. Calculate the area $A$ (in $\\text{{{unit}}}^2$)."
            ),
            solution_steps=[
                f"$d_1 = {p} + {q}$",
                f"$d_2 = 2 \\times {r}$",
                f"$A = \\dfrac{{1}}{{2}} \\times {d1} \\times {d2}$",
            ],
            step_labels=[
                "Add the unequal main-diagonal segments (never double one segment)",
                "Double the bisected cross-diagonal half",
                "Substitute full diagonals into the kite area formula",
            ],
            step_highlight_ids=[
                ["seg_main_short", "seg_main_long"],
                ["seg_cross_top", "seg_cross_bot"],
                ["ang_centre_right"],
            ],
            faded_step_prompt_latex="$A = \\square$",
            faded_step_canonical_answer=canon,
            notebook_title=spec_title,
            diagram_spec=diagram,
        )

    if task_id == "kite_perimeter_adjacent_sides":
        sa_dec: Decimal = we_params["side_a_dec"]
        sb_dec: Decimal = we_params["side_b_dec"]
        raw_sa_dec: Decimal = we_params["raw_sa_dec"]
        raw_u = we_params["raw_unit"]
        if we_params["sub_variant"] == "unit_conv":
            we_steps = [
                unit_conversion_step_latex(raw_sa_dec, raw_u, sa_dec, unit),
                "$P = 2(a + b)$",
                f"$P = 2 \\times {format_sa_latex(sa_dec + sb_dec)}$",
            ]
            we_labels = [
                f"Convert side a to matching {unit} units",
                "A kite has two equal short sides and two equal long sides",
                "Add a + b first, then double",
            ]
            we_hl = [
                ["seg_short_top"],
                ["seg_short_top", "seg_short_bot", "seg_long_top", "seg_long_bot"],
                ["seg_short_top", "seg_long_top"],
            ]
        else:
            we_steps = [
                "$P = 2(a + b)$",
                f"$P = 2({format_sa_latex(sa_dec)} + {format_sa_latex(sb_dec)})$",
                f"$P = 2 \\times {format_sa_latex(sa_dec + sb_dec)}$",
            ]
            we_labels = [
                "Write the kite perimeter formula",
                "Substitute one short side and one long side",
                "Add inside the brackets before doubling",
            ]
            we_hl = [
                ["seg_short_top", "seg_short_bot", "seg_long_top", "seg_long_bot"],
                ["seg_short_top", "seg_long_top"],
                ["seg_short_top", "seg_long_top"],
            ]
        return build_geometry_worked_example(
            rule_summary_sa_latex=rule_summary,
            example_prompt_sa_latex=(
                f"Kite ${qname}$ has short side $a = {format_sa_latex(raw_sa_dec)}\\text{{ {raw_u}}}$ "
                f"and long side $b = {format_sa_latex(sb_dec)}\\text{{ {unit}}}$. "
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

    if task_id == "kite_reverse_full_diagonal":
        d2, area = we_params["d2"], we_params["area_val"]
        return build_geometry_worked_example(
            rule_summary_sa_latex=rule_summary,
            example_prompt_sa_latex=(
                f"Kite ${qname}$ has area $A = {format_sa_latex(area)}\\text{{ {unit}}}^2$ and "
                f"cross diagonal ${we_params['diag2_name']} = {d2}\\text{{ {unit}}}$. "
                f"Calculate the full main diagonal $d_1$ (in $\\text{{{unit}}}$)."
            ),
            solution_steps=[
                f"${format_sa_latex(area)} = \\dfrac{{1}}{{2}} \\times d_1 \\times {d2}$",
                f"$d_1 = \\dfrac{{{format_sa_latex(2 * area)}}}{{{d2}}}$",
            ],
            step_labels=[
                "Substitute area and cross diagonal into A = (1/2) d1 d2",
                "Double the area and divide by the cross diagonal",
            ],
            step_highlight_ids=[
                ["seg_cross_top", "seg_cross_bot"],
                ["seg_main_short", "seg_main_long"],
            ],
            faded_step_prompt_latex="$d_1 = \\square$",
            faded_step_canonical_answer=canon,
            notebook_title=spec_title,
            diagram_spec=diagram,
        )

    if task_id == "kite_reverse_lower_segment":
        p, d1, d2, area = we_params["p"], we_params["d1"], we_params["d2"], we_params["area_val"]
        return build_geometry_worked_example(
            rule_summary_sa_latex=rule_summary,
            example_prompt_sa_latex=(
                f"Kite ${qname}$ has area $A = {format_sa_latex(area)}\\text{{ {unit}}}^2$, "
                f"cross diagonal ${we_params['diag2_name']} = {d2}\\text{{ {unit}}}$, and upper "
                f"segment $p = {p}\\text{{ {unit}}}$. Calculate lower segment $q$ (in $\\text{{{unit}}}$)."
            ),
            solution_steps=[
                f"$d_1 = \\dfrac{{2 \\times {format_sa_latex(area)}}}{{{d2}}}$",
                f"$d_1 = {d1}\\text{{ {unit}}}$",
                f"$q = {d1} - {p}$",
            ],
            step_labels=[
                "Double the area and divide by d2 to get full diagonal d1",
                "Evaluate full main diagonal d1",
                "Subtract upper segment p from full diagonal d1",
            ],
            step_highlight_ids=[
                ["seg_main_short", "seg_main_long"],
                ["seg_main_short", "seg_main_long"],
                ["seg_main_long"],
            ],
            faded_step_prompt_latex="$q = \\square$",
            faded_step_canonical_answer=canon,
            notebook_title=spec_title,
            diagram_spec=diagram,
        )

    # KP 4 double Pythagoras worked examples
    r, p, q, sa, sb, d1, d2 = (
        we_params["r"],
        we_params["p"],
        we_params["q"],
        we_params["side_a"],
        we_params["side_b"],
        we_params["d1"],
        we_params["d2"],
    )
    if task_id == "kite_double_pythagoras_area":
        return build_geometry_worked_example(
            rule_summary_sa_latex=rule_summary,
            example_prompt_sa_latex=(
                f"Kite ${qname}$ has short side $a = {sa}\\text{{ {unit}}}$, long side "
                f"$b = {sb}\\text{{ {unit}}}$, and cross-diagonal half ${r}\\text{{ {unit}}}$. "
                f"Use Pythagoras twice to find $p$ and $q$, then calculate area $A$ (in $\\text{{{unit}}}^2$)."
            ),
            solution_steps=[
                f"$p^2 = {sa}^2 - {r}^2 \\quad (\\text{{Pythagoras}})$",
                f"$q^2 = {sb}^2 - {r}^2 \\quad (\\text{{Pythagoras}})$",
                f"$d_1 = {p} + {q}$",
                f"$A = \\dfrac{{1}}{{2}} \\times {d1} \\times {d2}$",
            ],
            step_labels=[
                f"Find upper segment p = {p} {unit} in the smaller right-angled triangle",
                f"Find lower segment q = {q} {unit} in the larger right-angled triangle",
                f"Add unequal segments (d1 = {d1} {unit}) and double {r} (d2 = {d2} {unit})",
                "Substitute both full diagonals into the kite area formula",
            ],
            step_highlight_ids=[
                ["seg_short_top", "seg_main_short", "seg_cross_top", "ang_centre_right"],
                ["seg_long_top", "seg_main_long", "seg_cross_top", "ang_centre_right"],
                ["seg_main_short", "seg_main_long"],
                ["seg_main_short", "seg_main_long", "seg_cross_top", "seg_cross_bot"],
            ],
            faded_step_prompt_latex="$A = \\square$",
            faded_step_canonical_answer=canon,
            notebook_title=spec_title,
            diagram_spec=diagram,
        )

    return build_geometry_worked_example(
        rule_summary_sa_latex=rule_summary,
        example_prompt_sa_latex=(
            f"Kite ${qname}$ has short side $a = {sa}\\text{{ {unit}}}$, long side "
            f"$b = {sb}\\text{{ {unit}}}$, and cross-diagonal half ${r}\\text{{ {unit}}}$. "
            f"Use Pythagoras twice to find full main diagonal $d_1$ (in $\\text{{{unit}}}$)."
        ),
        solution_steps=[
            f"$p^2 = {sa}^2 - {r}^2 \\quad (\\text{{Pythagoras}})$",
            f"$p = {p}\\text{{ {unit}}}$",
            f"$q^2 = {sb}^2 - {r}^2 \\quad (\\text{{Pythagoras}})$",
            f"$q = {q}\\text{{ {unit}}}$",
            f"$d_1 = {p} + {q}$",
        ],
        step_labels=[
            "Apply Pythagoras to the smaller right-angled triangle",
            "Take the positive square root for upper segment p",
            "Apply Pythagoras to the larger right-angled triangle",
            "Take the positive square root for lower segment q",
            "Add both unequal segments to get full main diagonal d1",
        ],
        step_highlight_ids=[
            ["seg_short_top", "seg_main_short", "seg_cross_top", "ang_centre_right"],
            ["seg_main_short"],
            ["seg_long_top", "seg_main_long", "seg_cross_top", "ang_centre_right"],
            ["seg_main_long"],
            ["seg_main_short", "seg_main_long"],
        ],
        faded_step_prompt_latex="$d_1 = \\square$",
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
class AreaPerimeterKiteGenerator(QuestionGenerator):
    """Atomic micro-generator for gr9_mea_003: Area and Perimeter of a Kite."""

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
            if k in ("verts", "ans_dec", "side_a_dec", "side_b_dec", "raw_sa_dec"):
                continue
            seed_params_safe[k] = float(v) if isinstance(v, Decimal) else v

        misconceptions = sanitize_geometry_misconceptions(
            rendered["misconceptions"],
            canonical_expr_strings=rendered["target_list"],
            socratic_steps=rendered["socratic"],
            fallback_base=max(10, int(params["ans_dec"])),
            fallback_msg="Check how the main and cross diagonals split in a kite, then recalculate carefully.",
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
