"""Standalone micro-generator for gr9_equ_002: Linear Equations With Numerical Fractions."""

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
from generators.grade9._equations import (
    find_task_by_id,
    fmt_coeff_x,
    fmt_reduced_frac,
    fmt_signed_const,
    pick_from_pool,
    select_cycled_slot,
)

NODE_ID = "gr9_equ_002"

_RULE_SUMMARY = (
    "**Linear Equations With Numerical Fractions (SA Board Method):**\n"
    "1. **Write Whole Numbers Over $1$:** First turn standalone constants (such as $5$) into fractions over $1$ ($\\dfrac{5}{1}$).\n"
    "2. **Multiply Every Term by $\\dfrac{\\text{LCD}}{1}$ and Cancel:** Cancel each denominator down to $1$, wrapping multi-term numerators in brackets.\n"
    "3. **Expand, Balance, and Solve:** Expand brackets (watching minus signs), balance $x$-terms and constants, and simplify."
)

_TIER_SLOTS: dict[int, list[tuple[str, str | None]]] = {
    1: [
        ("solve_frac_sum_const", "low_a"),
        ("solve_frac_cross_binomial", "pos_a"),
        ("solve_frac_sum_const", "high_a"),
        ("solve_frac_cross_binomial", "neg_a"),
    ],
    2: [
        ("solve_frac_cross_binomial", "pos_a"),
        ("solve_frac_cross_binomial", "neg_a"),
    ],
    3: [
        ("solve_frac_binomial_sub_const", "pos_b"),
        ("solve_frac_binomial_sub_const", "neg_b"),
    ],
    4: [
        ("solve_frac_three_terms_mixed", "c1"),
        ("solve_frac_binomial_sub_const", "neg_b"),
        ("solve_frac_three_terms_mixed", "c2"),
        ("solve_frac_cross_binomial", "neg_a"),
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
    if task_id == "solve_frac_sum_const":
        valid = []
        for a in (2, 3, 4, 5):
            for b in (2, 3, 4, 5, 6):
                if a == b:
                    continue
                L = math.lcm(a, b)
                ma = L // a
                mb = L // b
                sum_m = ma + mb
                for x_sol in (2, 3, 4, 5, 6, 8, 9, 10, 12):
                    if (sum_m * x_sol) % L != 0:
                        continue
                    c = (sum_m * x_sol) // L
                    if not (2 <= c <= 20):
                        continue
                    if a == 2 and b == 3 and c == 5:
                        continue
                    if sub_variant == "low_a" and a not in (2, 3):
                        continue
                    if sub_variant == "high_a" and a not in (4, 5):
                        continue
                    valid.append((a, b, x_sol))
        a, b, x_sol = pick_from_pool(
            valid, NODE_ID, seed, rng, salt=11 if sub_variant == "low_a" else 13, occ=occ
        )
        L = math.lcm(a, b)
        ma = L // a
        mb = L // b
        sum_m = ma + mb
        c = (sum_m * x_sol) // L
        rhs_prod = c * L
        ma_str = fmt_coeff_x(ma)
        mb_str = fmt_coeff_x(mb)
        step1 = f"{ma_str} + {mb_str} = {rhs_prod}"
        step2 = f"{sum_m}x = {rhs_prod}"
        return {
            "a": a,
            "b": b,
            "x_sol": x_sol,
            "L": L,
            "ma": ma,
            "mb": mb,
            "sum_m": sum_m,
            "c": c,
            "rhs_prod": rhs_prod,
            "ma_str": ma_str,
            "mb_str": mb_str,
            "step1": step1,
            "step2": step2,
        }

    if task_id == "solve_frac_cross_binomial":
        valid = []
        for p in (2, 3, 4, 5):
            for q in (2, 3, 4, 5):
                if p == q:
                    continue
                L = math.lcm(p, q)
                mp = L // p
                mq = L // q
                diff = mp - mq
                if diff == 0:
                    continue
                for a in (-5, -4, -3, -2, -1, 1, 2, 3, 4, 5):
                    for b in (-5, -4, -3, -2, -1, 1, 2, 3, 4, 5):
                        rhs_const = mq * b - mp * a
                        if rhs_const == 0:
                            continue
                        if p == 2 and q == 3 and a == 1 and b == -1:
                            continue
                        if p == 3 and q == 5 and a == -1 and b == 1:
                            continue
                        if sub_variant == "pos_a" and a <= 0:
                            continue
                        if sub_variant == "neg_a" and a >= 0:
                            continue
                        valid.append((p, q, a, b))
        p, q, a, b = pick_from_pool(
            valid, NODE_ID, seed, rng, salt=17 if sub_variant == "pos_a" else 19, occ=occ
        )
        L = math.lcm(p, q)
        mp = L // p
        mq = L // q
        mpa = mp * a
        mqb = mq * b
        diff = mp - mq
        diff_x_str = fmt_coeff_x(diff)
        rhs_const = mqb - mpa
        g = math.gcd(abs(rhs_const), abs(diff))
        s_num, s_den, x_ans, x_ans_latex = fmt_reduced_frac(rhs_const, diff)
        a_in = fmt_signed_const(a)
        b_in = fmt_signed_const(b)
        mpa_disp = fmt_signed_const(mpa)
        mqb_disp = fmt_signed_const(mqb)
        mp_str = "" if mp == 1 else str(mp)
        mq_str = "" if mq == 1 else str(mq)
        mpx_str = fmt_coeff_x(mp)
        mqx_str = fmt_coeff_x(mq)
        step1 = f"{mp_str}(x {a_in}) = {mq_str}(x {b_in})"
        step2 = f"{mpx_str} {mpa_disp} = {mqx_str} {mqb_disp}"
        neg_mpa_disp = fmt_signed_const(-mpa)
        balance_step = f"{mpx_str} - {mqx_str} = {mqb} {neg_mpa_disp}"
        return {
            "p": p,
            "q": q,
            "a": a,
            "b": b,
            "L": L,
            "mp": mp,
            "mq": mq,
            "mpa": mpa,
            "mqb": mqb,
            "diff": diff,
            "diff_x_str": diff_x_str,
            "rhs_const": rhs_const,
            "g": g,
            "s_num": s_num,
            "s_den": s_den,
            "x_ans": x_ans,
            "x_ans_latex": x_ans_latex,
            "a_in": a_in,
            "b_in": b_in,
            "mpa_disp": mpa_disp,
            "mqb_disp": mqb_disp,
            "neg_mpa_disp": neg_mpa_disp,
            "mp_str": mp_str,
            "mq_str": mq_str,
            "mpx_str": mpx_str,
            "mqx_str": mqx_str,
            "step1": step1,
            "step2": step2,
            "balance_step": balance_step,
        }

    if task_id == "solve_frac_binomial_sub_const":
        valid = []
        for p in (2, 3, 4, 5):
            for q in (2, 3, 4, 5, 6):
                if p == q:
                    continue
                L = math.lcm(p, q)
                mp = L // p
                mq = L // q
                diff = mp - mq
                if diff == 0:
                    continue
                for a in (-4, -3, -2, -1, 1, 2, 3, 4):
                    for b in (-4, -3, -2, -1, 1, 2, 3, 4):
                        for c in (1, 2, 3, 4):
                            cL = c * L
                            mpa = mp * a
                            neg_mqb = -mq * b
                            lhs_c = mpa + neg_mqb
                            rhs_const = cL - lhs_c
                            if lhs_c == 0 or rhs_const == 0:
                                continue
                            if p == 2 and q == 4 and a == 2 and b == -1 and c == 2:
                                continue
                            if sub_variant == "pos_b" and b <= 0:
                                continue
                            if sub_variant == "neg_b" and b >= 0:
                                continue
                            valid.append((p, q, a, b, c))
        p, q, a, b, c = pick_from_pool(
            valid, NODE_ID, seed, rng, salt=23 if sub_variant == "pos_b" else 29, occ=occ
        )
        L = math.lcm(p, q)
        mp = L // p
        mq = L // q
        cL = c * L
        mpa = mp * a
        neg_mqb = -mq * b
        lhs_c = mpa + neg_mqb
        lhs_c_disp = fmt_signed_const(lhs_c)
        diff = mp - mq
        diff_x_str = fmt_coeff_x(diff)
        rhs_const = cL - lhs_c
        g = math.gcd(abs(rhs_const), abs(diff))
        s_num, s_den, x_ans, x_ans_latex = fmt_reduced_frac(rhs_const, diff)
        a_in = fmt_signed_const(a)
        b_in = fmt_signed_const(b)
        mp_str = "" if mp == 1 else str(mp)
        mq_str = "" if mq == 1 else str(mq)
        mpx_str = fmt_coeff_x(mp)
        mqx_str = fmt_coeff_x(mq)
        mpa_disp = fmt_signed_const(mpa)
        nmqb_disp = fmt_signed_const(neg_mqb)
        step1 = f"{mp_str}(x {a_in}) - {mq_str}(x {b_in}) = {cL}"
        step2 = f"{mpx_str} {mpa_disp} - {mqx_str} {nmqb_disp} = {cL}"
        neg_lhs_c_disp = fmt_signed_const(-lhs_c)
        balance_step = f"{diff_x_str} = {cL} {neg_lhs_c_disp}"
        return {
            "p": p,
            "q": q,
            "a": a,
            "b": b,
            "c": c,
            "L": L,
            "mp": mp,
            "mq": mq,
            "cL": cL,
            "mpa": mpa,
            "neg_mqb": neg_mqb,
            "lhs_c": lhs_c,
            "lhs_c_disp": lhs_c_disp,
            "neg_lhs_c_disp": neg_lhs_c_disp,
            "diff": diff,
            "diff_x_str": diff_x_str,
            "rhs_const": rhs_const,
            "g": g,
            "s_num": s_num,
            "s_den": s_den,
            "x_ans": x_ans,
            "x_ans_latex": x_ans_latex,
            "a_in": a_in,
            "b_in": b_in,
            "mp_str": mp_str,
            "mq_str": mq_str,
            "mpx_str": mpx_str,
            "mqx_str": mqx_str,
            "mpa_disp": mpa_disp,
            "nmqb_disp": nmqb_disp,
            "step1": step1,
            "step2": step2,
            "balance_step": balance_step,
        }

    if task_id == "solve_frac_three_terms_mixed":
        valid = []
        for p in (2, 3, 4):
            for q in (3, 4, 5):
                if p == q or (p == 4 and q == 5):
                    continue
                r = math.lcm(p, q)
                if r > 20:
                    continue
                mp = r // p
                mq = r // q
                for a in (2, 3):
                    for b in (-3, -2, -1, 1, 2, 3):
                        for c in (1, 2):
                            for d in (-3, -2, -1, 1, 2, 3):
                                for k in (1, 2, 3):
                                    x_coeff = mp * a - mq * c - 1
                                    const_lhs = mp * b - mq * d
                                    rhs_const = k * r - const_lhs
                                    if x_coeff == 0 or rhs_const == 0:
                                        continue
                                    if sub_variant == "c1" and c != 1:
                                        continue
                                    if sub_variant == "c2" and c != 2:
                                        continue
                                    valid.append((p, q, a, b, c, d, k))
        p, q, a, b, c, d, k = pick_from_pool(
            valid, NODE_ID, seed, rng, salt=31 if sub_variant == "c1" else 37, occ=occ
        )
        r = math.lcm(p, q)
        mp = r // p
        mq = r // q
        kr = k * r
        mpa = mp * a
        mpb = mp * b
        neg_mqc = -mq * c
        neg_mqd = -mq * d
        x_coeff = mpa + neg_mqc - 1
        x_coeff_str = fmt_coeff_x(x_coeff)
        const_lhs = mpb + neg_mqd
        rhs_const = kr - const_lhs
        g = math.gcd(abs(rhs_const), abs(x_coeff))
        s_num, s_den, x_ans, x_ans_latex = fmt_reduced_frac(rhs_const, x_coeff)
        b_in = fmt_signed_const(b)
        d_in = fmt_signed_const(d)
        cx_str = fmt_coeff_x(c)
        mq_str = "" if mq == 1 else str(mq)
        mpb_disp = fmt_signed_const(mpb)
        mqc_abs = mq * c
        mqc_x_str = fmt_coeff_x(mqc_abs)
        nmqd_disp = fmt_signed_const(neg_mqd)
        step1 = f"{mp}({a}x {b_in}) - {mq_str}({cx_str} {d_in}) = {kr} + x"
        step2 = f"{mpa}x {mpb_disp} - {mqc_x_str} {nmqd_disp} = {kr} + x"
        lhs_x = mpa + neg_mqc
        lhs_bal = "-x" if lhs_x == 0 else f"{fmt_coeff_x(lhs_x)} - x"
        rhs_bal = f"{kr}" if const_lhs == 0 else f"{kr} {fmt_signed_const(-const_lhs)}"
        balance_step = f"{lhs_bal} = {rhs_bal}"
        return {
            "p": p,
            "q": q,
            "a": a,
            "b": b,
            "c": c,
            "d": d,
            "k": k,
            "r": r,
            "mp": mp,
            "mq": mq,
            "kr": kr,
            "mpa": mpa,
            "mpb": mpb,
            "neg_mqc": neg_mqc,
            "neg_mqd": neg_mqd,
            "lhs_x": lhs_x,
            "x_coeff": x_coeff,
            "x_coeff_str": x_coeff_str,
            "const_lhs": const_lhs,
            "rhs_const": rhs_const,
            "g": g,
            "s_num": s_num,
            "s_den": s_den,
            "x_ans": x_ans,
            "x_ans_latex": x_ans_latex,
            "b_in": b_in,
            "d_in": d_in,
            "cx_str": cx_str,
            "mq_str": mq_str,
            "mpb_disp": mpb_disp,
            "mqc_abs": mqc_abs,
            "mqc_x_str": mqc_x_str,
            "nmqd_disp": nmqd_disp,
            "step1": step1,
            "step2": step2,
            "balance_step": balance_step,
        }

    raise ValueError(f"Unsupported task_id '{task_id}' in {NODE_ID}")


def _clean_render(
    task: dict[str, Any],
    params: dict[str, Any],
) -> tuple[str, list[str], list[str], list[str], list[str], str, str, list[str] | None]:
    prompt_sa, target_list, steps_sa, ledger = render_spec_templates(task, params)
    task_id = task["task_id"]

    if task_id == "solve_frac_sum_const":
        L, a, b, c = params["L"], params["a"], params["b"], params["c"]
        ma, mb = params["ma"], params["mb"]
        we_steps = [
            rf"$\dfrac{{x}}{{{a}}} + \dfrac{{x}}{{{b}}} = \dfrac{{{c}}}{{1}}$",
            rf"$\dfrac{{\cancel{{{L}}}^{{{ma}}}}}{{1}} \times \dfrac{{x}}{{\cancel{{{a}}}_{{1}}}} + \dfrac{{\cancel{{{L}}}^{{{mb}}}}}{{1}} \times \dfrac{{x}}{{\cancel{{{b}}}_{{1}}}} = \dfrac{{{L}}}{{1}} \times \dfrac{{{c}}}{{1}}$",
            f"${params['step1']}$",
            f"${params['step2']}$",
        ]
        we_labels = [
            f"Write {c} as a fraction over 1",
            f"Multiply every term by {L}/1 and cancel",
            "Write cleared whole-number equation",
            "Collect like terms on LHS",
        ]
        return prompt_sa, target_list, steps_sa, we_steps, we_labels, r"$x = \square$", str(params["x_sol"]), ledger

    if task_id == "solve_frac_cross_binomial":
        L, p, q = params["L"], params["p"], params["q"]
        mp, mq = params["mp"], params["mq"]
        we_steps = [
            rf"$\dfrac{{\cancel{{{L}}}^{{{mp}}}}}{{1}} \times \dfrac{{x {params['a_in']}}}{{\cancel{{{p}}}_{{1}}}} = \dfrac{{\cancel{{{L}}}^{{{mq}}}}}{{1}} \times \dfrac{{x {params['b_in']}}}{{\cancel{{{q}}}_{{1}}}}$",
            f"${params['step1']}$",
            f"${params['step2']}$",
            f"${params['balance_step']}$",
        ]
        we_labels = [
            f"Multiply both sides by {L}/1 and cancel",
            "Write cleared equation with brackets",
            "Expand brackets on both sides",
            "Balance x-terms and constants",
        ]
        if abs(params["diff"]) >= 2:
            we_steps.append(f"${params['diff_x_str']} = {params['rhs_const']}$")
            we_labels.append("Collect like terms on both sides")
        return prompt_sa, target_list, steps_sa, we_steps, we_labels, r"$x = \square$", str(params["x_ans"]), ledger

    if task_id == "solve_frac_binomial_sub_const":
        L, p, q, c = params["L"], params["p"], params["q"], params["c"]
        mp, mq = params["mp"], params["mq"]
        we_steps = [
            rf"$\dfrac{{x {params['a_in']}}}{{{p}}} - \dfrac{{x {params['b_in']}}}{{{q}}} = \dfrac{{{c}}}{{1}}$",
            rf"$\dfrac{{\cancel{{{L}}}^{{{mp}}}}}{{1}} \times \dfrac{{x {params['a_in']}}}{{\cancel{{{p}}}_{{1}}}} - \dfrac{{\cancel{{{L}}}^{{{mq}}}}}{{1}} \times \dfrac{{x {params['b_in']}}}{{\cancel{{{q}}}_{{1}}}} = \dfrac{{{L}}}{{1}} \times \dfrac{{{c}}}{{1}}$",
            f"${params['step1']}$",
            f"${params['step2']}$",
            f"${params['diff_x_str']} {params['lhs_c_disp']} = {params['cL']}$",
            f"${params['balance_step']}$",
        ]
        we_labels = [
            f"Write {c} as a fraction over 1",
            f"Multiply every term by {L}/1 and cancel",
            "Write cleared equation with brackets",
            "Expand brackets watching negative sign",
            "Collect like terms on LHS",
            "Balance constants to RHS",
        ]
        if abs(params["diff"]) >= 2:
            we_steps.append(f"${params['diff_x_str']} = {params['rhs_const']}$")
            we_labels.append("Simplify RHS before dividing")
        return prompt_sa, target_list, steps_sa, we_steps, we_labels, r"$x = \square$", str(params["x_ans"]), ledger

    if task_id == "solve_frac_three_terms_mixed":
        r, p, q, k = params["r"], params["p"], params["q"], params["k"]
        mp, mq = params["mp"], params["mq"]
        bal_line = f"${params['balance_step']}$"
        if abs(params["x_coeff"]) == 1 and params["const_lhs"] == 0:
            bal_lhs, bal_rhs = params["balance_step"].split("=", 1)
            bal_line = f"${bal_rhs.strip()} = {bal_lhs.strip()}$"
        we_steps = [
            rf"$\dfrac{{{params['a']}x {params['b_in']}}}{{{p}}} - \dfrac{{{params['cx_str']} {params['d_in']}}}{{{q}}} = \dfrac{{{k}}}{{1}} + \dfrac{{x}}{{{r}}}$",
            rf"$\dfrac{{\cancel{{{r}}}^{{{mp}}}}}{{1}} \times \dfrac{{{params['a']}x {params['b_in']}}}{{\cancel{{{p}}}_{{1}}}} - \dfrac{{\cancel{{{r}}}^{{{mq}}}}}{{1}} \times \dfrac{{{params['cx_str']} {params['d_in']}}}{{\cancel{{{q}}}_{{1}}}} = \dfrac{{{r}}}{{1}} \times \dfrac{{{k}}}{{1}} + \dfrac{{\cancel{{{r}}}^{{1}}}}{{1}} \times \dfrac{{x}}{{\cancel{{{r}}}_{{1}}}}$",
            f"${params['step1']}$",
            f"${params['step2']}$",
            bal_line,
        ]
        we_labels = [
            f"Write {k} as a fraction over 1",
            f"Multiply every term by {r}/1 and cancel",
            "Write cleared equation with brackets",
            "Expand brackets watching minus sign",
            "Balance x-terms and constants",
        ]
        if abs(params["x_coeff"]) >= 2:
            we_steps.append(f"${params['x_coeff_str']} = {params['rhs_const']}$")
            we_labels.append("Collect like terms on both sides")
        return prompt_sa, target_list, steps_sa, we_steps, we_labels, r"$x = \square$", str(params["x_ans"]), ledger

    raise ValueError(f"Unhandled task_id '{task_id}' in {NODE_ID}")


@register_node_generator(NODE_ID)
class LinearEquationsFractionsGenerator(QuestionGenerator):
    """Atomic micro-generator for gr9_equ_002 matching blueprints/gr9_equ_002/spec.json."""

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
        prompt_sa, target_list, steps_sa, _, _, _, _, ledger = _clean_render(task, params)

        lvl = max(1, min(4, int(cognitive_level)))
        same_task_alt = [
            s for s in _TIER_SLOTS[lvl] if s[0] == task_id and s != (task_id, sub_variant)
        ]
        same_task_any = [s for s in _TIER_SLOTS[lvl] if s[0] == task_id]
        alt_slots = same_task_alt or same_task_any or [(task_id, sub_variant)]
        twin_slot = alt_slots[occ % len(alt_slots)]
        twin_task = find_task_by_id(spec, twin_slot[0], NODE_ID)
        twin_seed = (seed + 5) if seed is not None else None
        twin_occ = occ + 3
        twin_params = _sample_task_params(
            twin_slot[0],
            make_rng(NODE_ID, cognitive_level, seed, salt=881),
            seed=twin_seed,
            sub_variant=twin_slot[1],
            occ=twin_occ,
        )
        for retry in range(1, 15):
            if twin_params != params:
                break
            twin_params = _sample_task_params(
                twin_slot[0],
                make_rng(NODE_ID, cognitive_level, seed, salt=881 + retry),
                seed=(seed + 5 + retry) if seed is not None else None,
                sub_variant=twin_slot[1],
                occ=twin_occ + retry,
            )
        (
            twin_prompt,
            _,
            _,
            twin_we_steps,
            twin_we_labels,
            twin_faded,
            twin_faded_ans,
            _,
        ) = _clean_render(twin_task, twin_params)

        misconceptions: dict[str, str] = {}

        if task_id == "solve_frac_sum_const":
            x_sol = params["x_sol"]
            _, _, trap_ascii, trap_latex = fmt_reduced_frac(params["c"], params["sum_m"])
            correct_lbl = f"x = {x_sol}"
            mc_options, correct_opt = build_mc_options(
                correct_lbl,
                [f"x = {trap_latex}", f"x = {x_sol + 2}", f"x = {-x_sol}", f"x = {params['c']}"],
                rng,
                wrap_math=True,
            )
            misconceptions[f"x = {trap_ascii}"] = (
                f"Multiply EVERY term (including ${params['c']}$) by $\\text{{LCD}} = {params['L']}$!"
            )
            misconceptions[f"x = {params['c']}"] = (
                "Clear all fractions with the LCD before dividing by the coefficient of $x$."
            )
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"Step 1: Multiply every term (including ${params['c']}$) by $\\text{{LCD}} = {params['L']}$.",
                    expected_sub_answer_exprs=[params["step1"]],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex="Step 2: Collect the $x$-terms on the $\\text{LHS}$.",
                    expected_sub_answer_exprs=[params["step2"]],
                ),
                SocraticStepServerOnly(
                    step_index=2,
                    hint_sa_latex=f"Step 3: Divide both sides by ${params['sum_m']}$ to solve for $x$.",
                    expected_sub_answer_exprs=[f"x = {x_sol}"],
                ),
            ]

        elif task_id == "solve_frac_cross_binomial":
            x_ans = params["x_ans"]
            x_ans_latex = params["x_ans_latex"]
            _, _, trap1_ascii, trap1_latex = fmt_reduced_frac(
                params["mqb"] + params["mpa"], params["diff"]
            )
            _, _, neg_ascii, neg_latex = fmt_reduced_frac(-params["s_num"], params["s_den"])
            _, _, alt1_ascii, alt1_latex = fmt_reduced_frac(params["s_num"] + 2, params["s_den"])
            _, _, alt2_ascii, alt2_latex = fmt_reduced_frac(params["s_num"] - 1, params["s_den"])
            correct_lbl = f"x = {x_ans_latex}"
            mc_options, correct_opt = build_mc_options(
                correct_lbl,
                [f"x = {trap1_latex}", f"x = {neg_latex}", f"x = {alt1_latex}", f"x = {alt2_latex}"],
                rng,
                wrap_math=True,
            )
            misconceptions[f"x = {trap1_ascii}"] = (
                "Check your balancing sign when moving the constant term across the equals sign."
            )
            misconceptions[f"x = {neg_ascii}"] = (
                "Double-check the signs after multiplying both sides by the LCD and expanding the brackets."
            )
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"Step 1: Multiply both sides by $\\text{{LCD}} = {params['L']}$ and wrap each numerator in brackets.",
                    expected_sub_answer_exprs=[params["step1"]],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex="Step 2: Expand both brackets using the Distributive Law.",
                    expected_sub_answer_exprs=[params["step2"]],
                ),
                SocraticStepServerOnly(
                    step_index=2,
                    hint_sa_latex="Step 3: Collect $x$-terms on one side, constants on the other, and solve for $x$.",
                    expected_sub_answer_exprs=[f"x = {x_ans}"],
                ),
            ]

        elif task_id == "solve_frac_binomial_sub_const":
            x_ans = params["x_ans"]
            x_ans_latex = params["x_ans_latex"]
            _, _, trap1_ascii, trap1_latex = fmt_reduced_frac(
                params["c"] - params["lhs_c"], params["diff"]
            )
            _, _, trap2_ascii, trap2_latex = fmt_reduced_frac(
                params["cL"] - (params["mpa"] + params["mq"] * params["b"]), params["diff"]
            )
            _, _, neg_ascii, neg_latex = fmt_reduced_frac(-params["s_num"], params["s_den"])
            _, _, alt_ascii, alt_latex = fmt_reduced_frac(params["s_num"] + 3, params["s_den"])
            _, _, alt2_ascii, alt2_latex = fmt_reduced_frac(params["s_num"] + 1, params["s_den"])
            _, _, alt3_ascii, alt3_latex = fmt_reduced_frac(params["s_num"] - 2, params["s_den"])
            correct_lbl = f"x = {x_ans_latex}"
            mc_options, correct_opt = build_mc_options(
                correct_lbl,
                [
                    f"x = {trap1_latex}",
                    f"x = {trap2_latex}",
                    f"x = {neg_latex}",
                    f"x = {alt_latex}",
                    f"x = {alt2_latex}",
                    f"x = {alt3_latex}",
                ],
                rng,
                wrap_math=True,
            )
            misconceptions[f"x = {trap1_ascii}"] = (
                f"Remember to multiply the standalone constant ${params['c']}$ by $\\text{{LCD}} = {params['L']}$ too!"
            )
            misconceptions[f"x = {trap2_ascii}"] = (
                f"Wrap $(x {params['b_in']})$ in brackets so $-{params['mq']}$ distributes to BOTH terms!"
            )
            if len(misconceptions) < 2:
                misconceptions[f"x = {alt_ascii}"] = (
                    "Check both your LCD multiplication and the signs when expanding the subtracted bracket."
                )
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"Step 1: Multiply every term (including ${params['c']}$) by $\\text{{LCD}} = {params['L']}$ with protective brackets.",
                    expected_sub_answer_exprs=[params["step1"]],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=f"Step 2: Expand both brackets, distributing $-{params['mq']}$ across $(x {params['b_in']})$.",
                    expected_sub_answer_exprs=[params["step2"]],
                ),
                SocraticStepServerOnly(
                    step_index=2,
                    hint_sa_latex="Step 3: Collect like terms and solve for $x$.",
                    expected_sub_answer_exprs=[f"x = {x_ans}"],
                ),
            ]

        elif task_id == "solve_frac_three_terms_mixed":
            x_ans = params["x_ans"]
            x_ans_latex = params["x_ans_latex"]
            _, _, trap1_ascii, trap1_latex = fmt_reduced_frac(
                params["k"] - params["const_lhs"], params["x_coeff"]
            )
            _, _, trap2_ascii, trap2_latex = fmt_reduced_frac(
                params["kr"] - (params["mpb"] + params["mq"] * params["d"]), params["x_coeff"]
            )
            _, _, neg_ascii, neg_latex = fmt_reduced_frac(-params["s_num"], params["s_den"])
            _, _, alt_ascii, alt_latex = fmt_reduced_frac(params["s_num"] + 2, params["s_den"])
            _, _, alt2_ascii, alt2_latex = fmt_reduced_frac(params["s_num"] - 1, params["s_den"])
            _, _, alt3_ascii, alt3_latex = fmt_reduced_frac(params["s_num"] + 4, params["s_den"])
            correct_lbl = f"x = {x_ans_latex}"
            mc_options, correct_opt = build_mc_options(
                correct_lbl,
                [
                    f"x = {trap1_latex}",
                    f"x = {trap2_latex}",
                    f"x = {neg_latex}",
                    f"x = {alt_latex}",
                    f"x = {alt2_latex}",
                    f"x = {alt3_latex}",
                ],
                rng,
                wrap_math=True,
            )
            misconceptions[f"x = {trap1_ascii}"] = (
                f"Do not forget to multiply the whole number ${params['k']}$ by $\\text{{LCD}} = {params['r']}$!"
            )
            misconceptions[f"x = {trap2_ascii}"] = (
                f"Protect the second numerator with brackets so $-{params['mq']}$ multiplies BOTH terms!"
            )
            if len(misconceptions) < 2:
                misconceptions[f"x = {alt_ascii}"] = (
                    "Check each term after multiplying by the LCD and collecting like terms."
                )
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"Step 1: Multiply every term (including ${params['k']}$) by $\\text{{LCD}} = {params['r']}$.",
                    expected_sub_answer_exprs=[params["step1"]],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex="Step 2: Expand all brackets carefully, watching the negative multiplier.",
                    expected_sub_answer_exprs=[params["step2"]],
                ),
                SocraticStepServerOnly(
                    step_index=2,
                    hint_sa_latex="Step 3: Collect like terms on both sides and solve for $x$ as a simplified fraction.",
                    expected_sub_answer_exprs=[f"x = {x_ans}"],
                ),
            ]
        else:
            raise ValueError(f"Unhandled task_id '{task_id}'")

        canonical_joined = "; ".join(target_list)
        misconceptions.pop(canonical_joined, None)
        for c_str in target_list:
            misconceptions.pop(c_str, None)
        if len(misconceptions) < 2:
            fallback_num = params.get("x_sol") if "x_sol" in params else params.get("s_num", 1)
            for delta in (4, -4, 7):
                fb_key = f"x = {int(fallback_num) + delta}"
                if fb_key not in target_list and fb_key not in misconceptions:
                    misconceptions[fb_key] = (
                        "Check your cleared equation by multiplying every term on both sides by the LCD."
                    )
                    if len(misconceptions) >= 2:
                        break

        worked_example = build_worked_example_from_steps(
            rule_summary_sa_latex=_RULE_SUMMARY,
            example_prompt_sa_latex=twin_prompt,
            solution_steps=twin_we_steps,
            faded_step_prompt_latex=twin_faded,
            faded_step_canonical_answer=twin_faded_ans,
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
            required_ast_form=RequiredASTForm.ANY_EQUIVALENT,
            expect_integer=False,
        )
