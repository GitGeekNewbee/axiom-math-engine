"""Shared deterministic helpers and Euclidean diagram builders for Grade 9 2D Measurement.

Supports Wave 7 (``gr9_mea_001``–``gr9_mea_005`` and ``gr9_mea_009``):
- Deterministic shuffled pool cycling (``pick_from_pool`` / ``select_cycled_slot``)
- Verified integer Pythagorean-triple pools (including shared-leg asymmetric kite pairs)
- Exact ``Decimal`` square roots, unit conversion (``mm <-> cm <-> m``), and SA CAPS
  formatting (decimal comma ``,`` / ``{,}``, space thousands separators, ``ROUND_HALF_UP``)
- Validated ``kind: "euclidean"`` diagram builders for Parallelogram, Rhombus, Kite,
  Trapezium, Side-by-Side Scaled 2D Shapes (rectangle, triangle, parallelogram, circle),
  and Composite Pythagoras Figures (back-to-back triangles, rectangle+triangle, isosceles
  altitude, shaded cut-out, ladder shift, sports field diagonal, and guy-wire mast).
"""

from __future__ import annotations

import math
import random
from collections.abc import Sequence
from decimal import ROUND_HALF_UP, Decimal
from functools import lru_cache
from typing import Any

from app.generators.base import MultipleChoiceOption

from generators.grade9._common import build_mc_options
from generators.grade9._geometry import (
    Point2D,
    build_diagram_spec,
    foot_of_perpendicular,
    make_angle,
    make_point,
    make_polygon,
    make_segment,
    transform_diagram_spec,
)
from generators.grade9._geometry_layout import build_validated_diagram
from generators.grade9._geometry_preview import _outward_seg_offset

# ---------------------------------------------------------------------------
# 1. Deterministic Shuffled Pool Cycling (Zero 5-Seed Prompt Repeats)
# ---------------------------------------------------------------------------


@lru_cache(maxsize=256)
def _shuffled_indices(node_id: str, length: int, salt: int) -> tuple[int, ...]:
    indices = list(range(length))
    random.Random(f"{node_id}:mea2d:pool:{salt}").shuffle(indices)
    return tuple(indices)


def pick_from_pool[T](
    pool: Sequence[T],
    node_id: str,
    seed: int | None,
    rng: random.Random,
    salt: int,
    occ: int = 0,
) -> T:
    """Deterministically cycle through a shuffled pool without consecutive repeats."""
    if not pool:
        raise ValueError(f"Empty parameter pool for {node_id} (salt={salt}).")
    if seed is None:
        return rng.choice(pool)
    order = _shuffled_indices(node_id, len(pool), salt)
    idx = (int(occ) + int(seed) - 1 + salt) % len(pool) if occ == 0 else (int(occ) + salt) % len(pool)
    return pool[order[idx]]


def select_cycled_slot(
    tier_slots: dict[int, list[tuple[str, str | None]]],
    cognitive_level: int,
    seed: int | None,
    rng: random.Random,
) -> tuple[str, str | None, int]:
    """Deterministically cycle across tier slots with strict per-slot occurrence counting."""
    lvl = max(1, min(4, int(cognitive_level)))
    slots = tier_slots[lvl]
    if seed is None:
        slot = rng.choice(slots)
        return slot[0], slot[1], 0
    s_idx = (int(seed) - 1) % len(slots)
    slot = slots[s_idx]
    occ = ((int(seed) - 1) // len(slots)) * slots.count(slot) + slots[:s_idx].count(slot)
    return slot[0], slot[1], occ


def find_task_by_id(spec: dict[str, Any], task_id: str, node_id: str) -> dict[str, Any]:
    """Locate a task definition inside ``spec['difficulty_ladder']`` by ``task_id``."""
    for tier in spec["difficulty_ladder"].values():
        for task in tier["tasks"]:
            if task["task_id"] == task_id:
                return task
    raise KeyError(f"Task '{task_id}' not found in {node_id} spec.json")


# ---------------------------------------------------------------------------
# 2. Verified Integer Pythagorean-Triple Pools
# ---------------------------------------------------------------------------

PYTHAGOREAN_TRIPLES_CORE: tuple[tuple[int, int, int], ...] = (
    (3, 4, 5),
    (5, 12, 13),
    (6, 8, 10),
    (8, 15, 17),
    (9, 12, 15),
    (7, 24, 25),
)

PYTHAGOREAN_TRIPLES_SCALED: tuple[tuple[int, int, int], ...] = (
    (12, 16, 20),
    (15, 20, 25),
    (10, 24, 26),
    (18, 24, 30),
    (16, 30, 34),
    (12, 35, 37),
    (20, 21, 29),
    (21, 28, 35),
)

PYTHAGOREAN_TRIPLES_ALL: tuple[tuple[int, int, int], ...] = (
    PYTHAGOREAN_TRIPLES_CORE + PYTHAGOREAN_TRIPLES_SCALED
)

# Shared-leg asymmetric kite pairs: (half_cross_leg r, upper_seg p, upper_side a, lower_seg q, lower_side b)
# Guarantees r^2 + p^2 = a^2, r^2 + q^2 = b^2, p < q, a < b (strictly asymmetric kite, never a rhombus).
SHARED_LEG_KITE_TRIPLES: tuple[tuple[int, int, int, int, int], ...] = (
    (12, 5, 13, 9, 15),
    (12, 5, 13, 16, 20),
    (15, 8, 17, 36, 39),
    (8, 6, 10, 15, 17),
    (15, 8, 17, 20, 25),
    (24, 7, 25, 10, 26),
    (24, 7, 25, 18, 30),
    (24, 10, 26, 18, 30),
    (16, 12, 20, 30, 34),
    (20, 15, 25, 21, 29),
    (12, 5, 13, 35, 37),
    (12, 9, 15, 35, 37),
)

for _a, _b, _c in PYTHAGOREAN_TRIPLES_ALL:
    assert _a * _a + _b * _b == _c * _c, f"Invalid Pythagorean triple: {(_a, _b, _c)}"
for _r, _p, _sa, _q, _sb in SHARED_LEG_KITE_TRIPLES:
    assert _r * _r + _p * _p == _sa * _sa and _r * _r + _q * _q == _sb * _sb
    assert _p < _q and _sa < _sb and (_p + _q) * _r != _sa * _sb


# ---------------------------------------------------------------------------
# 3. Exact Unit Conversions & SA CAPS Numeric Formatting (ROUND_HALF_UP Only)
# ---------------------------------------------------------------------------

_UNIT_SCALE_TO_MM: dict[str, Decimal] = {
    "mm": Decimal("1"),
    "cm": Decimal("10"),
    "m": Decimal("1000"),
}


def to_dec(value: int | float | Decimal | str) -> Decimal:
    """Convert any numeric value to an exact ``Decimal`` without float drift."""
    return value if isinstance(value, Decimal) else Decimal(str(value))


def sqrt_dec(radicand: int | float | Decimal | str) -> Decimal:
    """Return high-precision ``Decimal`` square root (keep unrounded for intermediates)."""
    d = to_dec(radicand)
    if d < 0:
        raise ValueError(f"Cannot take real square root of negative radicand {radicand!r}.")
    return d.sqrt()


def quantize_half_up(
    value: int | float | Decimal | str,
    decimals: int | None = None,
) -> Decimal:
    """Round a ``Decimal`` using SA CAPS ``ROUND_HALF_UP`` (never Python float ``round()``)."""
    d = to_dec(value)
    if decimals is None:
        return d
    if decimals <= 0:
        return d.quantize(Decimal("1"), rounding=ROUND_HALF_UP)
    return d.quantize(Decimal(10) ** (-decimals), rounding=ROUND_HALF_UP)


def convert_length(
    value: int | float | Decimal | str,
    from_unit: str,
    to_unit: str,
) -> Decimal:
    """Convert a linear length exactly between ``mm``, ``cm``, and ``m``."""
    fu = from_unit.strip().lower()
    tu = to_unit.strip().lower()
    if fu not in _UNIT_SCALE_TO_MM or tu not in _UNIT_SCALE_TO_MM:
        raise ValueError(f"Unsupported length unit conversion: {from_unit!r} -> {to_unit!r}")
    mm_val = to_dec(value) * _UNIT_SCALE_TO_MM[fu]
    return mm_val / _UNIT_SCALE_TO_MM[tu]


def format_sa_plain(
    value: int | float | Decimal | str,
    decimals: int | None = None,
    *,
    strip_trailing_zeros: bool = True,
    thousands_space: bool = False,
) -> str:
    """Format a number in South African plain text with decimal comma ``,`` (never ``.``)."""
    d = quantize_half_up(value, decimals)
    sign = "-" if d < 0 else ""
    plain = format(abs(d), "f")
    if "." in plain:
        int_part, frac_part = plain.split(".", 1)
        if strip_trailing_zeros:
            frac_part = frac_part.rstrip("0")
    else:
        int_part, frac_part = plain, ""
    if thousands_space and len(int_part) >= 4:
        int_part = f"{int(int_part):,}".replace(",", " ")
    if frac_part:
        return f"{sign}{int_part},{frac_part}"
    return f"{sign}{int_part}"


def format_sa_latex(
    value: int | float | Decimal | str,
    decimals: int | None = None,
    *,
    strip_trailing_zeros: bool = True,
    thousands_space: bool = True,
) -> str:
    """Format a number for LaTeX display with ``{,}`` decimal comma and ``\\ `` thousands spaces."""
    d = quantize_half_up(value, decimals)
    sign = "-" if d < 0 else ""
    plain = format(abs(d), "f")
    if "." in plain:
        int_part, frac_part = plain.split(".", 1)
        if strip_trailing_zeros:
            frac_part = frac_part.rstrip("0")
    else:
        int_part, frac_part = plain, ""
    if thousands_space and len(int_part) >= 4:
        int_part = f"{int(int_part):,}".replace(",", r"\ ")
    if frac_part:
        return f"{sign}{int_part}{{,}}{frac_part}"
    return f"{sign}{int_part}"


def format_sa_canonical(
    value: int | float | Decimal | str,
    decimals: int | None = None,
    *,
    strip_trailing_zeros: bool = True,
) -> str:
    """Return a clean unit-free numeric canonical answer string with SA decimal comma."""
    return format_sa_plain(
        value,
        decimals=decimals,
        strip_trailing_zeros=strip_trailing_zeros,
        thousands_space=False,
    )


def format_diagram_length(
    value: int | float | Decimal | str,
    unit: str,
    decimals: int | None = 2,
) -> str:
    """Format a length label for a ``kind: 'euclidean'`` diagram (e.g. ``'12,5 cm'``)."""
    num = format_sa_plain(value, decimals=decimals, strip_trailing_zeros=True, thousands_space=True)
    return f"{num} {unit}" if unit else num


def unit_conversion_step_latex(
    orig_val: int | float | Decimal | str,
    from_unit: str,
    conv_val: int | float | Decimal | str,
    to_unit: str,
) -> str:
    """Return a concise single-equals unit conversion step in SA LaTeX."""
    lhs = format_sa_latex(orig_val, decimals=2, strip_trailing_zeros=True)
    rhs = format_sa_latex(conv_val, decimals=2, strip_trailing_zeros=True)
    return f"${lhs}\\text{{ {from_unit}}} = {rhs}\\text{{ {to_unit}}}$"


def build_numeric_mc_options(
    correct_val: int | float | Decimal | str,
    distractor_vals: Sequence[int | float | Decimal | str],
    rng: random.Random,
    *,
    unit_latex: str = "",
    currency_prefix: bool = False,
    decimals: int | None = 2,
    strip_trailing_zeros: bool = True,
) -> tuple[list[MultipleChoiceOption], str]:
    """Build 4 unique SA-formatted numeric MCQ options with guaranteed non-collision fallbacks."""
    c_dec = quantize_half_up(correct_val, decimals)

    def _render(val: Decimal) -> str:
        num = format_sa_latex(
            val,
            decimals=decimals,
            strip_trailing_zeros=strip_trailing_zeros,
            thousands_space=True,
        )
        if currency_prefix:
            return f"\\text{{R}}{num}"
        if unit_latex:
            return f"{num}\\text{{ {unit_latex}}}" if not unit_latex.startswith("\\") else f"{num}{unit_latex}"
        return num

    correct_lbl = _render(c_dec)
    seen_labels = {correct_lbl}
    unique_distractors: list[str] = []

    for raw_d in distractor_vals:
        d_dec = quantize_half_up(raw_d, decimals)
        if d_dec <= 0:
            continue
        lbl = _render(d_dec)
        if lbl not in seen_labels:
            seen_labels.add(lbl)
            unique_distractors.append(lbl)
        if len(unique_distractors) == 3:
            break

    # Deterministic positive fallbacks if any distractor collided or was non-positive.
    fallback_deltas = (
        Decimal("2"),
        Decimal("4"),
        Decimal("6"),
        Decimal("10"),
        Decimal("12"),
        Decimal("1"),
        Decimal("8"),
    )
    for delta in fallback_deltas:
        if len(unique_distractors) >= 3:
            break
        for cand in (c_dec + delta, c_dec - delta):
            if cand <= 0:
                continue
            lbl = _render(cand)
            if lbl not in seen_labels:
                seen_labels.add(lbl)
                unique_distractors.append(lbl)
                if len(unique_distractors) == 3:
                    break

    return build_mc_options(correct_lbl, unique_distractors[:3], rng, wrap_math=True)


# ---------------------------------------------------------------------------
# 4. Safe Vertex Letter Pools (Zero Clash With Shape Unknown Variables)
# ---------------------------------------------------------------------------

# Parallelogram prompts may mention b, h, s, x -> exclude B, H, S, X
PARALLELOGRAM_VERTEX_SETS: tuple[tuple[str, str, str, str, str], ...] = (
    ("P", "Q", "R", "T", "N"),
    ("D", "E", "F", "G", "N"),
    ("K", "L", "M", "N", "E"),
    ("U", "V", "W", "Z", "T"),
    ("E", "F", "G", "J", "N"),
)

# Rhombus prompts may mention d_1, d_2, s, b, h, x -> exclude D, S, B, H, X
RHOMBUS_VERTEX_SETS: tuple[tuple[str, str, str, str, str], ...] = (
    ("K", "L", "M", "N", "O"),
    ("P", "Q", "R", "T", "O"),
    ("E", "F", "G", "J", "O"),
    ("U", "V", "W", "Z", "O"),
    ("J", "K", "M", "N", "O"),
)

# Kite prompts may mention d_1, d_2, a, b, p, q, x -> exclude A, B, D, P, Q, X
KITE_VERTEX_SETS: tuple[tuple[str, str, str, str, str], ...] = (
    ("K", "L", "M", "N", "O"),
    ("E", "F", "G", "H", "O"),
    ("R", "S", "T", "U", "O"),
    ("J", "V", "W", "Z", "O"),
    ("F", "G", "H", "K", "O"),
)

# Trapezium prompts may mention a, b, h, s, x -> exclude A, B, H, S, X
TRAPEZIUM_VERTEX_SETS: tuple[tuple[str, str, str, str, str], ...] = (
    ("P", "Q", "R", "T", "N"),
    ("K", "L", "M", "N", "E"),
    ("D", "E", "F", "G", "N"),
    ("U", "V", "W", "Z", "N"),
    ("E", "F", "G", "J", "N"),
)


# ---------------------------------------------------------------------------
# 5. Validated kind="euclidean" Diagram Builders (Mobile-Safe 420x260)
# ---------------------------------------------------------------------------


def build_parallelogram_diagram(
    *,
    seed: int,
    vertices: tuple[str, str, str, str] = ("P", "Q", "R", "T"),
    altitude_mode: str = "internal",
    base_label: str | None = None,
    height_label: str | None = None,
    slant_label: str | None = None,
    top_label: str | None = None,
    second_height_label: str | None = None,
    base_leg_label: str | None = None,
    allow_flip_x: bool = True,
    alt_text: str | None = None,
) -> dict[str, Any]:
    """Build a validated Euclidean diagram of a parallelogram with perpendicular altitude.

    ``altitude_mode``:
    - ``"internal"``: dashed perpendicular altitude from top-left vertex ``v3`` to bottom base ``v0-v1``.
    - ``"external"``: dashed base extension right of ``v1`` and external dashed altitude from ``v2``.
    - ``"dual"``: two dashed internal/external perpendicular altitudes (``b1*h1 = b2*h2``).
    """
    v0, v1, v2, v3 = vertices

    def _candidate(s: int, attempt: int) -> dict[str, Any]:
        rng = random.Random(s * 1009 + attempt * 97 + 11)
        flip_x = allow_flip_x and bool((s + attempt) % 2 == 1) and altitude_mode != "dual"

        if altitude_mode == "external":
            base_px = rng.uniform(120.0, 134.0)
            height_px = rng.uniform(112.0, 124.0)
            shear_px = rng.uniform(66.0, 78.0)
            p0: Point2D = (68.0, 206.0)
            p1: Point2D = (p0[0] + base_px, p0[1])
            p3: Point2D = (p0[0] + shear_px, p0[1] - height_px)
            p2: Point2D = (p1[0] + shear_px, p1[1] - height_px)
            foot_pt: Point2D = (p2[0], p1[1])
            cent: Point2D = ((p0[0] + p2[0]) / 2.0, (p0[1] + p2[1]) / 2.0)

            points = {
                v0: make_point(*p0, v0, show_dot=True),
                v1: make_point(*p1, v1, show_dot=True),
                v2: make_point(*p2, v2, show_dot=True),
                v3: make_point(*p3, v3, show_dot=True),
                "F1": make_point(*foot_pt, "", show_dot=False),
            }
            segments = [
                make_segment(
                    v0,
                    v1,
                    parallel_marks=1,
                    label=base_label,
                    label_offset=_outward_seg_offset(p0, p1, cent, 18.0) if base_label else None,
                    seg_id="seg_base",
                ),
                make_segment(
                    v1,
                    v2,
                    parallel_marks=2,
                    label=slant_label,
                    label_offset=_outward_seg_offset(p1, p2, cent, 18.0) if slant_label else None,
                    seg_id="seg_slant_right",
                ),
                make_segment(
                    v3,
                    v2,
                    parallel_marks=1,
                    label=top_label,
                    label_offset=_outward_seg_offset(p3, p2, cent, 18.0) if top_label else None,
                    seg_id="seg_top",
                ),
                make_segment(
                    v0,
                    v3,
                    parallel_marks=2,
                    seg_id="seg_slant_left",
                ),
                make_segment(
                    v1,
                    "F1",
                    style="dashed",
                    label=base_leg_label,
                    label_offset=(0.0, 16.0) if base_leg_label else None,
                    seg_id="seg_ext_base",
                ),
                make_segment(
                    v2,
                    "F1",
                    style="dashed",
                    label=height_label,
                    label_offset=(24.0, 0.0) if height_label else None,
                    seg_id="seg_altitude",
                ),
            ]
            angles = [
                make_angle("F1", v2, v1, kind="right", radius=12.0, angle_id="ang_right"),
            ]
        elif altitude_mode == "dual":
            # Generous base and slant with two clean perpendicular altitudes from v3 (top-left).
            base_px = rng.uniform(168.0, 182.0)
            height_px = rng.uniform(104.0, 114.0)
            shear_px = rng.uniform(46.0, 56.0)
            p0 = (70.0, 206.0)
            p1 = (p0[0] + base_px, p0[1])
            p3 = (p0[0] + shear_px, p0[1] - height_px)
            p2 = (p1[0] + shear_px, p1[1] - height_px)
            foot1: Point2D = (p3[0], p0[1])
            foot2: Point2D = foot_of_perpendicular(p3, p1, p2)
            cent = ((p0[0] + p2[0]) / 2.0, (p0[1] + p2[1]) / 2.0)

            points = {
                v0: make_point(*p0, v0, show_dot=True),
                v1: make_point(*p1, v1, show_dot=True),
                v2: make_point(*p2, v2, show_dot=True),
                v3: make_point(*p3, v3, show_dot=True),
                "F1": make_point(*foot1, "", show_dot=False),
                "F2": make_point(*foot2, "", show_dot=False),
            }
            segments = [
                make_segment(
                    v0,
                    v1,
                    parallel_marks=1,
                    label=base_label,
                    label_offset=_outward_seg_offset(p0, p1, cent, 18.0) if base_label else None,
                    seg_id="seg_base",
                ),
                make_segment(
                    v1,
                    v2,
                    parallel_marks=2,
                    label=slant_label,
                    label_offset=_outward_seg_offset(p1, p2, cent, 20.0) if slant_label else None,
                    seg_id="seg_slant_right",
                ),
                make_segment(
                    v3,
                    v2,
                    parallel_marks=1,
                    label=top_label,
                    label_offset=_outward_seg_offset(p3, p2, cent, 18.0) if top_label else None,
                    seg_id="seg_top",
                ),
                make_segment(
                    v0,
                    v3,
                    parallel_marks=2,
                    seg_id="seg_slant_left",
                ),
                make_segment(
                    v3,
                    "F1",
                    style="dashed",
                    label=height_label,
                    label_halo=True,
                    seg_id="seg_altitude",
                ),
                make_segment(
                    v3,
                    "F2",
                    style="dashed",
                    label=second_height_label,
                    label_halo=True,
                    seg_id="seg_altitude_2",
                ),
            ]
            angles = [
                make_angle("F1", v3, v1, kind="right", radius=11.0, angle_id="ang_right"),
                make_angle("F2", v3, v1, kind="right", radius=11.0, angle_id="ang_right_2"),
            ]
        else:  # internal
            base_px = rng.uniform(168.0, 186.0)
            height_px = rng.uniform(100.0, 114.0)
            shear_px = rng.uniform(50.0, 64.0)
            p0 = (70.0, 202.0)
            p1 = (p0[0] + base_px, p0[1])
            p3 = (p0[0] + shear_px, p0[1] - height_px)
            p2 = (p1[0] + shear_px, p1[1] - height_px)
            foot_pt = (p3[0], p0[1])
            cent = ((p0[0] + p2[0]) / 2.0, (p0[1] + p2[1]) / 2.0)

            points = {
                v0: make_point(*p0, v0, show_dot=True),
                v1: make_point(*p1, v1, show_dot=True),
                v2: make_point(*p2, v2, show_dot=True),
                v3: make_point(*p3, v3, show_dot=True),
                "F1": make_point(*foot_pt, "", show_dot=False),
            }
            # If base_leg_label is shown (e.g. Pythagoras foot leg v0-F1), split visual label on top side
            # so bottom v0-F1 and full base v3-v2 never collide!
            eff_bottom_lbl = None if base_leg_label else base_label
            eff_top_lbl = base_label if base_leg_label and not top_label else top_label
            segments = [
                make_segment(
                    v0,
                    v1,
                    parallel_marks=1,
                    label=eff_bottom_lbl,
                    label_offset=_outward_seg_offset(p0, p1, cent, 18.0) if eff_bottom_lbl else None,
                    seg_id="seg_base",
                ),
                make_segment(
                    v1,
                    v2,
                    parallel_marks=2,
                    label=slant_label if not base_leg_label else None,
                    label_offset=_outward_seg_offset(p1, p2, cent, 18.0)
                    if (slant_label and not base_leg_label)
                    else None,
                    seg_id="seg_slant_right",
                ),
                make_segment(
                    v3,
                    v2,
                    parallel_marks=1,
                    label=eff_top_lbl,
                    label_offset=_outward_seg_offset(p3, p2, cent, 18.0) if eff_top_lbl else None,
                    seg_id="seg_top",
                ),
                make_segment(
                    v0,
                    v3,
                    parallel_marks=2,
                    label=slant_label if base_leg_label else None,
                    label_offset=_outward_seg_offset(p0, p3, cent, 18.0)
                    if (slant_label and base_leg_label)
                    else None,
                    seg_id="seg_slant_left",
                ),
                make_segment(
                    v3,
                    "F1",
                    style="dashed",
                    label=height_label,
                    label_halo=True,
                    seg_id="seg_altitude",
                ),
            ]
            if base_leg_label:
                segments.append(
                    make_segment(
                        v0,
                        "F1",
                        style="solid",
                        label=base_leg_label,
                        label_offset=(0.0, 18.0),
                        seg_id="seg_base_leg",
                    )
                )
            angles = [
                make_angle("F1", v3, v1, kind="right", radius=12.0, angle_id="ang_right"),
            ]

        polygons = [make_polygon([v0, v1, v2, v3], fill="rgba(59, 130, 246, 0.08)")]
        desc = alt_text or (
            f"Parallelogram {v0}{v1}{v2}{v3} with parallel sides marked and a dashed "
            f"perpendicular altitude showing a 90 degree right-angle marker."
        )
        raw = build_diagram_spec(
            alt_text=desc,
            points=points,
            segments=segments,
            polygons=polygons,
            angles=angles,
        )
        return transform_diagram_spec(raw, rotation_deg=0.0, flip_x=flip_x, flip_y=False, margin=20.0)

    return build_validated_diagram(seed, _candidate, strict_audit=True)


def build_rhombus_diagram(
    *,
    seed: int,
    vertices: tuple[str, str, str, str, str] = ("K", "L", "M", "N", "O"),
    mode: str = "diagonals",
    half_d1_label: str | None = None,
    half_d2_label: str | None = None,
    side_label: str | None = None,
    height_label: str | None = None,
    show_centre_label: bool = True,
    alt_text: str | None = None,
) -> dict[str, Any]:
    """Build a validated Euclidean diagram of a rhombus.

    ``mode``:
    - ``"diagonals"``: diamond orientation with dashed perpendicular diagonals, right-angle
      centre marker at ``O``, four equal-side ticks, and optional ``labelHalo`` half-diagonal labels.
    - ``"base_height"``: horizontal-base rhombus with four equal-side ticks, parallel arrows,
      and an internal dashed perpendicular altitude.
    """
    v0, v1, v2, v3, o_id = vertices

    def _candidate(s: int, attempt: int) -> dict[str, Any]:
        rng = random.Random(s * 1009 + attempt * 97 + 23)
        if mode == "base_height":
            side_px = rng.uniform(132.0, 144.0)
            tilt_deg = rng.uniform(58.0, 68.0)
            tilt_rad = math.radians(tilt_deg)
            p0: Point2D = (84.0, 204.0)
            p1: Point2D = (p0[0] + side_px, p0[1])
            dx = side_px * math.cos(tilt_rad)
            dy = side_px * math.sin(tilt_rad)
            p3: Point2D = (p0[0] + dx, p0[1] - dy)
            p2: Point2D = (p1[0] + dx, p1[1] - dy)
            foot_pt: Point2D = (p3[0], p0[1])
            cent: Point2D = ((p0[0] + p2[0]) / 2.0, (p0[1] + p2[1]) / 2.0)

            points = {
                v0: make_point(*p0, v0, show_dot=True),
                v1: make_point(*p1, v1, show_dot=True),
                v2: make_point(*p2, v2, show_dot=True),
                v3: make_point(*p3, v3, show_dot=True),
                "F1": make_point(*foot_pt, "", show_dot=False),
            }
            segments = [
                make_segment(
                    v0,
                    v1,
                    parallel_marks=1,
                    tick_marks=1,
                    label=side_label,
                    label_offset=_outward_seg_offset(p0, p1, cent, 18.0) if side_label else None,
                    seg_id="seg_base",
                ),
                make_segment(v1, v2, tick_marks=1, seg_id="seg_side_right"),
                make_segment(v3, v2, parallel_marks=1, tick_marks=1, seg_id="seg_top"),
                make_segment(v0, v3, tick_marks=1, seg_id="seg_side_left"),
                make_segment(
                    v3,
                    "F1",
                    style="dashed",
                    label=height_label,
                    label_halo=True,
                    seg_id="seg_altitude",
                ),
            ]
            polygons = [make_polygon([v0, v1, v2, v3], fill="rgba(16, 185, 129, 0.08)")]
            angles = [
                make_angle("F1", v3, v1, kind="right", radius=12.0, angle_id="ang_right"),
            ]
            desc = alt_text or (
                f"Rhombus {v0}{v1}{v2}{v3} with four equal sides and a dashed perpendicular "
                f"height meeting the base at a 90 degree right angle."
            )
            raw = build_diagram_spec(
                alt_text=desc, points=points, segments=segments, polygons=polygons, angles=angles
            )
            flip_x = bool((s + attempt) % 2 == 1)
            return transform_diagram_spec(raw, rotation_deg=0.0, flip_x=flip_x, flip_y=False, margin=20.0)

        # mode == "diagonals"
        cx, cy = 210.0, 130.0
        rx = rng.uniform(118.0, 132.0)
        ry = rng.uniform(76.0, 88.0)
        p0 = (cx, cy - ry)  # top
        p1 = (cx + rx, cy)  # right
        p2 = (cx, cy + ry)  # bottom
        p3 = (cx - rx, cy)  # left
        po = (cx, cy)
        cent = po

        points = {
            v0: make_point(*p0, v0, show_dot=True),
            v1: make_point(*p1, v1, show_dot=True),
            v2: make_point(*p2, v2, show_dot=True),
            v3: make_point(*p3, v3, show_dot=True),
            o_id: make_point(
                *po,
                o_id if show_centre_label else "",
                dx=-14.0,
                dy=14.0,
                show_dot=True,
            ),
        }
        segments = [
            make_segment(
                v0,
                v1,
                tick_marks=1,
                label=side_label,
                label_offset=_outward_seg_offset(p0, p1, cent, 18.0) if side_label else None,
                seg_id="seg_side_tr",
            ),
            make_segment(v1, v2, tick_marks=1, seg_id="seg_side_br"),
            make_segment(v2, v3, tick_marks=1, seg_id="seg_side_bl"),
            make_segment(v3, v0, tick_marks=1, seg_id="seg_side_tl"),
            make_segment(
                v0,
                o_id,
                style="dashed",
                label=half_d1_label,
                label_halo=True,
                seg_id="seg_diag_top",
            ),
            make_segment(o_id, v2, style="dashed", seg_id="seg_diag_bot"),
            make_segment(
                o_id,
                v1,
                style="dashed",
                label=half_d2_label,
                label_halo=True,
                seg_id="seg_diag_right",
            ),
            make_segment(v3, o_id, style="dashed", seg_id="seg_diag_left"),
        ]
        polygons = [make_polygon([v0, v1, v2, v3], fill="rgba(16, 185, 129, 0.08)")]
        angles = [
            make_angle(o_id, v0, v1, kind="right", radius=11.0, angle_id="ang_centre_right"),
        ]
        desc = alt_text or (
            f"Rhombus {v0}{v1}{v2}{v3} with four equal sides marked and dashed perpendicular "
            f"diagonals meeting at 90 degrees at centre {o_id}."
        )
        raw = build_diagram_spec(
            alt_text=desc, points=points, segments=segments, polygons=polygons, angles=angles
        )
        return transform_diagram_spec(raw, rotation_deg=0.0, flip_x=False, flip_y=False, margin=20.0)

    return build_validated_diagram(seed, _candidate, strict_audit=True)


def build_kite_diagram(
    *,
    seed: int,
    vertices: tuple[str, str, str, str, str] = ("K", "L", "M", "N", "O"),
    upper_main_label: str | None = None,
    lower_main_label: str | None = None,
    half_cross_label: str | None = None,
    upper_side_label: str | None = None,
    lower_side_label: str | None = None,
    orientation: str = "horizontal",
    alt_text: str | None = None,
) -> dict[str, Any]:
    """Build a validated Euclidean diagram of an asymmetric kite with perpendicular diagonals.

    Uses horizontal main-axis orientation by default (wide 420x260 aspect ratio fits long
    main-diagonal segments generously with zero label crowding on 360 px mobile screens)
    or vertical orientation when ``orientation="vertical"``.
    """
    v0, v1, v2, v3, o_id = vertices

    def _candidate(s: int, attempt: int) -> dict[str, Any]:
        rng = random.Random(s * 1009 + attempt * 97 + 37)
        # Build canonical kite with v0=short apex, v2=long apex, v1/v3=symmetric side vertices.
        # Canonical coordinates along x-axis (v0 left, v2 right) give generous horizontal room!
        ox, oy = 175.0, 130.0
        p_len = rng.uniform(70.0, 80.0)
        q_len = rng.uniform(138.0, 152.0)
        r_len = rng.uniform(76.0, 86.0)

        p0: Point2D = (ox - p_len, oy)  # short apex
        p1: Point2D = (ox, oy - r_len)  # upper side vertex
        p2: Point2D = (ox + q_len, oy)  # long apex
        p3: Point2D = (ox, oy + r_len)  # lower side vertex
        po: Point2D = (ox, oy)
        cent: Point2D = ((p0[0] + p2[0]) / 2.0, oy)

        points = {
            v0: make_point(*p0, v0, show_dot=True),
            v1: make_point(*p1, v1, show_dot=True),
            v2: make_point(*p2, v2, show_dot=True),
            v3: make_point(*p3, v3, show_dot=True),
            o_id: make_point(*po, o_id, show_dot=True),
        }
        segments = [
            make_segment(
                v0,
                v1,
                tick_marks=1,
                label=upper_side_label,
                label_offset=_outward_seg_offset(p0, p1, cent, 18.0) if upper_side_label else None,
                seg_id="seg_short_top",
            ),
            make_segment(v0, v3, tick_marks=1, seg_id="seg_short_bot"),
            make_segment(
                v1,
                v2,
                tick_marks=2,
                label=lower_side_label,
                label_offset=_outward_seg_offset(p1, p2, cent, 18.0) if lower_side_label else None,
                seg_id="seg_long_top",
            ),
            make_segment(v3, v2, tick_marks=2, seg_id="seg_long_bot"),
            make_segment(
                v0,
                o_id,
                style="dashed",
                label=upper_main_label,
                label_halo=True,
                seg_id="seg_main_short",
            ),
            make_segment(
                o_id,
                v2,
                style="dashed",
                label=lower_main_label,
                label_halo=True,
                seg_id="seg_main_long",
            ),
            make_segment(
                o_id,
                v1,
                style="dashed",
                label=half_cross_label,
                label_halo=True,
                seg_id="seg_cross_top",
            ),
            make_segment(o_id, v3, style="dashed", seg_id="seg_cross_bot"),
        ]
        polygons = [make_polygon([v0, v1, v2, v3], fill="rgba(168, 85, 247, 0.08)")]
        angles = [
            make_angle(o_id, v1, v2, kind="right", radius=11.0, angle_id="ang_centre_right"),
        ]
        desc = alt_text or (
            f"Kite {v0}{v1}{v2}{v3} with two pairs of equal adjacent sides marked and dashed "
            f"perpendicular diagonals intersecting at 90 degrees at {o_id}."
        )
        raw = build_diagram_spec(
            alt_text=desc, points=points, segments=segments, polygons=polygons, angles=angles
        )
        rot = 90.0 if orientation == "vertical" else 0.0
        flip_x = (orientation == "horizontal") and bool((s + attempt) % 2 == 1)
        return transform_diagram_spec(raw, rotation_deg=rot, flip_x=flip_x, flip_y=False, margin=18.0)

    return build_validated_diagram(seed, _candidate, strict_audit=True)


def build_trapezium_diagram(
    *,
    seed: int,
    vertices: tuple[str, str, str, str] = ("P", "Q", "R", "T"),
    orientation: str = "horizontal",
    shape_variant: str = "general",
    top_label: str | None = None,
    bottom_label: str | None = None,
    height_label: str | None = None,
    left_slant_label: str | None = None,
    right_slant_label: str | None = None,
    show_right_drop_altitude: bool = False,
    alt_text: str | None = None,
) -> dict[str, Any]:
    """Build a validated Euclidean diagram of a trapezium in horizontal or vertical orientation.

    ``shape_variant``: ``"general"``, ``"isosceles"``, or ``"right_angled"``.
    ``orientation``: ``"horizontal"`` (parallel sides horizontal) or ``"vertical"``
    (rotated 90°/270° so parallel sides are vertical, testing parallel-arrow reading).
    """
    v0, v1, v2, v3 = vertices

    def _candidate(s: int, attempt: int) -> dict[str, Any]:
        rng = random.Random(s * 1009 + attempt * 97 + 53)
        if orientation == "vertical":
            # Slightly narrower base/height so 90° rotation fits 420x260 comfortably.
            bot_px = rng.uniform(148.0, 162.0)
            top_px = rng.uniform(86.0, 98.0)
            h_px = rng.uniform(108.0, 122.0)
        else:
            bot_px = rng.uniform(198.0, 214.0)
            top_px = rng.uniform(110.0, 124.0)
            h_px = rng.uniform(100.0, 112.0)

        p0: Point2D = (68.0, 204.0)
        p1: Point2D = (p0[0] + bot_px, p0[1])

        if shape_variant == "right_angled":
            p3: Point2D = (p0[0], p0[1] - h_px)
            p2: Point2D = (p0[0] + top_px, p0[1] - h_px)
        elif shape_variant == "isosceles":
            inset = (bot_px - top_px) / 2.0
            p3 = (p0[0] + inset, p0[1] - h_px)
            p2 = (p1[0] - inset, p0[1] - h_px)
        else:
            inset_l = (bot_px - top_px) * 0.38
            p3 = (p0[0] + inset_l, p0[1] - h_px)
            p2 = (p3[0] + top_px, p0[1] - h_px)

        cent: Point2D = ((p0[0] + p1[0] + p2[0] + p3[0]) / 4.0, (p0[1] + p2[1]) / 2.0)
        points: dict[str, dict[str, Any]] = {
            v0: make_point(*p0, v0, show_dot=True),
            v1: make_point(*p1, v1, show_dot=True),
            v2: make_point(*p2, v2, show_dot=True),
            v3: make_point(*p3, v3, show_dot=True),
        }

        iso_ticks = 1 if shape_variant == "isosceles" else 0
        # For right_angled trapezium without right-drop altitude, left side IS the perpendicular height.
        eff_left_lbl = (
            height_label
            if (shape_variant == "right_angled" and not show_right_drop_altitude and left_slant_label is None)
            else left_slant_label
        )
        segments: list[dict[str, Any]] = [
            make_segment(
                v0,
                v1,
                parallel_marks=1,
                label=bottom_label,
                label_offset=_outward_seg_offset(p0, p1, cent, 18.0) if bottom_label else None,
                seg_id="seg_par_bottom",
            ),
            make_segment(
                v3,
                v2,
                parallel_marks=1,
                label=top_label,
                label_offset=_outward_seg_offset(p3, p2, cent, 18.0) if top_label else None,
                seg_id="seg_par_top",
            ),
            make_segment(
                v0,
                v3,
                tick_marks=iso_ticks,
                label=eff_left_lbl,
                label_offset=_outward_seg_offset(p0, p3, cent, 18.0) if eff_left_lbl else None,
                seg_id="seg_left",
            ),
            make_segment(
                v1,
                v2,
                tick_marks=iso_ticks,
                label=right_slant_label,
                label_offset=_outward_seg_offset(p1, p2, cent, 18.0) if right_slant_label else None,
                seg_id="seg_right",
            ),
        ]

        angles: list[dict[str, Any]] = []
        if shape_variant == "right_angled":
            angles.append(make_angle(v0, v3, v1, kind="right", radius=12.0, angle_id="ang_right_left"))
            if show_right_drop_altitude:
                foot_r: Point2D = (p2[0], p0[1])
                points["F1"] = make_point(*foot_r, "", show_dot=False)
                segments.append(
                    make_segment(
                        v2,
                        "F1",
                        style="dashed",
                        label=height_label,
                        label_halo=True,
                        seg_id="seg_altitude",
                    )
                )
                angles.append(make_angle("F1", v2, v1, kind="right", radius=11.0, angle_id="ang_right_drop"))
        else:
            foot_l: Point2D = (p3[0], p0[1])
            points["F1"] = make_point(*foot_l, "", show_dot=False)
            segments.append(
                make_segment(
                    v3,
                    "F1",
                    style="dashed",
                    label=height_label,
                    label_halo=True,
                    seg_id="seg_altitude",
                )
            )
            angles.append(make_angle("F1", v3, v1, kind="right", radius=12.0, angle_id="ang_right"))

        polygons = [make_polygon([v0, v1, v2, v3], fill="rgba(245, 158, 11, 0.08)")]
        orient_word = "rotated with vertical parallel sides" if orientation == "vertical" else "with horizontal parallel sides"
        desc = alt_text or (
            f"Trapezium {v0}{v1}{v2}{v3} ({shape_variant}, {orient_word}) showing parallel arrows "
            f"and a 90 degree perpendicular height marker."
        )
        raw = build_diagram_spec(
            alt_text=desc, points=points, segments=segments, polygons=polygons, angles=angles
        )
        if orientation == "vertical":
            rot = 90.0 if (s + attempt) % 2 == 0 else 270.0
            return transform_diagram_spec(raw, rotation_deg=rot, flip_x=False, flip_y=False, margin=18.0)
        flip_x = bool((s + attempt) % 2 == 1) and shape_variant == "general"
        return transform_diagram_spec(raw, rotation_deg=0.0, flip_x=flip_x, flip_y=False, margin=18.0)

    return build_validated_diagram(seed, _candidate, strict_audit=True)


# ---------------------------------------------------------------------------
# 6. Wave 7B Diagram Builders: Scaled 2D Pairs & Composite Pythagoras Figures
# ---------------------------------------------------------------------------


COMPOSITE_VERTEX_SETS: tuple[tuple[str, str, str, str, str], ...] = (
    ("P", "Q", "R", "T", "U"),
    ("D", "E", "F", "G", "H"),
    ("K", "L", "M", "N", "V"),
    ("A", "B", "C", "D", "E"),
    ("J", "K", "M", "N", "W"),
)


def build_scaled_pair_diagram(
    *,
    seed: int,
    shape: str = "rectangle",
    orig_dim1_label: str | None = None,
    orig_dim2_label: str | None = None,
    new_dim1_label: str | None = None,
    new_dim2_label: str | None = None,
    orig_caption: str = "Original",
    new_caption: str = "Scaled",
    is_reduction: bool = False,
    alt_text: str | None = None,
) -> dict[str, Any]:
    """Build a validated side-by-side Original -> Scaled Euclidean diagram (420x260).

    ``shape``: ``"rectangle"``, ``"triangle"``, ``"parallelogram"``, or ``"circle"``.
    Uses only canonical ``kind: "euclidean"`` v1.0 primitives (polygons, segments,
    right-angle markers, ``dots`` for circles, and ``captions``).
    """

    def _candidate(s: int, attempt: int) -> dict[str, Any]:
        del s, attempt  # Deterministic clean side-by-side layout
        # Left zone: x in [28, 178], arrow in [186, 224], right zone: x in [234, 392]
        # Visual size contrast: enlarged right > left; reduced right < left.
        if shape == "circle":
            r_left = 54.0 if is_reduction else 38.0
            r_right = 38.0 if is_reduction else 56.0
            cx_l, cy_l = 104.0, 126.0
            cx_r, cy_r = 312.0, 126.0
            p_ol: Point2D = (cx_l, cy_l)
            p_rl: Point2D = (cx_l + r_left, cy_l)
            p_or: Point2D = (cx_r, cy_r)
            p_rr: Point2D = (cx_r + r_right, cy_r)

            points: dict[str, dict[str, Any]] = {
                "O1": make_point(*p_ol, "O", dx=-14.0, dy=14.0, show_dot=True),
                "R1": make_point(*p_rl, "", show_dot=False),
                "O2": make_point(*p_or, "O'", dx=-16.0, dy=14.0, show_dot=True),
                "R2": make_point(*p_rr, "", show_dot=False),
                "AR1": make_point(184.0, 126.0, "", show_dot=False),
                "AR2": make_point(222.0, 126.0, "", show_dot=False),
            }
            segments = [
                make_segment(
                    "O1",
                    "R1",
                    style="solid",
                    label=orig_dim1_label,
                    label_offset=(8.0, -18.0) if orig_dim1_label else None,
                    label_halo=True,
                    seg_id="seg_orig_r",
                ),
                make_segment(
                    "O2",
                    "R2",
                    style="solid",
                    label=new_dim1_label,
                    label_offset=(8.0, -18.0) if new_dim1_label else None,
                    label_halo=True,
                    seg_id="seg_new_r",
                ),
                make_segment("AR1", "AR2", style="solid", arrows="end", seg_id="seg_arrow"),
            ]
            dots = [
                {
                    "x": cx_l,
                    "y": cy_l,
                    "r": r_left,
                    "fill": "rgba(59, 130, 246, 0.10)",
                    "stroke": "#1d4ed8",
                },
                {
                    "x": cx_r,
                    "y": cy_r,
                    "r": r_right,
                    "fill": "rgba(16, 185, 129, 0.12)",
                    "stroke": "#047857",
                },
            ]
            captions = [
                {"x": cx_l, "y": 222.0, "text": orig_caption},
                {"x": cx_r, "y": 222.0, "text": new_caption},
            ]
            desc = alt_text or (
                f"Side-by-side circles showing {orig_caption} circle transformed into "
                f"{new_caption} circle with radius labelled."
            )
            spec = build_diagram_spec(
                alt_text=desc,
                points=points,
                segments=segments,
                polygons=[],
                angles=[],
                not_to_scale=True,
            )
            spec["dots"] = dots
            spec["captions"] = captions
            return spec

        if shape == "triangle":
            w_l, h_l = (92.0, 88.0) if is_reduction else (70.0, 64.0)
            w_r, h_r = (74.0, 66.0) if is_reduction else (102.0, 96.0)
            y_bot = 186.0
            x_l0 = 84.0 if is_reduction else 88.0
            x_r0 = 290.0 if is_reduction else 280.0

            a1: Point2D = (x_l0, y_bot)
            b1: Point2D = (x_l0 + w_l, y_bot)
            c1: Point2D = (x_l0, y_bot - h_l)

            a2: Point2D = (x_r0, y_bot)
            b2: Point2D = (x_r0 + w_r, y_bot)
            c2: Point2D = (x_r0, y_bot - h_r)

            points = {
                "A1": make_point(*a1, "", show_dot=False),
                "B1": make_point(*b1, "", show_dot=False),
                "C1": make_point(*c1, "", show_dot=False),
                "A2": make_point(*a2, "", show_dot=False),
                "B2": make_point(*b2, "", show_dot=False),
                "C2": make_point(*c2, "", show_dot=False),
                "AR1": make_point(186.0, 146.0, "", show_dot=False),
                "AR2": make_point(212.0, 146.0, "", show_dot=False),
            }
            segments = [
                make_segment(
                    "A1",
                    "B1",
                    label=orig_dim1_label,
                    label_offset=(0.0, 16.0) if orig_dim1_label else None,
                    seg_id="seg_orig_base",
                ),
                make_segment(
                    "A1",
                    "C1",
                    label=orig_dim2_label,
                    label_offset=(-34.0, 0.0) if orig_dim2_label else None,
                    seg_id="seg_orig_height",
                ),
                make_segment("B1", "C1", seg_id="seg_orig_hyp"),
                make_segment(
                    "A2",
                    "B2",
                    label=new_dim1_label,
                    label_offset=(0.0, 16.0) if new_dim1_label else None,
                    seg_id="seg_new_base",
                ),
                make_segment(
                    "A2",
                    "C2",
                    label=new_dim2_label,
                    label_offset=(-34.0, 0.0) if new_dim2_label else None,
                    seg_id="seg_new_height",
                ),
                make_segment("B2", "C2", seg_id="seg_new_hyp"),
                make_segment("AR1", "AR2", arrows="end", seg_id="seg_arrow"),
            ]
            polygons = [
                make_polygon(["A1", "B1", "C1"], fill="rgba(59, 130, 246, 0.10)"),
                make_polygon(["A2", "B2", "C2"], fill="rgba(16, 185, 129, 0.10)"),
            ]
            angles = [
                make_angle("A1", "C1", "B1", kind="right", radius=10.0, angle_id="ang_r1"),
                make_angle("A2", "C2", "B2", kind="right", radius=10.0, angle_id="ang_r2"),
            ]
            captions = [
                {"x": x_l0 + w_l / 2.0, "y": 232.0, "text": orig_caption},
                {"x": x_r0 + w_r / 2.0, "y": 232.0, "text": new_caption},
            ]
            desc = alt_text or (
                f"Side-by-side right-angled triangles comparing {orig_caption} and {new_caption} dimensions."
            )
            spec = build_diagram_spec(
                alt_text=desc,
                points=points,
                segments=segments,
                polygons=polygons,
                angles=angles,
                not_to_scale=True,
            )
            spec["captions"] = captions
            return spec

        if shape == "parallelogram":
            w_l, h_l, sh_l = (96.0, 82.0, 24.0) if is_reduction else (76.0, 62.0, 20.0)
            w_r, h_r, sh_r = (74.0, 62.0, 20.0) if is_reduction else (110.0, 92.0, 26.0)
            y_bot = 184.0
            x_l0 = 36.0 if is_reduction else 50.0
            x_r0 = 252.0 if is_reduction else 234.0

            p0: Point2D = (x_l0, y_bot)
            p1: Point2D = (x_l0 + w_l, y_bot)
            p3: Point2D = (x_l0 + sh_l, y_bot - h_l)
            p2: Point2D = (p1[0] + sh_l, y_bot - h_l)
            f1: Point2D = (p3[0], y_bot)

            q0: Point2D = (x_r0, y_bot)
            q1: Point2D = (x_r0 + w_r, y_bot)
            q3: Point2D = (x_r0 + sh_r, y_bot - h_r)
            q2: Point2D = (q1[0] + sh_r, y_bot - h_r)
            f2: Point2D = (q3[0], y_bot)

            points = {
                "P0": make_point(*p0, "", show_dot=False),
                "P1": make_point(*p1, "", show_dot=False),
                "P2": make_point(*p2, "", show_dot=False),
                "P3": make_point(*p3, "", show_dot=False),
                "F1": make_point(*f1, "", show_dot=False),
                "Q0": make_point(*q0, "", show_dot=False),
                "Q1": make_point(*q1, "", show_dot=False),
                "Q2": make_point(*q2, "", show_dot=False),
                "Q3": make_point(*q3, "", show_dot=False),
                "F2": make_point(*f2, "", show_dot=False),
                "AR1": make_point(178.0, 140.0, "", show_dot=False),
                "AR2": make_point(212.0, 140.0, "", show_dot=False),
            }
            segments = [
                make_segment(
                    "P0",
                    "P1",
                    parallel_marks=1,
                    label=orig_dim1_label,
                    label_offset=(0.0, 16.0) if orig_dim1_label else None,
                    seg_id="seg_orig_base",
                ),
                make_segment("P1", "P2", parallel_marks=2, seg_id="seg_orig_sr"),
                make_segment("P3", "P2", parallel_marks=1, seg_id="seg_orig_top"),
                make_segment("P0", "P3", parallel_marks=2, seg_id="seg_orig_sl"),
                make_segment(
                    "P3",
                    "F1",
                    style="dashed",
                    label=orig_dim2_label,
                    label_offset=(34.0, 0.0) if orig_dim2_label else None,
                    label_halo=True,
                    seg_id="seg_orig_height",
                ),
                make_segment(
                    "Q0",
                    "Q1",
                    parallel_marks=1,
                    label=new_dim1_label,
                    label_offset=(0.0, 16.0) if new_dim1_label else None,
                    seg_id="seg_new_base",
                ),
                make_segment("Q1", "Q2", parallel_marks=2, seg_id="seg_new_sr"),
                make_segment("Q3", "Q2", parallel_marks=1, seg_id="seg_new_top"),
                make_segment("Q0", "Q3", parallel_marks=2, seg_id="seg_new_sl"),
                make_segment(
                    "Q3",
                    "F2",
                    style="dashed",
                    label=new_dim2_label,
                    label_offset=(36.0, 0.0) if new_dim2_label else None,
                    label_halo=True,
                    seg_id="seg_new_height",
                ),
                make_segment("AR1", "AR2", arrows="end", seg_id="seg_arrow"),
            ]
            polygons = [
                make_polygon(["P0", "P1", "P2", "P3"], fill="rgba(59, 130, 246, 0.09)"),
                make_polygon(["Q0", "Q1", "Q2", "Q3"], fill="rgba(16, 185, 129, 0.09)"),
            ]
            angles = [
                make_angle("F1", "P3", "P1", kind="right", radius=9.0, angle_id="ang_r1"),
                make_angle("F2", "Q3", "Q1", kind="right", radius=9.0, angle_id="ang_r2"),
            ]
            captions = [
                {"x": x_l0 + (w_l + sh_l) / 2.0, "y": 232.0, "text": orig_caption},
                {"x": x_r0 + (w_r + sh_r) / 2.0, "y": 232.0, "text": new_caption},
            ]
            desc = alt_text or (
                f"Side-by-side parallelograms comparing {orig_caption} and {new_caption} dimensions."
            )
            spec = build_diagram_spec(
                alt_text=desc,
                points=points,
                segments=segments,
                polygons=polygons,
                angles=angles,
                not_to_scale=True,
            )
            spec["captions"] = captions
            return spec

        # Default: rectangle
        w_l, h_l = (86.0, 74.0) if is_reduction else (68.0, 56.0)
        w_r, h_r = (70.0, 56.0) if is_reduction else (92.0, 82.0)
        y_bot = 184.0
        x_l0 = 84.0 if is_reduction else 88.0
        x_r0 = 256.0 if is_reduction else 242.0

        p0 = (x_l0, y_bot)
        p1 = (x_l0 + w_l, y_bot)
        p2 = (x_l0 + w_l, y_bot - h_l)
        p3 = (x_l0, y_bot - h_l)

        q0 = (x_r0, y_bot)
        q1 = (x_r0 + w_r, y_bot)
        q2 = (x_r0 + w_r, y_bot - h_r)
        q3 = (x_r0, y_bot - h_r)

        points = {
            "P0": make_point(*p0, "", show_dot=False),
            "P1": make_point(*p1, "", show_dot=False),
            "P2": make_point(*p2, "", show_dot=False),
            "P3": make_point(*p3, "", show_dot=False),
            "Q0": make_point(*q0, "", show_dot=False),
            "Q1": make_point(*q1, "", show_dot=False),
            "Q2": make_point(*q2, "", show_dot=False),
            "Q3": make_point(*q3, "", show_dot=False),
            "AR1": make_point(186.0, 142.0, "", show_dot=False),
            "AR2": make_point(218.0, 142.0, "", show_dot=False),
        }
        segments = [
            make_segment(
                "P0",
                "P1",
                label=orig_dim1_label,
                label_offset=(0.0, 16.0) if orig_dim1_label else None,
                seg_id="seg_orig_len",
            ),
            make_segment("P1", "P2", seg_id="seg_orig_right"),
            make_segment("P3", "P2", seg_id="seg_orig_top"),
            make_segment(
                "P0",
                "P3",
                label=orig_dim2_label,
                label_offset=(-34.0, 0.0) if orig_dim2_label else None,
                seg_id="seg_orig_wid",
            ),
            make_segment(
                "Q0",
                "Q1",
                label=new_dim1_label,
                label_offset=(0.0, 16.0) if new_dim1_label else None,
                seg_id="seg_new_len",
            ),
            make_segment(
                "Q1",
                "Q2",
                label=new_dim2_label,
                label_offset=(34.0, 0.0) if new_dim2_label else None,
                seg_id="seg_new_wid",
            ),
            make_segment("Q3", "Q2", seg_id="seg_new_top"),
            make_segment("Q0", "Q3", seg_id="seg_new_left"),
            make_segment("AR1", "AR2", arrows="end", seg_id="seg_arrow"),
        ]
        polygons = [
            make_polygon(["P0", "P1", "P2", "P3"], fill="rgba(59, 130, 246, 0.09)"),
            make_polygon(["Q0", "Q1", "Q2", "Q3"], fill="rgba(16, 185, 129, 0.09)"),
        ]
        angles = [
            make_angle("P0", "P3", "P1", kind="right", radius=9.0, angle_id="ang_r1"),
            make_angle("Q0", "Q3", "Q1", kind="right", radius=9.0, angle_id="ang_r2"),
        ]
        captions = [
            {"x": x_l0 + w_l / 2.0, "y": 232.0, "text": orig_caption},
            {"x": x_r0 + w_r / 2.0, "y": 232.0, "text": new_caption},
        ]
        desc = alt_text or (
            f"Side-by-side rectangles comparing {orig_caption} and {new_caption} dimensions."
        )
        spec = build_diagram_spec(
            alt_text=desc,
            points=points,
            segments=segments,
            polygons=polygons,
            angles=angles,
            not_to_scale=True,
        )
        spec["captions"] = captions
        return spec

    return build_validated_diagram(seed, _candidate, strict_audit=True)


def build_back_to_back_triangles_diagram(
    *,
    seed: int,
    vertices: tuple[str, str, str, str] = ("P", "Q", "R", "T"),
    mode: str = "hyp_to_leg",
    left_leg1_label: str | None = None,
    left_leg2_label: str | None = None,
    bridge_label: str | None = None,
    right_leg_label: str | None = None,
    right_hyp_label: str | None = None,
    alt_text: str | None = None,
) -> dict[str, Any]:
    """Build two back-to-back right-angled triangles sharing an internal bridge segment.

    ``mode``:
    - ``"hyp_to_leg"``: Left right-triangle ``v0-v1-v2`` (90° at ``v1``) has hypotenuse ``v0-v2``,
      which serves as a leg of right-triangle ``v0-v2-v3`` (90° at ``v2``), with outer hypotenuse ``v0-v3``.
    - ``"shared_vertical"``: Two right-triangles ``v0-v1-v2`` and ``v3-v1-v2`` sharing vertical
      bridge leg ``v1-v2`` (90° on both sides of ``v1`` along horizontal base ``v0-v1-v3``).
    """
    v0, v1, v2, v3 = vertices

    def _candidate(s: int, attempt: int) -> dict[str, Any]:
        rng = random.Random(s * 1009 + attempt * 97 + 61)
        flip_x = bool((s + attempt) % 2 == 1)

        if mode == "shared_vertical":
            left_w = rng.uniform(96.0, 112.0)
            right_w = rng.uniform(118.0, 136.0)
            bridge_h = rng.uniform(108.0, 122.0)
            p1: Point2D = (188.0, 202.0)
            p0: Point2D = (p1[0] - left_w, p1[1])
            p3: Point2D = (p1[0] + right_w, p1[1])
            p2: Point2D = (p1[0], p1[1] - bridge_h)
            c_left: Point2D = ((p0[0] + p1[0] + p2[0]) / 3.0, (p0[1] + p1[1] + p2[1]) / 3.0)
            c_right: Point2D = ((p3[0] + p1[0] + p2[0]) / 3.0, (p3[1] + p1[1] + p2[1]) / 3.0)

            points = {
                v0: make_point(*p0, v0, show_dot=True),
                v1: make_point(*p1, v1, show_dot=True),
                v2: make_point(*p2, v2, show_dot=True),
                v3: make_point(*p3, v3, show_dot=True),
            }
            segments = [
                make_segment(
                    v0,
                    v1,
                    label=left_leg1_label,
                    label_offset=_outward_seg_offset(p0, p1, c_left, 18.0) if left_leg1_label else None,
                    seg_id="seg_left_base",
                ),
                make_segment(
                    v0,
                    v2,
                    label=left_leg2_label,
                    label_offset=_outward_seg_offset(p0, p2, c_left, 20.0) if left_leg2_label else None,
                    seg_id="seg_left_hyp",
                ),
                make_segment(
                    v1,
                    v2,
                    style="dashed",
                    label=bridge_label,
                    label_halo=True,
                    seg_id="seg_bridge",
                ),
                make_segment(
                    v1,
                    v3,
                    label=right_leg_label,
                    label_offset=_outward_seg_offset(p1, p3, c_right, 18.0) if right_leg_label else None,
                    seg_id="seg_right_base",
                ),
                make_segment(
                    v2,
                    v3,
                    label=right_hyp_label,
                    label_offset=_outward_seg_offset(p2, p3, c_right, 20.0) if right_hyp_label else None,
                    seg_id="seg_right_hyp",
                ),
            ]
            polygons = [
                make_polygon([v0, v1, v2], fill="rgba(59, 130, 246, 0.08)"),
                make_polygon([v1, v3, v2], fill="rgba(16, 185, 129, 0.08)"),
            ]
            angles = [
                make_angle(v1, v0, v2, kind="right", radius=11.0, angle_id="ang_right_1"),
                make_angle(v1, v2, v3, kind="right", radius=11.0, angle_id="ang_right_2"),
            ]
            desc = alt_text or (
                f"Two back-to-back right-angled triangles {v0}{v1}{v2} and {v3}{v1}{v2} "
                f"sharing dashed vertical bridge side {v1}{v2}."
            )
            raw = build_diagram_spec(
                alt_text=desc, points=points, segments=segments, polygons=polygons, angles=angles
            )
            return transform_diagram_spec(raw, rotation_deg=0.0, flip_x=flip_x, flip_y=False, margin=20.0)

        # mode == "hyp_to_leg": v0-v1-v2 right at v1, then v0-v2-v3 right at v2
        leg_a = rng.uniform(90.0, 102.0)
        leg_b = rng.uniform(110.0, 124.0)
        p1 = (114.0, 204.0)
        p0 = (p1[0] + leg_b, p1[1])
        p2 = (p1[0], p1[1] - leg_a)
        # Bridge vector v2 -> v0, perpendicular outward ray from v2 to v3
        vx, vy = p0[0] - p2[0], p0[1] - p2[1]
        vlen = math.hypot(vx, vy)
        # Unit normal pointing up-right from v2-v0
        nx, ny = vy / vlen, -vx / vlen
        if ny > 0:
            nx, ny = -nx, -ny
        ext_len = rng.uniform(86.0, 98.0)
        p3 = (p2[0] + nx * ext_len, p2[1] + ny * ext_len)

        c1: Point2D = ((p0[0] + p1[0] + p2[0]) / 3.0, (p0[1] + p1[1] + p2[1]) / 3.0)
        c2: Point2D = ((p0[0] + p2[0] + p3[0]) / 3.0, (p0[1] + p2[1] + p3[1]) / 3.0)

        points = {
            v0: make_point(*p0, v0, show_dot=True),
            v1: make_point(*p1, v1, show_dot=True),
            v2: make_point(*p2, v2, show_dot=True),
            v3: make_point(*p3, v3, show_dot=True),
        }
        segments = [
            make_segment(
                v1,
                v2,
                label=left_leg1_label,
                label_offset=_outward_seg_offset(p1, p2, c1, 20.0) if left_leg1_label else None,
                seg_id="seg_t1_leg1",
            ),
            make_segment(
                v1,
                v0,
                label=left_leg2_label,
                label_offset=_outward_seg_offset(p1, p0, c1, 18.0) if left_leg2_label else None,
                seg_id="seg_t1_leg2",
            ),
            make_segment(
                v0,
                v2,
                style="dashed",
                label=bridge_label,
                label_halo=True,
                seg_id="seg_bridge",
            ),
            make_segment(
                v2,
                v3,
                label=right_leg_label,
                label_offset=_outward_seg_offset(p2, p3, c2, 20.0) if right_leg_label else None,
                seg_id="seg_t2_leg",
            ),
            make_segment(
                v0,
                v3,
                label=right_hyp_label,
                label_offset=_outward_seg_offset(p0, p3, c2, 20.0) if right_hyp_label else None,
                seg_id="seg_t2_hyp",
            ),
        ]
        polygons = [
            make_polygon([v0, v1, v2], fill="rgba(59, 130, 246, 0.08)"),
            make_polygon([v0, v2, v3], fill="rgba(16, 185, 129, 0.08)"),
        ]
        angles = [
            make_angle(v1, v2, v0, kind="right", radius=11.0, angle_id="ang_right_1"),
            make_angle(v2, v0, v3, kind="right", radius=11.0, angle_id="ang_right_2"),
        ]
        desc = alt_text or (
            f"Two joined right-angled triangles {v0}{v1}{v2} and {v0}{v2}{v3} "
            f"sharing dashed bridge side {v0}{v2}."
        )
        raw = build_diagram_spec(
            alt_text=desc, points=points, segments=segments, polygons=polygons, angles=angles
        )
        return transform_diagram_spec(raw, rotation_deg=0.0, flip_x=flip_x, flip_y=False, margin=20.0)

    return build_validated_diagram(seed, _candidate, strict_audit=True)


def build_rect_plus_triangle_diagram(
    *,
    seed: int,
    vertices: tuple[str, str, str, str, str] = ("P", "Q", "R", "T", "U"),
    rect_len_label: str | None = None,
    rect_height_label: str | None = None,
    tri_base_label: str | None = None,
    tri_hyp_label: str | None = None,
    alt_text: str | None = None,
) -> dict[str, Any]:
    """Build a composite figure: rectangle ``v0-v1-v2-v3`` joined along dashed seam ``v1-v2`` to right-triangle ``v1-v4-v2``."""
    v0, v1, v2, v3, v4 = vertices

    def _candidate(s: int, attempt: int) -> dict[str, Any]:
        rng = random.Random(s * 1009 + attempt * 97 + 67)
        rect_w = rng.uniform(128.0, 144.0)
        rect_h = rng.uniform(98.0, 112.0)
        tri_w = rng.uniform(86.0, 100.0)
        p0: Point2D = (64.0, 202.0)
        p1: Point2D = (p0[0] + rect_w, p0[1])
        p2: Point2D = (p1[0], p1[1] - rect_h)
        p3: Point2D = (p0[0], p0[1] - rect_h)
        p4: Point2D = (p1[0] + tri_w, p1[1])
        cent: Point2D = ((p0[0] + p4[0]) / 2.0, (p0[1] + p2[1]) / 2.0)

        points = {
            v0: make_point(*p0, v0, show_dot=True),
            v1: make_point(*p1, v1, show_dot=True),
            v2: make_point(*p2, v2, show_dot=True),
            v3: make_point(*p3, v3, show_dot=True),
            v4: make_point(*p4, v4, show_dot=True),
        }
        segments = [
            make_segment(
                v0,
                v1,
                label=rect_len_label,
                label_offset=(0.0, 18.0) if rect_len_label else None,
                seg_id="seg_rect_bot",
            ),
            make_segment(v3, v2, seg_id="seg_rect_top"),
            make_segment(
                v0,
                v3,
                label=rect_height_label,
                label_offset=(-24.0, 0.0) if rect_height_label else None,
                seg_id="seg_rect_left",
            ),
            make_segment(
                v1,
                v2,
                style="dashed",
                seg_id="seg_internal_seam",
            ),
            make_segment(
                v1,
                v4,
                label=tri_base_label,
                label_offset=(0.0, 18.0) if tri_base_label else None,
                seg_id="seg_tri_base",
            ),
            make_segment(
                v2,
                v4,
                label=tri_hyp_label,
                label_offset=_outward_seg_offset(p2, p4, cent, 20.0) if tri_hyp_label else None,
                seg_id="seg_tri_hyp",
            ),
        ]
        polygons = [
            make_polygon([v0, v1, v2, v3], fill="rgba(59, 130, 246, 0.08)"),
            make_polygon([v1, v4, v2], fill="rgba(16, 185, 129, 0.09)"),
        ]
        angles = [
            make_angle(v0, v3, v1, kind="right", radius=11.0, angle_id="ang_rect_bl"),
            make_angle(v1, v2, v4, kind="right", radius=11.0, angle_id="ang_tri_right"),
        ]
        desc = alt_text or (
            f"Composite shape formed by rectangle {v0}{v1}{v2}{v3} joined along dashed internal "
            f"edge {v1}{v2} to right-angled triangle {v1}{v4}{v2}."
        )
        raw = build_diagram_spec(
            alt_text=desc, points=points, segments=segments, polygons=polygons, angles=angles
        )
        flip_x = bool((s + attempt) % 2 == 1)
        return transform_diagram_spec(raw, rotation_deg=0.0, flip_x=flip_x, flip_y=False, margin=20.0)

    return build_validated_diagram(seed, _candidate, strict_audit=True)


def build_isosceles_triangle_altitude_diagram(
    *,
    seed: int,
    vertices: tuple[str, str, str, str] = ("P", "Q", "R", "M"),
    slant_label: str | None = None,
    full_base_label: str | None = None,
    height_label: str | None = "h",
    alt_text: str | None = None,
) -> dict[str, Any]:
    """Build an isosceles triangle with equal slant sides, full base label, and dashed altitude ``h``."""
    v_top, v_left, v_right, v_mid = vertices

    def _candidate(s: int, attempt: int) -> dict[str, Any]:
        rng = random.Random(s * 1009 + attempt * 97 + 71)
        half_base = rng.uniform(76.0, 90.0)
        h_px = rng.uniform(134.0, 148.0)
        cx = 210.0
        y_bot = 204.0
        p_l: Point2D = (cx - half_base, y_bot)
        p_r: Point2D = (cx + half_base, y_bot)
        p_m: Point2D = (cx, y_bot)
        p_t: Point2D = (cx, y_bot - h_px)
        cent: Point2D = (cx, y_bot - h_px / 3.0)

        points = {
            v_top: make_point(*p_t, v_top, show_dot=True),
            v_left: make_point(*p_l, v_left, show_dot=True),
            v_right: make_point(*p_r, v_right, show_dot=True),
            v_mid: make_point(*p_m, "", show_dot=False),
        }
        segments = [
            make_segment(
                v_left,
                v_top,
                tick_marks=1,
                label=slant_label,
                label_offset=_outward_seg_offset(p_l, p_t, cent, 22.0) if slant_label else None,
                seg_id="seg_slant_left",
            ),
            make_segment(
                v_right,
                v_top,
                tick_marks=1,
                seg_id="seg_slant_right",
            ),
            make_segment(
                v_left,
                v_right,
                label=full_base_label,
                label_offset=(0.0, 20.0) if full_base_label else None,
                seg_id="seg_full_base",
            ),
            make_segment(
                v_top,
                v_mid,
                style="dashed",
                label=height_label,
                label_halo=True,
                seg_id="seg_altitude",
            ),
        ]
        polygons = [make_polygon([v_left, v_right, v_top], fill="rgba(168, 85, 247, 0.08)")]
        angles = [
            make_angle(v_mid, v_top, v_right, kind="right", radius=11.0, angle_id="ang_right"),
        ]
        desc = alt_text or (
            f"Isosceles triangle {v_top}{v_left}{v_right} with equal slant sides marked, "
            f"full base {v_left}{v_right}, and dashed perpendicular height {v_top}{v_mid}."
        )
        raw = build_diagram_spec(
            alt_text=desc, points=points, segments=segments, polygons=polygons, angles=angles
        )
        return transform_diagram_spec(raw, rotation_deg=0.0, flip_x=False, flip_y=False, margin=20.0)

    return build_validated_diagram(seed, _candidate, strict_audit=True)


def build_cutout_composite_diagram(
    *,
    seed: int,
    vertices: tuple[str, str, str, str, str, str] = ("P", "Q", "R", "T", "E", "F"),
    outer_len_label: str | None = None,
    outer_wid_label: str | None = None,
    cut_leg_label: str | None = None,
    cut_hyp_label: str | None = None,
    alt_text: str | None = None,
) -> dict[str, Any]:
    """Build a shaded rectangle ``v0-v1-v2-v3`` with an unshaded right-triangle corner cut-out ``v2-v4-v5``."""
    v0, v1, v2, v3, v4, v5 = vertices

    def _candidate(s: int, attempt: int) -> dict[str, Any]:
        rng = random.Random(s * 1009 + attempt * 97 + 73)
        rect_w = rng.uniform(210.0, 226.0)
        rect_h = rng.uniform(126.0, 138.0)
        cut_w = rng.uniform(76.0, 88.0)
        cut_h = rng.uniform(62.0, 72.0)

        p0: Point2D = (74.0, 204.0)  # bottom-left
        p1: Point2D = (p0[0] + rect_w, p0[1])  # bottom-right
        p2: Point2D = (p1[0], p1[1] - rect_h)  # top-right (cut-out right-angle corner)
        p3: Point2D = (p0[0], p0[1] - rect_h)  # top-left
        p4: Point2D = (p2[0] - cut_w, p2[1])  # point on top edge
        p5: Point2D = (p2[0], p2[1] + cut_h)  # point on right edge

        points = {
            v0: make_point(*p0, v0, show_dot=True),
            v1: make_point(*p1, v1, show_dot=True),
            v2: make_point(*p2, v2, show_dot=True),
            v3: make_point(*p3, v3, show_dot=True),
            v4: make_point(*p4, v4, show_dot=True),
            v5: make_point(*p5, v5, show_dot=True),
        }
        segments = [
            make_segment(
                v0,
                v1,
                label=outer_len_label,
                label_offset=(0.0, 18.0) if outer_len_label else None,
                seg_id="seg_outer_len",
            ),
            make_segment(
                v0,
                v3,
                label=outer_wid_label,
                label_offset=(-24.0, 0.0) if outer_wid_label else None,
                seg_id="seg_outer_wid",
            ),
            make_segment(v3, v4, seg_id="seg_top_rem"),
            make_segment(v1, v5, seg_id="seg_right_rem"),
            make_segment(
                v4,
                v2,
                style="dashed",
                label=cut_leg_label,
                label_offset=(0.0, -16.0) if cut_leg_label else None,
                seg_id="seg_cut_leg",
            ),
            make_segment(v2, v5, style="dashed", seg_id="seg_cut_other_leg"),
            make_segment(
                v4,
                v5,
                style="solid",
                label=cut_hyp_label,
                label_halo=True,
                seg_id="seg_cut_hyp",
            ),
        ]
        # Shaded remaining pentagon + light unshaded corner cut-out
        polygons = [
            make_polygon([v0, v1, v5, v4, v3], fill="rgba(59, 130, 246, 0.16)"),
            make_polygon([v4, v2, v5], fill="rgba(255, 255, 255, 0.92)"),
        ]
        angles = [
            make_angle(v0, v3, v1, kind="right", radius=11.0, angle_id="ang_outer_right"),
            make_angle(v2, v4, v5, kind="right", radius=10.0, angle_id="ang_cut_right"),
        ]
        desc = alt_text or (
            f"Shaded rectangle {v0}{v1}{v2}{v3} with right-angled corner triangle {v4}{v2}{v5} cut out."
        )
        raw = build_diagram_spec(
            alt_text=desc, points=points, segments=segments, polygons=polygons, angles=angles
        )
        flip_x = bool((s + attempt) % 2 == 1)
        return transform_diagram_spec(raw, rotation_deg=0.0, flip_x=flip_x, flip_y=False, margin=20.0)

    return build_validated_diagram(seed, _candidate, strict_audit=True)


def build_contextual_pythagoras_diagram(
    *,
    seed: int,
    context: str = "ladder_shift",
    label_a: str | None = None,
    label_b: str | None = None,
    label_c: str | None = None,
    label_d: str | None = None,
    alt_text: str | None = None,
) -> dict[str, Any]:
    """Build validated Euclidean diagrams for KP 4 real-world Pythagoras contexts.

    ``context``:
    - ``"ladder_shift"``: vertical wall + ground at 90°, dashed initial ladder & solid shifted ladder.
      ``label_a`` = ladder length, ``label_b`` = initial height or wall, ``label_c`` = initial foot dist, ``label_d`` = drop/shift label.
    - ``"field_diagonal"``: rectangular sports field with length ``label_a``, width ``label_b``, and dashed diagonal ``label_c``.
    - ``"mast_guy_wires"``: vertical mast ``label_a`` with two slanted guy-wires ``label_b`` (left) and ``label_c`` (right).
    """

    def _candidate(s: int, attempt: int) -> dict[str, Any]:
        rng = random.Random(s * 1009 + attempt * 97 + 79)

        if context == "field_diagonal":
            w_px = rng.uniform(192.0, 212.0)
            h_px = rng.uniform(114.0, 128.0)
            p0: Point2D = (96.0, 198.0)
            p1: Point2D = (p0[0] + w_px, p0[1])
            p2: Point2D = (p1[0], p1[1] - h_px)
            p3: Point2D = (p0[0], p0[1] - h_px)
            points = {
                "P": make_point(*p0, "P", show_dot=True),
                "Q": make_point(*p1, "Q", show_dot=True),
                "R": make_point(*p2, "R", show_dot=True),
                "T": make_point(*p3, "T", show_dot=True),
            }
            segments = [
                make_segment(
                    "P",
                    "Q",
                    label=label_a,
                    label_offset=(0.0, 18.0) if label_a else None,
                    seg_id="seg_field_len",
                ),
                make_segment(
                    "Q",
                    "R",
                    label=label_b,
                    label_offset=(26.0, 0.0) if label_b else None,
                    seg_id="seg_field_wid",
                ),
                make_segment("T", "R", seg_id="seg_field_top"),
                make_segment("P", "T", seg_id="seg_field_left"),
                make_segment(
                    "P",
                    "R",
                    style="dashed",
                    label=label_c,
                    label_halo=True,
                    seg_id="seg_field_diag",
                ),
            ]
            polygons = [make_polygon(["P", "Q", "R", "T"], fill="rgba(16, 185, 129, 0.10)")]
            angles = [make_angle("Q", "P", "R", kind="right", radius=12.0, angle_id="ang_right")]
            desc = alt_text or (
                "Rectangular sports field PQRT with length, breadth, right-angle corner, and dashed diagonal shortcut PR."
            )
            raw = build_diagram_spec(
                alt_text=desc, points=points, segments=segments, polygons=polygons, angles=angles
            )
            flip_x = bool((s + attempt) % 2 == 1)
            return transform_diagram_spec(raw, rotation_deg=0.0, flip_x=flip_x, flip_y=False, margin=20.0)

        if context == "mast_guy_wires":
            left_w = rng.uniform(100.0, 114.0)
            right_w = rng.uniform(124.0, 138.0)
            mast_h = rng.uniform(118.0, 132.0)
            pb: Point2D = (196.0, 204.0)
            pa: Point2D = (pb[0] - left_w, pb[1])
            pc: Point2D = (pb[0] + right_w, pb[1])
            pm: Point2D = (pb[0], pb[1] - mast_h)
            c_l: Point2D = ((pa[0] + pb[0] + pm[0]) / 3.0, (pa[1] + pb[1] + pm[1]) / 3.0)
            c_r: Point2D = ((pc[0] + pb[0] + pm[0]) / 3.0, (pc[1] + pb[1] + pm[1]) / 3.0)

            points = {
                "A": make_point(*pa, "A", show_dot=True),
                "B": make_point(*pb, "B", show_dot=True),
                "C": make_point(*pc, "C", show_dot=True),
                "M": make_point(*pm, "M", show_dot=True),
            }
            segments = [
                make_segment("A", "B", seg_id="seg_ground_left"),
                make_segment("B", "C", seg_id="seg_ground_right"),
                make_segment(
                    "B",
                    "M",
                    style="solid",
                    label=label_a,
                    label_halo=True,
                    seg_id="seg_mast",
                ),
                make_segment(
                    "A",
                    "M",
                    style="dashed",
                    label=label_b,
                    label_offset=_outward_seg_offset(pa, pm, c_l, 22.0) if label_b else None,
                    seg_id="seg_wire_left",
                ),
                make_segment(
                    "C",
                    "M",
                    style="dashed",
                    label=label_c,
                    label_offset=_outward_seg_offset(pc, pm, c_r, 22.0) if label_c else None,
                    seg_id="seg_wire_right",
                ),
            ]
            polygons = [
                make_polygon(["A", "B", "M"], fill="rgba(59, 130, 246, 0.07)"),
                make_polygon(["B", "C", "M"], fill="rgba(16, 185, 129, 0.07)"),
            ]
            angles = [
                make_angle("B", "A", "M", kind="right", radius=11.0, angle_id="ang_mast_l"),
                make_angle("B", "M", "C", kind="right", radius=11.0, angle_id="ang_mast_r"),
            ]
            desc = alt_text or (
                "Vertical radio mast BM perpendicular to horizontal ground ABC with two guy-wires AM and CM."
            )
            raw = build_diagram_spec(
                alt_text=desc, points=points, segments=segments, polygons=polygons, angles=angles
            )
            flip_x = bool((s + attempt) % 2 == 1)
            return transform_diagram_spec(raw, rotation_deg=0.0, flip_x=flip_x, flip_y=False, margin=20.0)

        # Default: ladder_shift
        # Corner O at bottom-left, wall vertical O-T1 (initial) & O-T2 (shifted), ground O-F1 (initial) & O-F2 (shifted)
        po: Point2D = (104.0, 206.0)
        h1_px = rng.uniform(136.0, 148.0)
        h2_px = rng.uniform(86.0, 98.0)
        d1_px = rng.uniform(74.0, 86.0)
        d2_px = rng.uniform(158.0, 174.0)
        pt1: Point2D = (po[0], po[1] - h1_px)
        pt2: Point2D = (po[0], po[1] - h2_px)
        pf1: Point2D = (po[0] + d1_px, po[1])
        pf2: Point2D = (po[0] + d2_px, po[1])
        cent_outer: Point2D = (po[0] + 60.0, po[1] - 40.0)

        points = {
            "O": make_point(*po, "O", show_dot=True),
            "T1": make_point(*pt1, "A", show_dot=True),
            "T2": make_point(*pt2, "C", show_dot=True),
            "F1": make_point(*pf1, "B", show_dot=True),
            "F2": make_point(*pf2, "D", show_dot=True),
        }
        segments = [
            make_segment("O", "T2", seg_id="seg_wall_lower"),
            make_segment(
                "T2",
                "T1",
                label=label_d,
                label_offset=(-28.0, 0.0) if label_d else None,
                seg_id="seg_wall_drop",
            ),
            make_segment(
                "O",
                "F1",
                label=label_c,
                label_offset=(0.0, 18.0) if label_c else None,
                seg_id="seg_ground_init",
            ),
            make_segment(
                "F1",
                "F2",
                label=label_b,
                label_offset=(0.0, 18.0) if label_b else None,
                seg_id="seg_ground_slide",
            ),
            make_segment(
                "T1",
                "F1",
                style="dashed",
                label=label_a,
                label_offset=_outward_seg_offset(pt1, pf1, cent_outer, 20.0) if label_a else None,
                seg_id="seg_ladder_init",
            ),
            make_segment(
                "T2",
                "F2",
                style="solid",
                seg_id="seg_ladder_shifted",
            ),
        ]
        polygons = [
            make_polygon(["O", "F1", "T1"], fill="rgba(59, 130, 246, 0.07)"),
            make_polygon(["O", "F2", "T2"], fill="rgba(245, 158, 11, 0.09)"),
        ]
        angles = [
            make_angle("O", "T2", "F1", kind="right", radius=11.0, angle_id="ang_wall_ground"),
        ]
        desc = alt_text or (
            "Ladder leaning against vertical wall OA at 90 degrees to ground OD, sliding from position AB to CD."
        )
        raw = build_diagram_spec(
            alt_text=desc, points=points, segments=segments, polygons=polygons, angles=angles
        )
        return transform_diagram_spec(raw, rotation_deg=0.0, flip_x=False, flip_y=False, margin=20.0)

    return build_validated_diagram(seed, _candidate, strict_audit=True)
