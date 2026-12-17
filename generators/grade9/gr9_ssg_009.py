"""Standalone micro-generator for gr9_ssg_009: Parallel Lines Cut by a Transversal."""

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

NODE_ID = "gr9_ssg_009"

_RULE_SUMMARY = (
    "**Parallel Lines Cut by a Transversal (SA CAPS):**\n"
    "1. **Check Arrows First:** Never assume lines are parallel unless matching arrows are marked on the diagram.\n"
    "2. **F, Z/N, and U Rules:** Corresponding angles (F-shape) and alternate angles (Z/N-shape) are equal; co-interior angles (U-shape) add up to $180^\\circ$. Always name the parallel lines (e.g. $\\text{alt. }\\angle\\text{s; }AB \\parallel CD$).\n"
    "3. **Multi-Step Riders:** Through a zigzag crook, construct a named auxiliary parallel line to split the angle into two alternate angles."
)

_TIER_SLOTS: dict[int, list[tuple[str, str | None]]] = {
    1: [
        ("parallel_corr_numeric_sr", None),
        ("parallel_alt_numeric_sr", None),
    ],
    2: [
        ("parallel_coint_numeric_sr", None),
        ("parallel_triangle_between_calc", None),
    ],
    3: [
        ("parallel_algebraic_coint_sr", None),
        ("parallel_algebraic_alt_sr", None),
        ("parallel_algebraic_corr_sr", None),
    ],
    4: [
        ("parallel_zigzag_crook_calc", None),
        ("parallel_triangle_between_sr", None),
    ],
}

_PARALLEL_LETTER_SETS: tuple[tuple[str, str, str, str, str, str, str, str], ...] = (
    ("A", "B", "C", "D", "E", "F", "P", "Q"),
    ("P", "Q", "R", "S", "T", "U", "M", "N"),
    ("K", "L", "M", "N", "E", "F", "G", "H"),
    ("D", "E", "F", "G", "H", "J", "S", "T"),
    ("U", "V", "W", "Z", "E", "F", "P", "Q"),
)

# Each entry includes two distinct auxiliary construction line letters (aux1, aux2)
# disjoint from (a_l, b_l, c_l, d_l, p_l, g_l, q_l).
_CROOK_LETTER_SETS: tuple[tuple[str, str, str, str, str, str, str, str, str], ...] = (
    ("A", "B", "C", "D", "P", "G", "Q", "E", "F"),
    ("K", "L", "M", "N", "S", "H", "T", "E", "F"),
    ("E", "F", "J", "H", "P", "G", "R", "S", "T"),
    ("U", "V", "W", "Z", "P", "M", "Q", "E", "F"),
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

    if task_id in ("parallel_corr_numeric_sr", "parallel_alt_numeric_sr", "parallel_coint_numeric_sr"):
        if task_id == "parallel_corr_numeric_sr":
            pool = (48, 52, 54, 58, 62, 66, 72, 74, 108, 114, 118, 122, 126, 128)
            salt = 23
        elif task_id == "parallel_alt_numeric_sr":
            pool = (48, 52, 54, 58, 62, 64, 68, 72, 106, 112, 118, 126, 128, 132)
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
            "require_degree_symbol": True,
            "answer_unit": "°",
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
            "require_degree_symbol": True,
            "answer_unit": "°",
        }

    if task_id in ("parallel_algebraic_alt_sr", "parallel_algebraic_corr_sr"):
        clean_set = set(range(48, 77)) | set(range(104, 133))
        b1_choices = (-30, -24, -18, -12, -8) if task_id == "parallel_algebraic_alt_sr" else (-28, -22, -16, -10, -6)
        salt = 41 if task_id == "parallel_algebraic_alt_sr" else 59
        valid_eq: list[tuple[int, int, int, int, int, int]] = []
        for a2 in (1, 2):
            for diff in (1, 2):
                a1 = a2 + diff
                for x_val in (22, 26, 28, 32, 34, 38, 42):
                    for b1 in b1_choices:
                        b2 = diff * x_val + b1
                        ang = a1 * x_val + b1
                        if b2 == 0 or abs(b2) > 50 or ang not in clean_set:
                            continue
                        if a1 == 3 and b1 == -40 and a2 == 2 and b2 == -10:
                            continue
                        valid_eq.append((a1, a2, diff, x_val, b1, b2))
        a1, a2, diff, x_val, b1, b2 = pick_from_pool(valid_eq, NODE_ID, seed, rng, salt=salt, occ=occ)
        a_l, b_l, c_l, d_l, e_l, f_l, p_l, q_l = _pick_letters(
            _PARALLEL_LETTER_SETS, seed, occ, salt=salt
        )
        var = _pick_safe_variable(rng, (a_l, b_l, c_l, d_l, e_l, f_l, p_l, q_l))
        return {
            "a1": a1,
            "a2": a2,
            "diff": diff,
            "x_val": x_val,
            "b1": b1,
            "b2": b2,
            "rhs_val": b2 - b1,
            "ang": a1 * x_val + b1,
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
            "require_degree_symbol": True,
            "answer_unit": "°",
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
        a_l, b_l, c_l, d_l, p_l, g_l, q_l, aux1, aux2 = _pick_letters(
            _CROOK_LETTER_SETS, seed, occ, salt=43
        )
        var = _pick_safe_variable(rng, (a_l, b_l, c_l, d_l, p_l, g_l, q_l, aux1, aux2))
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
            "aux1": aux1,
            "aux2": aux2,
            "aux_line": f"{aux1}{aux2}",
            "unknown_var": var,
            "require_degree_symbol": True,
            "answer_unit": "°",
        }

    if task_id in ("parallel_triangle_between_calc", "parallel_triangle_between_sr"):
        valid_t: list[tuple[int, int]] = []
        for a in (42, 46, 52, 56, 62, 68):
            for b in (44, 48, 54, 58, 64):
                x_val = 180 - a - b
                if a != b and 42 <= x_val <= 76:
                    valid_t.append((a, b))
        salt = 47 if task_id == "parallel_triangle_between_calc" else 53
        a, b = pick_from_pool(valid_t, NODE_ID, seed, rng, salt=salt, occ=occ)
        a_l, b_l, c_l, d_l, p_l, q_l, r_l = _pick_letters(
            _TRI_PAR_LETTER_SETS, seed, occ, salt=salt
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
            "line1": f"{a_l}{b_l}",
            "line2": f"{c_l}{d_l}",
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
    """Construct a validated, Option-B-compliant diagram_spec for any gr9_ssg_009 task."""

    def _candidate(s: int, attempt: int) -> dict[str, Any]:
        rng = random.Random(s * 1009 + attempt * 97 + (503 if is_worked_example else 17))
        rot_deg = _stratified_rot(s, attempt, rng)
        flip_x = bool((s + attempt) % 2 == 1)
        flip_y = bool(((s // 2) + attempt) % 2 == 1)

        if task_id in (
            "parallel_corr_numeric_sr",
            "parallel_alt_numeric_sr",
            "parallel_coint_numeric_sr",
            "parallel_algebraic_coint_sr",
            "parallel_algebraic_alt_sr",
            "parallel_algebraic_corr_sr",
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
            elif task_id == "parallel_algebraic_corr_sr":
                phi = int(params["ang"])
                lbl_1 = _fmt_linear_diagram(int(params["a1"]), var, int(params["b1"]))
                lbl_2 = _fmt_linear_diagram(int(params["a2"]), var, int(params["b2"]))
                pair_kind = "corr"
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
                    make_angle(p_l, b_l, q_l, arc_count=0, radius=24.0, label=lbl_1, angle_id="ang_1"),
                    make_angle(
                        q_l, d_l, f_l, arc_count=0, radius=24.0, label=lbl_2, highlight=True, angle_id="ang_2"
                    ),
                ]
            elif pair_kind == "alt":
                angles = [
                    make_angle(p_l, b_l, q_l, arc_count=0, radius=24.0, label=lbl_1, angle_id="ang_1"),
                    make_angle(
                        q_l, c_l, p_l, arc_count=0, radius=24.0, label=lbl_2, highlight=True, angle_id="ang_2"
                    ),
                ]
            else:
                angles = [
                    make_angle(p_l, b_l, q_l, arc_count=0, radius=24.0, label=lbl_1, angle_id="ang_1"),
                    make_angle(
                        q_l, d_l, p_l, arc_count=0, radius=24.0, label=lbl_2, highlight=True, angle_id="ang_2"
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
                    p_l, b_l, g_l, arc_count=0, radius=22.0, label=format_sa_angle_label(alpha, 0), angle_id="ang_upper"
                ),
                make_angle(
                    q_l, d_l, g_l, arc_count=0, radius=22.0, label=format_sa_angle_label(beta, 0), angle_id="ang_lower"
                ),
                make_angle(
                    g_l, p_l, q_l, arc_count=0, radius=24.0, label=var, highlight=True, angle_id="ang_crook"
                ),
            ]
            raw = build_diagram_spec(
                alt_text=f"Parallel lines {a_l}{b_l} and {c_l}{d_l} with crook {p_l}{g_l}{q_l}, angles {alpha}°, {beta}°, and unknown {var} at {g_l}.",
                points=points,
                segments=segments,
                angles=angles,
            )
            return transform_diagram_spec(raw, rotation_deg=rot_deg, flip_x=flip_x, flip_y=flip_y, margin=22.0)

        # parallel_triangle_between_calc & parallel_triangle_between_sr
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
                p_l, a_l, q_l, arc_count=0, radius=22.0, label=format_sa_angle_label(ang_a, 0), angle_id="ang_alt"
            ),
            make_angle(
                r_l, p_l, q_l, arc_count=0, radius=22.0, label=format_sa_angle_label(ang_b, 0), angle_id="ang_base"
            ),
            make_angle(
                p_l, q_l, r_l, arc_count=0, radius=22.0, label=var, highlight=True, angle_id="ang_unknown"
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

    if task_id in ("parallel_corr_numeric_sr", "parallel_alt_numeric_sr", "parallel_coint_numeric_sr"):
        l1, l2, tr = params["line1"], params["line2"], params["trans"]
        var, a, x_val = params["unknown_var"], int(params["a"]), int(params["x_val"])
        corr_r = format_parallel_reason("corr", l1, l2)
        alt_r = format_parallel_reason("alt", l1, l2)
        coint_r = format_parallel_reason("co-int", l1, l2)
        if task_id == "parallel_corr_numeric_sr":
            reason = corr_r
            role_word, prep_word = "corresponding", "to"
            steps = [f"${var} = {a}^\\circ \\quad (\\text{{corr. }}\\angle\\text{{s; }}{l1} \\parallel {l2})$"]
            retry_spec = {
                "min_rows": 1,
                "steps": [
                    {
                        "row_id": "s1",
                        "label": "Geometric Equation & Reason",
                        "equation": f"{var} = {a}°",
                        "require_equation": True,
                        "require_reason": True,
                        "reason": corr_r,
                        "unit_suffix": "°",
                    },
                ],
            }
            accepted_setups = [
                {"equation": f"{var} = {a}°", "reasons": [corr_r]},
                {"equation": f"{a}° = {var}", "reasons": [corr_r]},
            ]
            accepted_reasons = [corr_r]
            misc_1 = (
                f"{180 - a}° | {reason}",
                "Corresponding angles (F-shape) between parallel lines are equal — do not subtract from $180^\\circ$.",
            )
            misc_2 = (
                f"{a + 10}° | {reason}",
                f"Corresponding angles on ${l1} \\parallel {l2}$ have the exact same measure.",
            )
            step1_expr = f"{var} = {a}° | {corr_r}"
        elif task_id == "parallel_alt_numeric_sr":
            reason = alt_r
            role_word, prep_word = "alternate", "to"
            steps = [f"${var} = {a}^\\circ \\quad (\\text{{alt. }}\\angle\\text{{s; }}{l1} \\parallel {l2})$"]
            retry_spec = {
                "min_rows": 1,
                "steps": [
                    {
                        "row_id": "s1",
                        "label": "Geometric Equation & Reason",
                        "equation": f"{var} = {a}°",
                        "require_equation": True,
                        "require_reason": True,
                        "reason": alt_r,
                        "unit_suffix": "°",
                    },
                ],
            }
            accepted_setups = [
                {"equation": f"{var} = {a}°", "reasons": [alt_r]},
                {"equation": f"{a}° = {var}", "reasons": [alt_r]},
            ]
            accepted_reasons = [alt_r]
            misc_1 = (
                f"{180 - a}° | {reason}",
                "Alternate angles (Z-shape) between parallel lines are equal — do not subtract from $180^\\circ$.",
            )
            misc_2 = (
                f"{a + 10}° | {reason}",
                f"Alternate angles between ${l1} \\parallel {l2}$ are equal.",
            )
            step1_expr = f"{var} = {a}° | {alt_r}"
        else:
            reason = coint_r
            role_word, prep_word = "co-interior", "with"
            steps = [
                f"${var} + {a}^\\circ = 180^\\circ \\quad (\\text{{co-int. }}\\angle\\text{{s; }}{l1} \\parallel {l2})$",
                f"${var} = 180^\\circ - {a}^\\circ$",
                f"${var} = {x_val}^\\circ$",
            ]
            retry_spec = {
                "steps": [
                    {
                        "row_id": "s1",
                        "label": "Geometric Equation & Reason",
                        "equation": f"{var} + {a}° = 180°",
                        "require_equation": True,
                        "require_reason": True,
                        "reason": coint_r,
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
            # Multi-path acceptance: direct co-interior U-shape OR corresponding/alternate + straight line
            accepted_setups = [
                {"equation": f"{var} + {a}° = 180°", "reasons": [coint_r]},
                {"equation": f"{a}° + {var} = 180°", "reasons": [coint_r]},
                {"equation": f"{var} = 180° - {a}°", "reasons": [coint_r, "∠s on a str. line"]},
            ]
            accepted_reasons = [coint_r, "∠s on a str. line"]
            misc_1 = (
                f"{a}° | {reason}",
                "Co-interior angles (U-shape) add up to $180^\\circ$ rather than being equal.",
            )
            misc_2 = (
                f"{360 - a}° | {reason}",
                "Co-interior angles between parallel lines sum to $180^\\circ$, not $360^\\circ$.",
            )
            step1_expr = f"{var} + {a}° = 180° | {coint_r}"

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
            [f"{180 - x_val}^\\circ", f"{360 - a}^\\circ", f"{x_val + 12}^\\circ", f"{abs(90 - a)}^\\circ"],
            rng,
            wrap_math=True,
        )
        misconceptions = {misc_1[0]: misc_1[1], misc_2[0]: misc_2[1]}
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex=f"Step 1: Trace the parallel-line shape between ${l1} \\parallel {l2}$ and write the angle equation with its SA CAPS reason.",
                expected_sub_answer_exprs=[step1_expr],
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex=f"Step 2: Give ${var} = {x_val}^\\circ$ (with $^\\circ$) and select the reason naming ${l1} \\parallel {l2}$.",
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
        e1_p = _fmt_linear_diagram(a1, var, b1)
        e2_p = _fmt_linear_diagram(a2, var, b2)
        corr_r = format_parallel_reason("corr", l1, l2)
        alt_r = format_parallel_reason("alt", l1, l2)
        coint_r = format_parallel_reason("co-int", l1, l2)
        prompt = (
            f"Lines ${l1} \\parallel {l2}$ have co-interior angles ${e1}$ and ${e2}$. "
            f"Solve for ${var}$ and select the SA CAPS reason."
        )
        steps = [
            f"${e1} + {e2} = 180^\\circ$ (co-int. $\\angle$s; ${l1} \\parallel {l2}$)",
            f"${sum_a}{var} {_fmt_const_deg(sum_b)} = 180^\\circ$",
            f"${sum_a}{var} = {rhs_val}^\\circ$",
            f"${var} = {x_val}^\\circ$",
        ]
        bank = _build_reason_bank(
            coint_r,
            (corr_r, alt_r, "vert. opp. ∠s", "∠s on a str. line"),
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
                    "reason": coint_r,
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
            {"equation": f"{e1_p} + {e2_p} = 180°", "reasons": [coint_r]},
            {"equation": f"{e2_p} + {e1_p} = 180°", "reasons": [coint_r]},
            {"equation": f"{sum_a}{var} {_fmt_const_plain(sum_b)} = 180°", "reasons": [coint_r]},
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
            accepted_paths=accepted_setups,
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
            f"{wrong_eq}° | {coint_r}": "Co-interior angles sum to $180^\\circ$; do not set the two expressions equal.",
            f"{rhs_val}° | {coint_r}": f"Remember to divide both sides of ${sum_a}{var} = {rhs_val}^\\circ$ by ${sum_a}$.",
        }
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex=f"Step 1: Add both co-interior angles to $180^\\circ$: ${e1} + {e2} = 180^\\circ$ ($\\text{{co-int. }}\\angle\\text{{s; }}{l1} \\parallel {l2}$).",
                expected_sub_answer_exprs=[f"{e1_p} + {e2_p} = 180° | {coint_r}"],
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex=f"Step 2: Divide ${rhs_val}^\\circ$ by ${sum_a}$ and include $^\\circ$.",
                expected_sub_answer_exprs=[f"{x_val}° | {coint_r}"],
            ),
        ]
        return {
            "prompt": prompt,
            "target_list": [f"{x_val}° | {coint_r}"],
            "steps": steps,
            "diagram": diagram,
            "sr_spec": sr_spec,
            "retry_spec": retry_spec,
            "accepted_setups": accepted_setups,
            "accepted_reasons": [coint_r],
            "mc_options": mc_options,
            "correct_opt": correct_opt,
            "misconceptions": misconceptions,
            "socratic": socratic,
        }

    if task_id in ("parallel_algebraic_alt_sr", "parallel_algebraic_corr_sr"):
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
        e1_p = _fmt_linear_diagram(a1, var, b1)
        e2_p = _fmt_linear_diagram(a2, var, b2)
        diff_str = var if diff == 1 else f"{diff}{var}"
        corr_r = format_parallel_reason("corr", l1, l2)
        alt_r = format_parallel_reason("alt", l1, l2)
        coint_r = format_parallel_reason("co-int", l1, l2)
        is_alt = task_id == "parallel_algebraic_alt_sr"
        reason = alt_r if is_alt else corr_r
        role_word = "alternate" if is_alt else "corresponding"
        reason_tex = f"\\text{{alt. }}\\angle\\text{{s; }}{l1} \\parallel {l2}" if is_alt else f"\\text{{corr. }}\\angle\\text{{s; }}{l1} \\parallel {l2}"
        prompt = (
            f"Lines ${l1} \\parallel {l2}$ have {role_word} angles ${e1}$ and ${e2}$. "
            f"Solve for ${var}$ and select the SA CAPS reason."
        )
        steps = [
            f"${e1} = {e2} \\quad ({reason_tex})$",
            f"${diff_str} = {rhs_val}^\\circ$",
            f"${var} = {x_val}^\\circ$",
        ]
        bank = _build_reason_bank(
            reason,
            (corr_r, alt_r, coint_r, "vert. opp. ∠s", "∠s on a str. line"),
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
            accepted_paths=accepted_setups,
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
            f"{sign_trap}° | {reason}": "Check your balancing sign when moving the constant across the equals sign.",
            f"{int(params['ang'])}° | {reason}": f"You found the angle size; the question asks for the value of ${var}$.",
        }
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex=f"Step 1: Set the {role_word} angles equal: ${e1} = {e2}$ (${reason_tex}$).",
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

    if task_id == "parallel_zigzag_crook_calc":
        a_l, b_l, c_l, d_l = params["a_l"], params["b_l"], params["c_l"], params["d_l"]
        p_l, g_l, q_l = params["p_l"], params["g_l"], params["q_l"]
        aux2, aux_line = params["aux2"], params["aux_line"]
        l1, l2 = f"{a_l}{b_l}", f"{c_l}{d_l}"
        var, a, b, x_val = params["unknown_var"], int(params["a"]), int(params["b"]), int(params["x_val"])
        alt_top = format_parallel_reason("alt", l1, aux_line)
        alt_bot = format_parallel_reason("alt", aux_line, l2)
        alt_main = format_parallel_reason("alt", l1, l2)
        corr_main = format_parallel_reason("corr", l1, l2)
        coint_main = format_parallel_reason("co-int", l1, l2)
        prompt = (
            f"Lines ${l1} \\parallel {l2}$ meet a crook at ${g_l}$ with "
            f"$\\angle {b_l}{p_l}{g_l}$ of ${a}^\\circ$ and $\\angle {d_l}{q_l}{g_l}$ of ${b}^\\circ$. "
            f"Calculate ${var} = \\angle {p_l}{g_l}{q_l}$ (include $^\\circ$) and select the SA CAPS reason."
        )
        steps = [
            f"Construct auxiliary line ${aux_line} \\parallel {l1} \\parallel {l2}$ through ${g_l}$:",
            f"$\\angle {p_l}{g_l}{aux2} = {a}^\\circ \\quad (\\text{{alt. }}\\angle\\text{{s; }}{l1} \\parallel {aux_line})$",
            f"$\\angle {q_l}{g_l}{aux2} = {b}^\\circ \\quad (\\text{{alt. }}\\angle\\text{{s; }}{aux_line} \\parallel {l2})$",
            f"${var} = {a}^\\circ + {b}^\\circ$",
            f"${var} = {x_val}^\\circ$",
        ]
        bank = _build_reason_bank(
            alt_main,
            (corr_main, coint_main, "∠s on a str. line", "sum of ∠s in △", "vert. opp. ∠s"),
            rng,
        )
        retry_spec = {
            "steps": [
                {
                    "row_id": "s1",
                    "label": "Geometric Equation & Reason",
                    "equation": f"{var} = {a}° + {b}°",
                    "require_equation": True,
                    "require_reason": True,
                    "reason": alt_main,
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
            {"equation": f"{var} = {a}° + {b}°", "reasons": [alt_main, alt_top, alt_bot]},
            {"equation": f"{var} = {b}° + {a}°", "reasons": [alt_main, alt_top, alt_bot]},
        ]
        accepted_reasons = [alt_main, alt_top, alt_bot]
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
            [f"{abs(a - b)}^\\circ", f"{180 - x_val}^\\circ", f"{360 - x_val}^\\circ", f"{x_val + 10}^\\circ"],
            rng,
            wrap_math=True,
        )
        misconceptions = {
            f"{abs(a - b)}° | {alt_main}": f"Construct ${aux_line} \\parallel {l1} \\parallel {l2}$ through ${g_l}$ and add the two alternate angles instead of subtracting.",
            f"{180 - x_val}° | {alt_main}": f"The crook angle ${var}$ at ${g_l}$ equals the sum ${a}^\\circ + {b}^\\circ$, not $180^\\circ - ({a}^\\circ + {b}^\\circ)$.",
        }
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex=f"Step 1: Construct auxiliary line ${aux_line} \\parallel {l1} \\parallel {l2}$ through ${g_l}$. It splits ${var}$ into alternate angles ${a}^\\circ$ ($\\text{{alt. }}\\angle\\text{{s; }}{l1} \\parallel {aux_line}$) and ${b}^\\circ$ ($\\text{{alt. }}\\angle\\text{{s; }}{aux_line} \\parallel {l2}$).",
                expected_sub_answer_exprs=[f"{var} = {a}° + {b}° | {alt_main}"],
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex=f"Step 2: Add ${a}^\\circ + {b}^\\circ$ (include $^\\circ$) and select the alternate-angles SA CAPS reason.",
                expected_sub_answer_exprs=[f"{x_val}° | {alt_main}"],
            ),
        ]
        return {
            "prompt": prompt,
            "target_list": [f"{x_val}° | {alt_main}"],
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

    # parallel_triangle_between_calc & parallel_triangle_between_sr
    a_l, b_l, c_l, d_l = params["a_l"], params["b_l"], params["c_l"], params["d_l"]
    p_l, q_l, r_l = params["p_l"], params["q_l"], params["r_l"]
    l1, l2 = params["line1"], params["line2"]
    var = params["unknown_var"]
    a, b, ab_sum, x_val = (
        int(params["a"]),
        int(params["b"]),
        int(params["ab_sum"]),
        int(params["x_val"]),
    )
    alt_r = format_parallel_reason("alt", l1, l2)
    tri_r = "sum of ∠s in △"
    str_r = "∠s on a str. line"
    steps = [
        f"$\\angle {p_l}{q_l}{r_l} = {a}^\\circ \\quad (\\text{{alt. }}\\angle\\text{{s; }}{l1} \\parallel {l2})$",
        f"${var} + {a}^\\circ + {b}^\\circ = 180^\\circ \\quad (\\text{{sum of }}\\angle\\text{{s in }}\\triangle)$",
        f"${var} + {ab_sum}^\\circ = 180^\\circ$",
        f"${var} = {x_val}^\\circ$",
    ]
    retry_spec = {
        "steps": [
            {
                "row_id": "s1",
                "label": "Geometric Equation & Reason",
                "equation": f"{var} + {a}° + {b}° = 180°",
                "require_equation": True,
                "require_reason": True,
                "reason": tri_r,
            },
            {
                "row_id": "s2",
                "label": "Simplify Known Sum",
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
        {"equation": f"{var} + {a}° + {b}° = 180°", "reasons": [tri_r, str_r, alt_r]},
        {"equation": f"{var} + {ab_sum}° = 180°", "reasons": [tri_r, str_r, alt_r]},
        {"equation": f"{var} = 180° - {a}° - {b}°", "reasons": [tri_r, str_r, alt_r]},
    ]
    accepted_reasons = [tri_r, str_r, alt_r]
    mc_options, correct_opt = build_mc_options(
        f"{x_val}^\\circ",
        [f"{ab_sum}^\\circ", f"{abs(a - b)}^\\circ", f"{180 - a}^\\circ", f"{x_val + 8}^\\circ"],
        rng,
        wrap_math=True,
    )
    corr_r = format_parallel_reason("corr", l1, l2)
    coint_r = format_parallel_reason("co-int", l1, l2)
    bank = _build_reason_bank(
        tri_r,
        (alt_r, str_r, corr_r, coint_r, "vert. opp. ∠s"),
        rng,
    )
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
    if task_id == "parallel_triangle_between_calc":
        prompt = (
            f"Triangle ${p_l}{q_l}{r_l}$ sits between ${l1} \\parallel {l2}$ with "
            f"$\\angle {a_l}{p_l}{q_l}$ of ${a}^\\circ$ and $\\angle {p_l}{r_l}{q_l}$ of ${b}^\\circ$. "
            f"Calculate ${var} = \\angle {q_l}{p_l}{r_l}$ (include $^\\circ$) and select the SA CAPS reason."
        )
        misconceptions = {
            f"{ab_sum}° | {tri_r}": "Subtract the sum of the two base angles from $180^\\circ$ to find the third angle of the triangle.",
            f"{180 - a}° | {tri_r}": f"Include both ${a}^\\circ$ and ${b}^\\circ$ in the interior angle sum of $\\triangle {p_l}{q_l}{r_l}$.",
        }
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex=f"Step 1: Use alternate angles between ${l1} \\parallel {l2}$ to find $\\angle {p_l}{q_l}{r_l} = {a}^\\circ$, then set up ${var} + {a}^\\circ + {b}^\\circ = 180^\\circ$.",
                expected_sub_answer_exprs=[f"{var} + {a}° + {b}° = 180° | {tri_r}"],
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex=f"Step 2: Subtract ${ab_sum}^\\circ$ from $180^\\circ$ ($\\text{{sum of }}\\angle\\text{{s in }}\\triangle$), include $^\\circ$, and select the SA CAPS reason.",
                expected_sub_answer_exprs=[f"{x_val}° | {tri_r}"],
            ),
        ]
        return {
            "prompt": prompt,
            "target_list": [f"{x_val}° | {tri_r}"],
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

    # parallel_triangle_between_sr
    prompt = (
        f"Triangle ${p_l}{q_l}{r_l}$ sits between ${l1} \\parallel {l2}$ with "
        f"$\\angle {a_l}{p_l}{q_l}$ of ${a}^\\circ$ and $\\angle {p_l}{r_l}{q_l}$ of ${b}^\\circ$. "
        f"Find ${var} = \\angle {q_l}{p_l}{r_l}$ and select the final SA CAPS reason."
    )
    misconceptions = {
        f"{ab_sum}° | {tri_r}": "Subtract the sum of the two known angles from $180^\\circ$ to find the third angle.",
        f"{180 - a}° | {tri_r}": f"Include both ${a}^\\circ$ and ${b}^\\circ$ before subtracting from $180^\\circ$.",
    }
    socratic = [
        SocraticStepServerOnly(
            step_index=0,
            hint_sa_latex=f"Step 1: Find $\\angle {p_l}{q_l}{r_l} = {a}^\\circ$ ($\\text{{alt. }}\\angle\\text{{s; }}{l1} \\parallel {l2}$), then write ${var} + {a}^\\circ + {b}^\\circ = 180^\\circ$.",
            expected_sub_answer_exprs=[f"{var} + {a}° + {b}° = 180° | {tri_r}"],
        ),
        SocraticStepServerOnly(
            step_index=1,
            hint_sa_latex=f"Step 2: Calculate $180^\\circ - {ab_sum}^\\circ$ and select the final SA CAPS reason.",
            expected_sub_answer_exprs=[f"{x_val}° | {tri_r}"],
        ),
    ]
    return {
        "prompt": prompt,
        "target_list": [f"{x_val}° | {tri_r}"],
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


def _build_worked_example(
    task_id: str,
    we_params: dict[str, Any],
    seed: int,
    spec_title: str,
) -> Any:
    """Build a concept-matched, spoiler-free InteractiveWorkedExample with diagram_spec and highlight IDs."""
    we_offset = 0
    if task_id in ("parallel_corr_numeric_sr", "parallel_alt_numeric_sr"):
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
            faded_step_prompt_latex=f"${var} = \\square^\\circ$",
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
            faded_step_prompt_latex=f"${var} = \\square^\\circ$",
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
            faded_step_prompt_latex=f"${var} = \\square^\\circ$",
            faded_step_canonical_answer=str(x_val),
            notebook_title=spec_title,
            diagram_spec=diagram,
        )

    if task_id in ("parallel_algebraic_alt_sr", "parallel_algebraic_corr_sr"):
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
        is_alt = task_id == "parallel_algebraic_alt_sr"
        role_word = "alternate" if is_alt else "corresponding"
        r_tex = f"alt. $\\angle$s; ${l1} \\parallel {l2}$" if is_alt else f"corr. $\\angle$s; ${l1} \\parallel {l2}$"
        last_eq = f"${var} = {b2} - ({b1})$" if diff == 1 else f"${diff}{var} = {rhs_val}$"
        return build_geometry_worked_example(
            rule_summary_sa_latex=_RULE_SUMMARY,
            example_prompt_sa_latex=(
                f"Lines ${l1} \\parallel {l2}$ have {role_word} angles ${e1}$ and ${e2}$. "
                f"Solve for ${var}$ and select the SA CAPS reason."
            ),
            solution_steps=[
                f"${e1} = {e2}$ ({r_tex})",
                last_eq,
            ],
            step_labels=[
                f"Set {role_word} angles equal",
                "Group variable terms and constants",
            ],
            step_highlight_ids=[
                ["seg_parallel_1", "seg_parallel_2", "ang_1", "ang_2"],
                ["ang_1", "ang_2"],
            ],
            faded_step_prompt_latex=f"${var} = \\square^\\circ$",
            faded_step_canonical_answer=str(x_val),
            notebook_title=spec_title,
            diagram_spec=diagram,
        )

    if task_id == "parallel_zigzag_crook_calc":
        a_l, b_l, c_l, d_l = we_params["a_l"], we_params["b_l"], we_params["c_l"], we_params["d_l"]
        p_l, g_l, q_l = we_params["p_l"], we_params["g_l"], we_params["q_l"]
        aux2, aux_line = we_params["aux2"], we_params["aux_line"]
        l1, l2 = f"{a_l}{b_l}", f"{c_l}{d_l}"
        var, a, b, x_val = (
            we_params["unknown_var"],
            int(we_params["a"]),
            int(we_params["b"]),
            int(we_params["x_val"]),
        )
        return build_geometry_worked_example(
            rule_summary_sa_latex=_RULE_SUMMARY,
            example_prompt_sa_latex=(
                f"Lines ${l1} \\parallel {l2}$ meet a crook at ${g_l}$ with "
                f"$\\angle {b_l}{p_l}{g_l}$ of ${a}^\\circ$ and $\\angle {d_l}{q_l}{g_l}$ of ${b}^\\circ$. "
                f"Calculate ${var} = \\angle {p_l}{g_l}{q_l}$."
            ),
            solution_steps=[
                f"Construct auxiliary line ${aux_line} \\parallel {l1} \\parallel {l2}$ through ${g_l}$: $\\angle {p_l}{g_l}{aux2} = {a}^\\circ$ (alt. $\\angle$s; ${l1} \\parallel {aux_line}$) and $\\angle {q_l}{g_l}{aux2} = {b}^\\circ$ (alt. $\\angle$s; ${aux_line} \\parallel {l2}$).",
                f"${var} = {a} + {b}$",
            ],
            step_labels=[
                "Construct a named auxiliary parallel line and apply alternate angles",
                "Add both alternate parts at the crook vertex",
            ],
            step_highlight_ids=[
                ["seg_parallel_top", "seg_parallel_bot", "ang_upper", "ang_lower"],
                ["ang_crook", g_l],
            ],
            faded_step_prompt_latex=f"${var} = \\square^\\circ$",
            faded_step_canonical_answer=str(x_val),
            notebook_title=spec_title,
            diagram_spec=diagram,
        )

    # parallel_triangle_between_calc & parallel_triangle_between_sr
    a_l, b_l, c_l, d_l = we_params["a_l"], we_params["b_l"], we_params["c_l"], we_params["d_l"]
    p_l, q_l, r_l = we_params["p_l"], we_params["q_l"], we_params["r_l"]
    l1, l2 = we_params["line1"], we_params["line2"]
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
            f"Triangle ${p_l}{q_l}{r_l}$ sits between ${l1} \\parallel {l2}$ with "
            f"$\\angle {a_l}{p_l}{q_l}$ of ${a}^\\circ$ and $\\angle {p_l}{r_l}{q_l}$ of ${b}^\\circ$. "
            f"Calculate ${var} = \\angle {q_l}{p_l}{r_l}$."
        ),
        solution_steps=[
            f"$\\angle {p_l}{q_l}{r_l} = {a}^\\circ$ (alt. $\\angle$s; ${l1} \\parallel {l2}$)",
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
        faded_step_prompt_latex=f"${var} = \\square^\\circ$",
        faded_step_canonical_answer=str(x_val),
        notebook_title=spec_title,
        diagram_spec=diagram,
    )


@register_node_generator(NODE_ID)
class ParallelLinesTransversalGenerator(QuestionGenerator):
    """Atomic micro-generator for gr9_ssg_009: Parallel Lines Cut by a Transversal."""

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
        params["accepted_paths"] = rendered["accepted_setups"]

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
