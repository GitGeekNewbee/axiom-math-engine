"""Standalone micro-generator for gr9_pat_003: Geometric and Non-Linear Patterns."""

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
    build_square_dots_spec,
    build_square_tile_grid_spec,
)

NODE_ID = "gr9_pat_003"

_RULE_SUMMARY = (
    "**Geometric & Non-Linear Patterns:**\n"
    "1. **Geometric sequences:** $T_n = a \\cdot r^{n-1}$, where $a = T_1$ and $r = \\dfrac{T_2}{T_1}$. Never multiply $a$ and $r$ into $(ar)^{n-1}$!\n"
    "2. **Solving geometric for $n$:** Divide by $a$ to isolate $r^{n-1}$, match powers of $r$, then solve $n - 1 = k$.\n"
    "3. **Visual figure diagrams:** Count Figures 1 to 3 carefully; use $T_n = dn + c$ for constant differences or $T_n = n^2 \\pm c$ for $n \\times n$ squares.\n"
    "4. **Solving shifted squares for $n$:** Isolate $n^2$ from $n^2 \\pm c = T_n$ and take the positive square root ($n > 0$)."
)

_TIER_SLOTS: dict[int, list[tuple[str, str | None]]] = {
    1: [
        ("geom_find_general_rule", None),
        ("geom_evaluate_term_tk", None),
        ("geom_solve_for_n", None),
    ],
    2: [
        ("figure_table_find_rule", None),
        ("visual_figure_evaluate_term", None),
        ("figure_table_find_figure_number", None),
    ],
    3: [
        ("visual_square_find_rule", None),
        ("shifted_square_solve_for_n", "visual"),
        ("geom_unit_fraction_general_term", None),
        ("shifted_square_find_rule", None),
        ("shifted_square_evaluate_term", "visual"),
        ("shifted_square_solve_for_n", "numeric"),
        ("shifted_square_evaluate_term", "numeric"),
    ],
    4: [
        ("geom_solve_for_n", None),
        ("shifted_square_solve_for_n", "visual"),
        ("visual_square_find_rule", None),
        ("geom_unit_fraction_general_term", None),
        ("figure_table_find_figure_number", None),
        ("shifted_square_evaluate_term", "visual"),
        ("visual_figure_evaluate_term", None),
        ("geom_find_general_rule", None),
        ("figure_table_find_rule", None),
        ("shifted_square_find_rule", None),
        ("geom_evaluate_term_tk", None),
    ],
}

# 13 visual linear patterns with c >= 1 (4 matchstick chains + 9 linear dot arrays)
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

# 8 visual square patterns (4 square tile grids + 4 square dot arrays)
_VISUAL_SQUARE_CATALOG: list[tuple[str, str, str, int]] = [
    (
        f"sq_tiles_{c}",
        (
            "square tile grids"
            if c == 0
            else (
                "square tile grids with an extra tile"
                if c == 1
                else "square tile grids with extra tiles"
            )
        ),
        "square tiles",
        c,
    )
    for c in (0, 1, 2, 3)
] + [
    (
        f"sq_dots_{c}",
        (
            "square dot arrays"
            if c == 0
            else (
                "square dot arrays with an extra dot"
                if c == 1
                else "square dot arrays with extra dots"
            )
        ),
        "dots",
        c,
    )
    for c in (0, 1, 2, 3)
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
    if visual_key.startswith("sq_tiles_"):
        extra = int(visual_key.split("sq_tiles_", 1)[1])
        return build_square_tile_grid_spec(extra_tiles=extra, num_figures=3)
    if visual_key.startswith("sq_dots_"):
        extra = int(visual_key.split("sq_dots_", 1)[1])
        return build_square_dots_spec(extra_dots=extra, num_figures=3)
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


def _format_sq_rule(c: int) -> str:
    if c > 0:
        return f"n^2 + {c}"
    if c < 0:
        return f"n^2 - {-c}"
    return "n^2"


def _sample_task_params(
    task_id: str,
    rng: random.Random,
    *,
    seed: int | None = None,
    sub_variant: str | None = None,
) -> dict[str, Any]:
    if task_id == "geom_find_general_rule":
        valid = [
            (a, r)
            for a in (2, 3, 4, 5, 7)
            for r in (2, 3, 4)
            if (a != 3 or r != 2)
        ]
        a, r = _pick_from_pool(valid, seed, rng, salt=11)
        return {
            "a": a,
            "r": r,
            "t2": a * r,
            "t3": a * (r**2),
            "t4": a * (r**3),
        }

    if task_id == "geom_evaluate_term_tk":
        valid = [
            (a, r, k)
            for a in (2, 3, 4, 5)
            for r in (2, 3)
            for k in (5, 6)
            if (a != 3 or r != 2) and (a * (r ** (k - 1))) <= 1215
        ]
        a, r, k = _pick_from_pool(valid, seed, rng, salt=17)
        r_pow = r ** (k - 1)
        return {
            "a": a,
            "r": r,
            "k": k,
            "k_minus_1": k - 1,
            "t2": a * r,
            "t3": a * (r**2),
            "t4": a * (r**3),
            "r_pow": r_pow,
            "tk": a * r_pow,
        }

    if task_id == "geom_solve_for_n":
        valid = [
            (a, r, n_ans)
            for a in (2, 3, 4, 5, 7)
            for r in (2, 3, 4)
            for n_ans in (4, 5, 6, 7)
            if (a * (r ** (n_ans - 1))) <= 2187
            and not (a == 2 and r == 3 and n_ans == 5)
            and not (a == 3 and r == 2 and n_ans == 6)
        ]
        a, r, n_ans = _pick_from_pool(valid, seed, rng, salt=19)
        r_pow = r ** (n_ans - 1)
        return {
            "a": a,
            "r": r,
            "n_ans": n_ans,
            "n_minus_1": n_ans - 1,
            "t2": a * r,
            "t3": a * (r**2),
            "r_pow": r_pow,
            "tk": a * r_pow,
        }

    if task_id == "figure_table_find_rule":
        vkey, desc, item_plural, d, c = _pick_from_pool(_VISUAL_LINEAR_NZ_C, seed, rng, salt=23)
        rule_rhs = f"{d}n + {c}"
        return {
            "visual_key": vkey,
            "pattern_desc": desc,
            "item_plural": item_plural,
            "d": d,
            "c": c,
            "t1": d + c,
            "t2": 2 * d + c,
            "t3": 3 * d + c,
            "t4": 4 * d + c,
            "rule_rhs": rule_rhs,
        }

    if task_id == "visual_figure_evaluate_term":
        lin_entries = [
            ("linear", vkey, desc, item_plural, d, c, k)
            for vkey, desc, item_plural, d, c in _VISUAL_LINEAR_NZ_C
            for k in (15, 20, 25, 30)
        ]
        sq_entries = [
            ("square", vkey, desc, item_plural, 0, c, k)
            for vkey, desc, item_plural, c in _VISUAL_SQUARE_CATALOG
            for k in (8, 9, 10, 11, 12, 15)
        ]
        kind, vkey, desc, item_plural, d, c, k = _pick_from_pool(
            lin_entries + sq_entries, seed, rng, salt=27
        )
        if kind == "linear":
            t1, t2, t3 = d + c, 2 * d + c, 3 * d + c
            rule_rhs = f"{d}n + {c}"
            tk = d * k + c
        else:
            t1, t2, t3 = 1 + c, 4 + c, 9 + c
            rule_rhs = _format_sq_rule(c)
            tk = k * k + c
        return {
            "mode_kind": kind,
            "visual_key": vkey,
            "pattern_desc": desc,
            "item_plural": item_plural,
            "d": d,
            "c": c,
            "k": k,
            "t1": t1,
            "t2": t2,
            "t3": t3,
            "rule_rhs": rule_rhs,
            "tk": tk,
        }

    if task_id == "figure_table_find_figure_number":
        valid = [
            (vkey, desc, item_plural, d, c, n_ans)
            for vkey, desc, item_plural, d, c in _VISUAL_LINEAR_NZ_C
            for n_ans in range(12, 36)
            if (d != 3 or c != 1 or n_ans != 20)
            and not {"6", "12", "24"}.issubset(
                {str(d + c), str(2 * d + c), str(3 * d + c), str(4 * d + c), str(d * n_ans + c)}
            )
        ]
        vkey, desc, item_plural, d, c, n_ans = _pick_from_pool(valid, seed, rng, salt=29)
        rule_rhs = f"{d}n + {c}"
        return {
            "visual_key": vkey,
            "pattern_desc": desc,
            "item_plural": item_plural,
            "d": d,
            "c": c,
            "n_ans": n_ans,
            "t1": d + c,
            "t2": 2 * d + c,
            "t3": 3 * d + c,
            "t4": 4 * d + c,
            "beads": d * n_ans + c,
            "dn_val": d * n_ans,
            "rule_rhs": rule_rhs,
        }

    if task_id == "shifted_square_find_rule":
        c_pool = [-4, -3, -2, -1, 2, 3, 4, 5, 6]
        c = _pick_from_pool(c_pool, seed, rng, salt=37)
        return {
            "c": c,
            "t1": 1 + c,
            "t2": 4 + c,
            "t3": 9 + c,
            "t4": 16 + c,
            "t5": 25 + c,
            "rule_rhs": _format_sq_rule(c),
        }

    if task_id == "visual_square_find_rule":
        vkey, desc, item_plural, c = _pick_from_pool(_VISUAL_SQUARE_CATALOG, seed, rng, salt=39)
        return {
            "visual_key": vkey,
            "pattern_desc": desc,
            "item_plural": item_plural,
            "c": c,
            "t1": 1 + c,
            "t2": 4 + c,
            "t3": 9 + c,
            "rule_rhs": _format_sq_rule(c),
        }

    if task_id == "shifted_square_evaluate_term":
        mode = sub_variant if sub_variant in ("visual", "numeric") else rng.choice(["visual", "numeric"])
        if mode == "visual":
            valid_v = [
                (vkey, desc, item_plural, c, k)
                for vkey, desc, item_plural, c in _VISUAL_SQUARE_CATALOG
                for k in (9, 10, 11, 12, 14, 15)
            ]
            vkey, desc, item_plural, c, k = _pick_from_pool(valid_v, seed, rng, salt=41)
            return {
                "mode": "visual",
                "visual_key": vkey,
                "pattern_desc": desc,
                "item_plural": item_plural,
                "c": c,
                "k": k,
                "t1": 1 + c,
                "t2": 4 + c,
                "t3": 9 + c,
                "t4": 16 + c,
                "t5": 25 + c,
                "k_sq": k * k,
                "tk": k * k + c,
                "rule_rhs": _format_sq_rule(c),
            }
        valid_n = [
            (c, k)
            for c in (-4, -3, -2, -1, 4, 5)
            for k in (9, 10, 11, 12, 14, 15)
        ]
        c, k = _pick_from_pool(valid_n, seed, rng, salt=42)
        return {
            "mode": "numeric",
            "c": c,
            "k": k,
            "t1": 1 + c,
            "t2": 4 + c,
            "t3": 9 + c,
            "t4": 16 + c,
            "t5": 25 + c,
            "k_sq": k * k,
            "tk": k * k + c,
            "rule_rhs": _format_sq_rule(c),
        }

    if task_id == "shifted_square_solve_for_n":
        mode = sub_variant if sub_variant in ("visual", "numeric") else rng.choice(["visual", "numeric"])
        if mode == "visual":
            valid_v = [
                (vkey, desc, item_plural, c, n_ans)
                for vkey, desc, item_plural, c in _VISUAL_SQUARE_CATALOG
                for n_ans in (7, 8, 9, 10, 11, 12, 13, 14, 15)
                if not (c == 3 and n_ans == 8)
            ]
            vkey, desc, item_plural, c, n_ans = _pick_from_pool(valid_v, seed, rng, salt=45)
            return {
                "mode": "visual",
                "visual_key": vkey,
                "pattern_desc": desc,
                "item_plural": item_plural,
                "c": c,
                "n_ans": n_ans,
                "t1": 1 + c,
                "t2": 4 + c,
                "t3": 9 + c,
                "t4": 16 + c,
                "t5": 25 + c,
                "n_sq": n_ans * n_ans,
                "target_val": n_ans * n_ans + c,
                "rule_rhs": _format_sq_rule(c),
            }
        valid_n = [
            (c, n_ans)
            for c in (-4, -3, -2, -1, 4, 5)
            for n_ans in (7, 8, 9, 10, 11, 12, 13, 14, 15)
        ]
        c, n_ans = _pick_from_pool(valid_n, seed, rng, salt=46)
        return {
            "mode": "numeric",
            "c": c,
            "n_ans": n_ans,
            "t1": 1 + c,
            "t2": 4 + c,
            "t3": 9 + c,
            "t4": 16 + c,
            "t5": 25 + c,
            "n_sq": n_ans * n_ans,
            "target_val": n_ans * n_ans + c,
            "rule_rhs": _format_sq_rule(c),
        }

    if task_id == "geom_unit_fraction_general_term":
        valid = [
            (r_den, k)
            for r_den in (2, 4, 5)
            for k in (1, 2, 3, 5)
            if not (r_den == 2 and k == 3) and not (r_den > 2 and k == 5)
        ]
        r_den, k = _pick_from_pool(valid, seed, rng, salt=43)
        t1 = k * (r_den**3)
        return {
            "r_den": r_den,
            "k": k,
            "t1": t1,
            "t2": t1 // r_den,
            "t3": t1 // (r_den**2),
            "t4": t1 // (r_den**3),
        }

    raise ValueError(f"Unsupported task_id '{task_id}' in {NODE_ID}")


def _clean_render(task: dict[str, Any], params: dict[str, Any]) -> tuple[str, list[str], list[str], list[str] | None]:
    prompt_sa, target_list, steps_sa, ledger = render_spec_templates(task, params)
    task_id = task["task_id"]

    if task_id == "visual_figure_evaluate_term":
        k, tk, rule_rhs = params["k"], params["tk"], params["rule_rhs"]
        if params["mode_kind"] == "linear":
            d, c = params["d"], params["c"]
            steps_sa = [
                f"Count Figures 1 to 3 (${params['t1']}; {params['t2']}; {params['t3']}$) to find $T_n = {rule_rhs}$.",
                f"Substitute $n = {k}$:",
                f"$T_{{{k}}} = {d}({k}) + {c}$",
                f"$T_{{{k}}} = {d * k} + {c}$",
                f"$T_{{{k}}} = {tk}$",
            ]
        else:
            c = params["c"]
            calc_line = f"$T_{{{k}}} = {k}^2 + {c}$" if c > 0 else f"$T_{{{k}}} = {k}^2$"
            eval_line = f"$T_{{{k}}} = {k * k} + {c}$" if c > 0 else f"$T_{{{k}}} = {tk}$"
            steps_sa = [
                f"Count Figures 1 to 3 (${params['t1']}; {params['t2']}; {params['t3']}$) and compare with $n^2$ to find $T_n = {rule_rhs}$.",
                f"Substitute $n = {k}$:",
                calc_line,
                eval_line,
            ]
            if c > 0:
                steps_sa.append(f"$T_{{{k}}} = {tk}$")

    elif task_id == "visual_square_find_rule":
        c, rule_rhs = params["c"], params["rule_rhs"]
        shift_desc = (
            f"Compare Figures 1 to 3 with square numbers ($1; 4; 9$): every figure differs from $n^2$ by ${c}$."
        )
        steps_sa = [
            f"Count Figures 1 to 3: ${params['t1']}; {params['t2']}; {params['t3']}$.",
            shift_desc,
            f"$T_n = {rule_rhs}$",
        ]

    elif task_id == "shifted_square_evaluate_term":
        c, k, k_sq, tk, rule_rhs = (
            params["c"],
            params["k"],
            params["k_sq"],
            params["tk"],
            params["rule_rhs"],
        )
        if params.get("mode") == "visual":
            prompt_sa = (
                f"Study the visual pattern of {params['pattern_desc']} in Figures 1 to 3 "
                f"(Figure 1 has ${params['t1']}$ and Figure 2 has ${params['t2']}$ {params['item_plural']}). "
                f"How many {params['item_plural']} are in Figure ${k}$ ($T_{{{k}}}$)?"
            )
            lead = f"Count Figures 1 to 3 (${params['t1']}; {params['t2']}; {params['t3']}$) to find $T_n = {rule_rhs}$."
        else:
            lead = f"Compare the sequence to $n^2$ ($1; 4; 9; 16; 25$) to find $T_n = {rule_rhs}$."
        if c > 0:
            sub_line = f"$T_{{{k}}} = {k}^2 + {c}$"
            sq_line = f"$T_{{{k}}} = {k_sq} + {c}$"
            steps_sa = [lead, f"Substitute $n = {k}$:", sub_line, sq_line, f"$T_{{{k}}} = {tk}$"]
        elif c < 0:
            sub_line = f"$T_{{{k}}} = {k}^2 - {-c}$"
            sq_line = f"$T_{{{k}}} = {k_sq} - {-c}$"
            steps_sa = [lead, f"Substitute $n = {k}$:", sub_line, sq_line, f"$T_{{{k}}} = {tk}$"]
        else:
            steps_sa = [lead, f"Substitute $n = {k}$:", f"$T_{{{k}}} = {k}^2$", f"$T_{{{k}}} = {tk}$"]

    elif task_id == "shifted_square_solve_for_n":
        c, n_ans, n_sq, target_val, rule_rhs = (
            params["c"],
            params["n_ans"],
            params["n_sq"],
            params["target_val"],
            params["rule_rhs"],
        )
        if params.get("mode") == "visual":
            prompt_sa = (
                f"Study the visual pattern of {params['pattern_desc']} in Figures 1 to 3 "
                f"(Figure 1 has ${params['t1']}$ and Figure 2 has ${params['t2']}$ {params['item_plural']}). "
                f"Which figure number ($n$) has ${target_val}$ {params['item_plural']}?"
            )
            lead = f"Count Figures 1 to 3 (${params['t1']}; {params['t2']}; {params['t3']}$) to find $T_n = {rule_rhs}$."
        else:
            lead = f"Compare the pattern to $n^2$ ($1; 4; 9; 16; 25$) to find $T_n = {rule_rhs}$."
        steps_sa = [
            lead,
            f"Set ${rule_rhs} = {target_val}$ and isolate $n^2$:",
            f"$n^2 = {n_sq}$",
            "Take the positive square root ($n > 0$):",
            f"$n = {n_ans}$",
        ]

    return prompt_sa, target_list, steps_sa, ledger


_STEP_LABELS_BY_TASK: dict[str, list[str]] = {
    "geom_find_general_rule": [
        "Identify first term a",
        "Set up constant ratio r",
        "Evaluate constant ratio r",
    ],
    "geom_evaluate_term_tk": [
        "Write geometric general rule",
        "Substitute position n",
        "Evaluate exponent (n − 1)",
        "Calculate power before multiplying",
    ],
    "geom_solve_for_n": [
        "Write geometric general rule",
        "Set general term equal to value",
        "Divide both sides by a",
        "Rewrite right-hand side as power of r",
        "Match exponents with same base",
        "Solve linear equation for n",
    ],
    "figure_table_find_rule": [
        "Count Figures 1 to 3",
        "Set up constant difference",
        "Evaluate constant difference d",
        "Substitute Figure 1 into rule",
        "Form equation for c",
        "Solve for constant c",
    ],
    "visual_figure_evaluate_term": [
        "Count Figures 1 to 3 and find rule",
        "Substitute figure number n",
        "Set up term calculation",
        "Evaluate before adding constant c",
    ],
    "figure_table_find_figure_number": [
        "Count Figures 1 to 3 and find rule",
        "Set rule equal to given total",
        "Isolate the n-term",
    ],
    "shifted_square_find_rule": [
        "Compare terms with square numbers n²",
        "Identify constant shift from n²",
    ],
    "visual_square_find_rule": [
        "Count Figures 1 to 3",
        "Compare figures with n × n squares",
    ],
    "shifted_square_evaluate_term": [
        "Identify shifted-square rule",
        "Substitute position n",
        "Set up square calculation",
        "Evaluate n² before shifting by c",
    ],
    "shifted_square_solve_for_n": [
        "Identify shifted-square rule",
        "Set rule equal to target value",
        "Isolate n²",
        "Take positive square root",
    ],
    "geom_unit_fraction_general_term": [
        "Identify first term a",
        "Set up constant ratio r",
        "Simplify unit-fraction ratio r",
    ],
}


@register_node_generator(NODE_ID)
class GeometricNonlinearPatternsGenerator(QuestionGenerator):
    """Atomic micro-generator for gr9_pat_003 matching blueprints/gr9_pat_003/spec.json."""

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

        # Concept-aligned anti-spoiler worked example: same task_id & sub_variant, distinct numbers & diagram
        twin_slot = (task_id, sub_variant)
        twin_task = task
        twin_params = params
        twin_prompt = prompt_sa
        twin_target = target_list
        twin_steps = steps_sa
        for retry in range(60):
            cand_params = _sample_task_params(
                task_id,
                make_rng(NODE_ID, cognitive_level, seed, salt=751 + retry),
                seed=(seed + 23 + retry) if seed is not None else None,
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
                and cand_target[0] != target_list[0]
            ):
                twin_params = cand_params
                twin_prompt = cand_prompt
                twin_target = cand_target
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

        if task_id == "geom_find_general_rule":
            a, r = params["a"], params["r"]
            disp_correct = rf"{a} \cdot {r}^{{n - 1}}"
            d_mul_ar = rf"{a * r}^{{n - 1}}"
            d_exp_n = rf"{a} \cdot {r}^{{n}}"
            d_swap = rf"{r} \cdot {a}^{{n - 1}}" if a != r else rf"{a} \cdot {r}^{{n + 1}}"
            d_lin = f"{params['t2'] - a}n + {2 * a - params['t2']}"
            mc_options, correct_opt = build_mc_options(
                disp_correct, [d_mul_ar, d_exp_n, d_swap, d_lin], rng, wrap_math=True
            )
            misconceptions[f"({a * r})^(n - 1)"] = (
                "Do not multiply a and r together! By BODMAS, the exponent (n - 1) applies only to r: T_n = a . r^(n-1)."
            )
            misconceptions[f"{a} * {r}^n"] = (
                "Check your exponent when n = 1! Because T_1 = a = a . r^0, the exponent on r must be (n - 1), not n."
            )
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"Identify the first term $a = {a}$ and calculate the constant ratio $r = \\dfrac{{{params['t2']}}}{{{a}}}$.",
                    expected_sub_answer_exprs=[str(r)],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=f"Substitute $a = {a}$ and $r = {r}$ into $T_n = a \\cdot r^{{n - 1}}$ without multiplying $a$ and $r$ together.",
                    expected_sub_answer_exprs=[target_list[0]],
                ),
            ]

        elif task_id == "geom_evaluate_term_tk":
            required_form = RequiredASTForm.STANDARD_DECIMAL_OR_INT
            expect_integer = True
            a, r, k, tk = params["a"], params["r"], params["k"], params["tk"]
            w_mul_ar = (a * r) ** (k - 1)
            w_exp_k = a * (r**k)
            w_lin = a + (k - 1) * (params["t2"] - a)
            mc_options, correct_opt = build_mc_options(
                str(tk), [str(w_mul_ar), str(w_exp_k), str(w_lin), str(tk // r)], rng, wrap_math=True
            )
            misconceptions[str(w_mul_ar)] = (
                "Do not multiply a and r together! By BODMAS, the exponent (n - 1) applies only to r: T_n = a . r^(n-1)."
            )
            misconceptions[str(w_exp_k)] = (
                "Check your exponent when n = 1! Because T_1 = a = a . r^0, the exponent on r must be (n - 1), not n."
            )
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"Use $T_n = {a} \\cdot {r}^{{n - 1}}$ and substitute $n = {k}$. What is ${r}^{{{k - 1}}}$?",
                    expected_sub_answer_exprs=[str(params["r_pow"])],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=f"Now multiply ${a} \\times {params['r_pow']}$ to find $T_{{{k}}}$.",
                    expected_sub_answer_exprs=[str(tk)],
                ),
            ]

        elif task_id == "geom_solve_for_n":
            required_form = RequiredASTForm.STANDARD_DECIMAL_OR_INT
            expect_integer = True
            a, r, n_ans, n_m1, r_pow, tk = (
                params["a"],
                params["r"],
                params["n_ans"],
                params["n_minus_1"],
                params["r_pow"],
                params["tk"],
            )
            w_forgot_plus_1 = n_m1
            w_plus_1 = n_ans + 1
            w_minus_2 = max(1, n_ans - 2)
            mc_options, correct_opt = build_mc_options(
                str(n_ans),
                [str(w_forgot_plus_1), str(w_plus_1), str(w_minus_2), str(n_ans + 2)],
                rng,
                wrap_math=True,
            )
            misconceptions[str(w_forgot_plus_1)] = (
                f"Careful! The exponent is $(n - 1)$, not $n$. After finding $n - 1 = {n_m1}$, remember to add $1$ to solve for $n$."
            )
            misconceptions[str(w_plus_1)] = (
                f"Recheck which power of ${r}$ equals ${r_pow}$, set $n - 1$ equal to that exponent, and add $1$ to find $n$."
            )
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"Divide ${tk}$ by $a = {a}$ to isolate ${r}^{{n - 1}}$. What is $\\dfrac{{{tk}}}{{{a}}}$?",
                    expected_sub_answer_exprs=[str(r_pow)],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=f"Write ${r_pow} = {r}^{{{n_m1}}}$, equate $n - 1 = {n_m1}$, and solve for $n$.",
                    expected_sub_answer_exprs=[str(n_ans)],
                ),
            ]

        elif task_id == "figure_table_find_rule":
            required_form = RequiredASTForm.EXPANDED_POLYNOMIAL
            d, c, t1, rule_rhs = params["d"], params["c"], params["t1"], params["rule_rhs"]
            w_t1 = f"{d}n + {t1}"
            w_no_c = f"{d}n"
            w_flip = f"{d}n - {c}"
            mc_options, correct_opt = build_mc_options(
                rule_rhs, [w_t1, w_no_c, w_flip, f"{d + 1}n + {c}"], rng, wrap_math=True
            )
            misconceptions[f"{d}*n + {t1}"] = (
                f"Do not put $T_1 = {t1}$ directly as $c$! Solve ${t1} = {d}(1) + c$ to get $c = {c}$."
            )
            misconceptions[f"{d}*n"] = (
                f"Check $n = 1$: ${d}(1) = {d} \\neq {t1}$, so remember to include the adjustment constant $c = {c}$."
            )
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"Find the constant difference in {params['item_plural']} per figure: $d = {params['t2']} - {t1}$.",
                    expected_sub_answer_exprs=[str(d)],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=f"Solve ${t1} = {d}(1) + c$ for $c$, then write $T_n = dn + c$.",
                    expected_sub_answer_exprs=[rule_rhs],
                ),
            ]

        elif task_id == "visual_figure_evaluate_term":
            required_form = RequiredASTForm.STANDARD_DECIMAL_OR_INT
            expect_integer = True
            k, tk, c, rule_rhs = params["k"], params["tk"], params["c"], params["rule_rhs"]
            if params["mode_kind"] == "linear":
                d = params["d"]
                w_used_t1 = d * k + params["t1"]
                w_no_c = d * k
                w_off = tk + d
                mc_options, correct_opt = build_mc_options(
                    str(tk),
                    [str(w_used_t1), str(w_no_c), str(w_off), str(tk - d), str(tk + 1), str(tk - 1)],
                    rng,
                    wrap_math=True,
                )
                misconceptions[str(w_used_t1)] = (
                    f"Do not use $T_1 = {params['t1']}$ as $c$! Solve ${params['t1']} = {d}(1) + c$ to get $c = {c}$ first."
                )
                misconceptions[str(w_no_c)] = (
                    f"Remember to add the fixed starting constant $c = {c}$ after multiplying ${d} \\times {k}$."
                )
            else:
                w_lin = 3 * k + (params["t1"] - 3)
                w_no_c = k * k if c != 0 else k * (k + 1)
                w_double = 2 * k + c
                mc_options, correct_opt = build_mc_options(
                    str(tk),
                    [str(w_lin), str(w_no_c), str(w_double), str(tk + 2), str(tk - 2), str(tk + 1)],
                    rng,
                    wrap_math=True,
                )
                misconceptions[str(w_lin)] = (
                    "The differences between Figures 1 to 3 are growing ($+3; +5$), so this is a square pattern ($n^2$), not a linear pattern."
                )
                misconceptions[str(w_double)] = (
                    f"Square $n = {k}$ (${k}^2 = {k * k}$) rather than multiplying ${k}$ by $2$."
                )
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"Count Figures 1 to 3 (${params['t1']}; {params['t2']}; {params['t3']}$) and determine the rule $T_n$.",
                    expected_sub_answer_exprs=[rule_rhs],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=f"Substitute $n = {k}$ into $T_n = {rule_rhs}$ to find Figure ${k}$.",
                    expected_sub_answer_exprs=[str(tk)],
                ),
            ]

        elif task_id == "figure_table_find_figure_number":
            required_form = RequiredASTForm.STANDARD_DECIMAL_OR_INT
            expect_integer = True
            d, c, n_ans, beads = params["d"], params["c"], params["n_ans"], params["beads"]
            w_sub = d * beads + c
            w_off1 = n_ans + 1
            w_off2 = n_ans - 1
            mc_options, correct_opt = build_mc_options(
                str(n_ans), [str(w_sub), str(w_off1), str(w_off2), str(n_ans + 2)], rng, wrap_math=True
            )
            misconceptions[str(w_sub)] = (
                f"${beads}$ is the number of {params['item_plural']} ($T_n$), not the figure number ($n$). Set ${beads} = {params['rule_rhs']}$ and solve for $n$."
            )
            misconceptions[str(w_off1)] = (
                f"Almost there — recheck your division step when solving ${d}n = {params['dn_val']}$ for $n$."
            )
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"Find the rule $T_n = {params['rule_rhs']}$ and isolate ${d}n$ when $T_n = {beads}$. What does ${d}n$ equal?",
                    expected_sub_answer_exprs=[str(params["dn_val"])],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=f"Divide ${params['dn_val']}$ by ${d}$ to find the figure number $n$.",
                    expected_sub_answer_exprs=[str(n_ans)],
                ),
            ]

        elif task_id in ("shifted_square_find_rule", "visual_square_find_rule"):
            required_form = RequiredASTForm.EXPANDED_POLYNOMIAL
            c, rule_rhs = params["c"], params["rule_rhs"]
            w_lin = f"3n + {c - 2}" if c - 2 > 0 else (f"3n - {2 - c}" if c - 2 < 0 else "3n")
            w_flip = f"n^2 - {c}" if c > 0 else (f"n^2 + {-c}" if c < 0 else "n^2 + 1")
            w_2n = f"2n + {c}" if c > 0 else (f"2n - {-c}" if c < 0 else "2n")
            w_alt = "n^2" if c != 0 else "n^2 - 1"
            mc_options, correct_opt = build_mc_options(
                rule_rhs, [w_lin, w_flip, w_2n, w_alt], rng, wrap_math=True
            )
            misconceptions[w_lin.replace("3n", "3*n")] = (
                "The first differences ($3; 5; 7$) are not constant, so this pattern is non-linear. Compare each term to $n^2$ ($1; 4; 9; 16; 25$)."
            )
            misconceptions[w_flip] = (
                f"Check the shift at $n = 1$: $1^2 + ({c}) = {params['t1']}$."
            )
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"Compare each term to the square numbers $1; 4; 9; 16; 25$. What constant is added to $1$ to get ${params['t1']}$?",
                    expected_sub_answer_exprs=[str(c)],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex="Combine $n^2$ with that constant shift to write the general term $T_n$.",
                    expected_sub_answer_exprs=[rule_rhs],
                ),
            ]

        elif task_id == "shifted_square_evaluate_term":
            required_form = RequiredASTForm.STANDARD_DECIMAL_OR_INT
            expect_integer = True
            c, k, k_sq, tk, rule_rhs = (
                params["c"],
                params["k"],
                params["k_sq"],
                params["tk"],
                params["rule_rhs"],
            )
            w_no_c = k_sq if c != 0 else k_sq + 1
            w_flip_c = k_sq - c if c != 0 else k_sq - 1
            w_2k = 2 * k + c
            mc_options, correct_opt = build_mc_options(
                str(tk), [str(w_no_c), str(w_flip_c), str(w_2k), str(tk + 2)], rng, wrap_math=True
            )
            misconceptions[str(w_2k)] = (
                f"Remember $n^2$ means $n \\times n$, not $2n$: calculate ${k}^2 = {k_sq}$ before applying the shift ${c}$."
            )
            if c != 0:
                misconceptions[str(w_flip_c)] = (
                    f"Check the sign of the shift in $T_n = {rule_rhs}$: apply ${c}$ to ${k}^2 = {k_sq}$."
                )
            else:
                misconceptions[str(w_no_c)] = (
                    f"Recheck ${k}^2 = {k} \\times {k} = {k_sq}$."
                )
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"First identify the general rule $T_n = {rule_rhs}$. What is ${k}^2$?",
                    expected_sub_answer_exprs=[str(k_sq)],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=f"Now apply the constant shift (${c}$) to ${k_sq}$ to get $T_{{{k}}}$.",
                    expected_sub_answer_exprs=[str(tk)],
                ),
            ]

        elif task_id == "shifted_square_solve_for_n":
            required_form = RequiredASTForm.STANDARD_DECIMAL_OR_INT
            expect_integer = True
            c, n_ans, n_sq, target_val, rule_rhs = (
                params["c"],
                params["n_ans"],
                params["n_sq"],
                params["target_val"],
                params["rule_rhs"],
            )
            w_forgot_sqrt = n_sq
            w_half = n_sq // 2
            w_off1 = n_ans + 1
            w_off2 = n_ans - 1
            mc_options, correct_opt = build_mc_options(
                str(n_ans),
                [str(w_forgot_sqrt), str(w_half), str(w_off1), str(w_off2)],
                rng,
                wrap_math=True,
            )
            misconceptions[str(w_forgot_sqrt)] = (
                f"You found $n^2 = {n_sq}$, not $n$! Take the positive square root: $n = \\sqrt{{{n_sq}}} = {n_ans}$."
            )
            misconceptions[str(w_half)] = (
                f"To undo squaring ($n^2 = {n_sq}$), take the square root rather than dividing by $2$."
            )
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"Using $T_n = {rule_rhs}$, set ${rule_rhs} = {target_val}$ and isolate $n^2$. What does $n^2$ equal?",
                    expected_sub_answer_exprs=[str(n_sq)],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=f"Take the positive square root of ${n_sq}$ to find $n$.",
                    expected_sub_answer_exprs=[str(n_ans)],
                ),
            ]

        elif task_id == "geom_unit_fraction_general_term":
            t1, r_den = params["t1"], params["r_den"]
            disp_correct = rf"{t1} \cdot \left(\dfrac{{1}}{{{r_den}}}\right)^{{n - 1}}"
            d_exp_n = rf"{t1} \cdot \left(\dfrac{{1}}{{{r_den}}}\right)^{{n}}"
            d_int_r = rf"{t1} \cdot {r_den}^{{n - 1}}"
            d_mul = rf"\left(\dfrac{{{t1}}}{{{r_den}}}\right)^{{n - 1}}"
            mc_options, correct_opt = build_mc_options(
                disp_correct, [d_exp_n, d_int_r, d_mul], rng, wrap_math=True
            )
            misconceptions[f"{t1} * (1/{r_den})^n"] = (
                "Check your exponent when n = 1! Because T_1 = a = a . r^0, the exponent on r must be (n - 1), not n."
            )
            misconceptions[f"{t1} * {r_den}^(n - 1)"] = (
                f"The terms are shrinking, so the constant ratio is a fraction $r = \\dfrac{{1}}{{{r_den}}}$, not ${r_den}$."
            )
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"Identify $a = {t1}$ and simplify the constant ratio $r = \\dfrac{{{params['t2']}}}{{{t1}}}$.",
                    expected_sub_answer_exprs=[f"1/{r_den}"],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=f"Write $T_n = a \\cdot r^{{n - 1}}$ using $a = {t1}$ and $r = \\dfrac{{1}}{{{r_den}}}$.",
                    expected_sub_answer_exprs=[target_list[0]],
                ),
            ]
        else:
            raise ValueError(f"Unhandled task_id '{task_id}'")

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
                    misconceptions[cand] = "Verify your rule against the first two terms before computing the final answer."
                    if len(misconceptions) >= 2:
                        break

        if twin_slot[0] in ("geom_evaluate_term_tk", "visual_figure_evaluate_term", "shifted_square_evaluate_term"):
            twin_faded = rf"$T_{{{twin_params['k']}}} = \square$"
        elif twin_slot[0] in ("figure_table_find_figure_number", "geom_solve_for_n", "shifted_square_solve_for_n"):
            twin_faded = r"$n = \square$"
        else:
            twin_faded = r"$T_n = \square$"

        we_solution_steps = (
            twin_steps
            if twin_slot[0] == "visual_square_find_rule"
            else (twin_steps[:-1] if len(twin_steps) > 1 else twin_steps)
        )
        worked_example = build_worked_example_from_steps(
            rule_summary_sa_latex=_RULE_SUMMARY,
            example_prompt_sa_latex=twin_prompt,
            solution_steps=we_solution_steps,
            faded_step_prompt_latex=twin_faded,
            faded_step_canonical_answer=twin_target[0],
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
