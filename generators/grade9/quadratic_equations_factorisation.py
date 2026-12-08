"""Standalone micro-generator for gr9_equ_004: Quadratic Equations Solved by Factorisation."""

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
from app.generators.spec_engine import load_node_spec, to_display_latex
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
    fmt_reduced_frac,
    fmt_signed_const,
    fmt_signed_x,
    pick_from_pool,
    select_cycled_slot,
)

NODE_ID = "gr9_equ_004"

_RULE_SUMMARY = (
    "**Quadratic Equations Solved by Factorisation (SA CAPS Layout):**\n"
    "1. **Set to Zero First:** Expand any brackets and move all terms to one side so the equation reads $ax^2 + bx + c = 0$.\n"
    "2. **Factorise Completely:** Check for a monomial $\\text{HCF}$ (never divide both sides by $x$), Difference of Two Squares, or a quadratic trinomial.\n"
    "3. **Zero-Product Property on One Line:** Write $A = 0 \\quad \\text{or} \\quad B = 0$, then conclude with $\\therefore x = r_1 \\quad \\text{or} \\quad x = r_2$ (roots in any order)."
)

_TIER_SLOTS: dict[int, list[tuple[str, str | None]]] = {
    1: [
        ("quad_prefactored_roots", "r1_small"),
        ("quad_hcf_rearrange", "pos_k"),
        ("quad_prefactored_roots", "r1_large"),
        ("quad_hcf_rearrange", "neg_k"),
    ],
    2: [
        ("quad_hcf_rearrange", "pos_k"),
        ("quad_hcf_rearrange", "neg_k"),
    ],
    3: [
        ("quad_dots_rearrange", "monic"),
        ("quad_trinomial_rearrange", "pos_b"),
        ("quad_dots_rearrange", "non_monic"),
        ("quad_trinomial_rearrange", "neg_b"),
    ],
    4: [
        ("quad_expand_non_zero_rhs", "pos_b"),
        ("quad_dots_rearrange", "non_monic"),
        ("quad_expand_non_zero_rhs", "neg_b"),
        ("quad_trinomial_rearrange", "neg_b"),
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
    if task_id == "quad_prefactored_roots":
        valid = []
        for a in (2, 3, 4, 5):
            for b in (-5, -3, -1, 1, 3, 5):
                if math.gcd(a, abs(b)) != 1:
                    continue
                for c in (-6, -5, -4, -2, -1, 1, 2, 4, 5, 6):
                    r1_num = -b
                    r1_den = a
                    r2 = -c
                    if r1_num == r2 * r1_den:
                        continue
                    # Avoid canonical collision with forgot_sign_flip_on_factor_root trap (r1 == c)
                    if -b == c * a:
                        continue
                    if a == 2 and b == 1 and c == -3:
                        continue
                    r1_is_smaller = (r1_num / r1_den) < r2
                    if sub_variant == "r1_small" and not r1_is_smaller:
                        continue
                    if sub_variant == "r1_large" and r1_is_smaller:
                        continue
                    valid.append((a, b, c))
        a, b, c = pick_from_pool(
            valid, NODE_ID, seed, rng, salt=11 if sub_variant == "r1_small" else 13, occ=occ
        )
        g = math.gcd(a, abs(b))
        r1_num, r1_den, r1_str, r1_latex = fmt_reduced_frac(-b, a)
        r2 = -c
        neg_b = -b
        b_in = fmt_signed_const(b)
        c_in = fmt_signed_const(c)
        zero_prod_eq = f"{a}x {b_in} = 0 or x {c_in} = 0"
        roots_eq = f"x = {r1_str} or x = {r2}"
        return {
            "a": a,
            "b": b,
            "c": c,
            "neg_b": neg_b,
            "g": g,
            "r1_num": r1_num,
            "r1_den": r1_den,
            "r2": r2,
            "r1_str": r1_str,
            "r1_latex": r1_latex,
            "b_in": b_in,
            "c_in": c_in,
            "zero_prod_eq": zero_prod_eq,
            "roots_eq": roots_eq,
        }

    if task_id == "quad_hcf_rearrange":
        valid = [
            k
            for k in (-15, -11, -9, -7, -6, -4, 4, 6, 7, 8, 9, 11, 14)
            if k not in (5, 12)
            and (
                (sub_variant == "pos_k" and k > 0)
                or (sub_variant == "neg_k" and k < 0)
                or sub_variant is None
            )
        ]
        k = pick_from_pool(
            valid, NODE_ID, seed, rng, salt=17 if sub_variant == "pos_k" else 19, occ=occ
        )
        k_disp = fmt_signed_const(-k)
        k_in = fmt_signed_const(-k)
        std_eq = f"x^2 {k_disp}x = 0"
        fact_eq = f"x(x {k_in}) = 0"
        zero_prod_eq = f"x = 0 or x {k_in} = 0"
        roots_eq = f"x = 0 or x = {k}"
        return {
            "k": k,
            "k_disp": k_disp,
            "k_in": k_in,
            "std_eq": std_eq,
            "fact_eq": fact_eq,
            "zero_prod_eq": zero_prod_eq,
            "roots_eq": roots_eq,
        }

    if task_id == "quad_dots_rearrange":
        valid = []
        for a in (1, 2, 3, 4, 5):
            for b in (2, 3, 4, 5, 7, 9):
                if math.gcd(a, b) != 1:
                    continue
                if (a == 5 and b == 4) or (a == 1 and b == 8):
                    continue
                if sub_variant == "monic" and a != 1:
                    continue
                if sub_variant == "non_monic" and a == 1:
                    continue
                valid.append((a, b))
        a, b = pick_from_pool(
            valid, NODE_ID, seed, rng, salt=23 if sub_variant == "monic" else 29, occ=occ
        )
        a2 = a * a
        b2 = b * b
        neg_b = -b
        a2_str = "" if a == 1 else str(a2)
        a_str = "" if a == 1 else str(a)
        g = math.gcd(a, b)
        sn, sd, r_pos, r_pos_latex = fmt_reduced_frac(b, a)
        _, _, r_neg, r_neg_latex = fmt_reduced_frac(-b, a)
        std_eq = f"{a2_str}x^2 - {b2} = 0"
        fact_eq = f"({a_str}x + {b})({a_str}x - {b}) = 0"
        zero_prod_eq = f"{a_str}x + {b} = 0 or {a_str}x - {b} = 0"
        roots_eq = f"x = {r_neg} or x = {r_pos}"
        return {
            "a": a,
            "b": b,
            "a2": a2,
            "b2": b2,
            "neg_b": neg_b,
            "a2_str": a2_str,
            "a_str": a_str,
            "g": g,
            "sn": sn,
            "sd": sd,
            "r_pos": r_pos,
            "r_neg": r_neg,
            "r_pos_latex": r_pos_latex,
            "r_neg_latex": r_neg_latex,
            "std_eq": std_eq,
            "fact_eq": fact_eq,
            "zero_prod_eq": zero_prod_eq,
            "roots_eq": roots_eq,
        }

    if task_id == "quad_trinomial_rearrange":
        valid = []
        for p in (-8, -6, -5, -4, -3, -2, -1, 1, 2, 3, 4, 5, 6):
            for q in (-7, -5, -4, -3, -2, -1, 1, 2, 3, 4, 5, 7):
                if p >= q:
                    continue
                b = p + q
                if b in (-1, 0, 1):
                    continue
                if (p == 3 and q == 2) or (p == 2 and q == 3):
                    continue
                if (p == 7 and q == 3) or (p == 3 and q == 7):
                    continue
                if sub_variant == "pos_b" and b <= 0:
                    continue
                if sub_variant == "neg_b" and b >= 0:
                    continue
                valid.append((p, q))
        p, q = pick_from_pool(
            valid, NODE_ID, seed, rng, salt=31 if sub_variant == "pos_b" else 37, occ=occ
        )
        b = p + q
        c = p * q
        neg_c = -c
        r1 = -p
        r2 = -q
        b_disp = fmt_signed_x(b)
        c_disp = fmt_signed_const(c)
        p_in = fmt_signed_const(p)
        q_in = fmt_signed_const(q)
        std_eq = f"x^2 {b_disp} {c_disp} = 0"
        fact_eq = f"(x {p_in})(x {q_in}) = 0"
        zero_prod_eq = f"x {p_in} = 0 or x {q_in} = 0"
        roots_eq = f"x = {r1} or x = {r2}"
        return {
            "p": p,
            "q": q,
            "b": b,
            "c": c,
            "neg_c": neg_c,
            "r1": r1,
            "r2": r2,
            "b_disp": b_disp,
            "c_disp": c_disp,
            "p_in": p_in,
            "q_in": q_in,
            "std_eq": std_eq,
            "fact_eq": fact_eq,
            "zero_prod_eq": zero_prod_eq,
            "roots_eq": roots_eq,
        }

    if task_id == "quad_expand_non_zero_rhs":
        valid = []
        for p in (-7, -5, -4, -3, -2, 2, 3, 4, 5, 6, 8):
            for q in (-6, -4, -3, -2, 1, 2, 3, 4, 5, 6):
                if p >= q:
                    continue
                b = p + q
                c = p * q
                neg_c = -c
                if abs(b) < 2 or c == 0:
                    continue
                if (p == 7 and q == 3) or (p == 3 and q == 7):
                    continue
                r1, r2 = -p, -q
                # Guard against canonical collision with zero_product_non_zero_rhs trap
                if r1 in (neg_c, neg_c - b) or r2 in (neg_c, neg_c - b):
                    continue
                if sub_variant == "pos_b" and b <= 0:
                    continue
                if sub_variant == "neg_b" and b >= 0:
                    continue
                valid.append((p, q))
        p, q = pick_from_pool(
            valid, NODE_ID, seed, rng, salt=41 if sub_variant == "pos_b" else 43, occ=occ
        )
        b = p + q
        c = p * q
        neg_c = -c
        r1 = -p
        r2 = -q
        b_in = fmt_signed_const(b)
        b_disp = fmt_signed_x(b)
        c_disp = fmt_signed_const(c)
        p_in = fmt_signed_const(p)
        q_in = fmt_signed_const(q)
        std_eq = f"x^2 {b_disp} {c_disp} = 0"
        fact_eq = f"(x {p_in})(x {q_in}) = 0"
        zero_prod_eq = f"x {p_in} = 0 or x {q_in} = 0"
        roots_eq = f"x = {r1} or x = {r2}"
        return {
            "p": p,
            "q": q,
            "b": b,
            "c": c,
            "neg_c": neg_c,
            "r1": r1,
            "r2": r2,
            "b_in": b_in,
            "b_disp": b_disp,
            "c_disp": c_disp,
            "p_in": p_in,
            "q_in": q_in,
            "std_eq": std_eq,
            "fact_eq": fact_eq,
            "zero_prod_eq": zero_prod_eq,
            "roots_eq": roots_eq,
        }

    raise ValueError(f"Unsupported task_id '{task_id}' in {NODE_ID}")


def _clean_render(
    task: dict[str, Any],
    params: dict[str, Any],
) -> tuple[str, list[str], list[str], list[str], list[str], str, str, list[str] | None]:
    prompt_sa, target_list, steps_sa, ledger = render_spec_templates(task, params)
    task_id = task["task_id"]

    if task_id == "quad_prefactored_roots":
        we_steps = [
            rf"${params['a']}x {params['b_in']} = 0 \quad \text{{or}} \quad x {params['c_in']} = 0$",
            rf"$\therefore {params['a']}x = {params['neg_b']} \quad \text{{or}} \quad x = {params['r2']}$",
        ]
        we_labels = [
            "Set both factors equal to zero",
            "Isolate the linear term and solve",
        ]
        return (
            prompt_sa,
            target_list,
            steps_sa,
            we_steps,
            we_labels,
            r"$\text{Both roots}:\ \square$",
            params["roots_eq"],
            ledger,
        )

    if task_id == "quad_hcf_rearrange":
        we_steps = [
            f"${params['std_eq']}$",
            f"${params['fact_eq']}$",
            rf"$x = 0 \quad \text{{or}} \quad x {params['k_in']} = 0$",
        ]
        we_labels = [
            "Rearrange to set RHS to zero",
            "Factorise out monomial HCF x",
            "Set both factors equal to zero",
        ]
        return (
            prompt_sa,
            target_list,
            steps_sa,
            we_steps,
            we_labels,
            r"$\text{Both roots}:\ \square$",
            params["roots_eq"],
            ledger,
        )

    if task_id == "quad_dots_rearrange":
        if params["a"] > 1:
            steps_sa.insert(
                -2,
                to_display_latex(
                    rf"$\therefore {params['a_str']}x = {params['neg_b']} \quad \text{{or}} \quad {params['a_str']}x = {params['b']}$"
                ),
            )
        we_steps = [
            f"${params['std_eq']}$",
            f"${params['fact_eq']}$",
            rf"${params['a_str']}x + {params['b']} = 0 \quad \text{{or}} \quad {params['a_str']}x - {params['b']} = 0$",
        ]
        we_labels = [
            "Subtract constant to set to zero",
            "Factorise using Difference of Two Squares",
            "Set both factors equal to zero",
        ]
        if params["a"] > 1:
            we_steps.append(
                rf"$\therefore {params['a_str']}x = {params['neg_b']} \quad \text{{or}} \quad {params['a_str']}x = {params['b']}$"
            )
            we_labels.append("Isolate both linear terms")
        return (
            prompt_sa,
            target_list,
            steps_sa,
            we_steps,
            we_labels,
            r"$\text{Both roots}:\ \square$",
            params["roots_eq"],
            ledger,
        )

    if task_id == "quad_trinomial_rearrange":
        we_steps = [
            f"${params['std_eq']}$",
            f"${params['fact_eq']}$",
            rf"$x {params['p_in']} = 0 \quad \text{{or}} \quad x {params['q_in']} = 0$",
        ]
        we_labels = [
            "Rearrange into standard zero-form",
            "Factorise the quadratic trinomial",
            "Set both factors equal to zero",
        ]
        return (
            prompt_sa,
            target_list,
            steps_sa,
            we_steps,
            we_labels,
            r"$\text{Both roots}:\ \square$",
            params["roots_eq"],
            ledger,
        )

    if task_id == "quad_expand_non_zero_rhs":
        we_steps = [
            f"$x^2 {params['b_disp']} = {params['neg_c']}$",
            f"${params['std_eq']}$",
            f"${params['fact_eq']}$",
            rf"$x {params['p_in']} = 0 \quad \text{{or}} \quad x {params['q_in']} = 0$",
        ]
        we_labels = [
            "Expand the bracket on LHS",
            "Move constant to set RHS to zero",
            "Factorise the quadratic trinomial",
            "Set both factors equal to zero",
        ]
        return (
            prompt_sa,
            target_list,
            steps_sa,
            we_steps,
            we_labels,
            r"$\text{Both roots}:\ \square$",
            params["roots_eq"],
            ledger,
        )

    raise ValueError(f"Unhandled task_id '{task_id}' in {NODE_ID}")


@register_node_generator(NODE_ID)
class QuadraticEquationsFactorisationGenerator(QuestionGenerator):
    """Atomic micro-generator for gr9_equ_004 matching blueprints/gr9_equ_004/spec.json."""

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

        if task_id == "quad_prefactored_roots":
            _, _, neg_r1_ascii, neg_r1_latex = fmt_reduced_frac(params["b"], params["a"])
            c = params["c"]
            correct_lbl = f"x = {params['r1_latex']}\\text{{ or }}x = {params['r2']}"
            mc_options, correct_opt = build_mc_options(
                correct_lbl,
                [
                    f"x = {neg_r1_latex}\\text{{ or }}x = {c}",
                    f"x = {params['r1_latex']}\\text{{ or }}x = {c}",
                    f"x = {neg_r1_latex}\\text{{ or }}x = {params['r2']}",
                    f"x = {params['r1_latex']}\\text{{ or }}x = {params['r2'] + 2}",
                ],
                rng,
                wrap_math=True,
            )
            misconceptions[f"x = {neg_r1_ascii} or x = {c}"] = (
                "Check the signs of your roots! Solve each factor set equal to $0$ (for example, $x + c = 0$ gives $x = -c$)."
            )
            misconceptions[f"x = {params['r1_str']} or x = {c}"] = (
                "Watch the sign on the second bracket: solving $x + c = 0$ flips the sign to $x = -c$."
            )
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"Step 1: Set both factors equal to zero on one line: ${params['a']}x {params['b_in']} = 0 \\quad \\text{{or}} \\quad x {params['c_in']} = 0$.",
                    expected_sub_answer_exprs=[params["zero_prod_eq"]],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex="Step 2: Solve both linear equations and write both roots separated by 'or' (in any order).",
                    expected_sub_answer_exprs=[params["roots_eq"]],
                ),
            ]

        elif task_id == "quad_hcf_rearrange":
            k = params["k"]
            correct_lbl = f"x = 0\\text{{ or }}x = {k}"
            mc_options, correct_opt = build_mc_options(
                correct_lbl,
                [
                    f"x = {k}\\text{{ only}}",
                    f"x = 0\\text{{ or }}x = {-k}",
                    f"x = {-k}\\text{{ or }}x = {k}",
                    f"x = 0\\text{{ or }}x = {k + 2}",
                ],
                rng,
                wrap_math=True,
            )
            misconceptions[f"x = {k}"] = (
                "Never divide both sides by $x$ (that loses $x = 0$)! Keep both roots: $x = 0 \\quad \\text{or} \\quad x = k$."
            )
            misconceptions[f"x = 0 or x = {-k}"] = (
                "Check the sign when solving the linear bracket equal to zero."
            )
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"Step 1: Subtract ${k}x$ from both sides so the $\\text{{RHS}}$ equals $0$, then factorise using $\\text{{HCF}} = x$.",
                    expected_sub_answer_exprs=[params["fact_eq"]],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=f"Step 2: Write $x = 0 \\quad \\text{{or}} \\quad x {params['k_in']} = 0$, then solve for both roots.",
                    expected_sub_answer_exprs=[params["roots_eq"]],
                ),
            ]

        elif task_id == "quad_dots_rearrange":
            r_neg, r_pos = params["r_neg"], params["r_pos"]
            correct_lbl = f"x = {params['r_neg_latex']}\\text{{ or }}x = {params['r_pos_latex']}"
            mc_options, correct_opt = build_mc_options(
                correct_lbl,
                [
                    f"x = {params['r_pos_latex']}\\text{{ only}}",
                    f"x = -{params['b2']}\\text{{ or }}x = {params['b2']}",
                    f"x = 0\\text{{ or }}x = {params['r_pos_latex']}",
                    f"x = -{params['b']}\\text{{ or }}x = {params['b']}"
                    if params["a"] > 1
                    else f"x = -{params['b'] + 1}\\text{{ or }}x = {params['b'] + 1}",
                ],
                rng,
                wrap_math=True,
            )
            misconceptions[f"x = {r_pos}"] = (
                "Difference of Two Squares yields TWO opposite roots: always include both the negative root and the positive root."
            )
            misconceptions[f"x = 0 or x = {r_pos}"] = (
                "Factorise using Difference of Two Squares $(ax + b)(ax - b) = 0$ to obtain two opposite roots."
            )
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"Step 1: Rearrange to ${params['std_eq']}$ and factorise using Difference of Two Squares.",
                    expected_sub_answer_exprs=[params["fact_eq"]],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex="Step 2: Set both brackets equal to zero separated by 'or', then solve for both roots.",
                    expected_sub_answer_exprs=[params["roots_eq"]],
                ),
            ]

        elif task_id in ("quad_trinomial_rearrange", "quad_expand_non_zero_rhs"):
            p, q = params["p"], params["q"]
            r1, r2 = params["r1"], params["r2"]
            correct_lbl = f"x = {r1}\\text{{ or }}x = {r2}"
            mc_options, correct_opt = build_mc_options(
                correct_lbl,
                [
                    f"x = {p}\\text{{ or }}x = {q}",
                    f"x = {params['neg_c']}\\text{{ or }}x = {params['neg_c'] - params['b']}",
                    f"x = {r1 - 1}\\text{{ or }}x = {r2 + 1}",
                    f"x = {r1}\\text{{ or }}x = {-r2}",
                ],
                rng,
                wrap_math=True,
            )
            misconceptions[f"x = {p} or x = {q}"] = (
                "Check the signs of your roots! Setting $(x + a) = 0$ gives $x = -a$, not $+a$."
            )
            misconceptions[f"x = {params['neg_c']} or x = {params['neg_c'] - params['b']}"] = (
                "Only apply the Zero-Product Property after expanding and setting the $\\text{RHS}$ to $0$!"
            )
            step1_hint = (
                f"Step 1: Expand $x(x {params['b_in']})$ and move ${params['neg_c']}$ to the $\\text{{LHS}}$ so the $\\text{{RHS}}$ is $0$."
                if task_id == "quad_expand_non_zero_rhs"
                else f"Step 1: Move ${params['neg_c']}$ to the $\\text{{LHS}}$ so the standard form equals $0$."
            )
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=step1_hint,
                    expected_sub_answer_exprs=[params["std_eq"]],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex="Step 2: Factorise the trinomial into two brackets equal to zero, set each factor to zero with 'or', and solve for both roots.",
                    expected_sub_answer_exprs=[params["fact_eq"]],
                ),
            ]
        else:
            raise ValueError(f"Unhandled task_id '{task_id}'")

        canonical_joined = "; ".join(target_list)
        misconceptions.pop(canonical_joined, None)
        for c_str in target_list:
            misconceptions.pop(c_str, None)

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
