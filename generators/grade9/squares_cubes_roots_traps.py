"""Standalone micro-generator for gr9_int_002: Squares, Cubes, Roots and Bracket-Sign Traps."""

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

NODE_ID = "gr9_int_002"

_RULE_SUMMARY = (
    "**Squares, Cubes, Roots & Bracket-Sign Traps:**\n"
    "Brackets matter on even powers: $(-a)^2 = +a^2$, whereas $-a^2 = -(a \\times a) = -a^2$.\n"
    "Odd powers and odd roots of negatives stay negative: $(-a)^3 = -a^3$ and $\\sqrt[3]{-a^3} = -a$.\n"
    "Never split a root across $+$ or $-$: simplify inside $\\sqrt{a + b}$ first. Also contrast $-\\sqrt{a}$ (real negative) with $\\sqrt{-a}$ (Non-Real)."
)


def _sample_task_params(task_id: str, rng: random.Random) -> dict[str, Any]:
    if task_id == "eval_basic_square_cube_or_root":
        base = rng.randint(2, 12)
        cbase = rng.randint(2, 5)
        sq = base * base
        cb = cbase**3
        kind = rng.choice(["square", "cube", "sqrt", "cbrt"])
        if kind == "square":
            expr_latex = f"{base}^2"
            result = sq
        elif kind == "cube":
            expr_latex = f"{cbase}^3"
            result = cb
        elif kind == "sqrt":
            expr_latex = rf"\sqrt{{{sq}}}"
            result = base
        else:
            expr_latex = rf"\sqrt[3]{{{cb}}}"
            result = cbase
        return {
            "base": base,
            "cbase": cbase,
            "sq": sq,
            "cb": cb,
            "kind": kind,
            "expr_latex": expr_latex,
            "result": result,
        }

    if task_id == "eval_negative_cube_or_cbrt":
        cbase = rng.randint(2, 5)
        cb = cbase**3
        kind = rng.choice(["neg_cube_brackets", "neg_cbrt", "double_neg_cbrt"])
        if kind == "neg_cube_brackets":
            expr_latex = f"(-{cbase})^3"
            result = -cb
        elif kind == "neg_cbrt":
            expr_latex = rf"\sqrt[3]{{-{cb}}}"
            result = -cbase
        else:
            expr_latex = rf"-\sqrt[3]{{-{cb}}}"
            result = cbase
        return {"cbase": cbase, "cb": cb, "kind": kind, "expr_latex": expr_latex, "result": result}

    if task_id == "eval_bracket_vs_no_bracket_square":
        base = rng.randint(2, 9)
        has_brackets = rng.choice([True, False])
        sq = base * base
        expr_latex = f"(-{base})^2" if has_brackets else f"-{base}^2"
        result = sq if has_brackets else -sq
        return {
            "base": base,
            "has_brackets": has_brackets,
            "sq": sq,
            "expr_latex": expr_latex,
            "result": result,
        }

    if task_id == "eval_power_difference_kcc":
        a = rng.randint(2, 6)
        b = rng.randint(1, 4)
        sq_a = a * a
        cb_b = b**3
        return {"a": a, "b": b, "sq_a": sq_a, "cb_b": cb_b, "result": sq_a + cb_b}

    if task_id == "eval_combined_vs_split_pythagorean_root":
        triple = rng.choice([[3, 4, 5], [6, 8, 10], [5, 12, 13]])
        variant = rng.choice(["combined_sub", "split_sub", "combined_add", "split_add"])
        a_sq = triple[0] ** 2
        b_sq = triple[1] ** 2
        c_sq = triple[2] ** 2
        if variant == "combined_sub":
            expr_latex = rf"\sqrt{{{c_sq} - {b_sq}}}"
            inner_val = a_sq
            result = triple[0]
        elif variant == "split_sub":
            expr_latex = rf"\sqrt{{{c_sq}}} - \sqrt{{{b_sq}}}"
            inner_val = a_sq
            result = triple[2] - triple[1]
        elif variant == "combined_add":
            expr_latex = rf"\sqrt{{{b_sq} + {a_sq}}}"
            inner_val = c_sq
            result = triple[2]
        else:
            expr_latex = rf"\sqrt{{{b_sq}}} + \sqrt{{{a_sq}}}"
            inner_val = c_sq
            result = triple[1] + triple[0]
        return {
            "triple": triple,
            "variant": variant,
            "a_sq": a_sq,
            "b_sq": b_sq,
            "c_sq": c_sq,
            "expr_latex": expr_latex,
            "inner_val": inner_val,
            "result": result,
        }

    if task_id == "contrast_neg_outside_vs_inside_sqrt":
        root_val = rng.randint(2, 12)
        sq = root_val * root_val
        pos_type = rng.choice(["outside_minus", "inside_minus"])
        expr_latex = rf"-\sqrt{{{sq}}}" if pos_type == "outside_minus" else rf"\sqrt{{-{sq}}}"
        expected_choice = f"$-{root_val}$" if pos_type == "outside_minus" else "Non-Real"
        return {
            "root_val": root_val,
            "sq": sq,
            "pos_type": pos_type,
            "expr_latex": expr_latex,
            "expected_choice": expected_choice,
        }

    raise ValueError(f"Unsupported task_id '{task_id}' in {NODE_ID}")


def _unique_int_distractors(target: int, candidates: list[int]) -> list[str]:
    out: list[str] = []
    seen = {target}
    for c in candidates:
        if c not in seen:
            seen.add(c)
            out.append(str(c))
    step = 1
    while len(out) < 3:
        for cand in (target + step, target - step):
            if cand not in seen:
                seen.add(cand)
                out.append(str(cand))
                if len(out) == 3:
                    break
        step += 1
    return out


@register_node_generator(NODE_ID)
class SquaresCubesRootsTrapsGenerator(QuestionGenerator):
    """Atomic micro-generator for gr9_int_002 matching blueprints/gr9_int_002/spec.json."""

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

        twin_params = _sample_task_params(task_id, make_rng(NODE_ID, cognitive_level, seed, salt=631))
        for retry in range(1, 15):
            if twin_params != params:
                break
            twin_params = _sample_task_params(task_id, make_rng(NODE_ID, cognitive_level, seed, salt=631 + retry))
        twin_prompt, twin_target, twin_steps, _ = render_spec_templates(task, twin_params)

        misconceptions: dict[str, str] = {}
        required_form = RequiredASTForm.STANDARD_DECIMAL_OR_INT
        expect_integer = True

        if task_id == "contrast_neg_outside_vs_inside_sqrt":
            required_form = RequiredASTForm.ANY_EQUIVALENT
            expect_integer = False
            rv = params["root_val"]
            correct_label = params["expected_choice"]
            all_choices = [f"${rv}$", f"$-{rv}$", "Non-Real", "$0$"]
            distractors = [c for c in all_choices if c != correct_label]
            mc_options, correct_opt = build_mc_options(correct_label, distractors, rng, wrap_math=False)
            if params["pos_type"] == "outside_minus":
                steps_sa = [
                    "The minus sign is outside the square root sign.",
                    f"Evaluate $\\sqrt{{{params['sq']}}} = {rv}$ and keep the minus sign in front.",
                    f"$-\\sqrt{{{params['sq']}}} = -{rv}$",
                ]
                misconceptions["Non-Real"] = (
                    "Check where the minus sign sits! $-\\sqrt{a}$ is a real negative number, "
                    "whereas $\\sqrt{-a}$ has a negative inside an even root and is Non-Real."
                )
                misconceptions[f"${rv}$"] = (
                    f"Do not drop the minus sign in front of the square root: $-\\sqrt{{{params['sq']}}} = -{rv}$."
                )
            else:
                steps_sa = [
                    "The minus sign is inside the square root sign.",
                    f"No real number squared equals a negative number ($-{params['sq']}$).",
                    f"$\\sqrt{{-{params['sq']}}}$ is Non-Real.",
                ]
                misconceptions[f"$-{rv}$"] = (
                    "Check where the minus sign sits! $-\\sqrt{a}$ is a real negative number, "
                    "whereas $\\sqrt{-a}$ has a negative inside an even root and is Non-Real."
                )
                misconceptions[f"${rv}$"] = (
                    f"A square root of a negative number ($\\sqrt{{-{params['sq']}}}$) has no real value — it is Non-Real."
                )
            if twin_params["pos_type"] == "outside_minus":
                twin_steps = [
                    "The minus sign is outside the square root sign.",
                    f"Evaluate $\\sqrt{{{twin_params['sq']}}} = {twin_params['root_val']}$ and keep the minus sign in front.",
                    f"$-\\sqrt{{{twin_params['sq']}}} = -{twin_params['root_val']}$",
                ]
            else:
                twin_steps = [
                    "The minus sign is inside the square root sign.",
                    f"No real number squared equals a negative number ($-{twin_params['sq']}$).",
                    f"$\\sqrt{{-{twin_params['sq']}}}$ is Non-Real.",
                ]
            twin_faded = f"${twin_params['expr_latex']} = \\square$"
            twin_ans = twin_params["expected_choice"]
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex="Look closely at the minus sign: is it outside the square root sign or inside it?",
                    expected_sub_answer_exprs=[correct_label],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex="If outside, negate the square root; if inside an even root, classify as Non-Real.",
                    expected_sub_answer_exprs=[correct_label],
                ),
            ]
        else:
            res = int(params["result"])
            target_list = [str(res)]
            if task_id == "eval_basic_square_cube_or_root":
                kind, base, cbase = params["kind"], params["base"], params["cbase"]
                if kind == "square":
                    d_cands = [base * 2, base**3, res + 1]
                    misconceptions[str(base * 2)] = f"Squaring multiplies the base by itself (${base} \\times {base}$), not by $2$."
                    misconceptions[str(base**3)] = "Check the exponent: $^2$ means square (two factors), not cube."
                elif kind == "cube":
                    d_cands = [cbase * 3, cbase * cbase, res + cbase]
                    misconceptions[str(cbase * 3)] = f"Cubing multiplies three factors (${cbase} \\times {cbase} \\times {cbase}$), not ${cbase} \\times 3$."
                    misconceptions[str(cbase * cbase)] = "Check the exponent: $^3$ multiplies three copies of the base, not two."
                elif kind == "sqrt":
                    d_cands = [params["sq"] // 2, res + 1, res * 2]
                    misconceptions[str(params["sq"] // 2)] = "Taking a square root asks which number multiplied by itself gives the radicand, not dividing by $2$."
                    misconceptions[str(res * 2)] = "Check your square root: multiply your answer by itself to confirm it equals the radicand."
                else:
                    d_cands = [params["cb"] // 3, cbase * cbase, res + 1]
                    misconceptions[str(params["cb"] // 3)] = "Taking a cube root asks which number cubed equals the radicand, not dividing by $3$."
                    misconceptions[str(cbase * cbase)] = "Check your cube root: cube your answer ($n \\times n \\times n$) to match the radicand."
                mc_options, correct_opt = build_mc_options(str(res), _unique_int_distractors(res, d_cands), rng, wrap_math=True)
                twin_faded = f"${twin_params['expr_latex']} = \\square$"
                twin_ans = str(twin_params["result"])
                socratic_steps = [
                    SocraticStepServerOnly(
                        step_index=0,
                        hint_sa_latex="Identify whether you are squaring, cubing, or taking a square/cube root.",
                        expected_sub_answer_exprs=[str(res)],
                    ),
                    SocraticStepServerOnly(
                        step_index=1,
                        hint_sa_latex="Evaluate the exact whole number.",
                        expected_sub_answer_exprs=[str(res)],
                    ),
                ]

            elif task_id == "eval_negative_cube_or_cbrt":
                cbase, cb, kind = params["cbase"], params["cb"], params["kind"]
                d_cands = [-res, -cbase * 3 if kind == "neg_cube_brackets" else -cbase * 2, cbase * cbase]
                mc_options, correct_opt = build_mc_options(str(res), _unique_int_distractors(res, d_cands), rng, wrap_math=True)
                misconceptions[str(-res)] = (
                    "Check the sign carefully! An odd power or odd root of a negative stays negative, "
                    "and a minus sign in front of a negative cube root gives $-(-n) = +n$."
                )
                alt_bad = -cbase * 3 if -cbase * 3 != res and -cbase * 3 != -res else res + 2
                misconceptions[str(alt_bad)] = "Check the magnitude: cubing means $n \\times n \\times n$, not $n \\times 3$."
                twin_faded = f"${twin_params['expr_latex']} = \\square$"
                twin_ans = str(twin_params["result"])
                socratic_steps = [
                    SocraticStepServerOnly(
                        step_index=0,
                        hint_sa_latex="Remember that three negative factors multiply to a negative, so odd powers/roots keep the negative sign.",
                        expected_sub_answer_exprs=[str(res)],
                    ),
                    SocraticStepServerOnly(
                        step_index=1,
                        hint_sa_latex="Check if there is an extra minus sign outside, then write the final integer.",
                        expected_sub_answer_exprs=[str(res)],
                    ),
                ]

            elif task_id == "eval_bracket_vs_no_bracket_square":
                base, sq, has_b = params["base"], params["sq"], params["has_brackets"]
                d_cands = [-res, base * 2, -base * 2]
                mc_options, correct_opt = build_mc_options(str(res), _unique_int_distractors(res, d_cands), rng, wrap_math=True)
                misconceptions[str(-res)] = (
                    "Watch the brackets! $(-a)^2$ means $(-a) \\times (-a) = +a^2$, whereas $-a^2$ has no brackets, "
                    "so only $a$ is squared while the minus sign stays in front: $-(a \\times a) = -a^2$."
                )
                misconceptions[str(base * 2 if has_b else -base * 2)] = (
                    f"Squaring multiplies ${base} \\times {base} = {sq}$, not ${base} \\times 2$."
                )
                twin_faded = f"${twin_params['expr_latex']} = \\square$"
                twin_ans = str(twin_params["result"])
                socratic_steps = [
                    SocraticStepServerOnly(
                        step_index=0,
                        hint_sa_latex=f"First find the magnitude ${base}^2$.",
                        expected_sub_answer_exprs=[str(sq)],
                    ),
                    SocraticStepServerOnly(
                        step_index=1,
                        hint_sa_latex=(
                            "Is the minus sign inside brackets with the square? Apply the sign rule to finish."
                        ),
                        expected_sub_answer_exprs=[str(res)],
                    ),
                ]
                if not has_b and str(sq) in misconceptions:
                    # In -base^2, sq is the primary trap! Keep Socratic step 0 distinct so Gate 6 never collides.
                    socratic_steps[0] = SocraticStepServerOnly(
                        step_index=0,
                        hint_sa_latex="Notice there are no brackets around the minus sign: only the base is squared, while the minus stays outside.",
                        expected_sub_answer_exprs=[str(res)],
                    )

            elif task_id == "eval_power_difference_kcc":
                a, b, sq_a, cb_b = params["a"], params["b"], params["sq_a"], params["cb_b"]
                wrong_sub = sq_a - cb_b
                wrong_neg = -sq_a + cb_b
                d_cands = [wrong_sub, wrong_neg, -sq_a - cb_b]
                mc_options, correct_opt = build_mc_options(str(res), _unique_int_distractors(res, d_cands), rng, wrap_math=True)
                misconceptions[str(wrong_sub)] = (
                    f"Watch the signs! $(-{b})^3 = -{cb_b}$, so subtracting it gives ${sq_a} - (-{cb_b}) = {sq_a} + {cb_b}$."
                )
                misconceptions[str(wrong_neg)] = (
                    f"With brackets, $(-{a})^2 = +{sq_a}$ (positive), not $-{sq_a}$."
                )
                twin_faded = f"$(-{twin_params['a']})^2 - (-{twin_params['b']})^3 = \\square$"
                twin_ans = str(twin_params["result"])
                socratic_steps = [
                    SocraticStepServerOnly(
                        step_index=0,
                        hint_sa_latex=f"Evaluate $(-{a})^2$ first.",
                        expected_sub_answer_exprs=[str(sq_a)],
                    ),
                    SocraticStepServerOnly(
                        step_index=1,
                        hint_sa_latex=f"Since $(-{b})^3 = -{cb_b}$, apply KCC to compute ${sq_a} - (-{cb_b})$.",
                        expected_sub_answer_exprs=[str(res)],
                    ),
                ]

            elif task_id == "eval_combined_vs_split_pythagorean_root":
                triple, variant = params["triple"], params["variant"]
                if variant == "combined_sub":
                    trap_split = triple[2] - triple[1]
                    d_cands = [trap_split, params["a_sq"], triple[2] + triple[1]]
                    misconceptions[str(trap_split)] = (
                        "Never split a square root across $+$ or $-$! A root sign holds addition and subtraction together, "
                        "so you must simplify inside the root first before taking the square root."
                    )
                    misconceptions[str(params["a_sq"])] = (
                        "You subtracted inside the root correctly — now remember to take the square root of the result!"
                    )
                elif variant == "combined_add":
                    trap_split = triple[1] + triple[0]
                    d_cands = [trap_split, params["c_sq"], triple[1] - triple[0]]
                    misconceptions[str(trap_split)] = (
                        "Never split a square root across $+$ or $-$! A root sign holds addition and subtraction together, "
                        "so you must add inside the root first before taking the square root."
                    )
                    misconceptions[str(params["c_sq"])] = (
                        "You added inside the root correctly — now remember to take the square root of that sum!"
                    )
                elif variant == "split_sub":
                    trap_combined = triple[0]
                    d_cands = [trap_combined, params["c_sq"] - params["b_sq"], triple[2] + triple[1]]
                    misconceptions[str(trap_combined)] = (
                        "Here there are two separate square roots: evaluate each root first, then subtract!"
                    )
                    misconceptions[str(params["c_sq"] - params["b_sq"])] = (
                        "Take the square root of each number before subtracting."
                    )
                else:
                    trap_combined = triple[2]
                    d_cands = [trap_combined, params["b_sq"] + params["a_sq"], triple[1] - triple[0]]
                    misconceptions[str(trap_combined)] = (
                        "Here there are two separate square roots: evaluate each root first, then add!"
                    )
                    misconceptions[str(params["b_sq"] + params["a_sq"])] = (
                        "Take the square root of each number before adding."
                    )
                mc_options, correct_opt = build_mc_options(str(res), _unique_int_distractors(res, d_cands), rng, wrap_math=True)
                twin_faded = f"${twin_params['expr_latex']} = \\square$"
                twin_ans = str(twin_params["result"])
                socratic_steps = [
                    SocraticStepServerOnly(
                        step_index=0,
                        hint_sa_latex=(
                            "Check whether the operation is inside one single root sign or between two separate roots."
                        ),
                        expected_sub_answer_exprs=[str(res)],
                    ),
                    SocraticStepServerOnly(
                        step_index=1,
                        hint_sa_latex="Simplify carefully in the right order and write the final whole number.",
                        expected_sub_answer_exprs=[str(res)],
                    ),
                ]
            else:
                raise ValueError(f"Unhandled task_id '{task_id}'")

            # Defensive cleanup for zero collisions
            misconceptions.pop(str(res), None)
            for step in socratic_steps:
                for sub in step.expected_sub_answer_exprs:
                    if sub != str(res) and sub in misconceptions:
                        del misconceptions[sub]
            while len(misconceptions) < 2:
                filler = str(res + 100 + len(misconceptions))
                misconceptions[filler] = "Check brackets, sign rules, and whether terms sit inside one root or separate roots."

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
            required_ast_form=required_form,
            expect_integer=expect_integer,
        )
