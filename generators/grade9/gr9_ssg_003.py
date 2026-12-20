"""Standalone micro-generator for gr9_ssg_003: Congruent Triangles: Conditions, Proofs and Deductions."""

from __future__ import annotations

import json
import random
from collections.abc import Sequence
from typing import Any

from app.curriculum.loader import NodeRecord
from app.generators.base import (
    GeneratedProblemBundle,
    InteractiveWorkedExample,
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
    Point2D,
    build_diagram_spec,
    format_sa_angle_label,
    format_sa_length_label,
    make_angle,
    make_point,
    make_polygon,
    make_segment,
    parallel_through,
    point_on_ray,
    reflect_point_across_line,
    rotate_point,
    solve_triangle_aas,
    solve_triangle_sas,
    transform_diagram_spec,
    vec_add,
    vec_sub,
    verify_vertex_correspondence,
)
from generators.grade9._geometry_layout import build_validated_diagram
from generators.grade9._geometry_preview import _outward_seg_offset, _pick_safe_variable

NODE_ID = "gr9_ssg_003"

_RULE_SUMMARY = (
    "**Congruent Triangles (SA CAPS):**\n"
    "1. **Four Valid Conditions:** $\\text{SSS}$ (three equal sides), $\\text{SAS}$ (two sides and the **included** angle), "
    "$\\text{AAS}$ (two angles and a corresponding side), and $\\text{RHS}$ ($90^\\circ$, equal hypotenuses, one other equal side). "
    "$\\text{AAA}$ and $\\text{ASS}$ do **not** guarantee congruence.\n"
    "2. **Corresponding Vertex Order:** Write $\\triangle ABC \\equiv \\triangle DEF$ strictly in matching vertex order "
    "($A \\leftrightarrow D$, $B \\leftrightarrow E$, $C \\leftrightarrow F$). Equal corresponding parts carry the reason $\\equiv \\triangle\\text{s}$.\n"
    "3. **Formal 4-Line SA CAPS Proof:** State $\\text{In }\\triangle\\dots\\text{ and }\\triangle\\dots$, give 3 numbered "
    "$\\text{Statement (Reason)}$ lines on the same line, and conclude $\\therefore \\triangle\\dots \\equiv \\triangle\\dots\\ (\\text{Condition})$."
)

# Deterministic slot rotation across all 4 Knowledge Points
_TIER_SLOTS: dict[int, list[tuple[str, str | None]]] = {
    1: [
        ("congruence_condition_mcq", "sss"),
        ("congruence_vertex_order_mcq", "sss"),
        ("congruence_condition_mcq", "sas"),
        ("congruence_condition_mcq", "aas"),
        ("congruence_vertex_order_mcq", "sas"),
        ("congruence_condition_mcq", "rhs"),
        ("congruence_condition_mcq", "right_legs_sas"),
        ("congruence_vertex_order_mcq", "aas"),
        ("congruence_condition_mcq", "invalid_aaa"),
        ("congruence_condition_mcq", "invalid_ass"),
    ],
    2: [
        ("congruence_standard_proof_sr", "detached_rotated"),
        ("congruence_standard_proof_sr", "shared_side_reflection"),
        ("congruence_standard_proof_sr", "altitude_rhs"),
        ("congruence_standard_proof_sr", "detached_rotated"),
        ("congruence_standard_proof_sr", "shared_side_reflection"),
        ("congruence_standard_proof_sr", "altitude_rhs"),
    ],
    3: [
        ("congruence_formal_proof_sr", "bowtie_hourglass"),
        ("congruence_formal_proof_sr", "parallelogram_diagonal"),
        ("congruence_formal_proof_sr", "bowtie_hourglass"),
        ("congruence_formal_proof_sr", "parallelogram_diagonal"),
        ("congruence_formal_proof_sr", "parallelogram_diagonal"),
        ("congruence_formal_proof_sr", "bowtie_hourglass"),
    ],
    4: [
        ("congruence_direct_side_sr", None),
        ("congruence_prove_and_deduce_sr", "shared_side_reflection"),
        ("congruence_direct_angle_sr", None),
        ("congruence_algebraic_deduction_sr", "side_eq"),
        ("congruence_prove_and_deduce_sr", "bowtie_hourglass"),
        ("congruence_angle_sum_deduction_sr", None),
        ("congruence_prove_and_deduce_sr", "altitude_rhs"),
        ("congruence_algebraic_deduction_sr", "angle_eq"),
    ],
}

# Vertex letter pools (10 distinct 6-letter sets for zero 5-streak collisions; avoids lesson.md WE5 P-Q-R-S)
_SIX_VERTEX_POOLS: tuple[tuple[str, str, str, str, str, str], ...] = (
    ("A", "B", "C", "D", "E", "F"),
    ("G", "H", "J", "K", "L", "M"),
    ("D", "E", "F", "R", "S", "T"),
    ("K", "L", "M", "N", "P", "Q"),
    ("M", "N", "P", "U", "V", "W"),
    ("A", "B", "C", "R", "S", "T"),
    ("G", "H", "J", "U", "V", "W"),
    ("D", "E", "F", "K", "L", "M"),
    ("K", "L", "M", "R", "S", "T"),
    ("R", "S", "T", "U", "V", "W"),
)

_FOUR_VERTEX_POOLS: tuple[tuple[str, str, str, str], ...] = (
    ("A", "B", "C", "D"),
    ("M", "N", "T", "S"),
    ("E", "F", "G", "H"),
    ("D", "E", "F", "G"),
    ("U", "V", "W", "T"),
    ("G", "H", "J", "K"),
    ("R", "S", "T", "U"),
    ("B", "C", "D", "E"),
    ("H", "J", "K", "L"),
    ("C", "D", "F", "G"),
)

_FIVE_BOWTIE_POOLS: tuple[tuple[str, str, str, str, str], ...] = (
    ("P", "Q", "M", "R", "S"),
    ("K", "L", "T", "N", "H"),
    ("E", "F", "O", "G", "H"),
    ("A", "B", "E", "C", "D"),
    ("G", "H", "M", "J", "K"),
    ("U", "V", "O", "W", "T"),
    ("D", "E", "M", "F", "G"),
    ("R", "S", "T", "U", "V"),
    ("L", "M", "O", "N", "P"),
    ("F", "G", "O", "J", "K"),
)

# Non-alphabetical permutations of indices (0, 1, 2) -> second triangle vertices so A<->D never holds
_NON_ALPHA_PERMS: tuple[tuple[int, int, int], ...] = (
    (1, 2, 0),  # (E, F, D)
    (2, 0, 1),  # (F, D, E)
    (2, 1, 0),  # (F, E, D)
    (1, 0, 2),  # (E, D, F)
)

_CONDITION_DISTRACTOR_POOL: tuple[str, ...] = (
    "SSS",
    "SAS",
    "AAS",
    "RHS",
    "Not necessarily congruent (AAA)",
    "Not necessarily congruent (ASS)",
)

# Angle triples strictly well away from 90° and >= 40° for clean interior labels
_SCALENE_ANGLE_TRIPLES: tuple[tuple[int, int, int], ...] = (
    (44, 62, 74),
    (46, 60, 74),
    (48, 58, 74),
    (42, 64, 74),
    (46, 66, 68),
    (50, 56, 74),
    (44, 64, 72),
    (48, 62, 70),
    (52, 58, 70),
    (42, 66, 72),
    (50, 62, 68),
    (44, 68, 68),  # only used when not requiring 3 distinct angles? Wait - keep all 3 distinct!
)
_DISTINCT_SCALENE_ANGLES: tuple[tuple[int, int, int], ...] = (
    (44, 62, 74),
    (46, 60, 74),
    (48, 58, 74),
    (42, 64, 74),
    (46, 66, 68),
    (50, 56, 74),
    (44, 64, 72),
    (48, 62, 70),
    (52, 58, 70),
    (42, 66, 72),
    (50, 62, 68),
    (45, 61, 74),
)

# Valid side triples (a, b, c) with all sides distinct and satisfying triangle inequality cleanly
_DISTINCT_SIDE_TRIPLES: tuple[tuple[int, int, int], ...] = (
    (6, 9, 11),
    (7, 11, 13),
    (8, 12, 15),
    (6, 10, 13),
    (9, 12, 16),
    (7, 12, 14),
    (8, 11, 14),
    (10, 14, 17),
    (6, 8, 11),
    (9, 14, 18),
    (11, 15, 19),
    (8, 13, 16),
)


def _fmt_const_num(val: int) -> str:
    return f"+ {val}" if val > 0 else f"- {-val}"


def _fmt_const_deg_latex(val: int) -> str:
    return f"+ {val}^\\circ" if val > 0 else f"- {-val}^\\circ"


def _fmt_const_deg_plain(val: int) -> str:
    return f"+ {val}°" if val > 0 else f"- {-val}°"


def _stratified_rot(seed: int, attempt: int, rng: random.Random) -> float:
    base = ((seed - 1) * 37 + attempt * 23) % 360
    return (float(base) + rng.uniform(-8.0, 8.0)) % 360.0


def _build_reason_bank(
    required_reasons: Sequence[str],
    distractors: Sequence[str],
    rng: random.Random,
    *,
    min_size: int = 5,
    max_size: int = 8,
) -> list[str]:
    bank: list[str] = []
    seen: set[str] = set()
    for req in required_reasons:
        norm = normalise_caps_reason(req)
        if not norm or norm in seen:
            continue
        if not is_valid_caps_reason(req):
            raise ValueError(f"Non-canonical CAPS reason {req!r} in {NODE_ID}")
        seen.add(norm)
        bank.append(req)
    for d in distractors:
        if len(bank) >= max_size:
            break
        norm = normalise_caps_reason(d)
        if not norm or norm in seen or not is_valid_caps_reason(d):
            continue
        if has_competing_isosceles_reasons([*bank, d]):
            continue
        seen.add(norm)
        bank.append(d)
    if len(bank) < min_size:
        fallback = ("Given", "Common side", "vert. opp. ∠s", "SSS", "SAS", "AAS", "RHS", "≡ △s")
        for fb in fallback:
            if len(bank) >= min_size:
                break
            norm = normalise_caps_reason(fb)
            if norm not in seen:
                seen.add(norm)
                bank.append(fb)
    rng.shuffle(bank)
    return bank


def _verify_and_build_congruence_distractors(
    tri1: str,
    tri2_correct: str,
    vmap: dict[str, str],
) -> list[str]:
    """Verify tri1 ≡ tri2_correct and return 3 strictly invalid vertex-order permutations."""
    if not verify_vertex_correspondence(tri1, tri2_correct, vmap):
        raise ValueError(
            f"Invalid canonical vertex correspondence: {tri1} vs {tri2_correct} under {vmap}"
        )
    a, b, c = tri2_correct[0], tri2_correct[1], tri2_correct[2]
    all_perms = (
        f"{a}{c}{b}",
        f"{b}{a}{c}",
        f"{b}{c}{a}",
        f"{c}{a}{b}",
        f"{c}{b}{a}",
    )
    invalid: list[str] = []
    for cand in all_perms:
        if not verify_vertex_correspondence(tri1, cand, vmap):
            invalid.append(cand)
        if len(invalid) == 3:
            break
    if len(invalid) < 3:
        raise ValueError(f"Could not generate 3 invalid vertex permutations for {tri1} ≡ {tri2_correct}")
    return invalid


def _build_detached_pair_points(
    *,
    ang_a: float,
    ang_b: float,
    side_c: float,
    scale_second: float,
    rot1: float,
    rot2: float,
    mirror_second: bool,
    flip_sides: bool,
    y_jitter_1: float = 0.0,
    y_jitter_2: float = 0.0,
) -> tuple[Point2D, Point2D, Point2D, Point2D, Point2D, Point2D]:
    """Analytically build two detached triangles with exact angles and independent rotation/mirroring."""
    p_a, p_b, p_c = solve_triangle_aas((0.0, 0.0), 0.0, side_c, ang_a, ang_b)
    cent = ((p_a[0] + p_b[0] + p_c[0]) / 3.0, (p_a[1] + p_b[1] + p_c[1]) / 3.0)
    t1_local = [rotate_point(vec_sub(pt, cent), (0.0, 0.0), rot1) for pt in (p_a, p_b, p_c)]

    t2_raw = [(vec_sub(pt, cent)[0] * scale_second, vec_sub(pt, cent)[1] * scale_second) for pt in (p_a, p_b, p_c)]
    if mirror_second:
        t2_raw = [(-pt[0], pt[1]) for pt in t2_raw]
    t2_local = [rotate_point(pt, (0.0, 0.0), rot2) for pt in t2_raw]

    left_c = (112.0, 130.0 + y_jitter_1)
    right_c = (308.0, 130.0 + y_jitter_2)
    if flip_sides:
        left_c, right_c = right_c, left_c

    a_pt, b_pt, c_pt = [vec_add(pt, left_c) for pt in t1_local]
    d_pt, e_pt, f_pt = [vec_add(pt, right_c) for pt in t2_local]
    return a_pt, b_pt, c_pt, d_pt, e_pt, f_pt


# ---------------------------------------------------------------------------
# Parameter Sampling (with lesson.md Worked Example Exclusions)
# ---------------------------------------------------------------------------


def _sample_task_params(
    task_id: str,
    rng: random.Random,
    *,
    seed: int | None = None,
    sub_variant: str | None = None,
    occ: int = 0,
) -> dict[str, Any]:
    s_val = seed if seed is not None else 1

    # --- KP 1: Congruence Conditions MCQ ---
    if task_id == "congruence_condition_mcq":
        sv = sub_variant or ("sss", "sas", "aas", "rhs", "right_legs_sas", "invalid_aaa", "invalid_ass")[occ % 7]
        six = _SIX_VERTEX_POOLS[(s_val + occ * 3) % len(_SIX_VERTEX_POOLS)]
        four = _FOUR_VERTEX_POOLS[(s_val + occ * 2) % len(_FOUR_VERTEX_POOLS)]
        perm = _NON_ALPHA_PERMS[(s_val // 2 + occ) % len(_NON_ALPHA_PERMS)]
        a_l, b_l, c_l = six[0], six[1], six[2]
        sec_pool = (six[3], six[4], six[5])
        d_l, e_l, f_l = sec_pool[perm[0]], sec_pool[perm[1]], sec_pool[perm[2]]

        ang_a, ang_b, ang_c = pick_from_pool(_DISTINCT_SCALENE_ANGLES, NODE_ID, seed, rng, salt=11, occ=occ)
        s1, s2, s3 = pick_from_pool(_DISTINCT_SIDE_TRIPLES, NODE_ID, seed, rng, salt=13, occ=occ)
        # Exclude lesson.md Worked Example 1 (7, 10, 58)
        if s1 == 7 and s2 == 10 and ang_a == 58:
            s1, s2, s3 = (8, 12, 15)
        acute_rhs = int(pick_from_pool((34, 36, 38, 40, 42, 48, 52, 54, 56, 58), NODE_ID, seed, rng, salt=17, occ=occ))
        use_shared = sv in ("sss", "sas", "rhs", "right_legs_sas") and ((s_val + occ) % 3 == 0)
        # Keep right-angle triangles strictly distinct in acute angle from 45°
        if sv in ("rhs", "right_legs_sas"):
            ang_a = acute_rhs
            ang_b = 90
            ang_c = 90 - acute_rhs

        scale_diff_base1 = int(pick_from_pool((5, 6, 7, 8, 9, 10), NODE_ID, seed, rng, salt=19, occ=occ))
        scale_diff_base2 = scale_diff_base1 + int(pick_from_pool((3, 4, 5, 6, 7), NODE_ID, seed, rng, salt=23, occ=occ))

        return {
            "sub_variant": sv,
            "use_shared": use_shared,
            "a_l": a_l,
            "b_l": b_l,
            "c_l": c_l,
            "d_l": d_l,
            "e_l": e_l,
            "f_l": f_l,
            "p_l": four[0],
            "q_l": four[1],
            "r_l": four[2],
            "s_l": four[3],
            "ang_a": ang_a,
            "ang_b": ang_b,
            "ang_c": ang_c,
            "s1": s1,
            "s2": s2,
            "s3": s3,
            "base1": scale_diff_base1,
            "base2": scale_diff_base2,
            "we_var": _pick_safe_variable(rng, (*six, *four)),
        }

    # --- KP 2A: Corresponding Vertex Order MCQ ---
    if task_id == "congruence_vertex_order_mcq":
        sv = sub_variant or ("sss", "sas", "aas")[occ % 3]
        six = _SIX_VERTEX_POOLS[(s_val * 7 + occ * 5 + 3) % len(_SIX_VERTEX_POOLS)]
        perm = _NON_ALPHA_PERMS[(s_val * 3 + occ) % len(_NON_ALPHA_PERMS)]
        a_l, b_l, c_l = six[0], six[1], six[2]
        sec_raw = (six[3], six[4], six[5])
        d_l, e_l, f_l = sec_raw[perm[0]], sec_raw[perm[1]], sec_raw[perm[2]]
        ang_a, ang_b, ang_c = pick_from_pool(_DISTINCT_SCALENE_ANGLES, NODE_ID, seed, rng, salt=29, occ=occ)
        return {
            "sub_variant": sv,
            "a_l": a_l,
            "b_l": b_l,
            "c_l": c_l,
            "d_l": d_l,
            "e_l": e_l,
            "f_l": f_l,
            "ang_a": ang_a,
            "ang_b": ang_b,
            "ang_c": ang_c,
            "we_var": _pick_safe_variable(rng, six),
        }

    # --- KP 2B: Direct Side Equality (1-step ≡ △s) ---
    if task_id == "congruence_direct_side_sr":
        six = _SIX_VERTEX_POOLS[(s_val * 5 + occ * 7 + 2) % len(_SIX_VERTEX_POOLS)]
        perm = _NON_ALPHA_PERMS[(s_val + occ * 3) % len(_NON_ALPHA_PERMS)]
        a_l, b_l, c_l = six[0], six[1], six[2]
        sec_raw = (six[3], six[4], six[5])
        d_l, e_l, f_l = sec_raw[perm[0]], sec_raw[perm[1]], sec_raw[perm[2]]
        valid_pairs: list[tuple[int, int]] = [
            (l1, l2)
            for l1 in (6, 7, 8, 11, 12, 14, 15, 16)
            for l2 in (7, 8, 11, 12, 14, 15, 17)
            if l1 != l2 and abs(l1 - l2) >= 2
        ]
        l_target, l_other = pick_from_pool(valid_pairs, NODE_ID, seed, rng, salt=31, occ=occ)
        ang_a, ang_b, ang_c = pick_from_pool(_DISTINCT_SCALENE_ANGLES, NODE_ID, seed, rng, salt=37, occ=occ)
        var = _pick_safe_variable(rng, six)
        ask_slot = (s_val + occ) % 2  # 0 -> ask DE matching AB; 1 -> ask EF matching BC
        return {
            "a_l": a_l,
            "b_l": b_l,
            "c_l": c_l,
            "d_l": d_l,
            "e_l": e_l,
            "f_l": f_l,
            "ang_a": ang_a,
            "ang_b": ang_b,
            "ang_c": ang_c,
            "x_val": l_target,
            "distractor_val": l_other,
            "l_ab": l_target if ask_slot == 0 else l_other,
            "l_bc": l_other if ask_slot == 0 else l_target,
            "ask_slot": ask_slot,
            "unknown_var": var,
            "require_degree_symbol": False,
            "answer_unit": "cm",
        }

    # --- KP 2C: Direct Angle Equality (1-step ≡ △s) ---
    if task_id == "congruence_direct_angle_sr":
        six = _SIX_VERTEX_POOLS[(s_val * 3 + occ * 5 + 4) % len(_SIX_VERTEX_POOLS)]
        perm = _NON_ALPHA_PERMS[(s_val * 5 + occ) % len(_NON_ALPHA_PERMS)]
        a_l, b_l, c_l = six[0], six[1], six[2]
        sec_raw = (six[3], six[4], six[5])
        d_l, e_l, f_l = sec_raw[perm[0]], sec_raw[perm[1]], sec_raw[perm[2]]
        # Exclude lesson.md Worked Example 2 (47, 69)
        pool = tuple(t for t in _DISTINCT_SCALENE_ANGLES if not (t[0] == 47 and t[1] == 69))
        ang_a, ang_b, ang_c = pick_from_pool(pool, NODE_ID, seed, rng, salt=41, occ=occ)
        var = _pick_safe_variable(rng, six)
        ask_slot = (s_val + occ) % 2  # 0 -> ask ∠D matching ∠A; 1 -> ask ∠E matching ∠B
        x_val = ang_a if ask_slot == 0 else ang_b
        distractor_val = ang_b if ask_slot == 0 else ang_a
        return {
            "a_l": a_l,
            "b_l": b_l,
            "c_l": c_l,
            "d_l": d_l,
            "e_l": e_l,
            "f_l": f_l,
            "ang_a": ang_a,
            "ang_b": ang_b,
            "ang_c": ang_c,
            "x_val": x_val,
            "distractor_val": distractor_val,
            "ask_slot": ask_slot,
            "unknown_var": var,
            "require_degree_symbol": True,
            "answer_unit": "°",
        }

    # --- KP 2: Standard Proofs (Paired & Shared-Side / Shared-Altitude RHS) ---
    if task_id == "congruence_standard_proof_sr":
        topo = sub_variant or (
            "detached_rotated",
            "shared_side_reflection",
            "altitude_rhs",
        )[occ % 3]
        if topo == "detached_rotated":
            proof_mode = occ % 4  # 0=sas, 1=aas, 2=sss, 3=rhs
            six = _SIX_VERTEX_POOLS[occ % len(_SIX_VERTEX_POOLS)]
            perm = _NON_ALPHA_PERMS[(occ // len(_SIX_VERTEX_POOLS) + s_val) % len(_NON_ALPHA_PERMS)]
            a_l, b_l, c_l = six[0], six[1], six[2]
            sec_raw = (six[3], six[4], six[5])
            d_l, e_l, f_l = sec_raw[perm[0]], sec_raw[perm[1]], sec_raw[perm[2]]
            if proof_mode == 3:
                acute_rhs = int(
                    pick_from_pool(
                        (36, 38, 40, 42, 48, 52, 54, 56), NODE_ID, seed, rng, salt=42, occ=occ
                    )
                )
                ang_a, ang_b, ang_c = acute_rhs, 90, 90 - acute_rhs
            else:
                ang_a, ang_b, ang_c = pick_from_pool(
                    _DISTINCT_SCALENE_ANGLES, NODE_ID, seed, rng, salt=44, occ=occ
                )
            we_side = int(pick_from_pool((7, 8, 9, 10, 11, 12, 14, 15), NODE_ID, seed, rng, salt=46, occ=occ))
            return {
                "sub_variant": topo,
                "topology": topo,
                "proof_mode": proof_mode,
                "a_l": a_l,
                "b_l": b_l,
                "c_l": c_l,
                "d_l": d_l,
                "e_l": e_l,
                "f_l": f_l,
                "ang_a": ang_a,
                "ang_b": ang_b,
                "ang_c": ang_c,
                "we_side": we_side,
                "we_var": _pick_safe_variable(rng, six),
            }

        proof_mode = (occ % 2) if topo == "shared_side_reflection" else 0
        four_idx = occ % len(_FOUR_VERTEX_POOLS)
        a_l, b_l, c_l, d_l = _FOUR_VERTEX_POOLS[four_idx]
        apex_deg = int(pick_from_pool((48, 52, 56, 62, 66, 70, 74), NODE_ID, seed, rng, salt=43, occ=occ))
        rhs_base_deg = int(pick_from_pool((38, 42, 46, 50, 54, 58, 62), NODE_ID, seed, rng, salt=53, occ=occ))
        we_side = int(pick_from_pool((7, 9, 10, 11, 12, 13, 14, 15), NODE_ID, seed, rng, salt=67, occ=occ))
        return {
            "sub_variant": topo,
            "topology": topo,
            "proof_mode": proof_mode,
            "a_l": a_l,
            "b_l": b_l,
            "c_l": c_l,
            "d_l": d_l,
            "apex_deg": apex_deg,
            "rhs_base_deg": rhs_base_deg,
            "we_side": we_side,
            "we_var": _pick_safe_variable(rng, (a_l, b_l, c_l, d_l)),
        }

    # --- KP 3: Parallel-Line, Bowtie & Quadrilateral Formal Congruence Proofs ---
    if task_id == "congruence_formal_proof_sr":
        topo = sub_variant or (
            "bowtie_hourglass",
            "parallelogram_diagonal",
        )[occ % 2]
        proof_mode = (occ % 3) if topo == "parallelogram_diagonal" else (occ % 2)
        four_idx = occ % len(_FOUR_VERTEX_POOLS)
        a_l, b_l, c_l, d_l = _FOUR_VERTEX_POOLS[four_idx]
        bow_idx = occ % len(_FIVE_BOWTIE_POOLS)
        ba, bb, bo, bc, bd = _FIVE_BOWTIE_POOLS[bow_idx]

        corner_deg = int(pick_from_pool((54, 58, 62, 66, 70, 74), NODE_ID, seed, rng, salt=47, occ=occ))
        bow_a_deg = int(pick_from_pool((46, 50, 54, 58, 62, 66, 70), NODE_ID, seed, rng, salt=59, occ=occ))
        bow_o_deg = int(pick_from_pool((48, 52, 56, 60, 64), NODE_ID, seed, rng, salt=61, occ=occ))
        all_v = (a_l, b_l, c_l, d_l) if topo != "bowtie_hourglass" else (ba, bb, bo, bc, bd)
        return {
            "sub_variant": topo,
            "topology": topo,
            "proof_mode": proof_mode,
            "a_l": a_l,
            "b_l": b_l,
            "c_l": c_l,
            "d_l": d_l,
            "ba": ba,
            "bb": bb,
            "bo": bo,
            "bc": bc,
            "bd": bd,
            "corner_deg": corner_deg,
            "bow_a_deg": bow_a_deg,
            "bow_o_deg": bow_o_deg,
            "we_var": _pick_safe_variable(rng, all_v),
        }

    # --- KP 4A: Two-Part Prove & "Hence Deduce" ---
    if task_id == "congruence_prove_and_deduce_sr":
        topo = sub_variant or ("shared_side_reflection", "bowtie_hourglass", "altitude_rhs")[occ % 3]
        proof_mode = occ % 2
        a_l, b_l, c_l, d_l = _FOUR_VERTEX_POOLS[(s_val * 5 + occ * 3 + 1) % len(_FOUR_VERTEX_POOLS)]
        ba, bb, bo, bc, bd = _FIVE_BOWTIE_POOLS[(s_val * 7 + occ * 3 + 1) % len(_FIVE_BOWTIE_POOLS)]
        all_v = (a_l, b_l, c_l, d_l) if topo != "bowtie_hourglass" else (ba, bb, bo, bc, bd)
        var = _pick_safe_variable(rng, all_v)

        if topo == "altitude_rhs":
            # Non-shortcuttable base half length in cm; exclude lesson.md WE5 (8 cm)
            side_pool = (6, 7, 9, 10, 11, 12, 13, 14, 15)
            deduce_val = int(pick_from_pool(side_pool, NODE_ID, seed, rng, salt=71, occ=occ))
            rhs_base_deg = int(pick_from_pool((40, 44, 48, 52, 56, 60), NODE_ID, seed, rng, salt=73, occ=occ))
            return {
                "sub_variant": topo,
                "topology": topo,
                "proof_mode": 0,
                "a_l": a_l,
                "b_l": b_l,
                "c_l": c_l,
                "d_l": d_l,
                "deduce_kind": "side",
                "x_val": deduce_val,
                "rhs_base_deg": rhs_base_deg,
                "unknown_var": var,
            }

        if topo == "bowtie_hourglass":
            # AAS -> deduce side length (cm) so never shortcuttable by alt. ∠s; SAS -> deduce angle (°)
            bow_o_deg = int(pick_from_pool((48, 52, 56, 60, 64), NODE_ID, seed, rng, salt=79, occ=occ))
            bow_a_deg = int(pick_from_pool((44, 48, 52, 56, 62, 66, 70), NODE_ID, seed, rng, salt=83, occ=occ))
            if proof_mode == 0:
                # AAS parallel bowtie -> deduce corresponding side OB = OD (cm)
                deduce_val = int(pick_from_pool((7, 8, 9, 10, 11, 12, 13, 14, 15), NODE_ID, seed, rng, salt=89, occ=occ))
                return {
                    "sub_variant": topo,
                    "topology": topo,
                    "proof_mode": 0,
                    "ba": ba,
                    "bb": bb,
                    "bo": bo,
                    "bc": bc,
                    "bd": bd,
                    "deduce_kind": "side",
                    "x_val": deduce_val,
                    "bow_o_deg": bow_o_deg,
                    "bow_a_deg": bow_a_deg,
                    "unknown_var": var,
                }
            # SAS bowtie -> deduce outer angle ∠C = ∠A (°)
            return {
                "sub_variant": topo,
                "topology": topo,
                "proof_mode": 1,
                "ba": ba,
                "bb": bb,
                "bo": bo,
                "bc": bc,
                "bd": bd,
                "deduce_kind": "angle",
                "x_val": bow_a_deg,
                "bow_o_deg": bow_o_deg,
                "bow_a_deg": bow_a_deg,
                "unknown_var": var,
            }

        # shared_side_reflection (SSS -> deduce apex angle °; SAS -> deduce side BC=BD cm)
        apex_deg = int(pick_from_pool((48, 52, 56, 62, 66, 70, 74, 108, 114, 118), NODE_ID, seed, rng, salt=97, occ=occ))
        if proof_mode == 0:
            return {
                "sub_variant": topo,
                "topology": topo,
                "proof_mode": 0,
                "a_l": a_l,
                "b_l": b_l,
                "c_l": c_l,
                "d_l": d_l,
                "deduce_kind": "angle",
                "x_val": apex_deg,
                "apex_deg": apex_deg,
                "unknown_var": var,
            }
        side_val = int(pick_from_pool((7, 9, 10, 11, 12, 14, 15, 16), NODE_ID, seed, rng, salt=101, occ=occ))
        return {
            "sub_variant": topo,
            "topology": topo,
            "proof_mode": 1,
            "a_l": a_l,
            "b_l": b_l,
            "c_l": c_l,
            "d_l": d_l,
            "deduce_kind": "side",
            "x_val": side_val,
            "apex_deg": 56,
            "unknown_var": var,
        }

    # --- KP 4B: Algebraic Deduction via ≡ △s (Sides or Angles) ---
    if task_id == "congruence_algebraic_deduction_sr":
        sv = sub_variant or ("side_eq" if occ % 2 == 0 else "angle_eq")
        a_l, b_l, c_l, d_l = _FOUR_VERTEX_POOLS[(s_val * 5 + occ * 3 + 3) % len(_FOUR_VERTEX_POOLS)]
        var = _pick_safe_variable(rng, (a_l, b_l, c_l, d_l))
        if sv == "side_eq":
            valid_s: list[tuple[int, int, int, int]] = []
            for m in (2, 3, 4):
                for x_val in (4, 5, 6, 7, 8, 10, 11):
                    for c in (-7, -5, -3, 3, 4, 5, 7):
                        target_rhs = m * x_val + c
                        if not (10 <= target_rhs <= 38):
                            continue
                        # Exclude lesson.md WE6a (2x - 5 = 13 -> x = 9)
                        if m == 2 and c == -5 and target_rhs == 13:
                            continue
                        valid_s.append((m, x_val, c, target_rhs))
            m, x_val, c, target_rhs = pick_from_pool(valid_s, NODE_ID, seed, rng, salt=103, occ=occ)
            return {
                "sub_variant": "side_eq",
                "a_l": a_l,
                "b_l": b_l,
                "c_l": c_l,
                "d_l": d_l,
                "m": m,
                "c": c,
                "x_val": x_val,
                "target_rhs": target_rhs,
                "rhs_step2": target_rhs - c,
                "unknown_var": var,
                "require_degree_symbol": False,
                "answer_unit": "cm",
            }
        # angle_eq
        valid_a: list[tuple[int, int, int, int]] = []
        for target_rhs in (48, 54, 58, 62, 66, 70, 74, 106, 112, 118):
            for m in (2, 3):
                for x_val in (14, 16, 18, 20, 22, 24, 26, 28, 32, 36):
                    c = target_rhs - m * x_val
                    if c == 0 or abs(c) > 28:
                        continue
                    valid_a.append((m, x_val, c, target_rhs))
        m, x_val, c, target_rhs = pick_from_pool(valid_a, NODE_ID, seed, rng, salt=107, occ=occ)
        return {
            "sub_variant": "angle_eq",
            "a_l": a_l,
            "b_l": b_l,
            "c_l": c_l,
            "d_l": d_l,
            "m": m,
            "c": c,
            "x_val": x_val,
            "target_rhs": target_rhs,
            "rhs_step2": target_rhs - c,
            "unknown_var": var,
            "require_degree_symbol": True,
            "answer_unit": "°",
        }

    # --- KP 4C: Angle-Sum Deduction via ≡ △s + sum of ∠s in △ ---
    if task_id == "congruence_angle_sum_deduction_sr":
        six = _SIX_VERTEX_POOLS[(s_val * 3 + occ * 7 + 5) % len(_SIX_VERTEX_POOLS)]
        perm = _NON_ALPHA_PERMS[(s_val * 3 + occ + 1) % len(_NON_ALPHA_PERMS)]
        a_l, b_l, c_l = six[0], six[1], six[2]
        sec_raw = (six[3], six[4], six[5])
        d_l, e_l, f_l = sec_raw[perm[0]], sec_raw[perm[1]], sec_raw[perm[2]]
        # Exclude lesson.md WE6b (53, 64 -> 63) and ensure alpha + beta != 90 so trap != x_val
        pool = tuple(
            (aa, bb, cc)
            for aa, bb, cc in _DISTINCT_SCALENE_ANGLES
            if (aa + bb) != 90 and not (aa == 53 and bb == 64)
        )
        alpha, beta, x_val = pick_from_pool(pool, NODE_ID, seed, rng, salt=109, occ=occ)
        var = _pick_safe_variable(rng, six)
        return {
            "a_l": a_l,
            "b_l": b_l,
            "c_l": c_l,
            "d_l": d_l,
            "e_l": e_l,
            "f_l": f_l,
            "alpha": alpha,
            "beta": beta,
            "sum_ab": alpha + beta,
            "x_val": x_val,
            "unknown_var": var,
            "require_degree_symbol": True,
            "answer_unit": "°",
        }

    raise ValueError(f"Unsupported task_id '{task_id}' in {NODE_ID}")


# ---------------------------------------------------------------------------
# Analytic Diagram Builders (Stage 0.6 + Option B Equal-Angle Groups)
# ---------------------------------------------------------------------------


def _build_shared_side_diagram(
    *,
    a_l: str,
    b_l: str,
    c_l: str,
    d_l: str,
    mode: str,
    seed: int,
    apex_deg: int = 58,
    seg_ac_lbl: str | None = None,
    seg_ad_lbl: str | None = None,
    seg_bc_lbl: str | None = None,
    seg_bd_lbl: str | None = None,
    ang_c_lbl: str | None = None,
    ang_d_lbl: str | None = None,
    mark_sub_a: bool = False,
) -> dict[str, Any]:
    """Construct a validated shared-side reflection diagram (SSS or SAS)."""

    def _candidate(s: int, attempt: int) -> dict[str, Any]:
        rng = random.Random(s * 1009 + attempt * 97 + 19)
        rot_deg = _stratified_rot(s, attempt, rng)
        flip_x = bool((s + attempt) % 2 == 1)
        flip_y = bool(((s // 2) + attempt) % 2 == 1)

        if mode == "sas":
            # Ensure half-angle at A is in [42°, 56°] so combined angle >= 84° >> 55° threshold for subLabels
            half_a = float(min(56, max(42, apex_deg if apex_deg <= 60 else 48)))
            side_ab = rng.uniform(136.0, 152.0)
            side_ac = rng.uniform(98.0, 114.0)
            a_pt, b_pt, c_pt = solve_triangle_sas((110.0, 130.0), 0.0, side_ab, half_a, side_ac)
            d_pt = reflect_point_across_line(c_pt, a_pt, b_pt)
        else:
            use_apex = float(min(118, max(48, apex_deg)))
            side_ca = rng.uniform(96.0, 112.0)
            side_cb = side_ca + rng.uniform(22.0, 34.0)
            c_pt, a_pt, b_pt = solve_triangle_sas((200.0, 74.0), 142.0, side_ca, use_apex, side_cb)
            d_pt = reflect_point_across_line(c_pt, a_pt, b_pt)

        cent_top: Point2D = ((a_pt[0] + b_pt[0] + c_pt[0]) / 3.0, (a_pt[1] + b_pt[1] + c_pt[1]) / 3.0)
        cent_bot: Point2D = ((a_pt[0] + b_pt[0] + d_pt[0]) / 3.0, (a_pt[1] + b_pt[1] + d_pt[1]) / 3.0)

        points = {
            a_l: make_point(*a_pt, a_l, show_dot=True),
            b_l: make_point(*b_pt, b_l, show_dot=True),
            c_l: make_point(*c_pt, c_l, show_dot=True),
            d_l: make_point(*d_pt, d_l, show_dot=True),
        }
        tick_bc = 2 if mode == "sss" else 0
        segments = [
            make_segment(a_l, b_l, style="solid", seg_id="seg_common"),
            make_segment(
                a_l,
                c_l,
                tick_marks=1,
                label=seg_ac_lbl,
                label_offset=_outward_seg_offset(a_pt, c_pt, cent_top, 16.0) if seg_ac_lbl else None,
                seg_id="seg_ac",
            ),
            make_segment(
                a_l,
                d_l,
                tick_marks=1,
                label=seg_ad_lbl,
                label_offset=_outward_seg_offset(a_pt, d_pt, cent_bot, 16.0) if seg_ad_lbl else None,
                seg_id="seg_ad",
            ),
            make_segment(
                b_l,
                c_l,
                tick_marks=tick_bc,
                label=seg_bc_lbl,
                label_offset=_outward_seg_offset(b_pt, c_pt, cent_top, 16.0) if seg_bc_lbl else None,
                seg_id="seg_bc",
            ),
            make_segment(
                b_l,
                d_l,
                tick_marks=tick_bc,
                label=seg_bd_lbl,
                label_offset=_outward_seg_offset(b_pt, d_pt, cent_bot, 16.0) if seg_bd_lbl else None,
                seg_id="seg_bd",
            ),
        ]
        polygons = [
            make_polygon([a_l, b_l, c_l], fill="rgba(14, 165, 233, 0.08)"),
            make_polygon([a_l, b_l, d_l], fill="rgba(245, 158, 11, 0.08)"),
        ]
        angles: list[dict[str, Any]] = []
        if mode == "sas":
            angles.extend(
                [
                    make_angle(
                        a_l,
                        b_l,
                        c_l,
                        arc_count=1,
                        radius=28.0 if mark_sub_a else 22.0,
                        marker="dot",
                        equal_group="eq_a",
                        sub_label="1" if mark_sub_a else None,
                        angle_id="ang_a1",
                    ),
                    make_angle(
                        a_l,
                        b_l,
                        d_l,
                        arc_count=1,
                        radius=28.0 if mark_sub_a else 22.0,
                        marker="dot",
                        equal_group="eq_a",
                        sub_label="2" if mark_sub_a else None,
                        angle_id="ang_a2",
                    ),
                ]
            )
        if ang_c_lbl:
            angles.append(
                make_angle(
                    c_l, a_l, b_l, arc_count=0, radius=22.0, label=ang_c_lbl, highlight=True, angle_id="ang_c"
                )
            )
        if ang_d_lbl:
            angles.append(
                make_angle(
                    d_l, a_l, b_l, arc_count=0, radius=22.0, label=ang_d_lbl, highlight=True, angle_id="ang_d"
                )
            )
        alt_text = (
            f"Two triangles {a_l}{b_l}{c_l} and {a_l}{b_l}{d_l} sharing solid common side {a_l}{b_l} "
            f"with minimal congruence markings."
        )
        raw = build_diagram_spec(
            alt_text=alt_text, points=points, segments=segments, polygons=polygons, angles=angles
        )
        return transform_diagram_spec(raw, rotation_deg=rot_deg, flip_x=flip_x, flip_y=flip_y, margin=22.0)

    return build_validated_diagram(seed, _candidate)


def _build_parallelogram_diagonal_diagram(
    *,
    a_l: str,
    b_l: str,
    c_l: str,
    d_l: str,
    mode: str,
    seed: int,
    corner_deg: int = 64,
    ang_b_lbl: str | None = None,
    ang_d_lbl: str | None = None,
) -> dict[str, Any]:
    """Construct a validated parallelogram-split-by-diagonal diagram (AAS or SAS, zero angle spoilers)."""

    def _candidate(s: int, attempt: int) -> dict[str, Any]:
        rng = random.Random(s * 1009 + attempt * 89 + 29)
        rot_deg = _stratified_rot(s, attempt, rng)
        flip_x = bool((s + attempt) % 2 == 1)
        flip_y = bool(((s // 2) + attempt) % 2 == 1)

        short_side = rng.uniform(98.0, 114.0)
        long_side = short_side * rng.uniform(1.38, 1.66)
        d_pt = (86.0, 194.0)
        c_pt = point_on_ray(d_pt, 0.0, long_side)
        a_pt = point_on_ray(d_pt, -float(corner_deg), short_side)
        b_pt = parallel_through(a_pt, d_pt, c_pt, long_side)

        points = {
            a_l: make_point(*a_pt, a_l, show_dot=True),
            b_l: make_point(*b_pt, b_l, show_dot=True),
            c_l: make_point(*c_pt, c_l, show_dot=True),
            d_l: make_point(*d_pt, d_l, show_dot=True),
        }
        if mode == "aas":
            segments = [
                make_segment(a_l, b_l, parallel_marks=1, seg_id="seg_ab"),
                make_segment(d_l, c_l, parallel_marks=1, seg_id="seg_dc"),
                make_segment(d_l, a_l, parallel_marks=2, seg_id="seg_da"),
                make_segment(c_l, b_l, parallel_marks=2, seg_id="seg_cb"),
                make_segment(a_l, c_l, style="solid", seg_id="seg_common"),
            ]
        else:
            # SAS: AB // DC and AB = DC (1 parallel chevron + 1 tick), solid common diagonal AC
            segments = [
                make_segment(a_l, b_l, parallel_marks=1, tick_marks=1, seg_id="seg_ab"),
                make_segment(d_l, c_l, parallel_marks=1, tick_marks=1, seg_id="seg_dc"),
                make_segment(d_l, a_l, seg_id="seg_da"),
                make_segment(c_l, b_l, seg_id="seg_cb"),
                make_segment(a_l, c_l, style="solid", seg_id="seg_common"),
            ]
        polygons = [
            make_polygon([a_l, b_l, c_l], fill="rgba(14, 165, 233, 0.08)"),
            make_polygon([a_l, c_l, d_l], fill="rgba(245, 158, 11, 0.08)"),
        ]
        angles: list[dict[str, Any]] = []
        if ang_b_lbl:
            angles.append(
                make_angle(b_l, a_l, c_l, arc_count=0, radius=22.0, label=ang_b_lbl, highlight=True, angle_id="ang_b")
            )
        if ang_d_lbl:
            angles.append(
                make_angle(d_l, a_l, c_l, arc_count=0, radius=22.0, label=ang_d_lbl, highlight=True, angle_id="ang_d")
            )
        alt_text = (
            f"Quadrilateral {a_l}{b_l}{c_l}{d_l} split by solid diagonal {a_l}{c_l} into triangles "
            f"{a_l}{b_l}{c_l} and {c_l}{d_l}{a_l} with aligned parallel chevrons."
        )
        raw = build_diagram_spec(
            alt_text=alt_text, points=points, segments=segments, polygons=polygons, angles=angles
        )
        return transform_diagram_spec(raw, rotation_deg=rot_deg, flip_x=flip_x, flip_y=flip_y, margin=22.0)

    return build_validated_diagram(seed, _candidate)


def _build_altitude_rhs_diagram(
    *,
    a_l: str,
    b_l: str,
    c_l: str,
    d_l: str,
    seed: int,
    rhs_base_deg: int = 50,
    mark_hyp_ticks: bool = True,
    mark_base_ticks: bool = False,
    seg_bd_lbl: str | None = None,
    seg_dc_lbl: str | None = None,
    ang_b_lbl: str | None = None,
    ang_c_lbl: str | None = None,
) -> dict[str, Any]:
    """Construct a validated altitude-split right-angled triangle pair (RHS or 2-legs SAS trap)."""

    def _candidate(s: int, attempt: int) -> dict[str, Any]:
        rng = random.Random(s * 1009 + attempt * 83 + 31)
        rot_deg = _stratified_rot(s, attempt, rng)
        flip_x = bool((s + attempt) % 2 == 1)
        flip_y = bool(((s // 2) + attempt) % 2 == 1)

        half_base = rng.uniform(78.0, 94.0)
        d_pt, b_pt, a_pt = solve_triangle_aas((210.0, 192.0), 180.0, half_base, 90.0, float(rhs_base_deg))
        c_pt = reflect_point_across_line(b_pt, a_pt, d_pt)
        cent_l: Point2D = ((a_pt[0] + b_pt[0] + d_pt[0]) / 3.0, (a_pt[1] + b_pt[1] + d_pt[1]) / 3.0)
        cent_r: Point2D = ((a_pt[0] + c_pt[0] + d_pt[0]) / 3.0, (a_pt[1] + c_pt[1] + d_pt[1]) / 3.0)

        points = {
            a_l: make_point(*a_pt, a_l, show_dot=True),
            b_l: make_point(*b_pt, b_l, show_dot=True),
            c_l: make_point(*c_pt, c_l, show_dot=True),
            d_l: make_point(*d_pt, d_l, show_dot=True),
        }
        segments = [
            make_segment(a_l, b_l, tick_marks=1 if mark_hyp_ticks else 0, seg_id="seg_hyp_1"),
            make_segment(a_l, c_l, tick_marks=1 if mark_hyp_ticks else 0, seg_id="seg_hyp_2"),
            make_segment(
                b_l,
                d_l,
                tick_marks=1 if mark_base_ticks else 0,
                label=seg_bd_lbl,
                label_offset=_outward_seg_offset(b_pt, d_pt, cent_l, 16.0) if seg_bd_lbl else None,
                seg_id="seg_base_1",
            ),
            make_segment(
                d_l,
                c_l,
                tick_marks=1 if mark_base_ticks else 0,
                label=seg_dc_lbl,
                label_offset=_outward_seg_offset(d_pt, c_pt, cent_r, 16.0) if seg_dc_lbl else None,
                seg_id="seg_base_2",
            ),
            make_segment(a_l, d_l, style="solid", seg_id="seg_common"),
        ]
        polygons = [
            make_polygon([a_l, b_l, d_l], fill="rgba(14, 165, 233, 0.08)"),
            make_polygon([a_l, c_l, d_l], fill="rgba(245, 158, 11, 0.08)"),
        ]
        angles: list[dict[str, Any]] = [
            make_angle(d_l, a_l, c_l, kind="right", radius=14.0, angle_id="ang_right"),
        ]
        if ang_b_lbl:
            angles.append(
                make_angle(b_l, a_l, d_l, arc_count=0, radius=22.0, label=ang_b_lbl, highlight=True, angle_id="ang_b")
            )
        if ang_c_lbl:
            angles.append(
                make_angle(c_l, a_l, d_l, arc_count=0, radius=22.0, label=ang_c_lbl, highlight=True, angle_id="ang_c")
            )
        alt_text = (
            f"Triangle {a_l}{b_l}{c_l} split by solid perpendicular altitude {a_l}{d_l} meeting "
            f"{b_l}{c_l} at a 90° right angle at {d_l}."
        )
        raw = build_diagram_spec(
            alt_text=alt_text, points=points, segments=segments, polygons=polygons, angles=angles
        )
        return transform_diagram_spec(raw, rotation_deg=rot_deg, flip_x=flip_x, flip_y=flip_y, margin=22.0)

    return build_validated_diagram(seed, _candidate)


def _build_bowtie_diagram(
    *,
    a_l: str,
    b_l: str,
    o_l: str,
    c_l: str,
    d_l: str,
    mode: str,
    seed: int,
    ang_o: int = 56,
    ang_a: int = 58,
    seg_ob_lbl: str | None = None,
    seg_od_lbl: str | None = None,
    ang_a_lbl: str | None = None,
    ang_c_lbl: str | None = None,
) -> dict[str, Any]:
    """Construct a validated bowtie diagram (AAS parallel or SAS; zero dot spoilers on vert. opp. / alt. ∠s)."""

    def _candidate(s: int, attempt: int) -> dict[str, Any]:
        rng = random.Random(s * 1009 + attempt * 79 + 37)
        rot_deg = _stratified_rot(s, attempt, rng)
        flip_x = bool((s + attempt) % 2 == 1)
        flip_y = bool(((s // 2) + attempt) % 2 == 1)

        eff_a = min(70, max(44, ang_a))
        eff_o = min(64, max(46, ang_o))
        if eff_o + eff_a > 134:
            eff_a = 132 - eff_o
        arm_oa = rng.uniform(104.0, 118.0)
        centre = (210.0, 130.0)
        o_pt, a_pt, b_pt = solve_triangle_aas(centre, 152.0, arm_oa, float(eff_o), float(eff_a))
        c_pt = (2.0 * o_pt[0] - a_pt[0], 2.0 * o_pt[1] - a_pt[1])
        d_pt = (2.0 * o_pt[0] - b_pt[0], 2.0 * o_pt[1] - b_pt[1])

        cent_1: Point2D = ((a_pt[0] + b_pt[0] + o_pt[0]) / 3.0, (a_pt[1] + b_pt[1] + o_pt[1]) / 3.0)
        cent_2: Point2D = ((c_pt[0] + d_pt[0] + o_pt[0]) / 3.0, (c_pt[1] + d_pt[1] + o_pt[1]) / 3.0)

        points = {
            a_l: make_point(*a_pt, a_l, show_dot=True),
            b_l: make_point(*b_pt, b_l, show_dot=True),
            o_l: make_point(*o_pt, o_l, show_dot=True),
            c_l: make_point(*c_pt, c_l, show_dot=True),
            d_l: make_point(*d_pt, d_l, show_dot=True),
        }
        polygons = [
            make_polygon([a_l, b_l, o_l], fill="rgba(14, 165, 233, 0.08)"),
            make_polygon([c_l, d_l, o_l], fill="rgba(245, 158, 11, 0.08)"),
        ]
        if mode == "aas":
            segments = [
                make_segment(o_l, a_l, tick_marks=1, seg_id="seg_oa"),
                make_segment(o_l, c_l, tick_marks=1, seg_id="seg_oc"),
                make_segment(
                    o_l,
                    b_l,
                    label=seg_ob_lbl,
                    label_offset=_outward_seg_offset(o_pt, b_pt, cent_1, 16.0) if seg_ob_lbl else None,
                    seg_id="seg_ob",
                ),
                make_segment(
                    o_l,
                    d_l,
                    label=seg_od_lbl,
                    label_offset=_outward_seg_offset(o_pt, d_pt, cent_2, 16.0) if seg_od_lbl else None,
                    seg_id="seg_od",
                ),
                make_segment(a_l, b_l, parallel_marks=1, seg_id="seg_ab"),
                make_segment(d_l, c_l, parallel_marks=1, seg_id="seg_dc"),
            ]
        else:
            segments = [
                make_segment(o_l, a_l, tick_marks=1, seg_id="seg_oa"),
                make_segment(o_l, c_l, tick_marks=1, seg_id="seg_oc"),
                make_segment(o_l, b_l, tick_marks=2, seg_id="seg_ob"),
                make_segment(o_l, d_l, tick_marks=2, seg_id="seg_od"),
                make_segment(a_l, b_l, seg_id="seg_ab"),
                make_segment(d_l, c_l, seg_id="seg_dc"),
            ]
        angles: list[dict[str, Any]] = []
        if ang_a_lbl:
            angles.append(
                make_angle(a_l, b_l, o_l, arc_count=0, radius=20.0, label=ang_a_lbl, highlight=True, angle_id="ang_a")
            )
        if ang_c_lbl:
            angles.append(
                make_angle(c_l, d_l, o_l, arc_count=0, radius=20.0, label=ang_c_lbl, highlight=True, angle_id="ang_c")
            )
        alt_text = (
            f"Two triangles {a_l}{o_l}{b_l} and {c_l}{o_l}{d_l} meeting at central vertex {o_l} "
            f"where straight lines {a_l}{o_l}{c_l} and {b_l}{o_l}{d_l} cross."
        )
        raw = build_diagram_spec(
            alt_text=alt_text, points=points, segments=segments, polygons=polygons, angles=angles
        )
        return transform_diagram_spec(raw, rotation_deg=rot_deg, flip_x=flip_x, flip_y=flip_y, margin=22.0)

    return build_validated_diagram(seed, _candidate)


def _build_detached_condition_diagram(
    *,
    a_l: str,
    b_l: str,
    c_l: str,
    d_l: str,
    e_l: str,
    f_l: str,
    condition: str,
    ang_a: int,
    ang_b: int,
    seed: int,
    show_values: dict[str, str] | None = None,
) -> dict[str, Any]:
    """Construct a validated pair of detached rotated/reflected triangles for KP1/KP2/KP4C."""
    vals = show_values or {}

    def _candidate(s: int, attempt: int) -> dict[str, Any]:
        rng = random.Random(s * 1009 + attempt * 73 + 41)
        rot1 = _stratified_rot(s, attempt, rng)
        rot2 = (rot1 + rng.uniform(55.0, 295.0)) % 360.0
        mirror_second = bool((s + attempt) % 2 == 0)
        flip_sides = bool(((s // 2) + attempt) % 2 == 1)
        flip_y = bool(((s // 3) + attempt) % 2 == 1)

        if condition in ("rhs", "right_legs_sas"):
            eff_a = float(min(56, max(34, ang_a)))
            eff_b = 90.0
            side_c = rng.uniform(86.0, 98.0)
            scale2 = 1.0
        elif condition == "invalid_aaa":
            eff_a, eff_b = float(ang_a), float(ang_b)
            side_c = rng.uniform(76.0, 84.0)
            scale2 = 1.32
        else:
            eff_a, eff_b = float(ang_a), float(ang_b)
            side_c = rng.uniform(90.0, 102.0)
            scale2 = 1.0

        a_pt, b_pt, c_pt, d_pt, e_pt, f_pt = _build_detached_pair_points(
            ang_a=eff_a,
            ang_b=eff_b,
            side_c=side_c,
            scale_second=scale2,
            rot1=rot1,
            rot2=rot2,
            mirror_second=mirror_second,
            flip_sides=flip_sides,
            y_jitter_1=rng.uniform(-6.0, 6.0),
            y_jitter_2=rng.uniform(-6.0, 6.0),
        )
        c1: Point2D = ((a_pt[0] + b_pt[0] + c_pt[0]) / 3.0, (a_pt[1] + b_pt[1] + c_pt[1]) / 3.0)
        c2: Point2D = ((d_pt[0] + e_pt[0] + f_pt[0]) / 3.0, (d_pt[1] + e_pt[1] + f_pt[1]) / 3.0)

        points = {
            a_l: make_point(*a_pt, a_l, show_dot=True),
            b_l: make_point(*b_pt, b_l, show_dot=True),
            c_l: make_point(*c_pt, c_l, show_dot=True),
            d_l: make_point(*d_pt, d_l, show_dot=True),
            e_l: make_point(*e_pt, e_l, show_dot=True),
            f_l: make_point(*f_pt, f_l, show_dot=True),
        }
        polygons = [
            make_polygon([a_l, b_l, c_l], fill="rgba(14, 165, 233, 0.08)"),
            make_polygon([d_l, e_l, f_l], fill="rgba(245, 158, 11, 0.08)"),
        ]

        # Tick marks and angle markers by condition
        t_ab = t_bc = t_ac = 0
        angles: list[dict[str, Any]] = []

        if condition == "sss":
            t_ab, t_bc, t_ac = 1, 2, 3
        elif condition == "sas":
            t_ab, t_ac = 1, 2
            angles.extend(
                [
                    make_angle(a_l, b_l, c_l, arc_count=1, radius=18.0, marker="dot", equal_group="eq_a", angle_id="ang_a"),
                    make_angle(d_l, e_l, f_l, arc_count=1, radius=18.0, marker="dot", equal_group="eq_a", angle_id="ang_d"),
                ]
            )
        elif condition == "aas":
            t_bc = 1
            angles.extend(
                [
                    make_angle(a_l, b_l, c_l, arc_count=1, radius=18.0, marker="dot", equal_group="eq_a", angle_id="ang_a"),
                    make_angle(d_l, e_l, f_l, arc_count=1, radius=18.0, marker="dot", equal_group="eq_a", angle_id="ang_d"),
                    make_angle(b_l, a_l, c_l, arc_count=2, radius=18.0, marker="cross", equal_group="eq_b", angle_id="ang_b"),
                    make_angle(e_l, d_l, f_l, arc_count=2, radius=18.0, marker="cross", equal_group="eq_b", angle_id="ang_e"),
                ]
            )
        elif condition == "rhs":
            # Right angle at B/E; hypotenuse AC/DF (1 tick); leg AB/DE (2 ticks)
            t_ac, t_ab = 1, 2
            angles.extend(
                [
                    make_angle(b_l, a_l, c_l, kind="right", radius=13.0, angle_id="ang_right_1"),
                    make_angle(e_l, d_l, f_l, kind="right", radius=13.0, angle_id="ang_right_2"),
                ]
            )
        elif condition == "right_legs_sas":
            # Right angle at B/E; BOTH LEGS AB=DE (1 tick) and BC=EF (2 ticks); hypotenuse AC/DF UNMARKED
            t_ab, t_bc = 1, 2
            angles.extend(
                [
                    make_angle(b_l, a_l, c_l, kind="right", radius=13.0, angle_id="ang_right_1"),
                    make_angle(e_l, d_l, f_l, kind="right", radius=13.0, angle_id="ang_right_2"),
                ]
            )
        elif condition == "invalid_aaa":
            angles.extend(
                [
                    make_angle(a_l, b_l, c_l, arc_count=1, radius=18.0, marker="dot", equal_group="eq_a", angle_id="ang_a"),
                    make_angle(d_l, e_l, f_l, arc_count=1, radius=18.0, marker="dot", equal_group="eq_a", angle_id="ang_d"),
                    make_angle(b_l, a_l, c_l, arc_count=2, radius=18.0, marker="cross", equal_group="eq_b", angle_id="ang_b"),
                    make_angle(e_l, d_l, f_l, arc_count=2, radius=18.0, marker="cross", equal_group="eq_b", angle_id="ang_e"),
                    make_angle(c_l, a_l, b_l, arc_count=3, radius=18.0, equal_group="eq_c", angle_id="ang_c"),
                    make_angle(f_l, d_l, e_l, arc_count=3, radius=18.0, equal_group="eq_c", angle_id="ang_f"),
                ]
            )
        elif condition == "invalid_ass":
            # Two marked sides AB (1 tick), BC (2 ticks), and NON-INCLUDED angle A/D (dot)
            t_ab, t_bc = 1, 2
            angles.extend(
                [
                    make_angle(a_l, b_l, c_l, arc_count=1, radius=18.0, marker="dot", equal_group="eq_a", angle_id="ang_a"),
                    make_angle(d_l, e_l, f_l, arc_count=1, radius=18.0, marker="dot", equal_group="eq_a", angle_id="ang_d"),
                ]
            )
        elif condition == "direct_labels":
            # Plain labelled congruent pair (Option B: arc_count=0 for plain angle values)
            if "ang_a" in vals:
                angles.append(make_angle(a_l, b_l, c_l, arc_count=0, radius=20.0, label=vals["ang_a"], angle_id="ang_a"))
            if "ang_b" in vals:
                angles.append(make_angle(b_l, a_l, c_l, arc_count=0, radius=20.0, label=vals["ang_b"], angle_id="ang_b"))
            if "ang_c" in vals:
                angles.append(make_angle(c_l, a_l, b_l, arc_count=0, radius=20.0, label=vals["ang_c"], angle_id="ang_c"))
            if "ang_d" in vals:
                angles.append(
                    make_angle(
                        d_l, e_l, f_l, arc_count=0, radius=20.0, label=vals["ang_d"],
                        highlight=vals.get("hl_ang") == "ang_d", angle_id="ang_d",
                    )
                )
            if "ang_e" in vals:
                angles.append(
                    make_angle(
                        e_l, d_l, f_l, arc_count=0, radius=20.0, label=vals["ang_e"],
                        highlight=vals.get("hl_ang") == "ang_e", angle_id="ang_e",
                    )
                )
            if "ang_f" in vals:
                angles.append(
                    make_angle(
                        f_l, d_l, e_l, arc_count=0, radius=20.0, label=vals["ang_f"],
                        highlight=vals.get("hl_ang") == "ang_f", angle_id="ang_f",
                    )
                )

        # Optional extra plain angle labels for worked examples (never collide with existing vertex arcs)
        existing_ang_ids = {a["id"] for a in angles if "id" in a}
        for key, (vtx, r1, r2) in (
            ("ang_a", (a_l, b_l, c_l)),
            ("ang_b", (b_l, a_l, c_l)),
            ("ang_c", (c_l, a_l, b_l)),
            ("ang_d", (d_l, e_l, f_l)),
            ("ang_e", (e_l, d_l, f_l)),
            ("ang_f", (f_l, d_l, e_l)),
        ):
            if condition != "direct_labels" and key in vals and key not in existing_ang_ids:
                angles.append(
                    make_angle(vtx, r1, r2, arc_count=0, radius=20.0, label=vals[key], angle_id=key)
                )

        def _seg(u: str, v: str, u_pt: Point2D, v_pt: Point2D, cent: Point2D, ticks: int, key: str) -> dict[str, Any]:
            lbl = vals.get(key)
            return make_segment(
                u,
                v,
                tick_marks=ticks,
                label=lbl,
                label_offset=_outward_seg_offset(u_pt, v_pt, cent, 16.0) if lbl else None,
                seg_id=key,
            )

        segments = [
            _seg(a_l, b_l, a_pt, b_pt, c1, t_ab, "seg_ab"),
            _seg(b_l, c_l, b_pt, c_pt, c1, t_bc, "seg_bc"),
            _seg(a_l, c_l, a_pt, c_pt, c1, t_ac, "seg_ac"),
            _seg(d_l, e_l, d_pt, e_pt, c2, t_ab, "seg_de"),
            _seg(e_l, f_l, e_pt, f_pt, c2, t_bc, "seg_ef"),
            _seg(d_l, f_l, d_pt, f_pt, c2, t_ac, "seg_df"),
        ]
        alt_text = (
            f"Two separate triangles {a_l}{b_l}{c_l} and {d_l}{e_l}{f_l}, with the second rotated "
            f"or reflected, displaying minimal side and angle markings."
        )
        raw = build_diagram_spec(
            alt_text=alt_text, points=points, segments=segments, polygons=polygons, angles=angles
        )
        return transform_diagram_spec(raw, rotation_deg=0.0, flip_x=False, flip_y=flip_y, margin=20.0)

    return build_validated_diagram(seed, _candidate)


# ---------------------------------------------------------------------------
# Proof Spec Assembly Helper (KP 3 and KP 4A)
# ---------------------------------------------------------------------------


def _build_formal_proof_payload(
    *,
    topo: str,
    proof_mode: int,
    params: dict[str, Any],
    rng: random.Random,
    include_deduction: bool,
) -> dict[str, Any]:
    """Build verified formal proof rows, proof_header_latex, options, reason_bank, steps, and hints."""
    if topo == "detached_rotated":
        a_l, b_l, c_l = params["a_l"], params["b_l"], params["c_l"]
        d_l, e_l, f_l = params["d_l"], params["e_l"], params["f_l"]
        tri1, tri2 = f"{a_l}{b_l}{c_l}", f"{d_l}{e_l}{f_l}"
        vmap = {a_l: d_l, b_l: e_l, c_l: f_l}
        bad_tri2s = _verify_and_build_congruence_distractors(tri1, tri2, vmap)

        if proof_mode == 0:
            cond = "SAS"
            given_desc = (
                f"${a_l}{b_l} = {d_l}{e_l}$, included angle $\\angle {a_l} = \\angle {d_l}$, "
                f"and ${a_l}{c_l} = {d_l}{f_l}$"
            )
            facts = [
                (f"{a_l}{b_l} = {d_l}{e_l}", f"${a_l}{b_l} = {d_l}{e_l}$", "Given"),
                (f"∠{a_l} = ∠{d_l}", f"$\\angle {a_l} = \\angle {d_l}$", "Given"),
                (f"{a_l}{c_l} = {d_l}{f_l}", f"${a_l}{c_l} = {d_l}{f_l}$", "Given"),
            ]
            stmt_distractors = [
                f"${b_l}{c_l} = {e_l}{f_l}$",
                f"${a_l}{b_l} = {d_l}{f_l}$",
                f"$\\angle {b_l} = \\angle {e_l}$",
            ]
            reason_distractors = ("SSS", "AAS", "RHS", "Common side", "vert. opp. ∠s", "≡ △s")
        elif proof_mode == 1:
            cond = "AAS"
            given_desc = (
                f"$\\angle {a_l} = \\angle {d_l}$, $\\angle {b_l} = \\angle {e_l}$, "
                f"and ${b_l}{c_l} = {e_l}{f_l}$"
            )
            facts = [
                (f"∠{a_l} = ∠{d_l}", f"$\\angle {a_l} = \\angle {d_l}$", "Given"),
                (f"∠{b_l} = ∠{e_l}", f"$\\angle {b_l} = \\angle {e_l}$", "Given"),
                (f"{b_l}{c_l} = {e_l}{f_l}", f"${b_l}{c_l} = {e_l}{f_l}$", "Given"),
            ]
            stmt_distractors = [
                f"${a_l}{b_l} = {d_l}{e_l}$",
                f"${a_l}{c_l} = {d_l}{f_l}$",
                f"$\\angle {a_l} = \\angle {e_l}$",
            ]
            reason_distractors = ("SSS", "SAS", "RHS", "Common side", "vert. opp. ∠s", "≡ △s")
        elif proof_mode == 2:
            cond = "SSS"
            given_desc = (
                f"${a_l}{b_l} = {d_l}{e_l}$, ${b_l}{c_l} = {e_l}{f_l}$, "
                f"and ${a_l}{c_l} = {d_l}{f_l}$"
            )
            facts = [
                (f"{a_l}{b_l} = {d_l}{e_l}", f"${a_l}{b_l} = {d_l}{e_l}$", "Given"),
                (f"{b_l}{c_l} = {e_l}{f_l}", f"${b_l}{c_l} = {e_l}{f_l}$", "Given"),
                (f"{a_l}{c_l} = {d_l}{f_l}", f"${a_l}{c_l} = {d_l}{f_l}$", "Given"),
            ]
            stmt_distractors = [
                f"${a_l}{b_l} = {e_l}{f_l}$",
                f"$\\angle {a_l} = \\angle {d_l}$",
                f"$\\angle {b_l} = \\angle {e_l}$",
            ]
            reason_distractors = ("SAS", "AAS", "RHS", "Common side", "vert. opp. ∠s", "≡ △s")
        else:
            cond = "RHS"
            given_desc = (
                f"$\\angle {b_l} = 90^\\circ$ and $\\angle {e_l} = 90^\\circ$, "
                f"hypotenuses ${a_l}{c_l} = {d_l}{f_l}$, and legs ${a_l}{b_l} = {d_l}{e_l}$"
            )
            facts = [
                (f"∠{b_l} = ∠{e_l}", f"$\\angle {b_l} = \\angle {e_l}$", "Given"),
                (f"{a_l}{c_l} = {d_l}{f_l}", f"${a_l}{c_l} = {d_l}{f_l}$", "Given"),
                (f"{a_l}{b_l} = {d_l}{e_l}", f"${a_l}{b_l} = {d_l}{e_l}$", "Given"),
            ]
            stmt_distractors = [
                f"${b_l}{c_l} = {e_l}{f_l}$",
                f"${a_l}{c_l} = {d_l}{e_l}$",
                f"$\\angle {a_l} = \\angle {d_l}$",
            ]
            reason_distractors = ("SAS", "SSS", "AAS", "Common side", "vert. opp. ∠s", "≡ △s")

        deduce_target_tex = f"{e_l}{f_l}"
        deduce_source_tex = f"{b_l}{c_l}"
        hint1 = (
            f"Compare $\\triangle {tri1}$ and $\\triangle {tri2}$ carefully by matching the tick "
            f"marks and angle markings (not alphabetical order), and pair each given equality with its reason."
        )

    elif topo == "shared_side_reflection":
        a_l, b_l, c_l, d_l = params["a_l"], params["b_l"], params["c_l"], params["d_l"]
        tri1, tri2 = f"{a_l}{b_l}{c_l}", f"{a_l}{b_l}{d_l}"
        vmap = {a_l: a_l, b_l: b_l, c_l: d_l}
        bad_tri2s = _verify_and_build_congruence_distractors(tri1, tri2, vmap)

        if proof_mode == 0:
            # SSS
            cond = "SSS"
            given_desc = f"solid common side ${a_l}{b_l}$, ${a_l}{c_l} = {a_l}{d_l}$, and ${b_l}{c_l} = {b_l}{d_l}$"
            facts = [
                (f"{a_l}{c_l} = {a_l}{d_l}", f"${a_l}{c_l} = {a_l}{d_l}$", "Given"),
                (f"{b_l}{c_l} = {b_l}{d_l}", f"${b_l}{c_l} = {b_l}{d_l}$", "Given"),
                (f"{a_l}{b_l} = {a_l}{b_l}", f"${a_l}{b_l} = {a_l}{b_l}$", "Common side"),
            ]
            stmt_distractors = [
                f"${a_l}{c_l} = {b_l}{d_l}$",
                f"${b_l}{c_l} = {a_l}{d_l}$",
                f"$\\angle {c_l} = \\angle {d_l}$",
            ]
            reason_distractors = ("SAS", "AAS", "RHS", "vert. opp. ∠s", "≡ △s")
        else:
            # SAS with explicitly drawn subLabel="1" and subLabel="2" at A
            cond = "SAS"
            given_desc = (
                f"solid common side ${a_l}{b_l}$, ${a_l}{c_l} = {a_l}{d_l}$, "
                f"and $\\hat{{{a_l}}}_1 = \\hat{{{a_l}}}_2$"
            )
            facts = [
                (f"{a_l}{c_l} = {a_l}{d_l}", f"${a_l}{c_l} = {a_l}{d_l}$", "Given"),
                (f"∠{a_l}_1 = ∠{a_l}_2", f"$\\hat{{{a_l}}}_1 = \\hat{{{a_l}}}_2$", "Given"),
                (f"{a_l}{b_l} = {a_l}{b_l}", f"${a_l}{b_l} = {a_l}{b_l}$", "Common side"),
            ]
            stmt_distractors = [
                f"${b_l}{c_l} = {b_l}{d_l}$",
                f"${a_l}{c_l} = {b_l}{d_l}$",
                f"$\\angle {c_l} = \\angle {d_l}$",
            ]
            reason_distractors = ("SSS", "AAS", "RHS", "vert. opp. ∠s", "≡ △s")

        deduce_target_tex = f"\\angle {d_l}" if params.get("deduce_kind") == "angle" else f"{b_l}{d_l}"
        deduce_source_tex = f"\\angle {c_l}" if params.get("deduce_kind") == "angle" else f"{b_l}{c_l}"
        hint1 = (
            f"Compare $\\triangle {tri1}$ and $\\triangle {tri2}$: list the equal given parts "
            f"marked on the diagram and remember that ${a_l}{b_l}$ belongs to both triangles."
        )

    elif topo == "parallelogram_diagonal":
        a_l, b_l, c_l, d_l = params["a_l"], params["b_l"], params["c_l"], params["d_l"]
        tri1, tri2 = f"{a_l}{b_l}{c_l}", f"{c_l}{d_l}{a_l}"
        vmap = {a_l: c_l, b_l: d_l, c_l: a_l}
        bad_tri2s = _verify_and_build_congruence_distractors(tri1, tri2, vmap)
        alt_ab_dc = format_parallel_reason("alt", f"{a_l}{b_l}", f"{d_l}{c_l}")
        alt_ad_bc = format_parallel_reason("alt", f"{a_l}{d_l}", f"{b_l}{c_l}")
        corr_ab_dc = format_parallel_reason("corr", f"{a_l}{b_l}", f"{d_l}{c_l}")

        if proof_mode == 0:
            # AAS with 2 pairs of parallel sides + solid diagonal AC
            cond = "AAS"
            given_desc = (
                f"${a_l}{b_l} \\parallel {d_l}{c_l}$ and ${a_l}{d_l} \\parallel {b_l}{c_l}$ "
                f"with diagonal ${a_l}{c_l}$"
            )
            facts = [
                (f"∠{b_l}{a_l}{c_l} = ∠{d_l}{c_l}{a_l}", f"$\\angle {b_l}{a_l}{c_l} = \\angle {d_l}{c_l}{a_l}$", alt_ab_dc),
                (f"∠{b_l}{c_l}{a_l} = ∠{d_l}{a_l}{c_l}", f"$\\angle {b_l}{c_l}{a_l} = \\angle {d_l}{a_l}{c_l}$", alt_ad_bc),
                (f"{a_l}{c_l} = {a_l}{c_l}", f"${a_l}{c_l} = {a_l}{c_l}$", "Common side"),
            ]
            stmt_distractors = [
                f"$\\angle {b_l}{a_l}{c_l} = \\angle {b_l}{c_l}{a_l}$",
                f"${a_l}{b_l} = {b_l}{c_l}$",
                f"$\\angle {b_l} = \\angle {d_l}$",
            ]
            reason_distractors = ("Given", "SAS", "SSS", corr_ab_dc, "vert. opp. ∠s")
            hint1 = (
                f"Use the parallel arrows on the diagram to spot Z-shaped alternate angles along "
                f"the shared diagonal ${a_l}{c_l}$, and remember to state the common side."
            )
        elif proof_mode == 1:
            # SAS with AB // DC and AB = DC + solid diagonal AC
            cond = "SAS"
            given_desc = (
                f"${a_l}{b_l} \\parallel {d_l}{c_l}$ and ${a_l}{b_l} = {d_l}{c_l}$ "
                f"with diagonal ${a_l}{c_l}$"
            )
            facts = [
                (f"{a_l}{b_l} = {d_l}{c_l}", f"${a_l}{b_l} = {d_l}{c_l}$", "Given"),
                (f"∠{b_l}{a_l}{c_l} = ∠{d_l}{c_l}{a_l}", f"$\\angle {b_l}{a_l}{c_l} = \\angle {d_l}{c_l}{a_l}$", alt_ab_dc),
                (f"{a_l}{c_l} = {a_l}{c_l}", f"${a_l}{c_l} = {a_l}{c_l}$", "Common side"),
            ]
            stmt_distractors = [
                f"$\\angle {b_l}{a_l}{c_l} = \\angle {b_l}{c_l}{a_l}$",
                f"${a_l}{d_l} = {b_l}{c_l}$",
                f"$\\angle {b_l} = \\angle {d_l}$",
            ]
            reason_distractors = ("AAS", "SSS", "RHS", corr_ab_dc, "vert. opp. ∠s")
            hint1 = (
                f"Use the parallel arrows on the diagram to spot Z-shaped alternate angles along "
                f"the shared diagonal ${a_l}{c_l}$, and remember to state the common side."
            )
        else:
            # SSS using opp. sides of ∥gram + Common side (zero angle/tick spoilers)
            cond = "SSS"
            given_desc = (
                f"parallelogram ${a_l}{b_l}{c_l}{d_l}$ (${a_l}{b_l} \\parallel {d_l}{c_l}$ "
                f"and ${a_l}{d_l} \\parallel {b_l}{c_l}$) with diagonal ${a_l}{c_l}$"
            )
            facts = [
                (f"{a_l}{b_l} = {d_l}{c_l}", f"${a_l}{b_l} = {d_l}{c_l}$", "opp. sides of ∥gram"),
                (f"{b_l}{c_l} = {d_l}{a_l}", f"${b_l}{c_l} = {d_l}{a_l}$", "opp. sides of ∥gram"),
                (f"{a_l}{c_l} = {a_l}{c_l}", f"${a_l}{c_l} = {a_l}{c_l}$", "Common side"),
            ]
            stmt_distractors = [
                f"${a_l}{b_l} = {b_l}{c_l}$",
                f"$\\angle {b_l}{a_l}{c_l} = \\angle {b_l}{c_l}{a_l}$",
                f"$\\angle {b_l} = \\angle {d_l}$",
            ]
            reason_distractors = ("Given", "SAS", "AAS", "opp. ∠s of ∥gram", alt_ab_dc, "vert. opp. ∠s")
            hint1 = (
                f"In parallelogram ${a_l}{b_l}{c_l}{d_l}$, opposite sides are equal "
                f"and diagonal ${a_l}{c_l}$ is shared by both triangles."
            )

        deduce_target_tex = f"\\angle {d_l}"
        deduce_source_tex = f"\\angle {b_l}"

    elif topo == "altitude_rhs":
        a_l, b_l, c_l, d_l = params["a_l"], params["b_l"], params["c_l"], params["d_l"]
        tri1, tri2 = f"{a_l}{b_l}{d_l}", f"{a_l}{c_l}{d_l}"
        vmap = {a_l: a_l, b_l: c_l, d_l: d_l}
        bad_tri2s = _verify_and_build_congruence_distractors(tri1, tri2, vmap)
        cond = "RHS"
        given_desc = (
            f"altitude ${a_l}{d_l} \\perp {b_l}{c_l}$ (so $\\angle {a_l}{d_l}{b_l} = 90^\\circ$ "
            f"and $\\angle {a_l}{d_l}{c_l} = 90^\\circ$) and ${a_l}{b_l} = {a_l}{c_l}$"
        )
        facts = [
            (f"∠{a_l}{d_l}{b_l} = ∠{a_l}{d_l}{c_l}", f"$\\angle {a_l}{d_l}{b_l} = \\angle {a_l}{d_l}{c_l}$", "Given"),
            (f"{a_l}{b_l} = {a_l}{c_l}", f"${a_l}{b_l} = {a_l}{c_l}$", "Given"),
            (f"{a_l}{d_l} = {a_l}{d_l}", f"${a_l}{d_l} = {a_l}{d_l}$", "Common side"),
        ]
        stmt_distractors = [
            f"${b_l}{d_l} = {d_l}{c_l}$",
            f"$\\angle {b_l} = \\angle {c_l}$",
            f"${a_l}{b_l} = {b_l}{d_l}$",
        ]
        reason_distractors = ("SAS", "SSS", "AAS", "∠s on a str. line", "≡ △s")
        deduce_target_tex = f"{d_l}{c_l}"
        deduce_source_tex = f"{b_l}{d_l}"
        hint1 = (
            f"Check the three pieces needed for a right-angled proof in $\\triangle {tri1}$ and "
            f"$\\triangle {tri2}$: the $90^\\circ$ right angles at ${d_l}$, the equal hypotenuses, "
            f"and the shared altitude ${a_l}{d_l}$."
        )

    else:  # bowtie_hourglass
        ba, bb, bo, bc, bd = params["ba"], params["bb"], params["bo"], params["bc"], params["bd"]
        tri1, tri2 = f"{ba}{bo}{bb}", f"{bc}{bo}{bd}"
        vmap = {ba: bc, bo: bo, bb: bd}
        bad_tri2s = _verify_and_build_congruence_distractors(tri1, tri2, vmap)
        alt_ab_dc = format_parallel_reason("alt", f"{ba}{bb}", f"{bd}{bc}")
        corr_ab_dc = format_parallel_reason("corr", f"{ba}{bb}", f"{bd}{bc}")

        if proof_mode == 0:
            # AAS parallel bowtie (zero dot spoilers)
            cond = "AAS"
            given_desc = (
                f"straight lines ${ba}{bo}{bc}$ and ${bb}{bo}{bd}$ meeting at ${bo}$, "
                f"with ${ba}{bb} \\parallel {bd}{bc}$ and ${bo}{ba} = {bo}{bc}$"
            )
            facts = [
                (f"∠{ba}{bo}{bb} = ∠{bc}{bo}{bd}", f"$\\angle {ba}{bo}{bb} = \\angle {bc}{bo}{bd}$", "vert. opp. ∠s"),
                (f"∠{bb}{ba}{bo} = ∠{bd}{bc}{bo}", f"$\\angle {bb}{ba}{bo} = \\angle {bd}{bc}{bo}$", alt_ab_dc),
                (f"{bo}{ba} = {bo}{bc}", f"${bo}{ba} = {bo}{bc}$", "Given"),
            ]
            stmt_distractors = [
                f"${bo}{bb} = {bo}{bd}$",
                f"${ba}{bb} = {bd}{bc}$",
                f"$\\angle {ba}{bo}{bb} = \\angle {bb}{ba}{bo}$",
            ]
            reason_distractors = ("SAS", "SSS", "Common side", corr_ab_dc, "≡ △s")
            deduce_target_tex = f"{bo}{bd}"
            deduce_source_tex = f"{bo}{bb}"
            hint1 = (
                f"Look at the crossing straight lines at ${bo}$ for vertically opposite angles, "
                f"and use ${ba}{bb} \\parallel {bd}{bc}$ to spot alternate angles."
            )
        else:
            # SAS bowtie (zero dot spoilers)
            cond = "SAS"
            given_desc = (
                f"straight lines ${ba}{bo}{bc}$ and ${bb}{bo}{bd}$ meeting at ${bo}$, "
                f"with ${bo}{ba} = {bo}{bc}$ and ${bo}{bb} = {bo}{bd}$"
            )
            facts = [
                (f"{bo}{ba} = {bo}{bc}", f"${bo}{ba} = {bo}{bc}$", "Given"),
                (f"∠{ba}{bo}{bb} = ∠{bc}{bo}{bd}", f"$\\angle {ba}{bo}{bb} = \\angle {bc}{bo}{bd}$", "vert. opp. ∠s"),
                (f"{bo}{bb} = {bo}{bd}", f"${bo}{bb} = {bo}{bd}$", "Given"),
            ]
            stmt_distractors = [
                f"${ba}{bb} = {bd}{bc}$",
                f"$\\angle {bb}{ba}{bo} = \\angle {bd}{bc}{bo}$",
                f"${bo}{ba} = {bo}{bd}$",
            ]
            reason_distractors = ("SSS", "AAS", "RHS", "Common side", "≡ △s")
            deduce_target_tex = f"\\angle {bc}"
            deduce_source_tex = f"\\angle {ba}"
            hint1 = (
                f"Count the two pairs of equal marked segments meeting at ${bo}$, and identify "
                f"the included angle formed where straight lines ${ba}{bo}{bc}$ and ${bb}{bo}{bd}$ cross."
            )

    # Assemble statement_options for r1..r3 (all 3 valid statements + 3 distractors, shuffled)
    fact_options = [f[1] for f in facts] + stmt_distractors
    rng.shuffle(fact_options)

    # Assemble conclusion options for r4 (exact correspondence + 3 invalid permutations)
    concl_canon = f"△{tri1} ≡ △{tri2}"
    concl_tex = f"$\\triangle {tri1} \\equiv \\triangle {tri2}$"
    concl_options = [concl_tex] + [f"$\\triangle {tri1} \\equiv \\triangle {bt}$" for bt in bad_tri2s]
    rng.shuffle(concl_options)

    required_reasons = [f[2] for f in facts] + [cond]
    if include_deduction:
        required_reasons.append("≡ △s")
    reason_bank = _build_reason_bank(required_reasons, reason_distractors, rng, min_size=6, max_size=8)

    rows_prompt: list[StatementReasonRowPrompt] = [
        StatementReasonRowPrompt(
            row_id="r1",
            part=1,
            statement_prefix_latex=r"$\text{1.}$",
            statement_placeholder="Select statement 1",
            statement_input_type="select_statement",
            statement_options=list(fact_options),
            require_reason=True,
            accepted_reasons=(
                ["Given", "∠s on a str. line"] if topo == "altitude_rhs" else None
            ),
        ),
        StatementReasonRowPrompt(
            row_id="r2",
            part=1,
            statement_prefix_latex=r"$\text{2.}$",
            statement_placeholder="Select statement 2",
            statement_input_type="select_statement",
            statement_options=list(fact_options),
            require_reason=True,
        ),
        StatementReasonRowPrompt(
            row_id="r3",
            part=1,
            statement_prefix_latex=r"$\text{3.}$",
            statement_placeholder="Select statement 3",
            statement_input_type="select_statement",
            statement_options=list(fact_options),
            require_reason=True,
        ),
        StatementReasonRowPrompt(
            row_id="r4",
            part=1,
            statement_prefix_latex=r"$\therefore$",
            statement_placeholder="Select congruence conclusion",
            statement_input_type="select_statement",
            statement_options=list(concl_options),
            require_reason=True,
        ),
    ]

    canon_rows: list[dict[str, str]] = [
        {"row_id": "r1", "statement": facts[0][0], "reason": facts[0][2]},
        {"row_id": "r2", "statement": facts[1][0], "reason": facts[1][2]},
        {"row_id": "r3", "statement": facts[2][0], "reason": facts[2][2]},
        {"row_id": "r4", "statement": concl_canon, "reason": cond},
    ]

    def _reason_to_math_latex(r_str: str) -> str:
        if r_str == "opp. sides of ∥gram":
            return r"\text{opp. sides of }\parallel\text{gram}"
        if r_str == "≡ △s":
            return r"\equiv \triangle\text{s}"
        if "∠" not in r_str and "//" not in r_str and "∥" not in r_str and "△" not in r_str:
            return rf"\text{{{r_str}}}"
        return (
            r_str.replace("∠s", r"\angle\text{s}")
            .replace("∠", r"\angle ")
            .replace("△s", r"\triangle\text{s}")
            .replace("△", r"\triangle ")
            .replace(" // ", r" \parallel ")
            .replace("∥gram", r"\parallel\text{gram}")
            .replace("vert. opp. ", r"\text{vert. opp. }")
            .replace("alt. ", r"\text{alt. }")
            .replace("corr. ", r"\text{corr. }")
            .replace("opp. sides of ", r"\text{opp. sides of }")
        )

    clean_steps: list[str] = [
        f"$\\text{{In }} \\triangle {tri1} \\text{{ and }} \\triangle {tri2}:$",
        f"${facts[0][1].strip('$')} \\quad ({_reason_to_math_latex(facts[0][2])})$",
        f"${facts[1][1].strip('$')} \\quad ({_reason_to_math_latex(facts[1][2])})$",
        f"${facts[2][1].strip('$')} \\quad ({_reason_to_math_latex(facts[2][2])})$",
        f"$\\therefore \\triangle {tri1} \\equiv \\triangle {tri2} \\quad (\\text{{{cond}}})$",
    ]

    if include_deduction:
        var = params["unknown_var"]
        x_val = int(params["x_val"])
        is_ang = params["deduce_kind"] == "angle"
        u_sfx = "°" if is_ang else "cm"
        stmt_val = f"{x_val}°" if is_ang else f"{x_val}"
        rows_prompt.append(
            StatementReasonRowPrompt(
                row_id="r5",
                part=2,
                statement_prefix_latex=f"${var} =$",
                statement_placeholder="Value with °" if is_ang else "Length in cm",
                statement_input_type="math_input",
                require_reason=True,
                unit_suffix=u_sfx,
            )
        )
        canon_rows.append({"row_id": "r5", "statement": stmt_val, "reason": "≡ △s"})
        if is_ang:
            clean_steps.append(
                f"${var} = {x_val}^\\circ \\quad (\\equiv \\triangle\\text{{s}})$"
            )
        else:
            clean_steps.append(
                f"${var} = {x_val}\\text{{ cm}} \\quad (\\equiv \\triangle\\text{{s}})$"
            )

    proof_header_latex = f"In $\\triangle {tri1}$ and $\\triangle {tri2}$:"
    sr_spec = StatementReasonSpec(
        mode="two_part_proof",
        reason_bank=reason_bank,
        rows=rows_prompt,
        proof_header_latex=proof_header_latex,
        unordered_proof_groups=[["r1", "r2", "r3"]],
    )
    return {
        "tri1": tri1,
        "tri2": tri2,
        "cond": cond,
        "given_desc": given_desc,
        "facts": facts,
        "concl_tex": concl_tex,
        "deduce_target_tex": deduce_target_tex,
        "deduce_source_tex": deduce_source_tex,
        "sr_spec": sr_spec,
        "canon_rows": canon_rows,
        "steps": clean_steps,
        "hint1": hint1,
    }


# ---------------------------------------------------------------------------
# Problem Renderer (All 8 Tasks Across KP 1 – KP 4)
# ---------------------------------------------------------------------------


def _render_problem(
    task_id: str,
    params: dict[str, Any],
    rng: random.Random,
    *,
    seed: int,
) -> dict[str, Any]:
    # --- KP 1: Congruence Conditions MCQ ---
    if task_id == "congruence_condition_mcq":
        sv = params["sub_variant"]
        use_shared = bool(params["use_shared"])
        if use_shared and sv in ("sss", "sas"):
            p_l, q_l, r_l, s_l = params["p_l"], params["q_l"], params["r_l"], params["s_l"]
            diagram = _build_shared_side_diagram(
                a_l=p_l, b_l=q_l, c_l=r_l, d_l=s_l, mode=sv, seed=seed, apex_deg=int(params["ang_a"]), mark_sub_a=False
            )
            t1_name, t2_name = f"{p_l}{q_l}{r_l}", f"{p_l}{q_l}{s_l}"
            prompt = (
                f"Triangles $\\triangle {t1_name}$ and $\\triangle {t2_name}$ share solid common side "
                f"${p_l}{q_l}$ with the markings shown. Which SA CAPS congruence condition (if any) proves them congruent?"
            )
        elif use_shared and sv in ("rhs", "right_legs_sas"):
            p_l, q_l, r_l, s_l = params["p_l"], params["q_l"], params["r_l"], params["s_l"]
            diagram = _build_altitude_rhs_diagram(
                a_l=p_l,
                b_l=q_l,
                c_l=r_l,
                d_l=s_l,
                seed=seed,
                rhs_base_deg=int(params["ang_a"]),
                mark_hyp_ticks=(sv == "rhs"),
                mark_base_ticks=(sv == "right_legs_sas"),
            )
            t1_name, t2_name = f"{p_l}{q_l}{s_l}", f"{p_l}{r_l}{s_l}"
            prompt = (
                f"Right-angled triangles $\\triangle {t1_name}$ and $\\triangle {t2_name}$ share solid side "
                f"${p_l}{s_l}$ with $\\angle {p_l}{s_l}{r_l} = 90^\\circ$ and the tick marks shown. "
                "Which SA CAPS congruence condition (if any) proves them congruent?"
            )
        else:
            a_l, b_l, c_l = params["a_l"], params["b_l"], params["c_l"]
            d_l, e_l, f_l = params["d_l"], params["e_l"], params["f_l"]
            diagram = _build_detached_condition_diagram(
                a_l=a_l,
                b_l=b_l,
                c_l=c_l,
                d_l=d_l,
                e_l=e_l,
                f_l=f_l,
                condition=sv,
                ang_a=int(params["ang_a"]),
                ang_b=int(params["ang_b"]),
                seed=seed,
            )
            t1_name, t2_name = f"{a_l}{b_l}{c_l}", f"{d_l}{e_l}{f_l}"
            prompt = (
                f"Inspect the markings on $\\triangle {t1_name}$ and $\\triangle {t2_name}$. "
                "Which SA CAPS congruence condition (if any) guarantees that the two triangles are congruent?"
            )

        correct_map = {
            "sss": "SSS",
            "sas": "SAS",
            "aas": "AAS",
            "rhs": "RHS",
            "right_legs_sas": "SAS",
            "invalid_aaa": "Not necessarily congruent (AAA)",
            "invalid_ass": "Not necessarily congruent (ASS)",
        }
        correct_lbl = correct_map[sv]
        if sv == "right_legs_sas":
            distractors = ["RHS", "SSS", "Not necessarily congruent (ASS)"]
        elif sv == "invalid_ass":
            distractors = ["SAS", "AAS", "RHS"]
        elif sv == "invalid_aaa":
            distractors = ["AAS", "SSS", "SAS"]
        else:
            distractors = [c for c in _CONDITION_DISTRACTOR_POOL if c != correct_lbl]
            rng.shuffle(distractors)

        mc_options, correct_opt = build_mc_options(correct_lbl, distractors, rng, wrap_math=False)
        wrong_opts = [o.label_sa_latex for o in mc_options if o.option_id != correct_opt]
        misconceptions = {
            wrong_opts[0]: (
                f"Check which sides and angles are actually marked equal — {wrong_opts[0]} does not match the markings shown."
            ),
            wrong_opts[1]: (
                f"Re-check whether the marked angle is included between two marked sides or opposite a $90^\\circ$ angle (not {wrong_opts[1]})."
            ),
        }

        step_explanations = {
            "sss": [
                "Three pairs of corresponding sides are marked equal.",
                r"$\therefore \text{The triangles are congruent by SSS.}$",
            ],
            "sas": [
                "Two pairs of corresponding sides and the angle strictly between them are marked equal.",
                r"$\therefore \text{The triangles are congruent by SAS.}$",
            ],
            "aas": [
                "Two pairs of corresponding angles and one matching pair of sides are marked equal.",
                r"$\therefore \text{The triangles are congruent by AAS.}$",
            ],
            "rhs": [
                r"Both triangles have a $90^\circ$ angle, equal hypotenuses, and one equal leg.",
                r"$\therefore \text{The triangles are congruent by RHS.}$",
            ],
            "right_legs_sas": [
                r"The $90^\circ$ angle is included between the two equal legs; hypotenuses are unmarked.",
                r"$\therefore \text{The valid SA CAPS condition is SAS (not RHS).}$",
            ],
            "invalid_aaa": [
                "Only the three pairs of angles are marked equal, with no equal side lengths.",
                r"$\therefore \text{Not necessarily congruent (AAA gives same shape, not equal size).}$",
            ],
            "invalid_ass": [
                "Two sides and a non-included angle are marked; the angle is not between the two sides.",
                r"$\therefore \text{Not necessarily congruent (ASS is not a valid congruence test).}$",
            ],
        }
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex=(
                    "Count the marked equal sides and equal angles on both triangles. "
                    "Check whether any marked angle sits directly between two marked sides, "
                    "or whether the equal side is the hypotenuse opposite a $90^\\circ$ right angle."
                ),
                expected_sub_answer_exprs=[correct_lbl],
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex=(
                    "Recall that only $\\text{SSS}$, $\\text{SAS}$, $\\text{AAS}$, and $\\text{RHS}$ "
                    "guarantee congruence; $\\text{AAA}$ and $\\text{ASS}$ do not."
                ),
                expected_sub_answer_exprs=[correct_lbl],
            ),
        ]
        return {
            "prompt": prompt,
            "target_list": [correct_lbl],
            "steps": step_explanations[sv],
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

    # --- KP 2A: Corresponding Vertex Order MCQ ---
    if task_id == "congruence_vertex_order_mcq":
        sv = params["sub_variant"]
        a_l, b_l, c_l = params["a_l"], params["b_l"], params["c_l"]
        d_l, e_l, f_l = params["d_l"], params["e_l"], params["f_l"]
        tri1, tri2 = f"{a_l}{b_l}{c_l}", f"{d_l}{e_l}{f_l}"
        vmap = {a_l: d_l, b_l: e_l, c_l: f_l}
        bad_tri2s = _verify_and_build_congruence_distractors(tri1, tri2, vmap)

        diagram = _build_detached_condition_diagram(
            a_l=a_l,
            b_l=b_l,
            c_l=c_l,
            d_l=d_l,
            e_l=e_l,
            f_l=f_l,
            condition=sv,
            ang_a=int(params["ang_a"]),
            ang_b=int(params["ang_b"]),
            seed=seed,
        )
        correct_lbl = f"$\\triangle {tri1} \\equiv \\triangle {tri2}$"
        distractor_lbls = [f"$\\triangle {tri1} \\equiv \\triangle {bt}$" for bt in bad_tri2s]
        mc_options, correct_opt = build_mc_options(correct_lbl, distractor_lbls, rng, wrap_math=False)
        misconceptions = {
            distractor_lbls[0]: (
                f"That vertex order does not match the side and angle markings for $\\triangle {tri1}$."
            ),
            distractor_lbls[1]: (
                f"Trace each vertex of $\\triangle {tri1}$ to its matching marked corner on the second triangle instead of guessing {distractor_lbls[1]}."
            ),
        }

        tri2_alpha = "".join(sorted((d_l, e_l, f_l)))
        prompt = (
            f"Triangles $\\triangle {tri1}$ and $\\triangle {tri2_alpha}$ are congruent ({sv.upper()}). "
            f"Match the tick and angle markings carefully to choose the exact congruence statement starting with $\\triangle {tri1}$."
        )
        steps = [
            f"Match markings: ${a_l} \\leftrightarrow {d_l}$, ${b_l} \\leftrightarrow {e_l}$, ${c_l} \\leftrightarrow {f_l}$.",
            f"$\\therefore \\triangle {tri1} \\equiv \\triangle {tri2} \\quad (\\text{{{sv.upper()}}})$",
        ]
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex=(
                    f"Do not match letters alphabetically. Trace which vertex on the second triangle "
                    f"sits between the same marked sides or carries the same angle marker as ${a_l}$."
                ),
                expected_sub_answer_exprs=[correct_lbl],
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex=(
                    f"Write the second triangle in the exact matching order of ${a_l}$, ${b_l}$, ${c_l}$."
                ),
                expected_sub_answer_exprs=[correct_lbl],
            ),
        ]
        return {
            "prompt": prompt,
            "target_list": [correct_lbl],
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

    # --- KP 2B: Direct Side Equality (1-step ≡ △s) ---
    if task_id == "congruence_direct_side_sr":
        a_l, b_l, c_l = params["a_l"], params["b_l"], params["c_l"]
        d_l, e_l, f_l = params["d_l"], params["e_l"], params["f_l"]
        tri1, tri2 = f"{a_l}{b_l}{c_l}", f"{d_l}{e_l}{f_l}"
        vmap = {a_l: d_l, b_l: e_l, c_l: f_l}
        assert verify_vertex_correspondence(tri1, tri2, vmap)

        var = params["unknown_var"]
        x_val = int(params["x_val"])
        dist_val = int(params["distractor_val"])
        l_ab, l_bc = int(params["l_ab"]), int(params["l_bc"])
        ask_slot = int(params["ask_slot"])
        src_side = f"{a_l}{b_l}" if ask_slot == 0 else f"{b_l}{c_l}"
        dst_side = f"{d_l}{e_l}" if ask_slot == 0 else f"{e_l}{f_l}"
        dst_key = "seg_de" if ask_slot == 0 else "seg_ef"

        diagram = _build_detached_condition_diagram(
            a_l=a_l,
            b_l=b_l,
            c_l=c_l,
            d_l=d_l,
            e_l=e_l,
            f_l=f_l,
            condition="direct_labels",
            ang_a=int(params["ang_a"]),
            ang_b=int(params["ang_b"]),
            seed=seed,
            show_values={
                "seg_ab": format_sa_length_label(l_ab, decimal_places=0),
                "seg_bc": format_sa_length_label(l_bc, decimal_places=0),
                dst_key: f"{var} cm",
            },
        )
        reason = "≡ △s"
        bank = _build_reason_bank(
            [reason],
            ("SSS", "SAS", "AAS", "Common side", "opp. sides of ∥gram"),
            rng,
            min_size=5,
            max_size=5,
        )
        retry_spec = {
            "min_rows": 1,
            "steps": [
                {
                    "row_id": "s1",
                    "label": "Corresponding Side Equality & Reason",
                    "equation": f"{var} = {x_val}",
                    "require_equation": True,
                    "require_reason": True,
                    "reason": reason,
                    "unit_suffix": "cm",
                }
            ],
        }
        accepted_setups = [
            {"equation": f"{var} = {x_val}", "reasons": [reason]},
            {"equation": f"{dst_side} = {x_val}", "reasons": [reason]},
            {"equation": f"{dst_side} = {src_side}", "reasons": [reason]},
        ]
        sr_spec = StatementReasonSpec(
            mode="single_step_reason",
            reason_bank=bank,
            rows=[
                StatementReasonRowPrompt(
                    row_id="r1",
                    statement_prefix_latex=f"${var} =$",
                    statement_placeholder="Length in cm",
                    unit_suffix="cm",
                )
            ],
            accepted_setups=accepted_setups,
            accepted_paths=accepted_setups,
            accepted_reasons=[reason],
            retry_working_spec=retry_spec,
        )
        prompt = (
            f"Given $\\triangle {tri1} \\equiv \\triangle {tri2}$ with ${a_l}{b_l} = {l_ab}\\text{{ cm}}$ "
            f"and ${b_l}{c_l} = {l_bc}\\text{{ cm}}$, find the length ${var} = {dst_side}$ (in cm) "
            "and select the SA CAPS reason."
        )
        steps = [
            f"${dst_side} = {src_side} \\quad (\\equiv \\triangle\\text{{s}})$",
            f"${var} = {x_val}\\text{{ cm}}$",
        ]
        mc_options, correct_opt = build_mc_options(
            f"{x_val}\\text{{ cm}}",
            [
                f"{dist_val}\\text{{ cm}}",
                f"{x_val + 3}\\text{{ cm}}",
                f"{x_val + 5}\\text{{ cm}}",
                f"{x_val + dist_val}\\text{{ cm}}",
                f"{max(2, x_val - 2)}\\text{{ cm}}",
            ],
            rng,
            wrap_math=True,
        )
        misconceptions = {
            f"{dist_val} | {reason}": (
                f"Match the vertex order in $\\triangle {tri1} \\equiv \\triangle {tri2}$: "
                f"${dst_side}$ corresponds to ${src_side}$, not the other labelled side."
            ),
            f"{x_val + dist_val} | {reason}": (
                f"Do not add the two side lengths together; ${dst_side}$ equals corresponding side ${src_side}$ directly."
            ),
        }
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex=(
                    f"Use the vertex order in $\\triangle {tri1} \\equiv \\triangle {tri2}$ to identify "
                    f"which side of $\\triangle {tri1}$ corresponds to ${dst_side}$."
                ),
                expected_sub_answer_exprs=[f"{dst_side} = {src_side} | {reason}"],
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex=(
                    f"Read the length of ${src_side}$ from the diagram and pair it with reason $\\equiv \\triangle\\text{{s}}$."
                ),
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

    # --- KP 2C: Direct Angle Equality (1-step ≡ △s) ---
    if task_id == "congruence_direct_angle_sr":
        a_l, b_l, c_l = params["a_l"], params["b_l"], params["c_l"]
        d_l, e_l, f_l = params["d_l"], params["e_l"], params["f_l"]
        tri1, tri2 = f"{a_l}{b_l}{c_l}", f"{d_l}{e_l}{f_l}"
        vmap = {a_l: d_l, b_l: e_l, c_l: f_l}
        assert verify_vertex_correspondence(tri1, tri2, vmap)

        var = params["unknown_var"]
        ang_a, ang_b = int(params["ang_a"]), int(params["ang_b"])
        x_val = int(params["x_val"])
        dist_val = int(params["distractor_val"])
        ask_slot = int(params["ask_slot"])
        src_v = a_l if ask_slot == 0 else b_l
        dst_v = d_l if ask_slot == 0 else e_l
        dst_key = "ang_d" if ask_slot == 0 else "ang_e"

        diagram = _build_detached_condition_diagram(
            a_l=a_l,
            b_l=b_l,
            c_l=c_l,
            d_l=d_l,
            e_l=e_l,
            f_l=f_l,
            condition="direct_labels",
            ang_a=ang_a,
            ang_b=ang_b,
            seed=seed,
            show_values={
                "ang_a": format_sa_angle_label(ang_a, 0),
                "ang_b": format_sa_angle_label(ang_b, 0),
                dst_key: var,
                "hl_ang": dst_key,
            },
        )
        reason = "≡ △s"
        bank = _build_reason_bank(
            [reason],
            ("sum of ∠s in △", "SAS", "AAS", "vert. opp. ∠s", "opp. ∠s of ∥gram"),
            rng,
            min_size=5,
            max_size=5,
        )
        retry_spec = {
            "min_rows": 1,
            "steps": [
                {
                    "row_id": "s1",
                    "label": "Corresponding Angle Equality & Reason",
                    "equation": f"{var} = {x_val}°",
                    "require_equation": True,
                    "require_reason": True,
                    "reason": reason,
                    "unit_suffix": "°",
                }
            ],
        }
        accepted_setups = [
            {"equation": f"{var} = {x_val}°", "reasons": [reason]},
            {"equation": f"∠{dst_v} = {x_val}°", "reasons": [reason]},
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
            accepted_reasons=[reason],
            retry_working_spec=retry_spec,
        )
        prompt = (
            f"Given $\\triangle {tri1} \\equiv \\triangle {tri2}$ with $\\angle {a_l} = {ang_a}^\\circ$ "
            f"and $\\angle {b_l} = {ang_b}^\\circ$, find ${var} = \\angle {dst_v}$ (include $^\\circ$) "
            "and select the SA CAPS reason."
        )
        steps = [
            f"$\\angle {dst_v} = \\angle {src_v} \\quad (\\equiv \\triangle\\text{{s}})$",
            f"${var} = {x_val}^\\circ$",
        ]
        mc_options, correct_opt = build_mc_options(
            f"{x_val}^\\circ",
            [
                f"{dist_val}^\\circ",
                f"{180 - x_val}^\\circ",
                f"{int(params['ang_c'])}^\\circ",
                f"{x_val + 10}^\\circ",
                f"{max(12, x_val - 8)}^\\circ",
            ],
            rng,
            wrap_math=True,
        )
        misconceptions = {
            f"{dist_val}° | {reason}": (
                f"Check vertex correspondence in $\\triangle {tri1} \\equiv \\triangle {tri2}$: "
                f"$\\angle {dst_v}$ matches $\\angle {src_v}$."
            ),
            f"{180 - x_val}° | {reason}": (
                f"Corresponding angles of congruent triangles are equal, not supplementary ($180^\\circ - \\angle {src_v}$)."
            ),
        }
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex=(
                    f"Use the letter positions in $\\triangle {tri1} \\equiv \\triangle {tri2}$ to match "
                    f"vertex ${dst_v}$ to its corresponding vertex in $\\triangle {tri1}$."
                ),
                expected_sub_answer_exprs=[f"∠{dst_v} = ∠{src_v} | {reason}"],
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex=(
                    f"Read the size of $\\angle {src_v}$ from the diagram, include $^\\circ$, "
                    "and select reason $\\equiv \\triangle\\text{s}$."
                ),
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

    # --- KP 2 & KP 3: Formal 3-Statement Congruence Proofs (two_part_proof) ---
    if task_id in ("congruence_standard_proof_sr", "congruence_formal_proof_sr"):
        topo = params["topology"]
        pm = int(params["proof_mode"])
        proof = _build_formal_proof_payload(
            topo=topo, proof_mode=pm, params=params, rng=rng, include_deduction=False
        )
        if topo == "detached_rotated":
            cond_key = ("sas", "aas", "sss", "rhs")[pm % 4]
            diagram = _build_detached_condition_diagram(
                a_l=params["a_l"],
                b_l=params["b_l"],
                c_l=params["c_l"],
                d_l=params["d_l"],
                e_l=params["e_l"],
                f_l=params["f_l"],
                condition=cond_key,
                ang_a=int(params["ang_a"]),
                ang_b=int(params["ang_b"]),
                seed=seed,
            )
        elif topo == "shared_side_reflection":
            diagram = _build_shared_side_diagram(
                a_l=params["a_l"],
                b_l=params["b_l"],
                c_l=params["c_l"],
                d_l=params["d_l"],
                mode="sss" if pm == 0 else "sas",
                seed=seed,
                apex_deg=int(params["apex_deg"]),
                mark_sub_a=(pm == 1),
            )
        elif topo == "parallelogram_diagonal":
            diagram = _build_parallelogram_diagonal_diagram(
                a_l=params["a_l"],
                b_l=params["b_l"],
                c_l=params["c_l"],
                d_l=params["d_l"],
                mode="sas" if pm == 1 else "aas",
                seed=seed,
                corner_deg=int(params["corner_deg"]),
            )
        elif topo == "altitude_rhs":
            diagram = _build_altitude_rhs_diagram(
                a_l=params["a_l"],
                b_l=params["b_l"],
                c_l=params["c_l"],
                d_l=params["d_l"],
                seed=seed,
                rhs_base_deg=int(params["rhs_base_deg"]),
            )
        else:
            diagram = _build_bowtie_diagram(
                a_l=params["ba"],
                b_l=params["bb"],
                o_l=params["bo"],
                c_l=params["bc"],
                d_l=params["bd"],
                mode="aas" if pm == 0 else "sas",
                seed=seed,
                ang_o=int(params["bow_o_deg"]),
                ang_a=int(params["bow_a_deg"]),
            )

        prompt = (
            f"In the diagram, you are given {proof['given_desc']}. "
            f"Complete the formal 4-line SA CAPS proof that $\\triangle {proof['tri1']} \\equiv \\triangle {proof['tri2']}$."
        )
        canon_json = json.dumps(proof["canon_rows"], ensure_ascii=False)
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex=proof["hint1"],
                expected_sub_answer_exprs=[f"{proof['facts'][0][0]} | {proof['facts'][0][2]}"],
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex=(
                    f"List three distinct equal-part statements (in any order) with their SA CAPS reasons, "
                    f"then conclude $\\triangle {proof['tri1']} \\equiv \\triangle {proof['tri2']}$."
                ),
                expected_sub_answer_exprs=[canon_json],
            ),
        ]
        concl_opts = proof["sr_spec"].rows[3].statement_options or []
        concl_distractors = [opt for opt in concl_opts if opt != proof["concl_tex"]]
        mc_options, correct_opt = build_mc_options(
            proof["concl_tex"], concl_distractors, rng, wrap_math=False
        )
        misconceptions = {
            concl_distractors[0]: (
                f"Check the vertex correspondence in your conclusion — {concl_distractors[0]} swaps non-corresponding vertices."
            ),
            concl_distractors[1]: (
                f"Match each vertex of $\\triangle {proof['tri1']}$ to its exact partner in the second triangle."
            ),
        }
        return {
            "prompt": prompt,
            "target_list": [canon_json],
            "steps": proof["steps"],
            "diagram": diagram,
            "sr_spec": proof["sr_spec"],
            "retry_spec": None,
            "accepted_setups": None,
            "accepted_reasons": None,
            "mc_options": mc_options,
            "correct_opt": correct_opt,
            "misconceptions": misconceptions,
            "socratic": socratic,
        }

    # --- KP 4A: Two-Part Prove & "Hence Deduce" ---
    if task_id == "congruence_prove_and_deduce_sr":
        topo = params["topology"]
        pm = int(params["proof_mode"])
        var = params["unknown_var"]
        x_val = int(params["x_val"])
        is_ang = params["deduce_kind"] == "angle"
        proof = _build_formal_proof_payload(
            topo=topo, proof_mode=pm, params=params, rng=rng, include_deduction=True
        )
        if topo == "shared_side_reflection":
            if is_ang:
                diagram = _build_shared_side_diagram(
                    a_l=params["a_l"],
                    b_l=params["b_l"],
                    c_l=params["c_l"],
                    d_l=params["d_l"],
                    mode="sss",
                    seed=seed,
                    apex_deg=x_val,
                    ang_c_lbl=format_sa_angle_label(x_val, 0),
                    ang_d_lbl=var,
                )
                extra_given = f"and $\\angle {params['c_l']} = {x_val}^\\circ$"
                deduce_ask = f"hence deduce ${var} = \\angle {params['d_l']}$ (include $^\\circ$)"
            else:
                diagram = _build_shared_side_diagram(
                    a_l=params["a_l"],
                    b_l=params["b_l"],
                    c_l=params["c_l"],
                    d_l=params["d_l"],
                    mode="sas",
                    seed=seed,
                    apex_deg=int(params["apex_deg"]),
                    seg_bc_lbl=format_sa_length_label(x_val, decimal_places=0),
                    seg_bd_lbl=f"{var} cm",
                    mark_sub_a=True,
                )
                extra_given = f"and ${params['b_l']}{params['c_l']} = {x_val}\\text{{ cm}}$"
                deduce_ask = f"hence deduce ${var} = {params['b_l']}{params['d_l']}$ (in cm)"
        elif topo == "altitude_rhs":
            diagram = _build_altitude_rhs_diagram(
                a_l=params["a_l"],
                b_l=params["b_l"],
                c_l=params["c_l"],
                d_l=params["d_l"],
                seed=seed,
                rhs_base_deg=int(params["rhs_base_deg"]),
                seg_bd_lbl=format_sa_length_label(x_val, decimal_places=0),
                seg_dc_lbl=f"{var} cm",
            )
            extra_given = f"and ${params['b_l']}{params['d_l']} = {x_val}\\text{{ cm}}$"
            deduce_ask = f"hence deduce ${var} = {params['d_l']}{params['c_l']}$ (in cm)"
        else:  # bowtie_hourglass
            if is_ang:
                diagram = _build_bowtie_diagram(
                    a_l=params["ba"],
                    b_l=params["bb"],
                    o_l=params["bo"],
                    c_l=params["bc"],
                    d_l=params["bd"],
                    mode="sas",
                    seed=seed,
                    ang_o=int(params["bow_o_deg"]),
                    ang_a=x_val,
                    ang_a_lbl=format_sa_angle_label(x_val, 0),
                    ang_c_lbl=var,
                )
                extra_given = f"and $\\angle {params['ba']} = {x_val}^\\circ$"
                deduce_ask = f"hence deduce ${var} = \\angle {params['bc']}$ (include $^\\circ$)"
            else:
                diagram = _build_bowtie_diagram(
                    a_l=params["ba"],
                    b_l=params["bb"],
                    o_l=params["bo"],
                    c_l=params["bc"],
                    d_l=params["bd"],
                    mode="aas",
                    seed=seed,
                    ang_o=int(params["bow_o_deg"]),
                    ang_a=int(params["bow_a_deg"]),
                    seg_ob_lbl=format_sa_length_label(x_val, decimal_places=0),
                    seg_od_lbl=f"{var} cm",
                )
                extra_given = f"and ${params['bo']}{params['bb']} = {x_val}\\text{{ cm}}$"
                deduce_ask = f"hence deduce ${var} = {params['bo']}{params['bd']}$ (in cm)"

        prompt = (
            f"In the diagram, you are given {proof['given_desc']}, {extra_given}. "
            f"Part 1: Prove that $\\triangle {proof['tri1']} \\equiv \\triangle {proof['tri2']}$. "
            f"Part 2: {deduce_ask[0].upper() + deduce_ask[1:]} with its SA CAPS reason."
        )
        canon_json = json.dumps(proof["canon_rows"], ensure_ascii=False)
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex=proof["hint1"],
                expected_sub_answer_exprs=[f"{proof['facts'][0][0]} | {proof['facts'][0][2]}"],
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex=(
                    f"After proving $\\triangle {proof['tri1']} \\equiv \\triangle {proof['tri2']}$, "
                    "transfer the matching corresponding measurement in Part 2 with reason $\\equiv \\triangle\\text{s}$."
                ),
                expected_sub_answer_exprs=[canon_json],
            ),
        ]
        if is_ang:
            mc_options, correct_opt = build_mc_options(
                f"{x_val}^\\circ",
                [f"{180 - x_val}^\\circ", f"{x_val + 10}^\\circ", f"{max(12, x_val - 10)}^\\circ", f"{90 - min(80, x_val)}^\\circ"],
                rng,
                wrap_math=True,
            )
            misconceptions = {
                f"{180 - x_val}°": "Corresponding angles of congruent triangles are equal, not supplementary.",
                f"{x_val + 10}°": "Transfer the exact corresponding angle size directly using reason $\\equiv \\triangle\\text{s}$.",
            }
        else:
            mc_options, correct_opt = build_mc_options(
                f"{x_val}\\text{{ cm}}",
                [f"{x_val * 2}\\text{{ cm}}", f"{x_val + 3}\\text{{ cm}}", f"{max(2, x_val - 2)}\\text{{ cm}}", f"{x_val + 5}\\text{{ cm}}"],
                rng,
                wrap_math=True,
            )
            misconceptions = {
                f"{x_val * 2}": "The corresponding segment equals the single matching side, not double its length.",
                f"{x_val + 3}": "Read the exact corresponding side length from the proven congruent triangle ($\\equiv \\triangle\\text{s}$).",
            }
        return {
            "prompt": prompt,
            "target_list": [canon_json],
            "steps": proof["steps"],
            "diagram": diagram,
            "sr_spec": proof["sr_spec"],
            "retry_spec": None,
            "accepted_setups": None,
            "accepted_reasons": None,
            "mc_options": mc_options,
            "correct_opt": correct_opt,
            "misconceptions": misconceptions,
            "socratic": socratic,
        }

    # --- KP 4B: Algebraic Deduction via ≡ △s ---
    if task_id == "congruence_algebraic_deduction_sr":
        sv = params["sub_variant"]
        a_l, b_l, c_l, d_l = params["a_l"], params["b_l"], params["c_l"], params["d_l"]
        tri1, tri2 = f"{a_l}{b_l}{c_l}", f"{a_l}{b_l}{d_l}"
        vmap = {a_l: a_l, b_l: b_l, c_l: d_l}
        assert verify_vertex_correspondence(tri1, tri2, vmap)

        m, c_val = int(params["m"]), int(params["c"])
        x_val = int(params["x_val"])
        target_rhs = int(params["target_rhs"])
        rhs_s2 = int(params["rhs_step2"])
        var = params["unknown_var"]
        reason = "≡ △s"

        if sv == "side_eq":
            expr_plain = f"{m}{var} {_fmt_const_num(c_val)} cm"
            expr_eq = f"{m}{var} {_fmt_const_num(c_val)}"
            expr_tex = f"{m}{var} {_fmt_const_num(c_val)}"
            diagram = _build_shared_side_diagram(
                a_l=a_l,
                b_l=b_l,
                c_l=c_l,
                d_l=d_l,
                mode="sss",
                seed=seed,
                apex_deg=60,
                seg_bc_lbl=expr_plain,
                seg_bd_lbl=format_sa_length_label(target_rhs, decimal_places=0),
            )
            prompt = (
                f"Given $\\triangle {tri1} \\equiv \\triangle {tri2}$ with ${b_l}{c_l} = ({expr_tex})\\text{{ cm}}$ "
                f"and ${b_l}{d_l} = {target_rhs}\\text{{ cm}}$, solve for ${var}$ and select the SA CAPS reason."
            )
            steps = [
                f"${expr_tex} = {target_rhs} \\quad (\\equiv \\triangle\\text{{s}})$",
                f"${m}{var} = {rhs_s2}$",
                f"${var} = {x_val}$",
            ]
            step1_eq = f"{expr_eq} = {target_rhs}"
            step2_eq = f"{m}{var} = {rhs_s2}"
            final_eq = f"{var} = {x_val}"
            target_str = f"{x_val} | {reason}"
            u_sfx = None
            placeholder = f"Value of {var}"
        else:
            expr_plain = f"{m}{var} {_fmt_const_deg_plain(c_val)}"
            expr_tex = f"{m}{var} {_fmt_const_deg_latex(c_val)}"
            diagram = _build_shared_side_diagram(
                a_l=a_l,
                b_l=b_l,
                c_l=c_l,
                d_l=d_l,
                mode="sss",
                seed=seed,
                apex_deg=target_rhs,
                ang_c_lbl=format_sa_angle_label(target_rhs, 0),
                ang_d_lbl=expr_plain,
            )
            prompt = (
                f"Given $\\triangle {tri1} \\equiv \\triangle {tri2}$ with $\\angle {c_l} = {target_rhs}^\\circ$ "
                f"and $\\angle {d_l} = {expr_tex}$, solve for ${var}$ (include $^\\circ$) and select the SA CAPS reason."
            )
            steps = [
                f"${expr_tex} = {target_rhs}^\\circ \\quad (\\equiv \\triangle\\text{{s}})$",
                f"${m}{var} = {rhs_s2}^\\circ$",
                f"${var} = {x_val}^\\circ$",
            ]
            step1_eq = f"{expr_plain} = {target_rhs}°"
            step2_eq = f"{m}{var} = {rhs_s2}°"
            final_eq = f"{var} = {x_val}°"
            target_str = f"{x_val}° | {reason}"
            u_sfx = "°"
            placeholder = "Value with °"

        bank = _build_reason_bank(
            [reason],
            ("sum of ∠s in △", "SSS", "SAS", "Common side", "opp. ∠s of ∥gram"),
            rng,
            min_size=5,
            max_size=5,
        )
        step3_cfg: dict[str, Any] = {
            "row_id": "s3",
            "label": "Final Answer",
            "equation": final_eq,
            "require_equation": False,
            "require_reason": False,
        }
        if u_sfx is not None:
            step3_cfg["unit_suffix"] = u_sfx
        retry_spec = {
            "steps": [
                {
                    "row_id": "s1",
                    "label": "Equate Corresponding Parts & Reason",
                    "equation": step1_eq,
                    "require_equation": True,
                    "require_reason": True,
                    "reason": reason,
                },
                {
                    "row_id": "s2",
                    "label": "Isolate the Variable Term",
                    "equation": step2_eq,
                    "require_equation": True,
                    "require_reason": False,
                },
                step3_cfg,
            ]
        }
        accepted_setups = [
            {"equation": step1_eq, "reasons": [reason]},
        ]
        sr_spec = StatementReasonSpec(
            mode="single_step_reason",
            reason_bank=bank,
            rows=[
                StatementReasonRowPrompt(
                    row_id="r1",
                    statement_prefix_latex=f"${var} =$",
                    statement_placeholder=placeholder,
                    unit_suffix=u_sfx,
                )
            ],
            accepted_setups=accepted_setups,
            accepted_paths=accepted_setups,
            accepted_reasons=[reason],
            retry_working_spec=retry_spec,
        )
        sign_trap = (target_rhs + c_val) // m if (target_rhs + c_val) % m == 0 else x_val + 4
        if sign_trap == x_val or sign_trap <= 0:
            sign_trap = x_val + 4
        if u_sfx == "°":
            mc_options, correct_opt = build_mc_options(
                f"{x_val}^\\circ",
                [f"{sign_trap}^\\circ", f"{rhs_s2}^\\circ", f"{x_val + 6}^\\circ", f"{x_val + 10}^\\circ", f"{max(4, x_val - 4)}^\\circ"],
                rng,
                wrap_math=True,
            )
            misconceptions = {
                f"{sign_trap}° | {reason}": "Check your sign when moving the constant term across the equals sign.",
                f"{rhs_s2}° | {reason}": f"Remember to divide both sides of ${m}{var} = {rhs_s2}^\\circ$ by ${m}$.",
            }
        else:
            mc_options, correct_opt = build_mc_options(
                str(x_val), [str(sign_trap), str(rhs_s2), str(x_val + 5), str(x_val + 8), str(max(1, x_val - 2))], rng, wrap_math=True
            )
            misconceptions = {
                f"{sign_trap} | {reason}": "Check your sign when moving the constant term across the equals sign.",
                f"{rhs_s2} | {reason}": f"Remember to divide both sides of ${m}{var} = {rhs_s2}$ by ${m}$.",
            }
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex=(
                    f"Since $\\triangle {tri1} \\equiv \\triangle {tri2}$, set the two corresponding "
                    "expressions equal with reason $\\equiv \\triangle\\text{s}$."
                ),
                expected_sub_answer_exprs=[f"{step1_eq} | {reason}"],
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex=(
                    f"Solve ${m}{var} = {rhs_s2}{'^\\circ' if u_sfx == '°' else ''}$ by dividing both sides by ${m}$."
                ),
                expected_sub_answer_exprs=[target_str],
            ),
        ]
        return {
            "prompt": prompt,
            "target_list": [target_str],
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

    # --- KP 4C: Angle-Sum Deduction via ≡ △s + sum of ∠s in △ ---
    a_l, b_l, c_l = params["a_l"], params["b_l"], params["c_l"]
    d_l, e_l, f_l = params["d_l"], params["e_l"], params["f_l"]
    tri1, tri2 = f"{a_l}{b_l}{c_l}", f"{d_l}{e_l}{f_l}"
    vmap = {a_l: d_l, b_l: e_l, c_l: f_l}
    assert verify_vertex_correspondence(tri1, tri2, vmap)

    alpha, beta = int(params["alpha"]), int(params["beta"])
    sum_ab = int(params["sum_ab"])
    x_val = int(params["x_val"])
    var = params["unknown_var"]

    diagram = _build_detached_condition_diagram(
        a_l=a_l,
        b_l=b_l,
        c_l=c_l,
        d_l=d_l,
        e_l=e_l,
        f_l=f_l,
        condition="direct_labels",
        ang_a=alpha,
        ang_b=beta,
        seed=seed,
        show_values={
            "ang_a": format_sa_angle_label(alpha, 0),
            "ang_e": format_sa_angle_label(beta, 0),
            "ang_f": var,
            "hl_ang": "ang_f",
        },
    )
    reason_primary = "sum of ∠s in △"
    reason_alt = "≡ △s"
    bank = _build_reason_bank(
        [reason_primary, reason_alt],
        ("ext. ∠ of △", "∠s on a str. line", "vert. opp. ∠s"),
        rng,
        min_size=5,
        max_size=5,
    )
    retry_spec = {
        "steps": [
            {
                "row_id": "s1",
                "label": "Triangle Angle-Sum Equation & Reason",
                "equation": f"{var} + {alpha}° + {beta}° = 180°",
                "require_equation": True,
                "require_reason": True,
                "reason": reason_primary,
            },
            {
                "row_id": "s2",
                "label": "Combine Known Angles",
                "equation": f"{var} + {sum_ab}° = 180°",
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
        {"equation": f"{var} + {alpha}° + {beta}° = 180°", "reasons": [reason_primary]},
        {"equation": f"{var} + {sum_ab}° = 180°", "reasons": [reason_primary]},
        {"equation": f"∠{d_l} = {alpha}°", "reasons": [reason_alt]},
        {"equation": f"∠{b_l} = {beta}°", "reasons": [reason_alt]},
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
                accepted_reasons=[reason_primary, reason_alt],
            )
        ],
        accepted_setups=accepted_setups,
        accepted_paths=accepted_setups,
        accepted_reasons=[reason_primary, reason_alt],
        retry_working_spec=retry_spec,
    )
    prompt = (
        f"Given $\\triangle {tri1} \\equiv \\triangle {tri2}$ with $\\angle {a_l} = {alpha}^\\circ$ "
        f"and $\\angle {e_l} = {beta}^\\circ$, calculate ${var} = \\angle {f_l}$ (include $^\\circ$) "
        "and select the SA CAPS reason."
    )
    steps = [
        f"$\\angle {d_l} = {alpha}^\\circ \\quad (\\equiv \\triangle\\text{{s}})$",
        f"${var} + {alpha}^\\circ + {beta}^\\circ = 180^\\circ \\quad (\\text{{sum of }}\\angle\\text{{s in }}\\triangle)$",
        f"${var} + {sum_ab}^\\circ = 180^\\circ$",
        f"${var} = {x_val}^\\circ$",
    ]
    mc_options, correct_opt = build_mc_options(
        f"{x_val}^\\circ",
        [f"{sum_ab}^\\circ", f"{180 - alpha}^\\circ", f"{180 - beta}^\\circ", f"{x_val + 12}^\\circ", f"{max(10, x_val - 8)}^\\circ"],
        rng,
        wrap_math=True,
    )
    misconceptions = {
        f"{sum_ab}° | {reason_primary}": (
            f"You added ${alpha}^\\circ + {beta}^\\circ = {sum_ab}^\\circ$; now subtract from $180^\\circ$."
        ),
        f"{180 - alpha}° | {reason_primary}": (
            f"Include both $\\angle {d_l} = {alpha}^\\circ$ and $\\angle {e_l} = {beta}^\\circ$ in the triangle sum."
        ),
    }
    socratic = [
        SocraticStepServerOnly(
            step_index=0,
            hint_sa_latex=(
                f"First transfer $\\angle {a_l} = {alpha}^\\circ$ to corresponding angle $\\angle {d_l}$ "
                f"($\\equiv \\triangle\\text{{s}}$), then sum all three interior angles of $\\triangle {tri2}$ to $180^\\circ$."
            ),
            expected_sub_answer_exprs=[f"{var} + {alpha}° + {beta}° = 180° | {reason_primary}"],
        ),
        SocraticStepServerOnly(
            step_index=1,
            hint_sa_latex=(
                f"Subtract ${sum_ab}^\\circ$ from $180^\\circ$ and include the degree symbol ($^\\circ$)."
            ),
            expected_sub_answer_exprs=[f"{x_val}° | {reason_primary}"],
        ),
    ]
    return {
        "prompt": prompt,
        "target_list": [f"{x_val}° | {reason_primary}"],
        "steps": steps,
        "diagram": diagram,
        "sr_spec": sr_spec,
        "retry_spec": retry_spec,
        "accepted_setups": accepted_setups,
        "accepted_reasons": [reason_primary, reason_alt],
        "mc_options": mc_options,
        "correct_opt": correct_opt,
        "misconceptions": misconceptions,
        "socratic": socratic,
    }


# ---------------------------------------------------------------------------
# Concept-Matched, Spoiler-Free Interactive Worked Examples (All 8 Tasks)
# ---------------------------------------------------------------------------


def _build_worked_example(
    task_id: str,
    we_params: dict[str, Any],
    seed: int,
    spec_title: str,
) -> InteractiveWorkedExample:
    """Build a concept-matched, Rule 10 & Guard 4 compliant worked example with diagram_spec and highlight IDs."""
    # --- KP 1 ---
    if task_id == "congruence_condition_mcq":
        sv = we_params["sub_variant"]
        a_l, b_l, c_l = we_params["a_l"], we_params["b_l"], we_params["c_l"]
        d_l, e_l, f_l = we_params["d_l"], we_params["e_l"], we_params["f_l"]
        ang_a, ang_b, ang_c = int(we_params["ang_a"]), int(we_params["ang_b"]), int(we_params["ang_c"])
        s1, s2, s3 = int(we_params["s1"]), int(we_params["s2"]), int(we_params["s3"])
        w_var = we_params["we_var"]

        if sv == "sss":
            diagram = _build_detached_condition_diagram(
                a_l=a_l, b_l=b_l, c_l=c_l, d_l=d_l, e_l=e_l, f_l=f_l,
                condition="sss", ang_a=ang_a, ang_b=ang_b, seed=seed,
                show_values={
                    "seg_ab": f"{s1} cm",
                    "seg_bc": f"{s2} cm",
                    "seg_ac": f"{s3} cm",
                },
            )
            return build_geometry_worked_example(
                rule_summary_sa_latex=_RULE_SUMMARY,
                example_prompt_sa_latex=(
                    f"Verify why $\\triangle {a_l}{b_l}{c_l}$ and $\\triangle {d_l}{e_l}{f_l}$ satisfy "
                    f"$\\text{{SSS}}$ (sides ${s1}\\text{{ cm}}$, ${s2}\\text{{ cm}}$, ${s3}\\text{{ cm}}$), "
                    f"and calculate the common perimeter ${w_var}$."
                ),
                solution_steps=[
                    r"All three pairs of corresponding sides carry matching tick marks ($\text{SSS}$).",
                    f"${w_var} = {s1} + {s2} + {s3}$",
                ],
                step_labels=[
                    "Check all three pairs of equal marked sides (SSS)",
                    "Add the three side lengths to find the perimeter",
                ],
                step_highlight_ids=[["seg_ab", "seg_de", "seg_bc", "seg_ef"], ["seg_ab", "seg_bc", "seg_ac"]],
                faded_step_prompt_latex=f"${w_var} = \\square$",
                faded_step_canonical_answer=str(s1 + s2 + s3),
                notebook_title=spec_title,
                diagram_spec=diagram,
            )

        if sv == "sas":
            diagram = _build_detached_condition_diagram(
                a_l=a_l, b_l=b_l, c_l=c_l, d_l=d_l, e_l=e_l, f_l=f_l,
                condition="sas", ang_a=ang_a, ang_b=ang_b, seed=seed,
            )
            return build_geometry_worked_example(
                rule_summary_sa_latex=_RULE_SUMMARY,
                example_prompt_sa_latex=(
                    f"Verify why $\\triangle {a_l}{b_l}{c_l}$ and $\\triangle {d_l}{e_l}{f_l}$ satisfy "
                    f"$\\text{{SAS}}$ with included angle $\\angle {a_l} = {ang_a}^\\circ$, and find the sum ${w_var}$ "
                    f"of the remaining two angles in $\\triangle {a_l}{b_l}{c_l}$."
                ),
                solution_steps=[
                    f"Equal angle $\\angle {a_l}$ sits strictly between the two equal marked sides ($\\text{{SAS}}$).",
                    f"${w_var} = 180 - {ang_a}$",
                ],
                step_labels=[
                    "Confirm the equal angle is included between the two equal sides",
                    "Subtract the included angle from 180°",
                ],
                step_highlight_ids=[["seg_ab", "seg_ac", "ang_a", "ang_d"], ["ang_a", a_l]],
                faded_step_prompt_latex=f"${w_var} = \\square^\\circ$",
                faded_step_canonical_answer=str(180 - ang_a),
                notebook_title=spec_title,
                diagram_spec=diagram,
            )

        if sv == "aas":
            diagram = _build_detached_condition_diagram(
                a_l=a_l, b_l=b_l, c_l=c_l, d_l=d_l, e_l=e_l, f_l=f_l,
                condition="aas", ang_a=ang_a, ang_b=ang_b, seed=seed,
            )
            return build_geometry_worked_example(
                rule_summary_sa_latex=_RULE_SUMMARY,
                example_prompt_sa_latex=(
                    f"Verify why $\\triangle {a_l}{b_l}{c_l}$ and $\\triangle {d_l}{e_l}{f_l}$ satisfy "
                    f"$\\text{{AAS}}$ with $\\angle {a_l} = {ang_a}^\\circ$ and $\\angle {b_l} = {ang_b}^\\circ$, "
                    f"and calculate the third angle ${w_var} = \\angle {c_l}$."
                ),
                solution_steps=[
                    r"Two pairs of angles and one matching side are marked equal ($\text{AAS}$).",
                    f"${w_var} = 180 - {ang_a + ang_b}$",
                ],
                step_labels=[
                    "Confirm two pairs of equal angles and one matching side (AAS)",
                    "Subtract the sum of the two known angles from 180°",
                ],
                step_highlight_ids=[["ang_a", "ang_d", "ang_b", "ang_e", "seg_bc", "seg_ef"], [c_l]],
                faded_step_prompt_latex=f"${w_var} = \\square^\\circ$",
                faded_step_canonical_answer=str(ang_c),
                notebook_title=spec_title,
                diagram_spec=diagram,
            )

        if sv in ("rhs", "right_legs_sas"):
            diagram = _build_detached_condition_diagram(
                a_l=a_l, b_l=b_l, c_l=c_l, d_l=d_l, e_l=e_l, f_l=f_l,
                condition=sv, ang_a=ang_a, ang_b=90, seed=seed,
                show_values={"ang_a": format_sa_angle_label(ang_a, 0)},
            )
            if sv == "rhs":
                cond_note = (
                    f"$90^\\circ$ at ${b_l}, {e_l}$, equal hypotenuses "
                    f"${a_l}{c_l} = {d_l}{f_l}$, and one equal leg ($\\text{{RHS}}$)."
                )
                ex_prompt = (
                    f"Verify why right-angled $\\triangle {a_l}{b_l}{c_l}$ and $\\triangle {d_l}{e_l}{f_l}$ "
                    f"satisfy $\\text{{RHS}}$, and find the other acute angle ${w_var} = \\angle {c_l}$ "
                    f"when $\\angle {a_l} = {ang_a}^\\circ$."
                )
                lbl1 = "Confirm 90°, equal hypotenuses, and one equal leg (RHS)"
                hl1 = ["ang_right_1", "ang_right_2", "seg_ac", "seg_df"]
            else:
                cond_note = (
                    "Two equal legs meet at $90^\\circ$; hypotenuses are unmarked ($\\text{SAS}$, not $\\text{RHS}$)."
                )
                ex_prompt = (
                    f"Verify why these right-angled triangles satisfy $\\text{{SAS}}$ (not $\\text{{RHS}}$), "
                    f"and find acute angle ${w_var} = \\angle {c_l}$ when $\\angle {a_l} = {ang_a}^\\circ$."
                )
                lbl1 = "Spot the 2-legs right-angle trap: included 90° gives SAS"
                hl1 = ["ang_right_1", "ang_right_2", "seg_ab", "seg_bc"]
            return build_geometry_worked_example(
                rule_summary_sa_latex=_RULE_SUMMARY,
                example_prompt_sa_latex=ex_prompt,
                solution_steps=[
                    cond_note,
                    f"${w_var} = 90 - {ang_a}$",
                ],
                step_labels=[lbl1, "Subtract the given acute angle from 90°"],
                step_highlight_ids=[hl1, ["ang_a", c_l]],
                faded_step_prompt_latex=f"${w_var} = \\square^\\circ$",
                faded_step_canonical_answer=str(90 - ang_a),
                notebook_title=spec_title,
                diagram_spec=diagram,
            )

        if sv == "invalid_aaa":
            b1, b2 = int(we_params["base1"]), int(we_params["base2"])
            diagram = _build_detached_condition_diagram(
                a_l=a_l, b_l=b_l, c_l=c_l, d_l=d_l, e_l=e_l, f_l=f_l,
                condition="invalid_aaa", ang_a=ang_a, ang_b=ang_b, seed=seed,
                show_values={"seg_ab": f"{b1} cm", "seg_de": f"{b2} cm"},
            )
            return build_geometry_worked_example(
                rule_summary_sa_latex=_RULE_SUMMARY,
                example_prompt_sa_latex=(
                    f"Triangles $\\triangle {a_l}{b_l}{c_l}$ and $\\triangle {d_l}{e_l}{f_l}$ have three equal "
                    f"angles ($\\text{{AAA}}$) but bases ${b1}\\text{{ cm}}$ and ${b2}\\text{{ cm}}$. "
                    f"Find the base difference ${w_var}$ showing why $\\text{{AAA}}$ does not prove congruence."
                ),
                solution_steps=[
                    r"Equal angles ($\text{AAA}$) ensure the same shape, not equal side lengths.",
                    f"${w_var} = {b2} - {b1}$",
                ],
                step_labels=[
                    "Explain why AAA guarantees similarity, not congruence",
                    "Calculate the difference between the two corresponding bases",
                ],
                step_highlight_ids=[["ang_a", "ang_d", "ang_b", "ang_e"], ["seg_ab", "seg_de"]],
                faded_step_prompt_latex=f"${w_var} = \\square$",
                faded_step_canonical_answer=str(b2 - b1),
                notebook_title=spec_title,
                diagram_spec=diagram,
            )

        # invalid_ass
        diagram = _build_detached_condition_diagram(
            a_l=a_l, b_l=b_l, c_l=c_l, d_l=d_l, e_l=e_l, f_l=f_l,
            condition="invalid_ass", ang_a=ang_a, ang_b=ang_b, seed=seed,
        )
        return build_geometry_worked_example(
            rule_summary_sa_latex=_RULE_SUMMARY,
            example_prompt_sa_latex=(
                f"Test whether $\\triangle {a_l}{b_l}{c_l}$ and $\\triangle {d_l}{e_l}{f_l}$ satisfy "
                f"$\\text{{SAS}}$ when non-included angle $\\angle {a_l} = {ang_a}^\\circ$, "
                f"and find the sum ${w_var}$ of the other two angles in $\\triangle {a_l}{b_l}{c_l}$."
            ),
            solution_steps=[
                f"Angle $\\angle {a_l}$ is not between the two marked sides ($\\text{{ASS}}$ is not a valid test).",
                f"${w_var} = 180 - {ang_a}$",
            ],
            step_labels=[
                "Identify that the marked angle is non-included (ASS fails)",
                "Find the sum of the remaining two angles in the triangle",
            ],
            step_highlight_ids=[["seg_ab", "seg_bc", "ang_a", "ang_d"], ["ang_a", a_l]],
            faded_step_prompt_latex=f"${w_var} = \\square^\\circ$",
            faded_step_canonical_answer=str(180 - ang_a),
            notebook_title=spec_title,
            diagram_spec=diagram,
        )

    # --- KP 2A: Vertex Order MCQ ---
    if task_id == "congruence_vertex_order_mcq":
        sv = we_params["sub_variant"]
        a_l, b_l, c_l = we_params["a_l"], we_params["b_l"], we_params["c_l"]
        d_l, e_l, f_l = we_params["d_l"], we_params["e_l"], we_params["f_l"]
        ang_a, ang_b, ang_c = int(we_params["ang_a"]), int(we_params["ang_b"]), int(we_params["ang_c"])
        w_var = we_params["we_var"]
        diagram = _build_detached_condition_diagram(
            a_l=a_l, b_l=b_l, c_l=c_l, d_l=d_l, e_l=e_l, f_l=f_l,
            condition=sv, ang_a=ang_a, ang_b=ang_b, seed=seed,
        )
        return build_geometry_worked_example(
            rule_summary_sa_latex=_RULE_SUMMARY,
            example_prompt_sa_latex=(
                f"Match the markings on congruent triangles $\\triangle {a_l}{b_l}{c_l}$ and $\\triangle {d_l}{e_l}{f_l}$ "
                f"to confirm vertex order (${a_l} \\leftrightarrow {d_l}$, ${b_l} \\leftrightarrow {e_l}$, ${c_l} \\leftrightarrow {f_l}$), "
                f"and if $\\angle {a_l} = {ang_a}^\\circ$ and $\\angle {b_l} = {ang_b}^\\circ$, find corresponding angle ${w_var} = \\angle {f_l}$."
            ),
            solution_steps=[
                f"Matching marks give $\\triangle {a_l}{b_l}{c_l} \\equiv \\triangle {d_l}{e_l}{f_l}$, so $\\angle {f_l} = \\angle {c_l}$.",
                f"${w_var} = 180 - {ang_a + ang_b}$",
            ],
            step_labels=[
                "Trace corresponding vertices from markings (never alphabetically)",
                "Use sum of angles in a triangle to find the third matching angle",
            ],
            step_highlight_ids=[[a_l, d_l, b_l, e_l], [c_l, f_l]],
            faded_step_prompt_latex=f"${w_var} = \\square^\\circ$",
            faded_step_canonical_answer=str(ang_c),
            notebook_title=spec_title,
            diagram_spec=diagram,
        )

    # --- KP 2B: Direct Side Equality ---
    if task_id == "congruence_direct_side_sr":
        a_l, b_l, c_l = we_params["a_l"], we_params["b_l"], we_params["c_l"]
        d_l, e_l, f_l = we_params["d_l"], we_params["e_l"], we_params["f_l"]
        tri1, tri2 = f"{a_l}{b_l}{c_l}", f"{d_l}{e_l}{f_l}"
        var = we_params["unknown_var"]
        x_val = int(we_params["x_val"])
        we_off = 3
        given_tot = x_val + we_off
        l_other = int(we_params["distractor_val"])
        if l_other == given_tot:
            l_other += 2
        ask_slot = int(we_params["ask_slot"])
        src_side = f"{a_l}{b_l}" if ask_slot == 0 else f"{b_l}{c_l}"
        dst_side = f"{d_l}{e_l}" if ask_slot == 0 else f"{e_l}{f_l}"
        src_key = "seg_ab" if ask_slot == 0 else "seg_bc"
        dst_key = "seg_de" if ask_slot == 0 else "seg_ef"
        l_ab_d = given_tot if ask_slot == 0 else l_other
        l_bc_d = l_other if ask_slot == 0 else given_tot

        diagram = _build_detached_condition_diagram(
            a_l=a_l, b_l=b_l, c_l=c_l, d_l=d_l, e_l=e_l, f_l=f_l,
            condition="direct_labels", ang_a=int(we_params["ang_a"]), ang_b=int(we_params["ang_b"]),
            seed=seed,
            show_values={
                "seg_ab": format_sa_length_label(l_ab_d, decimal_places=0),
                "seg_bc": format_sa_length_label(l_bc_d, decimal_places=0),
                dst_key: f"{var} + {we_off} cm",
            },
        )
        return build_geometry_worked_example(
            rule_summary_sa_latex=_RULE_SUMMARY,
            example_prompt_sa_latex=(
                f"Given $\\triangle {tri1} \\equiv \\triangle {tri2}$ with ${a_l}{b_l} = {l_ab_d}\\text{{ cm}}$, "
                f"${b_l}{c_l} = {l_bc_d}\\text{{ cm}}$, and ${dst_side} = ({var} + {we_off})\\text{{ cm}}$, find ${var}$."
            ),
            solution_steps=[
                f"${var} + {we_off} = {given_tot} \\quad (\\equiv \\triangle\\text{{s}})$",
                f"${var} = {given_tot} - {we_off}$",
            ],
            step_labels=[
                f"Match corresponding sides {dst_side} and {src_side} using congruent triangles",
                f"Subtract {we_off} from {given_tot} to solve for {var}",
            ],
            step_highlight_ids=[[src_key, dst_key], [dst_key]],
            faded_step_prompt_latex=f"${var} = \\square$",
            faded_step_canonical_answer=str(x_val),
            notebook_title=spec_title,
            diagram_spec=diagram,
        )

    # --- KP 2C: Direct Angle Equality ---
    if task_id == "congruence_direct_angle_sr":
        a_l, b_l, c_l = we_params["a_l"], we_params["b_l"], we_params["c_l"]
        d_l, e_l, f_l = we_params["d_l"], we_params["e_l"], we_params["f_l"]
        tri1, tri2 = f"{a_l}{b_l}{c_l}", f"{d_l}{e_l}{f_l}"
        var = we_params["unknown_var"]
        ang_a, ang_b = int(we_params["ang_a"]), int(we_params["ang_b"])
        x_val = int(we_params["x_val"])
        we_off = 4
        given_tot = x_val + we_off
        ask_slot = int(we_params["ask_slot"])
        src_v = a_l if ask_slot == 0 else b_l
        dst_v = d_l if ask_slot == 0 else e_l
        src_key = "ang_a" if ask_slot == 0 else "ang_b"
        dst_key = "ang_d" if ask_slot == 0 else "ang_e"
        disp_a = given_tot if ask_slot == 0 else ang_a
        disp_b = ang_b if ask_slot == 0 else given_tot

        diagram = _build_detached_condition_diagram(
            a_l=a_l, b_l=b_l, c_l=c_l, d_l=d_l, e_l=e_l, f_l=f_l,
            condition="direct_labels", ang_a=ang_a, ang_b=ang_b, seed=seed,
            show_values={
                "ang_a": format_sa_angle_label(disp_a, 0),
                "ang_b": format_sa_angle_label(disp_b, 0),
                dst_key: f"{var} + {we_off}°",
                "hl_ang": dst_key,
            },
        )
        return build_geometry_worked_example(
            rule_summary_sa_latex=_RULE_SUMMARY,
            example_prompt_sa_latex=(
                f"Given $\\triangle {tri1} \\equiv \\triangle {tri2}$ with $\\angle {a_l} = {disp_a}^\\circ$, "
                f"$\\angle {b_l} = {disp_b}^\\circ$, and $\\angle {dst_v} = {var} + {we_off}^\\circ$, find ${var}$."
            ),
            solution_steps=[
                f"${var} + {we_off}^\\circ = {given_tot}^\\circ \\quad (\\equiv \\triangle\\text{{s}})$",
                f"${var} = {given_tot} - {we_off}$",
            ],
            step_labels=[
                f"Match corresponding angles at {dst_v} and {src_v} using congruent triangles",
                f"Subtract {we_off}° from {given_tot}° to find {var}",
            ],
            step_highlight_ids=[[src_key, dst_key], [dst_key]],
            faded_step_prompt_latex=f"${var} = \\square^\\circ$",
            faded_step_canonical_answer=str(x_val),
            notebook_title=spec_title,
            diagram_spec=diagram,
        )

    # --- KP 2 & KP 3: Standard & Formal 3-Statement Proofs ---
    if task_id in ("congruence_standard_proof_sr", "congruence_formal_proof_sr"):
        topo = we_params["topology"]
        pm = int(we_params["proof_mode"])
        w_var = we_params["we_var"]
        rng_we = random.Random(seed * 31 + 7)
        proof = _build_formal_proof_payload(
            topo=topo, proof_mode=pm, params=we_params, rng=rng_we, include_deduction=False
        )
        if topo == "detached_rotated":
            cond_key = ("sas", "aas", "sss", "rhs")[pm % 4]
            a_l, b_l, c_l = we_params["a_l"], we_params["b_l"], we_params["c_l"]
            d_l, e_l, f_l = we_params["d_l"], we_params["e_l"], we_params["f_l"]
            hl_intro = [a_l, b_l, c_l, d_l, e_l, f_l]
            if cond_key == "sss":
                ang_c_val = int(we_params["ang_c"])
                off = 4
                diagram = _build_detached_condition_diagram(
                    a_l=a_l, b_l=b_l, c_l=c_l, d_l=d_l, e_l=e_l, f_l=f_l,
                    condition="sss", ang_a=int(we_params["ang_a"]), ang_b=int(we_params["ang_b"]),
                    seed=seed,
                    show_values={
                        "ang_c": format_sa_angle_label(ang_c_val, 0),
                        "ang_f": f"{w_var} + {off}°",
                    },
                )
                hl_steps = [
                    ["seg_ab", "seg_de"],
                    ["seg_bc", "seg_ef"],
                    ["seg_ac", "seg_df"],
                    ["ang_c", "ang_f"],
                ]
                faded_prompt = f"${w_var} = \\square^\\circ$"
                faded_ans = str(ang_c_val - off)
                extra_prompt = (
                    f"Then find ${w_var}$ given $\\angle {c_l} = {ang_c_val}^\\circ$ "
                    f"and $\\angle {f_l} = {w_var} + {off}^\\circ$."
                )
                ded_step1 = f"${w_var} + {off}^\\circ = {ang_c_val}^\\circ \\quad (\\equiv \\triangle\\text{{s}})$"
                ded_step2 = f"${w_var} = {ang_c_val} - {off}$"
            else:
                side_v = int(we_params["we_side"])
                off = 3
                if cond_key in ("sas", "rhs"):
                    seg_src, seg_dst = "seg_bc", "seg_ef"
                    s_name, d_name = f"{b_l}{c_l}", f"{e_l}{f_l}"
                else:
                    seg_src, seg_dst = "seg_ab", "seg_de"
                    s_name, d_name = f"{a_l}{b_l}", f"{d_l}{e_l}"
                diagram = _build_detached_condition_diagram(
                    a_l=a_l, b_l=b_l, c_l=c_l, d_l=d_l, e_l=e_l, f_l=f_l,
                    condition=cond_key, ang_a=int(we_params["ang_a"]), ang_b=int(we_params["ang_b"]),
                    seed=seed,
                    show_values={
                        seg_src: format_sa_length_label(side_v + off, decimal_places=0),
                        seg_dst: f"{w_var} + {off} cm",
                    },
                )
                if cond_key == "sas":
                    hl_steps = [["seg_ab", "seg_de"], ["ang_a", "ang_d"], ["seg_ac", "seg_df"], [seg_src, seg_dst]]
                elif cond_key == "aas":
                    hl_steps = [["ang_a", "ang_d"], ["ang_b", "ang_e"], ["seg_bc", "seg_ef"], [seg_src, seg_dst]]
                else:
                    hl_steps = [["ang_right_1", "ang_right_2"], ["seg_ac", "seg_df"], ["seg_ab", "seg_de"], [seg_src, seg_dst]]
                faded_prompt = f"${w_var} = \\square$"
                faded_ans = str(side_v)
                extra_prompt = (
                    f"Then find ${w_var}$ given ${s_name} = {side_v + off}\\text{{ cm}}$ "
                    f"and ${d_name} = ({w_var} + {off})\\text{{ cm}}$."
                )
                ded_step1 = f"${w_var} + {off} = {side_v + off} \\quad (\\equiv \\triangle\\text{{s}})$"
                ded_step2 = f"${w_var} = {side_v + off} - {off}$"
        elif topo == "shared_side_reflection":
            apex = int(we_params["apex_deg"])
            off = 4
            hl_intro = [we_params["a_l"], we_params["b_l"], we_params["c_l"], we_params["d_l"]]
            diagram = _build_shared_side_diagram(
                a_l=we_params["a_l"], b_l=we_params["b_l"], c_l=we_params["c_l"], d_l=we_params["d_l"],
                mode="sss" if pm == 0 else "sas", seed=seed, apex_deg=apex,
                ang_c_lbl=format_sa_angle_label(apex, 0), ang_d_lbl=f"{w_var} + {off}°", mark_sub_a=(pm == 1),
            )
            hl_steps = [
                ["seg_ac", "seg_ad"],
                ["seg_bc", "seg_bd"] if pm == 0 else ["ang_a1", "ang_a2"],
                ["seg_common"],
                ["ang_c", "ang_d"],
            ]
            faded_prompt = f"${w_var} = \\square^\\circ$"
            faded_ans = str(apex - off)
            extra_prompt = f"Then find ${w_var}$ given $\\angle {we_params['c_l']} = {apex}^\\circ$ and $\\angle {we_params['d_l']} = {w_var} + {off}^\\circ$."
            ded_step1 = f"${w_var} + {off}^\\circ = {apex}^\\circ \\quad (\\equiv \\triangle\\text{{s}})$"
            ded_step2 = f"${w_var} = {apex} - {off}$"
        elif topo == "parallelogram_diagonal":
            c_deg = int(we_params["corner_deg"])
            off = 4
            hl_intro = [we_params["a_l"], we_params["b_l"], we_params["c_l"], we_params["d_l"]]
            diagram = _build_parallelogram_diagonal_diagram(
                a_l=we_params["a_l"], b_l=we_params["b_l"], c_l=we_params["c_l"], d_l=we_params["d_l"],
                mode="sas" if pm == 1 else "aas", seed=seed, corner_deg=c_deg,
                ang_b_lbl=format_sa_angle_label(c_deg, 0), ang_d_lbl=f"{w_var} + {off}°",
            )
            hl_steps = [
                ["seg_ab", "seg_dc"],
                ["seg_da", "seg_cb"] if pm != 1 else ["seg_ab", "seg_dc"],
                ["seg_common"],
                ["ang_b", "ang_d"],
            ]
            faded_prompt = f"${w_var} = \\square^\\circ$"
            faded_ans = str(c_deg - off)
            extra_prompt = f"Then find ${w_var}$ given $\\angle {we_params['b_l']} = {c_deg}^\\circ$ and $\\angle {we_params['d_l']} = {w_var} + {off}^\\circ$."
            ded_step1 = f"${w_var} + {off}^\\circ = {c_deg}^\\circ \\quad (\\equiv \\triangle\\text{{s}})$"
            ded_step2 = f"${w_var} = {c_deg} - {off}$"
        elif topo == "altitude_rhs":
            b_deg = int(we_params["rhs_base_deg"])
            side_v = int(we_params["we_side"])
            off = 3
            hl_intro = [we_params["a_l"], we_params["b_l"], we_params["c_l"], we_params["d_l"]]
            diagram = _build_altitude_rhs_diagram(
                a_l=we_params["a_l"], b_l=we_params["b_l"], c_l=we_params["c_l"], d_l=we_params["d_l"],
                seed=seed, rhs_base_deg=b_deg,
                seg_bd_lbl=format_sa_length_label(side_v + off, decimal_places=0), seg_dc_lbl=f"{w_var} + {off} cm",
            )
            hl_steps = [["ang_right"], ["seg_hyp_1", "seg_hyp_2"], ["seg_common"], ["seg_base_1", "seg_base_2"]]
            faded_prompt = f"${w_var} = \\square$"
            faded_ans = str(side_v)
            extra_prompt = f"Then find ${w_var}$ given ${we_params['b_l']}{we_params['d_l']} = {side_v + off}\\text{{ cm}}$ and ${we_params['d_l']}{we_params['c_l']} = ({w_var} + {off})\\text{{ cm}}$."
            ded_step1 = f"${w_var} + {off} = {side_v + off} \\quad (\\equiv \\triangle\\text{{s}})$"
            ded_step2 = f"${w_var} = {side_v + off} - {off}$"
        else:  # bowtie_hourglass
            ang_a = int(we_params["bow_a_deg"])
            off = 4
            hl_intro = [we_params["ba"], we_params["bb"], we_params["bo"], we_params["bc"], we_params["bd"]]
            diagram = _build_bowtie_diagram(
                a_l=we_params["ba"], b_l=we_params["bb"], o_l=we_params["bo"],
                c_l=we_params["bc"], d_l=we_params["bd"],
                mode="aas" if pm == 0 else "sas", seed=seed,
                ang_o=int(we_params["bow_o_deg"]), ang_a=ang_a,
                ang_a_lbl=format_sa_angle_label(ang_a, 0), ang_c_lbl=f"{w_var} + {off}°",
            )
            hl_steps = [
                [we_params["bo"], "seg_oa", "seg_oc"],
                ["seg_ab", "seg_dc"] if pm == 0 else ["seg_ob", "seg_od"],
                ["seg_oa", "seg_oc"],
                ["ang_a", "ang_c"],
            ]
            faded_prompt = f"${w_var} = \\square^\\circ$"
            faded_ans = str(ang_a - off)
            extra_prompt = f"Then find ${w_var}$ given $\\angle {we_params['ba']} = {ang_a}^\\circ$ and $\\angle {we_params['bc']} = {w_var} + {off}^\\circ$."
            ded_step1 = f"${w_var} + {off}^\\circ = {ang_a}^\\circ \\quad (\\equiv \\triangle\\text{{s}})$"
            ded_step2 = f"${w_var} = {ang_a} - {off}$"

        return build_geometry_worked_example(
            rule_summary_sa_latex=_RULE_SUMMARY,
            example_prompt_sa_latex=(
                f"Model a formal SA CAPS congruence proof for $\\triangle {proof['tri1']}$ and $\\triangle {proof['tri2']}$ "
                f"given {proof['given_desc']}. {extra_prompt}"
            ),
            solution_steps=[
                proof["steps"][0],
                proof["steps"][1],
                proof["steps"][2],
                proof["steps"][3],
                proof["steps"][4],
                ded_step1,
                ded_step2,
            ],
            step_labels=[
                "Name the two triangles you are comparing before listing equal parts.",
                "State first equal pair with same-line SA CAPS reason",
                "State second equal pair with same-line SA CAPS reason",
                "State third equal pair with same-line SA CAPS reason",
                f"Conclude congruence in matching vertex order ({proof['cond']})",
                "Equate corresponding parts from the proven congruence",
                f"Subtract to isolate {w_var}",
            ],
            step_highlight_ids=[hl_intro, hl_steps[0], hl_steps[1], hl_steps[2], hl_steps[2], hl_steps[3], hl_steps[3]],
            faded_step_prompt_latex=faded_prompt,
            faded_step_canonical_answer=faded_ans,
            notebook_title=spec_title,
            diagram_spec=diagram,
        )

    # --- KP 4A: Two-Part Prove & Hence Deduce ---
    if task_id == "congruence_prove_and_deduce_sr":
        topo = we_params["topology"]
        pm = int(we_params["proof_mode"])
        var = we_params["unknown_var"]
        x_val = int(we_params["x_val"])
        is_ang = we_params["deduce_kind"] == "angle"
        off = 4 if is_ang else 3
        given_tot = x_val if is_ang else (x_val + off)
        faded_num = (x_val - off) if is_ang else x_val
        rng_we = random.Random(seed * 37 + 11)
        proof = _build_formal_proof_payload(
            topo=topo, proof_mode=pm, params=we_params, rng=rng_we, include_deduction=True
        )
        if topo == "shared_side_reflection":
            hl_intro = [we_params["a_l"], we_params["b_l"], we_params["c_l"], we_params["d_l"]]
            if is_ang:
                diagram = _build_shared_side_diagram(
                    a_l=we_params["a_l"], b_l=we_params["b_l"], c_l=we_params["c_l"], d_l=we_params["d_l"],
                    mode="sss", seed=seed, apex_deg=given_tot,
                    ang_c_lbl=format_sa_angle_label(given_tot, 0), ang_d_lbl=f"{var} + {off}°",
                )
                extra_g = f"$\\angle {we_params['c_l']} = {given_tot}^\\circ$, and $\\angle {we_params['d_l']} = {var} + {off}^\\circ$"
                hl_end = ["ang_c", "ang_d"]
            else:
                diagram = _build_shared_side_diagram(
                    a_l=we_params["a_l"], b_l=we_params["b_l"], c_l=we_params["c_l"], d_l=we_params["d_l"],
                    mode="sas", seed=seed, apex_deg=int(we_params["apex_deg"]),
                    seg_bc_lbl=format_sa_length_label(given_tot, decimal_places=0), seg_bd_lbl=f"{var} + {off} cm", mark_sub_a=True,
                )
                extra_g = f"${we_params['b_l']}{we_params['c_l']} = {given_tot}\\text{{ cm}}$, and ${we_params['b_l']}{we_params['d_l']} = ({var} + {off})\\text{{ cm}}$"
                hl_end = ["seg_bc", "seg_bd"]
            hl_proof = [["seg_ac", "seg_ad"], ["seg_common"]]
        elif topo == "altitude_rhs":
            hl_intro = [we_params["a_l"], we_params["b_l"], we_params["c_l"], we_params["d_l"]]
            diagram = _build_altitude_rhs_diagram(
                a_l=we_params["a_l"], b_l=we_params["b_l"], c_l=we_params["c_l"], d_l=we_params["d_l"],
                seed=seed, rhs_base_deg=int(we_params["rhs_base_deg"]),
                seg_bd_lbl=format_sa_length_label(given_tot, decimal_places=0), seg_dc_lbl=f"{var} + {off} cm",
            )
            extra_g = f"${we_params['b_l']}{we_params['d_l']} = {given_tot}\\text{{ cm}}$, and ${we_params['d_l']}{we_params['c_l']} = ({var} + {off})\\text{{ cm}}$"
            hl_proof = [["ang_right", "seg_hyp_1", "seg_hyp_2"], ["seg_common"]]
            hl_end = ["seg_base_1", "seg_base_2"]
        else:  # bowtie_hourglass
            hl_intro = [we_params["ba"], we_params["bb"], we_params["bo"], we_params["bc"], we_params["bd"]]
            if is_ang:
                diagram = _build_bowtie_diagram(
                    a_l=we_params["ba"], b_l=we_params["bb"], o_l=we_params["bo"],
                    c_l=we_params["bc"], d_l=we_params["bd"],
                    mode="sas", seed=seed, ang_o=int(we_params["bow_o_deg"]), ang_a=given_tot,
                    ang_a_lbl=format_sa_angle_label(given_tot, 0), ang_c_lbl=f"{var} + {off}°",
                )
                extra_g = f"$\\angle {we_params['ba']} = {given_tot}^\\circ$, and $\\angle {we_params['bc']} = {var} + {off}^\\circ$"
                hl_end = ["ang_a", "ang_c"]
            else:
                diagram = _build_bowtie_diagram(
                    a_l=we_params["ba"], b_l=we_params["bb"], o_l=we_params["bo"],
                    c_l=we_params["bc"], d_l=we_params["bd"],
                    mode="aas", seed=seed, ang_o=int(we_params["bow_o_deg"]), ang_a=int(we_params["bow_a_deg"]),
                    seg_ob_lbl=format_sa_length_label(given_tot, decimal_places=0), seg_od_lbl=f"{var} + {off} cm",
                )
                extra_g = f"${we_params['bo']}{we_params['bb']} = {given_tot}\\text{{ cm}}$, and ${we_params['bo']}{we_params['bd']} = ({var} + {off})\\text{{ cm}}$"
                hl_end = ["seg_ob", "seg_od"]
            hl_proof = [["seg_oa", "seg_oc", we_params["bo"]], ["seg_ab", "seg_dc"]]

        ded_eq1 = (
            f"${var} + {off}^\\circ = {given_tot}^\\circ \\quad (\\equiv \\triangle\\text{{s}})$"
            if is_ang
            else f"${var} + {off} = {given_tot} \\quad (\\equiv \\triangle\\text{{s}})$"
        )
        ded_eq2 = f"${var} = {given_tot} - {off}$"

        return build_geometry_worked_example(
            rule_summary_sa_latex=_RULE_SUMMARY,
            example_prompt_sa_latex=(
                f"Prove $\\triangle {proof['tri1']} \\equiv \\triangle {proof['tri2']}$ given {proof['given_desc']}, "
                f"{extra_g}, and hence deduce ${var}$."
            ),
            solution_steps=[
                proof["steps"][0],
                proof["steps"][1],
                proof["steps"][2],
                proof["steps"][3],
                proof["steps"][4],
                ded_eq1,
                ded_eq2,
            ],
            step_labels=[
                "Name the two triangles you are comparing before listing equal parts.",
                "Part 1 — First congruence fact with reason",
                "Part 1 — Second congruence fact with reason",
                "Part 1 — Third congruence fact with reason",
                f"Part 1 — Conclude congruence ({proof['cond']})",
                "Part 2 — Transfer corresponding part using congruent triangles",
                f"Part 2 — Subtract {off} to find {var}",
            ],
            step_highlight_ids=[hl_intro, hl_proof[0], hl_proof[1], hl_proof[0], hl_proof[1], hl_end, hl_end],
            faded_step_prompt_latex=f"${var} = \\square^\\circ$" if is_ang else f"${var} = \\square$",
            faded_step_canonical_answer=str(faded_num),
            notebook_title=spec_title,
            diagram_spec=diagram,
        )

    # --- KP 4B: Algebraic Deduction ---
    if task_id == "congruence_algebraic_deduction_sr":
        sv = we_params["sub_variant"]
        a_l, b_l, c_l, d_l = we_params["a_l"], we_params["b_l"], we_params["c_l"], we_params["d_l"]
        tri1, tri2 = f"{a_l}{b_l}{c_l}", f"{a_l}{b_l}{d_l}"
        m, c_val = int(we_params["m"]), int(we_params["c"])
        x_val = int(we_params["x_val"])
        target_rhs = int(we_params["target_rhs"])
        rhs_s2 = int(we_params["rhs_step2"])
        var = we_params["unknown_var"]

        if sv == "side_eq":
            expr_plain = f"{m}{var} {_fmt_const_num(c_val)} cm"
            expr_tex = f"{m}{var} {_fmt_const_num(c_val)}"
            diagram = _build_shared_side_diagram(
                a_l=a_l, b_l=b_l, c_l=c_l, d_l=d_l, mode="sss", seed=seed, apex_deg=60,
                seg_bc_lbl=expr_plain, seg_bd_lbl=format_sa_length_label(target_rhs, decimal_places=0),
            )
            return build_geometry_worked_example(
                rule_summary_sa_latex=_RULE_SUMMARY,
                example_prompt_sa_latex=(
                    f"In congruent triangles $\\triangle {tri1} \\equiv \\triangle {tri2}$, "
                    f"${b_l}{c_l} = ({expr_tex})\\text{{ cm}}$ and ${b_l}{d_l} = {target_rhs}\\text{{ cm}}$. Solve for ${var}$."
                ),
                solution_steps=[
                    f"${expr_tex} = {target_rhs} \\quad (\\equiv \\triangle\\text{{s}})$",
                    f"${m}{var} = {rhs_s2}$",
                ],
                step_labels=[
                    "Set corresponding sides of congruent triangles equal",
                    "Move the constant term to isolate the variable term",
                ],
                step_highlight_ids=[["seg_bc", "seg_bd"], ["seg_bc"]],
                faded_step_prompt_latex=f"${var} = \\square$",
                faded_step_canonical_answer=str(x_val),
                notebook_title=spec_title,
                diagram_spec=diagram,
            )

        expr_plain = f"{m}{var} {_fmt_const_deg_plain(c_val)}"
        expr_tex = f"{m}{var} {_fmt_const_deg_latex(c_val)}"
        diagram = _build_shared_side_diagram(
            a_l=a_l, b_l=b_l, c_l=c_l, d_l=d_l, mode="sss", seed=seed, apex_deg=target_rhs,
            ang_c_lbl=format_sa_angle_label(target_rhs, 0), ang_d_lbl=expr_plain,
        )
        return build_geometry_worked_example(
            rule_summary_sa_latex=_RULE_SUMMARY,
            example_prompt_sa_latex=(
                f"In congruent triangles $\\triangle {tri1} \\equiv \\triangle {tri2}$, "
                f"$\\angle {c_l} = {target_rhs}^\\circ$ and $\\angle {d_l} = {expr_tex}$. Solve for ${var}$."
            ),
            solution_steps=[
                f"${expr_tex} = {target_rhs}^\\circ \\quad (\\equiv \\triangle\\text{{s}})$",
                f"${m}{var} = {rhs_s2}$",
            ],
            step_labels=[
                "Set corresponding angles of congruent triangles equal",
                "Isolate the variable term on the LHS",
            ],
            step_highlight_ids=[["ang_c", "ang_d"], ["ang_d"]],
            faded_step_prompt_latex=f"${var} = \\square^\\circ$",
            faded_step_canonical_answer=str(x_val),
            notebook_title=spec_title,
            diagram_spec=diagram,
        )

    # --- KP 4C: Angle-Sum Deduction ---
    a_l, b_l, c_l = we_params["a_l"], we_params["b_l"], we_params["c_l"]
    d_l, e_l, f_l = we_params["d_l"], we_params["e_l"], we_params["f_l"]
    tri1, tri2 = f"{a_l}{b_l}{c_l}", f"{d_l}{e_l}{f_l}"
    alpha, beta = int(we_params["alpha"]), int(we_params["beta"])
    sum_ab, x_val = int(we_params["sum_ab"]), int(we_params["x_val"])
    var = we_params["unknown_var"]
    diagram = _build_detached_condition_diagram(
        a_l=a_l, b_l=b_l, c_l=c_l, d_l=d_l, e_l=e_l, f_l=f_l,
        condition="direct_labels", ang_a=alpha, ang_b=beta, seed=seed,
        show_values={
            "ang_a": format_sa_angle_label(alpha, 0),
            "ang_e": format_sa_angle_label(beta, 0),
            "ang_f": var,
            "hl_ang": "ang_f",
        },
    )
    return build_geometry_worked_example(
        rule_summary_sa_latex=_RULE_SUMMARY,
        example_prompt_sa_latex=(
            f"In congruent triangles $\\triangle {tri1} \\equiv \\triangle {tri2}$, "
            f"$\\angle {a_l} = {alpha}^\\circ$ and $\\angle {e_l} = {beta}^\\circ$. Find ${var} = \\angle {f_l}$."
        ),
        solution_steps=[
            f"$\\angle {d_l} = {alpha}^\\circ \\quad (\\equiv \\triangle\\text{{s}})$",
            f"${var} + {alpha}^\\circ + {beta}^\\circ = 180^\\circ \\quad (\\text{{sum of }}\\angle\\text{{s in }}\\triangle)$",
            f"${var} = 180 - {sum_ab}$",
        ],
        step_labels=[
            "Transfer corresponding angle from the first congruent triangle",
            "Sum the three interior angles of the second triangle to 180°",
            "Subtract the sum of the two known angles from 180°",
        ],
        step_highlight_ids=[["ang_a", d_l], ["ang_e", "ang_f", d_l], ["ang_f"]],
        faded_step_prompt_latex=f"${var} = \\square^\\circ$",
        faded_step_canonical_answer=str(x_val),
        notebook_title=spec_title,
        diagram_spec=diagram,
    )


def _example_answer_key(task_id: str, params: dict[str, Any]) -> str:
    """Return a canonical key representing the worked example's numeric faded answer."""
    if task_id == "congruence_condition_mcq":
        sv = params["sub_variant"]
        if sv == "sss":
            return str(int(params["s1"]) + int(params["s2"]) + int(params["s3"]))
        if sv in ("sas", "invalid_ass"):
            return str(180 - int(params["ang_a"]))
        if sv == "aas":
            return str(int(params["ang_c"]))
        if sv in ("rhs", "right_legs_sas"):
            return str(90 - int(params["ang_a"]))
        return str(int(params["base2"]) - int(params["base1"]))
    if task_id == "congruence_vertex_order_mcq":
        return str(int(params["ang_c"]))
    if task_id in ("congruence_standard_proof_sr", "congruence_formal_proof_sr"):
        topo = params["topology"]
        if topo == "detached_rotated":
            if int(params["proof_mode"]) % 4 == 2:
                return str(int(params["ang_c"]) - 4)
            return str(int(params["we_side"]))
        if topo == "shared_side_reflection":
            return str(int(params["apex_deg"]) - 4)
        if topo == "parallelogram_diagonal":
            return str(int(params["corner_deg"]) - 4)
        if topo == "altitude_rhs":
            return str(int(params["we_side"]))
        return str(int(params["bow_a_deg"]) - 4)
    return str(params.get("x_val", ""))


@register_node_generator(NODE_ID)
class CongruentTrianglesGenerator(QuestionGenerator):
    """Atomic micro-generator for gr9_ssg_003: Congruent Triangles: Conditions, Proofs and Deductions."""

    def generate(
        self,
        node: NodeRecord,
        cognitive_level: int = 2,
        seed: int | None = None,
        is_placement_mc: bool = False,
    ) -> GeneratedProblemBundle:
        _ = is_placement_mc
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

        # Select concept-matched worked_example parameters strictly distinct from active problem
        active_key = _example_answer_key(task_id, params)
        we_params = params
        for retry in range(1, 30):
            cand_rng = make_rng(NODE_ID, cognitive_level, eff_seed, salt=709 + retry * 17)
            cand = _sample_task_params(
                task_id,
                cand_rng,
                seed=eff_seed + 13 + retry,
                sub_variant=sub_variant,
                occ=occ + 5 + retry,
            )
            cand_key = _example_answer_key(task_id, cand)
            if cand != params and cand_key != active_key:
                we_params = cand
                break

        reason_suffix = (
            rendered["target_list"][0].split("|", 1)[1].strip()
            if rendered["sr_spec"] is not None
            and rendered["sr_spec"].mode != "two_part_proof"
            and "|" in rendered["target_list"][0]
            else None
        )
        misconceptions = (
            sanitize_geometry_misconceptions(
                rendered["misconceptions"],
                canonical_expr_strings=rendered["target_list"],
                socratic_steps=rendered["socratic"],
                fallback_base=int(params.get("x_val", 50)),
                reason_suffix=reason_suffix,
            )
            if rendered["misconceptions"]
            else {}
        )

        worked_example = _build_worked_example(
            task_id,
            we_params,
            seed=eff_seed + 503,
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
