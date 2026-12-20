"""Batch 3 (P0.3) tests: Unified Compiled DAG Frontier, Overdue FSRS REVIEW Queue, and FSRS rating=1 Lapse Decay."""

from __future__ import annotations

import uuid
from datetime import UTC, datetime, timedelta

import pytest
from app.adaptive.perseverance_fsm import advance_perseverance_fsm
from app.adaptive.router import (
    StrandCeilingStatusEnum,
    compute_strand_ceiling_statuses,
    get_due_review_node_ids,
    get_effective_grade_ceilings,
    select_next_practice_node,
    unlock_eligible_successors,
)
from app.curriculum.graph import ImmutableCAPSGraph
from app.db.models import (
    ActiveProblemSession,
    EvaluationStatusEnum,
    FSMStateEnum,
    FSRSReviewEvent,
    LearnerNodeState,
    MacroStrandEnum,
    NodeStatusEnum,
    Profile,
    utc_now,
)
from httpx import AsyncClient
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession


def _build_compiled_states(
    graph: ImmutableCAPSGraph,
    learner_id: uuid.UUID,
    *,
    include_legacy_unlocked: bool = False,
) -> dict[str, LearnerNodeState]:
    """Build cold-start LOCKED states for all compiled blueprints (plus optional legacy nodes)."""
    states: dict[str, LearnerNodeState] = {}
    for bp in graph.compiled_blueprint_nodes:
        states[bp.node.id] = LearnerNodeState(
            learner_id=learner_id,
            node_id=bp.node.id,
            status=NodeStatusEnum.LOCKED.value,
            fsrs_stability=0.0,
            fsrs_difficulty=5.0,
            last_reviewed_at=None,
            next_due_at=None,
            implicit_credit_buffer=0.0,
            consecutive_unassisted_passes=0,
        )
    if include_legacy_unlocked:
        for node in graph.all_nodes:
            if node.id in states:
                continue
            states[node.id] = LearnerNodeState(
                learner_id=learner_id,
                node_id=node.id,
                status=NodeStatusEnum.UNLOCKED.value,
                fsrs_stability=0.0,
                fsrs_difficulty=5.0,
                last_reviewed_at=None,
                next_due_at=None,
                implicit_credit_buffer=0.0,
                consecutive_unassisted_passes=0,
            )
    return states


def _make_session(
    learner_id: uuid.UUID,
    node_id: str,
    fsm_state: FSMStateEnum,
    *,
    error_count: int = 0,
    socratic_step_index: int = 0,
) -> ActiveProblemSession:
    return ActiveProblemSession(
        problem_instance_id=uuid.uuid4(),
        learner_id=learner_id,
        node_id=node_id,
        cognitive_level=3,
        fsm_state=fsm_state.value,
        socratic_step_index=socratic_step_index,
        error_count_in_state=error_count,
        seed_parameters={},
        canonical_solution_server_only={},
        required_ast_form="ANY_EQUIVALENT",
    )


async def _get_canonical_raw_input(client: AsyncClient, problem_id: str) -> str:
    resp = await client.get(
        "/v1/practice/inspector/answer",
        params={"problem_instance_id": problem_id},
    )
    assert resp.status_code == 200
    return str(resp.json()["raw_input"])


# ---------------------------------------------------------------------------
# 1. Unified Compiled DAG Frontier (53 blueprints, compiled_only=True)
# ---------------------------------------------------------------------------


def test_compiled_only_dag_frontier_unlocks_roots_and_successors_without_legacy_leakage(
    caps_graph: ImmutableCAPSGraph,
) -> None:
    """Cold start unlocks gr9_num_001 & gr9_pat_001, never routes to uncompiled nodes, and unlocks compiled successors."""
    compiled_ids = {bp.node.id for bp in caps_graph.compiled_blueprint_nodes}
    assert len(compiled_ids) >= 53
    assert "gr9_num_001" in compiled_ids
    assert "gr9_pat_001" in compiled_ids
    assert "gr8_nor_008" not in compiled_ids

    learner_id = uuid.uuid4()
    ceilings = get_effective_grade_ceilings(enrolled_grade=9, overrides=[])
    states = _build_compiled_states(caps_graph, learner_id, include_legacy_unlocked=True)
    # Put an uncompiled legacy node into IN_PROGRESS to verify compiled_only=True ignores it completely
    states["gr8_nor_008"].status = NodeStatusEnum.IN_PROGRESS.value

    unlocked = unlock_eligible_successors(
        caps_graph, states, ceilings, compiled_only=True
    )
    assert "gr9_num_001" in unlocked
    assert "gr9_pat_001" in unlocked  # unbuilt gr8_pfa_001 prereq treated as satisfied
    assert states["gr9_num_001"].status == NodeStatusEnum.UNLOCKED.value
    assert states["gr9_pat_001"].status == NodeStatusEnum.UNLOCKED.value
    # Successors with compiled prereqs remain LOCKED until prereq is MASTERED
    assert states["gr9_num_002"].status == NodeStatusEnum.LOCKED.value
    assert states["gr9_pat_002"].status == NodeStatusEnum.LOCKED.value

    now = datetime.now(UTC)
    decision = select_next_practice_node(
        caps_graph, states, ceilings, now, compiled_only=True
    )
    assert decision.selected_node_id in {"gr9_num_001", "gr9_pat_001"}
    assert decision.selected_node_id in compiled_ids
    assert decision.is_spaced_repetition_review is False

    # Strand ceiling statuses reflect compiled blueprint strands (including blueprint-only Finance/Algebra/Patterns/Geometry)
    strand_statuses = compute_strand_ceiling_statuses(
        caps_graph, states, ceilings, compiled_only=True
    )
    assert strand_statuses[MacroStrandEnum.NUMBERS_ALGEBRA] == StrandCeilingStatusEnum.ACTIVE
    assert strand_statuses[MacroStrandEnum.FUNCTIONS_PATTERNS_CALCULUS] == StrandCeilingStatusEnum.ACTIVE
    assert strand_statuses[MacroStrandEnum.FINANCE] == StrandCeilingStatusEnum.ACTIVE
    assert strand_statuses[MacroStrandEnum.EUCLIDEAN_GEOMETRY_MEASUREMENT] == StrandCeilingStatusEnum.ACTIVE
    # Overlapping gr9_ssg_009/010 must NOT bleed into TRIGONOMETRY_ANALYTICAL under compiled_only=True
    assert (
        strand_statuses[MacroStrandEnum.TRIGONOMETRY_ANALYTICAL]
        == StrandCeilingStatusEnum.GRADE_CEILING_REACHED
    )

    # Mastering gr9_num_001 unlocks its compiled successors (gr9_num_002, gr9_num_003, gr9_num_004)
    states["gr9_num_001"].status = NodeStatusEnum.MASTERED.value
    states["gr9_num_001"].last_reviewed_at = now
    states["gr9_num_001"].fsrs_stability = 14.0
    states["gr9_num_001"].next_due_at = now + timedelta(days=14)

    next_unlocked = unlock_eligible_successors(
        caps_graph, states, ceilings, compiled_only=True
    )
    for expected_succ in ("gr9_num_002", "gr9_num_003", "gr9_num_004"):
        assert expected_succ in next_unlocked
        assert states[expected_succ].status == NodeStatusEnum.UNLOCKED.value


def test_get_due_review_node_ids_sorts_by_lowest_retrievability_and_uses_blueprint_strands(
    caps_graph: ImmutableCAPSGraph,
) -> None:
    """Shared overdue helper filters to compiled MASTERED nodes, honours grade ceiling, and sorts by lowest R(t)."""
    learner_id = uuid.uuid4()
    ceilings = get_effective_grade_ceilings(enrolled_grade=9, overrides=[])
    states = _build_compiled_states(caps_graph, learner_id, include_legacy_unlocked=True)
    now = datetime.now(UTC)

    # Uncompiled legacy node that is overdue must be excluded when compiled_only=True
    states["gr8_nor_008"].status = NodeStatusEnum.MASTERED.value
    states["gr8_nor_008"].fsrs_stability = 1.0
    states["gr8_nor_008"].last_reviewed_at = now - timedelta(days=30)
    states["gr8_nor_008"].next_due_at = now - timedelta(days=29)

    # Mildly overdue compiled node (higher retrievability)
    states["gr9_num_001"].status = NodeStatusEnum.MASTERED.value
    states["gr9_num_001"].fsrs_stability = 10.0
    states["gr9_num_001"].last_reviewed_at = now - timedelta(days=11)
    states["gr9_num_001"].next_due_at = now - timedelta(days=1)

    # Severely overdue compiled node (overlapping gr9_ssg_009; lower retrievability)
    states["gr9_ssg_009"].status = NodeStatusEnum.MASTERED.value
    states["gr9_ssg_009"].fsrs_stability = 2.0
    states["gr9_ssg_009"].last_reviewed_at = now - timedelta(days=20)
    states["gr9_ssg_009"].next_due_at = now - timedelta(days=18)

    # Freshly reviewed MASTERED node (not overdue)
    states["gr9_pat_001"].status = NodeStatusEnum.MASTERED.value
    states["gr9_pat_001"].fsrs_stability = 14.0
    states["gr9_pat_001"].last_reviewed_at = now - timedelta(hours=1)
    states["gr9_pat_001"].next_due_at = now + timedelta(days=14)

    due_ids = get_due_review_node_ids(
        caps_graph, states, ceilings, now, compiled_only=True
    )
    assert due_ids == ["gr9_ssg_009", "gr9_num_001"]
    assert "gr8_nor_008" not in due_ids
    assert "gr9_pat_001" not in due_ids

    decision = select_next_practice_node(
        caps_graph, states, ceilings, now, compiled_only=True
    )
    assert decision.selected_node_id == "gr9_ssg_009"
    assert decision.macro_strand == MacroStrandEnum.EUCLIDEAN_GEOMETRY_MEASUREMENT
    assert decision.is_spaced_repetition_review is True
    assert decision.cognitive_level in (3, 4)


# ---------------------------------------------------------------------------
# 2. Unified Dashboard Catalog (API)
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_dashboard_exposes_unified_compiled_catalog_and_frontier_metadata(
    async_client: AsyncClient,
    db_session: AsyncSession,
    caps_graph: ImmutableCAPSGraph,
) -> None:
    """GET /v1/practice/dashboard lists all >= 53 compiled blueprints with dynamic title and next_up/review metadata."""
    learner_id = uuid.uuid4()
    db_session.add(
        Profile(id=learner_id, display_name="Naledi", enrolled_grade=9, total_xp=0)
    )
    await db_session.commit()

    resp = await async_client.get(
        "/v1/practice/dashboard",
        params={"learner_id": str(learner_id)},
    )
    assert resp.status_code == 200
    data = resp.json()

    expected_compiled_ids = {bp.node.id for bp in caps_graph.compiled_blueprint_nodes}
    lesson_ids = [item["node_id"] for item in data["lessons"]]
    assert len(lesson_ids) >= 53
    assert set(lesson_ids) == expected_compiled_ids
    assert "gr8_nor_008" not in lesson_ids

    assert data["module_title"] == "Grade 9 CAPS Mathematics"
    assert "Exponents & Scientific Notation" not in data["module_title"]

    # Both compiled roots are unlocked on cold start
    lesson_by_id = {item["node_id"]: item for item in data["lessons"]}
    assert lesson_by_id["gr9_num_001"]["status"] == NodeStatusEnum.UNLOCKED.value
    assert lesson_by_id["gr9_pat_001"]["status"] == NodeStatusEnum.UNLOCKED.value
    assert lesson_by_id["gr9_num_002"]["status"] == NodeStatusEnum.LOCKED.value
    # Overlapping gr9_ssg_009 carries blueprint macro_strand, not legacy TRIGONOMETRY_ANALYTICAL
    assert (
        lesson_by_id["gr9_ssg_009"]["macro_strand"]
        == MacroStrandEnum.EUCLIDEAN_GEOMETRY_MEASUREMENT.value
    )

    assert data["due_reviews_count"] == 0
    assert data["due_review_node_ids"] == []
    assert data["next_up_node_id"] in {"gr9_num_001", "gr9_pat_001"}
    assert data["next_up_task_type"] == "LESSON"


# ---------------------------------------------------------------------------
# 3. Overdue FSRS REVIEW Queue Delivery (API round-trip)
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_overdue_fsrs_review_queue_delivery_and_pass_reschedules_future_due_date(
    async_client: AsyncClient,
    db_session: AsyncSession,
) -> None:
    """Overdue MASTERED node surfaces via dashboard & /next as REVIEW; passing updates next_due_at and keeps MASTERED."""
    learner_id = uuid.uuid4()
    past_now = utc_now()
    db_session.add(
        Profile(id=learner_id, display_name="Kabelo", enrolled_grade=9, total_xp=0)
    )
    await db_session.commit()

    # Cold-start init via dashboard so all states exist
    init_dash = await async_client.get(
        "/v1/practice/dashboard",
        params={"learner_id": str(learner_id)},
    )
    assert init_dash.status_code == 200

    # Mark gr9_num_001 MASTERED and overdue (next_due_at in the past, low retrievability)
    st_row = (
        await db_session.execute(
            select(LearnerNodeState).where(
                LearnerNodeState.learner_id == learner_id,
                LearnerNodeState.node_id == "gr9_num_001",
            )
        )
    ).scalar_one()
    st_row.status = NodeStatusEnum.MASTERED.value
    st_row.fsrs_stability = 3.0
    st_row.fsrs_difficulty = 5.0
    st_row.consecutive_unassisted_passes = 5
    st_row.last_reviewed_at = past_now - timedelta(days=10)
    st_row.next_due_at = past_now - timedelta(days=7)
    await db_session.commit()

    # Dashboard reports due review and sets next_up_task_type="REVIEW"
    dash_resp = await async_client.get(
        "/v1/practice/dashboard",
        params={"learner_id": str(learner_id)},
    )
    assert dash_resp.status_code == 200
    dash = dash_resp.json()
    assert dash["due_reviews_count"] >= 1
    assert "gr9_num_001" in dash["due_review_node_ids"]
    assert dash["next_up_node_id"] == "gr9_num_001"
    assert dash["next_up_task_type"] == "REVIEW"

    # GET /v1/practice/next (without node_id) routes directly to overdue review item at KP 3 or 4
    next_resp = await async_client.get(
        "/v1/practice/next",
        params={"learner_id": str(learner_id)},
    )
    assert next_resp.status_code == 200
    next_data = next_resp.json()
    assert next_data["node_id"] == "gr9_num_001"
    assert next_data["task_type"] == "REVIEW"
    assert next_data["is_spaced_repetition_review"] is True
    assert next_data["cognitive_level"] in (3, 4)

    # Explicit node_id on overdue MASTERED node also flags task_type="REVIEW"
    explicit_resp = await async_client.get(
        "/v1/practice/next",
        params={"learner_id": str(learner_id), "node_id": "gr9_num_001"},
    )
    assert explicit_resp.status_code == 200
    assert explicit_resp.json()["task_type"] == "REVIEW"
    assert explicit_resp.json()["is_spaced_repetition_review"] is True

    # Passing the review updates next_due_at into the future while keeping status == MASTERED
    problem_id = next_data["problem_instance_id"]
    canonical_input = await _get_canonical_raw_input(async_client, problem_id)
    before_submit = utc_now()
    sub_resp = await async_client.post(
        "/v1/practice/submit",
        json={
            "learner_id": str(learner_id),
            "problem_instance_id": problem_id,
            "raw_input": canonical_input,
            "response_time_ms": 2200,
            "event_id": str(uuid.uuid4()),
            "client_timestamp": before_submit.isoformat(),
        },
    )
    assert sub_resp.status_code == 200
    assert sub_resp.json()["evaluation_status"] == EvaluationStatusEnum.CORRECT.value

    await db_session.refresh(st_row)
    assert st_row.status == NodeStatusEnum.MASTERED.value
    assert st_row.fsrs_stability > 3.0
    assert st_row.next_due_at is not None
    due_utc = (
        st_row.next_due_at.replace(tzinfo=UTC)
        if st_row.next_due_at.tzinfo is None
        else st_row.next_due_at
    )
    assert due_utc > before_submit

    # After passing, dashboard no longer lists gr9_num_001 as overdue
    dash_after = (
        await async_client.get(
            "/v1/practice/dashboard",
            params={"learner_id": str(learner_id)},
        )
    ).json()
    assert "gr9_num_001" not in dash_after["due_review_node_ids"]
    assert dash_after["due_reviews_count"] == 0
    assert dash_after["next_up_task_type"] == "LESSON"


# ---------------------------------------------------------------------------
# 4. FSRS rating=1 Lapse Decay (Unit + API)
# ---------------------------------------------------------------------------


def test_fsrs_rating_1_lapse_decay_on_remediation_transitions_unit(
    caps_graph: ImmutableCAPSGraph,
) -> None:
    """S1/S2/S3 -> S4_DOWNGRADE_L1 invoke rating=1 lapse decay while S0 -> S1 stays rating=None."""
    learner_id = uuid.uuid4()
    now = datetime.now(UTC)

    # Case A: S0 miss -> S1 (no FSRS rating/decay yet) -> S1 miss -> S4_DOWNGRADE_L1 (rating=1 lapse)
    state_s1 = LearnerNodeState(
        learner_id=learner_id,
        node_id="gr9_num_001",
        status=NodeStatusEnum.MASTERED.value,
        fsrs_stability=20.0,
        fsrs_difficulty=5.0,
        last_reviewed_at=now - timedelta(days=25),
        next_due_at=now - timedelta(days=5),
        consecutive_unassisted_passes=5,
    )
    sess_s1 = _make_session(learner_id, "gr9_num_001", FSMStateEnum.S0_ACTIVE)

    r_s0 = advance_perseverance_fsm(
        sess_s1, state_s1, EvaluationStatusEnum.INCORRECT, caps_graph, {}, now
    )
    assert r_s0.next_fsm_state == FSMStateEnum.S1_SOCRATIC_RETRY
    assert r_s0.fsrs_rating is None
    assert state_s1.fsrs_stability == 20.0
    assert state_s1.fsrs_difficulty == 5.0
    assert state_s1.status == NodeStatusEnum.MASTERED.value

    r_s1 = advance_perseverance_fsm(
        sess_s1, state_s1, EvaluationStatusEnum.INCORRECT, caps_graph, {}, now
    )
    assert r_s1.next_fsm_state == FSMStateEnum.S4_DOWNGRADE_L1
    assert r_s1.spawn_remediation_rep is True
    assert r_s1.fsrs_rating == 1
    assert state_s1.fsrs_stability < 5.0  # sharp drop from 20.0
    assert state_s1.fsrs_difficulty > 5.0
    assert state_s1.last_reviewed_at == now
    assert state_s1.next_due_at is not None
    assert state_s1.next_due_at < now + timedelta(days=20.0)
    assert state_s1.status == NodeStatusEnum.MASTERED.value

    # Case B: S3_TRANSFER_PROBLEM + INCORRECT -> S4_DOWNGRADE_L1 (rating=1 lapse)
    state_s3 = LearnerNodeState(
        learner_id=learner_id,
        node_id="gr9_pat_001",
        status=NodeStatusEnum.MASTERED.value,
        fsrs_stability=20.0,
        fsrs_difficulty=5.0,
        last_reviewed_at=now - timedelta(days=15),
        next_due_at=now + timedelta(days=5),
        consecutive_unassisted_passes=5,
    )
    sess_s3 = _make_session(learner_id, "gr9_pat_001", FSMStateEnum.S3_TRANSFER_PROBLEM)

    r_s3 = advance_perseverance_fsm(
        sess_s3, state_s3, EvaluationStatusEnum.INCORRECT, caps_graph, {}, now
    )
    assert r_s3.next_fsm_state == FSMStateEnum.S4_DOWNGRADE_L1
    assert r_s3.spawn_remediation_rep is True
    assert r_s3.fsrs_rating == 1
    assert state_s3.fsrs_stability < 5.0
    assert state_s3.fsrs_difficulty > 5.0
    assert state_s3.last_reviewed_at == now
    assert state_s3.next_due_at is not None
    assert (state_s3.next_due_at - now) < timedelta(days=20.0)

    # Case C: S2_SOCRATIC_GUIDED + 2nd INCORRECT -> S4_DOWNGRADE_L1 (rating=1 lapse)
    state_s2 = LearnerNodeState(
        learner_id=learner_id,
        node_id="gr9_num_001",
        status=NodeStatusEnum.MASTERED.value,
        fsrs_stability=20.0,
        fsrs_difficulty=5.0,
        last_reviewed_at=now - timedelta(days=15),
        next_due_at=now + timedelta(days=5),
        consecutive_unassisted_passes=5,
    )
    sess_s2 = _make_session(
        learner_id, "gr9_num_001", FSMStateEnum.S2_SOCRATIC_GUIDED, error_count=1
    )

    r_s2 = advance_perseverance_fsm(
        sess_s2, state_s2, EvaluationStatusEnum.INCORRECT, caps_graph, {}, now
    )
    assert r_s2.next_fsm_state == FSMStateEnum.S4_DOWNGRADE_L1
    assert r_s2.fsrs_rating == 1
    assert state_s2.fsrs_stability < 5.0
    assert state_s2.fsrs_difficulty > 5.0


@pytest.mark.asyncio
async def test_api_review_lapse_persists_rating_1_decays_stability_and_serves_remediation(
    async_client: AsyncClient,
    db_session: AsyncSession,
    caps_graph: ImmutableCAPSGraph,
) -> None:
    """API S0 miss -> S1 miss -> S4_DOWNGRADE_L1 logs fsrs_rating=1, decays stability, and returns task_type=REMEDIATION."""
    learner_id = uuid.uuid4()
    now = utc_now()
    db_session.add(
        Profile(id=learner_id, display_name="Amahle", enrolled_grade=9, total_xp=0)
    )
    await db_session.commit()

    # Initialize cold-start states
    assert (
        await async_client.get(
            "/v1/practice/dashboard", params={"learner_id": str(learner_id)}
        )
    ).status_code == 200

    # Set gr9_num_001 MASTERED with high stability=20.0 and overdue review
    st_row = (
        await db_session.execute(
            select(LearnerNodeState).where(
                LearnerNodeState.learner_id == learner_id,
                LearnerNodeState.node_id == "gr9_num_001",
            )
        )
    ).scalar_one()
    st_row.status = NodeStatusEnum.MASTERED.value
    st_row.fsrs_stability = 20.0
    st_row.fsrs_difficulty = 5.0
    st_row.consecutive_unassisted_passes = 5
    st_row.last_reviewed_at = now - timedelta(days=25)
    st_row.next_due_at = now - timedelta(days=5)
    await db_session.commit()

    # Request overdue REVIEW problem
    next_resp = await async_client.get(
        "/v1/practice/next",
        params={"learner_id": str(learner_id)},
    )
    assert next_resp.status_code == 200
    next_data = next_resp.json()
    assert next_data["node_id"] == "gr9_num_001"
    assert next_data["task_type"] == "REVIEW"
    problem_id = next_data["problem_instance_id"]

    # Attempt 1 (S0 miss -> S1_SOCRATIC_RETRY): no FSRS rating yet
    ev1_id = uuid.uuid4()
    r1 = await async_client.post(
        "/v1/practice/submit",
        json={
            "learner_id": str(learner_id),
            "problem_instance_id": problem_id,
            "raw_input": "999999",
            "response_time_ms": 1200,
            "event_id": str(ev1_id),
            "client_timestamp": utc_now().isoformat(),
        },
    )
    assert r1.status_code == 200
    assert r1.json()["fsm_state"] == FSMStateEnum.S1_SOCRATIC_RETRY.value
    ev1_row = await db_session.get(FSRSReviewEvent, ev1_id)
    assert ev1_row is not None and ev1_row.fsrs_rating is None
    await db_session.refresh(st_row)
    assert st_row.fsrs_stability == 20.0

    # Attempt 2 (S1 miss -> S4_DOWNGRADE_L1): FSRS rating=1 lapse decay + REMEDIATION next_problem
    ev2_id = uuid.uuid4()
    r2 = await async_client.post(
        "/v1/practice/submit",
        json={
            "learner_id": str(learner_id),
            "problem_instance_id": problem_id,
            "raw_input": "888888",
            "response_time_ms": 1400,
            "event_id": str(ev2_id),
            "client_timestamp": utc_now().isoformat(),
        },
    )
    assert r2.status_code == 200
    body2 = r2.json()
    assert body2["fsm_state"] == FSMStateEnum.S4_DOWNGRADE_L1.value
    assert body2["next_problem"] is not None
    assert body2["next_problem"]["task_type"] == "REMEDIATION"

    ev2_row = await db_session.get(FSRSReviewEvent, ev2_id)
    assert ev2_row is not None
    assert ev2_row.fsrs_rating == 1

    await db_session.refresh(st_row)
    assert st_row.status == NodeStatusEnum.MASTERED.value
    assert st_row.fsrs_stability < 5.0
    assert st_row.fsrs_difficulty > 5.0
    assert st_row.last_reviewed_at is not None
    assert st_row.next_due_at is not None
    due_utc = (
        st_row.next_due_at.replace(tzinfo=UTC)
        if st_row.next_due_at.tzinfo is None
        else st_row.next_due_at
    )
    last_utc = (
        st_row.last_reviewed_at.replace(tzinfo=UTC)
        if st_row.last_reviewed_at.tzinfo is None
        else st_row.last_reviewed_at
    )
    assert (due_utc - last_utc) < timedelta(days=5.0)

    # Confirm the lapsed node resurfaces quickly in the overdue REVIEW queue after just 2 days
    future_due = get_due_review_node_ids(
        caps_graph,
        {"gr9_num_001": st_row},
        get_effective_grade_ceilings(9, []),
        last_utc + timedelta(days=2),
        compiled_only=True,
    )
    assert "gr9_num_001" in future_due
