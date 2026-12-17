"""Standalone micro-generator for gr9_ssg_005: Theorem of Pythagoras and Its Converse."""

from __future__ import annotations

import random
from collections.abc import Sequence
from decimal import ROUND_HALF_UP, Decimal
from typing import Any

from app.curriculum.loader import NodeRecord
from app.generators.base import (
    GeneratedProblemBundle,
    QuestionGenerator,
    SocraticStepServerOnly,
    StatementReasonRowPrompt,
    StatementReasonSpec,
)
from app.generators.registry import register_node_generator
from app.generators.spec_engine import load_node_spec
from app.notation.ast_forms import RequiredASTForm

from generators.grade9._caps_reasons import (
    has_competing_isosceles_reasons,
    is_valid_caps_reason,
    normalise_caps_reason,
)
from generators.grade9._common import (
    build_geometry_worked_example,
    build_mc_options,
    build_spec_bundle,
    make_rng,
    sanitize_geometry_misconceptions,
)
from generators.grade9._equations import (
    find_task_by_id,
    pick_from_pool,
    select_cycled_slot,
)
from generators.grade9._geometry import (
    Point2D,
    build_diagram_spec,
    format_sa_length_label,
    make_angle,
    make_point,
    make_polygon,
    make_segment,
    solve_triangle_sas,
    solve_triangle_sss,
    transform_diagram_spec,
)
from generators.grade9._geometry_layout import build_validated_diagram
from generators.grade9._geometry_preview import _outward_seg_offset, _pick_safe_variable

NODE_ID = "gr9_ssg_005"

_RULE_SUMMARY = (
    "**Theorem of Pythagoras and Its Converse (SA CAPS):**\n"
    "1. **Hypotenuse:** Always the longest side of a right-angled triangle, sitting directly opposite the $90^\\circ$ right angle.\n"
    "2. **Theorem of Pythagoras:** For hypotenuse $c$ and shorter sides $a$ and $b$, $c^2 = a^2 + b^2 \\ (\\text{Pythagoras})$. To find a shorter side, subtract: $a^2 = c^2 - b^2$.\n"
    "3. **Converse of Pythagoras:** To test if a triangle is right-angled, compute $\\text{LHS} = c^2$ (longest side squared) and $\\text{RHS} = a^2 + b^2$ separately. If $\\text{LHS} = \\text{RHS}$, it is right-angled opposite side $c$ ($\\text{converse of Pythagoras}$)."
)

_TIER_SLOTS: dict[int, list[tuple[str, str | None]]] = {
    1: [
        ("pythagoras_hypotenuse_triple_sr", None),
        ("pythagoras_identify_hypotenuse_mcq", "0"),
        ("pythagoras_hypotenuse_triple_sr", None),
        ("pythagoras_identify_hypotenuse_mcq", "1"),
        ("pythagoras_hypotenuse_triple_sr", None),
        ("pythagoras_identify_hypotenuse_mcq", "2"),
    ],
    2: [
        ("pythagoras_shorter_side_triple_sr", None),
        ("pythagoras_hypotenuse_decimal_calc", None),
    ],
    3: [
        ("pythagoras_shorter_side_decimal_calc", None),
        ("pythagoras_surd_exact_sr", None),
    ],
    4: [
        ("pythagoras_converse_required_sr", None),
        ("pythagoras_converse_test_mcq", "right"),
        ("pythagoras_converse_required_sr", None),
        ("pythagoras_converse_test_mcq", "not_right"),
    ],
}

_TRI_LETTERS: tuple[tuple[str, str, str], ...] = (
    ("A", "B", "C"),
    ("P", "Q", "R"),
    ("D", "E", "F"),
    ("K", "L", "M"),
    ("U", "V", "W"),
    ("G", "H", "J"),
)

_LENGTH_UNITS: tuple[str, ...] = ("cm", "m", "mm")

_PYTHAGORAS_REASON_DISTRACTORS: tuple[str, ...] = (
    "Pythagoras",
    "converse of Pythagoras",
    "sum of ∠s in △",
    "∠s opp. equal sides",
    "sides opp. equal ∠s",
    "equilateral △",
)

# Exact Pythagorean triples (a, b, c) with balanced visual aspect ratios (a/b >= 0.40)
_TRIPLES_HYP: tuple[tuple[int, int, int], ...] = (
    (3, 4, 5),
    (5, 12, 13),
    (8, 15, 17),
    (9, 12, 15),
    (12, 16, 20),
    (15, 20, 25),
    (10, 24, 26),
    (9, 40, 41),
)

_TRIPLES_LEG: tuple[tuple[int, int, int], ...] = (
    (3, 4, 5),
    (5, 12, 13),
    (6, 8, 10),
    (9, 12, 15),
    (12, 16, 20),
    (15, 20, 25),
    (10, 24, 26),
    (12, 35, 37),
)

_DEC_HYP_PAIRS: tuple[tuple[int, int], ...] = (
    (4, 7),
    (5, 7),
    (5, 8),
    (5, 9),
    (6, 9),
    (6, 11),
    (7, 9),
    (7, 10),
    (8, 11),
    (9, 13),
)

_DEC_LEG_PAIRS: tuple[tuple[int, int], ...] = (
    (9, 5),
    (10, 7),
    (11, 6),
    (11, 7),
    (12, 5),
    (12, 7),
    (13, 6),
    (14, 6),
    (14, 8),
    (15, 7),
    (16, 9),
)

# Square-free radicands so sqrt(a^2 + b^2) is already in simplest exact surd form
_SURD_HYP_PAIRS: tuple[tuple[int, int, int], ...] = (
    (2, 3, 13),
    (2, 5, 29),
    (3, 5, 34),
    (4, 5, 41),
    (2, 7, 53),
    (3, 7, 58),
    (5, 6, 61),
    (4, 7, 65),
    (3, 8, 73),
    (5, 7, 74),
)

_CONVERSE_RIGHT_TRIPLES: tuple[tuple[int, int, int], ...] = (
    (3, 4, 5),
    (5, 12, 13),
    (6, 8, 10),
    (8, 15, 17),
    (9, 12, 15),
    (12, 16, 20),
    (15, 20, 25),
)

_CONVERSE_NON_RIGHT_TRIPLES: tuple[tuple[int, int, int], ...] = (
    (5, 7, 9),
    (6, 8, 11),
    (7, 9, 12),
    (7, 10, 13),
    (8, 11, 14),
    (8, 12, 15),
    (6, 9, 12),
    (9, 11, 15),
)


def _sqrt_rounded_2dp(radicand: int) -> tuple[Decimal, str, str]:
    """Return ``(decimal_val, sa_comma_str, latex_comma_str)`` for ``sqrt(radicand)`` using ROUND_HALF_UP."""
    exact_sqrt = Decimal(radicand).sqrt()
    rounded = exact_sqrt.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    plain = format(rounded, "f")
    sa_comma = plain.replace(".", ",")
    latex_comma = plain.replace(".", "{,}")
    return rounded, sa_comma, latex_comma


def _build_reason_bank(
    target_reason: str,
    distractors: Sequence[str],
    rng: random.Random,
    *,
    size: int = 5,
) -> list[str]:
    bank: list[str] = [target_reason]
    seen = {normalise_caps_reason(target_reason)}
    for d in distractors:
        norm = normalise_caps_reason(d)
        if norm in seen or not is_valid_caps_reason(d):
            continue
        if has_competing_isosceles_reasons([*bank, d]):
            continue
        seen.add(norm)
        bank.append(d)
        if len(bank) >= size:
            break
    rng.shuffle(bank)
    return bank


def _pick_letters(seed: int | None, occ: int, salt: int) -> tuple[str, str, str]:
    idx = ((seed or 1) * 7 + occ * 3 + salt) % len(_TRI_LETTERS)
    return _TRI_LETTERS[idx]


def _pick_unit(seed: int | None, occ: int, salt: int) -> str:
    return _LENGTH_UNITS[((seed or 1) + occ + salt) % len(_LENGTH_UNITS)]


def _stratified_rot(seed: int, attempt: int, rng: random.Random) -> float:
    base = ((seed - 1) * 37 + attempt * 23) % 360
    return (float(base) + rng.uniform(-8.0, 8.0)) % 360.0


def _sample_task_params(
    task_id: str,
    rng: random.Random,
    *,
    seed: int | None = None,
    sub_variant: str | None = None,
    occ: int = 0,
) -> dict[str, Any]:
    if task_id == "pythagoras_hypotenuse_triple_sr":
        a, b, c = pick_from_pool(_TRIPLES_HYP, NODE_ID, seed, rng, salt=11, occ=occ)
        v0, v1, v2 = _pick_letters(seed, occ, salt=3)
        unit = _pick_unit(seed, occ, salt=5)
        var = _pick_safe_variable(rng, (v0, v1, v2))
        return {
            "a": a,
            "b": b,
            "c": c,
            "sum_sq": a * a + b * b,
            "v0": v0,
            "v1": v1,
            "v2": v2,
            "unit": unit,
            "unknown_var": var,
            "x_val": c,
            "require_degree_symbol": False,
            "answer_unit": unit,
        }

    if task_id == "pythagoras_identify_hypotenuse_mcq":
        right_pos = int(sub_variant) if sub_variant in ("0", "1", "2") else (occ % 3)
        letters = _pick_letters(seed, occ, salt=7 + right_pos)
        v_right = letters[right_pos]
        other_two = [letters[i] for i in range(3) if i != right_pos]
        v_leg1, v_leg2 = other_two[0], other_two[1]
        a, b, c = pick_from_pool(_TRIPLES_HYP[:6], NODE_ID, seed, rng, salt=13 + right_pos, occ=occ)
        unit = _pick_unit(seed, occ, salt=9)
        return {
            "right_pos": right_pos,
            "sub_variant": str(right_pos),
            "v0": v_leg1,
            "v1": v_right,
            "v2": v_leg2,
            "tri_name": "".join(letters),
            "hyp_name": f"{v_leg1}{v_leg2}",
            "leg1_name": f"{v_leg1}{v_right}",
            "leg2_name": f"{v_right}{v_leg2}",
            "a": a,
            "b": b,
            "c": c,
            "unit": unit,
            "x_val": c,
        }

    if task_id == "pythagoras_shorter_side_triple_sr":
        a, b, c = pick_from_pool(_TRIPLES_LEG, NODE_ID, seed, rng, salt=17, occ=occ)
        # Alternate whether shorter or longer leg is unknown for richer diversity
        if (occ + (seed or 1)) % 2 == 1:
            a, b = b, a
        v0, v1, v2 = _pick_letters(seed, occ, salt=11)
        unit = _pick_unit(seed, occ, salt=13)
        var = _pick_safe_variable(rng, (v0, v1, v2))
        return {
            "a": a,
            "b": b,
            "c": c,
            "diff_sq": c * c - b * b,
            "v0": v0,
            "v1": v1,
            "v2": v2,
            "unit": unit,
            "unknown_var": var,
            "x_val": a,
            "require_degree_symbol": False,
            "answer_unit": unit,
        }

    if task_id == "pythagoras_hypotenuse_decimal_calc":
        a, b = pick_from_pool(_DEC_HYP_PAIRS, NODE_ID, seed, rng, salt=19, occ=occ)
        sum_sq = a * a + b * b
        dec_val, sa_str, latex_str = _sqrt_rounded_2dp(sum_sq)
        v0, v1, v2 = _pick_letters(seed, occ, salt=17)
        unit = _pick_unit(seed, occ, salt=19)
        var = _pick_safe_variable(rng, (v0, v1, v2))
        return {
            "a": a,
            "b": b,
            "sum_sq": sum_sq,
            "ans_sa": sa_str,
            "ans_latex": latex_str,
            "ans_float": float(dec_val),
            "v0": v0,
            "v1": v1,
            "v2": v2,
            "unit": unit,
            "unknown_var": var,
            "x_val": sum_sq,
            "require_degree_symbol": False,
            "answer_unit": unit,
        }

    if task_id == "pythagoras_shorter_side_decimal_calc":
        c, b = pick_from_pool(_DEC_LEG_PAIRS, NODE_ID, seed, rng, salt=23, occ=occ)
        diff_sq = c * c - b * b
        dec_val, sa_str, latex_str = _sqrt_rounded_2dp(diff_sq)
        v0, v1, v2 = _pick_letters(seed, occ, salt=23)
        unit = _pick_unit(seed, occ, salt=29)
        var = _pick_safe_variable(rng, (v0, v1, v2))
        return {
            "c": c,
            "b": b,
            "diff_sq": diff_sq,
            "ans_sa": sa_str,
            "ans_latex": latex_str,
            "ans_float": float(dec_val),
            "v0": v0,
            "v1": v1,
            "v2": v2,
            "unit": unit,
            "unknown_var": var,
            "x_val": diff_sq,
            "require_degree_symbol": False,
            "answer_unit": unit,
        }

    if task_id == "pythagoras_surd_exact_sr":
        a, b, sum_sq = pick_from_pool(_SURD_HYP_PAIRS, NODE_ID, seed, rng, salt=29, occ=occ)
        v0, v1, v2 = _pick_letters(seed, occ, salt=31)
        unit = _pick_unit(seed, occ, salt=37)
        var = _pick_safe_variable(rng, (v0, v1, v2))
        return {
            "a": a,
            "b": b,
            "sum_sq": sum_sq,
            "v0": v0,
            "v1": v1,
            "v2": v2,
            "unit": unit,
            "unknown_var": var,
            "x_val": sum_sq,
            "require_degree_symbol": False,
            "answer_unit": unit,
        }

    if task_id == "pythagoras_converse_test_mcq":
        is_right = (sub_variant == "right") if sub_variant in ("right", "not_right") else (occ % 2 == 0)
        pool = _CONVERSE_RIGHT_TRIPLES if is_right else _CONVERSE_NON_RIGHT_TRIPLES
        a, b, c = pick_from_pool(pool, NODE_ID, seed, rng, salt=37 if is_right else 41, occ=occ)
        v0, v1, v2 = _pick_letters(seed, occ, salt=41 if is_right else 43)
        unit = _pick_unit(seed, occ, salt=47)
        return {
            "is_right": 1 if is_right else 0,
            "sub_variant": "right" if is_right else "not_right",
            "a": a,
            "b": b,
            "c": c,
            "lhs": c * c,
            "rhs": a * a + b * b,
            "v0": v0,
            "v1": v1,
            "v2": v2,
            "unit": unit,
            "x_val": a * a + b * b,
        }

    if task_id == "pythagoras_converse_required_sr":
        a, b, c = pick_from_pool(_CONVERSE_RIGHT_TRIPLES, NODE_ID, seed, rng, salt=43, occ=occ)
        v0, v1, v2 = _pick_letters(seed, occ, salt=53)
        unit = _pick_unit(seed, occ, salt=59)
        var = _pick_safe_variable(rng, (v0, v1, v2))
        return {
            "a": a,
            "b": b,
            "c": c,
            "sum_sq": a * a + b * b,
            "v0": v0,
            "v1": v1,
            "v2": v2,
            "unit": unit,
            "unknown_var": var,
            "x_val": c,
            "require_degree_symbol": False,
            "answer_unit": unit,
        }

    raise ValueError(f"Unsupported task_id '{task_id}' in {NODE_ID}")


def _scaled_right_legs(leg_a: float, leg_b: float) -> tuple[float, float]:
    """Scale right-triangle legs proportionally into clean viewBox pixel lengths."""
    ratio = min(leg_a, leg_b) / max(leg_a, leg_b)
    # Clamp extreme aspect ratios gently so labels stay spacious while preserving visual proportion
    eff_ratio = max(0.46, min(0.92, ratio))
    long_px = 162.0
    short_px = long_px * eff_ratio
    if leg_a <= leg_b:
        return short_px, long_px
    return long_px, short_px


def _build_diagram(task_id: str, params: dict[str, Any], seed: int) -> dict[str, Any]:
    """Construct a validated, Option-B-compliant Pythagoras diagram_spec.

    Converse tasks NEVER draw a 90° square marker before right-angledness is proved!
    """

    def _candidate(s: int, attempt: int) -> dict[str, Any]:
        rng = random.Random(s * 1009 + attempt * 97 + 29)
        rot_deg = _stratified_rot(s, attempt, rng)
        flip_x = bool((s + attempt) % 2 == 1)
        flip_y = bool(((s // 2) + attempt) % 2 == 1)
        v0, v1, v2 = params["v0"], params["v1"], params["v2"]
        unit = params["unit"]

        if task_id == "pythagoras_converse_test_mcq":
            a, b, c = int(params["a"]), int(params["b"]), int(params["c"])
            # Draw accurately to the 3 given side lengths using SSS (ZERO 90° square marker!)
            scale = 172.0 / float(c)
            p0, p2, p1 = solve_triangle_sss(
                (110.0, 195.0), 0.0, float(c) * scale, float(a) * scale, float(b) * scale
            )
            cent: Point2D = (
                (p0[0] + p1[0] + p2[0]) / 3.0,
                (p0[1] + p1[1] + p2[1]) / 3.0,
            )
            points = {
                v0: make_point(*p0, v0, show_dot=True),
                v1: make_point(*p1, v1, show_dot=True),
                v2: make_point(*p2, v2, show_dot=True),
            }
            segments = [
                make_segment(
                    v0,
                    v1,
                    label=format_sa_length_label(a, unit=unit, decimal_places=0),
                    label_offset=_outward_seg_offset(p0, p1, cent, 20.0),
                    seg_id="seg_leg1",
                ),
                make_segment(
                    v1,
                    v2,
                    label=format_sa_length_label(b, unit=unit, decimal_places=0),
                    label_offset=_outward_seg_offset(p1, p2, cent, 20.0),
                    seg_id="seg_leg2",
                ),
                make_segment(
                    v0,
                    v2,
                    label=format_sa_length_label(c, unit=unit, decimal_places=0),
                    label_offset=_outward_seg_offset(p0, p2, cent, 20.0),
                    seg_id="seg_longest",
                ),
            ]
            polygons = [make_polygon([v0, v1, v2], fill="rgba(59, 130, 246, 0.08)")]
            # Strictly NO right-angle marker on converse diagrams!
            raw = build_diagram_spec(
                alt_text=f"Triangle {v0}{v1}{v2} with side lengths {a} {unit}, {b} {unit}, and {c} {unit} (no right-angle marker drawn).",
                points=points,
                segments=segments,
                polygons=polygons,
                angles=[],
            )
            return transform_diagram_spec(raw, rotation_deg=rot_deg, flip_x=flip_x, flip_y=flip_y, margin=22.0)

        if task_id == "pythagoras_converse_required_sr":
            a, b = int(params["a"]), int(params["b"])
            var = params["unknown_var"]
            px_a, px_b = _scaled_right_legs(float(a), float(b))
            # Draw with a slight visual skew (84°) and ZERO right-angle square so learner cannot read 90° off diagram!
            p1, p2, p0 = solve_triangle_sas((115.0, 195.0), 0.0, px_b, 84.0, px_a)
            cent = (
                (p0[0] + p1[0] + p2[0]) / 3.0,
                (p0[1] + p1[1] + p2[1]) / 3.0,
            )
            points = {
                v0: make_point(*p0, v0, show_dot=True),
                v1: make_point(*p1, v1, show_dot=True),
                v2: make_point(*p2, v2, show_dot=True),
            }
            segments = [
                make_segment(
                    v0,
                    v1,
                    label=format_sa_length_label(a, unit=unit, decimal_places=0),
                    label_offset=_outward_seg_offset(p0, p1, cent, 20.0),
                    seg_id="seg_leg1",
                ),
                make_segment(
                    v1,
                    v2,
                    label=format_sa_length_label(b, unit=unit, decimal_places=0),
                    label_offset=_outward_seg_offset(p1, p2, cent, 20.0),
                    seg_id="seg_leg2",
                ),
                make_segment(
                    v0,
                    v2,
                    label=var,
                    label_offset=_outward_seg_offset(p0, p2, cent, 20.0),
                    seg_id="seg_longest",
                ),
            ]
            polygons = [make_polygon([v0, v1, v2], fill="rgba(59, 130, 246, 0.08)")]
            raw = build_diagram_spec(
                alt_text=f"Triangle {v0}{v1}{v2} with sides {v0}{v1} = {a} {unit}, {v1}{v2} = {b} {unit}, and unknown longest side {v0}{v2} = {var} (no right-angle marker drawn).",
                points=points,
                segments=segments,
                polygons=polygons,
                angles=[],
            )
            return transform_diagram_spec(raw, rotation_deg=rot_deg, flip_x=flip_x, flip_y=flip_y, margin=22.0)

        # Right-angled triangles with explicit kind="right" 90° square marker at v1
        if task_id in ("pythagoras_shorter_side_triple_sr", "pythagoras_shorter_side_decimal_calc"):
            leg_b = float(params["b"])
            hyp_c = float(params["c"])
            leg_a = max(2.0, (hyp_c * hyp_c - leg_b * leg_b) ** 0.5)
            px_a, px_b = _scaled_right_legs(leg_a, leg_b)
        else:
            px_a, px_b = _scaled_right_legs(float(params["a"]), float(params["b"]))

        p1, p2, p0 = solve_triangle_sas((115.0, 195.0), 0.0, px_b, 90.0, px_a)
        cent = (
            (p0[0] + p1[0] + p2[0]) / 3.0,
            (p0[1] + p1[1] + p2[1]) / 3.0,
        )
        points = {
            v0: make_point(*p0, v0, show_dot=True),
            v1: make_point(*p1, v1, show_dot=True),
            v2: make_point(*p2, v2, show_dot=True),
        }

        if task_id == "pythagoras_identify_hypotenuse_mcq":
            a, b, c = int(params["a"]), int(params["b"]), int(params["c"])
            lbl_leg1 = None
            lbl_leg2 = None
            lbl_hyp = None
            alt_text = f"Right-angled triangle {v0}{v1}{v2} with a 90 degree right angle at {v1}, opposite side {v0}{v2}."
        elif task_id in ("pythagoras_shorter_side_triple_sr", "pythagoras_shorter_side_decimal_calc"):
            var = params["unknown_var"]
            lbl_leg1 = var
            lbl_leg2 = format_sa_length_label(int(params["b"]), unit=unit, decimal_places=0)
            lbl_hyp = format_sa_length_label(int(params["c"]), unit=unit, decimal_places=0)
            alt_text = f"Right-angled triangle {v0}{v1}{v2} with right angle at {v1}, hypotenuse {v0}{v2} = {lbl_hyp}, leg {v1}{v2} = {lbl_leg2}, and unknown shorter side {v0}{v1} = {var}."
        else:
            var = params["unknown_var"]
            lbl_leg1 = format_sa_length_label(int(params["a"]), unit=unit, decimal_places=0)
            lbl_leg2 = format_sa_length_label(int(params["b"]), unit=unit, decimal_places=0)
            lbl_hyp = var
            alt_text = f"Right-angled triangle {v0}{v1}{v2} with right angle at {v1}, legs {v0}{v1} = {lbl_leg1} and {v1}{v2} = {lbl_leg2}, and unknown hypotenuse {v0}{v2} = {var}."

        segments = [
            make_segment(
                v0,
                v1,
                label=lbl_leg1,
                label_offset=_outward_seg_offset(p0, p1, cent, 20.0) if lbl_leg1 else None,
                seg_id="seg_leg1",
            ),
            make_segment(
                v1,
                v2,
                label=lbl_leg2,
                label_offset=_outward_seg_offset(p1, p2, cent, 20.0) if lbl_leg2 else None,
                seg_id="seg_leg2",
            ),
            make_segment(
                v0,
                v2,
                label=lbl_hyp,
                label_offset=_outward_seg_offset(p0, p2, cent, 20.0) if lbl_hyp else None,
                seg_id="seg_hyp",
            ),
        ]
        polygons = [make_polygon([v0, v1, v2], fill="rgba(16, 185, 129, 0.08)")]
        angles = [make_angle(v1, v0, v2, kind="right", radius=14.0, angle_id="ang_right")]
        raw = build_diagram_spec(
            alt_text=alt_text, points=points, segments=segments, polygons=polygons, angles=angles
        )
        return transform_diagram_spec(raw, rotation_deg=rot_deg, flip_x=flip_x, flip_y=flip_y, margin=22.0)

    return build_validated_diagram(seed, _candidate, strict_audit=True)


def _render_problem(
    task_id: str,
    params: dict[str, Any],
    rng: random.Random,
    *,
    seed: int,
) -> dict[str, Any]:
    diagram = _build_diagram(task_id, params, seed)
    v0, v1, v2 = params["v0"], params["v1"], params["v2"]
    unit = params["unit"]

    if task_id == "pythagoras_identify_hypotenuse_mcq":
        tri_name = params["tri_name"]
        hyp_name = params["hyp_name"]
        leg1_name = params["leg1_name"]
        leg2_name = params["leg2_name"]
        correct_opt_text = f"Side ${hyp_name}$ (opposite $\\angle {v1} = 90^\\circ$)"
        distractors = [
            f"Side ${leg1_name}$ (adjacent to $\\angle {v1} = 90^\\circ$)",
            f"Side ${leg2_name}$ (adjacent to $\\angle {v1} = 90^\\circ$)",
            f"Vertex ${v1}$ (the right-angle corner)",
        ]
        prompt = (
            f"In right-angled $\\triangle {tri_name}$, the $90^\\circ$ right-angle square is marked at vertex ${v1}$. "
            f"Identify the hypotenuse of $\\triangle {tri_name}$."
        )
        steps = [
            f"Locate the $90^\\circ$ right-angle square at vertex ${v1}$.",
            f"Look directly across the triangle from vertex ${v1}$ to find the longest side.",
            f"The hypotenuse is side ${hyp_name}$.",
        ]
        mc_options, correct_opt = build_mc_options(correct_opt_text, distractors, rng, wrap_math=False)
        misconceptions = {
            distractors[0]: f"Side ${leg1_name}$ touches the $90^\\circ$ corner at ${v1}$, so it is a shorter side (leg), not the hypotenuse.",
            distractors[1]: f"Side ${leg2_name}$ touches the $90^\\circ$ corner at ${v1}$, so it is a shorter side (leg), not the hypotenuse.",
        }
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex="Step 1: Which vertex carries the $90^\\circ$ right-angle square?",
                expected_sub_answer_exprs=[v1],
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex=f"Step 2: Name the side directly opposite vertex ${v1}$ (the side that does not include letter ${v1}$).",
                expected_sub_answer_exprs=[correct_opt_text],
            ),
        ]
        return {
            "prompt": prompt,
            "target_list": [correct_opt_text],
            "steps": steps,
            "diagram": diagram,
            "sr_spec": None,
            "retry_spec": None,
            "accepted_setups": None,
            "accepted_reasons": None,
            "mc_options": mc_options,
            "correct_opt": correct_opt,
            "misconceptions": misconceptions,
            "socratic": socratic,
        }

    if task_id == "pythagoras_converse_test_mcq":
        is_right = bool(params["is_right"])
        a, b, c = int(params["a"]), int(params["b"]), int(params["c"])
        lhs, rhs = int(params["lhs"]), int(params["rhs"])
        tri_name = f"{v0}{v1}{v2}"
        if is_right:
            correct_text = f"Yes, $\\angle {v1} = 90^\\circ$ (converse of Pythagoras: ${lhs} = {rhs}$)"
            distractors = [
                f"No, $\\triangle {tri_name}$ is not right-angled (${lhs} \\neq {rhs}$)",
                f"Yes, $\\angle {v0} = 90^\\circ$ (converse of Pythagoras)",
                f"Yes, $\\angle {v2} = 90^\\circ$ (converse of Pythagoras)",
            ]
            steps = [
                f"$\\text{{LHS}} = {v0}{v2}^2$",
                f"$\\text{{LHS}} = {c}^2$",
                f"$\\text{{LHS}} = {lhs}$",
                f"$\\text{{RHS}} = {v0}{v1}^2 + {v1}{v2}^2$",
                f"$\\text{{RHS}} = {a}^2 + {b}^2$",
                f"$\\text{{RHS}} = {a * a} + {b * b}$",
                f"$\\text{{RHS}} = {rhs}$",
                f"Since $\\text{{LHS}} = \\text{{RHS}}$, $\\angle {v1} = 90^\\circ$ ($\\text{{converse of Pythagoras}}$).",
            ]
        else:
            correct_text = f"No, $\\triangle {tri_name}$ is not right-angled ($\\text{{LHS}} = {lhs}$, $\\text{{RHS}} = {rhs}$)"
            distractors = [
                f"Yes, $\\angle {v1} = 90^\\circ$ (converse of Pythagoras)",
                f"Yes, $\\angle {v0} = 90^\\circ$ (converse of Pythagoras)",
                "Cannot be determined without a protractor",
            ]
            steps = [
                f"$\\text{{LHS}} = {v0}{v2}^2$",
                f"$\\text{{LHS}} = {c}^2$",
                f"$\\text{{LHS}} = {lhs}$",
                f"$\\text{{RHS}} = {v0}{v1}^2 + {v1}{v2}^2$",
                f"$\\text{{RHS}} = {a}^2 + {b}^2$",
                f"$\\text{{RHS}} = {a * a} + {b * b}$",
                f"$\\text{{RHS}} = {rhs}$",
                f"Since $\\text{{LHS}} \\neq \\text{{RHS}}$, $\\triangle {tri_name}$ is not right-angled.",
            ]
        prompt = (
            f"Triangle ${tri_name}$ has side lengths ${v0}{v1} = {a}\\text{{ {unit}}}$, "
            f"${v1}{v2} = {b}\\text{{ {unit}}}$, and longest side ${v0}{v2} = {c}\\text{{ {unit}}}$. "
            f"Use the converse of Pythagoras ($\\text{{LHS}} = {v0}{v2}^2$ vs $\\text{{RHS}} = {v0}{v1}^2 + {v1}{v2}^2$) "
            f"to decide whether $\\triangle {tri_name}$ is right-angled."
        )
        mc_options, correct_opt = build_mc_options(correct_text, distractors, rng, wrap_math=False)
        misconceptions = {
            distractors[0]: f"Compare $\\text{{LHS}} = {lhs}$ (from ${c}^2$) with $\\text{{RHS}} = {rhs}$ (from ${a}^2 + {b}^2$) carefully.",
            distractors[1]: f"If $\\text{{LHS}} = \\text{{RHS}}$, the $90^\\circ$ angle lies directly opposite the longest side ${v0}{v2}$, which is $\\angle {v1}$.",
        }
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex=f"Step 1: Compute $\\text{{LHS}} = {c}^2$ (longest side squared) and $\\text{{RHS}} = {a}^2 + {b}^2$.",
                expected_sub_answer_exprs=[str(rhs)],
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex=f"Step 2: Compare ${lhs}$ and ${rhs}$ and select the matching conclusion.",
                expected_sub_answer_exprs=[correct_text],
            ),
        ]
        return {
            "prompt": prompt,
            "target_list": [correct_text],
            "steps": steps,
            "diagram": diagram,
            "sr_spec": None,
            "retry_spec": None,
            "accepted_setups": None,
            "accepted_reasons": None,
            "mc_options": mc_options,
            "correct_opt": correct_opt,
            "misconceptions": misconceptions,
            "socratic": socratic,
        }

    var = params["unknown_var"]

    if task_id == "pythagoras_hypotenuse_triple_sr":
        a, b, c, sum_sq = int(params["a"]), int(params["b"]), int(params["c"]), int(params["sum_sq"])
        reason = "Pythagoras"
        prompt = (
            f"In right-angled $\\triangle {v0}{v1}{v2}$, $\\angle {v1} = 90^\\circ$, "
            f"${v0}{v1} = {a}\\text{{ {unit}}}$, and ${v1}{v2} = {b}\\text{{ {unit}}}$. "
            f"Calculate hypotenuse ${var} = {v0}{v2}$ (in ${unit}$) and select the SA CAPS reason."
        )
        steps = [
            f"${var}^2 = {a}^2 + {b}^2 \\quad (\\text{{Pythagoras}})$",
            f"${var}^2 = {a * a} + {b * b}$",
            f"${var}^2 = {sum_sq}$",
            f"${var} = {c}\\text{{ {unit}}}$",
        ]
        bank = _build_reason_bank(reason, _PYTHAGORAS_REASON_DISTRACTORS, rng)
        retry_spec = {
            "steps": [
                {
                    "row_id": "s1",
                    "label": "Pythagoras Equation & Reason",
                    "equation": f"{var}^2 = {a}^2 + {b}^2",
                    "require_equation": True,
                    "require_reason": True,
                    "reason": reason,
                },
                {
                    "row_id": "s2",
                    "label": "Sum of Squares",
                    "equation": f"{var}^2 = {sum_sq}",
                    "require_equation": True,
                    "require_reason": False,
                },
                {
                    "row_id": "s3",
                    "label": "Final Answer (Square Root)",
                    "equation": f"{var} = {c}",
                    "require_equation": False,
                    "require_reason": False,
                    "unit_suffix": unit,
                },
            ]
        }
        accepted_setups = [
            {"equation": f"{var}^2 = {a}^2 + {b}^2", "reasons": [reason]},
            {"equation": f"{a}^2 + {b}^2 = {var}^2", "reasons": [reason]},
            {"equation": f"{var}^2 = {b}^2 + {a}^2", "reasons": [reason]},
            {"equation": f"{var}^2 = {a * a} + {b * b}", "reasons": [reason]},
        ]
        sr_spec = StatementReasonSpec(
            mode="single_step_reason",
            reason_bank=bank,
            rows=[
                StatementReasonRowPrompt(
                    row_id="r1",
                    statement_prefix_latex=f"${var} =$",
                    statement_placeholder=f"Length in {unit}",
                    unit_suffix=unit,
                )
            ],
            accepted_setups=accepted_setups,
            retry_working_spec=retry_spec,
        )
        mc_options, correct_opt = build_mc_options(
            f"{c}\\text{{ {unit}}}",
            [f"{sum_sq}\\text{{ {unit}}}", f"{a + b}\\text{{ {unit}}}", f"{abs(b - a)}\\text{{ {unit}}}", f"{c + 2}\\text{{ {unit}}}"],
            rng,
            wrap_math=True,
        )
        misconceptions = {
            f"{sum_sq} | {reason}": f"You found ${var}^2 = {sum_sq}$. Take the positive square root to find ${var}$.",
            f"{a + b} | {reason}": f"Square both shorter sides first (${a}^2 + {b}^2$), then take the square root.",
        }
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex=f"Step 1: Write the Theorem of Pythagoras for hypotenuse ${var}$: ${var}^2 = {a}^2 + {b}^2$.",
                expected_sub_answer_exprs=[f"{var}^2 = {a}^2 + {b}^2 | {reason}"],
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex=f"Step 2: Take the positive square root of ${sum_sq}$ and select $\\text{{Pythagoras}}$.",
                expected_sub_answer_exprs=[f"{c} | {reason}"],
            ),
        ]
        return {
            "prompt": prompt,
            "target_list": [f"{c} | {reason}"],
            "steps": steps,
            "diagram": diagram,
            "sr_spec": sr_spec,
            "retry_spec": retry_spec,
            "accepted_setups": accepted_setups,
            "accepted_reasons": [reason],
            "mc_options": mc_options,
            "correct_opt": correct_opt,
            "misconceptions": misconceptions,
            "socratic": socratic,
        }

    if task_id == "pythagoras_shorter_side_triple_sr":
        a, b, c, diff_sq = int(params["a"]), int(params["b"]), int(params["c"]), int(params["diff_sq"])
        reason = "Pythagoras"
        prompt = (
            f"In right-angled $\\triangle {v0}{v1}{v2}$, $\\angle {v1} = 90^\\circ$, hypotenuse "
            f"${v0}{v2} = {c}\\text{{ {unit}}}$, and leg ${v1}{v2} = {b}\\text{{ {unit}}}$. "
            f"Calculate shorter side ${var} = {v0}{v1}$ (in ${unit}$) and select the SA CAPS reason."
        )
        steps = [
            f"${var}^2 + {b}^2 = {c}^2 \\quad (\\text{{Pythagoras}})$",
            f"${var}^2 = {c * c} - {b * b}$",
            f"${var}^2 = {diff_sq}$",
            f"${var} = {a}\\text{{ {unit}}}$",
        ]
        bank = _build_reason_bank(reason, _PYTHAGORAS_REASON_DISTRACTORS, rng)
        retry_spec = {
            "steps": [
                {
                    "row_id": "s1",
                    "label": "Pythagoras Equation & Reason",
                    "equation": f"{var}^2 + {b}^2 = {c}^2",
                    "require_equation": True,
                    "require_reason": True,
                    "reason": reason,
                },
                {
                    "row_id": "s2",
                    "label": "Subtract Squares",
                    "equation": f"{var}^2 = {diff_sq}",
                    "require_equation": True,
                    "require_reason": False,
                },
                {
                    "row_id": "s3",
                    "label": "Final Answer (Square Root)",
                    "equation": f"{var} = {a}",
                    "require_equation": False,
                    "require_reason": False,
                    "unit_suffix": unit,
                },
            ]
        }
        accepted_setups = [
            {"equation": f"{var}^2 + {b}^2 = {c}^2", "reasons": [reason]},
            {"equation": f"{c}^2 = {var}^2 + {b}^2", "reasons": [reason]},
            {"equation": f"{var}^2 = {c}^2 - {b}^2", "reasons": [reason]},
            {"equation": f"{var}^2 = {c * c} - {b * b}", "reasons": [reason]},
        ]
        sr_spec = StatementReasonSpec(
            mode="single_step_reason",
            reason_bank=bank,
            rows=[
                StatementReasonRowPrompt(
                    row_id="r1",
                    statement_prefix_latex=f"${var} =$",
                    statement_placeholder=f"Length in {unit}",
                    unit_suffix=unit,
                )
            ],
            accepted_setups=accepted_setups,
            retry_working_spec=retry_spec,
        )
        mc_options, correct_opt = build_mc_options(
            f"{a}\\text{{ {unit}}}",
            [f"{diff_sq}\\text{{ {unit}}}", f"{c + b}\\text{{ {unit}}}", f"{c - b}\\text{{ {unit}}}", f"{a + 2}\\text{{ {unit}}}"],
            rng,
            wrap_math=True,
        )
        misconceptions = {
            f"{c + b} | {reason}": "To find a shorter side, subtract the known leg squared from the hypotenuse squared: $a^2 = c^2 - b^2$.",
            f"{diff_sq} | {reason}": f"You found ${var}^2 = {diff_sq}$. Take the positive square root to find ${var}$.",
        }
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex=f"Step 1: Since ${v0}{v2} = {c}$ is the hypotenuse, subtract: ${var}^2 = {c}^2 - {b}^2$.",
                expected_sub_answer_exprs=[f"{var}^2 = {c}^2 - {b}^2 | {reason}"],
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex=f"Step 2: Take the positive square root of ${diff_sq}$ and select $\\text{{Pythagoras}}$.",
                expected_sub_answer_exprs=[f"{a} | {reason}"],
            ),
        ]
        return {
            "prompt": prompt,
            "target_list": [f"{a} | {reason}"],
            "steps": steps,
            "diagram": diagram,
            "sr_spec": sr_spec,
            "retry_spec": retry_spec,
            "accepted_setups": accepted_setups,
            "accepted_reasons": [reason],
            "mc_options": mc_options,
            "correct_opt": correct_opt,
            "misconceptions": misconceptions,
            "socratic": socratic,
        }

    if task_id == "pythagoras_hypotenuse_decimal_calc":
        a, b, sum_sq = int(params["a"]), int(params["b"]), int(params["sum_sq"])
        ans_sa, ans_latex = str(params["ans_sa"]), str(params["ans_latex"])
        reason = "Pythagoras"
        prompt = (
            f"In right-angled $\\triangle {v0}{v1}{v2}$, $\\angle {v1} = 90^\\circ$, "
            f"${v0}{v1} = {a}\\text{{ {unit}}}$, and ${v1}{v2} = {b}\\text{{ {unit}}}$. "
            f"Calculate hypotenuse ${var} = {v0}{v2}$ (in ${unit}$) correct to $2$ decimal places "
            f"using a decimal comma, and select the SA CAPS reason."
        )
        steps = [
            f"${var}^2 = {a}^2 + {b}^2 \\quad (\\text{{Pythagoras}})$",
            f"${var}^2 = {a * a} + {b * b}$",
            f"${var}^2 = {sum_sq}$",
            f"${var} = \\sqrt{{{sum_sq}}}$",
            f"${var} \\approx {ans_latex}\\text{{ {unit}}}$",
        ]
        bank = _build_reason_bank(reason, _PYTHAGORAS_REASON_DISTRACTORS, rng)
        retry_spec = {
            "steps": [
                {
                    "row_id": "s1",
                    "label": "Pythagoras Equation & Reason",
                    "equation": f"{var}^2 = {a}^2 + {b}^2",
                    "require_equation": True,
                    "require_reason": True,
                    "reason": reason,
                },
                {
                    "row_id": "s2",
                    "label": "Sum of Squares",
                    "equation": f"{var}^2 = {sum_sq}",
                    "require_equation": True,
                    "require_reason": False,
                },
                {
                    "row_id": "s3",
                    "label": "Final Answer (2 Decimal Places)",
                    "equation": f"{var} = {ans_sa}",
                    "require_equation": False,
                    "require_reason": False,
                    "unit_suffix": unit,
                },
            ]
        }
        accepted_setups = [
            {"equation": f"{var}^2 = {a}^2 + {b}^2", "reasons": [reason]},
            {"equation": f"{a}^2 + {b}^2 = {var}^2", "reasons": [reason]},
            {"equation": f"{var}^2 = {b}^2 + {a}^2", "reasons": [reason]},
        ]
        sr_spec = StatementReasonSpec(
            mode="single_step_reason",
            reason_bank=bank,
            rows=[
                StatementReasonRowPrompt(
                    row_id="r1",
                    statement_prefix_latex=f"${var} =$",
                    statement_placeholder=f"Length in {unit} (2 d.p.)",
                    unit_suffix=unit,
                )
            ],
            accepted_setups=accepted_setups,
            accepted_reasons=[reason],
            accepted_paths=accepted_setups,
            retry_working_spec=retry_spec,
        )
        _, diff_sa, diff_latex = _sqrt_rounded_2dp(abs(b * b - a * a))
        _, plus_sa, plus_latex = _sqrt_rounded_2dp(sum_sq + 10)
        mc_options, correct_opt = build_mc_options(
            f"{ans_latex}\\text{{ {unit}}}",
            [f"{sum_sq}\\text{{ {unit}}}", f"{a + b}\\text{{ {unit}}}", f"{diff_latex}\\text{{ {unit}}}", f"{plus_latex}\\text{{ {unit}}}"],
            rng,
            wrap_math=True,
        )
        misconceptions = {
            f"{sum_sq} | {reason}": f"You found ${var}^2 = {sum_sq}$. Take the square root and round to $2$ decimal places.",
            f"{a + b} | {reason}": f"Square ${a}$ and ${b}$ first, add the squares, and then take the square root.",
            f"{diff_sa} | {reason}": "To find the hypotenuse, add the squares of the two shorter sides rather than subtracting.",
        }
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex=f"Step 1: Apply Pythagoras to find ${var}^2 = {a}^2 + {b}^2$.",
                expected_sub_answer_exprs=[f"{var}^2 = {a}^2 + {b}^2 | {reason}"],
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex=f"Step 2: Take $\\sqrt{{{sum_sq}}}$ rounded to $2$ decimal places using a decimal comma and select $\\text{{Pythagoras}}$.",
                expected_sub_answer_exprs=[f"{ans_sa} | {reason}"],
            ),
        ]
        return {
            "prompt": prompt,
            "target_list": [f"{ans_sa} | {reason}"],
            "steps": steps,
            "diagram": diagram,
            "sr_spec": sr_spec,
            "retry_spec": retry_spec,
            "accepted_setups": accepted_setups,
            "accepted_reasons": [reason],
            "mc_options": mc_options,
            "correct_opt": correct_opt,
            "misconceptions": misconceptions,
            "socratic": socratic,
        }

    if task_id == "pythagoras_shorter_side_decimal_calc":
        c, b, diff_sq = int(params["c"]), int(params["b"]), int(params["diff_sq"])
        ans_sa, ans_latex = str(params["ans_sa"]), str(params["ans_latex"])
        reason = "Pythagoras"
        prompt = (
            f"In right-angled $\\triangle {v0}{v1}{v2}$, $\\angle {v1} = 90^\\circ$, hypotenuse "
            f"${v0}{v2} = {c}\\text{{ {unit}}}$, and leg ${v1}{v2} = {b}\\text{{ {unit}}}$. "
            f"Calculate shorter side ${var} = {v0}{v1}$ (in ${unit}$) correct to $2$ decimal places "
            f"using a decimal comma, and select the SA CAPS reason."
        )
        steps = [
            f"${var}^2 + {b}^2 = {c}^2 \\quad (\\text{{Pythagoras}})$",
            f"${var}^2 = {c * c} - {b * b}$",
            f"${var}^2 = {diff_sq}$",
            f"${var} = \\sqrt{{{diff_sq}}}$",
            f"${var} \\approx {ans_latex}\\text{{ {unit}}}$",
        ]
        bank = _build_reason_bank(reason, _PYTHAGORAS_REASON_DISTRACTORS, rng)
        retry_spec = {
            "steps": [
                {
                    "row_id": "s1",
                    "label": "Pythagoras Equation & Reason",
                    "equation": f"{var}^2 = {c}^2 - {b}^2",
                    "require_equation": True,
                    "require_reason": True,
                    "reason": reason,
                },
                {
                    "row_id": "s2",
                    "label": "Subtract Squares",
                    "equation": f"{var}^2 = {diff_sq}",
                    "require_equation": True,
                    "require_reason": False,
                },
                {
                    "row_id": "s3",
                    "label": "Final Answer (2 Decimal Places)",
                    "equation": f"{var} = {ans_sa}",
                    "require_equation": False,
                    "require_reason": False,
                    "unit_suffix": unit,
                },
            ]
        }
        accepted_setups = [
            {"equation": f"{var}^2 = {c}^2 - {b}^2", "reasons": [reason]},
            {"equation": f"{var}^2 + {b}^2 = {c}^2", "reasons": [reason]},
            {"equation": f"{c}^2 = {var}^2 + {b}^2", "reasons": [reason]},
        ]
        sr_spec = StatementReasonSpec(
            mode="single_step_reason",
            reason_bank=bank,
            rows=[
                StatementReasonRowPrompt(
                    row_id="r1",
                    statement_prefix_latex=f"${var} =$",
                    statement_placeholder=f"Length in {unit} (2 d.p.)",
                    unit_suffix=unit,
                )
            ],
            accepted_setups=accepted_setups,
            accepted_reasons=[reason],
            accepted_paths=accepted_setups,
            retry_working_spec=retry_spec,
        )
        _, added_sa, added_latex = _sqrt_rounded_2dp(c * c + b * b)
        mc_options, correct_opt = build_mc_options(
            f"{ans_latex}\\text{{ {unit}}}",
            [f"{added_latex}\\text{{ {unit}}}", f"{diff_sq}\\text{{ {unit}}}", f"{c - b}\\text{{ {unit}}}", f"{c + b}\\text{{ {unit}}}"],
            rng,
            wrap_math=True,
        )
        misconceptions = {
            f"{added_sa} | {reason}": "You added the squares instead of subtracting. For a shorter side, use $a^2 = c^2 - b^2$.",
            f"{diff_sq} | {reason}": f"You found ${var}^2 = {diff_sq}$. Take the positive square root and round to $2$ decimal places.",
        }
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex=f"Step 1: Since ${c}$ is the hypotenuse, subtract: ${var}^2 = {c}^2 - {b}^2$.",
                expected_sub_answer_exprs=[f"{var}^2 = {c}^2 - {b}^2 | {reason}"],
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex=f"Step 2: Calculate $\\sqrt{{{diff_sq}}}$ correct to $2$ decimal places using a decimal comma and select $\\text{{Pythagoras}}$.",
                expected_sub_answer_exprs=[f"{ans_sa} | {reason}"],
            ),
        ]
        return {
            "prompt": prompt,
            "target_list": [f"{ans_sa} | {reason}"],
            "steps": steps,
            "diagram": diagram,
            "sr_spec": sr_spec,
            "retry_spec": retry_spec,
            "accepted_setups": accepted_setups,
            "accepted_reasons": [reason],
            "mc_options": mc_options,
            "correct_opt": correct_opt,
            "misconceptions": misconceptions,
            "socratic": socratic,
        }

    if task_id == "pythagoras_surd_exact_sr":
        a, b, sum_sq = int(params["a"]), int(params["b"]), int(params["sum_sq"])
        reason = "Pythagoras"
        prompt = (
            f"In right-angled $\\triangle {v0}{v1}{v2}$, $\\angle {v1} = 90^\\circ$, "
            f"${v0}{v1} = {a}\\text{{ {unit}}}$, and ${v1}{v2} = {b}\\text{{ {unit}}}$. "
            f"Find hypotenuse ${var} = {v0}{v2}$ in exact surd form (e.g. `sqrt({sum_sq})`) and select the SA CAPS reason."
        )
        steps = [
            f"${var}^2 = {a}^2 + {b}^2 \\quad (\\text{{Pythagoras}})$",
            f"${var}^2 = {a * a} + {b * b}$",
            f"${var}^2 = {sum_sq}$",
            f"${var} = \\sqrt{{{sum_sq}}}\\text{{ {unit}}}$",
        ]
        bank = _build_reason_bank(reason, _PYTHAGORAS_REASON_DISTRACTORS, rng)
        retry_spec = {
            "steps": [
                {
                    "row_id": "s1",
                    "label": "Pythagoras Equation & Reason",
                    "equation": f"{var}^2 = {a}^2 + {b}^2",
                    "require_equation": True,
                    "require_reason": True,
                    "reason": reason,
                },
                {
                    "row_id": "s2",
                    "label": "Sum of Squares",
                    "equation": f"{var}^2 = {sum_sq}",
                    "require_equation": True,
                    "require_reason": False,
                },
                {
                    "row_id": "s3",
                    "label": "Exact Surd Length",
                    "equation": f"{var} = sqrt({sum_sq})",
                    "require_equation": False,
                    "require_reason": False,
                    "unit_suffix": unit,
                },
            ]
        }
        accepted_setups = [
            {"equation": f"{var}^2 = {a}^2 + {b}^2", "reasons": [reason]},
            {"equation": f"{a}^2 + {b}^2 = {var}^2", "reasons": [reason]},
            {"equation": f"{var}^2 = {b}^2 + {a}^2", "reasons": [reason]},
        ]
        sr_spec = StatementReasonSpec(
            mode="single_step_reason",
            reason_bank=bank,
            rows=[
                StatementReasonRowPrompt(
                    row_id="r1",
                    statement_prefix_latex=f"${var} =$",
                    statement_placeholder="Exact surd, e.g. sqrt(29)",
                    unit_suffix=unit,
                )
            ],
            accepted_setups=accepted_setups,
            retry_working_spec=retry_spec,
        )
        mc_options, correct_opt = build_mc_options(
            f"\\sqrt{{{sum_sq}}}\\text{{ {unit}}}",
            [f"{sum_sq}\\text{{ {unit}}}", f"\\sqrt{{{a + b}}}\\text{{ {unit}}}", f"\\sqrt{{{abs(b * b - a * a)}}}\\text{{ {unit}}}", f"{a + b}\\text{{ {unit}}}"],
            rng,
            wrap_math=True,
        )
        misconceptions = {
            f"{sum_sq} | {reason}": f"Do not forget the square root sign: ${var} = \\sqrt{{{sum_sq}}}\\text{{ {unit}}}$.",
            f"sqrt({a + b}) | {reason}": f"Square both legs first (${a}^2 + {b}^2 = {sum_sq}$) before taking the square root.",
        }
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex=f"Step 1: Add the squares of both legs: ${var}^2 = {a}^2 + {b}^2$.",
                expected_sub_answer_exprs=[f"{var}^2 = {a}^2 + {b}^2 | {reason}"],
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex=f"Step 2: Write the exact surd `sqrt({sum_sq})` and select $\\text{{Pythagoras}}$.",
                expected_sub_answer_exprs=[f"sqrt({sum_sq}) | {reason}"],
            ),
        ]
        return {
            "prompt": prompt,
            "target_list": [f"sqrt({sum_sq}) | {reason}"],
            "steps": steps,
            "diagram": diagram,
            "sr_spec": sr_spec,
            "retry_spec": retry_spec,
            "accepted_setups": accepted_setups,
            "accepted_reasons": [reason],
            "mc_options": mc_options,
            "correct_opt": correct_opt,
            "misconceptions": misconceptions,
            "socratic": socratic,
        }

    # pythagoras_converse_required_sr
    a, b, c, sum_sq = int(params["a"]), int(params["b"]), int(params["c"]), int(params["sum_sq"])
    reason = "Pythagoras"
    prompt = (
        f"In $\\triangle {v0}{v1}{v2}$, side ${v0}{v1} = {a}\\text{{ {unit}}}$ and side ${v1}{v2} = {b}\\text{{ {unit}}}$. "
        f"For $\\triangle {v0}{v1}{v2}$ to be right-angled at $\\angle {v1} = 90^\\circ$, "
        f"calculate the required length of longest side ${var} = {v0}{v2}$ (in ${unit}$) and select the SA CAPS reason."
    )
    steps = [
        f"${var}^2 = {a}^2 + {b}^2 \\quad (\\text{{Pythagoras}})$",
        f"${var}^2 = {a * a} + {b * b}$",
        f"${var}^2 = {sum_sq}$",
        f"${var} = {c}\\text{{ {unit}}}$",
    ]
    bank = _build_reason_bank(reason, _PYTHAGORAS_REASON_DISTRACTORS, rng)
    retry_spec = {
        "steps": [
            {
                "row_id": "s1",
                "label": "Pythagoras Equation & Reason",
                "equation": f"{var}^2 = {a}^2 + {b}^2",
                "require_equation": True,
                "require_reason": True,
                "reason": reason,
            },
            {
                "row_id": "s2",
                "label": "Sum of Squares",
                "equation": f"{var}^2 = {sum_sq}",
                "require_equation": True,
                "require_reason": False,
            },
            {
                "row_id": "s3",
                "label": "Final Answer (Square Root)",
                "equation": f"{var} = {c}",
                "require_equation": False,
                "require_reason": False,
                "unit_suffix": unit,
            },
        ]
    }
    accepted_setups = [
        {"equation": f"{var}^2 = {a}^2 + {b}^2", "reasons": [reason]},
        {"equation": f"{a}^2 + {b}^2 = {var}^2", "reasons": [reason]},
        {"equation": f"{var}^2 = {b}^2 + {a}^2", "reasons": [reason]},
    ]
    sr_spec = StatementReasonSpec(
        mode="single_step_reason",
        reason_bank=bank,
        rows=[
            StatementReasonRowPrompt(
                row_id="r1",
                statement_prefix_latex=f"${var} =$",
                statement_placeholder=f"Length in {unit}",
                unit_suffix=unit,
            )
        ],
        accepted_setups=accepted_setups,
        retry_working_spec=retry_spec,
    )
    mc_options, correct_opt = build_mc_options(
        f"{c}\\text{{ {unit}}}",
        [f"{sum_sq}\\text{{ {unit}}}", f"{a + b}\\text{{ {unit}}}", f"{abs(b - a)}\\text{{ {unit}}}", f"{c + 2}\\text{{ {unit}}}"],
        rng,
        wrap_math=True,
    )
    misconceptions = {
        f"{sum_sq} | {reason}": f"You computed ${var}^2 = {sum_sq}$. Take the positive square root to find ${var}$.",
        f"{a + b} | {reason}": "Use the Theorem of Pythagoras ($c^2 = a^2 + b^2$) rather than adding $a + b$ directly.",
    }
    socratic = [
        SocraticStepServerOnly(
            step_index=0,
            hint_sa_latex=f"Step 1: With $\\angle {v1} = 90^\\circ$, apply the Theorem of Pythagoras: ${var}^2 = {a}^2 + {b}^2$.",
            expected_sub_answer_exprs=[f"{var}^2 = {a}^2 + {b}^2 | {reason}"],
        ),
        SocraticStepServerOnly(
            step_index=1,
            hint_sa_latex=f"Step 2: Take the positive square root of ${sum_sq}$ and select $\\text{{Pythagoras}}$.",
            expected_sub_answer_exprs=[f"{c} | {reason}"],
        ),
    ]
    return {
        "prompt": prompt,
        "target_list": [f"{c} | {reason}"],
        "steps": steps,
        "diagram": diagram,
        "sr_spec": sr_spec,
        "retry_spec": retry_spec,
        "accepted_setups": accepted_setups,
        "accepted_reasons": [reason],
        "mc_options": mc_options,
        "correct_opt": correct_opt,
        "misconceptions": misconceptions,
        "socratic": socratic,
    }


def _build_worked_example(
    task_id: str,
    we_params: dict[str, Any],
    seed: int,
    spec_title: str,
) -> Any:
    diagram = _build_diagram(task_id, we_params, seed)
    v0, v1, v2 = we_params["v0"], we_params["v1"], we_params["v2"]
    unit = we_params["unit"]

    if task_id == "pythagoras_identify_hypotenuse_mcq":
        a, b, c = int(we_params["a"]), int(we_params["b"]), int(we_params["c"])
        safe_var = _pick_safe_variable(random.Random(seed + 13), (v0, v1, v2))
        return build_geometry_worked_example(
            rule_summary_sa_latex=_RULE_SUMMARY,
            example_prompt_sa_latex=(
                f"In right-angled $\\triangle {v0}{v1}{v2}$, $\\angle {v1} = 90^\\circ$ so ${v0}{v2}$ is the hypotenuse. "
                f"If legs are ${a}\\text{{ {unit}}}$ and ${b}\\text{{ {unit}}}$, find hypotenuse ${safe_var} = {v0}{v2}$."
            ),
            solution_steps=[
                f"${safe_var}^2 = {a}^2 + {b}^2$ (Pythagoras)",
                f"${safe_var}^2 = {a * a + b * b}$",
            ],
            step_labels=[
                "The hypotenuse lies directly opposite the 90° corner",
                "Sum the squares of both legs",
            ],
            step_highlight_ids=[["ang_right", "seg_hyp"], ["seg_leg1", "seg_leg2", "seg_hyp"]],
            faded_step_prompt_latex=f"${safe_var} = \\square$",
            faded_step_canonical_answer=str(c),
            notebook_title=spec_title,
            diagram_spec=diagram,
        )

    if task_id == "pythagoras_converse_test_mcq":
        a, b, c, lhs, rhs = (
            int(we_params["a"]),
            int(we_params["b"]),
            int(we_params["c"]),
            int(we_params["lhs"]),
            int(we_params["rhs"]),
        )
        safe_var = _pick_safe_variable(random.Random(seed + 19), (v0, v1, v2))
        return build_geometry_worked_example(
            rule_summary_sa_latex=_RULE_SUMMARY,
            example_prompt_sa_latex=(
                f"Triangle ${v0}{v1}{v2}$ has sides ${a}\\text{{ {unit}}}$, ${b}\\text{{ {unit}}}$, and longest side "
                f"${c}\\text{{ {unit}}}$. Compute ${safe_var} = {a}^2 + {b}^2$ ($\\text{{RHS}}$) to compare with $\\text{{LHS}} = {lhs}$ (from ${c}^2$)."
            ),
            solution_steps=[
                f"$\\text{{LHS}} = {c}^2$",
                f"$\\text{{LHS}} = {lhs}$",
                f"${safe_var} = {a * a} + {b * b}$",
            ],
            step_labels=[
                "Write LHS as the longest side squared",
                "Evaluate the square of the longest side",
                "Sum the squares of the two shorter sides for the RHS",
            ],
            step_highlight_ids=[["seg_longest"], ["seg_longest"], ["seg_leg1", "seg_leg2"]],
            faded_step_prompt_latex=f"${safe_var} = \\square$",
            faded_step_canonical_answer=str(rhs),
            notebook_title=spec_title,
            diagram_spec=diagram,
        )

    var = we_params["unknown_var"]

    if task_id == "pythagoras_hypotenuse_triple_sr":
        a, b, c, sum_sq = int(we_params["a"]), int(we_params["b"]), int(we_params["c"]), int(we_params["sum_sq"])
        return build_geometry_worked_example(
            rule_summary_sa_latex=_RULE_SUMMARY,
            example_prompt_sa_latex=(
                f"In right-angled $\\triangle {v0}{v1}{v2}$, $\\angle {v1} = 90^\\circ$, "
                f"${v0}{v1} = {a}\\text{{ {unit}}}$, and ${v1}{v2} = {b}\\text{{ {unit}}}$. Find hypotenuse ${var} = {v0}{v2}$."
            ),
            solution_steps=[
                f"${var}^2 = {a}^2 + {b}^2$ (Pythagoras)",
                f"${var}^2 = {sum_sq}$",
            ],
            step_labels=[
                "Apply Pythagoras with the hypotenuse on the LHS",
                "Add the squares of both legs",
            ],
            step_highlight_ids=[["ang_right", "seg_leg1", "seg_leg2", "seg_hyp"], ["seg_hyp"]],
            faded_step_prompt_latex=f"${var} = \\square$",
            faded_step_canonical_answer=str(c),
            notebook_title=spec_title,
            diagram_spec=diagram,
        )

    if task_id == "pythagoras_shorter_side_triple_sr":
        a, b, c, diff_sq = int(we_params["a"]), int(we_params["b"]), int(we_params["c"]), int(we_params["diff_sq"])
        return build_geometry_worked_example(
            rule_summary_sa_latex=_RULE_SUMMARY,
            example_prompt_sa_latex=(
                f"In right-angled $\\triangle {v0}{v1}{v2}$, $\\angle {v1} = 90^\\circ$, hypotenuse "
                f"${v0}{v2} = {c}\\text{{ {unit}}}$, and ${v1}{v2} = {b}\\text{{ {unit}}}$. Find shorter side ${var} = {v0}{v1}$."
            ),
            solution_steps=[
                f"${var}^2 + {b}^2 = {c}^2$ (Pythagoras)",
                f"${var}^2 = {c * c} - {b * b}$",
                f"${var}^2 = {diff_sq}$",
            ],
            step_labels=[
                "Write Pythagoras with the hypotenuse squared alone",
                "Subtract the known leg squared from the hypotenuse squared",
                "Simplify the difference before taking the square root",
            ],
            step_highlight_ids=[["ang_right", "seg_hyp", "seg_leg2"], ["seg_hyp", "seg_leg1"], ["seg_leg1"]],
            faded_step_prompt_latex=f"${var} = \\square$",
            faded_step_canonical_answer=str(a),
            notebook_title=spec_title,
            diagram_spec=diagram,
        )

    if task_id == "pythagoras_hypotenuse_decimal_calc":
        a, b, sum_sq = int(we_params["a"]), int(we_params["b"]), int(we_params["sum_sq"])
        ans_sa = str(we_params["ans_sa"])
        return build_geometry_worked_example(
            rule_summary_sa_latex=_RULE_SUMMARY,
            example_prompt_sa_latex=(
                f"In right-angled $\\triangle {v0}{v1}{v2}$, $\\angle {v1} = 90^\\circ$, "
                f"${v0}{v1} = {a}\\text{{ {unit}}}$, and ${v1}{v2} = {b}\\text{{ {unit}}}$. "
                f"Calculate hypotenuse ${var} = {v0}{v2}$ correct to $2$ decimal places."
            ),
            solution_steps=[
                f"${var}^2 = {a}^2 + {b}^2$ (Pythagoras)",
                f"${var}^2 = {sum_sq}$",
                f"${var} = \\sqrt{{{sum_sq}}}$",
            ],
            step_labels=[
                "Apply the Theorem of Pythagoras",
                "Sum the squares of both legs",
                "Take the positive square root and round to 2 decimal places",
            ],
            step_highlight_ids=[["ang_right", "seg_leg1", "seg_leg2"], ["seg_hyp"], ["seg_hyp"]],
            faded_step_prompt_latex=f"${var} = \\square$",
            faded_step_canonical_answer=ans_sa,
            notebook_title=spec_title,
            diagram_spec=diagram,
        )

    if task_id == "pythagoras_shorter_side_decimal_calc":
        c, b, diff_sq = int(we_params["c"]), int(we_params["b"]), int(we_params["diff_sq"])
        ans_sa = str(we_params["ans_sa"])
        return build_geometry_worked_example(
            rule_summary_sa_latex=_RULE_SUMMARY,
            example_prompt_sa_latex=(
                f"In right-angled $\\triangle {v0}{v1}{v2}$, $\\angle {v1} = 90^\\circ$, hypotenuse "
                f"${v0}{v2} = {c}\\text{{ {unit}}}$, and ${v1}{v2} = {b}\\text{{ {unit}}}$. "
                f"Calculate shorter side ${var} = {v0}{v1}$ correct to $2$ decimal places."
            ),
            solution_steps=[
                f"${var}^2 = {c}^2 - {b}^2$ (Pythagoras)",
                f"${var}^2 = {diff_sq}$",
                f"${var} = \\sqrt{{{diff_sq}}}$",
            ],
            step_labels=[
                "Subtract the known leg squared from the hypotenuse squared",
                "Simplify the difference",
                "Take the positive square root and round to 2 decimal places",
            ],
            step_highlight_ids=[["ang_right", "seg_hyp", "seg_leg2"], ["seg_leg1"], ["seg_leg1"]],
            faded_step_prompt_latex=f"${var} = \\square$",
            faded_step_canonical_answer=ans_sa,
            notebook_title=spec_title,
            diagram_spec=diagram,
        )

    if task_id == "pythagoras_surd_exact_sr":
        a, b, sum_sq = int(we_params["a"]), int(we_params["b"]), int(we_params["sum_sq"])
        return build_geometry_worked_example(
            rule_summary_sa_latex=_RULE_SUMMARY,
            example_prompt_sa_latex=(
                f"In right-angled $\\triangle {v0}{v1}{v2}$, $\\angle {v1} = 90^\\circ$, "
                f"${v0}{v1} = {a}\\text{{ {unit}}}$, and ${v1}{v2} = {b}\\text{{ {unit}}}$. "
                f"Find hypotenuse ${var} = {v0}{v2}$ in exact surd form."
            ),
            solution_steps=[
                f"${var}^2 = {a}^2 + {b}^2$ (Pythagoras)",
                f"${var}^2 = {sum_sq}$",
            ],
            step_labels=[
                "Apply Pythagoras to the two shorter sides",
                "Add both squares before taking the exact square root",
            ],
            step_highlight_ids=[["ang_right", "seg_leg1", "seg_leg2"], ["seg_hyp"]],
            faded_step_prompt_latex=f"${var} = \\square$",
            faded_step_canonical_answer=f"sqrt({sum_sq})",
            notebook_title=spec_title,
            diagram_spec=diagram,
        )

    # pythagoras_converse_required_sr
    a, b, c, sum_sq = int(we_params["a"]), int(we_params["b"]), int(we_params["c"]), int(we_params["sum_sq"])
    return build_geometry_worked_example(
        rule_summary_sa_latex=_RULE_SUMMARY,
        example_prompt_sa_latex=(
            f"In $\\triangle {v0}{v1}{v2}$, ${v0}{v1} = {a}\\text{{ {unit}}}$ and ${v1}{v2} = {b}\\text{{ {unit}}}$. "
            f"For $\\triangle {v0}{v1}{v2}$ to be right-angled at $\\angle {v1} = 90^\\circ$, find longest side ${var} = {v0}{v2}$."
        ),
        solution_steps=[
            f"${var}^2 = {a}^2 + {b}^2$ (Pythagoras)",
            f"${var}^2 = {sum_sq}$",
        ],
        step_labels=[
            "Apply Pythagoras so the longest side squared equals the sum of the other two squares",
            "Sum both squares before taking the positive square root",
        ],
        step_highlight_ids=[["seg_leg1", "seg_leg2", "seg_longest"], ["seg_longest"]],
        faded_step_prompt_latex=f"${var} = \\square$",
        faded_step_canonical_answer=str(c),
        notebook_title=spec_title,
        diagram_spec=diagram,
    )


@register_node_generator(NODE_ID)
class TheoremOfPythagorasGenerator(QuestionGenerator):
    """Atomic micro-generator for gr9_ssg_005: Theorem of Pythagoras and Its Converse."""

    def generate(
        self,
        node: NodeRecord,
        cognitive_level: int = 2,
        seed: int | None = None,
        is_placement_mc: bool = False,
    ) -> GeneratedProblemBundle:
        spec = load_node_spec(NODE_ID)
        eff_seed = seed if seed is not None else random.randint(1, 10_000)
        rng = make_rng(NODE_ID, cognitive_level, eff_seed)
        task_id, sub_variant, occ = select_cycled_slot(_TIER_SLOTS, cognitive_level, eff_seed, rng)
        task = find_task_by_id(spec, task_id, NODE_ID)

        params = _sample_task_params(task_id, rng, seed=eff_seed, sub_variant=sub_variant, occ=occ)
        rendered = _render_problem(task_id, params, rng, seed=eff_seed)
        if rendered["retry_spec"] is not None:
            params["retry_working_spec"] = rendered["retry_spec"]
        if rendered["accepted_setups"] is not None:
            params["accepted_setups"] = rendered["accepted_setups"]
        if rendered["accepted_reasons"] is not None:
            params["accepted_reasons"] = rendered["accepted_reasons"]

        we_params = params
        for retry in range(1, 30):
            cand_rng = make_rng(NODE_ID, cognitive_level, eff_seed, salt=743 + retry * 17)
            cand_sub = None if task_id in ("pythagoras_identify_hypotenuse_mcq", "pythagoras_converse_test_mcq") else sub_variant
            cand = _sample_task_params(
                task_id,
                cand_rng,
                seed=eff_seed + 13 + retry,
                sub_variant=cand_sub,
                occ=occ + 3 + retry,
            )
            if cand == params:
                continue
            if cand.get("x_val") == params.get("x_val"):
                continue
            we_params = cand
            break

        reason_suffix = (
            rendered["target_list"][0].split("|", 1)[1].strip()
            if rendered["sr_spec"] is not None and "|" in rendered["target_list"][0]
            else None
        )
        misconceptions = sanitize_geometry_misconceptions(
            rendered["misconceptions"],
            canonical_expr_strings=rendered["target_list"],
            socratic_steps=rendered["socratic"],
            fallback_base=int(params.get("x_val", 15)),
            reason_suffix=reason_suffix,
        )

        worked_example = _build_worked_example(
            task_id,
            we_params,
            seed=eff_seed + 650,
            spec_title=spec["title"],
        )

        return build_spec_bundle(
            node_id=NODE_ID,
            cognitive_level=cognitive_level,
            seed=seed,
            task=task,
            params=params,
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
            diagram_spec=rendered["diagram"],
            statement_reason_spec=rendered["sr_spec"],
            retry_working_spec=rendered["retry_spec"],
            accepted_setups=rendered["accepted_setups"],
            accepted_reasons=rendered["accepted_reasons"],
        )
