"""Standalone micro-generator for gr9_ssg_010: Proving Straight Lines and Parallel Lines (Converse Rules)."""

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
    vec_add,
    vec_scale,
    vec_sub,
)
from generators.grade9._geometry_layout import build_validated_diagram
from generators.grade9._geometry_preview import _pick_safe_variable

NODE_ID = "gr9_ssg_010"

_RULE_SUMMARY = (
    "**Proving Straight Lines and Parallel Lines — Converse Rules (SA CAPS):**\n"
    "1. **Prove a Straight Line:** If adjacent angles at a point add up to $180^\\circ$, the outer arms form a straight line ($\\text{adj. }\\angle\\text{s supp.}$). If the sum is not $180^\\circ$, it is not a straight line.\n"
    "2. **Prove Lines Parallel ($AB \\parallel CD$):** Never draw or assume parallel arrows before proving! Show equal corresponding angles ($\\text{corr. }\\angle\\text{s} =$), equal alternate angles ($\\text{alt. }\\angle\\text{s} =$), or co-interior angles summing to $180^\\circ$ ($\\text{co-int. }\\angle\\text{s supp.}$)."
)

_TIER_SLOTS: dict[int, list[tuple[str, str | None]]] = {
    1: [
        ("converse_straight_line_required_sr", None),
        ("converse_straight_line_test_mcq", "0"),
        ("converse_straight_line_required_sr", None),
        ("converse_straight_line_test_mcq", "1"),
    ],
    2: [
        ("converse_parallel_required_coint_sr", None),
        ("converse_parallel_test_mcq", "0"),
        ("converse_parallel_required_coint_sr", None),
        ("converse_parallel_test_mcq", "1"),
        ("converse_parallel_required_coint_sr", None),
        ("converse_parallel_test_mcq", "2"),
        ("converse_parallel_required_coint_sr", None),
        ("converse_parallel_test_mcq", "3"),
    ],
    3: [
        ("converse_twostep_alt_sr", None),
        ("converse_algebraic_corr_sr", None),
    ],
    4: [
        ("converse_algebraic_coint_sr", None),
        ("converse_algebraic_straight_line_sr", None),
    ],
}

_CONVERSE_PAR_LETTER_SETS: tuple[tuple[str, str, str, str, str, str, str, str], ...] = (
    ("A", "B", "C", "D", "E", "F", "P", "Q"),
    ("P", "Q", "R", "T", "U", "V", "M", "N"),
    ("K", "L", "M", "N", "E", "F", "G", "H"),
    ("D", "E", "F", "G", "H", "J", "P", "Q"),
    ("U", "V", "W", "Z", "E", "F", "P", "Q"),
)

_CONVERSE_STR_LETTER_SETS: tuple[tuple[str, str, str, str], ...] = (
    ("K", "M", "L", "N"),
    ("A", "B", "C", "D"),
    ("D", "E", "F", "G"),
    ("P", "Q", "R", "T"),
    ("U", "V", "W", "T"),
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
    if task_id == "converse_straight_line_required_sr":
        pool = (48, 52, 56, 62, 68, 72, 76, 104, 112, 118, 124, 128)
        a = int(pick_from_pool(pool, NODE_ID, seed, rng, salt=11, occ=occ))
        x_val = 180 - a
        k_l, m_l, l_l, n_l = _pick_letters(_CONVERSE_STR_LETTER_SETS, seed, occ, salt=3)
        var = _pick_safe_variable(rng, (k_l, m_l, l_l, n_l))
        return {
            "a": a,
            "x_val": x_val,
            "k_l": k_l,
            "m_l": m_l,
            "l_l": l_l,
            "n_l": n_l,
            "unknown_var": var,
            "require_degree_symbol": True,
            "answer_unit": "°",
        }

    if task_id == "converse_straight_line_test_mcq":
        variant = int(sub_variant) if sub_variant is not None else (occ % 2)
        pool = (54, 58, 66, 72, 76, 104, 112, 118, 124)
        a = int(pick_from_pool(pool, NODE_ID, seed, rng, salt=13 + variant * 5, occ=occ))
        if variant == 0:
            b = 180 - a
        else:
            delta = (12, 14, -12, -14)[(occ + (seed or 1)) % 4]
            b = 180 - a + delta
            if not (44 <= b <= 136) or (82 <= b <= 98):
                b = (192 - a) if a < 110 else (168 - a)
        k_l, m_l, l_l, n_l = _pick_letters(_CONVERSE_STR_LETTER_SETS, seed, occ, salt=7 + variant)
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

    if task_id == "converse_parallel_required_coint_sr":
        pool = (48, 54, 62, 68, 72, 76, 104, 108, 112, 118, 124, 128)
        a = int(pick_from_pool(pool, NODE_ID, seed, rng, salt=17, occ=occ))
        x_val = 180 - a
        a_l, b_l, c_l, d_l, e_l, f_l, p_l, q_l = _pick_letters(
            _CONVERSE_PAR_LETTER_SETS, seed, occ, salt=11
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

    if task_id == "converse_parallel_test_mcq":
        variant = int(sub_variant) if sub_variant is not None else (occ % 4)
        pool = (54, 58, 62, 68, 72, 108, 112, 118, 124)
        a = int(pick_from_pool(pool, NODE_ID, seed, rng, salt=23 + variant * 7, occ=occ))
        if variant == 0:
            # Co-interior supplementary -> parallel
            b = 180 - a
            pair_kind = "coint"
        elif variant == 1:
            # Co-interior NOT supplementary -> not parallel
            delta = (12, 14, -12, -14)[(occ + (seed or 1)) % 4]
            b = 180 - a + delta
            if not (44 <= b <= 136) or (82 <= b <= 98):
                b = (192 - a) if a < 110 else (168 - a)
            pair_kind = "coint"
        elif variant == 2:
            # Alternate angles equal -> parallel
            b = a
            pair_kind = "alt"
        else:
            # Corresponding angles NOT equal -> not parallel
            delta = (12, -12, 14, -14)[(occ + (seed or 1)) % 4]
            b = a + delta
            if not (44 <= b <= 136) or (82 <= b <= 98):
                b = (a + 12) if a < 70 else (a - 12)
            pair_kind = "corr"
        a_l, b_l, c_l, d_l, e_l, f_l, p_l, q_l = _pick_letters(
            _CONVERSE_PAR_LETTER_SETS, seed, occ, salt=29 + variant
        )
        return {
            "variant": variant,
            "sub_variant": str(variant),
            "pair_kind": pair_kind,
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
            "trans": f"{e_l}{f_l}",
        }

    if task_id == "converse_twostep_alt_sr":
        pool = (104, 108, 112, 116, 120, 124, 128, 132)
        c = int(pick_from_pool(pool, NODE_ID, seed, rng, salt=31, occ=occ))
        x_val = 180 - c
        a_l, b_l, c_l, d_l, e_l, f_l, p_l, q_l = _pick_letters(
            _CONVERSE_PAR_LETTER_SETS, seed, occ, salt=31
        )
        var = _pick_safe_variable(rng, (a_l, b_l, c_l, d_l, e_l, f_l, p_l, q_l))
        return {
            "c": c,
            "a": x_val,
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

    if task_id == "converse_algebraic_corr_sr":
        clean_set = set(range(48, 77)) | set(range(104, 133))
        valid_corr: list[tuple[int, int, int, int, int, int]] = []
        for a2 in (1, 2):
            for diff in (1, 2):
                a1 = a2 + diff
                for x_val in (22, 26, 28, 32, 34, 38, 42):
                    for b1 in (-30, -22, -18, -12, -8):
                        b2 = diff * x_val + b1
                        ang = a1 * x_val + b1
                        if b2 == 0 or abs(b2) > 50 or ang not in clean_set:
                            continue
                        if a1 == 3 and b1 == -24 and a2 == 2 and b2 == 12:
                            continue
                        valid_corr.append((a1, a2, diff, x_val, b1, b2))
        a1, a2, diff, x_val, b1, b2 = pick_from_pool(valid_corr, NODE_ID, seed, rng, salt=37, occ=occ)
        a_l, b_l, c_l, d_l, e_l, f_l, p_l, q_l = _pick_letters(
            _CONVERSE_PAR_LETTER_SETS, seed, occ, salt=37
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

    if task_id in ("converse_algebraic_coint_sr", "converse_algebraic_straight_line_sr"):
        clean_set = set(range(48, 77)) | set(range(104, 133))
        b1_choices = (-20, -12, -8, 8, 12, 16, 20) if task_id == "converse_algebraic_coint_sr" else (-18, -12, -8, 8, 12, 16, 20)
        salt = 41 if task_id == "converse_algebraic_coint_sr" else 43
        valid_supp: list[tuple[int, int, int, int, int]] = []
        for a1 in (2, 3, 4):
            for a2 in (1, 2):
                if a1 == a2:
                    continue
                for x_val in (24, 28, 30, 32, 36, 40, 42):
                    for b1 in b1_choices:
                        b2 = 180 - (a1 + a2) * x_val - b1
                        ang1 = a1 * x_val + b1
                        ang2 = a2 * x_val + b2
                        if b2 == 0 or abs(b2) > 40 or (b1 + b2) == 0:
                            continue
                        if ang1 not in clean_set or ang2 not in clean_set:
                            continue
                        if (b2 - b1) == x_val * (a1 - a2):
                            continue
                        if a1 == 2 and b1 == 14 and a2 == 1 and b2 == 16:
                            continue
                        valid_supp.append((a1, a2, x_val, b1, b2))
        a1, a2, x_val, b1, b2 = pick_from_pool(valid_supp, NODE_ID, seed, rng, salt=salt, occ=occ)
        if task_id == "converse_algebraic_coint_sr":
            a_l, b_l, c_l, d_l, e_l, f_l, p_l, q_l = _pick_letters(
                _CONVERSE_PAR_LETTER_SETS, seed, occ, salt=salt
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
        k_l, m_l, l_l, n_l = _pick_letters(_CONVERSE_STR_LETTER_SETS, seed, occ, salt=salt)
        var = _pick_safe_variable(rng, (k_l, m_l, l_l, n_l))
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
            "k_l": k_l,
            "m_l": m_l,
            "l_l": l_l,
            "n_l": n_l,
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
) -> dict[str, Any]:
    """Construct a validated, Option-B-compliant converse diagram with ZERO parallel arrows."""

    def _candidate(s: int, attempt: int) -> dict[str, Any]:
        rng = random.Random(s * 1009 + attempt * 97 + (503 if is_worked_example else 17))
        rot_deg = _stratified_rot(s, attempt, rng)
        flip_x = bool((s + attempt) % 2 == 1)
        flip_y = bool(((s // 2) + attempt) % 2 == 1)

        # Straight-line converse diagrams (three rays meeting at vertex M)
        if task_id in (
            "converse_straight_line_required_sr",
            "converse_straight_line_test_mcq",
            "converse_algebraic_straight_line_sr",
        ):
            k_l, m_l, l_l, n_l = params["k_l"], params["m_l"], params["l_l"], params["n_l"]
            if task_id == "converse_straight_line_required_sr":
                ang_a = int(params["a"])
                ang_b = int(params["x_val"])
                lbl_1 = format_sa_angle_label(ang_a, 0)
                lbl_2 = params["unknown_var"]
                hl2 = True
            elif task_id == "converse_straight_line_test_mcq":
                ang_a, ang_b = int(params["a"]), int(params["b"])
                lbl_1 = format_sa_angle_label(ang_a, 0)
                lbl_2 = format_sa_angle_label(ang_b, 0)
                hl2 = False
            else:
                var = params["unknown_var"]
                ang_a, ang_b = int(params["ang1"]), int(params["ang2"])
                lbl_1 = _fmt_linear_diagram(int(params["a1"]), var, int(params["b1"]))
                lbl_2 = _fmt_linear_diagram(int(params["a2"]), var, int(params["b2"]))
                hl2 = True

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
                make_angle(m_l, k_l, n_l, arc_count=0, radius=24.0, label=lbl_1, angle_id="ang_1"),
                make_angle(
                    m_l, n_l, l_l, arc_count=0, radius=24.0, label=lbl_2, highlight=hl2, angle_id="ang_2"
                ),
            ]
            raw = build_diagram_spec(
                alt_text=f"Rays {m_l}{k_l}, {m_l}{n_l}, and {m_l}{l_l} meeting at {m_l} with adjacent angles {lbl_1} and {lbl_2}.",
                points=points,
                segments=segments,
                angles=angles,
            )
            return transform_diagram_spec(raw, rotation_deg=rot_deg, flip_x=flip_x, flip_y=flip_y, margin=22.0)

        # Parallel-line converse diagrams — STRICTLY NO parallel_marks (parallel_marks=0)!
        a_l, b_l, c_l, d_l = params["a_l"], params["b_l"], params["c_l"], params["d_l"]
        e_l, f_l, p_l, q_l = params["e_l"], params["f_l"], params["p_l"], params["q_l"]

        if task_id == "converse_parallel_required_coint_sr":
            ang_a = int(params["a"])
            ang_b = int(params["x_val"])
            pair_kind = "coint"
            lbl_1 = format_sa_angle_label(ang_a, 0)
            lbl_2 = params["unknown_var"]
            hl2 = True
            qd_dir_deg = 0.0
        elif task_id == "converse_parallel_test_mcq":
            ang_a, ang_b = int(params["a"]), int(params["b"])
            pair_kind = str(params["pair_kind"])
            lbl_1 = format_sa_angle_label(ang_a, 0)
            lbl_2 = format_sa_angle_label(ang_b, 0)
            hl2 = False
            if pair_kind == "coint":
                # Interior angle PQD = ang_b -> ray QD sits at (ang_a + 180 + ang_b) mod 360
                qd_dir_deg = (float(ang_a) + 180.0 + float(ang_b)) % 360.0
            elif pair_kind == "alt":
                # Interior angle CQP = ang_b -> ray QC sits at (ang_a + 180 - ang_b), so QD is +180
                qd_dir_deg = (float(ang_a) - float(ang_b)) % 360.0
            else:
                # Corresponding angle DQF = ang_b -> ray QF is at ang_a, ray QD is at (ang_a - ang_b)
                qd_dir_deg = (float(ang_a) - float(ang_b)) % 360.0
        elif task_id == "converse_twostep_alt_sr":
            # Exterior-side angle APQ = c (on left of transversal), so BPQ = 180 - c = a.
            # Ray PB is 0 deg, ray PQ is (180 - c) deg -> angle APQ (between PA=180 and PQ=180-c) = c!
            c_ang = int(params["c"])
            ang_a = 180 - c_ang
            pair_kind = "twostep_alt"
            lbl_1 = format_sa_angle_label(c_ang, 0)
            lbl_2 = params["unknown_var"]
            hl2 = True
            qd_dir_deg = 0.0
        elif task_id == "converse_algebraic_corr_sr":
            var = params["unknown_var"]
            ang_a = int(params["ang"])
            pair_kind = "corr"
            lbl_1 = _fmt_linear_diagram(int(params["a1"]), var, int(params["b1"]))
            lbl_2 = _fmt_linear_diagram(int(params["a2"]), var, int(params["b2"]))
            hl2 = True
            qd_dir_deg = 0.0
        else:
            # converse_algebraic_coint_sr
            var = params["unknown_var"]
            ang_a = int(params["ang1"])
            pair_kind = "coint"
            lbl_1 = _fmt_linear_diagram(int(params["a1"]), var, int(params["b1"]))
            lbl_2 = _fmt_linear_diagram(int(params["a2"]), var, int(params["b2"]))
            hl2 = True
            qd_dir_deg = 0.0

        p_pt = (200.0, 88.0)
        trans_dir = point_on_ray((0.0, 0.0), float(ang_a), 1.0)
        q_pt = vec_add(p_pt, vec_scale(trans_dir, 96.0))
        a_pt = point_on_ray(p_pt, 180.0, 110.0)
        b_pt = point_on_ray(p_pt, 0.0, 114.0)
        d_pt = point_on_ray(q_pt, qd_dir_deg, 114.0)
        c_pt = point_on_ray(q_pt, (qd_dir_deg + 180.0) % 360.0, 110.0)
        e_pt = vec_sub(p_pt, vec_scale(trans_dir, 38.0))
        f_pt = vec_add(q_pt, vec_scale(trans_dir, 38.0))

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
        # CRITICAL: parallel_marks=0 (never draw parallel arrows on unproved lines!)
        segments = [
            make_segment(a_l, b_l, arrows="both", parallel_marks=0, seg_id="seg_line_1"),
            make_segment(c_l, d_l, arrows="both", parallel_marks=0, seg_id="seg_line_2"),
            make_segment(e_l, f_l, arrows="both", seg_id="seg_transversal"),
        ]
        if pair_kind == "coint":
            angles = [
                make_angle(p_l, b_l, q_l, arc_count=0, radius=24.0, label=lbl_1, angle_id="ang_1"),
                make_angle(
                    q_l, d_l, p_l, arc_count=0, radius=24.0, label=lbl_2, highlight=hl2, angle_id="ang_2"
                ),
            ]
        elif pair_kind == "alt":
            angles = [
                make_angle(p_l, b_l, q_l, arc_count=0, radius=24.0, label=lbl_1, angle_id="ang_1"),
                make_angle(
                    q_l, c_l, p_l, arc_count=0, radius=24.0, label=lbl_2, highlight=hl2, angle_id="ang_2"
                ),
            ]
        elif pair_kind == "twostep_alt":
            angles = [
                make_angle(p_l, a_l, q_l, arc_count=0, radius=24.0, label=lbl_1, angle_id="ang_1"),
                make_angle(
                    q_l, c_l, p_l, arc_count=0, radius=24.0, label=lbl_2, highlight=hl2, angle_id="ang_2"
                ),
            ]
        else:
            # corr
            angles = [
                make_angle(p_l, b_l, q_l, arc_count=0, radius=24.0, label=lbl_1, angle_id="ang_1"),
                make_angle(
                    q_l, d_l, f_l, arc_count=0, radius=24.0, label=lbl_2, highlight=hl2, angle_id="ang_2"
                ),
            ]
        raw = build_diagram_spec(
            alt_text=f"Lines {a_l}{b_l} and {c_l}{d_l} (not marked parallel) cut by transversal {e_l}{f_l} with angles {lbl_1} and {lbl_2}.",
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

    if task_id == "converse_straight_line_required_sr":
        k_l, m_l, l_l, n_l = params["k_l"], params["m_l"], params["l_l"], params["n_l"]
        var, a, x_val = params["unknown_var"], int(params["a"]), int(params["x_val"])
        reason = "adj. ∠s supp."
        prompt = (
            f"At point ${m_l}$, $\\angle {k_l}{m_l}{n_l}$ measures ${a}^\\circ$. "
            f"Find ${var} = \\angle {l_l}{m_l}{n_l}$ so that ${k_l}{m_l}{l_l}$ is a straight line, "
            "and select the converse SA CAPS reason."
        )
        steps = [
            f"${var} + {a}^\\circ = 180^\\circ \\quad (\\text{{adj. }}\\angle\\text{{s supp.}})$",
            f"${var} = 180^\\circ - {a}^\\circ$",
            f"${var} = {x_val}^\\circ$",
        ]
        bank = _build_reason_bank(
            reason,
            ("co-int. ∠s supp.", "corr. ∠s =", "alt. ∠s =", "vert. opp. ∠s"),
            rng,
        )
        retry_spec = {
            "steps": [
                {
                    "row_id": "s1",
                    "label": "Converse Equation & Reason",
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
            accepted_paths=accepted_setups,
            retry_working_spec=retry_spec,
        )
        mc_options, correct_opt = build_mc_options(
            f"{x_val}^\\circ",
            [f"{360 - a}^\\circ", f"{a}^\\circ", f"{abs(90 - a)}^\\circ", f"{x_val + 10}^\\circ"],
            rng,
            wrap_math=True,
        )
        misconceptions = {
            f"{360 - a}° | {reason}": "To prove a straight line, adjacent angles must sum to $180^\\circ$, not $360^\\circ$.",
            f"{a}° | {reason}": "Adjacent angles on a straight line must add up to $180^\\circ$, not be equal.",
        }
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex=f"Step 1: For ${k_l}{m_l}{l_l}$ to be a straight line, adjacent angles must add up to $180^\\circ$: ${var} + {a}^\\circ = 180^\\circ$.",
                expected_sub_answer_exprs=[f"{var} + {a}° = 180° | {reason}"],
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex=f"Step 2: Subtract ${a}^\\circ$ from $180^\\circ$, include $^\\circ$, and select $\\text{{adj. }}\\angle\\text{{s supp.}}$.",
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

    if task_id == "converse_straight_line_test_mcq":
        variant = int(params["variant"])
        a, b, total = int(params["a"]), int(params["b"]), int(params["total"])
        k_l, m_l, l_l, n_l = params["k_l"], params["m_l"], params["l_l"], params["n_l"]
        all_opts = [
            r"Yes, adj. $\angle$s supp. (sum $= 180^\circ$)",
            r"No, adj. $\angle$s do not sum to $180^\circ$",
            r"Yes, vert. opp. $\angle$s are equal",
            r"No, adj. $\angle$s must sum to $360^\circ$",
        ]
        correct_text = all_opts[0] if variant == 0 else all_opts[1]
        distractors = [opt for opt in all_opts if opt != correct_text]
        prompt = (
            f"Adjacent angles $\\angle {k_l}{m_l}{n_l}$ and $\\angle {l_l}{m_l}{n_l}$ at ${m_l}$ "
            f"measure ${a}^\\circ$ and ${b}^\\circ$. Is ${k_l}{m_l}{l_l}$ a straight line? "
            "Select the correct conclusion with reason."
        )
        conclusion = (
            f"Therefore ${k_l}{m_l}{l_l}$ is a straight line ($\\text{{adj. }}\\angle\\text{{s supp.}}$)."
            if variant == 0
            else f"Therefore ${k_l}{m_l}{l_l}$ is not a straight line because ${total}^\\circ \\ne 180^\\circ$."
        )
        steps = [
            "Add the two adjacent angles:",
            f"${a}^\\circ + {b}^\\circ = {total}^\\circ$",
            conclusion,
        ]
        mc_options, correct_opt = build_mc_options(correct_text, distractors, rng, wrap_math=False)
        misconceptions = {
            distractors[0]: f"Check the sum: ${a}^\\circ + {b}^\\circ = {total}^\\circ$. Compare it directly with $180^\\circ$.",
            distractors[1]: "To test whether three points lie on a straight line, check whether the adjacent angles sum to $180^\\circ$.",
        }
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex=f"Step 1: Add the two adjacent angles: ${a}^\\circ + {b}^\\circ$.",
                expected_sub_answer_exprs=[str(total)],
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex=f"Step 2: Compare ${total}^\\circ$ with $180^\\circ$ and pick the matching Yes/No converse conclusion.",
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

    if task_id == "converse_parallel_required_coint_sr":
        l1, l2, tr = params["line1"], params["line2"], params["trans"]
        var, a, x_val = params["unknown_var"], int(params["a"]), int(params["x_val"])
        reason = "co-int. ∠s supp."
        prompt = (
            f"Lines ${l1}$ and ${l2}$ are cut by transversal ${tr}$. One co-interior angle measures ${a}^\\circ$. "
            f"Find ${var}$ so that ${l1} \\parallel {l2}$ and select the converse SA CAPS reason."
        )
        steps = [
            f"${var} + {a}^\\circ = 180^\\circ \\quad (\\text{{co-int. }}\\angle\\text{{s supp.}})$",
            f"${var} = 180^\\circ - {a}^\\circ$",
            f"${var} = {x_val}^\\circ$",
        ]
        bank = _build_reason_bank(
            reason,
            ("corr. ∠s =", "alt. ∠s =", "adj. ∠s supp.", "vert. opp. ∠s"),
            rng,
        )
        retry_spec = {
            "steps": [
                {
                    "row_id": "s1",
                    "label": "Converse Equation & Reason",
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
            accepted_paths=accepted_setups,
            retry_working_spec=retry_spec,
        )
        mc_options, correct_opt = build_mc_options(
            f"{x_val}^\\circ",
            [f"{a}^\\circ", f"{360 - a}^\\circ", f"{x_val + 10}^\\circ", f"{abs(90 - a)}^\\circ"],
            rng,
            wrap_math=True,
        )
        misconceptions = {
            f"{a}° | {reason}": "Co-interior angles must add up to $180^\\circ$ to prove lines parallel, not be equal.",
            f"{360 - a}° | {reason}": "Co-interior angles must sum to $180^\\circ$, not $360^\\circ$.",
        }
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex=f"Step 1: For ${l1} \\parallel {l2}$, co-interior angles must sum to $180^\\circ$: ${var} + {a}^\\circ = 180^\\circ$.",
                expected_sub_answer_exprs=[f"{var} + {a}° = 180° | {reason}"],
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex=f"Step 2: Subtract ${a}^\\circ$ from $180^\\circ$, include $^\\circ$, and choose $\\text{{co-int. }}\\angle\\text{{s supp.}}$.",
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

    if task_id == "converse_parallel_test_mcq":
        variant = int(params["variant"])
        a, b, total = int(params["a"]), int(params["b"]), int(params["total"])
        l1, l2, tr = params["line1"], params["line2"], params["trans"]
        all_opts = [
            r"Yes, co-int. $\angle$s supp.",
            r"No, co-int. $\angle$s do not sum to $180^\circ$",
            r"Yes, alt. $\angle$s $=$",
            r"No, corr. $\angle$s are not equal",
        ]
        correct_text = all_opts[variant]
        distractors = [opt for idx, opt in enumerate(all_opts) if idx != variant]
        if variant in (0, 1):
            prompt = (
                f"Lines ${l1}$ and ${l2}$ are cut by transversal ${tr}$ with co-interior angles "
                f"${a}^\\circ$ and ${b}^\\circ$. Is ${l1} \\parallel {l2}$? "
                "Select the correct conclusion with reason."
            )
            steps = [
                f"${a}^\\circ + {b}^\\circ = {total}^\\circ$",
                (
                    f"Therefore ${l1} \\parallel {l2}$ ($\\text{{co-int. }}\\angle\\text{{s supp.}}$)."
                    if variant == 0
                    else f"Therefore ${l1}$ is not parallel to ${l2}$ because ${total}^\\circ \\ne 180^\\circ$."
                ),
            ]
            s1_hint = f"Step 1: Add the two co-interior angles: ${a}^\\circ + {b}^\\circ$."
            s1_ans = str(total)
        elif variant == 2:
            prompt = (
                f"Lines ${l1}$ and ${l2}$ are cut by transversal ${tr}$ with alternate angles "
                f"${a}^\\circ$ and ${b}^\\circ$. Is ${l1} \\parallel {l2}$? "
                "Select the correct conclusion with reason."
            )
            steps = [
                f"Compare the alternate angles: ${a}^\\circ = {b}^\\circ$.",
                f"Therefore ${l1} \\parallel {l2}$ ($\\text{{alt. }}\\angle\\text{{s}} =$).",
            ]
            s1_hint = f"Step 1: Compare the two alternate angles ${a}^\\circ$ and ${b}^\\circ$ — are they equal?"
            s1_ans = str(a)
        else:
            prompt = (
                f"Lines ${l1}$ and ${l2}$ are cut by transversal ${tr}$ with corresponding angles "
                f"${a}^\\circ$ and ${b}^\\circ$. Is ${l1} \\parallel {l2}$? "
                "Select the correct conclusion with reason."
            )
            steps = [
                f"Compare the corresponding angles: ${a}^\\circ \\ne {b}^\\circ$.",
                f"Therefore ${l1}$ is not parallel to ${l2}$ because the corresponding angles are not equal.",
            ]
            s1_hint = f"Step 1: Compare the two corresponding angles ${a}^\\circ$ and ${b}^\\circ$ — are they equal?"
            s1_ans = str(abs(a - b))

        mc_options, correct_opt = build_mc_options(correct_text, distractors, rng, wrap_math=False)
        misconceptions = {
            distractors[0]: "Match the converse test to the marked angle position (F = corr., Z = alt., U = co-int.).",
            distractors[1]: f"Check the values ${a}^\\circ$ and ${b}^\\circ$ carefully before deciding whether ${l1} \\parallel {l2}$.",
        }
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex=s1_hint,
                expected_sub_answer_exprs=[s1_ans],
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex="Step 2: Select the matching Yes/No conclusion with the exact converse SA CAPS reason.",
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

    if task_id == "converse_twostep_alt_sr":
        a_l, b_l, c_l = params["a_l"], params["b_l"], params["c_l"]
        p_l, q_l = params["p_l"], params["q_l"]
        l1, l2, tr = params["line1"], params["line2"], params["trans"]
        var, c_ang, x_val = params["unknown_var"], int(params["c"]), int(params["x_val"])
        reason = "alt. ∠s ="
        prompt = (
            f"Lines ${l1}$ and ${l2}$ are cut by transversal ${tr}$ at ${p_l}$ and ${q_l}$. "
            f"On straight line ${l1}$, $\\angle {a_l}{p_l}{q_l}$ measures ${c_ang}^\\circ$. "
            f"Calculate ${var} = \\angle {c_l}{q_l}{p_l}$ needed to prove ${l1} \\parallel {l2}$, "
            "and select the converse SA CAPS reason."
        )
        steps = [
            f"$\\angle {b_l}{p_l}{q_l} = 180^\\circ - {c_ang}^\\circ \\quad (\\angle\\text{{s on a str. line}})$",
            f"$\\angle {b_l}{p_l}{q_l} = {x_val}^\\circ$",
            f"${var} = {x_val}^\\circ \\quad (\\text{{alt. }}\\angle\\text{{s}} =)$",
        ]
        bank = _build_reason_bank(
            reason,
            ("co-int. ∠s supp.", "corr. ∠s =", "adj. ∠s supp.", "vert. opp. ∠s"),
            rng,
        )
        retry_spec = {
            "steps": [
                {
                    "row_id": "s1",
                    "label": "Converse Equation & Reason",
                    "equation": f"{var} + {c_ang}° = 180°",
                    "require_equation": True,
                    "require_reason": True,
                    "reason": "co-int. ∠s supp.",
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
        # Genuine multi-path! Learner can find BPQ via straight line then alt. ∠s =,
        # OR directly use co-int. ∠s supp. between APQ and CQP on the left side!
        accepted_setups = [
            {"equation": f"{var} = 180° - {c_ang}°", "reasons": [reason, "co-int. ∠s supp."]},
            {"equation": f"{var} + {c_ang}° = 180°", "reasons": ["co-int. ∠s supp.", reason]},
            {"equation": f"{var} = {x_val}°", "reasons": [reason]},
        ]
        accepted_reasons = [reason, "co-int. ∠s supp."]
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
            [f"{c_ang}^\\circ", f"{360 - c_ang}^\\circ", f"{x_val + 10}^\\circ", f"{c_ang - 90}^\\circ"],
            rng,
            wrap_math=True,
        )
        misconceptions = {
            f"{c_ang}° | {reason}": f"First find $\\angle {b_l}{p_l}{q_l} = 180^\\circ - {c_ang}^\\circ$ on straight line ${l1}$ before matching the alternate angle.",
            f"{360 - c_ang}° | {reason}": "Use $180^\\circ$ for adjacent angles on a straight line, not $360^\\circ$.",
        }
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex=f"Step 1: Find $\\angle {b_l}{p_l}{q_l} = 180^\\circ - {c_ang}^\\circ$ ($\\angle\\text{{s on a str. line}}$), or set ${var} + {c_ang}^\\circ = 180^\\circ$.",
                expected_sub_answer_exprs=[f"{var} + {c_ang}° = 180° | co-int. ∠s supp."],
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex=f"Step 2: Give ${var} = {x_val}^\\circ$ (with $^\\circ$) and select the converse reason $\\text{{alt. }}\\angle\\text{{s}} =$ (or $\\text{{co-int. }}\\angle\\text{{s supp.}}$).",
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

    if task_id == "converse_algebraic_corr_sr":
        l1, l2, tr = params["line1"], params["line2"], params["trans"]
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
        reason = "corr. ∠s ="
        prompt = (
            f"Lines ${l1}$ and ${l2}$ are cut by transversal ${tr}$ with corresponding angles "
            f"${e1}$ and ${e2}$. Solve for ${var}$ so that ${l1} \\parallel {l2}$, "
            "and select the converse SA CAPS reason."
        )
        steps = [
            f"${e1} = {e2} \\quad (\\text{{corr. }}\\angle\\text{{s}} =)$",
            f"${diff_str} = {rhs_val}^\\circ$",
            f"${var} = {x_val}^\\circ$",
        ]
        bank = _build_reason_bank(
            reason,
            ("alt. ∠s =", "co-int. ∠s supp.", "adj. ∠s supp.", "vert. opp. ∠s"),
            rng,
        )
        retry_spec = {
            "steps": [
                {
                    "row_id": "s1",
                    "label": "Converse Equation & Reason",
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
            [f"{sign_trap}^\\circ", f"{x_val + 6}^\\circ", f"{x_val - 4}^\\circ", f"{int(params['ang'])}^\\circ"],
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
                hint_sa_latex=f"Step 1: For ${l1} \\parallel {l2}$, set the corresponding angles equal: ${e1} = {e2}$ ($\\text{{corr. }}\\angle\\text{{s}} =$).",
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

    # converse_algebraic_coint_sr & converse_algebraic_straight_line_sr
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

    if task_id == "converse_algebraic_coint_sr":
        l1, l2, tr = params["line1"], params["line2"], params["trans"]
        reason = "co-int. ∠s supp."
        reason_tex = r"\text{co-int. }\angle\text{s supp.}"
        prompt = (
            f"Lines ${l1}$ and ${l2}$ are cut by transversal ${tr}$ with co-interior angles "
            f"${e1}$ and ${e2}$. Solve for ${var}$ so that ${l1} \\parallel {l2}$, "
            "and select the converse SA CAPS reason."
        )
        distractors = ("corr. ∠s =", "alt. ∠s =", "adj. ∠s supp.", "vert. opp. ∠s")
        wrong_eq = (b2 - b1) // (a1 - a2) if (b2 - b1) % (a1 - a2) == 0 else x_val + 8
        if wrong_eq == x_val or wrong_eq <= 0:
            wrong_eq = x_val + 8
        misc_1 = (
            f"{wrong_eq}° | {reason}",
            "To prove lines parallel, co-interior angles must add up to $180^\\circ$ — do not set them equal.",
        )
    else:
        k_l, m_l, l_l, n_l = params["k_l"], params["m_l"], params["l_l"], params["n_l"]
        reason = "adj. ∠s supp."
        reason_tex = r"\text{adj. }\angle\text{s supp.}"
        prompt = (
            f"Rays ${m_l}{k_l}$, ${m_l}{n_l}$, and ${m_l}{l_l}$ meet at ${m_l}$ with adjacent angles "
            f"${e1}$ and ${e2}$. Solve for ${var}$ so that ${k_l}{m_l}{l_l}$ is a straight line, "
            "and select the converse SA CAPS reason."
        )
        distractors = ("co-int. ∠s supp.", "corr. ∠s =", "alt. ∠s =", "vert. opp. ∠s")
        wrong_360 = (360 - sum_b) // sum_a if (360 - sum_b) % sum_a == 0 else x_val + 18
        if wrong_360 == x_val or wrong_360 <= 0:
            wrong_360 = x_val + 18
        misc_1 = (
            f"{wrong_360}° | {reason}",
            "To prove three points lie on a straight line, adjacent angles must sum to $180^\\circ$, not $360^\\circ$.",
        )

    steps = [
        f"${e1} + {e2} = 180^\\circ \\quad ({reason_tex})$",
        f"${sum_a}{var} {_fmt_const_deg(sum_b)} = 180^\\circ$",
        f"${sum_a}{var} = {rhs_val}^\\circ$",
        f"${var} = {x_val}^\\circ$",
    ]
    bank = _build_reason_bank(reason, distractors, rng)
    retry_spec = {
        "steps": [
            {
                "row_id": "s1",
                "label": "Converse Equation & Reason",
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
        accepted_paths=accepted_setups,
        retry_working_spec=retry_spec,
    )
    alt_wrong = int(misc_1[0].split("°")[0])
    mc_options, correct_opt = build_mc_options(
        f"{x_val}^\\circ",
        [f"{alt_wrong}^\\circ", f"{rhs_val}^\\circ", f"{x_val + 6}^\\circ", f"{x_val - 4}^\\circ"],
        rng,
        wrap_math=True,
    )
    misconceptions = {
        misc_1[0]: misc_1[1],
        f"{rhs_val}° | {reason}": f"Divide both sides of ${sum_a}{var} = {rhs_val}^\\circ$ by ${sum_a}$.",
    }
    socratic = [
        SocraticStepServerOnly(
            step_index=0,
            hint_sa_latex=f"Step 1: Add both angles to $180^\\circ$: ${e1} + {e2} = 180^\\circ$ (${reason_tex}$).",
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


def _build_worked_example(
    task_id: str,
    we_params: dict[str, Any],
    seed: int,
    spec_title: str,
) -> Any:
    """Build a concept-matched, spoiler-free InteractiveWorkedExample with diagram_spec and highlight IDs."""
    diagram = _build_diagram(task_id, we_params, seed, is_worked_example=True)

    if task_id == "converse_straight_line_required_sr":
        k_l, m_l, l_l, n_l = we_params["k_l"], we_params["m_l"], we_params["l_l"], we_params["n_l"]
        var, a, x_val = we_params["unknown_var"], int(we_params["a"]), int(we_params["x_val"])
        return build_geometry_worked_example(
            rule_summary_sa_latex=_RULE_SUMMARY,
            example_prompt_sa_latex=(
                f"At point ${m_l}$, $\\angle {k_l}{m_l}{n_l}$ measures ${a}^\\circ$. "
                f"Find ${var} = \\angle {l_l}{m_l}{n_l}$ so that ${k_l}{m_l}{l_l}$ is a straight line."
            ),
            solution_steps=[
                f"${var} + {a}^\\circ = 180^\\circ$ (adj. $\\angle$s supp.)",
                f"${var} = 180 - {a}$",
            ],
            step_labels=[
                "Set adjacent angles supplementary for a straight line",
                "Subtract the given angle from 180°",
            ],
            step_highlight_ids=[["seg_ray_1", "seg_ray_2", "ang_1", "ang_2"], ["ang_2", m_l]],
            faded_step_prompt_latex=f"${var} = \\square^\\circ$",
            faded_step_canonical_answer=str(x_val),
            notebook_title=spec_title,
            diagram_spec=diagram,
        )

    if task_id == "converse_straight_line_test_mcq":
        k_l, m_l, l_l, n_l = we_params["k_l"], we_params["m_l"], we_params["l_l"], we_params["n_l"]
        a, b, total = int(we_params["a"]), int(we_params["b"]), int(we_params["total"])
        return build_geometry_worked_example(
            rule_summary_sa_latex=_RULE_SUMMARY,
            example_prompt_sa_latex=(
                f"Adjacent angles $\\angle {k_l}{m_l}{n_l}$ and $\\angle {l_l}{m_l}{n_l}$ at ${m_l}$ "
                f"measure ${a}^\\circ$ and ${b}^\\circ$. Calculate their sum $S$ to test whether "
                f"${k_l}{m_l}{l_l}$ is a straight line."
            ),
            solution_steps=[
                "Add both adjacent angles and compare the total with $180^\\circ$ (adj. $\\angle$s supp.).",
                f"$S = {a} + {b}$",
            ],
            step_labels=[
                "Test whether the adjacent angles sum to 180°",
                "Add the two given angles",
            ],
            step_highlight_ids=[["seg_ray_1", "seg_ray_2", "ang_1", "ang_2"], ["ang_1", "ang_2", m_l]],
            faded_step_prompt_latex=r"$S = \square^\circ$",
            faded_step_canonical_answer=str(total),
            notebook_title=spec_title,
            diagram_spec=diagram,
        )

    if task_id == "converse_parallel_required_coint_sr":
        l1, l2, tr = we_params["line1"], we_params["line2"], we_params["trans"]
        var, a, x_val = we_params["unknown_var"], int(we_params["a"]), int(we_params["x_val"])
        return build_geometry_worked_example(
            rule_summary_sa_latex=_RULE_SUMMARY,
            example_prompt_sa_latex=(
                f"Lines ${l1}$ and ${l2}$ are cut by transversal ${tr}$ with one co-interior angle of ${a}^\\circ$. "
                f"Find ${var}$ so that ${l1} \\parallel {l2}$."
            ),
            solution_steps=[
                f"${var} + {a}^\\circ = 180^\\circ$ (co-int. $\\angle$s supp.)",
                f"${var} = 180 - {a}$",
            ],
            step_labels=[
                "Co-interior angles must add up to 180° for parallel lines",
                "Subtract the given angle from 180°",
            ],
            step_highlight_ids=[["seg_line_1", "seg_line_2", "ang_1", "ang_2"], ["ang_2", "seg_transversal"]],
            faded_step_prompt_latex=f"${var} = \\square^\\circ$",
            faded_step_canonical_answer=str(x_val),
            notebook_title=spec_title,
            diagram_spec=diagram,
        )

    if task_id == "converse_parallel_test_mcq":
        variant = int(we_params["variant"])
        l1, l2, tr = we_params["line1"], we_params["line2"], we_params["trans"]
        a, b, total = int(we_params["a"]), int(we_params["b"]), int(we_params["total"])
        if variant in (0, 1):
            return build_geometry_worked_example(
                rule_summary_sa_latex=_RULE_SUMMARY,
                example_prompt_sa_latex=(
                    f"Lines ${l1}$ and ${l2}$ are cut by transversal ${tr}$ with co-interior angles "
                    f"${a}^\\circ$ and ${b}^\\circ$. Calculate their sum $S$ to test whether ${l1} \\parallel {l2}$."
                ),
                solution_steps=[
                    "Add the co-interior angles and check whether the sum equals $180^\\circ$ (co-int. $\\angle$s supp.).",
                    f"$S = {a} + {b}$",
                ],
                step_labels=[
                    "Test the co-interior supplementary condition",
                    "Add the two co-interior angles",
                ],
                step_highlight_ids=[["seg_line_1", "seg_line_2", "ang_1", "ang_2"], ["ang_1", "ang_2"]],
                faded_step_prompt_latex=r"$S = \square^\circ$",
                faded_step_canonical_answer=str(total),
                notebook_title=spec_title,
                diagram_spec=diagram,
            )
        hi_val, lo_val = max(a, b), min(a, b)
        diff_val = hi_val - lo_val
        role_word = "alternate" if variant == 2 else "corresponding"
        return build_geometry_worked_example(
            rule_summary_sa_latex=_RULE_SUMMARY,
            example_prompt_sa_latex=(
                f"Lines ${l1}$ and ${l2}$ are cut by transversal ${tr}$ with {role_word} angles "
                f"${a}^\\circ$ and ${b}^\\circ$. Calculate their difference $y = {hi_val} - {lo_val}$ to test whether ${l1} \\parallel {l2}$."
            ),
            solution_steps=[
                f"For ${l1} \\parallel {l2}$, {role_word} angles must be equal (difference equals $0^\\circ$).",
                f"$y = {hi_val} - {lo_val}$",
            ],
            step_labels=[
                f"Check whether the {role_word} angles are equal",
                "Find the difference between both angles",
            ],
            step_highlight_ids=[["seg_line_1", "seg_line_2", "ang_1", "ang_2"], ["ang_1", "ang_2"]],
            faded_step_prompt_latex=r"$y = \square^\circ$",
            faded_step_canonical_answer=str(diff_val),
            notebook_title=spec_title,
            diagram_spec=diagram,
        )

    if task_id == "converse_twostep_alt_sr":
        a_l, b_l, c_l, p_l, q_l = (
            we_params["a_l"],
            we_params["b_l"],
            we_params["c_l"],
            we_params["p_l"],
            we_params["q_l"],
        )
        l1, l2, tr = we_params["line1"], we_params["line2"], we_params["trans"]
        var, c_ang, x_val = we_params["unknown_var"], int(we_params["c"]), int(we_params["x_val"])
        return build_geometry_worked_example(
            rule_summary_sa_latex=_RULE_SUMMARY,
            example_prompt_sa_latex=(
                f"Lines ${l1}$ and ${l2}$ are cut by transversal ${tr}$ at ${p_l}$ and ${q_l}$ with "
                f"$\\angle {a_l}{p_l}{q_l}$ of ${c_ang}^\\circ$. Find ${var} = \\angle {c_l}{q_l}{p_l}$ "
                f"so that ${l1} \\parallel {l2}$."
            ),
            solution_steps=[
                f"$\\angle {b_l}{p_l}{q_l} = 180^\\circ - {c_ang}^\\circ$ ($\\angle$s on a str. line)",
                f"Match alternate angles for ${l1} \\parallel {l2}$ (alt. $\\angle$s $=$).",
                f"${var} = 180 - {c_ang}$",
            ],
            step_labels=[
                "Find the adjacent interior angle on the straight line",
                "Apply the alternate-angles converse rule",
                "Evaluate the required angle value",
            ],
            step_highlight_ids=[["seg_line_1", "ang_1"], ["seg_line_1", "seg_line_2", "ang_2"], ["seg_line_2", "ang_2"]],
            faded_step_prompt_latex=f"${var} = \\square^\\circ$",
            faded_step_canonical_answer=str(x_val),
            notebook_title=spec_title,
            diagram_spec=diagram,
        )

    if task_id == "converse_algebraic_corr_sr":
        l1, l2, tr = we_params["line1"], we_params["line2"], we_params["trans"]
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
                f"Lines ${l1}$ and ${l2}$ are cut by transversal ${tr}$ with corresponding angles "
                f"${e1}$ and ${e2}$. Solve for ${var}$ so that ${l1} \\parallel {l2}$."
            ),
            solution_steps=[
                f"${e1} = {e2}$ (corr. $\\angle$s $=$)",
                last_eq,
            ],
            step_labels=[
                "Set corresponding angles equal to prove parallel lines",
                "Group variable terms and constants",
            ],
            step_highlight_ids=[["seg_line_1", "seg_line_2", "ang_1", "ang_2"], ["ang_1", "ang_2"]],
            faded_step_prompt_latex=f"${var} = \\square^\\circ$",
            faded_step_canonical_answer=str(x_val),
            notebook_title=spec_title,
            diagram_spec=diagram,
        )

    # converse_algebraic_coint_sr & converse_algebraic_straight_line_sr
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
    if task_id == "converse_algebraic_coint_sr":
        l1, l2, tr = we_params["line1"], we_params["line2"], we_params["trans"]
        ex_prompt = (
            f"Lines ${l1}$ and ${l2}$ are cut by transversal ${tr}$ with co-interior angles "
            f"${e1}$ and ${e2}$. Solve for ${var}$ so that ${l1} \\parallel {l2}$."
        )
        r_label = "co-int. $\\angle$s supp."
        hl0 = ["seg_line_1", "seg_line_2", "ang_1", "ang_2"]
    else:
        k_l, m_l, l_l, n_l = we_params["k_l"], we_params["m_l"], we_params["l_l"], we_params["n_l"]
        ex_prompt = (
            f"Rays ${m_l}{k_l}$, ${m_l}{n_l}$, and ${m_l}{l_l}$ meet at ${m_l}$ with adjacent angles "
            f"${e1}$ and ${e2}$. Solve for ${var}$ so that ${k_l}{m_l}{l_l}$ is a straight line."
        )
        r_label = "adj. $\\angle$s supp."
        hl0 = ["seg_ray_1", "seg_ray_2", "ang_1", "ang_2"]
    return build_geometry_worked_example(
        rule_summary_sa_latex=_RULE_SUMMARY,
        example_prompt_sa_latex=ex_prompt,
        solution_steps=[
            f"${e1} + {e2} = 180^\\circ$ ({r_label})",
            f"${sum_a}{var} {_fmt_const_deg(sum_b)} = 180^\\circ$",
            f"${sum_a}{var} = {rhs_val}$",
        ],
        step_labels=[
            "Set the supplementary angle sum equal to 180°",
            "Collect like terms on the LHS",
            "Isolate the variable term",
        ],
        step_highlight_ids=[hl0, ["ang_1", "ang_2"], ["ang_2"]],
        faded_step_prompt_latex=f"${var} = \\square^\\circ$",
        faded_step_canonical_answer=str(x_val),
        notebook_title=spec_title,
        diagram_spec=diagram,
    )


@register_node_generator(NODE_ID)
class ConverseStraightParallelGenerator(QuestionGenerator):
    """Atomic micro-generator for gr9_ssg_010: Proving Straight Lines and Parallel Lines (Converse Rules)."""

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
            params["accepted_paths"] = rendered["accepted_setups"]
        if rendered["accepted_reasons"] is not None:
            params["accepted_reasons"] = rendered["accepted_reasons"]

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
            retry_working_spec=rendered["retry_spec"],
            accepted_setups=rendered["accepted_setups"],
            accepted_reasons=rendered["accepted_reasons"],
        )
