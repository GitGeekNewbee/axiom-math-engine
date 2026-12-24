"""Standalone micro-generator for gr9_ssg_014: Interior Angles of Polygons (Grade 9 CAPS)."""

from __future__ import annotations

import random
from collections.abc import Sequence
from typing import Any

from app.curriculum.loader import NodeRecord
from app.generators.base import (
    GeneratedProblemBundle,
    QuestionGenerator,
    SocraticStepServerOnly,
    StatementReasonRowPrompt,
    StatementReasonSpec,
)
from app.generators.registry import register_node_generator
from app.generators.spec_engine import load_node_spec
from app.notation.ast_forms import RequiredASTForm

from generators.grade9._caps_reasons import (
    has_competing_isosceles_reasons,
    is_valid_caps_reason,
    normalise_caps_reason,
)
from generators.grade9._common import (
    build_geometry_worked_example,
    build_mc_options,
    build_spec_bundle,
    make_rng,
    sanitize_geometry_misconceptions,
)
from generators.grade9._equations import (
    find_task_by_id,
    pick_from_pool,
    select_cycled_slot,
)
from generators.grade9._geometry import (
    Point2D,
    build_diagram_spec,
    compute_angle_degrees,
    convex_polygon_vertices,
    format_sa_angle_label,
    intersect_lines,
    make_angle,
    make_point,
    make_polygon,
    make_segment,
    point_on_ray,
    transform_diagram_spec,
    vec_dot,
    vec_len,
    vec_sub,
    vec_unit,
)
from generators.grade9._geometry_layout import build_validated_diagram
from generators.grade9._geometry_preview import _pick_safe_variable

NODE_ID = "gr9_ssg_014"

_RULE_SUMMARY = (
    "**Interior Angles of Polygons (Grade 9 CAPS — Interior Angles Only):**\n"
    "1. **Triangle Decomposition Formula:** Drawing diagonals from one vertex splits an $n$-sided polygon into $(n - 2)$ triangles, so the sum of its interior angles is $S = (n - 2) \\times 180^\\circ$ ($\\text{sum of int. }\\angle\\text{s of }n\\text{-gon} = (n - 2) \\times 180^\\circ$).\n"
    "2. **Regular Polygons:** All $n$ interior angles are equal ($\\text{regular polygon: equal int. }\\angle\\text{s}$), so each interior angle measures $\\dfrac{(n - 2) \\times 180^\\circ}{n}$.\n"
    "3. **Irregular Polygons:** The interior angles of any quadrilateral sum to $360^\\circ$ and of any pentagon sum to $540^\\circ$."
)

_TIER_SLOTS: dict[int, list[tuple[str, str | None]]] = {
    1: [
        ("polygon_interior_sum_sr", None),
        ("polygon_find_n_from_sum_sr", "direct"),
        ("polygon_interior_sum_sr", None),
        ("polygon_find_n_from_sum_sr", "convex"),
    ],
    2: [
        ("polygon_find_n_from_sum_sr", "direct"),
        ("regular_polygon_interior_sr", None),
        ("polygon_find_n_from_sum_sr", "convex"),
        ("regular_polygon_interior_sr", None),
    ],
    3: [
        ("regular_polygon_interior_sr", None),
        ("regular_polygon_algebraic_sr", None),
        ("irregular_quad_missing_sr", None),
    ],
    4: [
        ("irregular_pentagon_missing_sr", None),
        ("irregular_quad_algebraic_sr", None),
    ],
}

_POLY_NAMES: dict[int, str] = {
    4: "quadrilateral",
    5: "pentagon",
    6: "hexagon",
    7: "heptagon",
    8: "octagon",
    9: "nonagon",
    10: "decagon",
    12: "dodecagon",
}

_POLY_LETTER_POOLS: tuple[tuple[str, ...], ...] = (
    ("A", "B", "C", "D", "E", "F", "G", "H", "J", "K", "L", "M"),
    ("P", "Q", "R", "S", "T", "U", "V", "W", "A", "B", "C", "D"),
    ("K", "L", "M", "P", "Q", "R", "S", "T", "U", "V", "W", "Z"),
    ("D", "E", "F", "G", "H", "J", "K", "L", "M", "P", "Q", "R"),
)

_QUAD_LETTER_POOLS: tuple[tuple[str, str, str, str], ...] = (
    ("A", "B", "C", "D"),
    ("P", "Q", "R", "S"),
    ("K", "L", "M", "P"),
    ("E", "F", "G", "H"),
    ("D", "E", "F", "G"),
)

_PENT_LETTER_POOLS: tuple[tuple[str, str, str, str, str], ...] = (
    ("P", "Q", "R", "S", "T"),
    ("A", "B", "C", "D", "E"),
    ("K", "L", "M", "P", "Q"),
    ("D", "E", "F", "G", "H"),
    ("U", "V", "W", "Z", "T"),
)

_POLY_REASONS_DISTRACTORS: tuple[str, ...] = (
    "sum of int. ∠s of n-gon = (n - 2) × 180°",
    "regular polygon: equal int. ∠s",
    "sum of int. ∠s of quad = 360°",
    "sum of int. ∠s of pentagon = 540°",
    "sum of ∠s in △",
)


def _fmt_sum_latex(total: int) -> str:
    if total >= 1000:
        return f"{total // 1000}\\,{total % 1000:03d}"
    return str(total)


def _fmt_sum_plain(total: int) -> str:
    if total >= 1000:
        return f"{total // 1000} {total % 1000:03d}"
    return str(total)


def _make_retry_spec(
    *,
    step1_label: str,
    step1_eq: str,
    step1_reason: str,
    step2_label: str,
    step2_eq: str,
    final_var: str,
    final_val_str: str,
    unit_suffix: str | None,
) -> dict[str, Any]:
    step3: dict[str, Any] = {
        "row_id": "s3",
        "label": "Final Answer",
        "equation": f"{final_var} = {final_val_str}",
        "require_equation": False,
        "require_reason": False,
    }
    if unit_suffix is not None:
        step3["unit_suffix"] = unit_suffix
    return {
        "steps": [
            {
                "row_id": "s1",
                "label": step1_label,
                "equation": step1_eq,
                "require_equation": True,
                "require_reason": True,
                "reason": step1_reason,
            },
            {
                "row_id": "s2",
                "label": step2_label,
                "equation": step2_eq,
                "require_equation": True,
                "require_reason": False,
            },
            step3,
        ]
    }


def _fmt_const_deg(val: int) -> str:
    return f"+ {val}^\\circ" if val > 0 else f"- {-val}^\\circ"


def _fmt_const_plain_deg(val: int) -> str:
    return f"+ {val}°" if val > 0 else f"- {-val}°"


def _build_reason_bank(
    target_reason: str,
    distractors: Sequence[str],
    rng: random.Random,
    *,
    size: int = 5,
) -> list[str]:
    bank: list[str] = [target_reason]
    seen = {normalise_caps_reason(target_reason)}
    for d in distractors:
        norm = normalise_caps_reason(d)
        if norm in seen or not is_valid_caps_reason(d):
            continue
        if has_competing_isosceles_reasons([*bank, d]):
            continue
        seen.add(norm)
        bank.append(d)
        if len(bank) >= size:
            break
    rng.shuffle(bank)
    return bank


def _pick_letters(pool: tuple[Any, ...], seed: int | None, occ: int, salt: int) -> Any:
    idx = ((seed or 1) * 7 + occ * 3 + salt) % len(pool)
    return pool[idx]


def _stratified_rot(seed: int, attempt: int, rng: random.Random) -> float:
    base = ((seed - 1) * 37 + attempt * 23) % 360
    return (float(base) + rng.uniform(-8.0, 8.0)) % 360.0


def solve_exact_convex_quad(
    ang_a: float,
    ang_b: float,
    ang_c: float,
    ang_d: float,
    base_len: float = 156.0,
) -> list[Point2D]:
    """Construct a strictly convex quadrilateral whose drawn angles match (A, B, C, D) to < 0.1°."""
    a_pt: Point2D = (100.0, 195.0)
    b_pt: Point2D = (100.0 + base_len, 195.0)
    bc_dir = vec_unit(vec_sub(point_on_ray(b_pt, 180.0 + ang_b, 100.0), b_pt))
    dc_angle = 180.0 - ang_a - ang_d
    dc_dir = vec_unit(vec_sub(point_on_ray((0.0, 0.0), dc_angle, 100.0), (0.0, 0.0)))

    best_verts: list[Point2D] | None = None
    best_score = 1e18
    for ratio in (0.62, 0.72, 0.80, 0.88, 0.96, 1.05, 1.15, 0.52, 1.25):
        d_pt = point_on_ray(a_pt, -ang_a, base_len * ratio)
        c_pt = intersect_lines(
            b_pt,
            point_on_ray(b_pt, 180.0 + ang_b, 100.0),
            d_pt,
            point_on_ray(d_pt, dc_angle, 100.0),
        )
        if c_pt is None:
            continue
        if vec_dot(vec_sub(c_pt, b_pt), bc_dir) <= 45.0:
            continue
        if vec_dot(vec_sub(c_pt, d_pt), dc_dir) <= 45.0:
            continue
        verts = [a_pt, b_pt, c_pt, d_pt]
        sides = [vec_len(vec_sub(verts[(i + 1) % 4], verts[i])) for i in range(4)]
        if min(sides) < 58.0 or max(sides) > 250.0:
            continue
        drawn = [
            compute_angle_degrees(verts[i], verts[(i - 1) % 4], verts[(i + 1) % 4])
            for i in range(4)
        ]
        err = max(abs(d - t) for d, t in zip(drawn, (ang_a, ang_b, ang_c, ang_d), strict=True))
        if err > 1.0:
            continue
        score = max(sides) / min(sides)
        if score < best_score:
            best_score = score
            best_verts = verts

    if best_verts is None:
        raise ValueError(
            f"Could not construct balanced convex quad for angles ({ang_a}, {ang_b}, {ang_c}, {ang_d})"
        )
    return best_verts


def solve_exact_convex_pentagon(
    ang_a: float,
    ang_b: float,
    ang_c: float,
    ang_d: float,
    ang_e: float,
    base_len: float = 112.0,
) -> list[Point2D]:
    """Construct a strictly convex pentagon whose drawn angles match (A, B, C, D, E) to < 0.1°."""
    a_pt: Point2D = (135.0, 200.0)
    b_pt: Point2D = (135.0 + base_len, 200.0)
    ed_angle = 180.0 - ang_a - ang_e
    cd_angle = ang_b + ang_c
    ed_dir = vec_unit(vec_sub(point_on_ray((0.0, 0.0), ed_angle, 100.0), (0.0, 0.0)))
    cd_dir = vec_unit(vec_sub(point_on_ray((0.0, 0.0), cd_angle, 100.0), (0.0, 0.0)))

    best_verts: list[Point2D] | None = None
    best_score = 1e18
    for r_ae in (0.78, 0.88, 0.96, 1.04, 1.12, 0.68, 1.22):
        e_pt = point_on_ray(a_pt, -ang_a, base_len * r_ae)
        for r_bc in (0.78, 0.88, 0.96, 1.04, 1.12, 0.68, 1.22):
            c_pt = point_on_ray(b_pt, 180.0 + ang_b, base_len * r_bc)
            d_pt = intersect_lines(
                e_pt,
                point_on_ray(e_pt, ed_angle, 100.0),
                c_pt,
                point_on_ray(c_pt, cd_angle, 100.0),
            )
            if d_pt is None:
                continue
            if vec_dot(vec_sub(d_pt, e_pt), ed_dir) <= 42.0:
                continue
            if vec_dot(vec_sub(d_pt, c_pt), cd_dir) <= 42.0:
                continue
            verts = [a_pt, b_pt, c_pt, d_pt, e_pt]
            sides = [vec_len(vec_sub(verts[(i + 1) % 5], verts[i])) for i in range(5)]
            if min(sides) < 52.0 or max(sides) > 210.0:
                continue
            drawn = [
                compute_angle_degrees(verts[i], verts[(i - 1) % 5], verts[(i + 1) % 5])
                for i in range(5)
            ]
            err = max(
                abs(d - t)
                for d, t in zip(drawn, (ang_a, ang_b, ang_c, ang_d, ang_e), strict=True)
            )
            if err > 1.0:
                continue
            score = max(sides) / min(sides)
            if score < best_score:
                best_score = score
                best_verts = verts

    if best_verts is None:
        raise ValueError(
            f"Could not construct balanced convex pentagon for angles ({ang_a}, {ang_b}, {ang_c}, {ang_d}, {ang_e})"
        )
    return best_verts


def _sample_task_params(
    task_id: str,
    rng: random.Random,
    *,
    seed: int | None = None,
    sub_variant: str | None = None,
    occ: int = 0,
) -> dict[str, Any]:
    if task_id == "polygon_interior_sum_sr":
        pool = (4, 5, 7, 9, 10)
        n = int(pick_from_pool(pool, NODE_ID, seed, rng, salt=11, occ=occ))
        tri_count = n - 2
        total_s = tri_count * 180
        letters = _pick_letters(_POLY_LETTER_POOLS, seed, occ, salt=3)[:n]
        return {
            "n": n,
            "tri_count": tri_count,
            "S": total_s,
            "sum_disp": _fmt_sum_latex(total_s),
            "poly_name": _POLY_NAMES[n],
            "letters": list(letters),
            "x_val": total_s,
        }

    if task_id == "polygon_find_n_from_sum_sr":
        # Restrict to n in 6..10 (720°..1 440°) so quad (360°) and pentagon (540°) reasons never compete
        pool = (6, 7, 8, 9, 10)
        n = int(pick_from_pool(pool, NODE_ID, seed, rng, salt=13, occ=occ))
        tri_count = n - 2
        total_s = tri_count * 180
        sv = sub_variant or ("direct" if occ % 2 == 0 else "convex")
        return {
            "n": n,
            "tri_count": tri_count,
            "S": total_s,
            "sum_disp": _fmt_sum_latex(total_s),
            "sub_variant": sv,
            "x_val": n,
        }

    if task_id == "regular_polygon_interior_sr":
        # Strictly index by occ (never occ + seed) to avoid modulo-locking on 3-slot KP3
        active_pool = (6, 9, 10, 12)
        n = active_pool[occ % len(active_pool)]
        tri_count = n - 2
        total_s = tri_count * 180
        angle_val = total_s // n
        letters = _pick_letters(_POLY_LETTER_POOLS, seed, occ, salt=7)[:n]
        var = _pick_safe_variable(rng, letters)
        return {
            "n": n,
            "tri_count": tri_count,
            "S": total_s,
            "angle_val": angle_val,
            "sum_disp": _fmt_sum_latex(total_s),
            "poly_name": f"regular {_POLY_NAMES[n]}",
            "letters": list(letters),
            "unknown_var": var,
            "x_val": angle_val,
        }

    if task_id == "regular_polygon_algebraic_sr":
        valid_ra: list[tuple[int, int, int, int]] = []
        for n in (5, 6, 8):
            int_ang = (n - 2) * 180 // n
            for m in (2, 3):
                for x_val in (24, 28, 32, 34, 38, 42, 46):
                    c = int_ang - m * x_val
                    if c != 0 and abs(c) <= 36:
                        valid_ra.append((n, m, x_val, c))
        n, m, x_val, c = pick_from_pool(valid_ra, NODE_ID, seed, rng, salt=19, occ=occ)
        int_ang = (n - 2) * 180 // n
        letters = _pick_letters(_POLY_LETTER_POOLS, seed, occ, salt=11)[:n]
        var = _pick_safe_variable(rng, letters)
        return {
            "n": n,
            "int_ang": int_ang,
            "m": m,
            "x_val": x_val,
            "c": c,
            "rhs_val": int_ang - c,
            "poly_name": f"regular {_POLY_NAMES[n]}",
            "letters": list(letters),
            "unknown_var": var,
        }

    if task_id == "irregular_quad_missing_sr":
        valid_q: list[tuple[int, int, int, int]] = []
        for a in (72, 76, 104, 112):
            for b in (68, 74, 106, 116):
                for c in (64, 76, 108, 114):
                    x_val = 360 - (a + b + c)
                    if len({a, b, c, x_val}) < 4:
                        continue
                    if not (62 <= x_val <= 132) or (82 <= x_val <= 98):
                        continue
                    valid_q.append((a, b, c, x_val))
        a, b, c, x_val = pick_from_pool(valid_q, NODE_ID, seed, rng, salt=23, occ=occ)
        v0, v1, v2, v3 = _pick_letters(_QUAD_LETTER_POOLS, seed, occ, salt=13)
        var = _pick_safe_variable(rng, (v0, v1, v2, v3))
        return {
            "a": a,
            "b": b,
            "c": c,
            "known_sum": a + b + c,
            "x_val": x_val,
            "letters": [v0, v1, v2, v3],
            "unknown_var": var,
        }

    if task_id == "irregular_pentagon_missing_sr":
        valid_p: list[tuple[int, int, int, int, int]] = []
        for a in (96, 106, 112, 118, 124):
            for b in (96, 102, 108, 116, 122):
                for c in (96, 104, 114, 120):
                    for d in (96, 102, 110, 118):
                        x_val = 540 - (a + b + c + d)
                        if not (80 <= x_val <= 134):
                            continue
                        if a == 110 and b == 104 and c == 118 and d == 96:
                            continue
                        if len({a, b, c, d}) < 3:
                            continue
                        valid_p.append((a, b, c, d, x_val))
        a, b, c, d, x_val = pick_from_pool(valid_p, NODE_ID, seed, rng, salt=29, occ=occ)
        letters = list(_pick_letters(_PENT_LETTER_POOLS, seed, occ, salt=17))
        var = _pick_safe_variable(rng, letters)
        return {
            "a": a,
            "b": b,
            "c": c,
            "d": d,
            "known_sum": a + b + c + d,
            "x_val": x_val,
            "letters": letters,
            "unknown_var": var,
        }

    if task_id == "irregular_quad_algebraic_sr":
        valid_qa: list[tuple[int, int, int, int, int]] = []
        for x_val in (36, 40, 42, 44, 46, 50, 52):
            for c1 in (8, 10, 14, 16):
                for c2 in (12, 16, 20, 22):
                    for a in (76, 82, 98, 104, 108):
                        b = 360 - 3 * x_val - c1 - c2 - a
                        ang1 = 2 * x_val + c1
                        ang2 = x_val + c2
                        if a == b:
                            continue
                        if not (66 <= b <= 126):
                            continue
                        if not (66 <= ang1 <= 132 and 54 <= ang2 <= 116):
                            continue
                        if x_val == 48 and c1 == 12 and c2 == 18 and a == 104 and b == 82:
                            continue
                        valid_qa.append((x_val, c1, c2, a, b))
        x_val, c1, c2, a, b = pick_from_pool(valid_qa, NODE_ID, seed, rng, salt=31, occ=occ)
        letters = list(_pick_letters(_QUAD_LETTER_POOLS, seed, occ, salt=19))
        var = _pick_safe_variable(rng, letters)
        return {
            "x_val": x_val,
            "c1": c1,
            "c2": c2,
            "a": a,
            "b": b,
            "ang1": 2 * x_val + c1,
            "ang2": x_val + c2,
            "const_sum": c1 + c2 + a + b,
            "rhs_val": 360 - (c1 + c2 + a + b),
            "letters": letters,
            "unknown_var": var,
        }

    raise ValueError(f"Unsupported task_id '{task_id}' in {NODE_ID}")


def _build_diagram(task_id: str, params: dict[str, Any], seed: int) -> dict[str, Any]:
    """Construct a validated Grade 9 CAPS interior-angles polygon diagram_spec."""

    def _candidate(s: int, attempt: int) -> dict[str, Any]:
        rng = random.Random(s * 1009 + attempt * 97 + 31)
        rot_deg = _stratified_rot(s, attempt, rng)
        flip_x = bool((s + attempt) % 2 == 1)
        flip_y = bool(((s // 2) + attempt) % 2 == 1)

        if task_id == "polygon_interior_sum_sr":
            n = int(params["n"])
            letters: list[str] = list(params["letters"])
            verts = convex_polygon_vertices(n, (210.0, 130.0), 84.0, rng, irregular=(n <= 7))
            anchor_idx = attempt % n
            # For n >= 9, avoid cluttering perimeter with 10 vertex letters; label anchor vertex clearly
            show_all_labels = n <= 8
            points = {
                letters[i]: make_point(
                    *verts[i],
                    letters[i] if (show_all_labels or i == anchor_idx) else "",
                    show_dot=True,
                )
                for i in range(n)
            }
            segments: list[dict[str, Any]] = [
                make_segment(letters[i], letters[(i + 1) % n], style="solid", seg_id=f"seg_side_{i}")
                for i in range(n)
            ]
            for offset in range(2, n - 1):
                target_idx = (anchor_idx + offset) % n
                segments.append(
                    make_segment(
                        letters[anchor_idx],
                        letters[target_idx],
                        style="dashed",
                        seg_id=f"seg_diag_{offset - 1}",
                    )
                )
            polygons = [make_polygon(letters, fill="rgba(16, 185, 129, 0.08)")]
            raw = build_diagram_spec(
                alt_text=f"A {n}-sided {_POLY_NAMES[n]} decomposed from vertex {letters[anchor_idx]} by {n - 3} dashed diagonals into {n - 2} triangles.",
                points=points,
                segments=segments,
                polygons=polygons,
                angles=[],
            )
            return transform_diagram_spec(raw, rotation_deg=rot_deg, flip_x=flip_x, flip_y=flip_y, margin=22.0)

        if task_id == "polygon_find_n_from_sum_sr":
            # Schematic triangle-decomposition pentagon illustration (without spoiling n)
            n_draw = 5
            verts = convex_polygon_vertices(n_draw, (210.0, 130.0), 82.0, rng, irregular=False)
            p_ids = [f"V{i}" for i in range(n_draw)]
            points = {
                p_ids[i]: make_point(*verts[i], "", show_dot=True)
                for i in range(n_draw)
            }
            segments = [
                make_segment(p_ids[i], p_ids[(i + 1) % n_draw], style="solid", seg_id=f"seg_side_{i}")
                for i in range(n_draw)
            ]
            segments.append(make_segment(p_ids[0], p_ids[2], style="dashed", seg_id="seg_diag_1"))
            segments.append(make_segment(p_ids[0], p_ids[3], style="dashed", seg_id="seg_diag_2"))
            polygons = [make_polygon(p_ids, fill="rgba(16, 185, 129, 0.08)")]
            raw = build_diagram_spec(
                alt_text=f"Schematic convex polygon split into triangles from one vertex illustrating interior angle sum {params['S']}°.",
                points=points,
                segments=segments,
                polygons=polygons,
                angles=[],
            )
            return transform_diagram_spec(raw, rotation_deg=rot_deg, flip_x=flip_x, flip_y=flip_y, margin=22.0)

        if task_id in ("regular_polygon_interior_sr", "regular_polygon_algebraic_sr"):
            n = int(params["n"])
            letters = list(params["letters"])
            var = params["unknown_var"]
            verts = convex_polygon_vertices(n, (210.0, 130.0), 86.0, rng, irregular=False)
            ann_idx = attempt % n
            prev_idx = (ann_idx - 1) % n
            next_idx = (ann_idx + 1) % n
            show_all_labels = n <= 8
            points = {
                letters[i]: make_point(
                    *verts[i],
                    letters[i] if (show_all_labels or i == ann_idx) else "",
                    show_dot=True,
                )
                for i in range(n)
            }
            segments = [
                make_segment(
                    letters[i],
                    letters[(i + 1) % n],
                    style="solid",
                    tick_marks=1 if n <= 10 else 0,
                    seg_id=f"seg_side_{i}",
                )
                for i in range(n)
            ]
            polygons = [make_polygon(letters, fill="rgba(16, 185, 129, 0.08)")]
            if task_id == "regular_polygon_interior_sr":
                ang_lbl = var
            else:
                ang_lbl = f"{int(params['m'])}{var} {_fmt_const_plain_deg(int(params['c']))}"
            angles = [
                make_angle(
                    letters[ann_idx],
                    letters[prev_idx],
                    letters[next_idx],
                    arc_count=0,
                    radius=22.0,
                    label=ang_lbl,
                    highlight=True,
                    angle_id="ang_interior",
                )
            ]
            raw = build_diagram_spec(
                alt_text=f"A {params['poly_name']} (n = {n}) with equal interior angles and angle {ang_lbl} marked.",
                points=points,
                segments=segments,
                polygons=polygons,
                angles=angles,
            )
            return transform_diagram_spec(raw, rotation_deg=rot_deg, flip_x=flip_x, flip_y=flip_y, margin=22.0)

        if task_id == "irregular_quad_missing_sr":
            letters = list(params["letters"])
            var = params["unknown_var"]
            a, b, c, x_val = int(params["a"]), int(params["b"]), int(params["c"]), int(params["x_val"])
            verts = solve_exact_convex_quad(float(a), float(b), float(c), float(x_val))
            points = {letters[i]: make_point(*verts[i], letters[i], show_dot=True) for i in range(4)}
            segments = [
                make_segment(letters[i], letters[(i + 1) % 4], style="solid", seg_id=f"seg_side_{i}")
                for i in range(4)
            ]
            polygons = [make_polygon(letters, fill="rgba(16, 185, 129, 0.08)")]
            labels_deg = [
                format_sa_angle_label(a, 0),
                format_sa_angle_label(b, 0),
                format_sa_angle_label(c, 0),
                var,
            ]
            angles = [
                make_angle(
                    letters[i],
                    letters[(i - 1) % 4],
                    letters[(i + 1) % 4],
                    arc_count=0,
                    radius=20.0,
                    label=labels_deg[i],
                    highlight=(i == 3),
                    angle_id=f"ang_{i}",
                )
                for i in range(4)
            ]
            raw = build_diagram_spec(
                alt_text=f"Irregular quadrilateral {''.join(letters)} with interior angles {a}°, {b}°, {c}°, and {var}.",
                points=points,
                segments=segments,
                polygons=polygons,
                angles=angles,
            )
            return transform_diagram_spec(raw, rotation_deg=rot_deg, flip_x=flip_x, flip_y=flip_y, margin=22.0)

        if task_id == "irregular_pentagon_missing_sr":
            letters = list(params["letters"])
            var = params["unknown_var"]
            a, b, c, d, x_val = (
                int(params["a"]),
                int(params["b"]),
                int(params["c"]),
                int(params["d"]),
                int(params["x_val"]),
            )
            verts = solve_exact_convex_pentagon(float(a), float(b), float(c), float(d), float(x_val))
            points = {letters[i]: make_point(*verts[i], letters[i], show_dot=True) for i in range(5)}
            segments = [
                make_segment(letters[i], letters[(i + 1) % 5], style="solid", seg_id=f"seg_side_{i}")
                for i in range(5)
            ]
            polygons = [make_polygon(letters, fill="rgba(16, 185, 129, 0.08)")]
            labels_deg = [
                format_sa_angle_label(a, 0),
                format_sa_angle_label(b, 0),
                format_sa_angle_label(c, 0),
                format_sa_angle_label(d, 0),
                var,
            ]
            angles = [
                make_angle(
                    letters[i],
                    letters[(i - 1) % 5],
                    letters[(i + 1) % 5],
                    arc_count=0,
                    radius=18.0,
                    label=labels_deg[i],
                    highlight=(i == 4),
                    angle_id=f"ang_{i}",
                )
                for i in range(5)
            ]
            raw = build_diagram_spec(
                alt_text=f"Irregular pentagon {''.join(letters)} with interior angles {a}°, {b}°, {c}°, {d}°, and {var}.",
                points=points,
                segments=segments,
                polygons=polygons,
                angles=angles,
            )
            return transform_diagram_spec(raw, rotation_deg=rot_deg, flip_x=flip_x, flip_y=flip_y, margin=22.0)

        # irregular_quad_algebraic_sr
        letters = list(params["letters"])
        var = params["unknown_var"]
        ang1, ang2, a, b = int(params["ang1"]), int(params["ang2"]), int(params["a"]), int(params["b"])
        c1, c2 = int(params["c1"]), int(params["c2"])
        verts = solve_exact_convex_quad(float(ang1), float(ang2), float(a), float(b))
        points = {letters[i]: make_point(*verts[i], letters[i], show_dot=True) for i in range(4)}
        segments = [
            make_segment(letters[i], letters[(i + 1) % 4], style="solid", seg_id=f"seg_side_{i}")
            for i in range(4)
        ]
        polygons = [make_polygon(letters, fill="rgba(16, 185, 129, 0.08)")]
        lbls = [
            f"2{var} + {c1}°",
            f"{var} + {c2}°",
            format_sa_angle_label(a, 0),
            format_sa_angle_label(b, 0),
        ]
        angles = [
            make_angle(
                letters[i],
                letters[(i - 1) % 4],
                letters[(i + 1) % 4],
                arc_count=0,
                radius=20.0,
                label=lbls[i],
                highlight=(i in (0, 1)),
                angle_id=f"ang_{i}",
            )
            for i in range(4)
        ]
        raw = build_diagram_spec(
            alt_text=f"Irregular quadrilateral {''.join(letters)} with interior angles {lbls[0]}, {lbls[1]}, {a}°, and {b}°.",
            points=points,
            segments=segments,
            polygons=polygons,
            angles=angles,
        )
        return transform_diagram_spec(raw, rotation_deg=rot_deg, flip_x=flip_x, flip_y=flip_y, margin=22.0)

    return build_validated_diagram(seed, _candidate, strict_audit=True)


def _render_problem(
    task_id: str,
    params: dict[str, Any],
    rng: random.Random,
    *,
    seed: int,
) -> dict[str, Any]:
    diagram = _build_diagram(task_id, params, seed)

    if task_id == "polygon_interior_sum_sr":
        n, tri_count, total_s = int(params["n"]), int(params["tri_count"]), int(params["S"])
        sum_disp, poly_name = params["sum_disp"], params["poly_name"]
        sum_plain = _fmt_sum_plain(total_s)
        reason = "sum of int. ∠s of n-gon = (n - 2) × 180°"
        prompt = (
            f"Split a {poly_name} ($n = {n}$) into triangles from one vertex. "
            "Calculate its interior angle sum $S$ and select the SA CAPS reason."
        )
        steps = [
            f"$S = ({n} - 2) \\times 180^\\circ \\quad (\\text{{int. }}\\angle\\text{{s of }}n\\text{{-gon}})$",
            f"$S = {tri_count} \\times 180^\\circ$",
            f"$S = {sum_disp}^\\circ$",
        ]
        bank = _build_reason_bank(reason, _POLY_REASONS_DISTRACTORS, rng)
        sr_spec = StatementReasonSpec(
            mode="single_step_reason",
            reason_bank=bank,
            rows=[
                StatementReasonRowPrompt(
                    row_id="r1",
                    statement_prefix_latex=r"$S =$",
                    statement_placeholder="Total in degrees (include °)",
                    unit_suffix="°",
                )
            ],
        )
        wrong_n180 = n * 180
        mc_options, correct_opt = build_mc_options(
            f"{sum_disp}^\\circ",
            [
                f"{_fmt_sum_latex(wrong_n180)}^\\circ",
                f"{_fmt_sum_latex((n - 1) * 180)}^\\circ",
                f"{_fmt_sum_latex((n + 2) * 180)}^\\circ",
                f"{_fmt_sum_latex(max(180, (n - 3) * 180))}^\\circ",
            ],
            rng,
            wrap_math=True,
        )
        misconceptions = {
            f"{_fmt_sum_plain(wrong_n180)}° | {reason}": "Remember to subtract $2$ before multiplying by $180^\\circ$: use $(n - 2) \\times 180^\\circ$.",
            f"{_fmt_sum_plain((n - 1) * 180)}° | {reason}": f"An $n$-gon splits into $(n - 2) = {tri_count}$ triangles, not $(n - 1)$ triangles.",
        }
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex=f"Step 1: Find the number of triangles: $n - 2 = {n} - 2$.",
                expected_sub_answer_exprs=[str(tri_count)],
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex=f"Step 2: Multiply ${tri_count} \\times 180^\\circ$ and select the $n$-gon interior angle sum reason.",
                expected_sub_answer_exprs=[f"{sum_plain}° | {reason}"],
            ),
        ]
        alt_reasons = [reason]
        if n == 4:
            alt_reasons.append("sum of int. ∠s of quad = 360°")
        elif n == 5:
            alt_reasons.append("sum of int. ∠s of pentagon = 540°")
        accepted_setups = [
            {"equation": f"S = ({n} - 2) * 180", "reasons": alt_reasons},
            {"equation": f"S = {tri_count} * 180", "reasons": alt_reasons},
        ]
        retry_spec = _make_retry_spec(
            step1_label="Interior Angle Sum Formula & Reason",
            step1_eq=f"S = ({n} - 2) * 180",
            step1_reason=reason,
            step2_label="Triangle Count Product",
            step2_eq=f"S = {tri_count} * 180",
            final_var="S",
            final_val_str=f"{sum_plain}°",
            unit_suffix="°",
        )
        return {
            "prompt": prompt,
            "target_list": [f"{sum_plain}° | {reason}"],
            "steps": steps,
            "diagram": diagram,
            "sr_spec": sr_spec,
            "mc_options": mc_options,
            "correct_opt": correct_opt,
            "misconceptions": misconceptions,
            "socratic": socratic,
            "extra_params": {"require_degree_symbol": True, "answer_unit": "°"},
            "retry_spec": retry_spec,
            "accepted_setups": accepted_setups,
            "accepted_reasons": alt_reasons,
        }

    if task_id == "polygon_find_n_from_sum_sr":
        n, tri_count, total_s, sum_disp = (
            int(params["n"]),
            int(params["tri_count"]),
            int(params["S"]),
            params["sum_disp"],
        )
        reason = "sum of int. ∠s of n-gon = (n - 2) × 180°"
        if params.get("sub_variant") == "convex":
            prompt = (
                f"The interior angles of a convex polygon add up to ${sum_disp}^\\circ$. "
                "Determine the number of sides $n$ and select the SA CAPS reason."
            )
        else:
            prompt = (
                f"The sum of the interior angles of a polygon is ${sum_disp}^\\circ$. "
                "Find the number of sides $n$ and select the SA CAPS reason."
            )
        steps = [
            f"$(n - 2) \\times 180^\\circ = {sum_disp}^\\circ \\ (\\text{{int. }}\\angle\\text{{s of }}n\\text{{-gon}})$",
            f"$n - 2 = {tri_count}$",
            f"$n = {n}$",
        ]
        bank = _build_reason_bank(reason, _POLY_REASONS_DISTRACTORS, rng)
        sr_spec = StatementReasonSpec(
            mode="single_step_reason",
            reason_bank=bank,
            rows=[
                StatementReasonRowPrompt(
                    row_id="r1",
                    statement_prefix_latex=r"$n =$",
                    statement_placeholder="Number of sides",
                    unit_suffix=None,
                )
            ],
        )
        mc_options, correct_opt = build_mc_options(
            str(n),
            [str(tri_count), str(n + 2), str(n - 1), str(n + 1)],
            rng,
            wrap_math=True,
        )
        misconceptions = {
            f"{tri_count} | {reason}": "Dividing by $180^\\circ$ gives $(n - 2)$, the number of triangles. Add $2$ to get the number of sides $n$.",
            f"{n + 2} | {reason}": f"Careful — you added $2$ twice! From $n - 2 = {tri_count}$, add $2$ only once to find $n$.",
        }
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex=f"Step 1: Divide ${sum_disp}^\\circ$ by $180^\\circ$ to find $n - 2$.",
                expected_sub_answer_exprs=[str(tri_count)],
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex=f"Step 2: Add $2$ to ${tri_count}$ to find $n$ and select the $n$-gon angle sum reason.",
                expected_sub_answer_exprs=[f"{n} | {reason}"],
            ),
        ]
        accepted_setups = [
            {"equation": f"(n - 2) * 180 = {total_s}", "reasons": [reason]},
            {"equation": f"180 * (n - 2) = {total_s}", "reasons": [reason]},
            {"equation": f"n - 2 = {total_s} / 180", "reasons": [reason]},
        ]
        retry_spec = _make_retry_spec(
            step1_label="Interior Angle Sum Equation & Reason",
            step1_eq=f"(n - 2) * 180 = {total_s}",
            step1_reason=reason,
            step2_label="Divide by 180°",
            step2_eq=f"n - 2 = {tri_count}",
            final_var="n",
            final_val_str=str(n),
            unit_suffix=None,
        )
        return {
            "prompt": prompt,
            "target_list": [f"{n} | {reason}"],
            "steps": steps,
            "diagram": diagram,
            "sr_spec": sr_spec,
            "mc_options": mc_options,
            "correct_opt": correct_opt,
            "misconceptions": misconceptions,
            "socratic": socratic,
            "extra_params": {"require_degree_symbol": False, "answer_unit": "sides"},
            "retry_spec": retry_spec,
            "accepted_setups": accepted_setups,
            "accepted_reasons": [reason],
        }

    if task_id == "regular_polygon_interior_sr":
        n, total_s, angle_val = int(params["n"]), int(params["S"]), int(params["angle_val"])
        sum_disp, poly_name, var = params["sum_disp"], params["poly_name"], params["unknown_var"]
        reason = "regular polygon: equal int. ∠s"
        prompt = (
            f"Calculate the size of one interior angle ${var}$ of a {poly_name} ($n = {n}$) "
            "and select the SA CAPS reason."
        )
        steps = [
            f"$S = ({n} - 2) \\times 180^\\circ \\quad (\\text{{int. }}\\angle\\text{{s of }}n\\text{{-gon}})$",
            f"$S = {sum_disp}^\\circ$",
            f"${var} = \\dfrac{{{sum_disp}^\\circ}}{{{n}}} \\ (\\text{{regular polygon: equal int. }}\\angle\\text{{s}})$",
            f"${var} = {angle_val}^\\circ$",
        ]
        bank = _build_reason_bank(reason, _POLY_REASONS_DISTRACTORS, rng)
        sr_spec = StatementReasonSpec(
            mode="single_step_reason",
            reason_bank=bank,
            rows=[
                StatementReasonRowPrompt(
                    row_id="r1",
                    statement_prefix_latex=f"${var} =$",
                    statement_placeholder="Angle in degrees (include °)",
                    unit_suffix="°",
                )
            ],
        )
        mc_options, correct_opt = build_mc_options(
            f"{angle_val}^\\circ",
            [f"{sum_disp}^\\circ", f"{180 - angle_val}^\\circ", f"{angle_val - 12}^\\circ", f"{angle_val + 10}^\\circ"],
            rng,
            wrap_math=True,
        )
        misconceptions = {
            f"{_fmt_sum_plain(total_s)}° | {reason}": f"You found the total interior sum ${sum_disp}^\\circ$. Divide by $n = {n}$ for one interior angle.",
            f"{180 - angle_val}° | {reason}": "Use $(n - 2) \\times 180^\\circ \\div n$ to calculate one interior angle.",
        }
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex=f"Step 1: Find the sum of all ${n}$ interior angles using $({n} - 2) \\times 180^\\circ$.",
                expected_sub_answer_exprs=[str(total_s)],
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex=f"Step 2: Divide ${sum_disp}^\\circ$ by ${n}$ and choose $\\text{{regular polygon: equal int. }}\\angle\\text{{s}}$.",
                expected_sub_answer_exprs=[f"{angle_val}° | {reason}"],
            ),
        ]
        alt_reasons = [reason, "sum of int. ∠s of n-gon = (n - 2) × 180°"]
        accepted_setups = [
            {"equation": f"{var} = ({n} - 2) * 180 / {n}", "reasons": alt_reasons},
            {"equation": f"{var} = {total_s} / {n}", "reasons": alt_reasons},
            {"equation": f"{n} * {var} = {total_s}", "reasons": alt_reasons},
        ]
        retry_spec = _make_retry_spec(
            step1_label="Regular Polygon Interior Angle & Reason",
            step1_eq=f"{var} = ({n} - 2) * 180 / {n}",
            step1_reason=reason,
            step2_label="Divide Interior Sum by n",
            step2_eq=f"{var} = {total_s} / {n}",
            final_var=var,
            final_val_str=f"{angle_val}°",
            unit_suffix="°",
        )
        return {
            "prompt": prompt,
            "target_list": [f"{angle_val}° | {reason}"],
            "steps": steps,
            "diagram": diagram,
            "sr_spec": sr_spec,
            "mc_options": mc_options,
            "correct_opt": correct_opt,
            "misconceptions": misconceptions,
            "socratic": socratic,
            "extra_params": {"require_degree_symbol": True, "answer_unit": "°"},
            "retry_spec": retry_spec,
            "accepted_setups": accepted_setups,
            "accepted_reasons": alt_reasons,
        }

    if task_id == "regular_polygon_algebraic_sr":
        n, int_ang, m, c, rhs_val, x_val = (
            int(params["n"]),
            int(params["int_ang"]),
            int(params["m"]),
            int(params["c"]),
            int(params["rhs_val"]),
            int(params["x_val"]),
        )
        poly_name, var = params["poly_name"], params["unknown_var"]
        reason = "regular polygon: equal int. ∠s"
        c_disp = _fmt_const_deg(c)
        c_num = f"+ {c}" if c > 0 else f"- {-c}"
        prompt = (
            f"One interior angle of a {poly_name} ($n = {n}$) is ${m}{var} {c_disp}$. "
            f"Solve for ${var}$ and select the SA CAPS reason."
        )
        steps = [
            f"Each interior angle of a {poly_name} is $\\dfrac{{({n} - 2) \\times 180^\\circ}}{{{n}}} = {int_ang}^\\circ$.",
            f"${m}{var} {c_disp} = {int_ang}^\\circ \\ (\\text{{regular polygon: equal int. }}\\angle\\text{{s}})$",
            f"${m}{var} = {rhs_val}^\\circ$",
            f"${var} = {x_val}^\\circ$",
        ]
        bank = _build_reason_bank(reason, _POLY_REASONS_DISTRACTORS, rng)
        sr_spec = StatementReasonSpec(
            mode="single_step_reason",
            reason_bank=bank,
            rows=[
                StatementReasonRowPrompt(
                    row_id="r1",
                    statement_prefix_latex=f"${var} =$",
                    statement_placeholder="Value in degrees (include °)",
                    unit_suffix="°",
                )
            ],
        )
        sign_trap = abs(int_ang + c) // m if abs(int_ang + c) % m == 0 else x_val + 8
        if sign_trap == x_val:
            sign_trap = x_val + 8
        mc_options, correct_opt = build_mc_options(
            f"{x_val}^\\circ",
            [f"{sign_trap}^\\circ", f"{rhs_val}^\\circ", f"{int_ang}^\\circ", f"{x_val + 6}^\\circ"],
            rng,
            wrap_math=True,
        )
        misconceptions = {
            f"{sign_trap}° | {reason}": "Check your balancing sign when moving the constant term across the equals sign.",
            f"{rhs_val}° | {reason}": f"Divide both sides of ${m}{var} = {rhs_val}^\\circ$ by ${m}$.",
        }
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex=f"Step 1: One interior angle of a {poly_name} is ${int_ang}^\\circ$. Set ${m}{var} {c_disp} = {int_ang}^\\circ$ and isolate ${m}{var}$.",
                expected_sub_answer_exprs=[f"{m}{var} = {rhs_val}"],
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex=f"Step 2: Divide ${rhs_val}$ by ${m}$ and choose $\\text{{regular polygon: equal int. }}\\angle\\text{{s}}$.",
                expected_sub_answer_exprs=[f"{x_val}° | {reason}"],
            ),
        ]
        total_s = (n - 2) * 180
        alt_reasons = [reason, "sum of int. ∠s of n-gon = (n - 2) × 180°"]
        accepted_setups = [
            {"equation": f"{m}{var} {c_num} = {int_ang}", "reasons": [reason]},
            {"equation": f"{n} * ({m}{var} {c_num}) = {total_s}", "reasons": alt_reasons},
        ]
        retry_spec = _make_retry_spec(
            step1_label="Regular Interior Angle Equation & Reason",
            step1_eq=f"{m}{var} {c_num} = {int_ang}",
            step1_reason=reason,
            step2_label="Isolate Variable Term",
            step2_eq=f"{m}{var} = {rhs_val}",
            final_var=var,
            final_val_str=f"{x_val}°",
            unit_suffix="°",
        )
        return {
            "prompt": prompt,
            "target_list": [f"{x_val}° | {reason}"],
            "steps": steps,
            "diagram": diagram,
            "sr_spec": sr_spec,
            "mc_options": mc_options,
            "correct_opt": correct_opt,
            "misconceptions": misconceptions,
            "socratic": socratic,
            "extra_params": {"require_degree_symbol": True, "answer_unit": "°"},
            "retry_spec": retry_spec,
            "accepted_setups": accepted_setups,
            "accepted_reasons": alt_reasons,
        }

    if task_id == "irregular_quad_missing_sr":
        letters = "".join(params["letters"])
        var = params["unknown_var"]
        a, b, c, known_sum, x_val = (
            int(params["a"]),
            int(params["b"]),
            int(params["c"]),
            int(params["known_sum"]),
            int(params["x_val"]),
        )
        reason = "sum of int. ∠s of quad = 360°"
        prompt = (
            f"Irregular quadrilateral ${letters}$ has interior angles ${a}^\\circ$, ${b}^\\circ$, "
            f"${c}^\\circ$, and ${var}$. Find ${var}$ and select the SA CAPS reason."
        )
        steps = [
            f"${a}^\\circ + {b}^\\circ + {c}^\\circ = {known_sum}^\\circ$",
            f"${var} + {known_sum}^\\circ = 360^\\circ \\quad (\\text{{sum of int. }}\\angle\\text{{s of quad}} = 360^\\circ)$",
            f"${var} = {x_val}^\\circ$",
        ]
        bank = _build_reason_bank(reason, _POLY_REASONS_DISTRACTORS, rng)
        sr_spec = StatementReasonSpec(
            mode="single_step_reason",
            reason_bank=bank,
            rows=[
                StatementReasonRowPrompt(
                    row_id="r1",
                    statement_prefix_latex=f"${var} =$",
                    statement_placeholder="Angle in degrees (include °)",
                    unit_suffix="°",
                )
            ],
        )
        mc_options, correct_opt = build_mc_options(
            f"{x_val}^\\circ",
            [f"{540 - known_sum}^\\circ", f"{known_sum}^\\circ", f"{abs(180 - known_sum)}^\\circ", f"{x_val + 10}^\\circ"],
            rng,
            wrap_math=True,
        )
        misconceptions = {
            f"{540 - known_sum}° | {reason}": "A quadrilateral has $4$ sides, so its interior angles add up to $360^\\circ$, not $540^\\circ$.",
            f"{known_sum}° | {reason}": f"Subtract the sum ${known_sum}^\\circ$ from $360^\\circ$ to find ${var}$.",
        }
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex=f"Step 1: Add the three given interior angles: ${a}^\\circ + {b}^\\circ + {c}^\\circ$.",
                expected_sub_answer_exprs=[str(known_sum)],
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex=f"Step 2: Subtract ${known_sum}^\\circ$ from $360^\\circ$ and select the quadrilateral interior sum reason.",
                expected_sub_answer_exprs=[f"{x_val}° | {reason}"],
            ),
        ]
        alt_reasons = [reason, "sum of int. ∠s of n-gon = (n - 2) × 180°"]
        accepted_setups = [
            {"equation": f"{var} + {a} + {b} + {c} = 360", "reasons": alt_reasons},
            {"equation": f"{var} + {known_sum} = 360", "reasons": alt_reasons},
            {"equation": f"{var} = 360 - {known_sum}", "reasons": alt_reasons},
        ]
        retry_spec = _make_retry_spec(
            step1_label="Quadrilateral Sum Equation & Reason",
            step1_eq=f"{var} + {a} + {b} + {c} = 360",
            step1_reason=reason,
            step2_label="Subtract Known Angles",
            step2_eq=f"{var} = 360 - {known_sum}",
            final_var=var,
            final_val_str=f"{x_val}°",
            unit_suffix="°",
        )
        return {
            "prompt": prompt,
            "target_list": [f"{x_val}° | {reason}"],
            "steps": steps,
            "diagram": diagram,
            "sr_spec": sr_spec,
            "mc_options": mc_options,
            "correct_opt": correct_opt,
            "misconceptions": misconceptions,
            "socratic": socratic,
            "extra_params": {"require_degree_symbol": True, "answer_unit": "°"},
            "retry_spec": retry_spec,
            "accepted_setups": accepted_setups,
            "accepted_reasons": alt_reasons,
        }

    if task_id == "irregular_pentagon_missing_sr":
        letters = "".join(params["letters"])
        var = params["unknown_var"]
        a, b, c, d, known_sum, x_val = (
            int(params["a"]),
            int(params["b"]),
            int(params["c"]),
            int(params["d"]),
            int(params["known_sum"]),
            int(params["x_val"]),
        )
        reason = "sum of int. ∠s of pentagon = 540°"
        prompt = (
            f"Irregular pentagon ${letters}$ has four angles of ${a}^\\circ$, ${b}^\\circ$, "
            f"${c}^\\circ$, and ${d}^\\circ$. Find the fifth angle ${var}$ with reason."
        )
        steps = [
            f"${a}^\\circ + {b}^\\circ + {c}^\\circ + {d}^\\circ = {known_sum}^\\circ$",
            f"${var} + {known_sum}^\\circ = 540^\\circ \\quad (\\text{{sum of int. }}\\angle\\text{{s of pentagon}} = 540^\\circ)$",
            f"${var} = {x_val}^\\circ$",
        ]
        bank = _build_reason_bank(reason, _POLY_REASONS_DISTRACTORS, rng)
        sr_spec = StatementReasonSpec(
            mode="single_step_reason",
            reason_bank=bank,
            rows=[
                StatementReasonRowPrompt(
                    row_id="r1",
                    statement_prefix_latex=f"${var} =$",
                    statement_placeholder="Angle in degrees (include °)",
                    unit_suffix="°",
                )
            ],
        )
        trap_720 = 720 - known_sum
        mc_options, correct_opt = build_mc_options(
            f"{x_val}^\\circ",
            [f"{trap_720}^\\circ", f"{known_sum}^\\circ", f"{abs(360 - known_sum)}^\\circ", f"{x_val + 10}^\\circ"],
            rng,
            wrap_math=True,
        )
        misconceptions = {
            f"{trap_720}° | {reason}": "A pentagon has $5$ sides, so its interior angles sum to $(5 - 2) \\times 180^\\circ = 540^\\circ$, not $720^\\circ$.",
            f"{known_sum}° | {reason}": f"Subtract the four-angle total ${known_sum}^\\circ$ from $540^\\circ$ to find ${var}$.",
        }
        socratic = [
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex=f"Step 1: Add all four given angles: ${a}^\\circ + {b}^\\circ + {c}^\\circ + {d}^\\circ$.",
                expected_sub_answer_exprs=[str(known_sum)],
            ),
            SocraticStepServerOnly(
                step_index=1,
                hint_sa_latex=f"Step 2: Subtract ${known_sum}^\\circ$ from $540^\\circ$ and select the pentagon interior sum reason.",
                expected_sub_answer_exprs=[f"{x_val}° | {reason}"],
            ),
        ]
        alt_reasons = [reason, "sum of int. ∠s of n-gon = (n - 2) × 180°"]
        accepted_setups = [
            {"equation": f"{var} + {a} + {b} + {c} + {d} = 540", "reasons": alt_reasons},
            {"equation": f"{var} + {known_sum} = 540", "reasons": alt_reasons},
            {"equation": f"{var} = 540 - {known_sum}", "reasons": alt_reasons},
        ]
        retry_spec = _make_retry_spec(
            step1_label="Pentagon Sum Equation & Reason",
            step1_eq=f"{var} + {a} + {b} + {c} + {d} = 540",
            step1_reason=reason,
            step2_label="Subtract Known Angles",
            step2_eq=f"{var} = 540 - {known_sum}",
            final_var=var,
            final_val_str=f"{x_val}°",
            unit_suffix="°",
        )
        return {
            "prompt": prompt,
            "target_list": [f"{x_val}° | {reason}"],
            "steps": steps,
            "diagram": diagram,
            "sr_spec": sr_spec,
            "mc_options": mc_options,
            "correct_opt": correct_opt,
            "misconceptions": misconceptions,
            "socratic": socratic,
            "extra_params": {"require_degree_symbol": True, "answer_unit": "°"},
            "retry_spec": retry_spec,
            "accepted_setups": accepted_setups,
            "accepted_reasons": alt_reasons,
        }

    # irregular_quad_algebraic_sr
    letters = "".join(params["letters"])
    var = params["unknown_var"]
    x_val, c1, c2, a, b, const_sum, rhs_val = (
        int(params["x_val"]),
        int(params["c1"]),
        int(params["c2"]),
        int(params["a"]),
        int(params["b"]),
        int(params["const_sum"]),
        int(params["rhs_val"]),
    )
    reason = "sum of int. ∠s of quad = 360°"
    prompt = (
        f"Irregular quadrilateral ${letters}$ has interior angles $2{var} + {c1}^\\circ$, "
        f"${var} + {c2}^\\circ$, ${a}^\\circ$, and ${b}^\\circ$. Solve for ${var}$ with reason."
    )
    steps = [
        f"${a}^\\circ + {b}^\\circ + {c1}^\\circ + {c2}^\\circ = {const_sum}^\\circ$",
        f"$3{var} + {const_sum}^\\circ = 360^\\circ \\quad (\\text{{sum of int. }}\\angle\\text{{s of quad}} = 360^\\circ)$",
        f"$3{var} = {rhs_val}^\\circ$",
        f"${var} = {x_val}^\\circ$",
    ]
    bank = _build_reason_bank(reason, _POLY_REASONS_DISTRACTORS, rng)
    sr_spec = StatementReasonSpec(
        mode="single_step_reason",
        reason_bank=bank,
        rows=[
            StatementReasonRowPrompt(
                row_id="r1",
                statement_prefix_latex=f"${var} =$",
                statement_placeholder="Value in degrees (include °)",
                unit_suffix="°",
            )
        ],
    )
    mc_options, correct_opt = build_mc_options(
        f"{x_val}^\\circ",
        [f"{rhs_val}^\\circ", f"{int(params['ang1'])}^\\circ", f"{x_val + 8}^\\circ", f"{x_val - 6}^\\circ"],
        rng,
        wrap_math=True,
    )
    misconceptions = {
        f"{rhs_val}° | {reason}": f"Remember to divide both sides of $3{var} = {rhs_val}^\\circ$ by $3$.",
        f"{int(params['ang1'])}° | {reason}": f"Solve for ${var}$ itself rather than $2{var} + {c1}^\\circ$.",
    }
    socratic = [
        SocraticStepServerOnly(
            step_index=0,
            hint_sa_latex=f"Step 1: Sum all four angles to $360^\\circ$ and collect like terms to get $3{var} = {rhs_val}$.",
            expected_sub_answer_exprs=[f"3{var} = {rhs_val}"],
        ),
        SocraticStepServerOnly(
            step_index=1,
            hint_sa_latex=f"Step 2: Divide ${rhs_val}$ by $3$ and choose the quadrilateral interior sum reason.",
            expected_sub_answer_exprs=[f"{x_val}° | {reason}"],
        ),
    ]
    alt_reasons = [reason, "sum of int. ∠s of n-gon = (n - 2) × 180°"]
    accepted_setups = [
        {"equation": f"2{var} + {c1} + {var} + {c2} + {a} + {b} = 360", "reasons": alt_reasons},
        {"equation": f"3{var} + {const_sum} = 360", "reasons": alt_reasons},
        {"equation": f"3{var} = {rhs_val}", "reasons": alt_reasons},
    ]
    retry_spec = _make_retry_spec(
        step1_label="Quadrilateral Sum Equation & Reason",
        step1_eq=f"3{var} + {const_sum} = 360",
        step1_reason=reason,
        step2_label="Isolate 3x",
        step2_eq=f"3{var} = {rhs_val}",
        final_var=var,
        final_val_str=f"{x_val}°",
        unit_suffix="°",
    )
    return {
        "prompt": prompt,
        "target_list": [f"{x_val}° | {reason}"],
        "steps": steps,
        "diagram": diagram,
        "sr_spec": sr_spec,
        "mc_options": mc_options,
        "correct_opt": correct_opt,
        "misconceptions": misconceptions,
        "socratic": socratic,
        "extra_params": {"require_degree_symbol": True, "answer_unit": "°"},
        "retry_spec": retry_spec,
        "accepted_setups": accepted_setups,
        "accepted_reasons": alt_reasons,
    }


def _build_worked_example(
    task_id: str,
    we_params: dict[str, Any],
    seed: int,
    spec_title: str,
) -> Any:
    diagram = _build_diagram(task_id, we_params, seed)

    if task_id == "polygon_interior_sum_sr":
        n, tri_count, total_s = int(we_params["n"]), int(we_params["tri_count"]), int(we_params["S"])
        poly_name = we_params["poly_name"]
        diag_ids = [s["id"] for s in diagram["segments"] if str(s.get("id", "")).startswith("seg_diag_")]
        side_ids = [s["id"] for s in diagram["segments"] if str(s.get("id", "")).startswith("seg_side_")][:3]
        return build_geometry_worked_example(
            rule_summary_sa_latex=_RULE_SUMMARY,
            example_prompt_sa_latex=(
                f"Split a {poly_name} ($n = {n}$) into triangles from one vertex. "
                "Calculate its interior angle sum $S$ and select the SA CAPS reason."
            ),
            solution_steps=[
                f"$S = ({n} - 2) \\times 180^\\circ$ (sum of int. $\\angle$s of $n$-gon)",
                f"$S = {tri_count} \\times 180$",
            ],
            step_labels=[
                "Substitute n into (n - 2) × 180°",
                "Multiply the triangle count by 180°",
            ],
            step_highlight_ids=[side_ids, diag_ids or side_ids],
            faded_step_prompt_latex=r"$S = \square^\circ$",
            faded_step_canonical_answer=str(total_s),
            notebook_title=spec_title,
            diagram_spec=diagram,
        )

    if task_id == "polygon_find_n_from_sum_sr":
        n, tri_count, sum_disp = int(we_params["n"]), int(we_params["tri_count"]), we_params["sum_disp"]
        if we_params.get("sub_variant") == "convex":
            ex_prompt = (
                f"The interior angles of a convex polygon add up to ${sum_disp}^\\circ$. "
                "Determine the number of sides $n$ and select the SA CAPS reason."
            )
        else:
            ex_prompt = (
                f"The sum of the interior angles of a polygon is ${sum_disp}^\\circ$. "
                "Find the number of sides $n$ and select the SA CAPS reason."
            )
        return build_geometry_worked_example(
            rule_summary_sa_latex=_RULE_SUMMARY,
            example_prompt_sa_latex=ex_prompt,
            solution_steps=[
                f"$(n - 2) \\times 180^\\circ = {sum_disp}^\\circ$ (sum of int. $\\angle$s of $n$-gon)",
                f"$n - 2 = {tri_count}$",
            ],
            step_labels=[
                "Set the interior angle sum formula equal to the total",
                "Divide both sides by 180° to find the triangle count",
            ],
            step_highlight_ids=[["seg_side_0", "seg_side_1"], ["seg_diag_1", "seg_diag_2"]],
            faded_step_prompt_latex=r"$n = \square$",
            faded_step_canonical_answer=str(n),
            notebook_title=spec_title,
            diagram_spec=diagram,
        )

    if task_id == "regular_polygon_interior_sr":
        n, total_s, angle_val = int(we_params["n"]), int(we_params["S"]), int(we_params["angle_val"])
        sum_disp, poly_name, var = we_params["sum_disp"], we_params["poly_name"], we_params["unknown_var"]
        return build_geometry_worked_example(
            rule_summary_sa_latex=_RULE_SUMMARY,
            example_prompt_sa_latex=(
                f"Calculate the size of one interior angle ${var}$ of a {poly_name} ($n = {n}$) "
                "and select the SA CAPS reason."
            ),
            solution_steps=[
                f"$S = ({n} - 2) \\times 180^\\circ = {sum_disp}^\\circ$ (int. $\\angle$s of $n$-gon)",
                f"${var} = \\dfrac{{{total_s}}}{{{n}}}$",
            ],
            step_labels=[
                "Calculate the total interior angle sum first",
                "Divide equally among all n equal interior angles",
            ],
            step_highlight_ids=[["seg_side_0", "seg_side_1"], ["ang_interior"]],
            faded_step_prompt_latex=f"${var} = \\square^\\circ$",
            faded_step_canonical_answer=str(angle_val),
            notebook_title=spec_title,
            diagram_spec=diagram,
        )

    if task_id == "regular_polygon_algebraic_sr":
        n, int_ang, m, c, rhs_val, x_val = (
            int(we_params["n"]),
            int(we_params["int_ang"]),
            int(we_params["m"]),
            int(we_params["c"]),
            int(we_params["rhs_val"]),
            int(we_params["x_val"]),
        )
        poly_name, var = we_params["poly_name"], we_params["unknown_var"]
        return build_geometry_worked_example(
            rule_summary_sa_latex=_RULE_SUMMARY,
            example_prompt_sa_latex=(
                f"One interior angle of a {poly_name} ($n = {n}$) is ${m}{var} {_fmt_const_deg(c)}$. "
                f"Solve for ${var}$ and select the SA CAPS reason."
            ),
            solution_steps=[
                f"${m}{var} {_fmt_const_deg(c)} = {int_ang}^\\circ$ (regular polygon: equal int. $\\angle$s)",
                f"${m}{var} = {rhs_val}$",
            ],
            step_labels=[
                "Equate the angle expression to one regular interior angle",
                "Isolate the variable term",
            ],
            step_highlight_ids=[["seg_side_0", "ang_interior"], ["ang_interior"]],
            faded_step_prompt_latex=f"${var} = \\square^\\circ$",
            faded_step_canonical_answer=str(x_val),
            notebook_title=spec_title,
            diagram_spec=diagram,
        )

    if task_id == "irregular_quad_missing_sr":
        letters = "".join(we_params["letters"])
        var = we_params["unknown_var"]
        a, b, c, known_sum, x_val = (
            int(we_params["a"]),
            int(we_params["b"]),
            int(we_params["c"]),
            int(we_params["known_sum"]),
            int(we_params["x_val"]),
        )
        return build_geometry_worked_example(
            rule_summary_sa_latex=_RULE_SUMMARY,
            example_prompt_sa_latex=(
                f"Irregular quadrilateral ${letters}$ has interior angles ${a}^\\circ$, ${b}^\\circ$, "
                f"${c}^\\circ$, and ${var}$. Find ${var}$ and select the SA CAPS reason."
            ),
            solution_steps=[
                f"${var} + {a}^\\circ + {b}^\\circ + {c}^\\circ = 360^\\circ$ (sum of int. $\\angle$s of quad $= 360^\\circ$)",
                f"${var} = 360 - {known_sum}$",
            ],
            step_labels=[
                "Sum all four quadrilateral angles to 360°",
                "Subtract the sum of the three known angles from 360°",
            ],
            step_highlight_ids=[["ang_0", "ang_1", "ang_2", "ang_3"], ["ang_3"]],
            faded_step_prompt_latex=f"${var} = \\square^\\circ$",
            faded_step_canonical_answer=str(x_val),
            notebook_title=spec_title,
            diagram_spec=diagram,
        )

    if task_id == "irregular_pentagon_missing_sr":
        letters = "".join(we_params["letters"])
        var = we_params["unknown_var"]
        a, b, c, d, known_sum, x_val = (
            int(we_params["a"]),
            int(we_params["b"]),
            int(we_params["c"]),
            int(we_params["d"]),
            int(we_params["known_sum"]),
            int(we_params["x_val"]),
        )
        return build_geometry_worked_example(
            rule_summary_sa_latex=_RULE_SUMMARY,
            example_prompt_sa_latex=(
                f"Irregular pentagon ${letters}$ has four angles of ${a}^\\circ$, ${b}^\\circ$, "
                f"${c}^\\circ$, and ${d}^\\circ$. Find the fifth angle ${var}$ with reason."
            ),
            solution_steps=[
                f"${var} + {a}^\\circ + {b}^\\circ + {c}^\\circ + {d}^\\circ = 540^\\circ$ (sum of int. $\\angle$s of pentagon $= 540^\\circ$)",
                f"${var} = 540 - {known_sum}$",
            ],
            step_labels=[
                "Sum all five pentagon interior angles to 540°",
                "Subtract the four known angles from 540°",
            ],
            step_highlight_ids=[["ang_0", "ang_1", "ang_2", "ang_3", "ang_4"], ["ang_4"]],
            faded_step_prompt_latex=f"${var} = \\square^\\circ$",
            faded_step_canonical_answer=str(x_val),
            notebook_title=spec_title,
            diagram_spec=diagram,
        )

    # irregular_quad_algebraic_sr
    letters = "".join(we_params["letters"])
    var = we_params["unknown_var"]
    x_val, c1, c2, a, b, const_sum, rhs_val = (
        int(we_params["x_val"]),
        int(we_params["c1"]),
        int(we_params["c2"]),
        int(we_params["a"]),
        int(we_params["b"]),
        int(we_params["const_sum"]),
        int(we_params["rhs_val"]),
    )
    return build_geometry_worked_example(
        rule_summary_sa_latex=_RULE_SUMMARY,
        example_prompt_sa_latex=(
            f"Irregular quadrilateral ${letters}$ has interior angles $2{var} + {c1}^\\circ$, "
            f"${var} + {c2}^\\circ$, ${a}^\\circ$, and ${b}^\\circ$. Solve for ${var}$ with reason."
        ),
        solution_steps=[
            f"$3{var} + {const_sum}^\\circ = 360^\\circ$ (sum of int. $\\angle$s of quad $= 360^\\circ$)",
            f"$3{var} = {rhs_val}$",
        ],
        step_labels=[
            "Sum all four interior angles to 360° and collect like terms",
            "Subtract the constant sum from 360°",
        ],
        step_highlight_ids=[["ang_0", "ang_1", "ang_2", "ang_3"], ["ang_0", "ang_1"]],
        faded_step_prompt_latex=f"${var} = \\square^\\circ$",
        faded_step_canonical_answer=str(x_val),
        notebook_title=spec_title,
        diagram_spec=diagram,
    )


@register_node_generator(NODE_ID)
class InteriorAnglesOfPolygonsGenerator(QuestionGenerator):
    """Atomic micro-generator for gr9_ssg_014: Interior Angles of Polygons."""

    def generate(
        self,
        node: NodeRecord,
        cognitive_level: int = 2,
        seed: int | None = None,
        is_placement_mc: bool = False,
    ) -> GeneratedProblemBundle:
        spec = load_node_spec(NODE_ID)
        eff_seed = seed if seed is not None else random.randint(1, 10_000)
        rng = make_rng(NODE_ID, cognitive_level, eff_seed)
        task_id, sub_variant, occ = select_cycled_slot(_TIER_SLOTS, cognitive_level, eff_seed, rng)
        task = find_task_by_id(spec, task_id, NODE_ID)

        params = _sample_task_params(task_id, rng, seed=eff_seed, sub_variant=sub_variant, occ=occ)
        rendered = _render_problem(task_id, params, rng, seed=eff_seed)
        if rendered.get("extra_params"):
            params = {**params, **rendered["extra_params"]}
        if rendered.get("retry_spec") is not None:
            params["retry_working_spec"] = rendered["retry_spec"]
        if rendered.get("accepted_setups") is not None:
            params["accepted_setups"] = rendered["accepted_setups"]
        if rendered.get("accepted_reasons") is not None:
            params["accepted_reasons"] = rendered["accepted_reasons"]

        we_params = params
        for retry in range(1, 25):
            cand_rng = make_rng(NODE_ID, cognitive_level, eff_seed, salt=751 + retry * 23)
            cand = _sample_task_params(
                task_id,
                cand_rng,
                seed=eff_seed + 19 + retry,
                sub_variant=sub_variant,
                occ=occ + 3 + retry,
            )
            if cand != params and cand.get("x_val") != params.get("x_val"):
                we_params = cand
                break

        reason_suffix = (
            rendered["target_list"][0].split("|", 1)[1].strip()
            if rendered["sr_spec"] is not None and "|" in rendered["target_list"][0]
            else None
        )
        misconceptions = sanitize_geometry_misconceptions(
            rendered["misconceptions"],
            canonical_expr_strings=rendered["target_list"],
            socratic_steps=rendered["socratic"],
            fallback_base=int(params.get("x_val", 90)),
            reason_suffix=reason_suffix,
        )

        worked_example = _build_worked_example(
            task_id,
            we_params,
            seed=eff_seed + 800,
            spec_title=spec["title"],
        )

        return build_spec_bundle(
            node_id=NODE_ID,
            cognitive_level=cognitive_level,
            seed=seed,
            task=task,
            params=params,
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
            statement_reason_spec=rendered["sr_spec"],
            retry_working_spec=rendered.get("retry_spec"),
            accepted_setups=rendered.get("accepted_setups"),
            accepted_reasons=rendered.get("accepted_reasons"),
        )
