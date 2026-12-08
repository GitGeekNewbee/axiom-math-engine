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
    select_tier_and_task,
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
) -> tuple[str, str | None]:
    """Deterministically cycle through interleaved distinct task/variant slots per tier."""
    lvl = max(1, min(4, int(cognitive_level)))
    base_slots = list(_TIER_SLOTS[lvl])
    if seed is None:
        return rng.choice(base_slots)
    n_slots = len(base_slots)
    pos = (seed - 1) % n_slots
    return base_slots[pos]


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
) -> dict[str, Any]:
    if task_id == "classify_signed_integer":
        if sub_variant == "pos":
            n = rng.randint(1, 25)
        elif sub_variant == "neg":
            n = rng.randint(-25, -1)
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
        num, den = rng.choice(valid)
        display_form = (
            sub_variant
            if sub_variant in ("fraction", "terminating_decimal")
            else rng.choice(["fraction", "terminating_decimal"])
        )
        return {
            "num": num,
            "den": den,
            "display_form": display_form,
            "expr_latex": frac_or_sa_decimal(num, den, display_form),
            "expected_sets": ["Q", "R"],
        }

    if task_id == "classify_basic_irrational_surd":
        valid_n = [n for n in range(2, 31) if not is_perfect_square(n)]
        n = rng.choice(valid_n)
        return {"n": n, "expected_sets": ["Q'", "R"]}

    if task_id == "classify_simplifiable_root_quotient":
        k = rng.randint(2, 5)
        s = rng.randint(2, 6)
        return {
            "k": k,
            "s": s,
            "num": k * s * s,
            "expected_sets": ["N", "N0", "Z", "Q", "R"],
        }

    if task_id == "classify_root_in_denominator":
        s = rng.randint(2, 7)
        return {"s": s, "sq": s * s, "expected_sets": ["Q", "R"]}

    if task_id == "classify_recurring_decimal_or_zero_numerator":
        whole = rng.randint(0, 12)
        valid_rep = [r for r in range(12, 90) if r % 11 != 0]
        rep = rng.choice(valid_rep)
        den = rng.randint(2, 19)
        variant = (
            sub_variant
            if sub_variant in ("recurring_decimal", "zero_over_den")
            else rng.choice(["recurring_decimal", "zero_over_den"])
        )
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
        base = rng.randint(2, 5)
        rad_even = rng.randint(2, 25)
        rad_odd = base**3
        root_type = (
            sub_variant
            if sub_variant in ("even_square_root", "odd_cube_root")
            else rng.choice(["even_square_root", "odd_cube_root"])
        )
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
        num = rng.randint(1, 24)
        return {"num": num, "expected_sets": ["Undefined"]}

    if task_id == "classify_terminating_pi_lookalike":
        decimal_str = rng.choice(["3,1415", "3,14", "3,142", "3,1416"])
        return {"decimal_str": decimal_str, "expected_sets": ["Q", "R"]}

    raise ValueError(f"Unsupported task_id '{task_id}' in {NODE_ID}")


def _build_branched_solution_steps(
    task_id: str,
    params: dict[str, Any],
    fallback_steps: list[str],
) -> list[str]:
    """Return ONLY the solution branch matching the generated value/variant."""
    if task_id == "classify_signed_integer":
        n = int(params["n"])
        if n > 0:
            return [
                f"${n}$ is a positive counting number (strictly greater than $0$).",
                f"Every positive counting number starts in $\\mathbb{{N}}$ and sits inside $\\mathbb{{N}}_0, \\mathbb{{Z}}, \\mathbb{{Q}},$ and $\\mathbb{{R}}$.",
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
            f"Inspect ${whole}{{,}}\\overline{{{rep}}}$: the bar means the digits ${rep}$ repeat forever in a fixed pattern.",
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
            rf"$\sqrt[3]{{-{rad_odd}}} = -{base}$",
            f"Since $-{base}$ is a negative integer, it belongs to $\\mathbb{{Z}}, \\mathbb{{Q}}, \\mathbb{{R}}$.",
        ]

    return fallback_steps


def _build_worked_example_payload(
    task_id: str,
    params: dict[str, Any],
    canonical_sets: list[str],
) -> tuple[list[str], list[str], str, str]:
    """Return spoiler-free modelled steps, descriptive labels, faded prompt, and canonical answer.

    For computational simplification items, the faded step is a numeric evaluation step
    (ending in '= \\square$'). For non-computational classification items, the faded step
    uses the non-equation colon prompt (':\\ \\square$') with spoiler-free English reasoning
    so LessonPlayer presents the number-set chip picker without leaking set symbols.
    """
    sets_label = _sets_to_label(canonical_sets)

    if task_id == "classify_simplifiable_root_quotient":
        num, k, s = params["num"], params["k"], params["s"]
        steps = [
            "Simplify the fraction inside the square root before classifying:",
            rf"$\sqrt{{\dfrac{{{num}}}{{{k}}}}} = \sqrt{{{s}^2}}$",
        ]
        labels = ["Simplify inside the root", "Rewrite radicand as a square"]
        return steps, labels, rf"$\sqrt{{{s}^2}} = \square$", str(s)

    if task_id == "classify_root_in_denominator":
        s, sq = params["s"], params["sq"]
        steps = [
            "Evaluate the square root in the denominator before classifying the fraction:",
            rf"$\sqrt{{{sq}}} = \sqrt{{{s}^2}}$",
        ]
        labels = ["Inspect denominator root", "Rewrite radicand as a square"]
        return steps, labels, rf"$\sqrt{{{sq}}} = \square$", str(s)

    if task_id == "classify_recurring_decimal_or_zero_numerator":
        if params["variant"] == "zero_over_den":
            den = params["den"]
            steps = [
                "Zero sits in the numerator while the denominator is non-zero, so this fraction has a real value.",
                rf"$\dfrac{{0}}{{{den}}} = 0 \div {den}$",
            ]
            labels = ["Check numerator versus denominator", "Rewrite fraction as division"]
            return steps, labels, rf"$\dfrac{{0}}{{{den}}} = \square$", "0"
        whole, rep = params["whole"], params["rep"]
        steps = [
            f"Inspect ${whole}{{,}}\\overline{{{rep}}}$: the bar shows that the digits ${rep}$ repeat forever in a fixed pattern.",
            "Every recurring decimal can be written as a fraction of integers with a non-zero denominator, so it is a rational real number.",
        ]
        labels = ["Identify recurring decimal bar", "Apply rational real rule"]
        return steps, labels, r"$\text{Classification sets}:\ \square$", sets_label

    if task_id == "classify_non_real_vs_odd_root_negative":
        if params["root_type"] == "odd_cube_root":
            base, rad_odd = params["base"], params["rad_odd"]
            steps = [
                "Check the root index: a cube root (odd root) of a negative number is a real negative integer.",
                rf"$\sqrt[3]{{-{rad_odd}}} = \sqrt[3]{{(-{base})^3}}$",
            ]
            labels = ["Check odd root index", "Rewrite radicand as a cube"]
            return steps, labels, rf"$\sqrt[3]{{-{rad_odd}}} = \square$", f"-{base}"
        rad_even = params["rad_even"]
        steps = [
            f"Check the root index on $\\sqrt{{-{rad_even}}}$: this is an even root (square root) of a negative number.",
            "No real number multiplied by itself can produce a negative value, so this expression has no real value.",
        ]
        labels = ["Check even root index", "Apply real-square rule"]
        return steps, labels, r"$\text{Classification}:\ \square$", sets_label

    if task_id == "classify_division_by_zero":
        num = params["num"]
        steps = [
            rf"Inspect the denominator of $\dfrac{{{num}}}{{0}}$.",
            "The denominator is $0$, and division by zero is not permitted in mathematics.",
        ]
        labels = ["Inspect denominator", "Apply division-by-zero rule"]
        return steps, labels, r"$\text{Classification}:\ \square$", sets_label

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
        return steps, labels, r"$\text{Classification sets}:\ \square$", sets_label

    if task_id == "classify_fraction_or_terminating_decimal":
        num, den, expr_latex = params["num"], params["den"], params["expr_latex"]
        steps = [
            rf"Write ${expr_latex}$ as a fraction of integers: $\dfrac{{{num}}}{{{den}}}$ with non-zero denominator.",
            "Because it is a fraction of integers that does not simplify to an integer, it is a rational real number.",
        ]
        labels = ["Express as fraction of integers", "Apply rational real rule"]
        return steps, labels, r"$\text{Classification sets}:\ \square$", sets_label

    if task_id == "classify_basic_irrational_surd":
        n = params["n"]
        steps = [
            f"Check whether ${n}$ is a perfect square: no integer squared equals ${n}$.",
            f"Because $\\sqrt{{{n}}}$ has a non-terminating, non-recurring decimal, it is an irrational real number.",
        ]
        labels = ["Test for perfect square", "Apply irrational real rule"]
        return steps, labels, r"$\text{Classification sets}:\ \square$", sets_label

    if task_id == "classify_terminating_pi_lookalike":
        decimal_str = params["decimal_str"]
        steps = [
            f"Check whether ${decimal_str}$ has trailing ellipsis dots ($\\dots$): it stops after a finite number of decimal places.",
            "Every terminating decimal can be written as a fraction of integers, so it is a rational real number.",
        ]
        labels = ["Check for terminating decimal", "Apply rational real rule"]
        return steps, labels, r"$\text{Classification sets}:\ \square$", sets_label

    raise ValueError(f"Unhandled worked example task_id '{task_id}' in {NODE_ID}")


def _sets_to_label(sets_list: list[str]) -> str:
    return "; ".join(sets_list)


def _build_distractor_sets(expected: list[str]) -> list[str]:
    candidates = [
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
    return [_sets_to_label(c) for c in candidates if _sets_to_label(c) != exp_label]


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
        task_id, sub_variant = _select_cycled_slot(cognitive_level, seed, rng)
        task = _find_task_by_id(spec, task_id)

        params = _sample_task_params(task_id, rng, sub_variant=sub_variant)
        prompt_sa, target_list, raw_steps_sa, ledger = render_spec_templates(task, params)
        steps_sa = _build_branched_solution_steps(task_id, params, raw_steps_sa)
        canonical_str = _sets_to_label(target_list)

        # Lock twin worked example to the EXACT same classification sub-type as the active prompt,
        # using different numbers whenever the parameter domain allows.
        twin_task = task
        twin_params = _sample_task_params(
            task_id,
            make_rng(NODE_ID, cognitive_level, seed, salt=503),
            sub_variant=sub_variant,
        )
        for retry in range(1, 20):
            if twin_params != params:
                break
            twin_params = _sample_task_params(
                task_id,
                make_rng(NODE_ID, cognitive_level, seed, salt=503 + retry),
                sub_variant=sub_variant,
            )
        twin_prompt, twin_target, _, _ = render_spec_templates(twin_task, twin_params)
        twin_we_steps, twin_we_labels, twin_faded_prompt, twin_faded_ans = (
            _build_worked_example_payload(task_id, twin_params, twin_target)
        )

        worked_example = build_worked_example_from_steps(
            rule_summary_sa_latex=_RULE_SUMMARY,
            example_prompt_sa_latex=twin_prompt,
            solution_steps=twin_we_steps,
            faded_step_prompt_latex=twin_faded_prompt,
            faded_step_canonical_answer=twin_faded_ans,
            notebook_title=spec["title"],
            step_labels=twin_we_labels,
        )

        mc_options, correct_opt = build_mc_options(
            correct_label=canonical_str,
            distractor_labels=_build_distractor_sets(target_list),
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
