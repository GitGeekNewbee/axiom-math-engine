"""Standalone micro-generator for gr9_alg_006: Factorising by Highest Common Factor (Monomial HCF)."""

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
from app.generators.spec_engine import is_perfect_square, load_node_spec
from app.notation.ast_forms import RequiredASTForm
from generators.grade9._common import (
    build_mc_options,
    build_spec_bundle,
    build_worked_example_from_steps,
    make_rng,
    render_spec_templates,
)

NODE_ID = "gr9_alg_006"

_RULE_SUMMARY = (
    "**Factorising by Highest Common Factor (Monomial HCF):**\n"
    "1. **Numbers & Variables:** Extract the largest number dividing all coefficients together with the lowest power of every shared variable.\n"
    "2. **Placeholder $1$:** When a term equals the HCF, dividing leaves $1$ (or $-1$) inside the bracket — never $0$.\n"
    "3. **Negative Leading Term:** When the first term is negative, take out a negative HCF and flip the sign of every term inside the bracket."
)

_TIER_SLOTS: dict[int, list[tuple[str, str | None]]] = {
    1: [
        ("hcf_binomial_placeholder_one", "plus"),
        ("hcf_binomial_placeholder_one", "minus"),
    ],
    2: [
        ("hcf_multivar_binomial", "plus"),
        ("hcf_trinomial_positive", None),
        ("hcf_multivar_binomial", "minus"),
        ("hcf_trinomial_positive", None),
    ],
    3: [
        ("hcf_negative_leading_trinomial", None),
    ],
    4: [
        ("hcf_negative_leading_trinomial", None),
        ("hcf_multivar_binomial", "minus"),
        ("hcf_trinomial_positive", None),
        ("hcf_negative_leading_trinomial", None),
        ("hcf_binomial_placeholder_one", "minus"),
        ("hcf_multivar_binomial", "plus"),
    ],
}


def _select_cycled_slot(
    cognitive_level: int,
    seed: int | None,
    rng: random.Random,
) -> tuple[str, str | None, int]:
    lvl = max(1, min(4, int(cognitive_level)))
    slots = _TIER_SLOTS[lvl]
    if seed is None:
        slot = rng.choice(slots)
        return slot[0], slot[1], 0
    idx = (seed - 1) % len(slots)
    slot = slots[idx]
    occ = (seed - 1) // len(slots) * slots.count(slot) + slots[:idx].count(slot)
    return slot[0], slot[1], occ


def _find_task_by_id(spec: dict[str, Any], task_id: str) -> dict[str, Any]:
    for tier in spec["difficulty_ladder"].values():
        for task in tier["tasks"]:
            if task["task_id"] == task_id:
                return task
    raise KeyError(f"Task '{task_id}' not found in {NODE_ID} spec.json")


def _pick_from_pool(
    pool: list[Any],
    seed: int | None,
    rng: random.Random,
    salt: int,
    occ: int = 0,
) -> Any:
    if seed is None:
        return rng.choice(pool)
    order = list(pool)
    random.Random(f"{NODE_ID}:pool:{salt}").shuffle(order)
    return order[(occ + salt) % len(order)]


def _sample_task_params(
    task_id: str,
    rng: random.Random,
    *,
    seed: int | None = None,
    sub_variant: str | None = None,
    occ: int = 0,
) -> dict[str, Any]:
    if task_id == "hcf_binomial_placeholder_one":
        sign_pool = (
            (1,)
            if sub_variant == "plus"
            else ((-1,) if sub_variant == "minus" else (1, -1))
        )
        valid = [
            (h, k, sign, var)
            for h in (2, 3, 4, 5, 6, 7)
            for k in (2, 3, 4, 5)
            for sign in sign_pool
            for var in ("x", "y", "m", "p")
            if h != 1
        ]
        h, k, sign, var = _pick_from_pool(
            valid,
            seed,
            rng,
            salt=11 if sub_variant == "plus" else 13,
            occ=occ,
        )
        c1 = h * k
        sign_str = "+" if sign == 1 else "-"
        expr_latex = f"{c1}{var}^2 {sign_str} {h}{var}"
        expected = f"{h}{var}({k}{var} {sign_str} 1)"
        return {
            "h": h,
            "k": k,
            "sign": sign,
            "var": var,
            "c1": c1,
            "sign_str": sign_str,
            "expr_latex": expr_latex,
            "expected": expected,
        }

    if task_id == "hcf_multivar_binomial":
        sign_pool = (
            (1,)
            if sub_variant == "plus"
            else ((-1,) if sub_variant == "minus" else (1, -1))
        )
        valid = [
            (h, p, q, sign)
            for h in (2, 3, 4, 6, 7)
            for p in (2, 3, 5)
            for q in (2, 3, 4, 5)
            for sign in sign_pool
            if math.gcd(p, q) == 1
            and p != q
            and (h != 3 or p != 2 or q != 3)
            and (h != 5 or p != 2 or q != 3)
        ]
        h, p, q, sign = _pick_from_pool(
            valid,
            seed,
            rng,
            salt=17 if sub_variant == "plus" else 19,
            occ=occ,
        )
        c1 = h * p
        c2 = h * q
        sign_str = "+" if sign == 1 else "-"
        expr_latex = f"{c1}a^2b {sign_str} {c2}ab^2"
        expected = f"{h}ab({p}a {sign_str} {q}b)"
        return {
            "h": h,
            "p": p,
            "q": q,
            "sign": sign,
            "c1": c1,
            "c2": c2,
            "sign_str": sign_str,
            "expr_latex": expr_latex,
            "expected": expected,
        }

    if task_id == "hcf_trinomial_positive":
        valid = [
            (h, a, b, c)
            for h in (2, 3, 6, 7)
            for a in (1, 2, 3)
            for b in (2, 3, 5)
            for c in (1, 2, 3, 5)
            if math.gcd(math.gcd(a, b), c) == 1
            and not is_perfect_square(b * b - 4 * a * c)
            and (h != 5 or a != 1 or b != 2 or c != 3)
            and (h != 4 or a != 1 or b != 2 or c != 3)
        ]
        h, a, b, c = _pick_from_pool(valid, seed, rng, salt=23, occ=occ)
        c1 = h * a
        c2 = h * b
        c3 = h * c
        t1_in = "x^2" if a == 1 else f"{a}x^2"
        expr_latex = f"{c1}x^3 - {c2}x^2 + {c3}x"
        expected = f"{h}x({t1_in} - {b}x + {c})"
        return {
            "h": h,
            "a": a,
            "b": b,
            "c": c,
            "c1": c1,
            "c2": c2,
            "c3": c3,
            "t1_in": t1_in,
            "expr_latex": expr_latex,
            "expected": expected,
        }

    if task_id == "hcf_negative_leading_trinomial":
        valid = [
            (h, a, c)
            for h in (2, 3, 5, 6)
            for a in (2, 3, 4)
            for c in (2, 3, 5)
            if math.gcd(a, c) == 1 and (h != 4 or a != 3 or c != 2)
        ]
        h, a, c = _pick_from_pool(valid, seed, rng, salt=29, occ=occ)
        c1 = h * a
        c2 = h
        c3 = h * c
        expr_latex = f"-{c1}x^3 + {c2}x^2 - {c3}x"
        expected = f"-{h}x({a}x^2 - x + {c})"
        return {
            "h": h,
            "a": a,
            "c": c,
            "c1": c1,
            "c2": c2,
            "c3": c3,
            "expr_latex": expr_latex,
            "expected": expected,
        }

    raise ValueError(f"Unsupported task_id '{task_id}' in {NODE_ID}")


def _clean_render(
    task: dict[str, Any],
    params: dict[str, Any],
) -> tuple[str, list[str], list[str], list[str], list[str], str, list[str] | None]:
    prompt_sa, target_list, steps_sa, ledger = render_spec_templates(task, params)
    task_id = task["task_id"]

    if task_id == "hcf_binomial_placeholder_one":
        h, k, var, c1, sign_str, expr_latex = (
            params["h"],
            params["k"],
            params["var"],
            params["c1"],
            params["sign_str"],
            params["expr_latex"],
        )
        we_steps = [
            f"$\\text{{HCF}} = {h}{var}$",
            f"Divide ${c1}{var}^2$ by ${h}{var}$ to leave ${k}{var}$, and divide ${sign_str}{h}{var}$ by ${h}{var}$ to keep placeholder ${sign_str}1$.",
        ]
        we_labels = ["Identify the full HCF", "Divide each term by the HCF"]
        faded_prompt = f"${expr_latex} = \\square$"
        return prompt_sa, target_list, steps_sa, we_steps, we_labels, faded_prompt, ledger

    if task_id == "hcf_multivar_binomial":
        h, p, q, sign_str, expr_latex = (
            params["h"],
            params["p"],
            params["q"],
            params["sign_str"],
            params["expr_latex"],
        )
        we_steps = [
            f"$\\text{{HCF}} = {h}ab$",
            f"Divide both terms by ${h}ab$ to leave ${p}a$ and ${sign_str}{q}b$ inside the bracket.",
        ]
        we_labels = ["Combine numerical and variable HCF", "Divide each term by the HCF"]
        faded_prompt = f"${expr_latex} = \\square$"
        return prompt_sa, target_list, steps_sa, we_steps, we_labels, faded_prompt, ledger

    if task_id == "hcf_trinomial_positive":
        h, t1_in, b, c, expr_latex = (
            params["h"],
            params["t1_in"],
            params["b"],
            params["c"],
            params["expr_latex"],
        )
        we_steps = [
            f"$\\text{{HCF}} = {h}x$",
            f"Divide all three terms by ${h}x$ to leave ${t1_in}$, $-{b}x$, and $+{c}$ inside the bracket.",
        ]
        we_labels = ["Find the full monomial HCF", "Divide all three terms"]
        faded_prompt = f"${expr_latex} = \\square$"
        return prompt_sa, target_list, steps_sa, we_steps, we_labels, faded_prompt, ledger

    if task_id == "hcf_negative_leading_trinomial":
        h, a, c, expr_latex = params["h"], params["a"], params["c"], params["expr_latex"]
        we_steps = [
            f"$\\text{{HCF}} = -{h}x$",
            f"Divide every term by $-{h}x$ and flip every sign to leave ${a}x^2$, $-x$, and $+{c}$ inside the bracket.",
        ]
        we_labels = ["Include the negative sign in the HCF", "Divide and flip every sign"]
        faded_prompt = f"${expr_latex} = \\square$"
        return prompt_sa, target_list, steps_sa, we_steps, we_labels, faded_prompt, ledger

    raise ValueError(f"Unhandled task_id '{task_id}' in {NODE_ID}")


@register_node_generator(NODE_ID)
class FactoriseHcfGenerator(QuestionGenerator):
    """Atomic micro-generator for gr9_alg_006 matching blueprints/gr9_alg_006/spec.json."""

    def generate(
        self,
        node: NodeRecord,
        cognitive_level: int = 2,
        seed: int | None = None,
        is_placement_mc: bool = False,
    ) -> GeneratedProblemBundle:
        spec = load_node_spec(NODE_ID)
        rng = make_rng(NODE_ID, cognitive_level, seed)
        task_id, sub_variant, occ = _select_cycled_slot(cognitive_level, seed, rng)
        task = _find_task_by_id(spec, task_id)

        params = _sample_task_params(
            task_id, rng, seed=seed, sub_variant=sub_variant, occ=occ
        )
        prompt_sa, target_list, steps_sa, _, _, _, ledger = _clean_render(task, params)

        # Anti-spoiler twin worked example
        lvl = max(1, min(4, int(cognitive_level)))
        alt_slots = [s for s in _TIER_SLOTS[lvl] if s != (task_id, sub_variant)] or [
            (task_id, sub_variant)
        ]
        twin_slot = alt_slots[occ % len(alt_slots)]
        twin_task = _find_task_by_id(spec, twin_slot[0])
        twin_seed = (seed + 5) if seed is not None else None
        twin_occ = occ + 3
        twin_params = _sample_task_params(
            twin_slot[0],
            make_rng(NODE_ID, cognitive_level, seed, salt=811),
            seed=twin_seed,
            sub_variant=twin_slot[1],
            occ=twin_occ,
        )
        for retry in range(1, 15):
            if twin_params != params:
                break
            twin_params = _sample_task_params(
                twin_slot[0],
                make_rng(NODE_ID, cognitive_level, seed, salt=811 + retry),
                seed=(seed + 5 + retry) if seed is not None else None,
                sub_variant=twin_slot[1],
                occ=twin_occ + retry,
            )
        (
            twin_prompt,
            twin_target,
            _,
            twin_we_steps,
            twin_we_labels,
            twin_faded,
            _,
        ) = _clean_render(twin_task, twin_params)

        misconceptions: dict[str, str] = {}

        if task_id == "hcf_binomial_placeholder_one":
            h, k, sign, var, c1, sign_str, expected = (
                params["h"],
                params["k"],
                params["sign"],
                params["var"],
                params["c1"],
                params["sign_str"],
                params["expected"],
            )
            opp_sign = "-" if sign == 1 else "+"
            w_drop_one = f"{h}{var}({k}{var})"
            w_partial_var = f"{var}({c1}{var} {sign_str} {h})"
            w_partial_num = f"{h}({k}{var}^2 {sign_str} {var})"
            w_flip = f"{h}{var}({k}{var} {opp_sign} 1)"
            mc_options, correct_opt = build_mc_options(
                expected,
                [w_drop_one, w_partial_var, w_partial_num, w_flip],
                rng,
                wrap_math=True,
            )
            misconceptions[f"{h}*{var}*({k}*{var})"] = (
                f"Do not drop the placeholder $1$! Dividing ${h}{var}$ by ${h}{var}$ leaves $1$, never $0$."
            )
            misconceptions[f"{h}*{var}*({k}*{var} {opp_sign} 1)"] = (
                f"Keep the original sign between the two terms inside the bracket."
            )
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"First find the full HCF (both number and variable) of ${c1}{var}^2$ and ${h}{var}$.",
                    expected_sub_answer_exprs=[f"{h}{var}"],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=f"Divide each term by ${h}{var}$, keeping placeholder $1$ on the second term.",
                    expected_sub_answer_exprs=[expected],
                ),
            ]

        elif task_id == "hcf_multivar_binomial":
            h, p, q, sign, c1, c2, sign_str, expected = (
                params["h"],
                params["p"],
                params["q"],
                params["sign"],
                params["c1"],
                params["c2"],
                params["sign_str"],
                params["expected"],
            )
            opp_sign = "-" if sign == 1 else "+"
            w_partial_num = f"{h}({p}a^2b {sign_str} {q}ab^2)"
            w_partial_var = f"ab({c1}a {sign_str} {c2}b)"
            w_flip = f"{h}ab({p}a {opp_sign} {q}b)"
            w_wrong_pow = f"{h}a^2b^2({p}a {sign_str} {q}b)"
            mc_options, correct_opt = build_mc_options(
                expected,
                [w_partial_num, w_partial_var, w_flip, w_wrong_pow],
                rng,
                wrap_math=True,
            )
            misconceptions[f"{h}*a**2*b**2*({p}*a {sign_str} {q}*b)"] = (
                "Extract the LOWEST power of each common variable ($ab$), not the highest power ($a^2b^2$)."
            )
            misconceptions[f"{h}*a*b*({p}*a {opp_sign} {q}*b)"] = (
                "Check the sign between the two terms inside the bracket."
            )
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"Combine the numerical HCF of ${c1}$ and ${c2}$ with the lowest powers of $a$ and $b$.",
                    expected_sub_answer_exprs=[f"{h}ab"],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=f"Divide ${c1}a^2b$ and ${sign_str}{c2}ab^2$ by ${h}ab$ to complete the bracket.",
                    expected_sub_answer_exprs=[expected],
                ),
            ]

        elif task_id == "hcf_trinomial_positive":
            h, a, b, c, c1, c2, c3, t1_in, expected = (
                params["h"],
                params["a"],
                params["b"],
                params["c"],
                params["c1"],
                params["c2"],
                params["c3"],
                params["t1_in"],
                params["expected"],
            )
            w_partial_num = f"{h}({t1_in[:-1]}^3 - {b}x^2 + {c}x)" if a > 1 else f"{h}(x^3 - {b}x^2 + {c}x)"
            w_partial_var = f"x({c1}x^2 - {c2}x + {c3})"
            w_sign = f"{h}x({t1_in} + {b}x + {c})"
            w_drop_const = f"{h}x({t1_in} - {b}x)"
            mc_options, correct_opt = build_mc_options(
                expected,
                [w_partial_num, w_partial_var, w_sign, w_drop_const],
                rng,
                wrap_math=True,
            )
            misconceptions[f"{h}*x*({a}*x**2 + {b}*x + {c})"] = (
                f"Keep the minus sign on the middle term: $-{c2}x^2 \\div {h}x = -{b}x$."
            )
            misconceptions[f"{h}*x*({a}*x**2 - {b}*x)"] = (
                f"Do not drop the last term! Dividing ${c3}x$ by ${h}x$ leaves $+{c}$."
            )
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"Find the numerical HCF of ${c1}$, ${c2}$, and ${c3}$, together with the lowest power of $x$.",
                    expected_sub_answer_exprs=[f"{h}x"],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=f"Divide all three terms by ${h}x$ to write the complete factorised product.",
                    expected_sub_answer_exprs=[expected],
                ),
            ]

        elif task_id == "hcf_negative_leading_trinomial":
            h, a, c, c1, c2, c3, expected = (
                params["h"],
                params["a"],
                params["c"],
                params["c1"],
                params["c2"],
                params["c3"],
                params["expected"],
            )
            w_no_flip = f"-{h}x({a}x^2 + x - {c})"
            w_partial_flip = f"-{h}x({a}x^2 - x - {c})"
            w_drop_mid = f"-{h}x({a}x^2 + {c})"
            w_pos_hcf = f"{h}x({a}x^2 - x + {c})"
            mc_options, correct_opt = build_mc_options(
                expected,
                [w_no_flip, w_partial_flip, w_drop_mid, w_pos_hcf],
                rng,
                wrap_math=True,
            )
            misconceptions[f"-{h}*x*({a}*x**2 + x - {c})"] = (
                "Taking out a negative HCF flips EVERY sign inside the bracket!"
            )
            misconceptions[f"-{h}*x*({a}*x**2 - x - {c})"] = (
                f"Remember that dividing a negative by a negative gives a positive: $-{c3}x \\div (-{h}x) = +{c}$."
            )
            misconceptions[f"-{h}*x*({a}*x**2 + {c})"] = (
                f"Keep the middle term! $+{c2}x^2 \\div (-{h}x) = -x$, not $0$."
            )
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"Because the leading term $-{c1}x^3$ is negative, include the minus sign in the HCF.",
                    expected_sub_answer_exprs=[f"-{h}x"],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=f"Divide each term by $-{h}x$, flipping every sign inside the bracket.",
                    expected_sub_answer_exprs=[expected],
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
            solution_steps=twin_we_steps,
            faded_step_prompt_latex=twin_faded,
            faded_step_canonical_answer=twin_target[0],
            notebook_title=spec["title"],
            step_labels=twin_we_labels,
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
            required_ast_form=RequiredASTForm.FACTORED_PRODUCT,
            expect_integer=False,
        )
