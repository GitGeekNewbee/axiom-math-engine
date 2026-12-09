"""Standalone micro-generator for gr9_int_001: Integer Operations and Order of Operations (BODMAS)."""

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
    select_tier_and_task,
)

NODE_ID = "gr9_int_001"

_RULE_SUMMARY = (
    "**Integer Operations & BODMAS:** Always follow Brackets, Orders (exponents), Division & Multiplication (left to right), then Addition & Subtraction.\n"
    "Adding two negatives stays negative: $(-a) + (-b) = -(a + b)$. Subtracting a negative uses KCC: $a - (-b) = a + b$.\n"
    "When multiplying or dividing: same signs give $+$, different signs give $-$. Never add before multiplying in $a + b(m - n)^2$."
)


def _sample_task_params(task_id: str, rng: random.Random) -> dict[str, Any]:
    if task_id == "int_add_subtract_or_mul_div_two_terms":
        a = rng.randint(2, 24)
        b = rng.randint(2, 12)
        op = rng.choice(["add_two_neg", "sub_neg", "mul_two_neg", "div_diff_sign"])
        div_num = a * b
        if op == "add_two_neg":
            expr_latex = f"(-{a}) + (-{b})"
            kcc_step = expr_latex
            result = -(a + b)
        elif op == "sub_neg":
            expr_latex = f"{a} - (-{b})"
            kcc_step = f"{a} + {b}"
            result = a + b
        elif op == "mul_two_neg":
            expr_latex = rf"(-{a}) \times (-{b})"
            kcc_step = expr_latex
            result = a * b
        else:
            expr_latex = rf"-{div_num} \div {b}"
            kcc_step = expr_latex
            result = -a
        return {
            "a": a,
            "b": b,
            "op": op,
            "div_num": div_num,
            "expr_latex": expr_latex,
            "kcc_step": kcc_step,
            "result": result,
        }

    if task_id == "int_implicit_bracket_product":
        a = rng.randint(-15, -3)
        b = rng.randint(2, 12)
        c = rng.randint(14, 25)
        return {"a": a, "b": b, "c": c, "diff": b - c, "result": a * (b - c)}

    if task_id == "bodmas_mul_div_add_sub_chain":
        a = rng.randint(2, 9)
        b = rng.randint(2, 8)
        c = rng.randint(2, 9)
        d = rng.randint(2, 6)
        return {
            "a": a,
            "b": b,
            "c": c,
            "d": d,
            "div_num": c * d,
            "p1": -a * b,
            "p2": -d,
            "result": -a * b - d,
        }

    if task_id == "bodmas_kcc_and_division":
        a = rng.randint(3, 12)
        b = rng.randint(4, 15)
        d = rng.randint(2, 6)
        q = rng.randint(2, 6)
        while (a, b, d, q) == (3, 10, 2, 2):
            a = rng.randint(3, 12)
        return {
            "a": a,
            "b": b,
            "d": d,
            "q": q,
            "c": d * q,
            "sum_ab": a + b,
            "result": a + b - q,
        }

    if task_id == "bodmas_add_before_mul_and_power_trap":
        a = rng.randint(3, 12)
        b = rng.randint(2, 5)
        m = rng.randint(7, 12)
        n = rng.randint(2, 5)
        while (a, b, m, n) == (4, 2, 9, 3):
            a = rng.randint(3, 12)
        diff = m - n
        sq = diff**2
        prod = b * sq
        return {
            "a": a,
            "b": b,
            "m": m,
            "n": n,
            "diff": diff,
            "sq": sq,
            "prod": prod,
            "result": a + prod,
        }

    if task_id == "bodmas_three_bracket_negative_terms":
        k1 = rng.randint(4, 12)
        k2 = rng.randint(2, 8)
        k3 = rng.randint(2, 6)
        b1 = rng.randint(-8, -2)
        b2 = rng.randint(-9, -3)
        b3 = rng.randint(-7, -2)
        t1 = k1 * b1
        t2 = -k2 * b2
        t3 = -k3 * b3
        return {
            "k1": k1,
            "k2": k2,
            "k3": k3,
            "b1": b1,
            "b2": b2,
            "b3": b3,
            "t1": t1,
            "t2": t2,
            "t3": t3,
            "result": t1 + t2 + t3,
        }

    raise ValueError(f"Unsupported task_id '{task_id}' in {NODE_ID}")


def _format_sa_int_latex(value: int) -> str:
    """Format integers with |value| >= 1 000 using SA CAPS space thousands separators (\\ )."""
    sign = "-" if value < 0 else ""
    mag = abs(int(value))
    if mag < 1000:
        return f"{sign}{mag}"
    return f"{sign}{mag:,}".replace(",", r"\ ")


def _unique_int_distractors(target: int, candidates: list[int]) -> list[str]:
    out: list[str] = []
    seen = {target}
    for c in candidates:
        if c not in seen:
            seen.add(c)
            out.append(_format_sa_int_latex(c))
    step = 1
    while len(out) < 3:
        for cand in (target + step, target - step):
            if cand not in seen:
                seen.add(cand)
                out.append(_format_sa_int_latex(cand))
                if len(out) == 3:
                    break
        step += 1
    return out


def _build_two_term_steps(params: dict[str, Any]) -> list[str]:
    a, b, op, expr_latex, res = (
        params["a"],
        params["b"],
        params["op"],
        params["expr_latex"],
        params["result"],
    )
    if op == "sub_neg":
        return [
            "Apply Keep-Change-Change (KCC) when subtracting a negative:",
            f"${expr_latex} = {a} + {b}$",
            f"${a} + {b} = {res}$",
        ]
    if op == "add_two_neg":
        return [
            "Adding two negative numbers stays negative: add magnitudes and keep the minus sign.",
            f"${expr_latex} = {res}$",
        ]
    if op == "mul_two_neg":
        return [
            "Same-sign multiplication gives a positive product: $(-) \\times (-) = (+)$.",
            f"${expr_latex} = {res}$",
        ]
    return [
        "Different-sign division gives a negative quotient: $(-) \\div (+) = (-)$.",
        f"${expr_latex} = {res}$",
    ]


@register_node_generator(NODE_ID)
class IntegerBodmasGenerator(QuestionGenerator):
    """Atomic micro-generator for gr9_int_001 matching blueprints/gr9_int_001/spec.json."""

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
        if task_id == "int_add_subtract_or_mul_div_two_terms":
            steps_sa = _build_two_term_steps(params)
        res = int(params["result"])

        twin_params = _sample_task_params(task_id, make_rng(NODE_ID, cognitive_level, seed, salt=613))
        twin_prompt, twin_target, twin_steps, _ = render_spec_templates(task, twin_params)
        for retry in range(1, 50):
            if twin_prompt != prompt_sa and int(twin_params["result"]) != res:
                break
            twin_params = _sample_task_params(task_id, make_rng(NODE_ID, cognitive_level, seed, salt=613 + retry))
            twin_prompt, twin_target, twin_steps, _ = render_spec_templates(task, twin_params)
        if task_id == "int_add_subtract_or_mul_div_two_terms":
            twin_steps = _build_two_term_steps(twin_params)

        misconceptions: dict[str, str] = {}

        if task_id == "int_add_subtract_or_mul_div_two_terms":
            a, b, op = params["a"], params["b"], params["op"]
            if op == "add_two_neg":
                d_cands = [a + b, -(a - b), a - b]
                misconceptions[str(a + b)] = (
                    "Be careful: 'two negatives make a positive' only applies to multiplication or division (or subtracting a negative)! "
                    "When adding two negative numbers, the answer stays negative."
                )
                alt_trap = -(a - b) if -(a - b) != res and -(a - b) != a + b else res - 2
                misconceptions[str(alt_trap)] = "When adding two negatives, add their magnitudes and keep the negative sign."
            elif op == "sub_neg":
                d_cands = [a - b, -(a + b), b - a]
                misconceptions[str(a - b)] = "Apply KCC to subtracting a negative: $a - (-b) = a + b$."
                misconceptions[str(-(a + b))] = "Subtracting a negative turns into adding a positive, so the result is positive."
            elif op == "mul_two_neg":
                d_cands = [-(a * b), -(a + b), a + b]
                misconceptions[str(-(a * b))] = "Same signs give a positive product: $(-a) \\times (-b) = +ab$."
                misconceptions[str(-(a + b))] = "Check the operation sign: this is multiplication, not addition."
            else:
                d_cands = [a, -b, a + b]
                misconceptions[str(a)] = "Different signs in division always give a negative quotient: $(-) \\div (+) = (-)$."
                misconceptions[str(a + b)] = "Divide the magnitude by the divisor and apply the negative sign."
            mc_options, correct_opt = build_mc_options(_format_sa_int_latex(res), _unique_int_distractors(res, d_cands), rng, wrap_math=True)
            twin_faded = f"${twin_params['expr_latex']} = \\square$"
            twin_ans = str(twin_params["result"])
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex="Decide whether the final sign is positive or negative before computing the magnitude.",
                    expected_sub_answer_exprs=[str(res)],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex="Combine the sign and magnitude to write the simplified integer.",
                    expected_sub_answer_exprs=[str(res)],
                ),
            ]

        elif task_id == "int_implicit_bracket_product":
            a, b, c, diff = params["a"], params["b"], params["c"], params["diff"]
            wrong_neg = -res
            wrong_add = a + diff
            d_cands = [wrong_neg, wrong_add, a * b - c]
            mc_options, correct_opt = build_mc_options(_format_sa_int_latex(res), _unique_int_distractors(res, d_cands), rng, wrap_math=True)
            misconceptions[str(wrong_neg)] = (
                "Multiplying two negative integers gives a positive result: $(-) \\times (-) = (+)$."
            )
            misconceptions[str(a * b - c)] = (
                "Work inside the bracket first before multiplying, or multiply both terms by the negative outside."
            )
            twin_faded = f"${twin_params['a']}({twin_params['b']} - {twin_params['c']}) = \\square$"
            twin_ans = str(twin_params["result"])
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"Evaluate inside the bracket first: what is ${b} - {c}$?",
                    expected_sub_answer_exprs=[str(diff)],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=f"Now multiply ${a} \\times ({diff})$ (same signs give positive).",
                    expected_sub_answer_exprs=[str(res)],
                ),
            ]

        elif task_id == "bodmas_mul_div_add_sub_chain":
            a, b, c, d, p1, p2 = params["a"], params["b"], params["c"], params["d"], params["p1"], params["p2"]
            wrong_pos = -res
            wrong_sub = p1 - p2
            d_cands = [wrong_pos, wrong_sub, p1 + d]
            mc_options, correct_opt = build_mc_options(_format_sa_int_latex(res), _unique_int_distractors(res, d_cands), rng, wrap_math=True)
            misconceptions[str(wrong_pos)] = "Adding two negative results stays negative — do not switch the sign to positive."
            misconceptions[str(wrong_sub)] = (
                f"Check the sign of $(-{params['div_num']}) \\div {c}$: negative divided by positive is negative (${p2}$)."
            )
            twin_faded = (
                f"$-{twin_params['a']} \\times {twin_params['b']} + (-{twin_params['div_num']}) \\div {twin_params['c']} = \\square$"
            )
            twin_ans = str(twin_params["result"])
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"Do the multiplication first: what is $-{a} \\times {b}$?",
                    expected_sub_answer_exprs=[str(p1)],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=f"Now evaluate $(-{params['div_num']}) \\div {c} = {p2}$ and add ${p1} + ({p2})$.",
                    expected_sub_answer_exprs=[str(res)],
                ),
            ]

        elif task_id == "bodmas_kcc_and_division":
            a, b, d, q, c, sum_ab = params["a"], params["b"], params["d"], params["q"], params["c"], params["sum_ab"]
            wrong_add_q = sum_ab + q
            wrong_no_kcc = a - b - q
            d_cands = [wrong_add_q, wrong_no_kcc, a + b + d]
            mc_options, correct_opt = build_mc_options(_format_sa_int_latex(res), _unique_int_distractors(res, d_cands), rng, wrap_math=True)
            misconceptions[str(wrong_add_q)] = (
                f"Check the division sign: ${c} \\div (-{d}) = -{q}$, so you subtract ${q}$ rather than adding it."
            )
            misconceptions[str(wrong_no_kcc)] = (
                f"Remember KCC on ${a} - (-{b})$: subtracting a negative turns into ${a} + {b}$."
            )
            twin_faded = (
                f"${twin_params['a']} - (-{twin_params['b']}) + {twin_params['c']} \\div (-{twin_params['d']}) = \\square$"
            )
            twin_ans = str(twin_params["result"])
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"Divide first: what is ${c} \\div (-{d})$?",
                    expected_sub_answer_exprs=[str(-q)],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=f"Apply KCC to ${a} - (-{b}) = {sum_ab}$, then combine with $-{q}$.",
                    expected_sub_answer_exprs=[str(res)],
                ),
            ]

        elif task_id == "bodmas_add_before_mul_and_power_trap":
            a, b, m, n, diff, sq, prod = (
                params["a"],
                params["b"],
                params["m"],
                params["n"],
                params["diff"],
                params["sq"],
                params["prod"],
            )
            trap_add_first = (a + b) * sq
            trap_mul_before_pow = a + (b * diff) ** 2
            d_cands = [trap_add_first, trap_mul_before_pow, a + b * diff]
            mc_options, correct_opt = build_mc_options(_format_sa_int_latex(res), _unique_int_distractors(res, d_cands), rng, wrap_math=True)
            misconceptions[str(trap_add_first)] = (
                "Check BODMAS! Never add $a + b$ before multiplying $b$ by the squared bracket. "
                "Calculate the bracket and exponent first, multiply by $b$, and only add $a$ at the very end."
            )
            misconceptions[str(trap_mul_before_pow)] = (
                f"Apply the exponent before multiplying by ${b}$: square $({diff})^2 = {sq}$ first, then multiply by ${b}$."
            )
            twin_faded = (
                f"${twin_params['a']} + {twin_params['b']}({twin_params['m']} - {twin_params['n']})^2 = \\square$"
            )
            twin_ans = str(twin_params["result"])
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"Evaluate inside the bracket and square it: what is $({m} - {n})^2$?",
                    expected_sub_answer_exprs=[str(sq)],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=f"Multiply ${b} \\times {sq} = {prod}$, then add ${a}$ at the end.",
                    expected_sub_answer_exprs=[str(res)],
                ),
            ]

        elif task_id == "bodmas_three_bracket_negative_terms":
            k1, k2, k3, b1, b2, b3, t1, t2, t3 = (
                params["k1"],
                params["k2"],
                params["k3"],
                params["b1"],
                params["b2"],
                params["b3"],
                params["t1"],
                params["t2"],
                params["t3"],
            )
            trap_dropped_sign = (k1 * b1) + (k2 * b2) + (k3 * b3)
            trap_all_pos = abs(t1) + t2 + t3
            d_cands = [trap_dropped_sign, trap_all_pos, t1 - t2 + t3]
            mc_options, correct_opt = build_mc_options(_format_sa_int_latex(res), _unique_int_distractors(res, d_cands), rng, wrap_math=True)
            misconceptions[str(trap_dropped_sign)] = (
                "Watch the minus signs directly in front of the brackets! "
                "Subtracting a negative product turns into addition: $(-k) \\times (-b) = +kb$."
            )
            misconceptions[str(trap_all_pos)] = (
                f"Check the first term ${k1}({b1}) = {t1}$: a positive times a negative is negative."
            )
            twin_faded = (
                f"${twin_params['k1']}({twin_params['b1']}) - {twin_params['k2']}({twin_params['b2']}) - {twin_params['k3']}({twin_params['b3']}) = \\square$"
            )
            twin_ans = str(twin_params["result"])
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"Multiply the first term: what is ${k1}({b1})$?",
                    expected_sub_answer_exprs=[str(t1)],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=f"Now combine ${t1} + {t2} + {t3}$ for the final simplified integer.",
                    expected_sub_answer_exprs=[str(res)],
                ),
            ]
        else:
            raise ValueError(f"Unhandled task_id '{task_id}'")

        # Defensive cleanup so no Socratic sub-answer or canonical answer collides with misconceptions
        misconceptions.pop(str(res), None)
        for step in socratic_steps:
            for sub in step.expected_sub_answer_exprs:
                if sub != str(res) and sub in misconceptions:
                    del misconceptions[sub]
        while len(misconceptions) < 2:
            filler = str(res + 100 + len(misconceptions))
            misconceptions[filler] = "Double-check your BODMAS order and sign rules at every step."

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
            canonical_expr_strings=[str(res)],
            solution_steps_sa_latex=steps_sa,
            variable_ledger=ledger,
            mc_options=mc_options,
            correct_option_id=correct_opt,
            worked_example=worked_example,
            misconception_diagnostics=misconceptions,
            socratic_steps=socratic_steps,
            required_ast_form=RequiredASTForm.STANDARD_DECIMAL_OR_INT,
            expect_integer=True,
        )
