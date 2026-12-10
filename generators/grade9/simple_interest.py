"""Standalone micro-generator for gr9_fin_002: Simple Interest."""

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
from app.generators.spec_engine import (
    format_sa_decimal,
    load_node_spec,
    round_half_up,
    round_half_up_2,
)
from generators.grade9._common import (
    build_mc_options,
    build_spec_bundle,
    build_worked_example_from_steps,
    dec,
    make_rng,
    render_spec_templates,
    select_tier_and_task,
)

NODE_ID = "gr9_fin_002"

_RULE_SUMMARY = (
    "**Simple Interest:** Use $A = P(1 + in)$ for the final accumulated amount and $SI = \\dfrac{P \\times r \\times t}{100}$ for interest only.\n"
    "Always convert the percentage rate into a decimal ($i = \\dfrac{r}{100}$) before substituting into $A = P(1 + in)$.\n"
    "When time includes months, convert months to years by dividing by $12$ (never $10$)."
)

_SOLVE_R_COMBOS = [
    (p, r, n)
    for p in range(3000, 12001, 500)
    for r in range(5, 15)
    for n in range(3, 7)
    if (p * r * n) % 100 == 0
]

_SOLVE_N_COMBOS = [
    (p, r, n)
    for p in range(4000, 15001, 1000)
    for r in (8, 10, 12, 15)
    for n in range(2, 8)
    if (p * r * n) % 100 == 0
]

_SOLVE_P_COMBOS = [
    (p, r, n)
    for p in range(3000, 20001, 500)
    for r in (6, 8, 10, 12)
    for n in range(3, 6)
    if (p * r * n) % 100 == 0
]


def _sample_task_params(task_id: str, rng: random.Random) -> dict[str, Any]:
    if task_id == "si_find_final_amount_a":
        p = rng.randrange(2000, 50001, 1000)
        r = rng.choice([6, 7.5, 8, 9, 10, 11, 12])
        n = rng.randint(2, 7)
        r_sa = format_sa_decimal(r, 1).replace(",0", "")
        i_dec = r / 100
        i_d = dec(r) / dec(100)
        i_sa = format_sa_decimal(i_d, 3).rstrip("0").rstrip(",")
        a_val = round_half_up_2(dec(p) * (dec(1) + i_d * dec(n)))
        return {
            "p": p,
            "r": r,
            "n": n,
            "r_sa": r_sa,
            "i_dec": i_dec,
            "i_sa": i_sa,
            "a_val": a_val,
            "a_sa": format_sa_decimal(a_val, 2),
        }

    if task_id == "si_find_interest_only":
        p = rng.randrange(2000, 18001, 500)
        r = rng.randint(5, 14)
        t = rng.randint(2, 6)
        si_val = round_half_up_2((dec(p) * dec(r) * dec(t)) / dec(100))
        return {"p": p, "r": r, "t": t, "si_val": si_val, "si_sa": format_sa_decimal(si_val, 2)}

    if task_id == "si_solve_for_rate_r":
        p, r, n = rng.choice(_SOLVE_R_COMBOS)
        i_dec = r / 100
        i_d = dec(r) / dec(100)
        a_val = int(round_half_up(dec(p) * (dec(1) + i_d * dec(n))))
        ratio_d = dec(a_val) / dec(p)
        return {
            "p": p,
            "r": r,
            "n": n,
            "i_dec": i_dec,
            "i_sa": format_sa_decimal(i_d, 2),
            "a_val": a_val,
            "ratio_sa": format_sa_decimal(round_half_up(ratio_d, 4), 4).rstrip("0").rstrip(","),
            "diff_sa": format_sa_decimal(round_half_up(ratio_d - dec(1), 4), 4).rstrip("0").rstrip(","),
        }

    if task_id == "si_solve_for_time_n":
        p, r, n = rng.choice(_SOLVE_N_COMBOS)
        i_dec = r / 100
        i_d = dec(r) / dec(100)
        a_val = int(round_half_up(dec(p) * (dec(1) + i_d * dec(n))))
        ratio_d = dec(a_val) / dec(p)
        return {
            "p": p,
            "r": r,
            "n": n,
            "i_dec": i_dec,
            "i_sa": format_sa_decimal(i_d, 2),
            "a_val": a_val,
            "ratio_sa": format_sa_decimal(round_half_up(ratio_d, 4), 4).rstrip("0").rstrip(","),
            "diff_sa": format_sa_decimal(round_half_up(ratio_d - dec(1), 4), 4).rstrip("0").rstrip(","),
        }

    if task_id == "si_solve_for_principal_p":
        p, r, n = rng.choice(_SOLVE_P_COMBOS)
        i_dec = r / 100
        i_d = dec(r) / dec(100)
        a_val = int(round_half_up(dec(p) * (dec(1) + i_d * dec(n))))
        return {
            "p": p,
            "r": r,
            "n": n,
            "i_dec": i_dec,
            "i_sa": format_sa_decimal(i_d, 2),
            "factor_sa": format_sa_decimal(dec(1) + i_d * dec(n), 2),
            "a_val": a_val,
            "p_sa": format_sa_decimal(p, 2),
        }

    if task_id == "si_months_to_years_trap":
        p = rng.randrange(1200, 6001, 150)
        r = rng.choice([10.5, 12.25, 15.25, 16.5])
        yrs = rng.randint(2, 4)
        mths = rng.choice([2, 3, 4, 6, 8, 9])
        r_sa = format_sa_decimal(r, 2).rstrip("0").rstrip(",")
        i_dec = r / 100
        i_d = dec(r) / dec(100)
        i_sa = format_sa_decimal(i_d, 4).rstrip("0").rstrip(",")
        n_exact = yrs + mths / 12
        n_exact_d = dec(yrs) + dec(mths) / dec(12)
        a_val = round_half_up_2(dec(p) * (dec(1) + i_d * n_exact_d))
        return {
            "p": p,
            "r": r,
            "yrs": yrs,
            "mths": mths,
            "r_sa": r_sa,
            "i_dec": i_dec,
            "i_sa": i_sa,
            "n_exact": n_exact,
            "a_val": a_val,
            "a_sa": format_sa_decimal(a_val, 2),
        }

    raise ValueError(f"Unsupported task_id '{task_id}' in {NODE_ID}")


@register_node_generator(NODE_ID)
class SimpleInterestGenerator(QuestionGenerator):
    """Atomic micro-generator for gr9_fin_002 matching blueprints/gr9_fin_002/spec.json."""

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

        params = _sample_task_params(task_id, rng)
        prompt_sa, target_list, steps_sa, ledger = render_spec_templates(task, params)

        twin_params = _sample_task_params(task_id, make_rng(NODE_ID, cognitive_level, seed, salt=719))
        twin_prompt, twin_target, twin_steps, _ = render_spec_templates(task, twin_params)
        for retry in range(1, 50):
            if twin_params != params and twin_prompt != prompt_sa and twin_target != target_list:
                break
            twin_params = _sample_task_params(task_id, make_rng(NODE_ID, cognitive_level, seed, salt=719 + retry))
            twin_prompt, twin_target, twin_steps, _ = render_spec_templates(task, twin_params)

        misconceptions: dict[str, str] = {}
        correct_str = target_list[0]

        if task_id == "si_find_final_amount_a":
            p, r, n, a_val = params["p"], params["r"], params["n"], params["a_val"]
            w_no_dec = format_sa_decimal(round_half_up_2(dec(p) * (dec(1) + dec(r) * dec(n))), 2)
            w_si_only = format_sa_decimal(round_half_up_2(dec(a_val) - dec(p)), 2)
            w_ci = format_sa_decimal(round_half_up_2(dec(p) * ((dec(1) + dec(r) / dec(100)) ** n)), 2)
            mc_options, correct_opt = build_mc_options(
                correct_str, [w_no_dec, w_si_only, w_ci], rng, wrap_math=True
            )
            misconceptions[w_no_dec] = (
                "Always convert the percentage rate r into a decimal (i = r / 100) before substituting into A = P(1 + in)!"
            )
            misconceptions[w_si_only] = (
                "Check whether the question asked for the interest only (SI) or the final accumulated amount (A = P + SI)!"
            )
            twin_faded = r"$A = \square$"
            twin_ans = twin_target[0]
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"Convert ${params['r_sa']}\\%$ to a decimal $i = \\dfrac{{{params['r_sa']}}}{{100}}$.",
                    expected_sub_answer_exprs=[params["i_sa"]],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=f"Substitute into $A = {p}(1 + ({params['i_sa']})({n}))$ to get the final amount.",
                    expected_sub_answer_exprs=[correct_str],
                ),
            ]

        elif task_id == "si_find_interest_only":
            p, r, t, si_val = params["p"], params["r"], params["t"], params["si_val"]
            w_total_a = format_sa_decimal(round_half_up_2(dec(p) + dec(si_val)), 2)
            w_one_yr = format_sa_decimal(round_half_up_2((dec(p) * dec(r)) / dec(100)), 2)
            w_no_div100 = format_sa_decimal(round_half_up_2(dec(p) * dec(r) * dec(t)), 2)
            mc_options, correct_opt = build_mc_options(
                correct_str, [w_total_a, w_one_yr, w_no_div100], rng, wrap_math=True
            )
            misconceptions[w_total_a] = (
                "Check whether the question asked for the interest only (SI) or the final accumulated amount (A = P + SI)!"
            )
            misconceptions[w_one_yr] = f"Remember to multiply by the full ${t}$ years, not just $1$ year."
            twin_faded = r"$SI = \square$"
            twin_ans = twin_target[0]
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"Use $SI = \\dfrac{{P \\times r \\times t}}{{100}}$. What is $1$ year's interest ($\\dfrac{{{p} \\times {r}}}{{100}}$)?",
                    expected_sub_answer_exprs=[format_sa_decimal(round_half_up_2((dec(p) * dec(r)) / dec(100)), 2)],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=f"Multiply $1$ year's interest by ${t}$ years to get the total interest earned.",
                    expected_sub_answer_exprs=[correct_str],
                ),
            ]
            # Avoid Socratic sub-step collision with misconceptions
            if w_one_yr in misconceptions:
                del misconceptions[w_one_yr]
                misconceptions[w_no_div100] = "Remember to divide by $100$ because $r$ is a percentage!"

        elif task_id == "si_solve_for_rate_r":
            r, n = params["r"], params["n"]
            w_dec = params["i_sa"]
            w_rn = str(r * n)
            w_plus2 = str(r + 2)
            mc_options, correct_opt = build_mc_options(
                correct_str, [w_dec, w_rn, w_plus2], rng, wrap_math=True
            )
            misconceptions[w_dec] = (
                "You found the decimal rate $i$! Multiply by $100$ to express the annual interest rate as a percentage."
            )
            misconceptions[w_rn] = f"Divide by $n = {n}$ years to get the annual (per-year) rate."
            twin_faded = r"$r = \square$"
            twin_ans = twin_target[0]
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"Divide $A$ by $P$ and subtract $1$: what is $\\dfrac{{{params['a_val']}}}{{{params['p']}}} - 1$?",
                    expected_sub_answer_exprs=[params["diff_sa"]],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=f"Divide by $n = {n}$ to get $i$, then multiply by $100$ to write $r$ as a percentage.",
                    expected_sub_answer_exprs=[correct_str],
                ),
            ]

        elif task_id == "si_solve_for_time_n":
            n, r = params["n"], params["r"]
            w_plus1 = str(n + 1)
            w_minus1 = str(max(1, n - 1))
            w_times10 = str(n * 10)
            mc_options, correct_opt = build_mc_options(
                correct_str, [w_plus1, w_minus1, w_times10], rng, wrap_math=True
            )
            misconceptions[w_plus1] = (
                "Check that you subtracted $1$ from $\\dfrac{A}{P}$ before dividing by $i$."
            )
            misconceptions[w_times10] = (
                f"Make sure $i = \\dfrac{{{r}}}{{100}} = {params['i_sa']}$ before dividing to find $n$."
            )
            twin_faded = r"$n = \square$"
            twin_ans = twin_target[0]
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"First calculate $\\dfrac{{{params['a_val']}}}{{{params['p']}}} - 1$.",
                    expected_sub_answer_exprs=[params["diff_sa"]],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=f"Divide ${params['diff_sa']}$ by $i = {params['i_sa']}$ to solve for $n$.",
                    expected_sub_answer_exprs=[correct_str],
                ),
            ]

        elif task_id == "si_solve_for_principal_p":
            a_val, i_dec, n = params["a_val"], params["i_dec"], params["n"]
            i_d = dec(params["r"]) / dec(100)
            factor = dec(1) + i_d * dec(n)
            w_mul = format_sa_decimal(round_half_up_2(dec(a_val) * factor), 2)
            w_sub = format_sa_decimal(round_half_up_2(dec(a_val) * (dec(1) - i_d * dec(n))), 2)
            w_div_n = format_sa_decimal(round_half_up_2(dec(a_val) / dec(n)), 2)
            mc_options, correct_opt = build_mc_options(
                correct_str, [w_mul, w_sub, w_div_n], rng, wrap_math=True
            )
            misconceptions[w_mul] = (
                "To solve for the starting Principal $P$, divide $A$ by $(1 + in)$ — do not multiply!"
            )
            misconceptions[w_sub] = (
                "You cannot subtract simple interest percentage from $A$ directly — divide $A$ by $(1 + in)$."
            )
            twin_faded = r"$P = \square$"
            twin_ans = twin_target[0]
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"First compute the bracket $(1 + in) = 1 + ({params['i_sa']})({n})$.",
                    expected_sub_answer_exprs=[params["factor_sa"]],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=f"Now divide $\\text{{R}}{a_val}$ by ${params['factor_sa']}$ to find $P$.",
                    expected_sub_answer_exprs=[correct_str],
                ),
            ]

        elif task_id == "si_months_to_years_trap":
            p, i_dec, yrs, mths = params["p"], params["i_dec"], params["yrs"], params["mths"]
            i_d = dec(params["r"]) / dec(100)
            w_tenths = format_sa_decimal(round_half_up_2(dec(p) * (dec(1) + i_d * (dec(yrs) + dec(mths) / dec(10)))), 2)
            w_yrs_only = format_sa_decimal(round_half_up_2(dec(p) * (dec(1) + i_d * dec(yrs))), 2)
            w_all_mths = format_sa_decimal(round_half_up_2(dec(p) * (dec(1) + i_d * dec(yrs * 12 + mths))), 2)
            mc_options, correct_opt = build_mc_options(
                correct_str, [w_tenths, w_yrs_only, w_all_mths], rng, wrap_math=True
            )
            misconceptions[w_tenths] = (
                "Remember that there are 12 months in a year, not 10! Convert months to years using fractions of 12 (months / 12)."
            )
            misconceptions[w_yrs_only] = (
                f"Include the extra ${mths}$ months as $\\dfrac{{{mths}}}{{12}}$ of a year in $n$."
            )
            twin_faded = r"$A = \square$"
            twin_ans = twin_target[0]
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"Write ${yrs}$ years and ${mths}$ months as a fraction of $12$: $n = {yrs} + \\dfrac{{{mths}}}{{12}}$. What is $i$ as a decimal?",
                    expected_sub_answer_exprs=[params["i_sa"]],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=f"Substitute $P = {p}$, $i = {params['i_sa']}$, and $n = {yrs} + \\dfrac{{{mths}}}{{12}}$ into $A = P(1 + in)$.",
                    expected_sub_answer_exprs=[correct_str],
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
