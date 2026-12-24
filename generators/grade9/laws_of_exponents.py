"""Standalone micro-generator for gr9_exp_002: Laws of Exponents."""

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

NODE_ID = "gr9_exp_002"

_RULE_SUMMARY = (
    "**Laws of Exponents:**\n"
    "Product Law: $a^m \\times a^n = a^{m+n}$ (keep the common base and add exponents — never multiply identical bases!).\n"
    "Quotient Law: $\\dfrac{a^m}{a^n} = a^{m-n}$. Power of a Power: $(a^m)^n = a^{m \\times n}$ (multiply exponents, do not add).\n"
    "Power of a Product: $(ab)^n = a^n b^n$ (raise every factor inside the bracket, including coefficients, to the power $n$).\n"
    "Zero Exponent: $a^0 = 1$ ($a \\neq 0$). Watch the brackets: $(cx)^0 = 1$, whereas $cx^0 = c \\times 1 = c$."
)

_TIER_SLOTS: dict[int, list[tuple[str, str | None]]] = {
    1: [
        ("law_product_numeric_base", None),
        ("law_product_algebraic_coeff", None),
    ],
    2: [
        ("law_quotient_algebraic_fraction", None),
        ("law_power_of_product", None),
    ],
    3: [
        ("law_zero_exponent_coeff_trap", "no_brackets"),
        ("law_power_of_power_div_bodmas", None),
        ("law_zero_exponent_coeff_trap", "with_brackets"),
        ("law_power_of_power_div_bodmas", None),
    ],
    4: [
        ("law_power_of_power_div_bodmas", None),
        ("law_quotient_algebraic_fraction", None),
        ("law_zero_exponent_coeff_trap", "no_brackets"),
        ("law_power_of_product", None),
        ("law_zero_exponent_coeff_trap", "with_brackets"),
        ("law_product_numeric_base", None),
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


_SHUFFLED_POOL_CACHE: dict[tuple[str, int], list[Any]] = {}


def _slot_occurrence_index(
    cognitive_level: int,
    seed: int | None,
    slot: tuple[str, str | None],
) -> int | None:
    if seed is None:
        return None
    lvl = max(1, min(4, int(cognitive_level)))
    slots = _TIER_SLOTS[lvl]
    s0 = seed - 1
    cycle, pos = divmod(s0, len(slots))
    matching = [i for i, s in enumerate(slots) if s == slot]
    if not matching or pos not in matching:
        return s0
    return cycle * len(matching) + matching.index(pos)


def _pick_seeded(
    pool: list[Any],
    pool_name: str,
    rng: random.Random,
    *,
    cognitive_level: int | None = None,
    seed: int | None = None,
    occ: int | None = None,
) -> Any:
    if (occ is None and seed is None) or cognitive_level is None:
        return rng.choice(pool)
    cache_key = (pool_name, cognitive_level)
    ordered = _SHUFFLED_POOL_CACHE.get(cache_key)
    if ordered is None:
        ordered = list(pool)
        random.Random(f"{NODE_ID}:pool:{pool_name}:kp{cognitive_level}").shuffle(ordered)
        _SHUFFLED_POOL_CACHE[cache_key] = ordered
    idx = occ if occ is not None else (seed - 1)
    return ordered[idx % len(ordered)]


def _sample_task_params(
    task_id: str,
    rng: random.Random,
    sub_variant: str | None = None,
    *,
    cognitive_level: int | None = None,
    seed: int | None = None,
    occ: int | None = None,
) -> dict[str, Any]:
    if task_id == "law_product_numeric_base":
        pool = [
            (base, m, n)
            for base in (2, 3, 7)
            for m in range(2, 7)
            for n in range(2, 6)
            if not (m == 2 and n == 2)
        ]
        base, m, n = _pick_seeded(
            pool, task_id, rng, cognitive_level=cognitive_level, seed=seed, occ=occ
        )
        return {"base": base, "m": m, "n": n, "sum_exp": m + n}

    if task_id == "law_product_algebraic_coeff":
        pool = [
            (c1, c2, m, n, var)
            for c1 in range(-6, 7)
            for c2 in range(2, 8)
            for m in range(2, 8)
            for n in range(1, 7)
            for var in ("x", "a", "p")
            if c1 not in (0, 1, -1) and (c1 != 3 or c2 != 4)
        ]
        c1, c2, m, n, var = _pick_seeded(
            pool, task_id, rng, cognitive_level=cognitive_level, seed=seed, occ=occ
        )
        return {
            "c1": c1,
            "c2": c2,
            "m": m,
            "n": n,
            "var": var,
            "prod_c": c1 * c2,
            "sum_exp": m + n,
        }

    if task_id == "law_quotient_algebraic_fraction":
        pool = [
            (k, d, a1, a2, b1, b2)
            for k in range(2, 7)
            for d in range(2, 6)
            for a1 in range(5, 10)
            for a2 in range(2, 5)
            for b1 in range(2, 5)
            for b2 in range(6, 11)
        ]
        k, d, a1, a2, b1, b2 = _pick_seeded(
            pool, task_id, rng, cognitive_level=cognitive_level, seed=seed, occ=occ
        )
        return {
            "k": k,
            "d": d,
            "num_c": k * d,
            "a1": a1,
            "a2": a2,
            "b1": b1,
            "b2": b2,
            "diff_a": a1 - a2,
            "diff_b": b2 - b1,
        }

    if task_id == "law_power_of_product":
        valid = [
            (c, m, n, p)
            for c in (-4, -2, 2, 3, 4)
            for m in range(2, 7)
            for n in range(2, 6)
            for p in (2, 3)
            if (c != -3 or m != 5 or p != 2) and (m != 2 or n != 2 or p != 2)
        ]
        c, m, n, p = _pick_seeded(
            valid, task_id, rng, cognitive_level=cognitive_level, seed=seed, occ=occ
        )
        return {
            "c": c,
            "m": m,
            "n": n,
            "p": p,
            "c_pow": c**p,
            "pm": p * m,
            "pn": p * n,
        }

    if task_id == "law_zero_exponent_coeff_trap":
        if sub_variant == "with_brackets":
            has_outer_brackets = True
            sv_key = "with_brackets"
        elif sub_variant == "no_brackets":
            has_outer_brackets = False
            sv_key = "no_brackets"
        else:
            has_outer_brackets = rng.choice([True, False])
            sv_key = "with_brackets" if has_outer_brackets else "no_brackets"
        pool = [
            (c, var)
            for c in range(4, 16)
            for var in ("x", "y", "m")
        ]
        c, var = _pick_seeded(
            pool,
            f"{task_id}:{sv_key}",
            rng,
            cognitive_level=cognitive_level,
            seed=seed,
            occ=occ,
        )
        expr_latex = f"({c}{var})^0" if has_outer_brackets else f"{c}{var}^0"
        result = 1 if has_outer_brackets else c
        return {
            "c": c,
            "var": var,
            "has_outer_brackets": has_outer_brackets,
            "sub_variant": sv_key,
            "expr_latex": expr_latex,
            "result": result,
        }

    if task_id == "law_power_of_power_div_bodmas":
        pool = [
            (a1, b1, p1, a2, b2)
            for p1 in (3, 4)
            for a1 in range(4, 7 if p1 == 3 else 6)
            for b1 in range(3, 7 if p1 == 3 else 6)
            for a2 in range(2, 5)
            for b2 in range(2, 4)
        ]
        a1, b1, p1, a2, b2 = _pick_seeded(
            pool, task_id, rng, cognitive_level=cognitive_level, seed=seed, occ=occ
        )
        p2 = 2
        top_a = a1 * p1
        top_b = b1 * p1
        bot_a = a2 * p2
        bot_b = b2 * p2
        return {
            "a1": a1,
            "b1": b1,
            "p1": p1,
            "a2": a2,
            "b2": b2,
            "p2": p2,
            "top_a": top_a,
            "top_b": top_b,
            "bot_a": bot_a,
            "bot_b": bot_b,
            "res_a": top_a - bot_a,
            "res_b": top_b - bot_b,
        }

    raise ValueError(f"Unsupported task_id '{task_id}' in {NODE_ID}")


def _render_prompt_and_steps(
    task: dict[str, Any],
    params: dict[str, Any],
) -> tuple[str, list[str], list[str] | None]:
    """Render prompt and value/variant-branched solution steps (strictly one '=' per line)."""
    task_id = task["task_id"]
    prompt_sa, _, fallback_steps, ledger = render_spec_templates(task, params)

    if task_id == "law_product_algebraic_coeff":
        c1, c2, m, n, var = params["c1"], params["c2"], params["m"], params["n"], params["var"]
        prod_c, sum_exp = params["prod_c"], params["sum_exp"]
        second_term = f"{c2}{var}" if n == 1 else f"{c2}{var}^{{{n}}}"
        prompt_clean = f"Simplify: $({c1}{var}^{{{m}}})({second_term})$"
        steps = [
            f"Multiply the coefficients and add the exponents of ${var}$:",
            rf"$({c1}{var}^{{{m}}})({second_term}) = ({c1} \times {c2}){var}^{{{m} + {n}}}$",
            rf"$({c1}{var}^{{{m}}})({second_term}) = {prod_c}{var}^{{{sum_exp}}}$",
        ]
        return prompt_clean, steps, ledger

    if task_id == "law_quotient_algebraic_fraction":
        k, d, num_c = params["k"], params["d"], params["num_c"]
        a1, a2, b1, b2 = params["a1"], params["a2"], params["b1"], params["b2"]
        diff_a, diff_b = params["diff_a"], params["diff_b"]
        a_out = "a" if diff_a == 1 else f"a^{{{diff_a}}}"
        steps = [
            f"Divide ${num_c} \\div {d} = {k}$, then subtract $a$ exponents on top and $b$ exponents below:",
            rf"$\dfrac{{{num_c}a^{{{a1}}}b^{{{b1}}}}}{{{d}a^{{{a2}}}b^{{{b2}}}}} = \dfrac{{{k}a^{{{a1} - {a2}}}}}{{b^{{{b2} - {b1}}}}}$",
            rf"$\dfrac{{{num_c}a^{{{a1}}}b^{{{b1}}}}}{{{d}a^{{{a2}}}b^{{{b2}}}}} = \dfrac{{{k}{a_out}}}{{b^{{{diff_b}}}}}$",
        ]
        return prompt_sa, steps, ledger

    if task_id == "law_zero_exponent_coeff_trap":
        c, var = params["c"], params["var"]
        expr = params["expr_latex"]
        if params["has_outer_brackets"]:
            steps = [
                f"Brackets group ${c}$ and ${var}$ under exponent $0$, so the whole expression equals $1$:",
                rf"${expr} = 1$",
            ]
        else:
            steps = [
                f"Without brackets around ${c}{var}$, exponent $0$ applies only to ${var}$ (${var}^0 = 1$):",
                rf"${expr} = {c} \times 1$",
                rf"${expr} = {c}$",
            ]
        return prompt_sa, steps, ledger

    return prompt_sa, fallback_steps, ledger


def _canonical_and_display(task_id: str, params: dict[str, Any]) -> tuple[str, str]:
    """Return (canonical_ascii, display_latex)."""
    if task_id == "law_product_numeric_base":
        return f"{params['base']}^{params['sum_exp']}", rf"{params['base']}^{{{params['sum_exp']}}}"
    if task_id == "law_product_algebraic_coeff":
        v = params["var"]
        return f"{params['prod_c']}*{v}^{params['sum_exp']}", rf"{params['prod_c']}{v}^{{{params['sum_exp']}}}"
    if task_id == "law_quotient_algebraic_fraction":
        k, da, db = params["k"], params["diff_a"], params["diff_b"]
        a_ascii = "a" if da == 1 else f"a^{da}"
        a_tex = "a" if da == 1 else f"a^{{{da}}}"
        return f"({k}*{a_ascii})/(b^{db})", rf"\dfrac{{{k}{a_tex}}}{{b^{{{db}}}}}"
    if task_id == "law_power_of_product":
        return (
            f"{params['c_pow']}*x^{params['pm']}*y^{params['pn']}",
            rf"{params['c_pow']}x^{{{params['pm']}}}y^{{{params['pn']}}}",
        )
    if task_id == "law_zero_exponent_coeff_trap":
        res = str(params["result"])
        return res, res
    if task_id == "law_power_of_power_div_bodmas":
        return (
            f"m^{params['res_a']}*n^{params['res_b']}",
            rf"m^{{{params['res_a']}}}n^{{{params['res_b']}}}",
        )
    raise ValueError(f"Unhandled task_id '{task_id}'")


def _faded_prompt_for_task(task_id: str, tp: dict[str, Any]) -> str:
    if task_id == "law_product_numeric_base":
        return rf"${tp['base']}^{{{tp['m']}}} \times {tp['base']}^{{{tp['n']}}} = \square$"
    if task_id == "law_product_algebraic_coeff":
        v = tp["var"]
        second_term = f"{tp['c2']}{v}" if tp["n"] == 1 else f"{tp['c2']}{v}^{{{tp['n']}}}"
        return rf"$({tp['c1']}{v}^{{{tp['m']}}})({second_term}) = \square$"
    if task_id == "law_quotient_algebraic_fraction":
        return rf"$\dfrac{{{tp['num_c']}a^{{{tp['a1']}}}b^{{{tp['b1']}}}}}{{{tp['d']}a^{{{tp['a2']}}}b^{{{tp['b2']}}}}} = \square$"
    if task_id == "law_power_of_product":
        return rf"$({tp['c']}x^{{{tp['m']}}}y^{{{tp['n']}}})^{{{tp['p']}}} = \square$"
    if task_id == "law_zero_exponent_coeff_trap":
        return rf"${tp['expr_latex']} = \square$"
    if task_id == "law_power_of_power_div_bodmas":
        return rf"$(m^{{{tp['a1']}}}n^{{{tp['b1']}}})^{{{tp['p1']}}} \div (m^{{{tp['a2']}}}n^{{{tp['b2']}}})^{{{tp['p2']}}} = \square$"
    return r"$\text{Simplified} = \square$"


@register_node_generator(NODE_ID)
class LawsOfExponentsGenerator(QuestionGenerator):
    """Atomic micro-generator for gr9_exp_002 matching blueprints/gr9_exp_002/spec.json."""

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
        occ = _slot_occurrence_index(cognitive_level, seed, (task_id, sub_variant))

        params = _sample_task_params(
            task_id,
            rng,
            sub_variant=sub_variant,
            cognitive_level=cognitive_level,
            seed=seed,
            occ=occ,
        )
        prompt_sa, steps_sa, ledger = _render_prompt_and_steps(task, params)
        canonical_ascii, display_latex = _canonical_and_display(task_id, params)

        # Concept-aligned anti-spoiler worked example: same task_id and sub_variant, distinct numbers & answer
        is_fixed_one_answer = (
            task_id == "law_zero_exponent_coeff_trap"
            and bool(params.get("has_outer_brackets"))
        )
        twin_params = params
        twin_prompt = prompt_sa
        twin_steps = steps_sa
        twin_canonical_ascii = canonical_ascii
        for retry in range(1, 50):
            cand_params = _sample_task_params(
                task_id,
                make_rng(NODE_ID, cognitive_level, seed, salt=823 + retry),
                sub_variant=sub_variant,
                cognitive_level=cognitive_level,
                seed=(seed + retry) if seed is not None else None,
                occ=(occ + retry) if occ is not None else None,
            )
            cand_prompt, cand_steps, _ = _render_prompt_and_steps(task, cand_params)
            cand_canonical, _ = _canonical_and_display(task_id, cand_params)
            if (
                cand_params != params
                and cand_prompt != prompt_sa
                and (is_fixed_one_answer or cand_canonical != canonical_ascii)
            ):
                twin_params = cand_params
                twin_prompt = cand_prompt
                twin_steps = cand_steps
                twin_canonical_ascii = cand_canonical
                break
        twin_faded = _faded_prompt_for_task(task_id, twin_params)

        misconceptions: dict[str, str] = {}

        if task_id == "law_product_numeric_base":
            base, m, n, sum_exp = params["base"], params["m"], params["n"], params["sum_exp"]
            prod_exp = m * n
            d_mul_base = rf"{base * base}^{{{sum_exp}}}"
            d_mul_exp = rf"{base}^{{{prod_exp}}}"
            d_both = rf"{base * base}^{{{prod_exp}}}"
            mc_options, correct_opt = build_mc_options(
                display_latex,
                [
                    d_mul_base,
                    d_mul_exp,
                    d_both,
                    rf"{base}^{{{sum_exp + 1}}}",
                    rf"{base * base}^{{{sum_exp + 1}}}",
                ],
                rng,
                wrap_math=True,
            )
            misconceptions[f"{base * base}^{sum_exp}"] = (
                "Do not multiply the bases together! When multiplying powers with the same base, "
                "keep the base unchanged and only add the exponents: a^m x a^n = a^(m+n)."
            )
            if prod_exp != sum_exp:
                misconceptions[f"{base}^{prod_exp}"] = (
                    "When multiplying powers with the same base, ADD the exponents rather than multiplying them."
                )
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"Keep the common base ${base}$. What is the new exponent ${m} + {n}$?",
                    expected_sub_answer_exprs=[str(sum_exp)],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=f"Write your final answer in exponential form with base ${base}$ and exponent ${sum_exp}$.",
                    expected_sub_answer_exprs=[canonical_ascii],
                ),
            ]

        elif task_id == "law_product_algebraic_coeff":
            c1, c2, m, n, var = params["c1"], params["c2"], params["m"], params["n"], params["var"]
            prod_c, sum_exp = params["prod_c"], params["sum_exp"]
            prod_exp = m * n if m * n != sum_exp else sum_exp + 2
            d_add_c = rf"{c1 + c2}{var}^{{{sum_exp}}}"
            d_mul_exp = rf"{prod_c}{var}^{{{prod_exp}}}"
            d_sign_err = rf"{-prod_c}{var}^{{{sum_exp}}}"
            d_alt = rf"{prod_c + c2}{var}^{{{sum_exp}}}"
            mc_options, correct_opt = build_mc_options(
                display_latex, [d_add_c, d_mul_exp, d_sign_err, d_alt], rng, wrap_math=True
            )
            if c1 + c2 != prod_c:
                misconceptions[f"{c1 + c2}*{var}^{sum_exp}"] = (
                    f"Multiply the number coefficients (${c1} \\times {c2} = {prod_c}$); only the exponents on ${var}$ get added."
                )
            else:
                misconceptions[f"{-prod_c}*{var}^{sum_exp}"] = (
                    f"Check the sign when multiplying coefficients: ${c1} \\times {c2} = {prod_c}$."
                )
            misconceptions[f"{prod_c}*{var}^{prod_exp}"] = (
                f"Add the exponents of ${var}$ (${m} + {n} = {sum_exp}$), rather than multiplying them."
            )
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"Multiply the coefficients first: what is ${c1} \\times {c2}$?",
                    expected_sub_answer_exprs=[str(prod_c)],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=f"Now add the exponents of ${var}$ (${m} + {n} = {sum_exp}$) and combine with the coefficient.",
                    expected_sub_answer_exprs=[canonical_ascii],
                ),
            ]

        elif task_id == "law_quotient_algebraic_fraction":
            k, d, num_c = params["k"], params["d"], params["num_c"]
            a1, a2, b1, b2 = params["a1"], params["a2"], params["b1"], params["b2"]
            da, db = params["diff_a"], params["diff_b"]
            a_tex = "a" if da == 1 else f"a^{{{da}}}"
            d_b_on_top = rf"{k}{a_tex}b^{{{db}}}"
            d_sub_c = rf"\dfrac{{{num_c - d}{a_tex}}}{{b^{{{db}}}}}"
            d_add_exp = rf"\dfrac{{{k}a^{{{a1 + a2}}}}}{{b^{{{b1 + b2}}}}}"
            d_mul_c = rf"\dfrac{{{num_c * d}{a_tex}}}{{b^{{{db}}}}}"
            mc_options, correct_opt = build_mc_options(
                display_latex, [d_b_on_top, d_sub_c, d_add_exp, d_mul_c], rng, wrap_math=True
            )
            a_ascii = "a" if da == 1 else f"a^{da}"
            misconceptions[f"{k}*{a_ascii}*b^{db}"] = (
                f"Check where the larger power of $b$ sits: $b^{{{b2}}}$ is in the denominator, so $b^{{{db}}}$ stays at the bottom."
            )
            if num_c - d != k:
                misconceptions[f"({num_c - d}*{a_ascii})/(b^{db})"] = (
                    f"Divide the number coefficients (${num_c} \\div {d} = {k}$); only exponents get subtracted."
                )
            else:
                misconceptions[f"({k}*a^{a1 + a2})/(b^{b1 + b2})"] = (
                    "When dividing powers with the same base, SUBTRACT the exponents rather than adding them."
                )
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"Divide the coefficients first: what is ${num_c} \\div {d}$?",
                    expected_sub_answer_exprs=[str(k)],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=f"Subtract the $a$ exponents on top (${a1} - {a2}$) and keep $b^{{{b2} - {b1}}}$ in the denominator.",
                    expected_sub_answer_exprs=[canonical_ascii],
                ),
            ]

        elif task_id == "law_power_of_product":
            c, m, n, p = params["c"], params["m"], params["n"], params["p"]
            c_pow, pm, pn = params["c_pow"], params["pm"], params["pn"]
            d_add_exp = rf"{c_pow}x^{{{m + p}}}y^{{{n + p}}}"
            d_mul_coeff = rf"{c * p}x^{{{pm}}}y^{{{pn}}}"
            d_skip_coeff = rf"{c}x^{{{pm}}}y^{{{pn}}}"
            cands = [d_add_exp, d_mul_coeff, d_skip_coeff, rf"{c_pow}x^{{{pm + 1}}}y^{{{pn}}}"]
            if c * p == c_pow:
                cands[1] = rf"{-c_pow}x^{{{pm}}}y^{{{pn}}}"
            mc_options, correct_opt = build_mc_options(display_latex, cands, rng, wrap_math=True)
            misconceptions[f"{c_pow}*x^{m + p}*y^{n + p}"] = (
                "When raising a power to a power, MULTIPLY the exponents rather than adding them: (a^m)^n = a^(m x n)."
            )
            misconceptions[f"{c}*x^{pm}*y^{pn}"] = (
                f"Remember to raise the number coefficient ${c}$ to the power ${p}$ as well: $({c})^{{{p}}} = {c_pow}$."
            )
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"Raise the coefficient to the outer power first: what is $({c})^{{{p}}}$?",
                    expected_sub_answer_exprs=[str(c_pow)],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=f"Multiply each variable's exponent by ${p}$ ($x^{{{m} \\times {p}}} y^{{{n} \\times {p}}}$) and combine with ${c_pow}$.",
                    expected_sub_answer_exprs=[canonical_ascii],
                ),
            ]

        elif task_id == "law_zero_exponent_coeff_trap":
            c, var = params["c"], params["var"]
            has_b = params["has_outer_brackets"]
            if has_b:
                mc_options, correct_opt = build_mc_options(
                    "1", [str(c), "0", f"{c}{var}"], rng, wrap_math=True
                )
                misconceptions[str(c)] = (
                    f"Look at the brackets around $({c}{var})^0$: the whole bracket is raised to the power $0$, so the answer is $1$."
                )
                misconceptions["0"] = (
                    "Any non-zero base raised to the power of $0$ equals $1$, never $0$."
                )
            else:
                mc_options, correct_opt = build_mc_options(
                    str(c), ["1", "0", f"{c}{var}"], rng, wrap_math=True
                )
                misconceptions["1"] = (
                    "Watch the brackets! In c * x^0, the zero exponent only applies to x (giving 1), not to c. So c * x^0 = c x 1 = c."
                )
                misconceptions["0"] = (
                    f"Remember that ${var}^0 = 1$ (not $0$)! Replace ${var}^0$ with $1$ and multiply by the coefficient ${c}$."
                )
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"Check whether the exponent $0$ sits outside brackets around ${c}{var}$ or touches only ${var}$.",
                    expected_sub_answer_exprs=[canonical_ascii],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex="Use $a^0 = 1$ ($a \\neq 0$) on the base that carries the exponent $0$, then simplify.",
                    expected_sub_answer_exprs=[canonical_ascii],
                ),
            ]

        elif task_id == "law_power_of_power_div_bodmas":
            a1, b1, p1 = params["a1"], params["b1"], params["p1"]
            a2, b2, p2 = params["a2"], params["b2"], params["p2"]
            top_a, top_b = params["top_a"], params["top_b"]
            bot_a, bot_b = params["bot_a"], params["bot_b"]
            res_a, res_b = params["res_a"], params["res_b"]
            trap_a = (a1 + p1) - (a2 + p2)
            trap_b = (b1 + p1) - (b2 + p2)
            d_added_pow = rf"m^{{{trap_a}}}n^{{{trap_b}}}"
            d_added_div = rf"m^{{{top_a + bot_a}}}n^{{{top_b + bot_b}}}"
            d_no_p2 = rf"m^{{{top_a - a2}}}n^{{{top_b - b2}}}"
            mc_options, correct_opt = build_mc_options(
                display_latex,
                [d_added_pow, d_added_div, d_no_p2, rf"m^{{{res_a + 1}}}n^{{{res_b}}}"],
                rng,
                wrap_math=True,
            )
            misconceptions[f"m^{trap_a}*n^{trap_b}"] = (
                "When raising a power to a power, MULTIPLY the exponents rather than adding them: (a^m)^n = a^(m x n)."
            )
            misconceptions[f"m^{top_a - a2}*n^{top_b - b2}"] = (
                f"Remember to apply the outer exponent ${p2}$ to the second bracket before subtracting exponents."
            )
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"Expand the first bracket $(m^{{{a1}}}n^{{{b1}}})^{{{p1}}}$ by multiplying each exponent by ${p1}$.",
                    expected_sub_answer_exprs=[f"m^{top_a}*n^{top_b}"],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=f"Now divide $m^{{{top_a}}}n^{{{top_b}}}$ by $m^{{{bot_a}}}n^{{{bot_b}}}$ by subtracting matching exponents.",
                    expected_sub_answer_exprs=[canonical_ascii],
                ),
            ]
        else:
            raise ValueError(f"Unhandled task_id '{task_id}'")

        # Ensure zero collision with canonical answer or Socratic sub-step answers
        misconceptions.pop(canonical_ascii, None)
        for step in socratic_steps:
            for sub in step.expected_sub_answer_exprs:
                if sub != canonical_ascii and sub in misconceptions:
                    del misconceptions[sub]

        worked_example = build_worked_example_from_steps(
            rule_summary_sa_latex=_RULE_SUMMARY,
            example_prompt_sa_latex=twin_prompt,
            solution_steps=twin_steps[:-1] if len(twin_steps) > 1 else twin_steps,
            faded_step_prompt_latex=twin_faded,
            faded_step_canonical_answer=twin_canonical_ascii,
            notebook_title=spec["title"],
        )

        return build_spec_bundle(
            node_id=NODE_ID,
            cognitive_level=cognitive_level,
            seed=seed,
            task=task,
            params=params,
            prompt_sa_latex=prompt_sa,
            canonical_expr_strings=[canonical_ascii],
            solution_steps_sa_latex=steps_sa,
            variable_ledger=ledger,
            mc_options=mc_options,
            correct_option_id=correct_opt,
            worked_example=worked_example,
            misconception_diagnostics=misconceptions,
            socratic_steps=socratic_steps,
            required_ast_form=RequiredASTForm.POSITIVE_EXPONENTS_ONLY,
            expect_integer=(task_id == "law_zero_exponent_coeff_trap"),
        )
