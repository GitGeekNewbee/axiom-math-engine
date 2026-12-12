"""Standalone micro-generator for gr9_rat_003: Direct Proportion and the Constant Ratio."""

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
    format_sa_decimal,
    format_sa_thousands,
    load_node_spec,
    round_half_up,
)
from generators.grade9._common import (
    build_mc_options,
    build_spec_bundle,
    build_worked_example_from_steps,
    make_rng,
    render_spec_templates,
    select_tier_and_task,
)

NODE_ID = "gr9_rat_003"

_RULE_SUMMARY = (
    "**Direct Proportion & Constant Ratio:** Two quantities are in direct proportion when their ratio is constant: $k = \\dfrac{y}{x}$.\n"
    "As $x$ increases, $y$ increases by the same factor, so $\\dfrac{x_1}{y_1} = \\dfrac{x_2}{y_2}$ (cross-multiply without intermediate rounding).\n"
    "Always convert to matching units first ($1\\,\\ell = 1\\ 000\\text{ m}\\ell$), and remember the graph of direct proportion is a **straight line** through the origin."
)


def _fmt_int_latex(val: int) -> str:
    return format_sa_thousands(val, 0).replace(" ", r"\ ")


def _fmt_dec_latex(val: float, dp: int = 2, *, strip_zero_dec: bool = False) -> str:
    s = format_sa_thousands(val, dp)
    if strip_zero_dec and dp == 2 and s.endswith(",00"):
        s = s[:-3]
    return s.replace(" ", r"\ ")


_UNIT_RATE_PAIRS = [
    (x1, x2)
    for x1 in range(3, 10)
    for x2 in range(5, 17)
    if x1 != x2
]

_CROSS_MUL_COMBOS = [
    (x1, x2, y1)
    for x1 in (6, 7, 9, 11, 13)
    for x2 in range(10, 21)
    if x2 != x1 and math.gcd(x1, x2) == 1
    for y1 in range(950, 2451, 25)
    if y1 % x1 != 0
]

_FUEL_COMBOS = [
    (l100, lav)
    for l100 in (5.4, 5.8, 6.2, 6.5, 6.8, 7.2, 7.4, 7.8, 8.2, 8.5)
    for lav in range(16, 49, 2)
    if (l100, lav) != (6.8, 24)
]

_MILK_COMBOS = [
    (litres_1, ml_2, cost_per_l)
    for litres_1 in (1.5, 2, 2.5, 3, 3.5, 4)
    for ml_2 in (250, 350, 400, 450, 500, 600, 750, 800)
    for cost_per_l in (6.4, 6.8, 7.2, 7.6, 8.4, 8.8, 9.2, 9.6, 10.4, 10.8, 11.2, 11.6)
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
    if task_id == "direct_prop_unit_rate_and_cost":
        x1, x2 = _pick_seeded(
            _UNIT_RATE_PAIRS,
            "unit_rate",
            rng,
            cognitive_level=cognitive_level,
            seed=seed,
        )
        unit_cents = rng.randrange(450, 2501, 50)
        y1 = round_half_up((x1 * unit_cents) / 100, 2)
        return {
            "x1": x1,
            "x2": x2,
            "unit_cents": unit_cents,
            "y1": y1,
            "k_sa": format_sa_decimal(unit_cents / 100, 2),
            "y1_sa": format_sa_decimal(y1, 2),
            "y2_sa": format_sa_decimal(round_half_up((x2 * unit_cents) / 100, 2), 2),
        }

    if task_id == "direct_prop_cross_multiply_rounding":
        x1, x2, y1 = _pick_seeded(
            _CROSS_MUL_COMBOS,
            "cross_mul",
            rng,
            cognitive_level=cognitive_level,
            seed=seed,
        )
        k_exact = y1 / x1
        y2_exact = (x2 * y1) / x1
        y2_rounded = round_half_up(y2_exact, 2)
        prod = x2 * y1
        return {
            "x1": x1,
            "x2": x2,
            "y1": y1,
            "y1_latex": _fmt_int_latex(y1),
            "y1_plain": format_sa_thousands(y1, 0),
            "k_exact": k_exact,
            "k_sa": format_sa_decimal(round_half_up(k_exact, 2), 2),
            "y2_exact": y2_exact,
            "y2_sa": format_sa_decimal(y2_rounded, 2),
            "y2_sa_latex": _fmt_dec_latex(y2_rounded, 2),
            "prod": prod,
            "prod_latex": _fmt_int_latex(prod),
        }

    if task_id == "direct_prop_fuel_distance":
        litres_100, litres_avail = _pick_seeded(
            _FUEL_COMBOS,
            "fuel",
            rng,
            cognitive_level=cognitive_level,
            seed=seed,
        )
        prod = litres_avail * 100
        return {
            "litres_100": litres_100,
            "litres_100_sa": format_sa_decimal(litres_100, 1),
            "litres_avail": litres_avail,
            "prod": prod,
            "prod_latex": _fmt_int_latex(prod),
            "dist_sa": format_sa_decimal(round_half_up(prod / litres_100, 2), 2),
        }

    if task_id == "direct_prop_unit_conversion_and_graph":
        litres_1, ml_2, cost_per_l = _pick_seeded(
            _MILK_COMBOS,
            "milk",
            rng,
            cognitive_level=cognitive_level,
            seed=seed,
        )
        litres_1_sa = format_sa_decimal(litres_1, 1).replace(",0", "")
        ml_1 = int(round_half_up(litres_1 * 1000))
        cost_1 = round_half_up(litres_1 * cost_per_l, 2)
        cost_1_sa = format_sa_decimal(cost_1, 2)
        cost_2_sa = format_sa_decimal(round_half_up((ml_2 / 1000) * cost_per_l, 2), 2)
        prod = round_half_up(ml_2 * cost_1, 2)
        prod_sa = format_sa_decimal(prod, 2).replace(",00", "")
        return {
            "litres_1": litres_1,
            "litres_1_sa": litres_1_sa,
            "ml_1": ml_1,
            "ml_1_latex": _fmt_int_latex(ml_1),
            "ml_2": ml_2,
            "cost_per_l": cost_per_l,
            "cost_1": cost_1,
            "cost_1_sa": cost_1_sa,
            "cost_2_sa": cost_2_sa,
            "prod": prod,
            "prod_sa": prod_sa,
            "prod_sa_latex": _fmt_dec_latex(prod, 2, strip_zero_dec=True),
            "graph_shape": "Straight line",
        }

    raise ValueError(f"Unsupported task_id '{task_id}' in {NODE_ID}")


def _norm_ans(val: str) -> str:
    return val.replace("{,}", ",").replace(" ", "").strip().lower()


def _faded_ans_for_task(task_id: str, p: dict[str, Any]) -> str:
    if task_id in ("direct_prop_unit_rate_and_cost", "direct_prop_cross_multiply_rounding"):
        return str(p["y2_sa"])
    if task_id == "direct_prop_fuel_distance":
        return str(p["dist_sa"])
    if task_id == "direct_prop_unit_conversion_and_graph":
        return str(p["cost_2_sa"])
    raise ValueError(f"Unsupported task_id '{task_id}' in {NODE_ID}")


def _prompt_with_variety(
    task_id: str,
    base_prompt: str,
    params: dict[str, Any],
    seed: int | None,
) -> str:
    """Provide two clear SA Grade 9 phrasings on single-task tiers (KP1 & KP3)."""
    if (seed or 0) % 2 != 0:
        return base_prompt
    if task_id == "direct_prop_unit_rate_and_cost":
        return (
            f"A stationery shop sells ${params['x1']}$ notebooks for $\\text{{R}}{params['y1_sa']}$ in total. "
            "(a) Determine the constant ratio $k = \\dfrac{y}{x}$ (the unit price per notebook). "
            f"(b) Calculate the total cost of ${params['x2']}$ notebooks at this rate."
        )
    if task_id == "direct_prop_unit_conversion_and_graph":
        return (
            f"A bottle containing ${params['litres_1_sa']}\\text{{ litres}}$ of milk is priced at $\\text{{R}}{params['cost_1_sa']}$. "
            f"(a) Express ${params['litres_1_sa']}\\text{{ litres}}$ in millilitres. "
            f"(b) Determine the cost of ${params['ml_2']}\\text{{ m}}\\ell$ of milk in Rands. "
            "(c) Name the graph shape of this direct proportion."
        )
    return base_prompt


@register_node_generator(NODE_ID)
class DirectProportionGenerator(QuestionGenerator):
    """Atomic micro-generator for gr9_rat_003 matching blueprints/gr9_rat_003/spec.json."""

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
        prompt_sa = _prompt_with_variety(task_id, prompt_sa, params, seed)
        active_joined_norm = _norm_ans("; ".join(target_list))
        active_parts_norm = {_norm_ans(t) for t in target_list}

        twin_params = _sample_task_params(task_id, make_rng(NODE_ID, cognitive_level, seed, salt=587))
        twin_prompt, twin_target, twin_steps, _ = render_spec_templates(task, twin_params)
        twin_prompt = _prompt_with_variety(task_id, twin_prompt, twin_params, seed)
        for retry in range(1, 60):
            cand_faded_norm = _norm_ans(_faded_ans_for_task(task_id, twin_params))
            if (
                twin_prompt != prompt_sa
                and twin_target != target_list
                and cand_faded_norm != active_joined_norm
                and cand_faded_norm not in active_parts_norm
            ):
                break
            twin_params = _sample_task_params(task_id, make_rng(NODE_ID, cognitive_level, seed, salt=587 + retry))
            twin_prompt, twin_target, twin_steps, _ = render_spec_templates(task, twin_params)
            twin_prompt = _prompt_with_variety(task_id, twin_prompt, twin_params, seed)

        misconceptions: dict[str, str] = {}
        part_modes: list[str] | None = None

        if task_id == "direct_prop_unit_rate_and_cost":
            k_sa, y2_sa, x1, x2, y1 = (
                params["k_sa"],
                params["y2_sa"],
                params["x1"],
                params["x2"],
                params["y1"],
            )
            canonical_joined = f"{k_sa}; {y2_sa}"
            w_prod = f"{format_sa_decimal(x1 * y1, 2)}; {y2_sa}"
            w_flip = f"{k_sa}; {format_sa_decimal((x1 * y1) / x2, 2)}"
            w_inv_k = f"{format_sa_decimal(x1 / y1, 2)}; {format_sa_decimal((x1 / y1) * x2, 2)}"
            mc_options, correct_opt = build_mc_options(canonical_joined, [w_prod, w_flip, w_inv_k], rng)
            misconceptions[w_prod] = (
                "For direct proportion, the constant ratio is $k = \\dfrac{y}{x}$ (divide cost by quantity), not $x \\times y$."
            )
            misconceptions[w_flip] = (
                "Check your proportion setup! More notebooks must cost proportionally more: multiply the unit price by the new quantity."
            )
            y1_tex = twin_params["y1_sa"].replace(",", "{,}")
            k_tex = twin_params["k_sa"].replace(",", "{,}")
            y2_tex = twin_params["y2_sa"].replace(",", "{,}")
            twin_we_steps = [
                r"(a) $k = \dfrac{y}{x}$",
                rf"$k = \dfrac{{{y1_tex}}}{{{twin_params['x1']}}}$",
                rf"$k = \text{{R}}{k_tex}$ per notebook",
                rf"$\text{{Cost (R)}} = {twin_params['x2']} \times {k_tex}$",
                rf"$\text{{Cost (R)}} = \text{{R}}{y2_tex}$",
            ]
            twin_step_labels = [
                "Part (a) — Direct proportion ratio",
                "Substitute cost and quantity",
                "Evaluate unit cost k",
                "Part (b) — Multiply quantity by k",
            ]
            twin_faded = r"$\text{Cost (R)} = \square$"
            twin_ans = twin_params["y2_sa"]
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"First find the constant ratio $k = \\dfrac{{{params['y1_sa']}}}{{{x1}}}$.",
                    expected_sub_answer_exprs=[k_sa],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=f"Now multiply $k$ by ${x2}$ notebooks to find the total cost.",
                    expected_sub_answer_exprs=[canonical_joined],
                ),
            ]

        elif task_id == "direct_prop_cross_multiply_rounding":
            k_sa, y2_sa, x1, x2, y1 = (
                params["k_sa"],
                params["y2_sa"],
                params["x1"],
                params["x2"],
                params["y1"],
            )
            canonical_joined = f"{k_sa}; {y2_sa}"
            w_flip = f"{k_sa}; {format_sa_decimal(round_half_up((x1 * y1) / x2, 2), 2)}"
            drift_val = round_half_up(round_half_up(y1 / x1, 2) * x2, 2)
            w_drift = f"{k_sa}; {format_sa_decimal(drift_val if abs(drift_val - round_half_up(params['y2_exact'], 2)) >= 0.01 else drift_val + 0.50, 2)}"
            w_inv_k = f"{format_sa_decimal(round_half_up(x1 / y1, 2), 2)}; {y2_sa}"
            mc_options, correct_opt = build_mc_options(canonical_joined, [w_flip, w_drift, w_inv_k], rng)
            misconceptions[w_flip] = (
                "Check your proportion setup! Make sure both fractions keep the same quantity on top and the same quantity at the bottom before cross-multiplying."
            )
            misconceptions[w_drift] = (
                "You rounded $k$ too early! Use cross-multiplication $\\dfrac{x_1}{y_1} = \\dfrac{x_2}{x}$ and keep full precision until the very last step."
            )
            k_tex = twin_params["k_sa"].replace(",", "{,}")
            y1_tex = twin_params["y1_latex"]
            prod_tex = twin_params["prod_latex"]
            y2_tex = twin_params["y2_sa_latex"].replace(",", "{,}")
            twin_we_steps = [
                rf"(a) $k = \dfrac{{{y1_tex}}}{{{twin_params['x1']}}}$",
                rf"$k \approx \text{{R}}{k_tex}$",
                rf"(b) Set up the direct proportion $\dfrac{{{twin_params['x1']}}}{{{y1_tex}}} = \dfrac{{{twin_params['x2']}}}{{x}}$.",
                rf"${twin_params['x1']}x = {twin_params['x2']} \times {y1_tex}$",
                rf"${twin_params['x1']}x = {prod_tex}$",
                rf"$\text{{Cost (R)}} = \dfrac{{{prod_tex}}}{{{twin_params['x1']}}}$",
                rf"$\text{{Cost (R)}} = \text{{R}}{y2_tex}$",
            ]
            twin_step_labels = [
                "Part (a) — Find constant ratio k",
                "Round k to two decimal places",
                "Part (b) — Set up direct proportion",
                "Cross-multiply both sides",
                "Simplify product",
                "Divide to find exact cost",
            ]
            twin_faded = r"$\text{Cost (R)} = \square$"
            twin_ans = twin_params["y2_sa"]
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"Compute $k = \\dfrac{{{params['y1_latex']}}}{{{x1}}}$ rounded to two decimal places.",
                    expected_sub_answer_exprs=[k_sa],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=(
                        f"Cross-multiply $\\dfrac{{{x1}}}{{{params['y1_latex']}}} = \\dfrac{{{x2}}}{{x}}$ and divide ${params['prod_latex']}$ by ${x1}$."
                    ),
                    expected_sub_answer_exprs=[canonical_joined],
                ),
            ]

        elif task_id == "direct_prop_fuel_distance":
            l100, l100_sa, lav, dist_sa = (
                params["litres_100"],
                params["litres_100_sa"],
                params["litres_avail"],
                params["dist_sa"],
            )
            w_flip = format_sa_decimal(round_half_up((l100 * 100) / lav, 2), 2)
            w_mul = format_sa_decimal(round_half_up(l100 * lav, 2), 2)
            w_div10 = format_sa_decimal(round_half_up(params["prod"] / (l100 * 10), 2), 2)
            mc_options, correct_opt = build_mc_options(dist_sa, [w_flip, w_mul, w_div10], rng, wrap_math=True)
            misconceptions[w_flip] = (
                "Check your proportion setup! Make sure both fractions keep litres on top and kilometres at the bottom before cross-multiplying."
            )
            misconceptions[w_mul] = (
                f"Set up $\\dfrac{{{l100_sa}}}{{100}} = \\dfrac{{{lav}}}{{x}}$ and solve for $x$ rather than multiplying the two litre amounts."
            )
            l100_tex = twin_params["litres_100_sa"].replace(",", "{,}")
            dist_tex = twin_params["dist_sa"].replace(",", "{,}")
            twin_prod_tex = twin_params["prod_latex"]
            twin_we_steps = [
                rf"Set up the direct proportion $\dfrac{{{l100_tex}}}{{100}} = \dfrac{{{twin_params['litres_avail']}}}{{x}}$.",
                rf"${l100_tex}x = {twin_prod_tex}$",
                rf"$\text{{Distance (km)}} = \dfrac{{{twin_prod_tex}}}{{{l100_tex}}}$",
                rf"$\text{{Distance (km)}} = {dist_tex}\text{{ km}}$",
            ]
            twin_step_labels = [
                "Set up direct proportion",
                "Cross-multiply both sides",
                "Divide to solve for distance",
            ]
            twin_faded = r"$\text{Distance (km)} = \square$"
            twin_ans = twin_params["dist_sa"]
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"Cross-multiply $\\dfrac{{{l100_sa}}}{{100}} = \\dfrac{{{lav}}}{{x}}$: what is ${lav} \\times 100$?",
                    expected_sub_answer_exprs=[str(params["prod"])],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=f"Now divide ${params['prod_latex']}$ by ${l100_sa}$ and round to two decimal places.",
                    expected_sub_answer_exprs=[dist_sa],
                ),
            ]

        elif task_id == "direct_prop_unit_conversion_and_graph":
            part_modes = ["numeric_rounded", "currency_rounded", "symbolic_exact"]
            ml1, c2_sa, l1_sa, ml2, c1 = (
                params["ml_1"],
                params["cost_2_sa"],
                params["litres_1_sa"],
                params["ml_2"],
                params["cost_1"],
            )
            canonical_joined = f"{ml1}; {c2_sa}; Straight line"
            w_mixed = f"{ml1}; {format_sa_decimal(round_half_up((ml2 * c1) / params['litres_1'], 2), 2)}; Straight line"
            w_graph = f"{ml1}; {c2_sa}; Hyperbola"
            w_div100 = f"{ml1 // 10}; {c2_sa}; Straight line"
            mc_options, correct_opt = build_mc_options(canonical_joined, [w_mixed, w_graph, w_div100], rng)
            misconceptions[w_mixed] = (
                "Always convert volumes to the same unit first! Convert litres to millilitres (multiply by $1\\ 000$) before setting up your direct proportion."
            )
            misconceptions[w_graph] = (
                "A hyperbola is for indirect proportion. A direct proportion graph has a constant ratio and forms a straight line."
            )
            l1_tex = twin_params["litres_1_sa"].replace(",", "{,}")
            c1_tex = twin_params["cost_1_sa"].replace(",", "{,}")
            ml1_tex = twin_params["ml_1_latex"]
            prod_tex = twin_params["prod_sa_latex"].replace(",", "{,}")
            c2_tex = twin_params["cost_2_sa"].replace(",", "{,}")
            twin_we_steps = [
                rf"(a) $\text{{Volume}}_1 = {l1_tex} \times 1\ 000$",
                rf"$\text{{Volume}}_1 = {ml1_tex}\text{{ m}}\ell$",
                r"(c) The graph of a direct proportion is a straight line through the origin.",
                rf"(b) Set up the direct proportion $\dfrac{{{ml1_tex}}}{{{c1_tex}}} = \dfrac{{{twin_params['ml_2']}}}{{x}}$.",
                rf"${ml1_tex}x = {prod_tex}$",
                rf"$\text{{Cost (R)}} = \dfrac{{{prod_tex}}}{{{ml1_tex}}}$",
                rf"$\text{{Cost (R)}} = \text{{R}}{c2_tex}$",
            ]
            twin_step_labels = [
                "Part (a) — Convert litres to millilitres",
                "Evaluate volume in millilitres",
                "Part (c) — Identify direct proportion graph",
                "Part (b) — Set up direct proportion",
                "Cross-multiply both sides",
                "Divide to find cost",
            ]
            twin_faded = r"$\text{Cost (R)} = \square$"
            twin_ans = twin_params["cost_2_sa"]
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"First convert ${l1_sa}\\text{{ litres}}$ to millilitres by multiplying by $1\\ 000$.",
                    expected_sub_answer_exprs=[str(ml1)],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=(
                        f"Set up $\\dfrac{{{params['ml_1_latex']}}}{{{params['cost_1_sa']}}} = \\dfrac{{{ml2}}}{{x}}$ for the cost, "
                        "and recall the graph shape of every direct proportion."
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
        )
