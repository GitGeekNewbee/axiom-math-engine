"""Standalone micro-generator for gr9_alg_001: Algebraic Language, Substitution and Like Terms."""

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

NODE_ID = "gr9_alg_001"

_RULE_SUMMARY = (
    "**Algebraic Language, Substitution and Like Terms:**\n"
    "1. **Polynomial features:** Include the sign with every coefficient and constant term; the degree is the highest exponent.\n"
    "2. **Negative substitution:** Always put negative values inside brackets before squaring, e.g. $(-4)^2 = 16$.\n"
    "3. **Like terms:** Only combine terms with identical variables AND identical exponents (write variables alphabetically: $ba = ab$). Never add exponents when adding or subtracting like terms."
)

_TIER_SLOTS: dict[int, list[tuple[str, str | None]]] = {
    1: [
        ("alg_identify_poly_feature", "lead_coeff"),
        ("alg_collect_like_terms_quad", None),
        ("alg_identify_poly_feature", "constant_term"),
        ("alg_collect_like_terms_quad", None),
        ("alg_identify_poly_feature", "degree"),
        ("alg_collect_like_terms_quad", None),
    ],
    2: [
        ("alg_substitute_neg_quadratic", None),
        ("alg_collect_commuted_variables", None),
    ],
    3: [
        ("alg_like_terms_exponent_trap", "pos_d"),
        ("alg_like_terms_exponent_trap", "neg_d"),
    ],
    4: [
        ("alg_like_terms_exponent_trap", "pos_d"),
        ("alg_substitute_neg_quadratic", None),
        ("alg_collect_commuted_variables", None),
        ("alg_like_terms_exponent_trap", "neg_d"),
        ("alg_collect_like_terms_quad", None),
        ("alg_identify_poly_feature", "lead_coeff"),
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


def _fmt_signed_term(coeff: int, var_part: str) -> str:
    """Format a non-leading signed term cleanly without '1x' or '+ -'."""
    if coeff == 1:
        return f"+ {var_part}"
    if coeff == -1:
        return f"- {var_part}"
    if coeff > 0:
        return f"+ {coeff}{var_part}"
    return f"- {-coeff}{var_part}"


def _fmt_standalone_term(coeff: int, var_part: str) -> str:
    """Format a standalone monomial cleanly without '1x' or '-1x'."""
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
    if task_id == "alg_identify_poly_feature":
        ask_choices = [sub_variant] if sub_variant in ("lead_coeff", "constant_term", "degree") else [
            "lead_coeff",
            "constant_term",
            "degree",
        ]
        valid = [
            (a, b, c, deg, ask)
            for a in (-7, -6, -5, -4, -2, 2, 4, 5, 6)
            for b in (-9, -7, -4, 3, 4, 7, 8)
            for c in (-8, -6, -3, 3, 5, 7, 9)
            for deg in (3, 4, 5)
            for ask in ask_choices
            if (a != -3 or c != 2)
        ]
        salt_map = {"lead_coeff": 11, "constant_term": 13, "degree": 17}
        a, b, c, deg, ask = _pick_from_pool(valid, seed, rng, salt=salt_map.get(sub_variant or "", 19))
        b_term = f"+ {b}x" if b > 0 else f"- {-b}x"
        c_term = f"+ {c}" if c > 0 else f"- {-c}"
        question_phrase = (
            "the coefficient of the first term"
            if ask == "lead_coeff"
            else ("the constant term" if ask == "constant_term" else "the degree of the polynomial")
        )
        expected = a if ask == "lead_coeff" else (c if ask == "constant_term" else deg)
        return {
            "a": a,
            "b": b,
            "c": c,
            "deg": deg,
            "ask": ask,
            "b_term": b_term,
            "c_term": c_term,
            "question_phrase": question_phrase,
            "expected": expected,
        }

    if task_id == "alg_collect_like_terms_quad":
        valid = [
            (a1, a2, b1, b2)
            for a1 in range(2, 8)
            for a2 in range(2, 7)
            for b1 in (-7, -6, -5, -4, -2)
            for b2 in range(4, 10)
            if (b1 + b2 != 0) and (a1 != 4 or a2 != 2 or b1 != -3)
        ]
        a1, a2, b1, b2 = _pick_from_pool(valid, seed, rng, salt=23)
        sum_a = a1 + a2
        sum_b = b1 + b2
        b1_str = f"- {-b1}x"
        res_b = _fmt_signed_term(sum_b, "x")
        expected = f"{sum_a}x^2 {res_b}"
        return {
            "a1": a1,
            "a2": a2,
            "b1": b1,
            "b2": b2,
            "sum_a": sum_a,
            "sum_b": sum_b,
            "b1_str": b1_str,
            "res_b": res_b,
            "expected": expected,
        }

    if task_id == "alg_substitute_neg_quadratic":
        valid = [
            (a, c, x_val)
            for a in (2, 3, 4, 5)
            for c in (-12, -9, -8, -5, 4, 6, 9)
            for x_val in (-5, -4, -3, -2)
            if (a != 2 or c != -10 or x_val != -4)
            and (a != 3 or c != -7 or x_val != -3)
        ]
        a, c, x_val = _pick_from_pool(valid, seed, rng, salt=29)
        x_sq = x_val * x_val
        ax_sq = a * x_sq
        res = ax_sq + c
        c_str = f"+ {c}" if c > 0 else f"- {-c}"
        return {
            "a": a,
            "c": c,
            "x_val": x_val,
            "x_sq": x_sq,
            "ax_sq": ax_sq,
            "res": res,
            "c_str": c_str,
        }

    if task_id == "alg_collect_commuted_variables":
        valid = [
            (p1, p2, q1)
            for p1 in range(3, 10)
            for p2 in range(2, 7)
            for q1 in range(2, 8)
            if (p1 != 10 or p2 != 2) and (p1 != 7 or p2 != 4)
        ]
        p1, p2, q1 = _pick_from_pool(valid, seed, rng, salt=31)
        sum_p = p1 + p2
        sum_q = q1 + 1
        expected = f"{sum_p}ab - {sum_q}a"
        return {
            "p1": p1,
            "p2": p2,
            "q1": q1,
            "sum_p": sum_p,
            "sum_q": sum_q,
            "expected": expected,
        }

    if task_id == "alg_like_terms_exponent_trap":
        valid = [
            (c1, c2, d1, d2)
            for c1 in range(3, 9)
            for c2 in range(2, 7)
            for d1 in range(2, 7)
            for d2 in range(2, 6)
            if d1 != d2
            and (
                (sub_variant == "pos_d" and d1 > d2)
                or (sub_variant == "neg_d" and d1 < d2)
                or sub_variant is None
            )
        ]
        c1, c2, d1, d2 = _pick_from_pool(valid, seed, rng, salt=37 if sub_variant == "pos_d" else 41)
        sum_c = c1 + c2
        diff_d = d1 - d2
        d_term = _fmt_signed_term(diff_d, "ab^2")
        expected = f"{sum_c}a^2b {d_term}"
        return {
            "c1": c1,
            "c2": c2,
            "d1": d1,
            "d2": d2,
            "sum_c": sum_c,
            "diff_d": diff_d,
            "d_term": d_term,
            "expected": expected,
        }

    raise ValueError(f"Unsupported task_id '{task_id}' in {NODE_ID}")


def _clean_render(
    task: dict[str, Any],
    params: dict[str, Any],
) -> tuple[str, list[str], list[str], list[str], str, list[str] | None]:
    """Render prompt, canonical targets, clean SA solution steps, descriptive labels, and Rule-10 faded prompt."""
    prompt_sa, target_list, steps_sa, ledger = render_spec_templates(task, params)
    task_id = task["task_id"]

    if task_id == "alg_identify_poly_feature":
        a, deg, b_term, c_term, ask, expected = (
            params["a"],
            params["deg"],
            params["b_term"],
            params["c_term"],
            params["ask"],
            params["expected"],
        )
        if ask == "lead_coeff":
            steps_sa = [
                f"Inspect the first term ${a}x^{{{deg}}}$ (including its sign).",
                f"The numerical factor multiplying $x^{{{deg}}}$ is the leading coefficient.",
                f"Leading coefficient $= {expected}$",
            ]
            step_labels = ["Inspect leading term and sign", "Read leading coefficient"]
            faded_prompt = r"$\text{Leading coefficient} = \square$"
        elif ask == "constant_term":
            steps_sa = [
                f"Locate the term in ${a}x^{{{deg}}} {b_term} {c_term}$ with no variable attached.",
                "Keep the sign written directly in front of that constant number.",
                f"Constant term $= {expected}$",
            ]
            step_labels = ["Locate term without variable", "Keep leading sign"]
            faded_prompt = r"$\text{Constant term} = \square$"
        else:
            steps_sa = [
                f"Compare the exponents of $x$ in ${a}x^{{{deg}}} {b_term} {c_term}$.",
                "The degree is the highest exponent of $x$ in the polynomial.",
                f"Degree $= {expected}$",
            ]
            step_labels = ["Compare variable exponents", "Identify highest exponent"]
            faded_prompt = r"$\text{Degree} = \square$"
        return prompt_sa, target_list, steps_sa, step_labels, faded_prompt, ledger

    if task_id == "alg_collect_like_terms_quad":
        a1, a2, b1, b2, sum_a, sum_b, b1_str, expected = (
            params["a1"],
            params["a2"],
            params["b1"],
            params["b2"],
            params["sum_a"],
            params["sum_b"],
            params["b1_str"],
            params["expected"],
        )
        sum_b_term = _fmt_standalone_term(sum_b, "x")
        steps_sa = [
            "Group $x^2$ terms and $x$ terms separately with their signs, without changing exponents:",
            f"${a1}x^2 + {a2}x^2 = {sum_a}x^2$",
            f"${b1}x + {b2}x = {sum_b_term}$",
            f"Simplified expression: ${expected}$",
        ]
        step_labels = [
            "Group like terms with signs",
            "Combine squared terms",
            "Combine linear terms",
        ]
        faded_prompt = f"${a1}x^2 {b1_str} + {a2}x^2 + {b2}x = \\square$"
        return prompt_sa, target_list, steps_sa, step_labels, faded_prompt, ledger

    if task_id == "alg_substitute_neg_quadratic":
        a, x_val, x_sq, ax_sq, c_str, res = (
            params["a"],
            params["x_val"],
            params["x_sq"],
            params["ax_sq"],
            params["c_str"],
            params["res"],
        )
        steps_sa = [
            f"Substitute $x = {x_val}$ inside brackets:",
            f"${a}({x_val})^2 {c_str} = {a}({x_sq}) {c_str}$",
            f"${a}({x_sq}) {c_str} = {ax_sq} {c_str}$",
            f"${ax_sq} {c_str} = {res}$",
        ]
        step_labels = [
            "Substitute inside brackets",
            "Evaluate negative square",
            "Multiply by coefficient",
        ]
        faded_prompt = f"${ax_sq} {c_str} = \\square$"
        return prompt_sa, target_list, steps_sa, step_labels, faded_prompt, ledger

    if task_id == "alg_collect_commuted_variables":
        p1, p2, q1, sum_p, sum_q, expected = (
            params["p1"],
            params["p2"],
            params["q1"],
            params["sum_p"],
            params["sum_q"],
            params["expected"],
        )
        steps_sa = [
            f"Recognise that ${p2}ba = {p2}ab$ and $-a = -1a$.",
            f"${p1}ab + {p2}ab = {sum_p}ab$",
            f"$-{q1}a - 1a = -{sum_q}a$",
            f"Final expression: ${expected}$",
        ]
        step_labels = [
            "Rewrite alphabetically and show coefficient 1",
            "Combine ab like terms",
            "Combine a like terms",
        ]
        faded_prompt = f"${p1}ab - {q1}a + {p2}ba - a = \\square$"
        return prompt_sa, target_list, steps_sa, step_labels, faded_prompt, ledger

    if task_id == "alg_like_terms_exponent_trap":
        c1, c2, d1, d2, sum_c, diff_d, expected = (
            params["c1"],
            params["c2"],
            params["d1"],
            params["d2"],
            params["sum_c"],
            params["diff_d"],
            params["expected"],
        )
        diff_d_term = _fmt_standalone_term(diff_d, "ab^2")
        steps_sa = [
            f"Rewrite alphabetically: ${c2}ba^2 = {c2}a^2b$ and $-{d2}b^2a = -{d2}ab^2$.",
            "Note that $a^2b$ and $ab^2$ are unlike terms (different exponents).",
            f"${c1}a^2b + {c2}a^2b = {sum_c}a^2b$",
            f"${d1}ab^2 - {d2}ab^2 = {diff_d_term}$",
            f"Final expression: ${expected}$",
        ]
        step_labels = [
            "Rewrite variable products alphabetically",
            "Separate unlike exponent families",
            "Combine a^2b like terms",
            "Combine ab^2 like terms",
        ]
        faded_prompt = f"${c1}a^2b + {d1}ab^2 + {c2}ba^2 - {d2}b^2a = \\square$"
        return prompt_sa, target_list, steps_sa, step_labels, faded_prompt, ledger

    raise ValueError(f"Unhandled task_id '{task_id}' in {NODE_ID}")


@register_node_generator(NODE_ID)
class AlgebraicLanguageLikeTermsGenerator(QuestionGenerator):
    """Atomic micro-generator for gr9_alg_001 matching blueprints/gr9_alg_001/spec.json."""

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
        prompt_sa, target_list, steps_sa, _, _, ledger = _clean_render(task, params)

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
            make_rng(NODE_ID, cognitive_level, seed, salt=701),
            seed=twin_seed,
            sub_variant=twin_slot[1],
        )
        for retry in range(1, 15):
            if twin_params != params:
                break
            twin_params = _sample_task_params(
                twin_slot[0],
                make_rng(NODE_ID, cognitive_level, seed, salt=701 + retry),
                seed=(seed + 7 + retry) if seed is not None else None,
                sub_variant=twin_slot[1],
            )
        twin_prompt, twin_target, twin_steps, twin_step_labels, twin_faded, _ = _clean_render(
            twin_task, twin_params
        )

        misconceptions: dict[str, str] = {}
        required_form = RequiredASTForm.EXPANDED_POLYNOMIAL
        expect_integer = False

        if task_id == "alg_identify_poly_feature":
            required_form = RequiredASTForm.STANDARD_DECIMAL_OR_INT
            expect_integer = True
            a, b, c, deg, ask, expected = (
                params["a"],
                params["b"],
                params["c"],
                params["deg"],
                params["ask"],
                params["expected"],
            )
            distractors = [
                str(-expected),
                str(b),
                str(c if ask != "constant_term" else a),
                str(deg if ask != "degree" else a + 1),
                str(expected + 1),
                str(expected - 1),
                str(expected + 2),
                str(expected - 2),
            ]
            mc_options, correct_opt = build_mc_options(str(expected), distractors, rng, wrap_math=True)
            misconceptions[str(-expected)] = (
                "Remember to include the sign directly in front of the term when stating a coefficient or constant term."
            )
            alt_candidates = [b, c, deg, a, expected + 1, expected - 1]
            alt_wrong = next(v for v in alt_candidates if v not in (expected, -expected))
            misconceptions[str(alt_wrong)] = (
                "Check which feature is asked: leading coefficient is in front of the highest power, constant term has no variable, and degree is the highest exponent."
            )
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"Look closely at the three terms of ${a}x^{{{deg}}} {params['b_term']} {params['c_term']}$ with their signs.",
                    expected_sub_answer_exprs=[str(expected)],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=f"Write down only the single integer value for {params['question_phrase']}.",
                    expected_sub_answer_exprs=[str(expected)],
                ),
            ]

        elif task_id == "alg_collect_like_terms_quad":
            sum_a, sum_b, res_b, expected = (
                params["sum_a"],
                params["sum_b"],
                params["res_b"],
                params["expected"],
            )
            w_exp = f"{sum_a}x^4 {res_b}"
            w_single = f"{sum_a + sum_b}x^3"
            w_sign = f"{sum_a}x^2 {_fmt_signed_term(-sum_b, 'x')}"
            mc_options, correct_opt = build_mc_options(
                expected,
                [w_exp, w_single, w_sign, f"{sum_a - 1}x^2 {res_b}"],
                rng,
                wrap_math=True,
            )
            misconceptions[f"{sum_a}*x**4 + ({sum_b})*x"] = (
                "Never add exponents when adding or subtracting like terms! Keep $x^2$ as $x^2$."
            )
            misconceptions[f"{sum_a}*x**2 + ({-sum_b})*x"] = (
                f"Check the sign when combining the $x$-terms: ${params['b1']}x + {params['b2']}x = {_fmt_standalone_term(sum_b, 'x')}$."
            )
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"First collect only the $x^2$ terms: what is ${params['a1']}x^2 + {params['a2']}x^2$?",
                    expected_sub_answer_exprs=[f"{sum_a}x^2"],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=f"Now combine ${params['b1']}x + {params['b2']}x$ and write the full simplified binomial in descending powers.",
                    expected_sub_answer_exprs=[expected],
                ),
            ]

        elif task_id == "alg_substitute_neg_quadratic":
            required_form = RequiredASTForm.STANDARD_DECIMAL_OR_INT
            expect_integer = True
            a, c, x_val, x_sq, ax_sq, res = (
                params["a"],
                params["c"],
                params["x_val"],
                params["x_sq"],
                params["ax_sq"],
                params["res"],
            )
            w_no_brackets = -ax_sq + c
            w_mul_first = (a * x_val) ** 2 + c
            w_forgot_sq = a * x_val + c
            mc_options, correct_opt = build_mc_options(
                str(res),
                [str(w_no_brackets), str(w_mul_first), str(w_forgot_sq), str(res + 2)],
                rng,
                wrap_math=True,
            )
            misconceptions[str(w_no_brackets)] = (
                "Put negative values inside brackets before squaring! $(-x)^2$ is always positive."
            )
            misconceptions[str(w_mul_first)] = (
                f"By BODMAS, square $({x_val})^2 = {x_sq}$ BEFORE multiplying by ${a}$."
            )
            misconceptions[str(w_forgot_sq)] = (
                f"Remember to square $x = {x_val}$ before multiplying by ${a}$: $({x_val})^2 = {x_sq}$."
            )
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"Evaluate the squared bracket first: what is $({x_val})^2$?",
                    expected_sub_answer_exprs=[str(x_sq)],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=f"Multiply ${a} \\times {x_sq} = {ax_sq}$, then compute ${ax_sq} {params['c_str']}$.",
                    expected_sub_answer_exprs=[str(res)],
                ),
            ]

        elif task_id == "alg_collect_commuted_variables":
            p1, p2, q1, sum_p, sum_q, expected = (
                params["p1"],
                params["p2"],
                params["q1"],
                params["sum_p"],
                params["sum_q"],
                params["expected"],
            )
            w_forgot_one = f"{sum_p}ab - {q1}a"
            w_exp = f"{sum_p}a^2b^2 - {sum_q}a^2"
            w_combine_unlike = f"{sum_p - sum_q}ab"
            mc_options, correct_opt = build_mc_options(
                expected,
                [w_forgot_one, w_exp, w_combine_unlike, f"{sum_p}ab + {sum_q}a"],
                rng,
                wrap_math=True,
            )
            misconceptions[f"{sum_p}*a*b - {q1}*a"] = (
                "Do not forget the invisible coefficient $1$ on $-a$: $-a = -1a$."
            )
            misconceptions[f"{sum_p}*a**2*b**2 - {sum_q}*a**2"] = (
                "Keep variable exponents unchanged when adding or subtracting like terms."
            )
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"Remember ${p2}ba = {p2}ab$. What is ${p1}ab + {p2}ab$?",
                    expected_sub_answer_exprs=[f"{sum_p}ab"],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=f"Combine $-{q1}a - 1a$ and write both unlike terms together in alphabetical order.",
                    expected_sub_answer_exprs=[expected],
                ),
            ]

        elif task_id == "alg_like_terms_exponent_trap":
            c1, c2, d1, d2, sum_c, diff_d, expected = (
                params["c1"],
                params["c2"],
                params["d1"],
                params["d2"],
                params["sum_c"],
                params["diff_d"],
                params["expected"],
            )
            w_combined = f"{sum_c + diff_d}a^2b^2"
            w_exp = f"{sum_c}a^4b^2 {_fmt_signed_term(diff_d, 'a^2b^4')}"
            w_flip = f"{sum_c}a^2b {_fmt_signed_term(-diff_d, 'ab^2')}"
            mc_options, correct_opt = build_mc_options(
                expected,
                [w_combined, w_exp, w_flip, f"{sum_c + diff_d}a^2b"],
                rng,
                wrap_math=True,
            )
            misconceptions[f"{sum_c + diff_d}*a**2*b**2"] = (
                "$a^2b$ and $ab^2$ are unlike terms because their exponents differ—do not combine them into one term!"
            )
            misconceptions[f"{sum_c}*a**4*b**2 + ({diff_d})*a**2*b**4"] = (
                "Never add exponents when collecting like terms; add only the coefficients."
            )
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"Rewrite ${c2}ba^2$ alphabetically as ${c2}a^2b$. What is ${c1}a^2b + {c2}a^2b$?",
                    expected_sub_answer_exprs=[f"{sum_c}a^2b"],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=f"Now combine ${d1}ab^2 - {d2}ab^2$ and keep the $a^2b$ and $ab^2$ terms separate.",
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
            expect_integer=expect_integer,
        )
