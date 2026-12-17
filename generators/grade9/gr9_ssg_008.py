"""Standalone micro-generator for gr9_ssg_008: Straight-Line Angle Rules."""

from __future__ import annotations

import random
from collections.abc import Sequence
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
    build_diagram_spec,
    format_sa_angle_label,
    make_angle,
    make_point,
    make_segment,
    point_on_ray,
    transform_diagram_spec,
)
from generators.grade9._geometry_layout import build_validated_diagram
from generators.grade9._geometry_preview import _pick_safe_variable

NODE_ID = "gr9_ssg_008"

_RULE_SUMMARY = (
    "**Straight-Line Angle Rules (SA CAPS):**\n"
    "1. **Naming Angles:** Put the vertex letter in the middle ($\\angle PQS$ or $P\\hat{Q}S$), or use numbered notation ($\\hat{O}_1$, $\\hat{O}_2$).\n"
    "2. **Perpendicular and Straight Lines:** Adjacent complementary angles sum to $90^\\circ$ ($\\text{adj. compl. }\\angle\\text{s}$); adjacent angles on a straight line sum to $180^\\circ$ ($\\angle\\text{s on a str. line}$).\n"
    "3. **Crossing Lines and Revolution:** Vertically opposite angles are equal ($\\text{vert. opp. }\\angle\\text{s}$); angles around a point sum to $360^\\circ$ ($\\angle\\text{s around a pt}$)."
)

_TIER_SLOTS: dict[int, list[tuple[str, str | None]]] = {
    1: [
        ("straight_line_angles_sr", None),
        ("complementary_right_angle_sr", None),
        ("vert_opp_angles_sr", None),
    ],
    2: [
        ("angles_around_point_sr", None),
        ("straight_line_three_angles_sr", None),
        ("vert_opp_numbered_sr", None),
    ],
    3: [
        ("straight_line_algebraic_sr", None),
        ("vert_opp_algebraic_sr", None),
    ],
    4: [
        ("angles_around_point_algebraic_sr", None),
        ("complementary_right_angle_algebraic_calc", None),
    ],
}

_STRAIGHT_LETTER_SETS: tuple[tuple[str, str, str, str], ...] = (
    ("P", "Q", "R", "S"),
    ("A", "B", "C", "D"),
    ("K", "M", "L", "N"),
    ("D", "E", "F", "G"),
    ("U", "V", "W", "T"),
)

_STRAIGHT_THREE_LETTER_SETS: tuple[tuple[str, str, str, str, str], ...] = (
    ("P", "Q", "R", "S", "T"),
    ("A", "B", "C", "D", "E"),
    ("K", "M", "L", "N", "H"),
    ("D", "E", "F", "G", "J"),
    ("U", "V", "W", "S", "T"),
)

_CROSS_LETTER_SETS: tuple[tuple[str, str, str, str, str], ...] = (
    ("P", "Q", "R", "S", "O"),
    ("A", "B", "C", "D", "O"),
    ("K", "L", "M", "N", "E"),
    ("G", "H", "J", "T", "M"),
    ("U", "V", "W", "Z", "O"),
)

_POINT_LETTER_SETS: tuple[tuple[str, str, str, str, str], ...] = (
    ("O", "A", "B", "C", "D"),
    ("M", "P", "Q", "R", "S"),
    ("E", "K", "L", "N", "T"),
    ("G", "U", "V", "W", "Z"),
    ("H", "A", "C", "F", "J"),
)

_COMP_LETTER_SETS: tuple[tuple[str, str, str, str], ...] = (
    ("P", "O", "Q", "R"),
    ("A", "B", "C", "D"),
    ("K", "M", "N", "L"),
    ("E", "F", "G", "H"),
    ("U", "V", "W", "T"),
)


def _fmt_const_deg(val: int) -> str:
    return f"+ {val}^\\circ" if val > 0 else f"- {-val}^\\circ"


def _fmt_const_plain(val: int) -> str:
    return f"+ {val}°" if val > 0 else f"- {-val}°"


def _fmt_linear_latex(coeff: int, var: str, const: int) -> str:
    head = var if coeff == 1 else f"{coeff}{var}"
    if const == 0:
        return head
    return f"{head} {_fmt_const_deg(const)}"


def _fmt_linear_diagram(coeff: int, var: str, const: int) -> str:
    head = var if coeff == 1 else f"{coeff}{var}"
    if const == 0:
        return head
    return f"{head} {_fmt_const_plain(const)}"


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


def _pick_letters(pool: tuple[Any, ...], seed: int | None, occ: int, salt: int) -> Any:
    idx = ((seed or 1) * 7 + occ * 3 + salt) % len(pool)
    return pool[idx]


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
    _ = sub_variant

    if task_id == "straight_line_angles_sr":
        pool = (48, 52, 54, 62, 66, 72, 76, 104, 108, 114, 118, 126, 132)
        a = int(pick_from_pool(pool, NODE_ID, seed, rng, salt=11, occ=occ))
        x_val = 180 - a
        p_l, q_l, r_l, s_l = _pick_letters(_STRAIGHT_LETTER_SETS, seed, occ, salt=3)
        var = _pick_safe_variable(rng, (p_l, q_l, r_l, s_l))
        return {
            "a": a,
            "x_val": x_val,
            "p_l": p_l,
            "q_l": q_l,
            "r_l": r_l,
            "s_l": s_l,
            "unknown_var": var,
            "require_degree_symbol": True,
            "answer_unit": "°",
        }

    if task_id == "complementary_right_angle_sr":
        pool = (36, 38, 40, 42, 48, 50, 52, 54)
        a = int(pick_from_pool(pool, NODE_ID, seed, rng, salt=19, occ=occ))
        x_val = 90 - a
        p_l, o_l, q_l, r_l = _pick_letters(_COMP_LETTER_SETS, seed, occ, salt=11)
        var = _pick_safe_variable(rng, (p_l, o_l, q_l, r_l))
        return {
            "a": a,
            "x_val": x_val,
            "p_l": p_l,
            "o_l": o_l,
            "q_l": q_l,
            "r_l": r_l,
            "unknown_var": var,
            "require_degree_symbol": True,
            "answer_unit": "°",
        }

    if task_id == "vert_opp_angles_sr":
        pool = (48, 52, 56, 62, 66, 72, 108, 114, 122, 128, 132)
        a = int(pick_from_pool(pool, NODE_ID, seed, rng, salt=13, occ=occ))
        p_l, q_l, r_l, s_l, o_l = _pick_letters(_CROSS_LETTER_SETS, seed, occ, salt=5)
        var = _pick_safe_variable(rng, (p_l, q_l, r_l, s_l, o_l))
        return {
            "a": a,
            "x_val": a,
            "p_l": p_l,
            "q_l": q_l,
            "r_l": r_l,
            "s_l": s_l,
            "o_l": o_l,
            "unknown_var": var,
            "require_degree_symbol": True,
            "answer_unit": "°",
        }

    if task_id == "angles_around_point_sr":
        valid: list[tuple[int, int, int, int]] = []
        clean_set = set(range(48, 77)) | set(range(104, 133))
        for a in (104, 108, 112, 116, 120, 124, 128):
            for b in (104, 108, 112, 116, 72, 68):
                for c in (54, 58, 62, 66, 70, 74):
                    x_val = 360 - (a + b + c)
                    if x_val in clean_set and len({a, b, c, x_val}) == 4:
                        valid.append((a, b, c, x_val))
        a, b, c, x_val = pick_from_pool(valid, NODE_ID, seed, rng, salt=17, occ=occ)
        o_l, a_l, b_l, c_l, d_l = _pick_letters(_POINT_LETTER_SETS, seed, occ, salt=7)
        var = _pick_safe_variable(rng, (o_l, a_l, b_l, c_l, d_l))
        return {
            "a": a,
            "b": b,
            "c": c,
            "known_sum": a + b + c,
            "x_val": x_val,
            "o_l": o_l,
            "a_l": a_l,
            "b_l": b_l,
            "c_l": c_l,
            "d_l": d_l,
            "unknown_var": var,
            "require_degree_symbol": True,
            "answer_unit": "°",
        }

    if task_id == "straight_line_three_angles_sr":
        pool = (38, 40, 42, 46, 48, 50, 52)
        a = int(pick_from_pool(pool, NODE_ID, seed, rng, salt=23, occ=occ))
        known_sum = a + 90
        x_val = 180 - known_sum
        p_l, q_l, r_l, s_l, t_l = _pick_letters(_STRAIGHT_THREE_LETTER_SETS, seed, occ, salt=9)
        var = _pick_safe_variable(rng, (p_l, q_l, r_l, s_l, t_l))
        return {
            "a": a,
            "known_sum": known_sum,
            "x_val": x_val,
            "p_l": p_l,
            "q_l": q_l,
            "r_l": r_l,
            "s_l": s_l,
            "t_l": t_l,
            "unknown_var": var,
            "require_degree_symbol": True,
            "answer_unit": "°",
        }

    if task_id == "vert_opp_numbered_sr":
        pool = (58, 60, 64, 68, 74, 106, 112, 118, 124, 130)
        a = int(pick_from_pool(pool, NODE_ID, seed, rng, salt=29, occ=occ))
        p_l, q_l, r_l, s_l, o_l = _pick_letters(_CROSS_LETTER_SETS, seed, occ, salt=13)
        var = _pick_safe_variable(rng, (p_l, q_l, r_l, s_l, o_l))
        return {
            "a": a,
            "x_val": a,
            "p_l": p_l,
            "q_l": q_l,
            "r_l": r_l,
            "s_l": s_l,
            "o_l": o_l,
            "unknown_var": var,
            "require_degree_symbol": True,
            "answer_unit": "°",
        }

    if task_id == "straight_line_algebraic_sr":
        clean_set = set(range(48, 77)) | set(range(104, 133))
        valid_str: list[tuple[int, int, int, int, int]] = []
        for a1 in (2, 3, 4):
            for a2 in (1, 2):
                if a1 == a2:
                    continue
                for x_val in (24, 28, 30, 32, 36, 40, 42):
                    for b1 in (-20, -12, -8, 8, 12, 16, 20):
                        b2 = 180 - (a1 + a2) * x_val - b1
                        ang1 = a1 * x_val + b1
                        ang2 = a2 * x_val + b2
                        if b2 == 0 or abs(b2) > 40 or (b1 + b2) == 0:
                            continue
                        if ang1 not in clean_set or ang2 not in clean_set:
                            continue
                        if (b2 - b1) == x_val * (a1 - a2):
                            continue
                        if a1 == 2 and b1 == 15 and a2 == 1 and b2 == 30:
                            continue
                        valid_str.append((a1, a2, x_val, b1, b2))
        a1, a2, x_val, b1, b2 = pick_from_pool(valid_str, NODE_ID, seed, rng, salt=37, occ=occ)
        p_l, q_l, r_l, s_l = _pick_letters(_STRAIGHT_LETTER_SETS, seed, occ, salt=15)
        var = _pick_safe_variable(rng, (p_l, q_l, r_l, s_l))
        return {
            "a1": a1,
            "a2": a2,
            "x_val": x_val,
            "b1": b1,
            "b2": b2,
            "sum_a": a1 + a2,
            "sum_b": b1 + b2,
            "rhs_val": 180 - (b1 + b2),
            "ang1": a1 * x_val + b1,
            "ang2": a2 * x_val + b2,
            "p_l": p_l,
            "q_l": q_l,
            "r_l": r_l,
            "s_l": s_l,
            "unknown_var": var,
            "require_degree_symbol": True,
            "answer_unit": "°",
        }

    if task_id == "vert_opp_algebraic_sr":
        clean_set = set(range(48, 77)) | set(range(104, 133))
        valid_vo: list[tuple[int, int, int, int, int, int]] = []
        for a2 in (1, 2):
            for diff in (1, 2):
                a1 = a2 + diff
                for x_val in (22, 26, 28, 32, 34, 38, 42):
                    for b1 in (-30, -24, -18, -12, -8):
                        b2 = diff * x_val + b1
                        ang = a1 * x_val + b1
                        if b2 == 0 or abs(b2) > 50 or ang not in clean_set:
                            continue
                        if a1 == 3 and b1 == -20 and a2 == 2 and b2 == 16:
                            continue
                        valid_vo.append((a1, a2, diff, x_val, b1, b2))
        a1, a2, diff, x_val, b1, b2 = pick_from_pool(valid_vo, NODE_ID, seed, rng, salt=41, occ=occ)
        p_l, q_l, r_l, s_l, o_l = _pick_letters(_CROSS_LETTER_SETS, seed, occ, salt=19)
        var = _pick_safe_variable(rng, (p_l, q_l, r_l, s_l, o_l))
        return {
            "a1": a1,
            "a2": a2,
            "diff": diff,
            "x_val": x_val,
            "b1": b1,
            "b2": b2,
            "rhs_val": b2 - b1,
            "ang": a1 * x_val + b1,
            "p_l": p_l,
            "q_l": q_l,
            "r_l": r_l,
            "s_l": s_l,
            "o_l": o_l,
            "unknown_var": var,
            "require_degree_symbol": True,
            "answer_unit": "°",
        }

    if task_id == "angles_around_point_algebraic_sr":
        clean_set = set(range(48, 77)) | set(range(104, 126))
        valid_rev: list[tuple[int, int, int, int, int]] = []
        for a1 in (2, 3):
            for a2 in (1, 2):
                for x_val in (28, 32, 36, 40, 44, 48):
                    for known_a in (104, 108, 112, 116, 120):
                        b1 = 360 - 90 - known_a - (a1 + a2) * x_val
                        ang1 = a1 * x_val + b1
                        ang2 = a2 * x_val
                        if b1 == 0 or abs(b1) > 30:
                            continue
                        if ang1 not in clean_set or ang2 not in clean_set:
                            continue
                        if ang1 == ang2 or ang1 == known_a or ang2 == known_a:
                            continue
                        valid_rev.append((a1, a2, x_val, known_a, b1))
        a1, a2, x_val, known_a, b1 = pick_from_pool(valid_rev, NODE_ID, seed, rng, salt=43, occ=occ)
        o_l, a_l, b_l, c_l, d_l = _pick_letters(_POINT_LETTER_SETS, seed, occ, salt=21)
        var = _pick_safe_variable(rng, (o_l, a_l, b_l, c_l, d_l))
        sum_a = a1 + a2
        const_sum = 90 + known_a + b1
        return {
            "a1": a1,
            "a2": a2,
            "x_val": x_val,
            "known_a": known_a,
            "b1": b1,
            "sum_a": sum_a,
            "const_sum": const_sum,
            "rhs_val": 360 - const_sum,
            "ang1": a1 * x_val + b1,
            "ang2": a2 * x_val,
            "o_l": o_l,
            "a_l": a_l,
            "b_l": b_l,
            "c_l": c_l,
            "d_l": d_l,
            "unknown_var": var,
            "require_degree_symbol": True,
            "answer_unit": "°",
        }

    if task_id == "complementary_right_angle_algebraic_calc":
        valid_comp: list[tuple[int, int, int, int, int]] = []
        for a1 in (2, 3):
            for a2 in (1, 2):
                if a1 == a2:
                    continue
                for x_val in (14, 16, 18, 20, 22, 24):
                    for b1 in (-8, -6, 4, 6, 8, 10, 12):
                        b2 = 90 - (a1 + a2) * x_val - b1
                        ang1 = a1 * x_val + b1
                        ang2 = a2 * x_val + b2
                        if b2 == 0 or abs(b2) > 24 or (b1 + b2) == 0:
                            continue
                        if not (34 <= ang1 <= 56 and 34 <= ang2 <= 56):
                            continue
                        if ang1 == 45 or ang2 == 45:
                            continue
                        valid_comp.append((a1, a2, x_val, b1, b2))
        a1, a2, x_val, b1, b2 = pick_from_pool(valid_comp, NODE_ID, seed, rng, salt=47, occ=occ)
        p_l, o_l, q_l, r_l = _pick_letters(_COMP_LETTER_SETS, seed, occ, salt=23)
        var = _pick_safe_variable(rng, (p_l, o_l, q_l, r_l))
        sum_a = a1 + a2
        sum_b = b1 + b2
        return {
            "a1": a1,
            "a2": a2,
            "x_val": x_val,
            "b1": b1,
            "b2": b2,
            "sum_a": sum_a,
            "sum_b": sum_b,
            "rhs_val": 90 - sum_b,
            "ang1": a1 * x_val + b1,
            "ang2": a2 * x_val + b2,
            "p_l": p_l,
            "o_l": o_l,
            "q_l": q_l,
            "r_l": r_l,
            "unknown_var": var,
            "require_degree_symbol": True,
            "answer_unit": "°",
        }

    raise ValueError(f"Unsupported task_id '{task_id}' in {NODE_ID}")


def _build_diagram(
    task_id: str,
    params: dict[str, Any],
    seed: int,
    *,
    is_worked_example: bool = False,
    we_offset: int = 0,
) -> dict[str, Any]:
    """Construct a validated, Option-B-compliant diagram_spec for any gr9_ssg_008 task."""

    def _candidate(s: int, attempt: int) -> dict[str, Any]:
        rng = random.Random(s * 1009 + attempt * 97 + (503 if is_worked_example else 17))
        rot_deg = _stratified_rot(s, attempt, rng)
        flip_x = bool((s + attempt) % 2 == 1)
        flip_y = bool(((s // 2) + attempt) % 2 == 1)

        if task_id in ("straight_line_angles_sr", "straight_line_algebraic_sr"):
            p_l, q_l, r_l, s_l = params["p_l"], params["q_l"], params["r_l"], params["s_l"]
            var = params["unknown_var"]
            if task_id == "straight_line_angles_sr":
                ang1 = int(params["a"])
                lbl1 = format_sa_angle_label(ang1, 0)
                lbl2 = var
            else:
                ang1 = int(params["ang1"])
                lbl1 = _fmt_linear_diagram(int(params["a1"]), var, int(params["b1"]))
                lbl2 = _fmt_linear_diagram(int(params["a2"]), var, int(params["b2"]))
            q_pt = (210.0, 165.0)
            p_pt = (82.0, 165.0)
            r_pt = (338.0, 165.0)
            s_pt = point_on_ray(q_pt, 180.0 + float(ang1), 112.0)
            points = {
                p_l: make_point(*p_pt, p_l, show_dot=False),
                q_l: make_point(*q_pt, q_l, show_dot=True),
                r_l: make_point(*r_pt, r_l, show_dot=False),
                s_l: make_point(*s_pt, s_l, show_dot=False),
            }
            segments = [
                make_segment(p_l, r_l, arrows="both", seg_id="seg_line"),
                make_segment(q_l, s_l, arrows="end", seg_id="seg_ray"),
            ]
            angles = [
                make_angle(q_l, p_l, s_l, arc_count=0, radius=24.0, label=lbl1, angle_id="ang_given"),
                make_angle(
                    q_l, s_l, r_l, arc_count=0, radius=24.0, label=lbl2, highlight=True, angle_id="ang_unknown"
                ),
            ]
            raw = build_diagram_spec(
                alt_text=f"Straight line {p_l}{q_l}{r_l} with ray {q_l}{s_l}, angles {lbl1} and {lbl2}.",
                points=points,
                segments=segments,
                angles=angles,
            )
            return transform_diagram_spec(raw, rotation_deg=rot_deg, flip_x=flip_x, flip_y=flip_y, margin=22.0)

        if task_id == "straight_line_three_angles_sr":
            p_l, q_l, r_l, s_l, t_l = (
                params["p_l"],
                params["q_l"],
                params["r_l"],
                params["s_l"],
                params["t_l"],
            )
            var = params["unknown_var"]
            a = int(params["a"])
            q_pt = (210.0, 175.0)
            p_pt = (78.0, 175.0)
            r_pt = (342.0, 175.0)
            s_pt = point_on_ray(q_pt, 180.0 + float(a), 112.0)
            t_pt = point_on_ray(q_pt, 180.0 + float(a) + 90.0, 112.0)
            points = {
                p_l: make_point(*p_pt, p_l, show_dot=False),
                q_l: make_point(*q_pt, q_l, show_dot=True),
                r_l: make_point(*r_pt, r_l, show_dot=False),
                s_l: make_point(*s_pt, s_l, show_dot=False),
                t_l: make_point(*t_pt, t_l, show_dot=False),
            }
            segments = [
                make_segment(p_l, r_l, arrows="both", seg_id="seg_line"),
                make_segment(q_l, s_l, arrows="end", seg_id="seg_ray_1"),
                make_segment(q_l, t_l, arrows="end", seg_id="seg_ray_2"),
            ]
            angles = [
                make_angle(
                    q_l, p_l, s_l, arc_count=0, radius=24.0, label=format_sa_angle_label(a, 0), angle_id="ang_given"
                ),
                make_angle(q_l, s_l, t_l, kind="right", radius=13.0, angle_id="ang_right"),
                make_angle(
                    q_l, t_l, r_l, arc_count=0, radius=24.0, label=var, highlight=True, angle_id="ang_unknown"
                ),
            ]
            raw = build_diagram_spec(
                alt_text=f"Straight line {p_l}{q_l}{r_l} with rays {q_l}{s_l} and {q_l}{t_l}, angles {a}°, 90°, and {var}.",
                points=points,
                segments=segments,
                angles=angles,
            )
            return transform_diagram_spec(raw, rotation_deg=rot_deg, flip_x=flip_x, flip_y=flip_y, margin=22.0)

        if task_id in ("vert_opp_angles_sr", "vert_opp_numbered_sr", "vert_opp_algebraic_sr"):
            p_l, q_l, r_l, s_l, o_l = (
                params["p_l"],
                params["q_l"],
                params["r_l"],
                params["s_l"],
                params["o_l"],
            )
            var = params["unknown_var"]
            if task_id == "vert_opp_algebraic_sr":
                ang = int(params["ang"])
                lbl1 = _fmt_linear_diagram(int(params["a1"]), var, int(params["b1"]))
                lbl2 = _fmt_linear_diagram(int(params["a2"]), var, int(params["b2"]))
                sub1, sub2 = None, None
            else:
                base_a = int(params["a"])
                ang = (base_a + we_offset) if is_worked_example and we_offset > 0 else base_a
                lbl1 = format_sa_angle_label(ang, 0)
                lbl2 = f"{var} + {we_offset}°" if is_worked_example and we_offset > 0 else var
                sub1, sub2 = None, None
            o_pt = (210.0, 130.0)
            arm = 112.0
            p_pt = point_on_ray(o_pt, 180.0, arm)
            q_pt = point_on_ray(o_pt, 0.0, arm)
            r_pt = point_on_ray(o_pt, 180.0 + float(ang), arm)
            s_pt = point_on_ray(o_pt, float(ang), arm)
            points = {
                p_l: make_point(*p_pt, p_l, show_dot=False),
                q_l: make_point(*q_pt, q_l, show_dot=False),
                r_l: make_point(*r_pt, r_l, show_dot=False),
                s_l: make_point(*s_pt, s_l, show_dot=False),
                o_l: make_point(*o_pt, o_l, show_dot=True),
            }
            segments = [
                make_segment(p_l, q_l, arrows="both", seg_id="seg_line_1"),
                make_segment(r_l, s_l, arrows="both", seg_id="seg_line_2"),
            ]
            angles = [
                make_angle(
                    o_l, p_l, r_l, arc_count=0, radius=24.0, label=lbl1, sub_label=sub1, angle_id="ang_given"
                ),
                make_angle(
                    o_l,
                    q_l,
                    s_l,
                    arc_count=0,
                    radius=24.0,
                    label=lbl2,
                    sub_label=sub2,
                    highlight=True,
                    angle_id="ang_unknown",
                ),
            ]
            raw = build_diagram_spec(
                alt_text=f"Straight lines {p_l}{q_l} and {r_l}{s_l} intersecting at {o_l} with vertically opposite angles {lbl1} and {lbl2}.",
                points=points,
                segments=segments,
                angles=angles,
            )
            return transform_diagram_spec(raw, rotation_deg=rot_deg, flip_x=flip_x, flip_y=flip_y, margin=22.0)

        if task_id in ("angles_around_point_sr", "angles_around_point_algebraic_sr"):
            o_l = params["o_l"]
            a_l, b_l, c_l, d_l = params["a_l"], params["b_l"], params["c_l"], params["d_l"]
            var = params["unknown_var"]
            o_pt = (210.0, 130.0)
            arm = 104.0
            if task_id == "angles_around_point_sr":
                a, b, c = int(params["a"]), int(params["b"]), int(params["c"])
                a_pt = point_on_ray(o_pt, 0.0, arm)
                b_pt = point_on_ray(o_pt, float(a), arm)
                c_pt = point_on_ray(o_pt, float(a + b), arm)
                d_pt = point_on_ray(o_pt, float(a + b + c), arm)
                angles = [
                    make_angle(o_l, a_l, b_l, arc_count=0, radius=24.0, label=format_sa_angle_label(a, 0), angle_id="ang_1"),
                    make_angle(o_l, b_l, c_l, arc_count=0, radius=24.0, label=format_sa_angle_label(b, 0), angle_id="ang_2"),
                    make_angle(o_l, c_l, d_l, arc_count=0, radius=24.0, label=format_sa_angle_label(c, 0), angle_id="ang_3"),
                    make_angle(
                        o_l, d_l, a_l, arc_count=0, radius=24.0, label=var, highlight=True, angle_id="ang_unknown"
                    ),
                ]
                alt = f"Four rays from point {o_l} forming angles {a}°, {b}°, {c}°, and {var} around a point."
            else:
                known_a = int(params["known_a"])
                ang1 = int(params["ang1"])
                lbl1 = _fmt_linear_diagram(int(params["a1"]), var, int(params["b1"]))
                lbl2 = _fmt_linear_diagram(int(params["a2"]), var, 0)
                a_pt = point_on_ray(o_pt, 0.0, arm)
                b_pt = point_on_ray(o_pt, 90.0, arm)
                c_pt = point_on_ray(o_pt, 90.0 + float(known_a), arm)
                d_pt = point_on_ray(o_pt, 90.0 + float(known_a) + float(ang1), arm)
                angles = [
                    make_angle(o_l, a_l, b_l, kind="right", radius=13.0, angle_id="ang_1"),
                    make_angle(
                        o_l, b_l, c_l, arc_count=0, radius=24.0, label=format_sa_angle_label(known_a, 0), angle_id="ang_2"
                    ),
                    make_angle(o_l, c_l, d_l, arc_count=0, radius=24.0, label=lbl1, highlight=True, angle_id="ang_3"),
                    make_angle(o_l, d_l, a_l, arc_count=0, radius=24.0, label=lbl2, highlight=True, angle_id="ang_unknown"),
                ]
                alt = f"Four rays around point {o_l} forming 90°, {known_a}°, {lbl1}, and {lbl2}."
            points = {
                o_l: make_point(*o_pt, o_l, show_dot=True),
                a_l: make_point(*a_pt, a_l, show_dot=False),
                b_l: make_point(*b_pt, b_l, show_dot=False),
                c_l: make_point(*c_pt, c_l, show_dot=False),
                d_l: make_point(*d_pt, d_l, show_dot=False),
            }
            segments = [
                make_segment(o_l, a_l, arrows="end", seg_id="seg_ray_1"),
                make_segment(o_l, b_l, arrows="end", seg_id="seg_ray_2"),
                make_segment(o_l, c_l, arrows="end", seg_id="seg_ray_3"),
                make_segment(o_l, d_l, arrows="end", seg_id="seg_ray_4"),
            ]
            raw = build_diagram_spec(alt_text=alt, points=points, segments=segments, angles=angles)
            return transform_diagram_spec(raw, rotation_deg=rot_deg, flip_x=flip_x, flip_y=flip_y, margin=22.0)

        # complementary_right_angle_sr & complementary_right_angle_algebraic_calc
        p_l, o_l, q_l, r_l = params["p_l"], params["o_l"], params["q_l"], params["r_l"]
        var = params["unknown_var"]
        if task_id == "complementary_right_angle_sr":
            ang1 = int(params["a"])
            lbl1 = format_sa_angle_label(ang1, 0)
            lbl2 = var
        else:
            ang1 = int(params["ang1"])
            lbl1 = _fmt_linear_diagram(int(params["a1"]), var, int(params["b1"]))
            lbl2 = _fmt_linear_diagram(int(params["a2"]), var, int(params["b2"]))
        o_pt = (135.0, 185.0)
        p_pt = point_on_ray(o_pt, -90.0, 128.0)
        r_pt = point_on_ray(o_pt, 0.0, 134.0)
        q_pt = point_on_ray(o_pt, -90.0 + float(ang1), 132.0)
        points = {
            p_l: make_point(*p_pt, p_l, show_dot=False),
            o_l: make_point(*o_pt, o_l, show_dot=True),
            q_l: make_point(*q_pt, q_l, show_dot=False),
            r_l: make_point(*r_pt, r_l, show_dot=False),
        }
        segments = [
            make_segment(o_l, p_l, arrows="end", seg_id="seg_perp_1"),
            make_segment(o_l, r_l, arrows="end", seg_id="seg_perp_2"),
            make_segment(o_l, q_l, arrows="end", seg_id="seg_split_ray"),
        ]
        angles = [
            make_angle(o_l, p_l, r_l, kind="right", radius=13.0, angle_id="ang_right"),
            make_angle(o_l, p_l, q_l, arc_count=0, radius=26.0, label=lbl1, angle_id="ang_given"),
            make_angle(
                o_l, q_l, r_l, arc_count=0, radius=28.0, label=lbl2, highlight=True, angle_id="ang_unknown"
            ),
        ]
        raw = build_diagram_spec(
            alt_text=f"Right angle {p_l}{o_l}{r_l} split by ray {o_l}{q_l} into {lbl1} and {lbl2}.",
            points=points,
            segments=segments,
            angles=angles,
        )
        return transform_diagram_spec(raw, rotation_deg=rot_deg, flip_x=flip_x, flip_y=flip_y, margin=22.0)

    return build_validated_diagram(seed, _candidate)


def _render_problem(
    task_id: str,
    params: dict[str, Any],
    rng: random.Random,
    *,
    seed: int,
) -> dict[str, Any]:
    """Render prompt, canonical answers, diagram_spec, SR/Retry specs, MC, traps, socratic."""
    diagram = _build_diagram(task_id, params, seed)

    if task_id == "straight_line_angles_sr":
        p_l, q_l, r_l, s_l = params["p_l"], params["q_l"], params["r_l"], params["s_l"]
        var, a, x_val = params["unknown_var"], int(params["a"]), int(params["x_val"])
        reason = "∠s on a str. line"
        prompt = (
            f"On straight line ${p_l}{q_l}{r_l}$, $\\angle {p_l}{q_l}{s_l}$ is ${a}^\\circ$ "
            f"and $\\angle {s_l}{q_l}{r_l}$ is ${var}$. Find ${var}$ and select the SA CAPS reason."
        )
        steps = [
            f"${var} + {a}^\\circ = 180^\\circ \\quad (\\angle\\text{{s on a str. line}})$",
            f"${var} = 180^\\circ - {a}^\\circ$",
            f"${var} = {x_val}^\\circ$",
        ]
        bank = _build_reason_bank(
            reason,
            ("adj. compl. ∠s", "vert. opp. ∠s", "∠s around a pt", "sum of ∠s in △"),
            rng,
        )
        retry_spec = {
            "steps": [
                {
                    "row_id": "s1",
                    "label": "Geometric Equation & Reason",
                    "equation": f"{var} + {a}° = 180°",
                    "require_equation": True,
                    "require_reason": True,
                    "reason": reason,
                },
                {
                    "row_id": "s2",
                    "label": "Final Answer",
                    "equation": f"{var} = {x_val}°",
                    "require_equation": False,
                    "require_reason": False,
                    "unit_suffix": "°",
                },
            ]
        }
        accepted_setups = [
            {"equation": f"{var} + {a}° = 180°", "reasons": [reason]},
            {"equation": f"{a}° + {var} = 180°", "reasons": [reason]},
            {"equation": f"{var} = 180° - {a}°", "reasons": [reason]},
        ]
        sr_spec = StatementReasonSpec(
            mode="single_step_reason",
            reason_bank=bank,
            rows=[
                StatementReasonRowPrompt(
                    row_id="r1",
                    statement_prefix_latex=f"${var} =$",
                    statement_placeholder="Angle with °",
                    unit_suffix="°",
                )
            ],
            accepted_setups=accepted_setups,
            retry_working_spec=retry_spec,
        )
        mc_options, correct_opt = build_mc_options(
            f"{x_val}^\\circ",
            [f"{360 - a}^\\circ", f"{a}^\\circ", f"{abs(90 - a)}^\\circ", f"{x_val + 10}^\\circ"],
            rng,
            wrap_math=True,
        )
        misconceptions = {
            f"{360 - a}° | {reason}": "Angles on a straight line add up to $180^\\circ$, not $360^\\circ$.",
            f"{a}° | {reason}": "Adjacent angles on a straight line are supplementary, not equal.",
        }
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex=f"Step 1: Adjacent angles on straight line ${p_l}{q_l}{r_l}$ add up to $180^\\circ$. Write ${var} + {a}^\\circ = 180^\\circ$ ($\\angle\\text{{s on a str. line}}$).",
                expected_sub_answer_exprs=[f"{var} + {a}° = 180° | {reason}"],
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex=f"Step 2: Subtract ${a}^\\circ$ from $180^\\circ$ and include the degree symbol ($^\\circ$).",
                expected_sub_answer_exprs=[f"{x_val}° | {reason}"],
            ),
        ]
        return {
            "prompt": prompt,
            "target_list": [f"{x_val}° | {reason}"],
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

    if task_id == "complementary_right_angle_sr":
        p_l, o_l, q_l, r_l = params["p_l"], params["o_l"], params["q_l"], params["r_l"]
        var, a, x_val = params["unknown_var"], int(params["a"]), int(params["x_val"])
        reason = "adj. compl. ∠s"
        prompt = (
            f"Perpendicular rays ${o_l}{p_l} \\perp {o_l}{r_l}$ form right angle $\\angle {p_l}{o_l}{r_l}$, "
            f"split by ray ${o_l}{q_l}$ into $\\angle {p_l}{o_l}{q_l}$ of ${a}^\\circ$ and "
            f"$\\angle {q_l}{o_l}{r_l}$ of ${var}$. Find ${var}$ and select the SA CAPS reason."
        )
        steps = [
            f"${var} + {a}^\\circ = 90^\\circ \\quad (\\text{{adj. compl. }}\\angle\\text{{s}})$",
            f"${var} = 90^\\circ - {a}^\\circ$",
            f"${var} = {x_val}^\\circ$",
        ]
        bank = _build_reason_bank(
            reason,
            ("∠s on a str. line", "vert. opp. ∠s", "∠s around a pt", "sum of ∠s in △"),
            rng,
        )
        retry_spec = {
            "steps": [
                {
                    "row_id": "s1",
                    "label": "Geometric Equation & Reason",
                    "equation": f"{var} + {a}° = 90°",
                    "require_equation": True,
                    "require_reason": True,
                    "reason": reason,
                },
                {
                    "row_id": "s2",
                    "label": "Final Answer",
                    "equation": f"{var} = {x_val}°",
                    "require_equation": False,
                    "require_reason": False,
                    "unit_suffix": "°",
                },
            ]
        }
        accepted_setups = [
            {"equation": f"{var} + {a}° = 90°", "reasons": [reason]},
            {"equation": f"{a}° + {var} = 90°", "reasons": [reason]},
            {"equation": f"{var} = 90° - {a}°", "reasons": [reason]},
        ]
        sr_spec = StatementReasonSpec(
            mode="single_step_reason",
            reason_bank=bank,
            rows=[
                StatementReasonRowPrompt(
                    row_id="r1",
                    statement_prefix_latex=f"${var} =$",
                    statement_placeholder="Angle with °",
                    unit_suffix="°",
                )
            ],
            accepted_setups=accepted_setups,
            retry_working_spec=retry_spec,
        )
        mc_options, correct_opt = build_mc_options(
            f"{x_val}^\\circ",
            [f"{180 - a}^\\circ", f"{a}^\\circ", f"{90 + a}^\\circ", f"{x_val + 8}^\\circ"],
            rng,
            wrap_math=True,
        )
        misconceptions = {
            f"{180 - a}° | {reason}": "Adjacent complementary angles inside a right angle add up to $90^\\circ$, not $180^\\circ$.",
            f"{a}° | {reason}": "The two adjacent angles inside the $90^\\circ$ corner are not equal; subtract from $90^\\circ$.",
        }
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex=f"Step 1: Since ${o_l}{p_l} \\perp {o_l}{r_l}$, write ${var} + {a}^\\circ = 90^\\circ$ ($\\text{{adj. compl. }}\\angle\\text{{s}}$).",
                expected_sub_answer_exprs=[f"{var} + {a}° = 90° | {reason}"],
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex=f"Step 2: Subtract ${a}^\\circ$ from $90^\\circ$ and include $^\\circ$.",
                expected_sub_answer_exprs=[f"{x_val}° | {reason}"],
            ),
        ]
        return {
            "prompt": prompt,
            "target_list": [f"{x_val}° | {reason}"],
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

    if task_id in ("vert_opp_angles_sr", "vert_opp_numbered_sr"):
        p_l, q_l, r_l, s_l, o_l = (
            params["p_l"],
            params["q_l"],
            params["r_l"],
            params["s_l"],
            params["o_l"],
        )
        var, a = params["unknown_var"], int(params["a"])
        reason = "vert. opp. ∠s"
        if task_id == "vert_opp_angles_sr":
            prompt = (
                f"Straight lines ${p_l}{q_l}$ and ${r_l}{s_l}$ cross at ${o_l}$, with "
                f"$\\angle {p_l}{o_l}{r_l}$ measuring ${a}^\\circ$. Find ${var} = \\angle {q_l}{o_l}{s_l}$ "
                "and select the SA CAPS reason."
            )
            step1_hint = (
                f"Step 1: Notice $\\angle {p_l}{o_l}{r_l}$ and $\\angle {q_l}{o_l}{s_l}$ are directly "
                f"opposite each other across ${o_l}$. What do we know about vertically opposite angles?"
            )
        else:
            prompt = (
                f"Straight lines ${p_l}{q_l}$ and ${r_l}{s_l}$ intersect at ${o_l}$. "
                f"Find ${var}$ and select the SA CAPS reason."
            )
            step1_hint = (
                f"Step 1: Look at the given angle and ${var}$ across intersection ${o_l}$. "
                "They sit directly opposite each other — what do we know about vertically opposite angles?"
            )
        steps = [
            f"${var} = {a}^\\circ \\quad (\\text{{vert. opp. }}\\angle\\text{{s}})$",
        ]
        bank = _build_reason_bank(
            reason,
            ("∠s on a str. line", "adj. compl. ∠s", "∠s around a pt", "sum of ∠s in △"),
            rng,
        )
        retry_spec = {
            "min_rows": 1,
            "steps": [
                {
                    "row_id": "s1",
                    "label": "Geometric Equation & Reason",
                    "equation": f"{var} = {a}°",
                    "require_equation": True,
                    "require_reason": True,
                    "reason": reason,
                    "unit_suffix": "°",
                },
            ],
        }
        accepted_setups = [
            {"equation": f"{var} = {a}°", "reasons": [reason]},
            {"equation": f"{a}° = {var}", "reasons": [reason]},
        ]
        sr_spec = StatementReasonSpec(
            mode="single_step_reason",
            reason_bank=bank,
            rows=[
                StatementReasonRowPrompt(
                    row_id="r1",
                    statement_prefix_latex=f"${var} =$",
                    statement_placeholder="Angle with °",
                    unit_suffix="°",
                )
            ],
            accepted_setups=accepted_setups,
            retry_working_spec=retry_spec,
        )
        mc_options, correct_opt = build_mc_options(
            f"{a}^\\circ",
            [f"{180 - a}^\\circ", f"{360 - a}^\\circ", f"{abs(90 - a)}^\\circ", f"{a + 12}^\\circ"],
            rng,
            wrap_math=True,
        )
        misconceptions = {
            f"{180 - a}° | {reason}": "Vertically opposite angles are equal — do not subtract from $180^\\circ$.",
            f"{360 - a}° | {reason}": "Vertically opposite angles directly across an intersection are equal.",
        }
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex=step1_hint,
                expected_sub_answer_exprs=[f"{var} = {a}° | {reason}"],
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex=f"Step 2: Write ${var} = {a}^\\circ$ with the SA CAPS reason $\\text{{vert. opp. }}\\angle\\text{{s}}$.",
                expected_sub_answer_exprs=[f"{a}° | {reason}"],
            ),
        ]
        return {
            "prompt": prompt,
            "target_list": [f"{a}° | {reason}"],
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

    if task_id == "angles_around_point_sr":
        o_l = params["o_l"]
        var = params["unknown_var"]
        a, b, c = int(params["a"]), int(params["b"]), int(params["c"])
        known_sum, x_val = int(params["known_sum"]), int(params["x_val"])
        reason = "∠s around a pt"
        prompt = (
            f"Four angles around point ${o_l}$ measure ${a}^\\circ$, ${b}^\\circ$, ${c}^\\circ$, "
            f"and ${var}$. Find ${var}$ and select the SA CAPS reason."
        )
        steps = [
            f"${var} + {a}^\\circ + {b}^\\circ + {c}^\\circ = 360^\\circ \\quad (\\angle\\text{{s around a pt}})$",
            f"${var} + {known_sum}^\\circ = 360^\\circ$",
            f"${var} = {x_val}^\\circ$",
        ]
        bank = _build_reason_bank(
            reason,
            ("∠s on a str. line", "vert. opp. ∠s", "adj. compl. ∠s", "sum of ∠s in △"),
            rng,
        )
        retry_spec = {
            "steps": [
                {
                    "row_id": "s1",
                    "label": "Geometric Equation & Reason",
                    "equation": f"{var} + {a}° + {b}° + {c}° = 360°",
                    "require_equation": True,
                    "require_reason": True,
                    "reason": reason,
                },
                {
                    "row_id": "s2",
                    "label": "Simplify Known Sum",
                    "equation": f"{var} + {known_sum}° = 360°",
                    "require_equation": True,
                    "require_reason": False,
                },
                {
                    "row_id": "s3",
                    "label": "Final Answer",
                    "equation": f"{var} = {x_val}°",
                    "require_equation": False,
                    "require_reason": False,
                    "unit_suffix": "°",
                },
            ]
        }
        accepted_setups = [
            {"equation": f"{var} + {a}° + {b}° + {c}° = 360°", "reasons": [reason]},
            {"equation": f"{var} + {known_sum}° = 360°", "reasons": [reason]},
            {"equation": f"{var} = 360° - {known_sum}°", "reasons": [reason]},
        ]
        sr_spec = StatementReasonSpec(
            mode="single_step_reason",
            reason_bank=bank,
            rows=[
                StatementReasonRowPrompt(
                    row_id="r1",
                    statement_prefix_latex=f"${var} =$",
                    statement_placeholder="Angle with °",
                    unit_suffix="°",
                )
            ],
            accepted_setups=accepted_setups,
            retry_working_spec=retry_spec,
        )
        trap_180 = abs(180 - known_sum)
        mc_options, correct_opt = build_mc_options(
            f"{x_val}^\\circ",
            [f"{trap_180}^\\circ", f"{known_sum}^\\circ", f"{x_val + 14}^\\circ", f"{x_val - 10}^\\circ"],
            rng,
            wrap_math=True,
        )
        misconceptions = {
            f"{trap_180}° | {reason}": "A full revolution around a point is $360^\\circ$, not $180^\\circ$.",
            f"{known_sum}° | {reason}": f"Subtract the sum ${known_sum}^\\circ$ from $360^\\circ$ to find ${var}$.",
        }
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex=f"Step 1: Add all four angles around ${o_l}$ to $360^\\circ$: ${var} + {known_sum}^\\circ = 360^\\circ$.",
                expected_sub_answer_exprs=[f"{var} + {known_sum}° = 360° | {reason}"],
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex=f"Step 2: Subtract ${known_sum}^\\circ$ from $360^\\circ$ and include $^\\circ$.",
                expected_sub_answer_exprs=[f"{x_val}° | {reason}"],
            ),
        ]
        return {
            "prompt": prompt,
            "target_list": [f"{x_val}° | {reason}"],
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

    if task_id == "straight_line_three_angles_sr":
        p_l, q_l, r_l, s_l, t_l = (
            params["p_l"],
            params["q_l"],
            params["r_l"],
            params["s_l"],
            params["t_l"],
        )
        var, a = params["unknown_var"], int(params["a"])
        known_sum, x_val = int(params["known_sum"]), int(params["x_val"])
        reason = "∠s on a str. line"
        prompt = (
            f"On straight line ${p_l}{q_l}{r_l}$, $\\angle {p_l}{q_l}{s_l}$ is ${a}^\\circ$, "
            f"$\\angle {s_l}{q_l}{t_l}$ is $90^\\circ$, and $\\angle {t_l}{q_l}{r_l}$ is ${var}$. "
            f"Find ${var}$ and select the SA CAPS reason."
        )
        steps = [
            f"${var} + {a}^\\circ + 90^\\circ = 180^\\circ \\quad (\\angle\\text{{s on a str. line}})$",
            f"${var} + {known_sum}^\\circ = 180^\\circ$",
            f"${var} = {x_val}^\\circ$",
        ]
        bank = _build_reason_bank(
            reason,
            ("∠s around a pt", "vert. opp. ∠s", "adj. compl. ∠s", "sum of ∠s in △"),
            rng,
        )
        retry_spec = {
            "steps": [
                {
                    "row_id": "s1",
                    "label": "Geometric Equation & Reason",
                    "equation": f"{var} + {a}° + 90° = 180°",
                    "require_equation": True,
                    "require_reason": True,
                    "reason": reason,
                },
                {
                    "row_id": "s2",
                    "label": "Simplify Known Sum",
                    "equation": f"{var} + {known_sum}° = 180°",
                    "require_equation": True,
                    "require_reason": False,
                },
                {
                    "row_id": "s3",
                    "label": "Final Answer",
                    "equation": f"{var} = {x_val}°",
                    "require_equation": False,
                    "require_reason": False,
                    "unit_suffix": "°",
                },
            ]
        }
        accepted_setups = [
            {"equation": f"{var} + {a}° + 90° = 180°", "reasons": [reason]},
            {"equation": f"{var} + {known_sum}° = 180°", "reasons": [reason]},
            {"equation": f"{var} + {a}° = 90°", "reasons": [reason]},
        ]
        sr_spec = StatementReasonSpec(
            mode="single_step_reason",
            reason_bank=bank,
            rows=[
                StatementReasonRowPrompt(
                    row_id="r1",
                    statement_prefix_latex=f"${var} =$",
                    statement_placeholder="Angle with °",
                    unit_suffix="°",
                )
            ],
            accepted_setups=accepted_setups,
            retry_working_spec=retry_spec,
        )
        mc_options, correct_opt = build_mc_options(
            f"{x_val}^\\circ",
            [f"{180 - a}^\\circ", f"{360 - known_sum}^\\circ", f"{a}^\\circ", f"{x_val + 10}^\\circ"],
            rng,
            wrap_math=True,
        )
        misconceptions = {
            f"{180 - a}° | {reason}": "Remember to include the $90^\\circ$ right-angle square on the straight line.",
            f"{360 - known_sum}° | {reason}": "Angles on a straight line add up to $180^\\circ$, not $360^\\circ$.",
        }
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex=f"Step 1: Add all three angles on straight line ${p_l}{q_l}{r_l}$ to $180^\\circ$: ${var} + {a}^\\circ + 90^\\circ = 180^\\circ$.",
                expected_sub_answer_exprs=[f"{var} + {a}° + 90° = 180° | {reason}"],
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex=f"Step 2: Subtract ${known_sum}^\\circ$ from $180^\\circ$ and include $^\\circ$.",
                expected_sub_answer_exprs=[f"{x_val}° | {reason}"],
            ),
        ]
        return {
            "prompt": prompt,
            "target_list": [f"{x_val}° | {reason}"],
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

    if task_id == "straight_line_algebraic_sr":
        p_l, q_l, r_l, s_l = params["p_l"], params["q_l"], params["r_l"], params["s_l"]
        var = params["unknown_var"]
        a1, a2, b1, b2 = int(params["a1"]), int(params["a2"]), int(params["b1"]), int(params["b2"])
        sum_a, sum_b, rhs_val, x_val = (
            int(params["sum_a"]),
            int(params["sum_b"]),
            int(params["rhs_val"]),
            int(params["x_val"]),
        )
        e1 = _fmt_linear_latex(a1, var, b1)
        e2 = _fmt_linear_latex(a2, var, b2)
        e1_p = _fmt_linear_diagram(a1, var, b1)
        e2_p = _fmt_linear_diagram(a2, var, b2)
        reason = "∠s on a str. line"
        prompt = (
            f"On straight line ${p_l}{q_l}{r_l}$, adjacent angles $\\angle {p_l}{q_l}{s_l}$ and "
            f"$\\angle {s_l}{q_l}{r_l}$ measure ${e1}$ and ${e2}$. "
            f"Solve for ${var}$ and select the SA CAPS reason."
        )
        steps = [
            f"${e1} + {e2} = 180^\\circ \\quad (\\angle\\text{{s on a str. line}})$",
            f"${sum_a}{var} {_fmt_const_deg(sum_b)} = 180^\\circ$",
            f"${sum_a}{var} = {rhs_val}^\\circ$",
            f"${var} = {x_val}^\\circ$",
        ]
        bank = _build_reason_bank(
            reason,
            ("vert. opp. ∠s", "adj. compl. ∠s", "∠s around a pt", "sum of ∠s in △"),
            rng,
        )
        retry_spec = {
            "steps": [
                {
                    "row_id": "s1",
                    "label": "Geometric Equation & Reason",
                    "equation": f"{e1_p} + {e2_p} = 180°",
                    "require_equation": True,
                    "require_reason": True,
                    "reason": reason,
                },
                {
                    "row_id": "s2",
                    "label": "Collect Like Terms",
                    "equation": f"{sum_a}{var} = {rhs_val}°",
                    "require_equation": True,
                    "require_reason": False,
                },
                {
                    "row_id": "s3",
                    "label": "Final Answer",
                    "equation": f"{var} = {x_val}°",
                    "require_equation": False,
                    "require_reason": False,
                    "unit_suffix": "°",
                },
            ]
        }
        accepted_setups = [
            {"equation": f"{e1_p} + {e2_p} = 180°", "reasons": [reason]},
            {"equation": f"{e2_p} + {e1_p} = 180°", "reasons": [reason]},
            {"equation": f"{sum_a}{var} {_fmt_const_plain(sum_b)} = 180°", "reasons": [reason]},
        ]
        sr_spec = StatementReasonSpec(
            mode="single_step_reason",
            reason_bank=bank,
            rows=[
                StatementReasonRowPrompt(
                    row_id="r1",
                    statement_prefix_latex=f"${var} =$",
                    statement_placeholder="Value with °",
                    unit_suffix="°",
                )
            ],
            accepted_setups=accepted_setups,
            retry_working_spec=retry_spec,
        )
        wrong_eq = (b2 - b1) // (a1 - a2) if (b2 - b1) % (a1 - a2) == 0 else x_val + 8
        if wrong_eq == x_val or wrong_eq <= 0:
            wrong_eq = x_val + 8
        mc_options, correct_opt = build_mc_options(
            f"{x_val}^\\circ",
            [f"{wrong_eq}^\\circ", f"{x_val + 6}^\\circ", f"{x_val - 4}^\\circ", f"{rhs_val}^\\circ"],
            rng,
            wrap_math=True,
        )
        misconceptions = {
            f"{wrong_eq}° | {reason}": "Adjacent angles on a straight line add up to $180^\\circ$; do not set the two expressions equal.",
            f"{rhs_val}° | {reason}": f"Remember to divide both sides of ${sum_a}{var} = {rhs_val}^\\circ$ by ${sum_a}$.",
        }
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex=f"Step 1: Add both straight-line angles to $180^\\circ$: ${e1} + {e2} = 180^\\circ$ ($\\angle\\text{{s on a str. line}}$).",
                expected_sub_answer_exprs=[f"{e1_p} + {e2_p} = 180° | {reason}"],
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex=f"Step 2: Solve ${sum_a}{var} = {rhs_val}^\\circ$ for ${var}$ and include $^\\circ$.",
                expected_sub_answer_exprs=[f"{x_val}° | {reason}"],
            ),
        ]
        return {
            "prompt": prompt,
            "target_list": [f"{x_val}° | {reason}"],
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

    if task_id == "vert_opp_algebraic_sr":
        p_l, q_l, r_l, s_l, o_l = (
            params["p_l"],
            params["q_l"],
            params["r_l"],
            params["s_l"],
            params["o_l"],
        )
        var = params["unknown_var"]
        a1, a2, diff = int(params["a1"]), int(params["a2"]), int(params["diff"])
        b1, b2, rhs_val, x_val = (
            int(params["b1"]),
            int(params["b2"]),
            int(params["rhs_val"]),
            int(params["x_val"]),
        )
        e1 = _fmt_linear_latex(a1, var, b1)
        e2 = _fmt_linear_latex(a2, var, b2)
        e1_p = _fmt_linear_diagram(a1, var, b1)
        e2_p = _fmt_linear_diagram(a2, var, b2)
        diff_str = var if diff == 1 else f"{diff}{var}"
        reason = "vert. opp. ∠s"
        prompt = (
            f"Straight lines ${p_l}{q_l}$ and ${r_l}{s_l}$ intersect at ${o_l}$ with vertically opposite "
            f"angles ${e1}$ and ${e2}$. Solve for ${var}$ and select the SA CAPS reason."
        )
        steps = [
            f"${e1} = {e2} \\quad (\\text{{vert. opp. }}\\angle\\text{{s}})$",
            f"${diff_str} = {rhs_val}^\\circ$",
            f"${var} = {x_val}^\\circ$",
        ]
        bank = _build_reason_bank(
            reason,
            ("∠s on a str. line", "adj. compl. ∠s", "∠s around a pt", "sum of ∠s in △"),
            rng,
        )
        retry_spec = {
            "steps": [
                {
                    "row_id": "s1",
                    "label": "Geometric Equation & Reason",
                    "equation": f"{e1_p} = {e2_p}",
                    "require_equation": True,
                    "require_reason": True,
                    "reason": reason,
                },
                {
                    "row_id": "s2",
                    "label": "Group Variable Terms",
                    "equation": f"{diff_str} = {rhs_val}°",
                    "require_equation": True,
                    "require_reason": False,
                },
                {
                    "row_id": "s3",
                    "label": "Final Answer",
                    "equation": f"{var} = {x_val}°",
                    "require_equation": False,
                    "require_reason": False,
                    "unit_suffix": "°",
                },
            ]
        }
        accepted_setups = [
            {"equation": f"{e1_p} = {e2_p}", "reasons": [reason]},
            {"equation": f"{e2_p} = {e1_p}", "reasons": [reason]},
        ]
        sr_spec = StatementReasonSpec(
            mode="single_step_reason",
            reason_bank=bank,
            rows=[
                StatementReasonRowPrompt(
                    row_id="r1",
                    statement_prefix_latex=f"${var} =$",
                    statement_placeholder="Value with °",
                    unit_suffix="°",
                )
            ],
            accepted_setups=accepted_setups,
            retry_working_spec=retry_spec,
        )
        sign_trap = abs(b2 + b1) // diff if abs(b2 + b1) % diff == 0 else x_val + 8
        if sign_trap == x_val or sign_trap <= 0:
            sign_trap = x_val + 8
        mc_options, correct_opt = build_mc_options(
            f"{x_val}^\\circ",
            [f"{sign_trap}^\\circ", f"{x_val + 5}^\\circ", f"{x_val - 4}^\\circ", f"{int(params['ang'])}^\\circ"],
            rng,
            wrap_math=True,
        )
        misconceptions = {
            f"{sign_trap}° | {reason}": "Check your sign when moving the constant term across the equals sign.",
            f"{int(params['ang'])}° | {reason}": f"You found the angle size; the question asks for ${var}$.",
        }
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex=f"Step 1: Set vertically opposite angles equal: ${e1} = {e2}$ ($\\text{{vert. opp. }}\\angle\\text{{s}}$).",
                expected_sub_answer_exprs=[f"{e1_p} = {e2_p} | {reason}"],
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex=f"Step 2: Solve ${diff_str} = {rhs_val}^\\circ$ for ${var}$ and include $^\\circ$.",
                expected_sub_answer_exprs=[f"{x_val}° | {reason}"],
            ),
        ]
        return {
            "prompt": prompt,
            "target_list": [f"{x_val}° | {reason}"],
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

    if task_id == "angles_around_point_algebraic_sr":
        o_l = params["o_l"]
        var = params["unknown_var"]
        a1, a2, b1 = int(params["a1"]), int(params["a2"]), int(params["b1"])
        known_a, sum_a, const_sum, rhs_val, x_val = (
            int(params["known_a"]),
            int(params["sum_a"]),
            int(params["const_sum"]),
            int(params["rhs_val"]),
            int(params["x_val"]),
        )
        e1 = _fmt_linear_latex(a1, var, b1)
        e2 = _fmt_linear_latex(a2, var, 0)
        e1_p = _fmt_linear_diagram(a1, var, b1)
        e2_p = _fmt_linear_diagram(a2, var, 0)
        reason = "∠s around a pt"
        prompt = (
            f"Four angles around point ${o_l}$ measure $90^\\circ$, ${known_a}^\\circ$, ${e1}$, and ${e2}$. "
            f"Solve for ${var}$ and select the SA CAPS reason."
        )
        steps = [
            f"${e1} + {e2} + 90^\\circ + {known_a}^\\circ = 360^\\circ \\quad (\\angle\\text{{s around a pt}})$",
            f"${sum_a}{var} + {const_sum}^\\circ = 360^\\circ$",
            f"${sum_a}{var} = {rhs_val}^\\circ$",
            f"${var} = {x_val}^\\circ$",
        ]
        bank = _build_reason_bank(
            reason,
            ("∠s on a str. line", "adj. compl. ∠s", "vert. opp. ∠s", "sum of ∠s in △"),
            rng,
        )
        retry_spec = {
            "steps": [
                {
                    "row_id": "s1",
                    "label": "Geometric Equation & Reason",
                    "equation": f"{e1_p} + {e2_p} + 90° + {known_a}° = 360°",
                    "require_equation": True,
                    "require_reason": True,
                    "reason": reason,
                },
                {
                    "row_id": "s2",
                    "label": "Collect Like Terms",
                    "equation": f"{sum_a}{var} = {rhs_val}°",
                    "require_equation": True,
                    "require_reason": False,
                },
                {
                    "row_id": "s3",
                    "label": "Final Answer",
                    "equation": f"{var} = {x_val}°",
                    "require_equation": False,
                    "require_reason": False,
                    "unit_suffix": "°",
                },
            ]
        }
        accepted_setups = [
            {"equation": f"{e1_p} + {e2_p} + 90° + {known_a}° = 360°", "reasons": [reason]},
            {"equation": f"{sum_a}{var} + {const_sum}° = 360°", "reasons": [reason]},
        ]
        sr_spec = StatementReasonSpec(
            mode="single_step_reason",
            reason_bank=bank,
            rows=[
                StatementReasonRowPrompt(
                    row_id="r1",
                    statement_prefix_latex=f"${var} =$",
                    statement_placeholder="Value with °",
                    unit_suffix="°",
                )
            ],
            accepted_setups=accepted_setups,
            retry_working_spec=retry_spec,
        )
        forgot_90 = (360 - known_a - b1) // sum_a if (360 - known_a - b1) % sum_a == 0 else x_val + 18
        if forgot_90 == x_val or forgot_90 <= 0:
            forgot_90 = x_val + 18
        mc_options, correct_opt = build_mc_options(
            f"{x_val}^\\circ",
            [f"{forgot_90}^\\circ", f"{rhs_val}^\\circ", f"{x_val + 8}^\\circ", f"{x_val - 6}^\\circ"],
            rng,
            wrap_math=True,
        )
        misconceptions = {
            f"{forgot_90}° | {reason}": "Remember to include the $90^\\circ$ right-angle square in the $360^\\circ$ revolution sum.",
            f"{rhs_val}° | {reason}": f"Divide both sides of ${sum_a}{var} = {rhs_val}^\\circ$ by ${sum_a}$.",
        }
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex=f"Step 1: Add all four angles around ${o_l}$ (including the $90^\\circ$ square) to $360^\\circ$.",
                expected_sub_answer_exprs=[f"{e1_p} + {e2_p} + 90° + {known_a}° = 360° | {reason}"],
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex=f"Step 2: Solve ${sum_a}{var} = {rhs_val}^\\circ$ for ${var}$ and include $^\\circ$.",
                expected_sub_answer_exprs=[f"{x_val}° | {reason}"],
            ),
        ]
        return {
            "prompt": prompt,
            "target_list": [f"{x_val}° | {reason}"],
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

    # complementary_right_angle_algebraic_calc
    p_l, o_l, q_l, r_l = params["p_l"], params["o_l"], params["q_l"], params["r_l"]
    var = params["unknown_var"]
    a1, a2, b1, b2 = int(params["a1"]), int(params["a2"]), int(params["b1"]), int(params["b2"])
    sum_a, sum_b, rhs_val, x_val = (
        int(params["sum_a"]),
        int(params["sum_b"]),
        int(params["rhs_val"]),
        int(params["x_val"]),
    )
    e1 = _fmt_linear_latex(a1, var, b1)
    e2 = _fmt_linear_latex(a2, var, b2)
    e1_p = _fmt_linear_diagram(a1, var, b1)
    e2_p = _fmt_linear_diagram(a2, var, b2)
    reason = "adj. compl. ∠s"
    prompt = (
        f"Perpendicular rays ${o_l}{p_l} \\perp {o_l}{r_l}$ form right angle $\\angle {p_l}{o_l}{r_l}$, "
        f"split by ray ${o_l}{q_l}$ into ${e1}$ and ${e2}$. Solve for ${var}$ (include $^\\circ$) and select the SA CAPS reason."
    )
    steps = [
        f"${e1} + {e2} = 90^\\circ \\quad (\\text{{adj. compl. }}\\angle\\text{{s}})$",
        f"${sum_a}{var} {_fmt_const_deg(sum_b)} = 90^\\circ$",
        f"${sum_a}{var} = {rhs_val}^\\circ$",
        f"${var} = {x_val}^\\circ$",
    ]
    bank = _build_reason_bank(
        reason,
        ("∠s on a str. line", "vert. opp. ∠s", "∠s around a pt", "sum of ∠s in △"),
        rng,
    )
    retry_spec = {
        "steps": [
            {
                "row_id": "s1",
                "label": "Geometric Equation & Reason",
                "equation": f"{e1_p} + {e2_p} = 90°",
                "require_equation": True,
                "require_reason": True,
                "reason": reason,
            },
            {
                "row_id": "s2",
                "label": "Collect Like Terms",
                "equation": f"{sum_a}{var} = {rhs_val}°",
                "require_equation": True,
                "require_reason": False,
            },
            {
                "row_id": "s3",
                "label": "Final Answer",
                "equation": f"{var} = {x_val}°",
                "require_equation": False,
                "require_reason": False,
                "unit_suffix": "°",
            },
        ]
    }
    accepted_setups = [
        {"equation": f"{e1_p} + {e2_p} = 90°", "reasons": [reason]},
        {"equation": f"{e2_p} + {e1_p} = 90°", "reasons": [reason]},
        {"equation": f"{sum_a}{var} {_fmt_const_plain(sum_b)} = 90°", "reasons": [reason]},
    ]
    sr_spec = StatementReasonSpec(
        mode="single_step_reason",
        reason_bank=bank,
        rows=[
            StatementReasonRowPrompt(
                row_id="r1",
                statement_prefix_latex=f"${var} =$",
                statement_placeholder="Value with °",
                unit_suffix="°",
            )
        ],
        accepted_setups=accepted_setups,
        accepted_reasons=[reason],
        accepted_paths=accepted_setups,
        retry_working_spec=retry_spec,
    )
    wrong_180 = (180 - sum_b) // sum_a if (180 - sum_b) % sum_a == 0 else x_val + 18
    if wrong_180 == x_val or wrong_180 <= 0:
        wrong_180 = x_val + 18
    mc_options, correct_opt = build_mc_options(
        f"{x_val}^\\circ",
        [f"{wrong_180}^\\circ", f"{rhs_val}^\\circ", f"{x_val + 6}^\\circ", f"{x_val - 4}^\\circ"],
        rng,
        wrap_math=True,
    )
    misconceptions = {
        f"{wrong_180}° | {reason}": "Adjacent complementary angles inside a $90^\\circ$ corner add up to $90^\\circ$, not $180^\\circ$.",
        f"{rhs_val}° | {reason}": f"Remember to divide both sides of ${sum_a}{var} = {rhs_val}^\\circ$ by ${sum_a}$.",
    }
    socratic = [
        SocraticStepServerOnly(
            step_index=0,
            hint_sa_latex=f"Step 1: Add both adjacent complementary angles to $90^\\circ$: ${e1} + {e2} = 90^\\circ$.",
            expected_sub_answer_exprs=[f"{e1_p} + {e2_p} = 90° | {reason}"],
        ),
        SocraticStepServerOnly(
            step_index=1,
            hint_sa_latex=f"Step 2: Solve ${sum_a}{var} = {rhs_val}^\\circ$ for ${var}$ (include $^\\circ$) and select $\\text{{adj. compl. }}\\angle\\text{{s}}$.",
            expected_sub_answer_exprs=[f"{x_val}° | {reason}"],
        ),
    ]
    return {
        "prompt": prompt,
        "target_list": [f"{x_val}° | {reason}"],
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
    """Build a concept-matched, spoiler-free InteractiveWorkedExample with diagram_spec and highlight IDs."""
    we_offset = 0
    if task_id in ("vert_opp_angles_sr", "vert_opp_numbered_sr"):
        base_a = int(we_params["a"])
        we_offset = 10 if (base_a <= 66 or (104 <= base_a <= 122)) else 4
        if 76 < base_a + we_offset < 104 or base_a + we_offset > 132:
            we_offset = 4
            if 76 < base_a + we_offset < 104 or base_a + we_offset > 132:
                we_params = dict(we_params, a=56, x_val=56)
                we_offset = 10

    diagram = _build_diagram(
        task_id, we_params, seed, is_worked_example=True, we_offset=we_offset
    )

    if task_id == "straight_line_angles_sr":
        p_l, q_l, r_l, s_l = we_params["p_l"], we_params["q_l"], we_params["r_l"], we_params["s_l"]
        var, a, x_val = we_params["unknown_var"], int(we_params["a"]), int(we_params["x_val"])
        return build_geometry_worked_example(
            rule_summary_sa_latex=_RULE_SUMMARY,
            example_prompt_sa_latex=(
                f"On straight line ${p_l}{q_l}{r_l}$, $\\angle {p_l}{q_l}{s_l}$ is ${a}^\\circ$ "
                f"and $\\angle {s_l}{q_l}{r_l}$ is ${var}$. Find ${var}$ and select the SA CAPS reason."
            ),
            solution_steps=[
                f"${var} + {a}^\\circ = 180^\\circ$ ($\\angle$s on a str. line)",
                f"${var} = 180 - {a}$",
            ],
            step_labels=[
                "Adjacent angles on a straight line sum to 180°",
                "Subtract the known angle from 180°",
            ],
            step_highlight_ids=[["seg_line", "ang_given", "ang_unknown"], ["ang_unknown", q_l]],
            faded_step_prompt_latex=f"${var} = \\square^\\circ$",
            faded_step_canonical_answer=str(x_val),
            notebook_title=spec_title,
            diagram_spec=diagram,
        )

    if task_id == "complementary_right_angle_sr":
        p_l, o_l, q_l, r_l = we_params["p_l"], we_params["o_l"], we_params["q_l"], we_params["r_l"]
        var, a, x_val = we_params["unknown_var"], int(we_params["a"]), int(we_params["x_val"])
        return build_geometry_worked_example(
            rule_summary_sa_latex=_RULE_SUMMARY,
            example_prompt_sa_latex=(
                f"Perpendicular rays ${o_l}{p_l} \\perp {o_l}{r_l}$ form right angle $\\angle {p_l}{o_l}{r_l}$, "
                f"split into $\\angle {p_l}{o_l}{q_l}$ of ${a}^\\circ$ and $\\angle {q_l}{o_l}{r_l}$ of ${var}$. "
                f"Find ${var}$ with reason."
            ),
            solution_steps=[
                f"${var} + {a}^\\circ = 90^\\circ$ (adj. compl. $\\angle$s)",
                f"${var} = 90 - {a}$",
            ],
            step_labels=[
                "Adjacent complementary angles add up to 90°",
                "Subtract the known angle from 90°",
            ],
            step_highlight_ids=[["ang_right", "ang_given", "ang_unknown"], ["ang_unknown", o_l]],
            faded_step_prompt_latex=f"${var} = \\square^\\circ$",
            faded_step_canonical_answer=str(x_val),
            notebook_title=spec_title,
            diagram_spec=diagram,
        )

    if task_id in ("vert_opp_angles_sr", "vert_opp_numbered_sr"):
        p_l, q_l, r_l, s_l, o_l = (
            we_params["p_l"],
            we_params["q_l"],
            we_params["r_l"],
            we_params["s_l"],
            we_params["o_l"],
        )
        var, a = we_params["unknown_var"], int(we_params["a"])
        given_tot = a + we_offset
        return build_geometry_worked_example(
            rule_summary_sa_latex=_RULE_SUMMARY,
            example_prompt_sa_latex=(
                f"Straight lines ${p_l}{q_l}$ and ${r_l}{s_l}$ cross at ${o_l}$, with "
                f"$\\angle {p_l}{o_l}{r_l}$ measuring ${given_tot}^\\circ$ and "
                f"$\\angle {q_l}{o_l}{s_l}$ measuring ${var} + {we_offset}^\\circ$. Find ${var}$ with reason."
            ),
            solution_steps=[
                f"${var} + {we_offset}^\\circ = {given_tot}^\\circ$ (vert. opp. $\\angle$s)",
                f"${var} = {given_tot} - {we_offset}$",
            ],
            step_labels=[
                "Vertically opposite angles at the intersection are equal",
                "Isolate the unknown angle",
            ],
            step_highlight_ids=[["seg_line_1", "seg_line_2", "ang_given", "ang_unknown"], ["ang_unknown", o_l]],
            faded_step_prompt_latex=f"${var} = \\square^\\circ$",
            faded_step_canonical_answer=str(a),
            notebook_title=spec_title,
            diagram_spec=diagram,
        )

    if task_id == "angles_around_point_sr":
        o_l = we_params["o_l"]
        var = we_params["unknown_var"]
        a, b, c = int(we_params["a"]), int(we_params["b"]), int(we_params["c"])
        known_sum, x_val = int(we_params["known_sum"]), int(we_params["x_val"])
        return build_geometry_worked_example(
            rule_summary_sa_latex=_RULE_SUMMARY,
            example_prompt_sa_latex=(
                f"Four angles around point ${o_l}$ measure ${a}^\\circ$, ${b}^\\circ$, ${c}^\\circ$, "
                f"and ${var}$. Find ${var}$ and select the SA CAPS reason."
            ),
            solution_steps=[
                f"${var} + {a}^\\circ + {b}^\\circ + {c}^\\circ = 360^\\circ$ ($\\angle$s around a pt)",
                f"${var} = 360 - {known_sum}$",
            ],
            step_labels=[
                "Angles meeting around a point sum to 360°",
                "Subtract the combined known angles from 360°",
            ],
            step_highlight_ids=[["ang_1", "ang_2", "ang_3", "ang_unknown"], ["ang_unknown", o_l]],
            faded_step_prompt_latex=f"${var} = \\square^\\circ$",
            faded_step_canonical_answer=str(x_val),
            notebook_title=spec_title,
            diagram_spec=diagram,
        )

    if task_id == "straight_line_three_angles_sr":
        p_l, q_l, r_l, s_l, t_l = (
            we_params["p_l"],
            we_params["q_l"],
            we_params["r_l"],
            we_params["s_l"],
            we_params["t_l"],
        )
        var, a = we_params["unknown_var"], int(we_params["a"])
        known_sum, x_val = int(we_params["known_sum"]), int(we_params["x_val"])
        return build_geometry_worked_example(
            rule_summary_sa_latex=_RULE_SUMMARY,
            example_prompt_sa_latex=(
                f"On straight line ${p_l}{q_l}{r_l}$, $\\angle {p_l}{q_l}{s_l}$ is ${a}^\\circ$, "
                f"$\\angle {s_l}{q_l}{t_l}$ is $90^\\circ$, and $\\angle {t_l}{q_l}{r_l}$ is ${var}$. Find ${var}$ with reason."
            ),
            solution_steps=[
                f"${var} + {a}^\\circ + 90^\\circ = 180^\\circ$ ($\\angle$s on a str. line)",
                f"${var} = 180 - {known_sum}$",
            ],
            step_labels=[
                "All three adjacent angles on the straight line sum to 180°",
                "Subtract the combined known angles from 180°",
            ],
            step_highlight_ids=[["seg_line", "ang_given", "ang_right", "ang_unknown"], ["ang_unknown", q_l]],
            faded_step_prompt_latex=f"${var} = \\square^\\circ$",
            faded_step_canonical_answer=str(x_val),
            notebook_title=spec_title,
            diagram_spec=diagram,
        )

    if task_id == "straight_line_algebraic_sr":
        p_l, q_l, r_l, s_l = we_params["p_l"], we_params["q_l"], we_params["r_l"], we_params["s_l"]
        var = we_params["unknown_var"]
        a1, a2, b1, b2 = int(we_params["a1"]), int(we_params["a2"]), int(we_params["b1"]), int(we_params["b2"])
        sum_a, sum_b, rhs_val, x_val = (
            int(we_params["sum_a"]),
            int(we_params["sum_b"]),
            int(we_params["rhs_val"]),
            int(we_params["x_val"]),
        )
        e1 = _fmt_linear_latex(a1, var, b1)
        e2 = _fmt_linear_latex(a2, var, b2)
        return build_geometry_worked_example(
            rule_summary_sa_latex=_RULE_SUMMARY,
            example_prompt_sa_latex=(
                f"On straight line ${p_l}{q_l}{r_l}$, adjacent angles $\\angle {p_l}{q_l}{s_l}$ and "
                f"$\\angle {s_l}{q_l}{r_l}$ measure ${e1}$ and ${e2}$. Solve for ${var}$ with reason."
            ),
            solution_steps=[
                f"${e1} + {e2} = 180^\\circ$ ($\\angle$s on a str. line)",
                f"${sum_a}{var} {_fmt_const_deg(sum_b)} = 180^\\circ$",
                f"${sum_a}{var} = {rhs_val}$",
            ],
            step_labels=[
                "Sum adjacent straight-line angles to 180°",
                "Collect like terms on the LHS",
                "Isolate the variable term",
            ],
            step_highlight_ids=[["seg_line", "ang_given", "ang_unknown"], ["ang_given", "ang_unknown"], ["ang_unknown", q_l]],
            faded_step_prompt_latex=f"${var} = \\square^\\circ$",
            faded_step_canonical_answer=str(x_val),
            notebook_title=spec_title,
            diagram_spec=diagram,
        )

    if task_id == "vert_opp_algebraic_sr":
        p_l, q_l, r_l, s_l, o_l = (
            we_params["p_l"],
            we_params["q_l"],
            we_params["r_l"],
            we_params["s_l"],
            we_params["o_l"],
        )
        var = we_params["unknown_var"]
        a1, a2, diff = int(we_params["a1"]), int(we_params["a2"]), int(we_params["diff"])
        b1, b2, rhs_val, x_val = (
            int(we_params["b1"]),
            int(we_params["b2"]),
            int(we_params["rhs_val"]),
            int(we_params["x_val"]),
        )
        e1 = _fmt_linear_latex(a1, var, b1)
        e2 = _fmt_linear_latex(a2, var, b2)
        last_eq = f"${var} = {b2} - ({b1})$" if diff == 1 else f"${diff}{var} = {rhs_val}$"
        return build_geometry_worked_example(
            rule_summary_sa_latex=_RULE_SUMMARY,
            example_prompt_sa_latex=(
                f"Straight lines ${p_l}{q_l}$ and ${r_l}{s_l}$ intersect at ${o_l}$ with vertically opposite "
                f"angles ${e1}$ and ${e2}$. Solve for ${var}$ with reason."
            ),
            solution_steps=[
                f"${e1} = {e2}$ (vert. opp. $\\angle$s)",
                last_eq,
            ],
            step_labels=[
                "Set vertically opposite angles equal",
                "Group variable terms and constants",
            ],
            step_highlight_ids=[["seg_line_1", "seg_line_2", "ang_given", "ang_unknown"], ["ang_given", "ang_unknown"]],
            faded_step_prompt_latex=f"${var} = \\square^\\circ$",
            faded_step_canonical_answer=str(x_val),
            notebook_title=spec_title,
            diagram_spec=diagram,
        )

    if task_id == "angles_around_point_algebraic_sr":
        o_l = we_params["o_l"]
        var = we_params["unknown_var"]
        a1, a2, b1 = int(we_params["a1"]), int(we_params["a2"]), int(we_params["b1"])
        known_a, sum_a, const_sum, rhs_val, x_val = (
            int(we_params["known_a"]),
            int(we_params["sum_a"]),
            int(we_params["const_sum"]),
            int(we_params["rhs_val"]),
            int(we_params["x_val"]),
        )
        e1 = _fmt_linear_latex(a1, var, b1)
        e2 = _fmt_linear_latex(a2, var, 0)
        return build_geometry_worked_example(
            rule_summary_sa_latex=_RULE_SUMMARY,
            example_prompt_sa_latex=(
                f"Four angles around point ${o_l}$ measure $90^\\circ$, ${known_a}^\\circ$, ${e1}$, and ${e2}$. "
                f"Solve for ${var}$ with reason."
            ),
            solution_steps=[
                f"${e1} + {e2} + 90^\\circ + {known_a}^\\circ = 360^\\circ$ ($\\angle$s around a pt)",
                f"${sum_a}{var} + {const_sum}^\\circ = 360^\\circ$",
                f"${sum_a}{var} = {rhs_val}$",
            ],
            step_labels=[
                "Sum all four revolution angles to 360°",
                "Collect like terms on the LHS",
                "Isolate the variable term",
            ],
            step_highlight_ids=[["ang_1", "ang_2", "ang_3", "ang_unknown"], ["ang_3", "ang_unknown"], ["ang_unknown", o_l]],
            faded_step_prompt_latex=f"${var} = \\square^\\circ$",
            faded_step_canonical_answer=str(x_val),
            notebook_title=spec_title,
            diagram_spec=diagram,
        )

    # complementary_right_angle_algebraic_calc
    p_l, o_l, q_l, r_l = we_params["p_l"], we_params["o_l"], we_params["q_l"], we_params["r_l"]
    var = we_params["unknown_var"]
    a1, a2, b1, b2 = int(we_params["a1"]), int(we_params["a2"]), int(we_params["b1"]), int(we_params["b2"])
    sum_a, sum_b, rhs_val, x_val = (
        int(we_params["sum_a"]),
        int(we_params["sum_b"]),
        int(we_params["rhs_val"]),
        int(we_params["x_val"]),
    )
    e1 = _fmt_linear_latex(a1, var, b1)
    e2 = _fmt_linear_latex(a2, var, b2)
    return build_geometry_worked_example(
        rule_summary_sa_latex=_RULE_SUMMARY,
        example_prompt_sa_latex=(
            f"Perpendicular rays ${o_l}{p_l} \\perp {o_l}{r_l}$ form right angle $\\angle {p_l}{o_l}{r_l}$, "
            f"split into ${e1}$ and ${e2}$. Calculate ${var}$."
        ),
        solution_steps=[
            f"${e1} + {e2} = 90^\\circ$ (adj. compl. $\\angle$s)",
            f"${sum_a}{var} {_fmt_const_deg(sum_b)} = 90^\\circ$",
            f"${sum_a}{var} = {rhs_val}$",
        ],
        step_labels=[
            "Sum adjacent complementary angles to 90°",
            "Collect like terms on the LHS",
            "Isolate the variable term",
        ],
        step_highlight_ids=[["ang_right", "ang_given", "ang_unknown"], ["ang_given", "ang_unknown"], ["ang_unknown", o_l]],
        faded_step_prompt_latex=f"${var} = \\square^\\circ$",
        faded_step_canonical_answer=str(x_val),
        notebook_title=spec_title,
        diagram_spec=diagram,
    )


@register_node_generator(NODE_ID)
class StraightLineAngleRulesGenerator(QuestionGenerator):
    """Atomic micro-generator for gr9_ssg_008: Straight-Line Angle Rules."""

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
        params["retry_working_spec"] = rendered["retry_spec"]
        params["accepted_setups"] = rendered["accepted_setups"]
        params["accepted_reasons"] = rendered["accepted_reasons"]

        active_ans_key = str(params.get("x_val", ""))
        we_params = params
        for retry in range(1, 25):
            cand_rng = make_rng(NODE_ID, cognitive_level, eff_seed, salt=701 + retry * 13)
            cand = _sample_task_params(
                task_id,
                cand_rng,
                seed=eff_seed + 11 + retry,
                sub_variant=sub_variant,
                occ=occ + 3 + retry,
            )
            cand_key = str(cand.get("x_val", ""))
            a_distinct = params.get("a") is None or cand.get("a") != params.get("a")
            if cand != params and cand_key != active_ans_key and a_distinct:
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
            fallback_base=int(params.get("x_val", 60)),
            reason_suffix=reason_suffix,
        )

        worked_example = _build_worked_example(
            task_id,
            we_params,
            seed=eff_seed + 500,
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
