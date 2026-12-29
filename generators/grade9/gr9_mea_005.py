"""Standalone micro-generator for gr9_mea_005: Effect of Scaling 2D Dimensions on Perimeter and Area."""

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
    build_numeric_mc_options,
    build_scaled_pair_diagram,
    find_task_by_id,
    format_diagram_length,
    format_sa_canonical,
    format_sa_latex,
    pick_from_pool,
    select_cycled_slot,
    to_dec,
)

NODE_ID = "gr9_mea_005"

_RULE_SUMMARY_BY_KP: dict[int, str] = {
    1: (
        "**Uniform Scaling of All Dimensions ($\\times k$ vs $\\times k^2$):**\n"
        "1. When **all** linear dimensions are multiplied by scale factor $k$, **perimeter** scales linearly: $P_{\\text{new}} = k \\times P$.\n"
        "2. **Area** is two-dimensional, so it scales by the square of the scale factor: $A_{\\text{new}} = k^2 \\times A$."
    ),
    2: (
        "**Single-Dimension vs Both-Dimensions Scaling:**\n"
        "1. Multiplying **only one** dimension (base or height) by $k$ multiplies area by $k$ (not $k^2$). Multiplying **both** dimensions by $k$ multiplies area by $k^2$.\n"
        "2. For perimeter, scaling only the length does **not** multiply the entire perimeter by $k$: compute $P_{\\text{new}} = 2(kl + w)$."
    ),
    3: (
        "**Independent Scale Factors and Finding $k$ From Areas:**\n"
        "1. When length scales by $k_1$ and breadth scales by $k_2$, multiply the factors together: $A_{\\text{new}} = k_1 \\times k_2 \\times A$.\n"
        "2. For uniform scaling, find $k$ from the area ratio by taking the square root: $k = \\sqrt{\\dfrac{A_{\\text{new}}}{A_{\\text{old}}}}$."
    ),
    4: (
        "**Percentage Increase in Area and Scaled Budgets:**\n"
        "1. When all dimensions scale by $k > 1$, the percentage increase in area is $(k^2 - 1) \\times 100\\%$ (subtract the original $100\\%$, so doubling gives $300\\%$, not $400\\%$).\n"
        "2. Painting and tiling costs depend on **area** ($\\times k^2$), whereas fencing and border costs depend on **perimeter** ($\\times k$)."
    ),
}

_TIER_SLOTS: dict[int, list[tuple[str, str | None]]] = {
    1: [
        ("scale_all_dims_perimeter", "rectangle"),
        ("scale_all_dims_area", "triangle"),
        ("scale_all_dims_perimeter", "circle"),
        ("scale_all_dims_area", "parallelogram"),
        ("scale_all_dims_perimeter", "parallelogram"),
        ("scale_all_dims_area", "circle"),
        ("scale_all_dims_perimeter", "triangle"),
        ("scale_all_dims_area", "rectangle"),
    ],
    2: [
        ("scale_single_vs_both_area", "single_dim"),
        ("scale_single_dim_perimeter_contrast", None),
        ("scale_single_vs_both_area", "both_dims"),
        ("scale_single_dim_perimeter_contrast", None),
    ],
    3: [
        ("scale_independent_factors_area", None),
        ("scale_find_factor_from_areas", None),
    ],
    4: [
        ("scale_percentage_increase_area", None),
        ("scale_tiling_painting_budget", "area_budget"),
        ("scale_percentage_increase_area", None),
        ("scale_tiling_painting_budget", "border_budget"),
    ],
}

# KP 1a: Uniform scaling perimeter: (orig_perim, k_dec, k_phrase, unit, dim1_lbl, dim2_lbl)
# Excluded lesson worked example: P = 26, k = 3
_KP1_PERIM_POOL: tuple[tuple[int, Decimal, str, str], ...] = (
    (18, Decimal("2"), "doubled ($k = 2$)", "cm"),
    (22, Decimal("3"), "tripled ($k = 3$)", "cm"),
    (16, Decimal("4"), "multiplied by $4$ ($k = 4$)", "cm"),
    (36, Decimal("0.5"), "halved ($k = \\dfrac{1}{2}$)", "cm"),
    (24, Decimal("2"), "doubled ($k = 2$)", "m"),
    (28, Decimal("3"), "tripled ($k = 3$)", "cm"),
    (20, Decimal("4"), "multiplied by $4$ ($k = 4$)", "m"),
    (44, Decimal("0.5"), "halved ($k = \\dfrac{1}{2}$)", "cm"),
    (30, Decimal("2"), "doubled ($k = 2$)", "cm"),
    (34, Decimal("3"), "tripled ($k = 3$)", "m"),
    (14, Decimal("4"), "multiplied by $4$ ($k = 4$)", "cm"),
    (52, Decimal("0.5"), "halved ($k = \\dfrac{1}{2}$)", "m"),
    (38, Decimal("2"), "doubled ($k = 2$)", "cm"),
    (26, Decimal("4"), "multiplied by $4$ ($k = 4$)", "cm"),
    (48, Decimal("0.5"), "halved ($k = \\dfrac{1}{2}$)", "cm"),
    (32, Decimal("3"), "tripled ($k = 3$)", "m"),
)

# KP 1b: Uniform scaling area: (orig_area, k_dec, k_phrase, unit)
# Excluded lesson worked example: A = 20, k = 2
_KP1_AREA_POOL: tuple[tuple[int, Decimal, str, str], ...] = (
    (16, Decimal("2"), "doubled ($k = 2$)", "cm"),
    (12, Decimal("3"), "tripled ($k = 3$)", "cm"),
    (10, Decimal("4"), "multiplied by $4$ ($k = 4$)", "cm"),
    (48, Decimal("0.5"), "halved ($k = \\dfrac{1}{2}$)", "cm"),
    (24, Decimal("2"), "doubled ($k = 2$)", "m"),
    (18, Decimal("3"), "tripled ($k = 3$)", "cm"),
    (14, Decimal("4"), "multiplied by $4$ ($k = 4$)", "m"),
    (64, Decimal("0.5"), "halved ($k = \\dfrac{1}{2}$)", "cm"),
    (28, Decimal("2"), "doubled ($k = 2$)", "cm"),
    (15, Decimal("3"), "tripled ($k = 3$)", "m"),
    (9, Decimal("4"), "multiplied by $4$ ($k = 4$)", "cm"),
    (72, Decimal("0.5"), "halved ($k = \\dfrac{1}{2}$)", "m"),
    (32, Decimal("2"), "doubled ($k = 2$)", "cm"),
    (22, Decimal("3"), "tripled ($k = 3$)", "cm"),
    (16, Decimal("4"), "multiplied by $4$ ($k = 4$)", "cm"),
    (80, Decimal("0.5"), "halved ($k = \\dfrac{1}{2}$)", "cm"),
)

# KP 2a: Single vs both dimensions area: (shape, b, h, k, unit)
# Excluded lesson worked example: triangle b=10, h=6, k=3
_KP2_AREA_SINGLE_BOTH_POOL: tuple[tuple[str, int, int, int, str], ...] = (
    ("rectangle", 8, 5, 2, "cm"),
    ("triangle", 12, 6, 2, "cm"),
    ("parallelogram", 9, 4, 3, "cm"),
    ("rectangle", 7, 4, 3, "m"),
    ("triangle", 10, 8, 4, "cm"),
    ("parallelogram", 11, 5, 2, "cm"),
    ("rectangle", 12, 6, 3, "cm"),
    ("triangle", 14, 6, 3, "m"),
    ("parallelogram", 8, 6, 4, "cm"),
    ("rectangle", 9, 5, 4, "cm"),
    ("triangle", 8, 7, 2, "cm"),
    ("parallelogram", 10, 7, 3, "m"),
    ("rectangle", 11, 4, 2, "cm"),
    ("triangle", 16, 5, 3, "cm"),
    ("parallelogram", 12, 5, 4, "cm"),
    ("rectangle", 10, 6, 3, "m"),
)

# KP 2b: Single-dimension perimeter contrast (rectangle): (length, width, k, unit)
# Excluded lesson worked example: l=7, w=4, k=2
_KP2_PERIM_CONTRAST_POOL: tuple[tuple[int, int, int, str], ...] = (
    (8, 5, 2, "cm"),
    (9, 4, 3, "cm"),
    (6, 5, 4, "cm"),
    (10, 6, 2, "m"),
    (11, 5, 3, "cm"),
    (8, 3, 4, "cm"),
    (12, 7, 2, "cm"),
    (7, 5, 3, "m"),
    (9, 6, 4, "cm"),
    (13, 4, 2, "cm"),
    (10, 4, 3, "cm"),
    (14, 5, 2, "m"),
    (8, 6, 3, "cm"),
    (11, 3, 4, "cm"),
    (15, 6, 2, "cm"),
    (12, 5, 3, "m"),
)

# KP 3a: Independent scale factors without full side lengths: (shape, orig_area, k1, k2, unit)
# Strictly k1 != k2 and k1 * k2 != k1 + k2; excluded lesson worked example: A=24, k1=3, k2=2
_KP3_INDEP_POOL: tuple[tuple[str, int, int, int, str], ...] = (
    ("rectangle", 18, 3, 2, "cm"),
    ("parallelogram", 20, 4, 2, "cm"),
    ("triangle", 16, 3, 4, "cm"),
    ("rectangle", 25, 2, 5, "m"),
    ("parallelogram", 14, 3, 2, "cm"),
    ("triangle", 22, 4, 2, "cm"),
    ("rectangle", 30, 3, 5, "cm"),
    ("parallelogram", 28, 2, 3, "m"),
    ("triangle", 15, 4, 3, "cm"),
    ("rectangle", 32, 5, 2, "cm"),
    ("parallelogram", 26, 2, 4, "cm"),
    ("triangle", 21, 5, 3, "m"),
    ("rectangle", 19, 4, 3, "cm"),
    ("parallelogram", 35, 3, 2, "cm"),
    ("triangle", 27, 2, 5, "cm"),
    ("rectangle", 40, 4, 2, "m"),
)

# KP 3b: Find scale factor k from A_old and A_new = k^2 * A_old: (shape, orig_area, k, unit)
# Excluded lesson worked example: A=15, k=3
_KP3_FIND_K_POOL: tuple[tuple[str, int, int, str], ...] = (
    ("rectangle", 12, 2, "cm"),
    ("triangle", 14, 3, "cm"),
    ("parallelogram", 9, 4, "cm"),
    ("circle", 11, 5, "cm"),
    ("rectangle", 8, 6, "m"),
    ("triangle", 18, 2, "cm"),
    ("parallelogram", 16, 3, "cm"),
    ("circle", 10, 4, "m"),
    ("rectangle", 7, 5, "cm"),
    ("triangle", 6, 6, "cm"),
    ("parallelogram", 22, 2, "cm"),
    ("circle", 13, 3, "m"),
    ("rectangle", 15, 4, "cm"),
    ("triangle", 12, 5, "cm"),
    ("parallelogram", 10, 6, "cm"),
    ("circle", 25, 2, "m"),
)

# KP 4a: Percentage increase in area: (shape, k_dec, k_phrase, noun)
# Excluded lesson worked example: square mural k=2
_KP4_PCT_INC_POOL: tuple[tuple[str, Decimal, str, str], ...] = (
    ("rectangle", Decimal("2"), "doubled ($k = 2$)", "rectangular garden bed"),
    ("triangle", Decimal("3"), "tripled ($k = 3$)", "triangular sail"),
    ("parallelogram", Decimal("4"), "multiplied by $4$ ($k = 4$)", "parallelogram patio"),
    ("circle", Decimal("5"), "multiplied by $5$ ($k = 5$)", "circular fountain plaza"),
    ("rectangle", Decimal("1.5"), "multiplied by $1{,}5$ ($k = 1{,}5$)", "rectangular poster"),
    ("triangle", Decimal("2.5"), "multiplied by $2{,}5$ ($k = 2{,}5$)", "triangular banner"),
    ("circle", Decimal("2"), "doubled ($k = 2$)", "circular school emblem"),
    ("rectangle", Decimal("3"), "tripled ($k = 3$)", "rectangular courtyard"),
    ("parallelogram", Decimal("2"), "doubled ($k = 2$)", "parallelogram sign"),
    ("circle", Decimal("3"), "tripled ($k = 3$)", "circular lawn"),
    ("rectangle", Decimal("4"), "multiplied by $4$ ($k = 4$)", "rectangular stage"),
    ("triangle", Decimal("2"), "doubled ($k = 2$)", "triangular shade canopy"),
    ("parallelogram", Decimal("1.5"), "multiplied by $1{,}5$ ($k = 1{,}5$)", "parallelogram flowerbed"),
    ("circle", Decimal("4"), "multiplied by $4$ ($k = 4$)", "circular mosaic"),
    ("rectangle", Decimal("5"), "multiplied by $5$ ($k = 5$)", "rectangular billboard"),
    ("triangle", Decimal("4"), "multiplied by $4$ ($k = 4$)", "triangular rooftop panel"),
)

# KP 4b: Tiling/painting (area -> x k^2) & fencing/edging (perimeter -> x k) budgets:
# (shape, orig_cost, k_dec, k_phrase, context_noun)
# Excluded lesson worked example: cost=250, k=3
_KP4_AREA_BUDGET_POOL: tuple[tuple[str, int, Decimal, str, str], ...] = (
    ("rectangle", 180, Decimal("2"), "doubled ($k = 2$)", "tiling a rectangular stoep"),
    ("parallelogram", 220, Decimal("3"), "tripled ($k = 3$)", "paving a parallelogram driveway"),
    ("triangle", 150, Decimal("4"), "multiplied by $4$ ($k = 4$)", "painting a triangular gable"),
    ("rectangle", 640, Decimal("0.5"), "halved ($k = \\dfrac{1}{2}$)", "tiling a rectangular floor"),
    ("circle", 310, Decimal("2"), "doubled ($k = 2$)", "turfing a circular lawn"),
    ("rectangle", 190, Decimal("3"), "tripled ($k = 3$)", "painting a rectangular classroom wall"),
    ("parallelogram", 140, Decimal("4"), "multiplied by $4$ ($k = 4$)", "tiling a parallelogram patio"),
    ("circle", 720, Decimal("0.5"), "halved ($k = \\dfrac{1}{2}$)", "sealing a circular pool cover"),
    ("triangle", 275, Decimal("2"), "doubled ($k = 2$)", "painting a triangular stage backdrop"),
    ("rectangle", 320, Decimal("3"), "tripled ($k = 3$)", "carpeting a rectangular hall"),
    ("parallelogram", 480, Decimal("0.5"), "halved ($k = \\dfrac{1}{2}$)", "paving a parallelogram walkway"),
    ("circle", 160, Decimal("4"), "multiplied by $4$ ($k = 4$)", "painting a circular court centre"),
)

_KP4_BORDER_BUDGET_POOL: tuple[tuple[str, int, Decimal, str, str], ...] = (
    ("rectangle", 240, Decimal("2"), "doubled ($k = 2$)", "fencing around a rectangular garden"),
    ("parallelogram", 180, Decimal("3"), "tripled ($k = 3$)", "edging around a parallelogram courtyard"),
    ("triangle", 160, Decimal("4"), "multiplied by $4$ ($k = 4$)", "border tape around a triangular banner"),
    ("circle", 520, Decimal("0.5"), "halved ($k = \\dfrac{1}{2}$)", "kerb edging around a circular flowerbed"),
    ("rectangle", 310, Decimal("3"), "tripled ($k = 3$)", "skirting boards around a rectangular room"),
    ("triangle", 290, Decimal("2"), "doubled ($k = 2$)", "fencing around a triangular paddock"),
    ("parallelogram", 145, Decimal("4"), "multiplied by $4$ ($k = 4$)", "trim around a parallelogram sign"),
    ("rectangle", 680, Decimal("0.5"), "halved ($k = \\dfrac{1}{2}$)", "fencing around a rectangular plot"),
    ("circle", 215, Decimal("3"), "tripled ($k = 3$)", "railing around a circular pond"),
    ("rectangle", 360, Decimal("2"), "doubled ($k = 2$)", "guttering around a rectangular roof"),
    ("triangle", 460, Decimal("0.5"), "halved ($k = \\dfrac{1}{2}$)", "rope border around a triangular zone"),
    ("parallelogram", 270, Decimal("2"), "doubled ($k = 2$)", "brick edging around a parallelogram patio"),
)

# Validate trap non-collision guards at import time
for _p, _k, _, _ in _KP1_PERIM_POOL:
    assert _k != Decimal("1") and _k * _p != _k * _k * _p
for _a, _k, _, _ in _KP1_AREA_POOL:
    assert _k != Decimal("1") and _k * _k * _a != _k * _a
for _sh, _b, _h, _k, _ in _KP2_AREA_SINGLE_BOTH_POOL:
    assert _k > 1 and (_sh != "triangle" or (_b * _h) % 2 == 0)
for _l, _w, _k, _ in _KP2_PERIM_CONTRAST_POOL:
    assert _l > _w and _k > 1 and 2 * (_k * _l + _w) != _k * 2 * (_l + _w)
for _, _a, _k1, _k2, _ in _KP3_INDEP_POOL:
    assert _k1 != _k2 and _k1 * _k2 != _k1 + _k2
for _, _a, _k, _ in _KP3_FIND_K_POOL:
    assert _k > 1 and _k * _k != _k
for _, _k, _, _ in _KP4_PCT_INC_POOL:
    assert _k > Decimal("1") and (_k * _k - 1) != _k * _k and (_k * _k - 1) != (_k - 1)
for _, _c, _k, _, _ in _KP4_AREA_BUDGET_POOL + _KP4_BORDER_BUDGET_POOL:
    assert _k != Decimal("1") and _k * _c != _k * _k * _c


def _k_caption_str(k: Decimal) -> str:
    if k == Decimal("0.5"):
        return "Scaled (x1/2)"
    return f"Scaled (x{format_sa_canonical(k)})"


def _k_latex(k: Decimal) -> str:
    if k == Decimal("0.5"):
        return "\\dfrac{1}{2}"
    return format_sa_latex(k)


def _k_sq_latex(k: Decimal) -> str:
    if k == Decimal("0.5"):
        return "\\left(\\dfrac{1}{2}\\right)^2"
    return f"{format_sa_latex(k)}^2"


def _sample_params(
    task_id: str,
    sub_variant: str | None,
    seed: int | None,
    rng: random.Random,
    occ: int,
) -> dict[str, Any]:
    if task_id == "scale_all_dims_perimeter":
        shape = sub_variant if sub_variant in ("rectangle", "triangle", "parallelogram", "circle") else "rectangle"
        orig_p, k_dec, k_phrase, unit = pick_from_pool(_KP1_PERIM_POOL, NODE_ID, seed, rng, salt=11, occ=occ)
        ans_dec = k_dec * to_dec(orig_p)
        return {
            "shape": shape,
            "sub_variant": shape,
            "orig_perim": orig_p,
            "k": float(k_dec),
            "k_dec": k_dec,
            "k_phrase": k_phrase,
            "unit": unit,
            "ans_val": float(ans_dec),
            "ans_dec": ans_dec,
        }

    if task_id == "scale_all_dims_area":
        shape = sub_variant if sub_variant in ("rectangle", "triangle", "parallelogram", "circle") else "rectangle"
        orig_a, k_dec, k_phrase, unit = pick_from_pool(_KP1_AREA_POOL, NODE_ID, seed, rng, salt=17, occ=occ)
        ans_dec = k_dec * k_dec * to_dec(orig_a)
        return {
            "shape": shape,
            "sub_variant": shape,
            "orig_area": orig_a,
            "k": float(k_dec),
            "k_dec": k_dec,
            "k_phrase": k_phrase,
            "unit": unit,
            "ans_val": float(ans_dec),
            "ans_dec": ans_dec,
        }

    if task_id == "scale_single_vs_both_area":
        sv = sub_variant if sub_variant in ("single_dim", "both_dims") else "single_dim"
        shape, b, h, k, unit = pick_from_pool(
            _KP2_AREA_SINGLE_BOTH_POOL,
            NODE_ID,
            seed,
            rng,
            salt=23 if sv == "single_dim" else 29,
            occ=occ,
        )
        orig_area = (b * h) // 2 if shape == "triangle" else b * h
        ans = k * orig_area if sv == "single_dim" else k * k * orig_area
        return {
            "shape": shape,
            "sub_variant": sv,
            "b": b,
            "h": h,
            "k": k,
            "k_dec": to_dec(k),
            "orig_area": orig_area,
            "unit": unit,
            "ans_val": ans,
            "ans_dec": to_dec(ans),
        }

    if task_id == "scale_single_dim_perimeter_contrast":
        length, width, k, unit = pick_from_pool(_KP2_PERIM_CONTRAST_POOL, NODE_ID, seed, rng, salt=31, occ=occ)
        new_l = k * length
        ans = 2 * (new_l + width)
        return {
            "shape": "rectangle",
            "sub_variant": "single_dim_perim",
            "length": length,
            "width": width,
            "k": k,
            "k_dec": to_dec(k),
            "new_length": new_l,
            "orig_perim": 2 * (length + width),
            "unit": unit,
            "ans_val": ans,
            "ans_dec": to_dec(ans),
        }

    if task_id == "scale_independent_factors_area":
        shape, orig_area, k1, k2, unit = pick_from_pool(_KP3_INDEP_POOL, NODE_ID, seed, rng, salt=37, occ=occ)
        ans = k1 * k2 * orig_area
        return {
            "shape": shape,
            "sub_variant": shape,
            "orig_area": orig_area,
            "k1": k1,
            "k2": k2,
            "unit": unit,
            "ans_val": ans,
            "ans_dec": to_dec(ans),
        }

    if task_id == "scale_find_factor_from_areas":
        shape, orig_area, k, unit = pick_from_pool(_KP3_FIND_K_POOL, NODE_ID, seed, rng, salt=41, occ=occ)
        new_area = k * k * orig_area
        return {
            "shape": shape,
            "sub_variant": shape,
            "orig_area": orig_area,
            "new_area": new_area,
            "k": k,
            "k_dec": to_dec(k),
            "unit": unit,
            "ans_val": k,
            "ans_dec": to_dec(k),
        }

    if task_id == "scale_percentage_increase_area":
        shape, k_dec, k_phrase, noun = pick_from_pool(_KP4_PCT_INC_POOL, NODE_ID, seed, rng, salt=43, occ=occ)
        pct_inc = (k_dec * k_dec - Decimal("1")) * Decimal("100")
        return {
            "shape": shape,
            "sub_variant": shape,
            "k": float(k_dec),
            "k_dec": k_dec,
            "k_phrase": k_phrase,
            "noun": noun,
            "unit": "%",
            "pct_inc": float(pct_inc),
            "ans_dec": pct_inc,
        }

    if task_id == "scale_tiling_painting_budget":
        sv = sub_variant if sub_variant in ("area_budget", "border_budget") else "area_budget"
        pool = _KP4_AREA_BUDGET_POOL if sv == "area_budget" else _KP4_BORDER_BUDGET_POOL
        shape, orig_cost, k_dec, k_phrase, noun = pick_from_pool(
            pool, NODE_ID, seed, rng, salt=47 if sv == "area_budget" else 53, occ=occ
        )
        ans_dec = (k_dec * k_dec * to_dec(orig_cost)) if sv == "area_budget" else (k_dec * to_dec(orig_cost))
        return {
            "shape": shape,
            "sub_variant": sv,
            "orig_cost": orig_cost,
            "k": float(k_dec),
            "k_dec": k_dec,
            "k_phrase": k_phrase,
            "noun": noun,
            "unit": "Rand",
            "ans_val": float(ans_dec),
            "ans_dec": ans_dec,
        }

    raise ValueError(f"Unsupported task_id '{task_id}' in {NODE_ID}")


def _build_diagram(task_id: str, params: dict[str, Any], seed: int) -> dict[str, Any]:
    shape = params["shape"]
    unit = params["unit"]

    if task_id in ("scale_all_dims_perimeter", "scale_all_dims_area"):
        k_dec: Decimal = params["k_dec"]
        is_red = k_dec < Decimal("1")
        k_str = "1/2" if is_red else format_sa_canonical(k_dec)
        if shape == "circle":
            d1_o, d2_o = "r", None
            d1_n, d2_n = f"{k_str}r", None
        else:
            d1_o, d2_o = "b", "h"
            d1_n, d2_n = f"{k_str}b", f"{k_str}h"
        orig_cap = (
            f"P = {params['orig_perim']} {unit}"
            if task_id == "scale_all_dims_perimeter"
            else f"A = {params['orig_area']} {unit}2"
        )
        return build_scaled_pair_diagram(
            seed=seed,
            shape=shape,
            orig_dim1_label=d1_o,
            orig_dim2_label=d2_o,
            new_dim1_label=d1_n,
            new_dim2_label=d2_n,
            orig_caption=orig_cap,
            new_caption=_k_caption_str(k_dec),
            is_reduction=is_red,
            alt_text=f"Original {shape} compared with a scaled {shape} (scale factor {k_str}).",
        )

    if task_id == "scale_single_vs_both_area":
        b, h, k = params["b"], params["h"], params["k"]
        sv = params["sub_variant"]
        new_b = b * k
        new_h = h if sv == "single_dim" else h * k
        cap_new = f"Base x{k} only" if sv == "single_dim" else f"Both x{k}"
        return build_scaled_pair_diagram(
            seed=seed,
            shape=shape,
            orig_dim1_label=format_diagram_length(b, unit),
            orig_dim2_label=format_diagram_length(h, unit),
            new_dim1_label=format_diagram_length(new_b, unit),
            new_dim2_label=format_diagram_length(new_h, unit),
            orig_caption="Original",
            new_caption=cap_new,
            is_reduction=False,
            alt_text=f"Original {shape} ({b} {unit} by {h} {unit}) compared with {cap_new} ({new_b} {unit} by {new_h} {unit}).",
        )

    if task_id == "scale_single_dim_perimeter_contrast":
        length, width, k = params["length"], params["width"], params["k"]
        return build_scaled_pair_diagram(
            seed=seed,
            shape="rectangle",
            orig_dim1_label=format_diagram_length(length, unit),
            orig_dim2_label=format_diagram_length(width, unit),
            new_dim1_label=format_diagram_length(k * length, unit),
            new_dim2_label=format_diagram_length(width, unit),
            orig_caption="Original",
            new_caption=f"Length x{k} only",
            is_reduction=False,
            alt_text=f"Original rectangle ({length} {unit} by {width} {unit}) with only length multiplied by {k}.",
        )

    if task_id == "scale_independent_factors_area":
        k1, k2 = params["k1"], params["k2"]
        return build_scaled_pair_diagram(
            seed=seed,
            shape=shape,
            orig_dim1_label="b",
            orig_dim2_label="h",
            new_dim1_label=f"{k1}b",
            new_dim2_label=f"{k2}h",
            orig_caption=f"A = {params['orig_area']} {unit}2",
            new_caption=f"x{k1} and x{k2}",
            is_reduction=False,
            alt_text=f"Original {shape} with area {params['orig_area']} {unit} squared scaled by {k1} horizontally and {k2} vertically.",
        )

    if task_id == "scale_find_factor_from_areas":
        if shape == "circle":
            d1_o, d2_o, d1_n, d2_n = "r", None, "kr", None
        else:
            d1_o, d2_o, d1_n, d2_n = "b", "h", "kb", "kh"
        return build_scaled_pair_diagram(
            seed=seed,
            shape=shape,
            orig_dim1_label=d1_o,
            orig_dim2_label=d2_o,
            new_dim1_label=d1_n,
            new_dim2_label=d2_n,
            orig_caption=f"A = {params['orig_area']}",
            new_caption=f"A = {params['new_area']}",
            is_reduction=False,
            alt_text=f"Original {shape} (area {params['orig_area']}) enlarged uniformly by unknown factor k to area {params['new_area']}.",
        )

    if task_id == "scale_percentage_increase_area":
        k_dec = params["k_dec"]
        k_str = format_sa_canonical(k_dec)
        if shape == "circle":
            d1_o, d2_o, d1_n, d2_n = "r", None, f"{k_str}r", None
        else:
            d1_o, d2_o, d1_n, d2_n = "b", "h", f"{k_str}b", f"{k_str}h"
        return build_scaled_pair_diagram(
            seed=seed,
            shape=shape,
            orig_dim1_label=d1_o,
            orig_dim2_label=d2_o,
            new_dim1_label=d1_n,
            new_dim2_label=d2_n,
            orig_caption="Original (100%)",
            new_caption=_k_caption_str(k_dec),
            is_reduction=False,
            alt_text=f"Original {shape} enlarged uniformly by scale factor {k_str}.",
        )

    # scale_tiling_painting_budget
    k_dec = params["k_dec"]
    is_red = k_dec < Decimal("1")
    k_str = "1/2" if is_red else format_sa_canonical(k_dec)
    if shape == "circle":
        d1_o, d2_o, d1_n, d2_n = "r", None, f"{k_str}r", None
    else:
        d1_o, d2_o, d1_n, d2_n = "b", "h", f"{k_str}b", f"{k_str}h"
    return build_scaled_pair_diagram(
        seed=seed,
        shape=shape,
        orig_dim1_label=d1_o,
        orig_dim2_label=d2_o,
        new_dim1_label=d1_n,
        new_dim2_label=d2_n,
        orig_caption=f"R{params['orig_cost']}",
        new_caption=_k_caption_str(k_dec),
        is_reduction=is_red,
        alt_text=f"Original {shape} costing R{params['orig_cost']} scaled uniformly by {k_str}.",
    )


def _render_problem(
    task_id: str,
    params: dict[str, Any],
    rng: random.Random,
    *,
    seed: int,
) -> dict[str, Any]:
    diagram = _build_diagram(task_id, params, seed)
    shape = params["shape"]
    unit = params["unit"]
    ans_dec: Decimal = params["ans_dec"]
    canon = format_sa_canonical(ans_dec, decimals=2, strip_trailing_zeros=True)

    if task_id == "scale_all_dims_perimeter":
        orig_p = params["orig_perim"]
        k_dec: Decimal = params["k_dec"]
        k_phrase = params["k_phrase"]
        if shape == "circle":
            measure_name = "circumference"
            sym = "C"
            prompt = (
                f"A circle has circumference $C = {orig_p}\\text{{ {unit}}}$. "
                f"Its radius is {k_phrase}. Calculate the new circumference "
                f"(in $\\text{{{unit}}}$). Enter the numeric value only."
            )
        else:
            measure_name = "perimeter"
            sym = "P"
            prompt = (
                f"A {shape} has perimeter $P = {orig_p}\\text{{ {unit}}}$. "
                f"All its dimensions are {k_phrase}. Calculate the new perimeter "
                f"(in $\\text{{{unit}}}$). Enter the numeric value only."
            )
        steps = [
            f"${sym}_{{\\text{{new}}}} = k \\times {sym}$",
            f"${sym}_{{\\text{{new}}}} = {_k_latex(k_dec)} \\times {orig_p}$",
            f"${sym}_{{\\text{{new}}}} = {format_sa_latex(ans_dec)}\\text{{ {unit}}}$",
        ]
        mc_options, correct_opt = build_numeric_mc_options(
            ans_dec,
            [k_dec * k_dec * orig_p, to_dec(orig_p) + k_dec, to_dec(orig_p)],
            rng,
            unit_latex=unit,
        )
        misconceptions = {
            format_sa_canonical(k_dec * k_dec * orig_p): f"{measure_name.capitalize()} is 1D, so multiply by $k$, not $k^2$.",
        }
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex=f"Remember that {measure_name} is a 1D linear length: does it scale by $k$ or $k^2$?",
                expected_sub_answer_exprs=[canon],
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex=f"Multiply ${orig_p}$ by ${_k_latex(k_dec)}$.",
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

    if task_id == "scale_all_dims_area":
        orig_a = params["orig_area"]
        k_dec = params["k_dec"]
        k_phrase = params["k_phrase"]
        dim_desc = "Its radius is" if shape == "circle" else "All its dimensions are"
        prompt = (
            f"A {shape} has area $A = {orig_a}\\text{{ {unit}}}^2$. {dim_desc} {k_phrase}. "
            f"Calculate the new area (in $\\text{{{unit}}}^2$). Enter the numeric value only."
        )
        k_sq_val = k_dec * k_dec
        steps = [
            "$A_{\\text{new}} = k^2 \\times A$",
            f"$A_{{\\text{{new}}}} = {_k_sq_latex(k_dec)} \\times {orig_a}$",
            f"$A_{{\\text{{new}}}} = {format_sa_latex(k_sq_val)} \\times {orig_a}$",
            f"$A_{{\\text{{new}}}} = {format_sa_latex(ans_dec)}\\text{{ {unit}}}^2$",
        ]
        mc_options, correct_opt = build_numeric_mc_options(
            ans_dec,
            [k_dec * orig_a, to_dec(orig_a) + k_dec * k_dec, k_dec * k_dec * k_dec * orig_a],
            rng,
            unit_latex=f"\\text{{ {unit}}}^2",
        )
        misconceptions = {
            format_sa_canonical(k_dec * orig_a): "Area is 2D, so scaling all linear dimensions by $k$ multiplies area by $k^2$, not $k$.",
        }
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex="Area is two-dimensional: square the scale factor $k$ first to find the area factor $k^2$.",
                expected_sub_answer_exprs=[canon],
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex=f"Multiply original area ${orig_a}$ by $k^2 = {format_sa_latex(k_sq_val)}$.",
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

    if task_id == "scale_single_vs_both_area":
        b, h, k, orig_a = params["b"], params["h"], params["k"], params["orig_area"]
        sv = params["sub_variant"]
        dim1_word = "length" if shape == "rectangle" else "base"
        dim2_word = "breadth" if shape == "rectangle" else "perpendicular height"
        if sv == "single_dim":
            prompt = (
                f"A {shape} has {dim1_word} ${b}\\text{{ {unit}}}$ and {dim2_word} "
                f"${h}\\text{{ {unit}}}$. Only the {dim1_word} is multiplied by ${k}$, "
                f"while the {dim2_word} stays ${h}\\text{{ {unit}}}$. Calculate the new area "
                f"(in $\\text{{{unit}}}^2$). Enter the numeric value only."
            )
            area_line = (
                f"$A = \\dfrac{{1}}{{2}} \\times {b} \\times {h}$"
                if shape == "triangle"
                else f"$A = {b} \\times {h}$"
            )
            steps = [
                area_line,
                f"$A = {orig_a}\\text{{ {unit}}}^2$",
                f"$A_{{\\text{{new}}}} = {k} \\times {orig_a}$",
                f"$A_{{\\text{{new}}}} = {format_sa_latex(ans_dec)}\\text{{ {unit}}}^2$",
            ]
            wrong_alt = k * k * orig_a
            misconceptions = {
                format_sa_canonical(wrong_alt): "Only one dimension changed, so area scales by $k$, not $k^2$.",
            }
            socratic = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"First find the original area ($A = {orig_a}\\text{{ {unit}}}^2$). How many dimensions changed?",
                    expected_sub_answer_exprs=[canon],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=f"Since only one dimension is multiplied by ${k}$, calculate ${k} \\times {orig_a}$.",
                    expected_sub_answer_exprs=[canon],
                ),
            ]
        else:
            prompt = (
                f"A {shape} has {dim1_word} ${b}\\text{{ {unit}}}$ and {dim2_word} "
                f"${h}\\text{{ {unit}}}$. Both the {dim1_word} and {dim2_word} are multiplied by "
                f"${k}$. Calculate the new area (in $\\text{{{unit}}}^2$). Enter the numeric value only."
            )
            area_line = (
                f"$A = \\dfrac{{1}}{{2}} \\times {b} \\times {h}$"
                if shape == "triangle"
                else f"$A = {b} \\times {h}$"
            )
            steps = [
                area_line,
                f"$A = {orig_a}\\text{{ {unit}}}^2$",
                f"$A_{{\\text{{new}}}} = {k}^2 \\times {orig_a}$",
                f"$A_{{\\text{{new}}}} = {k * k} \\times {orig_a}$",
                f"$A_{{\\text{{new}}}} = {format_sa_latex(ans_dec)}\\text{{ {unit}}}^2$",
            ]
            wrong_alt = k * orig_a
            misconceptions = {
                format_sa_canonical(wrong_alt): "Both dimensions were multiplied by $k$, so area scales by $k^2$, not $k$.",
            }
            socratic = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"Find original area ($A = {orig_a}\\text{{ {unit}}}^2$). Because BOTH dimensions scale by ${k}$, square ${k}$.",
                    expected_sub_answer_exprs=[canon],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=f"Multiply original area ${orig_a}$ by ${k}^2 = {k * k}$.",
                    expected_sub_answer_exprs=[canon],
                ),
            ]
        mc_options, correct_opt = build_numeric_mc_options(
            ans_dec,
            [wrong_alt, orig_a, orig_a + k],
            rng,
            unit_latex=f"\\text{{ {unit}}}^2",
        )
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

    if task_id == "scale_single_dim_perimeter_contrast":
        length, width, k, new_l = params["length"], params["width"], params["k"], params["new_length"]
        orig_p = params["orig_perim"]
        prompt = (
            f"A rectangle has length $l = {length}\\text{{ {unit}}}$ and breadth "
            f"$w = {width}\\text{{ {unit}}}$. Only the length is multiplied by ${k}$, "
            f"while the breadth stays ${width}\\text{{ {unit}}}$. Calculate the new perimeter "
            f"(in $\\text{{{unit}}}$). Enter the numeric value only."
        )
        steps = [
            f"$l_{{\\text{{new}}}} = {k} \\times {length}$",
            f"$l_{{\\text{{new}}}} = {new_l}\\text{{ {unit}}}$",
            f"$P_{{\\text{{new}}}} = 2({new_l} + {width})$",
            f"$P_{{\\text{{new}}}} = 2 \\times {new_l + width}$",
            f"$P_{{\\text{{new}}}} = {format_sa_latex(ans_dec)}\\text{{ {unit}}}$",
        ]
        mc_options, correct_opt = build_numeric_mc_options(
            ans_dec,
            [k * orig_p, new_l + width, new_l * width],
            rng,
            unit_latex=unit,
        )
        misconceptions = {
            format_sa_canonical(k * orig_p): "Only the length changed — do not multiply the entire original perimeter by $k$.",
        }
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex=f"Compute the new length first ($l_{{\\text{{new}}}} = {k} \\times {length}$), while keeping breadth ${width}$ unchanged.",
                expected_sub_answer_exprs=[canon],
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex=f"Substitute into $P_{{\\text{{new}}}} = 2({new_l} + {width})$.",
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

    if task_id == "scale_independent_factors_area":
        orig_a, k1, k2 = params["orig_area"], params["k1"], params["k2"]
        d1 = "length" if shape == "rectangle" else "base"
        d2 = "breadth" if shape == "rectangle" else "perpendicular height"
        prompt = (
            f"A {shape} has area $A = {orig_a}\\text{{ {unit}}}^2$. Its {d1} is multiplied "
            f"by ${k1}$ and its {d2} is multiplied by ${k2}$. Calculate the new area "
            f"(in $\\text{{{unit}}}^2$). Enter the numeric value only."
        )
        steps = [
            "$A_{\\text{new}} = k_1 \\times k_2 \\times A$",
            f"$A_{{\\text{{new}}}} = {k1} \\times {k2} \\times {orig_a}$",
            f"$A_{{\\text{{new}}}} = {k1 * k2} \\times {orig_a}$",
            f"$A_{{\\text{{new}}}} = {format_sa_latex(ans_dec)}\\text{{ {unit}}}^2$",
        ]
        mc_options, correct_opt = build_numeric_mc_options(
            ans_dec,
            [(k1 + k2) * orig_a, k1 * orig_a, k2 * orig_a],
            rng,
            unit_latex=f"\\text{{ {unit}}}^2",
        )
        misconceptions = {
            format_sa_canonical((k1 + k2) * orig_a): "Multiply the two scale factors ($k_1 \\times k_2$); do not add them.",
        }
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex=f"Find the combined area factor by multiplying the two factors: ${k1} \\times {k2}$.",
                expected_sub_answer_exprs=[canon],
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex=f"Multiply original area ${orig_a}$ by ${k1 * k2}$.",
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

    if task_id == "scale_find_factor_from_areas":
        orig_a, new_a, k = params["orig_area"], params["new_area"], params["k"]
        prompt = (
            f"All dimensions of a {shape} are enlarged by a uniform linear scale factor $k$. "
            f"Its area increases from ${orig_a}\\text{{ {unit}}}^2$ to "
            f"${format_sa_latex(new_a)}\\text{{ {unit}}}^2$. Calculate the linear scale factor $k$. "
            f"Enter the numeric value only."
        )
        steps = [
            "$k^2 = \\dfrac{A_{\\text{new}}}{A_{\\text{old}}}$",
            f"$k^2 = \\dfrac{{{format_sa_latex(new_a)}}}{{{orig_a}}}$",
            f"$k^2 = {k * k}$",
            f"$k = {k}$",
        ]
        mc_options, correct_opt = build_numeric_mc_options(
            ans_dec,
            [k * k, new_a - orig_a, k + 2],
            rng,
            decimals=0,
        )
        misconceptions = {
            format_sa_canonical(k * k): f"${k * k}$ is $k^2$ (the area ratio). Take the square root to get linear scale factor $k$.",
        }
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex=f"Divide the new area by the original area to find $k^2 = \\dfrac{{{format_sa_latex(new_a)}}}{{{orig_a}}}$.",
                expected_sub_answer_exprs=[canon],
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex=f"Take the positive square root of ${k * k}$ to find $k$.",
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

    if task_id == "scale_percentage_increase_area":
        k_dec = params["k_dec"]
        k_phrase = params["k_phrase"]
        noun = params["noun"]
        k_sq = k_dec * k_dec
        diff_factor = k_sq - Decimal("1")
        prompt = (
            f"All linear dimensions of a {noun} are {k_phrase}. "
            f"Calculate the percentage increase in area (in $\\%$). "
            f"Enter the numeric value only (without the $\\%$ sign)."
        )
        steps = [
            "$\\text{Area factor} = k^2$",
            f"$\\text{{Area factor}} = {format_sa_latex(k_sq)}$",
            f"$\\text{{Increase}} = ({format_sa_latex(k_sq)} - 1) \\times 100\\%$",
            f"$\\text{{Increase}} = {format_sa_latex(diff_factor)} \\times 100\\%$",
            f"$\\text{{Increase}} = {format_sa_latex(ans_dec)}\\%$",
        ]
        mc_options, correct_opt = build_numeric_mc_options(
            ans_dec,
            [k_sq * Decimal("100"), (k_dec - Decimal("1")) * Decimal("100"), k_dec * Decimal("100")],
            rng,
            unit_latex="\\%",
            decimals=0,
        )
        misconceptions = {
            format_sa_canonical(k_sq * Decimal("100")): "Subtract the original $100\\%$ from $k^2 \\times 100\\%$ to get the percentage increase.",
            format_sa_canonical((k_dec - Decimal("1")) * Decimal("100")): "Area scales by $k^2$, not $k$, before subtracting $1$ and multiplying by $100\\%$.",
        }
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex=f"First find the area scale factor $k^2 = {format_sa_latex(k_sq)}$ (that is ${format_sa_latex(k_sq * Decimal('100'))}\\%$ of the original area).",
                expected_sub_answer_exprs=[canon],
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex=f"Subtract the original $100\\%$ from ${format_sa_latex(k_sq * Decimal('100'))}\\%$ to find the percentage increase.",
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

    # scale_tiling_painting_budget
    sv = params["sub_variant"]
    orig_cost = params["orig_cost"]
    k_dec = params["k_dec"]
    k_phrase = params["k_phrase"]
    noun = params["noun"]
    if sv == "area_budget":
        k_sq = k_dec * k_dec
        prompt = (
            f"The cost of {noun} is $\\text{{R}}{orig_cost}$. A similar project has all "
            f"linear dimensions {k_phrase} at the same rate per $\\text{{m}}^2$. "
            f"Calculate the new cost (in Rand). Enter the numeric value only."
        )
        steps = [
            "$\\text{Cost}_{\\text{new}} = k^2 \\times \\text{Cost}_{\\text{old}}$",
            f"$\\text{{Cost}}_{{\\text{{new}}}} = {_k_sq_latex(k_dec)} \\times {orig_cost}$",
            f"$\\text{{Cost}}_{{\\text{{new}}}} = {format_sa_latex(k_sq)} \\times {orig_cost}$",
            f"$\\text{{Cost}}_{{\\text{{new}}}} = \\text{{R}}{format_sa_latex(ans_dec)}$",
        ]
        wrong_alt = k_dec * to_dec(orig_cost)
        misconceptions = {
            format_sa_canonical(wrong_alt): "Surface coverage depends on area, so multiply the cost by $k^2$, not $k$.",
        }
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex="Does this cost depend on 2D area ($\\times k^2$) or 1D perimeter ($\\times k$)?",
                expected_sub_answer_exprs=[canon],
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex=f"Multiply $\\text{{R}}{orig_cost}$ by $k^2 = {format_sa_latex(k_sq)}$.",
                expected_sub_answer_exprs=[canon],
            ),
        ]
    else:
        prompt = (
            f"The cost of {noun} is $\\text{{R}}{orig_cost}$. A similar project has all "
            f"linear dimensions {k_phrase} at the same rate per metre of border. "
            f"Calculate the new cost (in Rand). Enter the numeric value only."
        )
        steps = [
            "$\\text{Cost}_{\\text{new}} = k \\times \\text{Cost}_{\\text{old}}$",
            f"$\\text{{Cost}}_{{\\text{{new}}}} = {_k_latex(k_dec)} \\times {orig_cost}$",
            f"$\\text{{Cost}}_{{\\text{{new}}}} = \\text{{R}}{format_sa_latex(ans_dec)}$",
        ]
        wrong_alt = k_dec * k_dec * to_dec(orig_cost)
        misconceptions = {
            format_sa_canonical(wrong_alt): "Border and fencing length is 1D perimeter, so multiply the cost by $k$, not $k^2$.",
        }
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex="Border cost is measured along the outer perimeter (1D), so multiply by $k$, not $k^2$.",
                expected_sub_answer_exprs=[canon],
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex=f"Multiply $\\text{{R}}{orig_cost}$ by ${_k_latex(k_dec)}$.",
                expected_sub_answer_exprs=[canon],
            ),
        ]
    mc_options, correct_opt = build_numeric_mc_options(
        ans_dec,
        [wrong_alt, to_dec(orig_cost), to_dec(orig_cost) + Decimal("100")],
        rng,
        currency_prefix=True,
        decimals=0,
    )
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
    shape = we_params["shape"]
    unit = we_params["unit"]
    ans_dec: Decimal = we_params["ans_dec"]
    canon = format_sa_canonical(ans_dec, decimals=2, strip_trailing_zeros=True)
    rule_summary = _RULE_SUMMARY_BY_KP[kp_level]

    if task_id == "scale_all_dims_perimeter":
        orig_p = we_params["orig_perim"]
        k_dec: Decimal = we_params["k_dec"]
        sym = "C" if shape == "circle" else "P"
        return build_geometry_worked_example(
            rule_summary_sa_latex=rule_summary,
            example_prompt_sa_latex=(
                f"A {shape} has {'circumference' if shape == 'circle' else 'perimeter'} "
                f"${sym} = {orig_p}\\text{{ {unit}}}$. All dimensions are {we_params['k_phrase']}. "
                f"Calculate the new {'circumference' if shape == 'circle' else 'perimeter'} (in $\\text{{{unit}}}$)."
            ),
            solution_steps=[
                f"${sym}_{{\\text{{new}}}} = k \\times {sym}$",
                f"${sym}_{{\\text{{new}}}} = {_k_latex(k_dec)} \\times {orig_p}$",
            ],
            step_labels=[
                "Perimeter scales linearly by scale factor k",
                "Substitute scale factor k and original perimeter",
            ],
            step_highlight_ids=[["seg_arrow"], ["seg_arrow"]],
            faded_step_prompt_latex=f"${sym}_{{\\text{{new}}}} = \\square$",
            faded_step_canonical_answer=canon,
            notebook_title=spec_title,
            diagram_spec=diagram,
        )

    if task_id == "scale_all_dims_area":
        orig_a = we_params["orig_area"]
        k_dec = we_params["k_dec"]
        k_sq = k_dec * k_dec
        return build_geometry_worked_example(
            rule_summary_sa_latex=rule_summary,
            example_prompt_sa_latex=(
                f"A {shape} has area $A = {orig_a}\\text{{ {unit}}}^2$. All dimensions are "
                f"{we_params['k_phrase']}. Calculate the new area $A_{{\\text{{new}}}}$ (in $\\text{{{unit}}}^2$)."
            ),
            solution_steps=[
                "$A_{\\text{new}} = k^2 \\times A$",
                f"$A_{{\\text{{new}}}} = {_k_sq_latex(k_dec)} \\times {orig_a}$",
                f"$A_{{\\text{{new}}}} = {format_sa_latex(k_sq)} \\times {orig_a}$",
            ],
            step_labels=[
                "Area scales by the square of the linear scale factor",
                "Substitute scale factor k and original area",
                "Evaluate k squared before multiplying",
            ],
            step_highlight_ids=[["seg_arrow"], ["seg_arrow"], ["seg_arrow"]],
            faded_step_prompt_latex="$A_{\\text{new}} = \\square$",
            faded_step_canonical_answer=canon,
            notebook_title=spec_title,
            diagram_spec=diagram,
        )

    if task_id == "scale_single_vs_both_area":
        b, h, k, orig_a = we_params["b"], we_params["h"], we_params["k"], we_params["orig_area"]
        sv = we_params["sub_variant"]
        if sv == "single_dim":
            return build_geometry_worked_example(
                rule_summary_sa_latex=rule_summary,
                example_prompt_sa_latex=(
                    f"A {shape} has base ${b}\\text{{ {unit}}}$ and height ${h}\\text{{ {unit}}}$. "
                    f"Only the base is multiplied by ${k}$. Calculate the new area (in $\\text{{{unit}}}^2$)."
                ),
                solution_steps=[
                    f"$A = {orig_a}\\text{{ {unit}}}^2$",
                    f"$A_{{\\text{{new}}}} = {k} \\times {orig_a}$",
                ],
                step_labels=[
                    "Find the original area of the figure",
                    "Only one dimension scaled, so multiply area by k (not k squared)",
                ],
                step_highlight_ids=[["seg_arrow"], ["seg_arrow"]],
                faded_step_prompt_latex="$A_{\\text{new}} = \\square$",
                faded_step_canonical_answer=canon,
                notebook_title=spec_title,
                diagram_spec=diagram,
            )
        return build_geometry_worked_example(
            rule_summary_sa_latex=rule_summary,
            example_prompt_sa_latex=(
                f"A {shape} has base ${b}\\text{{ {unit}}}$ and height ${h}\\text{{ {unit}}}$. "
                f"Both base and height are multiplied by ${k}$. Calculate the new area (in $\\text{{{unit}}}^2$)."
            ),
            solution_steps=[
                f"$A = {orig_a}\\text{{ {unit}}}^2$",
                f"$A_{{\\text{{new}}}} = {k}^2 \\times {orig_a}$",
                f"$A_{{\\text{{new}}}} = {k * k} \\times {orig_a}$",
            ],
            step_labels=[
                "Find the original area of the figure",
                "Both dimensions scaled by k, so area scales by k squared",
                "Square k before multiplying by original area",
            ],
            step_highlight_ids=[["seg_arrow"], ["seg_arrow"], ["seg_arrow"]],
            faded_step_prompt_latex="$A_{\\text{new}} = \\square$",
            faded_step_canonical_answer=canon,
            notebook_title=spec_title,
            diagram_spec=diagram,
        )

    if task_id == "scale_single_dim_perimeter_contrast":
        length, width, k, new_l = we_params["length"], we_params["width"], we_params["k"], we_params["new_length"]
        return build_geometry_worked_example(
            rule_summary_sa_latex=rule_summary,
            example_prompt_sa_latex=(
                f"A rectangle has length ${length}\\text{{ {unit}}}$ and breadth ${width}\\text{{ {unit}}}$. "
                f"Only the length is multiplied by ${k}$. Calculate the new perimeter (in $\\text{{{unit}}}$)."
            ),
            solution_steps=[
                f"$l_{{\\text{{new}}}} = {k} \\times {length}$",
                f"$l_{{\\text{{new}}}} = {new_l}\\text{{ {unit}}}$",
                f"$P_{{\\text{{new}}}} = 2({new_l} + {width})$",
            ],
            step_labels=[
                "Multiply only the length by scale factor k",
                "Evaluate the new length (breadth stays unchanged)",
                "Substitute into the rectangle perimeter formula",
            ],
            step_highlight_ids=[["seg_new_len"], ["seg_new_len"], ["seg_new_len", "seg_new_wid"]],
            faded_step_prompt_latex="$P_{\\text{new}} = \\square$",
            faded_step_canonical_answer=canon,
            notebook_title=spec_title,
            diagram_spec=diagram,
        )

    if task_id == "scale_independent_factors_area":
        orig_a, k1, k2 = we_params["orig_area"], we_params["k1"], we_params["k2"]
        return build_geometry_worked_example(
            rule_summary_sa_latex=rule_summary,
            example_prompt_sa_latex=(
                f"A {shape} has area ${orig_a}\\text{{ {unit}}}^2$. One dimension is multiplied "
                f"by ${k1}$ and the perpendicular dimension by ${k2}$. Calculate the new area."
            ),
            solution_steps=[
                "$A_{\\text{new}} = k_1 \\times k_2 \\times A$",
                f"$A_{{\\text{{new}}}} = {k1} \\times {k2} \\times {orig_a}$",
                f"$A_{{\\text{{new}}}} = {k1 * k2} \\times {orig_a}$",
            ],
            step_labels=[
                "Multiply the two independent scale factors together",
                "Substitute k1, k2, and original area",
                "Evaluate the combined area scale factor first",
            ],
            step_highlight_ids=[["seg_arrow"], ["seg_arrow"], ["seg_arrow"]],
            faded_step_prompt_latex="$A_{\\text{new}} = \\square$",
            faded_step_canonical_answer=canon,
            notebook_title=spec_title,
            diagram_spec=diagram,
        )

    if task_id == "scale_find_factor_from_areas":
        orig_a, new_a, k = we_params["orig_area"], we_params["new_area"], we_params["k"]
        return build_geometry_worked_example(
            rule_summary_sa_latex=rule_summary,
            example_prompt_sa_latex=(
                f"All dimensions of a {shape} scale uniformly by $k$. Its area increases from "
                f"${orig_a}\\text{{ {unit}}}^2$ to ${format_sa_latex(new_a)}\\text{{ {unit}}}^2$. Find $k$."
            ),
            solution_steps=[
                "$k^2 = \\dfrac{A_{\\text{new}}}{A_{\\text{old}}}$",
                f"$k^2 = \\dfrac{{{format_sa_latex(new_a)}}}{{{orig_a}}}$",
                f"$k^2 = {k * k}$",
            ],
            step_labels=[
                "Area ratio equals the square of the linear scale factor",
                "Divide new area by original area",
                "Take the positive square root to solve for k",
            ],
            step_highlight_ids=[["seg_arrow"], ["seg_arrow"], ["seg_arrow"]],
            faded_step_prompt_latex="$k = \\square$",
            faded_step_canonical_answer=canon,
            notebook_title=spec_title,
            diagram_spec=diagram,
        )

    if task_id == "scale_percentage_increase_area":
        k_dec = we_params["k_dec"]
        k_sq = k_dec * k_dec
        diff_f = k_sq - Decimal("1")
        return build_geometry_worked_example(
            rule_summary_sa_latex=rule_summary,
            example_prompt_sa_latex=(
                f"All dimensions of a {we_params['noun']} are {we_params['k_phrase']}. "
                f"Calculate the percentage increase in area."
            ),
            solution_steps=[
                f"$\\text{{Area factor}} = {format_sa_latex(k_sq)}$",
                f"$\\text{{Increase}} = ({format_sa_latex(k_sq)} - 1) \\times 100\\%$",
                f"$\\text{{Increase}} = {format_sa_latex(diff_f)} \\times 100\\%$",
            ],
            step_labels=[
                "Square scale factor k to get the area multiplier",
                "Subtract original factor 1 (100%) to get the increase",
                "Multiply the increase factor by 100%",
            ],
            step_highlight_ids=[["seg_arrow"], ["seg_arrow"], ["seg_arrow"]],
            faded_step_prompt_latex="$\\text{Increase} = \\square$",
            faded_step_canonical_answer=canon,
            notebook_title=spec_title,
            diagram_spec=diagram,
        )

    # scale_tiling_painting_budget
    sv = we_params["sub_variant"]
    orig_cost = we_params["orig_cost"]
    k_dec = we_params["k_dec"]
    if sv == "area_budget":
        k_sq = k_dec * k_dec
        return build_geometry_worked_example(
            rule_summary_sa_latex=rule_summary,
            example_prompt_sa_latex=(
                f"The cost of {we_params['noun']} is $\\text{{R}}{orig_cost}$. All dimensions are "
                f"{we_params['k_phrase']}. Calculate the new cost (in Rand)."
            ),
            solution_steps=[
                "$\\text{Cost}_{\\text{new}} = k^2 \\times \\text{Cost}_{\\text{old}}$",
                f"$\\text{{Cost}}_{{\\text{{new}}}} = {format_sa_latex(k_sq)} \\times {orig_cost}$",
            ],
            step_labels=[
                "Area-based cost scales by k squared",
                "Multiply original cost by k squared",
            ],
            step_highlight_ids=[["seg_arrow"], ["seg_arrow"]],
            faded_step_prompt_latex="$\\text{Cost}_{\\text{new}} = \\square$",
            faded_step_canonical_answer=canon,
            notebook_title=spec_title,
            diagram_spec=diagram,
        )
    return build_geometry_worked_example(
        rule_summary_sa_latex=rule_summary,
        example_prompt_sa_latex=(
            f"The cost of {we_params['noun']} is $\\text{{R}}{orig_cost}$. All dimensions are "
            f"{we_params['k_phrase']}. Calculate the new border cost (in Rand)."
        ),
        solution_steps=[
            "$\\text{Cost}_{\\text{new}} = k \\times \\text{Cost}_{\\text{old}}$",
            f"$\\text{{Cost}}_{{\\text{{new}}}} = {_k_latex(k_dec)} \\times {orig_cost}$",
        ],
        step_labels=[
            "Perimeter-based border cost scales linearly by k",
            "Multiply original cost by k",
        ],
        step_highlight_ids=[["seg_arrow"], ["seg_arrow"]],
        faded_step_prompt_latex="$\\text{Cost}_{\\text{new}} = \\square$",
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
class Scaling2DDimensionsGenerator(QuestionGenerator):
    """Atomic micro-generator for gr9_mea_005: Effect of Scaling 2D Dimensions on Perimeter and Area."""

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
            if k_name in ("ans_dec", "k_dec"):
                continue
            seed_params_safe[k_name] = float(v) if isinstance(v, Decimal) else v

        misconceptions = sanitize_geometry_misconceptions(
            rendered["misconceptions"],
            canonical_expr_strings=rendered["target_list"],
            socratic_steps=rendered["socratic"],
            fallback_base=max(10, int(params["ans_dec"])),
            fallback_msg="Check whether the question asks for 1D perimeter (x k) or 2D area (x k squared), and how many dimensions changed.",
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
