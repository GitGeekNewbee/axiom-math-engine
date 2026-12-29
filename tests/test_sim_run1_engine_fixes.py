"""Focused unit and API tests for Run 1 engine fixes:
- Fix #1: Within-pool back-to-back template cooldown + single-template identical-stem guard.
- Fix #2: Blank/malformed input guard + anti-farming progressive Socratic escalation.
- Clock helper inertness when AXIOM_SIM_CLOCK is unset and frontend API contract compatibility.
"""

from __future__ import annotations

import uuid
from datetime import UTC, datetime, timedelta
from types import SimpleNamespace

import pytest
from app.api.practice import (
    PracticeNextResponse,
    PracticeSubmitResponse,
    _detect_malformed_input,
    _generate_deduped_bundle,
    _select_progressive_socratic_prompt,
)
from app.core.clock import get_utc_now, is_sim_clock_enabled, set_sim_now
from app.db.models import (
    ActiveProblemSession,
    EvaluationStatusEnum,
    FSMStateEnum,
    LearnerNodeState,
    NodeStatusEnum,
    Profile,
    utc_now,
)
from httpx import AsyncClient
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession


async def _create_learner_with_unlocked_nodes(
    db_session: AsyncSession,
    node_ids: list[str],
    *,
    display_name: str = "Run 1 Fix Test Learner",
) -> uuid.UUID:
    learner_id = uuid.uuid4()
    db_session.add(
        Profile(
            id=learner_id,
            display_name=display_name,
            enrolled_grade=9,
            total_xp=0,
            placement_completed=True,
        )
    )
    await db_session.flush()
    for nid in node_ids:
        db_session.add(
            LearnerNodeState(
                learner_id=learner_id,
                node_id=nid,
                status=NodeStatusEnum.UNLOCKED.value,
                fsrs_stability=0.0,
                fsrs_difficulty=5.0,
                consecutive_unassisted_passes=0,
            )
        )
    await db_session.commit()
    return learner_id


# ---------------------------------------------------------------------------
# 1. Fix #1: Within-Pool Template Cooldown & Single-Template Identical-Stem Guard
# ---------------------------------------------------------------------------


def test_deduped_bundle_within_pool_cooldown_and_determinism() -> None:
    """_generate_deduped_bundle avoids the preceding task_id when >=2 templates exist and stays deterministic."""
    node_num1 = SimpleNamespace(id="gr9_num_001")
    first = _generate_deduped_bundle(node_num1, cognitive_level=1, seed=6, seen_problem_latex=set())
    assert first.task_id == "classify_signed_integer"

    # Without cooldown, seed=7 in gr9_num_001 KP1 wraps around to classify_signed_integer again.
    # With cooldown excluding classify_signed_integer, selector must pick a different task_id in KP1.
    second_a = _generate_deduped_bundle(
        node_num1,
        cognitive_level=1,
        seed=7,
        seen_problem_latex=set(),
        extra_avoid=first.prompt_sa_latex,
        avoid_task_id=first.task_id,
        avoid_template_key=first.task_id,
    )
    second_b = _generate_deduped_bundle(
        node_num1,
        cognitive_level=1,
        seed=7,
        seen_problem_latex=set(),
        extra_avoid=first.prompt_sa_latex,
        avoid_task_id=first.task_id,
        avoid_template_key=first.task_id,
    )
    assert second_a.cognitive_level == 1
    assert second_a.task_id != first.task_id
    # Deterministic seeded behaviour preserved
    assert second_a.task_id == second_b.task_id
    assert second_a.prompt_sa_latex == second_b.prompt_sa_latex


@pytest.mark.asyncio
async def test_api_within_pool_cooldown_eliminates_back_to_back_repeats_on_gr9_num_001(
    async_client: AsyncClient,
    db_session: AsyncSession,
) -> None:
    """Across consecutive questions in gr9_num_001 KP1..KP4, no two adjacent items share the same task_id."""
    learner_id = await _create_learner_with_unlocked_nodes(db_session, ["gr9_num_001"])

    for kp in (1, 2, 3, 4):
        served_task_ids: list[str] = []
        served_prompts: list[str] = []
        for idx in range(6):
            resp = await async_client.get(
                "/v1/practice/next",
                params={
                    "learner_id": str(learner_id),
                    "node_id": "gr9_num_001",
                    "cognitive_level": kp,
                    "seed": 5 + idx,
                },
            )
            assert resp.status_code == 200
            data = resp.json()
            assert data["node_id"] == "gr9_num_001"
            assert data["cognitive_level"] == kp
            tid = str(data["task_id"])
            prompt = str(data["prompt_sa_latex"])
            if served_task_ids:
                assert tid != served_task_ids[-1], (
                    f"Back-to-back template repeat on gr9_num_001 KP{kp}: {tid}"
                )
                assert prompt != served_prompts[-1]
            served_task_ids.append(tid)
            served_prompts.append(prompt)


@pytest.mark.asyncio
async def test_api_single_template_kp_stays_on_kp_and_guards_identical_stem_on_gr9_num_002(
    async_client: AsyncClient,
    db_session: AsyncSession,
) -> None:
    """gr9_num_002 KP1 has only 1 template: selector must NEVER skip KP1, and must never repeat the rendered stem."""
    learner_id = await _create_learner_with_unlocked_nodes(
        db_session, ["gr9_num_001", "gr9_num_002"]
    )

    prev_prompt: str | None = None
    for _ in range(5):
        # Even when called repeatedly with seed=1, duplicate-stem guard re-rolls within KP1.
        resp = await async_client.get(
            "/v1/practice/next",
            params={
                "learner_id": str(learner_id),
                "node_id": "gr9_num_002",
                "cognitive_level": 1,
                "seed": 1,
            },
        )
        assert resp.status_code == 200
        data = resp.json()
        assert data["node_id"] == "gr9_num_002"
        assert data["cognitive_level"] == 1
        assert data["task_id"] == "bound_small_square_root"
        if prev_prompt is not None:
            assert data["prompt_sa_latex"] != prev_prompt
        prev_prompt = data["prompt_sa_latex"]


@pytest.mark.asyncio
async def test_api_overdue_review_pool_respects_template_cooldown_and_fsrs(
    async_client: AsyncClient,
    db_session: AsyncSession,
) -> None:
    """Due FSRS review pool on gr9_num_001 avoids back-to-back template repeats without leaving the review pool."""
    learner_id = await _create_learner_with_unlocked_nodes(db_session, ["gr9_num_001"])
    now = utc_now()
    st_row = (
        await db_session.execute(
            select(LearnerNodeState).where(
                LearnerNodeState.learner_id == learner_id,
                LearnerNodeState.node_id == "gr9_num_001",
            )
        )
    ).scalar_one()
    st_row.status = NodeStatusEnum.MASTERED.value
    st_row.fsrs_stability = 10.0
    st_row.fsrs_difficulty = 5.0
    st_row.consecutive_unassisted_passes = 5
    st_row.last_reviewed_at = now - timedelta(days=15)
    st_row.next_due_at = now - timedelta(days=2)
    await db_session.commit()

    r1 = await async_client.get("/v1/practice/next", params={"learner_id": str(learner_id), "seed": 1})
    assert r1.status_code == 200
    d1 = r1.json()
    assert d1["task_type"] == "REVIEW"
    assert d1["is_spaced_repetition_review"] is True
    assert d1["node_id"] == "gr9_num_001"

    r2 = await async_client.get("/v1/practice/next", params={"learner_id": str(learner_id), "seed": 1})
    assert r2.status_code == 200
    d2 = r2.json()
    assert d2["task_type"] == "REVIEW"
    assert d2["is_spaced_repetition_review"] is True
    assert d2["node_id"] == "gr9_num_001"
    assert d2["task_id"] != d1["task_id"]


# ---------------------------------------------------------------------------
# 2. Fix #2A: Blank & Malformed Input Guard (Zero Escalation, Zero Spoiler)
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    "bad_input",
    ["", "   ", "idk", "???", "asdf", "2^^3", "((3+2", "x ++ = 5", "10^9999"],
)
def test_malformed_input_detector_flags_blank_and_gibberish_under_25_words(bad_input: str) -> None:
    """Blank and malformed gibberish inputs yield a calm format nudge under 25 words with zero spoiler."""
    for ui_type, mode in (
        ("multi_select_chips", "set_classification"),
        ("two_box_bounds", "integer_bounds"),
        ("math_input", "symbolic_exact"),
        ("single_select_mcq", "symbolic_exact"),
    ):
        nudge = _detect_malformed_input(
            raw_input=bad_input,
            ui_input_type=ui_type,
            grading_mode=mode,
            canonical_strs=["5", "6"],
            mc_options=[{"option_id": "A", "label_sa_latex": "Option 1"}],
        )
        assert nudge is not None, f"Expected format nudge for {bad_input!r} on {ui_type}"
        assert len(nudge.split()) < 25, f"Nudge exceeded 25 words: {nudge!r}"
        assert "efal" not in nudge.lower()
        assert bad_input.strip() == "" or bad_input.strip() not in nudge


@pytest.mark.asyncio
async def test_api_rapid_malformed_inputs_never_escalate_socratic_or_reveal_solutions(
    async_client: AsyncClient,
    db_session: AsyncSession,
) -> None:
    """Rapid blank/gibberish submissions return FORMAT_INTERCEPT with zero Socratic turns, spoilers, or progress."""
    learner_id = await _create_learner_with_unlocked_nodes(
        db_session, ["gr9_num_001", "gr9_num_002"]
    )

    for node_id in ("gr9_num_001", "gr9_num_002"):
        nxt = await async_client.get(
            "/v1/practice/next",
            params={"learner_id": str(learner_id), "node_id": node_id, "cognitive_level": 1, "seed": 2},
        )
        assert nxt.status_code == 200
        pid = nxt.json()["problem_instance_id"]

        for bad_raw in ("", "   ", "idk", "???", "asdf", "2^^3", "((3+2"):
            sub = await async_client.post(
                "/v1/practice/submit",
                json={
                    "learner_id": str(learner_id),
                    "problem_instance_id": pid,
                    "raw_input": bad_raw,
                    "event_id": str(uuid.uuid4()),
                    "client_timestamp": utc_now().isoformat(),
                },
            )
            assert sub.status_code == 200
            body = sub.json()
            assert body["evaluation_status"] == EvaluationStatusEnum.FORMAT_INTERCEPT.value
            assert body["is_correct"] is False
            assert body["fsm_state"] == FSMStateEnum.S0_ACTIVE.value
            assert body["socratic_prompt"] is None
            assert body["solution_steps_sa_latex"] is None
            assert body["next_problem"] is None
            assert body["xp_delta"] == 0
            assert body["counted_for_mastery"] is False
            assert len(body["feedback_sa_latex"].split()) < 25
            assert "efal" not in body["feedback_sa_latex"].lower()

        sess = await db_session.get(ActiveProblemSession, uuid.UUID(pid))
        assert sess is not None
        assert sess.fsm_state == FSMStateEnum.S0_ACTIVE.value
        assert sess.error_count_in_state == 0
        assert sess.socratic_step_index == 0
        assert int(sess.canonical_solution_server_only.get("earnest_wrong_attempts", 0)) == 0
        assert list(sess.canonical_solution_server_only.get("emitted_socratic_prompts", [])) == []


# ---------------------------------------------------------------------------
# 3. Fix #2B: Progressive Non-Repeating Socratic Escalation & Turn 3 Cap
# ---------------------------------------------------------------------------


def test_progressive_socratic_selector_never_repeats_verbatim_and_blocks_spoilers() -> None:
    """Turn 1 -> Turn 2 -> Turn 3 produce distinct spoiler-free prompts even if step 2 has a spoiler."""
    steps = [
        {"step_index": 0, "hint_sa_latex": "Check the first rule before simplifying."},
        {"step_index": 1, "hint_sa_latex": "Notice that x = 42 is the final value."},  # spoiler!
    ]
    t1 = _select_progressive_socratic_prompt(
        socratic_steps=steps,
        emitted_prompts=[],
        canonical_strs=["x = 42"],
        ui_input_type="math_input",
        grading_mode="symbolic_exact",
    )
    assert t1 == "Check the first rule before simplifying."

    t2 = _select_progressive_socratic_prompt(
        socratic_steps=steps,
        emitted_prompts=[t1],
        canonical_strs=["x = 42"],
        ui_input_type="math_input",
        grading_mode="symbolic_exact",
    )
    assert t2 is not None
    assert t2 != t1
    assert "42" not in t2  # spoiler step was rejected and replaced by clean method scaffold

    t3 = _select_progressive_socratic_prompt(
        socratic_steps=steps,
        emitted_prompts=[t1, t2],
        canonical_strs=["x = 42"],
        ui_input_type="math_input",
        grading_mode="symbolic_exact",
    )
    assert t3 is not None
    assert t3 != t2
    assert t3 != t1


@pytest.mark.asyncio
async def test_api_earnest_socratic_progression_turn1_turn2_turn3_cap_zero_xp_and_fresh_twin(
    async_client: AsyncClient,
    db_session: AsyncSession,
) -> None:
    """Typed question (gr9_num_002): Turn 1 nudge -> Turn 2 distinct scaffold -> Turn 3 worked breakdown + 0 XP/mastery + fresh twin."""
    learner_id = await _create_learner_with_unlocked_nodes(
        db_session, ["gr9_num_001", "gr9_num_002"]
    )
    nxt = await async_client.get(
        "/v1/practice/next",
        params={"learner_id": str(learner_id), "node_id": "gr9_num_002", "cognitive_level": 1, "seed": 1},
    )
    assert nxt.status_code == 200
    prob = nxt.json()
    pid = prob["problem_instance_id"]
    sess = await db_session.get(ActiveProblemSession, uuid.UUID(pid))
    assert sess is not None
    canon_pair = "; ".join(sess.canonical_solution_server_only["canonical_expr_strings"])

    # Turn 1: earnest wrong attempt -> 1-slip retry fork, Turn 1 conceptual nudge, zero spoiler
    r1 = await async_client.post(
        "/v1/practice/submit",
        json={
            "learner_id": str(learner_id),
            "problem_instance_id": pid,
            "raw_input": "12; 13",
            "event_id": str(uuid.uuid4()),
            "client_timestamp": utc_now().isoformat(),
        },
    )
    assert r1.status_code == 200
    b1 = r1.json()
    assert b1["evaluation_status"] == EvaluationStatusEnum.INCORRECT.value
    assert b1["fsm_state"] == FSMStateEnum.S0_ACTIVE.value
    assert b1["retry_fork_active"] is True
    assert b1["slip_retry_available"] is True
    assert b1["solution_steps_sa_latex"] is None
    assert b1["xp_delta"] == 0
    assert b1["counted_for_mastery"] is False
    turn1_prompt = b1["socratic_prompt"]
    assert turn1_prompt is not None and turn1_prompt.strip()
    assert canon_pair not in turn1_prompt

    # Turn 2: earnest wrong slip retry -> S1_SOCRATIC_RETRY, distinct concrete next-step scaffold, still no final answer
    r2 = await async_client.post(
        "/v1/practice/submit",
        json={
            "learner_id": str(learner_id),
            "problem_instance_id": pid,
            "raw_input": "13; 14",
            "is_slip_retry": True,
            "event_id": str(uuid.uuid4()),
            "client_timestamp": utc_now().isoformat(),
        },
    )
    assert r2.status_code == 200
    b2 = r2.json()
    assert b2["evaluation_status"] == EvaluationStatusEnum.INCORRECT.value
    assert b2["fsm_state"] == FSMStateEnum.S1_SOCRATIC_RETRY.value
    assert b2["solution_steps_sa_latex"] is None
    assert b2["xp_delta"] == 0
    assert b2["counted_for_mastery"] is False
    turn2_prompt = b2["socratic_prompt"]
    assert turn2_prompt is not None and turn2_prompt.strip()
    assert turn2_prompt != turn1_prompt, "Turn 2 Socratic prompt must differ verbatim from Turn 1"
    assert canon_pair not in turn2_prompt

    # Turn 3: earnest wrong attempt -> Struggle Cap: worked step-through, 0 XP, 0 mastery, fresh twin in same KP
    r3 = await async_client.post(
        "/v1/practice/submit",
        json={
            "learner_id": str(learner_id),
            "problem_instance_id": pid,
            "raw_input": "14; 15",
            "event_id": str(uuid.uuid4()),
            "client_timestamp": utc_now().isoformat(),
        },
    )
    assert r3.status_code == 200
    b3 = r3.json()
    assert b3["evaluation_status"] == EvaluationStatusEnum.INCORRECT.value
    assert b3["fsm_state"] == FSMStateEnum.S4_DOWNGRADE_L1.value
    assert b3["xp_delta"] == 0
    assert b3["total_xp"] == 0
    assert b3["counted_for_mastery"] is False
    assert b3["node_mastered"] is False
    assert b3["socratic_prompt"] is None
    assert isinstance(b3["solution_steps_sa_latex"], list) and len(b3["solution_steps_sa_latex"]) >= 1
    assert b3["next_problem"] is not None
    assert b3["next_problem"]["node_id"] == "gr9_num_002"
    assert b3["next_problem"]["cognitive_level"] == 1
    assert b3["next_problem"]["prompt_sa_latex"] != prob["prompt_sa_latex"]

    state = await db_session.get(LearnerNodeState, (learner_id, "gr9_num_002"))
    assert state is not None
    assert state.consecutive_unassisted_passes == 0
    assert state.status != NodeStatusEnum.MASTERED.value


@pytest.mark.asyncio
async def test_api_gr9_num_001_remediation_chain_never_repeats_socratic_prompt_verbatim(
    async_client: AsyncClient,
    db_session: AsyncSession,
) -> None:
    """gr9_num_001 multi_select_chips: Turn 1 -> cap (worked solution, no repeat) -> twin Turn 2 differs verbatim."""
    learner_id = await _create_learner_with_unlocked_nodes(db_session, ["gr9_num_001"])
    nxt = await async_client.get(
        "/v1/practice/next",
        params={"learner_id": str(learner_id), "node_id": "gr9_num_001", "cognitive_level": 1, "seed": 1},
    )
    assert nxt.status_code == 200
    pid1 = nxt.json()["problem_instance_id"]

    # Attempt 1 earnest wrong (plain numeric guess) -> S1_SOCRATIC_RETRY with Turn 1 prompt
    r1 = await async_client.post(
        "/v1/practice/submit",
        json={
            "learner_id": str(learner_id),
            "problem_instance_id": pid1,
            "raw_input": "999",
            "event_id": str(uuid.uuid4()),
            "client_timestamp": utc_now().isoformat(),
        },
    )
    assert r1.status_code == 200
    b1 = r1.json()
    assert b1["fsm_state"] == FSMStateEnum.S1_SOCRATIC_RETRY.value
    turn1 = b1["socratic_prompt"]
    assert turn1 is not None and turn1.strip()

    # Attempt 2 earnest wrong -> S4_DOWNGRADE_L1 cap: worked solution shown, socratic_prompt None, fresh twin spawned
    r2 = await async_client.post(
        "/v1/practice/submit",
        json={
            "learner_id": str(learner_id),
            "problem_instance_id": pid1,
            "raw_input": "888",
            "event_id": str(uuid.uuid4()),
            "client_timestamp": utc_now().isoformat(),
        },
    )
    assert r2.status_code == 200
    b2 = r2.json()
    assert b2["fsm_state"] == FSMStateEnum.S4_DOWNGRADE_L1.value
    assert b2["socratic_prompt"] is None
    assert b2["solution_steps_sa_latex"] is not None
    assert b2["xp_delta"] == 0
    assert b2["counted_for_mastery"] is False
    assert b2["next_problem"] is not None
    pid2 = b2["next_problem"]["problem_instance_id"]

    # Attempt 1 on twin Q2 (earnest wrong) -> Turn 2 scaffold must differ verbatim from Turn 1
    r3 = await async_client.post(
        "/v1/practice/submit",
        json={
            "learner_id": str(learner_id),
            "problem_instance_id": pid2,
            "raw_input": "777",
            "event_id": str(uuid.uuid4()),
            "client_timestamp": utc_now().isoformat(),
        },
    )
    assert r3.status_code == 200
    b3 = r3.json()
    assert b3["fsm_state"] == FSMStateEnum.S1_SOCRATIC_RETRY.value
    turn2 = b3["socratic_prompt"]
    assert turn2 is not None and turn2.strip()
    assert turn2 != turn1


# ---------------------------------------------------------------------------
# 4. Clock Helper Inertness & Frontend API Contract Backwards Compatibility
# ---------------------------------------------------------------------------


def test_clock_helper_remains_inert_when_axiom_sim_clock_unset(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """app/core/clock.py ignores simulated overrides whenever AXIOM_SIM_CLOCK is unset."""
    monkeypatch.delenv("AXIOM_SIM_CLOCK", raising=False)
    monkeypatch.setenv("AXIOM_SIM_NOW", "2020-01-01T00:00:00Z")
    set_sim_now(datetime(2020, 1, 1, 0, 0, 0, tzinfo=UTC))
    try:
        assert is_sim_clock_enabled() is False
        now_val = get_utc_now()
        delta_s = abs((datetime.now(UTC) - now_val).total_seconds())
        assert delta_s < 5.0
    finally:
        set_sim_now(None)


def test_frontend_api_response_contract_fields_preserved() -> None:
    """All locked axiom-frontend PracticeNextResponse and PracticeSubmitResponse fields remain intact."""
    next_fields = set(PracticeNextResponse.model_fields.keys())
    required_next = {
        "problem_instance_id",
        "node_id",
        "macro_strand",
        "strand",
        "atp_term",
        "atp_unit",
        "atp_order",
        "cognitive_level",
        "fsm_state",
        "prompt_sa_latex",
        "required_ast_form",
        "expected_arity",
        "visual_payload",
        "diagram_spec",
        "statement_reason_spec",
        "mc_options",
        "worked_example",
        "twin_example",
        "lesson_markdown",
        "ui_input_type",
        "task_id",
        "sub_variant",
        "allow_direct_final_answer",
        "task_type",
        "is_spaced_repetition_review",
        "strand_ceiling_status",
    }
    assert required_next.issubset(next_fields)

    submit_fields = set(PracticeSubmitResponse.model_fields.keys())
    required_submit = {
        "event_id",
        "evaluation_status",
        "is_correct",
        "fsm_state",
        "feedback_sa_latex",
        "socratic_prompt",
        "next_problem",
        "xp_delta",
        "total_xp",
        "counted_for_mastery",
        "sub_step_verified",
        "node_mastered",
        "trap_diagnostic_triggered",
        "solution_steps_sa_latex",
        "retry_working_prompt",
        "line_diagnostics",
        "error_category",
        "retry_fork_active",
        "slip_retry_available",
        "used_slip_retry",
        "slip_retry_banner",
        "awaiting_self_check",
        "reveal_sketch",
        "sub_variant",
    }
    assert required_submit.issubset(submit_fields)
