"""Batch 1A (P0.1) tests: Mastery Integrity, Replay Lockout, Server Timestamps, XP/FIRe, HINT_ASSISTED, Guards & Streaks."""

from __future__ import annotations

import uuid
from datetime import UTC, date, datetime, timedelta

import pytest
from app.adaptive.perseverance_fsm import (
    XP_PENALTY_OR_INTERCEPT,
    XP_S0_UNASSISTED_PASS,
    XP_S3_TRANSFER_PASS,
    XP_SCAFFOLDED_OR_L1_PASS,
    MasteryPolicy,
    advance_perseverance_fsm,
    compute_kp_mastery_state,
    get_mastery_policy_for_node,
)
from app.api.practice import (
    HINT_ASSISTED_REASON_CODE,
    SAST_TZ,
    _load_kp_mastery,
    compute_streak,
)
from app.curriculum.graph import ImmutableCAPSGraph
from app.db.models import (
    ActiveProblemSession,
    EvaluationStatusEnum,
    FSMStateEnum,
    FSRSReviewEvent,
    LearnerNodeState,
    NodeStatusEnum,
    Profile,
    utc_now,
)
from httpx import AsyncClient
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession


async def _setup_learner(
    db: AsyncSession,
    *,
    enrolled_grade: int = 9,
    unlock_nodes: tuple[str, ...] = (),
) -> uuid.UUID:
    learner_id = uuid.uuid4()
    db.add(
        Profile(
            id=learner_id,
            display_name="P0.1 Tester",
            enrolled_grade=enrolled_grade,
            total_xp=0,
        )
    )
    for nid in unlock_nodes:
        db.add(
            LearnerNodeState(
                learner_id=learner_id,
                node_id=nid,
                status=NodeStatusEnum.UNLOCKED.value,
            )
        )
    await db.commit()
    return learner_id


async def _get_canonical_raw_input(client: AsyncClient, problem_id: str) -> str:
    resp = await client.get(
        "/v1/practice/inspector/answer",
        params={"problem_instance_id": problem_id},
    )
    assert resp.status_code == 200
    return str(resp.json()["raw_input"])


# ---------------------------------------------------------------------------
# 1. Completed & Expired Session Replay Lockout (HTTP 409)
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_completed_and_expired_session_replay_rejected_with_409(
    async_client: AsyncClient,
    db_session: AsyncSession,
) -> None:
    """Replaying a COMPLETED or expired session with a fresh event_id returns 409 with zero XP/event inflation."""
    learner_id = await _setup_learner(db_session, unlock_nodes=("gr9_fin_001",))

    next_resp = await async_client.get(
        "/v1/practice/next",
        params={
            "learner_id": str(learner_id),
            "node_id": "gr9_fin_001",
            "cognitive_level": 1,
            "seed": 1,
        },
    )
    assert next_resp.status_code == 200
    pid = next_resp.json()["problem_instance_id"]
    answer = await _get_canonical_raw_input(async_client, pid)

    # First submit succeeds -> S0_ACTIVE -> COMPLETED (+15 XP)
    ev1 = uuid.uuid4()
    r1 = await async_client.post(
        "/v1/practice/submit",
        json={
            "learner_id": str(learner_id),
            "problem_instance_id": pid,
            "raw_input": answer,
            "response_time_ms": 2000,
            "event_id": str(ev1),
            "client_timestamp": utc_now().isoformat(),
        },
    )
    assert r1.status_code == 200
    assert r1.json()["evaluation_status"] == EvaluationStatusEnum.CORRECT.value
    assert r1.json()["fsm_state"] == FSMStateEnum.COMPLETED.value
    assert r1.json()["xp_delta"] == 15
    assert r1.json()["total_xp"] == 15

    # Idempotent replay of the exact same event_id still returns 200 without inflating XP
    r_dup = await async_client.post(
        "/v1/practice/submit",
        json={
            "learner_id": str(learner_id),
            "problem_instance_id": pid,
            "raw_input": answer,
            "response_time_ms": 2000,
            "event_id": str(ev1),
            "client_timestamp": utc_now().isoformat(),
        },
    )
    assert r_dup.status_code == 200
    assert r_dup.json()["total_xp"] == 15

    # Replay of the COMPLETED session with a fresh event_id -> 409 Conflict
    ev2 = uuid.uuid4()
    r_replay = await async_client.post(
        "/v1/practice/submit",
        json={
            "learner_id": str(learner_id),
            "problem_instance_id": pid,
            "raw_input": answer,
            "response_time_ms": 1500,
            "event_id": str(ev2),
            "client_timestamp": utc_now().isoformat(),
        },
    )
    assert r_replay.status_code == 409
    assert r_replay.json()["detail"] == "Practice session is already completed or expired."

    # Verify zero new FSRSReviewEvent, zero XP inflation, and streak stays 1
    ev_count = await db_session.scalar(
        select(func.count()).select_from(FSRSReviewEvent).where(
            FSRSReviewEvent.learner_id == learner_id
        )
    )
    assert ev_count == 1
    profile = await db_session.get(Profile, learner_id)
    assert profile is not None and profile.total_xp == 15
    node_state = await db_session.get(LearnerNodeState, (learner_id, "gr9_fin_001"))
    assert node_state is not None and node_state.consecutive_unassisted_passes == 1

    # Expired session also rejected with 409 Conflict
    next2 = await async_client.get(
        "/v1/practice/next",
        params={
            "learner_id": str(learner_id),
            "node_id": "gr9_fin_001",
            "cognitive_level": 1,
            "seed": 2,
        },
    )
    assert next2.status_code == 200
    exp_pid = uuid.UUID(next2.json()["problem_instance_id"])
    exp_sess = await db_session.get(ActiveProblemSession, exp_pid)
    assert exp_sess is not None
    exp_sess.expires_at = utc_now() - timedelta(minutes=5)
    await db_session.commit()

    r_exp = await async_client.post(
        "/v1/practice/submit",
        json={
            "learner_id": str(learner_id),
            "problem_instance_id": str(exp_pid),
            "raw_input": "999",
            "response_time_ms": 1000,
            "event_id": str(uuid.uuid4()),
            "client_timestamp": utc_now().isoformat(),
        },
    )
    assert r_exp.status_code == 409
    assert r_exp.json()["detail"] == "Practice session is already completed or expired."


# ---------------------------------------------------------------------------
# 2. Parent Session Marked COMPLETED on Child Spawn (S1 / S4) -> 409 on Replay
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_parent_session_locked_out_after_child_spawns(
    async_client: AsyncClient,
    db_session: AsyncSession,
) -> None:
    """Spawning sibling (S3), remediation (S4), or fresh rep (S0) marks the parent session COMPLETED (409 on replay)."""
    learner_id = await _setup_learner(db_session, unlock_nodes=("gr9_fin_001",))

    # Path A: S0 miss -> S1 correct spawns sibling_session (S3) -> parent locked out (409)
    n1 = await async_client.get(
        "/v1/practice/next",
        params={"learner_id": str(learner_id), "node_id": "gr9_fin_001", "cognitive_level": 1, "seed": 1},
    )
    assert n1.status_code == 200
    pid_a = n1.json()["problem_instance_id"]
    ans_a = await _get_canonical_raw_input(async_client, pid_a)

    miss_a = await async_client.post(
        "/v1/practice/submit",
        json={
            "learner_id": str(learner_id),
            "problem_instance_id": pid_a,
            "raw_input": "999999",
            "response_time_ms": 1200,
            "event_id": str(uuid.uuid4()),
            "client_timestamp": utc_now().isoformat(),
        },
    )
    assert miss_a.status_code == 200
    assert miss_a.json()["fsm_state"] == FSMStateEnum.S0_ACTIVE.value
    assert miss_a.json()["retry_fork_active"] is True
    assert miss_a.json()["slip_retry_available"] is True

    pass_s1 = await async_client.post(
        "/v1/practice/submit",
        json={
            "learner_id": str(learner_id),
            "problem_instance_id": pid_a,
            "raw_input": ans_a,
            "response_time_ms": 1500,
            "event_id": str(uuid.uuid4()),
            "client_timestamp": utc_now().isoformat(),
        },
    )
    assert pass_s1.status_code == 200
    assert pass_s1.json()["fsm_state"] == FSMStateEnum.S3_TRANSFER_PROBLEM.value
    assert pass_s1.json()["xp_delta"] == 5
    assert pass_s1.json()["next_problem"] is not None

    parent_a = await db_session.get(ActiveProblemSession, uuid.UUID(pid_a))
    assert parent_a is not None and parent_a.fsm_state == FSMStateEnum.COMPLETED.value

    replay_a = await async_client.post(
        "/v1/practice/submit",
        json={
            "learner_id": str(learner_id),
            "problem_instance_id": pid_a,
            "raw_input": ans_a,
            "response_time_ms": 1000,
            "event_id": str(uuid.uuid4()),
            "client_timestamp": utc_now().isoformat(),
        },
    )
    assert replay_a.status_code == 409

    # Path B: S0 miss -> S1 miss spawns l1_session (S4) -> parent locked out (409)
    # Then S4 correct spawns l2_session (S0) -> l1_session locked out (409)
    n2 = await async_client.get(
        "/v1/practice/next",
        params={"learner_id": str(learner_id), "node_id": "gr9_fin_001", "cognitive_level": 1, "seed": 3},
    )
    assert n2.status_code == 200
    pid_b = n2.json()["problem_instance_id"]

    for _ in range(2):
        r_miss = await async_client.post(
            "/v1/practice/submit",
            json={
                "learner_id": str(learner_id),
                "problem_instance_id": pid_b,
                "raw_input": "999999",
                "response_time_ms": 1000,
                "event_id": str(uuid.uuid4()),
                "client_timestamp": utc_now().isoformat(),
            },
        )
        assert r_miss.status_code == 200

    assert r_miss.json()["fsm_state"] == FSMStateEnum.S4_DOWNGRADE_L1.value
    l1_pid = r_miss.json()["next_problem"]["problem_instance_id"]

    parent_b = await db_session.get(ActiveProblemSession, uuid.UUID(pid_b))
    assert parent_b is not None and parent_b.fsm_state == FSMStateEnum.COMPLETED.value

    replay_b = await async_client.post(
        "/v1/practice/submit",
        json={
            "learner_id": str(learner_id),
            "problem_instance_id": pid_b,
            "raw_input": "999999",
            "response_time_ms": 1000,
            "event_id": str(uuid.uuid4()),
            "client_timestamp": utc_now().isoformat(),
        },
    )
    assert replay_b.status_code == 409

    # Now answer l1_session (S4) correctly -> spawns l2_session (S0) and marks l1_session COMPLETED
    ans_l1 = await _get_canonical_raw_input(async_client, l1_pid)
    r_l1_ok = await async_client.post(
        "/v1/practice/submit",
        json={
            "learner_id": str(learner_id),
            "problem_instance_id": l1_pid,
            "raw_input": ans_l1,
            "response_time_ms": 1400,
            "event_id": str(uuid.uuid4()),
            "client_timestamp": utc_now().isoformat(),
        },
    )
    assert r_l1_ok.status_code == 200
    assert r_l1_ok.json()["fsm_state"] == FSMStateEnum.S0_ACTIVE.value
    assert r_l1_ok.json()["xp_delta"] == 5
    assert r_l1_ok.json()["next_problem"] is not None

    l1_row = await db_session.get(ActiveProblemSession, uuid.UUID(l1_pid))
    assert l1_row is not None and l1_row.fsm_state == FSMStateEnum.COMPLETED.value

    replay_l1 = await async_client.post(
        "/v1/practice/submit",
        json={
            "learner_id": str(learner_id),
            "problem_instance_id": l1_pid,
            "raw_input": ans_l1,
            "response_time_ms": 1000,
            "event_id": str(uuid.uuid4()),
            "client_timestamp": utc_now().isoformat(),
        },
    )
    assert replay_l1.status_code == 409


# ---------------------------------------------------------------------------
# 3. multi_part_scenario soft_decrement & _load_kp_mastery Deduplication
# ---------------------------------------------------------------------------


def test_compute_kp_mastery_state_deduplicates_per_problem_instance_id() -> None:
    """Same problem_instance_id never increments twice or double-applies soft_decrement; None stays compatible."""
    multi_policy = MasteryPolicy("multi_part_scenario", 3, "soft_decrement", 2)
    p1, p2, p3 = uuid.uuid4(), uuid.uuid4(), uuid.uuid4()

    # 2 unassisted passes, then p3 has S0 miss + S1 assisted pass -> soft_decrement ONCE (2 -> 1, NOT 0)
    st = compute_kp_mastery_state(
        [
            (EvaluationStatusEnum.CORRECT.value, FSMStateEnum.COMPLETED.value, p1),
            (EvaluationStatusEnum.CORRECT.value, FSMStateEnum.COMPLETED.value, p2),
            (EvaluationStatusEnum.INCORRECT.value, FSMStateEnum.S1_SOCRATIC_RETRY.value, p3),
            (EvaluationStatusEnum.CORRECT.value, FSMStateEnum.S3_TRANSFER_PROBLEM.value, p3),
        ],
        mastery_policy=multi_policy,
    )
    assert st.streak == 1
    assert st.required == 3
    assert st.mastered is False

    # Duplicate CORRECT/COMPLETED rows for the same problem_instance_id only count ONCE
    dup_st = compute_kp_mastery_state(
        [
            (EvaluationStatusEnum.CORRECT.value, FSMStateEnum.COMPLETED.value, p1),
            (EvaluationStatusEnum.CORRECT.value, FSMStateEnum.COMPLETED.value, p1),
            (EvaluationStatusEnum.CORRECT.value, FSMStateEnum.COMPLETED.value, p1),
        ],
        mastery_policy=multi_policy,
    )
    assert dup_st.streak == 1
    assert dup_st.mastered is False

    # Legacy rows with problem_instance_id=None remain backwards-compatible
    legacy_st = compute_kp_mastery_state(
        [
            (EvaluationStatusEnum.CORRECT.value, FSMStateEnum.COMPLETED.value, None),
            (EvaluationStatusEnum.CORRECT.value, FSMStateEnum.COMPLETED.value, None),
            (EvaluationStatusEnum.CORRECT.value, FSMStateEnum.COMPLETED.value, None),
        ],
        mastery_policy=multi_policy,
    )
    assert legacy_st.streak == 3
    assert legacy_st.mastered is True


@pytest.mark.asyncio
async def test_multi_part_scenario_live_s0_miss_plus_s1_pass_soft_decrements_once(
    async_client: AsyncClient,
    db_session: AsyncSession,
) -> None:
    """End-to-end on gr9_fin_003 (multi_part_scenario): 2 passes -> S0 miss + S1 pass leaves KP streak at 1, not 0."""
    learner_id = await _setup_learner(db_session, unlock_nodes=("gr9_fin_003",))

    # Earn streak = 2 via two unassisted S0 passes on gr9_fin_003 KP 1
    for seed in (1, 2):
        nxt = await async_client.get(
            "/v1/practice/next",
            params={
                "learner_id": str(learner_id),
                "node_id": "gr9_fin_003",
                "cognitive_level": 1,
                "seed": seed,
            },
        )
        assert nxt.status_code == 200
        pid = nxt.json()["problem_instance_id"]
        ans = await _get_canonical_raw_input(async_client, pid)
        sub = await async_client.post(
            "/v1/practice/submit",
            json={
                "learner_id": str(learner_id),
                "problem_instance_id": pid,
                "raw_input": ans,
                "response_time_ms": 3000,
                "event_id": str(uuid.uuid4()),
                "client_timestamp": utc_now().isoformat(),
            },
        )
        assert sub.status_code == 200
        assert sub.json()["evaluation_status"] == EvaluationStatusEnum.CORRECT.value

    # Problem 3: S0 miss -> S1 assisted pass (same problem_instance_id)
    nxt3 = await async_client.get(
        "/v1/practice/next",
        params={
            "learner_id": str(learner_id),
            "node_id": "gr9_fin_003",
            "cognitive_level": 1,
            "seed": 3,
        },
    )
    assert nxt3.status_code == 200
    pid3 = nxt3.json()["problem_instance_id"]
    ans3 = await _get_canonical_raw_input(async_client, pid3)

    wrong_input = "; ".join(["999999"] * max(1, int(nxt3.json()["expected_arity"])))
    miss3 = await async_client.post(
        "/v1/practice/submit",
        json={
            "learner_id": str(learner_id),
            "problem_instance_id": pid3,
            "raw_input": wrong_input,
            "response_time_ms": 2000,
            "event_id": str(uuid.uuid4()),
            "client_timestamp": utc_now().isoformat(),
        },
    )
    assert miss3.status_code == 200
    assert miss3.json()["fsm_state"] == FSMStateEnum.S0_ACTIVE.value
    assert miss3.json()["retry_fork_active"] is True
    assert miss3.json()["slip_retry_available"] is True

    retry3 = await async_client.post(
        "/v1/practice/submit",
        json={
            "learner_id": str(learner_id),
            "problem_instance_id": pid3,
            "raw_input": ans3,
            "response_time_ms": 2100,
            "event_id": str(uuid.uuid4()),
            "client_timestamp": utc_now().isoformat(),
        },
    )
    assert retry3.status_code == 200
    assert retry3.json()["fsm_state"] == FSMStateEnum.S3_TRANSFER_PROBLEM.value

    kp_map = await _load_kp_mastery(db_session, learner_id, ["gr9_fin_003"])
    kp1_state = kp_map["gr9_fin_003"][1]
    assert kp1_state.streak == 1, f"Expected soft_decrement once (2 -> 1), got {kp1_state.streak}"
    assert kp1_state.required == 3


# ---------------------------------------------------------------------------
# 4. Server-Authoritative Timestamps Ignore Spoofed client_timestamp
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_server_authoritative_timestamps_ignore_backdated_and_future_client_clock(
    async_client: AsyncClient,
    db_session: AsyncSession,
) -> None:
    """Backdated or future client_timestamp cannot spoof FSRS review_time, FIRe 24h gate, or dashboard dates."""
    learner_id = await _setup_learner(db_session, unlock_nodes=("gr9_fin_001",))
    # Seed prerequisite gr9_rat_001 reviewed 1 hour ago (< 24h FIRe gate) with buffer 0.9
    recent_time = utc_now() - timedelta(hours=1)
    db_session.add(
        LearnerNodeState(
            learner_id=learner_id,
            node_id="gr9_rat_001",
            status=NodeStatusEnum.MASTERED.value,
            fsrs_stability=10.0,
            fsrs_difficulty=5.0,
            last_reviewed_at=recent_time,
            next_due_at=recent_time + timedelta(days=10),
            implicit_credit_buffer=0.9,
            consecutive_unassisted_passes=5,
        )
    )
    await db_session.commit()

    nxt = await async_client.get(
        "/v1/practice/next",
        params={"learner_id": str(learner_id), "node_id": "gr9_fin_001", "cognitive_level": 1, "seed": 1},
    )
    assert nxt.status_code == 200
    pid = nxt.json()["problem_instance_id"]
    ans = await _get_canonical_raw_input(async_client, pid)

    # Attempt to spoof client_timestamp 10 years in the future to bypass FIRe 24h gate
    future_client_ts = datetime(2036, 5, 1, 12, 0, tzinfo=UTC)
    ev_future = uuid.uuid4()
    before_req = utc_now()
    r1 = await async_client.post(
        "/v1/practice/submit",
        json={
            "learner_id": str(learner_id),
            "problem_instance_id": pid,
            "raw_input": ans,
            "response_time_ms": 2000,
            "event_id": str(ev_future),
            "client_timestamp": future_client_ts.isoformat(),
        },
    )
    after_req = utc_now()
    assert r1.status_code == 200

    ev_row = await db_session.get(FSRSReviewEvent, ev_future)
    assert ev_row is not None
    srv_ts = ev_row.server_received_at
    if srv_ts.tzinfo is None:
        srv_ts = srv_ts.replace(tzinfo=UTC)
    assert before_req - timedelta(seconds=2) <= srv_ts <= after_req + timedelta(seconds=2)

    # Node state last_reviewed_at must be server_now, NOT 2036
    fin_state = await db_session.get(LearnerNodeState, (learner_id, "gr9_fin_001"))
    assert fin_state is not None and fin_state.last_reviewed_at is not None
    last_rev = fin_state.last_reviewed_at
    if last_rev.tzinfo is None:
        last_rev = last_rev.replace(tzinfo=UTC)
    assert last_rev.year == before_req.year

    # Ancestor FIRe 24h gate MUST NOT have been bypassed by future client_timestamp
    rat_state = await db_session.get(LearnerNodeState, (learner_id, "gr9_rat_001"))
    assert rat_state is not None
    assert rat_state.fsrs_stability == pytest.approx(10.0)

    # Also test backdated client_timestamp (year 2020) still attributes dashboard XP to today SAST
    nxt2 = await async_client.get(
        "/v1/practice/next",
        params={"learner_id": str(learner_id), "node_id": "gr9_fin_001", "cognitive_level": 1, "seed": 2},
    )
    pid2 = nxt2.json()["problem_instance_id"]
    ans2 = await _get_canonical_raw_input(async_client, pid2)
    r2 = await async_client.post(
        "/v1/practice/submit",
        json={
            "learner_id": str(learner_id),
            "problem_instance_id": pid2,
            "raw_input": ans2,
            "response_time_ms": 1800,
            "event_id": str(uuid.uuid4()),
            "client_timestamp": datetime(2020, 1, 1, 8, 0, tzinfo=UTC).isoformat(),
        },
    )
    assert r2.status_code == 200

    dash_resp = await async_client.get(
        "/v1/practice/dashboard",
        params={"learner_id": str(learner_id)},
    )
    assert dash_resp.status_code == 200
    dash = dash_resp.json()
    assert dash["today_xp"] == 30  # 15 + 15 attributed to today SAST via server_received_at
    assert dash["streak_days"] == 1


# ---------------------------------------------------------------------------
# 5. Rebalanced XP (S0=15, S1=5, S3=10) & FIRe Credit on S3 Transfer Pass
# ---------------------------------------------------------------------------


def test_xp_constants_and_s3_transfer_triggers_fire_implicit_credit(
    caps_graph: ImmutableCAPSGraph,
) -> None:
    """XP constants match S0=15, S1/L1=5, S3=10, penalty=0; S3 pass propagates weighted FIRe credit."""
    assert XP_S0_UNASSISTED_PASS == 15
    assert XP_SCAFFOLDED_OR_L1_PASS == 5
    assert XP_S3_TRANSFER_PASS == 10
    assert XP_PENALTY_OR_INTERCEPT == 0

    learner_id = uuid.uuid4()
    now = utc_now()
    # gr9_rat_001 -(fire_credit_weight=0.25)-> gr9_fin_001 => FIRe credit = 0.5 * 0.25 = 0.125 per pass
    anc_state = LearnerNodeState(
        learner_id=learner_id,
        node_id="gr9_rat_001",
        status=NodeStatusEnum.MASTERED.value,
        fsrs_stability=10.0,
        fsrs_difficulty=5.0,
        last_reviewed_at=now - timedelta(hours=48),
        next_due_at=now + timedelta(days=10),
        implicit_credit_buffer=0.0,
        consecutive_unassisted_passes=5,
    )
    fin_state = LearnerNodeState(
        learner_id=learner_id,
        node_id="gr9_fin_001",
        status=NodeStatusEnum.IN_PROGRESS.value,
        fsrs_stability=0.0,
        fsrs_difficulty=5.0,
        consecutive_unassisted_passes=0,
    )
    s3_session = ActiveProblemSession(
        problem_instance_id=uuid.uuid4(),
        learner_id=learner_id,
        node_id="gr9_fin_001",
        cognitive_level=1,
        fsm_state=FSMStateEnum.S3_TRANSFER_PROBLEM.value,
        socratic_step_index=0,
        error_count_in_state=0,
        seed_parameters={},
        canonical_solution_server_only={},
        required_ast_form="ANY_EQUIVALENT",
    )

    res = advance_perseverance_fsm(
        session=s3_session,
        node_state=fin_state,
        eval_status=EvaluationStatusEnum.CORRECT,
        graph=caps_graph,
        ancestor_states={"gr9_rat_001": anc_state},
        review_time=now,
    )
    assert res.next_fsm_state == FSMStateEnum.COMPLETED
    assert res.xp_awarded == 10
    assert res.fsrs_rating == 3
    assert anc_state.implicit_credit_buffer == pytest.approx(0.125)


# ---------------------------------------------------------------------------
# 6. hint_assisted=True on S0, S3, and EUCLIDEAN_INLINE_PROOF
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_hint_assisted_on_s0_s3_and_euclidean_proof(
    async_client: AsyncClient,
    db_session: AsyncSession,
) -> None:
    """hint_assisted=True on S0, S3, and Euclidean proofs awards 5 XP, spawns transfer, and never increments streak."""
    learner_id = await _setup_learner(
        db_session,
        enrolled_grade=10,
        unlock_nodes=("gr9_fin_001", "gr10_geo_002"),
    )

    # A. S0 with hint_assisted=True -> 5 XP, S3_TRANSFER_PROBLEM, counted_for_mastery=False, hint_assisted persisted
    n_s0 = await async_client.get(
        "/v1/practice/next",
        params={"learner_id": str(learner_id), "node_id": "gr9_fin_001", "cognitive_level": 1, "seed": 1},
    )
    assert n_s0.status_code == 200
    pid_s0 = n_s0.json()["problem_instance_id"]
    ans_s0 = await _get_canonical_raw_input(async_client, pid_s0)

    ev_s0 = uuid.uuid4()
    r_s0 = await async_client.post(
        "/v1/practice/submit",
        json={
            "learner_id": str(learner_id),
            "problem_instance_id": pid_s0,
            "raw_input": ans_s0,
            "hint_assisted": True,
            "response_time_ms": 2500,
            "event_id": str(ev_s0),
            "client_timestamp": utc_now().isoformat(),
        },
    )
    assert r_s0.status_code == 200
    d_s0 = r_s0.json()
    assert d_s0["evaluation_status"] == EvaluationStatusEnum.CORRECT.value
    assert d_s0["fsm_state"] == FSMStateEnum.S3_TRANSFER_PROBLEM.value
    assert d_s0["xp_delta"] == 5
    assert d_s0["counted_for_mastery"] is False
    assert d_s0["next_problem"] is not None
    assert d_s0["next_problem"]["fsm_state"] == FSMStateEnum.S3_TRANSFER_PROBLEM.value

    ev_s0_row = await db_session.get(FSRSReviewEvent, ev_s0)
    assert ev_s0_row is not None and ev_s0_row.hint_assisted is True

    # B. Now answer the spawned S3_TRANSFER_PROBLEM with hint_assisted=True -> ALSO 5 XP, not 10 XP, no streak!
    pid_s3 = d_s0["next_problem"]["problem_instance_id"]
    ans_s3 = await _get_canonical_raw_input(async_client, pid_s3)

    ev_s3 = uuid.uuid4()
    r_s3 = await async_client.post(
        "/v1/practice/submit",
        json={
            "learner_id": str(learner_id),
            "problem_instance_id": pid_s3,
            "raw_input": ans_s3,
            "hint_assisted": True,
            "response_time_ms": 2400,
            "event_id": str(ev_s3),
            "client_timestamp": utc_now().isoformat(),
        },
    )
    assert r_s3.status_code == 200
    d_s3 = r_s3.json()
    assert d_s3["evaluation_status"] == EvaluationStatusEnum.CORRECT.value
    assert d_s3["fsm_state"] == FSMStateEnum.S3_TRANSFER_PROBLEM.value
    assert d_s3["xp_delta"] == 5
    assert d_s3["counted_for_mastery"] is False
    assert d_s3["next_problem"] is not None

    ev_s3_row = await db_session.get(FSRSReviewEvent, ev_s3)
    assert ev_s3_row is not None and ev_s3_row.hint_assisted is True

    # Backwards-compatible reason_code="HINT_ASSISTED" on spawned S3 also treated as hint_assisted
    pid_s3_compat = d_s3["next_problem"]["problem_instance_id"]
    ans_s3_compat = await _get_canonical_raw_input(async_client, pid_s3_compat)
    ev_compat = uuid.uuid4()
    r_compat = await async_client.post(
        "/v1/practice/submit",
        json={
            "learner_id": str(learner_id),
            "problem_instance_id": pid_s3_compat,
            "raw_input": ans_s3_compat,
            "reason_code": HINT_ASSISTED_REASON_CODE,
            "response_time_ms": 2000,
            "event_id": str(ev_compat),
            "client_timestamp": utc_now().isoformat(),
        },
    )
    assert r_compat.status_code == 200
    assert r_compat.json()["xp_delta"] == 5
    assert r_compat.json()["counted_for_mastery"] is False
    ev_compat_row = await db_session.get(FSRSReviewEvent, ev_compat)
    assert ev_compat_row is not None and ev_compat_row.hint_assisted is True

    # Unassisted streak on gr9_fin_001 KP 1 must still be 0
    kp_fin = (await _load_kp_mastery(db_session, learner_id, ["gr9_fin_001"]))["gr9_fin_001"][1]
    assert kp_fin.streak == 0

    # C. EUCLIDEAN_INLINE_PROOF (gr10_geo_002) with DBE reason_code + hint_assisted=True
    n_geo = await async_client.get(
        "/v1/practice/next",
        params={"learner_id": str(learner_id), "node_id": "gr10_geo_002", "cognitive_level": 1, "seed": 1},
    )
    assert n_geo.status_code == 200
    pid_geo = n_geo.json()["problem_instance_id"]

    ev_geo = uuid.uuid4()
    r_geo = await async_client.post(
        "/v1/practice/submit",
        json={
            "learner_id": str(learner_id),
            "problem_instance_id": pid_geo,
            "raw_input": "A1 = D1",
            "reason_code": "ALT_ANGLES_PARALLEL",
            "hint_assisted": True,
            "response_time_ms": 3100,
            "event_id": str(ev_geo),
            "client_timestamp": utc_now().isoformat(),
        },
    )
    assert r_geo.status_code == 200
    d_geo = r_geo.json()
    assert d_geo["evaluation_status"] == EvaluationStatusEnum.CORRECT.value
    assert d_geo["verified_proof_line"] is not None
    assert d_geo["fsm_state"] == FSMStateEnum.S3_TRANSFER_PROBLEM.value
    assert d_geo["xp_delta"] == 5
    assert d_geo["counted_for_mastery"] is False

    ev_geo_row = await db_session.get(FSRSReviewEvent, ev_geo)
    assert ev_geo_row is not None and ev_geo_row.hint_assisted is True
    kp_geo = (await _load_kp_mastery(db_session, learner_id, ["gr10_geo_002"]))["gr10_geo_002"][1]
    assert kp_geo.streak == 0


# ---------------------------------------------------------------------------
# 7. Locked-Node & Grade-Ceiling Guards (HTTP 403)
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_locked_node_and_grade_ceiling_guards_return_403(
    async_client: AsyncClient,
    db_session: AsyncSession,
) -> None:
    """Direct /v1/practice/next?node_id=... and /v1/practice/submit reject LOCKED or above-ceiling nodes with 403."""
    learner_id = await _setup_learner(db_session, enrolled_grade=9)

    # 1. Direct /v1/practice/next on a LOCKED node (gr9_fin_001 requires gr9_rat_001) -> 403
    r_locked_next = await async_client.get(
        "/v1/practice/next",
        params={"learner_id": str(learner_id), "node_id": "gr9_fin_001", "cognitive_level": 1, "seed": 1},
    )
    assert r_locked_next.status_code == 403
    assert (
        r_locked_next.json()["detail"]
        == "This topic is currently locked. Complete its prerequisites first."
    )

    # 2. Direct /v1/practice/submit against a pre-existing session on a LOCKED node -> 403
    forged_session = ActiveProblemSession(
        problem_instance_id=uuid.uuid4(),
        learner_id=learner_id,
        node_id="gr9_fin_001",
        cognitive_level=1,
        fsm_state=FSMStateEnum.S0_ACTIVE.value,
        socratic_step_index=0,
        error_count_in_state=0,
        seed_parameters={"seed": 1},
        canonical_solution_server_only={"canonical_expr_strings": ["10"]},
        required_ast_form="ANY_EQUIVALENT",
    )
    db_session.add(forged_session)
    await db_session.commit()

    r_locked_sub = await async_client.post(
        "/v1/practice/submit",
        json={
            "learner_id": str(learner_id),
            "problem_instance_id": str(forged_session.problem_instance_id),
            "raw_input": "10",
            "response_time_ms": 1000,
            "event_id": str(uuid.uuid4()),
            "client_timestamp": utc_now().isoformat(),
        },
    )
    assert r_locked_sub.status_code == 403
    assert (
        r_locked_sub.json()["detail"]
        == "This topic is currently locked. Complete its prerequisites first."
    )

    # 3. Grade ceiling guard: Grade 9 learner cannot access a Grade 10 node even if marked UNLOCKED
    geo10_state = await db_session.get(LearnerNodeState, (learner_id, "gr10_geo_002"))
    assert geo10_state is not None
    geo10_state.status = NodeStatusEnum.UNLOCKED.value
    await db_session.commit()

    r_ceiling = await async_client.get(
        "/v1/practice/next",
        params={"learner_id": str(learner_id), "node_id": "gr10_geo_002", "cognitive_level": 1, "seed": 1},
    )
    assert r_ceiling.status_code == 403

    # 4. Inspector learner UUID is still permitted
    inspector_id = "00000000-0000-4000-8000-000000000042"
    r_insp = await async_client.get(
        "/v1/practice/next",
        params={"learner_id": inspector_id, "node_id": "gr9_fin_001", "cognitive_level": 1, "seed": 1},
    )
    assert r_insp.status_code == 200


# ---------------------------------------------------------------------------
# 8. Dashboard LOCKED_MASTERY_RULES Targets & Hardened Streak + 6-Day Protector
# ---------------------------------------------------------------------------


def test_compute_streak_weekend_grace_and_6_day_protector() -> None:
    """compute_streak honours passive weekend grace and 1 earned weekday protector per 6 consecutive active days."""
    # Reference calendar: 2026-12-07 is a Monday
    mon1 = date(2026, 12, 7)

    # 1. Weekend grace: active Fri (Dec 11) + Mon (Dec 14) -> 2 days, freeze active
    fri1 = mon1 + timedelta(days=4)
    mon2 = mon1 + timedelta(days=7)
    assert compute_streak({fri1, mon2}, today_date=mon2) == (2, True)

    # 2. Only 5 consecutive active weekdays (Mon1..Fri1), miss Mon2, active Tue2 -> streak resets to 1
    five_days = {mon1 + timedelta(days=i) for i in range(5)}
    tue2 = mon2 + timedelta(days=1)
    assert compute_streak(five_days | {tue2}, today_date=tue2) == (1, False)

    # 3. 6 consecutive active days (Mon1..Fri1 + Mon2), miss Tue2, active Wed2 -> 6-day protector bridges Tue2!
    six_days = five_days | {mon2}
    wed2 = mon2 + timedelta(days=2)
    assert compute_streak(six_days | {wed2}, today_date=wed2) == (7, True)

    # 4. 6 consecutive active days, miss 2 consecutive weekdays (Tue2 & Wed2), active Thu2 -> resets to 1
    thu2 = mon2 + timedelta(days=3)
    assert compute_streak(six_days | {thu2}, today_date=thu2) == (1, False)

    # 5. Today still open after protector bridged yesterday (Tue2 missed, today Wed2 inactive yet) -> stays 6
    assert compute_streak(six_days, today_date=wed2) == (6, True)

    # 6. Empty active_dates -> (0, False) even on a weekend
    sat1 = mon1 + timedelta(days=5)
    assert compute_streak(set(), today_date=sat1) == (0, False)


@pytest.mark.asyncio
async def test_dashboard_mastery_targets_and_zero_xp_noise_ignored_for_streak(
    async_client: AsyncClient,
    db_session: AsyncSession,
) -> None:
    """Dashboard targets match LOCKED_MASTERY_RULES (5 vs 3) and 0-XP INCORRECT/FORMAT_INTERCEPT noise does not create a streak."""
    learner_id = await _setup_learner(
        db_session,
        unlock_nodes=("gr9_fin_001", "gr9_fin_003"),
    )
    now = utc_now()

    # Record only 0-XP INCORRECT & FORMAT_INTERCEPT events on gr9_fin_001 and gr9_fin_003
    db_session.add_all(
        [
            FSRSReviewEvent(
                event_id=uuid.uuid4(),
                learner_id=learner_id,
                node_id="gr9_fin_001",
                problem_instance_id=uuid.uuid4(),
                cognitive_level=1,
                fsm_state=FSMStateEnum.S0_ACTIVE.value,
                raw_input="3.14",
                evaluation_status=EvaluationStatusEnum.FORMAT_INTERCEPT.value,
                fsrs_rating=None,
                xp_awarded=0,
                hint_assisted=False,
                response_time_ms=1000,
                client_timestamp=now,
                server_received_at=now,
            ),
            FSRSReviewEvent(
                event_id=uuid.uuid4(),
                learner_id=learner_id,
                node_id="gr9_fin_003",
                problem_instance_id=uuid.uuid4(),
                cognitive_level=1,
                fsm_state=FSMStateEnum.S1_SOCRATIC_RETRY.value,
                raw_input="wrong",
                evaluation_status=EvaluationStatusEnum.INCORRECT.value,
                fsrs_rating=None,
                xp_awarded=0,
                hint_assisted=False,
                response_time_ms=1500,
                client_timestamp=now,
                server_received_at=now,
            ),
        ]
    )
    await db_session.commit()

    dash_noise = await async_client.get(
        "/v1/practice/dashboard",
        params={"learner_id": str(learner_id)},
    )
    assert dash_noise.status_code == 200
    d_noise = dash_noise.json()
    # 0 XP / FORMAT_INTERCEPT / INCORRECT noise MUST NOT count as an active streak day
    assert d_noise["streak_days"] == 0
    assert d_noise["streak_freeze_active"] is False
    # Locked mastery targets: 5 for single_answer (gr9_fin_001), 3 for multi_part_scenario (gr9_fin_003)
    assert get_mastery_policy_for_node("gr9_fin_001").streak_required == 5
    assert get_mastery_policy_for_node("gr9_fin_003").streak_required == 3
    assert d_noise["kp_targets_by_node"]["gr9_fin_001"]["1"] == 5
    assert d_noise["kp_targets_by_node"]["gr9_fin_003"]["1"] == 3

    # Adding a genuine CORRECT / positive-XP event today SAST activates streak_days == 1
    today_sast = now.astimezone(SAST_TZ)
    db_session.add(
        FSRSReviewEvent(
            event_id=uuid.uuid4(),
            learner_id=learner_id,
            node_id="gr9_fin_001",
            problem_instance_id=uuid.uuid4(),
            cognitive_level=1,
            fsm_state=FSMStateEnum.COMPLETED.value,
            raw_input="100",
            evaluation_status=EvaluationStatusEnum.CORRECT.value,
            fsrs_rating=3,
            xp_awarded=15,
            hint_assisted=False,
            response_time_ms=1800,
            client_timestamp=today_sast.astimezone(UTC),
            server_received_at=today_sast.astimezone(UTC),
        )
    )
    await db_session.commit()

    dash_ok = await async_client.get(
        "/v1/practice/dashboard",
        params={"learner_id": str(learner_id)},
    )
    assert dash_ok.status_code == 200
    assert dash_ok.json()["streak_days"] == 1
