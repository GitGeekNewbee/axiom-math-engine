"""Standalone micro-generator for gr9_alg_008: Difference of Two Squares (DOTS)."""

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

NODE_ID = "gr9_alg_008"

_RULE_SUMMARY = (
    "**Difference of Two Squares (DOTS):**\n"
    "1. **Three-Point Test:** Two terms, separated by a **minus sign**, where both terms are perfect squares: $a^2 - b^2 = (a + b)(a - b)$.\n"
    "2. **HCF First & Repeated DOTS:** Always extract any HCF first; after factorising $x^4 - k^4$ into $(x^2 + k^2)(x^2 - k^2)$, factorise $(x^2 - k^2)$ again.\n"
    "3. **Sum of Two Squares:** An addition of two squares ($x^2 + k^2$) **cannot** be factorised over the real numbers."
)

_TIER_SLOTS: dict[int, list[tuple[str, str | None]]] = {
    1: [
        ("dots_pure_two_var", None),
    ],
    2: [
        ("dots_hcf_first_steps", None),
        ("dots_repeated_fourth_power", None),
    ],
    3: [
        ("dots_sum_of_squares_trap_mcq", "sum_of_squares"),
        ("dots_sum_of_squares_trap_mcq", "standard_dots"),
        ("dots_sum_of_squares_trap_mcq", "reversed_dots"),
        ("dots_sum_of_squares_trap_mcq", "repeated_dots"),
    ],
    4: [
        ("dots_sum_of_squares_trap_mcq", "sum_of_squares"),
        ("dots_hcf_first_steps", None),
        ("dots_pure_two_var", None),
        ("dots_repeated_fourth_power", None),
        ("dots_sum_of_squares_trap_mcq", "reversed_dots"),
        ("dots_hcf_first_steps", None),
        ("dots_sum_of_squares_trap_mcq", "standard_dots"),
        ("dots_pure_two_var", None),
        ("dots_sum_of_squares_trap_mcq", "repeated_dots"),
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
    _ = sub_variant
    if task_id == "dots_pure_two_var":
        valid = [
            (a, b)
            for a in (2, 3, 4, 5, 6, 8, 10)
            for b in (1, 3, 5, 7, 9, 11)
            if math.gcd(a, b) == 1 and (a != 7 or b != 8) and (a != 9 or b != 11)
        ]
        a, b = _pick_from_pool(valid, seed, rng, salt=11, occ=occ)
        a_sq = a * a
        b_sq = b * b
        b_term = "b" if b == 1 else f"{b}b"
        b_sq_term = "b^2" if b == 1 else f"{b_sq}b^2"
        expr_latex = f"{a_sq}a^2 - {b_sq_term}"
        expected = f"({a}a + {b_term})({a}a - {b_term})"
        return {
            "a": a,
            "b": b,
            "a_sq": a_sq,
            "b_sq": b_sq,
            "b_term": b_term,
            "b_sq_term": b_sq_term,
            "expr_latex": expr_latex,
            "expected": expected,
        }

    if task_id == "dots_hcf_first_steps":
        valid = [
            (h, k)
            for h in (2, 3, 4, 5, 6)
            for k in (2, 3, 4, 6, 7)
            if (h != 3 or k != 3) and (h != 2 or k != 5)
        ]
        h, k = _pick_from_pool(valid, seed, rng, salt=17, occ=occ)
        k_sq = k * k
        c2 = h * k * k
        expr_latex = f"{h}x^2 - {c2}"
        step1 = f"{h}(x^2 - {k_sq})"
        final_expr = f"{h}(x + {k})(x - {k})"
        return {
            "h": h,
            "k": k,
            "k_sq": k_sq,
            "c2": c2,
            "expr_latex": expr_latex,
            "step1": step1,
            "final_expr": final_expr,
        }

    if task_id == "dots_repeated_fourth_power":
        valid = [3, 4, 5]
        k = _pick_from_pool(valid, seed, rng, salt=23, occ=occ)
        k_sq = k * k
        k_4 = k**4
        expr_latex = f"x^4 - {k_4}"
        step1 = f"(x^2 + {k_sq})(x^2 - {k_sq})"
        final_expr = f"(x^2 + {k_sq})(x + {k})(x - {k})"
        return {
            "k": k,
            "k_sq": k_sq,
            "k_4": k_4,
            "expr_latex": expr_latex,
            "step1": step1,
            "final_expr": final_expr,
        }

    if task_id == "dots_sum_of_squares_trap_mcq":
        variant = (
            sub_variant
            if sub_variant in ("sum_of_squares", "standard_dots", "reversed_dots", "repeated_dots")
            else "sum_of_squares"
        )
        if variant == "repeated_dots":
            valid = [3, 4, 5]
            k = _pick_from_pool(valid, seed, rng, salt=37, occ=occ)
            k_sq = k * k
            k_4 = k**4
            expr_latex = f"x^4 - {k_4}"
            expected_choice = f"$(x^2 + {k_sq})(x + {k})(x - {k})$"
            return {
                "sub_variant": variant,
                "k": k,
                "k_sq": k_sq,
                "k_4": k_4,
                "expr_latex": expr_latex,
                "expected_choice": expected_choice,
            }
        salt_map = {
            "sum_of_squares": 29,
            "standard_dots": 31,
            "reversed_dots": 33,
        }
        valid = [k for k in (3, 4, 5, 7, 8, 9) if k != 6]
        k = _pick_from_pool(valid, seed, rng, salt=salt_map[variant], occ=occ)
        k_sq = k * k
        if variant == "sum_of_squares":
            expr_latex = f"x^2 + {k_sq}"
            expected_choice = "Cannot be factorised over the real numbers"
        elif variant == "standard_dots":
            expr_latex = f"x^2 - {k_sq}"
            expected_choice = f"$(x + {k})(x - {k})$"
        else:
            expr_latex = f"{k_sq} - x^2"
            expected_choice = f"$({k} + x)({k} - x)$"
        return {
            "sub_variant": variant,
            "k": k,
            "k_sq": k_sq,
            "k_4": k**4,
            "expr_latex": expr_latex,
            "expected_choice": expected_choice,
        }

    raise ValueError(f"Unsupported task_id '{task_id}' in {NODE_ID}")


def _clean_render(
    task: dict[str, Any],
    params: dict[str, Any],
) -> tuple[str, list[str], list[str], list[str], list[str], str, list[str] | None]:
    prompt_sa, target_list, steps_sa, ledger = render_spec_templates(task, params)
    task_id = task["task_id"]

    if task_id == "dots_pure_two_var":
        a, a_sq, b_term, b_sq_term, expr_latex = (
            params["a"],
            params["a_sq"],
            params["b_term"],
            params["b_sq_term"],
            params["expr_latex"],
        )
        we_steps = [
            f"$\\sqrt{{{a_sq}a^2}} = {a}a$",
            f"$\\sqrt{{{b_sq_term}}} = {b_term}$",
        ]
        we_labels = ["Square root of first term", "Square root of second term"]
        faded_prompt = f"${expr_latex} = \\square$"
        return prompt_sa, target_list, steps_sa, we_steps, we_labels, faded_prompt, ledger

    if task_id == "dots_hcf_first_steps":
        h, expr_latex, step1 = params["h"], params["expr_latex"], params["step1"]
        we_steps = [
            f"Extract the numerical HCF (${h}$) before applying Difference of Two Squares:",
            f"${expr_latex} = {step1}$",
        ]
        we_labels = ["Extract the HCF first", "Reveal Difference of Two Squares"]
        faded_prompt = f"${step1} = \\square$"
        return prompt_sa, target_list, steps_sa, we_steps, we_labels, faded_prompt, ledger

    if task_id == "dots_repeated_fourth_power":
        k_sq, expr_latex, step1 = params["k_sq"], params["expr_latex"], params["step1"]
        we_steps = [
            f"Apply Difference of Two Squares once, noting that $(x^2 + {k_sq})$ is a sum of squares and cannot factorise further:",
            f"${expr_latex} = {step1}$",
        ]
        we_labels = ["First Difference of Two Squares", "Keep sum of squares unchanged"]
        faded_prompt = f"${step1} = \\square$"
        return prompt_sa, target_list, steps_sa, we_steps, we_labels, faded_prompt, ledger

    if task_id == "dots_sum_of_squares_trap_mcq":
        variant = params["sub_variant"]
        k, k_sq, expr_latex, expected_choice = (
            params["k"],
            params["k_sq"],
            params["expr_latex"],
            params["expected_choice"],
        )
        if variant == "sum_of_squares":
            prompt_sa = (
                f"Which statement is correct for factorising ${expr_latex}$ over the real numbers?"
            )
            steps_sa = [
                "Test for Difference of Two Squares: the two squares are separated by a $+$ sign, not a minus sign.",
                f"A sum of two squares (${expr_latex}$) cannot be factorised over the real numbers.",
            ]
            we_steps = [
                f"Apply Difference of Two Squares once, noting that $(x^2 + {k_sq})$ is a sum of squares and cannot factorise further:",
                f"$x^4 - {params['k_4']} = (x^2 + {k_sq})(x^2 - {k_sq})$",
            ]
            we_labels = ["Check plus versus minus sign", "Keep sum of squares unchanged"]
            faded_prompt = f"$(x^2 + {k_sq})(x^2 - {k_sq}) = \\square$"
            return prompt_sa, [expected_choice], steps_sa, we_steps, we_labels, faded_prompt, ledger
        if variant == "standard_dots":
            prompt_sa = (
                f"Which option correctly factorises ${expr_latex}$ completely over the real numbers?"
            )
            steps_sa = [
                f"Check the three-point test: $x^2$ and ${k_sq}$ are both perfect squares separated by a minus sign.",
                f"Take square roots: $\\sqrt{{x^2}} = x$ and $\\sqrt{{{k_sq}}} = {k}$.",
                f"${expr_latex} = (x + {k})(x - {k})$",
            ]
            we_steps = [
                "$\\sqrt{x^2} = x$",
                f"$\\sqrt{{{k_sq}}} = {k}$",
            ]
            we_labels = ["Square root of first term", "Square root of second term"]
            faded_prompt = f"${expr_latex} = \\square$"
            return prompt_sa, [expected_choice], steps_sa, we_steps, we_labels, faded_prompt, ledger
        if variant == "reversed_dots":
            prompt_sa = (
                f"Factorise ${expr_latex}$ completely over the real numbers. Which option is correct?"
            )
            steps_sa = [
                f"Check the term order: the constant square ${k_sq}$ comes first and $-x^2$ comes second.",
                f"Take square roots in the same order: $\\sqrt{{{k_sq}}} = {k}$ and $\\sqrt{{x^2}} = x$.",
                f"${expr_latex} = ({k} + x)({k} - x)$",
            ]
            we_steps = [
                f"$\\sqrt{{{k_sq}}} = {k}$",
                "$\\sqrt{x^2} = x$",
            ]
            we_labels = ["Keep constant term first", "Square root of variable term"]
            faded_prompt = f"${expr_latex} = \\square$"
            return prompt_sa, [expected_choice], steps_sa, we_steps, we_labels, faded_prompt, ledger
        # repeated_dots
        k_4 = params["k_4"]
        step1 = f"(x^2 + {k_sq})(x^2 - {k_sq})"
        prompt_sa = f"Select the complete factorisation of ${expr_latex}$ over the real numbers."
        steps_sa = [
            f"Apply Difference of Two Squares to ${expr_latex}$:",
            f"${expr_latex} = {step1}$",
            f"Keep $(x^2 + {k_sq})$ unchanged and factorise $(x^2 - {k_sq})$ again:",
            f"${step1} = (x^2 + {k_sq})(x + {k})(x - {k})$",
        ]
        we_steps = [
            f"Apply Difference of Two Squares once, noting that $(x^2 + {k_sq})$ is a sum of squares and cannot factorise further:",
            f"${expr_latex} = {step1}$",
        ]
        we_labels = ["First Difference of Two Squares", "Keep sum of squares unchanged"]
        faded_prompt = f"${step1} = \\square$"
        return prompt_sa, [expected_choice], steps_sa, we_steps, we_labels, faded_prompt, ledger

    raise ValueError(f"Unhandled task_id '{task_id}' in {NODE_ID}")


@register_node_generator(NODE_ID)
class FactoriseDotsGenerator(QuestionGenerator):
    """Atomic micro-generator for gr9_alg_008 matching blueprints/gr9_alg_008/spec.json."""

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

        # Anti-spoiler algebraic twin worked example aligned to the active sub_variant
        lvl = max(1, min(4, int(cognitive_level)))
        if task_id == "dots_sum_of_squares_trap_mcq":
            active_variant = params["sub_variant"]
            twin_task = task
            twin_seed = (seed + 5) if seed is not None else None
            twin_occ = occ + 2
            twin_params = _sample_task_params(
                task_id,
                make_rng(NODE_ID, cognitive_level, seed, salt=831),
                seed=twin_seed,
                sub_variant=active_variant,
                occ=twin_occ,
            )
            for retry in range(1, 15):
                if twin_params["k"] != params["k"]:
                    break
                twin_params = _sample_task_params(
                    task_id,
                    make_rng(NODE_ID, cognitive_level, seed, salt=831 + retry),
                    seed=(seed + 5 + retry) if seed is not None else None,
                    sub_variant=active_variant,
                    occ=twin_occ + retry,
                )
            (
                _,
                _,
                _,
                twin_we_steps,
                twin_we_labels,
                twin_faded,
                _,
            ) = _clean_render(twin_task, twin_params)
            tw_k, tw_ksq, tw_k4 = twin_params["k"], twin_params["k_sq"], twin_params["k_4"]
            if active_variant in ("sum_of_squares", "repeated_dots"):
                twin_prompt = f"Factorise completely: $x^4 - {tw_k4}$"
                twin_canonical = f"(x^2 + {tw_ksq})(x + {tw_k})(x - {tw_k})"
            elif active_variant == "standard_dots":
                twin_prompt = f"Factorise completely: $x^2 - {tw_ksq}$"
                twin_canonical = f"(x + {tw_k})(x - {tw_k})"
            else:
                twin_prompt = f"Factorise completely: ${tw_ksq} - x^2$"
                twin_canonical = f"({tw_k} + x)({tw_k} - x)"
        else:
            algebraic_slots = [
                s
                for s in _TIER_SLOTS[lvl]
                if s != (task_id, sub_variant) and s[0] != "dots_sum_of_squares_trap_mcq"
            ]
            if not algebraic_slots:
                algebraic_slots = [(task_id, sub_variant)]
            twin_slot = algebraic_slots[occ % len(algebraic_slots)]
            twin_task = _find_task_by_id(spec, twin_slot[0])
            twin_seed = (seed + 5) if seed is not None else None
            twin_occ = occ + 3
            twin_params = _sample_task_params(
                twin_slot[0],
                make_rng(NODE_ID, cognitive_level, seed, salt=831),
                seed=twin_seed,
                sub_variant=twin_slot[1],
                occ=twin_occ,
            )
            for retry in range(1, 15):
                if twin_params != params:
                    break
                twin_params = _sample_task_params(
                    twin_slot[0],
                    make_rng(NODE_ID, cognitive_level, seed, salt=831 + retry),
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
            twin_canonical = twin_target[-1]

        misconceptions: dict[str, str] = {}
        required_form = RequiredASTForm.FACTORED_PRODUCT

        if task_id == "dots_pure_two_var":
            a, b, a_sq, b_sq, b_term, expected = (
                params["a"],
                params["b"],
                params["a_sq"],
                params["b_sq"],
                params["b_term"],
                params["expected"],
            )
            half_a = f"{a_sq // 2}" if a_sq % 2 == 0 else f"{a_sq / 2:.1f}".replace(".", "{,}")
            half_b = f"{b_sq // 2}" if b_sq % 2 == 0 else f"{b_sq / 2:.1f}".replace(".", "{,}")
            w_same_plus = f"({a}a + {b_term})^2"
            w_same_minus = f"({a}a - {b_term})^2"
            w_halved = f"({half_a}a + {half_b}b)({half_a}a - {half_b}b)"
            w_no_sqrt = f"({a_sq}a + {params['b_sq_term'].replace('^2', '')})({a_sq}a - {params['b_sq_term'].replace('^2', '')})"
            mc_options, correct_opt = build_mc_options(
                expected,
                [w_same_minus, w_same_plus, w_halved, w_no_sqrt],
                rng,
                wrap_math=True,
            )
            misconceptions[f"({a}*a - {b}*b)**2"] = (
                "Difference of Two Squares needs ONE plus bracket and ONE minus bracket: $(A + B)(A - B)$, not $(A - B)^2$."
            )
            misconceptions[f"({a}*a + {b}*b)**2"] = (
                "A squared sum $(A + B)^2$ produces a middle term $+2AB$ and a $+B^2$ term. Use opposite signs $(A + B)(A - B)$."
            )
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"Take the square root of the first term: what is $\\sqrt{{{a_sq}a^2}}$?",
                    expected_sub_answer_exprs=[f"{a}a"],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=f"Now pair ${a}a$ and ${b_term}$ in conjugate brackets $(A + B)(A - B)$.",
                    expected_sub_answer_exprs=[expected],
                ),
            ]

        elif task_id == "dots_hcf_first_steps":
            h, k, k_sq, step1, final_expr = (
                params["h"],
                params["k"],
                params["k_sq"],
                params["step1"],
                params["final_expr"],
            )
            w_drop_hcf = f"(x + {k})(x - {k})"
            w_stop_step1 = step1
            w_same_sign = f"{h}(x - {k})^2"
            w_no_sqrt_k = f"{h}(x + {k_sq})(x - {k_sq})"
            mc_options, correct_opt = build_mc_options(
                final_expr,
                [w_drop_hcf, w_stop_step1, w_same_sign, w_no_sqrt_k],
                rng,
                wrap_math=True,
            )
            misconceptions[w_drop_hcf] = (
                f"Do not drop the extracted HCF (${h}$) from your final factorised product!"
            )
            misconceptions[w_same_sign] = (
                f"$x^2 - {k_sq}$ is a Difference of Two Squares, so use opposite signs $(x + {k})(x - {k})$."
            )
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"Step 1: Factor out the numerical HCF (${h}$) first so a pure difference of squares stays inside.",
                    expected_sub_answer_exprs=[step1],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=f"Step 2: Keep ${h}$ in front and factorise $(x^2 - {k_sq})$ using Difference of Two Squares.",
                    expected_sub_answer_exprs=[final_expr],
                ),
            ]

        elif task_id == "dots_repeated_fourth_power":
            k, k_sq, step1, final_expr = (
                params["k"],
                params["k_sq"],
                params["step1"],
                params["final_expr"],
            )
            w_stop_step1 = step1
            w_factor_sots = f"(x + {k})^2(x - {k})^2"
            w_wrong_root = f"(x^2 + {k})(x + {k})(x - {k})"
            w_only_lin = f"(x + {k})(x - {k})"
            mc_options, correct_opt = build_mc_options(
                final_expr,
                [w_stop_step1, w_factor_sots, w_wrong_root, w_only_lin],
                rng,
                wrap_math=True,
            )
            misconceptions[w_factor_sots] = (
                f"Leave the sum of two squares $(x^2 + {k_sq})$ unchanged; only $(x^2 - {k_sq})$ factorises again!"
            )
            misconceptions[w_only_lin] = (
                f"Keep the factor $(x^2 + {k_sq})$ in front when factorising $(x^2 - {k_sq})$."
            )
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"Step 1: Factorise $x^4 - {params['k_4']}$ once as a Difference of Two Squares.",
                    expected_sub_answer_exprs=[step1],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=f"Step 2: Keep $(x^2 + {k_sq})$ unchanged and factorise $(x^2 - {k_sq})$ again.",
                    expected_sub_answer_exprs=[final_expr],
                ),
            ]

        elif task_id == "dots_sum_of_squares_trap_mcq":
            required_form = RequiredASTForm.ANY_EQUIVALENT
            variant = params["sub_variant"]
            k, k_sq = params["k"], params["k_sq"]
            sots_text = "Cannot be factorised over the real numbers"
            correct_text = params["expected_choice"]
            if variant == "sum_of_squares":
                d1 = f"$(x + {k})(x - {k})$"
                d2 = f"$(x + {k})(x + {k})$"
                d3 = f"$(x - {k})(x - {k})$"
                mc_options, correct_opt = build_mc_options(
                    correct_text, [d1, d2, d3], rng, wrap_math=False
                )
                misconceptions[d1] = (
                    f"Expanding $(x + {k})(x - {k})$ gives $x^2 - {k_sq}$ with a minus sign, not $x^2 + {k_sq}$."
                )
                misconceptions[d2] = (
                    f"Expanding $(x + {k})(x + {k})$ creates a middle term $+{2 * k}x$, so it does not equal $x^2 + {k_sq}$."
                )
                misconceptions[d3] = (
                    f"Expanding $(x - {k})(x - {k})$ creates a middle term $-{2 * k}x$, so it does not equal $x^2 + {k_sq}$."
                )
                socratic_steps = [
                    SocraticStepServerOnly(
                        step_index=0,
                        hint_sa_latex=f"Check the sign between $x^2$ and ${k_sq}$: is it a minus sign or a plus sign?",
                        expected_sub_answer_exprs=["plus"],
                    ),
                    SocraticStepServerOnly(
                        step_index=1,
                        hint_sa_latex="Because it is a sum of two squares ($+$), select the option stating it cannot be factorised over the real numbers.",
                        expected_sub_answer_exprs=[correct_text],
                    ),
                ]
            elif variant == "standard_dots":
                d1 = sots_text
                d2 = f"$(x - {k})^2$"
                d3 = f"$(x + {k})^2$"
                mc_options, correct_opt = build_mc_options(
                    correct_text, [d1, d2, d3], rng, wrap_math=False
                )
                misconceptions[d1] = (
                    f"Look closely at the sign: $x^2 - {k_sq}$ has a minus sign between two perfect squares, so it factorises by Difference of Two Squares."
                )
                misconceptions[d2] = (
                    f"Expanding $(x - {k})^2$ produces a middle term $-{2 * k}x$ and $+{k_sq}$. Use conjugate brackets $(x + {k})(x - {k})$."
                )
                misconceptions[d3] = (
                    f"Expanding $(x + {k})^2$ produces a middle term $+{2 * k}x$ and $+{k_sq}$. Use opposite signs $(x + {k})(x - {k})$."
                )
                socratic_steps = [
                    SocraticStepServerOnly(
                        step_index=0,
                        hint_sa_latex=f"Check the sign between $x^2$ and ${k_sq}$: it is a minus sign between two perfect squares. What is $\\sqrt{{{k_sq}}}$?",
                        expected_sub_answer_exprs=[str(k)],
                    ),
                    SocraticStepServerOnly(
                        step_index=1,
                        hint_sa_latex=f"Pair $x$ and ${k}$ in conjugate brackets $(x + {k})(x - {k})$.",
                        expected_sub_answer_exprs=[correct_text],
                    ),
                ]
            elif variant == "reversed_dots":
                d1 = sots_text
                d2 = f"$(x + {k})(x - {k})$"
                d3 = f"$({k} - x)^2$"
                mc_options, correct_opt = build_mc_options(
                    correct_text, [d1, d2, d3], rng, wrap_math=False
                )
                misconceptions[d1] = (
                    f"${k_sq} - x^2$ is a difference of two perfect squares (constant first), so it factorises as $({k} + x)({k} - x)$."
                )
                misconceptions[d2] = (
                    f"Watch the term order! $(x + {k})(x - {k})$ expands to $x^2 - {k_sq}$, which is the negative of ${k_sq} - x^2$."
                )
                misconceptions[d3] = (
                    f"Expanding $({k} - x)^2$ creates a middle term $-{2 * k}x$ and $+x^2$. Use opposite signs $({k} + x)({k} - x)$."
                )
                socratic_steps = [
                    SocraticStepServerOnly(
                        step_index=0,
                        hint_sa_latex=f"Which term comes first in ${k_sq} - x^2$: the constant ${k_sq}$ or $x^2$? Find $\\sqrt{{{k_sq}}}$.",
                        expected_sub_answer_exprs=[str(k)],
                    ),
                    SocraticStepServerOnly(
                        step_index=1,
                        hint_sa_latex=f"Keep ${k}$ first in both brackets to form $({k} + x)({k} - x)$.",
                        expected_sub_answer_exprs=[correct_text],
                    ),
                ]
            else:
                k_4 = params["k_4"]
                d1 = sots_text
                d2 = f"$(x^2 + {k_sq})(x^2 - {k_sq})$"
                d3 = f"$(x + {k})^2(x - {k})^2$"
                mc_options, correct_opt = build_mc_options(
                    correct_text, [d1, d2, d3], rng, wrap_math=False
                )
                misconceptions[d1] = (
                    f"$x^4 - {k_4}$ is a Difference of Two Squares ($x^4 = (x^2)^2$ and ${k_4} = {k_sq}^2$), so it factorises."
                )
                misconceptions[d2] = (
                    f"Keep going! $(x^2 - {k_sq})$ is still a Difference of Two Squares and factorises further into $(x + {k})(x - {k})$."
                )
                misconceptions[d3] = (
                    f"Leave the sum of two squares $(x^2 + {k_sq})$ unchanged; only $(x^2 - {k_sq})$ factorises again."
                )
                socratic_steps = [
                    SocraticStepServerOnly(
                        step_index=0,
                        hint_sa_latex=f"First factorise $x^4 - {k_4}$ as $(x^2 + {k_sq})(x^2 - {k_sq})$. Which bracket can factorise again?",
                        expected_sub_answer_exprs=[f"(x^2 - {k_sq})"],
                    ),
                    SocraticStepServerOnly(
                        step_index=1,
                        hint_sa_latex=f"Keep $(x^2 + {k_sq})$ unchanged and factorise $(x^2 - {k_sq})$ into $(x + {k})(x - {k})$.",
                        expected_sub_answer_exprs=[correct_text],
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
            faded_step_canonical_answer=twin_canonical,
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
            required_ast_form=required_form,
            expect_integer=False,
        )
