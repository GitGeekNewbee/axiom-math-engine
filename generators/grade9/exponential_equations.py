"""Standalone micro-generator for gr9_exp_004: Solving Exponential Equations."""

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

NODE_ID = "gr9_exp_004"

_RULE_SUMMARY = (
    "**Solving Exponential Equations:**\n"
    "1. If a coefficient multiplies the power (e.g. $c \\cdot b^x = N$), **divide both sides by the coefficient first** — never multiply the coefficient into the base!\n"
    "2. Prime factorise so both sides share the **exact same base** ($a^x = a^n$).\n"
    "3. Rewrite unit fractions using negative exponents ($\\dfrac{1}{a^k} = a^{-k}$), and if changing both bases multiply exponents carefully ($(a^2)^{x+c} = a^{2x+2c}$).\n"
    "4. Equal base, equal exponent: drop the matching bases and solve the linear equation for $x$."
)

_TIER_SLOTS: dict[int, list[tuple[str, str | None]]] = {
    1: [
        ("exp_eq_basic_or_linear_exponent", "zero_shift"),
        ("exp_eq_basic_or_linear_exponent", "pos_shift"),
        ("exp_eq_basic_or_linear_exponent", "neg_shift"),
    ],
    2: [
        ("exp_eq_fraction_negative_exponent", None),
        ("exp_eq_with_coefficient", "zero_shift"),
        ("exp_eq_fraction_negative_exponent", None),
        ("exp_eq_with_coefficient", "nonzero_shift"),
    ],
    3: [
        ("exp_eq_change_both_bases", "pos_shift"),
        ("exp_eq_change_both_bases", "neg_shift"),
    ],
    4: [
        ("exp_eq_change_both_bases", "pos_shift"),
        ("exp_eq_with_coefficient", "nonzero_shift"),
        ("exp_eq_fraction_negative_exponent", None),
        ("exp_eq_change_both_bases", "neg_shift"),
        ("exp_eq_with_coefficient", "zero_shift"),
        ("exp_eq_basic_or_linear_exponent", "neg_shift"),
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
    if task_id == "exp_eq_basic_or_linear_exponent":
        if sub_variant == "zero_shift":
            shift_pool = [0]
            sv_key = "zero_shift"
        elif sub_variant == "pos_shift":
            shift_pool = [1, 2, 3, 4]
            sv_key = "pos_shift"
        elif sub_variant == "neg_shift":
            shift_pool = [-4, -3, -2, -1]
            sv_key = "neg_shift"
        else:
            shift_pool = [-4, -3, -2, -1, 0, 1, 2, 3, 4]
            sv_key = "all"
        valid = [
            (base, exp_rhs, shift)
            for base in (2, 3, 5, 7)
            for exp_rhs in range(2, 9)
            for shift in shift_pool
            if (base**exp_rhs) <= 625
            and (base != 2 or exp_rhs != 5 or shift != 0)
            and (base != 3 or exp_rhs != 3 or shift != -1)
        ]
        base, exp_rhs, shift = _pick_seeded(
            valid,
            f"{task_id}:{sv_key}",
            rng,
            cognitive_level=cognitive_level,
            seed=seed,
            occ=occ,
        )
        rhs = base**exp_rhs
        lhs_exp = "x" if shift == 0 else (f"x + {shift}" if shift > 0 else f"x - {-shift}")
        x_val = exp_rhs - shift
        target_steps = (
            [f"{base}^x = {base}^{exp_rhs}", str(x_val)]
            if shift == 0
            else [f"{base}^({lhs_exp}) = {base}^{exp_rhs}", f"{lhs_exp} = {exp_rhs}", str(x_val)]
        )
        out: dict[str, Any] = {
            "base": base,
            "exp_rhs": exp_rhs,
            "shift": shift,
            "rhs": rhs,
            "lhs_exp": lhs_exp,
            "x_val": x_val,
            "target_steps": target_steps,
        }
        if sub_variant is not None:
            out["sub_variant"] = sub_variant
        return out

    if task_id == "exp_eq_fraction_negative_exponent":
        valid = [
            (base, k)
            for base in (2, 3, 5, 7)
            for k in range(2, 9)
            if (base**k) <= 625 and (base != 5 or k != 3)
        ]
        base, k = _pick_seeded(
            valid, task_id, rng, cognitive_level=cognitive_level, seed=seed, occ=occ
        )
        return {
            "base": base,
            "k": k,
            "rhs_den": base**k,
            "neg_k": -k,
        }

    if task_id == "exp_eq_with_coefficient":
        if sub_variant == "zero_shift":
            shift_pool = [0]
            sv_key = "zero_shift"
        elif sub_variant == "nonzero_shift":
            shift_pool = [-2, -1, 1, 2]
            sv_key = "nonzero_shift"
        else:
            shift_pool = [-2, -1, 0, 1, 2]
            sv_key = "all"
        valid = [
            (coeff, base, exp_rhs, shift)
            for coeff in (2, 3, 4, 5, 7)
            for base in (2, 3, 5)
            for exp_rhs in range(2, 7)
            for shift in shift_pool
            if math.gcd(coeff, base) == 1
            and (coeff != 2 or base != 3 or exp_rhs != 4 or shift != 0)
            and (coeff * (base**exp_rhs)) <= 625
        ]
        coeff, base, exp_rhs, shift = _pick_seeded(
            valid,
            f"{task_id}:{sv_key}",
            rng,
            cognitive_level=cognitive_level,
            seed=seed,
            occ=occ,
        )
        pow_val = base**exp_rhs
        rhs = coeff * pow_val
        lhs_exp = "x" if shift == 0 else (f"x + {shift}" if shift > 0 else f"x - {-shift}")
        x_val = exp_rhs - shift
        target_steps = (
            [f"{base}^x = {pow_val}", f"{base}^x = {base}^{exp_rhs}", str(x_val)]
            if shift == 0
            else [
                f"{base}^({lhs_exp}) = {pow_val}",
                f"{base}^({lhs_exp}) = {base}^{exp_rhs}",
                f"{lhs_exp} = {exp_rhs}",
                str(x_val),
            ]
        )
        out = {
            "coeff": coeff,
            "base": base,
            "exp_rhs": exp_rhs,
            "shift": shift,
            "pow_val": pow_val,
            "rhs": rhs,
            "lhs_exp": lhs_exp,
            "x_val": x_val,
            "target_steps": target_steps,
        }
        if sub_variant is not None:
            out["sub_variant"] = sub_variant
        return out

    if task_id == "exp_eq_change_both_bases":
        if sub_variant == "pos_shift":
            shift_pool = [1, 2, 3, 4]
            sv_key = "pos_shift"
        elif sub_variant == "neg_shift":
            shift_pool = [-4, -3, -2, -1]
            sv_key = "neg_shift"
        else:
            shift_pool = [-4, -3, -2, -1, 1, 2, 3, 4]
            sv_key = "all"
        valid = [
            (p, rhs_exp, shift)
            for p in (2, 3, 5, 7)
            for rhs_exp in (3, 5, 7)
            for shift in shift_pool
            if (p**rhs_exp) <= 343
            and (p != 2 or rhs_exp != 5 or shift != 1)
            and ((rhs_exp - 2 * shift) % 2 != 0)
        ]
        p, rhs_exp, shift = _pick_seeded(
            valid,
            f"{task_id}:{sv_key}",
            rng,
            cognitive_level=cognitive_level,
            seed=seed,
            occ=occ,
        )
        lhs_pow = p * p
        rhs = p**rhs_exp
        lhs_exp = f"x + {shift}" if shift > 0 else f"x - {-shift}"
        expanded_exp = f"2x + {2 * shift}" if shift > 0 else f"2x - {2 * (-shift)}"
        num = rhs_exp - 2 * shift
        x_latex = rf"\dfrac{{{num}}}{{2}}"
        out = {
            "p": p,
            "lhs_pow": lhs_pow,
            "rhs_exp": rhs_exp,
            "shift": shift,
            "rhs": rhs,
            "lhs_exp": lhs_exp,
            "expanded_exp": expanded_exp,
            "num": num,
            "x_latex": x_latex,
        }
        if sub_variant is not None:
            out["sub_variant"] = sub_variant
        return out

    raise ValueError(f"Unsupported task_id '{task_id}' in {NODE_ID}")


def _build_steps_and_targets(
    task: dict[str, Any],
    params: dict[str, Any],
) -> tuple[str, list[str], list[str], str, str, list[str] | None]:
    """Return (prompt_sa, target_steps, solution_steps, final_ascii, final_display_latex, ledger)."""
    task_id = task["task_id"]
    prompt_sa, _, fallback_steps, ledger = render_spec_templates(task, params)

    if task_id == "exp_eq_basic_or_linear_exponent":
        base, lhs_exp, exp_rhs, rhs, shift, x_val = (
            params["base"],
            params["lhs_exp"],
            params["exp_rhs"],
            params["rhs"],
            params["shift"],
            params["x_val"],
        )
        if shift == 0:
            targets = [
                f"{base}^x = {base}^{exp_rhs}",
                str(x_val),
            ]
            steps = [
                f"Prime factorise ${rhs}$ as ${base}^{{{exp_rhs}}}$:",
                rf"${base}^{{x}} = {base}^{{{exp_rhs}}}$",
                "Equate the exponents:",
                rf"$x = {x_val}$",
            ]
        else:
            targets = [
                f"{base}^({lhs_exp}) = {base}^{exp_rhs}",
                f"{lhs_exp} = {exp_rhs}",
                str(x_val),
            ]
            steps = [
                f"Prime factorise ${rhs}$ as ${base}^{{{exp_rhs}}}$:",
                rf"${base}^{{{lhs_exp}}} = {base}^{{{exp_rhs}}}$",
                "Equate the exponents and solve for $x$:",
                rf"${lhs_exp} = {exp_rhs}$",
                rf"$x = {x_val}$",
            ]
        return prompt_sa, targets, steps, str(x_val), f"x = {x_val}", ledger

    if task_id == "exp_eq_fraction_negative_exponent":
        base, neg_k = params["base"], params["neg_k"]
        targets = [
            f"{base}^x = {base}^({neg_k})",
            str(neg_k),
        ]
        return prompt_sa, targets, fallback_steps, str(neg_k), f"x = {neg_k}", ledger

    if task_id == "exp_eq_with_coefficient":
        coeff, base, lhs_exp, exp_rhs, pow_val, shift, x_val = (
            params["coeff"],
            params["base"],
            params["lhs_exp"],
            params["exp_rhs"],
            params["pow_val"],
            params["shift"],
            params["x_val"],
        )
        if shift == 0:
            targets = [
                f"{base}^x = {pow_val}",
                f"{base}^x = {base}^{exp_rhs}",
                str(x_val),
            ]
            steps = [
                f"Divide both sides by the coefficient ${coeff}$ first:",
                rf"${base}^{{x}} = {pow_val}$",
                f"Rewrite ${pow_val}$ with base ${base}$:",
                rf"${base}^{{x}} = {base}^{{{exp_rhs}}}$",
                rf"$x = {x_val}$",
            ]
        else:
            targets = [
                f"{base}^({lhs_exp}) = {pow_val}",
                f"{base}^({lhs_exp}) = {base}^{exp_rhs}",
                f"{lhs_exp} = {exp_rhs}",
                str(x_val),
            ]
            steps = [
                f"Divide both sides by the coefficient ${coeff}$ first:",
                rf"${base}^{{{lhs_exp}}} = {pow_val}$",
                f"Rewrite ${pow_val}$ with base ${base}$:",
                rf"${base}^{{{lhs_exp}}} = {base}^{{{exp_rhs}}}$",
                rf"${lhs_exp} = {exp_rhs}$",
                rf"$x = {x_val}$",
            ]
        return prompt_sa, targets, steps, str(x_val), f"x = {x_val}", ledger

    if task_id == "exp_eq_change_both_bases":
        p, lhs_exp, expanded_exp, rhs_exp, num = (
            params["p"],
            params["lhs_exp"],
            params["expanded_exp"],
            params["rhs_exp"],
            params["num"],
        )
        targets = [
            f"({p}^2)^({lhs_exp}) = {p}^{rhs_exp}",
            f"{p}^({expanded_exp}) = {p}^{rhs_exp}",
            f"{expanded_exp} = {rhs_exp}",
            f"{num}/2",
        ]
        return (
            prompt_sa,
            targets,
            fallback_steps,
            f"{num}/2",
            rf"x = \dfrac{{{num}}}{{2}}",
            ledger,
        )

    raise ValueError(f"Unhandled task_id '{task_id}'")


def _step_labels_for_task(task_id: str, params: dict[str, Any]) -> list[str]:
    if task_id == "exp_eq_basic_or_linear_exponent":
        if params.get("shift", 0) == 0:
            return ["Prime factorise right-hand side", "Match both bases", "Equate the exponents"]
        return [
            "Prime factorise right-hand side",
            "Match both bases",
            "Equate the exponents",
            "Set up linear equation",
        ]
    if task_id == "exp_eq_fraction_negative_exponent":
        return [
            "Rewrite fraction with negative exponent",
            "Match both bases",
            "Equate the exponents",
        ]
    if task_id == "exp_eq_with_coefficient":
        if params.get("shift", 0) == 0:
            return [
                "Divide both sides by coefficient",
                "Isolate exponential term",
                "Rewrite with matching base",
                "Match both bases",
            ]
        return [
            "Divide both sides by coefficient",
            "Isolate exponential term",
            "Rewrite with matching base",
            "Match both bases",
            "Equate the exponents",
        ]
    if task_id == "exp_eq_change_both_bases":
        return [
            "Rewrite both sides with prime base",
            "Express with common prime base",
            "Apply power-of-a-power law",
            "Expand exponent on left",
            "Equate exponents",
            "Set up linear equation",
        ]
    raise ValueError(f"Unhandled task_id '{task_id}' in {NODE_ID}")


@register_node_generator(NODE_ID)
class ExponentialEquationsGenerator(QuestionGenerator):
    """Atomic micro-generator for gr9_exp_004 matching blueprints/gr9_exp_004/spec.json."""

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
        prompt_sa, target_steps, steps_sa, final_ascii, final_display, ledger = _build_steps_and_targets(
            task, params
        )
        canonical_joined = "; ".join(target_steps)

        # Concept-aligned anti-spoiler worked example: same task_id and sub_variant, distinct numbers & answer
        twin_slot = (task_id, sub_variant)
        twin_params = params
        twin_prompt = prompt_sa
        twin_steps = steps_sa
        twin_final_ascii = final_ascii
        for retry in range(1, 50):
            cand_params = _sample_task_params(
                task_id,
                make_rng(NODE_ID, cognitive_level, seed, salt=857 + retry),
                sub_variant=sub_variant,
                cognitive_level=cognitive_level,
                seed=(seed + retry) if seed is not None else None,
                occ=(occ + retry) if occ is not None else None,
            )
            cand_prompt, _, cand_steps, cand_final_ascii, _, _ = _build_steps_and_targets(
                task, cand_params
            )
            if (
                cand_params != params
                and cand_prompt != prompt_sa
                and cand_final_ascii != final_ascii
            ):
                twin_params = cand_params
                twin_prompt = cand_prompt
                twin_steps = cand_steps
                twin_final_ascii = cand_final_ascii
                break

        misconceptions: dict[str, str] = {}

        if task_id == "exp_eq_basic_or_linear_exponent":
            base, exp_rhs, shift, x_val = (
                params["base"],
                params["exp_rhs"],
                params["shift"],
                params["x_val"],
            )
            w_sign = exp_rhs + shift if shift != 0 else exp_rhs + 1
            w_off_hi = x_val + 1 if x_val + 1 != w_sign else x_val + 2
            w_off_lo = x_val - 1 if x_val - 1 != w_sign else x_val - 2
            mc_options, correct_opt = build_mc_options(
                final_display,
                [f"x = {w_sign}", f"x = {w_off_hi}", f"x = {w_off_lo}", f"x = {x_val + 3}"],
                rng,
                wrap_math=True,
            )
            misconceptions[str(w_sign)] = (
                "Check the sign when solving the linear exponent equation after dropping the matching bases."
            )
            misconceptions[str(w_off_hi)] = (
                f"Check your prime factorisation of ${params['rhs']}$: ${base}^{{{exp_rhs}}} = {params['rhs']}$."
            )
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"First rewrite ${params['rhs']}$ as a power of ${base}$ so both sides have the same base.",
                    expected_sub_answer_exprs=[target_steps[0]],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=(
                        f"Drop the matching base ${base}$ and equate the exponents directly to find $x$."
                        if shift == 0
                        else f"Drop the matching base ${base}$, equate ${params['lhs_exp']} = {exp_rhs}$, and solve for $x$."
                    ),
                    expected_sub_answer_exprs=[final_ascii],
                ),
            ]

        elif task_id == "exp_eq_fraction_negative_exponent":
            base, k, neg_k = params["base"], params["k"], params["neg_k"]
            mc_options, correct_opt = build_mc_options(
                final_display,
                [f"x = {k}", f"x = {neg_k - 1}", f"x = {neg_k + 1}", rf"x = \dfrac{{1}}{{{k}}}"],
                rng,
                wrap_math=True,
            )
            misconceptions[str(k)] = (
                "Watch the fraction! Because the power is in the denominator (1 / base^k), "
                "rewriting it in the numerator requires a negative exponent: base^(-k), so x is negative."
            )
            misconceptions[str(neg_k - 1)] = (
                f"Recount how many factors of ${base}$ multiply to give ${params['rhs_den']}$, then remember the negative exponent because it is in the denominator."
            )
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"Rewrite $\\dfrac{{1}}{{{params['rhs_den']}}}$ with base ${base}$ using the negative exponent law ($\\dfrac{{1}}{{a^k}} = a^{{-k}}$).",
                    expected_sub_answer_exprs=[target_steps[0]],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=f"Now both sides share base ${base}$. Equate the exponents directly to find $x$.",
                    expected_sub_answer_exprs=[final_ascii],
                ),
            ]

        elif task_id == "exp_eq_with_coefficient":
            coeff, base, exp_rhs, pow_val, shift, x_val = (
                params["coeff"],
                params["base"],
                params["exp_rhs"],
                params["pow_val"],
                params["shift"],
                params["x_val"],
            )
            w_mul_base = f"{coeff * base}^{{{params['lhs_exp']}}} = {params['rhs']}"
            w_off1 = x_val + 1
            w_off2 = x_val - 1
            w_add_shift = exp_rhs + shift if shift != 0 else x_val + 2
            mc_options, correct_opt = build_mc_options(
                final_display,
                [f"x = {w_off1}", f"x = {w_off2}", f"x = {w_add_shift}", f"x = {x_val + 3}"],
                rng,
                wrap_math=True,
            )
            misconceptions[w_mul_base] = (
                "Never multiply the coefficient into the exponential base! Always divide both sides by the coefficient first to isolate the power."
            )
            misconceptions[str(w_off1)] = (
                f"After dividing ${params['rhs']} \\div {coeff} = {pow_val}$, check that ${base}^{{{exp_rhs}}} = {pow_val}$."
            )
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"Divide both sides by the coefficient ${coeff}$ first to isolate ${base}^{{{params['lhs_exp']}}}$.",
                    expected_sub_answer_exprs=[target_steps[0]],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=f"Rewrite ${pow_val}$ as a power of ${base}$, equate the exponents, and solve for $x$.",
                    expected_sub_answer_exprs=[final_ascii],
                ),
            ]

        elif task_id == "exp_eq_change_both_bases":
            p, rhs_exp, shift, num = (
                params["p"],
                params["rhs_exp"],
                params["shift"],
                params["num"],
            )
            w_no_dist_num = rhs_exp - shift
            w_wrong_sign_num = rhs_exp + 2 * shift
            d1 = rf"x = \dfrac{{{w_no_dist_num}}}{{2}}"
            d2 = rf"x = \dfrac{{{w_wrong_sign_num}}}{{2}}"
            d3 = f"x = {num}"
            d4 = rf"x = \dfrac{{{num + 2}}}{{2}}"
            mc_options, correct_opt = build_mc_options(
                final_display, [d1, d2, d3, d4], rng, wrap_math=True
            )
            misconceptions[f"{w_no_dist_num}/2"] = (
                f"Remember to multiply the outer exponent $2$ into BOTH terms of $({params['lhs_exp']})$, giving ${params['expanded_exp']}$!"
            )
            misconceptions[str(num)] = (
                f"After simplifying $2x = {num}$, remember to divide both sides by $2$ to get $x = \\dfrac{{{num}}}{{2}}$."
            )
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"Rewrite both ${params['lhs_pow']}$ and ${params['rhs']}$ using prime base ${p}$ first.",
                    expected_sub_answer_exprs=[target_steps[0]],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=f"Multiply the exponents on the left to get ${p}^{{{params['expanded_exp']}}} = {p}^{{{rhs_exp}}}$, equate exponents, and solve for $x$.",
                    expected_sub_answer_exprs=[final_ascii],
                ),
            ]
        else:
            raise ValueError(f"Unhandled task_id '{task_id}'")

        # Ensure zero collision with canonical answer or Socratic sub-step answers
        misconceptions.pop(canonical_joined, None)
        misconceptions.pop(final_ascii, None)
        for step in socratic_steps:
            for sub in step.expected_sub_answer_exprs:
                if sub not in (canonical_joined, final_ascii) and sub in misconceptions:
                    del misconceptions[sub]

        worked_example = build_worked_example_from_steps(
            rule_summary_sa_latex=_RULE_SUMMARY,
            example_prompt_sa_latex=twin_prompt,
            solution_steps=twin_steps[:-1] if len(twin_steps) > 1 else twin_steps,
            faded_step_prompt_latex=r"$x = \square$",
            faded_step_canonical_answer=twin_final_ascii,
            notebook_title=spec["title"],
            step_labels=_step_labels_for_task(twin_slot[0], twin_params),
        )

        return build_spec_bundle(
            node_id=NODE_ID,
            cognitive_level=cognitive_level,
            seed=seed,
            task=task,
            params=params,
            prompt_sa_latex=prompt_sa,
            canonical_expr_strings=target_steps,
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
