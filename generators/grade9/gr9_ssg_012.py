"""Standalone micro-generator for gr9_ssg_012: Rotations About the Origin and Identifying Transformation Rules.

Wave 9 Transformation Geometry node using the Phase 0 deterministic Cartesian Plane Renderer
(``kind: "cartesian"`` v1.0 with polygons, vectors, dashed mirror lines, "cross" origin markers,
and prime vertex labels) and the Phase 0 symbolic transformation mapping-rule grader across
a 4-KP Grade 9 CAPS mastery progression:
  - KP 1 (Foundational): 90-degree clockwise (x ; y) -> (y ; -x) and 90-degree anti-clockwise
    (x ; y) -> (-y ; x) rotations about the origin O(0 ; 0) with Quadrant I-IV tracking.
  - KP 2 (Standard): 180-degree (-x ; -y), 270-degree clockwise / anti-clockwise equivalences,
    and 360-degree full-turn (x ; y) rotations about the origin.
  - KP 3 (Extended): Identifying a single rigid transformation (translation, reflection in
    x-axis / y-axis / y = x / y = -x, or rotation about the origin) from pre-image and image
    coordinates or a Cartesian diagram (strictly enforcing |x| != |y|, x != 0, y != 0).
  - KP 4 (Synthesis): Writing exact symbolic coordinate mapping rules (x ; y) -> (expr_x ; expr_y)
    or working backwards from an image P' to recover the original pre-image coordinates P(x ; y).
"""

from __future__ import annotations

import copy
import random
from collections.abc import Sequence
from functools import lru_cache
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

from generators.grade9._cartesian import (
    build_cartesian_spec,
    format_sa_coord,
    make_cartesian_line,
    make_cartesian_point,
    make_cartesian_polygon,
    make_cartesian_vector,
)
from generators.grade9._cartesian_layout import validate_cartesian_spec
from generators.grade9._common import (
    build_mc_options,
    build_spec_bundle,
    make_rng,
)

NODE_ID = "gr9_ssg_012"

# ---------------------------------------------------------------------------
# Import-Time Anti-Spoiler Disjointness Sets (blueprints/gr9_ssg_012/lesson.md)
# ---------------------------------------------------------------------------
_LESSON_FORBIDDEN_POINTS: frozenset[tuple[int, int]] = frozenset(
    {
        (1, 4),
        (4, 2),
        (2, 1),
        (3, 1),
        (-4, 1),
        (-1, 3),
        (-2, 1),
        (-3, 2),
        (1, 3),
        (4, 3),
        (1, 5),
        (2, 5),
        (5, -2),
        (3, 2),
        (-2, 4),
    }
)
_LESSON_FORBIDDEN_TRANSLATIONS: frozenset[tuple[int, int]] = frozenset(
    {
        (-4, 5),
    }
)

_RULE_SUMMARY_BY_KP: dict[int, str] = {
    1: (
        "**$90^\\circ$ Rotations About the Origin $O(0\\ ;\\ 0)$:**\n"
        "1. **$90^\\circ$ clockwise**: $(x\\ ;\\ y) \\to (y\\ ;\\ -x)$ (Quadrant I moves to Quadrant IV).\n"
        "2. **$90^\\circ$ anti-clockwise**: $(x\\ ;\\ y) \\to (-y\\ ;\\ x)$ (Quadrant I moves to Quadrant II).\n"
        "3. Always check the target quadrant after swapping $x$ and $y$ to confirm the signs."
    ),
    2: (
        "**$180^\\circ$, $270^\\circ$, and $360^\\circ$ Rotations About the Origin:**\n"
        "1. **$180^\\circ$ rotation** (either direction): $(x\\ ;\\ y) \\to (-x\\ ;\\ -y)$ (negate both coordinates).\n"
        "2. **$270^\\circ$ anti-clockwise** equals **$90^\\circ$ clockwise**: $(x\\ ;\\ y) \\to (y\\ ;\\ -x)$.\n"
        "3. **$270^\\circ$ clockwise** equals **$90^\\circ$ anti-clockwise**: $(x\\ ;\\ y) \\to (-y\\ ;\\ x)$; **$360^\\circ$** returns to $(x\\ ;\\ y)$."
    ),
    3: (
        "**Identifying a Single Rigid Transformation:**\n"
        "1. Check whether every vertex shifts by the same $(+a\\ ;\\ +b)$ (translation) before testing reflections or rotations.\n"
        "2. Same coordinate order with one sign flipped is an axis reflection; both signs flipped is a $180^\\circ$ rotation.\n"
        "3. Swapped coordinates indicate $y = x$, $y = -x$, $90^\\circ$ clockwise $(y\\ ;\\ -x)$, or $90^\\circ$ anti-clockwise $(-y\\ ;\\ x)$."
    ),
    4: (
        "**Symbolic Mapping Rules and Working Backwards to Pre-Image:**\n"
        "1. Express how a general point $(x\\ ;\\ y)$ maps to $(x'\\ ;\\ y')$ in South African semicolon form.\n"
        "2. To recover the original pre-image $P(x\\ ;\\ y)$ from image $P'(x'\\ ;\\ y')$, apply the inverse transformation.\n"
        "3. Always verify your pre-image by applying the forward rule and confirming it produces $P'$."
    ),
}

_TIER_SLOTS: dict[int, list[tuple[str, str]]] = {
    1: [
        ("rot_90_point_coord", "rot_90_cw_point"),
        ("rot_90_triangle_vertex", "rot_90_cw_triangle"),
        ("rot_90_point_coord", "rot_90_acw_point"),
        ("rot_90_triangle_vertex", "rot_90_acw_triangle"),
    ],
    2: [
        ("rot_180_270_360_coord", "rot_180_point"),
        ("rot_equivalence_mcq", "equiv_rotation"),
        ("rot_180_270_360_coord", "rot_270_cw_or_acw"),
        ("rot_180_270_360_coord", "rot_360_or_180_tri"),
    ],
    3: [
        ("trans_identify_from_diagram_mcq", "identify_diagram"),
        ("trans_identify_from_coords_mcq", "identify_coords"),
    ],
    4: [
        ("trans_write_mapping_rule", "write_symbolic_rule"),
        ("trans_reverse_preimage_coord", "reverse_rotation"),
        ("trans_write_mapping_rule", "write_symbolic_rule_varied"),
        ("trans_reverse_preimage_coord", "reverse_refl_or_trans"),
    ],
}

_POINT_LABELS: tuple[str, ...] = ("A", "B", "C", "P", "Q", "R", "K", "L", "M", "S", "T")


# ---------------------------------------------------------------------------
# Helpers: Formatting, Quadrants, Rigid Transformation Functions
# ---------------------------------------------------------------------------


def _coord_latex(x: int, y: int) -> str:
    return f"({x}\\ ;\\ {y})"


def _quadrant_name(x: int, y: int) -> str:
    if x > 0 and y > 0:
        return "Quadrant I"
    if x < 0 and y > 0:
        return "Quadrant II"
    if x < 0 and y < 0:
        return "Quadrant III"
    return "Quadrant IV"


def _shift_expr_x(a: int) -> str:
    if a == 0:
        return "x"
    return f"x + {a}" if a > 0 else f"x - {abs(a)}"


def _shift_expr_y(b: int) -> str:
    if b == 0:
        return "y"
    return f"y + {b}" if b > 0 else f"y - {abs(b)}"


def _shift_words(a: int, b: int) -> str:
    h_dir = "right" if a > 0 else "left"
    v_dir = "up" if b > 0 else "down"
    h_unit = "unit" if abs(a) == 1 else "units"
    v_unit = "unit" if abs(b) == 1 else "units"
    return f"{abs(a)} {h_unit} {h_dir} and {abs(b)} {v_unit} {v_dir}"


def _shift_words_latex(a: int, b: int) -> str:
    h_dir = "right" if a > 0 else "left"
    v_dir = "up" if b > 0 else "down"
    h_unit = "unit" if abs(a) == 1 else "units"
    v_unit = "unit" if abs(b) == 1 else "units"
    return f"${abs(a)}$ {h_unit} {h_dir} and ${abs(b)}$ {v_unit} {v_dir}"


def _apply_rigid(kind: str, x: int, y: int, a: int = 0, b: int = 0) -> tuple[int, int]:
    if kind == "rot_90_cw":
        return (y, -x)
    if kind == "rot_90_acw":
        return (-y, x)
    if kind == "rot_180":
        return (-x, -y)
    if kind == "rot_270_cw":
        return (-y, x)
    if kind == "rot_270_acw":
        return (y, -x)
    if kind == "rot_360":
        return (x, y)
    if kind == "refl_x":
        return (x, -y)
    if kind == "refl_y":
        return (-x, y)
    if kind == "refl_yx":
        return (y, x)
    if kind == "refl_neg_yx":
        return (-y, -x)
    if kind == "trans":
        return (x + a, y + b)
    raise ValueError(f"Unknown transformation kind: {kind}")


def _axes_cfg(step: int = 2) -> dict[str, Any]:
    return {
        "xLabel": "x",
        "yLabel": "y",
        "originLabel": "0",
        "arrows": True,
        "showGrid": True,
        "showMinorGrid": False,
        "showTickLabels": True,
        "tickLabelHalo": True,
        "xTickStep": step,
        "yTickStep": step,
    }


@lru_cache(maxsize=64)
def _shuffled_indices(length: int, salt: int) -> tuple[int, ...]:
    indices = list(range(length))
    random.Random(f"{NODE_ID}:pool:{salt}").shuffle(indices)
    return tuple(indices)


def _pick_from_pool(pool: Sequence[Any], seed: int | None, rng: random.Random, salt: int) -> Any:
    if seed is None:
        return rng.choice(pool)
    order = _shuffled_indices(len(pool), salt)
    return pool[order[(seed - 1) % len(pool)]]


def _find_task_by_id(spec: dict[str, Any], task_id: str) -> dict[str, Any]:
    for tier in spec["difficulty_ladder"].values():
        for task in tier["tasks"]:
            if task["task_id"] == task_id:
                return task
    raise KeyError(f"Task '{task_id}' not found in {NODE_ID} spec.json")


def _select_slot(kp_level: int, seed: int | None, rng: random.Random) -> tuple[str, str, int]:
    slots = _TIER_SLOTS[kp_level]
    if seed is None:
        task_id, sv = rng.choice(slots)
        return task_id, sv, rng.randint(1, 9999)
    idx = (seed - 1) % len(slots)
    occ = (seed - 1) // len(slots) + 1
    task_id, sv = slots[idx]
    return task_id, sv, occ


# ---------------------------------------------------------------------------
# Precomputed Disjoint Parameter Pools (|x| != |y|, x != 0, y != 0)
# ---------------------------------------------------------------------------

# Clean non-ambiguous integer points in [-6, 6] disjoint from lesson.md
_UNAMBIGUOUS_POINTS_6: tuple[tuple[int, int], ...] = tuple(
    (x, y)
    for x in range(-6, 7)
    for y in range(-6, 7)
    if x != 0
    and y != 0
    and abs(x) != abs(y)
    and (x, y) not in _LESSON_FORBIDDEN_POINTS
)

# Clean non-ambiguous integer points in [-5, 5] disjoint from lesson.md (for triangle/grid clarity)
_UNAMBIGUOUS_POINTS_5: tuple[tuple[int, int], ...] = tuple(
    pt for pt in _UNAMBIGUOUS_POINTS_6 if abs(pt[0]) <= 5 and abs(pt[1]) <= 5
)

# Curated non-degenerate pre-image triangles where EVERY vertex has |x| != |y|, x != 0, y != 0,
# and is disjoint from lesson.md, staying strictly inside [-5, 5] under any origin rotation/reflection!
_UNAMBIGUOUS_TRIANGLES: tuple[
    tuple[tuple[int, int], tuple[int, int], tuple[int, int]], ...
] = (
    ((1, 2), (4, 1), (2, 4)),
    ((2, 3), (5, 1), (3, 5)),
    ((-5, 2), (-3, 1), (-4, 5)),
    ((-4, 2), (-1, 5), (-5, 3)),
    ((-5, -1), (-2, -4), (-4, -2)),
    ((-1, -4), (-4, -2), (-2, -5)),
    ((2, -1), (5, -3), (3, -5)),
    ((1, -3), (5, -1), (4, -5)),
    ((2, 3), (5, 2), (4, 5)),
    ((-3, 1), (-5, 2), (-1, 4)),
    ((-2, -3), (-5, -1), (-3, -5)),
    ((1, -2), (4, -1), (2, -5)),
)

# KP 1b: (triangle, vertex_idx)
_KP1_TRI_POOL: tuple[
    tuple[tuple[tuple[int, int], tuple[int, int], tuple[int, int]], int], ...
] = tuple((tri, v_idx) for tri in _UNAMBIGUOUS_TRIANGLES for v_idx in (0, 1, 2))

# KP 2b: Equivalence MCQ pool (4 balanced equivalence types x multiple concrete points)
_KP2_EQUIV_TYPES: tuple[dict[str, Any], ...] = (
    {
        "key": "270_acw_is_90_cw",
        "ask": "$270^\\circ$ anti-clockwise",
        "correct": "$90^\\circ$ clockwise with rule $(x\\ ;\\ y) \\to (y\\ ;\\ -x)$",
        "distractors": [
            "$90^\\circ$ anti-clockwise with rule $(x\\ ;\\ y) \\to (-y\\ ;\\ x)$",
            "$180^\\circ$ rotation with rule $(x\\ ;\\ y) \\to (-x\\ ;\\ -y)$",
            "$360^\\circ$ full turn with rule $(x\\ ;\\ y) \\to (x\\ ;\\ y)$",
        ],
        "kind": "rot_90_cw",
        "step1": "Turning $270^\\circ$ anti-clockwise is three quarter-turns, leaving one quarter-turn clockwise.",
        "step2": "Thus $270^\\circ$ anti-clockwise equals $90^\\circ$ clockwise: $(x\\ ;\\ y) \\to (y\\ ;\\ -x)$.",
    },
    {
        "key": "270_cw_is_90_acw",
        "ask": "$270^\\circ$ clockwise",
        "correct": "$90^\\circ$ anti-clockwise with rule $(x\\ ;\\ y) \\to (-y\\ ;\\ x)$",
        "distractors": [
            "$90^\\circ$ clockwise with rule $(x\\ ;\\ y) \\to (y\\ ;\\ -x)$",
            "$180^\\circ$ rotation with rule $(x\\ ;\\ y) \\to (-x\\ ;\\ -y)$",
            "Reflection in $y = x$ with rule $(x\\ ;\\ y) \\to (y\\ ;\\ x)$",
        ],
        "kind": "rot_90_acw",
        "step1": "Turning $270^\\circ$ clockwise is three quarter-turns, leaving one quarter-turn anti-clockwise.",
        "step2": "Thus $270^\\circ$ clockwise equals $90^\\circ$ anti-clockwise: $(x\\ ;\\ y) \\to (-y\\ ;\\ x)$.",
    },
    {
        "key": "180_both_ways",
        "ask": "$180^\\circ$ clockwise",
        "correct": "$180^\\circ$ anti-clockwise with rule $(x\\ ;\\ y) \\to (-x\\ ;\\ -y)$",
        "distractors": [
            "$90^\\circ$ clockwise with rule $(x\\ ;\\ y) \\to (y\\ ;\\ -x)$",
            "$90^\\circ$ anti-clockwise with rule $(x\\ ;\\ y) \\to (-y\\ ;\\ x)$",
            "Reflection in the $x$-axis with rule $(x\\ ;\\ y) \\to (x\\ ;\\ -y)$",
        ],
        "kind": "rot_180",
        "step1": "A $180^\\circ$ half-turn lands in the exact opposite quadrant in either direction.",
        "step2": "Both $180^\\circ$ clockwise and anti-clockwise follow $(x\\ ;\\ y) \\to (-x\\ ;\\ -y)$.",
    },
    {
        "key": "360_full_turn",
        "ask": "$360^\\circ$ anti-clockwise",
        "correct": "A full turn returning every point to itself: $(x\\ ;\\ y) \\to (x\\ ;\\ y)$",
        "distractors": [
            "A half-turn negating both coordinates: $(x\\ ;\\ y) \\to (-x\\ ;\\ -y)$",
            "A quarter-turn clockwise: $(x\\ ;\\ y) \\to (y\\ ;\\ -x)$",
            "A quarter-turn anti-clockwise: $(x\\ ;\\ y) \\to (-y\\ ;\\ x)$",
        ],
        "kind": "rot_360",
        "step1": "A $360^\\circ$ rotation completes one full revolution around the origin.",
        "step2": "Every point lands back on its original position: $(x\\ ;\\ y) \\to (x\\ ;\\ y)$.",
    },
)

# KP 3: Identifying a single rigid transformation from 8 unambiguous classes
_KP3_TRANS_CLASSES: tuple[tuple[str, str], ...] = (
    ("rot_90_cw", r"Rotation of $90^\circ$ clockwise about the origin"),
    ("rot_90_acw", r"Rotation of $90^\circ$ anti-clockwise about the origin"),
    ("rot_180", r"Rotation of $180^\circ$ about the origin"),
    ("refl_x", r"Reflection in the $x$-axis"),
    ("refl_y", r"Reflection in the $y$-axis"),
    ("refl_yx", r"Reflection in the line $y = x$"),
    ("refl_neg_yx", r"Reflection in the line $y = -x$"),
    ("trans", "Translation"),
)

# Build KP3 diagram pool: (tri, kind, a, b) keeping all image vertices inside [-6, 6]
_KP3_DIAGRAM_POOL: list[tuple[tuple[tuple[int, int], tuple[int, int], tuple[int, int]], str, int, int]] = []
for _tri in _UNAMBIGUOUS_TRIANGLES:
    for _kind, _ in _KP3_TRANS_CLASSES:
        if _kind == "trans":
            # Pick a valid shift (a, b) keeping image triangle inside [-6, 6] and disjoint from lesson
            for _a, _b in ((3, -2), (-3, 2), (2, 3), (-2, -3), (4, -1), (-4, 1)):
                if (_a, _b) in _LESSON_FORBIDDEN_TRANSLATIONS:
                    continue
                if all(-6 <= vx + _a <= 6 and -6 <= vy + _b <= 6 for vx, vy in _tri):
                    _KP3_DIAGRAM_POOL.append((_tri, "trans", _a, _b))
                    break
        else:
            _KP3_DIAGRAM_POOL.append((_tri, _kind, 0, 0))

# Build KP3 two-point coordinate pool: (p1, p2, kind, a, b) with |x| != |y|, x != 0, y != 0, p1 != p2
_KP3_COORDS_POOL: list[tuple[tuple[int, int], tuple[int, int], str, int, int]] = []
for _idx, _p1 in enumerate(_UNAMBIGUOUS_POINTS_5[:36]):
    _p2 = _UNAMBIGUOUS_POINTS_5[(_idx * 5 + 7) % len(_UNAMBIGUOUS_POINTS_5)]
    if _p2 == _p1 or (_p2[0] == -_p1[0] and _p2[1] == -_p1[1]):
        _p2 = _UNAMBIGUOUS_POINTS_5[(_idx * 5 + 11) % len(_UNAMBIGUOUS_POINTS_5)]
    for _kind, _ in _KP3_TRANS_CLASSES:
        if _kind == "trans":
            _a = 3 if _p1[0] <= 0 else -3
            _b = -2 if _p1[1] > 0 else 2
            if (_a, _b) not in _LESSON_FORBIDDEN_TRANSLATIONS:
                _KP3_COORDS_POOL.append((_p1, _p2, "trans", _a, _b))
        else:
            _KP3_COORDS_POOL.append((_p1, _p2, _kind, 0, 0))

# KP 4a: Rich symbolic mapping rule pool (80+ unique rules so max share << 12%)
# Each entry: (rule_desc, expr_x, expr_y, step1_hint, trap1, trap2)
_KP4_SYMBOLIC_RULES_POOL: list[tuple[str, str, str, str, str, str]] = [
    (
        "a $90^\\circ$ clockwise rotation about the origin",
        "y",
        "-x",
        "Swap $x$ and $y$, then negate the new second coordinate.",
        "-y;x",
        "y;x",
    ),
    (
        "a $90^\\circ$ anti-clockwise rotation about the origin",
        "-y",
        "x",
        "Swap $x$ and $y$, then negate the new first coordinate.",
        "y;-x",
        "-y;-x",
    ),
    (
        "a $180^\\circ$ rotation about the origin",
        "-x",
        "-y",
        "Keep the order of $x$ and $y$, and negate both coordinates.",
        "x;-y",
        "-y;-x",
    ),
    (
        "a $270^\\circ$ anti-clockwise rotation about the origin",
        "y",
        "-x",
        "Recognise that $270^\\circ$ anti-clockwise equals $90^\\circ$ clockwise.",
        "-y;x",
        "-x;-y",
    ),
    (
        "a $270^\\circ$ clockwise rotation about the origin",
        "-y",
        "x",
        "Recognise that $270^\\circ$ clockwise equals $90^\\circ$ anti-clockwise.",
        "y;-x",
        "-x;-y",
    ),
    (
        "a reflection in the diagonal line $y = x$",
        "y",
        "x",
        "Swap the $x$- and $y$-coordinates without changing their signs.",
        "-y;-x",
        "y;-x",
    ),
    (
        "a reflection in the diagonal line $y = -x$",
        "-y",
        "-x",
        "Swap the $x$- and $y$-coordinates and negate both.",
        "y;x",
        "-x;-y",
    ),
    (
        "a reflection in the $x$-axis",
        "x",
        "-y",
        "Keep $x$ unchanged and negate $y$.",
        "-x;y",
        "-x;-y",
    ),
    (
        "a reflection in the $y$-axis",
        "-x",
        "y",
        "Negate $x$ and keep $y$ unchanged.",
        "x;-y",
        "-x;-y",
    ),
]

# Add 40+ distinct translation rules (disjoint from lesson (-4, 5))
for _a in (-6, -5, -3, -2, -1, 1, 2, 3, 5, 6):
    for _b in (-5, -4, -2, -1, 1, 2, 3, 4):
        if (_a, _b) in _LESSON_FORBIDDEN_TRANSLATIONS or abs(_a) == abs(_b):
            continue
        _ex = _shift_expr_x(_a)
        _ey = _shift_expr_y(_b)
        _KP4_SYMBOLIC_RULES_POOL.append(
            (
                f"a translation of {_shift_words(_a, _b)}",
                _ex,
                _ey,
                f"Add {_a} to $x$ and add {_b} to $y$." if _a > 0 and _b > 0 else f"Apply horizontal shift {_a} to $x$ and vertical shift {_b} to $y$.",
                f"{_shift_expr_x(-_a)};{_shift_expr_y(-_b)}",
                f"{_ey};{_ex}",
            )
        )

# Add vertical/horizontal mirror line rules x = k and y = k (k in {-4..-1, 1..4})
for _k in (-4, -3, -2, -1, 1, 2, 3, 4):
    _two_k = 2 * _k
    _KP4_SYMBOLIC_RULES_POOL.append(
        (
            f"a reflection in the vertical line $x = {_k}$",
            f"{_two_k} - x",
            "y",
            f"Keep $y$ fixed and reflect $x$ across $x = {_k}$ using $2({_k}) - x$.",
            "-x;y",
            f"x;{_two_k} - y",
        )
    )
    _KP4_SYMBOLIC_RULES_POOL.append(
        (
            f"a reflection in the horizontal line $y = {_k}$",
            "x",
            f"{_two_k} - y",
            f"Keep $x$ fixed and reflect $y$ across $y = {_k}$ using $2({_k}) - y$.",
            "x;-y",
            f"{_two_k} - x;y",
        )
    )

# Add glide reflection rules (rotate 90° or reflect + translate)
for _d in (-5, -3, -2, 2, 3, 4, 5):
    _KP4_SYMBOLIC_RULES_POOL.append(
        (
            f"a translation of {abs(_d)} units {'right' if _d > 0 else 'left'} followed by a reflection in the $x$-axis",
            _shift_expr_x(_d),
            "-y",
            "Shift $x$ first, then negate $y$ for the $x$-axis reflection.",
            f"{_shift_expr_x(-_d)};-y",
            f"-x;{_shift_expr_y(_d)}",
        )
    )
    _KP4_SYMBOLIC_RULES_POOL.append(
        (
            f"a reflection in the $y$-axis followed by a translation of {abs(_d)} units {'up' if _d > 0 else 'down'}",
            "-x",
            _shift_expr_y(_d),
            "Negate $x$ first, then shift $y$ vertically.",
            f"x;{_shift_expr_y(_d)}",
            f"-x;{_shift_expr_y(-_d)}",
        )
    )

# KP 4b: Working backwards from image P'(ix, iy) to original pre-image P(px, py)
_KP4_REVERSE_ROT_POOL: tuple[tuple[int, int, str], ...] = tuple(
    (px, py, kind)
    for px, py in _UNAMBIGUOUS_POINTS_5
    for kind in ("rot_90_cw", "rot_90_acw", "rot_180", "rot_270_cw", "rot_270_acw")
    if _apply_rigid(kind, px, py) not in _LESSON_FORBIDDEN_POINTS
)

_KP4_REVERSE_OTHER_POOL: list[tuple[int, int, str, int, int]] = []
for _px, _py in _UNAMBIGUOUS_POINTS_5:
    for _kind in ("refl_x", "refl_y", "refl_yx", "refl_neg_yx"):
        if _apply_rigid(_kind, _px, _py) not in _LESSON_FORBIDDEN_POINTS:
            _KP4_REVERSE_OTHER_POOL.append((_px, _py, _kind, 0, 0))
    for _a, _b in ((3, -2), (-3, 2), (2, 4), (-2, -4), (4, -3)):
        if (_a, _b) in _LESSON_FORBIDDEN_TRANSLATIONS:
            continue
        _ix, _iy = _px + _a, _py + _b
        if -6 <= _ix <= 6 and -6 <= _iy <= 6 and (_ix, _iy) not in _LESSON_FORBIDDEN_POINTS:
            _KP4_REVERSE_OTHER_POOL.append((_px, _py, "trans", _a, _b))

# Import-Time Anti-Spoiler & Unambiguity Assertions
assert all(
    x != 0 and y != 0 and abs(x) != abs(y) and (x, y) not in _LESSON_FORBIDDEN_POINTS
    for x, y in _UNAMBIGUOUS_POINTS_6
)
assert all(
    all(x != 0 and y != 0 and abs(x) != abs(y) and (x, y) not in _LESSON_FORBIDDEN_POINTS for x, y in tri)
    for tri in _UNAMBIGUOUS_TRIANGLES
)
assert all(
    all(x != 0 and y != 0 and abs(x) != abs(y) and (x, y) not in _LESSON_FORBIDDEN_POINTS for x, y in tri)
    and (a, b) not in _LESSON_FORBIDDEN_TRANSLATIONS
    for tri, _, a, b in _KP3_DIAGRAM_POOL
)
assert all(
    p1[0] != 0
    and p1[1] != 0
    and abs(p1[0]) != abs(p1[1])
    and p2[0] != 0
    and p2[1] != 0
    and abs(p2[0]) != abs(p2[1])
    and p1 not in _LESSON_FORBIDDEN_POINTS
    and p2 not in _LESSON_FORBIDDEN_POINTS
    and (a, b) not in _LESSON_FORBIDDEN_TRANSLATIONS
    for p1, p2, _, a, b in _KP3_COORDS_POOL
)
assert all((px, py) not in _LESSON_FORBIDDEN_POINTS for px, py, _ in _KP4_REVERSE_ROT_POOL)
assert all(
    (px, py) not in _LESSON_FORBIDDEN_POINTS and (a, b) not in _LESSON_FORBIDDEN_TRANSLATIONS
    for px, py, _, a, b in _KP4_REVERSE_OTHER_POOL
)


# ---------------------------------------------------------------------------
# Validated Cartesian Diagram Builders (Cached & Zero-Collision)
# ---------------------------------------------------------------------------


@lru_cache(maxsize=512)
def _build_diagram_cached(
    bound: int,
    tick_step: int,
    lines_tuple: tuple[tuple[str, int, int, str, str], ...],
    polys_tuple: tuple[tuple[str, tuple[tuple[int, int], ...], str, str], ...],
    vecs_tuple: tuple[tuple[str, int, int, int, int, str, str, bool], ...],
    pts_tuple: tuple[tuple[str, int, int, str, bool, str, str], ...],
    alt_text: str,
) -> dict[str, Any]:
    domain = {
        "xMin": -bound,
        "xMax": bound,
        "yMin": -bound,
        "yMax": bound,
        "xStep": 1,
        "yStep": 1,
    }
    axes = _axes_cfg(tick_step)
    lines = [
        make_cartesian_line(
            lid,
            domain=domain,
            slope=slope,
            y_intercept=y_int,
            label=lbl or None,
            style="dashed",
            color_role=role,  # type: ignore[arg-type]
            arrows=True,
        )
        for lid, slope, y_int, lbl, role in lines_tuple
    ]
    polygons = [
        make_cartesian_polygon(
            pid,
            list(verts),
            style=style,  # type: ignore[arg-type]
            color_role=role,  # type: ignore[arg-type]
            fill_opacity=0.14 if style == "solid" else 0.16,
            stroke_width=2.0,
        )
        for pid, verts, style, role in polys_tuple
    ]
    vectors = [
        make_cartesian_vector(
            vid,
            (x1, y1),
            (x2, y2),
            style=style,  # type: ignore[arg-type]
            color_role=role,  # type: ignore[arg-type]
            arrow_end=arrow_end,
            stroke_width=1.5,
        )
        for vid, x1, y1, x2, y2, style, role, arrow_end in vecs_tuple
    ]
    points = [
        make_cartesian_point(
            pid,
            px,
            py,
            label=lbl if lbl else None,
            show_coords=show_c,
            marker=marker,  # type: ignore[arg-type]
            color_role=role,  # type: ignore[arg-type]
        )
        for pid, px, py, lbl, show_c, marker, role in pts_tuple
    ]
    spec = build_cartesian_spec(
        domain=domain,
        axes=axes,
        lines=lines,
        polygons=polygons,
        vectors=vectors,
        points=points,
        alt_text=alt_text,
    )
    errs = validate_cartesian_spec(spec)
    if errs:
        raise ValueError(f"Invalid Cartesian diagram spec in {NODE_ID}: {errs}")
    return spec


def _build_diagram(
    *,
    bound: int = 6,
    tick_step: int = 2,
    lines: list[tuple[str, int, int, str, str]] | None = None,
    polygons: list[tuple[str, tuple[tuple[int, int], ...], str, str]] | None = None,
    vectors: list[tuple[str, int, int, int, int, str, str, bool]] | None = None,
    points: list[tuple[str, int, int, str, bool, str, str]] | None = None,
    alt_text: str,
) -> dict[str, Any]:
    return copy.deepcopy(
        _build_diagram_cached(
            bound,
            tick_step,
            tuple(lines or ()),
            tuple(polygons or ()),
            tuple(vectors or ()),
            tuple(points or ()),
            alt_text,
        )
    )


# ---------------------------------------------------------------------------
# Parameter Sampling for KP1 - KP4
# ---------------------------------------------------------------------------


def _sample_params(
    task_id: str,
    sub_variant: str,
    seed: int | None,
    rng: random.Random,
    *,
    occ: int | None = None,
) -> dict[str, Any]:
    pool_seed = occ if (seed is not None and occ is not None) else seed
    eff_s = pool_seed if pool_seed is not None else rng.randint(1, 9999)

    if task_id == "rot_90_point_coord":
        kind = "rot_90_cw" if sub_variant == "rot_90_cw_point" else "rot_90_acw"
        salt = 101 if kind == "rot_90_cw" else 107
        x, y = _pick_from_pool(_UNAMBIGUOUS_POINTS_6, pool_seed, rng, salt=salt)
        lbl = _POINT_LABELS[eff_s % len(_POINT_LABELS)]
        tx, ty = _apply_rigid(kind, x, y)
        opp_kind = "rot_90_acw" if kind == "rot_90_cw" else "rot_90_cw"
        trap_x, trap_y = _apply_rigid(opp_kind, x, y)
        return {
            "sub_variant": sub_variant,
            "kind": kind,
            "point_label": lbl,
            "x": x,
            "y": y,
            "target_x": tx,
            "target_y": ty,
            "trap_x": trap_x,
            "trap_y": trap_y,
        }

    if task_id == "rot_90_triangle_vertex":
        kind = "rot_90_cw" if sub_variant == "rot_90_cw_triangle" else "rot_90_acw"
        salt = 113 if kind == "rot_90_cw" else 127
        tri, v_idx = _pick_from_pool(_KP1_TRI_POOL, pool_seed, rng, salt=salt)
        lbls = ("A", "B", "C")
        vx, vy = tri[v_idx]
        tx, ty = _apply_rigid(kind, vx, vy)
        opp_kind = "rot_90_acw" if kind == "rot_90_cw" else "rot_90_cw"
        trap_x, trap_y = _apply_rigid(opp_kind, vx, vy)
        return {
            "sub_variant": sub_variant,
            "kind": kind,
            "tri": tri,
            "v_idx": v_idx,
            "point_label": lbls[v_idx],
            "x": vx,
            "y": vy,
            "target_x": tx,
            "target_y": ty,
            "trap_x": trap_x,
            "trap_y": trap_y,
        }

    if task_id == "rot_180_270_360_coord":
        if sub_variant == "rot_180_point":
            x, y = _pick_from_pool(_UNAMBIGUOUS_POINTS_6, pool_seed, rng, salt=201)
            lbl = _POINT_LABELS[eff_s % len(_POINT_LABELS)]
            tx, ty = _apply_rigid("rot_180", x, y)
            return {
                "sub_variant": sub_variant,
                "kind": "rot_180",
                "point_label": lbl,
                "x": x,
                "y": y,
                "target_x": tx,
                "target_y": ty,
                "trap_x": x,
                "trap_y": -y,
            }
        if sub_variant == "rot_270_cw_or_acw":
            kind = "rot_270_cw" if (eff_s % 2 == 0) else "rot_270_acw"
            x, y = _pick_from_pool(_UNAMBIGUOUS_POINTS_6, pool_seed, rng, salt=211)
            lbl = _POINT_LABELS[eff_s % len(_POINT_LABELS)]
            tx, ty = _apply_rigid(kind, x, y)
            opp_kind = "rot_270_acw" if kind == "rot_270_cw" else "rot_270_cw"
            trap_x, trap_y = _apply_rigid(opp_kind, x, y)
            return {
                "sub_variant": sub_variant,
                "kind": kind,
                "point_label": lbl,
                "x": x,
                "y": y,
                "target_x": tx,
                "target_y": ty,
                "trap_x": trap_x,
                "trap_y": trap_y,
            }

        # rot_360_or_180_tri
        use_360 = (eff_s % 3 == 0)
        kind = "rot_360" if use_360 else "rot_180"
        tri, v_idx = _pick_from_pool(_KP1_TRI_POOL, pool_seed, rng, salt=223)
        lbls = ("A", "B", "C")
        vx, vy = tri[v_idx]
        tx, ty = _apply_rigid(kind, vx, vy)
        trap_x, trap_y = (-vx, -vy) if use_360 else (vx, -vy)
        return {
            "sub_variant": sub_variant,
            "kind": kind,
            "tri": tri,
            "v_idx": v_idx,
            "point_label": lbls[v_idx],
            "x": vx,
            "y": vy,
            "target_x": tx,
            "target_y": ty,
            "trap_x": trap_x,
            "trap_y": trap_y,
        }

    if task_id == "rot_equivalence_mcq":
        eq_item = _pick_from_pool(_KP2_EQUIV_TYPES, pool_seed, rng, salt=233)
        px, py = _pick_from_pool(_UNAMBIGUOUS_POINTS_5, pool_seed, rng, salt=239)
        lbl = _POINT_LABELS[eff_s % len(_POINT_LABELS)]
        return {
            "sub_variant": eq_item["key"],
            "eq_item": eq_item,
            "point_label": lbl,
            "x": px,
            "y": py,
            "target_label": eq_item["correct"],
        }

    if task_id == "trans_identify_from_diagram_mcq":
        tri, kind, a, b = _pick_from_pool(_KP3_DIAGRAM_POOL, pool_seed, rng, salt=307)
        if kind == "trans":
            target_label = f"Translation of {_shift_words_latex(a, b)}"
        else:
            target_label = dict(_KP3_TRANS_CLASSES)[kind]
        return {
            "sub_variant": f"diag_{kind}",
            "tri": tri,
            "kind": kind,
            "a": a,
            "b": b,
            "target_label": target_label,
        }

    if task_id == "trans_identify_from_coords_mcq":
        p1, p2, kind, a, b = _pick_from_pool(_KP3_COORDS_POOL, pool_seed, rng, salt=317)
        if kind == "trans":
            target_label = f"Translation of {_shift_words_latex(a, b)}"
        else:
            target_label = dict(_KP3_TRANS_CLASSES)[kind]
        return {
            "sub_variant": f"coords_{kind}",
            "p1": p1,
            "p2": p2,
            "kind": kind,
            "a": a,
            "b": b,
            "target_label": target_label,
        }

    if task_id == "trans_write_mapping_rule":
        salt = 401 if sub_variant == "write_symbolic_rule" else 409
        rule_desc, expr_x, expr_y, step1_hint, trap1, trap2 = _pick_from_pool(
            _KP4_SYMBOLIC_RULES_POOL, pool_seed, rng, salt=salt
        )
        return {
            "sub_variant": sub_variant,
            "rule_desc": rule_desc,
            "expr_x": expr_x,
            "expr_y": expr_y,
            "step1_hint": step1_hint,
            "trap1": trap1,
            "trap2": trap2,
        }

    # trans_reverse_preimage_coord
    if sub_variant == "reverse_rotation":
        px, py, kind = _pick_from_pool(_KP4_REVERSE_ROT_POOL, pool_seed, rng, salt=419)
        a, b = 0, 0
    else:
        px, py, kind, a, b = _pick_from_pool(_KP4_REVERSE_OTHER_POOL, pool_seed, rng, salt=431)
    ix, iy = _apply_rigid(kind, px, py, a, b)
    # Forward-instead-of-inverse trap
    fwd_x, fwd_y = _apply_rigid(kind, ix, iy, a, b)
    if (fwd_x, fwd_y) == (px, py):
        fwd_x, fwd_y = (-px, -py) if kind != "rot_180" else (px, -py)
    trap_x, trap_y = (-px, py) if (-px, py) != (px, py) else (px, -py)
    lbl = _POINT_LABELS[eff_s % len(_POINT_LABELS)]
    return {
        "sub_variant": sub_variant,
        "kind": kind,
        "a": a,
        "b": b,
        "point_label": lbl,
        "img_x": ix,
        "img_y": iy,
        "target_x": px,
        "target_y": py,
        "trap_x": trap_x,
        "trap_y": trap_y,
        "trap_forward_x": fwd_x,
        "trap_forward_y": fwd_y,
    }


def _target_key(task_id: str, params: dict[str, Any]) -> tuple[str, ...]:
    if task_id in (
        "rot_equivalence_mcq",
        "trans_identify_from_diagram_mcq",
        "trans_identify_from_coords_mcq",
    ):
        return (str(params["target_label"]),)
    if task_id == "trans_write_mapping_rule":
        return (str(params["expr_x"]), str(params["expr_y"]))
    return (str(params["target_x"]), str(params["target_y"]))


# ---------------------------------------------------------------------------
# Problem & Worked-Example Rendering
# ---------------------------------------------------------------------------


def _rotation_meta(kind: str) -> tuple[str, str, str]:
    """Return ``(angle_dir_text, rule_latex, short_action)`` for origin rotations."""
    return {
        "rot_90_cw": (
            "$90^\\circ$ clockwise",
            "(x\\ ;\\ y) \\to (y\\ ;\\ -x)",
            "Swap $x$ and $y$, then negate the new $y$-coordinate.",
        ),
        "rot_90_acw": (
            "$90^\\circ$ anti-clockwise",
            "(x\\ ;\\ y) \\to (-y\\ ;\\ x)",
            "Swap $x$ and $y$, then negate the new $x$-coordinate.",
        ),
        "rot_180": (
            "$180^\\circ$",
            "(x\\ ;\\ y) \\to (-x\\ ;\\ -y)",
            "Negate both $x$ and $y$ without swapping their order.",
        ),
        "rot_270_cw": (
            "$270^\\circ$ clockwise",
            "(x\\ ;\\ y) \\to (-y\\ ;\\ x)",
            "Use the equivalence $270^\\circ$ clockwise = $90^\\circ$ anti-clockwise.",
        ),
        "rot_270_acw": (
            "$270^\\circ$ anti-clockwise",
            "(x\\ ;\\ y) \\to (y\\ ;\\ -x)",
            "Use the equivalence $270^\\circ$ anti-clockwise = $90^\\circ$ clockwise.",
        ),
        "rot_360": (
            "$360^\\circ$",
            "(x\\ ;\\ y) \\to (x\\ ;\\ y)",
            "A full $360^\\circ$ turn maps every point back onto itself.",
        ),
    }[kind]


def _render_problem(
    task_id: str,
    params: dict[str, Any],
    rng: random.Random,
    *,
    is_worked_example: bool,
) -> dict[str, Any]:
    # ---- KP 1a / 1b & KP 2a: Origin rotations -> image coordinates ----
    if task_id in ("rot_90_point_coord", "rot_90_triangle_vertex", "rot_180_270_360_coord"):
        kind = params["kind"]
        angle_dir, rule_latex, action_desc = _rotation_meta(kind)
        lbl = params["point_label"]
        x, y = int(params["x"]), int(params["y"])
        tx, ty = int(params["target_x"]), int(params["target_y"])
        trap_x, trap_y = int(params["trap_x"]), int(params["trap_y"])
        q_from = _quadrant_name(x, y)
        q_to = _quadrant_name(tx, ty)

        if "tri" in params:
            tri: tuple[tuple[int, int], tuple[int, int], tuple[int, int]] = params["tri"]
            v_idx = int(params["v_idx"])
            tri_lbls = ("A", "B", "C")
            pts: list[tuple[str, int, int, str, bool, str, str]] = [
                ("centre_o", 0, 0, "", False, "cross", "accent"),
            ]
            for i in range(3):
                pts.append(
                    (
                        f"pre_{i}",
                        tri[i][0],
                        tri[i][1],
                        format_sa_coord(tri[i][0], tri[i][1], prefix=tri_lbls[i])
                        if i == v_idx
                        else tri_lbls[i],
                        i == v_idx,
                        "filled",
                        "primary",
                    )
                )
            polys: list[tuple[str, tuple[tuple[int, int], ...], str, str]] = [
                ("poly_pre", tri, "solid", "primary"),
            ]
            if is_worked_example and kind != "rot_360":
                img_tri = tuple(_apply_rigid(kind, vx, vy) for vx, vy in tri)
                polys.append(("poly_img", img_tri, "dashed", "secondary"))
                pts.append(("img_v", tx, ty, f"{lbl}'", False, "ring", "secondary"))
            diagram = _build_diagram(
                bound=6,
                tick_step=2,
                polygons=polys,
                points=pts,
                alt_text=f"Pre-image triangle ABC and origin centre cross O(0 ; 0) for a {kind} rotation.",
            )
            prompt = (
                f"Pre-image $\\triangle ABC$ is rotated {angle_dir} about the origin "
                f"(marked with a cross). Given vertex ${lbl}{_coord_latex(x, y)}$, calculate the image "
                f"coordinates ${lbl}'$ in South African $(x\\ ;\\ y)$ form."
            )
        else:
            pts = [
                ("centre_o", 0, 0, "", False, "cross", "accent"),
                ("pt_pre", x, y, format_sa_coord(x, y, prefix=lbl), True, "filled", "primary"),
            ]
            vecs: list[tuple[str, int, int, int, int, str, str, bool]] = [
                ("ray_pre", 0, 0, x, y, "dashed", "muted", False),
            ]
            if is_worked_example and kind != "rot_360":
                pts.append(("pt_img", tx, ty, f"{lbl}'", False, "ring", "secondary"))
                vecs.append(("ray_img", 0, 0, tx, ty, "dashed", "muted", False))
            diagram = _build_diagram(
                bound=6,
                tick_step=2,
                vectors=vecs,
                points=pts,
                alt_text=f"Point {lbl}({x} ; {y}) with origin centre marker O(0 ; 0) for rotation about the origin.",
            )
            prompt = (
                f"Point ${lbl}{_coord_latex(x, y)}$ is rotated {angle_dir} about the origin. "
                f"Write the exact image coordinates ${lbl}'$ in South African $(x\\ ;\\ y)$ form."
            )

        steps = [
            f"Rule for {angle_dir} about $O(0\\ ;\\ 0)$: ${rule_latex}$.",
            f"Track quadrants: {q_from} maps to {q_to}.",
            f"$x' = {tx}$",
            f"$y' = {ty}$",
            f"Therefore ${lbl}'{_coord_latex(tx, ty)}$.",
        ]
        modelled = [
            WorkedExampleStep(
                step_latex=f"Apply ${rule_latex}$ to ${lbl}{_coord_latex(x, y)}$.",
                explanation_short=action_desc,
            ),
            WorkedExampleStep(
                step_latex=f"Quadrant check: {q_from} rotates into {q_to}.",
                explanation_short="Confirm the signs of both coordinates using the target quadrant.",
            ),
        ]
        distractor_pairs = [
            (trap_x, trap_y),
            (ty, tx),
            (-x, -y),
            (x, -y),
            (-x, y),
            (y, x),
            (-y, -x),
        ]
        mc_options, correct_opt = build_mc_options(
            _coord_latex(tx, ty),
            [_coord_latex(px, py) for px, py in distractor_pairs],
            rng,
            wrap_math=True,
        )
        misconceptions = {
            f"{trap_x};{trap_y}": f"Check the rotation direction and signs carefully: {angle_dir} about the origin follows ${rule_latex}$.",
            f"{ty};{tx}": "Check the coordinate order and signs: write the horizontal x-image first and vertical y-image second.",
        }
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex=f"Write the origin rotation rule for {angle_dir} and identify which quadrant the rotated point lands in.",
                expected_sub_answer_exprs=[str(tx), str(ty)],
                expected_arity=2,
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex="Substitute $x$ and $y$ carefully (watching double negatives) and write $(x'\\ ;\\ y')$ with a semicolon.",
                expected_sub_answer_exprs=[str(tx), str(ty)],
                expected_arity=2,
            ),
        ]
        return {
            "prompt": prompt,
            "target_list": [str(tx), str(ty)],
            "steps": steps,
            "diagram": diagram,
            "mc_options": mc_options,
            "correct_opt": correct_opt,
            "misconceptions": misconceptions,
            "socratic": socratic,
            "modelled_steps": modelled,
            "faded_prompt": r"$\text{Image coordinates}:\ \square$",
            "faded_canonical": format_sa_coord(tx, ty),
            "faded_input_type": "coordinate",
            "faded_options": None,
        }

    # ---- KP 2b: Rotation equivalence MCQ ----
    if task_id == "rot_equivalence_mcq":
        eq = params["eq_item"]
        px, py = int(params["x"]), int(params["y"])
        lbl = params["point_label"]
        ix, iy = _apply_rigid(eq["kind"], px, py)
        pts = [
            ("centre_o", 0, 0, "", False, "cross", "accent"),
            ("pt_pre", px, py, format_sa_coord(px, py, prefix=lbl), True, "filled", "primary"),
        ]
        vecs: list[tuple[str, int, int, int, int, str, str, bool]] = [
            ("ray_pre", 0, 0, px, py, "dashed", "muted", False),
        ]
        if eq["kind"] != "rot_360":
            pts.append(("pt_img", ix, iy, f"{lbl}'", False, "ring", "secondary"))
            vecs.append(("ray_img", 0, 0, ix, iy, "dashed", "muted", False))
        diagram = _build_diagram(
            bound=6,
            tick_step=2,
            vectors=vecs,
            points=pts,
            alt_text=f"Point {lbl}({px} ; {py}) rotated about origin O(0 ; 0).",
        )
        prompt = (
            f"Point ${lbl}{_coord_latex(px, py)}$ is rotated {eq['ask']} about the origin. "
            "Which rotation and coordinate rule is completely equivalent to this turn?"
        )
        correct = eq["correct"]
        mc_options, correct_opt = build_mc_options(correct, list(eq["distractors"]), rng, wrap_math=False)
        steps = [
            eq["step1"],
            eq["step2"],
        ]
        modelled = [
            WorkedExampleStep(
                step_latex=eq["step1"],
                explanation_short="Count the quarter-turns around the origin to find the equivalent turn.",
            ),
            WorkedExampleStep(
                step_latex=f"Test with ${lbl}{_coord_latex(px, py)}$ moving from {_quadrant_name(px, py)} to {_quadrant_name(ix, iy)}.",
                explanation_short="Match the quadrant movement to the equivalent rule.",
            ),
        ]
        misconceptions = {
            opt.option_id: "Count quarter-turns around a full 360-degree circle: 270 degrees in one direction equals 90 degrees in the opposite direction."
            for opt in mc_options
            if opt.option_id != correct_opt
        }
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex="Remember that a full turn is $360^\\circ$. Subtract the angle from $360^\\circ$ to find the equivalent turn in the opposite direction.",
                expected_sub_answer_exprs=[correct_opt],
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex="Test your rule on point $P$ and check that it lands in the exact same quadrant.",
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
            "modelled_steps": modelled,
            "faded_prompt": r"$\text{Equivalent rotation}:\ \square$",
            "faded_canonical": correct_opt,
            "faded_input_type": "mcq",
            "faded_options": list(mc_options),
        }

    # ---- KP 3a: Identify single rigid transformation from Cartesian diagram ----
    if task_id == "trans_identify_from_diagram_mcq":
        tri = params["tri"]
        kind = params["kind"]
        a, b = int(params["a"]), int(params["b"])
        img_tri = tuple(_apply_rigid(kind, vx, vy, a, b) for vx, vy in tri)
        ax, ay = tri[0]
        apx, apy = img_tri[0]
        bx, by = tri[1]
        bpx, bpy = img_tri[1]
        pts = [
            ("centre_o", 0, 0, "", False, "cross", "accent"),
            ("pre_0", ax, ay, format_sa_coord(ax, ay, prefix="A"), True, "filled", "primary"),
            ("pre_1", bx, by, "B", False, "filled", "primary"),
            ("pre_2", tri[2][0], tri[2][1], "C", False, "filled", "primary"),
            ("img_0", apx, apy, format_sa_coord(apx, apy, prefix="A'"), True, "ring", "secondary"),
            ("img_1", bpx, bpy, "B'", False, "ring", "secondary"),
            ("img_2", img_tri[2][0], img_tri[2][1], "C'", False, "ring", "secondary"),
        ]
        diagram = _build_diagram(
            bound=6,
            tick_step=2,
            polygons=[
                ("poly_pre", tri, "solid", "primary"),
                ("poly_img", img_tri, "dashed", "secondary"),
            ],
            points=pts,
            alt_text="Solid pre-image triangle ABC and dashed image triangle A'B'C' on the Cartesian plane.",
        )
        correct = params["target_label"]
        base_labels = [lbl for k, lbl in _KP3_TRANS_CLASSES if k != "trans"]
        if kind == "trans":
            distractor_pool = list(base_labels)
        else:
            distractor_pool = [lbl for lbl in base_labels if lbl != correct]
            distractor_pool.append(f"Translation of {_shift_words_latex(apx - ax or 2, apy - ay or -2)}")
        rng.shuffle(distractor_pool)
        mc_options, correct_opt = build_mc_options(correct, distractor_pool[:3], rng, wrap_math=False)

        prompt = (
            f"Study solid $\\triangle ABC$ and its dashed image $\\triangle A'B'C'$, where "
            f"$A{_coord_latex(ax, ay)} \\to A'{_coord_latex(apx, apy)}$ and "
            f"$B{_coord_latex(bx, by)} \\to B'{_coord_latex(bpx, bpy)}$. "
            "Which single rigid transformation maps $\\triangle ABC$ onto $\\triangle A'B'C'$?"
        )
        steps = [
            f"Compare $A{_coord_latex(ax, ay)} \\to A'{_coord_latex(apx, apy)}$ and $B{_coord_latex(bx, by)} \\to B'{_coord_latex(bpx, bpy)}$.",
            "Verify whether every vertex shifts equally (translation) or follows a reflection/rotation rule.",
            f"Single rigid transformation: {correct}.",
        ]
        modelled = [
            WorkedExampleStep(
                step_latex=f"Check $A{_coord_latex(ax, ay)} \\to A'{_coord_latex(apx, apy)}$ and $B{_coord_latex(bx, by)} \\to B'{_coord_latex(bpx, bpy)}$.",
                explanation_short="Compare both vertices to see if the shift is constant or if coordinates swap/negate.",
            ),
            WorkedExampleStep(
                step_latex=f"Check quadrant change from {_quadrant_name(ax, ay)} to {_quadrant_name(apx, apy)}.",
                explanation_short="Match the coordinate pattern to the unique rigid transformation.",
            ),
        ]
        misconceptions = {
            opt.option_id: "Test the coordinate rule on both A -> A' and B -> B'. Only one rigid transformation maps every vertex correctly."
            for opt in mc_options
            if opt.option_id != correct_opt
        }
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex="Check first whether $A \\to A'$ and $B \\to B'$ have the exact same horizontal and vertical shift (translation).",
                expected_sub_answer_exprs=[correct_opt],
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex="If not a translation, check whether the coordinates stayed in order (axis reflection or $180^\\circ$) or swapped ($y = x$, $y = -x$, or $90^\\circ$).",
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
            "modelled_steps": modelled,
            "faded_prompt": r"$\text{Rigid transformation}:\ \square$",
            "faded_canonical": correct_opt,
            "faded_input_type": "mcq",
            "faded_options": list(mc_options),
        }

    # ---- KP 3b: Identify single rigid transformation from coordinates ----
    if task_id == "trans_identify_from_coords_mcq":
        p1 = params["p1"]
        p2 = params["p2"]
        kind = params["kind"]
        a, b = int(params["a"]), int(params["b"])
        q1 = _apply_rigid(kind, p1[0], p1[1], a, b)
        q2 = _apply_rigid(kind, p2[0], p2[1], a, b)
        correct = params["target_label"]
        base_labels = [lbl for k, lbl in _KP3_TRANS_CLASSES if k != "trans"]
        if kind == "trans":
            distractor_pool = list(base_labels)
        else:
            distractor_pool = [lbl for lbl in base_labels if lbl != correct]
            distractor_pool.append(f"Translation of {_shift_words_latex(q1[0] - p1[0] or 2, q1[1] - p1[1] or -2)}")
        rng.shuffle(distractor_pool)
        mc_options, correct_opt = build_mc_options(correct, distractor_pool[:3], rng, wrap_math=False)

        prompt = (
            f"Under a single rigid transformation, $P{_coord_latex(p1[0], p1[1])}$ maps to "
            f"$P'{_coord_latex(q1[0], q1[1])}$ and $Q{_coord_latex(p2[0], p2[1])}$ maps to "
            f"$Q'{_coord_latex(q2[0], q2[1])}$. Identify this rigid transformation."
        )
        steps = [
            f"Examine $P{_coord_latex(p1[0], p1[1])} \\to P'{_coord_latex(q1[0], q1[1])}$.",
            f"Confirm with $Q{_coord_latex(p2[0], p2[1])} \\to Q'{_coord_latex(q2[0], q2[1])}$.",
            f"Single rigid transformation: {correct}.",
        ]
        modelled = [
            WorkedExampleStep(
                step_latex=f"Compare $P{_coord_latex(p1[0], p1[1])}$ with $P'{_coord_latex(q1[0], q1[1])}$.",
                explanation_short="Check whether x and y swapped positions or changed signs.",
            ),
            WorkedExampleStep(
                step_latex=f"Confirm the same pattern on $Q{_coord_latex(p2[0], p2[1])} \\to Q'{_coord_latex(q2[0], q2[1])}$.",
                explanation_short="Verify the rule works for both points to eliminate ambiguity.",
            ),
        ]
        misconceptions = {
            opt.option_id: "Check both P -> P' and Q -> Q' carefully. Every point must obey the exact same coordinate rule."
            for opt in mc_options
            if opt.option_id != correct_opt
        }
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex="Test whether $P \\to P'$ and $Q \\to Q'$ share the exact same $(+a\\ ;\\ +b)$ shift before checking reflections or rotations.",
                expected_sub_answer_exprs=[correct_opt],
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex="Check whether the absolute values of $x$ and $y$ swapped positions and which signs changed on both points.",
                expected_sub_answer_exprs=[correct_opt],
            ),
        ]
        return {
            "prompt": prompt,
            "target_list": [correct],
            "steps": steps,
            "diagram": None,
            "mc_options": mc_options,
            "correct_opt": correct_opt,
            "misconceptions": misconceptions,
            "socratic": socratic,
            "modelled_steps": modelled,
            "faded_prompt": r"$\text{Rigid transformation}:\ \square$",
            "faded_canonical": correct_opt,
            "faded_input_type": "mcq",
            "faded_options": list(mc_options),
        }

    # ---- KP 4a: Write exact symbolic coordinate mapping rule ----
    if task_id == "trans_write_mapping_rule":
        rule_desc = params["rule_desc"]
        expr_x = params["expr_x"]
        expr_y = params["expr_y"]
        step1_hint = params["step1_hint"]
        trap1 = params["trap1"]
        trap2 = params["trap2"]
        rule_latex = f"(x\\ ;\\ y) \\to ({expr_x}\\ ;\\ {expr_y})"

        prompt = (
            f"Write the exact symbolic coordinate mapping rule in $(x\\ ;\\ y) \\to (x'\\ ;\\ y')$ form "
            f"for {rule_desc}."
        )
        steps = [
            step1_hint,
            f"Write the image pair with $x'$ first and $y'$ second: ${rule_latex}$.",
        ]
        modelled = [
            WorkedExampleStep(
                step_latex=f"Transformation: {rule_desc}.",
                explanation_short="Identify how each coordinate x and y changes under the transformation.",
            ),
            WorkedExampleStep(
                step_latex=step1_hint,
                explanation_short="Write the resulting x'-expression first and y'-expression second.",
            ),
        ]
        t1x, t1y = trap1.split(";", 1)
        t2x, t2y = trap2.split(";", 1)
        distractor_rules = [
            f"(x\\ ;\\ y) \\to ({t1x}\\ ;\\ {t1y})",
            f"(x\\ ;\\ y) \\to ({t2x}\\ ;\\ {t2y})",
            f"(x\\ ;\\ y) \\to ({expr_y}\\ ;\\ {expr_x})",
            "(x\\ ;\\ y) \\to (-x\\ ;\\ -y)",
            "(x\\ ;\\ y) \\to (x\\ ;\\ y)",
        ]
        mc_options, correct_opt = build_mc_options(rule_latex, distractor_rules, rng, wrap_math=True)
        misconceptions = {
            trap1: "Check the signs and direction carefully for this transformation rule.",
            trap2: "Check whether the x- and y-expressions are in the right order and have the right signs.",
        }
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex="Test the transformation on a sample point such as $(2\\ ;\\ 5)$ first to see how $x$ and $y$ change.",
                expected_sub_answer_exprs=[expr_x, expr_y],
                expected_arity=2,
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex="Write your general formula in South African semicolon form $(x\\ ;\\ y) \\to (x'\\ ;\\ y')$.",
                expected_sub_answer_exprs=[expr_x, expr_y],
                expected_arity=2,
            ),
        ]
        return {
            "prompt": prompt,
            "target_list": [expr_x, expr_y],
            "steps": steps,
            "diagram": None,
            "mc_options": mc_options,
            "correct_opt": correct_opt,
            "misconceptions": misconceptions,
            "socratic": socratic,
            "modelled_steps": modelled,
            "faded_prompt": r"$\text{Image expression } (x'\ ;\ y'):\ \square$",
            "faded_canonical": f"({expr_x} ; {expr_y})",
            "faded_input_type": "coordinate",
            "faded_options": None,
        }

    # ---- KP 4b: Work backwards from image P' to original pre-image P ----
    kind = params["kind"]
    a, b = int(params["a"]), int(params["b"])
    lbl = params["point_label"]
    ix, iy = int(params["img_x"]), int(params["img_y"])
    px, py = int(params["target_x"]), int(params["target_y"])
    fwd_x, fwd_y = int(params["trap_forward_x"]), int(params["trap_forward_y"])
    trap_x, trap_y = int(params["trap_x"]), int(params["trap_y"])

    lines_d: list[tuple[str, int, int, str, str]] = []
    pts_d: list[tuple[str, int, int, str, bool, str, str]] = [
        ("pt_img", ix, iy, format_sa_coord(ix, iy, prefix=f"{lbl}'"), True, "ring", "secondary"),
    ]
    vecs_d: list[tuple[str, int, int, int, int, str, str, bool]] = []
    if kind.startswith("rot_"):
        pts_d.insert(0, ("centre_o", 0, 0, "", False, "cross", "accent"))
        vecs_d.append(("ray_img", 0, 0, ix, iy, "dashed", "muted", False))
    elif kind == "refl_yx":
        lines_d.append(("mirror_yx", 1, 0, "y = x", "accent"))
    elif kind == "refl_neg_yx":
        lines_d.append(("mirror_neg_yx", -1, 0, "y = -x", "accent"))
    if is_worked_example:
        pts_d.append(("pt_pre", px, py, lbl, False, "filled", "primary"))

    diagram = _build_diagram(
        bound=6,
        tick_step=2,
        lines=lines_d,
        vectors=vecs_d,
        points=pts_d,
        alt_text=f"Cartesian plane showing image point {lbl}'({ix} ; {iy}).",
    )

    if kind == "rot_90_cw":
        fwd_desc = "a $90^\\circ$ clockwise rotation about the origin"
        inv_desc = "a $90^\\circ$ anti-clockwise rotation $(x'\\ ;\\ y') \\to (-y'\\ ;\\ x')$"
    elif kind == "rot_90_acw":
        fwd_desc = "a $90^\\circ$ anti-clockwise rotation about the origin"
        inv_desc = "a $90^\\circ$ clockwise rotation $(x'\\ ;\\ y') \\to (y'\\ ;\\ -x')$"
    elif kind == "rot_270_cw":
        fwd_desc = "a $270^\\circ$ clockwise rotation about the origin"
        inv_desc = "a $90^\\circ$ clockwise rotation $(x'\\ ;\\ y') \\to (y'\\ ;\\ -x')$"
    elif kind == "rot_270_acw":
        fwd_desc = "a $270^\\circ$ anti-clockwise rotation about the origin"
        inv_desc = "a $90^\\circ$ anti-clockwise rotation $(x'\\ ;\\ y') \\to (-y'\\ ;\\ x')$"
    elif kind == "rot_180":
        fwd_desc = "a $180^\\circ$ rotation about the origin"
        inv_desc = "a $180^\\circ$ rotation $(x'\\ ;\\ y') \\to (-x'\\ ;\\ -y')$"
    elif kind == "refl_x":
        fwd_desc = "a reflection in the $x$-axis"
        inv_desc = "a reflection in the $x$-axis $(x'\\ ;\\ y') \\to (x'\\ ;\\ -y')$"
    elif kind == "refl_y":
        fwd_desc = "a reflection in the $y$-axis"
        inv_desc = "a reflection in the $y$-axis $(x'\\ ;\\ y') \\to (-x'\\ ;\\ y')$"
    elif kind == "refl_yx":
        fwd_desc = "a reflection in the line $y = x$"
        inv_desc = "a reflection in $y = x$: $(x'\\ ;\\ y') \\to (y'\\ ;\\ x')$"
    elif kind == "refl_neg_yx":
        fwd_desc = "a reflection in the line $y = -x$"
        inv_desc = "a reflection in $y = -x$: $(x'\\ ;\\ y') \\to (-y'\\ ;\\ -x')$"
    else:
        fwd_desc = f"the translation $(x\\ ;\\ y) \\to ({_shift_expr_x(a)}\\ ;\\ {_shift_expr_y(b)})$"
        inv_desc = f"the inverse shift $(x'\\ ;\\ y') \\to ({_shift_expr_x(-a)}\\ ;\\ {_shift_expr_y(-b)})$"

    prompt = (
        f"Image point ${lbl}'{_coord_latex(ix, iy)}$ was obtained by applying {fwd_desc} to an original "
        f"pre-image point ${lbl}(x\\ ;\\ y)$. Work backwards to find the exact coordinates of ${lbl}$ "
        "in South African $(x\\ ;\\ y)$ form."
    )
    steps = [
        f"Apply the inverse: {inv_desc}.",
        f"$x = {px}$",
        f"$y = {py}$",
        f"Check forward: ${lbl}{_coord_latex(px, py)} \\to {lbl}'{_coord_latex(ix, iy)}$.",
    ]
    modelled = [
        WorkedExampleStep(
            step_latex=f"Apply the inverse: {inv_desc}.",
            explanation_short="Reverse the forward transformation to move from image back to pre-image.",
        ),
        WorkedExampleStep(
            step_latex=f"Substitute ${lbl}'{_coord_latex(ix, iy)}$ into the inverse rule.",
            explanation_short="Verify your result by mapping it forward again to confirm it gives the image.",
        ),
    ]
    distractor_pairs = [
        (fwd_x, fwd_y),
        (trap_x, trap_y),
        (py, px),
        (-px, -py),
        (ix, iy),
    ]
    mc_options, correct_opt = build_mc_options(
        _coord_latex(px, py),
        [_coord_latex(dx, dy) for dx, dy in distractor_pairs],
        rng,
        wrap_math=True,
    )
    misconceptions = {
        f"{fwd_x};{fwd_y}": "You applied the forward transformation again instead of reversing it. Use the inverse rule to find the original pre-image.",
        f"{py};{px}": "Check coordinate order and signs carefully, then verify by applying the forward rule to your answer.",
    }
    socratic = [
        SocraticStepServerOnly(
            step_index=0,
            hint_sa_latex="Identify the inverse transformation that undoes the given rule (for example, reversing $90^\\circ$ clockwise requires $90^\\circ$ anti-clockwise).",
            expected_sub_answer_exprs=[str(px), str(py)],
            expected_arity=2,
        ),
        SocraticStepServerOnly(
            step_index=1,
            hint_sa_latex="Apply the inverse rule to the image coordinates, then check your pre-image by mapping it forward.",
            expected_sub_answer_exprs=[str(px), str(py)],
            expected_arity=2,
        ),
    ]
    return {
        "prompt": prompt,
        "target_list": [str(px), str(py)],
        "steps": steps,
        "diagram": diagram,
        "mc_options": mc_options,
        "correct_opt": correct_opt,
        "misconceptions": misconceptions,
        "socratic": socratic,
        "modelled_steps": modelled,
        "faded_prompt": r"$\text{Pre-image coordinates}:\ \square$",
        "faded_canonical": format_sa_coord(px, py),
        "faded_input_type": "coordinate",
        "faded_options": None,
    }


def _sample_distinct_we_params(
    task_id: str,
    sub_variant: str,
    kp_level: int,
    seed: int | None,
    active_params: dict[str, Any],
    active_key: tuple[str, ...],
) -> dict[str, Any]:
    for attempt in range(1, 50):
        cand_seed = (seed + attempt * 7 + 5) if seed is not None else None
        cand_rng = make_rng(NODE_ID, kp_level, cand_seed, salt=701 + attempt)
        cand = _sample_params(task_id, sub_variant, cand_seed, cand_rng)
        if cand != active_params and _target_key(task_id, cand) != active_key:
            return cand
    return _sample_params(task_id, sub_variant, None, make_rng(NODE_ID, kp_level, seed, salt=997))


@register_node_generator(NODE_ID)
class RotationsAndTransformationRulesGenerator(QuestionGenerator):
    """Atomic micro-generator for gr9_ssg_012: Rotations About the Origin and Identifying Transformation Rules."""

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
        task_id, sub_variant, occ = _select_slot(kp_level, seed, rng)
        task = _find_task_by_id(spec, task_id)

        params = _sample_params(task_id, sub_variant, seed, rng, occ=occ)
        rendered = _render_problem(task_id, params, rng, is_worked_example=False)

        we_params = _sample_distinct_we_params(
            task_id,
            sub_variant,
            kp_level,
            seed,
            active_params=params,
            active_key=_target_key(task_id, params),
        )
        we_rng = make_rng(NODE_ID, kp_level, seed, salt=811)
        we_rendered = _render_problem(task_id, we_params, we_rng, is_worked_example=True)
        worked_example = InteractiveWorkedExample(
            rule_summary_sa_latex=_RULE_SUMMARY_BY_KP[kp_level],
            example_prompt_sa_latex=we_rendered["prompt"],
            modelled_steps=we_rendered["modelled_steps"],
            faded_step_prompt_latex=we_rendered["faded_prompt"],
            faded_step_canonical_answer=we_rendered["faded_canonical"],
            faded_step_input_type=we_rendered["faded_input_type"],
            faded_step_options=we_rendered["faded_options"],
            diagram_spec=we_rendered["diagram"],
        )

        misconceptions = dict(rendered["misconceptions"])
        canon_joined = ";".join(rendered["target_list"])
        misconceptions.pop(canon_joined, None)
        for c_str in rendered["target_list"]:
            misconceptions.pop(c_str, None)

        if task["ui_input_type"] != "single_select_mcq" and len(misconceptions) < 2:
            if "target_x" in params and "target_y" in params:
                tx, ty = int(params["target_x"]), int(params["target_y"])
                for cand_k in (f"{tx + 1};{ty}", f"{tx};{ty + 1}", f"{tx - 1};{ty}"):
                    if len(misconceptions) >= 2:
                        break
                    if cand_k != canon_joined and cand_k not in misconceptions:
                        misconceptions[cand_k] = (
                            "Check both the horizontal x-coordinate (first) and vertical y-coordinate (second) carefully."
                        )

        seed_params_safe: dict[str, Any] = {
            "target_x": None,
            "target_y": None,
            "trap_x": None,
            "trap_y": None,
            "trap_forward_x": None,
            "trap_forward_y": None,
        }
        for k, v in params.items():
            if k in ("tri", "eq_item", "p1", "p2"):
                continue
            seed_params_safe[k] = v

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
            diagram_spec=rendered["diagram"],
        )
