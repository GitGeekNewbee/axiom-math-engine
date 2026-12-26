"""Standalone micro-generator for gr9_pat_001: Extending and Classifying Number Patterns."""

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
    build_geometric_dots_spec,
    build_linear_dots_spec,
    build_matchstick_hexagons_spec,
    build_matchstick_houses_spec,
    build_matchstick_squares_spec,
    build_matchstick_triangles_spec,
    build_square_dots_spec,
    build_square_tile_grid_spec,
    build_triangular_dots_spec,
)

NODE_ID = "gr9_pat_001"

_RULE_SUMMARY = (
    "**Extending & Classifying Number Patterns:**\n"
    "1. For **visual patterns** (matchsticks, tiles, or dots), count Figures 1 to 3 carefully to write the sequence $T_1; T_2; T_3$.\n"
    "2. Test for a **constant difference** first: check $d = T_2 - T_1$ and $T_3 - T_2$. If equal, add $d$ to the last term.\n"
    "3. If differences are not equal, test for a **constant ratio**: check $r = \\dfrac{T_2}{T_1}$ and $\\dfrac{T_3}{T_2}$. If equal, multiply by $r$.\n"
    "4. If neither is constant, look for **triangular/square dot or tile growth**, **increasing first differences**, or **Fibonacci-style** sums."
)

_LESSON_FORBIDDEN_SEQS: frozenset[str] = frozenset(
    {
        "4; 9; 14; 19",
        "-5; -8; -11; -14",
        "2; 6; 18; 54",
        "81; 27; 9; 3",
        "2; 5; 7; 12; 19",
        "2; 6; 12; 20; 30",
    }
)

# KP 2 index 1 (seed=2) MUST remain pat_classify_sequence_mcq for AX-019 faded_step_choices tests.
_TIER_SLOTS: dict[int, list[tuple[str, str | None]]] = {
    1: [
        ("pat_extend_linear", "pos_d"),
        ("pat_visual_extend_linear", None),
        ("pat_extend_linear", "neg_d"),
        ("pat_visual_extend_linear", None),
    ],
    2: [
        ("pat_extend_geometric", "int_ratio"),
        ("pat_classify_sequence_mcq", "Constant difference"),
        ("pat_visual_classify_mcq", None),
        ("pat_extend_geometric", "unit_frac_ratio"),
        ("pat_classify_sequence_mcq", "Constant ratio"),
        ("pat_classify_sequence_mcq", "Neither"),
    ],
    3: [
        ("pat_visual_extend_nonlinear", None),
        ("pat_extend_increasing_difference", None),
        ("pat_visual_extend_nonlinear", None),
        ("pat_extend_fibonacci_style", None),
    ],
    4: [
        ("pat_visual_extend_nonlinear", None),
        ("pat_extend_geometric", "unit_frac_ratio"),
        ("pat_visual_classify_mcq", None),
        ("pat_extend_increasing_difference", None),
        ("pat_classify_sequence_mcq", "Neither"),
        ("pat_visual_extend_linear", None),
        ("pat_extend_linear", "neg_d"),
        ("pat_classify_sequence_mcq", "Constant ratio"),
        ("pat_extend_fibonacci_style", None),
        ("pat_classify_sequence_mcq", "Constant difference"),
    ],
}

_MCQ_CHOICES: list[str] = [
    "Constant difference",
    "Constant ratio",
    "Neither",
    "Both constant difference and constant ratio",
]

# 16 visual linear families (4 matchstick chains + 12 structured linear dot arrays)
_VISUAL_LINEAR_CATALOG: list[tuple[str, str, str, int, int]] = [
    ("match_tri", "joined triangles made of matchsticks", "matchsticks", 2, 1),
    ("match_sq", "joined squares made of matchsticks", "matchsticks", 3, 1),
    ("match_house", "joined houses made of matchsticks", "matchsticks", 4, 1),
    ("match_hex", "joined hexagons made of matchsticks", "matchsticks", 5, 1),
] + [
    (f"dots_d{d}_c{c}", "dot arrays", "dots", d, c)
    for d in (2, 3, 4)
    for c in (0, 1, 2, 3)
]

# 4 visual geometric dot families (doubling / tripling; spoiler-free description for classification)
_VISUAL_GEOM_CATALOG: list[tuple[str, str, str, int, int]] = [
    ("geom_dots_a1_r2", "growing dot groups", "dots", 1, 2),
    ("geom_dots_a2_r2", "growing dot groups", "dots", 2, 2),
    ("geom_dots_a3_r2", "growing dot groups", "dots", 3, 2),
    ("geom_dots_a1_r3", "growing dot groups", "dots", 1, 3),
]

# 9 visual non-linear families (triangular dots + 4 square tile grids + 4 square dot arrays)
_VISUAL_NONLINEAR_CATALOG: list[tuple[str, str, str, int]] = [
    ("tri_dots", "triangular dot pattern", "dots", 0),
] + [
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

_STEP_LABELS_BY_TASK: dict[str, list[str]] = {
    "pat_extend_linear": [
        "Set up constant difference",
        "Substitute first two terms",
        "Evaluate constant difference d",
        "Prepare next term calculation",
        "Add d to fourth term",
    ],
    "pat_visual_extend_linear": [
        "Count items in Figures 1 to 3",
        "Set up constant difference",
        "Evaluate constant difference d",
        "Prepare Figure 4 calculation",
        "Add d to Figure 3",
    ],
    "pat_extend_geometric": [
        "Set up constant ratio",
        "Substitute first two terms",
        "Evaluate constant ratio r",
        "Prepare next term calculation",
        "Multiply fourth term by r",
    ],
    "pat_classify_sequence_mcq": [
        "Test consecutive differences and ratios",
    ],
    "pat_visual_classify_mcq": [
        "Count Figures 1 to 3 and test differences",
    ],
    "pat_visual_extend_nonlinear": [
        "Count items in Figures 1 to 3",
        "Identify growing first differences",
        "Add next increase to Figure 3",
    ],
    "pat_extend_increasing_difference": [
        "Examine growing first differences",
        "Determine next difference",
        "Add next difference to fourth term",
    ],
    "pat_extend_fibonacci_style": [
        "Identify sum of previous two terms",
        "Add fourth and fifth terms",
    ],
}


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
    if visual_key == "tri_dots":
        return build_triangular_dots_spec(num_figures=3)
    if visual_key.startswith("sq_tiles_"):
        extra = int(visual_key.split("sq_tiles_", 1)[1])
        return build_square_tile_grid_spec(extra_tiles=extra, num_figures=3)
    if visual_key.startswith("sq_dots_"):
        extra = int(visual_key.split("sq_dots_", 1)[1])
        return build_square_dots_spec(extra_dots=extra, num_figures=3)
    if visual_key.startswith("geom_dots_a"):
        _, rest = visual_key.split("geom_dots_a", 1)
        a_str, r_str = rest.split("_r", 1)
        return build_geometric_dots_spec(a=int(a_str), r=int(r_str), num_figures=3)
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


def _sample_classify_sequence(seq_type: str, seed: int | None, rng: random.Random) -> dict[str, Any]:
    """Dynamically generate varied linear, geometric, and non-linear (square/Fibonacci) sequences."""
    if seq_type == "Constant difference":
        pool = [
            (t1, d)
            for t1 in range(-10, 16)
            for d in (-8, -7, -6, -5, -4, -3, -2, 2, 3, 4, 5, 6, 7, 8, 9)
            if f"{t1}; {t1 + d}; {t1 + 2 * d}; {t1 + 3 * d}" not in _LESSON_FORBIDDEN_SEQS
        ]
        t1, d = _pick_from_pool(pool, seed, rng, salt=101)
        terms = [t1 + i * d for i in range(4)]
        seq_str = "; ".join(str(x) for x in terms)
        d_sign = f"+{d}" if d > 0 else str(d)
        reason = f"Consecutive differences are all equal: $d = {d_sign}$."
        return {
            "seq_type": seq_type,
            "seq_str": seq_str,
            "t1": terms[0],
            "t2": terms[1],
            "t3": terms[2],
            "t4": terms[3],
            "reason_step": reason,
        }

    if seq_type == "Constant ratio":
        int_pool = [
            ("int", a, r)
            for a in (1, 2, 3, 4, 5, 6, 7)
            for r in (2, 3, 4, 5)
            if a * (r**3) <= 625
            and f"{a}; {a * r}; {a * r * r}; {a * r * r * r}" not in _LESSON_FORBIDDEN_SEQS
        ]
        frac_pool = [
            ("frac", k * (den**3), den)
            for den in (2, 3, 4)
            for k in (1, 2, 3, 4)
            if k * (den**3) <= 256
            and f"{k * (den**3)}; {k * (den**2)}; {k * den}; {k}" not in _LESSON_FORBIDDEN_SEQS
        ]
        mode, first, param = _pick_from_pool(int_pool + frac_pool, seed, rng, salt=202)
        if mode == "int":
            terms = [first * (param**i) for i in range(4)]
            r_tex = str(param)
        else:
            terms = [first // (param**i) for i in range(4)]
            r_tex = rf"\dfrac{{1}}{{{param}}}"
        seq_str = "; ".join(str(x) for x in terms)
        reason = f"Consecutive ratios are all equal: $r = {r_tex}$."
        return {
            "seq_type": seq_type,
            "seq_str": seq_str,
            "t1": terms[0],
            "t2": terms[1],
            "t3": terms[2],
            "t4": terms[3],
            "reason_step": reason,
        }

    neither_pool: list[tuple[str, list[int], str]] = []
    for c in range(-3, 12):
        terms = [n * n + c for n in (1, 2, 3, 4)]
        s_str = "; ".join(str(x) for x in terms)
        if s_str not in _LESSON_FORBIDDEN_SEQS and terms[0] != 0:
            neither_pool.append(("square", terms, "differences grow ($3; 5; 7$) and ratios are not equal"))
    for a in range(1, 7):
        for b in range(2, 9):
            if a == b:
                continue
            terms = [a, b, a + b, a + 2 * b]
            d1, d2, d3 = terms[1] - terms[0], terms[2] - terms[1], terms[3] - terms[2]
            if not (d1 == d2 == d3) and terms[1] * terms[1] != terms[0] * terms[2]:
                s_str = "; ".join(str(x) for x in terms)
                if s_str not in _LESSON_FORBIDDEN_SEQS:
                    neither_pool.append(
                        ("fib", terms, f"differences are ${d1}; {d2}; {d3}$ (not constant) and ratios differ")
                    )
    for t1 in range(1, 8):
        for d1 in (2, 3, 4):
            for inc in (2, 3):
                t2 = t1 + d1
                t3 = t2 + d1 + inc
                t4 = t3 + d1 + 2 * inc
                terms = [t1, t2, t3, t4]
                if t2 * t2 != t1 * t3:
                    s_str = "; ".join(str(x) for x in terms)
                    if s_str not in _LESSON_FORBIDDEN_SEQS:
                        neither_pool.append(
                            (
                                "inc",
                                terms,
                                f"differences are ${d1}; {d1 + inc}; {d1 + 2 * inc}$ (growing) and ratios differ",
                            )
                        )

    _, terms, why = _pick_from_pool(neither_pool, seed, rng, salt=303)
    seq_str = "; ".join(str(x) for x in terms)
    return {
        "seq_type": "Neither",
        "seq_str": seq_str,
        "t1": terms[0],
        "t2": terms[1],
        "t3": terms[2],
        "t4": terms[3],
        "reason_step": f"Check differences and ratios: {why}.",
    }


def _sample_task_params(
    task_id: str,
    rng: random.Random,
    *,
    seed: int | None = None,
    sub_variant: str | None = None,
) -> dict[str, Any]:
    if task_id == "pat_extend_linear":
        d_pool = (2, 3, 4, 6, 7, 8) if sub_variant == "pos_d" else (
            (-7, -6, -4, -3, -2) if sub_variant == "neg_d" else (-7, -6, -4, -3, -2, 2, 3, 4, 6, 7, 8)
        )
        valid = [
            (t1, d)
            for t1 in range(-12, 16)
            for d in d_pool
            if (t1 != 4 or d != 5)
            and (t1 != -5 or d != -3)
            and f"{t1}; {t1 + d}; {t1 + 2 * d}; {t1 + 3 * d}" not in _LESSON_FORBIDDEN_SEQS
        ]
        t1, d = _pick_from_pool(valid, seed, rng, salt=11 if sub_variant == "pos_d" else 13)
        return {
            "t1": t1,
            "d": d,
            "t2": t1 + d,
            "t3": t1 + 2 * d,
            "t4": t1 + 3 * d,
            "t5": t1 + 4 * d,
        }

    if task_id == "pat_visual_extend_linear":
        vkey, desc, item_plural, d, c = _pick_from_pool(_VISUAL_LINEAR_CATALOG, seed, rng, salt=17)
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
        }

    if task_id == "pat_extend_geometric":
        variant = sub_variant if sub_variant in ("int_ratio", "unit_frac_ratio") else rng.choice(
            ["int_ratio", "unit_frac_ratio"]
        )
        if variant == "int_ratio":
            valid_int = [
                (a_int, r_int)
                for a_int in (2, 3, 4, 5, 6, 7)
                for r_int in (2, 3, 4)
                if (a_int != 2 or r_int != 3) and a_int * (r_int**4) <= 1536
            ]
            a_int, r_int = _pick_from_pool(valid_int, seed, rng, salt=21)
            t1 = a_int
            t2, t3, t4, t5 = t1 * r_int, t1 * (r_int**2), t1 * (r_int**3), t1 * (r_int**4)
            return {
                "variant": "int_ratio",
                "a_int": a_int,
                "r_int": r_int,
                "r_den": 2,
                "k": 1,
                "t1": t1,
                "t2": t2,
                "t3": t3,
                "t4": t4,
                "t5": t5,
                "r_latex": str(r_int),
            }
        valid_frac = [
            (r_den, k)
            for r_den in (2, 3, 4)
            for k in (1, 2, 3, 4, 5)
            if (k * (r_den**4) != 81 or r_den != 3) and k * (r_den**4) <= 512
        ]
        r_den, k = _pick_from_pool(valid_frac, seed, rng, salt=23)
        t1 = k * (r_den**4)
        t2, t3, t4, t5 = t1 // r_den, t1 // (r_den**2), t1 // (r_den**3), t1 // (r_den**4)
        return {
            "variant": "unit_frac_ratio",
            "a_int": 2,
            "r_int": 2,
            "r_den": r_den,
            "k": k,
            "t1": t1,
            "t2": t2,
            "t3": t3,
            "t4": t4,
            "t5": t5,
            "r_latex": rf"\dfrac{{1}}{{{r_den}}}",
        }

    if task_id == "pat_classify_sequence_mcq":
        seq_type = (
            sub_variant
            if sub_variant in ("Constant difference", "Constant ratio", "Neither")
            else rng.choice(["Constant difference", "Constant ratio", "Neither"])
        )
        return _sample_classify_sequence(seq_type, seed, rng)

    if task_id == "pat_visual_classify_mcq":
        lin_items: list[tuple[str, str, str, str, int, int, int, str]] = []
        for vkey, desc, item_plural, d, c in _VISUAL_LINEAR_CATALOG:
            t1, t2, t3 = d + c, 2 * d + c, 3 * d + c
            reason = (
                f"Count Figures 1 to 3 ($T_1 = {t1}$; $T_2 = {t2}$; $T_3 = {t3}$): "
                f"consecutive differences are equal ($d = +{d}$)."
            )
            lin_items.append(
                (vkey, desc, item_plural, "Constant difference", t1, t2, t3, reason)
            )
        geom_items: list[tuple[str, str, str, str, int, int, int, str]] = []
        for vkey, desc, item_plural, a_val, r_val in _VISUAL_GEOM_CATALOG:
            t1, t2, t3 = a_val, a_val * r_val, a_val * r_val * r_val
            reason = (
                f"Count Figures 1 to 3 (${t1}; {t2}; {t3}$): "
                f"consecutive ratios are equal ($r = {r_val}$)."
            )
            geom_items.append(
                (vkey, desc, item_plural, "Constant ratio", t1, t2, t3, reason)
            )
        neither_items: list[tuple[str, str, str, str, int, int, int, str]] = []
        for vkey, desc, item_plural, extra in _VISUAL_NONLINEAR_CATALOG:
            if vkey == "tri_dots":
                t1, t2, t3 = 1, 3, 6
                reason = (
                    "Count Figures 1 to 3 ($1; 3; 6$): differences grow ($+2; +3$) "
                    "and ratios ($3$ vs $2$) are not equal."
                )
            else:
                t1, t2, t3 = 1 + extra, 4 + extra, 9 + extra
                reason = (
                    f"Count Figures 1 to 3 (${t1}; {t2}; {t3}$): differences grow ($+3; +5$) "
                    f"and ratios are not equal."
                )
            neither_items.append(
                (vkey, desc, item_plural, "Neither", t1, t2, t3, reason)
            )
        # Balance all 3 classification types so active, worked_example, and twin_example
        # always find distinct answers within pat_visual_classify_mcq.
        type_buckets = (lin_items, geom_items, neither_items)
        if seed is None:
            bucket = rng.choice(type_buckets)
            vkey, desc, item_plural, seq_type, t1, t2, t3, reason = rng.choice(bucket)
        else:
            bucket_idx = ((seed - 1) // 3 + (seed - 1)) % 3
            bucket = type_buckets[bucket_idx]
            vkey, desc, item_plural, seq_type, t1, t2, t3, reason = _pick_from_pool(
                bucket, seed, rng, salt=29 + bucket_idx
            )
        return {
            "visual_key": vkey,
            "pattern_desc": desc,
            "item_plural": item_plural,
            "seq_type": seq_type,
            "t1": t1,
            "t2": t2,
            "t3": t3,
            "reason_step": reason,
        }

    if task_id == "pat_visual_extend_nonlinear":
        vkey, desc, item_plural, extra = _pick_from_pool(_VISUAL_NONLINEAR_CATALOG, seed, rng, salt=37)
        if vkey == "tri_dots":
            t1, t2, t3, d1, d2, d_next, t4 = 1, 3, 6, 2, 3, 4, 10
            diff_step = "First differences grow by $1$ each step ($+2; +3$), so the next increase is $4$."
        else:
            t1, t2, t3, d1, d2, d_next, t4 = 1 + extra, 4 + extra, 9 + extra, 3, 5, 7, 16 + extra
            diff_step = "First differences grow by $2$ each step ($+3; +5$), so the next increase is $7$."
        return {
            "visual_key": vkey,
            "pattern_desc": desc,
            "item_plural": item_plural,
            "extra": extra,
            "t1": t1,
            "t2": t2,
            "t3": t3,
            "d1": d1,
            "d2": d2,
            "d_next": d_next,
            "t4": t4,
            "diff_step": diff_step,
        }

    if task_id == "pat_extend_fibonacci_style":
        valid = [
            (t1, t2)
            for t1 in range(1, 7)
            for t2 in range(3, 10)
            if t1 != t2 and (t1 != 2 or t2 != 5)
        ]
        t1, t2 = _pick_from_pool(valid, seed, rng, salt=31)
        t3 = t1 + t2
        t4 = t2 + t3
        t5 = t3 + t4
        t6 = t4 + t5
        return {"t1": t1, "t2": t2, "t3": t3, "t4": t4, "t5": t5, "t6": t6}

    if task_id == "pat_extend_increasing_difference":
        valid = [
            (t1, d1, inc)
            for t1 in range(1, 9)
            for d1 in range(2, 6)
            for inc in (2, 3)
            if (t1 != 2 or d1 != 4 or inc != 2)
        ]
        t1, d1, inc = _pick_from_pool(valid, seed, rng, salt=41)
        t2 = t1 + d1
        t3 = t1 + 2 * d1 + inc
        t4 = t1 + 3 * d1 + 3 * inc
        d_next = d1 + 3 * inc
        t5 = t4 + d_next
        return {
            "t1": t1,
            "d1": d1,
            "inc": inc,
            "t2": t2,
            "t3": t3,
            "t4": t4,
            "d_next": d_next,
            "t5": t5,
        }

    raise ValueError(f"Unsupported task_id '{task_id}' in {NODE_ID}")


def _clean_steps(task: dict[str, Any], params: dict[str, Any]) -> tuple[str, list[str], list[str], list[str] | None]:
    prompt_sa, target_list, steps_sa, ledger = render_spec_templates(task, params)
    task_id = task["task_id"]
    if task_id == "pat_extend_linear":
        t1, t2, t4, d, t5 = params["t1"], params["t2"], params["t4"], params["d"], params["t5"]
        t1_sub = f"({t1})" if t1 < 0 else str(t1)
        d_add = f"+ {d}" if d > 0 else f"- {-d}"
        steps_sa = [
            "Find the constant difference $d = T_2 - T_1$:",
            f"$d = {t2} - {t1_sub}$",
            f"$d = {d}$",
            f"Add ${d}$ to the fourth term:",
            f"$T_5 = {t4} {d_add}$",
            f"$T_5 = {t5}$",
        ]
    elif task_id in ("pat_classify_sequence_mcq", "pat_visual_classify_mcq"):
        steps_sa = [
            params["reason_step"],
            f"This pattern has: {params['seq_type']}.",
        ]
    elif task_id == "pat_visual_extend_nonlinear":
        steps_sa = [
            f"Count the {params['item_plural']} in Figures 1 to 3: ${params['t1']}; {params['t2']}; {params['t3']}$.",
            params["diff_step"],
            f"$T_4 = {params['t3']} + {params['d_next']}$",
            f"$T_4 = {params['t4']}$",
        ]
    return prompt_sa, target_list, steps_sa, ledger


@register_node_generator(NODE_ID)
class PatternsClassifyGenerator(QuestionGenerator):
    """Atomic micro-generator for gr9_pat_001 matching blueprints/gr9_pat_001/spec.json."""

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
        prompt_sa, target_list, steps_sa, ledger = _clean_steps(task, params)
        active_diagram = (
            _build_visual_diagram(params["visual_key"]) if "visual_key" in params else None
        )

        # Concept-aligned anti-spoiler worked example: same task_id and sub_variant, distinct numbers & diagram
        twin_slot = (task_id, sub_variant)
        twin_task = task
        is_mcq = task.get("ui_input_type") == "single_select_mcq"
        twin_params = params
        twin_prompt = prompt_sa
        twin_target = target_list
        twin_steps = steps_sa
        for retry in range(60):
            cand_params = _sample_task_params(
                task_id,
                make_rng(NODE_ID, cognitive_level, seed, salt=701 + retry),
                seed=(seed + 37 + retry) if seed is not None else None,
                sub_variant=sub_variant,
            )
            cand_prompt, cand_target, cand_steps, _ = _clean_steps(twin_task, cand_params)
            diff_visual = (
                "visual_key" not in params
                or cand_params.get("visual_key") != params.get("visual_key")
            )
            if (
                cand_params != params
                and diff_visual
                and cand_prompt != prompt_sa
                and (is_mcq or cand_target[0] != target_list[0])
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
        required_form = RequiredASTForm.STANDARD_DECIMAL_OR_INT
        expect_integer = True

        if task_id == "pat_extend_linear":
            t4, d, t5 = params["t4"], params["d"], params["t5"]
            w_back = t4 - d
            w_off1 = t5 + d
            w_off2 = t5 + (1 if d > 0 else -1)
            mc_options, correct_opt = build_mc_options(
                str(t5), [str(w_back), str(w_off1), str(w_off2), str(t5 - 2)], rng, wrap_math=True
            )
            misconceptions[str(w_back)] = (
                "Check the direction of your difference! Always calculate d = T_2 - T_1 (second term minus first term), then add d to T_4."
            )
            misconceptions[str(w_off1)] = (
                f"You added $d = {d}$ twice instead of once to $T_4 = {t4}$."
            )
            misconceptions[str(w_off2)] = (
                f"You are very close — check the constant difference $d = T_2 - T_1$ and add it once to $T_4 = {t4}$. What do you get?"
            )
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"First calculate the constant difference $d = T_2 - T_1 = {params['t2']} - ({params['t1']})$.",
                    expected_sub_answer_exprs=[str(d)],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=f"Now add $d = {d}$ to the fourth term ${t4}$ to find $T_5$.",
                    expected_sub_answer_exprs=[str(t5)],
                ),
            ]

        elif task_id == "pat_visual_extend_linear":
            t1, t2, t3, d, t4 = (
                params["t1"],
                params["t2"],
                params["t3"],
                params["d"],
                params["t4"],
            )
            w_add_t1 = t3 + t1
            w_add_twice = t4 + d
            w_sub = max(1, t3 - d)
            w_off = t4 + 1
            mc_options, correct_opt = build_mc_options(
                str(t4), [str(w_add_t1), str(w_add_twice), str(w_sub), str(w_off)], rng, wrap_math=True
            )
            if w_add_t1 != t4:
                misconceptions[str(w_add_t1)] = (
                    f"Each new figure adds the constant difference $d = {d}$, not the full Figure 1 count (${t1}$)."
                )
            misconceptions[str(w_add_twice)] = (
                f"You added the constant difference $d = {d}$ twice to Figure 3 (${t3}$). "
                f"Figure 4 needs only one step from Figure 3 — what do you get when you add ${d}$ once to ${t3}$?"
            )
            misconceptions[str(w_off)] = (
                f"Recount Figure 3 (${t3}$) and add the constant difference $d = {d}$."
            )
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"Count how many {params['item_plural']} are added from Figure 1 (${t1}$) to Figure 2 (${t2}$): what is $d = {t2} - {t1}$?",
                    expected_sub_answer_exprs=[str(d)],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=f"Add $d = {d}$ to Figure 3 (${t3}$) to find Figure 4.",
                    expected_sub_answer_exprs=[str(t4)],
                ),
            ]

        elif task_id == "pat_extend_geometric":
            t1, t2, t4, t5 = params["t1"], params["t2"], params["t4"], params["t5"]
            w_lin = t4 + (t2 - t1)
            w_add_last = t4 + (t4 - params["t3"])
            w_off = t5 + 2 if t5 + 2 != w_lin else t5 + 3
            w_alt = max(1, t5 * 2) if t5 * 2 != w_lin else t5 + 5
            mc_options, correct_opt = build_mc_options(
                str(t5), [str(w_lin), str(w_add_last), str(w_off), str(w_alt)], rng, wrap_math=True
            )
            misconceptions[str(w_lin)] = (
                "Always check more than one pair! The difference T_2 - T_1 is not constant across the whole sequence, so test for a constant ratio or a growing difference."
            )
            if w_add_last != t5 and w_add_last != w_lin:
                misconceptions[str(w_add_last)] = (
                    f"This is a geometric sequence: multiply ${t4}$ by the constant ratio $r = {params['r_latex']}$ instead of adding the previous gap."
                )
            else:
                misconceptions[str(w_off)] = (
                    f"Check your multiplication: multiply $T_4 = {t4}$ by $r = {params['r_latex']}$."
                )
            r_sub = str(params["r_int"]) if params["variant"] == "int_ratio" else f"1/{params['r_den']}"
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"Divide the second term by the first term to find the constant ratio $r = \\dfrac{{{t2}}}{{{t1}}}$.",
                    expected_sub_answer_exprs=[r_sub],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=f"Multiply the fourth term ${t4}$ by $r = {params['r_latex']}$ to get $T_5$.",
                    expected_sub_answer_exprs=[str(t5)],
                ),
            ]

        elif task_id in ("pat_classify_sequence_mcq", "pat_visual_classify_mcq"):
            required_form = RequiredASTForm.ANY_EQUIVALENT
            expect_integer = False
            correct_label = target_list[0]
            distractors = [c for c in _MCQ_CHOICES if c != correct_label]
            mc_options, correct_opt = build_mc_options(
                correct_label, distractors, rng, wrap_math=False
            )
            for d_lbl in distractors:
                misconceptions[d_lbl] = (
                    f"Test both differences ($T_2 - T_1$ vs $T_3 - T_2$) and ratios ($T_2 / T_1$ vs $T_3 / T_2$) carefully: '{d_lbl}' does not hold for all terms."
                )
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex="Check whether $T_2 - T_1$ equals $T_3 - T_2$ first; if not, check whether $\\dfrac{T_2}{T_1}$ equals $\\dfrac{T_3}{T_2}$.",
                    expected_sub_answer_exprs=[correct_label],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex="Choose whether the pattern has a constant difference, a constant ratio, or neither.",
                    expected_sub_answer_exprs=[correct_label],
                ),
            ]

        elif task_id == "pat_visual_extend_nonlinear":
            t1, t2, t3, d_next, t4 = (
                params["t1"],
                params["t2"],
                params["t3"],
                params["d_next"],
                params["t4"],
            )
            w_lin_first = t3 + (t2 - t1)
            w_repeat_prev = t3 + (t3 - t2)
            w_off = t4 + 2
            mc_options, correct_opt = build_mc_options(
                str(t4), [str(w_lin_first), str(w_repeat_prev), str(w_off), str(t4 - 1)], rng, wrap_math=True
            )
            misconceptions[str(w_lin_first)] = (
                "Check both pairs! The difference between Figure 1 and Figure 2 is not constant—the differences are growing each figure."
            )
            misconceptions[str(w_repeat_prev)] = (
                f"Do not repeat the previous difference (${t3 - t2}$); the differences keep growing, so the next increase is ${d_next}$."
            )
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"Find the differences between Figures 1 to 3 (${t2 - t1}$ and ${t3 - t2}$). What is the next increase?",
                    expected_sub_answer_exprs=[str(d_next)],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=f"Add ${d_next}$ to Figure 3 (${t3}$) to find Figure 4.",
                    expected_sub_answer_exprs=[str(t4)],
                ),
            ]

        elif task_id == "pat_extend_fibonacci_style":
            t1, t2, t4, t5, t6 = params["t1"], params["t2"], params["t4"], params["t5"], params["t6"]
            w_lin = t4 + (t2 - t1)
            w_last_diff = t5 + (t5 - t4)
            w_t5_plus_t3 = t5 + params["t3"]
            mc_options, correct_opt = build_mc_options(
                str(t6),
                [str(w_lin), str(w_last_diff), str(w_t5_plus_t3), str(t6 + 2)],
                rng,
                wrap_math=True,
            )
            misconceptions[str(w_lin)] = (
                "Always check more than one pair! The difference T_2 - T_1 is not constant across the whole sequence, so test for a constant ratio or a growing difference."
            )
            misconceptions[str(w_last_diff)] = (
                f"Look at how each term is built: ${t1} + {t2} = {params['t3']}$. Add the last two terms (${t4} + {t5}$) instead of repeating the last difference."
            )
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"Notice that ${t1} + {t2} = {params['t3']}$ and ${t2} + {params['t3']} = {t4}$. Which two terms add to give $T_6$?",
                    expected_sub_answer_exprs=[str(t6)],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=f"Calculate $T_6 = {t4} + {t5}$.",
                    expected_sub_answer_exprs=[str(t6)],
                ),
            ]

        elif task_id == "pat_extend_increasing_difference":
            t1, t2, t4, d_next, t5 = (
                params["t1"],
                params["t2"],
                params["t4"],
                params["d_next"],
                params["t5"],
            )
            w_lin = t4 + (t2 - t1)
            w_prev_diff = t4 + (d_next - params["inc"])
            w_extra_inc = t5 + params["inc"]
            mc_options, correct_opt = build_mc_options(
                str(t5),
                [str(w_lin), str(w_prev_diff), str(w_extra_inc), str(t5 - 1)],
                rng,
                wrap_math=True,
            )
            misconceptions[str(w_lin)] = (
                "Always check more than one pair! The difference T_2 - T_1 is not constant across the whole sequence, so test for a constant ratio or a growing difference."
            )
            misconceptions[str(w_prev_diff)] = (
                f"The differences grow by ${params['inc']}$ each step, so the next difference is ${d_next}$ (not ${d_next - params['inc']}$)."
            )
            socratic_steps = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex=f"List the first differences between consecutive terms. They grow by ${params['inc']}$ each time — what is the next difference?",
                    expected_sub_answer_exprs=[str(d_next)],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=f"Add that next difference (${d_next}$) to $T_4 = {t4}$ to find $T_5$.",
                    expected_sub_answer_exprs=[str(t5)],
                ),
            ]
        else:
            raise ValueError(f"Unhandled task_id '{task_id}'")

        # Ensure zero collision with canonical or Socratic sub-step answers
        for c_str in target_list:
            misconceptions.pop(c_str, None)
        for step in socratic_steps:
            for sub in step.expected_sub_answer_exprs:
                if sub not in target_list and sub in misconceptions:
                    del misconceptions[sub]
        if len(misconceptions) < 2 and not is_mcq:
            ans_int = int(target_list[0])
            forbidden = set(target_list) | {
                sub for st in socratic_steps for sub in st.expected_sub_answer_exprs
            }
            for delta in (3, -3, 5, -5, 7):
                cand = str(ans_int + delta)
                if cand not in forbidden and cand not in misconceptions:
                    misconceptions[cand] = "Recheck the pattern rule using at least two pairs of consecutive terms."
                    if len(misconceptions) >= 2:
                        break

        twin_faded_choices: list[str] | None = None
        if twin_slot[0] in ("pat_classify_sequence_mcq", "pat_visual_classify_mcq"):
            twin_faded = r"$\text{Classification}:\ \square$"
            twin_steps_for_we = [twin_steps[0]]
            twin_faded_choices = ["Constant difference", "Constant ratio", "Neither"]
        elif twin_slot[0] == "pat_extend_fibonacci_style":
            twin_faded = r"$T_6 = \square$"
            twin_steps_for_we = twin_steps
        elif twin_slot[0] in ("pat_visual_extend_linear", "pat_visual_extend_nonlinear"):
            twin_faded = r"$T_4 = \square$"
            twin_steps_for_we = twin_steps
        else:
            twin_faded = r"$T_5 = \square$"
            twin_steps_for_we = twin_steps

        worked_example = build_worked_example_from_steps(
            rule_summary_sa_latex=_RULE_SUMMARY,
            example_prompt_sa_latex=twin_prompt,
            solution_steps=twin_steps_for_we,
            faded_step_prompt_latex=twin_faded,
            faded_step_canonical_answer=twin_target[0],
            faded_step_choices=twin_faded_choices,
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
