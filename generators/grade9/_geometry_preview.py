"""Six analytically solved, multi-topology Grade 9 Euclidean Geometry preview builders & contact sheet.

Used by ``GET /v1/dev/geometry-preview`` and ``GET /v1/dev/geometry-preview/sheet``
to verify ``diagram_spec`` v1 (+ additive optional v1.1 fields) rendering, analytic
mathematical honesty, SA CAPS & ATP alignment, full 360° orientation variety,
Jordan-curve-safe leader-line placement, and AABB collision/bounds/degeneracy
invariants across arbitrary seeds.
"""

from __future__ import annotations

import math
import random
from collections.abc import Callable, Iterable
from decimal import Decimal
from typing import Any

from app.generators.spec_engine import round_half_up

from generators.grade9._geometry import (
    Point2D,
    build_diagram_spec,
    compute_angle_degrees,
    convex_polygon_vertices,
    deg_to_rad,
    format_sa_angle_label,
    format_sa_length_label,
    intersect_lines,
    make_angle,
    make_point,
    make_polygon,
    make_segment,
    parallel_through,
    point_on_ray,
    reflect_point_across_line,
    rotate_point,
    solve_triangle_aas,
    solve_triangle_sas,
    solve_triangle_sss,
    transform_diagram_spec,
    vec_add,
    vec_scale,
    vec_sub,
    vec_unit,
)
from generators.grade9._geometry_layout import (
    build_validated_diagram,
    diagram_shape_orientation_fingerprint,
    diagram_structural_fingerprint,
    validate_diagram_spec,
)

# ---------------------------------------------------------------------------
# Letter-Set Pools & Algebraic Expression Pools (Distinct SA CAPS Naming)
# ---------------------------------------------------------------------------

_PARALLEL_LETTER_SETS: tuple[tuple[str, ...], ...] = (
    ("A", "B", "C", "D", "E", "F", "P", "Q", "R"),
    ("K", "L", "M", "N", "G", "H", "R", "S", "T"),
    ("E", "F", "G", "H", "J", "K", "P", "Q", "M"),
    ("W", "X", "Y", "Z", "U", "V", "M", "N", "P"),
    ("D", "E", "F", "G", "H", "J", "S", "T", "U"),
)

_TRIANGLE_LETTER_SETS: tuple[tuple[str, str, str, str], ...] = (
    ("A", "B", "C", "D"),
    ("P", "Q", "R", "S"),
    ("K", "L", "M", "N"),
    ("D", "E", "F", "G"),
    ("X", "Y", "Z", "W"),
)

_QUAD_LETTER_SETS: tuple[tuple[str, str, str, str, str], ...] = (
    ("A", "B", "C", "D", "O"),
    ("P", "Q", "R", "S", "M"),
    ("K", "L", "M", "N", "O"),
    ("E", "F", "G", "H", "T"),
    ("W", "X", "Y", "Z", "E"),
)

_CONGRUENCE_FIVE_LETTERS: tuple[tuple[str, str, str, str, str], ...] = (
    ("A", "B", "O", "C", "D"),
    ("P", "Q", "M", "R", "S"),
    ("K", "L", "E", "N", "T"),
    ("D", "E", "O", "F", "G"),
    ("W", "X", "C", "Y", "Z"),
)

_SIX_VERTEX_LETTERS: tuple[tuple[str, str, str, str, str, str], ...] = (
    ("A", "B", "C", "D", "E", "F"),
    ("P", "Q", "R", "S", "T", "U"),
    ("K", "L", "M", "N", "R", "S"),
    ("D", "E", "F", "G", "H", "J"),
    ("X", "Y", "Z", "L", "M", "N"),
)

_POLYGON_LETTER_SETS: tuple[tuple[str, ...], ...] = (
    ("A", "B", "C", "D", "E", "F", "G", "H", "K"),
    ("P", "Q", "R", "S", "T", "U", "V", "W", "X"),
    ("K", "L", "M", "N", "P", "Q", "R", "S", "T"),
    ("D", "E", "F", "G", "H", "J", "K", "L", "M"),
    ("R", "S", "T", "U", "V", "W", "X", "Y", "Z"),
)

_UNKNOWN_VARIABLE_POOL: tuple[str, ...] = ("x", "y", "k", "a", "m")

_ALGEBRAIC_ANGLE_TEMPLATES: tuple[str, ...] = (
    "2{v} + 10°",
    "3{v} - 15°",
    "{v} + 25°",
    "2{v} - 5°",
    "{v} + 30°",
    "2{v} + 20°",
)


class UnknownConceptError(ValueError):
    """Raised when a requested geometry preview concept_id is not registered."""


def _pick_safe_variable(
    rng: random.Random,
    vertex_letters: Iterable[str],
    preferred: tuple[str, ...] = _UNKNOWN_VARIABLE_POOL,
) -> str:
    """Select an unknown variable letter excluding any vertex letter (case-insensitively)."""
    used_lower = {ch.strip().lower() for ch in vertex_letters if ch and ch.strip()}
    candidates = [v for v in preferred if v.lower() not in used_lower]
    if not candidates:
        candidates = [v for v in _UNKNOWN_VARIABLE_POOL if v.lower() not in used_lower]
    if not candidates:
        candidates = [v for v in ("p", "q", "r", "t", "n") if v.lower() not in used_lower]
    return rng.choice(candidates)


def _pick_safe_algebraic_angle_expr(index: int, var: str) -> str:
    """Format an algebraic angle expression using a vertex-safe variable letter."""
    template = _ALGEBRAIC_ANGLE_TEMPLATES[index % len(_ALGEBRAIC_ANGLE_TEMPLATES)]
    return template.format(v=var)


def _attempt_rng(seed: int, attempt: int) -> random.Random:
    """Create a deterministic RNG scoped cleanly to ``(seed, attempt)``."""
    return random.Random(seed * 1009 + attempt * 97 + 17)


def _stratified_rotation(seed: int, attempt: int, rng: random.Random) -> float:
    """Spread orientations evenly across the full 0°-360° circle for consecutive seeds."""
    base = ((seed - 1) * 37 + attempt * 23) % 360
    return (float(base) + rng.uniform(-8.0, 8.0)) % 360.0


def _pick_topology(topologies: tuple[str, ...], seed: int) -> str:
    """Deterministically cycle through every topology evenly across consecutive seeds."""
    return topologies[(seed - 1) % len(topologies)]


def _topology_cycle_index(seed: int, num_topologies: int) -> int:
    """Return the per-topology occurrence index so pools vary evenly within each topology."""
    return max(0, (seed - 1) // max(1, num_topologies))


def _outward_seg_offset(p1: Point2D, p2: Point2D, interior_ref: Point2D, dist: float = 18.0) -> Point2D:
    """Return a midpoint normal offset pointing away from ``interior_ref``."""
    mid = ((p1[0] + p2[0]) / 2.0, (p1[1] + p2[1]) / 2.0)
    u = vec_unit(vec_sub(p2, p1))
    n1 = (-u[1], u[0])
    n2 = (u[1], -u[0])
    away = vec_sub(mid, interior_ref)
    normal = n1 if (n1[0] * away[0] + n1[1] * away[1]) >= 0.0 else n2
    return (normal[0] * dist, normal[1] * dist)


# ---------------------------------------------------------------------------
# 1. Parallel Lines and Transversals (4 Analytic Topologies)
# ---------------------------------------------------------------------------

_PARALLEL_TOPOLOGIES: tuple[str, ...] = (
    "two_parallels_transversal",
    "three_parallels_transversal",
    "triangle_between_parallels",
    "zigzag_crook",
)


def _build_parallel_transversal_with_meta(seed: int) -> tuple[dict[str, Any], str]:
    topology = _pick_topology(_PARALLEL_TOPOLOGIES, seed)

    def _candidate(s: int, attempt: int) -> dict[str, Any]:
        rng = _attempt_rng(s, attempt)
        topo_idx = _topology_cycle_index(s, len(_PARALLEL_TOPOLOGIES))
        letters = _PARALLEL_LETTER_SETS[(topo_idx + s + attempt) % len(_PARALLEL_LETTER_SETS)]
        a_l, b_l, c_l, d_l, e_l, f_l, p_l, q_l, r_l = letters
        rot_deg = _stratified_rotation(s, attempt, rng)
        flip_x = bool((s + attempt) % 2 == 1)
        flip_y = bool(((s // 2) + attempt) % 2 == 1)

        if topology == "two_parallels_transversal":
            var = _pick_safe_variable(rng, (a_l, b_l, c_l, d_l, p_l, q_l))
            gap = rng.uniform(78.0, 96.0)
            half_span = rng.uniform(108.0, 124.0)
            # Keep numbered sub-angle mode cleanly on wide sectors (>= 60°) to avoid crowding.
            use_sublabels = bool((topo_idx + attempt) % 2 == 1)
            phi_deg = rng.randint(60, 74) if use_sublabels else rng.randint(50, 74)
            cx, cy = 210.0, 130.0
            top_y, bot_y = cy - gap / 2.0, cy + gap / 2.0

            a_pt = (cx - half_span, top_y)
            b_pt = (cx + half_span, top_y)
            c_pt = (cx - half_span, bot_y)
            d_pt = (cx + half_span, bot_y)

            trans_dir = point_on_ray((0.0, 0.0), float(phi_deg), 1.0)
            t_far_1 = vec_sub((cx, cy), vec_scale(trans_dir, 140.0))
            t_far_2 = vec_add((cx, cy), vec_scale(trans_dir, 140.0))
            p_pt = intersect_lines(a_pt, b_pt, t_far_1, t_far_2)
            q_pt = intersect_lines(c_pt, d_pt, t_far_1, t_far_2)
            assert p_pt is not None and q_pt is not None

            t_ext = rng.uniform(36.0, 46.0)
            t1_pt = vec_sub(p_pt, vec_scale(trans_dir, t_ext))
            t2_pt = vec_add(q_pt, vec_scale(trans_dir, t_ext))

            points = {
                a_l: make_point(*a_pt, a_l, show_dot=False),
                b_l: make_point(*b_pt, b_l, show_dot=False),
                c_l: make_point(*c_pt, c_l, show_dot=False),
                d_l: make_point(*d_pt, d_l, show_dot=False),
                p_l: make_point(*p_pt, p_l, show_dot=True),
                q_l: make_point(*q_pt, q_l, show_dot=True),
                "T1": make_point(*t1_pt, "", show_dot=False),
                "T2": make_point(*t2_pt, "", show_dot=False),
            }
            segments = [
                make_segment(a_l, b_l, arrows="both", parallel_marks=1, seg_id="seg_parallel_1"),
                make_segment(c_l, d_l, arrows="both", parallel_marks=1, seg_id="seg_parallel_2"),
                make_segment("T1", "T2", arrows="both", seg_id="seg_transversal"),
            ]

            pair_mode = ("corresponding", "alternate", "co-interior")[(topo_idx + attempt) % 3]
            exact_phi = compute_angle_degrees(p_pt, b_pt, q_pt)
            exact_supp = 180.0 - exact_phi
            use_alg = bool((topo_idx // 2) % 2 == 1) and not use_sublabels
            alg_expr = _pick_safe_algebraic_angle_expr(topo_idx + attempt, var)

            if pair_mode == "corresponding":
                lbl_1 = format_sa_angle_label(exact_phi, 0) if not use_alg else alg_expr
                lbl_2 = var if not use_alg else format_sa_angle_label(exact_phi, 0)
                if use_sublabels:
                    angles = [
                        make_angle(
                            p_l, b_l, q_l, radius=24.0, label=lbl_1, sub_label="1",
                            highlight=True, angle_id="ang_p1",
                        ),
                        make_angle(
                            p_l, a_l, q_l, radius=22.0, sub_label="2",
                            highlight=False, angle_id="ang_p2",
                        ),
                        make_angle(
                            q_l, d_l, "T2", radius=24.0, label=lbl_2, sub_label="1",
                            highlight=True, angle_id="ang_q1",
                        ),
                    ]
                else:
                    angles = [
                        make_angle(
                            p_l, b_l, q_l, radius=24.0, label=lbl_1,
                            highlight=True, angle_id="ang_p1",
                        ),
                        make_angle(
                            q_l, d_l, "T2", radius=24.0, label=lbl_2,
                            highlight=True, angle_id="ang_q1",
                        ),
                    ]
                pair_desc = "corresponding angles"
            elif pair_mode == "alternate":
                lbl_1 = format_sa_angle_label(exact_phi, 0) if not use_alg else alg_expr
                lbl_2 = var if not use_alg else format_sa_angle_label(exact_phi, 0)
                if use_sublabels:
                    angles = [
                        make_angle(
                            p_l, b_l, q_l, radius=24.0, label=lbl_1, sub_label="1",
                            highlight=True, angle_id="ang_p1",
                        ),
                        make_angle(
                            p_l, a_l, q_l, radius=22.0, sub_label="2",
                            highlight=False, angle_id="ang_p2",
                        ),
                        make_angle(
                            q_l, c_l, p_l, radius=24.0, label=lbl_2, sub_label="2",
                            highlight=True, angle_id="ang_q2",
                        ),
                    ]
                else:
                    angles = [
                        make_angle(
                            p_l, b_l, q_l, radius=24.0, label=lbl_1,
                            highlight=True, angle_id="ang_p1",
                        ),
                        make_angle(
                            q_l, c_l, p_l, radius=24.0, label=lbl_2,
                            highlight=True, angle_id="ang_q2",
                        ),
                    ]
                pair_desc = "alternate interior angles"
            else:
                lbl_1 = format_sa_angle_label(exact_phi, 0) if not use_alg else alg_expr
                lbl_2 = var if not use_alg else format_sa_angle_label(exact_supp, 0)
                angles = [
                    make_angle(
                        p_l, b_l, q_l, radius=24.0, label=lbl_1,
                        sub_label="1" if use_sublabels else None,
                        highlight=True, angle_id="ang_p1",
                    ),
                    make_angle(
                        q_l, d_l, p_l, arc_count=2, radius=24.0, label=lbl_2,
                        sub_label="2" if use_sublabels else None,
                        highlight=True, angle_id="ang_q2",
                    ),
                ]
                pair_desc = "co-interior angles"

            alt_text = (
                f"Parallel lines {a_l}{b_l} and {c_l}{d_l} cut by a transversal at {p_l} and {q_l}, "
                f"showing {pair_desc}."
            )
            raw_spec = build_diagram_spec(
                alt_text=alt_text, points=points, segments=segments, angles=angles
            )

        elif topology == "three_parallels_transversal":
            var = _pick_safe_variable(rng, (a_l, b_l, c_l, d_l, e_l, f_l, p_l, q_l, r_l))
            gap1 = rng.uniform(46.0, 58.0)
            gap2 = rng.uniform(68.0, 84.0)
            if rng.choice([True, False]):
                gap1, gap2 = gap2, gap1
            half_span = rng.uniform(106.0, 120.0)
            phi_deg = rng.randint(54, 74)
            cx, cy = 210.0, 130.0
            total_h = gap1 + gap2
            y1 = cy - total_h / 2.0
            y2 = y1 + gap1
            y3 = y2 + gap2

            a_pt, b_pt = (cx - half_span, y1), (cx + half_span, y1)
            c_pt, d_pt = (cx - half_span, y2), (cx + half_span, y2)
            e_pt, f_pt = (cx - half_span, y3), (cx + half_span, y3)

            trans_dir = point_on_ray((0.0, 0.0), float(phi_deg), 1.0)
            t_far_1 = vec_sub((cx, cy), vec_scale(trans_dir, 160.0))
            t_far_2 = vec_add((cx, cy), vec_scale(trans_dir, 160.0))
            p_pt = intersect_lines(a_pt, b_pt, t_far_1, t_far_2)
            q_pt = intersect_lines(c_pt, d_pt, t_far_1, t_far_2)
            r_pt = intersect_lines(e_pt, f_pt, t_far_1, t_far_2)
            assert p_pt is not None and q_pt is not None and r_pt is not None

            t1_pt = vec_sub(p_pt, vec_scale(trans_dir, 34.0))
            t2_pt = vec_add(r_pt, vec_scale(trans_dir, 34.0))

            points = {
                a_l: make_point(*a_pt, a_l, show_dot=False),
                b_l: make_point(*b_pt, b_l, show_dot=False),
                c_l: make_point(*c_pt, c_l, show_dot=False),
                d_l: make_point(*d_pt, d_l, show_dot=False),
                e_l: make_point(*e_pt, e_l, show_dot=False),
                f_l: make_point(*f_pt, f_l, show_dot=False),
                p_l: make_point(*p_pt, p_l, show_dot=True),
                q_l: make_point(*q_pt, q_l, show_dot=True),
                r_l: make_point(*r_pt, r_l, show_dot=True),
                "T1": make_point(*t1_pt, "", show_dot=False),
                "T2": make_point(*t2_pt, "", show_dot=False),
            }
            segments = [
                make_segment(a_l, b_l, arrows="both", parallel_marks=1, seg_id="seg_parallel_1"),
                make_segment(c_l, d_l, arrows="both", parallel_marks=1, seg_id="seg_parallel_2"),
                make_segment(e_l, f_l, arrows="both", parallel_marks=1, seg_id="seg_parallel_3"),
                make_segment("T1", "T2", arrows="both", seg_id="seg_transversal"),
            ]

            exact_phi = compute_angle_degrees(p_pt, b_pt, q_pt)
            exact_supp = 180.0 - exact_phi
            # Keep only mathematically relevant labelled arcs (no unlabelled decorative double-arc).
            if topo_idx % 2 == 0:
                angles = [
                    make_angle(
                        p_l, b_l, q_l, radius=20.0,
                        label=format_sa_angle_label(exact_phi, 0), highlight=True, angle_id="ang_top",
                    ),
                    make_angle(
                        r_l, e_l, q_l, radius=20.0,
                        label=var, highlight=True, angle_id="ang_bot",
                    ),
                ]
            else:
                angles = [
                    make_angle(
                        p_l, b_l, q_l, radius=20.0,
                        label=format_sa_angle_label(exact_phi, 0), highlight=True, angle_id="ang_top",
                    ),
                    make_angle(
                        q_l, d_l, p_l, arc_count=2, radius=20.0,
                        label=format_sa_angle_label(exact_supp, 0), highlight=False, angle_id="ang_mid",
                    ),
                    make_angle(
                        r_l, e_l, q_l, radius=20.0,
                        label=var, highlight=True, angle_id="ang_bot",
                    ),
                ]
            alt_text = (
                f"Three unevenly spaced parallel lines {a_l}{b_l}, {c_l}{d_l}, and {e_l}{f_l} "
                f"cut by a transversal at {p_l}, {q_l}, and {r_l}."
            )
            raw_spec = build_diagram_spec(
                alt_text=alt_text, points=points, segments=segments, angles=angles
            )

        elif topology == "triangle_between_parallels":
            # Two parallel lines AB (top) and CD (bottom) with triangle PQR between them.
            var = _pick_safe_variable(rng, (a_l, b_l, c_l, d_l, p_l, q_l, r_l))
            ang_q = rng.randint(46, 68)
            ang_r = rng.randint(48, 70)
            base_qr = rng.uniform(118.0, 148.0)
            q_pt, r_pt, p_pt = solve_triangle_aas((140.0, 185.0), 0.0, base_qr, float(ang_q), float(ang_r))

            top_y = p_pt[1]
            bot_y = q_pt[1]
            left_x = min(q_pt[0], p_pt[0]) - rng.uniform(52.0, 68.0)
            right_x = max(r_pt[0], p_pt[0]) + rng.uniform(52.0, 68.0)
            a_pt, b_pt = (left_x, top_y), (right_x, top_y)
            c_pt, d_pt = (left_x, bot_y), (right_x, bot_y)

            points = {
                a_l: make_point(*a_pt, a_l, show_dot=False),
                b_l: make_point(*b_pt, b_l, show_dot=False),
                c_l: make_point(*c_pt, c_l, show_dot=False),
                d_l: make_point(*d_pt, d_l, show_dot=False),
                p_l: make_point(*p_pt, p_l, show_dot=True),
                q_l: make_point(*q_pt, q_l, show_dot=True),
                r_l: make_point(*r_pt, r_l, show_dot=True),
            }
            segments = [
                make_segment(a_l, b_l, arrows="both", parallel_marks=1, seg_id="seg_parallel_top"),
                make_segment(c_l, d_l, arrows="both", parallel_marks=1, seg_id="seg_parallel_bot"),
                make_segment(p_l, q_l, seg_id="seg_transversal_left"),
                make_segment(p_l, r_l, seg_id="seg_transversal_right"),
            ]
            polygons = [make_polygon([p_l, q_l, r_l], fill="rgba(59, 130, 246, 0.07)")]

            exact_q = compute_angle_degrees(q_pt, p_pt, r_pt)
            exact_r = compute_angle_degrees(r_pt, p_pt, q_pt)
            angles = [
                make_angle(
                    p_l, a_l, q_l, radius=22.0,
                    label=format_sa_angle_label(exact_q, 0), highlight=True, angle_id="ang_alt_left",
                ),
                make_angle(
                    p_l, b_l, r_l, arc_count=2, radius=22.0,
                    label=format_sa_angle_label(exact_r, 0), highlight=False, angle_id="ang_alt_right",
                ),
                make_angle(
                    q_l, p_l, r_l, radius=22.0,
                    label=var, highlight=True, angle_id="ang_tri_q",
                ),
            ]
            alt_text = (
                f"Parallel lines {a_l}{b_l} and {c_l}{d_l} with converging transversals "
                f"{p_l}{q_l} and {p_l}{r_l} forming triangle {p_l}{q_l}{r_l}."
            )
            raw_spec = build_diagram_spec(
                alt_text=alt_text, points=points, segments=segments, polygons=polygons, angles=angles
            )

        else:  # zigzag_crook
            var = _pick_safe_variable(rng, (a_l, b_l, c_l, d_l, p_l, r_l, q_l))
            alpha = rng.randint(32, 54)
            beta = rng.randint(34, 56)
            leg1 = rng.uniform(76.0, 96.0)
            leg2 = rng.uniform(76.0, 96.0)
            p_pt = (165.0, 62.0)
            m_pt = point_on_ray(p_pt, float(alpha), leg1)
            q_pt = point_on_ray(m_pt, 180.0 - float(beta), leg2)

            top_y, bot_y = p_pt[1], q_pt[1]
            left_x = min(p_pt[0], q_pt[0]) - rng.uniform(62.0, 78.0)
            right_x = max(p_pt[0], m_pt[0], q_pt[0]) + rng.uniform(54.0, 72.0)
            a_pt, b_pt = (left_x, top_y), (right_x, top_y)
            c_pt, d_pt = (left_x, bot_y), (right_x, bot_y)

            points = {
                a_l: make_point(*a_pt, a_l, show_dot=False),
                b_l: make_point(*b_pt, b_l, show_dot=False),
                c_l: make_point(*c_pt, c_l, show_dot=False),
                d_l: make_point(*d_pt, d_l, show_dot=False),
                p_l: make_point(*p_pt, p_l, show_dot=True),
                r_l: make_point(*m_pt, r_l, show_dot=True),
                q_l: make_point(*q_pt, q_l, show_dot=True),
            }
            segments = [
                make_segment(a_l, b_l, arrows="both", parallel_marks=1, seg_id="seg_parallel_top"),
                make_segment(c_l, d_l, arrows="both", parallel_marks=1, seg_id="seg_parallel_bot"),
                make_segment(p_l, r_l, seg_id="seg_crook_upper"),
                make_segment(r_l, q_l, seg_id="seg_crook_lower"),
            ]

            exact_alpha = compute_angle_degrees(p_pt, b_pt, m_pt)
            exact_beta = compute_angle_degrees(q_pt, d_pt, m_pt)
            angles = [
                make_angle(
                    p_l, b_l, r_l, radius=22.0,
                    label=format_sa_angle_label(exact_alpha, 0), highlight=False, angle_id="ang_upper",
                ),
                make_angle(
                    q_l, d_l, r_l, arc_count=2, radius=22.0,
                    label=format_sa_angle_label(exact_beta, 0), highlight=False, angle_id="ang_lower",
                ),
                make_angle(
                    r_l, p_l, q_l, radius=24.0,
                    label=var, highlight=True, angle_id="ang_crook",
                ),
            ]
            alt_text = (
                f"Parallel lines {a_l}{b_l} and {c_l}{d_l} joined by a bent two-segment crook "
                f"{p_l}{r_l}{q_l} with interior bend angle {var} at {r_l}."
            )
            raw_spec = build_diagram_spec(
                alt_text=alt_text, points=points, segments=segments, angles=angles
            )

        return transform_diagram_spec(
            raw_spec,
            rotation_deg=rot_deg,
            flip_x=flip_x,
            flip_y=flip_y,
            margin=22.0,
        )

    spec = build_validated_diagram(seed, _candidate)
    return spec, topology


def build_parallel_transversal_demo(seed: int) -> dict[str, Any]:
    """Build a validated, multi-topology parallel-lines-and-transversal diagram_spec."""
    return _build_parallel_transversal_with_meta(seed)[0]


# ---------------------------------------------------------------------------
# 2. Exterior Angle of a Triangle (4 Analytic Topologies — Exact Integer Angles)
# ---------------------------------------------------------------------------

_EXTERIOR_TOPOLOGIES: tuple[str, ...] = (
    "acute_scalene",
    "obtuse_scalene",
    "right_triangle",
    "isosceles_ticks",
)


def _build_triangle_exterior_angle_with_meta(seed: int) -> tuple[dict[str, Any], str]:
    topology = _pick_topology(_EXTERIOR_TOPOLOGIES, seed)

    def _candidate(s: int, attempt: int) -> dict[str, Any]:
        rng = _attempt_rng(s, attempt)
        topo_idx = _topology_cycle_index(s, len(_EXTERIOR_TOPOLOGIES))
        a_l, b_l, c_l, d_l = _TRIANGLE_LETTER_SETS[(topo_idx + s + attempt) % len(_TRIANGLE_LETTER_SETS)]
        rot_deg = _stratified_rotation(s, attempt, rng)
        flip_x = bool((s + attempt) % 2 == 1)
        flip_y = bool(((s // 2) + attempt) % 2 == 1)
        var = _pick_safe_variable(rng, (a_l, b_l, c_l, d_l))
        alg_expr = _pick_safe_algebraic_angle_expr(topo_idx + attempt, var)

        if topology == "acute_scalene":
            # Construct from exact integer angles with varied algebraic expressions.
            base_len = rng.uniform(150.0, 178.0)
            ang_b = rng.randint(28, 39)
            ang_c = rng.randint(60, 78)
            b_pt, c_pt, a_pt = solve_triangle_aas((80.0, 190.0), 0.0, base_len, float(ang_b), float(ang_c))
            ext_len = rng.uniform(58.0, 74.0)
            d_pt = vec_add(c_pt, vec_scale(vec_unit(vec_sub(c_pt, b_pt)), ext_len))

            exact_a = 180 - ang_b - ang_c
            exact_ext = 180 - ang_c

            lbl_b = alg_expr
            lbl_a = format_sa_angle_label(exact_a, 0)
            lbl_ext = format_sa_angle_label(exact_ext, 0)

            points = {
                a_l: make_point(*a_pt, a_l, show_dot=True),
                b_l: make_point(*b_pt, b_l, show_dot=True),
                c_l: make_point(*c_pt, c_l, show_dot=True),
                d_l: make_point(*d_pt, d_l, show_dot=False),
            }
            segments = [
                make_segment(a_l, b_l, seg_id="seg_ab"),
                make_segment(a_l, c_l, seg_id="seg_ac"),
                make_segment(b_l, c_l, seg_id="seg_bc"),
                make_segment(c_l, d_l, arrows="end", seg_id="seg_ext_ray"),
            ]
            polygons = [make_polygon([a_l, b_l, c_l], fill="rgba(59, 130, 246, 0.08)")]
            angles = [
                make_angle(a_l, b_l, c_l, radius=22.0, label=lbl_a, angle_id="ang_int_a"),
                make_angle(b_l, a_l, c_l, arc_count=2, radius=22.0, label=lbl_b, angle_id="ang_narrow_b"),
                make_angle(
                    c_l, a_l, d_l, radius=24.0, label=lbl_ext, highlight=True, angle_id="ang_ext",
                ),
            ]
            alt_text = (
                f"Acute scalene triangle {a_l}{b_l}{c_l} with side {b_l}{c_l} extended to {d_l}, "
                f"showing interior angles {lbl_a} and {lbl_b} and exterior angle {lbl_ext}."
            )

        elif topology == "obtuse_scalene":
            # True obtuse angle 104°-126° with exact integer angles kept cleanly inside the triangle.
            base_len = rng.uniform(130.0, 154.0)
            obtuse_deg = rng.randint(104, 126)
            acute_max = min(46, 154 - obtuse_deg)
            acute_deg = rng.randint(26, acute_max)
            ext_at_obtuse = bool((topo_idx + attempt) % 2 == 0)

            if ext_at_obtuse:
                b_pt, c_pt, a_pt = solve_triangle_aas(
                    (85.0, 190.0), 0.0, base_len, float(acute_deg), float(obtuse_deg)
                )
                d_pt = vec_add(c_pt, vec_scale(vec_unit(vec_sub(c_pt, b_pt)), rng.uniform(62.0, 78.0)))
                exact_a = 180 - obtuse_deg - acute_deg
                exact_opp = acute_deg
                exact_ext = 180 - obtuse_deg
            else:
                b_pt, c_pt, a_pt = solve_triangle_aas(
                    (110.0, 190.0), 0.0, base_len, float(obtuse_deg), float(acute_deg)
                )
                d_pt = vec_add(c_pt, vec_scale(vec_unit(vec_sub(c_pt, b_pt)), rng.uniform(58.0, 74.0)))
                exact_a = 180 - obtuse_deg - acute_deg
                exact_opp = obtuse_deg
                exact_ext = 180 - acute_deg

            lbl_a = format_sa_angle_label(exact_a, 0)
            if topo_idx % 3 == 0:
                lbl_opp = format_sa_angle_label(exact_opp, 0)
                lbl_ext = var
            elif topo_idx % 3 == 1:
                lbl_opp = alg_expr if ext_at_obtuse else var
                lbl_ext = format_sa_angle_label(exact_ext, 0)
            else:
                lbl_opp = format_sa_angle_label(exact_opp, 0)
                lbl_ext = alg_expr

            points = {
                a_l: make_point(*a_pt, a_l, show_dot=True),
                b_l: make_point(*b_pt, b_l, show_dot=True),
                c_l: make_point(*c_pt, c_l, show_dot=True),
                d_l: make_point(*d_pt, d_l, show_dot=False),
            }
            segments = [
                make_segment(a_l, b_l, seg_id="seg_ab"),
                make_segment(a_l, c_l, seg_id="seg_ac"),
                make_segment(b_l, c_l, seg_id="seg_bc"),
                make_segment(c_l, d_l, arrows="end", seg_id="seg_ext_ray"),
            ]
            polygons = [make_polygon([a_l, b_l, c_l], fill="rgba(59, 130, 246, 0.08)")]
            angles = [
                make_angle(a_l, b_l, c_l, radius=20.0, label=lbl_a, angle_id="ang_int_a"),
                make_angle(b_l, a_l, c_l, arc_count=2, radius=20.0, label=lbl_opp, angle_id="ang_int_opp"),
                make_angle(c_l, a_l, d_l, radius=22.0, label=lbl_ext, highlight=True, angle_id="ang_ext"),
            ]
            alt_text = (
                f"Obtuse scalene triangle {a_l}{b_l}{c_l} with extended side to {d_l}, "
                f"showing interior angles {lbl_a} and {lbl_opp} and exterior angle {lbl_ext}."
            )

        elif topology == "right_triangle":
            # Construct from an exact integer acute angle (28°-62°) via solve_triangle_aas (zero decimals).
            ang_a = rng.randint(28, 62)
            ang_c = 90 - ang_a
            leg_bc = rng.uniform(112.0, 142.0)
            b_pt, c_pt, a_pt = solve_triangle_aas((95.0, 192.0), 0.0, leg_bc, 90.0, float(ang_c))
            extend_hyp = bool((topo_idx + attempt) % 2 == 1)

            if extend_hyp:
                d_pt = vec_add(c_pt, vec_scale(vec_unit(vec_sub(c_pt, a_pt)), rng.uniform(56.0, 70.0)))
                ext_ray_other = b_l
            else:
                d_pt = vec_add(c_pt, vec_scale(vec_unit(vec_sub(c_pt, b_pt)), rng.uniform(58.0, 72.0)))
                ext_ray_other = a_l

            exact_ext = 90 + ang_a
            lbl_a = format_sa_angle_label(ang_a, 0) if (topo_idx % 2 == 0) else var
            lbl_ext = var if (topo_idx % 2 == 0) else format_sa_angle_label(exact_ext, 0)

            points = {
                a_l: make_point(*a_pt, a_l, show_dot=True),
                b_l: make_point(*b_pt, b_l, show_dot=True),
                c_l: make_point(*c_pt, c_l, show_dot=True),
                d_l: make_point(*d_pt, d_l, show_dot=False),
            }
            segments = [
                make_segment(a_l, b_l, seg_id="seg_leg_ab"),
                make_segment(b_l, c_l, seg_id="seg_leg_bc"),
                make_segment(a_l, c_l, seg_id="seg_hyp_ac"),
                make_segment(c_l, d_l, arrows="end", seg_id="seg_ext_ray"),
            ]
            polygons = [make_polygon([a_l, b_l, c_l], fill="rgba(59, 130, 246, 0.08)")]
            angles = [
                make_angle(b_l, a_l, c_l, kind="right", radius=14.0, angle_id="ang_right"),
                make_angle(a_l, b_l, c_l, radius=22.0, label=lbl_a, angle_id="ang_acute_a"),
                make_angle(
                    c_l, ext_ray_other, d_l, radius=22.0, label=lbl_ext, highlight=True, angle_id="ang_ext",
                ),
            ]
            alt_text = (
                f"Right-angled triangle {a_l}{b_l}{c_l} with right angle at {b_l} and side extended "
                f"to {d_l}, showing interior angle {lbl_a} and exterior angle {lbl_ext}."
            )

        else:  # isosceles_ticks
            # Strictly even integer apex angle (36°-116° step 2) -> exact integer base & exterior angles.
            is_narrow_apex = bool((topo_idx + attempt) % 2 == 0)
            even_pool = tuple(range(36, 56, 2)) if is_narrow_apex else tuple(range(86, 118, 2))
            apex_deg = rng.choice(even_pool)
            leg_len = rng.uniform(116.0, 142.0)
            a_pt, b_pt, c_pt = solve_triangle_sas(
                (200.0, 58.0), 90.0 + apex_deg / 2.0, leg_len, float(apex_deg), leg_len
            )
            d_pt = vec_add(c_pt, vec_scale(vec_unit(vec_sub(c_pt, b_pt)), rng.uniform(56.0, 72.0)))

            exact_ext = 90 + apex_deg // 2
            lbl_apex = format_sa_angle_label(apex_deg, 0) if (topo_idx % 2 == 0) else var
            lbl_ext = var if (topo_idx % 2 == 0) else format_sa_angle_label(exact_ext, 0)

            points = {
                a_l: make_point(*a_pt, a_l, show_dot=True),
                b_l: make_point(*b_pt, b_l, show_dot=True),
                c_l: make_point(*c_pt, c_l, show_dot=True),
                d_l: make_point(*d_pt, d_l, show_dot=False),
            }
            segments = [
                make_segment(a_l, b_l, tick_marks=1, seg_id="seg_equal_1"),
                make_segment(a_l, c_l, tick_marks=1, seg_id="seg_equal_2"),
                make_segment(b_l, c_l, seg_id="seg_base"),
                make_segment(c_l, d_l, arrows="end", seg_id="seg_ext_ray"),
            ]
            polygons = [make_polygon([a_l, b_l, c_l], fill="rgba(59, 130, 246, 0.08)")]
            angles = [
                make_angle(a_l, b_l, c_l, radius=22.0, label=lbl_apex, angle_id="ang_apex"),
                make_angle(
                    c_l, a_l, d_l, radius=22.0, label=lbl_ext, highlight=True, angle_id="ang_ext",
                ),
            ]
            alt_text = (
                f"Isosceles triangle {a_l}{b_l}{c_l} with equal sides {a_l}{b_l} and {a_l}{c_l} "
                f"and base extended to {d_l}, showing apex angle {lbl_apex} and exterior angle {lbl_ext}."
            )

        raw_spec = build_diagram_spec(
            alt_text=alt_text, points=points, segments=segments, polygons=polygons, angles=angles
        )
        return transform_diagram_spec(
            raw_spec,
            rotation_deg=rot_deg,
            flip_x=flip_x,
            flip_y=flip_y,
            margin=22.0,
        )

    spec = build_validated_diagram(seed, _candidate)
    return spec, topology


def build_triangle_exterior_angle_demo(seed: int) -> dict[str, Any]:
    """Build a validated, multi-topology triangle-exterior-angle diagram_spec."""
    return _build_triangle_exterior_angle_with_meta(seed)[0]


# ---------------------------------------------------------------------------
# 3. Quadrilaterals and Diagonals (4 Analytic Topologies — Internal Diagonals)
# ---------------------------------------------------------------------------

_QUAD_TOPOLOGIES: tuple[str, ...] = (
    "parallelogram",
    "rhombus",
    "kite",
    "rectangle_diagonals",
)


def _build_quadrilateral_diagonals_with_meta(seed: int) -> tuple[dict[str, Any], str]:
    topology = _pick_topology(_QUAD_TOPOLOGIES, seed)

    def _candidate(s: int, attempt: int) -> dict[str, Any]:
        rng = _attempt_rng(s, attempt)
        topo_idx = _topology_cycle_index(s, len(_QUAD_TOPOLOGIES))
        v0, v1, v2, v3, o_l = _QUAD_LETTER_SETS[(topo_idx + s + attempt) % len(_QUAD_LETTER_SETS)]
        rot_deg = _stratified_rotation(s, attempt, rng)
        flip_x = bool((s + attempt) % 2 == 1)
        flip_y = bool(((s // 2) + attempt) % 2 == 1)
        var = _pick_safe_variable(rng, (v0, v1, v2, v3, o_l))

        if topology == "parallelogram":
            # Analytic construction from exact integer corner & diagonal-split angles.
            skew_deg = rng.randint(62, 76)
            split_deg = rng.randint(30, 44)
            other_split = 180 - skew_deg - split_deg  # Guaranteed integer in [60°, 88°]
            if other_split >= 84:
                split_deg = min(44, split_deg + (other_split - 82))
                other_split = 180 - skew_deg - split_deg
            side_long = rng.uniform(150.0, 182.0)
            p3, p2, p0 = solve_triangle_aas(
                (80.0, 195.0), 0.0, side_long, float(skew_deg), float(split_deg)
            )
            p1 = parallel_through(p0, p3, p2, side_long)
            o_pt = intersect_lines(p0, p2, p1, p3)
            assert o_pt is not None

            points = {
                v0: make_point(*p0, v0, show_dot=True),
                v1: make_point(*p1, v1, show_dot=True),
                v2: make_point(*p2, v2, show_dot=True),
                v3: make_point(*p3, v3, show_dot=True),
                o_l: make_point(*o_pt, o_l, show_dot=True),
            }
            segments = [
                make_segment(v0, v1, parallel_marks=1, seg_id="seg_top"),
                make_segment(v3, v2, parallel_marks=1, seg_id="seg_bottom"),
                make_segment(v3, v0, parallel_marks=2, seg_id="seg_left"),
                make_segment(v2, v1, parallel_marks=2, seg_id="seg_right"),
                make_segment(v0, o_l, style="internal", tick_marks=1, seg_id="diag_a1"),
                make_segment(o_l, v2, style="internal", tick_marks=1, seg_id="diag_a2"),
                make_segment(v1, o_l, style="internal", tick_marks=2, seg_id="diag_b1"),
                make_segment(o_l, v3, style="internal", tick_marks=2, seg_id="diag_b2"),
            ]
            # Mathematically linked given integer split angle + alternate interior unknown,
            # with clean subLabel spacing on wide sectors (>= 60°) only.
            if topo_idx % 2 == 0:
                given_lbl = format_sa_angle_label(split_deg, 0)
                angles = [
                    make_angle(
                        v2, v3, v0, radius=24.0, label=given_lbl, highlight=True, angle_id="ang_given",
                    ),
                    make_angle(
                        v0, v1, v2, radius=24.0, label=var, highlight=True, angle_id="ang_unknown",
                    ),
                    make_angle(
                        v0, v3, v2, arc_count=2, radius=24.0, sub_label="2", angle_id="ang_wide_sub",
                    ),
                ]
            else:
                given_lbl = format_sa_angle_label(other_split, 0)
                angles = [
                    make_angle(
                        v0, v3, v2, radius=24.0, label=given_lbl, highlight=True, angle_id="ang_given",
                    ),
                    make_angle(
                        v2, v1, v0, radius=24.0, label=var, highlight=True, angle_id="ang_unknown",
                    ),
                    make_angle(
                        v0, v1, v2, arc_count=2, radius=28.0, sub_label="1", angle_id="ang_split_sub",
                    ),
                ]
            alt_text = (
                f"Parallelogram {v0}{v1}{v2}{v3} with solid internal diagonals bisecting at {o_l}, "
                f"given angle {given_lbl}, and unknown alternate interior angle {var}."
            )

        elif topology == "rhombus":
            # Exact integer half-angle alpha in [26°, 38°] (acute = 2 * alpha); drop redundant chevrons.
            alpha = rng.randint(26, 38)
            acute_deg = 2 * alpha
            side = rng.uniform(120.0, 142.0)
            p3 = (90.0, 190.0)
            p2 = point_on_ray(p3, 0.0, side)
            p0 = point_on_ray(p3, -float(acute_deg), side)
            p1 = parallel_through(p0, p3, p2, side)
            o_pt = intersect_lines(p0, p2, p1, p3)
            assert o_pt is not None

            points = {
                v0: make_point(*p0, v0, show_dot=True),
                v1: make_point(*p1, v1, show_dot=True),
                v2: make_point(*p2, v2, show_dot=True),
                v3: make_point(*p3, v3, show_dot=True),
                o_l: make_point(*o_pt, o_l, show_dot=True),
            }
            segments = [
                make_segment(v0, v1, tick_marks=1, seg_id="seg_s1"),
                make_segment(v3, v2, tick_marks=1, seg_id="seg_s2"),
                make_segment(v3, v0, tick_marks=1, seg_id="seg_s3"),
                make_segment(v2, v1, tick_marks=1, seg_id="seg_s4"),
                make_segment(v0, o_l, style="internal", seg_id="diag_a1"),
                make_segment(o_l, v2, style="internal", seg_id="diag_a2"),
                make_segment(v1, o_l, style="internal", seg_id="diag_b1"),
                make_segment(o_l, v3, style="internal", seg_id="diag_b2"),
            ]
            given_lbl = format_sa_angle_label(alpha, 0)
            angles = [
                make_angle(o_l, v1, v2, kind="right", radius=14.0, angle_id="ang_diag_right"),
                make_angle(
                    v3, v0, o_l, radius=24.0, label=given_lbl, highlight=True, angle_id="ang_given_half",
                ),
                make_angle(
                    v0, v3, o_l, arc_count=2, radius=22.0, label=var, highlight=True, angle_id="ang_comp_unknown",
                ),
            ]
            alt_text = (
                f"Rhombus {v0}{v1}{v2}{v3} with four equal sides and perpendicular internal diagonals "
                f"meeting at {o_l}, given half-angle {given_lbl} and complementary unknown {var}."
            )

        elif topology == "kite":
            # Analytic kite from exact integer upper alpha in [34°, 54°] and lower beta in [24°, 44°].
            alpha = rng.randint(36, 54)
            beta_hi = min(44, alpha - 8)
            beta = rng.randint(24, beta_hi)
            half_cross = rng.uniform(58.0, 74.0)
            short_arm = half_cross / math.tan(deg_to_rad(float(alpha)))
            long_arm = half_cross / math.tan(deg_to_rad(float(beta)))
            o_pt = (220.0, 130.0)
            p1 = (o_pt[0] + short_arm, o_pt[1])
            p3 = (o_pt[0] - long_arm, o_pt[1])
            p0 = (o_pt[0], o_pt[1] - half_cross)
            p2 = (o_pt[0], o_pt[1] + half_cross)

            points = {
                v0: make_point(*p0, v0, show_dot=True),
                v1: make_point(*p1, v1, show_dot=True),
                v2: make_point(*p2, v2, show_dot=True),
                v3: make_point(*p3, v3, show_dot=True),
                o_l: make_point(*o_pt, o_l, show_dot=True),
            }
            segments = [
                make_segment(v0, v1, tick_marks=1, seg_id="seg_short_1"),
                make_segment(v2, v1, tick_marks=1, seg_id="seg_short_2"),
                make_segment(v3, v0, tick_marks=2, seg_id="seg_long_1"),
                make_segment(v3, v2, tick_marks=2, seg_id="seg_long_2"),
                make_segment(v3, o_l, style="internal", seg_id="diag_main_1"),
                make_segment(o_l, v1, style="internal", seg_id="diag_main_2"),
                make_segment(v0, o_l, style="internal", tick_marks=3, seg_id="diag_cross_1"),
                make_segment(o_l, v2, style="internal", tick_marks=3, seg_id="diag_cross_2"),
            ]
            # Span every angle arc strictly between one outer side and the symmetry diagonal (never across!).
            if topo_idx % 2 == 0:
                given_lbl = format_sa_angle_label(alpha, 0)
                angles = [
                    make_angle(o_l, v2, v3, kind="right", radius=14.0, angle_id="ang_diag_right"),
                    make_angle(
                        v1, v0, o_l, radius=22.0, label=given_lbl, highlight=True, angle_id="ang_upper_given",
                    ),
                    make_angle(
                        v0, v1, o_l, arc_count=2, radius=22.0, label=var, highlight=True, angle_id="ang_upper_comp",
                    ),
                ]
            else:
                given_lbl = format_sa_angle_label(beta, 0)
                angles = [
                    make_angle(o_l, v0, v1, kind="right", radius=14.0, angle_id="ang_diag_right"),
                    make_angle(
                        v3, v0, o_l, radius=24.0, label=given_lbl, highlight=True, angle_id="ang_lower_given",
                    ),
                    make_angle(
                        v2, v3, o_l, arc_count=2, radius=22.0, label=var, highlight=True, angle_id="ang_lower_sym",
                    ),
                ]
            alt_text = (
                f"Kite {v0}{v1}{v2}{v3} with adjacent equal sides and perpendicular internal diagonals "
                f"meeting at {o_l}, given half-angle {given_lbl} and unknown angle {var}."
            )

        else:  # rectangle_diagonals
            # Exact integer corner-split angle alpha in [26°, 38°] (ratio tan(alpha)).
            alpha = rng.randint(26, 38)
            w = rng.uniform(152.0, 184.0)
            h = w * math.tan(deg_to_rad(float(alpha)))
            p0 = (100.0, 80.0)
            p1 = (100.0 + w, 80.0)
            p2 = (100.0 + w, 80.0 + h)
            p3 = (100.0, 80.0 + h)
            o_pt = ((p0[0] + p2[0]) / 2.0, (p0[1] + p2[1]) / 2.0)

            points = {
                v0: make_point(*p0, v0, show_dot=True),
                v1: make_point(*p1, v1, show_dot=True),
                v2: make_point(*p2, v2, show_dot=True),
                v3: make_point(*p3, v3, show_dot=True),
                o_l: make_point(*o_pt, o_l, show_dot=True),
            }
            segments = [
                make_segment(v0, v1, parallel_marks=1, seg_id="seg_top"),
                make_segment(v3, v2, parallel_marks=1, seg_id="seg_bottom"),
                make_segment(v0, v3, parallel_marks=2, seg_id="seg_left"),
                make_segment(v1, v2, parallel_marks=2, seg_id="seg_right"),
                make_segment(v0, o_l, style="internal", tick_marks=1, seg_id="diag_1"),
                make_segment(o_l, v2, style="internal", tick_marks=1, seg_id="diag_2"),
                make_segment(v1, o_l, style="internal", tick_marks=1, seg_id="diag_3"),
                make_segment(o_l, v3, style="internal", tick_marks=1, seg_id="diag_4"),
            ]
            given_lbl = format_sa_angle_label(alpha, 0)
            if topo_idx % 2 == 0:
                angles = [
                    make_angle(v0, v3, v1, kind="right", radius=14.0, angle_id="ang_corner_right"),
                    make_angle(
                        v2, v3, o_l, radius=24.0, label=given_lbl, highlight=True, angle_id="ang_diag_given",
                    ),
                    make_angle(
                        v3, v2, o_l, arc_count=2, radius=24.0, label=var, highlight=True, angle_id="ang_diag_base",
                    ),
                ]
            else:
                angles = [
                    make_angle(v0, v3, v1, kind="right", radius=14.0, angle_id="ang_corner_right"),
                    make_angle(
                        v2, v3, o_l, radius=24.0, label=given_lbl, highlight=True, angle_id="ang_diag_given",
                    ),
                    make_angle(
                        o_l, v2, v3, arc_count=2, radius=22.0, label=var, highlight=True, angle_id="ang_diag_central",
                    ),
                ]
            alt_text = (
                f"Rectangle {v0}{v1}{v2}{v3} with right angle at {v0}, equal bisecting internal diagonals "
                f"meeting at {o_l}, given split angle {given_lbl}, and unknown angle {var}."
            )

        polygons = [make_polygon([v0, v1, v2, v3], fill="rgba(99, 102, 241, 0.07)")]
        raw_spec = build_diagram_spec(
            alt_text=alt_text, points=points, segments=segments, polygons=polygons, angles=angles
        )
        return transform_diagram_spec(
            raw_spec,
            rotation_deg=rot_deg,
            flip_x=flip_x,
            flip_y=flip_y,
            margin=22.0,
        )

    spec = build_validated_diagram(seed, _candidate)
    return spec, topology


def build_quadrilateral_diagonals_demo(seed: int) -> dict[str, Any]:
    """Build a validated, multi-topology quadrilateral-diagonals diagram_spec."""
    return _build_quadrilateral_diagonals_with_meta(seed)[0]


# ---------------------------------------------------------------------------
# 4. Congruent Triangles (5 Analytic Topologies — Strict Minimal SA CAPS Givens)
# ---------------------------------------------------------------------------

_CONGRUENT_TOPOLOGIES: tuple[str, ...] = (
    "shared_side_reflection",
    "parallelogram_diagonal",
    "altitude_rhs",
    "detached_rotated",
    "bowtie_hourglass",
)


def _build_congruent_triangles_with_meta(seed: int) -> tuple[dict[str, Any], str]:
    topology = _pick_topology(_CONGRUENT_TOPOLOGIES, seed)

    def _candidate(s: int, attempt: int) -> dict[str, Any]:
        rng = _attempt_rng(s, attempt)
        topo_idx = _topology_cycle_index(s, len(_CONGRUENT_TOPOLOGIES))
        rot_deg = _stratified_rotation(s, attempt, rng)
        flip_x = bool((s + attempt) % 2 == 1)
        flip_y = bool(((s // 2) + attempt) % 2 == 1)

        if topology == "shared_side_reflection":
            # SSS: exact integer apex via solve_triangle_sas, reflected across solid common spine.
            a_l, b_l, c_l, d_l = _TRIANGLE_LETTER_SETS[(topo_idx + attempt) % len(_TRIANGLE_LETTER_SETS)]
            var = _pick_safe_variable(rng, (a_l, b_l, c_l, d_l))
            use_obtuse = bool((topo_idx + attempt) % 3 == 0)
            apex_deg = rng.randint(106, 126) if use_obtuse else rng.randint(46, 74)
            side_ca = rng.uniform(96.0, 118.0)
            side_cb = side_ca + rng.uniform(18.0, 34.0)
            c_pt, a_pt, b_pt = solve_triangle_sas((200.0, 72.0), 140.0, side_ca, float(apex_deg), side_cb)
            d_pt = reflect_point_across_line(c_pt, a_pt, b_pt)

            points = {
                a_l: make_point(*a_pt, a_l, show_dot=True),
                b_l: make_point(*b_pt, b_l, show_dot=True),
                c_l: make_point(*c_pt, c_l, show_dot=True),
                d_l: make_point(*d_pt, d_l, show_dot=True),
            }
            segments = [
                make_segment(a_l, b_l, style="solid", seg_id="seg_common"),
                make_segment(a_l, c_l, tick_marks=1, seg_id="seg_ac"),
                make_segment(a_l, d_l, tick_marks=1, seg_id="seg_ad"),
                make_segment(b_l, c_l, tick_marks=2, seg_id="seg_bc"),
                make_segment(b_l, d_l, tick_marks=2, seg_id="seg_bd"),
            ]
            polygons = [
                make_polygon([a_l, b_l, c_l], fill="rgba(14, 165, 233, 0.08)"),
                make_polygon([a_l, b_l, d_l], fill="rgba(245, 158, 11, 0.08)"),
            ]
            angles = [
                make_angle(
                    c_l, a_l, b_l, radius=22.0,
                    label=format_sa_angle_label(apex_deg, 0), highlight=True, angle_id="ang_top",
                ),
                make_angle(
                    d_l, a_l, b_l, radius=22.0,
                    label=var, highlight=True, angle_id="ang_bot",
                ),
            ]
            alt_text = (
                f"Two congruent triangles {a_l}{b_l}{c_l} and {a_l}{b_l}{d_l} (SSS) sharing solid "
                f"common side {a_l}{b_l}, with equal-side ticks and apex angles {apex_deg}° and {var}."
            )
            raw_spec = build_diagram_spec(
                alt_text=alt_text, points=points, segments=segments, polygons=polygons, angles=angles
            )
            return transform_diagram_spec(
                raw_spec, rotation_deg=rot_deg, flip_x=flip_x, flip_y=flip_y, margin=22.0
            )

        if topology == "parallelogram_diagonal":
            # AAS via alt. ∠s: solid diagonal + 1-chevron & 2-chevron parallel pairs (no ticks/spoilers).
            a_l, b_l, c_l, d_l = _TRIANGLE_LETTER_SETS[(topo_idx + attempt) % len(_TRIANGLE_LETTER_SETS)]
            var = _pick_safe_variable(rng, (a_l, b_l, c_l, d_l))
            corner_deg = rng.randint(54, 74)
            short_side = rng.uniform(96.0, 114.0)
            long_side = short_side * rng.uniform(1.32, 1.78)
            d_pt = (85.0, 195.0)
            c_pt = point_on_ray(d_pt, 0.0, long_side)
            a_pt = point_on_ray(d_pt, -float(corner_deg), short_side)
            b_pt = parallel_through(a_pt, d_pt, c_pt, long_side)

            points = {
                a_l: make_point(*a_pt, a_l, show_dot=True),
                b_l: make_point(*b_pt, b_l, show_dot=True),
                c_l: make_point(*c_pt, c_l, show_dot=True),
                d_l: make_point(*d_pt, d_l, show_dot=True),
            }
            segments = [
                make_segment(a_l, b_l, parallel_marks=1, seg_id="seg_ab"),
                make_segment(d_l, c_l, parallel_marks=1, seg_id="seg_dc"),
                make_segment(d_l, a_l, parallel_marks=2, seg_id="seg_da"),
                make_segment(c_l, b_l, parallel_marks=2, seg_id="seg_cb"),
                make_segment(a_l, c_l, style="solid", seg_id="seg_diag"),
            ]
            polygons = [
                make_polygon([a_l, b_l, c_l], fill="rgba(14, 165, 233, 0.08)"),
                make_polygon([a_l, c_l, d_l], fill="rgba(245, 158, 11, 0.08)"),
            ]
            angles = [
                make_angle(
                    b_l, a_l, c_l, radius=22.0,
                    label=format_sa_angle_label(corner_deg, 0), highlight=True, angle_id="ang_b",
                ),
                make_angle(
                    d_l, a_l, c_l, radius=22.0, label=var, highlight=True, angle_id="ang_d",
                ),
            ]
            alt_text = (
                f"Parallelogram {a_l}{b_l}{c_l}{d_l} split by solid diagonal {a_l}{c_l} into two "
                f"congruent triangles (AAS) with aligned parallel chevrons and angles {corner_deg}° and {var}."
            )
            raw_spec = build_diagram_spec(
                alt_text=alt_text, points=points, segments=segments, polygons=polygons, angles=angles
            )
            return transform_diagram_spec(
                raw_spec, rotation_deg=rot_deg, flip_x=flip_x, flip_y=flip_y, margin=22.0
            )

        if topology == "altitude_rhs":
            # RHS: 90° foot + equal hypotenuses (1 tick) + solid common altitude (NO base-half ticks).
            a_l, b_l, c_l, d_l = _TRIANGLE_LETTER_SETS[(topo_idx + attempt) % len(_TRIANGLE_LETTER_SETS)]
            var = _pick_safe_variable(rng, (a_l, b_l, c_l, d_l))
            ang_b = rng.randint(36, 62)
            half_base = rng.uniform(76.0, 96.0)
            d_pt, b_pt, a_pt = solve_triangle_aas((210.0, 190.0), 180.0, half_base, 90.0, float(ang_b))
            c_pt = reflect_point_across_line(b_pt, a_pt, d_pt)

            points = {
                a_l: make_point(*a_pt, a_l, show_dot=True),
                b_l: make_point(*b_pt, b_l, show_dot=True),
                c_l: make_point(*c_pt, c_l, show_dot=True),
                d_l: make_point(*d_pt, d_l, show_dot=True),
            }
            segments = [
                make_segment(a_l, b_l, tick_marks=1, seg_id="seg_hyp_1"),
                make_segment(a_l, c_l, tick_marks=1, seg_id="seg_hyp_2"),
                make_segment(b_l, d_l, seg_id="seg_base_1"),
                make_segment(d_l, c_l, seg_id="seg_base_2"),
                make_segment(a_l, d_l, style="solid", seg_id="seg_altitude"),
            ]
            polygons = [
                make_polygon([a_l, b_l, d_l], fill="rgba(14, 165, 233, 0.08)"),
                make_polygon([a_l, c_l, d_l], fill="rgba(245, 158, 11, 0.08)"),
            ]
            angles = [
                make_angle(d_l, a_l, c_l, kind="right", radius=14.0, angle_id="ang_rhs"),
                make_angle(
                    b_l, a_l, d_l, radius=22.0,
                    label=format_sa_angle_label(ang_b, 0), highlight=True, angle_id="ang_base_left",
                ),
                make_angle(
                    c_l, a_l, d_l, radius=22.0,
                    label=var, highlight=True, angle_id="ang_base_right",
                ),
            ]
            alt_text = (
                f"Triangle {a_l}{b_l}{c_l} split by solid perpendicular altitude {a_l}{d_l} into two "
                f"congruent right-angled triangles (RHS) meeting at right angle {d_l}."
            )
            raw_spec = build_diagram_spec(
                alt_text=alt_text, points=points, segments=segments, polygons=polygons, angles=angles
            )
            return transform_diagram_spec(
                raw_spec, rotation_deg=rot_deg, flip_x=flip_x, flip_y=flip_y, margin=22.0
            )

        if topology == "detached_rotated":
            # SAS or AAS: exact integer angles well away from 90°, given/unknown on UNMARKED angle pair.
            a_l, b_l, c_l, d_l, e_l, f_l = _SIX_VERTEX_LETTERS[
                (topo_idx + attempt) % len(_SIX_VERTEX_LETTERS)
            ]
            var = _pick_safe_variable(rng, (a_l, b_l, c_l, d_l, e_l, f_l))
            # Pick clean integer angles well away from 90° (all in [40°, 74°] or [106°, 124°]).
            angle_triples: tuple[tuple[int, int, int], ...] = (
                (44, 62, 74),
                (48, 60, 72),
                (52, 58, 70),
                (42, 64, 74),
                (46, 66, 68),
                (38, 36, 106),
                (40, 32, 108),
                (50, 56, 74),
            )
            ang_a, ang_b, ang_c = angle_triples[(topo_idx + attempt) % len(angle_triples)]
            # Keep base angles >= 40° where possible for spacious interior labels.
            if ang_b < 40:
                ang_a, ang_b, ang_c = (44, 62, 74)
            side_c = rng.uniform(96.0, 114.0)

            rot1 = _stratified_rotation(s, attempt, rng)
            delta_rot = rng.uniform(55.0, 305.0)
            rot2 = (rot1 + delta_rot) % 360.0
            mirror_second = bool((topo_idx + attempt) % 3 == 0)

            p_a, p_b, p_c = solve_triangle_aas((0.0, 0.0), 0.0, side_c, float(ang_a), float(ang_b))
            cent1 = ((p_a[0] + p_b[0] + p_c[0]) / 3.0, (p_a[1] + p_b[1] + p_c[1]) / 3.0)
            t1_pts = [rotate_point(vec_sub(pt, cent1), (0.0, 0.0), rot1) for pt in (p_a, p_b, p_c)]

            raw_t2 = [vec_sub(pt, cent1) for pt in (p_a, p_b, p_c)]
            if mirror_second:
                raw_t2 = [(-pt[0], pt[1]) for pt in raw_t2]
            t2_pts = [rotate_point(pt, (0.0, 0.0), rot2) for pt in raw_t2]

            left_centre = (114.0, 130.0 + rng.uniform(-10.0, 10.0))
            right_centre = (306.0, 130.0 + rng.uniform(-10.0, 10.0))
            if flip_x:
                left_centre, right_centre = right_centre, left_centre

            a_pt, b_pt, c_pt = [vec_add(pt, left_centre) for pt in t1_pts]
            d_pt, e_pt, f_pt = [vec_add(pt, right_centre) for pt in t2_pts]

            points = {
                a_l: make_point(*a_pt, a_l, show_dot=True),
                b_l: make_point(*b_pt, b_l, show_dot=True),
                c_l: make_point(*c_pt, c_l, show_dot=True),
                d_l: make_point(*d_pt, d_l, show_dot=True),
                e_l: make_point(*e_pt, e_l, show_dot=True),
                f_l: make_point(*f_pt, f_l, show_dot=True),
            }
            polygons = [
                make_polygon([a_l, b_l, c_l], fill="rgba(14, 165, 233, 0.08)"),
                make_polygon([d_l, e_l, f_l], fill="rgba(245, 158, 11, 0.08)"),
            ]

            use_sas = bool((topo_idx + attempt) % 2 == 0)
            if use_sas:
                # SAS: 1 tick (AB=DE), included dot (A=D), 2 ticks (AC=DF); given/unknown on unmarked B/E.
                segments = [
                    make_segment(a_l, b_l, tick_marks=1, seg_id="seg_ab"),
                    make_segment(a_l, c_l, tick_marks=2, seg_id="seg_ac"),
                    make_segment(b_l, c_l, seg_id="seg_bc"),
                    make_segment(d_l, e_l, tick_marks=1, seg_id="seg_de"),
                    make_segment(d_l, f_l, tick_marks=2, seg_id="seg_df"),
                    make_segment(e_l, f_l, seg_id="seg_ef"),
                ]
                angles = [
                    make_angle(a_l, b_l, c_l, radius=18.0, marker="dot", angle_id="ang_inc_a"),
                    make_angle(d_l, e_l, f_l, radius=18.0, marker="dot", angle_id="ang_inc_d"),
                    make_angle(
                        b_l, a_l, c_l, radius=20.0,
                        label=format_sa_angle_label(ang_b, 0), highlight=True, angle_id="ang_given_b",
                    ),
                    make_angle(
                        e_l, d_l, f_l, radius=20.0, label=var, highlight=True, angle_id="ang_unknown_e",
                    ),
                ]
                reason = "SAS"
            else:
                # AAS: dot (A=D), cross (B=E), non-included 1 tick (BC=EF); given/unknown on unmarked C/F.
                segments = [
                    make_segment(a_l, b_l, seg_id="seg_ab"),
                    make_segment(a_l, c_l, seg_id="seg_ac"),
                    make_segment(b_l, c_l, tick_marks=1, seg_id="seg_bc"),
                    make_segment(d_l, e_l, seg_id="seg_de"),
                    make_segment(d_l, f_l, seg_id="seg_df"),
                    make_segment(e_l, f_l, tick_marks=1, seg_id="seg_ef"),
                ]
                angles = [
                    make_angle(a_l, b_l, c_l, radius=18.0, marker="dot", angle_id="ang_dot_a"),
                    make_angle(d_l, e_l, f_l, radius=18.0, marker="dot", angle_id="ang_dot_d"),
                    make_angle(
                        b_l, a_l, c_l, arc_count=2, radius=18.0, marker="cross", angle_id="ang_cross_b",
                    ),
                    make_angle(
                        e_l, d_l, f_l, arc_count=2, radius=18.0, marker="cross", angle_id="ang_cross_e",
                    ),
                    make_angle(
                        c_l, a_l, b_l, radius=20.0,
                        label=format_sa_angle_label(ang_c, 0), highlight=True, angle_id="ang_given_c",
                    ),
                    make_angle(
                        f_l, d_l, e_l, radius=20.0, label=var, highlight=True, angle_id="ang_unknown_f",
                    ),
                ]
                reason = "AAS"

            alt_text = (
                f"Two separate congruent triangles {a_l}{b_l}{c_l} and {d_l}{e_l}{f_l} ({reason}), "
                f"with the second rotated or mirrored and unmarked deduced unknown angle {var}."
            )
            raw_spec = build_diagram_spec(
                alt_text=alt_text, points=points, segments=segments, polygons=polygons, angles=angles
            )
            return transform_diagram_spec(
                raw_spec, rotation_deg=0.0, flip_x=False, flip_y=flip_y, margin=20.0
            )

        # bowtie_hourglass (strictly 1 of 5 topologies; SAS or AAS via solve_triangle_aas + point reflection)
        a_l, b_l, o_l, c_l, d_l = _CONGRUENCE_FIVE_LETTERS[
            (topo_idx + attempt) % len(_CONGRUENCE_FIVE_LETTERS)
        ]
        var = _pick_safe_variable(rng, (a_l, b_l, o_l, c_l, d_l))
        # Construct △OAB with exact integer angles well away from 90°, then point-reflect through O.
        ang_o = rng.randint(44, 66)
        ang_a = rng.randint(46, min(72, 134 - ang_o))  # ensures ang_b = 180 - ang_o - ang_a in [46°, 76°]
        ang_b = 180 - ang_o - ang_a
        if ang_b > 76:
            ang_a += ang_b - 74
        arm_oa = rng.uniform(104.0, 122.0)
        centre = (210.0, 130.0)
        o_pt, a_pt, b_pt = solve_triangle_aas(centre, 152.0, arm_oa, float(ang_o), float(ang_a))
        c_pt = (2.0 * o_pt[0] - a_pt[0], 2.0 * o_pt[1] - a_pt[1])
        d_pt = (2.0 * o_pt[0] - b_pt[0], 2.0 * o_pt[1] - b_pt[1])

        points = {
            a_l: make_point(*a_pt, a_l, show_dot=True),
            b_l: make_point(*b_pt, b_l, show_dot=True),
            c_l: make_point(*c_pt, c_l, show_dot=True),
            d_l: make_point(*d_pt, d_l, show_dot=True),
            o_l: make_point(*o_pt, o_l, show_dot=True),
        }
        polygons = [
            make_polygon([a_l, b_l, o_l], fill="rgba(14, 165, 233, 0.08)"),
            make_polygon([c_l, d_l, o_l], fill="rgba(245, 158, 11, 0.08)"),
        ]
        use_parallel_aas = bool((topo_idx + attempt) % 2 == 1)
        if use_parallel_aas:
            # AAS: aligned parallel bases AB // DC + OA=OC (1 tick); NO dot spoilers on vert. opp. / alt. ∠s.
            segments = [
                make_segment(o_l, a_l, tick_marks=1, seg_id="seg_oa"),
                make_segment(o_l, c_l, tick_marks=1, seg_id="seg_oc"),
                make_segment(o_l, b_l, seg_id="seg_ob"),
                make_segment(o_l, d_l, seg_id="seg_od"),
                make_segment(a_l, b_l, parallel_marks=1, seg_id="seg_ab"),
                make_segment(d_l, c_l, parallel_marks=1, seg_id="seg_dc"),
            ]
            reason = "AAS"
        else:
            # SAS: OA=OC (1 tick) + OB=OD (2 ticks); NO dot spoilers on vert. opp. ∠s.
            segments = [
                make_segment(o_l, a_l, tick_marks=1, seg_id="seg_oa"),
                make_segment(o_l, c_l, tick_marks=1, seg_id="seg_oc"),
                make_segment(o_l, b_l, tick_marks=2, seg_id="seg_ob"),
                make_segment(o_l, d_l, tick_marks=2, seg_id="seg_od"),
                make_segment(a_l, b_l, seg_id="seg_ab"),
                make_segment(d_l, c_l, seg_id="seg_dc"),
            ]
            reason = "SAS"

        # Always label outer angles A (given exact integer) and C (unknown), never central O.
        angles = [
            make_angle(
                a_l, b_l, o_l, radius=20.0,
                label=format_sa_angle_label(ang_a, 0), highlight=True, angle_id="ang_a",
            ),
            make_angle(
                c_l, d_l, o_l, radius=20.0, label=var, highlight=True, angle_id="ang_c",
            ),
        ]
        alt_text = (
            f"Congruent triangles {a_l}{o_l}{b_l} and {c_l}{o_l}{d_l} ({reason}) meeting at "
            f"central vertex {o_l}, with outer angles {ang_a}° at {a_l} and {var} at {c_l}."
        )
        raw_spec = build_diagram_spec(
            alt_text=alt_text, points=points, segments=segments, polygons=polygons, angles=angles
        )
        return transform_diagram_spec(
            raw_spec, rotation_deg=rot_deg, flip_x=flip_x, flip_y=flip_y, margin=22.0
        )

    spec = build_validated_diagram(seed, _candidate)
    return spec, topology


def build_congruent_triangles_demo(seed: int) -> dict[str, Any]:
    """Build a validated, 5-topology congruent-triangles diagram_spec."""
    return _build_congruent_triangles_with_meta(seed)[0]


# Backwards-compatible Stage 0 alias.
build_bowtie_congruence_demo = build_congruent_triangles_demo


# ---------------------------------------------------------------------------
# 5. Similar Triangles and Scale Factor (5 Analytic Topologies — Non-Spoiler CAPS)
# ---------------------------------------------------------------------------

_SIMILAR_TOPOLOGIES: tuple[str, ...] = (
    "detached_rotated",
    "nested_parallel",
    "nested_antiparallel",
    "shadow_right_pair",
    "bowtie_similar",
)


def _build_similar_triangles_with_meta(seed: int) -> tuple[dict[str, Any], str]:
    topology = _pick_topology(_SIMILAR_TOPOLOGIES, seed)

    def _candidate(s: int, attempt: int) -> dict[str, Any]:
        rng = _attempt_rng(s, attempt)
        topo_idx = _topology_cycle_index(s, len(_SIMILAR_TOPOLOGIES))
        rot_deg = _stratified_rotation(s, attempt, rng)
        flip_x = bool((s + attempt) % 2 == 1)
        flip_y = bool(((s // 2) + attempt) % 2 == 1)

        if topology == "detached_rotated":
            a_l, b_l, c_l, d_l, e_l, f_l = _SIX_VERTEX_LETTERS[
                (topo_idx + attempt) % len(_SIX_VERTEX_LETTERS)
            ]
            var = _pick_safe_variable(rng, (a_l, b_l, c_l, d_l, e_l, f_l))
            # Clean integer side triples + scale factors in {1.5, 2, 2.5} -> at most 1 decimal place.
            triples = (
                (Decimal("4"), Decimal("5"), Decimal("6")),
                (Decimal("6"), Decimal("7"), Decimal("8")),
                (Decimal("4"), Decimal("6"), Decimal("7")),
                (Decimal("5"), Decimal("6"), Decimal("8")),
                (Decimal("6"), Decimal("8"), Decimal("9")),
            )
            side_c, side_b, side_a = triples[(topo_idx + attempt) % len(triples)]
            scale_pool = (Decimal("1.5"), Decimal("2"), Decimal("2.5"))
            scale_k = scale_pool[(topo_idx // len(triples) + topo_idx + attempt) % len(scale_pool)]
            big_c = side_c * scale_k
            big_b = side_b * scale_k
            big_a = side_a * scale_k

            # Scale px_unit proportionally so both triangles sit cleanly side by side across k in {1.5, 2, 2.5}.
            max_big = float(max(big_a, big_b, big_c))
            px_unit = rng.uniform(96.0, 108.0) / max_big
            sm_a, sm_b, sm_c = solve_triangle_sss(
                (0.0, 0.0), 0.0, float(side_c) * px_unit, float(side_b) * px_unit, float(side_a) * px_unit
            )
            lg_d, lg_e, lg_f = solve_triangle_sss(
                (0.0, 0.0), 0.0, float(big_c) * px_unit, float(big_b) * px_unit, float(big_a) * px_unit
            )

            rot1 = _stratified_rotation(s, attempt, rng)
            rot2 = (rot1 + rng.uniform(55.0, 305.0)) % 360.0
            mirror_lg = bool((topo_idx + attempt) % 3 == 0)

            c_sm = ((sm_a[0] + sm_b[0] + sm_c[0]) / 3.0, (sm_a[1] + sm_b[1] + sm_c[1]) / 3.0)
            c_lg = ((lg_d[0] + lg_e[0] + lg_f[0]) / 3.0, (lg_d[1] + lg_e[1] + lg_f[1]) / 3.0)

            sm_rot = [rotate_point(vec_sub(p, c_sm), (0.0, 0.0), rot1) for p in (sm_a, sm_b, sm_c)]
            lg_rel = [vec_sub(p, c_lg) for p in (lg_d, lg_e, lg_f)]
            if mirror_lg:
                lg_rel = [(-p[0], p[1]) for p in lg_rel]
            lg_rot = [rotate_point(p, (0.0, 0.0), rot2) for p in lg_rel]

            larger_on_left = bool((topo_idx + attempt) % 2 == 1)
            sm_pos = (318.0, 130.0) if larger_on_left else (102.0, 130.0)
            lg_pos = (134.0, 130.0) if larger_on_left else (286.0, 130.0)

            a_pt, b_pt, c_pt = [vec_add(p, sm_pos) for p in sm_rot]
            d_pt, e_pt, f_pt = [vec_add(p, lg_pos) for p in lg_rot]

            points = {
                a_l: make_point(*a_pt, a_l, show_dot=True),
                b_l: make_point(*b_pt, b_l, show_dot=True),
                c_l: make_point(*c_pt, c_l, show_dot=True),
                d_l: make_point(*d_pt, d_l, show_dot=True),
                e_l: make_point(*e_pt, e_l, show_dot=True),
                f_l: make_point(*f_pt, f_l, show_dot=True),
            }
            segments = [
                make_segment(
                    a_l, b_l,
                    label=format_sa_length_label(side_c, decimal_places=1),
                    label_offset=_outward_seg_offset(a_pt, b_pt, sm_pos, 18.0),
                    seg_id="seg_sm_ab",
                ),
                make_segment(
                    a_l, c_l,
                    label=format_sa_length_label(side_b, decimal_places=1),
                    label_offset=_outward_seg_offset(a_pt, c_pt, sm_pos, 18.0),
                    seg_id="seg_sm_ac",
                ),
                make_segment(b_l, c_l, seg_id="seg_sm_bc"),
                make_segment(
                    d_l, e_l,
                    label=format_sa_length_label(big_c, decimal_places=1),
                    label_offset=_outward_seg_offset(d_pt, e_pt, lg_pos, 18.0),
                    seg_id="seg_lg_de",
                ),
                make_segment(
                    d_l, f_l,
                    label=var,
                    label_offset=_outward_seg_offset(d_pt, f_pt, lg_pos, 18.0),
                    seg_id="seg_lg_df",
                ),
                make_segment(e_l, f_l, seg_id="seg_lg_ef"),
            ]
            polygons = [
                make_polygon([a_l, b_l, c_l], fill="rgba(59, 130, 246, 0.08)"),
                make_polygon([d_l, e_l, f_l], fill="rgba(16, 185, 129, 0.08)"),
            ]
            use_markers = bool(topo_idx % 2 == 0)
            angles = [
                make_angle(
                    a_l, b_l, c_l, radius=18.0, marker="dot" if use_markers else None,
                    highlight=True, angle_id="ang_sm_a",
                ),
                make_angle(
                    d_l, e_l, f_l, radius=20.0, marker="dot" if use_markers else None,
                    highlight=True, angle_id="ang_lg_d",
                ),
                make_angle(
                    b_l, a_l, c_l, arc_count=2, radius=16.0, marker="cross" if use_markers else None,
                    angle_id="ang_sm_b",
                ),
                make_angle(
                    e_l, d_l, f_l, arc_count=2, radius=18.0, marker="cross" if use_markers else None,
                    angle_id="ang_lg_e",
                ),
            ]
            alt_text = (
                f"Two separate similar triangles {a_l}{b_l}{c_l} and {d_l}{e_l}{f_l} with proportional "
                f"sides (scale factor {format_sa_length_label(scale_k, unit='', decimal_places=1)}) "
                f"and matching angles."
            )
            raw_spec = build_diagram_spec(
                alt_text=alt_text, points=points, segments=segments, polygons=polygons, angles=angles
            )
            return transform_diagram_spec(
                raw_spec, rotation_deg=0.0, flip_x=False, flip_y=flip_y, margin=20.0
            )

        if topology == "nested_parallel":
            # Aligned parallel chevrons only — NO pre-marked dot spoilers on corresponding angles.
            a_l, b_l, c_l, d_l, e_l = _CONGRUENCE_FIVE_LETTERS[
                (topo_idx + attempt) % len(_CONGRUENCE_FIVE_LETTERS)
            ]
            var = _pick_safe_variable(rng, (a_l, b_l, c_l, d_l, e_l))
            # Clean (sub_a, sub_b, inner_base, outer_ac) ratios -> all side lengths & answers <= 1 d.p.
            ratio_choices = (
                (Decimal("4"), Decimal("2"), Decimal("6"), Decimal("7.5")),      # AB=6, BC=9
                (Decimal("6"), Decimal("3"), Decimal("8"), Decimal("10")),       # AB=9, BC=12
                (Decimal("5"), Decimal("2.5"), Decimal("6"), Decimal("8")),      # AB=7.5, BC=9
                (Decimal("4"), Decimal("4"), Decimal("5"), Decimal("9")),        # AB=8, BC=10
                (Decimal("6"), Decimal("2"), Decimal("9"), Decimal("10")),       # AB=8, BC=12
            )
            ad_val, db_val, de_val, ac_val = ratio_choices[(topo_idx + attempt) % len(ratio_choices)]
            ab_val = ad_val + db_val
            bc_val = (de_val * ab_val) / ad_val
            t_ratio = float(ad_val / ab_val)

            px_unit = rng.uniform(16.0, 19.0)
            b_pt, c_pt, a_pt = solve_triangle_sss(
                (110.0, 205.0),
                0.0,
                float(bc_val) * px_unit,
                float(ab_val) * px_unit,
                float(ac_val) * px_unit,
            )
            d_pt = vec_add(a_pt, vec_scale(vec_sub(b_pt, a_pt), t_ratio))
            e_pt = vec_add(a_pt, vec_scale(vec_sub(c_pt, a_pt), t_ratio))
            tri_cent = ((a_pt[0] + b_pt[0] + c_pt[0]) / 3.0, (a_pt[1] + b_pt[1] + c_pt[1]) / 3.0)

            points = {
                a_l: make_point(*a_pt, a_l, show_dot=True),
                b_l: make_point(*b_pt, b_l, show_dot=True),
                c_l: make_point(*c_pt, c_l, show_dot=True),
                d_l: make_point(*d_pt, d_l, show_dot=True),
                e_l: make_point(*e_pt, e_l, show_dot=True),
            }
            segments = [
                make_segment(
                    a_l, d_l,
                    label=format_sa_length_label(ad_val, decimal_places=1),
                    label_offset=_outward_seg_offset(a_pt, d_pt, tri_cent, 20.0),
                    seg_id="seg_ad",
                ),
                make_segment(
                    d_l, b_l,
                    label=format_sa_length_label(db_val, decimal_places=1),
                    label_offset=_outward_seg_offset(d_pt, b_pt, tri_cent, 20.0),
                    seg_id="seg_db",
                ),
                make_segment(a_l, e_l, seg_id="seg_ae"),
                make_segment(e_l, c_l, seg_id="seg_ec"),
                make_segment(
                    d_l, e_l, parallel_marks=1,
                    label=format_sa_length_label(de_val, decimal_places=1),
                    label_offset=_outward_seg_offset(d_pt, e_pt, b_pt, 16.0),
                    seg_id="seg_de",
                ),
                make_segment(
                    b_l, c_l, parallel_marks=1,
                    label=var,
                    label_offset=_outward_seg_offset(b_pt, c_pt, a_pt, 18.0),
                    seg_id="seg_bc",
                ),
            ]
            polygons = [
                make_polygon([a_l, b_l, c_l], fill="rgba(59, 130, 246, 0.06)"),
                make_polygon([a_l, d_l, e_l], fill="rgba(16, 185, 129, 0.10)"),
            ]
            angles: list[dict[str, Any]] = []
            alt_text = (
                f"Nested similar triangles {a_l}{d_l}{e_l} and {a_l}{b_l}{c_l} with "
                f"{d_l}{e_l} parallel to {b_l}{c_l}."
            )
            raw_spec = build_diagram_spec(
                alt_text=alt_text, points=points, segments=segments, polygons=polygons, angles=angles
            )
            return transform_diagram_spec(
                raw_spec, rotation_deg=rot_deg, flip_x=flip_x, flip_y=flip_y, margin=22.0
            )

        if topology == "nested_antiparallel":
            # SA CAPS exam trap: non-parallel internal segment DE with ONLY ONE crossed dot angle pair.
            a_l, b_l, c_l, d_l, e_l = _CONGRUENCE_FIVE_LETTERS[
                (topo_idx + attempt) % len(_CONGRUENCE_FIVE_LETTERS)
            ]
            var = _pick_safe_variable(rng, (a_l, b_l, c_l, d_l, e_l))
            # 6 true-Euclidean (AO=AC, AB, scale) pools -> all drawn & labelled lengths <= 1 d.p.
            antiparallel_pools = (
                (Decimal("10"), Decimal("12"), Decimal("0.5")),   # AD=5, DB=7, AE=6, EC=4
                (Decimal("12"), Decimal("15"), Decimal("0.5")),   # AD=6, DB=9, AE=7.5, EC=4.5
                (Decimal("8"), Decimal("10"), Decimal("0.5")),    # AD=4, DB=6, AE=5, EC=3
                (Decimal("10"), Decimal("15"), Decimal("0.4")),   # AD=4, DB=11, AE=6, EC=4
                (Decimal("12"), Decimal("16"), Decimal("0.5")),   # AD=6, DB=10, AE=8, EC=4
                (Decimal("9"), Decimal("12"), Decimal("0.5")),    # AD=4.5, DB=7.5, AE=6, EC=3
            )
            ac_val, ab_val, k_scale = antiparallel_pools[
                (topo_idx + attempt) % len(antiparallel_pools)
            ]
            ad_val = k_scale * ac_val
            db_val = ab_val - ad_val
            ae_val = k_scale * ab_val
            # Choose third side BC cleanly so △ABC is well-proportioned and wide-angled.
            bc_val = (ab_val + ac_val) * Decimal("0.45")
            px_scale = 185.0 / float(ab_val)

            a_pt, b_pt, c_pt = solve_triangle_sss(
                (100.0, 180.0), -18.0, float(ab_val) * px_scale, float(ac_val) * px_scale, float(bc_val) * px_scale
            )
            t_d = float(ad_val / ab_val)
            t_e = float(ae_val / ac_val)
            d_pt = vec_add(a_pt, vec_scale(vec_sub(b_pt, a_pt), t_d))
            e_pt = vec_add(a_pt, vec_scale(vec_sub(c_pt, a_pt), t_e))
            tri_cent = ((a_pt[0] + b_pt[0] + c_pt[0]) / 3.0, (a_pt[1] + b_pt[1] + c_pt[1]) / 3.0)

            points = {
                a_l: make_point(*a_pt, a_l, show_dot=True),
                b_l: make_point(*b_pt, b_l, show_dot=True),
                c_l: make_point(*c_pt, c_l, show_dot=True),
                d_l: make_point(*d_pt, d_l, show_dot=True),
                e_l: make_point(*e_pt, e_l, show_dot=True),
            }
            segments = [
                make_segment(
                    a_l, d_l,
                    label=format_sa_length_label(ad_val, decimal_places=1),
                    label_offset=_outward_seg_offset(a_pt, d_pt, tri_cent, 18.0),
                    seg_id="seg_ad",
                ),
                make_segment(
                    d_l, b_l,
                    label=format_sa_length_label(db_val, decimal_places=1),
                    label_offset=_outward_seg_offset(d_pt, b_pt, tri_cent, 18.0),
                    seg_id="seg_db",
                ),
                make_segment(
                    a_l, e_l,
                    label=format_sa_length_label(ae_val, decimal_places=1),
                    label_offset=_outward_seg_offset(a_pt, e_pt, tri_cent, 18.0),
                    seg_id="seg_ae",
                ),
                make_segment(
                    e_l, c_l,
                    label=var,
                    label_offset=_outward_seg_offset(e_pt, c_pt, tri_cent, 18.0),
                    seg_id="seg_ec",
                ),
                make_segment(d_l, e_l, seg_id="seg_antiparallel"),
                make_segment(b_l, c_l, seg_id="seg_bc"),
            ]
            polygons = [
                make_polygon([a_l, b_l, c_l], fill="rgba(59, 130, 246, 0.06)"),
                make_polygon([a_l, d_l, e_l], fill="rgba(245, 158, 11, 0.10)"),
            ]
            # Mark ONLY ONE equal-angle pair (dot on crossed sides); shared angle A is implicit.
            angles = [
                make_angle(d_l, a_l, e_l, radius=18.0, marker="dot", highlight=True, angle_id="ang_d_dot"),
                make_angle(c_l, a_l, b_l, radius=20.0, marker="dot", highlight=True, angle_id="ang_c_dot"),
            ]
            alt_text = (
                f"Nested similar triangles {a_l}{d_l}{e_l} and {a_l}{c_l}{b_l} with non-parallel "
                f"segment {d_l}{e_l} and one crossed equal-angle dot pair."
            )
            raw_spec = build_diagram_spec(
                alt_text=alt_text, points=points, segments=segments, polygons=polygons, angles=angles
            )
            return transform_diagram_spec(
                raw_spec, rotation_deg=rot_deg, flip_x=flip_x, flip_y=flip_y, margin=22.0
            )

        if topology == "shadow_right_pair":
            # Indirect measurement (sun-shadow / pole / tree): two upright right-angled
            # triangles on a shared horizontal ground baseline with parallel sun rays.
            a_l, b_l, c_l, d_l, e_l, f_l = _SIX_VERTEX_LETTERS[
                (topo_idx + attempt) % len(_SIX_VERTEX_LETTERS)
            ]
            var = _pick_safe_variable(rng, (a_l, b_l, c_l, d_l, e_l, f_l), ("h", "x", "y", "k", "m"))
            shadow_pools = (
                (Decimal("2"), Decimal("3"), Decimal("2")),       # pole 2 m, shadow 3 m -> tree 4 m, shadow 6 m
                (Decimal("1.5"), Decimal("2"), Decimal("3")),     # 1,5 m & 2 m -> 4,5 m & 6 m
                (Decimal("2"), Decimal("2.5"), Decimal("2")),     # 2 m & 2,5 m -> 4 m & 5 m
                (Decimal("2.5"), Decimal("3"), Decimal("2")),     # 2,5 m & 3 m -> 5 m & 6 m
                (Decimal("1.8"), Decimal("2.4"), Decimal("2.5")), # 1,8 m & 2,4 m -> 4,5 m & 6 m
                (Decimal("1.6"), Decimal("2"), Decimal("2.5")),   # 1,6 m & 2 m -> 4 m & 5 m
                (Decimal("3"), Decimal("2.5"), Decimal("2")),     # 3 m & 2,5 m -> 6 m & 5 m
            )
            small_h, small_s, scale_k = shadow_pools[(topo_idx + attempt) % len(shadow_pools)]
            big_h = small_h * scale_k
            big_s = small_s * scale_k

            px_unit = min(
                rng.uniform(118.0, 128.0) / float(big_h),
                rng.uniform(226.0, 244.0) / float(small_s + big_s),
            )
            gap = rng.uniform(44.0, 56.0)
            ground_y = 204.0
            x_left = 48.0

            b_pt = (x_left, ground_y)
            a_pt = (x_left, ground_y - float(small_h) * px_unit)
            c_pt = (x_left + float(small_s) * px_unit, ground_y)

            x_right = c_pt[0] + gap
            e_pt = (x_right, ground_y)
            d_pt = (x_right, ground_y - float(big_h) * px_unit)
            f_pt = (x_right + float(big_s) * px_unit, ground_y)

            sm_cent = ((a_pt[0] + b_pt[0] + c_pt[0]) / 3.0, (a_pt[1] + b_pt[1] + c_pt[1]) / 3.0)
            lg_cent = ((d_pt[0] + e_pt[0] + f_pt[0]) / 3.0, (d_pt[1] + e_pt[1] + f_pt[1]) / 3.0)

            points = {
                a_l: make_point(*a_pt, a_l, show_dot=True),
                b_l: make_point(*b_pt, b_l, show_dot=True),
                c_l: make_point(*c_pt, c_l, show_dot=True),
                d_l: make_point(*d_pt, d_l, show_dot=True),
                e_l: make_point(*e_pt, e_l, show_dot=True),
                f_l: make_point(*f_pt, f_l, show_dot=True),
            }
            segments = [
                make_segment(
                    a_l, b_l,
                    label=format_sa_length_label(small_h, unit="m", decimal_places=1),
                    label_offset=_outward_seg_offset(a_pt, b_pt, sm_cent, 22.0),
                    seg_id="seg_pole",
                ),
                make_segment(
                    b_l, c_l,
                    label=format_sa_length_label(small_s, unit="m", decimal_places=1),
                    label_offset=_outward_seg_offset(b_pt, c_pt, sm_cent, 20.0),
                    seg_id="seg_shadow_small",
                ),
                make_segment(
                    a_l, c_l, style="dashed", parallel_marks=1, seg_id="seg_sun_ray_small",
                ),
                make_segment(
                    c_l, e_l, style="dashed", seg_id="seg_ground_baseline",
                ),
                make_segment(
                    d_l, e_l,
                    label=var,
                    label_offset=_outward_seg_offset(d_pt, e_pt, lg_cent, 20.0),
                    seg_id="seg_tree",
                ),
                make_segment(
                    e_l, f_l,
                    label=format_sa_length_label(big_s, unit="m", decimal_places=1),
                    label_offset=_outward_seg_offset(e_pt, f_pt, lg_cent, 20.0),
                    seg_id="seg_shadow_large",
                ),
                make_segment(
                    d_l, f_l, style="dashed", parallel_marks=1, seg_id="seg_sun_ray_large",
                ),
            ]
            polygons = [
                make_polygon([a_l, b_l, c_l], fill="rgba(59, 130, 246, 0.08)"),
                make_polygon([d_l, e_l, f_l], fill="rgba(16, 185, 129, 0.08)"),
            ]
            angles = [
                make_angle(b_l, a_l, c_l, kind="right", radius=12.0, angle_id="ang_right_small"),
                make_angle(e_l, d_l, f_l, kind="right", radius=14.0, angle_id="ang_right_large"),
            ]
            alt_text = (
                f"Two upright right-angled similar triangles {a_l}{b_l}{c_l} and {d_l}{e_l}{f_l} "
                f"standing on a shared horizontal ground baseline with parallel sun rays, "
                f"right angles at {b_l} and {e_l}, and unknown height {var}."
            )
            raw_spec = build_diagram_spec(
                alt_text=alt_text, points=points, segments=segments, polygons=polygons, angles=angles
            )
            return transform_diagram_spec(
                raw_spec, rotation_deg=0.0, flip_x=flip_x, flip_y=False, margin=20.0
            )

        # bowtie_similar: aligned parallel bases, ZERO pre-marked vertically opposite dot spoilers.
        a_l, b_l, o_l, c_l, d_l = _CONGRUENCE_FIVE_LETTERS[
            (topo_idx + attempt) % len(_CONGRUENCE_FIVE_LETTERS)
        ]
        var = _pick_safe_variable(rng, (a_l, b_l, o_l, c_l, d_l))
        # Exact (a1=OA, b1=AB, k, aux_ob) pools -> all labelled values & answers <= 1 d.p.
        bowtie_pools = (
            (Decimal("4"), Decimal("6"), Decimal("1.5"), Decimal("5")),      # OC=6, CD=9
            (Decimal("4"), Decimal("5"), Decimal("2"), Decimal("4.5")),      # OC=8, CD=10
            (Decimal("6"), Decimal("8"), Decimal("1.5"), Decimal("7")),      # OC=9, CD=12
            (Decimal("3"), Decimal("5"), Decimal("2"), Decimal("4.5")),      # OC=6, CD=10
            (Decimal("4"), Decimal("6"), Decimal("2.5"), Decimal("5")),      # OC=10, CD=15
        )
        oa_val, ab_val, scale_k, ob_val = bowtie_pools[(topo_idx + attempt) % len(bowtie_pools)]
        oc_val = oa_val * scale_k

        total_span = float(oa_val + oc_val)
        px_unit = rng.uniform(180.0, 200.0) / total_span
        centre = (195.0, 130.0)
        _, a_pt, b_pt = solve_triangle_sss(
            centre,
            152.0,
            float(oa_val) * px_unit,
            float(ob_val) * px_unit,
            float(ab_val) * px_unit,
        )
        k_float = float(scale_k)
        c_pt = vec_add(centre, vec_scale(vec_sub(centre, a_pt), k_float))
        d_pt = vec_add(centre, vec_scale(vec_sub(centre, b_pt), k_float))

        points = {
            a_l: make_point(*a_pt, a_l, show_dot=True),
            b_l: make_point(*b_pt, b_l, show_dot=True),
            c_l: make_point(*c_pt, c_l, show_dot=True),
            d_l: make_point(*d_pt, d_l, show_dot=True),
            o_l: make_point(*centre, o_l, show_dot=True),
        }
        segments = [
            make_segment(
                o_l, a_l,
                label=format_sa_length_label(oa_val, decimal_places=1),
                label_offset=_outward_seg_offset(centre, a_pt, b_pt, 18.0),
                seg_id="seg_oa",
            ),
            make_segment(o_l, b_l, seg_id="seg_ob"),
            make_segment(
                o_l, c_l,
                label=format_sa_length_label(oc_val, decimal_places=1),
                label_offset=_outward_seg_offset(centre, c_pt, d_pt, 18.0),
                seg_id="seg_oc",
            ),
            make_segment(o_l, d_l, seg_id="seg_od"),
            make_segment(
                a_l, b_l, parallel_marks=1,
                label=format_sa_length_label(ab_val, decimal_places=1),
                label_offset=_outward_seg_offset(a_pt, b_pt, centre, 20.0),
                seg_id="seg_ab",
            ),
            make_segment(
                d_l, c_l, parallel_marks=1,
                label=var,
                label_offset=_outward_seg_offset(d_pt, c_pt, centre, 20.0),
                seg_id="seg_cd",
            ),
        ]
        polygons = [
            make_polygon([a_l, b_l, o_l], fill="rgba(59, 130, 246, 0.08)"),
            make_polygon([c_l, d_l, o_l], fill="rgba(16, 185, 129, 0.08)"),
        ]
        angles = []
        alt_text = (
            f"Similar triangles {a_l}{o_l}{b_l} and {c_l}{o_l}{d_l} meeting at {o_l} "
            f"with parallel bases {a_l}{b_l} and {c_l}{d_l}."
        )
        raw_spec = build_diagram_spec(
            alt_text=alt_text, points=points, segments=segments, polygons=polygons, angles=angles
        )
        return transform_diagram_spec(
            raw_spec, rotation_deg=rot_deg, flip_x=flip_x, flip_y=flip_y, margin=22.0
        )

    spec = build_validated_diagram(seed, _candidate)
    return spec, topology


def build_similar_triangles_demo(seed: int) -> dict[str, Any]:
    """Build a validated, 5-topology similar-triangles diagram_spec."""
    return _build_similar_triangles_with_meta(seed)[0]


# ---------------------------------------------------------------------------
# 6. Interior Angles of Polygons (3 Authentic Grade 9 CAPS & ATP Topologies)
# ---------------------------------------------------------------------------

_POLYGON_TOPOLOGIES: tuple[str, ...] = (
    "triangle_decomposition_table",
    "regular_polygon_interior",
    "irregular_polygon_unknown_angle",
)

_POLY_NAMES: dict[int, str] = {
    4: "quadrilateral",
    5: "pentagon",
    6: "hexagon",
    7: "heptagon",
    8: "octagon",
}


def _sample_clean_irregular_polygon(
    n: int,
    centre: Point2D,
    radius: float,
    rng: random.Random,
) -> list[Point2D]:
    """Sample a strictly convex irregular n-gon whose interior angles all lie in [65°, 148°]."""
    for _ in range(40):
        verts = convex_polygon_vertices(n, centre, radius, rng, irregular=True)
        degs = [
            compute_angle_degrees(verts[i], verts[(i - 1) % n], verts[(i + 1) % n])
            for i in range(n)
        ]
        if all(65.0 <= d <= 148.0 for d in degs):
            return verts
    # Deterministic gentle ellipse deformation guaranteed inside [65°, 148°] for n in {4, 5}.
    step = 360.0 / n
    sx, sy = 1.12, 0.90
    return [
        (
            centre[0] + radius * sx * math.cos(deg_to_rad(-90.0 + i * step)),
            centre[1] + radius * sy * math.sin(deg_to_rad(-90.0 + i * step)),
        )
        for i in range(n)
    ]


def _build_polygon_decomposition_with_meta(seed: int) -> tuple[dict[str, Any], str]:
    topology = _pick_topology(_POLYGON_TOPOLOGIES, seed)

    def _candidate(s: int, attempt: int) -> dict[str, Any]:
        rng = _attempt_rng(s, attempt)
        topo_idx = _topology_cycle_index(s, len(_POLYGON_TOPOLOGIES))
        letter_pool = _POLYGON_LETTER_SETS[(topo_idx + s + attempt) % len(_POLYGON_LETTER_SETS)]
        rot_deg = _stratified_rotation(s, attempt, rng)
        flip_x = bool((s + attempt) % 2 == 1)
        flip_y = bool(((s // 2) + attempt) % 2 == 1)

        if topology == "triangle_decomposition_table":
            # Convex n-gon (n in {5, 6, 7, 8}) decomposed into (n - 2) triangles via dashed diagonals.
            n = (5, 6, 7, 8)[topo_idx % 4]
            letters = letter_pool[:n]
            is_irregular = bool((topo_idx // 4 + attempt) % 2 == 0)
            verts = convex_polygon_vertices(
                n, (210.0, 130.0), rng.uniform(76.0, 88.0), rng, irregular=is_irregular
            )
            anchor_idx = (topo_idx + attempt) % n

            points = {
                letters[i]: make_point(*verts[i], letters[i], show_dot=True)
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
            polygons = [make_polygon(list(letters), fill="rgba(16, 185, 129, 0.08)")]
            angles: list[dict[str, Any]] = []
            kind_word = "convex" if is_irregular else "regular"
            alt_text = (
                f"A {kind_word} {_POLY_NAMES[n]} {''.join(letters)} decomposed from vertex "
                f"{letters[anchor_idx]} by {n - 3} dashed diagonals into {n - 2} triangles."
            )

        elif topology == "regular_polygon_interior":
            # Regular convex n-gon (n in {5, 6, 8} -> exact 108°, 120°, 135°), tickMarks=1, NO diagonals.
            n = (5, 6, 8)[topo_idx % 3]
            letters = letter_pool[:n]
            var = _pick_safe_variable(rng, letters)
            verts = convex_polygon_vertices(n, (210.0, 130.0), rng.uniform(76.0, 88.0), rng, irregular=False)
            ann_idx = (topo_idx + attempt) % n
            prev_idx = (ann_idx - 1) % n
            next_idx = (ann_idx + 1) % n

            points = {
                letters[i]: make_point(*verts[i], letters[i], show_dot=True)
                for i in range(n)
            }
            segments = [
                make_segment(
                    letters[i],
                    letters[(i + 1) % n],
                    style="solid",
                    tick_marks=1,
                    seg_id=f"seg_side_{i}",
                )
                for i in range(n)
            ]
            polygons = [make_polygon(list(letters), fill="rgba(16, 185, 129, 0.08)")]
            angles = [
                make_angle(
                    letters[ann_idx],
                    letters[prev_idx],
                    letters[next_idx],
                    radius=22.0,
                    label=var,
                    highlight=True,
                    angle_id="ang_regular_unknown",
                )
            ]
            alt_text = (
                f"A regular {_POLY_NAMES[n]} {''.join(letters)} with equal-side ticks on all {n} sides "
                f"and interior angle {var} at {letters[ann_idx]}."
            )

        else:  # irregular_polygon_unknown_angle
            # Irregular convex quadrilateral (n=4, sum 360°) or pentagon (n=5, sum 540°), NO diagonals.
            n = (4, 5)[topo_idx % 2]
            letters = letter_pool[:n]
            var = _pick_safe_variable(rng, letters)
            verts = _sample_clean_irregular_polygon(n, (210.0, 130.0), rng.uniform(80.0, 92.0), rng)
            drawn_degs = [
                compute_angle_degrees(verts[i], verts[(i - 1) % n], verts[(i + 1) % n])
                for i in range(n)
            ]
            unknown_idx = (topo_idx + attempt) % n
            given_ints: dict[int, int] = {}
            for i in range(n):
                if i != unknown_idx:
                    given_ints[i] = int(round_half_up(drawn_degs[i], 0))
            target_sum = (n - 2) * 180
            exact_nth = target_sum - sum(given_ints.values())
            # Guarantee exact_nth matches drawn_degs[unknown_idx] within <= 3.0° (mathematically <= 2.0°).
            if abs(exact_nth - drawn_degs[unknown_idx]) > 3.0:
                diff_sign = 1 if exact_nth > drawn_degs[unknown_idx] else -1
                adj_idx = (unknown_idx + 1) % n
                given_ints[adj_idx] += diff_sign

            points = {
                letters[i]: make_point(*verts[i], letters[i], show_dot=True)
                for i in range(n)
            }
            segments = [
                make_segment(letters[i], letters[(i + 1) % n], style="solid", seg_id=f"seg_side_{i}")
                for i in range(n)
            ]
            polygons = [make_polygon(list(letters), fill="rgba(16, 185, 129, 0.08)")]
            angles = []
            for i in range(n):
                prev_idx = (i - 1) % n
                next_idx = (i + 1) % n
                if i == unknown_idx:
                    angles.append(
                        make_angle(
                            letters[i],
                            letters[prev_idx],
                            letters[next_idx],
                            radius=20.0,
                            label=var,
                            highlight=True,
                            angle_id=f"ang_unknown_{i}",
                        )
                    )
                else:
                    angles.append(
                        make_angle(
                            letters[i],
                            letters[prev_idx],
                            letters[next_idx],
                            radius=18.0,
                            label=format_sa_angle_label(given_ints[i], 0),
                            highlight=False,
                            angle_id=f"ang_given_{i}",
                        )
                    )
            alt_text = (
                f"An irregular convex {_POLY_NAMES[n]} {''.join(letters)} with {n - 1} given integer "
                f"interior angles and unknown interior angle {var} at {letters[unknown_idx]}."
            )

        raw_spec = build_diagram_spec(
            alt_text=alt_text, points=points, segments=segments, polygons=polygons, angles=angles
        )
        return transform_diagram_spec(
            raw_spec, rotation_deg=rot_deg, flip_x=flip_x, flip_y=flip_y, margin=22.0
        )

    spec = build_validated_diagram(seed, _candidate)
    return spec, topology


def build_polygon_decomposition_demo(seed: int) -> dict[str, Any]:
    """Build a validated, 3-topology CAPS interior-angles-of-polygons diagram_spec."""
    return _build_polygon_decomposition_with_meta(seed)[0]


# ---------------------------------------------------------------------------
# Preview Registry, Single-Seed Bundle & 12-Seed Contact Sheet API
# ---------------------------------------------------------------------------

_PREVIEW_REGISTRY: tuple[tuple[str, str, str, Callable[[int], tuple[dict[str, Any], str]]], ...] = (
    (
        "parallel_transversal",
        "Parallel Lines and Transversals",
        "parallel_lines",
        _build_parallel_transversal_with_meta,
    ),
    (
        "triangle_exterior_angle",
        "Exterior Angle of a Triangle",
        "triangles",
        _build_triangle_exterior_angle_with_meta,
    ),
    (
        "quadrilateral_diagonals",
        "Quadrilaterals and Diagonals",
        "quadrilaterals",
        _build_quadrilateral_diagonals_with_meta,
    ),
    (
        "congruent_triangles",
        "Congruent Triangles",
        "congruence",
        _build_congruent_triangles_with_meta,
    ),
    (
        "similar_triangles",
        "Similar Triangles and Scale Factor",
        "similarity",
        _build_similar_triangles_with_meta,
    ),
    (
        "polygon_decomposition",
        "Interior Angles of Polygons",
        "polygons",
        _build_polygon_decomposition_with_meta,
    ),
)

_PREVIEW_BY_ID: dict[str, tuple[str, str, str, Callable[[int], tuple[dict[str, Any], str]]]] = {
    item[0]: item for item in _PREVIEW_REGISTRY
}

PREVIEW_CONCEPT_IDS: tuple[str, ...] = tuple(item[0] for item in _PREVIEW_REGISTRY)


def get_geometry_preview_bundle(seed: int) -> list[dict[str, Any]]:
    """Return all 6 canonical Grade 9 Geometry preview specs with deterministic validation."""
    bundle: list[dict[str, Any]] = []
    for item_id, title, concept_tag, builder_fn in _PREVIEW_REGISTRY:
        spec, topology = builder_fn(seed)
        errors = validate_diagram_spec(spec)
        bundle.append(
            {
                "id": item_id,
                "title": title,
                "concept_tag": concept_tag,
                "seed": seed,
                "topology": topology,
                "diagram_spec": spec,
                "validation_errors": errors,
            }
        )
    return bundle


def get_geometry_contact_sheet(
    concept_id: str,
    start_seed: int = 1,
    count: int = 12,
) -> dict[str, Any]:
    """Generate a batched contact sheet of ``count`` consecutive seeded diagrams with diversity telemetry."""
    if concept_id not in _PREVIEW_BY_ID:
        valid_ids = ", ".join(PREVIEW_CONCEPT_IDS)
        raise UnknownConceptError(
            f"Unknown geometry concept_id {concept_id!r}. Expected one of: {valid_ids}."
        )
    if start_seed < 1:
        raise ValueError(f"start_seed must be >= 1, got {start_seed}.")
    if count < 1 or count > 24:
        raise ValueError(f"count must be in 1..24, got {count}.")

    item_id, title, concept_tag, builder_fn = _PREVIEW_BY_ID[concept_id]
    diagrams: list[dict[str, Any]] = []
    topologies_seen: set[str] = set()
    full_fps: set[tuple[Any, ...]] = set()
    shape_fps: set[tuple[Any, ...]] = set()
    orientation_buckets: set[int] = set()
    valid_count = 0

    for seed in range(start_seed, start_seed + count):
        try:
            spec, topology = builder_fn(seed)
        except (ValueError, RuntimeError) as exc:
            raise ValueError(
                f"Geometry generator failed for concept_id={concept_id!r}, seed={seed}: {exc}"
            ) from exc
        errors = validate_diagram_spec(spec)
        if not errors:
            valid_count += 1
        topologies_seen.add(topology)
        shape_fp = diagram_shape_orientation_fingerprint(spec, topology=topology)
        full_fp = diagram_structural_fingerprint(spec, topology=topology)
        shape_fps.add(shape_fp)
        full_fps.add(full_fp)
        orientation_buckets.add(int(shape_fp[4]))

        diagrams.append(
            {
                "id": item_id,
                "title": title,
                "concept_tag": concept_tag,
                "seed": seed,
                "topology": topology,
                "diagram_spec": spec,
                "validation_errors": errors,
            }
        )

    return {
        "concept_id": item_id,
        "title": title,
        "start_seed": start_seed,
        "count": count,
        "telemetry": {
            "valid_count": valid_count,
            "total_count": count,
            "unique_topologies": sorted(topologies_seen),
            "unique_topology_count": len(topologies_seen),
            "unique_full_fingerprints": len(full_fps),
            "label_agnostic_unique_shapes": len(shape_fps),
            "orientation_buckets": len(orientation_buckets),
        },
        "diagrams": diagrams,
    }
