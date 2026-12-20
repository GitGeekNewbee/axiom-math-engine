"""Tests for Change 1 (weighted FIRe prerequisite edges) and Change 2 (automaticity & response-time telemetry)."""

from __future__ import annotations

import json
import logging
import uuid
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest
from app.adaptive.fsrs_fire import propagate_fire_implicit_credit
from app.curriculum.graph import ImmutableCAPSGraph
from app.curriculum.loader import (
    BlueprintNodeRecord,
    CurriculumIntegrityError,
    EdgeRecord,
    NodeRecord,
    load_compiled_blueprints,
    validate_edge_weight,
)
from app.db.models import (
    AssessmentModalityEnum,
    CurriculumEdge,
    EdgeTypeEnum,
    EvaluationStatusEnum,
    FSRSReviewEvent,
    LearnerNodeState,
    MacroStrandEnum,
    NodeStatusEnum,
    PhaseEnum,
    Profile,
)
from app.generators.spec_engine import (
    get_target_seconds_per_item,
    load_curriculum_graph,
    load_node_spec,
    validate_target_seconds_per_item,
)
from httpx import AsyncClient
from scripts.build_graph import build_curriculum_graph
from scripts.lint_blueprint import lint_spec_json
from scripts.seed_curriculum import export_curriculum_to_sql
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

# ---------------------------------------------------------------------------
# Change 1: Weighted Prerequisite Edges & FIRe Credit Scaling
# ---------------------------------------------------------------------------


def test_edge_weight_validation_and_defaults() -> None:
    """Edge weights default to 1.0, accept [0.0, 1.0], and reject out-of-range/non-numeric values."""
    default_edge = EdgeRecord("a", "b", EdgeTypeEnum.INTRA_PHASE)
    assert default_edge.implicit_weight == 1.0
    assert default_edge.weight == 1.0

    for valid in (0.0, 0.35, 0.5, 1.0, 0, 1):
        assert 0.0 <= validate_edge_weight(valid, context="a->b") <= 1.0
        rec = EdgeRecord("a", "b", EdgeTypeEnum.INTRA_PHASE, implicit_weight=float(valid))
        assert rec.weight == float(valid)

    assert validate_edge_weight(None, context="a->b") == 1.0

    for bad in (-0.01, 1.01, True, False, "0.5", float("nan"), float("inf")):
        with pytest.raises(CurriculumIntegrityError):
            validate_edge_weight(bad, context="a->b")

    with pytest.raises(CurriculumIntegrityError):
        EdgeRecord("a", "b", EdgeTypeEnum.INTRA_PHASE, implicit_weight=1.5)
    with pytest.raises(CurriculumIntegrityError):
        EdgeRecord("a", "b", EdgeTypeEnum.INTRA_PHASE, implicit_weight=-0.2)


def test_compiled_curriculum_graph_has_partial_and_full_prerequisite_weights(
    caps_graph: ImmutableCAPSGraph,
) -> None:
    """Verify curriculum_graph.json exposes weighted edges with <1.0 partial/cross-strand and 1.0 full links."""
    compiled = load_curriculum_graph()
    assert "edges" in compiled and len(compiled["edges"]) > 0

    # Reconciled conservative FIRe weights (fire_credit_weights takes precedence over prerequisite_edges)
    assert caps_graph.get_edge_weight("gr9_rat_001", "gr9_fin_001") == pytest.approx(0.25)
    assert caps_graph.get_edge_weight("gr9_rat_003", "gr9_fin_005") == pytest.approx(0.35)
    assert caps_graph.get_edge_weight("gr9_int_002", "gr9_exp_001") == pytest.approx(0.2)
    assert caps_graph.get_edge_weight("gr9_int_002", "gr9_exp_002") == pytest.approx(0.3)
    assert caps_graph.get_edge_weight("gr9_num_002", "gr9_int_002") == pytest.approx(0.2)
    assert caps_graph.get_prerequisite_weights("gr9_fin_006") == {
        "gr9_fin_003": 0.2,
        "gr9_fin_004": 0.25,
        "gr9_fin_005": 0.2,
    }

    assert caps_graph.get_edge_weight("gr9_exp_002", "gr9_exp_003") == pytest.approx(0.4)
    assert caps_graph.get_edge_weight("gr9_exp_003", "gr9_exp_004") == pytest.approx(0.35)
    assert caps_graph.get_edge_weight("gr9_fin_002", "gr9_fin_003") == pytest.approx(0.4)
    assert caps_graph.get_edge_weight("gr9_fin_002", "gr9_fin_004") == pytest.approx(0.3)
    assert caps_graph.get_edge_weight("gr9_int_001", "gr9_int_002") == pytest.approx(0.3)
    assert caps_graph.get_edge_weight("gr9_rat_001", "gr9_rat_003") == pytest.approx(0.25)
    assert caps_graph.get_edge_weight("gr9_rat_002", "gr9_rat_003") == pytest.approx(0.25)


def test_build_graph_defaults_omitted_weights_and_validates_bounds(tmp_path: Path) -> None:
    """build_graph.py defaults unspecified prerequisite weights to 1.0 and rejects out-of-range weights."""
    bp_dir = tmp_path / "blueprints"
    base_spec = load_node_spec("gr9_num_001")
    full_child = load_node_spec("gr9_exp_003")
    partial_child = load_node_spec("gr9_exp_001")

    node_a = dict(base_spec, node_id="gr9_alg_901", prerequisite_ids=[], fire_credit_weights={})
    node_a.pop("prerequisite_weights", None)

    node_b = dict(
        full_child,
        node_id="gr9_alg_902",
        prerequisite_ids=["gr9_alg_901"],
        fire_credit_weights={"gr9_alg_901": 0.3},
    )
    node_b.pop("prerequisite_weights", None)  # Omitted -> must default to 1.0

    node_c = dict(
        partial_child,
        node_id="gr9_alg_903",
        prerequisite_ids=["gr9_alg_902"],
        prerequisite_weights={"gr9_alg_902": 0.4},
        fire_credit_weights={"gr9_alg_902": 0.2},
        target_seconds_per_item=42.5,
    )

    for spec in (node_a, node_b, node_c):
        d = bp_dir / spec["node_id"]
        d.mkdir(parents=True, exist_ok=True)
        (d / "spec.json").write_text(json.dumps(spec), encoding="utf-8")

    out_graph = tmp_path / "curriculum_graph.json"
    assert build_curriculum_graph(bp_dir, out_graph) == 0

    raw_graph = json.loads(out_graph.read_text(encoding="utf-8"))
    raw_edge_map = {
        (e["prerequisite_id"], e["target_id"]): e["weight"] for e in raw_graph["edges"]
    }
    assert raw_edge_map[("gr9_alg_901", "gr9_alg_902")] == pytest.approx(1.0)
    assert raw_edge_map[("gr9_alg_902", "gr9_alg_903")] == pytest.approx(0.4)

    records, edges = load_compiled_blueprints(tmp_path)
    edge_map = {(e.prerequisite_id, e.target_id): e.weight for e in edges}
    assert edge_map[("gr9_alg_901", "gr9_alg_902")] == pytest.approx(0.3)
    assert edge_map[("gr9_alg_902", "gr9_alg_903")] == pytest.approx(0.2)

    rec_by_id = {r.node.id: r for r in records}
    assert rec_by_id["gr9_alg_903"].target_seconds_per_item == pytest.approx(42.5)
    assert rec_by_id["gr9_alg_901"].target_seconds_per_item is None

    # Invalid weight (> 1.0) must be rejected by build_curriculum_graph
    bad_spec = dict(node_c, prerequisite_weights={"gr9_alg_902": 1.25})
    (bp_dir / "gr9_alg_903" / "spec.json").write_text(json.dumps(bad_spec), encoding="utf-8")
    with pytest.raises(ValueError, match=r"\[0\.0, 1\.0\]"):
        build_curriculum_graph(bp_dir, out_graph)


def test_fire_propagation_scales_credit_by_edge_weights_and_respects_zero_weight(
    caps_graph: ImmutableCAPSGraph,
) -> None:
    """FIRe propagates gamma^d * prod(w), uses max-path credit on diamonds, and skips weight=0.0 edges."""
    now = datetime.now(UTC)
    learner_id = uuid.uuid4()

    def _state(nid: str, hours_ago: int = 48, stability: float = 10.0) -> LearnerNodeState:
        return LearnerNodeState(
            learner_id=learner_id,
            node_id=nid,
            status=NodeStatusEnum.MASTERED.value,
            fsrs_stability=stability,
            fsrs_difficulty=5.0,
            last_reviewed_at=now - timedelta(hours=hours_ago),
            next_due_at=now + timedelta(days=stability),
            implicit_credit_buffer=0.0,
            consecutive_unassisted_passes=5,
        )

    # 1. Multi-hop chain: gr9_int_002 -(0.3)-> gr9_exp_002 -(0.4)-> gr9_exp_003 -(0.35)-> gr9_exp_004
    states = {
        "gr9_exp_003": _state("gr9_exp_003"),
        "gr9_exp_002": _state("gr9_exp_002"),
        "gr9_int_002": _state("gr9_int_002"),
    }
    propagate_fire_implicit_credit(caps_graph, "gr9_exp_004", states, now)
    assert states["gr9_exp_003"].implicit_credit_buffer == pytest.approx(0.5 * 0.35)
    assert states["gr9_exp_002"].implicit_credit_buffer == pytest.approx((0.5**2) * (0.35 * 0.4))
    assert states["gr9_int_002"].implicit_credit_buffer == pytest.approx(
        (0.5**3) * (0.35 * 0.4 * 0.3)
    )

    # 2. Cross-strand partial link: gr9_rat_001 -(0.25)-> gr9_fin_001 (credit = 0.5 * 0.25 = 0.125)
    rat_state = _state("gr9_rat_001", hours_ago=48, stability=10.0)
    fin_states = {"gr9_rat_001": rat_state}
    for _ in range(7):
        propagate_fire_implicit_credit(caps_graph, "gr9_fin_001", fin_states, now)
    assert rat_state.implicit_credit_buffer == pytest.approx(0.875)
    assert rat_state.fsrs_stability == 10.0  # Threshold 1.0 not yet reached

    # 8th pass reaches buffer == 1.0 and triggers damped FSRS boost (>= 24h elapsed)
    propagate_fire_implicit_credit(caps_graph, "gr9_fin_001", fin_states, now)
    assert rat_state.fsrs_stability > 10.0
    assert rat_state.implicit_credit_buffer == pytest.approx(0.0)

    # 3. Diamond: gr9_rat_003 has direct gr9_rat_001 (0.25) and gr9_rat_002 (0.25)
    diamond_states = {
        "gr9_rat_001": _state("gr9_rat_001"),
        "gr9_rat_002": _state("gr9_rat_002"),
    }
    propagate_fire_implicit_credit(caps_graph, "gr9_rat_003", diamond_states, now)
    assert diamond_states["gr9_rat_001"].implicit_credit_buffer == pytest.approx(0.125)
    assert diamond_states["gr9_rat_002"].implicit_credit_buffer == pytest.approx(0.125)

    # 4. Zero-weight edge propagates zero credit and never alters ancestor stability
    base_nodes = list(caps_graph.all_nodes)
    base_edges = [
        EdgeRecord(u, v, caps_graph._graph.edges[u, v]["edge_type"], caps_graph._graph.edges[u, v]["weight"])
        for u, v in caps_graph._graph.edges
    ]
    n_p = NodeRecord("bp_p", 9, PhaseEnum.SENIOR, "T", MacroStrandEnum.NUMBERS_ALGEBRA, 1, "P", AssessmentModalityEnum.SYMPY_NUMERIC)
    n_c = NodeRecord("bp_c", 9, PhaseEnum.SENIOR, "T", MacroStrandEnum.NUMBERS_ALGEBRA, 1, "C", AssessmentModalityEnum.SYMPY_NUMERIC)
    bp_p = BlueprintNodeRecord(n_p, "P", 1, "m", "single_answer", "forbidden", 5, "hard_reset", 2, False, (), {}, ("bp_c",))
    bp_c = BlueprintNodeRecord(n_c, "C", 1, "m", "single_answer", "forbidden", 5, "hard_reset", 2, False, ("bp_p",), {"bp_p": 0.2}, (), None, {"bp_p": 0.0})
    zero_graph = ImmutableCAPSGraph(
        nodes=base_nodes,
        edges=base_edges,
        blueprint_records=[bp_p, bp_c],
        blueprint_edges=[EdgeRecord("bp_p", "bp_c", EdgeTypeEnum.INTRA_PHASE, implicit_weight=0.0)],
    )
    z_state = _state("bp_p", hours_ago=72, stability=10.0)
    z_state.implicit_credit_buffer = 1.5  # Pre-filled; zero-weight edge must still not fire boost
    propagate_fire_implicit_credit(zero_graph, "bp_c", {"bp_p": z_state}, now)
    assert z_state.implicit_credit_buffer == pytest.approx(1.5)
    assert z_state.fsrs_stability == 10.0


@pytest.mark.asyncio
async def test_seed_curriculum_persists_weighted_edges_and_sql_export(
    db_session: AsyncSession,
    caps_graph: ImmutableCAPSGraph,
    tmp_path: Path,
) -> None:
    """Verify seeded CurriculumEdge rows and SQL export carry exact [0.0, 1.0] weights."""
    res = await db_session.execute(
        select(CurriculumEdge).where(
            CurriculumEdge.target_id.in_(["gr9_fin_001", "gr9_exp_003", "gr9_fin_006"])
        )
    )
    rows = {(r.prerequisite_id, r.target_id): r.implicit_weight for r in res.scalars().all()}
    assert rows[("gr9_rat_001", "gr9_fin_001")] == pytest.approx(0.25)
    assert rows[("gr9_exp_002", "gr9_exp_003")] == pytest.approx(0.4)
    assert rows[("gr9_fin_005", "gr9_fin_006")] == pytest.approx(0.2)

    # Verify SQL export writes weights cleanly
    sql_path = tmp_path / "seed_test.sql"
    export_curriculum_to_sql(
        [caps_graph.get_node("gr9_rat_001"), caps_graph.get_node("gr9_fin_001")],
        [EdgeRecord("gr9_rat_001", "gr9_fin_001", EdgeTypeEnum.INTRA_PHASE, implicit_weight=0.4)],
        sql_path,
    )
    sql_text = sql_path.read_text(encoding="utf-8")
    assert "('gr9_rat_001', 'gr9_fin_001', 'INTRA_PHASE', 0.4)" in sql_text


# ---------------------------------------------------------------------------
# Change 2: target_seconds_per_item & response_time_ms Telemetry
# ---------------------------------------------------------------------------


def test_target_seconds_per_item_validation_and_reference_specs(
    caps_graph: ImmutableCAPSGraph,
    tmp_path: Path,
) -> None:
    """Validate optional target_seconds_per_item in spec_engine and lint_blueprint, preserving backward compatibility."""
    # Direct validator checks
    assert validate_target_seconds_per_item(None) is None
    assert validate_target_seconds_per_item(45) == 45.0
    assert validate_target_seconds_per_item(32.5) == 32.5
    for invalid in (0, 0.0, -5, -0.1, True, False, "45", float("nan"), float("inf")):
        with pytest.raises(ValueError, match="target_seconds_per_item"):
            validate_target_seconds_per_item(invalid, node_id="gr9_exp_004")

    # Wave 3A/3B reference specs define positive target_seconds_per_item
    for nid, expected in (
        ("gr9_exp_001", 30.0),
        ("gr9_exp_002", 35.0),
        ("gr9_exp_003", 45.0),
        ("gr9_exp_004", 60.0),
    ):
        spec = load_node_spec(nid)
        assert get_target_seconds_per_item(spec) == pytest.approx(expected)
        assert caps_graph.get_blueprint_node(nid).target_seconds_per_item == pytest.approx(expected)

    # Earlier specs without target_seconds_per_item default to None (backward-compatible)
    legacy_spec = load_node_spec("gr9_num_001")
    assert get_target_seconds_per_item(legacy_spec) is None
    assert caps_graph.get_blueprint_node("gr9_num_001").target_seconds_per_item is None

    # Task-level override takes precedence over top-level target_seconds_per_item
    spec_copy = json.loads(json.dumps(load_node_spec("gr9_exp_004")))
    first_task = spec_copy["difficulty_ladder"]["q1_q2_fluency"]["tasks"][0]
    first_task["target_seconds_per_item"] = 48
    assert get_target_seconds_per_item(spec_copy, task_id=first_task["task_id"]) == 48.0
    assert get_target_seconds_per_item(spec_copy, task_id="other_task") == 60.0

    # lint_spec_json accepts valid top-level + per-task target_seconds_per_item
    ok_path = tmp_path / "spec_ok.json"
    ok_path.write_text(json.dumps(spec_copy), encoding="utf-8")
    assert lint_spec_json(ok_path, "gr9_exp_004") == []

    # lint_spec_json rejects invalid top-level & per-task target_seconds_per_item
    bad_spec = json.loads(json.dumps(spec_copy))
    bad_spec["target_seconds_per_item"] = 0
    bad_spec["difficulty_ladder"]["q1_q2_fluency"]["tasks"][0]["target_seconds_per_item"] = -12
    bad_path = tmp_path / "spec_bad.json"
    bad_path.write_text(json.dumps(bad_spec), encoding="utf-8")
    errs = lint_spec_json(bad_path, "gr9_exp_004")
    assert any("target_seconds_per_item" in e for e in errs)
    assert len([e for e in errs if "target_seconds_per_item" in e]) == 2


@pytest.mark.asyncio
async def test_practice_submit_response_time_ms_optional_persisted_and_validated(
    async_client: AsyncClient,
    db_session: AsyncSession,
    caplog: pytest.LogCaptureFixture,
) -> None:
    """/v1/practice/submit supports optional response_time_ms (int >= 0, default None), persists/logs it, and rejects < 0."""
    learner_id = uuid.uuid4()
    db_session.add(Profile(id=learner_id, display_name="Mpho", enrolled_grade=9, total_xp=0))
    db_session.add(
        LearnerNodeState(
            learner_id=learner_id,
            node_id="gr9_exp_001",
            status=NodeStatusEnum.UNLOCKED.value,
        )
    )
    await db_session.commit()

    next_resp = await async_client.get(
        "/v1/practice/next",
        params={"learner_id": str(learner_id), "node_id": "gr9_exp_001", "cognitive_level": 1, "seed": 1},
    )
    assert next_resp.status_code == 200
    problem_id = next_resp.json()["problem_instance_id"]

    # 1. Explicit positive response_time_ms is persisted and logged with target_seconds_per_item
    ev1 = uuid.uuid4()
    with caplog.at_level(logging.INFO, logger="app.api.practice"):
        r1 = await async_client.post(
            "/v1/practice/submit",
            json={
                "learner_id": str(learner_id),
                "problem_instance_id": problem_id,
                "raw_input": "999",
                "response_time_ms": 4321,
                "event_id": str(ev1),
                "client_timestamp": datetime.now(UTC).isoformat(),
            },
        )
    assert r1.status_code == 200
    assert r1.json()["evaluation_status"] == EvaluationStatusEnum.INCORRECT.value
    row1 = await db_session.get(FSRSReviewEvent, ev1)
    assert row1 is not None and row1.response_time_ms == 4321
    assert any(
        "practice_submit_telemetry" in rec.message
        and "response_time_ms=4321" in rec.message
        and "target_seconds_per_item=30.0" in rec.message
        for rec in caplog.records
    )

    # 2. Boundary response_time_ms == 0 is accepted and persisted
    ev2 = uuid.uuid4()
    r2 = await async_client.post(
        "/v1/practice/submit",
        json={
            "learner_id": str(learner_id),
            "problem_instance_id": problem_id,
            "raw_input": "999",
            "response_time_ms": 0,
            "event_id": str(ev2),
            "client_timestamp": datetime.now(UTC).isoformat(),
        },
    )
    assert r2.status_code == 200
    row2 = await db_session.get(FSRSReviewEvent, ev2)
    assert row2 is not None and row2.response_time_ms == 0

    # 3. Omitting response_time_ms succeeds cleanly on the spawned remediation session
    child_problem_id = r2.json()["next_problem"]["problem_instance_id"]
    ev3 = uuid.uuid4()
    caplog.clear()
    with caplog.at_level(logging.INFO, logger="app.api.practice"):
        r3 = await async_client.post(
            "/v1/practice/submit",
            json={
                "learner_id": str(learner_id),
                "problem_instance_id": child_problem_id,
                "raw_input": "999",
                "event_id": str(ev3),
                "client_timestamp": datetime.now(UTC).isoformat(),
            },
        )
    assert r3.status_code == 200
    row3 = await db_session.get(FSRSReviewEvent, ev3)
    assert row3 is not None and row3.response_time_ms == 0
    assert any(
        "practice_submit_telemetry" in rec.message and "response_time_ms=None" in rec.message
        for rec in caplog.records
    )

    # 4. Negative or boolean response_time_ms is rejected with 422
    for invalid_rt in (-1, -500, True, False):
        r_bad = await async_client.post(
            "/v1/practice/submit",
            json={
                "learner_id": str(learner_id),
                "problem_instance_id": problem_id,
                "raw_input": "999",
                "response_time_ms": invalid_rt,
                "event_id": str(uuid.uuid4()),
                "client_timestamp": datetime.now(UTC).isoformat(),
            },
        )
        assert r_bad.status_code == 422, f"Expected 422 for response_time_ms={invalid_rt!r}"
