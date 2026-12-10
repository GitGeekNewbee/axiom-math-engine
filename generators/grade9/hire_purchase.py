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
    if (
        (
            (dec(cp) - dec(cp) * dec(dep) / dec(100))
            * (dec(1) + (dec(r) / dec(100)) * dec(yrs))
            * dec(100)
        )
        % dec(yrs * 12)
        == 0
    )
]

_HP_ROUND_COMBOS = [
    (cp, dep, r, yrs)
    for cp in range(7500, 24501, 500)
    for dep in (5, 10, 12, 15)
    for r in (11, 13, 16, 17, 18)
    for yrs in range(3, 6)
    if (cp, dep, r, yrs) != (15000, 5, 11, 4)
]

_HP_TOTAL_COMBOS = [
    (cp, dep, r, yrs)
    for cp in range(8000, 22001, 1000)
    for dep in (5, 10, 15)
    for r in (11, 12, 14, 15, 18)
    for yrs in range(3, 5)
    if (cp, dep, r, yrs) != (15000, 5, 11, 4)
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


def _sample_task_params(
    task_id: str,
    rng: random.Random,
    *,
    cognitive_level: int | None = None,
    seed: int | None = None,
) -> dict[str, Any]:
    if task_id == "hp_four_step_standard":
        cash_price, dep_pct, r, years = _pick_seeded(
            _HP_STD_COMBOS,
            "hp_std",
            rng,
            cognitive_level=cognitive_level,
            seed=seed,
        )
        months = years * 12
        deposit = round_half_up_2(dec(cash_price) * dec(dep_pct) / dec(100))
        balance_p = round_half_up_2(dec(cash_price) - dec(deposit))
        i_dec = r / 100
        i_d = dec(r) / dec(100)
        final_a = round_half_up_2(dec(balance_p) * (dec(1) + i_d * dec(years)))
        monthly = round_half_up_2(dec(final_a) / dec(months))
        return {
            "cash_price": cash_price,
            "dep_pct": dep_pct,
            "r": r,
            "years": years,
            "months": months,
            "deposit": deposit,
            "balance_p": balance_p,
            "i_dec": i_dec,
            "i_sa": format_sa_decimal(i_d, 2),
            "final_a": final_a,
            "monthly": monthly,
            "deposit_sa": format_sa_decimal(deposit, 2),
            "balance_p_sa": format_sa_decimal(balance_p, 2),
            "final_a_sa": format_sa_decimal(final_a, 2),
            "monthly_sa": format_sa_decimal(monthly, 2),
        }

    if task_id == "hp_rounding_monthly_instalment":
        cash_price, dep_pct, r, years = _pick_seeded(
            _HP_ROUND_COMBOS,
            "hp_round",
            rng,
            cognitive_level=cognitive_level,
            seed=seed,
        )
        months = years * 12
        deposit = round_half_up_2(dec(cash_price) * dec(dep_pct) / dec(100))
        balance_p = round_half_up_2(dec(cash_price) - dec(deposit))
        i_dec = r / 100
        i_d = dec(r) / dec(100)
        final_a = round_half_up_2(dec(balance_p) * (dec(1) + i_d * dec(years)))
        monthly = round_half_up_2(dec(final_a) / dec(months))
        return {
            "cash_price": cash_price,
            "dep_pct": dep_pct,
            "r": r,
            "years": years,
            "months": months,
            "deposit": deposit,
            "balance_p": balance_p,
            "i_dec": i_dec,
            "i_sa": format_sa_decimal(i_d, 2),
            "final_a": final_a,
            "monthly": monthly,
            "deposit_sa": format_sa_decimal(deposit, 2),
            "final_a_sa": format_sa_decimal(final_a, 2),
            "monthly_sa": format_sa_decimal(monthly, 2),
        }

    if task_id == "hp_total_paid_and_extra_interest":
        cash_price, dep_pct, r, years = _pick_seeded(
            _HP_TOTAL_COMBOS,
            "hp_total",
            rng,
            cognitive_level=cognitive_level,
            seed=seed,
        )
        months = years * 12
        deposit = round_half_up_2(dec(cash_price) * dec(dep_pct) / dec(100))
        balance_p = round_half_up_2(dec(cash_price) - dec(deposit))
        i_dec = r / 100
        i_d = dec(r) / dec(100)
        final_a = round_half_up_2(dec(balance_p) * (dec(1) + i_d * dec(years)))
        monthly = round_half_up_2(dec(final_a) / dec(months))
        total_hp = round_half_up_2(dec(deposit) + dec(final_a))
        extra_int = round_half_up_2(dec(final_a) - dec(balance_p))
        return {
            "cash_price": cash_price,
            "dep_pct": dep_pct,
            "r": r,
            "years": years,
            "months": months,
            "deposit": deposit,
            "balance_p": balance_p,
            "i_dec": i_dec,
            "i_sa": format_sa_decimal(i_d, 2),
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

        params = _sample_task_params(task_id, rng, cognitive_level=cognitive_level, seed=seed)
        prompt_sa, target_list, steps_sa, ledger = render_spec_templates(task, params)

        twin_params = _sample_task_params(task_id, make_rng(NODE_ID, cognitive_level, seed, salt=733))
        twin_prompt, twin_target, twin_steps, _ = render_spec_templates(task, twin_params)
        for retry in range(1, 50):
            if (
                twin_params != params
                and twin_prompt != prompt_sa
                and twin_target != target_list
                and twin_params.get("monthly_sa") != params.get("monthly_sa")
                and twin_params.get("extra_int_sa", "__a__") != params.get("extra_int_sa", "__b__")
            ):
                break
            twin_params = _sample_task_params(task_id, make_rng(NODE_ID, cognitive_level, seed, salt=733 + retry))
            twin_prompt, twin_target, twin_steps, _ = render_spec_templates(task, twin_params)

        cp = params["cash_price"]
        i_d = dec(params["r"]) / dec(100)
        years = params["years"]
        months = params["months"]
        bp = params["balance_p"]
        a_no_dep = round_half_up_2(dec(cp) * (dec(1) + i_d * dec(years)))
        a_ci = round_half_up_2(dec(bp) * ((dec(1) + i_d) ** years))

        canonical_joined = "; ".join(target_list)
        misconceptions: dict[str, str] = {}

        if task_id == "hp_four_step_standard":
            w_no_dep = f"{params['deposit_sa']}; {format_sa_decimal(cp, 2)}; {format_sa_decimal(a_no_dep, 2)}; {format_sa_decimal(round_half_up_2(dec(a_no_dep) / dec(months)), 2)}"
            w_ci = f"{params['deposit_sa']}; {params['balance_p_sa']}; {format_sa_decimal(a_ci, 2)}; {format_sa_decimal(round_half_up_2(dec(a_ci) / dec(months)), 2)}"
            w_yr_div = f"{params['deposit_sa']}; {params['balance_p_sa']}; {params['final_a_sa']}; {format_sa_decimal(round_half_up_2(dec(params['final_a']) / dec(years)), 2)}"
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
            w_no_dep = f"{params['deposit_sa']}; {format_sa_decimal(a_no_dep, 2)}; {format_sa_decimal(round_half_up_2(dec(a_no_dep) / dec(months)), 2)}"
            w_ci = f"{params['deposit_sa']}; {format_sa_decimal(a_ci, 2)}; {format_sa_decimal(round_half_up_2(dec(a_ci) / dec(months)), 2)}"
            w_yr_div = f"{params['deposit_sa']}; {params['final_a_sa']}; {format_sa_decimal(round_half_up_2(dec(params['final_a']) / dec(years)), 2)}"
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
            w_no_dep_p = f"{format_sa_decimal(round_half_up_2(dec(a_no_dep) / dec(months)), 2)}; {format_sa_decimal(round_half_up_2(dec(params['deposit']) + dec(a_no_dep)), 2)}; {format_sa_decimal(round_half_up_2(dec(a_no_dep) - dec(cp)), 2)}"
            w_ci = f"{format_sa_decimal(round_half_up_2(dec(a_ci) / dec(months)), 2)}; {format_sa_decimal(round_half_up_2(dec(params['deposit']) + dec(a_ci)), 2)}; {format_sa_decimal(round_half_up_2(dec(a_ci) - dec(bp)), 2)}"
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
            format_caps_thousands=True,
        )
