"""Standalone micro-generator for gr9_mea_008: Effect of Scaling Dimensions on Volume and Surface Area."""

from __future__ import annotations

import random
from decimal import ROUND_HALF_UP, Decimal
from typing import Any

from app.curriculum.loader import NodeRecord
from app.generators.base import (
    GeneratedProblemBundle,
    InteractiveWorkedExample,
    QuestionGenerator,
    SocraticStepServerOnly,
    WorkedExampleStep,
)
from app.generators.registry import register_node_generator
from app.generators.spec_engine import load_node_spec
from app.notation.ast_forms import RequiredASTForm

from generators.grade9._common import (
    build_geometry_worked_example,
    build_mc_options,
    build_spec_bundle,
    make_rng,
    sanitize_geometry_misconceptions,
)
from generators.grade9._measurement_2d import (
    build_numeric_mc_options,
    find_task_by_id,
    format_sa_canonical,
    format_sa_latex,
    pick_from_pool,
    select_cycled_slot,
    to_dec,
)
from generators.grade9._solids import build_scaling_comparison_diagram, format_sa_dim

NODE_ID = "gr9_mea_008"

_RULE_SUMMARY_BY_KP: dict[int, str] = {
    1: (
        "**Volume Scaling Factors for Right Prisms and Cylinders:**\n"
        "1. Rectangular prism ($V = lbh$): scaling $1$ dimension by $k$ scales $V$ by $k$; scaling $2$ dimensions by $k$ scales $V$ by $k^2$; scaling all $3$ dimensions by $k$ scales $V$ by $k^3$.\n"
        "2. Right cylinder ($V = \\pi r^2 h$): scaling $h$ only by $k$ scales $V$ by $k$; scaling $r$ only by $k$ scales $V$ by $k^2$; scaling both $r$ and $h$ by $k$ scales $V$ by $k^3$."
    ),
    2: (
        "**Computing Scaled Volumes:**\n"
        "1. Multiply the original volume $V_1$ by the exact volume scale factor ($k$, $k^2$, or $k^3$).\n"
        "2. When dimensions $(l, b, h)$ are given, check which dimensions changed before computing $V_{\\text{new}}$."
    ),
    3: (
        "**Radius vs Height Scaling and Surface Area ($k^2$) vs Volume ($k^3$):**\n"
        "1. Doubling a cylinder's radius multiplies volume by $2^2 = 4$, while doubling its height only multiplies volume by $2$.\n"
        "2. When **all** linear dimensions scale uniformly by $k$, surface area scales by $k^2$ (2D) while volume scales by $k^3$ (3D)."
    ),
    4: (
        "**Multi-Step Scaling Deductions and Combined Changes:**\n"
        "1. Multiply individual dimension factors (squaring the radius factor on a cylinder): doubling $r$ and halving $h$ scales volume by $2^2 \\times \\dfrac{1}{2} = 2$.\n"
        "2. Volume increase is $V_{\\text{new}} - V_1$; from a uniform volume ratio $\\dfrac{V_2}{V_1} = k^3$, find $k$ via cube root and scale surface area by $k^2$."
    ),
}

_TIER_SLOTS: dict[int, list[tuple[str, str | None]]] = {
    1: [
        ("scale3d_volume_factor_prism_mcq", None),
        ("scale3d_volume_factor_cylinder_mcq", None),
    ],
    2: [
        ("scale3d_new_volume_from_v1", "prism_all"),
        ("scale3d_new_volume_from_dims", "all_dims"),
        ("scale3d_new_volume_from_v1", "cyl_radius_or_all"),
        ("scale3d_new_volume_from_dims", "two_dims"),
    ],
    3: [
        ("scale3d_cylinder_radius_vs_height_numeric", "cyl_radius_only"),
        ("scale3d_sa_vs_volume_contrast_mcq", None),
        ("scale3d_cylinder_radius_vs_height_numeric", "uniform_sa"),
        ("scale3d_sa_vs_volume_contrast_mcq", None),
    ],
    4: [
        ("scale3d_volume_difference_and_mixed_scaling", "volume_difference"),
        ("scale3d_mixed_comparison_and_pct_mcq", None),
        ("scale3d_volume_difference_and_mixed_scaling", "combined_half_double"),
        ("scale3d_mixed_comparison_and_pct_mcq", None),
        ("scale3d_volume_difference_and_mixed_scaling", "sa_from_vol_ratio"),
        ("scale3d_mixed_comparison_and_pct_mcq", None),
    ],
}


def _round2(val: Decimal) -> Decimal:
    return val.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def _specimen_tag(seed: int, occ: int, salt: int) -> int:
    return 11 + ((seed * 17 + occ * 13 + salt * 7) % 88)


# ---------------------------------------------------------------------------
# Strict Anti-Spoiler Disjointness vs blueprints/gr9_mea_008/lesson.md
# lesson.md Worked Examples & Watch Out reserve:
#   V1 in {25, 30, 35, 40, 50}, SA1 in {55, 62, 70}
#   Prism dims l=5, b=3, h=2; Cylinder dims r=3, h=7
# ---------------------------------------------------------------------------

_LESSON_FORBIDDEN_V1: frozenset[int] = frozenset({25, 30, 35, 40, 50})
_LESSON_FORBIDDEN_SA1: frozenset[int] = frozenset({55, 62, 70})
_LESSON_FORBIDDEN_L: frozenset[int] = frozenset({5})
_LESSON_FORBIDDEN_B: frozenset[int] = frozenset({3})
_LESSON_FORBIDDEN_H: frozenset[int] = frozenset({2, 7})
_LESSON_FORBIDDEN_R: frozenset[int] = frozenset({3})


# KP 1a: Prism volume scaling factor MCQ
_KP1_PRISM_MCQ_POOL: tuple[dict[str, Any], ...] = (
    {
        "mode_key": "prism_one_double",
        "scale_mode": "one_dim",
        "orig_dims": {"l": "l", "b": "b", "h": "h"},
        "scaled_dims": {"l": "2l", "b": "b", "h": "h"},
        "scaled_title": "Length × 2",
        "prompt": "Look at Prism Pair $P_{{{tag}}}$. Only the length $l$ of the rectangular prism is doubled ($2l$), while breadth $b$ and height $h$ stay unchanged. By what factor is the volume multiplied?",
        "correct": "Multiplied by 2 (doubled)",
        "distractors": [
            "Multiplied by 4 (2^2)",
            "Multiplied by 8 (2^3)",
            "Unchanged (multiplied by 1)",
        ],
        "step1": "$V_{\\text{new}} = (2l) \\times b \\times h$",
        "step2": "Only $1$ dimension doubled, so volume is multiplied by $2$.",
    },
    {
        "mode_key": "prism_one_triple",
        "scale_mode": "height_only",
        "orig_dims": {"l": "l", "b": "b", "h": "h"},
        "scaled_dims": {"l": "l", "b": "b", "h": "3h"},
        "scaled_title": "Height × 3",
        "prompt": "Look at Prism Pair $P_{{{tag}}}$. Only the height $h$ of the rectangular prism is tripled ($3h$), while length $l$ and breadth $b$ stay unchanged. By what factor is the volume multiplied?",
        "correct": "Multiplied by 3 (tripled)",
        "distractors": [
            "Multiplied by 9 (3^2)",
            "Multiplied by 27 (3^3)",
            "Multiplied by 6 (2 x 3)",
        ],
        "step1": "$V_{\\text{new}} = l \\times b \\times (3h)$",
        "step2": "Only $1$ dimension tripled, so volume is multiplied by $3$.",
    },
    {
        "mode_key": "prism_two_double",
        "scale_mode": "two_dims",
        "orig_dims": {"l": "l", "b": "b", "h": "h"},
        "scaled_dims": {"l": "2l", "b": "2b", "h": "h"},
        "scaled_title": "Length & Breadth × 2",
        "prompt": "Look at Prism Pair $P_{{{tag}}}$. Both the length $l$ and breadth $b$ of the rectangular prism are doubled ($2l$ and $2b$), while height $h$ stays unchanged. By what factor is the volume multiplied?",
        "correct": "Multiplied by 4 (2^2)",
        "distractors": [
            "Multiplied by 2 (doubled)",
            "Multiplied by 8 (2^3)",
            "Multiplied by 6 (2 + 2 + 2)",
        ],
        "step1": "$V_{\\text{new}} = (2l)(2b)(h)$",
        "step2": "Two dimensions doubled ($2 \\times 2$), so volume is multiplied by $4$.",
    },
    {
        "mode_key": "prism_two_triple",
        "scale_mode": "two_dims",
        "orig_dims": {"l": "l", "b": "b", "h": "h"},
        "scaled_dims": {"l": "3l", "b": "3b", "h": "h"},
        "scaled_title": "Length & Breadth × 3",
        "prompt": "Look at Prism Pair $P_{{{tag}}}$. Both the length $l$ and breadth $b$ of the rectangular prism are tripled ($3l$ and $3b$), while height $h$ stays unchanged. By what factor is the volume multiplied?",
        "correct": "Multiplied by 9 (3^2)",
        "distractors": [
            "Multiplied by 3 (tripled)",
            "Multiplied by 6 (3 + 3)",
            "Multiplied by 27 (3^3)",
        ],
        "step1": "$V_{\\text{new}} = (3l)(3b)(h)$",
        "step2": "Two dimensions tripled ($3 \\times 3$), so volume is multiplied by $9$.",
    },
    {
        "mode_key": "prism_all_double",
        "scale_mode": "all",
        "orig_dims": {"l": "l", "b": "b", "h": "h"},
        "scaled_dims": {"l": "2l", "b": "2b", "h": "2h"},
        "scaled_title": "All Dims × 2",
        "prompt": "Look at Prism Pair $P_{{{tag}}}$. All three dimensions ($l$, $b$, and $h$) of the rectangular prism are doubled. By what factor is the volume multiplied?",
        "correct": "Multiplied by 8 (2^3)",
        "distractors": [
            "Multiplied by 2 (doubled)",
            "Multiplied by 4 (2^2)",
            "Multiplied by 6 (3 x 2)",
        ],
        "step1": "$V_{\\text{new}} = (2l)(2b)(2h)$",
        "step2": "All $3$ dimensions doubled ($2^3 = 8$), so volume is multiplied by $8$.",
    },
    {
        "mode_key": "prism_all_triple",
        "scale_mode": "all",
        "orig_dims": {"l": "l", "b": "b", "h": "h"},
        "scaled_dims": {"l": "3l", "b": "3b", "h": "3h"},
        "scaled_title": "All Dims × 3",
        "prompt": "Look at Prism Pair $P_{{{tag}}}$. All three dimensions ($l$, $b$, and $h$) of the rectangular prism are tripled. By what factor is the volume multiplied?",
        "correct": "Multiplied by 27 (3^3)",
        "distractors": [
            "Multiplied by 3 (tripled)",
            "Multiplied by 9 (3^2)",
            "Multiplied by 12 (4 x 3)",
        ],
        "step1": "$V_{\\text{new}} = (3l)(3b)(3h)$",
        "step2": "All $3$ dimensions tripled ($3^3 = 27$), so volume is multiplied by $27$.",
    },
    {
        "mode_key": "prism_all_half",
        "scale_mode": "shrink_all",
        "orig_dims": {"l": "l", "b": "b", "h": "h"},
        "scaled_dims": {"l": "0,5l", "b": "0,5b", "h": "0,5h"},
        "scaled_title": "All Dims ÷ 2",
        "prompt": "Look at Prism Pair $P_{{{tag}}}$. All three dimensions ($l$, $b$, and $h$) of the rectangular prism are halved ($k = 0{{,}}5$). How does its volume change?",
        "correct": "Divided by 8 (multiplied by 1/8)",
        "distractors": [
            "Divided by 2 (halved)",
            "Divided by 4 (multiplied by 1/4)",
            "Divided by 6 (multiplied by 1/6)",
        ],
        "step1": "$V_{\\text{new}} = (0{,}5)^3 \\times lbh$",
        "step2": "Halving all $3$ dimensions scales volume by $\\left(\\dfrac{1}{2}\\right)^3 = \\dfrac{1}{8}$.",
    },
)

# KP 1b: Cylinder volume scaling factor MCQ
_KP1_CYL_MCQ_POOL: tuple[dict[str, Any], ...] = (
    {
        "mode_key": "cyl_h_double",
        "scale_mode": "height_only",
        "orig_dims": {"r": "r", "h": "h"},
        "scaled_dims": {"r": "r", "h": "2h"},
        "scaled_title": "Height × 2",
        "prompt": "Look at Cylinder Pair $C_{{{tag}}}$. Only the height $h$ of the right cylinder is doubled ($2h$), while radius $r$ stays unchanged. By what factor is the volume multiplied?",
        "correct": "Multiplied by 2 (doubled)",
        "distractors": [
            "Multiplied by 4 (2^2)",
            "Multiplied by 8 (2^3)",
            "Unchanged (multiplied by 1)",
        ],
        "step1": "$V_{\\text{new}} = \\pi r^2 (2h)$",
        "step2": "Height appears to power $1$, so doubling $h$ only multiplies volume by $2$.",
    },
    {
        "mode_key": "cyl_h_triple",
        "scale_mode": "height_only",
        "orig_dims": {"r": "r", "h": "h"},
        "scaled_dims": {"r": "r", "h": "3h"},
        "scaled_title": "Height × 3",
        "prompt": "Look at Cylinder Pair $C_{{{tag}}}$. Only the height $h$ of the right cylinder is tripled ($3h$), while radius $r$ stays unchanged. By what factor is the volume multiplied?",
        "correct": "Multiplied by 3 (tripled)",
        "distractors": [
            "Multiplied by 9 (3^2)",
            "Multiplied by 27 (3^3)",
            "Multiplied by 6 (2 x 3)",
        ],
        "step1": "$V_{\\text{new}} = \\pi r^2 (3h)$",
        "step2": "Only $h$ tripled, so cylinder volume is multiplied by $3$.",
    },
    {
        "mode_key": "cyl_r_double",
        "scale_mode": "radius_only",
        "orig_dims": {"r": "r", "h": "h"},
        "scaled_dims": {"r": "2r", "h": "h"},
        "scaled_title": "Radius × 2",
        "prompt": "Look at Cylinder Pair $C_{{{tag}}}$. Only the radius $r$ of the right cylinder is doubled ($2r$), while height $h$ stays unchanged. By what factor is the volume multiplied?",
        "correct": "Multiplied by 4 (2^2)",
        "distractors": [
            "Multiplied by 2 (doubled)",
            "Multiplied by 8 (2^3)",
            "Multiplied by 6 (3 x 2)",
        ],
        "step1": "$V_{\\text{new}} = \\pi(2r)^2 h$",
        "step2": "Because $r$ is squared in $V = \\pi r^2 h$, doubling $r$ multiplies volume by $4$.",
    },
    {
        "mode_key": "cyl_r_triple",
        "scale_mode": "radius_only",
        "orig_dims": {"r": "r", "h": "h"},
        "scaled_dims": {"r": "3r", "h": "h"},
        "scaled_title": "Radius × 3",
        "prompt": "Look at Cylinder Pair $C_{{{tag}}}$. Only the radius $r$ of the right cylinder is tripled ($3r$), while height $h$ stays unchanged. By what factor is the volume multiplied?",
        "correct": "Multiplied by 9 (3^2)",
        "distractors": [
            "Multiplied by 3 (tripled)",
            "Multiplied by 27 (3^3)",
            "Multiplied by 6 (2 x 3)",
        ],
        "step1": "$V_{\\text{new}} = \\pi(3r)^2 h$",
        "step2": "Squaring $3r$ gives $9r^2$, so cylinder volume is multiplied by $9$.",
    },
    {
        "mode_key": "cyl_all_double",
        "scale_mode": "all",
        "orig_dims": {"r": "r", "h": "h"},
        "scaled_dims": {"r": "2r", "h": "2h"},
        "scaled_title": "Both r & h × 2",
        "prompt": "Look at Cylinder Pair $C_{{{tag}}}$. Both the radius $r$ and height $h$ of the right cylinder are doubled ($2r$ and $2h$). By what factor is the volume multiplied?",
        "correct": "Multiplied by 8 (2^3)",
        "distractors": [
            "Multiplied by 2 (doubled)",
            "Multiplied by 4 (2^2)",
            "Multiplied by 6 (2^2 + 2)",
        ],
        "step1": "$V_{\\text{new}} = \\pi(2r)^2(2h)$",
        "step2": "Evaluating $2^2 \\times 2 = 8$ shows the volume is multiplied by $8$.",
    },
    {
        "mode_key": "cyl_all_triple",
        "scale_mode": "all",
        "orig_dims": {"r": "r", "h": "h"},
        "scaled_dims": {"r": "3r", "h": "3h"},
        "scaled_title": "Both r & h × 3",
        "prompt": "Look at Cylinder Pair $C_{{{tag}}}$. Both the radius $r$ and height $h$ of the right cylinder are tripled ($3r$ and $3h$). By what factor is the volume multiplied?",
        "correct": "Multiplied by 27 (3^3)",
        "distractors": [
            "Multiplied by 3 (tripled)",
            "Multiplied by 9 (3^2)",
            "Multiplied by 12 (3^2 + 3)",
        ],
        "step1": "$V_{\\text{new}} = \\pi(3r)^2(3h)$",
        "step2": "Evaluating $3^2 \\times 3 = 27$ shows the volume is multiplied by $27$.",
    },
    {
        "mode_key": "cyl_all_half",
        "scale_mode": "shrink_all",
        "orig_dims": {"r": "r", "h": "h"},
        "scaled_dims": {"r": "0,5r", "h": "0,5h"},
        "scaled_title": "Both r & h ÷ 2",
        "prompt": "Look at Cylinder Pair $C_{{{tag}}}$. Both the radius $r$ and height $h$ of the right cylinder are halved ($0{{,}}5r$ and $0{{,}}5h$). How does its volume change?",
        "correct": "Divided by 8 (multiplied by 1/8)",
        "distractors": [
            "Divided by 2 (halved)",
            "Divided by 4 (multiplied by 1/4)",
            "Unchanged (multiplied by 1)",
        ],
        "step1": "$V_{\\text{new}} = \\pi(0{,}5r)^2(0{,}5h)$",
        "step2": "Halving both $r$ and $h$ multiplies volume by $(0{,}5)^3 = \\dfrac{1}{8}$.",
    },
)

# KP 2a: New volume from given V1 — Prism all dims scaled (v1, k, unit)
_KP2_PRISM_V1_POOL: tuple[tuple[int, int, str], ...] = (
    (18, 2, "cm"),
    (24, 2, "cm"),
    (28, 2, "cm"),
    (36, 2, "cm"),
    (42, 2, "cm"),
    (48, 2, "cm"),
    (54, 2, "cm"),
    (64, 2, "cm"),
    (14, 3, "cm"),
    (16, 3, "cm"),
    (20, 3, "cm"),
    (22, 3, "cm"),
    (32, 3, "m"),
    (12, 4, "cm"),
    (15, 4, "cm"),
    (19, 4, "m"),
)

# KP 2a: New volume from given V1 — Cylinder radius-only or all-dims scaled (v1, k, mode, unit)
_KP2_CYL_V1_POOL: tuple[tuple[int, int, str, str], ...] = (
    (26, 2, "radius_only", "cm"),
    (34, 2, "radius_only", "cm"),
    (46, 2, "radius_only", "cm"),
    (58, 2, "radius_only", "cm"),
    (66, 2, "radius_only", "cm"),
    (21, 3, "radius_only", "cm"),
    (29, 3, "radius_only", "cm"),
    (38, 3, "radius_only", "m"),
    (27, 2, "all", "cm"),
    (39, 2, "all", "cm"),
    (44, 2, "all", "cm"),
    (52, 2, "all", "cm"),
    (17, 3, "all", "cm"),
    (23, 3, "all", "cm"),
    (31, 3, "all", "m"),
    (13, 4, "all", "cm"),
)

# KP 2b: New volume from explicit prism dimensions (l, b, h, k, unit)
# Disjoint from lesson.md: l != 5, b != 3, h not in {2, 7}
_KP2_DIMS_ALL_POOL: tuple[tuple[int, int, int, int, str], ...] = (
    (6, 4, 3, 2, "cm"),
    (7, 4, 3, 2, "cm"),
    (8, 4, 3, 2, "cm"),
    (7, 5, 4, 2, "cm"),
    (9, 4, 3, 2, "cm"),
    (8, 5, 4, 2, "cm"),
    (10, 4, 3, 2, "cm"),
    (9, 5, 4, 2, "cm"),
    (6, 4, 5, 3, "cm"),
    (7, 4, 5, 3, "cm"),
    (8, 4, 5, 3, "cm"),
    (6, 5, 4, 3, "m"),
    (11, 4, 3, 2, "cm"),
    (12, 5, 4, 2, "cm"),
)

_KP2_DIMS_TWO_POOL: tuple[tuple[int, int, int, int, str], ...] = (
    (6, 4, 5, 2, "cm"),
    (7, 4, 6, 2, "cm"),
    (8, 5, 3, 2, "cm"),
    (9, 4, 5, 2, "cm"),
    (10, 5, 4, 2, "cm"),
    (11, 4, 6, 2, "cm"),
    (6, 5, 8, 3, "cm"),
    (7, 4, 8, 3, "cm"),
    (8, 5, 6, 3, "cm"),
    (9, 4, 6, 3, "cm"),
    (10, 4, 5, 3, "m"),
    (12, 5, 6, 2, "cm"),
)

# KP 3a: Radius-only scaling on cylinder (v1, k, unit) & uniform SA scaling (sa1, k, solid_type, unit)
_KP3_CYL_RADIUS_POOL: tuple[tuple[int, int, str], ...] = (
    (45, 2, "cm"),
    (55, 2, "cm"),
    (65, 2, "cm"),
    (75, 2, "cm"),
    (85, 2, "cm"),
    (95, 2, "cm"),
    (33, 3, "cm"),
    (37, 3, "cm"),
    (41, 3, "cm"),
    (47, 3, "cm"),
    (53, 3, "cm"),
    (62, 3, "m"),
    (74, 2, "m"),
    (88, 2, "cm"),
)

_KP3_UNIFORM_SA_POOL: tuple[tuple[int, int, str, str], ...] = (
    (44, 2, "rectangular_prism", "cm"),
    (58, 2, "cylinder", "cm"),
    (68, 2, "rectangular_prism", "cm"),
    (76, 2, "cylinder", "cm"),
    (84, 2, "rectangular_prism", "cm"),
    (92, 2, "cylinder", "cm"),
    (38, 3, "rectangular_prism", "cm"),
    (46, 3, "cylinder", "cm"),
    (54, 3, "rectangular_prism", "cm"),
    (64, 3, "cylinder", "cm"),
    (72, 3, "rectangular_prism", "m"),
    (28, 4, "cylinder", "cm"),
    (34, 4, "rectangular_prism", "cm"),
    (42, 4, "cylinder", "m"),
)

# KP 3b: Contrast MCQ (radius vs height; SA vs volume)
_KP3_CONTRAST_MCQ_POOL: tuple[dict[str, Any], ...] = (
    {
        "case_key": "cyl_r_vs_h_double",
        "solid_type": "cylinder",
        "scale_mode": "radius_only",
        "orig_dims": {"r": "r = 4 cm", "h": "h = 10 cm"},
        "scaled_dims": {"r": "r = 8 cm", "h": "h = 10 cm"},
        "scaled_title": "Radius × 2",
        "prompt": "Compare two changes to Cylinder $S_{{{tag}}}$: (i) doubling only the radius $r$, versus (ii) doubling only the height $h$. Which statement is true?",
        "correct": "Doubling the radius multiplies volume by 4, whereas doubling the height only multiplies volume by 2",
        "distractors": [
            "Both doubling the radius and doubling the height multiply the volume by 2",
            "Doubling the height multiplies volume by 4, whereas doubling the radius multiplies volume by 2",
            "Doubling the radius multiplies volume by 8, whereas doubling the height multiplies volume by 4",
        ],
        "step1": "Doubling $r$ gives $\\pi(2r)^2 h$, which multiplies volume by $4$.",
        "step2": "Doubling $h$ gives $\\pi r^2(2h)$, which multiplies volume by $2$.",
    },
    {
        "case_key": "cyl_r_vs_h_triple",
        "solid_type": "cylinder",
        "scale_mode": "radius_only",
        "orig_dims": {"r": "r = 4 cm", "h": "h = 12 cm"},
        "scaled_dims": {"r": "r = 12 cm", "h": "h = 12 cm"},
        "scaled_title": "Radius × 3",
        "prompt": "Compare two changes to Cylinder $S_{{{tag}}}$: (i) tripling only the radius $r$, versus (ii) tripling only the height $h$. Which statement is true?",
        "correct": "Tripling the radius multiplies volume by 9, whereas tripling the height multiplies volume by 3",
        "distractors": [
            "Both tripling the radius and tripling the height multiply volume by 3",
            "Tripling the radius multiplies volume by 27, whereas tripling the height multiplies volume by 9",
            "Tripling the radius multiplies volume by 6, whereas tripling the height multiplies volume by 3",
        ],
        "step1": "Tripling $r$ gives $\\pi(3r)^2 h$, which multiplies volume by $9$.",
        "step2": "Tripling $h$ gives $\\pi r^2(3h)$, which multiplies volume by $3$.",
    },
    {
        "case_key": "prism_sa_vs_v_double",
        "solid_type": "rectangular_prism",
        "scale_mode": "all",
        "orig_dims": {"l": "l", "b": "b", "h": "h"},
        "scaled_dims": {"l": "2l", "b": "2b", "h": "2h"},
        "scaled_title": "All Dims × 2",
        "prompt": "All dimensions of Rectangular Prism $S_{{{tag}}}$ are doubled ($k = 2$). How do its surface area ($SA$) and volume ($V$) change?",
        "correct": "Surface area is multiplied by 4 (2^2) and volume is multiplied by 8 (2^3)",
        "distractors": [
            "Both surface area and volume are multiplied by 2",
            "Surface area is multiplied by 8 (2^3) and volume is multiplied by 4 (2^2)",
            "Both surface area and volume are multiplied by 8",
        ],
        "step1": "Surface area is $2\\text{D}$, so it scales by $2^2 = 4$.",
        "step2": "Volume is $3\\text{D}$, so it scales by $2^3 = 8$.",
    },
    {
        "case_key": "prism_sa_vs_v_triple",
        "solid_type": "rectangular_prism",
        "scale_mode": "all",
        "orig_dims": {"l": "l", "b": "b", "h": "h"},
        "scaled_dims": {"l": "3l", "b": "3b", "h": "3h"},
        "scaled_title": "All Dims × 3",
        "prompt": "All dimensions of Rectangular Prism $S_{{{tag}}}$ are tripled ($k = 3$). How do its surface area ($SA$) and volume ($V$) change?",
        "correct": "Surface area is multiplied by 9 (3^2) and volume is multiplied by 27 (3^3)",
        "distractors": [
            "Both surface area and volume are multiplied by 3",
            "Surface area is multiplied by 27 (3^3) and volume is multiplied by 9 (3^2)",
            "Surface area is multiplied by 6 and volume is multiplied by 9",
        ],
        "step1": "Surface area scales by $k^2$ (giving factor $9$).",
        "step2": "Volume scales by $k^3$ (giving factor $27$).",
    },
    {
        "case_key": "cyl_sa_vs_v_double",
        "solid_type": "cylinder",
        "scale_mode": "all",
        "orig_dims": {"r": "r", "h": "h"},
        "scaled_dims": {"r": "2r", "h": "2h"},
        "scaled_title": "All Dims × 2",
        "prompt": "Both the radius and height of Closed Cylinder $S_{{{tag}}}$ are doubled ($k = 2$). Compare the scaling of its total surface area and volume.",
        "correct": "Total surface area is multiplied by 4, while volume is multiplied by 8",
        "distractors": [
            "Total surface area is multiplied by 2, while volume is multiplied by 4",
            "Total surface area is multiplied by 8, while volume is multiplied by 4",
            "Both total surface area and volume are multiplied by 4",
        ],
        "step1": "Every surface area term in $2\\pi r^2 + 2\\pi rh$ scales by $2^2$ (factor $4$).",
        "step2": "Cylinder volume $\\pi r^2 h$ scales by $2^2 \\times 2$ (factor $8$).",
    },
    {
        "case_key": "cyl_sa_vs_v_triple",
        "solid_type": "cylinder",
        "scale_mode": "all",
        "orig_dims": {"r": "r", "h": "h"},
        "scaled_dims": {"r": "3r", "h": "3h"},
        "scaled_title": "All Dims × 3",
        "prompt": "Both the radius and height of Closed Cylinder $S_{{{tag}}}$ are tripled ($k = 3$). Compare the scaling of its total surface area and volume.",
        "correct": "Total surface area is multiplied by 9, while volume is multiplied by 27",
        "distractors": [
            "Total surface area is multiplied by 3, while volume is multiplied by 9",
            "Total surface area is multiplied by 27, while volume is multiplied by 9",
            "Both total surface area and volume are multiplied by 27",
        ],
        "step1": "Every surface area term in $2\\pi r^2 + 2\\pi rh$ scales by $3^2$ (factor $9$).",
        "step2": "Cylinder volume $\\pi r^2 h$ scales by $3^2 \\times 3$ (factor $27$).",
    },
)

# KP 4a(i): Volume difference (V_new - V_orig) when all dims scaled by k (v1, k, solid_type, unit)
_KP4_VOL_DIFF_POOL: tuple[tuple[int, int, str, str], ...] = (
    (22, 2, "rectangular_prism", "cm"),
    (28, 2, "cylinder", "cm"),
    (36, 2, "rectangular_prism", "cm"),
    (44, 2, "cylinder", "cm"),
    (52, 2, "rectangular_prism", "cm"),
    (64, 2, "cylinder", "cm"),
    (76, 2, "rectangular_prism", "cm"),
    (84, 2, "cylinder", "m"),
    (16, 3, "rectangular_prism", "cm"),
    (18, 3, "cylinder", "cm"),
    (24, 3, "rectangular_prism", "cm"),
    (32, 3, "cylinder", "m"),
)

# KP 4a(ii): Combined scaling on cylinder (r doubled, h halved -> x2; or r tripled, h halved -> x4,5)
# (v1, r_factor, h_half_bool, unit) -> keep all answers distinct & clean!
_KP4_COMBINED_POOL: tuple[tuple[int, int, bool, str], ...] = (
    (34, 2, True, "cm"),
    (42, 2, True, "cm"),
    (54, 2, True, "cm"),
    (68, 2, True, "cm"),
    (78, 2, True, "cm"),
    (86, 2, True, "cm"),
    (94, 2, True, "m"),
    (26, 3, True, "cm"),
    (32, 3, True, "cm"),
    (44, 3, True, "cm"),
    (56, 3, True, "cm"),
    (62, 3, True, "m"),
)

# KP 4a(iii): Deduce linear k from V_new / V_1 = k^3, then compute SA_new = k^2 * SA_1
# (v1, sa1, k, solid_type, unit)
_KP4_SA_FROM_VRATIO_POOL: tuple[tuple[int, int, int, str, str], ...] = (
    (18, 42, 2, "rectangular_prism", "cm"),
    (24, 52, 2, "cylinder", "cm"),
    (32, 64, 2, "rectangular_prism", "cm"),
    (46, 74, 2, "cylinder", "cm"),
    (54, 86, 2, "rectangular_prism", "cm"),
    (68, 94, 2, "cylinder", "cm"),
    (14, 38, 3, "rectangular_prism", "cm"),
    (16, 46, 3, "cylinder", "cm"),
    (20, 58, 3, "rectangular_prism", "cm"),
    (26, 66, 3, "cylinder", "cm"),
    (22, 48, 4, "rectangular_prism", "m"),
    (28, 56, 4, "cylinder", "m"),
)

# KP 4b: Multi-step deduction MCQ
_KP4_DEDUCTION_MCQ_POOL: tuple[dict[str, Any], ...] = (
    {
        "case_key": "prism_half_double_unchanged",
        "solid_type": "rectangular_prism",
        "scale_mode": "length_up_height_down",
        "orig_dims": {"l": "l", "b": "b", "h": "h"},
        "scaled_dims": {"l": "2l", "b": "b", "h": "0,5h"},
        "scaled_title": "l × 2, h ÷ 2",
        "prompt": "In Rectangular Prism $D_{{{tag}}}$, the length is doubled ($2l$), the height is halved ($0{{,}}5h$), and the breadth stays unchanged. What happens to the volume?",
        "correct": "The volume stays unchanged (multiplied by 2 x 0,5 = 1)",
        "distractors": [
            "The volume is doubled (multiplied by 2)",
            "The volume is halved (multiplied by 0,5)",
            "The volume is multiplied by 4",
        ],
        "step1": "$V_{\\text{new}} = (2l)(b)(0{,}5h)$",
        "step2": "Since $2 \\times 0{,}5 = 1$, the volume stays completely unchanged.",
    },
    {
        "case_key": "cyl_double_r_half_h",
        "solid_type": "cylinder",
        "scale_mode": "radius_up_height_down",
        "orig_dims": {"r": "r", "h": "h"},
        "scaled_dims": {"r": "2r", "h": "0,5h"},
        "scaled_title": "r × 2, h ÷ 2",
        "prompt": "In Right Cylinder $D_{{{tag}}}$, the radius is doubled ($2r$) while the height is halved ($0{{,}}5h$). What happens to the volume?",
        "correct": "The volume is doubled (multiplied by 2^2 x 0,5 = 2)",
        "distractors": [
            "The volume stays unchanged because doubling and halving cancel out",
            "The volume is multiplied by 4",
            "The volume is halved",
        ],
        "step1": "$V_{\\text{new}} = \\pi(2r)^2(0{,}5h)$",
        "step2": "Because $r$ is squared, $4 \\times 0{,}5 = 2$, so the volume doubles.",
    },
    {
        "case_key": "deduce_k_from_v27",
        "solid_type": "rectangular_prism",
        "scale_mode": "all",
        "orig_dims": {"l": "l", "b": "b", "h": "h"},
        "scaled_dims": {"l": "kl", "b": "kb", "h": "kh"},
        "scaled_title": "Volume × 27",
        "prompt": "All dimensions of Similar Prism $D_{{{tag}}}$ are multiplied by scale factor $k$. Its volume increases by a factor of $27$. What is $k$, and by what factor does surface area increase?",
        "correct": "k = 3, and surface area is multiplied by 9 (3^2)",
        "distractors": [
            "k = 9, and surface area is multiplied by 81",
            "k = 3, and surface area is multiplied by 3",
            "k = 27, and surface area is multiplied by 27",
        ],
        "step1": "Solve $k^3 = 27$ to get linear scale factor $k$ ($3$).",
        "step2": "Surface area scales by $k^2$ (factor $9$).",
    },
    {
        "case_key": "deduce_k_from_v8",
        "solid_type": "cylinder",
        "scale_mode": "all",
        "orig_dims": {"r": "r", "h": "h"},
        "scaled_dims": {"r": "kr", "h": "kh"},
        "scaled_title": "Volume × 8",
        "prompt": "All dimensions of Similar Cylinder $D_{{{tag}}}$ are multiplied by scale factor $k$, causing its volume to become $8$ times larger. What is $k$, and how does surface area change?",
        "correct": "k = 2, and surface area is multiplied by 4 (2^2)",
        "distractors": [
            "k = 4, and surface area is multiplied by 16",
            "k = 2, and surface area is multiplied by 2",
            "k = 8, and surface area is multiplied by 64",
        ],
        "step1": "Solve $k^3 = 8$ to find linear scale factor $k$ ($2$).",
        "step2": "Surface area scales by $k^2$ (factor $4$).",
    },
    {
        "case_key": "deduce_k_from_sa16",
        "solid_type": "cylinder",
        "scale_mode": "all",
        "orig_dims": {"r": "r", "h": "h"},
        "scaled_dims": {"r": "kr", "h": "kh"},
        "scaled_title": "SA × 16",
        "prompt": "All dimensions of Similar Cylinder $D_{{{tag}}}$ are multiplied by scale factor $k$, causing its total surface area to become $16$ times larger. By what factor does its volume increase?",
        "correct": "Volume is multiplied by 64 (since k = 4 and 4^3 = 64)",
        "distractors": [
            "Volume is multiplied by 16 (same factor as surface area)",
            "Volume is multiplied by 32 (2 x 16)",
            "Volume is multiplied by 48 (3 x 16)",
        ],
        "step1": "From $k^2 = 16$, find linear scale factor $k$ ($4$).",
        "step2": "Volume scales by $k^3$ (factor $64$).",
    },
    {
        "case_key": "pct_inc_double_all",
        "solid_type": "rectangular_prism",
        "scale_mode": "all",
        "orig_dims": {"l": "l", "b": "b", "h": "h"},
        "scaled_dims": {"l": "2l", "b": "2b", "h": "2h"},
        "scaled_title": "All Dims × 2",
        "prompt": "All three dimensions of Box $D_{{{tag}}}$ are doubled ($k = 2$). What is the percentage increase in its volume?",
        "correct": "700% increase (new volume is 800% of original, minus 100%)",
        "distractors": [
            "800% increase (since volume is multiplied by 8)",
            "100% increase (since each dimension increased by 100%)",
            "300% increase (since 2^2 - 1 = 3)",
        ],
        "step1": "Doubling all $3$ dimensions gives $V_{\\text{new}} = 8V_1$ ($800\\%$ of $V_1$).",
        "step2": "Subtract the original $100\\%$: $(8 - 1) \\times 100\\%$ gives a $700\\%$ increase.",
    },
)


def _check_scale_guards(ans: Decimal, traps: list[Decimal], label: str) -> None:
    ans_r = _round2(ans)
    for idx, t in enumerate(traps):
        t_r = _round2(t)
        assert abs(ans_r - t_r) >= Decimal("1.00"), (
            f"{NODE_ID}: trap[{idx}]={t_r} too close to canonical {ans_r} for {label}"
        )


# Import-time anti-spoiler and trap separation audits
for _v1, _k, _ in _KP2_PRISM_V1_POOL:
    assert _v1 not in _LESSON_FORBIDDEN_V1
    _ans = to_dec(_v1 * (_k**3))
    _check_scale_guards(_ans, [to_dec(_v1 * _k), to_dec(_v1 * _k * _k)], f"KP2p ({_v1},{_k})")

for _v1, _k, _m, _ in _KP2_CYL_V1_POOL:
    assert _v1 not in _LESSON_FORBIDDEN_V1
    if _m == "radius_only":
        _ans = to_dec(_v1 * (_k**2))
        _check_scale_guards(_ans, [to_dec(_v1 * _k), to_dec(_v1 * (_k**3))], f"KP2cr ({_v1},{_k})")
    else:
        _ans = to_dec(_v1 * (_k**3))
        _check_scale_guards(_ans, [to_dec(_v1 * _k), to_dec(_v1 * (_k**2))], f"KP2ca ({_v1},{_k})")

for _l, _b, _h, _k, _ in _KP2_DIMS_ALL_POOL + _KP2_DIMS_TWO_POOL:
    assert _l not in _LESSON_FORBIDDEN_L and _b not in _LESSON_FORBIDDEN_B and _h not in _LESSON_FORBIDDEN_H
    _v1 = _l * _b * _h
    assert _v1 not in _LESSON_FORBIDDEN_V1

for _v1, _k, _ in _KP3_CYL_RADIUS_POOL:
    assert _v1 not in _LESSON_FORBIDDEN_V1
    _ans = to_dec(_v1 * (_k**2))
    _check_scale_guards(_ans, [to_dec(_v1 * _k), to_dec(_v1 * (_k**3))], f"KP3cr ({_v1},{_k})")

for _sa1, _k, _, _ in _KP3_UNIFORM_SA_POOL:
    assert _sa1 not in _LESSON_FORBIDDEN_SA1
    _ans = to_dec(_sa1 * (_k**2))
    _check_scale_guards(_ans, [to_dec(_sa1 * _k), to_dec(_sa1 * (_k**3))], f"KP3sa ({_sa1},{_k})")

for _v1, _k, _, _ in _KP4_VOL_DIFF_POOL:
    assert _v1 not in _LESSON_FORBIDDEN_V1
    _ans = to_dec(_v1 * (_k**3 - 1))
    _check_scale_guards(_ans, [to_dec(_v1 * (_k - 1)), to_dec(_v1 * (_k**2 - 1))], f"KP4diff ({_v1},{_k})")

for _v1, _rf, _, _ in _KP4_COMBINED_POOL:
    assert _v1 not in _LESSON_FORBIDDEN_V1
    _ans = to_dec(_v1) * to_dec(_rf * _rf) / Decimal("2")
    _t_rad_lin = to_dec(_v1) * to_dec(_rf) / Decimal("2")
    _check_scale_guards(_ans, [_t_rad_lin], f"KP4comb ({_v1},{_rf})")

for _v1, _sa1, _k, _, _ in _KP4_SA_FROM_VRATIO_POOL:
    assert _v1 not in _LESSON_FORBIDDEN_V1 and _sa1 not in _LESSON_FORBIDDEN_SA1
    _ans = to_dec(_sa1 * (_k**2))
    _check_scale_guards(_ans, [to_dec(_sa1 * _k), to_dec(_sa1 * (_k**3))], f"KP4ratio ({_v1},{_sa1},{_k})")


def _sample_params(
    task_id: str,
    sub_variant: str | None,
    seed: int | None,
    rng: random.Random,
    occ: int,
) -> dict[str, Any]:
    eff_seed = seed if seed is not None else rng.randint(1, 9999)
    pool_occ = occ + 1

    if task_id == "scale3d_volume_factor_prism_mcq":
        item = pick_from_pool(_KP1_PRISM_MCQ_POOL, NODE_ID, seed, rng, salt=11, occ=pool_occ)
        tag = _specimen_tag(eff_seed, occ, 11)
        return {
            **item,
            "specimen_tag": tag,
            "rendered_prompt": item["prompt"].format(tag=tag),
            "target_label": item["correct"],
        }

    if task_id == "scale3d_volume_factor_cylinder_mcq":
        item = pick_from_pool(_KP1_CYL_MCQ_POOL, NODE_ID, seed, rng, salt=17, occ=pool_occ)
        tag = _specimen_tag(eff_seed, occ, 17)
        return {
            **item,
            "specimen_tag": tag,
            "rendered_prompt": item["prompt"].format(tag=tag),
            "target_label": item["correct"],
        }

    if task_id == "scale3d_new_volume_from_v1":
        sv = sub_variant if sub_variant in ("prism_all", "cyl_radius_or_all") else "prism_all"
        if sv == "prism_all":
            v1, k, unit = pick_from_pool(_KP2_PRISM_V1_POOL, NODE_ID, seed, rng, salt=23, occ=pool_occ)
            ans = to_dec(v1 * (k**3))
            return {
                "sub_variant": "prism_all",
                "solid_type": "rectangular_prism",
                "scale_mode": "all",
                "v1": v1,
                "k": k,
                "unit": unit,
                "ans_dec": ans,
                "ans_val": float(ans),
                "has_linear_trap": True,
                "trap_linear": float(v1 * k),
                "has_radius_trap": False,
                "trap_radius_linear": -999.0,
                "has_exp_trap": True,
                "trap_wrong_exp": float(v1 * (k**2)),
            }
        v1, k, mode, unit = pick_from_pool(_KP2_CYL_V1_POOL, NODE_ID, seed, rng, salt=29, occ=pool_occ)
        if mode == "radius_only":
            ans = to_dec(v1 * (k**2))
            return {
                "sub_variant": "cyl_radius_only",
                "solid_type": "cylinder",
                "scale_mode": "radius_only",
                "v1": v1,
                "k": k,
                "unit": unit,
                "ans_dec": ans,
                "ans_val": float(ans),
                "has_linear_trap": False,
                "trap_linear": -999.0,
                "has_radius_trap": True,
                "trap_radius_linear": float(v1 * k),
                "has_exp_trap": True,
                "trap_wrong_exp": float(v1 * (k**3)),
            }
        ans = to_dec(v1 * (k**3))
        return {
            "sub_variant": "cyl_all",
            "solid_type": "cylinder",
            "scale_mode": "all",
            "v1": v1,
            "k": k,
            "unit": unit,
            "ans_dec": ans,
            "ans_val": float(ans),
            "has_linear_trap": True,
            "trap_linear": float(v1 * k),
            "has_radius_trap": False,
            "trap_radius_linear": -999.0,
            "has_exp_trap": True,
            "trap_wrong_exp": float(v1 * (k**2)),
        }

    if task_id == "scale3d_new_volume_from_dims":
        sv = sub_variant if sub_variant in ("all_dims", "two_dims") else "all_dims"
        if sv == "all_dims":
            l_v, b_v, h_v, k, unit = pick_from_pool(
                _KP2_DIMS_ALL_POOL, NODE_ID, seed, rng, salt=31, occ=pool_occ
            )
            v1 = l_v * b_v * h_v
            ans = to_dec(v1 * (k**3))
            return {
                "sub_variant": "all_dims",
                "scale_mode": "all",
                "l": l_v,
                "b": b_v,
                "h": h_v,
                "v1": v1,
                "k": k,
                "unit": unit,
                "ans_dec": ans,
                "ans_val": float(ans),
                "has_linear_trap": True,
                "trap_linear": float(v1 * k),
                "has_exp_trap": True,
                "trap_wrong_exp": float(v1 * (k**2)),
            }
        l_v, b_v, h_v, k, unit = pick_from_pool(
            _KP2_DIMS_TWO_POOL, NODE_ID, seed, rng, salt=37, occ=pool_occ
        )
        v1 = l_v * b_v * h_v
        ans = to_dec(v1 * (k**2))
        return {
            "sub_variant": "two_dims",
            "scale_mode": "two_dims",
            "l": l_v,
            "b": b_v,
            "h": h_v,
            "v1": v1,
            "k": k,
            "unit": unit,
            "ans_dec": ans,
            "ans_val": float(ans),
            "has_linear_trap": True,
            "trap_linear": float(v1 * k),
            "has_exp_trap": True,
            "trap_wrong_exp": float(v1 * (k**3)),
        }

    if task_id == "scale3d_cylinder_radius_vs_height_numeric":
        sv = sub_variant if sub_variant in ("cyl_radius_only", "uniform_sa") else "cyl_radius_only"
        if sv == "cyl_radius_only":
            v1, k, unit = pick_from_pool(_KP3_CYL_RADIUS_POOL, NODE_ID, seed, rng, salt=41, occ=pool_occ)
            ans = to_dec(v1 * (k**2))
            return {
                "sub_variant": "cyl_radius_only",
                "solid_type": "cylinder",
                "scale_mode": "radius_only",
                "orig_val": v1,
                "k": k,
                "unit": unit,
                "ans_dec": ans,
                "ans_val": float(ans),
                "has_linear_trap": False,
                "trap_linear": -999.0,
                "has_radius_trap": True,
                "trap_radius_linear": float(v1 * k),
                "has_exp_trap": True,
                "trap_wrong_exp": float(v1 * (k**3)),
            }
        sa1, k, stype, unit = pick_from_pool(
            _KP3_UNIFORM_SA_POOL, NODE_ID, seed, rng, salt=43, occ=pool_occ
        )
        ans = to_dec(sa1 * (k**2))
        return {
            "sub_variant": "uniform_sa",
            "solid_type": stype,
            "scale_mode": "all",
            "orig_val": sa1,
            "k": k,
            "unit": unit,
            "ans_dec": ans,
            "ans_val": float(ans),
            "has_linear_trap": True,
            "trap_linear": float(sa1 * k),
            "has_radius_trap": False,
            "trap_radius_linear": -999.0,
            "has_exp_trap": True,
            "trap_wrong_exp": float(sa1 * (k**3)),
        }

    if task_id == "scale3d_sa_vs_volume_contrast_mcq":
        item = pick_from_pool(_KP3_CONTRAST_MCQ_POOL, NODE_ID, seed, rng, salt=47, occ=pool_occ)
        tag = _specimen_tag(eff_seed, occ, 47)
        return {
            **item,
            "specimen_tag": tag,
            "rendered_prompt": item["prompt"].format(tag=tag),
            "target_label": item["correct"],
        }

    if task_id == "scale3d_volume_difference_and_mixed_scaling":
        sv = (
            sub_variant
            if sub_variant in ("volume_difference", "combined_half_double", "sa_from_vol_ratio")
            else "volume_difference"
        )
        if sv == "volume_difference":
            v1, k, stype, unit = pick_from_pool(
                _KP4_VOL_DIFF_POOL, NODE_ID, seed, rng, salt=53, occ=pool_occ
            )
            v_new = v1 * (k**3)
            ans = to_dec(v_new - v1)
            return {
                "sub_variant": "volume_difference",
                "solid_type": stype,
                "scale_mode": "all",
                "v1": v1,
                "v_new": v_new,
                "k": k,
                "unit": unit,
                "ans_dec": ans,
                "ans_val": float(ans),
                "has_linear_trap": True,
                "trap_linear": float(v1 * (k - 1)),
                "has_radius_trap": False,
                "trap_radius_linear": -999.0,
                "has_exp_trap": True,
                "trap_wrong_exp": float(v1 * (k**2 - 1)),
            }
        if sv == "combined_half_double":
            v1, rf, _, unit = pick_from_pool(
                _KP4_COMBINED_POOL, NODE_ID, seed, rng, salt=59, occ=pool_occ
            )
            ans = to_dec(v1) * to_dec(rf * rf) / Decimal("2")
            t_rad_lin = to_dec(v1) * to_dec(rf) / Decimal("2")
            return {
                "sub_variant": "combined_half_double",
                "solid_type": "cylinder",
                "scale_mode": "radius_up_height_down",
                "v1": v1,
                "k": rf,
                "unit": unit,
                "ans_dec": ans,
                "ans_val": float(ans),
                "has_linear_trap": False,
                "trap_linear": -999.0,
                "has_radius_trap": True,
                "trap_radius_linear": float(t_rad_lin),
                "has_exp_trap": False,
                "trap_wrong_exp": -999.0,
            }
        v1, sa1, k, stype, unit = pick_from_pool(
            _KP4_SA_FROM_VRATIO_POOL, NODE_ID, seed, rng, salt=61, occ=pool_occ
        )
        v2 = v1 * (k**3)
        ans = to_dec(sa1 * (k**2))
        return {
            "sub_variant": "sa_from_vol_ratio",
            "solid_type": stype,
            "scale_mode": "all",
            "v1": v1,
            "v2": v2,
            "sa1": sa1,
            "k": k,
            "unit": unit,
            "ans_dec": ans,
            "ans_val": float(ans),
            "has_linear_trap": True,
            "trap_linear": float(sa1 * k),
            "has_radius_trap": False,
            "trap_radius_linear": -999.0,
            "has_exp_trap": True,
            "trap_wrong_exp": float(sa1 * (k**3)),
        }

    # scale3d_mixed_comparison_and_pct_mcq
    item = pick_from_pool(_KP4_DEDUCTION_MCQ_POOL, NODE_ID, seed, rng, salt=67, occ=pool_occ)
    tag = _specimen_tag(eff_seed, occ, 67)
    return {
        **item,
        "specimen_tag": tag,
        "rendered_prompt": item["prompt"].format(tag=tag),
        "target_label": item["correct"],
    }


def _render_problem(
    task_id: str,
    params: dict[str, Any],
    rng: random.Random,
) -> dict[str, Any]:
    if task_id in (
        "scale3d_volume_factor_prism_mcq",
        "scale3d_volume_factor_cylinder_mcq",
        "scale3d_sa_vs_volume_contrast_mcq",
        "scale3d_mixed_comparison_and_pct_mcq",
    ):
        stype = (
            "rectangular_prism"
            if task_id == "scale3d_volume_factor_prism_mcq"
            else (
                "cylinder"
                if task_id == "scale3d_volume_factor_cylinder_mcq"
                else params["solid_type"]
            )
        )
        diagram = build_scaling_comparison_diagram(
            stype,
            params["orig_dims"],
            params["scaled_dims"],
            orig_title="Original",
            scaled_title=params["scaled_title"],
            scale_mode=params["scale_mode"],
        )
        correct = params["correct"]
        mc_options, correct_opt = build_mc_options(correct, params["distractors"], rng, wrap_math=False)
        steps = [params["step1"], params["step2"]]
        misconceptions = {
            opt.option_id: "Check which dimensions changed and apply the exact exponent: radius is squared in cylinder volume, surface area scales by k^2, and uniform 3D volume scales by k^3."
            for opt in mc_options
            if opt.option_id != correct_opt
        }
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex="Write the formula ($V = lbh$ or $V = \\pi r^2 h$) and substitute each scaled dimension inside brackets.",
                expected_sub_answer_exprs=[correct_opt],
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex="Multiply the numerical factors together (remember to square the radius factor on a cylinder, and compare $k^2$ for $SA$ with $k^3$ for $V$).",
                expected_sub_answer_exprs=[correct_opt],
            ),
        ]
        return {
            "prompt": params["rendered_prompt"],
            "target_list": [correct],
            "steps": steps,
            "diagram": diagram,
            "mc_options": mc_options,
            "correct_opt": correct_opt,
            "misconceptions": misconceptions,
            "socratic": socratic,
        }

    unit = params["unit"]
    ans_dec: Decimal = params["ans_dec"]
    canon = format_sa_canonical(ans_dec, decimals=2, strip_trailing_zeros=True)
    ans_ltx = format_sa_latex(ans_dec, decimals=2, strip_trailing_zeros=True)

    if task_id == "scale3d_new_volume_from_v1":
        sv = params["sub_variant"]
        v1, k = params["v1"], params["k"]
        k_word = {2: "doubled", 3: "tripled", 4: "multiplied by $4$"}[k]
        if sv == "prism_all":
            diagram = build_scaling_comparison_diagram(
                "rectangular_prism",
                {"l": "l", "b": "b", "h": "h"},
                {"l": f"{k}l", "b": f"{k}b", "h": f"{k}h"},
                orig_title="Original",
                scaled_title=f"All Dims × {k}",
                scale_mode="all",
            )
            prompt = (
                f"A rectangular prism has original volume $V_1 = {format_sa_latex(v1)}\\text{{ {unit}}}^3$. "
                f"All three of its dimensions are {k_word} ($k = {k}$). Calculate its new volume "
                f"$V_{{\\text{{new}}}}$ (in $\\text{{{unit}}}^3$). Enter the numeric value only."
            )
            steps = [
                "$V_{\\text{new}} = k^3 \\times V_1$",
                f"$V_{{\\text{{new}}}} = {k}^3 \\times {format_sa_latex(v1)}$",
                f"$V_{{\\text{{new}}}} = {k ** 3} \\times {format_sa_latex(v1)}$",
                f"$V_{{\\text{{new}}}} = {ans_ltx}\\text{{ {unit}}}^3$",
            ]
            distractors = [v1 * k, v1 * (k**2), v1 + (k**3)]
            misconceptions = {
                str(v1 * k): f"Scaling all $3$ dimensions by ${k}$ multiplies volume by ${k}^3 = {k**3}$, not ${k}$.",
                str(v1 * (k**2)): f"Volume is $3\\text{{D}}$ (not $2\\text{{D}}$ area): multiply by ${k}^3 = {k**3}$, not ${k}^2$.",
            }
            h1 = f"Scaling all three linear dimensions by ${k}$ multiplies volume by $k^3 = {k}^3$."
        elif sv == "cyl_radius_only":
            diagram = build_scaling_comparison_diagram(
                "cylinder",
                {"r": "r", "h": "h"},
                {"r": f"{k}r", "h": "h"},
                orig_title="Original",
                scaled_title=f"Radius × {k}",
                scale_mode="radius_only",
            )
            prompt = (
                f"A right circular cylinder has original volume $V_1 = {format_sa_latex(v1)}\\text{{ {unit}}}^3$. "
                f"Only its radius $r$ is {k_word} ($k = {k}$), while its height stays unchanged. "
                f"Calculate its new volume $V_{{\\text{{new}}}}$ (in $\\text{{{unit}}}^3$). Enter the numeric value only."
            )
            steps = [
                "$V_{\\text{new}} = k^2 \\times V_1$",
                f"$V_{{\\text{{new}}}} = {k}^2 \\times {format_sa_latex(v1)}$",
                f"$V_{{\\text{{new}}}} = {k ** 2} \\times {format_sa_latex(v1)}$",
                f"$V_{{\\text{{new}}}} = {ans_ltx}\\text{{ {unit}}}^3$",
            ]
            distractors = [v1 * k, v1 * (k**3), v1 * (k + 2)]
            misconceptions = {
                str(v1 * k): f"Radius is squared in $V = \\pi r^2 h$: scaling $r$ by ${k}$ multiplies volume by ${k}^2 = {k**2}$, not ${k}$.",
                str(v1 * (k**3)): f"Only the radius changed (height stayed fixed), so multiply by ${k}^2 = {k**2}$, not ${k}^3$.",
            }
            h1 = f"Because $r$ is squared in $V = \\pi r^2 h$ and $h$ is unchanged, multiply $V_1$ by ${k}^2$."
        else:
            diagram = build_scaling_comparison_diagram(
                "cylinder",
                {"r": "r", "h": "h"},
                {"r": f"{k}r", "h": f"{k}h"},
                orig_title="Original",
                scaled_title=f"Both r & h × {k}",
                scale_mode="all",
            )
            prompt = (
                f"A right circular cylinder has original volume $V_1 = {format_sa_latex(v1)}\\text{{ {unit}}}^3$. "
                f"Both its radius and its height are {k_word} ($k = {k}$). Calculate its new volume "
                f"$V_{{\\text{{new}}}}$ (in $\\text{{{unit}}}^3$). Enter the numeric value only."
            )
            steps = [
                "$V_{\\text{new}} = k^3 \\times V_1$",
                f"$V_{{\\text{{new}}}} = {k}^3 \\times {format_sa_latex(v1)}$",
                f"$V_{{\\text{{new}}}} = {k ** 3} \\times {format_sa_latex(v1)}$",
                f"$V_{{\\text{{new}}}} = {ans_ltx}\\text{{ {unit}}}^3$",
            ]
            distractors = [v1 * k, v1 * (k**2), v1 * (2 * k)]
            misconceptions = {
                str(v1 * k): f"Scaling both $r$ and $h$ by ${k}$ multiplies volume by ${k}^2 \\times {k} = {k**3}$, not ${k}$.",
                str(v1 * (k**2)): f"Include the height factor too: ${k}^2 \\times {k} = {k**3}$, not ${k}^2$.",
            }
            h1 = f"Scaling both $r$ and $h$ by ${k}$ multiplies cylinder volume by ${k}^2 \\times {k} = {k}^3$."

        mc_options, correct_opt = build_numeric_mc_options(
            ans_dec, distractors, rng, unit_latex=f"\\text{{ {unit}}}^3", decimals=0
        )
        socratic = [
            SocraticStepServerOnly(step_index=0, hint_sa_latex=h1, expected_sub_answer_exprs=[canon]),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex=f"Multiply the original volume $V_1 = {format_sa_latex(v1)}$ by the volume scale factor.",
                expected_sub_answer_exprs=[canon],
            ),
        ]
        return {
            "prompt": prompt,
            "target_list": [canon],
            "steps": steps,
            "diagram": diagram,
            "mc_options": mc_options,
            "correct_opt": correct_opt,
            "misconceptions": misconceptions,
            "socratic": socratic,
        }

    if task_id == "scale3d_new_volume_from_dims":
        l_v, b_v, h_v, v1, k = params["l"], params["b"], params["h"], params["v1"], params["k"]
        sv = params["sub_variant"]
        k_word = "doubled" if k == 2 else "tripled"
        if sv == "all_dims":
            diagram = build_scaling_comparison_diagram(
                "rectangular_prism",
                {
                    "l": format_sa_dim(l_v, unit),
                    "b": format_sa_dim(b_v, unit),
                    "h": format_sa_dim(h_v, unit),
                },
                {
                    "l": format_sa_dim(l_v * k, unit),
                    "b": format_sa_dim(b_v * k, unit),
                    "h": format_sa_dim(h_v * k, unit),
                },
                orig_title="Original",
                scaled_title=f"All Dims × {k}",
                scale_mode="all",
            )
            prompt = (
                f"A rectangular prism has original dimensions $l = {l_v}\\text{{ {unit}}}$, "
                f"$b = {b_v}\\text{{ {unit}}}$, and $h = {h_v}\\text{{ {unit}}}$. "
                f"All three dimensions are {k_word} ($k = {k}$). Calculate its new volume "
                f"$V_{{\\text{{new}}}}$ (in $\\text{{{unit}}}^3$). Enter the numeric value only."
            )
            steps = [
                f"$V_1 = {l_v} \\times {b_v} \\times {h_v}$",
                f"$V_1 = {format_sa_latex(v1)}\\text{{ {unit}}}^3$",
                f"$V_{{\\text{{new}}}} = {k}^3 \\times {format_sa_latex(v1)}$",
                f"$V_{{\\text{{new}}}} = {ans_ltx}\\text{{ {unit}}}^3$",
            ]
            distractors = [v1 * k, v1 * (k**2), v1]
            misconceptions = {
                str(v1 * k): f"Scaling all $3$ dimensions by ${k}$ multiplies volume by ${k}^3 = {k**3}$, not ${k}$.",
                str(v1 * (k**2)): f"All $3$ dimensions scaled, so multiply $V_1$ by ${k}^3 = {k**3}$, not ${k}^2$.",
            }
            h1 = f"First find $V_1 = {l_v} \\times {b_v} \\times {h_v}$, then multiply by ${k}^3$ (or multiply ${l_v*k} \\times {b_v*k} \\times {h_v*k}$)."
        else:
            diagram = build_scaling_comparison_diagram(
                "rectangular_prism",
                {
                    "l": format_sa_dim(l_v, unit),
                    "b": format_sa_dim(b_v, unit),
                    "h": format_sa_dim(h_v, unit),
                },
                {
                    "l": format_sa_dim(l_v * k, unit),
                    "b": format_sa_dim(b_v * k, unit),
                    "h": format_sa_dim(h_v, unit),
                },
                orig_title="Original",
                scaled_title=f"l & b × {k}",
                scale_mode="two_dims",
            )
            prompt = (
                f"A rectangular prism has original dimensions $l = {l_v}\\text{{ {unit}}}$, "
                f"$b = {b_v}\\text{{ {unit}}}$, and $h = {h_v}\\text{{ {unit}}}$. "
                f"Only the length and breadth are {k_word} ($k = {k}$), while the height stays "
                f"${h_v}\\text{{ {unit}}}$. Calculate its new volume $V_{{\\text{{new}}}}$ "
                f"(in $\\text{{{unit}}}^3$). Enter the numeric value only."
            )
            steps = [
                f"$V_1 = {l_v} \\times {b_v} \\times {h_v}$",
                f"$V_1 = {format_sa_latex(v1)}\\text{{ {unit}}}^3$",
                f"$V_{{\\text{{new}}}} = {k}^2 \\times {format_sa_latex(v1)}$",
                f"$V_{{\\text{{new}}}} = {ans_ltx}\\text{{ {unit}}}^3$",
            ]
            distractors = [v1 * k, v1 * (k**3), v1]
            misconceptions = {
                str(v1 * k): f"Two dimensions scaled by ${k}$, so volume scales by ${k}^2 = {k**2}$, not ${k}$.",
                str(v1 * (k**3)): f"Height stayed unchanged, so volume scales by ${k}^2 = {k**2}$, not ${k}^3$.",
            }
            h1 = f"Only $2$ dimensions changed ($l$ and $b$), so compute $V_1 = {l_v} \\times {b_v} \\times {h_v}$ and multiply by ${k}^2$."

        mc_options, correct_opt = build_numeric_mc_options(
            ans_dec, distractors, rng, unit_latex=f"\\text{{ {unit}}}^3", decimals=0
        )
        socratic = [
            SocraticStepServerOnly(step_index=0, hint_sa_latex=h1, expected_sub_answer_exprs=[canon]),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex=f"Evaluate $V_1 = {format_sa_latex(v1)}$ and apply the exact scale factor.",
                expected_sub_answer_exprs=[canon],
            ),
        ]
        return {
            "prompt": prompt,
            "target_list": [canon],
            "steps": steps,
            "diagram": diagram,
            "mc_options": mc_options,
            "correct_opt": correct_opt,
            "misconceptions": misconceptions,
            "socratic": socratic,
        }

    if task_id == "scale3d_cylinder_radius_vs_height_numeric":
        sv = params["sub_variant"]
        orig_v, k = params["orig_val"], params["k"]
        k_word = {2: "doubled", 3: "tripled", 4: "multiplied by $4$"}[k]
        if sv == "cyl_radius_only":
            diagram = build_scaling_comparison_diagram(
                "cylinder",
                {"r": "r", "h": "h"},
                {"r": f"{k}r", "h": "h"},
                orig_title="Original",
                scaled_title=f"Radius × {k}",
                scale_mode="radius_only",
            )
            prompt = (
                f"A right circular cylinder has original volume $V_1 = {format_sa_latex(orig_v)}\\text{{ {unit}}}^3$. "
                f"Its radius is {k_word} ($r \\to {k}r$) while its height $h$ remains unchanged. "
                f"Calculate the new volume $V_{{\\text{{new}}}}$ (in $\\text{{{unit}}}^3$). Enter the numeric value only."
            )
            steps = [
                "$V_{\\text{new}} = k^2 \\times V_1$",
                f"$V_{{\\text{{new}}}} = {k}^2 \\times {format_sa_latex(orig_v)}$",
                f"$V_{{\\text{{new}}}} = {k ** 2} \\times {format_sa_latex(orig_v)}$",
                f"$V_{{\\text{{new}}}} = {ans_ltx}\\text{{ {unit}}}^3$",
            ]
            unit_mc = f"\\text{{ {unit}}}^3"
            misconceptions = {
                str(orig_v * k): f"Radius is squared in $V = \\pi r^2 h$: scaling $r$ by ${k}$ multiplies volume by ${k}^2 = {k**2}$, not ${k}$.",
                str(orig_v * (k**3)): f"Height stayed constant, so cylinder volume scales by ${k}^2 = {k**2}$, not ${k}^3$.",
            }
            h1 = f"Because $r$ is squared in $V = \\pi r^2 h$ while $h$ stays fixed, multiply $V_1$ by ${k}^2$."
        else:
            stype = params["solid_type"]
            solid_word = "closed right cylinder" if stype == "cylinder" else "closed rectangular prism"
            dims_o = {"r": "r", "h": "h"} if stype == "cylinder" else {"l": "l", "b": "b", "h": "h"}
            dims_s = (
                {"r": f"{k}r", "h": f"{k}h"}
                if stype == "cylinder"
                else {"l": f"{k}l", "b": f"{k}b", "h": f"{k}h"}
            )
            diagram = build_scaling_comparison_diagram(
                stype,
                dims_o,
                dims_s,
                orig_title="Original",
                scaled_title=f"All Dims × {k}",
                scale_mode="all",
            )
            prompt = (
                f"A {solid_word} has original total surface area $SA_1 = {format_sa_latex(orig_v)}\\text{{ {unit}}}^2$. "
                f"All of its linear dimensions are {k_word} ($k = {k}$). Calculate its new total "
                f"surface area $SA_{{\\text{{new}}}}$ (in $\\text{{{unit}}}^2$). Enter the numeric value only."
            )
            steps = [
                "$SA_{\\text{new}} = k^2 \\times SA_1$",
                f"$SA_{{\\text{{new}}}} = {k}^2 \\times {format_sa_latex(orig_v)}$",
                f"$SA_{{\\text{{new}}}} = {k ** 2} \\times {format_sa_latex(orig_v)}$",
                f"$SA_{{\\text{{new}}}} = {ans_ltx}\\text{{ {unit}}}^2$",
            ]
            unit_mc = f"\\text{{ {unit}}}^2"
            misconceptions = {
                str(orig_v * k): f"Surface area is $2\\text{{D}}$: scaling all dimensions by ${k}$ multiplies $SA$ by ${k}^2 = {k**2}$, not ${k}$.",
                str(orig_v * (k**3)): f"Volume scales by ${k}^3$, but surface area scales by ${k}^2 = {k**2}$.",
            }
            h1 = f"Surface area is $2\\text{{D}}$, so scaling all linear dimensions by ${k}$ multiplies $SA_1$ by ${k}^2$."

        mc_options, correct_opt = build_numeric_mc_options(
            ans_dec,
            [orig_v * k, orig_v * (k**3), orig_v * (k + 1)],
            rng,
            unit_latex=unit_mc,
            decimals=0,
        )
        socratic = [
            SocraticStepServerOnly(step_index=0, hint_sa_latex=h1, expected_sub_answer_exprs=[canon]),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex=f"Compute ${k}^2 \\times {format_sa_latex(orig_v)}$.",
                expected_sub_answer_exprs=[canon],
            ),
        ]
        return {
            "prompt": prompt,
            "target_list": [canon],
            "steps": steps,
            "diagram": diagram,
            "mc_options": mc_options,
            "correct_opt": correct_opt,
            "misconceptions": misconceptions,
            "socratic": socratic,
        }

    # scale3d_volume_difference_and_mixed_scaling
    sv = params["sub_variant"]
    if sv == "volume_difference":
        v1, v_new, k = params["v1"], params["v_new"], params["k"]
        stype = params["solid_type"]
        k_word = "doubled" if k == 2 else "tripled"
        solid_word = "right cylinder" if stype == "cylinder" else "rectangular prism"
        dims_o = {"r": "r", "h": "h"} if stype == "cylinder" else {"l": "l", "b": "b", "h": "h"}
        dims_s = (
            {"r": f"{k}r", "h": f"{k}h"}
            if stype == "cylinder"
            else {"l": f"{k}l", "b": f"{k}b", "h": f"{k}h"}
        )
        diagram = build_scaling_comparison_diagram(
            stype,
            dims_o,
            dims_s,
            orig_title="Original",
            scaled_title=f"All Dims × {k}",
            scale_mode="all",
        )
        prompt = (
            f"A {solid_word} has original volume $V_1 = {format_sa_latex(v1)}\\text{{ {unit}}}^3$. "
            f"All of its dimensions are {k_word} ($k = {k}$). Calculate the increase in volume "
            f"($V_{{\\text{{new}}}} - V_1$, in $\\text{{{unit}}}^3$). Enter the numeric value only."
        )
        steps = [
            f"$V_{{\\text{{new}}}} = {k}^3 \\times {format_sa_latex(v1)}$",
            f"$V_{{\\text{{new}}}} = {format_sa_latex(v_new)}\\text{{ {unit}}}^3$",
            f"$\\text{{Increase}} = {format_sa_latex(v_new)} - {format_sa_latex(v1)}$",
            f"$\\text{{Increase}} = {ans_ltx}\\text{{ {unit}}}^3$",
        ]
        mc_options, correct_opt = build_numeric_mc_options(
            ans_dec,
            [v_new, v1 * (k - 1), v1 * (k**2 - 1)],
            rng,
            unit_latex=f"\\text{{ {unit}}}^3",
            decimals=0,
        )
        misconceptions = {
            str(v_new): "That is the new volume $V_{\\text{new}}$; subtract the original volume $V_1$ to find the increase.",
            str(v1 * (k - 1)): f"All $3$ dimensions scaled by ${k}$, so $V_{{\\text{{new}}}} = {k}^3 V_1$, not ${k}V_1$.",
            str(v1 * (k**2 - 1)): f"Volume scales by ${k}^3 = {k**3}$ (not ${k}^2$) before subtracting $V_1$.",
        }
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex=f"First find the new volume using $V_{{\\text{{new}}}} = {k}^3 \\times {format_sa_latex(v1)}$.",
                expected_sub_answer_exprs=[canon],
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex=f"Now subtract the original volume $V_1 = {format_sa_latex(v1)}$ from $V_{{\\text{{new}}}}$.",
                expected_sub_answer_exprs=[canon],
            ),
        ]
        return {
            "prompt": prompt,
            "target_list": [canon],
            "steps": steps,
            "diagram": diagram,
            "mc_options": mc_options,
            "correct_opt": correct_opt,
            "misconceptions": misconceptions,
            "socratic": socratic,
        }

    if sv == "combined_half_double":
        v1, rf = params["v1"], params["k"]
        r_word = "doubled" if rf == 2 else "tripled"
        factor_dec = to_dec(rf * rf) / Decimal("2")
        diagram = build_scaling_comparison_diagram(
            "cylinder",
            {"r": "r", "h": "h"},
            {"r": f"{rf}r", "h": "0,5h"},
            orig_title="Original",
            scaled_title=f"r × {rf}, h ÷ 2",
            scale_mode="radius_up_height_down",
        )
        prompt = (
            f"A right circular cylinder has original volume $V_1 = {format_sa_latex(v1)}\\text{{ {unit}}}^3$. "
            f"Its radius is {r_word} (${rf}r$) while its height is halved ($0{{,}}5h$). "
            f"Calculate its new volume $V_{{\\text{{new}}}}$ (in $\\text{{{unit}}}^3$). Enter the numeric value only."
        )
        steps = [
            f"$V_{{\\text{{new}}}} = {rf}^2 \\times \\dfrac{{1}}{{2}} \\times {format_sa_latex(v1)}$",
            f"$V_{{\\text{{new}}}} = {format_sa_latex(factor_dec)} \\times {format_sa_latex(v1)}$",
            f"$V_{{\\text{{new}}}} = {ans_ltx}\\text{{ {unit}}}^3$",
        ]
        t_rad_lin = to_dec(params["trap_radius_linear"])
        mc_options, correct_opt = build_numeric_mc_options(
            ans_dec,
            [t_rad_lin, to_dec(v1 * (rf**2)), to_dec(v1) / Decimal("2")],
            rng,
            unit_latex=f"\\text{{ {unit}}}^3",
            decimals=1,
            strip_trailing_zeros=True,
        )
        misconceptions = {
            format_sa_canonical(t_rad_lin, decimals=2, strip_trailing_zeros=True): (
                f"Square the radius factor (${rf}^2 = {rf**2}$) before multiplying by the height factor $0{{,}}5$."
            ),
        }
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex=f"In $V = \\pi r^2 h$, square the radius factor (${rf}^2$) and multiply by the height factor ($\\dfrac{{1}}{{2}}$).",
                expected_sub_answer_exprs=[canon],
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex=f"Multiply the combined factor ${format_sa_latex(factor_dec)}$ by $V_1 = {format_sa_latex(v1)}$.",
                expected_sub_answer_exprs=[canon],
            ),
        ]
        return {
            "prompt": prompt,
            "target_list": [canon],
            "steps": steps,
            "diagram": diagram,
            "mc_options": mc_options,
            "correct_opt": correct_opt,
            "misconceptions": misconceptions,
            "socratic": socratic,
        }

    # sa_from_vol_ratio
    v1, v2, sa1, k = params["v1"], params["v2"], params["sa1"], params["k"]
    stype = params["solid_type"]
    solid_word = "right cylinder" if stype == "cylinder" else "rectangular prism"
    dims_o = {"r": "r", "h": "h"} if stype == "cylinder" else {"l": "l", "b": "b", "h": "h"}
    dims_s = (
        {"r": "kr", "h": "kh"}
        if stype == "cylinder"
        else {"l": "kl", "b": "kb", "h": "kh"}
    )
    diagram = build_scaling_comparison_diagram(
        stype,
        dims_o,
        dims_s,
        orig_title="Original",
        scaled_title=f"V × {k ** 3}",
        scale_mode="all",
    )
    prompt = (
        f"All linear dimensions of a {solid_word} are multiplied by the same scale factor $k$. "
        f"Its volume grows from $V_1 = {format_sa_latex(v1)}\\text{{ {unit}}}^3$ to "
        f"$V_2 = {format_sa_latex(v2)}\\text{{ {unit}}}^3$. If its original surface area was "
        f"$SA_1 = {format_sa_latex(sa1)}\\text{{ {unit}}}^2$, calculate its new surface area "
        f"$SA_{{\\text{{new}}}}$ (in $\\text{{{unit}}}^2$). Enter the numeric value only."
    )
    steps = [
        f"$k^3 = \\dfrac{{{format_sa_latex(v2)}}}{{{format_sa_latex(v1)}}}$",
        f"$k^3 = {k ** 3}$",
        f"$k = {k}$",
        f"$SA_{{\\text{{new}}}} = {k}^2 \\times {format_sa_latex(sa1)}$",
        f"$SA_{{\\text{{new}}}} = {ans_ltx}\\text{{ {unit}}}^2$",
    ]
    mc_options, correct_opt = build_numeric_mc_options(
        ans_dec,
        [sa1 * k, sa1 * (k**3), sa1 * (k + 1)],
        rng,
        unit_latex=f"\\text{{ {unit}}}^2",
        decimals=0,
    )
    misconceptions = {
        str(sa1 * k): f"Once you find $k = {k}$, surface area scales by $k^2 = {k**2}$, not linearly by ${k}$.",
        str(sa1 * (k**3)): f"Volume grew by $k^3 = {k**3}$, but surface area grows by $k^2 = {k**2}$.",
    }
    socratic = [
        SocraticStepServerOnly(
            step_index=0,
            hint_sa_latex=f"First find $k^3 = \\dfrac{{{format_sa_latex(v2)}}}{{{format_sa_latex(v1)}}}$ and take the cube root to find linear scale factor $k$.",
            expected_sub_answer_exprs=[canon],
        ),
        SocraticStepServerOnly(
            step_index=1,
            hint_sa_latex=f"Surface area scales by $k^2$: multiply $SA_1 = {format_sa_latex(sa1)}$ by $k^2$.",
            expected_sub_answer_exprs=[canon],
        ),
    ]
    return {
        "prompt": prompt,
        "target_list": [canon],
        "steps": steps,
        "diagram": diagram,
        "mc_options": mc_options,
        "correct_opt": correct_opt,
        "misconceptions": misconceptions,
        "socratic": socratic,
    }


def _build_worked_example(
    task_id: str,
    kp_level: int,
    we_params: dict[str, Any],
    we_rng: random.Random,
    spec_title: str,
) -> InteractiveWorkedExample:
    we_rendered = _render_problem(task_id, we_params, we_rng)
    rule_summary = _RULE_SUMMARY_BY_KP[kp_level]

    if task_id in (
        "scale3d_volume_factor_prism_mcq",
        "scale3d_volume_factor_cylinder_mcq",
        "scale3d_sa_vs_volume_contrast_mcq",
        "scale3d_mixed_comparison_and_pct_mcq",
    ):
        lbl_map = {
            "scale3d_volume_factor_prism_mcq": "Volume scaling factor",
            "scale3d_volume_factor_cylinder_mcq": "Volume scaling factor",
            "scale3d_sa_vs_volume_contrast_mcq": "Scaling comparison",
            "scale3d_mixed_comparison_and_pct_mcq": "Scaling deduction",
        }
        modelled = [
            WorkedExampleStep(
                step_latex=we_rendered["steps"][0],
                explanation_short="Substitute the scaled dimensions into the volume or surface area formula",
            )
        ]
        return InteractiveWorkedExample(
            rule_summary_sa_latex=rule_summary,
            example_prompt_sa_latex=we_rendered["prompt"],
            modelled_steps=modelled,
            faded_step_prompt_latex=f"$\\text{{{lbl_map[task_id]}}}:\\ \\square$",
            faded_step_canonical_answer=we_rendered["correct_opt"],
            faded_step_input_type="mcq",
            faded_step_options=list(we_rendered["mc_options"]),
            diagram_spec=we_rendered["diagram"],
        )

    canon = we_rendered["target_list"][0]
    steps = we_rendered["steps"][:-1]
    sv = we_params.get("sub_variant", "")
    if sv in ("uniform_sa", "sa_from_vol_ratio"):
        sym = "SA_{\\text{new}}"
        labels = [
            "Identify the scale factor $k$ (using $k^3 = V_2 / V_1$ if volume ratio is given)",
            "Evaluate $k^3$ or substitute $k$ into $SA_{\\text{new}} = k^2 \\times SA_1$",
            "Take the cube root to find $k$ or simplify $k^2$",
            "Multiply original surface area $SA_1$ by $k^2$",
        ][: len(steps)]
    elif sv == "volume_difference":
        sym = "\\text{Increase}"
        labels = [
            "Scale the original volume by $k^3$",
            "Evaluate the new volume $V_{\\text{new}}$",
            "Subtract the original volume $V_1$ from $V_{\\text{new}}$",
        ][: len(steps)]
    else:
        sym = "V_{\\text{new}}"
        labels = [
            "Identify the original volume and the exact volume scale factor",
            "Substitute $k$ and $V_1$ carefully (squaring radius if applicable)",
            "Simplify the numerical factor before the final product",
            "Compute the final scaled volume",
        ][: len(steps)]

    return build_geometry_worked_example(
        rule_summary_sa_latex=rule_summary,
        example_prompt_sa_latex=we_rendered["prompt"],
        solution_steps=steps,
        step_labels=labels,
        step_highlight_ids=[None] * len(steps),
        faded_step_prompt_latex=f"${sym} = \\square$",
        faded_step_canonical_answer=canon,
        notebook_title=spec_title,
        diagram_spec=we_rendered["diagram"],
    )


def _sample_distinct_we_params(
    task_id: str,
    sub_variant: str | None,
    kp_level: int,
    seed: int | None,
    occ: int,
    active_ans: str,
    active_tag: int | None,
) -> tuple[dict[str, Any], random.Random]:
    base_seed = seed if seed is not None else 1
    for attempt in range(1, 35):
        cand_seed = base_seed + attempt * 7 + 5
        cand_rng = make_rng(NODE_ID, kp_level, cand_seed, salt=700 + attempt)
        cand = _sample_params(task_id, sub_variant, cand_seed, cand_rng, occ=occ + attempt)
        if "ans_dec" in cand:
            cand_ans = format_sa_canonical(cand["ans_dec"], decimals=2, strip_trailing_zeros=True)
        else:
            cand_ans = str(cand.get("target_label") or cand.get("correct") or "")
        cand_tag = cand.get("specimen_tag")
        if cand_ans != active_ans and (active_tag is None or cand_tag != active_tag):
            return cand, cand_rng
    fb_seed = base_seed + 97
    fb_rng = make_rng(NODE_ID, kp_level, fb_seed, salt=999)
    return _sample_params(task_id, sub_variant, fb_seed, fb_rng, occ=occ + 5), fb_rng


@register_node_generator(NODE_ID)
class ScalingVolumeSurfaceAreaGenerator(QuestionGenerator):
    """Atomic micro-generator for gr9_mea_008: Effect of Scaling Dimensions on Volume and Surface Area."""

    def generate(
        self,
        node: NodeRecord,
        cognitive_level: int = 2,
        seed: int | None = None,
        is_placement_mc: bool = False,
    ) -> GeneratedProblemBundle:
        spec = load_node_spec(NODE_ID)
        kp_level = max(1, min(4, int(cognitive_level)))
        rng = make_rng(NODE_ID, kp_level, seed)
        task_id, sub_variant, occ = select_cycled_slot(_TIER_SLOTS, kp_level, seed, rng)
        task = find_task_by_id(spec, task_id, NODE_ID)

        params = _sample_params(task_id, sub_variant, seed, rng, occ=occ)
        rendered = _render_problem(task_id, params, rng)

        active_ans = rendered["target_list"][0]
        we_params, we_rng = _sample_distinct_we_params(
            task_id, sub_variant, kp_level, seed, occ, active_ans, params.get("specimen_tag")
        )
        worked_example = _build_worked_example(
            task_id, kp_level, we_params, we_rng, str(spec["title"])
        )

        seed_params_safe: dict[str, Any] = {}
        for k, v in params.items():
            if k in (
                "ans_dec",
                "distractors",
                "prompt",
                "rendered_prompt",
                "step1",
                "step2",
                "orig_dims",
                "scaled_dims",
            ):
                continue
            seed_params_safe[k] = float(v) if isinstance(v, Decimal) else v

        is_mcq = task["ui_input_type"] == "single_select_mcq"
        if is_mcq:
            misconceptions = rendered["misconceptions"]
        else:
            misconceptions = sanitize_geometry_misconceptions(
                rendered["misconceptions"],
                canonical_expr_strings=rendered["target_list"],
                socratic_steps=rendered["socratic"],
                fallback_base=max(10, int(params["ans_dec"])),
                fallback_msg="Check how many dimensions changed: radius is squared in cylinder volume, surface area scales by k^2, and uniform volume scales by k^3.",
            )

        return build_spec_bundle(
            node_id=NODE_ID,
            cognitive_level=kp_level,
            seed=seed,
            task=task,
            params=seed_params_safe,
            prompt_sa_latex=rendered["prompt"],
            canonical_expr_strings=rendered["target_list"],
            solution_steps_sa_latex=rendered["steps"],
            variable_ledger=None,
            mc_options=rendered["mc_options"],
            correct_option_id=rendered["correct_opt"],
            worked_example=worked_example,
            misconception_diagnostics=misconceptions,
            socratic_steps=rendered["socratic"],
            required_ast_form=RequiredASTForm.ANY_EQUIVALENT,
            expect_integer=False,
            format_caps_thousands=True,
            diagram_spec=rendered["diagram"],
        )
