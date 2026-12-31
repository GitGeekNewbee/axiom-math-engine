"""Standalone micro-generator for gr9_ssg_006: Geometric Properties of 3D Objects."""

from __future__ import annotations

import random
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
    pick_from_pool,
    select_cycled_slot,
    to_dec,
)
from generators.grade9._solids import (
    build_cylinder_diagram,
    build_rectangular_prism_diagram,
    build_sphere_diagram,
    build_square_pyramid_diagram,
    build_triangular_prism_diagram,
    build_triangular_pyramid_diagram,
    format_sa_dim,
)

NODE_ID = "gr9_ssg_006"

_RULE_SUMMARY_BY_KP: dict[int, str] = {
    1: (
        "**Geometric Properties of 3D Objects:**\n"
        "1. **Prisms** have two congruent parallel polygonal bases joined by rectangular lateral faces; **pyramids** have one polygonal base and triangular lateral faces meeting at an apex.\n"
        "2. **Cylinders** have $2$ congruent circular bases and $1$ curved lateral surface; **spheres** have $1$ continuous curved surface with $0$ flat faces, $0$ edges, and $0$ vertices."
    ),
    2: (
        "**Counting Faces ($F$), Vertices ($V$), and Edges ($E$):**\n"
        "1. For an $n$-gonal **right prism**: $F = n + 2$, $V = 2n$, and $E = 3n$.\n"
        "2. For an $n$-gonal **right pyramid**: $F = n + 1$, $V = n + 1$, and $E = 2n$. Always count hidden dashed edges and back faces too."
    ),
    3: (
        "**Euler's Formula, Polyhedra vs Non-Polyhedra, and Cross-Sections:**\n"
        "1. Every convex **polyhedron** (flat polygonal faces only) satisfies **Euler's formula**: $F + V - E = 2$ (so $F + V = E + 2$).\n"
        "2. **Spheres** and **cylinders** are **non-polyhedra** because they have curved surfaces — Euler's formula does not apply to them. Slicing a solid with a flat plane reveals a 2D **cross-section**."
    ),
    4: (
        "**Synthesis — $n$-Gonal Relationships and Reverse Identification:**\n"
        "1. Use the given count to solve for the base polygon side count $n$ first, then compute the required property ($F$, $V$, or $E$).\n"
        "2. Verify every convex polyhedron with Euler's formula ($F + V - E = 2$) and check base shapes carefully."
    ),
}

_TIER_SLOTS: dict[int, list[tuple[str, str | None]]] = {
    1: [
        ("solid_identify_from_diagram_mcq", "name_solid"),
        ("solid_flat_vs_curved_mcq", None),
        ("solid_identify_from_diagram_mcq", "base_shape"),
        ("solid_flat_vs_curved_mcq", None),
    ],
    2: [
        ("solid_count_fve_visual", "F"),
        ("solid_count_fve_polygonal_base", "E"),
        ("solid_count_fve_visual", "E"),
        ("solid_count_fve_polygonal_base", "F"),
        ("solid_count_fve_visual", "V"),
        ("solid_count_fve_polygonal_base", "V"),
    ],
    3: [
        ("solid_euler_missing_count", "E"),
        ("solid_polyhedron_and_cross_section_mcq", "polyhedron_vs_non"),
        ("solid_euler_missing_count", "F"),
        ("solid_polyhedron_and_cross_section_mcq", "cross_section"),
        ("solid_euler_missing_count", "V"),
        ("solid_polyhedron_and_cross_section_mcq", "cross_section"),
    ],
    4: [
        ("solid_ngonal_from_property", "prism"),
        ("solid_reverse_identify_mcq", None),
        ("solid_ngonal_from_property", "pyramid"),
        ("solid_reverse_identify_mcq", None),
    ],
}

# ---------------------------------------------------------------------------
# Curated Disjoint Parameter Pools (never reusing lesson.md dimensions)
# ---------------------------------------------------------------------------

# KP 1 solids: (solid_key, display_name, base_desc, surface_desc, dim_seed_tuple)
_KP1_SOLIDS_POOL: tuple[tuple[str, str, str, str, tuple[int, ...]], ...] = (
    (
        "sphere",
        "Sphere",
        "No flat bases — every surface point is equidistant from the centre",
        "0 flat faces and 1 continuous curved surface",
        (6, 8, 9, 10),
    ),
    (
        "cylinder",
        "Closed right circular cylinder",
        "Two congruent parallel circular bases",
        "2 flat circular faces and 1 curved lateral surface",
        (3, 6, 7, 8),
    ),
    (
        "cube",
        "Cube",
        "Six congruent square faces meeting at right angles",
        "6 flat square faces and 0 curved surfaces",
        (4, 5, 7, 8),
    ),
    (
        "rectangular_prism",
        "Rectangular prism (cuboid)",
        "Two congruent parallel rectangular bases with rectangular sides",
        "6 flat rectangular faces and 0 curved surfaces",
        (10, 4, 6),
    ),
    (
        "triangular_prism",
        "Right triangular prism",
        "Two congruent parallel triangular bases",
        "5 flat faces (2 triangles and 3 rectangles) and 0 curved surfaces",
        (6, 4, 12),
    ),
    (
        "square_pyramid",
        "Square-based pyramid",
        "One square base with 4 triangular faces meeting at an apex",
        "5 flat faces (1 square and 4 triangles) and 0 curved surfaces",
        (8, 10),
    ),
    (
        "triangular_pyramid",
        "Triangular-based pyramid (tetrahedron)",
        "One triangular base with 3 triangular side faces meeting at an apex",
        "4 flat triangular faces and 0 curved surfaces",
        (6, 8, 9, 10),
    ),
)

_ALL_SOLID_NAMES: tuple[str, ...] = tuple(item[1] for item in _KP1_SOLIDS_POOL)
_ALL_BASE_DESCS: tuple[str, ...] = tuple(item[2] for item in _KP1_SOLIDS_POOL)
_ALL_SURFACE_DESCS: tuple[str, ...] = tuple(item[3] for item in _KP1_SOLIDS_POOL)

# KP 2a: Visual polyhedra F, V, E counts
_KP2_VISUAL_POLYHEDRA: tuple[dict[str, Any], ...] = (
    {
        "solid_key": "cube",
        "name": "cube",
        "F": 6,
        "V": 8,
        "E": 12,
        "traps": {"F": 3, "V": 7, "E": 9},
        "dims": (5, 5, 5),
    },
    {
        "solid_key": "rectangular_prism",
        "name": "rectangular prism",
        "F": 6,
        "V": 8,
        "E": 12,
        "traps": {"F": 3, "V": 7, "E": 9},
        "dims": (12, 4, 6),
    },
    {
        "solid_key": "triangular_prism",
        "name": "right triangular prism",
        "F": 5,
        "V": 6,
        "E": 9,
        "traps": {"F": 2, "V": 5, "E": 6},
        "dims": (6, 4, 14),
    },
    {
        "solid_key": "square_pyramid",
        "name": "square-based pyramid",
        "F": 5,
        "V": 5,
        "E": 8,
        "traps": {"F": 4, "V": 4, "E": 5},
        "dims": (8, 10),
    },
    {
        "solid_key": "triangular_pyramid",
        "name": "triangular-based pyramid (tetrahedron)",
        "F": 4,
        "V": 4,
        "E": 6,
        "traps": {"F": 3, "V": 3, "E": 5},
        "dims": (8,),
    },
    {
        "solid_key": "rectangular_prism",
        "name": "rectangular prism",
        "F": 6,
        "V": 8,
        "E": 12,
        "traps": {"F": 4, "V": 6, "E": 8},
        "dims": (14, 6, 8),
    },
    {
        "solid_key": "triangular_prism",
        "name": "right-angled triangular prism",
        "F": 5,
        "V": 6,
        "E": 9,
        "traps": {"F": 3, "V": 4, "E": 6},
        "dims": (8, 6, 15),
        "right_angled": True,
    },
    {
        "solid_key": "square_pyramid",
        "name": "square-based pyramid",
        "F": 5,
        "V": 5,
        "E": 8,
        "traps": {"F": 3, "V": 4, "E": 6},
        "dims": (10, 12),
    },
)

# KP 2b: Polygonal-base prisms and pyramids
_KP2_POLY_BASE_POOL: tuple[tuple[str, str, int], ...] = (
    ("prism", "pentagonal", 5),
    ("prism", "hexagonal", 6),
    ("prism", "heptagonal", 7),
    ("prism", "octagonal", 8),
    ("pyramid", "pentagonal", 5),
    ("pyramid", "hexagonal", 6),
    ("pyramid", "heptagonal", 7),
    ("pyramid", "octagonal", 8),
)

# KP 3a: Euler's formula F + V - E = 2 pool
_KP3_EULER_POOL: tuple[tuple[str, int, int, int, str | None], ...] = (
    ("right triangular prism", 5, 6, 9, "triangular_prism"),
    ("rectangular prism", 6, 8, 12, "rectangular_prism"),
    ("square-based pyramid", 5, 5, 8, "square_pyramid"),
    ("triangular-based pyramid (tetrahedron)", 4, 4, 6, "triangular_pyramid"),
    ("pentagonal prism", 7, 10, 15, None),
    ("hexagonal prism", 8, 12, 18, None),
    ("pentagonal pyramid", 6, 6, 10, None),
    ("hexagonal pyramid", 7, 7, 12, None),
    ("regular octahedron", 8, 6, 12, None),
    ("octagonal prism", 10, 16, 24, None),
    ("heptagonal prism", 9, 14, 21, None),
    ("regular dodecahedron", 12, 20, 30, None),
    ("regular icosahedron", 20, 12, 30, None),
    ("octagonal pyramid", 9, 9, 16, None),
)

# KP 3b: Polyhedra vs non-polyhedra MCQ items (every step <= 95 chars, max one '=' per line)
_KP3_POLYHEDRON_MCQ_POOL: tuple[dict[str, Any], ...] = (
    {
        "solid_key": "cylinder",
        "prompt": "Look at closed cylinder $S_{{{tag}}}$ shown. Is it a polyhedron, and does Euler's formula ($F + V - E = 2$) apply?",
        "correct": "No — a cylinder has a curved surface, so it is a non-polyhedron and Euler's formula does not apply",
        "distractors": [
            "Yes — a cylinder has flat circular bases, so it is a polyhedron and Euler's formula applies",
            "No — a cylinder is a polyhedron, but Euler's formula only applies to cubes",
            "Yes — a cylinder has 3 faces, 0 vertices, and 2 edges, which satisfies $F + V - E = 2$",
        ],
        "step1": "A polyhedron must have only flat polygonal faces joined along straight edges.",
        "step2": "A cylinder has a curved surface and circular bases, so it is a non-polyhedron.",
    },
    {
        "solid_key": "sphere",
        "prompt": "Look at sphere $S_{{{tag}}}$ shown. Why is a sphere classified as a non-polyhedron?",
        "correct": "Its entire boundary is a single curved surface with 0 flat polygonal faces",
        "distractors": [
            "It has too many vertices for Euler's formula to work",
            "It has 2 flat circular bases joined by straight edges",
            "Every 3D solid with a radius is automatically a prism",
        ],
        "step1": "Polyhedra are enclosed strictly by flat polygonal faces joined along straight edges.",
        "step2": "A sphere has $0$ flat faces and $1$ curved surface, so it is a non-polyhedron.",
    },
    {
        "solid_key": "triangular_prism",
        "prompt": "Look at triangular prism $S_{{{tag}}}$ shown. Is this solid a polyhedron, and does Euler's formula apply?",
        "correct": "Yes — all 5 faces are flat polygons (triangles and rectangles), so $F + V - E = 2$ holds",
        "distractors": [
            "No — prisms have curved surfaces so Euler's formula fails",
            "Yes — it is a polyhedron, but $F + V - E = 0$ for triangular prisms",
            "No — only solids with square faces are polyhedra",
        ],
        "step1": "All $5$ faces ($2$ triangles and $3$ rectangles) are flat polygons with straight edges.",
        "step2": "Substitute into Euler's formula: $5 + 6 - 9 = 2$ (polyhedron confirmed).",
    },
    {
        "solid_key": "square_pyramid",
        "prompt": "Look at square-based pyramid $S_{{{tag}}}$ shown. Which classification statement is true?",
        "correct": "It is a polyhedron with 5 flat polygonal faces, and $5 + 5 - 8 = 2$ satisfies Euler's formula",
        "distractors": [
            "It is a non-polyhedron because its faces meet at a single apex",
            "It is a polyhedron, but Euler's formula gives $F + V - E = 0$ for pyramids",
            "It is a prism because it has a flat square base",
        ],
        "step1": "Every face is a flat polygon ($1$ square base and $4$ triangular faces).",
        "step2": "With $5$ faces, $5$ vertices, and $8$ edges, Euler's formula gives $5 + 5 - 8 = 2$.",
    },
    {
        "solid_key": "triangular_pyramid",
        "prompt": "Look at tetrahedron $S_{{{tag}}}$ shown. Why does Euler's formula ($F + V - E = 2$) apply to it?",
        "correct": "It is a convex polyhedron made entirely of 4 flat triangular faces ($4 + 4 - 6 = 2$)",
        "distractors": [
            "It has a curved base that wraps around 3 straight edges",
            "Euler's formula applies to every 3D solid, including spheres and cylinders",
            "It is a prism with 2 parallel triangular bases",
        ],
        "step1": "A tetrahedron has $4$ flat triangular faces, $4$ vertices, and $6$ straight edges.",
        "step2": "Because every face is a flat polygon, Euler's formula $F + V - E = 2$ applies.",
    },
    {
        "solid_key": "cube",
        "prompt": "Look at cube $S_{{{tag}}}$ shown. Which statement correctly classifies this $3\\text{{D}}$ solid?",
        "correct": "It is a regular polyhedron (a special right prism) with 6 congruent square faces",
        "distractors": [
            "It is a non-polyhedron because opposite faces are parallel",
            "It is a pyramid because all its edges have equal length",
            "It has 6 faces, 6 vertices, and 12 edges",
        ],
        "step1": "All $6$ faces are congruent flat squares meeting along $12$ edges at $8$ vertices.",
        "step2": "Substitute into Euler's formula: $6 + 8 - 12 = 2$.",
    },
)

# KP 3b (sub-variant 2): 2D Cross-Sections MCQ items
_KP3_CROSS_SECTION_POOL: tuple[dict[str, Any], ...] = (
    {
        "solid_key": "cylinder",
        "prompt": "Right circular cylinder $C_{{{tag}}}$ is sliced by a flat plane parallel to its circular base. What $2\\text{{D}}$ shape is the cross-section?",
        "correct": "A circle congruent to the base",
        "distractors": ["A rectangle", "A triangle", "A square"],
        "step1": "A cut parallel to the circular base stays the same radius all the way around.",
        "step2": "Therefore the cross-section is a circle congruent to the base.",
    },
    {
        "solid_key": "cylinder",
        "prompt": "Right circular cylinder $C_{{{tag}}}$ is sliced vertically perpendicular to its base through the centre axis. What $2\\text{{D}}$ shape is formed?",
        "correct": "A rectangle",
        "distractors": ["A circle", "A triangle", "A pentagon"],
        "step1": "The vertical cut spans height $h$ on both sides and diameter $d$ at top and bottom.",
        "step2": "Opposite parallel equal sides with $90^\\circ$ corners form a rectangle.",
    },
    {
        "solid_key": "sphere",
        "prompt": "Sphere $C_{{{tag}}}$ is sliced by any flat plane passing through it. What $2\\text{{D}}$ cross-section shape is always formed?",
        "correct": "A circle",
        "distractors": ["A rectangle", "A square", "A triangle"],
        "step1": "A sphere is completely symmetric in every direction from its centre.",
        "step2": "Every flat plane slice through a sphere produces a circular cross-section.",
    },
    {
        "solid_key": "triangular_prism",
        "prompt": "Right triangular prism $C_{{{tag}}}$ is sliced parallel to its front triangular base. What $2\\text{{D}}$ shape is the cross-section?",
        "correct": "A triangle congruent to the base",
        "distractors": ["A circle", "A rectangle", "A pentagon"],
        "step1": "A right prism has a uniform cross-section along its entire length.",
        "step2": "Slicing parallel to the triangular base yields a congruent triangle.",
    },
    {
        "solid_key": "square_pyramid",
        "prompt": "Square-based pyramid $C_{{{tag}}}$ is sliced parallel to its square base halfway up to the apex. What $2\\text{{D}}$ shape is formed?",
        "correct": "A smaller square",
        "distractors": ["A triangle", "A circle", "A trapezium"],
        "step1": "Slicing a pyramid parallel to its base produces a smaller similar copy of the base.",
        "step2": "Since the base is a square, the parallel cross-section is a smaller square.",
    },
    {
        "solid_key": "square_pyramid",
        "prompt": "Square-based pyramid $C_{{{tag}}}$ is sliced vertically through the apex and opposite base midpoints. What $2\\text{{D}}$ shape is formed?",
        "correct": "An isosceles triangle",
        "distractors": ["A square", "A rectangle", "A circle"],
        "step1": "The slice meets the base along one straight line and rises symmetrically to the apex.",
        "step2": "Three straight edges with two equal slant sides form an isosceles triangle.",
    },
    {
        "solid_key": "rectangular_prism",
        "prompt": "Rectangular prism $C_{{{tag}}}$ is sliced parallel to its front rectangular face. What $2\\text{{D}}$ shape is the cross-section?",
        "correct": "A rectangle congruent to the front face",
        "distractors": ["A triangle", "A circle", "A hexagon"],
        "step1": "Every prism has a uniform cross-section parallel to its base or front face.",
        "step2": "The cross-section is a rectangle congruent to the front face.",
    },
)

# KP 4a: n-gonal synthesis
_KP4_PRISM_POOL: tuple[tuple[int, str, str], ...] = (
    (5, "E", "F"),
    (6, "E", "V"),
    (7, "F", "E"),
    (8, "E", "F"),
    (5, "V", "E"),
    (6, "F", "V"),
    (8, "V", "F"),
    (9, "E", "V"),
    (10, "F", "E"),
    (7, "V", "F"),
    (9, "F", "E"),
    (10, "E", "V"),
)

_KP4_PYRAMID_POOL: tuple[tuple[int, str, str], ...] = (
    (5, "E", "F"),
    (6, "E", "V"),
    (7, "F", "E"),
    (8, "E", "F"),
    (5, "F", "E"),
    (6, "V", "E"),
    (8, "V", "E"),
    (9, "E", "V"),
    (10, "F", "E"),
    (7, "V", "E"),
    (9, "F", "E"),
    (10, "E", "F"),
)

# KP 4b: Reverse-identify 3D solid from verbal properties + Euler verification (steps <= 95 chars, max 1 '=')
_KP4_REVERSE_ID_POOL: tuple[dict[str, Any], ...] = (
    {
        "solid_key": "triangular_prism",
        "prompt": "Solid $R_{{{tag}}}$ is a polyhedron with $F = 5$, $V = 6$, and $E = 9$ ($5 + 6 - 9 = 2$). Two opposite faces are congruent triangles and the other $3$ faces are rectangles. Identify this solid.",
        "correct": "Right triangular prism",
        "distractors": ["Square-based pyramid", "Triangular-based pyramid (tetrahedron)", "Rectangular prism"],
        "step1": "Counts of $5$ faces, $6$ vertices, and $9$ edges match a prism with $n = 3$.",
        "step2": "Two parallel congruent triangular bases joined by $3$ rectangles form a triangular prism.",
    },
    {
        "solid_key": "square_pyramid",
        "prompt": "Solid $R_{{{tag}}}$ is a polyhedron with $F = 5$, $V = 5$, and $E = 8$ ($5 + 5 - 8 = 2$). One face is a square and the remaining faces meet at an apex. Identify this solid.",
        "correct": "Square-based pyramid",
        "distractors": ["Right triangular prism", "Cube", "Triangular-based pyramid (tetrahedron)"],
        "step1": "Equal faces and vertices ($5$ each) with $8$ edges match a pyramid with $n = 4$.",
        "step2": "One square base with $4$ triangular faces meeting at an apex is a square-based pyramid.",
    },
    {
        "solid_key": "pentagonal_prism",
        "prompt": "Right prism $R_{{{tag}}}$ satisfies Euler's formula with $F = 7$, $V = 10$, and $E = 15$. Two parallel bases are joined by $5$ rectangular faces. Identify this solid.",
        "correct": "Pentagonal prism",
        "distractors": ["Pentagonal pyramid", "Hexagonal prism", "Hexagonal pyramid"],
        "step1": "For a prism, $n + 2 = 7$ gives $5$ sides per base ($10$ vertices and $15$ edges).",
        "step2": "A right prism with $5$-sided polygonal bases is a pentagonal prism.",
    },
    {
        "solid_key": "hexagonal_prism",
        "prompt": "Right prism $R_{{{tag}}}$ has $F = 8$, $V = 12$, and $E = 18$ ($8 + 12 - 18 = 2$). Its two congruent parallel bases are joined by $6$ rectangles. Identify this solid.",
        "correct": "Hexagonal prism",
        "distractors": ["Hexagonal pyramid", "Octagonal prism", "Pentagonal prism"],
        "step1": "For a prism, $n + 2 = 8$ gives $6$ sides per base ($12$ vertices and $18$ edges).",
        "step2": "A right prism with $6$-sided polygonal bases is a hexagonal prism.",
    },
    {
        "solid_key": "triangular_pyramid",
        "prompt": "Polyhedron $R_{{{tag}}}$ has $F = 4$, $V = 4$, and $E = 6$ ($4 + 4 - 6 = 2$). Every face is a flat triangle. Identify this $3\\text{{D}}$ solid.",
        "correct": "Triangular-based pyramid (tetrahedron)",
        "distractors": ["Right triangular prism", "Square-based pyramid", "Pentagonal pyramid"],
        "step1": "Counts $4$ faces, $4$ vertices, and $6$ edges match a pyramid with $n = 3$.",
        "step2": "A pyramid with $4$ triangular faces in total is a tetrahedron.",
    },
    {
        "solid_key": "cylinder",
        "prompt": "Closed solid $R_{{{tag}}}$ has $2$ congruent circular flat faces, $1$ curved surface, and $0$ vertices. Euler's formula does not apply. Identify this $3\\text{{D}}$ object.",
        "correct": "Closed right circular cylinder",
        "distractors": ["Sphere", "Circular-based prism", "Rectangular prism"],
        "step1": "The curved lateral surface shows it is a non-polyhedron.",
        "step2": "Two parallel circular bases joined by $1$ curved surface define a closed cylinder.",
    },
    {
        "solid_key": "sphere",
        "prompt": "Object $R_{{{tag}}}$ has $0$ flat faces, $0$ edges, $0$ vertices, and every flat plane slice produces a circular cross-section. Identify this $3\\text{{D}}$ object.",
        "correct": "Sphere",
        "distractors": ["Closed right circular cylinder", "Cube", "Triangular-based pyramid (tetrahedron)"],
        "step1": "Zero flat faces and zero edges identify a completely curved non-polyhedron.",
        "step2": "A sphere is the only solid whose cross-section in every direction is a circle.",
    },
    {
        "solid_key": "pentagonal_pyramid",
        "prompt": "Polyhedron $R_{{{tag}}}$ has $F = 6$, $V = 6$, and $E = 10$ ($6 + 6 - 10 = 2$). Five of its faces are triangles meeting at a single apex. Identify this solid.",
        "correct": "Pentagonal pyramid",
        "distractors": ["Pentagonal prism", "Cube", "Hexagonal pyramid"],
        "step1": "Equal faces and vertices ($6$ each) with $10$ edges match a pyramid with $n = 5$.",
        "step2": "One pentagonal base plus $5$ triangular faces meeting at an apex is a pentagonal pyramid.",
    },
)


def _metric_word(sym: str) -> str:
    return {"F": "faces", "V": "vertices", "E": "edges"}[sym]


def _count_for_ngonal(family: str, n: int, sym: str) -> int:
    if family == "prism":
        return {"F": n + 2, "V": 2 * n, "E": 3 * n}[sym]
    return {"F": n + 1, "V": n + 1, "E": 2 * n}[sym]


def _formula_latex_for_ngonal(family: str, sym: str) -> str:
    if family == "prism":
        return {"F": "F = n + 2", "V": "V = 2n", "E": "E = 3n"}[sym]
    return {"F": "F = n + 1", "V": "V = n + 1", "E": "E = 2n"}[sym]


def _specimen_tag(seed: int, occ: int, salt: int) -> int:
    """Deterministic 2-digit specimen ID with varying leading digits across seeds."""
    return 11 + ((seed * 17 + occ * 11 + salt * 7) % 88)


def _build_solid_diagram_by_key(
    solid_key: str,
    seed: int,
    *,
    dims: tuple[int, ...] | None = None,
    right_angled: bool = False,
) -> dict[str, Any]:
    units = ("cm", "m", "mm")
    u = units[seed % len(units)]

    if solid_key == "sphere":
        r_val = dims[seed % len(dims)] if dims else (6 + (seed % 5))
        use_d = bool(seed % 2 == 1)
        lbl = f"d = {format_sa_dim(2 * r_val, u)}" if use_d else f"r = {format_sa_dim(r_val, u)}"
        return build_sphere_diagram(lbl, use_diameter=use_d)

    if solid_key == "cylinder":
        r_val = dims[seed % len(dims)] if dims else (3 + (seed % 5))
        h_val = r_val + 6 + (seed % 4)
        return build_cylinder_diagram(
            f"r = {format_sa_dim(r_val, u)}",
            f"h = {format_sa_dim(h_val, u)}",
            variant="closed",
            show_axis=bool(seed % 3 == 0),
        )

    if solid_key == "cube":
        s_val = dims[0] if dims else (4 + (seed % 5))
        s_lbl = format_sa_dim(s_val, u)
        return build_rectangular_prism_diagram(s_lbl, s_lbl, s_lbl, is_cube=True)

    if solid_key == "rectangular_prism":
        l_v, b_v, h_v = dims if (dims and len(dims) == 3) else (10 + (seed % 5), 4 + (seed % 3), 6 + (seed % 4))
        return build_rectangular_prism_diagram(
            format_sa_dim(l_v, u),
            format_sa_dim(b_v, u),
            format_sa_dim(h_v, u),
            is_cube=False,
        )

    if solid_key == "triangular_prism":
        b_v, th_v, len_v = dims if (dims and len(dims) == 3) else (6 + (seed % 4), 4 + (seed % 3), 12 + (seed % 5))
        return build_triangular_prism_diagram(
            format_sa_dim(b_v, u),
            format_sa_dim(th_v, u),
            format_sa_dim(len_v, u),
            right_angled=right_angled or bool(seed % 2 == 1),
        )

    if solid_key == "square_pyramid":
        b_v, h_v = dims if (dims and len(dims) == 2) else (8 + 2 * (seed % 3), 10 + (seed % 4))
        return build_square_pyramid_diagram(
            format_sa_dim(b_v, u),
            height_label=f"h = {format_sa_dim(h_v, u)}",
        )

    e_val = dims[seed % len(dims)] if dims else (6 + (seed % 5))
    return build_triangular_pyramid_diagram(edge_label=format_sa_dim(e_val, u))


def _sample_params(
    task_id: str,
    sub_variant: str | None,
    seed: int | None,
    rng: random.Random,
    occ: int,
) -> dict[str, Any]:
    eff_s = seed if seed is not None else rng.randint(1, 999)

    if task_id == "solid_identify_from_diagram_mcq":
        mode = sub_variant if sub_variant in ("name_solid", "base_shape") else "name_solid"
        item = pick_from_pool(_KP1_SOLIDS_POOL, NODE_ID, seed, rng, salt=11 if mode == "name_solid" else 13, occ=occ)
        solid_key, display_name, base_desc, surface_desc, dims = item
        return {
            "sub_variant": mode,
            "solid_key": solid_key,
            "display_name": display_name,
            "base_desc": base_desc,
            "surface_desc": surface_desc,
            "dims": dims,
            "specimen_tag": _specimen_tag(eff_s, occ, 11 if mode == "name_solid" else 13),
            "target_label": display_name if mode == "name_solid" else base_desc,
        }

    if task_id == "solid_flat_vs_curved_mcq":
        item = pick_from_pool(_KP1_SOLIDS_POOL, NODE_ID, seed, rng, salt=17, occ=occ)
        solid_key, display_name, base_desc, surface_desc, dims = item
        return {
            "sub_variant": "flat_vs_curved",
            "solid_key": solid_key,
            "display_name": display_name,
            "base_desc": base_desc,
            "surface_desc": surface_desc,
            "dims": dims,
            "specimen_tag": _specimen_tag(eff_s, occ, 17),
            "target_label": surface_desc,
        }

    if task_id == "solid_count_fve_visual":
        metric = sub_variant if sub_variant in ("F", "V", "E") else "F"
        item = pick_from_pool(_KP2_VISUAL_POLYHEDRA, NODE_ID, seed, rng, salt=23 + ord(metric), occ=occ)
        ans_val = int(item[metric])
        trap_val = int(item["traps"][metric])
        assert trap_val != ans_val
        return {
            "sub_variant": metric,
            "solid_key": item["solid_key"],
            "solid_name": item["name"],
            "metric_sym": metric,
            "metric_word": _metric_word(metric),
            "F": int(item["F"]),
            "V": int(item["V"]),
            "E": int(item["E"]),
            "ans_val": ans_val,
            "trap_alt_count": trap_val,
            "dims": item["dims"],
            "specimen_tag": _specimen_tag(eff_s, occ, 23 + ord(metric)),
            "right_angled": bool(item.get("right_angled", False)),
        }

    if task_id == "solid_count_fve_polygonal_base":
        metric = sub_variant if sub_variant in ("F", "V", "E") else "E"
        family, poly_adj, n = pick_from_pool(_KP2_POLY_BASE_POOL, NODE_ID, seed, rng, salt=29 + ord(metric), occ=occ)
        ans_val = _count_for_ngonal(family, n, metric)
        other_family = "pyramid" if family == "prism" else "prism"
        cand_trap = _count_for_ngonal(other_family, n, metric)
        if cand_trap == ans_val:
            cand_trap = n
        assert cand_trap != ans_val
        return {
            "sub_variant": f"{family}_{metric}",
            "family": family,
            "poly_adj": poly_adj,
            "solid_desc": f"{poly_adj} {family}",
            "base_n": n,
            "metric_sym": metric,
            "metric_word": _metric_word(metric),
            "ans_val": ans_val,
            "trap_alt_count": cand_trap,
        }

    if task_id == "solid_euler_missing_count":
        target_sym = sub_variant if sub_variant in ("F", "V", "E") else "E"
        name, f_v, v_v, e_v, solid_key = pick_from_pool(
            _KP3_EULER_POOL, NODE_ID, seed, rng, salt=37 + ord(target_sym), occ=occ
        )
        assert f_v + v_v - e_v == 2
        if target_sym == "E":
            ans_val = e_v
            trap_forgot_two = f_v + v_v
            trap_wrong_sign = f_v + v_v + 2
        elif target_sym == "F":
            ans_val = f_v
            trap_forgot_two = e_v - v_v
            trap_wrong_sign = e_v - v_v - 2
            if trap_wrong_sign <= 0 or trap_wrong_sign in (ans_val, trap_forgot_two):
                trap_wrong_sign = e_v + v_v - 2
        else:
            ans_val = v_v
            trap_forgot_two = e_v - f_v
            trap_wrong_sign = e_v - f_v - 2
            if trap_wrong_sign <= 0 or trap_wrong_sign in (ans_val, trap_forgot_two):
                trap_wrong_sign = e_v + f_v - 2
        assert ans_val != trap_forgot_two and ans_val != trap_wrong_sign
        return {
            "sub_variant": target_sym,
            "poly_name": name,
            "solid_key": solid_key,
            "F": f_v,
            "V": v_v,
            "E": e_v,
            "target_sym": target_sym,
            "target_word": _metric_word(target_sym),
            "ans_val": ans_val,
            "trap_forgot_two": trap_forgot_two,
            "trap_wrong_sign": trap_wrong_sign,
        }

    if task_id == "solid_polyhedron_and_cross_section_mcq":
        mode = sub_variant if sub_variant in ("polyhedron_vs_non", "cross_section") else "polyhedron_vs_non"
        pool = _KP3_POLYHEDRON_MCQ_POOL if mode == "polyhedron_vs_non" else _KP3_CROSS_SECTION_POOL
        item = pick_from_pool(pool, NODE_ID, seed, rng, salt=43 if mode == "polyhedron_vs_non" else 47, occ=occ)
        tag = _specimen_tag(eff_s, occ, 43 if mode == "polyhedron_vs_non" else 47)
        return {
            "sub_variant": mode,
            "solid_key": item["solid_key"],
            "specimen_tag": tag,
            "item_prompt": item["prompt"].format(tag=tag),
            "target_label": item["correct"],
            "distractors": list(item["distractors"]),
            "step1": item["step1"],
            "step2": item["step2"],
        }

    if task_id == "solid_ngonal_from_property":
        family = sub_variant if sub_variant in ("prism", "pyramid") else "prism"
        pool = _KP4_PRISM_POOL if family == "prism" else _KP4_PYRAMID_POOL
        n, given_sym, target_sym = pick_from_pool(pool, NODE_ID, seed, rng, salt=53 if family == "prism" else 59, occ=occ)
        given_val = _count_for_ngonal(family, n, given_sym)
        ans_val = _count_for_ngonal(family, n, target_sym)
        other_family = "pyramid" if family == "prism" else "prism"
        trap_wrong_family = _count_for_ngonal(other_family, n, target_sym)
        if trap_wrong_family == ans_val or trap_wrong_family == n:
            trap_wrong_family = ans_val + 2
        assert ans_val != n and ans_val != trap_wrong_family
        return {
            "sub_variant": f"{family}_{given_sym}_to_{target_sym}",
            "family": family,
            "base_n": n,
            "given_sym": given_sym,
            "given_word": _metric_word(given_sym),
            "given_val": given_val,
            "target_sym": target_sym,
            "target_word": _metric_word(target_sym),
            "ans_val": ans_val,
            "trap_base_n": n,
            "trap_wrong_family": trap_wrong_family,
        }

    if task_id == "solid_reverse_identify_mcq":
        item = pick_from_pool(_KP4_REVERSE_ID_POOL, NODE_ID, seed, rng, salt=67, occ=occ)
        tag = _specimen_tag(eff_s, occ, 67)
        return {
            "sub_variant": "reverse_id",
            "solid_key": item["solid_key"],
            "specimen_tag": tag,
            "item_prompt": item["prompt"].format(tag=tag),
            "target_label": item["correct"],
            "distractors": list(item["distractors"]),
            "step1": item["step1"],
            "step2": item["step2"],
        }

    raise ValueError(f"Unsupported task_id '{task_id}' in {NODE_ID}")


def _render_problem(
    task_id: str,
    params: dict[str, Any],
    rng: random.Random,
    *,
    seed: int,
) -> dict[str, Any]:
    if task_id == "solid_identify_from_diagram_mcq":
        solid_key = params["solid_key"]
        mode = params["sub_variant"]
        tag = params["specimen_tag"]
        diagram = _build_solid_diagram_by_key(solid_key, seed, dims=params["dims"])
        correct = params["target_label"]
        if mode == "name_solid":
            prompt = (
                f"Examine $3\\text{{D}}$ Solid $M_{{{tag}}}$ shown in the diagram. "
                f"Which geometric name correctly identifies this $3\\text{{D}}$ object?"
            )
            distractors = [name for name in _ALL_SOLID_NAMES if name != correct]
            rng.shuffle(distractors)
            steps = [
                f"Surfaces: {params['surface_desc'].lower()}.",
                f"Bases: {params['base_desc'].lower()}.",
                f"Solid $M_{{{tag}}}$ is a {correct}.",
            ]
            hint1 = "Check whether the solid has curved surfaces or only flat polygonal faces, and count its parallel bases."
            hint2 = "Compare the base shape and whether the side faces are rectangles (prism) or triangles meeting at an apex (pyramid)."
        else:
            prompt = (
                f"Study $3\\text{{D}}$ Solid $B_{{{tag}}}$ shown in the diagram. "
                f"Which description accurately identifies its base structure?"
            )
            distractors = [desc for desc in _ALL_BASE_DESCS if desc != correct]
            rng.shuffle(distractors)
            steps = [
                f"Solid $B_{{{tag}}}$ is a {params['display_name'].lower()}.",
                f"Base structure: {correct.lower()}.",
            ]
            hint1 = "Look at the top and bottom (or single base) of the solid: are there 2 parallel bases, 1 base with an apex, or no flat bases?"
            hint2 = "Identify the exact 2D shape of the base(s) shown in the diagram."
        mc_options, correct_opt = build_mc_options(correct, distractors[:3], rng, wrap_math=False)
        misconceptions = {
            opt.option_id: "Check whether the solid has flat polygonal bases or circular/curved surfaces, and whether side faces meet at an apex."
            for opt in mc_options
            if opt.option_id != correct_opt
        }
        socratic = [
            SocraticStepServerOnly(step_index=0, hint_sa_latex=hint1, expected_sub_answer_exprs=[correct_opt]),
            SocraticStepServerOnly(step_index=1, hint_sa_latex=hint2, expected_sub_answer_exprs=[correct_opt]),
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

    if task_id == "solid_flat_vs_curved_mcq":
        solid_key = params["solid_key"]
        tag = params["specimen_tag"]
        diagram = _build_solid_diagram_by_key(solid_key, seed, dims=params["dims"])
        correct = params["target_label"]
        distractors = [desc for desc in _ALL_SURFACE_DESCS if desc != correct]
        rng.shuffle(distractors)
        prompt = (
            f"Inspect $3\\text{{D}}$ Solid $F_{{{tag}}}$ shown in the diagram (including hidden dashed back edges). "
            f"Which option accurately describes its flat faces and curved surfaces?"
        )
        steps = [
            f"Recognise Solid $F_{{{tag}}}$ as a {params['display_name'].lower()}.",
            f"Surfaces: {correct}.",
        ]
        mc_options, correct_opt = build_mc_options(correct, distractors[:3], rng, wrap_math=False)
        misconceptions = {
            opt.option_id: "Count every flat face (including back and bottom faces) separately from any curved surface."
            for opt in mc_options
            if opt.option_id != correct_opt
        }
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex="First decide if the solid has any curved surface (like a sphere or cylinder) or only flat faces.",
                expected_sub_answer_exprs=[correct_opt],
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex="Count the flat faces carefully, including hidden back and bottom faces.",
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

    if task_id == "solid_count_fve_visual":
        solid_key = params["solid_key"]
        metric = params["metric_sym"]
        word = params["metric_word"]
        ans = int(params["ans_val"])
        trap_v = int(params["trap_alt_count"])
        tag = params["specimen_tag"]
        diagram = _build_solid_diagram_by_key(
            solid_key,
            seed,
            dims=params["dims"],
            right_angled=params["right_angled"],
        )
        prompt = (
            f"Examine {params['solid_name']} $P_{{{tag}}}$ shown in the diagram. "
            f"How many {word} (${metric}$) does this polyhedron have in total "
            f"(including hidden dashed parts)? Enter the whole number only."
        )
        steps = [
            f"Solid: {params['solid_name']}.",
            f"Count all visible and hidden dashed {word} systematically.",
            f"${metric} = {ans}$",
        ]
        distractor_nums = [trap_v, ans + 2, max(1, ans - 2)]
        mc_options, correct_opt = build_numeric_mc_options(to_dec(ans), distractor_nums, rng, decimals=0)
        misconceptions = {
            str(trap_v): (
                f"Remember to count all {word}, including hidden dashed back edges and unseen faces, "
                f"and check you are counting {word} rather than another property."
            ),
        }
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex=f"Identify the base shape first, then count both visible and dashed hidden {word}.",
                expected_sub_answer_exprs=[str(ans)],
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex=f"For this {params['solid_name']}, verify your count using $F + V - E = 2$.",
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

    if task_id == "solid_count_fve_polygonal_base":
        family = params["family"]
        poly_adj = params["poly_adj"]
        n = int(params["base_n"])
        metric = params["metric_sym"]
        word = params["metric_word"]
        ans = int(params["ans_val"])
        trap_v = int(params["trap_alt_count"])
        base_desc = (
            f"two parallel congruent {poly_adj} bases (${n}$ sides each) joined by rectangular faces"
            if family == "prism"
            else f"one {poly_adj} base (${n}$ sides) and ${n}$ triangular faces meeting at an apex"
        )
        prompt = (
            f"A right {poly_adj} {family} has {base_desc}. "
            f"Calculate its total number of {word} (${metric}$). Enter the whole number only."
        )
        formula = _formula_latex_for_ngonal(family, metric)
        sub_expr = {
            ("prism", "F"): f"{n} + 2",
            ("prism", "V"): f"2 \\times {n}",
            ("prism", "E"): f"3 \\times {n}",
            ("pyramid", "F"): f"{n} + 1",
            ("pyramid", "V"): f"{n} + 1",
            ("pyramid", "E"): f"2 \\times {n}",
        }[(family, metric)]
        steps = [
            f"${formula}$",
            f"${metric} = {sub_expr}$",
            f"${metric} = {ans}$",
        ]
        distractor_nums = [trap_v, n, ans + 2]
        mc_options, correct_opt = build_numeric_mc_options(to_dec(ans), distractor_nums, rng, decimals=0)
        misconceptions = {
            str(trap_v): f"Check the formula for a {family}: an $n$-gonal {family} has ${formula}$.",
            str(n): f"${n}$ is only the number of sides on the base polygon. Apply ${formula}$.",
        }
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex=f"Identify the base side count $n = {n}$ and write the {family} rule for {word}.",
                expected_sub_answer_exprs=[str(ans)],
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex=f"Substitute $n = {n}$ into ${formula}$.",
                expected_sub_answer_exprs=[str(ans)],
            ),
        ]
        return {
            "prompt": prompt,
            "target_list": [str(ans)],
            "steps": steps,
            "diagram": None,
            "mc_options": mc_options,
            "correct_opt": correct_opt,
            "misconceptions": misconceptions,
            "socratic": socratic,
        }

    if task_id == "solid_euler_missing_count":
        f_v, v_v, e_v = int(params["F"]), int(params["V"]), int(params["E"])
        target_sym = params["target_sym"]
        word = params["target_word"]
        ans = int(params["ans_val"])
        t_no2 = int(params["trap_forgot_two"])
        t_sign = int(params["trap_wrong_sign"])
        solid_key = params["solid_key"]
        diagram = _build_solid_diagram_by_key(solid_key, seed) if solid_key else None

        if target_sym == "E":
            given_text = f"$F = {f_v}$ faces and $V = {v_v}$ vertices"
            steps = [
                "$F + V - E = 2$",
                f"${f_v} + {v_v} - E = 2$",
                f"$E = {f_v + v_v} - 2$",
                f"$E = {ans}$",
            ]
            hint2 = f"Rearrange $F + V - E = 2$ to $E = {f_v} + {v_v} - 2$."
        elif target_sym == "F":
            given_text = f"$V = {v_v}$ vertices and $E = {e_v}$ edges"
            steps = [
                "$F + V - E = 2$",
                f"$F + {v_v} - {e_v} = 2$",
                f"$F = {e_v} - {v_v} + 2$",
                f"$F = {ans}$",
            ]
            hint2 = f"Rearrange $F + V - E = 2$ to $F = {e_v} - {v_v} + 2$."
        else:
            given_text = f"$F = {f_v}$ faces and $E = {e_v}$ edges"
            steps = [
                "$F + V - E = 2$",
                f"${f_v} + V - {e_v} = 2$",
                f"$V = {e_v} - {f_v} + 2$",
                f"$V = {ans}$",
            ]
            hint2 = f"Rearrange $F + V - E = 2$ to $V = {e_v} - {f_v} + 2$."

        prompt = (
            f"A convex polyhedron ({params['poly_name']}) has {given_text}. "
            f"Use Euler's formula ($F + V - E = 2$) to calculate the number of {word} (${target_sym}$). "
            f"Enter the whole number only."
        )
        mc_options, correct_opt = build_numeric_mc_options(
            to_dec(ans), [t_no2, t_sign, ans + 3], rng, decimals=0
        )
        misconceptions = {
            str(t_no2): "Do not forget the $2$ in Euler's formula: $F + V - E = 2$ (so $F + V = E + 2$).",
            str(t_sign): "Check the sign of $2$ when rearranging $F + V - E = 2$ to isolate the unknown.",
        }
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex="Start with Euler's formula $F + V - E = 2$ and substitute the two known counts.",
                expected_sub_answer_exprs=[str(ans)],
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex=hint2,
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

    if task_id == "solid_polyhedron_and_cross_section_mcq":
        diagram = _build_solid_diagram_by_key(params["solid_key"], seed)
        correct = params["target_label"]
        mc_options, correct_opt = build_mc_options(correct, params["distractors"], rng, wrap_math=False)
        steps = [params["step1"], params["step2"]]
        misconceptions = {
            opt.option_id: (
                "Remember: polyhedra have flat polygonal faces only (no curved surfaces), "
                "and a cross-section is the exact 2D shape revealed along the slicing plane."
            )
            for opt in mc_options
            if opt.option_id != correct_opt
        }
        if params["sub_variant"] == "polyhedron_vs_non":
            h1 = "Check whether every face of this solid is a flat polygon, or whether it has a curved surface."
            h2 = "Euler's formula $F + V - E = 2$ holds for convex polyhedra only, never for curved solids."
        else:
            h1 = "Visualise the flat slicing plane cutting straight through the 3D solid in the direction described."
            h2 = "Trace the 2D boundary formed where the slicing plane intersects the solid's faces or curved surface."
        socratic = [
            SocraticStepServerOnly(step_index=0, hint_sa_latex=h1, expected_sub_answer_exprs=[correct_opt]),
            SocraticStepServerOnly(step_index=1, hint_sa_latex=h2, expected_sub_answer_exprs=[correct_opt]),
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

    if task_id == "solid_ngonal_from_property":
        family = params["family"]
        n = int(params["base_n"])
        g_sym, g_word, g_val = params["given_sym"], params["given_word"], int(params["given_val"])
        t_sym, t_word, ans = params["target_sym"], params["target_word"], int(params["ans_val"])
        t_wf = int(params["trap_wrong_family"])
        g_formula = _formula_latex_for_ngonal(family, g_sym)
        t_formula = _formula_latex_for_ngonal(family, t_sym)

        prompt = (
            f"A right {family} has ${g_sym} = {g_val}$ {g_word}. "
            f"Use the $n$-gonal {family} relationships to determine how many {t_word} (${t_sym}$) it has. "
            f"Enter the whole number only."
        )
        g_eq = {
            ("prism", "F"): f"n + 2 = {g_val}",
            ("prism", "V"): f"2n = {g_val}",
            ("prism", "E"): f"3n = {g_val}",
            ("pyramid", "F"): f"n + 1 = {g_val}",
            ("pyramid", "V"): f"n + 1 = {g_val}",
            ("pyramid", "E"): f"2n = {g_val}",
        }[(family, g_sym)]
        t_sub = {
            ("prism", "F"): f"{n} + 2",
            ("prism", "V"): f"2 \\times {n}",
            ("prism", "E"): f"3 \\times {n}",
            ("pyramid", "F"): f"{n} + 1",
            ("pyramid", "V"): f"{n} + 1",
            ("pyramid", "E"): f"2 \\times {n}",
        }[(family, t_sym)]
        steps = [
            f"${g_eq}$",
            f"$n = {n}$",
            f"${t_formula}$",
            f"${t_sym} = {t_sub}$",
            f"${t_sym} = {ans}$",
        ]
        mc_options, correct_opt = build_numeric_mc_options(
            to_dec(ans), [n, t_wf, ans + 2], rng, decimals=0
        )
        misconceptions = {
            str(n): f"${n}$ is the number of sides on the base polygon. Now substitute $n = {n}$ into ${t_formula}$.",
            str(t_wf): "Check whether the solid is a prism ($n+2$ faces, $2n$ vertices, $3n$ edges) or a pyramid ($n+1$ faces, $n+1$ vertices, $2n$ edges).",
        }
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex=f"First solve ${g_formula}$ using ${g_sym} = {g_val}$ to find the number of base sides $n$.",
                expected_sub_answer_exprs=[str(ans)],
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex=f"Now substitute $n = {n}$ into ${t_formula}$ to calculate ${t_sym}$.",
                expected_sub_answer_exprs=[str(ans)],
            ),
        ]
        return {
            "prompt": prompt,
            "target_list": [str(ans)],
            "steps": steps,
            "diagram": None,
            "mc_options": mc_options,
            "correct_opt": correct_opt,
            "misconceptions": misconceptions,
            "socratic": socratic,
        }

    # solid_reverse_identify_mcq
    correct = params["target_label"]
    mc_options, correct_opt = build_mc_options(correct, params["distractors"], rng, wrap_math=False)
    steps = [params["step1"], params["step2"]]
    misconceptions = {
        opt.option_id: (
            "Match the base polygon sides $n$, the counts ($F$, $V$, $E$), and whether the faces are flat polygons or curved surfaces."
        )
        for opt in mc_options
        if opt.option_id != correct_opt
    }
    socratic = [
        SocraticStepServerOnly(
            step_index=0,
            hint_sa_latex="Check whether the solid is a polyhedron (flat faces only) or has curved surfaces, and compare $F$, $V$, and $E$.",
            expected_sub_answer_exprs=[correct_opt],
        ),
        SocraticStepServerOnly(
            step_index=1,
            hint_sa_latex="Identify whether there are $2$ parallel bases (prism) or $1$ base meeting at an apex (pyramid).",
            expected_sub_answer_exprs=[correct_opt],
        ),
    ]
    return {
        "prompt": params["item_prompt"],
        "target_list": [correct],
        "steps": steps,
        "diagram": None,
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
    modelled: list[WorkedExampleStep] = []
    if len(raw_steps) >= 2:
        for idx, s in enumerate(raw_steps[:-1]):
            modelled.append(
                WorkedExampleStep(
                    step_latex=s,
                    explanation_short="Analyse the geometric properties shown" if idx == 0 else "Narrow down the matching property",
                )
            )
    else:
        modelled.append(
            WorkedExampleStep(
                step_latex="Inspect the bases, flat faces, and any curved surfaces carefully.",
                explanation_short="Identify the defining geometric properties",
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
        "solid_identify_from_diagram_mcq",
        "solid_flat_vs_curved_mcq",
        "solid_polyhedron_and_cross_section_mcq",
        "solid_reverse_identify_mcq",
    ):
        lbl_map = {
            "solid_identify_from_diagram_mcq": "3D object" if we_params["sub_variant"] == "name_solid" else "Base property",
            "solid_flat_vs_curved_mcq": "Surface description",
            "solid_polyhedron_and_cross_section_mcq": "Geometric statement" if we_params["sub_variant"] == "polyhedron_vs_non" else "Cross-section",
            "solid_reverse_identify_mcq": "Matching solid",
        }
        return _build_mcq_worked_example(kp_level, we_rendered, faded_label=lbl_map[task_id])

    if task_id == "solid_count_fve_visual":
        metric = we_params["metric_sym"]
        ans = str(we_params["ans_val"])
        skey = we_params["solid_key"]
        if skey in ("cube", "rectangular_prism"):
            fam, base_n = "prism", 4
        elif skey == "triangular_prism":
            fam, base_n = "prism", 3
        elif skey == "square_pyramid":
            fam, base_n = "pyramid", 4
        else:
            fam, base_n = "pyramid", 3
        formula = _formula_latex_for_ngonal(fam, metric)
        sub_expr = {
            ("prism", "F"): f"{base_n} + 2",
            ("prism", "V"): f"2 \\times {base_n}",
            ("prism", "E"): f"3 \\times {base_n}",
            ("pyramid", "F"): f"{base_n} + 1",
            ("pyramid", "V"): f"{base_n} + 1",
            ("pyramid", "E"): f"2 \\times {base_n}",
        }[(fam, metric)]
        return build_geometry_worked_example(
            rule_summary_sa_latex=rule_summary,
            example_prompt_sa_latex=we_rendered["prompt"],
            solution_steps=[
                f"${formula}$",
                f"${metric} = {sub_expr}$",
            ],
            step_labels=[
                f"Write the $n$-gonal {fam} rule for {we_params['metric_word']} (base has $n = {base_n}$ sides)",
                "Substitute $n$ to include both visible and hidden dashed parts",
            ],
            step_highlight_ids=[None, None],
            faded_step_prompt_latex=f"${metric} = \\square$",
            faded_step_canonical_answer=ans,
            notebook_title=spec_title,
            diagram_spec=we_rendered["diagram"],
        )

    if task_id == "solid_count_fve_polygonal_base":
        metric = we_params["metric_sym"]
        ans = str(we_params["ans_val"])
        return build_geometry_worked_example(
            rule_summary_sa_latex=rule_summary,
            example_prompt_sa_latex=we_rendered["prompt"],
            solution_steps=we_rendered["steps"][:-1],
            step_labels=[
                f"Write the $n$-gonal {we_params['family']} formula for {we_params['metric_word']}",
                f"Substitute base side count $n = {we_params['base_n']}$",
            ],
            step_highlight_ids=[None, None],
            faded_step_prompt_latex=f"${metric} = \\square$",
            faded_step_canonical_answer=ans,
            notebook_title=spec_title,
            diagram_spec=None,
        )

    if task_id == "solid_euler_missing_count":
        target_sym = we_params["target_sym"]
        ans = str(we_params["ans_val"])
        return build_geometry_worked_example(
            rule_summary_sa_latex=rule_summary,
            example_prompt_sa_latex=we_rendered["prompt"],
            solution_steps=we_rendered["steps"][:-1],
            step_labels=[
                "Write Euler's formula for convex polyhedra",
                "Substitute the two given counts into the formula",
                f"Rearrange carefully to isolate ${target_sym}$",
            ],
            step_highlight_ids=[None, None, None],
            faded_step_prompt_latex=f"${target_sym} = \\square$",
            faded_step_canonical_answer=ans,
            notebook_title=spec_title,
            diagram_spec=we_rendered["diagram"],
        )

    # solid_ngonal_from_property
    t_sym = we_params["target_sym"]
    ans = str(we_params["ans_val"])
    return build_geometry_worked_example(
        rule_summary_sa_latex=rule_summary,
        example_prompt_sa_latex=we_rendered["prompt"],
        solution_steps=we_rendered["steps"][:-1],
        step_labels=[
            f"Set up the equation for the given {we_params['given_word']}",
            "Solve for the base polygon side count $n$",
            f"Write the {we_params['family']} formula for {we_params['target_word']}",
            f"Substitute $n = {we_params['base_n']}$ into the formula",
        ],
        step_highlight_ids=[None, None, None, None],
        faded_step_prompt_latex=f"${t_sym} = \\square$",
        faded_step_canonical_answer=ans,
        notebook_title=spec_title,
        diagram_spec=None,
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
        cand_ans = str(cand.get("ans_val") if "ans_val" in cand else cand.get("target_label", ""))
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
class GeometricProperties3DObjectsGenerator(QuestionGenerator):
    """Atomic micro-generator for gr9_ssg_006: Geometric Properties of 3D Objects."""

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
            if k in ("dims", "distractors", "item_prompt", "step1", "step2"):
                continue
            seed_params_safe[k] = v

        is_mcq = task["ui_input_type"] == "single_select_mcq"
        if is_mcq:
            misconceptions = rendered["misconceptions"]
        else:
            misconceptions = sanitize_geometry_misconceptions(
                rendered["misconceptions"],
                canonical_expr_strings=rendered["target_list"],
                socratic_steps=rendered["socratic"],
                fallback_base=max(6, int(params["ans_val"])),
                fallback_msg="Recheck your base polygon side count, hidden edges, and Euler's formula F + V - E = 2.",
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
            expect_integer=not is_mcq,
            format_caps_thousands=True,
            diagram_spec=rendered["diagram"],
        )
