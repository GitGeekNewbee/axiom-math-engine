"""Standalone micro-generator for gr9_fin_006: Inflation, Budgets and Combined Financial Scenarios."""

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

NODE_ID = "gr9_fin_006"

_RULE_SUMMARY = (
    "**Inflation, Budgets & Combined Financial Scenarios:**\n"
    "**Budgets:** Total Income minus Total Expenses gives a **Surplus** when Income $>$ Expenses, or a **Deficit** when Expenses $>$ Income.\n"
    "**Inflation:** Always compounds year on year using $A = P(1 + i)^n$ (never simple interest).\n"
    "**Combined Scenarios:** Apply conversions, discounts ($1 - \\dfrac{d}{100}$), and $15\\%$ VAT ($\\times 1,15$) sequentially (never subtract percentages linearly), then apply Simple Interest Hire Purchase on the post-deposit balance."
)


def _sanitize_ledger(ledger: list[str] | None) -> list[str] | None:
    if ledger is None:
        return None
    return [line.replace("$", "USD ") for line in ledger]


def _sample_task_params(task_id: str, rng: random.Random) -> dict[str, Any]:
    if task_id == "fin_budget_income_expenses_surplus":
        while True:
            salary = rng.randrange(14000, 24001, 500)
            side_inc = rng.randrange(1000, 3501, 500)
            rent = rng.randrange(5500, 8501, 250)
            food = rng.randrange(3500, 5501, 250)
            transport = rng.randrange(1500, 3001, 250)
            utilities = rng.randrange(1200, 2201, 100)
            tot_inc = salary + side_inc
            tot_exp = rent + food + transport + utilities
            if tot_inc != tot_exp:
                break
        diff = abs(tot_inc - tot_exp)
        status = "Surplus" if tot_inc >= tot_exp else "Deficit"
        return {
            "salary": salary,
            "side_inc": side_inc,
            "rent": rent,
            "food": food,
            "transport": transport,
            "utilities": utilities,
            "tot_inc": tot_inc,
            "tot_exp": tot_exp,
            "diff": diff,
            "status": status,
            "tot_inc_sa": format_sa_decimal(tot_inc, 2),
            "tot_exp_sa": format_sa_decimal(tot_exp, 2),
            "diff_sa": format_sa_decimal(diff, 2),
        }

    if task_id == "fin_inflation_compound_projection":
        p_cents = rng.randrange(1650, 8501, 250)
        p_val_d = dec(p_cents) / dec(100)
        r = rng.choice([5.5, 6, 6.5, 7, 7.5])
        r_sa = format_sa_decimal(r, 1).replace(",0", "")
        i_dec = r / 100
        i_d = dec(r) / dec(100)
        i_sa = format_sa_decimal(i_d, 3).rstrip("0").rstrip(",")
        n = rng.randint(3, 6)
        future_a = round_half_up_2(p_val_d * ((dec(1) + i_d) ** n))
        increase_amt = round_half_up_2(dec(future_a) - p_val_d)
        return {
            "p_cents": p_cents,
            "p_sa": format_sa_decimal(p_val_d, 2),
            "r": r,
            "r_sa": r_sa,
            "i_dec": i_dec,
            "i_sa": i_sa,
            "n": n,
            "future_a": future_a,
            "increase_amt": increase_amt,
            "future_a_sa": format_sa_decimal(future_a, 2),
            "increase_amt_sa": format_sa_decimal(increase_amt, 2),
        }

    if task_id == "fin_combined_fx_discount_vat_hp":
        usd_price = rng.randrange(300, 651, 50)
        fx_rate = rng.choice([18.2, 18.5, 18.8])
        disc_pct = rng.choice([10, 15, 20])
        dep_pct = rng.choice([10, 15, 20])
        hp_r = rng.choice([12, 14, 15])
        years = rng.choice([2, 3])
        months = years * 12
        # Propagate SA CAPS ROUND_HALF_UP 2-decimal currency values consistently across all sub-parts
        base_zar = round_half_up_2(dec(usd_price) * dec(fx_rate))
        disc_zar = round_half_up_2(dec(base_zar) * (dec(1) - dec(disc_pct) / dec(100)))
        cash_vat = round_half_up_2(dec(disc_zar) * dec("1.15"))
        deposit = round_half_up_2(dec(cash_vat) * dec(dep_pct) / dec(100))
        bal_p = round_half_up_2(dec(cash_vat) - dec(deposit))
        i_hp = hp_r / 100
        i_hp_d = dec(hp_r) / dec(100)
        final_a = round_half_up_2(dec(bal_p) * (dec(1) + i_hp_d * dec(years)))
        monthly = round_half_up_2(dec(final_a) / dec(months))
        return {
            "usd_price": usd_price,
            "fx_rate": fx_rate,
            "fx_rate_sa": format_sa_decimal(fx_rate, 2),
            "disc_pct": disc_pct,
            "dep_pct": dep_pct,
            "hp_r": hp_r,
            "years": years,
            "months": months,
            "base_zar": base_zar,
            "disc_zar": disc_zar,
            "cash_vat": cash_vat,
            "deposit": deposit,
            "bal_p": bal_p,
            "i_hp": i_hp,
            "i_hp_sa": format_sa_decimal(i_hp_d, 2),
            "final_a": final_a,
            "monthly": monthly,
            "base_zar_sa": format_sa_decimal(base_zar, 2),
            "disc_zar_sa": format_sa_decimal(disc_zar, 2),
            "cash_vat_sa": format_sa_decimal(cash_vat, 2),
            "deposit_sa": format_sa_decimal(deposit, 2),
            "bal_p_sa": format_sa_decimal(bal_p, 2),
            "final_a_sa": format_sa_decimal(final_a, 2),
            "monthly_sa": format_sa_decimal(monthly, 2),
        }

    raise ValueError(f"Unsupported task_id '{task_id}' in {NODE_ID}")


@register_node_generator(NODE_ID)
class InflationBudgetsCombinedGenerator(QuestionGenerator):
    """Atomic micro-generator for gr9_fin_006 matching blueprints/gr9_fin_006/spec.json."""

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
        ledger = _sanitize_ledger(ledger)

        twin_params = _sample_task_params(task_id, make_rng(NODE_ID, cognitive_level, seed, salt=769))
        twin_prompt, twin_target, twin_steps, _ = render_spec_templates(task, twin_params)
        for retry in range(1, 50):
            if (
                twin_params != params
                and twin_prompt != prompt_sa
                and twin_target != target_list
                and twin_params.get("diff_sa", "__a__") != params.get("diff_sa", "__b__")
                and twin_params.get("increase_amt_sa", "__a__") != params.get("increase_amt_sa", "__b__")
                and twin_params.get("monthly_sa", "__a__") != params.get("monthly_sa", "__b__")
            ):
                break
            twin_params = _sample_task_params(task_id, make_rng(NODE_ID, cognitive_level, seed, salt=769 + retry))
            twin_prompt, twin_target, twin_steps, _ = render_spec_templates(task, twin_params)

        canonical_joined = "; ".join(target_list)
        misconceptions: dict[str, str] = {}
        part_modes: list[str] | None = None

        if task_id == "fin_budget_income_expenses_surplus":
            part_modes = ["currency_rounded", "currency_rounded", "currency_rounded", "symbolic_exact"]
            wrong_status = "Deficit" if params["status"] == "Surplus" else "Surplus"
            w_swap = f"{params['tot_inc_sa']}; {params['tot_exp_sa']}; {params['diff_sa']}; {wrong_status}"
            w_no_side = f"{format_sa_decimal(params['salary'], 2)}; {params['tot_exp_sa']}; {format_sa_decimal(abs(params['salary'] - params['tot_exp']), 2)}; {params['status']}"
            w_sum_all = f"{params['tot_inc_sa']}; {params['tot_exp_sa']}; {format_sa_decimal(params['tot_inc'] + params['tot_exp'], 2)}; {params['status']}"
            mc_options, correct_opt = build_mc_options(canonical_joined, [w_swap, w_no_side, w_sum_all], rng)
            misconceptions[w_swap] = (
                "Check which is larger: when Total Income is greater than Total Expenses, it is a Surplus; when Total Expenses exceed Total Income, it is a Deficit."
            )
            misconceptions[w_no_side] = (
                "Include both the monthly salary and the weekend work income in Total Income."
            )
            larger_sa = (
                twin_params["tot_inc_sa"]
                if twin_params["tot_inc"] >= twin_params["tot_exp"]
                else twin_params["tot_exp_sa"]
            )
            smaller_sa = (
                twin_params["tot_exp_sa"]
                if twin_params["tot_inc"] >= twin_params["tot_exp"]
                else twin_params["tot_inc_sa"]
            )
            status_step = (
                "(d) Since Total Income exceeds Total Expenses, this is a Surplus."
                if twin_params["status"] == "Surplus"
                else "(d) Since Total Expenses exceed Total Income, this is a Deficit."
            )
            twin_we_steps = [
                twin_steps[0],
                twin_steps[1],
                twin_steps[2],
                twin_steps[3],
                status_step,
                rf"$\text{{Difference (R)}} = {larger_sa} - {smaller_sa}$",
                rf"$\text{{Difference (R)}} = \text{{R}}{twin_params['diff_sa']}$",
            ]
            twin_step_labels = [
                "Part (a) — Add income sources",
                "Evaluate total income",
                "Part (b) — Add all expenses",
                "Evaluate total expenses",
                "Part (d) — Compare income and expenses",
                "Part (c) — Subtract smaller from larger total",
            ]
            twin_faded = r"$\text{Difference (R)} = \square$"
            twin_ans = twin_params["diff_sa"]
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"First add both income sources: ${params['salary']} + {params['side_inc']}$.",
                    expected_sub_answer_exprs=[params["tot_inc_sa"]],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex="Total all four expenses, find the Rand difference, and state Surplus (Income $>$ Expenses) or Deficit.",
                    expected_sub_answer_exprs=[canonical_joined],
                ),
            ]

        elif task_id == "fin_inflation_compound_projection":
            p_val_d = dec(params["p_cents"]) / dec(100)
            i_d = dec(params["r"]) / dec(100)
            si_a = round_half_up_2(p_val_d * (dec(1) + i_d * dec(params["n"])))
            si_inc = round_half_up_2(dec(si_a) - p_val_d)
            w_si = f"{format_sa_decimal(si_a, 2)}; {format_sa_decimal(si_inc, 2)}"
            w_same = f"{params['future_a_sa']}; {params['future_a_sa']}"
            w_one_yr = f"{format_sa_decimal(round_half_up_2(p_val_d * (dec(1) + i_d)), 2)}; {format_sa_decimal(round_half_up_2(p_val_d * i_d), 2)}"
            mc_options, correct_opt = build_mc_options(canonical_joined, [w_si, w_same, w_one_yr], rng)
            misconceptions[w_si] = (
                "Inflation compounds year on year! Always use the compound growth formula A = P(1 + i)^n instead of simple interest A = P(1 + in)."
            )
            misconceptions[w_same] = (
                "Part (b) asks for the price increase only — subtract the current price from the future price."
            )
            twin_we_steps = [
                twin_steps[0],
                twin_steps[1],
                twin_steps[2],
                rf"$\text{{Increase (R)}} = {twin_params['future_a_sa']} - {twin_params['p_sa']}$",
                rf"$\text{{Increase (R)}} = \text{{R}}{twin_params['increase_amt_sa']}$",
            ]
            twin_step_labels = [
                "Part (a) — Compound inflation formula",
                "Substitute inflation values",
                "Evaluate future price",
                "Part (b) — Subtract starting price from future price",
            ]
            twin_faded = r"$\text{Increase (R)} = \square$"
            twin_ans = twin_params["increase_amt_sa"]
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"Apply compound inflation $A = {params['p_sa']}(1 + {params['i_sa']})^{{{params['n']}}}$ to find the future price.",
                    expected_sub_answer_exprs=[params["future_a_sa"]],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=f"Subtract the starting price $\\text{{R}}{params['p_sa']}$ from the future price to get the increase.",
                    expected_sub_answer_exprs=[canonical_joined],
                ),
            ]

        elif task_id == "fin_combined_fx_discount_vat_hp":
            bz = dec(params["base_zar"])
            dp = params["disc_pct"]
            i_hp_d = dec(params["hp_r"]) / dec(100)
            lin_cash_vat = round_half_up_2(bz * (dec(1) + dec(15 - dp) / dec(100)))
            lin_dep = round_half_up_2(dec(lin_cash_vat) * dec(params["dep_pct"]) / dec(100))
            lin_bal = round_half_up_2(dec(lin_cash_vat) - dec(lin_dep))
            lin_mth = round_half_up_2(
                dec(round_half_up_2(dec(lin_bal) * (dec(1) + i_hp_d * dec(params["years"]))))
                / dec(params["months"])
            )
            w_linear = f"{params['base_zar_sa']}; {format_sa_decimal(lin_cash_vat, 2)}; {format_sa_decimal(lin_mth, 2)}"
            no_dep_mth = round_half_up_2(
                dec(round_half_up_2(dec(params["cash_vat"]) * (dec(1) + i_hp_d * dec(params["years"]))))
                / dec(params["months"])
            )
            w_no_dep = f"{params['base_zar_sa']}; {params['cash_vat_sa']}; {format_sa_decimal(no_dep_mth, 2)}"
            w_div_fx = f"{format_sa_decimal(round_half_up_2(dec(params['usd_price']) / dec(params['fx_rate'])), 2)}; {params['cash_vat_sa']}; {params['monthly_sa']}"
            mc_options, correct_opt = build_mc_options(canonical_joined, [w_linear, w_no_dep, w_div_fx], rng)
            misconceptions[w_linear] = (
                "Do not combine discount and VAT by subtracting percentages! Apply the discount multiplier first, and then multiply that discounted price by 1,15 for 15% VAT."
            )
            misconceptions[w_no_dep] = (
                "Subtract the deposit from the VAT-inclusive cash price before calculating Hire Purchase simple interest!"
            )
            twin_we_steps = twin_steps[:-2] + [
                rf"$\text{{Monthly payment (R)}} = \dfrac{{{twin_params['final_a_sa']}}}{{{twin_params['months']}}}$",
                rf"$\text{{Monthly payment (R)}} = \text{{R}}{twin_params['monthly_sa']}$",
            ]
            twin_step_labels = [
                "Part (a) — Convert USD to Rands",
                "Evaluate base Rand price",
                "Part (b) — Apply percentage discount",
                "Evaluate discounted Rand price",
                "Add 15% VAT to discounted price",
                "Evaluate cash price incl. VAT",
                "Part (c) — Calculate HP deposit",
                "Find financed balance P",
                "Substitute into simple interest formula",
                "Evaluate final loan amount A",
                "Divide loan total by months",
            ]
            twin_faded = r"$\text{Monthly payment (R)} = \square$"
            twin_ans = twin_params["monthly_sa"]
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"First convert $\\text{{USD}}\\ {params['usd_price']}$ to Rands by multiplying by ${params['fx_rate_sa']}$.",
                    expected_sub_answer_exprs=[params["base_zar_sa"]],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=(
                        f"Apply the ${dp}\\%$ discount, multiply by $1,15$ for VAT, subtract the ${params['dep_pct']}\\%$ deposit, "
                        f"apply simple interest $A = P(1 + in)$, and divide by ${params['months']}$ months."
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
            part_grading_modes=part_modes,
            format_caps_thousands=True,
        )
