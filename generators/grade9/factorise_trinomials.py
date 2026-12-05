"""Standalone micro-generator for gr9_alg_009: Factorising Quadratic Trinomials."""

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

NODE_ID = "gr9_alg_009"

_RULE_SUMMARY = (
    "**Factorising Quadratic Trinomials ($x^2 + bx + c$):**\n"
    "1. **Positive Constant ($c > 0$):** Both brackets have the **same sign** as $b$ ($(+)(+)$ or $(-)(-)$) and the factors add to $b$.\n"
    "2. **Negative Constant ($c < 0$):** The brackets have **opposite signs** $(+)(-)$, and the larger factor takes the sign of $b$.\n"
    "3. **HCF First & Reordering:** Arrange in descending powers of $x$ and extract any numerical HCF (or $-1$ when $-x^2$ leads) before factorising — and keep that HCF outside!"
)

_TIER_SLOTS: dict[int, list[tuple[str, str | None]]] = {
    1: [
        ("tri_monic_same_signs", "pos_b"),
        ("tri_monic_opposite_signs", "pos_b"),
        ("tri_monic_same_signs", "neg_b"),
        ("tri_monic_opposite_signs", "neg_b"),
    ],
    2: [
        ("tri_hcf_first_monic", None),
    ],
    3: [
        ("tri_neg_leading_reordered", None),
    ],
    4: [
        ("tri_neg_leading_reordered", None),
        ("tri_hcf_first_monic", None),
        ("tri_monic_opposite_signs", "neg_b"),
        ("tri_neg_leading_reordered", None),
        ("tri_monic_same_signs", "neg_b"),
        ("tri_hcf_first_monic", None),
    ],
}


def _select_cycled_slot(
    cognitive_level: int,
    seed: int | None,
    rng: random.Random,
) -> tuple[str, str | None, int]:
    lvl = max(1, min(4, int(cognitive_level)))
    slots = _TIER_SLOTS[lvl]
    if seed is None:
        slot = rng.choice(slots)
        return slot[0], slot[1], 0
    idx = (seed - 1) % len(slots)
    slot = slots[idx]
    occ = (seed - 1) // len(slots) * slots.count(slot) + slots[:idx].count(slot)
    return slot[0], slot[1], occ


def _find_task_by_id(spec: dict[str, Any], task_id: str) -> dict[str, Any]:
    for tier in spec["difficulty_ladder"].values():
        for task in tier["tasks"]:
            if task["task_id"] == task_id:
                return task
    raise KeyError(f"Task '{task_id}' not found in {NODE_ID} spec.json")


def _pick_from_pool(
    pool: list[Any],
    seed: int | None,
    rng: random.Random,
    salt: int,
    occ: int = 0,
) -> Any:
    if seed is None:
        return rng.choice(pool)
    order = list(pool)
    random.Random(f"{NODE_ID}:pool:{salt}").shuffle(order)
    return order[(occ + salt) % len(order)]


def _fmt_signed_const(val: int) -> str:
    return f"+ {val}" if val > 0 else f"- {-val}"


def _fmt_signed_x(val: int) -> str:
    if val == 1:
        return "+ x"
    if val == -1:
        return "- x"
    return f"+ {val}x" if val > 0 else f"- {-val}x"


def _sample_task_params(
    task_id: str,
    rng: random.Random,
    *,
    seed: int | None = None,
    sub_variant: str | None = None,
    occ: int = 0,
) -> dict[str, Any]:
    if task_id == "tri_monic_same_signs":
        excluded_sets = (
            frozenset({2, 3}),
            frozenset({-10, -3}),
            frozenset({-5, -3}),
        )
        valid = [
            (p, q)
            for p in (-9, -7, -6, -4, -2, 2, 4, 5, 6, 7)
            for q in (-8, -5, -4, -2, 1, 2, 3, 4, 5)
            if p * q > 0
            and abs(p) > abs(q)
            and frozenset({p, q}) not in excluded_sets
            and (
                (sub_variant == "pos_b" and p + q > 0)
                or (sub_variant == "neg_b" and p + q < 0)
                or sub_variant is None
            )
        ]
        p, q = _pick_from_pool(
            valid,
            seed,
            rng,
            salt=11 if sub_variant == "pos_b" else 13,
            occ=occ,
        )
        b = p + q
        c = p * q
        b_str = f"+ {b}x" if b > 0 else f"- {-b}x"
        p_str = _fmt_signed_const(p)
        q_str = _fmt_signed_const(q)
        expr_latex = f"x^2 {b_str} + {c}"
        expected = f"(x {p_str})(x {q_str})"
        return {
            "p": p,
            "q": q,
            "b": b,
            "c": c,
            "b_str": b_str,
            "p_str": p_str,
            "q_str": q_str,
            "expr_latex": expr_latex,
            "expected": expected,
        }

    if task_id == "tri_monic_opposite_signs":
        excluded_sets = (
            frozenset({-10, 2}),
            frozenset({4, -3}),
            frozenset({7, -2}),
            frozenset({5, -2}),
        )
        valid = [
            (p, q, flip)
            for p in (4, 5, 6, 7, 8, 9)
            for q in (-5, -4, -3, -2, -1)
            for flip in (1, -1)
            if abs(p) > abs(q)
            and (p * flip + q * flip) != 0
            and frozenset({p * flip, q * flip}) not in excluded_sets
            and (
                (sub_variant == "pos_b" and (p * flip + q * flip) > 0)
                or (sub_variant == "neg_b" and (p * flip + q * flip) < 0)
                or sub_variant is None
            )
        ]
        p, q, flip = _pick_from_pool(
            valid,
            seed,
            rng,
            salt=17 if sub_variant == "pos_b" else 19,
            occ=occ,
        )
        r1 = p * flip
        r2 = q * flip
        b = r1 + r2
        c = r1 * r2
        b_str = _fmt_signed_x(b)
        r1_str = _fmt_signed_const(r1)
        r2_str = _fmt_signed_const(r2)
        expr_latex = f"x^2 {b_str} - {-c}"
        expected = f"(x {r1_str})(x {r2_str})"
        return {
            "p": p,
            "q": q,
            "flip": flip,
            "r1": r1,
            "r2": r2,
            "b": b,
            "c": c,
            "b_str": b_str,
            "r1_str": r1_str,
            "r2_str": r2_str,
            "expr_latex": expr_latex,
            "expected": expected,
        }

    if task_id == "tri_hcf_first_monic":
        valid = [
            (h, p, q)
            for h in (2, 3, 4, 5)
            for p in (4, 5, 6, 7)
            for q in (-3, -2, 1, 2)
            if (p + q) != 0
            and p != q
            and (h != 2 or (p + q) != 5 or (p * q) != 6)
            and (h != 3 or (p + q) != -1 or (p * q) != -6)
        ]
        h, p, q = _pick_from_pool(valid, seed, rng, salt=23, occ=occ)
        b = p + q
        c = p * q
        hb = h * b
        hc = h * c
        b_in = _fmt_signed_x(b)
        c_in = _fmt_signed_const(c)
        hb_str = f"+ {hb}x" if hb > 0 else f"- {-hb}x"
        hc_str = _fmt_signed_const(hc)
        p_str = _fmt_signed_const(p)
        q_str = _fmt_signed_const(q)
        expr_latex = f"{h}x^2 {hb_str} {hc_str}"
        step1 = f"{h}(x^2 {b_in} {c_in})"
        final_expr = f"{h}(x {p_str})(x {q_str})"
        return {
            "h": h,
            "p": p,
            "q": q,
            "b": b,
            "c": c,
            "hb": hb,
            "hc": hc,
            "b_in": b_in,
            "c_in": c_in,
            "hb_str": hb_str,
            "hc_str": hc_str,
            "p_str": p_str,
            "q_str": q_str,
            "expr_latex": expr_latex,
            "step1": step1,
            "final_expr": final_expr,
        }

    if task_id == "tri_neg_leading_reordered":
        valid = [
            (p, q)
            for p in (-6, -5, -4, -3)
            for q in (1, 2, 3)
            if (p + q) < 0
            and -(p + q) > 1
            and (p != -5 or q != 3)
            and (p != -4 or q != 3)
        ]
        p, q = _pick_from_pool(valid, seed, rng, salt=29, occ=occ)
        b = p + q
        c = p * q
        neg_b = -b
        neg_c = -c
        b_in = _fmt_signed_x(b)
        p_str = f"- {-p}"
        q_str = f"+ {q}"
        expr_latex = f"{neg_c} + {neg_b}x - x^2"
        step1 = f"-(x^2 {b_in} - {-c})"
        final_expr = f"-(x {p_str})(x {q_str})"
        return {
            "p": p,
            "q": q,
            "b": b,
            "c": c,
            "neg_b": neg_b,
            "neg_c": neg_c,
            "b_in": b_in,
            "p_str": p_str,
            "q_str": q_str,
            "expr_latex": expr_latex,
            "step1": step1,
            "final_expr": final_expr,
        }

    raise ValueError(f"Unsupported task_id '{task_id}' in {NODE_ID}")


def _clean_render(
    task: dict[str, Any],
    params: dict[str, Any],
) -> tuple[str, list[str], list[str], list[str], list[str], str, list[str] | None]:
    prompt_sa, target_list, steps_sa, ledger = render_spec_templates(task, params)
    task_id = task["task_id"]

    if task_id == "tri_monic_same_signs":
        p, q, b, c, expr_latex = (
            params["p"],
            params["q"],
            params["b"],
            params["c"],
            params["expr_latex"],
        )
        sign_desc = "positive" if p > 0 else "negative"
        p_disp = f"+{p}" if p > 0 else str(p)
        q_disp = f"+{q}" if q > 0 else str(q)
        we_steps = [
            f"Since $c = +{c} > 0$ and $b = {b}$, both factors are {sign_desc}.",
            f"$({p_disp}) \\times ({q_disp}) = +{c}$ and $({p_disp}) + ({q_disp}) = {b}$.",
        ]
        we_labels = ["Determine the bracket sign pattern", "Select the factor pair"]
        faded_prompt = f"${expr_latex} = \\square$"
        return prompt_sa, target_list, steps_sa, we_steps, we_labels, faded_prompt, ledger

    if task_id == "tri_monic_opposite_signs":
        r1, r2, b, c, expr_latex = (
            params["r1"],
            params["r2"],
            params["b"],
            params["c"],
            params["expr_latex"],
        )
        r1_disp = f"+{r1}" if r1 > 0 else str(r1)
        r2_disp = f"+{r2}" if r2 > 0 else str(r2)
        larger_sign = "positive" if b > 0 else "negative"
        we_steps = [
            f"Since $c = {c} < 0$, the brackets have opposite signs and the larger factor is {larger_sign}.",
            f"$({r1_disp}) \\times ({r2_disp}) = {c}$ and $({r1_disp}) + ({r2_disp}) = {b}$.",
        ]
        we_labels = ["Determine the bracket sign pattern", "Select the factor pair"]
        faded_prompt = f"${expr_latex} = \\square$"
        return prompt_sa, target_list, steps_sa, we_steps, we_labels, faded_prompt, ledger

    if task_id == "tri_hcf_first_monic":
        h, expr_latex, step1 = params["h"], params["expr_latex"], params["step1"]
        we_steps = [
            f"Extract $\\text{{HCF}} = {h}$ from all three terms to reveal a monic trinomial:",
            f"${expr_latex} = {step1}$",
        ]
        we_labels = ["Extract the numerical HCF", "Reveal the monic trinomial"]
        faded_prompt = f"${step1} = \\square$"
        return prompt_sa, target_list, steps_sa, we_steps, we_labels, faded_prompt, ledger

    if task_id == "tri_neg_leading_reordered":
        neg_b, neg_c, expr_latex, step1 = (
            params["neg_b"],
            params["neg_c"],
            params["expr_latex"],
            params["step1"],
        )
        we_steps = [
            f"Reorder into descending powers of $x$ ($-x^2 + {neg_b}x + {neg_c}$) and extract $-1$:",
            f"${expr_latex} = {step1}$",
        ]
        we_labels = ["Reorder and extract -1", "Reveal the monic trinomial"]
        faded_prompt = f"${step1} = \\square$"
        return prompt_sa, target_list, steps_sa, we_steps, we_labels, faded_prompt, ledger

    raise ValueError(f"Unhandled task_id '{task_id}' in {NODE_ID}")


@register_node_generator(NODE_ID)
class FactoriseTrinomialsGenerator(QuestionGenerator):
    """Atomic micro-generator for gr9_alg_009 matching blueprints/gr9_alg_009/spec.json."""

    def generate(
        self,
        node: NodeRecord,
        cognitive_level: int = 2,
        seed: int | None = None,
        is_placement_mc: bool = False,
    ) -> GeneratedProblemBundle:
        spec = load_node_spec(NODE_ID)
        rng = make_rng(NODE_ID, cognitive_level, seed)
        task_id, sub_variant, occ = _select_cycled_slot(cognitive_level, seed, rng)
        task = _find_task_by_id(spec, task_id)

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
        twin_task = _find_task_by_id(spec, twin_slot[0])
        twin_seed = (seed + 5) if seed is not None else None
        twin_occ = occ + 3
        twin_params = _sample_task_params(
            twin_slot[0],
            make_rng(NODE_ID, cognitive_level, seed, salt=841),
            seed=twin_seed,
            sub_variant=twin_slot[1],
            occ=twin_occ,
        )
        for retry in range(1, 15):
            if twin_params != params:
                break
            twin_params = _sample_task_params(
                twin_slot[0],
                make_rng(NODE_ID, cognitive_level, seed, salt=841 + retry),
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

        if task_id == "tri_monic_same_signs":
            p, q, b, c, expected = (
                params["p"],
                params["q"],
                params["b"],
                params["c"],
                params["expected"],
            )
            w_opp_both = f"(x {_fmt_signed_const(-p)})(x {_fmt_signed_const(-q)})"
            w_mixed = f"(x {_fmt_signed_const(p)})(x {_fmt_signed_const(-q)})"
            w_mixed2 = f"(x {_fmt_signed_const(-p)})(x {_fmt_signed_const(q)})"
            w_sum_c = f"(x {_fmt_signed_const(b)})(x + 1)"
            mc_options, correct_opt = build_mc_options(
                expected,
                [w_opp_both, w_mixed, w_mixed2, w_sum_c],
                rng,
                wrap_math=True,
            )
            misconceptions[f"(x + ({-p}))*(x + ({-q}))"] = (
                f"Both brackets must carry the same sign as the middle term $b = {b}$!"
            )
            misconceptions[f"(x + ({p}))*(x + ({-q}))"] = (
                f"Check the Last product: $({p}) \\times ({-q}) = {-c}$, not $+{c}$!"
            )
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"Since $c = +{c} > 0$, both factors have the same sign as $b = {b}$. What is the larger-magnitude factor?",
                    expected_sub_answer_exprs=[str(p)],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=f"Write the two binomial brackets using ${p}$ and ${q}$.",
                    expected_sub_answer_exprs=[expected],
                ),
            ]

        elif task_id == "tri_monic_opposite_signs":
            r1, r2, b, c, expected = (
                params["r1"],
                params["r2"],
                params["b"],
                params["c"],
                params["expected"],
            )
            w_swapped_signs = f"(x {_fmt_signed_const(-r1)})(x {_fmt_signed_const(-r2)})"
            w_same_sign1 = f"(x {_fmt_signed_const(r1)})(x {_fmt_signed_const(-r2)})"
            w_same_sign2 = f"(x {_fmt_signed_const(-r1)})(x {_fmt_signed_const(r2)})"
            mc_options, correct_opt = build_mc_options(
                expected,
                [w_swapped_signs, w_same_sign1, w_same_sign2, f"(x {_fmt_signed_const(b)})(x - 1)"],
                rng,
                wrap_math=True,
            )
            misconceptions[f"(x + ({-r1}))*(x + ({-r2}))"] = (
                f"Check the middle term: the larger factor takes the sign of $b = {b}$!"
            )
            misconceptions[f"(x + ({r1}))*(x + ({-r2}))"] = (
                f"Since $c = {c} < 0$, the two brackets must have OPPOSITE signs."
            )
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"Since $c = {c} < 0$, pick opposite signs where the larger factor matches the sign of $b = {b}$. What is that larger factor?",
                    expected_sub_answer_exprs=[str(r1)],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=f"Write the product of the two brackets using ${r1}$ and ${r2}$.",
                    expected_sub_answer_exprs=[expected],
                ),
            ]

        elif task_id == "tri_hcf_first_monic":
            h, p, q, step1, final_expr = (
                params["h"],
                params["p"],
                params["q"],
                params["step1"],
                params["final_expr"],
            )
            w_drop_hcf = f"(x {params['p_str']})(x {params['q_str']})"
            w_opp = f"{h}(x {_fmt_signed_const(-p)})(x {_fmt_signed_const(-q)})"
            w_stop_step1 = step1
            mc_options, correct_opt = build_mc_options(
                final_expr,
                [w_drop_hcf, w_opp, w_stop_step1, f"{h}(x {params['p_str']})(x {_fmt_signed_const(-q)})"],
                rng,
                wrap_math=True,
            )
            misconceptions[w_drop_hcf] = (
                f"Keep the extracted HCF (${h}$) in front of your final brackets!"
            )
            misconceptions[w_opp] = (
                f"Check your signs inside the monic bracket $(x^2 {params['b_in']} {params['c_in']})$."
            )
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"Step 1: Extract $\\text{{HCF}} = {h}$ from all three terms to reveal a monic trinomial.",
                    expected_sub_answer_exprs=[step1],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=f"Step 2: Factorise the monic trinomial while keeping ${h}$ in front.",
                    expected_sub_answer_exprs=[final_expr],
                ),
            ]

        elif task_id == "tri_neg_leading_reordered":
            p, q, step1, final_expr = (
                params["p"],
                params["q"],
                params["step1"],
                params["final_expr"],
            )
            w_drop_neg = f"(x {params['p_str']})(x {params['q_str']})"
            w_wrong_signs = f"-(x {_fmt_signed_const(-p)})(x {_fmt_signed_const(-q)})"
            w_stop_step1 = step1
            mc_options, correct_opt = build_mc_options(
                final_expr,
                [w_drop_neg, w_wrong_signs, w_stop_step1, f"-(x {params['p_str']})(x {_fmt_signed_const(-q)})"],
                rng,
                wrap_math=True,
            )
            misconceptions[w_drop_neg] = (
                "Do not drop the outer minus sign ($-1$) from your final factorised product!"
            )
            misconceptions[w_wrong_signs] = (
                f"After extracting $-1$, factorise $x^2 {params['b_in']} - {-params['c']}$ so the larger factor is negative."
            )
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"Step 1: Reorder to $-x^2 + {params['neg_b']}x + {params['neg_c']}$ and factor out $-1$.",
                    expected_sub_answer_exprs=[step1],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex="Step 2: Keep the outer minus sign and factorise the monic trinomial into two brackets.",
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
            required_ast_form=RequiredASTForm.FACTORED_PRODUCT,
            expect_integer=False,
        )
