"""Standalone micro-generator for gr9_ssg_008: Straight Lines and Parallel Lines."""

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
    format_parallel_reason,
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
    intersect_lines,
    make_angle,
    make_point,
    make_polygon,
    make_segment,
    point_on_ray,
    solve_triangle_aas,
    transform_diagram_spec,
    vec_add,
    vec_scale,
    vec_sub,
)
from generators.grade9._geometry_layout import build_validated_diagram
from generators.grade9._geometry_preview import _pick_safe_variable

NODE_ID = "gr9_ssg_008"

_RULE_SUMMARY = (
    "**Straight Lines and Parallel Lines (SA CAPS):**\n"
    "1. **Straight, Perpendicular, Point and Crossing Lines:** Adjacent complementary angles sum to $90^\\circ$ ($\\text{adj. compl. }\\angle\\text{s}$), angles on a straight line sum to $180^\\circ$ ($\\angle\\text{s on a str. line}$), angles around a point sum to $360^\\circ$ ($\\angle\\text{s around a pt}$), and vertically opposite angles are equal ($\\text{vert. opp. }\\angle\\text{s}$).\n"
    "2. **Parallel Lines Cut by a Transversal:** Corresponding angles (F-shape) and alternate angles (Z-shape) are equal; co-interior angles (U-shape) add up to $180^\\circ$. Always state the parallel lines in your reason.\n"
    "3. **Crooks and Converses:** Draw an auxiliary parallel line through a crook vertex to split it into two alternate angles."
)

_TIER_SLOTS: dict[int, list[tuple[str, str | None]]] = {
    1: [
        ("straight_line_angles_sr", None),
        ("vert_opp_angles_sr", None),
        ("angles_around_point_sr", None),
        ("complementary_right_angle_calc", None),
    ],
    2: [
        ("parallel_corr_numeric_sr", None),
        ("parallel_alt_numeric_sr", None),
        ("parallel_coint_numeric_sr", None),
    ],
    3: [
        ("parallel_algebraic_coint_sr", None),
        ("parallel_algebraic_alt_sr", None),
    ],
    4: [
        ("parallel_zigzag_crook_calc", None),
        ("converse_prove_parallel_or_line_mcq", "0"),
        ("parallel_triangle_between_calc", None),
        ("converse_prove_parallel_or_line_mcq", "1"),
        ("parallel_zigzag_crook_calc", None),
        ("converse_prove_parallel_or_line_mcq", "2"),
        ("parallel_triangle_between_calc", None),
        ("converse_prove_parallel_or_line_mcq", "3"),
    ],
}

_STRAIGHT_LETTER_SETS: tuple[tuple[str, str, str, str], ...] = (
    ("P", "Q", "R", "S"),
    ("A", "B", "C", "D"),
    ("K", "M", "L", "N"),
    ("D", "E", "F", "G"),
    ("U", "V", "W", "T"),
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

_PARALLEL_LETTER_SETS: tuple[tuple[str, str, str, str, str, str, str, str], ...] = (
    ("A", "B", "C", "D", "E", "F", "P", "Q"),
    ("P", "Q", "R", "S", "T", "U", "M", "N"),
    ("K", "L", "M", "N", "E", "F", "G", "H"),
    ("D", "E", "F", "G", "H", "J", "S", "T"),
    ("U", "V", "W", "Z", "E", "F", "P", "Q"),
)

_CONVERSE_PAR_LETTER_SETS: tuple[tuple[str, str, str, str, str, str, str, str], ...] = (
    ("A", "B", "C", "D", "E", "F", "P", "Q"),
    ("K", "L", "M", "N", "E", "F", "G", "H"),
    ("D", "E", "F", "G", "H", "J", "P", "Q"),
    ("U", "V", "W", "Z", "E", "F", "P", "Q"),
)

_CONVERSE_STR_LETTER_SETS: tuple[tuple[str, str, str, str], ...] = (
    ("K", "M", "L", "N"),
    ("A", "B", "C", "D"),
    ("D", "E", "F", "G"),
    ("U", "V", "W", "T"),
)

_CROOK_LETTER_SETS: tuple[tuple[str, str, str, str, str, str, str], ...] = (
    ("A", "B", "C", "D", "P", "G", "Q"),
    ("K", "L", "M", "N", "S", "H", "T"),
    ("E", "F", "J", "H", "P", "G", "R"),
    ("U", "V", "W", "Z", "P", "M", "Q"),
)

_TRI_PAR_LETTER_SETS: tuple[tuple[str, str, str, str, str, str, str], ...] = (
    ("A", "B", "C", "D", "P", "Q", "R"),
    ("K", "L", "M", "N", "E", "F", "G"),
    ("S", "T", "U", "V", "P", "Q", "R"),
    ("D", "E", "F", "G", "J", "H", "K"),
)


def _fmt_const_deg(val: int) -> str:
    return f"+ {val}^\\circ" if val > 0 else f"- {-val}^\\circ"


def _fmt_const_plain(val: int) -> str:
    return f"+ {val}°" if val > 0 else f"- {-val}°"


def _fmt_linear_latex(coeff: int, var: str, const: int) -> str:
    head = var if coeff == 1 else f"{coeff}{var}"
    return f"{head} {_fmt_const_deg(const)}"


def _fmt_linear_diagram(coeff: int, var: str, const: int) -> str:
    head = var if coeff == 1 else f"{coeff}{var}"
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


def _stratified_rot(seed: int, attempt: int, rng: random.Random, *, limited: bool = False) -> float:
    if limited:
        base = ((seed - 1) * 29 + attempt * 19) % 360
        return (float(base) + rng.uniform(-6.0, 6.0)) % 360.0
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
    if task_id == "straight_line_angles_sr":
        pool = (48, 52, 54, 58, 62, 66, 72, 76, 104, 108, 114, 118, 122, 126, 128, 132)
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
        }

    if task_id == "vert_opp_angles_sr":
        pool = (48, 52, 54, 58, 62, 66, 72, 76, 104, 108, 114, 118, 122, 126, 128, 132)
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
        }

    if task_id == "angles_around_point_sr":
        valid: list[tuple[int, int, int, int]] = []
        clean_set = set(range(48, 77)) | set(range(104, 133))
        for a in (104, 108, 112, 116, 120, 124, 128):
            for b in (104, 108, 112, 116, 120, 72, 68):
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
        }

    if task_id == "complementary_right_angle_calc":
        pool = (39, 40, 41, 42, 43, 47, 48, 49, 50, 51)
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
        }

    if task_id in ("parallel_corr_numeric_sr", "parallel_alt_numeric_sr", "parallel_coint_numeric_sr"):
        if task_id == "parallel_corr_numeric_sr":
            pool = (48, 52, 54, 58, 62, 66, 72, 74, 108, 114, 118, 122, 126, 128)
            salt = 23
        elif task_id == "parallel_alt_numeric_sr":
            pool = (48, 52, 54, 58, 62, 64, 68, 72, 106, 112, 118, 124, 128, 132)
            salt = 29
        else:
            pool = (48, 54, 62, 66, 72, 74, 104, 108, 112, 118, 124, 128, 132)
            salt = 31
        a = int(pick_from_pool(pool, NODE_ID, seed, rng, salt=salt, occ=occ))
        x_val = (180 - a) if task_id == "parallel_coint_numeric_sr" else a
        a_l, b_l, c_l, d_l, e_l, f_l, p_l, q_l = _pick_letters(
            _PARALLEL_LETTER_SETS, seed, occ, salt=salt
        )
        var = _pick_safe_variable(rng, (a_l, b_l, c_l, d_l, e_l, f_l, p_l, q_l))
        return {
            "a": a,
            "x_val": x_val,
            "a_l": a_l,
            "b_l": b_l,
            "c_l": c_l,
            "d_l": d_l,
            "e_l": e_l,
            "f_l": f_l,
            "p_l": p_l,
            "q_l": q_l,
            "line1": f"{a_l}{b_l}",
            "line2": f"{c_l}{d_l}",
            "trans": f"{e_l}{f_l}",
            "unknown_var": var,
        }

    if task_id == "parallel_algebraic_coint_sr":
        clean_set = set(range(48, 77)) | set(range(104, 133))
        valid_coint: list[tuple[int, int, int, int, int]] = []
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
                        if a1 == 2 and b1 == 10 and a2 == 1 and b2 == 20:
                            continue
                        if (b2 - b1) == x_val * (a1 - a2):
                            continue
                        valid_coint.append((a1, a2, x_val, b1, b2))
        a1, a2, x_val, b1, b2 = pick_from_pool(valid_coint, NODE_ID, seed, rng, salt=37, occ=occ)
        a_l, b_l, c_l, d_l, e_l, f_l, p_l, q_l = _pick_letters(
            _PARALLEL_LETTER_SETS, seed, occ, salt=37
        )
        var = _pick_safe_variable(rng, (a_l, b_l, c_l, d_l, e_l, f_l, p_l, q_l))
        ang1 = a1 * x_val + b1
        ang2 = a2 * x_val + b2
        return {
            "a1": a1,
            "a2": a2,
            "x_val": x_val,
            "b1": b1,
            "b2": b2,
            "sum_a": a1 + a2,
            "sum_b": b1 + b2,
            "rhs_val": 180 - (b1 + b2),
            "ang1": ang1,
            "ang2": ang2,
            "a_l": a_l,
            "b_l": b_l,
            "c_l": c_l,
            "d_l": d_l,
            "e_l": e_l,
            "f_l": f_l,
            "p_l": p_l,
            "q_l": q_l,
            "line1": f"{a_l}{b_l}",
            "line2": f"{c_l}{d_l}",
            "trans": f"{e_l}{f_l}",
            "unknown_var": var,
        }

    if task_id == "parallel_algebraic_alt_sr":
        clean_set = set(range(48, 77)) | set(range(104, 133))
        valid_alt: list[tuple[int, int, int, int, int, int]] = []
        for a2 in (1, 2):
            for diff in (1, 2):
                a1 = a2 + diff
                for x_val in (22, 26, 28, 32, 34, 38, 42):
                    for b1 in (-30, -24, -18, -12, -8):
                        b2 = diff * x_val + b1
                        ang = a1 * x_val + b1
                        if b2 == 0 or abs(b2) > 50 or ang not in clean_set:
                            continue
                        if a1 == 3 and b1 == -40 and a2 == 2 and b2 == -10:
                            continue
                        valid_alt.append((a1, a2, diff, x_val, b1, b2))
        a1, a2, diff, x_val, b1, b2 = pick_from_pool(
            valid_alt, NODE_ID, seed, rng, salt=41, occ=occ
        )
        a_l, b_l, c_l, d_l, e_l, f_l, p_l, q_l = _pick_letters(
            _PARALLEL_LETTER_SETS, seed, occ, salt=41
        )
        var = _pick_safe_variable(rng, (a_l, b_l, c_l, d_l, e_l, f_l, p_l, q_l))
        ang = a1 * x_val + b1
        return {
            "a1": a1,
            "a2": a2,
            "diff": diff,
            "x_val": x_val,
            "b1": b1,
            "b2": b2,
            "rhs_val": b2 - b1,
            "ang": ang,
            "a_l": a_l,
            "b_l": b_l,
            "c_l": c_l,
            "d_l": d_l,
            "e_l": e_l,
            "f_l": f_l,
            "p_l": p_l,
            "q_l": q_l,
            "line1": f"{a_l}{b_l}",
            "line2": f"{c_l}{d_l}",
            "trans": f"{e_l}{f_l}",
            "unknown_var": var,
        }

    if task_id == "parallel_zigzag_crook_calc":
        valid_z: list[tuple[int, int]] = []
        for a in (38, 42, 44, 48, 52, 56, 58, 62):
            for b in (38, 42, 46, 50, 54, 58, 62, 64):
                total = a + b
                if a == b or (84 <= total <= 96):
                    continue
                if (a == 42 and b == 56) or (a == 38 and b == 47):
                    continue
                if total > 130:
                    continue
                valid_z.append((a, b))
        a, b = pick_from_pool(valid_z, NODE_ID, seed, rng, salt=43, occ=occ)
        a_l, b_l, c_l, d_l, p_l, g_l, q_l = _pick_letters(_CROOK_LETTER_SETS, seed, occ, salt=43)
        var = _pick_safe_variable(rng, (a_l, b_l, c_l, d_l, p_l, g_l, q_l))
        return {
            "a": a,
            "b": b,
            "x_val": a + b,
            "a_l": a_l,
            "b_l": b_l,
            "c_l": c_l,
            "d_l": d_l,
            "p_l": p_l,
            "g_l": g_l,
            "q_l": q_l,
            "unknown_var": var,
        }

    if task_id == "parallel_triangle_between_calc":
        valid_t: list[tuple[int, int]] = []
        for a in (42, 46, 52, 56, 62, 68):
            for b in (44, 48, 54, 58, 64):
                x_val = 180 - a - b
                if a != b and 42 <= x_val <= 76:
                    valid_t.append((a, b))
        a, b = pick_from_pool(valid_t, NODE_ID, seed, rng, salt=47, occ=occ)
        a_l, b_l, c_l, d_l, p_l, q_l, r_l = _pick_letters(
            _TRI_PAR_LETTER_SETS, seed, occ, salt=47
        )
        var = _pick_safe_variable(rng, (a_l, b_l, c_l, d_l, p_l, q_l, r_l))
        return {
            "a": a,
            "b": b,
            "ab_sum": a + b,
            "x_val": 180 - a - b,
            "a_l": a_l,
            "b_l": b_l,
            "c_l": c_l,
            "d_l": d_l,
            "p_l": p_l,
            "q_l": q_l,
            "r_l": r_l,
            "unknown_var": var,
        }

    if task_id == "converse_prove_parallel_or_line_mcq":
        variant = int(sub_variant) if sub_variant is not None else (occ % 4)
        a_pool = (54, 58, 64, 68, 72, 74, 106, 112, 114, 118, 122, 126)
        a = int(pick_from_pool(a_pool, NODE_ID, seed, rng, salt=53 + variant * 7, occ=occ))
        if variant in (0, 2):
            b = 180 - a
        else:
            delta = (10, 12, 14, -10, -12)[(occ + (seed or 1)) % 5]
            b = 180 - a + delta
            if not (42 <= b <= 136) or (82 <= b <= 98):
                b = (190 - a) if a < 110 else (170 - a)
        if variant in (0, 1):
            a_l, b_l, c_l, d_l, e_l, f_l, p_l, q_l = _pick_letters(
                _CONVERSE_PAR_LETTER_SETS, seed, occ, salt=53 + variant
            )
            return {
                "variant": variant,
                "sub_variant": str(variant),
                "a": a,
                "b": b,
                "total": a + b,
                "a_l": a_l,
                "b_l": b_l,
                "c_l": c_l,
                "d_l": d_l,
                "e_l": e_l,
                "f_l": f_l,
                "p_l": p_l,
                "q_l": q_l,
                "line1": f"{a_l}{b_l}",
                "line2": f"{c_l}{d_l}",
            }
        k_l, m_l, l_l, n_l = _pick_letters(_CONVERSE_STR_LETTER_SETS, seed, occ, salt=59 + variant)
        return {
            "variant": variant,
            "sub_variant": str(variant),
            "a": a,
            "b": b,
            "total": a + b,
            "k_l": k_l,
            "m_l": m_l,
            "l_l": l_l,
            "n_l": n_l,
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
    """Construct a validated, analytically exact diagram_spec for any gr9_ssg_008 task."""

    def _candidate(s: int, attempt: int) -> dict[str, Any]:
        rng = random.Random(s * 1009 + attempt * 97 + (503 if is_worked_example else 17))
        rot_deg = _stratified_rot(s, attempt, rng)
        flip_x = bool((s + attempt) % 2 == 1)
        flip_y = bool(((s // 2) + attempt) % 2 == 1)

        if task_id == "straight_line_angles_sr":
            p_l, q_l, r_l, s_l = params["p_l"], params["q_l"], params["r_l"], params["s_l"]
            var = params["unknown_var"]
            a = int(params["a"])
            q_pt = (210.0, 165.0)
            p_pt = (82.0, 165.0)
            r_pt = (338.0, 165.0)
            s_pt = point_on_ray(q_pt, 180.0 + float(a), 112.0)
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
                make_angle(
                    q_l, p_l, s_l, radius=24.0, label=format_sa_angle_label(a, 0), angle_id="ang_given"
                ),
                make_angle(
                    q_l, s_l, r_l, arc_count=2, radius=24.0, label=var, highlight=True, angle_id="ang_unknown"
                ),
            ]
            raw = build_diagram_spec(
                alt_text=f"Straight line {p_l}{q_l}{r_l} with ray {q_l}{s_l}, angle {a}° and unknown {var}.",
                points=points,
                segments=segments,
                angles=angles,
            )
            return transform_diagram_spec(raw, rotation_deg=rot_deg, flip_x=flip_x, flip_y=flip_y, margin=22.0)

        if task_id == "vert_opp_angles_sr":
            p_l, q_l, r_l, s_l, o_l = (
                params["p_l"],
                params["q_l"],
                params["r_l"],
                params["s_l"],
                params["o_l"],
            )
            var = params["unknown_var"]
            a = int(params["a"])
            o_pt = (210.0, 130.0)
            arm = 112.0
            p_pt = point_on_ray(o_pt, 180.0, arm)
            q_pt = point_on_ray(o_pt, 0.0, arm)
            r_pt = point_on_ray(o_pt, 180.0 + float(a), arm)
            s_pt = point_on_ray(o_pt, float(a), arm)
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
            unk_lbl = f"{var} + {we_offset}°" if is_worked_example and we_offset > 0 else var
            given_val = (a + we_offset) if is_worked_example and we_offset > 0 else a
            angles = [
                make_angle(
                    o_l, p_l, r_l, radius=24.0, label=format_sa_angle_label(given_val, 0), angle_id="ang_given"
                ),
                make_angle(
                    o_l, q_l, s_l, radius=24.0, label=unk_lbl, highlight=True, angle_id="ang_unknown"
                ),
            ]
            raw = build_diagram_spec(
                alt_text=f"Straight lines {p_l}{q_l} and {r_l}{s_l} intersecting at {o_l} with vertically opposite angles {given_val}° and {unk_lbl}.",
                points=points,
                segments=segments,
                angles=angles,
            )
            return transform_diagram_spec(raw, rotation_deg=rot_deg, flip_x=flip_x, flip_y=flip_y, margin=22.0)

        if task_id == "angles_around_point_sr":
            o_l = params["o_l"]
            a_l, b_l, c_l, d_l = params["a_l"], params["b_l"], params["c_l"], params["d_l"]
            var = params["unknown_var"]
            a, b, c = int(params["a"]), int(params["b"]), int(params["c"])
            o_pt = (210.0, 130.0)
            arm = 104.0
            a_pt = point_on_ray(o_pt, 0.0, arm)
            b_pt = point_on_ray(o_pt, float(a), arm)
            c_pt = point_on_ray(o_pt, float(a + b), arm)
            d_pt = point_on_ray(o_pt, float(a + b + c), arm)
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
            angles = [
                make_angle(o_l, a_l, b_l, radius=24.0, label=format_sa_angle_label(a, 0), angle_id="ang_1"),
                make_angle(o_l, b_l, c_l, radius=24.0, label=format_sa_angle_label(b, 0), angle_id="ang_2"),
                make_angle(o_l, c_l, d_l, radius=24.0, label=format_sa_angle_label(c, 0), angle_id="ang_3"),
                make_angle(
                    o_l, d_l, a_l, arc_count=2, radius=24.0, label=var, highlight=True, angle_id="ang_unknown"
                ),
            ]
            raw = build_diagram_spec(
                alt_text=f"Four rays from point {o_l} forming angles {a}°, {b}°, {c}°, and {var} around a point.",
                points=points,
                segments=segments,
                angles=angles,
            )
            return transform_diagram_spec(raw, rotation_deg=rot_deg, flip_x=flip_x, flip_y=flip_y, margin=22.0)

        if task_id == "complementary_right_angle_calc":
            p_l, o_l, q_l, r_l = params["p_l"], params["o_l"], params["q_l"], params["r_l"]
            var = params["unknown_var"]
            a = int(params["a"])
            o_pt = (135.0, 185.0)
            p_pt = point_on_ray(o_pt, -90.0, 128.0)
            r_pt = point_on_ray(o_pt, 0.0, 134.0)
            q_pt = point_on_ray(o_pt, -90.0 + float(a), 132.0)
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
                make_angle(
                    o_l, p_l, q_l, radius=26.0, label=format_sa_angle_label(a, 0), angle_id="ang_given"
                ),
                make_angle(
                    o_l, q_l, r_l, arc_count=2, radius=28.0, label=var, highlight=True, angle_id="ang_unknown"
                ),
            ]
            raw = build_diagram_spec(
                alt_text=f"Right angle {p_l}{o_l}{r_l} split by ray {o_l}{q_l} into {a}° and unknown {var}.",
                points=points,
                segments=segments,
                angles=angles,
            )
            return transform_diagram_spec(raw, rotation_deg=rot_deg, flip_x=flip_x, flip_y=flip_y, margin=22.0)

        if task_id in (
            "parallel_corr_numeric_sr",
            "parallel_alt_numeric_sr",
            "parallel_coint_numeric_sr",
            "parallel_algebraic_coint_sr",
            "parallel_algebraic_alt_sr",
        ):
            a_l, b_l, c_l, d_l = params["a_l"], params["b_l"], params["c_l"], params["d_l"]
            e_l, f_l, p_l, q_l = params["e_l"], params["f_l"], params["p_l"], params["q_l"]
            var = params["unknown_var"]
            if task_id == "parallel_algebraic_coint_sr":
                phi = int(params["ang1"])
                lbl_1 = _fmt_linear_diagram(int(params["a1"]), var, int(params["b1"]))
                lbl_2 = _fmt_linear_diagram(int(params["a2"]), var, int(params["b2"]))
                pair_kind = "coint"
            elif task_id == "parallel_algebraic_alt_sr":
                phi = int(params["ang"])
                lbl_1 = _fmt_linear_diagram(int(params["a1"]), var, int(params["b1"]))
                lbl_2 = _fmt_linear_diagram(int(params["a2"]), var, int(params["b2"]))
                pair_kind = "alt"
            else:
                base_a = int(params["a"])
                phi = (base_a + we_offset) if is_worked_example and we_offset > 0 else base_a
                lbl_1 = format_sa_angle_label(phi, 0)
                lbl_2 = f"{var} + {we_offset}°" if is_worked_example and we_offset > 0 else var
                if task_id == "parallel_corr_numeric_sr":
                    pair_kind = "corr"
                elif task_id == "parallel_alt_numeric_sr":
                    pair_kind = "alt"
                else:
                    pair_kind = "coint"

            gap = rng.uniform(80.0, 96.0)
            half_span = rng.uniform(112.0, 126.0)
            cx, cy = 210.0, 130.0
            top_y, bot_y = cy - gap / 2.0, cy + gap / 2.0
            a_pt, b_pt = (cx - half_span, top_y), (cx + half_span, top_y)
            c_pt, d_pt = (cx - half_span, bot_y), (cx + half_span, bot_y)

            # Angle between ray PB (0 deg) and ray PQ (phi deg) is exactly phi (in (0, 180)).
            trans_dir = point_on_ray((0.0, 0.0), float(phi), 1.0)
            t_far_1 = vec_sub((cx, cy), vec_scale(trans_dir, 160.0))
            t_far_2 = vec_add((cx, cy), vec_scale(trans_dir, 160.0))
            p_pt = intersect_lines(a_pt, b_pt, t_far_1, t_far_2)
            q_pt = intersect_lines(c_pt, d_pt, t_far_1, t_far_2)
            assert p_pt is not None and q_pt is not None
            e_pt = vec_sub(p_pt, vec_scale(trans_dir, 40.0))
            f_pt = vec_add(q_pt, vec_scale(trans_dir, 40.0))

            points = {
                a_l: make_point(*a_pt, a_l, show_dot=False),
                b_l: make_point(*b_pt, b_l, show_dot=False),
                c_l: make_point(*c_pt, c_l, show_dot=False),
                d_l: make_point(*d_pt, d_l, show_dot=False),
                e_l: make_point(*e_pt, e_l, show_dot=False),
                f_l: make_point(*f_pt, f_l, show_dot=False),
                p_l: make_point(*p_pt, p_l, show_dot=True),
                q_l: make_point(*q_pt, q_l, show_dot=True),
            }
            segments = [
                make_segment(a_l, b_l, arrows="both", parallel_marks=1, seg_id="seg_parallel_1"),
                make_segment(c_l, d_l, arrows="both", parallel_marks=1, seg_id="seg_parallel_2"),
                make_segment(e_l, f_l, arrows="both", seg_id="seg_transversal"),
            ]
            if pair_kind == "corr":
                angles = [
                    make_angle(p_l, b_l, q_l, radius=24.0, label=lbl_1, angle_id="ang_1"),
                    make_angle(
                        q_l, d_l, f_l, radius=24.0, label=lbl_2, highlight=True, angle_id="ang_2"
                    ),
                ]
            elif pair_kind == "alt":
                angles = [
                    make_angle(p_l, b_l, q_l, radius=24.0, label=lbl_1, angle_id="ang_1"),
                    make_angle(
                        q_l, c_l, p_l, radius=24.0, label=lbl_2, highlight=True, angle_id="ang_2"
                    ),
                ]
            else:
                angles = [
                    make_angle(p_l, b_l, q_l, radius=24.0, label=lbl_1, angle_id="ang_1"),
                    make_angle(
                        q_l, d_l, p_l, arc_count=2, radius=24.0, label=lbl_2, highlight=True, angle_id="ang_2"
                    ),
                ]
            raw = build_diagram_spec(
                alt_text=f"Parallel lines {a_l}{b_l} and {c_l}{d_l} cut by transversal {e_l}{f_l} at {p_l} and {q_l}.",
                points=points,
                segments=segments,
                angles=angles,
            )
            return transform_diagram_spec(raw, rotation_deg=rot_deg, flip_x=flip_x, flip_y=flip_y, margin=22.0)

        if task_id == "parallel_zigzag_crook_calc":
            a_l, b_l, c_l, d_l = params["a_l"], params["b_l"], params["c_l"], params["d_l"]
            p_l, g_l, q_l = params["p_l"], params["g_l"], params["q_l"]
            var = params["unknown_var"]
            alpha, beta = int(params["a"]), int(params["b"])
            p_pt = (165.0, 62.0)
            g_pt = point_on_ray(p_pt, float(alpha), 88.0)
            q_pt = point_on_ray(g_pt, 180.0 - float(beta), 88.0)
            top_y, bot_y = p_pt[1], q_pt[1]
            left_x = min(p_pt[0], q_pt[0]) - 68.0
            right_x = max(p_pt[0], g_pt[0], q_pt[0]) + 62.0
            a_pt, b_pt = (left_x, top_y), (right_x, top_y)
            c_pt, d_pt = (left_x, bot_y), (right_x, bot_y)

            points = {
                a_l: make_point(*a_pt, a_l, show_dot=False),
                b_l: make_point(*b_pt, b_l, show_dot=False),
                c_l: make_point(*c_pt, c_l, show_dot=False),
                d_l: make_point(*d_pt, d_l, show_dot=False),
                p_l: make_point(*p_pt, p_l, show_dot=True),
                g_l: make_point(*g_pt, g_l, show_dot=True),
                q_l: make_point(*q_pt, q_l, show_dot=True),
            }
            segments = [
                make_segment(a_l, b_l, arrows="both", parallel_marks=1, seg_id="seg_parallel_top"),
                make_segment(c_l, d_l, arrows="both", parallel_marks=1, seg_id="seg_parallel_bot"),
                make_segment(p_l, g_l, seg_id="seg_crook_upper"),
                make_segment(g_l, q_l, seg_id="seg_crook_lower"),
            ]
            angles = [
                make_angle(
                    p_l, b_l, g_l, radius=22.0, label=format_sa_angle_label(alpha, 0), angle_id="ang_upper"
                ),
                make_angle(
                    q_l, d_l, g_l, arc_count=2, radius=22.0, label=format_sa_angle_label(beta, 0), angle_id="ang_lower"
                ),
                make_angle(
                    g_l, p_l, q_l, radius=24.0, label=var, highlight=True, angle_id="ang_crook"
                ),
            ]
            raw = build_diagram_spec(
                alt_text=f"Parallel lines {a_l}{b_l} and {c_l}{d_l} with crook {p_l}{g_l}{q_l}, angles {alpha}°, {beta}°, and unknown {var} at {g_l}.",
                points=points,
                segments=segments,
                angles=angles,
            )
            return transform_diagram_spec(raw, rotation_deg=rot_deg, flip_x=flip_x, flip_y=flip_y, margin=22.0)

        if task_id == "parallel_triangle_between_calc":
            a_l, b_l, c_l, d_l = params["a_l"], params["b_l"], params["c_l"], params["d_l"]
            p_l, q_l, r_l = params["p_l"], params["q_l"], params["r_l"]
            var = params["unknown_var"]
            ang_a, ang_b = int(params["a"]), int(params["b"])
            q_pt, r_pt, p_pt = solve_triangle_aas((135.0, 188.0), 0.0, 136.0, float(ang_a), float(ang_b))
            top_y, bot_y = p_pt[1], q_pt[1]
            left_x = min(q_pt[0], p_pt[0]) - 60.0
            right_x = max(r_pt[0], p_pt[0]) + 60.0
            a_pt, b_pt = (left_x, top_y), (right_x, top_y)
            c_pt, d_pt = (left_x, bot_y), (right_x, bot_y)

            points = {
                a_l: make_point(*a_pt, a_l, show_dot=False),
                b_l: make_point(*b_pt, b_l, show_dot=False),
                c_l: make_point(*c_pt, c_l, show_dot=False),
                d_l: make_point(*d_pt, d_l, show_dot=False),
                p_l: make_point(*p_pt, p_l, show_dot=True),
                q_l: make_point(*q_pt, q_l, show_dot=True),
                r_l: make_point(*r_pt, r_l, show_dot=True),
            }
            segments = [
                make_segment(a_l, b_l, arrows="both", parallel_marks=1, seg_id="seg_parallel_top"),
                make_segment(c_l, d_l, arrows="both", parallel_marks=1, seg_id="seg_parallel_bot"),
                make_segment(p_l, q_l, seg_id="seg_side_pq"),
                make_segment(p_l, r_l, seg_id="seg_side_pr"),
            ]
            polygons = [make_polygon([p_l, q_l, r_l], fill="rgba(59, 130, 246, 0.07)")]
            angles = [
                make_angle(
                    p_l, a_l, q_l, radius=22.0, label=format_sa_angle_label(ang_a, 0), angle_id="ang_alt"
                ),
                make_angle(
                    r_l, p_l, q_l, arc_count=2, radius=22.0, label=format_sa_angle_label(ang_b, 0), angle_id="ang_base"
                ),
                make_angle(
                    p_l, q_l, r_l, radius=22.0, label=var, highlight=True, angle_id="ang_unknown"
                ),
            ]
            raw = build_diagram_spec(
                alt_text=f"Triangle {p_l}{q_l}{r_l} between parallel lines {a_l}{b_l} and {c_l}{d_l} with angles {ang_a}°, {ang_b}°, and {var}.",
                points=points,
                segments=segments,
                polygons=polygons,
                angles=angles,
            )
            return transform_diagram_spec(raw, rotation_deg=rot_deg, flip_x=flip_x, flip_y=flip_y, margin=22.0)

        # converse_prove_parallel_or_line_mcq
        variant = int(params["variant"])
        ang_a, ang_b = int(params["a"]), int(params["b"])
        if variant in (0, 1):
            a_l, b_l, c_l, d_l = params["a_l"], params["b_l"], params["c_l"], params["d_l"]
            e_l, f_l, p_l, q_l = params["e_l"], params["f_l"], params["p_l"], params["q_l"]
            p_pt = (200.0, 88.0)
            trans_dir = point_on_ray((0.0, 0.0), float(ang_a), 1.0)
            q_pt = vec_add(p_pt, vec_scale(trans_dir, 96.0))
            a_pt = point_on_ray(p_pt, 180.0, 108.0)
            b_pt = point_on_ray(p_pt, 0.0, 114.0)
            # Ray Q->P is at angle (ang_a + 180). For interior angle PQD = ang_b on right side,
            # ray Q->D sits at angle (ang_a + 180) + ang_b in SVG coords (clockwise from QP to QD).
            # Check: when ang_a + ang_b = 180, (ang_a + 180) + ang_b = 360 = 0 deg (parallel to PB!).
            qd_dir_deg = (float(ang_a) + 180.0 + float(ang_b)) % 360.0
            d_pt = point_on_ray(q_pt, qd_dir_deg, 114.0)
            c_pt = point_on_ray(q_pt, (qd_dir_deg + 180.0) % 360.0, 108.0)
            e_pt = vec_sub(p_pt, vec_scale(trans_dir, 36.0))
            f_pt = vec_add(q_pt, vec_scale(trans_dir, 36.0))

            points = {
                a_l: make_point(*a_pt, a_l, show_dot=False),
                b_l: make_point(*b_pt, b_l, show_dot=False),
                c_l: make_point(*c_pt, c_l, show_dot=False),
                d_l: make_point(*d_pt, d_l, show_dot=False),
                e_l: make_point(*e_pt, e_l, show_dot=False),
                f_l: make_point(*f_pt, f_l, show_dot=False),
                p_l: make_point(*p_pt, p_l, show_dot=True),
                q_l: make_point(*q_pt, q_l, show_dot=True),
            }
            # No parallel chevrons: learner tests whether AB // CD holds!
            segments = [
                make_segment(a_l, b_l, arrows="both", seg_id="seg_line_1"),
                make_segment(c_l, d_l, arrows="both", seg_id="seg_line_2"),
                make_segment(e_l, f_l, arrows="both", seg_id="seg_transversal"),
            ]
            angles = [
                make_angle(
                    p_l, b_l, q_l, radius=24.0, label=format_sa_angle_label(ang_a, 0), angle_id="ang_1"
                ),
                make_angle(
                    q_l, d_l, p_l, arc_count=2, radius=24.0, label=format_sa_angle_label(ang_b, 0), angle_id="ang_2"
                ),
            ]
            raw = build_diagram_spec(
                alt_text=f"Lines {a_l}{b_l} and {c_l}{d_l} cut by transversal {e_l}{f_l} with co-interior angles {ang_a}° and {ang_b}°.",
                points=points,
                segments=segments,
                angles=angles,
            )
            return transform_diagram_spec(raw, rotation_deg=rot_deg, flip_x=flip_x, flip_y=flip_y, margin=22.0)

        # Adjacent rays K-M-L with M-N
        k_l, m_l, l_l, n_l = params["k_l"], params["m_l"], params["l_l"], params["n_l"]
        m_pt = (210.0, 155.0)
        k_pt = point_on_ray(m_pt, 180.0, 118.0)
        n_pt = point_on_ray(m_pt, 180.0 + float(ang_a), 112.0)
        l_pt = point_on_ray(m_pt, 180.0 + float(ang_a + ang_b), 118.0)
        points = {
            k_l: make_point(*k_pt, k_l, show_dot=False),
            m_l: make_point(*m_pt, m_l, show_dot=True),
            l_l: make_point(*l_pt, l_l, show_dot=False),
            n_l: make_point(*n_pt, n_l, show_dot=False),
        }
        segments = [
            make_segment(m_l, k_l, arrows="end", seg_id="seg_ray_1"),
            make_segment(m_l, l_l, arrows="end", seg_id="seg_ray_2"),
            make_segment(m_l, n_l, arrows="end", seg_id="seg_ray_mid"),
        ]
        angles = [
            make_angle(
                m_l, k_l, n_l, radius=24.0, label=format_sa_angle_label(ang_a, 0), angle_id="ang_1"
            ),
            make_angle(
                m_l, n_l, l_l, arc_count=2, radius=24.0, label=format_sa_angle_label(ang_b, 0), angle_id="ang_2"
            ),
        ]
        raw = build_diagram_spec(
            alt_text=f"Rays {m_l}{k_l}, {m_l}{n_l}, and {m_l}{l_l} meeting at {m_l} with adjacent angles {ang_a}° and {ang_b}°.",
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
    """Render prompt, canonical answers, diagram_spec, statement_reason_spec, steps, MC, traps, socratic."""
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
        sr_spec = StatementReasonSpec(
            mode="single_step_reason",
            reason_bank=bank,
            rows=[
                StatementReasonRowPrompt(
                    row_id="r1",
                    statement_prefix_latex=f"${var} =$",
                    statement_placeholder="Angle in degrees",
                    unit_suffix="°",
                )
            ],
        )
        mc_options, correct_opt = build_mc_options(
            f"{x_val}^\\circ",
            [f"{360 - a}^\\circ", f"{a}^\\circ", f"{abs(90 - a)}^\\circ", f"{x_val + 10}^\\circ"],
            rng,
            wrap_math=True,
        )
        misconceptions = {
            f"{360 - a} | {reason}": "Angles on a straight line add up to $180^\\circ$, not $360^\\circ$.",
            f"{a} | {reason}": "Adjacent angles on a straight line are supplementary, not equal.",
        }
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex=f"Step 1: Adjacent angles on straight line ${p_l}{q_l}{r_l}$ add up to $180^\\circ$. Set up ${var} + {a}^\\circ = 180^\\circ$.",
                expected_sub_answer_exprs=[f"{var} + {a} = 180"],
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex=f"Step 2: Subtract ${a}^\\circ$ from $180^\\circ$ and choose the reason $\\angle\\text{{s on a str. line}}$.",
                expected_sub_answer_exprs=[f"{x_val} | {reason}"],
            ),
        ]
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
        }

    if task_id == "vert_opp_angles_sr":
        p_l, q_l, r_l, s_l, o_l = (
            params["p_l"],
            params["q_l"],
            params["r_l"],
            params["s_l"],
            params["o_l"],
        )
        var, a = params["unknown_var"], int(params["a"])
        reason = "vert. opp. ∠s"
        prompt = (
            f"Straight lines ${p_l}{q_l}$ and ${r_l}{s_l}$ cross at ${o_l}$, with "
            f"$\\angle {p_l}{o_l}{r_l}$ measuring ${a}^\\circ$. Find ${var} = \\angle {q_l}{o_l}{s_l}$ "
            "and select the SA CAPS reason."
        )
        steps = [
            f"${var} = {a}^\\circ \\quad (\\text{{vert. opp. }}\\angle\\text{{s}})$",
        ]
        bank = _build_reason_bank(
            reason,
            ("∠s on a str. line", "adj. compl. ∠s", "∠s around a pt", "sum of ∠s in △"),
            rng,
        )
        sr_spec = StatementReasonSpec(
            mode="single_step_reason",
            reason_bank=bank,
            rows=[
                StatementReasonRowPrompt(
                    row_id="r1",
                    statement_prefix_latex=f"${var} =$",
                    statement_placeholder="Angle in degrees",
                    unit_suffix="°",
                )
            ],
        )
        mc_options, correct_opt = build_mc_options(
            f"{a}^\\circ",
            [f"{180 - a}^\\circ", f"{360 - a}^\\circ", f"{abs(90 - a)}^\\circ", f"{a + 12}^\\circ"],
            rng,
            wrap_math=True,
        )
        misconceptions = {
            f"{180 - a} | {reason}": "Vertically opposite angles are equal — do not subtract from $180^\\circ$.",
            f"{360 - a} | {reason}": "Vertically opposite angles directly across an intersection are equal.",
        }
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex=f"Step 1: Notice $\\angle {p_l}{o_l}{r_l}$ and $\\angle {q_l}{o_l}{s_l}$ sit directly opposite each other at ${o_l}$.",
                expected_sub_answer_exprs=[str(a)],
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex=f"Step 2: State ${var} = {a}^\\circ$ with the SA CAPS reason $\\text{{vert. opp. }}\\angle\\text{{s}}$.",
                expected_sub_answer_exprs=[f"{a} | {reason}"],
            ),
        ]
        return {
            "prompt": prompt,
            "target_list": [f"{a} | {reason}"],
            "steps": steps,
            "diagram": diagram,
            "sr_spec": sr_spec,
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
            f"${a}^\\circ + {b}^\\circ + {c}^\\circ = {known_sum}^\\circ$",
            f"${var} + {known_sum}^\\circ = 360^\\circ \\quad (\\angle\\text{{s around a pt}})$",
            f"${var} = {x_val}^\\circ$",
        ]
        bank = _build_reason_bank(
            reason,
            ("∠s on a str. line", "vert. opp. ∠s", "adj. compl. ∠s", "sum of ∠s in △"),
            rng,
        )
        sr_spec = StatementReasonSpec(
            mode="single_step_reason",
            reason_bank=bank,
            rows=[
                StatementReasonRowPrompt(
                    row_id="r1",
                    statement_prefix_latex=f"${var} =$",
                    statement_placeholder="Angle in degrees",
                    unit_suffix="°",
                )
            ],
        )
        trap_180 = abs(180 - known_sum)
        mc_options, correct_opt = build_mc_options(
            f"{x_val}^\\circ",
            [f"{trap_180}^\\circ", f"{known_sum}^\\circ", f"{x_val + 14}^\\circ", f"{x_val - 10}^\\circ"],
            rng,
            wrap_math=True,
        )
        misconceptions = {
            f"{trap_180} | {reason}": "A full revolution around a point is $360^\\circ$, not $180^\\circ$.",
            f"{known_sum} | {reason}": f"Subtract the sum ${known_sum}^\\circ$ from $360^\\circ$ to find ${var}$.",
        }
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex=f"Step 1: Add the three given angles: ${a}^\\circ + {b}^\\circ + {c}^\\circ$.",
                expected_sub_answer_exprs=[str(known_sum)],
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex=f"Step 2: Subtract ${known_sum}^\\circ$ from $360^\\circ$ using $\\angle\\text{{s around a pt}}$.",
                expected_sub_answer_exprs=[f"{x_val} | {reason}"],
            ),
        ]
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
        }

    if task_id == "complementary_right_angle_calc":
        p_l, o_l, q_l, r_l = params["p_l"], params["o_l"], params["q_l"], params["r_l"]
        var, a, x_val = params["unknown_var"], int(params["a"]), int(params["x_val"])
        prompt = (
            f"Right angle $\\angle {p_l}{o_l}{r_l}$ ($90^\\circ$) is split into "
            f"$\\angle {p_l}{o_l}{q_l}$ of ${a}^\\circ$ and $\\angle {q_l}{o_l}{r_l}$ of ${var}$. "
            f"Calculate ${var}$ (in degrees)."
        )
        steps = [
            f"${var} + {a}^\\circ = 90^\\circ \\quad (\\text{{adj. compl. }}\\angle\\text{{s}})$",
            f"${var} = 90^\\circ - {a}^\\circ$",
            f"${var} = {x_val}^\\circ$",
        ]
        mc_options, correct_opt = build_mc_options(
            f"{x_val}^\\circ",
            [f"{180 - a}^\\circ", f"{a}^\\circ", f"{90 + a}^\\circ", f"{x_val + 6}^\\circ"],
            rng,
            wrap_math=True,
        )
        misconceptions = {
            str(180 - a): "Adjacent complementary angles inside a right angle add up to $90^\\circ$, not $180^\\circ$.",
            str(a): "The two adjacent angles inside the $90^\\circ$ right angle are not necessarily equal; subtract from $90^\\circ$.",
        }
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex=f"Step 1: Since $\\angle {p_l}{o_l}{r_l} = 90^\\circ$, write ${var} + {a} = 90$ ($\\text{{adj. compl. }}\\angle\\text{{s}}$).",
                expected_sub_answer_exprs=[f"{var} + {a} = 90"],
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex=f"Step 2: Calculate $90 - {a}$ to find ${var}$.",
                expected_sub_answer_exprs=[str(x_val)],
            ),
        ]
        return {
            "prompt": prompt,
            "target_list": [str(x_val)],
            "steps": steps,
            "diagram": diagram,
            "sr_spec": None,
            "mc_options": mc_options,
            "correct_opt": correct_opt,
            "misconceptions": misconceptions,
            "socratic": socratic,
        }

    if task_id in ("parallel_corr_numeric_sr", "parallel_alt_numeric_sr", "parallel_coint_numeric_sr"):
        l1, l2, tr = params["line1"], params["line2"], params["trans"]
        var, a, x_val = params["unknown_var"], int(params["a"]), int(params["x_val"])
        corr_r = format_parallel_reason("corr", l1, l2)
        alt_r = format_parallel_reason("alt", l1, l2)
        coint_r = format_parallel_reason("co-int", l1, l2)
        if task_id == "parallel_corr_numeric_sr":
            reason = corr_r
            role_word = "corresponding"
            prep_word = "to"
            steps = [f"${var} = {a}^\\circ \\quad (\\text{{corr. }}\\angle\\text{{s; }}{l1}\\parallel {l2})$"]
            misc_1 = (
                f"{180 - a} | {reason}",
                "Corresponding angles (F-shape) between parallel lines are equal — do not subtract from $180^\\circ$.",
            )
            misc_2 = (
                f"{a + 10} | {reason}",
                f"Corresponding angles on ${l1} \\parallel {l2}$ have the exact same measure.",
            )
        elif task_id == "parallel_alt_numeric_sr":
            reason = alt_r
            role_word = "alternate"
            prep_word = "to"
            steps = [f"${var} = {a}^\\circ \\quad (\\text{{alt. }}\\angle\\text{{s; }}{l1}\\parallel {l2})$"]
            misc_1 = (
                f"{180 - a} | {reason}",
                "Alternate angles (Z-shape) between parallel lines are equal — do not subtract from $180^\\circ$.",
            )
            misc_2 = (
                f"{a + 10} | {reason}",
                f"Alternate angles between ${l1} \\parallel {l2}$ are equal.",
            )
        else:
            reason = coint_r
            role_word = "co-interior"
            prep_word = "with"
            steps = [
                f"${var} + {a}^\\circ = 180^\\circ \\quad (\\text{{co-int. }}\\angle\\text{{s; }}{l1}\\parallel {l2})$",
                f"${var} = 180^\\circ - {a}^\\circ$",
                f"${var} = {x_val}^\\circ$",
            ]
            misc_1 = (
                f"{a} | {reason}",
                "Co-interior angles (U-shape) add up to $180^\\circ$ rather than being equal.",
            )
            misc_2 = (
                f"{360 - a} | {reason}",
                "Co-interior angles between parallel lines sum to $180^\\circ$, not $360^\\circ$.",
            )

        prompt = (
            f"Lines ${l1} \\parallel {l2}$ are cut by transversal ${tr}$. "
            f"Find the {role_word} angle ${var}$ {prep_word} ${a}^\\circ$ and select the SA CAPS reason."
        )
        bank = _build_reason_bank(
            reason,
            (corr_r, alt_r, coint_r, "vert. opp. ∠s", "∠s on a str. line"),
            rng,
        )
        sr_spec = StatementReasonSpec(
            mode="single_step_reason",
            reason_bank=bank,
            rows=[
                StatementReasonRowPrompt(
                    row_id="r1",
                    statement_prefix_latex=f"${var} =$",
                    statement_placeholder="Angle in degrees",
                    unit_suffix="°",
                )
            ],
        )
        mc_options, correct_opt = build_mc_options(
            f"{x_val}^\\circ",
            [f"{180 - x_val}^\\circ", f"{360 - a}^\\circ", f"{x_val + 12}^\\circ", f"{abs(90 - a)}^\\circ"],
            rng,
            wrap_math=True,
        )
        misconceptions = {misc_1[0]: misc_1[1], misc_2[0]: misc_2[1]}
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex=(
                    f"Step 1: Identify the parallel-line angle relationship between ${l1} \\parallel {l2}$."
                ),
                expected_sub_answer_exprs=[str(x_val)],
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex=f"Step 2: Give ${var} = {x_val}^\\circ$ with the SA CAPS reason naming ${l1} \\parallel {l2}$.",
                expected_sub_answer_exprs=[f"{x_val} | {reason}"],
            ),
        ]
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
        }

    if task_id == "parallel_algebraic_coint_sr":
        l1, l2 = params["line1"], params["line2"]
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
        corr_r = format_parallel_reason("corr", l1, l2)
        alt_r = format_parallel_reason("alt", l1, l2)
        coint_r = format_parallel_reason("co-int", l1, l2)
        prompt = (
            f"Lines ${l1} \\parallel {l2}$ have co-interior angles ${e1}$ and ${e2}$. "
            f"Solve for ${var}$ and select the SA CAPS reason."
        )
        steps = [
            f"${e1} + {e2} = 180^\\circ \\ (\\text{{co-int. }}\\angle\\text{{s; }}{l1}\\parallel {l2})$",
            f"${sum_a}{var} {_fmt_const_deg(sum_b)} = 180^\\circ$",
            f"${sum_a}{var} = {rhs_val}^\\circ$",
            f"${var} = {x_val}^\\circ$",
        ]
        bank = _build_reason_bank(
            coint_r,
            (corr_r, alt_r, "vert. opp. ∠s", "∠s on a str. line"),
            rng,
        )
        sr_spec = StatementReasonSpec(
            mode="single_step_reason",
            reason_bank=bank,
            rows=[
                StatementReasonRowPrompt(
                    row_id="r1",
                    statement_prefix_latex=f"${var} =$",
                    statement_placeholder="Value in degrees",
                    unit_suffix="°",
                )
            ],
        )
        wrong_eq = (b2 - b1) // (a1 - a2) if (b2 - b1) % (a1 - a2) == 0 else x_val + 8
        if wrong_eq == x_val:
            wrong_eq = x_val + 8
        mc_options, correct_opt = build_mc_options(
            f"{x_val}^\\circ",
            [f"{wrong_eq}^\\circ", f"{x_val + 6}^\\circ", f"{x_val - 4}^\\circ", f"{rhs_val}^\\circ"],
            rng,
            wrap_math=True,
        )
        misconceptions = {
            f"{wrong_eq} | {coint_r}": "Co-interior angles sum to $180^\\circ$; do not set the two expressions equal.",
            f"{rhs_val} | {coint_r}": f"Remember to divide both sides of ${sum_a}{var} = {rhs_val}^\\circ$ by ${sum_a}$.",
        }
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex=f"Step 1: Add both co-interior angles to $180^\\circ$ and collect like terms to get ${sum_a}{var} = {rhs_val}$.",
                expected_sub_answer_exprs=[f"{sum_a}{var} = {rhs_val}"],
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex=f"Step 2: Divide ${rhs_val}$ by ${sum_a}$ and select the co-interior reason for ${l1} \\parallel {l2}$.",
                expected_sub_answer_exprs=[f"{x_val} | {coint_r}"],
            ),
        ]
        return {
            "prompt": prompt,
            "target_list": [f"{x_val} | {coint_r}"],
            "steps": steps,
            "diagram": diagram,
            "sr_spec": sr_spec,
            "mc_options": mc_options,
            "correct_opt": correct_opt,
            "misconceptions": misconceptions,
            "socratic": socratic,
        }

    if task_id == "parallel_algebraic_alt_sr":
        l1, l2 = params["line1"], params["line2"]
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
        diff_str = var if diff == 1 else f"{diff}{var}"
        corr_r = format_parallel_reason("corr", l1, l2)
        alt_r = format_parallel_reason("alt", l1, l2)
        coint_r = format_parallel_reason("co-int", l1, l2)
        prompt = (
            f"Lines ${l1} \\parallel {l2}$ have alternate angles ${e1}$ and ${e2}$. "
            f"Solve for ${var}$ and select the SA CAPS reason."
        )
        steps = [
            f"${e1} = {e2} \\quad (\\text{{alt. }}\\angle\\text{{s; }}{l1}\\parallel {l2})$",
            f"${diff_str} = {rhs_val}^\\circ$",
            f"${var} = {x_val}^\\circ$",
        ]
        bank = _build_reason_bank(
            alt_r,
            (corr_r, coint_r, "vert. opp. ∠s", "∠s on a str. line"),
            rng,
        )
        sr_spec = StatementReasonSpec(
            mode="single_step_reason",
            reason_bank=bank,
            rows=[
                StatementReasonRowPrompt(
                    row_id="r1",
                    statement_prefix_latex=f"${var} =$",
                    statement_placeholder="Value in degrees",
                    unit_suffix="°",
                )
            ],
        )
        sign_trap = abs(b2 + b1) // diff if abs(b2 + b1) % diff == 0 else x_val + 8
        if sign_trap == x_val:
            sign_trap = x_val + 8
        mc_options, correct_opt = build_mc_options(
            f"{x_val}^\\circ",
            [f"{sign_trap}^\\circ", f"{x_val + 5}^\\circ", f"{x_val - 4}^\\circ", f"{int(params['ang'])}^\\circ"],
            rng,
            wrap_math=True,
        )
        misconceptions = {
            f"{sign_trap} | {alt_r}": "Check your balancing sign when moving the constant across the equals sign.",
            f"{int(params['ang'])} | {alt_r}": f"You found the angle size; the question asks for the value of ${var}$.",
        }
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex=f"Step 1: Set the alternate angles equal: ${e1} = {e2}$, then group ${var}$-terms on the LHS.",
                expected_sub_answer_exprs=[f"{diff_str} = {rhs_val}"],
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex=f"Step 2: Solve for ${var}$ and select the alternate-angles reason naming ${l1} \\parallel {l2}$.",
                expected_sub_answer_exprs=[f"{x_val} | {alt_r}"],
            ),
        ]
        return {
            "prompt": prompt,
            "target_list": [f"{x_val} | {alt_r}"],
            "steps": steps,
            "diagram": diagram,
            "sr_spec": sr_spec,
            "mc_options": mc_options,
            "correct_opt": correct_opt,
            "misconceptions": misconceptions,
            "socratic": socratic,
        }

    if task_id == "parallel_zigzag_crook_calc":
        a_l, b_l, c_l, d_l = params["a_l"], params["b_l"], params["c_l"], params["d_l"]
        p_l, g_l, q_l = params["p_l"], params["g_l"], params["q_l"]
        var, a, b, x_val = params["unknown_var"], int(params["a"]), int(params["b"]), int(params["x_val"])
        prompt = (
            f"Lines ${a_l}{b_l} \\parallel {c_l}{d_l}$ meet a crook at ${g_l}$ with "
            f"$\\angle {b_l}{p_l}{g_l}$ of ${a}^\\circ$ and $\\angle {d_l}{q_l}{g_l}$ of ${b}^\\circ$. "
            f"Calculate ${var} = \\angle {p_l}{g_l}{q_l}$ (in degrees)."
        )
        steps = [
            f"Draw an auxiliary line parallel to ${a_l}{b_l}$ and ${c_l}{d_l}$ through ${g_l}$:",
            f"Upper alternate angle at ${g_l}$ equals ${a}^\\circ$ ($\\text{{alt. }}\\angle\\text{{s}}$).",
            f"Lower alternate angle at ${g_l}$ equals ${b}^\\circ$ ($\\text{{alt. }}\\angle\\text{{s}}$).",
            f"${var} = {a}^\\circ + {b}^\\circ$",
            f"${var} = {x_val}^\\circ$",
        ]
        mc_options, correct_opt = build_mc_options(
            f"{x_val}^\\circ",
            [f"{abs(a - b)}^\\circ", f"{180 - x_val}^\\circ", f"{360 - x_val}^\\circ", f"{x_val + 10}^\\circ"],
            rng,
            wrap_math=True,
        )
        misconceptions = {
            str(abs(a - b)): "Add the two alternate angles formed by the auxiliary line through the crook instead of subtracting.",
            str(180 - x_val): f"The bend angle ${var}$ at ${g_l}$ equals the sum ${a}^\\circ + {b}^\\circ$, not $180^\\circ - ({a}^\\circ + {b}^\\circ)$.",
        }
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex=f"Step 1: Imagine a parallel line through ${g_l}$. It splits ${var}$ into two alternate angles of ${a}^\\circ$ and ${b}^\\circ$.",
                expected_sub_answer_exprs=[f"{a} + {b}"],
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex=f"Step 2: Add ${a}^\\circ + {b}^\\circ$ to calculate ${var}$.",
                expected_sub_answer_exprs=[str(x_val)],
            ),
        ]
        return {
            "prompt": prompt,
            "target_list": [str(x_val)],
            "steps": steps,
            "diagram": diagram,
            "sr_spec": None,
            "mc_options": mc_options,
            "correct_opt": correct_opt,
            "misconceptions": misconceptions,
            "socratic": socratic,
        }

    if task_id == "parallel_triangle_between_calc":
        a_l, b_l, c_l, d_l = params["a_l"], params["b_l"], params["c_l"], params["d_l"]
        p_l, q_l, r_l = params["p_l"], params["q_l"], params["r_l"]
        var = params["unknown_var"]
        a, b, ab_sum, x_val = (
            int(params["a"]),
            int(params["b"]),
            int(params["ab_sum"]),
            int(params["x_val"]),
        )
        prompt = (
            f"Triangle ${p_l}{q_l}{r_l}$ sits between ${a_l}{b_l} \\parallel {c_l}{d_l}$ with "
            f"$\\angle {a_l}{p_l}{q_l}$ of ${a}^\\circ$ and $\\angle {p_l}{r_l}{q_l}$ of ${b}^\\circ$. "
            f"Calculate ${var} = \\angle {q_l}{p_l}{r_l}$ (in degrees)."
        )
        steps = [
            f"$\\angle {p_l}{q_l}{r_l} = {a}^\\circ \\quad (\\text{{alt. }}\\angle\\text{{s; }}{a_l}{b_l}\\parallel {c_l}{d_l})$",
            f"${var} + {a}^\\circ + {b}^\\circ = 180^\\circ \\quad (\\text{{sum of }}\\angle\\text{{s in }}\\triangle)$",
            f"${var} + {ab_sum}^\\circ = 180^\\circ$",
            f"${var} = {x_val}^\\circ$",
        ]
        mc_options, correct_opt = build_mc_options(
            f"{x_val}^\\circ",
            [f"{ab_sum}^\\circ", f"{abs(a - b)}^\\circ", f"{180 - a}^\\circ", f"{x_val + 8}^\\circ"],
            rng,
            wrap_math=True,
        )
        misconceptions = {
            str(ab_sum): "Subtract the sum of the two base angles from $180^\\circ$ to find the third angle of the triangle.",
            str(180 - a): f"Include both ${a}^\\circ$ and ${b}^\\circ$ in the interior angle sum of $\\triangle {p_l}{q_l}{r_l}$.",
        }
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex=f"Step 1: Use alternate angles between ${a_l}{b_l} \\parallel {c_l}{d_l}$ to find $\\angle {p_l}{q_l}{r_l} = {a}^\\circ$, then set up ${var} + {ab_sum} = 180$.",
                expected_sub_answer_exprs=[f"{var} + {ab_sum} = 180"],
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex=f"Step 2: Subtract ${ab_sum}^\\circ$ from $180^\\circ$ ($\\text{{sum of }}\\angle\\text{{s in }}\\triangle$) to get ${var}$.",
                expected_sub_answer_exprs=[str(x_val)],
            ),
        ]
        return {
            "prompt": prompt,
            "target_list": [str(x_val)],
            "steps": steps,
            "diagram": diagram,
            "sr_spec": None,
            "mc_options": mc_options,
            "correct_opt": correct_opt,
            "misconceptions": misconceptions,
            "socratic": socratic,
        }

    # converse_prove_parallel_or_line_mcq
    variant = int(params["variant"])
    a, b, total = int(params["a"]), int(params["b"]), int(params["total"])
    all_opts = [
        "Yes, co-int. ∠s add up to 180°",
        "No, co-int. ∠s do not add up to 180°",
        "Yes, adj. ∠s add up to 180°",
        "No, adj. ∠s do not add up to 180°",
    ]
    correct_text = all_opts[variant]
    distractors = [opt for idx, opt in enumerate(all_opts) if idx != variant]
    if variant in (0, 1):
        l1, l2 = params["line1"], params["line2"]
        prompt = (
            f"Lines ${l1}$ and ${l2}$ have co-interior angles of ${a}^\\circ$ and ${b}^\\circ$. "
            f"Is ${l1} \\parallel {l2}$? Select the correct conclusion with reason."
        )
        conclusion = (
            f"Therefore ${l1} \\parallel {l2}$ because co-interior angles are supplementary."
            if variant == 0
            else f"Therefore ${l1}$ is not parallel to ${l2}$ because the sum is ${total}^\\circ \\ne 180^\\circ$."
        )
    else:
        k_l, m_l, l_l, n_l = params["k_l"], params["m_l"], params["l_l"], params["n_l"]
        prompt = (
            f"Adjacent angles $\\angle {k_l}{m_l}{n_l}$ and $\\angle {l_l}{m_l}{n_l}$ at ${m_l}$ "
            f"measure ${a}^\\circ$ and ${b}^\\circ$. Is ${k_l}{m_l}{l_l}$ a straight line? "
            "Select the correct conclusion with reason."
        )
        conclusion = (
            f"Therefore ${k_l}{m_l}{l_l}$ is a straight line because adjacent angles sum to $180^\\circ$."
            if variant == 2
            else f"Therefore ${k_l}{m_l}{l_l}$ is not a straight line because the sum is ${total}^\\circ \\ne 180^\\circ$."
        )
    steps = [
        "Add the two given angles:",
        f"${a}^\\circ + {b}^\\circ = {total}^\\circ$",
        conclusion,
    ]
    mc_options, correct_opt = build_mc_options(correct_text, distractors, rng, wrap_math=False)
    misconceptions = {
        distractors[0]: f"Check the angle sum: ${a}^\\circ + {b}^\\circ = {total}^\\circ$. Compare it directly to $180^\\circ$.",
        distractors[1]: "Match your reason to the diagram: use co-interior angles for two lines, or adjacent angles for a straight line.",
    }
    socratic = [
        SocraticStepServerOnly(
            step_index=0,
            hint_sa_latex=f"Step 1: Add the two given angles: ${a}^\\circ + {b}^\\circ$.",
            expected_sub_answer_exprs=[str(total)],
        ),
        SocraticStepServerOnly(
            step_index=1,
            hint_sa_latex=f"Step 2: Compare ${total}^\\circ$ with $180^\\circ$ and choose the matching Yes/No conclusion.",
            expected_sub_answer_exprs=[correct_text],
        ),
    ]
    return {
        "prompt": prompt,
        "target_list": [correct_text],
        "steps": steps,
        "diagram": diagram,
        "sr_spec": None,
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
    if task_id in ("vert_opp_angles_sr", "parallel_corr_numeric_sr", "parallel_alt_numeric_sr"):
        base_a = int(we_params["a"])
        # Keep drawn angle (base_a + we_offset) cleanly in [48, 76] or [104, 132]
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
            faded_step_prompt_latex=f"${var} = \\square$",
            faded_step_canonical_answer=str(x_val),
            notebook_title=spec_title,
            diagram_spec=diagram,
        )

    if task_id == "vert_opp_angles_sr":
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
            faded_step_prompt_latex=f"${var} = \\square$",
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
            faded_step_prompt_latex=f"${var} = \\square$",
            faded_step_canonical_answer=str(x_val),
            notebook_title=spec_title,
            diagram_spec=diagram,
        )

    if task_id == "complementary_right_angle_calc":
        p_l, o_l, q_l, r_l = we_params["p_l"], we_params["o_l"], we_params["q_l"], we_params["r_l"]
        var, a, x_val = we_params["unknown_var"], int(we_params["a"]), int(we_params["x_val"])
        return build_geometry_worked_example(
            rule_summary_sa_latex=_RULE_SUMMARY,
            example_prompt_sa_latex=(
                f"Right angle $\\angle {p_l}{o_l}{r_l}$ ($90^\\circ$) is split into "
                f"$\\angle {p_l}{o_l}{q_l}$ of ${a}^\\circ$ and $\\angle {q_l}{o_l}{r_l}$ of ${var}$. "
                f"Calculate ${var}$ (in degrees)."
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
            faded_step_prompt_latex=f"${var} = \\square$",
            faded_step_canonical_answer=str(x_val),
            notebook_title=spec_title,
            diagram_spec=diagram,
        )

    if task_id in ("parallel_corr_numeric_sr", "parallel_alt_numeric_sr"):
        l1, l2, tr = we_params["line1"], we_params["line2"], we_params["trans"]
        var, a = we_params["unknown_var"], int(we_params["a"])
        given_tot = a + we_offset
        if task_id == "parallel_corr_numeric_sr":
            r_tex = f"corr. $\\angle$s; ${l1} \\parallel {l2}$"
            role = "corresponding"
            lbl_step = "Corresponding angles between parallel lines are equal"
        else:
            r_tex = f"alt. $\\angle$s; ${l1} \\parallel {l2}$"
            role = "alternate"
            lbl_step = "Alternate angles between parallel lines are equal"
        return build_geometry_worked_example(
            rule_summary_sa_latex=_RULE_SUMMARY,
            example_prompt_sa_latex=(
                f"Lines ${l1} \\parallel {l2}$ are cut by transversal ${tr}$. "
                f"A pair of {role} angles measure ${given_tot}^\\circ$ and ${var} + {we_offset}^\\circ$. "
                f"Find ${var}$ with reason."
            ),
            solution_steps=[
                f"${var} + {we_offset}^\\circ = {given_tot}^\\circ$ ({r_tex})",
                f"${var} = {given_tot} - {we_offset}$",
            ],
            step_labels=[lbl_step, "Subtract to solve for the unknown"],
            step_highlight_ids=[
                ["seg_parallel_1", "seg_parallel_2", "ang_1", "ang_2"],
                ["ang_2", "seg_transversal"],
            ],
            faded_step_prompt_latex=f"${var} = \\square$",
            faded_step_canonical_answer=str(a),
            notebook_title=spec_title,
            diagram_spec=diagram,
        )

    if task_id == "parallel_coint_numeric_sr":
        l1, l2, tr = we_params["line1"], we_params["line2"], we_params["trans"]
        var, a, x_val = we_params["unknown_var"], int(we_params["a"]), int(we_params["x_val"])
        return build_geometry_worked_example(
            rule_summary_sa_latex=_RULE_SUMMARY,
            example_prompt_sa_latex=(
                f"Lines ${l1} \\parallel {l2}$ are cut by transversal ${tr}$. "
                f"Find the co-interior angle ${var}$ with ${a}^\\circ$ and select the SA CAPS reason."
            ),
            solution_steps=[
                f"${var} + {a}^\\circ = 180^\\circ$ (co-int. $\\angle$s; ${l1} \\parallel {l2}$)",
                f"${var} = 180 - {a}$",
            ],
            step_labels=[
                "Co-interior angles between parallel lines sum to 180°",
                "Subtract the given angle from 180°",
            ],
            step_highlight_ids=[
                ["seg_parallel_1", "seg_parallel_2", "ang_1", "ang_2"],
                ["ang_2", "seg_transversal"],
            ],
            faded_step_prompt_latex=f"${var} = \\square$",
            faded_step_canonical_answer=str(x_val),
            notebook_title=spec_title,
            diagram_spec=diagram,
        )

    if task_id == "parallel_algebraic_coint_sr":
        l1, l2 = we_params["line1"], we_params["line2"]
        var = we_params["unknown_var"]
        a1, a2, b1, b2 = (
            int(we_params["a1"]),
            int(we_params["a2"]),
            int(we_params["b1"]),
            int(we_params["b2"]),
        )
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
                f"Lines ${l1} \\parallel {l2}$ have co-interior angles ${e1}$ and ${e2}$. "
                f"Solve for ${var}$ and select the SA CAPS reason."
            ),
            solution_steps=[
                f"${e1} + {e2} = 180^\\circ$ (co-int. $\\angle$s; ${l1} \\parallel {l2}$)",
                f"${sum_a}{var} {_fmt_const_deg(sum_b)} = 180^\\circ$",
                f"${sum_a}{var} = {rhs_val}$",
            ],
            step_labels=[
                "Sum co-interior angles to 180°",
                "Collect like terms on the LHS",
                "Isolate the variable term",
            ],
            step_highlight_ids=[
                ["seg_parallel_1", "seg_parallel_2", "ang_1", "ang_2"],
                ["ang_1", "ang_2"],
                ["ang_2"],
            ],
            faded_step_prompt_latex=f"${var} = \\square$",
            faded_step_canonical_answer=str(x_val),
            notebook_title=spec_title,
            diagram_spec=diagram,
        )

    if task_id == "parallel_algebraic_alt_sr":
        l1, l2 = we_params["line1"], we_params["line2"]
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
        if diff == 1:
            last_eq = f"${var} = {b2} - ({b1})$"
        else:
            last_eq = f"${diff}{var} = {rhs_val}$"
        return build_geometry_worked_example(
            rule_summary_sa_latex=_RULE_SUMMARY,
            example_prompt_sa_latex=(
                f"Lines ${l1} \\parallel {l2}$ have alternate angles ${e1}$ and ${e2}$. "
                f"Solve for ${var}$ and select the SA CAPS reason."
            ),
            solution_steps=[
                f"${e1} = {e2}$ (alt. $\\angle$s; ${l1} \\parallel {l2}$)",
                last_eq,
            ],
            step_labels=[
                "Set alternate angles equal",
                "Group variable terms and constants",
            ],
            step_highlight_ids=[
                ["seg_parallel_1", "seg_parallel_2", "ang_1", "ang_2"],
                ["ang_1", "ang_2"],
            ],
            faded_step_prompt_latex=f"${var} = \\square$",
            faded_step_canonical_answer=str(x_val),
            notebook_title=spec_title,
            diagram_spec=diagram,
        )

    if task_id == "parallel_zigzag_crook_calc":
        a_l, b_l, c_l, d_l = we_params["a_l"], we_params["b_l"], we_params["c_l"], we_params["d_l"]
        p_l, g_l, q_l = we_params["p_l"], we_params["g_l"], we_params["q_l"]
        var, a, b, x_val = (
            we_params["unknown_var"],
            int(we_params["a"]),
            int(we_params["b"]),
            int(we_params["x_val"]),
        )
        return build_geometry_worked_example(
            rule_summary_sa_latex=_RULE_SUMMARY,
            example_prompt_sa_latex=(
                f"Lines ${a_l}{b_l} \\parallel {c_l}{d_l}$ meet a crook at ${g_l}$ with "
                f"$\\angle {b_l}{p_l}{g_l}$ of ${a}^\\circ$ and $\\angle {d_l}{q_l}{g_l}$ of ${b}^\\circ$. "
                f"Calculate ${var} = \\angle {p_l}{g_l}{q_l}$ (in degrees)."
            ),
            solution_steps=[
                f"Draw an auxiliary parallel line through ${g_l}$ to split ${var}$ into alternate angles ${a}^\\circ$ and ${b}^\\circ$.",
                f"${var} = {a} + {b}$",
            ],
            step_labels=[
                "Split the crook with an auxiliary parallel line",
                "Add both alternate parts at the crook vertex",
            ],
            step_highlight_ids=[
                ["seg_parallel_top", "seg_parallel_bot", "ang_upper", "ang_lower"],
                ["ang_crook", g_l],
            ],
            faded_step_prompt_latex=f"${var} = \\square$",
            faded_step_canonical_answer=str(x_val),
            notebook_title=spec_title,
            diagram_spec=diagram,
        )

    if task_id == "parallel_triangle_between_calc":
        a_l, b_l, c_l, d_l = we_params["a_l"], we_params["b_l"], we_params["c_l"], we_params["d_l"]
        p_l, q_l, r_l = we_params["p_l"], we_params["q_l"], we_params["r_l"]
        var = we_params["unknown_var"]
        a, b, ab_sum, x_val = (
            int(we_params["a"]),
            int(we_params["b"]),
            int(we_params["ab_sum"]),
            int(we_params["x_val"]),
        )
        return build_geometry_worked_example(
            rule_summary_sa_latex=_RULE_SUMMARY,
            example_prompt_sa_latex=(
                f"Triangle ${p_l}{q_l}{r_l}$ sits between ${a_l}{b_l} \\parallel {c_l}{d_l}$ with "
                f"$\\angle {a_l}{p_l}{q_l}$ of ${a}^\\circ$ and $\\angle {p_l}{r_l}{q_l}$ of ${b}^\\circ$. "
                f"Calculate ${var} = \\angle {q_l}{p_l}{r_l}$ (in degrees)."
            ),
            solution_steps=[
                f"$\\angle {p_l}{q_l}{r_l} = {a}^\\circ$ (alt. $\\angle$s; ${a_l}{b_l} \\parallel {c_l}{d_l}$)",
                f"${var} + {a}^\\circ + {b}^\\circ = 180^\\circ$ (sum of $\\angle$s in $\\triangle$)",
                f"${var} = 180 - {ab_sum}$",
            ],
            step_labels=[
                "Find the base angle using alternate angles",
                "Apply interior angle sum of the triangle",
                "Subtract the known angles from 180°",
            ],
            step_highlight_ids=[
                ["seg_parallel_top", "seg_parallel_bot", "ang_alt"],
                ["ang_alt", "ang_base", "ang_unknown"],
                ["ang_unknown", p_l],
            ],
            faded_step_prompt_latex=f"${var} = \\square$",
            faded_step_canonical_answer=str(x_val),
            notebook_title=spec_title,
            diagram_spec=diagram,
        )

    # converse_prove_parallel_or_line_mcq
    variant = int(we_params["variant"])
    a, b, total = int(we_params["a"]), int(we_params["b"]), int(we_params["total"])
    if variant in (0, 1):
        l1, l2 = we_params["line1"], we_params["line2"]
        if variant == 0:
            we_var = _pick_safe_variable(
                random.Random(seed + 19),
                (we_params["a_l"], we_params["b_l"], we_params["c_l"], we_params["d_l"], we_params["e_l"], we_params["f_l"], we_params["p_l"], we_params["q_l"]),
            )
            return build_geometry_worked_example(
                rule_summary_sa_latex=_RULE_SUMMARY,
                example_prompt_sa_latex=(
                    f"Lines ${l1}$ and ${l2}$ have one co-interior angle of ${a}^\\circ$. "
                    f"Calculate the required co-interior angle ${we_var}$ so that ${l1} \\parallel {l2}$."
                ),
                solution_steps=[
                    f"For ${l1} \\parallel {l2}$, co-interior angles must add up to $180^\\circ$.",
                    f"${we_var} = 180 - {a}$",
                ],
                step_labels=[
                    "State the supplementary condition for parallel lines",
                    "Subtract the given angle from 180°",
                ],
                step_highlight_ids=[["seg_line_1", "seg_line_2", "ang_1"], ["ang_2"]],
                faded_step_prompt_latex=f"${we_var} = \\square$",
                faded_step_canonical_answer=str(180 - a),
                notebook_title=spec_title,
                diagram_spec=diagram,
            )
        return build_geometry_worked_example(
            rule_summary_sa_latex=_RULE_SUMMARY,
            example_prompt_sa_latex=(
                f"Lines ${l1}$ and ${l2}$ have co-interior angles of ${a}^\\circ$ and ${b}^\\circ$. "
                f"Calculate their sum $S$ to test whether ${l1} \\parallel {l2}$."
            ),
            solution_steps=[
                "Add the two co-interior angles and compare the total with $180^\\circ$.",
                f"$S = {a} + {b}$",
            ],
            step_labels=[
                "Test the co-interior angle sum",
                "Add the two given angles",
            ],
            step_highlight_ids=[["seg_line_1", "seg_line_2", "ang_1", "ang_2"], ["ang_1", "ang_2"]],
            faded_step_prompt_latex=r"$S = \square$",
            faded_step_canonical_answer=str(total),
            notebook_title=spec_title,
            diagram_spec=diagram,
        )

    k_l, m_l, l_l, n_l = we_params["k_l"], we_params["m_l"], we_params["l_l"], we_params["n_l"]
    if variant == 2:
        we_var = _pick_safe_variable(random.Random(seed + 23), (k_l, m_l, l_l, n_l))
        return build_geometry_worked_example(
            rule_summary_sa_latex=_RULE_SUMMARY,
            example_prompt_sa_latex=(
                f"At ${m_l}$, $\\angle {k_l}{m_l}{n_l}$ measures ${a}^\\circ$. "
                f"Calculate the required adjacent angle ${we_var}$ so that ${k_l}{m_l}{l_l}$ is a straight line."
            ),
            solution_steps=[
                f"For ${k_l}{m_l}{l_l}$ to be a straight line, adjacent angles must add up to $180^\\circ$.",
                f"${we_var} = 180 - {a}$",
            ],
            step_labels=[
                "State the 180° condition for a straight line",
                "Subtract the given angle from 180°",
            ],
            step_highlight_ids=[["seg_ray_1", "seg_ray_2", "ang_1"], ["ang_2", m_l]],
            faded_step_prompt_latex=f"${we_var} = \\square$",
            faded_step_canonical_answer=str(180 - a),
            notebook_title=spec_title,
            diagram_spec=diagram,
        )
    return build_geometry_worked_example(
        rule_summary_sa_latex=_RULE_SUMMARY,
        example_prompt_sa_latex=(
            f"Adjacent angles $\\angle {k_l}{m_l}{n_l}$ and $\\angle {l_l}{m_l}{n_l}$ at ${m_l}$ "
            f"measure ${a}^\\circ$ and ${b}^\\circ$. Calculate their sum $S$ to test whether "
            f"${k_l}{m_l}{l_l}$ is a straight line."
        ),
        solution_steps=[
            "Add both adjacent angles and compare the total with $180^\\circ$.",
            f"$S = {a} + {b}$",
        ],
        step_labels=[
            "Test whether the adjacent angles sum to 180°",
            "Add the two given angles",
        ],
        step_highlight_ids=[["seg_ray_1", "seg_ray_2", "ang_1", "ang_2"], ["ang_1", "ang_2", m_l]],
        faded_step_prompt_latex=r"$S = \square$",
        faded_step_canonical_answer=str(total),
        notebook_title=spec_title,
        diagram_spec=diagram,
    )


@register_node_generator(NODE_ID)
class StraightAndParallelLinesGenerator(QuestionGenerator):
    """Atomic micro-generator for gr9_ssg_008: Straight Lines and Parallel Lines."""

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

        active_ans_key = str(params.get("x_val", params.get("total", "")))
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
            cand_key = str(cand.get("x_val", cand.get("total", "")))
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
            fallback_base=int(params.get("x_val", params.get("total", 60))),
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
        )
