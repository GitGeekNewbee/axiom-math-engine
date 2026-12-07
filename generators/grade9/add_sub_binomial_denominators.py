"""Standalone micro-generator for gr9_alg_013: Adding and Subtracting Algebraic Fractions: Simple Binomial Denominators."""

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

NODE_ID = "gr9_alg_013"

_RULE_SUMMARY = (
    "**Adding and Subtracting Fractions With Simple Binomial Denominators:**\n"
    "1. **Factorise or Sign-Change Denominators First:** Extract any numerical HCF (such as $kx - ka = k(x - a)$) and rewrite reversed denominators $(a - x) = -(x - a)$ before choosing the LCD.\n"
    "2. **Protect Subtracted Numerators With Brackets:** Distribute any negative coefficient across BOTH terms inside the second numerator bracket.\n"
    "3. **Expand Top, Keep Bottom Factored:** Expand and collect like terms in the numerator, and leave the LCD factored underneath."
)

_TIER_SLOTS: dict[int, list[tuple[str, str | None]]] = {
    1: [
        ("add_distinct_binomial_denom", "pos_nc"),
        ("sub_distinct_binomial_denom", "q_one_or_two"),
        ("add_distinct_binomial_denom", "neg_nc"),
        ("sub_distinct_binomial_denom", "q_three_or_four"),
    ],
    2: [
        ("add_sub_sign_change_denom", "plus"),
        ("add_sub_sign_change_denom", "minus"),
    ],
    3: [
        ("sub_hcf_shared_binomial_denom", "k2"),
        ("sub_hcf_shared_binomial_denom", "k34"),
    ],
    4: [
        ("sub_hcf_shared_binomial_denom", "k2"),
        ("add_sub_sign_change_denom", "plus"),
        ("sub_distinct_binomial_denom", "q_three_or_four"),
        ("sub_hcf_shared_binomial_denom", "k34"),
        ("add_sub_sign_change_denom", "minus"),
        ("add_distinct_binomial_denom", "neg_nc"),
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
    if task_id == "add_distinct_binomial_denom":
        valid = []
        for p in (2, 3, 4, 5):
            for q in (1, 2, 3, 4):
                for a in (1, 2, 3, 4, 5):
                    for b in (1, 2, 3, 4, 5):
                        if a == b:
                            continue
                        nx = p + q
                        nc = q * a - p * b
                        if nc == 0:
                            continue
                        if math.gcd(nx, abs(nc)) != 1:
                            continue
                        if nx * (-a) + nc == 0 or nx * b + nc == 0:
                            continue
                        if p == 3 and q == 2 and a == 2 and b == 1:
                            continue
                        if sub_variant == "pos_nc" and nc <= 0:
                            continue
                        if sub_variant == "neg_nc" and nc >= 0:
                            continue
                        valid.append((p, q, a, b))
        p, q, a, b = pick_from_pool(
            valid, NODE_ID, seed, rng, salt=11 if sub_variant == "pos_nc" else 13, occ=occ
        )
        nx = p + q
        nc = q * a - p * b
        neg_a = -a
        nc_str = fmt_signed_const(nc)
        step1 = f"({p}(x - {b}) + {q}(x + {a}))/((x + {a})(x - {b}))"
        step1_latex = rf"\dfrac{{{p}(x - {b}) + {q}(x + {a})}}{{(x + {a})(x - {b})}}"
        final_expr = f"({nx}x {nc_str})/((x + {a})(x - {b}))"
        final_latex = rf"\dfrac{{{nx}x {nc_str}}}{{(x + {a})(x - {b})}}"
        return {
            "p": p,
            "q": q,
            "a": a,
            "b": b,
            "nx": nx,
            "nc": nc,
            "neg_a": neg_a,
            "nc_str": nc_str,
            "step1": step1,
            "step1_latex": step1_latex,
            "final_expr": final_expr,
            "final_latex": final_latex,
        }

    if task_id == "sub_distinct_binomial_denom":
        valid = []
        for p in (3, 4, 5, 6, 7):
            for q in (1, 2, 3, 4):
                if p <= q:
                    continue
                for a in (1, 2, 3, 4, 5):
                    for b in (1, 2, 3, 4, 5):
                        if a == b:
                            continue
                        nx = p - q
                        nc = p * b + q * a
                        if math.gcd(nx, nc) != 1:
                            continue
                        if nx * a + nc == 0 or nx * (-b) + nc == 0:
                            continue
                        if p == 5 and q == 2 and a == 2 and b == 3:
                            continue
                        if p == 4 and q == 3 and a == 3 and b == 2:
                            continue
                        if sub_variant == "q_one_or_two" and q not in (1, 2):
                            continue
                        if sub_variant == "q_three_or_four" and q not in (3, 4):
                            continue
                        valid.append((p, q, a, b))
        p, q, a, b = pick_from_pool(
            valid,
            NODE_ID,
            seed,
            rng,
            salt=17 if sub_variant == "q_one_or_two" else 19,
            occ=occ,
        )
        pb = p * b
        qa = q * a
        nx = p - q
        nc = p * b + q * a
        neg_b = -b
        q_str = "" if q == 1 else f"{q}"
        qx_str = "x" if q == 1 else f"{q}x"
        nx_str = "x" if nx == 1 else f"{nx}x"
        step1 = f"({p}(x + {b}) - {q_str}(x - {a}))/((x - {a})(x + {b}))"
        step1_latex = rf"\dfrac{{{p}(x + {b}) - {q_str}(x - {a})}}{{(x - {a})(x + {b})}}"
        step2 = f"({p}x + {pb} - {qx_str} + {qa})/((x - {a})(x + {b}))"
        step2_latex = rf"\dfrac{{{p}x + {pb} - {qx_str} + {qa}}}{{(x - {a})(x + {b})}}"
        final_expr = f"({nx_str} + {nc})/((x - {a})(x + {b}))"
        final_latex = rf"\dfrac{{{nx_str} + {nc}}}{{(x - {a})(x + {b})}}"
        return {
            "p": p,
            "q": q,
            "a": a,
            "b": b,
            "pb": pb,
            "qa": qa,
            "nx": nx,
            "nc": nc,
            "neg_b": neg_b,
            "q_str": q_str,
            "qx_str": qx_str,
            "nx_str": nx_str,
            "step1": step1,
            "step1_latex": step1_latex,
            "step2": step2,
            "step2_latex": step2_latex,
            "final_expr": final_expr,
            "final_latex": final_latex,
        }

    if task_id == "add_sub_sign_change_denom":
        valid = [
            (p, q, a, op)
            for p in (4, 5, 6, 7, 8, 9)
            for q in (1, 2, 3, 4, 5)
            for a in (2, 3, 4, 5, 6, 7)
            for op in ("+", "-")
            if p > q
            and (p - q if op == "+" else p + q) != 0
            and (p != 5 or q != 2 or a != 4 or op != "+")
            and (p != 7 or q != 3 or a != 5 or op != "-")
            and (
                (sub_variant == "plus" and op == "+")
                or (sub_variant == "minus" and op == "-")
                or sub_variant is None
            )
        ]
        p, q, a, op = pick_from_pool(
            valid, NODE_ID, seed, rng, salt=23 if sub_variant == "plus" else 29, occ=occ
        )
        flipped_op = "-" if op == "+" else "+"
        res_num = p - q if op == "+" else p + q
        step1 = f"{p}/(x - {a}) {flipped_op} {q}/(x - {a})"
        step1_latex = rf"\dfrac{{{p}}}{{x - {a}}} {flipped_op} \dfrac{{{q}}}{{x - {a}}}"
        final_expr = f"{res_num}/(x - {a})"
        final_latex = rf"\dfrac{{{res_num}}}{{x - {a}}}"
        return {
            "p": p,
            "q": q,
            "a": a,
            "op": op,
            "flipped_op": flipped_op,
            "res_num": res_num,
            "step1": step1,
            "step1_latex": step1_latex,
            "final_expr": final_expr,
            "final_latex": final_latex,
        }

    if task_id == "sub_hcf_shared_binomial_denom":
        valid = [
            (k, a, p, c)
            for k in (2, 3, 4)
            for a in (2, 3, 4, 5)
            for p in (3, 4, 5, 7)
            for c in (1, 2, 3)
            if p > k
            and p % k != 0
            and math.gcd(p - k, k) == 1
            and (p - k) * a - k * c != 0
            and (k != 2 or a != 3 or p != 3 or c != 1)
            and (
                (sub_variant == "k2" and k == 2)
                or (sub_variant == "k34" and k in (3, 4))
                or sub_variant is None
            )
        ]
        k, a, p, c = pick_from_pool(
            valid, NODE_ID, seed, rng, salt=31 if sub_variant == "k2" else 37, occ=occ
        )
        ka = k * a
        kc = k * c
        nx = p - k
        nx_str = "x" if nx == 1 else f"{nx}x"
        step0 = f"{p}x/({k}(x - {a})) - (x + {c})/(x - {a})"
        step0_latex = rf"\dfrac{{{p}x}}{{{k}(x - {a})}} - \dfrac{{x + {c}}}{{x - {a}}}"
        step1 = f"({p}x - {k}(x + {c}))/({k}(x - {a}))"
        step1_latex = rf"\dfrac{{{p}x - {k}(x + {c})}}{{{k}(x - {a})}}"
        step2 = f"({p}x - {k}x - {kc})/({k}(x - {a}))"
        step2_latex = rf"\dfrac{{{p}x - {k}x - {kc}}}{{{k}(x - {a})}}"
        final_expr = f"({nx_str} - {kc})/({k}(x - {a}))"
        final_latex = rf"\dfrac{{{nx_str} - {kc}}}{{{k}(x - {a})}}"
        return {
            "k": k,
            "a": a,
            "p": p,
            "c": c,
            "ka": ka,
            "kc": kc,
            "nx": nx,
            "nx_str": nx_str,
            "step0": step0,
            "step0_latex": step0_latex,
            "step1": step1,
            "step1_latex": step1_latex,
            "step2": step2,
            "step2_latex": step2_latex,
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

    if task_id == "add_distinct_binomial_denom":
        p, q, a, b, step1_latex = (
            params["p"],
            params["q"],
            params["a"],
            params["b"],
            params["step1_latex"],
        )
        qx_str = "x" if q == 1 else f"{q}x"
        expanded_latex = rf"\dfrac{{{p}x - {p * b} + {qx_str} + {q * a}}}{{(x + {a})(x - {b})}}"
        we_steps = [
            f"$\\dfrac{{{p}}}{{x + {a}}} + \\dfrac{{{q}}}{{x - {b}}} = {step1_latex}$",
            f"${step1_latex} = {expanded_latex}$",
        ]
        we_labels = ["Write over factored LCD", "Expand numerator brackets"]
        faded_prompt = f"${expanded_latex} = \\square$"
        return prompt_sa, target_list, steps_sa, we_steps, we_labels, faded_prompt, ledger

    if task_id == "sub_distinct_binomial_denom":
        p, q, a, b, step1_latex, step2_latex = (
            params["p"],
            params["q"],
            params["a"],
            params["b"],
            params["step1_latex"],
            params["step2_latex"],
        )
        we_steps = [
            f"$\\dfrac{{{p}}}{{x - {a}}} - \\dfrac{{{q}}}{{x + {b}}} = {step1_latex}$",
            f"${step1_latex} = {step2_latex}$",
        ]
        we_labels = ["Write over LCD with brackets", "Distribute negative coefficient"]
        faded_prompt = f"${step2_latex} = \\square$"
        return prompt_sa, target_list, steps_sa, we_steps, we_labels, faded_prompt, ledger

    if task_id == "add_sub_sign_change_denom":
        p, q, a, op, step1_latex = (
            params["p"],
            params["q"],
            params["a"],
            params["op"],
            params["step1_latex"],
        )
        we_steps = [
            f"Apply ${a} - x = -(x - {a})$ so the middle operation flips to ${params['flipped_op']}$:",
            f"$\\dfrac{{{p}}}{{x - {a}}} {op} \\dfrac{{{q}}}{{{a} - x}} = {step1_latex}$",
        ]
        we_labels = ["Apply sign-change to denominator", "Flip the middle operation sign"]
        faded_prompt = f"${step1_latex} = \\square$"
        return prompt_sa, target_list, steps_sa, we_steps, we_labels, faded_prompt, ledger

    if task_id == "sub_hcf_shared_binomial_denom":
        k, a, p, c, ka, step1_latex, step2_latex = (
            params["k"],
            params["a"],
            params["p"],
            params["c"],
            params["ka"],
            params["step1_latex"],
            params["step2_latex"],
        )
        factored_den = rf"\dfrac{{{p}x}}{{{k}(x - {a})}} - \dfrac{{x + {c}}}{{x - {a}}}"
        we_steps = [
            f"$\\dfrac{{{p}x}}{{{k}x - {ka}}} - \\dfrac{{x + {c}}}{{x - {a}}} = {factored_den}$",
            f"${factored_den} = {step1_latex}$",
            f"${step1_latex} = {step2_latex}$",
        ]
        we_labels = [
            "Factor HCF from first denominator",
            "Write over smallest LCD with brackets",
            "Distribute negative factor",
        ]
        faded_prompt = f"${step2_latex} = \\square$"
        return prompt_sa, target_list, steps_sa, we_steps, we_labels, faded_prompt, ledger

    raise ValueError(f"Unhandled task_id '{task_id}' in {NODE_ID}")


@register_node_generator(NODE_ID)
class AddSubBinomialDenominatorsGenerator(QuestionGenerator):
    """Atomic micro-generator for gr9_alg_013 matching blueprints/gr9_alg_013/spec.json."""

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
            twin_target,
            _,
            twin_we_steps,
            twin_we_labels,
            twin_faded,
            _,
        ) = _clean_render(twin_task, twin_params)

        misconceptions: dict[str, str] = {}

        if task_id == "add_distinct_binomial_denom":
            p, q, a, b, nx, nc = (
                params["p"],
                params["q"],
                params["a"],
                params["b"],
                params["nx"],
                params["nc"],
            )
            step1, final_expr, final_latex = (
                params["step1"],
                params["final_expr"],
                params["final_latex"],
            )
            ab_diff = a - b
            ab_str = fmt_signed_const(ab_diff)
            w_straight = rf"\dfrac{{{p + q}}}{{2x {ab_str}}}"
            w_unscaled = rf"\dfrac{{{p + q}}}{{(x + {a})(x - {b})}}"
            w_swap_nc = rf"\dfrac{{{nx}x {fmt_signed_const(p * a - q * b)}}}{{(x + {a})(x - {b})}}"
            w_opp_nc = rf"\dfrac{{{nx}x {fmt_signed_const(-nc)}}}{{(x + {a})(x - {b})}}"
            mc_options, correct_opt = build_mc_options(
                final_latex,
                [w_straight, w_unscaled, w_swap_nc, w_opp_nc],
                rng,
                wrap_math=True,
            )
            misconceptions[f"({p + q})/(2*x + ({ab_diff}))"] = (
                "Never add numerators and denominators straight across! Build $\\text{LCD} = (x + a)(x - b)$ first."
            )
            misconceptions[f"({p + q})/((x + {a})*(x - {b}))"] = (
                f"Scale each numerator by its missing binomial factor: ${p}(x - {b}) + {q}(x + {a})$."
            )
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"Step 1: Write both scaled numerators over $\\text{{LCD}} = (x + {a})(x - {b})$.",
                    expected_sub_answer_exprs=[step1],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex="Step 2: Expand the numerator, collect like terms, and keep the denominator factored.",
                    expected_sub_answer_exprs=[final_expr],
                ),
            ]

        elif task_id == "sub_distinct_binomial_denom":
            p, q, a, b, pb, qa, nx = (
                params["p"],
                params["q"],
                params["a"],
                params["b"],
                params["pb"],
                params["qa"],
                params["nx"],
            )
            step1, step2, final_expr, final_latex = (
                params["step1"],
                params["step2"],
                params["final_expr"],
                params["final_latex"],
            )
            bad_nc = pb - qa
            bad_nc_str = fmt_signed_const(bad_nc) if bad_nc != 0 else ""
            w_neg_dist = rf"\dfrac{{{params['nx_str']} {bad_nc_str}}}{{(x - {a})(x + {b})}}"
            w_straight = rf"\dfrac{{{p - q}}}{{-{a + b}}}"
            w_add_x = rf"\dfrac{{{p + q}x + {params['nc']}}}{{(x - {a})(x + {b})}}"
            w_unscaled = rf"\dfrac{{{p - q}}}{{(x - {a})(x + {b})}}"
            mc_options, correct_opt = build_mc_options(
                final_latex,
                [w_neg_dist, w_straight, w_add_x, w_unscaled],
                rng,
                wrap_math=True,
            )
            misconceptions[f"(({nx})*x + ({bad_nc}))/((x - {a})*(x + {b}))"] = (
                f"Distribute $-{q}$ across BOTH terms in $(x - {a})$ so $(- {q}) \\times (-{a}) = +{qa}$!"
            )
            misconceptions[f"({p - q})/(-{a + b})"] = (
                f"Never subtract denominators straight across! Use $\\text{{LCD}} = (x - {a})(x + {b})$."
            )
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"Step 1: Write over $\\text{{LCD}} = (x - {a})(x + {b})$ with protective brackets around $(x - {a})$.",
                    expected_sub_answer_exprs=[step1],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=f"Step 2: Expand both brackets carefully, multiplying $-{q}$ by $-{a}$ to get $+{qa}$.",
                    expected_sub_answer_exprs=[step2],
                ),
                SocraticStepServerOnly(
                    step_index=2,
                    hint_sa_latex="Step 3: Collect like terms in the numerator and keep the denominator factored.",
                    expected_sub_answer_exprs=[final_expr],
                ),
            ]

        elif task_id == "add_sub_sign_change_denom":
            p, q, a, op, res_num = (
                params["p"],
                params["q"],
                params["a"],
                params["op"],
                params["res_num"],
            )
            step1, final_expr, final_latex = (
                params["step1"],
                params["final_expr"],
                params["final_latex"],
            )
            wrong_num = p + q if op == "+" else p - q
            w_no_flip = rf"\dfrac{{{wrong_num}}}{{x - {a}}}"
            w_neg_res = rf"\dfrac{{-{res_num}}}{{x - {a}}}"
            w_wrong_den = rf"\dfrac{{{res_num}}}{{x + {a}}}"
            mc_options, correct_opt = build_mc_options(
                final_latex,
                [w_no_flip, w_neg_res, w_wrong_den, rf"\dfrac{{{wrong_num}}}{{{a} - x}}"],
                rng,
                wrap_math=True,
            )
            misconceptions[f"({wrong_num})/(x - {a})"] = (
                f"Apply $({a} - x) = -(x - {a})$ so the middle sign flips from ${op}$ to ${params['flipped_op']}$!"
            )
            misconceptions[f"(-{res_num})/(x - {a})"] = (
                f"After rewriting the denominator as $(x - {a})$, evaluate ${p} {params['flipped_op']} {q} = {res_num}$."
            )
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"Step 1: Rewrite ${a} - x = -(x - {a})$ so the middle operation flips to ${params['flipped_op']}$.",
                    expected_sub_answer_exprs=[step1],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=f"Step 2: Combine the numerators over the common denominator $(x - {a})$.",
                    expected_sub_answer_exprs=[final_expr],
                ),
            ]

        elif task_id == "sub_hcf_shared_binomial_denom":
            k, a, p, c, kc, nx = (
                params["k"],
                params["a"],
                params["p"],
                params["c"],
                params["kc"],
                params["nx"],
            )
            step1, step2, final_expr, final_latex = (
                params["step1"],
                params["step2"],
                params["final_expr"],
                params["final_latex"],
            )
            w_plus_kc = rf"\dfrac{{{params['nx_str']} + {kc}}}{{{k}(x - {a})}}"
            w_no_scale_c = rf"\dfrac{{{params['nx_str']} - {c}}}{{{k}(x - {a})}}"
            w_plus_c = rf"\dfrac{{{params['nx_str']} + {c}}}{{{k}(x - {a})}}"
            w_drop_k = rf"\dfrac{{{params['nx_str']} - {kc}}}{{x - {a}}}"
            mc_options, correct_opt = build_mc_options(
                final_latex,
                [w_plus_kc, w_no_scale_c, w_plus_c, w_drop_k],
                rng,
                wrap_math=True,
            )
            misconceptions[f"(({nx})*x + {kc})/({k}*(x - {a}))"] = (
                f"Distribute $-{k}$ to BOTH $x$ and $+{c}$ inside $(x + {c})$ to get $-{k}x - {kc}$!"
            )
            misconceptions[f"(({nx})*x - {c})/({k}*(x - {a}))"] = (
                f"Multiply BOTH terms of $(x + {c})$ by $-{k}$, not only the $x$ term."
            )
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"Step 1: Factor out $\\text{{HCF}} = {k}$ from ${k}x - {params['ka']}$ and write over $\\text{{LCD}} = {k}(x - {a})$.",
                    expected_sub_answer_exprs=[step1],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=f"Step 2: Distribute $-{k}$ across $(x + {c})$ in the numerator.",
                    expected_sub_answer_exprs=[step2],
                ),
                SocraticStepServerOnly(
                    step_index=2,
                    hint_sa_latex="Step 3: Collect like terms in the numerator and keep the denominator factored.",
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
