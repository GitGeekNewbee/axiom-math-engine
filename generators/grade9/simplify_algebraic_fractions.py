"""Standalone micro-generator for gr9_alg_010: Simplifying Algebraic Fractions by Factorisation."""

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

NODE_ID = "gr9_alg_010"

_RULE_SUMMARY = (
    "**Simplifying Algebraic Fractions by Factorisation:**\n"
    "1. **Never Cancel Terms Across $+$ or $-$:** Factorise the numerator and denominator into products of factors first, then cancel only identical whole factors.\n"
    "2. **Extract Any HCF First:** Pull out numerical and variable HCFs before applying Difference of Two Squares or monic trinomial factorisation.\n"
    "3. **Sign-Change Rule & Restrictions:** Rewrite $(a - x) = -(x - a)$ so the $-1$ stays visible, and remember a fraction is undefined where its original denominator equals $0$."
)

_TIER_SLOTS: dict[int, list[tuple[str, str | None]]] = {
    1: [
        ("simp_hcf_over_monomial", "pos_m"),
        ("simp_restriction_find", "pos_d"),
        ("simp_hcf_over_monomial", "neg_m"),
        ("simp_restriction_find", "neg_d"),
    ],
    2: [
        ("simp_trinomial_over_dots", "pos_s"),
        ("simp_hcf_trinomial_over_hcf_dots", "pos_s"),
        ("simp_trinomial_over_dots", "neg_s"),
        ("simp_hcf_trinomial_over_hcf_dots", "neg_s"),
    ],
    3: [
        ("simp_dots_over_sign_change", None),
        ("simp_hcf_trinomial_over_hcf_dots", "neg_s"),
    ],
    4: [
        ("simp_dots_over_sign_change", None),
        ("simp_hcf_trinomial_over_hcf_dots", "neg_s"),
        ("simp_trinomial_over_dots", "pos_s"),
        ("simp_hcf_trinomial_over_hcf_dots", "pos_s"),
        ("simp_trinomial_over_dots", "neg_s"),
        ("simp_hcf_over_monomial", "neg_m"),
    ],
}


def _sample_task_params(
    task_id: str,
    rng: random.Random,
    *,
    seed: int | None = None,
    sub_variant: str | None = None,
    occ: int = 0,
) -> dict[str, Any]:
    if task_id == "simp_hcf_over_monomial":
        valid = [
            (k, m)
            for k in (2, 3, 4, 5, 6, 7)
            for m in (-7, -6, -5, -4, -3, -2, 2, 3, 4, 5, 6, 7)
            if (k != 3 or m != -2)
            and (k != 4 or m != 3)
            and (
                (sub_variant == "pos_m" and m > 0)
                or (sub_variant == "neg_m" and m < 0)
                or sub_variant is None
            )
        ]
        k, m = pick_from_pool(
            valid, NODE_ID, seed, rng, salt=11 if sub_variant == "pos_m" else 13, occ=occ
        )
        km = k * m
        km_str = f"+ {km}x" if km > 0 else f"- {-km}x"
        m_str = fmt_signed_const(m)
        num_latex = f"{k}x^2 {km_str}"
        den_latex = f"{k}x"
        step1 = f"({k}x(x {m_str}))/({k}x)"
        factored_latex = rf"\dfrac{{{k}x(x {m_str})}}{{{k}x}}"
        expected = f"x {m_str}"
        return {
            "k": k,
            "m": m,
            "km": km,
            "km_str": km_str,
            "m_str": m_str,
            "num_latex": num_latex,
            "den_latex": den_latex,
            "step1": step1,
            "factored_latex": factored_latex,
            "expected": expected,
        }

    if task_id == "simp_restriction_find":
        valid = [
            (a, d)
            for a in (1, 2, 3, 4, 5, 6)
            for d in (-8, -7, -6, -5, -4, -2, 2, 4, 5, 6, 7, 8)
            if abs(a) != abs(d)
            and (
                (sub_variant == "pos_d" and d > 0)
                or (sub_variant == "neg_d" and d < 0)
                or sub_variant is None
            )
        ]
        a, d = pick_from_pool(
            valid, NODE_ID, seed, rng, salt=17 if sub_variant == "pos_d" else 19, occ=occ
        )
        den_latex = f"x + {d}" if d > 0 else f"x - {-d}"
        restricted_val = -d
        return {
            "a": a,
            "d": d,
            "den_latex": den_latex,
            "restricted_val": restricted_val,
        }

    if task_id == "simp_trinomial_over_dots":
        valid = [
            (a, s, r)
            for a in (2, 3, 4, 5, 6)
            for s in (-1, 1)
            for r in (-8, -7, -6, -5, -4, -1, 1, 3, 4, 5, 6, 7)
            if (r + s * a) != 0
            and abs(r) != a
            and (a != 2 or s != 1 or r != 3)
            and (a != 3 or s != 1 or r != -5)
            and (
                (sub_variant == "pos_s" and s > 0)
                or (sub_variant == "neg_s" and s < 0)
                or sub_variant is None
            )
        ]
        a, s, r = pick_from_pool(
            valid, NODE_ID, seed, rng, salt=23 if sub_variant == "pos_s" else 29, occ=occ
        )
        c_root = s * a
        b = r + c_root
        c = r * c_root
        a_sq = a * a
        b_str = fmt_signed_x(b)
        c_str = fmt_signed_const(c)
        r_str = fmt_signed_const(r)
        cancel_str = f"+ {a}" if s > 0 else f"- {a}"
        rem_str = f"- {a}" if s > 0 else f"+ {a}"
        num_latex = f"x^2 {b_str} {c_str}"
        den_latex = f"x^2 - {a_sq}"
        step1 = f"((x {r_str})(x {cancel_str}))/((x + {a})(x - {a}))"
        step1_latex = rf"\dfrac{{(x {r_str})(x {cancel_str})}}{{(x + {a})(x - {a})}}"
        final_expr = f"(x {r_str})/(x {rem_str})"
        final_latex = rf"\dfrac{{x {r_str}}}{{x {rem_str}}}"
        return {
            "a": a,
            "s": s,
            "r": r,
            "c_root": c_root,
            "b": b,
            "c": c,
            "a_sq": a_sq,
            "b_str": b_str,
            "c_str": c_str,
            "r_str": r_str,
            "cancel_str": cancel_str,
            "rem_str": rem_str,
            "num_latex": num_latex,
            "den_latex": den_latex,
            "step1": step1,
            "step1_latex": step1_latex,
            "final_expr": final_expr,
            "final_latex": final_latex,
        }

    if task_id == "simp_hcf_trinomial_over_hcf_dots":
        valid = []
        for h in (2, 3, 4):
            for m in (2, 3):
                for a in (2, 3, 4, 5):
                    for s in (-1, 1):
                        for r in (-6, -5, -4, -1, 1, 2, 3, 4, 5):
                            c_root_cand = s * a
                            b_cand = r + c_root_cand
                            if b_cand == 0 or abs(r) == a:
                                continue
                            if h == 2 and m == 2 and a == 3 and s == -1 and r == 2:
                                continue
                            if h == 3 and m == 2 and a == 2 and s == -1 and r == 3:
                                continue
                            if sub_variant == "pos_s" and s <= 0:
                                continue
                            if sub_variant == "neg_s" and s >= 0:
                                continue
                            hb_cand = h * b_cand
                            hc_cand = h * r * c_root_cand
                            den_lead_cand = m * h
                            den_const_cand = m * h * a * a
                            prompt_nums = {
                                str(a),
                                str(h),
                                "2",
                                str(abs(hb_cand)),
                                str(abs(hc_cand)),
                                str(den_lead_cand),
                                str(den_const_cand),
                            }
                            # Exclude Worked Example 3 ({4, 5, 6}) and Worked Example 4 ({4, 12, 36}) number sets
                            if {"4", "5", "6"}.issubset(prompt_nums) or {"4", "12", "36"}.issubset(
                                prompt_nums
                            ):
                                continue
                            valid.append((h, m, a, s, r))
        h, m, a, s, r = pick_from_pool(
            valid, NODE_ID, seed, rng, salt=31 if sub_variant == "pos_s" else 37, occ=occ
        )
        c_root = s * a
        b = r + c_root
        c = r * c_root
        a_sq = a * a
        hb = h * b
        hc = h * c
        den_lead = m * h
        den_const = m * h * a_sq
        b_in = fmt_signed_x(b)
        c_in = fmt_signed_const(c)
        hb_str = f"+ {hb}x" if hb > 0 else f"- {-hb}x"
        hc_str = fmt_signed_const(hc)
        r_str = fmt_signed_const(r)
        cancel_str = f"+ {a}" if s > 0 else f"- {a}"
        rem_str = f"- {a}" if s > 0 else f"+ {a}"
        num_latex = f"{h}x^2 {hb_str} {hc_str}"
        den_latex = f"{den_lead}x^2 - {den_const}"
        hcf_latex = rf"\dfrac{{{h}(x^2 {b_in} {c_in})}}{{{den_lead}(x^2 - {a_sq})}}"
        step1 = f"({h}(x {r_str})(x {cancel_str}))/({den_lead}(x + {a})(x - {a}))"
        step1_latex = (
            rf"\dfrac{{{h}(x {r_str})(x {cancel_str})}}{{{den_lead}(x + {a})(x - {a})}}"
        )
        final_expr = f"(x {r_str})/({m}(x {rem_str}))"
        final_latex = rf"\dfrac{{x {r_str}}}{{{m}(x {rem_str})}}"
        return {
            "h": h,
            "m": m,
            "a": a,
            "s": s,
            "r": r,
            "c_root": c_root,
            "b": b,
            "c": c,
            "a_sq": a_sq,
            "hb": hb,
            "hc": hc,
            "den_lead": den_lead,
            "den_const": den_const,
            "b_in": b_in,
            "c_in": c_in,
            "hb_str": hb_str,
            "hc_str": hc_str,
            "r_str": r_str,
            "cancel_str": cancel_str,
            "rem_str": rem_str,
            "num_latex": num_latex,
            "den_latex": den_latex,
            "hcf_latex": hcf_latex,
            "step1": step1,
            "step1_latex": step1_latex,
            "final_expr": final_expr,
            "final_latex": final_latex,
        }

    if task_id == "simp_dots_over_sign_change":
        valid = [2, 5, 6, 7, 8, 9]
        a = pick_from_pool(valid, NODE_ID, seed, rng, salt=41, occ=occ)
        a_sq = a * a
        neg_den = format_sign_change_rewrite(a)
        step1 = f"((x + {a})(x - {a}))/({neg_den})"
        step1_latex = rf"\dfrac{{(x + {a})(x - {a})}}{{{neg_den}}}"
        final_expr = f"-x - {a}"
        return {
            "a": a,
            "a_sq": a_sq,
            "step1": step1,
            "step1_latex": step1_latex,
            "final_expr": final_expr,
        }

    raise ValueError(f"Unsupported task_id '{task_id}' in {NODE_ID}")


def _clean_render(
    task: dict[str, Any],
    params: dict[str, Any],
) -> tuple[str, list[str], list[str], list[str], list[str], str, list[str] | None]:
    prompt_sa, target_list, steps_sa, ledger = render_spec_templates(task, params)
    task_id = task["task_id"]

    if task_id == "simp_hcf_over_monomial":
        den_latex, num_latex, factored_latex = (
            params["den_latex"],
            params["num_latex"],
            params["factored_latex"],
        )
        we_steps = [
            f"Extract $\\text{{HCF}} = {den_latex}$ from the numerator:",
            f"$\\dfrac{{{num_latex}}}{{{den_latex}}} = {factored_latex}$",
        ]
        we_labels = ["Extract monomial HCF", "Write numerator as a product"]
        faded_prompt = f"${factored_latex} = \\square$"
        return prompt_sa, target_list, steps_sa, we_steps, we_labels, faded_prompt, ledger

    if task_id == "simp_restriction_find":
        den_latex = params["den_latex"]
        we_steps = [
            "An algebraic fraction is undefined when its denominator equals $0$:",
            f"${den_latex} = 0$",
        ]
        we_labels = ["Set denominator to zero", "Form the linear equation"]
        faded_prompt = r"$x = \square$"
        return prompt_sa, target_list, steps_sa, we_steps, we_labels, faded_prompt, ledger

    if task_id == "simp_trinomial_over_dots":
        num_latex, den_latex, step1_latex = (
            params["num_latex"],
            params["den_latex"],
            params["step1_latex"],
        )
        we_steps = [
            "Factorise the monic trinomial and Difference of Two Squares:",
            f"$\\dfrac{{{num_latex}}}{{{den_latex}}} = {step1_latex}$",
        ]
        we_labels = ["Identify both factorisations", "Rewrite in factored form"]
        faded_prompt = f"${step1_latex} = \\square$"
        return prompt_sa, target_list, steps_sa, we_steps, we_labels, faded_prompt, ledger

    if task_id == "simp_hcf_trinomial_over_hcf_dots":
        h, den_lead, a, num_latex, den_latex, step1_latex = (
            params["h"],
            params["den_lead"],
            params["a"],
            params["num_latex"],
            params["den_latex"],
            params["step1_latex"],
        )
        b_in = fmt_signed_x(params["b"])
        c_in = fmt_signed_const(params["c"])
        hcf_latex = rf"\dfrac{{{h}(x^2 {b_in} {c_in})}}{{{den_lead}(x^2 - {a * a})}}"
        we_steps = [
            f"$\\dfrac{{{num_latex}}}{{{den_latex}}} = {hcf_latex}$",
            f"${hcf_latex} = {step1_latex}$",
        ]
        we_labels = ["Extract numerical HCFs", "Factorise both inner quadratics"]
        faded_prompt = f"${step1_latex} = \\square$"
        return prompt_sa, target_list, steps_sa, we_steps, we_labels, faded_prompt, ledger

    if task_id == "simp_dots_over_sign_change":
        a, a_sq, step1_latex = params["a"], params["a_sq"], params["step1_latex"]
        dots_latex = rf"\dfrac{{(x + {a})(x - {a})}}{{{a} - x}}"
        we_steps = [
            f"$\\dfrac{{x^2 - {a_sq}}}{{{a} - x}} = {dots_latex}$",
            f"${dots_latex} = {step1_latex}$",
        ]
        we_labels = ["Factorise numerator with DOTS", "Apply sign-change to denominator"]
        faded_prompt = f"${step1_latex} = \\square$"
        return prompt_sa, target_list, steps_sa, we_steps, we_labels, faded_prompt, ledger

    raise ValueError(f"Unhandled task_id '{task_id}' in {NODE_ID}")


@register_node_generator(NODE_ID)
class SimplifyAlgebraicFractionsGenerator(QuestionGenerator):
    """Atomic micro-generator for gr9_alg_010 matching blueprints/gr9_alg_010/spec.json."""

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

        # Anti-spoiler concept-matched twin worked example:
        # Prefer the same task_id (with a different sub_variant when available) so the
        # worked example always models the active practice task's exact concept while
        # using strictly different numbers and a different final answer.
        lvl = max(1, min(4, int(cognitive_level)))
        same_task_diff_variant = [
            s for s in _TIER_SLOTS[lvl] if s[0] == task_id and s[1] != sub_variant
        ]
        same_task_slots = same_task_diff_variant or [(task_id, sub_variant)]
        twin_slot = same_task_slots[occ % len(same_task_slots)]
        twin_task = find_task_by_id(spec, twin_slot[0], NODE_ID)
        twin_seed = (seed + 5) if seed is not None else None
        twin_occ = occ + 3
        twin_params = _sample_task_params(
            twin_slot[0],
            make_rng(NODE_ID, cognitive_level, seed, salt=851),
            seed=twin_seed,
            sub_variant=twin_slot[1],
            occ=twin_occ,
        )
        for retry in range(1, 25):
            cand_prompt, cand_target, _, _, _, _, _ = _clean_render(twin_task, twin_params)
            if (
                twin_params != params
                and cand_prompt != prompt_sa
                and cand_target[-1] != target_list[-1]
            ):
                break
            twin_params = _sample_task_params(
                twin_slot[0],
                make_rng(NODE_ID, cognitive_level, seed, salt=851 + retry),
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
        required_form = RequiredASTForm.SIMPLIFIED_RATIONAL
        expect_integer = False

        if task_id == "simp_hcf_over_monomial":
            k, m, expected = params["k"], params["m"], params["expected"]
            w_cancel_first = f"x {params['km_str']}"
            w_cancel_second = f"{k}x^2 {params['m_str']}"
            w_opp_sign = f"x {fmt_signed_const(-m)}"
            w_keep_k = f"{k}x {params['m_str']}"
            mc_options, correct_opt = build_mc_options(
                expected,
                [w_cancel_first, w_cancel_second, w_opp_sign, w_keep_k],
                rng,
                wrap_math=True,
            )
            misconceptions[f"x + {k * m}*x"] = (
                "Never cancel only the first term across $+$ or $-$! Factor out the HCF from the entire numerator first."
            )
            misconceptions[f"{k}*x^2 + ({m})"] = (
                "Do not divide only the second term by the denominator; factor out the common factor from both terms."
            )
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"Step 1: Factor out $\\text{{HCF}} = {params['den_latex']}$ from the numerator to write the fraction in factored form.",
                    expected_sub_answer_exprs=[params["step1"]],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=f"Step 2: Cancel the common factor ${params['den_latex']}$ to get the simplified binomial.",
                    expected_sub_answer_exprs=[expected],
                ),
            ]

        elif task_id == "simp_restriction_find":
            a, rv = params["a"], params["restricted_val"]
            required_form = RequiredASTForm.STANDARD_DECIMAL_OR_INT
            expect_integer = True
            mc_options, correct_opt = build_mc_options(
                str(rv),
                [str(-rv), str(-a), str(a), "0"],
                rng,
                wrap_math=True,
            )
            misconceptions[str(-rv)] = (
                f"Check the sign! Solve ${params['den_latex']} = 0$ by moving the constant term to the opposite side and flipping its sign."
            )
            misconceptions[str(-a)] = (
                "A fraction is undefined when the DENOMINATOR equals $0$, not the numerator."
            )
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"Which expression in $\\dfrac{{x + {a}}}{{{params['den_latex']}}}$ must not equal $0$?",
                    expected_sub_answer_exprs=[params["den_latex"]],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=f"Solve ${params['den_latex']} = 0$ to find the excluded value of $x$.",
                    expected_sub_answer_exprs=[str(rv)],
                ),
            ]

        elif task_id == "simp_trinomial_over_dots":
            a, r, b, c, a_sq = (
                params["a"],
                params["r"],
                params["b"],
                params["c"],
                params["a_sq"],
            )
            step1, final_expr, final_latex = (
                params["step1"],
                params["final_expr"],
                params["final_latex"],
            )
            w_cancel_x2 = rf"\dfrac{{{b}x {params['c_str']}}}{{-{a_sq}}}"
            w_wrong_rem = rf"\dfrac{{x {params['r_str']}}}{{x {params['cancel_str']}}}"
            w_opp_r = rf"\dfrac{{x {fmt_signed_const(-r)}}}{{x {params['rem_str']}}}"
            w_unreduced = params["step1_latex"]
            mc_options, correct_opt = build_mc_options(
                final_latex,
                [w_cancel_x2, w_wrong_rem, w_opp_r, w_unreduced],
                rng,
                wrap_math=True,
            )
            misconceptions[f"({b}*x + ({c}))/(-{a_sq})"] = (
                "Never cancel $x^2$ across $+$ or $-$ signs! Factorise the numerator and denominator into brackets first."
            )
            misconceptions[f"(x + ({r}))/(x + ({params['c_root']}))"] = (
                f"Cancel the matching factor $(x {params['cancel_str']})$ so $(x {params['rem_str']})$ remains in the denominator."
            )
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex="Step 1: Factorise the monic quadratic trinomial in the numerator and the Difference of Two Squares in the denominator.",
                    expected_sub_answer_exprs=[step1],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=f"Step 2: Cancel the common factor $(x {params['cancel_str']})$ to write the simplified fraction.",
                    expected_sub_answer_exprs=[final_expr],
                ),
            ]

        elif task_id == "simp_hcf_trinomial_over_hcf_dots":
            h, m, r, den_lead = params["h"], params["m"], params["r"], params["den_lead"]
            step1, final_expr, final_latex = (
                params["step1"],
                params["final_expr"],
                params["final_latex"],
            )
            w_left_hcf = rf"\dfrac{{{h}(x {params['r_str']})}}{{{den_lead}(x {params['rem_str']})}}"
            w_drop_m = rf"\dfrac{{x {params['r_str']}}}{{x {params['rem_str']}}}"
            w_flip_m = rf"\dfrac{{{m}(x {params['r_str']})}}{{x {params['rem_str']}}}"
            w_wrong_den = rf"\dfrac{{x {params['r_str']}}}{{{m}(x {params['cancel_str']})}}"
            mc_options, correct_opt = build_mc_options(
                final_latex,
                [w_left_hcf, w_drop_m, w_flip_m, w_wrong_den],
                rng,
                wrap_math=True,
            )
            misconceptions[f"({h}*(x + ({r})))/({den_lead}*(x - ({params['c_root']})))"] = (
                f"Also simplify the numerical HCF fraction $\\dfrac{{{h}}}{{{den_lead}}} = \\dfrac{{1}}{{{m}}}$!"
            )
            misconceptions[f"(x + ({r}))/(x - ({params['c_root']}))"] = (
                f"Keep the remaining factor ${m}$ in the denominator after reducing $\\dfrac{{{h}}}{{{den_lead}}}$."
            )
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"Step 1: Extract $\\text{{HCF}} = {h}$ from the numerator and $\\text{{HCF}} = {den_lead}$ from the denominator, then factorise both quadratics.",
                    expected_sub_answer_exprs=[step1],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=f"Step 2: Cancel $(x {params['cancel_str']})$ and reduce $\\dfrac{{{h}}}{{{den_lead}}}$ completely.",
                    expected_sub_answer_exprs=[final_expr],
                ),
            ]

        elif task_id == "simp_dots_over_sign_change":
            a, step1, final_expr = params["a"], params["step1"], params["final_expr"]
            w_no_neg = f"x + {a}"
            w_half_neg = f"-x + {a}"
            w_sub = f"x - {a}"
            mc_options, correct_opt = build_mc_options(
                final_expr,
                [w_no_neg, w_half_neg, w_sub, f"-x - {a * a}"],
                rng,
                wrap_math=True,
            )
            misconceptions[w_no_neg] = (
                f"Watch the sign change: rewriting $({a} - x) = -(x - {a})$ leaves a factor of $-1$ after cancellation. Apply that minus sign to $(x + {a})$."
            )
            misconceptions[w_half_neg] = (
                f"Distribute the negative sign to BOTH terms inside $-(x + {a})$ — remember that $-(+{a})$ becomes negative too."
            )
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"Step 1: Factorise $x^2 - {params['a_sq']}$ using Difference of Two Squares and rewrite ${a} - x = -(x - {a})$.",
                    expected_sub_answer_exprs=[step1],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=f"Step 2: Cancel $(x - {a})$ and simplify the remaining negative expression.",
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
            required_ast_form=required_form,
            expect_integer=expect_integer,
        )
