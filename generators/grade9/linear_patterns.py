"""Standalone micro-generator for gr9_pat_002: Finding the General Term (T_n = dn + c)."""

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
from generators.grade9._pattern_diagrams import (
    build_linear_dots_spec,
    build_matchstick_hexagons_spec,
    build_matchstick_houses_spec,
    build_matchstick_squares_spec,
    build_matchstick_triangles_spec,
)

NODE_ID = "gr9_pat_002"

_RULE_SUMMARY = (
    "**Linear General Term ($T_n = dn + c$):**\n"
    "1. For **visual diagrams**, count Figures 1 to 3 ($T_1; T_2; T_3$) to see how many items ($d$) are added each step.\n"
    "2. Find the constant difference: $d = T_2 - T_1$.\n"
    "3. Substitute $T_1$ and $n = 1$ into $T_n = dn + c$ to solve for the fixed constant $c$ (never just copy $T_1$ as $c$!).\n"
    "4. To find $T_k$, substitute $n = k$; to find which figure or term equals a total, set $T_n = \\text{total}$ and solve for $n$."
)

_TIER_SLOTS: dict[int, list[tuple[str, str | None]]] = {
    1: [
        ("lin_pat_find_tn_positive_d", "pos_c"),
        ("lin_pat_visual_find_tn", None),
        ("lin_pat_find_tn_positive_d", "neg_c"),
    ],
    2: [
        ("lin_pat_find_tn_negative_values", "neg_d"),
        ("lin_pat_visual_evaluate_term", None),
        ("lin_pat_evaluate_high_term", None),
        ("lin_pat_find_tn_negative_values", "neg_t1"),
    ],
    3: [
        ("lin_pat_solve_for_n", "pos_c"),
        ("lin_pat_visual_solve_for_n", None),
        ("lin_pat_solve_for_n", "neg_c"),
    ],
    4: [
        ("lin_pat_visual_solve_for_n", None),
        ("lin_pat_find_tn_negative_values", "neg_d"),
        ("lin_pat_visual_evaluate_term", None),
        ("lin_pat_solve_for_n", "pos_c"),
        ("lin_pat_visual_find_tn", None),
        ("lin_pat_evaluate_high_term", None),
        ("lin_pat_find_tn_positive_d", "neg_c"),
        ("lin_pat_solve_for_n", "neg_c"),
    ],
}

# 13 visual linear patterns with c >= 1 (4 matchstick chains + 9 dot arrays)
_VISUAL_LINEAR_NZ_C: list[tuple[str, str, str, int, int]] = [
    ("match_tri", "joined triangles made of matchsticks", "matchsticks", 2, 1),
    ("match_sq", "joined squares made of matchsticks", "matchsticks", 3, 1),
    ("match_house", "joined houses made of matchsticks", "matchsticks", 4, 1),
    ("match_hex", "joined hexagons made of matchsticks", "matchsticks", 5, 1),
] + [
    (f"dots_d{d}_c{c}", "dot arrays", "dots", d, c)
    for d in (2, 3, 4)
    for c in (1, 2, 3)
]

# All 16 visual linear patterns (including c = 0 dot arrays)
_VISUAL_LINEAR_ALL: list[tuple[str, str, str, int, int]] = _VISUAL_LINEAR_NZ_C + [
    (f"dots_d{d}_c0", "dot arrays", "dots", d, 0) for d in (2, 3, 4)
]


def _build_visual_diagram(visual_key: str) -> dict[str, Any]:
    if visual_key == "match_tri":
        return build_matchstick_triangles_spec(num_figures=3)
    if visual_key == "match_sq":
        return build_matchstick_squares_spec(num_figures=3)
    if visual_key == "match_house":
        return build_matchstick_houses_spec(num_figures=3)
    if visual_key == "match_hex":
        return build_matchstick_hexagons_spec(num_figures=3)
    if visual_key.startswith("dots_d"):
        _, rest = visual_key.split("dots_d", 1)
        d_str, c_str = rest.split("_c", 1)
        return build_linear_dots_spec(d=int(d_str), c=int(c_str), num_figures=3)
    raise ValueError(f"Unknown visual_key '{visual_key}'")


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


def _format_rule_rhs(d: int, c: int) -> str:
    if c > 0:
        return f"{d}n + {c}"
    if c < 0:
        return f"{d}n - {-c}"
    return f"{d}n"


def _sample_task_params(
    task_id: str,
    rng: random.Random,
    *,
    seed: int | None = None,
    sub_variant: str | None = None,
) -> dict[str, Any]:
    if task_id == "lin_pat_find_tn_positive_d":
        c_pool = [1, 2, 3, 4, 5, 6, 7] if sub_variant == "pos_c" else (
            [-6, -5, -4, -3, -2, -1] if sub_variant == "neg_c" else [-6, -5, -4, -3, -2, -1, 1, 2, 3, 4, 5, 6, 7]
        )
        valid = [
            (d, c)
            for d in range(2, 9)
            for c in c_pool
            if (d != 4 or c not in (1, -1))
        ]
        d, c = _pick_from_pool(valid, seed, rng, salt=11 if sub_variant == "pos_c" else 13)
        return {
            "d": d,
            "c": c,
            "t1": d + c,
            "t2": 2 * d + c,
            "t3": 3 * d + c,
            "t4": 4 * d + c,
            "rule_rhs": _format_rule_rhs(d, c),
        }

    if task_id == "lin_pat_visual_find_tn":
        vkey, desc, item_plural, d, c = _pick_from_pool(_VISUAL_LINEAR_NZ_C, seed, rng, salt=17)
        return {
            "visual_key": vkey,
            "pattern_desc": desc,
            "item_plural": item_plural,
            "d": d,
            "c": c,
            "t1": d + c,
            "t2": 2 * d + c,
            "t3": 3 * d + c,
            "rule_rhs": _format_rule_rhs(d, c),
        }

    if task_id == "lin_pat_find_tn_negative_values":
        if sub_variant == "neg_d":
            d_pool = [-7, -6, -5, -4, -3, -2]
        elif sub_variant == "neg_t1":
            d_pool = [3, 4, 5, 6]
        else:
            d_pool = [-7, -6, -5, -4, -3, -2, 3, 4, 5, 6]
        valid = [
            (d, c)
            for d in d_pool
            for c in range(-9, 9)
            if c != 0 and (d < 0 or (d + c) < 0) and (d != -3 or c != -2) and (d != 4 or c not in (1, -1))
        ]
        d, c = _pick_from_pool(valid, seed, rng, salt=21 if sub_variant == "neg_d" else 23)
        return {
            "d": d,
            "c": c,
            "t1": d + c,
            "t2": 2 * d + c,
            "t3": 3 * d + c,
            "t4": 4 * d + c,
            "rule_rhs": _format_rule_rhs(d, c),
        }

    if task_id == "lin_pat_evaluate_high_term":
        valid = [
            (d, c, k)
            for d in (-5, -4, -3, -2, 3, 4, 5, 6)
            for c in (-5, -3, -2, -1, 1, 2, 4, 5)
            for k in (40, 50, 60, 75, 90)
            if (d != -3 or c != -2)
            and (d != 4 or c not in (1, -1))
            and (k - c) % d == 0
        ]
        d, c, k = _pick_from_pool(valid, seed, rng, salt=31)
        return {
            "d": d,
            "c": c,
            "k": k,
            "t1": d + c,
            "t2": 2 * d + c,
            "t3": 3 * d + c,
            "t4": 4 * d + c,
            "tk": d * k + c,
            "rule_rhs": _format_rule_rhs(d, c),
        }

    if task_id == "lin_pat_visual_evaluate_term":
        valid = [
            (vkey, desc, item_plural, d, c, k)
            for vkey, desc, item_plural, d, c in _VISUAL_LINEAR_ALL
            for k in range(18, 51)
            if (k - c) % d == 0
        ]
        vkey, desc, item_plural, d, c, k = _pick_from_pool(valid, seed, rng, salt=37)
        return {
            "visual_key": vkey,
            "pattern_desc": desc,
            "item_plural": item_plural,
            "d": d,
            "c": c,
            "k": k,
            "t1": d + c,
            "t2": 2 * d + c,
            "t3": 3 * d + c,
            "tk": d * k + c,
            "rule_rhs": _format_rule_rhs(d, c),
        }

    if task_id == "lin_pat_solve_for_n":
        c_pool = [1, 2, 3, 5] if sub_variant == "pos_c" else (
            [-5, -4, -3, -2, -1] if sub_variant == "neg_c" else [-5, -4, -3, -2, -1, 1, 2, 3, 5]
        )
        valid = [
            (d, c, k_pos)
            for d in range(3, 8)
            for c in c_pool
            for k_pos in range(14, 46)
            if (d != 4 or c not in (1, -1))
        ]
        d, c, k_pos = _pick_from_pool(valid, seed, rng, salt=41 if sub_variant == "pos_c" else 43)
        tk = d * k_pos + c
        return {
            "d": d,
            "c": c,
            "k_pos": k_pos,
            "t1": d + c,
            "t2": 2 * d + c,
            "t3": 3 * d + c,
            "t4": 4 * d + c,
            "tk": tk,
            "dn_rhs": d * k_pos,
            "rule_rhs": _format_rule_rhs(d, c),
        }

    if task_id == "lin_pat_visual_solve_for_n":
        valid = [
            (vkey, desc, item_plural, d, c, k_pos)
            for vkey, desc, item_plural, d, c in _VISUAL_LINEAR_NZ_C
            for k_pos in range(12, 36)
        ]
        vkey, desc, item_plural, d, c, k_pos = _pick_from_pool(valid, seed, rng, salt=47)
        tk = d * k_pos + c
        return {
            "visual_key": vkey,
            "pattern_desc": desc,
            "item_plural": item_plural,
            "d": d,
            "c": c,
            "k_pos": k_pos,
            "t1": d + c,
            "t2": 2 * d + c,
            "t3": 3 * d + c,
            "tk": tk,
            "dn_rhs": d * k_pos,
            "rule_rhs": _format_rule_rhs(d, c),
        }

    raise ValueError(f"Unsupported task_id '{task_id}' in {NODE_ID}")


def _clean_render(task: dict[str, Any], params: dict[str, Any]) -> tuple[str, list[str], list[str], list[str] | None]:
    prompt_sa, target_list, steps_sa, ledger = render_spec_templates(task, params)
    task_id = task["task_id"]
    if task_id in ("lin_pat_find_tn_positive_d", "lin_pat_find_tn_negative_values"):
        t1, t2, d, c, rule_rhs = params["t1"], params["t2"], params["d"], params["c"], params["rule_rhs"]
        t1_sub = f"({t1})" if t1 < 0 else str(t1)
        steps_sa = [
            f"Step 1: Find the constant difference $d = {t2} - {t1_sub}$:",
            f"$d = {d}$",
            f"Step 2: Substitute the first term (${t1}$) and position $1$ into $T_n = dn + c$:",
            f"${t1} = {d}(1) + c$",
            f"$c = {c}$",
            "Step 3: Write the general rule:",
            f"$T_n = {rule_rhs}$",
        ]
    elif task_id == "lin_pat_evaluate_high_term":
        d, c, k, tk, rule_rhs = params["d"], params["c"], params["k"], params["tk"], params["rule_rhs"]
        c_op = f"+ {c}" if c > 0 else f"- {-c}"
        steps_sa = [
            f"First find $T_n = {rule_rhs}$.",
            f"Substitute $n = {k}$:",
            f"$T_{{{k}}} = {d}({k}) {c_op}$",
            f"$T_{{{k}}} = {d * k} {c_op}$",
            f"$T_{{{k}}} = {tk}$",
        ]
    elif task_id == "lin_pat_visual_evaluate_term":
        d, c, k, tk, rule_rhs = params["d"], params["c"], params["k"], params["tk"], params["rule_rhs"]
        steps_sa = [
            f"Count Figures 1 to 3 (${params['t1']}; {params['t2']}; {params['t3']}$) to find $T_n = {rule_rhs}$.",
            f"Substitute $n = {k}$:",
            f"$T_{{{k}}} = {d}({k}) + {c}$" if c > 0 else f"$T_{{{k}}} = {d}({k})$",
            f"$T_{{{k}}} = {d * k} + {c}$" if c > 0 else f"$T_{{{k}}} = {tk}$",
            f"$T_{{{k}}} = {tk}$",
        ]
        if c == 0:
            steps_sa = steps_sa[:-1]
    return prompt_sa, target_list, steps_sa, ledger


_STEP_LABELS_BY_TASK: dict[str, list[str]] = {
    "lin_pat_find_tn_positive_d": [
        "Set up constant difference",
        "Evaluate constant difference d",
        "Substitute T_1 and n = 1",
        "Form equation for c",
        "Solve for constant c",
        "Write general term rule",
    ],
    "lin_pat_visual_find_tn": [
        "Count Figures 1 to 3",
        "Set up constant difference",
        "Evaluate constant difference d",
        "Substitute Figure 1 into rule",
        "Form equation for c",
        "Solve for constant c",
    ],
    "lin_pat_find_tn_negative_values": [
        "Set up constant difference",
        "Evaluate constant difference d",
        "Substitute T_1 and n = 1",
        "Form equation for c",
        "Solve for constant c",
        "Write general term rule",
    ],
    "lin_pat_evaluate_high_term": [
        "Determine general rule",
        "Substitute position n",
        "Set up term calculation",
        "Multiply before adding or subtracting",
    ],
    "lin_pat_visual_evaluate_term": [
        "Count Figures 1 to 3 and find rule",
        "Substitute figure number n",
        "Set up term calculation",
        "Multiply before adding constant c",
    ],
    "lin_pat_solve_for_n": [
        "Determine general rule",
        "Set general term equal to value",
        "Form linear equation in n",
        "Isolate the n-term",
        "Evaluate isolated n-term",
        "Divide both sides by d",
    ],
    "lin_pat_visual_solve_for_n": [
        "Count Figures 1 to 3 and find rule",
        "Set general term equal to total",
        "Form linear equation in n",
        "Subtract c to isolate dn",
        "Evaluate isolated n-term",
        "Divide both sides by d",
    ],
}


@register_node_generator(NODE_ID)
class LinearPatternsGenerator(QuestionGenerator):
    """Atomic micro-generator for gr9_pat_002 matching blueprints/gr9_pat_002/spec.json."""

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
        prompt_sa, target_list, steps_sa, ledger = _clean_render(task, params)
        active_diagram = (
            _build_visual_diagram(params["visual_key"]) if "visual_key" in params else None
        )

        # Concept-aligned anti-spoiler worked example: same task_id and sub_variant, distinct numbers & diagram
        def _faded_ans(tid: str, p: dict[str, Any]) -> str:
            if tid in ("lin_pat_find_tn_positive_d", "lin_pat_find_tn_negative_values", "lin_pat_visual_find_tn"):
                return str(p["rule_rhs"])
            if tid in ("lin_pat_evaluate_high_term", "lin_pat_visual_evaluate_term"):
                return str(p["tk"])
            return str(p["k_pos"])

        active_faded_ans = _faded_ans(task_id, params)
        twin_slot = (task_id, sub_variant)
        twin_task = task
        twin_params = params
        twin_prompt = prompt_sa
        twin_steps = steps_sa
        for retry in range(60):
            cand_params = _sample_task_params(
                task_id,
                make_rng(NODE_ID, cognitive_level, seed, salt=733 + retry),
                seed=(seed + 29 + retry) if seed is not None else None,
                sub_variant=sub_variant,
            )
            cand_prompt, cand_target, cand_steps, _ = _clean_render(twin_task, cand_params)
            diff_visual = (
                "visual_key" not in params
                or cand_params.get("visual_key") != params.get("visual_key")
            )
            if (
                cand_params != params
                and diff_visual
                and cand_prompt != prompt_sa
                and _faded_ans(task_id, cand_params) != active_faded_ans
                and cand_target[-1] != target_list[-1]
            ):
                twin_params = cand_params
                twin_prompt = cand_prompt
                twin_steps = cand_steps
                break

        twin_diagram = (
            _build_visual_diagram(twin_params["visual_key"])
            if "visual_key" in twin_params
            else None
        )

        if sub_variant is not None:
            params["sub_variant"] = sub_variant

        misconceptions: dict[str, str] = {}
        required_form = RequiredASTForm.ANY_EQUIVALENT
        expect_integer = False

        if task_id in ("lin_pat_find_tn_positive_d", "lin_pat_find_tn_negative_values", "lin_pat_visual_find_tn"):
            d, c, t1, rule_rhs = params["d"], params["c"], params["t1"], params["rule_rhs"]
            w_t1_rule = _format_rule_rhs(d, t1)
            w_neg_d_rule = _format_rule_rhs(-d, c)
            w_flip_c_rule = _format_rule_rhs(d, -c)
            mc_options, correct_opt = build_mc_options(
                f"T_n = {rule_rhs}",
                [
                    f"T_n = {w_t1_rule}",
                    f"T_n = {w_neg_d_rule}",
                    f"T_n = {w_flip_c_rule}",
                    f"T_n = {d}n",
                ],
                rng,
                wrap_math=True,
            )
            misconceptions[f"d = {d}; c = {t1}; {w_t1_rule}"] = (
                "Do not put T_1 directly as c! Substitute n = 1 and T_1 into T_n = dn + c, and subtract d from T_1 to solve for c."
            )
            misconceptions[f"d = {-d}; c = {c}; {w_neg_d_rule}"] = (
                f"Check the sign of $d = T_2 - T_1 = {params['t2']} - ({t1}) = {d}$."
            )
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"Step 1: Find the constant difference $d = T_2 - T_1 = {params['t2']} - ({t1})$.",
                    expected_sub_answer_exprs=[f"d = {d}"],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=f"Step 2: Solve ${t1} = {d}(1) + c$ for $c$, then write $T_n = dn + c$.",
                    expected_sub_answer_exprs=[rule_rhs],
                ),
            ]

        elif task_id in ("lin_pat_evaluate_high_term", "lin_pat_visual_evaluate_term"):
            required_form = RequiredASTForm.STANDARD_DECIMAL_OR_INT
            expect_integer = True
            d, c, k, tk = params["d"], params["c"], params["k"], params["tk"]
            w_confused = (k - c) // d
            w_used_t1 = d * k + params["t1"]
            w_no_c = d * k if c != 0 else d * (k + 1)
            w_sign_c = d * k - c if c != 0 else d * (k - 1)
            mc_options, correct_opt = build_mc_options(
                str(tk),
                [str(w_confused), str(w_used_t1), str(w_no_c), str(w_sign_c), str(tk + d)],
                rng,
                wrap_math=True,
            )
            misconceptions[str(w_confused)] = (
                "Check whether you were given the position n or the term value T_n! To find T_k, substitute n = k; to find which term equals k, set T_n = k and solve for n."
            )
            misconceptions[str(w_used_t1)] = (
                f"Do not use $T_1 = {params['t1']}$ as $c$! First solve ${params['t1']} = {d}(1) + c$ to get $c = {c}$."
            )
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"First determine the general rule $T_n = dn + c$ from Figures 1 to 3 (${params['t1']}; {params['t2']}; {params['t3']}$).",
                    expected_sub_answer_exprs=[params["rule_rhs"]],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=f"Substitute $n = {k}$ into $T_n = {params['rule_rhs']}$ to evaluate $T_{{{k}}}$.",
                    expected_sub_answer_exprs=[str(tk)],
                ),
            ]

        elif task_id in ("lin_pat_solve_for_n", "lin_pat_visual_solve_for_n"):
            d, c, k_pos, tk, dn_rhs = (
                params["d"],
                params["c"],
                params["k_pos"],
                params["tk"],
                params["dn_rhs"],
            )
            w_sub_as_n = d * tk + c
            w_wrong_sign_c = (tk + c) // d if (tk + c) % d == 0 else k_pos + 2
            if w_wrong_sign_c == k_pos:
                w_wrong_sign_c = k_pos + 2
            mc_options, correct_opt = build_mc_options(
                f"n = {k_pos}",
                [f"n = {w_sub_as_n}", f"n = {w_wrong_sign_c}", f"n = {k_pos + 1}", f"n = {k_pos - 1}"],
                rng,
                wrap_math=True,
            )
            misconceptions[str(w_sub_as_n)] = (
                "Check whether you were given the position n or the term value T_n! To find T_k, substitute n = k; to find which term equals k, set T_n = k and solve for n."
            )
            misconceptions[f"n = {k_pos + 1}"] = (
                f"Check your inverse operation when isolating ${d}n = {dn_rhs}$ and dividing by ${d}$."
            )
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"Find $T_n = {params['rule_rhs']}$ and set it equal to ${tk}$: ${tk} = {params['rule_rhs']}$.",
                    expected_sub_answer_exprs=[target_list[0]],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=f"Isolate ${d}n = {dn_rhs}$, then divide both sides by ${d}$ to solve for $n$.",
                    expected_sub_answer_exprs=[f"n = {k_pos}"],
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
        if len(misconceptions) < 2 and expect_integer:
            ans_int = int(target_list[0])
            forbidden = set(target_list) | {
                sub for st in socratic_steps for sub in st.expected_sub_answer_exprs
            }
            for delta in (3, -3, 5, -5, 7):
                cand = str(ans_int + delta)
                if cand not in forbidden and cand not in misconceptions:
                    misconceptions[cand] = "Check both d and c by testing your rule against T_1 and T_2."
                    if len(misconceptions) >= 2:
                        break

        if twin_slot[0] in ("lin_pat_find_tn_positive_d", "lin_pat_find_tn_negative_values", "lin_pat_visual_find_tn"):
            twin_faded = r"$T_n = \square$"
            twin_ans = twin_params["rule_rhs"]
        elif twin_slot[0] in ("lin_pat_evaluate_high_term", "lin_pat_visual_evaluate_term"):
            twin_faded = rf"$T_{{{twin_params['k']}}} = \square$"
            twin_ans = str(twin_params["tk"])
        else:
            twin_faded = r"$n = \square$"
            twin_ans = str(twin_params["k_pos"])

        worked_example = build_worked_example_from_steps(
            rule_summary_sa_latex=_RULE_SUMMARY,
            example_prompt_sa_latex=twin_prompt,
            solution_steps=twin_steps[:-1] if len(twin_steps) > 1 else twin_steps,
            faded_step_prompt_latex=twin_faded,
            faded_step_canonical_answer=twin_ans,
            notebook_title=spec["title"],
            step_labels=_STEP_LABELS_BY_TASK[twin_slot[0]],
            diagram_spec=twin_diagram,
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
            required_ast_form=required_form,
            expect_integer=expect_integer,
            diagram_spec=active_diagram,
        )
