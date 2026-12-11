"""Standalone micro-generator for gr9_pat_003: Geometric and Non-Linear Patterns."""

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

NODE_ID = "gr9_pat_003"

_RULE_SUMMARY = (
    "**Geometric & Non-Linear Patterns:**\n"
    "1. **Geometric sequences:** $T_n = a \\cdot r^{n-1}$, where $a = T_1$ and $r = \\dfrac{T_2}{T_1}$. Never multiply $a$ and $r$ into $(ar)^{n-1}$!\n"
    "2. **Exponent shift:** Because $T_1 = a \\cdot r^0 = a$, the exponent on $r$ is always $(n - 1)$, never $n$.\n"
    "3. **Visual / figure tables:** Check first differences; if constant, use $T_n = dn + c$.\n"
    "4. **Shifted squares:** If first differences grow ($3; 5; 7; \\dots$), compare each term with $n^2$ ($1; 4; 9; 16; 25$) to find $T_n = n^2 \\pm c$."
)

_TIER_SLOTS: dict[int, list[tuple[str, str | None]]] = {
    1: [
        ("geom_find_general_rule", None),
        ("geom_evaluate_term_tk", None),
    ],
    2: [
        ("figure_table_find_rule", None),
        ("figure_table_find_figure_number", None),
    ],
    3: [
        ("shifted_square_find_rule", None),
        ("geom_unit_fraction_general_term", None),
    ],
    4: [
        ("shifted_square_find_rule", None),
        ("geom_unit_fraction_general_term", None),
        ("figure_table_find_figure_number", None),
        ("geom_find_general_rule", None),
        ("figure_table_find_rule", None),
        ("geom_evaluate_term_tk", None),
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
) -> dict[str, Any]:
    if task_id == "geom_find_general_rule":
        valid = [
            (a, r)
            for a in (2, 3, 4, 5, 7)
            for r in (2, 3, 4)
            if (a != 3 or r != 2)
        ]
        a, r = _pick_from_pool(valid, seed, rng, salt=11)
        return {
            "a": a,
            "r": r,
            "t2": a * r,
            "t3": a * (r**2),
            "t4": a * (r**3),
        }

    if task_id == "geom_evaluate_term_tk":
        valid = [
            (a, r, k)
            for a in (2, 3, 4, 5)
            for r in (2, 3)
            for k in (5, 6)
            if (a != 3 or r != 2) and (a * (r ** (k - 1))) <= 1215
        ]
        a, r, k = _pick_from_pool(valid, seed, rng, salt=17)
        r_pow = r ** (k - 1)
        return {
            "a": a,
            "r": r,
            "k": k,
            "k_minus_1": k - 1,
            "t2": a * r,
            "t3": a * (r**2),
            "t4": a * (r**3),
            "r_pow": r_pow,
            "tk": a * r_pow,
        }

    if task_id == "figure_table_find_rule":
        valid = [
            (d, c)
            for d in (2, 4, 5, 6)
            for c in (-2, -1, 1, 2, 3)
            if (d + c) > 0 and (d != 3 or c != 1)
        ]
        d, c = _pick_from_pool(valid, seed, rng, salt=23)
        rule_rhs = f"{d}n + {c}" if c > 0 else f"{d}n - {-c}"
        return {
            "d": d,
            "c": c,
            "t1": d + c,
            "t2": 2 * d + c,
            "t3": 3 * d + c,
            "t4": 4 * d + c,
            "rule_rhs": rule_rhs,
        }

    if task_id == "figure_table_find_figure_number":
        valid = [
            (d, c, n_ans)
            for d in (2, 4, 5, 6)
            for c in (-1, 1, 2, 3)
            for n_ans in range(12, 36)
            if (d + c) > 0
            and (d != 3 or c != 1 or n_ans != 20)
            and not {"6", "12", "24"}.issubset(
                {str(d + c), str(2 * d + c), str(3 * d + c), str(4 * d + c), str(d * n_ans + c)}
            )
        ]
        d, c, n_ans = _pick_from_pool(valid, seed, rng, salt=29)
        rule_rhs = f"{d}n + {c}" if c > 0 else f"{d}n - {-c}"
        return {
            "d": d,
            "c": c,
            "n_ans": n_ans,
            "t1": d + c,
            "t2": 2 * d + c,
            "t3": 3 * d + c,
            "t4": 4 * d + c,
            "beads": d * n_ans + c,
            "dn_val": d * n_ans,
            "rule_rhs": rule_rhs,
        }

    if task_id == "shifted_square_find_rule":
        c_pool = [-3, -2, -1, 2, 3, 4, 5, 6, -4]
        c = _pick_from_pool(c_pool, seed, rng, salt=37)
        rule_rhs = f"n^2 + {c}" if c > 0 else f"n^2 - {-c}"
        return {
            "c": c,
            "t1": 1 + c,
            "t2": 4 + c,
            "t3": 9 + c,
            "t4": 16 + c,
            "t5": 25 + c,
            "rule_rhs": rule_rhs,
        }

    if task_id == "geom_unit_fraction_general_term":
        valid = [
            (r_den, k)
            for r_den in (2, 4, 5)
            for k in (1, 2, 3, 5)
            if not (r_den == 2 and k == 3) and not (r_den > 2 and k == 5)
        ]
        r_den, k = _pick_from_pool(valid, seed, rng, salt=43)
        t1 = k * (r_den**3)
        return {
            "r_den": r_den,
            "k": k,
            "t1": t1,
            "t2": t1 // r_den,
            "t3": t1 // (r_den**2),
            "t4": t1 // (r_den**3),
        }

    raise ValueError(f"Unsupported task_id '{task_id}' in {NODE_ID}")


_STEP_LABELS_BY_TASK: dict[str, list[str]] = {
    "geom_find_general_rule": [
        "Identify first term a",
        "Set up constant ratio r",
        "Evaluate constant ratio r",
    ],
    "geom_evaluate_term_tk": [
        "Write geometric general rule",
        "Substitute position n",
        "Evaluate exponent (n − 1)",
        "Calculate power before multiplying",
    ],
    "figure_table_find_rule": [
        "Set up constant difference",
        "Evaluate constant difference d",
        "Substitute first term into rule",
        "Form equation for c",
        "Solve for constant c",
    ],
    "figure_table_find_figure_number": [
        "Determine linear figure rule",
        "Set rule equal to given beads",
        "Isolate the n-term",
    ],
    "shifted_square_find_rule": [
        "Compare terms with square numbers n²",
        "Identify constant shift from n²",
    ],
    "geom_unit_fraction_general_term": [
        "Identify first term a",
        "Set up constant ratio r",
        "Simplify unit-fraction ratio r",
    ],
}


@register_node_generator(NODE_ID)
class GeometricNonlinearPatternsGenerator(QuestionGenerator):
    """Atomic micro-generator for gr9_pat_003 matching blueprints/gr9_pat_003/spec.json."""

    def generate(
        self,
        node: NodeRecord,
        cognitive_level: int = 2,
        seed: int | None = None,
        is_placement_mc: bool = False,
    ) -> GeneratedProblemBundle:
        spec = load_node_spec(NODE_ID)
        rng = make_rng(NODE_ID, cognitive_level, seed)
        task_id, _ = _select_cycled_slot(cognitive_level, seed, rng)
        task = _find_task_by_id(spec, task_id)

        params = _sample_task_params(task_id, rng, seed=seed)
        prompt_sa, target_list, steps_sa, ledger = render_spec_templates(task, params)

        # Concept-aligned anti-spoiler worked example: same task_id, distinct numbers & answer
        twin_slot = (task_id, None)
        twin_task = task
        twin_params = params
        twin_prompt = prompt_sa
        twin_target = target_list
        twin_steps = steps_sa
        for retry in range(60):
            cand_params = _sample_task_params(
                task_id,
                make_rng(NODE_ID, cognitive_level, seed, salt=751 + retry),
                seed=(seed + 23 + retry) if seed is not None else None,
            )
            cand_prompt, cand_target, cand_steps, _ = render_spec_templates(twin_task, cand_params)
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

        misconceptions: dict[str, str] = {}
        required_form = RequiredASTForm.ANY_EQUIVALENT
        expect_integer = False

        if task_id == "geom_find_general_rule":
            a, r = params["a"], params["r"]
            disp_correct = rf"{a} \cdot {r}^{{n - 1}}"
            d_mul_ar = rf"{a * r}^{{n - 1}}"
            d_exp_n = rf"{a} \cdot {r}^{{n}}"
            d_swap = rf"{r} \cdot {a}^{{n - 1}}" if a != r else rf"{a} \cdot {r}^{{n + 1}}"
            d_lin = f"{params['t2'] - a}n + {2 * a - params['t2']}"
            mc_options, correct_opt = build_mc_options(
                disp_correct, [d_mul_ar, d_exp_n, d_swap, d_lin], rng, wrap_math=True
            )
            misconceptions[f"({a * r})^(n - 1)"] = (
                "Do not multiply a and r together! By BODMAS, the exponent (n - 1) applies only to r: T_n = a . r^(n-1)."
            )
            misconceptions[f"{a} * {r}^n"] = (
                "Check your exponent when n = 1! Because T_1 = a = a . r^0, the exponent on r must be (n - 1), not n."
            )
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"Identify the first term $a = {a}$ and calculate the constant ratio $r = \\dfrac{{{params['t2']}}}{{{a}}}$.",
                    expected_sub_answer_exprs=[str(r)],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=f"Substitute $a = {a}$ and $r = {r}$ into $T_n = a \\cdot r^{{n - 1}}$ without multiplying $a$ and $r$ together.",
                    expected_sub_answer_exprs=[target_list[0]],
                ),
            ]

        elif task_id == "geom_evaluate_term_tk":
            required_form = RequiredASTForm.STANDARD_DECIMAL_OR_INT
            expect_integer = True
            a, r, k, tk = params["a"], params["r"], params["k"], params["tk"]
            w_mul_ar = (a * r) ** (k - 1)
            w_exp_k = a * (r**k)
            w_lin = a + (k - 1) * (params["t2"] - a)
            mc_options, correct_opt = build_mc_options(
                str(tk), [str(w_mul_ar), str(w_exp_k), str(w_lin), str(tk // r)], rng, wrap_math=True
            )
            misconceptions[str(w_mul_ar)] = (
                "Do not multiply a and r together! By BODMAS, the exponent (n - 1) applies only to r: T_n = a . r^(n-1)."
            )
            misconceptions[str(w_exp_k)] = (
                "Check your exponent when n = 1! Because T_1 = a = a . r^0, the exponent on r must be (n - 1), not n."
            )
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"Use $T_n = {a} \\cdot {r}^{{n - 1}}$ and substitute $n = {k}$. What is ${r}^{{{k - 1}}}$?",
                    expected_sub_answer_exprs=[str(params["r_pow"])],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=f"Now multiply ${a} \\times {params['r_pow']}$ to find $T_{{{k}}}$.",
                    expected_sub_answer_exprs=[str(tk)],
                ),
            ]

        elif task_id == "figure_table_find_rule":
            required_form = RequiredASTForm.EXPANDED_POLYNOMIAL
            d, c, t1, rule_rhs = params["d"], params["c"], params["t1"], params["rule_rhs"]
            w_t1 = f"{d}n + {t1}"
            w_no_c = f"{d}n"
            w_flip = f"{d}n - {c}" if c > 0 else f"{d}n + {-c}"
            mc_options, correct_opt = build_mc_options(
                rule_rhs, [w_t1, w_no_c, w_flip, f"{d + 1}n + {c}"], rng, wrap_math=True
            )
            misconceptions[f"{d}*n + {t1}"] = (
                f"Do not put $T_1 = {t1}$ directly as $c$! Solve ${t1} = {d}(1) + c$ to get $c = {c}$."
            )
            misconceptions[f"{d}*n"] = (
                f"Check $n = 1$: ${d}(1) = {d} \\neq {t1}$, so remember to include the adjustment constant $c = {c}$."
            )
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"Find the constant difference in beads per figure: $d = {params['t2']} - {t1}$.",
                    expected_sub_answer_exprs=[str(d)],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=f"Solve ${t1} = {d}(1) + c$ for $c$, then write $T_n = dn + c$.",
                    expected_sub_answer_exprs=[rule_rhs],
                ),
            ]

        elif task_id == "figure_table_find_figure_number":
            required_form = RequiredASTForm.STANDARD_DECIMAL_OR_INT
            expect_integer = True
            d, c, n_ans, beads = params["d"], params["c"], params["n_ans"], params["beads"]
            w_sub = d * beads + c
            w_off1 = n_ans + 1
            w_off2 = n_ans - 1
            mc_options, correct_opt = build_mc_options(
                str(n_ans), [str(w_sub), str(w_off1), str(w_off2), str(n_ans + 2)], rng, wrap_math=True
            )
            misconceptions[str(w_sub)] = (
                f"${beads}$ is the number of beads ($T_n$), not the figure number ($n$). Set ${beads} = {params['rule_rhs']}$ and solve for $n$."
            )
            misconceptions[str(w_off1)] = (
                f"Check your equation solving: ${params['dn_val']} \\div {d} = {n_ans}$."
            )
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"Find the rule $T_n = {params['rule_rhs']}$ and isolate ${d}n$ when $T_n = {beads}$. What does ${d}n$ equal?",
                    expected_sub_answer_exprs=[str(params["dn_val"])],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=f"Divide ${params['dn_val']}$ by ${d}$ to find the figure number $n$.",
                    expected_sub_answer_exprs=[str(n_ans)],
                ),
            ]

        elif task_id == "shifted_square_find_rule":
            required_form = RequiredASTForm.EXPANDED_POLYNOMIAL
            c, rule_rhs = params["c"], params["rule_rhs"]
            w_lin = f"3n + {c - 2}" if c - 2 > 0 else (f"3n - {2 - c}" if c - 2 < 0 else "3n")
            w_flip = f"n^2 - {c}" if c > 0 else f"n^2 + {-c}"
            w_2n = f"2n + {c}" if c > 0 else f"2n - {-c}"
            mc_options, correct_opt = build_mc_options(
                rule_rhs, [w_lin, w_flip, w_2n, "n^2"], rng, wrap_math=True
            )
            misconceptions[w_lin.replace("3n", "3*n")] = (
                "The first differences ($3; 5; 7; 9$) are not constant, so this pattern is non-linear. Compare each term to $n^2$ ($1; 4; 9; 16; 25$)."
            )
            misconceptions[w_flip] = (
                f"Check the sign of the shift at $n = 1$: $1^2 + ({c}) = {params['t1']}$."
            )
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"Compare each term to the square numbers $1; 4; 9; 16; 25$. What constant is added to $1$ to get ${params['t1']}$?",
                    expected_sub_answer_exprs=[str(c)],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex="Combine $n^2$ with that constant shift to write the general term $T_n$.",
                    expected_sub_answer_exprs=[rule_rhs],
                ),
            ]

        elif task_id == "geom_unit_fraction_general_term":
            t1, r_den = params["t1"], params["r_den"]
            disp_correct = rf"{t1} \cdot \left(\dfrac{{1}}{{{r_den}}}\right)^{{n - 1}}"
            d_exp_n = rf"{t1} \cdot \left(\dfrac{{1}}{{{r_den}}}\right)^{{n}}"
            d_int_r = rf"{t1} \cdot {r_den}^{{n - 1}}"
            d_mul = rf"\left(\dfrac{{{t1}}}{{{r_den}}}\right)^{{n - 1}}"
            mc_options, correct_opt = build_mc_options(
                disp_correct, [d_exp_n, d_int_r, d_mul], rng, wrap_math=True
            )
            misconceptions[f"{t1} * (1/{r_den})^n"] = (
                "Check your exponent when n = 1! Because T_1 = a = a . r^0, the exponent on r must be (n - 1), not n."
            )
            misconceptions[f"{t1} * {r_den}^(n - 1)"] = (
                f"The terms are shrinking, so the constant ratio is a fraction $r = \\dfrac{{1}}{{{r_den}}}$, not ${r_den}$."
            )
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"Identify $a = {t1}$ and simplify the constant ratio $r = \\dfrac{{{params['t2']}}}{{{t1}}}$.",
                    expected_sub_answer_exprs=[f"1/{r_den}"],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=f"Write $T_n = a \\cdot r^{{n - 1}}$ using $a = {t1}$ and $r = \\dfrac{{1}}{{{r_den}}}$.",
                    expected_sub_answer_exprs=[target_list[0]],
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
        if len(misconceptions) < 2 and expect_integer:
            ans_int = int(target_list[0])
            forbidden = set(target_list) | {
                sub for st in socratic_steps for sub in st.expected_sub_answer_exprs
            }
            for delta in (3, -3, 5, -5, 7):
                cand = str(ans_int + delta)
                if cand not in forbidden and cand not in misconceptions:
                    misconceptions[cand] = "Verify your rule against the first two terms before computing the final answer."
                    if len(misconceptions) >= 2:
                        break

        if twin_slot[0] == "geom_evaluate_term_tk":
            twin_faded = rf"$T_{{{twin_params['k']}}} = \square$"
        elif twin_slot[0] == "figure_table_find_figure_number":
            twin_faded = r"$n = \square$"
        else:
            twin_faded = r"$T_n = \square$"

        worked_example = build_worked_example_from_steps(
            rule_summary_sa_latex=_RULE_SUMMARY,
            example_prompt_sa_latex=twin_prompt,
            solution_steps=twin_steps[:-1] if len(twin_steps) > 1 else twin_steps,
            faded_step_prompt_latex=twin_faded,
            faded_step_canonical_answer=twin_target[0],
            notebook_title=spec["title"],
            step_labels=_STEP_LABELS_BY_TASK[twin_slot[0]],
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
