"""Shared deterministic helpers for Wave 4A Grade 9 Algebraic Equations (gr9_equ_001–005)."""

from __future__ import annotations

import math
import random
from collections.abc import Sequence
from typing import Any


def fmt_signed_const(val: int) -> str:
    """Format a non-zero integer constant with spaced sign (``+ 3`` or ``- 3``)."""
    return f"+ {val}" if val > 0 else f"- {-val}"


def fmt_signed_x(val: int) -> str:
    """Format a non-zero linear ``x`` term with spaced sign (``+ x``, ``- x``, ``+ 3x``, ``- 3x``)."""
    if val == 1:
        return "+ x"
    if val == -1:
        return "- x"
    return f"+ {val}x" if val > 0 else f"- {-val}x"


def fmt_coeff_x(val: int) -> str:
    """Format a leading linear ``x`` term (``x``, ``-x``, ``3x``, ``-3x``)."""
    if val == 1:
        return "x"
    if val == -1:
        return "-x"
    return f"{val}x"


def fmt_reduced_frac(num: int, den: int) -> tuple[int, int, str, str]:
    """Reduce ``num / den`` and return ``(s_num, s_den, ascii_str, display_latex_str)``."""
    if den == 0:
        raise ValueError("Denominator cannot be zero.")
    if den < 0:
        num, den = -num, -den
    g = math.gcd(abs(num), den)
    s_num = num // g
    s_den = den // g
    if s_den == 1:
        txt = str(s_num)
        return s_num, 1, txt, txt
    ascii_str = f"{s_num}/{s_den}"
    if s_num < 0:
        latex_str = rf"-\dfrac{{{-s_num}}}{{{s_den}}}"
    else:
        latex_str = rf"\dfrac{{{s_num}}}{{{s_den}}}"
    return s_num, s_den, ascii_str, latex_str


def assert_non_degenerate_pool(
    pool: Sequence[Any],
    *,
    min_size: int = 5,
    label: str = "",
) -> None:
    """Guard against empty, duplicate, or low-diversity parameter pools."""
    if len(pool) < min_size:
        raise ValueError(
            f"Degenerate parameter pool '{label}': expected at least {min_size} entries, got {len(pool)}."
        )
    if len(set(pool)) != len(pool):
        raise ValueError(f"Duplicate entries detected in parameter pool '{label}'.")


def select_cycled_slot(
    tier_slots: dict[int, list[tuple[str, str | None]]],
    cognitive_level: int,
    seed: int | None,
    rng: random.Random,
) -> tuple[str, str | None, int]:
    """Deterministically cycle across tier slots with strict occurrence-count incrementing."""
    lvl = max(1, min(4, int(cognitive_level)))
    slots = tier_slots[lvl]
    if seed is None:
        slot = rng.choice(slots)
        return slot[0], slot[1], 0
    idx = (seed - 1) % len(slots)
    slot = slots[idx]
    occ = (seed - 1) // len(slots) * slots.count(slot) + slots[:idx].count(slot)
    return slot[0], slot[1], occ


def find_task_by_id(
    spec: dict[str, Any],
    task_id: str,
    node_id: str,
) -> dict[str, Any]:
    """Locate a task definition by ``task_id`` inside ``spec['difficulty_ladder']``."""
    for tier in spec["difficulty_ladder"].values():
        for task in tier["tasks"]:
            if task["task_id"] == task_id:
                return task
    raise KeyError(f"Task '{task_id}' not found in {node_id} spec.json")


def pick_from_pool(
    pool: Sequence[Any],
    node_id: str,
    seed: int | None,
    rng: random.Random,
    salt: int,
    occ: int = 0,
) -> Any:
    """Deterministically pick an item from a non-degenerate parameter pool without 5-streak repeats."""
    assert_non_degenerate_pool(pool, min_size=5, label=f"{node_id}:salt={salt}")
    if seed is None:
        return rng.choice(pool)
    order = list(pool)
    random.Random(f"{node_id}:pool:{salt}").shuffle(order)
    return order[(occ + salt) % len(order)]
