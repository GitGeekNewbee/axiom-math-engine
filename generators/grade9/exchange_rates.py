"""Standalone micro-generator for gr9_fin_005: Exchange Rates and Foreign Currency Conversions."""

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

NODE_ID = "gr9_fin_005"

_RULE_SUMMARY = (
    "**Exchange Rates & Foreign Currency Conversions:**\n"
    "Look at which currency has the **$1$** in the quote (e.g. $\\text{USD}\\ 1 = \\text{R}18,45$ or $\\text{R}1,00 = \\text{USD}\\ 0,054$).\n"
    "Converting **from** the $1$-unit side to the other currency → **multiply** by the rate.\n"
    "Converting **towards** the $1$-unit side → **divide** by the rate. Never subtract two different currencies directly — convert both to Rands first."
)

_COMPARE_COMBOS = [
    (gr, ur, gp, up)
    for gr in (23.40, 23.60, 23.80)
    for ur in (18.45, 18.55, 18.75)
    for gp in range(40, 86, 5)
    for up in range(52, 116, 3)
    if abs(round_half_up_2(dec(gp) * dec(gr)) - round_half_up_2(dec(up) * dec(ur))) >= 5.0
    and (gr, ur, gp, up) != (23.60, 18.45, 45, 58)
]

_DIRECT_FOREIGN_TO_ZAR_COMBOS = [
    (currency, amt)
    for currency in ("USD", "EUR", "GBP")
    for amt in range(50, 601, 25)
]

_INVERSE_ZAR_TO_FOREIGN_COMBOS = [
    (rate_usd, zar_amt)
    for rate_usd in (0.054, 0.058, 0.064)
    for zar_amt in range(2000, 15001, 500)
    if (rate_usd, zar_amt) != (0.064, 12000)
]

_DIRECT_ZAR_TO_FOREIGN_COMBOS = [
    (currency, zar_amt)
    for currency in ("USD", "EUR", "GBP")
    for zar_amt in range(5000, 25001, 500)
]

_INVERSE_FOREIGN_TO_ZAR_COMBOS = [
    (rate_usd, usd_amt)
    for rate_usd in (0.054, 0.056, 0.064)
    for usd_amt in range(250, 1201, 50)
    if (rate_usd, usd_amt) != (0.064, 500)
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


def _currency_latex_symbol(currency: str) -> str:
    """Return a SaLatexMath-safe currency symbol (never a bare '$' inside $...$)."""
    if currency == "USD":
        return r"\text{USD}\ "
    if currency == "EUR":
        return "€"
    return "£"


def _sanitize_ledger(ledger: list[str] | None) -> list[str] | None:
    """Replace bare currency '$' in plain ledger lines with 'USD ' so '$' count stays balanced."""
    if ledger is None:
        return None
    out: list[str] = []
    for line in ledger:
        cleaned = (
            line.replace(r"\text{USD}\ ", "USD ")
            .replace(r"\text{USD}\,", "USD ")
            .replace("$", "USD ")
        )
        out.append(cleaned)
    return out


def _sample_task_params(
    task_id: str,
    rng: random.Random,
    *,
    cognitive_level: int | None = None,
    seed: int | None = None,
) -> dict[str, Any]:
    if task_id == "fx_direct_quote_foreign_to_zar":
        currency, foreign_amt = _pick_seeded(
            _DIRECT_FOREIGN_TO_ZAR_COMBOS,
            "fx_dir_f2z",
            rng,
            cognitive_level=cognitive_level,
            seed=seed,
        )
        symbol = _currency_latex_symbol(currency)
        rate = 18.45 if currency == "USD" else (20.15 if currency == "EUR" else 23.60)
        zar_amt = round_half_up_2(dec(foreign_amt) * dec(rate))
        return {
            "currency": currency,
            "symbol": symbol,
            "rate": rate,
            "rate_sa": format_sa_decimal(rate, 2),
            "foreign_amt": foreign_amt,
            "zar_amt": zar_amt,
            "zar_sa": format_sa_decimal(zar_amt, 2),
        }

    if task_id == "fx_inverse_quote_zar_to_foreign":
        rate_usd, zar_amt = _pick_seeded(
            _INVERSE_ZAR_TO_FOREIGN_COMBOS,
            "fx_inv_z2f",
            rng,
            cognitive_level=cognitive_level,
            seed=seed,
        )
        usd_amt = round_half_up_2(dec(zar_amt) * dec(rate_usd))
        return {
            "rate_usd": rate_usd,
            "rate_sa": format_sa_decimal(rate_usd, 3),
            "zar_amt": zar_amt,
            "usd_amt": usd_amt,
            "usd_sa": format_sa_decimal(usd_amt, 2),
        }

    if task_id == "fx_direct_quote_zar_to_foreign_divide":
        currency, zar_amt = _pick_seeded(
            _DIRECT_ZAR_TO_FOREIGN_COMBOS,
            "fx_dir_z2f",
            rng,
            cognitive_level=cognitive_level,
            seed=seed,
        )
        symbol = _currency_latex_symbol(currency)
        rate = 18.50 if currency == "USD" else (20.10 if currency == "EUR" else 23.50)
        foreign_amt = round_half_up_2(dec(zar_amt) / dec(rate))
        return {
            "currency": currency,
            "symbol": symbol,
            "rate": rate,
            "rate_sa": format_sa_decimal(rate, 2),
            "zar_amt": zar_amt,
            "foreign_amt": foreign_amt,
            "foreign_sa": format_sa_decimal(foreign_amt, 2),
        }

    if task_id == "fx_inverse_quote_foreign_to_zar_divide":
        rate_usd, usd_amt = _pick_seeded(
            _INVERSE_FOREIGN_TO_ZAR_COMBOS,
            "fx_inv_f2z",
            rng,
            cognitive_level=cognitive_level,
            seed=seed,
        )
        zar_amt = round_half_up_2(dec(usd_amt) / dec(rate_usd))
        return {
            "rate_usd": rate_usd,
            "rate_sa": format_sa_decimal(rate_usd, 3),
            "usd_amt": usd_amt,
            "zar_amt": zar_amt,
            "zar_sa": format_sa_decimal(zar_amt, 2),
        }

    if task_id == "fx_compare_two_foreign_prices_in_zar":
        gbp_rate, usd_rate, gbp_price, usd_price = _pick_seeded(
            _COMPARE_COMBOS,
            "fx_compare",
            rng,
            cognitive_level=cognitive_level,
            seed=seed,
        )
        gbp_zar = round_half_up_2(dec(gbp_price) * dec(gbp_rate))
        usd_zar = round_half_up_2(dec(usd_price) * dec(usd_rate))
        diff = round_half_up_2(abs(dec(gbp_zar) - dec(usd_zar)))
        return {
            "gbp_rate": gbp_rate,
            "usd_rate": usd_rate,
            "gbp_price": gbp_price,
            "usd_price": usd_price,
            "gbp_rate_sa": format_sa_decimal(gbp_rate, 2),
            "usd_rate_sa": format_sa_decimal(usd_rate, 2),
            "gbp_zar": gbp_zar,
            "usd_zar": usd_zar,
            "diff": diff,
            "gbp_zar_sa": format_sa_decimal(gbp_zar, 2),
            "usd_zar_sa": format_sa_decimal(usd_zar, 2),
            "diff_sa": format_sa_decimal(diff, 2),
        }

    raise ValueError(f"Unsupported task_id '{task_id}' in {NODE_ID}")


@register_node_generator(NODE_ID)
class ExchangeRatesGenerator(QuestionGenerator):
    """Atomic micro-generator for gr9_fin_005 matching blueprints/gr9_fin_005/spec.json."""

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
        ledger = _sanitize_ledger(ledger)

        twin_params = _sample_task_params(task_id, make_rng(NODE_ID, cognitive_level, seed, salt=757))
        twin_prompt, twin_target, twin_steps, _ = render_spec_templates(task, twin_params)
        for retry in range(1, 50):
            if twin_params != params and twin_prompt != prompt_sa and twin_target != target_list:
                break
            twin_params = _sample_task_params(task_id, make_rng(NODE_ID, cognitive_level, seed, salt=757 + retry))
            twin_prompt, twin_target, twin_steps, _ = render_spec_templates(task, twin_params)

        misconceptions: dict[str, str] = {}
        correct_str = target_list[0]

        if task_id == "fx_direct_quote_foreign_to_zar":
            fa, rate = params["foreign_amt"], params["rate"]
            w_div = format_sa_decimal(round_half_up_2(dec(fa) / dec(rate)), 2)
            w_add = format_sa_decimal(round_half_up_2(dec(fa) + dec(rate)), 2)
            w_10x = format_sa_decimal(round_half_up_2(dec(fa) * dec(rate) * dec(10)), 2)
            mc_options, correct_opt = build_mc_options(
                correct_str, [w_div, w_add, w_10x], rng, wrap_math=True
            )
            misconceptions[w_div] = (
                "Check which side has the '1'! Because you are converting FROM the 1-unit side to the other currency, multiply by the exchange rate."
            )
            misconceptions[w_add] = "Currency conversion multiplies by the exchange rate, never adds."
            twin_faded = r"$\text{Amount in Rands} = \square$"
            twin_ans = twin_target[0]
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex="Since you are converting from the $1$-unit side to Rands, should you multiply or divide by the rate?",
                    expected_sub_answer_exprs=[params["rate_sa"]],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=f"Multiply ${fa} \\times {params['rate_sa']}$ to find the Rand amount.",
                    expected_sub_answer_exprs=[correct_str],
                ),
            ]

        elif task_id == "fx_inverse_quote_zar_to_foreign":
            za, r_usd = params["zar_amt"], params["rate_usd"]
            w_div = format_sa_decimal(round_half_up_2(dec(za) / dec(r_usd)), 2)
            w_10x = format_sa_decimal(round_half_up_2(dec(za) * dec(r_usd) * dec(10)), 2)
            w_div10 = format_sa_decimal(round_half_up_2(dec(za) * dec(r_usd) / dec(10)), 2)
            mc_options, correct_opt = build_mc_options(
                correct_str, [w_div, w_10x, w_div10], rng, wrap_math=True
            )
            misconceptions[w_div] = (
                "Check which side has the '1'! Because you are converting FROM the 1-unit side to the other currency, multiply by the exchange rate."
            )
            misconceptions[w_10x] = f"Check the decimal place on ${params['rate_sa']}$ when multiplying."
            twin_faded = r"$\text{Dollars} = \square$"
            twin_ans = twin_target[0]
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex="You are starting from the $\\text{R}1,00$ side, so multiply the Rand amount by the Dollar rate.",
                    expected_sub_answer_exprs=[params["rate_sa"]],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=f"Calculate ${za} \\times {params['rate_sa']}$ and round to two decimal places.",
                    expected_sub_answer_exprs=[correct_str],
                ),
            ]

        elif task_id == "fx_direct_quote_zar_to_foreign_divide":
            za, rate = params["zar_amt"], params["rate"]
            w_mul = format_sa_decimal(round_half_up_2(dec(za) * dec(rate)), 2)
            w_sub = format_sa_decimal(round_half_up_2(dec(za) - dec(rate)), 2)
            w_half = format_sa_decimal(round_half_up_2(dec(za) / (dec(rate) * dec(2))), 2)
            mc_options, correct_opt = build_mc_options(
                correct_str, [w_mul, w_sub, w_half], rng, wrap_math=True
            )
            misconceptions[w_mul] = (
                "Check the direction of your conversion! When converting towards the currency marked '1' (like R1 or $1), you must divide by the exchange rate, not multiply."
            )
            misconceptions[w_sub] = "Convert Rands to foreign currency by dividing by the exchange rate, not subtracting."
            twin_faded = rf"$\text{{Amount in {twin_params['currency']}}} = \square$"
            twin_ans = twin_target[0]
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"You are converting towards the $1$-unit foreign currency side. Divide by ${params['rate_sa']}$.",
                    expected_sub_answer_exprs=[params["rate_sa"]],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=f"Compute $\\dfrac{{{za}}}{{{params['rate_sa']}}}$ rounded to two decimal places.",
                    expected_sub_answer_exprs=[correct_str],
                ),
            ]

        elif task_id == "fx_inverse_quote_foreign_to_zar_divide":
            ua, r_usd = params["usd_amt"], params["rate_usd"]
            w_mul = format_sa_decimal(round_half_up_2(dec(ua) * dec(r_usd)), 2)
            w_10x = format_sa_decimal(round_half_up_2((dec(ua) / dec(r_usd)) / dec(10)), 2)
            w_plus = format_sa_decimal(round_half_up_2((dec(ua) / dec(r_usd)) + dec(100)), 2)
            mc_options, correct_opt = build_mc_options(
                correct_str, [w_mul, w_10x, w_plus], rng, wrap_math=True
            )
            misconceptions[w_mul] = (
                "Check the direction of your conversion! When converting towards the currency marked '1' (like R1 or $1), you must divide by the exchange rate, not multiply."
            )
            misconceptions[w_10x] = f"Check the decimal comma when dividing by ${params['rate_sa']}$."
            twin_faded = r"$\text{Price in Rands} = \square$"
            twin_ans = twin_target[0]
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex="Since you are converting towards $\\text{R}1,00$, divide the Dollar price by the exchange rate.",
                    expected_sub_answer_exprs=[params["rate_sa"]],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=f"Calculate $\\dfrac{{{ua}}}{{{params['rate_sa']}}}$ and round to two decimal places.",
                    expected_sub_answer_exprs=[correct_str],
                ),
            ]

        elif task_id == "fx_compare_two_foreign_prices_in_zar":
            gp, up = params["gbp_price"], params["usd_price"]
            w_raw_diff = format_sa_decimal(abs(gp - up), 2)
            w_sum = format_sa_decimal(round_half_up_2(dec(params["gbp_zar"]) + dec(params["usd_zar"])), 2)
            w_gbp_only = params["gbp_zar_sa"]
            w_usd_only = params["usd_zar_sa"]
            mc_options, correct_opt = build_mc_options(
                correct_str, [w_raw_diff, w_sum, w_gbp_only, w_usd_only], rng, wrap_math=True
            )
            misconceptions[w_raw_diff] = (
                "You cannot subtract Pounds and Dollars directly! Convert both foreign prices into South African Rands first before finding the difference."
            )
            misconceptions[w_sum] = (
                "The question asks for the price difference between the two options, not the combined sum."
            )
            twin_faded = r"$\text{Difference} = \square$"
            twin_ans = twin_target[0]
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"First convert the UK price into Rands: ${gp} \\times {params['gbp_rate_sa']}$.",
                    expected_sub_answer_exprs=[params["gbp_zar_sa"]],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=f"Also convert the USA price into Rands (${up} \\times {params['usd_rate_sa']}$) and find the positive difference.",
                    expected_sub_answer_exprs=[correct_str],
                ),
            ]
        else:
            raise ValueError(f"Unhandled task_id '{task_id}'")

        # Sanitize misconception values too so zero bare '$' currency slips into Gate 3
        clean_misc = {k: v.replace("$1", "USD 1") for k, v in misconceptions.items()}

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
            misconception_diagnostics=clean_misc,
            socratic_steps=socratic_steps,
            format_caps_thousands=True,
        )
