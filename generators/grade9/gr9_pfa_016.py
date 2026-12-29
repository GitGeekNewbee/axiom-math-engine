"""Standalone micro-generator for gr9_pfa_016: The Dual-Intercept Method.

Covers a 4-KP Grade 9 CAPS mastery progression using the Stage 0 deterministic
Cartesian Plane Renderer (``kind: "cartesian"`` v1.0):
  - KP 1: Reading exact x-intercepts (a ; 0) and y-intercepts (0 ; b) directly
          from a validated Cartesian straight-line graph (with swapped (y ; x)
          1-slip detection)
  - KP 2: Calculating x- and y-intercepts from standard form (y = mx + c),
          including integer and clean South African decimal-comma intercepts
          such as (1,5 ; 0) and (-2,5 ; 0)
  - KP 3: Calculating x- and y-intercepts directly from rearranged linear
          equations not yet in standard form (e.g. 2y - 4x = 8, x - y = 4,
          x + 3y = 9, 1 - y = x, y - 2x = -2), watching negative coefficients
  - KP 4: Matching an equation to labelled lines (A, B, C) via its two
          intercepts, identifying equations through the origin (y = mx) where
          the Dual-Intercept Method fails, and calculating the second intercept
          needed to complete a sketch (MOTS / HOTS)
"""

from __future__ import annotations

import copy
import random
from decimal import Decimal
from fractions import Fraction
from functools import lru_cache
from typing import Any

from app.curriculum.loader import NodeRecord
from app.generators.base import (
    GeneratedProblemBundle,
    InteractiveWorkedExample,
    MultipleChoiceOption,
    QuestionGenerator,
    SketchAnchorSpec,
    SketchBoundsSpec,
    SketchSelfCheckItem,
    SketchTaskSpec,
    SocraticStepServerOnly,
    WorkedExampleStep,
)
from app.generators.registry import register_node_generator
from app.generators.spec_engine import load_node_spec
from app.notation.ast_forms import RequiredASTForm

from generators.grade9._cartesian import (
    build_cartesian_spec,
    format_sa_number,
    make_cartesian_line,
    make_cartesian_point,
)
from generators.grade9._cartesian_layout import validate_cartesian_spec
from generators.grade9._common import (
    build_mc_options,
    build_spec_bundle,
    dec,
    make_rng,
)

NODE_ID = "gr9_pfa_016"

_RULE_SUMMARY_BY_KP: dict[int, str] = {
    1: (
        "**Reading $x$- and $y$-Intercepts From a Straight-Line Graph:**\n"
        "1. The **$x$-intercept** is where the line crosses the horizontal $x$-axis ($y = 0$), written $(a\\ ;\\ 0)$.\n"
        "2. The **$y$-intercept** is where the line crosses the vertical $y$-axis ($x = 0$), written $(0\\ ;\\ b)$.\n"
        "3. Always write the horizontal $x$-value first and the vertical $y$-value second in South African $(x\\ ;\\ y)$ form."
    ),
    2: (
        "**Dual-Intercept Method on Standard Form ($y = mx + c$):**\n"
        "1. **$y$-intercept:** Let $x = 0$ and solve for $y$, giving $(0\\ ;\\ c)$.\n"
        "2. **$x$-intercept:** Let $y = 0$ and solve $0 = mx + c$ for $x$, giving $(a\\ ;\\ 0)$.\n"
        "3. Keep strictly one equals sign per line and use a South African decimal comma ($,$) for terminating decimals."
    ),
    3: (
        "**Dual-Intercept Method on Equations Not Yet in Standard Form:**\n"
        "1. You do **not** need to rewrite the equation into $y = mx + c$ first — substitute $x = 0$ or $y = 0$ directly.\n"
        "2. Watch negative signs carefully when one term vanishes (for example, $0 - y = 4$ gives $-y = 4$, so $y = -4$).\n"
        "3. Write your final intercept in South African $(x\\ ;\\ y)$ semicolon form."
    ),
    4: (
        "**Applying the Dual-Intercept Method and Knowing When It Fails:**\n"
        "1. Match a linear equation to its graph by checking **both** intercepts: $(a\\ ;\\ 0)$ on the $x$-axis and $(0\\ ;\\ b)$ on the $y$-axis.\n"
        "2. Any line passing through the origin ($y = mx$, where $c = 0$) **cannot** be sketched with the Dual-Intercept Method alone because both intercepts give the single point $(0\\ ;\\ 0)$.\n"
        "3. For a line through the origin, find a second point with the Table Method or Gradient-Intercept Method."
    ),
}

_TIER_SLOTS: dict[int, list[tuple[str, str]]] = {
    1: [
        ("pfa_read_intercepts_from_graph", "read_x_int_graph"),
        ("pfa_read_intercepts_from_graph", "read_y_int_graph"),
    ],
    2: [
        ("pfa_calc_intercept_std_form", "std_y_int"),
        ("pfa_calc_intercept_std_form", "std_x_int_int"),
        ("pfa_calc_intercept_std_form", "std_x_int_dec"),
    ],
    3: [
        ("pfa_calc_intercept_rearranged", "non_std_x_int"),
        ("pfa_calc_intercept_rearranged", "non_std_y_int"),
    ],
    4: [
        ("pfa_dual_intercept_match_graph", "match_graph_dual_int"),
        ("pfa_dual_intercept_fails_origin", "fails_origin_mcq"),
        ("pfa_dual_intercept_second_intercept", "second_intercept_calc"),
        ("pfa_sketch_dual_intercept", "sketch_dual_intercept"),
    ],
}

# 50/50 Pen-and-Paper Sketching mix for KP 4: even seeds -> sketching, odd seeds -> answer-only.
_SKETCH_MIX_SLOTS: dict[int, tuple[list[tuple[str, str]], list[tuple[str, str]]]] = {
    4: (
        [
            ("pfa_dual_intercept_match_graph", "match_graph_dual_int"),
            ("pfa_dual_intercept_fails_origin", "fails_origin_mcq"),
            ("pfa_dual_intercept_second_intercept", "second_intercept_calc"),
        ],
        [
            ("pfa_sketch_dual_intercept", "sketch_dual_intercept"),
        ],
    ),
}


# ---------------------------------------------------------------------------
# Formatting Helpers (Decimal + Fraction, Zero Raw Python round())
# ---------------------------------------------------------------------------


def _frac_to_sa_plain(frac: Fraction) -> str:
    """Format an exact integer or clean terminating Fraction in SA decimal-comma text."""
    if frac.denominator == 1:
        return str(frac.numerator)
    val = dec(frac.numerator) / dec(frac.denominator)
    return format_sa_number(val, max_decimals=2)


def _frac_to_sa_latex(frac: Fraction) -> str:
    return _frac_to_sa_plain(frac).replace(",", "{,}")


def _frac_to_latex_exact(frac: Fraction) -> str:
    if frac.denominator == 1:
        return str(frac.numerator)
    if frac.numerator < 0:
        return f"-\\dfrac{{{abs(frac.numerator)}}}{{{frac.denominator}}}"
    return f"\\dfrac{{{frac.numerator}}}{{{frac.denominator}}}"


def _sa_coord_latex(x_frac: Fraction, y_frac: Fraction) -> str:
    return f"({_frac_to_sa_latex(x_frac)}\\ ;\\ {_frac_to_sa_latex(y_frac)})"


def _sa_coord_plain(x_frac: Fraction, y_frac: Fraction) -> str:
    return f"({_frac_to_sa_plain(x_frac)} ; {_frac_to_sa_plain(y_frac)})"


def _format_std_eq_latex(m: Fraction, c: int) -> str:
    """Format ``y = mx + c`` in clean LaTeX."""
    if m == 0:
        return f"y = {c}"
    if m == 1:
        mx = "x"
    elif m == -1:
        mx = "-x"
    elif m.denominator == 1:
        mx = f"{m.numerator}x"
    else:
        mx = f"{_frac_to_latex_exact(m)}x"

    if c == 0:
        return f"y = {mx}"
    if c > 0:
        return f"y = {mx} + {c}"
    return f"y = {mx} - {abs(c)}"


def _make_axes_config(x_tick_step: int = 1, y_tick_step: int = 1) -> dict[str, Any]:
    return {
        "xLabel": "x",
        "yLabel": "y",
        "originLabel": "0",
        "arrows": True,
        "showGrid": True,
        "showMinorGrid": False,
        "showTickLabels": True,
        "tickLabelHalo": True,
        "xTickStep": x_tick_step,
        "yTickStep": y_tick_step,
    }


def _select_cycled_slot(
    cognitive_level: int,
    seed: int | None,
    rng: random.Random,
) -> tuple[str, str]:
    lvl = max(1, min(4, int(cognitive_level)))
    if lvl in _SKETCH_MIX_SLOTS:
        answer_slots, sketch_slots = _SKETCH_MIX_SLOTS[lvl]
        if seed is None:
            group = sketch_slots if rng.randrange(2) == 0 else answer_slots
            return rng.choice(group)
        s = int(seed)
        if s % 2 == 0:
            return sketch_slots[(s // 2 - 1) % len(sketch_slots)]
        return answer_slots[((s - 1) // 2) % len(answer_slots)]
    slots = _TIER_SLOTS[lvl]
    if seed is not None:
        return slots[(int(seed) - 1) % len(slots)]
    return rng.choice(slots)


def _find_task_by_id(spec: dict[str, Any], task_id: str) -> dict[str, Any]:
    for tier in spec["difficulty_ladder"].values():
        for task in tier["tasks"]:
            if task["task_id"] == task_id:
                return task
    raise ValueError(f"Task {task_id!r} not found in {NODE_ID} spec.json")


@lru_cache(maxsize=64)
def _shuffled_indices(length: int, salt: int) -> tuple[int, ...]:
    indices = list(range(length))
    random.Random(f"{NODE_ID}:pool:{salt}").shuffle(indices)
    return tuple(indices)


def _pick_from_pool(pool: list[Any], seed: int | None, rng: random.Random, salt: int) -> Any:
    if seed is None:
        return rng.choice(pool)
    order = _shuffled_indices(len(pool), salt)
    return pool[order[(int(seed) - 1) % len(pool)]]


# ---------------------------------------------------------------------------
# Precomputed Deterministic Parameter Pools (Non-Degenerate & Validated)
# ---------------------------------------------------------------------------


def _build_kp1_graph_pool() -> list[tuple[int, int]]:
    """Return clean (x_int, y_int) pairs in [-4, 4] excluding lesson.md exact pairs."""
    excluded = {(-3, 3), (-2, 4), (4, -4)}
    pool: list[tuple[int, int]] = []
    for a in (-4, -3, -2, -1, 1, 2, 3, 4):
        for b in (-4, -3, -2, -1, 1, 2, 3, 4):
            if (a, b) in excluded:
                continue
            if abs(a) == 1 and abs(b) == 1:
                continue
            pool.append((a, b))
    return pool


_KP1_GRAPH_POOL: list[tuple[int, int]] = _build_kp1_graph_pool()


def _build_kp2_std_pools() -> tuple[
    list[tuple[Fraction, int, Fraction]],
    list[tuple[Fraction, int, Fraction]],
    list[tuple[Fraction, int, Fraction]],
]:
    """Return (y_int_pool, x_int_integer_pool, x_int_decimal_pool) for y = mx + c."""
    y_int_pool: list[tuple[Fraction, int, Fraction]] = []
    x_int_int_pool: list[tuple[Fraction, int, Fraction]] = []
    x_int_dec_pool: list[tuple[Fraction, int, Fraction]] = []

    for m_int in (-4, -3, -2, -1, 1, 2, 3, 4):
        m = Fraction(m_int, 1)
        for c in range(-11, 12):
            if c == 0:
                continue
            if (m_int, c) in {(1, 3), (-2, 3), (-3, 6)}:
                continue  # Exclude lesson.md worked examples & quick check
            x_int = Fraction(-c, m_int)
            if x_int.denominator == 1 and 1 <= abs(x_int.numerator) <= 10:
                y_int_pool.append((m, c, x_int))
                x_int_int_pool.append((m, c, x_int))
            elif x_int.denominator == 2 and abs(x_int.numerator) <= 11:
                x_int_dec_pool.append((m, c, x_int))
                if abs(c) <= 9:
                    y_int_pool.append((m, c, x_int))

    # Also include clean fractional-gradient y = mx + c with integer x-intercepts
    for m_frac in (
        Fraction(1, 2),
        Fraction(-1, 2),
        Fraction(3, 2),
        Fraction(-3, 2),
        Fraction(2, 3),
        Fraction(-2, 3),
        Fraction(1, 3),
        Fraction(-1, 3),
    ):
        for c in (-6, -4, -3, -2, -1, 1, 2, 3, 4, 6):
            x_int = Fraction(-c, 1) / m_frac
            if x_int.denominator == 1 and 1 <= abs(x_int.numerator) <= 9:
                y_int_pool.append((m_frac, c, x_int))
                x_int_int_pool.append((m_frac, c, x_int))

    return y_int_pool, x_int_int_pool, x_int_dec_pool


_KP2_Y_INT_POOL, _KP2_X_INT_INT_POOL, _KP2_X_INT_DEC_POOL = _build_kp2_std_pools()


# Curated rearranged linear equations (not yet in standard form):
# Each entry: (eq_latex, x_int_frac, y_int_frac, x_sub_steps, y_sub_steps)
# Every equation is guaranteed NOT to be in y = mx + c form and has clean intercepts.
_KP3_REARRANGED_POOL: list[dict[str, Any]] = [
    {
        "eq_latex": "2y - 4x = 12",
        "x_int": Fraction(-3, 1),
        "y_int": Fraction(6, 1),
        "x_steps": ["2(0) - 4x = 12", "-4x = 12", "x = -3"],
        "y_steps": ["2y - 4(0) = 12", "2y = 12", "y = 6"],
    },
    {
        "eq_latex": "3y - 6x = 12",
        "x_int": Fraction(-2, 1),
        "y_int": Fraction(4, 1),
        "x_steps": ["3(0) - 6x = 12", "-6x = 12", "x = -2"],
        "y_steps": ["3y - 6(0) = 12", "3y = 12", "y = 4"],
    },
    {
        "eq_latex": "2y - 6x = -6",
        "x_int": Fraction(1, 1),
        "y_int": Fraction(-3, 1),
        "x_steps": ["2(0) - 6x = -6", "-6x = -6", "x = 1"],
        "y_steps": ["2y - 6(0) = -6", "2y = -6", "y = -3"],
    },
    {
        "eq_latex": "x - y = 6",
        "x_int": Fraction(6, 1),
        "y_int": Fraction(-6, 1),
        "x_steps": ["x - 0 = 6", "x = 6"],
        "y_steps": ["0 - y = 6", "-y = 6", "y = -6"],
    },
    {
        "eq_latex": "x - y = -5",
        "x_int": Fraction(-5, 1),
        "y_int": Fraction(5, 1),
        "x_steps": ["x - 0 = -5", "x = -5"],
        "y_steps": ["0 - y = -5", "-y = -5", "y = 5"],
    },
    {
        "eq_latex": "x + 2y = 8",
        "x_int": Fraction(8, 1),
        "y_int": Fraction(4, 1),
        "x_steps": ["x + 2(0) = 8", "x = 8"],
        "y_steps": ["0 + 2y = 8", "2y = 8", "y = 4"],
    },
    {
        "eq_latex": "x + 3y = 6",
        "x_int": Fraction(6, 1),
        "y_int": Fraction(2, 1),
        "x_steps": ["x + 3(0) = 6", "x = 6"],
        "y_steps": ["0 + 3y = 6", "3y = 6", "y = 2"],
    },
    {
        "eq_latex": "2x + 3y = 12",
        "x_int": Fraction(6, 1),
        "y_int": Fraction(4, 1),
        "x_steps": ["2x + 3(0) = 12", "2x = 12", "x = 6"],
        "y_steps": ["2(0) + 3y = 12", "3y = 12", "y = 4"],
    },
    {
        "eq_latex": "3x + 2y = 6",
        "x_int": Fraction(2, 1),
        "y_int": Fraction(3, 1),
        "x_steps": ["3x + 2(0) = 6", "3x = 6", "x = 2"],
        "y_steps": ["3(0) + 2y = 6", "2y = 6", "y = 3"],
    },
    {
        "eq_latex": "3x - 2y = 12",
        "x_int": Fraction(4, 1),
        "y_int": Fraction(-6, 1),
        "x_steps": ["3x - 2(0) = 12", "3x = 12", "x = 4"],
        "y_steps": ["3(0) - 2y = 12", "-2y = 12", "y = -6"],
    },
    {
        "eq_latex": "2x - y = 5",
        "x_int": Fraction(5, 2),
        "y_int": Fraction(-5, 1),
        "x_steps": ["2x - 0 = 5", "2x = 5", "x = 2{,}5"],
        "y_steps": ["2(0) - y = 5", "-y = 5", "y = -5"],
    },
    {
        "eq_latex": "4 - y = 2x",
        "x_int": Fraction(2, 1),
        "y_int": Fraction(4, 1),
        "x_steps": ["4 - 0 = 2x", "2x = 4", "x = 2"],
        "y_steps": ["4 - y = 2(0)", "-y = -4", "y = 4"],
    },
    {
        "eq_latex": "6 - y = 3x",
        "x_int": Fraction(2, 1),
        "y_int": Fraction(6, 1),
        "x_steps": ["6 - 0 = 3x", "3x = 6", "x = 2"],
        "y_steps": ["6 - y = 3(0)", "-y = -6", "y = 6"],
    },
    {
        "eq_latex": "3 - y = -x",
        "x_int": Fraction(-3, 1),
        "y_int": Fraction(3, 1),
        "x_steps": ["3 - 0 = -x", "x = -3"],
        "y_steps": ["3 - y = 0", "-y = -3", "y = 3"],
    },
    {
        "eq_latex": "y - 2x = -2",
        "x_int": Fraction(1, 1),
        "y_int": Fraction(-2, 1),
        "x_steps": ["0 - 2x = -2", "-2x = -2", "x = 1"],
        "y_steps": ["y - 2(0) = -2", "y = -2"],
    },
    {
        "eq_latex": "y - 3x = 6",
        "x_int": Fraction(-2, 1),
        "y_int": Fraction(6, 1),
        "x_steps": ["0 - 3x = 6", "-3x = 6", "x = -2"],
        "y_steps": ["y - 3(0) = 6", "y = 6"],
    },
    {
        "eq_latex": "y + 2x = -4",
        "x_int": Fraction(-2, 1),
        "y_int": Fraction(-4, 1),
        "x_steps": ["0 + 2x = -4", "2x = -4", "x = -2"],
        "y_steps": ["y + 2(0) = -4", "y = -4"],
    },
    {
        "eq_latex": "2x + y = -3",
        "x_int": Fraction(-3, 2),
        "y_int": Fraction(-3, 1),
        "x_steps": ["2x + 0 = -3", "2x = -3", "x = -1{,}5"],
        "y_steps": ["2(0) + y = -3", "y = -3"],
    },
    {
        "eq_latex": "4x - 2y = 12",
        "x_int": Fraction(3, 1),
        "y_int": Fraction(-6, 1),
        "x_steps": ["4x - 2(0) = 12", "4x = 12", "x = 3"],
        "y_steps": ["4(0) - 2y = 12", "-2y = 12", "y = -6"],
    },
    {
        "eq_latex": "2y + x = 6",
        "x_int": Fraction(6, 1),
        "y_int": Fraction(3, 1),
        "x_steps": ["2(0) + x = 6", "x = 6"],
        "y_steps": ["2y + 0 = 6", "2y = 6", "y = 3"],
    },
    {
        "eq_latex": "2x + 4y = 8",
        "x_int": Fraction(4, 1),
        "y_int": Fraction(2, 1),
        "x_steps": ["2x + 4(0) = 8", "2x = 8", "x = 4"],
        "y_steps": ["2(0) + 4y = 8", "4y = 8", "y = 2"],
    },
    {
        "eq_latex": "3x - y = 9",
        "x_int": Fraction(3, 1),
        "y_int": Fraction(-9, 1),
        "x_steps": ["3x - 0 = 9", "3x = 9", "x = 3"],
        "y_steps": ["3(0) - y = 9", "-y = 9", "y = -9"],
    },
    {
        "eq_latex": "4x + 3y = 12",
        "x_int": Fraction(3, 1),
        "y_int": Fraction(4, 1),
        "x_steps": ["4x + 3(0) = 12", "4x = 12", "x = 3"],
        "y_steps": ["4(0) + 3y = 12", "3y = 12", "y = 4"],
    },
    {
        "eq_latex": "3y + 2x = -12",
        "x_int": Fraction(-6, 1),
        "y_int": Fraction(-4, 1),
        "x_steps": ["3(0) + 2x = -12", "2x = -12", "x = -6"],
        "y_steps": ["3y + 2(0) = -12", "3y = -12", "y = -4"],
    },
    {
        "eq_latex": "5x - 2y = 10",
        "x_int": Fraction(2, 1),
        "y_int": Fraction(-5, 1),
        "x_steps": ["5x - 2(0) = 10", "5x = 10", "x = 2"],
        "y_steps": ["5(0) - 2y = 10", "-2y = 10", "y = -5"],
    },
    {
        "eq_latex": "2y + 5x = -10",
        "x_int": Fraction(-2, 1),
        "y_int": Fraction(-5, 1),
        "x_steps": ["2(0) + 5x = -10", "5x = -10", "x = -2"],
        "y_steps": ["2y + 5(0) = -10", "2y = -10", "y = -5"],
    },
    {
        "eq_latex": "y + 3x = 9",
        "x_int": Fraction(3, 1),
        "y_int": Fraction(9, 1),
        "x_steps": ["0 + 3x = 9", "3x = 9", "x = 3"],
        "y_steps": ["y + 3(0) = 9", "y = 9"],
    },
    {
        "eq_latex": "8 - 2y = 4x",
        "x_int": Fraction(2, 1),
        "y_int": Fraction(4, 1),
        "x_steps": ["8 - 2(0) = 4x", "4x = 8", "x = 2"],
        "y_steps": ["8 - 2y = 4(0)", "-2y = -8", "y = 4"],
    },
]

# Option B Dual-Intercept sketching pool (c != 0 so both intercepts are distinct and inside [-4, 4])
# Each entry: (eq_latex, eq_plain, x_int, y_int, x_steps, y_steps)
_KP4_SKETCH_DUAL_POOL: list[dict[str, Any]] = [
    {
        "eq_latex": "y = 2x - 4",
        "eq_plain": "y = 2x - 4",
        "x_int": Fraction(2, 1),
        "y_int": Fraction(-4, 1),
        "x_steps": ["0 = 2x - 4", "2x = 4", "x = 2"],
        "y_steps": ["y = 2(0) - 4", "y = -4"],
    },
    {
        "eq_latex": "y = -2x + 4",
        "eq_plain": "y = -2x + 4",
        "x_int": Fraction(2, 1),
        "y_int": Fraction(4, 1),
        "x_steps": ["0 = -2x + 4", "2x = 4", "x = 2"],
        "y_steps": ["y = -2(0) + 4", "y = 4"],
    },
    {
        "eq_latex": "y = x - 3",
        "eq_plain": "y = x - 3",
        "x_int": Fraction(3, 1),
        "y_int": Fraction(-3, 1),
        "x_steps": ["0 = x - 3", "x = 3"],
        "y_steps": ["y = 0 - 3", "y = -3"],
    },
    {
        "eq_latex": "y = -x + 4",
        "eq_plain": "y = -x + 4",
        "x_int": Fraction(4, 1),
        "y_int": Fraction(4, 1),
        "x_steps": ["0 = -x + 4", "x = 4"],
        "y_steps": ["y = -0 + 4", "y = 4"],
    },
    {
        "eq_latex": "y = 2x + 3",
        "eq_plain": "y = 2x + 3",
        "x_int": Fraction(-3, 2),
        "y_int": Fraction(3, 1),
        "x_steps": ["0 = 2x + 3", "2x = -3", "x = -1{,}5"],
        "y_steps": ["y = 2(0) + 3", "y = 3"],
    },
    {
        "eq_latex": "y = -2x - 3",
        "eq_plain": "y = -2x - 3",
        "x_int": Fraction(-3, 2),
        "y_int": Fraction(-3, 1),
        "x_steps": ["0 = -2x - 3", "2x = -3", "x = -1{,}5"],
        "y_steps": ["y = -2(0) - 3", "y = -3"],
    },
    {
        "eq_latex": "2x + 3y = 6",
        "eq_plain": "2x + 3y = 6",
        "x_int": Fraction(3, 1),
        "y_int": Fraction(2, 1),
        "x_steps": ["2x + 3(0) = 6", "2x = 6", "x = 3"],
        "y_steps": ["2(0) + 3y = 6", "3y = 6", "y = 2"],
    },
    {
        "eq_latex": "3x + 2y = 6",
        "eq_plain": "3x + 2y = 6",
        "x_int": Fraction(2, 1),
        "y_int": Fraction(3, 1),
        "x_steps": ["3x + 2(0) = 6", "3x = 6", "x = 2"],
        "y_steps": ["3(0) + 2y = 6", "2y = 6", "y = 3"],
    },
    {
        "eq_latex": "x - 2y = 4",
        "eq_plain": "x - 2y = 4",
        "x_int": Fraction(4, 1),
        "y_int": Fraction(-2, 1),
        "x_steps": ["x - 2(0) = 4", "x = 4"],
        "y_steps": ["0 - 2y = 4", "-2y = 4", "y = -2"],
    },
    {
        "eq_latex": "2x - y = 4",
        "eq_plain": "2x - y = 4",
        "x_int": Fraction(2, 1),
        "y_int": Fraction(-4, 1),
        "x_steps": ["2x - 0 = 4", "2x = 4", "x = 2"],
        "y_steps": ["2(0) - y = 4", "-y = 4", "y = -4"],
    },
    {
        "eq_latex": "2y - x = 4",
        "eq_plain": "2y - x = 4",
        "x_int": Fraction(-4, 1),
        "y_int": Fraction(2, 1),
        "x_steps": ["2(0) - x = 4", "-x = 4", "x = -4"],
        "y_steps": ["2y - 0 = 4", "2y = 4", "y = 2"],
    },
    {
        "eq_latex": "x + y = -3",
        "eq_plain": "x + y = -3",
        "x_int": Fraction(-3, 1),
        "y_int": Fraction(-3, 1),
        "x_steps": ["x + 0 = -3", "x = -3"],
        "y_steps": ["0 + y = -3", "y = -3"],
    },
    {
        "eq_latex": "y = 2x + 4",
        "eq_plain": "y = 2x + 4",
        "x_int": Fraction(-2, 1),
        "y_int": Fraction(4, 1),
        "x_steps": ["0 = 2x + 4", "2x = -4", "x = -2"],
        "y_steps": ["y = 2(0) + 4", "y = 4"],
    },
    {
        "eq_latex": "y = -2x - 4",
        "eq_plain": "y = -2x - 4",
        "x_int": Fraction(-2, 1),
        "y_int": Fraction(-4, 1),
        "x_steps": ["0 = -2x - 4", "2x = -4", "x = -2"],
        "y_steps": ["y = -2(0) - 4", "y = -4"],
    },
    {
        "eq_latex": "y = x + 2",
        "eq_plain": "y = x + 2",
        "x_int": Fraction(-2, 1),
        "y_int": Fraction(2, 1),
        "x_steps": ["0 = x + 2", "x = -2"],
        "y_steps": ["y = 0 + 2", "y = 2"],
    },
    {
        "eq_latex": "y = x - 4",
        "eq_plain": "y = x - 4",
        "x_int": Fraction(4, 1),
        "y_int": Fraction(-4, 1),
        "x_steps": ["0 = x - 4", "x = 4"],
        "y_steps": ["y = 0 - 4", "y = -4"],
    },
    {
        "eq_latex": "y = -x + 3",
        "eq_plain": "y = -x + 3",
        "x_int": Fraction(3, 1),
        "y_int": Fraction(3, 1),
        "x_steps": ["0 = -x + 3", "x = 3"],
        "y_steps": ["y = -0 + 3", "y = 3"],
    },
    {
        "eq_latex": "y = -x - 4",
        "eq_plain": "y = -x - 4",
        "x_int": Fraction(-4, 1),
        "y_int": Fraction(-4, 1),
        "x_steps": ["0 = -x - 4", "x = -4"],
        "y_steps": ["y = -0 - 4", "y = -4"],
    },
    {
        "eq_latex": "y = 2x - 2",
        "eq_plain": "y = 2x - 2",
        "x_int": Fraction(1, 1),
        "y_int": Fraction(-2, 1),
        "x_steps": ["0 = 2x - 2", "2x = 2", "x = 1"],
        "y_steps": ["y = 2(0) - 2", "y = -2"],
    },
    {
        "eq_latex": "y = -2x + 2",
        "eq_plain": "y = -2x + 2",
        "x_int": Fraction(1, 1),
        "y_int": Fraction(2, 1),
        "x_steps": ["0 = -2x + 2", "2x = 2", "x = 1"],
        "y_steps": ["y = -2(0) + 2", "y = 2"],
    },
    {
        "eq_latex": "2x - 3y = 6",
        "eq_plain": "2x - 3y = 6",
        "x_int": Fraction(3, 1),
        "y_int": Fraction(-2, 1),
        "x_steps": ["2x - 3(0) = 6", "2x = 6", "x = 3"],
        "y_steps": ["2(0) - 3y = 6", "-3y = 6", "y = -2"],
    },
    {
        "eq_latex": "3x - 2y = 6",
        "eq_plain": "3x - 2y = 6",
        "x_int": Fraction(2, 1),
        "y_int": Fraction(-3, 1),
        "x_steps": ["3x - 2(0) = 6", "3x = 6", "x = 2"],
        "y_steps": ["3(0) - 2y = 6", "-2y = 6", "y = -3"],
    },
    {
        "eq_latex": "x + 2y = 4",
        "eq_plain": "x + 2y = 4",
        "x_int": Fraction(4, 1),
        "y_int": Fraction(2, 1),
        "x_steps": ["x + 2(0) = 4", "x = 4"],
        "y_steps": ["0 + 2y = 4", "2y = 4", "y = 2"],
    },
    {
        "eq_latex": "x + 2y = -4",
        "eq_plain": "x + 2y = -4",
        "x_int": Fraction(-4, 1),
        "y_int": Fraction(-2, 1),
        "x_steps": ["x + 2(0) = -4", "x = -4"],
        "y_steps": ["0 + 2y = -4", "2y = -4", "y = -2"],
    },
]

# Pre-validated triples for KP 4a (Match Equation to Labelled Lines A, B, C)
# Each entry: (eq_latex, x_int, y_int, d1_x, d1_y, d2_x, d2_y, is_rearranged)
_KP4_MATCH_POOL: list[tuple[str, int, int, int, int, int, int, bool]] = [
    ("y = 2x - 4", 2, -4, -2, 4, 4, -2, False),
    ("y = -2x + 4", 2, 4, -2, -4, 4, 2, False),
    ("y = x - 3", 3, -3, -3, 3, 3, 3, False),
    ("y = -x + 4", 4, 4, -4, -4, 4, -4, False),
    ("y = -x - 3", -3, -3, 3, 3, -3, 3, False),
    ("y = 2x + 4", -2, 4, 2, -4, -4, 2, False),
    ("y = x + 2", -2, 2, 2, -2, 2, 2, False),
    ("y = x - 4", 4, -4, -4, 4, 4, 4, False),
    ("y = -x + 3", 3, 3, -3, -3, 3, -3, False),
    ("y = -2x - 4", -2, -4, 2, 4, -4, -2, False),
    ("2x + 3y = 6", 3, 2, 2, 3, -3, -2, True),
    ("3x + 2y = 6", 2, 3, 3, 2, -2, -3, True),
    ("2x - 3y = 6", 3, -2, -2, 3, -3, 2, True),
    ("3x - 2y = 6", 2, -3, -3, 2, -2, 3, True),
    ("x - 2y = 4", 4, -2, -2, 4, -4, 2, True),
    ("x + 2y = 4", 4, 2, 2, 4, -4, -2, True),
    ("2x - y = 4", 2, -4, -4, 2, -2, 4, True),
    ("x + y = -4", -4, -4, 4, 4, 4, -4, True),
    ("2y - x = 4", -4, 2, 2, -4, 4, -2, True),
    ("x + 2y = -4", -4, -2, -2, -4, 4, 2, True),
]

# Origin equations (Dual-Intercept fails) and non-origin distractors for KP 4b
_KP4_ORIGIN_EQS: list[str] = [
    "y = 2x",
    "y = -3x",
    "y = -2x",
    "y = 3x",
    "y = 4x",
    "y = -x",
    "y = x",
    "2y = 4x",
    "y - 3x = 0",
    "y + 2x = 0",
]

_KP4_NON_ORIGIN_EQS: list[str] = [
    "y = 2x + 4",
    "y = -3x + 6",
    "y = x - 3",
    "y = -x + 5",
    "2x + y = 6",
    "x - y = 4",
    "3x + 2y = 6",
    "2y - 4x = 8",
    "1 - y = x",
    "y - 2x = -4",
    "x + 3y = 9",
    "y = -2x - 2",
]


# ---------------------------------------------------------------------------
# Cached Cartesian Diagram Builders (100% Validated via validate_cartesian_spec)
# ---------------------------------------------------------------------------


@lru_cache(maxsize=256)
def _cached_single_line_intercepts_diagram(a: int, b: int) -> dict[str, Any]:
    """Single straight line on [-5, 5] x [-5, 5] with unmarked dots at (a ; 0) and (0 ; b)."""
    domain = {"xMin": -5, "xMax": 5, "yMin": -5, "yMax": 5, "xStep": 1, "yStep": 1}
    slope = -b / a
    spec = build_cartesian_spec(
        domain=domain,
        axes=_make_axes_config(1, 1),
        lines=[
            make_cartesian_line(
                "line_main",
                slope=slope,
                y_intercept=b,
                domain=domain,
                color_role="primary",
            ),
        ],
        points=[
            make_cartesian_point("pt_x", a, 0, show_coords=False, color_role="accent"),
            make_cartesian_point("pt_y", 0, b, show_coords=False, color_role="secondary"),
        ],
        alt_text=(
            f"Straight-line graph crossing the x-axis at ({a} ; 0) "
            f"and the y-axis at (0 ; {b})."
        ),
    )
    assert validate_cartesian_spec(spec) == [], f"Invalid single-line diagram for ({a}, {b})"
    return spec


@lru_cache(maxsize=256)
def _cached_sketch_dual_diagram(
    x_num: int,
    x_den: int,
    y_num: int,
    y_den: int,
    eq_label: str,
) -> dict[str, Any]:
    """Single straight line with labelled x-intercept (a ; 0) and y-intercept (0 ; b)."""
    domain = {"xMin": -5, "xMax": 5, "yMin": -5, "yMax": 5, "xStep": 1, "yStep": 1}
    x_dec = dec(x_num) / dec(x_den)
    y_dec = dec(y_num) / dec(y_den)
    slope_dec = -y_dec / x_dec
    spec = build_cartesian_spec(
        domain=domain,
        axes=_make_axes_config(1, 1),
        lines=[
            make_cartesian_line(
                "line_main",
                slope=slope_dec,
                y_intercept=y_dec,
                domain=domain,
                label=eq_label,
                color_role="primary",
            ),
        ],
        points=[
            make_cartesian_point("pt_x", x_dec, 0, show_coords=True, color_role="accent"),
            make_cartesian_point("pt_y", 0, y_dec, show_coords=True, color_role="secondary"),
        ],
        alt_text=(
            f"Straight line {eq_label} crossing the x-axis at "
            f"({format_sa_number(x_dec)} ; 0) and the y-axis at (0 ; {format_sa_number(y_dec)})."
        ),
    )
    assert validate_cartesian_spec(spec) == [], f"Invalid sketch dual diagram for {eq_label}"
    return spec


@lru_cache(maxsize=256)
def _cached_match_three_lines_diagram(
    lines_key: tuple[tuple[str, int, int], ...],
) -> dict[str, Any]:
    """Plot 3 labelled lines A, B, C defined by their (x_int, y_int) intercepts."""
    domain = {"xMin": -5, "xMax": 5, "yMin": -5, "yMax": 5, "xStep": 1, "yStep": 1}
    color_roles = ["primary", "secondary", "accent"]
    lines = []
    for idx, (letter, ax, by) in enumerate(lines_key):
        slope = -by / ax
        lines.append(
            make_cartesian_line(
                f"line_{letter.lower()}",
                slope=slope,
                y_intercept=by,
                domain=domain,
                label=letter,
                color_role=color_roles[idx % len(color_roles)],
            )
        )
    spec = build_cartesian_spec(
        domain=domain,
        axes=_make_axes_config(1, 1),
        lines=lines,
        points=[],
        alt_text="Three labelled straight lines A, B, and C plotted on the Cartesian plane.",
    )
    assert validate_cartesian_spec(spec) == [], f"Invalid match diagram for {lines_key}"
    return spec


# ---------------------------------------------------------------------------
# Parameter Sampling & Rendering
# ---------------------------------------------------------------------------


def _sample_params(
    task_id: str,
    sub_variant: str,
    seed: int | None,
    rng: random.Random,
) -> dict[str, Any]:
    if sub_variant in {"read_x_int_graph", "read_y_int_graph"}:
        salt = 101 if sub_variant == "read_x_int_graph" else 109
        a, b = _pick_from_pool(_KP1_GRAPH_POOL, seed, rng, salt=salt)
        if sub_variant == "read_x_int_graph":
            tx, ty = Fraction(a, 1), Fraction(0, 1)
        else:
            tx, ty = Fraction(0, 1), Fraction(b, 1)
        return {
            "task_id": task_id,
            "sub_variant": sub_variant,
            "a": a,
            "b": b,
            "target_x": tx,
            "target_y": ty,
        }

    if sub_variant in {"std_y_int", "std_x_int_int", "std_x_int_dec"}:
        if sub_variant == "std_y_int":
            m, c, x_int = _pick_from_pool(_KP2_Y_INT_POOL, seed, rng, salt=201)
            tx, ty = Fraction(0, 1), Fraction(c, 1)
        elif sub_variant == "std_x_int_int":
            m, c, x_int = _pick_from_pool(_KP2_X_INT_INT_POOL, seed, rng, salt=209)
            tx, ty = x_int, Fraction(0, 1)
        else:
            m, c, x_int = _pick_from_pool(_KP2_X_INT_DEC_POOL, seed, rng, salt=217)
            tx, ty = x_int, Fraction(0, 1)
        return {
            "task_id": task_id,
            "sub_variant": sub_variant,
            "m_frac": m,
            "c": c,
            "x_int": x_int,
            "eq_display": _format_std_eq_latex(m, c),
            "target_x": tx,
            "target_y": ty,
        }

    if sub_variant in {"non_std_x_int", "non_std_y_int"}:
        salt = 301 if sub_variant == "non_std_x_int" else 309
        item = _pick_from_pool(_KP3_REARRANGED_POOL, seed, rng, salt=salt)
        if sub_variant == "non_std_x_int":
            tx, ty = item["x_int"], Fraction(0, 1)
        else:
            tx, ty = Fraction(0, 1), item["y_int"]
        return {
            "task_id": task_id,
            "sub_variant": sub_variant,
            "eq_display": item["eq_latex"],
            "x_int": item["x_int"],
            "y_int": item["y_int"],
            "x_steps": list(item["x_steps"]),
            "y_steps": list(item["y_steps"]),
            "target_x": tx,
            "target_y": ty,
        }

    if sub_variant == "match_graph_dual_int":
        eq_latex, ax, by, d1x, d1y, d2x, d2y, is_rearranged = _pick_from_pool(
            _KP4_MATCH_POOL, seed, rng, salt=401
        )
        letters = ["A", "B", "C"]
        target_letter = rng.choice(letters)
        other_letters = [lt for lt in letters if lt != target_letter]
        entries = [
            (target_letter, ax, by),
            (other_letters[0], d1x, d1y),
            (other_letters[1], d2x, d2y),
        ]
        entries.sort(key=lambda t: t[0])
        return {
            "task_id": task_id,
            "sub_variant": sub_variant,
            "eq_display": eq_latex,
            "ax": ax,
            "by": by,
            "is_rearranged": is_rearranged,
            "target_letter": target_letter,
            "lines_key": tuple(entries),
        }

    if sub_variant == "fails_origin_mcq":
        origin_eq = _pick_from_pool(_KP4_ORIGIN_EQS, seed, rng, salt=409)
        distractor_eqs = rng.sample(_KP4_NON_ORIGIN_EQS, 3)
        letters = ["A", "B", "C", "D"]
        all_eqs = [origin_eq] + distractor_eqs
        rng.shuffle(all_eqs)
        target_idx = all_eqs.index(origin_eq)
        target_letter = letters[target_idx]
        return {
            "task_id": task_id,
            "sub_variant": sub_variant,
            "origin_eq": origin_eq,
            "options_map": dict(zip(letters, all_eqs, strict=True)),
            "target_letter": target_letter,
        }

    if sub_variant == "sketch_dual_intercept":
        sketch_seed = (int(seed) // 2) if seed is not None else None
        item = _pick_from_pool(_KP4_SKETCH_DUAL_POOL, sketch_seed, rng, salt=417)
        x_int: Fraction = item["x_int"]
        y_int: Fraction = item["y_int"]
        return {
            "task_id": task_id,
            "sub_variant": sub_variant,
            "eq_display": item["eq_latex"],
            "eq_plain": item["eq_plain"],
            "x_int": x_int,
            "y_int": y_int,
            "x_steps": list(item["x_steps"]),
            "y_steps": list(item["y_steps"]),
            "anchor1_coord": _sa_coord_plain(x_int, Fraction(0, 1)),
            "anchor2_coord": _sa_coord_plain(Fraction(0, 1), y_int),
            "target_x": x_int,
            "target_y": Fraction(0, 1),
        }

    # KP 4c: second_intercept_calc
    use_rearranged = rng.choice([True, False])
    ask_for = rng.choice(["x_int", "y_int"])
    if use_rearranged:
        item = _pick_from_pool(_KP3_REARRANGED_POOL, seed, rng, salt=423)
        eq_display = item["eq_latex"]
        x_int = item["x_int"]
        y_int = item["y_int"]
        x_steps = list(item["x_steps"])
        y_steps = list(item["y_steps"])
    else:
        m, c, x_int = _pick_from_pool(_KP2_X_INT_INT_POOL + _KP2_X_INT_DEC_POOL, seed, rng, salt=431)
        eq_display = _format_std_eq_latex(m, c)
        y_int = Fraction(c, 1)
        x_steps = _std_x_steps(m, c, x_int)
        y_steps = [f"y = {c}"]

    if ask_for == "x_int":
        tx, ty = x_int, Fraction(0, 1)
        given_label = f"$y$-intercept ${_sa_coord_latex(Fraction(0, 1), y_int)}$"
    else:
        tx, ty = Fraction(0, 1), y_int
        given_label = f"$x$-intercept ${_sa_coord_latex(x_int, Fraction(0, 1))}$"

    return {
        "task_id": task_id,
        "sub_variant": sub_variant,
        "eq_display": eq_display,
        "ask_for": ask_for,
        "given_label": given_label,
        "x_int": x_int,
        "y_int": y_int,
        "x_steps": x_steps,
        "y_steps": y_steps,
        "target_x": tx,
        "target_y": ty,
    }


def _std_x_steps(m: Fraction, c: int, x_int: Fraction) -> list[str]:
    eq_rhs = _format_std_eq_latex(m, c).split("=", 1)[1].strip()
    x_disp = _frac_to_sa_latex(x_int)
    if m == 1:
        return [f"0 = {eq_rhs}", f"x = {x_disp}"]
    if m == -1:
        return [f"0 = {eq_rhs}", f"x = {x_disp}"]
    if m.denominator == 1:
        neg_c = -c
        return [
            f"0 = {eq_rhs}",
            f"{m.numerator}x = {neg_c}",
            f"x = {x_disp}",
        ]
    return [
        f"0 = {eq_rhs}",
        f"{_frac_to_latex_exact(m)}x = {-c}",
        f"x = {x_disp}",
    ]


def _target_key_from_params(task_id: str, params: dict[str, Any]) -> tuple[str, ...]:
    if task_id == "pfa_sketch_dual_intercept":
        return (_frac_to_sa_plain(params["x_int"]),)
    if task_id in {"pfa_dual_intercept_match_graph", "pfa_dual_intercept_fails_origin"}:
        return (str(params["target_letter"]),)
    return (_frac_to_sa_plain(params["target_x"]), _frac_to_sa_plain(params["target_y"]))


def _render_problem_parts(
    task_id: str,
    params: dict[str, Any],
    *,
    is_worked_example: bool,
) -> dict[str, Any]:
    sv = params["sub_variant"]

    if sv in {"read_x_int_graph", "read_y_int_graph"}:
        a: int = params["a"]
        b: int = params["b"]
        tx: Fraction = params["target_x"]
        ty: Fraction = params["target_y"]
        diagram = copy.deepcopy(_cached_single_line_intercepts_diagram(a, b))
        coord_latex = _sa_coord_latex(tx, ty)
        coord_plain = _sa_coord_plain(tx, ty)

        if sv == "read_x_int_graph":
            if is_worked_example:
                prompt_sa = (
                    "Inspect the plotted straight line below and determine the coordinates of its "
                    "$x$-intercept in South African $(x\\ ;\\ y)$ form."
                )
            else:
                prompt_sa = (
                    "Analyse the straight-line graph on the Cartesian plane below. "
                    "Read the exact $x$-intercept of the line in South African $(x\\ ;\\ y)$ form."
                )
            steps_sa = [
                "Locate where the straight line crosses the horizontal $x$-axis.",
                f"At this crossing point, the horizontal coordinate is $x = {a}$.",
                "Every point on the $x$-axis has vertical coordinate $y = 0$.",
                f"Therefore, the $x$-intercept is ${coord_latex}$.",
            ]
            modelled = [
                WorkedExampleStep(
                    step_latex="Locate where the straight line crosses the horizontal $x$-axis.",
                    explanation_short="Count along the horizontal $x$-axis from the origin to read the $x$-coordinate.",
                ),
                WorkedExampleStep(
                    step_latex="At the $x$-axis, the vertical coordinate is always $y = 0$.",
                    explanation_short="Write the $x$-intercept in South African $(a\\ ;\\ 0)$ semicolon form.",
                ),
            ]
            faded_prompt = r"$x\text{-intercept}:\ \square$"
            faded_answer = coord_plain
        else:
            if is_worked_example:
                prompt_sa = (
                    "Inspect the plotted straight line below and determine the coordinates of its "
                    "$y$-intercept in South African $(x\\ ;\\ y)$ form."
                )
            else:
                prompt_sa = (
                    "Analyse the straight-line graph on the Cartesian plane below. "
                    "Read the exact $y$-intercept of the line in South African $(x\\ ;\\ y)$ form."
                )
            steps_sa = [
                "Locate where the straight line crosses the vertical $y$-axis.",
                "Every point on the $y$-axis has horizontal coordinate $x = 0$.",
                f"At this crossing point, the vertical coordinate is $y = {b}$.",
                f"Therefore, the $y$-intercept is ${coord_latex}$.",
            ]
            modelled = [
                WorkedExampleStep(
                    step_latex="Locate where the straight line crosses the vertical $y$-axis.",
                    explanation_short="Count along the vertical $y$-axis from the origin to read the $y$-coordinate.",
                ),
                WorkedExampleStep(
                    step_latex="At the $y$-axis, the horizontal coordinate is always $x = 0$.",
                    explanation_short="Write the $y$-intercept in South African $(0\\ ;\\ b)$ semicolon form.",
                ),
            ]
            faded_prompt = r"$y\text{-intercept}:\ \square$"
            faded_answer = coord_plain

        return {
            "prompt_sa": prompt_sa,
            "target_list": [_frac_to_sa_plain(tx), _frac_to_sa_plain(ty)],
            "steps_sa": steps_sa,
            "diagram_spec": diagram,
            "modelled_steps": modelled,
            "faded_prompt": faded_prompt,
            "faded_answer": faded_answer,
            "faded_input_type": "coordinate",
            "faded_options": None,
        }

    if sv in {"std_y_int", "std_x_int_int", "std_x_int_dec"}:
        m: Fraction = params["m_frac"]
        c: int = params["c"]
        eq_display: str = params["eq_display"]
        tx = params["target_x"]
        ty = params["target_y"]
        coord_latex = _sa_coord_latex(tx, ty)
        coord_plain = _sa_coord_plain(tx, ty)

        if sv == "std_y_int":
            prompt_sa = (
                f"Use the Dual-Intercept Method on the standard-form equation ${eq_display}$. "
                "Let $x = 0$ to calculate the exact $y$-intercept in South African $(x\\ ;\\ y)$ form."
            )
            c_op = f"+ {c}" if c >= 0 else f"- {abs(c)}"
            steps_sa = [
                "Substitute $x = 0$ into the equation:",
                f"$y = {_frac_to_latex_exact(m)}(0) {c_op}$",
                f"$y = {c}$",
                f"Therefore, the $y$-intercept is ${coord_latex}$.",
            ]
            modelled = [
                WorkedExampleStep(
                    step_latex="Substitute $x = 0$ into the equation.",
                    explanation_short="Every point on the $y$-axis has $x = 0$.",
                ),
                WorkedExampleStep(
                    step_latex=f"$y = {_frac_to_latex_exact(m)}(0) {c_op}$",
                    explanation_short="Evaluate $y$ and write the $y$-intercept as an ordered pair $(0\\ ;\\ b)$.",
                ),
            ]
            faded_prompt = r"$y\text{-intercept}:\ \square$"
            faded_answer = coord_plain
        else:
            x_steps = _std_x_steps(m, c, tx)
            dec_note = (
                " Use a South African decimal comma ($,$) if the $x$-coordinate is a terminating decimal."
                if sv == "std_x_int_dec"
                else ""
            )
            prompt_sa = (
                f"Use the Dual-Intercept Method on the standard-form equation ${eq_display}$. "
                f"Let $y = 0$ to calculate the exact $x$-intercept in South African $(x\\ ;\\ y)$ form.{dec_note}"
            )
            steps_sa = ["Substitute $y = 0$ into the equation:"] + [f"${s}$" for s in x_steps] + [
                f"Therefore, the $x$-intercept is ${coord_latex}$."
            ]
            prev_eq = x_steps[1] if len(x_steps) > 2 else x_steps[0]
            modelled = [
                WorkedExampleStep(
                    step_latex=f"${x_steps[0]}$",
                    explanation_short="Substitute $y = 0$ because every $x$-intercept lies on the $x$-axis.",
                ),
                WorkedExampleStep(
                    step_latex=f"${prev_eq}$",
                    explanation_short="Solve for $x$ and write the $x$-intercept in $(a\\ ;\\ 0)$ form.",
                ),
            ]
            faded_prompt = r"$x\text{-intercept}:\ \square$"
            faded_answer = coord_plain

        return {
            "prompt_sa": prompt_sa,
            "target_list": [_frac_to_sa_plain(tx), _frac_to_sa_plain(ty)],
            "steps_sa": steps_sa,
            "diagram_spec": None,
            "modelled_steps": modelled,
            "faded_prompt": faded_prompt,
            "faded_answer": faded_answer,
            "faded_input_type": "coordinate",
            "faded_options": None,
        }

    if sv in {"non_std_x_int", "non_std_y_int"}:
        eq_display = params["eq_display"]
        tx = params["target_x"]
        ty = params["target_y"]
        coord_latex = _sa_coord_latex(tx, ty)
        coord_plain = _sa_coord_plain(tx, ty)

        if sv == "non_std_x_int":
            alg_steps = params["x_steps"]
            prompt_sa = (
                f"Consider the rearranged linear equation ${eq_display}$ (not yet in standard form). "
                "Substitute $y = 0$ directly to calculate the exact $x$-intercept in South African $(x\\ ;\\ y)$ form."
            )
            steps_sa = ["Substitute $y = 0$ directly into the equation:"] + [f"${s}$" for s in alg_steps] + [
                f"Therefore, the $x$-intercept is ${coord_latex}$."
            ]
            prev_eq = alg_steps[-2] if len(alg_steps) >= 2 else alg_steps[0]
            modelled = [
                WorkedExampleStep(
                    step_latex="Substitute $y = 0$ directly into the equation.",
                    explanation_short="You do not need to rewrite into standard form first.",
                ),
                WorkedExampleStep(
                    step_latex=f"${prev_eq}$",
                    explanation_short="Watch negative signs carefully, solve for $x$, and write $(a\\ ;\\ 0)$.",
                ),
            ]
            faded_prompt = r"$x\text{-intercept}:\ \square$"
            faded_answer = coord_plain
        else:
            alg_steps = params["y_steps"]
            prompt_sa = (
                f"Consider the rearranged linear equation ${eq_display}$ (not yet in standard form). "
                "Substitute $x = 0$ directly to calculate the exact $y$-intercept in South African $(x\\ ;\\ y)$ form."
            )
            steps_sa = ["Substitute $x = 0$ directly into the equation:"] + [f"${s}$" for s in alg_steps] + [
                f"Therefore, the $y$-intercept is ${coord_latex}$."
            ]
            prev_eq = alg_steps[-2] if len(alg_steps) >= 2 else alg_steps[0]
            modelled = [
                WorkedExampleStep(
                    step_latex="Substitute $x = 0$ directly into the equation.",
                    explanation_short="Every point on the $y$-axis has $x = 0$.",
                ),
                WorkedExampleStep(
                    step_latex=f"${prev_eq}$",
                    explanation_short="Keep track of any minus sign in front of $y$, solve for $y$, and write $(0\\ ;\\ b)$.",
                ),
            ]
            faded_prompt = r"$y\text{-intercept}:\ \square$"
            faded_answer = coord_plain

        return {
            "prompt_sa": prompt_sa,
            "target_list": [_frac_to_sa_plain(tx), _frac_to_sa_plain(ty)],
            "steps_sa": steps_sa,
            "diagram_spec": None,
            "modelled_steps": modelled,
            "faded_prompt": faded_prompt,
            "faded_answer": faded_answer,
            "faded_input_type": "coordinate",
            "faded_options": None,
        }

    if sv == "match_graph_dual_int":
        eq_display = params["eq_display"]
        ax = params["ax"]
        by = params["by"]
        t_letter: str = params["target_letter"]
        diagram = copy.deepcopy(_cached_match_three_lines_diagram(params["lines_key"]))
        eq_kind = "rearranged linear equation" if params["is_rearranged"] else "standard-form equation"
        if is_worked_example:
            prompt_sa = (
                f"Find both axis intercepts of ${eq_display}$ and identify which plotted line ($A$, $B$, or $C$) "
                "on the Cartesian plane below represents it."
            )
        else:
            prompt_sa = (
                f"Use the Dual-Intercept Method to find both intercepts of the {eq_kind} ${eq_display}$. "
                "Which labelled straight line ($A$, $B$, or $C$) on the Cartesian plane below matches this equation?"
            )
        steps_sa = [
            f"Substitute $x = 0$ to find the $y$-intercept: $(0\\ ;\\ {by})$.",
            f"Substitute $y = 0$ to find the $x$-intercept: $({ax}\\ ;\\ 0)$.",
            f"Match both intercepts $({ax}\\ ;\\ 0)$ and $(0\\ ;\\ {by})$ to the plotted lines: Line ${t_letter}$.",
        ]
        faded_options = [
            MultipleChoiceOption(option_id="A", label_sa_latex="Line $A$"),
            MultipleChoiceOption(option_id="B", label_sa_latex="Line $B$"),
            MultipleChoiceOption(option_id="C", label_sa_latex="Line $C$"),
            MultipleChoiceOption(option_id="D", label_sa_latex="None of the lines"),
        ]
        return {
            "prompt_sa": prompt_sa,
            "target_list": [t_letter],
            "steps_sa": steps_sa,
            "diagram_spec": diagram,
            "modelled_steps": [
                WorkedExampleStep(
                    step_latex=f"Substitute $x = 0$ to find the $y$-intercept: $(0\\ ;\\ {by})$.",
                    explanation_short="The $y$-intercept tells you where the line cuts the vertical axis.",
                ),
                WorkedExampleStep(
                    step_latex=f"Substitute $y = 0$ to find the $x$-intercept: $({ax}\\ ;\\ 0)$.",
                    explanation_short="Find the plotted line that passes through both axis intercepts.",
                ),
            ],
            "faded_prompt": r"$\text{Matching line}:\ \square$",
            "faded_answer": t_letter,
            "faded_input_type": "mcq",
            "faded_options": faded_options,
        }

    if sv == "fails_origin_mcq":
        opts: dict[str, str] = params["options_map"]
        t_letter = params["target_letter"]
        origin_eq = params["origin_eq"]
        if is_worked_example:
            prompt_sa = (
                "Inspect the four straight-line equations below and identify which straight line passes through the origin $(0\\ ;\\ 0)$ "
                "and therefore cannot be sketched with the Dual-Intercept Method alone:\n\n"
                f"- ${opts['A']}$\n"
                f"- ${opts['B']}$\n"
                f"- ${opts['C']}$\n"
                f"- ${opts['D']}$"
            )
        else:
            prompt_sa = (
                "Analyse the four straight-line equations below. "
                "Which equation cannot be sketched using the Dual-Intercept Method alone "
                "because both intercepts give the single point $(0\\ ;\\ 0)$?"
            )
        steps_sa = [
            "The Dual-Intercept Method needs two distinct points, not just the origin $(0\\ ;\\ 0)$.",
            f"Test ${origin_eq}$ by substituting zero for each variable.",
            "Setting $x = 0$ gives the $y$-intercept $(0\\ ;\\ 0)$.",
            "Setting $y = 0$ gives the exact same $x$-intercept $(0\\ ;\\ 0)$.",
            f"Option ${t_letter}$ (${origin_eq}$) cannot be sketched by the Dual-Intercept Method alone.",
        ]
        faded_options = [
            MultipleChoiceOption(option_id=lt, label_sa_latex=f"${opts[lt]}$")
            for lt in ("A", "B", "C", "D")
        ]
        return {
            "prompt_sa": prompt_sa,
            "target_list": [t_letter],
            "steps_sa": steps_sa,
            "diagram_spec": None,
            "modelled_steps": [
                WorkedExampleStep(
                    step_latex="The Dual-Intercept Method fails whenever a line passes through the origin $(0\\ ;\\ 0)$.",
                    explanation_short="Lines through the origin have no non-zero constant term.",
                ),
                WorkedExampleStep(
                    step_latex="Substitute $x = 0$ into each equation to check which one produces $(0\\ ;\\ 0)$.",
                    explanation_short="Select the equation whose $x$- and $y$-intercepts collapse to the single point $(0\\ ;\\ 0)$.",
                ),
            ],
            "faded_prompt": r"$\text{Equation that fails}:\ \square$",
            "faded_answer": t_letter,
            "faded_input_type": "mcq",
            "faded_options": faded_options,
        }

    if sv == "sketch_dual_intercept":
        eq_display = params["eq_display"]
        eq_plain = params["eq_plain"]
        x_int: Fraction = params["x_int"]
        y_int: Fraction = params["y_int"]
        x_steps: list[str] = params["x_steps"]
        y_steps: list[str] = params["y_steps"]
        x_coord_latex = _sa_coord_latex(x_int, Fraction(0, 1))
        y_coord_latex = _sa_coord_latex(Fraction(0, 1), y_int)
        x_coord_plain = _sa_coord_plain(x_int, Fraction(0, 1))
        y_coord_plain = _sa_coord_plain(Fraction(0, 1), y_int)
        solution_diagram = copy.deepcopy(
            _cached_sketch_dual_diagram(
                x_int.numerator, x_int.denominator, y_int.numerator, y_int.denominator, eq_plain
            )
        )
        if is_worked_example:
            prompt_sa = (
                f"Sketch the straight line ${eq_display}$ using the Dual-Intercept Method by "
                "calculating both axis intercepts in South African $(x\\ ;\\ y)$ form."
            )
        else:
            prompt_sa = (
                f"Sketch the straight line ${eq_display}$ on paper using the Dual-Intercept Method "
                "(axes from $-5$ to $5$). First calculate and enter both the $x$-intercept and the "
                "$y$-intercept in South African $(x\\ ;\\ y)$ form."
            )
        steps_sa = (
            ["Find the $x$-intercept by letting $y = 0$:"]
            + [f"${s}$" for s in x_steps]
            + [f"$x$-intercept: ${x_coord_latex}$."]
            + ["Find the $y$-intercept by letting $x = 0$:"]
            + [f"${s}$" for s in y_steps]
            + [
                f"$y$-intercept: ${y_coord_latex}$.",
                f"Plot ${x_coord_latex}$ on the $x$-axis and ${y_coord_latex}$ on the $y$-axis.",
                f"Draw one straight ruler line with arrowheads and label it ${eq_display}$.",
            ]
        )
        prev_x_step = x_steps[-2] if len(x_steps) >= 2 else x_steps[0]
        modelled = [
            WorkedExampleStep(
                step_latex=f"Let $x = 0$ to find the $y$-intercept: ${y_coord_latex}$.",
                explanation_short="Every $y$-intercept lies on the vertical $y$-axis where $x = 0$.",
            ),
            WorkedExampleStep(
                step_latex=f"Let $y = 0$ to find the $x$-intercept: ${prev_x_step}$.",
                explanation_short="Solve for $x$ and write the $x$-intercept in $(a\\ ;\\ 0)$ form.",
            ),
        ]
        sketch_task = SketchTaskSpec(
            anchor_mode="pair",
            grid_hint=SketchBoundsSpec(x_min=-5, x_max=5, y_min=-5, y_max=5, step=1),
            anchors=[
                SketchAnchorSpec(
                    anchor_id="x_intercept",
                    label_sa_latex="$x$-intercept on the $x$-axis ($y = 0$)",
                    rule="exact_coordinate",
                    canonical_x=_frac_to_sa_plain(x_int),
                    canonical_y="0",
                    y_fixed="0",
                    error_hint_sa_latex=(
                        "Substitute $y = 0$ into the equation and solve for $x$. "
                        "Remember that the $x$-intercept lies on the $x$-axis as $(a\\ ;\\ 0)$."
                    ),
                ),
                SketchAnchorSpec(
                    anchor_id="y_intercept",
                    label_sa_latex="$y$-intercept on the $y$-axis ($x = 0$)",
                    rule="exact_coordinate",
                    canonical_x="0",
                    canonical_y=_frac_to_sa_plain(y_int),
                    x_fixed="0",
                    error_hint_sa_latex=(
                        "Substitute $x = 0$ into the equation and solve for $y$. "
                        "Remember that the $y$-intercept lies on the $y$-axis as $(0\\ ;\\ b)$."
                    ),
                ),
            ],
            self_check_items=[
                SketchSelfCheckItem(
                    check_id="intercept_dots_semicolon",
                    label_sa_latex=(
                        "Both intercepts are marked with dots and labelled using South African "
                        "semicolon coordinates $(x\\ ;\\ y)$."
                    ),
                    category="points",
                ),
                SketchSelfCheckItem(
                    check_id="axes_not_swapped",
                    label_sa_latex=(
                        "The $x$-intercept sits on the horizontal $x$-axis and the $y$-intercept "
                        "sits on the vertical $y$-axis (not swapped)."
                    ),
                    category="axes",
                ),
                SketchSelfCheckItem(
                    check_id="ruler_line_eq",
                    label_sa_latex=(
                        "One straight ruler line passes through both intercepts with arrowheads, "
                        "labelled axes, and the equation written next to the line."
                    ),
                    category="line",
                ),
            ],
            server_line_equations=[eq_plain],
            solution_visual_spec=solution_diagram,
        )
        return {
            "prompt_sa": prompt_sa,
            "target_list": [x_coord_plain, y_coord_plain],
            "steps_sa": steps_sa,
            "diagram_spec": solution_diagram if is_worked_example else None,
            "modelled_steps": modelled,
            "faded_prompt": r"$x\text{-intercept}:\ \square$",
            "faded_answer": x_coord_plain,
            "faded_input_type": "coordinate",
            "faded_options": None,
            "sketch_task": None if is_worked_example else sketch_task,
        }

    # KP 4c: second_intercept_calc
    eq_display = params["eq_display"]
    ask_for: str = params["ask_for"]
    given_label: str = params["given_label"]
    tx = params["target_x"]
    ty = params["target_y"]
    coord_latex = _sa_coord_latex(tx, ty)
    coord_plain = _sa_coord_plain(tx, ty)
    if ask_for == "x_int":
        alg_steps = params["x_steps"]
        prompt_sa = (
            f"To sketch ${eq_display}$ using the Dual-Intercept Method, you already know the {given_label}. "
            "Calculate the exact $x$-intercept in South African $(x\\ ;\\ y)$ form to complete the sketch."
        )
        steps_sa = ["Substitute $y = 0$ into the equation:"] + [f"${s}$" for s in alg_steps] + [
            f"Therefore, the second intercept ($x$-intercept) is ${coord_latex}$."
        ]
        prev_eq = alg_steps[-2] if len(alg_steps) >= 2 else alg_steps[0]
        modelled = [
            WorkedExampleStep(
                step_latex="Substitute $y = 0$ into the equation.",
                explanation_short="Every $x$-intercept lies on the $x$-axis where $y = 0$.",
            ),
            WorkedExampleStep(
                step_latex=f"${prev_eq}$",
                explanation_short="Isolate $x$ carefully and write the $x$-intercept in $(a\\ ;\\ 0)$ form.",
            ),
        ]
        faded_prompt = r"$x\text{-intercept}:\ \square$"
        faded_answer = coord_plain
    else:
        alg_steps = params["y_steps"]
        prompt_sa = (
            f"To sketch ${eq_display}$ using the Dual-Intercept Method, you already know the {given_label}. "
            "Calculate the exact $y$-intercept in South African $(x\\ ;\\ y)$ form to complete the sketch."
        )
        steps_sa = ["Substitute $x = 0$ into the equation:"] + [f"${s}$" for s in alg_steps] + [
            f"Therefore, the second intercept ($y$-intercept) is ${coord_latex}$."
        ]
        if len(alg_steps) >= 2:
            prev_eq = alg_steps[-2]
            step2_latex = f"${prev_eq}$"
        else:
            step2_latex = "Every point on the $y$-axis has $x = 0$, so the $x$-term vanishes."
        modelled = [
            WorkedExampleStep(
                step_latex="Substitute $x = 0$ into the equation.",
                explanation_short="Every $y$-intercept lies on the $y$-axis where $x = 0$.",
            ),
            WorkedExampleStep(
                step_latex=step2_latex,
                explanation_short="Evaluate $y$ and write the $y$-intercept in $(0\\ ;\\ b)$ form.",
            ),
        ]
        faded_prompt = r"$y\text{-intercept}:\ \square$"
        faded_answer = coord_plain

    return {
        "prompt_sa": prompt_sa,
        "target_list": [_frac_to_sa_plain(tx), _frac_to_sa_plain(ty)],
        "steps_sa": steps_sa,
        "diagram_spec": None,
        "modelled_steps": modelled,
        "faded_prompt": faded_prompt,
        "faded_answer": faded_answer,
        "faded_input_type": "coordinate",
        "faded_options": None,
    }


def _build_worked_example(
    kp_level: int,
    we_rendered: dict[str, Any],
) -> InteractiveWorkedExample:
    return InteractiveWorkedExample(
        rule_summary_sa_latex=_RULE_SUMMARY_BY_KP[kp_level],
        example_prompt_sa_latex=we_rendered["prompt_sa"],
        modelled_steps=we_rendered["modelled_steps"],
        faded_step_prompt_latex=we_rendered["faded_prompt"],
        faded_step_canonical_answer=we_rendered["faded_answer"],
        faded_step_input_type=we_rendered.get("faded_input_type"),
        faded_step_options=we_rendered.get("faded_options"),
        diagram_spec=we_rendered["diagram_spec"],
    )


def _build_distractors_and_misconceptions(
    task_id: str,
    params: dict[str, Any],
    rng: random.Random,
) -> tuple[list[MultipleChoiceOption], str, dict[str, str], list[SocraticStepServerOnly]]:
    sv = params["sub_variant"]
    misconceptions: dict[str, str] = {}

    if sv == "sketch_dual_intercept":
        x_int: Fraction = params["x_int"]
        y_int: Fraction = params["y_int"]
        x_plain = _sa_coord_plain(x_int, Fraction(0, 1))
        y_plain = _sa_coord_plain(Fraction(0, 1), y_int)
        correct_lbl = (
            f"{_sa_coord_latex(x_int, Fraction(0, 1))}\\text{{ and }}"
            f"{_sa_coord_latex(Fraction(0, 1), y_int)}"
        )
        distractors = [
            f"{_sa_coord_latex(Fraction(0, 1), x_int)}\\text{{ and }}{_sa_coord_latex(y_int, Fraction(0, 1))}",
            f"{_sa_coord_latex(-x_int, Fraction(0, 1))}\\text{{ and }}{_sa_coord_latex(Fraction(0, 1), y_int)}",
            f"{_sa_coord_latex(x_int, Fraction(0, 1))}\\text{{ and }}{_sa_coord_latex(Fraction(0, 1), -y_int)}",
            f"{_sa_coord_latex(x_int + 1, Fraction(0, 1))}\\text{{ and }}{_sa_coord_latex(Fraction(0, 1), y_int)}",
        ]
        mc_options, correct_opt = build_mc_options(correct_lbl, distractors, rng, wrap_math=True)
        misconceptions[
            f"{_sa_coord_plain(Fraction(0, 1), x_int)} | {_sa_coord_plain(y_int, Fraction(0, 1))}"
        ] = (
            "Check your intercept axes: the $x$-intercept is $(a\\ ;\\ 0)$ on the $x$-axis and "
            "the $y$-intercept is $(0\\ ;\\ b)$ on the $y$-axis."
        )
        misconceptions[
            f"{_sa_coord_plain(-x_int, Fraction(0, 1))} | {_sa_coord_plain(Fraction(0, 1), -y_int)}"
        ] = (
            "Check your signs carefully when solving for $x$ and $y$."
        )
        socratic_steps = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex=(
                    "Let $y = 0$ in the equation to find the $x$-intercept $(a\\ ;\\ 0)$ on the horizontal $x$-axis."
                ),
                expected_sub_answer_exprs=[x_plain, y_plain],
                expected_arity=2,
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex=(
                    "Let $x = 0$ in the equation to find the $y$-intercept $(0\\ ;\\ b)$ on the vertical $y$-axis."
                ),
                expected_sub_answer_exprs=[x_plain, y_plain],
                expected_arity=2,
            ),
        ]
        return mc_options, correct_opt, misconceptions, socratic_steps

    if sv == "match_graph_dual_int":
        t_letter: str = params["target_letter"]
        mc_options = [
            MultipleChoiceOption(option_id="A", label_sa_latex="Line $A$"),
            MultipleChoiceOption(option_id="B", label_sa_latex="Line $B$"),
            MultipleChoiceOption(option_id="C", label_sa_latex="Line $C$"),
            MultipleChoiceOption(option_id="D", label_sa_latex="None of the lines"),
        ]
        for opt_id in ("A", "B", "C", "D"):
            if opt_id != t_letter:
                misconceptions[opt_id] = (
                    "Check both axis intercepts carefully: substitute $x = 0$ for the $y$-intercept $(0\\ ;\\ b)$ and $y = 0$ for the $x$-intercept $(a\\ ;\\ 0)$."
                )
        socratic_steps = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex="First let $x = 0$ in the equation to find where the line must cut the vertical $y$-axis.",
                expected_sub_answer_exprs=[t_letter],
                expected_arity=1,
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex="Now let $y = 0$ to find where the line cuts the horizontal $x$-axis, then match both intercepts to a labelled line.",
                expected_sub_answer_exprs=[t_letter],
                expected_arity=1,
            ),
        ]
        return mc_options, t_letter, misconceptions, socratic_steps

    if sv == "fails_origin_mcq":
        t_letter = params["target_letter"]
        opts: dict[str, str] = params["options_map"]
        mc_options = [
            MultipleChoiceOption(option_id=lt, label_sa_latex=f"${opts[lt]}$")
            for lt in ("A", "B", "C", "D")
        ]
        for lt in ("A", "B", "C", "D"):
            if lt != t_letter:
                misconceptions[lt] = (
                    "Test that equation with $x = 0$ and $y = 0$: it produces two distinct intercepts, so the Dual-Intercept Method works on it. Look for a line passing through the origin $(0\\ ;\\ 0)$."
                )
        socratic_steps = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex="Remember: the Dual-Intercept Method fails when both the $x$-intercept and $y$-intercept give the exact same point $(0\\ ;\\ 0)$.",
                expected_sub_answer_exprs=[t_letter],
                expected_arity=1,
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex="Substitute $x = 0$ into each equation. Which equation has no constant term ($c = 0$) and gives $y = 0$?",
                expected_sub_answer_exprs=[t_letter],
                expected_arity=1,
            ),
        ]
        return mc_options, t_letter, misconceptions, socratic_steps

    # Coordinate-pair tasks (arity 2)
    tx: Fraction = params["target_x"]
    ty: Fraction = params["target_y"]
    tx_str = _frac_to_sa_plain(tx)
    ty_str = _frac_to_sa_plain(ty)
    correct_lbl = _sa_coord_latex(tx, ty)

    distractor_pairs: list[tuple[Fraction, Fraction]] = [
        (ty, tx),
        (-tx, ty),
        (tx, -ty),
        (tx + 1, ty),
        (tx, ty + 1),
        (tx - 1, ty),
        (tx, ty - 1),
    ]
    mc_options, correct_opt = build_mc_options(
        correct_lbl,
        [_sa_coord_latex(px, py) for px, py in distractor_pairs],
        rng,
        wrap_math=True,
    )

    if tx != ty:
        swapped_msg = (
            "Check the order of your coordinates: always write the horizontal $x$-value first "
            "and the vertical $y$-value second in $(x\\ ;\\ y)$ form."
        )
        misconceptions[f"{ty_str};{tx_str}"] = swapped_msg
        misconceptions[f"({ty_str} ; {tx_str})"] = swapped_msg
    if tx != 0:
        neg_x = _frac_to_sa_plain(-tx)
        misconceptions[f"{neg_x};{ty_str}"] = (
            "Check the sign of your $x$-intercept carefully when solving for $x$."
        )
    if ty != 0:
        neg_y = _frac_to_sa_plain(-ty)
        misconceptions[f"{tx_str};{neg_y}"] = (
            "Check the sign of your $y$-intercept carefully when solving for $y$."
        )

    if sv in {"read_x_int_graph", "read_y_int_graph"}:
        if sv == "read_x_int_graph":
            hint1 = "Locate where the straight line crosses the horizontal $x$-axis. Every point on the $x$-axis has $y = 0$."
            hint2 = "Write the $x$-intercept with the horizontal value first and $0$ second in $(a\\ ;\\ 0)$ form."
        else:
            hint1 = "Locate where the straight line crosses the vertical $y$-axis. Every point on the $y$-axis has $x = 0$."
            hint2 = "Write the $y$-intercept with $0$ first and the vertical value second in $(0\\ ;\\ b)$ form."
    elif sv in {"std_y_int", "std_x_int_int", "std_x_int_dec"}:
        if sv == "std_y_int":
            hint1 = "To find the $y$-intercept, substitute $x = 0$ into $y = mx + c$."
            hint2 = "Write your answer as an ordered pair $(0\\ ;\\ b)$ with a semicolon."
        else:
            hint1 = "To find the $x$-intercept, substitute $y = 0$ into the equation and isolate the $x$-term."
            hint2 = "Divide by the coefficient of $x$ carefully and write $(a\\ ;\\ 0)$ using a decimal comma if needed."
    elif sv in {"non_std_x_int", "non_std_y_int"}:
        if sv == "non_std_x_int":
            hint1 = "Substitute $y = 0$ directly into the equation so the $y$-term disappears, then solve for $x$."
            hint2 = "Watch any negative sign in front of the $x$-term and write your answer as $(a\\ ;\\ 0)$."
        else:
            hint1 = "Substitute $x = 0$ directly into the equation so the $x$-term disappears, then solve for $y$."
            hint2 = "Watch any negative sign in front of the $y$-term and write your answer as $(0\\ ;\\ b)$."
    else:  # second_intercept_calc
        if params["ask_for"] == "x_int":
            hint1 = "To find the $x$-intercept, let $y = 0$ in the equation and solve for $x$ with one equals sign per line."
            hint2 = "Write the $x$-intercept in South African $(a\\ ;\\ 0)$ form."
        else:
            hint1 = "To find the $y$-intercept, let $x = 0$ in the equation and solve for $y$ with one equals sign per line."
            hint2 = "Write the $y$-intercept in South African $(0\\ ;\\ b)$ form."

    socratic_steps = [
        SocraticStepServerOnly(
            step_index=0,
            hint_sa_latex=hint1,
            expected_sub_answer_exprs=[tx_str, ty_str],
            expected_arity=2,
        ),
        SocraticStepServerOnly(
            step_index=1,
            hint_sa_latex=hint2,
            expected_sub_answer_exprs=[tx_str, ty_str],
            expected_arity=2,
        ),
    ]
    return mc_options, correct_opt, misconceptions, socratic_steps


def _sample_distinct_worked_example_params(
    task_id: str,
    sub_variant: str,
    kp_level: int,
    seed: int | None,
    *,
    active_params: dict[str, Any],
    active_target: tuple[str, ...],
) -> dict[str, Any]:
    for retry in range(40):
        cand_seed = (seed + 7 + retry * 3) if seed is not None else None
        cand_rng = make_rng(NODE_ID, kp_level, seed, salt=701 + retry)
        cand_params = _sample_params(task_id, sub_variant, cand_seed, cand_rng)
        if (
            cand_params != active_params
            and _target_key_from_params(task_id, cand_params) != active_target
        ):
            return cand_params
    return _sample_params(task_id, sub_variant, None, make_rng(NODE_ID, kp_level, seed, salt=999))


@register_node_generator(NODE_ID)
class DualInterceptMethodGenerator(QuestionGenerator):
    """Atomic micro-generator for gr9_pfa_016: The Dual-Intercept Method."""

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
        task_id, sub_variant = _select_cycled_slot(kp_level, seed, rng)
        task = _find_task_by_id(spec, task_id)

        params = _sample_params(task_id, sub_variant, seed, rng)
        rendered = _render_problem_parts(task_id, params, is_worked_example=False)

        we_params = _sample_distinct_worked_example_params(
            task_id,
            sub_variant,
            kp_level,
            seed,
            active_params=params,
            active_target=_target_key_from_params(task_id, params),
        )
        we_rendered = _render_problem_parts(task_id, we_params, is_worked_example=True)
        worked_example = _build_worked_example(kp_level, we_rendered)

        mc_options, correct_opt, misconceptions, socratic_steps = _build_distractors_and_misconceptions(
            task_id, params, rng
        )

        for c_str in rendered["target_list"]:
            misconceptions.pop(c_str, None)

        if len(rendered["target_list"]) == 2:
            tx_f = params["target_x"]
            ty_f = params["target_y"]
            for cand_k in (
                f"{_frac_to_sa_plain(tx_f + 1)};{_frac_to_sa_plain(ty_f)}",
                f"{_frac_to_sa_plain(tx_f)};{_frac_to_sa_plain(ty_f + 1)}",
                f"{_frac_to_sa_plain(tx_f - 1)};{_frac_to_sa_plain(ty_f)}",
            ):
                if len(misconceptions) >= 2:
                    break
                if cand_k not in misconceptions:
                    misconceptions[cand_k] = (
                        "Check both the horizontal $x$-value (first) and vertical $y$-value (second) carefully."
                    )

        seed_params_safe: dict[str, Any] = {
            "target_x": float(params["target_x"]) if params.get("target_x") is not None else None,
            "target_y": float(params["target_y"]) if params.get("target_y") is not None else None,
        }
        for k, v in params.items():
            if k in seed_params_safe:
                continue
            if isinstance(v, Fraction):
                seed_params_safe[k] = _frac_to_sa_plain(v)
            elif isinstance(v, Decimal):
                seed_params_safe[k] = format_sa_number(v, max_decimals=2)
            else:
                seed_params_safe[k] = v

        sketch_task_obj = rendered.get("sketch_task")
        return build_spec_bundle(
            node_id=NODE_ID,
            cognitive_level=kp_level,
            seed=seed,
            task=task,
            params=seed_params_safe,
            prompt_sa_latex=rendered["prompt_sa"],
            canonical_expr_strings=rendered["target_list"],
            solution_steps_sa_latex=rendered["steps_sa"],
            variable_ledger=None,
            mc_options=mc_options,
            correct_option_id=correct_opt,
            worked_example=worked_example,
            misconception_diagnostics=misconceptions,
            socratic_steps=socratic_steps,
            required_ast_form=RequiredASTForm.ANY_EQUIVALENT,
            expect_integer=False,
            diagram_spec=rendered["diagram_spec"],
            response_type="sketch_with_self_check" if sketch_task_obj is not None else None,
            sketch_task=sketch_task_obj,
        )
