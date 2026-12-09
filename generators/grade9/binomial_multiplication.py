"""Standalone micro-generator for gr9_alg_003: Multiplying Binomials (FOIL and Double Distribution)."""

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

NODE_ID = "gr9_alg_003"

_RULE_SUMMARY = (
    "**Multiplying Binomials (F-O-I-L and Double Distribution):**\n"
    "1. **F-O-I-L:** Multiply **F**irst, **O**uter, **I**nner, and **L**ast terms (4 products), then collect the middle like terms ($O + I$).\n"
    "2. **Watch signs on L:** Two negatives multiply to a positive ($-3 \\times -1 = +3$), opposite signs give a negative.\n"
    "3. **Binomial $\\times$ Trinomial:** Distribute each term of the binomial to all three terms of the trinomial (6 raw products), then collect like terms in descending powers."
)

_TIER_SLOTS: dict[int, list[tuple[str, str | None]]] = {
    1: [
        ("foil_monic_binomials", "neg_p"),
        ("foil_monic_binomials", "pos_p"),
    ],
    2: [
        ("foil_leading_coeff_binomials", None),
        ("foil_two_variable_binomials", None),
    ],
    3: [
        ("double_distribution_binomial_trinomial", "neg_k"),
        ("double_distribution_binomial_trinomial", "pos_k"),
    ],
    4: [
        ("double_distribution_binomial_trinomial", "neg_k"),
        ("foil_leading_coeff_binomials", None),
        ("foil_two_variable_binomials", None),
        ("double_distribution_binomial_trinomial", "pos_k"),
        ("foil_monic_binomials", "neg_p"),
        ("foil_leading_coeff_binomials", None),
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


def _pick_from_pool(pool: list[Any], seed: int | None, rng: random.Random, salt: int) -> Any:
    if seed is None:
        return rng.choice(pool)
    order = list(pool)
    random.Random(f"{NODE_ID}:pool:{salt}").shuffle(order)
    return order[(seed - 1) % len(order)]


def _fmt_signed_term(coeff: int, var_part: str) -> str:
    if coeff == 1:
        return f"+ {var_part}"
    if coeff == -1:
        return f"- {var_part}"
    if coeff > 0:
        return f"+ {coeff}{var_part}"
    return f"- {-coeff}{var_part}"


def _fmt_signed_const(val: int) -> str:
    return f"+ {val}" if val > 0 else f"- {-val}"


def _sample_task_params(
    task_id: str,
    rng: random.Random,
    *,
    seed: int | None = None,
    sub_variant: str | None = None,
) -> dict[str, Any]:
    if task_id == "foil_monic_binomials":
        p_pool = (-9, -8, -7, -5, -3) if sub_variant == "neg_p" else (
            (2, 3, 4, 6, 7) if sub_variant == "pos_p" else (-9, -8, -7, -5, -3, 2, 3, 4, 6, 7)
        )
        valid = [
            (p, q)
            for p in p_pool
            for q in (-6, -4, -2, 1, 2, 3, 5, 6)
            if p != q and (p + q != 0) and (p != -4 or q != 6) and (p != 5 or q != 2)
        ]
        p, q = _pick_from_pool(valid, seed, rng, salt=11 if sub_variant == "neg_p" else 13)
        mid = p + q
        last = p * q
        p_str = _fmt_signed_const(p)
        q_str = _fmt_signed_const(q)
        o_str = _fmt_signed_term(q, "x")
        i_str = _fmt_signed_term(p, "x")
        l_str = _fmt_signed_const(last)
        mid_str = _fmt_signed_term(mid, "x")
        foil_line = f"x^2 {o_str} {i_str} {l_str}"
        final_expr = f"x^2 {mid_str} {l_str}"
        return {
            "p": p,
            "q": q,
            "mid": mid,
            "last": last,
            "p_str": p_str,
            "q_str": q_str,
            "o_str": o_str,
            "i_str": i_str,
            "l_str": l_str,
            "mid_str": mid_str,
            "foil_line": foil_line,
            "final_expr": final_expr,
        }

    if task_id == "foil_leading_coeff_binomials":
        valid = [
            (a, b, c, d)
            for a in (2, 3, 4)
            for c in (2, 3)
            for b in (-5, -4, -3, -2, 2, 3, 4)
            for d in (-4, -3, -2, -1, 1, 2, 3)
            if (a * d + b * c != 0)
            and (a != 2 or b != -3 or c != 3 or d != -1)
            and (a != 2 or b != -5 or c != 3 or d != 1)
        ]
        a, b, c, d = _pick_from_pool(valid, seed, rng, salt=19)
        f_term = a * c
        o_term = a * d
        i_term = b * c
        mid = o_term + i_term
        l_term = b * d
        b_str = _fmt_signed_const(b)
        d_str = _fmt_signed_const(d)
        o_str = _fmt_signed_term(o_term, "x")
        i_str = _fmt_signed_term(i_term, "x")
        l_str = _fmt_signed_const(l_term)
        mid_str = _fmt_signed_term(mid, "x")
        foil_line = f"{f_term}x^2 {o_str} {i_str} {l_str}"
        final_expr = f"{f_term}x^2 {mid_str} {l_str}"
        return {
            "a": a,
            "b": b,
            "c": c,
            "d": d,
            "f_term": f_term,
            "o_term": o_term,
            "i_term": i_term,
            "mid": mid,
            "l_term": l_term,
            "b_str": b_str,
            "d_str": d_str,
            "o_str": o_str,
            "i_str": i_str,
            "l_str": l_str,
            "mid_str": mid_str,
            "foil_line": foil_line,
            "final_expr": final_expr,
        }

    if task_id == "foil_two_variable_binomials":
        valid = [
            (a, b, c)
            for a in (2, 3)
            for b in (2, 3, 4, 5)
            for c in (-5, -4, -2)
            if (a * c + a * b != 0) and (a != 2 or b != 3 or c != -1)
        ]
        a, b, c = _pick_from_pool(valid, seed, rng, salt=23)
        f_c = a * a
        o_c = a * c
        i_c = a * b
        mid = o_c + i_c
        l_c = b * c
        mid_str = _fmt_signed_term(mid, "ab")
        foil_line = f"{f_c}a^2 - {-o_c}ab + {i_c}ab - {-l_c}b^2"
        final_expr = f"{f_c}a^2 {mid_str} - {-l_c}b^2"
        return {
            "a": a,
            "b": b,
            "c": c,
            "neg_c": -c,
            "f_c": f_c,
            "o_c": o_c,
            "i_c": i_c,
            "mid": mid,
            "l_c": l_c,
            "mid_str": mid_str,
            "foil_line": foil_line,
            "final_expr": final_expr,
        }

    if task_id == "double_distribution_binomial_trinomial":
        k_pool = (-4, -2) if sub_variant == "neg_k" else (
            (3, 4) if sub_variant == "pos_k" else (-4, -2, 3, 4)
        )
        valid = [
            (k, b, c)
            for k in k_pool
            for b in (-4, -3, 2, 4)
            for c in (2, 3, 5, 6)
            if (b + k != 0)
            and (c + k * b != 0)
            and (k != -3 or b != -2 or c != 5)
            and (k != 2 or b != 3 or c != 4)
        ]
        k, b, c = _pick_from_pool(valid, seed, rng, salt=29 if sub_variant == "neg_k" else 31)
        c2 = b + k
        c1 = c + k * b
        c0 = k * c
        k_str = _fmt_signed_const(k)
        b_str = _fmt_signed_term(b, "x")
        kb = k * b
        kb_str = _fmt_signed_term(kb, "x")
        kx2_str = _fmt_signed_term(k, "x^2")
        c0_str = _fmt_signed_const(c0)
        c2_str = _fmt_signed_term(c2, "x^2")
        c1_str = _fmt_signed_term(c1, "x")
        bx2_str = _fmt_signed_term(b, "x^2")
        exp_line = f"x^3 {bx2_str} + {c}x {kx2_str} {kb_str} {c0_str}"
        final_expr = f"x^3 {c2_str} {c1_str} {c0_str}"
        return {
            "k": k,
            "b": b,
            "c": c,
            "c2": c2,
            "c1": c1,
            "c0": c0,
            "k_str": k_str,
            "b_str": b_str,
            "kb": kb,
            "kb_str": kb_str,
            "kx2_str": kx2_str,
            "c0_str": c0_str,
            "c2_str": c2_str,
            "c1_str": c1_str,
            "exp_line": exp_line,
            "final_expr": final_expr,
        }

    raise ValueError(f"Unsupported task_id '{task_id}' in {NODE_ID}")


def _clean_render(
    task: dict[str, Any],
    params: dict[str, Any],
) -> tuple[str, list[str], list[str], str, list[str] | None]:
    task_id = task["task_id"]
    if task_id == "foil_two_variable_binomials":
        a, b, nc, foil_line, final_expr = (
            params["a"],
            params["b"],
            params["neg_c"],
            params["foil_line"],
            params["final_expr"],
        )
        prompt_sa = f"Expand and simplify step by step (alphabetical order): $({a}a + {b}b)({a}a - {nc}b)$"
        target_list = [foil_line, final_expr]
        steps_sa = [
            "Expand all four F-O-I-L products in alphabetical order:",
            f"$({a}a + {b}b)({a}a - {nc}b) = {foil_line}$",
            "Combine the like $ab$ terms:",
            f"${foil_line} = {final_expr}$",
        ]
        faded_prompt = f"${foil_line} = \\square$"
        return prompt_sa, target_list, steps_sa, faded_prompt, None

    prompt_sa, target_list, steps_sa, ledger = render_spec_templates(task, params)

    if task_id == "foil_monic_binomials":
        p_str, q_str, foil_line, final_expr = (
            params["p_str"],
            params["q_str"],
            params["foil_line"],
            params["final_expr"],
        )
        steps_sa = [
            "Multiply First, Outer, Inner, and Last terms:",
            f"$(x {p_str})(x {q_str}) = {foil_line}$",
            "Collect the middle like terms:",
            f"${foil_line} = {final_expr}$",
        ]
        faded_prompt = f"${foil_line} = \\square$"
        return prompt_sa, target_list, steps_sa, faded_prompt, ledger

    if task_id == "foil_leading_coeff_binomials":
        a, c, b_str, d_str, foil_line, final_expr = (
            params["a"],
            params["c"],
            params["b_str"],
            params["d_str"],
            params["foil_line"],
            params["final_expr"],
        )
        steps_sa = [
            "Apply F-O-I-L to get four terms:",
            f"$({a}x {b_str})({c}x {d_str}) = {foil_line}$",
            "Combine the Outer and Inner like terms:",
            f"${foil_line} = {final_expr}$",
        ]
        faded_prompt = f"${foil_line} = \\square$"
        return prompt_sa, target_list, steps_sa, faded_prompt, ledger

    if task_id == "double_distribution_binomial_trinomial":
        k, k_str, b_str, c, exp_line, final_expr = (
            params["k"],
            params["k_str"],
            params["b_str"],
            params["c"],
            params["exp_line"],
            params["final_expr"],
        )
        steps_sa = [
            f"Distribute $x$ and ${k}$ across all three terms:",
            f"$(x {k_str})(x^2 {b_str} + {c}) = {exp_line}$",
            "Collect like terms in descending powers of $x$:",
            f"${exp_line} = {final_expr}$",
        ]
        faded_prompt = f"${exp_line} = \\square$"
        return prompt_sa, target_list, steps_sa, faded_prompt, ledger

    raise ValueError(f"Unhandled task_id '{task_id}' in {NODE_ID}")


_STEP_LABELS_BY_TASK: dict[str, list[str]] = {
    "foil_monic_binomials": [
        "Apply F-O-I-L products",
        "Expand all four terms",
        "Collect middle like terms",
    ],
    "foil_leading_coeff_binomials": [
        "Apply F-O-I-L products",
        "Expand all four terms",
        "Combine middle like terms",
    ],
    "foil_two_variable_binomials": [
        "Apply F-O-I-L in alphabetical order",
        "Expand all four terms",
        "Combine like ab terms",
    ],
    "double_distribution_binomial_trinomial": [
        "Distribute both binomial terms",
        "Expand all six products",
        "Collect like terms in descending powers",
    ],
}


@register_node_generator(NODE_ID)
class BinomialMultiplicationGenerator(QuestionGenerator):
    """Atomic micro-generator for gr9_alg_003 matching blueprints/gr9_alg_003/spec.json."""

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

        params = _sample_task_params(task_id, rng, seed=seed, sub_variant=sub_variant)
        prompt_sa, target_list, steps_sa, _, ledger = _clean_render(task, params)

        # Anti-spoiler twin worked example
        lvl = max(1, min(4, int(cognitive_level)))
        alt_slots = [s for s in _TIER_SLOTS[lvl] if s != (task_id, sub_variant)] or [
            (task_id, sub_variant)
        ]
        twin_slot = alt_slots[0]
        twin_task = _find_task_by_id(spec, twin_slot[0])
        twin_seed = (seed + 7) if seed is not None else None
        twin_params = _sample_task_params(
            twin_slot[0],
            make_rng(NODE_ID, cognitive_level, seed, salt=733),
            seed=twin_seed,
            sub_variant=twin_slot[1],
        )
        for retry in range(1, 15):
            if twin_params != params:
                break
            twin_params = _sample_task_params(
                twin_slot[0],
                make_rng(NODE_ID, cognitive_level, seed, salt=733 + retry),
                seed=(seed + 7 + retry) if seed is not None else None,
                sub_variant=twin_slot[1],
            )
        twin_prompt, twin_target, twin_steps, twin_faded, _ = _clean_render(twin_task, twin_params)

        misconceptions: dict[str, str] = {}

        if task_id == "foil_monic_binomials":
            last, mid, final_expr = params["last"], params["mid"], params["final_expr"]
            w_no_mid = f"x^2 {params['l_str']}"
            w_flip_last = f"x^2 {params['mid_str']} {_fmt_signed_const(-last)}"
            w_flip_mid = f"x^2 {_fmt_signed_term(-mid, 'x')} {params['l_str']}"
            mc_options, correct_opt = build_mc_options(
                final_expr,
                [w_no_mid, w_flip_last, w_flip_mid, f"x^2 {params['mid_str']} {_fmt_signed_const(params['p'] + params['q'])}"],
                rng,
                wrap_math=True,
            )
            misconceptions[w_no_mid] = (
                "Always include the Outer and Inner products (F-O-I-L) to find the middle $x$-term."
            )
            misconceptions[w_flip_last] = (
                f"Check the sign of the Last product: $({params['p']}) \\times ({params['q']}) = {last}$."
            )
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"Write all four F-O-I-L products ($x^2$, Outer, Inner, Last) on Step 1.",
                    expected_sub_answer_exprs=[params["foil_line"]],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=f"Combine the two middle $x$-terms (${params['q']}x$ and ${params['p']}x$) on Step 2.",
                    expected_sub_answer_exprs=[final_expr],
                ),
            ]

        elif task_id == "foil_leading_coeff_binomials":
            f_term, mid, l_term, final_expr = (
                params["f_term"],
                params["mid"],
                params["l_term"],
                params["final_expr"],
            )
            w_no_mid = f"{f_term}x^2 {params['l_str']}"
            w_flip_last = f"{f_term}x^2 {params['mid_str']} {_fmt_signed_const(-l_term)}"
            w_flip_mid = f"{f_term}x^2 {_fmt_signed_term(-mid, 'x')} {params['l_str']}"
            mc_options, correct_opt = build_mc_options(
                final_expr,
                [w_no_mid, w_flip_last, w_flip_mid, f"{params['a'] + params['c']}x^2 {params['mid_str']} {params['l_str']}"],
                rng,
                wrap_math=True,
            )
            misconceptions[w_no_mid] = (
                "Do not skip the Outer and Inner products! F-O-I-L always starts with 4 terms."
            )
            misconceptions[w_flip_last] = (
                f"Watch the Last product sign: $({params['b']}) \\times ({params['d']}) = {l_term}$."
            )
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"Multiply First (${f_term}x^2$), Outer (${params['o_term']}x$), Inner (${params['i_term']}x$), and Last (${l_term}$) on Step 1.",
                    expected_sub_answer_exprs=[params["foil_line"]],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex="Combine the Outer and Inner $x$-terms on Step 2.",
                    expected_sub_answer_exprs=[final_expr],
                ),
            ]

        elif task_id == "foil_two_variable_binomials":
            f_c, mid, l_c, final_expr = (
                params["f_c"],
                params["mid"],
                params["l_c"],
                params["final_expr"],
            )
            w_no_mid = f"{f_c}a^2 - {-l_c}b^2"
            w_plus_last = f"{f_c}a^2 {params['mid_str']} + {-l_c}b^2"
            w_flip_mid = f"{f_c}a^2 {_fmt_signed_term(-mid, 'ab')} - {-l_c}b^2"
            mc_options, correct_opt = build_mc_options(
                final_expr,
                [w_no_mid, w_plus_last, w_flip_mid, f"{params['a']}a^2 {params['mid_str']} - {-l_c}b^2"],
                rng,
                wrap_math=True,
            )
            misconceptions[w_no_mid] = (
                "Because the $b$-coefficients differ, the Outer and Inner $ab$ terms do not cancel out."
            )
            misconceptions[w_plus_last] = (
                f"Check the sign of the Last product: $(+{params['b']}b)(-{params['neg_c']}b) = {l_c}b^2$."
            )
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex="Write all four F-O-I-L products in alphabetical order ($a^2$, $ab$, $ab$, $b^2$) on Step 1.",
                    expected_sub_answer_exprs=[params["foil_line"]],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=f"Combine ${params['o_c']}ab + {params['i_c']}ab$ to write the simplified trinomial on Step 2.",
                    expected_sub_answer_exprs=[final_expr],
                ),
            ]

        elif task_id == "double_distribution_binomial_trinomial":
            c2, c1, c0, final_expr = params["c2"], params["c1"], params["c0"], params["final_expr"]
            w_flip_c0 = f"x^3 {params['c2_str']} {params['c1_str']} {_fmt_signed_const(-c0)}"
            w_miss_k_quad = f"x^3 {_fmt_signed_term(params['b'], 'x^2')} {params['c1_str']} {params['c0_str']}"
            w_flip_c2 = f"x^3 {_fmt_signed_term(-c2, 'x^2')} {params['c1_str']} {params['c0_str']}"
            mc_options, correct_opt = build_mc_options(
                final_expr,
                [w_flip_c0, w_miss_k_quad, w_flip_c2, f"x^3 {params['c2_str']} {_fmt_signed_term(params['c'], 'x')} {params['c0_str']}"],
                rng,
                wrap_math=True,
            )
            misconceptions[w_flip_c0] = (
                f"Check the constant term sign: $({params['k']}) \\times ({params['c']}) = {c0}$."
            )
            misconceptions[w_miss_k_quad] = (
                f"Remember to distribute ${params['k']}$ to $x^2$ as well, then combine the two $x^2$ terms."
            )
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"Distribute $x$ to all 3 terms and ${params['k']}$ to all 3 terms (6 products total) on Step 1.",
                    expected_sub_answer_exprs=[params["exp_line"]],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex="Collect the $x^2$ like terms and the $x$ like terms in descending powers on Step 2.",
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
            solution_steps=twin_steps[:-1] if len(twin_steps) > 1 else twin_steps,
            faded_step_prompt_latex=twin_faded,
            faded_step_canonical_answer=twin_target[-1],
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
