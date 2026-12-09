"""Standalone micro-generator for gr9_rat_001: Dividing and Scaling Quantities in a Given Ratio."""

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
from app.generators.spec_engine import format_sa_decimal, load_node_spec
from generators.grade9._common import (
    build_mc_options,
    build_spec_bundle,
    build_worked_example_from_steps,
    make_rng,
    render_spec_templates,
    select_tier_and_task,
)

NODE_ID = "gr9_rat_001"

_RULE_SUMMARY = (
    "**Dividing & Scaling in a Ratio:**\n"
    "To divide a total in a ratio $a : b$ (or $a : b : c$), add all parts first, divide the total by total parts to find $1$ part, then multiply each ratio part.\n"
    "To **increase** in a ratio, multiply by $\\dfrac{\\text{larger}}{\\text{smaller}}$; to **decrease**, multiply by $\\dfrac{\\text{smaller}}{\\text{larger}}$.\n"
    "To simplify a fraction or mixed-number ratio, convert to improper fractions, multiply by the LCD, and divide by the HCF."
)

_COPRIME_2_7 = [(a, b) for a in range(2, 8) for b in range(2, 8) if a != b and math.gcd(a, b) == 1]
_COPRIME_SCALE_INT = [
    (s, lg) for s in range(2, 8) for lg in range(3, 10) if s < lg and math.gcd(s, lg) == 1
]
_COPRIME_2_9 = [(a, b) for a in range(2, 10) for b in range(2, 10) if a != b and math.gcd(a, b) == 1]
_FRAC_RATIO_COMBOS = [
    (n1, d1, n2, d2)
    for n1 in range(1, 6)
    for d1 in range(2, 7)
    for n2 in range(1, 8)
    for d2 in range(3, 10)
    if math.gcd(n1, d1) == 1
    and math.gcd(n2, d2) == 1
    and d1 != d2
    and n1 < d1
    and n2 < d2
    and n1 * d2 != n2 * d1
]


def _precompute_mixed_ratio_combos() -> list[tuple[int, int, int, int, int, int]]:
    out = []
    for w1 in range(1, 4):
        for n1 in range(1, 4):
            for d1 in (2, 3, 4):
                if n1 >= d1 or math.gcd(n1, d1) != 1:
                    continue
                for w2 in range(1, 5):
                    for n2 in range(1, 4):
                        for d2 in (3, 4, 5, 6):
                            if n2 >= d2 or math.gcd(n2, d2) != 1:
                                continue
                            imp1 = w1 * d1 + n1
                            imp2 = w2 * d2 + n2
                            lcd = math.lcm(d1, d2)
                            raw_a = imp1 * (lcd // d1)
                            raw_b = imp2 * (lcd // d2)
                            hcf = math.gcd(raw_a, raw_b)
                            if hcf > 1 and (raw_a // hcf) != (raw_b // hcf):
                                out.append((w1, n1, d1, w2, n2, d2))
    return out


_MIXED_RATIO_COMBOS = _precompute_mixed_ratio_combos()
_TRAP_SCALE_PAIRS = [
    (s, lg) for s in range(2, 7) for lg in range(3, 8) if s < lg and math.gcd(s, lg) == 1
]


def _sample_task_params(task_id: str, rng: random.Random) -> dict[str, Any]:
    if task_id == "divide_amount_two_part_ratio":
        a, b = rng.choice(_COPRIME_2_7)
        unit_val = rng.randint(5, 25)
        total_parts = a + b
        total = unit_val * total_parts
        return {
            "a": a,
            "b": b,
            "unit_val": unit_val,
            "total_parts": total_parts,
            "total": total,
            "share_1": a * unit_val,
            "share_2": b * unit_val,
        }

    if task_id == "scale_integer_in_ratio":
        direction = rng.choice(["increase", "decrease"])
        small, large = rng.choice(_COPRIME_SCALE_INT)
        k = rng.randint(4, 20)
        original = small * k if direction == "increase" else large * k
        num = large if direction == "increase" else small
        den = small if direction == "increase" else large
        return {
            "direction": direction,
            "small": small,
            "large": large,
            "k": k,
            "original": original,
            "num": num,
            "den": den,
            "ratio_str": f"{small}:{large}",
            "result": (num * original) // den,
        }

    if task_id == "share_three_part_ratio":
        while True:
            a = rng.randint(3, 15)
            b = rng.randint(2, 9)
            c = rng.randint(2, 7)
            total_parts = a + b + c
            if math.gcd(a, b, c) == 1 and a * a != total_parts and b * b != total_parts:
                break
        unit_val = rng.randint(2, 12)
        total = unit_val * total_parts
        return {
            "a": a,
            "b": b,
            "c": c,
            "unit_val": unit_val,
            "total_parts": total_parts,
            "total": total,
            "share_a": a * unit_val,
            "share_b": b * unit_val,
            "share_c": c * unit_val,
        }

    if task_id == "scale_decimal_price_in_ratio":
        direction = rng.choice(["increase", "decrease"])
        r_first, r_second = rng.choice(_COPRIME_2_9)
        price_cents = rng.randrange(850, 4551, 10)
        price_sa = format_sa_decimal(price_cents / 100, 2)
        num = max(r_first, r_second) if direction == "increase" else min(r_first, r_second)
        den = min(r_first, r_second) if direction == "increase" else max(r_first, r_second)
        new_price_sa = format_sa_decimal(round((num * price_cents / 100) / den, 2), 2)
        return {
            "direction": direction,
            "r_first": r_first,
            "r_second": r_second,
            "price_cents": price_cents,
            "price_sa": price_sa,
            "num": num,
            "den": den,
            "new_price_sa": new_price_sa,
        }

    if task_id == "simplify_fraction_ratio":
        n1, d1, n2, d2 = rng.choice(_FRAC_RATIO_COMBOS)
        lcd = math.lcm(d1, d2)
        raw_a = n1 * (lcd // d1)
        raw_b = n2 * (lcd // d2)
        hcf = math.gcd(raw_a, raw_b)
        return {
            "n1": n1,
            "d1": d1,
            "n2": n2,
            "d2": d2,
            "lcd": lcd,
            "raw_a": raw_a,
            "raw_b": raw_b,
            "hcf": hcf,
            "simp_a": raw_a // hcf,
            "simp_b": raw_b // hcf,
        }

    if task_id == "simplify_mixed_number_ratio":
        w1, n1, d1, w2, n2, d2 = rng.choice(_MIXED_RATIO_COMBOS)
        imp1 = w1 * d1 + n1
        imp2 = w2 * d2 + n2
        lcd = math.lcm(d1, d2)
        raw_a = imp1 * (lcd // d1)
        raw_b = imp2 * (lcd // d2)
        hcf = math.gcd(raw_a, raw_b)
        return {
            "w1": w1,
            "n1": n1,
            "d1": d1,
            "w2": w2,
            "n2": n2,
            "d2": d2,
            "imp1": imp1,
            "imp2": imp2,
            "lcd": lcd,
            "raw_a": raw_a,
            "raw_b": raw_b,
            "hcf": hcf,
            "simp_a": raw_a // hcf,
            "simp_b": raw_b // hcf,
        }

    if task_id == "scale_trap_ascending_or_rounded":
        direction = rng.choice(["increase", "decrease"])
        small, large = rng.choice(_TRAP_SCALE_PAIRS)
        den = small if direction == "increase" else large
        num = large if direction == "increase" else small
        valid_vals = [v for v in range(25, 96) if v % den != 0]
        value = rng.choice(valid_vals)
        ratio_str = f"{small}:{large}" if direction == "increase" else f"{large}:{small}"
        result_sa = format_sa_decimal(round((num * value) / den, 2), 2)
        return {
            "direction": direction,
            "small": small,
            "large": large,
            "value": value,
            "num": num,
            "den": den,
            "ratio_str": ratio_str,
            "result_sa": result_sa,
        }

    raise ValueError(f"Unsupported task_id '{task_id}' in {NODE_ID}")


@register_node_generator(NODE_ID)
class RatiosDivideAndScaleGenerator(QuestionGenerator):
    """Atomic micro-generator for gr9_rat_001 matching blueprints/gr9_rat_001/spec.json."""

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

        twin_params = _sample_task_params(task_id, make_rng(NODE_ID, cognitive_level, seed, salt=557))
        for retry in range(1, 15):
            if twin_params != params:
                break
            twin_params = _sample_task_params(task_id, make_rng(NODE_ID, cognitive_level, seed, salt=557 + retry))
        twin_prompt, twin_target, twin_steps, _ = render_spec_templates(task, twin_params)

        misconceptions: dict[str, str] = {}

        if task_id == "divide_amount_two_part_ratio":
            s1, s2, total, a, b, uv = (
                params["share_1"],
                params["share_2"],
                params["total"],
                params["a"],
                params["b"],
                params["unit_val"],
            )
            canonical_joined = f"{s1}; {s2}"
            w1 = f"{round(total / a, 2)}; {round(total / b, 2)}".replace(".", ",")
            w2 = f"{s2}; {s1}"
            w3 = f"{uv}; {total - uv}"
            w4 = f"{s1 + uv}; {max(1, s2 - uv)}"
            mc_options, correct_opt = build_mc_options(canonical_joined, [w1, w2, w3, w4], rng)
            misconceptions[w1] = (
                "Before dividing the total quantity, add all the parts in the ratio together to get the total number of parts. "
                "Always perform a sum-back check to confirm your shares add back up to the original total."
            )
            misconceptions[w2] = "Check the order of the ratio — match the first share to the first ratio number."
            twin_we_steps = twin_steps[:8]
            twin_step_labels = [
                "Add ratio parts",
                "Find total parts",
                "Divide total by total parts",
                "Value of 1 part",
                "Set up first share",
                "Calculate first share",
                "Set up second share",
            ]
            twin_faded = r"$\text{Second share (R)} = \square$"
            twin_ans = str(twin_params["share_2"])
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"First add the ratio parts: what is ${a} + {b}$?",
                    expected_sub_answer_exprs=[str(a + b)],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=(
                        f"Divide $\\text{{R}}{total}$ by ${a + b}$ to get $1$ part, then multiply by ${a}$ and ${b}$."
                    ),
                    expected_sub_answer_exprs=[canonical_joined],
                ),
            ]

        elif task_id == "share_three_part_ratio":
            sa, sb, sc, total, a, b, c, uv = (
                params["share_a"],
                params["share_b"],
                params["share_c"],
                params["total"],
                params["a"],
                params["b"],
                params["c"],
                params["unit_val"],
            )
            canonical_joined = f"{sa}; {sb}; {sc}"
            w1 = f"{total // a}; {total // b}; {total // c}"
            if sc != sa:
                w2 = f"{sc}; {sb}; {sa}"
            elif sb != sa:
                w2 = f"{sb}; {sa}; {sc}"
            else:
                w2 = f"{sa}; {sc}; {sb}"
            w3 = f"{sa + uv}; {sb}; {max(1, sc - uv)}"
            w4 = f"{a * (uv + 1)}; {b * (uv + 1)}; {c * (uv + 1)}"
            w5 = f"{sa + 1}; {sb + 1}; {sc + 1}"
            mc_options, correct_opt = build_mc_options(canonical_joined, [w1, w2, w3, w4, w5], rng)
            if w1 != canonical_joined:
                misconceptions[w1] = (
                    "Before dividing the total quantity, add all three ratio parts together to get the total number of parts."
                )
            if w2 != canonical_joined:
                misconceptions[w2] = "Keep the three shares in the exact order given by the ratio."
            if len(misconceptions) < 2:
                misconceptions[w3] = "Always perform a sum-back check and multiply each ratio part by the exact value of $1$ part."
            twin_we_steps = twin_steps[:10]
            twin_step_labels = [
                "Add ratio parts",
                "Find total parts",
                "Divide total by total parts",
                "Value of 1 part",
                "Set up first share",
                "Calculate first share",
                "Set up second share",
                "Calculate second share",
                "Set up third share",
            ]
            twin_faded = r"$\text{Third share} = \square$"
            twin_ans = str(twin_params["share_c"])
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"Add all three parts of the ratio: what is ${a} + {b} + {c}$?",
                    expected_sub_answer_exprs=[str(a + b + c)],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=(
                        f"Find $1$ part by computing $\\dfrac{{{total}}}{{{a + b + c}}}$, then multiply by ${a}$, ${b}$, and ${c}$."
                    ),
                    expected_sub_answer_exprs=[canonical_joined],
                ),
            ]

        elif task_id in ("scale_integer_in_ratio", "scale_decimal_price_in_ratio", "scale_trap_ascending_or_rounded"):
            num, den = params["num"], params["den"]
            orig = (
                params["original"]
                if task_id == "scale_integer_in_ratio"
                else (params["price_cents"] / 100 if task_id == "scale_decimal_price_in_ratio" else params["value"])
            )
            correct_str = target_list[0]
            inverted_val = round((den / num) * orig, 2)
            inv_str = (
                str(int(round(inverted_val)))
                if task_id == "scale_integer_in_ratio" and abs(inverted_val - round(inverted_val)) < 1e-6
                else format_sa_decimal(inverted_val, 2)
            )
            diff_val = round(orig + (num - den), 2)
            diff_str = str(int(diff_val)) if task_id == "scale_integer_in_ratio" else format_sa_decimal(diff_val, 2)
            plus_one_str = (
                str(int(params["result"]) + den)
                if task_id == "scale_integer_in_ratio"
                else format_sa_decimal(round((num * orig) / den + 1.0, 2), 2)
            )
            extra_d1 = (
                str(int(params["result"]) + num)
                if task_id == "scale_integer_in_ratio"
                else format_sa_decimal(round((num * orig) / den + 2.0, 2), 2)
            )
            extra_d2 = (
                str(int(params["result"]) + num + den)
                if task_id == "scale_integer_in_ratio"
                else format_sa_decimal(round(max(0.5, (num * orig) / den - 1.0), 2), 2)
            )
            mc_options, correct_opt = build_mc_options(
                correct_str, [inv_str, diff_str, plus_one_str, extra_d1, extra_d2], rng, wrap_math=True
            )
            misconceptions[inv_str] = (
                "Check whether the question asked for an increase or a decrease! "
                "To increase, put the larger number on top (Large / Small). To decrease, put the smaller number on top (Small / Large)."
            )
            misconceptions[diff_str] = (
                "Scaling in a ratio uses multiplication by a fraction, not adding or subtracting the ratio numbers."
            )
            if task_id == "scale_decimal_price_in_ratio":
                price_tex = twin_params["price_sa"].replace(",", "{,}")
                new_price_tex = twin_params["new_price_sa"].replace(",", "{,}")
                twin_we_steps = [
                    twin_steps[0],
                    rf"$\text{{New price (R)}} = \dfrac{{{twin_params['num']}}}{{{twin_params['den']}}} \times {price_tex}$",
                    rf"$\text{{New price (R)}} = \text{{R}}{new_price_tex}$",
                ]
                twin_faded = r"$\text{New price (R)} = \square$"
            elif task_id == "scale_trap_ascending_or_rounded":
                res_tex = twin_params["result_sa"].replace(",", "{,}")
                twin_we_steps = [
                    twin_steps[0],
                    twin_steps[1],
                    rf"$\text{{New value}} = {res_tex}$",
                ]
                twin_faded = r"$\text{New value} = \square$"
            else:
                twin_we_steps = twin_steps
                twin_faded = r"$\text{New value} = \square$"
            twin_step_labels = [
                "Choose ratio fraction",
                "Multiply by ratio fraction",
            ]
            twin_ans = twin_target[0]
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=(
                        f"To {params['direction']} the value, should the numerator be larger or smaller than the denominator?"
                    ),
                    expected_sub_answer_exprs=[f"{num}/{den}"],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=f"Now multiply $\\dfrac{{{num}}}{{{den}}}$ by the starting value to get the scaled result.",
                    expected_sub_answer_exprs=[correct_str],
                ),
            ]

        elif task_id in ("simplify_fraction_ratio", "simplify_mixed_number_ratio"):
            sa, sb = params["simp_a"], params["simp_b"]
            raw_a, raw_b, lcd, hcf = params["raw_a"], params["raw_b"], params["lcd"], params["hcf"]
            correct_str = f"{sa}:{sb}"
            unreduced = f"{raw_a}:{raw_b}" if hcf > 1 else f"{sa * 2}:{sb * 2}"
            swapped = f"{sb}:{sa}"
            alt_bad = f"{sa + 1}:{sb}"
            alt_bad2 = f"{sa}:{sb + 1}"
            mc_options, correct_opt = build_mc_options(
                correct_str, [unreduced, swapped, alt_bad, alt_bad2], rng, wrap_math=True
            )
            misconceptions[unreduced] = (
                "You cleared the fractions correctly using the LCD, but your ratio is not yet in simplest form! "
                "Divide both numbers by their HCF to reduce the ratio completely."
            )
            misconceptions[swapped] = (
                "Keep the two sides of the ratio in the same left-to-right order as the original question."
            )
            twin_we_steps = twin_steps
            twin_step_labels = (
                ["Find the LCD", "Clear fractions with LCD", "Divide by the HCF"]
                if task_id == "simplify_fraction_ratio"
                else ["Convert to improper fractions", "Clear fractions with LCD", "Divide by the HCF"]
            )
            twin_faded = r"$\text{Simplified ratio} = \square$"
            twin_ans = twin_target[0]
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"Find the LCD of the denominators (${params['d1']}$ and ${params['d2']}$) to clear the fractions.",
                    expected_sub_answer_exprs=[str(lcd)],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=(
                        f"Multiply both sides by ${lcd}$ to get ${raw_a} : {raw_b}$, then divide by their HCF (${hcf}$)."
                    ),
                    expected_sub_answer_exprs=[correct_str],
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
