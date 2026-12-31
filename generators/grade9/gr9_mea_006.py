"""Standalone micro-generator for gr9_mea_006: Surface Area of a Right Cylinder."""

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
from generators.grade9._solids import (
    build_cylinder_diagram,
    build_cylinder_net_diagram,
    format_sa_dim,
)

NODE_ID = "gr9_mea_006"
_PI_DEC = Decimal(str(math.pi))

_RULE_SUMMARY_BY_KP: dict[int, str] = {
    1: (
        "**Total Surface Area of a Closed Right Cylinder ($SA = 2\\pi r^2 + 2\\pi rh$):**\n"
        "1. A closed cylinder unfolds into **$2$ congruent circles** ($2\\pi r^2$) and **$1$ curved-surface rectangle** of length $2\\pi r$ and height $h$ ($2\\pi rh$).\n"
        "2. Keep full calculator $\\pi$ precision through every step and round only the final answer to $2$ decimal places."
    ),
    2: (
        "**Diameter Inputs and Curved Surface Area Only:**\n"
        "1. When given **diameter** $d$, always halve it first ($r = d \\div 2$) before substituting.\n"
        "2. For a **curved lateral face or paper label** only (no circular ends), use $A_{\\text{curved}} = 2\\pi rh$."
    ),
    3: (
        "**Open-Top Cylinders and Hollow Tubes:**\n"
        "1. An **open-top** cylinder (tin, vase, or bucket without a lid) has only **$1$ circular base**: $SA = \\pi r^2 + 2\\pi rh$.\n"
        "2. A **hollow pipe or tube** open at both ends has **$0$ circular bases**: $SA = 2\\pi rh$."
    ),
    4: (
        "**Reverse-Solving Height, Mixed Units, and Real-World Costs:**\n"
        "1. Given curved surface area and radius (or diameter), solve $h = \\dfrac{A_{\\text{curved}}}{2\\pi r}$ using brackets around $(2\\pi r)$.\n"
        "2. Convert mixed units ($\\text{cm} \\leftrightarrow \\text{m}$) before substituting into $SA$, and multiply by the cost rate per $\\text{m}^2$ last."
    ),
}

_TIER_SLOTS: dict[int, list[tuple[str, str | None]]] = {
    1: [
        ("cyl_sa_closed_radius", None),
        ("cyl_sa_closed_radius_net", None),
    ],
    2: [
        ("cyl_sa_closed_diameter", None),
        ("cyl_sa_curved_lateral", "radius"),
        ("cyl_sa_closed_diameter", None),
        ("cyl_sa_curved_lateral", "diameter"),
    ],
    3: [
        ("cyl_sa_open_top", "radius"),
        ("cyl_sa_hollow_tube", "radius"),
        ("cyl_sa_open_top", "diameter"),
        ("cyl_sa_hollow_tube", "diameter"),
    ],
    4: [
        ("cyl_sa_reverse_height", "radius"),
        ("cyl_sa_mixed_units_and_cost", "mixed_units"),
        ("cyl_sa_reverse_height", "diameter"),
        ("cyl_sa_mixed_units_and_cost", "paint_cost"),
    ],
}


def _round2(val: Decimal) -> Decimal:
    return val.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


# ---------------------------------------------------------------------------
# Strict Anti-Spoiler Disjointness vs blueprints/gr9_mea_006/lesson.md
# lesson.md Worked Examples & Watch Out reserve:
#   r in {4, 5, 6, 7, 9} (exact integers), d in {8, 10, 12, 14, 18}, h in {11, 13, 15, 17, 18, 19}
# ---------------------------------------------------------------------------

_LESSON_FORBIDDEN_R: frozenset[Decimal] = frozenset(
    {Decimal("4"), Decimal("5"), Decimal("6"), Decimal("7"), Decimal("9")}
)
_LESSON_FORBIDDEN_D: frozenset[Decimal] = frozenset(
    {Decimal("8"), Decimal("10"), Decimal("12"), Decimal("14"), Decimal("18")}
)
_LESSON_FORBIDDEN_H: frozenset[Decimal] = frozenset(
    {
        Decimal("11"),
        Decimal("13"),
        Decimal("15"),
        Decimal("17"),
        Decimal("18"),
        Decimal("19"),
    }
)

# KP 1a: Closed cylinder from radius (r, h, unit)
_KP1_CLOSED_R_POOL: tuple[tuple[Decimal, Decimal, str], ...] = (
    (Decimal("3"), Decimal("10"), "cm"),
    (Decimal("8"), Decimal("12"), "cm"),
    (Decimal("10"), Decimal("14"), "cm"),
    (Decimal("11"), Decimal("16"), "cm"),
    (Decimal("12"), Decimal("20"), "cm"),
    (Decimal("3.5"), Decimal("10"), "cm"),
    (Decimal("4.5"), Decimal("12"), "cm"),
    (Decimal("6.5"), Decimal("14"), "cm"),
    (Decimal("7.5"), Decimal("16"), "cm"),
    (Decimal("8.5"), Decimal("20"), "m"),
    (Decimal("13"), Decimal("22"), "cm"),
    (Decimal("14"), Decimal("24"), "cm"),
    (Decimal("15"), Decimal("25"), "mm"),
    (Decimal("16"), Decimal("26"), "mm"),
    (Decimal("2.5"), Decimal("9"), "m"),
    (Decimal("5.5"), Decimal("12"), "cm"),
)

# KP 1b: Closed cylinder via 2D net (r, h, unit)
_KP1_NET_R_POOL: tuple[tuple[Decimal, Decimal, str], ...] = (
    (Decimal("3"), Decimal("12"), "cm"),
    (Decimal("8"), Decimal("14"), "cm"),
    (Decimal("10"), Decimal("16"), "cm"),
    (Decimal("11"), Decimal("20"), "cm"),
    (Decimal("12"), Decimal("22"), "cm"),
    (Decimal("3.5"), Decimal("14"), "cm"),
    (Decimal("4.5"), Decimal("16"), "cm"),
    (Decimal("5.5"), Decimal("20"), "cm"),
    (Decimal("6.5"), Decimal("22"), "cm"),
    (Decimal("7.5"), Decimal("24"), "m"),
    (Decimal("13"), Decimal("10"), "cm"),
    (Decimal("14"), Decimal("12"), "cm"),
    (Decimal("15"), Decimal("20"), "mm"),
    (Decimal("2.5"), Decimal("14"), "m"),
)

# KP 2a: Closed cylinder from diameter (d, h, unit) -> r = d / 2
_KP2_CLOSED_D_POOL: tuple[tuple[Decimal, Decimal, str], ...] = (
    (Decimal("6"), Decimal("10"), "cm"),
    (Decimal("16"), Decimal("12"), "cm"),
    (Decimal("20"), Decimal("14"), "cm"),
    (Decimal("22"), Decimal("16"), "cm"),
    (Decimal("24"), Decimal("20"), "cm"),
    (Decimal("26"), Decimal("22"), "cm"),
    (Decimal("28"), Decimal("24"), "cm"),
    (Decimal("30"), Decimal("25"), "mm"),
    (Decimal("7"), Decimal("12"), "cm"),
    (Decimal("9"), Decimal("14"), "cm"),
    (Decimal("11"), Decimal("16"), "cm"),
    (Decimal("13"), Decimal("20"), "cm"),
    (Decimal("15"), Decimal("22"), "cm"),
    (Decimal("17"), Decimal("24"), "m"),
    (Decimal("19"), Decimal("26"), "cm"),
    (Decimal("5"), Decimal("14"), "m"),
)

# KP 2b: Curved surface area only — radius pool (r, h, unit, context)
_KP2_CURVED_R_POOL: tuple[tuple[Decimal, Decimal, str, str], ...] = (
    (Decimal("3"), Decimal("14"), "cm", "soup tin label"),
    (Decimal("8"), Decimal("16"), "cm", "cylindrical paint tin label"),
    (Decimal("10"), Decimal("20"), "cm", "cylindrical drum label"),
    (Decimal("11"), Decimal("22"), "cm", "cylindrical pillar sleeve"),
    (Decimal("12"), Decimal("24"), "cm", "cylindrical canister wrapper"),
    (Decimal("3.5"), Decimal("12"), "cm", "coffee tin label"),
    (Decimal("4.5"), Decimal("16"), "cm", "jam jar label"),
    (Decimal("5.5"), Decimal("20"), "cm", "cylindrical lamp shade"),
    (Decimal("6.5"), Decimal("22"), "cm", "cylindrical food tin label"),
    (Decimal("7.5"), Decimal("24"), "m", "cylindrical grain silo wall"),
    (Decimal("13"), Decimal("26"), "cm", "cylindrical poster tube wrapper"),
    (Decimal("2.5"), Decimal("10"), "m", "cylindrical concrete column"),
)

# KP 2b: Curved surface area only — diameter pool (d, h, unit, context)
_KP2_CURVED_D_POOL: tuple[tuple[Decimal, Decimal, str, str], ...] = (
    (Decimal("6"), Decimal("12"), "cm", "tin can paper label"),
    (Decimal("16"), Decimal("14"), "cm", "cylindrical biscuit tin label"),
    (Decimal("20"), Decimal("16"), "cm", "cylindrical drum wrapper"),
    (Decimal("22"), Decimal("20"), "cm", "cylindrical storage bin wall"),
    (Decimal("24"), Decimal("22"), "cm", "cylindrical tower curved wall"),
    (Decimal("7"), Decimal("14"), "cm", "cylindrical spice jar label"),
    (Decimal("9"), Decimal("16"), "cm", "cylindrical oatmeal tin label"),
    (Decimal("11"), Decimal("20"), "cm", "cylindrical flask sleeve"),
    (Decimal("13"), Decimal("22"), "cm", "cylindrical canister label"),
    (Decimal("15"), Decimal("24"), "m", "cylindrical water tower wall"),
    (Decimal("26"), Decimal("28"), "mm", "cylindrical battery wrapper"),
    (Decimal("5"), Decimal("12"), "m", "cylindrical pillar curved face"),
)

# KP 3a: Open-top cylinder (val_r_or_d, h, unit, noun)
_KP3_OPEN_R_POOL: tuple[tuple[Decimal, Decimal, str, str], ...] = (
    (Decimal("3"), Decimal("16"), "cm", "open-top cylindrical cup"),
    (Decimal("8"), Decimal("20"), "cm", "open-top metal bucket"),
    (Decimal("10"), Decimal("22"), "cm", "open-top cylindrical vase"),
    (Decimal("11"), Decimal("24"), "cm", "open-top paint pot"),
    (Decimal("12"), Decimal("26"), "cm", "open-top cylindrical bin"),
    (Decimal("3.5"), Decimal("16"), "cm", "open-top ceramic mug"),
    (Decimal("4.5"), Decimal("20"), "cm", "open-top tin can"),
    (Decimal("5.5"), Decimal("22"), "cm", "open-top cylindrical planter"),
    (Decimal("6.5"), Decimal("24"), "cm", "open-top metal drum"),
    (Decimal("7.5"), Decimal("28"), "cm", "open-top cylindrical container"),
    (Decimal("13"), Decimal("30"), "cm", "open-top industrial vat"),
    (Decimal("2.5"), Decimal("12"), "m", "open-top cylindrical reservoir"),
)

_KP3_OPEN_D_POOL: tuple[tuple[Decimal, Decimal, str, str], ...] = (
    (Decimal("6"), Decimal("14"), "cm", "open-top glass tumbler"),
    (Decimal("16"), Decimal("20"), "cm", "open-top cylindrical bucket"),
    (Decimal("20"), Decimal("24"), "cm", "open-top metal drum"),
    (Decimal("22"), Decimal("26"), "cm", "open-top cylindrical tin"),
    (Decimal("24"), Decimal("28"), "cm", "open-top storage barrel"),
    (Decimal("7"), Decimal("16"), "cm", "open-top pencil holder"),
    (Decimal("9"), Decimal("20"), "cm", "open-top flower vase"),
    (Decimal("11"), Decimal("22"), "cm", "open-top cylindrical pot"),
    (Decimal("13"), Decimal("24"), "cm", "open-top steel pail"),
    (Decimal("15"), Decimal("26"), "cm", "open-top cylindrical planter"),
    (Decimal("26"), Decimal("30"), "cm", "open-top mixing tub"),
    (Decimal("5"), Decimal("14"), "m", "open-top cylindrical tank"),
)

# KP 3b: Hollow cylindrical tube open at both ends
_KP3_HOLLOW_R_POOL: tuple[tuple[Decimal, Decimal, str, str], ...] = (
    (Decimal("3"), Decimal("20"), "cm", "hollow cylindrical cardboard tube"),
    (Decimal("8"), Decimal("24"), "cm", "hollow steel drainage pipe"),
    (Decimal("10"), Decimal("26"), "cm", "hollow concrete culvert pipe"),
    (Decimal("11"), Decimal("28"), "cm", "hollow ventilation duct"),
    (Decimal("12"), Decimal("30"), "cm", "hollow cylindrical chimney sleeve"),
    (Decimal("3.5"), Decimal("22"), "cm", "hollow copper pipe"),
    (Decimal("4.5"), Decimal("24"), "cm", "hollow plastic conduit pipe"),
    (Decimal("5.5"), Decimal("26"), "cm", "hollow rolled cardboard cylinder"),
    (Decimal("6.5"), Decimal("28"), "cm", "hollow cylindrical water pipe"),
    (Decimal("7.5"), Decimal("32"), "cm", "hollow irrigation pipe"),
    (Decimal("13"), Decimal("34"), "cm", "hollow steel tunnel sleeve"),
    (Decimal("2.5"), Decimal("16"), "m", "hollow cylindrical exhaust flue"),
)

_KP3_HOLLOW_D_POOL: tuple[tuple[Decimal, Decimal, str, str], ...] = (
    (Decimal("6"), Decimal("22"), "cm", "hollow cylindrical plastic pipe"),
    (Decimal("16"), Decimal("26"), "cm", "hollow metal air duct"),
    (Decimal("20"), Decimal("28"), "cm", "hollow concrete storm pipe"),
    (Decimal("22"), Decimal("30"), "cm", "hollow steel pipe"),
    (Decimal("24"), Decimal("32"), "cm", "hollow cylindrical chimney pipe"),
    (Decimal("7"), Decimal("20"), "cm", "hollow cardboard roll"),
    (Decimal("9"), Decimal("24"), "cm", "hollow plumbing pipe"),
    (Decimal("11"), Decimal("26"), "cm", "hollow cylindrical sleeve"),
    (Decimal("13"), Decimal("28"), "cm", "hollow ventilation pipe"),
    (Decimal("15"), Decimal("30"), "cm", "hollow aluminium tube"),
    (Decimal("26"), Decimal("35"), "cm", "hollow drainage culvert"),
    (Decimal("5"), Decimal("20"), "m", "hollow steel silo pipe"),
)

# KP 4a: Reverse-solving height h given curved surface area and r (or d)
_KP4_REV_H_R_POOL: tuple[tuple[Decimal, Decimal, str], ...] = (
    (Decimal("3"), Decimal("12"), "cm"),
    (Decimal("8"), Decimal("14"), "cm"),
    (Decimal("10"), Decimal("16"), "cm"),
    (Decimal("11"), Decimal("20"), "cm"),
    (Decimal("12"), Decimal("22"), "cm"),
    (Decimal("3.5"), Decimal("14"), "cm"),
    (Decimal("4.5"), Decimal("16"), "cm"),
    (Decimal("5.5"), Decimal("20"), "cm"),
    (Decimal("6.5"), Decimal("24"), "cm"),
    (Decimal("7.5"), Decimal("26"), "m"),
    (Decimal("13"), Decimal("25"), "cm"),
    (Decimal("14"), Decimal("28"), "cm"),
)

_KP4_REV_H_D_POOL: tuple[tuple[Decimal, Decimal, str], ...] = (
    (Decimal("6"), Decimal("14"), "cm"),
    (Decimal("16"), Decimal("20"), "cm"),
    (Decimal("20"), Decimal("22"), "cm"),
    (Decimal("22"), Decimal("24"), "cm"),
    (Decimal("24"), Decimal("26"), "cm"),
    (Decimal("7"), Decimal("16"), "cm"),
    (Decimal("9"), Decimal("20"), "cm"),
    (Decimal("11"), Decimal("22"), "cm"),
    (Decimal("13"), Decimal("24"), "cm"),
    (Decimal("15"), Decimal("28"), "m"),
    (Decimal("26"), Decimal("30"), "cm"),
    (Decimal("28"), Decimal("32"), "cm"),
)

# KP 4b(i): Mixed units (r_target, h_target, raw_dim_which, raw_unit, target_unit, variant)
# Note: keep raw values strictly disjoint from lesson.md!
_KP4_MIXED_UNITS_POOL: tuple[tuple[Decimal, Decimal, str, str, str, str], ...] = (
    (Decimal("0.6"), Decimal("2.4"), "r", "cm", "m", "closed"),
    (Decimal("0.8"), Decimal("2.5"), "r", "cm", "m", "open_top"),
    (Decimal("1.2"), Decimal("3.2"), "r", "cm", "m", "closed"),
    (Decimal("1.4"), Decimal("2.6"), "r", "cm", "m", "open_top"),
    (Decimal("1.5"), Decimal("3.4"), "r", "cm", "m", "closed"),
    (Decimal("0.9"), Decimal("2.2"), "r", "cm", "m", "open_top"),
    (Decimal("8"), Decimal("1.2"), "h", "m", "cm", "closed"),
    (Decimal("10"), Decimal("1.4"), "h", "m", "cm", "open_top"),
    (Decimal("12"), Decimal("1.6"), "h", "m", "cm", "closed"),
    (Decimal("14"), Decimal("1.5"), "h", "m", "cm", "open_top"),
    (Decimal("4.5"), Decimal("20"), "r", "mm", "cm", "closed"),
    (Decimal("6.5"), Decimal("24"), "r", "mm", "cm", "open_top"),
)

# KP 4b(ii): Real-world tank paint / sheet-metal cost (r_m, h_m, rate_rand_per_m2, variant, item_desc)
_KP4_COST_POOL: tuple[tuple[Decimal, Decimal, Decimal, str, str], ...] = (
    (Decimal("1.2"), Decimal("2.4"), Decimal("45"), "closed", "closed cylindrical water tank"),
    (Decimal("1.4"), Decimal("2.8"), Decimal("50"), "open_top", "open-top cylindrical rainwater tank"),
    (Decimal("1.5"), Decimal("3.2"), Decimal("60"), "closed", "closed cylindrical fuel storage tank"),
    (Decimal("1.6"), Decimal("2.6"), Decimal("55"), "open_top", "open-top cylindrical garden tank"),
    (Decimal("1.8"), Decimal("3.4"), Decimal("48"), "closed", "closed cylindrical steel silo"),
    (Decimal("2.2"), Decimal("3.6"), Decimal("42"), "open_top", "open-top cylindrical fish pond tank"),
    (Decimal("2.4"), Decimal("4.2"), Decimal("38"), "closed", "closed cylindrical storage drum"),
    (Decimal("2.5"), Decimal("3.8"), Decimal("52"), "open_top", "open-top cylindrical mixing tank"),
    (Decimal("0.8"), Decimal("2.2"), Decimal("65"), "closed", "closed cylindrical geyser casing"),
    (Decimal("0.9"), Decimal("2.6"), Decimal("70"), "open_top", "open-top cylindrical stainless bin"),
    (Decimal("1.3"), Decimal("3.0"), Decimal("58"), "closed", "closed cylindrical water drum"),
    (Decimal("1.7"), Decimal("3.5"), Decimal("44"), "open_top", "open-top cylindrical planter tank"),
)


def _check_sa_guards(
    ans: Decimal,
    traps: list[Decimal],
    label: str,
) -> None:
    ans_r = _round2(ans)
    for idx, t in enumerate(traps):
        t_r = _round2(t)
        assert abs(ans_r - t_r) >= Decimal("1.00"), (
            f"{NODE_ID}: trap[{idx}]={t_r} too close to canonical {ans_r} for {label}"
        )


# Import-time strict anti-spoiler & trap separation audits
for _r, _h, _ in _KP1_CLOSED_R_POOL + _KP1_NET_R_POOL:
    assert _r not in _LESSON_FORBIDDEN_R and _h not in _LESSON_FORBIDDEN_H
    _sa = Decimal("2") * _PI_DEC * _r * _r + Decimal("2") * _PI_DEC * _r * _h
    _check_sa_guards(
        _sa,
        [
            _PI_DEC * _r * _r + Decimal("2") * _PI_DEC * _r * _h,
            _PI_DEC * _r * _r * _h,
            Decimal("2") * _PI_DEC * _r * _r + _PI_DEC * _r * _h,
        ],
        f"KP1 ({_r},{_h})",
    )

for _d, _h, _ in _KP2_CLOSED_D_POOL:
    assert _d not in _LESSON_FORBIDDEN_D and _h not in _LESSON_FORBIDDEN_H
    _r = _d / Decimal("2")
    assert _r not in _LESSON_FORBIDDEN_R
    _sa = Decimal("2") * _PI_DEC * _r * _r + Decimal("2") * _PI_DEC * _r * _h
    _check_sa_guards(
        _sa,
        [
            Decimal("2") * _PI_DEC * _d * _d + Decimal("2") * _PI_DEC * _d * _h,
            _PI_DEC * _r * _r + Decimal("2") * _PI_DEC * _r * _h,
            _PI_DEC * _r * _r * _h,
            Decimal("2") * _PI_DEC * _r * _r + _PI_DEC * _r * _h,
        ],
        f"KP2d ({_d},{_h})",
    )

for _r, _h, _, _ in _KP2_CURVED_R_POOL + _KP3_HOLLOW_R_POOL:
    assert _r not in _LESSON_FORBIDDEN_R and _h not in _LESSON_FORBIDDEN_H
    _csa = Decimal("2") * _PI_DEC * _r * _h
    _check_sa_guards(
        _csa,
        [
            Decimal("2") * _PI_DEC * _r * _r + _csa,
            _PI_DEC * _r * _r * _h,
            _PI_DEC * _r * _h,
        ],
        f"CurvedR ({_r},{_h})",
    )

for _d, _h, _, _ in _KP2_CURVED_D_POOL + _KP3_HOLLOW_D_POOL:
    assert _d not in _LESSON_FORBIDDEN_D and _h not in _LESSON_FORBIDDEN_H
    _r = _d / Decimal("2")
    assert _r not in _LESSON_FORBIDDEN_R
    _csa = Decimal("2") * _PI_DEC * _r * _h
    _check_sa_guards(
        _csa,
        [
            Decimal("2") * _PI_DEC * _d * _h,
            Decimal("2") * _PI_DEC * _r * _r + _csa,
            _PI_DEC * _r * _r * _h,
            _PI_DEC * _r * _h,
        ],
        f"CurvedD ({_d},{_h})",
    )

for _r, _h, _, _ in _KP3_OPEN_R_POOL:
    assert _r not in _LESSON_FORBIDDEN_R and _h not in _LESSON_FORBIDDEN_H
    _sa = _PI_DEC * _r * _r + Decimal("2") * _PI_DEC * _r * _h
    _check_sa_guards(
        _sa,
        [
            Decimal("2") * _PI_DEC * _r * _r + Decimal("2") * _PI_DEC * _r * _h,
            _PI_DEC * _r * _r * _h,
            _PI_DEC * _r * _r + _PI_DEC * _r * _h,
        ],
        f"OpenR ({_r},{_h})",
    )

for _d, _h, _, _ in _KP3_OPEN_D_POOL:
    assert _d not in _LESSON_FORBIDDEN_D and _h not in _LESSON_FORBIDDEN_H
    _r = _d / Decimal("2")
    assert _r not in _LESSON_FORBIDDEN_R
    _sa = _PI_DEC * _r * _r + Decimal("2") * _PI_DEC * _r * _h
    _check_sa_guards(
        _sa,
        [
            _PI_DEC * _d * _d + Decimal("2") * _PI_DEC * _d * _h,
            Decimal("2") * _PI_DEC * _r * _r + Decimal("2") * _PI_DEC * _r * _h,
            _PI_DEC * _r * _r * _h,
            _PI_DEC * _r * _r + _PI_DEC * _r * _h,
        ],
        f"OpenD ({_d},{_h})",
    )

for _r, _h, _ in _KP4_REV_H_R_POOL:
    assert _r not in _LESSON_FORBIDDEN_R and _h not in _LESSON_FORBIDDEN_H
    assert _r * _h != Decimal("76")
    _check_sa_guards(_h, [_h * Decimal("2")], f"RevHR ({_r},{_h})")

for _d, _h, _ in _KP4_REV_H_D_POOL:
    assert _d not in _LESSON_FORBIDDEN_D and _h not in _LESSON_FORBIDDEN_H
    assert (_d / Decimal("2")) not in _LESSON_FORBIDDEN_R
    assert (_d / Decimal("2")) * _h != Decimal("76")
    _check_sa_guards(_h, [_h / Decimal("2"), _h * Decimal("2")], f"RevHD ({_d},{_h})")

for _r, _h, _which, _ru, _tu, _var in _KP4_MIXED_UNITS_POOL:
    assert _r not in _LESSON_FORBIDDEN_R and _h not in _LESSON_FORBIDDEN_H
    _r_eff = _r
    _h_eff = convert_length(_h, _ru, _tu) if _which == "h" else _h
    _bases = Decimal("2") if _var == "closed" else Decimal("1")
    _wrong_b = Decimal("1") if _var == "closed" else Decimal("2")
    _sa = _bases * _PI_DEC * _r_eff * _r_eff + Decimal("2") * _PI_DEC * _r_eff * _h_eff
    _check_sa_guards(
        _sa,
        [
            _wrong_b * _PI_DEC * _r_eff * _r_eff + Decimal("2") * _PI_DEC * _r_eff * _h_eff,
            _bases * _PI_DEC * _r_eff * _r_eff + _PI_DEC * _r_eff * _h_eff,
        ],
        f"Mixed ({_r},{_h})",
    )

for _r, _h, _rate, _var, _ in _KP4_COST_POOL:
    assert _r not in _LESSON_FORBIDDEN_R and _h not in _LESSON_FORBIDDEN_H
    _bases = Decimal("2") if _var == "closed" else Decimal("1")
    _wrong_b = Decimal("1") if _var == "closed" else Decimal("2")
    _cost = (_bases * _PI_DEC * _r * _r + Decimal("2") * _PI_DEC * _r * _h) * _rate
    _check_sa_guards(
        _cost,
        [
            (_wrong_b * _PI_DEC * _r * _r + Decimal("2") * _PI_DEC * _r * _h) * _rate,
            (_bases * _PI_DEC * _r * _r + _PI_DEC * _r * _h) * _rate,
        ],
        f"Cost ({_r},{_h})",
    )


def _sample_params(
    task_id: str,
    sub_variant: str | None,
    seed: int | None,
    rng: random.Random,
    occ: int,
) -> dict[str, Any]:
    pool_occ = occ + 1
    if task_id in ("cyl_sa_closed_radius", "cyl_sa_closed_radius_net"):
        pool = _KP1_CLOSED_R_POOL if task_id == "cyl_sa_closed_radius" else _KP1_NET_R_POOL
        salt = 11 if task_id == "cyl_sa_closed_radius" else 17
        r_d, h_d, unit = pick_from_pool(pool, NODE_ID, seed, rng, salt=salt, occ=pool_occ)
        sa_exact = Decimal("2") * _PI_DEC * r_d * r_d + Decimal("2") * _PI_DEC * r_d * h_d
        ans_d = _round2(sa_exact)
        t_wrong_ends = _round2(_PI_DEC * r_d * r_d + Decimal("2") * _PI_DEC * r_d * h_d)
        t_vol = _round2(_PI_DEC * r_d * r_d * h_d)
        t_drop2 = _round2(Decimal("2") * _PI_DEC * r_d * r_d + _PI_DEC * r_d * h_d)
        return {
            "r": float(r_d),
            "h": float(h_d),
            "r_dec": r_d,
            "h_dec": h_d,
            "unit": unit,
            "use_diameter": False,
            "ans_dec": ans_d,
            "ans_val": float(ans_d),
            "trap_wrong_ends": float(t_wrong_ends),
            "trap_volume_formula": float(t_vol),
            "trap_dropped_two": float(t_drop2),
        }

    if task_id == "cyl_sa_closed_diameter":
        d_d, h_d, unit = pick_from_pool(_KP2_CLOSED_D_POOL, NODE_ID, seed, rng, salt=23, occ=pool_occ)
        r_d = d_d / Decimal("2")
        sa_exact = Decimal("2") * _PI_DEC * r_d * r_d + Decimal("2") * _PI_DEC * r_d * h_d
        ans_d = _round2(sa_exact)
        t_diam = _round2(Decimal("2") * _PI_DEC * d_d * d_d + Decimal("2") * _PI_DEC * d_d * h_d)
        t_wrong_ends = _round2(_PI_DEC * r_d * r_d + Decimal("2") * _PI_DEC * r_d * h_d)
        t_vol = _round2(_PI_DEC * r_d * r_d * h_d)
        t_drop2 = _round2(Decimal("2") * _PI_DEC * r_d * r_d + _PI_DEC * r_d * h_d)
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
            "trap_diam_as_r": float(t_diam),
            "trap_wrong_ends": float(t_wrong_ends),
            "trap_volume_formula": float(t_vol),
            "trap_dropped_two": float(t_drop2),
        }

    if task_id == "cyl_sa_curved_lateral":
        use_d = sub_variant == "diameter"
        if use_d:
            d_d, h_d, unit, ctx = pick_from_pool(
                _KP2_CURVED_D_POOL, NODE_ID, seed, rng, salt=29, occ=pool_occ
            )
            r_d = d_d / Decimal("2")
        else:
            r_d, h_d, unit, ctx = pick_from_pool(
                _KP2_CURVED_R_POOL, NODE_ID, seed, rng, salt=31, occ=pool_occ
            )
            d_d = r_d * Decimal("2")
        csa_exact = Decimal("2") * _PI_DEC * r_d * h_d
        ans_d = _round2(csa_exact)
        t_diam = _round2(Decimal("2") * _PI_DEC * d_d * h_d)
        t_wrong_ends = _round2(Decimal("2") * _PI_DEC * r_d * r_d + csa_exact)
        t_vol = _round2(_PI_DEC * r_d * r_d * h_d)
        t_drop2 = _round2(_PI_DEC * r_d * h_d)
        return {
            "d": float(d_d),
            "r": float(r_d),
            "h": float(h_d),
            "d_dec": d_d,
            "r_dec": r_d,
            "h_dec": h_d,
            "unit": unit,
            "context": ctx,
            "use_diameter": use_d,
            "ans_dec": ans_d,
            "ans_val": float(ans_d),
            "trap_diam_as_r": float(t_diam),
            "trap_wrong_ends": float(t_wrong_ends),
            "trap_volume_formula": float(t_vol),
            "trap_dropped_two": float(t_drop2),
        }

    if task_id == "cyl_sa_open_top":
        use_d = sub_variant == "diameter"
        if use_d:
            d_d, h_d, unit, noun = pick_from_pool(
                _KP3_OPEN_D_POOL, NODE_ID, seed, rng, salt=37, occ=pool_occ
            )
            r_d = d_d / Decimal("2")
        else:
            r_d, h_d, unit, noun = pick_from_pool(
                _KP3_OPEN_R_POOL, NODE_ID, seed, rng, salt=41, occ=pool_occ
            )
            d_d = r_d * Decimal("2")
        sa_exact = _PI_DEC * r_d * r_d + Decimal("2") * _PI_DEC * r_d * h_d
        ans_d = _round2(sa_exact)
        t_diam = _round2(_PI_DEC * d_d * d_d + Decimal("2") * _PI_DEC * d_d * h_d)
        t_wrong_ends = _round2(Decimal("2") * _PI_DEC * r_d * r_d + Decimal("2") * _PI_DEC * r_d * h_d)
        t_vol = _round2(_PI_DEC * r_d * r_d * h_d)
        t_drop2 = _round2(_PI_DEC * r_d * r_d + _PI_DEC * r_d * h_d)
        return {
            "d": float(d_d),
            "r": float(r_d),
            "h": float(h_d),
            "d_dec": d_d,
            "r_dec": r_d,
            "h_dec": h_d,
            "unit": unit,
            "noun": noun,
            "use_diameter": use_d,
            "ans_dec": ans_d,
            "ans_val": float(ans_d),
            "trap_diam_as_r": float(t_diam),
            "trap_wrong_ends": float(t_wrong_ends),
            "trap_volume_formula": float(t_vol),
            "trap_dropped_two": float(t_drop2),
        }

    if task_id == "cyl_sa_hollow_tube":
        use_d = sub_variant == "diameter"
        if use_d:
            d_d, h_d, unit, noun = pick_from_pool(
                _KP3_HOLLOW_D_POOL, NODE_ID, seed, rng, salt=43, occ=pool_occ
            )
            r_d = d_d / Decimal("2")
        else:
            r_d, h_d, unit, noun = pick_from_pool(
                _KP3_HOLLOW_R_POOL, NODE_ID, seed, rng, salt=47, occ=pool_occ
            )
            d_d = r_d * Decimal("2")
        sa_exact = Decimal("2") * _PI_DEC * r_d * h_d
        ans_d = _round2(sa_exact)
        t_diam = _round2(Decimal("2") * _PI_DEC * d_d * h_d)
        t_wrong_ends = _round2(Decimal("2") * _PI_DEC * r_d * r_d + sa_exact)
        t_vol = _round2(_PI_DEC * r_d * r_d * h_d)
        t_drop2 = _round2(_PI_DEC * r_d * h_d)
        return {
            "d": float(d_d),
            "r": float(r_d),
            "h": float(h_d),
            "d_dec": d_d,
            "r_dec": r_d,
            "h_dec": h_d,
            "unit": unit,
            "noun": noun,
            "use_diameter": use_d,
            "ans_dec": ans_d,
            "ans_val": float(ans_d),
            "trap_diam_as_r": float(t_diam),
            "trap_wrong_ends": float(t_wrong_ends),
            "trap_volume_formula": float(t_vol),
            "trap_dropped_two": float(t_drop2),
        }

    if task_id == "cyl_sa_reverse_height":
        use_d = sub_variant == "diameter"
        if use_d:
            d_d, h_d, unit = pick_from_pool(
                _KP4_REV_H_D_POOL, NODE_ID, seed, rng, salt=53, occ=pool_occ
            )
            r_d = d_d / Decimal("2")
        else:
            r_d, h_d, unit = pick_from_pool(
                _KP4_REV_H_R_POOL, NODE_ID, seed, rng, salt=59, occ=pool_occ
            )
            d_d = r_d * Decimal("2")
        csa_given = _round2(Decimal("2") * _PI_DEC * r_d * h_d)
        t_diam = _round2(h_d / Decimal("2"))
        t_drop2 = _round2(h_d * Decimal("2"))
        return {
            "d": float(d_d),
            "r": float(r_d),
            "h": float(h_d),
            "d_dec": d_d,
            "r_dec": r_d,
            "h_dec": h_d,
            "csa_given": float(csa_given),
            "csa_given_dec": csa_given,
            "unit": unit,
            "use_diameter": use_d,
            "ans_dec": h_d,
            "ans_val": float(h_d),
            "trap_diam_as_r": float(t_diam),
            "trap_dropped_two": float(t_drop2),
        }

    # cyl_sa_mixed_units_and_cost
    sv = sub_variant if sub_variant in ("mixed_units", "paint_cost") else "mixed_units"
    if sv == "mixed_units":
        r_raw_spec, h_raw_spec, which_raw, raw_u, tgt_u, cyl_var = pick_from_pool(
            _KP4_MIXED_UNITS_POOL, NODE_ID, seed, rng, salt=61, occ=pool_occ
        )
        if which_raw == "r":
            r_tgt = r_raw_spec
            r_raw = convert_length(r_tgt, tgt_u, raw_u)
            h_tgt = h_raw_spec
            h_raw = h_tgt
            r_unit_lbl, h_unit_lbl = raw_u, tgt_u
        else:
            r_tgt = r_raw_spec
            r_raw = r_tgt
            h_raw = h_raw_spec
            h_tgt = convert_length(h_raw, raw_u, tgt_u)
            r_unit_lbl, h_unit_lbl = tgt_u, raw_u
        bases = Decimal("2") if cyl_var == "closed" else Decimal("1")
        wrong_b = Decimal("1") if cyl_var == "closed" else Decimal("2")
        sa_exact = bases * _PI_DEC * r_tgt * r_tgt + Decimal("2") * _PI_DEC * r_tgt * h_tgt
        ans_d = _round2(sa_exact)
        t_wrong_ends = _round2(
            wrong_b * _PI_DEC * r_tgt * r_tgt + Decimal("2") * _PI_DEC * r_tgt * h_tgt
        )
        t_drop2 = _round2(bases * _PI_DEC * r_tgt * r_tgt + _PI_DEC * r_tgt * h_tgt)
        return {
            "sub_variant": "mixed_units",
            "r": float(r_tgt),
            "h": float(h_tgt),
            "r_dec": r_tgt,
            "h_dec": h_tgt,
            "r_raw_dec": r_raw,
            "h_raw_dec": h_raw,
            "which_raw": which_raw,
            "raw_unit": raw_u,
            "r_unit_lbl": r_unit_lbl,
            "h_unit_lbl": h_unit_lbl,
            "unit": tgt_u,
            "cyl_var": cyl_var,
            "use_diameter": False,
            "ans_dec": ans_d,
            "ans_val": float(ans_d),
            "trap_wrong_ends": float(t_wrong_ends),
            "trap_dropped_two": float(t_drop2),
        }

    r_d, h_d, rate_d, cyl_var, item_desc = pick_from_pool(
        _KP4_COST_POOL, NODE_ID, seed, rng, salt=67, occ=pool_occ
    )
    bases = Decimal("2") if cyl_var == "closed" else Decimal("1")
    wrong_b = Decimal("1") if cyl_var == "closed" else Decimal("2")
    sa_exact = bases * _PI_DEC * r_d * r_d + Decimal("2") * _PI_DEC * r_d * h_d
    ans_d = _round2(sa_exact * rate_d)
    t_wrong_ends = _round2(
        (wrong_b * _PI_DEC * r_d * r_d + Decimal("2") * _PI_DEC * r_d * h_d) * rate_d
    )
    t_drop2 = _round2(
        (bases * _PI_DEC * r_d * r_d + _PI_DEC * r_d * h_d) * rate_d
    )
    return {
        "sub_variant": "paint_cost",
        "r": float(r_d),
        "h": float(h_d),
        "r_dec": r_d,
        "h_dec": h_d,
        "rate_dec": rate_d,
        "rate": float(rate_d),
        "unit": "m",
        "cyl_var": cyl_var,
        "item_desc": item_desc,
        "use_diameter": False,
        "sa_exact": sa_exact,
        "ans_dec": ans_d,
        "ans_val": float(ans_d),
        "trap_wrong_ends": float(t_wrong_ends),
        "trap_dropped_two": float(t_drop2),
    }


def _render_problem(
    task_id: str,
    params: dict[str, Any],
    rng: random.Random,
) -> dict[str, Any]:
    unit = params["unit"]
    ans_dec: Decimal = params["ans_dec"]

    if task_id in ("cyl_sa_closed_radius", "cyl_sa_closed_radius_net"):
        r_d: Decimal = params["r_dec"]
        h_d: Decimal = params["h_dec"]
        r_s = format_sa_latex(r_d)
        h_s = format_sa_latex(h_d)
        canon = format_sa_canonical(ans_dec, decimals=2, strip_trailing_zeros=False)
        ans_ltx = format_sa_latex(ans_dec, decimals=2, strip_trailing_zeros=False)
        coeff = Decimal("2") * r_d * r_d + Decimal("2") * r_d * h_d
        if task_id == "cyl_sa_closed_radius":
            diagram = build_cylinder_diagram(
                f"r = {format_sa_dim(r_d, unit)}",
                f"h = {format_sa_dim(h_d, unit)}",
                variant="closed",
                use_diameter=False,
            )
            prompt = (
                f"A closed right circular cylinder has radius $r = {r_s}\\text{{ {unit}}}$ and "
                f"height $h = {h_s}\\text{{ {unit}}}$. Calculate its total surface area "
                f"(in $\\text{{{unit}}}^2$). Use the $\\pi$ key on your calculator and round "
                f"your final answer to $2$ decimal places. Enter the numeric value only."
            )
        else:
            diagram = build_cylinder_net_diagram(
                f"r = {format_sa_dim(r_d, unit)}",
                f"h = {format_sa_dim(h_d, unit)}",
                circumference_label="2πr",
                variant="canonical",
            )
            prompt = (
                f"The $2\\text{{D}}$ net of a closed right cylinder has two circular bases of "
                f"radius $r = {r_s}\\text{{ {unit}}}$ and a curved-wall rectangle of height "
                f"$h = {h_s}\\text{{ {unit}}}$. Calculate the total surface area "
                f"(in $\\text{{{unit}}}^2$). Use the $\\pi$ key on your calculator and round "
                f"your final answer to $2$ decimal places. Enter the numeric value only."
            )
        steps = [
            "$\\text{SA} = 2\\pi r^2 + 2\\pi rh$",
            f"$\\text{{SA}} = 2\\pi({r_s})^2 + 2\\pi({r_s})({h_s})$",
            f"$\\text{{SA}} = {format_sa_latex(coeff)}\\pi$",
            f"$\\text{{SA}} \\approx {ans_ltx}\\text{{ {unit}}}^2$",
        ]
        mc_options, correct_opt = build_numeric_mc_options(
            ans_dec,
            [
                to_dec(params["trap_wrong_ends"]),
                to_dec(params["trap_volume_formula"]),
                to_dec(params["trap_dropped_two"]),
            ],
            rng,
            unit_latex=f"\\text{{ {unit}}}^2",
            decimals=2,
            strip_trailing_zeros=False,
        )
        misconceptions = {
            format_sa_canonical(params["trap_wrong_ends"], decimals=2, strip_trailing_zeros=False): (
                "A closed cylinder has $2$ circular bases (top and bottom), so use $2\\pi r^2 + 2\\pi rh$."
            ),
            format_sa_canonical(params["trap_volume_formula"], decimals=2, strip_trailing_zeros=False): (
                "Use surface area ($2\\pi r^2 + 2\\pi rh$), not volume ($\\pi r^2 h$)."
            ),
            format_sa_canonical(params["trap_dropped_two"], decimals=2, strip_trailing_zeros=False): (
                "Remember the factor of $2$ in the curved wall term $2\\pi rh$."
            ),
        }
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex="A closed cylinder has $2$ circles ($2\\pi r^2$) and $1$ curved wall ($2\\pi rh$). Write $SA = 2\\pi r^2 + 2\\pi rh$.",
                expected_sub_answer_exprs=[canon],
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex=f"Substitute $r = {r_s}$ and $h = {h_s}$, keep full calculator $\\pi$ precision, and round to $2$ decimal places.",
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

    if task_id == "cyl_sa_closed_diameter":
        d_d: Decimal = params["d_dec"]
        r_d: Decimal = params["r_dec"]
        h_d: Decimal = params["h_dec"]
        d_s, r_s, h_s = format_sa_latex(d_d), format_sa_latex(r_d), format_sa_latex(h_d)
        canon = format_sa_canonical(ans_dec, decimals=2, strip_trailing_zeros=False)
        ans_ltx = format_sa_latex(ans_dec, decimals=2, strip_trailing_zeros=False)
        coeff = Decimal("2") * r_d * r_d + Decimal("2") * r_d * h_d
        diagram = build_cylinder_diagram(
            f"d = {format_sa_dim(d_d, unit)}",
            f"h = {format_sa_dim(h_d, unit)}",
            variant="closed",
            use_diameter=True,
        )
        prompt = (
            f"A closed right circular cylinder has diameter $d = {d_s}\\text{{ {unit}}}$ and "
            f"height $h = {h_s}\\text{{ {unit}}}$. Calculate its total surface area "
            f"(in $\\text{{{unit}}}^2$). Use the $\\pi$ key on your calculator and round "
            f"your final answer to $2$ decimal places. Enter the numeric value only."
        )
        steps = [
            f"$r = \\dfrac{{{d_s}}}{{2}}$",
            f"$r = {r_s}\\text{{ {unit}}}$",
            f"$\\text{{SA}} = 2\\pi({r_s})^2 + 2\\pi({r_s})({h_s})$",
            f"$\\text{{SA}} = {format_sa_latex(coeff)}\\pi$",
            f"$\\text{{SA}} \\approx {ans_ltx}\\text{{ {unit}}}^2$",
        ]
        mc_options, correct_opt = build_numeric_mc_options(
            ans_dec,
            [
                to_dec(params["trap_diam_as_r"]),
                to_dec(params["trap_wrong_ends"]),
                to_dec(params["trap_dropped_two"]),
            ],
            rng,
            unit_latex=f"\\text{{ {unit}}}^2",
            decimals=2,
            strip_trailing_zeros=False,
        )
        misconceptions = {
            format_sa_canonical(params["trap_diam_as_r"], decimals=2, strip_trailing_zeros=False): (
                "The diagram gives the diameter $d$; halve it first ($r = d \\div 2$) before substituting."
            ),
            format_sa_canonical(params["trap_wrong_ends"], decimals=2, strip_trailing_zeros=False): (
                "Include both circular bases for a closed cylinder: $SA = 2\\pi r^2 + 2\\pi rh$."
            ),
            format_sa_canonical(params["trap_volume_formula"], decimals=2, strip_trailing_zeros=False): (
                "Calculate surface area ($2\\pi r^2 + 2\\pi rh$), not volume ($\\pi r^2 h$)."
            ),
        }
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex=f"First convert diameter $d = {d_s}\\text{{ {unit}}}$ to radius using $r = d \\div 2$.",
                expected_sub_answer_exprs=[canon],
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex=f"Substitute $r = {r_s}$ and $h = {h_s}$ into $SA = 2\\pi r^2 + 2\\pi rh$ and round to $2$ decimal places.",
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

    if task_id == "cyl_sa_curved_lateral":
        use_d = bool(params["use_diameter"])
        d_d, r_d, h_d = params["d_dec"], params["r_dec"], params["h_dec"]
        d_s, r_s, h_s = format_sa_latex(d_d), format_sa_latex(r_d), format_sa_latex(h_d)
        ctx = str(params["context"])
        canon = format_sa_canonical(ans_dec, decimals=2, strip_trailing_zeros=False)
        ans_ltx = format_sa_latex(ans_dec, decimals=2, strip_trailing_zeros=False)
        coeff = Decimal("2") * r_d * h_d
        dim_lbl = f"d = {format_sa_dim(d_d, unit)}" if use_d else f"r = {format_sa_dim(r_d, unit)}"
        diagram = build_cylinder_diagram(
            dim_lbl,
            f"h = {format_sa_dim(h_d, unit)}",
            variant="closed",
            use_diameter=use_d,
        )
        given_phrase = (
            f"diameter $d = {d_s}\\text{{ {unit}}}$" if use_d else f"radius $r = {r_s}\\text{{ {unit}}}$"
        )
        prompt = (
            f"A {ctx} covers only the curved lateral surface (not the top or bottom) of a right "
            f"cylinder with {given_phrase} and height $h = {h_s}\\text{{ {unit}}}$. Calculate the "
            f"curved surface area (in $\\text{{{unit}}}^2$). Use the $\\pi$ key on your calculator "
            f"and round your final answer to $2$ decimal places. Enter the numeric value only."
        )
        steps: list[str] = []
        if use_d:
            steps.append(f"$r = \\dfrac{{{d_s}}}{{2}}$")
            steps.append(f"$r = {r_s}\\text{{ {unit}}}$")
        steps.extend(
            [
                "$A_{\\text{curved}} = 2\\pi rh$",
                f"$A_{{\\text{{curved}}}} = 2\\pi({r_s})({h_s})$",
                f"$A_{{\\text{{curved}}}} = {format_sa_latex(coeff)}\\pi$",
                f"$A_{{\\text{{curved}}}} \\approx {ans_ltx}\\text{{ {unit}}}^2$",
            ]
        )
        dist_list = [
            to_dec(params["trap_wrong_ends"]),
            to_dec(params["trap_dropped_two"]),
            to_dec(params["trap_diam_as_r"] if use_d else params["trap_volume_formula"]),
        ]
        mc_options, correct_opt = build_numeric_mc_options(
            ans_dec,
            dist_list,
            rng,
            unit_latex=f"\\text{{ {unit}}}^2",
            decimals=2,
            strip_trailing_zeros=False,
        )
        misconceptions = {
            format_sa_canonical(params["trap_wrong_ends"], decimals=2, strip_trailing_zeros=False): (
                "Only the curved lateral surface is needed — do not add the two circular bases."
            ),
            format_sa_canonical(params["trap_dropped_two"], decimals=2, strip_trailing_zeros=False): (
                "Remember the factor of $2$ in $A_{\\text{curved}} = 2\\pi rh$."
            ),
        }
        if use_d:
            misconceptions[
                format_sa_canonical(params["trap_diam_as_r"], decimals=2, strip_trailing_zeros=False)
            ] = "Halve the diameter first ($r = d \\div 2$) before using $2\\pi rh$."
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex="Curved surface area uses only the unfolded rectangle: $A_{\\text{curved}} = 2\\pi rh$ (no circular ends).",
                expected_sub_answer_exprs=[canon],
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex=f"Use $r = {r_s}$ and $h = {h_s}$ in $2\\pi rh$, then round to $2$ decimal places.",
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

    if task_id == "cyl_sa_open_top":
        use_d = bool(params["use_diameter"])
        d_d, r_d, h_d = params["d_dec"], params["r_dec"], params["h_dec"]
        d_s, r_s, h_s = format_sa_latex(d_d), format_sa_latex(r_d), format_sa_latex(h_d)
        noun = str(params["noun"])
        canon = format_sa_canonical(ans_dec, decimals=2, strip_trailing_zeros=False)
        ans_ltx = format_sa_latex(ans_dec, decimals=2, strip_trailing_zeros=False)
        coeff = r_d * r_d + Decimal("2") * r_d * h_d
        dim_lbl = f"d = {format_sa_dim(d_d, unit)}" if use_d else f"r = {format_sa_dim(r_d, unit)}"
        diagram = build_cylinder_diagram(
            dim_lbl,
            f"h = {format_sa_dim(h_d, unit)}",
            variant="open_top",
            use_diameter=use_d,
        )
        given_phrase = (
            f"diameter $d = {d_s}\\text{{ {unit}}}$" if use_d else f"radius $r = {r_s}\\text{{ {unit}}}$"
        )
        prompt = (
            f"An {noun} (no lid) has {given_phrase} and height $h = {h_s}\\text{{ {unit}}}$. "
            f"Calculate its external surface area (in $\\text{{{unit}}}^2$). Use the $\\pi$ key "
            f"on your calculator and round your final answer to $2$ decimal places. "
            f"Enter the numeric value only."
        )
        steps = []
        if use_d:
            steps.append(f"$r = \\dfrac{{{d_s}}}{{2}}$")
            steps.append(f"$r = {r_s}\\text{{ {unit}}}$")
        steps.extend(
            [
                "$\\text{SA} = \\pi r^2 + 2\\pi rh$",
                f"$\\text{{SA}} = \\pi({r_s})^2 + 2\\pi({r_s})({h_s})$",
                f"$\\text{{SA}} = {format_sa_latex(coeff)}\\pi$",
                f"$\\text{{SA}} \\approx {ans_ltx}\\text{{ {unit}}}^2$",
            ]
        )
        dist_list = [
            to_dec(params["trap_wrong_ends"]),
            to_dec(params["trap_dropped_two"]),
            to_dec(params["trap_diam_as_r"] if use_d else params["trap_volume_formula"]),
        ]
        mc_options, correct_opt = build_numeric_mc_options(
            ans_dec,
            dist_list,
            rng,
            unit_latex=f"\\text{{ {unit}}}^2",
            decimals=2,
            strip_trailing_zeros=False,
        )
        misconceptions = {
            format_sa_canonical(params["trap_wrong_ends"], decimals=2, strip_trailing_zeros=False): (
                "This container is open at the top, so include only $1$ circular base ($\\pi r^2 + 2\\pi rh$)."
            ),
            format_sa_canonical(params["trap_dropped_two"], decimals=2, strip_trailing_zeros=False): (
                "Remember the factor of $2$ in the curved wall term $2\\pi rh$."
            ),
        }
        if use_d:
            misconceptions[
                format_sa_canonical(params["trap_diam_as_r"], decimals=2, strip_trailing_zeros=False)
            ] = "Halve the diameter first ($r = d \\div 2$) before substituting."
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex="An open-top cylinder has only $1$ circular base and $1$ curved wall: $SA = \\pi r^2 + 2\\pi rh$.",
                expected_sub_answer_exprs=[canon],
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex=f"Substitute $r = {r_s}$ and $h = {h_s}$, then use calculator $\\pi$ and round to $2$ decimal places.",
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

    if task_id == "cyl_sa_hollow_tube":
        use_d = bool(params["use_diameter"])
        d_d, r_d, h_d = params["d_dec"], params["r_dec"], params["h_dec"]
        d_s, r_s, h_s = format_sa_latex(d_d), format_sa_latex(r_d), format_sa_latex(h_d)
        noun = str(params["noun"])
        canon = format_sa_canonical(ans_dec, decimals=2, strip_trailing_zeros=False)
        ans_ltx = format_sa_latex(ans_dec, decimals=2, strip_trailing_zeros=False)
        coeff = Decimal("2") * r_d * h_d
        dim_lbl = f"d = {format_sa_dim(d_d, unit)}" if use_d else f"r = {format_sa_dim(r_d, unit)}"
        diagram = build_cylinder_diagram(
            dim_lbl,
            f"h = {format_sa_dim(h_d, unit)}",
            variant="hollow_tube",
            use_diameter=use_d,
        )
        given_phrase = (
            f"diameter $d = {d_s}\\text{{ {unit}}}$" if use_d else f"radius $r = {r_s}\\text{{ {unit}}}$"
        )
        prompt = (
            f"A {noun} is open at both ends and has {given_phrase} and length "
            f"$h = {h_s}\\text{{ {unit}}}$. Calculate its outer surface area "
            f"(in $\\text{{{unit}}}^2$). Use the $\\pi$ key on your calculator and round "
            f"your final answer to $2$ decimal places. Enter the numeric value only."
        )
        steps = []
        if use_d:
            steps.append(f"$r = \\dfrac{{{d_s}}}{{2}}$")
            steps.append(f"$r = {r_s}\\text{{ {unit}}}$")
        steps.extend(
            [
                "$\\text{SA} = 2\\pi rh$",
                f"$\\text{{SA}} = 2\\pi({r_s})({h_s})$",
                f"$\\text{{SA}} = {format_sa_latex(coeff)}\\pi$",
                f"$\\text{{SA}} \\approx {ans_ltx}\\text{{ {unit}}}^2$",
            ]
        )
        dist_list = [
            to_dec(params["trap_wrong_ends"]),
            to_dec(params["trap_dropped_two"]),
            to_dec(params["trap_diam_as_r"] if use_d else params["trap_volume_formula"]),
        ]
        mc_options, correct_opt = build_numeric_mc_options(
            ans_dec,
            dist_list,
            rng,
            unit_latex=f"\\text{{ {unit}}}^2",
            decimals=2,
            strip_trailing_zeros=False,
        )
        misconceptions = {
            format_sa_canonical(params["trap_wrong_ends"], decimals=2, strip_trailing_zeros=False): (
                "A hollow pipe open at both ends has $0$ circular bases — use only $SA = 2\\pi rh$."
            ),
            format_sa_canonical(params["trap_dropped_two"], decimals=2, strip_trailing_zeros=False): (
                "Do not drop the factor of $2$ in $2\\pi rh$."
            ),
        }
        if use_d:
            misconceptions[
                format_sa_canonical(params["trap_diam_as_r"], decimals=2, strip_trailing_zeros=False)
            ] = "Halve the diameter first ($r = d \\div 2$) before substituting."
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex="Because the tube is open at both ends, exclude both circular bases and use $SA = 2\\pi rh$.",
                expected_sub_answer_exprs=[canon],
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex=f"Substitute $r = {r_s}$ and $h = {h_s}$ into $2\\pi rh$ and round to $2$ decimal places.",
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

    if task_id == "cyl_sa_reverse_height":
        use_d = bool(params["use_diameter"])
        d_d, r_d, h_d = params["d_dec"], params["r_dec"], params["h_dec"]
        csa_d: Decimal = params["csa_given_dec"]
        d_s, r_s, h_s = format_sa_latex(d_d), format_sa_latex(r_d), format_sa_latex(h_d)
        csa_s = format_sa_latex(csa_d, decimals=2, strip_trailing_zeros=False)
        canon = format_sa_canonical(h_d, decimals=2, strip_trailing_zeros=True)
        dim_lbl = f"d = {format_sa_dim(d_d, unit)}" if use_d else f"r = {format_sa_dim(r_d, unit)}"
        diagram = build_cylinder_diagram(
            dim_lbl,
            "h = ?",
            variant="hollow_tube",
            use_diameter=use_d,
        )
        given_phrase = (
            f"diameter $d = {d_s}\\text{{ {unit}}}$" if use_d else f"radius $r = {r_s}\\text{{ {unit}}}$"
        )
        prompt = (
            f"A right cylinder has curved surface area $A_{{\\text{{curved}}}} = {csa_s}\\text{{ {unit}}}^2$ "
            f"and {given_phrase}. Calculate its height $h$ (in $\\text{{{unit}}}$). Use the $\\pi$ key "
            f"on your calculator and round your final answer to $2$ decimal places. "
            f"Enter the numeric value only."
        )
        steps = []
        if use_d:
            steps.append(f"$r = \\dfrac{{{d_s}}}{{2}}$")
            steps.append(f"$r = {r_s}\\text{{ {unit}}}$")
        two_r_s = format_sa_latex(Decimal("2") * r_d)
        steps.extend(
            [
                "$A_{\\text{curved}} = 2\\pi rh$",
                f"$h = \\dfrac{{{csa_s}}}{{{two_r_s}\\pi}}$",
                f"$h = {h_s}\\text{{ {unit}}}$",
            ]
        )
        mc_options, correct_opt = build_numeric_mc_options(
            h_d,
            [to_dec(params["trap_dropped_two"]), to_dec(params["trap_diam_as_r"]), h_d + Decimal("4")],
            rng,
            unit_latex=unit,
            decimals=2,
            strip_trailing_zeros=True,
        )
        misconceptions = {
            format_sa_canonical(params["trap_dropped_two"], decimals=2, strip_trailing_zeros=True): (
                "Divide by the full denominator $(2\\pi r)$ in brackets — do not drop the factor of $2$."
            ),
        }
        if use_d:
            misconceptions[
                format_sa_canonical(params["trap_diam_as_r"], decimals=2, strip_trailing_zeros=True)
            ] = "Halve the diameter first ($r = d \\div 2$) before dividing by $2\\pi r$."
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex="Rearrange $A_{\\text{curved}} = 2\\pi rh$ to isolate height: $h = \\dfrac{A_{\\text{curved}}}{2\\pi r}$.",
                expected_sub_answer_exprs=[canon],
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex=f"Compute $\\dfrac{{{csa_s}}}{{2 \\times \\pi \\times {r_s}}}$ with brackets around the denominator.",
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

    # cyl_sa_mixed_units_and_cost
    sv = params["sub_variant"]
    canon = format_sa_canonical(ans_dec, decimals=2, strip_trailing_zeros=False)
    ans_ltx = format_sa_latex(ans_dec, decimals=2, strip_trailing_zeros=False)
    cyl_var: str = params["cyl_var"]
    r_d: Decimal = params["r_dec"]
    h_d: Decimal = params["h_dec"]
    r_s, h_s = format_sa_latex(r_d), format_sa_latex(h_d)

    if sv == "mixed_units":
        r_raw: Decimal = params["r_raw_dec"]
        h_raw: Decimal = params["h_raw_dec"]
        r_ul, h_ul = params["r_unit_lbl"], params["h_unit_lbl"]
        which_raw = params["which_raw"]
        diagram = build_cylinder_diagram(
            f"r = {format_sa_dim(r_raw, r_ul)}",
            f"h = {format_sa_dim(h_raw, h_ul)}",
            variant="closed" if cyl_var == "closed" else "open_top",
            use_diameter=False,
        )
        desc_kind = "closed cylindrical tank" if cyl_var == "closed" else "open-top cylindrical drum"
        prompt = (
            f"A {desc_kind} has radius $r = {format_sa_latex(r_raw)}\\text{{ {r_ul}}}$ and height "
            f"$h = {format_sa_latex(h_raw)}\\text{{ {h_ul}}}$. Convert to $\\text{{{unit}}}$ first, "
            f"then calculate its external surface area (in $\\text{{{unit}}}^2$). Use the $\\pi$ key "
            f"on your calculator and round your final answer to $2$ decimal places. "
            f"Enter the numeric value only."
        )
        conv_step = (
            unit_conversion_step_latex(r_raw, r_ul, r_d, unit)
            if which_raw == "r"
            else unit_conversion_step_latex(h_raw, h_ul, h_d, unit)
        )
        bases = Decimal("2") if cyl_var == "closed" else Decimal("1")
        coeff = bases * r_d * r_d + Decimal("2") * r_d * h_d
        if cyl_var == "closed":
            f_step = "$\\text{SA} = 2\\pi r^2 + 2\\pi rh$"
            sub_step = f"$\\text{{SA}} = 2\\pi({r_s})^2 + 2\\pi({r_s})({h_s})$"
        else:
            f_step = "$\\text{SA} = \\pi r^2 + 2\\pi rh$"
            sub_step = f"$\\text{{SA}} = \\pi({r_s})^2 + 2\\pi({r_s})({h_s})$"
        steps = [
            conv_step,
            f_step,
            sub_step,
            f"$\\text{{SA}} = {format_sa_latex(coeff)}\\pi$",
            f"$\\text{{SA}} \\approx {ans_ltx}\\text{{ {unit}}}^2$",
        ]
        mc_options, correct_opt = build_numeric_mc_options(
            ans_dec,
            [
                to_dec(params["trap_wrong_ends"]),
                to_dec(params["trap_dropped_two"]),
                ans_dec * Decimal("10"),
            ],
            rng,
            unit_latex=f"\\text{{ {unit}}}^2",
            decimals=2,
            strip_trailing_zeros=False,
        )
        misconceptions = {
            format_sa_canonical(params["trap_wrong_ends"], decimals=2, strip_trailing_zeros=False): (
                "Check whether the container is closed ($2$ bases) or open-top ($1$ base)."
            ),
            format_sa_canonical(params["trap_dropped_two"], decimals=2, strip_trailing_zeros=False): (
                "Remember the factor of $2$ in the curved wall area $2\\pi rh$."
            ),
        }
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex=f"Convert both dimensions into $\\text{{{unit}}}$ first ($10\\text{{ mm}} = 1\\text{{ cm}}$; $100\\text{{ cm}} = 1\\text{{ m}}$).",
                expected_sub_answer_exprs=[canon],
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex=f"Substitute $r = {r_s}\\text{{ {unit}}}$ and $h = {h_s}\\text{{ {unit}}}$ into {f_step}, then round to $2$ decimal places.",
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

    # paint_cost
    rate_d: Decimal = params["rate_dec"]
    rate_s = format_sa_latex(rate_d)
    item_desc = str(params["item_desc"])
    sa_disp = format_sa_latex(_round2(params["sa_exact"]), decimals=2, strip_trailing_zeros=False)
    diagram = build_cylinder_diagram(
        f"r = {format_sa_dim(r_d, 'm')}",
        f"h = {format_sa_dim(h_d, 'm')}",
        variant="closed" if cyl_var == "closed" else "open_top",
        use_diameter=False,
    )
    prompt = (
        f"The outside of a {item_desc} (radius $r = {r_s}\\text{{ m}}$, height $h = {h_s}\\text{{ m}}$) "
        f"must be painted at $\\text{{R}}{rate_s}$ per $\\text{{m}}^2$. Use the $\\pi$ key on your "
        f"calculator, keep full precision until the end, and calculate the total painting cost in "
        f"Rand rounded to $2$ decimal places. Enter the numeric value only."
    )
    bases = Decimal("2") if cyl_var == "closed" else Decimal("1")
    sa_coeff = bases * r_d * r_d + Decimal("2") * r_d * h_d
    if cyl_var == "closed":
        f_step = "$\\text{SA} = 2\\pi r^2 + 2\\pi rh$"
        sub_step = f"$\\text{{SA}} = 2\\pi({r_s})^2 + 2\\pi({r_s})({h_s})$"
    else:
        f_step = "$\\text{SA} = \\pi r^2 + 2\\pi rh$"
        sub_step = f"$\\text{{SA}} = \\pi({r_s})^2 + 2\\pi({r_s})({h_s})$"
    steps = [
        f_step,
        sub_step,
        f"$\\text{{SA}} \\approx {sa_disp}\\text{{ m}}^2$",
        f"$\\text{{Cost}} = {format_sa_latex(sa_coeff)}\\pi \\times {rate_s}$",
        f"$\\text{{Cost}} \\approx \\text{{R}}{ans_ltx}$",
    ]
    mc_options, correct_opt = build_numeric_mc_options(
        ans_dec,
        [
            to_dec(params["trap_wrong_ends"]),
            to_dec(params["trap_dropped_two"]),
            _round2(params["sa_exact"]),
        ],
        rng,
        currency_prefix=True,
        decimals=2,
        strip_trailing_zeros=False,
    )
    misconceptions = {
        format_sa_canonical(params["trap_wrong_ends"], decimals=2, strip_trailing_zeros=False): (
            "Check whether the tank is closed ($2$ bases) or open-top ($1$ base) before multiplying by the paint rate."
        ),
        format_sa_canonical(params["trap_dropped_two"], decimals=2, strip_trailing_zeros=False): (
            "Remember the factor of $2$ in the curved surface term $2\\pi rh$."
        ),
    }
    socratic = [
        SocraticStepServerOnly(
            step_index=0,
            hint_sa_latex=f"First calculate the external surface area using {f_step} with full calculator $\\pi$ precision.",
            expected_sub_answer_exprs=[canon],
        ),
        SocraticStepServerOnly(
            step_index=1,
            hint_sa_latex=f"Multiply the unrounded surface area by $\\text{{R}}{rate_s}$ per $\\text{{m}}^2$ and round to $2$ decimal places.",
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
    if task_id == "cyl_sa_reverse_height":
        sym = "h"
        labels = [
            "Convert diameter to radius first" if we_params["use_diameter"] else "Write the curved surface area formula",
            "Substitute radius into the formula" if we_params["use_diameter"] else "Rearrange to isolate height $h$ with brackets around $(2\\pi r)$",
            "Write the curved surface area formula",
            "Rearrange to isolate height $h$ with brackets around $(2\\pi r)$",
        ][: len(steps)]
    elif task_id == "cyl_sa_mixed_units_and_cost" and we_params.get("sub_variant") == "paint_cost":
        sym = "\\text{Cost}"
        labels = [
            "Write the surface area formula matching the tank ends",
            "Substitute radius and height in metres",
            "Keep full calculator precision for the surface area",
            "Multiply the unrounded area by the paint rate per $\\text{m}^2$",
        ][: len(steps)]
    elif task_id == "cyl_sa_curved_lateral":
        sym = "A_{\\text{curved}}"
        labels = [
            "Prepare the radius and write $A_{\\text{curved}} = 2\\pi rh$",
            "Substitute $r$ and $h$ into the curved wall formula",
            "Keep exact $\\pi$ form before evaluating",
            "Evaluate with calculator $\\pi$ and round to $2$ decimal places",
            "Simplify the exact multiple of $\\pi$",
        ][: len(steps)]
    else:
        sym = "\\text{SA}"
        labels = [
            "Prepare the dimensions and choose the matching surface area formula",
            "Substitute the radius and height carefully",
            "Simplify before multiplying by calculator $\\pi$",
            "Combine terms with full calculator precision",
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
    strip_z = task_id == "cyl_sa_reverse_height"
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
class CylinderSurfaceAreaGenerator(QuestionGenerator):
    """Atomic micro-generator for gr9_mea_006: Surface Area of a Right Cylinder."""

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
            if k.endswith("_dec") or k == "sa_exact":
                continue
            seed_params_safe[k] = float(v) if isinstance(v, Decimal) else v

        misconceptions = sanitize_geometry_misconceptions(
            rendered["misconceptions"],
            canonical_expr_strings=rendered["target_list"],
            socratic_steps=rendered["socratic"],
            fallback_base=max(10, int(params["ans_dec"])),
            fallback_msg="Check whether the question gives radius or diameter, count the circular bases carefully, and use calculator pi.",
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
