"""Standalone micro-generator for gr9_fnc_002: Determining Algebraic Rules From Tables and Flow Diagrams."""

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

NODE_ID = "gr9_fnc_002"

_RULE_SUMMARY = (
    "**Determining Algebraic Rules From Tables:**\n"
    "1. Check that $x$ increases by $1$ each column, then test at least **two** first differences between consecutive $y$-values.\n"
    "2. **Constant difference ($m$):** The rule is linear ($y = mx + c$). Read $c$ directly at $x = 0$, or solve $y_1 = m(1) + c$.\n"
    "3. **Growing differences:** The rule is non-linear! Compare each output $y$ to $x^2$ ($1; 4; 9; 16$) to find $y = x^2 \\pm c$."
)

_TIER_SLOTS: dict[int, list[tuple[str, str | None]]] = {
    1: [
        ("fnc_rule_from_positive_table", "pos_c"),
        ("fnc_rule_from_positive_table", "neg_c"),
    ],
    2: [
        ("fnc_rule_from_negative_table", "pos_c"),
        ("fnc_rule_from_negative_table", "neg_c"),
    ],
    3: [
        ("fnc_rule_from_quadratic_table", None),
    ],
    4: [
        ("fnc_rule_from_quadratic_table", None),
        ("fnc_rule_from_negative_table", "pos_c"),
        ("fnc_rule_from_quadratic_table", None),
        ("fnc_rule_from_positive_table", "neg_c"),
        ("fnc_rule_from_negative_table", "neg_c"),
        ("fnc_rule_from_positive_table", "pos_c"),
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
    if task_id == "fnc_rule_from_positive_table":
        c_pool = [1, 2, 3, 4, 5, 6, 7] if sub_variant == "pos_c" else (
            [-6, -5, -4, -3, -2, -1] if sub_variant == "neg_c" else [-6, -5, -4, -3, -2, -1, 1, 2, 3, 4, 5, 6, 7]
        )
        valid = [
            (m, c)
            for m in range(2, 8)
            for c in c_pool
            if (m != 3 or c != 2)
        ]
        m, c = _pick_from_pool(valid, seed, rng, salt=11 if sub_variant == "pos_c" else 13)
        rule_rhs = f"{m}x + {c}" if c > 0 else f"{m}x - {-c}"
        return {
            "m": m,
            "c": c,
            "y1": m + c,
            "y2": 2 * m + c,
            "y3": 3 * m + c,
            "y4": 4 * m + c,
            "rule_rhs": rule_rhs,
        }

    if task_id == "fnc_rule_from_negative_table":
        c_pool = [1, 2, 4, 5, 6] if sub_variant == "pos_c" else (
            [-7, -5, -4, -3, -2, -1] if sub_variant == "neg_c" else [-7, -5, -4, -3, -2, -1, 1, 2, 4, 5, 6]
        )
        valid = []
        for m in (-6, -5, -4, -3, -2):
            for c in c_pool:
                if m == -2 and c == 3:
                    continue
                ys = (-2 * m + c, -m + c, c, m + c, 2 * m + c)
                # Avoid lesson.md Worked Example 2 word-number signature {'0', '5', '7'}
                digit_set = {str(abs(v)) for v in ys}
                if {"5", "7"}.issubset(digit_set):
                    continue
                valid.append((m, c))
        m, c = _pick_from_pool(valid, seed, rng, salt=21 if sub_variant == "pos_c" else 23)
        rule_rhs = f"{m}x + {c}" if c > 0 else f"{m}x - {-c}"
        return {
            "m": m,
            "c": c,
            "ym2": -2 * m + c,
            "ym1": -m + c,
            "y0": c,
            "y1": m + c,
            "y2": 2 * m + c,
            "rule_rhs": rule_rhs,
        }

    if task_id == "fnc_rule_from_quadratic_table":
        # 9 distinct constants (excludes c=2 from lesson.md WE 3); cycled deterministically for 0 streak collisions
        c_pool = [-5, -4, -3, -2, -1, 1, 3, 4, 5]
        c = _pick_from_pool(c_pool, seed, rng, salt=31)
        rule_rhs = f"x^2 + {c}" if c > 0 else f"x^2 - {-c}"
        return {
            "c": c,
            "y1": 1 + c,
            "y2": 4 + c,
            "y3": 9 + c,
            "y4": 16 + c,
            "rule_rhs": rule_rhs,
        }

    raise ValueError(f"Unsupported task_id '{task_id}' in {NODE_ID}")


def _clean_render(task: dict[str, Any], params: dict[str, Any]) -> tuple[str, list[str], list[str], list[str] | None]:
    prompt_sa, target_list, steps_sa, ledger = render_spec_templates(task, params)
    task_id = task["task_id"]
    if task_id == "fnc_rule_from_positive_table":
        m, c, y1, y2, rule_rhs = params["m"], params["c"], params["y1"], params["y2"], params["rule_rhs"]
        y1_sub = f"({y1})" if y1 < 0 else str(y1)
        steps_sa = [
            f"Find the constant difference $m = {y2} - {y1_sub}$:",
            f"$m = {m}$",
            "Substitute $(1; " + str(y1) + ")$ into $y = mx + c$:",
            f"${y1} = {m}(1) + c$",
            f"$c = {c}$",
            f"$y = {rule_rhs}$",
        ]
    elif task_id == "fnc_rule_from_negative_table":
        m, y0, ym2, ym1, rule_rhs = params["m"], params["y0"], params["ym2"], params["ym1"], params["rule_rhs"]
        ym2_sub = f"({ym2})" if ym2 < 0 else str(ym2)
        steps_sa = [
            f"Find the constant change $m = {ym1} - {ym2_sub}$:",
            f"$m = {m}$",
            "Read $c$ directly from the $x = 0$ column:",
            f"$c = {y0}$",
            f"$y = {rule_rhs}$",
        ]
    return prompt_sa, target_list, steps_sa, ledger


@register_node_generator(NODE_ID)
class FunctionsRulesGenerator(QuestionGenerator):
    """Atomic micro-generator for gr9_fnc_002 matching blueprints/gr9_fnc_002/spec.json."""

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
        twin_slot = (task_id, sub_variant)
        twin_task = task
        twin_params = params
        twin_prompt = prompt_sa
        twin_target = target_list
        twin_steps = steps_sa
        for retry in range(60):
            cand_params = _sample_task_params(
                task_id,
                make_rng(NODE_ID, cognitive_level, seed, salt=797 + retry),
                seed=(seed + 5 + retry) if seed is not None else None,
                sub_variant=sub_variant,
            )
            cand_prompt, cand_target, cand_steps, _ = _clean_render(twin_task, cand_params)
            if (
                cand_params != params
                and cand_prompt != prompt_sa
                and cand_target[0] != target_list[0]
            ):
                twin_params = cand_params
                twin_prompt = cand_prompt
                twin_target = cand_target
                twin_steps = cand_steps
                break

        if sub_variant is not None:
            params["sub_variant"] = sub_variant

        misconceptions: dict[str, str] = {}
        required_form = RequiredASTForm.EXPANDED_POLYNOMIAL

        if task_id == "fnc_rule_from_positive_table":
            m, c, y1, rule_rhs = params["m"], params["c"], params["y1"], params["rule_rhs"]
            w_no_c = f"{m}x"
            w_y1 = f"{m}x + {y1}" if y1 > 0 else (f"{m}x - {-y1}" if y1 < 0 else f"{m}x + {m}")
            w_flip_c = f"{m}x - {c}" if c > 0 else f"{m}x + {-c}"
            mc_options, correct_opt = build_mc_options(
                f"y = {rule_rhs}",
                [f"y = {w_no_c}", f"y = {w_y1}", f"y = {w_flip_c}", f"y = {m + 1}x + {c}"],
                rng,
                wrap_math=True,
            )
            misconceptions[f"{m}*x"] = (
                "You found the multiplier m, but forgot the constant c! Test your rule with x = 1 (or x = 0) and adjust by adding or subtracting c."
            )
            misconceptions[w_flip_c.replace(f"{m}x", f"{m}*x")] = (
                f"Check the sign of $c$ when testing $x = 1$: ${m}(1) + ({c}) = {y1}$."
            )
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"First find the constant difference $m = {params['y2']} - ({y1})$.",
                    expected_sub_answer_exprs=[str(m)],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=f"Solve ${y1} = {m}(1) + c$ for $c$, then write the rule $y = mx + c$.",
                    expected_sub_answer_exprs=[rule_rhs],
                ),
            ]

        elif task_id == "fnc_rule_from_negative_table":
            m, c, y0, rule_rhs = params["m"], params["c"], params["y0"], params["rule_rhs"]
            w_no_c = f"{m}x"
            w_pos_m = f"{-m}x + {c}" if c > 0 else f"{-m}x - {-c}"
            w_flip_c = f"{m}x - {c}" if c > 0 else f"{m}x + {-c}"
            mc_options, correct_opt = build_mc_options(
                f"y = {rule_rhs}",
                [f"y = {w_no_c}", f"y = {w_pos_m}", f"y = {w_flip_c}", f"y = {m}x + {params['ym2']}"],
                rng,
                wrap_math=True,
            )
            misconceptions[f"{m}*x"] = (
                "You found the multiplier m, but forgot the constant c! Test your rule with x = 1 (or x = 0) and adjust by adding or subtracting c."
            )
            misconceptions[w_pos_m.replace(f"{-m}x", f"{-m}*x")] = (
                f"Watch the direction of change: as $x$ increases by $1$, $y$ decreases by ${-m}$, so $m = {m}$."
            )
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"Find the constant change $m = {params['ym1']} - ({params['ym2']})$ as $x$ increases by $1$.",
                    expected_sub_answer_exprs=[str(m)],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=f"Read $c = {y0}$ from the $x = 0$ column and write the rule $y = mx + c$.",
                    expected_sub_answer_exprs=[rule_rhs],
                ),
            ]

        elif task_id == "fnc_rule_from_quadratic_table":
            c, rule_rhs = params["c"], params["rule_rhs"]
            c_lin = c - 2
            w_lin = f"3x + {c_lin}" if c_lin > 0 else (f"3x - {-c_lin}" if c_lin < 0 else "3x")
            w_flip = f"x^2 - {c}" if c > 0 else f"x^2 + {-c}"
            w_2x = f"2x + {c}" if c > 0 else f"2x - {-c}"
            mc_options, correct_opt = build_mc_options(
                f"y = {rule_rhs}",
                [f"y = {w_lin}", f"y = {w_flip}", f"y = {w_2x}", "y = x^2"],
                rng,
                wrap_math=True,
            )
            misconceptions[w_lin.replace("3x", "3*x")] = (
                "Always check at least two differences! Because the differences between outputs are growing, this table is non-linear—compare the outputs to x^2 (1; 4; 9; 16)."
            )
            misconceptions[w_flip] = (
                f"Check the sign of the shift at $x = 1$: $1^2 + ({c}) = {params['y1']}$."
            )
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"Compare each output to $x^2$ ($1; 4; 9; 16$). What constant shift turns $1$ into ${params['y1']}$?",
                    expected_sub_answer_exprs=[str(c)],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex="Combine $x^2$ with that constant shift to write the rule $y = x^2 \\pm c$.",
                    expected_sub_answer_exprs=[rule_rhs],
                ),
            ]
        else:
            raise ValueError(f"Unhandled task_id '{task_id}'")

        for c_str in target_list:
            misconceptions.pop(c_str, None)
        for step in socratic_steps:
            for sub in step.expected_sub_answer_exprs:
                if sub not in target_list and sub in misconceptions:
                    del misconceptions[sub]

        worked_example = build_worked_example_from_steps(
            rule_summary_sa_latex=_RULE_SUMMARY,
            example_prompt_sa_latex=twin_prompt,
            solution_steps=twin_steps[:-1] if len(twin_steps) > 1 else twin_steps,
            faded_step_prompt_latex=r"$y = \square$",
            faded_step_canonical_answer=twin_target[0],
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
            expect_integer=False,
        )
