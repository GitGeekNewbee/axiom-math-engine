"""Standalone micro-generator for gr9_mea_007: Volume and Capacity of a Right Cylinder."""

from __future__ import annotations

import math
import random
from decimal import ROUND_HALF_UP, Decimal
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
    convert_length,
    find_task_by_id,
    format_sa_canonical,
    format_sa_latex,
    pick_from_pool,
    select_cycled_slot,
    to_dec,
    unit_conversion_step_latex,
)
from generators.grade9._solids import build_cylinder_diagram, format_sa_dim

NODE_ID = "gr9_mea_007"
_PI_DEC = Decimal(str(math.pi))
_THOUSAND = Decimal("1000")

_RULE_SUMMARY_BY_KP: dict[int, str] = {
    1: (
        "**Volume of a Right Cylinder ($V = \\pi r^2 h$):**\n"
        "1. Volume equals circular base area ($\\pi r^2$) multiplied by perpendicular height ($h$).\n"
        "2. Always **square the radius** ($r^2$), use your calculator's $\\pi$ key, and round only the final answer to $2$ decimal places."
    ),
    2: (
        "**Diameter Inputs and Mixed Length Units:**\n"
        "1. When given **diameter** $d$, always halve it first ($r = d \\div 2$) before squaring.\n"
        "2. Convert mixed units ($10\\text{ mm} = 1\\text{ cm}$; $100\\text{ cm} = 1\\text{ m}$) to matching units before substituting into $V = \\pi r^2 h$."
    ),
    3: (
        "**Liquid Capacity Conversions (SA CAPS Standards):**\n"
        "1. $1\\text{ cm}^3 = 1\\text{ ml}$ and $1\\ 000\\text{ cm}^3 = 1\\text{ litre}$ (divide $\\text{cm}^3$ by $1\\ 000$ to get litres).\n"
        "2. $1\\text{ m}^3 = 1\\ 000\\text{ litres}$ (multiply $\\text{m}^3$ by $1\\ 000$ to get litres). Keep full precision before rounding."
    ),
    4: (
        "**Reverse-Solving Height or Radius and Partial-Fill Tanks:**\n"
        "1. Isolate height via $h = \\dfrac{V}{\\pi r^2}$ or radius via $r = \\sqrt{\\dfrac{V}{\\pi h}}$ using brackets around the denominator.\n"
        "2. For a partially filled tank, use the water depth $h_{\\text{water}}$ (or multiply full capacity by the filled fraction) and convert to litres."
    ),
}

_TIER_SLOTS: dict[int, list[tuple[str, str | None]]] = {
    1: [
        ("cyl_vol_from_radius", None),
        ("cyl_vol_from_radius_context", None),
    ],
    2: [
        ("cyl_vol_from_diameter", None),
        ("cyl_vol_mixed_units", "radius"),
        ("cyl_vol_from_diameter", None),
        ("cyl_vol_mixed_units", "diameter"),
    ],
    3: [
        ("cyl_capacity_cm3_to_ml_or_litres", "to_ml"),
        ("cyl_capacity_m3_to_litres", "radius"),
        ("cyl_capacity_cm3_to_ml_or_litres", "to_litres"),
        ("cyl_capacity_m3_to_litres", "diameter"),
    ],
    4: [
        ("cyl_vol_reverse_height_or_radius", "reverse_height_r"),
        ("cyl_vol_partial_fill_tank", "fraction"),
        ("cyl_vol_reverse_height_or_radius", "reverse_radius"),
        ("cyl_vol_partial_fill_tank", "water_depth"),
        ("cyl_vol_reverse_height_or_radius", "reverse_height_d"),
        ("cyl_vol_partial_fill_tank", "fraction"),
    ],
}


def _round2(val: Decimal) -> Decimal:
    return val.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


# ---------------------------------------------------------------------------
# Strict Anti-Spoiler Disjointness vs blueprints/gr9_mea_007/lesson.md
# lesson.md Worked Examples & Watch Out reserve:
#   r in {4, 5, 6, 7, 9}, d in {8, 10, 12, 14, 18}, h in {11, 13, 15, 17, 19}
# ---------------------------------------------------------------------------

_LESSON_FORBIDDEN_R: frozenset[Decimal] = frozenset(
    {Decimal("4"), Decimal("5"), Decimal("6"), Decimal("7"), Decimal("9")}
)
_LESSON_FORBIDDEN_D: frozenset[Decimal] = frozenset(
    {Decimal("8"), Decimal("10"), Decimal("12"), Decimal("14"), Decimal("18")}
)
_LESSON_FORBIDDEN_H: frozenset[Decimal] = frozenset(
    {Decimal("11"), Decimal("13"), Decimal("15"), Decimal("17"), Decimal("19")}
)

# KP 1a: Direct volume from radius (r, h, unit) — never r == 2 so pi*r^2*h != 2*pi*r*h
_KP1_VOL_R_POOL: tuple[tuple[Decimal, Decimal, str], ...] = (
    (Decimal("3"), Decimal("10"), "cm"),
    (Decimal("8"), Decimal("12"), "cm"),
    (Decimal("10"), Decimal("14"), "cm"),
    (Decimal("11"), Decimal("16"), "cm"),
    (Decimal("12"), Decimal("18"), "cm"),
    (Decimal("3.5"), Decimal("10"), "cm"),
    (Decimal("4.5"), Decimal("12"), "cm"),
    (Decimal("5.5"), Decimal("14"), "cm"),
    (Decimal("6.5"), Decimal("16"), "cm"),
    (Decimal("7.5"), Decimal("20"), "cm"),
    (Decimal("8.5"), Decimal("22"), "m"),
    (Decimal("13"), Decimal("20"), "cm"),
    (Decimal("14"), Decimal("24"), "mm"),
    (Decimal("2.5"), Decimal("10"), "m"),
    (Decimal("15"), Decimal("22"), "mm"),
    (Decimal("16"), Decimal("25"), "mm"),
)

# KP 1b: Contextual volume from radius (r, h, unit, noun, variant)
_KP1_CTX_R_POOL: tuple[tuple[Decimal, Decimal, str, str, str], ...] = (
    (Decimal("3"), Decimal("14"), "cm", "cylindrical glass vase", "open_top"),
    (Decimal("8"), Decimal("16"), "cm", "cylindrical paint tin", "closed"),
    (Decimal("10"), Decimal("18"), "cm", "cylindrical metal canister", "closed"),
    (Decimal("11"), Decimal("20"), "cm", "cylindrical flower pot", "open_top"),
    (Decimal("12"), Decimal("22"), "cm", "cylindrical biscuit drum", "closed"),
    (Decimal("3.5"), Decimal("12"), "cm", "cylindrical coffee mug", "open_top"),
    (Decimal("4.5"), Decimal("16"), "cm", "cylindrical soup tin", "closed"),
    (Decimal("5.5"), Decimal("18"), "cm", "cylindrical storage jar", "open_top"),
    (Decimal("6.5"), Decimal("20"), "cm", "cylindrical oil can", "closed"),
    (Decimal("7.5"), Decimal("24"), "cm", "cylindrical mixing bucket", "open_top"),
    (Decimal("2.5"), Decimal("12"), "m", "cylindrical concrete column", "closed"),
    (Decimal("1.5"), Decimal("4"), "m", "cylindrical grain silo", "closed"),
)

# KP 2a: Direct volume from diameter (d, h, unit) -> r = d / 2 (never r == 2)
_KP2_VOL_D_POOL: tuple[tuple[Decimal, Decimal, str], ...] = (
    (Decimal("6"), Decimal("10"), "cm"),
    (Decimal("16"), Decimal("12"), "cm"),
    (Decimal("20"), Decimal("14"), "cm"),
    (Decimal("22"), Decimal("16"), "cm"),
    (Decimal("24"), Decimal("18"), "cm"),
    (Decimal("26"), Decimal("20"), "cm"),
    (Decimal("28"), Decimal("22"), "cm"),
    (Decimal("7"), Decimal("12"), "cm"),
    (Decimal("9"), Decimal("14"), "cm"),
    (Decimal("11"), Decimal("16"), "cm"),
    (Decimal("13"), Decimal("18"), "cm"),
    (Decimal("15"), Decimal("20"), "cm"),
    (Decimal("17"), Decimal("24"), "m"),
    (Decimal("5"), Decimal("12"), "m"),
    (Decimal("30"), Decimal("25"), "mm"),
    (Decimal("19"), Decimal("26"), "cm"),
)

# KP 2b: Mixed units (val_target_r_or_d, h_target, which_raw, raw_unit, tgt_unit, use_diameter)
# Note: when which_raw == "r", val_target is converted to raw_unit for prompt; when "h", h_raw is converted to tgt_unit.
_KP2_MIXED_R_POOL: tuple[tuple[Decimal, Decimal, str, str, str], ...] = (
    (Decimal("3.5"), Decimal("14"), "r", "mm", "cm"),
    (Decimal("4.5"), Decimal("16"), "r", "mm", "cm"),
    (Decimal("5.5"), Decimal("18"), "r", "mm", "cm"),
    (Decimal("6.5"), Decimal("20"), "r", "mm", "cm"),
    (Decimal("7.5"), Decimal("24"), "r", "mm", "cm"),
    (Decimal("8"), Decimal("1.4"), "h", "m", "cm"),
    (Decimal("10"), Decimal("1.6"), "h", "m", "cm"),
    (Decimal("12"), Decimal("1.8"), "h", "m", "cm"),
    (Decimal("0.6"), Decimal("2.4"), "r", "cm", "m"),
    (Decimal("0.8"), Decimal("2.8"), "r", "cm", "m"),
    (Decimal("1.2"), Decimal("3.2"), "r", "cm", "m"),
    (Decimal("1.4"), Decimal("3.5"), "r", "cm", "m"),
)

_KP2_MIXED_D_POOL: tuple[tuple[Decimal, Decimal, str, str, str], ...] = (
    (Decimal("7"), Decimal("12"), "d", "mm", "cm"),
    (Decimal("9"), Decimal("16"), "d", "mm", "cm"),
    (Decimal("11"), Decimal("18"), "d", "mm", "cm"),
    (Decimal("13"), Decimal("20"), "d", "mm", "cm"),
    (Decimal("15"), Decimal("24"), "d", "mm", "cm"),
    (Decimal("16"), Decimal("1.2"), "h", "m", "cm"),
    (Decimal("20"), Decimal("1.4"), "h", "m", "cm"),
    (Decimal("22"), Decimal("1.6"), "h", "m", "cm"),
    (Decimal("1.2"), Decimal("2.4"), "d", "cm", "m"),
    (Decimal("1.6"), Decimal("2.8"), "d", "cm", "m"),
    (Decimal("2.4"), Decimal("3.2"), "d", "cm", "m"),
    (Decimal("2.8"), Decimal("3.6"), "d", "cm", "m"),
)

# KP 3a: Capacity in ml or litres from cm dimensions: (val, h, use_diameter, noun)
_KP3_ML_POOL: tuple[tuple[Decimal, Decimal, bool, str], ...] = (
    (Decimal("3"), Decimal("12"), False, "cylindrical juice glass"),
    (Decimal("3.5"), Decimal("14"), False, "cylindrical cold-drink can"),
    (Decimal("4.5"), Decimal("16"), False, "cylindrical spice jar"),
    (Decimal("5.5"), Decimal("18"), False, "cylindrical coffee mug"),
    (Decimal("6.5"), Decimal("20"), False, "cylindrical milk flask"),
    (Decimal("7"), Decimal("14"), True, "cylindrical medicine bottle"),
    (Decimal("9"), Decimal("16"), True, "cylindrical energy-drink can"),
    (Decimal("11"), Decimal("18"), True, "cylindrical honey jar"),
    (Decimal("13"), Decimal("20"), True, "cylindrical soup tin"),
    (Decimal("8"), Decimal("14"), False, "cylindrical travel flask"),
    (Decimal("15"), Decimal("22"), True, "cylindrical measuring beaker"),
    (Decimal("10"), Decimal("16"), False, "cylindrical smoothie tumbler"),
)

_KP3_LITRES_CM_POOL: tuple[tuple[Decimal, Decimal, bool, str], ...] = (
    (Decimal("8"), Decimal("22"), False, "cylindrical water jug"),
    (Decimal("10"), Decimal("24"), False, "cylindrical cooking pot"),
    (Decimal("11"), Decimal("26"), False, "cylindrical paint bucket"),
    (Decimal("12"), Decimal("28"), False, "cylindrical cooler drum"),
    (Decimal("13"), Decimal("30"), False, "cylindrical mixing pail"),
    (Decimal("16"), Decimal("24"), True, "cylindrical soup pot"),
    (Decimal("20"), Decimal("26"), True, "cylindrical catering urn"),
    (Decimal("22"), Decimal("28"), True, "cylindrical steel bucket"),
    (Decimal("24"), Decimal("30"), True, "cylindrical camping drum"),
    (Decimal("14"), Decimal("32"), False, "cylindrical storage tub"),
    (Decimal("26"), Decimal("34"), True, "cylindrical oil drum"),
    (Decimal("15"), Decimal("28"), False, "cylindrical water dispenser"),
)

# KP 3b: Capacity in litres from m dimensions (1 m^3 = 1 000 litres): (r_or_d, h, noun)
_KP3_M3_R_POOL: tuple[tuple[Decimal, Decimal, str], ...] = (
    (Decimal("0.6"), Decimal("2"), "cylindrical rainwater tank"),
    (Decimal("0.8"), Decimal("2.4"), "cylindrical farm water tank"),
    (Decimal("1.2"), Decimal("2.6"), "cylindrical school water tank"),
    (Decimal("1.4"), Decimal("2.8"), "cylindrical borehole storage tank"),
    (Decimal("1.5"), Decimal("3"), "cylindrical municipal water drum"),
    (Decimal("1.6"), Decimal("3.2"), "cylindrical irrigation tank"),
    (Decimal("1.8"), Decimal("3.4"), "cylindrical diesel storage tank"),
    (Decimal("2.2"), Decimal("3.6"), "cylindrical fire-water reservoir"),
    (Decimal("2.4"), Decimal("3.8"), "cylindrical community water tank"),
    (Decimal("2.5"), Decimal("4"), "cylindrical industrial tank"),
    (Decimal("0.9"), Decimal("2.2"), "cylindrical garden rainwater drum"),
    (Decimal("1.3"), Decimal("2.5"), "cylindrical milk cooling tank"),
)

_KP3_M3_D_POOL: tuple[tuple[Decimal, Decimal, str], ...] = (
    (Decimal("1.2"), Decimal("2.2"), "cylindrical rainwater tank"),
    (Decimal("1.6"), Decimal("2.6"), "cylindrical farm storage tank"),
    (Decimal("2.4"), Decimal("2.8"), "cylindrical borehole water tank"),
    (Decimal("2.8"), Decimal("3"), "cylindrical school water tank"),
    (Decimal("3"), Decimal("3.2"), "cylindrical municipal reservoir"),
    (Decimal("3.2"), Decimal("3.4"), "cylindrical irrigation drum"),
    (Decimal("3.6"), Decimal("3.6"), "cylindrical community tank"),
    (Decimal("4.4"), Decimal("3.8"), "cylindrical agricultural silo tank"),
    (Decimal("4.8"), Decimal("4"), "cylindrical reserve water tank"),
    (Decimal("1.8"), Decimal("2.4"), "cylindrical greenhouse water tank"),
    (Decimal("2.2"), Decimal("2.5"), "cylindrical rainwater drum"),
    (Decimal("2.6"), Decimal("3.5"), "cylindrical emergency water tank"),
)

# KP 4a: Reverse-solving height (given V and r or d) and reverse-solving radius (given V and h)
_KP4_REV_H_R_POOL: tuple[tuple[Decimal, Decimal, str], ...] = (
    (Decimal("3"), Decimal("12"), "cm"),
    (Decimal("8"), Decimal("14"), "cm"),
    (Decimal("10"), Decimal("16"), "cm"),
    (Decimal("11"), Decimal("18"), "cm"),
    (Decimal("12"), Decimal("20"), "cm"),
    (Decimal("3.5"), Decimal("16"), "cm"),
    (Decimal("4.5"), Decimal("20"), "cm"),
    (Decimal("5.5"), Decimal("22"), "cm"),
    (Decimal("6.5"), Decimal("24"), "cm"),
    (Decimal("7.5"), Decimal("26"), "m"),
    (Decimal("13"), Decimal("25"), "cm"),
    (Decimal("14"), Decimal("28"), "cm"),
)

_KP4_REV_H_D_POOL: tuple[tuple[Decimal, Decimal, str], ...] = (
    (Decimal("6"), Decimal("14"), "cm"),
    (Decimal("16"), Decimal("16"), "cm"),
    (Decimal("20"), Decimal("18"), "cm"),
    (Decimal("22"), Decimal("20"), "cm"),
    (Decimal("24"), Decimal("22"), "cm"),
    (Decimal("7"), Decimal("16"), "cm"),
    (Decimal("9"), Decimal("20"), "cm"),
    (Decimal("11"), Decimal("24"), "cm"),
    (Decimal("13"), Decimal("26"), "cm"),
    (Decimal("15"), Decimal("28"), "m"),
    (Decimal("26"), Decimal("30"), "cm"),
    (Decimal("28"), Decimal("32"), "cm"),
)

_KP4_REV_R_POOL: tuple[tuple[Decimal, Decimal, str], ...] = (
    (Decimal("3"), Decimal("10"), "cm"),
    (Decimal("8"), Decimal("12"), "cm"),
    (Decimal("10"), Decimal("14"), "cm"),
    (Decimal("11"), Decimal("16"), "cm"),
    (Decimal("12"), Decimal("18"), "cm"),
    (Decimal("3.5"), Decimal("12"), "cm"),
    (Decimal("4.5"), Decimal("14"), "cm"),
    (Decimal("5.5"), Decimal("16"), "cm"),
    (Decimal("6.5"), Decimal("20"), "cm"),
    (Decimal("7.5"), Decimal("22"), "cm"),
    (Decimal("13"), Decimal("20"), "cm"),
    (Decimal("14"), Decimal("24"), "cm"),
    (Decimal("8.5"), Decimal("18"), "cm"),
    (Decimal("9.5"), Decimal("22"), "cm"),
)

# KP 4b: Real-world partial-fill cylindrical water tank -> litres
# Fraction variant: (r_m, h_m, frac_num, frac_den, frac_label, noun)
_KP4_PARTIAL_FRAC_POOL: tuple[tuple[Decimal, Decimal, int, int, str, str], ...] = (
    (Decimal("0.8"), Decimal("2.4"), 3, 4, "\\dfrac{3}{4}", "cylindrical rainwater tank"),
    (Decimal("1.2"), Decimal("2.5"), 4, 5, "\\dfrac{4}{5}", "cylindrical school water tank"),
    (Decimal("1.4"), Decimal("2.8"), 3, 5, "\\dfrac{3}{5}", "cylindrical farm water tank"),
    (Decimal("1.5"), Decimal("3.2"), 3, 4, "\\dfrac{3}{4}", "cylindrical municipal drum"),
    (Decimal("1.6"), Decimal("3"), 2, 5, "\\dfrac{2}{5}", "cylindrical irrigation tank"),
    (Decimal("1.8"), Decimal("3.5"), 4, 5, "\\dfrac{4}{5}", "cylindrical borehole tank"),
    (Decimal("2.2"), Decimal("3.6"), 3, 4, "\\dfrac{3}{4}", "cylindrical community tank"),
    (Decimal("2.4"), Decimal("4"), 3, 5, "\\dfrac{3}{5}", "cylindrical reserve water tank"),
    (Decimal("0.9"), Decimal("2.2"), 2, 3, "\\dfrac{2}{3}", "cylindrical garden rainwater tank"),
    (Decimal("1.3"), Decimal("2.6"), 3, 4, "\\dfrac{3}{4}", "cylindrical storage tank"),
    (Decimal("1.7"), Decimal("3.4"), 4, 5, "\\dfrac{4}{5}", "cylindrical agricultural tank"),
    (Decimal("2.5"), Decimal("3.8"), 3, 5, "\\dfrac{3}{5}", "cylindrical fire-water tank"),
)

# Water-depth variant: (r_m, h_total_m, gap_from_top_m, noun) -> h_water = h_total - gap
_KP4_PARTIAL_DEPTH_POOL: tuple[tuple[Decimal, Decimal, Decimal, str], ...] = (
    (Decimal("0.8"), Decimal("2.4"), Decimal("0.4"), "cylindrical rainwater tank"),
    (Decimal("1.2"), Decimal("2.8"), Decimal("0.6"), "cylindrical school water tank"),
    (Decimal("1.4"), Decimal("3"), Decimal("0.5"), "cylindrical farm water tank"),
    (Decimal("1.5"), Decimal("3.2"), Decimal("0.7"), "cylindrical borehole tank"),
    (Decimal("1.6"), Decimal("3.4"), Decimal("0.8"), "cylindrical irrigation tank"),
    (Decimal("1.8"), Decimal("3.6"), Decimal("0.6"), "cylindrical community reservoir"),
    (Decimal("2.2"), Decimal("3.8"), Decimal("0.8"), "cylindrical municipal drum"),
    (Decimal("2.4"), Decimal("4"), Decimal("0.9"), "cylindrical reserve tank"),
    (Decimal("0.9"), Decimal("2.5"), Decimal("0.5"), "cylindrical garden water tank"),
    (Decimal("1.3"), Decimal("3"), Decimal("0.6"), "cylindrical clinic water tank"),
    (Decimal("1.7"), Decimal("3.5"), Decimal("0.7"), "cylindrical storage drum"),
    (Decimal("2.5"), Decimal("4.2"), Decimal("0.8"), "cylindrical factory water tank"),
)


def _check_vol_guards(ans: Decimal, traps: list[Decimal], label: str) -> None:
    ans_r = _round2(ans)
    for idx, t in enumerate(traps):
        t_r = _round2(t)
        assert abs(ans_r - t_r) >= Decimal("0.50"), (
            f"{NODE_ID}: trap[{idx}]={t_r} too close to canonical {ans_r} for {label}"
        )


# Import-time anti-spoiler and trap separation audits
for _r, _h, _ in _KP1_VOL_R_POOL:
    assert _r not in _LESSON_FORBIDDEN_R and _h not in _LESSON_FORBIDDEN_H and _r != Decimal("2")
    _v = _PI_DEC * _r * _r * _h
    _check_vol_guards(_v, [_PI_DEC * _r * _h, Decimal("2") * _PI_DEC * _r * _h], f"KP1a ({_r},{_h})")

for _r, _h, _, _, _ in _KP1_CTX_R_POOL:
    assert _r not in _LESSON_FORBIDDEN_R and _h not in _LESSON_FORBIDDEN_H and _r != Decimal("2")
    _v = _PI_DEC * _r * _r * _h
    _check_vol_guards(_v, [_PI_DEC * _r * _h, Decimal("2") * _PI_DEC * _r * _h], f"KP1b ({_r},{_h})")

for _d, _h, _ in _KP2_VOL_D_POOL:
    assert _d not in _LESSON_FORBIDDEN_D and _h not in _LESSON_FORBIDDEN_H
    _r = _d / Decimal("2")
    assert _r not in _LESSON_FORBIDDEN_R and _r != Decimal("2")
    _v = _PI_DEC * _r * _r * _h
    _check_vol_guards(
        _v,
        [_PI_DEC * _d * _d * _h, _PI_DEC * _r * _h, Decimal("2") * _PI_DEC * _r * _h],
        f"KP2d ({_d},{_h})",
    )

for _r, _h, _which, _ru, _tu in _KP2_MIXED_R_POOL:
    assert _r not in _LESSON_FORBIDDEN_R and _h not in _LESSON_FORBIDDEN_H and _r != Decimal("2")
    _h_eff = convert_length(_h, _ru, _tu) if _which == "h" else _h
    _v = _PI_DEC * _r * _r * _h_eff
    _check_vol_guards(_v, [_PI_DEC * _r * _h_eff, Decimal("2") * _PI_DEC * _r * _h_eff], f"KP2mr ({_r},{_h})")

for _d, _h, _which, _ru, _tu in _KP2_MIXED_D_POOL:
    assert _d not in _LESSON_FORBIDDEN_D and _h not in _LESSON_FORBIDDEN_H
    _r = _d / Decimal("2")
    assert _r not in _LESSON_FORBIDDEN_R and _r != Decimal("2")
    _h_eff = convert_length(_h, _ru, _tu) if _which == "h" else _h
    _v = _PI_DEC * _r * _r * _h_eff
    _check_vol_guards(
        _v,
        [_PI_DEC * _d * _d * _h_eff, _PI_DEC * _r * _h_eff, Decimal("2") * _PI_DEC * _r * _h_eff],
        f"KP2md ({_d},{_h})",
    )

for _val, _h, _ud, _ in _KP3_ML_POOL:
    assert _h not in _LESSON_FORBIDDEN_H
    _r = _val / Decimal("2") if _ud else _val
    assert _r not in _LESSON_FORBIDDEN_R and _r != Decimal("2")
    if _ud:
        assert _val not in _LESSON_FORBIDDEN_D
    _v = _PI_DEC * _r * _r * _h
    _traps = [_PI_DEC * _r * _h, Decimal("2") * _PI_DEC * _r * _h, _v / _THOUSAND]
    if _ud:
        _traps.append(_PI_DEC * _val * _val * _h)
    _check_vol_guards(_v, _traps, f"KP3ml ({_val},{_h})")

for _val, _h, _ud, _ in _KP3_LITRES_CM_POOL:
    assert _h not in _LESSON_FORBIDDEN_H
    _r = _val / Decimal("2") if _ud else _val
    assert _r not in _LESSON_FORBIDDEN_R and _r != Decimal("2")
    if _ud:
        assert _val not in _LESSON_FORBIDDEN_D
    _v_cm3 = _PI_DEC * _r * _r * _h
    _litres = _v_cm3 / _THOUSAND
    _traps = [_PI_DEC * _r * _h / _THOUSAND, Decimal("2") * _PI_DEC * _r * _h / _THOUSAND, _v_cm3]
    if _ud:
        _traps.append(_PI_DEC * _val * _val * _h / _THOUSAND)
    _check_vol_guards(_litres, _traps, f"KP3Lcm ({_val},{_h})")

for _r, _h, _ in _KP3_M3_R_POOL:
    assert _r not in _LESSON_FORBIDDEN_R and _h not in _LESSON_FORBIDDEN_H and _r != Decimal("2")
    _v_m3 = _PI_DEC * _r * _r * _h
    _litres = _v_m3 * _THOUSAND
    _check_vol_guards(
        _litres,
        [_PI_DEC * _r * _h * _THOUSAND, Decimal("2") * _PI_DEC * _r * _h * _THOUSAND, _v_m3],
        f"KP3m3r ({_r},{_h})",
    )

for _d, _h, _ in _KP3_M3_D_POOL:
    assert _d not in _LESSON_FORBIDDEN_D and _h not in _LESSON_FORBIDDEN_H
    _r = _d / Decimal("2")
    assert _r not in _LESSON_FORBIDDEN_R and _r != Decimal("2")
    _v_m3 = _PI_DEC * _r * _r * _h
    _litres = _v_m3 * _THOUSAND
    _check_vol_guards(
        _litres,
        [
            _PI_DEC * _d * _d * _h * _THOUSAND,
            _PI_DEC * _r * _h * _THOUSAND,
            Decimal("2") * _PI_DEC * _r * _h * _THOUSAND,
            _v_m3,
        ],
        f"KP3m3d ({_d},{_h})",
    )

for _r, _h, _ in _KP4_REV_H_R_POOL:
    assert _r not in _LESSON_FORBIDDEN_R and _h not in _LESSON_FORBIDDEN_H and _r != Decimal("2")
    _check_vol_guards(_h, [_h * _r, _h * _r / Decimal("2")], f"KP4hr ({_r},{_h})")

for _d, _h, _ in _KP4_REV_H_D_POOL:
    assert _d not in _LESSON_FORBIDDEN_D and _h not in _LESSON_FORBIDDEN_H
    _r = _d / Decimal("2")
    assert _r not in _LESSON_FORBIDDEN_R and _r != Decimal("2")
    _check_vol_guards(_h, [_h / Decimal("4"), _h * _r, _h * _r / Decimal("2")], f"KP4hd ({_d},{_h})")

for _r, _h, _ in _KP4_REV_R_POOL:
    assert _r not in _LESSON_FORBIDDEN_R and _h not in _LESSON_FORBIDDEN_H and _r != Decimal("2")
    _v_g = _round2(_PI_DEC * _r * _r * _h)
    _recovered = math.sqrt(float(_v_g) / (float(_h) * math.pi))
    assert abs(_recovered - float(_r)) < 0.005
    _check_vol_guards(_r, [_r * _r, _r * _r / Decimal("2")], f"KP4rr ({_r},{_h})")

for _r, _h, _num, _den, _, _ in _KP4_PARTIAL_FRAC_POOL:
    assert _r not in _LESSON_FORBIDDEN_R and _h not in _LESSON_FORBIDDEN_H and _r != Decimal("2")
    _frac = Decimal(_num) / Decimal(_den)
    _v_m3 = _PI_DEC * _r * _r * _h * _frac
    _litres = _v_m3 * _THOUSAND
    _check_vol_guards(
        _litres,
        [_PI_DEC * _r * _h * _frac * _THOUSAND, Decimal("2") * _PI_DEC * _r * _h * _frac * _THOUSAND, _v_m3],
        f"KP4pf ({_r},{_h})",
    )

for _r, _ht, _gap, _ in _KP4_PARTIAL_DEPTH_POOL:
    assert _r not in _LESSON_FORBIDDEN_R and _ht not in _LESSON_FORBIDDEN_H and _r != Decimal("2")
    _hw = _ht - _gap
    _v_m3 = _PI_DEC * _r * _r * _hw
    _litres = _v_m3 * _THOUSAND
    _check_vol_guards(
        _litres,
        [_PI_DEC * _r * _hw * _THOUSAND, Decimal("2") * _PI_DEC * _r * _hw * _THOUSAND, _v_m3],
        f"KP4pd ({_r},{_ht})",
    )


def _sample_params(
    task_id: str,
    sub_variant: str | None,
    seed: int | None,
    rng: random.Random,
    occ: int,
) -> dict[str, Any]:
    pool_occ = occ + 1
    if task_id == "cyl_vol_from_radius":
        r_d, h_d, unit = pick_from_pool(_KP1_VOL_R_POOL, NODE_ID, seed, rng, salt=11, occ=pool_occ)
        v_exact = _PI_DEC * r_d * r_d * h_d
        ans_d = _round2(v_exact)
        return {
            "r": float(r_d),
            "h": float(h_d),
            "r_dec": r_d,
            "h_dec": h_d,
            "unit": unit,
            "use_diameter": False,
            "ans_dec": ans_d,
            "ans_val": float(ans_d),
            "trap_no_square_r": float(_round2(_PI_DEC * r_d * h_d)),
            "trap_curved_sa": float(_round2(Decimal("2") * _PI_DEC * r_d * h_d)),
        }

    if task_id == "cyl_vol_from_radius_context":
        r_d, h_d, unit, noun, cyl_var = pick_from_pool(
            _KP1_CTX_R_POOL, NODE_ID, seed, rng, salt=17, occ=pool_occ
        )
        v_exact = _PI_DEC * r_d * r_d * h_d
        ans_d = _round2(v_exact)
        return {
            "r": float(r_d),
            "h": float(h_d),
            "r_dec": r_d,
            "h_dec": h_d,
            "unit": unit,
            "noun": noun,
            "cyl_var": cyl_var,
            "use_diameter": False,
            "ans_dec": ans_d,
            "ans_val": float(ans_d),
            "trap_no_square_r": float(_round2(_PI_DEC * r_d * h_d)),
            "trap_curved_sa": float(_round2(Decimal("2") * _PI_DEC * r_d * h_d)),
        }

    if task_id == "cyl_vol_from_diameter":
        d_d, h_d, unit = pick_from_pool(_KP2_VOL_D_POOL, NODE_ID, seed, rng, salt=23, occ=pool_occ)
        r_d = d_d / Decimal("2")
        ans_d = _round2(_PI_DEC * r_d * r_d * h_d)
        return {
            "d": float(d_d),
            "r": float(r_d),
            "h": float(h_d),
            "d_dec": d_d,
            "r_dec": r_d,
            "h_dec": h_d,
            "unit": unit,
            "use_diameter": True,
            "ans_dec": ans_d,
            "ans_val": float(ans_d),
            "trap_diam_as_r": float(_round2(_PI_DEC * d_d * d_d * h_d)),
            "trap_no_square_r": float(_round2(_PI_DEC * r_d * h_d)),
            "trap_curved_sa": float(_round2(Decimal("2") * _PI_DEC * r_d * h_d)),
        }

    if task_id == "cyl_vol_mixed_units":
        use_d = sub_variant == "diameter"
        if use_d:
            d_spec, h_spec, which_raw, raw_u, tgt_u = pick_from_pool(
                _KP2_MIXED_D_POOL, NODE_ID, seed, rng, salt=29, occ=pool_occ
            )
            if which_raw == "d":
                d_tgt = d_spec
                d_raw = convert_length(d_tgt, tgt_u, raw_u)
                h_tgt = h_spec
                h_raw = h_tgt
                dim_u, h_u = raw_u, tgt_u
            else:
                d_tgt = d_spec
                d_raw = d_tgt
                h_raw = h_spec
                h_tgt = convert_length(h_raw, raw_u, tgt_u)
                dim_u, h_u = tgt_u, raw_u
            r_tgt = d_tgt / Decimal("2")
            r_raw = d_raw / Decimal("2")
        else:
            r_spec, h_spec, which_raw, raw_u, tgt_u = pick_from_pool(
                _KP2_MIXED_R_POOL, NODE_ID, seed, rng, salt=31, occ=pool_occ
            )
            if which_raw == "r":
                r_tgt = r_spec
                r_raw = convert_length(r_tgt, tgt_u, raw_u)
                h_tgt = h_spec
                h_raw = h_tgt
                dim_u, h_u = raw_u, tgt_u
            else:
                r_tgt = r_spec
                r_raw = r_tgt
                h_raw = h_spec
                h_tgt = convert_length(h_raw, raw_u, tgt_u)
                dim_u, h_u = tgt_u, raw_u
            d_tgt = r_tgt * Decimal("2")
            d_raw = r_raw * Decimal("2")
        ans_d = _round2(_PI_DEC * r_tgt * r_tgt * h_tgt)
        return {
            "d": float(d_tgt),
            "r": float(r_tgt),
            "h": float(h_tgt),
            "d_dec": d_tgt,
            "r_dec": r_tgt,
            "h_dec": h_tgt,
            "d_raw_dec": d_raw,
            "r_raw_dec": r_raw,
            "h_raw_dec": h_raw,
            "which_raw": which_raw,
            "raw_unit": raw_u,
            "dim_u": dim_u,
            "h_u": h_u,
            "unit": tgt_u,
            "use_diameter": use_d,
            "ans_dec": ans_d,
            "ans_val": float(ans_d),
            "trap_diam_as_r": float(_round2(_PI_DEC * d_tgt * d_tgt * h_tgt)),
            "trap_no_square_r": float(_round2(_PI_DEC * r_tgt * h_tgt)),
            "trap_curved_sa": float(_round2(Decimal("2") * _PI_DEC * r_tgt * h_tgt)),
        }

    if task_id == "cyl_capacity_cm3_to_ml_or_litres":
        to_litres = sub_variant == "to_litres"
        pool = _KP3_LITRES_CM_POOL if to_litres else _KP3_ML_POOL
        salt = 37 if to_litres else 41
        val_d, h_d, use_d, noun = pick_from_pool(pool, NODE_ID, seed, rng, salt=salt, occ=pool_occ)
        r_d = val_d / Decimal("2") if use_d else val_d
        d_d = val_d if use_d else val_d * Decimal("2")
        v_cm3 = _PI_DEC * r_d * r_d * h_d
        if to_litres:
            ans_d = _round2(v_cm3 / _THOUSAND)
            t_diam = _round2(_PI_DEC * d_d * d_d * h_d / _THOUSAND)
            t_nosq = _round2(_PI_DEC * r_d * h_d / _THOUSAND)
            t_csa = _round2(Decimal("2") * _PI_DEC * r_d * h_d / _THOUSAND)
            t_1000 = _round2(v_cm3)
        else:
            ans_d = _round2(v_cm3)
            t_diam = _round2(_PI_DEC * d_d * d_d * h_d)
            t_nosq = _round2(_PI_DEC * r_d * h_d)
            t_csa = _round2(Decimal("2") * _PI_DEC * r_d * h_d)
            t_1000 = _round2(v_cm3 / _THOUSAND)
        return {
            "sub_variant": "to_litres" if to_litres else "to_ml",
            "d": float(d_d),
            "r": float(r_d),
            "h": float(h_d),
            "d_dec": d_d,
            "r_dec": r_d,
            "h_dec": h_d,
            "v_cm3_dec": v_cm3,
            "noun": noun,
            "use_diameter": use_d,
            "ans_dec": ans_d,
            "ans_val": float(ans_d),
            "trap_diam_as_r": float(t_diam),
            "trap_no_square_r": float(t_nosq),
            "trap_curved_sa": float(t_csa),
            "trap_off_by_1000": float(t_1000),
        }

    if task_id == "cyl_capacity_m3_to_litres":
        use_d = sub_variant == "diameter"
        if use_d:
            d_d, h_d, noun = pick_from_pool(_KP3_M3_D_POOL, NODE_ID, seed, rng, salt=43, occ=pool_occ)
            r_d = d_d / Decimal("2")
        else:
            r_d, h_d, noun = pick_from_pool(_KP3_M3_R_POOL, NODE_ID, seed, rng, salt=47, occ=pool_occ)
            d_d = r_d * Decimal("2")
        v_m3 = _PI_DEC * r_d * r_d * h_d
        ans_d = _round2(v_m3 * _THOUSAND)
        return {
            "d": float(d_d),
            "r": float(r_d),
            "h": float(h_d),
            "d_dec": d_d,
            "r_dec": r_d,
            "h_dec": h_d,
            "v_m3_dec": v_m3,
            "noun": noun,
            "use_diameter": use_d,
            "ans_dec": ans_d,
            "ans_val": float(ans_d),
            "trap_diam_as_r": float(_round2(_PI_DEC * d_d * d_d * h_d * _THOUSAND)),
            "trap_no_square_r": float(_round2(_PI_DEC * r_d * h_d * _THOUSAND)),
            "trap_curved_sa": float(_round2(Decimal("2") * _PI_DEC * r_d * h_d * _THOUSAND)),
            "trap_off_by_1000": float(_round2(v_m3)),
        }

    if task_id == "cyl_vol_reverse_height_or_radius":
        sv = sub_variant or "reverse_height_r"
        if sv == "reverse_radius":
            r_d, h_d, unit = pick_from_pool(_KP4_REV_R_POOL, NODE_ID, seed, rng, salt=53, occ=pool_occ)
            v_given = _round2(_PI_DEC * r_d * r_d * h_d)
            return {
                "sub_variant": "reverse_radius",
                "r": float(r_d),
                "h": float(h_d),
                "r_dec": r_d,
                "h_dec": h_d,
                "v_given": float(v_given),
                "v_given_dec": v_given,
                "unit": unit,
                "use_diameter": False,
                "ans_dec": r_d,
                "ans_val": float(r_d),
                "trap_no_square_r": float(_round2(r_d * r_d)),
                "trap_curved_sa": float(_round2(r_d * r_d / Decimal("2"))),
            }
        use_d = sv == "reverse_height_d"
        if use_d:
            d_d, h_d, unit = pick_from_pool(_KP4_REV_H_D_POOL, NODE_ID, seed, rng, salt=59, occ=pool_occ)
            r_d = d_d / Decimal("2")
        else:
            r_d, h_d, unit = pick_from_pool(_KP4_REV_H_R_POOL, NODE_ID, seed, rng, salt=61, occ=pool_occ)
            d_d = r_d * Decimal("2")
        v_given = _round2(_PI_DEC * r_d * r_d * h_d)
        return {
            "sub_variant": "reverse_height",
            "d": float(d_d),
            "r": float(r_d),
            "h": float(h_d),
            "d_dec": d_d,
            "r_dec": r_d,
            "h_dec": h_d,
            "v_given": float(v_given),
            "v_given_dec": v_given,
            "unit": unit,
            "use_diameter": use_d,
            "ans_dec": h_d,
            "ans_val": float(h_d),
            "trap_diam_as_r": float(_round2(h_d / Decimal("4"))),
            "trap_no_square_r": float(_round2(h_d * r_d)),
            "trap_curved_sa": float(_round2(h_d * r_d / Decimal("2"))),
        }

    # cyl_vol_partial_fill_tank
    sv = sub_variant if sub_variant in ("fraction", "water_depth") else "fraction"
    if sv == "fraction":
        r_d, h_d, f_num, f_den, f_ltx, noun = pick_from_pool(
            _KP4_PARTIAL_FRAC_POOL, NODE_ID, seed, rng, salt=67, occ=pool_occ
        )
        frac_d = Decimal(f_num) / Decimal(f_den)
        v_water_m3 = _PI_DEC * r_d * r_d * h_d * frac_d
        ans_d = _round2(v_water_m3 * _THOUSAND)
        return {
            "sub_variant": "fraction",
            "r": float(r_d),
            "h": float(h_d),
            "r_dec": r_d,
            "h_dec": h_d,
            "f_num": f_num,
            "f_den": f_den,
            "f_ltx": f_ltx,
            "frac_dec": frac_d,
            "v_water_m3_dec": v_water_m3,
            "noun": noun,
            "use_diameter": False,
            "ans_dec": ans_d,
            "ans_val": float(ans_d),
            "trap_no_square_r": float(_round2(_PI_DEC * r_d * h_d * frac_d * _THOUSAND)),
            "trap_curved_sa": float(_round2(Decimal("2") * _PI_DEC * r_d * h_d * frac_d * _THOUSAND)),
            "trap_off_by_1000": float(_round2(v_water_m3)),
        }

    r_d, h_tot, gap_d, noun = pick_from_pool(
        _KP4_PARTIAL_DEPTH_POOL, NODE_ID, seed, rng, salt=71, occ=pool_occ
    )
    h_water = h_tot - gap_d
    v_water_m3 = _PI_DEC * r_d * r_d * h_water
    ans_d = _round2(v_water_m3 * _THOUSAND)
    return {
        "sub_variant": "water_depth",
        "r": float(r_d),
        "h": float(h_tot),
        "r_dec": r_d,
        "h_dec": h_tot,
        "gap_dec": gap_d,
        "h_water_dec": h_water,
        "v_water_m3_dec": v_water_m3,
        "noun": noun,
        "use_diameter": False,
        "ans_dec": ans_d,
        "ans_val": float(ans_d),
        "trap_no_square_r": float(_round2(_PI_DEC * r_d * h_water * _THOUSAND)),
        "trap_curved_sa": float(_round2(Decimal("2") * _PI_DEC * r_d * h_water * _THOUSAND)),
        "trap_off_by_1000": float(_round2(v_water_m3)),
    }


def _render_problem(
    task_id: str,
    params: dict[str, Any],
    rng: random.Random,
) -> dict[str, Any]:
    ans_dec: Decimal = params["ans_dec"]

    if task_id in ("cyl_vol_from_radius", "cyl_vol_from_radius_context"):
        r_d: Decimal = params["r_dec"]
        h_d: Decimal = params["h_dec"]
        unit = params["unit"]
        r_s, h_s = format_sa_latex(r_d), format_sa_latex(h_d)
        canon = format_sa_canonical(ans_dec, decimals=2, strip_trailing_zeros=False)
        ans_ltx = format_sa_latex(ans_dec, decimals=2, strip_trailing_zeros=False)
        coeff = r_d * r_d * h_d
        cyl_var = params.get("cyl_var", "closed")
        diagram = build_cylinder_diagram(
            f"r = {format_sa_dim(r_d, unit)}",
            f"h = {format_sa_dim(h_d, unit)}",
            variant="open_top" if cyl_var == "open_top" else "closed",
            use_diameter=False,
        )
        if task_id == "cyl_vol_from_radius":
            prompt = (
                f"A right circular cylinder has radius $r = {r_s}\\text{{ {unit}}}$ and "
                f"height $h = {h_s}\\text{{ {unit}}}$. Calculate its volume "
                f"(in $\\text{{{unit}}}^3$). Use the $\\pi$ key on your calculator and round "
                f"your final answer to $2$ decimal places. Enter the numeric value only."
            )
        else:
            noun = str(params["noun"])
            prompt = (
                f"A {noun} has internal radius $r = {r_s}\\text{{ {unit}}}$ and height "
                f"$h = {h_s}\\text{{ {unit}}}$. Calculate its volume (in $\\text{{{unit}}}^3$). "
                f"Use the $\\pi$ key on your calculator and round your final answer to $2$ "
                f"decimal places. Enter the numeric value only."
            )
        steps = [
            "$V = \\pi r^2 h$",
            f"$V = \\pi({r_s})^2({h_s})$",
            f"$V = {format_sa_latex(coeff)}\\pi$",
            f"$V \\approx {ans_ltx}\\text{{ {unit}}}^3$",
        ]
        mc_options, correct_opt = build_numeric_mc_options(
            ans_dec,
            [
                to_dec(params["trap_no_square_r"]),
                to_dec(params["trap_curved_sa"]),
                _round2(Decimal("2") * _PI_DEC * r_d * r_d + Decimal("2") * _PI_DEC * r_d * h_d),
            ],
            rng,
            unit_latex=f"\\text{{ {unit}}}^3",
            decimals=2,
            strip_trailing_zeros=False,
        )
        misconceptions = {
            format_sa_canonical(params["trap_no_square_r"], decimals=2, strip_trailing_zeros=False): (
                "Remember to square the radius $r$ in $V = \\pi r^2 h$ (do not compute $\\pi rh$)."
            ),
            format_sa_canonical(params["trap_curved_sa"], decimals=2, strip_trailing_zeros=False): (
                "Use the volume formula $V = \\pi r^2 h$, not curved surface area $2\\pi rh$."
            ),
        }
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex="Use $V = \\pi r^2 h$ (circular base area $\\pi r^2$ multiplied by height $h$).",
                expected_sub_answer_exprs=[canon],
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex=f"Square $r = {r_s}$ first, multiply by $h = {h_s}$ and calculator $\\pi$, then round to $2$ decimal places.",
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

    if task_id == "cyl_vol_from_diameter":
        d_d, r_d, h_d = params["d_dec"], params["r_dec"], params["h_dec"]
        unit = params["unit"]
        d_s, r_s, h_s = format_sa_latex(d_d), format_sa_latex(r_d), format_sa_latex(h_d)
        canon = format_sa_canonical(ans_dec, decimals=2, strip_trailing_zeros=False)
        ans_ltx = format_sa_latex(ans_dec, decimals=2, strip_trailing_zeros=False)
        coeff = r_d * r_d * h_d
        diagram = build_cylinder_diagram(
            f"d = {format_sa_dim(d_d, unit)}",
            f"h = {format_sa_dim(h_d, unit)}",
            variant="closed",
            use_diameter=True,
        )
        prompt = (
            f"A right circular cylinder has diameter $d = {d_s}\\text{{ {unit}}}$ and height "
            f"$h = {h_s}\\text{{ {unit}}}$. Calculate its volume (in $\\text{{{unit}}}^3$). "
            f"Use the $\\pi$ key on your calculator and round your final answer to $2$ decimal "
            f"places. Enter the numeric value only."
        )
        steps = [
            f"$r = \\dfrac{{{d_s}}}{{2}}$",
            f"$r = {r_s}\\text{{ {unit}}}$",
            f"$V = \\pi({r_s})^2({h_s})$",
            f"$V = {format_sa_latex(coeff)}\\pi$",
            f"$V \\approx {ans_ltx}\\text{{ {unit}}}^3$",
        ]
        mc_options, correct_opt = build_numeric_mc_options(
            ans_dec,
            [
                to_dec(params["trap_diam_as_r"]),
                to_dec(params["trap_no_square_r"]),
                to_dec(params["trap_curved_sa"]),
            ],
            rng,
            unit_latex=f"\\text{{ {unit}}}^3",
            decimals=2,
            strip_trailing_zeros=False,
        )
        misconceptions = {
            format_sa_canonical(params["trap_diam_as_r"], decimals=2, strip_trailing_zeros=False): (
                "The diagram gives the diameter $d$; halve it first ($r = d \\div 2$) before squaring."
            ),
            format_sa_canonical(params["trap_no_square_r"], decimals=2, strip_trailing_zeros=False): (
                "Remember to square the radius in $V = \\pi r^2 h$."
            ),
            format_sa_canonical(params["trap_curved_sa"], decimals=2, strip_trailing_zeros=False): (
                "Use volume $V = \\pi r^2 h$, not curved surface area $2\\pi rh$."
            ),
        }
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex=f"Convert diameter $d = {d_s}\\text{{ {unit}}}$ to radius first: $r = d \\div 2$.",
                expected_sub_answer_exprs=[canon],
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex=f"Substitute $r = {r_s}$ and $h = {h_s}$ into $V = \\pi r^2 h$ and round to $2$ decimal places.",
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

    if task_id == "cyl_vol_mixed_units":
        use_d = bool(params["use_diameter"])
        d_d, r_d, h_d = params["d_dec"], params["r_dec"], params["h_dec"]
        d_raw, r_raw, h_raw = params["d_raw_dec"], params["r_raw_dec"], params["h_raw_dec"]
        dim_u, h_u, unit = params["dim_u"], params["h_u"], params["unit"]
        which_raw = params["which_raw"]
        r_s, h_s = format_sa_latex(r_d), format_sa_latex(h_d)
        canon = format_sa_canonical(ans_dec, decimals=2, strip_trailing_zeros=False)
        ans_ltx = format_sa_latex(ans_dec, decimals=2, strip_trailing_zeros=False)
        dim_lbl = (
            f"d = {format_sa_dim(d_raw, dim_u)}" if use_d else f"r = {format_sa_dim(r_raw, dim_u)}"
        )
        diagram = build_cylinder_diagram(
            dim_lbl,
            f"h = {format_sa_dim(h_raw, h_u)}",
            variant="closed",
            use_diameter=use_d,
        )
        given_dim = (
            f"diameter $d = {format_sa_latex(d_raw)}\\text{{ {dim_u}}}$"
            if use_d
            else f"radius $r = {format_sa_latex(r_raw)}\\text{{ {dim_u}}}$"
        )
        prompt = (
            f"A right circular cylinder has {given_dim} and height "
            f"$h = {format_sa_latex(h_raw)}\\text{{ {h_u}}}$. Convert all measurements to "
            f"$\\text{{{unit}}}$ first, then calculate its volume (in $\\text{{{unit}}}^3$). "
            f"Use the $\\pi$ key on your calculator and round your final answer to $2$ decimal "
            f"places. Enter the numeric value only."
        )
        steps: list[str] = []
        if which_raw == "d":
            steps.append(unit_conversion_step_latex(d_raw, dim_u, d_d, unit))
        elif which_raw == "r":
            steps.append(unit_conversion_step_latex(r_raw, dim_u, r_d, unit))
        else:
            steps.append(unit_conversion_step_latex(h_raw, h_u, h_d, unit))
        if use_d:
            steps.append(f"$r = \\dfrac{{{format_sa_latex(d_d)}}}{{2}}$")
            steps.append(f"$r = {r_s}\\text{{ {unit}}}$")
        coeff = r_d * r_d * h_d
        steps.extend(
            [
                f"$V = \\pi({r_s})^2({h_s})$",
                f"$V = {format_sa_latex(coeff)}\\pi$",
                f"$V \\approx {ans_ltx}\\text{{ {unit}}}^3$",
            ]
        )
        mc_options, correct_opt = build_numeric_mc_options(
            ans_dec,
            [
                to_dec(params["trap_diam_as_r"] if use_d else params["trap_no_square_r"]),
                to_dec(params["trap_curved_sa"]),
                _round2(ans_dec * Decimal("10")),
            ],
            rng,
            unit_latex=f"\\text{{ {unit}}}^3",
            decimals=2,
            strip_trailing_zeros=False,
        )
        misconceptions = {
            format_sa_canonical(params["trap_no_square_r"], decimals=2, strip_trailing_zeros=False): (
                "Square the radius $r$ in $V = \\pi r^2 h$."
            ),
            format_sa_canonical(params["trap_curved_sa"], decimals=2, strip_trailing_zeros=False): (
                "Use volume $V = \\pi r^2 h$, not curved surface area $2\\pi rh$."
            ),
        }
        if use_d:
            misconceptions[
                format_sa_canonical(params["trap_diam_as_r"], decimals=2, strip_trailing_zeros=False)
            ] = "Halve the diameter first ($r = d \\div 2$) after converting units."
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex=f"Convert both dimensions into $\\text{{{unit}}}$ first ($10\\text{{ mm}} = 1\\text{{ cm}}$; $100\\text{{ cm}} = 1\\text{{ m}}$).",
                expected_sub_answer_exprs=[canon],
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex=f"Use $r = {r_s}\\text{{ {unit}}}$ and $h = {h_s}\\text{{ {unit}}}$ in $V = \\pi r^2 h$, then round to $2$ decimal places.",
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

    if task_id == "cyl_capacity_cm3_to_ml_or_litres":
        to_litres = params["sub_variant"] == "to_litres"
        use_d = bool(params["use_diameter"])
        d_d, r_d, h_d = params["d_dec"], params["r_dec"], params["h_dec"]
        d_s, r_s, h_s = format_sa_latex(d_d), format_sa_latex(r_d), format_sa_latex(h_d)
        noun = str(params["noun"])
        canon = format_sa_canonical(ans_dec, decimals=2, strip_trailing_zeros=False)
        ans_ltx = format_sa_latex(ans_dec, decimals=2, strip_trailing_zeros=False)
        dim_lbl = f"d = {format_sa_dim(d_d, 'cm')}" if use_d else f"r = {format_sa_dim(r_d, 'cm')}"
        diagram = build_cylinder_diagram(
            dim_lbl,
            f"h = {format_sa_dim(h_d, 'cm')}",
            variant="open_top",
            use_diameter=use_d,
        )
        given_dim = f"diameter $d = {d_s}\\text{{ cm}}$" if use_d else f"radius $r = {r_s}\\text{{ cm}}$"
        tgt_unit_word = "litres" if to_litres else "$\\text{ml}$"
        conv_note = (
            "($1\\ 000\\text{ cm}^3 = 1\\text{ litre}$)"
            if to_litres
            else "($1\\text{ cm}^3 = 1\\text{ ml}$)"
        )
        prompt = (
            f"A {noun} has internal {given_dim} and height $h = {h_s}\\text{{ cm}}$. "
            f"Calculate its liquid capacity in {tgt_unit_word} {conv_note}. "
            f"Use the $\\pi$ key on your calculator, keep full precision until the end, and round "
            f"your final answer to $2$ decimal places. Enter the numeric value only."
        )
        steps = []
        if use_d:
            steps.append(f"$r = \\dfrac{{{d_s}}}{{2}}$")
            steps.append(f"$r = {r_s}\\text{{ cm}}$")
        coeff = r_d * r_d * h_d
        coeff_s = format_sa_latex(coeff)
        steps.append(f"$V = \\pi({r_s})^2({h_s})$")
        if to_litres:
            steps.append(f"$V = {coeff_s}\\pi\\text{{ cm}}^3$")
            steps.append(f"$\\text{{Capacity}} = \\dfrac{{{coeff_s}\\pi}}{{1\\ 000}}$")
            steps.append(f"$\\text{{Capacity}} \\approx {ans_ltx}\\text{{ litres}}$")
            unit_mc = "litres"
        else:
            steps.append(f"$\\text{{Capacity}} = {coeff_s}\\pi$")
            steps.append(f"$\\text{{Capacity}} \\approx {ans_ltx}\\text{{ ml}}$")
            unit_mc = "ml"
        mc_options, correct_opt = build_numeric_mc_options(
            ans_dec,
            [
                to_dec(params["trap_off_by_1000"]),
                to_dec(params["trap_no_square_r"]),
                to_dec(params["trap_diam_as_r"] if use_d else params["trap_curved_sa"]),
            ],
            rng,
            unit_latex=unit_mc,
            decimals=2,
            strip_trailing_zeros=False,
        )
        misconceptions = {
            format_sa_canonical(params["trap_off_by_1000"], decimals=2, strip_trailing_zeros=False): (
                "Check the factor of $1\\ 000$: $1\\text{ cm}^3 = 1\\text{ ml}$ and $1\\ 000\\text{ cm}^3 = 1\\text{ litre}$."
            ),
            format_sa_canonical(params["trap_no_square_r"], decimals=2, strip_trailing_zeros=False): (
                "Remember to square the radius in $V = \\pi r^2 h$."
            ),
        }
        if use_d:
            misconceptions[
                format_sa_canonical(params["trap_diam_as_r"], decimals=2, strip_trailing_zeros=False)
            ] = "Halve the diameter first ($r = d \\div 2$) before substituting into $V = \\pi r^2 h$."
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex="First calculate the volume in $\\text{cm}^3$ using $V = \\pi r^2 h$ with full calculator $\\pi$ precision.",
                expected_sub_answer_exprs=[canon],
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex=(
                    "Divide your unrounded $\\text{cm}^3$ volume by $1\\ 000$ to convert to litres, then round to $2$ decimal places."
                    if to_litres
                    else "Because $1\\text{ cm}^3 = 1\\text{ ml}$, the volume in $\\text{cm}^3$ equals the capacity in $\\text{ml}$."
                ),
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

    if task_id == "cyl_capacity_m3_to_litres":
        use_d = bool(params["use_diameter"])
        d_d, r_d, h_d = params["d_dec"], params["r_dec"], params["h_dec"]
        d_s, r_s, h_s = format_sa_latex(d_d), format_sa_latex(r_d), format_sa_latex(h_d)
        noun = str(params["noun"])
        canon = format_sa_canonical(ans_dec, decimals=2, strip_trailing_zeros=False)
        ans_ltx = format_sa_latex(ans_dec, decimals=2, strip_trailing_zeros=False)
        v_m3_disp = format_sa_latex(_round2(params["v_m3_dec"]), decimals=2, strip_trailing_zeros=False)
        dim_lbl = f"d = {format_sa_dim(d_d, 'm')}" if use_d else f"r = {format_sa_dim(r_d, 'm')}"
        diagram = build_cylinder_diagram(
            dim_lbl,
            f"h = {format_sa_dim(h_d, 'm')}",
            variant="closed",
            use_diameter=use_d,
        )
        given_dim = f"diameter $d = {d_s}\\text{{ m}}$" if use_d else f"radius $r = {r_s}\\text{{ m}}$"
        prompt = (
            f"A {noun} has internal {given_dim} and height $h = {h_s}\\text{{ m}}$. "
            f"Calculate its full capacity in litres ($1\\text{{ m}}^3 = 1\\ 000\\text{{ litres}}$). "
            f"Use the $\\pi$ key on your calculator, keep full precision until the final step, "
            f"and round your final answer to $2$ decimal places. Enter the numeric value only."
        )
        steps = []
        if use_d:
            steps.append(f"$r = \\dfrac{{{d_s}}}{{2}}$")
            steps.append(f"$r = {r_s}\\text{{ m}}$")
        coeff_s = format_sa_latex(r_d * r_d * h_d)
        steps.extend(
            [
                f"$V = \\pi({r_s})^2({h_s})$",
                f"$V \\approx {v_m3_disp}\\text{{ m}}^3$",
                f"$\\text{{Capacity}} = {coeff_s}\\pi \\times 1\\ 000$",
                f"$\\text{{Capacity}} \\approx {ans_ltx}\\text{{ litres}}$",
            ]
        )
        mc_options, correct_opt = build_numeric_mc_options(
            ans_dec,
            [
                to_dec(params["trap_off_by_1000"]),
                to_dec(params["trap_no_square_r"]),
                to_dec(params["trap_diam_as_r"] if use_d else params["trap_curved_sa"]),
            ],
            rng,
            unit_latex="litres",
            decimals=2,
            strip_trailing_zeros=False,
        )
        misconceptions = {
            format_sa_canonical(params["trap_off_by_1000"], decimals=2, strip_trailing_zeros=False): (
                "Remember to multiply $\\text{m}^3$ by $1\\ 000$ to convert to litres ($1\\text{ m}^3 = 1\\ 000\\text{ litres}$)."
            ),
            format_sa_canonical(params["trap_no_square_r"], decimals=2, strip_trailing_zeros=False): (
                "Square the radius $r$ in $V = \\pi r^2 h$ before converting to litres."
            ),
        }
        if use_d:
            misconceptions[
                format_sa_canonical(params["trap_diam_as_r"], decimals=2, strip_trailing_zeros=False)
            ] = "Halve the diameter first ($r = d \\div 2$) before substituting into $V = \\pi r^2 h$."
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex="First calculate the volume in $\\text{m}^3$ using $V = \\pi r^2 h$ (halve $d$ first if diameter is given).",
                expected_sub_answer_exprs=[canon],
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex="Multiply your unrounded $\\text{m}^3$ volume by $1\\ 000$ ($1\\text{ m}^3 = 1\\ 000\\text{ litres}$) and round to $2$ decimal places.",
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

    if task_id == "cyl_vol_reverse_height_or_radius":
        sv = params["sub_variant"]
        unit = params["unit"]
        v_g: Decimal = params["v_given_dec"]
        v_s = format_sa_latex(v_g, decimals=2, strip_trailing_zeros=False)
        canon = format_sa_canonical(ans_dec, decimals=2, strip_trailing_zeros=True)
        ans_ltx = format_sa_latex(ans_dec, decimals=2, strip_trailing_zeros=True)

        if sv == "reverse_radius":
            r_d, h_d = params["r_dec"], params["h_dec"]
            h_s = format_sa_latex(h_d)
            r_sq_s = format_sa_latex(r_d * r_d)
            diagram = build_cylinder_diagram(
                "r = ?",
                f"h = {format_sa_dim(h_d, unit)}",
                variant="closed",
                use_diameter=False,
            )
            prompt = (
                f"A right circular cylinder has volume $V = {v_s}\\text{{ {unit}}}^3$ and height "
                f"$h = {h_s}\\text{{ {unit}}}$. Calculate its base radius $r$ "
                f"(in $\\text{{{unit}}}$). Use the $\\pi$ key on your calculator and round your "
                f"final answer to $2$ decimal places. Enter the numeric value only."
            )
            steps = [
                "$V = \\pi r^2 h$",
                f"$r^2 = \\dfrac{{{v_s}}}{{\\pi({h_s})}}$",
                f"$r^2 = {r_sq_s}$",
                f"$r = \\sqrt{{{r_sq_s}}}$",
                f"$r = {ans_ltx}\\text{{ {unit}}}$",
            ]
            mc_options, correct_opt = build_numeric_mc_options(
                r_d,
                [to_dec(params["trap_no_square_r"]), to_dec(params["trap_curved_sa"]), r_d * Decimal("2")],
                rng,
                unit_latex=unit,
                decimals=2,
                strip_trailing_zeros=True,
            )
            misconceptions = {
                format_sa_canonical(params["trap_no_square_r"], decimals=2, strip_trailing_zeros=True): (
                    "That value is $r^2$; take the positive square root ($\\sqrt{r^2}$) to find radius $r$."
                ),
                format_sa_canonical(params["trap_curved_sa"], decimals=2, strip_trailing_zeros=True): (
                    "Use $V = \\pi r^2 h$ (divide by $\\pi h$ and take the square root), not $2\\pi rh$."
                ),
            }
            socratic = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"First isolate $r^2$: divide $V = {v_s}$ by $(\\pi \\times {h_s})$ in brackets.",
                    expected_sub_answer_exprs=[canon],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex="Take the positive square root of $r^2$ to find radius $r$.",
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

        # reverse_height
        use_d = bool(params["use_diameter"])
        d_d, r_d, h_d = params["d_dec"], params["r_dec"], params["h_dec"]
        d_s, r_s = format_sa_latex(d_d), format_sa_latex(r_d)
        dim_lbl = f"d = {format_sa_dim(d_d, unit)}" if use_d else f"r = {format_sa_dim(r_d, unit)}"
        diagram = build_cylinder_diagram(dim_lbl, "h = ?", variant="closed", use_diameter=use_d)
        given_dim = (
            f"diameter $d = {d_s}\\text{{ {unit}}}$" if use_d else f"radius $r = {r_s}\\text{{ {unit}}}$"
        )
        prompt = (
            f"A right circular cylinder has volume $V = {v_s}\\text{{ {unit}}}^3$ and {given_dim}. "
            f"Calculate its height $h$ (in $\\text{{{unit}}}$). Use the $\\pi$ key on your "
            f"calculator and round your final answer to $2$ decimal places. "
            f"Enter the numeric value only."
        )
        steps = []
        if use_d:
            steps.append(f"$r = \\dfrac{{{d_s}}}{{2}}$")
            steps.append(f"$r = {r_s}\\text{{ {unit}}}$")
        r_sq_s = format_sa_latex(r_d * r_d)
        steps.extend(
            [
                "$V = \\pi r^2 h$",
                f"$h = \\dfrac{{{v_s}}}{{{r_sq_s}\\pi}}$",
                f"$h = {ans_ltx}\\text{{ {unit}}}$",
            ]
        )
        mc_options, correct_opt = build_numeric_mc_options(
            h_d,
            [
                to_dec(params["trap_no_square_r"]),
                to_dec(params["trap_curved_sa"]),
                to_dec(params["trap_diam_as_r"] if use_d else h_d + Decimal("4")),
            ],
            rng,
            unit_latex=unit,
            decimals=2,
            strip_trailing_zeros=True,
        )
        misconceptions = {
            format_sa_canonical(params["trap_no_square_r"], decimals=2, strip_trailing_zeros=True): (
                "Divide by $(\\pi r^2)$ with $r$ squared, not just $(\\pi r)$."
            ),
            format_sa_canonical(params["trap_curved_sa"], decimals=2, strip_trailing_zeros=True): (
                "Divide volume by $(\\pi r^2)$, not curved-surface factor $(2\\pi r)$."
            ),
        }
        if use_d:
            misconceptions[
                format_sa_canonical(params["trap_diam_as_r"], decimals=2, strip_trailing_zeros=True)
            ] = "Halve the diameter first ($r = d \\div 2$) before dividing by $(\\pi r^2)$."
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex="Rearrange $V = \\pi r^2 h$ to isolate height: $h = \\dfrac{V}{\\pi r^2}$ (halve $d$ first if diameter is given).",
                expected_sub_answer_exprs=[canon],
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex=f"Compute $\\dfrac{{{v_s}}}{{\\pi \\times ({r_s})^2}}$ using brackets around the denominator.",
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

    # cyl_vol_partial_fill_tank
    sv = params["sub_variant"]
    r_d, h_d = params["r_dec"], params["h_dec"]
    r_s, h_s = format_sa_latex(r_d), format_sa_latex(h_d)
    noun = str(params["noun"])
    canon = format_sa_canonical(ans_dec, decimals=2, strip_trailing_zeros=False)
    ans_ltx = format_sa_latex(ans_dec, decimals=2, strip_trailing_zeros=False)
    v_wm3_disp = format_sa_latex(_round2(params["v_water_m3_dec"]), decimals=2, strip_trailing_zeros=False)
    diagram = build_cylinder_diagram(
        f"r = {format_sa_dim(r_d, 'm')}",
        f"h = {format_sa_dim(h_d, 'm')}",
        variant="open_top",
        use_diameter=False,
    )

    if sv == "fraction":
        f_ltx = str(params["f_ltx"])
        prompt = (
            f"A {noun} has internal radius $r = {r_s}\\text{{ m}}$ and height "
            f"$h = {h_s}\\text{{ m}}$. The tank is currently ${f_ltx}$ full of water. "
            f"Calculate the volume of water in the tank in litres "
            f"($1\\text{{ m}}^3 = 1\\ 000\\text{{ litres}}$). Use the $\\pi$ key on your "
            f"calculator, keep full precision until the end, and round your final answer to "
            f"$2$ decimal places. Enter the numeric value only."
        )
        base_coeff = r_d * r_d * h_d
        steps = [
            f"$V_{{\\text{{water}}}} = {f_ltx} \\times \\pi({r_s})^2({h_s})$",
            f"$V_{{\\text{{water}}}} \\approx {v_wm3_disp}\\text{{ m}}^3$",
            f"$\\text{{Water}} = {f_ltx} \\times {format_sa_latex(base_coeff)}\\pi \\times 1\\ 000$",
            f"$\\text{{Water}} \\approx {ans_ltx}\\text{{ litres}}$",
        ]
        h1 = f"Multiply the full tank volume $\\pi r^2 h$ by the fill fraction ${f_ltx}$ in $\\text{{m}}^3$."
    else:
        gap_d: Decimal = params["gap_dec"]
        h_w: Decimal = params["h_water_dec"]
        gap_s, hw_s = format_sa_latex(gap_d), format_sa_latex(h_w)
        prompt = (
            f"A {noun} has internal radius $r = {r_s}\\text{{ m}}$ and total height "
            f"$h = {h_s}\\text{{ m}}$. Water fills the tank up to ${gap_s}\\text{{ m}}$ below "
            f"the top rim. Calculate the volume of water in the tank in litres "
            f"($1\\text{{ m}}^3 = 1\\ 000\\text{{ litres}}$). Use the $\\pi$ key on your "
            f"calculator, keep full precision until the end, and round your final answer to "
            f"$2$ decimal places. Enter the numeric value only."
        )
        w_coeff = r_d * r_d * h_w
        steps = [
            f"$h_{{\\text{{water}}}} = {h_s} - {gap_s}$",
            f"$h_{{\\text{{water}}}} = {hw_s}\\text{{ m}}$",
            f"$V_{{\\text{{water}}}} = \\pi({r_s})^2({hw_s})$",
            f"$\\text{{Water}} = {format_sa_latex(w_coeff)}\\pi \\times 1\\ 000$",
            f"$\\text{{Water}} \\approx {ans_ltx}\\text{{ litres}}$",
        ]
        h1 = f"First find the actual water depth: $h_{{\\text{{water}}}} = {h_s} - {gap_s}$."

    mc_options, correct_opt = build_numeric_mc_options(
        ans_dec,
        [
            to_dec(params["trap_off_by_1000"]),
            to_dec(params["trap_no_square_r"]),
            _round2(_PI_DEC * r_d * r_d * h_d * _THOUSAND),
        ],
        rng,
        unit_latex="litres",
        decimals=2,
        strip_trailing_zeros=False,
    )
    misconceptions = {
        format_sa_canonical(params["trap_off_by_1000"], decimals=2, strip_trailing_zeros=False): (
            "Multiply the water volume in $\\text{m}^3$ by $1\\ 000$ to convert to litres."
        ),
        format_sa_canonical(params["trap_no_square_r"], decimals=2, strip_trailing_zeros=False): (
            "Remember to square the radius $r$ in $V = \\pi r^2 h$."
        ),
    }
    socratic = [
        SocraticStepServerOnly(step_index=0, hint_sa_latex=h1, expected_sub_answer_exprs=[canon]),
        SocraticStepServerOnly(
            step_index=1,
            hint_sa_latex="Multiply the unrounded water volume in $\\text{m}^3$ by $1\\ 000$ to get litres, then round to $2$ decimal places.",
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
    we_rng: random.Random,
    spec_title: str,
) -> InteractiveWorkedExample:
    we_rendered = _render_problem(task_id, we_params, we_rng)
    canon = we_rendered["target_list"][0]
    steps = we_rendered["steps"][:-1]
    if task_id == "cyl_vol_reverse_height_or_radius":
        if we_params["sub_variant"] == "reverse_radius":
            sym = "r"
            labels = [
                "Write the cylinder volume formula",
                "Divide volume by $(\\pi h)$ in brackets to isolate $r^2$",
                "Evaluate $r^2$ with calculator $\\pi$",
                "Take the positive square root to find radius $r$",
            ][: len(steps)]
        else:
            sym = "h"
            labels = [
                "Convert diameter to radius first" if we_params["use_diameter"] else "Write the cylinder volume formula",
                "Record the radius $r$" if we_params["use_diameter"] else "Divide volume by $(\\pi r^2)$ in brackets to isolate $h$",
                "Write the cylinder volume formula",
                "Divide volume by $(\\pi r^2)$ in brackets to isolate $h$",
            ][: len(steps)]
    elif task_id in ("cyl_capacity_cm3_to_ml_or_litres", "cyl_capacity_m3_to_litres"):
        sym = "\\text{Capacity}"
        labels = [
            "Prepare radius $r$ and substitute into $V = \\pi r^2 h$",
            "Keep full calculator precision for the cubic volume",
            "Convert cubic units to the required liquid capacity unit",
            "Apply the exact factor of $1\\ 000$ before rounding",
            "Apply the exact factor of $1\\ 000$ before rounding",
        ][: len(steps)]
    elif task_id == "cyl_vol_partial_fill_tank":
        sym = "\\text{Water}"
        labels = [
            "Find the water depth or apply the filled fraction",
            "Calculate the water volume in $\\text{m}^3$ with full $\\pi$ precision",
            "Multiply the unrounded $\\text{m}^3$ volume by $1\\ 000$ to get litres",
            "Multiply the unrounded $\\text{m}^3$ volume by $1\\ 000$ to get litres",
        ][: len(steps)]
    else:
        sym = "V"
        labels = [
            "Convert mixed units or halve diameter to find radius $r$",
            "Prepare the radius $r$ in matching units",
            "Write the radius in matching units",
            "Substitute $r$ and $h$ into $V = \\pi r^2 h$",
            "Simplify the exact multiple of $\\pi$ before rounding to $2$ decimal places",
            "Evaluate with calculator $\\pi$ and round to $2$ decimal places",
        ][: len(steps)]

    return build_geometry_worked_example(
        rule_summary_sa_latex=_RULE_SUMMARY_BY_KP[kp_level],
        example_prompt_sa_latex=we_rendered["prompt"],
        solution_steps=steps,
        step_labels=labels,
        step_highlight_ids=[None] * len(steps),
        faded_step_prompt_latex=f"${sym} = \\square$",
        faded_step_canonical_answer=canon,
        notebook_title=spec_title,
        diagram_spec=we_rendered["diagram"],
    )


def _sample_distinct_we_params(
    task_id: str,
    sub_variant: str | None,
    kp_level: int,
    seed: int | None,
    occ: int,
    active_ans: str,
) -> tuple[dict[str, Any], random.Random]:
    base_seed = seed if seed is not None else 1
    strip_z = task_id == "cyl_vol_reverse_height_or_radius"
    for attempt in range(1, 35):
        cand_seed = base_seed + attempt * 7 + 5
        cand_rng = make_rng(NODE_ID, kp_level, cand_seed, salt=700 + attempt)
        cand = _sample_params(task_id, sub_variant, cand_seed, cand_rng, occ=occ + attempt)
        cand_ans = format_sa_canonical(cand["ans_dec"], decimals=2, strip_trailing_zeros=strip_z)
        if cand_ans != active_ans:
            return cand, cand_rng
    fb_seed = base_seed + 97
    fb_rng = make_rng(NODE_ID, kp_level, fb_seed, salt=999)
    return _sample_params(task_id, sub_variant, fb_seed, fb_rng, occ=occ + 5), fb_rng


@register_node_generator(NODE_ID)
class CylinderVolumeCapacityGenerator(QuestionGenerator):
    """Atomic micro-generator for gr9_mea_007: Volume and Capacity of a Right Cylinder."""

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
        rendered = _render_problem(task_id, params, rng)

        active_ans = rendered["target_list"][0]
        we_params, we_rng = _sample_distinct_we_params(
            task_id, sub_variant, kp_level, seed, occ, active_ans
        )
        worked_example = _build_worked_example(
            task_id, kp_level, we_params, we_rng, str(spec["title"])
        )

        seed_params_safe: dict[str, Any] = {}
        for k, v in params.items():
            if k.endswith("_dec"):
                continue
            seed_params_safe[k] = float(v) if isinstance(v, Decimal) else v

        misconceptions = sanitize_geometry_misconceptions(
            rendered["misconceptions"],
            canonical_expr_strings=rendered["target_list"],
            socratic_steps=rendered["socratic"],
            fallback_base=max(10, int(params["ans_dec"])),
            fallback_msg="Check radius vs diameter, square r in V = pi r^2 h, and check any factor-of-1 000 capacity conversion.",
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
