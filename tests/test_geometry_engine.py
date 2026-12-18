"""Behavioural unit tests for Stage 0.6 analytic geometry kernel, bidirectional scaling pipeline,
AABB/Jordan-curve layout solver, CAPS-aligned preview builders, and contact sheet dev routes.
"""

from __future__ import annotations

import ast
import copy
import math
import random
import re
from decimal import Decimal
from pathlib import Path
from typing import Any

import pytest
from app.api.practice import PracticeExampleResponse, PracticeNextResponse
from app.generators.base import GeneratedProblemBundle, InteractiveWorkedExample
from app.main import create_app
from generators.grade9._geometry import (
    align_parallel_segment_directions,
    build_diagram_spec,
    build_quadrilateral_family_tree_spec,
    build_validated_diagram,
    compute_angle_degrees,
    convex_polygon_vertices,
    deg_to_rad,
    diagram_shape_orientation_fingerprint,
    diagram_structural_fingerprint,
    foot_of_perpendicular,
    format_sa_diagram_number,
    intersect_lines,
    make_angle,
    make_point,
    make_polygon,
    make_segment,
    parallel_through,
    point_at_angle,
    point_on_ray,
    rad_to_deg,
    reflect_point_across_line,
    solve_triangle_aas,
    solve_triangle_sas,
    solve_triangle_sss,
    transform_diagram_spec,
    validate_diagram_spec,
    validate_internal_diagonal_label_placement,
    validate_unequal_angle_markings,
    vec_add,
    vec_cross,
    vec_dot,
    vec_len,
    vec_scale,
    vec_sub,
    vec_unit,
)
from generators.grade9._geometry_layout import (
    _classify_segments_for_angle,
    _segments_intersect_or_graze,
    _segments_properly_intersect,
    aabb_intersects,
    compute_angle_label_position,
    compute_segment_midpoint_label_position,
    compute_unobstructed_mark_positions,
    estimate_label_aabb,
    point_to_segment_distance,
    resolve_angle_label_placement,
    safe_arc_radius,
    segment_intersects_aabb,
)
from generators.grade9._geometry_preview import (
    PREVIEW_CONCEPT_IDS,
    build_bowtie_congruence_demo,
    build_congruent_triangles_demo,
    build_parallel_transversal_demo,
    build_polygon_decomposition_demo,
    build_quadrilateral_diagonals_demo,
    build_similar_triangles_demo,
    build_triangle_exterior_angle_demo,
    get_geometry_contact_sheet,
    get_geometry_preview_bundle,
)
from httpx import ASGITransport, AsyncClient

_RAW_DECIMAL_POINT_RE = re.compile(r"\d\.\d")
_NUMERIC_DEGREE_LABEL_RE = re.compile(r"^(\d+(?:,\d+)?)°$")
_INTEGER_DEGREE_LABEL_RE = re.compile(r"^\d+°$")
_NUMERIC_LENGTH_LABEL_RE = re.compile(r"^(\d+(?:,\d+)?)\s*cm$")
_VARIABLE_LABEL_SET: frozenset[str] = frozenset({"x", "y", "k", "a", "m"})

_ALL_BUILDERS = (
    ("parallel_transversal", build_parallel_transversal_demo),
    ("triangle_exterior_angle", build_triangle_exterior_angle_demo),
    ("quadrilateral_diagonals", build_quadrilateral_diagonals_demo),
    ("congruent_triangles", build_congruent_triangles_demo),
    ("similar_triangles", build_similar_triangles_demo),
    ("polygon_decomposition", build_polygon_decomposition_demo),
)

_EXPECTED_TOPOLOGY_COUNTS: dict[str, int] = {
    "parallel_transversal": 4,
    "triangle_exterior_angle": 4,
    "quadrilateral_diagonals": 4,
    "congruent_triangles": 5,
    "similar_triangles": 5,
    "polygon_decomposition": 3,
}


def _collect_rendered_labels(spec: dict[str, Any]) -> list[str]:
    """Extract all non-empty rendered text labels (including subLabels) from a diagram_spec."""
    labels: list[str] = []
    for pt in spec.get("points", {}).values():
        lbl = pt.get("label")
        if isinstance(lbl, str) and lbl.strip():
            labels.append(lbl)
    for seg in spec.get("segments", []):
        lbl = seg.get("label")
        if isinstance(lbl, str) and lbl.strip():
            labels.append(lbl)
    for ang in spec.get("angles", []):
        lbl = ang.get("label")
        if isinstance(lbl, str) and lbl.strip():
            labels.append(lbl)
        sub = ang.get("subLabel")
        if isinstance(sub, str) and sub.strip():
            labels.append(sub)
    return labels


# ---------------------------------------------------------------------------
# 1. Analytic Kernel & Rigid Transform Tests
# ---------------------------------------------------------------------------


def test_analytic_geometry_primitives_and_solvers() -> None:
    """Verify exactness of vector primitives, triangle solvers, intersections, reflections, and polygons."""
    assert math.isclose(rad_to_deg(deg_to_rad(135.0)), 135.0, abs_tol=1e-9)
    assert vec_add((1.0, 2.0), (3.0, -5.0)) == (4.0, -3.0)
    assert vec_sub((4.0, -3.0), (1.0, 2.0)) == (3.0, -5.0)
    assert vec_scale((2.0, -3.0), 2.5) == (5.0, -7.5)
    assert math.isclose(vec_len((3.0, 4.0)), 5.0, abs_tol=1e-9)
    ux, uy = vec_unit((3.0, 4.0))
    assert math.isclose(ux, 0.6, abs_tol=1e-9) and math.isclose(uy, 0.8, abs_tol=1e-9)
    assert math.isclose(vec_dot((2.0, 3.0), (-3.0, 2.0)), 0.0, abs_tol=1e-9)
    assert math.isclose(vec_cross((1.0, 0.0), (0.0, 1.0)), 1.0, abs_tol=1e-9)

    # point_at_angle supports absolute, relative, and reference-point forms.
    p1 = point_on_ray((10.0, 20.0), 30.0, 50.0)
    p2 = point_at_angle((10.0, 20.0), 30.0, 50.0)
    p3 = point_at_angle((10.0, 20.0), 10.0, 20.0, 50.0)
    p4 = point_at_angle((10.0, 20.0), (60.0, 20.0), 30.0, 50.0)
    for pt in (p2, p3, p4):
        assert math.isclose(pt[0], p1[0], abs_tol=1e-6)
        assert math.isclose(pt[1], p1[1], abs_tol=1e-6)

    # SAS triangle exactness.
    a, b, c = solve_triangle_sas((50.0, 180.0), 0.0, 120.0, 62.5, 95.0)
    assert math.isclose(vec_len(vec_sub(b, a)), 120.0, abs_tol=1e-6)
    assert math.isclose(vec_len(vec_sub(c, a)), 95.0, abs_tol=1e-6)
    assert math.isclose(compute_angle_degrees(a, b, c), 62.5, abs_tol=1e-6)

    # AAS triangle exactness.
    a2, b2, c2 = solve_triangle_aas((40.0, 200.0), 12.0, 140.0, 34.0, 71.0)
    assert math.isclose(vec_len(vec_sub(b2, a2)), 140.0, abs_tol=1e-6)
    assert math.isclose(compute_angle_degrees(a2, b2, c2), 34.0, abs_tol=1e-6)
    assert math.isclose(compute_angle_degrees(b2, a2, c2), 71.0, abs_tol=1e-6)
    assert math.isclose(compute_angle_degrees(c2, a2, b2), 75.0, abs_tol=1e-6)

    # SSS triangle exactness (Law of Cosines: 3-4-5 scaled by 25).
    a3, b3, c3 = solve_triangle_sss((20.0, 180.0), 0.0, 125.0, 100.0, 75.0)
    assert math.isclose(vec_len(vec_sub(b3, a3)), 125.0, abs_tol=1e-6)
    assert math.isclose(vec_len(vec_sub(c3, a3)), 100.0, abs_tol=1e-6)
    assert math.isclose(vec_len(vec_sub(c3, b3)), 75.0, abs_tol=1e-6)
    assert math.isclose(compute_angle_degrees(c3, a3, b3), 90.0, abs_tol=1e-6)

    # Line intersection, perpendicular foot, parallel_through, reflection.
    hit = intersect_lines((0.0, 0.0), (10.0, 10.0), (0.0, 10.0), (10.0, 0.0))
    assert hit is not None and math.isclose(hit[0], 5.0) and math.isclose(hit[1], 5.0)
    assert intersect_lines((0.0, 0.0), (10.0, 0.0), (0.0, 5.0), (10.0, 5.0)) is None

    foot = foot_of_perpendicular((40.0, 10.0), (0.0, 50.0), (100.0, 80.0))
    assert math.isclose(compute_angle_degrees(foot, (40.0, 10.0), (100.0, 80.0)), 90.0, abs_tol=1e-6)

    par_end = parallel_through((10.0, 20.0), (0.0, 0.0), (30.0, 40.0), 50.0)
    assert math.isclose(par_end[0], 40.0, abs_tol=1e-6)
    assert math.isclose(par_end[1], 60.0, abs_tol=1e-6)

    ref = reflect_point_across_line(c, a, b)
    assert math.isclose(vec_len(vec_sub(ref, a)), vec_len(vec_sub(c, a)), abs_tol=1e-6)
    assert math.isclose(vec_len(vec_sub(ref, b)), vec_len(vec_sub(c, b)), abs_tol=1e-6)

    # Strictly convex irregular polygons for n in {5, 6, 7, 8}.
    rng = random.Random(42)
    for n in (5, 6, 7, 8):
        verts = convex_polygon_vertices(n, (210.0, 130.0), 80.0, rng, irregular=True)
        assert len(verts) == n
        signs = set()
        for i in range(n):
            p_prev, p_curr, p_next = verts[(i - 1) % n], verts[i], verts[(i + 1) % n]
            cross = vec_cross(vec_sub(p_curr, p_prev), vec_sub(p_next, p_curr))
            signs.add(1 if cross > 0 else -1)
            deg = compute_angle_degrees(p_curr, p_prev, p_next)
            assert 45.0 <= deg <= 160.0
        assert len(signs) == 1, f"Irregular {n}-gon was not strictly convex."


def test_align_parallel_segments_and_rigid_transform() -> None:
    """Parallel alignment flips opposing segments cleanly (including mark T), and transform_diagram_spec preserves validity."""
    pts = {
        "A": make_point(60.0, 80.0, "A", show_dot=False),
        "B": make_point(260.0, 80.0, "B", show_dot=False),
        "C": make_point(260.0, 170.0, "C", show_dot=False),
        "D": make_point(60.0, 170.0, "D", show_dot=False),
    }
    segs = [
        make_segment(
            "A", "B", arrows="end", parallel_marks=1, extend_start=5.0, extend_end=12.0,
            parallel_mark_t=0.35,
        ),
        make_segment(
            "C", "D", arrows="start", parallel_marks=1, tick_marks=1, extend_start=10.0, extend_end=4.0,
            parallel_mark_t=0.30, tick_mark_t=0.72,
        ),
    ]
    assert "tickMarkT" not in segs[0]
    assert segs[0]["parallelMarkT"] == 0.35
    aligned = align_parallel_segment_directions(pts, segs)
    assert aligned[1]["from"] == "D" and aligned[1]["to"] == "C"
    assert aligned[1]["arrows"] == "end"
    assert aligned[1]["extendStart"] == 4.0 and aligned[1]["extendEnd"] == 10.0
    assert aligned[1]["parallelMarkT"] == 0.7
    assert aligned[1]["tickMarkT"] == 0.28

    # Bidirectional scaling scales a tiny triangle UP to fill the viewBox comfortably.
    small_a, small_b, small_c = solve_triangle_aas((180.0, 140.0), 0.0, 60.0, 48.0, 62.0)
    small_raw = build_diagram_spec(
        alt_text="Tiny triangle bidirectional upscale test.",
        points={
            "A": make_point(*small_a, "A"),
            "B": make_point(*small_b, "B"),
            "C": make_point(*small_c, "C"),
        },
        segments=[
            make_segment("A", "B", style="solid"),
            make_segment("B", "C", style="internal"),
            make_segment("C", "A", style="solid"),
        ],
    )
    upscaled = transform_diagram_spec(small_raw, rotation_deg=0.0)
    assert validate_diagram_spec(upscaled) == []
    up_ab = vec_len(
        vec_sub(
            (upscaled["points"]["B"]["x"], upscaled["points"]["B"]["y"]),
            (upscaled["points"]["A"]["x"], upscaled["points"]["A"]["y"]),
        )
    )
    assert up_ab > 90.0

    # Transform a triangle across arbitrary rotations & flips and verify full validation passes.
    a_pt, b_pt, c_pt = solve_triangle_aas((80.0, 190.0), 0.0, 160.0, 32.0, 70.0)
    raw = build_diagram_spec(
        alt_text="Transform test triangle.",
        points={
            "A": make_point(*a_pt, "A"),
            "B": make_point(*b_pt, "B"),
            "C": make_point(*c_pt, "C"),
        },
        segments=[
            make_segment("A", "B"),
            make_segment("B", "C"),
            make_segment("C", "A"),
        ],
        angles=[
            make_angle("A", "B", "C", radius=22.0, label="2x + 10°", highlight=True),
            make_angle("B", "A", "C", radius=22.0, label="70°"),
        ],
    )
    for rot in (0.0, 47.0, 138.0, 229.0, 312.0):
        for fx, fy in ((False, False), (True, False), (False, True), (True, True)):
            transformed = transform_diagram_spec(raw, rotation_deg=rot, flip_x=fx, flip_y=fy)
            assert validate_diagram_spec(transformed) == []
            # Narrow 32° angle at A must automatically receive leader-line callout.
            ang_a = transformed["angles"][0]
            assert "labelAnchor" in ang_a and "leaderTo" in ang_a


# ---------------------------------------------------------------------------
# 2. AABB Layout Solver, Leader Lines, Negative Validator & Fingerprinting Tests
# ---------------------------------------------------------------------------


def test_aabb_primitives_and_narrow_angle_leader_line_solver() -> None:
    """Verify conservative AABB metrics, exact segment-AABB intersections, and automatic leader lines."""
    narrow_box = estimate_label_aabb("1", 100.0, 100.0)
    wide_box = estimate_label_aabb("2x + 15°", 100.0, 100.0)
    assert (wide_box[2] - wide_box[0]) > (narrow_box[2] - narrow_box[0]) * 3.0
    assert aabb_intersects(narrow_box, wide_box)
    assert not aabb_intersects(narrow_box, estimate_label_aabb("A", 140.0, 100.0))

    box = (90.0, 90.0, 110.0, 110.0)
    assert segment_intersects_aabb((70.0, 100.0), (130.0, 100.0), box)
    assert segment_intersects_aabb((80.0, 80.0), (120.0, 120.0), box)
    assert segment_intersects_aabb((95.0, 95.0), (105.0, 105.0), box)
    assert not segment_intersects_aabb((70.0, 80.0), (130.0, 80.0), box)
    assert not segment_intersects_aabb((0.0, 0.0), (85.0, 85.0), box)

    # safe_arc_radius respects [14, preferred] and 0.32 * min_edge.
    pts = {
        "V": make_point(100.0, 100.0, "V"),
        "R1": make_point(160.0, 100.0, "R1"),
        "R2": make_point(100.0, 160.0, "R2"),
    }
    r = safe_arc_radius(pts, "V", "R1", "R2", preferred=28.0)
    assert 14.0 <= r <= 0.32 * 60.0 + 0.05

    # Narrow 30° angle triggers leader line automatically; wide 90° uncrowded angle does not.
    a_pt, b_pt, c_pt = solve_triangle_aas((70.0, 190.0), 0.0, 220.0, 30.0, 60.0)
    spec = build_diagram_spec(
        alt_text="Leader line test.",
        points={
            "A": make_point(*a_pt, "A", dx=-18.0, dy=12.0),
            "B": make_point(*b_pt, "B", dx=18.0, dy=12.0),
            "C": make_point(*c_pt, "C", dx=0.0, dy=-18.0),
        },
        segments=[
            make_segment("A", "B"),
            make_segment("B", "C"),
            make_segment("C", "A"),
        ],
        angles=[
            make_angle("A", "B", "C", radius=22.0, label="3x - 6°", highlight=True),
            make_angle("C", "A", "B", radius=22.0, label="90°"),
        ],
    )
    resolved = resolve_angle_label_placement(spec)
    assert validate_diagram_spec(resolved) == []
    assert "labelAnchor" in resolved["angles"][0] and "leaderTo" in resolved["angles"][0]
    assert "labelAnchor" not in resolved["angles"][1]


def test_validator_catches_out_of_bounds_point_and_label() -> None:
    """Negative test: validator rejects points and label AABB corners outside [14, W-14] x [14, H-14]."""
    bad_point_spec = build_diagram_spec(
        alt_text="Out of bounds vertex test.",
        points={
            "A": make_point(5.0, 120.0, "A", dx=16.0, dy=0.0),
            "B": make_point(200.0, 120.0, "B", dx=0.0, dy=-16.0),
            "C": make_point(120.0, 220.0, "C", dx=0.0, dy=16.0),
        },
        segments=[
            make_segment("A", "B"),
            make_segment("B", "C"),
            make_segment("C", "A"),
        ],
    )
    errors_pt = validate_diagram_spec(bad_point_spec)
    assert any("Bounds violation" in err and "vertex 'A'" in err for err in errors_pt)

    bad_label_spec = build_diagram_spec(
        alt_text="Out of bounds vertex label test.",
        points={
            "A": make_point(200.0, 24.0, "A", dx=0.0, dy=-10.0),
            "B": make_point(100.0, 200.0, "B", dx=-18.0, dy=18.0),
            "C": make_point(300.0, 200.0, "C", dx=18.0, dy=18.0),
        },
        segments=[
            make_segment("A", "B"),
            make_segment("B", "C"),
            make_segment("C", "A"),
        ],
    )
    errors_lbl = validate_diagram_spec(bad_label_spec)
    assert any("Bounds violation" in err and "vertex label 'A'" in err for err in errors_lbl)


def test_validator_catches_degenerate_acute_angle() -> None:
    """Negative test: validator rejects an arc angle smaller than 18 degrees."""
    spec = build_diagram_spec(
        alt_text="Degenerate acute angle test.",
        points={
            "O": make_point(60.0, 140.0, "O", dx=-18.0, dy=0.0),
            "A": make_point(340.0, 140.0, "A", dx=18.0, dy=-14.0),
            "B": make_point(340.0, 185.0, "B", dx=18.0, dy=16.0),
        },
        segments=[
            make_segment("O", "A"),
            make_segment("O", "B"),
        ],
        angles=[
            make_angle("O", "A", "B", kind="arc", radius=24.0, label="9°", label_radius=46.0),
        ],
    )
    assert compute_angle_degrees((60.0, 140.0), (340.0, 140.0), (340.0, 185.0)) < 18.0
    errors = validate_diagram_spec(spec)
    assert any("Degenerate arc angle" in err for err in errors)


def test_validator_catches_non_right_angle_marker() -> None:
    """Negative test: validator rejects a right-angle marker on a non-90 degree angle."""
    spec = build_diagram_spec(
        alt_text="Invalid right-angle marker test.",
        points={
            "O": make_point(120.0, 180.0, "O", dx=-18.0, dy=16.0),
            "A": make_point(280.0, 180.0, "A", dx=18.0, dy=16.0),
            "B": make_point(220.0, 80.0, "B", dx=0.0, dy=-18.0),
        },
        segments=[
            make_segment("O", "A"),
            make_segment("O", "B"),
        ],
        angles=[
            make_angle("O", "A", "B", kind="right", radius=14.0),
        ],
    )
    actual_deg = compute_angle_degrees((120.0, 180.0), (280.0, 180.0), (220.0, 80.0))
    assert not (85.0 <= actual_deg <= 95.0)
    errors = validate_diagram_spec(spec)
    assert any("Invalid right-angle marker" in err for err in errors)


def test_validator_catches_colliding_labels_and_label_segment_intersection() -> None:
    """Negative tests: validator catches overlapping label AABBs and labels intersecting segments."""
    spec = build_diagram_spec(
        alt_text="Colliding labels and segment overlap test.",
        points={
            "A": make_point(100.0, 140.0, "A", dx=45.0, dy=0.0),
            "B": make_point(200.0, 140.0, "B", dx=-45.0, dy=0.0),
            "C": make_point(150.0, 60.0, "C", dx=0.0, dy=-18.0),
        },
        segments=[
            make_segment("A", "B"),
            make_segment("B", "C"),
            make_segment("C", "A"),
        ],
    )
    # Labels A (145, 140) and B (155, 140) collide with each other AND intersect segment A-B.
    errors = validate_diagram_spec(spec)
    assert any("Label collision" in err for err in errors)
    assert any("Label-segment collision" in err for err in errors)


def test_validator_catches_parallel_chevron_misalignment_and_arrowhead_dot() -> None:
    """Negative tests: validator catches opposing chevrons, arrow dots, out-of-range mark T, and illegal leader crossings."""
    spec = build_diagram_spec(
        alt_text="Parallel misalignment and arrow dot test.",
        points={
            "A": make_point(80.0, 80.0, "A", dx=-18.0, dy=0.0, show_dot=True),
            "B": make_point(320.0, 80.0, "B", dx=18.0, dy=0.0, show_dot=False),
            "C": make_point(320.0, 180.0, "C", dx=18.0, dy=0.0, show_dot=False),
            "D": make_point(80.0, 180.0, "D", dx=-18.0, dy=0.0, show_dot=False),
        },
        segments=[
            make_segment("A", "B", arrows="both", parallel_marks=1, parallel_mark_t=0.08),
            make_segment("C", "D", arrows="both", parallel_marks=1, tick_marks=1, tick_mark_t=0.92),
        ],
    )
    errors = validate_diagram_spec(spec)
    assert any("Parallel chevron misalignment" in err for err in errors)
    assert any("Arrowhead dot violation" in err and "'A'" in err for err in errors)
    assert any("parallelMarkT" in err for err in errors)
    assert any("tickMarkT" in err for err in errors)

    # Unobstructed mark placement offsets parallelMarkT and tickMarkT cleanly when both are present.
    marked = compute_unobstructed_mark_positions(spec)
    seg_cd = marked["segments"][1]
    assert 0.20 <= seg_cd["parallelMarkT"] <= 0.80
    assert 0.20 <= seg_cd["tickMarkT"] <= 0.80
    assert abs(seg_cd["parallelMarkT"] - seg_cd["tickMarkT"]) >= 0.08

    # Negative test: leader line crossing a non-incident opposite side must be rejected.
    bad_leader_spec = build_diagram_spec(
        alt_text="Illegal leader-line crossing test.",
        points={
            "A": make_point(90.0, 190.0, "A", dx=-18.0, dy=12.0),
            "B": make_point(270.0, 190.0, "B", dx=18.0, dy=12.0),
            "C": make_point(180.0, 60.0, "C", dx=0.0, dy=-18.0),
        },
        segments=[
            make_segment("A", "B"),
            make_segment("B", "C"),
            make_segment("C", "A"),
        ],
        angles=[
            make_angle(
                "A", "B", "C", radius=22.0, label="55°",
                leader_to=(108.0, 178.0), label_anchor=(310.0, 120.0),
            ),
        ],
    )
    leader_errors = validate_diagram_spec(bad_leader_spec)
    assert any("Leader-line crossing violation" in err for err in leader_errors)


def test_shape_orientation_fingerprint_is_strictly_label_agnostic() -> None:
    """Renaming vertices and angle labels must NOT change diagram_shape_orientation_fingerprint."""
    spec_a = build_triangle_exterior_angle_demo(seed=1)
    spec_b = copy.deepcopy(spec_a)

    # Rename all point keys and labels + angle labels without changing a single coordinate.
    rename_map = {pid: f"V{i}" for i, pid in enumerate(spec_b["points"].keys())}
    new_points = {}
    for old_id, pt in spec_b["points"].items():
        new_id = rename_map[old_id]
        pt_copy = copy.deepcopy(pt)
        if pt_copy["label"]:
            pt_copy["label"] = new_id
        new_points[new_id] = pt_copy
    spec_b["points"] = new_points
    for seg in spec_b["segments"]:
        seg["from"] = rename_map[seg["from"]]
        seg["to"] = rename_map[seg["to"]]
    for poly in spec_b["polygons"]:
        poly["vertices"] = [rename_map[v] for v in poly["vertices"]]
    for ang in spec_b["angles"]:
        ang["vertex"] = rename_map[ang["vertex"]]
        ang["ray1"] = rename_map[ang["ray1"]]
        ang["ray2"] = rename_map[ang["ray2"]]
        if ang.get("label"):
            ang["label"] = "q"
    spec_b["altText"] = "Completely different alt text."

    assert diagram_shape_orientation_fingerprint(spec_a, "acute_scalene") == (
        diagram_shape_orientation_fingerprint(spec_b, "acute_scalene")
    )
    assert diagram_structural_fingerprint(spec_a, "acute_scalene") != (
        diagram_structural_fingerprint(spec_b, "acute_scalene")
    )


# ---------------------------------------------------------------------------
# 3. All 6 Multi-Topology Builders, Honesty & Structural Invariants
# ---------------------------------------------------------------------------


def test_all_six_preview_builders_pass_60_seeds_honesty_and_sa_comma() -> None:
    """All 6 preview builders across seeds 1..60 (360 diagrams) pass validation, SA comma, chevron alignment & crossing bans."""
    total_checked = 0
    honesty_angles_checked = 0
    leader_line_angles_seen = 0
    sublabels_seen = 0
    markers_seen = 0

    for name, builder in _ALL_BUILDERS:
        for seed in range(1, 61):
            spec = builder(seed)
            errors = validate_diagram_spec(spec)
            assert errors == [], f"{name} (seed={seed}) failed validation: {errors}"

            # SA decimal comma invariant: zero raw decimal points inside rendered labels.
            for lbl in _collect_rendered_labels(spec):
                assert not _RAW_DECIMAL_POINT_RE.search(lbl), (
                    f"{name} (seed={seed}) emitted raw decimal point in label {lbl!r}."
                )

            pts = spec["points"]
            segs = spec["segments"]
            polys = spec.get("polygons", [])

            # Aligned parallel chevrons (unit vec_dot > 0) for every parallel group.
            par_groups: dict[int, list[tuple[float, float]]] = {1: [], 2: []}
            for seg in segs:
                pm = seg.get("parallelMarks", 0)
                if pm in (1, 2):
                    p1 = (float(pts[seg["from"]]["x"]), float(pts[seg["from"]]["y"]))
                    p2 = (float(pts[seg["to"]]["x"]), float(pts[seg["to"]]["y"]))
                    par_groups[pm].append(vec_unit(vec_sub(p2, p1)))
            for pm, uvecs in par_groups.items():
                for i in range(1, len(uvecs)):
                    assert vec_dot(uvecs[0], uvecs[i]) > 0.0, (
                        f"{name} (seed={seed}) parallelMarks={pm} chevron misalignment."
                    )

            # Strict mathematical honesty & zero non-incident/diagonal leader-line crossings.
            for ang in spec["angles"]:
                if ang.get("labelAnchor") and ang.get("leaderTo"):
                    leader_line_angles_seen += 1
                    anchor_pt = (float(ang["labelAnchor"]["x"]), float(ang["labelAnchor"]["y"]))
                    target_pt = (float(ang["leaderTo"]["x"]), float(ang["leaderTo"]["y"]))
                    forbidden_segs, incident_segs = _classify_segments_for_angle(pts, segs, polys, ang)
                    for seg_name, s1, s2 in forbidden_segs:
                        assert not _segments_properly_intersect(target_pt, anchor_pt, s1, s2), (
                            f"{name} (seed={seed}) leader crossed forbidden segment {seg_name}."
                        )
                    incident_crossings = sum(
                        1
                        for _, s1, s2 in incident_segs
                        if _segments_properly_intersect(target_pt, anchor_pt, s1, s2)
                    )
                    assert incident_crossings <= 1
                if ang.get("subLabel"):
                    sublabels_seen += 1
                if ang.get("marker") in {"dot", "cross"}:
                    markers_seen += 1
                raw_lbl = ang.get("label") or ""
                m = _NUMERIC_DEGREE_LABEL_RE.match(raw_lbl)
                if m:
                    expected_deg = float(m.group(1).replace(",", "."))
                    actual_deg = compute_angle_degrees(
                        (pts[ang["vertex"]]["x"], pts[ang["vertex"]]["y"]),
                        (pts[ang["ray1"]]["x"], pts[ang["ray1"]]["y"]),
                        (pts[ang["ray2"]]["x"], pts[ang["ray2"]]["y"]),
                    )
                    assert abs(actual_deg - expected_deg) <= 0.6, (
                        f"{name} (seed={seed}) dishonest angle label {raw_lbl!r} vs actual {actual_deg:.2f}°."
                    )
                    honesty_angles_checked += 1

            total_checked += 1

    assert total_checked == 360
    assert honesty_angles_checked >= 200
    assert leader_line_angles_seen >= 20
    assert sublabels_seen >= 20
    assert markers_seen >= 30


def test_congruence_seed_971860_regression_and_minimal_caps_givens() -> None:
    """Regression test for Congruence Seed 971860: valid, aligned parallel chevrons, minimal CAPS givens."""
    spec = build_congruent_triangles_demo(971860)
    assert validate_diagram_spec(spec) == []
    pts = spec["points"]
    par_segs = [seg for seg in spec["segments"] if seg.get("parallelMarks", 0) > 0]
    if len(par_segs) >= 2:
        u0 = vec_unit(
            vec_sub(
                (float(pts[par_segs[0]["to"]]["x"]), float(pts[par_segs[0]["to"]]["y"])),
                (float(pts[par_segs[0]["from"]]["x"]), float(pts[par_segs[0]["from"]]["y"])),
            )
        )
        for seg in par_segs[1:]:
            u = vec_unit(
                vec_sub(
                    (float(pts[seg["to"]]["x"]), float(pts[seg["to"]]["y"])),
                    (float(pts[seg["from"]]["x"]), float(pts[seg["from"]]["y"])),
                )
            )
            assert vec_dot(u0, u) > 0.0
            assert 0.15 <= float(seg["parallelMarkT"]) <= 0.85

    # Strict CAPS minimal givens: zero decimal angles, no dot/cross spoiler on unknown/central angles.
    for ang in spec["angles"]:
        lbl = (ang.get("label") or "").strip()
        if _NUMERIC_DEGREE_LABEL_RE.match(lbl):
            assert _INTEGER_DEGREE_LABEL_RE.match(lbl), f"Decimal angle emitted on seed 971860: {lbl!r}"
        assert ang.get("marker") not in {"dot", "cross"}


def test_caps_honesty_invariants_across_all_builders() -> None:
    """Verify strict SA CAPS pedagogical honesty invariants across seeds."""
    # 1. Zero decimal angles on congruent_triangles, quadrilateral_diagonals, and triangle_exterior_angle.
    for concept_id in ("congruent_triangles", "quadrilateral_diagonals", "triangle_exterior_angle"):
        for start_seed in (1, 25):
            sheet = get_geometry_contact_sheet(concept_id, start_seed=start_seed, count=24)
            for item in sheet["diagrams"]:
                spec = item["diagram_spec"]
                for ang in spec["angles"]:
                    lbl = (ang.get("label") or "").strip()
                    if _NUMERIC_DEGREE_LABEL_RE.match(lbl):
                        assert _INTEGER_DEGREE_LABEL_RE.match(lbl), (
                            f"{concept_id} seed={item['seed']} ({item['topology']}) emitted decimal angle {lbl!r}."
                        )
                    # 2. No angle carrying dot/cross marker also carries an unknown variable label.
                    if ang.get("marker") in {"dot", "cross"}:
                        assert lbl not in _VARIABLE_LABEL_SET, (
                            f"{concept_id} seed={item['seed']} put variable {lbl!r} on marked angle."
                        )

    # 3. congruent_triangles varies vertex letter sets across seeds for EVERY topology,
    #    uses solid common sides (never dashed), and bowtie_hourglass never labels central O.
    cong_letters_by_topo: dict[str, set[tuple[str, ...]]] = {}
    for start_seed in (1, 25):
        sheet = get_geometry_contact_sheet("congruent_triangles", start_seed=start_seed, count=24)
        for item in sheet["diagrams"]:
            topo = item["topology"]
            spec = item["diagram_spec"]
            pts = spec["points"]
            vset = tuple(sorted(pt["label"] for pt in pts.values() if pt["label"]))
            cong_letters_by_topo.setdefault(topo, set()).add(vset)

            for seg in spec["segments"]:
                assert seg["style"] == "solid", (
                    f"congruent_triangles seed={item['seed']} ({topo}) used non-solid segment style {seg['style']!r}."
                )

            if topo == "bowtie_hourglass":
                # Identify central intersection vertex O (the unique vertex of degree 4).
                degree: dict[str, int] = {}
                for seg in spec["segments"]:
                    degree[seg["from"]] = degree.get(seg["from"], 0) + 1
                    degree[seg["to"]] = degree.get(seg["to"], 0) + 1
                central_vertices = {v for v, d in degree.items() if d == 4}
                assert len(central_vertices) == 1
                labelled_verts = [
                    ang["vertex"] for ang in spec["angles"] if (ang.get("label") or "").strip()
                ]
                assert not all(v in central_vertices for v in labelled_verts), (
                    f"bowtie_hourglass seed={item['seed']} placed given and unknown on central vertex."
                )
                assert all(ang.get("marker") not in {"dot", "cross"} for ang in spec["angles"])

    assert len(cong_letters_by_topo) == 5
    for topo, vsets in cong_letters_by_topo.items():
        assert len(vsets) >= 3, f"congruent_triangles topology {topo!r} did not vary letter pools: {vsets}"

    # 4. similar_triangles: nested_parallel and bowtie_similar have zero dot/cross spoilers;
    #    all side length labels have at most 1 decimal place.
    for start_seed in (1, 25):
        sheet = get_geometry_contact_sheet("similar_triangles", start_seed=start_seed, count=24)
        for item in sheet["diagrams"]:
            topo = item["topology"]
            spec = item["diagram_spec"]
            if topo in {"nested_parallel", "bowtie_similar"}:
                assert all(
                    ang.get("marker") not in {"dot", "cross"} for ang in spec["angles"]
                ), f"{topo} seed={item['seed']} leaked dot/cross angle spoiler."
            if topo == "nested_antiparallel":
                dot_count = sum(1 for ang in spec["angles"] if ang.get("marker") == "dot")
                cross_count = sum(1 for ang in spec["angles"] if ang.get("marker") == "cross")
                assert dot_count == 2 and cross_count == 0
            for seg in spec["segments"]:
                lbl = (seg.get("label") or "").strip()
                m = _NUMERIC_LENGTH_LABEL_RE.match(lbl)
                if m and "," in m.group(1):
                    frac = m.group(1).split(",", 1)[1]
                    assert len(frac) <= 1, f"similar_triangles seed={item['seed']} had >1 decimal place: {lbl!r}"

    # 5. quadrilateral_diagonals uses internal solid diagonals (zero dashed segments).
    q_sheet = get_geometry_contact_sheet("quadrilateral_diagonals", start_seed=1, count=16)
    for item in q_sheet["diagrams"]:
        segs = item["diagram_spec"]["segments"]
        assert all(seg["style"] != "dashed" for seg in segs)
        assert any(seg["style"] == "internal" for seg in segs)


def test_similar_triangles_proportional_pixel_honesty() -> None:
    """Numeric side length labels on similar triangles must match actual drawn pixel ratios."""
    sheet = get_geometry_contact_sheet("similar_triangles", start_seed=1, count=12)
    ratios_checked = 0
    for item in sheet["diagrams"]:
        spec = item["diagram_spec"]
        pts = spec["points"]
        numeric_segs: list[tuple[float, float]] = []
        for seg in spec["segments"]:
            lbl = seg.get("label") or ""
            m = _NUMERIC_LENGTH_LABEL_RE.match(lbl)
            if m:
                val = float(m.group(1).replace(",", "."))
                p1 = (pts[seg["from"]]["x"], pts[seg["from"]]["y"])
                p2 = (pts[seg["to"]]["x"], pts[seg["to"]]["y"])
                numeric_segs.append((val, vec_len(vec_sub(p2, p1))))
        if len(numeric_segs) >= 2:
            base_val, base_px = numeric_segs[0]
            expected_px_per_unit = base_px / base_val
            for val, px in numeric_segs[1:]:
                actual_px_per_unit = px / val
                assert abs(actual_px_per_unit - expected_px_per_unit) / expected_px_per_unit < 0.04, (
                    f"Similar triangles seed={item['seed']} ({item['topology']}) non-proportional sides."
                )
                ratios_checked += 1
    assert ratios_checked >= 20


@pytest.mark.parametrize("name,builder", _ALL_BUILDERS)
def test_preview_builder_varies_parametrically_across_seeds(name: str, builder: Any) -> None:
    """Across seeds 1..10, each builder varies vertex label sets, geometry, and rendered labels."""
    vertex_label_sets: set[tuple[str, ...]] = set()
    coordinate_signatures: set[tuple[tuple[float, float], ...]] = set()
    rendered_label_sets: set[tuple[str, ...]] = set()

    for seed in range(1, 11):
        spec = builder(seed)
        pts = spec["points"]
        v_labels = tuple(sorted(pt["label"] for pt in pts.values() if pt["label"]))
        coords = tuple(sorted((pt["x"], pt["y"]) for pt in pts.values()))
        labels = tuple(sorted(_collect_rendered_labels(spec)))
        vertex_label_sets.add(v_labels)
        coordinate_signatures.add(coords)
        rendered_label_sets.add(labels)

    assert len(vertex_label_sets) >= 2, f"{name} produced static vertex labels across seeds 1..10."
    assert len(coordinate_signatures) >= 2, f"{name} produced static coordinates across seeds 1..10."
    assert len(rendered_label_sets) >= 2, f"{name} produced static rendered labels across seeds 1..10."


def test_congruent_triangles_alias_and_bowtie_ratio() -> None:
    """Backwards-compatible alias holds and bowtie_hourglass is strictly 1 of 5 topologies."""
    assert build_bowtie_congruence_demo is build_congruent_triangles_demo
    sheet = get_geometry_contact_sheet("congruent_triangles", start_seed=1, count=15)
    topos = [d["topology"] for d in sheet["diagrams"]]
    assert set(topos) == {
        "shared_side_reflection",
        "parallelogram_diagonal",
        "altitude_rhs",
        "detached_rotated",
        "bowtie_hourglass",
    }
    assert topos.count("bowtie_hourglass") == 3  # Exactly 1 of 5 across 15 seeds


def test_polygon_decomposition_structural_invariant() -> None:
    """Polygon builder hits all 3 CAPS topologies with exact diagonal, tick, and interior-angle sum invariants."""
    sheet = get_geometry_contact_sheet("polygon_decomposition", start_seed=1, count=24)
    seen_decomp_ns: set[int] = set()
    seen_reg_ns: set[int] = set()
    seen_irreg_ns: set[int] = set()
    seen_topos: set[str] = set()

    for item in sheet["diagrams"]:
        spec = item["diagram_spec"]
        topo = item["topology"]
        pts = spec["points"]
        seen_topos.add(topo)
        n = len(spec["polygons"][0]["vertices"])
        dashed_count = sum(1 for seg in spec["segments"] if seg["style"] == "dashed")
        solid_count = sum(1 for seg in spec["segments"] if seg["style"] == "solid")

        if topo == "triangle_decomposition_table":
            assert n in {5, 6, 7, 8}
            seen_decomp_ns.add(n)
            assert dashed_count == n - 3
            assert solid_count == n
            assert spec["angles"] == []
        elif topo == "regular_polygon_interior":
            assert n in {5, 6, 8}
            seen_reg_ns.add(n)
            assert dashed_count == 0
            assert solid_count == n
            assert all(seg["tickMarks"] == 1 for seg in spec["segments"])
            assert len(spec["angles"]) == 1
            assert spec["angles"][0]["label"] in _VARIABLE_LABEL_SET
        elif topo == "irregular_polygon_unknown_angle":
            assert n in {4, 5}
            seen_irreg_ns.add(n)
            assert dashed_count == 0
            assert solid_count == n
            assert len(spec["angles"]) == n

            given_vals: list[int] = []
            unknown_angles: list[dict[str, Any]] = []
            for ang in spec["angles"]:
                lbl = (ang.get("label") or "").strip()
                if _INTEGER_DEGREE_LABEL_RE.match(lbl):
                    given_vals.append(int(lbl[:-1]))
                else:
                    assert lbl in _VARIABLE_LABEL_SET
                    unknown_angles.append(ang)

            assert len(given_vals) == n - 1
            assert len(unknown_angles) == 1
            exact_unknown = (n - 2) * 180 - sum(given_vals)
            unk = unknown_angles[0]
            drawn_unknown = compute_angle_degrees(
                (pts[unk["vertex"]]["x"], pts[unk["vertex"]]["y"]),
                (pts[unk["ray1"]]["x"], pts[unk["ray1"]]["y"]),
                (pts[unk["ray2"]]["x"], pts[unk["ray2"]]["y"]),
            )
            assert abs(exact_unknown - drawn_unknown) <= 5.0
            assert sum(given_vals) + exact_unknown == (n - 2) * 180
        else:
            pytest.fail(f"Unexpected polygon topology {topo!r}.")

    assert seen_decomp_ns == {5, 6, 7, 8}
    assert seen_reg_ns == {5, 6, 8}
    assert seen_irreg_ns == {4, 5}
    assert seen_topos == {
        "triangle_decomposition_table",
        "regular_polygon_interior",
        "irregular_polygon_unknown_angle",
    }


# ---------------------------------------------------------------------------
# 4. Guard 6 (ROUND_HALF_UP AST Compliance) & UTF-8 Zero-BOM Check
# ---------------------------------------------------------------------------


def test_sa_diagram_number_formatting_and_no_raw_round() -> None:
    """Verify ROUND_HALF_UP, SA decimal comma, thousands space, and zero raw Python round() calls."""
    assert format_sa_diagram_number(Decimal("2.25"), decimal_places=1) == "2,3"
    assert format_sa_diagram_number(Decimal("2.35"), decimal_places=1) == "2,4"
    assert format_sa_diagram_number(Decimal("1250.50"), decimal_places=2) == "1 250,5"
    assert (
        format_sa_diagram_number(Decimal("1250.50"), decimal_places=2, strip_trailing_zeros=False)
        == "1 250,50"
    )
    assert format_sa_diagram_number(Decimal("12.0"), max_decimals=1) == "12"
    assert format_sa_diagram_number(45) == "45"

    repo_root = Path(__file__).resolve().parent.parent
    for rel_path in (
        "generators/grade9/_geometry.py",
        "generators/grade9/_geometry_layout.py",
        "generators/grade9/_geometry_preview.py",
    ):
        src_path = repo_root / rel_path
        raw_bytes = src_path.read_bytes()
        assert not raw_bytes.startswith(b"\xef\xbb\xbf"), f"UTF-8 BOM detected in {rel_path}"
        tree = ast.parse(raw_bytes.decode("utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
                assert node.func.id != "round", f"Raw Python round() found in {rel_path}"


def test_optional_diagram_spec_backwards_compatibility() -> None:
    """Optional diagram_spec defaults to None across question and worked-example schemas."""
    we = InteractiveWorkedExample(
        rule_summary_sa_latex="Test rule",
        example_prompt_sa_latex="Evaluate $2 + 3$.",
        faded_step_prompt_latex=r"$2 + 3 = \square$",
        faded_step_canonical_answer="5",
    )
    assert we.diagram_spec is None

    bundle = GeneratedProblemBundle(
        node_id="gr9_num_001",
        cognitive_level=1,
        prompt_sa_latex="Evaluate $2 + 3$.",
    )
    assert bundle.diagram_spec is None

    ex_resp = PracticeExampleResponse(
        node_id="gr9_num_001",
        cognitive_level=1,
        topic_title="Real Numbers",
    )
    assert ex_resp.diagram_spec is None

    assert PracticeNextResponse.model_fields["diagram_spec"].default is None


# ---------------------------------------------------------------------------
# 5. 12-Seed Contact Sheet Diversity Telemetry & Dev FastAPI Endpoints
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("concept_id", PREVIEW_CONCEPT_IDS)
def test_contact_sheet_12_seed_diversity_telemetry(concept_id: str) -> None:
    """Every concept's 12-seed contact sheet achieves 100% validity, full topologies, and rich variety."""
    sheet = get_geometry_contact_sheet(concept_id, start_seed=1, count=12)
    tel = sheet["telemetry"]
    assert sheet["concept_id"] == concept_id
    assert sheet["start_seed"] == 1
    assert sheet["count"] == 12
    assert len(sheet["diagrams"]) == 12
    assert tel["valid_count"] == 12
    assert tel["total_count"] == 12
    assert tel["unique_topology_count"] == _EXPECTED_TOPOLOGY_COUNTS[concept_id]
    assert tel["unique_full_fingerprints"] == 12
    assert tel["label_agnostic_unique_shapes"] >= 10
    assert tel["orientation_buckets"] >= 6


def test_contact_sheet_rejects_invalid_arguments() -> None:
    """get_geometry_contact_sheet raises ValueError on unknown concept_id or out-of-range params."""
    with pytest.raises(ValueError, match="Unknown geometry concept_id"):
        get_geometry_contact_sheet("nonexistent_concept")
    with pytest.raises(ValueError, match="start_seed"):
        get_geometry_contact_sheet("parallel_transversal", start_seed=0, count=12)
    with pytest.raises(ValueError, match="count"):
        get_geometry_contact_sheet("parallel_transversal", start_seed=1, count=25)


@pytest.mark.asyncio
async def test_dev_geometry_preview_endpoint_returns_six_valid_diagrams() -> None:
    """GET /v1/dev/geometry-preview?seed=7 returns HTTP 200 with 6 valid multi-topology diagrams."""
    transport = ASGITransport(app=create_app())
    async with AsyncClient(transport=transport, base_url="http://testserver") as client:
        response = await client.get("/v1/dev/geometry-preview", params={"seed": 7})
    assert response.status_code == 200

    payload = response.json()
    assert payload["seed"] == 7
    diagrams = payload["diagrams"]
    assert len(diagrams) == 6

    ids = {item["id"] for item in diagrams}
    assert ids == set(PREVIEW_CONCEPT_IDS)
    for item in diagrams:
        assert item["seed"] == 7
        assert item["topology"]
        assert item["validation_errors"] == []
        assert validate_diagram_spec(item["diagram_spec"]) == []
        assert item["title"] == item["title"].strip()
        assert not item["title"].isupper()

    # Determinism check: calling bundle directly for seed=7 matches API payload.
    assert payload["diagrams"] == get_geometry_preview_bundle(7)


@pytest.mark.asyncio
async def test_dev_geometry_preview_sheet_endpoint() -> None:
    """GET /v1/dev/geometry-preview/sheet returns 12 valid diagrams + telemetry and 404/422 on bad input."""
    transport = ASGITransport(app=create_app())
    async with AsyncClient(transport=transport, base_url="http://testserver") as client:
        ok_resp = await client.get(
            "/v1/dev/geometry-preview/sheet",
            params={"concept_id": "congruent_triangles", "start_seed": 1, "count": 12},
        )
        not_found_resp = await client.get(
            "/v1/dev/geometry-preview/sheet",
            params={"concept_id": "unknown_concept"},
        )
        invalid_count_resp = await client.get(
            "/v1/dev/geometry-preview/sheet",
            params={"concept_id": "parallel_transversal", "count": 25},
        )

    assert ok_resp.status_code == 200
    payload = ok_resp.json()
    assert payload == get_geometry_contact_sheet("congruent_triangles", start_seed=1, count=12)
    assert payload["telemetry"]["valid_count"] == 12
    assert payload["telemetry"]["unique_topology_count"] == 5

    assert not_found_resp.status_code == 404
    assert invalid_count_resp.status_code == 422


# ---------------------------------------------------------------------------
# 6. Stage 0.6b Audit Seed Regressions & Dev Error-Handling Contracts
# ---------------------------------------------------------------------------


def _extract_variable_letters(label: str) -> set[str]:
    """Extract lowercase unknown variable letters from a rendered angle or segment label."""
    cleaned = re.sub(r"\bcm\b", "", label.strip())
    return {ch.lower() for ch in cleaned if ch.isalpha()}


def test_stage_06b_triangle_exterior_angle_981599_sheet_all_valid() -> None:
    """Regression: triangle_exterior_angle seeds 981599..981610 return 12/12 valid diagrams."""
    sheet = get_geometry_contact_sheet("triangle_exterior_angle", start_seed=981599, count=12)
    assert sheet["telemetry"]["valid_count"] == 12
    assert sheet["telemetry"]["total_count"] == 12
    assert len(sheet["diagrams"]) == 12
    for item in sheet["diagrams"]:
        assert item["validation_errors"] == []
        assert validate_diagram_spec(item["diagram_spec"]) == []


@pytest.mark.parametrize("seed", (933300, 122320))
def test_stage_06b_bowtie_similar_parallel_chevron_alignment_regressions(seed: int) -> None:
    """Regression: bowtie_similar seeds 933300 and 122320 pass validation with aligned parallel chevrons."""
    spec = build_similar_triangles_demo(seed)
    assert validate_diagram_spec(spec) == []

    pts = spec["points"]
    groups: dict[int, list[tuple[float, float]]] = {}
    for seg in spec["segments"]:
        mark = int(seg.get("parallelMarks", 0) or 0)
        if mark > 0:
            p_from = (float(pts[seg["from"]]["x"]), float(pts[seg["from"]]["y"]))
            p_to = (float(pts[seg["to"]]["x"]), float(pts[seg["to"]]["y"]))
            groups.setdefault(mark, []).append(vec_unit(vec_sub(p_to, p_from)))

    assert groups, f"Expected parallelMarks > 0 segments on similar_triangles seed {seed}."
    for mark, unit_vecs in groups.items():
        assert len(unit_vecs) >= 2
        u_ref = unit_vecs[0]
        for u_seg in unit_vecs[1:]:
            assert vec_dot(u_ref, u_seg) > 0.0, (
                f"seed={seed} parallelMarks={mark} opposing unit vectors {u_ref} vs {u_seg}."
            )


@pytest.mark.parametrize(
    ("name", "builder", "seed"),
    (
        ("parallel_transversal", build_parallel_transversal_demo, 981602),
        ("parallel_transversal", build_parallel_transversal_demo, 981606),
        ("quadrilateral_diagonals", build_quadrilateral_diagonals_demo, 845224),
        ("quadrilateral_diagonals", build_quadrilateral_diagonals_demo, 845228),
        ("triangle_exterior_angle", build_triangle_exterior_angle_demo, 597886),
    ),
)
def test_stage_06b_audit_seed_leader_clearance_bounds_and_variable_hygiene(
    name: str,
    builder: Any,
    seed: int,
) -> None:
    """Regression: audited seeds have zero leader/label/diagonal crossings and zero variable-vertex clashes."""
    spec = builder(seed)
    assert validate_diagram_spec(spec) == [], f"{name} seed={seed} failed validation."

    pts = spec["points"]
    segs = spec["segments"]
    polys = spec.get("polygons", [])

    vertex_boxes: list[tuple[str, tuple[float, float, float, float]]] = []
    vertex_letters_lower: set[str] = set()
    for pid, pt in pts.items():
        lbl = str(pt.get("label", "") or "").strip()
        if lbl:
            vertex_letters_lower.add(lbl.lower())
            off = pt["labelOffset"]
            lx = float(pt["x"]) + float(off["dx"])
            ly = float(pt["y"]) + float(off["dy"])
            vertex_boxes.append((pid, estimate_label_aabb(lbl, lx, ly)))

    # Verify zero non-incident segment, internal diagonal, or vertex-label leader crossings.
    for ang in spec["angles"]:
        if ang.get("labelAnchor") and ang.get("leaderTo"):
            anchor_pt = (float(ang["labelAnchor"]["x"]), float(ang["labelAnchor"]["y"]))
            target_pt = (float(ang["leaderTo"]["x"]), float(ang["leaderTo"]["y"]))
            forbidden_segs, incident_segs = _classify_segments_for_angle(pts, segs, polys, ang)
            for seg_name, s1, s2 in forbidden_segs:
                assert not _segments_intersect_or_graze(target_pt, anchor_pt, s1, s2, tol=1.0), (
                    f"{name} seed={seed} leader crossed/grazed forbidden segment {seg_name}."
                )
            incident_hits = sum(
                1
                for _, s1, s2 in incident_segs
                if _segments_properly_intersect(target_pt, anchor_pt, s1, s2)
            )
            assert incident_hits <= 1
            for pid, vbox in vertex_boxes:
                assert not segment_intersects_aabb(target_pt, anchor_pt, vbox), (
                    f"{name} seed={seed} leader crossed vertex label '{pid}'."
                )

        ang_lbl = (ang.get("label") or "").strip()
        if ang_lbl:
            clashes = _extract_variable_letters(ang_lbl) & vertex_letters_lower
            assert not clashes, f"{name} seed={seed} variable/vertex clash {clashes} in angle {ang_lbl!r}."

    for seg in segs:
        seg_lbl = (seg.get("label") or "").strip()
        if seg_lbl:
            clashes = _extract_variable_letters(seg_lbl) & vertex_letters_lower
            assert not clashes, f"{name} seed={seed} variable/vertex clash {clashes} in segment {seg_lbl!r}."


def test_validator_rejects_leader_line_crossing_vertex_label_aabb() -> None:
    """Negative test: validate_diagram_spec rejects a leader line intersecting a vertex label AABB."""
    spec = build_diagram_spec(
        alt_text="Leader crossing vertex label test.",
        points={
            "A": make_point(90.0, 190.0, "A", dx=-18.0, dy=12.0),
            "B": make_point(270.0, 190.0, "B", dx=18.0, dy=12.0),
            "C": make_point(180.0, 60.0, "C", dx=22.0, dy=-6.0),
        },
        segments=[
            make_segment("A", "B"),
            make_segment("B", "C"),
            make_segment("C", "A"),
        ],
        angles=[
            make_angle(
                "C", "A", "B", radius=22.0, label="50°",
                leader_to=(180.0, 75.0), label_anchor=(245.0, 42.0),
            ),
        ],
    )
    errors = validate_diagram_spec(spec)
    assert any("Leader-line label crossing violation" in err and "vertex:C" in err for err in errors)


@pytest.mark.asyncio
async def test_dev_geometry_preview_sheet_404_only_for_unknown_concept(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """GET /v1/dev/geometry-preview/sheet returns 404 for unknown concept_id and 500 for generator ValueError."""
    transport = ASGITransport(app=create_app())
    async with AsyncClient(transport=transport, base_url="http://testserver") as client:
        resp_404 = await client.get(
            "/v1/dev/geometry-preview/sheet",
            params={"concept_id": "does_not_exist"},
        )
    assert resp_404.status_code == 404

    def _boom(*args: Any, **kwargs: Any) -> dict[str, Any]:
        raise ValueError("Geometry generator failed for concept_id='parallel_transversal', seed=99: boom")

    monkeypatch.setattr("app.api.dev.get_geometry_contact_sheet", _boom)
    async with AsyncClient(transport=transport, base_url="http://testserver") as client:
        resp_500 = await client.get(
            "/v1/dev/geometry-preview/sheet",
            params={"concept_id": "parallel_transversal", "start_seed": 99, "count": 1},
        )
    assert resp_500.status_code == 500
    assert "seed=99" in resp_500.json()["detail"]


# ---------------------------------------------------------------------------
# 7. Phase 1A Kernel Contracts: Option B arcCount=0, equalGroup & Diagonal Labels
# ---------------------------------------------------------------------------


def test_option_b_plain_angle_default_bisector_and_equal_group_layout() -> None:
    """Default make_angle uses arcCount=0, places labels cleanly along the bisector, and supports equalGroup."""
    a_pt, b_pt, c_pt = solve_triangle_aas((70.0, 200.0), 0.0, 200.0, 54.0, 62.0)
    raw = build_diagram_spec(
        alt_text="Scalene triangle with default arcCount=0 plain angle labels.",
        points={
            "A": make_point(*a_pt, "A"),
            "B": make_point(*b_pt, "B"),
            "C": make_point(*c_pt, "C"),
        },
        segments=[
            make_segment("A", "B"),
            make_segment("B", "C"),
            make_segment("C", "A"),
        ],
        angles=[
            make_angle("A", "B", "C", label="54°", angle_id="ang_A"),
            make_angle("B", "A", "C", label="62°", angle_id="ang_B"),
            make_angle("C", "A", "B", label="k", highlight=True, angle_id="ang_C"),
        ],
    )
    assert all(ang["arcCount"] == 0 for ang in raw["angles"])
    transformed = transform_diagram_spec(raw, rotation_deg=25.0)
    assert validate_diagram_spec(transformed, strict_audit=True) == []
    assert validate_unequal_angle_markings(transformed) == []

    # Verify plain angle labels sit cleanly inside the vertex corner without colliding with vertices or rays
    pts = transformed["points"]
    for ang in transformed["angles"]:
        lx, ly = compute_angle_label_position(pts, ang)
        vx, vy = float(pts[ang["vertex"]]["x"]), float(pts[ang["vertex"]]["y"])
        assert vec_len(vec_sub((lx, ly), (vx, vy))) >= 16.0

    # Isosceles triangle with explicit equalGroup passes strict audit across rotations
    ia, ib, ic = solve_triangle_aas((70.0, 200.0), 0.0, 190.0, 65.0, 65.0)
    iso_raw = build_diagram_spec(
        alt_text="Isosceles triangle with equalGroup base arcs and plain apex label.",
        points={
            "P": make_point(*ia, "P"),
            "Q": make_point(*ib, "Q"),
            "R": make_point(*ic, "R"),
        },
        segments=[
            make_segment("P", "Q"),
            make_segment("Q", "R", tick_marks=1),
            make_segment("R", "P", tick_marks=1),
        ],
        angles=[
            make_angle("P", "Q", "R", arc_count=1, equal_group="base_pair", label="65°"),
            make_angle("Q", "P", "R", arc_count=1, equal_group="base_pair", label="x"),
            make_angle("R", "P", "Q", label="50°"),
        ],
    )
    iso_spec = transform_diagram_spec(iso_raw, rotation_deg=142.0)
    assert validate_diagram_spec(iso_spec, strict_audit=True) == []


def test_parallelogram_half_diagonal_labels_pass_60_seeds() -> None:
    """Parallelogram with labelled half-diagonals passes diagonal placement & distance guards across 60 seeds."""
    for seed in range(1, 61):
        def _candidate(s: int, attempt: int) -> dict[str, Any]:
            rng = random.Random(s * 313 + attempt * 53 + 7)
            base = rng.uniform(180.0, 225.0)
            slant = rng.uniform(120.0, 148.0)
            tilt_deg = rng.uniform(58.0, 78.0)
            rot_deg = (s * 31.0 + attempt * 29.0) % 360.0
            flip_x = bool((s + attempt) % 2 == 1)
            flip_y = bool(((s // 2) + attempt) % 2 == 1)

            a_pt = (80.0, 200.0)
            b_pt = (a_pt[0] + base, a_pt[1])
            d_pt = point_on_ray(a_pt, -tilt_deg, slant)
            c_pt = vec_add(b_pt, vec_sub(d_pt, a_pt))
            o_pt = ((a_pt[0] + c_pt[0]) / 2.0, (a_pt[1] + c_pt[1]) / 2.0)

            lbl_ao = f"{rng.randint(2, 4)}x - {rng.randint(1, 5)} cm" if s % 2 == 0 else "2x - 3"
            lbl_oc = f"{rng.randint(7, 15)} cm" if s % 2 == 0 else "11"

            raw = build_diagram_spec(
                alt_text="Parallelogram ABCD with labelled half-diagonals AO and OC.",
                points={
                    "A": make_point(*a_pt, "A"),
                    "B": make_point(*b_pt, "B"),
                    "C": make_point(*c_pt, "C"),
                    "D": make_point(*d_pt, "D"),
                    "O": make_point(*o_pt, "O"),
                },
                segments=[
                    make_segment("A", "B", parallel_marks=1),
                    make_segment("D", "C", parallel_marks=1),
                    make_segment("A", "D", parallel_marks=2),
                    make_segment("B", "C", parallel_marks=2),
                    make_segment("A", "O", style="internal", label=lbl_ao),
                    make_segment("O", "C", style="internal", label=lbl_oc),
                    make_segment("B", "O", style="internal"),
                    make_segment("O", "D", style="internal"),
                ],
                polygons=[make_polygon(["A", "B", "C", "D"])],
                width=440,
                height=280,
            )
            return transform_diagram_spec(raw, rotation_deg=rot_deg, flip_x=flip_x, flip_y=flip_y)

        # 1. Even on the raw first attempt (arbitrary rotation), the diagonal distance guard NEVER drifts closer to an outer edge.
        raw_spec = _candidate(seed, 0)
        assert validate_internal_diagonal_label_placement(raw_spec) == []

        # 2. Wrapped in build_validated_diagram(..., strict_audit=True), full validation + diagonal guard pass 60/60.
        spec = build_validated_diagram(seed, _candidate, strict_audit=True)
        assert validate_internal_diagonal_label_placement(spec) == []
        assert validate_diagram_spec(spec, strict_audit=True) == []

        # Explicitly verify distance(label, own diagonal) < distance(label, nearest outer edge)
        pts = spec["points"]
        outer_pairs = (("A", "B"), ("B", "C"), ("C", "D"), ("D", "A"))
        for seg in spec["segments"]:
            if seg.get("style") == "internal" and (seg.get("label") or "").strip():
                p1 = (float(pts[seg["from"]]["x"]), float(pts[seg["from"]]["y"]))
                p2 = (float(pts[seg["to"]]["x"]), float(pts[seg["to"]]["y"]))
                lpt = compute_segment_midpoint_label_position(pts, seg)
                d_own = point_to_segment_distance(lpt, p1, p2)
                d_outer = min(
                    point_to_segment_distance(
                        lpt,
                        (float(pts[u]["x"]), float(pts[u]["y"])),
                        (float(pts[v]["x"]), float(pts[v]["y"])),
                    )
                    for u, v in outer_pairs
                )
                assert d_own < d_outer, (
                    f"seed={seed} seg {seg['from']}-{seg['to']}: d_own={d_own:.1f} >= d_outer={d_outer:.1f}"
                )


def test_quadrilateral_family_tree_helper_passes_strict_validation() -> None:
    """build_quadrilateral_family_tree_spec produces a deterministic, strictly valid DiagramSpec v1.0."""
    tree = build_quadrilateral_family_tree_spec()
    assert validate_diagram_spec(tree, strict_audit=True) == []
    assert tree == build_quadrilateral_family_tree_spec()
