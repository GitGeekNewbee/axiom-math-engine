"""Standalone micro-generator for gr9_alg_002: Adding, Subtracting and Distributive Law (Monomial x Polynomial)."""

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

NODE_ID = "gr9_alg_002"

_RULE_SUMMARY = (
    "**Adding, Subtracting and Distributive Law:**\n"
    "1. **Switch Rule ('Subtract $A$ from $B$'):** Always write $(B) - (A)$ first, then multiply EVERY term inside $(A)$ by $-1$.\n"
    "2. **Distributive Law:** Multiply the outside monomial (including its sign!) by EVERY term inside the bracket: $-a(b - c) = -ab + ac$.\n"
    "3. **Nested brackets:** Simplify the innermost bracket first before multiplying by the outside monomial."
)

_TIER_SLOTS: dict[int, list[tuple[str, str | None]]] = {
    1: [
        ("alg_distribute_neg_monomial", "pos_c"),
        ("alg_distribute_neg_monomial", "neg_c"),
    ],
    2: [
        ("alg_subtract_poly_from_poly", None),
        ("alg_combined_two_brackets_neg", "neg_dx"),
        ("alg_subtract_poly_from_poly", None),
        ("alg_combined_two_brackets_neg", "pos_dx"),
    ],
    3: [
        ("alg_nested_bracket_minus_trap", "even_k"),
        ("alg_nested_bracket_minus_trap", "odd_k"),
    ],
    4: [
        ("alg_nested_bracket_minus_trap", "even_k"),
        ("alg_subtract_poly_from_poly", None),
        ("alg_combined_two_brackets_neg", "neg_dx"),
        ("alg_nested_bracket_minus_trap", "odd_k"),
        ("alg_combined_two_brackets_neg", "pos_dx"),
        ("alg_distribute_neg_monomial", "neg_c"),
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


def _fmt_lead_term(coeff: int, var_part: str) -> str:
    if coeff == 1:
        return var_part
    if coeff == -1:
        return f"-{var_part}"
    return f"{coeff}{var_part}"


def _sample_task_params(
    task_id: str,
    rng: random.Random,
    *,
    seed: int | None = None,
    sub_variant: str | None = None,
) -> dict[str, Any]:
    if task_id == "alg_distribute_neg_monomial":
        c_pool = (2, 3, 4) if sub_variant == "pos_c" else (
            (-5, -4, -3, -2) if sub_variant == "neg_c" else (-5, -4, -3, -2, 2, 3, 4)
        )
        valid = [
            (a, b, c)
            for a in (-6, -5, -4, -3, -2)
            for b in (2, 3, 4, 6, 7)
            for c in c_pool
            if a != -2 or b != 1
        ]
        a, b, c = _pick_from_pool(valid, seed, rng, salt=11 if sub_variant == "pos_c" else 13)
        ab = a * b
        ac = a * c
        c_str = f"+ {c}" if c > 0 else f"- {-c}"
        ac_str = f"+ {ac}x" if ac > 0 else f"- {-ac}x"
        expected = f"{ab}x^2 {ac_str}"
        return {
            "a": a,
            "b": b,
            "c": c,
            "ab": ab,
            "ac": ac,
            "c_str": c_str,
            "ac_str": ac_str,
            "expected": expected,
        }

    if task_id == "alg_subtract_poly_from_poly":
        valid = [
            (a2, b2, c2, a1, b1, c1)
            for a2 in range(5, 10)
            for b2 in range(2, 7)
            for c2 in range(-6, 0)
            for a1 in range(2, 5)
            for b1 in range(-6, -1)
            for c1 in range(2, 7)
            if (a2 != 5 or a1 != 2 or b1 != -3)
            and (a2 != 8 or a1 != 3 or b1 != -5)
        ]
        a2, b2, c2, a1, b1, c1 = _pick_from_pool(valid, seed, rng, salt=19)
        da = a2 - a1
        db = b2 - b1
        dc = c2 - c1
        exp_line = f"{a2}x^2 + {b2}x - {-c2} - {a1}x^2 + {-b1}x - {c1}"
        da_term = _fmt_lead_term(da, "x^2")
        final_expr = f"{da_term} + {db}x - {-dc}"
        return {
            "a2": a2,
            "b2": b2,
            "c2": c2,
            "a1": a1,
            "b1": b1,
            "c1": c1,
            "neg_b1": -b1,
            "neg_c2": -c2,
            "da": da,
            "db": db,
            "dc": dc,
            "exp_line": exp_line,
            "final_expr": final_expr,
        }

    if task_id == "alg_combined_two_brackets_neg":
        valid = [
            (p, r, q, s)
            for p in range(2, 7)
            for r in range(2, 6)
            for q in range(3, 8)
            for s in range(2, 7)
            if p != q
            and (p != 3 or q != 4 or r != 2)
            and (p != 4 or q != 5 or r != 3)
            and (
                (sub_variant == "neg_dx" and p < q)
                or (sub_variant == "pos_dx" and p > q)
                or sub_variant is None
            )
        ]
        p, r, q, s = _pick_from_pool(valid, seed, rng, salt=23 if sub_variant == "neg_dx" else 29)
        pr = p * r
        qs = q * s
        dx = p - q
        dc = pr + qs
        exp_line = f"{p}x + {pr} - {q}x + {qs}"
        final_expr = f"{_fmt_lead_term(dx, 'x')} + {dc}"
        return {
            "p": p,
            "r": r,
            "q": q,
            "s": s,
            "pr": pr,
            "qs": qs,
            "dx": dx,
            "dc": dc,
            "exp_line": exp_line,
            "final_expr": final_expr,
        }

    if task_id == "alg_nested_bracket_minus_trap":
        k_pool = (2, 4) if sub_variant == "even_k" else (
            (3, 5) if sub_variant == "odd_k" else (2, 3, 4, 5)
        )
        valid = [
            (k, m, c)
            for k in k_pool
            for m in range(3, 7)
            for c in range(2, 8)
            if (k != 3 or m != 2 or c != 4) and (k != 2 or m != 3 or c != 5)
        ]
        k, m, c = _pick_from_pool(valid, seed, rng, salt=31 if sub_variant == "even_k" else 37)
        inner_x = m - 1
        res_a = k * inner_x
        res_b = k * c
        step1 = f"{k}x[{m}x - x - {c}]"
        step2 = f"{k}x({inner_x}x - {c})"
        final_expr = f"{res_a}x^2 - {res_b}x"
        return {
            "k": k,
            "m": m,
            "c": c,
            "inner_x": inner_x,
            "res_a": res_a,
            "res_b": res_b,
            "step1": step1,
            "step2": step2,
            "final_expr": final_expr,
        }

    raise ValueError(f"Unsupported task_id '{task_id}' in {NODE_ID}")


def _clean_render(
    task: dict[str, Any],
    params: dict[str, Any],
) -> tuple[str, list[str], list[str], str, list[str] | None]:
    task_id = task["task_id"]
    if task_id == "alg_subtract_poly_from_poly":
        a1, nb1, c1 = params["a1"], params["neg_b1"], params["c1"]
        a2, b2, nc2 = params["a2"], params["b2"], params["neg_c2"]
        exp_line, final_expr = params["exp_line"], params["final_expr"]
        prompt_sa = f"Subtract ${a1}x^2 - {nb1}x + {c1}$ from ${a2}x^2 + {b2}x - {nc2}$ step by step."
        target_list = [exp_line, final_expr]
        steps_sa = [
            "Write the expression after 'from' first and distribute $-1$:",
            f"$({a2}x^2 + {b2}x - {nc2}) - ({a1}x^2 - {nb1}x + {c1}) = {exp_line}$",
            "Collect like terms in descending powers of $x$:",
            f"${exp_line} = {final_expr}$",
        ]
        faded_prompt = f"${exp_line} = \\square$"
        return prompt_sa, target_list, steps_sa, faded_prompt, None

    prompt_sa, target_list, steps_sa, ledger = render_spec_templates(task, params)

    if task_id == "alg_distribute_neg_monomial":
        a, b, c_str, expected = params["a"], params["b"], params["c_str"], params["expected"]
        steps_sa = [
            f"Multiply ${a}x$ by both ${b}x$ and ${params['c']}$:",
            f"${a}x({b}x {c_str}) = {expected}$",
        ]
        faded_prompt = f"${a}x({b}x {c_str}) = \\square$"
        return prompt_sa, target_list, steps_sa, faded_prompt, ledger

    if task_id == "alg_combined_two_brackets_neg":
        p, r, q, s, exp_line, final_expr = (
            params["p"],
            params["r"],
            params["q"],
            params["s"],
            params["exp_line"],
            params["final_expr"],
        )
        steps_sa = [
            f"Distribute ${p}$ and $-{q}$ (note $-{q}(-{s}) = +{params['qs']}$):",
            f"${p}(x + {r}) - {q}(x - {s}) = {exp_line}$",
            "Collect like terms:",
            f"${exp_line} = {final_expr}$",
        ]
        faded_prompt = f"${exp_line} = \\square$"
        return prompt_sa, target_list, steps_sa, faded_prompt, ledger

    if task_id == "alg_nested_bracket_minus_trap":
        k, m, c, step1, step2, final_expr = (
            params["k"],
            params["m"],
            params["c"],
            params["step1"],
            params["step2"],
            params["final_expr"],
        )
        steps_sa = [
            f"Distribute $-1$ over $(x + {c})$ inside the square brackets:",
            f"${k}x[{m}x - (x + {c})] = {step1}$",
            "Collect like terms inside the bracket:",
            f"${step1} = {step2}$",
            f"Now distribute ${k}x$ to both terms:",
            f"${step2} = {final_expr}$",
        ]
        faded_prompt = f"${step2} = \\square$"
        return prompt_sa, target_list, steps_sa, faded_prompt, ledger

    raise ValueError(f"Unhandled task_id '{task_id}' in {NODE_ID}")


@register_node_generator(NODE_ID)
class AddSubDistributeGenerator(QuestionGenerator):
    """Atomic micro-generator for gr9_alg_002 matching blueprints/gr9_alg_002/spec.json."""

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
        prompt_sa, target_list, steps_sa, _, ledger = _clean_render(task, params)

        # Anti-spoiler twin worked example
        lvl = max(1, min(4, int(cognitive_level)))
        alt_slots = [s for s in _TIER_SLOTS[lvl] if s != (task_id, sub_variant)] or [
            (task_id, sub_variant)
        ]
        twin_slot = alt_slots[0]
        twin_task = _find_task_by_id(spec, twin_slot[0])
        twin_seed = (seed + 7) if seed is not None else None
        twin_params = _sample_task_params(
            twin_slot[0],
            make_rng(NODE_ID, cognitive_level, seed, salt=719),
            seed=twin_seed,
            sub_variant=twin_slot[1],
        )
        for retry in range(1, 15):
            if twin_params != params:
                break
            twin_params = _sample_task_params(
                twin_slot[0],
                make_rng(NODE_ID, cognitive_level, seed, salt=719 + retry),
                seed=(seed + 7 + retry) if seed is not None else None,
                sub_variant=twin_slot[1],
            )
        twin_prompt, twin_target, twin_steps, twin_faded, _ = _clean_render(twin_task, twin_params)

        misconceptions: dict[str, str] = {}
        required_form = RequiredASTForm.ANY_EQUIVALENT

        if task_id == "alg_distribute_neg_monomial":
            required_form = RequiredASTForm.EXPANDED_POLYNOMIAL
            a, b, c, ab, ac, expected = (
                params["a"],
                params["b"],
                params["c"],
                params["ab"],
                params["ac"],
                params["expected"],
            )
            w_sign = f"{ab}x^2 {'- ' + str(ac) + 'x' if ac > 0 else '+ ' + str(-ac) + 'x'}"
            w_no_x = f"{ab}x^2 {'+ ' + str(c) if c > 0 else '- ' + str(-c)}"
            w_no_sq = f"{ab}x {params['ac_str']}"
            mc_options, correct_opt = build_mc_options(
                expected,
                [w_sign, w_no_x, w_no_sq, f"{-ab}x^2 {params['ac_str']}"],
                rng,
                wrap_math=True,
            )
            misconceptions[f"{ab}*x**2 + ({-ac})*x"] = (
                f"Watch the sign when multiplying ${a}x \\times ({c}) = {ac}x$."
            )
            misconceptions[f"{ab}*x**2 + ({c})"] = (
                f"Remember to multiply ${a}x$ into the second term inside the bracket too!"
            )
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"First multiply ${a}x \\times {b}x$. What is the first term?",
                    expected_sub_answer_exprs=[f"{ab}x^2"],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=f"Now multiply ${a}x \\times ({c})$ and write both terms together.",
                    expected_sub_answer_exprs=[expected],
                ),
            ]

        elif task_id == "alg_subtract_poly_from_poly":
            da, db, dc, final_expr = params["da"], params["db"], params["dc"], params["final_expr"]
            w_rev = f"{_fmt_lead_term(-da, 'x^2')} - {db}x + {-dc}"
            w_partial = f"{_fmt_lead_term(da, 'x^2')} + {params['b2'] + params['b1']}x + {params['c2'] + params['c1']}"
            w_add = f"{params['a2'] + params['a1']}x^2 + {params['b2'] + params['b1']}x - {-dc}"
            mc_options, correct_opt = build_mc_options(
                final_expr,
                [w_rev, w_partial, w_add, f"{_fmt_lead_term(da, 'x^2')} + {db}x + {-dc}"],
                rng,
                wrap_math=True,
            )
            misconceptions[w_rev] = (
                "Apply the Switch Rule! When subtracting A from B, always write $(B) - (A)$."
            )
            misconceptions[w_partial] = (
                "Distribute $-1$ to EVERY term inside the second bracket, flipping all three signs."
            )
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex="Write the polynomial after 'from' first, then flip every sign in the subtracted polynomial on Step 1.",
                    expected_sub_answer_exprs=[params["exp_line"]],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex="Now collect the $x^2$, $x$, and constant like terms on Step 2.",
                    expected_sub_answer_exprs=[final_expr],
                ),
            ]

        elif task_id == "alg_combined_two_brackets_neg":
            dx, dc, pr, qs, final_expr = (
                params["dx"],
                params["dc"],
                params["pr"],
                params["qs"],
                params["final_expr"],
            )
            w_partial_const = pr - qs
            w_partial = (
                f"{_fmt_lead_term(dx, 'x')} + {w_partial_const}"
                if w_partial_const > 0
                else (
                    f"{_fmt_lead_term(dx, 'x')} - {-w_partial_const}"
                    if w_partial_const < 0
                    else _fmt_lead_term(dx, "x")
                )
            )
            w_add_x = f"{params['p'] + params['q']}x + {dc}"
            w_flip_x = f"{_fmt_lead_term(-dx, 'x')} + {dc}"
            mc_options, correct_opt = build_mc_options(
                final_expr,
                [w_partial, w_add_x, w_flip_x, f"{_fmt_lead_term(dx, 'x')} - {dc}"],
                rng,
                wrap_math=True,
            )
            misconceptions[w_partial] = (
                f"Watch the negative factor $-{params['q']}$: $-{params['q']}(-{params['s']}) = +{qs}$, not $-{qs}$."
            )
            misconceptions[w_add_x] = (
                f"Check the sign of the second $x$-term: ${params['p']}x - {params['q']}x = {_fmt_lead_term(dx, 'x')}$."
            )
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"Expand both brackets on Step 1: multiply ${params['p']}(x + {params['r']})$ and $-{params['q']}(x - {params['s']})$.",
                    expected_sub_answer_exprs=[params["exp_line"]],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex="Collect the $x$-terms and the constant terms on Step 2.",
                    expected_sub_answer_exprs=[final_expr],
                ),
            ]

        elif task_id == "alg_nested_bracket_minus_trap":
            res_a, res_b, final_expr = params["res_a"], params["res_b"], params["final_expr"]
            w_partial = f"{res_a}x^2 + {res_b}x"
            w_add_inner = f"{params['k'] * (params['m'] + 1)}x^2 - {res_b}x"
            w_no_x = f"{res_a}x^2 - {res_b}"
            mc_options, correct_opt = build_mc_options(
                final_expr,
                [w_partial, w_add_inner, w_no_x, f"{res_a}x - {res_b}"],
                rng,
                wrap_math=True,
            )
            misconceptions[w_partial] = (
                f"Distribute $-1$ to BOTH terms of $(x + {params['c']})$ so $+{params['c']}$ becomes $-{params['c']}$."
            )
            misconceptions[w_no_x] = (
                f"Remember to multiply by ${params['k']}x$ (including the $x$) on the second term too!"
            )
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=(
                        f"Distribute $-1$ over $(x + {params['c']})$ inside the square brackets on Step 1 "
                        f"without collecting like terms yet."
                    ),
                    expected_sub_answer_exprs=[params["step1"]],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=(
                        f"Collect like terms inside the bracket "
                        f"(${params['m']}x - x = {params['inner_x']}x$) on Step 2."
                    ),
                    expected_sub_answer_exprs=[params["step2"]],
                ),
                SocraticStepServerOnly(
                    step_index=2,
                    hint_sa_latex=(
                        f"Now distribute ${params['k']}x$ into $({params['inner_x']}x - {params['c']})$ on Step 3."
                    ),
                    expected_sub_answer_exprs=[final_expr],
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

        twin_step_labels = (
            [
                "Expand inner bracket",
                "Remove inner bracket",
                "Collect like terms",
                "Simplify inside bracket",
                "Distribute outside monomial",
            ]
            if twin_slot[0] == "alg_nested_bracket_minus_trap"
            else None
        )
        worked_example = build_worked_example_from_steps(
            rule_summary_sa_latex=_RULE_SUMMARY,
            example_prompt_sa_latex=twin_prompt,
            solution_steps=twin_steps[:-1] if len(twin_steps) > 1 else twin_steps,
            faded_step_prompt_latex=twin_faded,
            faded_step_canonical_answer=twin_target[-1],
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
            required_ast_form=required_form,
            expect_integer=False,
        )
