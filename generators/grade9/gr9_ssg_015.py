"""Standalone micro-generator for gr9_ssg_015: Proving and Applying Similar Triangles (Nested, Bowtie, Flipped and Indirect Measurement)."""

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
    vec_scale,
    vec_sub,
    verify_vertex_correspondence,
)
from generators.grade9._geometry_layout import build_validated_diagram
from generators.grade9._geometry_preview import _outward_seg_offset, _pick_safe_variable

NODE_ID = "gr9_ssg_015"

_PROOF_HEADER_EXPLANATION = (
    "Name the two triangles you are comparing before listing equal angles."
)

_RULE_SUMMARY = (
    "**Proving and Applying Similar Triangles (SA CAPS):**\n"
    "1. **Complex Topologies & Corresponding Setup:** Identify the exact vertex order before computing ratios: "
    "nested parallel ($DE \\parallel BC$) gives $\\triangle ADE \\mid\\mid\\mid \\triangle ABC$ with full side $AB = AD + DB$ "
    "(never $\\dfrac{AD}{DB} = \\dfrac{DE}{BC}$); parallel bowties ($AB \\parallel DE$) give crossed order "
    "$\\triangle ABC \\mid\\mid\\mid \\triangle EDC$; flipped non-parallel triangles give reversed order "
    "$\\triangle ABC \\mid\\mid\\mid \\triangle AED$.\n"
    "2. **Formal 3-Statement $\\angle\\angle\\angle$ Proofs:** Open unnumbered with $\\text{In } \\triangle\\dots \\text{ and } \\triangle\\dots:$, "
    "state three equal angle pairs with same-line reasons ($\\text{Common }\\angle$, $\\text{corr. }\\angle\\text{s}$, "
    "$\\text{vert. opp. }\\angle\\text{s}$, $\\text{alt. }\\angle\\text{s}$, $\\text{Given}$, $\\text{sum of }\\angle\\text{s in }\\triangle$ "
    "or $\\text{3rd }\\angle\\text{ of }\\triangle$), and conclude $\\therefore \\triangle\\dots \\mid\\mid\\mid \\triangle\\dots\\ (\\angle\\angle\\angle)$.\n"
    "3. **Finding Unknowns ($\\mid\\mid\\mid \\triangle\\text{s}$):** Use full sides and subtract for sub-segments on nested figures, "
    "stay on the same transversal on bowties, follow reversed order on flipped triangles, match height-to-height and shadow-to-shadow "
    "in identical metric units, and combine $\\text{Pythagoras}$ with $\\mid\\mid\\mid \\triangle\\text{s}$ on right-angled capstones."
)

# Deterministic slot rotation across all 4 Knowledge Points (12 tasks)
_TIER_SLOTS: dict[int, list[tuple[str, str | None]]] = {
    1: [
        ("complex_similarity_setup_mcq", "nested_full_side_ratio"),
        ("complex_similarity_setup_mcq", "bowtie_vertex_order"),
        ("complex_similarity_setup_mcq", "flipped_vertex_order"),
        ("complex_similarity_setup_mcq", "bowtie_transversal_ratio"),
        ("complex_similarity_setup_mcq", "flipped_side_ratio"),
    ],
    2: [
        ("nested_parallel_proof_sr", "nested_parallel_aaa"),
        ("bowtie_parallel_proof_sr", "bowtie_parallel_aaa"),
        ("nested_parallel_proof_sr", "nested_parallel_aaa"),
        ("bowtie_parallel_proof_sr", "bowtie_parallel_aaa"),
    ],
    3: [
        ("flipped_common_angle_proof_sr", "given_dot"),
        ("flipped_right_angle_proof_sr", "right_angle"),
        ("flipped_common_angle_proof_sr", "given_dot"),
        ("flipped_right_angle_proof_sr", "right_angle"),
    ],
    4: [
        ("nested_find_base_full_side_sr", "find_outer_base"),
        ("bowtie_unknown_side_sr", "find_transversal_seg"),
        ("indirect_measurement_shadow_sr", "shadow_exact"),
        ("nested_find_subsegment_sr", "exact_int"),
        ("flipped_unknown_side_sr", "flipped_dot_angle"),
        ("indirect_measurement_river_bowtie_sr", "river_exact"),
        ("similarity_pythagoras_capstone_sr", "find_hypotenuse"),
        ("nested_find_base_full_side_sr", "find_inner_base"),
        ("bowtie_unknown_side_sr", "find_parallel_base"),
        ("indirect_measurement_shadow_sr", "shadow_rounded_2dp"),
        ("nested_find_subsegment_sr", "decimal_half"),
        ("flipped_unknown_side_sr", "flipped_right_angle"),
        ("indirect_measurement_river_bowtie_sr", "river_decimal"),
        ("similarity_pythagoras_capstone_sr", "find_leg"),
    ],
}

# 12 distinct 5-vertex pools strictly disjoint from lesson.md letters {P, Q, R, S, T, U}
# and excluding 'M' so metric unit 'm' (metres) never clashes with a diagram vertex label.
_FIVE_VERTEX_POOLS: tuple[tuple[str, str, str, str, str], ...] = (
    ("A", "B", "C", "D", "E"),
    ("G", "H", "J", "K", "L"),
    ("A", "B", "C", "N", "V"),
    ("D", "E", "F", "G", "H"),
    ("K", "L", "N", "V", "W"),
    ("A", "C", "D", "F", "G"),
    ("H", "J", "K", "N", "V"),
    ("B", "C", "D", "E", "F"),
    ("G", "K", "L", "N", "W"),
    ("A", "B", "D", "G", "H"),
    ("C", "D", "E", "J", "K"),
    ("F", "G", "H", "L", "N"),
)

# 12 distinct 6-vertex pools strictly disjoint from lesson.md letters {P, Q, R, S, T, U}
# and excluding 'M' so metric unit 'm' (metres) never clashes with a diagram vertex label.
_SIX_VERTEX_POOLS: tuple[tuple[str, str, str, str, str, str], ...] = (
    ("A", "B", "C", "D", "E", "F"),
    ("G", "H", "J", "K", "L", "N"),
    ("A", "B", "C", "K", "L", "N"),
    ("D", "E", "F", "G", "H", "J"),
    ("A", "B", "C", "V", "W", "X"),
    ("G", "H", "J", "V", "W", "X"),
    ("D", "E", "F", "K", "L", "N"),
    ("A", "B", "C", "G", "H", "J"),
    ("K", "L", "N", "V", "W", "X"),
    ("D", "E", "F", "V", "W", "X"),
    ("A", "B", "C", "N", "Y", "Z"),
    ("G", "H", "J", "N", "Y", "Z"),
)

_SCALENE_PROOF_ANGLES: tuple[tuple[int, int, int], ...] = (
    (44, 62, 74),
    (46, 60, 74),
    (48, 58, 74),
    (42, 64, 74),
    (50, 56, 74),
    (44, 64, 72),
    (48, 62, 70),
    (52, 58, 70),
    (46, 66, 68),
    (50, 62, 68),
    (45, 61, 74),
    (47, 59, 74),
)

_RIGHT_PROOF_ACUTE: tuple[int, ...] = (32, 34, 36, 38, 40, 42, 48, 52, 54, 56, 58)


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


def _reason_to_latex(reason: str) -> str:
    """Convert a canonical SA CAPS reason string into clean KaTeX math-mode markup."""
    if reason == "∠∠∠":
        return r"\angle\angle\angle"
    if reason == "||| △s":
        return r"\mid\mid\mid \triangle\text{s}"
    if reason == "Common ∠":
        return r"\text{Common }\angle"
    if reason == "3rd ∠ of △":
        return r"\text{3rd }\angle\text{ of }\triangle"
    if reason == "vert. opp. ∠s":
        return r"\text{vert. opp. }\angle\text{s}"
    if reason == "Given":
        return r"\text{Given}"
    if reason == "Pythagoras":
        return r"\text{Pythagoras}"
    if reason == "sum of ∠s in △":
        return r"\text{sum of }\angle\text{s in }\triangle"
    if "; " in reason and " // " in reason:
        kind_part, par_part = reason.split("; ", 1)
        l1, l2 = par_part.split(" // ", 1)
        kind_tex = kind_part.replace("∠s", r"\angle\text{s}").replace("corr. ", r"\text{corr. }").replace("alt. ", r"\text{alt. }").replace("co-int. ", r"\text{co-int. }")
        return f"{kind_tex}\\text{{; }}{l1} \\parallel {l2}"
    return f"\\text{{{reason}}}"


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
        fallback = (
            "||| △s",
            "∠∠∠",
            "Common ∠",
            "vert. opp. ∠s",
            "3rd ∠ of △",
            "Given",
            "sides in prop.",
            "sum of ∠s in △",
            "Pythagoras",
        )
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
# Precomputed Validated Numeric Pools (Zero Trap Collisions, Lesson Exclusions)
# ---------------------------------------------------------------------------


def _build_kp2_base_pools() -> tuple[
    tuple[tuple[int, int, int, Decimal, Decimal, Decimal], ...],
    tuple[tuple[int, int, int, Decimal, Decimal, Decimal], ...],
]:
    """Build (find_outer_base, find_inner_base) pools for nested parallel triangles.

    Outer tuple: (ad, db, de, bc_ans, split_trap, ab) where bc = de*(ad+db)/ad, trap = de*db/ad.
    Inner tuple: (ad, db, bc, de_ans, split_trap, ab) where de = bc*ad/(ad+db), trap = bc*ad/db.
    Excludes lesson.md WE4 (ad=4, db=6, de=6) and spec.json KP2 WE (ad=4, db=6, de=6) / (6,3,8).
    """
    outer: list[tuple[int, int, int, Decimal, Decimal, Decimal]] = []
    inner: list[tuple[int, int, int, Decimal, Decimal, Decimal]] = []

    for ad in range(3, 13):
        for db in range(2, 13):
            if ad == db:
                continue  # Keeps split_trap != de and clean non-trivial ratio
            ab = ad + db
            if ab > 20:
                continue
            # find_outer_base: given ad, db, de -> find bc = de * ab / ad
            for de in range(4, 15):
                if de == ad or de == db:
                    continue
                if (ad, db, de) in {(4, 6, 6), (6, 3, 8), (4, 2, 6)}:
                    continue  # Exclude lesson.md & spec.json WE
                num = de * ab
                if (num * 2) % ad != 0:
                    continue
                bc_dec = Decimal(num) / Decimal(ad)
                if not (Decimal("7") <= bc_dec <= Decimal("30")):
                    continue
                bc_clean = Decimal(num // ad) if num % ad == 0 else _rhu_dec(bc_dec, 1)
                split_trap = _rhu_dec(Decimal(de * db) / Decimal(ad), 1)
                if split_trap <= 0 or abs(split_trap - bc_clean) < Decimal("1"):
                    continue
                if (de * db * 2) % ad != 0:
                    continue  # Keep trap clean to 1 d.p. too
                outer.append((ad, db, de, bc_clean, split_trap, Decimal(ab)))

            # find_inner_base: given ad, db, bc -> find de = bc * ad / ab
            for bc in range(9, 29):
                if bc == ad or bc == db or bc == ab:
                    continue
                if (ad, db, bc) in {(4, 6, 15), (6, 3, 12), (4, 8, 18)}:
                    continue
                num = bc * ad
                if (num * 2) % ab != 0:
                    continue
                de_dec = Decimal(num) / Decimal(ab)
                if not (Decimal("3") <= de_dec <= Decimal("16")):
                    continue
                de_clean = Decimal(num // ab) if num % ab == 0 else _rhu_dec(de_dec, 1)
                split_trap = _rhu_dec(Decimal(bc * ad) / Decimal(db), 1)
                if split_trap <= 0 or abs(split_trap - de_clean) < Decimal("1"):
                    continue
                if (bc * ad * 2) % db != 0:
                    continue
                inner.append((ad, db, bc, de_clean, split_trap, Decimal(ab)))

    return tuple(outer), tuple(inner)


def _build_kp2_subsegment_pools() -> tuple[
    tuple[tuple[int, int, int, Decimal, Decimal], ...],
    tuple[tuple[int, int, int, Decimal, Decimal], ...],
]:
    """Build (exact_int, decimal_half) pools for finding lower segment DB given AD, DE, BC.

    Tuple: (ad, de, bc, db_ans, ab_full_trap) where AB = AD*BC/DE, DB = AB - AD.
    Excludes lesson.md WE5 (ad=6, de=8, bc=20) and spec.json (4, 6, 15).
    """
    int_pool: list[tuple[int, int, int, Decimal, Decimal]] = []
    half_pool: list[tuple[int, int, int, Decimal, Decimal]] = []
    for ad in range(3, 12):
        for de in range(4, 13):
            if de == ad:
                continue
            for bc in range(de + 2, 29):
                if (ad, de, bc) in {(6, 8, 20), (4, 6, 15), (5, 6, 18)}:
                    continue
                num = ad * bc
                if (num * 2) % de != 0:
                    continue
                ab_dec = Decimal(num) / Decimal(de)
                db_dec = ab_dec - Decimal(ad)
                if not (Decimal("2") <= db_dec <= Decimal("18")) or ab_dec > Decimal("28"):
                    continue
                if num % de == 0:
                    ab_c = Decimal(num // de)
                    db_c = ab_c - Decimal(ad)
                    int_pool.append((ad, de, bc, db_c, ab_c))
                else:
                    ab_c = _rhu_dec(ab_dec, 1)
                    db_c = _rhu_dec(db_dec, 1)
                    if str(db_c).endswith(".5"):
                        half_pool.append((ad, de, bc, db_c, ab_c))
    return tuple(int_pool), tuple(half_pool)


def _build_kp3_bowtie_pools() -> tuple[
    tuple[tuple[int, int, int, Decimal, Decimal, bool], ...],
    tuple[tuple[int, int, int, int, Decimal, Decimal, bool], ...],
]:
    """Build (find_transversal_seg, find_parallel_base) pools for bowtie parallel triangles.

    Transversal tuple: (ac, bc, ec, dc_ans, crossed_trap, is_rounded_2dp)
      where AC != BC, DC = BC*EC/AC, crossed_trap = AC*EC/BC.
    Parallel base tuple: (ac, bc, ec, ab, de_ans, crossed_trap, is_rounded_2dp)
      where AC != BC, DE = AB*EC/AC, crossed_trap = AB*EC/BC.
    Excludes lesson.md WE6 (ac=6, bc=8, ec=9) and spec.json KP3 WE (6, 8, 9).
    """
    trans: list[tuple[int, int, int, Decimal, Decimal, bool]] = []
    bases: list[tuple[int, int, int, int, Decimal, Decimal, bool]] = []

    for ac in range(4, 13):
        for bc in range(4, 13):
            if ac == bc or abs(ac - bc) < 2:
                continue
            for ec in range(5, 19):
                if ec == ac or ec == bc:
                    continue
                if (ac, bc, ec) in {(6, 8, 9), (4, 6, 8), (5, 7, 10)}:
                    continue
                num = bc * ec
                exact_dc = Decimal(num) / Decimal(ac)
                if not (Decimal("4") <= exact_dc <= Decimal("24")):
                    continue
                trap_dc = _rhu_dec(Decimal(ac * ec) / Decimal(bc), 2)
                if abs(trap_dc - exact_dc) < Decimal("0.8"):
                    continue
                if (num * 2) % ac == 0:
                    dc_c = Decimal(num // ac) if num % ac == 0 else _rhu_dec(exact_dc, 1)
                    if (ac * ec * 2) % bc == 0:
                        trap_c = Decimal((ac * ec) // bc) if (ac * ec) % bc == 0 else _rhu_dec(Decimal(ac * ec) / Decimal(bc), 1)
                        trans.append((ac, bc, ec, dc_c, trap_c, False))
                elif ac in (6, 7, 9, 11, 12) and (num * 100) % ac != 0:
                    dc_r = _rhu_dec(exact_dc, 2)
                    if not str(dc_r).endswith(".00") and abs(trap_dc - dc_r) >= Decimal("0.8"):
                        trans.append((ac, bc, ec, dc_r, trap_dc, True))

            # Parallel base: given ac, bc, ec, ab -> find de = ab*ec/ac; crossed trap = ab*ec/bc
            for ec in range(6, 17):
                if ec == ac or ec == bc:
                    continue
                for ab in range(5, 14):
                    if ab in (ac, bc, ec):
                        continue
                    if (ac, bc, ec, ab) in {(4, 6, 8, 5), (6, 8, 9, 7)}:
                        continue
                    num = ab * ec
                    exact_de = Decimal(num) / Decimal(ac)
                    if not (Decimal("6") <= exact_de <= Decimal("26")):
                        continue
                    trap_de = _rhu_dec(Decimal(ab * ec) / Decimal(bc), 2)
                    if abs(trap_de - exact_de) < Decimal("0.8"):
                        continue
                    if (num * 2) % ac == 0 and (ab * ec * 2) % bc == 0:
                        de_c = Decimal(num // ac) if num % ac == 0 else _rhu_dec(exact_de, 1)
                        trap_c = Decimal((ab * ec) // bc) if (ab * ec) % bc == 0 else _rhu_dec(Decimal(ab * ec) / Decimal(bc), 1)
                        bases.append((ac, bc, ec, ab, de_c, trap_c, False))
                    elif ac in (7, 9, 11) and (num * 100) % ac != 0 and len(bases) < 160:
                        de_r = _rhu_dec(exact_de, 2)
                        if not str(de_r).endswith(".00") and abs(trap_de - de_r) >= Decimal("0.8"):
                            bases.append((ac, bc, ec, ab, de_r, trap_de, True))

    return tuple(trans), tuple(bases)


def _build_kp3_flipped_pool() -> tuple[tuple[int, int, int, Decimal, Decimal], ...]:
    """Build pool for flipped non-parallel triangles △ABC ||| △AED.

    Tuple: (ae, ad, ab, ac_ans, parallel_trap)
    where AC / AD = AB / AE -> AC = AB * AD / AE,
    and assuming DE // BC gives AC_trap = AB * AE / AD.
    Requires AE != AD, AC > AE + 2, and AB > AD + 2 so D strictly lies on AB and E strictly lies on AC!
    Excludes lesson.md WE7 (ae=6, ad=8, ab=15) and spec.json KP3 Twin (6, 8, 15).
    """
    pool: list[tuple[int, int, int, Decimal, Decimal]] = []
    for ae in range(4, 11):
        for ad in range(4, 12):
            if ae == ad or abs(ae - ad) < 2:
                continue
            for ab in range(ad + 3, 22):
                if (ae, ad, ab) in {(6, 8, 15), (4, 6, 10), (5, 7, 15)}:
                    continue
                num = ab * ad
                if (num * 2) % ae != 0:
                    continue
                ac_dec = Decimal(num) / Decimal(ae)
                if ac_dec <= Decimal(ae + 3) or ac_dec > Decimal("28"):
                    continue
                if (ab * ae * 2) % ad != 0:
                    continue
                ac_c = Decimal(num // ae) if num % ae == 0 else _rhu_dec(ac_dec, 1)
                trap_c = Decimal((ab * ae) // ad) if (ab * ae) % ad == 0 else _rhu_dec(Decimal(ab * ae) / Decimal(ad), 1)
                if trap_c <= 0 or abs(trap_c - ac_c) < Decimal("1.5"):
                    continue
                pool.append((ae, ad, ab, ac_c, trap_c))
    return tuple(pool)


def _build_kp4_shadow_pools() -> tuple[
    tuple[tuple[Decimal, Decimal, Decimal, Decimal, Decimal], ...],
    tuple[tuple[Decimal, Decimal, Decimal, Decimal, Decimal], ...],
]:
    """Build (shadow_exact, shadow_rounded_2dp) pools for sun-shadow indirect measurement.

    Tuple: (h1, s1, s2, h2_ans, swap_trap) where h2 = h1 * s2 / s1, swap_trap = s1 * s2 / h1.
    Excludes lesson.md WE8 (h1=1.6, s1=2.0, s2=7.5) and spec.json KP4 WE (2, 3, 10.5).
    """
    exact: list[tuple[Decimal, Decimal, Decimal, Decimal, Decimal]] = []
    rnd2: list[tuple[Decimal, Decimal, Decimal, Decimal, Decimal]] = []

    h1_vals = (Decimal("1.5"), Decimal("1.6"), Decimal("1.8"), Decimal("2"), Decimal("2.4"), Decimal("2.5"), Decimal("3"))
    s1_vals = (Decimal("1.2"), Decimal("1.5"), Decimal("2"), Decimal("2.4"), Decimal("2.5"), Decimal("3"), Decimal("3.5"), Decimal("4"))
    s2_vals = (Decimal("4.5"), Decimal("5"), Decimal("6"), Decimal("7"), Decimal("7.5"), Decimal("8"), Decimal("9"), Decimal("10"), Decimal("11"), Decimal("12"), Decimal("14"), Decimal("15"))

    for h1 in h1_vals:
        for s1 in s1_vals:
            if h1 == s1 or abs(h1 - s1) < Decimal("0.3"):
                continue
            for s2 in s2_vals:
                if s2 <= s1 + Decimal("1.5"):
                    continue
                if (h1, s1, s2) in {
                    (Decimal("1.6"), Decimal("2"), Decimal("7.5")),
                    (Decimal("2"), Decimal("3"), Decimal("10.5")),
                    (Decimal("2"), Decimal("3"), Decimal("9")),
                }:
                    continue
                h2_exact = (h1 * s2) / s1
                if not (Decimal("3.5") <= h2_exact <= Decimal("22")):
                    continue
                swap_trap = _rhu_dec((s1 * s2) / h1, 2)
                if abs(swap_trap - h2_exact) < Decimal("0.9"):
                    continue
                # Check if exact to 1 d.p.
                if (h1 * s2 * 10) % s1 == 0 and (s1 * s2 * 10) % h1 == 0:
                    h2_c = _rhu_dec(h2_exact, 1)
                    trap_c = _rhu_dec((s1 * s2) / h1, 1)
                    if abs(trap_c - h2_c) >= Decimal("0.9"):
                        exact.append((h1, s1, s2, h2_c, trap_c))
                elif (h1 * s2 * 100) % s1 != 0:
                    h2_r = _rhu_dec(h2_exact, 2)
                    if not str(h2_r).endswith(".00") and abs(swap_trap - h2_r) >= Decimal("0.9"):
                        rnd2.append((h1, s1, s2, h2_r, swap_trap))
    return tuple(exact), tuple(rnd2)


def _build_kp4_river_pools() -> tuple[
    tuple[tuple[int, int, int, Decimal, Decimal], ...],
    tuple[tuple[int, int, int, Decimal, Decimal], ...],
]:
    """Build (river_exact, river_decimal) pools for right-angled river-width surveying bowtie.

    Tuple: (ed, cd, cb, ab_ans, crossed_trap)
    where ∠B = ∠D = 90°, △ABC ||| △EDC -> AB/ED = CB/CD -> AB = ED * CB / CD,
    and crossed-transversal trap pairs ED with CB -> trap = CD * CB / ED (or ED * CD / CB).
    Excludes lesson.md WE9 (ed=12, cd=9, cb=24) and spec.json (8, 6, 18).
    """
    exact: list[tuple[int, int, int, Decimal, Decimal]] = []
    dec: list[tuple[int, int, int, Decimal, Decimal]] = []
    for ed in range(6, 19):
        for cd in range(5, 16):
            if ed == cd or abs(ed - cd) < 2:
                continue
            for cb in range(cd + 4, 37):
                if (ed, cd, cb) in {(12, 9, 24), (8, 6, 18), (10, 8, 20)}:
                    continue
                num = ed * cb
                if (num * 2) % cd != 0:
                    continue
                ab_dec = Decimal(num) / Decimal(cd)
                if not (Decimal("10") <= ab_dec <= Decimal("54")):
                    continue
                if (cd * cb * 2) % ed != 0:
                    continue
                trap_dec = Decimal((cd * cb) // ed) if (cd * cb) % ed == 0 else _rhu_dec(Decimal(cd * cb) / Decimal(ed), 1)
                if trap_dec <= 0 or abs(trap_dec - ab_dec) < Decimal("1.5"):
                    continue
                if num % cd == 0:
                    exact.append((ed, cd, cb, Decimal(num // cd), trap_dec))
                else:
                    ab_c = _rhu_dec(ab_dec, 1)
                    if str(ab_c).endswith(".5"):
                        dec.append((ed, cd, cb, ab_c, trap_dec))
    return tuple(exact), tuple(dec)


def _build_kp4_capstone_pool() -> tuple[tuple[int, int, int, Decimal, Decimal, Decimal, Decimal], ...]:
    """Build scaled Pythagorean triple pool for Pythagoras + Similarity Capstone.

    Tuple: (a1, b1, c1, k_dec, a2, b2, c2) where a1^2 + b1^2 = c1^2 and tri2 = k * tri1.
    Excludes lesson.md WE10 (6, 8, 10, k=2.5) and spec.json KP4 Twin (3, 4, 5, k=3).
    """
    base_triples = (
        (3, 4, 5),
        (6, 8, 10),
        (5, 12, 13),
        (9, 12, 15),
        (8, 15, 17),
        (12, 16, 20),
        (10, 24, 26),
        (15, 20, 25),
    )
    scales = (Decimal("1.5"), Decimal("2"), Decimal("2.5"), Decimal("3"), Decimal("4"))
    pool: list[tuple[int, int, int, Decimal, Decimal, Decimal, Decimal]] = []
    for a1, b1, c1 in base_triples:
        for kv in scales:
            if (a1, b1, c1) == (6, 8, 10) and kv == Decimal("2.5"):
                continue  # Exclude lesson.md WE10
            if (a1, b1, c1) == (3, 4, 5) and kv == Decimal("3"):
                continue  # Exclude spec.json KP4 Twin
            a2, b2, c2 = Decimal(a1) * kv, Decimal(b1) * kv, Decimal(c1) * kv
            if c2 > Decimal("65"):
                continue
            if all((v * 2) % 1 == 0 for v in (a2, b2, c2)):
                pool.append((a1, b1, c1, kv, a2, b2, c2))
    return tuple(pool)


_KP2_OUTER_POOL, _KP2_INNER_POOL = _build_kp2_base_pools()
_KP2_SUB_INT_POOL, _KP2_SUB_HALF_POOL = _build_kp2_subsegment_pools()
_KP3_BOW_TRANS_POOL, _KP3_BOW_BASE_POOL = _build_kp3_bowtie_pools()
_KP3_FLIPPED_POOL = _build_kp3_flipped_pool()
_KP4_SHADOW_EXACT_POOL, _KP4_SHADOW_RND_POOL = _build_kp4_shadow_pools()
_KP4_RIVER_EXACT_POOL, _KP4_RIVER_DEC_POOL = _build_kp4_river_pools()
_KP4_CAPSTONE_POOL = _build_kp4_capstone_pool()


# ---------------------------------------------------------------------------
# Analytic Diagram Builders (Stage 0.6 + Option B + Zero Spoiler Arcs)
# ---------------------------------------------------------------------------


def build_nested_parallel_diagram(
    *,
    a_l: str,
    b_l: str,
    c_l: str,
    d_l: str,
    e_l: str,
    seed: int,
    t_ratio: float = 0.52,
    seg_labels: dict[str, str] | None = None,
    ang_labels: dict[str, str] | None = None,
    hl_ang: str | None = None,
    alt_text: str | None = None,
    fixed_upright: bool = False,
) -> dict[str, Any]:
    """Build a validated nested parallel-line triangle diagram (DE // BC, zero angle spoilers)."""
    s_lbls = seg_labels or {}
    a_lbls = ang_labels or {}
    clamped_t = max(0.40, min(0.64, float(t_ratio)))

    def _candidate(s: int, attempt: int) -> dict[str, Any]:
        rng = random.Random(s * 1009 + attempt * 83 + 17)
        rot_deg = 0.0 if fixed_upright else _stratified_rot(s, attempt, rng)
        flip_x = False if fixed_upright else bool((s + attempt) % 2 == 1)
        flip_y = False if fixed_upright else bool(((s // 2) + attempt) % 2 == 1)

        base_len = rng.uniform(168.0, 186.0)
        ang_b = rng.uniform(54.0, 68.0)
        ang_c = rng.uniform(46.0, 62.0)
        b_pt, c_pt, a_pt = solve_triangle_aas((110.0, 205.0), 0.0, base_len, ang_b, ang_c)
        d_pt = vec_add(a_pt, vec_scale(vec_sub(b_pt, a_pt), clamped_t))
        e_pt = vec_add(a_pt, vec_scale(vec_sub(c_pt, a_pt), clamped_t))
        tri_cent: Point2D = ((a_pt[0] + b_pt[0] + c_pt[0]) / 3.0, (a_pt[1] + b_pt[1] + c_pt[1]) / 3.0)

        points = {
            a_l: make_point(*a_pt, a_l, show_dot=True),
            b_l: make_point(*b_pt, b_l, show_dot=True),
            c_l: make_point(*c_pt, c_l, show_dot=True),
            d_l: make_point(*d_pt, d_l, show_dot=True),
            e_l: make_point(*e_pt, e_l, show_dot=True),
        }

        def _seg(p1_n: str, p2_n: str, pt1: Point2D, pt2: Point2D, ref_pt: Point2D, sid: str, *, par: int = 0, dist: float = 20.0) -> dict[str, Any]:
            lbl = s_lbls.get(sid)
            return make_segment(
                p1_n,
                p2_n,
                parallel_marks=par,
                label=lbl,
                label_offset=_outward_seg_offset(pt1, pt2, ref_pt, dist) if lbl else None,
                seg_id=sid,
            )

        segments = [
            _seg(a_l, d_l, a_pt, d_pt, tri_cent, "seg_ad"),
            _seg(d_l, b_l, d_pt, b_pt, tri_cent, "seg_db"),
            _seg(a_l, e_l, a_pt, e_pt, tri_cent, "seg_ae"),
            _seg(e_l, c_l, e_pt, c_pt, tri_cent, "seg_ec"),
            _seg(d_l, e_l, d_pt, e_pt, b_pt, "seg_de", par=1, dist=16.0),
            _seg(b_l, c_l, b_pt, c_pt, a_pt, "seg_bc", par=1, dist=20.0),
        ]
        polygons = [
            make_polygon([a_l, b_l, c_l], fill="rgba(59, 130, 246, 0.06)"),
            make_polygon([a_l, d_l, e_l], fill="rgba(16, 185, 129, 0.10)"),
        ]
        ang_defs = (
            ("ang_a", a_l, b_l, c_l),
            ("ang_b", b_l, a_l, c_l),
            ("ang_c", c_l, a_l, b_l),
            ("ang_ade", d_l, a_l, e_l),
            ("ang_aed", e_l, a_l, d_l),
        )
        angles: list[dict[str, Any]] = []
        for aid, v_n, r1_n, r2_n in ang_defs:
            lbl = a_lbls.get(aid)
            if lbl is None:
                continue
            angles.append(
                make_angle(
                    v_n,
                    r1_n,
                    r2_n,
                    arc_count=0,
                    radius=22.0,
                    label=lbl,
                    highlight=(hl_ang == aid),
                    angle_id=aid,
                )
            )

        raw = build_diagram_spec(
            points=points,
            segments=segments,
            polygons=polygons,
            angles=angles,
            alt_text=alt_text or f"Nested triangles {a_l}{d_l}{e_l} and {a_l}{b_l}{c_l} with {d_l}{e_l} parallel to {b_l}{c_l}.",
        )
        return transform_diagram_spec(raw, rotation_deg=rot_deg, flip_x=flip_x, flip_y=flip_y, margin=22.0)

    return build_validated_diagram(seed, _candidate, max_attempts=36)


def build_bowtie_similar_diagram(
    *,
    a_l: str,
    b_l: str,
    c_l: str,
    d_l: str,
    e_l: str,
    seed: int,
    scale_k: float = 1.45,
    right_angled: bool = False,
    seg_labels: dict[str, str] | None = None,
    ang_labels: dict[str, str] | None = None,
    hl_ang: str | None = None,
    alt_text: str | None = None,
    fixed_upright: bool = False,
) -> dict[str, Any]:
    """Build a validated bowtie similar-triangle diagram (AB // DE meeting at C; zero vert-opp spoilers)."""
    s_lbls = seg_labels or {}
    a_lbls = ang_labels or {}
    vis_k = max(1.22, min(1.62, float(scale_k)))

    def _candidate(s: int, attempt: int) -> dict[str, Any]:
        rng = random.Random(s * 1013 + attempt * 79 + 29)
        rot_deg = 0.0 if fixed_upright else _stratified_rot(s, attempt, rng)
        flip_x = False if fixed_upright else bool((s + attempt) % 2 == 1)
        flip_y = False if fixed_upright else bool(((s // 2) + attempt) % 2 == 1)

        centre: Point2D = (195.0, 130.0)
        if right_angled:
            # Exact right angles at B and D: B-C-D horizontal, AB vertical up, DE vertical down -> AB // ED
            leg_bc = rng.uniform(62.0, 74.0)
            leg_ab = rng.uniform(56.0, 68.0)
            b_pt: Point2D = (centre[0] - leg_bc, centre[1])
            a_pt: Point2D = (b_pt[0], b_pt[1] - leg_ab)
            d_pt = vec_add(centre, vec_scale(vec_sub(centre, b_pt), vis_k))
            e_pt = vec_add(centre, vec_scale(vec_sub(centre, a_pt), vis_k))
        else:
            ang_c = rng.uniform(48.0, 62.0)
            ang_a = rng.uniform(52.0, 68.0)
            arm_ca = rng.uniform(76.0, 88.0)
            _, a_pt, b_pt = solve_triangle_aas(centre, 148.0, arm_ca, ang_c, ang_a)
            e_pt = vec_add(centre, vec_scale(vec_sub(centre, a_pt), vis_k))
            d_pt = vec_add(centre, vec_scale(vec_sub(centre, b_pt), vis_k))

        points = {
            a_l: make_point(*a_pt, a_l, show_dot=True),
            b_l: make_point(*b_pt, b_l, show_dot=True),
            c_l: make_point(*centre, c_l, show_dot=True),
            d_l: make_point(*d_pt, d_l, show_dot=True),
            e_l: make_point(*e_pt, e_l, show_dot=True),
        }

        def _seg(p1_n: str, p2_n: str, pt1: Point2D, pt2: Point2D, ref_pt: Point2D, sid: str, *, par: int = 0, dist: float = 19.0) -> dict[str, Any]:
            lbl = s_lbls.get(sid)
            return make_segment(
                p1_n,
                p2_n,
                parallel_marks=par,
                label=lbl,
                label_offset=_outward_seg_offset(pt1, pt2, ref_pt, dist) if lbl else None,
                seg_id=sid,
            )

        par_mark = 0 if right_angled else 1
        # Note: vector (a->b) and vector (d->e) point in the exact same direction!
        segments = [
            _seg(c_l, a_l, centre, a_pt, b_pt, "seg_ac"),
            _seg(c_l, b_l, centre, b_pt, a_pt, "seg_bc"),
            _seg(c_l, e_l, centre, e_pt, d_pt, "seg_ec"),
            _seg(c_l, d_l, centre, d_pt, e_pt, "seg_dc"),
            _seg(a_l, b_l, a_pt, b_pt, centre, "seg_ab", par=par_mark, dist=20.0),
            _seg(d_l, e_l, d_pt, e_pt, centre, "seg_de", par=par_mark, dist=20.0),
        ]
        polygons = [
            make_polygon([a_l, b_l, c_l], fill="rgba(59, 130, 246, 0.08)"),
            make_polygon([e_l, d_l, c_l], fill="rgba(16, 185, 129, 0.08)"),
        ]
        angles: list[dict[str, Any]] = []
        if right_angled:
            angles.append(make_angle(b_l, a_l, c_l, kind="right", radius=11.0, angle_id="ang_right_b"))
            angles.append(make_angle(d_l, e_l, c_l, kind="right", radius=12.0, angle_id="ang_right_d"))
        ang_defs = (
            ("ang_a", a_l, b_l, c_l),
            ("ang_b", b_l, a_l, c_l),
            ("ang_e", e_l, d_l, c_l),
            ("ang_d", d_l, e_l, c_l),
            ("ang_c1", c_l, a_l, b_l),
        )
        for aid, v_n, r1_n, r2_n in ang_defs:
            lbl = a_lbls.get(aid)
            if lbl is None:
                continue
            angles.append(
                make_angle(
                    v_n,
                    r1_n,
                    r2_n,
                    arc_count=0,
                    radius=20.0,
                    label=lbl,
                    highlight=(hl_ang == aid),
                    angle_id=aid,
                )
            )

        raw = build_diagram_spec(
            points=points,
            segments=segments,
            polygons=polygons,
            angles=angles,
            alt_text=alt_text or f"Bowtie triangles {a_l}{b_l}{c_l} and {e_l}{d_l}{c_l} meeting at {c_l}.",
        )
        return transform_diagram_spec(raw, rotation_deg=rot_deg, flip_x=flip_x, flip_y=flip_y, margin=22.0)

    return build_validated_diagram(seed, _candidate, max_attempts=36)


def build_flipped_nonparallel_diagram(
    *,
    a_l: str,
    b_l: str,
    c_l: str,
    d_l: str,
    e_l: str,
    mode: str,
    seed: int,
    seg_labels: dict[str, str] | None = None,
    ang_labels: dict[str, str] | None = None,
    hl_ang: str | None = None,
    alt_text: str | None = None,
    fixed_upright: bool = False,
) -> dict[str, Any]:
    """Build a validated flipped non-parallel nested triangle diagram (△ABC ||| △AED).

    D lies on AB, E lies on AC, and DE is distinctly non-parallel to BC.
    - mode == 'dot': marks ONLY equal angle group ∠AED = ∠ABC (Option B compliant).
    - mode == 'right': exact right angles ∠ABC = 90° and ∠AED = 90° with D on AB, E on AC.
    """
    s_lbls = seg_labels or {}
    a_lbls = ang_labels or {}

    def _candidate(s: int, attempt: int) -> dict[str, Any]:
        rng = random.Random(s * 1019 + attempt * 89 + 41)
        rot_deg = 0.0 if fixed_upright else _stratified_rot(s, attempt, rng)
        flip_x = False if fixed_upright else bool((s + attempt) % 2 == 1)
        flip_y = False if fixed_upright else bool(((s // 2) + attempt) % 2 == 1)

        if mode == "right":
            # Exact Euclidean right-angled flipped triangles: ∠ABC = 90° and ∠AED = 90°
            l_ab = rng.uniform(164.0, 182.0)
            l_bc = rng.uniform(96.0, 112.0)
            a_pt: Point2D = (70.0, 196.0)
            b_pt: Point2D = (a_pt[0] + l_ab, a_pt[1])
            c_pt: Point2D = (b_pt[0], b_pt[1] - l_bc)
            l_ac_sq = l_ab * l_ab + l_bc * l_bc
            t_e = rng.uniform(0.42, 0.50)
            e_pt = vec_add(a_pt, vec_scale(vec_sub(c_pt, a_pt), t_e))
            t_d = (t_e * l_ac_sq) / (l_ab * l_ab)
            d_pt = vec_add(a_pt, vec_scale(vec_sub(b_pt, a_pt), t_d))
        else:
            # Exact Euclidean antiparallel construction: |AD|/|AC| = |AE|/|AB| = k -> △AED ||| △ABC
            ab_px = rng.uniform(176.0, 194.0)
            ac_px = ab_px * rng.uniform(0.72, 0.78)
            bc_px = ab_px * rng.uniform(0.68, 0.76)
            a_pt, b_pt, c_pt = solve_triangle_sss((86.0, 188.0), -14.0, ab_px, ac_px, bc_px)
            k_vis = rng.uniform(0.50, 0.55)
            t_d = k_vis * (ac_px / ab_px)  # ~0.39 along AB
            t_e = k_vis * (ab_px / ac_px)  # ~0.70 along AC -> unmistakable non-parallel tilt!
            d_pt = vec_add(a_pt, vec_scale(vec_sub(b_pt, a_pt), t_d))
            e_pt = vec_add(a_pt, vec_scale(vec_sub(c_pt, a_pt), t_e))

        tri_cent: Point2D = ((a_pt[0] + b_pt[0] + c_pt[0]) / 3.0, (a_pt[1] + b_pt[1] + c_pt[1]) / 3.0)
        points = {
            a_l: make_point(*a_pt, a_l, show_dot=True),
            b_l: make_point(*b_pt, b_l, show_dot=True),
            c_l: make_point(*c_pt, c_l, show_dot=True),
            d_l: make_point(*d_pt, d_l, show_dot=True),
            e_l: make_point(*e_pt, e_l, show_dot=True),
        }

        def _seg(p1_n: str, p2_n: str, pt1: Point2D, pt2: Point2D, ref_pt: Point2D, sid: str, *, dist: float = 19.0) -> dict[str, Any]:
            lbl = s_lbls.get(sid)
            return make_segment(
                p1_n,
                p2_n,
                label=lbl,
                label_offset=_outward_seg_offset(pt1, pt2, ref_pt, dist) if lbl else None,
                seg_id=sid,
            )

        segments = [
            _seg(a_l, d_l, a_pt, d_pt, tri_cent, "seg_ad"),
            _seg(d_l, b_l, d_pt, b_pt, tri_cent, "seg_db"),
            _seg(a_l, e_l, a_pt, e_pt, tri_cent, "seg_ae"),
            _seg(e_l, c_l, e_pt, c_pt, tri_cent, "seg_ec"),
            _seg(d_l, e_l, d_pt, e_pt, b_pt, "seg_de", dist=16.0),
            _seg(b_l, c_l, b_pt, c_pt, a_pt, "seg_bc", dist=19.0),
        ]
        polygons = [
            make_polygon([a_l, b_l, c_l], fill="rgba(59, 130, 246, 0.06)"),
            make_polygon([a_l, d_l, e_l], fill="rgba(245, 158, 11, 0.10)"),
        ]
        angles: list[dict[str, Any]] = []
        if mode == "right":
            angles.append(make_angle(b_l, a_l, c_l, kind="right", radius=12.0, angle_id="ang_right_b"))
            angles.append(make_angle(e_l, a_l, d_l, kind="right", radius=11.0, angle_id="ang_right_e"))
        else:
            angles.append(
                make_angle(
                    b_l, a_l, c_l, arc_count=1, radius=19.0, marker="dot", equal_group="eq_flip",
                    highlight=True, angle_id="ang_b_dot",
                )
            )
            angles.append(
                make_angle(
                    e_l, a_l, d_l, arc_count=1, radius=18.0, marker="dot", equal_group="eq_flip",
                    highlight=True, angle_id="ang_e_dot",
                )
            )
        ang_defs = (
            ("ang_a", a_l, b_l, c_l),
            ("ang_c", c_l, a_l, b_l),
            ("ang_ade", d_l, a_l, e_l),
        )
        for aid, v_n, r1_n, r2_n in ang_defs:
            lbl = a_lbls.get(aid)
            if lbl is None:
                continue
            angles.append(
                make_angle(
                    v_n,
                    r1_n,
                    r2_n,
                    arc_count=0,
                    radius=22.0,
                    label=lbl,
                    highlight=(hl_ang == aid),
                    angle_id=aid,
                )
            )

        raw = build_diagram_spec(
            points=points,
            segments=segments,
            polygons=polygons,
            angles=angles,
            alt_text=alt_text or f"Flipped overlapping triangles {a_l}{b_l}{c_l} and {a_l}{e_l}{d_l} sharing vertex {a_l} with non-parallel segment {d_l}{e_l}.",
        )
        return transform_diagram_spec(raw, rotation_deg=rot_deg, flip_x=flip_x, flip_y=flip_y, margin=22.0)

    return build_validated_diagram(seed, _candidate, max_attempts=36)


def build_shadow_right_pair_diagram(
    *,
    a_l: str,
    b_l: str,
    c_l: str,
    d_l: str,
    e_l: str,
    f_l: str,
    seed: int,
    h1_lbl: str,
    s1_lbl: str,
    h2_lbl: str,
    s2_lbl: str,
    alt_text: str | None = None,
    fixed_upright: bool = False,
) -> dict[str, Any]:
    """Build a validated upright sun-shadow right-angled similar triangle pair (shadow_right_pair)."""

    def _candidate(s: int, attempt: int) -> dict[str, Any]:
        rng = random.Random(s * 1021 + attempt * 73 + 53)
        flip_x = False if fixed_upright else bool((s + attempt) % 2 == 1)
        # Keep tall-enough aspect ratio so vertical scaling centres the pair with wide side margins for labels
        sm_h = rng.uniform(70.0, 78.0)
        sm_s = rng.uniform(54.0, 62.0)
        k_vis = rng.uniform(1.62, 1.78)
        lg_h = sm_h * k_vis
        lg_s = sm_s * k_vis
        gap = rng.uniform(46.0, 54.0)
        ground_y = 206.0
        x_left = 72.0

        b_pt: Point2D = (x_left, ground_y)
        a_pt: Point2D = (x_left, ground_y - sm_h)
        c_pt: Point2D = (x_left + sm_s, ground_y)

        x_right = c_pt[0] + gap
        e_pt: Point2D = (x_right, ground_y)
        d_pt: Point2D = (x_right, ground_y - lg_h)
        f_pt: Point2D = (x_right + lg_s, ground_y)

        sm_cent: Point2D = ((a_pt[0] + b_pt[0] + c_pt[0]) / 3.0, (a_pt[1] + b_pt[1] + c_pt[1]) / 3.0)
        lg_cent: Point2D = ((d_pt[0] + e_pt[0] + f_pt[0]) / 3.0, (d_pt[1] + e_pt[1] + f_pt[1]) / 3.0)

        points = {
            a_l: make_point(*a_pt, a_l, show_dot=True),
            b_l: make_point(*b_pt, b_l, show_dot=True),
            c_l: make_point(*c_pt, c_l, show_dot=True),
            d_l: make_point(*d_pt, d_l, show_dot=True),
            e_l: make_point(*e_pt, e_l, show_dot=True),
            f_l: make_point(*f_pt, f_l, show_dot=True),
        }
        segments = [
            make_segment(
                a_l, b_l, label=h1_lbl,
                label_offset=_outward_seg_offset(a_pt, b_pt, sm_cent, 28.0), seg_id="seg_h1",
            ),
            make_segment(
                b_l, c_l, label=s1_lbl,
                label_offset=_outward_seg_offset(b_pt, c_pt, sm_cent, 20.0), seg_id="seg_s1",
            ),
            make_segment(a_l, c_l, style="dashed", parallel_marks=1, seg_id="seg_ray1"),
            make_segment(c_l, e_l, style="dashed", seg_id="seg_ground"),
            make_segment(
                d_l, e_l, label=h2_lbl,
                label_offset=_outward_seg_offset(d_pt, e_pt, lg_cent, 28.0), seg_id="seg_h2",
            ),
            make_segment(
                e_l, f_l, label=s2_lbl,
                label_offset=_outward_seg_offset(e_pt, f_pt, lg_cent, 20.0), seg_id="seg_s2",
            ),
            make_segment(d_l, f_l, style="dashed", parallel_marks=1, seg_id="seg_ray2"),
        ]
        polygons = [
            make_polygon([a_l, b_l, c_l], fill="rgba(59, 130, 246, 0.08)"),
            make_polygon([d_l, e_l, f_l], fill="rgba(16, 185, 129, 0.08)"),
        ]
        angles = [
            make_angle(b_l, a_l, c_l, kind="right", radius=11.0, angle_id="ang_right_b"),
            make_angle(e_l, d_l, f_l, kind="right", radius=13.0, angle_id="ang_right_e"),
        ]
        raw = build_diagram_spec(
            points=points,
            segments=segments,
            polygons=polygons,
            angles=angles,
            alt_text=alt_text or f"Two upright right-angled similar shadow triangles {a_l}{b_l}{c_l} and {d_l}{e_l}{f_l} with parallel sun rays.",
        )
        return transform_diagram_spec(raw, rotation_deg=0.0, flip_x=flip_x, flip_y=False, margin=24.0)

    return build_validated_diagram(seed, _candidate, max_attempts=36)


def build_pythagoras_similar_pair_diagram(
    *,
    a_l: str,
    b_l: str,
    c_l: str,
    d_l: str,
    e_l: str,
    f_l: str,
    seed: int,
    seg_labels: dict[str, str],
    alt_text: str | None = None,
    fixed_upright: bool = False,
) -> dict[str, Any]:
    """Build two similar right-angled triangles (∠B = ∠E = 90°, ∠A = ∠D equal dot group) for KP 4 Capstone."""

    def _candidate(s: int, attempt: int) -> dict[str, Any]:
        rng = random.Random(s * 1031 + attempt * 71 + 61)
        rot1 = 0.0 if fixed_upright else _stratified_rot(s, attempt, rng)
        rot2 = 0.0 if fixed_upright else (rot1 + rng.uniform(45.0, 310.0)) % 360.0
        mirror2 = False if fixed_upright else bool((s + attempt) % 2 == 1)
        flip_sides = False if fixed_upright else bool(((s // 2) + attempt) % 2 == 1)

        leg1_sm = rng.uniform(54.0, 64.0)
        leg2_sm = rng.uniform(72.0, 84.0)
        k_vis = rng.uniform(1.24, 1.38)
        b0: Point2D = (0.0, 0.0)
        a0: Point2D = (0.0, -leg1_sm)
        c0: Point2D = (leg2_sm, 0.0)
        c_sm = ((a0[0] + b0[0] + c0[0]) / 3.0, (a0[1] + b0[1] + c0[1]) / 3.0)

        t1_loc = [rotate_point(vec_sub(p, c_sm), (0.0, 0.0), rot1) for p in (a0, b0, c0)]
        t2_raw = [(vec_sub(p, c_sm)[0] * k_vis, vec_sub(p, c_sm)[1] * k_vis) for p in (a0, b0, c0)]
        if mirror2:
            t2_raw = [(-p[0], p[1]) for p in t2_raw]
        t2_loc = [rotate_point(p, (0.0, 0.0), rot2) for p in t2_raw]

        left_c = (108.0, 130.0)
        right_c = (302.0, 130.0)
        if flip_sides:
            left_c, right_c = right_c, left_c

        a_pt, b_pt, c_pt = [vec_add(p, left_c) for p in t1_loc]
        d_pt, e_pt, f_pt = [vec_add(p, right_c) for p in t2_loc]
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
            lbl = seg_labels.get(sid)
            return make_segment(
                p1_n, p2_n, label=lbl,
                label_offset=_outward_seg_offset(pt1, pt2, cent, 18.0) if lbl else None,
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
        polygons = [
            make_polygon([a_l, b_l, c_l], fill="rgba(14, 165, 233, 0.08)"),
            make_polygon([d_l, e_l, f_l], fill="rgba(245, 158, 11, 0.08)"),
        ]
        angles = [
            make_angle(b_l, a_l, c_l, kind="right", radius=11.0, angle_id="ang_right_b"),
            make_angle(e_l, d_l, f_l, kind="right", radius=12.0, angle_id="ang_right_e"),
            make_angle(
                a_l, b_l, c_l, arc_count=1, radius=18.0, marker="dot", equal_group="eq_acute",
                angle_id="ang_a_dot",
            ),
            make_angle(
                d_l, e_l, f_l, arc_count=1, radius=20.0, marker="dot", equal_group="eq_acute",
                angle_id="ang_d_dot",
            ),
        ]
        raw = build_diagram_spec(
            points=points,
            segments=segments,
            polygons=polygons,
            angles=angles,
            alt_text=alt_text or f"Two similar right-angled triangles {a_l}{b_l}{c_l} and {d_l}{e_l}{f_l} with right angles at {b_l} and {e_l}.",
        )
        return transform_diagram_spec(raw, rotation_deg=0.0, margin=22.0)

    return build_validated_diagram(seed, _candidate, max_attempts=40)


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

    # --- KP 1: Complex Topologies & Corresponding Ratio Setup MCQ ---
    if task_id == "complex_similarity_setup_mcq":
        sv = sub_variant or (
            "nested_full_side_ratio",
            "bowtie_vertex_order",
            "flipped_vertex_order",
            "bowtie_transversal_ratio",
            "flipped_side_ratio",
        )[occ % 5]
        a_l, b_l, c_l, d_l, e_l = _FIVE_VERTEX_POOLS[(s_val * 5 + occ * 3 + 2) % len(_FIVE_VERTEX_POOLS)]
        ang_a, ang_b, ang_c = pick_from_pool(_SCALENE_PROOF_ANGLES, NODE_ID, seed, rng, salt=83, occ=occ)
        ad_v, db_v, de_v, bc_dec, _, ab_dec = pick_from_pool(_KP2_OUTER_POOL, NODE_ID, seed, rng, salt=89, occ=occ)
        exact_bow = tuple(row for row in _KP3_BOW_TRANS_POOL if not row[5])
        bow_ac, bow_bc, bow_ec, bow_dc, _, _ = pick_from_pool(exact_bow, NODE_ID, seed, rng, salt=97, occ=occ)
        fl_ae, fl_ad, fl_ab, fl_ac, _ = pick_from_pool(_KP3_FLIPPED_POOL, NODE_ID, seed, rng, salt=101, occ=occ)
        return {
            "sub_variant": sv,
            "a_l": a_l,
            "b_l": b_l,
            "c_l": c_l,
            "d_l": d_l,
            "e_l": e_l,
            "ang_a": ang_a,
            "ang_b": ang_b,
            "ang_c": ang_c,
            "ad_val": ad_v,
            "db_val": db_v,
            "ab_val": int(ab_dec),
            "de_val": de_v,
            "bc_str": str(bc_dec),
            "bow_ac": bow_ac,
            "bow_bc": bow_bc,
            "bow_ec": bow_ec,
            "bow_dc_str": str(bow_dc),
            "fl_ae": fl_ae,
            "fl_ad": fl_ad,
            "fl_ab": fl_ab,
            "fl_db": fl_ab - fl_ad,
            "fl_ac_str": str(fl_ac),
            "we_var": _pick_safe_variable(rng, (a_l, b_l, c_l, d_l, e_l)),
        }

    # --- KP 2A: Nested Parallel Proof ---
    if task_id == "nested_parallel_proof_sr":
        a_l, b_l, c_l, d_l, e_l = _FIVE_VERTEX_POOLS[(s_val * 5 + occ * 3) % len(_FIVE_VERTEX_POOLS)]
        ang_a, ang_b, ang_c = pick_from_pool(_SCALENE_PROOF_ANGLES, NODE_ID, seed, rng, salt=11, occ=occ)
        return {
            "sub_variant": sub_variant or "nested_parallel_aaa",
            "a_l": a_l,
            "b_l": b_l,
            "c_l": c_l,
            "d_l": d_l,
            "e_l": e_l,
            "ang_a": ang_a,
            "ang_b": ang_b,
            "ang_c": ang_c,
            "we_var": _pick_safe_variable(rng, (a_l, b_l, c_l, d_l, e_l)),
        }

    # --- KP 2B: Bowtie Parallel Proof ---
    if task_id == "bowtie_parallel_proof_sr":
        a_l, b_l, c_l, d_l, e_l = _FIVE_VERTEX_POOLS[(s_val * 7 + occ * 5 + 1) % len(_FIVE_VERTEX_POOLS)]
        ang_a, ang_b, ang_c = pick_from_pool(_SCALENE_PROOF_ANGLES, NODE_ID, seed, rng, salt=13, occ=occ)
        return {
            "sub_variant": sub_variant or "bowtie_parallel_aaa",
            "a_l": a_l,
            "b_l": b_l,
            "c_l": c_l,
            "d_l": d_l,
            "e_l": e_l,
            "ang_a": ang_a,
            "ang_b": ang_b,
            "ang_c": ang_c,
            "we_var": _pick_safe_variable(rng, (a_l, b_l, c_l, d_l, e_l)),
        }

    # --- KP 3A: Flipped Non-Parallel Proof (Given Dot Angles) ---
    if task_id == "flipped_common_angle_proof_sr":
        a_l, b_l, c_l, d_l, e_l = _FIVE_VERTEX_POOLS[(s_val * 3 + occ * 7 + 2) % len(_FIVE_VERTEX_POOLS)]
        ang_a, ang_b, ang_c = pick_from_pool(_SCALENE_PROOF_ANGLES, NODE_ID, seed, rng, salt=19, occ=occ)
        return {
            "sub_variant": sub_variant or "given_dot",
            "a_l": a_l,
            "b_l": b_l,
            "c_l": c_l,
            "d_l": d_l,
            "e_l": e_l,
            "ang_a": ang_a,
            "ang_b": ang_b,
            "ang_c": ang_c,
            "we_var": _pick_safe_variable(rng, (a_l, b_l, c_l, d_l, e_l)),
        }

    # --- KP 3B: Flipped Right-Angled Proof (90° Given Right Angles) ---
    if task_id == "flipped_right_angle_proof_sr":
        a_l, b_l, c_l, d_l, e_l = _FIVE_VERTEX_POOLS[(s_val * 7 + occ * 3 + 5) % len(_FIVE_VERTEX_POOLS)]
        ang_a = int(pick_from_pool(_RIGHT_PROOF_ACUTE, NODE_ID, seed, rng, salt=17, occ=occ))
        ang_b = 90
        ang_c = 90 - ang_a
        return {
            "sub_variant": sub_variant or "right_angle",
            "a_l": a_l,
            "b_l": b_l,
            "c_l": c_l,
            "d_l": d_l,
            "e_l": e_l,
            "ang_a": ang_a,
            "ang_b": ang_b,
            "ang_c": ang_c,
            "we_var": _pick_safe_variable(rng, (a_l, b_l, c_l, d_l, e_l)),
        }

    # --- KP 2A: Nested Parallel Find Base (Full Side) ---
    if task_id == "nested_find_base_full_side_sr":
        sv = sub_variant or ("find_outer_base" if occ % 2 == 0 else "find_inner_base")
        a_l, b_l, c_l, d_l, e_l = _FIVE_VERTEX_POOLS[(s_val * 5 + occ * 3 + 3) % len(_FIVE_VERTEX_POOLS)]
        pool = _KP2_OUTER_POOL if sv == "find_outer_base" else _KP2_INNER_POOL
        ad_v, db_v, given_base, x_dec, split_trap, ab_dec = pick_from_pool(
            pool, NODE_ID, seed, rng, salt=23 if sv == "find_outer_base" else 29, occ=occ
        )
        var = _pick_safe_variable(rng, (a_l, b_l, c_l, d_l, e_l))
        return {
            "sub_variant": sv,
            "a_l": a_l,
            "b_l": b_l,
            "c_l": c_l,
            "d_l": d_l,
            "e_l": e_l,
            "ad_val": ad_v,
            "db_val": db_v,
            "ab_val": int(ab_dec),
            "given_base": given_base,
            "x_val_str": str(x_dec),
            "x_val": float(x_dec),
            "split_trap_val": float(split_trap),
            "unknown_var": var,
            "require_degree_symbol": False,
            "answer_unit": "cm",
        }

    # --- KP 2B: Nested Parallel Find Lower Sub-Segment DB ---
    if task_id == "nested_find_subsegment_sr":
        sv = sub_variant or ("exact_int" if occ % 2 == 0 else "decimal_half")
        a_l, b_l, c_l, d_l, e_l = _FIVE_VERTEX_POOLS[(s_val * 7 + occ * 5 + 4) % len(_FIVE_VERTEX_POOLS)]
        pool = _KP2_SUB_INT_POOL if sv == "exact_int" else _KP2_SUB_HALF_POOL
        ad_v, de_v, bc_v, db_dec, ab_dec = pick_from_pool(
            pool, NODE_ID, seed, rng, salt=31 if sv == "exact_int" else 37, occ=occ
        )
        var = _pick_safe_variable(rng, (a_l, b_l, c_l, d_l, e_l))
        return {
            "sub_variant": sv,
            "a_l": a_l,
            "b_l": b_l,
            "c_l": c_l,
            "d_l": d_l,
            "e_l": e_l,
            "ad_val": ad_v,
            "de_val": de_v,
            "bc_val": bc_v,
            "ab_val_str": str(ab_dec),
            "x_val_str": str(db_dec),
            "x_val": float(db_dec),
            "full_side_trap_val": float(ab_dec),
            "unknown_var": var,
            "require_degree_symbol": False,
            "answer_unit": "cm",
        }

    # --- KP 3A: Bowtie Parallel Unknown Side ---
    if task_id == "bowtie_unknown_side_sr":
        sv = sub_variant or ("find_transversal_seg" if occ % 2 == 0 else "find_parallel_base")
        a_l, b_l, c_l, d_l, e_l = _FIVE_VERTEX_POOLS[(s_val * 5 + occ * 7 + 5) % len(_FIVE_VERTEX_POOLS)]
        var = _pick_safe_variable(rng, (a_l, b_l, c_l, d_l, e_l))
        if sv == "find_transversal_seg":
            ac_v, bc_v, ec_v, x_dec, trap_dec, is_rnd = pick_from_pool(
                _KP3_BOW_TRANS_POOL, NODE_ID, seed, rng, salt=41, occ=occ
            )
            ab_v = 0
        else:
            ac_v, bc_v, ec_v, ab_v, x_dec, trap_dec, is_rnd = pick_from_pool(
                _KP3_BOW_BASE_POOL, NODE_ID, seed, rng, salt=43, occ=occ
            )
        return {
            "sub_variant": sv,
            "a_l": a_l,
            "b_l": b_l,
            "c_l": c_l,
            "d_l": d_l,
            "e_l": e_l,
            "ac_val": ac_v,
            "bc_val": bc_v,
            "ec_val": ec_v,
            "ab_val": ab_v,
            "is_rounded_2dp": bool(is_rnd),
            "x_val_str": str(x_dec),
            "x_val": float(x_dec),
            "crossed_trap_val": float(trap_dec),
            "unknown_var": var,
            "require_degree_symbol": False,
            "answer_unit": "cm",
        }

    # --- KP 3B: Flipped Non-Parallel / Right-Angled Unknown Side ---
    if task_id == "flipped_unknown_side_sr":
        sv = sub_variant or ("flipped_dot_angle" if occ % 2 == 0 else "flipped_right_angle")
        a_l, b_l, c_l, d_l, e_l = _FIVE_VERTEX_POOLS[(s_val * 3 + occ * 5 + 6) % len(_FIVE_VERTEX_POOLS)]
        ae_v, ad_v, ab_v, ac_dec, trap_dec = pick_from_pool(
            _KP3_FLIPPED_POOL, NODE_ID, seed, rng, salt=47 if sv == "flipped_dot_angle" else 53, occ=occ
        )
        var = _pick_safe_variable(rng, (a_l, b_l, c_l, d_l, e_l))
        return {
            "sub_variant": sv,
            "a_l": a_l,
            "b_l": b_l,
            "c_l": c_l,
            "d_l": d_l,
            "e_l": e_l,
            "ae_val": ae_v,
            "ad_val": ad_v,
            "ab_val": ab_v,
            "db_val": ab_v - ad_v,
            "x_val_str": str(ac_dec),
            "x_val": float(ac_dec),
            "parallel_trap_val": float(trap_dec),
            "unknown_var": var,
            "require_degree_symbol": False,
            "answer_unit": "cm",
        }

    # --- KP 4A: Indirect Measurement — Sun-Shadow ---
    if task_id == "indirect_measurement_shadow_sr":
        sv = sub_variant or ("shadow_exact" if occ % 2 == 0 else "shadow_rounded_2dp")
        a_l, b_l, c_l, d_l, e_l, f_l = _SIX_VERTEX_POOLS[(s_val * 5 + occ * 3) % len(_SIX_VERTEX_POOLS)]
        pool = _KP4_SHADOW_EXACT_POOL if sv == "shadow_exact" else _KP4_SHADOW_RND_POOL
        h1_dec, s1_dec, s2_dec, h2_dec, swap_dec = pick_from_pool(
            pool, NODE_ID, seed, rng, salt=59 if sv == "shadow_exact" else 61, occ=occ
        )
        contexts = (
            ("vertical pole", "tall tree"),
            ("learner", "school flagpole"),
            ("street sign", "library building"),
            ("fence post", "communication mast"),
            ("garden pole", "water tower"),
        )
        obj_small, obj_large = contexts[(s_val + occ) % len(contexts)]
        var = _pick_safe_variable(rng, (a_l, b_l, c_l, d_l, e_l, f_l), ("h", "x", "y", "k", "m"))
        return {
            "sub_variant": sv,
            "a_l": a_l,
            "b_l": b_l,
            "c_l": c_l,
            "d_l": d_l,
            "e_l": e_l,
            "f_l": f_l,
            "h1_str": str(h1_dec),
            "s1_str": str(s1_dec),
            "s2_str": str(s2_dec),
            "x_val_str": str(h2_dec),
            "x_val": float(h2_dec),
            "swap_trap_val": float(swap_dec),
            "obj_small": obj_small,
            "obj_large": obj_large,
            "unknown_var": var,
            "require_degree_symbol": False,
            "answer_unit": "m",
        }

    # --- KP 4B: Indirect Measurement — River-Width Bowtie ---
    if task_id == "indirect_measurement_river_bowtie_sr":
        sv = sub_variant or ("river_exact" if occ % 2 == 0 else "river_decimal")
        a_l, b_l, c_l, d_l, e_l = _FIVE_VERTEX_POOLS[(s_val * 7 + occ * 3 + 7) % len(_FIVE_VERTEX_POOLS)]
        pool = _KP4_RIVER_EXACT_POOL if sv == "river_exact" else _KP4_RIVER_DEC_POOL
        ed_v, cd_v, cb_v, ab_dec, trap_dec = pick_from_pool(
            pool, NODE_ID, seed, rng, salt=67 if sv == "river_exact" else 71, occ=occ
        )
        var = _pick_safe_variable(rng, (a_l, b_l, c_l, d_l, e_l), ("w", "x", "y", "d", "k"))
        return {
            "sub_variant": sv,
            "a_l": a_l,
            "b_l": b_l,
            "c_l": c_l,
            "d_l": d_l,
            "e_l": e_l,
            "ed_val": ed_v,
            "cd_val": cd_v,
            "cb_val": cb_v,
            "x_val_str": str(ab_dec),
            "x_val": float(ab_dec),
            "crossed_trap_val": float(trap_dec),
            "unknown_var": var,
            "require_degree_symbol": False,
            "answer_unit": "m",
        }

    # --- KP 4C: Pythagoras + Similarity Capstone ---
    if task_id == "similarity_pythagoras_capstone_sr":
        sv = sub_variant or ("find_hypotenuse" if occ % 2 == 0 else "find_leg")
        a_l, b_l, c_l, d_l, e_l, f_l = _SIX_VERTEX_POOLS[(s_val * 7 + occ * 5 + 2) % len(_SIX_VERTEX_POOLS)]
        a1, b1, c1, k_dec, a2, b2, c2 = pick_from_pool(
            _KP4_CAPSTONE_POOL, NODE_ID, seed, rng, salt=73 if sv == "find_hypotenuse" else 79, occ=occ
        )
        var = _pick_safe_variable(rng, (a_l, b_l, c_l, d_l, e_l, f_l))
        if sv == "find_hypotenuse":
            tri1_miss = c1
            x_dec = c2
        else:
            tri1_miss = b1
            x_dec = b2
        return {
            "sub_variant": sv,
            "a_l": a_l,
            "b_l": b_l,
            "c_l": c_l,
            "d_l": d_l,
            "e_l": e_l,
            "f_l": f_l,
            "a1": a1,
            "b1": b1,
            "c1": c1,
            "k_str": str(k_dec),
            "a2_str": str(a2),
            "b2_str": str(b2),
            "c2_str": str(c2),
            "tri1_missing_side": tri1_miss,
            "x_val_str": str(x_dec),
            "x_val": float(x_dec),
            "unknown_var": var,
            "require_degree_symbol": False,
            "answer_unit": "cm",
        }

    raise ValueError(f"Unsupported task_id '{task_id}' in {NODE_ID}")


# ---------------------------------------------------------------------------
# Formal 3-Statement ∠∠∠ Proof Payload Builder (KP 2 & KP 3)
# ---------------------------------------------------------------------------


def _build_aaa_proof_payload(
    task_id: str,
    params: dict[str, Any],
    rng: random.Random,
) -> dict[str, Any]:
    """Build 4-row two_part_proof StatementReasonSpec, canonical rows, and steps for KP 2 & KP 3."""
    a_l, b_l, c_l, d_l, e_l = params["a_l"], params["b_l"], params["c_l"], params["d_l"], params["e_l"]

    if task_id == "nested_parallel_proof_sr":
        tri1, tri2 = f"{a_l}{d_l}{e_l}", f"{a_l}{b_l}{c_l}"
        vmap = {a_l: a_l, d_l: b_l, e_l: c_l}
        bad_tri2s = _verify_and_build_similarity_distractors(tri1, tri2, vmap)

        corr_r = format_parallel_reason("corr", f"{d_l}{e_l}", f"{b_l}{c_l}")
        alt_r = format_parallel_reason("alt", f"{d_l}{e_l}", f"{b_l}{c_l}")
        co_r = format_parallel_reason("co-int", f"{d_l}{e_l}", f"{b_l}{c_l}")

        s1 = f"$\\angle {a_l} = \\angle {a_l}$"
        s2 = f"$\\angle {a_l}{d_l}{e_l} = \\angle {a_l}{b_l}{c_l}$"
        s3 = f"$\\angle {a_l}{e_l}{d_l} = \\angle {a_l}{c_l}{b_l}$"
        stmt_opts = [
            s1,
            s2,
            s3,
            f"$\\angle {a_l}{d_l}{e_l} = \\angle {a_l}{c_l}{b_l}$",
            f"$\\angle {a_l}{e_l}{d_l} = \\angle {a_l}{b_l}{c_l}$",
            f"$\\angle {b_l} = \\angle {c_l}$",
        ]
        r1_canon, r2_canon, r3_canon = "Common ∠", corr_r, corr_r
        r3_accepted = [corr_r, "sum of ∠s in △", "3rd ∠ of △"]
        bank = _build_reason_bank(
            ["Common ∠", corr_r, "sum of ∠s in △", "3rd ∠ of △", "∠∠∠"],
            (alt_r, co_r, "vert. opp. ∠s", "Given"),
            rng,
            min_size=7,
            max_size=7,
        )
        given_desc = f"${d_l}{e_l} \\parallel {b_l}{c_l}$ with ${d_l}$ on ${a_l}{b_l}$ and ${e_l}$ on ${a_l}{c_l}$"

    elif task_id == "bowtie_parallel_proof_sr":
        tri1, tri2 = f"{a_l}{b_l}{c_l}", f"{e_l}{d_l}{c_l}"
        vmap = {a_l: e_l, b_l: d_l, c_l: c_l}
        bad_tri2s = _verify_and_build_similarity_distractors(tri1, tri2, vmap)

        alt_r = format_parallel_reason("alt", f"{a_l}{b_l}", f"{d_l}{e_l}")
        corr_r = format_parallel_reason("corr", f"{a_l}{b_l}", f"{d_l}{e_l}")
        co_r = format_parallel_reason("co-int", f"{a_l}{b_l}", f"{d_l}{e_l}")

        s1 = f"$\\angle {a_l}{c_l}{b_l} = \\angle {e_l}{c_l}{d_l}$"
        s2 = f"$\\angle {a_l} = \\angle {e_l}$"
        s3 = f"$\\angle {b_l} = \\angle {d_l}$"
        stmt_opts = [
            s1,
            s2,
            s3,
            f"$\\angle {a_l} = \\angle {d_l}$",
            f"$\\angle {b_l} = \\angle {e_l}$",
            f"$\\angle {a_l} = \\angle {b_l}$",
        ]
        r1_canon, r2_canon, r3_canon = "vert. opp. ∠s", alt_r, alt_r
        r3_accepted = [alt_r, "sum of ∠s in △", "3rd ∠ of △"]
        bank = _build_reason_bank(
            ["vert. opp. ∠s", alt_r, "sum of ∠s in △", "3rd ∠ of △", "∠∠∠"],
            (corr_r, co_r, "Common ∠", "Given"),
            rng,
            min_size=7,
            max_size=7,
        )
        given_desc = f"straight lines ${a_l}{e_l}$ and ${b_l}{d_l}$ crossing at ${c_l}$ with ${a_l}{b_l} \\parallel {d_l}{e_l}$"

    else:  # flipped_common_angle_proof_sr or flipped_right_angle_proof_sr
        is_right = task_id == "flipped_right_angle_proof_sr"
        tri1, tri2 = f"{a_l}{b_l}{c_l}", f"{a_l}{e_l}{d_l}"
        vmap = {a_l: a_l, b_l: e_l, c_l: d_l}
        bad_tri2s = _verify_and_build_similarity_distractors(tri1, tri2, vmap)

        s1 = f"$\\angle {a_l} = \\angle {a_l}$"
        s2 = f"$\\angle {a_l}{b_l}{c_l} = \\angle {a_l}{e_l}{d_l}$"
        s3 = f"$\\angle {a_l}{c_l}{b_l} = \\angle {a_l}{d_l}{e_l}$"
        stmt_opts = [
            s1,
            s2,
            s3,
            f"$\\angle {a_l}{b_l}{c_l} = \\angle {a_l}{d_l}{e_l}$",
            f"$\\angle {a_l}{c_l}{b_l} = \\angle {a_l}{e_l}{d_l}$",
            f"$\\angle {b_l} = \\angle {c_l}$",
        ]
        r1_canon, r2_canon, r3_canon = "Common ∠", "Given", "sum of ∠s in △"
        r3_accepted = ["sum of ∠s in △", "3rd ∠ of △"]
        bank = _build_reason_bank(
            ["Common ∠", "Given", "sum of ∠s in △", "3rd ∠ of △", "∠∠∠"],
            ("vert. opp. ∠s", "sides in prop.", "||| △s"),
            rng,
            min_size=7,
            max_size=7,
        )
        if is_right:
            given_desc = (
                f"${d_l}$ on ${a_l}{b_l}$ and ${e_l}$ on ${a_l}{c_l}$ with "
                f"$\\angle {a_l}{b_l}{c_l} = 90^\\circ$ and $\\angle {a_l}{e_l}{d_l} = 90^\\circ$"
            )
        else:
            given_desc = f"${d_l}$ on ${a_l}{b_l}$, ${e_l}$ on ${a_l}{c_l}$, and $\\angle {a_l}{b_l}{c_l} = \\angle {a_l}{e_l}{d_l}$ (not parallel)"

    rng.shuffle(stmt_opts)
    concl_tex = f"$\\triangle {tri1} \\mid\\mid\\mid \\triangle {tri2}$"
    concl_opts = [concl_tex, *[f"$\\triangle {tri1} \\mid\\mid\\mid \\triangle {bt}$" for bt in bad_tri2s]]
    rng.shuffle(concl_opts)

    rows = [
        StatementReasonRowPrompt(
            row_id="r1",
            part=1,
            statement_prefix_latex=r"$\text{1.}$",
            statement_input_type="select_statement",
            statement_options=list(stmt_opts),
            statement_placeholder="Choose equal angle statement 1",
            require_reason=True,
        ),
        StatementReasonRowPrompt(
            row_id="r2",
            part=1,
            statement_prefix_latex=r"$\text{2.}$",
            statement_input_type="select_statement",
            statement_options=list(stmt_opts),
            statement_placeholder="Choose equal angle statement 2",
            require_reason=True,
        ),
        StatementReasonRowPrompt(
            row_id="r3",
            part=1,
            statement_prefix_latex=r"$\text{3.}$",
            statement_input_type="select_statement",
            statement_options=list(stmt_opts),
            statement_placeholder="Choose equal angle statement 3",
            require_reason=True,
            accepted_reasons=list(r3_accepted),
        ),
        StatementReasonRowPrompt(
            row_id="r4",
            part=1,
            statement_prefix_latex=r"$\therefore$",
            statement_input_type="select_statement",
            statement_options=list(concl_opts),
            statement_placeholder="Choose similarity conclusion",
            require_reason=True,
        ),
    ]
    proof_header_latex = f"In $\\triangle {tri1}$ and $\\triangle {tri2}$:"
    sr_spec = StatementReasonSpec(
        mode="two_part_proof",
        reason_bank=bank,
        rows=rows,
        proof_header_latex=proof_header_latex,
        unordered_proof_groups=[["r1", "r2", "r3"]],
    )
    canon_rows = [
        {"row_id": "r1", "statement": s1, "reason": r1_canon},
        {"row_id": "r2", "statement": s2, "reason": r2_canon},
        {"row_id": "r3", "statement": s3, "reason": r3_canon},
        {"row_id": "r4", "statement": concl_tex, "reason": "∠∠∠"},
    ]
    steps = [
        f"$\\text{{In }} \\triangle {tri1} \\text{{ and }} \\triangle {tri2}:$",
        f"${s1.strip('$')} \\quad ({_reason_to_latex(r1_canon)})$",
        f"${s2.strip('$')} \\quad ({_reason_to_latex(r2_canon)})$",
        f"${s3.strip('$')} \\quad ({_reason_to_latex(r3_canon)})$",
        f"$\\therefore \\triangle {tri1} \\mid\\mid\\mid \\triangle {tri2} \\quad (\\angle\\angle\\angle)$",
    ]
    return {
        "tri1": tri1,
        "tri2": tri2,
        "given_desc": given_desc,
        "sr_spec": sr_spec,
        "canon_rows": canon_rows,
        "steps": steps,
        "concl_tex": concl_tex,
        "concl_opts": concl_opts,
    }


# ---------------------------------------------------------------------------
# Problem Renderer (All 12 Tasks Across KP 1 – KP 4)
# ---------------------------------------------------------------------------


def _render_problem(
    task_id: str,
    params: dict[str, Any],
    rng: random.Random,
    *,
    seed: int,
) -> dict[str, Any]:
    # --- KP 1: Complex Topologies & Corresponding Ratio Setup MCQ ---
    if task_id == "complex_similarity_setup_mcq":
        sv = params["sub_variant"]
        a_l, b_l, c_l, d_l, e_l = params["a_l"], params["b_l"], params["c_l"], params["d_l"], params["e_l"]

        if sv == "nested_full_side_ratio":
            diagram = build_nested_parallel_diagram(
                a_l=a_l, b_l=b_l, c_l=c_l, d_l=d_l, e_l=e_l, seed=seed, t_ratio=0.52,
            )
            correct_lbl = f"$\\dfrac{{{a_l}{d_l}}}{{{a_l}{b_l}}} = \\dfrac{{{d_l}{e_l}}}{{{b_l}{c_l}}}$"
            trap_split = f"$\\dfrac{{{a_l}{d_l}}}{{{d_l}{b_l}}} = \\dfrac{{{d_l}{e_l}}}{{{b_l}{c_l}}}$"
            trap_inv = f"$\\dfrac{{{a_l}{d_l}}}{{{a_l}{b_l}}} = \\dfrac{{{b_l}{c_l}}}{{{d_l}{e_l}}}$"
            trap_lower = f"$\\dfrac{{{d_l}{b_l}}}{{{a_l}{b_l}}} = \\dfrac{{{d_l}{e_l}}}{{{b_l}{c_l}}}$"
            distractors = [trap_split, trap_inv, trap_lower]
            prompt = (
                f"In $\\triangle {a_l}{b_l}{c_l}$, ${d_l}$ lies on ${a_l}{b_l}$, ${e_l}$ lies on ${a_l}{c_l}$, "
                f"and ${d_l}{e_l} \\parallel {b_l}{c_l}$. Which proportional side ratio is mathematically valid?"
            )
            steps = [
                f"Since ${d_l}{e_l} \\parallel {b_l}{c_l}$, $\\triangle {a_l}{d_l}{e_l} \\mid\\mid\\mid \\triangle {a_l}{b_l}{c_l}$.",
                f"Always use the full side ${a_l}{b_l} = {a_l}{d_l} + {d_l}{b_l}$, never ${d_l}{b_l}$ alone.",
                f"$\\dfrac{{{a_l}{d_l}}}{{{a_l}{b_l}}} = \\dfrac{{{d_l}{e_l}}}{{{b_l}{c_l}}} \\quad (\\mid\\mid\\mid \\triangle\\text{{s}})$",
            ]
            hint1 = (
                f"Since ${d_l}{e_l} \\parallel {b_l}{c_l}$, the small top triangle is similar to the full outer triangle. "
                f"Compare full triangle sides (using ${a_l}{b_l} = {a_l}{d_l} + {d_l}{b_l}$), never the lower piece ${d_l}{b_l}$ alone."
            )
            hint2 = (
                f"Keep sides of $\\triangle {a_l}{d_l}{e_l}$ in both numerators and matching full sides of "
                f"$\\triangle {a_l}{b_l}{c_l}$ in both denominators."
            )
            misconceptions = {
                trap_split: (
                    f"Watch out for the split-segment trap: ${d_l}{b_l}$ is a trapezium piece, not a side of "
                    f"$\\triangle {a_l}{b_l}{c_l}$. Use the full side ${a_l}{b_l} = {a_l}{d_l} + {d_l}{b_l}$."
                ),
                trap_inv: "Keep sides from the smaller triangle in both numerators and larger triangle in both denominators.",
            }

        elif sv == "bowtie_vertex_order":
            tri1, tri2 = f"{a_l}{b_l}{c_l}", f"{e_l}{d_l}{c_l}"
            vmap = {a_l: e_l, b_l: d_l, c_l: c_l}
            bad_tri2s = _verify_and_build_similarity_distractors(tri1, tri2, vmap)
            diagram = build_bowtie_similar_diagram(
                a_l=a_l, b_l=b_l, c_l=c_l, d_l=d_l, e_l=e_l, seed=seed, scale_k=1.42,
            )
            correct_lbl = f"$\\triangle {tri1} \\mid\\mid\\mid \\triangle {tri2}$"
            distractors = [f"$\\triangle {tri1} \\mid\\mid\\mid \\triangle {bt}$" for bt in bad_tri2s]
            prompt = (
                f"In the bowtie diagram, straight lines ${a_l}{e_l}$ and ${b_l}{d_l}$ intersect at ${c_l}$ "
                f"with ${a_l}{b_l} \\parallel {d_l}{e_l}$. Which similarity statement gives the exact corresponding vertex order?"
            )
            steps = [
                f"Alternate angles match ${a_l} \\leftrightarrow {e_l}$ and ${b_l} \\leftrightarrow {d_l}$.",
                f"Vertically opposite angles at the crossing match ${c_l} \\leftrightarrow {c_l}$.",
                f"$\\therefore \\triangle {tri1} \\mid\\mid\\mid \\triangle {tri2} \\quad (\\angle\\angle\\angle)$",
            ]
            hint1 = (
                f"Trace the Z-shapes formed by ${a_l}{b_l} \\parallel {d_l}{e_l}$ along straight lines "
                f"${a_l}{e_l}$ and ${b_l}{d_l}$ to pair each angle with its equal alternate angle."
            )
            hint2 = f"Match ${a_l}$ with ${e_l}$, ${b_l}$ with ${d_l}$, and the shared crossing vertex ${c_l}$ with itself."
            misconceptions = {
                distractors[0]: "Alternate angles cross through the centre along each straight transversal — do not list vertices alphabetically.",
                distractors[1]: f"Check each vertex position: the shared crossing vertex ${c_l}$ must sit in the same position in both triangles.",
            }

        elif sv == "flipped_vertex_order":
            tri1, tri2 = f"{a_l}{b_l}{c_l}", f"{a_l}{e_l}{d_l}"
            vmap = {a_l: a_l, b_l: e_l, c_l: d_l}
            bad_tri2s = _verify_and_build_similarity_distractors(tri1, tri2, vmap)
            diagram = build_flipped_nonparallel_diagram(
                a_l=a_l, b_l=b_l, c_l=c_l, d_l=d_l, e_l=e_l, mode="dot", seed=seed,
            )
            correct_lbl = f"$\\triangle {tri1} \\mid\\mid\\mid \\triangle {tri2}$"
            distractors = [f"$\\triangle {tri1} \\mid\\mid\\mid \\triangle {bt}$" for bt in bad_tri2s]
            prompt = (
                f"In $\\triangle {a_l}{b_l}{c_l}$, ${d_l}$ lies on ${a_l}{b_l}$ and ${e_l}$ lies on ${a_l}{c_l}$ "
                f"with $\\angle {a_l}{b_l}{c_l} = \\angle {a_l}{e_l}{d_l}$ (not parallel). "
                "Which similarity statement gives the exact corresponding vertex order?"
            )
            steps = [
                f"Common ${a_l} \\leftrightarrow {a_l}$ and equal dot angles match ${b_l} \\leftrightarrow {e_l}$.",
                f"The remaining third angle pair matches ${c_l} \\leftrightarrow {d_l}$.",
                f"$\\therefore \\triangle {tri1} \\mid\\mid\\mid \\triangle {tri2} \\quad (\\angle\\angle\\angle)$",
            ]
            hint1 = (
                f"The inner segment ${d_l}{e_l}$ is not parallel to ${b_l}{c_l}$: match common vertex ${a_l}$ to itself, "
                "then match the two marked equal dot angles on opposite sides."
            )
            hint2 = f"Pair ${a_l} \\leftrightarrow {a_l}$, ${b_l} \\leftrightarrow {e_l}$, and ${c_l} \\leftrightarrow {d_l}$."
            misconceptions = {
                distractors[0]: "The inner line is not parallel to the base — follow the marked equal angles rather than pairing vertices on the same side.",
                distractors[1]: f"Keep the shared apex vertex ${a_l}$ in the exact same position in both triangle names.",
            }

        elif sv == "bowtie_transversal_ratio":
            diagram = build_bowtie_similar_diagram(
                a_l=a_l, b_l=b_l, c_l=c_l, d_l=d_l, e_l=e_l, seed=seed, scale_k=1.42,
            )
            correct_lbl = f"$\\dfrac{{{a_l}{c_l}}}{{{e_l}{c_l}}} = \\dfrac{{{b_l}{c_l}}}{{{d_l}{c_l}}}$"
            trap_cross = f"$\\dfrac{{{a_l}{c_l}}}{{{d_l}{c_l}}} = \\dfrac{{{b_l}{c_l}}}{{{e_l}{c_l}}}$"
            trap_inv = f"$\\dfrac{{{a_l}{c_l}}}{{{e_l}{c_l}}} = \\dfrac{{{d_l}{c_l}}}{{{b_l}{c_l}}}$"
            trap_mix = f"$\\dfrac{{{a_l}{b_l}}}{{{e_l}{c_l}}} = \\dfrac{{{a_l}{c_l}}}{{{d_l}{e_l}}}$"
            distractors = [trap_cross, trap_inv, trap_mix]
            prompt = (
                f"In the bowtie diagram, straight lines ${a_l}{e_l}$ and ${b_l}{d_l}$ cross at ${c_l}$ "
                f"with ${a_l}{b_l} \\parallel {d_l}{e_l}$. Which proportional side ratio is mathematically valid?"
            )
            steps = [
                f"Because ${a_l}{b_l} \\parallel {d_l}{e_l}$, $\\triangle {a_l}{b_l}{c_l} \\mid\\mid\\mid \\triangle {e_l}{d_l}{c_l}$.",
                f"Pair same-line segments: ${a_l}{c_l}$ with ${e_l}{c_l}$ and ${b_l}{c_l}$ with ${d_l}{c_l}$.",
                f"$\\dfrac{{{a_l}{c_l}}}{{{e_l}{c_l}}} = \\dfrac{{{b_l}{c_l}}}{{{d_l}{c_l}}} \\quad (\\mid\\mid\\mid \\triangle\\text{{s}})$",
            ]
            hint1 = (
                f"Use the crossed bowtie order $\\triangle {a_l}{b_l}{c_l} \\mid\\mid\\mid \\triangle {e_l}{d_l}{c_l}$: "
                f"pair segments lying on the exact same straight transversal through ${c_l}$."
            )
            hint2 = (
                f"Keep sides of $\\triangle {a_l}{b_l}{c_l}$ in both numerators and their same-line partners "
                f"from $\\triangle {e_l}{d_l}{c_l}$ in both denominators."
            )
            misconceptions = {
                trap_cross: f"Do not cross over to the other transversal — ${a_l}{c_l}$ lies on line ${a_l}{e_l}$, so it pairs with ${e_l}{c_l}$.",
                trap_inv: "Keep sides from the same triangle in both numerators rather than inverting the second fraction.",
            }

        else:  # flipped_side_ratio
            diagram = build_flipped_nonparallel_diagram(
                a_l=a_l, b_l=b_l, c_l=c_l, d_l=d_l, e_l=e_l, mode="dot", seed=seed,
            )
            correct_lbl = f"$\\dfrac{{{a_l}{b_l}}}{{{a_l}{e_l}}} = \\dfrac{{{a_l}{c_l}}}{{{a_l}{d_l}}}$"
            trap_par = f"$\\dfrac{{{a_l}{b_l}}}{{{a_l}{d_l}}} = \\dfrac{{{a_l}{c_l}}}{{{a_l}{e_l}}}$"
            trap_split = f"$\\dfrac{{{a_l}{d_l}}}{{{d_l}{b_l}}} = \\dfrac{{{a_l}{e_l}}}{{{e_l}{c_l}}}$"
            trap_inv = f"$\\dfrac{{{a_l}{b_l}}}{{{a_l}{e_l}}} = \\dfrac{{{a_l}{d_l}}}{{{a_l}{c_l}}}$"
            distractors = [trap_par, trap_split, trap_inv]
            prompt = (
                f"In $\\triangle {a_l}{b_l}{c_l}$, ${d_l}$ lies on ${a_l}{b_l}$ and ${e_l}$ lies on ${a_l}{c_l}$ "
                f"with $\\angle {a_l}{b_l}{c_l} = \\angle {a_l}{e_l}{d_l}$ (not parallel). "
                "Which proportional side ratio is mathematically valid?"
            )
            steps = [
                f"Matching equal angles gives $\\triangle {a_l}{b_l}{c_l} \\mid\\mid\\mid \\triangle {a_l}{e_l}{d_l}$.",
                f"Flipped pairs: ${a_l}{b_l}$ with ${a_l}{e_l}$, and ${a_l}{c_l}$ with ${a_l}{d_l}$.",
                f"$\\dfrac{{{a_l}{b_l}}}{{{a_l}{e_l}}} = \\dfrac{{{a_l}{c_l}}}{{{a_l}{d_l}}} \\quad (\\mid\\mid\\mid \\triangle\\text{{s}})$",
            ]
            hint1 = (
                f"Write the flipped vertex order $\\triangle {a_l}{b_l}{c_l} \\mid\\mid\\mid \\triangle {a_l}{e_l}{d_l}$ first, "
                "then pair corresponding sides from matching vertex positions."
            )
            hint2 = (
                f"Keep full sides of $\\triangle {a_l}{b_l}{c_l}$ in both numerators and their flipped partners "
                f"from $\\triangle {a_l}{e_l}{d_l}$ in both denominators."
            )
            misconceptions = {
                trap_par: f"Segment ${d_l}{e_l}$ is not parallel to ${b_l}{c_l}$ — follow the flipped vertex order instead.",
                trap_split: "Compare full sides of both similar triangles rather than sub-segment pieces.",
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

    # --- KP 2 & KP 3: Formal 3-Statement ∠∠∠ Similarity Proofs ---
    if task_id in (
        "nested_parallel_proof_sr",
        "bowtie_parallel_proof_sr",
        "flipped_common_angle_proof_sr",
        "flipped_right_angle_proof_sr",
    ):
        a_l, b_l, c_l, d_l, e_l = params["a_l"], params["b_l"], params["c_l"], params["d_l"], params["e_l"]
        proof = _build_aaa_proof_payload(task_id, params, rng)

        if task_id == "nested_parallel_proof_sr":
            diagram = build_nested_parallel_diagram(
                a_l=a_l, b_l=b_l, c_l=c_l, d_l=d_l, e_l=e_l, seed=seed, t_ratio=0.52,
            )
            prompt = (
                f"In $\\triangle {a_l}{b_l}{c_l}$, {proof['given_desc']}. "
                f"Complete the formal SA CAPS proof that $\\triangle {proof['tri1']} \\mid\\mid\\mid \\triangle {proof['tri2']}$."
            )
            hint1 = (
                f"Look for the shared angle at vertex ${a_l}$ and the corresponding angle pairs "
                f"formed by parallel lines ${d_l}{e_l} \\parallel {b_l}{c_l}$."
            )
        elif task_id == "bowtie_parallel_proof_sr":
            diagram = build_bowtie_similar_diagram(
                a_l=a_l, b_l=b_l, c_l=c_l, d_l=d_l, e_l=e_l, seed=seed, scale_k=1.42,
            )
            prompt = (
                f"In the diagram, {proof['given_desc']}. "
                f"Complete the formal SA CAPS proof that $\\triangle {proof['tri1']} \\mid\\mid\\mid \\triangle {proof['tri2']}$."
            )
            hint1 = (
                f"Start at the crossing vertex ${c_l}$ for vertically opposite angles, then trace the "
                f"Z-shapes along ${a_l}{b_l} \\parallel {d_l}{e_l}$ to find equal alternate angles."
            )
        else:
            mode = "right" if task_id == "flipped_right_angle_proof_sr" else "dot"
            diagram = build_flipped_nonparallel_diagram(
                a_l=a_l, b_l=b_l, c_l=c_l, d_l=d_l, e_l=e_l, mode=mode, seed=seed,
            )
            prompt = (
                f"In $\\triangle {a_l}{b_l}{c_l}$, {proof['given_desc']}. "
                f"Complete the formal SA CAPS proof that $\\triangle {proof['tri1']} \\mid\\mid\\mid \\triangle {proof['tri2']}$."
            )
            hint1 = (
                f"Notice that ${d_l}{e_l}$ is not parallel to ${b_l}{c_l}$ — pair the shared angle at ${a_l}$, "
                "the given equal angle pair, and the remaining third angle using sum of angles in a triangle."
            )

        canon_json = json.dumps(proof["canon_rows"], ensure_ascii=False)
        hint2 = (
            f"State all three equal angle pairs with their same-line SA CAPS reasons, then conclude "
            f"$\\triangle {proof['tri1']} \\mid\\mid\\mid \\triangle {proof['tri2']}$ ($\\angle\\angle\\angle$)."
        )
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex=hint1,
                expected_sub_answer_exprs=[f"{proof['canon_rows'][0]['statement']} | {proof['canon_rows'][0]['reason']}"],
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex=hint2,
                expected_sub_answer_exprs=[canon_json],
            ),
        ]
        wrong_concls = [opt for opt in proof["concl_opts"] if opt != proof["concl_tex"]]
        mc_options, correct_opt = build_mc_options(proof["concl_tex"], wrong_concls, rng, wrap_math=False)
        misconceptions = {
            wrong_concls[0]: "Check the corresponding vertex order carefully by matching equal angles one by one.",
            wrong_concls[1]: "Do not list the second triangle's vertices alphabetically when angles are reversed or flipped.",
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

    # --- KP 2A: Nested Parallel Find Base (Full Side AB = AD + DB) ---
    if task_id == "nested_find_base_full_side_sr":
        sv = params["sub_variant"]
        a_l, b_l, c_l, d_l, e_l = params["a_l"], params["b_l"], params["c_l"], params["d_l"], params["e_l"]
        assert verify_vertex_correspondence(f"{a_l}{d_l}{e_l}", f"{a_l}{b_l}{c_l}", {a_l: a_l, d_l: b_l, e_l: c_l})
        ad_v, db_v, ab_v = int(params["ad_val"]), int(params["db_val"]), int(params["ab_val"])
        g_base = int(params["given_base"])
        x_dec = Decimal(params["x_val_str"])
        x_plain = _fmt_sa_plain(x_dec, 1)
        x_tex = _fmt_sa_latex(x_dec, 1)
        var = params["unknown_var"]
        reason = "||| △s"

        if sv == "find_outer_base":
            seg_lbls = {
                "seg_ad": format_sa_length_label(ad_v, decimal_places=0),
                "seg_db": format_sa_length_label(db_v, decimal_places=0),
                "seg_de": format_sa_length_label(g_base, decimal_places=0),
                "seg_bc": f"{var} cm",
            }
            target_side = f"{b_l}{c_l}"
            given_desc = f"${a_l}{d_l} = {ad_v}\\text{{ cm}}$, ${d_l}{b_l} = {db_v}\\text{{ cm}}$, and ${d_l}{e_l} = {g_base}\\text{{ cm}}$"
            step1_eq = f"{var}/{g_base} = {ab_v}/{ad_v}"
            accepted_setups = [
                {"equation": f"{var}/{g_base} = {ab_v}/{ad_v}", "reasons": [reason]},
                {"equation": f"{g_base}/{var} = {ad_v}/{ab_v}", "reasons": [reason]},
                {"equation": f"{var}/{g_base} = ({ad_v} + {db_v})/{ad_v}", "reasons": [reason]},
                {"equation": f"{g_base}/{var} = {ad_v}/({ad_v} + {db_v})", "reasons": [reason]},
                {"equation": f"{ad_v}*{var} = {g_base * ab_v}", "reasons": [reason]},
            ]
            step2_eq = f"{var} = {g_base * ab_v}/{ad_v}"
            steps = [
                f"${a_l}{b_l} = {ad_v} + {db_v}$",
                f"${a_l}{b_l} = {ab_v}\\text{{ cm}}$",
                f"$\\dfrac{{{var}}}{{{g_base}}} = \\dfrac{{{ab_v}}}{{{ad_v}}} \\quad (\\mid\\mid\\mid \\triangle\\text{{s}})$",
                f"${var} = \\dfrac{{{g_base * ab_v}}}{{{ad_v}}}$",
                f"${var} = {x_tex}\\text{{ cm}}$",
            ]
        else:
            seg_lbls = {
                "seg_ad": format_sa_length_label(ad_v, decimal_places=0),
                "seg_db": format_sa_length_label(db_v, decimal_places=0),
                "seg_de": f"{var} cm",
                "seg_bc": format_sa_length_label(g_base, decimal_places=0),
            }
            target_side = f"{d_l}{e_l}"
            given_desc = f"${a_l}{d_l} = {ad_v}\\text{{ cm}}$, ${d_l}{b_l} = {db_v}\\text{{ cm}}$, and ${b_l}{c_l} = {g_base}\\text{{ cm}}$"
            step1_eq = f"{var}/{g_base} = {ad_v}/{ab_v}"
            accepted_setups = [
                {"equation": f"{var}/{g_base} = {ad_v}/{ab_v}", "reasons": [reason]},
                {"equation": f"{g_base}/{var} = {ab_v}/{ad_v}", "reasons": [reason]},
                {"equation": f"{var}/{g_base} = {ad_v}/({ad_v} + {db_v})", "reasons": [reason]},
                {"equation": f"{g_base}/{var} = ({ad_v} + {db_v})/{ad_v}", "reasons": [reason]},
                {"equation": f"{ab_v}*{var} = {g_base * ad_v}", "reasons": [reason]},
            ]
            step2_eq = f"{var} = {g_base * ad_v}/{ab_v}"
            steps = [
                f"${a_l}{b_l} = {ad_v} + {db_v}$",
                f"${a_l}{b_l} = {ab_v}\\text{{ cm}}$",
                f"$\\dfrac{{{var}}}{{{g_base}}} = \\dfrac{{{ad_v}}}{{{ab_v}}} \\quad (\\mid\\mid\\mid \\triangle\\text{{s}})$",
                f"${var} = \\dfrac{{{g_base * ad_v}}}{{{ab_v}}}$",
                f"${var} = {x_tex}\\text{{ cm}}$",
            ]

        diagram = build_nested_parallel_diagram(
            a_l=a_l, b_l=b_l, c_l=c_l, d_l=d_l, e_l=e_l, seed=seed,
            t_ratio=float(ad_v) / float(ab_v), seg_labels=seg_lbls,
        )
        corr_r = format_parallel_reason("corr", f"{d_l}{e_l}", f"{b_l}{c_l}")
        bank = _build_reason_bank(
            [reason],
            ("∠∠∠", "sides in prop.", corr_r, "Common ∠", "≡ △s"),
            rng,
            min_size=5,
            max_size=6,
        )
        retry_spec = {
            "steps": [
                {
                    "row_id": "s1",
                    "label": "Full-Side Proportional Equation & Reason",
                    "equation": step1_eq,
                    "require_equation": True,
                    "require_reason": True,
                    "reason": reason,
                },
                {
                    "row_id": "s2",
                    "label": f"Solve for {var}",
                    "equation": step2_eq,
                    "require_equation": True,
                    "require_reason": False,
                },
                {
                    "row_id": "s3",
                    "label": "Final Answer",
                    "equation": f"{var} = {x_plain}",
                    "require_equation": False,
                    "require_reason": False,
                    "unit_suffix": "cm",
                },
            ]
        }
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
            f"In $\\triangle {a_l}{b_l}{c_l}$, ${d_l}{e_l} \\parallel {b_l}{c_l}$ with {given_desc}. "
            f"Calculate ${var} = {target_side}$ (in cm) and select the SA CAPS reason."
        )
        trap_plain = _fmt_sa_plain(Decimal(str(params["split_trap_val"])), 1)
        trap_tex = trap_plain.replace(",", "{,}")
        mc_options, correct_opt = build_mc_options(
            f"{x_tex}\\text{{ cm}}",
            [
                f"{trap_tex}\\text{{ cm}}",
                f"{_fmt_sa_latex(x_dec + Decimal('2'), 1)}\\text{{ cm}}",
                f"{_fmt_sa_latex(max(Decimal('2'), x_dec - Decimal('2')), 1)}\\text{{ cm}}",
                f"{_fmt_sa_latex(x_dec + Decimal('4'), 1)}\\text{{ cm}}",
            ],
            rng,
            wrap_math=True,
        )
        misconceptions = {
            f"{trap_plain} | {reason}": (
                f"Do not use ${d_l}{b_l}$ alone — add ${a_l}{d_l} + {d_l}{b_l}$ first to get the full side ${a_l}{b_l}$."
            ),
        }
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex=(
                    f"Since ${d_l}{e_l} \\parallel {b_l}{c_l}$, $\\triangle {a_l}{d_l}{e_l} \\mid\\mid\\mid \\triangle {a_l}{b_l}{c_l}$. "
                    f"First find the full side ${a_l}{b_l} = {a_l}{d_l} + {d_l}{b_l}$, then compare ${a_l}{d_l}$ to ${a_l}{b_l}$."
                ),
                expected_sub_answer_exprs=[f"{step1_eq} | {reason}"],
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex=f"Use ${a_l}{b_l} = {ab_v}\\text{{ cm}}$ in the ratio equation with reason $\\mid\\mid\\mid \\triangle\\text{{s}}$.",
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

    # --- KP 2B: Nested Parallel Find Lower Sub-Segment DB ---
    if task_id == "nested_find_subsegment_sr":
        a_l, b_l, c_l, d_l, e_l = params["a_l"], params["b_l"], params["c_l"], params["d_l"], params["e_l"]
        assert verify_vertex_correspondence(f"{a_l}{d_l}{e_l}", f"{a_l}{b_l}{c_l}", {a_l: a_l, d_l: b_l, e_l: c_l})
        ad_v, de_v, bc_v = int(params["ad_val"]), int(params["de_val"]), int(params["bc_val"])
        ab_dec = Decimal(params["ab_val_str"])
        db_dec = Decimal(params["x_val_str"])
        ab_plain, db_plain = _fmt_sa_plain(ab_dec, 1), _fmt_sa_plain(db_dec, 1)
        ab_tex, db_tex = _fmt_sa_latex(ab_dec, 1), _fmt_sa_latex(db_dec, 1)
        var = params["unknown_var"]
        reason = "||| △s"

        diagram = build_nested_parallel_diagram(
            a_l=a_l, b_l=b_l, c_l=c_l, d_l=d_l, e_l=e_l, seed=seed,
            t_ratio=float(Decimal(ad_v) / ab_dec),
            seg_labels={
                "seg_ad": format_sa_length_label(ad_v, decimal_places=0),
                "seg_db": f"{var} cm",
                "seg_de": format_sa_length_label(de_v, decimal_places=0),
                "seg_bc": format_sa_length_label(bc_v, decimal_places=0),
            },
        )
        corr_r = format_parallel_reason("corr", f"{d_l}{e_l}", f"{b_l}{c_l}")
        bank = _build_reason_bank(
            [reason],
            ("∠∠∠", "sides in prop.", corr_r, "Common ∠", "≡ △s"),
            rng,
            min_size=5,
            max_size=6,
        )
        # Support BOTH multi-path Retry flows:
        # Path 1: find full side AB via AB/AD = BC/DE -> AB = ... -> w = AB - AD
        # Path 2: solve directly AD/(AD + w) = DE/BC -> DE*(AD + w) = AD*BC -> w = ...
        step1_eq = f"{a_l}{b_l}/{ad_v} = {bc_v}/{de_v}"
        accepted_setups = [
            {"equation": f"{a_l}{b_l}/{ad_v} = {bc_v}/{de_v}", "reasons": [reason]},
            {"equation": f"{ad_v}/{a_l}{b_l} = {de_v}/{bc_v}", "reasons": [reason]},
            {"equation": f"{de_v}*{a_l}{b_l} = {ad_v * bc_v}", "reasons": [reason]},
            {"equation": f"{a_l}{b_l} = {ad_v * bc_v}/{de_v}", "reasons": [reason]},
            {"equation": f"{ad_v}/({ad_v} + {var}) = {de_v}/{bc_v}", "reasons": [reason]},
            {"equation": f"({ad_v} + {var})/{ad_v} = {bc_v}/{de_v}", "reasons": [reason]},
            {"equation": f"{de_v}*({ad_v} + {var}) = {ad_v * bc_v}", "reasons": [reason]},
            {"equation": f"{ad_v} + {var} = {ab_plain}", "reasons": [reason]},
        ]
        retry_spec = {
            "steps": [
                {
                    "row_id": "s1",
                    "label": "Full-Side Proportional Equation & Reason",
                    "equation": step1_eq,
                    "require_equation": True,
                    "require_reason": True,
                    "reason": reason,
                },
                {
                    "row_id": "s2",
                    "label": f"Find Full Side {a_l}{b_l}",
                    "equation": f"{a_l}{b_l} = {ab_plain}",
                    "require_equation": True,
                    "require_reason": False,
                },
                {
                    "row_id": "s3",
                    "label": f"Subtract {a_l}{d_l} to Find {var}",
                    "equation": f"{var} = {db_plain}",
                    "require_equation": False,
                    "require_reason": False,
                    "unit_suffix": "cm",
                },
            ]
        }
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
            f"In $\\triangle {a_l}{b_l}{c_l}$, ${d_l}{e_l} \\parallel {b_l}{c_l}$ with "
            f"${a_l}{d_l} = {ad_v}\\text{{ cm}}$, ${d_l}{e_l} = {de_v}\\text{{ cm}}$, and ${b_l}{c_l} = {bc_v}\\text{{ cm}}$. "
            f"Calculate the lower segment ${var} = {d_l}{b_l}$ (in cm) and select the SA CAPS reason."
        )
        steps = [
            f"$\\dfrac{{{a_l}{b_l}}}{{{ad_v}}} = \\dfrac{{{bc_v}}}{{{de_v}}} \\quad (\\mid\\mid\\mid \\triangle\\text{{s}})$",
            f"${a_l}{b_l} = {ab_tex}\\text{{ cm}}$",
            f"${var} = {ab_tex} - {ad_v}$",
            f"${var} = {db_tex}\\text{{ cm}}$",
        ]
        mc_options, correct_opt = build_mc_options(
            f"{db_tex}\\text{{ cm}}",
            [
                f"{ab_tex}\\text{{ cm}}",
                f"{_fmt_sa_latex(db_dec + Decimal('2'), 1)}\\text{{ cm}}",
                f"{_fmt_sa_latex(max(Decimal('1'), db_dec - Decimal('1')), 1)}\\text{{ cm}}",
                f"{_fmt_sa_latex(ab_dec + Decimal(ad_v), 1)}\\text{{ cm}}",
            ],
            rng,
            wrap_math=True,
        )
        misconceptions = {
            f"{ab_plain} | {reason}": (
                f"You calculated the full side ${a_l}{b_l} = {ab_tex}\\text{{ cm}}$; "
                f"now subtract ${a_l}{d_l} = {ad_v}\\text{{ cm}}$ to get ${d_l}{b_l}$."
            ),
        }
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex=(
                    f"First find the full side ${a_l}{b_l}$ using $\\dfrac{{{a_l}{b_l}}}{{{a_l}{d_l}}} = \\dfrac{{{b_l}{c_l}}}{{{d_l}{e_l}}}$ "
                    f"($\\mid\\mid\\mid \\triangle\\text{{s}}$), or set up $\\dfrac{{{ad_v}}}{{{ad_v} + {var}}} = \\dfrac{{{de_v}}}{{{bc_v}}}$."
                ),
                expected_sub_answer_exprs=[f"{step1_eq} | {reason}"],
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex=f"Once you find full side ${a_l}{b_l} = {ab_tex}\\text{{ cm}}$, subtract ${a_l}{d_l} = {ad_v}\\text{{ cm}}$.",
                expected_sub_answer_exprs=[f"{db_plain} | {reason}"],
            ),
        ]
        return {
            "prompt": prompt,
            "target_list": [f"{db_plain} | {reason}"],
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

    # --- KP 3A: Bowtie Parallel Unknown Side ---
    if task_id == "bowtie_unknown_side_sr":
        sv = params["sub_variant"]
        a_l, b_l, c_l, d_l, e_l = params["a_l"], params["b_l"], params["c_l"], params["d_l"], params["e_l"]
        assert verify_vertex_correspondence(f"{a_l}{b_l}{c_l}", f"{e_l}{d_l}{c_l}", {a_l: e_l, b_l: d_l, c_l: c_l})
        ac_v, bc_v, ec_v = int(params["ac_val"]), int(params["bc_val"]), int(params["ec_val"])
        ab_v = int(params["ab_val"])
        is_rnd = bool(params["is_rounded_2dp"])
        dp = 2 if is_rnd else 1
        x_dec = Decimal(params["x_val_str"])
        x_plain = _fmt_sa_plain(x_dec, dp)
        x_tex = _fmt_sa_latex(x_dec, dp)
        trap_plain = _fmt_sa_plain(Decimal(str(params["crossed_trap_val"])), dp)
        trap_tex = trap_plain.replace(",", "{,}")
        var = params["unknown_var"]
        reason = "||| △s"
        round_note = " Round your answer to $2$ decimal places." if is_rnd else ""

        if sv == "find_transversal_seg":
            seg_lbls = {
                "seg_ac": format_sa_length_label(ac_v, decimal_places=0),
                "seg_bc": format_sa_length_label(bc_v, decimal_places=0),
                "seg_ec": format_sa_length_label(ec_v, decimal_places=0),
                "seg_dc": f"{var} cm",
            }
            step1_eq = f"{var}/{bc_v} = {ec_v}/{ac_v}"
            accepted_setups = [
                {"equation": f"{var}/{bc_v} = {ec_v}/{ac_v}", "reasons": [reason]},
                {"equation": f"{bc_v}/{var} = {ac_v}/{ec_v}", "reasons": [reason]},
                {"equation": f"{ac_v}*{var} = {bc_v * ec_v}", "reasons": [reason]},
                {"equation": f"{var} = {bc_v * ec_v}/{ac_v}", "reasons": [reason]},
            ]
            step2_eq = f"{ac_v}*{var} = {bc_v * ec_v}"
            prompt = (
                f"In the bowtie diagram, straight lines ${a_l}{e_l}$ and ${b_l}{d_l}$ cross at ${c_l}$ with "
                f"${a_l}{b_l} \\parallel {d_l}{e_l}$. Given ${a_l}{c_l} = {ac_v}\\text{{ cm}}$, "
                f"${b_l}{c_l} = {bc_v}\\text{{ cm}}$, and ${e_l}{c_l} = {ec_v}\\text{{ cm}}$, "
                f"calculate ${var} = {d_l}{c_l}$ (in cm) and select the SA CAPS reason.{round_note}"
            )
            final_line = f"${var} \\approx {x_tex}\\text{{ cm}}$" if is_rnd else f"${var} = {x_tex}\\text{{ cm}}$"
            steps = [
                f"$\\dfrac{{{var}}}{{{bc_v}}} = \\dfrac{{{ec_v}}}{{{ac_v}}} \\quad (\\mid\\mid\\mid \\triangle\\text{{s}})$",
                f"${ac_v}{var} = {bc_v * ec_v}$",
                f"${var} = \\dfrac{{{bc_v * ec_v}}}{{{ac_v}}}$",
                final_line,
            ]
            hint1 = (
                f"Because ${a_l}{b_l} \\parallel {d_l}{e_l}$, $\\triangle {a_l}{b_l}{c_l} \\mid\\mid\\mid \\triangle {e_l}{d_l}{c_l}$. "
                f"Pair segments along the same straight transversals: ${d_l}{c_l}$ with ${b_l}{c_l}$ and ${e_l}{c_l}$ with ${a_l}{c_l}$."
            )
        else:
            seg_lbls = {
                "seg_ac": format_sa_length_label(ac_v, decimal_places=0),
                "seg_bc": format_sa_length_label(bc_v, decimal_places=0),
                "seg_ec": format_sa_length_label(ec_v, decimal_places=0),
                "seg_ab": format_sa_length_label(ab_v, decimal_places=0),
                "seg_de": f"{var} cm",
            }
            step1_eq = f"{var}/{ab_v} = {ec_v}/{ac_v}"
            accepted_setups = [
                {"equation": f"{var}/{ab_v} = {ec_v}/{ac_v}", "reasons": [reason]},
                {"equation": f"{ab_v}/{var} = {ac_v}/{ec_v}", "reasons": [reason]},
                {"equation": f"{ac_v}*{var} = {ab_v * ec_v}", "reasons": [reason]},
                {"equation": f"{var} = {ab_v * ec_v}/{ac_v}", "reasons": [reason]},
            ]
            step2_eq = f"{ac_v}*{var} = {ab_v * ec_v}"
            prompt = (
                f"In the bowtie diagram, straight lines ${a_l}{e_l}$ and ${b_l}{d_l}$ cross at ${c_l}$ with "
                f"${a_l}{b_l} \\parallel {d_l}{e_l}$. Given ${a_l}{c_l} = {ac_v}\\text{{ cm}}$, "
                f"${b_l}{c_l} = {bc_v}\\text{{ cm}}$, ${e_l}{c_l} = {ec_v}\\text{{ cm}}$, and ${a_l}{b_l} = {ab_v}\\text{{ cm}}$, "
                f"calculate ${var} = {d_l}{e_l}$ (in cm) and select the SA CAPS reason.{round_note}"
            )
            final_line = f"${var} \\approx {x_tex}\\text{{ cm}}$" if is_rnd else f"${var} = {x_tex}\\text{{ cm}}$"
            steps = [
                f"$\\dfrac{{{var}}}{{{ab_v}}} = \\dfrac{{{ec_v}}}{{{ac_v}}} \\quad (\\mid\\mid\\mid \\triangle\\text{{s}})$",
                f"${ac_v}{var} = {ab_v * ec_v}$",
                f"${var} = \\dfrac{{{ab_v * ec_v}}}{{{ac_v}}}$",
                final_line,
            ]
            hint1 = (
                f"From $\\triangle {a_l}{b_l}{c_l} \\mid\\mid\\mid \\triangle {e_l}{d_l}{c_l}$, match parallel base ${d_l}{e_l}$ "
                f"with ${a_l}{b_l}$, and match ${e_l}{c_l}$ with ${a_l}{c_l}$ on the exact same straight transversal."
            )

        diagram = build_bowtie_similar_diagram(
            a_l=a_l, b_l=b_l, c_l=c_l, d_l=d_l, e_l=e_l, seed=seed,
            scale_k=float(ec_v) / float(ac_v), seg_labels=seg_lbls,
        )
        alt_r = format_parallel_reason("alt", f"{a_l}{b_l}", f"{d_l}{e_l}")
        bank = _build_reason_bank(
            [reason],
            ("∠∠∠", alt_r, "vert. opp. ∠s", "sides in prop.", "≡ △s"),
            rng,
            min_size=5,
            max_size=6,
        )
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
                    "label": "Cross-Multiply",
                    "equation": step2_eq,
                    "require_equation": True,
                    "require_reason": False,
                },
                {
                    "row_id": "s3",
                    "label": "Final Answer",
                    "equation": f"{var} = {x_plain}",
                    "require_equation": False,
                    "require_reason": False,
                    "unit_suffix": "cm",
                },
            ]
        }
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
        mc_options, correct_opt = build_mc_options(
            f"{x_tex}\\text{{ cm}}",
            [
                f"{trap_tex}\\text{{ cm}}",
                f"{_fmt_sa_latex(x_dec + Decimal('2'), dp)}\\text{{ cm}}",
                f"{_fmt_sa_latex(max(Decimal('2'), x_dec - Decimal('2')), dp)}\\text{{ cm}}",
                f"{_fmt_sa_latex(x_dec + Decimal('4'), dp)}\\text{{ cm}}",
            ],
            rng,
            wrap_math=True,
        )
        misconceptions = {
            f"{trap_plain} | {reason}": (
                f"Do not cross transversals — ${a_l}{c_l}$ pairs with ${e_l}{c_l}$ on line ${a_l}{e_l}$, not with ${b_l}{c_l}$."
            ),
        }
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex=hint1,
                expected_sub_answer_exprs=[f"{step1_eq} | {reason}"],
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex=f"Cross-multiply your proportion and divide by ${ac_v}$ with reason $\\mid\\mid\\mid \\triangle\\text{{s}}$.",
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

    # --- KP 3B: Flipped Non-Parallel / Right-Angled Unknown Side ---
    if task_id == "flipped_unknown_side_sr":
        sv = params["sub_variant"]
        a_l, b_l, c_l, d_l, e_l = params["a_l"], params["b_l"], params["c_l"], params["d_l"], params["e_l"]
        assert verify_vertex_correspondence(f"{a_l}{b_l}{c_l}", f"{a_l}{e_l}{d_l}", {a_l: a_l, b_l: e_l, c_l: d_l})
        ae_v, ad_v, ab_v = int(params["ae_val"]), int(params["ad_val"]), int(params["ab_val"])
        db_v = int(params["db_val"])
        ac_dec = Decimal(params["x_val_str"])
        ac_plain, ac_tex = _fmt_sa_plain(ac_dec, 1), _fmt_sa_latex(ac_dec, 1)
        trap_plain = _fmt_sa_plain(Decimal(str(params["parallel_trap_val"])), 1)
        trap_tex = trap_plain.replace(",", "{,}")
        var = params["unknown_var"]
        reason = "||| △s"
        mode = "right" if sv == "flipped_right_angle" else "dot"

        diagram = build_flipped_nonparallel_diagram(
            a_l=a_l, b_l=b_l, c_l=c_l, d_l=d_l, e_l=e_l, mode=mode, seed=seed,
            seg_labels={
                "seg_ad": format_sa_length_label(ad_v, decimal_places=0),
                "seg_db": format_sa_length_label(db_v, decimal_places=0),
                "seg_ae": format_sa_length_label(ae_v, decimal_places=0),
            },
        )
        bank = _build_reason_bank(
            [reason],
            ("∠∠∠", "Common ∠", "Given", "3rd ∠ of △", "sides in prop."),
            rng,
            min_size=5,
            max_size=6,
        )
        step1_eq = f"{var}/{ad_v} = {ab_v}/{ae_v}"
        accepted_setups = [
            {"equation": f"{var}/{ad_v} = {ab_v}/{ae_v}", "reasons": [reason]},
            {"equation": f"{ad_v}/{var} = {ae_v}/{ab_v}", "reasons": [reason]},
            {"equation": f"{var}/{ad_v} = ({ad_v} + {db_v})/{ae_v}", "reasons": [reason]},
            {"equation": f"{ae_v}*{var} = {ab_v * ad_v}", "reasons": [reason]},
            {"equation": f"{var} = {ab_v * ad_v}/{ae_v}", "reasons": [reason]},
        ]
        retry_spec = {
            "steps": [
                {
                    "row_id": "s1",
                    "label": "Flipped Corresponding Side Ratio & Reason",
                    "equation": step1_eq,
                    "require_equation": True,
                    "require_reason": True,
                    "reason": reason,
                },
                {
                    "row_id": "s2",
                    "label": "Cross-Multiply",
                    "equation": f"{ae_v}*{var} = {ab_v * ad_v}",
                    "require_equation": True,
                    "require_reason": False,
                },
                {
                    "row_id": "s3",
                    "label": "Final Answer",
                    "equation": f"{var} = {ac_plain}",
                    "require_equation": False,
                    "require_reason": False,
                    "unit_suffix": "cm",
                },
            ]
        }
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
        ang_cond = (
            f"$\\angle {a_l}{b_l}{c_l} = \\angle {a_l}{e_l}{d_l} = 90^\\circ$"
            if sv == "flipped_right_angle"
            else f"$\\angle {a_l}{b_l}{c_l} = \\angle {a_l}{e_l}{d_l}$ (not parallel)"
        )
        prompt = (
            f"In $\\triangle {a_l}{b_l}{c_l}$, ${d_l}$ lies on ${a_l}{b_l}$ and ${e_l}$ lies on ${a_l}{c_l}$ with "
            f"{ang_cond}, so $\\triangle {a_l}{b_l}{c_l} \\mid\\mid\\mid \\triangle {a_l}{e_l}{d_l}$. "
            f"Given ${a_l}{d_l} = {ad_v}\\text{{ cm}}$, ${d_l}{b_l} = {db_v}\\text{{ cm}}$, and ${a_l}{e_l} = {ae_v}\\text{{ cm}}$, "
            f"calculate the full length ${var} = {a_l}{c_l}$ (in cm) and select the SA CAPS reason."
        )
        steps = [
            f"${a_l}{b_l} = {ad_v} + {db_v}$",
            f"${a_l}{b_l} = {ab_v}\\text{{ cm}}$",
            f"$\\dfrac{{{var}}}{{{ad_v}}} = \\dfrac{{{ab_v}}}{{{ae_v}}} \\quad (\\mid\\mid\\mid \\triangle\\text{{s}})$",
            f"${var} = \\dfrac{{{ab_v * ad_v}}}{{{ae_v}}}$",
            f"${var} = {ac_tex}\\text{{ cm}}$",
        ]
        mc_options, correct_opt = build_mc_options(
            f"{ac_tex}\\text{{ cm}}",
            [
                f"{trap_tex}\\text{{ cm}}",
                f"{_fmt_sa_latex(ac_dec + Decimal('2'), 1)}\\text{{ cm}}",
                f"{_fmt_sa_latex(max(Decimal('3'), ac_dec - Decimal('2')), 1)}\\text{{ cm}}",
                f"{_fmt_sa_latex(ac_dec + Decimal('4'), 1)}\\text{{ cm}}",
            ],
            rng,
            wrap_math=True,
        )
        misconceptions = {
            f"{trap_plain} | {reason}": (
                f"Follow the flipped vertex order $\\triangle {a_l}{b_l}{c_l} \\mid\\mid\\mid \\triangle {a_l}{e_l}{d_l}$: "
                f"${a_l}{c_l}$ pairs with ${a_l}{d_l}$ and ${a_l}{b_l}$ pairs with ${a_l}{e_l}$."
            ),
        }
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex=(
                    f"Add ${a_l}{d_l} + {d_l}{b_l}$ to find full side ${a_l}{b_l}$, then read the flipped pairs "
                    f"directly from $\\triangle {a_l}{b_l}{c_l} \\mid\\mid\\mid \\triangle {a_l}{e_l}{d_l}$."
                ),
                expected_sub_answer_exprs=[f"{step1_eq} | {reason}"],
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex=(
                    f"Pair ${a_l}{c_l}$ over ${a_l}{d_l}$ equal to ${a_l}{b_l}$ over ${a_l}{e_l}$ "
                    f"with reason $\\mid\\mid\\mid \\triangle\\text{{s}}$."
                ),
                expected_sub_answer_exprs=[f"{ac_plain} | {reason}"],
            ),
        ]
        return {
            "prompt": prompt,
            "target_list": [f"{ac_plain} | {reason}"],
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

    # --- KP 4A: Indirect Measurement — Sun-Shadow ---
    if task_id == "indirect_measurement_shadow_sr":
        sv = params["sub_variant"]
        a_l, b_l, c_l = params["a_l"], params["b_l"], params["c_l"]
        d_l, e_l, f_l = params["d_l"], params["e_l"], params["f_l"]
        assert verify_vertex_correspondence(f"{a_l}{b_l}{c_l}", f"{d_l}{e_l}{f_l}", {a_l: d_l, b_l: e_l, c_l: f_l})
        h1_d, s1_d, s2_d = Decimal(params["h1_str"]), Decimal(params["s1_str"]), Decimal(params["s2_str"])
        h2_d = Decimal(params["x_val_str"])
        is_rnd = sv == "shadow_rounded_2dp"
        dp = 2 if is_rnd else 1
        h1_p, s1_p, s2_p, h2_p = (
            _fmt_sa_plain(h1_d, 1), _fmt_sa_plain(s1_d, 1), _fmt_sa_plain(s2_d, 1), _fmt_sa_plain(h2_d, dp)
        )
        h1_tx, s1_tx, s2_tx, h2_tx = (
            h1_p.replace(",", "{,}"), s1_p.replace(",", "{,}"), s2_p.replace(",", "{,}"), h2_p.replace(",", "{,}")
        )
        swap_p = _fmt_sa_plain(Decimal(str(params["swap_trap_val"])), dp)
        swap_tx = swap_p.replace(",", "{,}")
        var = params["unknown_var"]
        reason = "||| △s"
        obj_sm, obj_lg = params["obj_small"], params["obj_large"]

        diagram = build_shadow_right_pair_diagram(
            a_l=a_l, b_l=b_l, c_l=c_l, d_l=d_l, e_l=e_l, f_l=f_l, seed=seed,
            h1_lbl=format_sa_length_label(h1_d, unit="m", decimal_places=1),
            s1_lbl=format_sa_length_label(s1_d, unit="m", decimal_places=1),
            h2_lbl=f"{var} m",
            s2_lbl=format_sa_length_label(s2_d, unit="m", decimal_places=1),
        )
        bank = _build_reason_bank(
            [reason],
            ("∠∠∠", "Pythagoras", "sides in prop.", "≡ △s", "sum of ∠s in △"),
            rng,
            min_size=5,
            max_size=6,
        )
        prod_d = h1_d * s2_d
        prod_p = _fmt_sa_plain(prod_d, 2)
        prod_tx = prod_p.replace(",", "{,}")
        step1_eq = f"{var}/{h1_p} = {s2_p}/{s1_p}"
        accepted_setups = [
            {"equation": f"{var}/{h1_p} = {s2_p}/{s1_p}", "reasons": [reason]},
            {"equation": f"{h1_p}/{var} = {s1_p}/{s2_p}", "reasons": [reason]},
            {"equation": f"{var}/{s2_p} = {h1_p}/{s1_p}", "reasons": [reason]},
            {"equation": f"{s2_p}/{var} = {s1_p}/{h1_p}", "reasons": [reason]},
            {"equation": f"{s1_p}*{var} = {prod_p}", "reasons": [reason]},
        ]
        retry_spec = {
            "steps": [
                {
                    "row_id": "s1",
                    "label": "Height-to-Shadow Ratio Equation & Reason",
                    "equation": step1_eq,
                    "require_equation": True,
                    "require_reason": True,
                    "reason": reason,
                },
                {
                    "row_id": "s2",
                    "label": "Cross-Multiply",
                    "equation": f"{s1_p}*{var} = {prod_p}",
                    "require_equation": True,
                    "require_reason": False,
                },
                {
                    "row_id": "s3",
                    "label": "Final Height in Metres",
                    "equation": f"{var} = {h2_p}",
                    "require_equation": False,
                    "require_reason": False,
                    "unit_suffix": "m",
                },
            ]
        }
        sr_spec = StatementReasonSpec(
            mode="single_step_reason",
            reason_bank=bank,
            rows=[
                StatementReasonRowPrompt(
                    row_id="r1",
                    statement_prefix_latex=f"${var} =$",
                    statement_placeholder="Height in m",
                    unit_suffix="m",
                )
            ],
            accepted_setups=accepted_setups,
            accepted_paths=accepted_setups,
            accepted_reasons=[reason],
            retry_working_spec=retry_spec,
        )
        round_note = " Round your answer to $2$ decimal places." if is_rnd else ""
        prompt = (
            f"At the same time of day on flat ground, a ${h1_tx}\\text{{ m}}$ {obj_sm} casts a "
            f"${s1_tx}\\text{{ m}}$ shadow while a nearby {obj_lg} casts a ${s2_tx}\\text{{ m}}$ shadow "
            f"($\\triangle {a_l}{b_l}{c_l} \\mid\\mid\\mid \\triangle {d_l}{e_l}{f_l}$). "
            f"Calculate the height ${var}$ (in m) of the {obj_lg} and select the SA CAPS reason.{round_note}"
        )
        final_line = f"${var} \\approx {h2_tx}\\text{{ m}}$" if is_rnd else f"${var} = {h2_tx}\\text{{ m}}$"
        steps = [
            f"$\\dfrac{{{var}}}{{{h1_tx}}} = \\dfrac{{{s2_tx}}}{{{s1_tx}}} \\quad (\\mid\\mid\\mid \\triangle\\text{{s}})$",
            f"${s1_tx}{var} = {prod_tx}$",
            f"${var} = \\dfrac{{{prod_tx}}}{{{s1_tx}}}$",
            final_line,
        ]
        mc_options, correct_opt = build_mc_options(
            f"{h2_tx}\\text{{ m}}",
            [
                f"{swap_tx}\\text{{ m}}",
                f"{_fmt_sa_latex(h2_d + Decimal('1.5'), dp)}\\text{{ m}}",
                f"{_fmt_sa_latex(max(Decimal('1.5'), h2_d - Decimal('1.5')), dp)}\\text{{ m}}",
                f"{_fmt_sa_latex(h2_d + Decimal('3'), dp)}\\text{{ m}}",
            ],
            rng,
            wrap_math=True,
        )
        misconceptions = {
            f"{swap_p} | {reason}": (
                "Match vertical height with vertical height and horizontal shadow with horizontal shadow."
            ),
        }
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex=(
                    "Parallel sun rays and $90^\\circ$ vertical objects make the two triangles similar. "
                    "Set up $\\dfrac{\\text{large height}}{\\text{small height}} = \\dfrac{\\text{large shadow}}{\\text{small shadow}}$."
                ),
                expected_sub_answer_exprs=[f"{step1_eq} | {reason}"],
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex=f"Multiply ${h1_tx} \\times {s2_tx}$ and divide by ${s1_tx}$ with reason $\\mid\\mid\\mid \\triangle\\text{{s}}$.",
                expected_sub_answer_exprs=[f"{h2_p} | {reason}"],
            ),
        ]
        return {
            "prompt": prompt,
            "target_list": [f"{h2_p} | {reason}"],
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

    # --- KP 4B: Indirect Measurement — River-Width Surveying Bowtie ---
    if task_id == "indirect_measurement_river_bowtie_sr":
        a_l, b_l, c_l, d_l, e_l = params["a_l"], params["b_l"], params["c_l"], params["d_l"], params["e_l"]
        assert verify_vertex_correspondence(f"{a_l}{b_l}{c_l}", f"{e_l}{d_l}{c_l}", {a_l: e_l, b_l: d_l, c_l: c_l})
        ed_v, cd_v, cb_v = int(params["ed_val"]), int(params["cd_val"]), int(params["cb_val"])
        ab_dec = Decimal(params["x_val_str"])
        ab_plain, ab_tex = _fmt_sa_plain(ab_dec, 1), _fmt_sa_latex(ab_dec, 1)
        trap_plain = _fmt_sa_plain(Decimal(str(params["crossed_trap_val"])), 1)
        trap_tex = trap_plain.replace(",", "{,}")
        var = params["unknown_var"]
        reason = "||| △s"

        diagram = build_bowtie_similar_diagram(
            a_l=a_l, b_l=b_l, c_l=c_l, d_l=d_l, e_l=e_l, seed=seed,
            scale_k=float(cd_v) / float(cb_v) if cd_v > cb_v else float(cb_v) / float(cd_v),
            right_angled=True,
            seg_labels={
                "seg_ab": f"{var} m",
                "seg_bc": format_sa_length_label(cb_v, unit="m", decimal_places=0),
                "seg_dc": format_sa_length_label(cd_v, unit="m", decimal_places=0),
                "seg_de": format_sa_length_label(ed_v, unit="m", decimal_places=0),
            },
            alt_text=f"Surveying right-angled bowtie triangles {a_l}{b_l}{c_l} and {e_l}{d_l}{c_l} across a river with right angles at {b_l} and {d_l}.",
        )
        bank = _build_reason_bank(
            [reason],
            ("∠∠∠", "vert. opp. ∠s", "Pythagoras", "sides in prop.", "≡ △s"),
            rng,
            min_size=5,
            max_size=6,
        )
        step1_eq = f"{var}/{ed_v} = {cb_v}/{cd_v}"
        accepted_setups = [
            {"equation": f"{var}/{ed_v} = {cb_v}/{cd_v}", "reasons": [reason]},
            {"equation": f"{ed_v}/{var} = {cd_v}/{cb_v}", "reasons": [reason]},
            {"equation": f"{var}/{cb_v} = {ed_v}/{cd_v}", "reasons": [reason]},
            {"equation": f"{cd_v}*{var} = {ed_v * cb_v}", "reasons": [reason]},
        ]
        retry_spec = {
            "steps": [
                {
                    "row_id": "s1",
                    "label": "Similar Triangles Ratio Equation & Reason",
                    "equation": step1_eq,
                    "require_equation": True,
                    "require_reason": True,
                    "reason": reason,
                },
                {
                    "row_id": "s2",
                    "label": "Cross-Multiply",
                    "equation": f"{cd_v}*{var} = {ed_v * cb_v}",
                    "require_equation": True,
                    "require_reason": False,
                },
                {
                    "row_id": "s3",
                    "label": "Final River Width in Metres",
                    "equation": f"{var} = {ab_plain}",
                    "require_equation": False,
                    "require_reason": False,
                    "unit_suffix": "m",
                },
            ]
        }
        sr_spec = StatementReasonSpec(
            mode="single_step_reason",
            reason_bank=bank,
            rows=[
                StatementReasonRowPrompt(
                    row_id="r1",
                    statement_prefix_latex=f"${var} =$",
                    statement_placeholder="Width in m",
                    unit_suffix="m",
                )
            ],
            accepted_setups=accepted_setups,
            accepted_paths=accepted_setups,
            accepted_reasons=[reason],
            retry_working_spec=retry_spec,
        )
        prompt = (
            f"To measure river width ${a_l}{b_l} = {var}\\text{{ m}}$, surveyors stake right-angled triangles "
            f"$\\triangle {a_l}{b_l}{c_l} \\mid\\mid\\mid \\triangle {e_l}{d_l}{c_l}$ with $\\angle {b_l} = \\angle {d_l} = 90^\\circ$ "
            f"meeting at ${c_l}$. Given ${b_l}{c_l} = {cb_v}\\text{{ m}}$, ${d_l}{c_l} = {cd_v}\\text{{ m}}$, and "
            f"${d_l}{e_l} = {ed_v}\\text{{ m}}$, calculate ${var}$ (in m) and select the SA CAPS reason."
        )
        steps = [
            f"$\\dfrac{{{var}}}{{{ed_v}}} = \\dfrac{{{cb_v}}}{{{cd_v}}} \\quad (\\mid\\mid\\mid \\triangle\\text{{s}})$",
            f"${cd_v}{var} = {ed_v * cb_v}$",
            f"${var} = \\dfrac{{{ed_v * cb_v}}}{{{cd_v}}}$",
            f"${var} = {ab_tex}\\text{{ m}}$",
        ]
        mc_options, correct_opt = build_mc_options(
            f"{ab_tex}\\text{{ m}}",
            [
                f"{trap_tex}\\text{{ m}}",
                f"{_fmt_sa_latex(ab_dec + Decimal('3'), 1)}\\text{{ m}}",
                f"{_fmt_sa_latex(max(Decimal('3'), ab_dec - Decimal('3')), 1)}\\text{{ m}}",
                f"{_fmt_sa_latex(ab_dec + Decimal('6'), 1)}\\text{{ m}}",
            ],
            rng,
            wrap_math=True,
        )
        misconceptions = {
            f"{trap_plain} | {reason}": (
                f"Match bank segments along line ${b_l}{c_l}{d_l}$ (${b_l}{c_l}$ with ${d_l}{c_l}$) and perpendiculars "
                f"${a_l}{b_l}$ with ${e_l}{d_l}$."
            ),
        }
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex=(
                    f"From $\\triangle {a_l}{b_l}{c_l} \\mid\\mid\\mid \\triangle {e_l}{d_l}{c_l}$, match river width ${a_l}{b_l}$ "
                    f"with ${e_l}{d_l}$ and bank distance ${b_l}{c_l}$ with ${d_l}{c_l}$."
                ),
                expected_sub_answer_exprs=[f"{step1_eq} | {reason}"],
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex=f"Multiply ${ed_v} \\times {cb_v}$ and divide by ${cd_v}$ with reason $\\mid\\mid\\mid \\triangle\\text{{s}}$.",
                expected_sub_answer_exprs=[f"{ab_plain} | {reason}"],
            ),
        ]
        return {
            "prompt": prompt,
            "target_list": [f"{ab_plain} | {reason}"],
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

    # --- KP 4C: Pythagoras + Similarity Capstone ---
    sv = params["sub_variant"]
    a_l, b_l, c_l = params["a_l"], params["b_l"], params["c_l"]
    d_l, e_l, f_l = params["d_l"], params["e_l"], params["f_l"]
    tri1, tri2 = f"{a_l}{b_l}{c_l}", f"{d_l}{e_l}{f_l}"
    assert verify_vertex_correspondence(tri1, tri2, {a_l: d_l, b_l: e_l, c_l: f_l})

    a1, b1, c1 = int(params["a1"]), int(params["b1"]), int(params["c1"])
    a2_d = Decimal(params["a2_str"])
    x_dec = Decimal(params["x_val_str"])
    a2_p, a2_tx = _fmt_sa_plain(a2_d, 1), _fmt_sa_latex(a2_d, 1)
    x_plain, x_tex = _fmt_sa_plain(x_dec, 1), _fmt_sa_latex(x_dec, 1)
    tri1_miss = int(params["tri1_missing_side"])
    var = params["unknown_var"]
    reason = "||| △s"
    pyth = "Pythagoras"

    if sv == "find_hypotenuse":
        seg_lbls = {
            "seg_ab": format_sa_length_label(a1, decimal_places=0),
            "seg_bc": format_sa_length_label(b1, decimal_places=0),
            "seg_de": format_sa_length_label(a2_d, decimal_places=1),
            "seg_df": f"{var} cm",
        }
        pyth_eq = f"{a_l}{c_l}^2 = {a1}^2 + {b1}^2"
        tri1_side_name = f"{a_l}{c_l}"
        tri2_target_name = f"{d_l}{f_l}"
        given_tri1 = f"${a_l}{b_l} = {a1}\\text{{ cm}}$ and ${b_l}{c_l} = {b1}\\text{{ cm}}$"
        accepted_setups = [
            {"equation": f"{a_l}{c_l}^2 = {a1}^2 + {b1}^2", "reasons": [pyth]},
            {"equation": f"{a_l}{c_l}^2 = {b1}^2 + {a1}^2", "reasons": [pyth]},
            {"equation": f"{a_l}{c_l}^2 = {c1 * c1}", "reasons": [pyth]},
            {"equation": f"{var}/{c1} = {a2_p}/{a1}", "reasons": [reason]},
            {"equation": f"{c1}/{var} = {a1}/{a2_p}", "reasons": [reason]},
            {"equation": f"{a1}*{var} = {_fmt_sa_plain(Decimal(c1) * a2_d, 1)}", "reasons": [reason]},
        ]
        steps = [
            f"${a_l}{c_l}^2 = {a1}^2 + {b1}^2 \\quad (\\text{{Pythagoras}})$",
            f"${a_l}{c_l} = {c1}\\text{{ cm}}$",
            f"$\\dfrac{{{var}}}{{{c1}}} = \\dfrac{{{a2_tx}}}{{{a1}}} \\quad (\\mid\\mid\\mid \\triangle\\text{{s}})$",
            f"${var} = {x_tex}\\text{{ cm}}$",
        ]
        hint1 = (
            f"First use the Theorem of Pythagoras in right-angled $\\triangle {tri1}$ to find hypotenuse "
            f"${a_l}{c_l}$, then scale it to ${d_l}{f_l}$ using $\\mid\\mid\\mid \\triangle\\text{{s}}$."
        )
    else:
        seg_lbls = {
            "seg_ab": format_sa_length_label(a1, decimal_places=0),
            "seg_ac": format_sa_length_label(c1, decimal_places=0),
            "seg_de": format_sa_length_label(a2_d, decimal_places=1),
            "seg_ef": f"{var} cm",
        }
        pyth_eq = f"{b_l}{c_l}^2 = {c1}^2 - {a1}^2"
        tri1_side_name = f"{b_l}{c_l}"
        tri2_target_name = f"{e_l}{f_l}"
        given_tri1 = f"${a_l}{b_l} = {a1}\\text{{ cm}}$ and hypotenuse ${a_l}{c_l} = {c1}\\text{{ cm}}$"
        accepted_setups = [
            {"equation": f"{b_l}{c_l}^2 = {c1}^2 - {a1}^2", "reasons": [pyth]},
            {"equation": f"{b_l}{c_l}^2 + {a1}^2 = {c1}^2", "reasons": [pyth]},
            {"equation": f"{a1}^2 + {b_l}{c_l}^2 = {c1}^2", "reasons": [pyth]},
            {"equation": f"{b_l}{c_l}^2 = {b1 * b1}", "reasons": [pyth]},
            {"equation": f"{var}/{b1} = {a2_p}/{a1}", "reasons": [reason]},
            {"equation": f"{b1}/{var} = {a1}/{a2_p}", "reasons": [reason]},
            {"equation": f"{a1}*{var} = {_fmt_sa_plain(Decimal(b1) * a2_d, 1)}", "reasons": [reason]},
        ]
        steps = [
            f"${b_l}{c_l}^2 = {c1}^2 - {a1}^2 \\quad (\\text{{Pythagoras}})$",
            f"${b_l}{c_l} = {b1}\\text{{ cm}}$",
            f"$\\dfrac{{{var}}}{{{b1}}} = \\dfrac{{{a2_tx}}}{{{a1}}} \\quad (\\mid\\mid\\mid \\triangle\\text{{s}})$",
            f"${var} = {x_tex}\\text{{ cm}}$",
        ]
        hint1 = (
            f"First use the Theorem of Pythagoras in right-angled $\\triangle {tri1}$ to calculate leg "
            f"${b_l}{c_l}$ (subtract the squares), then scale to ${e_l}{f_l}$ using $\\mid\\mid\\mid \\triangle\\text{{s}}$."
        )

    diagram = build_pythagoras_similar_pair_diagram(
        a_l=a_l, b_l=b_l, c_l=c_l, d_l=d_l, e_l=e_l, f_l=f_l, seed=seed, seg_labels=seg_lbls,
    )
    bank = _build_reason_bank(
        [reason, pyth],
        ("∠∠∠", "sides in prop.", "≡ △s", "sum of ∠s in △"),
        rng,
        min_size=5,
        max_size=6,
    )
    retry_spec = {
        "steps": [
            {
                "row_id": "s1",
                "label": f"Pythagoras in △{tri1} (or Scale Ratio) & Reason",
                "equation": pyth_eq,
                "require_equation": True,
                "require_reason": True,
                "reason": pyth,
            },
            {
                "row_id": "s2",
                "label": f"Missing Side {tri1_side_name} in △{tri1}",
                "equation": f"{tri1_side_name} = {tri1_miss}",
                "require_equation": True,
                "require_reason": False,
            },
            {
                "row_id": "s3",
                "label": f"Scale to {tri2_target_name} via Similar Triangles",
                "equation": f"{var}/{tri1_miss} = {a2_p}/{a1}",
                "require_equation": True,
                "require_reason": False,
            },
            {
                "row_id": "s4",
                "label": "Final Answer",
                "equation": f"{var} = {x_plain}",
                "require_equation": False,
                "require_reason": False,
                "unit_suffix": "cm",
            },
        ]
    }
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
        accepted_reasons=[reason, pyth],
        retry_working_spec=retry_spec,
    )
    prompt = (
        f"Right-angled triangles $\\triangle {tri1}$ ($\\angle {b_l} = 90^\\circ$) and "
        f"$\\triangle {tri2}$ ($\\angle {e_l} = 90^\\circ$) are similar ($\\triangle {tri1} \\mid\\mid\\mid \\triangle {tri2}$). "
        f"Given {given_tri1} and ${d_l}{e_l} = {a2_tx}\\text{{ cm}}$, calculate ${var} = {tri2_target_name}$ (in cm) "
        "and select a valid SA CAPS reason."
    )
    mc_options, correct_opt = build_mc_options(
        f"{x_tex}\\text{{ cm}}",
        [
            f"{tri1_miss}\\text{{ cm}}",
            f"{_fmt_sa_latex(x_dec + Decimal('3'), 1)}\\text{{ cm}}",
            f"{_fmt_sa_latex(max(Decimal('3'), x_dec - Decimal('3')), 1)}\\text{{ cm}}",
            f"{_fmt_sa_latex(x_dec + Decimal('6'), 1)}\\text{{ cm}}",
        ],
        rng,
        wrap_math=True,
    )
    misconceptions = {
        f"{tri1_miss} | {reason}": f"You found ${tri1_side_name} = {tri1_miss}\\text{{ cm}}$ in $\\triangle {tri1}$; now scale it to $\\triangle {tri2}$.",
        f"{tri1_miss} | {pyth}": f"You found ${tri1_side_name} = {tri1_miss}\\text{{ cm}}$ in $\\triangle {tri1}$; now scale it to $\\triangle {tri2}$.",
    }
    socratic = [
        SocraticStepServerOnly(
            step_index=0,
            hint_sa_latex=hint1,
            expected_sub_answer_exprs=[f"{pyth_eq} | {pyth}"],
        ),
        SocraticStepServerOnly(
            step_index=1,
            hint_sa_latex=(
                f"With ${tri1_side_name} = {tri1_miss}\\text{{ cm}}$, solve $\\dfrac{{{var}}}{{{tri1_miss}}} = \\dfrac{{{a2_tx}}}{{{a1}}}$ "
                f"($\\mid\\mid\\mid \\triangle\\text{{s}}$)."
            ),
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
        "accepted_reasons": [reason, pyth],
        "mc_options": mc_options,
        "correct_opt": correct_opt,
        "misconceptions": misconceptions,
        "socratic": socratic,
    }


# ---------------------------------------------------------------------------
# Concept-Matched, Spoiler-Free Interactive Worked Examples (All 12 Tasks)
# ---------------------------------------------------------------------------


def _build_worked_example(
    task_id: str,
    we_params: dict[str, Any],
    seed: int,
    spec_title: str,
) -> InteractiveWorkedExample:
    """Build a concept-matched, Rule 10 & Guard 4 compliant worked example with diagram_spec and highlight IDs."""
    # --- KP 1: Complex Topologies & Corresponding Ratio Setup MCQ ---
    if task_id == "complex_similarity_setup_mcq":
        sv = we_params["sub_variant"]
        a_l, b_l, c_l, d_l, e_l = we_params["a_l"], we_params["b_l"], we_params["c_l"], we_params["d_l"], we_params["e_l"]
        w_var = we_params["we_var"]

        if sv == "nested_full_side_ratio":
            ad_v, db_v, ab_v = int(we_params["ad_val"]), int(we_params["db_val"]), int(we_params["ab_val"])
            de_v = int(we_params["de_val"])
            bc_plain = _fmt_sa_plain(Decimal(we_params["bc_str"]), 1)
            diagram = build_nested_parallel_diagram(
                a_l=a_l, b_l=b_l, c_l=c_l, d_l=d_l, e_l=e_l, seed=seed,
                t_ratio=float(ad_v) / float(ab_v),
                seg_labels={
                    "seg_ad": format_sa_length_label(ad_v, decimal_places=0),
                    "seg_db": format_sa_length_label(db_v, decimal_places=0),
                    "seg_de": format_sa_length_label(de_v, decimal_places=0),
                    "seg_bc": f"{w_var} cm",
                },
            )
            return build_geometry_worked_example(
                rule_summary_sa_latex=_RULE_SUMMARY,
                example_prompt_sa_latex=(
                    f"In $\\triangle {a_l}{b_l}{c_l}$, ${d_l}{e_l} \\parallel {b_l}{c_l}$ with ${a_l}{d_l} = {ad_v}\\text{{ cm}}$, "
                    f"${d_l}{b_l} = {db_v}\\text{{ cm}}$, and ${d_l}{e_l} = {de_v}\\text{{ cm}}$. "
                    f"Use the full-side ratio $\\dfrac{{{a_l}{d_l}}}{{{a_l}{b_l}}} = \\dfrac{{{d_l}{e_l}}}{{{b_l}{c_l}}}$ to find ${w_var} = {b_l}{c_l}$."
                ),
                solution_steps=[
                    f"${a_l}{b_l} = {ad_v} + {db_v}$",
                    f"$\\dfrac{{{w_var}}}{{{de_v}}} = \\dfrac{{{ab_v}}}{{{ad_v}}} \\quad (\\mid\\mid\\mid \\triangle\\text{{s}})$",
                    f"${w_var} = \\dfrac{{{de_v * ab_v}}}{{{ad_v}}}$",
                ],
                step_labels=[
                    f"Add {a_l}{d_l} and {d_l}{b_l} to get the full triangle side {a_l}{b_l} = {ab_v} cm",
                    f"Compare full sides {a_l}{b_l} and {a_l}{d_l} (never {d_l}{b_l} alone)",
                    f"Multiply across by {de_v} and divide by {ad_v}",
                ],
                step_highlight_ids=[["seg_ad", "seg_db"], ["seg_ad", "seg_db", "seg_de", "seg_bc"], ["seg_bc"]],
                faded_step_prompt_latex=f"${w_var} = \\square$",
                faded_step_canonical_answer=bc_plain,
                notebook_title=spec_title,
                diagram_spec=diagram,
            )

        if sv == "bowtie_vertex_order":
            ang_a, ang_b, ang_c = int(we_params["ang_a"]), int(we_params["ang_b"]), int(we_params["ang_c"])
            diagram = build_bowtie_similar_diagram(
                a_l=a_l, b_l=b_l, c_l=c_l, d_l=d_l, e_l=e_l, seed=seed, scale_k=1.42,
                ang_labels={
                    "ang_a": format_sa_angle_label(ang_a, 0),
                    "ang_c1": format_sa_angle_label(ang_c, 0),
                    "ang_d": w_var,
                },
                hl_ang="ang_d",
            )
            return build_geometry_worked_example(
                rule_summary_sa_latex=_RULE_SUMMARY,
                example_prompt_sa_latex=(
                    f"In parallel bowtie ${a_l}{b_l} \\parallel {d_l}{e_l}$ crossing at ${c_l}$, "
                    f"$\\angle {a_l} = {ang_a}^\\circ$ and $\\angle {a_l}{c_l}{b_l} = {ang_c}^\\circ$. "
                    f"Match the crossed vertex order $\\triangle {a_l}{b_l}{c_l} \\mid\\mid\\mid \\triangle {e_l}{d_l}{c_l}$ "
                    f"to find ${w_var} = \\angle {d_l}$."
                ),
                solution_steps=[
                    f"Alternate angles give $\\triangle {a_l}{b_l}{c_l} \\mid\\mid\\mid \\triangle {e_l}{d_l}{c_l}$ ($\\angle\\angle\\angle$).",
                    f"${w_var} = 180 - {ang_a + ang_c}$",
                ],
                step_labels=[
                    "Write the crossed bowtie vertex order by pairing alternate angles",
                    "Subtract the two known angles from 180° to find angle B and equal angle D",
                ],
                step_highlight_ids=[["seg_ab", "seg_de", a_l, e_l, b_l, d_l], ["ang_a", "ang_c1", "ang_d"]],
                faded_step_prompt_latex=f"${w_var} = \\square^\\circ$",
                faded_step_canonical_answer=str(ang_b),
                notebook_title=spec_title,
                diagram_spec=diagram,
            )

        if sv == "flipped_vertex_order":
            ang_a, ang_b, ang_c = int(we_params["ang_a"]), int(we_params["ang_b"]), int(we_params["ang_c"])
            diagram = build_flipped_nonparallel_diagram(
                a_l=a_l, b_l=b_l, c_l=c_l, d_l=d_l, e_l=e_l, mode="dot", seed=seed,
                ang_labels={
                    "ang_a": format_sa_angle_label(ang_a, 0),
                    "ang_c": w_var,
                },
                hl_ang="ang_c",
            )
            return build_geometry_worked_example(
                rule_summary_sa_latex=_RULE_SUMMARY,
                example_prompt_sa_latex=(
                    f"In flipped overlapping triangles with $\\angle {a_l} = {ang_a}^\\circ$ and "
                    f"$\\angle {a_l}{b_l}{c_l} = \\angle {a_l}{e_l}{d_l} = {ang_b}^\\circ$ (not parallel), "
                    f"match reversed order $\\triangle {a_l}{b_l}{c_l} \\mid\\mid\\mid \\triangle {a_l}{e_l}{d_l}$ "
                    f"to find ${w_var} = \\angle {c_l}$."
                ),
                solution_steps=[
                    f"Common ${a_l}$ and equal dots give $\\triangle {a_l}{b_l}{c_l} \\mid\\mid\\mid \\triangle {a_l}{e_l}{d_l}$.",
                    f"${w_var} = 180 - {ang_a + ang_b}$",
                ],
                step_labels=[
                    "Write the flipped vertex order from the shared angle and equal dot pair",
                    "Subtract the two known angles from 180° to find the third angle",
                ],
                step_highlight_ids=[["ang_a", "ang_b_dot", "ang_e_dot"], ["ang_a", "ang_c"]],
                faded_step_prompt_latex=f"${w_var} = \\square^\\circ$",
                faded_step_canonical_answer=str(ang_c),
                notebook_title=spec_title,
                diagram_spec=diagram,
            )

        if sv == "bowtie_transversal_ratio":
            ac_v, bc_v, ec_v = int(we_params["bow_ac"]), int(we_params["bow_bc"]), int(we_params["bow_ec"])
            dc_plain = _fmt_sa_plain(Decimal(we_params["bow_dc_str"]), 1)
            diagram = build_bowtie_similar_diagram(
                a_l=a_l, b_l=b_l, c_l=c_l, d_l=d_l, e_l=e_l, seed=seed,
                scale_k=float(ec_v) / float(ac_v),
                seg_labels={
                    "seg_ac": format_sa_length_label(ac_v, decimal_places=0),
                    "seg_bc": format_sa_length_label(bc_v, decimal_places=0),
                    "seg_ec": format_sa_length_label(ec_v, decimal_places=0),
                    "seg_dc": f"{w_var} cm",
                },
            )
            return build_geometry_worked_example(
                rule_summary_sa_latex=_RULE_SUMMARY,
                example_prompt_sa_latex=(
                    f"In parallel bowtie $\\triangle {a_l}{b_l}{c_l} \\mid\\mid\\mid \\triangle {e_l}{d_l}{c_l}$ "
                    f"(${a_l}{b_l} \\parallel {d_l}{e_l}$), ${a_l}{c_l} = {ac_v}\\text{{ cm}}$, ${b_l}{c_l} = {bc_v}\\text{{ cm}}$, "
                    f"and ${e_l}{c_l} = {ec_v}\\text{{ cm}}$. Set up the same-transversal ratio to find ${w_var} = {d_l}{c_l}$."
                ),
                solution_steps=[
                    f"$\\dfrac{{{w_var}}}{{{bc_v}}} = \\dfrac{{{ec_v}}}{{{ac_v}}} \\quad (\\mid\\mid\\mid \\triangle\\text{{s}})$",
                    f"${w_var} = \\dfrac{{{bc_v * ec_v}}}{{{ac_v}}}$",
                ],
                step_labels=[
                    "Pair segments lying on the exact same straight transversals",
                    f"Multiply both sides by {bc_v} and divide by {ac_v}",
                ],
                step_highlight_ids=[["seg_ac", "seg_ec", "seg_bc", "seg_dc"], ["seg_dc"]],
                faded_step_prompt_latex=f"${w_var} = \\square$",
                faded_step_canonical_answer=dc_plain,
                notebook_title=spec_title,
                diagram_spec=diagram,
            )

        # flipped_side_ratio
        ae_v, ad_v, ab_v, db_v = int(we_params["fl_ae"]), int(we_params["fl_ad"]), int(we_params["fl_ab"]), int(we_params["fl_db"])
        ac_plain = _fmt_sa_plain(Decimal(we_params["fl_ac_str"]), 1)
        diagram = build_flipped_nonparallel_diagram(
            a_l=a_l, b_l=b_l, c_l=c_l, d_l=d_l, e_l=e_l, mode="dot", seed=seed,
            seg_labels={
                "seg_ad": format_sa_length_label(ad_v, decimal_places=0),
                "seg_db": format_sa_length_label(db_v, decimal_places=0),
                "seg_ae": format_sa_length_label(ae_v, decimal_places=0),
            },
        )
        return build_geometry_worked_example(
            rule_summary_sa_latex=_RULE_SUMMARY,
            example_prompt_sa_latex=(
                f"In flipped similar triangles $\\triangle {a_l}{b_l}{c_l} \\mid\\mid\\mid \\triangle {a_l}{e_l}{d_l}$, "
                f"${a_l}{d_l} = {ad_v}\\text{{ cm}}$, ${d_l}{b_l} = {db_v}\\text{{ cm}}$, and ${a_l}{e_l} = {ae_v}\\text{{ cm}}$. "
                f"Use the flipped ratio $\\dfrac{{{a_l}{c_l}}}{{{a_l}{d_l}}} = \\dfrac{{{a_l}{b_l}}}{{{a_l}{e_l}}}$ to find ${w_var} = {a_l}{c_l}$."
            ),
            solution_steps=[
                f"${a_l}{b_l} = {ad_v} + {db_v}$",
                f"$\\dfrac{{{w_var}}}{{{ad_v}}} = \\dfrac{{{ab_v}}}{{{ae_v}}} \\quad (\\mid\\mid\\mid \\triangle\\text{{s}})$",
                f"${w_var} = \\dfrac{{{ab_v * ad_v}}}{{{ae_v}}}$",
            ],
            step_labels=[
                f"Add {a_l}{d_l} and {d_l}{b_l} to get full side {a_l}{b_l} = {ab_v} cm",
                f"Read matching flipped sides from △{a_l}{b_l}{c_l} ||| △{a_l}{e_l}{d_l}",
                f"Multiply by {ad_v} and divide by {ae_v}",
            ],
            step_highlight_ids=[["seg_ad", "seg_db"], ["seg_ad", "seg_ae", "seg_ec"], ["seg_ae", "seg_ec"]],
            faded_step_prompt_latex=f"${w_var} = \\square$",
            faded_step_canonical_answer=ac_plain,
            notebook_title=spec_title,
            diagram_spec=diagram,
        )

    # --- KP 2 & KP 3: Formal 3-Statement ∠∠∠ Proofs ---
    if task_id in (
        "nested_parallel_proof_sr",
        "bowtie_parallel_proof_sr",
        "flipped_common_angle_proof_sr",
        "flipped_right_angle_proof_sr",
    ):
        a_l, b_l, c_l, d_l, e_l = we_params["a_l"], we_params["b_l"], we_params["c_l"], we_params["d_l"], we_params["e_l"]
        ang_a, ang_b, ang_c = int(we_params["ang_a"]), int(we_params["ang_b"]), int(we_params["ang_c"])
        w_var = we_params["we_var"]
        rng_we = random.Random(seed * 31 + 11)
        proof = _build_aaa_proof_payload(task_id, we_params, rng_we)
        hl_intro = [a_l, b_l, c_l, d_l, e_l]

        if task_id == "nested_parallel_proof_sr":
            diagram = build_nested_parallel_diagram(
                a_l=a_l, b_l=b_l, c_l=c_l, d_l=d_l, e_l=e_l, seed=seed, t_ratio=0.52,
                ang_labels={
                    "ang_a": format_sa_angle_label(ang_a, 0),
                    "ang_ade": format_sa_angle_label(ang_b, 0),
                    "ang_c": w_var,
                },
                hl_ang="ang_c",
            )
            ex_prompt = (
                f"In $\\triangle {a_l}{b_l}{c_l}$, ${d_l}{e_l} \\parallel {b_l}{c_l}$ with $\\angle {a_l} = {ang_a}^\\circ$ "
                f"and $\\angle {a_l}{d_l}{e_l} = {ang_b}^\\circ$. Model the $\\angle\\angle\\angle$ proof "
                f"and find ${w_var} = \\angle {c_l}$."
            )
            hl_ids = [
                hl_intro,
                ["ang_a", a_l],
                ["seg_de", "seg_bc", "ang_ade", b_l],
                ["seg_de", "seg_bc", "ang_c", e_l],
                hl_intro,
                ["ang_a", "ang_ade", "ang_c"],
            ]
            step_labels = [
                _PROOF_HEADER_EXPLANATION,
                f"Identify common angle {a_l} shared by both nested triangles",
                "Pair the left corresponding angles using the parallel lines",
                "Pair the right corresponding angles (or sum of angles in triangle)",
                "Conclude similarity in exact corresponding vertex order",
                "Use sum of angles in triangle to find the third angle",
            ]
            final_calc_step = f"${w_var} = 180 - {ang_a + ang_b}$"
            faded_ans = str(ang_c)

        elif task_id == "bowtie_parallel_proof_sr":
            diagram = build_bowtie_similar_diagram(
                a_l=a_l, b_l=b_l, c_l=c_l, d_l=d_l, e_l=e_l, seed=seed, scale_k=1.42,
                ang_labels={
                    "ang_a": format_sa_angle_label(ang_a, 0),
                    "ang_c1": format_sa_angle_label(ang_c, 0),
                    "ang_d": w_var,
                },
                hl_ang="ang_d",
            )
            ex_prompt = (
                f"In bowtie ${a_l}{b_l}{c_l}{d_l}{e_l}$ with ${a_l}{b_l} \\parallel {d_l}{e_l}$, "
                f"$\\angle {a_l} = {ang_a}^\\circ$ and $\\angle {a_l}{c_l}{b_l} = {ang_c}^\\circ$. "
                f"Model the $\\angle\\angle\\angle$ proof and find ${w_var} = \\angle {d_l}$."
            )
            hl_ids = [
                hl_intro,
                [c_l, "ang_c1"],
                ["seg_ab", "seg_de", "ang_a", e_l],
                ["seg_ab", "seg_de", b_l, "ang_d"],
                hl_intro,
                ["ang_a", "ang_c1", "ang_d"],
            ]
            step_labels = [
                _PROOF_HEADER_EXPLANATION,
                f"Equate vertically opposite angles at intersection {c_l}",
                "Equate first pair of alternate interior angles",
                "Equate second pair of alternate interior angles",
                "Conclude similarity in crossed bowtie vertex order",
                "Subtract the two known angles from 180° to find the third angle",
            ]
            final_calc_step = f"${w_var} = 180 - {ang_a + ang_c}$"
            faded_ans = str(ang_b)

        else:  # flipped_common_angle_proof_sr or flipped_right_angle_proof_sr
            is_right = task_id == "flipped_right_angle_proof_sr"
            mode = "right" if is_right else "dot"
            diagram = build_flipped_nonparallel_diagram(
                a_l=a_l, b_l=b_l, c_l=c_l, d_l=d_l, e_l=e_l, mode=mode, seed=seed,
                ang_labels={
                    "ang_a": format_sa_angle_label(ang_a, 0),
                    "ang_c": w_var,
                },
                hl_ang="ang_c",
            )
            if is_right:
                ex_prompt = (
                    f"In $\\triangle {a_l}{b_l}{c_l}$, ${d_l}$ lies on ${a_l}{b_l}$ and ${e_l}$ lies on ${a_l}{c_l}$ with "
                    f"$\\angle {a_l} = {ang_a}^\\circ$, $\\angle {a_l}{b_l}{c_l} = 90^\\circ$, and $\\angle {a_l}{e_l}{d_l} = 90^\\circ$. "
                    f"Model the $\\angle\\angle\\angle$ proof and find ${w_var} = \\angle {c_l}$."
                )
            else:
                ex_prompt = (
                    f"In $\\triangle {a_l}{b_l}{c_l}$, ${d_l}$ lies on ${a_l}{b_l}$ and ${e_l}$ lies on ${a_l}{c_l}$ with "
                    f"$\\angle {a_l} = {ang_a}^\\circ$ and $\\angle {a_l}{b_l}{c_l} = \\angle {a_l}{e_l}{d_l} = {ang_b}^\\circ$. "
                    f"Model the $\\angle\\angle\\angle$ proof and find ${w_var} = \\angle {c_l}$."
                )
            mark_hl = ["ang_right_b", "ang_right_e"] if is_right else ["ang_b_dot", "ang_e_dot"]
            hl_ids = [
                hl_intro,
                ["ang_a", a_l],
                mark_hl,
                ["ang_c", d_l],
                hl_intro,
                ["ang_a", "ang_c"],
            ]
            step_labels = [
                _PROOF_HEADER_EXPLANATION,
                f"Identify common angle {a_l} shared by both triangles",
                "State the given equal right-angle pair from the diagram" if is_right else "State the given equal angle pair from the diagram markings",
                "Conclude the remaining third angles are equal (sum of angles in triangle)",
                "Write the similarity conclusion in flipped vertex order",
                "Subtract the sum of the two known angles from 180°",
            ]
            final_calc_step = f"${w_var} = 180 - {ang_a + ang_b}$"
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
                final_calc_step,
            ],
            step_labels=step_labels,
            step_highlight_ids=hl_ids,
            faded_step_prompt_latex=f"${w_var} = \\square^\\circ$",
            faded_step_canonical_answer=faded_ans,
            notebook_title=spec_title,
            diagram_spec=diagram,
        )

    # --- KP 2A: Nested Parallel Find Base (Full Side) ---
    if task_id == "nested_find_base_full_side_sr":
        sv = we_params["sub_variant"]
        a_l, b_l, c_l, d_l, e_l = we_params["a_l"], we_params["b_l"], we_params["c_l"], we_params["d_l"], we_params["e_l"]
        ad_v, db_v, ab_v = int(we_params["ad_val"]), int(we_params["db_val"]), int(we_params["ab_val"])
        g_base = int(we_params["given_base"])
        x_plain = _fmt_sa_plain(Decimal(we_params["x_val_str"]), 1)
        var = we_params["unknown_var"]
        if sv == "find_outer_base":
            seg_lbls = {
                "seg_ad": format_sa_length_label(ad_v, decimal_places=0),
                "seg_db": format_sa_length_label(db_v, decimal_places=0),
                "seg_de": format_sa_length_label(g_base, decimal_places=0),
                "seg_bc": f"{var} cm",
            }
            ex_prompt = (
                f"In $\\triangle {a_l}{b_l}{c_l}$, ${d_l}{e_l} \\parallel {b_l}{c_l}$ with ${a_l}{d_l} = {ad_v}\\text{{ cm}}$, "
                f"${d_l}{b_l} = {db_v}\\text{{ cm}}$, and ${d_l}{e_l} = {g_base}\\text{{ cm}}$. Find ${var} = {b_l}{c_l}$."
            )
            we_steps = [
                f"${a_l}{b_l} = {ad_v} + {db_v}$",
                f"$\\dfrac{{{var}}}{{{g_base}}} = \\dfrac{{{ab_v}}}{{{ad_v}}} \\quad (\\mid\\mid\\mid \\triangle\\text{{s}})$",
                f"${var} = \\dfrac{{{g_base * ab_v}}}{{{ad_v}}}$",
            ]
            hl_ids = [["seg_ad", "seg_db"], ["seg_ad", "seg_db", "seg_de", "seg_bc"], ["seg_bc"]]
        else:
            seg_lbls = {
                "seg_ad": format_sa_length_label(ad_v, decimal_places=0),
                "seg_db": format_sa_length_label(db_v, decimal_places=0),
                "seg_de": f"{var} cm",
                "seg_bc": format_sa_length_label(g_base, decimal_places=0),
            }
            ex_prompt = (
                f"In $\\triangle {a_l}{b_l}{c_l}$, ${d_l}{e_l} \\parallel {b_l}{c_l}$ with ${a_l}{d_l} = {ad_v}\\text{{ cm}}$, "
                f"${d_l}{b_l} = {db_v}\\text{{ cm}}$, and ${b_l}{c_l} = {g_base}\\text{{ cm}}$. Find ${var} = {d_l}{e_l}$."
            )
            we_steps = [
                f"${a_l}{b_l} = {ad_v} + {db_v}$",
                f"$\\dfrac{{{var}}}{{{g_base}}} = \\dfrac{{{ad_v}}}{{{ab_v}}} \\quad (\\mid\\mid\\mid \\triangle\\text{{s}})$",
                f"${var} = \\dfrac{{{g_base * ad_v}}}{{{ab_v}}}$",
            ]
            hl_ids = [["seg_ad", "seg_db"], ["seg_ad", "seg_db", "seg_de", "seg_bc"], ["seg_de"]]
        diagram = build_nested_parallel_diagram(
            a_l=a_l, b_l=b_l, c_l=c_l, d_l=d_l, e_l=e_l, seed=seed,
            t_ratio=float(ad_v) / float(ab_v), seg_labels=seg_lbls,
        )
        return build_geometry_worked_example(
            rule_summary_sa_latex=_RULE_SUMMARY,
            example_prompt_sa_latex=ex_prompt,
            solution_steps=we_steps,
            step_labels=[
                f"Add {a_l}{d_l} and {d_l}{b_l} to get the full side {a_l}{b_l} = {ab_v} cm",
                "Write the full-side proportion from the nested similar triangles",
                f"Multiply across and simplify to solve for {var}",
            ],
            step_highlight_ids=hl_ids,
            faded_step_prompt_latex=f"${var} = \\square$",
            faded_step_canonical_answer=x_plain,
            notebook_title=spec_title,
            diagram_spec=diagram,
        )

    # --- KP 2B: Nested Parallel Find Sub-Segment DB ---
    if task_id == "nested_find_subsegment_sr":
        a_l, b_l, c_l, d_l, e_l = we_params["a_l"], we_params["b_l"], we_params["c_l"], we_params["d_l"], we_params["e_l"]
        ad_v, de_v, bc_v = int(we_params["ad_val"]), int(we_params["de_val"]), int(we_params["bc_val"])
        ab_dec, db_dec = Decimal(we_params["ab_val_str"]), Decimal(we_params["x_val_str"])
        ab_tex = _fmt_sa_latex(ab_dec, 1)
        db_plain = _fmt_sa_plain(db_dec, 1)
        var = we_params["unknown_var"]
        diagram = build_nested_parallel_diagram(
            a_l=a_l, b_l=b_l, c_l=c_l, d_l=d_l, e_l=e_l, seed=seed,
            t_ratio=float(Decimal(ad_v) / ab_dec),
            seg_labels={
                "seg_ad": format_sa_length_label(ad_v, decimal_places=0),
                "seg_db": f"{var} cm",
                "seg_de": format_sa_length_label(de_v, decimal_places=0),
                "seg_bc": format_sa_length_label(bc_v, decimal_places=0),
            },
        )
        return build_geometry_worked_example(
            rule_summary_sa_latex=_RULE_SUMMARY,
            example_prompt_sa_latex=(
                f"In $\\triangle {a_l}{b_l}{c_l}$, ${d_l}{e_l} \\parallel {b_l}{c_l}$ with ${a_l}{d_l} = {ad_v}\\text{{ cm}}$, "
                f"${d_l}{e_l} = {de_v}\\text{{ cm}}$, and ${b_l}{c_l} = {bc_v}\\text{{ cm}}$. Find lower segment ${var} = {d_l}{b_l}$."
            ),
            solution_steps=[
                f"$\\dfrac{{{a_l}{b_l}}}{{{ad_v}}} = \\dfrac{{{bc_v}}}{{{de_v}}} \\quad (\\mid\\mid\\mid \\triangle\\text{{s}})$",
                f"${a_l}{b_l} = {ab_tex}$",
                f"${var} = {ab_tex} - {ad_v}$",
            ],
            step_labels=[
                f"Set up the full-side proportion to find {a_l}{b_l} first",
                f"Solve the proportion to obtain full side {a_l}{b_l}",
                f"Subtract upper segment {a_l}{d_l} from full side {a_l}{b_l}",
            ],
            step_highlight_ids=[["seg_ad", "seg_db", "seg_de", "seg_bc"], ["seg_ad", "seg_db"], ["seg_db"]],
            faded_step_prompt_latex=f"${var} = \\square$",
            faded_step_canonical_answer=db_plain,
            notebook_title=spec_title,
            diagram_spec=diagram,
        )

    # --- KP 3A: Bowtie Parallel Unknown Side ---
    if task_id == "bowtie_unknown_side_sr":
        sv = we_params["sub_variant"]
        a_l, b_l, c_l, d_l, e_l = we_params["a_l"], we_params["b_l"], we_params["c_l"], we_params["d_l"], we_params["e_l"]
        ac_v, bc_v, ec_v, ab_v = int(we_params["ac_val"]), int(we_params["bc_val"]), int(we_params["ec_val"]), int(we_params["ab_val"])
        is_rnd = bool(we_params["is_rounded_2dp"])
        dp = 2 if is_rnd else 1
        x_plain = _fmt_sa_plain(Decimal(we_params["x_val_str"]), dp)
        var = we_params["unknown_var"]
        rnd_msg = " (round to $2$ decimal places)" if is_rnd else ""
        if sv == "find_transversal_seg":
            seg_lbls = {
                "seg_ac": format_sa_length_label(ac_v, decimal_places=0),
                "seg_bc": format_sa_length_label(bc_v, decimal_places=0),
                "seg_ec": format_sa_length_label(ec_v, decimal_places=0),
                "seg_dc": f"{var} cm",
            }
            ex_prompt = (
                f"In parallel bowtie $\\triangle {a_l}{b_l}{c_l} \\mid\\mid\\mid \\triangle {e_l}{d_l}{c_l}$ "
                f"(${a_l}{b_l} \\parallel {d_l}{e_l}$), ${a_l}{c_l} = {ac_v}\\text{{ cm}}$, ${b_l}{c_l} = {bc_v}\\text{{ cm}}$, "
                f"and ${e_l}{c_l} = {ec_v}\\text{{ cm}}$. Find ${var} = {d_l}{c_l}${rnd_msg}."
            )
            we_steps = [
                f"$\\dfrac{{{var}}}{{{bc_v}}} = \\dfrac{{{ec_v}}}{{{ac_v}}} \\quad (\\mid\\mid\\mid \\triangle\\text{{s}})$",
                f"${ac_v}{var} = {bc_v * ec_v}$",
                f"${var} = \\dfrac{{{bc_v * ec_v}}}{{{ac_v}}}$",
            ]
            hl_ids = [["seg_ac", "seg_ec", "seg_bc", "seg_dc"], ["seg_dc", "seg_ac"], ["seg_dc"]]
        else:
            seg_lbls = {
                "seg_ac": format_sa_length_label(ac_v, decimal_places=0),
                "seg_bc": format_sa_length_label(bc_v, decimal_places=0),
                "seg_ec": format_sa_length_label(ec_v, decimal_places=0),
                "seg_ab": format_sa_length_label(ab_v, decimal_places=0),
                "seg_de": f"{var} cm",
            }
            ex_prompt = (
                f"In parallel bowtie $\\triangle {a_l}{b_l}{c_l} \\mid\\mid\\mid \\triangle {e_l}{d_l}{c_l}$ "
                f"(${a_l}{b_l} \\parallel {d_l}{e_l}$), ${a_l}{c_l} = {ac_v}\\text{{ cm}}$, ${b_l}{c_l} = {bc_v}\\text{{ cm}}$, "
                f"${e_l}{c_l} = {ec_v}\\text{{ cm}}$, and ${a_l}{b_l} = {ab_v}\\text{{ cm}}$. Find ${var} = {d_l}{e_l}${rnd_msg}."
            )
            we_steps = [
                f"$\\dfrac{{{var}}}{{{ab_v}}} = \\dfrac{{{ec_v}}}{{{ac_v}}} \\quad (\\mid\\mid\\mid \\triangle\\text{{s}})$",
                f"${ac_v}{var} = {ab_v * ec_v}$",
                f"${var} = \\dfrac{{{ab_v * ec_v}}}{{{ac_v}}}$",
            ]
            hl_ids = [["seg_ac", "seg_ec", "seg_ab", "seg_de"], ["seg_de", "seg_ac"], ["seg_de"]]
        diagram = build_bowtie_similar_diagram(
            a_l=a_l, b_l=b_l, c_l=c_l, d_l=d_l, e_l=e_l, seed=seed,
            scale_k=float(ec_v) / float(ac_v), seg_labels=seg_lbls,
        )
        return build_geometry_worked_example(
            rule_summary_sa_latex=_RULE_SUMMARY,
            example_prompt_sa_latex=ex_prompt,
            solution_steps=we_steps,
            step_labels=[
                "Match corresponding sides staying on the same straight transversal",
                "Cross-multiply to clear the denominators",
                f"Divide both sides by {ac_v} to calculate {var}",
            ],
            step_highlight_ids=hl_ids,
            faded_step_prompt_latex=f"${var} = \\square$",
            faded_step_canonical_answer=x_plain,
            notebook_title=spec_title,
            diagram_spec=diagram,
        )

    # --- KP 3B: Flipped Non-Parallel / Right-Angled Unknown Side ---
    if task_id == "flipped_unknown_side_sr":
        sv = we_params["sub_variant"]
        a_l, b_l, c_l, d_l, e_l = we_params["a_l"], we_params["b_l"], we_params["c_l"], we_params["d_l"], we_params["e_l"]
        ae_v, ad_v, ab_v, db_v = int(we_params["ae_val"]), int(we_params["ad_val"]), int(we_params["ab_val"]), int(we_params["db_val"])
        ac_plain = _fmt_sa_plain(Decimal(we_params["x_val_str"]), 1)
        var = we_params["unknown_var"]
        mode = "right" if sv == "flipped_right_angle" else "dot"
        diagram = build_flipped_nonparallel_diagram(
            a_l=a_l, b_l=b_l, c_l=c_l, d_l=d_l, e_l=e_l, mode=mode, seed=seed,
            seg_labels={
                "seg_ad": format_sa_length_label(ad_v, decimal_places=0),
                "seg_db": format_sa_length_label(db_v, decimal_places=0),
                "seg_ae": format_sa_length_label(ae_v, decimal_places=0),
            },
        )
        return build_geometry_worked_example(
            rule_summary_sa_latex=_RULE_SUMMARY,
            example_prompt_sa_latex=(
                f"In flipped similar triangles $\\triangle {a_l}{b_l}{c_l} \\mid\\mid\\mid \\triangle {a_l}{e_l}{d_l}$, "
                f"${a_l}{d_l} = {ad_v}\\text{{ cm}}$, ${d_l}{b_l} = {db_v}\\text{{ cm}}$, and ${a_l}{e_l} = {ae_v}\\text{{ cm}}$. "
                f"Find full side ${var} = {a_l}{c_l}$."
            ),
            solution_steps=[
                f"${a_l}{b_l} = {ad_v} + {db_v}$",
                f"$\\dfrac{{{var}}}{{{ad_v}}} = \\dfrac{{{ab_v}}}{{{ae_v}}} \\quad (\\mid\\mid\\mid \\triangle\\text{{s}})$",
                f"${var} = \\dfrac{{{ab_v * ad_v}}}{{{ae_v}}}$",
            ],
            step_labels=[
                f"Add {a_l}{d_l} and {d_l}{b_l} to obtain full side {a_l}{b_l} = {ab_v} cm",
                f"Match flipped sides from △{a_l}{b_l}{c_l} ||| △{a_l}{e_l}{d_l}",
                f"Multiply by {ad_v} and divide by {ae_v} to solve for {var}",
            ],
            step_highlight_ids=[["seg_ad", "seg_db"], ["seg_ad", "seg_ae", "seg_ec"], ["seg_ae", "seg_ec"]],
            faded_step_prompt_latex=f"${var} = \\square$",
            faded_step_canonical_answer=ac_plain,
            notebook_title=spec_title,
            diagram_spec=diagram,
        )

    # --- KP 4A: Indirect Measurement — Sun-Shadow ---
    if task_id == "indirect_measurement_shadow_sr":
        sv = we_params["sub_variant"]
        a_l, b_l, c_l = we_params["a_l"], we_params["b_l"], we_params["c_l"]
        d_l, e_l, f_l = we_params["d_l"], we_params["e_l"], we_params["f_l"]
        h1_d, s1_d, s2_d = Decimal(we_params["h1_str"]), Decimal(we_params["s1_str"]), Decimal(we_params["s2_str"])
        h2_d = Decimal(we_params["x_val_str"])
        is_rnd = sv == "shadow_rounded_2dp"
        dp = 2 if is_rnd else 1
        h1_tx, s1_tx, s2_tx = _fmt_sa_latex(h1_d, 1), _fmt_sa_latex(s1_d, 1), _fmt_sa_latex(s2_d, 1)
        prod_tx = _fmt_sa_latex(h1_d * s2_d, 2)
        h2_plain = _fmt_sa_plain(h2_d, dp)
        var = we_params["unknown_var"]
        diagram = build_shadow_right_pair_diagram(
            a_l=a_l, b_l=b_l, c_l=c_l, d_l=d_l, e_l=e_l, f_l=f_l, seed=seed,
            h1_lbl=format_sa_length_label(h1_d, unit="m", decimal_places=1),
            s1_lbl=format_sa_length_label(s1_d, unit="m", decimal_places=1),
            h2_lbl=f"{var} m",
            s2_lbl=format_sa_length_label(s2_d, unit="m", decimal_places=1),
        )
        rnd_msg = " (round to $2$ decimal places)" if is_rnd else ""
        return build_geometry_worked_example(
            rule_summary_sa_latex=_RULE_SUMMARY,
            example_prompt_sa_latex=(
                f"A ${h1_tx}\\text{{ m}}$ {we_params['obj_small']} casts a ${s1_tx}\\text{{ m}}$ shadow "
                f"while a nearby {we_params['obj_large']} casts a ${s2_tx}\\text{{ m}}$ shadow. "
                f"Find height ${var}$ in metres{rnd_msg}."
            ),
            solution_steps=[
                f"$\\dfrac{{{var}}}{{{h1_tx}}} = \\dfrac{{{s2_tx}}}{{{s1_tx}}} \\quad (\\mid\\mid\\mid \\triangle\\text{{s}})$",
                f"${s1_tx}{var} = {prod_tx}$",
                f"${var} = \\dfrac{{{prod_tx}}}{{{s1_tx}}}$",
            ],
            step_labels=[
                "Pair vertical heights over vertical heights and shadows over shadows",
                "Cross-multiply to clear the denominators",
                f"Divide by {s1_tx.replace('{,}', ',')} to find the height in metres",
            ],
            step_highlight_ids=[["seg_h1", "seg_h2", "seg_s1", "seg_s2"], ["seg_h2", "seg_s1"], ["seg_h2"]],
            faded_step_prompt_latex=f"${var} = \\square$",
            faded_step_canonical_answer=h2_plain,
            notebook_title=spec_title,
            diagram_spec=diagram,
        )

    # --- KP 4B: Indirect Measurement — River-Width Bowtie ---
    if task_id == "indirect_measurement_river_bowtie_sr":
        a_l, b_l, c_l, d_l, e_l = we_params["a_l"], we_params["b_l"], we_params["c_l"], we_params["d_l"], we_params["e_l"]
        ed_v, cd_v, cb_v = int(we_params["ed_val"]), int(we_params["cd_val"]), int(we_params["cb_val"])
        ab_plain = _fmt_sa_plain(Decimal(we_params["x_val_str"]), 1)
        var = we_params["unknown_var"]
        diagram = build_bowtie_similar_diagram(
            a_l=a_l, b_l=b_l, c_l=c_l, d_l=d_l, e_l=e_l, seed=seed,
            scale_k=float(cb_v) / float(cd_v), right_angled=True,
            seg_labels={
                "seg_ab": f"{var} m",
                "seg_bc": format_sa_length_label(cb_v, unit="m", decimal_places=0),
                "seg_dc": format_sa_length_label(cd_v, unit="m", decimal_places=0),
                "seg_de": format_sa_length_label(ed_v, unit="m", decimal_places=0),
            },
        )
        return build_geometry_worked_example(
            rule_summary_sa_latex=_RULE_SUMMARY,
            example_prompt_sa_latex=(
                f"In right-angled river-width bowtie $\\triangle {a_l}{b_l}{c_l} \\mid\\mid\\mid \\triangle {e_l}{d_l}{c_l}$, "
                f"${b_l}{c_l} = {cb_v}\\text{{ m}}$, ${d_l}{c_l} = {cd_v}\\text{{ m}}$, and ${d_l}{e_l} = {ed_v}\\text{{ m}}$. "
                f"Find river width ${var} = {a_l}{b_l}$."
            ),
            solution_steps=[
                f"$\\dfrac{{{var}}}{{{ed_v}}} = \\dfrac{{{cb_v}}}{{{cd_v}}} \\quad (\\mid\\mid\\mid \\triangle\\text{{s}})$",
                f"${cd_v}{var} = {ed_v * cb_v}$",
                f"${var} = \\dfrac{{{ed_v * cb_v}}}{{{cd_v}}}$",
            ],
            step_labels=[
                "Match perpendicular river width with survey leg and bank segments along the same line",
                "Cross-multiply to clear the denominators",
                f"Divide by {cd_v} to calculate the river width",
            ],
            step_highlight_ids=[["seg_ab", "seg_de", "seg_bc", "seg_dc"], ["seg_ab", "seg_dc"], ["seg_ab"]],
            faded_step_prompt_latex=f"${var} = \\square$",
            faded_step_canonical_answer=ab_plain,
            notebook_title=spec_title,
            diagram_spec=diagram,
        )

    # --- KP 4C: Pythagoras + Similarity Capstone ---
    sv = we_params["sub_variant"]
    a_l, b_l, c_l = we_params["a_l"], we_params["b_l"], we_params["c_l"]
    d_l, e_l, f_l = we_params["d_l"], we_params["e_l"], we_params["f_l"]
    tri1, tri2 = f"{a_l}{b_l}{c_l}", f"{d_l}{e_l}{f_l}"
    a1, b1, c1 = int(we_params["a1"]), int(we_params["b1"]), int(we_params["c1"])
    a2_d = Decimal(we_params["a2_str"])
    a2_tx = _fmt_sa_latex(a2_d, 1)
    k_tx = _fmt_sa_latex(Decimal(we_params["k_str"]), 1)
    tri1_miss = int(we_params["tri1_missing_side"])
    x_plain = _fmt_sa_plain(Decimal(we_params["x_val_str"]), 1)
    var = we_params["unknown_var"]
    if sv == "find_hypotenuse":
        seg_lbls = {
            "seg_ab": format_sa_length_label(a1, decimal_places=0),
            "seg_bc": format_sa_length_label(b1, decimal_places=0),
            "seg_de": format_sa_length_label(a2_d, decimal_places=1),
            "seg_df": f"{var} cm",
        }
        ex_prompt = (
            f"Right-angled triangles $\\triangle {tri1} \\mid\\mid\\mid \\triangle {tri2}$ have "
            f"${a_l}{b_l} = {a1}\\text{{ cm}}$, ${b_l}{c_l} = {b1}\\text{{ cm}}$, and ${d_l}{e_l} = {a2_tx}\\text{{ cm}}$. "
            f"Use Pythagoras and similarity to find ${var} = {d_l}{f_l}$."
        )
        we_steps = [
            f"${a_l}{c_l}^2 = {a1}^2 + {b1}^2 \\quad (\\text{{Pythagoras}})$",
            f"${a_l}{c_l} = {c1}$",
            f"$\\dfrac{{{var}}}{{{c1}}} = \\dfrac{{{a2_tx}}}{{{a1}}} \\quad (\\mid\\mid\\mid \\triangle\\text{{s}})$",
            f"${var} = {k_tx} \\times {c1}$",
        ]
        hl_ids = [["seg_ab", "seg_bc", "ang_right_b"], ["seg_ac"], ["seg_ab", "seg_de", "seg_ac", "seg_df"], ["seg_df"]]
    else:
        seg_lbls = {
            "seg_ab": format_sa_length_label(a1, decimal_places=0),
            "seg_ac": format_sa_length_label(c1, decimal_places=0),
            "seg_de": format_sa_length_label(a2_d, decimal_places=1),
            "seg_ef": f"{var} cm",
        }
        ex_prompt = (
            f"Right-angled triangles $\\triangle {tri1} \\mid\\mid\\mid \\triangle {tri2}$ have "
            f"${a_l}{b_l} = {a1}\\text{{ cm}}$, ${a_l}{c_l} = {c1}\\text{{ cm}}$, and ${d_l}{e_l} = {a2_tx}\\text{{ cm}}$. "
            f"Use Pythagoras and similarity to find ${var} = {e_l}{f_l}$."
        )
        we_steps = [
            f"${b_l}{c_l}^2 = {c1}^2 - {a1}^2 \\quad (\\text{{Pythagoras}})$",
            f"${b_l}{c_l} = {b1}$",
            f"$\\dfrac{{{var}}}{{{b1}}} = \\dfrac{{{a2_tx}}}{{{a1}}} \\quad (\\mid\\mid\\mid \\triangle\\text{{s}})$",
            f"${var} = {k_tx} \\times {b1}$",
        ]
        hl_ids = [["seg_ab", "seg_ac", "ang_right_b"], ["seg_bc"], ["seg_ab", "seg_de", "seg_bc", "seg_ef"], ["seg_ef"]]

    diagram = build_pythagoras_similar_pair_diagram(
        a_l=a_l, b_l=b_l, c_l=c_l, d_l=d_l, e_l=e_l, f_l=f_l, seed=seed, seg_labels=seg_lbls,
    )
    return build_geometry_worked_example(
        rule_summary_sa_latex=_RULE_SUMMARY,
        example_prompt_sa_latex=ex_prompt,
        solution_steps=we_steps,
        step_labels=[
            f"Apply Pythagoras to right-angled triangle {tri1}",
            f"Take the positive square root to obtain the missing side ({tri1_miss} cm)",
            "Set up the corresponding side ratio between the similar triangles",
            f"Multiply by scale factor {k_tx.replace('{,}', ',')} to find {var}",
        ],
        step_highlight_ids=hl_ids,
        faded_step_prompt_latex=f"${var} = \\square$",
        faded_step_canonical_answer=x_plain,
        notebook_title=spec_title,
        diagram_spec=diagram,
    )


def _example_answer_key(task_id: str, params: dict[str, Any]) -> str:
    """Return a canonical key representing the worked example's faded answer."""
    if task_id == "complex_similarity_setup_mcq":
        sv = params.get("sub_variant")
        if sv == "nested_full_side_ratio":
            return f"n:{params['a_l']}:{params['bc_str']}"
        if sv == "bowtie_vertex_order":
            return f"bv:{params['a_l']}:{params['ang_b']}"
        if sv == "flipped_vertex_order":
            return f"fv:{params['a_l']}:{params['ang_c']}"
        if sv == "bowtie_transversal_ratio":
            return f"br:{params['a_l']}:{params['bow_dc_str']}"
        return f"fr:{params['a_l']}:{params['fl_ac_str']}"
    if task_id == "nested_parallel_proof_sr":
        return str(int(params["ang_c"]))
    if task_id == "bowtie_parallel_proof_sr":
        return str(int(params["ang_b"]))
    if task_id in ("flipped_common_angle_proof_sr", "flipped_right_angle_proof_sr"):
        return str(int(params["ang_c"]))
    return str(params.get("x_val_str", params.get("x_val", "")))


@register_node_generator(NODE_ID)
class SimilarTrianglesPart2Generator(QuestionGenerator):
    """Atomic micro-generator for gr9_ssg_015: Proving and Applying Similar Triangles."""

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
        for retry in range(1, 40):
            cand_rng = make_rng(NODE_ID, cognitive_level, eff_seed, salt=733 + retry * 19)
            cand = _sample_task_params(
                task_id,
                cand_rng,
                seed=eff_seed + 19 + retry,
                sub_variant=sub_variant,
                occ=occ + 7 + retry,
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
            seed=eff_seed + 521,
            spec_title=spec["title"],
        )

        # Preserve exact rounding only on tasks/sub-variants that actually round
        task_eff = dict(task)
        if task_id == "bowtie_unknown_side_sr" and not params.get("is_rounded_2dp"):
            task_eff["rounding"] = None
        if task_id == "indirect_measurement_shadow_sr" and params.get("sub_variant") == "shadow_exact":
            task_eff["rounding"] = None

        return build_spec_bundle(
            node_id=NODE_ID,
            cognitive_level=cognitive_level,
            seed=seed,
            task=task_eff,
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
