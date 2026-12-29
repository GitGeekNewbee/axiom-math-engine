"""Standalone micro-generator for gr9_mea_009: Pythagoras in Composite 2D Figures and Measurement."""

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
    COMPOSITE_VERTEX_SETS,
    build_back_to_back_triangles_diagram,
    build_contextual_pythagoras_diagram,
    build_cutout_composite_diagram,
    build_isosceles_triangle_altitude_diagram,
    build_numeric_mc_options,
    build_rect_plus_triangle_diagram,
    find_task_by_id,
    format_diagram_length,
    format_sa_canonical,
    format_sa_latex,
    pick_from_pool,
    quantize_half_up,
    select_cycled_slot,
    sqrt_dec,
    to_dec,
)

NODE_ID = "gr9_mea_009"

_RULE_SUMMARY_BY_KP: dict[int, str] = {
    1: (
        "**Back-to-Back Right-Angled Triangles (Bridge Chains):**\n"
        "1. Solve the triangle with two known sides first to find the shared **bridge side** ($c^2 = a^2 + b^2 \\ (\\text{Pythagoras})$).\n"
        "2. Carry that bridge side into the second triangle; **subtract** when solving for a shorter side ($a^2 = c^2 - b^2$)."
    ),
    2: (
        "**Composite Perimeter and Isosceles Triangle Altitude:**\n"
        "1. For composite perimeter, find missing outer edges with Pythagoras and **exclude dashed internal seams**.\n"
        "2. For an isosceles triangle with full base $B$, **halve the base** first ($m = \\dfrac{B}{2}$), find altitude $h = \\sqrt{s^2 - m^2}$, then compute $A = \\dfrac{1}{2}Bh$."
    ),
    3: (
        "**Shaded Cut-Out Figures and Unrounded Surds:**\n"
        "1. Keep non-integer square roots **exact (unrounded)** through intermediate steps ($A_{\\text{shaded}} = A_{\\text{outer}} - A_{\\text{cut-out}}$).\n"
        "2. Round only the final answer to $2$ decimal places (`ROUND_HALF_UP`) with a South African decimal comma ($,$)."
    ),
    4: (
        "**Contextual 2D Measurement With Pythagoras:**\n"
        "1. Sketch right-angled triangles for shifted ladders, rectangular field shortcuts, or vertical masts with guy-wires.\n"
        "2. Keep intermediates unrounded and compute the exact difference or combined distance asked in the question."
    ),
}

_TIER_SLOTS: dict[int, list[tuple[str, str | None]]] = {
    1: [
        ("pyth_bridge_find_outer_hyp", None),
        ("pyth_bridge_find_outer_leg", None),
    ],
    2: [
        ("pyth_composite_rect_tri_perimeter", None),
        ("pyth_isosceles_triangle_area", None),
    ],
    3: [
        ("pyth_shaded_cutout_surd_area", None),
        ("pyth_composite_surd_perimeter", None),
    ],
    4: [
        ("pyth_context_ladder_shift", None),
        ("pyth_context_field_shortcut_and_mast", "field_shortcut"),
        ("pyth_context_ladder_shift", None),
        ("pyth_context_field_shortcut_and_mast", "mast_guy_wires"),
    ],
}

# KP 1a: Exact integer hyp-to-leg chains: (a1, b1, bridge, b2, x, unit)
# a1^2 + b1^2 = bridge^2 and bridge^2 + b2^2 = x^2 (excluded lesson WE: 3,4,5 -> 5,12,13)
_KP1_HYP_CHAIN_POOL: tuple[tuple[int, int, int, int, int, str], ...] = (
    (6, 8, 10, 24, 26, "cm"),
    (9, 12, 15, 8, 17, "cm"),
    (9, 12, 15, 20, 25, "cm"),
    (9, 12, 15, 36, 39, "cm"),
    (12, 16, 20, 21, 29, "cm"),
    (12, 16, 20, 15, 25, "m"),
    (12, 16, 20, 48, 52, "cm"),
    (18, 24, 30, 16, 34, "cm"),
    (18, 24, 30, 40, 50, "m"),
    (15, 20, 25, 60, 65, "cm"),
    (8, 6, 10, 24, 26, "m"),
    (12, 9, 15, 8, 17, "m"),
    (12, 9, 15, 20, 25, "cm"),
    (16, 12, 20, 21, 29, "m"),
    (24, 18, 30, 16, 34, "cm"),
    (20, 15, 25, 60, 65, "m"),
)

# KP 1b: Exact integer shared-vertical shorter-side chains: (a1, c1, bridge, c2, x, unit)
# a1^2 + bridge^2 = c1^2 and x^2 + bridge^2 = c2^2 (excluded lesson WE: 6,10,8 -> 17,15)
_KP1_LEG_CHAIN_POOL: tuple[tuple[int, int, int, int, int, str], ...] = (
    (5, 13, 12, 15, 9, "cm"),
    (5, 13, 12, 20, 16, "cm"),
    (9, 15, 12, 20, 16, "cm"),
    (5, 13, 12, 37, 35, "cm"),
    (8, 17, 15, 25, 20, "cm"),
    (20, 25, 15, 17, 8, "m"),
    (8, 17, 15, 39, 36, "cm"),
    (7, 25, 24, 26, 10, "cm"),
    (7, 25, 24, 30, 18, "m"),
    (10, 26, 24, 30, 18, "cm"),
    (12, 20, 16, 34, 30, "cm"),
    (15, 25, 20, 29, 21, "m"),
    (15, 17, 8, 10, 6, "cm"),
    (21, 29, 20, 25, 15, "cm"),
    (9, 15, 12, 37, 35, "m"),
    (16, 20, 12, 13, 5, "cm"),
)

# KP 2a: Composite rectangle + right-angled triangle perimeter: (rect_len, h, b, s, unit)
# Excluded lesson WE: rect_len=11, h=8, b=6, s=10
_KP2_RECT_TRI_PERIM_POOL: tuple[tuple[int, int, int, int, str], ...] = (
    (9, 4, 3, 5, "cm"),
    (12, 12, 5, 13, "cm"),
    (14, 8, 6, 10, "cm"),
    (10, 15, 8, 17, "cm"),
    (15, 12, 9, 15, "m"),
    (13, 6, 8, 10, "cm"),
    (16, 5, 12, 13, "cm"),
    (11, 24, 7, 25, "cm"),
    (18, 16, 12, 20, "m"),
    (14, 8, 15, 17, "cm"),
    (17, 9, 12, 15, "cm"),
    (20, 24, 10, 26, "m"),
    (8, 3, 4, 5, "cm"),
    (19, 12, 5, 13, "cm"),
    (15, 20, 15, 25, "m"),
    (12, 15, 8, 17, "cm"),
)

# KP 2b: Isosceles triangle altitude + area: (half_base m, height h, slant s, unit)
# Strictly s > 2*m (= full_base) so forgot_to_halve (sqrt(s^2 - (2m)^2)) is strictly real & positive!
# Excluded lesson WE: m=5, h=12, s=13
_KP2_ISOSCELES_POOL: tuple[tuple[int, int, int, str], ...] = (
    (8, 15, 17, "cm"),
    (7, 24, 25, "cm"),
    (10, 24, 26, "cm"),
    (12, 35, 37, "cm"),
    (15, 36, 39, "cm"),
    (16, 30, 34, "m"),
    (9, 40, 41, "cm"),
    (14, 48, 50, "cm"),
    (20, 48, 52, "m"),
    (24, 45, 51, "cm"),
    (11, 60, 61, "cm"),
    (18, 80, 82, "m"),
    (21, 72, 75, "cm"),
    (25, 60, 65, "cm"),
    (8, 15, 17, "m"),
    (7, 24, 25, "m"),
)

# KP 3a: Shaded rectangle with right-angled corner cut-out (non-integer surd leg):
# (rect_len, rect_wid, cut_b, cut_c, unit) -> cut_a = sqrt(cut_c^2 - cut_b^2) non-integer, cut_a < rect_wid, cut_b < rect_len
# Excluded lesson WE: 15, 10, 6, 9
_KP3_CUTOUT_SURD_POOL: tuple[tuple[int, int, int, int, str], ...] = (
    (16, 10, 5, 9, "cm"),
    (18, 11, 6, 11, "cm"),
    (14, 10, 5, 8, "cm"),
    (20, 12, 7, 11, "cm"),
    (17, 12, 6, 12, "m"),
    (19, 13, 8, 13, "cm"),
    (15, 11, 4, 9, "cm"),
    (22, 14, 7, 13, "m"),
    (16, 12, 5, 10, "cm"),
    (21, 13, 8, 12, "cm"),
    (18, 12, 7, 12, "m"),
    (20, 14, 9, 14, "cm"),
    (15, 12, 6, 11, "cm"),
    (24, 15, 8, 14, "cm"),
    (19, 12, 5, 11, "m"),
    (17, 13, 7, 10, "cm"),
)

# KP 3b: Composite rectangle + triangle perimeter with non-integer surd hypotenuse:
# (rect_len, h, b, unit) -> b^2 + h^2 strictly non-square (excluded lesson WE: 10, 7, 5)
_KP3_SURD_PERIM_POOL: tuple[tuple[int, int, int, str], ...] = (
    (11, 6, 5, "cm"),
    (12, 7, 4, "cm"),
    (13, 8, 5, "cm"),
    (14, 9, 6, "cm"),
    (9, 5, 6, "m"),
    (15, 7, 6, "cm"),
    (12, 8, 7, "cm"),
    (16, 9, 5, "m"),
    (11, 7, 8, "cm"),
    (14, 6, 7, "cm"),
    (13, 9, 8, "m"),
    (15, 5, 8, "cm"),
    (10, 8, 9, "cm"),
    (17, 6, 9, "m"),
    (12, 5, 7, "cm"),
    (16, 7, 9, "cm"),
)

# KP 4a: Ladder shifted down a wall: (ladder L, d1, h1, drop_h)
# h1 = sqrt(L^2 - d1^2), h2 = h1 - drop_h, d2 = sqrt(L^2 - h2^2), slide = d2 - d1 (strictly slide != drop_h!)
# Excluded lesson WE: L=25, d1=7, h1=24, drop_h=4
_KP4_LADDER_POOL: tuple[tuple[int, int, int, int], ...] = (
    (25, 7, 24, 9),
    (25, 15, 20, 13),
    (50, 14, 48, 8),
    (50, 14, 48, 18),
    (65, 16, 63, 3),
    (65, 25, 60, 4),
    (65, 16, 63, 7),
    (65, 33, 56, 4),
    (13, 5, 12, 3),
    (15, 9, 12, 2),
    (17, 8, 15, 3),
    (20, 12, 16, 3),
    (10, 6, 8, 3),
    (26, 10, 24, 5),
    (30, 18, 24, 4),
    (25, 7, 24, 6),
)

# KP 4b-1: Sports field diagonal shortcut: (length, width, noun)
# Excluded lesson WE: 40, 30
_KP4_FIELD_POOL: tuple[tuple[int, int, str], ...] = (
    (60, 45, "rugby field"),
    (80, 60, "soccer field"),
    (24, 10, "netball court"),
    (36, 15, "hockey half-pitch"),
    (48, 20, "athletics lawn"),
    (50, 30, "school quadrangle"),
    (70, 40, "cricket outfield strip"),
    (35, 25, "tennis practice court"),
    (90, 55, "sports pitch"),
    (45, 28, "community park"),
    (55, 35, "playing field"),
    (65, 42, "school sports ground"),
)

# KP 4b-2: Vertical radio mast with two guy-wires on opposite sides: (mast_h, wire1, wire2)
# Finds total ground span d1 + d2 = sqrt(w1^2 - h^2) + sqrt(w2^2 - h^2)
_KP4_MAST_POOL: tuple[tuple[int, int, int], ...] = (
    (12, 13, 15),   # 5 + 9 = 14
    (12, 13, 20),   # 5 + 16 = 21
    (12, 15, 20),   # 9 + 16 = 25
    (15, 17, 25),   # 8 + 20 = 28
    (24, 25, 26),   # 7 + 10 = 17
    (24, 25, 30),   # 7 + 18 = 25
    (24, 26, 30),   # 10 + 18 = 28
    (16, 20, 34),   # 12 + 30 = 42
    (20, 25, 29),   # 15 + 21 = 36
    (10, 14, 18),   # surd span
    (14, 18, 22),   # surd span
    (18, 22, 26),   # surd span
)


def _is_perfect_square(n: int) -> bool:
    r = int(n**0.5)
    return r * r == n


# Module-load geometric & trap-separation invariants
for _a1, _b1, _m, _b2, _x, _ in _KP1_HYP_CHAIN_POOL:
    assert _a1 * _a1 + _b1 * _b1 == _m * _m and _m * _m + _b2 * _b2 == _x * _x and _x > 1
for _a1, _c1, _m, _c2, _x, _ in _KP1_LEG_CHAIN_POOL:
    assert _a1 * _a1 + _m * _m == _c1 * _c1 and _x * _x + _m * _m == _c2 * _c2 and _x > 1
for _rl, _h, _b, _s, _ in _KP2_RECT_TRI_PERIM_POOL:
    assert _b * _b + _h * _h == _s * _s and _s > 1 and _h > 0
for _m, _h, _s, _ in _KP2_ISOSCELES_POOL:
    assert _m * _m + _h * _h == _s * _s and _s > 2 * _m
for _rl, _rw, _cb, _cc, _ in _KP3_CUTOUT_SURD_POOL:
    _rad = _cc * _cc - _cb * _cb
    assert _rad > 0 and not _is_perfect_square(_rad)
    assert sqrt_dec(_rad) < to_dec(_rw) and _cb < _rl
for _rl, _h, _b, _ in _KP3_SURD_PERIM_POOL:
    assert not _is_perfect_square(_b * _b + _h * _h)
for _l, _d1, _h1, _drop in _KP4_LADDER_POOL:
    assert _d1 * _d1 + _h1 * _h1 == _l * _l and 0 < _drop < _h1
    _h2 = _h1 - _drop
    _d2 = sqrt_dec(_l * _l - _h2 * _h2)
    assert abs((_d2 - to_dec(_d1)) - to_dec(_drop)) > Decimal("0.1")
for _mh, _w1, _w2 in _KP4_MAST_POOL:
    assert _w1 > _mh and _w2 > _mh


def _pick_verts4(seed: int | None, occ: int, salt: int) -> tuple[str, str, str, str]:
    idx = ((seed or 1) * 5 + occ * 3 + salt) % len(COMPOSITE_VERTEX_SETS)
    v0, v1, v2, v3, _ = COMPOSITE_VERTEX_SETS[idx]
    return (v0, v1, v2, v3)


def _pick_verts5(seed: int | None, occ: int, salt: int) -> tuple[str, str, str, str, str]:
    idx = ((seed or 1) * 5 + occ * 3 + salt) % len(COMPOSITE_VERTEX_SETS)
    return COMPOSITE_VERTEX_SETS[idx]


def _sample_params(
    task_id: str,
    sub_variant: str | None,
    seed: int | None,
    rng: random.Random,
    occ: int,
) -> dict[str, Any]:
    if task_id == "pyth_bridge_find_outer_hyp":
        verts = _pick_verts4(seed, occ, salt=11)
        a1, b1, bridge, b2, x, unit = pick_from_pool(_KP1_HYP_CHAIN_POOL, NODE_ID, seed, rng, salt=11, occ=occ)
        return {
            "verts": verts,
            "a1": a1,
            "b1": b1,
            "bridge": bridge,
            "b2": b2,
            "x": x,
            "unit": unit,
            "ans_val": x,
            "ans_dec": to_dec(x),
            "wrong_nosqrt_val": x * x,
            "sub_variant": "hyp_chain",
        }

    if task_id == "pyth_bridge_find_outer_leg":
        verts = _pick_verts4(seed, occ, salt=17)
        a1, c1, bridge, c2, x, unit = pick_from_pool(_KP1_LEG_CHAIN_POOL, NODE_ID, seed, rng, salt=17, occ=occ)
        wrong_add = quantize_half_up(sqrt_dec(c2 * c2 + bridge * bridge), 2)
        return {
            "verts": verts,
            "a1": a1,
            "c1": c1,
            "bridge": bridge,
            "c2": c2,
            "x": x,
            "unit": unit,
            "ans_val": x,
            "ans_dec": to_dec(x),
            "wrong_add_val": float(wrong_add),
            "wrong_add_dec": wrong_add,
            "wrong_nosqrt_val": x * x,
            "sub_variant": "leg_chain",
        }

    if task_id == "pyth_composite_rect_tri_perimeter":
        verts = _pick_verts5(seed, occ, salt=23)
        rect_len, h, b, s, unit = pick_from_pool(_KP2_RECT_TRI_PERIM_POOL, NODE_ID, seed, rng, salt=23, occ=occ)
        perim = 2 * rect_len + h + b + s
        return {
            "verts": verts,
            "rect_len": rect_len,
            "h": h,
            "b": b,
            "s": s,
            "unit": unit,
            "ans_val": perim,
            "ans_dec": to_dec(perim),
            "wrong_incl_internal_val": perim + h,
            "wrong_nosqrt_val": 2 * rect_len + h + b + s * s,
            "sub_variant": "rect_tri_perim",
        }

    if task_id == "pyth_isosceles_triangle_area":
        v0, v1, v2, v3 = _pick_verts4(seed, occ, salt=29)
        m, h, s, unit = pick_from_pool(_KP2_ISOSCELES_POOL, NODE_ID, seed, rng, salt=29, occ=occ)
        full_base = 2 * m
        area = m * h  # (1/2) * (2m) * h
        wrong_no_halve = quantize_half_up(to_dec(m) * sqrt_dec(s * s - full_base * full_base), 2)
        wrong_add = quantize_half_up(to_dec(m) * sqrt_dec(s * s + m * m), 2)
        return {
            "verts": (v0, v1, v2, v3),
            "half_base": m,
            "full_base": full_base,
            "h": h,
            "s": s,
            "unit": unit,
            "ans_val": area,
            "ans_dec": to_dec(area),
            "wrong_no_halve_val": float(wrong_no_halve),
            "wrong_no_halve_dec": wrong_no_halve,
            "wrong_add_val": float(wrong_add),
            "wrong_add_dec": wrong_add,
            "sub_variant": "isosceles_area",
        }

    if task_id == "pyth_shaded_cutout_surd_area":
        v0, v1, v2, v3, v4 = _pick_verts5(seed, occ, salt=31)
        v5 = "S" if "S" not in (v0, v1, v2, v3, v4) else "W"
        rect_len, rect_wid, cut_b, cut_c, unit = pick_from_pool(
            _KP3_CUTOUT_SURD_POOL, NODE_ID, seed, rng, salt=31, occ=occ
        )
        rad_diff = cut_c * cut_c - cut_b * cut_b
        exact_a = sqrt_dec(rad_diff)
        rect_area = to_dec(rect_len * rect_wid)
        exact_shaded = rect_area - (Decimal("0.5") * to_dec(cut_b) * exact_a)
        ans_dec = quantize_half_up(exact_shaded, 2)
        rad_add = cut_c * cut_c + cut_b * cut_b
        wrong_add = quantize_half_up(rect_area - (Decimal("0.5") * to_dec(cut_b) * sqrt_dec(rad_add)), 2)
        return {
            "verts": (v0, v1, v2, v3, v4, v5),
            "rect_len": rect_len,
            "rect_wid": rect_wid,
            "rect_area": rect_len * rect_wid,
            "cut_b": cut_b,
            "cut_c": cut_c,
            "rad_diff": rad_diff,
            "unit": unit,
            "ans_val": float(ans_dec),
            "ans_dec": ans_dec,
            "wrong_add_val": float(wrong_add),
            "wrong_add_dec": wrong_add,
            "sub_variant": "cutout_surd",
        }

    if task_id == "pyth_composite_surd_perimeter":
        verts = _pick_verts5(seed, occ, salt=37)
        rect_len, h, b, unit = pick_from_pool(_KP3_SURD_PERIM_POOL, NODE_ID, seed, rng, salt=37, occ=occ)
        rad_sum = b * b + h * h
        exact_s = sqrt_dec(rad_sum)
        known_outer = 2 * rect_len + h + b
        ans_dec = quantize_half_up(to_dec(known_outer) + exact_s, 2)
        wrong_incl = quantize_half_up(to_dec(known_outer + h) + exact_s, 2)
        wrong_nosqrt = to_dec(known_outer + rad_sum)
        return {
            "verts": verts,
            "rect_len": rect_len,
            "h": h,
            "b": b,
            "rad_sum": rad_sum,
            "known_outer": known_outer,
            "unit": unit,
            "ans_val": float(ans_dec),
            "ans_dec": ans_dec,
            "wrong_incl_internal_val": float(wrong_incl),
            "wrong_incl_internal_dec": wrong_incl,
            "wrong_nosqrt_val": float(wrong_nosqrt),
            "wrong_nosqrt_dec": wrong_nosqrt,
            "sub_variant": "surd_perim",
        }

    if task_id == "pyth_context_ladder_shift":
        ladder, d1, h1, drop_h = pick_from_pool(_KP4_LADDER_POOL, NODE_ID, seed, rng, salt=41, occ=occ)
        h2 = h1 - drop_h
        rad_d2 = ladder * ladder - h2 * h2
        exact_d2 = sqrt_dec(rad_d2)
        ans_dec = quantize_half_up(exact_d2 - to_dec(d1), 2)
        wrong_add = quantize_half_up(sqrt_dec(ladder * ladder + h2 * h2) - to_dec(d1), 2)
        return {
            "ladder": ladder,
            "d1": d1,
            "h1": h1,
            "drop_h": drop_h,
            "h2": h2,
            "rad_d2": rad_d2,
            "unit": "m",
            "ans_val": float(ans_dec),
            "ans_dec": ans_dec,
            "wrong_add_val": float(wrong_add),
            "wrong_add_dec": wrong_add,
            "sub_variant": "ladder_shift",
        }

    if task_id == "pyth_context_field_shortcut_and_mast":
        sv = sub_variant if sub_variant in ("field_shortcut", "mast_guy_wires") else "field_shortcut"
        if sv == "field_shortcut":
            f_len, f_wid, noun = pick_from_pool(_KP4_FIELD_POOL, NODE_ID, seed, rng, salt=43, occ=occ)
            rad = f_len * f_len + f_wid * f_wid
            exact_diag = sqrt_dec(rad)
            ans_dec = quantize_half_up(to_dec(f_len + f_wid) - exact_diag, 2)
            return {
                "sub_variant": "field_shortcut",
                "h_or_len": f_len,
                "w_or_span": f_wid,
                "rad": rad,
                "noun": noun,
                "unit": "m",
                "ans_val": float(ans_dec),
                "ans_dec": ans_dec,
            }
        mast_h, w1, w2 = pick_from_pool(_KP4_MAST_POOL, NODE_ID, seed, rng, salt=47, occ=occ)
        rad1 = w1 * w1 - mast_h * mast_h
        rad2 = w2 * w2 - mast_h * mast_h
        exact_span = sqrt_dec(rad1) + sqrt_dec(rad2)
        ans_dec = quantize_half_up(exact_span, 2)
        wrong_add = quantize_half_up(
            sqrt_dec(w1 * w1 + mast_h * mast_h) + sqrt_dec(w2 * w2 + mast_h * mast_h), 2
        )
        return {
            "sub_variant": "mast_guy_wires",
            "h_or_len": mast_h,
            "w_or_span": w1,
            "mast_h": mast_h,
            "w1": w1,
            "w2": w2,
            "rad1": rad1,
            "rad2": rad2,
            "unit": "m",
            "ans_val": float(ans_dec),
            "ans_dec": ans_dec,
            "wrong_add_val": float(wrong_add),
            "wrong_add_dec": wrong_add,
        }

    raise ValueError(f"Unsupported task_id '{task_id}' in {NODE_ID}")


def _build_diagram(task_id: str, params: dict[str, Any], seed: int) -> dict[str, Any]:
    unit = params["unit"]

    if task_id == "pyth_bridge_find_outer_hyp":
        v0, v1, v2, v3 = params["verts"]
        return build_back_to_back_triangles_diagram(
            seed=seed,
            vertices=(v0, v1, v2, v3),
            mode="hyp_to_leg",
            left_leg1_label=format_diagram_length(params["a1"], unit),
            left_leg2_label=format_diagram_length(params["b1"], unit),
            bridge_label="y",
            right_leg_label=format_diagram_length(params["b2"], unit),
            right_hyp_label="x",
            alt_text=(
                f"Joined right-angled triangles {v0}{v1}{v2} and {v0}{v2}{v3} sharing bridge side y, "
                f"with known legs {params['a1']} {unit}, {params['b1']} {unit}, {params['b2']} {unit}, and unknown hypotenuse x."
            ),
        )

    if task_id == "pyth_bridge_find_outer_leg":
        v0, v1, v2, v3 = params["verts"]
        return build_back_to_back_triangles_diagram(
            seed=seed,
            vertices=(v0, v1, v2, v3),
            mode="shared_vertical",
            left_leg1_label=format_diagram_length(params["a1"], unit),
            left_leg2_label=format_diagram_length(params["c1"], unit),
            bridge_label="y",
            right_leg_label="x",
            right_hyp_label=format_diagram_length(params["c2"], unit),
            alt_text=(
                f"Back-to-back right-angled triangles {v0}{v1}{v2} and {v3}{v1}{v2} sharing vertical bridge y, "
                f"with known sides {params['a1']} {unit}, {params['c1']} {unit}, {params['c2']} {unit}, and unknown base x."
            ),
        )

    if task_id in ("pyth_composite_rect_tri_perimeter", "pyth_composite_surd_perimeter"):
        verts = params["verts"]
        return build_rect_plus_triangle_diagram(
            seed=seed,
            vertices=verts,
            rect_len_label=format_diagram_length(params["rect_len"], unit),
            rect_height_label=format_diagram_length(params["h"], unit),
            tri_base_label=format_diagram_length(params["b"], unit),
            tri_hyp_label="s",
            alt_text=(
                f"Composite rectangle ({params['rect_len']} {unit} by {params['h']} {unit}) joined "
                f"along a dashed seam to a right-angled triangle with base {params['b']} {unit} and unknown slant side s."
            ),
        )

    if task_id == "pyth_isosceles_triangle_area":
        verts = params["verts"]
        return build_isosceles_triangle_altitude_diagram(
            seed=seed,
            vertices=verts,
            slant_label=format_diagram_length(params["s"], unit),
            full_base_label=format_diagram_length(params["full_base"], unit),
            height_label="h",
            alt_text=(
                f"Isosceles triangle with equal slant sides {params['s']} {unit}, full base "
                f"{params['full_base']} {unit}, and dashed perpendicular altitude h."
            ),
        )

    if task_id == "pyth_shaded_cutout_surd_area":
        verts = params["verts"]
        return build_cutout_composite_diagram(
            seed=seed,
            vertices=verts,
            outer_len_label=format_diagram_length(params["rect_len"], unit),
            outer_wid_label=format_diagram_length(params["rect_wid"], unit),
            cut_leg_label=format_diagram_length(params["cut_b"], unit),
            cut_hyp_label=format_diagram_length(params["cut_c"], unit),
            alt_text=(
                f"Shaded rectangle ({params['rect_len']} {unit} by {params['rect_wid']} {unit}) "
                f"with a right-angled corner triangle cut out (leg {params['cut_b']} {unit}, hypotenuse {params['cut_c']} {unit})."
            ),
        )

    if task_id == "pyth_context_ladder_shift":
        return build_contextual_pythagoras_diagram(
            seed=seed,
            context="ladder_shift",
            label_a=format_diagram_length(params["ladder"], "m"),
            label_b="x",
            label_c=format_diagram_length(params["d1"], "m"),
            label_d=format_diagram_length(params["drop_h"], "m"),
            alt_text=(
                f"A {params['ladder']} m ladder leans against a vertical wall {params['d1']} m from the wall "
                f"and slips {params['drop_h']} m down, causing the foot to slide x m outward."
            ),
        )

    # pyth_context_field_shortcut_and_mast
    if params["sub_variant"] == "field_shortcut":
        return build_contextual_pythagoras_diagram(
            seed=seed,
            context="field_diagonal",
            label_a=format_diagram_length(params["h_or_len"], "m"),
            label_b=format_diagram_length(params["w_or_span"], "m"),
            label_c="d",
            alt_text=(
                f"Rectangular {params['noun']} measuring {params['h_or_len']} m by {params['w_or_span']} m "
                f"with dashed diagonal shortcut d."
            ),
        )

    return build_contextual_pythagoras_diagram(
        seed=seed,
        context="mast_guy_wires",
        label_a=format_diagram_length(params["mast_h"], "m"),
        label_b=format_diagram_length(params["w1"], "m"),
        label_c=format_diagram_length(params["w2"], "m"),
        alt_text=(
            f"Vertical {params['mast_h']} m radio mast supported by guy-wires of {params['w1']} m "
            f"and {params['w2']} m anchored on opposite sides."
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
    unit = params["unit"]
    ans_dec: Decimal = params["ans_dec"]
    is_exact_int = ans_dec == ans_dec.to_integral_value()
    canon = format_sa_canonical(
        ans_dec,
        decimals=0 if is_exact_int else 2,
        strip_trailing_zeros=is_exact_int,
    )

    if task_id == "pyth_bridge_find_outer_hyp":
        v0, v1, v2, v3 = params["verts"]
        a1, b1, bridge, b2, x = params["a1"], params["b1"], params["bridge"], params["b2"], params["x"]
        prompt = (
            f"In composite figure ${v0}{v1}{v2}{v3}$, $\\angle {v1} = 90^\\circ$ and "
            f"$\\angle {v2} = 90^\\circ$. Given ${v1}{v2} = {a1}\\text{{ {unit}}}$, "
            f"${v0}{v1} = {b1}\\text{{ {unit}}}$, and ${v2}{v3} = {b2}\\text{{ {unit}}}$, "
            f"find shared bridge side $y = {v0}{v2}$ first, then calculate $x = {v0}{v3}$ "
            f"(in $\\text{{{unit}}}$). Enter the numeric value only."
        )
        steps = [
            f"$y^2 = {a1}^2 + {b1}^2 \\quad (\\text{{Pythagoras}})$",
            f"$y = {bridge}\\text{{ {unit}}}$",
            f"$x^2 = {bridge}^2 + {b2}^2 \\quad (\\text{{Pythagoras}})$",
            f"$x^2 = {x * x}$",
            f"$x = {x}\\text{{ {unit}}}$",
        ]
        mc_options, correct_opt = build_numeric_mc_options(
            ans_dec,
            [x * x, bridge + b2, bridge],
            rng,
            unit_latex=unit,
            decimals=0,
        )
        misconceptions = {
            format_sa_canonical(x * x): f"${x * x}$ is $x^2$. Take the positive square root to find $x$.",
            format_sa_canonical(bridge): f"${bridge}\\text{{ {unit}}}$ is the intermediate bridge side $y$. Now apply Pythagoras in $\\triangle {v0}{v2}{v3}$.",
        }
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex=f"Apply Pythagoras in $\\triangle {v0}{v1}{v2}$ first to find bridge side $y = {v0}{v2}$.",
                expected_sub_answer_exprs=[canon],
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex=f"Carry $y = {bridge}$ into $\\triangle {v0}{v2}{v3}$: solve $x^2 = {bridge}^2 + {b2}^2$ and take the square root.",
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

    if task_id == "pyth_bridge_find_outer_leg":
        v0, v1, v2, v3 = params["verts"]
        a1, c1, bridge, c2, x = params["a1"], params["c1"], params["bridge"], params["c2"], params["x"]
        wrong_add_dec: Decimal = params["wrong_add_dec"]
        prompt = (
            f"Back-to-back right-angled triangles ${v0}{v1}{v2}$ and ${v3}{v1}{v2}$ share vertical "
            f"bridge side $y = {v1}{v2}$, with $\\angle {v0}{v1}{v2} = \\angle {v3}{v1}{v2} = 90^\\circ$. "
            f"Given ${v0}{v1} = {a1}\\text{{ {unit}}}$, ${v0}{v2} = {c1}\\text{{ {unit}}}$, and "
            f"${v2}{v3} = {c2}\\text{{ {unit}}}$, calculate $x = {v1}{v3}$ (in $\\text{{{unit}}}$). "
            f"Enter the numeric value only."
        )
        steps = [
            f"$y^2 = {c1}^2 - {a1}^2 \\quad (\\text{{Pythagoras}})$",
            f"$y = {bridge}\\text{{ {unit}}}$",
            f"$x^2 = {c2}^2 - {bridge}^2 \\quad (\\text{{Pythagoras}})$",
            f"$x^2 = {x * x}$",
            f"$x = {x}\\text{{ {unit}}}$",
        ]
        mc_options, correct_opt = build_numeric_mc_options(
            ans_dec,
            [x * x, wrong_add_dec, bridge],
            rng,
            unit_latex=unit,
            decimals=2,
        )
        misconceptions = {
            format_sa_canonical(x * x): f"${x * x}$ is $x^2$. Take the square root to find $x$.",
            format_sa_canonical(wrong_add_dec): "Side $x$ is a shorter side, so subtract $y^2$ from the hypotenuse squared.",
        }
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex=f"Subtract in $\\triangle {v0}{v1}{v2}$ first to find vertical bridge $y^2 = {c1}^2 - {a1}^2$.",
                expected_sub_answer_exprs=[canon],
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex=f"Now subtract in $\\triangle {v3}{v1}{v2}$: $x^2 = {c2}^2 - {bridge}^2$, then take the square root.",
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

    if task_id == "pyth_composite_rect_tri_perimeter":
        v0, v1, v2, v3, v4 = params["verts"]
        rl, h, b, s = params["rect_len"], params["h"], params["b"], params["s"]
        perim = params["ans_val"]
        prompt = (
            f"Composite figure ${v0}{v1}{v2}{v3}{v4}$ joins rectangle ${v0}{v1}{v2}{v3}$ "
            f"(${v0}{v1} = {rl}\\text{{ {unit}}}$, ${v0}{v3} = {h}\\text{{ {unit}}}$) along dashed "
            f"internal edge ${v1}{v2}$ to right-angled $\\triangle {v1}{v4}{v2}$ "
            f"(${v1}{v4} = {b}\\text{{ {unit}}}$). Use Pythagoras to find slanted side $s = {v2}{v4}$, "
            f"then calculate the outer perimeter (in $\\text{{{unit}}}$). Enter the numeric value only."
        )
        steps = [
            f"$s^2 = {b}^2 + {h}^2 \\quad (\\text{{Pythagoras}})$",
            f"$s = {s}\\text{{ {unit}}}$",
            f"$P = {rl} + {b} + {s} + {rl} + {h}$",
            f"$P = {format_sa_latex(perim)}\\text{{ {unit}}}$",
        ]
        mc_options, correct_opt = build_numeric_mc_options(
            ans_dec,
            [perim + h, 2 * rl + h + b + s * s, rl + b + s + h],
            rng,
            unit_latex=unit,
            decimals=0,
        )
        misconceptions = {
            format_sa_canonical(perim + h): "Exclude the dashed internal seam from the outer perimeter.",
            format_sa_canonical(2 * rl + h + b + s * s): "Take the square root of $s^2$ before adding the outer edges.",
        }
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex=f"First apply Pythagoras to find slanted outer edge $s$: $s^2 = {b}^2 + {h}^2$.",
                expected_sub_answer_exprs=[canon],
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex=f"Add only the five outer edges (${rl} + {b} + {s} + {rl} + {h}$); leave out dashed seam ${v1}{v2}$.",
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

    if task_id == "pyth_isosceles_triangle_area":
        v_top, v_l, v_r, _ = params["verts"]
        m, h, s, full_b = params["half_base"], params["h"], params["s"], params["full_base"]
        area = params["ans_val"]
        wrong_no_halve: Decimal = params["wrong_no_halve_dec"]
        wrong_add: Decimal = params["wrong_add_dec"]
        prompt = (
            f"Isosceles $\\triangle {v_top}{v_l}{v_r}$ has equal slant sides "
            f"${v_top}{v_l} = {v_top}{v_r} = {s}\\text{{ {unit}}}$ and full base "
            f"${v_l}{v_r} = {full_b}\\text{{ {unit}}}$. Drop the perpendicular altitude $h$, "
            f"use Pythagoras to find $h$, and calculate the area (in $\\text{{{unit}}}^2$). "
            f"Enter the numeric value only."
        )
        steps = [
            f"$m = {full_b} \\div 2$",
            f"$h^2 = {s}^2 - {m}^2 \\quad (\\text{{Pythagoras}})$",
            f"$h = {h}\\text{{ {unit}}}$",
            f"$A = \\dfrac{{1}}{{2}} \\times {full_b} \\times {h}$",
            f"$A = {format_sa_latex(area)}\\text{{ {unit}}}^2$",
        ]
        mc_options, correct_opt = build_numeric_mc_options(
            ans_dec,
            [wrong_no_halve, wrong_add, full_b * h],
            rng,
            unit_latex=f"\\text{{ {unit}}}^2",
            decimals=2,
        )
        misconceptions = {
            format_sa_canonical(wrong_no_halve): "Halve the full base before applying Pythagoras to find altitude $h$.",
            format_sa_canonical(wrong_add): "Subtract half-base squared from the slant side squared ($h^2 = s^2 - m^2$).",
        }
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex=f"Halve full base ${full_b}$ first to get $m = {m}$, then solve $h^2 = {s}^2 - {m}^2$.",
                expected_sub_answer_exprs=[canon],
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex=f"Substitute full base ${full_b}$ and height $h = {h}$ into $A = \\dfrac{{1}}{{2}}Bh$.",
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

    if task_id == "pyth_shaded_cutout_surd_area":
        v0, v1, v2, v3, v4, v5 = params["verts"]
        rl, rw, ra = params["rect_len"], params["rect_wid"], params["rect_area"]
        cb, cc, rad_d = params["cut_b"], params["cut_c"], params["rad_diff"]
        wrong_add: Decimal = params["wrong_add_dec"]
        prompt = (
            f"Shaded rectangle ${v0}{v1}{v2}{v3}$ (${rl}\\text{{ {unit}}} \\times {rw}\\text{{ {unit}}}$) "
            f"has right-angled corner $\\triangle {v4}{v2}{v5}$ cut out, with leg "
            f"${v4}{v2} = {cb}\\text{{ {unit}}}$ and hypotenuse ${v4}{v5} = {cc}\\text{{ {unit}}}$. "
            f"Keep intermediate values unrounded and calculate the shaded area (in $\\text{{{unit}}}^2$) "
            f"rounded to $2$ decimal places (use a decimal comma). Enter the numeric value only."
        )
        steps = [
            f"$a = \\sqrt{{{cc}^2 - {cb}^2}} \\quad (\\text{{Pythagoras}})$",
            f"$a = \\sqrt{{{rad_d}}}\\text{{ {unit}}}$",
            f"$A_{{\\text{{rect}}}} = {rl} \\times {rw}$",
            f"$A_{{\\text{{shaded}}}} = {ra} - \\dfrac{{1}}{{2}} \\times {cb} \\times \\sqrt{{{rad_d}}}$",
            f"$A_{{\\text{{shaded}}}} = {format_sa_latex(ans_dec, decimals=2, strip_trailing_zeros=False)}\\text{{ {unit}}}^2$",
        ]
        mc_options, correct_opt = build_numeric_mc_options(
            ans_dec,
            [wrong_add, to_dec(ra) - Decimal("0.5") * to_dec(cb * cc), to_dec(ra)],
            rng,
            unit_latex=f"\\text{{ {unit}}}^2",
            decimals=2,
            strip_trailing_zeros=False,
        )
        misconceptions = {
            format_sa_canonical(wrong_add, decimals=2, strip_trailing_zeros=False): "Subtract $b^2$ from $c^2$ to find the missing shorter leg of the cut-out triangle.",
        }
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex=f"Express the missing cut-out leg as exact surd $a = \\sqrt{{{cc}^2 - {cb}^2}} = \\sqrt{{{rad_d}}}$ (do not round yet).",
                expected_sub_answer_exprs=[canon],
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex=f"Compute ${ra} - \\dfrac{{1}}{{2}} \\times {cb} \\times \\sqrt{{{rad_d}}}$ and round once to $2$ decimal places.",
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

    if task_id == "pyth_composite_surd_perimeter":
        v0, v1, v2, v3, v4 = params["verts"]
        rl, h, b, rad_s, known_o = (
            params["rect_len"],
            params["h"],
            params["b"],
            params["rad_sum"],
            params["known_outer"],
        )
        wrong_incl: Decimal = params["wrong_incl_internal_dec"]
        wrong_nosqrt: Decimal = params["wrong_nosqrt_dec"]
        prompt = (
            f"Rectangle ${v0}{v1}{v2}{v3}$ (${v0}{v1} = {rl}\\text{{ {unit}}}$, "
            f"${v0}{v3} = {h}\\text{{ {unit}}}$) is joined along dashed internal edge ${v1}{v2}$ "
            f"to right-angled $\\triangle {v1}{v4}{v2}$ with base ${v1}{v4} = {b}\\text{{ {unit}}}$. "
            f"Calculate the outer perimeter (in $\\text{{{unit}}}$) rounded to $2$ decimal places "
            f"(use a decimal comma). Enter the numeric value only."
        )
        steps = [
            f"$s = \\sqrt{{{b}^2 + {h}^2}} \\quad (\\text{{Pythagoras}})$",
            f"$s = \\sqrt{{{rad_s}}}\\text{{ {unit}}}$",
            f"$P = {rl} + {b} + {rl} + {h} + \\sqrt{{{rad_s}}}$",
            f"$P = {known_o} + \\sqrt{{{rad_s}}}$",
            f"$P = {format_sa_latex(ans_dec, decimals=2, strip_trailing_zeros=False)}\\text{{ {unit}}}$",
        ]
        mc_options, correct_opt = build_numeric_mc_options(
            ans_dec,
            [wrong_incl, wrong_nosqrt, to_dec(known_o)],
            rng,
            unit_latex=unit,
            decimals=2,
            strip_trailing_zeros=False,
        )
        misconceptions = {
            format_sa_canonical(wrong_incl, decimals=2, strip_trailing_zeros=False): "Leave out the dashed internal edge when finding outer perimeter.",
            format_sa_canonical(wrong_nosqrt): "Remember to take the square root $\\sqrt{b^2 + h^2}$ before adding.",
        }
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex=f"Keep slanted edge exact as $s = \\sqrt{{{b}^2 + {h}^2}} = \\sqrt{{{rad_s}}}$.",
                expected_sub_answer_exprs=[canon],
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex=f"Add outer edges ${known_o} + \\sqrt{{{rad_s}}}$ (exclude dashed seam ${v1}{v2}$) and round to $2$ decimal places.",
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

    if task_id == "pyth_context_ladder_shift":
        ladder, d1, h1, drop_h, h2, rad_d2 = (
            params["ladder"],
            params["d1"],
            params["h1"],
            params["drop_h"],
            params["h2"],
            params["rad_d2"],
        )
        wrong_add: Decimal = params["wrong_add_dec"]
        round_note = "" if is_exact_int else " Round to $2$ decimal places (use a decimal comma)."
        prompt = (
            f"A ${ladder}\\text{{ m}}$ ladder leans against a vertical wall with its foot "
            f"${d1}\\text{{ m}}$ from the wall. The top slips ${drop_h}\\text{{ m}}$ down the wall. "
            f"Calculate how many metres outward the foot slides ($x$, in $\\text{{m}}$).{round_note} "
            f"Enter the numeric value only."
        )
        ans_ltx = format_sa_latex(ans_dec, decimals=0 if is_exact_int else 2, strip_trailing_zeros=is_exact_int)
        steps = [
            f"$h_1^2 = {ladder}^2 - {d1}^2 \\quad (\\text{{Pythagoras}})$",
            f"$h_2 = {h1} - {drop_h}$",
            f"$d_2 = \\sqrt{{{ladder}^2 - {h2}^2}} \\quad (\\text{{Pythagoras}})$",
            f"$x = \\sqrt{{{rad_d2}}} - {d1}$",
            f"$x = {ans_ltx}\\text{{ m}}$",
        ]
        mc_options, correct_opt = build_numeric_mc_options(
            ans_dec,
            [wrong_add, to_dec(drop_h), quantize_half_up(sqrt_dec(rad_d2), 2)],
            rng,
            unit_latex="m",
            decimals=0 if is_exact_int else 2,
            strip_trailing_zeros=is_exact_int,
        )
        misconceptions = {
            format_sa_canonical(wrong_add, decimals=2, strip_trailing_zeros=False): "Subtract $h_2^2$ from the ladder length squared ($d_2^2 = L^2 - h_2^2$).",
            format_sa_canonical(drop_h): "The outward slide does not equal the downward drop: recalculate $d_2$ with Pythagoras first.",
        }
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex=f"First find initial height $h_1 = \\sqrt{{{ladder}^2 - {d1}^2}} = {h1}\\text{{ m}}$, then subtract ${drop_h}\\text{{ m}}$ to get $h_2 = {h2}\\text{{ m}}$.",
                expected_sub_answer_exprs=[canon],
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex=f"Find new foot distance $d_2 = \\sqrt{{{ladder}^2 - {h2}^2}}$ and subtract initial distance ${d1}\\text{{ m}}$.",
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

    # pyth_context_field_shortcut_and_mast
    if params["sub_variant"] == "field_shortcut":
        fl, fw, rad, noun = params["h_or_len"], params["w_or_span"], params["rad"], params["noun"]
        exact_diag = quantize_half_up(sqrt_dec(rad), 2)
        round_note = "" if is_exact_int else " Round to $2$ decimal places (use a decimal comma)."
        prompt = (
            f"A rectangular {noun} $PQRT$ is ${fl}\\text{{ m}}$ long and ${fw}\\text{{ m}}$ wide. "
            f"Calculate how many metres shorter walking diagonally across $PR$ is than walking "
            f"along edges $PQ$ and $QR$ (in $\\text{{m}}$).{round_note} Enter the numeric value only."
        )
        ans_ltx = format_sa_latex(ans_dec, decimals=0 if is_exact_int else 2, strip_trailing_zeros=is_exact_int)
        steps = [
            f"$d = \\sqrt{{{fl}^2 + {fw}^2}} \\quad (\\text{{Pythagoras}})$",
            f"$d = \\sqrt{{{rad}}}\\text{{ m}}$",
            f"$\\text{{Edges}} = {fl} + {fw}$",
            f"$\\text{{Saved}} = {fl + fw} - \\sqrt{{{rad}}}$",
            f"$\\text{{Saved}} = {ans_ltx}\\text{{ m}}$",
        ]
        mc_options, correct_opt = build_numeric_mc_options(
            ans_dec,
            [exact_diag, to_dec(fl + fw), to_dec(fl - fw)],
            rng,
            unit_latex="m",
            decimals=0 if is_exact_int else 2,
            strip_trailing_zeros=is_exact_int,
        )
        misconceptions = {
            format_sa_canonical(exact_diag, decimals=0 if is_exact_int else 2, strip_trailing_zeros=is_exact_int): "That is the diagonal length $d$. Subtract $d$ from $(L + W)$ to find how much shorter the shortcut is.",
        }
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex=f"Calculate the diagonal length $d = \\sqrt{{{fl}^2 + {fw}^2}}$ first.",
                expected_sub_answer_exprs=[canon],
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex=f"Subtract the diagonal from the two-edge distance ${fl + fw}\\text{{ m}}$.",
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

    # mast_guy_wires
    mh, w1, w2, rad1, rad2 = params["mast_h"], params["w1"], params["w2"], params["rad1"], params["rad2"]
    wrong_add = params["wrong_add_dec"]
    round_note = "" if is_exact_int else " Round to $2$ decimal places (use a decimal comma)."
    prompt = (
        f"A vertical radio mast $BM$ of height ${mh}\\text{{ m}}$ is supported by two straight "
        f"guy-wires $AM = {w1}\\text{{ m}}$ and $CM = {w2}\\text{{ m}}$ anchored on opposite sides "
        f"of the mast on level ground. Calculate the total distance $AC$ between the two ground "
        f"anchors (in $\\text{{m}}$).{round_note} Enter the numeric value only."
    )
    ans_ltx = format_sa_latex(ans_dec, decimals=0 if is_exact_int else 2, strip_trailing_zeros=is_exact_int)
    steps = [
        f"$AB = \\sqrt{{{w1}^2 - {mh}^2}} \\quad (\\text{{Pythagoras}})$",
        f"$BC = \\sqrt{{{w2}^2 - {mh}^2}} \\quad (\\text{{Pythagoras}})$",
        f"$AC = \\sqrt{{{rad1}}} + \\sqrt{{{rad2}}}$",
        f"$AC = {ans_ltx}\\text{{ m}}$",
    ]
    mc_options, correct_opt = build_numeric_mc_options(
        ans_dec,
        [wrong_add, to_dec(w1 + w2), to_dec(w1 + w2 - mh)],
        rng,
        unit_latex="m",
        decimals=0 if is_exact_int else 2,
        strip_trailing_zeros=is_exact_int,
    )
    misconceptions = {
        format_sa_canonical(wrong_add, decimals=2, strip_trailing_zeros=False): "Each ground leg is a shorter side, so subtract $h^2$ from each wire length squared.",
    }
    socratic = [
        SocraticStepServerOnly(
            step_index=0,
            hint_sa_latex=f"Apply Pythagoras separately on each side of the mast: $AB = \\sqrt{{{w1}^2 - {mh}^2}}$ and $BC = \\sqrt{{{w2}^2 - {mh}^2}}$.",
            expected_sub_answer_exprs=[canon],
        ),
        SocraticStepServerOnly(
            step_index=1,
            hint_sa_latex=f"Add the two unrounded ground distances $\\sqrt{{{rad1}}} + \\sqrt{{{rad2}}}$.",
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
    unit = we_params["unit"]
    ans_dec: Decimal = we_params["ans_dec"]
    is_exact_int = ans_dec == ans_dec.to_integral_value()
    canon = format_sa_canonical(
        ans_dec,
        decimals=0 if is_exact_int else 2,
        strip_trailing_zeros=is_exact_int,
    )
    rule_summary = _RULE_SUMMARY_BY_KP[kp_level]

    if task_id == "pyth_bridge_find_outer_hyp":
        v0, v1, v2, v3 = we_params["verts"]
        a1, b1, bridge, b2, x = we_params["a1"], we_params["b1"], we_params["bridge"], we_params["b2"], we_params["x"]
        return build_geometry_worked_example(
            rule_summary_sa_latex=rule_summary,
            example_prompt_sa_latex=(
                f"Joined right-angled triangles ${v0}{v1}{v2}$ and ${v0}{v2}{v3}$ share bridge side $y$. "
                f"Given ${v1}{v2} = {a1}\\text{{ {unit}}}$, ${v0}{v1} = {b1}\\text{{ {unit}}}$, and "
                f"${v2}{v3} = {b2}\\text{{ {unit}}}$, find $x = {v0}{v3}$."
            ),
            solution_steps=[
                f"$y^2 = {a1}^2 + {b1}^2 \\quad (\\text{{Pythagoras}})$",
                f"$y = {bridge}\\text{{ {unit}}}$",
                f"$x^2 = {bridge}^2 + {b2}^2 \\quad (\\text{{Pythagoras}})$",
                f"$x = \\sqrt{{{x * x}}}$",
            ],
            step_labels=[
                "Find the shared bridge side in the first right-angled triangle",
                "Take the square root to get the bridge length",
                "Carry the bridge length into the second triangle",
                "Evaluate the sum of squares, then take the square root",
            ],
            step_highlight_ids=[
                ["seg_t1_leg1", "seg_t1_leg2", "seg_bridge", "ang_right_1"],
                ["seg_bridge"],
                ["seg_bridge", "seg_t2_leg", "seg_t2_hyp", "ang_right_2"],
                ["seg_t2_hyp"],
            ],
            faded_step_prompt_latex="$x = \\square$",
            faded_step_canonical_answer=canon,
            notebook_title=spec_title,
            diagram_spec=diagram,
        )

    if task_id == "pyth_bridge_find_outer_leg":
        v0, v1, v2, v3 = we_params["verts"]
        a1, c1, bridge, c2, x = we_params["a1"], we_params["c1"], we_params["bridge"], we_params["c2"], we_params["x"]
        return build_geometry_worked_example(
            rule_summary_sa_latex=rule_summary,
            example_prompt_sa_latex=(
                f"Right-angled triangles ${v0}{v1}{v2}$ and ${v3}{v1}{v2}$ share vertical bridge $y$. "
                f"Given ${v0}{v1} = {a1}\\text{{ {unit}}}$, ${v0}{v2} = {c1}\\text{{ {unit}}}$, and "
                f"${v2}{v3} = {c2}\\text{{ {unit}}}$, calculate $x = {v1}{v3}$."
            ),
            solution_steps=[
                f"$y^2 = {c1}^2 - {a1}^2 \\quad (\\text{{Pythagoras}})$",
                f"$y = {bridge}\\text{{ {unit}}}$",
                f"$x^2 = {c2}^2 - {bridge}^2 \\quad (\\text{{Pythagoras}})$",
                f"$x = \\sqrt{{{x * x}}}$",
            ],
            step_labels=[
                "Subtract in the first triangle to find shared bridge y",
                "Take the square root to get the vertical bridge",
                "Subtract in the second triangle to find shorter side x",
                "Take the square root to solve for x",
            ],
            step_highlight_ids=[
                ["seg_left_base", "seg_left_hyp", "seg_bridge", "ang_right_1"],
                ["seg_bridge"],
                ["seg_bridge", "seg_right_hyp", "seg_right_base", "ang_right_2"],
                ["seg_right_base"],
            ],
            faded_step_prompt_latex="$x = \\square$",
            faded_step_canonical_answer=canon,
            notebook_title=spec_title,
            diagram_spec=diagram,
        )

    if task_id == "pyth_composite_rect_tri_perimeter":
        rl, h, b, s = we_params["rect_len"], we_params["h"], we_params["b"], we_params["s"]
        return build_geometry_worked_example(
            rule_summary_sa_latex=rule_summary,
            example_prompt_sa_latex=(
                f"A rectangle (${rl}\\text{{ {unit}}} \\times {h}\\text{{ {unit}}}$) joins a right-angled "
                f"triangle (base ${b}\\text{{ {unit}}}$) along a dashed seam. Calculate the outer perimeter $P$."
            ),
            solution_steps=[
                f"$s^2 = {b}^2 + {h}^2 \\quad (\\text{{Pythagoras}})$",
                f"$s = {s}\\text{{ {unit}}}$",
                f"$P = {rl} + {b} + {s} + {rl} + {h}$",
            ],
            step_labels=[
                "Apply Pythagoras to find the missing slanted outer edge",
                "Take the square root to obtain s",
                "Add only the five outer edges (exclude the dashed internal seam)",
            ],
            step_highlight_ids=[
                ["seg_tri_base", "seg_internal_seam", "seg_tri_hyp", "ang_tri_right"],
                ["seg_tri_hyp"],
                ["seg_rect_bot", "seg_tri_base", "seg_tri_hyp", "seg_rect_top", "seg_rect_left"],
            ],
            faded_step_prompt_latex="$P = \\square$",
            faded_step_canonical_answer=canon,
            notebook_title=spec_title,
            diagram_spec=diagram,
        )

    if task_id == "pyth_isosceles_triangle_area":
        m, h, s, full_b = we_params["half_base"], we_params["h"], we_params["s"], we_params["full_base"]
        return build_geometry_worked_example(
            rule_summary_sa_latex=rule_summary,
            example_prompt_sa_latex=(
                f"An isosceles triangle has equal slant sides ${s}\\text{{ {unit}}}$ and full base "
                f"${full_b}\\text{{ {unit}}}$. Find perpendicular height $h$ and calculate the area $A$."
            ),
            solution_steps=[
                f"$m = {full_b} \\div 2$",
                f"$h^2 = {s}^2 - {m}^2 \\quad (\\text{{Pythagoras}})$",
                f"$h = {h}\\text{{ {unit}}}$",
                f"$A = \\dfrac{{1}}{{2}} \\times {full_b} \\times {h}$",
            ],
            step_labels=[
                "Halve the full base because the altitude bisects the base",
                "Use Pythagoras to solve for perpendicular height h",
                "Take the positive square root",
                "Multiply half of the full base by height h",
            ],
            step_highlight_ids=[
                ["seg_full_base"],
                ["seg_slant_left", "seg_altitude", "ang_right"],
                ["seg_altitude"],
                ["seg_full_base", "seg_altitude"],
            ],
            faded_step_prompt_latex="$A = \\square$",
            faded_step_canonical_answer=canon,
            notebook_title=spec_title,
            diagram_spec=diagram,
        )

    if task_id == "pyth_shaded_cutout_surd_area":
        rl, rw, ra = we_params["rect_len"], we_params["rect_wid"], we_params["rect_area"]
        cb, cc, rad_d = we_params["cut_b"], we_params["cut_c"], we_params["rad_diff"]
        return build_geometry_worked_example(
            rule_summary_sa_latex=rule_summary,
            example_prompt_sa_latex=(
                f"A rectangle (${rl}\\text{{ {unit}}} \\times {rw}\\text{{ {unit}}}$) has a right-angled "
                f"corner cut out (leg ${cb}\\text{{ {unit}}}$, hypotenuse ${cc}\\text{{ {unit}}}$). "
                f"Calculate the shaded area to $2$ decimal places."
            ),
            solution_steps=[
                f"$a = \\sqrt{{{cc}^2 - {cb}^2}} \\quad (\\text{{Pythagoras}})$",
                f"$A_{{\\text{{rect}}}} = {rl} \\times {rw}$",
                f"$A_{{\\text{{shaded}}}} = {ra} - \\dfrac{{1}}{{2}} \\times {cb} \\times \\sqrt{{{rad_d}}}$",
            ],
            step_labels=[
                "Keep the missing cut-out leg in exact surd form",
                "Compute the full outer rectangle area",
                "Subtract the unrounded cut-out area and round once to 2 decimal places",
            ],
            step_highlight_ids=[
                ["seg_cut_leg", "seg_cut_hyp", "ang_cut_right"],
                ["seg_outer_len", "seg_outer_wid"],
                ["seg_outer_len", "seg_cut_hyp"],
            ],
            faded_step_prompt_latex="$A_{\\text{shaded}} = \\square$",
            faded_step_canonical_answer=canon,
            notebook_title=spec_title,
            diagram_spec=diagram,
        )

    if task_id == "pyth_composite_surd_perimeter":
        rl, h, b, rad_s, known_o = (
            we_params["rect_len"],
            we_params["h"],
            we_params["b"],
            we_params["rad_sum"],
            we_params["known_outer"],
        )
        return build_geometry_worked_example(
            rule_summary_sa_latex=rule_summary,
            example_prompt_sa_latex=(
                f"A rectangle (${rl}\\text{{ {unit}}} \\times {h}\\text{{ {unit}}}$) joins a right-angled "
                f"triangle (base ${b}\\text{{ {unit}}}$) along a dashed seam. Find outer perimeter $P$ to $2$ decimal places."
            ),
            solution_steps=[
                f"$s = \\sqrt{{{b}^2 + {h}^2}} \\quad (\\text{{Pythagoras}})$",
                f"$P = {known_o} + \\sqrt{{{rad_s}}}$",
            ],
            step_labels=[
                "Express the missing slanted outer edge as an exact surd",
                "Add the outer edges (excluding the dashed seam) and round to 2 decimal places",
            ],
            step_highlight_ids=[
                ["seg_tri_base", "seg_tri_hyp", "ang_tri_right"],
                ["seg_rect_bot", "seg_tri_base", "seg_tri_hyp", "seg_rect_top", "seg_rect_left"],
            ],
            faded_step_prompt_latex="$P = \\square$",
            faded_step_canonical_answer=canon,
            notebook_title=spec_title,
            diagram_spec=diagram,
        )

    if task_id == "pyth_context_ladder_shift":
        ladder, d1, h1, drop_h, h2, rad_d2 = (
            we_params["ladder"],
            we_params["d1"],
            we_params["h1"],
            we_params["drop_h"],
            we_params["h2"],
            we_params["rad_d2"],
        )
        return build_geometry_worked_example(
            rule_summary_sa_latex=rule_summary,
            example_prompt_sa_latex=(
                f"A ${ladder}\\text{{ m}}$ ladder stands ${d1}\\text{{ m}}$ from a wall. Its top slips "
                f"${drop_h}\\text{{ m}}$ down. How far outward does the foot slide?"
            ),
            solution_steps=[
                f"$h_1^2 = {ladder}^2 - {d1}^2 \\quad (\\text{{Pythagoras}})$",
                f"$h_2 = {h1} - {drop_h}$",
                f"$d_2 = \\sqrt{{{ladder}^2 - {h2}^2}} \\quad (\\text{{Pythagoras}})$",
                f"$x = \\sqrt{{{rad_d2}}} - {d1}$",
            ],
            step_labels=[
                "Find initial wall height using Pythagoras",
                "Subtract the drop to get the new height on the wall",
                "Find the new foot distance using the same ladder length",
                "Subtract the original foot distance from the new distance",
            ],
            step_highlight_ids=[
                ["seg_ladder_init", "seg_ground_init", "ang_wall_ground"],
                ["seg_wall_drop"],
                ["seg_ladder_shifted", "seg_wall_lower"],
                ["seg_ground_slide"],
            ],
            faded_step_prompt_latex="$x = \\square$",
            faded_step_canonical_answer=canon,
            notebook_title=spec_title,
            diagram_spec=diagram,
        )

    # pyth_context_field_shortcut_and_mast
    if we_params["sub_variant"] == "field_shortcut":
        fl, fw, rad = we_params["h_or_len"], we_params["w_or_span"], we_params["rad"]
        return build_geometry_worked_example(
            rule_summary_sa_latex=rule_summary,
            example_prompt_sa_latex=(
                f"A rectangular field is ${fl}\\text{{ m}}$ by ${fw}\\text{{ m}}$. How many metres "
                f"shorter is walking diagonally than walking along two adjacent edges?"
            ),
            solution_steps=[
                f"$d = \\sqrt{{{fl}^2 + {fw}^2}} \\quad (\\text{{Pythagoras}})$",
                f"$\\text{{Edges}} = {fl} + {fw}$",
                f"$\\text{{Saved}} = {fl + fw} - \\sqrt{{{rad}}}$",
            ],
            step_labels=[
                "Express the diagonal shortcut using Pythagoras",
                "Add the two adjacent sides of the field",
                "Subtract the diagonal from the two-edge distance",
            ],
            step_highlight_ids=[
                ["seg_field_len", "seg_field_wid", "seg_field_diag", "ang_right"],
                ["seg_field_len", "seg_field_wid"],
                ["seg_field_diag"],
            ],
            faded_step_prompt_latex="$\\text{Saved} = \\square$",
            faded_step_canonical_answer=canon,
            notebook_title=spec_title,
            diagram_spec=diagram,
        )

    mh, w1, w2, rad1, rad2 = (
        we_params["mast_h"],
        we_params["w1"],
        we_params["w2"],
        we_params["rad1"],
        we_params["rad2"],
    )
    return build_geometry_worked_example(
        rule_summary_sa_latex=rule_summary,
        example_prompt_sa_latex=(
            f"A vertical ${mh}\\text{{ m}}$ mast has two guy-wires of ${w1}\\text{{ m}}$ and "
            f"${w2}\\text{{ m}}$ anchored on opposite sides. Find total anchor span $d = AC$."
        ),
        solution_steps=[
            f"$AB = \\sqrt{{{w1}^2 - {mh}^2}} \\quad (\\text{{Pythagoras}})$",
            f"$BC = \\sqrt{{{w2}^2 - {mh}^2}} \\quad (\\text{{Pythagoras}})$",
            f"$d = \\sqrt{{{rad1}}} + \\sqrt{{{rad2}}}$",
        ],
        step_labels=[
            "Use Pythagoras on the left triangle to find ground leg AB",
            "Use Pythagoras on the right triangle to find ground leg BC",
            "Add both ground distances without rounding early",
        ],
        step_highlight_ids=[
            ["seg_mast", "seg_wire_left", "ang_mast_l"],
            ["seg_mast", "seg_wire_right", "ang_mast_r"],
            ["seg_ground_left", "seg_ground_right"],
        ],
        faded_step_prompt_latex="$d = \\square$",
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
        ans_d: Decimal = cand["ans_dec"]
        is_int = ans_d == ans_d.to_integral_value()
        cand_ans = format_sa_canonical(ans_d, decimals=0 if is_int else 2, strip_trailing_zeros=is_int)
        if cand_ans != active_ans:
            return cand, cand_seed
    return (
        _sample_params(
            task_id,
            sub_variant,
            base_seed + 99,
            make_rng(NODE_ID, kp_level, base_seed + 99, salt=999),
            occ=occ + 5,
        ),
        base_seed + 99,
    )


@register_node_generator(NODE_ID)
class CompositePythagorasGenerator(QuestionGenerator):
    """Atomic micro-generator for gr9_mea_009: Pythagoras in Composite 2D Figures and Measurement."""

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
        for k_name, v in params.items():
            if k_name in (
                "verts",
                "ans_dec",
                "wrong_add_dec",
                "wrong_no_halve_dec",
                "wrong_incl_internal_dec",
                "wrong_nosqrt_dec",
            ):
                continue
            seed_params_safe[k_name] = float(v) if isinstance(v, Decimal) else v

        misconceptions = sanitize_geometry_misconceptions(
            rendered["misconceptions"],
            canonical_expr_strings=rendered["target_list"],
            socratic_steps=rendered["socratic"],
            fallback_base=max(10, int(params["ans_dec"])),
            fallback_msg="Check whether you need to add or subtract squares, take the square root, and include only outer edges.",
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
