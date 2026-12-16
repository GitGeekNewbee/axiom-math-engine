"""Phase 1 tests: 605-node CAPS DAG validation, set-union bridge merging, and strand mapping."""

from collections import Counter
from pathlib import Path

import pytest
from app.curriculum.graph import ImmutableCAPSGraph
from app.curriculum.loader import load_and_validate_seed_files
from app.db.models import AssessmentModalityEnum, MacroStrandEnum, PhaseEnum
from app.generators.registry import generate_problem_for_node
from app.main import create_app
from httpx import ASGITransport, AsyncClient

_ROOT_DIR = Path(__file__).resolve().parent.parent


def test_caps_605_node_topology(caps_graph: ImmutableCAPSGraph) -> None:
    """Verify exact 605-node count (259 Intermediate + 194 Senior + 152 FET)."""
    assert caps_graph.node_count == 605
    phase_counts = Counter(n.phase for n in caps_graph.all_nodes)
    assert phase_counts[PhaseEnum.INTERMEDIATE] == 259
    assert phase_counts[PhaseEnum.SENIOR] == 194
    assert phase_counts[PhaseEnum.FET] == 152


def test_gr11_fin_005_and_grade12_functions_taxonomy(caps_graph: ImmutableCAPSGraph) -> None:
    """Verify gr11_fin_005 is present and Grade 12 logarithms/cubics map under FUNCTIONS_PATTERNS_CALCULUS."""
    assert caps_graph.has_node("gr11_fin_005")
    fin_node = caps_graph.get_node("gr11_fin_005")
    assert fin_node.macro_strand == MacroStrandEnum.FINANCE
    assert "gr11_fin_003" in caps_graph.get_prerequisites("gr11_fin_005")

    # Grade 12 has no standalone alg prefix; functions and calculus belong to FUNCTIONS_PATTERNS_CALCULUS
    gr12_nodes = [n for n in caps_graph.all_nodes if n.grade == 12]
    assert len(gr12_nodes) > 0
    assert not any(n.id.startswith("gr12_alg_") for n in gr12_nodes)
    gr12_fnc = [n for n in gr12_nodes if n.id.startswith("gr12_fnc_")]
    assert len(gr12_fnc) > 0
    assert all(
        n.macro_strand == MacroStrandEnum.FUNCTIONS_PATTERNS_CALCULUS for n in gr12_fnc
    )


def test_set_union_bridge_edges_and_connected_progression(
    caps_graph: ImmutableCAPSGraph,
) -> None:
    """Verify Grade 5-12 nodes all have in_degree >= 1 and bridge edges are merged without loss."""
    for node in caps_graph.all_nodes:
        if node.grade >= 5:
            prereqs = caps_graph.get_prerequisites(node.id)
            assert len(prereqs) >= 1, f"Node {node.id} (grade {node.grade}) has 0 prerequisites"

    # Check Grade 9 -> Grade 10 bridge edge from CUJ 6 (gr9_pfa_018 -> gr10_fnc_002)
    assert "gr9_pfa_018" in caps_graph.get_prerequisites("gr10_fnc_002")
    ancestors = caps_graph.get_ancestors_within_hops("gr10_fnc_002", max_hops=3)
    assert ancestors.get("gr9_pfa_018") == 1


def test_circle_geometry_grade11_and_senior_phase_2d_straight_line_separation(
    caps_graph: ImmutableCAPSGraph,
) -> None:
    """Verify circle theorems map to Grade 11 while Grades 7-9 keep basic 2D/straight-line geometry."""
    circle_theorem_ids = [f"gr11_geo_00{i}" for i in range(1, 10)]
    for cid in circle_theorem_ids:
        node = caps_graph.get_node(cid)
        assert node.grade == 11
        assert node.phase == PhaseEnum.FET

    for node in caps_graph.all_nodes:
        if 7 <= node.grade <= 9 and node.id.startswith(f"gr{node.grade}_ssg_"):
            assert node.phase == PhaseEnum.SENIOR
            if node.grade <= 8:
                assert node.assessment_modality != AssessmentModalityEnum.EUCLIDEAN_INLINE_PROOF
            bundle = generate_problem_for_node(node, cognitive_level=2, seed=1, is_placement_mc=True)
            assert "ANGLE_AT_CENTRE" not in (bundle.expected_reason_code or "")
            assert "subtends" not in bundle.prompt_sa_latex
            assert "+" not in bundle.prompt_sa_latex


def test_gr7_ssg_008_generates_straight_line_geometry_not_arithmetic(
    caps_graph: ImmutableCAPSGraph,
) -> None:
    """Verify gr7_ssg_008 generates straight-line/ray geometry content and never arithmetic addition."""
    node = caps_graph.get_node("gr7_ssg_008")
    assert node.grade == 7
    assert node.macro_strand == MacroStrandEnum.EUCLIDEAN_GEOMETRY_MEASUREMENT

    bundle = generate_problem_for_node(
        node,
        cognitive_level=2,
        seed=1,
        is_placement_mc=True,
    )
    prompt_lower = bundle.prompt_sa_latex.lower()

    assert "+" not in bundle.prompt_sa_latex
    assert "calculate:" not in prompt_lower
    assert any(
        term in prompt_lower
        for term in ("straight line", "ray", "line segment", "parallel", "perpendicular")
    )
    assert bundle.visual_payload is not None
    assert bundle.visual_payload.visual_type == "EUCLIDEAN_SVG"
    assert bundle.mc_options is not None and len(bundle.mc_options) == 4
    assert all("+" not in opt.label_sa_latex for opt in bundle.mc_options)
    assert r"\parallel" not in bundle.prompt_sa_latex
    assert r"\perp" not in bundle.prompt_sa_latex
    for opt in bundle.mc_options:
        assert r"\parallel" not in opt.label_sa_latex
        assert r"\perp" not in opt.label_sa_latex
        assert "$AB$" in opt.label_sa_latex

    # Verify arithmetic multiple-choice options globally wrap expressions in $
    arith_node = next(
        n for n in caps_graph.all_nodes
        if n.grade == 4 and n.macro_strand == MacroStrandEnum.NUMBERS_ALGEBRA
    )
    arith_bundle = generate_problem_for_node(arith_node, cognitive_level=1, seed=1, is_placement_mc=True)
    assert arith_bundle.mc_options is not None
    for opt in arith_bundle.mc_options:
        assert opt.label_sa_latex.startswith("$") and opt.label_sa_latex.endswith("$")


@pytest.mark.asyncio
async def test_grade9_geometry_pedagogical_dag_and_curriculum_api_order() -> None:
    """Verify Grade 9 Geometry follows strict pedagogical sequence in DAG and /v1/curriculum/blueprints."""
    expected_order = [
        "gr9_ssg_008",
        "gr9_ssg_009",
        "gr9_ssg_010",
        "gr9_ssg_001",
        "gr9_ssg_005",
        "gr9_ssg_002",
        "gr9_ssg_014",
    ]
    nodes, edges = load_and_validate_seed_files(_ROOT_DIR)
    graph = ImmutableCAPSGraph.from_records(nodes, edges)

    # 1. Topological / pedagogical ordering on ImmutableCAPSGraph
    geo_bps = [bp for bp in graph.all_blueprint_nodes if bp.node.id.startswith("gr9_ssg_")]
    assert [bp.node.id for bp in geo_bps] == expected_order
    assert [bp.display_order for bp in geo_bps] == [1, 2, 3, 4, 5, 6, 7]
    for bp in geo_bps:
        assert bp.node.macro_strand == MacroStrandEnum.EUCLIDEAN_GEOMETRY_MEASUREMENT
        if bp.node.id == "gr9_ssg_005":
            assert bp.is_compiled is False
            assert bp.generator_module == ""
        else:
            assert bp.is_compiled is True
            assert bp.generator_module.startswith("generators.grade9.")

    # 2. Exact prerequisite DAG edges
    expected_prereqs = {
        "gr9_ssg_009": {"gr9_ssg_008"},
        "gr9_ssg_010": {"gr9_ssg_008", "gr9_ssg_009"},
        "gr9_ssg_001": {"gr9_ssg_008", "gr9_ssg_009", "gr9_ssg_010"},
        "gr9_ssg_005": {"gr9_ssg_001"},
        "gr9_ssg_002": {"gr9_ssg_001", "gr9_ssg_005"},
        "gr9_ssg_014": {"gr9_ssg_001", "gr9_ssg_002"},
    }
    for nid, prereq_set in expected_prereqs.items():
        bp = graph.get_blueprint_node(nid)
        assert prereq_set.issubset(set(bp.prerequisite_ids)), (
            f"Expected {prereq_set} in prerequisites for {nid}, got {bp.prerequisite_ids}"
        )

    # 3. /v1/curriculum/blueprints API preserves exact pedagogical order (never alphabetical)
    app = create_app()
    app.state.caps_graph = graph
    async with AsyncClient(
        transport=ASGITransport(app=app), base_url="http://testserver"
    ) as client:
        resp = await client.get("/v1/curriculum/blueprints")
        assert resp.status_code == 200
        payload = resp.json()
        api_geo_nodes = [
            item for item in payload["nodes"] if item["node_id"].startswith("gr9_ssg_")
        ]
        assert [item["node_id"] for item in api_geo_nodes] == expected_order
        assert [item["display_order"] for item in api_geo_nodes] == [1, 2, 3, 4, 5, 6, 7]
        assert api_geo_nodes[4]["node_id"] == "gr9_ssg_005"
        assert api_geo_nodes[4]["is_compiled"] is False
        assert api_geo_nodes[4]["has_lesson_markdown"] is False


