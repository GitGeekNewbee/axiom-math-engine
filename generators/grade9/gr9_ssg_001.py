"""Standalone micro-generator for gr9_ssg_001: Triangles and Exterior Angle of a Triangle."""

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
    Point2D,
    build_diagram_spec,
    format_sa_angle_label,
    format_sa_length_label,
    make_angle,
    make_point,
    make_polygon,
    make_segment,
    solve_triangle_aas,
    solve_triangle_sas,
    transform_diagram_spec,
    vec_add,
    vec_scale,
    vec_sub,
    vec_unit,
)
from generators.grade9._geometry_layout import build_validated_diagram
from generators.grade9._geometry_preview import _outward_seg_offset, _pick_safe_variable

NODE_ID = "gr9_ssg_001"

_RULE_SUMMARY = (
    "**Triangles and Exterior Angle of a Triangle (SA CAPS):**\n"
    "1. **Triangle Classification:** By sides: equilateral ($3$ equal sides), isosceles ($2$ equal sides), scalene ($0$ equal sides). By angles: acute-angled (all $< 90^\\circ$), right-angled (one $90^\\circ$), obtuse-angled (one $> 90^\\circ$).\n"
    "2. **Interior Sum & Equilateral:** Interior angles sum to $180^\\circ$ ($\\text{sum of }\\angle\\text{s in }\\triangle$); every angle of an equilateral triangle is $60^\\circ$ ($\\text{equilateral }\\triangle$).\n"
    "3. **Isosceles & Exterior Angle:** Angles opposite equal sides are equal ($\\angle\\text{s opp. equal sides}$), converse sides opposite equal angles are equal ($\\text{sides opp. equal }\\angle\\text{s}$), and an exterior angle equals the sum of the two opposite interior angles ($\\text{ext. }\\angle\\text{ of }\\triangle$)."
)

_TIER_SLOTS: dict[int, list[tuple[str, str | None]]] = {
    1: [
        ("triangle_interior_sum_sr", None),
        ("triangle_classify_mcq", "equilateral"),
        ("triangle_right_angle_sr", None),
        ("triangle_classify_mcq", "isosceles_acute"),
        ("triangle_equilateral_algebra_sr", None),
        ("triangle_classify_mcq", "scalene_obtuse"),
        ("triangle_interior_sum_sr", None),
        ("triangle_classify_mcq", "scalene_right"),
        ("triangle_right_angle_sr", None),
        ("triangle_classify_mcq", "isosceles_obtuse"),
        ("triangle_equilateral_algebra_sr", None),
        ("triangle_classify_mcq", "scalene_acute"),
    ],
    2: [
        ("isosceles_base_algebra_sr", None),
        ("isosceles_converse_side_sr", None),
    ],
    3: [
        ("exterior_angle_find_ext_sr", None),
        ("exterior_angle_find_int_sr", None),
    ],
    4: [
        ("triangle_ext_algebraic_sr", None),
        ("triangle_isosceles_find_base_calc", None),
        ("triangle_sum_algebraic_sr", None),
    ],
}

_TRI_LETTERS: tuple[tuple[str, str, str, str], ...] = (
    ("P", "Q", "R", "S"),
    ("A", "B", "C", "D"),
    ("D", "E", "F", "G"),
    ("K", "L", "M", "N"),
    ("U", "V", "W", "T"),
)

_TRIANGLE_REASON_DISTRACTORS: tuple[str, ...] = (
    "sum of ∠s in △",
    "ext. ∠ of △",
    "∠s opp. equal sides",
    "sides opp. equal ∠s",
    "equilateral △",
    "∠s on a str. line",
)

_CLASSIFY_LABELS: dict[str, str] = {
    "equilateral": "Equilateral and acute-angled triangle",
    "isosceles_acute": "Isosceles and acute-angled triangle",
    "isosceles_obtuse": "Isosceles and obtuse-angled triangle",
    "scalene_right": "Scalene and right-angled triangle",
    "scalene_obtuse": "Scalene and obtuse-angled triangle",
    "scalene_acute": "Scalene and acute-angled triangle",
}


def _fmt_const_deg(val: int) -> str:
    return f"+ {val}^\\circ" if val > 0 else f"- {-val}^\\circ"


def _fmt_const_plain_deg(val: int) -> str:
    return f"+ {val}°" if val > 0 else f"- {-val}°"


def _fmt_const_num(val: int) -> str:
    return f"+ {val}" if val > 0 else f"- {-val}"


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


def _pick_tri_letters(seed: int | None, occ: int, salt: int) -> tuple[str, str, str, str]:
    idx = ((seed or 1) * 7 + occ * 3 + salt) % len(_TRI_LETTERS)
    return _TRI_LETTERS[idx]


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
    if task_id == "triangle_classify_mcq":
        variants = tuple(_CLASSIFY_LABELS.keys())
        variant = (
            sub_variant
            if sub_variant in _CLASSIFY_LABELS
            else variants[(occ + (seed or 1)) % len(variants)]
        )
        p_l, q_l, r_l, _ = _pick_tri_letters(seed, occ, salt=2)
        if variant == "equilateral":
            a, b, c = 60, 60, 60
        elif variant == "isosceles_acute":
            apex = int(pick_from_pool((44, 48, 52, 56, 72), NODE_ID, seed, rng, salt=5, occ=occ))
            base = (180 - apex) // 2
            a, b, c = apex, base, base
        elif variant == "isosceles_obtuse":
            apex = int(pick_from_pool((108, 112, 116, 120, 124), NODE_ID, seed, rng, salt=7, occ=occ))
            base = (180 - apex) // 2
            a, b, c = apex, base, base
        elif variant == "scalene_right":
            ang1 = int(pick_from_pool((36, 38, 40, 42, 52, 54), NODE_ID, seed, rng, salt=9, occ=occ))
            a, b, c = 90, ang1, 90 - ang1
        elif variant == "scalene_obtuse":
            pairs = ((110, 32), (114, 28), (118, 26), (120, 28), (124, 24))
            obt, ac = pick_from_pool(pairs, NODE_ID, seed, rng, salt=11, occ=occ)
            a, b, c = obt, ac, 180 - obt - ac
        else:  # scalene_acute
            pairs = ((52, 60), (54, 62), (48, 64), (50, 66), (46, 62))
            ang1, ang2 = pick_from_pool(pairs, NODE_ID, seed, rng, salt=13, occ=occ)
            a, b, c = ang1, ang2, 180 - ang1 - ang2
        return {
            "variant": variant,
            "sub_variant": variant,
            "a": a,
            "b": b,
            "c": c,
            "p_l": p_l,
            "q_l": q_l,
            "r_l": r_l,
            "x_val": c,
        }

    if task_id == "triangle_interior_sum_sr":
        clean_set = set(range(38, 77)) | set(range(104, 133))
        valid: list[tuple[int, int, int]] = []
        for a in (40, 44, 48, 52, 56, 62, 68, 72):
            for b in (42, 46, 50, 54, 58, 64, 70):
                x_val = 180 - a - b
                if a == b or x_val not in clean_set:
                    continue
                if (a == 64 and b == 48) or (a == 48 and b == 64):
                    continue
                valid.append((a, b, x_val))
        a, b, x_val = pick_from_pool(valid, NODE_ID, seed, rng, salt=11, occ=occ)
        p_l, q_l, r_l, _ = _pick_tri_letters(seed, occ, salt=3)
        var = _pick_safe_variable(rng, (p_l, q_l, r_l))
        return {
            "a": a,
            "b": b,
            "ab_sum": a + b,
            "x_val": x_val,
            "p_l": p_l,
            "q_l": q_l,
            "r_l": r_l,
            "unknown_var": var,
            "require_degree_symbol": True,
            "answer_unit": "°",
        }

    if task_id == "triangle_right_angle_sr":
        pool = (39, 40, 41, 42, 43, 47, 48, 49, 50, 51)
        a = int(pick_from_pool(pool, NODE_ID, seed, rng, salt=13, occ=occ))
        x_val = 90 - a
        d_l, e_l, f_l, _ = _pick_tri_letters(seed, occ, salt=5)
        var = _pick_safe_variable(rng, (d_l, e_l, f_l))
        return {
            "a": a,
            "sum_known": 90 + a,
            "x_val": x_val,
            "d_l": d_l,
            "e_l": e_l,
            "f_l": f_l,
            "unknown_var": var,
            "require_degree_symbol": True,
            "answer_unit": "°",
        }

    if task_id == "triangle_equilateral_algebra_sr":
        valid_eq: list[tuple[int, int, int]] = []
        for m in (2, 3, 4):
            for x_val in (12, 14, 16, 18, 20, 22, 24):
                c = 60 - m * x_val
                if c != 0 and abs(c) <= 36 and abs(c) != x_val:
                    valid_eq.append((m, x_val, c))
        m, x_val, c = pick_from_pool(valid_eq, NODE_ID, seed, rng, salt=17, occ=occ)
        p_l, q_l, r_l, _ = _pick_tri_letters(seed, occ, salt=7)
        var = _pick_safe_variable(rng, (p_l, q_l, r_l))
        return {
            "m": m,
            "x_val": x_val,
            "c": c,
            "rhs_val": 60 - c,
            "p_l": p_l,
            "q_l": q_l,
            "r_l": r_l,
            "unknown_var": var,
            "require_degree_symbol": True,
            "answer_unit": "°",
        }

    if task_id == "isosceles_base_algebra_sr":
        valid_iso: list[tuple[int, int, int, int]] = []
        for base_ang in (54, 56, 58, 62, 64, 66, 68, 70):
            for m in (2, 3):
                for x_val in (16, 18, 20, 22, 24, 26, 28, 30):
                    c = base_ang - m * x_val
                    if c != 0 and abs(c) <= 24 and abs(c) != x_val:
                        valid_iso.append((base_ang, m, x_val, c))
        base_ang, m, x_val, c = pick_from_pool(valid_iso, NODE_ID, seed, rng, salt=19, occ=occ)
        a_l, b_l, c_l, _ = _pick_tri_letters(seed, occ, salt=11)
        var = _pick_safe_variable(rng, (a_l, b_l, c_l))
        return {
            "base_ang": base_ang,
            "apex_ang": 180 - 2 * base_ang,
            "m": m,
            "x_val": x_val,
            "c": c,
            "rhs_val": base_ang - c,
            "a_l": a_l,
            "b_l": b_l,
            "c_l": c_l,
            "unknown_var": var,
            "require_degree_symbol": True,
            "answer_unit": "°",
        }

    if task_id == "isosceles_converse_side_sr":
        valid_conv: list[tuple[int, int, int, int, int]] = []
        for base_ang in (54, 58, 62, 64, 68):
            for m in (2, 3):
                for x_val in (4, 5, 6, 7, 8, 9):
                    for c in (-5, -3, -2, 2, 3, 4):
                        side_len = m * x_val + c
                        if 8 <= side_len <= 28 and abs(c) != x_val:
                            valid_conv.append((base_ang, m, x_val, c, side_len))
        base_ang, m, x_val, c, side_len = pick_from_pool(
            valid_conv, NODE_ID, seed, rng, salt=23, occ=occ
        )
        k_l, l_l, m_l, _ = _pick_tri_letters(seed, occ, salt=13)
        var = _pick_safe_variable(rng, (k_l, l_l, m_l))
        return {
            "base_ang": base_ang,
            "apex_ang": 180 - 2 * base_ang,
            "m": m,
            "x_val": x_val,
            "c": c,
            "side_len": side_len,
            "rhs_val": side_len - c,
            "k_l": k_l,
            "l_l": l_l,
            "m_l": m_l,
            "unknown_var": var,
            "require_degree_symbol": False,
            "answer_unit": "cm",
        }

    if task_id == "exterior_angle_find_ext_sr":
        valid_ext: list[tuple[int, int, int]] = []
        for a in (40, 44, 48, 52, 56, 62, 66):
            for b in (42, 46, 50, 54, 58, 64, 70):
                x_val = a + b
                third_int = 180 - x_val
                if a == b:
                    continue
                if not (48 <= third_int <= 76):
                    continue
                if (a == 46 and b == 68) or (a == 68 and b == 46):
                    continue
                valid_ext.append((a, b, x_val))
        a, b, x_val = pick_from_pool(valid_ext, NODE_ID, seed, rng, salt=29, occ=occ)
        d_l, e_l, f_l, g_l = _pick_tri_letters(seed, occ, salt=17)
        var = _pick_safe_variable(rng, (d_l, e_l, f_l, g_l))
        return {
            "a": a,
            "b": b,
            "x_val": x_val,
            "third_int": 180 - x_val,
            "d_l": d_l,
            "e_l": e_l,
            "f_l": f_l,
            "g_l": g_l,
            "unknown_var": var,
            "require_degree_symbol": True,
            "answer_unit": "°",
        }

    if task_id == "exterior_angle_find_int_sr":
        valid_int: list[tuple[int, int, int]] = []
        for a in (42, 46, 50, 56, 62, 66, 70):
            for x_val in (40, 44, 48, 52, 58, 64, 68):
                e = a + x_val
                adj_int = 180 - e
                if a == x_val:
                    continue
                if not (48 <= adj_int <= 76):
                    continue
                if e == 118 and a == 54:
                    continue
                valid_int.append((a, x_val, e))
        a, x_val, e = pick_from_pool(valid_int, NODE_ID, seed, rng, salt=31, occ=occ)
        p_l, q_l, r_l, s_l = _pick_tri_letters(seed, occ, salt=19)
        var = _pick_safe_variable(rng, (p_l, q_l, r_l, s_l))
        return {
            "a": a,
            "x_val": x_val,
            "e": e,
            "adj_int": 180 - e,
            "p_l": p_l,
            "q_l": q_l,
            "r_l": r_l,
            "s_l": s_l,
            "unknown_var": var,
            "require_degree_symbol": True,
            "answer_unit": "°",
        }

    if task_id == "triangle_ext_algebraic_sr":
        valid_ea: list[tuple[int, int, int, int]] = []
        for x_val in (22, 26, 28, 30, 32, 34, 38):
            for p in (18, 22, 26, 30, 34):
                for q in (16, 20, 24, 28, 32):
                    if p == q:
                        continue
                    c = p + q - x_val
                    ang_a = x_val + p
                    ang_b = x_val + q
                    ext_ang = 3 * x_val + c
                    adj_int = 180 - ext_ang
                    if c == 0 or abs(c) > 34:
                        continue
                    # Anti-spoiler: prevent x_val from colliding with p, q, |c|, or (p + q)
                    if x_val in (p, q, abs(c), p + q):
                        continue
                    if not (42 <= ang_a <= 76 and 42 <= ang_b <= 76 and 48 <= adj_int <= 76):
                        continue
                    if x_val == 36 and p == 32 and q == 28:
                        continue
                    valid_ea.append((x_val, p, q, c))
        x_val, p, q, c = pick_from_pool(valid_ea, NODE_ID, seed, rng, salt=37, occ=occ)
        a_l, b_l, c_l, d_l = _pick_tri_letters(seed, occ, salt=23)
        var = _pick_safe_variable(rng, (a_l, b_l, c_l, d_l))
        return {
            "x_val": x_val,
            "p": p,
            "q": q,
            "c": c,
            "pq_sum": p + q,
            "ang_a": x_val + p,
            "ang_b": x_val + q,
            "ext_ang": 3 * x_val + c,
            "adj_int": 180 - (3 * x_val + c),
            "a_l": a_l,
            "b_l": b_l,
            "c_l": c_l,
            "d_l": d_l,
            "unknown_var": var,
            "require_degree_symbol": True,
            "answer_unit": "°",
        }

    if task_id == "triangle_isosceles_find_base_calc":
        pool = (40, 44, 48, 56, 64, 68, 72, 104)
        apex = int(pick_from_pool(pool, NODE_ID, seed, rng, salt=41, occ=occ))
        rem = 180 - apex
        x_val = rem // 2
        p_l, q_l, r_l, _ = _pick_tri_letters(seed, occ, salt=29)
        var = _pick_safe_variable(rng, (p_l, q_l, r_l))
        return {
            "apex": apex,
            "rem": rem,
            "x_val": x_val,
            "p_l": p_l,
            "q_l": q_l,
            "r_l": r_l,
            "unknown_var": var,
            "require_degree_symbol": True,
            "answer_unit": "°",
        }

    if task_id == "triangle_sum_algebraic_sr":
        valid_sa: list[tuple[int, int, int]] = []
        for x_val in (38, 42, 44, 46, 48, 50):
            for c1 in (-24, -18, -14, -10, -6):
                a = 180 - 3 * x_val - c1
                ang1 = 2 * x_val + c1
                const_sum = c1 + a
                if not (42 <= ang1 <= 76 and 42 <= a <= 76):
                    continue
                if len({ang1, a, x_val}) < 3 or const_sum <= 0:
                    continue
                if x_val in (abs(c1), const_sum):
                    continue
                if x_val == 40 and c1 == -6 and a == 66:
                    continue
                valid_sa.append((x_val, c1, a))
        x_val, c1, a = pick_from_pool(valid_sa, NODE_ID, seed, rng, salt=43, occ=occ)
        p_l, q_l, r_l, _ = _pick_tri_letters(seed, occ, salt=31)
        var = _pick_safe_variable(rng, (p_l, q_l, r_l))
        return {
            "x_val": x_val,
            "c1": c1,
            "a": a,
            "ang1": 2 * x_val + c1,
            "const_sum": c1 + a,
            "rhs_val": 180 - (c1 + a),
            "p_l": p_l,
            "q_l": q_l,
            "r_l": r_l,
            "unknown_var": var,
            "require_degree_symbol": True,
            "answer_unit": "°",
        }

    raise ValueError(f"Unsupported task_id '{task_id}' in {NODE_ID}")


def _build_diagram(task_id: str, params: dict[str, Any], seed: int) -> dict[str, Any]:
    """Construct a validated, Option-B-compliant analytically exact triangle diagram_spec."""

    def _candidate(s: int, attempt: int) -> dict[str, Any]:
        rng = random.Random(s * 1009 + attempt * 97 + 19)
        rot_deg = _stratified_rot(s, attempt, rng)
        flip_x = bool((s + attempt) % 2 == 1)
        flip_y = bool(((s // 2) + attempt) % 2 == 1)

        if task_id == "triangle_classify_mcq":
            variant = str(params["variant"])
            p_l, q_l, r_l = params["p_l"], params["q_l"], params["r_l"]
            a, b, c = int(params["a"]), int(params["b"]), int(params["c"])
            if variant == "equilateral":
                p_pt, q_pt, r_pt = solve_triangle_sas((115.0, 195.0), 0.0, 155.0, 60.0, 155.0)
                ticks = (1, 1, 1)
                angles = [
                    make_angle(p_l, q_l, r_l, arc_count=0, radius=22.0, label="60°", angle_id="ang_p"),
                    make_angle(q_l, p_l, r_l, arc_count=0, radius=22.0, label="60°", angle_id="ang_q"),
                    make_angle(r_l, p_l, q_l, arc_count=0, radius=22.0, label="60°", angle_id="ang_r"),
                ]
                alt_text = f"Equilateral triangle {p_l}{q_l}{r_l} with three equal sides and three 60° angles."
            elif variant in ("isosceles_acute", "isosceles_obtuse"):
                leg = 148.0 if variant == "isosceles_acute" else 136.0
                p_pt, q_pt, r_pt = solve_triangle_sas(
                    (210.0, 58.0), 90.0 + a / 2.0, leg, float(a), leg
                )
                ticks = (1, 0, 1)
                angles = [
                    make_angle(p_l, q_l, r_l, arc_count=0, radius=22.0, label=format_sa_angle_label(a, 0), angle_id="ang_p"),
                    make_angle(q_l, p_l, r_l, arc_count=1, equal_group="iso_base", radius=22.0, label=format_sa_angle_label(b, 0), angle_id="ang_q"),
                    make_angle(r_l, p_l, q_l, arc_count=1, equal_group="iso_base", radius=22.0, label=format_sa_angle_label(c, 0), angle_id="ang_r"),
                ]
                alt_text = f"Isosceles triangle {p_l}{q_l}{r_l} with equal sides {p_l}{q_l} and {p_l}{r_l}, angles {a}°, {b}°, and {c}°."
            elif variant == "scalene_right":
                p_pt, q_pt, r_pt = solve_triangle_aas((100.0, 195.0), 0.0, 152.0, 90.0, float(b))
                ticks = (0, 0, 0)
                angles = [
                    make_angle(p_l, q_l, r_l, kind="right", radius=14.0, angle_id="ang_p"),
                    make_angle(q_l, p_l, r_l, arc_count=0, radius=22.0, label=format_sa_angle_label(b, 0), angle_id="ang_q"),
                    make_angle(r_l, p_l, q_l, arc_count=0, radius=22.0, label=format_sa_angle_label(c, 0), angle_id="ang_r"),
                ]
                alt_text = f"Right-angled scalene triangle {p_l}{q_l}{r_l} with 90° at {p_l}, {b}° at {q_l}, and {c}° at {r_l}."
            else:  # scalene_obtuse or scalene_acute
                p_pt, q_pt, r_pt = solve_triangle_aas((90.0, 195.0), 0.0, 155.0, float(a), float(b))
                ticks = (0, 0, 0)
                angles = [
                    make_angle(p_l, q_l, r_l, arc_count=0, radius=22.0, label=format_sa_angle_label(a, 0), angle_id="ang_p"),
                    make_angle(q_l, p_l, r_l, arc_count=0, radius=22.0, label=format_sa_angle_label(b, 0), angle_id="ang_q"),
                    make_angle(r_l, p_l, q_l, arc_count=0, radius=22.0, label=format_sa_angle_label(c, 0), angle_id="ang_r"),
                ]
                alt_text = f"Scalene triangle {p_l}{q_l}{r_l} with interior angles {a}°, {b}°, and {c}°."
            points = {
                p_l: make_point(*p_pt, p_l, show_dot=True),
                q_l: make_point(*q_pt, q_l, show_dot=True),
                r_l: make_point(*r_pt, r_l, show_dot=True),
            }
            segments = [
                make_segment(p_l, q_l, tick_marks=ticks[0], seg_id="seg_pq"),
                make_segment(q_l, r_l, tick_marks=ticks[1], seg_id="seg_qr"),
                make_segment(r_l, p_l, tick_marks=ticks[2], seg_id="seg_rp"),
            ]
            polygons = [make_polygon([p_l, q_l, r_l], fill="rgba(59, 130, 246, 0.08)")]
            raw = build_diagram_spec(
                alt_text=alt_text, points=points, segments=segments, polygons=polygons, angles=angles
            )
            return transform_diagram_spec(raw, rotation_deg=rot_deg, flip_x=flip_x, flip_y=flip_y, margin=22.0)

        var = params["unknown_var"]

        if task_id == "triangle_interior_sum_sr":
            p_l, q_l, r_l = params["p_l"], params["q_l"], params["r_l"]
            a, b = int(params["a"]), int(params["b"])
            p_pt, q_pt, r_pt = solve_triangle_aas((85.0, 195.0), 0.0, 165.0, float(a), float(b))
            points = {
                p_l: make_point(*p_pt, p_l, show_dot=True),
                q_l: make_point(*q_pt, q_l, show_dot=True),
                r_l: make_point(*r_pt, r_l, show_dot=True),
            }
            segments = [
                make_segment(p_l, q_l, seg_id="seg_pq"),
                make_segment(q_l, r_l, seg_id="seg_qr"),
                make_segment(r_l, p_l, seg_id="seg_rp"),
            ]
            polygons = [make_polygon([p_l, q_l, r_l], fill="rgba(59, 130, 246, 0.08)")]
            angles = [
                make_angle(p_l, q_l, r_l, arc_count=0, radius=22.0, label=format_sa_angle_label(a, 0), angle_id="ang_p"),
                make_angle(q_l, p_l, r_l, arc_count=0, radius=22.0, label=format_sa_angle_label(b, 0), angle_id="ang_q"),
                make_angle(r_l, p_l, q_l, arc_count=0, radius=22.0, label=var, highlight=True, angle_id="ang_r"),
            ]
            raw = build_diagram_spec(
                alt_text=f"Triangle {p_l}{q_l}{r_l} with interior angles {a}° at {p_l}, {b}° at {q_l}, and {var} at {r_l}.",
                points=points,
                segments=segments,
                polygons=polygons,
                angles=angles,
            )
            return transform_diagram_spec(raw, rotation_deg=rot_deg, flip_x=flip_x, flip_y=flip_y, margin=22.0)

        if task_id == "triangle_right_angle_sr":
            d_l, e_l, f_l = params["d_l"], params["e_l"], params["f_l"]
            a = int(params["a"])
            e_pt, d_pt, f_pt = solve_triangle_aas((100.0, 195.0), 0.0, 150.0, 90.0, float(a))
            points = {
                d_l: make_point(*d_pt, d_l, show_dot=True),
                e_l: make_point(*e_pt, e_l, show_dot=True),
                f_l: make_point(*f_pt, f_l, show_dot=True),
            }
            segments = [
                make_segment(d_l, e_l, seg_id="seg_de"),
                make_segment(e_l, f_l, seg_id="seg_ef"),
                make_segment(f_l, d_l, seg_id="seg_fd"),
            ]
            polygons = [make_polygon([d_l, e_l, f_l], fill="rgba(59, 130, 246, 0.08)")]
            angles = [
                make_angle(e_l, d_l, f_l, kind="right", radius=14.0, angle_id="ang_right"),
                make_angle(d_l, e_l, f_l, arc_count=0, radius=22.0, label=format_sa_angle_label(a, 0), angle_id="ang_given"),
                make_angle(f_l, d_l, e_l, arc_count=0, radius=22.0, label=var, highlight=True, angle_id="ang_unknown"),
            ]
            raw = build_diagram_spec(
                alt_text=f"Right-angled triangle {d_l}{e_l}{f_l} with right angle at {e_l}, angle {a}° at {d_l}, and unknown {var} at {f_l}.",
                points=points,
                segments=segments,
                polygons=polygons,
                angles=angles,
            )
            return transform_diagram_spec(raw, rotation_deg=rot_deg, flip_x=flip_x, flip_y=flip_y, margin=22.0)

        if task_id == "triangle_equilateral_algebra_sr":
            p_l, q_l, r_l = params["p_l"], params["q_l"], params["r_l"]
            m, c = int(params["m"]), int(params["c"])
            p_pt, q_pt, r_pt = solve_triangle_sas((115.0, 195.0), 0.0, 155.0, 60.0, 155.0)
            expr_lbl = f"{m}{var} {_fmt_const_plain_deg(c)}"
            points = {
                p_l: make_point(*p_pt, p_l, show_dot=True),
                q_l: make_point(*q_pt, q_l, show_dot=True),
                r_l: make_point(*r_pt, r_l, show_dot=True),
            }
            segments = [
                make_segment(p_l, q_l, tick_marks=1, seg_id="seg_pq"),
                make_segment(q_l, r_l, tick_marks=1, seg_id="seg_qr"),
                make_segment(r_l, p_l, tick_marks=1, seg_id="seg_rp"),
            ]
            polygons = [make_polygon([p_l, q_l, r_l], fill="rgba(16, 185, 129, 0.08)")]
            angles = [
                make_angle(p_l, q_l, r_l, arc_count=0, radius=22.0, label=expr_lbl, highlight=True, angle_id="ang_p"),
            ]
            raw = build_diagram_spec(
                alt_text=f"Equilateral triangle {p_l}{q_l}{r_l} with three equal sides and angle {expr_lbl} at {p_l}.",
                points=points,
                segments=segments,
                polygons=polygons,
                angles=angles,
            )
            return transform_diagram_spec(raw, rotation_deg=rot_deg, flip_x=flip_x, flip_y=flip_y, margin=22.0)

        if task_id == "isosceles_base_algebra_sr":
            a_l, b_l, c_l = params["a_l"], params["b_l"], params["c_l"]
            base_ang, apex_ang = int(params["base_ang"]), int(params["apex_ang"])
            m, c = int(params["m"]), int(params["c"])
            leg = 148.0
            a_pt, b_pt, c_pt = solve_triangle_sas(
                (210.0, 56.0), 90.0 + apex_ang / 2.0, leg, float(apex_ang), leg
            )
            expr_lbl = f"{m}{var} {_fmt_const_plain_deg(c)}"
            points = {
                a_l: make_point(*a_pt, a_l, show_dot=True),
                b_l: make_point(*b_pt, b_l, show_dot=True),
                c_l: make_point(*c_pt, c_l, show_dot=True),
            }
            segments = [
                make_segment(a_l, b_l, tick_marks=1, seg_id="seg_equal_1"),
                make_segment(a_l, c_l, tick_marks=1, seg_id="seg_equal_2"),
                make_segment(b_l, c_l, seg_id="seg_base"),
            ]
            polygons = [make_polygon([a_l, b_l, c_l], fill="rgba(59, 130, 246, 0.08)")]
            angles = [
                make_angle(c_l, a_l, b_l, arc_count=0, radius=22.0, label=format_sa_angle_label(base_ang, 0), angle_id="ang_c"),
                make_angle(b_l, a_l, c_l, arc_count=0, radius=22.0, label=expr_lbl, highlight=True, angle_id="ang_b"),
            ]
            raw = build_diagram_spec(
                alt_text=f"Isosceles triangle {a_l}{b_l}{c_l} with equal sides {a_l}{b_l} and {a_l}{c_l}, base angles {base_ang}° and {expr_lbl}.",
                points=points,
                segments=segments,
                polygons=polygons,
                angles=angles,
            )
            return transform_diagram_spec(raw, rotation_deg=rot_deg, flip_x=flip_x, flip_y=flip_y, margin=22.0)

        if task_id == "isosceles_converse_side_sr":
            k_l, l_l, m_l = params["k_l"], params["l_l"], params["m_l"]
            base_ang, apex_ang = int(params["base_ang"]), int(params["apex_ang"])
            m, c, side_len = int(params["m"]), int(params["c"]), int(params["side_len"])
            leg = 148.0
            k_pt, l_pt, m_pt = solve_triangle_sas(
                (210.0, 56.0), 90.0 + apex_ang / 2.0, leg, float(apex_ang), leg
            )
            cent: Point2D = (
                (k_pt[0] + l_pt[0] + m_pt[0]) / 3.0,
                (k_pt[1] + l_pt[1] + m_pt[1]) / 3.0,
            )
            expr_side = f"{m}{var} {_fmt_const_num(c)} cm"
            points = {
                k_l: make_point(*k_pt, k_l, show_dot=True),
                l_l: make_point(*l_pt, l_l, show_dot=True),
                m_l: make_point(*m_pt, m_l, show_dot=True),
            }
            # NO tick marks: learner deduces KL = KM from equal base angles marked with matching arcCount=1 + equalGroup!
            segments = [
                make_segment(
                    k_l, l_l, label=expr_side, label_offset=_outward_seg_offset(k_pt, l_pt, cent, 20.0), seg_id="seg_kl"
                ),
                make_segment(
                    k_l,
                    m_l,
                    label=format_sa_length_label(side_len, decimal_places=0),
                    label_offset=_outward_seg_offset(k_pt, m_pt, cent, 20.0),
                    seg_id="seg_km",
                ),
                make_segment(l_l, m_l, seg_id="seg_lm"),
            ]
            polygons = [make_polygon([k_l, l_l, m_l], fill="rgba(59, 130, 246, 0.08)")]
            angles = [
                make_angle(
                    l_l, k_l, m_l, arc_count=1, equal_group="base_eq", radius=22.0, label=format_sa_angle_label(base_ang, 0), angle_id="ang_l"
                ),
                make_angle(
                    m_l, k_l, l_l, arc_count=1, equal_group="base_eq", radius=22.0, label=format_sa_angle_label(base_ang, 0), angle_id="ang_m"
                ),
            ]
            raw = build_diagram_spec(
                alt_text=f"Triangle {k_l}{l_l}{m_l} with equal angles {base_ang}° at {l_l} and {m_l}, side {k_l}{l_l} = {expr_side}, and {k_l}{m_l} = {side_len} cm.",
                points=points,
                segments=segments,
                polygons=polygons,
                angles=angles,
            )
            return transform_diagram_spec(raw, rotation_deg=rot_deg, flip_x=flip_x, flip_y=flip_y, margin=22.0)

        if task_id in ("exterior_angle_find_ext_sr", "exterior_angle_find_int_sr", "triangle_ext_algebraic_sr"):
            if task_id == "exterior_angle_find_ext_sr":
                v_top, v_left, v_right, v_ext = params["d_l"], params["e_l"], params["f_l"], params["g_l"]
                ang_top, ang_left = int(params["a"]), int(params["b"])
                lbl_top = format_sa_angle_label(ang_top, 0)
                lbl_left = format_sa_angle_label(ang_left, 0)
                lbl_ext = var
            elif task_id == "exterior_angle_find_int_sr":
                v_top, v_left, v_right, v_ext = params["p_l"], params["q_l"], params["r_l"], params["s_l"]
                ang_top, ang_left = int(params["a"]), int(params["x_val"])
                lbl_top = format_sa_angle_label(ang_top, 0)
                lbl_left = var
                lbl_ext = format_sa_angle_label(int(params["e"]), 0)
            else:
                v_top, v_left, v_right, v_ext = params["a_l"], params["b_l"], params["c_l"], params["d_l"]
                ang_top, ang_left = int(params["ang_a"]), int(params["ang_b"])
                lbl_top = f"{var} + {int(params['p'])}°"
                lbl_left = f"{var} + {int(params['q'])}°"
                lbl_ext = f"3{var} {_fmt_const_plain_deg(int(params['c']))}"

            ang_right = 180 - ang_top - ang_left
            left_pt, right_pt, top_pt = solve_triangle_aas(
                (82.0, 192.0), 0.0, 148.0, float(ang_left), float(ang_right)
            )
            ext_pt = vec_add(right_pt, vec_scale(vec_unit(vec_sub(right_pt, left_pt)), 68.0))
            points = {
                v_top: make_point(*top_pt, v_top, show_dot=True),
                v_left: make_point(*left_pt, v_left, show_dot=True),
                v_right: make_point(*right_pt, v_right, show_dot=True),
                v_ext: make_point(*ext_pt, v_ext, show_dot=False),
            }
            segments = [
                make_segment(v_top, v_left, seg_id="seg_side_1"),
                make_segment(v_top, v_right, seg_id="seg_side_2"),
                make_segment(v_left, v_right, seg_id="seg_base"),
                make_segment(v_right, v_ext, arrows="end", seg_id="seg_ext_ray"),
            ]
            polygons = [make_polygon([v_top, v_left, v_right], fill="rgba(59, 130, 246, 0.08)")]
            angles = [
                make_angle(v_top, v_left, v_right, arc_count=0, radius=22.0, label=lbl_top, angle_id="ang_int_1"),
                make_angle(
                    v_left,
                    v_top,
                    v_right,
                    arc_count=0,
                    radius=22.0,
                    label=lbl_left,
                    highlight=(task_id == "exterior_angle_find_int_sr"),
                    angle_id="ang_int_2",
                ),
                make_angle(
                    v_right,
                    v_top,
                    v_ext,
                    arc_count=0,
                    radius=24.0,
                    label=lbl_ext,
                    highlight=(task_id != "exterior_angle_find_int_sr"),
                    angle_id="ang_ext",
                ),
            ]
            raw = build_diagram_spec(
                alt_text=f"Triangle {v_top}{v_left}{v_right} with side {v_left}{v_right} extended to {v_ext}, interior angles {lbl_top} and {lbl_left}, exterior angle {lbl_ext}.",
                points=points,
                segments=segments,
                polygons=polygons,
                angles=angles,
            )
            return transform_diagram_spec(raw, rotation_deg=rot_deg, flip_x=flip_x, flip_y=flip_y, margin=22.0)

        if task_id == "triangle_isosceles_find_base_calc":
            p_l, q_l, r_l = params["p_l"], params["q_l"], params["r_l"]
            apex = int(params["apex"])
            leg = 144.0
            p_pt, q_pt, r_pt = solve_triangle_sas(
                (210.0, 58.0), 90.0 + apex / 2.0, leg, float(apex), leg
            )
            points = {
                p_l: make_point(*p_pt, p_l, show_dot=True),
                q_l: make_point(*q_pt, q_l, show_dot=True),
                r_l: make_point(*r_pt, r_l, show_dot=True),
            }
            segments = [
                make_segment(p_l, q_l, tick_marks=1, seg_id="seg_equal_1"),
                make_segment(p_l, r_l, tick_marks=1, seg_id="seg_equal_2"),
                make_segment(q_l, r_l, seg_id="seg_base"),
            ]
            polygons = [make_polygon([p_l, q_l, r_l], fill="rgba(59, 130, 246, 0.08)")]
            angles = [
                make_angle(p_l, q_l, r_l, arc_count=0, radius=22.0, label=format_sa_angle_label(apex, 0), angle_id="ang_apex"),
                make_angle(q_l, p_l, r_l, arc_count=0, radius=22.0, label=var, highlight=True, angle_id="ang_base"),
            ]
            raw = build_diagram_spec(
                alt_text=f"Isosceles triangle {p_l}{q_l}{r_l} with equal sides {p_l}{q_l} and {p_l}{r_l}, apex angle {apex}°, and base angle {var}.",
                points=points,
                segments=segments,
                polygons=polygons,
                angles=angles,
            )
            return transform_diagram_spec(raw, rotation_deg=rot_deg, flip_x=flip_x, flip_y=flip_y, margin=22.0)

        # triangle_sum_algebraic_sr
        p_l, q_l, r_l = params["p_l"], params["q_l"], params["r_l"]
        ang1, ang2, ang3 = int(params["ang1"]), int(params["x_val"]), int(params["a"])
        c1 = int(params["c1"])
        p_pt, q_pt, r_pt = solve_triangle_aas((85.0, 195.0), 0.0, 165.0, float(ang1), float(ang2))
        expr1 = f"2{var} {_fmt_const_plain_deg(c1)}"
        points = {
            p_l: make_point(*p_pt, p_l, show_dot=True),
            q_l: make_point(*q_pt, q_l, show_dot=True),
            r_l: make_point(*r_pt, r_l, show_dot=True),
        }
        segments = [
            make_segment(p_l, q_l, seg_id="seg_pq"),
            make_segment(q_l, r_l, seg_id="seg_qr"),
            make_segment(r_l, p_l, seg_id="seg_rp"),
        ]
        polygons = [make_polygon([p_l, q_l, r_l], fill="rgba(59, 130, 246, 0.08)")]
        angles = [
            make_angle(p_l, q_l, r_l, arc_count=0, radius=22.0, label=expr1, highlight=True, angle_id="ang_1"),
            make_angle(q_l, p_l, r_l, arc_count=0, radius=22.0, label=var, highlight=True, angle_id="ang_2"),
            make_angle(r_l, p_l, q_l, arc_count=0, radius=22.0, label=format_sa_angle_label(ang3, 0), angle_id="ang_3"),
        ]
        raw = build_diagram_spec(
            alt_text=f"Triangle {p_l}{q_l}{r_l} with interior angles {expr1}, {var}, and {ang3}°.",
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

    if task_id == "triangle_classify_mcq":
        variant = str(params["variant"])
        p_l, q_l, r_l = params["p_l"], params["q_l"], params["r_l"]
        a, b, c = int(params["a"]), int(params["b"]), int(params["c"])
        correct_label = _CLASSIFY_LABELS[variant]
        distractors = [lbl for key, lbl in _CLASSIFY_LABELS.items() if key != variant]
        rng.shuffle(distractors)
        if variant == "equilateral":
            side_desc = "all three sides are marked equal"
            side_word = "equilateral"
            ang_word = "acute-angled"
            prompt = (
                f"In $\\triangle {p_l}{q_l}{r_l}$, all three sides are marked equal and every interior angle is $60^\\circ$. "
                f"Classify $\\triangle {p_l}{q_l}{r_l}$ by both its sides and its angles."
            )
        elif variant in ("isosceles_acute", "isosceles_obtuse"):
            side_desc = f"two sides (${p_l}{q_l}$ and ${p_l}{r_l}$) are marked equal"
            side_word = "isosceles"
            ang_word = "acute-angled" if variant == "isosceles_acute" else "obtuse-angled"
            prompt = (
                f"In $\\triangle {p_l}{q_l}{r_l}$, ${p_l}{q_l} = {p_l}{r_l}$ and the interior angles measure "
                f"${a}^\\circ$, ${b}^\\circ$, and ${c}^\\circ$. Classify $\\triangle {p_l}{q_l}{r_l}$ by its sides and angles."
            )
        elif variant == "scalene_right":
            side_desc = "all three sides have different lengths"
            side_word = "scalene"
            ang_word = "right-angled"
            prompt = (
                f"In $\\triangle {p_l}{q_l}{r_l}$, no sides are equal, $\\angle {p_l} = 90^\\circ$, $\\angle {q_l} = {b}^\\circ$, "
                f"and $\\angle {r_l} = {c}^\\circ$. Classify $\\triangle {p_l}{q_l}{r_l}$ by both its sides and its angles."
            )
        else:
            side_desc = "all three sides have different lengths"
            side_word = "scalene"
            ang_word = "obtuse-angled" if variant == "scalene_obtuse" else "acute-angled"
            prompt = (
                f"In $\\triangle {p_l}{q_l}{r_l}$, no sides are equal and the interior angles measure "
                f"${a}^\\circ$, ${b}^\\circ$, and ${c}^\\circ$. Classify $\\triangle {p_l}{q_l}{r_l}$ by its sides and angles."
            )
        steps = [
            f"By sides: {side_desc}, so $\\triangle {p_l}{q_l}{r_l}$ is **{side_word}**.",
            f"By angles: the largest interior angle is ${max(a, b, c)}^\\circ$, so $\\triangle {p_l}{q_l}{r_l}$ is **{ang_word}**.",
            f"Classification: {correct_label}.",
        ]
        mc_options, correct_opt = build_mc_options(correct_label, distractors[:4], rng, wrap_math=False)
        misconceptions = {
            distractors[0]: "Check both criteria separately: count equal sides (equilateral, isosceles, scalene) and check the largest interior angle ($< 90^\\circ$ acute, $= 90^\\circ$ right, $> 90^\\circ$ obtuse).",
            distractors[1]: f"Inspect the tick marks and largest angle (${max(a, b, c)}^\\circ$) on $\\triangle {p_l}{q_l}{r_l}$ carefully.",
        }
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex="Step 1: Count how many equal sides are marked (3 = equilateral, 2 = isosceles, 0 = scalene).",
                expected_sub_answer_exprs=[side_word],
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex=f"Step 2: Compare the largest angle (${max(a, b, c)}^\\circ$) to $90^\\circ$ and select the combined classification.",
                expected_sub_answer_exprs=[correct_label],
            ),
        ]
        return {
            "prompt": prompt,
            "target_list": [correct_label],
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

    if task_id == "triangle_interior_sum_sr":
        p_l, q_l, r_l = params["p_l"], params["q_l"], params["r_l"]
        a, b, ab_sum, x_val = int(params["a"]), int(params["b"]), int(params["ab_sum"]), int(params["x_val"])
        reason = "sum of ∠s in △"
        prompt = (
            f"In $\\triangle {p_l}{q_l}{r_l}$, $\\angle {p_l}$ is ${a}^\\circ$ and "
            f"$\\angle {q_l}$ is ${b}^\\circ$. Find ${var} = \\angle {r_l}$ and select the SA CAPS reason."
        )
        steps = [
            f"${var} + {a}^\\circ + {b}^\\circ = 180^\\circ \\quad (\\text{{sum of }}\\angle\\text{{s in }}\\triangle)$",
            f"${var} + {ab_sum}^\\circ = 180^\\circ$",
            f"${var} = {x_val}^\\circ$",
        ]
        bank = _build_reason_bank(reason, _TRIANGLE_REASON_DISTRACTORS, rng)
        retry_spec = {
            "steps": [
                {
                    "row_id": "s1",
                    "label": "Geometric Equation & Reason",
                    "equation": f"{var} + {a}° + {b}° = 180°",
                    "require_equation": True,
                    "require_reason": True,
                    "reason": reason,
                },
                {
                    "row_id": "s2",
                    "label": "Combine Known Angles",
                    "equation": f"{var} + {ab_sum}° = 180°",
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
            {"equation": f"{var} + {a}° + {b}° = 180°", "reasons": [reason]},
            {"equation": f"{a}° + {b}° + {var} = 180°", "reasons": [reason]},
            {"equation": f"{var} = 180° - {a}° - {b}°", "reasons": [reason]},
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
            [f"{360 - ab_sum}^\\circ", f"{ab_sum}^\\circ", f"{abs(a - b)}^\\circ", f"{x_val + 8}^\\circ"],
            rng,
            wrap_math=True,
        )
        misconceptions = {
            f"{360 - ab_sum}° | {reason}": "The interior angles of a triangle add up to $180^\\circ$, not $360^\\circ$.",
            f"{ab_sum}° | {reason}": f"Subtract the sum ${ab_sum}^\\circ$ from $180^\\circ$ to find ${var}$.",
        }
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex=f"Step 1: Add the two given interior angles and sum all three to $180^\\circ$: ${var} + {a}^\\circ + {b}^\\circ = 180^\\circ$.",
                expected_sub_answer_exprs=[f"{var} + {a}° + {b}° = 180° | {reason}"],
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex=f"Step 2: Subtract ${ab_sum}^\\circ$ from $180^\\circ$ (include $^\\circ$) with reason $\\text{{sum of }}\\angle\\text{{s in }}\\triangle$.",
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

    if task_id == "triangle_right_angle_sr":
        d_l, e_l, f_l = params["d_l"], params["e_l"], params["f_l"]
        a, sum_known, x_val = int(params["a"]), int(params["sum_known"]), int(params["x_val"])
        reason = "sum of ∠s in △"
        prompt = (
            f"In right-angled $\\triangle {d_l}{e_l}{f_l}$, $\\angle {e_l}$ is $90^\\circ$ and "
            f"$\\angle {d_l}$ is ${a}^\\circ$. Find ${var} = \\angle {f_l}$ and select the SA CAPS reason."
        )
        steps = [
            f"${var} + 90^\\circ + {a}^\\circ = 180^\\circ \\quad (\\text{{sum of }}\\angle\\text{{s in }}\\triangle)$",
            f"${var} + {sum_known}^\\circ = 180^\\circ$",
            f"${var} = {x_val}^\\circ$",
        ]
        bank = _build_reason_bank(reason, _TRIANGLE_REASON_DISTRACTORS, rng)
        retry_spec = {
            "steps": [
                {
                    "row_id": "s1",
                    "label": "Geometric Equation & Reason",
                    "equation": f"{var} + 90° + {a}° = 180°",
                    "require_equation": True,
                    "require_reason": True,
                    "reason": reason,
                },
                {
                    "row_id": "s2",
                    "label": "Combine Known Angles",
                    "equation": f"{var} + {sum_known}° = 180°",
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
            {"equation": f"{var} + 90° + {a}° = 180°", "reasons": [reason]},
            {"equation": f"{var} + {a}° = 90°", "reasons": [reason]},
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
            [f"{270 - a}^\\circ", f"{180 - a}^\\circ", f"{a}^\\circ", f"{x_val + 6}^\\circ"],
            rng,
            wrap_math=True,
        )
        misconceptions = {
            f"{270 - a}° | {reason}": "The interior angles of a triangle add up to $180^\\circ$, not $360^\\circ$.",
            f"{180 - a}° | {reason}": "Remember to include the $90^\\circ$ right angle in the triangle's interior sum.",
        }
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex=f"Step 1: Include the $90^\\circ$ right angle: ${var} + 90^\\circ + {a}^\\circ = 180^\\circ$.",
                expected_sub_answer_exprs=[f"{var} + 90° + {a}° = 180° | {reason}"],
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex=f"Step 2: Subtract ${sum_known}^\\circ$ from $180^\\circ$ (include $^\\circ$) with reason $\\text{{sum of }}\\angle\\text{{s in }}\\triangle$.",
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

    if task_id == "triangle_equilateral_algebra_sr":
        p_l, q_l, r_l = params["p_l"], params["q_l"], params["r_l"]
        m, c, rhs_val, x_val = int(params["m"]), int(params["c"]), int(params["rhs_val"]), int(params["x_val"])
        reason = "equilateral △"
        c_disp = _fmt_const_deg(c)
        c_plain = _fmt_const_plain_deg(c)
        expr_plain = f"{m}{var} {c_plain}"
        prompt = (
            f"In equilateral $\\triangle {p_l}{q_l}{r_l}$, interior angle $\\angle {p_l}$ is "
            f"${m}{var} {c_disp}$. Solve for ${var}$ and select the SA CAPS reason."
        )
        steps = [
            f"${m}{var} {c_disp} = 60^\\circ \\quad (\\text{{equilateral }}\\triangle)$",
            f"${m}{var} = {rhs_val}^\\circ$",
            f"${var} = {x_val}^\\circ$",
        ]
        bank = _build_reason_bank(reason, _TRIANGLE_REASON_DISTRACTORS, rng)
        retry_spec = {
            "steps": [
                {
                    "row_id": "s1",
                    "label": "Geometric Equation & Reason",
                    "equation": f"{expr_plain} = 60°",
                    "require_equation": True,
                    "require_reason": True,
                    "reason": reason,
                },
                {
                    "row_id": "s2",
                    "label": "Isolate Variable Term",
                    "equation": f"{m}{var} = {rhs_val}°",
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
        # Multi-path acceptance: both '2x + 20° = 60° | equilateral △' AND '3(2x + 20°) = 180° | sum of ∠s in △ / equilateral △'
        accepted_setups = [
            {"equation": f"{expr_plain} = 60°", "reasons": ["equilateral △"]},
            {"equation": f"60° = {expr_plain}", "reasons": ["equilateral △"]},
            {"equation": f"3({expr_plain}) = 180°", "reasons": ["sum of ∠s in △", "equilateral △"]},
            {"equation": f"{expr_plain} + {expr_plain} + {expr_plain} = 180°", "reasons": ["sum of ∠s in △", "equilateral △"]},
        ]
        accepted_reasons = ["equilateral △", "sum of ∠s in △"]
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
            accepted_reasons=accepted_reasons,
            retry_working_spec=retry_spec,
        )
        trap_180 = (180 - c) // m if (180 - c) % m == 0 else x_val + 15
        if trap_180 == x_val:
            trap_180 = x_val + 15
        mc_options, correct_opt = build_mc_options(
            f"{x_val}^\\circ",
            [f"{trap_180}^\\circ", f"{rhs_val}^\\circ", f"{x_val + 4}^\\circ", f"{x_val - 4}^\\circ"],
            rng,
            wrap_math=True,
        )
        misconceptions = {
            f"{trap_180}° | {reason}": "Each angle of an equilateral triangle is $60^\\circ$ (one-third of $180^\\circ$), not $180^\\circ$.",
            f"{rhs_val}° | {reason}": f"Remember to divide both sides of ${m}{var} = {rhs_val}^\\circ$ by ${m}$.",
        }
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex=f"Step 1: Every interior angle of an equilateral triangle is $60^\\circ$: ${m}{var} {c_disp} = 60^\\circ$ ($\\text{{equilateral }}\\triangle$).",
                expected_sub_answer_exprs=[f"{expr_plain} = 60° | {reason}"],
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex=f"Step 2: Divide ${rhs_val}^\\circ$ by ${m}$ (include $^\\circ$) and choose $\\text{{equilateral }}\\triangle$.",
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
            "accepted_reasons": accepted_reasons,
            "mc_options": mc_options,
            "correct_opt": correct_opt,
            "misconceptions": misconceptions,
            "socratic": socratic,
        }

    if task_id == "isosceles_base_algebra_sr":
        a_l, b_l, c_l = params["a_l"], params["b_l"], params["c_l"]
        base_ang, m, c, rhs_val, x_val = (
            int(params["base_ang"]),
            int(params["m"]),
            int(params["c"]),
            int(params["rhs_val"]),
            int(params["x_val"]),
        )
        reason = "∠s opp. equal sides"
        c_disp = _fmt_const_deg(c)
        c_plain = _fmt_const_plain_deg(c)
        prompt = (
            f"In $\\triangle {a_l}{b_l}{c_l}$, side ${a_l}{b_l}$ equals side ${a_l}{c_l}$, "
            f"$\\angle {c_l}$ is ${base_ang}^\\circ$, and $\\angle {b_l}$ is ${m}{var} {c_disp}$. "
            f"Solve for ${var}$ and select the SA CAPS reason."
        )
        steps = [
            f"${m}{var} {c_disp} = {base_ang}^\\circ \\quad (\\angle\\text{{s opp. equal sides}})$",
            f"${m}{var} = {rhs_val}^\\circ$",
            f"${var} = {x_val}^\\circ$",
        ]
        bank = _build_reason_bank(reason, _TRIANGLE_REASON_DISTRACTORS, rng)
        retry_spec = {
            "steps": [
                {
                    "row_id": "s1",
                    "label": "Geometric Equation & Reason",
                    "equation": f"{m}{var} {c_plain} = {base_ang}°",
                    "require_equation": True,
                    "require_reason": True,
                    "reason": reason,
                },
                {
                    "row_id": "s2",
                    "label": "Isolate Variable Term",
                    "equation": f"{m}{var} = {rhs_val}°",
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
            {"equation": f"{m}{var} {c_plain} = {base_ang}°", "reasons": [reason, "base ∠s of isos. △"]},
            {"equation": f"{base_ang}° = {m}{var} {c_plain}", "reasons": [reason, "base ∠s of isos. △"]},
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
        sign_trap = abs(base_ang + c) // m if abs(base_ang + c) % m == 0 else x_val + 6
        if sign_trap == x_val:
            sign_trap = x_val + 6
        mc_options, correct_opt = build_mc_options(
            f"{x_val}^\\circ",
            [f"{sign_trap}^\\circ", f"{rhs_val}^\\circ", f"{base_ang}^\\circ", f"{x_val + 4}^\\circ"],
            rng,
            wrap_math=True,
        )
        misconceptions = {
            f"{sign_trap}° | {reason}": "Use the inverse operation when moving the constant term across the equals sign.",
            f"{rhs_val}° | {reason}": f"Divide both sides of ${m}{var} = {rhs_val}^\\circ$ by ${m}$ to isolate ${var}$.",
        }
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex=f"Step 1: Since ${a_l}{b_l} = {a_l}{c_l}$, the opposite base angles are equal: ${m}{var} {c_disp} = {base_ang}^\\circ$.",
                expected_sub_answer_exprs=[f"{m}{var} {c_plain} = {base_ang}° | {reason}"],
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex=f"Step 2: Divide ${rhs_val}^\\circ$ by ${m}$ (include $^\\circ$) and choose $\\angle\\text{{s opp. equal sides}}$.",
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
            "accepted_reasons": [reason, "base ∠s of isos. △"],
            "mc_options": mc_options,
            "correct_opt": correct_opt,
            "misconceptions": misconceptions,
            "socratic": socratic,
        }

    if task_id == "isosceles_converse_side_sr":
        k_l, l_l, m_l = params["k_l"], params["l_l"], params["m_l"]
        base_ang, m, c, side_len, rhs_val, x_val = (
            int(params["base_ang"]),
            int(params["m"]),
            int(params["c"]),
            int(params["side_len"]),
            int(params["rhs_val"]),
            int(params["x_val"]),
        )
        reason = "sides opp. equal ∠s"
        c_disp = _fmt_const_num(c)
        prompt = (
            f"In $\\triangle {k_l}{l_l}{m_l}$, both $\\angle {l_l}$ and $\\angle {m_l}$ are ${base_ang}^\\circ$. "
            f"If ${k_l}{l_l}$ is ${m}{var} {c_disp}\\text{{ cm}}$ and ${k_l}{m_l}$ is ${side_len}\\text{{ cm}}$, "
            f"solve for ${var}$ with reason."
        )
        steps = [
            f"${m}{var} {c_disp} = {side_len} \\quad (\\text{{sides opp. equal }}\\angle\\text{{s}})$",
            f"${m}{var} = {rhs_val}$",
            f"${var} = {x_val}$",
        ]
        bank = _build_reason_bank(reason, _TRIANGLE_REASON_DISTRACTORS, rng)
        retry_spec = {
            "steps": [
                {
                    "row_id": "s1",
                    "label": "Geometric Equation & Reason",
                    "equation": f"{m}{var} {c_disp} = {side_len}",
                    "require_equation": True,
                    "require_reason": True,
                    "reason": reason,
                },
                {
                    "row_id": "s2",
                    "label": "Isolate Variable Term",
                    "equation": f"{m}{var} = {rhs_val}",
                    "require_equation": True,
                    "require_reason": False,
                },
                {
                    "row_id": "s3",
                    "label": "Final Answer",
                    "equation": f"{var} = {x_val}",
                    "require_equation": False,
                    "require_reason": False,
                    "unit_suffix": "cm",
                },
            ]
        }
        accepted_setups = [
            {"equation": f"{m}{var} {c_disp} = {side_len}", "reasons": [reason]},
            {"equation": f"{side_len} = {m}{var} {c_disp}", "reasons": [reason]},
        ]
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
            accepted_setups=accepted_setups,
            retry_working_spec=retry_spec,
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
            f"{rhs_val} | {reason}": f"Remember to divide both sides of ${m}{var} = {rhs_val}$ by ${m}$.",
        }
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex=f"Step 1: Equal angles mean the opposite sides are equal: ${m}{var} {c_disp} = {side_len}$.",
                expected_sub_answer_exprs=[f"{m}{var} {c_disp} = {side_len} | {reason}"],
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex=f"Step 2: Divide ${rhs_val}$ by ${m}$ and choose the converse reason $\\text{{sides opp. equal }}\\angle\\text{{s}}$.",
                expected_sub_answer_exprs=[f"{x_val} | {reason}"],
            ),
        ]
        return {
            "prompt": prompt,
            "target_list": [f"{x_val} | {reason}"],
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

    if task_id == "exterior_angle_find_ext_sr":
        d_l, e_l, f_l, g_l = params["d_l"], params["e_l"], params["f_l"], params["g_l"]
        a, b, x_val, third_int = int(params["a"]), int(params["b"]), int(params["x_val"]), int(params["third_int"])
        reason = "ext. ∠ of △"
        prompt = (
            f"In $\\triangle {d_l}{e_l}{f_l}$, side ${e_l}{f_l}$ extends to ${g_l}$, with "
            f"$\\angle {d_l}$ of ${a}^\\circ$ and $\\angle {e_l}$ of ${b}^\\circ$. "
            f"Find ${var} = \\angle {d_l}{f_l}{g_l}$ and select the SA CAPS reason."
        )
        steps = [
            f"${var} = {a}^\\circ + {b}^\\circ \\quad (\\text{{ext. }}\\angle\\text{{ of }}\\triangle)$",
            f"${var} = {x_val}^\\circ$",
        ]
        bank = _build_reason_bank(reason, _TRIANGLE_REASON_DISTRACTORS, rng)
        retry_spec = {
            "steps": [
                {
                    "row_id": "s1",
                    "label": "Geometric Equation & Reason",
                    "equation": f"{var} = {a}° + {b}°",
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
            {"equation": f"{var} = {a}° + {b}°", "reasons": [reason]},
            {"equation": f"{a}° + {b}° = {var}", "reasons": [reason]},
            {"equation": f"{var} + {third_int}° = 180°", "reasons": ["∠s on a str. line"]},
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
            [f"{third_int}^\\circ", f"{abs(a - b)}^\\circ", f"{180 - a}^\\circ", f"{x_val + 8}^\\circ"],
            rng,
            wrap_math=True,
        )
        misconceptions = {
            f"{third_int}° | {reason}": "Subtracting from $180^\\circ$ finds the interior angle at the vertex; the exterior angle equals the sum of the two opposite interior angles.",
            f"{abs(a - b)}° | {reason}": "Add the two opposite interior angles rather than subtracting them.",
        }
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex=f"Step 1: The exterior angle $\\angle {d_l}{f_l}{g_l}$ equals the sum of the two opposite interior angles: ${var} = {a}^\\circ + {b}^\\circ$.",
                expected_sub_answer_exprs=[f"{var} = {a}° + {b}° | {reason}"],
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex=f"Step 2: Calculate ${a}^\\circ + {b}^\\circ$ (include $^\\circ$) and select $\\text{{ext. }}\\angle\\text{{ of }}\\triangle$.",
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
            "accepted_reasons": [reason, "∠s on a str. line"],
            "mc_options": mc_options,
            "correct_opt": correct_opt,
            "misconceptions": misconceptions,
            "socratic": socratic,
        }

    if task_id == "exterior_angle_find_int_sr":
        p_l, q_l, r_l, s_l = params["p_l"], params["q_l"], params["r_l"], params["s_l"]
        a, e, x_val, adj_int = int(params["a"]), int(params["e"]), int(params["x_val"]), int(params["adj_int"])
        reason = "ext. ∠ of △"
        prompt = (
            f"In $\\triangle {p_l}{q_l}{r_l}$, exterior angle $\\angle {p_l}{r_l}{s_l}$ is ${e}^\\circ$ "
            f"and $\\angle {p_l}$ is ${a}^\\circ$. Find ${var} = \\angle {q_l}$ and select the SA CAPS reason."
        )
        steps = [
            f"${var} + {a}^\\circ = {e}^\\circ \\quad (\\text{{ext. }}\\angle\\text{{ of }}\\triangle)$",
            f"${var} = {e}^\\circ - {a}^\\circ$",
            f"${var} = {x_val}^\\circ$",
        ]
        bank = _build_reason_bank(reason, _TRIANGLE_REASON_DISTRACTORS, rng)
        retry_spec = {
            "steps": [
                {
                    "row_id": "s1",
                    "label": "Geometric Equation & Reason",
                    "equation": f"{var} + {a}° = {e}°",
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
            {"equation": f"{var} + {a}° = {e}°", "reasons": [reason]},
            {"equation": f"{a}° + {var} = {e}°", "reasons": [reason]},
            {"equation": f"{var} = {e}° - {a}°", "reasons": [reason]},
            {"equation": f"{var} + {a}° + {adj_int}° = 180°", "reasons": ["sum of ∠s in △"]},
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
            [f"{adj_int}^\\circ", f"{180 - a}^\\circ", f"{e + a}^\\circ", f"{x_val + 8}^\\circ"],
            rng,
            wrap_math=True,
        )
        misconceptions = {
            f"{adj_int}° | {reason}": "Subtracting the exterior angle from $180^\\circ$ gives the adjacent interior angle, not the opposite interior angle.",
            f"{e + a}° | {reason}": f"Since ${var} + {a}^\\circ = {e}^\\circ$, subtract ${a}^\\circ$ from ${e}^\\circ$.",
        }
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex=f"Step 1: Set the sum of the opposite interior angles equal to the exterior angle: ${var} + {a}^\\circ = {e}^\\circ$.",
                expected_sub_answer_exprs=[f"{var} + {a}° = {e}° | {reason}"],
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex=f"Step 2: Subtract ${a}^\\circ$ from ${e}^\\circ$ (include $^\\circ$) and select $\\text{{ext. }}\\angle\\text{{ of }}\\triangle$.",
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
            "accepted_reasons": [reason, "sum of ∠s in △"],
            "mc_options": mc_options,
            "correct_opt": correct_opt,
            "misconceptions": misconceptions,
            "socratic": socratic,
        }

    if task_id == "triangle_ext_algebraic_sr":
        a_l, b_l, c_l, d_l = params["a_l"], params["b_l"], params["c_l"], params["d_l"]
        x_val, p, q, c, pq_sum = (
            int(params["x_val"]),
            int(params["p"]),
            int(params["q"]),
            int(params["c"]),
            int(params["pq_sum"]),
        )
        reason = "ext. ∠ of △"
        c_disp = _fmt_const_deg(c)
        c_plain = _fmt_const_plain_deg(c)
        prompt = (
            f"In $\\triangle {a_l}{b_l}{c_l}$, exterior angle $\\angle {a_l}{c_l}{d_l}$ is $3{var} {c_disp}$, "
            f"while $\\angle {a_l}$ is ${var} + {p}^\\circ$ and $\\angle {b_l}$ is ${var} + {q}^\\circ$. "
            f"Solve for ${var}$ with reason."
        )
        steps = [
            f"$3{var} {c_disp} = {var} + {p}^\\circ + {var} + {q}^\\circ \\ (\\text{{ext. }}\\angle\\text{{ of }}\\triangle)$",
            f"$3{var} {c_disp} = 2{var} + {pq_sum}^\\circ$",
            f"${var} = {x_val}^\\circ$",
        ]
        bank = _build_reason_bank(reason, _TRIANGLE_REASON_DISTRACTORS, rng)
        retry_spec = {
            "steps": [
                {
                    "row_id": "s1",
                    "label": "Geometric Equation & Reason",
                    "equation": f"3{var} {c_plain} = ({var} + {p}°) + ({var} + {q}°)",
                    "require_equation": True,
                    "require_reason": True,
                    "reason": reason,
                },
                {
                    "row_id": "s2",
                    "label": "Collect Like Terms",
                    "equation": f"3{var} {c_plain} = 2{var} + {pq_sum}°",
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
            {"equation": f"3{var} {c_plain} = {var} + {p}° + {var} + {q}°", "reasons": [reason]},
            {"equation": f"{var} + {p}° + {var} + {q}° = 3{var} {c_plain}", "reasons": [reason]},
            {"equation": f"3{var} {c_plain} = 2{var} + {pq_sum}°", "reasons": [reason]},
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
        sign_trap = abs(pq_sum + c)
        if sign_trap == x_val:
            sign_trap = x_val + 8
        mc_options, correct_opt = build_mc_options(
            f"{x_val}^\\circ",
            [f"{sign_trap}^\\circ", f"{pq_sum}^\\circ", f"{x_val + 6}^\\circ", f"{x_val - 4}^\\circ"],
            rng,
            wrap_math=True,
        )
        misconceptions = {
            f"{sign_trap}° | {reason}": "Check the sign when balancing the constant term across the equals sign.",
            f"{pq_sum}° | {reason}": f"Move the constant ${c_disp}$ across the equals sign to solve $3{var} {c_disp} = 2{var} + {pq_sum}^\\circ$.",
        }
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex=f"Step 1: Equate the exterior angle to the sum of both opposite interior angles and simplify the RHS to $2{var} + {pq_sum}^\\circ$.",
                expected_sub_answer_exprs=[f"3{var} {c_plain} = 2{var} + {pq_sum}° | {reason}"],
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex=f"Step 2: Balance to isolate ${var}$ (include $^\\circ$) and choose the reason $\\text{{ext. }}\\angle\\text{{ of }}\\triangle$.",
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

    if task_id == "triangle_isosceles_find_base_calc":
        p_l, q_l, r_l = params["p_l"], params["q_l"], params["r_l"]
        apex, rem, x_val = int(params["apex"]), int(params["rem"]), int(params["x_val"])
        reason = "sum of ∠s in △"
        prompt = (
            f"In isosceles $\\triangle {p_l}{q_l}{r_l}$, side ${p_l}{q_l}$ equals side ${p_l}{r_l}$ "
            f"and apex angle $\\angle {p_l}$ is ${apex}^\\circ$. Calculate base angle "
            f"${var} = \\angle {q_l}$ (include $^\\circ$) and select the SA CAPS reason."
        )
        steps = [
            f"$\\angle {r_l} = {var} \\quad (\\angle\\text{{s opp. equal sides}})$",
            f"${var} + {var} + {apex}^\\circ = 180^\\circ \\quad (\\text{{sum of }}\\angle\\text{{s in }}\\triangle)$",
            f"$2{var} = {rem}^\\circ$",
            f"${var} = {x_val}^\\circ$",
        ]
        bank = _build_reason_bank(reason, _TRIANGLE_REASON_DISTRACTORS, rng)
        retry_spec = {
            "steps": [
                {
                    "row_id": "s1",
                    "label": "Geometric Equation & Reason",
                    "equation": f"{var} + {var} + {apex}° = 180°",
                    "require_equation": True,
                    "require_reason": True,
                    "reason": reason,
                },
                {
                    "row_id": "s2",
                    "label": "Combine Base Angles",
                    "equation": f"2{var} = {rem}°",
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
            {"equation": f"{var} + {var} + {apex}° = 180°", "reasons": [reason, "∠s opp. equal sides", "base ∠s of isos. △"]},
            {"equation": f"2{var} + {apex}° = 180°", "reasons": [reason, "∠s opp. equal sides", "base ∠s of isos. △"]},
        ]
        accepted_reasons = [reason, "∠s opp. equal sides", "base ∠s of isos. △"]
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
            accepted_reasons=accepted_reasons,
            accepted_paths=accepted_setups,
            retry_working_spec=retry_spec,
        )
        mc_options, correct_opt = build_mc_options(
            f"{x_val}^\\circ",
            [f"{rem}^\\circ", f"{apex}^\\circ", f"{180 - 2 * apex}^\\circ", f"{x_val + 8}^\\circ"],
            rng,
            wrap_math=True,
        )
        misconceptions = {
            f"{rem}° | {reason}": "Subtracting the apex angle from $180^\\circ$ gives both base angles combined — divide by $2$.",
            f"{apex}° | {reason}": "The equal base angles are opposite the equal sides, not equal to the apex angle.",
        }
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex=f"Step 1: Both base angles equal ${var}$, so $2{var} + {apex}^\\circ = 180^\\circ$ ($\\text{{sum of }}\\angle\\text{{s in }}\\triangle$).",
                expected_sub_answer_exprs=[f"2{var} + {apex}° = 180° | {reason}"],
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex=f"Step 2: Divide ${rem}^\\circ$ by $2$ to find one base angle ${var}$ (include $^\\circ$) and select the SA CAPS reason.",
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
            "accepted_reasons": accepted_reasons,
            "mc_options": mc_options,
            "correct_opt": correct_opt,
            "misconceptions": misconceptions,
            "socratic": socratic,
        }

    # triangle_sum_algebraic_sr
    p_l, q_l, r_l = params["p_l"], params["q_l"], params["r_l"]
    x_val, c1, a, const_sum, rhs_val = (
        int(params["x_val"]),
        int(params["c1"]),
        int(params["a"]),
        int(params["const_sum"]),
        int(params["rhs_val"]),
    )
    reason = "sum of ∠s in △"
    c1_disp = _fmt_const_deg(c1)
    c1_plain = _fmt_const_plain_deg(c1)
    prompt = (
        f"In $\\triangle {p_l}{q_l}{r_l}$, the three interior angles are $2{var} {c1_disp}$, "
        f"${var}$, and ${a}^\\circ$. Solve for ${var}$ and select the SA CAPS reason."
    )
    steps = [
        f"$2{var} {c1_disp} + {var} + {a}^\\circ = 180^\\circ \\ (\\text{{sum of }}\\angle\\text{{s in }}\\triangle)$",
        f"$3{var} + {const_sum}^\\circ = 180^\\circ$",
        f"$3{var} = {rhs_val}^\\circ$",
        f"${var} = {x_val}^\\circ$",
    ]
    bank = _build_reason_bank(reason, _TRIANGLE_REASON_DISTRACTORS, rng)
    retry_spec = {
        "steps": [
            {
                "row_id": "s1",
                "label": "Geometric Equation & Reason",
                "equation": f"2{var} {c1_plain} + {var} + {a}° = 180°",
                "require_equation": True,
                "require_reason": True,
                "reason": reason,
            },
            {
                "row_id": "s2",
                "label": "Collect Like Terms",
                "equation": f"3{var} + {const_sum}° = 180°",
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
        {"equation": f"2{var} {c1_plain} + {var} + {a}° = 180°", "reasons": [reason]},
        {"equation": f"3{var} + {const_sum}° = 180°", "reasons": [reason]},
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
    mc_options, correct_opt = build_mc_options(
        f"{x_val}^\\circ",
        [f"{rhs_val}^\\circ", f"{int(params['ang1'])}^\\circ", f"{x_val + 6}^\\circ", f"{x_val - 4}^\\circ"],
        rng,
        wrap_math=True,
    )
    misconceptions = {
        f"{rhs_val}° | {reason}": f"Remember to divide both sides of $3{var} = {rhs_val}^\\circ$ by $3$.",
        f"{int(params['ang1'])}° | {reason}": f"Solve for ${var}$ itself rather than $2{var} {c1_disp}$.",
    }
    socratic = [
        SocraticStepServerOnly(
            step_index=0,
            hint_sa_latex=f"Step 1: Sum all three angles to $180^\\circ$ and collect like terms: $3{var} + {const_sum}^\\circ = 180^\\circ$.",
            expected_sub_answer_exprs=[f"3{var} + {const_sum}° = 180° | {reason}"],
        ),
        SocraticStepServerOnly(
            step_index=1,
            hint_sa_latex=f"Step 2: Divide ${rhs_val}^\\circ$ by $3$ (include $^\\circ$) and select $\\text{{sum of }}\\angle\\text{{s in }}\\triangle$.",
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
    diagram = _build_diagram(task_id, we_params, seed)

    if task_id == "triangle_classify_mcq":
        p_l, q_l, r_l = we_params["p_l"], we_params["q_l"], we_params["r_l"]
        a, b, c = int(we_params["a"]), int(we_params["b"]), int(we_params["c"])
        ab_sum = a + b
        safe_var = _pick_safe_variable(random.Random(seed + 41), (p_l, q_l, r_l))
        return build_geometry_worked_example(
            rule_summary_sa_latex=_RULE_SUMMARY,
            example_prompt_sa_latex=(
                f"In $\\triangle {p_l}{q_l}{r_l}$, $\\angle {p_l} = {a}^\\circ$ and $\\angle {q_l} = {b}^\\circ$. "
                f"Find the third angle ${safe_var} = \\angle {r_l}$ before classifying $\\triangle {p_l}{q_l}{r_l}$ by sides and angles."
            ),
            solution_steps=[
                f"${safe_var} + {a}^\\circ + {b}^\\circ = 180^\\circ$ (sum of $\\angle$s in $\\triangle$)",
                f"${safe_var} = 180 - {ab_sum}$",
            ],
            step_labels=[
                "Use interior angle sum to check all three angles",
                "Subtract the two known angles from 180°",
            ],
            step_highlight_ids=[["ang_p", "ang_q", "ang_r"], ["ang_r", r_l]],
            faded_step_prompt_latex=f"${safe_var} = \\square^\\circ$",
            faded_step_canonical_answer=str(c),
            notebook_title=spec_title,
            diagram_spec=diagram,
        )

    var = we_params["unknown_var"]

    if task_id == "triangle_interior_sum_sr":
        p_l, q_l, r_l = we_params["p_l"], we_params["q_l"], we_params["r_l"]
        a, b, ab_sum, x_val = (
            int(we_params["a"]),
            int(we_params["b"]),
            int(we_params["ab_sum"]),
            int(we_params["x_val"]),
        )
        return build_geometry_worked_example(
            rule_summary_sa_latex=_RULE_SUMMARY,
            example_prompt_sa_latex=(
                f"In $\\triangle {p_l}{q_l}{r_l}$, $\\angle {p_l}$ is ${a}^\\circ$ and "
                f"$\\angle {q_l}$ is ${b}^\\circ$. Find ${var} = \\angle {r_l}$ and select the SA CAPS reason."
            ),
            solution_steps=[
                f"${var} + {a}^\\circ + {b}^\\circ = 180^\\circ$ (sum of $\\angle$s in $\\triangle$)",
                f"${var} = 180 - {ab_sum}$",
            ],
            step_labels=[
                "Sum the three interior angles to 180°",
                "Subtract the combined known angles from 180°",
            ],
            step_highlight_ids=[["ang_p", "ang_q", "ang_r"], ["ang_r", r_l]],
            faded_step_prompt_latex=f"${var} = \\square^\\circ$",
            faded_step_canonical_answer=str(x_val),
            notebook_title=spec_title,
            diagram_spec=diagram,
        )

    if task_id == "triangle_right_angle_sr":
        d_l, e_l, f_l = we_params["d_l"], we_params["e_l"], we_params["f_l"]
        a, sum_known, x_val = int(we_params["a"]), int(we_params["sum_known"]), int(we_params["x_val"])
        return build_geometry_worked_example(
            rule_summary_sa_latex=_RULE_SUMMARY,
            example_prompt_sa_latex=(
                f"In right-angled $\\triangle {d_l}{e_l}{f_l}$, $\\angle {e_l}$ is $90^\\circ$ and "
                f"$\\angle {d_l}$ is ${a}^\\circ$. Find ${var} = \\angle {f_l}$ and select the SA CAPS reason."
            ),
            solution_steps=[
                f"${var} + 90^\\circ + {a}^\\circ = 180^\\circ$ (sum of $\\angle$s in $\\triangle$)",
                f"${var} = 180 - {sum_known}$",
            ],
            step_labels=[
                "Include the 90° right angle in the triangle sum",
                "Subtract the known sum from 180°",
            ],
            step_highlight_ids=[["ang_right", "ang_given", "ang_unknown"], ["ang_unknown", f_l]],
            faded_step_prompt_latex=f"${var} = \\square^\\circ$",
            faded_step_canonical_answer=str(x_val),
            notebook_title=spec_title,
            diagram_spec=diagram,
        )

    if task_id == "triangle_equilateral_algebra_sr":
        p_l, q_l, r_l = we_params["p_l"], we_params["q_l"], we_params["r_l"]
        m, c, rhs_val, x_val = (
            int(we_params["m"]),
            int(we_params["c"]),
            int(we_params["rhs_val"]),
            int(we_params["x_val"]),
        )
        return build_geometry_worked_example(
            rule_summary_sa_latex=_RULE_SUMMARY,
            example_prompt_sa_latex=(
                f"In equilateral $\\triangle {p_l}{q_l}{r_l}$, interior angle $\\angle {p_l}$ is "
                f"${m}{var} {_fmt_const_deg(c)}$. Solve for ${var}$ and select the SA CAPS reason."
            ),
            solution_steps=[
                f"${m}{var} {_fmt_const_deg(c)} = 60^\\circ$ (equilateral $\\triangle$)",
                f"${m}{var} = {rhs_val}$",
            ],
            step_labels=[
                "Each interior angle of an equilateral triangle is 60°",
                "Balance the constant term to the RHS",
            ],
            step_highlight_ids=[["seg_pq", "seg_qr", "seg_rp", "ang_p"], ["ang_p", p_l]],
            faded_step_prompt_latex=f"${var} = \\square^\\circ$",
            faded_step_canonical_answer=str(x_val),
            notebook_title=spec_title,
            diagram_spec=diagram,
        )

    if task_id == "isosceles_base_algebra_sr":
        a_l, b_l, c_l = we_params["a_l"], we_params["b_l"], we_params["c_l"]
        base_ang, m, c, rhs_val, x_val = (
            int(we_params["base_ang"]),
            int(we_params["m"]),
            int(we_params["c"]),
            int(we_params["rhs_val"]),
            int(we_params["x_val"]),
        )
        return build_geometry_worked_example(
            rule_summary_sa_latex=_RULE_SUMMARY,
            example_prompt_sa_latex=(
                f"In $\\triangle {a_l}{b_l}{c_l}$, side ${a_l}{b_l}$ equals side ${a_l}{c_l}$, "
                f"$\\angle {c_l}$ is ${base_ang}^\\circ$, and $\\angle {b_l}$ is ${m}{var} {_fmt_const_deg(c)}$. "
                f"Solve for ${var}$ and select the SA CAPS reason."
            ),
            solution_steps=[
                f"${m}{var} {_fmt_const_deg(c)} = {base_ang}^\\circ$ ($\\angle$s opp. equal sides)",
                f"${m}{var} = {rhs_val}$",
            ],
            step_labels=[
                "Equate angles opposite the equal sides",
                "Isolate the variable term",
            ],
            step_highlight_ids=[["seg_equal_1", "seg_equal_2", "ang_b", "ang_c"], ["ang_b", b_l]],
            faded_step_prompt_latex=f"${var} = \\square^\\circ$",
            faded_step_canonical_answer=str(x_val),
            notebook_title=spec_title,
            diagram_spec=diagram,
        )

    if task_id == "isosceles_converse_side_sr":
        k_l, l_l, m_l = we_params["k_l"], we_params["l_l"], we_params["m_l"]
        base_ang, m, c, side_len, rhs_val, x_val = (
            int(we_params["base_ang"]),
            int(we_params["m"]),
            int(we_params["c"]),
            int(we_params["side_len"]),
            int(we_params["rhs_val"]),
            int(we_params["x_val"]),
        )
        return build_geometry_worked_example(
            rule_summary_sa_latex=_RULE_SUMMARY,
            example_prompt_sa_latex=(
                f"In $\\triangle {k_l}{l_l}{m_l}$, both $\\angle {l_l}$ and $\\angle {m_l}$ are ${base_ang}^\\circ$. "
                f"If ${k_l}{l_l}$ is ${m}{var} {_fmt_const_num(c)}\\text{{ cm}}$ and ${k_l}{m_l}$ is ${side_len}\\text{{ cm}}$, "
                f"solve for ${var}$ with reason."
            ),
            solution_steps=[
                f"${m}{var} {_fmt_const_num(c)} = {side_len}$ (sides opp. equal $\\angle$s)",
                f"${m}{var} = {rhs_val}$",
            ],
            step_labels=[
                "Equate sides opposite the equal angles",
                "Isolate the variable term",
            ],
            step_highlight_ids=[["ang_l", "ang_m", "seg_kl", "seg_km"], ["seg_kl"]],
            faded_step_prompt_latex=f"${var} = \\square$",
            faded_step_canonical_answer=str(x_val),
            notebook_title=spec_title,
            diagram_spec=diagram,
        )

    if task_id == "exterior_angle_find_ext_sr":
        d_l, e_l, f_l, g_l = we_params["d_l"], we_params["e_l"], we_params["f_l"], we_params["g_l"]
        a, b, x_val = int(we_params["a"]), int(we_params["b"]), int(we_params["x_val"])
        return build_geometry_worked_example(
            rule_summary_sa_latex=_RULE_SUMMARY,
            example_prompt_sa_latex=(
                f"In $\\triangle {d_l}{e_l}{f_l}$, side ${e_l}{f_l}$ extends to ${g_l}$, with "
                f"$\\angle {d_l}$ of ${a}^\\circ$ and $\\angle {e_l}$ of ${b}^\\circ$. "
                f"Find ${var} = \\angle {d_l}{f_l}{g_l}$ and select the SA CAPS reason."
            ),
            solution_steps=[
                "The exterior angle equals the sum of both opposite interior angles (ext. $\\angle$ of $\\triangle$).",
                f"${var} = {a} + {b}$",
            ],
            step_labels=[
                "Apply the exterior angle theorem",
                "Add the two opposite interior angles",
            ],
            step_highlight_ids=[["ang_int_1", "ang_int_2", "ang_ext"], ["ang_ext", "seg_ext_ray"]],
            faded_step_prompt_latex=f"${var} = \\square^\\circ$",
            faded_step_canonical_answer=str(x_val),
            notebook_title=spec_title,
            diagram_spec=diagram,
        )

    if task_id == "exterior_angle_find_int_sr":
        p_l, q_l, r_l, s_l = we_params["p_l"], we_params["q_l"], we_params["r_l"], we_params["s_l"]
        a, e, x_val = int(we_params["a"]), int(we_params["e"]), int(we_params["x_val"])
        return build_geometry_worked_example(
            rule_summary_sa_latex=_RULE_SUMMARY,
            example_prompt_sa_latex=(
                f"In $\\triangle {p_l}{q_l}{r_l}$, exterior angle $\\angle {p_l}{r_l}{s_l}$ is ${e}^\\circ$ "
                f"and $\\angle {p_l}$ is ${a}^\\circ$. Find ${var} = \\angle {q_l}$ and select the SA CAPS reason."
            ),
            solution_steps=[
                f"${var} + {a}^\\circ = {e}^\\circ$ (ext. $\\angle$ of $\\triangle$)",
                f"${var} = {e} - {a}$",
            ],
            step_labels=[
                "Sum opposite interior angles to the exterior angle",
                "Subtract the known opposite interior angle",
            ],
            step_highlight_ids=[["ang_int_1", "ang_int_2", "ang_ext"], ["ang_int_2", q_l]],
            faded_step_prompt_latex=f"${var} = \\square^\\circ$",
            faded_step_canonical_answer=str(x_val),
            notebook_title=spec_title,
            diagram_spec=diagram,
        )

    if task_id == "triangle_ext_algebraic_sr":
        a_l, b_l, c_l, d_l = we_params["a_l"], we_params["b_l"], we_params["c_l"], we_params["d_l"]
        x_val, p, q, c, pq_sum = (
            int(we_params["x_val"]),
            int(we_params["p"]),
            int(we_params["q"]),
            int(we_params["c"]),
            int(we_params["pq_sum"]),
        )
        return build_geometry_worked_example(
            rule_summary_sa_latex=_RULE_SUMMARY,
            example_prompt_sa_latex=(
                f"In $\\triangle {a_l}{b_l}{c_l}$, exterior angle $\\angle {a_l}{c_l}{d_l}$ is $3{var} {_fmt_const_deg(c)}$, "
                f"while $\\angle {a_l}$ is ${var} + {p}^\\circ$ and $\\angle {b_l}$ is ${var} + {q}^\\circ$. "
                f"Solve for ${var}$ with reason."
            ),
            solution_steps=[
                f"$3{var} {_fmt_const_deg(c)} = {var} + {p}^\\circ + {var} + {q}^\\circ$ (ext. $\\angle$ of $\\triangle$)",
                f"$3{var} {_fmt_const_num(c)} = 2{var} + {pq_sum}$",
            ],
            step_labels=[
                "Equate exterior angle to sum of opposite interior angles",
                "Collect like terms on the RHS",
            ],
            step_highlight_ids=[["ang_int_1", "ang_int_2", "ang_ext"], ["ang_ext", "seg_ext_ray"]],
            faded_step_prompt_latex=f"${var} = \\square^\\circ$",
            faded_step_canonical_answer=str(x_val),
            notebook_title=spec_title,
            diagram_spec=diagram,
        )

    if task_id == "triangle_isosceles_find_base_calc":
        p_l, q_l, r_l = we_params["p_l"], we_params["q_l"], we_params["r_l"]
        apex, rem, x_val = int(we_params["apex"]), int(we_params["rem"]), int(we_params["x_val"])
        return build_geometry_worked_example(
            rule_summary_sa_latex=_RULE_SUMMARY,
            example_prompt_sa_latex=(
                f"In isosceles $\\triangle {p_l}{q_l}{r_l}$, side ${p_l}{q_l}$ equals side ${p_l}{r_l}$ "
                f"and apex angle $\\angle {p_l}$ is ${apex}^\\circ$. Calculate base angle "
                f"${var} = \\angle {q_l}$ (include the degree symbol)."
            ),
            solution_steps=[
                f"$\\angle {r_l} = {var}$ ($\\angle$s opp. equal sides)",
                f"${var} + {var} + {apex}^\\circ = 180^\\circ$ (sum of $\\angle$s in $\\triangle$)",
                f"$2{var} = {rem}$",
            ],
            step_labels=[
                "Mark both equal base angles",
                "Sum all three interior angles to 180°",
                "Subtract the apex angle from 180°",
            ],
            step_highlight_ids=[
                ["seg_equal_1", "seg_equal_2", "ang_base"],
                ["ang_apex", "ang_base"],
                ["ang_base", q_l],
            ],
            faded_step_prompt_latex=f"${var} = \\square^\\circ$",
            faded_step_canonical_answer=str(x_val),
            notebook_title=spec_title,
            diagram_spec=diagram,
        )

    # triangle_sum_algebraic_sr
    p_l, q_l, r_l = we_params["p_l"], we_params["q_l"], we_params["r_l"]
    x_val, c1, a, const_sum, rhs_val = (
        int(we_params["x_val"]),
        int(we_params["c1"]),
        int(we_params["a"]),
        int(we_params["const_sum"]),
        int(we_params["rhs_val"]),
    )
    return build_geometry_worked_example(
        rule_summary_sa_latex=_RULE_SUMMARY,
        example_prompt_sa_latex=(
            f"In $\\triangle {p_l}{q_l}{r_l}$, the three interior angles are $2{var} {_fmt_const_deg(c1)}$, "
            f"${var}$, and ${a}^\\circ$. Solve for ${var}$ and select the SA CAPS reason."
        ),
        solution_steps=[
            f"$2{var} {_fmt_const_deg(c1)} + {var} + {a}^\\circ = 180^\\circ$ (sum of $\\angle$s in $\\triangle$)",
            f"$3{var} + {const_sum}^\\circ = 180^\\circ$",
            f"$3{var} = {rhs_val}$",
        ],
        step_labels=[
            "Sum all three interior angles to 180°",
            "Collect like terms on the LHS",
            "Subtract the constant sum from 180°",
        ],
        step_highlight_ids=[["ang_1", "ang_2", "ang_3"], ["ang_1", "ang_2"], ["ang_2", q_l]],
        faded_step_prompt_latex=f"${var} = \\square^\\circ$",
        faded_step_canonical_answer=str(x_val),
        notebook_title=spec_title,
        diagram_spec=diagram,
    )


@register_node_generator(NODE_ID)
class TrianglesAndExteriorAngleGenerator(QuestionGenerator):
    """Atomic micro-generator for gr9_ssg_001: Triangles and Exterior Angle of a Triangle."""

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
            cand_rng = make_rng(NODE_ID, cognitive_level, eff_seed, salt=719 + retry * 17)
            cand_sub = None if task_id == "triangle_classify_mcq" else sub_variant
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
            if task_id == "triangle_classify_mcq" and cand.get("variant") == params.get("variant"):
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
            fallback_base=int(params.get("x_val", 50)),
            reason_suffix=reason_suffix,
        )

        worked_example = _build_worked_example(
            task_id,
            we_params,
            seed=eff_seed + 600,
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
