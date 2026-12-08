"""Standalone micro-generator for gr9_equ_003: Equations With Variables in the Denominator and Restrictions."""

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
    fmt_signed_const,
    pick_from_pool,
    select_cycled_slot,
)

NODE_ID = "gr9_equ_003"

_RULE_SUMMARY = (
    "**Equations With Variables in the Denominator (Zero-Denominator Test & Board Method):**\n"
    "1. **Zero-Denominator Test (Line 1):** Solve $\\text{denominator} = 0$ to find the value that causes division by zero (undefined) and state the restriction $x \\neq k$.\n"
    "2. **SA Board Method:** Write whole numbers over $1$, multiply **every term** by $\\dfrac{\\text{LCD}}{1}$, and cancel denominators to $1$.\n"
    "3. **Check Your Candidate Root:** If the candidate solution equals a restricted value, reject it and conclude **No Solution**."
)

_TIER_SLOTS: dict[int, list[tuple[str, str | None]]] = {
    1: [
        ("solve_var_denom_monomial", "low_b"),
        ("solve_var_denom_monomial_lcd", "k2"),
        ("solve_var_denom_monomial", "high_b"),
        ("solve_var_denom_monomial_lcd", "k3"),
    ],
    2: [
        ("solve_var_denom_binomial_valid", "pos_a"),
        ("state_restriction_value", "k1"),
        ("solve_var_denom_binomial_valid", "neg_a"),
        ("state_restriction_value", "k23"),
    ],
    3: [
        ("state_restriction_value", "k1"),
        ("solve_var_denom_binomial_valid", "neg_a"),
        ("state_restriction_value", "k23"),
        ("solve_var_denom_binomial_valid", "pos_a"),
    ],
    4: [
        ("solve_var_denom_extraneous_mcq", "ext"),
        ("solve_var_denom_binomial_valid", "pos_a"),
        ("solve_var_denom_extraneous_mcq", "valid"),
        ("state_restriction_value", "k23"),
        ("solve_var_denom_extraneous_mcq", "ext"),
        ("solve_var_denom_binomial_valid", "neg_a"),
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
    if task_id == "solve_var_denom_monomial":
        valid = []
        for a in (2, 3, 4, 5, 6):
            for b in (2, 3, 4, 5):
                for x_sol in (2, 3, 4, 5, 6):
                    c = a + b * x_sol
                    if c > 35:
                        continue
                    if a == 4 and b == 2 and c == 10:
                        continue
                    # Avoid canonical collision with forgot_lcd_on_constant_var_denom trap (c - a - b)
                    if x_sol == c - a - b:
                        continue
                    if sub_variant == "low_b" and b not in (2, 3):
                        continue
                    if sub_variant == "high_b" and b not in (4, 5):
                        continue
                    valid.append((a, b, x_sol))
        a, b, x_sol = pick_from_pool(
            valid, NODE_ID, seed, rng, salt=11 if sub_variant == "low_b" else 13, occ=occ
        )
        c = a + b * x_sol
        diff = c - a
        step1 = f"{a} + {b}x = {c}"
        step2 = f"{b}x = {diff}"
        return {
            "a": a,
            "b": b,
            "x_sol": x_sol,
            "c": c,
            "diff": diff,
            "step1": step1,
            "step2": step2,
        }

    if task_id == "solve_var_denom_monomial_lcd":
        valid = []
        for k in (2, 3):
            for d in (2, 3, 4, 5):
                L_num = math.lcm(k, d)
                mk = L_num // k
                m1 = L_num
                md = L_num // d
                for a in (3, 4, 5, 7):
                    if math.gcd(a, k) != 1:
                        continue
                    for b in (1, 2, 3):
                        lhs_num = mk * a + m1 * b
                        for x_sol in (2, 3, 4, 5):
                            if lhs_num % (md * x_sol) != 0:
                                continue
                            c = lhs_num // (md * x_sol)
                            rhs_cx = md * c
                            if c < 1 or rhs_cx < 2 or math.gcd(c, d) != 1:
                                continue
                            if k == 2 and d == 4 and a == 5 and b == 1 and c == 7:
                                continue
                            if sub_variant == "k2" and k != 2:
                                continue
                            if sub_variant == "k3" and k != 3:
                                continue
                            valid.append((k, d, a, b, x_sol))
        k, d, a, b, x_sol = pick_from_pool(
            valid, NODE_ID, seed, rng, salt=17 if sub_variant == "k2" else 19, occ=occ
        )
        L_num = math.lcm(k, d)
        mk = L_num // k
        m1 = L_num
        md = L_num // d
        lhs_num = mk * a + m1 * b
        c = lhs_num // (md * x_sol)
        rhs_cx = md * c
        rhs_cx_str = fmt_coeff_x(rhs_cx)
        t1 = mk * a
        t2 = m1 * b
        step1 = f"{t1} + {t2} = {rhs_cx_str}"
        step2 = f"{lhs_num} = {rhs_cx_str}"
        return {
            "k": k,
            "d": d,
            "a": a,
            "b": b,
            "x_sol": x_sol,
            "L_num": L_num,
            "mk": mk,
            "m1": m1,
            "md": md,
            "lhs_num": lhs_num,
            "c": c,
            "rhs_cx": rhs_cx,
            "rhs_cx_str": rhs_cx_str,
            "t1": t1,
            "t2": t2,
            "step1": step1,
            "step2": step2,
        }

    if task_id == "state_restriction_value":
        valid = []
        for num in (2, 3, 4, 5, 7):
            for k in (1, 2, 3):
                for a in (-7, -6, -4, -3, -2, -1, 1, 2, 3, 4, 6, 7):
                    restricted_val = -a
                    if restricted_val in (5, -1, 2):
                        continue
                    if sub_variant == "k1" and k != 1:
                        continue
                    if sub_variant == "k23" and k not in (2, 3):
                        continue
                    valid.append((num, k, a))
        num, k, a = pick_from_pool(
            valid, NODE_ID, seed, rng, salt=23 if sub_variant == "k1" else 29, occ=occ
        )
        a_in = fmt_signed_const(a)
        ka = k * a
        ka_disp = fmt_signed_const(ka)
        kx_str = fmt_coeff_x(k)
        restricted_val = -a
        return {
            "num": num,
            "k": k,
            "a": a,
            "a_in": a_in,
            "ka": ka,
            "ka_disp": ka_disp,
            "kx_str": kx_str,
            "restricted_val": restricted_val,
        }

    if task_id == "solve_var_denom_binomial_valid":
        valid = []
        for a in (-4, -3, -2, -1, 1, 2, 3, 4):
            for p in (1, 2, 3, 4):
                for k in (2, 3, 4):
                    for x_sol in (-3, -2, -1, 1, 2, 3, 4, 5, 6):
                        if x_sol + a == 0:
                            continue
                        if p + k * a == 0:
                            continue
                        q = p + k * (x_sol + a)
                        if not (0 < q <= 30) or q == p:
                            continue
                        if a == -2 and p == 3 and k == 2 and q == 7:
                            continue
                        if a == 1 and p == 2 and k == -1 and q == 4:
                            continue
                        # Avoid canonical collision with forgot_lcd_on_constant_var_denom trap (q - p - k)
                        if x_sol == q - p - k:
                            continue
                        if sub_variant == "pos_a" and a <= 0:
                            continue
                        if sub_variant == "neg_a" and a >= 0:
                            continue
                        valid.append((a, p, k, x_sol))
        a, p, k, x_sol = pick_from_pool(
            valid, NODE_ID, seed, rng, salt=31 if sub_variant == "pos_a" else 37, occ=occ
        )
        q = p + k * (x_sol + a)
        restricted_val = -a
        ka = k * a
        const_lhs = p + ka
        const_lhs_disp = fmt_signed_const(const_lhs)
        rhs_const = q - const_lhs
        a_in = fmt_signed_const(a)
        step1 = f"{p} + {k}(x {a_in}) = {q}"
        step2 = f"{k}x {const_lhs_disp} = {q}"
        step3 = f"{k}x = {rhs_const}"
        return {
            "a": a,
            "p": p,
            "k": k,
            "x_sol": x_sol,
            "q": q,
            "restricted_val": restricted_val,
            "ka": ka,
            "const_lhs": const_lhs,
            "const_lhs_disp": const_lhs_disp,
            "rhs_const": rhs_const,
            "a_in": a_in,
            "step1": step1,
            "step2": step2,
            "step3": step3,
        }

    if task_id == "solve_var_denom_extraneous_mcq":
        valid = []
        ext_choices = [True] if sub_variant == "ext" else ([False] if sub_variant == "valid" else [True, False])
        for is_extraneous in ext_choices:
            for a in (3, 4, 5, 6, 7):
                for p in (2, 3, 4, 5):
                    q = (p + a) if is_extraneous else (p + a + 2)
                    cand = q - p
                    alt1 = -a
                    alt2 = p + q
                    if not (a != cand or is_extraneous):
                        continue
                    if cand == alt1 or cand == alt2 or alt2 == a:
                        continue
                    if a == 5 and p == 3 and q == 8:
                        continue
                    valid.append((a, p, is_extraneous))
        a, p, is_extraneous = pick_from_pool(
            valid, NODE_ID, seed, rng, salt=41 if sub_variant == "ext" else 43, occ=occ
        )
        q = (p + a) if is_extraneous else (p + a + 2)
        cand = q - p
        alt1 = -a
        alt2 = p + q
        choices = (
            ["No Solution", f"x = {a}", f"x = {alt1}", f"x = {alt2}"]
            if is_extraneous
            else ["No Solution", f"x = {cand}", f"x = {a}", f"x = {alt1}"]
        )
        correct_choice = "No Solution" if is_extraneous else f"x = {cand}"
        correct_choice_disp = "No Solution" if is_extraneous else f"$x = {cand}$"
        return {
            "a": a,
            "p": p,
            "is_extraneous": is_extraneous,
            "q": q,
            "cand": cand,
            "alt1": alt1,
            "alt2": alt2,
            "choices": choices,
            "correct_choice": correct_choice,
            "correct_choice_disp": correct_choice_disp,
        }

    raise ValueError(f"Unsupported task_id '{task_id}' in {NODE_ID}")


def _clean_render(
    task: dict[str, Any],
    params: dict[str, Any],
) -> tuple[str, list[str], list[str], list[str], list[str], str, str, list[str] | None]:
    prompt_sa, target_list, steps_sa, ledger = render_spec_templates(task, params)
    task_id = task["task_id"]

    if task_id == "solve_var_denom_monomial":
        a, b, c = params["a"], params["b"], params["c"]
        we_steps = [
            rf"Zero-Denominator Test: $x = 0$ gives $\dfrac{{{a}}}{{0}}$ (undefined), so $x \neq 0$",
            rf"$\dfrac{{{a}}}{{x}} + \dfrac{{{b}}}{{1}} = \dfrac{{{c}}}{{x}}$",
            rf"$\dfrac{{\cancel{{x}}^{{1}}}}{{1}} \times \dfrac{{{a}}}{{\cancel{{x}}_{{1}}}} + \dfrac{{x}}{{1}} \times \dfrac{{{b}}}{{1}} = \dfrac{{\cancel{{x}}^{{1}}}}{{1}} \times \dfrac{{{c}}}{{\cancel{{x}}_{{1}}}}$",
            f"${params['step1']}$",
            f"${params['step2']}$",
        ]
        we_labels = [
            "Run Zero-Denominator Test for restriction",
            f"Write {b} as a fraction over 1",
            "Multiply every term by x/1 and cancel",
            "Write cleared linear equation",
            "Balance constants to RHS",
        ]
        return prompt_sa, target_list, steps_sa, we_steps, we_labels, r"$x = \square$", str(params["x_sol"]), ledger

    if task_id == "solve_var_denom_monomial_lcd":
        L_num, k, d = params["L_num"], params["k"], params["d"]
        a, b, c = params["a"], params["b"], params["c"]
        mk, md = params["mk"], params["md"]
        we_steps = [
            rf"Zero-Denominator Test: ${k}x = 0$ makes $\dfrac{{{a}}}{{0}}$ (undefined), so $x \neq 0$",
            rf"$\dfrac{{\cancel{{{L_num}x}}^{{{mk}}}}}{{1}} \times \dfrac{{{a}}}{{\cancel{{{k}x}}_{{1}}}} + \dfrac{{{L_num}\cancel{{x}}^{{1}}}}{{1}} \times \dfrac{{{b}}}{{\cancel{{x}}_{{1}}}} = \dfrac{{\cancel{{{L_num}}}^{{{md}}}x}}{{1}} \times \dfrac{{{c}}}{{\cancel{{{d}}}_{{1}}}}$",
            f"${params['step1']}$",
            f"${params['step2']}$",
        ]
        we_labels = [
            "Run Zero-Denominator Test for restriction",
            f"Multiply every term by {L_num}x/1 and cancel",
            "Write cleared linear equation",
            "Add constants on LHS",
        ]
        return prompt_sa, target_list, steps_sa, we_steps, we_labels, r"$x = \square$", str(params["x_sol"]), ledger

    if task_id == "state_restriction_value":
        we_steps = [
            "Zero-Denominator Test: a fraction is undefined when its denominator equals $0$:",
            f"${params['kx_str']} {params['ka_disp']} = 0$",
        ]
        we_labels = [
            "Apply Zero-Denominator Test",
            "Equate denominator to zero",
        ]
        return (
            prompt_sa,
            target_list,
            steps_sa,
            we_steps,
            we_labels,
            r"$x = \square$",
            str(params["restricted_val"]),
            ledger,
        )

    if task_id == "solve_var_denom_binomial_valid":
        p, k, q = params["p"], params["k"], params["q"]
        a_in = params["a_in"]
        rv = params["restricted_val"]
        step3_line = f"${params['step3']}$"
        if str(abs(int(params["x_sol"]))) in str(abs(int(params["rhs_const"]))):
            # Swap sides so RHS is kx and never trips faded-step substring filtering
            step3_line = f"${params['rhs_const']} = {params['k']}x$"
        we_steps = [
            rf"Zero-Denominator Test: $x {a_in} = 0$ gives $x = {rv}$ (undefined), so $x \neq {rv}$",
            rf"$\dfrac{{{p}}}{{x {a_in}}} + \dfrac{{{k}}}{{1}} = \dfrac{{{q}}}{{x {a_in}}}$",
            rf"$\dfrac{{\cancel{{(x {a_in})}}^{{1}}}}{{1}} \times \dfrac{{{p}}}{{\cancel{{(x {a_in})}}_{{1}}}} + \dfrac{{x {a_in}}}{{1}} \times \dfrac{{{k}}}{{1}} = \dfrac{{\cancel{{(x {a_in})}}^{{1}}}}{{1}} \times \dfrac{{{q}}}{{\cancel{{(x {a_in})}}_{{1}}}}$",
            f"${params['step1']}$",
            f"${params['step2']}$",
            step3_line,
        ]
        we_labels = [
            "Run Zero-Denominator Test for restriction",
            f"Write {k} as a fraction over 1",
            f"Multiply every term by (x {a_in})/1 and cancel",
            "Write cleared equation with brackets",
            "Expand bracket and collect constants",
            "Isolate x-term on LHS",
        ]
        return prompt_sa, target_list, steps_sa, we_steps, we_labels, r"$x = \square$", str(params["x_sol"]), ledger

    if task_id == "solve_var_denom_extraneous_mcq":
        a, p, q = params["a"], params["p"], params["q"]
        we_steps = [
            rf"Zero-Denominator Test: $x - {a} = 0$ gives $\dfrac{{{p}}}{{0}}$ (undefined), so $x \neq {a}$",
            rf"$\dfrac{{\cancel{{(x - {a})}}^{{1}}}}{{1}} \times \dfrac{{{p}}}{{\cancel{{(x - {a})}}_{{1}}}} + \dfrac{{\cancel{{(x - {a})}}^{{1}}}}{{1}} \times \dfrac{{x}}{{\cancel{{(x - {a})}}_{{1}}}} = \dfrac{{\cancel{{(x - {a})}}^{{1}}}}{{1}} \times \dfrac{{{q}}}{{\cancel{{(x - {a})}}_{{1}}}}$",
            f"${params['p']} + x = {params['q']}$",
        ]
        we_labels = [
            "Run Zero-Denominator Test for restriction",
            f"Multiply every term by (x - {a})/1 and cancel",
            "Write cleared linear equation",
        ]
        return prompt_sa, target_list, steps_sa, we_steps, we_labels, r"$x = \square$", str(params["cand"]), ledger

    raise ValueError(f"Unhandled task_id '{task_id}' in {NODE_ID}")


@register_node_generator(NODE_ID)
class EquationsVariableDenominatorsGenerator(QuestionGenerator):
    """Atomic micro-generator for gr9_equ_003 matching blueprints/gr9_equ_003/spec.json."""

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
        req_ast = RequiredASTForm.ANY_EQUIVALENT
        expect_int = False

        if task_id == "solve_var_denom_monomial":
            x_sol = params["x_sol"]
            trap_val = params["c"] - params["a"] - params["b"]
            mc_options, correct_opt = build_mc_options(
                f"x = {x_sol}",
                [f"x = {trap_val}", f"x = {-x_sol}", f"x = {x_sol + 2}", f"x = {params['diff']}"],
                rng,
                wrap_math=True,
            )
            misconceptions[f"x = {trap_val}"] = (
                "Multiply every term (including the whole-number constant) by $\\text{LCD} = x$ before solving!"
            )
            misconceptions[f"x = {-x_sol}"] = (
                "Check your signs when subtracting the constant from both sides."
            )
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"Step 1: State $x \\neq 0$ and multiply every term (including ${params['b']}$) by $x$.",
                    expected_sub_answer_exprs=[params["step1"]],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=f"Step 2: Subtract ${params['a']}$ from both sides to isolate ${params['b']}x$.",
                    expected_sub_answer_exprs=[params["step2"]],
                ),
                SocraticStepServerOnly(
                    step_index=2,
                    hint_sa_latex=f"Step 3: Divide by ${params['b']}$ and verify $x \\neq 0$.",
                    expected_sub_answer_exprs=[f"x = {x_sol}"],
                ),
            ]

        elif task_id == "solve_var_denom_monomial_lcd":
            x_sol = params["x_sol"]
            mc_options, correct_opt = build_mc_options(
                f"x = {x_sol}",
                [
                    f"x = {x_sol + 1}",
                    f"x = {-x_sol}",
                    f"x = {params['lhs_num']}",
                    f"x = {x_sol + 3}",
                ],
                rng,
                wrap_math=True,
            )
            misconceptions[f"x = {params['lhs_num']}"] = (
                f"After adding constants on the $\\text{{LHS}}$, divide both sides by ${params['rhs_cx']}$."
            )
            misconceptions[f"x = {-x_sol}"] = (
                "Check your signs when clearing the denominators with the positive algebraic LCD."
            )
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"Step 1: State $x \\neq 0$ and multiply every term by $\\text{{LCD}} = {params['L_num']}x$.",
                    expected_sub_answer_exprs=[params["step1"]],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex="Step 2: Add the constants on the $\\text{LHS}$.",
                    expected_sub_answer_exprs=[params["step2"]],
                ),
                SocraticStepServerOnly(
                    step_index=2,
                    hint_sa_latex=f"Step 3: Divide both sides by ${params['rhs_cx']}$ and confirm $x \\neq 0$.",
                    expected_sub_answer_exprs=[f"x = {x_sol}"],
                ),
            ]

        elif task_id == "state_restriction_value":
            rv = params["restricted_val"]
            req_ast = RequiredASTForm.STANDARD_DECIMAL_OR_INT
            expect_int = True
            mc_options, correct_opt = build_mc_options(
                str(rv),
                [str(params["a"]), "0", str(-params["ka"]), str(rv + 2), str(rv - 1)],
                rng,
                wrap_math=True,
            )
            misconceptions[str(params["a"])] = (
                "Check the sign of the restriction! Solve denominator $= 0$ (so $x + a = 0$ gives $x = -a$)."
            )
            misconceptions["0"] = (
                f"Set the full denominator ${params['kx_str']} {params['ka_disp']} = 0$ and solve for $x$."
            )
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"Step 1: Set the denominator equal to zero: ${params['kx_str']} {params['ka_disp']} = 0$.",
                    expected_sub_answer_exprs=[str(-params["ka"])] if params["k"] > 1 else [str(rv)],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex="Step 2: Isolate $x$ to find the single restricted value.",
                    expected_sub_answer_exprs=[str(rv)],
                ),
            ]

        elif task_id == "solve_var_denom_binomial_valid":
            x_sol = params["x_sol"]
            trap_val = params["q"] - params["p"] - params["k"]
            mc_options, correct_opt = build_mc_options(
                f"x = {x_sol}",
                [
                    f"x = {trap_val}",
                    f"x = {params['restricted_val']}",
                    f"x = {-x_sol}",
                    f"x = {x_sol + 2}",
                    f"x = {x_sol - 2}",
                    f"x = {x_sol + 4}",
                ],
                rng,
                wrap_math=True,
            )
            misconceptions[f"x = {trap_val}"] = (
                f"Multiply every term (including ${params['k']}$) by $\\text{{LCD}} = (x {params['a_in']})$!"
            )
            misconceptions[f"x = {params['restricted_val']}"] = (
                f"Remember $x \\neq {params['restricted_val']}$ is the excluded restriction, not the solution."
            )
            if len(misconceptions) < 2:
                misconceptions[f"x = {-x_sol}"] = (
                    "Check your signs when expanding the bracket and balancing constants across the equals sign."
                )
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"Step 1: State $x \\neq {params['restricted_val']}$ and multiply every term by $(x {params['a_in']})$.",
                    expected_sub_answer_exprs=[params["step1"]],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex="Step 2: Expand the bracket and collect constants on the $\\text{LHS}$.",
                    expected_sub_answer_exprs=[params["step2"]],
                ),
                SocraticStepServerOnly(
                    step_index=2,
                    hint_sa_latex="Step 3: Isolate the $x$-term on the $\\text{LHS}$.",
                    expected_sub_answer_exprs=[params["step3"]],
                ),
                SocraticStepServerOnly(
                    step_index=3,
                    hint_sa_latex=f"Step 4: Divide by ${params['k']}$ and check $x \\neq {params['restricted_val']}$.",
                    expected_sub_answer_exprs=[f"x = {x_sol}"],
                ),
            ]

        elif task_id == "solve_var_denom_extraneous_mcq":
            a, p, q, cand, alt1, alt2 = (
                params["a"],
                params["p"],
                params["q"],
                params["cand"],
                params["alt1"],
                params["alt2"],
            )
            is_ext = params["is_extraneous"]
            def _fmt_choice(ch: str) -> str:
                return ch if ch == "No Solution" else f"${ch}$"

            correct_lbl = _fmt_choice(params["correct_choice"])
            distractor_lbls = [
                _fmt_choice(ch) for ch in params["choices"] if ch != params["correct_choice"]
            ]
            mc_options, correct_opt = build_mc_options(
                correct_lbl, distractor_lbls, rng, wrap_math=False
            )
            if is_ext:
                misconceptions[f"x = {a}"] = (
                    f"Always check your candidate root against $x \\neq {a}$! Here $x = {a}$ makes the denominator zero, so there is No Solution."
                )
            else:
                misconceptions["No Solution"] = (
                    f"Check the restriction carefully: candidate $x = {cand}$ does NOT equal ${a}$, so it is a valid solution!"
                )
            misconceptions[f"x = {alt1}"] = (
                f"Check the sign of the restriction and your algebra: $x - {a} = 0$ gives $x = {a}$, not $x = {alt1}$."
            )
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"Step 1: State the restriction $x \\neq {a}$ and multiply every term by $(x - {a})$ to get ${p} + x = {q}$.",
                    expected_sub_answer_exprs=[f"{p} + x = {q}"],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=f"Step 2: Find the candidate $x = {cand}$ and compare it with $x \\neq {a}$.",
                    expected_sub_answer_exprs=[params["correct_choice"]],
                ),
            ]
        else:
            raise ValueError(f"Unhandled task_id '{task_id}'")

        canonical_joined = "; ".join(target_list)
        misconceptions.pop(canonical_joined, None)
        for c_str in target_list:
            misconceptions.pop(c_str, None)
        if len(misconceptions) < 2 and task_id != "solve_var_denom_extraneous_mcq":
            base_n = int(params.get("x_sol", params.get("restricted_val", 1)))
            for delta in (3, -3, 5):
                fb_key = str(base_n + delta) if task_id == "state_restriction_value" else f"x = {base_n + delta}"
                if fb_key not in target_list and fb_key not in misconceptions:
                    misconceptions[fb_key] = (
                        "Check your denominator restriction and re-verify every term after multiplying by the LCD."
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
            required_ast_form=req_ast,
            expect_integer=expect_int,
        )
