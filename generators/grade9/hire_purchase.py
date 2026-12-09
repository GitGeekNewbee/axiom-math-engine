"""Standalone micro-generator for gr9_fin_003: Hire Purchase Agreements."""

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
from app.generators.spec_engine import format_sa_decimal, load_node_spec
from generators.grade9._common import (
    build_mc_options,
    build_spec_bundle,
    build_worked_example_from_steps,
    make_rng,
    render_spec_templates,
    select_tier_and_task,
)

NODE_ID = "gr9_fin_003"

_RULE_SUMMARY = (
    "**Hire Purchase (HP) Agreements:**\n"
    "1. Calculate the Deposit and subtract it from the Cash Price to get the Balance financed: $P = \\text{Cash Price} - \\text{Deposit}$.\n"
    "2. Hire Purchase **always uses Simple Interest**: $A = P(1 + in)$ (never Compound Interest).\n"
    "3. Monthly instalment $= \\dfrac{A}{n \\times 12}$; Total HP Price $= \\text{Deposit} + A$; Extra Interest $= \\text{Total HP} - \\text{Cash Price}$."
)

_HP_STD_COMBOS = [
    (cp, dep, r, yrs)
    for cp in range(6000, 20001, 1000)
    for dep in (10, 15, 20)
    for r in (10, 12, 14, 15)
    for yrs in range(2, 5)
    if round((round(cp - round(cp * dep / 100, 2), 2) * (1 + (r / 100) * yrs)) * 100) % (yrs * 12) == 0
]


def _sample_task_params(task_id: str, rng: random.Random) -> dict[str, Any]:
    if task_id == "hp_four_step_standard":
        cash_price, dep_pct, r, years = rng.choice(_HP_STD_COMBOS)
        months = years * 12
        deposit = round(cash_price * dep_pct / 100, 2)
        balance_p = round(cash_price - deposit, 2)
        i_dec = r / 100
        final_a = round(balance_p * (1 + i_dec * years), 2)
        monthly = round(final_a / months, 2)
        return {
            "cash_price": cash_price,
            "dep_pct": dep_pct,
            "r": r,
            "years": years,
            "months": months,
            "deposit": deposit,
            "balance_p": balance_p,
            "i_dec": i_dec,
            "i_sa": format_sa_decimal(i_dec, 2),
            "final_a": final_a,
            "monthly": monthly,
            "deposit_sa": format_sa_decimal(deposit, 2),
            "balance_p_sa": format_sa_decimal(balance_p, 2),
            "final_a_sa": format_sa_decimal(final_a, 2),
            "monthly_sa": format_sa_decimal(monthly, 2),
        }

    if task_id == "hp_rounding_monthly_instalment":
        cash_price = rng.randrange(7500, 24501, 500)
        dep_pct = rng.choice([5, 10, 12, 15])
        r = rng.choice([11, 13, 16, 17, 18])
        years = rng.randint(3, 5)
        months = years * 12
        deposit = round(cash_price * dep_pct / 100, 2)
        balance_p = round(cash_price - deposit, 2)
        i_dec = r / 100
        final_a = round(balance_p * (1 + i_dec * years), 2)
        monthly = round(final_a / months, 2)
        return {
            "cash_price": cash_price,
            "dep_pct": dep_pct,
            "r": r,
            "years": years,
            "months": months,
            "deposit": deposit,
            "balance_p": balance_p,
            "i_dec": i_dec,
            "i_sa": format_sa_decimal(i_dec, 2),
            "final_a": final_a,
            "monthly": monthly,
            "deposit_sa": format_sa_decimal(deposit, 2),
            "final_a_sa": format_sa_decimal(final_a, 2),
            "monthly_sa": format_sa_decimal(monthly, 2),
        }

    if task_id == "hp_total_paid_and_extra_interest":
        cash_price = rng.randrange(8000, 22001, 1000)
        dep_pct = rng.choice([5, 10, 15])
        r = rng.choice([11, 12, 14, 15, 18])
        years = rng.randint(3, 4)
        months = years * 12
        deposit = round(cash_price * dep_pct / 100, 2)
        balance_p = round(cash_price - deposit, 2)
        i_dec = r / 100
        final_a = round(balance_p * (1 + i_dec * years), 2)
        monthly = round(final_a / months, 2)
        total_hp = round(deposit + final_a, 2)
        extra_int = round(final_a - balance_p, 2)
        return {
            "cash_price": cash_price,
            "dep_pct": dep_pct,
            "r": r,
            "years": years,
            "months": months,
            "deposit": deposit,
            "balance_p": balance_p,
            "i_dec": i_dec,
            "i_sa": format_sa_decimal(i_dec, 2),
            "final_a": final_a,
            "monthly": monthly,
            "total_hp": total_hp,
            "extra_int": extra_int,
            "deposit_sa": format_sa_decimal(deposit, 2),
            "balance_p_sa": format_sa_decimal(balance_p, 2),
            "final_a_sa": format_sa_decimal(final_a, 2),
            "monthly_sa": format_sa_decimal(monthly, 2),
            "total_hp_sa": format_sa_decimal(total_hp, 2),
            "extra_int_sa": format_sa_decimal(extra_int, 2),
        }

    raise ValueError(f"Unsupported task_id '{task_id}' in {NODE_ID}")


@register_node_generator(NODE_ID)
class HirePurchaseGenerator(QuestionGenerator):
    """Atomic micro-generator for gr9_fin_003 matching blueprints/gr9_fin_003/spec.json."""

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

        twin_params = _sample_task_params(task_id, make_rng(NODE_ID, cognitive_level, seed, salt=733))
        for retry in range(1, 15):
            if twin_params != params:
                break
            twin_params = _sample_task_params(task_id, make_rng(NODE_ID, cognitive_level, seed, salt=733 + retry))
        twin_prompt, twin_target, twin_steps, _ = render_spec_templates(task, twin_params)

        cp = params["cash_price"]
        i_dec = params["i_dec"]
        years = params["years"]
        months = params["months"]
        bp = params["balance_p"]
        a_no_dep = round(cp * (1 + i_dec * years), 2)
        a_ci = round(bp * ((1 + i_dec) ** years), 2)

        canonical_joined = "; ".join(target_list)
        misconceptions: dict[str, str] = {}

        if task_id == "hp_four_step_standard":
            w_no_dep = f"{params['deposit_sa']}; {format_sa_decimal(cp, 2)}; {format_sa_decimal(a_no_dep, 2)}; {format_sa_decimal(round(a_no_dep / months, 2), 2)}"
            w_ci = f"{params['deposit_sa']}; {params['balance_p_sa']}; {format_sa_decimal(a_ci, 2)}; {format_sa_decimal(round(a_ci / months, 2), 2)}"
            w_yr_div = f"{params['deposit_sa']}; {params['balance_p_sa']}; {params['final_a_sa']}; {format_sa_decimal(round(params['final_a'] / years, 2), 2)}"
            mc_options, correct_opt = build_mc_options(canonical_joined, [w_no_dep, w_ci, w_yr_div], rng)
            misconceptions[w_no_dep] = (
                "Always subtract the deposit from the cash price first to find the balance P! Interest is never charged on the deposit you paid upfront."
            )
            misconceptions[w_ci] = (
                "Hire Purchase agreements always use Simple Interest A = P(1 + in), never Compound Interest A = P(1 + i)^n!"
            )
            twin_we_steps = twin_steps[:-2] + [
                rf"$\text{{Monthly instalment}} = \dfrac{{{twin_params['final_a_sa']}}}{{{twin_params['months']}}}$",
                rf"$\text{{Monthly instalment}} = \text{{R}}{twin_params['monthly_sa']}$",
            ]
            twin_step_labels = [
                "Part (a) — Calculate deposit",
                "Evaluate deposit",
                "Part (b) — Subtract deposit for balance",
                "Evaluate balance P",
                "Part (c) — Simple interest formula",
                "Substitute into simple interest formula",
                "Evaluate final loan amount A",
                "Part (d) — Divide A by months",
            ]
            twin_faded = r"$\text{Monthly instalment} = \square$"
            twin_ans = twin_params["monthly_sa"]
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"First find the deposit: ${params['dep_pct']}\\%$ of $\\text{{R}}{cp}$.",
                    expected_sub_answer_exprs=[params["deposit_sa"]],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=(
                        f"Subtract the deposit to get $P = \\text{{R}}{params['balance_p_sa']}$, compute $A = P(1 + in)$, and divide by ${months}$ months."
                    ),
                    expected_sub_answer_exprs=[canonical_joined],
                ),
            ]

        elif task_id == "hp_rounding_monthly_instalment":
            w_no_dep = f"{params['deposit_sa']}; {format_sa_decimal(a_no_dep, 2)}; {format_sa_decimal(round(a_no_dep / months, 2), 2)}"
            w_ci = f"{params['deposit_sa']}; {format_sa_decimal(a_ci, 2)}; {format_sa_decimal(round(a_ci / months, 2), 2)}"
            w_yr_div = f"{params['deposit_sa']}; {params['final_a_sa']}; {format_sa_decimal(round(params['final_a'] / years, 2), 2)}"
            mc_options, correct_opt = build_mc_options(canonical_joined, [w_no_dep, w_ci, w_yr_div], rng)
            misconceptions[w_no_dep] = (
                "Always subtract the deposit from the cash price first to find the balance P! Interest is never charged on the deposit you paid upfront."
            )
            misconceptions[w_ci] = (
                "Hire Purchase agreements always use Simple Interest A = P(1 + in), never Compound Interest A = P(1 + i)^n!"
            )
            twin_we_steps = twin_steps[:-2] + [
                rf"$\text{{Monthly instalment}} = \dfrac{{{twin_params['final_a_sa']}}}{{{twin_params['months']}}}$",
                rf"$\text{{Monthly instalment}} = \text{{R}}{twin_params['monthly_sa']}$",
            ]
            twin_step_labels = [
                "Part (a) — Calculate deposit",
                "Evaluate deposit",
                "Part (b) — Subtract deposit for P",
                "Substitute into simple interest formula",
                "Evaluate final loan amount A",
                "Part (c) — Divide A by months",
            ]
            twin_faded = r"$\text{Monthly instalment} = \square$"
            twin_ans = twin_params["monthly_sa"]
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"Calculate the deposit (${params['dep_pct']}\\%$ of $\\text{{R}}{cp}$) and subtract it from $\\text{{R}}{cp}$ to find $P$.",
                    expected_sub_answer_exprs=[params["deposit_sa"]],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=f"Apply simple interest $A = P(1 + in)$ over ${years}$ years, then divide $A$ by ${months}$ months.",
                    expected_sub_answer_exprs=[canonical_joined],
                ),
            ]

        elif task_id == "hp_total_paid_and_extra_interest":
            w_no_dep_tot = f"{params['monthly_sa']}; {params['final_a_sa']}; {params['extra_int_sa']}"
            w_no_dep_p = f"{format_sa_decimal(round(a_no_dep / months, 2), 2)}; {format_sa_decimal(round(params['deposit'] + a_no_dep, 2), 2)}; {format_sa_decimal(round(a_no_dep - cp, 2), 2)}"
            w_ci = f"{format_sa_decimal(round(a_ci / months, 2), 2)}; {format_sa_decimal(round(params['deposit'] + a_ci, 2), 2)}; {format_sa_decimal(round(a_ci - bp, 2), 2)}"
            mc_options, correct_opt = build_mc_options(canonical_joined, [w_no_dep_tot, w_no_dep_p, w_ci], rng)
            misconceptions[w_no_dep_tot] = (
                "Remember that the Total HP Price includes both the final loan repayments (A) and the cash deposit paid at the start: Total HP = Deposit + A."
            )
            misconceptions[w_ci] = (
                "Hire Purchase agreements always use Simple Interest A = P(1 + in), never Compound Interest A = P(1 + i)^n!"
            )
            twin_we_steps = twin_steps[:-2] + [
                rf"$\text{{Extra interest}} = {twin_params['total_hp_sa']} - {twin_params['cash_price']}$",
                rf"$\text{{Extra interest}} = \text{{R}}{twin_params['extra_int_sa']}$",
            ]
            twin_step_labels = [
                "Calculate deposit",
                "Subtract deposit for balance",
                "Evaluate balance P",
                "Substitute into simple interest formula",
                "Evaluate final loan amount A",
                "Part (a) — Divide A by months",
                "Evaluate monthly instalment",
                "Part (b) — Add deposit and A",
                "Evaluate Total HP Price",
                "Part (c) — Subtract cash price from Total HP",
            ]
            twin_faded = r"$\text{Extra interest} = \square$"
            twin_ans = twin_params["extra_int_sa"]
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=(
                        f"After subtracting the deposit $\\text{{R}}{params['deposit_sa']}$, compute $A = P(1 + in)$ and divide by ${months}$ for the monthly instalment."
                    ),
                    expected_sub_answer_exprs=[params["monthly_sa"]],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=(
                        "Add the deposit to $A$ for Total HP Price, then subtract the cash price for the extra interest paid."
                    ),
                    expected_sub_answer_exprs=[canonical_joined],
                ),
            ]
        else:
            raise ValueError(f"Unhandled task_id '{task_id}'")

        worked_example = build_worked_example_from_steps(
            rule_summary_sa_latex=_RULE_SUMMARY,
            example_prompt_sa_latex=twin_prompt,
            solution_steps=twin_we_steps,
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
        )
