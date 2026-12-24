"""Standalone micro-generator for gr9_equ_005: Solving Word Problems Using Linear Equations."""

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
from generators.grade9._equations import (
    find_task_by_id,
    fmt_coeff_x,
    pick_from_pool,
    select_cycled_slot,
)

NODE_ID = "gr9_equ_005"

_RULE_SUMMARY = (
    "**Three-Stage CAPS Method for Linear Word Problems:**\n"
    "1. **Part 1 — Set Up the Equation:** Let the smallest or base unknown be $x$ and translate every phrase into $\\text{LHS} = \\text{RHS}$ ($+2, +4$ for consecutive even/odd integers, $2l + 2b$ for perimeter, and $+n$ to **both** ages).\n"
    "2. **Part 2 — Solve Step by Step:** Show every expansion, collection, and balancing line down to $x = k$.\n"
    "3. **Part 3 — Final Answer in Context:** Substitute $x$ back to state all three integers, both dimensions in $\\text{cm}$, or both current ages in years."
)

_TIER_SLOTS: dict[int, list[tuple[str, str | None]]] = {
    1: [
        ("word_consecutive_integers", "low"),
        ("word_number_translation", "low_k"),
        ("word_consecutive_integers", "high"),
        ("word_number_translation", "high_k"),
    ],
    2: [
        ("word_consecutive_even_odd", "even"),
        ("word_consecutive_even_odd", "odd"),
    ],
    3: [
        ("word_rectangle_perimeter", "small_w"),
        ("word_number_translation", "high_k"),
        ("word_rectangle_perimeter", "large_w"),
        ("word_consecutive_even_odd", "odd"),
    ],
    4: [
        ("word_age_future_ratio", "k2_2"),
        ("word_rectangle_perimeter", "large_w"),
        ("word_age_future_ratio", "k2_3"),
        ("word_consecutive_even_odd", "even"),
        ("word_age_future_ratio", "k2_3"),
        ("word_consecutive_integers", "high"),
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
    if task_id == "word_consecutive_integers":
        valid = [
            x_val
            for x_val in (11, 13, 14, 16, 17, 19, 21, 25, 28, 31, 35, 38, 44)
            if x_val not in (23, 41)
            and (
                (sub_variant == "low" and x_val <= 21)
                or (sub_variant == "high" and x_val >= 25)
                or sub_variant is None
            )
        ]
        x_val = pick_from_pool(
            valid, NODE_ID, seed, rng, salt=11 if sub_variant == "low" else 13, occ=occ
        )
        total = 3 * x_val + 3
        rhs_sub = total - 3
        middle = x_val + 1
        largest = x_val + 2
        eq_str = f"x + (x + 1) + (x + 2) = {total}"
        solve_steps = f"3x + 3 = {total}\n3x = {rhs_sub}\nx = {x_val}"
        all_three = f"{x_val}, {middle}, {largest}"
        return {
            "x_val": x_val,
            "total": total,
            "rhs_sub": rhs_sub,
            "middle": middle,
            "largest": largest,
            "eq_str": eq_str,
            "solve_steps": solve_steps,
            "all_three": all_three,
        }

    if task_id == "word_number_translation":
        valid = []
        for k in (3, 4, 5, 6, 7, 8, 9):
            for m in (4, 5, 6, 7, 8, 9, 11, 12):
                for x_val in (3, 4, 5, 6, 7, 8, 9):
                    rhs = k * x_val - m
                    if rhs <= 5:
                        continue
                    if k == 7 and m == 8 and x_val == 4:
                        continue
                    if sub_variant == "low_k" and k not in (3, 4, 5):
                        continue
                    if sub_variant == "high_k" and k not in (6, 7, 8, 9):
                        continue
                    valid.append((k, m, x_val))
        k, m, x_val = pick_from_pool(
            valid, NODE_ID, seed, rng, salt=17 if sub_variant == "low_k" else 19, occ=occ
        )
        rhs = k * x_val - m
        kx = k * x_val
        eq_str = f"{k}x - {m} = {rhs}"
        solve_steps = f"{k}x = {kx}\nx = {x_val}"
        return {
            "k": k,
            "m": m,
            "x_val": x_val,
            "rhs": rhs,
            "kx": kx,
            "eq_str": eq_str,
            "solve_steps": solve_steps,
        }

    if task_id == "word_rectangle_perimeter":
        valid = []
        for width in (5, 6, 7, 8, 9, 10, 11, 12, 14, 15):
            for diff in (2, 3, 4, 5, 6, 7, 8, 9):
                if (width == 8 and diff == 5) or (width == 7 and diff == 4):
                    continue
                if sub_variant == "small_w" and width > 9:
                    continue
                if sub_variant == "large_w" and width <= 9:
                    continue
                valid.append((width, diff))
        width, diff = pick_from_pool(
            valid, NODE_ID, seed, rng, salt=23 if sub_variant == "small_w" else 29, occ=occ
        )
        length = width + diff
        perim = 2 * length + 2 * width
        two_diff = 2 * diff
        four_w = 4 * width
        eq_str = f"2(x + {diff}) + 2x = {perim}"
        solve_steps = f"2x + {two_diff} + 2x = {perim}\n4x + {two_diff} = {perim}\n4x = {four_w}\nx = {width}"
        return {
            "width": width,
            "diff": diff,
            "length": length,
            "perim": perim,
            "two_diff": two_diff,
            "four_w": four_w,
            "eq_str": eq_str,
            "solve_steps": solve_steps,
        }

    if task_id == "word_consecutive_even_odd":
        parities = [sub_variant] if sub_variant in ("even", "odd") else ["even", "odd"]
        valid = []
        for parity in parities:
            for k in (6, 7, 8, 9, 10, 11, 12, 14, 15, 16, 18, 20):
                x_val = (2 * k) if parity == "even" else (2 * k + 1)
                if (parity == "even" and x_val == 34) or (parity == "odd" and x_val == 27):
                    continue
                valid.append((parity, k))
        parity, k = pick_from_pool(
            valid, NODE_ID, seed, rng, salt=31 if sub_variant == "even" else 37, occ=occ
        )
        x_val = (2 * k) if parity == "even" else (2 * k + 1)
        middle = x_val + 2
        largest = x_val + 4
        total = 3 * x_val + 6
        rhs_sub = total - 6
        eq_str = f"x + (x + 2) + (x + 4) = {total}"
        solve_steps = f"3x + 6 = {total}\n3x = {rhs_sub}\nx = {x_val}"
        all_three = f"{x_val}, {middle}, {largest}"
        return {
            "parity": parity,
            "k": k,
            "x_val": x_val,
            "middle": middle,
            "largest": largest,
            "total": total,
            "rhs_sub": rhs_sub,
            "eq_str": eq_str,
            "solve_steps": solve_steps,
            "all_three": all_three,
        }

    if task_id == "word_age_future_ratio":
        valid = []
        for k2 in (2, 3):
            for k1 in (3, 4, 5):
                if k1 <= k2:
                    continue
                diff_k = k1 - k2
                for years in (4, 5, 6, 8, 9, 10, 12, 14):
                    rhs_num = (k2 - 1) * years
                    if rhs_num % diff_k != 0:
                        continue
                    child_age = rhs_num // diff_k
                    parent_age = k1 * child_age
                    if not (5 <= child_age <= 18 and parent_age >= 24 and parent_age - child_age >= 18):
                        continue
                    if (k1 == 3 and k2 == 2 and years == 10) or (k1 == 4 and k2 == 3 and years == 6):
                        continue
                    if sub_variant == "k2_2" and k2 != 2:
                        continue
                    if sub_variant == "k2_3" and k2 != 3:
                        continue
                    valid.append((k2, k1, years))
        k2, k1, years = pick_from_pool(
            valid, NODE_ID, seed, rng, salt=41 if sub_variant == "k2_2" else 43, occ=occ
        )
        diff_k = k1 - k2
        diff_k_x = fmt_coeff_x(diff_k)
        rhs_num = (k2 - 1) * years
        child_age = rhs_num // diff_k
        parent_age = k1 * child_age
        k2y = k2 * years
        eq_str = f"{k1}x + {years} = {k2}(x + {years})"
        bal_step = f"{k1}x - {k2}x = {k2y} - {years}"
        if diff_k == 1:
            solve_steps = f"{k1}x + {years} = {k2}x + {k2y}\n{bal_step}\nx = {child_age}"
        else:
            solve_steps = (
                f"{k1}x + {years} = {k2}x + {k2y}\n{bal_step}\n{diff_k_x} = {rhs_num}\nx = {child_age}"
            )
        return {
            "k2": k2,
            "k1": k1,
            "years": years,
            "diff_k": diff_k,
            "diff_k_x": diff_k_x,
            "rhs_num": rhs_num,
            "child_age": child_age,
            "parent_age": parent_age,
            "k2y": k2y,
            "eq_str": eq_str,
            "bal_step": bal_step,
            "solve_steps": solve_steps,
        }

    raise ValueError(f"Unsupported task_id '{task_id}' in {NODE_ID}")


def _clean_render(
    task: dict[str, Any],
    params: dict[str, Any],
) -> tuple[str, list[str], list[str], list[str], list[str], str, str, list[str] | None]:
    prompt_sa, target_list, steps_sa, _ = render_spec_templates(task, params)
    task_id = task["task_id"]

    if task_id == "word_consecutive_integers":
        ledger = [
            "Smallest integer $= x$",
            "Next two integers: $x + 1$ and $x + 2$",
        ]
        we_steps = [
            f"${params['eq_str']}$",
            f"$3x + 3 = {params['total']}$",
            f"$3x = {params['total']} - 3$",
            f"$3x = {params['rhs_sub']}$",
        ]
        we_labels = [
            "Stage 1: Set up sum equation",
            "Stage 2: Collect like terms on LHS",
            "Subtract 3 from both sides",
            "Simplify RHS before dividing by 3",
        ]
        return prompt_sa, target_list, steps_sa, we_steps, we_labels, r"$x = \square$", str(params["x_val"]), ledger

    if task_id == "word_number_translation":
        ledger = [
            "Unknown number $= x$",
            f"${params['k']}$ times the number decreased by ${params['m']}$: ${params['k']}x - {params['m']}$",
        ]
        we_steps = [
            f"${params['eq_str']}$",
            f"${params['k']}x = {params['rhs']} + {params['m']}$",
            f"${params['k']}x = {params['kx']}$",
        ]
        we_labels = [
            "Stage 1: Translate sentence into equation",
            f"Stage 2: Add {params['m']} to both sides",
            f"Simplify RHS before dividing by {params['k']}",
        ]
        return prompt_sa, target_list, steps_sa, we_steps, we_labels, r"$x = \square$", str(params["x_val"]), ledger

    if task_id == "word_rectangle_perimeter":
        ledger = [
            r"Width $= x\text{ cm}$",
            f"Length $= (x + {params['diff']})\\text{{ cm}}$",
        ]
        we_steps = [
            f"${params['eq_str']}$",
            f"$2x + {params['two_diff']} + 2x = {params['perim']}$",
            f"$4x + {params['two_diff']} = {params['perim']}$",
            f"$4x = {params['four_w']}$",
        ]
        we_labels = [
            "Stage 1: Set up perimeter equation",
            "Stage 2: Expand bracket on LHS",
            "Collect like terms on LHS",
            f"Subtract {params['two_diff']} from both sides",
        ]
        return prompt_sa, target_list, steps_sa, we_steps, we_labels, r"$x = \square$", str(params["width"]), ledger

    if task_id == "word_consecutive_even_odd":
        ledger = [
            f"Smallest {params['parity']} integer $= x$",
            f"Next two {params['parity']} integers: $x + 2$ and $x + 4$",
        ]
        we_steps = [
            f"${params['eq_str']}$",
            f"$3x + 6 = {params['total']}$",
            f"$3x = {params['total']} - 6$",
            f"$3x = {params['rhs_sub']}$",
        ]
        we_labels = [
            f"Stage 1: Set up consecutive {params['parity']} sum",
            "Stage 2: Collect like terms on LHS",
            "Subtract 6 from both sides",
            "Simplify RHS before dividing by 3",
        ]
        return prompt_sa, target_list, steps_sa, we_steps, we_labels, r"$x = \square$", str(params["x_val"]), ledger

    if task_id == "word_age_future_ratio":
        ledger = [
            "Child's current age $= x$",
            f"Parent's current age $= {params['k1']}x$",
            f"Ages in ${params['years']}$ years: $x + {params['years']}$ and ${params['k1']}x + {params['years']}$",
        ]
        we_steps = [
            f"${params['eq_str']}$",
            f"${params['k1']}x + {params['years']} = {params['k2']}x + {params['k2y']}$",
            f"${params['bal_step']}$",
        ]
        we_labels = [
            f"Stage 1: Add {params['years']} years to both ages",
            "Stage 2: Expand bracket on RHS",
            "Balance x-terms and constants",
        ]
        if params["diff_k"] >= 2:
            we_steps.append(f"${params['diff_k_x']} = {params['rhs_num']}$")
            we_labels.append("Simplify both sides before dividing")
        return prompt_sa, target_list, steps_sa, we_steps, we_labels, r"$x = \square$", str(params["child_age"]), ledger

    raise ValueError(f"Unhandled task_id '{task_id}' in {NODE_ID}")


@register_node_generator(NODE_ID)
class WordProblemsLinearGenerator(QuestionGenerator):
    """Atomic micro-generator for gr9_equ_005 matching blueprints/gr9_equ_005/spec.json."""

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

        if task_id == "word_consecutive_integers":
            xv, mid, lg = params["x_val"], params["middle"], params["largest"]
            mc_options, correct_opt = build_mc_options(
                f"{xv},\\ {mid}\\text{{ and }}{lg}",
                [
                    f"{xv}\\text{{ only}}",
                    f"{xv + 1},\\ {mid + 1}\\text{{ and }}{lg + 1}",
                    f"{xv - 1},\\ {mid - 1}\\text{{ and }}{lg - 1}",
                    f"{xv},\\ {xv + 2}\\text{{ and }}{xv + 4}",
                ],
                rng,
                wrap_math=True,
            )
            misconceptions[f"{params['eq_str']}; {params['solve_steps']}; {xv}"] = (
                "Solving for $x$ gives only the smallest integer — list all three consecutive integers in full!"
            )
            misconceptions[f"x + (x + 2) + (x + 4) = {params['total']}; {params['solve_steps']}; {xv - 1}, {xv + 1}, {xv + 3}"] = (
                "Consecutive integers step by $+1$ ($x$, $x + 1$, $x + 2$), not by $+2$."
            )
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"Step 1: Add $x$, $x + 1$, and $x + 2$ and set the sum equal to ${params['total']}$.",
                    expected_sub_answer_exprs=[params["eq_str"]],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex="Step 2: Solve step by step down to $x$, then write all three consecutive integers in full.",
                    expected_sub_answer_exprs=[params["all_three"]],
                ),
            ]

        elif task_id == "word_number_translation":
            k, m, xv, rhs = params["k"], params["m"], params["x_val"], params["rhs"]
            mc_options, correct_opt = build_mc_options(
                f"x = {xv}",
                [f"x = {xv + 2}", f"x = {xv - 1}", f"x = {xv + 1}", f"x = {rhs}"],
                rng,
                wrap_math=True,
            )
            misconceptions[f"{k}x + {m} = {rhs}; {params['solve_steps']}; {xv}"] = (
                "'Decreased by' means subtract, not add — check the sign before the constant!"
            )
            misconceptions[f"{m} - {k}x = {rhs}; {params['solve_steps']}; {xv}"] = (
                f"'${k}$ times a number decreased by ${m}$' translates to ${k}x - {m}$, not ${m} - {k}x$."
            )
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"Step 1: Translate '${k}$ times $x$ decreased by ${m}$ gives ${rhs}$' into an equation.",
                    expected_sub_answer_exprs=[params["eq_str"]],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=f"Step 2: Show your balancing steps (add ${m}$ and divide by ${k}$) to find the number.",
                    expected_sub_answer_exprs=[str(xv)],
                ),
            ]

        elif task_id == "word_rectangle_perimeter":
            w, lg, d, perim = params["width"], params["length"], params["diff"], params["perim"]
            mc_options, correct_opt = build_mc_options(
                f"\\text{{width }} {w}\\text{{ cm, length }} {lg}\\text{{ cm}}",
                [
                    f"\\text{{width }} {w}\\text{{ cm, length }} {w}\\text{{ cm}}",
                    f"\\text{{width }} {lg}\\text{{ cm, length }} {w}\\text{{ cm}}",
                    f"\\text{{width }} {w + 2}\\text{{ cm, length }} {lg + 2}\\text{{ cm}}",
                    f"\\text{{width }} {(perim - d) // 2}\\text{{ cm, length }} {(perim + d) // 2}\\text{{ cm}}",
                ],
                rng,
                wrap_math=True,
            )
            misconceptions[f"{params['eq_str']}; {params['solve_steps']}; {w}; {w}"] = (
                f"Remember to calculate the length as well — add ${d}\\text{{ cm}}$ to the width $x$ instead of repeating the width."
            )
            misconceptions[f"(x + {d}) + x = {perim}; 2x + {d} = {perim}\nx = {(perim - d) // 2}; {(perim - d) // 2}; {(perim + d) // 2}"] = (
                "A rectangle's perimeter includes TWO widths and TWO lengths: $2(x + d) + 2x = P$."
            )
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"Step 1: Substitute width $x$ and length $(x + {d})$ into $2(\\text{{length}}) + 2(\\text{{width}}) = {perim}$.",
                    expected_sub_answer_exprs=[params["eq_str"]],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=f"Step 2: Solve step by step for the width $x$, then add ${d}$ to find the length in $\\text{{cm}}$.",
                    expected_sub_answer_exprs=[f"{w}; {lg}"],
                ),
            ]

        elif task_id == "word_consecutive_even_odd":
            xv, mid, lg, tot = params["x_val"], params["middle"], params["largest"], params["total"]
            mc_options, correct_opt = build_mc_options(
                f"{xv},\\ {mid}\\text{{ and }}{lg}",
                [
                    f"{xv}\\text{{ only}}",
                    f"{xv},\\ {xv + 1}\\text{{ and }}{xv + 2}",
                    f"{xv + 2},\\ {mid + 2}\\text{{ and }}{lg + 2}",
                    f"{xv - 2},\\ {xv}\\text{{ and }}{mid}",
                ],
                rng,
                wrap_math=True,
            )
            misconceptions[f"x + (x + 1) + (x + 2) = {tot}; 3x + 3 = {tot}\nx = {(tot - 3) // 3}; {(tot - 3) // 3}, {(tot - 3) // 3 + 1}, {(tot - 3) // 3 + 2}"] = (
                f"Consecutive {params['parity']} integers jump by $2$ each time ($x$, $x + 2$, $x + 4$), not by $1$!"
            )
            misconceptions[f"{params['eq_str']}; {params['solve_steps']}; {xv}"] = (
                f"Part (3) asks for all three consecutive {params['parity']} integers in full: ${xv}$, ${mid}$, and ${lg}$."
            )
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"Step 1: Represent three consecutive {params['parity']} integers as $x$, $x + 2$, and $x + 4$, summing to ${tot}$.",
                    expected_sub_answer_exprs=[params["eq_str"]],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=f"Step 2: Solve step by step for $x$, then list all three {params['parity']} integers in full.",
                    expected_sub_answer_exprs=[params["all_three"]],
                ),
            ]

        elif task_id == "word_age_future_ratio":
            c_age, p_age = params["child_age"], params["parent_age"]
            k1, k2, yrs = params["k1"], params["k2"], params["years"]
            mc_options, correct_opt = build_mc_options(
                f"\\text{{child }} {c_age}\\text{{, parent }} {p_age}",
                [
                    f"\\text{{child }} {c_age}\\text{{, parent }} {c_age}",
                    f"\\text{{child }} {c_age + yrs}\\text{{, parent }} {p_age + yrs}",
                    f"\\text{{child }} {c_age + 2}\\text{{, parent }} {k1 * (c_age + 2)}",
                    f"\\text{{child }} {c_age - 1}\\text{{, parent }} {k1 * (c_age - 1)}",
                ],
                rng,
                wrap_math=True,
            )
            misconceptions[f"{params['eq_str']}; {params['solve_steps']}; {c_age}; {c_age}"] = (
                f"Part (4) asks for the parent's current age: multiply the child's age by ${k1}$ to get ${p_age}$ years."
            )
            misconceptions[f"{k1}x + {yrs} = {k2}x; {params['solve_steps']}; {c_age}; {p_age}"] = (
                f"In ${yrs}$ years BOTH people grow older — wrap the child's future age $(x + {yrs})$ in brackets!"
            )
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"Step 1: Add ${yrs}$ years to both ${k1}x$ and $x$, wrapping $(x + {yrs})$ in brackets when multiplying by ${k2}$.",
                    expected_sub_answer_exprs=[params["eq_str"]],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=f"Step 2: Solve step by step for the child's current age $x$, then multiply by ${k1}$ for the parent's current age.",
                    expected_sub_answer_exprs=[f"{c_age}; {p_age}"],
                ),
            ]
        else:
            raise ValueError(f"Unhandled task_id '{task_id}'")

        canonical_joined = "; ".join(target_list)
        misconceptions.pop(canonical_joined, None)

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
