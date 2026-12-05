"""Standalone micro-generator for gr9_alg_007: Common Bracket, Sign-Change and Grouping in Pairs."""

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
from app.generators.spec_engine import load_node_spec
from app.notation.ast_forms import RequiredASTForm
from generators.grade9._common import (
    build_mc_options,
    build_spec_bundle,
    build_worked_example_from_steps,
    make_rng,
    render_spec_templates,
)

NODE_ID = "gr9_alg_007"

_RULE_SUMMARY = (
    "**Common Bracket, Sign-Change and Grouping in Pairs:**\n"
    "1. **Common Bracket:** Extract an identical bracket to the front and place the outside coefficients in a second bracket: $a(x + y) + b(x + y) = (x + y)(a + b)$.\n"
    "2. **Sign-Change Rule:** Only reversed subtraction brackets change sign: $(b - a) = -(a - b)$, flipping the outside sign. Addition is commutative: $(b + a) = (a + b)$ needs **no** sign change.\n"
    "3. **Grouping in Pairs:** Mini-factorise the first two terms and the last two terms (taking a negative HCF if the third term is negative), then extract the common bracket."
)

_TIER_SLOTS: dict[int, list[tuple[str, str | None]]] = {
    1: [
        ("grp_common_binomial_bracket", "plus"),
        ("grp_common_binomial_bracket", "minus"),
    ],
    2: [
        ("grp_sign_change_bracket", "plus"),
        ("grp_four_terms_in_pairs", None),
        ("grp_sign_change_bracket", "minus"),
        ("grp_four_terms_in_pairs", None),
    ],
    3: [
        ("grp_commutative_addition_trap", None),
    ],
    4: [
        ("grp_commutative_addition_trap", None),
        ("grp_sign_change_bracket", "minus"),
        ("grp_four_terms_in_pairs", None),
        ("grp_commutative_addition_trap", None),
        ("grp_common_binomial_bracket", "minus"),
        ("grp_sign_change_bracket", "plus"),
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
    if task_id == "grp_common_binomial_bracket":
        sign_pool = (
            (1,)
            if sub_variant == "plus"
            else ((-1,) if sub_variant == "minus" else (1, -1))
        )
        valid = [
            (p, q, k, sign)
            for p in (2, 3, 4, 5, 7)
            for q in (2, 3, 5, 6)
            for k in (2, 3, 4, 5)
            for sign in sign_pool
            if math.gcd(p, q) == 1
        ]
        p, q, k, sign = _pick_from_pool(
            valid,
            seed,
            rng,
            salt=11 if sub_variant == "plus" else 13,
            occ=occ,
        )
        sign_str = "+" if sign == 1 else "-"
        expr_latex = f"{p}x(a + {k}b) {sign_str} {q}(a + {k}b)"
        expected = f"(a + {k}b)({p}x {sign_str} {q})"
        return {
            "p": p,
            "q": q,
            "k": k,
            "sign": sign,
            "sign_str": sign_str,
            "expr_latex": expr_latex,
            "expected": expected,
        }

    if task_id == "grp_sign_change_bracket":
        sign_pool = (
            (1,)
            if sub_variant == "plus"
            else ((-1,) if sub_variant == "minus" else (1, -1))
        )
        valid = [
            (p, q, k, sign)
            for p in (2, 3, 4, 6, 7)
            for q in (2, 3, 5, 7)
            for k in (2, 3, 4, 5, 6)
            for sign in sign_pool
            if math.gcd(p, q) == 1 and (p != 5 or k != 2)
        ]
        p, q, k, sign = _pick_from_pool(
            valid,
            seed,
            rng,
            salt=17 if sub_variant == "plus" else 19,
            occ=occ,
        )
        s1 = "+" if sign == 1 else "-"
        s2 = "-" if sign == 1 else "+"
        expr_latex = f"{p}a(x - {k}) {s1} {q}b({k} - x)"
        step1 = f"{p}a(x - {k}) {s2} {q}b(x - {k})"
        final_expr = f"(x - {k})({p}a {s2} {q}b)"
        return {
            "p": p,
            "q": q,
            "k": k,
            "sign": sign,
            "s1": s1,
            "s2": s2,
            "expr_latex": expr_latex,
            "step1": step1,
            "final_expr": final_expr,
        }

    if task_id == "grp_four_terms_in_pairs":
        valid = [
            (a, b, c)
            for a in (2, 3, 4, 5)
            for b in (2, 3, 5, 7)
            for c in (2, 3, 4, 5)
            if math.gcd(a, b) == 1 and (a != 1 or b != 2 or c != 3)
        ]
        a, b, c = _pick_from_pool(valid, seed, rng, salt=23, occ=occ)
        ac = a * c
        bc = b * c
        expr_latex = f"{a}x^2 + {ac}x - {b}x - {bc}"
        step1 = f"{a}x(x + {c}) - {b}(x + {c})"
        final_expr = f"(x + {c})({a}x - {b})"
        return {
            "a": a,
            "b": b,
            "c": c,
            "ac": ac,
            "bc": bc,
            "expr_latex": expr_latex,
            "step1": step1,
            "final_expr": final_expr,
        }

    if task_id == "grp_commutative_addition_trap":
        valid = [
            (p, q)
            for p in (2, 3, 5, 7)
            for q in (3, 4, 5, 7, 9)
            if math.gcd(p, q) == 1
        ]
        p, q = _pick_from_pool(valid, seed, rng, salt=29, occ=occ)
        expr_latex = f"{p}m(a + b) - {q}(b + a)"
        step1 = f"{p}m(a + b) - {q}(a + b)"
        final_expr = f"(a + b)({p}m - {q})"
        return {
            "p": p,
            "q": q,
            "expr_latex": expr_latex,
            "step1": step1,
            "final_expr": final_expr,
        }

    raise ValueError(f"Unsupported task_id '{task_id}' in {NODE_ID}")


def _clean_render(
    task: dict[str, Any],
    params: dict[str, Any],
) -> tuple[str, list[str], list[str], list[str], list[str], str, list[str] | None]:
    prompt_sa, target_list, steps_sa, ledger = render_spec_templates(task, params)
    task_id = task["task_id"]

    if task_id == "grp_common_binomial_bracket":
        k, expr_latex = params["k"], params["expr_latex"]
        we_steps = [
            f"$\\text{{Common bracket}} = (a + {k}b)$",
            f"Pull $(a + {k}b)$ to the front and group the outside terms inside the second bracket.",
        ]
        we_labels = ["Recognise the shared bracket", "Group the outside terms"]
        faded_prompt = f"${expr_latex} = \\square$"
        return prompt_sa, target_list, steps_sa, we_steps, we_labels, faded_prompt, ledger

    if task_id == "grp_sign_change_bracket":
        k, s1, s2, expr_latex, step1 = (
            params["k"],
            params["s1"],
            params["s2"],
            params["expr_latex"],
            params["step1"],
        )
        we_steps = [
            f"Replace $({k} - x)$ with $-(x - {k})$, reversing the outside ${s1}$ sign to ${s2}$:",
            f"${expr_latex} = {step1}$",
        ]
        we_labels = ["Apply the sign-change rule", "Rewrite with matching brackets"]
        faded_prompt = f"${step1} = \\square$"
        return prompt_sa, target_list, steps_sa, we_steps, we_labels, faded_prompt, ledger

    if task_id == "grp_four_terms_in_pairs":
        a, b, c, expr_latex, step1 = (
            params["a"],
            params["b"],
            params["c"],
            params["expr_latex"],
            params["step1"],
        )
        we_steps = [
            f"Extract ${a}x$ from the first pair and $-{b}$ from the second pair so both brackets match $(x + {c})$:",
            f"${expr_latex} = {step1}$",
        ]
        we_labels = ["Mini-factorise each pair", "Expose the common bracket"]
        faded_prompt = f"${step1} = \\square$"
        return prompt_sa, target_list, steps_sa, we_steps, we_labels, faded_prompt, ledger

    if task_id == "grp_commutative_addition_trap":
        expr_latex, step1 = params["expr_latex"], params["step1"]
        we_steps = [
            "Addition is commutative, so $(b + a) = (a + b)$ with no outside sign change:",
            f"${expr_latex} = {step1}$",
        ]
        we_labels = ["Check addition commutativity", "Rewrite with matching brackets"]
        faded_prompt = f"${step1} = \\square$"
        return prompt_sa, target_list, steps_sa, we_steps, we_labels, faded_prompt, ledger

    raise ValueError(f"Unhandled task_id '{task_id}' in {NODE_ID}")


@register_node_generator(NODE_ID)
class FactoriseGroupingGenerator(QuestionGenerator):
    """Atomic micro-generator for gr9_alg_007 matching blueprints/gr9_alg_007/spec.json."""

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
            make_rng(NODE_ID, cognitive_level, seed, salt=821),
            seed=twin_seed,
            sub_variant=twin_slot[1],
            occ=twin_occ,
        )
        for retry in range(1, 15):
            if twin_params != params:
                break
            twin_params = _sample_task_params(
                twin_slot[0],
                make_rng(NODE_ID, cognitive_level, seed, salt=821 + retry),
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

        if task_id == "grp_common_binomial_bracket":
            p, q, k, sign, sign_str, expected = (
                params["p"],
                params["q"],
                params["k"],
                params["sign"],
                params["sign_str"],
                params["expected"],
            )
            opp_sign = "-" if sign == 1 else "+"
            w_opp = f"(a + {k}b)({p}x {opp_sign} {q})"
            w_sq = f"(a + {k}b)^2({p}x {sign_str} {q})"
            w_drop_q = f"(a + {k}b)({p}x)"
            w_add = f"(a + {k}b) + ({p}x {sign_str} {q})"
            mc_options, correct_opt = build_mc_options(
                expected,
                [w_opp, w_sq, w_drop_q, w_add],
                rng,
                wrap_math=True,
            )
            misconceptions[f"(a + {k}*b)**2*({p}*x {sign_str} {q})"] = (
                f"When extracting the common bracket $(a + {k}b)$, write it ONCE in front, not squared!"
            )
            misconceptions[f"(a + {k}*b)*({p}*x {opp_sign} {q})"] = (
                "Keep the exact outside sign between the remaining terms in the second bracket."
            )
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"Identify the identical binomial bracket shared by both terms.",
                    expected_sub_answer_exprs=[f"a + {k}b"],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=f"Write $(a + {k}b)$ once in front and place ${p}x {sign_str} {q}$ in the second bracket.",
                    expected_sub_answer_exprs=[expected],
                ),
            ]

        elif task_id == "grp_sign_change_bracket":
            p, q, k, s1, s2, step1, final_expr = (
                params["p"],
                params["q"],
                params["k"],
                params["s1"],
                params["s2"],
                params["step1"],
                params["final_expr"],
            )
            w_no_flip = f"(x - {k})({p}a {s1} {q}b)"
            w_wrong_b = f"(x + {k})({p}a {s2} {q}b)"
            w_sq = f"(x - {k})^2({p}a {s2} {q}b)"
            mc_options, correct_opt = build_mc_options(
                final_expr,
                [w_no_flip, w_wrong_b, w_sq, step1],
                rng,
                wrap_math=True,
            )
            misconceptions[w_no_flip] = (
                f"Reversing $({k} - x)$ into $(x - {k})$ must also flip the outside sign from ${s1}$ to ${s2}$!"
            )
            misconceptions[w_sq] = (
                f"Extract $(x - {k})$ only once as the common bracket, not squared."
            )
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"Step 1: Replace $({k} - x)$ with $-(x - {k})$ and reverse the outside sign before writing the matching-bracket line.",
                    expected_sub_answer_exprs=[step1],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=f"Step 2: Pull out the common bracket $(x - {k})$ to form a product of two brackets.",
                    expected_sub_answer_exprs=[final_expr],
                ),
            ]

        elif task_id == "grp_four_terms_in_pairs":
            a, b, c, step1, final_expr = (
                params["a"],
                params["b"],
                params["c"],
                params["step1"],
                params["final_expr"],
            )
            w_plus_b = f"(x + {c})({a}x + {b})"
            w_minus_c = f"(x - {c})({a}x - {b})"
            w_unfactored_step1 = step1
            mc_options, correct_opt = build_mc_options(
                final_expr,
                [w_plus_b, w_minus_c, w_unfactored_step1, f"(x - {c})({a}x + {b})"],
                rng,
                wrap_math=True,
            )
            misconceptions[w_plus_b] = (
                f"Check the sign of the second pair's HCF: taking out $-{b}$ gives $({a}x - {b})$, not $({a}x + {b})$."
            )
            misconceptions[w_minus_c] = (
                f"Dividing $-{params['bc']}$ by $-{b}$ gives $+{c}$, so the common bracket is $(x + {c})$."
            )
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"Step 1: Extract ${a}x$ from the first pair and $-{b}$ from the second pair.",
                    expected_sub_answer_exprs=[step1],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=f"Step 2: Extract the shared bracket $(x + {c})$ to write the final product.",
                    expected_sub_answer_exprs=[final_expr],
                ),
            ]

        elif task_id == "grp_commutative_addition_trap":
            p, q, step1, final_expr = (
                params["p"],
                params["q"],
                params["step1"],
                params["final_expr"],
            )
            w_false_flip = f"(a + b)({p}m + {q})"
            w_minus_br = f"(a - b)({p}m - {q})"
            w_sq = f"(a + b)^2({p}m - {q})"
            mc_options, correct_opt = build_mc_options(
                final_expr,
                [w_false_flip, w_minus_br, w_sq, step1],
                rng,
                wrap_math=True,
            )
            misconceptions[w_false_flip] = (
                "Addition is commutative: $(b + a) = (a + b)$ without changing the outside minus sign!"
            )
            misconceptions[w_minus_br] = (
                "Both brackets are sums $(a + b)$; do not change the plus sign inside the bracket."
            )
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex="Step 1: Rewrite $(b + a)$ as $(a + b)$ without changing the outside minus sign.",
                    expected_sub_answer_exprs=[step1],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex="Step 2: Extract the common bracket $(a + b)$ to complete the factorisation.",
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
            solution_steps=twin_we_steps,
            faded_step_prompt_latex=twin_faded,
            faded_step_canonical_answer=twin_target[-1],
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
