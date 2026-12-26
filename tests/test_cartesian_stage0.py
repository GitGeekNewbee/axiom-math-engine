"""Stage 0 deterministic test suite for the Grade 9 Linear Graphs Cartesian plane backend.

Covers:
1. Strict SA CAPS numeric, coordinate, and linear-equation formatting (Decimal + ROUND_HALF_UP).
2. 200-seed deterministic sweep across all 6 preview topology families with zero AABB collisions,
   zero out-of-bounds labels, zero Anglo decimal points, zero comma coordinates, and strict
   seed repeatability.
3. Negative validator tests confirming ``validate_cartesian_spec`` rejects overlaps, OOB labels,
   Anglo decimal points, comma-separated coordinates, unclipped lines, tick collisions without
   a halo, and invalid domains.
4. Pydantic ``CartesianDiagramSpec`` integration with ``GeneratedProblemBundle`` (preserving
   ``kind='euclidean'`` behaviour with zero regressions).
5. Read-only ``GET /v1/dev/cartesian-preview`` endpoint and fail-closed ``ENABLE_DEV_ROUTES=false``
   production gating.
"""

from __future__ import annotations

import copy
import json
import re
from decimal import Decimal

import pytest
from app.config import get_settings
from app.generators.base import GeneratedProblemBundle
from app.generators.cartesian_spec import (
    CartesianDiagramSpec,
    format_sa_coord,
    format_sa_number,
)
from app.main import app
from generators.grade9._cartesian import (
    build_cartesian_spec,
    format_sa_linear_equation,
    make_cartesian_line,
    make_cartesian_point,
    project_math_to_svg,
)
from generators.grade9._cartesian_layout import validate_cartesian_spec
from generators.grade9._cartesian_preview import (
    CARTESIAN_PREVIEW_FAMILIES,
    build_cartesian_preview_topologies,
    build_seeded_cartesian_topology,
)
from httpx import ASGITransport, AsyncClient
from pydantic import ValidationError

_ANGLO_DECIMAL_RE = re.compile(r"(?:\d\.\d|(?<![A-Za-z0-9])\.\d)")
_ANGLO_COMMA_COORD_RE = re.compile(r"\([^();]*,[^();]*\)")


def _extract_rendered_labels(spec: dict) -> list[str]:
    """Collect every learner-visible label string from a Cartesian spec."""
    labels: list[str] = []
    axes = spec.get("axes") or {}
    for key in ("xLabel", "yLabel", "originLabel"):
        val = axes.get(key)
        if isinstance(val, str) and val.strip():
            labels.append(val)
    for line in spec.get("lines", []):
        if isinstance(line.get("label"), str) and line["label"].strip():
            labels.append(line["label"])
    for pt in spec.get("points", []):
        if isinstance(pt.get("label"), str) and pt["label"].strip():
            labels.append(pt["label"])
    for ann in spec.get("annotations", []):
        for key in ("riseLabel", "runLabel", "text"):
            val = ann.get(key)
            if isinstance(val, str) and val.strip():
                labels.append(val)
    return labels


# ---------------------------------------------------------------------------
# 1. SA CAPS Numeric, Coordinate & Equation Formatting
# ---------------------------------------------------------------------------


def test_sa_number_and_coord_formatting_strict_caps() -> None:
    """format_sa_number and format_sa_coord enforce decimal comma, semicolon coords, and ROUND_HALF_UP."""
    assert format_sa_number(0) == "0"
    assert format_sa_number(-0.0) == "0"
    assert format_sa_number(2.0) == "2"
    assert format_sa_number(-4) == "-4"
    assert format_sa_number(Decimal("-1.5")) == "-1,5"
    assert format_sa_number(Decimal("1.50")) == "1,5"
    assert format_sa_number(Decimal("2.345"), max_decimals=2) == "2,35"  # ROUND_HALF_UP (not 2,34)
    assert format_sa_number(Decimal("2.5"), max_decimals=0) == "3"       # ROUND_HALF_UP (not banker's 2)
    assert format_sa_number(1000) == "1 000"
    assert format_sa_number(Decimal("-1250.5")) == "-1 250,5"

    assert format_sa_coord(-2, 3) == "(-2 ; 3)"
    assert format_sa_coord(Decimal("-1.5"), 0) == "(-1,5 ; 0)"
    assert format_sa_coord(2, Decimal("3.5"), prefix="P") == "P(2 ; 3,5)"

    assert format_sa_linear_equation(slope=2, y_intercept=-4) == "y = 2x - 4"
    assert format_sa_linear_equation(slope=-3, y_intercept=0) == "y = -3x"
    assert format_sa_linear_equation(slope=0, y_intercept=3) == "y = 3"
    assert format_sa_linear_equation(vertical_x=-2) == "x = -2"
    assert format_sa_linear_equation(slope=Decimal("1.5"), y_intercept=-3) == "y = 1,5x - 3"
    assert format_sa_linear_equation(slope=1, y_intercept=1) == "y = x + 1"
    assert format_sa_linear_equation(slope=-1, y_intercept=0) == "y = -x"


# ---------------------------------------------------------------------------
# 2. 200-Seed Deterministic Sweep Across All 6 Topology Families
# ---------------------------------------------------------------------------


def test_200_seed_deterministic_sweep_all_six_families() -> None:
    """200 seeded variations across all 6 families pass validate_cartesian_spec with zero errors."""
    seen_families: set[str] = set()

    for seed in range(1, 201):
        family = CARTESIAN_PREVIEW_FAMILIES[(seed - 1) % len(CARTESIAN_PREVIEW_FAMILIES)]
        seen_families.add(family)

        spec_a = build_seeded_cartesian_topology(family, seed)
        spec_b = build_seeded_cartesian_topology(family, seed)

        # Strict deterministic repeatability for identical seeds.
        assert spec_a == spec_b, f"Non-deterministic output for {family} seed={seed}"

        # Zero validation errors (zero AABB overlaps, zero OOB, zero unclipped endpoints).
        errors = validate_cartesian_spec(spec_a)
        assert errors == [], f"Validation failed for {family} seed={seed}: {errors}"

        # Strict schema identity and mobile-first 360 px viewport calibration.
        assert spec_a["kind"] == "cartesian"
        assert spec_a["version"] == "1.0"
        assert spec_a["viewBox"]["width"] == 360
        assert "not drawn to scale" not in (spec_a.get("caption") or "").lower()

        # Zero Anglo decimal points or comma-separated coordinates anywhere in rendered labels.
        for label in _extract_rendered_labels(spec_a):
            assert not _ANGLO_DECIMAL_RE.search(label), (
                f"Anglo decimal point in {family} seed={seed}: {label!r}"
            )
            assert not _ANGLO_COMMA_COORD_RE.search(label), (
                f"Comma-separated coordinate in {family} seed={seed}: {label!r}"
            )

        # Clean JSON round-trip and Pydantic validation.
        serialised = json.dumps(spec_a, ensure_ascii=False)
        reloaded = json.loads(serialised)
        assert CartesianDiagramSpec.model_validate(reloaded).to_spec_dict() == spec_a

    assert seen_families == set(CARTESIAN_PREVIEW_FAMILIES)


# ---------------------------------------------------------------------------
# 3. Negative Validator Tests (Injected Faults Must Be Caught)
# ---------------------------------------------------------------------------


def _base_valid_spec() -> dict:
    return build_seeded_cartesian_topology("positive_gradient_intercepts", seed=1)


def test_validator_rejects_injected_label_aabb_overlap() -> None:
    """validate_cartesian_spec catches overlapping point/line labels."""
    spec = copy.deepcopy(_base_valid_spec())
    # Force point 2 directly on top of point 1's label coordinates.
    spec["points"][1]["labelX"] = spec["points"][0]["labelX"]
    spec["points"][1]["labelY"] = spec["points"][0]["labelY"]
    errors = validate_cartesian_spec(spec)
    assert any("AABB label overlap" in e for e in errors), errors


def test_validator_rejects_out_of_bounds_label() -> None:
    """validate_cartesian_spec catches labels extending outside viewBox bounds."""
    spec = copy.deepcopy(_base_valid_spec())
    spec["points"][0]["labelX"] = 358.0
    spec["points"][0]["labelY"] = 4.0
    errors = validate_cartesian_spec(spec)
    assert any("out of viewBox bounds" in e for e in errors), errors


def test_validator_rejects_anglo_decimal_point_in_labels() -> None:
    """validate_cartesian_spec catches Anglo decimal points like '1.5' in point and line labels."""
    spec_pt = copy.deepcopy(_base_valid_spec())
    spec_pt["points"][0]["label"] = "(1.5 ; 0)"
    errors_pt = validate_cartesian_spec(spec_pt)
    assert any("Anglo decimal point" in e for e in errors_pt), errors_pt

    spec_line = copy.deepcopy(_base_valid_spec())
    spec_line["lines"][0]["label"] = "y = 1.5x - 3"
    errors_line = validate_cartesian_spec(spec_line)
    assert any("Anglo decimal point" in e for e in errors_line), errors_line


def test_validator_rejects_comma_separated_coordinates() -> None:
    """validate_cartesian_spec catches Anglo comma-separated coordinate pairs like '(2, 3)'."""
    spec = copy.deepcopy(_base_valid_spec())
    spec["points"][0]["label"] = "(2, 3)"
    errors = validate_cartesian_spec(spec)
    assert any("Comma-separated coordinate" in e for e in errors), errors


def test_validator_rejects_unclipped_line_endpoints() -> None:
    """validate_cartesian_spec catches line endpoints extending outside plotting domain."""
    spec = copy.deepcopy(_base_valid_spec())
    spec["lines"][0]["points"][1]["x"] = 99.0
    spec["lines"][0]["points"][1]["y"] = 194.0
    errors = validate_cartesian_spec(spec)
    assert any("Unclipped line endpoint" in e for e in errors), errors


def test_validator_rejects_invalid_domain_and_steps() -> None:
    """validate_cartesian_spec rejects inverted domain bounds and zero/negative grid steps."""
    spec_inverted = copy.deepcopy(_base_valid_spec())
    spec_inverted["domain"]["xMin"] = 6.0
    spec_inverted["domain"]["xMax"] = -6.0
    assert validate_cartesian_spec(spec_inverted)

    spec_zero_step = copy.deepcopy(_base_valid_spec())
    spec_zero_step["domain"]["yStep"] = 0.0
    assert validate_cartesian_spec(spec_zero_step)

    spec_neg_step = copy.deepcopy(_base_valid_spec())
    spec_neg_step["domain"]["xStep"] = -1.0
    assert validate_cartesian_spec(spec_neg_step)


def test_validator_rejects_tick_label_collision_without_halo() -> None:
    """When tickLabelHalo=False, a plotted line crossing a tick label must be rejected."""
    domain = {"xMin": -5, "xMax": 5, "yMin": -5, "yMax": 5, "xStep": 1, "yStep": 1}
    # Horizontal line at y = -0.5 passes straight across the x-axis tick labels sitting below y = 0.
    spec = build_cartesian_spec(
        domain=domain,
        axes={
            "xLabel": "x",
            "yLabel": "y",
            "originLabel": "0",
            "arrows": True,
            "showGrid": True,
            "showMinorGrid": False,
            "showTickLabels": True,
            "tickLabelHalo": False,
        },
        lines=[
            make_cartesian_line(
                "line_hits_ticks",
                domain=domain,
                slope=0,
                y_intercept=Decimal("-0.5"),
                label="y = -0,5",
            )
        ],
        points=[],
        alt_text="Horizontal line y = -0,5 crossing x-axis tick labels without a halo.",
    )
    errors = validate_cartesian_spec(spec)
    assert any("without tickLabelHalo" in e for e in errors), errors


def test_validator_rejects_non_halo_point_label_crossing_line() -> None:
    """When a point label disables labelHalo and sits across a plotted line, validator rejects it."""
    domain = {"xMin": -5, "xMax": 5, "yMin": -5, "yMax": 5, "xStep": 1, "yStep": 1}
    spec = build_cartesian_spec(
        domain=domain,
        lines=[
            make_cartesian_line("line_1", domain=domain, slope=1, y_intercept=0, label="y = x"),
        ],
        points=[
            make_cartesian_point("pt_1", 2, 2, show_coords=True, label_halo=False),
        ],
        alt_text="Line y = x with point (2 ; 2).",
    )
    # Manually drag the non-halo label onto the line segment at (3 ; 3) in SVG space.
    sx, sy = project_math_to_svg(3.0, 3.0, spec["domain"], spec["plotArea"])
    spec["points"][0]["labelX"] = sx
    spec["points"][0]["labelY"] = sy
    errors = validate_cartesian_spec(spec)
    assert any("without labelHalo intersects line" in e for e in errors), errors


# ---------------------------------------------------------------------------
# 4. Pydantic Integration on GeneratedProblemBundle (Zero Euclidean Regression)
# ---------------------------------------------------------------------------


def test_generated_problem_bundle_validates_cartesian_and_preserves_euclidean() -> None:
    """GeneratedProblemBundle enforces CartesianDiagramSpec while leaving Euclidean dicts untouched."""
    cart_spec = build_seeded_cartesian_topology("intersecting_linear_system", seed=1)
    bundle = GeneratedProblemBundle(
        node_id="gr9_pfa_018",
        cognitive_level=2,
        prompt_sa_latex="Find the point of intersection of the two lines.",
        diagram_spec=cart_spec,
    )
    assert bundle.diagram_spec is not None
    assert bundle.diagram_spec["kind"] == "cartesian"
    assert validate_cartesian_spec(bundle.diagram_spec) == []

    # Invalid Cartesian spec is rejected immediately by Pydantic.
    bad_cart = copy.deepcopy(cart_spec)
    bad_cart["points"][0]["label"] = "(2, 3)"
    with pytest.raises(ValidationError):
        GeneratedProblemBundle(
            node_id="gr9_pfa_018",
            cognitive_level=2,
            prompt_sa_latex="Invalid comma coordinate test.",
            diagram_spec=bad_cart,
        )

    # Existing Euclidean geometry dict passes through untouched.
    euclidean_stub = {"version": "1.0", "kind": "euclidean", "custom_legacy": True}
    eucl_bundle = GeneratedProblemBundle(
        node_id="gr9_ssg_001",
        cognitive_level=1,
        prompt_sa_latex="Find angle x.",
        diagram_spec=euclidean_stub,
    )
    assert eucl_bundle.diagram_spec == euclidean_stub


# ---------------------------------------------------------------------------
# 5. Six Preview Topologies Fixture & Dev Route Gating
# ---------------------------------------------------------------------------


def test_six_preview_topologies_valid_and_json_serialisable() -> None:
    """build_cartesian_preview_topologies returns 6 valid, JSON-serialisable specs."""
    items = build_cartesian_preview_topologies(seed=1)
    assert len(items) == 6
    ids = [item["id"] for item in items]
    assert tuple(ids) == CARTESIAN_PREVIEW_FAMILIES

    for item in items:
        assert item["validation_errors"] == [], f"{item['id']}: {item['validation_errors']}"
        spec = item["diagram_spec"]
        assert spec["kind"] == "cartesian"
        assert spec["version"] == "1.0"
        assert validate_cartesian_spec(spec) == []
        # Verify clean JSON serialisation.
        roundtrip = json.loads(json.dumps(spec, ensure_ascii=False))
        assert roundtrip == spec


@pytest.mark.asyncio
async def test_dev_cartesian_preview_endpoint_and_fail_closed_gating(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """GET /v1/dev/cartesian-preview returns 6 valid topologies when enabled and 404 when disabled."""
    transport = ASGITransport(app=app)

    # Fail-closed when ENABLE_DEV_ROUTES=false.
    monkeypatch.setenv("ENABLE_DEV_ROUTES", "false")
    get_settings.cache_clear()
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        disabled_resp = await client.get("/v1/dev/cartesian-preview", params={"seed": 1})
    assert disabled_resp.status_code == 404

    # Enabled when ENABLE_DEV_ROUTES=true.
    monkeypatch.setenv("ENABLE_DEV_ROUTES", "true")
    get_settings.cache_clear()
    try:
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            resp = await client.get("/v1/dev/cartesian-preview", params={"seed": 1})
        assert resp.status_code == 200
        payload = resp.json()
        assert payload["seed"] == 1
        assert len(payload["diagrams"]) == 6
        for diag in payload["diagrams"]:
            assert diag["validation_errors"] == []
            assert diag["diagram_spec"]["kind"] == "cartesian"
            assert validate_cartesian_spec(diag["diagram_spec"]) == []
    finally:
        monkeypatch.delenv("ENABLE_DEV_ROUTES", raising=False)
        get_settings.cache_clear()
