"""Wave 8 Phase 0 deterministic test suite: 3D Solids & 2D Nets renderer, dev preview, gates, and teacher master-self."""

from __future__ import annotations

import copy
import json
import re
import uuid
from collections.abc import Generator
from decimal import Decimal

import pytest
from app.config import get_settings
from app.core.auth import create_access_token
from app.db.models import FSRSReviewEvent, LearnerNodeState, NodeStatusEnum, Profile
from app.generators.base import (
    GeneratedProblemBundle,
    InteractiveWorkedExample,
    WorkedExampleStep,
)
from app.generators.solid_spec import SolidDiagramSpec
from generators.grade9._solids import (
    SOLID_PREVIEW_PRESETS,
    build_cube_net_diagram,
    build_cylinder_diagram,
    build_cylinder_net_diagram,
    build_rectangular_prism_diagram,
    build_rectangular_prism_net_diagram,
    build_scaling_comparison_diagram,
    build_sphere_diagram,
    build_square_pyramid_diagram,
    build_square_pyramid_net_diagram,
    build_triangular_prism_diagram,
    build_triangular_prism_net_diagram,
    build_triangular_pyramid_diagram,
    build_triangular_pyramid_net_diagram,
    format_sa_dim,
    get_solid_preview_bundle,
    validate_solid_diagram_spec,
)
from httpx import AsyncClient
from pydantic import ValidationError
from scripts.lint_blueprint import (
    check_geometry_lesson_diagrams,
    check_solid_lesson_diagrams,
)
from scripts.verify_node import (
    check_geometry_contract_guard,
    check_geometry_diagonal_label_placement,
    check_geometry_unequal_angle_arcs,
    check_raw_markdown_leak_guard,
)
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

_ANGLO_DECIMAL_RE = re.compile(r"(?:\d\.\d|(?<![A-Za-z0-9])\.\d)")


@pytest.fixture(autouse=True)
def _reset_settings_cache() -> Generator[None, None, None]:
    get_settings.cache_clear()
    yield
    get_settings.cache_clear()


def _make_token(user_id: uuid.UUID, role: str, name: str = "Educator") -> str:
    return create_access_token(
        user_id=user_id,
        email=f"{role}@harvestschools.org.za",
        role=role,
        display_name=name,
    )


def _all_phase0_builder_specs() -> list[tuple[str, dict]]:
    return [
        (
            "cylinder_closed_r",
            build_cylinder_diagram(
                f"r = {format_sa_dim(Decimal('4.5'), 'cm')}",
                f"h = {format_sa_dim(12, 'cm')}",
                variant="closed",
            ),
        ),
        (
            "cylinder_closed_d_axis",
            build_cylinder_diagram(
                f"d = {format_sa_dim(14, 'cm')}",
                f"h = {format_sa_dim(Decimal('10.5'), 'cm')}",
                variant="closed",
                use_diameter=True,
                show_axis=True,
            ),
        ),
        (
            "cylinder_open_top",
            build_cylinder_diagram(
                f"r = {format_sa_dim(5, 'cm')}",
                f"h = {format_sa_dim(15, 'cm')}",
                variant="open_top",
            ),
        ),
        (
            "cylinder_hollow_tube",
            build_cylinder_diagram(
                f"r = {format_sa_dim(3, 'm')}",
                f"h = {format_sa_dim(8, 'm')}",
                variant="hollow_tube",
            ),
        ),
        (
            "sphere_r",
            build_sphere_diagram(f"r = {format_sa_dim(Decimal('6.5'), 'cm')}"),
        ),
        (
            "sphere_d",
            build_sphere_diagram(f"d = {format_sa_dim(18, 'cm')}", use_diameter=True),
        ),
        (
            "cube",
            build_rectangular_prism_diagram(
                format_sa_dim(6, "cm"),
                format_sa_dim(6, "cm"),
                format_sa_dim(6, "cm"),
                is_cube=True,
            ),
        ),
        (
            "rectangular_prism",
            build_rectangular_prism_diagram(
                format_sa_dim(Decimal("12.5"), "cm"),
                format_sa_dim(5, "cm"),
                format_sa_dim(8, "cm"),
            ),
        ),
        (
            "triangular_prism_iso",
            build_triangular_prism_diagram(
                format_sa_dim(8, "cm"),
                format_sa_dim(6, "cm"),
                format_sa_dim(14, "cm"),
            ),
        ),
        (
            "triangular_prism_right",
            build_triangular_prism_diagram(
                format_sa_dim(6, "cm"),
                format_sa_dim(8, "cm"),
                format_sa_dim(12, "cm"),
                right_angled=True,
            ),
        ),
        (
            "square_pyramid_height_slant",
            build_square_pyramid_diagram(
                format_sa_dim(10, "cm"),
                height_label=f"h = {format_sa_dim(12, 'cm')}",
                slant_label=f"s = {format_sa_dim(13, 'cm')}",
            ),
        ),
        (
            "triangular_pyramid",
            build_triangular_pyramid_diagram(edge_label=format_sa_dim(9, "cm")),
        ),
        (
            "net_cylinder_canonical",
            build_cylinder_net_diagram(
                f"r = {format_sa_dim(7, 'cm')}",
                f"h = {format_sa_dim(10, 'cm')}",
                circumference_label="2πr",
                variant="canonical",
            ),
        ),
        (
            "net_cylinder_invalid",
            build_cylinder_net_diagram(
                f"r = {format_sa_dim(7, 'cm')}",
                f"h = {format_sa_dim(10, 'cm')}",
                variant="same_side_invalid",
            ),
        ),
        ("net_cube_cross", build_cube_net_diagram(variant="cross")),
        ("net_cube_t_shape", build_cube_net_diagram(variant="t_shape")),
        ("net_cube_stairs", build_cube_net_diagram(variant="stairs")),
        ("net_cube_invalid_2x3", build_cube_net_diagram(variant="invalid_2x3")),
        (
            "net_rectangular_prism",
            build_rectangular_prism_net_diagram(
                format_sa_dim(10, "cm"),
                format_sa_dim(4, "cm"),
                format_sa_dim(6, "cm"),
            ),
        ),
        (
            "net_triangular_prism",
            build_triangular_prism_net_diagram(
                base_label=format_sa_dim(6, "cm"),
                length_label=format_sa_dim(12, "cm"),
            ),
        ),
        (
            "net_square_pyramid",
            build_square_pyramid_net_diagram(
                base_label=format_sa_dim(8, "cm"),
                slant_label=f"s = {format_sa_dim(10, 'cm')}",
            ),
        ),
        ("net_triangular_pyramid", build_triangular_pyramid_net_diagram()),
        (
            "comparison_cylinder",
            build_scaling_comparison_diagram(
                "cylinder",
                {"r": f"r = {format_sa_dim(4, 'cm')}", "h": f"h = {format_sa_dim(10, 'cm')}"},
                {"r": f"r = {format_sa_dim(8, 'cm')}", "h": f"h = {format_sa_dim(10, 'cm')}"},
                orig_title="Original",
                scaled_title="Radius × 2",
            ),
        ),
        (
            "comparison_prism",
            build_scaling_comparison_diagram(
                "rectangular_prism",
                {"l": format_sa_dim(6, "cm"), "b": format_sa_dim(4, "cm"), "h": format_sa_dim(3, "cm")},
                {"l": format_sa_dim(12, "cm"), "b": format_sa_dim(8, "cm"), "h": format_sa_dim(6, "cm")},
                orig_title="Original",
                scaled_title="All Dimensions × 2",
            ),
        ),
    ]


# ---------------------------------------------------------------------------
# 1. SA CAPS Formatting & All Deterministic Builders
# ---------------------------------------------------------------------------


def test_format_sa_dim_caps_rounding_and_separators() -> None:
    assert format_sa_dim(Decimal("7.5"), "cm") == "7,5 cm"
    assert format_sa_dim(Decimal("2.345"), "m", decimals=2) == "2,35 m"  # ROUND_HALF_UP
    assert format_sa_dim(Decimal("2.5"), "cm", decimals=0) == "3 cm"  # ROUND_HALF_UP
    assert format_sa_dim(1250, "mm") == "1 250 mm"
    assert format_sa_dim(Decimal("4.00"), "cm") == "4 cm"
    assert format_sa_dim(0, "cm") == "0 cm"


def test_all_solid_builders_pass_schema_layout_and_zero_decimal_points() -> None:
    specs = _all_phase0_builder_specs()
    assert len(specs) >= 24

    for name, spec in specs:
        model = SolidDiagramSpec.model_validate(spec)
        assert model.kind == "solid", name
        assert model.version == "1.0", name
        errors = validate_solid_diagram_spec(spec)
        assert errors == [], f"{name} failed validation: {errors}"

        for lbl in spec.get("labels", []):
            assert not _ANGLO_DECIMAL_RE.search(lbl["text"]), f"{name}: decimal point in {lbl['text']!r}"
            if "subText" in lbl:
                assert not _ANGLO_DECIMAL_RE.search(lbl["subText"]), f"{name}: decimal point in subText"


def test_solid_spec_integrates_with_problem_bundle_and_rejects_bad_schema() -> None:
    spec = build_cylinder_diagram("r = 5 cm", "h = 12 cm")
    bundle = GeneratedProblemBundle(
        node_id="gr9_mea_006",
        cognitive_level=1,
        prompt_sa_latex="Calculate the surface area of the cylinder.",
        diagram_spec=spec,
        canonical_expr_strings=["534,07"],
    )
    assert isinstance(bundle.diagram_spec, dict)
    assert bundle.diagram_spec["kind"] == "solid"
    assert bundle.diagram_spec["solidType"] == "cylinder"

    bad = copy.deepcopy(spec)
    bad["unexpectedField"] = True
    with pytest.raises(ValidationError):
        GeneratedProblemBundle(
            node_id="gr9_mea_006",
            cognitive_level=1,
            prompt_sa_latex="Calculate the surface area.",
            diagram_spec=bad,
        )


def test_validate_solid_diagram_spec_rejects_oob_overlap_and_decimal_point() -> None:
    base = build_cylinder_diagram("r = 5 cm", "h = 12 cm")

    # 1. Out-of-bounds label
    oob = copy.deepcopy(base)
    oob["labels"][0]["x"] = 398.0
    oob_errs = validate_solid_diagram_spec(oob)
    assert any("viewBox margin" in e for e in oob_errs)

    # 2. Overlapping label AABBs
    overlap = copy.deepcopy(base)
    overlap["labels"][1]["x"] = overlap["labels"][0]["x"]
    overlap["labels"][1]["y"] = overlap["labels"][0]["y"]
    overlap_errs = validate_solid_diagram_spec(overlap)
    assert any("overlap" in e.lower() for e in overlap_errs)

    # 3. Anglo decimal point in numeric label
    anglo = copy.deepcopy(base)
    anglo["labels"][0]["text"] = "r = 4.5 cm"
    anglo_errs = validate_solid_diagram_spec(anglo)
    assert any("decimal point" in e.lower() for e in anglo_errs)


def test_phase0_polish_fixes_scaling_nets_and_pythagorean_pyramid_presets() -> None:
    # 1. Scaling comparison: radius_only shares height & places original height callout on LEFT
    cyl_rad = build_scaling_comparison_diagram(
        "cylinder",
        {"r": "r = 4 cm", "h": "h = 10 cm"},
        {"r": "r = 8 cm", "h": "h = 10 cm"},
        scale_mode="radius_only",
    )
    assert validate_solid_diagram_spec(cyl_rad) == []
    ell_by_id = {e["id"]: e for e in cyl_rad["ellipses"]}
    lbl_by_id = {lbl["id"]: lbl for lbl in cyl_rad["labels"]}
    edge_by_id = {e["id"]: e for e in cyl_rad["edges"]}
    assert ell_by_id["orig_top"]["cy"] == ell_by_id["scaled_top"]["cy"]
    assert ell_by_id["orig_bot"]["cy"] == ell_by_id["scaled_bot"]["cy"]
    assert ell_by_id["scaled_top"]["rx"] > ell_by_id["orig_top"]["rx"]
    # Original height callout is mirrored on the LEFT of the original cylinder
    assert lbl_by_id["lbl_orig_h"]["x"] < edge_by_id["orig_left"]["x1"]
    assert lbl_by_id["lbl_scaled_h"]["x"] > edge_by_id["scaled_right"]["x1"]
    # Generous whitespace around central arrow
    assert edge_by_id["arrow_scale"]["x1"] - edge_by_id["orig_right"]["x1"] >= 15.0
    assert edge_by_id["scaled_left"]["x1"] - edge_by_id["arrow_scale"]["x2"] >= 15.0

    # height_only shares visual width and only height increases
    cyl_h = build_scaling_comparison_diagram(
        "cylinder",
        {"r": "r = 4 cm", "h": "h = 8 cm"},
        {"r": "r = 4 cm", "h": "h = 16 cm"},
        scale_mode="height_only",
    )
    assert validate_solid_diagram_spec(cyl_h) == []
    h_ell = {e["id"]: e for e in cyl_h["ellipses"]}
    assert h_ell["orig_top"]["rx"] == h_ell["scaled_top"]["rx"]
    assert (h_ell["scaled_bot"]["cy"] - h_ell["scaled_top"]["cy"]) > (
        h_ell["orig_bot"]["cy"] - h_ell["orig_top"]["cy"]
    )

    # Auto-inference matches explicit radius_only when scale_mode is omitted
    cyl_inferred = build_scaling_comparison_diagram(
        "cylinder",
        {"r": "r = 4 cm", "h": "h = 10 cm"},
        {"r": "r = 8 cm", "h": "h = 10 cm"},
    )
    assert validate_solid_diagram_spec(cyl_inferred) == []
    inf_ell = {e["id"]: e for e in cyl_inferred["ellipses"]}
    assert inf_ell["orig_top"]["cy"] == inf_ell["scaled_top"]["cy"]
    assert inf_ell["scaled_top"]["rx"] > inf_ell["orig_top"]["rx"]

    # Prism comparison also places original height callout on LEFT and validates all modes
    for mode in ("all", "height_only", "one_dim"):
        prism_cmp = build_scaling_comparison_diagram(
            "rectangular_prism",
            {"l": "6 cm", "b": "4 cm", "h": "3 cm"},
            {"l": "12 cm", "b": "8 cm", "h": "6 cm"},
            scale_mode=mode,
        )
        assert validate_solid_diagram_spec(prism_cmp) == []
        p_lbl = {lbl["id"]: lbl for lbl in prism_cmp["labels"]}
        p_edge = {e["id"]: e for e in prism_cmp["edges"]}
        assert p_lbl["lbl_orig_h"]["x"] < p_edge["orig_fl"]["x1"]
        assert p_lbl["lbl_scaled_h"]["x"] > p_edge["scaled_bvr"]["x1"]

    # 2. Cylinder net displays length = 2πr with horizontal dimension arrow
    cyl_net = build_cylinder_net_diagram("r = 7 cm", "h = 10 cm", circumference_label="2πr")
    assert validate_solid_diagram_spec(cyl_net) == []
    net_lbls = {lbl["id"]: lbl for lbl in cyl_net["labels"]}
    net_edges = {e["id"]: e for e in cyl_net["edges"]}
    assert net_lbls["lbl_circumference"]["text"] == "length = 2πr"
    assert "dim_circumference" in net_edges
    assert net_edges["dim_circumference"]["arrows"] == "both"
    assert net_edges["dim_circumference"]["y1"] == net_edges["dim_circumference"]["y2"]

    # 3. Square pyramid net labels base clearly with a leader to the square edge
    pyr_net = build_square_pyramid_net_diagram(base_label="5 m", slant_label="s = 8 m")
    assert validate_solid_diagram_spec(pyr_net) == []
    pyr_lbls = {lbl["id"]: lbl for lbl in pyr_net["labels"]}
    assert pyr_lbls["lbl_base"]["text"] == "base = 5 m"
    assert "leaderTo" in pyr_lbls["lbl_base"]

    # 4. Square-based pyramid preview presets satisfy exact Pythagorean triples whenever h & s both appear
    def _parse_sa_num(label_text: str) -> Decimal:
        m = re.search(r"(\d+(?:,\d+)?)", label_text)
        assert m is not None, f"Could not parse number from {label_text!r}"
        return Decimal(m.group(1).replace(",", "."))

    checked_both = 0
    for seed in range(1, 25):
        bundle = get_solid_preview_bundle(seed=seed)
        for item in bundle:
            assert item["validation_errors"] == [], f"seed={seed} {item['id']}: {item['validation_errors']}"
            if item["id"] == "square_pyramid":
                spec_lbls = {lbl["id"]: lbl["text"] for lbl in item["diagram_spec"]["labels"]}
                if "lbl_height" in spec_lbls and "lbl_slant" in spec_lbls:
                    base_val = _parse_sa_num(spec_lbls["lbl_base"])
                    h_val = _parse_sa_num(spec_lbls["lbl_height"])
                    s_val = _parse_sa_num(spec_lbls["lbl_slant"])
                    half_b = base_val / Decimal("2")
                    assert half_b * half_b + h_val * h_val == s_val * s_val, (
                        f"seed={seed}: ({half_b})^2 + ({h_val})^2 != ({s_val})^2"
                    )
                    checked_both += 1
    assert checked_both >= 10


# ---------------------------------------------------------------------------
# 2. Dev Preview Endpoints (/v1/dev/solid-preview & /sheet)
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_dev_solid_preview_and_contact_sheet_endpoints(
    async_client: AsyncClient,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("ENABLE_DEV_ROUTES", "true")
    get_settings.cache_clear()

    resp = await async_client.get("/v1/dev/solid-preview", params={"seed": 7})
    assert resp.status_code == 200
    data = resp.json()
    assert data["seed"] == 7
    assert len(data["diagrams"]) >= 12
    assert len(data["diagrams"]) == len(SOLID_PREVIEW_PRESETS)
    for item in data["diagrams"]:
        assert item["validation_errors"] == [], f"{item['id']} errors: {item['validation_errors']}"
        assert item["diagram_spec"]["kind"] == "solid"
        assert item["alt_text"] == item["diagram_spec"]["altText"]

    sheet_resp = await async_client.get(
        "/v1/dev/solid-preview/sheet",
        params={"preset": "all", "start_seed": 1, "count": 12},
    )
    assert sheet_resp.status_code == 200
    sheet = sheet_resp.json()
    assert sheet["preset"] == "all"
    assert sheet["telemetry"]["total_count"] == 12
    assert sheet["telemetry"]["valid_count"] == 12
    assert sheet["telemetry"]["unique_fingerprints"] == 12

    single_preset_resp = await async_client.get(
        "/v1/dev/solid-preview/sheet",
        params={"preset": "cylinder_closed", "start_seed": 1, "count": 6},
    )
    assert single_preset_resp.status_code == 200
    assert single_preset_resp.json()["telemetry"]["valid_count"] == 6

    unknown_resp = await async_client.get(
        "/v1/dev/solid-preview/sheet",
        params={"preset": "nonexistent_solid"},
    )
    assert unknown_resp.status_code == 404

    # Fail closed when dev routes are disabled
    monkeypatch.setenv("ENABLE_DEV_ROUTES", "false")
    get_settings.cache_clear()
    disabled_resp = await async_client.get("/v1/dev/solid-preview")
    assert disabled_resp.status_code == 404


# ---------------------------------------------------------------------------
# 3. verify_node.py & lint_blueprint.py Solid Gates
# ---------------------------------------------------------------------------


def test_verify_node_and_lint_blueprint_solid_guards() -> None:
    valid_spec = build_cylinder_diagram("r = 4,5 cm", "h = 10 cm")
    we = InteractiveWorkedExample(
        rule_summary_sa_latex="Use $V = \\pi r^{2} h$ for the volume of a right cylinder.",
        example_prompt_sa_latex="Find the volume of a cylinder with $r = 4{,}5\\text{ cm}$ and $h = 10\\text{ cm}$.",
        modelled_steps=[
            WorkedExampleStep(
                step_latex="$V = \\pi (4{,}5)^{2}(10)$",
                explanation_short="Substitute radius and height.",
                active_highlight_ids=["lbl_radius", "lbl_height"],
            )
        ],
        faded_step_prompt_latex="$V = \\square\\text{ cm}^{3}$",
        faded_step_canonical_answer="636,17",
        diagram_spec=valid_spec,
    )
    bundle = GeneratedProblemBundle(
        node_id="gr9_mea_007",
        cognitive_level=1,
        prompt_sa_latex="Calculate the volume of the cylinder shown.",
        diagram_spec=valid_spec,
        worked_example=we,
        canonical_expr_strings=["636,17"],
    )

    assert check_geometry_contract_guard(bundle, node_id="gr9_mea_007", tier=1, seed=1) == []
    assert check_geometry_unequal_angle_arcs(bundle, node_id="gr9_mea_007", tier=1, seed=1) == []
    assert check_geometry_diagonal_label_placement(bundle, node_id="gr9_mea_007", tier=1, seed=1) == []
    assert check_raw_markdown_leak_guard(bundle, node_id="gr9_mea_007", tier=1, seed=1) == []

    # Invalid highlight ID rejected
    bad_hl_we = copy.deepcopy(we)
    bad_hl_we.modelled_steps[0].active_highlight_ids = ["does_not_exist"]
    bad_hl_bundle = bundle.model_copy(update={"worked_example": bad_hl_we})
    hl_findings = check_geometry_contract_guard(bad_hl_bundle, node_id="gr9_mea_007", tier=1, seed=1)
    assert any(f.guard == "geometry_highlight_id" for f in hl_findings)

    # Anglo decimal point in solid diagram label rejected by contract guard
    bad_dec_spec = copy.deepcopy(valid_spec)
    bad_dec_spec["labels"][0]["text"] = "r = 4.5 cm"
    bad_dec_bundle = bundle.model_copy(update={"diagram_spec": bad_dec_spec})
    dec_findings = check_geometry_contract_guard(bad_dec_bundle, node_id="gr9_mea_007", tier=1, seed=1)
    assert any(f.guard == "solid_diagram_spec" for f in dec_findings)

    # Markdown bold leak inside solid diagram label rejected
    bold_spec = copy.deepcopy(valid_spec)
    bold_spec["labels"][0]["text"] = "**r = 5 cm**"
    bold_bundle = bundle.model_copy(update={"diagram_spec": bold_spec})
    bold_findings = check_raw_markdown_leak_guard(bold_bundle, node_id="gr9_mea_007", tier=1, seed=1)
    assert any(f.guard == "raw_markdown_leak_guard" for f in bold_findings)

    # lint_blueprint.py: valid ```solid-diagram``` satisfies gr9_ssg_* Worked Example & Watch Out rules
    valid_md = (
        "## Worked Example 1\n\n"
        f"```solid-diagram\n{json.dumps(valid_spec)}\n```\n\n"
        "## Watch Out\n\n"
        "### Confusing Radius and Diameter\n\n"
        f"```solid-diagram\n{json.dumps(valid_spec)}\n```\n"
    )
    assert check_solid_lesson_diagrams(valid_md) == []
    assert check_geometry_lesson_diagrams(valid_md, node_id="gr9_ssg_006") == []

    # lint_blueprint.py rejects OOB or decimal-point ```solid-diagram``` block
    bad_oob_spec = copy.deepcopy(valid_spec)
    bad_oob_spec["labels"][0]["x"] = 399.0
    invalid_md = (
        "## Worked Example 1\n\n"
        f"```solid-diagram\n{json.dumps(bad_oob_spec)}\n```\n"
    )
    assert any("viewBox margin" in e for e in check_solid_lesson_diagrams(invalid_md))
    assert any("viewBox margin" in e for e in check_geometry_lesson_diagrams(invalid_md, node_id="gr9_ssg_006"))


# ---------------------------------------------------------------------------
# 4. Teacher God Mode Self-Master Endpoint (POST /v1/teacher/god-mode/master-self)
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_teacher_god_mode_master_self_auth_and_self_scoping(
    async_client: AsyncClient,
    db_session: AsyncSession,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """POST /v1/teacher/god-mode/master-self works in production-like mode and scopes strictly to self."""
    monkeypatch.setenv("ENABLE_INSPECTOR_ENDPOINTS", "false")
    monkeypatch.setenv("REQUIRE_AUTH", "true")
    get_settings.cache_clear()

    teacher_id = uuid.uuid4()
    student_id = uuid.uuid4()
    db_session.add_all(
        [
            Profile(
                id=teacher_id,
                display_name="Mr Dlamini",
                enrolled_grade=9,
                total_xp=50,
                role="teacher",
                email="mr.dlamini@harvestschools.org.za",
            ),
            Profile(
                id=student_id,
                display_name="Lerato Molefe",
                enrolled_grade=9,
                total_xp=100,
                role="student",
                email="lerato@harvestschools.org.za",
            ),
        ]
    )
    await db_session.commit()

    # 1. Unauthenticated request -> 401
    unauth_resp = await async_client.post(
        "/v1/teacher/god-mode/master-self",
        json={"node_id": "gr9_num_001"},
    )
    assert unauth_resp.status_code == 401

    # 2. Student role -> 403
    student_headers = {"Authorization": f"Bearer {_make_token(student_id, 'student', 'Lerato')}"}
    student_resp = await async_client.post(
        "/v1/teacher/god-mode/master-self",
        json={"node_id": "gr9_num_001"},
        headers=student_headers,
    )
    assert student_resp.status_code == 403

    # 3. Authenticated teacher masters own sandbox record (even with inspector disabled)
    teacher_headers = {"Authorization": f"Bearer {_make_token(teacher_id, 'teacher', 'Mr Dlamini')}"}
    master_resp = await async_client.post(
        "/v1/teacher/god-mode/master-self",
        json={"node_id": "gr9_num_001"},
        headers=teacher_headers,
    )
    assert master_resp.status_code == 200
    payload = master_resp.json()
    assert payload["node_id"] == "gr9_num_001"
    assert payload["status"] == NodeStatusEnum.MASTERED.value
    assert isinstance(payload["unlocked_nodes"], list)

    # Verify teacher node state is MASTERED + synthetic KP events written; student completely untouched
    db_session.expire_all()
    teacher_state = (
        await db_session.execute(
            select(LearnerNodeState).where(
                LearnerNodeState.learner_id == teacher_id,
                LearnerNodeState.node_id == "gr9_num_001",
            )
        )
    ).scalar_one_or_none()
    assert teacher_state is not None
    assert teacher_state.status == NodeStatusEnum.MASTERED.value

    teacher_events = (
        await db_session.execute(
            select(FSRSReviewEvent).where(
                FSRSReviewEvent.learner_id == teacher_id,
                FSRSReviewEvent.node_id == "gr9_num_001",
            )
        )
    ).scalars().all()
    assert len(teacher_events) >= 4

    student_states = (
        await db_session.execute(
            select(LearnerNodeState).where(LearnerNodeState.learner_id == student_id)
        )
    ).scalars().all()
    assert student_states == []

    # 4. Unknown node_id -> 404
    not_found_resp = await async_client.post(
        "/v1/teacher/god-mode/master-self",
        json={"node_id": "gr9_nonexistent_999"},
        headers=teacher_headers,
    )
    assert not_found_resp.status_code == 404
