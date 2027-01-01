"""Wave 9 Phase 0 unit tests: Cartesian transformation primitives, guards, and SA coordinate/rule grading."""

from __future__ import annotations

import json
from types import SimpleNamespace

import pytest
from app.generators.cartesian_spec import (
    CartesianDiagramSpec,
    CartesianPolygonSpec,
    CartesianVectorSpec,
)
from app.generators.grading import (
    grade_faded_step,
    grade_symbolic_exact,
    is_symbolic_coordinate_rule_target,
    is_transformation_mapping_rule_str,
    is_transformation_mapping_rule_target,
)
from generators.grade9._cartesian import (
    build_cartesian_spec,
    make_cartesian_line,
    make_cartesian_point,
    make_cartesian_polygon,
    make_cartesian_vector,
)
from generators.grade9._cartesian_layout import (
    solve_cartesian_layout,
    validate_cartesian_spec,
)
from pydantic import ValidationError
from scripts.lint_blueprint import check_geometry_lesson_diagrams

import verify_node

# ---------------------------------------------------------------------------
# 1. Cartesian Schema & Layout Extensions (Polygons, Vectors, Markers, Pinned Labels)
# ---------------------------------------------------------------------------


def test_cartesian_transformation_spec_polygons_vectors_markers_and_layout() -> None:
    """Polygons (pre-image + image), vectors (translation/enlargement rays), and new markers validate cleanly."""
    domain = {"xMin": -6, "xMax": 6, "yMin": -6, "yMax": 6, "xStep": 1, "yStep": 1}

    polygons = [
        make_cartesian_polygon(
            "poly_pre",
            [(1, 1), (3, 1), (2, 3)],
            style="solid",
            color_role="primary",
            fill_opacity=0.14,
            stroke_width=2.0,
            label="Object",
            highlight_id="hl_pre",
        ),
        make_cartesian_polygon(
            "poly_img",
            [(-4, -3), (-2, -3), (-3, -1)],
            style="dashed",
            color_role="secondary",
            fill_opacity=0.18,
            stroke_width=2.0,
            label="Image",
            highlight_id="hl_img",
        ),
    ]
    vectors = [
        make_cartesian_vector(
            "vec_shift_a",
            (1, 1),
            (-4, -3),
            style="dashed",
            color_role="accent",
            arrow_end=True,
            stroke_width=1.5,
            highlight_id="hl_vec_a",
        ),
        make_cartesian_vector(
            "ray_origin_b",
            (0, 0),
            (3, 1),
            style="dashed",
            color_role="muted",
            arrow_end=False,
        ),
    ]
    points = [
        make_cartesian_point(
            "centre_o",
            0,
            0,
            label="O",
            show_coords=False,
            marker="cross",
            color_role="accent",
        ),
        make_cartesian_point(
            "pt_a",
            1,
            1,
            label="A(1 ; 1)",
            show_coords=True,
            marker="filled",
            color_role="primary",
        ),
        make_cartesian_point(
            "pt_a_prime",
            -4,
            -3,
            label="A'(-4 ; -3)",
            show_coords=True,
            marker="ring",
            color_role="secondary",
        ),
    ]
    mirror = make_cartesian_line(
        "mirror_yx",
        domain=domain,
        slope=1,
        y_intercept=0,
        style="dashed",
        color_role="muted",
        auto_label=True,
    )

    spec = build_cartesian_spec(
        domain=domain,
        axes={"xTickStep": 2, "yTickStep": 2},
        lines=[mirror],
        points=points,
        polygons=polygons,
        vectors=vectors,
        alt_text="Triangle ABC and its transformed image A'B'C' on the Cartesian plane.",
    )
    assert validate_cartesian_spec(spec) == []
    assert len(spec["polygons"]) == 2
    assert len(spec["vectors"]) == 2
    assert spec["points"][0]["marker"] == "cross"
    assert spec["points"][2]["marker"] == "ring"


def test_pin_label_preserved_by_layout_solver() -> None:
    """solve_cartesian_layout() must not overwrite pinned labelX/labelY or labelOffset when pinLabel=True."""
    domain = {"xMin": -5, "xMax": 5, "yMin": -5, "yMax": 5, "xStep": 1, "yStep": 1}

    pinned_offset_pt = make_cartesian_point(
        "pt_a_prime",
        2,
        3,
        label="A'",
        show_coords=False,
        label_offset=(14.0, -12.0),
        text_anchor="start",
        pin_label=True,
    )
    pinned_xy_pt = make_cartesian_point(
        "pt_b_prime",
        -3,
        2,
        label="B''",
        show_coords=False,
        text_anchor="end",
        pin_label=True,
    )
    pinned_xy_pt["labelX"] = 85.0
    pinned_xy_pt["labelY"] = 90.0

    unpinned_pt = make_cartesian_point(
        "pt_c",
        2,
        -2,
        label="C(2 ; -2)",
        show_coords=True,
    )

    raw_spec = build_cartesian_spec(
        domain=domain,
        points=[pinned_offset_pt, pinned_xy_pt, unpinned_pt],
        alt_text="Pinned vertex labels on a Cartesian grid.",
        auto_layout=False,
    )
    solved = solve_cartesian_layout(raw_spec)
    assert validate_cartesian_spec(solved) == []

    by_id = {pt["id"]: pt for pt in solved["points"]}
    assert by_id["pt_a_prime"]["pinLabel"] is True
    assert by_id["pt_a_prime"]["textAnchor"] == "start"
    assert by_id["pt_a_prime"]["labelOffset"] == {"dx": 14.0, "dy": -12.0}
    assert "labelX" not in by_id["pt_a_prime"]

    assert by_id["pt_b_prime"]["pinLabel"] is True
    assert by_id["pt_b_prime"]["textAnchor"] == "end"
    assert by_id["pt_b_prime"]["labelX"] == 85.0
    assert by_id["pt_b_prime"]["labelY"] == 90.0

    assert "labelX" in by_id["pt_c"] and "labelY" in by_id["pt_c"]


def test_wave6_backwards_compatibility_without_polygons_or_vectors() -> None:
    """Legacy Wave 6 specs omitting polygons, vectors, textAnchor, and pinLabel still validate cleanly."""
    legacy_wave6_dict = {
        "version": "1.0",
        "kind": "cartesian",
        "viewBox": {"width": 360, "height": 320},
        "plotArea": {"x": 40.0, "y": 30.0, "width": 282.0, "height": 254.0},
        "domain": {"xMin": -5, "xMax": 5, "yMin": -5, "yMax": 5, "xStep": 1, "yStep": 1},
        "axes": {"xLabel": "x", "yLabel": "y", "originLabel": "0"},
        "lines": [
            {
                "id": "l1",
                "slope": 2.0,
                "yIntercept": -1.0,
                "points": [{"x": -2.0, "y": -5.0}, {"x": 3.0, "y": 5.0}],
                "label": "y = 2x - 1",
                "labelPosition": {"x": 270.0, "y": 65.0},
                "style": "solid",
                "colorRole": "primary",
                "arrows": True,
                "labelHalo": True,
            }
        ],
        "points": [
            {
                "id": "p1",
                "x": 0.0,
                "y": -1.0,
                "label": "(0 ; -1)",
                "showCoords": True,
                "marker": "filled",
                "colorRole": "primary",
                "labelX": 220.0,
                "labelY": 195.0,
                "labelHalo": True,
            }
        ],
        "annotations": [],
        "altText": "Straight line y = 2x - 1 with y-intercept (0 ; -1).",
    }

    parsed = CartesianDiagramSpec.model_validate(legacy_wave6_dict)
    assert parsed.polygons == []
    assert parsed.vectors == []
    assert parsed.points[0].pin_label is False
    assert parsed.points[0].text_anchor is None
    assert validate_cartesian_spec(legacy_wave6_dict) == []


def test_polygon_and_vector_negative_validation() -> None:
    """Reject < 3 vertices, degenerate vectors, out-of-domain geometry, and Anglo decimal notation."""
    with pytest.raises(ValidationError):
        CartesianPolygonSpec.model_validate(
            {"id": "bad_poly", "vertices": [{"x": 0, "y": 0}, {"x": 1, "y": 1}]}
        )

    with pytest.raises(ValidationError):
        CartesianPolygonSpec.model_validate(
            {
                "id": "bad_opacity",
                "vertices": [{"x": 0, "y": 0}, {"x": 1, "y": 0}, {"x": 0, "y": 1}],
                "fillOpacity": 0.8,
            }
        )

    with pytest.raises(ValidationError):
        CartesianVectorSpec.model_validate(
            {"id": "zero_vec", "fromPoint": {"x": 2, "y": 2}, "toPoint": {"x": 2, "y": 2}}
        )

    with pytest.raises(ValidationError):
        CartesianVectorSpec.model_validate(
            {
                "id": "anglo_vec",
                "fromPoint": {"x": 0, "y": 0},
                "toPoint": {"x": 2, "y": 2},
                "label": "k = 1.5",
            }
        )

    domain = {"xMin": -4, "xMax": 4, "yMin": -4, "yMax": 4, "xStep": 1, "yStep": 1}
    oob_spec = build_cartesian_spec(
        domain=domain,
        polygons=[make_cartesian_polygon("p_oob", [(0, 0), (2, 0), (5, 2)])],
        vectors=[make_cartesian_vector("v_oob", (0, 0), (0, 6))],
        alt_text="Out-of-bounds test.",
    )
    errs = validate_cartesian_spec(oob_spec)
    assert any("Polygon 'p_oob' vertex[2]" in e for e in errs)
    assert any("Vector 'v_oob' toPoint" in e for e in errs)


# ---------------------------------------------------------------------------
# 2. Linter & Verifier Guards for Wave 9 gr9_ssg_* Cartesian Diagrams
# ---------------------------------------------------------------------------


def test_lint_and_verify_guards_support_gr9_ssg_cartesian_diagrams() -> None:
    """gr9_ssg_* lessons accept cartesian-diagram blocks and verify_node tracks polygons/vectors IDs."""
    domain = {"xMin": -5, "xMax": 5, "yMin": -5, "yMax": 5, "xStep": 1, "yStep": 1}
    spec = build_cartesian_spec(
        domain=domain,
        polygons=[
            make_cartesian_polygon(
                "poly_obj", [(1, 1), (3, 1), (1, 3)], highlight_id="hl_obj"
            )
        ],
        vectors=[
            make_cartesian_vector(
                "vec_enlarge", (0, 0), (3, 1), highlight_id="hl_ray"
            )
        ],
        alt_text="Enlargement diagram.",
    )
    lesson_md = (
        "## Worked Example 1\n\n"
        "```cartesian-diagram\n"
        f"{json.dumps(spec)}\n"
        "```\n\n"
        "## Watch Out\n\n"
        "```cartesian-diagram\n"
        f"{json.dumps(spec)}\n"
        "```\n"
    )
    assert check_geometry_lesson_diagrams(lesson_md, node_id="gr9_ssg_011") == []

    valid_ids = verify_node._collect_diagram_valid_ids(spec)
    assert {"poly_obj", "hl_obj", "vec_enlarge", "hl_ray"}.issubset(valid_ids)

    dummy_bundle = SimpleNamespace(
        node_id="gr9_ssg_011",
        diagram_spec=spec,
        statement_reason_spec=None,
        grading_mode="symbolic_exact",
    )
    assert verify_node._is_euclidean_geometry_reason_bundle(dummy_bundle) is False


# ---------------------------------------------------------------------------
# 3. Hardened SA Coordinate Pair Parsing
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("raw_input", "target"),
    [
        ("A'(3 ; -2)", ["3", "-2"]),
        ("B''(-1 ; 4)", ["-1", "4"]),
        ("P(0 ; 5)", ["0", "5"]),
        (r"\left(3 ; -2\right)", ["3", "-2"]),
        (r"A'\left(3\ ;\ -2\right)", ["3", "-2"]),
        ("$(3 ; -2)$", ["3", "-2"]),
        ("(-1,5 ; 2,5)", ["-1,5", "2,5"]),
        ("A'(-1,5 ; 2,5)", ["-1,5", "2,5"]),
    ],
)
def test_coordinate_pair_hardened_acceptance(raw_input: str, target: list[str]) -> None:
    """Optional point prefixes, LaTeX \\left/\\right, and SA decimal commas grade as MATCH."""
    out = grade_symbolic_exact(raw_input, target)
    assert out.is_correct is True, f"Expected MATCH for {raw_input!r}, got {out}"
    assert out.reason == "MATCH"

    canon_pair = f"({target[0]} ; {target[1]})"
    faded_out = grade_faded_step(raw_input, canon_pair)
    assert faded_out.is_correct is True, f"Expected faded MATCH for {raw_input!r}, got {faded_out}"


@pytest.mark.parametrize(
    ("raw_input", "target"),
    [
        ("(3, -2)", ["3", "-2"]),
        ("A'(3, -2)", ["3", "-2"]),
        ("(3.5 ; -2)", ["3,5", "-2"]),
        ("A'(3.5 ; -2)", ["3,5", "-2"]),
        (r"\left(3.5 ; -2\right)", ["3,5", "-2"]),
    ],
)
def test_coordinate_pair_rejects_anglo_decimal_and_comma_separator(
    raw_input: str, target: list[str]
) -> None:
    """Anglo decimal points and comma coordinate separators still trigger FORMAT_INTERCEPT."""
    out = grade_symbolic_exact(raw_input, target)
    assert out.is_correct is False
    assert out.reason == "FORMAT_INTERCEPT"

    canon_pair = f"({target[0]} ; {target[1]})"
    faded_out = grade_faded_step(raw_input, canon_pair)
    assert faded_out.is_correct is False
    assert faded_out.reason == "FORMAT_INTERCEPT"


# ---------------------------------------------------------------------------
# 4. Symbolic Transformation Mapping Rule Grading
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("student_input", "target_rule"),
    [
        ("(x ; y) -> (x + 2 ; y - 3)", "(x ; y) -> (x + 2 ; y - 3)"),
        (r"(x ; y) \to (2 + x ; -3 + y)", "(x ; y) -> (x + 2 ; y - 3)"),
        ("(x ; y) → (x + 2 ; y - 3)", "(x ; y) -> (x + 2 ; y - 3)"),
        (r"(x ; y) \mapsto (2 + x ; y - 3)", "(x ; y) -> (x + 2 ; y - 3)"),
        ("(2 + x ; -3 + y)", "(x ; y) -> (x + 2 ; y - 3)"),
        ("(x ; y) -> (y ; -x)", "(x ; y) -> (y ; -x)"),
        (r"(x ; y) \to (y ; -x)", "(x ; y) -> (y ; -x)"),
        ("(y ; -x)", "(x ; y) -> (y ; -x)"),
        (r"(\frac{1}{3}x ; \frac{1}{3}y)", "(x ; y) -> (x/3 ; y/3)"),
        (r"(x ; y) \to (\frac{1}{3}x ; \frac{1}{3}y)", "(x ; y) -> (x/3 ; y/3)"),
        (r"(x ; y) -> (\dfrac{1}{3}x ; \dfrac{1}{3}y)", "(x ; y) -> (x/3 ; y/3)"),
        ("(1/3x ; 1/3y)", "(x ; y) -> (x/3 ; y/3)"),
        ("(x ; y) -> (1,5x ; 1,5y)", "(x ; y) -> (3x/2 ; 3y/2)"),
    ],
)
def test_transformation_mapping_rules_symbolic_equivalence(
    student_input: str, target_rule: str
) -> None:
    """Symbolic mapping-rule grading matches arrow variants, algebraic rearrangements, and RHS-only inputs."""
    assert is_transformation_mapping_rule_str(target_rule) is True
    out = grade_symbolic_exact(student_input, [target_rule])
    assert out.is_correct is True, f"Expected MATCH for {student_input!r} vs {target_rule!r}, got {out}"
    assert out.reason == "MATCH"


def test_transformation_mapping_rule_with_two_arity_target_and_faded_step() -> None:
    """Full arrow inputs also match 2-arity RHS targets and faded worked-example steps."""
    out = grade_symbolic_exact(r"(x ; y) \to (2 + x ; -3 + y)", ["x + 2", "y - 3"])
    assert out.is_correct is True
    assert out.reason == "MATCH"

    faded = grade_faded_step(r"(x ; y) \mapsto (y ; -x)", "(x ; y) -> (y ; -x)")
    assert faded.is_correct is True
    assert faded.reason == "MATCH"


@pytest.mark.parametrize(
    ("bad_input", "target_rule", "expected_reason"),
    [
        ("(x ; y) -> (x + 1.5 ; y - 3)", "(x ; y) -> (x + 1,5 ; y - 3)", "FORMAT_INTERCEPT"),
        ("(x, y) -> (x + 2 ; y - 3)", "(x ; y) -> (x + 2 ; y - 3)", "FORMAT_INTERCEPT"),
        ("(x ; y) -> (x + 2, y - 3)", "(x ; y) -> (x + 2 ; y - 3)", "FORMAT_INTERCEPT"),
        ("(x ; y) -> (-x ; y)", "(x ; y) -> (y ; -x)", "VALUE_MISMATCH"),
        ("(x ; y) -> (x - 2 ; y - 3)", "(x ; y) -> (x + 2 ; y - 3)", "VALUE_MISMATCH"),
    ],
)
def test_transformation_mapping_rule_rejections(
    bad_input: str, target_rule: str, expected_reason: str
) -> None:
    """Decimal points and comma separators return FORMAT_INTERCEPT; wrong/swapped rules fail cleanly."""
    out = grade_symbolic_exact(bad_input, [target_rule])
    assert out.is_correct is False
    assert out.reason == expected_reason


@pytest.mark.parametrize(
    ("student_input", "target_pair"),
    [
        ("(x ; y) -> (8x ; 8y)", ["8x", "8y"]),
        (r"(x ; y) \to (8x ; 8y)", ["8x", "8y"]),
        ("(8x ; 8y)", ["8x", "8y"]),
        (r"(x ; y) \to (\frac{5}{2}x ; \frac{5}{2}y)", ["5x/2", "5y/2"]),
        ("(2,5x ; 2,5y)", ["5x/2", "5y/2"]),
    ],
)
def test_two_element_symbolic_coordinate_rule_acceptance(
    student_input: str, target_pair: list[str]
) -> None:
    """2-element symbolic coordinate-rule targets accept full arrow and RHS-only SA forms."""
    assert is_symbolic_coordinate_rule_target(target_pair) is True
    assert is_transformation_mapping_rule_target(target_pair) is True

    out = grade_symbolic_exact(student_input, target_pair)
    assert out.is_correct is True, f"Expected MATCH for {student_input!r} vs {target_pair!r}, got {out}"
    assert out.reason == "MATCH"

    faded = grade_faded_step(
        student_input,
        f"({target_pair[0]} ; {target_pair[1]})",
        faded_step_input_type="coordinate",
    )
    assert faded.is_correct is True, f"Expected faded MATCH for {student_input!r}, got {faded}"
    assert faded.reason == "MATCH"


@pytest.mark.parametrize(
    ("bad_input", "target_pair", "expected_reason"),
    [
        ("(x ; y) -> (2.5x ; 2.5y)", ["5x/2", "5y/2"], "FORMAT_INTERCEPT"),
        ("(x ; y) -> (8x, 8y)", ["8x", "8y"], "FORMAT_INTERCEPT"),
        ("8x ; 8y ; 8z", ["8x", "8y"], "FORMAT_INTERCEPT"),
        ("(x ; y) -> (4x ; 4y)", ["8x", "8y"], "VALUE_MISMATCH"),
    ],
)
def test_two_element_symbolic_coordinate_rule_rejections(
    bad_input: str, target_pair: list[str], expected_reason: str
) -> None:
    """2-element symbolic rule targets reject Anglo decimals, comma separators, 3-part inputs, and wrong rules."""
    out = grade_symbolic_exact(bad_input, target_pair)
    assert out.is_correct is False
    assert out.reason == expected_reason

    faded = grade_faded_step(
        bad_input,
        f"({target_pair[0]} ; {target_pair[1]})",
        faded_step_input_type="coordinate",
    )
    assert faded.is_correct is False
    assert faded.reason == expected_reason


def test_numeric_coordinate_point_target_rejects_arrow_mapping_rule() -> None:
    """Numeric 2-element coordinate point targets like ['3', '-2'] stay strictly point-only."""
    assert is_symbolic_coordinate_rule_target(["3", "-2"]) is False
    assert is_transformation_mapping_rule_target(["3", "-2"]) is False

    out = grade_symbolic_exact("(x ; y) -> (3 ; -2)", ["3", "-2"])
    assert out.is_correct is False
    assert out.reason == "FORMAT_INTERCEPT"

    faded = grade_faded_step(
        "(x ; y) -> (3 ; -2)",
        "(3 ; -2)",
        faded_step_input_type="coordinate",
    )
    assert faded.is_correct is False
