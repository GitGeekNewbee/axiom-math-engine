"""Standalone micro-generator for gr9_fnc_001: Functions: Inputs, Outputs, Domain and Range."""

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
)

NODE_ID = "gr9_fnc_001"

_RULE_SUMMARY = (
    "**Functions — Inputs ($x$) and Outputs ($y$):**\n"
    "1. **Finding output ($y$) from input ($x$):** Always place negative inputs inside brackets before squaring or multiplying, then follow BODMAS.\n"
    "2. **Negative squares:** $(-x)^2$ is positive, whereas $-x^2$ leaves the minus outside the square.\n"
    "3. **Finding input ($x$) from output ($y$):** Substitute the given number for $y$ (not $x$!), isolate $mx$, then divide by $m$."
)

_TIER_SLOTS: dict[int, list[tuple[str, str | None]]] = {
    1: [
        ("fnc_eval_linear_neg_input", "pos_m"),
        ("fnc_eval_linear_neg_input", "neg_m"),
    ],
    2: [
        ("fnc_find_input_inverse_steps", "pos_x"),
        ("fnc_find_input_inverse_steps", "neg_x"),
    ],
    3: [
        ("fnc_eval_quadratic_neg_input", "unit_a"),
        ("fnc_eval_quadratic_neg_input", "coeff_a"),
    ],
    4: [
        ("fnc_eval_quadratic_neg_input", "unit_a"),
        ("fnc_find_input_inverse_steps", "neg_x"),
        ("fnc_eval_quadratic_neg_input", "coeff_a"),
        ("fnc_eval_linear_neg_input", "neg_m"),
        ("fnc_find_input_inverse_steps", "pos_x"),
        ("fnc_eval_linear_neg_input", "pos_m"),
    ],
}


def _select_cycled_slot(
    cognitive_level: int,
    seed: int | None,
    rng: random.Random,
) -> tuple[str, str | None]:
    lvl = max(1, min(4, int(cognitive_level)))
    slots = _TIER_SLOTS[lvl]
    if seed is None:
        return rng.choice(slots)
    return slots[(seed - 1) % len(slots)]


def _find_task_by_id(spec: dict[str, Any], task_id: str) -> dict[str, Any]:
    for tier in spec["difficulty_ladder"].values():
        for task in tier["tasks"]:
            if task["task_id"] == task_id:
                return task
    raise KeyError(f"Task '{task_id}' not found in {NODE_ID} spec.json")


def _pick_from_pool(pool: list[Any], seed: int | None, rng: random.Random, salt: int) -> Any:
    if seed is None:
        return rng.choice(pool)
    order = list(pool)
    random.Random(f"{NODE_ID}:pool:{salt}").shuffle(order)
    return order[(seed - 1) % len(order)]


def _sample_task_params(
    task_id: str,
    rng: random.Random,
    *,
    seed: int | None = None,
    sub_variant: str | None = None,
) -> dict[str, Any]:
    if task_id == "fnc_eval_linear_neg_input":
        m_pool = (2, 3, 4, 5) if sub_variant == "pos_m" else (
            (-5, -4, -3, -2) if sub_variant == "neg_m" else (-5, -4, -3, -2, 2, 3, 4, 5)
        )
        # Exclude lesson.md worked example expressions: y=-2x+3, y=3x-5, x=-2, x=-3
        valid = [
            (m, c, x_in)
            for m in m_pool
            for c in (-7, -5, -4, -3, -2, 1, 2, 3, 4, 6, 7)
            for x_in in (-6, -5, -4, -1)
            if (m != -2 or c != 3) and (m != 3 or c != -5)
        ]
        m, c, x_in = _pick_from_pool(valid, seed, rng, salt=11 if sub_variant == "pos_m" else 13)
        rule_rhs = f"{m}x + {c}" if c > 0 else f"{m}x - {-c}"
        mx_val = m * x_in
        return {
            "m": m,
            "c": c,
            "x_in": x_in,
            "y_out": mx_val + c,
            "rule_rhs": rule_rhs,
            "mx_val": mx_val,
        }

    if task_id == "fnc_find_input_inverse_steps":
        x_pool = [1, 2, 3, 4, 5, 6, 7, 8] if sub_variant == "pos_x" else (
            [-6, -5, -4, -3, -2, -1] if sub_variant == "neg_x" else [-6, -5, -4, -3, -2, -1, 1, 2, 3, 4, 5, 6, 7, 8]
        )
        # Exclude lesson.md worked example y=3x-5, y=16, and fixed points where y_val == x_sol (trap collision!)
        valid = [
            (m, c, x_sol)
            for m in (2, 3, 4, 5, 6)
            for c in (-8, -6, -5, -4, -3, 2, 3, 4, 5, 7)
            for x_sol in x_pool
            if (m != 3 or c != -5)
            and (m * x_sol + c) != 16
            and (m * x_sol + c) != x_sol
            and (m * (m * x_sol + c) + c) != x_sol
        ]
        m, c, x_sol = _pick_from_pool(valid, seed, rng, salt=21 if sub_variant == "pos_x" else 23)
        mx_val = m * x_sol
        y_val = mx_val + c
        rule_rhs = f"{m}x + {c}" if c > 0 else f"{m}x - {-c}"
        return {
            "m": m,
            "c": c,
            "x_sol": x_sol,
            "y_val": y_val,
            "mx_val": mx_val,
            "rule_rhs": rule_rhs,
        }

    if task_id == "fnc_eval_quadratic_neg_input":
        a_pool = (1,) if sub_variant == "unit_a" else ((2, 3) if sub_variant == "coeff_a" else (1, 2, 3))
        # Exclude lesson.md worked example expressions: y=x^2-4, y=2x^2+1, x=-2, x=-3
        valid = [
            (a, c, x_in)
            for a in a_pool
            for c in (-7, -5, -4, -3, -2, 2, 3, 4, 5)
            for x_in in (-6, -5, -4)
            if (a != 1 or c != -4) and (a != 2 or c != 1)
        ]
        a, c, x_in = _pick_from_pool(valid, seed, rng, salt=31 if sub_variant == "unit_a" else 33)
        x_sq = x_in * x_in
        ax_sq = a * x_sq
        y_out = ax_sq + c
        lead = "x^2" if a == 1 else f"{a}x^2"
        rule_rhs = f"{lead} + {c}" if c > 0 else f"{lead} - {-c}"
        return {
            "a": a,
            "c": c,
            "x_in": x_in,
            "x_sq": x_sq,
            "ax_sq": ax_sq,
            "y_out": y_out,
            "rule_rhs": rule_rhs,
        }

    raise ValueError(f"Unsupported task_id '{task_id}' in {NODE_ID}")


def _clean_render(task: dict[str, Any], params: dict[str, Any]) -> tuple[str, list[str], list[str], list[str] | None]:
    prompt_sa, target_list, steps_sa, ledger = render_spec_templates(task, params)
    task_id = task["task_id"]

    if task_id == "fnc_eval_linear_neg_input":
        m, c, x_in, mx_val, y_out = (
            params["m"],
            params["c"],
            params["x_in"],
            params["mx_val"],
            params["y_out"],
        )
        c_op = f"+ {c}" if c > 0 else f"- {-c}"
        steps_sa = [
            f"Substitute $x = {x_in}$ inside brackets:",
            f"$y = {m}({x_in}) {c_op}$",
            f"$y = {mx_val} {c_op}$",
            f"$y = {y_out}$",
        ]
    elif task_id == "fnc_eval_quadratic_neg_input":
        a, c, x_in, x_sq, ax_sq, y_out = (
            params["a"],
            params["c"],
            params["x_in"],
            params["x_sq"],
            params["ax_sq"],
            params["y_out"],
        )
        c_op = f"+ {c}" if c > 0 else f"- {-c}"
        if a == 1:
            # Cleanly omit coefficient 1 when a == 1
            steps_sa = [
                f"Place $x = {x_in}$ inside brackets before squaring:",
                f"$y = ({x_in})^2 {c_op}$",
                f"$y = {x_sq} {c_op}$",
                f"$y = {y_out}$",
            ]
        else:
            steps_sa = [
                f"Place $x = {x_in}$ inside brackets before squaring:",
                f"$y = {a}({x_in})^2 {c_op}$",
                f"$y = {a}({x_sq}) {c_op}$",
                f"$y = {ax_sq} {c_op}$",
                f"$y = {y_out}$",
            ]
    return prompt_sa, target_list, steps_sa, ledger


def _step_labels_for_task(task_id: str, params: dict[str, Any]) -> list[str]:
    if task_id == "fnc_eval_linear_neg_input":
        return [
            "Substitute negative input in brackets",
            "Apply substitution",
            "Multiply before adding or subtracting",
        ]
    if task_id == "fnc_find_input_inverse_steps":
        return [
            "Substitute given output y",
            "Write equation in x",
            "Isolate the x-term",
            "Evaluate isolated x-term",
            "Divide both sides by coefficient",
        ]
    if task_id == "fnc_eval_quadratic_neg_input":
        if params.get("a") == 1:
            return [
                "Place negative input in brackets",
                "Substitute input into rule",
                "Evaluate square first",
            ]
        return [
            "Place negative input in brackets",
            "Substitute input into rule",
            "Evaluate square before multiplying",
            "Multiply before adding or subtracting",
        ]
    raise ValueError(f"Unhandled task_id '{task_id}' in {NODE_ID}")


@register_node_generator(NODE_ID)
class FunctionsIOGenerator(QuestionGenerator):
    """Atomic micro-generator for gr9_fnc_001 matching blueprints/gr9_fnc_001/spec.json."""

    def generate(
        self,
        node: NodeRecord,
        cognitive_level: int = 2,
        seed: int | None = None,
        is_placement_mc: bool = False,
    ) -> GeneratedProblemBundle:
        spec = load_node_spec(NODE_ID)
        rng = make_rng(NODE_ID, cognitive_level, seed)
        task_id, sub_variant = _select_cycled_slot(cognitive_level, seed, rng)
        task = _find_task_by_id(spec, task_id)

        params = _sample_task_params(task_id, rng, seed=seed, sub_variant=sub_variant)
        prompt_sa, target_list, steps_sa, ledger = _clean_render(task, params)

        # Concept-aligned anti-spoiler worked example: same task_id and sub_variant, distinct numbers & answer
        def _faded_ans(tid: str, p: dict[str, Any]) -> str:
            if tid == "fnc_find_input_inverse_steps":
                return str(p["x_sol"])
            return str(p["y_out"])

        active_faded_ans = _faded_ans(task_id, params)
        twin_slot = (task_id, sub_variant)
        twin_task = task
        twin_params = params
        twin_prompt = prompt_sa
        twin_target = target_list
        twin_steps = steps_sa
        for retry in range(60):
            cand_params = _sample_task_params(
                task_id,
                make_rng(NODE_ID, cognitive_level, seed, salt=773 + retry),
                seed=(seed + 31 + retry) if seed is not None else None,
                sub_variant=sub_variant,
            )
            cand_prompt, cand_target, cand_steps, _ = _clean_render(twin_task, cand_params)
            if (
                cand_params != params
                and cand_prompt != prompt_sa
                and _faded_ans(task_id, cand_params) != active_faded_ans
                and cand_target[-1] != target_list[-1]
            ):
                twin_params = cand_params
                twin_prompt = cand_prompt
                twin_target = cand_target
                twin_steps = cand_steps
                break

        if sub_variant is not None:
            params["sub_variant"] = sub_variant

        misconceptions: dict[str, str] = {}
        required_form = RequiredASTForm.STANDARD_DECIMAL_OR_INT
        expect_integer = True

        if task_id == "fnc_eval_linear_neg_input":
            m, c, x_in, mx_val, y_out = (
                params["m"],
                params["c"],
                params["x_in"],
                params["mx_val"],
                params["y_out"],
            )
            w_sign = -mx_val + c
            w_c_sign = mx_val - c
            w_add_m = m + x_in + c
            mc_options, correct_opt = build_mc_options(
                str(y_out),
                [str(w_sign), str(w_c_sign), str(w_add_m), str(y_out + 2)],
                rng,
                wrap_math=True,
            )
            misconceptions[str(w_sign)] = (
                f"Check the sign when multiplying ${m}({x_in}) = {mx_val}$."
            )
            misconceptions[str(w_c_sign)] = (
                f"Check the sign of the constant term: ${mx_val} + ({c}) = {y_out}$."
            )
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"First multiply ${m} \\times ({x_in})$ carefully watching the signs.",
                    expected_sub_answer_exprs=[str(mx_val)],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=f"Now combine ${mx_val}$ with ${c}$ to find the output $y$.",
                    expected_sub_answer_exprs=[str(y_out)],
                ),
            ]

        elif task_id == "fnc_find_input_inverse_steps":
            required_form = RequiredASTForm.ANY_EQUIVALENT
            expect_integer = False
            m, c, x_sol, y_val, mx_val = (
                params["m"],
                params["c"],
                params["x_sol"],
                params["y_val"],
                params["mx_val"],
            )
            w_sub_as_x = m * y_val + c
            w_wrong_c = (y_val + c) // m if (y_val + c) % m == 0 else x_sol + 2
            if w_wrong_c == x_sol:
                w_wrong_c = x_sol + 2
            mc_options, correct_opt = build_mc_options(
                f"x = {x_sol}",
                [f"x = {w_sub_as_x}", f"x = {w_wrong_c}", f"x = {x_sol + 1}", f"x = {-x_sol}"],
                rng,
                wrap_math=True,
            )
            misconceptions[str(w_sub_as_x)] = (
                "Careful: the given number is the output (y), not the input (x)! Substitute it for y and use inverse operations to solve backwards for x."
            )
            misconceptions[f"x = {-x_sol}"] = (
                f"Check the sign when isolating ${m}x = {mx_val}$ and dividing by ${m}$."
            )
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"Substitute $y = {y_val}$ into $y = {params['rule_rhs']}$ to write the starting equation.",
                    expected_sub_answer_exprs=[target_list[0]],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=f"Isolate ${m}x = {mx_val}$, then divide both sides by ${m}$ to find $x$.",
                    expected_sub_answer_exprs=[f"x = {x_sol}"],
                ),
            ]

        elif task_id == "fnc_eval_quadratic_neg_input":
            a, c, x_in, x_sq, ax_sq, y_out = (
                params["a"],
                params["c"],
                params["x_in"],
                params["x_sq"],
                params["ax_sq"],
                params["y_out"],
            )
            w_drop_brackets = -ax_sq + c
            w_mul_before_sq = (a * x_in) ** 2 + c if a > 1 else (2 * x_in + c)
            w_double_x = a * (2 * x_in) + c
            mc_options, correct_opt = build_mc_options(
                str(y_out),
                [str(w_drop_brackets), str(w_mul_before_sq), str(w_double_x), str(y_out + 4)],
                rng,
                wrap_math=True,
            )
            misconceptions[str(w_drop_brackets)] = (
                "Remember to put negative inputs inside brackets before squaring! (-x)^2 is positive, whereas -x^2 is negative."
            )
            if w_mul_before_sq != y_out and w_mul_before_sq != w_drop_brackets:
                misconceptions[str(w_mul_before_sq)] = (
                    f"Follow BODMAS: square $({x_in})^2 = {x_sq}$ before multiplying by ${a}$."
                )
            else:
                misconceptions[str(w_double_x)] = (
                    f"Squaring means multiplying $({x_in}) \\times ({x_in}) = {x_sq}$, not $2 \\times ({x_in})$."
                )
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"Put $x = {x_in}$ inside brackets and square it first: what is $({x_in})^2$?",
                    expected_sub_answer_exprs=[str(x_sq)],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=(
                        f"Now combine ${x_sq}$ with ${c}$ to find $y$."
                        if a == 1
                        else f"Multiply ${a} \\times {x_sq} = {ax_sq}$, then combine with ${c}$ to find $y$."
                    ),
                    expected_sub_answer_exprs=[str(y_out)],
                ),
            ]
        else:
            raise ValueError(f"Unhandled task_id '{task_id}'")

        canonical_joined = "; ".join(target_list)
        misconceptions.pop(canonical_joined, None)
        for c_str in target_list:
            misconceptions.pop(c_str, None)
        for step in socratic_steps:
            for sub in step.expected_sub_answer_exprs:
                if sub not in target_list and sub in misconceptions:
                    del misconceptions[sub]
        if len(misconceptions) < 2 and expect_integer:
            ans_int = int(target_list[0])
            forbidden = set(target_list) | {
                sub for st in socratic_steps for sub in st.expected_sub_answer_exprs
            }
            for delta in (3, -3, 5, -5, 7):
                cand = str(ans_int + delta)
                if cand not in forbidden and cand not in misconceptions:
                    misconceptions[cand] = "Double-check your signs and BODMAS order after substituting inside brackets."
                    if len(misconceptions) >= 2:
                        break

        if twin_slot[0] == "fnc_find_input_inverse_steps":
            twin_faded = r"$x = \square$"
            twin_ans = str(twin_params["x_sol"])
        else:
            twin_faded = r"$y = \square$"
            twin_ans = str(twin_params["y_out"])

        worked_example = build_worked_example_from_steps(
            rule_summary_sa_latex=_RULE_SUMMARY,
            example_prompt_sa_latex=twin_prompt,
            solution_steps=twin_steps[:-1] if len(twin_steps) > 1 else twin_steps,
            faded_step_prompt_latex=twin_faded,
            faded_step_canonical_answer=twin_ans,
            notebook_title=spec["title"],
            step_labels=_step_labels_for_task(twin_slot[0], twin_params),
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
