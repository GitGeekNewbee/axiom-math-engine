"""Standalone micro-generator for gr9_fin_004: Compound Interest and Growth Comparison."""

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
from app.generators.spec_engine import format_sa_decimal, load_node_spec, round_half_up_2
from generators.grade9._common import (
    build_mc_options,
    build_spec_bundle,
    build_worked_example_from_steps,
    dec,
    make_rng,
    render_spec_templates,
    select_tier_and_task,
)

NODE_ID = "gr9_fin_004"

_RULE_SUMMARY = (
    "**Compound Interest & Growth Comparison:**\n"
    "Compounded annually: $A = P(1 + i)^n$, and compound interest earned is $CI = A - P$.\n"
    "Compounded **half-yearly**: divide the annual rate $i$ by $2$ AND multiply the number of years $n$ by $2$.\n"
    "Compound interest earns interest on previous interest, so $n$ is always an exponent (not multiplied as in Simple Interest)."
)

_DECISION_COMBOS_SI_HIGHER = [
    (p, r_si, n_si, r_ci, n_ci)
    for p in (40000, 50000, 60000)
    for r_si in (9, 10, 11)
    for n_si in (5, 6)
    for r_ci in (5, 6)
    for n_ci in (4,)
    if not (p == 60000 and {4, 5, 8}.issubset({r_si, n_si, r_ci, n_ci}))
    and round_half_up_2(dec(p) * (dec(1) + (dec(r_si) / dec(100)) * dec(n_si)))
    - round_half_up_2(dec(p) * ((dec(1) + (dec(r_ci) / dec(100)) / dec(2)) ** (n_ci * 2)))
    > 500
]

_DECISION_COMBOS_CI_HIGHER = [
    (p, r_si, n_si, r_ci, n_ci)
    for p in (40000, 50000, 60000)
    for r_si in (6, 7)
    for n_si in (4, 5)
    for r_ci in (8, 9, 10)
    for n_ci in (5, 6)
    if not (p == 60000 and {4, 5, 8}.issubset({r_si, n_si, r_ci, n_ci}))
    and round_half_up_2(dec(p) * ((dec(1) + (dec(r_ci) / dec(100)) / dec(2)) ** (n_ci * 2)))
    - round_half_up_2(dec(p) * (dec(1) + (dec(r_si) / dec(100)) * dec(n_si)))
    > 500
]

_CI_ANNUAL_COMBOS = [
    (p, r, n)
    for p in range(2000, 25001, 1000)
    for r in (5, 6, 7, 8, 9, 10, 12)
    for n in range(2, 7)
    if (p, r, n) != (5000, 8, 5)
]

_CI_INTEREST_COMBOS = [
    (p, r, n)
    for p in range(3000, 18001, 1000)
    for r in (6, 7, 8, 9, 10)
    for n in range(3, 6)
    if (p, r, n) != (5000, 8, 5)
]

_CI_DIFF_COMBOS = [
    (p, r, n)
    for p in range(4000, 20001, 1000)
    for r in (6, 8, 9, 10, 12)
    for n in range(3, 7)
    if (p, r, n) != (5000, 8, 5)
]

_CI_HALF_YEARLY_COMBOS = [
    (p, r, yrs)
    for p in range(8000, 60001, 2000)
    for r in (5, 6, 8, 10, 12)
    for yrs in range(2, 6)
    if (p, r, yrs) != (60000, 5, 4)
]

_SHUFFLED_POOL_CACHE: dict[tuple[str, int], list[Any]] = {}


def _pick_seeded(
    pool: list[Any],
    pool_name: str,
    rng: random.Random,
    *,
    cognitive_level: int | None = None,
    seed: int | None = None,
) -> Any:
    if seed is None or cognitive_level is None:
        return rng.choice(pool)
    cache_key = (pool_name, cognitive_level)
    ordered = _SHUFFLED_POOL_CACHE.get(cache_key)
    if ordered is None:
        ordered = list(pool)
        random.Random(f"{NODE_ID}:pool:{pool_name}:kp{cognitive_level}").shuffle(ordered)
        _SHUFFLED_POOL_CACHE[cache_key] = ordered
    return ordered[(seed - 1) % len(ordered)]

_DECISION_SCENARIOS: tuple[tuple[str, str, bool], ...] = (
    # (scenario_mode, higher_type, swap_option_labels)
    ("invest", "si", False),   # Option A (Simple Interest) wins
    ("invest", "ci", False),   # Option B (Compound Interest) wins
    ("invest", "ci", True),    # Option A (Compound Interest) wins
    ("invest", "si", True),    # Option B (Simple Interest) wins
    ("borrow", "ci", False),   # Option A (Simple Interest) is cheaper -> wins
    ("borrow", "si", False),   # Option B (Compound Interest) is cheaper -> wins
    ("borrow", "si", True),    # Option A (Compound Interest) is cheaper -> wins
    ("borrow", "ci", True),    # Option B (Simple Interest) is cheaper -> wins
)


def _sample_task_params(
    task_id: str,
    rng: random.Random,
    *,
    cognitive_level: int | None = None,
    seed: int | None = None,
) -> dict[str, Any]:
    if task_id == "ci_annual_final_amount":
        p, r, n = _pick_seeded(
            _CI_ANNUAL_COMBOS,
            "ci_annual",
            rng,
            cognitive_level=cognitive_level,
            seed=seed,
        )
        i_dec = r / 100
        i_d = dec(r) / dec(100)
        a_val = round_half_up_2(dec(p) * ((dec(1) + i_d) ** n))
        return {
            "p": p,
            "r": r,
            "n": n,
            "i_dec": i_dec,
            "i_sa": format_sa_decimal(i_d, 2),
            "a_val": a_val,
            "a_sa": format_sa_decimal(a_val, 2),
        }

    if task_id == "ci_interest_earned":
        p, r, n = _pick_seeded(
            _CI_INTEREST_COMBOS,
            "ci_interest",
            rng,
            cognitive_level=cognitive_level,
            seed=seed,
        )
        i_dec = r / 100
        i_d = dec(r) / dec(100)
        a_val = round_half_up_2(dec(p) * ((dec(1) + i_d) ** n))
        ci_val = round_half_up_2(dec(a_val) - dec(p))
        return {
            "p": p,
            "r": r,
            "n": n,
            "i_dec": i_dec,
            "i_sa": format_sa_decimal(i_d, 2),
            "a_val": a_val,
            "a_sa": format_sa_decimal(a_val, 2),
            "ci_val": ci_val,
            "ci_sa": format_sa_decimal(ci_val, 2),
        }

    if task_id == "ci_vs_si_identical_period_difference":
        p, r, n = _pick_seeded(
            _CI_DIFF_COMBOS,
            "ci_diff",
            rng,
            cognitive_level=cognitive_level,
            seed=seed,
        )
        context = "invest" if ((seed or 0) % 2 == 0) else "borrow"
        i_dec = r / 100
        i_d = dec(r) / dec(100)
        a_si = round_half_up_2(dec(p) * (dec(1) + i_d * dec(n)))
        a_ci = round_half_up_2(dec(p) * ((dec(1) + i_d) ** n))
        diff = round_half_up_2(dec(a_ci) - dec(a_si))
        return {
            "p": p,
            "r": r,
            "n": n,
            "context": context,
            "i_dec": i_dec,
            "i_sa": format_sa_decimal(i_d, 2),
            "a_si": a_si,
            "a_ci": a_ci,
            "diff": diff,
            "a_si_sa": format_sa_decimal(a_si, 2),
            "a_ci_sa": format_sa_decimal(a_ci, 2),
            "diff_sa": format_sa_decimal(diff, 2),
        }

    if task_id == "ci_half_yearly_compounding":
        p, r, years = _pick_seeded(
            _CI_HALF_YEARLY_COMBOS,
            "ci_half",
            rng,
            cognitive_level=cognitive_level,
            seed=seed,
        )
        i_half = (r / 100) / 2
        i_half_d = (dec(r) / dec(100)) / dec(2)
        n_periods = years * 2
        a_val = round_half_up_2(dec(p) * ((dec(1) + i_half_d) ** n_periods))
        return {
            "p": p,
            "r": r,
            "years": years,
            "i_half": i_half,
            "i_half_sa": format_sa_decimal(i_half_d, 3).rstrip("0").rstrip(","),
            "n_periods": n_periods,
            "a_val": a_val,
            "a_sa": format_sa_decimal(a_val, 2),
        }

    if task_id == "ci_vs_si_decision_comparison":
        if seed is not None:
            scenario_mode, higher_type, swap_labels = _DECISION_SCENARIOS[
                (seed - 1) % len(_DECISION_SCENARIOS)
            ]
        else:
            scenario_mode, higher_type, swap_labels = rng.choice(_DECISION_SCENARIOS)

        pool = (
            _DECISION_COMBOS_SI_HIGHER
            if higher_type == "si"
            else _DECISION_COMBOS_CI_HIGHER
        )
        p, r_si, n_si, r_ci, n_ci = _pick_seeded(
            pool,
            f"ci_dec_{higher_type}",
            rng,
            cognitive_level=cognitive_level,
            seed=seed,
        )
        a_si = round_half_up_2(dec(p) * (dec(1) + (dec(r_si) / dec(100)) * dec(n_si)))
        a_ci = round_half_up_2(dec(p) * ((dec(1) + (dec(r_ci) / dec(100)) / dec(2)) ** (n_ci * 2)))
        a_si_sa = format_sa_decimal(a_si, 2)
        a_ci_sa = format_sa_decimal(a_ci, 2)
        diff = round_half_up_2(abs(dec(a_si) - dec(a_ci)))
        diff_sa = format_sa_decimal(diff, 2)
        larger_sa = a_si_sa if a_si >= a_ci else a_ci_sa
        smaller_sa = a_ci_sa if a_si >= a_ci else a_si_sa

        si_desc = f"${n_si}$ years at ${r_si}\\%$ p.a. simple interest"
        ci_desc = f"${n_ci}$ years at ${r_ci}\\%$ p.a. compound interest, compounded half-yearly"

        if not swap_labels:
            opt_a_label = "Option A (Simple Interest)"
            opt_b_label = "Option B (Compound Interest)"
            opt_a_desc, opt_b_desc = si_desc, ci_desc
            a_opt_a, a_opt_b = a_si, a_ci
            a_opt_a_sa, a_opt_b_sa = a_si_sa, a_ci_sa
        else:
            opt_a_label = "Option A (Compound Interest)"
            opt_b_label = "Option B (Simple Interest)"
            opt_a_desc, opt_b_desc = ci_desc, si_desc
            a_opt_a, a_opt_b = a_ci, a_si
            a_opt_a_sa, a_opt_b_sa = a_ci_sa, a_si_sa

        if scenario_mode == "invest":
            winner = opt_a_label if a_opt_a > a_opt_b else opt_b_label
            loser = opt_b_label if winner == opt_a_label else opt_a_label
            goal_phrase = "investment yields the larger final amount"
            compare_phrase = "larger"
        else:
            winner = opt_a_label if a_opt_a < a_opt_b else opt_b_label
            loser = opt_b_label if winner == opt_a_label else opt_a_label
            goal_phrase = "loan results in the smaller total repayment"
            compare_phrase = "smaller"

        return {
            "p": p,
            "r_si": r_si,
            "n_si": n_si,
            "r_ci": r_ci,
            "n_ci": n_ci,
            "scenario_mode": scenario_mode,
            "swap_labels": swap_labels,
            "goal_phrase": goal_phrase,
            "compare_phrase": compare_phrase,
            "opt_a_label": opt_a_label,
            "opt_b_label": opt_b_label,
            "opt_a_desc": opt_a_desc,
            "opt_b_desc": opt_b_desc,
            "a_si": a_si,
            "a_ci": a_ci,
            "a_si_sa": a_si_sa,
            "a_ci_sa": a_ci_sa,
            "a_opt_a": a_opt_a,
            "a_opt_b": a_opt_b,
            "a_opt_a_sa": a_opt_a_sa,
            "a_opt_b_sa": a_opt_b_sa,
            "larger_sa": larger_sa,
            "smaller_sa": smaller_sa,
            "diff": diff,
            "diff_sa": diff_sa,
            "winner": winner,
            "loser": loser,
        }

    raise ValueError(f"Unsupported task_id '{task_id}' in {NODE_ID}")


@register_node_generator(NODE_ID)
class CompoundInterestGenerator(QuestionGenerator):
    """Atomic micro-generator for gr9_fin_004 matching blueprints/gr9_fin_004/spec.json."""

    def generate(
        self,
        node: NodeRecord,
        cognitive_level: int = 2,
        seed: int | None = None,
        is_placement_mc: bool = False,
    ) -> GeneratedProblemBundle:
        spec = load_node_spec(NODE_ID)
        rng = make_rng(NODE_ID, cognitive_level, seed)
        _, task = select_tier_and_task(spec, cognitive_level, rng)
        task_id = task["task_id"]

        params = _sample_task_params(task_id, rng, cognitive_level=cognitive_level, seed=seed)
        prompt_sa, target_list, steps_sa, ledger = render_spec_templates(task, params)

        twin_seed = (seed + 3) if seed is not None else None
        twin_params = _sample_task_params(
            task_id, make_rng(NODE_ID, cognitive_level, seed, salt=743), seed=twin_seed
        )
        twin_prompt, twin_target, twin_steps, _ = render_spec_templates(task, twin_params)
        for retry in range(1, 50):
            if (
                twin_params != params
                and twin_prompt != prompt_sa
                and (
                    task_id == "ci_vs_si_decision_comparison"
                    and twin_params.get("diff_sa") != params.get("diff_sa")
                    or task_id != "ci_vs_si_decision_comparison"
                    and twin_target != target_list
                )
            ):
                break
            twin_params = _sample_task_params(
                task_id,
                make_rng(NODE_ID, cognitive_level, seed, salt=743 + retry),
                seed=(seed + 3 + retry) if seed is not None else None,
            )
            twin_prompt, twin_target, twin_steps, _ = render_spec_templates(task, twin_params)
        twin_step_labels: list[str] | None = None

        misconceptions: dict[str, str] = {}
        correct_str = target_list[0]

        if task_id == "ci_annual_final_amount":
            p, r, n = params["p"], params["r"], params["n"]
            i_d = dec(r) / dec(100)
            w_si = format_sa_decimal(round_half_up_2(dec(p) * (dec(1) + i_d * dec(n))), 2)
            w_ci_only = format_sa_decimal(round_half_up_2(dec(params["a_val"]) - dec(p)), 2)
            w_n1 = format_sa_decimal(round_half_up_2(dec(p) * ((dec(1) + i_d) ** (n - 1))), 2)
            mc_options, correct_opt = build_mc_options(
                correct_str, [w_si, w_ci_only, w_n1], rng, wrap_math=True
            )
            misconceptions[w_si] = (
                "Notice the word 'compounded'! For compound interest, n must be an exponent: A = P(1 + i)^n, not A = P(1 + in)."
            )
            misconceptions[w_ci_only] = (
                "You found only the interest earned — the question asks for the final accumulated amount $A = P(1 + i)^n$."
            )
            twin_faded = r"$A = \square$"
            twin_ans = twin_target[0]
            twin_step_labels = ["Write compound interest formula", "Substitute given values"]
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"Convert ${r}\\%$ to a decimal $i = \\dfrac{{{r}}}{{100}}$.",
                    expected_sub_answer_exprs=[params["i_sa"]],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=f"Calculate $A = {p}(1 + {params['i_sa']})^{{{n}}}$ and round to two decimal places.",
                    expected_sub_answer_exprs=[correct_str],
                ),
            ]

        elif task_id == "ci_interest_earned":
            p, r, n, a_val = params["p"], params["r"], params["n"], params["a_val"]
            i_d = dec(r) / dec(100)
            w_a = params["a_sa"]
            w_si_only = format_sa_decimal(round_half_up_2(dec(p) * i_d * dec(n)), 2)
            w_si_a = format_sa_decimal(round_half_up_2(dec(p) * (dec(1) + i_d * dec(n))), 2)
            mc_options, correct_opt = build_mc_options(
                correct_str, [w_a, w_si_only, w_si_a], rng, wrap_math=True
            )
            misconceptions[w_a] = (
                "You calculated the final accumulated amount A! Now subtract the original principal P to find only the compound interest earned (CI = A - P)."
            )
            misconceptions[w_si_a] = (
                "Notice the word 'compounded'! For compound interest, n must be an exponent: A = P(1 + i)^n, not A = P(1 + in)."
            )
            twin_faded = r"$CI = \square$"
            twin_ans = twin_target[0]
            twin_step_labels = [
                "Substitute into compound formula",
                "Evaluate final amount",
                "Write interest formula",
                "Subtract principal from total",
            ]
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"Use $A = {p}(1 + {params['i_sa']})^{{{n}}}$ first, then remember to subtract $P = {p}$. What is $i$?",
                    expected_sub_answer_exprs=[params["i_sa"]],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=f"Compute $CI = A - P = {params['a_sa']} - {p}$.",
                    expected_sub_answer_exprs=[correct_str],
                ),
            ]

        elif task_id == "ci_vs_si_identical_period_difference":
            if params["context"] == "borrow":
                prompt_sa = (
                    f"A business borrows $\\text{{R}}{params['p']}$ for ${params['n']}$ years at "
                    f"${params['r']}\\%$ p.a. Compare Simple Interest with Compound Interest (compounded annually). "
                    "How many more Rands does Compound Interest cost in total repayment?"
                )
            if twin_params["context"] == "borrow":
                twin_prompt = (
                    f"A business borrows $\\text{{R}}{twin_params['p']}$ for ${twin_params['n']}$ years at "
                    f"${twin_params['r']}\\%$ p.a. Compare Simple Interest with Compound Interest (compounded annually). "
                    "How many more Rands does Compound Interest cost in total repayment?"
                )
            w_ci = params["a_ci_sa"]
            w_si = params["a_si_sa"]
            w_ci_int = format_sa_decimal(round_half_up_2(dec(params["a_ci"]) - dec(params["p"])), 2)
            mc_options, correct_opt = build_mc_options(
                correct_str, [w_ci, w_si, w_ci_int], rng, wrap_math=True
            )
            misconceptions[w_ci] = "That is the full Compound Interest final amount $A_{\\text{CI}}$ — subtract $A_{\\text{SI}}$ to find the Rand difference."
            misconceptions[w_si] = "That is the Simple Interest amount — find $A_{\\text{CI}} - A_{\\text{SI}}$."
            twin_faded = r"$\text{Difference} = \square$"
            twin_ans = twin_target[0]
            twin_step_labels = [
                "Set up simple interest formula",
                "Evaluate simple interest total",
                "Set up compound interest formula",
                "Evaluate compound interest total",
                "Subtract simple from compound total",
            ]
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"First calculate Simple Interest $A_{{\\text{{SI}}}} = {params['p']}(1 + ({params['i_sa']})({params['n']}))$.",
                    expected_sub_answer_exprs=[format_sa_decimal(round_half_up_2(dec(params["a_si"]) - dec(params["p"])), 2)],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=f"Now compute $A_{{\\text{{CI}}}} = {params['p']}(1 + {params['i_sa']})^{{{params['n']}}}$ and subtract $A_{{\\text{{SI}}}}$.",
                    expected_sub_answer_exprs=[correct_str],
                ),
            ]

        elif task_id == "ci_half_yearly_compounding":
            p, r, yrs = params["p"], params["r"], params["years"]
            i_d = dec(r) / dec(100)
            w_annual = format_sa_decimal(round_half_up_2(dec(p) * ((dec(1) + i_d) ** yrs)), 2)
            w_no_half_i = format_sa_decimal(round_half_up_2(dec(p) * ((dec(1) + i_d) ** (yrs * 2))), 2)
            w_si = format_sa_decimal(round_half_up_2(dec(p) * (dec(1) + i_d * dec(yrs))), 2)
            mc_options, correct_opt = build_mc_options(
                correct_str, [w_annual, w_no_half_i, w_si], rng, wrap_math=True
            )
            misconceptions[w_annual] = (
                "For half-yearly compounding, remember both adjustments: divide the annual rate i by 2 AND multiply the number of years n by 2!"
            )
            misconceptions[w_no_half_i] = (
                "You doubled the number of periods, but forgot to halve the annual interest rate $i$!"
            )
            twin_faded = r"$A = \square$"
            twin_ans = twin_target[0]
            twin_step_labels = [
                "Adjust rate and periods for half-yearly",
                "Substitute half-yearly values",
            ]
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"For half-yearly compounding, divide ${r}\\%$ by $2$ (as a decimal) and multiply ${yrs}$ years by $2$. How many compounding periods $n$ are there?",
                    expected_sub_answer_exprs=[str(params["n_periods"])],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=f"Now calculate $A = {p}(1 + {params['i_half_sa']})^{{{params['n_periods']}}}$.",
                    expected_sub_answer_exprs=[correct_str],
                ),
            ]

        elif task_id == "ci_vs_si_decision_comparison":
            winner = params["winner"]
            loser = params["loser"]
            prompt_sa = (
                f"Which {params['goal_phrase']} for $\\text{{R}}{params['p']}$: "
                f"Option A ({params['opt_a_desc']}) or Option B ({params['opt_b_desc']})?"
            )
            target_list = [winner]
            steps_sa = [
                f"Option A: $A = \\text{{R}}{params['a_opt_a_sa']}$",
                f"Option B: $A = \\text{{R}}{params['a_opt_b_sa']}$",
                f"$\\text{{Difference}} = {params['larger_sa']} - {params['smaller_sa']}$",
                f"$\\text{{Difference}} = \\text{{R}}{params['diff_sa']}$",
                f"{winner} gives the {params['compare_phrase']} total by $\\text{{R}}{params['diff_sa']}$.",
            ]
            mc_options, correct_opt = build_mc_options(
                winner,
                [
                    loser,
                    "Both options yield the exact same amount",
                    "Cannot be determined without knowing monthly inflation",
                ],
                rng,
                wrap_math=False,
            )
            misconceptions[loser] = (
                f"Calculate both totals first! Option A gives $\\text{{R}}{params['a_opt_a_sa']}$ and "
                f"Option B gives $\\text{{R}}{params['a_opt_b_sa']}$, so {winner} gives the {params['compare_phrase']} total."
            )
            misconceptions["Both options yield the exact same amount"] = (
                f"The two totals differ by $\\text{{R}}{params['diff_sa']}$ — compare Option A and Option B directly."
            )
            # Numeric worked-example faded step: verify the decisive Rand difference between Option A and Option B
            twin_prompt = (
                f"Compare the two options for $\\text{{R}}{twin_params['p']}$: "
                f"Option A ({twin_params['opt_a_desc']}) and Option B ({twin_params['opt_b_desc']}). "
                "Find the Rand difference between their final amounts."
            )
            twin_steps = [
                f"Option A: $A = \\text{{R}}{twin_params['a_opt_a_sa']}$",
                f"Option B: $A = \\text{{R}}{twin_params['a_opt_b_sa']}$",
                f"$\\text{{Difference}} = {twin_params['larger_sa']} - {twin_params['smaller_sa']}$",
                f"$\\text{{Difference}} = \\text{{R}}{twin_params['diff_sa']}$",
            ]
            twin_step_labels = [
                "Calculate Option A total",
                "Calculate Option B total",
                "Set up Rand difference",
            ]
            twin_faded = r"$\text{Difference} = \square$"
            twin_ans = twin_params["diff_sa"]
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=(
                        "First compute Option A and Option B using $A = P(1 + in)$ for simple interest "
                        "and $A = P\\left(1 + \\dfrac{i}{2}\\right)^{2n}$ for half-yearly compound interest. "
                        "What is the Rand difference between the two totals?"
                    ),
                    expected_sub_answer_exprs=[params["diff_sa"]],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=f"Compare the two Rand totals and select the {params['compare_phrase']} option.",
                    expected_sub_answer_exprs=[winner],
                ),
            ]
        else:
            raise ValueError(f"Unhandled task_id '{task_id}'")

        worked_example = build_worked_example_from_steps(
            rule_summary_sa_latex=_RULE_SUMMARY,
            example_prompt_sa_latex=twin_prompt,
            solution_steps=twin_steps,
            faded_step_prompt_latex=twin_faded,
            faded_step_canonical_answer=twin_ans,
            notebook_title=spec["title"],
            step_labels=twin_step_labels,
        )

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
            format_caps_thousands=True,
        )
