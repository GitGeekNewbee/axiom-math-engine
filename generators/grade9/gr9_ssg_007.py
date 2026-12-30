"""Standalone micro-generator for gr9_ssg_007: 2D Nets of 3D Objects."""

from __future__ import annotations

import math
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
from generators.grade9._solids import (
    build_cube_net_diagram,
    build_cylinder_net_diagram,
    build_rectangular_prism_net_diagram,
    build_square_pyramid_net_diagram,
    build_triangular_prism_net_diagram,
    build_triangular_pyramid_net_diagram,
    format_sa_dim,
)

NODE_ID = "gr9_ssg_007"
_PI_DEC = Decimal(str(math.pi))

_RULE_SUMMARY_BY_KP: dict[int, str] = {
    1: (
        "**Matching 2D Nets to 3D Objects:**\n"
        "1. A **2D net** unfolds every face of a 3D object flat into a single connected pattern with dashed interior **fold lines**.\n"
        "2. Count the **bases** (two parallel congruent bases for a prism or closed cylinder; one base with triangles for a pyramid) to identify the 3D solid."
    ),
    2: (
        "**2D Component Shapes and Face Counts in a Net:**\n"
        "1. Closed cylinder: $2$ congruent circles + $1$ rectangle (open-top cylinder: $1$ circle + $1$ rectangle).\n"
        "2. Cube: $6$ congruent squares; rectangular prism: $6$ rectangles ($3$ congruent pairs); triangular prism: $2$ triangles + $3$ rectangles; square pyramid: $1$ square + $4$ triangles; tetrahedron: $4$ triangles."
    ),
    3: (
        "**Valid vs Invalid 2D Nets:**\n"
        "1. A valid net must fold along its dashed lines with **no overlapping faces** and **no open side left uncovered**.\n"
        "2. Any $6$-square pattern containing a $2 \\times 2$ square cluster (such as $2 \\times 3$) fails for a cube; a closed cylinder net must place its two circles on **opposite** sides of the rectangle."
    ),
    4: (
        "**Connecting 2D Net Dimensions to 3D Solid Dimensions:**\n"
        "1. In a cylinder net, the curved-surface rectangle has width equal to height $h$ and length equal to the base **circumference** $C = 2\\pi r$.\n"
        "2. In a rectangular prism net, the $4$-face horizontal strip spans $2(l + b)$ and the vertical span is $h + 2b$; in an equilateral triangular prism net, the $3$ side rectangles span $3s$."
    ),
}

_TIER_SLOTS: dict[int, list[tuple[str, str | None]]] = {
    1: [
        ("net_match_to_solid_mcq", "direct"),
        ("net_fold_feature_mcq", None),
        ("net_match_to_solid_mcq", "packaging"),
        ("net_fold_feature_mcq", None),
    ],
    2: [
        ("net_component_shapes_mcq", None),
        ("net_count_faces_numeric", None),
    ],
    3: [
        ("net_validity_cube_mcq", None),
        ("net_validity_cylinder_mcq", None),
    ],
    4: [
        ("net_prism_dimensions_numeric", "cylinder_circumference"),
        ("net_dimension_matching_mcq", None),
        ("net_prism_dimensions_numeric", "cuboid_net_span"),
        ("net_dimension_matching_mcq", None),
        ("net_prism_dimensions_numeric", "tri_prism_wrap"),
        ("net_dimension_matching_mcq", None),
    ],
}


def _round2_dec(val: Decimal) -> Decimal:
    return val.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def _specimen_tag(seed: int, occ: int, salt: int) -> int:
    """Deterministic 2-digit specimen ID with varying leading digits across seeds."""
    return 11 + ((seed * 19 + occ * 13 + salt * 7) % 88)


# ---------------------------------------------------------------------------
# Curated Disjoint Parameter Pools (every step <= 95 chars, max 1 '=' per line)
# ---------------------------------------------------------------------------

_KP1_MATCH_POOL: tuple[dict[str, Any], ...] = (
    {
        "net_key": "cylinder",
        "correct": "Closed right circular cylinder",
        "distractors": ["Triangular prism", "Rectangular prism (cuboid)", "Square-based pyramid"],
        "step1": "The net has $2$ congruent circles on opposite edges of $1$ central rectangle.",
        "step2": "Rolling the wall and capping both ends forms a closed right circular cylinder.",
    },
    {
        "net_key": "cube_cross",
        "correct": "Cube",
        "distractors": ["Square-based pyramid", "Rectangular prism (non-cube)", "Triangular prism"],
        "step1": "The cross-shaped net is built from $6$ congruent squares with $5$ dashed fold lines.",
        "step2": "Folding all $6$ congruent squares at $90^\\circ$ produces a cube.",
    },
    {
        "net_key": "cube_t_shape",
        "correct": "Cube",
        "distractors": ["Triangular prism", "Square-based pyramid", "Closed right circular cylinder"],
        "step1": "This T-shaped net has $6$ congruent squares with no $2 \\times 2$ square cluster.",
        "step2": "Folding along the dashed edges encloses all six faces of a cube.",
    },
    {
        "net_key": "cube_stairs",
        "correct": "Cube",
        "distractors": ["Rectangular prism (non-cube)", "Triangular-based pyramid (tetrahedron)", "Square-based pyramid"],
        "step1": "This staircase net has $6$ congruent squares arranged so no two faces overlap.",
        "step2": "Folding along all dashed lines builds a closed cube.",
    },
    {
        "net_key": "rectangular_prism",
        "correct": "Rectangular prism (cuboid)",
        "distractors": ["Cube", "Triangular prism", "Square-based pyramid"],
        "step1": "The net has $6$ rectangular faces arranged in $3$ congruent opposite pairs.",
        "step2": "Folding along the $5$ dashed lines forms a rectangular prism (cuboid).",
    },
    {
        "net_key": "triangular_prism",
        "correct": "Right triangular prism",
        "distractors": ["Triangular-based pyramid (tetrahedron)", "Square-based pyramid", "Rectangular prism (cuboid)"],
        "step1": "The net has $3$ side-by-side rectangles and $2$ congruent triangular end flaps.",
        "step2": "Folding the rectangles around the $2$ triangular bases forms a triangular prism.",
    },
    {
        "net_key": "square_pyramid",
        "correct": "Square-based pyramid",
        "distractors": ["Cube", "Triangular-based pyramid (tetrahedron)", "Right triangular prism"],
        "step1": "The net has $1$ central square base surrounded by $4$ congruent isosceles triangles.",
        "step2": "Folding the $4$ triangular flaps upward to one apex forms a square-based pyramid.",
    },
    {
        "net_key": "triangular_pyramid",
        "correct": "Triangular-based pyramid (tetrahedron)",
        "distractors": ["Right triangular prism", "Square-based pyramid", "Cube"],
        "step1": "The net consists of $4$ congruent equilateral triangles ($1$ base and $3$ flaps).",
        "step2": "Folding the $3$ outer triangles upward to one apex forms a tetrahedron.",
    },
)

_KP1_FEATURE_POOL: tuple[dict[str, Any], ...] = (
    {
        "net_key": "cylinder_open_top",
        "prompt": "Look at $2\\text{{D}}$ Net $F_{{{tag}}}$ (one circle attached to one rectangle). Which $3\\text{{D}}$ container does it fold into?",
        "correct": "An open-top cylindrical container (closed at the bottom, open at the top)",
        "distractors": [
            "A closed cylinder sealed at both ends",
            "A hollow cylindrical tube open at both ends",
            "A square-based pyramid",
        ],
        "step1": "The rectangle rolls into the curved cylindrical wall.",
        "step2": "Only $1$ circular base is present, so one end seals and the other stays open.",
    },
    {
        "net_key": "cylinder_closed",
        "prompt": "Look at $2\\text{{D}}$ Net $F_{{{tag}}}$ with $2$ congruent circles on opposite edges of the rectangle. What role do the circles play when folded?",
        "correct": "They form the two congruent parallel circular bases sealing both ends of the cylinder",
        "distractors": [
            "They fold together to form the curved side wall of the cylinder",
            "They overlap on one side to make a double-thick base",
            "They form the triangular apex of a pyramid",
        ],
        "step1": "The central rectangle rolls around to become the curved lateral surface.",
        "step2": "The $2$ circles on opposite edges cap the top and bottom circular bases.",
    },
    {
        "net_key": "square_pyramid",
        "prompt": "When $2\\text{{D}}$ Net $F_{{{tag}}}$ folds along the $4$ dashed edges of its central square, what happens to the four outer triangle tips?",
        "correct": "All four triangle tips meet at a single top point (the apex)",
        "distractors": [
            "They form a second flat square parallel to the base",
            "They wrap into a smooth curved surface",
            "They stay flat and never touch one another",
        ],
        "step1": "Each triangular flap shares one base edge with the central square.",
        "step2": "Folding the $4$ triangles upward brings their tips together at one apex.",
    },
    {
        "net_key": "triangular_prism",
        "prompt": "In $2\\text{{D}}$ Net $F_{{{tag}}}$, what do the $4$ dashed interior lines represent once the net folds into its $3\\text{{D}}$ solid?",
        "correct": "Interior fold edges where adjacent flat faces meet in the triangular prism",
        "distractors": [
            "Cut lines that must be sliced completely apart before folding",
            "Curved surfaces that roll without bending",
            "Diagonals drawn across the middle of a single face",
        ],
        "step1": "Solid outer lines are cut edges and dashed interior lines are fold creases.",
        "step2": "Folding along the dashed creases joins adjacent faces along the prism edges.",
    },
    {
        "net_key": "triangular_pyramid",
        "prompt": "Look at the shaded central triangle in $2\\text{{D}}$ Net $F_{{{tag}}}$. When the $3$ outer triangles fold upward, what is the base shape?",
        "correct": "A triangle (forming a triangular-based pyramid / tetrahedron)",
        "distractors": [
            "A square (forming a square-based pyramid)",
            "Two parallel triangles (forming a triangular prism)",
            "A circle (forming a cylinder)",
        ],
        "step1": "The shaded central triangle remains flat as the single polygonal base.",
        "step2": "The $3$ outer triangles fold up to one apex, creating a tetrahedron.",
    },
    {
        "net_key": "rectangular_prism",
        "prompt": "Look at the shaded base rectangle in $2\\text{{D}}$ Net $F_{{{tag}}}$. Which face ends up parallel to and opposite the shaded base when folded?",
        "correct": "The congruent rectangle two steps away along the central strip",
        "distractors": [
            "Every face directly touching the shaded base along a dashed fold line",
            "Only the two smaller end flaps attached to the top and bottom",
            "There is no face opposite the base in a rectangular prism",
        ],
        "step1": "Faces sharing a fold edge with the base become perpendicular upright walls.",
        "step2": "The congruent rectangle two steps along the strip folds opposite the base.",
    },
)

_KP2_SHAPES_POOL: tuple[dict[str, Any], ...] = (
    {
        "solid_key": "cylinder_closed",
        "correct": "2 congruent circles and 1 rectangle",
        "distractors": [
            "1 circle and 1 rectangle",
            "2 congruent circles and 2 rectangles",
            "2 triangles and 3 rectangles",
        ],
        "step1": "Count the circular end bases: $2$ congruent circles.",
        "step2": "Unrolling the curved wall gives $1$ rectangle ($2$ circles and $1$ rectangle).",
    },
    {
        "solid_key": "cylinder_open_top",
        "correct": "1 circle and 1 rectangle",
        "distractors": [
            "2 congruent circles and 1 rectangle",
            "1 circle and 2 rectangles",
            "1 square and 4 triangles",
        ],
        "step1": "An open-top cylinder has only $1$ circular base (the top is open).",
        "step2": "Together with $1$ wall rectangle, the net uses $1$ circle and $1$ rectangle.",
    },
    {
        "solid_key": "triangular_prism",
        "correct": "2 congruent triangles and 3 rectangles",
        "distractors": [
            "4 congruent triangles",
            "1 square and 4 congruent isosceles triangles",
            "3 triangles and 2 rectangles",
        ],
        "step1": "Count the triangular end bases: $2$ congruent triangles.",
        "step2": "Count the lateral strip faces: $3$ rectangles ($2$ triangles and $3$ rectangles).",
    },
    {
        "solid_key": "square_pyramid",
        "correct": "1 square and 4 congruent isosceles triangles",
        "distractors": [
            "2 squares and 4 triangles",
            "4 congruent triangles",
            "1 square and 3 triangles",
        ],
        "step1": "Identify the central base: $1$ square.",
        "step2": "Count the radiating lateral flaps: $4$ congruent isosceles triangles.",
    },
    {
        "solid_key": "triangular_pyramid",
        "correct": "4 congruent triangles",
        "distractors": [
            "2 congruent triangles and 3 rectangles",
            "1 square and 4 congruent isosceles triangles",
            "3 congruent triangles and 1 square",
        ],
        "step1": "Inspect the central base and $3$ outer flaps: every face is a triangle.",
        "step2": "Counting all four regions gives $4$ congruent triangles.",
    },
    {
        "solid_key": "cube",
        "correct": "6 congruent squares",
        "distractors": [
            "4 congruent squares and 2 rectangles",
            "6 triangles",
            "1 square and 4 congruent isosceles triangles",
        ],
        "step1": "Every face of a cube is an identical square.",
        "step2": "The complete cube net contains exactly $6$ congruent squares.",
    },
    {
        "solid_key": "rectangular_prism",
        "correct": "6 rectangles (3 pairs of congruent opposite faces)",
        "distractors": [
            "4 rectangles and 2 triangles",
            "6 congruent squares",
            "2 circles and 4 rectangles",
        ],
        "step1": "Count the $4$ strip rectangles plus $2$ end flaps: $6$ faces in total.",
        "step2": "Opposite faces match in pairs, giving $3$ pairs of congruent rectangles.",
    },
)

_KP2_COUNT_POOL: tuple[dict[str, Any], ...] = (
    {
        "net_key": "cylinder_open_top",
        "asked_feature": "circular bases in this open-top cylinder net",
        "ans_val": 1,
        "trap_wrong_count": 2,
        "step1": "An open-top cylinder net has $1$ circular base and $1$ curved-wall rectangle.",
        "step2": "Counting only the circular bases gives $1$.",
    },
    {
        "net_key": "cylinder_open_top",
        "asked_feature": "total flat regions (circle and rectangle combined) in this open-top cylinder net",
        "ans_val": 2,
        "trap_wrong_count": 3,
        "step1": "An open-top cylinder net has $1$ circular base plus $1$ rectangular wall.",
        "step2": "$N = 1 + 1$",
    },
    {
        "net_key": "cylinder_closed",
        "asked_feature": "circular bases in this closed cylinder net",
        "ans_val": 2,
        "trap_wrong_count": 3,
        "step1": "A closed cylinder net has $1$ central rectangle and $2$ circular ends.",
        "step2": "Counting only the circular bases gives $2$.",
    },
    {
        "net_key": "triangular_prism",
        "asked_feature": "rectangular lateral faces in this triangular prism net",
        "ans_val": 3,
        "trap_wrong_count": 5,
        "step1": "The net has $2$ triangular end bases and $3$ side-by-side rectangles.",
        "step2": "Counting only the rectangular faces gives $3$.",
    },
    {
        "net_key": "triangular_pyramid",
        "asked_feature": "dashed interior fold lines in this tetrahedron net",
        "ans_val": 3,
        "trap_wrong_count": 4,
        "step1": "Each of the $3$ outer triangles attaches to one side along a dashed fold line.",
        "step2": "Counting only the interior dashed lines gives $3$.",
    },
    {
        "net_key": "square_pyramid",
        "asked_feature": "triangular faces in this square-based pyramid net",
        "ans_val": 4,
        "trap_wrong_count": 5,
        "step1": "The net has $1$ central square base and $4$ triangular flaps around it.",
        "step2": "Counting only the triangular faces gives $4$.",
    },
    {
        "net_key": "triangular_pyramid",
        "asked_feature": "triangular faces in this tetrahedron net",
        "ans_val": 4,
        "trap_wrong_count": 3,
        "step1": "Count the $1$ shaded central triangle plus the $3$ outer triangular flaps.",
        "step2": "$N = 1 + 3$",
    },
    {
        "net_key": "triangular_prism",
        "asked_feature": "total faces (triangles and rectangles combined) in this triangular prism net",
        "ans_val": 5,
        "trap_wrong_count": 3,
        "step1": "Count $2$ triangular end flaps plus $3$ rectangular lateral faces.",
        "step2": "$N = 2 + 3$",
    },
    {
        "net_key": "cube_t_shape",
        "asked_feature": "dashed interior fold lines in this cube net",
        "ans_val": 5,
        "trap_wrong_count": 6,
        "step1": "A connected net of $6$ squares has $6 - 1$ dashed interior fold lines.",
        "step2": "$N = 6 - 1$",
    },
    {
        "net_key": "cube_cross",
        "asked_feature": "congruent square faces in this cube net",
        "ans_val": 6,
        "trap_wrong_count": 5,
        "step1": "Count $4$ squares along the middle strip plus $2$ squares above and below.",
        "step2": "$N = 4 + 2$",
    },
    {
        "net_key": "rectangular_prism",
        "asked_feature": "total rectangular faces in this rectangular prism net",
        "ans_val": 6,
        "trap_wrong_count": 4,
        "step1": "Count $4$ rectangles along the central strip plus $2$ end flaps.",
        "step2": "$N = 4 + 2$",
    },
    {
        "net_key": "square_pyramid",
        "asked_feature": "outer solid slant edges (cut edges) around this square-based pyramid net",
        "ans_val": 8,
        "trap_wrong_count": 4,
        "step1": "Each of the $4$ triangular flaps has $2$ outer solid slant edges.",
        "step2": "$N = 4 \\times 2$",
    },
    {
        "net_key": "triangular_pyramid",
        "asked_feature": "total edges (outer cut edges and dashed fold lines combined) in this tetrahedron net",
        "ans_val": 9,
        "trap_wrong_count": 6,
        "step1": "Count $6$ outer solid cut edges plus $3$ dashed interior fold lines.",
        "step2": "$N = 6 + 3$",
    },
    {
        "net_key": "triangular_prism",
        "asked_feature": "outer solid cut edges around the perimeter of this triangular prism net",
        "ans_val": 10,
        "trap_wrong_count": 4,
        "step1": "Count $4$ triangle sides, $4$ horizontal rectangle edges, and $2$ vertical ends.",
        "step2": "$N = 4 + 4 + 2$",
    },
    {
        "net_key": "square_pyramid",
        "asked_feature": "total edges (outer cut edges and dashed fold lines combined) in this square-based pyramid net",
        "ans_val": 12,
        "trap_wrong_count": 8,
        "step1": "Count $8$ outer solid slant edges plus $4$ dashed square fold lines.",
        "step2": "$N = 8 + 4$",
    },
)

_KP3_CUBE_VALIDITY_POOL: tuple[dict[str, Any], ...] = (
    {
        "variant": "cross",
        "prompt": "Look at cross-shaped Pattern $K_{{{tag}}}$ of $6$ congruent squares. Can this net fold into a closed cube?",
        "correct": "Yes — all 6 squares fold along the dashed edges with no overlap to form a closed cube",
        "distractors": [
            "No — the 4 squares in a row overlap when folded into a loop",
            "No — a cube net can only have 5 squares",
            "No — the top and bottom squares fold onto the exact same face",
        ],
        "step1": "The middle row of $4$ squares wraps cleanly around the four vertical walls.",
        "step2": "Top and bottom squares sit on opposite sides, sealing the cube with no overlap.",
    },
    {
        "variant": "t_shape",
        "prompt": "Look at T-shaped Pattern $K_{{{tag}}}$ of $6$ congruent squares. Can this net fold into a closed cube?",
        "correct": "Yes — the 4-square strip forms the side walls and the opposite squares seal the top and bottom",
        "distractors": [
            "No — a T-shape always leaves one face of the cube open",
            "No — only a symmetrical cross shape can fold into a cube",
            "No — two squares in the T-shape collide on the same face",
        ],
        "step1": "The $4$-square horizontal strip wraps around four side faces of the cube.",
        "step2": "The $2$ side squares sit on opposite edges, closing both remaining faces cleanly.",
    },
    {
        "variant": "stairs",
        "prompt": "Look at staircase Pattern $K_{{{tag}}}$ of $6$ congruent squares. Can this net fold into a closed cube?",
        "correct": "Yes — it contains no 2-by-2 square block and folds cleanly into all 6 faces of a cube",
        "distractors": [
            "No — a cube net must always have 4 squares in one straight line",
            "No — the staircase folds two squares on top of each other",
            "No — the staircase has too few fold lines to close a cube",
        ],
        "step1": "Check for any $2 \\times 2$ square cluster: none appears in the staircase pattern.",
        "step2": "Each step bends at $90^\\circ$ onto a distinct face, enclosing all $6$ faces.",
    },
    {
        "variant": "invalid_2x3",
        "prompt": "Look at $2$-by-$3$ rectangular Pattern $K_{{{tag}}}$ of $6$ congruent squares. Can it fold into a closed cube?",
        "correct": "No — the 2-by-2 blocks of squares cause faces to overlap during folding, leaving an open side",
        "distractors": [
            "Yes — any connected pattern of 6 congruent squares folds into a cube",
            "Yes — it folds into a closed cube with two double-thick edges",
            "No — it fails only because there are 5 squares instead of 6",
        ],
        "step1": "Any $2 \\times 2$ block of four squares forces two adjacent faces onto the same spot.",
        "step2": "Faces overlap and leave an open side, so this $2 \\times 3$ pattern is invalid.",
    },
    {
        "variant": "invalid_cluster",
        "prompt": "Look at $6$-square Pattern $K_{{{tag}}}$, which contains a $2$-by-$2$ block on the left. Can it fold into a closed cube?",
        "correct": "No — the 2-by-2 square cluster forces faces to overlap when folded and leaves an open face",
        "distractors": [
            "Yes — the 4 squares along the bottom row guarantee it forms a cube",
            "Yes — all 6 squares cover the 6 faces without overlap",
            "No — it has 7 squares instead of 6",
        ],
        "step1": "Notice the $2 \\times 2$ block of four squares sharing an interior corner on the left.",
        "step2": "No valid cube net can contain a $2 \\times 2$ block because faces overlap when folded.",
    },
)

_KP3_CYLINDER_VALIDITY_POOL: tuple[dict[str, Any], ...] = (
    {
        "variant": "canonical",
        "r": 3,
        "h": 10,
        "prompt": "Look at Cylinder Net $V_{{{tag}}}$ ($r = 3\\text{{ cm}}$, $h = 10\\text{{ cm}}$). Does this net fold into a closed right circular cylinder?",
        "correct": "Yes — the two congruent circles sit on opposite sides of the rectangle to seal both ends cleanly",
        "distractors": [
            "No — the two circles must be attached to the same edge of the rectangle",
            "No — a closed cylinder net requires 2 rectangles and 2 circles",
            "No — the circles will overlap on top of each other when folded",
        ],
        "step1": "Rolling the central rectangle forms the curved wall with two circular rims.",
        "step2": "Opposite congruent circles seal both top and bottom ends cleanly.",
    },
    {
        "variant": "same_side_invalid",
        "r": 10,
        "h": 12,
        "prompt": "Look at Cylinder Net $V_{{{tag}}}$ ($r = 10\\text{{ cm}}$, $h = 12\\text{{ cm}}$) with both circles on the top edge. Can it fold into a closed cylinder?",
        "correct": "No — both circles attach to the same edge, so they overlap at one end and leave the opposite end open",
        "distractors": [
            "Yes — any net with 2 circles and 1 rectangle always folds into a closed cylinder",
            "Yes — one circle folds down across the inside to cover the bottom",
            "No — a closed cylinder net needs 3 circular bases",
        ],
        "step1": "Both circles sit along the top edge, so both fold onto the top circular rim.",
        "step2": "The two circles overlap at one end while leaving the opposite end open.",
    },
    {
        "variant": "open_top",
        "r": 7,
        "h": 14,
        "prompt": "Look at Cylinder Net $V_{{{tag}}}$ ($r = 7\\text{{ cm}}$, $h = 14\\text{{ cm}}$), which has $1$ circle and $1$ rectangle. Does it fold into a closed cylinder?",
        "correct": "No — with only 1 circular base, it folds into an open-top cylinder rather than a closed cylinder",
        "distractors": [
            "Yes — 1 circle seals both ends of a closed cylinder",
            "No — two circles overlap at the same end",
            "Yes — the rectangle folds over the open end automatically",
        ],
        "step1": "A closed cylinder requires $2$ congruent circular bases (top and bottom).",
        "step2": "With only $1$ circular base, this net forms an open-top cylinder.",
    },
    {
        "variant": "same_side_invalid",
        "r": 8,
        "h": 15,
        "prompt": "A learner drew Net $V_{{{tag}}}$ ($r = 8\\text{{ cm}}$, $h = 15\\text{{ cm}}$) for a closed tin can. Why does this net fail to form a closed cylinder?",
        "correct": "Both circular ends are on the same side of the rectangle, causing an overlap and leaving one end uncovered",
        "distractors": [
            "The radius is smaller than the height",
            "A closed tin can needs 2 rectangles and 1 circle",
            "It does not fail — it folds cleanly into a closed tin can",
        ],
        "step1": "When rolled into a tube, both attached circles fold onto the same circular rim.",
        "step2": "The opposite edge has no circle attached, leaving an uncovered open end.",
    },
    {
        "variant": "canonical",
        "r": 9,
        "h": 16,
        "prompt": "A designer drew Net $V_{{{tag}}}$ ($r = 9\\text{{ cm}}$, $h = 16\\text{{ cm}}$) for a closed cylindrical drum. Is this net valid?",
        "correct": "Yes — the two congruent circles sit on opposite sides of the rectangle and seal both ends without overlap",
        "distractors": [
            "No — both circles should be placed on the same side of the rectangle",
            "No — the net forms an open-top drum with only one circular end",
            "No — a cylindrical drum net cannot contain a rectangle",
        ],
        "step1": "The net has $1$ wall rectangle and $2$ congruent circles for the ends.",
        "step2": "Opposite placement seals both ends cleanly with zero overlap.",
    },
)

# Strictly disjoint from blueprints/gr9_ssg_007/lesson.md (Worked Examples 1-4 & Watch Out):
#   r not in {4, 5, 6}; h not in {7, 9, 11, 13}; l not in {11}; b not in {5, 7, 9}; s not in {13}
_LESSON_FORBIDDEN_R: frozenset[int] = frozenset({4, 5, 6})
_LESSON_FORBIDDEN_H: frozenset[int] = frozenset({7, 9, 11, 13})
_LESSON_FORBIDDEN_L: frozenset[int] = frozenset({11})
_LESSON_FORBIDDEN_B: frozenset[int] = frozenset({5, 7, 9})
_LESSON_FORBIDDEN_S: frozenset[int] = frozenset({13})

# KP 4a: Numeric net-to-3D dimension calculations (disjoint from lesson.md)
_KP4_CYL_CIRC_POOL: tuple[tuple[int, int, str, str], ...] = (
    (3, 10, "cm", "canonical"),
    (7, 15, "cm", "open_top"),
    (8, 14, "cm", "canonical"),
    (9, 18, "cm", "open_top"),
    (10, 16, "cm", "canonical"),
    (11, 20, "cm", "open_top"),
    (12, 22, "cm", "canonical"),
    (13, 24, "cm", "open_top"),
    (14, 12, "m", "canonical"),
    (15, 25, "m", "open_top"),
)

_KP4_CUBOID_SPAN_POOL: tuple[tuple[int, int, int, str, str], ...] = (
    (10, 4, 6, "cm", "horizontal"),
    (12, 6, 8, "cm", "horizontal"),
    (14, 3, 10, "cm", "horizontal"),
    (15, 4, 8, "cm", "horizontal"),
    (17, 6, 12, "cm", "horizontal"),
    (10, 4, 8, "cm", "vertical"),
    (12, 3, 14, "cm", "vertical"),
    (14, 6, 10, "cm", "vertical"),
    (9, 3, 12, "m", "vertical"),
    (16, 4, 15, "cm", "vertical"),
)

_KP4_TRI_WRAP_POOL: tuple[tuple[int, int, str], ...] = (
    (4, 15, "cm"),
    (5, 18, "cm"),
    (6, 14, "cm"),
    (8, 20, "cm"),
    (9, 22, "cm"),
    (10, 24, "cm"),
    (11, 25, "cm"),
    (12, 30, "cm"),
    (14, 26, "m"),
    (15, 28, "m"),
)

_KP4_DIM_MATCH_POOL: tuple[dict[str, Any], ...] = (
    {
        "sub_variant": "cyl_length_circ",
        "diagram_kind": "cylinder_net",
        "r": 7,
        "h": 14,
        "variant": "canonical",
        "prompt": "In Cylinder Net $D_{{{tag}}}$ with base radius $r$ and height $h$, what equals the length of the central rectangle wrapping around the circular base?",
        "correct": "The circumference of the circular base ($2\\pi r$)",
        "distractors": [
            "The area of the circular base ($\\pi r^2$)",
            "The diameter of the circular base ($2r$)",
            "The perpendicular height of the cylinder ($h$)",
        ],
        "step1": "The long edge of the rectangle rolls completely around the circular rim.",
        "step2": "The distance around a circle of radius $r$ is its circumference $C = 2\\pi r$.",
    },
    {
        "sub_variant": "cyl_width_height",
        "diagram_kind": "cylinder_net",
        "r": 8,
        "h": 16,
        "variant": "canonical",
        "prompt": "Closed cylinder $D_{{{tag}}}$ ($r = 8\\text{{ cm}}$, $h = 16\\text{{ cm}}$) unfolds into its $2\\text{{D}}$ net. What are the dimensions (length $\\times$ width) of its curved-surface rectangle?",
        "correct": "$2\\pi(8)\\text{ cm}$ by $16\\text{ cm}$ (circumference by height)",
        "distractors": [
            "$8\\text{ cm}$ by $16\\text{ cm}$ (radius by height)",
            "$\\pi(8)^2\\text{ cm}$ by $16\\text{ cm}$ (circle area by height)",
            "$16\\text{ cm}$ by $16\\text{ cm}$ (diameter by height)",
        ],
        "step1": "The rectangle length matches the circular base circumference $2\\pi(8)\\text{ cm}$.",
        "step2": "The rectangle width matches the cylinder height $h = 16\\text{ cm}$.",
    },
    {
        "sub_variant": "open_vs_closed_cyl",
        "diagram_kind": "cylinder_net",
        "r": 9,
        "h": 15,
        "variant": "open_top",
        "prompt": "Which $2\\text{{D}}$ pieces accurately form Net $D_{{{tag}}}$ for an open-top cylindrical tin with radius $r = 9\\text{{ cm}}$ and height $h = 15\\text{{ cm}}$?",
        "correct": "1 circle of radius $9\\text{ cm}$ and 1 rectangle measuring $18\\pi\\text{ cm}$ by $15\\text{ cm}$",
        "distractors": [
            "2 circles of radius $9\\text{ cm}$ and 1 rectangle measuring $18\\pi\\text{ cm}$ by $15\\text{ cm}$",
            "1 circle of radius $9\\text{ cm}$ and 1 rectangle measuring $9\\text{ cm}$ by $15\\text{ cm}$",
            "1 circle of radius $9\\text{ cm}$ and 1 rectangle measuring $81\\pi\\text{ cm}$ by $15\\text{ cm}$",
        ],
        "step1": "An open-top tin needs only $1$ circular base of radius $9\\text{ cm}$.",
        "step2": "Its curved wall unfolds into $1$ rectangle of length $18\\pi\\text{ cm}$ by $15\\text{ cm}$.",
    },
    {
        "sub_variant": "cuboid_flap_match",
        "diagram_kind": "cuboid_net",
        "l": 14,
        "b": 6,
        "h": 10,
        "prompt": "Look at Rectangular Prism Net $D_{{{tag}}}$ ($l = 14\\text{{ cm}}$, $b = 6\\text{{ cm}}$, $h = 10\\text{{ cm}}$). What are the dimensions of the two end flaps above and below the shaded base?",
        "correct": "$14\\text{ cm}$ by $6\\text{ cm}$ (length by breadth)",
        "distractors": [
            "$14\\text{ cm}$ by $10\\text{ cm}$ (length by height)",
            "$10\\text{ cm}$ by $6\\text{ cm}$ (height by breadth)",
            "$6\\text{ cm}$ by $6\\text{ cm}$ (breadth by breadth)",
        ],
        "step1": "Each end flap shares the $14\\text{ cm}$ length edge with the shaded base.",
        "step2": "Its depth matches the $6\\text{ cm}$ breadth of the side rectangles when folded.",
    },
    {
        "sub_variant": "pyramid_slant_match",
        "diagram_kind": "square_pyramid_net",
        "base": 10,
        "slant": 15,
        "prompt": "Look at Square Pyramid Net $D_{{{tag}}}$ (base $10\\text{{ cm}}$, triangle height $s = 15\\text{{ cm}}$). What does $s = 15\\text{{ cm}}$ represent on the folded $3\\text{{D}}$ pyramid?",
        "correct": "The slant height of each triangular lateral face (from base edge midpoint to the apex)",
        "distractors": [
            "The perpendicular vertical height straight down to the centre of the square base",
            "The length of one edge of the square base",
            "The total perimeter of the square base",
        ],
        "step1": "In the $2\\text{D}$ net, altitude $s$ lies flat inside the triangular lateral face.",
        "step2": "When folded into $3\\text{D}$, $s$ is the slant height along that tilted face.",
    },
)

for _cyl_v in _KP3_CYLINDER_VALIDITY_POOL:
    assert _cyl_v["r"] not in _LESSON_FORBIDDEN_R
    assert _cyl_v["h"] not in _LESSON_FORBIDDEN_H
for _r_v, _h_v, _, _ in _KP4_CYL_CIRC_POOL:
    assert _r_v not in _LESSON_FORBIDDEN_R and _h_v not in _LESSON_FORBIDDEN_H
for _l_v, _b_v, _h_v, _, _ in _KP4_CUBOID_SPAN_POOL:
    assert _l_v not in _LESSON_FORBIDDEN_L and _b_v not in _LESSON_FORBIDDEN_B and _h_v not in _LESSON_FORBIDDEN_H
for _s_v, _len_v, _ in _KP4_TRI_WRAP_POOL:
    assert _s_v not in _LESSON_FORBIDDEN_S and _len_v not in _LESSON_FORBIDDEN_L
for _dm in _KP4_DIM_MATCH_POOL:
    if "r" in _dm:
        assert _dm["r"] not in _LESSON_FORBIDDEN_R and _dm["h"] not in _LESSON_FORBIDDEN_H
    if "l" in _dm:
        assert _dm["l"] not in _LESSON_FORBIDDEN_L and _dm["b"] not in _LESSON_FORBIDDEN_B and _dm["h"] not in _LESSON_FORBIDDEN_H
    if "slant" in _dm:
        assert _dm["slant"] not in _LESSON_FORBIDDEN_S and _dm["base"] not in _LESSON_FORBIDDEN_B


def _build_net_diagram_by_key(net_key: str, seed: int) -> dict[str, Any]:
    units = ("cm", "m")
    u = units[seed % len(units)]

    if net_key in ("cylinder", "cylinder_closed"):
        r_vals = (3, 7, 8, 9, 10)
        h_vals = (10, 12, 14, 15, 16, 18)
        r_v = r_vals[seed % len(r_vals)]
        h_v = h_vals[seed % len(h_vals)]
        return build_cylinder_net_diagram(
            f"r = {format_sa_dim(r_v, u)}",
            f"h = {format_sa_dim(h_v, u)}",
            variant="canonical",
        )
    if net_key == "cylinder_open_top":
        r_vals = (3, 7, 8, 9, 10)
        h_vals = (10, 12, 14, 15, 16, 18)
        r_v = r_vals[seed % len(r_vals)]
        h_v = h_vals[seed % len(h_vals)]
        return build_cylinder_net_diagram(
            f"r = {format_sa_dim(r_v, u)}",
            f"h = {format_sa_dim(h_v, u)}",
            variant="open_top",
        )
    if net_key == "cube_cross":
        return build_cube_net_diagram(variant="cross")
    if net_key == "cube_t_shape":
        return build_cube_net_diagram(variant="t_shape")
    if net_key == "cube_stairs":
        return build_cube_net_diagram(variant="stairs")
    if net_key == "cube":
        variants: tuple[str, ...] = ("cross", "t_shape", "stairs")
        return build_cube_net_diagram(variant=variants[seed % 3])  # type: ignore[arg-type]
    if net_key == "rectangular_prism":
        l_vals = (10, 12, 14, 15, 16)
        b_vals = (3, 4, 6)
        h_vals = (6, 8, 10, 12)
        l_v = l_vals[seed % len(l_vals)]
        b_v = b_vals[seed % len(b_vals)]
        h_v = h_vals[seed % len(h_vals)]
        return build_rectangular_prism_net_diagram(
            format_sa_dim(l_v, u),
            format_sa_dim(b_v, u),
            format_sa_dim(h_v, u),
        )
    if net_key == "triangular_prism":
        b_vals = (4, 6, 8, 10)
        l_vals = (12, 14, 15, 16, 18)
        b_v = b_vals[seed % len(b_vals)]
        l_v = l_vals[seed % len(l_vals)]
        return build_triangular_prism_net_diagram(
            base_label=format_sa_dim(b_v, u),
            length_label=format_sa_dim(l_v, u),
        )
    if net_key == "square_pyramid":
        b_vals = (6, 8, 10, 12, 14)
        s_vals = (10, 12, 14, 15, 16)
        b_v = b_vals[seed % len(b_vals)]
        s_v = s_vals[seed % len(s_vals)]
        return build_square_pyramid_net_diagram(
            base_label=format_sa_dim(b_v, u),
            slant_label=f"s = {format_sa_dim(s_v, u)}",
        )
    return build_triangular_pyramid_net_diagram()


def _sample_params(
    task_id: str,
    sub_variant: str | None,
    seed: int | None,
    rng: random.Random,
    occ: int,
) -> dict[str, Any]:
    eff_s = seed if seed is not None else rng.randint(1, 999)

    if task_id == "net_match_to_solid_mcq":
        style = sub_variant if sub_variant in ("direct", "packaging") else "direct"
        item = pick_from_pool(_KP1_MATCH_POOL, NODE_ID, seed, rng, salt=11 if style == "direct" else 13, occ=occ)
        return {
            "sub_variant": style,
            "net_key": item["net_key"],
            "specimen_tag": _specimen_tag(eff_s, occ, 11 if style == "direct" else 13),
            "target_label": item["correct"],
            "distractors": list(item["distractors"]),
            "step1": item["step1"],
            "step2": item["step2"],
        }

    if task_id == "net_fold_feature_mcq":
        item = pick_from_pool(_KP1_FEATURE_POOL, NODE_ID, seed, rng, salt=17, occ=occ)
        tag = _specimen_tag(eff_s, occ, 17)
        return {
            "sub_variant": item["net_key"],
            "net_key": item["net_key"],
            "specimen_tag": tag,
            "item_prompt": item["prompt"].format(tag=tag),
            "target_label": item["correct"],
            "distractors": list(item["distractors"]),
            "step1": item["step1"],
            "step2": item["step2"],
        }

    if task_id == "net_component_shapes_mcq":
        item = pick_from_pool(_KP2_SHAPES_POOL, NODE_ID, seed, rng, salt=23, occ=occ)
        return {
            "sub_variant": item["solid_key"],
            "solid_key": item["solid_key"],
            "specimen_tag": _specimen_tag(eff_s, occ, 23),
            "target_label": item["correct"],
            "distractors": list(item["distractors"]),
            "step1": item["step1"],
            "step2": item["step2"],
        }

    if task_id == "net_count_faces_numeric":
        item = pick_from_pool(_KP2_COUNT_POOL, NODE_ID, seed, rng, salt=29, occ=occ)
        assert int(item["ans_val"]) != int(item["trap_wrong_count"])
        return {
            "sub_variant": item["net_key"],
            "net_key": item["net_key"],
            "specimen_tag": _specimen_tag(eff_s, occ, 29),
            "asked_feature": item["asked_feature"],
            "ans_val": int(item["ans_val"]),
            "trap_wrong_count": int(item["trap_wrong_count"]),
            "step1": item["step1"],
            "step2": item["step2"],
        }

    if task_id == "net_validity_cube_mcq":
        item = pick_from_pool(_KP3_CUBE_VALIDITY_POOL, NODE_ID, seed, rng, salt=37, occ=occ)
        tag = _specimen_tag(eff_s, occ, 37)
        return {
            "sub_variant": item["variant"],
            "variant": item["variant"],
            "specimen_tag": tag,
            "item_prompt": item["prompt"].format(tag=tag),
            "target_label": item["correct"],
            "distractors": list(item["distractors"]),
            "step1": item["step1"],
            "step2": item["step2"],
        }

    if task_id == "net_validity_cylinder_mcq":
        item = pick_from_pool(_KP3_CYLINDER_VALIDITY_POOL, NODE_ID, seed, rng, salt=41, occ=occ)
        tag = _specimen_tag(eff_s, occ, 41)
        return {
            "sub_variant": item["variant"],
            "variant": item["variant"],
            "specimen_tag": tag,
            "r": item["r"],
            "h": item["h"],
            "item_prompt": item["prompt"].format(tag=tag),
            "target_label": item["correct"],
            "distractors": list(item["distractors"]),
            "step1": item["step1"],
            "step2": item["step2"],
        }

    if task_id == "net_prism_dimensions_numeric":
        mode = (
            sub_variant
            if sub_variant in ("cylinder_circumference", "cuboid_net_span", "tri_prism_wrap")
            else "cylinder_circumference"
        )
        if mode == "cylinder_circumference":
            r_v, h_v, unit, cyl_var = pick_from_pool(_KP4_CYL_CIRC_POOL, NODE_ID, seed, rng, salt=47, occ=occ)
            ans_dec = _round2_dec(Decimal("2") * _PI_DEC * Decimal(r_v))
            trap_1 = _round2_dec(_PI_DEC * Decimal(r_v))
            trap_2 = _round2_dec(_PI_DEC * Decimal(r_v) * Decimal(r_v))
            assert ans_dec != trap_1 and ans_dec != trap_2
            return {
                "sub_variant": mode,
                "r": r_v,
                "h": h_v,
                "unit": unit,
                "cyl_var": cyl_var,
                "ans_dec": ans_dec,
                "ans_val": float(ans_dec),
                "trap_val_1": float(trap_1),
                "trap_val_2": float(trap_2),
            }
        if mode == "cuboid_net_span":
            l_v, b_v, h_v, unit, axis = pick_from_pool(_KP4_CUBOID_SPAN_POOL, NODE_ID, seed, rng, salt=53, occ=occ)
            if axis == "horizontal":
                ans_dec = Decimal(2 * (l_v + b_v))
                trap_1 = Decimal(l_v + b_v)
                trap_2 = Decimal(h_v + 2 * b_v)
            else:
                ans_dec = Decimal(h_v + 2 * b_v)
                trap_1 = Decimal(h_v + b_v)
                trap_2 = Decimal(2 * (l_v + b_v))
            assert ans_dec != trap_1 and ans_dec != trap_2
            return {
                "sub_variant": mode,
                "l": l_v,
                "b": b_v,
                "h": h_v,
                "unit": unit,
                "axis": axis,
                "ans_dec": ans_dec,
                "ans_val": float(ans_dec),
                "trap_val_1": float(trap_1),
                "trap_val_2": float(trap_2),
            }
        s_v, len_v, unit = pick_from_pool(_KP4_TRI_WRAP_POOL, NODE_ID, seed, rng, salt=59, occ=occ)
        ans_dec = Decimal(3 * s_v)
        trap_1 = Decimal(2 * s_v)
        trap_2 = Decimal(len_v)
        assert ans_dec != trap_1 and ans_dec != trap_2
        return {
            "sub_variant": mode,
            "s": s_v,
            "prism_len": len_v,
            "unit": unit,
            "ans_dec": ans_dec,
            "ans_val": float(ans_dec),
            "trap_val_1": float(trap_1),
            "trap_val_2": float(trap_2),
        }

    if task_id == "net_dimension_matching_mcq":
        item = pick_from_pool(_KP4_DIM_MATCH_POOL, NODE_ID, seed, rng, salt=67, occ=occ)
        tag = _specimen_tag(eff_s, occ, 67)
        out = dict(item)
        out["specimen_tag"] = tag
        out["prompt"] = item["prompt"].format(tag=tag)
        return out

    raise ValueError(f"Unsupported task_id '{task_id}' in {NODE_ID}")


def _render_problem(
    task_id: str,
    params: dict[str, Any],
    rng: random.Random,
    *,
    seed: int,
) -> dict[str, Any]:
    if task_id == "net_match_to_solid_mcq":
        diagram = _build_net_diagram_by_key(params["net_key"], seed)
        correct = params["target_label"]
        tag = params["specimen_tag"]
        mc_options, correct_opt = build_mc_options(correct, params["distractors"], rng, wrap_math=False)
        if params["sub_variant"] == "direct":
            prompt = (
                f"Examine $2\\text{{D}}$ Net $N_{{{tag}}}$ shown in the diagram. "
                f"Which $3\\text{{D}}$ solid does this net fold into along its dashed fold lines?"
            )
        else:
            prompt = (
                f"A learner cuts out flat cardboard template $T_{{{tag}}}$ shown below and folds along "
                f"every dashed crease without overlapping faces. Which $3\\text{{D}}$ model will they build?"
            )
        steps = [params["step1"], params["step2"]]
        misconceptions = {
            opt.option_id: "Count the 2D shapes in the net carefully: prisms have 2 congruent parallel bases + rectangles; pyramids have 1 base + triangles; cylinders have circle(s) + 1 rectangle."
            for opt in mc_options
            if opt.option_id != correct_opt
        }
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex="Identify the 2D shapes shown in the net (squares, rectangles, triangles, or circles).",
                expected_sub_answer_exprs=[correct_opt],
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex="Decide whether the faces fold around two parallel bases (prism/cylinder) or meet at a single apex (pyramid).",
                expected_sub_answer_exprs=[correct_opt],
            ),
        ]
        return {
            "prompt": prompt,
            "target_list": [correct],
            "steps": steps,
            "diagram": diagram,
            "mc_options": mc_options,
            "correct_opt": correct_opt,
            "misconceptions": misconceptions,
            "socratic": socratic,
        }

    if task_id == "net_fold_feature_mcq":
        diagram = _build_net_diagram_by_key(params["net_key"], seed)
        correct = params["target_label"]
        mc_options, correct_opt = build_mc_options(correct, params["distractors"], rng, wrap_math=False)
        steps = [params["step1"], params["step2"]]
        misconceptions = {
            opt.option_id: "Visualise folding each flap upward at 90 degrees along the dashed fold lines and check how edges and bases meet."
            for opt in mc_options
            if opt.option_id != correct_opt
        }
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex="Locate the shaded base shape and trace which flaps attach directly to it along dashed lines.",
                expected_sub_answer_exprs=[correct_opt],
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex="Visualise folding the outer flaps upward to see which edges or vertices meet in 3D.",
                expected_sub_answer_exprs=[correct_opt],
            ),
        ]
        return {
            "prompt": params["item_prompt"],
            "target_list": [correct],
            "steps": steps,
            "diagram": diagram,
            "mc_options": mc_options,
            "correct_opt": correct_opt,
            "misconceptions": misconceptions,
            "socratic": socratic,
        }

    if task_id == "net_component_shapes_mcq":
        diagram = _build_net_diagram_by_key(params["solid_key"], seed)
        correct = params["target_label"]
        tag = params["specimen_tag"]
        mc_options, correct_opt = build_mc_options(correct, params["distractors"], rng, wrap_math=False)
        prompt = (
            f"Examine $2\\text{{D}}$ Net $S_{{{tag}}}$ shown in the diagram. "
            f"Which exact combination of $2\\text{{D}}$ shapes makes up this complete net?"
        )
        steps = [params["step1"], params["step2"]]
        misconceptions = {
            opt.option_id: "Count every distinct 2D shape in the net (circles, squares, rectangles, and triangles) separately."
            for opt in mc_options
            if opt.option_id != correct_opt
        }
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex="Count the base shapes first (circles, squares, or triangles), then count the side faces.",
                expected_sub_answer_exprs=[correct_opt],
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex="Check both the shape type and the exact count of each 2D region shown.",
                expected_sub_answer_exprs=[correct_opt],
            ),
        ]
        return {
            "prompt": prompt,
            "target_list": [correct],
            "steps": steps,
            "diagram": diagram,
            "mc_options": mc_options,
            "correct_opt": correct_opt,
            "misconceptions": misconceptions,
            "socratic": socratic,
        }

    if task_id == "net_count_faces_numeric":
        diagram = _build_net_diagram_by_key(params["net_key"], seed)
        ans = int(params["ans_val"])
        trap_v = int(params["trap_wrong_count"])
        tag = params["specimen_tag"]
        prompt = (
            f"Examine $2\\text{{D}}$ Net $C_{{{tag}}}$ shown in the diagram. "
            f"How many {params['asked_feature']} ($N$) are there? Enter the whole number only."
        )
        steps = [params["step1"], params["step2"], f"$N = {ans}$"]
        alt_dist = ans + 3 if ans <= 1 else ans - 1
        mc_options, correct_opt = build_numeric_mc_options(
            to_dec(ans), [trap_v, ans + 2, alt_dist], rng, decimals=0
        )
        misconceptions = {
            str(trap_v): "Check carefully whether the question asks for one specific face type, all faces combined, or only the dashed interior fold lines.",
        }
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex=f"Focus strictly on counting the {params['asked_feature']}.",
                expected_sub_answer_exprs=[str(ans)],
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex="Double-check your count directly on the unfolded 2D net diagram.",
                expected_sub_answer_exprs=[str(ans)],
            ),
        ]
        return {
            "prompt": prompt,
            "target_list": [str(ans)],
            "steps": steps,
            "diagram": diagram,
            "mc_options": mc_options,
            "correct_opt": correct_opt,
            "misconceptions": misconceptions,
            "socratic": socratic,
        }

    if task_id == "net_validity_cube_mcq":
        diagram = build_cube_net_diagram(variant=params["variant"])
        correct = params["target_label"]
        mc_options, correct_opt = build_mc_options(correct, params["distractors"], rng, wrap_math=False)
        steps = [params["step1"], params["step2"]]
        misconceptions = {
            opt.option_id: "Test whether any 2-by-2 square block appears in the net; if four squares share one interior vertex, two faces overlap and leave an open side."
            for opt in mc_options
            if opt.option_id != correct_opt
        }
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex="Check whether the $6$-square pattern contains a $2 \\times 2$ block of four squares touching at one inner corner.",
                expected_sub_answer_exprs=[correct_opt],
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex="Visualise folding the squares at $90^\\circ$ along the dashed edges to check if any two squares land on the same face.",
                expected_sub_answer_exprs=[correct_opt],
            ),
        ]
        return {
            "prompt": params["item_prompt"],
            "target_list": [correct],
            "steps": steps,
            "diagram": diagram,
            "mc_options": mc_options,
            "correct_opt": correct_opt,
            "misconceptions": misconceptions,
            "socratic": socratic,
        }

    if task_id == "net_validity_cylinder_mcq":
        diagram = build_cylinder_net_diagram(
            f"r = {format_sa_dim(params['r'], 'cm')}",
            f"h = {format_sa_dim(params['h'], 'cm')}",
            variant=params["variant"],
        )
        correct = params["target_label"]
        mc_options, correct_opt = build_mc_options(correct, params["distractors"], rng, wrap_math=False)
        steps = [params["step1"], params["step2"]]
        misconceptions = {
            opt.option_id: "For a closed cylinder, the 2 congruent circles must sit on opposite edges of the rectangle so they seal both ends without overlapping."
            for opt in mc_options
            if opt.option_id != correct_opt
        }
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex="Count how many circular bases are attached and check which edge(s) of the rectangle they touch.",
                expected_sub_answer_exprs=[correct_opt],
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex="Imagine rolling the rectangle into a tube: do the circles cover both opposite openings without overlapping?",
                expected_sub_answer_exprs=[correct_opt],
            ),
        ]
        return {
            "prompt": params["item_prompt"],
            "target_list": [correct],
            "steps": steps,
            "diagram": diagram,
            "mc_options": mc_options,
            "correct_opt": correct_opt,
            "misconceptions": misconceptions,
            "socratic": socratic,
        }

    if task_id == "net_prism_dimensions_numeric":
        mode = params["sub_variant"]
        ans_dec: Decimal = params["ans_dec"]
        unit = params["unit"]
        if mode == "cylinder_circumference":
            r_v, h_v, cyl_var = params["r"], params["h"], params["cyl_var"]
            canon = format_sa_canonical(ans_dec, decimals=2, strip_trailing_zeros=False)
            diagram = build_cylinder_net_diagram(
                f"r = {format_sa_dim(r_v, unit)}",
                f"h = {format_sa_dim(h_v, unit)}",
                circumference_label="length = ?",
                variant=cyl_var,
            )
            cyl_word = "closed cylinder" if cyl_var == "canonical" else "open-top cylinder"
            prompt = (
                f"The $2\\text{{D}}$ net of a {cyl_word} has base radius $r = {r_v}\\text{{ {unit}}}$ and height "
                f"$h = {h_v}\\text{{ {unit}}}$. Calculate the length $L$ of the central rectangle that wraps "
                f"around the circular base (in $\\text{{{unit}}}$). Use your calculator's $\\pi$ key and "
                f"round to $2$ decimal places (using a decimal comma). Enter the numeric value only."
            )
            steps = [
                "$L = 2\\pi r$",
                f"$L = 2 \\times \\pi \\times {r_v}$",
                f"$L = {2 * r_v}\\pi$",
                f"$L \\approx {format_sa_latex(ans_dec, decimals=2, strip_trailing_zeros=False)}\\text{{ {unit}}}$",
            ]
            t1_dec = to_dec(params["trap_val_1"])
            t2_dec = to_dec(params["trap_val_2"])
            mc_options, correct_opt = build_numeric_mc_options(
                ans_dec, [t1_dec, t2_dec, to_dec(2 * r_v)], rng, unit_latex=unit, decimals=2
            )
            misconceptions = {
                format_sa_canonical(t1_dec, decimals=2, strip_trailing_zeros=False): "The rectangle wraps around the full circumference $C = 2\\pi r$; do not forget the factor of $2$.",
                format_sa_canonical(t2_dec, decimals=2, strip_trailing_zeros=False): "Use the circumference $2\\pi r$ for the rectangle's length, not the circle's area $\\pi r^2$.",
            }
            socratic = [
                SocraticStepServerOnly(
                    step_index=0,
                    hint_sa_latex="The length of the curved-surface rectangle equals the circumference of the circular base: $L = 2\\pi r$.",
                    expected_sub_answer_exprs=[canon],
                ),
                SocraticStepServerOnly(
                    step_index=1,
                    hint_sa_latex=f"Substitute $r = {r_v}$ into $2 \\times \\pi \\times r$ and round to $2$ decimal places using a decimal comma.",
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

        if mode == "cuboid_net_span":
            l_v, b_v, h_v, axis = params["l"], params["b"], params["h"], params["axis"]
            canon = format_sa_canonical(ans_dec, decimals=2, strip_trailing_zeros=True)
            diagram = build_rectangular_prism_net_diagram(
                format_sa_dim(l_v, unit),
                format_sa_dim(b_v, unit),
                format_sa_dim(h_v, unit),
            )
            if axis == "horizontal":
                prompt = (
                    f"The unfolded rectangular prism net has length $l = {l_v}\\text{{ {unit}}}$, "
                    f"breadth $b = {b_v}\\text{{ {unit}}}$, and height $h = {h_v}\\text{{ {unit}}}$. "
                    f"Calculate the total horizontal span $W$ across all $4$ side-by-side rectangles "
                    f"($b$, $l$, $b$, $l$) in the central strip (in $\\text{{{unit}}}$). Enter the numeric value only."
                )
                steps = [
                    "$W = b + l + b + l$",
                    f"$W = 2({l_v} + {b_v})$",
                    f"$W = 2 \\times {l_v + b_v}$",
                    f"$W = {canon}\\text{{ {unit}}}$",
                ]
                h1 = "Add the widths of all four consecutive rectangles along the horizontal strip: $b + l + b + l$."
                h2 = f"Substitute $l = {l_v}$ and $b = {b_v}$ into $2(l + b)$."
            else:
                prompt = (
                    f"The unfolded rectangular prism net has length $l = {l_v}\\text{{ {unit}}}$, "
                    f"breadth $b = {b_v}\\text{{ {unit}}}$, and height $h = {h_v}\\text{{ {unit}}}$. "
                    f"Calculate the total vertical span $H_{{\\text{{net}}}}$ from the top edge of the upper flap to the "
                    f"bottom edge of the lower flap ($b + h + b$, in $\\text{{{unit}}}$). Enter the numeric value only."
                )
                steps = [
                    "$H_{\\text{net}} = b + h + b$",
                    f"$H_{{\\text{{net}}}} = {h_v} + 2 \\times {b_v}$",
                    f"$H_{{\\text{{net}}}} = {h_v} + {2 * b_v}$",
                    f"$H_{{\\text{{net}}}} = {canon}\\text{{ {unit}}}$",
                ]
                h1 = "Include both the top and bottom flaps (each of depth $b$) plus the central height $h$."
                h2 = f"Compute ${h_v} + 2 \\times {b_v}$."

            t1 = int(params["trap_val_1"])
            t2 = int(params["trap_val_2"])
            mc_options, correct_opt = build_numeric_mc_options(
                ans_dec, [t1, t2, l_v + b_v + h_v], rng, unit_latex=unit, decimals=0
            )
            misconceptions = {
                str(t1): "Check that you included every face along the span (all 4 strip faces horizontally, or both end flaps vertically).",
                str(t2): "Check whether the question asks for the horizontal strip span ($2(l + b)$) or the vertical flap-to-flap span ($h + 2b$).",
            }
            socratic = [
                SocraticStepServerOnly(step_index=0, hint_sa_latex=h1, expected_sub_answer_exprs=[canon]),
                SocraticStepServerOnly(step_index=1, hint_sa_latex=h2, expected_sub_answer_exprs=[canon]),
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

        # tri_prism_wrap
        s_v, len_v = params["s"], params["prism_len"]
        canon = format_sa_canonical(ans_dec, decimals=2, strip_trailing_zeros=True)
        diagram = build_triangular_prism_net_diagram(
            base_label=format_sa_dim(s_v, unit),
            length_label=format_sa_dim(len_v, unit),
        )
        prompt = (
            f"The $2\\text{{D}}$ net of a right triangular prism with equilateral triangular bases has triangle side "
            f"$s = {s_v}\\text{{ {unit}}}$ and prism length $L = {len_v}\\text{{ {unit}}}$. "
            f"Calculate the combined horizontal width $W$ of the $3$ side-by-side rectangular faces (in $\\text{{{unit}}}$). "
            f"Enter the numeric value only."
        )
        steps = [
            "$W = 3s$",
            f"$W = 3 \\times {s_v}$",
            f"$W = {canon}\\text{{ {unit}}}$",
        ]
        t1 = int(params["trap_val_1"])
        t2 = int(params["trap_val_2"])
        mc_options, correct_opt = build_numeric_mc_options(
            ans_dec, [t1, t2, s_v], rng, unit_latex=unit, decimals=0
        )
        misconceptions = {
            str(t1): "A triangular prism has $3$ rectangular lateral faces wrapping around the $3$ sides of the triangle.",
            str(t2): f"${len_v}\\text{{ {unit}}}$ is the vertical prism length; the combined width across the $3$ rectangles is $3s$.",
        }
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex="Each of the $3$ side-by-side rectangles has width matching one side of the equilateral triangle ($s$).",
                expected_sub_answer_exprs=[canon],
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex=f"Multiply the triangle side ${s_v}$ by $3$.",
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

    # net_dimension_matching_mcq
    dk = params["diagram_kind"]
    if dk == "cylinder_net":
        diagram = build_cylinder_net_diagram(
            f"r = {format_sa_dim(params['r'], 'cm')}",
            f"h = {format_sa_dim(params['h'], 'cm')}",
            circumference_label="2πr" if params["sub_variant"] != "cyl_length_circ" else "length = ?",
            variant=params["variant"],
        )
    elif dk == "cuboid_net":
        diagram = build_rectangular_prism_net_diagram(
            format_sa_dim(params["l"], "cm"),
            format_sa_dim(params["b"], "cm"),
            format_sa_dim(params["h"], "cm"),
        )
    else:
        diagram = build_square_pyramid_net_diagram(
            base_label=format_sa_dim(params["base"], "cm"),
            slant_label=f"s = {format_sa_dim(params['slant'], 'cm')}",
        )
    correct = params["correct"]
    mc_options, correct_opt = build_mc_options(correct, params["distractors"], rng, wrap_math=False)
    steps = [params["step1"], params["step2"]]
    misconceptions = {
        opt.option_id: "Trace which edges touch each other when the 2D net folds into the 3D solid: matching edges must have identical lengths."
        for opt in mc_options
        if opt.option_id != correct_opt
    }
    socratic = [
        SocraticStepServerOnly(
            step_index=0,
            hint_sa_latex="Identify which edge of the 2D net wraps around or folds onto the matching edge of the 3D solid.",
            expected_sub_answer_exprs=[correct_opt],
        ),
        SocraticStepServerOnly(
            step_index=1,
            hint_sa_latex="For a cylinder net, remember the curved rectangle length is circumference $2\\pi r$ and its width is height $h$.",
            expected_sub_answer_exprs=[correct_opt],
        ),
    ]
    return {
        "prompt": params["prompt"],
        "target_list": [correct],
        "steps": steps,
        "diagram": diagram,
        "mc_options": mc_options,
        "correct_opt": correct_opt,
        "misconceptions": misconceptions,
        "socratic": socratic,
    }


def _build_mcq_worked_example(
    kp_level: int,
    we_rendered: dict[str, Any],
    *,
    faded_label: str,
) -> InteractiveWorkedExample:
    raw_steps = we_rendered["steps"]
    modelled = [
        WorkedExampleStep(
            step_latex=s,
            explanation_short="Inspect the 2D net structure" if idx == 0 else "Connect the net to the folded 3D solid",
        )
        for idx, s in enumerate(raw_steps[:-1])
    ]
    if not modelled:
        modelled.append(
            WorkedExampleStep(
                step_latex="Examine the 2D shapes, fold lines, and edge positions in the net.",
                explanation_short="Inspect the 2D net structure",
            )
        )
    return InteractiveWorkedExample(
        rule_summary_sa_latex=_RULE_SUMMARY_BY_KP[kp_level],
        example_prompt_sa_latex=we_rendered["prompt"],
        modelled_steps=modelled,
        faded_step_prompt_latex=f"$\\text{{{faded_label}}}:\\ \\square$",
        faded_step_canonical_answer=we_rendered["correct_opt"],
        faded_step_input_type="mcq",
        faded_step_options=list(we_rendered["mc_options"]),
        diagram_spec=we_rendered["diagram"],
    )


def _build_worked_example(
    task_id: str,
    kp_level: int,
    we_params: dict[str, Any],
    we_seed: int,
    we_rng: random.Random,
    spec_title: str,
) -> InteractiveWorkedExample:
    we_rendered = _render_problem(task_id, we_params, we_rng, seed=we_seed)
    rule_summary = _RULE_SUMMARY_BY_KP[kp_level]

    if task_id in (
        "net_match_to_solid_mcq",
        "net_fold_feature_mcq",
        "net_component_shapes_mcq",
        "net_validity_cube_mcq",
        "net_validity_cylinder_mcq",
        "net_dimension_matching_mcq",
    ):
        lbl_map = {
            "net_match_to_solid_mcq": "Folded 3D solid",
            "net_fold_feature_mcq": "3D feature",
            "net_component_shapes_mcq": "2D net shapes",
            "net_validity_cube_mcq": "Cube net validity",
            "net_validity_cylinder_mcq": "Cylinder net validity",
            "net_dimension_matching_mcq": "Dimensional relationship",
        }
        return _build_mcq_worked_example(kp_level, we_rendered, faded_label=lbl_map[task_id])

    if task_id == "net_count_faces_numeric":
        ans = int(we_params["ans_val"])
        setup_eq = f"$N = {ans - 1} + 1$" if ans >= 2 else "$N = 2 - 1$"
        return build_geometry_worked_example(
            rule_summary_sa_latex=rule_summary,
            example_prompt_sa_latex=we_rendered["prompt"],
            solution_steps=[
                we_params["step1"],
                setup_eq,
            ],
            step_labels=[
                "Identify the specific faces or dashed fold lines requested",
                "Total the counted items carefully on the 2D net",
            ],
            step_highlight_ids=[None, None],
            faded_step_prompt_latex="$N = \\square$",
            faded_step_canonical_answer=str(ans),
            notebook_title=spec_title,
            diagram_spec=we_rendered["diagram"],
        )

    # net_prism_dimensions_numeric
    mode = we_params["sub_variant"]
    canon = we_rendered["target_list"][0]
    if mode == "cylinder_circumference":
        sym = "L"
        labels = [
            "Write the circumference formula for the curved rectangle length",
            "Substitute the circular base radius $r$",
            "Simplify the exact multiple of $\\pi$ before rounding to $2$ decimal places",
        ]
    elif mode == "cuboid_net_span":
        sym = "W" if we_params["axis"] == "horizontal" else "H_{\\text{net}}"
        labels = [
            "Write the sum of consecutive face widths along the required span",
            "Substitute the labelled net dimensions",
            "Simplify before computing the final total",
        ]
    else:
        sym = "W"
        labels = [
            "Multiply one equilateral triangle side by the $3$ lateral rectangles",
            "Substitute the labelled base side length",
        ]

    return build_geometry_worked_example(
        rule_summary_sa_latex=rule_summary,
        example_prompt_sa_latex=we_rendered["prompt"],
        solution_steps=we_rendered["steps"][:-1],
        step_labels=labels,
        step_highlight_ids=[None] * len(labels),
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
) -> tuple[dict[str, Any], int, random.Random]:
    base_seed = seed if seed is not None else 1
    for attempt in range(1, 40):
        cand_seed = base_seed + attempt * 7 + 3
        cand_rng = make_rng(NODE_ID, kp_level, cand_seed, salt=700 + attempt)
        cand = _sample_params(task_id, sub_variant, cand_seed, cand_rng, occ=occ + attempt)
        if "ans_dec" in cand:
            cand_ans = format_sa_canonical(
                cand["ans_dec"],
                decimals=2,
                strip_trailing_zeros=(cand.get("sub_variant") != "cylinder_circumference"),
            )
        elif "ans_val" in cand:
            cand_ans = str(cand["ans_val"])
        else:
            cand_ans = str(cand.get("target_label") or cand.get("correct") or "")
        cand_tag = cand.get("specimen_tag")
        if cand_ans != active_ans and (active_tag is None or cand_tag != active_tag):
            return cand, cand_seed, cand_rng
    fallback_seed = base_seed + 99
    fallback_rng = make_rng(NODE_ID, kp_level, fallback_seed, salt=999)
    return (
        _sample_params(task_id, sub_variant, fallback_seed, fallback_rng, occ=occ + 5),
        fallback_seed,
        fallback_rng,
    )


@register_node_generator(NODE_ID)
class NetsOf3DObjectsGenerator(QuestionGenerator):
    """Atomic micro-generator for gr9_ssg_007: 2D Nets of 3D Objects."""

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
        eff_seed = seed if seed is not None else rng.randint(1, 9999)
        rendered = _render_problem(task_id, params, rng, seed=eff_seed)

        active_ans = rendered["target_list"][0]
        we_params, we_seed, we_rng = _sample_distinct_we_params(
            task_id, sub_variant, kp_level, seed, occ, active_ans, params.get("specimen_tag")
        )
        worked_example = _build_worked_example(
            task_id, kp_level, we_params, we_seed, we_rng, str(spec["title"])
        )

        seed_params_safe: dict[str, Any] = {}
        for k, v in params.items():
            if k in ("ans_dec", "distractors", "item_prompt", "prompt", "step1", "step2"):
                continue
            seed_params_safe[k] = float(v) if isinstance(v, Decimal) else v

        is_mcq = task["ui_input_type"] == "single_select_mcq"
        if is_mcq:
            misconceptions = rendered["misconceptions"]
        else:
            fallback_base = int(params["ans_dec"]) if "ans_dec" in params else int(params["ans_val"])
            misconceptions = sanitize_geometry_misconceptions(
                rendered["misconceptions"],
                canonical_expr_strings=rendered["target_list"],
                socratic_steps=rendered["socratic"],
                fallback_base=max(6, fallback_base),
                fallback_msg="Check the 2D net diagram carefully and match every edge to its 3D solid dimension.",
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
            expect_integer=(task_id == "net_count_faces_numeric"),
            format_caps_thousands=True,
            diagram_spec=rendered["diagram"],
        )
