"""Standalone micro-generator for gr9_alg_011: Multiplying and Dividing Algebraic Fractions."""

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

from generators.grade9._algebraic_fractions import (
    find_task_by_id,
    fmt_signed_const,
    fmt_signed_x,
    format_sign_change_rewrite,
    pick_from_pool,
    select_cycled_slot,
)
from generators.grade9._common import (
    build_mc_options,
    build_spec_bundle,
    build_worked_example_from_steps,
    make_rng,
    render_spec_templates,
)

NODE_ID = "gr9_alg_011"

_RULE_SUMMARY = (
    "**Multiplying and Dividing Algebraic Fractions:**\n"
    "1. **Invert Before Cancelling (Division):** Keep the first fraction (dividend), change $\\div$ to $\\times$, and flip the second fraction (divisor) immediately.\n"
    "2. **Factorise All Four Parts Completely:** Extract HCFs, factorise Difference of Two Squares and monic trinomials, and rewrite reversed binomials $(a - x) = -(x - a)$.\n"
    "3. **Cancel Whole Factors & Apply Exponent Laws:** Cancel identical factors vertically or diagonally, and subtract exponents on matching variable bases ($\\dfrac{x^m}{x^n} = x^{m - n}$)."
)

_TIER_SLOTS: dict[int, list[tuple[str, str | None]]] = {
    1: [
        ("mul_hcf_monomial_cancel", "pos_a"),
        ("div_dots_hcf_invert", "pos_s"),
        ("mul_hcf_monomial_cancel", "neg_a"),
        ("div_dots_hcf_invert", "neg_s"),
    ],
    2: [
        ("mul_trinomial_sign_change", "pos_p"),
        ("mul_trinomial_sign_change", "neg_p"),
    ],
    3: [
        ("div_hcf_trinomial_dots_exp", "e3"),
        ("div_hcf_trinomial_dots_exp", "e4"),
    ],
    4: [
        ("div_hcf_trinomial_dots_exp", "e3"),
        ("mul_trinomial_sign_change", "neg_p"),
        ("div_dots_hcf_invert", "neg_s"),
        ("div_hcf_trinomial_dots_exp", "e4"),
        ("mul_trinomial_sign_change", "pos_p"),
        ("div_dots_hcf_invert", "pos_s"),
    ],
}


_WORKED_EXAMPLE_NUM_SETS: tuple[frozenset[str], ...] = (
    frozenset({"0", "5", "6", "10"}),
    frozenset({"0", "4", "8", "9", "16"}),
    frozenset({"4", "5", "6"}),
    frozenset({"0", "4", "8", "9", "10", "12"}),
)


def _collides_with_worked_examples(prompt_nums: set[str]) -> bool:
    return any(we_set.issubset(prompt_nums) for we_set in _WORKED_EXAMPLE_NUM_SETS)


def _sample_task_params(
    task_id: str,
    rng: random.Random,
    *,
    seed: int | None = None,
    sub_variant: str | None = None,
    occ: int = 0,
) -> dict[str, Any]:
    if task_id == "mul_hcf_monomial_cancel":
        valid = []
        for k in (2, 3, 4, 5):
            for a in (-6, -5, -4, -3, -2, 2, 3, 4, 5, 6):
                for m in (3, 4, 5, 6):
                    for n in (2, 3, 4):
                        if (k == 2 and a == 3 and m == 5 and n == 2) or (
                            k == 3 and a == -4 and m == 4 and n == 2
                        ):
                            continue
                        if sub_variant == "pos_a" and a <= 0:
                            continue
                        if sub_variant == "neg_a" and a >= 0:
                            continue
                        prompt_nums = {
                            "0",
                            str(abs(a)),
                            str(k),
                            str(abs(k * a)),
                            str(m),
                            str(n * m),
                            "2",
                        }
                        if _collides_with_worked_examples(prompt_nums):
                            continue
                        valid.append((k, a, m, n))
        k, a, m, n = pick_from_pool(
            valid, NODE_ID, seed, rng, salt=11 if sub_variant == "pos_a" else 13, occ=occ
        )
        ka = k * a
        nm = n * m
        kn = k * n
        a_str = fmt_signed_const(a)
        ka_str = fmt_signed_const(ka)
        num1_latex = f"{k}x {ka_str}"
        den2_latex = f"x {a_str}"
        neg_a = -a
        factored_latex = rf"\dfrac{{{k}(x {a_str})}}{{{m}x}} \times \dfrac{{{nm}x^2}}{{x {a_str}}}"
        expected = f"{kn}x"
        return {
            "k": k,
            "a": a,
            "m": m,
            "n": n,
            "ka": ka,
            "nm": nm,
            "kn": kn,
            "a_str": a_str,
            "ka_str": ka_str,
            "num1_latex": num1_latex,
            "den2_latex": den2_latex,
            "neg_a": neg_a,
            "factored_latex": factored_latex,
            "expected": expected,
        }

    if task_id == "div_dots_hcf_invert":
        valid = []
        for a in (2, 3, 4, 5, 6):
            for s in (-1, 1):
                for m in (2, 3, 4, 5):
                    for n in (2, 3, 4, 5):
                        for k in (2, 3, 5):
                            if math.gcd(n, k) != 1:
                                continue
                            if (a == 4 and s == 1 and m == 3 and n == 3 and k == 2) or (
                                a == 5 and s == -1 and m == 4 and n == 2 and k == 3
                            ):
                                continue
                            if sub_variant == "pos_s" and s <= 0:
                                continue
                            if sub_variant == "neg_s" and s >= 0:
                                continue
                            prompt_nums = {
                                "0",
                                str(a),
                                "2",
                                str(a * a),
                                str(m),
                                str(k),
                                str(k * a),
                                str(n * m),
                            }
                            if _collides_with_worked_examples(prompt_nums):
                                continue
                            valid.append((a, s, m, n, k))
        a, s, m, n, k = pick_from_pool(
            valid, NODE_ID, seed, rng, salt=17 if sub_variant == "pos_s" else 19, occ=occ
        )
        a_sq = a * a
        nm = n * m
        ka = k * s * a
        ka_str = fmt_signed_const(ka)
        cancel_str = f"+ {a}" if s > 0 else f"- {a}"
        rem_str = f"- {a}" if s > 0 else f"+ {a}"
        rest_val = -s * a
        num2_latex = f"{k}x {ka_str}"
        step1 = f"((x + {a})(x - {a}))/({m}x) * ({nm}x^2)/({k}(x {cancel_str}))"
        step1_latex = (
            rf"\dfrac{{(x + {a})(x - {a})}}{{{m}x}} \times \dfrac{{{nm}x^2}}{{{k}(x {cancel_str})}}"
        )
        final_expr = f"({n}x(x {rem_str}))/{k}"
        final_latex = rf"\dfrac{{{n}x(x {rem_str})}}{{{k}}}"
        return {
            "a": a,
            "s": s,
            "m": m,
            "n": n,
            "k": k,
            "a_sq": a_sq,
            "nm": nm,
            "ka": ka,
            "ka_str": ka_str,
            "cancel_str": cancel_str,
            "rem_str": rem_str,
            "rest_val": rest_val,
            "num2_latex": num2_latex,
            "step1": step1,
            "step1_latex": step1_latex,
            "final_expr": final_expr,
            "final_latex": final_latex,
        }

    if task_id == "mul_trinomial_sign_change":
        valid = []
        for p in (-6, -5, -4, -2, 2, 3, 4, 5, 6):
            for q in (-5, -4, -3, -2, 2, 3, 4, 5):
                for a in (2, 3, 4, 5, 6, 7):
                    if (p + q) == 0 or p == q or abs(p) == a or abs(q) == a:
                        continue
                    if (p == 3 and q == 2 and a == 4) or (p == -2 and q == -5 and a == 3):
                        continue
                    if sub_variant == "pos_p" and p <= 0:
                        continue
                    if sub_variant == "neg_p" and p >= 0:
                        continue
                    prompt_nums = {
                        str(a),
                        str(abs(q)),
                        "2",
                        str(abs(p + q)),
                        str(abs(p * q)),
                    }
                    if _collides_with_worked_examples(prompt_nums):
                        continue
                    valid.append((p, q, a))
        p, q, a = pick_from_pool(
            valid, NODE_ID, seed, rng, salt=23 if sub_variant == "pos_p" else 29, occ=occ
        )
        b = p + q
        c = p * q
        neg_q = -q
        neg_p = -p
        b_str = fmt_signed_x(b)
        c_str = fmt_signed_const(c)
        p_str = fmt_signed_const(p)
        q_str = fmt_signed_const(q)
        neg_p_str = fmt_signed_const(neg_p)
        tri_latex = f"x^2 {b_str} {c_str}"
        neg_den = format_sign_change_rewrite(a)
        step1 = f"((x {p_str})(x {q_str}))/({neg_den}) * (x - {a})/(x {q_str})"
        step1_latex = (
            rf"\dfrac{{(x {p_str})(x {q_str})}}{{{neg_den}}} \times \dfrac{{x - {a}}}{{x {q_str}}}"
        )
        final_expr = f"-x {neg_p_str}"
        return {
            "p": p,
            "q": q,
            "a": a,
            "b": b,
            "c": c,
            "neg_q": neg_q,
            "neg_p": neg_p,
            "b_str": b_str,
            "c_str": c_str,
            "p_str": p_str,
            "q_str": q_str,
            "neg_p_str": neg_p_str,
            "tri_latex": tri_latex,
            "step1": step1,
            "step1_latex": step1_latex,
            "final_expr": final_expr,
        }

    if task_id == "div_hcf_trinomial_dots_exp":
        valid = []
        for h in (2, 3):
            for m in (2, 3, 4, 5):
                for a in (2, 3, 4, 5):
                    for r in (-5, -4, -3, -2, 2, 3, 4, 5):
                        for e in (3, 4):
                            if (a + r) == 0 or abs(r) == a:
                                continue
                            if (h == 2 and m == 2 and a == 3 and r == 2 and e == 3) or (
                                h == 3 and m == 3 and a == 2 and r == -3 and e == 3
                            ):
                                continue
                            if sub_variant == "e3" and e != 3:
                                continue
                            if sub_variant == "e4" and e != 4:
                                continue
                            prompt_nums = {
                                "0",
                                str(a),
                                str(abs(r)),
                                str(h),
                                "2",
                                str(abs(h * (a + r))),
                                str(abs(h * a * r)),
                                str(a * a),
                                str(m * h),
                                str(abs(m * h * r)),
                                str(e + 1),
                                str(e),
                            }
                            if _collides_with_worked_examples(prompt_nums):
                                continue
                            valid.append((h, m, a, r, e))
        h, m, a, r, e = pick_from_pool(
            valid, NODE_ID, seed, rng, salt=31 if sub_variant == "e3" else 37, occ=occ
        )
        e_plus_1 = e + 1
        e_minus_1 = e - 1
        b = a + r
        c = a * r
        hb = h * b
        hc = h * c
        mh = m * h
        mhr = m * h * r
        a_sq = a * a
        neg_r = -r
        hb_str = f"+ {hb}x" if hb > 0 else f"- {-hb}x"
        hc_str = fmt_signed_const(hc)
        mhr_str = f"+ {mhr}x" if mhr > 0 else f"- {-mhr}x"
        r_str = fmt_signed_const(r)
        num1_latex = f"{h}x^2 {hb_str} {hc_str}"
        num2_latex = f"{mh}x^2 {mhr_str}"
        den2_latex = f"x^{{{e_plus_1}}} - {a}x^{{{e}}}"
        step1 = (
            f"({h}(x + {a})(x {r_str}))/((x + {a})(x - {a})) "
            f"* (x^{e}(x - {a}))/({mh}x(x {r_str}))"
        )
        step1_latex = (
            rf"\dfrac{{{h}(x + {a})(x {r_str})}}{{(x + {a})(x - {a})}} "
            rf"\times \dfrac{{x^{{{e}}}(x - {a})}}{{{mh}x(x {r_str})}}"
        )
        final_expr = f"x^{e_minus_1}/{m}"
        final_latex = rf"\dfrac{{x^{{{e_minus_1}}}}}{{{m}}}"
        return {
            "h": h,
            "m": m,
            "a": a,
            "r": r,
            "e": e,
            "e_plus_1": e_plus_1,
            "e_minus_1": e_minus_1,
            "b": b,
            "c": c,
            "hb": hb,
            "hc": hc,
            "mh": mh,
            "mhr": mhr,
            "a_sq": a_sq,
            "neg_r": neg_r,
            "hb_str": hb_str,
            "hc_str": hc_str,
            "mhr_str": mhr_str,
            "r_str": r_str,
            "num1_latex": num1_latex,
            "num2_latex": num2_latex,
            "den2_latex": den2_latex,
            "step1": step1,
            "step1_latex": step1_latex,
            "final_expr": final_expr,
            "final_latex": final_latex,
        }

    raise ValueError(f"Unsupported task_id '{task_id}' in {NODE_ID}")


def _clean_render(
    task: dict[str, Any],
    params: dict[str, Any],
) -> tuple[str, list[str], list[str], list[str], list[str], str, list[str] | None]:
    prompt_sa, target_list, steps_sa, ledger = render_spec_templates(task, params)
    task_id = task["task_id"]

    if task_id == "mul_hcf_monomial_cancel":
        num1_latex, m, nm, den2_latex, factored_latex = (
            params["num1_latex"],
            params["m"],
            params["nm"],
            params["den2_latex"],
            params["factored_latex"],
        )
        we_steps = [
            f"Extract $\\text{{HCF}} = {params['k']}$ from ${num1_latex}$:",
            f"$\\dfrac{{{num1_latex}}}{{{m}x}} \\times \\dfrac{{{nm}x^2}}{{{den2_latex}}} = {factored_latex}$",
        ]
        we_labels = ["Extract monomial HCF", "Write both fractions in factored form"]
        faded_prompt = f"${factored_latex} = \\square$"
        return prompt_sa, target_list, steps_sa, we_steps, we_labels, faded_prompt, ledger

    if task_id == "div_dots_hcf_invert":
        a_sq, m, num2_latex, nm, step1_latex = (
            params["a_sq"],
            params["m"],
            params["num2_latex"],
            params["nm"],
            params["step1_latex"],
        )
        inverted_latex = (
            rf"\dfrac{{x^2 - {a_sq}}}{{{m}x}} \times \dfrac{{{nm}x^2}}{{{num2_latex}}}"
        )
        we_steps = [
            f"$\\dfrac{{x^2 - {a_sq}}}{{{m}x}} \\div \\dfrac{{{num2_latex}}}{{{nm}x^2}} = {inverted_latex}$",
            f"${inverted_latex} = {step1_latex}$",
        ]
        we_labels = ["Invert the divisor first", "Factorise using DOTS and HCF"]
        faded_prompt = f"${step1_latex} = \\square$"
        return prompt_sa, target_list, steps_sa, we_steps, we_labels, faded_prompt, ledger

    if task_id == "mul_trinomial_sign_change":
        tri_latex, a, p_str, q_str, step1_latex = (
            params["tri_latex"],
            params["a"],
            params["p_str"],
            params["q_str"],
            params["step1_latex"],
        )
        tri_factored = (
            rf"\dfrac{{(x {p_str})(x {q_str})}}{{{a} - x}} \times \dfrac{{x - {a}}}{{x {q_str}}}"
        )
        we_steps = [
            f"$\\dfrac{{{tri_latex}}}{{{a} - x}} \\times \\dfrac{{x - {a}}}{{x {q_str}}} = {tri_factored}$",
            f"${tri_factored} = {step1_latex}$",
        ]
        we_labels = ["Factorise monic trinomial", "Apply sign-change to reversed binomial"]
        faded_prompt = f"${step1_latex} = \\square$"
        return prompt_sa, target_list, steps_sa, we_steps, we_labels, faded_prompt, ledger

    if task_id == "div_hcf_trinomial_dots_exp":
        num1_latex, a_sq, num2_latex, den2_latex, step1_latex = (
            params["num1_latex"],
            params["a_sq"],
            params["num2_latex"],
            params["den2_latex"],
            params["step1_latex"],
        )
        inverted_latex = (
            rf"\dfrac{{{num1_latex}}}{{x^2 - {a_sq}}} \times \dfrac{{{den2_latex}}}{{{num2_latex}}}"
        )
        we_steps = [
            f"$\\dfrac{{{num1_latex}}}{{x^2 - {a_sq}}} \\div \\dfrac{{{num2_latex}}}{{{den2_latex}}} = {inverted_latex}$",
            f"${inverted_latex} = {step1_latex}$",
        ]
        we_labels = ["Invert divisor immediately", "Factorise all four expressions"]
        faded_prompt = f"${step1_latex} = \\square$"
        return prompt_sa, target_list, steps_sa, we_steps, we_labels, faded_prompt, ledger

    raise ValueError(f"Unhandled task_id '{task_id}' in {NODE_ID}")


@register_node_generator(NODE_ID)
class MultiplyDivideAlgebraicFractionsGenerator(QuestionGenerator):
    """Atomic micro-generator for gr9_alg_011 matching blueprints/gr9_alg_011/spec.json."""

    def generate(
        self,
        node: NodeRecord,
        cognitive_level: int = 2,
        seed: int | None = None,
        is_placement_mc: bool = False,
    ) -> GeneratedProblemBundle:
        spec = load_node_spec(NODE_ID)
        rng = make_rng(NODE_ID, cognitive_level, seed)
        task_id, sub_variant, occ = select_cycled_slot(_TIER_SLOTS, cognitive_level, seed, rng)
        task = find_task_by_id(spec, task_id, NODE_ID)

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
        twin_task = find_task_by_id(spec, twin_slot[0], NODE_ID)
        twin_seed = (seed + 5) if seed is not None else None
        twin_occ = occ + 3
        twin_params = _sample_task_params(
            twin_slot[0],
            make_rng(NODE_ID, cognitive_level, seed, salt=861),
            seed=twin_seed,
            sub_variant=twin_slot[1],
            occ=twin_occ,
        )
        for retry in range(1, 15):
            if twin_params != params:
                break
            twin_params = _sample_task_params(
                twin_slot[0],
                make_rng(NODE_ID, cognitive_level, seed, salt=861 + retry),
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

        if task_id == "mul_hcf_monomial_cancel":
            k, m, n, nm, kn, expected = (
                params["k"],
                params["m"],
                params["n"],
                params["nm"],
                params["kn"],
                params["expected"],
            )
            w_no_div_m = f"{k * nm}x"
            w_add_exp = f"{kn}x^3"
            w_drop_x = f"{kn}"
            w_drop_k = f"{n}x"
            mc_options, correct_opt = build_mc_options(
                expected,
                [w_no_div_m, w_add_exp, w_drop_x, w_drop_k],
                rng,
                wrap_math=True,
            )
            misconceptions[w_no_div_m] = (
                f"Divide ${nm}$ by ${m}$ to get ${n}$, then multiply by ${k}$ to obtain ${kn}x$."
            )
            misconceptions[w_add_exp] = (
                "When dividing $x^2$ by $x$, subtract exponents ($2 - 1 = 1$), do not add them!"
            )
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"Factor out $\\text{{HCF}} = {k}$ from ${params['num1_latex']}$. What binomial factor cancels diagonally?",
                    expected_sub_answer_exprs=[params["den2_latex"]],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=f"Cancel $({params['den2_latex']})$ and simplify ${k} \\times \\dfrac{{{nm}x^2}}{{{m}x}}$.",
                    expected_sub_answer_exprs=[expected],
                ),
            ]

        elif task_id == "div_dots_hcf_invert":
            a, s, m, n, k = params["a"], params["s"], params["m"], params["n"], params["k"]
            step1, final_expr, final_latex = (
                params["step1"],
                params["final_expr"],
                params["final_latex"],
            )
            w_inv_div = rf"\dfrac{{{k}}}{{{n}x(x {params['rem_str']})}}"
            w_wrong_rem = rf"\dfrac{{{n}x(x {params['cancel_str']})}}{{{k}}}"
            w_drop_x = rf"\dfrac{{{n}(x {params['rem_str']})}}{{{k}}}"
            w_no_reduce = rf"\dfrac{{{params['nm']}x(x {params['rem_str']})}}{{{k * m}}}"
            mc_options, correct_opt = build_mc_options(
                final_latex,
                [w_inv_div, w_wrong_rem, w_drop_x, w_no_reduce],
                rng,
                wrap_math=True,
            )
            misconceptions[f"{k}/({n}*x*(x - ({s * a})))"] = (
                "Keep the first fraction unchanged and invert only the second fraction (the divisor)!"
            )
            misconceptions[f"({k}*(x^2 - {params['a_sq']})*(x + ({s * a})))/({n}*{m}^2*x^3)"] = (
                "Never multiply straight across before inverting the divisor."
            )
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex="Step 1: Flip the second fraction, change $\\div$ to $\\times$, and factorise both the Difference of Two Squares and the HCF.",
                    expected_sub_answer_exprs=[step1],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=f"Step 2: Cancel $(x {params['cancel_str']})$ and simplify $\\dfrac{{{params['nm']}x^2}}{{{m}x}} = {n}x$.",
                    expected_sub_answer_exprs=[final_expr],
                ),
            ]

        elif task_id == "mul_trinomial_sign_change":
            a, step1, final_expr = (
                params["a"],
                params["step1"],
                params["final_expr"],
            )
            w_drop_neg = f"x {params['p_str']}"
            w_half_neg = f"-x {params['p_str']}"
            w_other_root = f"-x {fmt_signed_const(-params['q'])}"
            mc_options, correct_opt = build_mc_options(
                final_expr,
                [w_drop_neg, w_half_neg, w_other_root, f"x {params['neg_p_str']}"],
                rng,
                wrap_math=True,
            )
            misconceptions[w_drop_neg] = (
                f"Because $({a} - x) = -(x - {a})$, cancelling $(x - {a})$ leaves $-1$, changing $(x {params['p_str']})$ to ${final_expr}$."
            )
            misconceptions[w_half_neg] = (
                f"Distribute the negative sign to BOTH terms inside $-(x {params['p_str']})$."
            )
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"Step 1: Factorise ${params['tri_latex']}$ and rewrite ${a} - x = -(x - {a})$.",
                    expected_sub_answer_exprs=[step1],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=f"Step 2: Cancel $(x {params['q_str']})$ and $(x - {a})$, keeping the negative sign.",
                    expected_sub_answer_exprs=[final_expr],
                ),
            ]

        elif task_id == "div_hcf_trinomial_dots_exp":
            m, e, e_minus_1, step1, final_expr, final_latex = (
                params["m"],
                params["e"],
                params["e_minus_1"],
                params["step1"],
                params["final_expr"],
                params["final_latex"],
            )
            w_inv_div = rf"\dfrac{{{m}}}{{x^{{{e_minus_1}}}}}"
            w_add_exp = rf"\dfrac{{x^{{{e + 1}}}}}{{{m}}}"
            w_no_sub_exp = rf"\dfrac{{x^{{{e}}}}}{{{m}}}"
            w_mult_m = f"{m}x^{{{e_minus_1}}}"
            mc_options, correct_opt = build_mc_options(
                final_latex,
                [w_inv_div, w_add_exp, w_no_sub_exp, w_mult_m],
                rng,
                wrap_math=True,
            )
            misconceptions[f"{m}/(x^{e_minus_1})"] = (
                "Flip only the divisor (second fraction), never the dividend (first fraction)!"
            )
            misconceptions[f"(x^{e + 1})/{m}"] = (
                f"Apply the quotient law of exponents: $\\dfrac{{x^{{{e}}}}}{{x}} = x^{{{e} - 1}} = x^{{{e_minus_1}}}$."
            )
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex="Step 1: Invert the divisor and factorise all four expressions using HCF, trinomial, and Difference of Two Squares.",
                    expected_sub_answer_exprs=[step1],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=f"Step 2: Cancel all three common binomials, reduce the numerical HCF, and simplify $\\dfrac{{x^{{{e}}}}}{{x}}$.",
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
            required_ast_form=RequiredASTForm.SIMPLIFIED_RATIONAL,
            expect_integer=False,
        )
