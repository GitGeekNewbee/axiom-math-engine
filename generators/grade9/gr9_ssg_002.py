"""Standalone micro-generator for gr9_ssg_002: Quadrilaterals and Their Diagonals."""

from __future__ import annotations

import math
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
    Point2D,
    build_diagram_spec,
    deg_to_rad,
    format_sa_angle_label,
    format_sa_length_label,
    intersect_lines,
    make_angle,
    make_point,
    make_polygon,
    make_segment,
    parallel_through,
    point_on_ray,
    transform_diagram_spec,
)
from generators.grade9._geometry_layout import build_validated_diagram
from generators.grade9._geometry_preview import _outward_seg_offset, _pick_safe_variable

NODE_ID = "gr9_ssg_002"

_RULE_SUMMARY = (
    "**Quadrilaterals and Their Diagonals (SA CAPS):**\n"
    "1. **Parallelogram ($\\parallel\\text{gram}$) & Trapezium:** In a $\\parallel\\text{gram}$, opposite sides are equal ($\\text{opp. sides of }\\parallel\\text{gram}$), opposite angles are equal ($\\text{opp. }\\angle\\text{s of }\\parallel\\text{gram}$), and diagonals bisect each other ($\\text{diags of }\\parallel\\text{gram bisect}$). A trapezium has one pair of parallel sides, so co-interior angles sum to $180^\\circ$.\n"
    "2. **Rectangle & Square:** Rectangles have $90^\\circ$ corners ($\\angle\\text{s of rectangle} = 90^\\circ$) and equal diagonals ($\\text{diags of rectangle} =$). Squares have equal, perpendicular diagonals ($\\text{diags of square} = \\text{and }\\perp$).\n"
    "3. **Rhombus & Kite:** Rhombus diagonals bisect each other at $90^\\circ$ and bisect vertex angles. Kite diagonals are perpendicular ($\\text{diags of kite }\\perp$), and one pair of opposite angles is equal ($\\text{one pair opp. }\\angle\\text{s of kite} =$)."
)

_TIER_SLOTS: dict[int, list[tuple[str, str | None]]] = {
    1: [
        ("parallelogram_opp_angles_sr", None),
        ("parallelogram_diags_bisect_sr", None),
        ("parallelogram_opp_sides_sr", None),
        ("trapezium_coint_angles_sr", None),
    ],
    2: [
        ("rectangle_corner_angle_sr", None),
        ("rectangle_diags_equal_sr", None),
        ("square_diags_perp_sr", None),
    ],
    3: [
        ("rhombus_diags_perp_sr", None),
        ("rhombus_diags_bisect_angles_sr", None),
    ],
    4: [
        ("kite_opp_angles_equal_sr", None),
        ("kite_diag_perp_triangle_calc", None),
        ("kite_full_quad_angle_calc", None),
    ],
}

_QUAD_LETTERS: tuple[tuple[str, str, str, str, str], ...] = (
    ("A", "B", "C", "D", "O"),
    ("P", "Q", "R", "S", "T"),
    ("K", "L", "M", "N", "O"),
    ("E", "F", "G", "H", "T"),
    ("D", "E", "F", "G", "M"),
)

_QUAD_REASON_POOL: tuple[str, ...] = (
    "opp. ∠s of ∥gram",
    "opp. sides of ∥gram",
    "diags of ∥gram bisect",
    "∠s of rectangle = 90°",
    "diags of rectangle =",
    "diags of square = and ⊥",
    "diags of rhombus bisect at 90°",
    "diags of rhombus bisect ∠s",
    "diags of kite ⊥",
    "one pair opp. ∠s of kite =",
)


def _fmt_const_deg(val: int) -> str:
    return f"+ {val}^\\circ" if val > 0 else f"- {-val}^\\circ"


def _fmt_const_plain_deg(val: int) -> str:
    return f"+ {val}°" if val > 0 else f"- {-val}°"


def _fmt_const_num(val: int) -> str:
    return f"+ {val}" if val > 0 else f"- {-val}"


def _make_retry_spec(
    *,
    step1_label: str,
    step1_eq: str,
    step1_reason: str,
    step2_label: str,
    step2_eq: str,
    final_var: str,
    final_val: int,
    unit_suffix: str | None,
) -> dict[str, Any]:
    final_str = f"{final_val}{unit_suffix}" if unit_suffix == "°" else str(final_val)
    step3: dict[str, Any] = {
        "row_id": "s3",
        "label": "Final Answer",
        "equation": f"{final_var} = {final_str}",
        "require_equation": False,
        "require_reason": False,
    }
    if unit_suffix is not None:
        step3["unit_suffix"] = unit_suffix
    return {
        "steps": [
            {
                "row_id": "s1",
                "label": step1_label,
                "equation": step1_eq,
                "require_equation": True,
                "require_reason": True,
                "reason": step1_reason,
            },
            {
                "row_id": "s2",
                "label": step2_label,
                "equation": step2_eq,
                "require_equation": True,
                "require_reason": False,
            },
            step3,
        ]
    }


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


def _pick_quad_letters(seed: int | None, occ: int, salt: int) -> tuple[str, str, str, str, str]:
    idx = ((seed or 1) * 7 + occ * 3 + salt) % len(_QUAD_LETTERS)
    return _QUAD_LETTERS[idx]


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

    if task_id == "parallelogram_opp_angles_sr":
        valid: list[tuple[int, int, int, int]] = []
        for a in (54, 62, 66, 72, 108, 114, 122, 128):
            for m in (2, 3):
                for x_val in (18, 20, 22, 24, 26, 30, 34, 38):
                    c = a - m * x_val
                    if c == 0 or abs(c) > 30:
                        continue
                    if a == 68 and m == 2 and c == 12:
                        continue
                    if (180 - a - c) == x_val * m:
                        continue
                    valid.append((a, m, x_val, c))
        a, m, x_val, c = pick_from_pool(valid, NODE_ID, seed, rng, salt=11, occ=occ)
        v0, v1, v2, v3, _ = _pick_quad_letters(seed, occ, salt=3)
        var = _pick_safe_variable(rng, (v0, v1, v2, v3))
        return {
            "a": a,
            "m": m,
            "x_val": x_val,
            "c": c,
            "rhs_val": a - c,
            "v0": v0,
            "v1": v1,
            "v2": v2,
            "v3": v3,
            "unknown_var": var,
        }

    if task_id == "parallelogram_diags_bisect_sr":
        valid_d: list[tuple[int, int, int, int]] = []
        for m in (2, 3):
            for x_val in (4, 5, 6, 8, 9, 10):
                for c in (-7, -5, -4, 3, 4, 5):
                    seg_len = m * x_val + c
                    if not (7 <= seg_len <= 28):
                        continue
                    if m == 2 and c == -3 and seg_len == 11:
                        continue
                    valid_d.append((m, x_val, c, seg_len))
        m, x_val, c, seg_len = pick_from_pool(valid_d, NODE_ID, seed, rng, salt=13, occ=occ)
        v0, v1, v2, v3, o_l = _pick_quad_letters(seed, occ, salt=5)
        var = _pick_safe_variable(rng, (v0, v1, v2, v3, o_l))
        return {
            "m": m,
            "x_val": x_val,
            "c": c,
            "seg_len": seg_len,
            "rhs_val": seg_len - c,
            "v0": v0,
            "v1": v1,
            "v2": v2,
            "v3": v3,
            "o_l": o_l,
            "unknown_var": var,
        }

    if task_id == "parallelogram_opp_sides_sr":
        valid_s: list[tuple[int, int, int, int]] = []
        for m in (2, 3, 4):
            for x_val in (4, 5, 6, 7, 8, 9):
                for c in (-6, -4, -2, 2, 4, 6):
                    side_len = m * x_val + c
                    if 10 <= side_len <= 34:
                        valid_s.append((m, x_val, c, side_len))
        m, x_val, c, side_len = pick_from_pool(valid_s, NODE_ID, seed, rng, salt=17, occ=occ)
        v0, v1, v2, v3, _ = _pick_quad_letters(seed, occ, salt=7)
        var = _pick_safe_variable(rng, (v0, v1, v2, v3))
        return {
            "m": m,
            "x_val": x_val,
            "c": c,
            "side_len": side_len,
            "rhs_val": side_len - c,
            "v0": v0,
            "v1": v1,
            "v2": v2,
            "v3": v3,
            "unknown_var": var,
        }

    if task_id == "trapezium_coint_angles_sr":
        pool = (58, 62, 66, 70, 74, 78, 104, 108, 114, 118, 124)
        a = int(pick_from_pool(pool, NODE_ID, seed, rng, salt=18, occ=occ))
        x_val = 180 - a
        v0, v1, v2, v3, _ = _pick_quad_letters(seed, occ, salt=9)
        var = _pick_safe_variable(rng, (v0, v1, v2, v3))
        return {
            "a": a,
            "x_val": x_val,
            "v0": v0,
            "v1": v1,
            "v2": v2,
            "v3": v3,
            "unknown_var": var,
        }

    if task_id == "rectangle_corner_angle_sr":
        # Angles in [28, 36] U [54, 62] keep rectangle clearly non-square while staying spacious
        pool = (28, 30, 32, 34, 36, 54, 56, 58, 60, 62)
        a = int(pick_from_pool(pool, NODE_ID, seed, rng, salt=19, occ=occ))
        x_val = 90 - a
        v0, v1, v2, v3, _ = _pick_quad_letters(seed, occ, salt=11)
        var = _pick_safe_variable(rng, (v0, v1, v2, v3))
        return {
            "a": a,
            "x_val": x_val,
            "v0": v0,
            "v1": v1,
            "v2": v2,
            "v3": v3,
            "unknown_var": var,
        }

    if task_id == "rectangle_diags_equal_sr":
        valid_r: list[tuple[int, int, int, int]] = []
        for m in (2, 3, 4):
            for x_val in (4, 5, 7, 8, 9, 10):
                for c in (-6, -4, -2, 2, 4, 6):
                    diag_len = m * x_val + c
                    if not (12 <= diag_len <= 36):
                        continue
                    if m == 3 and c == 4 and diag_len == 22:
                        continue
                    valid_r.append((m, x_val, c, diag_len))
        m, x_val, c, diag_len = pick_from_pool(valid_r, NODE_ID, seed, rng, salt=23, occ=occ)
        v0, v1, v2, v3, o_l = _pick_quad_letters(seed, occ, salt=13)
        var = _pick_safe_variable(rng, (v0, v1, v2, v3, o_l))
        return {
            "m": m,
            "x_val": x_val,
            "c": c,
            "diag_len": diag_len,
            "rhs_val": diag_len - c,
            "v0": v0,
            "v1": v1,
            "v2": v2,
            "v3": v3,
            "o_l": o_l,
            "unknown_var": var,
        }

    if task_id in ("square_diags_perp_sr", "rhombus_diags_perp_sr"):
        is_sq = task_id == "square_diags_perp_sr"
        x_choices = (16, 18, 20, 22, 24, 28, 30) if is_sq else (15, 18, 20, 22, 26, 28, 32)
        valid_p: list[tuple[int, int, int]] = []
        for m in (2, 3, 4, 5):
            for x_val in x_choices:
                c = 90 - m * x_val
                if c == 0 or abs(c) > 34:
                    continue
                if is_sq and m == 3 and c == 15:
                    continue
                if not is_sq and m == 4 and c == -10:
                    continue
                valid_p.append((m, x_val, c))
        m, x_val, c = pick_from_pool(valid_p, NODE_ID, seed, rng, salt=29 if is_sq else 31, occ=occ)
        v0, v1, v2, v3, o_l = _pick_quad_letters(seed, occ, salt=17 if is_sq else 19)
        var = _pick_safe_variable(rng, (v0, v1, v2, v3, o_l))
        return {
            "m": m,
            "x_val": x_val,
            "c": c,
            "rhs_val": 90 - c,
            "v0": v0,
            "v1": v1,
            "v2": v2,
            "v3": v3,
            "o_l": o_l,
            "unknown_var": var,
        }

    if task_id == "rhombus_diags_bisect_angles_sr":
        valid_rb: list[tuple[int, int, int, int]] = []
        for half_ang in (26, 28, 30, 34, 36, 54, 58, 62):
            for m in (2, 3):
                for x_val in (10, 12, 14, 16, 18, 20, 22):
                    c = half_ang - m * x_val
                    if c != 0 and abs(c) <= 20:
                        valid_rb.append((half_ang, m, x_val, c))
        half_ang, m, x_val, c = pick_from_pool(valid_rb, NODE_ID, seed, rng, salt=37, occ=occ)
        v0, v1, v2, v3, _ = _pick_quad_letters(seed, occ, salt=23)
        var = _pick_safe_variable(rng, (v0, v1, v2, v3))
        return {
            "half_ang": half_ang,
            "m": m,
            "x_val": x_val,
            "c": c,
            "rhs_val": half_ang - c,
            "v0": v0,
            "v1": v1,
            "v2": v2,
            "v3": v3,
            "unknown_var": var,
        }

    if task_id == "kite_opp_angles_equal_sr":
        valid_ko: list[tuple[int, int, int, int]] = []
        for b_ang in (104, 108, 112, 118, 122, 126):
            for m in (2, 3):
                for x_val in (32, 34, 36, 38, 42, 46, 50):
                    c = b_ang - m * x_val
                    if c != 0 and abs(c) <= 30:
                        valid_ko.append((b_ang, m, x_val, c))
        b_ang, m, x_val, c = pick_from_pool(valid_ko, NODE_ID, seed, rng, salt=41, occ=occ)
        v0, v1, v2, v3, _ = _pick_quad_letters(seed, occ, salt=29)
        var = _pick_safe_variable(rng, (v0, v1, v2, v3))
        return {
            "b_ang": b_ang,
            "m": m,
            "x_val": x_val,
            "c": c,
            "rhs_val": b_ang - c,
            "v0": v0,
            "v1": v1,
            "v2": v2,
            "v3": v3,
            "unknown_var": var,
        }

    if task_id == "kite_diag_perp_triangle_calc":
        pool = (28, 30, 32, 36, 38, 42, 48, 52)
        a = int(pick_from_pool(pool, NODE_ID, seed, rng, salt=43, occ=occ))
        x_val = 90 - a
        v0, v1, v2, v3, o_l = _pick_quad_letters(seed, occ, salt=31)
        var = _pick_safe_variable(rng, (v0, v1, v2, v3, o_l))
        return {
            "a": a,
            "sum_known": 90 + a,
            "x_val": x_val,
            "v0": v0,
            "v1": v1,
            "v2": v2,
            "v3": v3,
            "o_l": o_l,
            "unknown_var": var,
        }

    if task_id == "kite_full_quad_angle_calc":
        valid_kf: list[tuple[int, int, int]] = []
        for a in (64, 68, 74, 76, 104, 106, 112):
            for c in (48, 52, 58, 62, 66, 70):
                rem = 360 - a - c
                if a == c or rem % 2 != 0:
                    continue
                x_val = rem // 2
                if not (104 <= x_val <= 128):
                    continue
                if a == 72 and c == 56:
                    continue
                valid_kf.append((a, c, x_val))
        a, c, x_val = pick_from_pool(valid_kf, NODE_ID, seed, rng, salt=47, occ=occ)
        v0, v1, v2, v3, _ = _pick_quad_letters(seed, occ, salt=37)
        var = _pick_safe_variable(rng, (v0, v1, v2, v3))
        return {
            "a": a,
            "c": c,
            "ac_sum": a + c,
            "rem": 360 - a - c,
            "x_val": x_val,
            "v0": v0,
            "v1": v1,
            "v2": v2,
            "v3": v3,
            "unknown_var": var,
        }

    raise ValueError(f"Unsupported task_id '{task_id}' in {NODE_ID}")


def _build_kite_coords(ang_a_deg: float, ang_c_deg: float) -> tuple[Point2D, Point2D, Point2D, Point2D, Point2D]:
    """Build exact kite (A, B, C, D, O) with AB = AD, CB = CD, angle A = ang_a_deg, angle C = ang_c_deg."""
    half_a = ang_a_deg / 2.0
    half_c = ang_c_deg / 2.0
    half_cross = 68.0
    arm_a = half_cross / math.tan(deg_to_rad(half_a))
    arm_c = half_cross / math.tan(deg_to_rad(half_c))
    o_pt = (210.0, 130.0)
    a_pt = (o_pt[0], o_pt[1] - arm_a)
    c_pt = (o_pt[0], o_pt[1] + arm_c)
    b_pt = (o_pt[0] + half_cross, o_pt[1])
    d_pt = (o_pt[0] - half_cross, o_pt[1])
    return a_pt, b_pt, c_pt, d_pt, o_pt


def _build_diagram(task_id: str, params: dict[str, Any], seed: int) -> dict[str, Any]:
    """Construct a validated, Stage 0.6 compliant quadrilateral diagram_spec."""

    def _candidate(s: int, attempt: int) -> dict[str, Any]:
        rng = random.Random(s * 1009 + attempt * 97 + 23)
        rot_deg = _stratified_rot(s, attempt, rng)
        flip_x = bool((s + attempt) % 2 == 1)
        flip_y = bool(((s // 2) + attempt) % 2 == 1)
        var = params["unknown_var"]
        v0, v1, v2, v3 = params["v0"], params["v1"], params["v2"], params["v3"]

        if task_id in ("parallelogram_opp_angles_sr", "parallelogram_diags_bisect_sr", "parallelogram_opp_sides_sr"):
            skew = float(params["a"]) if task_id == "parallelogram_opp_angles_sr" else 68.0
            if skew > 90.0:
                acute_corner = 180.0 - skew
                p0 = (100.0, 190.0)
                p1 = point_on_ray(p0, 0.0, 168.0)
                p3 = point_on_ray(p0, -skew, 114.0)
                p2 = parallel_through(p3, p0, p1, 168.0)
            else:
                acute_corner = skew
                p0 = (90.0, 190.0)
                p1 = point_on_ray(p0, 0.0, 168.0)
                p3 = point_on_ray(p0, -acute_corner, 114.0)
                p2 = parallel_through(p3, p0, p1, 168.0)
            cent: Point2D = (
                (p0[0] + p1[0] + p2[0] + p3[0]) / 4.0,
                (p0[1] + p1[1] + p2[1] + p3[1]) / 4.0,
            )

            if task_id == "parallelogram_opp_angles_sr":
                a, m, c = int(params["a"]), int(params["m"]), int(params["c"])
                expr_c = f"{m}{var} {_fmt_const_plain_deg(c)}"
                points = {
                    v0: make_point(*p0, v0, show_dot=True),
                    v1: make_point(*p1, v1, show_dot=True),
                    v2: make_point(*p2, v2, show_dot=True),
                    v3: make_point(*p3, v3, show_dot=True),
                }
                segments = [
                    make_segment(v0, v1, parallel_marks=1, seg_id="seg_bot"),
                    make_segment(v3, v2, parallel_marks=1, seg_id="seg_top"),
                    make_segment(v0, v3, parallel_marks=2, seg_id="seg_left"),
                    make_segment(v1, v2, parallel_marks=2, seg_id="seg_right"),
                ]
                angles = [
                    make_angle(v0, v1, v3, arc_count=0, radius=24.0, label=format_sa_angle_label(a, 0), angle_id="ang_given"),
                    make_angle(v2, v1, v3, arc_count=0, radius=24.0, label=expr_c, highlight=True, angle_id="ang_unknown"),
                ]
                alt_text = f"Parallelogram {v0}{v1}{v2}{v3} with opposite angles {a}° at {v0} and {expr_c} at {v2}."

            elif task_id == "parallelogram_diags_bisect_sr":
                o_l = params["o_l"]
                m, c, seg_len = int(params["m"]), int(params["c"]), int(params["seg_len"])
                o_pt = intersect_lines(p0, p2, p1, p3)
                assert o_pt is not None
                expr_seg = f"{m}{var} {_fmt_const_num(c)} cm"
                points = {
                    v0: make_point(*p0, v0, show_dot=True),
                    v1: make_point(*p1, v1, show_dot=True),
                    v2: make_point(*p2, v2, show_dot=True),
                    v3: make_point(*p3, v3, show_dot=True),
                    o_l: make_point(*o_pt, o_l, show_dot=True),
                }
                segments = [
                    make_segment(v0, v1, parallel_marks=1, seg_id="seg_bot"),
                    make_segment(v3, v2, parallel_marks=1, seg_id="seg_top"),
                    make_segment(v0, v3, parallel_marks=2, seg_id="seg_left"),
                    make_segment(v1, v2, parallel_marks=2, seg_id="seg_right"),
                    make_segment(
                        v0,
                        o_l,
                        style="internal",
                        label=expr_seg,
                        label_halo=True,
                        seg_id="diag_a1",
                    ),
                    make_segment(
                        o_l,
                        v2,
                        style="internal",
                        label=format_sa_length_label(seg_len, decimal_places=0),
                        label_halo=True,
                        seg_id="diag_a2",
                    ),
                    make_segment(v1, o_l, style="internal", seg_id="diag_b1"),
                    make_segment(o_l, v3, style="internal", seg_id="diag_b2"),
                ]
                angles = []
                alt_text = f"Parallelogram {v0}{v1}{v2}{v3} with internal diagonals meeting at {o_l}, {v0}{o_l} = {expr_seg} and {o_l}{v2} = {seg_len} cm."

            else:  # parallelogram_opp_sides_sr
                m, c, side_len = int(params["m"]), int(params["c"]), int(params["side_len"])
                expr_side = f"{m}{var} {_fmt_const_num(c)} cm"
                points = {
                    v0: make_point(*p0, v0, show_dot=True),
                    v1: make_point(*p1, v1, show_dot=True),
                    v2: make_point(*p2, v2, show_dot=True),
                    v3: make_point(*p3, v3, show_dot=True),
                }
                segments = [
                    make_segment(
                        v0,
                        v1,
                        parallel_marks=1,
                        label=expr_side,
                        label_offset=_outward_seg_offset(p0, p1, cent, 18.0),
                        seg_id="seg_ab",
                    ),
                    make_segment(
                        v3,
                        v2,
                        parallel_marks=1,
                        label=format_sa_length_label(side_len, decimal_places=0),
                        label_offset=_outward_seg_offset(p3, p2, cent, 18.0),
                        seg_id="seg_dc",
                    ),
                    make_segment(v0, v3, parallel_marks=2, seg_id="seg_ad"),
                    make_segment(v1, v2, parallel_marks=2, seg_id="seg_bc"),
                ]
                angles = []
                alt_text = f"Parallelogram {v0}{v1}{v2}{v3} with opposite sides {v0}{v1} = {expr_side} and {v3}{v2} = {side_len} cm."

            polygons = [make_polygon([v0, v1, v2, v3], fill="rgba(99, 102, 241, 0.07)")]
            raw = build_diagram_spec(
                alt_text=alt_text, points=points, segments=segments, polygons=polygons, angles=angles
            )
            return transform_diagram_spec(raw, rotation_deg=rot_deg, flip_x=flip_x, flip_y=flip_y, margin=22.0)

        if task_id == "trapezium_coint_angles_sr":
            a = int(params["a"])
            h = 102.0
            dx_left = h / math.tan(deg_to_rad(float(a)))
            if a < 90:
                p0 = (88.0, 196.0)
                p1 = (88.0 + 186.0, 196.0)
                p3 = (p0[0] + dx_left, p0[1] - h)
                p2 = (p3[0] + 106.0, p0[1] - h)
            else:
                p0 = (146.0, 196.0)
                p1 = (146.0 + 162.0, 196.0)
                p3 = (p0[0] + dx_left, p0[1] - h)
                p2 = (p3[0] + 112.0, p0[1] - h)
            points = {
                v0: make_point(*p0, v0, show_dot=True),
                v1: make_point(*p1, v1, show_dot=True),
                v2: make_point(*p2, v2, show_dot=True),
                v3: make_point(*p3, v3, show_dot=True),
            }
            segments = [
                make_segment(v0, v1, parallel_marks=1, seg_id="seg_bot"),
                make_segment(v3, v2, parallel_marks=1, seg_id="seg_top"),
                make_segment(v0, v3, seg_id="seg_left"),
                make_segment(v1, v2, seg_id="seg_right"),
            ]
            polygons = [make_polygon([v0, v1, v2, v3], fill="rgba(99, 102, 241, 0.07)")]
            angles = [
                make_angle(v0, v1, v3, arc_count=0, radius=24.0, label=format_sa_angle_label(a, 0), angle_id="ang_given"),
                make_angle(v3, v0, v2, arc_count=0, radius=24.0, label=var, highlight=True, angle_id="ang_unknown"),
            ]
            raw = build_diagram_spec(
                alt_text=f"Trapezium {v0}{v1}{v2}{v3} with {v0}{v1} parallel to {v3}{v2}, angle {a}° at {v0}, and co-interior angle {var} at {v3}.",
                points=points,
                segments=segments,
                polygons=polygons,
                angles=angles,
            )
            return transform_diagram_spec(raw, rotation_deg=rot_deg, flip_x=flip_x, flip_y=flip_y, margin=22.0)

        if task_id == "rectangle_corner_angle_sr":
            a = int(params["a"])
            w = 166.0 if a < 45 else 112.0
            h = w * math.tan(deg_to_rad(float(a)))
            p0 = (105.0, 195.0)
            p1 = (105.0 + w, 195.0)
            p2 = (105.0 + w, 195.0 - h)
            p3 = (105.0, 195.0 - h)
            points = {
                v0: make_point(*p0, v0, show_dot=True),
                v1: make_point(*p1, v1, show_dot=True),
                v2: make_point(*p2, v2, show_dot=True),
                v3: make_point(*p3, v3, show_dot=True),
            }
            segments = [
                make_segment(v0, v1, parallel_marks=1, seg_id="seg_ab"),
                make_segment(v3, v2, parallel_marks=1, seg_id="seg_dc"),
                make_segment(v0, v3, parallel_marks=2, seg_id="seg_ad"),
                make_segment(v1, v2, parallel_marks=2, seg_id="seg_bc"),
                make_segment(v0, v2, style="internal", seg_id="diag_ac"),
            ]
            polygons = [make_polygon([v0, v1, v2, v3], fill="rgba(99, 102, 241, 0.07)")]
            angles = [
                make_angle(v1, v0, v2, kind="right", radius=14.0, angle_id="ang_right"),
                make_angle(v0, v1, v2, arc_count=0, radius=24.0, label=format_sa_angle_label(a, 0), angle_id="ang_given"),
                make_angle(v0, v2, v3, arc_count=0, radius=24.0, label=var, highlight=True, angle_id="ang_unknown"),
            ]
            raw = build_diagram_spec(
                alt_text=f"Rectangle {v0}{v1}{v2}{v3} with internal diagonal {v0}{v2} splitting corner {v0} into {a}° and {var}.",
                points=points,
                segments=segments,
                polygons=polygons,
                angles=angles,
            )
            return transform_diagram_spec(raw, rotation_deg=rot_deg, flip_x=flip_x, flip_y=flip_y, margin=22.0)

        if task_id == "rectangle_diags_equal_sr":
            o_l = params["o_l"]
            w, h = 176.0, 106.0
            p0 = (100.0, 188.0)
            p1 = (100.0 + w, 188.0)
            p2 = (100.0 + w, 188.0 - h)
            p3 = (100.0, 188.0 - h)
            o_pt = ((p0[0] + p2[0]) / 2.0, (p0[1] + p2[1]) / 2.0)
            points = {
                v0: make_point(*p0, v0, show_dot=True),
                v1: make_point(*p1, v1, show_dot=True),
                v2: make_point(*p2, v2, show_dot=True),
                v3: make_point(*p3, v3, show_dot=True),
                o_l: make_point(*o_pt, o_l, show_dot=True),
            }
            segments = [
                make_segment(v0, v1, parallel_marks=1, seg_id="seg_ab"),
                make_segment(v3, v2, parallel_marks=1, seg_id="seg_dc"),
                make_segment(v0, v3, parallel_marks=2, seg_id="seg_ad"),
                make_segment(v1, v2, parallel_marks=2, seg_id="seg_bc"),
                make_segment(v0, v2, style="internal", seg_id="diag_ac"),
                make_segment(v1, v3, style="internal", seg_id="diag_bd"),
            ]
            polygons = [make_polygon([v0, v1, v2, v3], fill="rgba(99, 102, 241, 0.07)")]
            angles = [
                make_angle(v1, v0, v2, kind="right", radius=14.0, angle_id="ang_right_1"),
                make_angle(v3, v0, v2, kind="right", radius=14.0, angle_id="ang_right_2"),
            ]
            raw = build_diagram_spec(
                alt_text=f"Rectangle {v0}{v1}{v2}{v3} with right angles and equal internal diagonals {v0}{v2} and {v1}{v3} crossing at {o_l}.",
                points=points,
                segments=segments,
                polygons=polygons,
                angles=angles,
            )
            return transform_diagram_spec(raw, rotation_deg=rot_deg, flip_x=flip_x, flip_y=flip_y, margin=22.0)

        if task_id == "square_diags_perp_sr":
            o_l = params["o_l"]
            side = 148.0
            p0 = (136.0, 204.0)
            p1 = (136.0 + side, 204.0)
            p2 = (136.0 + side, 204.0 - side)
            p3 = (136.0, 204.0 - side)
            o_pt = ((p0[0] + p2[0]) / 2.0, (p0[1] + p2[1]) / 2.0)
            points = {
                v0: make_point(*p0, v0, show_dot=True),
                v1: make_point(*p1, v1, show_dot=True),
                v2: make_point(*p2, v2, show_dot=True),
                v3: make_point(*p3, v3, show_dot=True),
                o_l: make_point(*o_pt, o_l, show_dot=True),
            }
            segments = [
                make_segment(v0, v1, tick_marks=1, seg_id="seg_s1"),
                make_segment(v1, v2, tick_marks=1, seg_id="seg_s2"),
                make_segment(v2, v3, tick_marks=1, seg_id="seg_s3"),
                make_segment(v3, v0, tick_marks=1, seg_id="seg_s4"),
                make_segment(v0, o_l, style="internal", seg_id="diag_1"),
                make_segment(o_l, v2, style="internal", seg_id="diag_2"),
                make_segment(v1, o_l, style="internal", seg_id="diag_3"),
                make_segment(o_l, v3, style="internal", seg_id="diag_4"),
            ]
            polygons = [make_polygon([v0, v1, v2, v3], fill="rgba(99, 102, 241, 0.07)")]
            # Corner right angle identifies square; central angle marked with SA CAPS subLabel '1' (no 90° spoiler).
            angles = [
                make_angle(v3, v0, v2, kind="right", radius=13.0, angle_id="ang_corner_right"),
                make_angle(o_l, v0, v1, arc_count=0, radius=24.0, sub_label="1", highlight=True, angle_id="ang_center"),
            ]
            raw = build_diagram_spec(
                alt_text=f"Square {v0}{v1}{v2}{v3} with four equal sides and internal diagonals meeting at {o_l}, with angle {v0}{o_l}{v1} marked as {o_l}1.",
                points=points,
                segments=segments,
                polygons=polygons,
                angles=angles,
            )
            return transform_diagram_spec(raw, rotation_deg=rot_deg, flip_x=flip_x, flip_y=flip_y, margin=22.0)

        if task_id == "rhombus_diags_perp_sr":
            o_l = params["o_l"]
            side = 148.0
            acute = 66.0
            p0 = (100.0, 200.0)
            p1 = point_on_ray(p0, 0.0, side)
            p3 = point_on_ray(p0, -acute, side)
            p2 = parallel_through(p3, p0, p1, side)
            o_pt = intersect_lines(p0, p2, p1, p3)
            assert o_pt is not None
            points = {
                v0: make_point(*p0, v0, show_dot=True),
                v1: make_point(*p1, v1, show_dot=True),
                v2: make_point(*p2, v2, show_dot=True),
                v3: make_point(*p3, v3, show_dot=True),
                o_l: make_point(*o_pt, o_l, show_dot=True),
            }
            # Stage 0.6: 4 equal-side ticks with NO redundant parallel chevrons on rhombuses
            segments = [
                make_segment(v0, v1, tick_marks=1, seg_id="seg_s1"),
                make_segment(v1, v2, tick_marks=1, seg_id="seg_s2"),
                make_segment(v2, v3, tick_marks=1, seg_id="seg_s3"),
                make_segment(v3, v0, tick_marks=1, seg_id="seg_s4"),
                make_segment(v0, o_l, style="internal", seg_id="diag_1"),
                make_segment(o_l, v2, style="internal", seg_id="diag_2"),
                make_segment(v1, o_l, style="internal", seg_id="diag_3"),
                make_segment(o_l, v3, style="internal", seg_id="diag_4"),
            ]
            polygons = [make_polygon([v0, v1, v2, v3], fill="rgba(99, 102, 241, 0.07)")]
            angles = [
                make_angle(o_l, v0, v1, arc_count=0, radius=24.0, sub_label="1", highlight=True, angle_id="ang_center"),
            ]
            raw = build_diagram_spec(
                alt_text=f"Rhombus {v0}{v1}{v2}{v3} with four equal sides and internal diagonals meeting at {o_l}, with angle {v0}{o_l}{v1} marked as {o_l}1.",
                points=points,
                segments=segments,
                polygons=polygons,
                angles=angles,
            )
            return transform_diagram_spec(raw, rotation_deg=rot_deg, flip_x=flip_x, flip_y=flip_y, margin=22.0)

        if task_id == "rhombus_diags_bisect_angles_sr":
            half_ang = int(params["half_ang"])
            m, c = int(params["m"]), int(params["c"])
            full_v0 = float(2 * half_ang)
            side = 136.0
            p0 = (100.0, 190.0)
            p1 = point_on_ray(p0, 0.0, side)
            p3 = point_on_ray(p0, -full_v0, side)
            p2 = parallel_through(p3, p0, p1, side)
            expr_ang = f"{m}{var} {_fmt_const_plain_deg(c)}"
            points = {
                v0: make_point(*p0, v0, show_dot=True),
                v1: make_point(*p1, v1, show_dot=True),
                v2: make_point(*p2, v2, show_dot=True),
                v3: make_point(*p3, v3, show_dot=True),
            }
            # Stage 0.6: 4 equal-side ticks, NO redundant chevrons, internal diagonal
            segments = [
                make_segment(v0, v1, tick_marks=1, seg_id="seg_s1"),
                make_segment(v1, v2, tick_marks=1, seg_id="seg_s2"),
                make_segment(v2, v3, tick_marks=1, seg_id="seg_s3"),
                make_segment(v3, v0, tick_marks=1, seg_id="seg_s4"),
                make_segment(v0, v2, style="internal", seg_id="diag_km"),
            ]
            polygons = [make_polygon([v0, v1, v2, v3], fill="rgba(99, 102, 241, 0.07)")]
            angles = [
                make_angle(v0, v3, v2, arc_count=0, radius=24.0, label=format_sa_angle_label(half_ang, 0), angle_id="ang_given"),
                make_angle(v0, v1, v2, arc_count=0, radius=24.0, label=expr_ang, highlight=True, angle_id="ang_unknown"),
            ]
            raw = build_diagram_spec(
                alt_text=f"Rhombus {v0}{v1}{v2}{v3} with four equal sides and internal diagonal {v0}{v2} bisecting angle {v0} into {half_ang}° and {expr_ang}.",
                points=points,
                segments=segments,
                polygons=polygons,
                angles=angles,
            )
            return transform_diagram_spec(raw, rotation_deg=rot_deg, flip_x=flip_x, flip_y=flip_y, margin=22.0)

        if task_id == "kite_opp_angles_equal_sr":
            b_ang, m, c = int(params["b_ang"]), int(params["m"]), int(params["c"])
            rem_ac = 360 - 2 * b_ang
            ang_a = min(76, max(54, rem_ac // 2 + 10))
            ang_c = rem_ac - ang_a
            a_pt, b_pt, c_pt, d_pt, _ = _build_kite_coords(float(ang_a), float(ang_c))
            expr_b = f"{m}{var} {_fmt_const_plain_deg(c)}"
            points = {
                v0: make_point(*a_pt, v0, show_dot=True),
                v1: make_point(*b_pt, v1, show_dot=True),
                v2: make_point(*c_pt, v2, show_dot=True),
                v3: make_point(*d_pt, v3, show_dot=True),
            }
            segments = [
                make_segment(v0, v1, tick_marks=1, seg_id="seg_short_1"),
                make_segment(v0, v3, tick_marks=1, seg_id="seg_short_2"),
                make_segment(v2, v1, tick_marks=2, seg_id="seg_long_1"),
                make_segment(v2, v3, tick_marks=2, seg_id="seg_long_2"),
            ]
            polygons = [make_polygon([v0, v1, v2, v3], fill="rgba(99, 102, 241, 0.07)")]
            angles = [
                make_angle(v3, v0, v2, arc_count=0, radius=22.0, label=format_sa_angle_label(b_ang, 0), angle_id="ang_given"),
                make_angle(v1, v0, v2, arc_count=0, radius=22.0, label=expr_b, highlight=True, angle_id="ang_unknown"),
            ]
            raw = build_diagram_spec(
                alt_text=f"Kite {v0}{v1}{v2}{v3} with equal adjacent pairs and opposite angles {b_ang}° at {v3} and {expr_b} at {v1}.",
                points=points,
                segments=segments,
                polygons=polygons,
                angles=angles,
            )
            return transform_diagram_spec(raw, rotation_deg=rot_deg, flip_x=flip_x, flip_y=flip_y, margin=22.0)

        if task_id == "kite_diag_perp_triangle_calc":
            o_l = params["o_l"]
            a = int(params["a"])
            beta = max(24, min(36, a - 8)) if a >= 34 else 24
            a_pt, b_pt, c_pt, d_pt, o_pt = _build_kite_coords(float(2 * a), float(2 * beta))
            points = {
                v0: make_point(*a_pt, v0, show_dot=True),
                v1: make_point(*b_pt, v1, show_dot=True),
                v2: make_point(*c_pt, v2, show_dot=True),
                v3: make_point(*d_pt, v3, show_dot=True),
                o_l: make_point(*o_pt, o_l, show_dot=True),
            }
            segments = [
                make_segment(v0, v1, tick_marks=1, seg_id="seg_short_1"),
                make_segment(v0, v3, tick_marks=1, seg_id="seg_short_2"),
                make_segment(v2, v1, tick_marks=2, seg_id="seg_long_1"),
                make_segment(v2, v3, tick_marks=2, seg_id="seg_long_2"),
                make_segment(v0, o_l, style="internal", seg_id="diag_main_1"),
                make_segment(o_l, v2, style="internal", seg_id="diag_main_2"),
                make_segment(v1, o_l, style="internal", seg_id="diag_cross_1"),
                make_segment(o_l, v3, style="internal", seg_id="diag_cross_2"),
            ]
            polygons = [make_polygon([v0, v1, v2, v3], fill="rgba(99, 102, 241, 0.07)")]
            # Stage 0.6: Half-angle arcs strictly between one outer side and the symmetry diagonal!
            angles = [
                make_angle(v0, v1, o_l, arc_count=0, radius=22.0, label=format_sa_angle_label(a, 0), angle_id="ang_half_given"),
                make_angle(v1, v0, o_l, arc_count=0, radius=22.0, label=var, highlight=True, angle_id="ang_unknown"),
            ]
            raw = build_diagram_spec(
                alt_text=f"Kite {v0}{v1}{v2}{v3} with internal diagonals meeting at {o_l}, half-angle {a}° at {v0}, and unknown {var} at {v1}.",
                points=points,
                segments=segments,
                polygons=polygons,
                angles=angles,
            )
            return transform_diagram_spec(raw, rotation_deg=rot_deg, flip_x=flip_x, flip_y=flip_y, margin=22.0)

        # kite_full_quad_angle_calc
        a, c = int(params["a"]), int(params["c"])
        a_pt, b_pt, c_pt, d_pt, _ = _build_kite_coords(float(a), float(c))
        points = {
            v0: make_point(*a_pt, v0, show_dot=True),
            v1: make_point(*b_pt, v1, show_dot=True),
            v2: make_point(*c_pt, v2, show_dot=True),
            v3: make_point(*d_pt, v3, show_dot=True),
        }
        segments = [
            make_segment(v0, v1, tick_marks=1, seg_id="seg_short_1"),
            make_segment(v0, v3, tick_marks=1, seg_id="seg_short_2"),
            make_segment(v2, v1, tick_marks=2, seg_id="seg_long_1"),
            make_segment(v2, v3, tick_marks=2, seg_id="seg_long_2"),
        ]
        polygons = [make_polygon([v0, v1, v2, v3], fill="rgba(99, 102, 241, 0.07)")]
        angles = [
            make_angle(v0, v1, v3, arc_count=0, radius=22.0, label=format_sa_angle_label(a, 0), angle_id="ang_a"),
            make_angle(v2, v1, v3, arc_count=0, radius=22.0, label=format_sa_angle_label(c, 0), angle_id="ang_c"),
            make_angle(v1, v0, v2, arc_count=0, radius=22.0, label=var, highlight=True, angle_id="ang_b"),
        ]
        raw = build_diagram_spec(
            alt_text=f"Kite {v0}{v1}{v2}{v3} with angles {a}° at {v0}, {c}° at {v2}, and unknown {var} at {v1}.",
            points=points,
            segments=segments,
            polygons=polygons,
            angles=angles,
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
    var = params["unknown_var"]
    v0, v1, v2, v3 = params["v0"], params["v1"], params["v2"], params["v3"]
    quad_name = f"{v0}{v1}{v2}{v3}"

    if task_id == "parallelogram_opp_angles_sr":
        a, m, c, rhs_val, x_val = (
            int(params["a"]),
            int(params["m"]),
            int(params["c"]),
            int(params["rhs_val"]),
            int(params["x_val"]),
        )
        reason = "opp. ∠s of ∥gram"
        c_disp = _fmt_const_deg(c)
        prompt = (
            f"In parallelogram ${quad_name}$, $\\angle {v0}$ is ${a}^\\circ$ and opposite angle "
            f"$\\angle {v2}$ is ${m}{var} {c_disp}$. Solve for ${var}$ and select the SA CAPS reason."
        )
        steps = [
            f"${m}{var} {c_disp} = {a}^\\circ \\quad (\\text{{opp. }}\\angle\\text{{s of }}\\parallel\\text{{gram}})$",
            f"${m}{var} = {rhs_val}^\\circ$",
            f"${var} = {x_val}^\\circ$",
        ]
        bank = _build_reason_bank(
            reason,
            ("opp. sides of ∥gram", "diags of ∥gram bisect", "∠s of rectangle = 90°", "one pair opp. ∠s of kite ="),
            rng,
        )
        sr_spec = StatementReasonSpec(
            mode="single_step_reason",
            reason_bank=bank,
            rows=[
                StatementReasonRowPrompt(
                    row_id="r1",
                    statement_prefix_latex=f"${var} =$",
                    statement_placeholder="Value in degrees (include °)",
                    unit_suffix="°",
                )
            ],
        )
        supp_trap = (180 - a - c) // m if (180 - a - c) % m == 0 else x_val + 12
        if supp_trap == x_val:
            supp_trap = x_val + 12
        mc_options, correct_opt = build_mc_options(
            f"{x_val}^\\circ",
            [f"{supp_trap}^\\circ", f"{rhs_val}^\\circ", f"{a}^\\circ", f"{x_val + 6}^\\circ"],
            rng,
            wrap_math=True,
        )
        misconceptions = {
            f"{supp_trap}° | {reason}": "Opposite angles of a parallelogram are equal, not supplementary.",
            f"{rhs_val}° | {reason}": f"Remember to divide both sides of ${m}{var} = {rhs_val}^\\circ$ by ${m}$.",
        }
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex=f"Step 1: Equate the opposite angles: ${m}{var} {c_disp} = {a}^\\circ$, then isolate ${m}{var}$.",
                expected_sub_answer_exprs=[f"{m}{var} = {rhs_val}"],
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex=f"Step 2: Divide ${rhs_val}$ by ${m}$ and choose $\\text{{opp. }}\\angle\\text{{s of }}\\parallel\\text{{gram}}$.",
                expected_sub_answer_exprs=[f"{x_val}° | {reason}"],
            ),
        ]
        extra_params = {
            "require_degree_symbol": True,
            "answer_unit": "°",
        }
        accepted_setups = [
            {"equation": f"{m}{var} {_fmt_const_num(c)} = {a}", "reasons": [reason]},
            {"equation": f"{a} = {m}{var} {_fmt_const_num(c)}", "reasons": [reason]},
        ]
        accepted_reasons = [reason]
        retry_spec = _make_retry_spec(
            step1_label="Opposite Angles Equation & Reason",
            step1_eq=f"{m}{var} {_fmt_const_num(c)} = {a}",
            step1_reason=reason,
            step2_label="Isolate Variable Term",
            step2_eq=f"{m}{var} = {rhs_val}",
            final_var=var,
            final_val=x_val,
            unit_suffix="°",
        )
        return {
            "prompt": prompt,
            "target_list": [f"{x_val}° | {reason}"],
            "steps": steps,
            "diagram": diagram,
            "sr_spec": sr_spec,
            "mc_options": mc_options,
            "correct_opt": correct_opt,
            "misconceptions": misconceptions,
            "socratic": socratic,
            "extra_params": extra_params,
            "retry_spec": retry_spec,
            "accepted_setups": accepted_setups,
            "accepted_reasons": accepted_reasons,
        }

    if task_id == "parallelogram_diags_bisect_sr":
        o_l = params["o_l"]
        m, c, seg_len, rhs_val, x_val = (
            int(params["m"]),
            int(params["c"]),
            int(params["seg_len"]),
            int(params["rhs_val"]),
            int(params["x_val"]),
        )
        reason = "diags of ∥gram bisect"
        c_disp = _fmt_const_num(c)
        prompt = (
            f"In parallelogram ${quad_name}$, diagonals meet at ${o_l}$ with ${v0}{o_l}$ of "
            f"${m}{var} {c_disp}\\text{{ cm}}$ and ${o_l}{v2}$ of ${seg_len}\\text{{ cm}}$. "
            f"Solve for ${var}$ with reason."
        )
        steps = [
            f"${m}{var} {c_disp} = {seg_len} \\quad (\\text{{diags of }}\\parallel\\text{{gram bisect}})$",
            f"${m}{var} = {rhs_val}$",
            f"${var} = {x_val}$",
        ]
        bank = _build_reason_bank(
            reason,
            ("opp. sides of ∥gram", "opp. ∠s of ∥gram", "diags of rectangle =", "diags of rhombus bisect at 90°"),
            rng,
        )
        sr_spec = StatementReasonSpec(
            mode="single_step_reason",
            reason_bank=bank,
            rows=[
                StatementReasonRowPrompt(
                    row_id="r1",
                    statement_prefix_latex=f"${var} =$",
                    statement_placeholder="Value of unknown",
                    unit_suffix=None,
                )
            ],
        )
        sign_trap = abs(seg_len + c) // m if abs(seg_len + c) % m == 0 else x_val + 4
        if sign_trap == x_val:
            sign_trap = x_val + 4
        mc_options, correct_opt = build_mc_options(
            str(x_val),
            [str(sign_trap), str(rhs_val), str(x_val + 2), str(max(1, x_val - 2))],
            rng,
            wrap_math=True,
        )
        misconceptions = {
            f"{sign_trap} | {reason}": "Apply the inverse operation when moving the constant across the equals sign.",
            f"{rhs_val} | {reason}": f"Divide both sides of ${m}{var} = {rhs_val}$ by ${m}$.",
        }
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex=f"Step 1: Since diagonals bisect each other, ${m}{var} {c_disp} = {seg_len}$. Isolate ${m}{var}$.",
                expected_sub_answer_exprs=[f"{m}{var} = {rhs_val}"],
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex=f"Step 2: Divide ${rhs_val}$ by ${m}$ and choose $\\text{{diags of }}\\parallel\\text{{gram bisect}}$.",
                expected_sub_answer_exprs=[f"{x_val} | {reason}"],
            ),
        ]
        extra_params = {
            "require_degree_symbol": False,
            "answer_unit": "cm",
        }
        accepted_setups = [
            {"equation": f"{m}{var} {c_disp} = {seg_len}", "reasons": [reason]},
            {"equation": f"{seg_len} = {m}{var} {c_disp}", "reasons": [reason]},
        ]
        accepted_reasons = [reason]
        retry_spec = _make_retry_spec(
            step1_label="Bisected Diagonals Equation & Reason",
            step1_eq=f"{m}{var} {c_disp} = {seg_len}",
            step1_reason=reason,
            step2_label="Isolate Variable Term",
            step2_eq=f"{m}{var} = {rhs_val}",
            final_var=var,
            final_val=x_val,
            unit_suffix=None,
        )
        return {
            "prompt": prompt,
            "target_list": [f"{x_val} | {reason}"],
            "steps": steps,
            "diagram": diagram,
            "sr_spec": sr_spec,
            "mc_options": mc_options,
            "correct_opt": correct_opt,
            "misconceptions": misconceptions,
            "socratic": socratic,
            "extra_params": extra_params,
            "retry_spec": retry_spec,
            "accepted_setups": accepted_setups,
            "accepted_reasons": accepted_reasons,
        }

    if task_id == "parallelogram_opp_sides_sr":
        m, c, side_len, rhs_val, x_val = (
            int(params["m"]),
            int(params["c"]),
            int(params["side_len"]),
            int(params["rhs_val"]),
            int(params["x_val"]),
        )
        reason = "opp. sides of ∥gram"
        c_disp = _fmt_const_num(c)
        prompt = (
            f"In parallelogram ${quad_name}$, side ${v0}{v1}$ is ${m}{var} {c_disp}\\text{{ cm}}$ "
            f"and opposite side ${v3}{v2}$ is ${side_len}\\text{{ cm}}$. Solve for ${var}$ with reason."
        )
        steps = [
            f"${m}{var} {c_disp} = {side_len} \\quad (\\text{{opp. sides of }}\\parallel\\text{{gram}})$",
            f"${m}{var} = {rhs_val}$",
            f"${var} = {x_val}$",
        ]
        bank = _build_reason_bank(
            reason,
            ("opp. ∠s of ∥gram", "diags of ∥gram bisect", "diags of rectangle =", "one pair opp. ∠s of kite ="),
            rng,
        )
        sr_spec = StatementReasonSpec(
            mode="single_step_reason",
            reason_bank=bank,
            rows=[
                StatementReasonRowPrompt(
                    row_id="r1",
                    statement_prefix_latex=f"${var} =$",
                    statement_placeholder="Value of unknown",
                    unit_suffix=None,
                )
            ],
        )
        sign_trap = abs(side_len + c) // m if abs(side_len + c) % m == 0 else x_val + 3
        if sign_trap == x_val:
            sign_trap = x_val + 3
        mc_options, correct_opt = build_mc_options(
            str(x_val),
            [str(sign_trap), str(rhs_val), str(x_val + 2), str(max(1, x_val - 2))],
            rng,
            wrap_math=True,
        )
        misconceptions = {
            f"{sign_trap} | {reason}": "Check your sign when balancing the constant term to the RHS.",
            f"{rhs_val} | {reason}": f"Divide both sides of ${m}{var} = {rhs_val}$ by ${m}$.",
        }
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex=f"Step 1: Opposite sides of a parallelogram are equal: ${m}{var} {c_disp} = {side_len}$.",
                expected_sub_answer_exprs=[f"{m}{var} = {rhs_val}"],
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex=f"Step 2: Divide ${rhs_val}$ by ${m}$ and choose $\\text{{opp. sides of }}\\parallel\\text{{gram}}$.",
                expected_sub_answer_exprs=[f"{x_val} | {reason}"],
            ),
        ]
        extra_params = {
            "require_degree_symbol": False,
            "answer_unit": "cm",
        }
        accepted_setups = [
            {"equation": f"{m}{var} {c_disp} = {side_len}", "reasons": [reason]},
            {"equation": f"{side_len} = {m}{var} {c_disp}", "reasons": [reason]},
        ]
        accepted_reasons = [reason]
        retry_spec = _make_retry_spec(
            step1_label="Opposite Sides Equation & Reason",
            step1_eq=f"{m}{var} {c_disp} = {side_len}",
            step1_reason=reason,
            step2_label="Isolate Variable Term",
            step2_eq=f"{m}{var} = {rhs_val}",
            final_var=var,
            final_val=x_val,
            unit_suffix=None,
        )
        return {
            "prompt": prompt,
            "target_list": [f"{x_val} | {reason}"],
            "steps": steps,
            "diagram": diagram,
            "sr_spec": sr_spec,
            "mc_options": mc_options,
            "correct_opt": correct_opt,
            "misconceptions": misconceptions,
            "socratic": socratic,
            "extra_params": extra_params,
            "retry_spec": retry_spec,
            "accepted_setups": accepted_setups,
            "accepted_reasons": accepted_reasons,
        }

    if task_id == "trapezium_coint_angles_sr":
        a, x_val = int(params["a"]), int(params["x_val"])
        reason = f"co-int. ∠s; {v0}{v1} // {v3}{v2}"
        alt_reason = f"co-int. ∠s; {v3}{v2} // {v0}{v1}"
        prompt = (
            f"In trapezium ${quad_name}$, ${v0}{v1} \\parallel {v3}{v2}$ and $\\angle {v0}$ is ${a}^\\circ$. "
            f"Calculate co-interior angle ${var} = \\angle {v3}$ and select the SA CAPS reason."
        )
        steps = [
            f"${var} + {a}^\\circ = 180^\\circ \\quad (\\text{{co-int. }}\\angle\\text{{s; }}{v0}{v1} \\parallel {v3}{v2})$",
            f"${var} = 180^\\circ - {a}^\\circ$",
            f"${var} = {x_val}^\\circ$",
        ]
        bank = _build_reason_bank(
            reason,
            (
                f"corr. ∠s; {v0}{v1} // {v3}{v2}",
                f"alt. ∠s; {v0}{v1} // {v3}{v2}",
                "opp. ∠s of ∥gram",
                "sum of int. ∠s of quad = 360°",
            ),
            rng,
        )
        sr_spec = StatementReasonSpec(
            mode="single_step_reason",
            reason_bank=bank,
            rows=[
                StatementReasonRowPrompt(
                    row_id="r1",
                    statement_prefix_latex=f"${var} =$",
                    statement_placeholder="Angle in degrees (include °)",
                    unit_suffix="°",
                )
            ],
        )
        mc_options, correct_opt = build_mc_options(
            f"{x_val}^\\circ",
            [f"{a}^\\circ", f"{abs(90 - a)}^\\circ", f"{x_val + 10}^\\circ", f"{max(20, x_val - 12)}^\\circ"],
            rng,
            wrap_math=True,
        )
        misconceptions = {
            f"{a}° | {reason}": "Co-interior angles between parallel sides of a trapezium are supplementary (sum to $180^\\circ$), not equal.",
            f"{abs(90 - a)}° | {reason}": "Co-interior angles add up to $180^\\circ$, not $90^\\circ$.",
        }
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex=f"Step 1: Since ${v0}{v1} \\parallel {v3}{v2}$, co-interior angles add up to $180^\\circ$: ${var} + {a} = 180$.",
                expected_sub_answer_exprs=[f"{var} + {a} = 180"],
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex=f"Step 2: Subtract ${a}^\\circ$ from $180^\\circ$ and select $\\text{{co-int. }}\\angle\\text{{s; }}{v0}{v1} \\parallel {v3}{v2}$.",
                expected_sub_answer_exprs=[f"{x_val}° | {reason}"],
            ),
        ]
        extra_params = {
            "require_degree_symbol": True,
            "answer_unit": "°",
        }
        accepted_setups = [
            {"equation": f"{var} + {a} = 180", "reasons": [reason, alt_reason]},
            {"equation": f"{a} + {var} = 180", "reasons": [reason, alt_reason]},
            {"equation": f"{var} = 180 - {a}", "reasons": [reason, alt_reason]},
        ]
        accepted_reasons = [reason, alt_reason]
        retry_spec = _make_retry_spec(
            step1_label="Co-Interior Angles Equation & Reason",
            step1_eq=f"{var} + {a} = 180",
            step1_reason=reason,
            step2_label="Subtract From 180°",
            step2_eq=f"{var} = 180 - {a}",
            final_var=var,
            final_val=x_val,
            unit_suffix="°",
        )
        return {
            "prompt": prompt,
            "target_list": [f"{x_val}° | {reason}"],
            "steps": steps,
            "diagram": diagram,
            "sr_spec": sr_spec,
            "mc_options": mc_options,
            "correct_opt": correct_opt,
            "misconceptions": misconceptions,
            "socratic": socratic,
            "extra_params": extra_params,
            "retry_spec": retry_spec,
            "accepted_setups": accepted_setups,
            "accepted_reasons": accepted_reasons,
        }

    if task_id == "rectangle_corner_angle_sr":
        a, x_val = int(params["a"]), int(params["x_val"])
        reason = "∠s of rectangle = 90°"
        prompt = (
            f"In rectangle ${quad_name}$, diagonal ${v0}{v2}$ splits $\\angle {v1}{v0}{v3}$ into "
            f"$\\angle {v1}{v0}{v2}$ of ${a}^\\circ$ and $\\angle {v2}{v0}{v3}$ of ${var}$. "
            f"Find ${var}$ with reason."
        )
        steps = [
            f"${var} + {a}^\\circ = 90^\\circ \\quad (\\angle\\text{{s of rectangle}} = 90^\\circ)$",
            f"${var} = 90^\\circ - {a}^\\circ$",
            f"${var} = {x_val}^\\circ$",
        ]
        bank = _build_reason_bank(
            reason,
            ("diags of rectangle =", "diags of square = and ⊥", "diags of rhombus bisect ∠s", "opp. ∠s of ∥gram"),
            rng,
        )
        sr_spec = StatementReasonSpec(
            mode="single_step_reason",
            reason_bank=bank,
            rows=[
                StatementReasonRowPrompt(
                    row_id="r1",
                    statement_prefix_latex=f"${var} =$",
                    statement_placeholder="Angle in degrees (include °)",
                    unit_suffix="°",
                )
            ],
        )
        mc_options, correct_opt = build_mc_options(
            f"{x_val}^\\circ",
            [f"{180 - a}^\\circ", f"{a}^\\circ", f"{90 + a}^\\circ", f"{x_val + 8}^\\circ"],
            rng,
            wrap_math=True,
        )
        misconceptions = {
            f"{180 - a}° | {reason}": "Each corner of a rectangle measures $90^\\circ$, not $180^\\circ$.",
            f"{a}° | {reason}": "Diagonals of a rectangle do not bisect the corner angle unless it is a square; subtract from $90^\\circ$.",
        }
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex=f"Step 1: Every interior corner of a rectangle is $90^\\circ$, so ${var} + {a} = 90$.",
                expected_sub_answer_exprs=[f"{var} + {a} = 90"],
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex=f"Step 2: Subtract ${a}^\\circ$ from $90^\\circ$ and select $\\angle\\text{{s of rectangle}} = 90^\\circ$.",
                expected_sub_answer_exprs=[f"{x_val}° | {reason}"],
            ),
        ]
        extra_params = {
            "require_degree_symbol": True,
            "answer_unit": "°",
        }
        accepted_setups = [
            {"equation": f"{var} + {a} = 90", "reasons": [reason, "adj. compl. ∠s"]},
            {"equation": f"{a} + {var} = 90", "reasons": [reason, "adj. compl. ∠s"]},
            {"equation": f"{var} = 90 - {a}", "reasons": [reason, "adj. compl. ∠s"]},
        ]
        accepted_reasons = [reason, "adj. compl. ∠s"]
        retry_spec = _make_retry_spec(
            step1_label="Rectangle Corner Equation & Reason",
            step1_eq=f"{var} + {a} = 90",
            step1_reason=reason,
            step2_label="Subtract From 90°",
            step2_eq=f"{var} = 90 - {a}",
            final_var=var,
            final_val=x_val,
            unit_suffix="°",
        )
        return {
            "prompt": prompt,
            "target_list": [f"{x_val}° | {reason}"],
            "steps": steps,
            "diagram": diagram,
            "sr_spec": sr_spec,
            "mc_options": mc_options,
            "correct_opt": correct_opt,
            "misconceptions": misconceptions,
            "socratic": socratic,
            "extra_params": extra_params,
            "retry_spec": retry_spec,
            "accepted_setups": accepted_setups,
            "accepted_reasons": accepted_reasons,
        }

    if task_id == "rectangle_diags_equal_sr":
        m, c, diag_len, rhs_val, x_val = (
            int(params["m"]),
            int(params["c"]),
            int(params["diag_len"]),
            int(params["rhs_val"]),
            int(params["x_val"]),
        )
        reason = "diags of rectangle ="
        c_disp = _fmt_const_num(c)
        prompt = (
            f"In rectangle ${quad_name}$, diagonal ${v0}{v2}$ is ${m}{var} {c_disp}\\text{{ cm}}$ "
            f"and diagonal ${v1}{v3}$ is ${diag_len}\\text{{ cm}}$. Solve for ${var}$ with reason."
        )
        steps = [
            f"${m}{var} {c_disp} = {diag_len} \\quad (\\text{{diags of rectangle}} =)$",
            f"${m}{var} = {rhs_val}$",
            f"${var} = {x_val}$",
        ]
        bank = _build_reason_bank(
            reason,
            ("∠s of rectangle = 90°", "diags of ∥gram bisect", "diags of square = and ⊥", "opp. sides of ∥gram"),
            rng,
        )
        sr_spec = StatementReasonSpec(
            mode="single_step_reason",
            reason_bank=bank,
            rows=[
                StatementReasonRowPrompt(
                    row_id="r1",
                    statement_prefix_latex=f"${var} =$",
                    statement_placeholder="Value of unknown",
                    unit_suffix=None,
                )
            ],
        )
        sign_trap = abs(diag_len + c) // m if abs(diag_len + c) % m == 0 else x_val + 3
        if sign_trap == x_val:
            sign_trap = x_val + 3
        mc_options, correct_opt = build_mc_options(
            str(x_val),
            [str(sign_trap), str(rhs_val), str(x_val + 2), str(max(1, x_val - 2))],
            rng,
            wrap_math=True,
        )
        misconceptions = {
            f"{sign_trap} | {reason}": "Use the inverse operation when moving the constant term across the equals sign.",
            f"{rhs_val} | {reason}": f"Divide both sides of ${m}{var} = {rhs_val}$ by ${m}$.",
        }
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex=f"Step 1: Diagonals of a rectangle are equal: ${m}{var} {c_disp} = {diag_len}$.",
                expected_sub_answer_exprs=[f"{m}{var} = {rhs_val}"],
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex=f"Step 2: Divide ${rhs_val}$ by ${m}$ and choose $\\text{{diags of rectangle}} =$.",
                expected_sub_answer_exprs=[f"{x_val} | {reason}"],
            ),
        ]
        extra_params = {
            "require_degree_symbol": False,
            "answer_unit": "cm",
        }
        accepted_setups = [
            {"equation": f"{m}{var} {c_disp} = {diag_len}", "reasons": [reason]},
            {"equation": f"{diag_len} = {m}{var} {c_disp}", "reasons": [reason]},
        ]
        accepted_reasons = [reason]
        retry_spec = _make_retry_spec(
            step1_label="Equal Diagonals Equation & Reason",
            step1_eq=f"{m}{var} {c_disp} = {diag_len}",
            step1_reason=reason,
            step2_label="Isolate Variable Term",
            step2_eq=f"{m}{var} = {rhs_val}",
            final_var=var,
            final_val=x_val,
            unit_suffix=None,
        )
        return {
            "prompt": prompt,
            "target_list": [f"{x_val} | {reason}"],
            "steps": steps,
            "diagram": diagram,
            "sr_spec": sr_spec,
            "mc_options": mc_options,
            "correct_opt": correct_opt,
            "misconceptions": misconceptions,
            "socratic": socratic,
            "extra_params": extra_params,
            "retry_spec": retry_spec,
            "accepted_setups": accepted_setups,
            "accepted_reasons": accepted_reasons,
        }

    if task_id in ("square_diags_perp_sr", "rhombus_diags_perp_sr"):
        o_l = params["o_l"]
        m, c, rhs_val, x_val = int(params["m"]), int(params["c"]), int(params["rhs_val"]), int(params["x_val"])
        c_disp = _fmt_const_deg(c)
        if task_id == "square_diags_perp_sr":
            reason = "diags of square = and ⊥"
            shape_desc = f"square ${quad_name}$"
            r_tex = r"\text{diags of square} = \text{and } \perp"
            distractors = ("diags of rectangle =", "diags of rhombus bisect at 90°", "diags of kite ⊥", "∠s of rectangle = 90°")
        else:
            reason = "diags of rhombus bisect at 90°"
            shape_desc = f"rhombus ${quad_name}$ (four equal sides)"
            r_tex = r"\text{diags of rhombus bisect at }90^\circ"
            distractors = ("diags of rhombus bisect ∠s", "diags of ∥gram bisect", "diags of square = and ⊥", "diags of kite ⊥")

        prompt = (
            f"In {shape_desc}, diagonals meet at ${o_l}$ with $\\angle {v0}{o_l}{v1}$ ($\\hat{{{o_l}}}_1$) of "
            f"${m}{var} {c_disp}$. Solve for ${var}$ and select the SA CAPS reason."
        )
        steps = [
            f"${m}{var} {c_disp} = 90^\\circ \\quad ({r_tex})$",
            f"${m}{var} = {rhs_val}^\\circ$",
            f"${var} = {x_val}^\\circ$",
        ]
        bank = _build_reason_bank(reason, distractors, rng)
        sr_spec = StatementReasonSpec(
            mode="single_step_reason",
            reason_bank=bank,
            rows=[
                StatementReasonRowPrompt(
                    row_id="r1",
                    statement_prefix_latex=f"${var} =$",
                    statement_placeholder="Value in degrees (include °)",
                    unit_suffix="°",
                )
            ],
        )
        trap_180 = (180 - c) // m if (180 - c) % m == 0 else x_val + 15
        if trap_180 == x_val:
            trap_180 = x_val + 15
        mc_options, correct_opt = build_mc_options(
            f"{x_val}^\\circ",
            [f"{trap_180}^\\circ", f"{rhs_val}^\\circ", f"{x_val + 5}^\\circ", f"{x_val - 4}^\\circ"],
            rng,
            wrap_math=True,
        )
        misconceptions = {
            f"{trap_180}° | {reason}": "The diagonals intersect perpendicularly at $90^\\circ$, not $180^\\circ$.",
            f"{rhs_val}° | {reason}": f"Remember to divide both sides of ${m}{var} = {rhs_val}^\\circ$ by ${m}$.",
        }
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex=f"Step 1: Diagonals meet at $90^\\circ$, so ${m}{var} {c_disp} = 90^\\circ$. Isolate ${m}{var}$.",
                expected_sub_answer_exprs=[f"{m}{var} = {rhs_val}"],
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex=f"Step 2: Divide ${rhs_val}$ by ${m}$ and choose the matching diagonal-perpendicularity CAPS reason.",
                expected_sub_answer_exprs=[f"{x_val}° | {reason}"],
            ),
        ]
        extra_params = {
            "require_degree_symbol": True,
            "answer_unit": "°",
        }
        accepted_setups = [
            {"equation": f"{m}{var} {_fmt_const_num(c)} = 90", "reasons": [reason]},
            {"equation": f"90 = {m}{var} {_fmt_const_num(c)}", "reasons": [reason]},
        ]
        accepted_reasons = [reason]
        retry_spec = _make_retry_spec(
            step1_label="Perpendicular Diagonals Equation & Reason",
            step1_eq=f"{m}{var} {_fmt_const_num(c)} = 90",
            step1_reason=reason,
            step2_label="Isolate Variable Term",
            step2_eq=f"{m}{var} = {rhs_val}",
            final_var=var,
            final_val=x_val,
            unit_suffix="°",
        )
        return {
            "prompt": prompt,
            "target_list": [f"{x_val}° | {reason}"],
            "steps": steps,
            "diagram": diagram,
            "sr_spec": sr_spec,
            "mc_options": mc_options,
            "correct_opt": correct_opt,
            "misconceptions": misconceptions,
            "socratic": socratic,
            "extra_params": extra_params,
            "retry_spec": retry_spec,
            "accepted_setups": accepted_setups,
            "accepted_reasons": accepted_reasons,
        }

    if task_id == "rhombus_diags_bisect_angles_sr":
        half_ang, m, c, rhs_val, x_val = (
            int(params["half_ang"]),
            int(params["m"]),
            int(params["c"]),
            int(params["rhs_val"]),
            int(params["x_val"]),
        )
        reason = "diags of rhombus bisect ∠s"
        c_disp = _fmt_const_deg(c)
        prompt = (
            f"In rhombus ${quad_name}$ (four equal sides), diagonal ${v0}{v2}$ gives "
            f"$\\angle {v3}{v0}{v2}$ of ${half_ang}^\\circ$ and $\\angle {v1}{v0}{v2}$ of "
            f"${m}{var} {c_disp}$. Solve for ${var}$ with reason."
        )
        steps = [
            f"${m}{var} {c_disp} = {half_ang}^\\circ \\ (\\text{{diags of rhombus bisect }}\\angle\\text{{s}})$",
            f"${m}{var} = {rhs_val}^\\circ$",
            f"${var} = {x_val}^\\circ$",
        ]
        bank = _build_reason_bank(
            reason,
            ("diags of rhombus bisect at 90°", "opp. ∠s of ∥gram", "diags of ∥gram bisect", "∠s of rectangle = 90°"),
            rng,
        )
        sr_spec = StatementReasonSpec(
            mode="single_step_reason",
            reason_bank=bank,
            rows=[
                StatementReasonRowPrompt(
                    row_id="r1",
                    statement_prefix_latex=f"${var} =$",
                    statement_placeholder="Value in degrees (include °)",
                    unit_suffix="°",
                )
            ],
        )
        sign_trap = abs(half_ang + c) // m if abs(half_ang + c) % m == 0 else x_val + 6
        if sign_trap == x_val:
            sign_trap = x_val + 6
        mc_options, correct_opt = build_mc_options(
            f"{x_val}^\\circ",
            [f"{sign_trap}^\\circ", f"{rhs_val}^\\circ", f"{half_ang}^\\circ", f"{x_val + 4}^\\circ"],
            rng,
            wrap_math=True,
        )
        misconceptions = {
            f"{sign_trap}° | {reason}": "Check your sign when balancing the constant term across the equals sign.",
            f"{rhs_val}° | {reason}": f"Divide both sides of ${m}{var} = {rhs_val}^\\circ$ by ${m}$.",
        }
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex=f"Step 1: Diagonal ${v0}{v2}$ bisects $\\angle {v0}$, so ${m}{var} {c_disp} = {half_ang}^\\circ$.",
                expected_sub_answer_exprs=[f"{m}{var} = {rhs_val}"],
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex=f"Step 2: Divide ${rhs_val}$ by ${m}$ and choose $\\text{{diags of rhombus bisect }}\\angle\\text{{s}}$.",
                expected_sub_answer_exprs=[f"{x_val}° | {reason}"],
            ),
        ]
        extra_params = {
            "require_degree_symbol": True,
            "answer_unit": "°",
        }
        accepted_setups = [
            {"equation": f"{m}{var} {_fmt_const_num(c)} = {half_ang}", "reasons": [reason]},
            {"equation": f"{half_ang} = {m}{var} {_fmt_const_num(c)}", "reasons": [reason]},
        ]
        accepted_reasons = [reason]
        retry_spec = _make_retry_spec(
            step1_label="Bisected Vertex Angles Equation & Reason",
            step1_eq=f"{m}{var} {_fmt_const_num(c)} = {half_ang}",
            step1_reason=reason,
            step2_label="Isolate Variable Term",
            step2_eq=f"{m}{var} = {rhs_val}",
            final_var=var,
            final_val=x_val,
            unit_suffix="°",
        )
        return {
            "prompt": prompt,
            "target_list": [f"{x_val}° | {reason}"],
            "steps": steps,
            "diagram": diagram,
            "sr_spec": sr_spec,
            "mc_options": mc_options,
            "correct_opt": correct_opt,
            "misconceptions": misconceptions,
            "socratic": socratic,
            "extra_params": extra_params,
            "retry_spec": retry_spec,
            "accepted_setups": accepted_setups,
            "accepted_reasons": accepted_reasons,
        }

    if task_id == "kite_opp_angles_equal_sr":
        b_ang, m, c, rhs_val, x_val = (
            int(params["b_ang"]),
            int(params["m"]),
            int(params["c"]),
            int(params["rhs_val"]),
            int(params["x_val"]),
        )
        reason = "one pair opp. ∠s of kite ="
        c_disp = _fmt_const_deg(c)
        prompt = (
            f"In kite ${quad_name}$ (${v0}{v1}$ equals ${v0}{v3}$, ${v2}{v1}$ equals ${v2}{v3}$), "
            f"$\\angle {v3}$ is ${b_ang}^\\circ$ and $\\angle {v1}$ is ${m}{var} {c_disp}$. "
            f"Solve for ${var}$ with reason."
        )
        steps = [
            f"${m}{var} {c_disp} = {b_ang}^\\circ \\ (\\text{{one pair opp. }}\\angle\\text{{s of kite}} =)$",
            f"${m}{var} = {rhs_val}^\\circ$",
            f"${var} = {x_val}^\\circ$",
        ]
        bank = _build_reason_bank(
            reason,
            ("diags of kite ⊥", "opp. ∠s of ∥gram", "diags of rhombus bisect ∠s", "sum of int. ∠s of quad = 360°"),
            rng,
        )
        sr_spec = StatementReasonSpec(
            mode="single_step_reason",
            reason_bank=bank,
            rows=[
                StatementReasonRowPrompt(
                    row_id="r1",
                    statement_prefix_latex=f"${var} =$",
                    statement_placeholder="Value in degrees (include °)",
                    unit_suffix="°",
                )
            ],
        )
        sign_trap = abs(b_ang + c) // m if abs(b_ang + c) % m == 0 else x_val + 8
        if sign_trap == x_val:
            sign_trap = x_val + 8
        mc_options, correct_opt = build_mc_options(
            f"{x_val}^\\circ",
            [f"{sign_trap}^\\circ", f"{rhs_val}^\\circ", f"{b_ang}^\\circ", f"{x_val + 4}^\\circ"],
            rng,
            wrap_math=True,
        )
        misconceptions = {
            f"{sign_trap}° | {reason}": "Check the sign when balancing the constant term across the equals sign.",
            f"{rhs_val}° | {reason}": f"Divide both sides of ${m}{var} = {rhs_val}^\\circ$ by ${m}$.",
        }
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex=f"Step 1: Angles $\\angle {v1}$ and $\\angle {v3}$ (between unequal sides) are equal: ${m}{var} {c_disp} = {b_ang}^\\circ$.",
                expected_sub_answer_exprs=[f"{m}{var} = {rhs_val}"],
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex=f"Step 2: Divide ${rhs_val}$ by ${m}$ and choose $\\text{{one pair opp. }}\\angle\\text{{s of kite}} =$.",
                expected_sub_answer_exprs=[f"{x_val}° | {reason}"],
            ),
        ]
        extra_params = {
            "require_degree_symbol": True,
            "answer_unit": "°",
        }
        accepted_setups = [
            {"equation": f"{m}{var} {_fmt_const_num(c)} = {b_ang}", "reasons": [reason]},
            {"equation": f"{b_ang} = {m}{var} {_fmt_const_num(c)}", "reasons": [reason]},
        ]
        accepted_reasons = [reason]
        retry_spec = _make_retry_spec(
            step1_label="Equal Opposite Kite Angles & Reason",
            step1_eq=f"{m}{var} {_fmt_const_num(c)} = {b_ang}",
            step1_reason=reason,
            step2_label="Isolate Variable Term",
            step2_eq=f"{m}{var} = {rhs_val}",
            final_var=var,
            final_val=x_val,
            unit_suffix="°",
        )
        return {
            "prompt": prompt,
            "target_list": [f"{x_val}° | {reason}"],
            "steps": steps,
            "diagram": diagram,
            "sr_spec": sr_spec,
            "mc_options": mc_options,
            "correct_opt": correct_opt,
            "misconceptions": misconceptions,
            "socratic": socratic,
            "extra_params": extra_params,
            "retry_spec": retry_spec,
            "accepted_setups": accepted_setups,
            "accepted_reasons": accepted_reasons,
        }

    if task_id == "kite_diag_perp_triangle_calc":
        o_l = params["o_l"]
        a, sum_known, x_val = int(params["a"]), int(params["sum_known"]), int(params["x_val"])
        reason = "sum of ∠s in △"
        prompt = (
            f"In kite ${quad_name}$ (${v0}{v1}$ equals ${v0}{v3}$, ${v2}{v1}$ equals ${v2}{v3}$), "
            f"diagonals meet at ${o_l}$ with $\\angle {v1}{v0}{o_l}$ of ${a}^\\circ$. "
            f"Calculate ${var} = \\angle {v0}{v1}{o_l}$ (include $^\\circ$) and select the SA CAPS reason."
        )
        steps = [
            f"$\\angle {v0}{o_l}{v1} = 90^\\circ \\quad (\\text{{diags of kite }}\\perp)$",
            f"${var} + 90^\\circ + {a}^\\circ = 180^\\circ \\quad (\\text{{sum of }}\\angle\\text{{s in }}\\triangle)$",
            f"${var} + {sum_known}^\\circ = 180^\\circ$",
            f"${var} = {x_val}^\\circ$",
        ]
        bank = _build_reason_bank(
            reason,
            ("diags of kite ⊥", "one pair opp. ∠s of kite =", "opp. ∠s of ∥gram", "diags of rhombus bisect at 90°"),
            rng,
        )
        extra_params = {
            "require_degree_symbol": True,
            "answer_unit": "°",
        }
        accepted_setups = [
            {"equation": f"{var} + 90 + {a} = 180", "reasons": ["diags of kite ⊥", "sum of ∠s in △"]},
            {"equation": f"{var} + {a} = 90", "reasons": ["diags of kite ⊥", "sum of ∠s in △"]},
            {"equation": f"{var} = 90 - {a}", "reasons": ["diags of kite ⊥", "sum of ∠s in △"]},
        ]
        accepted_reasons = ["sum of ∠s in △", "diags of kite ⊥"]
        retry_spec = _make_retry_spec(
            step1_label="Right-Angled Triangle Sum & Reason",
            step1_eq=f"{var} + 90 + {a} = 180",
            step1_reason=reason,
            step2_label="Combine Known Angles",
            step2_eq=f"{var} + {sum_known} = 180",
            final_var=var,
            final_val=x_val,
            unit_suffix="°",
        )
        sr_spec = StatementReasonSpec(
            mode="single_step_reason",
            reason_bank=bank,
            rows=[
                StatementReasonRowPrompt(
                    row_id="r1",
                    statement_prefix_latex=f"${var} =$",
                    statement_placeholder="Value in degrees (include °)",
                    unit_suffix="°",
                )
            ],
            accepted_setups=accepted_setups,
            accepted_reasons=accepted_reasons,
            accepted_paths=accepted_setups,
            retry_working_spec=retry_spec,
        )
        mc_options, correct_opt = build_mc_options(
            f"{x_val}^\\circ",
            [f"{180 - a}^\\circ", f"{a}^\\circ", f"{sum_known}^\\circ", f"{x_val + 8}^\\circ"],
            rng,
            wrap_math=True,
        )
        misconceptions = {
            f"{180 - a}° | {reason}": "Include the $90^\\circ$ angle where the kite's diagonals meet perpendicularly before subtracting from $180^\\circ$.",
            f"{a}° | {reason}": f"In right-angled $\\triangle {v0}{o_l}{v1}$, the two acute angles add up to $90^\\circ$; subtract ${a}^\\circ$ from $90^\\circ$.",
        }
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex=f"Step 1: Kite diagonals meet at $90^\\circ$ at ${o_l}$, so ${var} + 90^\\circ + {a}^\\circ = 180^\\circ$.",
                expected_sub_answer_exprs=[f"{var} + 90 + {a} = 180 | {reason}"],
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex=f"Step 2: Subtract ${sum_known}^\\circ$ from $180^\\circ$ (include $^\\circ$) and select the SA CAPS reason.",
                expected_sub_answer_exprs=[f"{x_val}° | {reason}"],
            ),
        ]
        return {
            "prompt": prompt,
            "target_list": [f"{x_val}° | {reason}"],
            "steps": steps,
            "diagram": diagram,
            "sr_spec": sr_spec,
            "mc_options": mc_options,
            "correct_opt": correct_opt,
            "misconceptions": misconceptions,
            "socratic": socratic,
            "extra_params": extra_params,
            "retry_spec": retry_spec,
            "accepted_setups": accepted_setups,
            "accepted_reasons": accepted_reasons,
        }

    # kite_full_quad_angle_calc
    a, c, ac_sum, rem, x_val = (
        int(params["a"]),
        int(params["c"]),
        int(params["ac_sum"]),
        int(params["rem"]),
        int(params["x_val"]),
    )
    reason = "sum of int. ∠s of quad = 360°"
    prompt = (
        f"In kite ${quad_name}$ (${v0}{v1}$ equals ${v0}{v3}$, ${v2}{v1}$ equals ${v2}{v3}$), "
        f"$\\angle {v0}$ is ${a}^\\circ$ and $\\angle {v2}$ is ${c}^\\circ$. "
        f"Calculate equal opposite angle ${var} = \\angle {v1}$ (include $^\\circ$) and select the SA CAPS reason."
    )
    steps = [
        f"$\\angle {v3} = {var} \\quad (\\text{{one pair opp. }}\\angle\\text{{s of kite}} =)$",
        f"${var} + {var} + {a}^\\circ + {c}^\\circ = 360^\\circ \\ (\\text{{sum of int. }}\\angle\\text{{s of quad}})$",
        f"$2{var} = {rem}^\\circ$",
        f"${var} = {x_val}^\\circ$",
    ]
    bank = _build_reason_bank(
        reason,
        ("one pair opp. ∠s of kite =", "diags of kite ⊥", "opp. ∠s of ∥gram", "sum of ∠s in △"),
        rng,
    )
    extra_params = {
        "require_degree_symbol": True,
        "answer_unit": "°",
    }
    accepted_setups = [
        {"equation": f"2{var} + {a} + {c} = 360", "reasons": ["one pair opp. ∠s of kite =", "sum of int. ∠s of quad = 360°"]},
        {"equation": f"{var} + {var} + {a} + {c} = 360", "reasons": ["one pair opp. ∠s of kite =", "sum of int. ∠s of quad = 360°"]},
        {"equation": f"2{var} = {rem}", "reasons": ["one pair opp. ∠s of kite =", "sum of int. ∠s of quad = 360°"]},
    ]
    accepted_reasons = ["sum of int. ∠s of quad = 360°", "one pair opp. ∠s of kite ="]
    retry_spec = _make_retry_spec(
        step1_label="Quadrilateral Angle Sum & Reason",
        step1_eq=f"2{var} + {a} + {c} = 360",
        step1_reason=reason,
        step2_label="Isolate 2x",
        step2_eq=f"2{var} = {rem}",
        final_var=var,
        final_val=x_val,
        unit_suffix="°",
    )
    sr_spec = StatementReasonSpec(
        mode="single_step_reason",
        reason_bank=bank,
        rows=[
            StatementReasonRowPrompt(
                row_id="r1",
                statement_prefix_latex=f"${var} =$",
                statement_placeholder="Value in degrees (include °)",
                unit_suffix="°",
            )
        ],
        accepted_setups=accepted_setups,
        accepted_reasons=accepted_reasons,
        accepted_paths=accepted_setups,
        retry_working_spec=retry_spec,
    )
    mc_options, correct_opt = build_mc_options(
        f"{x_val}^\\circ",
        [f"{rem}^\\circ", f"{ac_sum}^\\circ", f"{180 - ac_sum}^\\circ", f"{x_val + 8}^\\circ"],
        rng,
        wrap_math=True,
    )
    misconceptions = {
        f"{rem}° | {reason}": "Subtracting the two given angles from $360^\\circ$ gives both equal opposite angles combined — divide by $2$.",
        f"{ac_sum}° | {reason}": f"Subtract ${ac_sum}^\\circ$ from $360^\\circ$ and then divide by $2$ to find ${var}$.",
    }
    socratic = [
        SocraticStepServerOnly(
            step_index=0,
            hint_sa_latex=f"Step 1: Write $2{var} + {a}^\\circ + {c}^\\circ = 360^\\circ$ ($\\text{{sum of int. }}\\angle\\text{{s of quad}}$).",
            expected_sub_answer_exprs=[f"2{var} + {a} + {c} = 360 | {reason}"],
        ),
        SocraticStepServerOnly(
            step_index=1,
            hint_sa_latex=f"Step 2: Divide ${rem}^\\circ$ by $2$ (include $^\\circ$) and select the SA CAPS reason.",
            expected_sub_answer_exprs=[f"{x_val}° | {reason}"],
        ),
    ]
    return {
        "prompt": prompt,
        "target_list": [f"{x_val}° | {reason}"],
        "steps": steps,
        "diagram": diagram,
        "sr_spec": sr_spec,
        "mc_options": mc_options,
        "correct_opt": correct_opt,
        "misconceptions": misconceptions,
        "socratic": socratic,
        "extra_params": extra_params,
        "retry_spec": retry_spec,
        "accepted_setups": accepted_setups,
        "accepted_reasons": accepted_reasons,
    }


def _build_worked_example(
    task_id: str,
    we_params: dict[str, Any],
    seed: int,
    spec_title: str,
) -> Any:
    diagram = _build_diagram(task_id, we_params, seed)
    var = we_params["unknown_var"]
    v0, v1, v2, v3 = we_params["v0"], we_params["v1"], we_params["v2"], we_params["v3"]
    quad_name = f"{v0}{v1}{v2}{v3}"

    if task_id == "parallelogram_opp_angles_sr":
        a, m, c, rhs_val, x_val = (
            int(we_params["a"]),
            int(we_params["m"]),
            int(we_params["c"]),
            int(we_params["rhs_val"]),
            int(we_params["x_val"]),
        )
        return build_geometry_worked_example(
            rule_summary_sa_latex=_RULE_SUMMARY,
            example_prompt_sa_latex=(
                f"In parallelogram ${quad_name}$, $\\angle {v0}$ is ${a}^\\circ$ and opposite angle "
                f"$\\angle {v2}$ is ${m}{var} {_fmt_const_deg(c)}$. Solve for ${var}$ and select the SA CAPS reason."
            ),
            solution_steps=[
                f"${m}{var} {_fmt_const_deg(c)} = {a}^\\circ$ (opp. $\\angle$s of $\\parallel$gram)",
                f"${m}{var} = {rhs_val}$",
            ],
            step_labels=["Opposite angles of a parallelogram are equal", "Isolate the variable term"],
            step_highlight_ids=[["ang_given", "ang_unknown"], ["ang_unknown", v2]],
            faded_step_prompt_latex=f"${var} = \\square^\\circ$",
            faded_step_canonical_answer=str(x_val),
            notebook_title=spec_title,
            diagram_spec=diagram,
        )

    if task_id == "parallelogram_diags_bisect_sr":
        o_l = we_params["o_l"]
        m, c, seg_len, rhs_val, x_val = (
            int(we_params["m"]),
            int(we_params["c"]),
            int(we_params["seg_len"]),
            int(we_params["rhs_val"]),
            int(we_params["x_val"]),
        )
        return build_geometry_worked_example(
            rule_summary_sa_latex=_RULE_SUMMARY,
            example_prompt_sa_latex=(
                f"In parallelogram ${quad_name}$, diagonals meet at ${o_l}$ with ${v0}{o_l}$ of "
                f"${m}{var} {_fmt_const_num(c)}\\text{{ cm}}$ and ${o_l}{v2}$ of ${seg_len}\\text{{ cm}}$. "
                f"Solve for ${var}$ with reason."
            ),
            solution_steps=[
                f"${m}{var} {_fmt_const_num(c)} = {seg_len}$ (diags of $\\parallel$gram bisect)",
                f"${m}{var} = {rhs_val}$",
            ],
            step_labels=["Equate the bisected diagonal halves", "Isolate the variable term"],
            step_highlight_ids=[["diag_a1", "diag_a2", o_l], ["diag_a1"]],
            faded_step_prompt_latex=f"${var} = \\square$",
            faded_step_canonical_answer=str(x_val),
            notebook_title=spec_title,
            diagram_spec=diagram,
        )

    if task_id == "parallelogram_opp_sides_sr":
        m, c, side_len, rhs_val, x_val = (
            int(we_params["m"]),
            int(we_params["c"]),
            int(we_params["side_len"]),
            int(we_params["rhs_val"]),
            int(we_params["x_val"]),
        )
        return build_geometry_worked_example(
            rule_summary_sa_latex=_RULE_SUMMARY,
            example_prompt_sa_latex=(
                f"In parallelogram ${quad_name}$, side ${v0}{v1}$ is ${m}{var} {_fmt_const_num(c)}\\text{{ cm}}$ "
                f"and opposite side ${v3}{v2}$ is ${side_len}\\text{{ cm}}$. Solve for ${var}$ with reason."
            ),
            solution_steps=[
                f"${m}{var} {_fmt_const_num(c)} = {side_len}$ (opp. sides of $\\parallel$gram)",
                f"${m}{var} = {rhs_val}$",
            ],
            step_labels=["Equate opposite sides of the parallelogram", "Isolate the variable term"],
            step_highlight_ids=[["seg_ab", "seg_dc"], ["seg_ab"]],
            faded_step_prompt_latex=f"${var} = \\square$",
            faded_step_canonical_answer=str(x_val),
            notebook_title=spec_title,
            diagram_spec=diagram,
        )

    if task_id == "trapezium_coint_angles_sr":
        a, x_val = int(we_params["a"]), int(we_params["x_val"])
        return build_geometry_worked_example(
            rule_summary_sa_latex=_RULE_SUMMARY,
            example_prompt_sa_latex=(
                f"In trapezium ${quad_name}$, ${v0}{v1} \\parallel {v3}{v2}$ and $\\angle {v0}$ is ${a}^\\circ$. "
                f"Calculate co-interior angle ${var} = \\angle {v3}$ and select the SA CAPS reason."
            ),
            solution_steps=[
                f"${var} + {a}^\\circ = 180^\\circ$ (co-int. $\\angle$s; ${v0}{v1} \\parallel {v3}{v2}$)",
                f"${var} = 180 - {a}$",
            ],
            step_labels=["Co-interior angles between parallel sides sum to 180°", "Subtract the given angle from 180°"],
            step_highlight_ids=[["seg_bot", "seg_top", "ang_given", "ang_unknown"], ["ang_unknown", v3]],
            faded_step_prompt_latex=f"${var} = \\square^\\circ$",
            faded_step_canonical_answer=str(x_val),
            notebook_title=spec_title,
            diagram_spec=diagram,
        )

    if task_id == "rectangle_corner_angle_sr":
        a, x_val = int(we_params["a"]), int(we_params["x_val"])
        return build_geometry_worked_example(
            rule_summary_sa_latex=_RULE_SUMMARY,
            example_prompt_sa_latex=(
                f"In rectangle ${quad_name}$, diagonal ${v0}{v2}$ splits $\\angle {v1}{v0}{v3}$ into "
                f"$\\angle {v1}{v0}{v2}$ of ${a}^\\circ$ and $\\angle {v2}{v0}{v3}$ of ${var}$. "
                f"Find ${var}$ with reason."
            ),
            solution_steps=[
                f"${var} + {a}^\\circ = 90^\\circ$ ($\\angle$s of rectangle $= 90^\\circ$)",
                f"${var} = 90 - {a}$",
            ],
            step_labels=["Corner angles of a rectangle equal 90°", "Subtract the given split angle from 90°"],
            step_highlight_ids=[["ang_given", "ang_unknown", "diag_ac"], ["ang_unknown", v0]],
            faded_step_prompt_latex=f"${var} = \\square^\\circ$",
            faded_step_canonical_answer=str(x_val),
            notebook_title=spec_title,
            diagram_spec=diagram,
        )

    if task_id == "rectangle_diags_equal_sr":
        m, c, diag_len, rhs_val, x_val = (
            int(we_params["m"]),
            int(we_params["c"]),
            int(we_params["diag_len"]),
            int(we_params["rhs_val"]),
            int(we_params["x_val"]),
        )
        return build_geometry_worked_example(
            rule_summary_sa_latex=_RULE_SUMMARY,
            example_prompt_sa_latex=(
                f"In rectangle ${quad_name}$, diagonal ${v0}{v2}$ is ${m}{var} {_fmt_const_num(c)}\\text{{ cm}}$ "
                f"and diagonal ${v1}{v3}$ is ${diag_len}\\text{{ cm}}$. Solve for ${var}$ with reason."
            ),
            solution_steps=[
                f"${m}{var} {_fmt_const_num(c)} = {diag_len}$ (diags of rectangle $=$)",
                f"${m}{var} = {rhs_val}$",
            ],
            step_labels=["Equate the equal rectangle diagonals", "Isolate the variable term"],
            step_highlight_ids=[["diag_ac", "diag_bd"], ["diag_ac"]],
            faded_step_prompt_latex=f"${var} = \\square$",
            faded_step_canonical_answer=str(x_val),
            notebook_title=spec_title,
            diagram_spec=diagram,
        )

    if task_id in ("square_diags_perp_sr", "rhombus_diags_perp_sr"):
        o_l = we_params["o_l"]
        m, c, rhs_val, x_val = (
            int(we_params["m"]),
            int(we_params["c"]),
            int(we_params["rhs_val"]),
            int(we_params["x_val"]),
        )
        if task_id == "square_diags_perp_sr":
            shape_desc = f"square ${quad_name}$"
            reason_tex = "diags of square $=$ and $\\perp$"
        else:
            shape_desc = f"rhombus ${quad_name}$ (four equal sides)"
            reason_tex = "diags of rhombus bisect at $90^\\circ$"
        return build_geometry_worked_example(
            rule_summary_sa_latex=_RULE_SUMMARY,
            example_prompt_sa_latex=(
                f"In {shape_desc}, diagonals meet at ${o_l}$ with $\\angle {v0}{o_l}{v1}$ ($\\hat{{{o_l}}}_1$) of "
                f"${m}{var} {_fmt_const_deg(c)}$. Solve for ${var}$ and select the SA CAPS reason."
            ),
            solution_steps=[
                f"${m}{var} {_fmt_const_deg(c)} = 90^\\circ$ ({reason_tex})",
                f"${m}{var} = {rhs_val}$",
            ],
            step_labels=["Diagonals intersect perpendicularly at 90°", "Isolate the variable term"],
            step_highlight_ids=[["diag_1", "diag_3", "ang_center"], ["ang_center", o_l]],
            faded_step_prompt_latex=f"${var} = \\square^\\circ$",
            faded_step_canonical_answer=str(x_val),
            notebook_title=spec_title,
            diagram_spec=diagram,
        )

    if task_id == "rhombus_diags_bisect_angles_sr":
        half_ang, m, c, rhs_val, x_val = (
            int(we_params["half_ang"]),
            int(we_params["m"]),
            int(we_params["c"]),
            int(we_params["rhs_val"]),
            int(we_params["x_val"]),
        )
        return build_geometry_worked_example(
            rule_summary_sa_latex=_RULE_SUMMARY,
            example_prompt_sa_latex=(
                f"In rhombus ${quad_name}$ (four equal sides), diagonal ${v0}{v2}$ gives "
                f"$\\angle {v3}{v0}{v2}$ of ${half_ang}^\\circ$ and $\\angle {v1}{v0}{v2}$ of "
                f"${m}{var} {_fmt_const_deg(c)}$. Solve for ${var}$ with reason."
            ),
            solution_steps=[
                f"${m}{var} {_fmt_const_deg(c)} = {half_ang}^\\circ$ (diags of rhombus bisect $\\angle$s)",
                f"${m}{var} = {rhs_val}$",
            ],
            step_labels=["Equate the bisected vertex half-angles", "Isolate the variable term"],
            step_highlight_ids=[["diag_km", "ang_given", "ang_unknown"], ["ang_unknown", v0]],
            faded_step_prompt_latex=f"${var} = \\square^\\circ$",
            faded_step_canonical_answer=str(x_val),
            notebook_title=spec_title,
            diagram_spec=diagram,
        )

    if task_id == "kite_opp_angles_equal_sr":
        b_ang, m, c, rhs_val, x_val = (
            int(we_params["b_ang"]),
            int(we_params["m"]),
            int(we_params["c"]),
            int(we_params["rhs_val"]),
            int(we_params["x_val"]),
        )
        return build_geometry_worked_example(
            rule_summary_sa_latex=_RULE_SUMMARY,
            example_prompt_sa_latex=(
                f"In kite ${quad_name}$ (${v0}{v1}$ equals ${v0}{v3}$, ${v2}{v1}$ equals ${v2}{v3}$), "
                f"$\\angle {v3}$ is ${b_ang}^\\circ$ and $\\angle {v1}$ is ${m}{var} {_fmt_const_deg(c)}$. "
                f"Solve for ${var}$ with reason."
            ),
            solution_steps=[
                f"${m}{var} {_fmt_const_deg(c)} = {b_ang}^\\circ$ (one pair opp. $\\angle$s of kite $=$)",
                f"${m}{var} = {rhs_val}$",
            ],
            step_labels=["Equate the equal pair of opposite kite angles", "Isolate the variable term"],
            step_highlight_ids=[["ang_given", "ang_unknown"], ["ang_unknown", v1]],
            faded_step_prompt_latex=f"${var} = \\square^\\circ$",
            faded_step_canonical_answer=str(x_val),
            notebook_title=spec_title,
            diagram_spec=diagram,
        )

    if task_id == "kite_diag_perp_triangle_calc":
        o_l = we_params["o_l"]
        a, sum_known, x_val = int(we_params["a"]), int(we_params["sum_known"]), int(we_params["x_val"])
        return build_geometry_worked_example(
            rule_summary_sa_latex=_RULE_SUMMARY,
            example_prompt_sa_latex=(
                f"In kite ${quad_name}$ (${v0}{v1}$ equals ${v0}{v3}$, ${v2}{v1}$ equals ${v2}{v3}$), "
                f"diagonals meet at ${o_l}$ with $\\angle {v1}{v0}{o_l}$ of ${a}^\\circ$. "
                f"Calculate ${var} = \\angle {v0}{v1}{o_l}$ (in degrees)."
            ),
            solution_steps=[
                f"$\\angle {v0}{o_l}{v1} = 90^\\circ$ (diags of kite $\\perp$)",
                f"${var} + 90^\\circ + {a}^\\circ = 180^\\circ$ (sum of $\\angle$s in $\\triangle$)",
                f"${var} = 180 - {sum_known}$",
            ],
            step_labels=[
                "Kite diagonals intersect at 90°",
                "Sum interior angles of the right-angled triangle",
                "Subtract the known sum from 180°",
            ],
            step_highlight_ids=[
                ["diag_main_1", "diag_cross_1", o_l],
                ["ang_half_given", "ang_unknown"],
                ["ang_unknown", v1],
            ],
            faded_step_prompt_latex=f"${var} = \\square^\\circ$",
            faded_step_canonical_answer=str(x_val),
            notebook_title=spec_title,
            diagram_spec=diagram,
        )

    # kite_full_quad_angle_calc
    a, c, rem, x_val = int(we_params["a"]), int(we_params["c"]), int(we_params["rem"]), int(we_params["x_val"])
    return build_geometry_worked_example(
        rule_summary_sa_latex=_RULE_SUMMARY,
        example_prompt_sa_latex=(
            f"In kite ${quad_name}$ (${v0}{v1}$ equals ${v0}{v3}$, ${v2}{v1}$ equals ${v2}{v3}$), "
            f"$\\angle {v0}$ is ${a}^\\circ$ and $\\angle {v2}$ is ${c}^\\circ$. "
            f"Calculate equal opposite angle ${var} = \\angle {v1}$ (in degrees)."
        ),
        solution_steps=[
            f"$\\angle {v3} = {var}$ (one pair opp. $\\angle$s of kite $=$)",
            f"${var} + {var} + {a}^\\circ + {c}^\\circ = 360^\\circ$ (sum of int. $\\angle$s of quad)",
            f"$2{var} = {rem}$",
        ],
        step_labels=[
            "Identify the equal opposite angles of the kite",
            "Sum all four interior angles to 360°",
            "Subtract the two given angles from 360°",
        ],
        step_highlight_ids=[["ang_b", v3], ["ang_a", "ang_c", "ang_b"], ["ang_b", v1]],
        faded_step_prompt_latex=f"${var} = \\square^\\circ$",
        faded_step_canonical_answer=str(x_val),
        notebook_title=spec_title,
        diagram_spec=diagram,
    )


@register_node_generator(NODE_ID)
class QuadrilateralsAndDiagonalsGenerator(QuestionGenerator):
    """Atomic micro-generator for gr9_ssg_002: Quadrilaterals and Their Diagonals."""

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
        if rendered.get("extra_params"):
            params = {**params, **rendered["extra_params"]}
        if rendered.get("retry_spec") is not None:
            params["retry_working_spec"] = rendered["retry_spec"]
        if rendered.get("accepted_setups") is not None:
            params["accepted_setups"] = rendered["accepted_setups"]
        if rendered.get("accepted_reasons") is not None:
            params["accepted_reasons"] = rendered["accepted_reasons"]

        we_params = params
        for retry in range(1, 25):
            cand_rng = make_rng(NODE_ID, cognitive_level, eff_seed, salt=733 + retry * 19)
            cand = _sample_task_params(
                task_id,
                cand_rng,
                seed=eff_seed + 17 + retry,
                sub_variant=sub_variant,
                occ=occ + 3 + retry,
            )
            if cand != params and cand.get("x_val") != params.get("x_val"):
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
            fallback_base=int(params.get("x_val", 50)),
            reason_suffix=reason_suffix,
        )

        worked_example = _build_worked_example(
            task_id,
            we_params,
            seed=eff_seed + 700,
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
            retry_working_spec=rendered.get("retry_spec"),
            accepted_setups=rendered.get("accepted_setups"),
            accepted_reasons=rendered.get("accepted_reasons"),
        )
