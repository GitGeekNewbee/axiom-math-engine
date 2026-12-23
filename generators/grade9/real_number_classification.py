"""Standalone micro-generator for gr9_num_001: Classifying Real, Irrational, Non-Real and Undefined Numbers."""

from __future__ import annotations

import math
import random
from typing import Any

from app.curriculum.loader import NodeRecord
from app.generators.base import (
    GeneratedProblemBundle,
    QuestionGenerator,
    SocraticStepServerOnly,
)
from app.generators.registry import register_node_generator
from app.generators.spec_engine import (
    frac_or_sa_decimal,
    is_perfect_square,
    load_node_spec,
)

from generators.grade9._common import (
    build_mc_options,
    build_spec_bundle,
    build_worked_example_from_steps,
    make_rng,
    render_spec_templates,
)

NODE_ID = "gr9_num_001"

_RULE_SUMMARY = (
    "**The Real Number System:** Simplify every expression first, then check for traps.\n"
    "Zero in the denominator ($\\dfrac{a}{0}$) is Undefined; an even root of a negative ($\\sqrt{-a}$) is Non-Real.\n"
    "Odd roots of negatives (like $\\sqrt[3]{-8} = -2$) are real integers ($\\mathbb{Z}, \\mathbb{Q}, \\mathbb{R}$).\n"
    "Terminating and recurring decimals are Rational ($\\mathbb{Q}, \\mathbb{R}$); non-perfect-square surds are Irrational ($\\mathbb{Q}', \\mathbb{R}$)."
)


_TIER_SLOTS: dict[int, list[tuple[str, str | None]]] = {
    1: [
        ("classify_signed_integer", "pos"),
        ("classify_fraction_or_terminating_decimal", "fraction"),
        ("classify_basic_irrational_surd", None),
        ("classify_signed_integer", "neg"),
        ("classify_fraction_or_terminating_decimal", "terminating_decimal"),
        ("classify_signed_integer", "zero"),
    ],
    2: [
        ("classify_simplifiable_root_quotient", None),
        ("classify_root_in_denominator", None),
        ("classify_recurring_decimal_or_zero_numerator", "zero_over_den"),
        ("classify_recurring_decimal_or_zero_numerator", "recurring_decimal"),
    ],
    3: [
        ("classify_non_real_vs_odd_root_negative", "even_square_root"),
        ("classify_division_by_zero", None),
        ("classify_terminating_pi_lookalike", None),
        ("classify_non_real_vs_odd_root_negative", "odd_cube_root"),
    ],
    4: [
        ("classify_non_real_vs_odd_root_negative", "odd_cube_root"),
        ("classify_simplifiable_root_quotient", None),
        ("classify_division_by_zero", None),
        ("classify_recurring_decimal_or_zero_numerator", "recurring_decimal"),
        ("classify_terminating_pi_lookalike", None),
        ("classify_recurring_decimal_or_zero_numerator", "zero_over_den"),
        ("classify_non_real_vs_odd_root_negative", "even_square_root"),
        ("classify_root_in_denominator", None),
    ],
}


def _select_cycled_slot(
    cognitive_level: int,
    seed: int | None,
    rng: random.Random,
) -> tuple[str, str | None, int | None]:
    """Deterministically cycle through interleaved distinct task/variant slots per tier."""
    lvl = max(1, min(4, int(cognitive_level)))
    base_slots = list(_TIER_SLOTS[lvl])
    if seed is None:
        slot = rng.choice(base_slots)
        return slot[0], slot[1], None
    n_slots = len(base_slots)
    pos = (seed - 1) % n_slots
    slot = base_slots[pos]
    occ = (seed - 1) // n_slots * base_slots.count(slot) + base_slots[:pos].count(slot)
    return slot[0], slot[1], occ


def _pick_from_pool(pool: list[Any], rng: random.Random, occ: int | None, salt: str) -> Any:
    """Pick from ``pool`` without repeating within a block when ``occ`` is provided."""
    if occ is None:
        return rng.choice(pool)
    n = len(pool)
    block = occ // n
    idx = occ % n
    shuffled = list(pool)
    random.Random(f"{NODE_ID}:{salt}:block:{block}").shuffle(shuffled)
    return shuffled[idx]


_PI_LOOKALIKE_DECIMALS = [
    "3{,}1415",
    "3{,}14",
    "3{,}142",
    "3{,}1416",
    "3{,}14159",
    "2{,}718",
    "2{,}7183",
    "1{,}414",
    "1{,}4142",
    "1{,}732",
]


def _find_task_by_id(spec: dict[str, Any], task_id: str) -> dict[str, Any]:
    for tier in spec["difficulty_ladder"].values():
        for task in tier["tasks"]:
            if task["task_id"] == task_id:
                return task
    raise KeyError(f"Task '{task_id}' not found in {NODE_ID} spec.json")


def _sample_task_params(
    task_id: str,
    rng: random.Random,
    sub_variant: str | None = None,
    occ: int | None = None,
) -> dict[str, Any]:
    if task_id == "classify_signed_integer":
        if sub_variant == "pos":
            n = _pick_from_pool(list(range(1, 26)), rng, occ, "signed_pos")
        elif sub_variant == "neg":
            n = _pick_from_pool(list(range(-25, 0)), rng, occ, "signed_neg")
        elif sub_variant == "zero":
            n = 0
        else:
            n = rng.randint(-25, 25)
        expected_sets = (
            ["N", "N0", "Z", "Q", "R"]
            if n > 0
            else (["N0", "Z", "Q", "R"] if n == 0 else ["Z", "Q", "R"])
        )
        return {"n": n, "expected_sets": expected_sets}

    if task_id == "classify_fraction_or_terminating_decimal":
        dens = [2, 4, 5, 8, 10, 20, 25]
        valid = [
            (num, den)
            for num in range(1, 20)
            for den in dens
            if math.gcd(num, den) == 1 and num % den != 0
        ]
        display_form = (
            sub_variant
            if sub_variant in ("fraction", "terminating_decimal")
            else rng.choice(["fraction", "terminating_decimal"])
        )
        num, den = _pick_from_pool(valid, rng, occ, f"frac_{display_form}")
        expr_latex = frac_or_sa_decimal(num, den, display_form)
        if display_form == "terminating_decimal":
            expr_latex = expr_latex.replace(",", "{,}")
        return {
            "num": num,
            "den": den,
            "display_form": display_form,
            "expr_latex": expr_latex,
            "expected_sets": ["Q", "R"],
        }

    if task_id == "classify_basic_irrational_surd":
        valid_n = [n for n in range(2, 36) if not is_perfect_square(n) and n != 27]
        n = _pick_from_pool(valid_n, rng, occ, "irr_surd")
        return {"n": n, "expected_sets": ["Q'", "R"]}

    if task_id == "classify_simplifiable_root_quotient":
        valid_ks = [
            (k, s)
            for k in range(2, 6)
            for s in range(2, 8)
            if not (k == 3 and s == 2)
        ]
        k, s = _pick_from_pool(valid_ks, rng, occ, "root_quot")
        sq = s * s
        return {
            "k": k,
            "s": s,
            "sq": sq,
            "num": k * sq,
            "expected_sets": ["N", "N0", "Z", "Q", "R"],
        }

    if task_id == "classify_root_in_denominator":
        valid_s = list(range(3, 13))
        s = _pick_from_pool(valid_s, rng, occ, "root_den")
        return {"s": s, "sq": s * s, "expected_sets": ["Q", "R"]}

    if task_id == "classify_recurring_decimal_or_zero_numerator":
        variant = (
            sub_variant
            if sub_variant in ("recurring_decimal", "zero_over_den")
            else rng.choice(["recurring_decimal", "zero_over_den"])
        )
        valid_rep = [r for r in range(12, 90) if r % 11 != 0]
        valid_den = [d for d in range(2, 20) if d != 8]
        if variant == "zero_over_den":
            den = _pick_from_pool(valid_den, rng, occ, "zero_den")
            whole = rng.randint(0, 12)
            rep = rng.choice(valid_rep)
        else:
            den = rng.choice(valid_den)
            whole = rng.randint(0, 12)
            rep = rng.choice(valid_rep)
            while whole == 12 and rep == 23:
                rep = rng.choice(valid_rep)
        expr_latex = (
            f"{whole}{{,}}\\overline{{{rep}}}" if variant == "recurring_decimal" else rf"\dfrac{{0}}{{{den}}}"
        )
        expected_sets = ["Q", "R"] if variant == "recurring_decimal" else ["N0", "Z", "Q", "R"]
        return {
            "whole": whole,
            "rep": rep,
            "den": den,
            "variant": variant,
            "expr_latex": expr_latex,
            "expected_sets": expected_sets,
        }

    if task_id == "classify_non_real_vs_odd_root_negative":
        root_type = (
            sub_variant
            if sub_variant in ("even_square_root", "odd_cube_root")
            else rng.choice(["even_square_root", "odd_cube_root"])
        )
        valid_bases = [3, 4, 5, 6]
        valid_evens = [r for r in range(2, 31) if r != 9]
        if root_type == "odd_cube_root":
            base = _pick_from_pool(valid_bases, rng, occ, "odd_cube")
            rad_even = rng.choice(valid_evens)
        else:
            base = rng.choice(valid_bases)
            rad_even = _pick_from_pool(valid_evens, rng, occ, "even_sqrt")
        rad_odd = base**3
        expr_latex = (
            rf"\sqrt{{-{rad_even}}}" if root_type == "even_square_root" else rf"\sqrt[3]{{-{rad_odd}}}"
        )
        expected_sets = ["Non-Real"] if root_type == "even_square_root" else ["Z", "Q", "R"]
        return {
            "base": base,
            "rad_even": rad_even,
            "rad_odd": rad_odd,
            "root_type": root_type,
            "expr_latex": expr_latex,
            "expected_sets": expected_sets,
        }

    if task_id == "classify_division_by_zero":
        valid_num = [n for n in range(1, 25) if n != 6]
        num = _pick_from_pool(valid_num, rng, occ, "div_zero")
        return {"num": num, "expected_sets": ["Undefined"]}

    if task_id == "classify_terminating_pi_lookalike":
        decimal_str = _pick_from_pool(_PI_LOOKALIKE_DECIMALS, rng, occ, "pi_lookalike")
        return {"decimal_str": decimal_str, "expected_sets": ["Q", "R"]}

    raise ValueError(f"Unsupported task_id '{task_id}' in {NODE_ID}")


def _sa_latex_int(value: int) -> str:
    """Format integers >= 10 000 with SA thin-space thousands separators for LaTeX."""
    if abs(value) >= 10000:
        return f"{value:,}".replace(",", r"\,")
    return str(value)


def _terminating_decimal_to_pow10_fraction(dec_str: str) -> tuple[int, int, int]:
    """Convert an SA terminating decimal string (e.g. '3,1415') into (numerator, pow10, decimal_places)."""
    clean = dec_str.replace("{,}", ",")
    int_part, frac_part = clean.split(",", 1)
    dp = len(frac_part)
    pow10 = 10**dp
    dec_num = int(int_part + frac_part)
    return dec_num, pow10, dp


def _build_branched_solution_steps(
    task_id: str,
    params: dict[str, Any],
    fallback_steps: list[str],
) -> list[str]:
    """Return ONLY the solution branch matching the generated value/variant with all intermediate steps."""
    if task_id == "classify_signed_integer":
        n = int(params["n"])
        if n > 0:
            return [
                f"${n}$ is a positive counting number (strictly greater than $0$).",
                "Every positive counting number starts in $\\mathbb{N}$ and sits inside $\\mathbb{N}_0, \\mathbb{Z}, \\mathbb{Q},$ and $\\mathbb{R}$.",
                f"Therefore, ${n}$ belongs to $\\mathbb{{N}}, \\mathbb{{N}}_0, \\mathbb{{Z}}, \\mathbb{{Q}}, \\mathbb{{R}}$.",
            ]
        if n == 0:
            return [
                "Natural Numbers ($\\mathbb{N}$) start at $1$, so $0$ is not in $\\mathbb{N}$.",
                "Zero starts in Whole Numbers ($\\mathbb{N}_0$) and is also an Integer ($\\mathbb{Z}$), Rational ($\\mathbb{Q}$), and Real ($\\mathbb{R}$).",
                "Therefore, $0$ belongs to $\\mathbb{N}_0, \\mathbb{Z}, \\mathbb{Q}, \\mathbb{R}$.",
            ]
        return [
            f"${n}$ is a negative integer, so it is not in $\\mathbb{{N}}$ or $\\mathbb{{N}}_0$.",
            f"It starts in Integers ($\\mathbb{{Z}}$) and can be written as $\\dfrac{{{n}}}{{1}}$, so it is also Rational ($\\mathbb{{Q}}$) and Real ($\\mathbb{{R}}$).",
            f"Therefore, ${n}$ belongs to $\\mathbb{{Z}}, \\mathbb{{Q}}, \\mathbb{{R}}$.",
        ]

    if task_id == "classify_fraction_or_terminating_decimal":
        num, den, expr_latex = params["num"], params["den"], params["expr_latex"]
        if params["display_form"] == "terminating_decimal":
            expr_tex = expr_latex.replace("{,}", ",").replace(",", "{,}")
            dec_num, pow10, _ = _terminating_decimal_to_pow10_fraction(expr_latex)
            if pow10 != den:
                divisor = pow10 // den
                return [
                    f"Write the terminating decimal ${expr_tex}$ over a power of $10$:",
                    rf"${expr_tex} = \dfrac{{{dec_num}}}{{{pow10}}}$",
                    f"Simplify the fraction by dividing numerator and denominator by ${divisor}$:",
                    rf"$\dfrac{{{dec_num}}}{{{pow10}}} = \dfrac{{{num}}}{{{den}}}$",
                    f"Since $\\dfrac{{{num}}}{{{den}}}$ is a fraction of integers (${den} \\neq 0$) and is not a whole number, it does not belong to $\\mathbb{{N}}, \\mathbb{{N}}_0,$ or $\\mathbb{{Z}}$.",
                    "Therefore, it belongs to $\\mathbb{Q}$ and $\\mathbb{R}$.",
                ]
            return [
                f"Write the terminating decimal ${expr_tex}$ as a fraction of integers:",
                rf"${expr_tex} = \dfrac{{{num}}}{{{den}}}$",
                f"Since $\\dfrac{{{num}}}{{{den}}}$ is not a whole number, it does not belong to $\\mathbb{{N}}, \\mathbb{{N}}_0,$ or $\\mathbb{{Z}}$.",
                "Therefore, it belongs to $\\mathbb{Q}$ and $\\mathbb{R}$.",
            ]
        return [
            f"Inspect $\\dfrac{{{num}}}{{{den}}}$: both ${num}$ and ${den}$ are integers with ${den} \\neq 0$, and ${den}$ does not divide ${num}$ evenly.",
            "Since it is a simplified fraction of integers and not a whole number, it does not belong to $\\mathbb{N}, \\mathbb{N}_0,$ or $\\mathbb{Z}$.",
            f"Therefore, $\\dfrac{{{num}}}{{{den}}}$ belongs to $\\mathbb{{Q}}$ and $\\mathbb{{R}}$.",
        ]

    if task_id == "classify_basic_irrational_surd":
        n = int(params["n"])
        lo = math.isqrt(n)
        hi = lo + 1
        return [
            f"Check whether ${n}$ is a perfect square: ${lo}^2 = {lo * lo}$ and ${hi}^2 = {hi * hi}$, so ${n}$ lies strictly between consecutive perfect squares.",
            f"Since ${n}$ is not a perfect square, $\\sqrt{{{n}}}$ has a non-terminating, non-recurring decimal.",
            f"Therefore, $\\sqrt{{{n}}}$ belongs to $\\mathbb{{Q}}'$ and $\\mathbb{{R}}$.",
        ]

    if task_id == "classify_simplifiable_root_quotient":
        num, k, s, sq = params["num"], params["k"], params["s"], params["sq"]
        return [
            "Divide inside the square root first:",
            rf"$\dfrac{{{num}}}{{{k}}} = {sq}$",
            "Substitute the simplified value back under the square root:",
            rf"$\sqrt{{\dfrac{{{num}}}{{{k}}}}} = \sqrt{{{sq}}}$",
            f"Evaluate the exact square root (${s} \\times {s} = {sq}$):",
            rf"$\sqrt{{{sq}}} = {s}$",
            f"Since ${s}$ is a positive counting number, it belongs to $\\mathbb{{N}}, \\mathbb{{N}}_0, \\mathbb{{Z}}, \\mathbb{{Q}}, \\mathbb{{R}}$.",
        ]

    if task_id == "classify_root_in_denominator":
        s, sq = params["s"], params["sq"]
        return [
            f"Evaluate the square root in the denominator first (${s} \\times {s} = {sq}$):",
            rf"$\sqrt{{{sq}}} = {s}$",
            "Substitute the simplified denominator back into the fraction:",
            rf"$\dfrac{{1}}{{\sqrt{{{sq}}}}} = \dfrac{{1}}{{{s}}}$",
            f"Since $\\dfrac{{1}}{{{s}}}$ is a fraction of integers (${s} \\neq 0$) and is not a whole number, it belongs to $\\mathbb{{Q}}$ and $\\mathbb{{R}}$.",
        ]

    if task_id == "classify_recurring_decimal_or_zero_numerator":
        if params["variant"] == "zero_over_den":
            den = params["den"]
            return [
                "Zero divided by any non-zero integer equals $0$:",
                rf"$\dfrac{{0}}{{{den}}} = 0$",
                "Zero starts in Whole Numbers ($\\mathbb{N}_0$), not Natural Numbers ($\\mathbb{N}$), and is not Undefined.",
                "Therefore, it belongs to $\\mathbb{N}_0, \\mathbb{Z}, \\mathbb{Q}, \\mathbb{R}$.",
            ]
        whole, rep = params["whole"], params["rep"]
        return [
            f"Inspect ${whole}{{,}}\\overline{{{rep}}}$: the bar means the digits ${rep}$ repeat forever (${whole}{{,}}{rep}{rep}{rep}\\dots$).",
            "Every recurring decimal can be written as a fraction $\\dfrac{a}{b}$ of integers ($b \\neq 0$), and it is not an integer.",
            "Therefore, it belongs to $\\mathbb{Q}$ and $\\mathbb{R}$.",
        ]

    if task_id == "classify_non_real_vs_odd_root_negative":
        if params["root_type"] == "even_square_root":
            rad_even = params["rad_even"]
            return [
                f"Check the root index on $\\sqrt{{-{rad_even}}}$: this is an even root (square root) of a negative number.",
                "No real number multiplied by itself can give a negative value because $(-)\\times(-) = +$ and $(+)\\times(+) = +$.",
                f"Therefore, $\\sqrt{{-{rad_even}}}$ is Non-Real.",
            ]
        base, rad_odd = params["base"], params["rad_odd"]
        return [
            f"Check the root index on $\\sqrt[3]{{-{rad_odd}}}$: this is an odd root (cube root) of a negative number, so it is Real.",
            f"Find the negative integer whose cube is $-{rad_odd}$: $(-{base}) \\times (-{base}) \\times (-{base}) = -{rad_odd}$.",
            rf"$\sqrt[3]{{-{rad_odd}}} = -{base}$",
            f"Since $-{base}$ is a negative integer (not in $\\mathbb{{N}}$ or $\\mathbb{{N}}_0$), it belongs to $\\mathbb{{Z}}, \\mathbb{{Q}}, \\mathbb{{R}}$.",
        ]

    if task_id == "classify_terminating_pi_lookalike":
        decimal_str = params["decimal_str"]
        dec_tex = decimal_str.replace("{,}", ",").replace(",", "{,}")
        dec_num, pow10, dp = _terminating_decimal_to_pow10_fraction(decimal_str)
        return [
            f"Check whether ${dec_tex}$ has trailing ellipsis dots ($\\dots$): it stops after ${dp}$ decimal places, so it is a terminating decimal (not $\\pi$).",
            f"Write ${dec_tex}$ as a fraction of integers:",
            rf"${dec_tex} = \dfrac{{{_sa_latex_int(dec_num)}}}{{{_sa_latex_int(pow10)}}}$",
            "Since it can be written as a fraction $\\dfrac{a}{b}$ with $a, b \\in \\mathbb{Z}$ and $b \\neq 0$, and it is not a whole number, it belongs to $\\mathbb{Q}$ and $\\mathbb{R}$.",
        ]

    return fallback_steps


_NON_REAL_OR_UNDEFINED_FADED_CHOICES: list[str] = ["Real", "Non-Real", "Undefined"]
_STANDARD_SET_FADED_CHOICES: list[str] = [
    "N; N0; Z; Q; R",
    "Z; Q; R",
    "Q; R",
    "Q'; R",
]


def _build_set_faded_choices(sets_label: str) -> list[str]:
    """Return 4 plausible CAPS number-set options always containing ``sets_label``."""
    choices = list(_STANDARD_SET_FADED_CHOICES)
    if sets_label not in choices:
        choices[-1] = sets_label
    return choices


def _build_worked_example_payload(
    task_id: str,
    params: dict[str, Any],
    canonical_sets: list[str],
) -> tuple[list[str], list[str], str, str, list[str] | None]:
    """Return spoiler-free modelled steps, descriptive labels, faded prompt, and canonical answer.

    For computational simplification items, the faded step is a numeric evaluation step
    (ending in '= \\square$') and modelled steps explicitly show intermediate simplifications
    plus the resulting number sets. For non-computational classification items, the faded step
    uses the non-equation colon prompt (':\\ \\square$') with spoiler-free English reasoning
    so LessonPlayer presents the number-set chip picker without leaking set symbols.
    """
    sets_label = _sets_to_label(canonical_sets)

    if task_id == "classify_simplifiable_root_quotient":
        num, k, s, sq = params["num"], params["k"], params["s"], params["sq"]
        steps = [
            rf"Simplify the fraction inside the square root first: $\dfrac{{{num}}}{{{k}}} = {sq}$.",
            "Because the simplified radicand is a perfect square, the positive counting-number result belongs to $\\mathbb{N}, \\mathbb{N}_0, \\mathbb{Z}, \\mathbb{Q}, \\mathbb{R}$.",
            rf"$\sqrt{{\dfrac{{{num}}}{{{k}}}}} = \sqrt{{{sq}}}$",
        ]
        labels = [
            "Simplify fraction inside root",
            "State resulting number sets",
            "Substitute simplified radicand",
        ]
        return steps, labels, rf"$\sqrt{{{sq}}} = \square$", str(s), None

    if task_id == "classify_root_in_denominator":
        s, sq = params["s"], params["sq"]
        steps = [
            rf"Inspect the denominator of $\dfrac{{1}}{{\sqrt{{{sq}}}}}$: ${sq}$ is a perfect square, so the expression simplifies to a unit fraction of integers.",
            "Because a unit fraction between $0$ and $1$ is not a whole number, it belongs to $\\mathbb{Q}$ and $\\mathbb{R}$.",
            rf"$\text{{Denominator}} = \sqrt{{{sq}}}$",
        ]
        labels = [
            "Inspect denominator radicand",
            "State resulting number sets",
            "Isolate denominator root",
        ]
        return steps, labels, rf"$\sqrt{{{sq}}} = \square$", str(s), None

    if task_id == "classify_recurring_decimal_or_zero_numerator":
        if params["variant"] == "zero_over_den":
            den = params["den"]
            steps = [
                "Zero sits in the numerator while the denominator is non-zero, so this fraction has a real value and is not Undefined.",
                "Its simplified value starts in Whole Numbers ($\\mathbb{N}_0$, not $\\mathbb{N}$) and belongs to $\\mathbb{N}_0, \\mathbb{Z}, \\mathbb{Q}, \\mathbb{R}$.",
                rf"$\dfrac{{0}}{{{den}}} = 0 \div {den}$",
            ]
            labels = [
                "Check numerator versus denominator",
                "State resulting number sets",
                "Rewrite fraction as division",
            ]
            return steps, labels, rf"$\dfrac{{0}}{{{den}}} = \square$", "0", None
        whole, rep = params["whole"], params["rep"]
        steps = [
            f"Expand the repeating bar on ${whole}{{,}}\\overline{{{rep}}}$: the digits ${rep}$ repeat forever (${whole}{{,}}{rep}{rep}{rep}\\dots$).",
            "Every recurring decimal can be written as a fraction of integers with a non-zero denominator and is not an integer, so it is a rational real number.",
        ]
        labels = ["Identify recurring decimal bar", "Apply rational real rule"]
        return (
            steps,
            labels,
            r"$\text{Classification sets}:\ \square$",
            sets_label,
            _build_set_faded_choices(sets_label),
        )

    if task_id == "classify_non_real_vs_odd_root_negative":
        if params["root_type"] == "odd_cube_root":
            base, rad_odd = params["base"], params["rad_odd"]
            steps = [
                f"Check the root index on $\\sqrt[3]{{-{rad_odd}}}$: a cube root (odd root) of a negative number is a real negative integer.",
                "Because a negative integer is not in $\\mathbb{N}$ or $\\mathbb{N}_0$, the simplified value belongs to $\\mathbb{Z}, \\mathbb{Q}, \\mathbb{R}$.",
                f"Find the negative integer whose cube equals $-{rad_odd}$ (since $(-) \\times (-) \\times (-) = -$).",
            ]
            labels = [
                "Check odd root index",
                "State resulting number sets",
                "Set up cube-root evaluation",
            ]
            return steps, labels, rf"$\sqrt[3]{{-{rad_odd}}} = \square$", f"-{base}", None
        rad_even = params["rad_even"]
        steps = [
            f"Check the root index on $\\sqrt{{-{rad_even}}}$: this is an even root (square root) of a negative number.",
            "Because $(-) \\times (-) = +$ and $(+) \\times (+) = +$, no real number multiplied by itself can produce a negative value, so this expression has no real value.",
        ]
        labels = ["Check even root index", "Apply real-square rule"]
        return (
            steps,
            labels,
            r"$\text{Classification}:\ \square$",
            sets_label,
            list(_NON_REAL_OR_UNDEFINED_FADED_CHOICES),
        )

    if task_id == "classify_division_by_zero":
        num = params["num"]
        steps = [
            rf"Inspect the denominator of $\dfrac{{{num}}}{{0}}$.",
            "The denominator is $0$, and division by zero is not permitted in mathematics.",
        ]
        labels = ["Inspect denominator", "Apply division-by-zero rule"]
        return (
            steps,
            labels,
            r"$\text{Classification}:\ \square$",
            sets_label,
            list(_NON_REAL_OR_UNDEFINED_FADED_CHOICES),
        )

    if task_id == "classify_signed_integer":
        n = int(params["n"])
        if n > 0:
            steps = [
                f"Check the sign of ${n}$: it is strictly greater than $0$ with no fractional part.",
                f"Because ${n}$ is a positive counting number, it is a whole number, an integer, a rational number, and a real number.",
            ]
            labels = ["Check sign and fractional part", "Identify nested number families"]
        elif n == 0:
            steps = [
                "Counting numbers start at $1$, so $0$ is excluded from counting numbers.",
                "Zero is a whole number, an integer, a rational number (as a fraction over $1$), and a real number.",
            ]
            labels = ["Check counting-number boundary", "Identify nested number families"]
        else:
            steps = [
                f"Check the sign of ${n}$: it is negative, so it is excluded from counting and whole numbers.",
                f"Because ${n}$ is a negative integer that can be written as a fraction over $1$, it is an integer, a rational number, and a real number.",
            ]
            labels = ["Exclude counting and whole numbers", "Identify nested number families"]
        return (
            steps,
            labels,
            r"$\text{Classification sets}:\ \square$",
            sets_label,
            _build_set_faded_choices(sets_label),
        )

    if task_id == "classify_fraction_or_terminating_decimal":
        num, den, expr_latex = params["num"], params["den"], params["expr_latex"]
        if params["display_form"] == "terminating_decimal":
            expr_tex = expr_latex.replace("{,}", ",").replace(",", "{,}")
            dec_num, pow10, _ = _terminating_decimal_to_pow10_fraction(expr_latex)
            if pow10 != den:
                steps = [
                    rf"Write the terminating decimal over a power of $10$: ${expr_tex} = \dfrac{{{dec_num}}}{{{pow10}}}$.",
                    rf"Simplify to lowest terms: $\dfrac{{{dec_num}}}{{{pow10}}} = \dfrac{{{num}}}{{{den}}}$.",
                    "Because it is a fraction of integers with a non-zero denominator and is not an integer, it is a rational real number.",
                ]
                labels = [
                    "Convert decimal to power-of-10 fraction",
                    "Simplify fraction to lowest terms",
                    "Apply rational real rule",
                ]
            else:
                steps = [
                    rf"Write the terminating decimal as a fraction of integers: ${expr_tex} = \dfrac{{{num}}}{{{den}}}$.",
                    "Because it is a fraction of integers with a non-zero denominator and is not an integer, it is a rational real number.",
                ]
                labels = ["Express decimal as fraction", "Apply rational real rule"]
        else:
            steps = [
                rf"Inspect $\dfrac{{{num}}}{{{den}}}$: both ${num}$ and ${den}$ are integers with ${den} \neq 0$, and ${den}$ does not divide ${num}$ evenly.",
                "Because it is a fraction of integers that does not simplify to an integer, it is a rational real number.",
            ]
            labels = ["Inspect fraction of integers", "Apply rational real rule"]
        return (
            steps,
            labels,
            r"$\text{Classification sets}:\ \square$",
            sets_label,
            _build_set_faded_choices(sets_label),
        )

    if task_id == "classify_basic_irrational_surd":
        n = int(params["n"])
        lo = math.isqrt(n)
        hi = lo + 1
        steps = [
            f"Check whether ${n}$ is a perfect square: ${lo}^2 = {lo * lo}$ and ${hi}^2 = {hi * hi}$, so no integer squared equals ${n}$.",
            f"Because $\\sqrt{{{n}}}$ has a non-terminating, non-recurring decimal, it is an irrational real number.",
        ]
        labels = ["Test against consecutive squares", "Apply irrational real rule"]
        return (
            steps,
            labels,
            r"$\text{Classification sets}:\ \square$",
            sets_label,
            _build_set_faded_choices(sets_label),
        )

    if task_id == "classify_terminating_pi_lookalike":
        decimal_str = params["decimal_str"]
        dec_tex = decimal_str.replace("{,}", ",").replace(",", "{,}")
        dec_num, pow10, dp = _terminating_decimal_to_pow10_fraction(decimal_str)
        steps = [
            f"Check whether ${dec_tex}$ has trailing ellipsis dots ($\\dots$): it stops after ${dp}$ decimal places.",
            rf"Write it as a fraction of integers: ${dec_tex} = \dfrac{{{_sa_latex_int(dec_num)}}}{{{_sa_latex_int(pow10)}}}$.",
            "Every terminating decimal can be written as a fraction of integers and is not an integer, so it is a rational real number.",
        ]
        labels = [
            "Check for terminating decimal",
            "Express decimal as fraction",
            "Apply rational real rule",
        ]
        return (
            steps,
            labels,
            r"$\text{Classification sets}:\ \square$",
            sets_label,
            _build_set_faded_choices(sets_label),
        )

    raise ValueError(f"Unhandled worked example task_id '{task_id}' in {NODE_ID}")


def _sets_to_label(sets_list: list[str]) -> str:
    return "; ".join(sets_list)


def _build_distractor_sets(
    task_id: str,
    params: dict[str, Any],
    expected: list[str],
) -> list[str]:
    prioritized: list[list[str]] = []
    if task_id == "classify_non_real_vs_odd_root_negative":
        if params["root_type"] == "even_square_root":
            prioritized = [["Q'", "R"], ["Undefined"], ["Z", "Q", "R"]]
        else:
            prioritized = [["Non-Real"], ["Q'", "R"], ["Undefined"]]
    elif task_id in {"classify_terminating_pi_lookalike", "classify_fraction_or_terminating_decimal"}:
        prioritized = [["Q'", "R"], ["Z", "Q", "R"], ["N0", "Z", "Q", "R"]]
    elif task_id == "classify_division_by_zero":
        prioritized = [["Non-Real"], ["N0", "Z", "Q", "R"], ["Q", "R"]]
    elif task_id == "classify_recurring_decimal_or_zero_numerator":
        if params["variant"] == "zero_over_den":
            prioritized = [["Undefined"], ["N", "N0", "Z", "Q", "R"], ["Non-Real"]]
        else:
            prioritized = [["Q'", "R"], ["Z", "Q", "R"], ["N0", "Z", "Q", "R"]]
    elif task_id == "classify_basic_irrational_surd":
        prioritized = [["Q", "R"], ["Non-Real"], ["Z", "Q", "R"]]
    elif task_id == "classify_simplifiable_root_quotient":
        prioritized = [["Q'", "R"], ["Q", "R"], ["N0", "Z", "Q", "R"]]
    elif task_id == "classify_root_in_denominator":
        prioritized = [["Q'", "R"], ["N", "N0", "Z", "Q", "R"], ["Z", "Q", "R"]]
    elif task_id == "classify_signed_integer":
        n = int(params["n"])
        if n == 0:
            prioritized = [["N", "N0", "Z", "Q", "R"], ["Z", "Q", "R"], ["Undefined"]]
        elif n < 0:
            prioritized = [["N0", "Z", "Q", "R"], ["Non-Real"], ["Q", "R"]]
        else:
            prioritized = [["N0", "Z", "Q", "R"], ["Z", "Q", "R"], ["Q'", "R"]]

    fallback = [
        ["N", "N0", "Z", "Q", "R"],
        ["N0", "Z", "Q", "R"],
        ["Z", "Q", "R"],
        ["Q", "R"],
        ["Q'", "R"],
        ["Non-Real"],
        ["Undefined"],
        ["Q", "Q'", "R"],
    ]
    exp_label = _sets_to_label(expected)
    seen = {exp_label}
    out: list[str] = []
    for c in prioritized + fallback:
        lbl = _sets_to_label(c)
        if lbl not in seen:
            seen.add(lbl)
            out.append(lbl)
    return out


def _build_misconceptions(task_id: str, params: dict[str, Any], canonical_str: str) -> dict[str, str]:
    traps: dict[str, str] = {}
    if task_id == "classify_signed_integer":
        n = params["n"]
        if n == 0:
            traps["N; N0; Z; Q; R"] = (
                "Remember that Natural Numbers ($\\mathbb{N}$) start at $1$: $\\{1; 2; 3; \\dots\\}$. "
                "Zero starts in Whole Numbers ($\\mathbb{N}_0$) and also belongs to $\\mathbb{Z}, \\mathbb{Q}, \\mathbb{R}$, not $\\mathbb{N}$."
            )
            traps["Undefined"] = "Zero is a real whole number, not Undefined."
        elif n < 0:
            traps["N0; Z; Q; R"] = (
                "Negative numbers are not Whole Numbers ($\\mathbb{N}_0$). Start at Integers ($\\mathbb{Z}$) and include $\\mathbb{Q}$ and $\\mathbb{R}$."
            )
            traps["Non-Real"] = "A negative integer sits on the real number line, so it belongs to $\\mathbb{Z}, \\mathbb{Q}, \\mathbb{R}$, not Non-Real."
        else:
            traps["N0; Z; Q; R"] = (
                "Every positive counting number also belongs to Natural Numbers ($\\mathbb{N}$), as well as $\\mathbb{N}_0, \\mathbb{Z}, \\mathbb{Q}, \\mathbb{R}$."
            )
            traps["Q'; R"] = "A positive whole number can be written as a fraction over $1$, so it is Rational ($\\mathbb{Q}$), never Irrational ($\\mathbb{Q}'$)."
    elif task_id in {"classify_fraction_or_terminating_decimal", "classify_terminating_pi_lookalike"}:
        traps["Q'; R"] = (
            "Look closely at the decimal: it stops and has no trailing dots ($\\dots$). "
            "Every terminating decimal can be written as a fraction of integers, so it is Rational ($\\mathbb{Q}$), not irrational!"
        )
        traps["Z; Q; R"] = "Because this value is not a whole number, it does not belong to Integers ($\\mathbb{Z}$)."
    elif task_id == "classify_basic_irrational_surd":
        traps["Q; R"] = (
            "Because the number inside the square root is not a perfect square, its decimal never ends or repeats — it belongs to $\\mathbb{Q}'$ and $\\mathbb{R}$."
        )
        traps["Non-Real"] = "A square root of a positive number is always a Real number, not Non-Real."
    elif task_id == "classify_simplifiable_root_quotient":
        traps["Q'; R"] = (
            "Always simplify inside the square root first! Once simplified, the square root becomes an exact positive counting number in $\\mathbb{N}, \\mathbb{N}_0, \\mathbb{Z}, \\mathbb{Q}, \\mathbb{R}$."
        )
        traps["Q; R"] = "Simplify the quotient under the root completely — it simplifies to a positive whole number, so include $\\mathbb{N}, \\mathbb{N}_0, \\mathbb{Z}$ too."
    elif task_id == "classify_root_in_denominator":
        traps["Q'; R"] = (
            "Simplify the square root in the denominator first! Since the denominator is a perfect square, the fraction simplifies to a rational fraction in $\\mathbb{Q}$ and $\\mathbb{R}$."
        )
        traps["N; N0; Z; Q; R"] = "A unit fraction between $0$ and $1$ is not a whole number, so it only belongs to $\\mathbb{Q}$ and $\\mathbb{R}$."
    elif task_id == "classify_recurring_decimal_or_zero_numerator":
        if params["variant"] == "zero_over_den":
            traps["Undefined"] = (
                "Check where the zero is! Zero divided by a non-zero number equals $0$, which belongs to $\\mathbb{N}_0, \\mathbb{Z}, \\mathbb{Q}, \\mathbb{R}$. "
                "Division is only Undefined when $0$ is in the denominator."
            )
            traps["N; N0; Z; Q; R"] = (
                "Remember that Natural Numbers ($\\mathbb{N}$) start at $1$. Zero starts in Whole Numbers ($\\mathbb{N}_0$), not $\\mathbb{N}$."
            )
        else:
            traps["Q'; R"] = (
                "A recurring decimal repeats in a fixed pattern forever, so it can be written as a fraction $\\dfrac{a}{b}$ and belongs to $\\mathbb{Q}$ and $\\mathbb{R}$."
            )
            traps["Z; Q; R"] = "A recurring decimal has a fractional part, so it is not an Integer ($\\mathbb{Z}$)."
    elif task_id == "classify_non_real_vs_odd_root_negative":
        if params["root_type"] == "odd_cube_root":
            traps["Non-Real"] = (
                "Check the root index! Only even roots (such as square roots) of negative numbers are Non-Real. "
                "A cube root of a negative number is negative and Real ($\\mathbb{Z}, \\mathbb{Q}, \\mathbb{R}$)."
            )
            traps["Q'; R"] = "This radicand is a perfect cube, so its cube root is a negative integer in $\\mathbb{Z}, \\mathbb{Q}, \\mathbb{R}$."
        else:
            traps["Z; Q; R"] = "No real number squared can produce a negative number, so a square root of a negative is Non-Real."
            traps["Undefined"] = "Undefined is for division by zero; an even root of a negative number is classified as Non-Real."
    elif task_id == "classify_division_by_zero":
        traps["Non-Real"] = "Division by zero is Undefined (Non-Real is for even roots of negative numbers)."
        traps["N0; Z; Q; R"] = "You cannot divide by $0$ — putting $0$ in the denominator makes the expression Undefined, not $0$."

    # Ensure zero collision with canonical answer and at least 2 entries
    traps.pop(canonical_str, None)
    if len(traps) < 2:
        for fallback_key, fallback_msg in (
            ("Undefined", "Division by zero is the only case that is Undefined."),
            ("Non-Real", "Only an even root of a negative number is Non-Real."),
            ("Q'; R", "Check whether the simplified value is rational or irrational."),
        ):
            if fallback_key != canonical_str and fallback_key not in traps:
                traps[fallback_key] = fallback_msg
            if len(traps) >= 2:
                break
    return traps


@register_node_generator(NODE_ID)
class RealNumberClassificationGenerator(QuestionGenerator):
    """Atomic micro-generator for gr9_num_001 matching blueprints/gr9_num_001/spec.json."""

    def generate(
        self,
        node: NodeRecord,
        cognitive_level: int = 2,
        seed: int | None = None,
        is_placement_mc: bool = False,
    ) -> GeneratedProblemBundle:
        spec = load_node_spec(NODE_ID)
        rng = make_rng(NODE_ID, cognitive_level, seed)
        task_id, sub_variant, occ = _select_cycled_slot(cognitive_level, seed, rng)
        task = _find_task_by_id(spec, task_id)

        params = _sample_task_params(task_id, rng, sub_variant=sub_variant, occ=occ)
        prompt_sa, target_list, raw_steps_sa, ledger = render_spec_templates(task, params)
        steps_sa = _build_branched_solution_steps(task_id, params, raw_steps_sa)
        canonical_str = _sets_to_label(target_list)

        # Lock twin worked example to the same classification sub-type as the active prompt
        # while guaranteeing a distinct example prompt (switching away from singleton n=0).
        twin_task = task
        twin_sub_variant = (
            ("pos" if (seed or 0) % 2 == 0 else "neg")
            if task_id == "classify_signed_integer" and sub_variant == "zero"
            else sub_variant
        )
        twin_params = _sample_task_params(
            task_id,
            make_rng(NODE_ID, cognitive_level, seed, salt=503),
            sub_variant=twin_sub_variant,
        )
        twin_prompt, twin_target, _, _ = render_spec_templates(twin_task, twin_params)
        for retry in range(1, 40):
            if twin_prompt != prompt_sa:
                break
            twin_params = _sample_task_params(
                task_id,
                make_rng(NODE_ID, cognitive_level, seed, salt=503 + retry),
                sub_variant=twin_sub_variant,
            )
            twin_prompt, twin_target, _, _ = render_spec_templates(twin_task, twin_params)
        (
            twin_we_steps,
            twin_we_labels,
            twin_faded_prompt,
            twin_faded_ans,
            twin_faded_choices,
        ) = _build_worked_example_payload(task_id, twin_params, twin_target)

        worked_example = build_worked_example_from_steps(
            rule_summary_sa_latex=_RULE_SUMMARY,
            example_prompt_sa_latex=twin_prompt,
            solution_steps=twin_we_steps,
            faded_step_prompt_latex=twin_faded_prompt,
            faded_step_canonical_answer=twin_faded_ans,
            faded_step_choices=twin_faded_choices,
            notebook_title=spec["title"],
            step_labels=twin_we_labels,
        )

        mc_options, correct_opt = build_mc_options(
            correct_label=canonical_str,
            distractor_labels=_build_distractor_sets(task_id, params, target_list),
            rng=rng,
            wrap_math=False,
        )

        misconceptions = _build_misconceptions(task_id, params, canonical_str)
        socratic_steps = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex=(
                    "First simplify the expression completely and check if $0$ is in the denominator "
                    "or a negative sign sits inside an even root."
                ),
                expected_sub_answer_exprs=[target_list[0]],
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex=(
                    "Start from the innermost set that fits the simplified value, then include every larger "
                    "set that contains it (up to $\\mathbb{R}$ for any real number)."
                ),
                expected_sub_answer_exprs=[canonical_str],
            ),
        ]

        return build_spec_bundle(
            node_id=NODE_ID,
            cognitive_level=cognitive_level,
            seed=seed,
            task=task,
            params=params,
            prompt_sa_latex=prompt_sa,
            canonical_expr_strings=target_list,
            solution_steps_sa_latex=steps_sa,
            variable_ledger=ledger,
            mc_options=mc_options,
            correct_option_id=correct_opt,
            worked_example=worked_example,
            misconception_diagnostics=misconceptions,
            socratic_steps=socratic_steps,
        )
