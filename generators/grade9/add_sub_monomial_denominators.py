"""Standalone micro-generator for gr9_alg_012: Adding and Subtracting Algebraic Fractions: Monomial Denominators."""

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
    monomial_lcd,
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

NODE_ID = "gr9_alg_012"

_RULE_SUMMARY = (
    "**Adding and Subtracting Fractions With Monomial Denominators:**\n"
    "1. **Build the Lowest Common Denominator (LCD):** Take the LCM of the numerical coefficients and the highest power of every variable, and keep the LCD underneath.\n"
    "2. **Mandatory Brackets After Minus:** Wrap every subtracted multi-term numerator in brackets so the negative distributes to every term inside.\n"
    "3. **Final HCF Check:** After collecting like terms in the numerator, extract any numerical HCF shared with the monomial denominator and cancel it."
)

_TIER_SLOTS: dict[int, list[tuple[str, str | None]]] = {
    1: [
        ("add_num_denom_binomial", "pos_nc"),
        ("sub_monomial_alg_denom", "m2"),
        ("add_num_denom_binomial", "neg_nc"),
        ("sub_monomial_alg_denom", "m3"),
    ],
    2: [
        ("sub_num_denom_bracket_trap", "pos_nc"),
        ("sub_num_denom_bracket_trap", "neg_nc"),
    ],
    3: [
        ("sub_monomial_denom_hcf_reduce", "m2"),
        ("sub_monomial_denom_hcf_reduce", "m3"),
    ],
    4: [
        ("sub_monomial_denom_hcf_reduce", "m2"),
        ("sub_num_denom_bracket_trap", "pos_nc"),
        ("sub_monomial_alg_denom", "m3"),
        ("sub_monomial_denom_hcf_reduce", "m3"),
        ("sub_num_denom_bracket_trap", "neg_nc"),
        ("add_num_denom_binomial", "pos_nc"),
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
    if task_id == "add_num_denom_binomial":
        valid = []
        for d1 in (2, 3, 4, 5):
            for d2 in (3, 4, 5, 6):
                if d1 == d2:
                    continue
                lcd, _ = monomial_lcd((d1, 0), (d2, 0))
                m1 = lcd // d1
                m2 = lcd // d2
                for a in (1, 2, 3):
                    for b in (1, 2, 3, 4, 5):
                        for c in (1, 2, 3):
                            for e in (-5, -4, -3, -2, -1, 1, 2, 3, 4):
                                nx = m1 * a + m2 * c
                                nc = m1 * b + m2 * e
                                if nc == 0:
                                    continue
                                if math.gcd(math.gcd(abs(nx), abs(nc)), lcd) != 1:
                                    continue
                                if (d1 == 4 and d2 == 6 and a == 1 and b == 3 and c == 2 and e == -1):
                                    continue
                                if (d1 == 3 and d2 == 5 and a == 2 and b == 1 and c == 1 and e == -2):
                                    continue
                                if sub_variant == "pos_nc" and nc <= 0:
                                    continue
                                if sub_variant == "neg_nc" and nc >= 0:
                                    continue
                                valid.append((d1, d2, a, b, c, e))
        d1, d2, a, b, c, e = pick_from_pool(
            valid, NODE_ID, seed, rng, salt=11 if sub_variant == "pos_nc" else 13, occ=occ
        )
        lcd, _ = monomial_lcd((d1, 0), (d2, 0))
        m1 = lcd // d1
        m2 = lcd // d2
        nx = m1 * a + m2 * c
        nc = m1 * b + m2 * e
        a_str = "x" if a == 1 else f"{a}x"
        c_str = "x" if c == 1 else f"{c}x"
        e_str = fmt_signed_const(e)
        nc_str = fmt_signed_const(nc)
        step1 = f"({m1}({a_str} + {b}) + {m2}({c_str} {e_str}))/{lcd}"
        step1_latex = rf"\dfrac{{{m1}({a_str} + {b}) + {m2}({c_str} {e_str})}}{{{lcd}}}"
        final_expr = f"({nx}x {nc_str})/{lcd}"
        final_latex = rf"\dfrac{{{nx}x {nc_str}}}{{{lcd}}}"
        return {
            "d1": d1,
            "d2": d2,
            "a": a,
            "b": b,
            "c": c,
            "e": e,
            "lcd": lcd,
            "m1": m1,
            "m2": m2,
            "nx": nx,
            "nc": nc,
            "a_str": a_str,
            "c_str": c_str,
            "e_str": e_str,
            "nc_str": nc_str,
            "step1": step1,
            "step1_latex": step1_latex,
            "final_expr": final_expr,
            "final_latex": final_latex,
        }

    if task_id == "sub_monomial_alg_denom":
        valid = [
            (p, q, d1, m)
            for p in (2, 3, 4, 5, 7)
            for q in (1, 3, 5, 7, 9)
            for d1 in (2, 3, 4, 5)
            for m in (2, 3)
            if math.gcd(p * m, q) == 1
            and (p != 3 or q != 5 or d1 != 2 or m != 2)
            and (
                (sub_variant == "m2" and m == 2)
                or (sub_variant == "m3" and m == 3)
                or sub_variant is None
            )
        ]
        p, q, d1, m = pick_from_pool(
            valid, NODE_ID, seed, rng, salt=17 if sub_variant == "m2" else 19, occ=occ
        )
        d2, _ = monomial_lcd((d1, 1), (m * d1, 2))
        pm = p * m
        step1_latex = rf"\dfrac{{{p}({m}x) - {q}}}{{{d2}x^2}}"
        expected = f"({pm}x - {q})/({d2}x^2)"
        final_latex = rf"\dfrac{{{pm}x - {q}}}{{{d2}x^2}}"
        return {
            "p": p,
            "q": q,
            "d1": d1,
            "m": m,
            "d2": d2,
            "pm": pm,
            "step1_latex": step1_latex,
            "expected": expected,
            "final_latex": final_latex,
        }

    if task_id == "sub_num_denom_bracket_trap":
        valid = []
        for d1 in (2, 3, 4, 5):
            for m in (2, 3):
                d2 = m * d1
                for a in (2, 3, 4):
                    for b in (1, 2, 3, 4):
                        for c in (1, 2, 3):
                            for e in (2, 3, 4, 5, 6):
                                nx = m * a - c
                                nc = e - m * b
                                if nx <= 0 or nc == 0:
                                    continue
                                if math.gcd(math.gcd(abs(nx), abs(nc)), d2) != 1:
                                    continue
                                if d1 == 3 and m == 2 and a == 2 and b == 1 and c == 1 and e == 4:
                                    continue
                                if d1 == 4 and m == 2 and a == 3 and b == 2 and c == 1 and e == 5:
                                    continue
                                if sub_variant == "pos_nc" and nc <= 0:
                                    continue
                                if sub_variant == "neg_nc" and nc >= 0:
                                    continue
                                valid.append((d1, m, a, b, c, e))
        d1, m, a, b, c, e = pick_from_pool(
            valid, NODE_ID, seed, rng, salt=23 if sub_variant == "pos_nc" else 29, occ=occ
        )
        d2, _ = monomial_lcd((d1, 0), (m * d1, 0))
        ma = m * a
        mb = m * b
        nx = m * a - c
        nc = e - m * b
        c_str = "x" if c == 1 else f"{c}x"
        nx_str = "x" if nx == 1 else f"{nx}x"
        nc_str = fmt_signed_const(nc)
        step1 = f"({m}({a}x - {b}) - ({c_str} - {e}))/{d2}"
        step1_latex = rf"\dfrac{{{m}({a}x - {b}) - ({c_str} - {e})}}{{{d2}}}"
        step2 = f"({ma}x - {mb} - {c_str} + {e})/{d2}"
        step2_latex = rf"\dfrac{{{ma}x - {mb} - {c_str} + {e}}}{{{d2}}}"
        final_expr = f"({nx_str} {nc_str})/{d2}"
        final_latex = rf"\dfrac{{{nx_str} {nc_str}}}{{{d2}}}"
        return {
            "d1": d1,
            "m": m,
            "a": a,
            "b": b,
            "c": c,
            "e": e,
            "d2": d2,
            "ma": ma,
            "mb": mb,
            "nx": nx,
            "nc": nc,
            "c_str": c_str,
            "nx_str": nx_str,
            "nc_str": nc_str,
            "step1": step1,
            "step1_latex": step1_latex,
            "step2": step2,
            "step2_latex": step2_latex,
            "final_expr": final_expr,
            "final_latex": final_latex,
        }

    if task_id == "sub_monomial_denom_hcf_reduce":
        valid = []
        for d1 in (2, 3, 4):
            for m in (2, 3):
                d2 = m * d1
                for a in (1, 2, 3):
                    for b in (1, 2, 3, 4, 5):
                        for c in (1, 2):
                            for e in (1, 2, 3, 4, 5):
                                nx = m * a - c
                                nc = m * b + e
                                if nx <= 0:
                                    continue
                                g = math.gcd(math.gcd(nx, nc), d2)
                                if g <= 1 or (d2 // g) <= 1:
                                    continue
                                if d1 == 2 and m == 3 and a == 1 and b == 3 and c == 1 and e == 3:
                                    continue
                                if d1 == 3 and m == 2 and a == 2 and b == 4 and c == 1 and e == 1:
                                    continue
                                if sub_variant == "m2" and m != 2:
                                    continue
                                if sub_variant == "m3" and m != 3:
                                    continue
                                valid.append((d1, m, a, b, c, e))
        d1, m, a, b, c, e = pick_from_pool(
            valid, NODE_ID, seed, rng, salt=31 if sub_variant == "m2" else 37, occ=occ
        )
        d2, _ = monomial_lcd((d1, 1), (m * d1, 1))
        nx = m * a - c
        nc = m * b + e
        g = math.gcd(math.gcd(nx, nc), d2)
        rx = nx // g
        rc = nc // g
        rd = d2 // g
        a_str = "x" if a == 1 else f"{a}x"
        c_str = "x" if c == 1 else f"{c}x"
        rx_str = "x" if rx == 1 else f"{rx}x"
        rd_str = "x" if rd == 1 else f"{rd}x"
        step1 = f"({m}({a_str} + {b}) - ({c_str} - {e}))/({d2}x)"
        step1_latex = rf"\dfrac{{{m}({a_str} + {b}) - ({c_str} - {e})}}{{{d2}x}}"
        step2 = f"({nx}x + {nc})/({d2}x)"
        step2_latex = rf"\dfrac{{{nx}x + {nc}}}{{{d2}x}}"
        final_expr = f"({rx_str} + {rc})/({rd_str})"
        final_latex = rf"\dfrac{{{rx_str} + {rc}}}{{{rd_str}}}"
        return {
            "d1": d1,
            "m": m,
            "a": a,
            "b": b,
            "c": c,
            "e": e,
            "d2": d2,
            "nx": nx,
            "nc": nc,
            "g": g,
            "rx": rx,
            "rc": rc,
            "rd": rd,
            "a_str": a_str,
            "c_str": c_str,
            "rx_str": rx_str,
            "rd_str": rd_str,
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

    if task_id == "add_num_denom_binomial":
        d1, d2, a_str, b, c_str, e_str, lcd, m1, m2 = (
            params["d1"],
            params["d2"],
            params["a_str"],
            params["b"],
            params["c_str"],
            params["e_str"],
            params["lcd"],
            params["m1"],
            params["m2"],
        )
        m1a = m1 * params["a"]
        m1b = m1 * b
        m2c = m2 * params["c"]
        m2e = m2 * params["e"]
        m2e_str = fmt_signed_const(m2e)
        expanded_latex = rf"\dfrac{{{m1a}x + {m1b} + {m2c}x {m2e_str}}}{{{lcd}}}"
        we_steps = [
            f"$\\dfrac{{{a_str} + {b}}}{{{d1}}} + \\dfrac{{{c_str} {e_str}}}{{{d2}}} = {params['step1_latex']}$",
            f"${params['step1_latex']} = {expanded_latex}$",
        ]
        we_labels = ["Scale numerators over LCD", "Expand both brackets in numerator"]
        faded_prompt = f"${expanded_latex} = \\square$"
        return prompt_sa, target_list, steps_sa, we_steps, we_labels, faded_prompt, ledger

    if task_id == "sub_monomial_alg_denom":
        p, q, d1, d2, step1_latex = (
            params["p"],
            params["q"],
            params["d1"],
            params["d2"],
            params["step1_latex"],
        )
        we_steps = [
            f"Build $\\text{{LCD}} = {d2}x^2$ and scale the first numerator by ${params['m']}x$:",
            f"$\\dfrac{{{p}}}{{{d1}x}} - \\dfrac{{{q}}}{{{d2}x^2}} = {step1_latex}$",
        ]
        we_labels = ["Find algebraic LCD", "Write scaled numerators over LCD"]
        faded_prompt = f"${step1_latex} = \\square$"
        return prompt_sa, target_list, steps_sa, we_steps, we_labels, faded_prompt, ledger

    if task_id == "sub_num_denom_bracket_trap":
        a, b, d1, c_str, e, d2, step1_latex, step2_latex = (
            params["a"],
            params["b"],
            params["d1"],
            params["c_str"],
            params["e"],
            params["d2"],
            params["step1_latex"],
            params["step2_latex"],
        )
        we_steps = [
            f"$\\dfrac{{{a}x - {b}}}{{{d1}}} - \\dfrac{{{c_str} - {e}}}{{{d2}}} = {step1_latex}$",
            f"${step1_latex} = {step2_latex}$",
        ]
        we_labels = ["Write over LCD with brackets", "Distribute both coefficients"]
        faded_prompt = f"${step2_latex} = \\square$"
        return prompt_sa, target_list, steps_sa, we_steps, we_labels, faded_prompt, ledger

    if task_id == "sub_monomial_denom_hcf_reduce":
        a_str, b, d1, c_str, e, d2, g, rx_str, rc, step1_latex, step2_latex = (
            params["a_str"],
            params["b"],
            params["d1"],
            params["c_str"],
            params["e"],
            params["d2"],
            params["g"],
            params["rx_str"],
            params["rc"],
            params["step1_latex"],
            params["step2_latex"],
        )
        hcf_step_latex = rf"\dfrac{{{g}({rx_str} + {rc})}}{{{d2}x}}"
        we_steps = [
            f"$\\dfrac{{{a_str} + {b}}}{{{d1}x}} - \\dfrac{{{c_str} - {e}}}{{{d2}x}} = {step1_latex}$",
            f"${step1_latex} = {step2_latex}$",
            f"${step2_latex} = {hcf_step_latex}$",
        ]
        we_labels = [
            "Write over LCD with brackets",
            "Expand and collect like terms",
            "Factor out numerical HCF",
        ]
        faded_prompt = f"${hcf_step_latex} = \\square$"
        return prompt_sa, target_list, steps_sa, we_steps, we_labels, faded_prompt, ledger

    raise ValueError(f"Unhandled task_id '{task_id}' in {NODE_ID}")


@register_node_generator(NODE_ID)
class AddSubMonomialDenominatorsGenerator(QuestionGenerator):
    """Atomic micro-generator for gr9_alg_012 matching blueprints/gr9_alg_012/spec.json."""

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
            make_rng(NODE_ID, cognitive_level, seed, salt=871),
            seed=twin_seed,
            sub_variant=twin_slot[1],
            occ=twin_occ,
        )
        for retry in range(1, 15):
            if twin_params != params:
                break
            twin_params = _sample_task_params(
                twin_slot[0],
                make_rng(NODE_ID, cognitive_level, seed, salt=871 + retry),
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

        if task_id == "add_num_denom_binomial":
            d1, d2, a, b, c, e, lcd = (
                params["d1"],
                params["d2"],
                params["a"],
                params["b"],
                params["c"],
                params["e"],
                params["lcd"],
            )
            step1, final_expr, final_latex = (
                params["step1"],
                params["final_expr"],
                params["final_latex"],
            )
            be_sum = b + e
            be_str = fmt_signed_const(be_sum) if be_sum != 0 else ""
            w_add_den = rf"\dfrac{{{a + c}x {be_str}}}{{{d1 + d2}}}"
            w_unscaled = rf"\dfrac{{{a + c}x {be_str}}}{{{lcd}}}"
            w_drop_den = f"{params['nx']}x {params['nc_str']}"
            w_opp_nc = rf"\dfrac{{{params['nx']}x {fmt_signed_const(-params['nc'])}}}{{{lcd}}}"
            mc_options, correct_opt = build_mc_options(
                final_latex,
                [w_add_den, w_unscaled, w_drop_den, w_opp_nc],
                rng,
                wrap_math=True,
            )
            misconceptions[f"(({a + c})*x + ({be_sum}))/({d1 + d2})"] = (
                "Never add denominators straight across! Find the Lowest Common Denominator (LCD) first."
            )
            misconceptions[f"(({a + c})*x + ({be_sum}))/{lcd}"] = (
                f"Multiply each numerator by its missing factor ($\\times {params['m1']}$ and $\\times {params['m2']}$) over $\\text{{LCD}} = {lcd}$."
            )
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"Step 1: Find $\\text{{LCD}} = {lcd}$ and write both scaled numerators over ${lcd}$.",
                    expected_sub_answer_exprs=[step1],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex="Step 2: Expand both brackets and collect like terms in the numerator.",
                    expected_sub_answer_exprs=[final_expr],
                ),
            ]

        elif task_id == "sub_monomial_alg_denom":
            p, q, d1, m, d2, pm = (
                params["p"],
                params["q"],
                params["d1"],
                params["m"],
                params["d2"],
                params["pm"],
            )
            expected, final_latex = params["expected"], params["final_latex"]
            w_unscaled = rf"\dfrac{{{p - q}}}{{{d2}x^2}}"
            w_sub_den = rf"\dfrac{{{p - q}}}{{{d1}x - {d2}x^2}}"
            w_no_x_scale = rf"\dfrac{{{pm - q}}}{{{d2}x^2}}"
            w_plus = rf"\dfrac{{{pm}x + {q}}}{{{d2}x^2}}"
            mc_options, correct_opt = build_mc_options(
                final_latex,
                [w_unscaled, w_sub_den, w_no_x_scale, w_plus],
                rng,
                wrap_math=True,
            )
            misconceptions[f"({p - q})/({d2}*x^2)"] = (
                f"Scale the first numerator by ${m}x$ so $\\dfrac{{{p}}}{{{d1}x}} = \\dfrac{{{pm}x}}{{{d2}x^2}}$."
            )
            misconceptions[f"({p - q})/({d1}*x - {d2}*x^2)"] = (
                f"Never subtract denominators directly! Use $\\text{{LCD}} = {d2}x^2$."
            )
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"What is the algebraic LCD of ${d1}x$ and ${d2}x^2$?",
                    expected_sub_answer_exprs=[f"{d2}x^2"],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=f"Multiply ${p}$ by ${m}x$, subtract ${q}$, and keep ${d2}x^2$ as the denominator.",
                    expected_sub_answer_exprs=[expected],
                ),
            ]

        elif task_id == "sub_num_denom_bracket_trap":
            m, a, b, c, e, d2 = (
                params["m"],
                params["a"],
                params["b"],
                params["c"],
                params["e"],
                params["d2"],
            )
            step1, step2, final_expr, final_latex = (
                params["step1"],
                params["step2"],
                params["final_expr"],
                params["final_latex"],
            )
            bad_nc = -m * b - e
            w_drop_br = rf"\dfrac{{{params['nx_str']} {fmt_signed_const(bad_nc)}}}{{{d2}}}"
            w_drop_den = f"{params['nx_str']} {params['nc_str']}"
            w_add_x = rf"\dfrac{{{m * a + c}x {params['nc_str']}}}{{{d2}}}"
            w_wrong_lcd = rf"\dfrac{{{params['nx_str']} {params['nc_str']}}}{{{params['d1']}}}"
            mc_options, correct_opt = build_mc_options(
                final_latex,
                [w_drop_br, w_drop_den, w_add_x, w_wrong_lcd],
                rng,
                wrap_math=True,
            )
            misconceptions[f"(({params['nx']})*x + ({bad_nc}))/{d2}"] = (
                f"Wrap $({params['c_str']} - {e})$ in brackets after the minus sign: $-(-{e}) = +{e}$, not $-{e}$!"
            )
            misconceptions[f"({params['nx']})*x + ({params['nc']})"] = (
                f"Do not drop the denominator! Keep $\\text{{LCD}} = {d2}$ underneath your expression."
            )
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"Step 1: Write both numerators over $\\text{{LCD}} = {d2}$ with protective brackets around $({params['c_str']} - {e})$.",
                    expected_sub_answer_exprs=[step1],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=f"Step 2: Distribute ${m}$ and $-1$ across the brackets in the numerator.",
                    expected_sub_answer_exprs=[step2],
                ),
                SocraticStepServerOnly(
                    step_index=2,
                    hint_sa_latex="Step 3: Collect like terms in the numerator while keeping the denominator.",
                    expected_sub_answer_exprs=[final_expr],
                ),
            ]

        elif task_id == "sub_monomial_denom_hcf_reduce":
            m, a, b, c, e, d2, g = (
                params["m"],
                params["a"],
                params["b"],
                params["c"],
                params["e"],
                params["d2"],
                params["g"],
            )
            step1, step2, final_expr, final_latex = (
                params["step1"],
                params["step2"],
                params["final_expr"],
                params["final_latex"],
            )
            bad_nc = m * b - e
            bad_nc_str = fmt_signed_const(bad_nc) if bad_nc != 0 else ""
            w_drop_br = rf"\dfrac{{{params['nx']}x {bad_nc_str}}}{{{d2}x}}"
            w_no_hcf = params["step2_latex"]
            w_drop_x = rf"\dfrac{{{params['rx_str']} + {params['rc']}}}{{{params['rd']}}}"
            w_cancel_x = rf"\dfrac{{{params['rx']} + {params['rc']}}}{{{params['rd']}}}"
            mc_options, correct_opt = build_mc_options(
                final_latex,
                [w_drop_br, w_no_hcf, w_drop_x, w_cancel_x],
                rng,
                wrap_math=True,
            )
            misconceptions[f"(({params['nx']})*x + ({bad_nc}))/({d2}*x)"] = (
                f"Wrap $({params['c_str']} - {e})$ in brackets after the minus sign so $-(-{e}) = +{e}$!"
            )
            misconceptions[f"({params['rx']}*x + {params['rc']})/{params['rd']}"] = (
                f"Keep $x$ in the denominator! You can only cancel the numerical $\\text{{HCF}} = {g}$, not $x$."
            )
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"Step 1: Combine over $\\text{{LCD}} = {d2}x$ with protective brackets around $({params['c_str']} - {e})$.",
                    expected_sub_answer_exprs=[step1],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex="Step 2: Expand the brackets and collect like terms in the numerator.",
                    expected_sub_answer_exprs=[step2],
                ),
                SocraticStepServerOnly(
                    step_index=2,
                    hint_sa_latex=f"Step 3: Factor out $\\text{{HCF}} = {g}$ from the numerator and cancel it with ${d2}x$.",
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
