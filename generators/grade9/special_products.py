"""Standalone micro-generator for gr9_alg_004: Special Products (Squaring Binomials and Difference of Two Squares)."""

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

NODE_ID = "gr9_alg_004"

_RULE_SUMMARY = (
    "**Special Products (Squaring Binomials & Difference of Two Squares):**\n"
    "1. **Square–Double–Square (S-D-S):** $(T_1 \\pm T_2)^2 = T_1^2 \\pm 2T_1T_2 + T_2^2$. Never drop the middle term! The last term is always positive.\n"
    "2. **Difference of Two Squares:** $(a + b)(a - b) = a^2 - b^2$ (middle terms cancel).\n"
    "3. **Outer minus sign:** For $-(x - a)^2$, expand inside brackets FIRST ($-(x^2 - 2ax + a^2)$), then flip ALL three signs."
)

_TIER_SLOTS: dict[int, list[tuple[str, str | None]]] = {
    1: [
        ("spec_prod_square_monic", "pos_a"),
        ("spec_prod_sum_diff_monic", None),
        ("spec_prod_square_monic", "neg_a"),
        ("spec_prod_sum_diff_monic", None),
    ],
    2: [
        ("spec_prod_square_coeff", None),
        ("spec_prod_sum_diff_two_var", None),
    ],
    3: [
        ("spec_prod_neg_outside_square", None),
    ],
    4: [
        ("spec_prod_neg_outside_square", None),
        ("spec_prod_square_coeff", None),
        ("spec_prod_sum_diff_two_var", None),
        ("spec_prod_neg_outside_square", None),
        ("spec_prod_square_monic", "neg_a"),
        ("spec_prod_sum_diff_monic", None),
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
    if task_id == "spec_prod_square_monic":
        a_pool = (2, 3, 5, 6, 7, 8, 9) if sub_variant == "pos_a" else (
            (-9, -8, -7, -3, -2) if sub_variant == "neg_a" else (-9, -8, -7, -3, -2, 2, 3, 5, 6, 7, 8, 9)
        )
        valid = [a for a in a_pool if a not in (4, -5, -6)]
        a = _pick_from_pool(valid, seed, rng, salt=11 if sub_variant == "pos_a" else 13)
        mid = 2 * a
        sq = a * a
        a_str = f"+ {a}" if a > 0 else f"- {-a}"
        mid_str = f"+ {mid}x" if mid > 0 else f"- {-mid}x"
        expected = f"x^2 {mid_str} + {sq}"
        return {
            "a": a,
            "mid": mid,
            "sq": sq,
            "a_str": a_str,
            "mid_str": mid_str,
            "expected": expected,
        }

    if task_id == "spec_prod_sum_diff_monic":
        valid = [a for a in (3, 4, 5, 6, 8, 9, 10, 11) if a not in (7, 2)]
        a = _pick_from_pool(valid, seed, rng, salt=17)
        return {
            "a": a,
            "sq": a * a,
        }

    if task_id == "spec_prod_square_coeff":
        valid = [
            (a, b)
            for a in (2, 3, 4, 5)
            for b in (-5, -4, -3, -1, 1, 2, 4, 5)
            if (a != 3 or b != -2) and (a != 2 or b != 3)
        ]
        a, b = _pick_from_pool(valid, seed, rng, salt=19)
        a_sq = a * a
        mid = 2 * a * b
        b_sq = b * b
        b_str = f"+ {b}" if b > 0 else f"- {-b}"
        mid_str = f"+ {mid}x" if mid > 0 else f"- {-mid}x"
        expected = f"{a_sq}x^2 {mid_str} + {b_sq}"
        return {
            "a": a,
            "b": b,
            "a_sq": a_sq,
            "mid": mid,
            "b_sq": b_sq,
            "b_str": b_str,
            "mid_str": mid_str,
            "expected": expected,
        }

    if task_id == "spec_prod_sum_diff_two_var":
        valid = [
            (a, b)
            for a in (2, 3, 4, 5, 6)
            for b in (2, 3, 4, 5, 7)
            if a != b and (a != 2 or b != 5) and (a != 4 or b != 3)
        ]
        a, b = _pick_from_pool(valid, seed, rng, salt=23)
        return {
            "a": a,
            "b": b,
            "a_sq": a * a,
            "b_sq": b * b,
        }

    if task_id == "spec_prod_neg_outside_square":
        valid = [a for a in (2, 3, 4, 7, 8) if a not in (5, 6)]
        a = _pick_from_pool(valid, seed, rng, salt=29)
        two_a = 2 * a
        a_sq = a * a
        expected = f"-x^2 + {two_a}x - {a_sq}"
        return {
            "a": a,
            "two_a": two_a,
            "a_sq": a_sq,
            "expected": expected,
        }

    raise ValueError(f"Unsupported task_id '{task_id}' in {NODE_ID}")


def _clean_render(
    task: dict[str, Any],
    params: dict[str, Any],
) -> tuple[str, list[str], list[str], str, list[str] | None]:
    prompt_sa, target_list, steps_sa, ledger = render_spec_templates(task, params)
    task_id = task["task_id"]

    if task_id == "spec_prod_square_monic":
        a, a_str, sq, expected = params["a"], params["a_str"], params["sq"], params["expected"]
        sign_mid = "+" if a > 0 else "-"
        abs_a = abs(a)
        steps_sa = [
            f"Apply S-D-S: square $x$, double the product, and square ${a}$:",
            f"$(x {a_str})^2 = x^2 {sign_mid} 2(x)({abs_a}) + ({a})^2$",
            f"$(x {a_str})^2 = {expected}$",
        ]
        faded_prompt = f"$x^2 {sign_mid} 2(x)({abs_a}) + ({a})^2 = \\square$"
        return prompt_sa, target_list, steps_sa, faded_prompt, ledger

    if task_id == "spec_prod_sum_diff_monic":
        a, sq = params["a"], params["sq"]
        steps_sa = [
            "Identical brackets with opposite signs give a Difference of Two Squares:",
            f"$(x + {a})(x - {a}) = x^2 - {a}^2$",
            f"$(x + {a})(x - {a}) = x^2 - {sq}$",
        ]
        faded_prompt = f"$x^2 - {a}^2 = \\square$"
        return prompt_sa, target_list, steps_sa, faded_prompt, ledger

    if task_id == "spec_prod_square_coeff":
        a, b, b_str, a_sq, mid, b_sq, expected = (
            params["a"],
            params["b"],
            params["b_str"],
            params["a_sq"],
            params["mid"],
            params["b_sq"],
            params["expected"],
        )
        sign_mid = "+" if b > 0 else "-"
        abs_b = abs(b)
        steps_sa = [
            f"Apply S-D-S: square ${a}x$ (${a_sq}x^2$), double product (${mid}x$), square ${b}$ ($+{b_sq}$):",
            f"$({a}x {b_str})^2 = ({a}x)^2 {sign_mid} 2({a}x)({abs_b}) + ({b})^2$",
            f"$({a}x {b_str})^2 = {expected}$",
        ]
        faded_prompt = f"$({a}x)^2 {sign_mid} 2({a}x)({abs_b}) + ({b})^2 = \\square$"
        return prompt_sa, target_list, steps_sa, faded_prompt, ledger

    if task_id == "spec_prod_sum_diff_two_var":
        a, b, a_sq, b_sq = params["a"], params["b"], params["a_sq"], params["b_sq"]
        steps_sa = [
            "Square the first term and subtract the square of the second term:",
            f"$({a}a + {b}b)({a}a - {b}b) = ({a}a)^2 - ({b}b)^2$",
            f"$({a}a + {b}b)({a}a - {b}b) = {a_sq}a^2 - {b_sq}b^2$",
        ]
        faded_prompt = f"$({a}a)^2 - ({b}b)^2 = \\square$"
        return prompt_sa, target_list, steps_sa, faded_prompt, ledger

    if task_id == "spec_prod_neg_outside_square":
        a, two_a, a_sq, expected = params["a"], params["two_a"], params["a_sq"], params["expected"]
        steps_sa = [
            f"Expand $(x - {a})^2$ inside brackets first:",
            f"$-(x - {a})^2 = -(x^2 - {two_a}x + {a_sq})$",
            "Distribute $-1$ to every term:",
            f"$-(x - {a})^2 = {expected}$",
        ]
        faded_prompt = f"$-(x^2 - {two_a}x + {a_sq}) = \\square$"
        return prompt_sa, target_list, steps_sa, faded_prompt, ledger

    raise ValueError(f"Unhandled task_id '{task_id}' in {NODE_ID}")


_STEP_LABELS_BY_TASK: dict[str, list[str]] = {
    "spec_prod_square_monic": [
        "Apply Square–Double–Square",
        "Write expanded terms",
    ],
    "spec_prod_sum_diff_monic": [
        "Recognise Difference of Two Squares",
        "Square each term and subtract",
    ],
    "spec_prod_square_coeff": [
        "Apply Square–Double–Square",
        "Square and double each term",
    ],
    "spec_prod_sum_diff_two_var": [
        "Apply Difference of Two Squares",
        "Square each term and subtract",
    ],
    "spec_prod_neg_outside_square": [
        "Expand square inside brackets",
        "Keep outer minus outside brackets",
        "Distribute −1 to every term",
    ],
}


@register_node_generator(NODE_ID)
class SpecialProductsGenerator(QuestionGenerator):
    """Atomic micro-generator for gr9_alg_004 matching blueprints/gr9_alg_004/spec.json."""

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
        twin_seed = (seed + 3) if seed is not None else None
        twin_params = _sample_task_params(
            twin_slot[0],
            make_rng(NODE_ID, cognitive_level, seed, salt=751),
            seed=twin_seed,
            sub_variant=twin_slot[1],
        )
        for retry in range(1, 15):
            if twin_params != params:
                break
            twin_params = _sample_task_params(
                twin_slot[0],
                make_rng(NODE_ID, cognitive_level, seed, salt=751 + retry),
                seed=(seed + 3 + retry) if seed is not None else None,
                sub_variant=twin_slot[1],
            )
        twin_prompt, twin_target, twin_steps, twin_faded, _ = _clean_render(twin_task, twin_params)

        misconceptions: dict[str, str] = {}

        if task_id == "spec_prod_square_monic":
            a, mid, sq, expected = params["a"], params["mid"], params["sq"], params["expected"]
            w_no_mid = f"x^2 + {sq}"
            w_neg_last = f"x^2 {params['mid_str']} - {sq}"
            w_no_double = f"x^2 {params['a_str']}x + {sq}"
            mc_options, correct_opt = build_mc_options(
                expected,
                [w_no_mid, w_neg_last, w_no_double, f"x^2 - {sq}"],
                rng,
                wrap_math=True,
            )
            misconceptions[f"x**2 + {sq}"] = (
                "Do not drop the middle term! $(x + a)^2 = x^2 + 2ax + a^2$, never $x^2 + a^2$."
            )
            misconceptions[f"x**2 + ({mid})*x - {sq}"] = (
                f"The last term of a squared binomial is always positive: $({a})^2 = +{sq}$."
            )
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"Apply Square–Double–Square: what is the doubled middle term $2(x)({a})$?",
                    expected_sub_answer_exprs=[f"{mid}x"],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=f"Combine $x^2$, the doubled middle term, and $+{sq}$ into the full trinomial.",
                    expected_sub_answer_exprs=[expected],
                ),
            ]

        elif task_id == "spec_prod_sum_diff_monic":
            a, sq = params["a"], params["sq"]
            expected = target_list[0]
            w_plus = f"x^2 + {sq}"
            w_mid = f"x^2 + {2 * a}x - {sq}"
            w_no_sq = f"x^2 - {a}"
            mc_options, correct_opt = build_mc_options(
                expected,
                [w_plus, w_mid, w_no_sq, f"x^2 - {2 * a}x + {sq}"],
                rng,
                wrap_math=True,
            )
            misconceptions[f"x**2 + {sq}"] = (
                "A sum times a difference always has a MINUS sign: $(x + a)(x - a) = x^2 - a^2$."
            )
            misconceptions[f"x**2 - {a}"] = (
                f"Remember to square the second term too: ${a}^2 = {sq}$."
            )
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"The middle terms $+{a}x$ and $-{a}x$ cancel. What is ${a}^2$?",
                    expected_sub_answer_exprs=[str(sq)],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex="Write the Difference of Two Squares as $x^2 - a^2$.",
                    expected_sub_answer_exprs=[expected],
                ),
            ]

        elif task_id == "spec_prod_square_coeff":
            a, b, a_sq, mid, b_sq, expected = (
                params["a"],
                params["b"],
                params["a_sq"],
                params["mid"],
                params["b_sq"],
                params["expected"],
            )
            w_no_mid = f"{a_sq}x^2 + {b_sq}"
            w_no_sq_a = f"{a}x^2 {params['mid_str']} + {b_sq}"
            w_neg_last = f"{a_sq}x^2 {params['mid_str']} - {b_sq}"
            mc_options, correct_opt = build_mc_options(
                expected,
                [w_no_mid, w_no_sq_a, w_neg_last, f"{a_sq}x^2 - {b_sq}"],
                rng,
                wrap_math=True,
            )
            misconceptions[f"{a_sq}*x**2 + {b_sq}"] = (
                "Include the doubled middle term $2(ax)(b)$ when squaring a binomial!"
            )
            misconceptions[f"{a}*x**2 + ({mid})*x + {b_sq}"] = (
                f"Remember to square the coefficient too: $({a}x)^2 = {a_sq}x^2$, not ${a}x^2$."
            )
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"First square the leading term: what is $({a}x)^2$?",
                    expected_sub_answer_exprs=[f"{a_sq}x^2"],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=f"Now add the doubled product $2({a}x)({b}) = {mid}x$ and $+({b})^2 = +{b_sq}$.",
                    expected_sub_answer_exprs=[expected],
                ),
            ]

        elif task_id == "spec_prod_sum_diff_two_var":
            a, b, a_sq, b_sq = params["a"], params["b"], params["a_sq"], params["b_sq"]
            expected = target_list[0]
            w_plus = f"{a_sq}a^2 + {b_sq}b^2"
            w_no_sq = f"{a}a^2 - {b}b^2"
            w_mid = f"{a_sq}a^2 - {2 * a * b}ab - {b_sq}b^2"
            mc_options, correct_opt = build_mc_options(
                expected,
                [w_plus, w_no_sq, w_mid, f"{a_sq}a^2 + {2 * a * b}ab - {b_sq}b^2"],
                rng,
                wrap_math=True,
            )
            misconceptions[f"{a_sq}*a**2 + {b_sq}*b**2"] = (
                "Difference of Two Squares always subtracts the second square: $(A + B)(A - B) = A^2 - B^2$."
            )
            misconceptions[f"{a}*a**2 - {b}*b**2"] = (
                f"Square BOTH the numbers and the variables: $({a}a)^2 = {a_sq}a^2$ and $({b}b)^2 = {b_sq}b^2$."
            )
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"Square the first term: what is $({a}a)^2$?",
                    expected_sub_answer_exprs=[f"{a_sq}a^2"],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=f"Subtract the square of the second term $({b}b)^2 = {b_sq}b^2$.",
                    expected_sub_answer_exprs=[expected],
                ),
            ]

        elif task_id == "spec_prod_neg_outside_square":
            a, two_a, a_sq, expected = params["a"], params["two_a"], params["a_sq"], params["expected"]
            w_no_flip = f"x^2 - {two_a}x + {a_sq}"
            w_partial = f"-x^2 - {two_a}x + {a_sq}"
            w_no_mid = f"-x^2 - {a_sq}"
            mc_options, correct_opt = build_mc_options(
                expected,
                [w_no_flip, w_partial, w_no_mid, f"-x^2 + {two_a}x + {a_sq}"],
                rng,
                wrap_math=True,
            )
            misconceptions[f"x**2 - {two_a}*x + {a_sq}"] = (
                "Do not bring the outer minus inside the square! Expand $(x - a)^2$ first, then negate every term."
            )
            misconceptions[f"-x**2 - {two_a}*x + {a_sq}"] = (
                "Distribute the outer $-1$ to ALL three terms inside $-(x^2 - 2ax + a^2)$."
            )
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"Inside the brackets $(x - {a})^2$, what is the doubled middle term $2(x)(-{a})$?",
                    expected_sub_answer_exprs=[f"-{two_a}x"],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=f"Write $-(x^2 - {two_a}x + {a_sq})$ and multiply all three terms by $-1$ to flip every sign.",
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
            required_ast_form=RequiredASTForm.EXPANDED_POLYNOMIAL,
            expect_integer=False,
        )
