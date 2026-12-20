"""Standalone micro-generator for gr9_ssg_004: Similar Triangles: Conditions, Order and Proportional Ratios."""

from __future__ import annotations

import json
import random
from collections.abc import Sequence
from decimal import ROUND_HALF_UP, Decimal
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
from app.generators.spec_engine import load_node_spec, round_half_up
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
    compute_angle_degrees,
    format_sa_angle_label,
    format_sa_diagram_number,
    format_sa_length_label,
    make_angle,
    make_point,
    make_polygon,
    make_segment,
    rotate_point,
    solve_triangle_aas,
    solve_triangle_sss,
    transform_diagram_spec,
    vec_add,
    vec_sub,
    verify_vertex_correspondence,
)
from generators.grade9._geometry_layout import build_validated_diagram
from generators.grade9._geometry_preview import _outward_seg_offset, _pick_safe_variable

NODE_ID = "gr9_ssg_004"

_PROOF_HEADER_EXPLANATION = (
    "Name the two triangles you are comparing before listing equal angles or side ratios."
)

_RULE_SUMMARY = (
    "**Similar Triangles (SA CAPS):**\n"
    "1. **Two Sufficient Conditions (Triangles Only):** Triangles are similar ($\\mid\\mid\\mid$) if either "
    "(a) all three pairs of corresponding angles are equal ($\\angle\\angle\\angle$), or "
    "(b) all three pairs of corresponding sides are in the same constant ratio $k$ ($\\text{sides in prop.}$). "
    "Congruent triangles are always similar ($k = 1$), whereas adding a fixed amount to every side breaks similarity.\n"
    "2. **Formal 4-Line SA CAPS Proof:** Always open unnumbered with $\\text{In } \\triangle\\dots \\text{ and } \\triangle\\dots:$, "
    "write 3 $\\text{Statement (Reason)}$ lines on the same line, and conclude $\\therefore \\triangle\\dots \\mid\\mid\\mid \\triangle\\dots$ "
    "with reason $\\angle\\angle\\angle$ or $\\text{sides in prop.}$ in exact corresponding vertex order.\n"
    "3. **Equal Angles & Proportional Sides:** From $\\triangle ABC \\mid\\mid\\mid \\triangle EFD$, corresponding angles are equal "
    "and $\\dfrac{AB}{EF} = \\dfrac{BC}{FD} = \\dfrac{AC}{ED}$ with same-line SA CAPS reason $\\mid\\mid\\mid \\triangle\\text{s}$."
)

# Deterministic slot rotation across all 4 Knowledge Points
_TIER_SLOTS: dict[int, list[tuple[str, str | None]]] = {
    1: [
        ("similarity_condition_mcq", "aaa_third_angle"),
        ("similarity_vertex_order_mcq", "statement"),
        ("similarity_condition_mcq", "sides_in_prop"),
        ("similarity_condition_mcq", "trap_additive"),
        ("similarity_vertex_order_mcq", "proportion"),
        ("similarity_condition_mcq", "trap_third_ratio"),
        ("similarity_condition_mcq", "congruent_and_similar"),
    ],
    2: [
        ("similarity_equiangular_proof_sr", "numeric_direct"),
        ("similarity_equiangular_proof_sr", "equal_markings"),
        ("similarity_equiangular_proof_sr", "angle_sum_calc"),
        ("similarity_equiangular_proof_sr", "numeric_direct"),
        ("similarity_equiangular_proof_sr", "equal_markings"),
        ("similarity_equiangular_proof_sr", "angle_sum_calc"),
    ],
    3: [
        ("similarity_sides_in_prop_proof_sr", "scale_int"),
        ("similarity_sides_in_prop_proof_sr", "scale_half"),
        ("similarity_sides_in_prop_proof_sr", "scale_int"),
        ("similarity_sides_in_prop_proof_sr", "scale_half"),
    ],
    4: [
        ("similarity_direct_angle_sr", None),
        ("similarity_prove_and_deduce_sr", "sides_in_prop_deduce_angle"),
        ("similarity_side_numerator_sr", "exact_int"),
        ("similarity_angle_sum_deduction_sr", None),
        ("similarity_side_denominator_sr", "exact"),
        ("similarity_algebraic_side_sr", "linear_mx_c"),
        ("similarity_prove_and_deduce_sr", "aaa_deduce_side"),
        ("similarity_side_numerator_sr", "decimal_half"),
        ("similarity_side_denominator_sr", "rounded_2dp"),
        ("similarity_algebraic_side_sr", "linear_x_plus_c"),
    ],
}

# 12 distinct 6-vertex letter pools from {A,B,C,D,E,F,G,H,J,K,L,M,N,S,T,U,V,W}
# Strictly disjoint from lesson.md Worked Example letters {P,Q,R,X,Y,Z} for zero anti-spoiler collisions
_SIX_VERTEX_POOLS: tuple[tuple[str, str, str, str, str, str], ...] = (
    ("A", "B", "C", "D", "E", "F"),
    ("G", "H", "J", "K", "L", "M"),
    ("D", "E", "F", "N", "S", "T"),
    ("K", "L", "M", "U", "V", "W"),
    ("A", "B", "C", "N", "S", "T"),
    ("G", "H", "J", "U", "V", "W"),
    ("D", "E", "F", "K", "L", "M"),
    ("A", "B", "C", "U", "V", "W"),
    ("G", "H", "J", "N", "S", "T"),
    ("K", "L", "M", "N", "S", "T"),
    ("N", "S", "T", "U", "V", "W"),
    ("A", "B", "C", "K", "L", "M"),
)

# Strictly non-alphabetical permutations of (0, 1, 2) so A<->D never holds
_NON_ALPHA_PERMS: tuple[tuple[int, int, int], ...] = (
    (1, 2, 0),  # (E, F, D)
    (2, 0, 1),  # (F, D, E)
    (2, 1, 0),  # (F, E, D)
    (1, 0, 2),  # (E, D, F)
)

# Distinct scalene angle triples >= 42° and well away from 90°, excluding lesson.md worked examples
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
    (43, 61, 76),
    (47, 59, 74),
    (49, 57, 74),
)

# Strictly scalene side triples (s1 < s2 < s3) with healthy interior angles (>= 34°)
_CLEAN_SIDE_TRIPLES: tuple[tuple[int, int, int], ...] = (
    (4, 5, 6),
    (4, 6, 7),
    (4, 6, 8),
    (5, 6, 8),
    (5, 7, 9),
    (6, 8, 10),
    (6, 8, 11),
    (6, 9, 11),
    (6, 10, 12),
    (8, 10, 12),
    (4, 7, 8),
    (5, 8, 10),
)

_KP1_OPTION_AAA = r"Similar ($\angle\angle\angle$)"
_KP1_OPTION_PROP = "Similar (sides in prop.)"
_KP1_OPTION_ADDITIVE = "Not similar — sides are not in the same ratio"
_KP1_OPTION_THIRD_FAILS = "Not similar — third side ratio differs"
_KP1_OPTION_CONG_SIM = "Both congruent and similar"
_KP1_OPTION_ANGLES_FAIL = "Not similar — angles do not match"


def _rhu_dec(val: Decimal | int | float, dp: int) -> Decimal:
    """Round a numeric value to ``dp`` decimal places using exact SA CAPS ROUND_HALF_UP."""
    dec = val if isinstance(val, Decimal) else Decimal(str(val))
    if dp <= 0:
        return dec.quantize(Decimal("1"), rounding=ROUND_HALF_UP)
    return dec.quantize(Decimal(10) ** (-dp), rounding=ROUND_HALF_UP)


def _fmt_sa_plain(val: int | Decimal, max_dp: int = 2) -> str:
    """Format an integer or Decimal in SA plain style (decimal comma, no trailing ',0')."""
    return format_sa_diagram_number(val, max_decimals=max_dp, strip_trailing_zeros=True)


def _fmt_sa_latex(val: int | Decimal, max_dp: int = 2) -> str:
    """Format an integer or Decimal in SA LaTeX style using '{,}' for decimal commas."""
    return _fmt_sa_plain(val, max_dp=max_dp).replace(",", "{,}")


def _fmt_const_num(val: int) -> str:
    return f"+ {val}" if val > 0 else f"- {-val}"


def _stratified_rot(seed: int, attempt: int, rng: random.Random) -> float:
    base = ((seed - 1) * 37 + attempt * 23) % 360
    return (float(base) + rng.uniform(-8.0, 8.0)) % 360.0


def _build_reason_bank(
    required_reasons: Sequence[str],
    distractors: Sequence[str],
    rng: random.Random,
    *,
    min_size: int = 5,
    max_size: int = 7,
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
        fallback = ("||| △s", "∠∠∠", "sides in prop.", "Given", "sum of ∠s in △", "≡ △s", "SSS")
        for fb in fallback:
            if len(bank) >= min_size:
                break
            norm = normalise_caps_reason(fb)
            if norm not in seen:
                seen.add(norm)
                bank.append(fb)
    rng.shuffle(bank)
    return bank


def _verify_and_build_similarity_distractors(
    tri1: str,
    tri2_correct: str,
    vmap: dict[str, str],
) -> list[str]:
    """Verify tri1 ||| tri2_correct and return 3 strictly invalid vertex-order permutations."""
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
        raise ValueError(
            f"Could not generate 3 invalid vertex permutations for {tri1} ||| {tri2_correct}"
        )
    return invalid


# ---------------------------------------------------------------------------
# Precomputed Validated Numeric Pools for KP 4 (Zero Trap Collisions)
# ---------------------------------------------------------------------------


def _build_kp4_numerator_pools() -> tuple[
    tuple[tuple[int, int, int, Decimal, Decimal, Decimal], ...],
    tuple[tuple[int, int, int, Decimal, Decimal, Decimal], ...],
]:
    """Build (exact_int, decimal_half) pools for w/a = b/c -> w = a*b/c.

    Excludes lesson.md Worked Example 6 (a=8, b=9, c=6, w=12) and guarantees
    zero collision between x_val, inverted-fraction trap, and additive-shift trap.
    """
    exact_int: list[tuple[int, int, int, Decimal, Decimal, Decimal]] = []
    decimal_half: list[tuple[int, int, int, Decimal, Decimal, Decimal]] = []
    for a in range(4, 17):
        for c in range(4, 13):
            if a == c:
                continue
            for b in range(5, 19):
                if b == c or b == a:
                    continue
                if a == 8 and b == 9 and c == 6:
                    continue  # Exclude lesson.md WE6
                if a == 10 and b == 9 and c == 6:
                    continue  # Exclude spec.json KP4 WE
                num = a * b
                if (num * 2) % c != 0:
                    continue
                x_dec = Decimal(num) / Decimal(c)
                if not (Decimal("4") <= x_dec <= Decimal("26")):
                    continue
                inv_dec = _rhu_dec(Decimal(a * c) / Decimal(b), 2)
                add_dec = Decimal(a + (b - c))
                if inv_dec <= 0 or add_dec <= 0:
                    continue
                if abs(inv_dec - x_dec) < Decimal("0.4") or abs(add_dec - x_dec) < Decimal("0.4"):
                    continue
                if abs(inv_dec - add_dec) < Decimal("0.2"):
                    continue
                if num % c == 0:
                    if b <= 16 and c <= 10 and a <= 14:
                        exact_int.append((a, b, c, Decimal(num // c), inv_dec, add_dec))
                else:
                    x_clean = _rhu_dec(x_dec, 1)
                    if str(x_clean).endswith(".5") and b <= 16 and c <= 12 and a <= 12:
                        decimal_half.append((a, b, c, x_clean, inv_dec, add_dec))
    return tuple(exact_int), tuple(decimal_half)


def _build_kp4_denominator_pools() -> tuple[
    tuple[tuple[int, int, int, Decimal, Decimal, Decimal], ...],
    tuple[tuple[int, int, int, Decimal, Decimal, Decimal], ...],
]:
    """Build (exact, rounded_2dp) pools for a/w = b/c -> w = a*c/b.

    Excludes lesson.md Worked Example 7 (a=6, b=9, c=12, w=8) and guarantees
    zero collision between x_val, inverted-fraction trap, and additive-shift trap.
    """
    exact: list[tuple[int, int, int, Decimal, Decimal, Decimal]] = []
    rounded_2dp: list[tuple[int, int, int, Decimal, Decimal, Decimal]] = []
    for a in range(5, 16):
        for b in range(6, 15):
            if a == b:
                continue
            for c in range(7, 17):
                if c == b or c == a:
                    continue
                if a == 6 and b == 9 and c == 12:
                    continue  # Exclude lesson.md WE7
                if a == 12 and b == 15 and c == 10:
                    continue
                prod = a * c
                exact_dec = Decimal(prod) / Decimal(b)
                if not (Decimal("5") <= exact_dec <= Decimal("22")):
                    continue
                inv_dec = _rhu_dec(Decimal(a * b) / Decimal(c), 2)
                add_dec = Decimal(a + (c - b))
                if inv_dec <= 0 or add_dec <= 0:
                    continue
                if abs(inv_dec - exact_dec) < Decimal("0.5") or abs(add_dec - exact_dec) < Decimal("0.5"):
                    continue
                if abs(inv_dec - add_dec) < Decimal("0.2"):
                    continue
                if (prod * 2) % b == 0:
                    x_clean = Decimal(prod // b) if prod % b == 0 else _rhu_dec(exact_dec, 1)
                    if b <= 12 and c <= 15 and a <= 14:
                        exact.append((a, b, c, x_clean, inv_dec, add_dec))
                elif b in (3, 6, 7, 9, 11, 12) and (prod * 100) % b != 0:
                    x_rnd = _rhu_dec(exact_dec, 2)
                    if str(x_rnd).endswith(".00"):
                        continue
                    if abs(inv_dec - x_rnd) < Decimal("0.5") or abs(add_dec - x_rnd) < Decimal("0.5"):
                        continue
                    rounded_2dp.append((a, b, c, x_rnd, inv_dec, add_dec))
    return tuple(exact), tuple(rounded_2dp)


def _build_kp4_algebraic_pools() -> tuple[
    tuple[tuple[int, int, int, int, int, int, int, int], ...],
    tuple[tuple[int, int, int, int, int, int, int, int], ...],
]:
    """Build (linear_mx_c, linear_x_plus_c) pools for (m*x + c)/a = b/c_s.

    Returns tuples: (m, c, a, b, c_s, target_len, x_val, sign_trap_val).
    Excludes lesson.md WE9 (2x - 1, a=6, b=15, c_s=10) and spec.json KP4 Twin (2x + 3, a=5, b=18, c_s=6).
    """
    mx_c_pool: list[tuple[int, int, int, int, int, int, int, int]] = []
    x_c_pool: list[tuple[int, int, int, int, int, int, int, int]] = []
    ratio_pairs = (
        (9, 6),
        (12, 8),
        (15, 10),
        (10, 5),
        (12, 6),
        (14, 7),
        (16, 8),
        (15, 6),
        (18, 6),
        (12, 4),
        (15, 5),
        (12, 9),
        (16, 12),
        (10, 8),
    )
    for b, c_s in ratio_pairs:
        for a in range(4, 15):
            if a == c_s or a == b or (a * b) % c_s != 0:
                continue
            target_len = (a * b) // c_s
            if not (10 <= target_len <= 36):
                continue
            for m in (2, 3, 4):
                for c in (-6, -4, -3, -2, 2, 3, 4, 6):
                    if (2 * c) % m != 0:
                        continue
                    rhs_sol = target_len - c
                    if rhs_sol <= 0 or rhs_sol % m != 0:
                        continue
                    x_val = rhs_sol // m
                    if not (3 <= x_val <= 12):
                        continue
                    sign_trap = (target_len + c) // m
                    if sign_trap <= 0 or sign_trap == x_val:
                        continue
                    if m == 2 and c == -1 and a == 6 and b == 15 and c_s == 10:
                        continue
                    if m == 2 and c == 3 and a == 5 and b == 18 and c_s == 6:
                        continue
                    mx_c_pool.append((m, c, a, b, c_s, target_len, x_val, sign_trap))
            for c in (-6, -5, -4, -3, 3, 4, 5, 6, 7):
                x_val = target_len - c
                if not (4 <= x_val <= 18):
                    continue
                sign_trap = target_len + c
                if sign_trap <= 0 or sign_trap == x_val:
                    continue
                x_c_pool.append((1, c, a, b, c_s, target_len, x_val, sign_trap))
    return tuple(mx_c_pool), tuple(x_c_pool)


def _build_aaa_deduce_side_pool() -> tuple[tuple[int, int, Decimal, Decimal, Decimal], ...]:
    """Build clean (s1, s2, t1, k_dec, w_dec) tuples for KP 4 AAA prove-and-deduce-side tasks."""
    pool: list[tuple[int, int, Decimal, Decimal, Decimal]] = []
    for s1 in (4, 5, 6, 7, 8):
        for s2 in (5, 6, 7, 8, 9, 10):
            if s1 == s2:
                continue
            for k_dec in (Decimal("1.5"), Decimal("2"), Decimal("2.5"), Decimal("3")):
                t1 = Decimal(s1) * k_dec
                w_dec = Decimal(s2) * k_dec
                if (t1 * 2) % 1 != 0 or (w_dec * 2) % 1 != 0:
                    continue
                if t1 > Decimal("24") or w_dec > Decimal("28"):
                    continue
                if t1 == Decimal(s2) or w_dec == Decimal(s1):
                    continue
                pool.append((s1, s2, t1, k_dec, w_dec))
    return tuple(pool)


_KP4_NUM_INT_POOL, _KP4_NUM_HALF_POOL = _build_kp4_numerator_pools()
_KP4_DEN_EXACT_POOL, _KP4_DEN_ROUNDED_POOL = _build_kp4_denominator_pools()
_KP4_ALG_MX_POOL, _KP4_ALG_XC_POOL = _build_kp4_algebraic_pools()
_AAA_DEDUCE_SIDE_POOL = _build_aaa_deduce_side_pool()


# ---------------------------------------------------------------------------
# Analytic Diagram Builders (Stage 0.6 + Option B Equal-Angle Groups)
# ---------------------------------------------------------------------------


def _build_paired_triangles_diagram(
    *,
    a_l: str,
    b_l: str,
    c_l: str,
    d_l: str,
    e_l: str,
    f_l: str,
    seed: int,
    ang_a: float | None = None,
    ang_b: float | None = None,
    sides_t1: tuple[float, float, float] | None = None,
    sides_t2: tuple[float, float, float] | None = None,
    scale_second: float = 0.78,
    seg_labels: dict[str, str] | None = None,
    ang_labels: dict[str, str] | None = None,
    ang_equal_groups: dict[str, tuple[int, str] | tuple[int, str, str]] | None = None,
    hl_ang: str | None = None,
    alt_text: str | None = None,
) -> dict[str, Any]:
    """Build a validated detached rotated/reflected pair of triangles (similar or non-similar trap)."""
    s_lbls = seg_labels or {}
    a_lbls = ang_labels or {}
    a_eq = ang_equal_groups or {}

    def _candidate(s: int, attempt: int) -> dict[str, Any]:
        rng = random.Random(s * 1013 + attempt * 89 + 17)
        rot1 = _stratified_rot(s, attempt, rng)
        rot2 = (rot1 + rng.uniform(55.0, 295.0)) % 360.0
        mirror_second = bool((s + attempt) % 2 == 1)
        flip_sides = bool(((s // 2) + attempt) % 2 == 1)

        if sides_t1 is not None:
            s1, s2, s3 = sides_t1
            px_scale1 = 108.0 / max(s1, s2, s3)
            p_a, p_b, p_c = solve_triangle_sss(
                (0.0, 0.0), 0.0, s1 * px_scale1, s3 * px_scale1, s2 * px_scale1
            )
            cent1 = ((p_a[0] + p_b[0] + p_c[0]) / 3.0, (p_a[1] + p_b[1] + p_c[1]) / 3.0)
            t1_local = [rotate_point(vec_sub(pt, cent1), (0.0, 0.0), rot1) for pt in (p_a, p_b, p_c)]

            if sides_t2 is not None:
                t1_s, t2_s, t3_s = sides_t2
                max2 = max(t1_s, t2_s, t3_s)
                ratio_vis = max(0.72, min(1.22, (max2 / max(s1, s2, s3)) if max2 != max(s1, s2, s3) else 1.0))
                if ratio_vis > 1.0:
                    px_scale2 = (108.0 * min(1.18, ratio_vis)) / max2
                else:
                    px_scale2 = (108.0 * max(0.76, ratio_vis)) / max2
                q_d, q_e, q_f = solve_triangle_sss(
                    (0.0, 0.0), 0.0, t1_s * px_scale2, t3_s * px_scale2, t2_s * px_scale2
                )
                cent2 = ((q_d[0] + q_e[0] + q_f[0]) / 3.0, (q_d[1] + q_e[1] + q_f[1]) / 3.0)
                t2_raw = [vec_sub(pt, cent2) for pt in (q_d, q_e, q_f)]
            else:
                t2_raw = [
                    (vec_sub(pt, cent1)[0] * scale_second, vec_sub(pt, cent1)[1] * scale_second)
                    for pt in (p_a, p_b, p_c)
                ]
        else:
            use_a = float(ang_a if ang_a is not None else 50.0)
            use_b = float(ang_b if ang_b is not None else 62.0)
            base_len = rng.uniform(96.0, 108.0)
            p_a, p_b, p_c = solve_triangle_aas((0.0, 0.0), 0.0, base_len, use_a, use_b)
            cent1 = ((p_a[0] + p_b[0] + p_c[0]) / 3.0, (p_a[1] + p_b[1] + p_c[1]) / 3.0)
            t1_local = [rotate_point(vec_sub(pt, cent1), (0.0, 0.0), rot1) for pt in (p_a, p_b, p_c)]
            vis_scale = max(0.74, min(1.18, scale_second))
            t2_raw = [
                (vec_sub(pt, cent1)[0] * vis_scale, vec_sub(pt, cent1)[1] * vis_scale)
                for pt in (p_a, p_b, p_c)
            ]

        if mirror_second:
            t2_raw = [(-pt[0], pt[1]) for pt in t2_raw]
        t2_local = [rotate_point(pt, (0.0, 0.0), rot2) for pt in t2_raw]

        left_c = (112.0, 130.0 + rng.uniform(-7.0, 7.0))
        right_c = (308.0, 130.0 + rng.uniform(-7.0, 7.0))
        if flip_sides:
            left_c, right_c = right_c, left_c

        a_pt, b_pt, c_pt = [vec_add(pt, left_c) for pt in t1_local]
        d_pt, e_pt, f_pt = [vec_add(pt, right_c) for pt in t2_local]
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

        def _seg(p1_n: str, p2_n: str, pt1: Point2D, pt2: Point2D, cent: Point2D, sid: str) -> dict[str, Any]:
            lbl = s_lbls.get(sid)
            return make_segment(
                p1_n,
                p2_n,
                label=lbl,
                label_offset=_outward_seg_offset(pt1, pt2, cent, 17.0) if lbl else None,
                seg_id=sid,
            )

        segments = [
            _seg(a_l, b_l, a_pt, b_pt, c1, "seg_ab"),
            _seg(b_l, c_l, b_pt, c_pt, c1, "seg_bc"),
            _seg(a_l, c_l, a_pt, c_pt, c1, "seg_ac"),
            _seg(d_l, e_l, d_pt, e_pt, c2, "seg_de"),
            _seg(e_l, f_l, e_pt, f_pt, c2, "seg_ef"),
            _seg(d_l, f_l, d_pt, f_pt, c2, "seg_df"),
        ]

        ang_defs: list[tuple[str, str, str, str]] = [
            ("ang_a", a_l, b_l, c_l),
            ("ang_b", b_l, a_l, c_l),
            ("ang_c", c_l, a_l, b_l),
            ("ang_d", d_l, e_l, f_l),
            ("ang_e", e_l, d_l, f_l),
            ("ang_f", f_l, d_l, e_l),
        ]
        angles: list[dict[str, Any]] = []
        for aid, v_n, r1_n, r2_n in ang_defs:
            lbl = a_lbls.get(aid)
            eq_cfg = a_eq.get(aid)
            if lbl is None and eq_cfg is None:
                continue
            if eq_cfg is not None:
                arc_c = eq_cfg[0]
                eq_grp = eq_cfg[1]
                marker = eq_cfg[2] if len(eq_cfg) >= 3 else "none"
                rad = 18.0
            else:
                arc_c, eq_grp, marker, rad = 0, None, "none", 20.0
            angles.append(
                make_angle(
                    v_n,
                    r1_n,
                    r2_n,
                    arc_count=arc_c,
                    radius=rad,
                    marker=marker,
                    equal_group=eq_grp,
                    label=lbl,
                    highlight=(hl_ang == aid),
                    angle_id=aid,
                )
            )

        polygons = [
            make_polygon([a_l, b_l, c_l], fill="rgba(14, 165, 233, 0.08)"),
            make_polygon([d_l, e_l, f_l], fill="rgba(245, 158, 11, 0.08)"),
        ]
        raw = build_diagram_spec(
            points=points,
            segments=segments,
            angles=angles,
            polygons=polygons,
            alt_text=(
                alt_text
                or f"Two triangles {a_l}{b_l}{c_l} and {d_l}{e_l}{f_l}, with the second triangle rotated or reflected."
            ),
        )
        return transform_diagram_spec(raw, rotation_deg=0.0, margin=22.0)

    return build_validated_diagram(seed, _candidate, max_attempts=40)


def build_polygon_counterexample_diagram(seed: int = 101) -> dict[str, Any]:
    """Construct a validated Guard 1 diagram contrasting a 4 cm square and a 4 cm × 8 cm rectangle."""

    def _candidate(s: int, attempt: int) -> dict[str, Any]:
        _ = s, attempt
        a_pt = (44.0, 92.0)
        b_pt = (124.0, 92.0)
        c_pt = (124.0, 172.0)
        d_pt = (44.0, 172.0)
        c_sq = (84.0, 132.0)
        p_pt = (204.0, 92.0)
        q_pt = (360.0, 92.0)
        r_pt = (360.0, 172.0)
        s_pt = (204.0, 172.0)
        c_rc = (282.0, 132.0)

        points = {
            "A": make_point(*a_pt, "A", show_dot=True),
            "B": make_point(*b_pt, "B", show_dot=True),
            "C": make_point(*c_pt, "C", show_dot=True),
            "D": make_point(*d_pt, "D", show_dot=True),
            "P": make_point(*p_pt, "P", show_dot=True),
            "Q": make_point(*q_pt, "Q", show_dot=True),
            "R": make_point(*r_pt, "R", show_dot=True),
            "S": make_point(*s_pt, "S", show_dot=True),
        }
        segments = [
            make_segment("A", "B", label="4 cm", label_offset=_outward_seg_offset(a_pt, b_pt, c_sq, 16.0), seg_id="seg_ab"),
            make_segment("B", "C", label="4 cm", label_offset=_outward_seg_offset(b_pt, c_pt, c_sq, 18.0), seg_id="seg_bc"),
            make_segment("C", "D", seg_id="seg_cd"),
            make_segment("D", "A", seg_id="seg_da"),
            make_segment("P", "Q", label="8 cm", label_offset=_outward_seg_offset(p_pt, q_pt, c_rc, 16.0), seg_id="seg_pq"),
            make_segment("Q", "R", label="4 cm", label_offset=_outward_seg_offset(q_pt, r_pt, c_rc, 18.0), seg_id="seg_qr"),
            make_segment("R", "S", seg_id="seg_rs"),
            make_segment("S", "P", seg_id="seg_sp"),
        ]
        angles = [
            make_angle("A", "B", "D", kind="right", radius=11.0, angle_id="ang_a"),
            make_angle("B", "A", "C", kind="right", radius=11.0, angle_id="ang_b"),
            make_angle("P", "Q", "S", kind="right", radius=11.0, angle_id="ang_p"),
            make_angle("Q", "P", "R", kind="right", radius=11.0, angle_id="ang_q"),
        ]
        polygons = [
            make_polygon(["A", "B", "C", "D"], fill="rgba(14, 165, 233, 0.08)"),
            make_polygon(["P", "Q", "R", "S"], fill="rgba(245, 158, 11, 0.08)"),
        ]
        raw = build_diagram_spec(
            points=points,
            segments=segments,
            angles=angles,
            polygons=polygons,
            alt_text="Square ABCD with 4 cm sides next to rectangle PQRS with sides 8 cm and 4 cm, both having 90 degree angles.",
        )
        return transform_diagram_spec(raw, rotation_deg=0.0, margin=22.0)

    return build_validated_diagram(seed, _candidate, max_attempts=12)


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

    # --- KP 1A: Similarity Conditions & Non-Similar Traps MCQ ---
    if task_id == "similarity_condition_mcq":
        sv = sub_variant or (
            "aaa_third_angle",
            "sides_in_prop",
            "trap_additive",
            "trap_third_ratio",
            "congruent_and_similar",
        )[occ % 5]
        six = _SIX_VERTEX_POOLS[(s_val + occ * 3) % len(_SIX_VERTEX_POOLS)]
        perm = _NON_ALPHA_PERMS[(s_val // 2 + occ) % len(_NON_ALPHA_PERMS)]
        a_l, b_l, c_l = six[0], six[1], six[2]
        sec_raw = (six[3], six[4], six[5])
        d_l, e_l, f_l = sec_raw[perm[0]], sec_raw[perm[1]], sec_raw[perm[2]]

        ang_a, ang_b, ang_c = pick_from_pool(_DISTINCT_SCALENE_ANGLES, NODE_ID, seed, rng, salt=11, occ=occ)

        k_choices = (Decimal("1.5"), Decimal("2"), Decimal("2.5"), Decimal("3"))
        prop_cands: list[tuple[int, int, int, Decimal]] = []
        for s1, s2, s3 in _CLEAN_SIDE_TRIPLES:
            for k_val in k_choices:
                if (s1, s2, s3) == (4, 6, 8) and k_val in (Decimal("1.5"), Decimal("2.5")):
                    continue
                if all((Decimal(x) * k_val * 2) % 1 == 0 and Decimal(x) * k_val <= 36 for x in (s1, s2, s3)):
                    prop_cands.append((s1, s2, s3, k_val))
        s1, s2, s3, k_dec = pick_from_pool(prop_cands, NODE_ID, seed, rng, salt=13, occ=occ)

        add_cands = [
            (t1, t2, t3, d_add)
            for (t1, t2, t3) in _CLEAN_SIDE_TRIPLES
            for d_add in (2, 3, 4, 5)
            if not ((t1, t2, t3) == (4, 5, 6) and d_add == 3)
        ]
        add_s1, add_s2, add_s3, add_d = pick_from_pool(add_cands, NODE_ID, seed, rng, salt=17, occ=occ)

        third_cands: list[tuple[int, int, int, Decimal, Decimal]] = []
        for t1, t2, t3 in _CLEAN_SIDE_TRIPLES:
            for kv in (Decimal("1.5"), Decimal("2"), Decimal("2.5"), Decimal("3")):
                st1, st2, st3 = Decimal(t1) * kv, Decimal(t2) * kv, Decimal(t3) * kv
                if st3 > 32:
                    continue
                for delta in (Decimal("2"), Decimal("3"), Decimal("-2")):
                    bad_t3 = st3 + delta
                    if bad_t3 > st2 and st1 + st2 > bad_t3 + Decimal("1"):
                        third_cands.append((t1, t2, t3, kv, bad_t3))
        th_s1, th_s2, th_s3, th_k, th_bad3 = pick_from_pool(third_cands, NODE_ID, seed, rng, salt=19, occ=occ)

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
            "s1": s1,
            "s2": s2,
            "s3": s3,
            "k_str": str(k_dec),
            "add_s1": add_s1,
            "add_s2": add_s2,
            "add_s3": add_s3,
            "add_d": add_d,
            "th_s1": th_s1,
            "th_s2": th_s2,
            "th_s3": th_s3,
            "th_k_str": str(th_k),
            "th_bad3_str": str(th_bad3),
            "we_var": _pick_safe_variable(rng, six),
        }

    # --- KP 1B: Corresponding Vertex Order & Ratio Statement MCQ ---
    if task_id == "similarity_vertex_order_mcq":
        sv = sub_variant or ("statement" if occ % 2 == 0 else "proportion")
        six = _SIX_VERTEX_POOLS[(s_val * 7 + occ * 5 + 1) % len(_SIX_VERTEX_POOLS)]
        perm = _NON_ALPHA_PERMS[(s_val * 3 + occ) % len(_NON_ALPHA_PERMS)]
        a_l, b_l, c_l = six[0], six[1], six[2]
        sec_raw = (six[3], six[4], six[5])
        d_l, e_l, f_l = sec_raw[perm[0]], sec_raw[perm[1]], sec_raw[perm[2]]
        ang_a, ang_b, ang_c = pick_from_pool(_DISTINCT_SCALENE_ANGLES, NODE_ID, seed, rng, salt=23, occ=occ)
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

    # --- KP 2: Formal Equiangular (∠∠∠) Similarity Proof ---
    if task_id == "similarity_equiangular_proof_sr":
        sv = sub_variant or ("numeric_direct", "equal_markings", "angle_sum_calc")[occ % 3]
        six = _SIX_VERTEX_POOLS[(s_val * 5 + occ * 7 + 2) % len(_SIX_VERTEX_POOLS)]
        perm = _NON_ALPHA_PERMS[(s_val * 3 + occ + 2) % len(_NON_ALPHA_PERMS)]
        a_l, b_l, c_l = six[0], six[1], six[2]
        sec_raw = (six[3], six[4], six[5])
        d_l, e_l, f_l = sec_raw[perm[0]], sec_raw[perm[1]], sec_raw[perm[2]]
        ang_a, ang_b, ang_c = pick_from_pool(
            _DISTINCT_SCALENE_ANGLES,
            NODE_ID,
            seed,
            rng,
            salt=25 if sv == "numeric_direct" else (27 if sv == "equal_markings" else 28),
            occ=occ,
        )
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

    # --- KP 3: Formal Proportional Sides (sides in prop.) Proof ---
    if task_id == "similarity_sides_in_prop_proof_sr":
        sv = sub_variant or ("scale_int" if occ % 2 == 0 else "scale_half")
        six = _SIX_VERTEX_POOLS[(s_val * 5 + occ * 7 + 1) % len(_SIX_VERTEX_POOLS)]
        perm = _NON_ALPHA_PERMS[(s_val * 3 + occ + 1) % len(_NON_ALPHA_PERMS)]
        a_l, b_l, c_l = six[0], six[1], six[2]
        sec_raw = (six[3], six[4], six[5])
        d_l, e_l, f_l = sec_raw[perm[0]], sec_raw[perm[1]], sec_raw[perm[2]]
        k_pool = (Decimal("2"), Decimal("3")) if sv == "scale_int" else (Decimal("1.5"), Decimal("2.5"))
        cands: list[tuple[int, int, int, Decimal]] = []
        for s1, s2, s3 in _CLEAN_SIDE_TRIPLES:
            for kv in k_pool:
                if (s1, s2, s3) == (3, 5, 6) and kv == Decimal("2"):
                    continue
                if (s1, s2, s3) == (4, 6, 9) and kv == Decimal("2"):
                    continue
                if (s1, s2, s3) == (4, 6, 8) and kv == Decimal("1.5"):
                    continue
                if all((Decimal(x) * kv * 2) % 1 == 0 and Decimal(x) * kv <= 36 for x in (s1, s2, s3)):
                    cands.append((s1, s2, s3, kv))
        s1, s2, s3, k_dec = pick_from_pool(
            cands, NODE_ID, seed, rng, salt=61 if sv == "scale_int" else 67, occ=occ
        )
        p_a, p_b, p_c = solve_triangle_sss((0.0, 0.0), 0.0, float(s1) * 10.0, float(s3) * 10.0, float(s2) * 10.0)
        cand_slots = [
            (0, int(round_half_up(compute_angle_degrees(p_a, p_b, p_c), 0))),
            (1, int(round_half_up(compute_angle_degrees(p_b, p_a, p_c), 0))),
            (2, int(round_half_up(compute_angle_degrees(p_c, p_a, p_b), 0))),
        ]
        clean_slots = [(idx, deg) for idx, deg in cand_slots if deg <= 82 or deg >= 98]
        ask_slot, ang_deg = clean_slots[(s_val + occ) % len(clean_slots)]
        return {
            "sub_variant": sv,
            "a_l": a_l,
            "b_l": b_l,
            "c_l": c_l,
            "d_l": d_l,
            "e_l": e_l,
            "f_l": f_l,
            "s1": s1,
            "s2": s2,
            "s3": s3,
            "k_str": str(k_dec),
            "ask_slot": ask_slot,
            "we_ang_deg": ang_deg,
            "we_var": _pick_safe_variable(rng, six),
        }

    # --- KP 4A: Direct Angle Deduction (1-step ||| △s) ---
    if task_id == "similarity_direct_angle_sr":
        six = _SIX_VERTEX_POOLS[(s_val * 5 + occ * 3 + 2) % len(_SIX_VERTEX_POOLS)]
        perm = _NON_ALPHA_PERMS[(s_val * 5 + occ + 1) % len(_NON_ALPHA_PERMS)]
        a_l, b_l, c_l = six[0], six[1], six[2]
        sec_raw = (six[3], six[4], six[5])
        d_l, e_l, f_l = sec_raw[perm[0]], sec_raw[perm[1]], sec_raw[perm[2]]
        ang_a, ang_b, ang_c = pick_from_pool(_DISTINCT_SCALENE_ANGLES, NODE_ID, seed, rng, salt=29, occ=occ)
        var = _pick_safe_variable(rng, six)
        ask_slot = (s_val + occ) % 2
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

    # --- KP 4B: Multi-Step Angle-Sum Deduction (||| △s + sum of ∠s in △) ---
    if task_id == "similarity_angle_sum_deduction_sr":
        six = _SIX_VERTEX_POOLS[(s_val * 3 + occ * 7 + 4) % len(_SIX_VERTEX_POOLS)]
        perm = _NON_ALPHA_PERMS[(s_val * 3 + occ + 2) % len(_NON_ALPHA_PERMS)]
        a_l, b_l, c_l = six[0], six[1], six[2]
        sec_raw = (six[3], six[4], six[5])
        d_l, e_l, f_l = sec_raw[perm[0]], sec_raw[perm[1]], sec_raw[perm[2]]
        pool = tuple(
            (aa, bb, cc)
            for aa, bb, cc in _DISTINCT_SCALENE_ANGLES
            if (aa + bb) != 90 and not (aa == 51 and bb == 63) and not (aa == 46 and bb == 62)
        )
        alpha, beta, x_val = pick_from_pool(pool, NODE_ID, seed, rng, salt=31, occ=occ)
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

    # --- KP 4C: Unknown Side in Numerator ---
    if task_id == "similarity_side_numerator_sr":
        sv = sub_variant or ("exact_int" if occ % 2 == 0 else "decimal_half")
        six = _SIX_VERTEX_POOLS[(s_val * 5 + occ * 3 + 3) % len(_SIX_VERTEX_POOLS)]
        perm = _NON_ALPHA_PERMS[(s_val + occ * 3) % len(_NON_ALPHA_PERMS)]
        a_l, b_l, c_l = six[0], six[1], six[2]
        sec_raw = (six[3], six[4], six[5])
        d_l, e_l, f_l = sec_raw[perm[0]], sec_raw[perm[1]], sec_raw[perm[2]]
        pool = _KP4_NUM_INT_POOL if sv == "exact_int" else _KP4_NUM_HALF_POOL
        a_val, b_val, c_val, x_dec, inv_dec, add_dec = pick_from_pool(
            pool, NODE_ID, seed, rng, salt=37 if sv == "exact_int" else 41, occ=occ
        )
        ang_a, ang_b, _ = pick_from_pool(_DISTINCT_SCALENE_ANGLES, NODE_ID, seed, rng, salt=43, occ=occ)
        var = _pick_safe_variable(rng, six)
        ask_slot = (s_val + occ) % 2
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
            "a_val": a_val,
            "b_val": b_val,
            "c_val": c_val,
            "x_val_str": str(x_dec),
            "x_val": float(x_dec),
            "inv_trap_val": float(inv_dec),
            "add_trap_val": float(add_dec),
            "ask_slot": ask_slot,
            "unknown_var": var,
            "require_degree_symbol": False,
            "answer_unit": "cm",
        }

    # --- KP 4D: Unknown Side in Denominator ---
    if task_id == "similarity_side_denominator_sr":
        sv = sub_variant or ("exact" if occ % 2 == 0 else "rounded_2dp")
        six = _SIX_VERTEX_POOLS[(s_val * 3 + occ * 5 + 6) % len(_SIX_VERTEX_POOLS)]
        perm = _NON_ALPHA_PERMS[(s_val * 7 + occ + 1) % len(_NON_ALPHA_PERMS)]
        a_l, b_l, c_l = six[0], six[1], six[2]
        sec_raw = (six[3], six[4], six[5])
        d_l, e_l, f_l = sec_raw[perm[0]], sec_raw[perm[1]], sec_raw[perm[2]]
        pool = _KP4_DEN_EXACT_POOL if sv == "exact" else _KP4_DEN_ROUNDED_POOL
        a_val, b_val, c_val, x_dec, inv_dec, add_dec = pick_from_pool(
            pool, NODE_ID, seed, rng, salt=47 if sv == "exact" else 53, occ=occ
        )
        ang_a, ang_b, _ = pick_from_pool(_DISTINCT_SCALENE_ANGLES, NODE_ID, seed, rng, salt=59, occ=occ)
        var = _pick_safe_variable(rng, six)
        ask_slot = (s_val + occ) % 2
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
            "a_val": a_val,
            "b_val": b_val,
            "c_val": c_val,
            "x_val_str": str(x_dec),
            "x_val": float(x_dec),
            "inv_trap_val": float(inv_dec),
            "add_trap_val": float(add_dec),
            "ask_slot": ask_slot,
            "unknown_var": var,
            "require_degree_symbol": False,
            "answer_unit": "cm",
        }

    # --- KP 4E: Algebraic Linear Side Proportion ---
    if task_id == "similarity_algebraic_side_sr":
        sv = sub_variant or ("linear_mx_c" if occ % 2 == 0 else "linear_x_plus_c")
        six = _SIX_VERTEX_POOLS[(s_val * 7 + occ * 3 + 5) % len(_SIX_VERTEX_POOLS)]
        perm = _NON_ALPHA_PERMS[(s_val * 5 + occ + 2) % len(_NON_ALPHA_PERMS)]
        a_l, b_l, c_l = six[0], six[1], six[2]
        sec_raw = (six[3], six[4], six[5])
        d_l, e_l, f_l = sec_raw[perm[0]], sec_raw[perm[1]], sec_raw[perm[2]]
        pool = _KP4_ALG_MX_POOL if sv == "linear_mx_c" else _KP4_ALG_XC_POOL
        m, c_val, a_val, b_val, c_s, target_len, x_val, sign_trap = pick_from_pool(
            pool, NODE_ID, seed, rng, salt=71 if sv == "linear_mx_c" else 73, occ=occ
        )
        ang_a, ang_b, _ = pick_from_pool(_DISTINCT_SCALENE_ANGLES, NODE_ID, seed, rng, salt=79, occ=occ)
        var = _pick_safe_variable(rng, six)
        ask_slot = (s_val + occ) % 2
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
            "m": m,
            "c": c_val,
            "a_val": a_val,
            "b_val": b_val,
            "c_s": c_s,
            "target_len": target_len,
            "x_val": x_val,
            "sign_trap_val": sign_trap,
            "ask_slot": ask_slot,
            "unknown_var": var,
            "require_degree_symbol": False,
            "answer_unit": "cm",
        }

    # --- KP 4F: Two-Part Formal Proof + "Hence Deduce" Unknown Angle or Side ---
    if task_id == "similarity_prove_and_deduce_sr":
        sv = sub_variant or ("sides_in_prop_deduce_angle" if occ % 2 == 0 else "aaa_deduce_side")
        six = _SIX_VERTEX_POOLS[(s_val * 5 + occ * 7 + 3) % len(_SIX_VERTEX_POOLS)]
        perm = _NON_ALPHA_PERMS[(s_val * 3 + occ + 1) % len(_NON_ALPHA_PERMS)]
        a_l, b_l, c_l = six[0], six[1], six[2]
        sec_raw = (six[3], six[4], six[5])
        d_l, e_l, f_l = sec_raw[perm[0]], sec_raw[perm[1]], sec_raw[perm[2]]
        var = _pick_safe_variable(rng, six)

        if sv == "sides_in_prop_deduce_angle":
            k_pool = (Decimal("1.5"), Decimal("2"), Decimal("2.5"), Decimal("3"))
            cands: list[tuple[int, int, int, Decimal]] = []
            for s1, s2, s3 in _CLEAN_SIDE_TRIPLES:
                for kv in k_pool:
                    if (s1, s2, s3) == (3, 5, 6) and kv == Decimal("2"):
                        continue
                    if (s1, s2, s3) == (4, 6, 9) and kv == Decimal("2"):
                        continue
                    if all((Decimal(x) * kv * 2) % 1 == 0 and Decimal(x) * kv <= 36 for x in (s1, s2, s3)):
                        cands.append((s1, s2, s3, kv))
            s1, s2, s3, k_dec = pick_from_pool(cands, NODE_ID, seed, rng, salt=83, occ=occ)
            p_a, p_b, p_c = solve_triangle_sss(
                (0.0, 0.0), 0.0, float(s1) * 10.0, float(s3) * 10.0, float(s2) * 10.0
            )
            cand_slots = [
                (0, int(round_half_up(compute_angle_degrees(p_a, p_b, p_c), 0))),
                (1, int(round_half_up(compute_angle_degrees(p_b, p_a, p_c), 0))),
                (2, int(round_half_up(compute_angle_degrees(p_c, p_a, p_b), 0))),
            ]
            clean_slots = [(idx, deg) for idx, deg in cand_slots if deg <= 82 or deg >= 98]
            ask_slot, ang_deg = clean_slots[(s_val + occ) % len(clean_slots)]
            return {
                "sub_variant": sv,
                "deduce_kind": "angle",
                "a_l": a_l,
                "b_l": b_l,
                "c_l": c_l,
                "d_l": d_l,
                "e_l": e_l,
                "f_l": f_l,
                "s1": s1,
                "s2": s2,
                "s3": s3,
                "k_str": str(k_dec),
                "ask_slot": ask_slot,
                "x_val": ang_deg,
                "unknown_var": var,
            }

        # aaa_deduce_side
        ang_a, ang_b, ang_c = pick_from_pool(_DISTINCT_SCALENE_ANGLES, NODE_ID, seed, rng, salt=89, occ=occ)
        s1, s2, t1, k_dec, w_dec = pick_from_pool(_AAA_DEDUCE_SIDE_POOL, NODE_ID, seed, rng, salt=97, occ=occ)
        return {
            "sub_variant": sv,
            "deduce_kind": "side",
            "a_l": a_l,
            "b_l": b_l,
            "c_l": c_l,
            "d_l": d_l,
            "e_l": e_l,
            "f_l": f_l,
            "ang_a": ang_a,
            "ang_b": ang_b,
            "ang_c": ang_c,
            "s1": s1,
            "s2": s2,
            "t1_str": str(t1),
            "k_str": str(k_dec),
            "x_val_str": str(w_dec),
            "x_val": float(w_dec),
            "unknown_var": var,
            "require_degree_symbol": False,
            "answer_unit": "cm",
        }

    raise ValueError(f"Unsupported task_id '{task_id}' in {NODE_ID}")


# ---------------------------------------------------------------------------
# Formal Similarity Proof Payload Helpers (KP 2, KP 3, and KP 4F)
# ---------------------------------------------------------------------------


def _build_equiangular_proof_payload(
    params: dict[str, Any],
    rng: random.Random,
    *,
    include_side_deduction: bool = False,
) -> dict[str, Any]:
    """Build two_part_proof StatementReasonSpec for ∠∠∠ proofs (pure 4-row or 5-row with side deduction)."""
    sv = params["sub_variant"]
    a_l, b_l, c_l = params["a_l"], params["b_l"], params["c_l"]
    d_l, e_l, f_l = params["d_l"], params["e_l"], params["f_l"]
    tri1, tri2 = f"{a_l}{b_l}{c_l}", f"{d_l}{e_l}{f_l}"
    vmap = {a_l: d_l, b_l: e_l, c_l: f_l}
    bad_tri2s = _verify_and_build_similarity_distractors(tri1, tri2, vmap)

    if sv == "angle_sum_calc":
        facts = [
            (f"∠{a_l} = ∠{d_l}", f"$\\angle {a_l} = \\angle {d_l}$", "Given", None),
            (
                f"∠{c_l} = ∠{f_l}",
                f"$\\angle {c_l} = \\angle {f_l}$",
                "sum of ∠s in △",
                ["sum of ∠s in △", "3rd ∠ of △"],
            ),
            (
                f"∠{b_l} = ∠{e_l}",
                f"$\\angle {b_l} = \\angle {e_l}$",
                "sum of ∠s in △",
                ["sum of ∠s in △", "3rd ∠ of △"],
            ),
        ]
    else:
        facts = [
            (f"∠{a_l} = ∠{d_l}", f"$\\angle {a_l} = \\angle {d_l}$", "Given", None),
            (f"∠{b_l} = ∠{e_l}", f"$\\angle {b_l} = \\angle {e_l}$", "Given", None),
            (
                f"∠{c_l} = ∠{f_l}",
                f"$\\angle {c_l} = \\angle {f_l}$",
                "sum of ∠s in △",
                ["sum of ∠s in △", "3rd ∠ of △"],
            ),
        ]

    stmt_distractors = [
        f"$\\angle {a_l} = \\angle {e_l}$",
        f"$\\angle {b_l} = \\angle {f_l}$",
        f"$\\angle {c_l} = \\angle {d_l}$",
    ]
    fact_options = [f[1] for f in facts] + stmt_distractors
    rng.shuffle(fact_options)

    concl_canon = f"△{tri1} ||| △{tri2}"
    concl_tex = f"$\\triangle {tri1} \\mid\\mid\\mid \\triangle {tri2}$"
    concl_opts = [concl_tex, *[f"$\\triangle {tri1} \\mid\\mid\\mid \\triangle {bt}$" for bt in bad_tri2s]]
    rng.shuffle(concl_opts)

    required_reasons = ["Given", "sum of ∠s in △", "∠∠∠"]
    if include_side_deduction:
        required_reasons.append("||| △s")
        distractors = ("3rd ∠ of △", "sides in prop.", "AAS")
    else:
        distractors = ("3rd ∠ of △", "sides in prop.", "||| △s", "AAS")
    reason_bank = _build_reason_bank(required_reasons, distractors, rng, min_size=6, max_size=7)

    rows: list[StatementReasonRowPrompt] = [
        StatementReasonRowPrompt(
            row_id="r1",
            part=1,
            statement_prefix_latex=r"$\text{1.}$",
            statement_input_type="select_statement",
            statement_options=list(fact_options),
            statement_placeholder="Select equal angle pair 1",
            require_reason=True,
            accepted_reasons=facts[0][3],
        ),
        StatementReasonRowPrompt(
            row_id="r2",
            part=1,
            statement_prefix_latex=r"$\text{2.}$",
            statement_input_type="select_statement",
            statement_options=list(fact_options),
            statement_placeholder="Select equal angle pair 2",
            require_reason=True,
            accepted_reasons=facts[1][3],
        ),
        StatementReasonRowPrompt(
            row_id="r3",
            part=1,
            statement_prefix_latex=r"$\text{3.}$",
            statement_input_type="select_statement",
            statement_options=list(fact_options),
            statement_placeholder="Select equal angle pair 3",
            require_reason=True,
            accepted_reasons=facts[2][3],
        ),
        StatementReasonRowPrompt(
            row_id="r4",
            part=1,
            statement_prefix_latex=r"$\therefore$",
            statement_input_type="select_statement",
            statement_options=list(concl_opts),
            statement_placeholder="Select similarity conclusion",
            require_reason=True,
        ),
    ]

    canon_rows: list[dict[str, str]] = [
        {"row_id": "r1", "statement": facts[0][0], "reason": facts[0][2]},
        {"row_id": "r2", "statement": facts[1][0], "reason": facts[1][2]},
        {"row_id": "r3", "statement": facts[2][0], "reason": facts[2][2]},
        {"row_id": "r4", "statement": concl_canon, "reason": "∠∠∠"},
    ]

    def _r_tex(r: str) -> str:
        if r == "Given":
            return r"\text{Given}"
        return r"\text{sum of }\angle\text{s in }\triangle"

    steps: list[str] = [
        f"$\\text{{In }} \\triangle {tri1} \\text{{ and }} \\triangle {tri2}:$",
        f"${facts[0][1].strip('$')} \\quad ({_r_tex(facts[0][2])})$",
        f"${facts[1][1].strip('$')} \\quad ({_r_tex(facts[1][2])})$",
        f"${facts[2][1].strip('$')} \\quad ({_r_tex(facts[2][2])})$",
        f"$\\therefore \\triangle {tri1} \\mid\\mid\\mid \\triangle {tri2} \\quad (\\angle\\angle\\angle)$",
    ]

    if include_side_deduction:
        var = params["unknown_var"]
        s1, s2 = int(params["s1"]), int(params["s2"])
        t1 = Decimal(params["t1_str"])
        w_dec = Decimal(params["x_val_str"])
        w_plain = _fmt_sa_plain(w_dec, 1)
        w_tex = _fmt_sa_latex(w_dec, 1)
        t1_tex = _fmt_sa_latex(t1, 1)
        rows.append(
            StatementReasonRowPrompt(
                row_id="r5",
                part=2,
                statement_prefix_latex=f"${var} =$",
                statement_input_type="math_input",
                statement_placeholder="Length in cm",
                unit_suffix="cm",
                require_reason=True,
            )
        )
        canon_rows.append({"row_id": "r5", "statement": w_plain, "reason": "||| △s"})
        steps.extend(
            [
                f"$\\dfrac{{{var}}}{{{s2}}} = \\dfrac{{{t1_tex}}}{{{s1}}} \\quad (\\mid\\mid\\mid \\triangle\\text{{s}})$",
                f"${var} = {w_tex}\\text{{ cm}}$",
            ]
        )

    proof_header_latex = f"In $\\triangle {tri1}$ and $\\triangle {tri2}$:"
    sr_spec = StatementReasonSpec(
        mode="two_part_proof",
        reason_bank=reason_bank,
        rows=rows,
        proof_header_latex=proof_header_latex,
        unordered_proof_groups=[["r1", "r2", "r3"]],
    )

    return {
        "tri1": tri1,
        "tri2": tri2,
        "facts": facts,
        "concl_tex": concl_tex,
        "concl_opts": concl_opts,
        "sr_spec": sr_spec,
        "canon_rows": canon_rows,
        "steps": steps,
    }


def _build_sides_in_prop_proof_payload(
    params: dict[str, Any],
    rng: random.Random,
    *,
    include_angle_deduction: bool = False,
) -> dict[str, Any]:
    """Build two_part_proof StatementReasonSpec for sides in prop. proofs (4-row pure or 5-row with angle deduction)."""
    a_l, b_l, c_l = params["a_l"], params["b_l"], params["c_l"]
    d_l, e_l, f_l = params["d_l"], params["e_l"], params["f_l"]
    tri1, tri2 = f"{a_l}{b_l}{c_l}", f"{d_l}{e_l}{f_l}"
    vmap = {a_l: d_l, b_l: e_l, c_l: f_l}
    bad_tri2s = _verify_and_build_similarity_distractors(tri1, tri2, vmap)

    s1, s2, s3 = int(params["s1"]), int(params["s2"]), int(params["s3"])
    k_dec = Decimal(params["k_str"])
    k_tex = _fmt_sa_latex(k_dec, 1)
    k_plain = _fmt_sa_plain(k_dec, 1)
    t1, t2, t3 = Decimal(s1) * k_dec, Decimal(s2) * k_dec, Decimal(s3) * k_dec

    stmt1 = f"$\\dfrac{{{d_l}{e_l}}}{{{a_l}{b_l}}} = {k_tex}$"
    stmt2 = f"$\\dfrac{{{e_l}{f_l}}}{{{b_l}{c_l}}} = {k_tex}$"
    stmt3 = f"$\\dfrac{{{d_l}{f_l}}}{{{a_l}{c_l}}} = {k_tex}$"

    wrong_k_dec = k_dec + Decimal("1") if k_dec < Decimal("2.5") else k_dec - Decimal("0.5")
    wrong_k_tex = _fmt_sa_latex(wrong_k_dec, 1)
    ratio_options = [
        stmt1,
        stmt2,
        stmt3,
        f"$\\dfrac{{{d_l}{e_l}}}{{{b_l}{c_l}}} = {k_tex}$",
        f"$\\dfrac{{{e_l}{f_l}}}{{{a_l}{c_l}}} = {k_tex}$",
        f"$\\dfrac{{{d_l}{e_l}}}{{{a_l}{b_l}}} = {wrong_k_tex}$",
    ]
    rng.shuffle(ratio_options)

    concl_tex = f"$\\triangle {tri1} \\mid\\mid\\mid \\triangle {tri2}$"
    concl_opts = [concl_tex, *[f"$\\triangle {tri1} \\mid\\mid\\mid \\triangle {bt}$" for bt in bad_tri2s]]
    rng.shuffle(concl_opts)

    required_reasons = ["Given", "sides in prop."]
    if include_angle_deduction:
        required_reasons.append("||| △s")
        distractors = ("∠∠∠", "SSS", "≡ △s", "sum of ∠s in △")
    else:
        distractors = ("∠∠∠", "||| △s", "SSS", "sum of ∠s in △", "≡ △s")
    reason_bank = _build_reason_bank(required_reasons, distractors, rng, min_size=6, max_size=7)

    rows: list[StatementReasonRowPrompt] = [
        StatementReasonRowPrompt(
            row_id="r1",
            part=1,
            statement_prefix_latex=r"$\text{1.}$",
            statement_input_type="select_statement",
            statement_options=list(ratio_options),
            statement_placeholder="Select matching side ratio 1",
            require_reason=True,
        ),
        StatementReasonRowPrompt(
            row_id="r2",
            part=1,
            statement_prefix_latex=r"$\text{2.}$",
            statement_input_type="select_statement",
            statement_options=list(ratio_options),
            statement_placeholder="Select matching side ratio 2",
            require_reason=True,
        ),
        StatementReasonRowPrompt(
            row_id="r3",
            part=1,
            statement_prefix_latex=r"$\text{3.}$",
            statement_input_type="select_statement",
            statement_options=list(ratio_options),
            statement_placeholder="Select matching side ratio 3",
            require_reason=True,
        ),
        StatementReasonRowPrompt(
            row_id="r4",
            part=1,
            statement_prefix_latex=r"$\therefore$",
            statement_input_type="select_statement",
            statement_options=list(concl_opts),
            statement_placeholder="Select similarity conclusion",
            require_reason=True,
        ),
    ]

    canon_rows: list[dict[str, str]] = [
        {"row_id": "r1", "statement": stmt1, "reason": "Given"},
        {"row_id": "r2", "statement": stmt2, "reason": "Given"},
        {"row_id": "r3", "statement": stmt3, "reason": "Given"},
        {"row_id": "r4", "statement": concl_tex, "reason": "sides in prop."},
    ]

    steps: list[str] = [
        f"$\\text{{In }} \\triangle {tri1} \\text{{ and }} \\triangle {tri2}:$",
        f"$\\dfrac{{{d_l}{e_l}}}{{{a_l}{b_l}}} = {k_tex} \\quad (\\text{{Given}})$",
        f"$\\dfrac{{{e_l}{f_l}}}{{{b_l}{c_l}}} = {k_tex} \\quad (\\text{{Given}})$",
        f"$\\dfrac{{{d_l}{f_l}}}{{{a_l}{c_l}}} = {k_tex} \\quad (\\text{{Given}})$",
        f"$\\therefore \\triangle {tri1} \\mid\\mid\\mid \\triangle {tri2} \\quad (\\text{{sides in prop.}})$",
    ]

    ask_slot = int(params["ask_slot"])
    src_v = (a_l, b_l, c_l)[ask_slot]
    dst_v = (d_l, e_l, f_l)[ask_slot]

    if include_angle_deduction:
        ang_deg = int(params["x_val"])
        var = params["unknown_var"]
        rows.append(
            StatementReasonRowPrompt(
                row_id="r5",
                part=2,
                statement_prefix_latex=f"${var} =$",
                statement_input_type="math_input",
                statement_placeholder="Angle with °",
                unit_suffix="°",
                require_reason=True,
            )
        )
        canon_rows.append({"row_id": "r5", "statement": f"{ang_deg}°", "reason": "||| △s"})
        steps.append(f"${var} = {ang_deg}^\\circ \\quad (\\mid\\mid\\mid \\triangle\\text{{s}})$")

    proof_header_latex = f"In $\\triangle {tri1}$ and $\\triangle {tri2}$:"
    sr_spec = StatementReasonSpec(
        mode="two_part_proof",
        reason_bank=reason_bank,
        rows=rows,
        proof_header_latex=proof_header_latex,
        unordered_proof_groups=[["r1", "r2", "r3"]],
    )

    return {
        "tri1": tri1,
        "tri2": tri2,
        "t1": t1,
        "t2": t2,
        "t3": t3,
        "k_dec": k_dec,
        "k_tex": k_tex,
        "k_plain": k_plain,
        "src_v": src_v,
        "dst_v": dst_v,
        "concl_tex": concl_tex,
        "concl_opts": concl_opts,
        "sr_spec": sr_spec,
        "canon_rows": canon_rows,
        "steps": steps,
    }


# ---------------------------------------------------------------------------
# Problem Renderer (All 10 Tasks Across KP 1 – KP 4)
# ---------------------------------------------------------------------------


def _render_problem(
    task_id: str,
    params: dict[str, Any],
    rng: random.Random,
    *,
    seed: int,
) -> dict[str, Any]:
    # --- KP 1A: Testing Similarity & Non-Similar Traps MCQ ---
    if task_id == "similarity_condition_mcq":
        sv = params["sub_variant"]
        a_l, b_l, c_l = params["a_l"], params["b_l"], params["c_l"]
        d_l, e_l, f_l = params["d_l"], params["e_l"], params["f_l"]
        tri1, tri2 = f"{a_l}{b_l}{c_l}", f"{d_l}{e_l}{f_l}"
        ang_a, ang_b, ang_c = int(params["ang_a"]), int(params["ang_b"]), int(params["ang_c"])

        if sv == "aaa_third_angle":
            diagram = _build_paired_triangles_diagram(
                a_l=a_l, b_l=b_l, c_l=c_l, d_l=d_l, e_l=e_l, f_l=f_l,
                seed=seed, ang_a=ang_a, ang_b=ang_b, scale_second=0.78,
                ang_labels={
                    "ang_a": format_sa_angle_label(ang_a, 0),
                    "ang_b": format_sa_angle_label(ang_b, 0),
                    "ang_d": format_sa_angle_label(ang_a, 0),
                    "ang_f": format_sa_angle_label(ang_c, 0),
                },
            )
            prompt = (
                f"In $\\triangle {tri1}$, $\\angle {a_l} = {ang_a}^\\circ$ and $\\angle {b_l} = {ang_b}^\\circ$. "
                f"In $\\triangle {tri2}$, $\\angle {d_l} = {ang_a}^\\circ$ and $\\angle {f_l} = {ang_c}^\\circ$. "
                "Which conclusion is mathematically correct?"
            )
            correct_lbl = _KP1_OPTION_AAA
            distractors = [_KP1_OPTION_ANGLES_FAIL, _KP1_OPTION_PROP, _KP1_OPTION_CONG_SIM]
            steps = [
                f"$\\angle {c_l} = 180^\\circ - {ang_a}^\\circ - {ang_b}^\\circ \\quad (\\text{{sum of }}\\angle\\text{{s in }}\\triangle)$",
                f"$\\angle {c_l} = {ang_c}^\\circ$",
                f"All three pairs of corresponding angles are equal (${ang_a}^\\circ$, ${ang_b}^\\circ$, ${ang_c}^\\circ$).",
                f"$\\therefore \\triangle {tri1} \\mid\\mid\\mid \\triangle {tri2} \\quad (\\angle\\angle\\angle)$",
            ]
            hint1 = (
                f"Use the angle sum of a triangle ($180^\\circ$) to calculate the missing third angle "
                f"$\\angle {c_l}$ in $\\triangle {tri1}$ before comparing all three angles."
            )
            hint2 = f"Find $180^\\circ - {ang_a + ang_b}^\\circ$ and check whether all three angles match."
            misconceptions = {
                _KP1_OPTION_ANGLES_FAIL: "Calculate the missing third angle from $180^\\circ$ before deciding if the angles match.",
                _KP1_OPTION_CONG_SIM: "Equal angles alone guarantee the same shape, not equal side lengths.",
            }

        elif sv == "sides_in_prop":
            s1, s2, s3 = int(params["s1"]), int(params["s2"]), int(params["s3"])
            k_dec = Decimal(params["k_str"])
            t1, t2, t3 = Decimal(s1) * k_dec, Decimal(s2) * k_dec, Decimal(s3) * k_dec
            t1_tx, t2_tx, t3_tx = _fmt_sa_latex(t1, 1), _fmt_sa_latex(t2, 1), _fmt_sa_latex(t3, 1)
            k_tx = _fmt_sa_latex(k_dec, 1)
            diagram = _build_paired_triangles_diagram(
                a_l=a_l, b_l=b_l, c_l=c_l, d_l=d_l, e_l=e_l, f_l=f_l,
                seed=seed, sides_t1=(float(s1), float(s2), float(s3)),
                sides_t2=(float(t1), float(t2), float(t3)),
                seg_labels={
                    "seg_ab": format_sa_length_label(s1, decimal_places=0),
                    "seg_bc": format_sa_length_label(s2, decimal_places=0),
                    "seg_ac": format_sa_length_label(s3, decimal_places=0),
                    "seg_de": format_sa_length_label(t1, decimal_places=1),
                    "seg_ef": format_sa_length_label(t2, decimal_places=1),
                    "seg_df": format_sa_length_label(t3, decimal_places=1),
                },
            )
            prompt = (
                f"Triangle $\\triangle {tri1}$ has sides ${s1}\\text{{ cm}}$, ${s2}\\text{{ cm}}$, and ${s3}\\text{{ cm}}$. "
                f"Triangle $\\triangle {tri2}$ has sides ${t1_tx}\\text{{ cm}}$, ${t2_tx}\\text{{ cm}}$, and ${t3_tx}\\text{{ cm}}$. "
                "Which conclusion is mathematically correct?"
            )
            correct_lbl = _KP1_OPTION_PROP
            distractors = [_KP1_OPTION_ADDITIVE, _KP1_OPTION_THIRD_FAILS, _KP1_OPTION_AAA]
            steps = [
                f"$\\dfrac{{{d_l}{e_l}}}{{{a_l}{b_l}}} = {k_tx}$",
                f"$\\dfrac{{{e_l}{f_l}}}{{{b_l}{c_l}}} = {k_tx}$",
                f"$\\dfrac{{{d_l}{f_l}}}{{{a_l}{c_l}}} = {k_tx}$",
                f"$\\therefore \\triangle {tri1} \\mid\\mid\\mid \\triangle {tri2} \\quad (\\text{{sides in prop.}})$",
            ]
            hint1 = (
                "Sort each triangle's sides from shortest to longest, then divide each matching pair "
                "to check whether all three ratios are equal."
            )
            hint2 = f"Divide ${t1_tx} \\div {s1}$, ${t2_tx} \\div {s2}$, and ${t3_tx} \\div {s3}$."
            misconceptions = {
                _KP1_OPTION_ADDITIVE: "Divide matching sides instead of subtracting — all three ratios equal the same constant scale factor.",
                _KP1_OPTION_AAA: "No angle sizes are given here; check which condition uses the three side lengths.",
            }

        elif sv == "trap_additive":
            s1, s2, s3 = int(params["add_s1"]), int(params["add_s2"]), int(params["add_s3"])
            d_add = int(params["add_d"])
            t1, t2, t3 = s1 + d_add, s2 + d_add, s3 + d_add
            r1 = _fmt_sa_latex(_rhu_dec(Decimal(t1) / Decimal(s1), 2), 2)
            r3 = _fmt_sa_latex(_rhu_dec(Decimal(t3) / Decimal(s3), 2), 2)
            diagram = _build_paired_triangles_diagram(
                a_l=a_l, b_l=b_l, c_l=c_l, d_l=d_l, e_l=e_l, f_l=f_l,
                seed=seed, sides_t1=(float(s1), float(s2), float(s3)),
                sides_t2=(float(t1), float(t2), float(t3)),
                seg_labels={
                    "seg_ab": format_sa_length_label(s1, decimal_places=0),
                    "seg_bc": format_sa_length_label(s2, decimal_places=0),
                    "seg_ac": format_sa_length_label(s3, decimal_places=0),
                    "seg_de": format_sa_length_label(t1, decimal_places=0),
                    "seg_ef": format_sa_length_label(t2, decimal_places=0),
                    "seg_df": format_sa_length_label(t3, decimal_places=0),
                },
            )
            prompt = (
                f"Triangle $\\triangle {tri1}$ has sides ${s1}\\text{{ cm}}$, ${s2}\\text{{ cm}}$, and ${s3}\\text{{ cm}}$. "
                f"Triangle $\\triangle {tri2}$ has sides ${t1}\\text{{ cm}}$, ${t2}\\text{{ cm}}$, and ${t3}\\text{{ cm}}$. "
                "Which conclusion is mathematically correct?"
            )
            correct_lbl = _KP1_OPTION_ADDITIVE
            distractors = [_KP1_OPTION_PROP, _KP1_OPTION_THIRD_FAILS, _KP1_OPTION_CONG_SIM]
            steps = [
                f"Each side increased by adding $+{d_add}\\text{{ cm}}$, not by multiplying by a constant ratio.",
                f"$\\dfrac{{{t1}}}{{{s1}}} \\approx {r1}$ while $\\dfrac{{{t3}}}{{{s3}}} \\approx {r3}$.",
                "All three side ratios differ, so the triangles are not similar.",
            ]
            hint1 = (
                "Sort both triangles' sides from shortest to longest and divide matching pairs — "
                "check whether multiplying or adding produced the second triangle."
            )
            hint2 = f"Compare $\\dfrac{{{t1}}}{{{s1}}}$ with $\\dfrac{{{t3}}}{{{s3}}}$."
            misconceptions = {
                _KP1_OPTION_PROP: f"Adding $+{d_add}\\text{{ cm}}$ to every side does not keep side ratios equal.",
                _KP1_OPTION_THIRD_FAILS: "Check all three ratios — none of the three ratios match here.",
            }

        elif sv == "trap_third_ratio":
            s1, s2, s3 = int(params["th_s1"]), int(params["th_s2"]), int(params["th_s3"])
            k_dec = Decimal(params["th_k_str"])
            t1, t2 = Decimal(s1) * k_dec, Decimal(s2) * k_dec
            t3 = Decimal(params["th_bad3_str"])
            t1_tx, t2_tx, t3_tx = _fmt_sa_latex(t1, 1), _fmt_sa_latex(t2, 1), _fmt_sa_latex(t3, 1)
            k_tx = _fmt_sa_latex(k_dec, 1)
            r3_tx = _fmt_sa_latex(_rhu_dec(t3 / Decimal(s3), 2), 2)
            diagram = _build_paired_triangles_diagram(
                a_l=a_l, b_l=b_l, c_l=c_l, d_l=d_l, e_l=e_l, f_l=f_l,
                seed=seed, sides_t1=(float(s1), float(s2), float(s3)),
                sides_t2=(float(t1), float(t2), float(t3)),
                seg_labels={
                    "seg_ab": format_sa_length_label(s1, decimal_places=0),
                    "seg_bc": format_sa_length_label(s2, decimal_places=0),
                    "seg_ac": format_sa_length_label(s3, decimal_places=0),
                    "seg_de": format_sa_length_label(t1, decimal_places=1),
                    "seg_ef": format_sa_length_label(t2, decimal_places=1),
                    "seg_df": format_sa_length_label(t3, decimal_places=1),
                },
            )
            prompt = (
                f"Triangle $\\triangle {tri1}$ has sides ${s1}\\text{{ cm}}$, ${s2}\\text{{ cm}}$, and ${s3}\\text{{ cm}}$. "
                f"Triangle $\\triangle {tri2}$ has sides ${t1_tx}\\text{{ cm}}$, ${t2_tx}\\text{{ cm}}$, and ${t3_tx}\\text{{ cm}}$. "
                "Which conclusion is mathematically correct?"
            )
            correct_lbl = _KP1_OPTION_THIRD_FAILS
            distractors = [_KP1_OPTION_PROP, _KP1_OPTION_AAA, _KP1_OPTION_CONG_SIM]
            steps = [
                f"$\\dfrac{{{t1_tx}}}{{{s1}}} = {k_tx}$",
                f"$\\dfrac{{{t2_tx}}}{{{s2}}} = {k_tx}$",
                f"$\\dfrac{{{t3_tx}}}{{{s3}}} \\approx {r3_tx} \\neq {k_tx}$",
                "Two ratios match, but the third side ratio differs, so the triangles are not similar.",
            ]
            hint1 = (
                "Sort each triangle's sides from shortest to longest and test all three ratios — "
                "do not stop after checking only the first two pairs."
            )
            hint2 = f"Check the longest side ratio $\\dfrac{{{t3_tx}}}{{{s3}}}$ against $\\dfrac{{{t1_tx}}}{{{s1}}}$."
            misconceptions = {
                _KP1_OPTION_PROP: "Always check the third pair of sides too — all three ratios must be equal.",
                _KP1_OPTION_CONG_SIM: "The corresponding side lengths are not equal.",
            }

        else:  # congruent_and_similar
            s1, s2, s3 = int(params["s1"]), int(params["s2"]), int(params["s3"])
            diagram = _build_paired_triangles_diagram(
                a_l=a_l, b_l=b_l, c_l=c_l, d_l=d_l, e_l=e_l, f_l=f_l,
                seed=seed, sides_t1=(float(s1), float(s2), float(s3)),
                sides_t2=(float(s1), float(s2), float(s3)),
                seg_labels={
                    "seg_ab": format_sa_length_label(s1, decimal_places=0),
                    "seg_bc": format_sa_length_label(s2, decimal_places=0),
                    "seg_ac": format_sa_length_label(s3, decimal_places=0),
                    "seg_de": format_sa_length_label(s1, decimal_places=0),
                    "seg_ef": format_sa_length_label(s2, decimal_places=0),
                    "seg_df": format_sa_length_label(s3, decimal_places=0),
                },
            )
            prompt = (
                f"Triangle $\\triangle {tri1}$ has sides ${s1}\\text{{ cm}}$, ${s2}\\text{{ cm}}$, and ${s3}\\text{{ cm}}$. "
                f"Triangle $\\triangle {tri2}$ also has sides ${s1}\\text{{ cm}}$, ${s2}\\text{{ cm}}$, and ${s3}\\text{{ cm}}$. "
                "Which conclusion is mathematically correct?"
            )
            correct_lbl = _KP1_OPTION_CONG_SIM
            distractors = [_KP1_OPTION_ADDITIVE, _KP1_OPTION_THIRD_FAILS, _KP1_OPTION_ANGLES_FAIL]
            steps = [
                "All three side pairs are equal ($\\text{SSS}$), so the triangles are congruent.",
                "Every side ratio equals $1$, so congruent triangles are always similar too.",
            ]
            hint1 = (
                "Sort both triangles' sides from shortest to longest and divide matching pairs — "
                "what does a scale factor of $1$ tell you about size and shape?"
            )
            hint2 = "When all three corresponding sides are equal, both size and shape match."
            misconceptions = {
                _KP1_OPTION_ADDITIVE: "Each corresponding side ratio equals $1$, so the ratios are equal.",
                _KP1_OPTION_ANGLES_FAIL: "Equal matching sides force equal corresponding angles too.",
            }

        mc_options, correct_opt = build_mc_options(correct_lbl, distractors, rng, wrap_math=False)
        socratic = [
            SocraticStepServerOnly(step_index=0, hint_sa_latex=hint1, expected_sub_answer_exprs=[correct_lbl]),
            SocraticStepServerOnly(step_index=1, hint_sa_latex=hint2, expected_sub_answer_exprs=[correct_lbl]),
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

    # --- KP 1B: Corresponding Vertex Order & Ratio Statement MCQ ---
    if task_id == "similarity_vertex_order_mcq":
        sv = params["sub_variant"]
        a_l, b_l, c_l = params["a_l"], params["b_l"], params["c_l"]
        d_l, e_l, f_l = params["d_l"], params["e_l"], params["f_l"]
        tri1, tri2 = f"{a_l}{b_l}{c_l}", f"{d_l}{e_l}{f_l}"
        vmap = {a_l: d_l, b_l: e_l, c_l: f_l}
        bad_tri2s = _verify_and_build_similarity_distractors(tri1, tri2, vmap)
        ang_a, ang_b, ang_c = int(params["ang_a"]), int(params["ang_b"]), int(params["ang_c"])

        diagram = _build_paired_triangles_diagram(
            a_l=a_l, b_l=b_l, c_l=c_l, d_l=d_l, e_l=e_l, f_l=f_l,
            seed=seed, ang_a=ang_a, ang_b=ang_b, scale_second=0.78,
            ang_labels={
                "ang_a": format_sa_angle_label(ang_a, 0),
                "ang_b": format_sa_angle_label(ang_b, 0),
                "ang_c": format_sa_angle_label(ang_c, 0),
                "ang_d": format_sa_angle_label(ang_a, 0),
                "ang_e": format_sa_angle_label(ang_b, 0),
                "ang_f": format_sa_angle_label(ang_c, 0),
            },
        )
        if sv == "statement":
            correct_lbl = f"$\\triangle {tri1} \\mid\\mid\\mid \\triangle {tri2}$"
            distractors = [f"$\\triangle {tri1} \\mid\\mid\\mid \\triangle {bt}$" for bt in bad_tri2s]
            prompt = (
                f"The two triangles shown are similar ($\\angle {a_l} = \\angle {d_l} = {ang_a}^\\circ$, "
                f"$\\angle {b_l} = \\angle {e_l} = {ang_b}^\\circ$, $\\angle {c_l} = \\angle {f_l} = {ang_c}^\\circ$). "
                f"Choose the exact similarity statement starting with $\\triangle {tri1}$."
            )
            steps = [
                f"Match equal angles: ${a_l} \\leftrightarrow {d_l}$ (${ang_a}^\\circ$) and ${b_l} \\leftrightarrow {e_l}$ (${ang_b}^\\circ$).",
                f"The remaining pair matches: ${c_l} \\leftrightarrow {f_l}$ (${ang_c}^\\circ$).",
                f"$\\therefore \\triangle {tri1} \\mid\\mid\\mid \\triangle {tri2} \\quad (\\angle\\angle\\angle)$",
            ]
            hint1 = (
                f"Match each vertex of $\\triangle {tri1}$ to the vertex in the second triangle with the exact same angle size "
                "— do not match letters alphabetically."
            )
            hint2 = f"Since $\\angle {a_l} = \\angle {d_l}$ and $\\angle {b_l} = \\angle {e_l}$, start the second triangle with ${d_l}{e_l}$."
            misconceptions = {
                distractors[0]: "Check the matching angle sizes at each vertex — do not swap vertices.",
                distractors[1]: "Do not list vertices alphabetically when the second triangle is rotated or reflected.",
            }
        else:
            correct_lbl = f"$\\dfrac{{{a_l}{b_l}}}{{{d_l}{e_l}}} = \\dfrac{{{b_l}{c_l}}}{{{e_l}{f_l}}} = \\dfrac{{{a_l}{c_l}}}{{{d_l}{f_l}}}$"
            d_inv = f"$\\dfrac{{{a_l}{b_l}}}{{{d_l}{e_l}}} = \\dfrac{{{e_l}{f_l}}}{{{b_l}{c_l}}} = \\dfrac{{{a_l}{c_l}}}{{{d_l}{f_l}}}$"
            b0, b1, b2 = bad_tri2s[0][0], bad_tri2s[0][1], bad_tri2s[0][2]
            d_swap1 = f"$\\dfrac{{{a_l}{b_l}}}{{{b0}{b1}}} = \\dfrac{{{b_l}{c_l}}}{{{b1}{b2}}} = \\dfrac{{{a_l}{c_l}}}{{{b0}{b2}}}$"
            c0, c1, c2 = bad_tri2s[1][0], bad_tri2s[1][1], bad_tri2s[1][2]
            d_swap2 = f"$\\dfrac{{{a_l}{b_l}}}{{{c0}{c1}}} = \\dfrac{{{b_l}{c_l}}}{{{c1}{c2}}} = \\dfrac{{{a_l}{c_l}}}{{{c0}{c2}}}$"
            distractors = [d_inv, d_swap1, d_swap2]
            prompt = (
                f"Given $\\triangle {tri1} \\mid\\mid\\mid \\triangle {tri2}$, "
                "choose the exact three-way proportional side ratio statement ($\\mid\\mid\\mid \\triangle\\text{s}$)."
            )
            steps = [
                f"Match vertices: ${a_l} \\leftrightarrow {d_l}$, ${b_l} \\leftrightarrow {e_l}$, ${c_l} \\leftrightarrow {f_l}$.",
                f"$\\dfrac{{{a_l}{b_l}}}{{{d_l}{e_l}}} = \\dfrac{{{b_l}{c_l}}}{{{e_l}{f_l}}} = \\dfrac{{{a_l}{c_l}}}{{{d_l}{f_l}}} \\quad (\\mid\\mid\\mid \\triangle\\text{{s}})$",
            ]
            hint1 = (
                f"Read letter pairs directly from $\\triangle {tri1} \\mid\\mid\\mid \\triangle {tri2}$ (1st-2nd, 2nd-3rd, 1st-3rd) "
                "and keep the same triangle on top in every fraction."
            )
            hint2 = f"Pair ${a_l}{b_l}$ over ${d_l}{e_l}$, ${b_l}{c_l}$ over ${e_l}{f_l}$, and ${a_l}{c_l}$ over ${d_l}{f_l}$."
            misconceptions = {
                d_inv: "Never flip one fraction upside down — keep the same triangle in every numerator.",
                d_swap1: f"Follow the vertex order in $\\triangle {tri1} \\mid\\mid\\mid \\triangle {tri2}$ rather than guessing side pairs.",
            }

        mc_options, correct_opt = build_mc_options(correct_lbl, distractors, rng, wrap_math=False)
        socratic = [
            SocraticStepServerOnly(step_index=0, hint_sa_latex=hint1, expected_sub_answer_exprs=[correct_lbl]),
            SocraticStepServerOnly(step_index=1, hint_sa_latex=hint2, expected_sub_answer_exprs=[correct_lbl]),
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

    # --- KP 2: Formal Equiangular (∠∠∠) Similarity Proof ---
    if task_id == "similarity_equiangular_proof_sr":
        sv = params["sub_variant"]
        a_l, b_l, c_l = params["a_l"], params["b_l"], params["c_l"]
        d_l, e_l, f_l = params["d_l"], params["e_l"], params["f_l"]
        ang_a, ang_b, ang_c = int(params["ang_a"]), int(params["ang_b"]), int(params["ang_c"])
        proof = _build_equiangular_proof_payload(params, rng, include_side_deduction=False)

        if sv == "numeric_direct":
            diagram = _build_paired_triangles_diagram(
                a_l=a_l, b_l=b_l, c_l=c_l, d_l=d_l, e_l=e_l, f_l=f_l,
                seed=seed, ang_a=ang_a, ang_b=ang_b, scale_second=0.78,
                ang_labels={
                    "ang_a": format_sa_angle_label(ang_a, 0),
                    "ang_b": format_sa_angle_label(ang_b, 0),
                    "ang_d": format_sa_angle_label(ang_a, 0),
                    "ang_e": format_sa_angle_label(ang_b, 0),
                },
            )
            prompt = (
                f"In $\\triangle {proof['tri1']}$ and $\\triangle {proof['tri2']}$, "
                f"$\\angle {a_l} = {ang_a}^\\circ$, $\\angle {b_l} = {ang_b}^\\circ$, "
                f"$\\angle {d_l} = {ang_a}^\\circ$, and $\\angle {e_l} = {ang_b}^\\circ$. "
                f"Complete the formal 4-line SA CAPS proof that $\\triangle {proof['tri1']} \\mid\\mid\\mid \\triangle {proof['tri2']}$."
            )
            hint1 = (
                f"Compare $\\triangle {proof['tri1']}$ and $\\triangle {proof['tri2']}$: state the two pairs of "
                "equal given angles first, then state why the remaining third pair of angles must be equal."
            )
        elif sv == "equal_markings":
            diagram = _build_paired_triangles_diagram(
                a_l=a_l, b_l=b_l, c_l=c_l, d_l=d_l, e_l=e_l, f_l=f_l,
                seed=seed, ang_a=ang_a, ang_b=ang_b, scale_second=0.78,
                ang_equal_groups={
                    "ang_a": (1, "eq_a", "dot"),
                    "ang_d": (1, "eq_a", "dot"),
                    "ang_b": (2, "eq_b", "cross"),
                    "ang_e": (2, "eq_b", "cross"),
                },
            )
            prompt = (
                f"In the diagram, $\\angle {a_l} = \\angle {d_l}$ (marked equal) and "
                f"$\\angle {b_l} = \\angle {e_l}$ (marked equal). "
                f"Complete the formal 4-line SA CAPS proof that $\\triangle {proof['tri1']} \\mid\\mid\\mid \\triangle {proof['tri2']}$."
            )
            hint1 = (
                f"Match the equal angle markings on $\\triangle {proof['tri1']}$ and $\\triangle {proof['tri2']}$ "
                "to state the two given equal pairs, then justify why the remaining third pair of angles is equal."
            )
        else:  # angle_sum_calc
            diagram = _build_paired_triangles_diagram(
                a_l=a_l, b_l=b_l, c_l=c_l, d_l=d_l, e_l=e_l, f_l=f_l,
                seed=seed, ang_a=ang_a, ang_b=ang_b, scale_second=0.78,
                ang_labels={
                    "ang_a": format_sa_angle_label(ang_a, 0),
                    "ang_b": format_sa_angle_label(ang_b, 0),
                    "ang_d": format_sa_angle_label(ang_a, 0),
                    "ang_f": format_sa_angle_label(ang_c, 0),
                },
            )
            prompt = (
                f"In $\\triangle {proof['tri1']}$, $\\angle {a_l} = {ang_a}^\\circ$ and $\\angle {b_l} = {ang_b}^\\circ$. "
                f"In $\\triangle {proof['tri2']}$, $\\angle {d_l} = {ang_a}^\\circ$ and $\\angle {f_l} = {ang_c}^\\circ$. "
                f"Use the $180^\\circ$ triangle angle sum to complete the formal 4-line SA CAPS proof that "
                f"$\\triangle {proof['tri1']} \\mid\\mid\\mid \\triangle {proof['tri2']}$."
            )
            hint1 = (
                f"First calculate the missing angle $\\angle {c_l} = 180^\\circ - {ang_a}^\\circ - {ang_b}^\\circ$ "
                f"in $\\triangle {proof['tri1']}$ so you can match all three pairs of corresponding angles."
            )

        canon_json = json.dumps(proof["canon_rows"], ensure_ascii=False)
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex=hint1,
                expected_sub_answer_exprs=[f"{proof['facts'][0][0]} | {proof['facts'][0][2]}"],
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex=(
                    f"List all three pairs of equal corresponding angles (using $\\text{{sum of }}\\angle\\text{{s in }}\\triangle$ "
                    f"for calculated or third angles), then conclude $\\triangle {proof['tri1']} \\mid\\mid\\mid \\triangle {proof['tri2']}$ "
                    "with reason $\\angle\\angle\\angle$."
                ),
                expected_sub_answer_exprs=[canon_json],
            ),
        ]
        concl_distractors = [opt for opt in proof["concl_opts"] if opt != proof["concl_tex"]]
        mc_options, correct_opt = build_mc_options(proof["concl_tex"], concl_distractors, rng, wrap_math=False)
        misconceptions = {
            concl_distractors[0]: "Check the matching angle vertices carefully — do not swap corresponding letters.",
            concl_distractors[1]: "Do not list vertices alphabetically when the second triangle is rotated or reflected.",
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

    # --- KP 3: Formal Proportional Sides (sides in prop.) Proof ---
    if task_id == "similarity_sides_in_prop_proof_sr":
        a_l, b_l, c_l = params["a_l"], params["b_l"], params["c_l"]
        d_l, e_l, f_l = params["d_l"], params["e_l"], params["f_l"]
        s1, s2, s3 = int(params["s1"]), int(params["s2"]), int(params["s3"])
        proof = _build_sides_in_prop_proof_payload(params, rng, include_angle_deduction=False)
        t1, t2, t3 = proof["t1"], proof["t2"], proof["t3"]
        diagram = _build_paired_triangles_diagram(
            a_l=a_l, b_l=b_l, c_l=c_l, d_l=d_l, e_l=e_l, f_l=f_l,
            seed=seed,
            sides_t1=(float(s1), float(s2), float(s3)),
            sides_t2=(float(t1), float(t2), float(t3)),
            seg_labels={
                "seg_ab": format_sa_length_label(s1, decimal_places=0),
                "seg_bc": format_sa_length_label(s2, decimal_places=0),
                "seg_ac": format_sa_length_label(s3, decimal_places=0),
                "seg_de": format_sa_length_label(t1, decimal_places=1),
                "seg_ef": format_sa_length_label(t2, decimal_places=1),
                "seg_df": format_sa_length_label(t3, decimal_places=1),
            },
        )
        t1_tx, t2_tx, t3_tx = _fmt_sa_latex(t1, 1), _fmt_sa_latex(t2, 1), _fmt_sa_latex(t3, 1)
        scale_desc = (
            "an integer scale factor" if params["sub_variant"] == "scale_int" else "a terminating decimal scale factor"
        )
        prompt = (
            f"In $\\triangle {proof['tri1']}$, ${a_l}{b_l} = {s1}\\text{{ cm}}$, ${b_l}{c_l} = {s2}\\text{{ cm}}$, "
            f"and ${a_l}{c_l} = {s3}\\text{{ cm}}$. In $\\triangle {proof['tri2']}$, "
            f"${d_l}{e_l} = {t1_tx}\\text{{ cm}}$, ${e_l}{f_l} = {t2_tx}\\text{{ cm}}$, "
            f"and ${d_l}{f_l} = {t3_tx}\\text{{ cm}}$ (giving {scale_desc}). "
            f"Complete the formal 4-line SA CAPS proof that $\\triangle {proof['tri1']} \\mid\\mid\\mid \\triangle {proof['tri2']}$."
        )
        canon_json = json.dumps(proof["canon_rows"], ensure_ascii=False)
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex=(
                    "Match shortest-to-shortest, middle-to-middle, and longest-to-longest sides to verify "
                    "that all three ratios equal the same constant scale factor ($\\text{Given}$)."
                ),
                expected_sub_answer_exprs=[f"{proof['canon_rows'][0]['statement']} | Given"],
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex=(
                    f"After listing all three equal side ratios ($\\text{{Given}}$), conclude "
                    f"$\\triangle {proof['tri1']} \\mid\\mid\\mid \\triangle {proof['tri2']}$ with reason $\\text{{sides in prop.}}$."
                ),
                expected_sub_answer_exprs=[canon_json],
            ),
        ]
        concl_distractors = [opt for opt in proof["concl_opts"] if opt != proof["concl_tex"]]
        mc_options, correct_opt = build_mc_options(proof["concl_tex"], concl_distractors, rng, wrap_math=False)
        misconceptions = {
            concl_distractors[0]: "Check the matching side order carefully — do not swap vertices in the similarity conclusion.",
            concl_distractors[1]: "Do not list vertices alphabetically when the second triangle is rotated or reflected.",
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

    # --- KP 4A: Direct Angle Deduction (1-step ||| △s) ---
    if task_id == "similarity_direct_angle_sr":
        a_l, b_l, c_l = params["a_l"], params["b_l"], params["c_l"]
        d_l, e_l, f_l = params["d_l"], params["e_l"], params["f_l"]
        tri1, tri2 = f"{a_l}{b_l}{c_l}", f"{d_l}{e_l}{f_l}"
        assert verify_vertex_correspondence(tri1, tri2, {a_l: d_l, b_l: e_l, c_l: f_l})

        ang_a, ang_b = int(params["ang_a"]), int(params["ang_b"])
        x_val = int(params["x_val"])
        distractor_val = int(params["distractor_val"])
        ask_slot = int(params["ask_slot"])
        var = params["unknown_var"]
        src_v = a_l if ask_slot == 0 else b_l
        dst_v = d_l if ask_slot == 0 else e_l
        dst_key = "ang_d" if ask_slot == 0 else "ang_e"

        diagram = _build_paired_triangles_diagram(
            a_l=a_l, b_l=b_l, c_l=c_l, d_l=d_l, e_l=e_l, f_l=f_l,
            seed=seed, ang_a=ang_a, ang_b=ang_b, scale_second=0.76,
            ang_labels={
                "ang_a": format_sa_angle_label(ang_a, 0),
                "ang_b": format_sa_angle_label(ang_b, 0),
                dst_key: var,
            },
            hl_ang=dst_key,
        )
        reason = "||| △s"
        bank = _build_reason_bank(
            [reason],
            ("sum of ∠s in △", "∠∠∠", "sides in prop.", "≡ △s"),
            rng,
            min_size=5,
            max_size=5,
        )
        retry_spec = {
            "min_rows": 1,
            "steps": [
                {
                    "row_id": "s1",
                    "label": "Corresponding Angle Equation & Reason",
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
                    statement_placeholder="Angle with °",
                    unit_suffix="°",
                )
            ],
            accepted_setups=accepted_setups,
            accepted_paths=accepted_setups,
            accepted_reasons=[reason],
            retry_working_spec=retry_spec,
        )
        prompt = (
            f"Given $\\triangle {tri1} \\mid\\mid\\mid \\triangle {tri2}$ with "
            f"$\\angle {a_l} = {ang_a}^\\circ$ and $\\angle {b_l} = {ang_b}^\\circ$, "
            f"find ${var} = \\angle {dst_v}$ (include $^\\circ$) and select the SA CAPS reason."
        )
        steps = [
            f"$\\angle {dst_v} = \\angle {src_v} \\quad (\\mid\\mid\\mid \\triangle\\text{{s}})$",
            f"${var} = {x_val}^\\circ$",
        ]
        mc_options, correct_opt = build_mc_options(
            f"{x_val}^\\circ",
            [
                f"{distractor_val}^\\circ",
                f"{int(params['ang_c'])}^\\circ",
                f"{180 - x_val}^\\circ",
                f"{x_val + 10}^\\circ",
                f"{max(12, x_val - 10)}^\\circ",
            ],
            rng,
            wrap_math=True,
        )
        misconceptions = {
            f"{distractor_val}° | {reason}": (
                f"Check vertex order in $\\triangle {tri1} \\mid\\mid\\mid \\triangle {tri2}$: "
                f"$\\angle {dst_v}$ matches $\\angle {src_v}$."
            ),
            f"{180 - x_val}° | {reason}": (
                "Corresponding angles of similar triangles are equal, not supplementary."
            ),
        }
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex=(
                    f"Use the vertex positions in $\\triangle {tri1} \\mid\\mid\\mid \\triangle {tri2}$ "
                    f"to match ${dst_v}$ to its corresponding vertex in $\\triangle {tri1}$."
                ),
                expected_sub_answer_exprs=[f"∠{dst_v} = ∠{src_v} | {reason}"],
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex=(
                    f"Read the size of $\\angle {src_v}$, include $^\\circ$, and select reason $\\mid\\mid\\mid \\triangle\\text{{s}}$."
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

    # --- KP 4B: Multi-Step Angle-Sum Deduction (||| △s + sum of ∠s in △) ---
    if task_id == "similarity_angle_sum_deduction_sr":
        a_l, b_l, c_l = params["a_l"], params["b_l"], params["c_l"]
        d_l, e_l, f_l = params["d_l"], params["e_l"], params["f_l"]
        tri1, tri2 = f"{a_l}{b_l}{c_l}", f"{d_l}{e_l}{f_l}"
        assert verify_vertex_correspondence(tri1, tri2, {a_l: d_l, b_l: e_l, c_l: f_l})

        alpha, beta = int(params["alpha"]), int(params["beta"])
        sum_ab, x_val = int(params["sum_ab"]), int(params["x_val"])
        var = params["unknown_var"]

        diagram = _build_paired_triangles_diagram(
            a_l=a_l, b_l=b_l, c_l=c_l, d_l=d_l, e_l=e_l, f_l=f_l,
            seed=seed, ang_a=alpha, ang_b=beta, scale_second=0.78,
            ang_labels={
                "ang_a": format_sa_angle_label(alpha, 0),
                "ang_e": format_sa_angle_label(beta, 0),
                "ang_f": var,
            },
            hl_ang="ang_f",
        )
        reason_primary = "sum of ∠s in △"
        reason_alt = "||| △s"
        bank = _build_reason_bank(
            [reason_primary, reason_alt],
            ("ext. ∠ of △", "∠∠∠", "∠s on a str. line"),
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
                    statement_placeholder="Angle with °",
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
            f"Given $\\triangle {tri1} \\mid\\mid\\mid \\triangle {tri2}$ with "
            f"$\\angle {a_l} = {alpha}^\\circ$ and $\\angle {e_l} = {beta}^\\circ$, "
            f"calculate ${var} = \\angle {f_l}$ (include $^\\circ$) and select the SA CAPS reason."
        )
        steps = [
            f"$\\angle {d_l} = {alpha}^\\circ \\quad (\\mid\\mid\\mid \\triangle\\text{{s}})$",
            f"${var} + {alpha}^\\circ + {beta}^\\circ = 180^\\circ \\quad (\\text{{sum of }}\\angle\\text{{s in }}\\triangle)$",
            f"${var} + {sum_ab}^\\circ = 180^\\circ$",
            f"${var} = {x_val}^\\circ$",
        ]
        mc_options, correct_opt = build_mc_options(
            f"{x_val}^\\circ",
            [
                f"{sum_ab}^\\circ",
                f"{180 - alpha}^\\circ",
                f"{180 - beta}^\\circ",
                f"{x_val + 10}^\\circ",
                f"{max(12, x_val - 8)}^\\circ",
                f"{x_val + 16}^\\circ",
            ],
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
                    f"($\\mid\\mid\\mid \\triangle\\text{{s}}$), then sum all three interior angles of $\\triangle {tri2}$ to $180^\\circ$."
                ),
                expected_sub_answer_exprs=[f"{var} + {alpha}° + {beta}° = 180° | {reason_primary}"],
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex=f"Subtract ${sum_ab}^\\circ$ from $180^\\circ$ and include the degree symbol ($^\\circ$).",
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

    # --- KP 4C: Unknown Side in Numerator ---
    if task_id == "similarity_side_numerator_sr":
        a_l, b_l, c_l = params["a_l"], params["b_l"], params["c_l"]
        d_l, e_l, f_l = params["d_l"], params["e_l"], params["f_l"]
        tri1, tri2 = f"{a_l}{b_l}{c_l}", f"{d_l}{e_l}{f_l}"
        assert verify_vertex_correspondence(tri1, tri2, {a_l: d_l, b_l: e_l, c_l: f_l})

        a_val, b_val, c_val = int(params["a_val"]), int(params["b_val"]), int(params["c_val"])
        x_dec = Decimal(params["x_val_str"])
        x_plain = _fmt_sa_plain(x_dec, 1)
        x_tex = _fmt_sa_latex(x_dec, 1)
        var = params["unknown_var"]
        ask_slot = int(params["ask_slot"])
        if ask_slot == 0:
            s_unk, s_a, s_b, s_c = f"{a_l}{b_l}", f"{d_l}{e_l}", f"{b_l}{c_l}", f"{e_l}{f_l}"
            seg_lbls = {
                "seg_ab": f"{var} cm",
                "seg_de": format_sa_length_label(a_val, decimal_places=0),
                "seg_bc": format_sa_length_label(b_val, decimal_places=0),
                "seg_ef": format_sa_length_label(c_val, decimal_places=0),
            }
        else:
            s_unk, s_a, s_b, s_c = f"{b_l}{c_l}", f"{e_l}{f_l}", f"{a_l}{c_l}", f"{d_l}{f_l}"
            seg_lbls = {
                "seg_bc": f"{var} cm",
                "seg_ef": format_sa_length_label(a_val, decimal_places=0),
                "seg_ac": format_sa_length_label(b_val, decimal_places=0),
                "seg_df": format_sa_length_label(c_val, decimal_places=0),
            }

        scale_vis = 0.78 if b_val > c_val else 1.18
        diagram = _build_paired_triangles_diagram(
            a_l=a_l, b_l=b_l, c_l=c_l, d_l=d_l, e_l=e_l, f_l=f_l,
            seed=seed, ang_a=int(params["ang_a"]), ang_b=int(params["ang_b"]),
            scale_second=scale_vis, seg_labels=seg_lbls,
        )
        reason = "||| △s"
        bank = _build_reason_bank(
            [reason],
            ("sides in prop.", "∠∠∠", "≡ △s", "sum of ∠s in △"),
            rng,
            min_size=5,
            max_size=5,
        )
        step1_eq = f"{var}/{a_val} = {b_val}/{c_val}"
        step2_eq = f"{c_val}{var} = {a_val * b_val}"
        retry_spec = {
            "steps": [
                {
                    "row_id": "s1",
                    "label": "Proportional Side Equation & Reason",
                    "equation": step1_eq,
                    "require_equation": True,
                    "require_reason": True,
                    "reason": reason,
                },
                {
                    "row_id": "s2",
                    "label": "Cross-Multiply or Multiply Both Sides",
                    "equation": step2_eq,
                    "require_equation": True,
                    "require_reason": False,
                },
                {
                    "row_id": "s3",
                    "label": "Final Answer (in cm)",
                    "equation": f"{var} = {x_plain}",
                    "require_equation": False,
                    "require_reason": False,
                    "unit_suffix": "cm",
                },
            ]
        }
        accepted_setups = [
            {"equation": f"{var}/{a_val} = {b_val}/{c_val}", "reasons": [reason]},
            {"equation": f"{a_val}/{var} = {c_val}/{b_val}", "reasons": [reason]},
            {"equation": f"{c_val}*{var} = {a_val * b_val}", "reasons": [reason]},
            {"equation": f"{var} = ({a_val}*{b_val})/{c_val}", "reasons": [reason]},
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
            f"Given $\\triangle {tri1} \\mid\\mid\\mid \\triangle {tri2}$ with "
            f"${s_unk} = {var}\\text{{ cm}}$, ${s_a} = {a_val}\\text{{ cm}}$, "
            f"${s_b} = {b_val}\\text{{ cm}}$, and ${s_c} = {c_val}\\text{{ cm}}$, "
            f"calculate ${var}$ (in cm) and select the SA CAPS reason."
        )
        steps = [
            f"$\\dfrac{{{var}}}{{{a_val}}} = \\dfrac{{{b_val}}}{{{c_val}}} \\quad (\\mid\\mid\\mid \\triangle\\text{{s}})$",
            f"${c_val}{var} = {a_val * b_val}$",
            f"${var} = {x_tex}\\text{{ cm}}$",
        ]
        inv_plain = _fmt_sa_plain(Decimal(str(params["inv_trap_val"])), 2)
        add_plain = _fmt_sa_plain(Decimal(str(params["add_trap_val"])), 1)
        inv_tex = inv_plain.replace(",", "{,}")
        add_tex = add_plain.replace(",", "{,}")
        extra_d1 = _fmt_sa_latex(x_dec + Decimal("3"), 1)
        extra_d2 = _fmt_sa_latex(x_dec + Decimal("5"), 1)
        extra_d3 = _fmt_sa_latex(max(Decimal("2"), x_dec - Decimal("2")), 1)
        mc_options, correct_opt = build_mc_options(
            f"{x_tex}\\text{{ cm}}",
            [
                f"{inv_tex}\\text{{ cm}}",
                f"{add_tex}\\text{{ cm}}",
                f"{extra_d1}\\text{{ cm}}",
                f"{extra_d2}\\text{{ cm}}",
                f"{extra_d3}\\text{{ cm}}",
            ],
            rng,
            wrap_math=True,
        )
        misconceptions = {
            f"{inv_plain} | {reason}": (
                f"Do not invert one ratio — keep $\\triangle {tri1}$ sides in both numerators and $\\triangle {tri2}$ sides in both denominators."
            ),
            f"{add_plain} | {reason}": (
                "Similar triangles scale by a constant ratio (multiplication), not by adding the difference between sides."
            ),
        }
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex=(
                    f"Write the matching ratio equation $\\dfrac{{{s_unk}}}{{{s_a}}} = \\dfrac{{{s_b}}}{{{s_c}}}$ "
                    f"with reason $\\mid\\mid\\mid \\triangle\\text{{s}}$, keeping $\\triangle {tri1}$ on top in both fractions."
                ),
                expected_sub_answer_exprs=[f"{step1_eq} | {reason}"],
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex=f"Multiply both sides of $\\dfrac{{{var}}}{{{a_val}}} = \\dfrac{{{b_val}}}{{{c_val}}}$ by ${a_val}$ and simplify.",
                expected_sub_answer_exprs=[f"{x_plain} | {reason}"],
            ),
        ]
        return {
            "prompt": prompt,
            "target_list": [f"{x_plain} | {reason}"],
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

    # --- KP 4D: Unknown Side in Denominator ---
    if task_id == "similarity_side_denominator_sr":
        sv = params["sub_variant"]
        a_l, b_l, c_l = params["a_l"], params["b_l"], params["c_l"]
        d_l, e_l, f_l = params["d_l"], params["e_l"], params["f_l"]
        tri1, tri2 = f"{a_l}{b_l}{c_l}", f"{d_l}{e_l}{f_l}"
        assert verify_vertex_correspondence(tri1, tri2, {a_l: d_l, b_l: e_l, c_l: f_l})

        a_val, b_val, c_val = int(params["a_val"]), int(params["b_val"]), int(params["c_val"])
        x_dec = Decimal(params["x_val_str"])
        dp = 2 if sv == "rounded_2dp" else 1
        x_plain = _fmt_sa_plain(x_dec, dp)
        x_tex = _fmt_sa_latex(x_dec, dp)
        var = params["unknown_var"]
        ask_slot = int(params["ask_slot"])
        if ask_slot == 0:
            s_a, s_unk, s_b, s_c = f"{a_l}{b_l}", f"{d_l}{e_l}", f"{b_l}{c_l}", f"{e_l}{f_l}"
            seg_lbls = {
                "seg_ab": format_sa_length_label(a_val, decimal_places=0),
                "seg_de": f"{var} cm",
                "seg_bc": format_sa_length_label(b_val, decimal_places=0),
                "seg_ef": format_sa_length_label(c_val, decimal_places=0),
            }
        else:
            s_a, s_unk, s_b, s_c = f"{b_l}{c_l}", f"{e_l}{f_l}", f"{a_l}{c_l}", f"{d_l}{f_l}"
            seg_lbls = {
                "seg_bc": format_sa_length_label(a_val, decimal_places=0),
                "seg_ef": f"{var} cm",
                "seg_ac": format_sa_length_label(b_val, decimal_places=0),
                "seg_df": format_sa_length_label(c_val, decimal_places=0),
            }

        scale_vis = 1.18 if c_val > b_val else 0.78
        diagram = _build_paired_triangles_diagram(
            a_l=a_l, b_l=b_l, c_l=c_l, d_l=d_l, e_l=e_l, f_l=f_l,
            seed=seed, ang_a=int(params["ang_a"]), ang_b=int(params["ang_b"]),
            scale_second=scale_vis, seg_labels=seg_lbls,
        )
        reason = "||| △s"
        bank = _build_reason_bank(
            [reason],
            ("sides in prop.", "∠∠∠", "≡ △s", "sum of ∠s in △"),
            rng,
            min_size=5,
            max_size=5,
        )
        step1_eq = f"{a_val}/{var} = {b_val}/{c_val}"
        step2_eq = f"{b_val}{var} = {a_val * c_val}"
        retry_spec = {
            "steps": [
                {
                    "row_id": "s1",
                    "label": "Proportional Side Equation & Reason",
                    "equation": step1_eq,
                    "require_equation": True,
                    "require_reason": True,
                    "reason": reason,
                },
                {
                    "row_id": "s2",
                    "label": "Cross-Multiply to Clear Denominators",
                    "equation": step2_eq,
                    "require_equation": True,
                    "require_reason": False,
                },
                {
                    "row_id": "s3",
                    "label": "Final Answer (in cm)",
                    "equation": f"{var} = {x_plain}",
                    "require_equation": False,
                    "require_reason": False,
                    "unit_suffix": "cm",
                },
            ]
        }
        accepted_setups = [
            {"equation": f"{a_val}/{var} = {b_val}/{c_val}", "reasons": [reason]},
            {"equation": f"{var}/{a_val} = {c_val}/{b_val}", "reasons": [reason]},
            {"equation": f"{b_val}*{var} = {a_val * c_val}", "reasons": [reason]},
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
        round_note = " Round your answer to $2$ decimal places." if sv == "rounded_2dp" else ""
        prompt = (
            f"Given $\\triangle {tri1} \\mid\\mid\\mid \\triangle {tri2}$ with "
            f"${s_a} = {a_val}\\text{{ cm}}$, ${s_unk} = {var}\\text{{ cm}}$, "
            f"${s_b} = {b_val}\\text{{ cm}}$, and ${s_c} = {c_val}\\text{{ cm}}$, "
            f"calculate ${var}$ (in cm) and select the SA CAPS reason.{round_note}"
        )
        final_step = (
            f"${var} \\approx {x_tex}\\text{{ cm}}$"
            if sv == "rounded_2dp"
            else f"${var} = {x_tex}\\text{{ cm}}$"
        )
        steps = [
            f"$\\dfrac{{{a_val}}}{{{var}}} = \\dfrac{{{b_val}}}{{{c_val}}} \\quad (\\mid\\mid\\mid \\triangle\\text{{s}})$",
            f"${b_val}{var} = {a_val * c_val}$",
            f"${var} = \\dfrac{{{a_val * c_val}}}{{{b_val}}}$",
            final_step,
        ]
        inv_plain = _fmt_sa_plain(Decimal(str(params["inv_trap_val"])), 2)
        add_plain = _fmt_sa_plain(Decimal(str(params["add_trap_val"])), 1)
        inv_tex = inv_plain.replace(",", "{,}")
        add_tex = add_plain.replace(",", "{,}")
        extra_d1 = _fmt_sa_latex(x_dec + Decimal("2"), dp)
        extra_d2 = _fmt_sa_latex(x_dec + Decimal("4"), dp)
        extra_d3 = _fmt_sa_latex(max(Decimal("2"), x_dec - Decimal("2")), dp)
        mc_options, correct_opt = build_mc_options(
            f"{x_tex}\\text{{ cm}}",
            [
                f"{inv_tex}\\text{{ cm}}",
                f"{add_tex}\\text{{ cm}}",
                f"{extra_d1}\\text{{ cm}}",
                f"{extra_d2}\\text{{ cm}}",
                f"{extra_d3}\\text{{ cm}}",
            ],
            rng,
            wrap_math=True,
        )
        misconceptions = {
            f"{inv_plain} | {reason}": (
                f"Watch out for the inverted fraction trap: match $\\dfrac{{{s_a}}}{{{s_unk}}} = \\dfrac{{{s_b}}}{{{s_c}}}$."
            ),
            f"{add_plain} | {reason}": (
                "Do not add or subtract the difference between sides — cross-multiply the proportional ratios."
            ),
        }
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex=(
                    f"Set up the proportion $\\dfrac{{{s_a}}}{{{s_unk}}} = \\dfrac{{{s_b}}}{{{s_c}}}$ "
                    f"with reason $\\mid\\mid\\mid \\triangle\\text{{s}}$ so ${var}$ sits in the denominator."
                ),
                expected_sub_answer_exprs=[f"{step1_eq} | {reason}"],
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex=f"Cross-multiply to get ${b_val}{var} = {a_val * c_val}$, then divide both sides by ${b_val}$.",
                expected_sub_answer_exprs=[f"{x_plain} | {reason}"],
            ),
        ]
        return {
            "prompt": prompt,
            "target_list": [f"{x_plain} | {reason}"],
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

    # --- KP 4F: Two-Part Formal Proof + "Hence Deduce" Unknown Angle or Side ---
    if task_id == "similarity_prove_and_deduce_sr":
        sv = params["sub_variant"]
        a_l, b_l, c_l = params["a_l"], params["b_l"], params["c_l"]
        d_l, e_l, f_l = params["d_l"], params["e_l"], params["f_l"]
        var = params["unknown_var"]

        if sv == "sides_in_prop_deduce_angle":
            s1, s2, s3 = int(params["s1"]), int(params["s2"]), int(params["s3"])
            ang_deg = int(params["x_val"])
            ask_slot = int(params["ask_slot"])
            proof = _build_sides_in_prop_proof_payload(params, rng, include_angle_deduction=True)
            t1, t2, t3 = proof["t1"], proof["t2"], proof["t3"]
            src_ang_key = ("ang_a", "ang_b", "ang_c")[ask_slot]
            dst_ang_key = ("ang_d", "ang_e", "ang_f")[ask_slot]
            diagram = _build_paired_triangles_diagram(
                a_l=a_l, b_l=b_l, c_l=c_l, d_l=d_l, e_l=e_l, f_l=f_l,
                seed=seed,
                sides_t1=(float(s1), float(s2), float(s3)),
                sides_t2=(float(t1), float(t2), float(t3)),
                seg_labels={
                    "seg_ab": format_sa_length_label(s1, decimal_places=0),
                    "seg_bc": format_sa_length_label(s2, decimal_places=0),
                    "seg_ac": format_sa_length_label(s3, decimal_places=0),
                    "seg_de": format_sa_length_label(t1, decimal_places=1),
                    "seg_ef": format_sa_length_label(t2, decimal_places=1),
                    "seg_df": format_sa_length_label(t3, decimal_places=1),
                },
                ang_labels={
                    src_ang_key: format_sa_angle_label(ang_deg, 0),
                    dst_ang_key: var,
                },
                hl_ang=dst_ang_key,
            )
            t1_tx, t2_tx, t3_tx = _fmt_sa_latex(t1, 1), _fmt_sa_latex(t2, 1), _fmt_sa_latex(t3, 1)
            prompt = (
                f"In $\\triangle {proof['tri1']}$, ${a_l}{b_l} = {s1}\\text{{ cm}}$, ${b_l}{c_l} = {s2}\\text{{ cm}}$, "
                f"${a_l}{c_l} = {s3}\\text{{ cm}}$, and $\\angle {proof['src_v']} = {ang_deg}^\\circ$. "
                f"In $\\triangle {proof['tri2']}$, ${d_l}{e_l} = {t1_tx}\\text{{ cm}}$, ${e_l}{f_l} = {t2_tx}\\text{{ cm}}$, "
                f"and ${d_l}{f_l} = {t3_tx}\\text{{ cm}}$. "
                f"Part 1: Prove $\\triangle {proof['tri1']} \\mid\\mid\\mid \\triangle {proof['tri2']}$. "
                f"Part 2: Hence deduce ${var} = \\angle {proof['dst_v']}$ (include $^\\circ$) with its SA CAPS reason."
            )
            canon_json = json.dumps(proof["canon_rows"], ensure_ascii=False)
            socratic = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=(
                        "Match shortest-to-shortest, middle-to-middle, and longest-to-longest sides to confirm "
                        "all three ratios equal the same constant scale factor ($\\text{Given}$)."
                    ),
                    expected_sub_answer_exprs=[f"{proof['canon_rows'][0]['statement']} | Given"],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=(
                        f"After concluding $\\triangle {proof['tri1']} \\mid\\mid\\mid \\triangle {proof['tri2']}$ "
                        f"($\\text{{sides in prop.}}$), transfer corresponding angle $\\angle {proof['src_v']}$ to ${var}$ "
                        f"($\\mid\\mid\\mid \\triangle\\text{{s}}$) and include $^\\circ$."
                    ),
                    expected_sub_answer_exprs=[canon_json],
                ),
            ]
            mc_options, correct_opt = build_mc_options(
                f"{ang_deg}^\\circ",
                [
                    f"{180 - ang_deg}^\\circ",
                    f"{ang_deg + 10}^\\circ",
                    f"{max(15, ang_deg - 10)}^\\circ",
                    f"{ang_deg + 18}^\\circ",
                    f"{max(12, ang_deg - 16)}^\\circ",
                ],
                rng,
                wrap_math=True,
            )
            misconceptions = {
                f"{180 - ang_deg}°": "Corresponding angles of similar triangles are equal, not supplementary.",
                f"{ang_deg + 10}°": "Similar triangles keep corresponding angles equal — do not scale angles.",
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

        # aaa_deduce_side
        ang_a, ang_b = int(params["ang_a"]), int(params["ang_b"])
        s1, s2 = int(params["s1"]), int(params["s2"])
        t1 = Decimal(params["t1_str"])
        w_dec = Decimal(params["x_val_str"])
        t1_tx = _fmt_sa_latex(t1, 1)
        w_tex = _fmt_sa_latex(w_dec, 1)
        proof = _build_equiangular_proof_payload(params, rng, include_side_deduction=True)
        diagram = _build_paired_triangles_diagram(
            a_l=a_l, b_l=b_l, c_l=c_l, d_l=d_l, e_l=e_l, f_l=f_l,
            seed=seed, ang_a=ang_a, ang_b=ang_b, scale_second=1.18,
            ang_equal_groups={
                "ang_a": (1, "eq_a", "dot"),
                "ang_d": (1, "eq_a", "dot"),
                "ang_b": (2, "eq_b", "cross"),
                "ang_e": (2, "eq_b", "cross"),
            },
            seg_labels={
                "seg_ab": format_sa_length_label(s1, decimal_places=0),
                "seg_bc": format_sa_length_label(s2, decimal_places=0),
                "seg_de": format_sa_length_label(t1, decimal_places=1),
                "seg_ef": f"{var} cm",
            },
        )
        prompt = (
            f"In $\\triangle {proof['tri1']}$ and $\\triangle {proof['tri2']}$, "
            f"$\\angle {a_l} = \\angle {d_l}$ and $\\angle {b_l} = \\angle {e_l}$ (marked equal), with "
            f"${a_l}{b_l} = {s1}\\text{{ cm}}$, ${b_l}{c_l} = {s2}\\text{{ cm}}$, "
            f"${d_l}{e_l} = {t1_tx}\\text{{ cm}}$, and ${e_l}{f_l} = {var}\\text{{ cm}}$. "
            f"Part 1: Prove $\\triangle {proof['tri1']} \\mid\\mid\\mid \\triangle {proof['tri2']}$. "
            f"Part 2: Hence deduce ${var}$ (in cm) with its SA CAPS reason."
        )
        canon_json = json.dumps(proof["canon_rows"], ensure_ascii=False)
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex=(
                    f"State the two equal marked angle pairs ($\\text{{Given}}$) and the equal third angle pair "
                    f"($\\text{{sum of }}\\angle\\text{{s in }}\\triangle$) to prove $\\triangle {proof['tri1']} \\mid\\mid\\mid \\triangle {proof['tri2']}$."
                ),
                expected_sub_answer_exprs=[f"{proof['facts'][0][0]} | Given"],
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex=(
                    f"After proving similarity ($\\angle\\angle\\angle$), use $\\dfrac{{{var}}}{{{s2}}} = \\dfrac{{{t1_tx}}}{{{s1}}}$ "
                    f"with reason $\\mid\\mid\\mid \\triangle\\text{{s}}$."
                ),
                expected_sub_answer_exprs=[canon_json],
            ),
        ]
        add_d = _fmt_sa_latex(Decimal(s2) + (t1 - Decimal(s1)), 1)
        d1 = _fmt_sa_latex(w_dec + Decimal("3"), 1)
        d2 = _fmt_sa_latex(max(Decimal("2"), w_dec - Decimal("2")), 1)
        d3 = _fmt_sa_latex(w_dec + Decimal("5"), 1)
        mc_options, correct_opt = build_mc_options(
            f"{w_tex}\\text{{ cm}}",
            [f"{add_d}\\text{{ cm}}", f"{d1}\\text{{ cm}}", f"{d2}\\text{{ cm}}", f"{d3}\\text{{ cm}}"],
            rng,
            wrap_math=True,
        )
        misconceptions = {
            _fmt_sa_plain(Decimal(s2) + (t1 - Decimal(s1)), 1): (
                "Similar triangles scale by multiplying by the constant ratio, not by adding the side difference."
            ),
            _fmt_sa_plain(w_dec + Decimal("3"), 1): (
                f"Use the ratio $\\dfrac{{{d_l}{e_l}}}{{{a_l}{b_l}}}$ to scale ${b_l}{c_l}$ cleanly."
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

    # --- KP 4E: Algebraic Linear Side Proportion ---
    a_l, b_l, c_l = params["a_l"], params["b_l"], params["c_l"]
    d_l, e_l, f_l = params["d_l"], params["e_l"], params["f_l"]
    tri1, tri2 = f"{a_l}{b_l}{c_l}", f"{d_l}{e_l}{f_l}"
    assert verify_vertex_correspondence(tri1, tri2, {a_l: d_l, b_l: e_l, c_l: f_l})

    m, c_val = int(params["m"]), int(params["c"])
    a_val, b_val, c_s = int(params["a_val"]), int(params["b_val"]), int(params["c_s"])
    target_len = int(params["target_len"])
    x_val = int(params["x_val"])
    sign_trap = int(params["sign_trap_val"])
    var = params["unknown_var"]
    ask_slot = int(params["ask_slot"])

    expr_plain = f"{var} {_fmt_const_num(c_val)}" if m == 1 else f"{m}{var} {_fmt_const_num(c_val)}"
    expr_tex = expr_plain

    if ask_slot == 0:
        s_alg, s_a, s_b, s_c = f"{a_l}{b_l}", f"{d_l}{e_l}", f"{b_l}{c_l}", f"{e_l}{f_l}"
        seg_lbls = {
            "seg_ab": f"{expr_plain} cm",
            "seg_de": format_sa_length_label(a_val, decimal_places=0),
            "seg_bc": format_sa_length_label(b_val, decimal_places=0),
            "seg_ef": format_sa_length_label(c_s, decimal_places=0),
        }
    else:
        s_alg, s_a, s_b, s_c = f"{b_l}{c_l}", f"{e_l}{f_l}", f"{a_l}{c_l}", f"{d_l}{f_l}"
        seg_lbls = {
            "seg_bc": f"{expr_plain} cm",
            "seg_ef": format_sa_length_label(a_val, decimal_places=0),
            "seg_ac": format_sa_length_label(b_val, decimal_places=0),
            "seg_df": format_sa_length_label(c_s, decimal_places=0),
        }

    scale_vis = 0.78 if b_val > c_s else 1.18
    diagram = _build_paired_triangles_diagram(
        a_l=a_l, b_l=b_l, c_l=c_l, d_l=d_l, e_l=e_l, f_l=f_l,
        seed=seed, ang_a=int(params["ang_a"]), ang_b=int(params["ang_b"]),
        scale_second=scale_vis, seg_labels=seg_lbls,
    )
    reason = "||| △s"
    bank = _build_reason_bank(
        [reason],
        ("sides in prop.", "∠∠∠", "≡ △s", "sum of ∠s in △"),
        rng,
        min_size=5,
        max_size=5,
    )
    step1_eq = f"({expr_plain})/{a_val} = {b_val}/{c_s}"
    step2_eq = f"{expr_plain} = {target_len}"
    retry_steps: list[dict[str, Any]] = [
        {
            "row_id": "s1",
            "label": "Proportional Side Equation & Reason",
            "equation": step1_eq,
            "require_equation": True,
            "require_reason": True,
            "reason": reason,
        },
        {
            "row_id": "s2",
            "label": "Simplify to a Linear Equation",
            "equation": step2_eq,
            "require_equation": True,
            "require_reason": False,
        },
        {
            "row_id": "s3",
            "label": "Final Answer",
            "equation": f"{var} = {x_val}",
            "require_equation": False,
            "require_reason": False,
        },
    ]
    retry_spec = {"steps": retry_steps}
    accepted_setups = [
        {"equation": f"({expr_plain})/{a_val} = {b_val}/{c_s}", "reasons": [reason]},
        {"equation": f"{a_val}/({expr_plain}) = {c_s}/{b_val}", "reasons": [reason]},
        {"equation": f"{c_s}*({expr_plain}) = {a_val * b_val}", "reasons": [reason]},
        {"equation": f"{expr_plain} = {target_len}", "reasons": [reason]},
    ]
    sr_spec = StatementReasonSpec(
        mode="single_step_reason",
        reason_bank=bank,
        rows=[
            StatementReasonRowPrompt(
                row_id="r1",
                statement_prefix_latex=f"${var} =$",
                statement_placeholder=f"Value of {var}",
            )
        ],
        accepted_setups=accepted_setups,
        accepted_paths=accepted_setups,
        accepted_reasons=[reason],
        retry_working_spec=retry_spec,
    )
    prompt = (
        f"Given $\\triangle {tri1} \\mid\\mid\\mid \\triangle {tri2}$ with "
        f"${s_alg} = ({expr_tex})\\text{{ cm}}$, ${s_a} = {a_val}\\text{{ cm}}$, "
        f"${s_b} = {b_val}\\text{{ cm}}$, and ${s_c} = {c_s}\\text{{ cm}}$, "
        f"solve for ${var}$ and select the SA CAPS reason."
    )
    steps = [
        f"$\\dfrac{{{expr_tex}}}{{{a_val}}} = \\dfrac{{{b_val}}}{{{c_s}}} \\quad (\\mid\\mid\\mid \\triangle\\text{{s}})$",
        f"${expr_tex} = {target_len}$",
    ]
    if m > 1:
        steps.append(f"${m}{var} = {target_len - c_val}$")
    steps.append(f"${var} = {x_val}$")

    mc_options, correct_opt = build_mc_options(
        str(x_val),
        [
            str(sign_trap),
            str(target_len),
            str(x_val + 4),
            str(max(1, x_val - 2)),
            str(x_val + 6),
            str(x_val + 9),
        ],
        rng,
        wrap_math=True,
    )
    misconceptions = {
        f"{sign_trap} | {reason}": "Check your sign when moving the constant term across the equals sign.",
        f"{target_len} | {reason}": f"You found ${expr_tex} = {target_len}$; now finish solving for ${var}$.",
    }
    socratic = [
        SocraticStepServerOnly(
            step_index=0,
            hint_sa_latex=(
                f"Set up the matching proportion $\\dfrac{{{s_alg}}}{{{s_a}}} = \\dfrac{{{s_b}}}{{{s_c}}}$ "
                f"with reason $\\mid\\mid\\mid \\triangle\\text{{s}}$."
            ),
            expected_sub_answer_exprs=[f"{step1_eq} | {reason}"],
        ),
        SocraticStepServerOnly(
            step_index=1,
            hint_sa_latex=f"Simplify the proportion to ${expr_tex} = {target_len}$, then solve for ${var}$.",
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


# ---------------------------------------------------------------------------
# Concept-Matched, Spoiler-Free Interactive Worked Examples (All 10 Tasks)
# ---------------------------------------------------------------------------


def _build_worked_example(
    task_id: str,
    we_params: dict[str, Any],
    seed: int,
    spec_title: str,
) -> InteractiveWorkedExample:
    """Build a concept-matched, Rule 10 & Guard 4 compliant worked example with diagram_spec and highlight IDs."""
    # --- KP 1A ---
    if task_id == "similarity_condition_mcq":
        sv = we_params["sub_variant"]
        a_l, b_l, c_l = we_params["a_l"], we_params["b_l"], we_params["c_l"]
        d_l, e_l, f_l = we_params["d_l"], we_params["e_l"], we_params["f_l"]
        tri1, tri2 = f"{a_l}{b_l}{c_l}", f"{d_l}{e_l}{f_l}"
        w_var = we_params["we_var"]

        if sv == "aaa_third_angle":
            ang_a, ang_b, ang_c = int(we_params["ang_a"]), int(we_params["ang_b"]), int(we_params["ang_c"])
            diagram = _build_paired_triangles_diagram(
                a_l=a_l, b_l=b_l, c_l=c_l, d_l=d_l, e_l=e_l, f_l=f_l,
                seed=seed, ang_a=ang_a, ang_b=ang_b, scale_second=0.78,
                ang_labels={
                    "ang_a": format_sa_angle_label(ang_a, 0),
                    "ang_b": format_sa_angle_label(ang_b, 0),
                    "ang_c": w_var,
                    "ang_d": format_sa_angle_label(ang_a, 0),
                    "ang_f": format_sa_angle_label(ang_c, 0),
                },
                hl_ang="ang_c",
            )
            return build_geometry_worked_example(
                rule_summary_sa_latex=_RULE_SUMMARY,
                example_prompt_sa_latex=(
                    f"Test $\\angle\\angle\\angle$ on $\\triangle {tri1}$ ($\\angle {a_l} = {ang_a}^\\circ$, "
                    f"$\\angle {b_l} = {ang_b}^\\circ$) and $\\triangle {tri2}$ ($\\angle {d_l} = {ang_a}^\\circ$, "
                    f"$\\angle {f_l} = {ang_c}^\\circ$) by finding third angle ${w_var} = \\angle {c_l}$."
                ),
                solution_steps=[
                    f"${w_var} + {ang_a}^\\circ + {ang_b}^\\circ = 180^\\circ \\quad (\\text{{sum of }}\\angle\\text{{s in }}\\triangle)$",
                    f"${w_var} = 180 - {ang_a + ang_b}$",
                ],
                step_labels=[
                    "Sum interior angles of the first triangle to 180°",
                    "Subtract the two known angles from 180° to verify the third angle",
                ],
                step_highlight_ids=[["ang_a", "ang_b", "ang_c"], ["ang_c", "ang_f"]],
                faded_step_prompt_latex=f"${w_var} = \\square^\\circ$",
                faded_step_canonical_answer=str(ang_c),
                notebook_title=spec_title,
                diagram_spec=diagram,
            )

        if sv == "sides_in_prop":
            s1, s2, s3 = int(we_params["s1"]), int(we_params["s2"]), int(we_params["s3"])
            k_dec = Decimal(we_params["k_str"])
            t1, t2, t3 = Decimal(s1) * k_dec, Decimal(s2) * k_dec, Decimal(s3) * k_dec
            t1_tx, t2_tx, t3_tx = _fmt_sa_latex(t1, 1), _fmt_sa_latex(t2, 1), _fmt_sa_latex(t3, 1)
            diagram = _build_paired_triangles_diagram(
                a_l=a_l, b_l=b_l, c_l=c_l, d_l=d_l, e_l=e_l, f_l=f_l,
                seed=seed, sides_t1=(float(s1), float(s2), float(s3)),
                sides_t2=(float(t1), float(t2), float(t3)),
                seg_labels={
                    "seg_ab": format_sa_length_label(s1, decimal_places=0),
                    "seg_bc": format_sa_length_label(s2, decimal_places=0),
                    "seg_ac": format_sa_length_label(s3, decimal_places=0),
                    "seg_de": format_sa_length_label(t1, decimal_places=1),
                    "seg_ef": format_sa_length_label(t2, decimal_places=1),
                    "seg_df": format_sa_length_label(t3, decimal_places=1),
                },
            )
            return build_geometry_worked_example(
                rule_summary_sa_latex=_RULE_SUMMARY,
                example_prompt_sa_latex=(
                    f"Test sides in proportion for $\\triangle {tri1}$ (${s1}; {s2}; {s3}\\text{{ cm}}$) "
                    f"and $\\triangle {tri2}$ (${t1_tx}; {t2_tx}; {t3_tx}\\text{{ cm}}$) by finding the constant ratio ${w_var}$."
                ),
                solution_steps=[
                    "Sort both side triples from shortest to longest and pair matching sides.",
                    f"${w_var} = \\dfrac{{{t1_tx}}}{{{s1}}}$",
                ],
                step_labels=[
                    "Sort shortest-to-shortest, middle-to-middle, and longest-to-longest",
                    "Divide the shortest matching pair to compute the scale factor",
                ],
                step_highlight_ids=[["seg_ab", "seg_de", "seg_bc", "seg_ef"], ["seg_ab", "seg_de"]],
                faded_step_prompt_latex=f"${w_var} = \\square$",
                faded_step_canonical_answer=_fmt_sa_plain(k_dec, 1),
                notebook_title=spec_title,
                diagram_spec=diagram,
            )

        if sv == "trap_additive":
            s1, s2, s3 = int(we_params["add_s1"]), int(we_params["add_s2"]), int(we_params["add_s3"])
            d_add = int(we_params["add_d"])
            t1, t2, t3 = s1 + d_add, s2 + d_add, s3 + d_add
            r1 = _rhu_dec(Decimal(t1) / Decimal(s1), 2)
            diagram = _build_paired_triangles_diagram(
                a_l=a_l, b_l=b_l, c_l=c_l, d_l=d_l, e_l=e_l, f_l=f_l,
                seed=seed, sides_t1=(float(s1), float(s2), float(s3)),
                sides_t2=(float(t1), float(t2), float(t3)),
                seg_labels={
                    "seg_ab": format_sa_length_label(s1, decimal_places=0),
                    "seg_bc": format_sa_length_label(s2, decimal_places=0),
                    "seg_ac": format_sa_length_label(s3, decimal_places=0),
                    "seg_de": format_sa_length_label(t1, decimal_places=0),
                    "seg_ef": format_sa_length_label(t2, decimal_places=0),
                    "seg_df": format_sa_length_label(t3, decimal_places=0),
                },
            )
            return build_geometry_worked_example(
                rule_summary_sa_latex=_RULE_SUMMARY,
                example_prompt_sa_latex=(
                    f"Triangle $\\triangle {tri2}$ (${t1}; {t2}; {t3}\\text{{ cm}}$) adds $+{d_add}\\text{{ cm}}$ "
                    f"to each side of $\\triangle {tri1}$ (${s1}; {s2}; {s3}\\text{{ cm}}$). "
                    f"Compute the shortest-side ratio ${w_var}$ (to $2$ decimal places) to spot why ratios differ."
                ),
                solution_steps=[
                    f"Adding $+{d_add}\\text{{ cm}}$ changes each ratio differently, so the triangles are not similar.",
                    f"${w_var} = \\dfrac{{{t1}}}{{{s1}}}$",
                ],
                step_labels=[
                    "Recognise the additive shift breaks equal proportionality",
                    "Divide the shortest side pair to inspect the first ratio",
                ],
                step_highlight_ids=[["seg_ab", "seg_de", "seg_ac", "seg_df"], ["seg_ab", "seg_de"]],
                faded_step_prompt_latex=f"${w_var} = \\square$",
                faded_step_canonical_answer=_fmt_sa_plain(r1, 2),
                notebook_title=spec_title,
                diagram_spec=diagram,
            )

        if sv == "trap_third_ratio":
            s1, s2, s3 = int(we_params["th_s1"]), int(we_params["th_s2"]), int(we_params["th_s3"])
            k_dec = Decimal(we_params["th_k_str"])
            t1, t2 = Decimal(s1) * k_dec, Decimal(s2) * k_dec
            t3 = Decimal(we_params["th_bad3_str"])
            t1_tx, t2_tx, t3_tx = _fmt_sa_latex(t1, 1), _fmt_sa_latex(t2, 1), _fmt_sa_latex(t3, 1)
            expected_t3 = Decimal(s3) * k_dec
            diagram = _build_paired_triangles_diagram(
                a_l=a_l, b_l=b_l, c_l=c_l, d_l=d_l, e_l=e_l, f_l=f_l,
                seed=seed, sides_t1=(float(s1), float(s2), float(s3)),
                sides_t2=(float(t1), float(t2), float(t3)),
                seg_labels={
                    "seg_ab": format_sa_length_label(s1, decimal_places=0),
                    "seg_bc": format_sa_length_label(s2, decimal_places=0),
                    "seg_ac": format_sa_length_label(s3, decimal_places=0),
                    "seg_de": format_sa_length_label(t1, decimal_places=1),
                    "seg_ef": format_sa_length_label(t2, decimal_places=1),
                    "seg_df": format_sa_length_label(t3, decimal_places=1),
                },
            )
            return build_geometry_worked_example(
                rule_summary_sa_latex=_RULE_SUMMARY,
                example_prompt_sa_latex=(
                    f"In $\\triangle {tri1}$ (${s1}; {s2}; {s3}\\text{{ cm}}$) and $\\triangle {tri2}$ "
                    f"(${t1_tx}; {t2_tx}; {t3_tx}\\text{{ cm}}$), the first two ratios equal ${_fmt_sa_latex(k_dec, 1)}$. "
                    f"Find the longest side ${w_var}$ that $\\triangle {tri2}$ would need for similarity."
                ),
                solution_steps=[
                    f"The first two ratios equal ${_fmt_sa_latex(k_dec, 1)}$, while ${t3_tx} \\div {s3}$ does not match.",
                    f"${w_var} = {s3} \\times {_fmt_sa_latex(k_dec, 1)}$",
                ],
                step_labels=[
                    "Check all three ratios so a broken third ratio is never missed",
                    "Multiply the longest side of triangle 1 by the scale factor",
                ],
                step_highlight_ids=[["seg_ab", "seg_de", "seg_bc", "seg_ef"], ["seg_ac", "seg_df"]],
                faded_step_prompt_latex=f"${w_var} = \\square$",
                faded_step_canonical_answer=_fmt_sa_plain(expected_t3, 1),
                notebook_title=spec_title,
                diagram_spec=diagram,
            )

        # congruent_and_similar
        s1, s2, s3 = int(we_params["s1"]), int(we_params["s2"]), int(we_params["s3"])
        diagram = _build_paired_triangles_diagram(
            a_l=a_l, b_l=b_l, c_l=c_l, d_l=d_l, e_l=e_l, f_l=f_l,
            seed=seed, sides_t1=(float(s1), float(s2), float(s3)),
            sides_t2=(float(s1), float(s2), float(s3)),
            seg_labels={
                "seg_ab": format_sa_length_label(s1, decimal_places=0),
                "seg_bc": format_sa_length_label(s2, decimal_places=0),
                "seg_ac": format_sa_length_label(s3, decimal_places=0),
                "seg_de": format_sa_length_label(s1, decimal_places=0),
                "seg_ef": format_sa_length_label(s2, decimal_places=0),
                "seg_df": format_sa_length_label(s3, decimal_places=0),
            },
        )
        return build_geometry_worked_example(
            rule_summary_sa_latex=_RULE_SUMMARY,
            example_prompt_sa_latex=(
                f"Both $\\triangle {tri1}$ and $\\triangle {tri2}$ have sides ${s1}\\text{{ cm}}$, ${s2}\\text{{ cm}}$, "
                f"and ${s3}\\text{{ cm}}$ (scale factor $1$: both congruent and similar). Find the common perimeter ${w_var}$."
            ),
            solution_steps=[
                "Equal corresponding sides give a scale factor of $1$, so the triangles are both congruent and similar.",
                f"${w_var} = {s1} + {s2} + {s3}$",
            ],
            step_labels=[
                "Confirm congruent triangles are always similar with scale factor 1",
                "Add the three side lengths to find the shared perimeter",
            ],
            step_highlight_ids=[["seg_ab", "seg_de", "seg_bc", "seg_ef"], ["seg_ab", "seg_bc", "seg_ac"]],
            faded_step_prompt_latex=f"${w_var} = \\square$",
            faded_step_canonical_answer=str(s1 + s2 + s3),
            notebook_title=spec_title,
            diagram_spec=diagram,
        )

    # --- KP 1B: Vertex Order & Ratio Statement MCQ ---
    if task_id == "similarity_vertex_order_mcq":
        a_l, b_l, c_l = we_params["a_l"], we_params["b_l"], we_params["c_l"]
        d_l, e_l, f_l = we_params["d_l"], we_params["e_l"], we_params["f_l"]
        tri1, tri2 = f"{a_l}{b_l}{c_l}", f"{d_l}{e_l}{f_l}"
        ang_a, ang_b, ang_c = int(we_params["ang_a"]), int(we_params["ang_b"]), int(we_params["ang_c"])
        w_var = we_params["we_var"]
        diagram = _build_paired_triangles_diagram(
            a_l=a_l, b_l=b_l, c_l=c_l, d_l=d_l, e_l=e_l, f_l=f_l,
            seed=seed, ang_a=ang_a, ang_b=ang_b, scale_second=0.78,
            ang_labels={
                "ang_a": format_sa_angle_label(ang_a, 0),
                "ang_b": format_sa_angle_label(ang_b, 0),
                "ang_d": format_sa_angle_label(ang_a, 0),
                "ang_e": format_sa_angle_label(ang_b, 0),
                "ang_f": w_var,
            },
            hl_ang="ang_f",
        )
        return build_geometry_worked_example(
            rule_summary_sa_latex=_RULE_SUMMARY,
            example_prompt_sa_latex=(
                f"Match equal angles on $\\triangle {tri1}$ and $\\triangle {tri2}$ "
                f"($\\angle {a_l} = \\angle {d_l} = {ang_a}^\\circ$, $\\angle {b_l} = \\angle {e_l} = {ang_b}^\\circ$) "
                f"to confirm $\\triangle {tri1} \\mid\\mid\\mid \\triangle {tri2}$, and find ${w_var} = \\angle {f_l}$."
            ),
            solution_steps=[
                f"Matching equal angles gives $\\triangle {tri1} \\mid\\mid\\mid \\triangle {tri2}$ ($\\angle\\angle\\angle$).",
                f"${w_var} = 180 - {ang_a + ang_b}$",
            ],
            step_labels=[
                "Order vertices by equal angles and pair corresponding sides",
                "Use sum of angles in a triangle to find the third matching angle",
            ],
            step_highlight_ids=[[a_l, d_l, b_l, e_l], ["ang_f", c_l, f_l]],
            faded_step_prompt_latex=f"${w_var} = \\square^\\circ$",
            faded_step_canonical_answer=str(ang_c),
            notebook_title=spec_title,
            diagram_spec=diagram,
        )

    # --- KP 2: Formal Equiangular (∠∠∠) Proof ---
    if task_id == "similarity_equiangular_proof_sr":
        sv = we_params["sub_variant"]
        a_l, b_l, c_l = we_params["a_l"], we_params["b_l"], we_params["c_l"]
        d_l, e_l, f_l = we_params["d_l"], we_params["e_l"], we_params["f_l"]
        ang_a, ang_b, ang_c = int(we_params["ang_a"]), int(we_params["ang_b"]), int(we_params["ang_c"])
        w_var = we_params["we_var"]
        rng_we = random.Random(seed * 31 + 17)
        proof = _build_equiangular_proof_payload(we_params, rng_we, include_side_deduction=False)
        hl_intro = [a_l, b_l, c_l, d_l, e_l, f_l]

        if sv == "equal_markings":
            off = 4
            diagram = _build_paired_triangles_diagram(
                a_l=a_l, b_l=b_l, c_l=c_l, d_l=d_l, e_l=e_l, f_l=f_l,
                seed=seed, ang_a=ang_a, ang_b=ang_b, scale_second=0.78,
                ang_equal_groups={
                    "ang_a": (1, "eq_a", "dot"),
                    "ang_d": (1, "eq_a", "dot"),
                    "ang_b": (2, "eq_b", "cross"),
                    "ang_e": (2, "eq_b", "cross"),
                },
                ang_labels={
                    "ang_c": format_sa_angle_label(ang_c, 0),
                    "ang_f": f"{w_var} + {off}°",
                },
                hl_ang="ang_f",
            )
            ex_prompt = (
                f"Model a formal $\\angle\\angle\\angle$ proof that "
                f"$\\triangle {proof['tri1']} \\mid\\mid\\mid \\triangle {proof['tri2']}$ from the equal angle markings, "
                f"then find ${w_var}$ given $\\angle {c_l} = {ang_c}^\\circ$ and $\\angle {f_l} = {w_var} + {off}^\\circ$."
            )
            ded_steps = [
                f"${w_var} + {off}^\\circ = {ang_c}^\\circ \\quad (\\mid\\mid\\mid \\triangle\\text{{s}})$",
                f"${w_var} = {ang_c} - {off}$",
            ]
            ded_labels = [
                "Equate corresponding third angles from the proven similarity",
                f"Subtract {off}° from {ang_c}° to find {w_var}",
            ]
            hl_steps = [
                hl_intro,
                ["ang_a", "ang_d"],
                ["ang_b", "ang_e"],
                ["ang_c", "ang_f"],
                hl_intro,
                ["ang_c", "ang_f"],
                ["ang_f"],
            ]
            faded_ans = str(ang_c - off)
        elif sv == "angle_sum_calc":
            diagram = _build_paired_triangles_diagram(
                a_l=a_l, b_l=b_l, c_l=c_l, d_l=d_l, e_l=e_l, f_l=f_l,
                seed=seed, ang_a=ang_a, ang_b=ang_b, scale_second=0.78,
                ang_labels={
                    "ang_a": format_sa_angle_label(ang_a, 0),
                    "ang_b": format_sa_angle_label(ang_b, 0),
                    "ang_d": format_sa_angle_label(ang_a, 0),
                    "ang_f": format_sa_angle_label(ang_c, 0),
                    "ang_e": w_var,
                },
                hl_ang="ang_e",
            )
            ex_prompt = (
                f"Model a formal $\\angle\\angle\\angle$ proof for $\\triangle {proof['tri1']}$ "
                f"($\\angle {a_l} = {ang_a}^\\circ$, $\\angle {b_l} = {ang_b}^\\circ$) and $\\triangle {proof['tri2']}$ "
                f"($\\angle {d_l} = {ang_a}^\\circ$, $\\angle {f_l} = {ang_c}^\\circ$), and find ${w_var} = \\angle {e_l}$."
            )
            ded_steps = [
                f"${w_var} + {ang_a}^\\circ + {ang_c}^\\circ = 180^\\circ \\quad (\\text{{sum of }}\\angle\\text{{s in }}\\triangle)$",
                f"${w_var} = 180 - {ang_a + ang_c}$",
            ]
            ded_labels = [
                f"Sum the interior angles of triangle {proof['tri2']} to 180°",
                f"Subtract {ang_a + ang_c}° from 180° to find {w_var}",
            ]
            hl_steps = [
                hl_intro,
                ["ang_a", "ang_d"],
                ["ang_f", c_l],
                ["ang_b", "ang_e"],
                hl_intro,
                ["ang_d", "ang_e", "ang_f"],
                ["ang_e"],
            ]
            faded_ans = str(ang_b)
        else:  # numeric_direct
            diagram = _build_paired_triangles_diagram(
                a_l=a_l, b_l=b_l, c_l=c_l, d_l=d_l, e_l=e_l, f_l=f_l,
                seed=seed, ang_a=ang_a, ang_b=ang_b, scale_second=0.78,
                ang_labels={
                    "ang_a": format_sa_angle_label(ang_a, 0),
                    "ang_b": format_sa_angle_label(ang_b, 0),
                    "ang_d": format_sa_angle_label(ang_a, 0),
                    "ang_e": format_sa_angle_label(ang_b, 0),
                    "ang_f": w_var,
                },
                hl_ang="ang_f",
            )
            ex_prompt = (
                f"Model a formal $\\angle\\angle\\angle$ proof for $\\triangle {proof['tri1']}$ and "
                f"$\\triangle {proof['tri2']}$ ($\\angle {a_l} = \\angle {d_l} = {ang_a}^\\circ$, "
                f"$\\angle {b_l} = \\angle {e_l} = {ang_b}^\\circ$), and find ${w_var} = \\angle {f_l}$."
            )
            ded_steps = [
                f"${w_var} + {ang_a}^\\circ + {ang_b}^\\circ = 180^\\circ \\quad (\\text{{sum of }}\\angle\\text{{s in }}\\triangle)$",
                f"${w_var} = 180 - {ang_a + ang_b}$",
            ]
            ded_labels = [
                f"Sum the interior angles of triangle {proof['tri2']} to 180°",
                f"Subtract {ang_a + ang_b}° from 180° to find {w_var}",
            ]
            hl_steps = [
                hl_intro,
                ["ang_a", "ang_d"],
                ["ang_b", "ang_e"],
                ["ang_f", c_l],
                hl_intro,
                ["ang_d", "ang_e", "ang_f"],
                ["ang_f"],
            ]
            faded_ans = str(ang_c)

        return build_geometry_worked_example(
            rule_summary_sa_latex=_RULE_SUMMARY,
            example_prompt_sa_latex=ex_prompt,
            solution_steps=[
                proof["steps"][0],
                proof["steps"][1],
                proof["steps"][2],
                proof["steps"][3],
                proof["steps"][4],
                *ded_steps,
            ],
            step_labels=[
                _PROOF_HEADER_EXPLANATION,
                "State the first pair of equal corresponding angles with reason",
                "State the second pair of equal corresponding angles with reason",
                "State the third pair of equal angles using sum of angles in a triangle",
                "Conclude similarity in exact corresponding vertex order (∠∠∠)",
                *ded_labels,
            ],
            step_highlight_ids=hl_steps,
            faded_step_prompt_latex=f"${w_var} = \\square^\\circ$",
            faded_step_canonical_answer=faded_ans,
            notebook_title=spec_title,
            diagram_spec=diagram,
        )

    # --- KP 3: Formal Proportional Sides (sides in prop.) Proof ---
    if task_id == "similarity_sides_in_prop_proof_sr":
        a_l, b_l, c_l = we_params["a_l"], we_params["b_l"], we_params["c_l"]
        d_l, e_l, f_l = we_params["d_l"], we_params["e_l"], we_params["f_l"]
        s1, s2, s3 = int(we_params["s1"]), int(we_params["s2"]), int(we_params["s3"])
        ang_deg = int(we_params["we_ang_deg"])
        ask_slot = int(we_params["ask_slot"])
        var = we_params["we_var"]
        we_off = 4
        given_tot = ang_deg + we_off
        rng_we = random.Random(seed * 31 + 13)
        proof = _build_sides_in_prop_proof_payload(we_params, rng_we, include_angle_deduction=False)
        src_ang_key = ("ang_a", "ang_b", "ang_c")[ask_slot]
        dst_ang_key = ("ang_d", "ang_e", "ang_f")[ask_slot]
        hl_intro = [a_l, b_l, c_l, d_l, e_l, f_l]
        diagram = _build_paired_triangles_diagram(
            a_l=a_l, b_l=b_l, c_l=c_l, d_l=d_l, e_l=e_l, f_l=f_l,
            seed=seed,
            sides_t1=(float(s1), float(s2), float(s3)),
            sides_t2=(float(proof["t1"]), float(proof["t2"]), float(proof["t3"])),
            seg_labels={
                "seg_ab": format_sa_length_label(s1, decimal_places=0),
                "seg_bc": format_sa_length_label(s2, decimal_places=0),
                "seg_ac": format_sa_length_label(s3, decimal_places=0),
                "seg_de": format_sa_length_label(proof["t1"], decimal_places=1),
                "seg_ef": format_sa_length_label(proof["t2"], decimal_places=1),
                "seg_df": format_sa_length_label(proof["t3"], decimal_places=1),
            },
            ang_labels={
                src_ang_key: format_sa_angle_label(given_tot, 0),
                dst_ang_key: f"{var} + {we_off}°",
            },
            hl_ang=dst_ang_key,
        )
        return build_geometry_worked_example(
            rule_summary_sa_latex=_RULE_SUMMARY,
            example_prompt_sa_latex=(
                f"Model a formal $\\text{{sides in prop.}}$ proof that "
                f"$\\triangle {proof['tri1']} \\mid\\mid\\mid \\triangle {proof['tri2']}$, "
                f"then find ${var}$ given $\\angle {proof['src_v']} = {given_tot}^\\circ$ "
                f"and $\\angle {proof['dst_v']} = {var} + {we_off}^\\circ$."
            ),
            solution_steps=[
                proof["steps"][0],
                proof["steps"][1],
                proof["steps"][2],
                proof["steps"][3],
                proof["steps"][4],
                f"${var} + {we_off}^\\circ = {given_tot}^\\circ \\quad (\\mid\\mid\\mid \\triangle\\text{{s}})$",
                f"${var} = {given_tot} - {we_off}$",
            ],
            step_labels=[
                _PROOF_HEADER_EXPLANATION,
                "Verify the ratio of the shortest corresponding sides",
                "Verify the ratio of the middle corresponding sides",
                "Verify the ratio of the longest corresponding sides",
                "Conclude similarity in exact corresponding vertex order",
                "Equate corresponding angles of similar triangles",
                f"Subtract {we_off}° from {given_tot}° to find {var}",
            ],
            step_highlight_ids=[
                hl_intro,
                ["seg_ab", "seg_de"],
                ["seg_bc", "seg_ef"],
                ["seg_ac", "seg_df"],
                hl_intro,
                [src_ang_key, dst_ang_key],
                [dst_ang_key],
            ],
            faded_step_prompt_latex=f"${var} = \\square^\\circ$",
            faded_step_canonical_answer=str(ang_deg),
            notebook_title=spec_title,
            diagram_spec=diagram,
        )

    # --- KP 4A: Direct Angle Deduction ---
    if task_id == "similarity_direct_angle_sr":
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

        diagram = _build_paired_triangles_diagram(
            a_l=a_l, b_l=b_l, c_l=c_l, d_l=d_l, e_l=e_l, f_l=f_l,
            seed=seed, ang_a=ang_a, ang_b=ang_b, scale_second=0.76,
            ang_labels={
                "ang_a": format_sa_angle_label(disp_a, 0),
                "ang_b": format_sa_angle_label(disp_b, 0),
                dst_key: f"{var} + {we_off}°",
            },
            hl_ang=dst_key,
        )
        return build_geometry_worked_example(
            rule_summary_sa_latex=_RULE_SUMMARY,
            example_prompt_sa_latex=(
                f"Given $\\triangle {tri1} \\mid\\mid\\mid \\triangle {tri2}$ with $\\angle {a_l} = {disp_a}^\\circ$, "
                f"$\\angle {b_l} = {disp_b}^\\circ$, and $\\angle {dst_v} = {var} + {we_off}^\\circ$, find ${var}$."
            ),
            solution_steps=[
                f"${var} + {we_off}^\\circ = {given_tot}^\\circ \\quad (\\mid\\mid\\mid \\triangle\\text{{s}})$",
                f"${var} = {given_tot} - {we_off}$",
            ],
            step_labels=[
                f"Match corresponding angles at {dst_v} and {src_v} using similar triangles",
                f"Subtract {we_off}° from {given_tot}° to find {var}",
            ],
            step_highlight_ids=[[src_key, dst_key], [dst_key]],
            faded_step_prompt_latex=f"${var} = \\square^\\circ$",
            faded_step_canonical_answer=str(x_val),
            notebook_title=spec_title,
            diagram_spec=diagram,
        )

    # --- KP 4B: Multi-Step Angle-Sum Deduction ---
    if task_id == "similarity_angle_sum_deduction_sr":
        a_l, b_l, c_l = we_params["a_l"], we_params["b_l"], we_params["c_l"]
        d_l, e_l, f_l = we_params["d_l"], we_params["e_l"], we_params["f_l"]
        tri1, tri2 = f"{a_l}{b_l}{c_l}", f"{d_l}{e_l}{f_l}"
        alpha, beta = int(we_params["alpha"]), int(we_params["beta"])
        sum_ab, x_val = int(we_params["sum_ab"]), int(we_params["x_val"])
        var = we_params["unknown_var"]
        diagram = _build_paired_triangles_diagram(
            a_l=a_l, b_l=b_l, c_l=c_l, d_l=d_l, e_l=e_l, f_l=f_l,
            seed=seed, ang_a=alpha, ang_b=beta, scale_second=0.78,
            ang_labels={
                "ang_a": format_sa_angle_label(alpha, 0),
                "ang_e": format_sa_angle_label(beta, 0),
                "ang_f": var,
            },
            hl_ang="ang_f",
        )
        return build_geometry_worked_example(
            rule_summary_sa_latex=_RULE_SUMMARY,
            example_prompt_sa_latex=(
                f"In similar triangles $\\triangle {tri1} \\mid\\mid\\mid \\triangle {tri2}$, "
                f"$\\angle {a_l} = {alpha}^\\circ$ and $\\angle {e_l} = {beta}^\\circ$. Find ${var} = \\angle {f_l}$."
            ),
            solution_steps=[
                f"$\\angle {d_l} = {alpha}^\\circ \\quad (\\mid\\mid\\mid \\triangle\\text{{s}})$",
                f"${var} + {alpha}^\\circ + {beta}^\\circ = 180^\\circ \\quad (\\text{{sum of }}\\angle\\text{{s in }}\\triangle)$",
                f"${var} = 180 - {sum_ab}$",
            ],
            step_labels=[
                "Transfer corresponding angle from the first similar triangle",
                "Sum the three interior angles of the second triangle to 180°",
                "Subtract the sum of the two known angles from 180°",
            ],
            step_highlight_ids=[["ang_a", d_l], ["ang_e", "ang_f", d_l], ["ang_f"]],
            faded_step_prompt_latex=f"${var} = \\square^\\circ$",
            faded_step_canonical_answer=str(x_val),
            notebook_title=spec_title,
            diagram_spec=diagram,
        )

    # --- KP 4C: Unknown Side in Numerator ---
    if task_id == "similarity_side_numerator_sr":
        a_l, b_l, c_l = we_params["a_l"], we_params["b_l"], we_params["c_l"]
        d_l, e_l, f_l = we_params["d_l"], we_params["e_l"], we_params["f_l"]
        tri1, tri2 = f"{a_l}{b_l}{c_l}", f"{d_l}{e_l}{f_l}"
        a_val, b_val, c_val = int(we_params["a_val"]), int(we_params["b_val"]), int(we_params["c_val"])
        x_dec = Decimal(we_params["x_val_str"])
        x_plain = _fmt_sa_plain(x_dec, 1)
        var = we_params["unknown_var"]
        diagram = _build_paired_triangles_diagram(
            a_l=a_l, b_l=b_l, c_l=c_l, d_l=d_l, e_l=e_l, f_l=f_l,
            seed=seed, ang_a=int(we_params["ang_a"]), ang_b=int(we_params["ang_b"]),
            scale_second=0.78 if b_val > c_val else 1.18,
            seg_labels={
                "seg_ab": f"{var} cm",
                "seg_de": format_sa_length_label(a_val, decimal_places=0),
                "seg_bc": format_sa_length_label(b_val, decimal_places=0),
                "seg_ef": format_sa_length_label(c_val, decimal_places=0),
            },
        )
        return build_geometry_worked_example(
            rule_summary_sa_latex=_RULE_SUMMARY,
            example_prompt_sa_latex=(
                f"Given $\\triangle {tri1} \\mid\\mid\\mid \\triangle {tri2}$ with "
                f"${a_l}{b_l} = {var}\\text{{ cm}}$, ${d_l}{e_l} = {a_val}\\text{{ cm}}$, "
                f"${b_l}{c_l} = {b_val}\\text{{ cm}}$, and ${e_l}{f_l} = {c_val}\\text{{ cm}}$, find ${var}$."
            ),
            solution_steps=[
                f"$\\dfrac{{{var}}}{{{a_val}}} = \\dfrac{{{b_val}}}{{{c_val}}} \\quad (\\mid\\mid\\mid \\triangle\\text{{s}})$",
                f"${var} = \\dfrac{{{a_val * b_val}}}{{{c_val}}}$",
            ],
            step_labels=[
                "Set up matching side ratios keeping triangle 1 in the numerators",
                f"Multiply both sides by {a_val} and simplify the fraction",
            ],
            step_highlight_ids=[["seg_ab", "seg_de", "seg_bc", "seg_ef"], ["seg_ab"]],
            faded_step_prompt_latex=f"${var} = \\square$",
            faded_step_canonical_answer=x_plain,
            notebook_title=spec_title,
            diagram_spec=diagram,
        )

    # --- KP 4D: Unknown Side in Denominator ---
    if task_id == "similarity_side_denominator_sr":
        sv = we_params["sub_variant"]
        a_l, b_l, c_l = we_params["a_l"], we_params["b_l"], we_params["c_l"]
        d_l, e_l, f_l = we_params["d_l"], we_params["e_l"], we_params["f_l"]
        tri1, tri2 = f"{a_l}{b_l}{c_l}", f"{d_l}{e_l}{f_l}"
        a_val, b_val, c_val = int(we_params["a_val"]), int(we_params["b_val"]), int(we_params["c_val"])
        x_dec = Decimal(we_params["x_val_str"])
        dp = 2 if sv == "rounded_2dp" else 1
        x_plain = _fmt_sa_plain(x_dec, dp)
        var = we_params["unknown_var"]
        diagram = _build_paired_triangles_diagram(
            a_l=a_l, b_l=b_l, c_l=c_l, d_l=d_l, e_l=e_l, f_l=f_l,
            seed=seed, ang_a=int(we_params["ang_a"]), ang_b=int(we_params["ang_b"]),
            scale_second=1.18 if c_val > b_val else 0.78,
            seg_labels={
                "seg_ab": format_sa_length_label(a_val, decimal_places=0),
                "seg_de": f"{var} cm",
                "seg_bc": format_sa_length_label(b_val, decimal_places=0),
                "seg_ef": format_sa_length_label(c_val, decimal_places=0),
            },
        )
        rnd_msg = " (round to $2$ decimal places)" if sv == "rounded_2dp" else ""
        return build_geometry_worked_example(
            rule_summary_sa_latex=_RULE_SUMMARY,
            example_prompt_sa_latex=(
                f"Given $\\triangle {tri1} \\mid\\mid\\mid \\triangle {tri2}$ with "
                f"${a_l}{b_l} = {a_val}\\text{{ cm}}$, ${d_l}{e_l} = {var}\\text{{ cm}}$, "
                f"${b_l}{c_l} = {b_val}\\text{{ cm}}$, and ${e_l}{f_l} = {c_val}\\text{{ cm}}$, "
                f"find ${var}${rnd_msg}."
            ),
            solution_steps=[
                f"$\\dfrac{{{a_val}}}{{{var}}} = \\dfrac{{{b_val}}}{{{c_val}}} \\quad (\\mid\\mid\\mid \\triangle\\text{{s}})$",
                f"${b_val}{var} = {a_val * c_val}$",
                f"${var} = \\dfrac{{{a_val * c_val}}}{{{b_val}}}$",
            ],
            step_labels=[
                "Write matching side ratios with the unknown in the denominator",
                "Cross-multiply to clear both denominators cleanly",
                f"Divide both sides by {b_val} to solve for {var}",
            ],
            step_highlight_ids=[["seg_ab", "seg_de", "seg_bc", "seg_ef"], ["seg_de", "seg_bc"], ["seg_de"]],
            faded_step_prompt_latex=f"${var} = \\square$",
            faded_step_canonical_answer=x_plain,
            notebook_title=spec_title,
            diagram_spec=diagram,
        )

    # --- KP 4F: Two-Part Prove & Hence Deduce ---
    if task_id == "similarity_prove_and_deduce_sr":
        sv = we_params["sub_variant"]
        a_l, b_l, c_l = we_params["a_l"], we_params["b_l"], we_params["c_l"]
        d_l, e_l, f_l = we_params["d_l"], we_params["e_l"], we_params["f_l"]
        var = we_params["unknown_var"]
        hl_intro = [a_l, b_l, c_l, d_l, e_l, f_l]
        rng_we = random.Random(seed * 37 + 19)

        if sv == "sides_in_prop_deduce_angle":
            s1, s2, s3 = int(we_params["s1"]), int(we_params["s2"]), int(we_params["s3"])
            ang_deg = int(we_params["x_val"])
            ask_slot = int(we_params["ask_slot"])
            we_off = 4
            given_tot = ang_deg + we_off
            proof = _build_sides_in_prop_proof_payload(we_params, rng_we, include_angle_deduction=True)
            src_ang_key = ("ang_a", "ang_b", "ang_c")[ask_slot]
            dst_ang_key = ("ang_d", "ang_e", "ang_f")[ask_slot]
            diagram = _build_paired_triangles_diagram(
                a_l=a_l, b_l=b_l, c_l=c_l, d_l=d_l, e_l=e_l, f_l=f_l,
                seed=seed,
                sides_t1=(float(s1), float(s2), float(s3)),
                sides_t2=(float(proof["t1"]), float(proof["t2"]), float(proof["t3"])),
                seg_labels={
                    "seg_ab": format_sa_length_label(s1, decimal_places=0),
                    "seg_bc": format_sa_length_label(s2, decimal_places=0),
                    "seg_ac": format_sa_length_label(s3, decimal_places=0),
                    "seg_de": format_sa_length_label(proof["t1"], decimal_places=1),
                    "seg_ef": format_sa_length_label(proof["t2"], decimal_places=1),
                    "seg_df": format_sa_length_label(proof["t3"], decimal_places=1),
                },
                ang_labels={
                    src_ang_key: format_sa_angle_label(given_tot, 0),
                    dst_ang_key: f"{var} + {we_off}°",
                },
                hl_ang=dst_ang_key,
            )
            return build_geometry_worked_example(
                rule_summary_sa_latex=_RULE_SUMMARY,
                example_prompt_sa_latex=(
                    f"Prove $\\triangle {proof['tri1']} \\mid\\mid\\mid \\triangle {proof['tri2']}$ via "
                    f"$\\text{{sides in prop.}}$, then deduce ${var}$ given $\\angle {proof['src_v']} = {given_tot}^\\circ$ "
                    f"and $\\angle {proof['dst_v']} = {var} + {we_off}^\\circ$."
                ),
                solution_steps=[
                    proof["steps"][0],
                    proof["steps"][1],
                    proof["steps"][2],
                    proof["steps"][3],
                    proof["steps"][4],
                    f"${var} + {we_off}^\\circ = {given_tot}^\\circ \\quad (\\mid\\mid\\mid \\triangle\\text{{s}})$",
                    f"${var} = {given_tot} - {we_off}$",
                ],
                step_labels=[
                    _PROOF_HEADER_EXPLANATION,
                    "Part 1 — Verify ratio of shortest corresponding sides",
                    "Part 1 — Verify ratio of middle corresponding sides",
                    "Part 1 — Verify ratio of longest corresponding sides",
                    "Part 1 — Conclude similarity in exact vertex order",
                    "Part 2 — Equate corresponding angles of similar triangles",
                    f"Part 2 — Subtract {we_off}° to find {var}",
                ],
                step_highlight_ids=[
                    hl_intro,
                    ["seg_ab", "seg_de"],
                    ["seg_bc", "seg_ef"],
                    ["seg_ac", "seg_df"],
                    hl_intro,
                    [src_ang_key, dst_ang_key],
                    [dst_ang_key],
                ],
                faded_step_prompt_latex=f"${var} = \\square^\\circ$",
                faded_step_canonical_answer=str(ang_deg),
                notebook_title=spec_title,
                diagram_spec=diagram,
            )

        # aaa_deduce_side
        ang_a, ang_b = int(we_params["ang_a"]), int(we_params["ang_b"])
        s1, s2 = int(we_params["s1"]), int(we_params["s2"])
        t1 = Decimal(we_params["t1_str"])
        w_dec = Decimal(we_params["x_val_str"])
        t1_tx = _fmt_sa_latex(t1, 1)
        w_plain = _fmt_sa_plain(w_dec, 1)
        proof = _build_equiangular_proof_payload(we_params, rng_we, include_side_deduction=True)
        diagram = _build_paired_triangles_diagram(
            a_l=a_l, b_l=b_l, c_l=c_l, d_l=d_l, e_l=e_l, f_l=f_l,
            seed=seed, ang_a=ang_a, ang_b=ang_b, scale_second=1.18,
            ang_equal_groups={
                "ang_a": (1, "eq_a", "dot"),
                "ang_d": (1, "eq_a", "dot"),
                "ang_b": (2, "eq_b", "cross"),
                "ang_e": (2, "eq_b", "cross"),
            },
            seg_labels={
                "seg_ab": format_sa_length_label(s1, decimal_places=0),
                "seg_bc": format_sa_length_label(s2, decimal_places=0),
                "seg_de": format_sa_length_label(t1, decimal_places=1),
                "seg_ef": f"{var} cm",
            },
        )
        prod_tex = _fmt_sa_latex(Decimal(s2) * t1, 1)
        return build_geometry_worked_example(
            rule_summary_sa_latex=_RULE_SUMMARY,
            example_prompt_sa_latex=(
                f"Prove $\\triangle {proof['tri1']} \\mid\\mid\\mid \\triangle {proof['tri2']}$ from the equal "
                f"angle markings, then deduce ${var} = {e_l}{f_l}$ given ${a_l}{b_l} = {s1}\\text{{ cm}}$, "
                f"${b_l}{c_l} = {s2}\\text{{ cm}}$, and ${d_l}{e_l} = {t1_tx}\\text{{ cm}}$."
            ),
            solution_steps=[
                proof["steps"][0],
                proof["steps"][1],
                proof["steps"][2],
                proof["steps"][3],
                proof["steps"][4],
                f"$\\dfrac{{{var}}}{{{s2}}} = \\dfrac{{{t1_tx}}}{{{s1}}} \\quad (\\mid\\mid\\mid \\triangle\\text{{s}})$",
                f"${var} = \\dfrac{{{prod_tex}}}{{{s1}}}$",
            ],
            step_labels=[
                _PROOF_HEADER_EXPLANATION,
                "Part 1 — State first equal marked angle pair",
                "Part 1 — State second equal marked angle pair",
                "Part 1 — State equal third angle pair using sum of angles in a triangle",
                "Part 1 — Conclude similarity in exact vertex order (∠∠∠)",
                "Part 2 — Set up matching side ratios using similar triangles",
                f"Part 2 — Multiply both sides by {s2} and simplify",
            ],
            step_highlight_ids=[
                hl_intro,
                ["ang_a", "ang_d"],
                ["ang_b", "ang_e"],
                [c_l, f_l],
                hl_intro,
                ["seg_ab", "seg_de", "seg_bc", "seg_ef"],
                ["seg_ef"],
            ],
            faded_step_prompt_latex=f"${var} = \\square$",
            faded_step_canonical_answer=w_plain,
            notebook_title=spec_title,
            diagram_spec=diagram,
        )

    # --- KP 4E: Algebraic Linear Side Proportion ---
    a_l, b_l, c_l = we_params["a_l"], we_params["b_l"], we_params["c_l"]
    d_l, e_l, f_l = we_params["d_l"], we_params["e_l"], we_params["f_l"]
    tri1, tri2 = f"{a_l}{b_l}{c_l}", f"{d_l}{e_l}{f_l}"
    m, c_val = int(we_params["m"]), int(we_params["c"])
    a_val, b_val, c_s = int(we_params["a_val"]), int(we_params["b_val"]), int(we_params["c_s"])
    target_len, x_val = int(we_params["target_len"]), int(we_params["x_val"])
    var = we_params["unknown_var"]
    expr_tex = f"{var} {_fmt_const_num(c_val)}" if m == 1 else f"{m}{var} {_fmt_const_num(c_val)}"
    diagram = _build_paired_triangles_diagram(
        a_l=a_l, b_l=b_l, c_l=c_l, d_l=d_l, e_l=e_l, f_l=f_l,
        seed=seed, ang_a=int(we_params["ang_a"]), ang_b=int(we_params["ang_b"]),
        scale_second=0.78 if b_val > c_s else 1.18,
        seg_labels={
            "seg_ab": f"{expr_tex} cm",
            "seg_de": format_sa_length_label(a_val, decimal_places=0),
            "seg_bc": format_sa_length_label(b_val, decimal_places=0),
            "seg_ef": format_sa_length_label(c_s, decimal_places=0),
        },
    )
    we_steps = [
        f"$\\dfrac{{{expr_tex}}}{{{a_val}}} = \\dfrac{{{b_val}}}{{{c_s}}} \\quad (\\mid\\mid\\mid \\triangle\\text{{s}})$",
        f"${expr_tex} = {target_len}$",
    ]
    we_labels = [
        "Set up proportional ratios for corresponding sides",
        "Multiply both sides by the denominator to form a linear equation",
    ]
    we_hls: list[list[str]] = [["seg_ab", "seg_de", "seg_bc", "seg_ef"], ["seg_ab"]]
    if m > 1:
        we_steps.append(f"${m}{var} = {target_len - c_val}$")
        we_labels.append("Move the constant term across to isolate the variable term")
        we_hls.append(["seg_ab"])
    else:
        we_steps.append(f"${var} = {target_len} {_fmt_const_num(-c_val)}$")
        we_labels.append("Move the constant term across to solve for the variable")
        we_hls.append(["seg_ab"])

    return build_geometry_worked_example(
        rule_summary_sa_latex=_RULE_SUMMARY,
        example_prompt_sa_latex=(
            f"In similar triangles $\\triangle {tri1} \\mid\\mid\\mid \\triangle {tri2}$, "
            f"${a_l}{b_l} = ({expr_tex})\\text{{ cm}}$, ${d_l}{e_l} = {a_val}\\text{{ cm}}$, "
            f"${b_l}{c_l} = {b_val}\\text{{ cm}}$, and ${e_l}{f_l} = {c_s}\\text{{ cm}}$. Solve for ${var}$."
        ),
        solution_steps=we_steps,
        step_labels=we_labels,
        step_highlight_ids=we_hls,
        faded_step_prompt_latex=f"${var} = \\square$",
        faded_step_canonical_answer=str(x_val),
        notebook_title=spec_title,
        diagram_spec=diagram,
    )


def _example_answer_key(task_id: str, params: dict[str, Any]) -> str:
    """Return a canonical key representing the worked example's faded answer."""
    if task_id == "similarity_condition_mcq":
        sv = params["sub_variant"]
        if sv == "aaa_third_angle":
            return str(int(params["ang_c"]))
        if sv == "sides_in_prop":
            return _fmt_sa_plain(Decimal(params["k_str"]), 1)
        if sv == "trap_additive":
            s1, d_add = int(params["add_s1"]), int(params["add_d"])
            return _fmt_sa_plain(_rhu_dec(Decimal(s1 + d_add) / Decimal(s1), 2), 2)
        if sv == "trap_third_ratio":
            return _fmt_sa_plain(Decimal(int(params["th_s3"])) * Decimal(params["th_k_str"]), 1)
        return str(int(params["s1"]) + int(params["s2"]) + int(params["s3"]))
    if task_id == "similarity_vertex_order_mcq":
        return str(int(params["ang_c"]))
    if task_id == "similarity_equiangular_proof_sr":
        sv = params["sub_variant"]
        if sv == "equal_markings":
            return str(int(params["ang_c"]) - 4)
        if sv == "angle_sum_calc":
            return str(int(params["ang_b"]))
        return str(int(params["ang_c"]))
    if task_id == "similarity_sides_in_prop_proof_sr":
        return str(int(params["we_ang_deg"]))
    if task_id in ("similarity_side_numerator_sr", "similarity_side_denominator_sr"):
        return str(params["x_val_str"])
    if task_id == "similarity_prove_and_deduce_sr":
        if params["sub_variant"] == "aaa_deduce_side":
            return str(params["x_val_str"])
        return str(int(params["x_val"]))
    return str(params.get("x_val", ""))


@register_node_generator(NODE_ID)
class SimilarTrianglesPart1Generator(QuestionGenerator):
    """Atomic micro-generator for gr9_ssg_004: Similar Triangles: Conditions, Order and Proportional Ratios."""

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
        for retry in range(1, 35):
            cand_rng = make_rng(NODE_ID, cognitive_level, eff_seed, salt=719 + retry * 19)
            cand = _sample_task_params(
                task_id,
                cand_rng,
                seed=eff_seed + 17 + retry,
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
        raw_base = params.get("x_val", 50)
        fallback_base = int(round_half_up(Decimal(str(raw_base)), 0))
        misconceptions = (
            sanitize_geometry_misconceptions(
                rendered["misconceptions"],
                canonical_expr_strings=rendered["target_list"],
                socratic_steps=rendered["socratic"],
                fallback_base=fallback_base,
                reason_suffix=reason_suffix,
            )
            if rendered["misconceptions"]
            else {}
        )

        worked_example = _build_worked_example(
            task_id,
            we_params,
            seed=eff_seed + 509,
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
