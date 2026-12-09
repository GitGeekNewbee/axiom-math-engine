"""Standalone micro-generator for gr9_exp_003: Negative Exponents and Roots of Powers."""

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

NODE_ID = "gr9_exp_003"

_RULE_SUMMARY = (
    "**Negative Exponents and Roots of Powers:**\n"
    "Negative Exponent Law: $a^{-n} = \\dfrac{1}{a^n}$ and $\\dfrac{1}{a^{-n}} = a^n$ ($a \\neq 0$). "
    "Only the base directly carrying a negative exponent moves across the fraction line — coefficients with positive exponents stay in place!\n"
    "Fraction with a negative exponent: $\\left(\\dfrac{a}{b}\\right)^{-n} = \\left(\\dfrac{b}{a}\\right)^n = \\dfrac{b^n}{a^n}$.\n"
    "Root of a Power: take the root of the number coefficient, and **divide** each exponent by the root index ($\\sqrt[n]{a^m} = a^{m \\div n}$)."
)

_TIER_SLOTS: dict[int, list[tuple[str, str | None]]] = {
    1: [
        ("neg_exp_coeff_and_reciprocal", "in_num"),
        ("neg_exp_fraction_flip", None),
        ("neg_exp_coeff_and_reciprocal", "in_denom"),
        ("neg_exp_fraction_flip", None),
    ],
    2: [
        ("neg_exp_product_simplify", None),
        ("root_of_algebraic_powers", "sqrt"),
        ("neg_exp_product_simplify", None),
        ("root_of_algebraic_powers", "cbrt"),
    ],
    3: [
        ("neg_exp_quotient_sign_trap", None),
        ("sqrt_square_exponent_trap", None),
    ],
    4: [
        ("neg_exp_quotient_sign_trap", None),
        ("root_of_algebraic_powers", "sqrt"),
        ("sqrt_square_exponent_trap", None),
        ("neg_exp_product_simplify", None),
        ("root_of_algebraic_powers", "cbrt"),
        ("neg_exp_coeff_and_reciprocal", "in_num"),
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


def _sample_task_params(
    task_id: str,
    rng: random.Random,
    sub_variant: str | None = None,
) -> dict[str, Any]:
    if task_id == "neg_exp_coeff_and_reciprocal":
        valid = [
            (c, n)
            for c in range(2, 8)
            for n in range(2, 6)
            if (c != 2 or n != 3)
        ]
        c, n = rng.choice(valid)
        var = rng.choice(["x", "a", "y"])
        if sub_variant == "in_denom":
            in_denom = True
        elif sub_variant == "in_num":
            in_denom = False
        else:
            in_denom = rng.choice([True, False])
        expr_latex = (
            rf"\dfrac{{{c}}}{{{var}^{{-{n}}}}}" if in_denom else f"{c}{var}^{{-{n}}}"
        )
        expected = f"{c}{var}^{{{n}}}" if in_denom else rf"\dfrac{{{c}}}{{{var}^{{{n}}}}}"
        return {
            "c": c,
            "n": n,
            "var": var,
            "in_denom": in_denom,
            "expr_latex": expr_latex,
            "expected": expected,
        }

    if task_id == "neg_exp_fraction_flip":
        valid = [
            (num, den, n)
            for num in range(2, 6)
            for den in range(3, 8)
            for n in (2, 3)
            if math.gcd(num, den) == 1 and (num != 2 or den != 3 or n != 2)
        ]
        num, den, n = rng.choice(valid)
        return {
            "num": num,
            "den": den,
            "n": n,
            "top_pow": den**n,
            "bot_pow": num**n,
        }

    if task_id == "neg_exp_product_simplify":
        valid_c = [
            (c1, c2)
            for c1 in range(2, 6)
            for c2 in range(2, 6)
            if (c1 != 2 or c2 != 3)
        ]
        c1, c2 = rng.choice(valid_c)
        valid_a = [
            (a1, a2)
            for a1 in range(-5, -1)
            for a2 in range(4, 8)
            if a1 + a2 > 0
        ]
        a1, a2 = rng.choice(valid_a)
        valid_b = [
            (b1, b2)
            for b1 in range(2, 5)
            for b2 in range(-8, -4)
            if b1 + b2 < 0
        ]
        b1, b2 = rng.choice(valid_b)
        return {
            "c1": c1,
            "c2": c2,
            "a1": a1,
            "a2": a2,
            "b1": b1,
            "b2": b2,
            "prod_c": c1 * c2,
            "exp_a": a1 + a2,
            "exp_b": b1 + b2,
            "pos_b": -(b1 + b2),
        }

    if task_id == "root_of_algebraic_powers":
        if sub_variant == "sqrt":
            idx = 2
        elif sub_variant == "cbrt":
            idx = 3
        else:
            idx = rng.choice([2, 3])
        max_c = 9 if idx == 2 else 5
        coeff_root = rng.randint(2, max_c)
        k1 = rng.randint(2, 12)
        k2 = rng.randint(3, 16)
        return {
            "idx": idx,
            "coeff_root": coeff_root,
            "k1": k1,
            "k2": k2,
            "coeff_rad": coeff_root**idx,
            "m1": k1 * idx,
            "m2": k2 * idx,
            "root_prefix": r"\sqrt" if idx == 2 else r"\sqrt[3]",
        }

    if task_id == "neg_exp_quotient_sign_trap":
        k = rng.randint(2, 5)
        d = rng.randint(2, 5)
        x_top = rng.randint(-4, -1)
        x_bot = rng.randint(1, 3)
        y_top = rng.randint(2, 5)
        y_bot = rng.randint(-4, -1)
        return {
            "k": k,
            "d": d,
            "num_c": k * d,
            "x_top": x_top,
            "x_bot": x_bot,
            "y_top": y_top,
            "y_bot": y_bot,
            "exp_x": x_top - x_bot,
            "pos_x": x_bot - x_top,
            "exp_y": y_top - y_bot,
        }

    if task_id == "sqrt_square_exponent_trap":
        # Choose from spec even perfect-square exponents where half_exp != sqrt(k_sq_exp)
        k_sq_exp = rng.choice([16, 36])
        c_root = rng.choice([4, 5, 7, 8, 9])
        var = rng.choice(["x", "m"])
        return {
            "k_sq_exp": k_sq_exp,
            "c_root": c_root,
            "c_sq": c_root * c_root,
            "half_exp": k_sq_exp // 2,
            "var": var,
        }

    raise ValueError(f"Unsupported task_id '{task_id}' in {NODE_ID}")


def _render_prompt_and_steps(
    task: dict[str, Any],
    params: dict[str, Any],
) -> tuple[str, list[str], list[str] | None]:
    """Render prompt and value/variant-branched solution steps (strictly one '=' per line)."""
    task_id = task["task_id"]
    prompt_sa, _, fallback_steps, ledger = render_spec_templates(task, params)

    if task_id == "neg_exp_coeff_and_reciprocal":
        c, n, var = params["c"], params["n"], params["var"]
        expr = params["expr_latex"]
        exp_tex = params["expected"]
        if params["in_denom"]:
            steps = [
                f"Keep the coefficient ${c}$ in the numerator and move ${var}^{{-{n}}}$ from the denominator to the numerator so its exponent becomes $+{n}$:",
                rf"${expr} = {exp_tex}$",
            ]
        else:
            steps = [
                f"Keep the coefficient ${c}$ in the numerator because its exponent is $+1$, and move only ${var}^{{-{n}}}$ to the denominator:",
                rf"${expr} = {exp_tex}$",
            ]
        return prompt_sa, steps, ledger

    if task_id == "neg_exp_product_simplify":
        c1, c2 = params["c1"], params["c2"]
        a1, a2, b1, b2 = params["a1"], params["a2"], params["b1"], params["b2"]
        prod_c, exp_a, exp_b, pos_b = (
            params["prod_c"],
            params["exp_a"],
            params["exp_b"],
            params["pos_b"],
        )
        a_out = "a" if exp_a == 1 else f"a^{{{exp_a}}}"
        b_out = "b" if pos_b == 1 else f"b^{{{pos_b}}}"
        steps = [
            "Multiply the coefficients and add the exponents on matching bases:",
            rf"${c1}a^{{{a1}}}b^{{{b1}}} \times {c2}a^{{{a2}}}b^{{{b2}}} = {prod_c}{a_out}b^{{{exp_b}}}$",
            f"Move $b^{{{exp_b}}}$ to the denominator to make its exponent positive:",
            rf"${prod_c}{a_out}b^{{{exp_b}}} = \dfrac{{{prod_c}{a_out}}}{{{b_out}}}$",
        ]
        return prompt_sa, steps, ledger

    return prompt_sa, fallback_steps, ledger


def _canonical_and_display(task_id: str, params: dict[str, Any]) -> tuple[str, str]:
    """Return (canonical_ascii, display_latex)."""
    if task_id == "neg_exp_coeff_and_reciprocal":
        c, n, var = params["c"], params["n"], params["var"]
        if params["in_denom"]:
            return f"{c}*{var}^{n}", f"{c}{var}^{{{n}}}"
        return f"{c}/({var}^{n})", rf"\dfrac{{{c}}}{{{var}^{{{n}}}}}"

    if task_id == "neg_exp_fraction_flip":
        tp, bp = params["top_pow"], params["bot_pow"]
        return f"{tp}/{bp}", rf"\dfrac{{{tp}}}{{{bp}}}"

    if task_id == "neg_exp_product_simplify":
        pc, ea, pb = params["prod_c"], params["exp_a"], params["pos_b"]
        a_ascii = "a" if ea == 1 else f"a^{ea}"
        b_ascii = "b" if pb == 1 else f"b^{pb}"
        a_tex = "a" if ea == 1 else f"a^{{{ea}}}"
        b_tex = "b" if pb == 1 else f"b^{{{pb}}}"
        return f"({pc}*{a_ascii})/({b_ascii})", rf"\dfrac{{{pc}{a_tex}}}{{{b_tex}}}"

    if task_id == "root_of_algebraic_powers":
        cr, k1, k2 = params["coeff_root"], params["k1"], params["k2"]
        return f"{cr}*x^{k1}*y^{k2}", rf"{cr}x^{{{k1}}}y^{{{k2}}}"

    if task_id == "neg_exp_quotient_sign_trap":
        k, ey, px = params["k"], params["exp_y"], params["pos_x"]
        return f"({k}*y^{ey})/(x^{px})", rf"\dfrac{{{k}y^{{{ey}}}}}{{x^{{{px}}}}}"

    if task_id == "sqrt_square_exponent_trap":
        cr, he, v = params["c_root"], params["half_exp"], params["var"]
        return f"{cr}*{v}^{he}", rf"{cr}{v}^{{{he}}}"

    raise ValueError(f"Unhandled task_id '{task_id}'")


def _faded_prompt_for_task(task_id: str, tp: dict[str, Any]) -> str:
    if task_id == "neg_exp_coeff_and_reciprocal":
        return rf"${tp['expr_latex']} = \square$"
    if task_id == "neg_exp_fraction_flip":
        return rf"$\left(\dfrac{{{tp['num']}}}{{{tp['den']}}}\right)^{{-{tp['n']}}} = \square$"
    if task_id == "neg_exp_product_simplify":
        return rf"${tp['c1']}a^{{{tp['a1']}}}b^{{{tp['b1']}}} \times {tp['c2']}a^{{{tp['a2']}}}b^{{{tp['b2']}}} = \square$"
    if task_id == "root_of_algebraic_powers":
        return rf"${tp['root_prefix']}{{{tp['coeff_rad']}x^{{{tp['m1']}}}y^{{{tp['m2']}}}}} = \square$"
    if task_id == "neg_exp_quotient_sign_trap":
        return rf"$\dfrac{{{tp['num_c']}x^{{{tp['x_top']}}}y^{{{tp['y_top']}}}}}{{{tp['d']}x^{{{tp['x_bot']}}}y^{{{tp['y_bot']}}}}} = \square$"
    if task_id == "sqrt_square_exponent_trap":
        return rf"$\sqrt{{{tp['c_sq']}{tp['var']}^{{{tp['k_sq_exp']}}}}} = \square$"
    return r"$\text{Simplified} = \square$"


_STEP_LABELS_BY_TASK: dict[str, list[str]] = {
    "neg_exp_coeff_and_reciprocal": [
        "Apply negative exponent reciprocal rule",
    ],
    "neg_exp_fraction_flip": [
        "Flip fraction for positive exponent",
        "Rewrite with positive exponent",
    ],
    "neg_exp_product_simplify": [
        "Multiply coefficients and add exponents",
        "Combine powers on matching bases",
        "Move negative exponent to denominator",
    ],
    "root_of_algebraic_powers": [
        "Take root of coefficient and divide exponents",
        "Write quotient exponents",
    ],
    "neg_exp_quotient_sign_trap": [
        "Divide coefficients and subtract exponents",
        "Set up exponent subtractions",
        "Simplify resulting exponents",
    ],
    "sqrt_square_exponent_trap": [
        "Take root of coefficient and halve exponent",
        "Divide exponent by 2",
    ],
}


@register_node_generator(NODE_ID)
class NegativeExponentsAndRootsGenerator(QuestionGenerator):
    """Atomic micro-generator for gr9_exp_003 matching blueprints/gr9_exp_003/spec.json."""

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

        params = _sample_task_params(task_id, rng, sub_variant=sub_variant)
        prompt_sa, steps_sa, ledger = _render_prompt_and_steps(task, params)
        canonical_ascii, display_latex = _canonical_and_display(task_id, params)

        # Anti-spoiler twin worked example
        lvl = max(1, min(4, int(cognitive_level)))
        alt_slots = [s for s in _TIER_SLOTS[lvl] if s != (task_id, sub_variant)] or [
            (task_id, sub_variant)
        ]
        twin_slot = alt_slots[0]
        twin_task = _find_task_by_id(spec, twin_slot[0])
        twin_params = _sample_task_params(
            twin_slot[0], make_rng(NODE_ID, cognitive_level, seed, salt=839), sub_variant=twin_slot[1]
        )
        for retry in range(1, 15):
            if twin_params != params:
                break
            twin_params = _sample_task_params(
                twin_slot[0],
                make_rng(NODE_ID, cognitive_level, seed, salt=839 + retry),
                sub_variant=twin_slot[1],
            )
        twin_prompt, twin_steps, _ = _render_prompt_and_steps(twin_task, twin_params)
        twin_canonical_ascii, _ = _canonical_and_display(twin_slot[0], twin_params)
        twin_faded = _faded_prompt_for_task(twin_slot[0], twin_params)

        misconceptions: dict[str, str] = {}

        if task_id == "neg_exp_coeff_and_reciprocal":
            c, n, var = params["c"], params["n"], params["var"]
            if params["in_denom"]:
                d_moved_c = rf"\dfrac{{{var}^{{{n}}}}}{{{c}}}"
                d_neg_sign = rf"-{c}{var}^{{{n}}}"
                d_kept_down = rf"\dfrac{{{c}}}{{{var}^{{{n}}}}}"
                mc_options, correct_opt = build_mc_options(
                    display_latex, [d_moved_c, d_neg_sign, d_kept_down], rng, wrap_math=True
                )
                misconceptions[f"({var}^{n})/{c}"] = (
                    "Do not move the number coefficient with the variable! Only the base that directly carries a negative exponent moves across the fraction line."
                )
                misconceptions[f"-{c}*{var}^{n}"] = (
                    "A negative exponent means taking the reciprocal across the fraction line — it does not make the whole term negative."
                )
            else:
                d_moved_c = rf"\dfrac{{1}}{{{c}{var}^{{{n}}}}}"
                d_neg_sign = rf"-{c}{var}^{{{n}}}"
                d_flipped_up = rf"{c}{var}^{{{n}}}"
                mc_options, correct_opt = build_mc_options(
                    display_latex, [d_moved_c, d_neg_sign, d_flipped_up], rng, wrap_math=True
                )
                misconceptions[f"1/({c}*{var}^{n})"] = (
                    "Do not move the number coefficient with the variable! Only the base that directly carries a negative exponent moves across the fraction line."
                )
                misconceptions[f"-{c}*{var}^{n}"] = (
                    "A negative exponent moves the variable into the denominator — it does not place a minus sign in front of the coefficient."
                )
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"Check which base carries the negative exponent: does the coefficient ${c}$ stay in the numerator?",
                    expected_sub_answer_exprs=[str(c)],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=f"Move only ${var}^{{-{n}}}$ across the fraction line so its exponent becomes $+{n}$, leaving ${c}$ where it is.",
                    expected_sub_answer_exprs=[canonical_ascii],
                ),
            ]

        elif task_id == "neg_exp_fraction_flip":
            num, den, n = params["num"], params["den"], params["n"]
            tp, bp = params["top_pow"], params["bot_pow"]
            d_no_flip = rf"\dfrac{{{bp}}}{{{tp}}}"
            d_neg_ans = rf"-\dfrac{{{bp}}}{{{tp}}}"
            d_mul_n = rf"\dfrac{{{den * n}}}{{{num * n}}}"
            d_flip_only = rf"\dfrac{{{den}}}{{{num}}}"
            mc_options, correct_opt = build_mc_options(
                display_latex, [d_no_flip, d_neg_ans, d_mul_n, d_flip_only], rng, wrap_math=True
            )
            misconceptions[f"{bp}/{tp}"] = (
                "Remember to flip the fraction upside down (take its reciprocal) when changing the negative exponent to positive!"
            )
            misconceptions[f"-{bp}/{tp}"] = (
                "A negative exponent flips the fraction upside down — it does not make the positive fraction negative."
            )
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"First flip $\\dfrac{{{num}}}{{{den}}}$ upside down to make the exponent positive. What is the flipped fraction inside the bracket?",
                    expected_sub_answer_exprs=[f"{den}/{num}"],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=f"Now raise both numerator ${den}$ and denominator ${num}$ to the power ${n}$.",
                    expected_sub_answer_exprs=[canonical_ascii],
                ),
            ]

        elif task_id == "neg_exp_product_simplify":
            c1, c2 = params["c1"], params["c2"]
            pc, ea, pb = params["prod_c"], params["exp_a"], params["pos_b"]
            a_tex = "a" if ea == 1 else f"a^{{{ea}}}"
            b_tex = "b" if pb == 1 else f"b^{{{pb}}}"
            a_ascii = "a" if ea == 1 else f"a^{ea}"
            b_ascii = "b" if pb == 1 else f"b^{pb}"
            d_moved_c = rf"\dfrac{{{a_tex}}}{{{pc}{b_tex}}}"
            d_all_top = rf"{pc}{a_tex}{b_tex}"
            d_add_c = rf"\dfrac{{{c1 + c2}{a_tex}}}{{{b_tex}}}"
            d_alt = rf"\dfrac{{{pc}{b_tex}}}{{{a_tex}}}"
            mc_options, correct_opt = build_mc_options(
                display_latex, [d_moved_c, d_all_top, d_add_c, d_alt], rng, wrap_math=True
            )
            misconceptions[f"({a_ascii})/({pc}*{b_ascii})"] = (
                "Do not move the number coefficient with the variable! Only the base that directly carries a negative exponent moves across the fraction line."
            )
            misconceptions[f"{pc}*{a_ascii}*{b_ascii}"] = (
                f"Because the combined exponent of $b$ is negative ($-{pb}$), $b^{{{pb}}}$ must sit in the denominator."
            )
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"Multiply the coefficients (${c1} \\times {c2}$) first. What is the coefficient?",
                    expected_sub_answer_exprs=[str(pc)],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex="Add the exponents on $a$ and $b$, then move only the negative-exponent power to the denominator.",
                    expected_sub_answer_exprs=[canonical_ascii],
                ),
            ]

        elif task_id == "root_of_algebraic_powers":
            idx, cr, k1, k2 = params["idx"], params["coeff_root"], params["k1"], params["k2"]
            crad, m1, m2 = params["coeff_rad"], params["m1"], params["m2"]
            d_div_coeff = rf"{crad // idx}x^{{{k1}}}y^{{{k2}}}"
            d_sub_exp = rf"{cr}x^{{{m1 - idx}}}y^{{{m2 - idx}}}"
            d_no_root_c = rf"{crad}x^{{{k1}}}y^{{{k2}}}"
            d_alt = rf"{cr}x^{{{k1 + 1}}}y^{{{k2 + 1}}}"
            mc_options, correct_opt = build_mc_options(
                display_latex, [d_div_coeff, d_sub_exp, d_no_root_c, d_alt], rng, wrap_math=True
            )
            if crad // idx != cr:
                misconceptions[f"{crad // idx}*x^{k1}*y^{k2}"] = (
                    f"Take the actual root of the coefficient ${crad}$ (giving ${cr}$), rather than dividing ${crad}$ by ${idx}$."
                )
            else:
                misconceptions[f"{crad}*x^{k1}*y^{k2}"] = (
                    f"Remember to take the root of the coefficient ${crad}$ too, giving ${cr}$."
                )
            misconceptions[f"{cr}*x^{m1 - idx}*y^{m2 - idx}"] = (
                f"To simplify a root of a power, DIVIDE each exponent by the root index ${idx}$ rather than subtracting ${idx}$."
            )
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"Take the root of the number coefficient first: what is ${params['root_prefix']}{{{crad}}}$?",
                    expected_sub_answer_exprs=[str(cr)],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=f"Now divide each variable exponent by ${idx}$ ($x^{{{m1} \\div {idx}}} y^{{{m2} \\div {idx}}}$) and combine with ${cr}$.",
                    expected_sub_answer_exprs=[canonical_ascii],
                ),
            ]

        elif task_id == "neg_exp_quotient_sign_trap":
            k, d, num_c = params["k"], params["d"], params["num_c"]
            xt, xb, yt, yb = params["x_top"], params["x_bot"], params["y_top"], params["y_bot"]
            ey, px = params["exp_y"], params["pos_x"]
            wrong_y_exp = max(1, yt + yb)
            wrong_x_pos = max(1, abs(xt + xb))
            d_moved_c = rf"\dfrac{{y^{{{ey}}}}}{{{k}x^{{{px}}}}}"
            d_wrong_y = rf"\dfrac{{{k}y^{{{wrong_y_exp}}}}}{{x^{{{px}}}}}"
            d_wrong_x = rf"\dfrac{{{k}y^{{{ey}}}}}{{x^{{{wrong_x_pos}}}}}"
            d_all_top = rf"{k}x^{{{px}}}y^{{{ey}}}"
            mc_options, correct_opt = build_mc_options(
                display_latex, [d_moved_c, d_wrong_y, d_wrong_x, d_all_top], rng, wrap_math=True
            )
            misconceptions[f"(y^{ey})/({k}*x^{px})"] = (
                "Do not move the number coefficient with the variable! Only the base that directly carries a negative exponent moves across the fraction line."
            )
            if wrong_y_exp != ey:
                y_w = "y" if wrong_y_exp == 1 else f"y^{wrong_y_exp}"
                misconceptions[f"({k}*{y_w})/(x^{px})"] = (
                    f"Watch the double negative on $y$: subtracting a negative exponent gives ${yt} - ({yb}) = {ey}$."
                )
            else:
                misconceptions[f"{k}*x^{px}*y^{ey}"] = (
                    f"Check the exponent of $x$: ${xt} - {xb} = -{px}$, so $x^{{{px}}}$ belongs in the denominator."
                )
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"Divide the coefficients first: what is ${num_c} \\div {d}$?",
                    expected_sub_answer_exprs=[str(k)],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=f"Subtract the exponents carefully (${xt} - {xb}$ for $x$, and ${yt} - ({yb})$ for $y$), then move only the negative power to the denominator.",
                    expected_sub_answer_exprs=[canonical_ascii],
                ),
            ]

        elif task_id == "sqrt_square_exponent_trap":
            k_sq_exp, c_root, c_sq, half_exp, var = (
                params["k_sq_exp"],
                params["c_root"],
                params["c_sq"],
                params["half_exp"],
                params["var"],
            )
            wrong_sqrt_exp = math.isqrt(k_sq_exp)
            d_sqrt_exp = rf"{c_root}{var}^{{{wrong_sqrt_exp}}}"
            d_half_coeff = rf"{c_sq // 2}{var}^{{{half_exp}}}"
            d_no_root_c = rf"{c_sq}{var}^{{{half_exp}}}"
            d_both_wrong = rf"{c_sq // 2}{var}^{{{wrong_sqrt_exp}}}"
            mc_options, correct_opt = build_mc_options(
                display_latex, [d_sqrt_exp, d_half_coeff, d_no_root_c, d_both_wrong], rng, wrap_math=True
            )
            misconceptions[f"{c_root}*{var}^{wrong_sqrt_exp}"] = (
                "Careful! Do not take the square root of the exponent itself. Take the square root of the coefficient, and DIVIDE the exponent by 2: sqrt(x^m) = x^(m / 2)."
            )
            misconceptions[f"{c_sq}*{var}^{half_exp}"] = (
                f"Remember to take the square root of the coefficient ${c_sq}$ too: $\\sqrt{{{c_sq}}} = {c_root}$."
            )
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"Take the square root of the coefficient first: what is $\\sqrt{{{c_sq}}}$?",
                    expected_sub_answer_exprs=[str(c_root)],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=f"Now DIVIDE the exponent ${k_sq_exp}$ by $2$ (do not take $\\sqrt{{{k_sq_exp}}}$!) and combine with ${c_root}$.",
                    expected_sub_answer_exprs=[canonical_ascii],
                ),
            ]
        else:
            raise ValueError(f"Unhandled task_id '{task_id}'")

        # Ensure zero collision with canonical answer or Socratic sub-step answers
        misconceptions.pop(canonical_ascii, None)
        for step in socratic_steps:
            for sub in step.expected_sub_answer_exprs:
                if sub != canonical_ascii and sub in misconceptions:
                    del misconceptions[sub]

        worked_example = build_worked_example_from_steps(
            rule_summary_sa_latex=_RULE_SUMMARY,
            example_prompt_sa_latex=twin_prompt,
            solution_steps=twin_steps[:-1] if len(twin_steps) > 1 else twin_steps,
            faded_step_prompt_latex=twin_faded,
            faded_step_canonical_answer=twin_canonical_ascii,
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
            canonical_expr_strings=[canonical_ascii],
            solution_steps_sa_latex=steps_sa,
            variable_ledger=ledger,
            mc_options=mc_options,
            correct_option_id=correct_opt,
            worked_example=worked_example,
            misconception_diagnostics=misconceptions,
            socratic_steps=socratic_steps,
            required_ast_form=RequiredASTForm.POSITIVE_EXPONENTS_ONLY,
            expect_integer=False,
        )
