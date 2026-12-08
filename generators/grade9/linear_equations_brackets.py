"""Standalone micro-generator for gr9_equ_001: Linear Equations: Balancing, Brackets and Negative Signs."""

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

NODE_ID = "gr9_equ_001"

_RULE_SUMMARY = (
    "**Linear Equations: Balancing, Brackets and Negative Signs:**\n"
    "1. **Work From the Inside Out ($\\text{BODMAS}$):** Expand inner brackets first, collect like terms inside any outer bracket, then distribute the outer factor.\n"
    "2. **Watch Negative Signs:** A minus sign or negative factor before a bracket multiplies **every** term inside that bracket.\n"
    "3. **Balance Both Sides:** Group variable terms on one side and constants on the other using inverse operations, then divide by the coefficient of $x$."
)

_TIER_SLOTS: dict[int, list[tuple[str, str | None]]] = {
    1: [
        ("solve_linear_both_sides", "pos_x"),
        ("solve_linear_both_sides", "neg_x"),
    ],
    2: [
        ("solve_linear_single_brackets", "pos_a"),
        ("solve_linear_single_brackets", "neg_a"),
    ],
    3: [
        ("solve_linear_negative_bracket", "m1"),
        ("solve_linear_negative_bracket", "m23_pos_b"),
        ("solve_linear_negative_bracket", "m23_neg_b"),
    ],
    4: [
        ("solve_linear_nested_brackets", "neg_s"),
        ("solve_linear_negative_bracket", "m1"),
        ("solve_linear_nested_brackets", "pos_s"),
        ("solve_linear_single_brackets", "neg_a"),
        ("solve_linear_nested_brackets", "neg_s"),
        ("solve_linear_negative_bracket", "m23_neg_b"),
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
    if task_id == "solve_linear_both_sides":
        valid = []
        for c in (2, 3, 4):
            for diff in (2, 3, 4, 5):
                a = c + diff
                for x_sol in (-5, -4, -3, -2, 2, 3, 4, 5, 6):
                    for b in (-9, -7, -5, -3, 2, 4, 6, 8):
                        d = diff * x_sol + b
                        if d == 0 or b == d:
                            continue
                        if a == 5 and b == 2 and c == 2 and d == 11:
                            continue
                        if a == 6 and b == -2 and c == 4 and d == 10:
                            continue
                        if sub_variant == "pos_x" and x_sol <= 0:
                            continue
                        if sub_variant == "neg_x" and x_sol >= 0:
                            continue
                        valid.append((c, diff, x_sol, b))
        c, diff, x_sol, b = pick_from_pool(
            valid, NODE_ID, seed, rng, salt=11 if sub_variant == "pos_x" else 13, occ=occ
        )
        a = c + diff
        d = diff * x_sol + b
        rhs_const = diff * x_sol
        b_disp = fmt_signed_const(b)
        d_disp = fmt_signed_const(d)
        neg_b_disp = fmt_signed_const(-b)
        step0 = f"{a}x - {c}x = {d} {neg_b_disp}"
        step1 = f"{diff}x = {rhs_const}"
        return {
            "c": c,
            "diff": diff,
            "a": a,
            "x_sol": x_sol,
            "b": b,
            "d": d,
            "rhs_const": rhs_const,
            "b_disp": b_disp,
            "d_disp": d_disp,
            "neg_b_disp": neg_b_disp,
            "step0": step0,
            "step1": step1,
        }

    if task_id == "solve_linear_single_brackets":
        valid = []
        for p in (4, 5, 6, 7):
            for q in (2, 3, 4):
                diff = p - q
                if diff < 2:
                    continue
                for a in (-5, -4, -3, -2, 2, 3, 4, 5):
                    for b in (-5, -4, -3, -2, 2, 3, 4, 5):
                        if a == b:
                            continue
                        rhs_const = q * b - p * a
                        if rhs_const == 0 or rhs_const % diff != 0:
                            continue
                        if p == 3 and a == -4 and q == 5 and b == 2:
                            continue
                        if sub_variant == "pos_a" and a <= 0:
                            continue
                        if sub_variant == "neg_a" and a >= 0:
                            continue
                        valid.append((p, q, a, b))
        p, q, a, b = pick_from_pool(
            valid, NODE_ID, seed, rng, salt=17 if sub_variant == "pos_a" else 19, occ=occ
        )
        pa = p * a
        qb = q * b
        diff = p - q
        diff_x_str = fmt_coeff_x(diff)
        rhs_const = qb - pa
        x_sol = rhs_const // diff
        a_in = fmt_signed_const(a)
        b_in = fmt_signed_const(b)
        pa_disp = fmt_signed_const(pa)
        qb_disp = fmt_signed_const(qb)
        step1 = f"{p}x {pa_disp} = {q}x {qb_disp}"
        step2 = f"{diff_x_str} = {rhs_const}"
        return {
            "p": p,
            "q": q,
            "a": a,
            "b": b,
            "pa": pa,
            "qb": qb,
            "diff": diff,
            "diff_x_str": diff_x_str,
            "rhs_const": rhs_const,
            "x_sol": x_sol,
            "a_in": a_in,
            "b_in": b_in,
            "pa_disp": pa_disp,
            "qb_disp": qb_disp,
            "step1": step1,
            "step2": step2,
        }

    if task_id == "solve_linear_negative_bracket":
        valid = []
        for k in (10, 12, 14, 15, 16, 18):
            for m in (1, 2, 3):
                for a in (2, 3):
                    for b in (-5, -4, -3, -2, -1, 1, 2, 3, 4):
                        for c in (2, 3, 4):
                            for d in (-3, -2, -1, 1, 2, 3):
                                ma = m * a
                                neg_mb = -m * b
                                cd = c * d
                                lhs_c = k + neg_mb
                                num = lhs_c - cd
                                den = c + ma
                                g = math.gcd(abs(num), den)
                                s_den = den // g
                                if num == 0 or lhs_c == 0 or s_den <= 1:
                                    continue
                                if k == 15 and m == 1 and a == 2 and b == -4 and c == 3 and d == 1:
                                    continue
                                if sub_variant == "m1" and m != 1:
                                    continue
                                if sub_variant == "m23_pos_b" and not (m in (2, 3) and b > 0):
                                    continue
                                if sub_variant == "m23_neg_b" and not (m in (2, 3) and b < 0):
                                    continue
                                valid.append((k, m, a, b, c, d))
        salt_map = {"m1": 23, "m23_pos_b": 29, "m23_neg_b": 31}
        k, m, a, b, c, d = pick_from_pool(
            valid, NODE_ID, seed, rng, salt=salt_map.get(sub_variant or "", 23), occ=occ
        )
        ma = m * a
        neg_mb = -m * b
        cd = c * d
        lhs_c = k + neg_mb
        num = lhs_c - cd
        den = c + ma
        g = math.gcd(abs(num), den)
        s_num, s_den, x_ans, x_ans_latex = fmt_reduced_frac(num, den)
        m_str = "" if m == 1 else str(m)
        b_in = fmt_signed_const(b)
        d_in = fmt_signed_const(d)
        nmb_disp = fmt_signed_const(neg_mb)
        cd_disp = fmt_signed_const(cd)
        step1 = f"{k} - {ma}x {nmb_disp} = {c}x {cd_disp}"
        step2 = f"{num} = {den}x"
        return {
            "k": k,
            "m": m,
            "a": a,
            "b": b,
            "c": c,
            "d": d,
            "ma": ma,
            "neg_mb": neg_mb,
            "cd": cd,
            "lhs_c": lhs_c,
            "num": num,
            "den": den,
            "g": g,
            "s_num": s_num,
            "s_den": s_den,
            "x_ans": x_ans,
            "x_ans_latex": x_ans_latex,
            "m_str": m_str,
            "b_in": b_in,
            "d_in": d_in,
            "nmb_disp": nmb_disp,
            "cd_disp": cd_disp,
            "step1": step1,
            "step2": step2,
        }

    if task_id == "solve_linear_nested_brackets":
        valid = []
        for p in (2, 3):
            for q in (2, 3, 4, 5, 6):
                for r in (2, 3):
                    for s in (-4, -3, -2, -1, 1, 2, 3):
                        for t in (2, 3, 4, 5, 6):
                            neg_rs = -r * s
                            inner_c = q + neg_rs
                            p_inner_c = p * inner_c
                            if inner_c == 0 or p_inner_c == 0:
                                continue
                            if p == 2 and q == 3 and r == 2 and s == -1 and t == 4:
                                continue
                            if sub_variant == "neg_s" and s >= 0:
                                continue
                            if sub_variant == "pos_s" and s <= 0:
                                continue
                            valid.append((p, q, r, s, t))
        p, q, r, s, t = pick_from_pool(
            valid, NODE_ID, seed, rng, salt=37 if sub_variant == "neg_s" else 41, occ=occ
        )
        neg_rs = -r * s
        inner_c = q + neg_rs
        p_inner_c = p * inner_c
        pr = p * r
        den = t + pr
        g = math.gcd(abs(p_inner_c), den)
        s_num, s_den, x_ans, x_ans_latex = fmt_reduced_frac(p_inner_c, den)
        s_in = fmt_signed_const(s)
        nrs_disp = fmt_signed_const(neg_rs)
        step1 = f"{p}({q} - {r}x {nrs_disp}) = {t}x"
        step2 = f"{p}({inner_c} - {r}x) = {t}x"
        step3 = f"{p_inner_c} - {pr}x = {t}x"
        return {
            "p": p,
            "q": q,
            "r": r,
            "s": s,
            "t": t,
            "neg_rs": neg_rs,
            "inner_c": inner_c,
            "p_inner_c": p_inner_c,
            "pr": pr,
            "den": den,
            "g": g,
            "s_num": s_num,
            "s_den": s_den,
            "x_ans": x_ans,
            "x_ans_latex": x_ans_latex,
            "s_in": s_in,
            "nrs_disp": nrs_disp,
            "step1": step1,
            "step2": step2,
            "step3": step3,
        }

    raise ValueError(f"Unsupported task_id '{task_id}' in {NODE_ID}")


def _clean_render(
    task: dict[str, Any],
    params: dict[str, Any],
) -> tuple[str, list[str], list[str], list[str], list[str], str, str, list[str] | None]:
    prompt_sa, target_list, steps_sa, ledger = render_spec_templates(task, params)
    task_id = task["task_id"]

    if task_id == "solve_linear_both_sides":
        we_steps = [
            f"${params['a']}x - {params['c']}x = {params['d']} {params['neg_b_disp']}$",
            f"${params['step1']}$",
        ]
        we_labels = ["Group variable and constant terms", "Collect like terms on both sides"]
        return prompt_sa, target_list, steps_sa, we_steps, we_labels, r"$x = \square$", str(params["x_sol"]), ledger

    if task_id == "solve_linear_single_brackets":
        we_steps = [
            f"${params['step1']}$",
            f"${params['step2']}$",
        ]
        we_labels = ["Expand both brackets", "Balance x-terms and constants"]
        return prompt_sa, target_list, steps_sa, we_steps, we_labels, r"$x = \square$", str(params["x_sol"]), ledger

    if task_id == "solve_linear_negative_bracket":
        we_steps = [
            f"${params['step1']}$",
            f"${params['step2']}$",
        ]
        we_labels = ["Distribute negative sign across bracket", "Collect constants and x-terms"]
        return prompt_sa, target_list, steps_sa, we_steps, we_labels, r"$x = \square$", str(params["x_ans"]), ledger

    if task_id == "solve_linear_nested_brackets":
        we_steps = [
            f"${params['step1']}$",
            f"${params['step2']}$",
            f"${params['step3']}$",
            f"${params['p_inner_c']} = {params['den']}x$",
        ]
        we_labels = [
            "Expand inner bracket first",
            "Collect constants inside bracket",
            "Distribute outer factor",
            "Balance x-terms to RHS",
        ]
        return prompt_sa, target_list, steps_sa, we_steps, we_labels, r"$x = \square$", str(params["x_ans"]), ledger

    raise ValueError(f"Unhandled task_id '{task_id}' in {NODE_ID}")


@register_node_generator(NODE_ID)
class LinearEquationsBracketsGenerator(QuestionGenerator):
    """Atomic micro-generator for gr9_equ_001 matching blueprints/gr9_equ_001/spec.json."""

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

        if task_id == "solve_linear_both_sides":
            x_sol = params["x_sol"]
            diff = params["diff"]
            _, _, trap_ascii, trap_latex = fmt_reduced_frac(params["d"] + params["b"], diff)
            correct_lbl = f"x = {x_sol}"
            distractors = [
                f"x = {trap_latex}",
                f"x = {-x_sol}",
                f"x = {x_sol + 2}",
                f"x = {x_sol - 1}",
            ]
            mc_options, correct_opt = build_mc_options(correct_lbl, distractors, rng, wrap_math=True)
            misconceptions[f"x = {trap_ascii}"] = (
                "Check your balancing sign! When moving a term across the equals sign, apply the inverse operation to both sides."
            )
            misconceptions[f"x = {-x_sol}"] = (
                "Check the sign when dividing both sides by the coefficient of $x$."
            )
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"Step 1: Subtract ${params['c']}x$ from both sides and move ${params['b_disp']}$ to the $\\text{{RHS}}$.",
                    expected_sub_answer_exprs=[params["step1"]],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=f"Step 2: Divide both sides of ${params['step1']}$ by ${diff}$ to find $x$.",
                    expected_sub_answer_exprs=[f"x = {x_sol}"],
                ),
            ]

        elif task_id == "solve_linear_single_brackets":
            x_sol = params["x_sol"]
            diff = params["diff"]
            _, _, trap_ascii, trap_latex = fmt_reduced_frac(params["qb"] + params["pa"], diff)
            correct_lbl = f"x = {x_sol}"
            distractors = [
                f"x = {trap_latex}",
                f"x = {-x_sol}",
                f"x = {x_sol + 1}",
                f"x = {x_sol - 2}",
            ]
            mc_options, correct_opt = build_mc_options(correct_lbl, distractors, rng, wrap_math=True)
            misconceptions[f"x = {trap_ascii}"] = (
                "Apply the inverse operation to both sides when moving the constant term across the equals sign."
            )
            misconceptions[f"x = {-x_sol}"] = (
                "Double-check the signs after expanding both brackets and balancing like terms."
            )
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"Step 1: Expand ${params['p']}(x {params['a_in']})$ and ${params['q']}(x {params['b_in']})$ using the Distributive Law.",
                    expected_sub_answer_exprs=[params["step1"]],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex="Step 2: Group $x$-terms on one side and constants on the other.",
                    expected_sub_answer_exprs=[params["step2"]],
                ),
                SocraticStepServerOnly(
                    step_index=2,
                    hint_sa_latex=f"Step 3: Divide both sides by ${diff}$ to isolate $x$.",
                    expected_sub_answer_exprs=[f"x = {x_sol}"],
                ),
            ]

        elif task_id == "solve_linear_negative_bracket":
            x_ans = params["x_ans"]
            x_ans_latex = params["x_ans_latex"]
            den = params["den"]
            _, _, trap_ascii, trap_latex = fmt_reduced_frac(
                params["k"] + params["m"] * params["b"] - params["c"] * params["d"], den
            )
            _, _, neg_ascii, neg_latex = fmt_reduced_frac(-params["s_num"], params["s_den"])
            _, _, shift_ascii, shift_latex = fmt_reduced_frac(params["s_num"] + 2, params["s_den"])
            _, _, alt_ascii, alt_latex = fmt_reduced_frac(params["s_num"] - 1, params["s_den"])
            correct_lbl = f"x = {x_ans_latex}"
            mc_options, correct_opt = build_mc_options(
                correct_lbl,
                [f"x = {trap_latex}", f"x = {neg_latex}", f"x = {shift_latex}", f"x = {alt_latex}"],
                rng,
                wrap_math=True,
            )
            misconceptions[f"x = {trap_ascii}"] = (
                "Watch the negative sign before the bracket! Multiply both terms inside the bracket by the negative factor."
            )
            misconceptions[f"x = {neg_ascii}"] = (
                "Check your sign when balancing constants to one side and $x$-terms to the other."
            )
            if len(misconceptions) < 2:
                misconceptions[f"x = {shift_ascii}"] = (
                    "Collect all constant terms carefully before dividing by the coefficient of $x$."
                )
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"Step 1: Distribute $-{params['m']}$ across $({params['a']}x {params['b_in']})$ and ${params['c']}$ across $(x {params['d_in']})$.",
                    expected_sub_answer_exprs=[params["step1"]],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex="Step 2: Collect constants on the $\\text{LHS}$ and $x$-terms on the $\\text{RHS}$.",
                    expected_sub_answer_exprs=[params["step2"]],
                ),
                SocraticStepServerOnly(
                    step_index=2,
                    hint_sa_latex=f"Step 3: Divide both sides by ${den}$ and reduce the fraction to lowest terms.",
                    expected_sub_answer_exprs=[f"x = {x_ans}"],
                ),
            ]

        elif task_id == "solve_linear_nested_brackets":
            x_ans = params["x_ans"]
            x_ans_latex = params["x_ans_latex"]
            p, q, r, s, t = params["p"], params["q"], params["r"], params["s"], params["t"]
            _, _, trap1_ascii, trap1_latex = fmt_reduced_frac(p * (q + r * s), t + p * r)
            _, _, trap2_ascii, trap2_latex = fmt_reduced_frac(p * q - p * r * s, t + p * p * r)
            _, _, neg_ascii, neg_latex = fmt_reduced_frac(-params["s_num"], params["s_den"])
            _, _, alt_ascii, alt_latex = fmt_reduced_frac(params["s_num"] + 1, params["s_den"])
            correct_lbl = f"x = {x_ans_latex}"
            mc_options, correct_opt = build_mc_options(
                correct_lbl,
                [f"x = {trap1_latex}", f"x = {trap2_latex}", f"x = {neg_latex}", f"x = {alt_latex}"],
                rng,
                wrap_math=True,
            )
            misconceptions[f"x = {trap1_ascii}"] = (
                f"Distribute $-{r}$ across both terms of $(x {params['s_in']})$ so the second sign flips too!"
            )
            misconceptions[f"x = {trap2_ascii}"] = (
                "Follow $\\text{BODMAS}$ from the inside out: expand and simplify inside the bracket before multiplying by the outer factor."
            )
            if len(misconceptions) < 2:
                misconceptions[f"x = {neg_ascii}"] = (
                    "Check your signs carefully after expanding both brackets and balancing $x$-terms."
                )
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"Step 1: Expand the inner bracket $-{r}(x {params['s_in']})$ first.",
                    expected_sub_answer_exprs=[params["step1"]],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex="Step 2: Collect constant terms inside the outer bracket.",
                    expected_sub_answer_exprs=[params["step2"]],
                ),
                SocraticStepServerOnly(
                    step_index=2,
                    hint_sa_latex=f"Step 3: Distribute the outer factor ${p}$ across the bracket.",
                    expected_sub_answer_exprs=[params["step3"]],
                ),
                SocraticStepServerOnly(
                    step_index=3,
                    hint_sa_latex=f"Step 4: Add ${params['pr']}x$ to both sides, divide by ${params['den']}$, and simplify.",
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
            fallback_num = (params.get("x_sol") if "x_sol" in params else params.get("s_num", 1))
            for delta in (3, -3, 5):
                fb_key = f"x = {int(fallback_num) + delta}"
                if fb_key not in target_list and fb_key not in misconceptions:
                    misconceptions[fb_key] = (
                        "Check each balancing step by substituting your value of $x$ back into $\\text{LHS}$ and $\\text{RHS}$."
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
