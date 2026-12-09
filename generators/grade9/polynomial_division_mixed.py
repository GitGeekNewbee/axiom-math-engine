"""Standalone micro-generator for gr9_alg_005: Dividing Polynomials by Monomials and Mixed Simplification."""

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

NODE_ID = "gr9_alg_005"

_RULE_SUMMARY = (
    "**Dividing Polynomials by Monomials and Mixed Simplification:**\n"
    "1. **Butterfly Split:** Divide EVERY numerator term by the single monomial denominator ($\\dfrac{A + B}{D} = \\dfrac{A}{D} + \\dfrac{B}{D}$). Never cancel into only one term!\n"
    "2. **Self-Cancellation:** Any non-zero term divided by itself equals $1$ (or $-1$ with a minus sign), never $0$.\n"
    "3. **Positive Exponents & Mixed Operations:** Keep leftover powers in the denominator (e.g. $\\dfrac{2}{x^2}$). Simplify fractions and distribute brackets before collecting like terms."
)

_TIER_SLOTS: dict[int, list[tuple[str, str | None]]] = {
    1: [
        ("div_binomial_by_monomial_self_cancel", "plus"),
        ("div_binomial_by_monomial_self_cancel", "minus"),
    ],
    2: [
        ("div_trinomial_two_var_monomial", None),
        ("div_poly_leaving_positive_denom", None),
    ],
    3: [
        ("mixed_div_and_neg_distribution", "pos_a"),
        ("mixed_div_and_neg_distribution", "neg_a"),
    ],
    4: [
        ("mixed_div_and_neg_distribution", "pos_a"),
        ("div_trinomial_two_var_monomial", None),
        ("div_poly_leaving_positive_denom", None),
        ("mixed_div_and_neg_distribution", "neg_a"),
        ("div_binomial_by_monomial_self_cancel", "minus"),
        ("div_poly_leaving_positive_denom", None),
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


def _fmt_signed_term(coeff: int, var_part: str) -> str:
    if coeff == 1:
        return f"+ {var_part}"
    if coeff == -1:
        return f"- {var_part}"
    if coeff > 0:
        return f"+ {coeff}{var_part}"
    return f"- {-coeff}{var_part}"


def _sample_task_params(
    task_id: str,
    rng: random.Random,
    *,
    seed: int | None = None,
    sub_variant: str | None = None,
) -> dict[str, Any]:
    if task_id == "div_binomial_by_monomial_self_cancel":
        sign_pool = (1,) if sub_variant == "plus" else (
            (-1,) if sub_variant == "minus" else (1, -1)
        )
        valid = [
            (d, q, sign_last)
            for d in (2, 3, 4, 5)
            for q in (2, 3, 4, 5, 6)
            for sign_last in sign_pool
            if d != 2 or q != 2
        ]
        d, q, sign_last = _pick_from_pool(valid, seed, rng, salt=11 if sub_variant == "plus" else 13)
        num1 = d * q
        sign_str = "+ " if sign_last == 1 else "- "
        split_line = rf"\dfrac{{{num1}x^2}}{{{d}x}} {sign_str}\dfrac{{{d}x}}{{{d}x}}"
        final_expr = f"{q}x {sign_str}1"
        return {
            "d": d,
            "q": q,
            "sign_last": sign_last,
            "num1": num1,
            "sign_str": sign_str,
            "split_line": split_line,
            "final_expr": final_expr,
        }

    if task_id == "div_trinomial_two_var_monomial":
        valid = [
            (d, q1, q2, da, db)
            for d in (2, 3, 4, 5)
            for q1 in (2, 3, 4, 5)
            for q2 in (3, 4, 6, 7)
            for da in (2, 3)
            for db in (2, 3, 4)
            if (d != 3 or q1 != 3 or q2 != 8) and (d != 5 or q1 != 2 or q2 != 3)
        ]
        d, q1, q2, da, db = _pick_from_pool(valid, seed, rng, salt=19)
        c1 = d * q1
        c2 = d * q2
        a1 = 1 + da
        b1 = 2 + db
        a2 = 2
        b2 = 2 + db + 1
        db_plus_1 = db + 1
        split_line = (
            rf"\dfrac{{{c1}a^{a1}b^{b1}}}{{{d}ab^2}} + "
            rf"\dfrac{{{c2}a^2b^{b2}}}{{{d}ab^2}} - "
            rf"\dfrac{{{d}ab^2}}{{{d}ab^2}}"
        )
        final_expr = f"{q1}a^{da}b^{db} + {q2}ab^{db_plus_1} - 1"
        return {
            "d": d,
            "q1": q1,
            "q2": q2,
            "da": da,
            "db": db,
            "c1": c1,
            "c2": c2,
            "a1": a1,
            "b1": b1,
            "a2": a2,
            "b2": b2,
            "db_plus_1": db_plus_1,
            "split_line": split_line,
            "final_expr": final_expr,
        }

    if task_id == "div_poly_leaving_positive_denom":
        valid = [
            (d, q1, q2, q3)
            for d in (2, 3, 4)
            for q1 in (3, 4, 5)
            for q2 in (2, 3, 5)
            for q3 in (2, 3, 5)
            if d != 2 or q1 != 4 or q2 != 6 or q3 != 2
        ]
        d, q1, q2, q3 = _pick_from_pool(valid, seed, rng, salt=23)
        c1 = d * q1
        c2 = d * q2
        c3 = d * q3
        split_line = rf"\dfrac{{{c1}x^3}}{{{d}x^2}} - \dfrac{{{c2}x^2}}{{{d}x^2}} - \dfrac{{{c3}}}{{{d}x^2}}"
        final_expr = rf"{q1}x - {q2} - \dfrac{{{q3}}}{{x^2}}"
        return {
            "d": d,
            "q1": q1,
            "q2": q2,
            "q3": q3,
            "c1": c1,
            "c2": c2,
            "c3": c3,
            "split_line": split_line,
            "final_expr": final_expr,
        }

    if task_id == "mixed_div_and_neg_distribution":
        valid = [
            (d, q1, q2, k, m)
            for d in (2, 3, 4)
            for q1 in (3, 4, 5)
            for q2 in (2, 3, 4)
            for k in (2, 3, 4)
            for m in (2, 3, 4, 5)
            if (q1 - k != 0)
            and (-q2 + k * m != 0)
            and (d != 3 or q1 != 2 or k != 2)
            and (d != 2 or q1 != 4 or k != 3)
            and (
                (sub_variant == "pos_a" and q1 - k > 0)
                or (sub_variant == "neg_a" and q1 - k < 0)
                or sub_variant is None
            )
        ]
        d, q1, q2, k, m = _pick_from_pool(valid, seed, rng, salt=29 if sub_variant == "pos_a" else 31)
        c1 = d * q1
        c2 = d * q2
        km = k * m
        res_a = q1 - k
        res_b = -q2 + km
        step1 = f"{q1}x^2 - {q2}x - {k}x^2 + {km}x"
        a_str = _fmt_lead_term(res_a, "x^2")
        b_str = _fmt_signed_term(res_b, "x")
        final_expr = f"{a_str} {b_str}"
        return {
            "d": d,
            "q1": q1,
            "q2": q2,
            "k": k,
            "m": m,
            "c1": c1,
            "c2": c2,
            "km": km,
            "res_a": res_a,
            "res_b": res_b,
            "step1": step1,
            "a_str": a_str,
            "b_str": b_str,
            "final_expr": final_expr,
        }

    raise ValueError(f"Unsupported task_id '{task_id}' in {NODE_ID}")


def _clean_render(
    task: dict[str, Any],
    params: dict[str, Any],
) -> tuple[str, list[str], list[str], str, list[str] | None]:
    prompt_sa, target_list, _, ledger = render_spec_templates(task, params)
    task_id = task["task_id"]

    if task_id == "div_binomial_by_monomial_self_cancel":
        d, num1, sign_str, split_line, final_expr = (
            params["d"],
            params["num1"],
            params["sign_str"],
            params["split_line"],
            params["final_expr"],
        )
        steps_sa = [
            f"Split both numerator terms over ${d}x$:",
            rf"$\dfrac{{{num1}x^2 {sign_str}{d}x}}{{{d}x}} = {split_line}$",
            rf"Simplify each fraction (note $\dfrac{{{d}x}}{{{d}x}} = 1$):",
            f"${split_line} = {final_expr}$",
        ]
        faded_prompt = f"${split_line} = \\square$"
        return prompt_sa, target_list, steps_sa, faded_prompt, ledger

    if task_id == "div_trinomial_two_var_monomial":
        d, split_line, final_expr = params["d"], params["split_line"], params["final_expr"]
        steps_sa = [
            f"Apply the Butterfly Split to all three terms over ${d}ab^2$:",
            rf"$\text{{Split}} = {split_line}$",
            "Divide coefficients and subtract exponents on matching bases:",
            rf"$\text{{Result}} = {final_expr}$",
        ]
        faded_prompt = f"${split_line} = \\square$"
        return prompt_sa, target_list, steps_sa, faded_prompt, ledger

    if task_id == "div_poly_leaving_positive_denom":
        d, split_line, final_expr = params["d"], params["split_line"], params["final_expr"]
        steps_sa = [
            f"Split each term over ${d}x^2$:",
            rf"$\text{{Split}} = {split_line}$",
            "Keep $x^2$ in the denominator of the last term:",
            rf"$\text{{Result}} = {final_expr}$",
        ]
        faded_prompt = f"${split_line} = \\square$"
        return prompt_sa, target_list, steps_sa, faded_prompt, ledger

    if task_id == "mixed_div_and_neg_distribution":
        d, c1, c2, k, m, step1, final_expr = (
            params["d"],
            params["c1"],
            params["c2"],
            params["k"],
            params["m"],
            params["step1"],
            params["final_expr"],
        )
        steps_sa = [
            f"Divide both numerator terms by ${d}x$ and distribute $-{k}$:",
            rf"$\dfrac{{{c1}x^3 - {c2}x^2}}{{{d}x}} - {k}(x^2 - {m}x) = {step1}$",
            "Collect like terms in descending powers of $x$:",
            f"${step1} = {final_expr}$",
        ]
        faded_prompt = f"${step1} = \\square$"
        return prompt_sa, target_list, steps_sa, faded_prompt, ledger

    raise ValueError(f"Unhandled task_id '{task_id}' in {NODE_ID}")


_STEP_LABELS_BY_TASK: dict[str, list[str]] = {
    "div_binomial_by_monomial_self_cancel": [
        "Apply Butterfly Split",
        "Separate each numerator term",
        "Simplify and note self-cancellation",
    ],
    "div_trinomial_two_var_monomial": [
        "Apply Butterfly Split",
        "Write each fraction separately",
        "Divide coefficients and subtract exponents",
    ],
    "div_poly_leaving_positive_denom": [
        "Apply Butterfly Split",
        "Separate each term over denominator",
        "Keep positive exponent in denominator",
    ],
    "mixed_div_and_neg_distribution": [
        "Divide polynomial and distribute",
        "Expand both parts cleanly",
        "Collect like terms in descending powers",
    ],
}


@register_node_generator(NODE_ID)
class PolynomialDivisionMixedGenerator(QuestionGenerator):
    """Atomic micro-generator for gr9_alg_005 matching blueprints/gr9_alg_005/spec.json."""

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
            make_rng(NODE_ID, cognitive_level, seed, salt=769),
            seed=twin_seed,
            sub_variant=twin_slot[1],
        )
        for retry in range(1, 15):
            if twin_params != params:
                break
            twin_params = _sample_task_params(
                twin_slot[0],
                make_rng(NODE_ID, cognitive_level, seed, salt=769 + retry),
                seed=(seed + 7 + retry) if seed is not None else None,
                sub_variant=twin_slot[1],
            )
        twin_prompt, twin_target, twin_steps, twin_faded, _ = _clean_render(twin_task, twin_params)

        misconceptions: dict[str, str] = {}

        if task_id == "div_binomial_by_monomial_self_cancel":
            d, q, sign_last, num1, final_expr = (
                params["d"],
                params["q"],
                params["sign_last"],
                params["num1"],
                params["final_expr"],
            )
            w_drop_one = f"{q}x"
            w_partial = f"{q + sign_last * d}x" if (q + sign_last * d) != q else f"{num1}x^2"
            w_num1 = f"{num1}x^2"
            w_flip = f"{q}x {'- 1' if sign_last == 1 else '+ 1'}"
            mc_options, correct_opt = build_mc_options(
                final_expr,
                [w_drop_one, w_partial, w_num1, w_flip],
                rng,
                wrap_math=True,
            )
            misconceptions[w_drop_one] = (
                f"When identical terms cancel, $\\dfrac{{{d}x}}{{{d}x}} = 1$ (never $0$)."
            )
            misconceptions[w_num1] = (
                "Never cancel the denominator into only one term of a sum! Divide BOTH numerator terms."
            )
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"Apply the Butterfly Split on Step 1: divide each numerator term separately by ${d}x$.",
                    expected_sub_answer_exprs=[params["split_line"]],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=f"Simplify both fractions on Step 2 (remember $\\dfrac{{{d}x}}{{{d}x}} = 1$).",
                    expected_sub_answer_exprs=[final_expr],
                ),
            ]

        elif task_id == "div_trinomial_two_var_monomial":
            q1, q2, da, db, db1, final_expr = (
                params["q1"],
                params["q2"],
                params["da"],
                params["db"],
                params["db_plus_1"],
                params["final_expr"],
            )
            w_drop_one = f"{q1}a^{da}b^{db} + {q2}ab^{db1}"
            w_plus_one = f"{q1}a^{da}b^{db} + {q2}ab^{db1} + 1"
            w_wrong_exp = f"{q1}a^{params['a1']}b^{params['b1']} + {q2}ab^{db1} - 1"
            mc_options, correct_opt = build_mc_options(
                final_expr,
                [w_drop_one, w_plus_one, w_wrong_exp, f"{q1}a^{da}b^{db} - {q2}ab^{db1} - 1"],
                rng,
                wrap_math=True,
            )
            misconceptions[w_drop_one] = (
                f"Do not drop the last term! $-\\dfrac{{{params['d']}ab^2}}{{{params['d']}ab^2}} = -1$, not $0$."
            )
            misconceptions[w_plus_one] = (
                f"Keep the minus sign in front of the last term: $-\\dfrac{{{params['d']}ab^2}}{{{params['d']}ab^2}} = -1$."
            )
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"Write the Butterfly Split with all three terms over ${params['d']}ab^2$ on Step 1.",
                    expected_sub_answer_exprs=[params["split_line"]],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex="Divide coefficients, subtract exponents, and keep $-1$ for the self-cancelling term on Step 2.",
                    expected_sub_answer_exprs=[final_expr],
                ),
            ]

        elif task_id == "div_poly_leaving_positive_denom":
            q1, q2, q3, final_expr = params["q1"], params["q2"], params["q3"], params["final_expr"]
            w_drop_denom = f"{q1}x - {q2} - {q3}"
            w_neg_exp = f"{q1}x - {q2} - {q3}x^-2"
            w_x_on_mid = rf"{q1}x - {q2}x - \dfrac{{{q3}}}{{x^2}}"
            mc_options, correct_opt = build_mc_options(
                final_expr,
                [w_drop_denom, w_x_on_mid, rf"{q1}x^2 - {q2} - \dfrac{{{q3}}}{{x^2}}", rf"{q1}x - {q2} + \dfrac{{{q3}}}{{x^2}}"],
                rng,
                wrap_math=True,
            )
            misconceptions[w_drop_denom] = (
                f"Keep $x^2$ in the denominator of the third term: $-\\dfrac{{{params['c3']}}}{{{params['d']}x^2}} = -\\dfrac{{{q3}}}{{x^2}}$."
            )
            misconceptions[w_neg_exp] = (
                "Leave all exponents positive by writing $x^2$ in the denominator rather than using a negative exponent."
            )
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"Split all three numerator terms over ${params['d']}x^2$ on Step 1.",
                    expected_sub_answer_exprs=[params["split_line"]],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex="Simplify each fraction on Step 2, leaving $x^2$ in the denominator of the third term.",
                    expected_sub_answer_exprs=[final_expr],
                ),
            ]

        elif task_id == "mixed_div_and_neg_distribution":
            res_a, res_b, q2, km, final_expr = (
                params["res_a"],
                params["res_b"],
                params["q2"],
                params["km"],
                params["final_expr"],
            )
            w_partial_b = -q2 - km
            w_partial = f"{params['a_str']} {_fmt_signed_term(w_partial_b, 'x')}"
            w_add_a = f"{params['q1'] + params['k']}x^2 {params['b_str']}"
            w_no_div_second = f"{params['a_str']} {_fmt_signed_term(-params['c2'] + km, 'x')}"
            mc_options, correct_opt = build_mc_options(
                final_expr,
                [w_partial, w_add_a, w_no_div_second, f"{params['a_str']} {_fmt_signed_term(-res_b, 'x')}"],
                rng,
                wrap_math=True,
            )
            misconceptions[w_partial] = (
                f"Watch the negative factor $-{params['k']}$: $-{params['k']}(-{params['m']}x) = +{km}x$."
            )
            misconceptions[w_no_div_second] = (
                f"Remember to divide BOTH numerator terms by ${params['d']}x$, not just the first term!"
            )
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"Divide both numerator terms by ${params['d']}x$ and expand $-{params['k']}(x^2 - {params['m']}x)$ on Step 1.",
                    expected_sub_answer_exprs=[params["step1"]],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex="Collect the $x^2$ and $x$ like terms in descending powers on Step 2.",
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

        worked_example = build_worked_example_from_steps(
            rule_summary_sa_latex=_RULE_SUMMARY,
            example_prompt_sa_latex=twin_prompt,
            solution_steps=twin_steps[:-1] if len(twin_steps) > 1 else twin_steps,
            faded_step_prompt_latex=twin_faded,
            faded_step_canonical_answer=twin_target[-1],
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
            required_ast_form=RequiredASTForm.ANY_EQUIVALENT,
            expect_integer=False,
        )
