"""Unit and contract tests for visual pattern diagram builders and diagram_spec v1.0 extensions."""

from __future__ import annotations

import math

import pytest
from app.generators.base import GeneratedProblemBundle
from generators.grade9._geometry import build_diagram_spec, make_point, make_segment
from generators.grade9._geometry_layout import validate_diagram_spec
from generators.grade9._pattern_diagrams import (
    build_geometric_dots_spec,
    build_linear_dots_spec,
    build_matchstick_hexagons_spec,
    build_matchstick_houses_spec,
    build_matchstick_squares_spec,
    build_matchstick_triangles_spec,
    build_square_dots_spec,
    build_square_tile_grid_spec,
    build_triangular_dots_spec,
)

from verify_node import _collect_diagram_vertex_letters, check_geometry_contract_guard


def _count_segments_by_figure(spec: dict, num_figures: int) -> list[int]:
    counts: list[int] = []
    for fig_idx in range(1, num_figures + 1):
        prefix = f"f{fig_idx}_"
        counts.append(sum(1 for seg in spec["segments"] if str(seg.get("id", "")).startswith(prefix)))
    return counts


def _count_polygons_by_figure(spec: dict, num_figures: int) -> list[int]:
    counts: list[int] = []
    for fig_idx in range(1, num_figures + 1):
        prefix = f"f{fig_idx}_"
        counts.append(
            sum(
                1
                for poly in spec["polygons"]
                if poly["vertices"] and str(poly["vertices"][0]).startswith(prefix)
            )
        )
    return counts


def _count_dots_by_nearest_caption(spec: dict) -> list[int]:
    captions = spec["captions"]
    counts = [0 for _ in captions]
    for dot in spec["dots"]:
        dx_vals = [abs(float(dot["x"]) - float(cap["x"])) for cap in captions]
        nearest_idx = min(range(len(captions)), key=lambda i: dx_vals[i])
        counts[nearest_idx] += 1
    return counts


def _assert_figures_non_overlapping(spec: dict, num_figures: int) -> None:
    """Verify each figure's x-span is strictly separated from the next figure."""
    points = spec["points"]
    spans: list[tuple[float, float]] = []
    for fig_idx in range(1, num_figures + 1):
        prefix = f"f{fig_idx}_"
        xs = [float(pt["x"]) for pid, pt in points.items() if pid.startswith(prefix)]
        assert xs, f"Missing points for Figure {fig_idx}"
        spans.append((min(xs), max(xs)))
    for i in range(len(spans) - 1):
        assert spans[i][1] < spans[i + 1][0] - 10.0, (
            f"Figure {i + 1} ({spans[i]}) overlaps or crowds Figure {i + 2} ({spans[i + 1]})"
        )


def _assert_all_segments_min_length(spec: dict, min_len: float = 24.0) -> None:
    points = spec["points"]
    for seg in spec["segments"]:
        p1 = points[seg["from"]]
        p2 = points[seg["to"]]
        length = math.hypot(float(p2["x"]) - float(p1["x"]), float(p2["y"]) - float(p1["y"]))
        assert length >= min_len, f"Segment {seg.get('id')} length {length:.2f} < {min_len}"


# ---------------------------------------------------------------------------
# 1. Matchstick Chain Builders
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("builder", "formula"),
    [
        (build_matchstick_triangles_spec, lambda n: 2 * n + 1),
        (build_matchstick_squares_spec, lambda n: 3 * n + 1),
        (build_matchstick_houses_spec, lambda n: 4 * n + 1),
        (build_matchstick_hexagons_spec, lambda n: 5 * n + 1),
    ],
)
@pytest.mark.parametrize("num_figures", [3, 4])
def test_matchstick_builders_valid_and_exact_counts(builder, formula, num_figures: int) -> None:
    spec = builder(num_figures=num_figures)
    assert validate_diagram_spec(spec) == []
    expected = [formula(n) for n in range(1, num_figures + 1)]
    assert _count_segments_by_figure(spec, num_figures) == expected
    assert len(spec["segments"]) == sum(expected)
    assert [cap["text"] for cap in spec["captions"]] == [f"Fig. {n}" for n in range(1, num_figures + 1)]
    assert _collect_diagram_vertex_letters(spec) == set()
    _assert_figures_non_overlapping(spec, num_figures)
    _assert_all_segments_min_length(spec, min_len=24.0)
    for n, count in enumerate(expected, start=1):
        assert f"Figure {n} with {count} matchsticks" in spec["altText"]


# ---------------------------------------------------------------------------
# 2. Square Tile Grid Builder
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("extra_tiles", [0, 1, 2, 3])
@pytest.mark.parametrize("num_figures", [3, 4])
def test_square_tile_grid_builder_valid_and_exact_counts(extra_tiles: int, num_figures: int) -> None:
    spec = build_square_tile_grid_spec(extra_tiles=extra_tiles, num_figures=num_figures)
    assert validate_diagram_spec(spec) == []
    expected = [n * n + extra_tiles for n in range(1, num_figures + 1)]
    assert _count_polygons_by_figure(spec, num_figures) == expected
    assert len(spec["polygons"]) == sum(expected)
    assert [cap["text"] for cap in spec["captions"]] == [f"Fig. {n}" for n in range(1, num_figures + 1)]
    assert _collect_diagram_vertex_letters(spec) == set()
    _assert_figures_non_overlapping(spec, num_figures)
    _assert_all_segments_min_length(spec, min_len=24.0)
    for n, count in enumerate(expected, start=1):
        unit = "square tile" if count == 1 else "square tiles"
        assert f"Figure {n} with {count} {unit}" in spec["altText"]


# ---------------------------------------------------------------------------
# 3. Dot Pattern Builders
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("num_figures", [3, 4])
def test_triangular_dots_builder_valid_and_exact_counts(num_figures: int) -> None:
    spec = build_triangular_dots_spec(num_figures=num_figures)
    assert validate_diagram_spec(spec) == []
    assert spec["points"] == {}
    assert spec["segments"] == []
    expected = [n * (n + 1) // 2 for n in range(1, num_figures + 1)]
    assert _count_dots_by_nearest_caption(spec) == expected
    assert len(spec["dots"]) == sum(expected)
    assert [cap["text"] for cap in spec["captions"]] == [f"Fig. {n}" for n in range(1, num_figures + 1)]
    assert "Figure 1 with 1 dot" in spec["altText"]
    assert "Figure 3 with 6 dots" in spec["altText"]


@pytest.mark.parametrize("d", [2, 3, 4])
@pytest.mark.parametrize("c", [0, 1, 2, 3])
def test_linear_dots_builder_valid_and_exact_counts(d: int, c: int) -> None:
    spec = build_linear_dots_spec(d=d, c=c, num_figures=3)
    assert validate_diagram_spec(spec) == []
    assert spec["points"] == {}
    assert spec["segments"] == []
    expected = [d * n + c for n in range(1, 4)]
    assert _count_dots_by_nearest_caption(spec) == expected
    assert len(spec["dots"]) == sum(expected)
    assert [cap["text"] for cap in spec["captions"]] == ["Fig. 1", "Fig. 2", "Fig. 3"]
    for n, count in enumerate(expected, start=1):
        assert f"Figure {n} with {count} dots" in spec["altText"]


@pytest.mark.parametrize("extra_dots", [0, 1, 2, 3])
@pytest.mark.parametrize("num_figures", [3, 4])
def test_square_dots_builder_valid_and_exact_counts(extra_dots: int, num_figures: int) -> None:
    spec = build_square_dots_spec(extra_dots=extra_dots, num_figures=num_figures)
    assert validate_diagram_spec(spec) == []
    assert spec["points"] == {}
    assert spec["segments"] == []
    expected = [n * n + extra_dots for n in range(1, num_figures + 1)]
    assert _count_dots_by_nearest_caption(spec) == expected
    assert len(spec["dots"]) == sum(expected)
    assert [cap["text"] for cap in spec["captions"]] == [f"Fig. {n}" for n in range(1, num_figures + 1)]


@pytest.mark.parametrize(("a", "r"), [(1, 2), (2, 2), (3, 2), (1, 3)])
def test_geometric_dots_builder_valid_and_exact_counts(a: int, r: int) -> None:
    spec = build_geometric_dots_spec(a=a, r=r, num_figures=3)
    assert validate_diagram_spec(spec) == []
    assert spec["points"] == {}
    assert spec["segments"] == []
    expected = [a * (r**idx) for idx in range(3)]
    assert _count_dots_by_nearest_caption(spec) == expected
    assert len(spec["dots"]) == sum(expected)
    assert [cap["text"] for cap in spec["captions"]] == ["Fig. 1", "Fig. 2", "Fig. 3"]


# ---------------------------------------------------------------------------
# 4. Backwards Compatibility & Guard 8 Contract Checks
# ---------------------------------------------------------------------------


def test_validate_diagram_spec_preserves_geometry_empty_points_rejection() -> None:
    """Geometry specs without dots must still reject empty points dicts."""
    empty_geom = build_diagram_spec(
        alt_text="Invalid empty geometry spec.",
        points={},
        segments=[],
        angles=[],
    )
    errors = validate_diagram_spec(empty_geom)
    assert any("points must be a non-empty dict" in err for err in errors)


def test_validate_diagram_spec_rejects_bad_dots_and_captions() -> None:
    out_of_bounds_dot = build_diagram_spec(
        alt_text="Dot out of bounds.",
        points={},
        segments=[],
        angles=[],
        width=200,
        height=120,
    )
    out_of_bounds_dot["dots"] = [{"x": 8.0, "y": 60.0, "r": 5.5}]
    errors = validate_diagram_spec(out_of_bounds_dot)
    assert any("dot[0]" in err for err in errors)

    bad_radius = build_diagram_spec(
        alt_text="Dot with non-positive radius.",
        points={},
        segments=[],
        angles=[],
        width=200,
        height=120,
    )
    bad_radius["dots"] = [{"x": 100.0, "y": 60.0, "r": 0.0}]
    assert any("optional 'r'" in err for err in validate_diagram_spec(bad_radius))

    bad_caption = build_diagram_spec(
        alt_text="Caption out of bounds and empty text.",
        points={},
        segments=[],
        angles=[],
        width=200,
        height=120,
    )
    bad_caption["dots"] = [{"x": 100.0, "y": 50.0, "r": 5.0}]
    bad_caption["captions"] = [
        {"x": 100.0, "y": 118.0, "text": "Fig. 1"},
        {"x": 100.0, "y": 80.0, "text": "   "},
    ]
    cap_errors = validate_diagram_spec(bad_caption)
    assert any("caption[0]" in err for err in cap_errors)
    assert any("Caption[1] text must be a non-empty string" in err for err in cap_errors)


def test_hidden_vertex_labels_do_not_clash_with_variable_n_in_guard_8() -> None:
    """Patterns using variable n and matchstick/dot diagrams pass verify_node Guard 8 cleanly."""
    for diagram in (
        build_matchstick_squares_spec(num_figures=3),
        build_triangular_dots_spec(num_figures=3),
        build_square_tile_grid_spec(extra_tiles=1, num_figures=3),
    ):
        bundle = GeneratedProblemBundle(
            node_id="gr9_pat_003",
            cognitive_level=2,
            prompt_sa_latex="Determine the general term $T_n$ for the pattern shown.",
            diagram_spec=diagram,
            canonical_expr_strings=["3n + 1"],
        )
        assert check_geometry_contract_guard(bundle, node_id="gr9_pat_003", tier=2, seed=1) == []

    # Even if a point ID is single-letter 'N', hideLabel=True prevents any clash with variable n.
    hidden_n_spec = build_diagram_spec(
        alt_text="Single segment with hidden vertex labels.",
        points={
            "N": {**make_point(40.0, 60.0, "N", dx=0.0, dy=0.0), "hideLabel": True},
            "M": {**make_point(120.0, 60.0, "M", dx=0.0, dy=0.0), "hideLabel": True},
        },
        segments=[make_segment("N", "M", seg_id="seg_nm")],
        angles=[],
        width=200,
        height=120,
    )
    assert validate_diagram_spec(hidden_n_spec) == []
    assert _collect_diagram_vertex_letters(hidden_n_spec) == set()
