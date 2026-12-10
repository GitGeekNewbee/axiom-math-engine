"""Standalone micro-generator for gr9_fin_001: Profit, Loss, Discount and VAT."""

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

NODE_ID = "gr9_fin_001"

_RULE_SUMMARY = (
    "**Profit, Loss, Discount and $15\\%$ VAT:**\n"
    "Percentage profit or loss is always calculated on the **Cost Price (CP)**: $\\% = \\dfrac{\\text{Profit or Loss}}{\\text{CP}} \\times 100$.\n"
    "To apply a $d\\%$ discount, multiply by $1 - \\dfrac{d}{100}$. To add $15\\%$ VAT, multiply by $1,15$.\n"
    "To remove $15\\%$ VAT from a VAT-inclusive price, **divide by $1,15$** (never subtract $15\\%$ directly!)."
)

_NON_ROUND_VAT_PRICES = [p for p in range(1450, 28501, 25) if p % 23 != 0]
_PCT_PROFIT_LOSS_COMBOS = [
    (cp, pct)
    for cp in range(200, 1201, 50)
    for pct in (10, 15, 20, 25, 30, 35)
    if (cp * pct) % 100 == 0
]


def _sample_task_params(task_id: str, rng: random.Random) -> dict[str, Any]:
    if task_id == "fin_add_vat_15_percent":
        price_excl = rng.randrange(200, 4501, 50)
        price_incl = round_half_up_2(dec(price_excl) * dec("1.15"))
        return {
            "price_excl": price_excl,
            "price_incl": price_incl,
            "price_incl_sa": format_sa_decimal(price_incl, 2),
        }

    if task_id == "fin_apply_percentage_discount":
        marked = rng.randrange(350, 3201, 50)
        disc = rng.choice([10, 12, 15, 20, 25])
        factor_dec = dec(1) - dec(disc) / dec(100)
        factor_sa = format_sa_decimal(factor_dec, 2)
        sale = round_half_up_2(dec(marked) * factor_dec)
        return {
            "marked": marked,
            "disc": disc,
            "factor_sa": factor_sa,
            "sale": sale,
            "sale_sa": format_sa_decimal(sale, 2),
        }

    if task_id == "fin_percentage_profit_or_loss":
        cp, pct = rng.choice(_PCT_PROFIT_LOSS_COMBOS)
        outcome = rng.choice(["profit", "loss"])
        diff = (cp * pct) // 100
        sp = cp + diff if outcome == "profit" else cp - diff
        return {"cp": cp, "pct": pct, "outcome": outcome, "diff": diff, "sp": sp}

    if task_id == "fin_remove_vat_15_percent":
        price_excl = rng.randrange(1200, 24001, 200)
        price_incl = round_half_up_2(dec(price_excl) * dec("1.15"))
        return {
            "price_excl": price_excl,
            "price_incl": price_incl,
            "price_incl_sa": format_sa_decimal(price_incl, 2).replace(",00", ""),
            "price_excl_sa": format_sa_decimal(price_excl, 2),
        }

    if task_id == "fin_remove_vat_trap_non_round":
        price_incl = rng.choice(_NON_ROUND_VAT_PRICES)
        price_excl = round_half_up_2(dec(price_incl) / dec("1.15"))
        return {
            "price_incl": price_incl,
            "price_excl": price_excl,
            "price_excl_sa": format_sa_decimal(price_excl, 2),
        }

    raise ValueError(f"Unsupported task_id '{task_id}' in {NODE_ID}")


@register_node_generator(NODE_ID)
class ProfitLossDiscountVatGenerator(QuestionGenerator):
    """Atomic micro-generator for gr9_fin_001 matching blueprints/gr9_fin_001/spec.json."""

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

        twin_params = _sample_task_params(task_id, make_rng(NODE_ID, cognitive_level, seed, salt=701))
        twin_prompt, twin_target, twin_steps, _ = render_spec_templates(task, twin_params)
        for retry in range(1, 50):
            if twin_params != params and twin_prompt != prompt_sa and twin_target != target_list:
                break
            twin_params = _sample_task_params(task_id, make_rng(NODE_ID, cognitive_level, seed, salt=701 + retry))
            twin_prompt, twin_target, twin_steps, _ = render_spec_templates(task, twin_params)

        misconceptions: dict[str, str] = {}
        correct_str = target_list[0]

        if task_id == "fin_add_vat_15_percent":
            pe, pi = params["price_excl"], params["price_incl"]
            w_vat_only = format_sa_decimal(round_half_up_2(dec(pe) * dec("0.15")), 2)
            w_div = format_sa_decimal(round_half_up_2(dec(pe) / dec("1.15")), 2)
            w_plus15 = format_sa_decimal(round_half_up_2(dec(pe) + dec(15)), 2)
            mc_options, correct_opt = build_mc_options(
                correct_str, [w_vat_only, w_div, w_plus15], rng, wrap_math=True
            )
            misconceptions[w_vat_only] = (
                "You found only the $15\\%$ VAT amount! Add it to the original price (or multiply directly by $1,15$) to get the VAT-inclusive price."
            )
            misconceptions[w_div] = (
                "To add $15\\%$ VAT, multiply by $1,15$ rather than dividing — the VAT-inclusive price must be larger."
            )
            twin_faded = r"$\text{Price (incl. VAT)} = \square$"
            twin_ans = twin_target[0]
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex="What decimal multiplier represents $100\\% + 15\\%$?",
                    expected_sub_answer_exprs=["1,15"],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=f"Multiply $\\text{{R}}{pe}$ by $1,15$ to get the VAT-inclusive price.",
                    expected_sub_answer_exprs=[correct_str],
                ),
            ]

        elif task_id == "fin_apply_percentage_discount":
            marked, disc, sale = params["marked"], params["disc"], params["sale"]
            disc_amt = round_half_up_2(dec(marked) * dec(disc) / dec(100))
            w_disc_only = format_sa_decimal(disc_amt, 2)
            w_added = format_sa_decimal(round_half_up_2(dec(marked) + dec(disc_amt)), 2)
            w_sub_flat = format_sa_decimal(round_half_up_2(dec(marked) - dec(disc)), 2)
            mc_options, correct_opt = build_mc_options(
                correct_str, [w_disc_only, w_added, w_sub_flat], rng, wrap_math=True
            )
            misconceptions[w_disc_only] = (
                "You calculated the discount amount only! Subtract the discount from the marked price to get the sale price."
            )
            misconceptions[w_added] = (
                "A discount reduces the price — subtract the discount percentage rather than adding it."
            )
            twin_faded = r"$\text{Sale Price} = \square$"
            twin_ans = twin_target[0]
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"Calculate the multiplier $1 - \\dfrac{{{disc}}}{{100}}$.",
                    expected_sub_answer_exprs=[params["factor_sa"]],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=f"Multiply $\\text{{R}}{marked}$ by ${params['factor_sa']}$ to find the sale price.",
                    expected_sub_answer_exprs=[correct_str],
                ),
            ]

        elif task_id == "fin_percentage_profit_or_loss":
            cp, sp, diff, pct = params["cp"], params["sp"], params["diff"], params["pct"]
            w_sp = format_sa_decimal(round_half_up_2((dec(diff) / dec(sp)) * dec(100)), 2)
            w_diff = str(diff)
            w_plus5 = str(pct + 5)
            mc_options, correct_opt = build_mc_options(
                correct_str, [w_sp, w_diff, w_plus5], rng, wrap_math=True
            )
            misconceptions[w_sp] = (
                "Percentage profit or loss is always calculated as a percentage of the Cost Price (CP), not the Selling Price (SP)!"
            )
            misconceptions[w_diff] = (
                f"That is the Rand {params['outcome']} amount — divide by Cost Price ($\\text{{R}}{cp}$) and multiply by $100$ for the percentage."
            )
            twin_faded = rf"$\text{{Percentage {twin_params['outcome']}}} = \square$"
            twin_ans = twin_target[0]
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"First find the Rand amount of {params['outcome']}: $|{sp} - {cp}|$.",
                    expected_sub_answer_exprs=[str(diff)],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=f"Now divide ${diff}$ by the Cost Price (${cp}$) and multiply by $100$.",
                    expected_sub_answer_exprs=[correct_str],
                ),
            ]
            # Ensure Socratic sub-step str(diff) doesn't collide with misconceptions
            if str(diff) in misconceptions:
                del misconceptions[str(diff)]
                misconceptions[str(pct + 5)] = (
                    "Double-check your division $\\dfrac{\\text{Profit or Loss}}{\\text{CP}} \\times 100$."
                )

        elif task_id in ("fin_remove_vat_15_percent", "fin_remove_vat_trap_non_round"):
            pi = dec(params["price_incl"])
            w_sub15 = format_sa_decimal(round_half_up_2(pi * dec("0.85")), 2)
            w_mul115 = format_sa_decimal(round_half_up_2(pi * dec("1.15")), 2)
            w_vat_only = format_sa_decimal(round_half_up_2(pi - dec(params["price_excl"])), 2)
            mc_options, correct_opt = build_mc_options(
                correct_str, [w_sub15, w_mul115, w_vat_only], rng, wrap_math=True
            )
            misconceptions[w_sub15] = (
                "Do not subtract 15% from the VAT-inclusive price! The VAT-inclusive price represents 115% of the original price, so divide by 1,15 instead of multiplying by 0,85."
            )
            misconceptions[w_mul115] = (
                "Check the direction! The price excluding VAT must be smaller than the price including VAT, so you should divide by 1,15 rather than multiply."
            )
            twin_faded = r"$\text{Price (excl. VAT)} = \square$"
            twin_ans = twin_target[0]
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex="The VAT-inclusive price is $115\\%$ of the original price. What decimal number should you divide by?",
                    expected_sub_answer_exprs=["1,15"],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=f"Divide the VAT-inclusive price by $1,15$ and round to two decimal places.",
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
