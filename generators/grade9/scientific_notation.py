"""Standalone micro-generator for gr9_exp_001: Scientific Notation."""

from __future__ import annotations

import random
from typing import Any

from app.curriculum.loader import NodeRecord
from app.generators.base import (
    GeneratedProblemBundle,
    QuestionGenerator,
    SocraticStepServerOnly,
)
from app.generators.registry import register_node_generator
from app.generators.spec_engine import load_node_spec
from app.notation.ast_forms import RequiredASTForm
from generators.grade9._common import (
    build_mc_options,
    build_spec_bundle,
    build_worked_example_from_steps,
    make_rng,
    render_spec_templates,
)

NODE_ID = "gr9_exp_001"

_RULE_SUMMARY = (
    "**Scientific Notation ($a \\times 10^n$):** Write any positive number as $a \\times 10^n$ with $1 \\le a < 10$ "
    "(strictly one non-zero digit before the decimal comma) and an integer exponent $n$.\n"
    "Large numbers ($\\ge 10$) have a **positive** exponent; small decimals ($< 1$, starting with $0{,}\\dots$) "
    "always have a **negative** exponent.\n"
    "Count the number of places the decimal comma moves — not the number of zeros."
)

_TIER_SLOTS: dict[int, list[tuple[str, str | None]]] = {
    1: [
        ("std_to_sci_large", None),
        ("sci_to_std_large", None),
    ],
    2: [
        ("std_to_sci_small_decimal", None),
        ("sci_to_std_small_decimal", None),
    ],
    3: [
        ("std_to_sci_three_sig_figs_or_zero_exp", None),
        ("sci_fix_invalid_mantissa", "tens_mantissa"),
        ("std_to_sci_three_sig_figs_or_zero_exp", None),
        ("sci_fix_invalid_mantissa", "zero_point_mantissa"),
    ],
    4: [
        ("sci_fix_invalid_mantissa", "tens_mantissa"),
        ("std_to_sci_small_decimal", None),
        ("std_to_sci_three_sig_figs_or_zero_exp", None),
        ("sci_to_std_small_decimal", None),
        ("sci_fix_invalid_mantissa", "zero_point_mantissa"),
        ("std_to_sci_large", None),
    ],
}


def _format_sa_thousands_latex(value: int) -> str:
    """Format a whole number with LaTeX thousands spaces (``\\ ``)."""
    return f"{int(value):,}".replace(",", r"\ ")


def _select_cycled_slot(
    cognitive_level: int,
    seed: int | None,
    rng: random.Random,
) -> tuple[str, str | None]:
    lvl = max(1, min(4, int(cognitive_level)))
    slots = _TIER_SLOTS[lvl]
    if seed is None:
        return rng.choice(slots)
    return slots[(seed - 1) % len(slots)]


def _find_task_by_id(spec: dict[str, Any], task_id: str) -> dict[str, Any]:
    for tier in spec["difficulty_ladder"].values():
        for task in tier["tasks"]:
            if task["task_id"] == task_id:
                return task
    raise KeyError(f"Task '{task_id}' not found in {NODE_ID} spec.json")


_SHUFFLED_POOL_CACHE: dict[tuple[str, int], list[Any]] = {}


def _slot_occurrence_index(
    cognitive_level: int,
    seed: int | None,
    slot: tuple[str, str | None],
) -> int | None:
    if seed is None:
        return None
    lvl = max(1, min(4, int(cognitive_level)))
    slots = _TIER_SLOTS[lvl]
    s0 = seed - 1
    cycle, pos = divmod(s0, len(slots))
    matching = [i for i, s in enumerate(slots) if s == slot]
    if not matching or pos not in matching:
        return s0
    return cycle * len(matching) + matching.index(pos)


def _pick_seeded(
    pool: list[Any],
    pool_name: str,
    rng: random.Random,
    *,
    cognitive_level: int | None = None,
    seed: int | None = None,
    occ: int | None = None,
) -> Any:
    if (occ is None and seed is None) or cognitive_level is None:
        return rng.choice(pool)
    cache_key = (pool_name, cognitive_level)
    ordered = _SHUFFLED_POOL_CACHE.get(cache_key)
    if ordered is None:
        ordered = list(pool)
        random.Random(f"{NODE_ID}:pool:{pool_name}:kp{cognitive_level}").shuffle(ordered)
        _SHUFFLED_POOL_CACHE[cache_key] = ordered
    idx = occ if occ is not None else (seed - 1)
    return ordered[idx % len(ordered)]


def _sample_task_params(
    task_id: str,
    rng: random.Random,
    sub_variant: str | None = None,
    *,
    cognitive_level: int | None = None,
    seed: int | None = None,
    occ: int | None = None,
) -> dict[str, Any]:
    if task_id == "std_to_sci_large":
        pool = [
            (d1, d2, exp_n)
            for d1 in range(2, 10)
            for d2 in range(1, 10)
            for exp_n in range(4, 9)
            if (d1 * 10 + d2) not in (56, 45, 89)
        ]
        d1, d2, exp_n = _pick_seeded(
            pool, task_id, rng, cognitive_level=cognitive_level, seed=seed, occ=occ
        )
        std_val = (d1 * 10 + d2) * (10 ** (exp_n - 1))
        return {
            "d1": d1,
            "d2": d2,
            "exp_n": exp_n,
            "expected_abs_exp": exp_n,
            "mantissa_sa": f"{d1}{{,}}{d2}",
            "std_val": std_val,
            "std_latex": _format_sa_thousands_latex(std_val),
        }

    if task_id == "sci_to_std_large":
        pool = [
            (d1, d2, exp_n)
            for d1 in range(2, 10)
            for d2 in range(1, 10)
            for exp_n in range(3, 7)
            if (d1 * 10 + d2) not in (56, 89)
        ]
        d1, d2, exp_n = _pick_seeded(
            pool, task_id, rng, cognitive_level=cognitive_level, seed=seed, occ=occ
        )
        std_val = (d1 * 10 + d2) * (10 ** (exp_n - 1))
        return {
            "d1": d1,
            "d2": d2,
            "exp_n": exp_n,
            "mantissa_sa": f"{d1}{{,}}{d2}",
            "std_val": std_val,
            "std_latex": _format_sa_thousands_latex(std_val),
        }

    if task_id == "std_to_sci_small_decimal":
        pool = [
            (d1, d2, neg_n)
            for d1 in range(2, 10)
            for d2 in range(1, 10)
            for neg_n in range(3, 8)
            if (d1 * 10 + d2) not in (32, 45, 72)
        ]
        d1, d2, neg_n = _pick_seeded(
            pool, task_id, rng, cognitive_level=cognitive_level, seed=seed, occ=occ
        )
        zero_pad = "0" * (neg_n - 1)
        return {
            "d1": d1,
            "d2": d2,
            "neg_n": neg_n,
            "expected_abs_exp": neg_n,
            "mantissa_sa": f"{d1}{{,}}{d2}",
            "zero_pad": zero_pad,
            "std_sa": f"0,{zero_pad}{d1}{d2}",
            "std_latex": f"0{{,}}{zero_pad}{d1}{d2}",
        }

    if task_id == "sci_to_std_small_decimal":
        pool = [
            (d1, d2, neg_n)
            for d1 in range(2, 10)
            for d2 in range(1, 10)
            for neg_n in range(3, 7)
            if (d1 * 10 + d2) not in (45, 67)
        ]
        d1, d2, neg_n = _pick_seeded(
            pool, task_id, rng, cognitive_level=cognitive_level, seed=seed, occ=occ
        )
        zero_pad = "0" * (neg_n - 1)
        return {
            "d1": d1,
            "d2": d2,
            "neg_n": neg_n,
            "mantissa_sa": f"{d1}{{,}}{d2}",
            "zero_pad": zero_pad,
            "std_sa": f"0,{zero_pad}{d1}{d2}",
            "std_latex": f"0{{,}}{zero_pad}{d1}{d2}",
        }

    if task_id == "std_to_sci_three_sig_figs_or_zero_exp":
        pool = [
            (d1, d2, d3, exp_n)
            for d1 in range(1, 10)
            for d2 in range(0, 10)
            for d3 in range(1, 10)
            for exp_n in range(5, 11)
            if (d1 * 100 + d2 * 10 + d3) not in (123, 501)
        ]
        d1, d2, d3, exp_n = _pick_seeded(
            pool, task_id, rng, cognitive_level=cognitive_level, seed=seed, occ=occ
        )
        std_val = (d1 * 100 + d2 * 10 + d3) * (10 ** (exp_n - 2))
        return {
            "d1": d1,
            "d2": d2,
            "d3": d3,
            "exp_n": exp_n,
            "expected_abs_exp": exp_n,
            "mantissa_sa": f"{d1}{{,}}{d2}{d3}",
            "std_val": std_val,
            "std_latex": _format_sa_thousands_latex(std_val),
        }

    if task_id == "sci_fix_invalid_mantissa":
        bad_form = (
            sub_variant
            if sub_variant in ("tens_mantissa", "zero_point_mantissa")
            else rng.choice(["tens_mantissa", "zero_point_mantissa"])
        )
        pool = [
            (d1, d2, exp_n)
            for d1 in range(2, 10)
            for d2 in range(1, 10)
            for exp_n in range(3, 8)
            if (d1 * 10 + d2) != 56
        ]
        d1, d2, exp_n = _pick_seeded(
            pool,
            f"{task_id}:{bad_form}",
            rng,
            cognitive_level=cognitive_level,
            seed=seed,
            occ=occ,
        )
        given_latex = (
            rf"{d1}{d2} \times 10^{{{exp_n - 1}}}"
            if bad_form == "tens_mantissa"
            else rf"0{{,}}{d1}{d2} \times 10^{{{exp_n + 1}}}"
        )
        return {
            "d1": d1,
            "d2": d2,
            "exp_n": exp_n,
            "expected_abs_exp": exp_n,
            "bad_form": bad_form,
            "sub_variant": bad_form,
            "given_latex": given_latex,
            "mantissa_sa": f"{d1}{{,}}{d2}",
        }

    raise ValueError(f"Unsupported task_id '{task_id}' in {NODE_ID}")


def _build_branched_solution_steps(
    task_id: str,
    params: dict[str, Any],
    fallback_steps: list[str],
) -> list[str]:
    """Return value/variant-branched solution steps with strictly one '=' per line."""
    if task_id == "sci_fix_invalid_mantissa":
        d1, d2, exp_n = params["d1"], params["d2"], params["exp_n"]
        mantissa_sa = params["mantissa_sa"]
        given_latex = params["given_latex"]
        if params["bad_form"] == "tens_mantissa":
            old_exp = exp_n - 1
            return [
                f"Divide the mantissa ${d1}{d2}$ by $10$ so that $1 \\le a < 10$: ${mantissa_sa}$.",
                f"To keep the value unchanged, add $1$ to the exponent: ${old_exp} + 1 = {exp_n}$.",
                rf"${given_latex} = {mantissa_sa} \times 10^{{{exp_n}}}$",
            ]
        old_exp = exp_n + 1
        return [
            f"Multiply the mantissa $0{{,}}{d1}{d2}$ by $10$ so that $1 \\le a < 10$: ${mantissa_sa}$.",
            f"To keep the value unchanged, subtract $1$ from the exponent: ${old_exp} - 1 = {exp_n}$.",
            rf"${given_latex} = {mantissa_sa} \times 10^{{{exp_n}}}$",
        ]
    return fallback_steps


def _canonical_and_display(task_id: str, params: dict[str, Any]) -> tuple[str, str, RequiredASTForm, bool]:
    """Return (canonical_ascii, display_latex, required_ast_form, expect_integer)."""
    if task_id == "std_to_sci_large":
        d1, d2, exp_n = params["d1"], params["d2"], params["exp_n"]
        return (
            f"{d1},{d2} * 10^{exp_n}",
            rf"{params['mantissa_sa']} \times 10^{{{exp_n}}}",
            RequiredASTForm.SCIENTIFIC_NOTATION,
            False,
        )
    if task_id == "sci_to_std_large":
        return (
            str(params["std_val"]),
            params["std_latex"],
            RequiredASTForm.STANDARD_DECIMAL_OR_INT,
            True,
        )
    if task_id == "std_to_sci_small_decimal":
        d1, d2, neg_n = params["d1"], params["d2"], params["neg_n"]
        return (
            f"{d1},{d2} * 10^(-{neg_n})",
            rf"{params['mantissa_sa']} \times 10^{{-{neg_n}}}",
            RequiredASTForm.SCIENTIFIC_NOTATION,
            False,
        )
    if task_id == "sci_to_std_small_decimal":
        return (
            params["std_sa"],
            params["std_latex"],
            RequiredASTForm.STANDARD_DECIMAL_OR_INT,
            False,
        )
    if task_id == "std_to_sci_three_sig_figs_or_zero_exp":
        d1, d2, d3, exp_n = params["d1"], params["d2"], params["d3"], params["exp_n"]
        return (
            f"{d1},{d2}{d3} * 10^{exp_n}",
            rf"{params['mantissa_sa']} \times 10^{{{exp_n}}}",
            RequiredASTForm.SCIENTIFIC_NOTATION,
            False,
        )
    if task_id == "sci_fix_invalid_mantissa":
        d1, d2, exp_n = params["d1"], params["d2"], params["exp_n"]
        return (
            f"{d1},{d2} * 10^{exp_n}",
            rf"{params['mantissa_sa']} \times 10^{{{exp_n}}}",
            RequiredASTForm.SCIENTIFIC_NOTATION,
            False,
        )
    raise ValueError(f"Unhandled task_id '{task_id}'")


def _faded_prompt_for_task(task_id: str, twin_params: dict[str, Any]) -> str:
    if task_id in ("std_to_sci_large", "std_to_sci_small_decimal", "std_to_sci_three_sig_figs_or_zero_exp"):
        return rf"${twin_params['std_latex']} = \square$"
    if task_id == "sci_to_std_large":
        return rf"${twin_params['mantissa_sa']} \times 10^{{{twin_params['exp_n']}}} = \square$"
    if task_id == "sci_to_std_small_decimal":
        return rf"${twin_params['mantissa_sa']} \times 10^{{-{twin_params['neg_n']}}} = \square$"
    if task_id == "sci_fix_invalid_mantissa":
        return rf"${twin_params['given_latex']} = \square$"
    return r"$\text{Answer} = \square$"


def _step_labels_for_task(task_id: str, params: dict[str, Any]) -> list[str]:
    if task_id == "std_to_sci_large":
        return ["Place comma for mantissa", "Count decimal comma jumps", "Write in scientific notation"]
    if task_id == "sci_to_std_large":
        return ["Shift decimal comma right", "Write in standard form"]
    if task_id == "std_to_sci_small_decimal":
        return ["Place comma after first non-zero digit", "Assign negative exponent", "Write in scientific notation"]
    if task_id == "sci_to_std_small_decimal":
        return ["Shift decimal comma left", "Write in standard form"]
    if task_id == "std_to_sci_three_sig_figs_or_zero_exp":
        return ["Place comma for mantissa", "Count total comma jumps", "Write in scientific notation"]
    if task_id == "sci_fix_invalid_mantissa":
        if params.get("bad_form") == "tens_mantissa":
            return ["Divide mantissa by 10", "Add 1 to exponent", "Write in scientific notation"]
        return ["Multiply mantissa by 10", "Subtract 1 from exponent", "Write in scientific notation"]
    raise ValueError(f"Unhandled task_id '{task_id}' in {NODE_ID}")


@register_node_generator(NODE_ID)
class ScientificNotationGenerator(QuestionGenerator):
    """Atomic micro-generator for gr9_exp_001 matching blueprints/gr9_exp_001/spec.json."""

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
        occ = _slot_occurrence_index(cognitive_level, seed, (task_id, sub_variant))

        params = _sample_task_params(
            task_id,
            rng,
            sub_variant=sub_variant,
            cognitive_level=cognitive_level,
            seed=seed,
            occ=occ,
        )
        prompt_sa, _, raw_steps_sa, ledger = render_spec_templates(task, params)
        steps_sa = _build_branched_solution_steps(task_id, params, raw_steps_sa)
        canonical_ascii, display_latex, required_form, expect_integer = _canonical_and_display(
            task_id, params
        )

        # Concept-aligned anti-spoiler worked example: same task_id and sub_variant, distinct numbers & answer
        twin_slot = (task_id, sub_variant)
        twin_params = params
        twin_prompt = prompt_sa
        twin_steps = steps_sa
        twin_canonical_ascii = canonical_ascii
        for retry in range(1, 50):
            cand_params = _sample_task_params(
                task_id,
                make_rng(NODE_ID, cognitive_level, seed, salt=809 + retry),
                sub_variant=sub_variant,
                cognitive_level=cognitive_level,
                seed=(seed + retry) if seed is not None else None,
                occ=(occ + retry) if occ is not None else None,
            )
            cand_prompt, _, cand_raw_steps, _ = render_spec_templates(task, cand_params)
            cand_canonical, _, _, _ = _canonical_and_display(task_id, cand_params)
            if (
                cand_params != params
                and cand_prompt != prompt_sa
                and cand_canonical != canonical_ascii
            ):
                twin_params = cand_params
                twin_prompt = cand_prompt
                twin_steps = _build_branched_solution_steps(task_id, cand_params, cand_raw_steps)
                twin_canonical_ascii = cand_canonical
                break
        twin_faded = _faded_prompt_for_task(twin_slot[0], twin_params)

        misconceptions: dict[str, str] = {}

        if task_id == "std_to_sci_large":
            d1, d2, exp_n = params["d1"], params["d2"], params["exp_n"]
            m_sa = params["mantissa_sa"]
            d_off_down = rf"{m_sa} \times 10^{{{exp_n - 1}}}"
            d_bad_mant = rf"{d1}{d2} \times 10^{{{exp_n - 1}}}"
            d_neg_exp = rf"{m_sa} \times 10^{{-{exp_n}}}"
            mc_options, correct_opt = build_mc_options(
                display_latex, [d_off_down, d_bad_mant, d_neg_exp], rng, wrap_math=True
            )
            misconceptions[f"{d1},{d2} * 10^{exp_n - 1}"] = (
                "Off by one place! Remember to count the total number of places the decimal comma jumps, "
                "not just the number of zeros you see."
            )
            misconceptions[f"{d1},{d2} * 10^(-{exp_n})"] = (
                "Check the exponent sign! Large numbers (greater than or equal to $10$) always have a positive exponent."
            )
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex="Place the decimal comma after the very first non-zero digit. What is the mantissa $a$ (with $1 \\le a < 10$)?",
                    expected_sub_answer_exprs=[f"{d1},{d2}"],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=f"Count how many places the decimal comma moved from the end of ${params['std_latex']}$ to ${m_sa}$, then write $a \\times 10^n$.",
                    expected_sub_answer_exprs=[canonical_ascii],
                ),
            ]

        elif task_id == "sci_to_std_large":
            d1, d2, exp_n, std_val = params["d1"], params["d2"], params["exp_n"], params["std_val"]
            w_too_big = std_val * 10
            w_too_small = std_val // 10
            w_wrong_zeros = (d1 * 10 + d2) * (10 ** exp_n)
            cands = [_format_sa_thousands_latex(w_too_big), _format_sa_thousands_latex(w_too_small)]
            if w_wrong_zeros not in (std_val, w_too_big, w_too_small):
                cands.append(_format_sa_thousands_latex(w_wrong_zeros))
            else:
                cands.append(_format_sa_thousands_latex(std_val + 1000))
            mc_options, correct_opt = build_mc_options(
                display_latex, cands, rng, wrap_math=True
            )
            misconceptions[str(w_too_big)] = (
                f"Too many zeros! Moving the comma past ${d2}$ already uses $1$ of the ${exp_n}$ jumps, leaving only ${exp_n - 1}$ zeros to add."
            )
            misconceptions[str(w_too_small)] = (
                f"One place too short! Move the decimal comma a full ${exp_n}$ places to the right from ${params['mantissa_sa']}$."
            )
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"Moving the decimal comma past ${d2}$ uses $1$ place. How many zeros must be added after ${d1}{d2}$?",
                    expected_sub_answer_exprs=[str(exp_n - 1)],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=f"Write ${d1}{d2}$ followed by ${exp_n - 1}$ zeros to get the standard number.",
                    expected_sub_answer_exprs=[canonical_ascii],
                ),
            ]

        elif task_id == "std_to_sci_small_decimal":
            d1, d2, neg_n = params["d1"], params["d2"], params["neg_n"]
            m_sa = params["mantissa_sa"]
            d_pos_sign = rf"{m_sa} \times 10^{{{neg_n}}}"
            d_off_one = rf"{m_sa} \times 10^{{-{neg_n - 1}}}"
            d_bad_mant = rf"{d1}{d2} \times 10^{{-{neg_n + 1}}}"
            mc_options, correct_opt = build_mc_options(
                display_latex, [d_pos_sign, d_off_one, d_bad_mant], rng, wrap_math=True
            )
            misconceptions[f"{d1},{d2} * 10^{neg_n}"] = (
                "Check the exponent sign! Numbers smaller than 1 (starting with 0,...) always have a NEGATIVE exponent in scientific notation."
            )
            misconceptions[f"{d1},{d2} * 10^(-{neg_n - 1})"] = (
                "Off by one place! Remember to count the total number of places the decimal comma jumps, "
                "not just the number of zeros you see."
            )
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex="Move the decimal comma right until it sits after the first non-zero digit. What is the mantissa $a$?",
                    expected_sub_answer_exprs=[f"{d1},{d2}"],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=f"Because ${params['std_latex']} < 1$, the exponent is negative. Count all ${neg_n}$ jumps and write $a \\times 10^{{-n}}$.",
                    expected_sub_answer_exprs=[canonical_ascii],
                ),
            ]

        elif task_id == "sci_to_std_small_decimal":
            d1, d2, neg_n = params["d1"], params["d2"], params["neg_n"]
            w_extra_zero_latex = f"0{{,}}{'0' * neg_n}{d1}{d2}"
            w_few_zero_latex = f"0{{,}}{'0' * max(0, neg_n - 2)}{d1}{d2}"
            w_large_latex = _format_sa_thousands_latex((d1 * 10 + d2) * (10 ** (neg_n - 1)))
            mc_options, correct_opt = build_mc_options(
                display_latex, [w_extra_zero_latex, w_few_zero_latex, w_large_latex], rng, wrap_math=True
            )
            misconceptions[f"0,{'0' * neg_n}{d1}{d2}"] = (
                f"One zero too many! Moving the comma left past ${d1}$ uses $1$ of the ${neg_n}$ places, so there are only ${neg_n - 1}$ zeros between the comma and ${d1}$."
            )
            misconceptions[str((d1 * 10 + d2) * (10 ** (neg_n - 1)))] = (
                f"A negative exponent ($-{neg_n}$) moves the decimal comma to the LEFT, producing a small decimal less than $1$."
            )
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"Moving the comma left past ${d1}$ uses $1$ place. How many zeros sit right after the decimal comma before ${d1}$?",
                    expected_sub_answer_exprs=[str(neg_n - 1)],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=f"Write $0{{,}}$ followed by ${neg_n - 1}$ zeros and then ${d1}{d2}$.",
                    expected_sub_answer_exprs=[canonical_ascii],
                ),
            ]

        elif task_id == "std_to_sci_three_sig_figs_or_zero_exp":
            d1, d2, d3, exp_n = params["d1"], params["d2"], params["d3"], params["exp_n"]
            m_sa = params["mantissa_sa"]
            d_off_down = rf"{m_sa} \times 10^{{{exp_n - 1}}}"
            d_off_two = rf"{m_sa} \times 10^{{{exp_n - 2}}}"
            d_bad_mant = rf"{d1}{d2}{{,}}{d3} \times 10^{{{exp_n - 1}}}"
            mc_options, correct_opt = build_mc_options(
                display_latex, [d_off_down, d_off_two, d_bad_mant], rng, wrap_math=True
            )
            misconceptions[f"{d1},{d2}{d3} * 10^{exp_n - 1}"] = (
                "Off by one place! Remember to count the total number of places the decimal comma jumps, "
                "not just the number of zeros you see."
            )
            misconceptions[f"{d1},{d2}{d3} * 10^{exp_n - 2}"] = (
                f"You counted only the trailing zeros! Moving the comma past both ${d3}$ and ${d2}$ adds $2$ more jumps, giving exponent ${exp_n}$."
            )
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex="Place the decimal comma immediately after the first digit so that $1 \\le a < 10$. What is the mantissa $a$?",
                    expected_sub_answer_exprs=[f"{d1},{d2}{d3}"],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=f"Count all places from the end of ${params['std_latex']}$ back to ${m_sa}$, then write $a \\times 10^n$.",
                    expected_sub_answer_exprs=[canonical_ascii],
                ),
            ]

        elif task_id == "sci_fix_invalid_mantissa":
            d1, d2, exp_n = params["d1"], params["d2"], params["exp_n"]
            m_sa = params["mantissa_sa"]
            if params["bad_form"] == "tens_mantissa":
                w_wrong_dir = rf"{m_sa} \times 10^{{{exp_n - 2}}}"
                w_unchanged_exp = rf"{m_sa} \times 10^{{{exp_n - 1}}}"
                w_still_bad = rf"{d1}{d2} \times 10^{{{exp_n}}}"
                wrong_dir_key = f"{d1},{d2} * 10^{exp_n - 2}"
                unchanged_key = f"{d1},{d2} * 10^{exp_n - 1}"
            else:
                w_wrong_dir = rf"{m_sa} \times 10^{{{exp_n + 2}}}"
                w_unchanged_exp = rf"{m_sa} \times 10^{{{exp_n + 1}}}"
                w_still_bad = rf"0{{,}}{d1}{d2} \times 10^{{{exp_n}}}"
                wrong_dir_key = f"{d1},{d2} * 10^{exp_n + 2}"
                unchanged_key = f"{d1},{d2} * 10^{exp_n + 1}"
            mc_options, correct_opt = build_mc_options(
                display_latex, [w_wrong_dir, w_unchanged_exp, w_still_bad], rng, wrap_math=True
            )
            misconceptions[wrong_dir_key] = (
                "You adjusted the exponent in the wrong direction! If the mantissa gets $10$ times smaller, "
                "increase the exponent by $1$; if the mantissa gets $10$ times bigger, decrease the exponent by $1$."
            )
            misconceptions[unchanged_key] = (
                "When you shift the decimal comma in the mantissa, you must also update the power of $10$ by $1$ so the overall value stays equal."
            )
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex="First adjust the mantissa so it has strictly one non-zero digit before the comma ($1 \\le a < 10$). What is $a$?",
                    expected_sub_answer_exprs=[f"{d1},{d2}"],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=(
                        "Now balance the power of $10$ (add $1$ to the exponent if you divided the mantissa by $10$, "
                        "or subtract $1$ if you multiplied it by $10$) and write $a \\times 10^n$."
                    ),
                    expected_sub_answer_exprs=[canonical_ascii],
                ),
            ]
        else:
            raise ValueError(f"Unhandled task_id '{task_id}'")

        # Ensure zero collision with canonical answer or Socratic sub-step answers
        misconceptions.pop(canonical_ascii, None)
        for step in socratic_steps:
            for sub in step.expected_sub_answer_exprs:
                if sub != canonical_ascii and sub in misconceptions:
                    del misconceptions[sub]

        worked_example = build_worked_example_from_steps(
            rule_summary_sa_latex=_RULE_SUMMARY,
            example_prompt_sa_latex=twin_prompt,
            solution_steps=twin_steps,
            faded_step_prompt_latex=twin_faded,
            faded_step_canonical_answer=twin_canonical_ascii,
            notebook_title=spec["title"],
            step_labels=_step_labels_for_task(twin_slot[0], twin_params),
        )

        return build_spec_bundle(
            node_id=NODE_ID,
            cognitive_level=cognitive_level,
            seed=seed,
            task=task,
            params=params,
            prompt_sa_latex=prompt_sa,
            canonical_expr_strings=[canonical_ascii],
            solution_steps_sa_latex=steps_sa,
            variable_ledger=ledger,
            mc_options=mc_options,
            correct_option_id=correct_opt,
            worked_example=worked_example,
            misconception_diagnostics=misconceptions,
            socratic_steps=socratic_steps,
            required_ast_form=required_form,
            expect_integer=expect_integer,
        )
