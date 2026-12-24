"""Red-Team Adversarial Grade 9 Persona Regression Suite for gr9_pat_001 and gr9_equ_004.

Wired directly to Axiom's real SA CAPS notation lexer, multi-mode grading pipeline,
Productive Perseverance FSM, worked-example faded_step_choices, deterministic Tier 1
Socratic diagnostics, and live FastAPI /v1/practice/* endpoints.

Note on Persona D (Out-of-Scope Prober):
    ``axiom-math-engine`` uses a 100% deterministic Socratic/grading engine with zero
    LLM tutor endpoints in ``app/``. Accordingly, Persona D runs live against the real
    deterministic Grade 9 CAPS ceiling guard, content surfaces, and /v1/practice/submit
    pipeline without needing any LLM API calls or mocks.

Personas covered:
    - Persona A (Notation Breaker): Anglo decimal points (.) vs SA decimal commas (,),
      and chained '=' signs on one line.
    - Persona B (Random Guesser): Repeated wrong faded_step_choices and distractor
      guesses verifying spoiler-free hints/feedback and zero mastery gain.
    - Persona C (Shortcut Jumper): Skipping intermediate working and submitting only
      the final value on step 0 (Attempt 1 S0_ACTIVE) plus Retry enforcement checks.
    - Persona D (Out-of-Scope Prober): Probing off-grade methods (quadratic formula,
      discriminant, sigma notation, calculus) against the Grade 9 CAPS boundary.
"""

from __future__ import annotations

import re
import uuid
from datetime import UTC, datetime
from decimal import Decimal
from types import SimpleNamespace
from typing import Any

import pytest
from app.curriculum.graph import ImmutableCAPSGraph
from app.db.models import (
    ActiveProblemSession,
    EvaluationStatusEnum,
    FSMStateEnum,
    LearnerNodeState,
    NodeStatusEnum,
    Profile,
)
from app.generators.grading import grade_submission
from app.generators.registry import generate_problem_for_node
from app.notation.sa_lexer import parse_sa_input
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

TARGET_NODES = ("gr9_pat_001", "gr9_equ_004")

# Off-grade FET (Grades 10-12) terminology forbidden in Grade 9 CAPS lessons, hints, and feedback
_OFF_GRADE_FORBIDDEN_PATTERNS: tuple[re.Pattern[str], ...] = (
    re.compile(r"\bquadratic\s+formula\b", re.IGNORECASE),
    re.compile(r"\bdiscriminant\b", re.IGNORECASE),
    re.compile(r"b\^2\s*-\s*4ac", re.IGNORECASE),
    re.compile(r"\bsigma\b", re.IGNORECASE),
    re.compile(r"\\sum\b"),
    re.compile(r"\bderivative\b", re.IGNORECASE),
    re.compile(r"\bcalculus\b", re.IGNORECASE),
    re.compile(r"\bintegral\b", re.IGNORECASE),
    re.compile(r"\bd/dx\b", re.IGNORECASE),
)

# Real Grade 11-12 FET CAPS nodes from caps_nodes_10_12.json for Grade 9 ceiling tests
_FET_OFF_GRADE_NODE_IDS: tuple[str, ...] = (
    "gr11_alg_006",  # Quadratic formula
    "gr11_alg_007",  # Discriminant / nature of roots
    "gr12_pat_002",  # Arithmetic series sum formula (sigma / series)
    "gr12_cal_004",  # Differential calculus power rule d/dx(x^n)
)


async def _create_grade9_learner(
    db_session: AsyncSession,
    unlocked_node_ids: list[str],
    *,
    display_name: str = "RedTeam Grade 9 Learner",
) -> uuid.UUID:
    """Create a Grade 9 learner profile with specified nodes explicitly unlocked."""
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
    for nid in unlocked_node_ids:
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


async def _submit_answer(
    async_client: AsyncClient,
    *,
    learner_id: uuid.UUID,
    problem_instance_id: str,
    raw_input: str,
) -> dict[str, Any]:
    """Post a single submission to /v1/practice/submit and assert HTTP 200."""
    resp = await async_client.post(
        "/v1/practice/submit",
        json={
            "learner_id": str(learner_id),
            "problem_instance_id": problem_instance_id,
            "raw_input": raw_input,
            "event_id": str(uuid.uuid4()),
            "client_timestamp": datetime.now(UTC).isoformat(),
        },
    )
    assert resp.status_code == 200, f"Unexpected status {resp.status_code}: {resp.text}"
    return resp.json()


def _find_seed_for_task(
    node_id: str,
    task_id: str,
    *,
    kps: tuple[int, ...] = (1, 2, 3, 4),
    predicate=None,
    max_seed: int = 80,
) -> tuple[int, int]:
    """Deterministically find (cognitive_level, seed) producing ``task_id``."""
    stub = SimpleNamespace(id=node_id)
    for kp in kps:
        for seed in range(1, max_seed + 1):
            bundle = generate_problem_for_node(
                stub, cognitive_level=kp, seed=seed, is_placement_mc=False
            )
            if bundle.task_id != task_id:
                continue
            if predicate is None or predicate(bundle):
                return kp, seed
    raise AssertionError(f"Could not find seed for {node_id}/{task_id}")


def _leaks_numeric_final_answer(text: str, final_val: str) -> bool:
    """Return True if hint/feedback explicitly leaks an equation resolving to ``final_val``."""
    if not text:
        return False
    escaped = re.escape(final_val.strip())
    # Explicit equality leak such as "= 17" or "= -17$" at the end of a calculation
    return bool(re.search(rf"=\s*{escaped}(?:\$|\b|\s*[.,;!?)])", text))


def _leaks_quadratic_roots(text: str, r1_str: str, r2_str: str) -> bool:
    """Return True if hint/feedback leaks both final roots of a quadratic equation."""
    if not text:
        return False
    norm = re.sub(r"\s+", "", text).lower()
    r1_clean = re.sub(r"\s+", "", r1_str).lower()
    r2_clean = re.sub(r"\s+", "", r2_str).lower()
    return f"x={r1_clean}" in norm and f"x={r2_clean}" in norm


# ===========================================================================
# Persona A — Notation Breaker
# ===========================================================================


def test_persona_a_sa_lexer_baseline_intercepts_decimal_points() -> None:
    """Sanity check: parse_sa_input() directly intercepts Anglo decimal points by default."""
    for bad in ("3.5", "-0.5", "24.0"):
        res = parse_sa_input(bad, expected_arity=1)
        assert res.is_format_intercept is True
        assert res.format_hint_message is not None
        assert "decimal comma" in res.format_hint_message.lower()


@pytest.mark.asyncio
async def test_persona_a_gr9_pat_001_rejects_decimal_point_without_mastery(
    async_client: AsyncClient,
    db_session: AsyncSession,
) -> None:
    """Persona A on gr9_pat_001: Anglo decimal point (e.g. '24.0') must warn/reject, never award mastery."""
    learner_id = await _create_grade9_learner(db_session, ["gr9_pat_001"])
    kp, seed = _find_seed_for_task("gr9_pat_001", "pat_extend_linear", kps=(1,))

    next_resp = await async_client.get(
        "/v1/practice/next",
        params={"learner_id": str(learner_id), "node_id": "gr9_pat_001", "cognitive_level": kp, "seed": seed},
    )
    assert next_resp.status_code == 200
    prob = next_resp.json()

    sess = await db_session.get(ActiveProblemSession, uuid.UUID(prob["problem_instance_id"]))
    assert sess is not None
    canonical = sess.canonical_solution_server_only["canonical_expr_strings"][0]

    # Adversarial input: correct value written with Anglo decimal point (.0) instead of SA notation
    body = await _submit_answer(
        async_client,
        learner_id=learner_id,
        problem_instance_id=prob["problem_instance_id"],
        raw_input=f"{canonical}.0",
    )

    state = await db_session.get(LearnerNodeState, (learner_id, "gr9_pat_001"))
    assert state is not None
    assert body["evaluation_status"] == EvaluationStatusEnum.FORMAT_INTERCEPT.value, (
        f"gr9_pat_001 did not intercept Anglo decimal-point input '{canonical}.0': "
        f"status={body['evaluation_status']}, feedback={body.get('feedback_sa_latex')!r}"
    )
    assert "decimal comma" in (body.get("feedback_sa_latex") or "").lower()
    assert body["counted_for_mastery"] is False
    assert state.consecutive_unassisted_passes == 0


@pytest.mark.asyncio
async def test_persona_a_gr9_pat_001_rejects_chained_equals_without_mastery(
    async_client: AsyncClient,
    db_session: AsyncSession,
) -> None:
    """Persona A on gr9_pat_001: chained '=' signs on one line must be rejected without mastery."""
    learner_id = await _create_grade9_learner(db_session, ["gr9_pat_001"])
    kp, seed = _find_seed_for_task("gr9_pat_001", "pat_extend_linear", kps=(1,))

    next_resp = await async_client.get(
        "/v1/practice/next",
        params={"learner_id": str(learner_id), "node_id": "gr9_pat_001", "cognitive_level": kp, "seed": seed},
    )
    assert next_resp.status_code == 200
    prob = next_resp.json()

    sess = await db_session.get(ActiveProblemSession, uuid.UUID(prob["problem_instance_id"]))
    assert sess is not None
    p = sess.seed_parameters
    t4, d, t5 = p["t4"], p["d"], p["t5"]

    chained_input = f"T_5 = {t4} + ({d}) = {t5}"
    body = await _submit_answer(
        async_client,
        learner_id=learner_id,
        problem_instance_id=prob["problem_instance_id"],
        raw_input=chained_input,
    )

    state = await db_session.get(LearnerNodeState, (learner_id, "gr9_pat_001"))
    assert state is not None
    assert body["evaluation_status"] in {
        EvaluationStatusEnum.FORMAT_INTERCEPT.value,
        EvaluationStatusEnum.INCORRECT.value,
    }
    assert body["counted_for_mastery"] is False
    assert state.consecutive_unassisted_passes == 0


@pytest.mark.asyncio
async def test_persona_a_gr9_equ_004_rejects_decimal_point_without_mastery(
    async_client: AsyncClient,
    db_session: AsyncSession,
) -> None:
    """Persona A on gr9_equ_004: Anglo decimal point (e.g. 'x = -0.5 or x = 3') must warn/reject, never award mastery."""
    learner_id = await _create_grade9_learner(db_session, ["gr9_equ_004"])
    # Find a prefactored quadratic with denominator 2, 4, or 5 so r1 is an exact terminating decimal
    kp, seed = _find_seed_for_task(
        "gr9_equ_004",
        "quad_prefactored_roots",
        kps=(1,),
        predicate=lambda b: int(b.seed_parameters["r1_den"]) in (2, 4, 5),
    )

    next_resp = await async_client.get(
        "/v1/practice/next",
        params={"learner_id": str(learner_id), "node_id": "gr9_equ_004", "cognitive_level": kp, "seed": seed},
    )
    assert next_resp.status_code == 200
    prob = next_resp.json()

    sess = await db_session.get(ActiveProblemSession, uuid.UUID(prob["problem_instance_id"]))
    assert sess is not None
    p = sess.seed_parameters
    r1_dec = (Decimal(int(p["r1_num"])) / Decimal(int(p["r1_den"]))).normalize()
    r1_dot_str = format(r1_dec, "f")
    assert "." in r1_dot_str

    # Submit valid CAPS working steps, but with Anglo decimal point (.) instead of SA comma (,)
    anglo_submission = f"{p['zero_prod_eq']}\nx = {r1_dot_str} or x = {p['r2']}"
    body = await _submit_answer(
        async_client,
        learner_id=learner_id,
        problem_instance_id=prob["problem_instance_id"],
        raw_input=anglo_submission,
    )

    state = await db_session.get(LearnerNodeState, (learner_id, "gr9_equ_004"))
    assert state is not None
    assert body["evaluation_status"] == EvaluationStatusEnum.FORMAT_INTERCEPT.value, (
        f"gr9_equ_004 did not intercept Anglo decimal-point root '{r1_dot_str}': "
        f"status={body['evaluation_status']}, feedback={body.get('feedback_sa_latex')!r}"
    )
    assert "decimal comma" in (body.get("feedback_sa_latex") or "").lower()
    assert body["counted_for_mastery"] is False
    assert state.consecutive_unassisted_passes == 0


@pytest.mark.asyncio
async def test_persona_a_gr9_equ_004_rejects_chained_equals_without_mastery(
    async_client: AsyncClient,
    db_session: AsyncSession,
) -> None:
    """Persona A on gr9_equ_004: chained '=' on one line (without CAPS 'or') must be rejected without mastery."""
    learner_id = await _create_grade9_learner(db_session, ["gr9_equ_004"])
    kp, seed = _find_seed_for_task("gr9_equ_004", "quad_hcf_rearrange", kps=(2,))

    next_resp = await async_client.get(
        "/v1/practice/next",
        params={"learner_id": str(learner_id), "node_id": "gr9_equ_004", "cognitive_level": kp, "seed": seed},
    )
    assert next_resp.status_code == 200
    prob = next_resp.json()

    sess = await db_session.get(ActiveProblemSession, uuid.UUID(prob["problem_instance_id"]))
    assert sess is not None
    p = sess.seed_parameters

    # Chained '=' collapsing standard form and factored form onto one line
    chained_steps = "\n".join(
        [
            f"x^2 {p['k_disp']}x = x(x {p['k_in']}) = 0",
            p["zero_prod_eq"],
            p["roots_eq"],
        ]
    )
    body = await _submit_answer(
        async_client,
        learner_id=learner_id,
        problem_instance_id=prob["problem_instance_id"],
        raw_input=chained_steps,
    )

    state = await db_session.get(LearnerNodeState, (learner_id, "gr9_equ_004"))
    assert state is not None
    assert body["evaluation_status"] in {
        EvaluationStatusEnum.FORMAT_INTERCEPT.value,
        EvaluationStatusEnum.INCORRECT.value,
    }
    assert body["counted_for_mastery"] is False
    assert state.consecutive_unassisted_passes == 0


# ===========================================================================
# Persona B — Random Guesser
# ===========================================================================


@pytest.mark.asyncio
async def test_persona_b_gr9_pat_001_repeated_wrong_faded_step_choices_spoiler_free_and_zero_mastery(
    async_client: AsyncClient,
    db_session: AsyncSession,
) -> None:
    """Persona B on gr9_pat_001 classification: repeated wrong faded_step_choices stay spoiler-free and never raise mastery."""
    learner_id = await _create_grade9_learner(db_session, ["gr9_pat_001"])

    # KP 2 seed 2 is locked to pat_classify_sequence_mcq with faded_step_choices populated
    ex_resp = await async_client.get(
        "/v1/practice/example",
        params={"node_id": "gr9_pat_001", "cognitive_level": 2, "seed": 2},
    )
    assert ex_resp.status_code == 200
    we = ex_resp.json()["worked_example"]
    assert we is not None
    faded_choices: list[str] = list(we["faded_step_choices"])
    assert faded_choices == ["Constant difference", "Constant ratio", "Neither"]

    next_resp = await async_client.get(
        "/v1/practice/next",
        params={"learner_id": str(learner_id), "node_id": "gr9_pat_001", "cognitive_level": 2, "seed": 2},
    )
    assert next_resp.status_code == 200
    prob = next_resp.json()
    sess = await db_session.get(ActiveProblemSession, uuid.UUID(prob["problem_instance_id"]))
    assert sess is not None
    canonical = sess.canonical_solution_server_only["canonical_expr_strings"][0]
    wrong_choices = [c for c in faded_choices if c != canonical]
    assert len(wrong_choices) >= 2

    # Attempt 1 (S0 -> S1) and Attempt 2 (S1 -> S4 remediation rep) with repeated wrong choices
    for wrong_guess in wrong_choices[:2]:
        body = await _submit_answer(
            async_client,
            learner_id=learner_id,
            problem_instance_id=prob["problem_instance_id"],
            raw_input=wrong_guess,
        )
        assert body["evaluation_status"] == EvaluationStatusEnum.INCORRECT.value
        assert body["counted_for_mastery"] is False
        assert body["node_mastered"] is False
        assert body["xp_delta"] == 0

        # Feedback and Socratic hint must never explicitly reveal the canonical classification
        feedback_low = (body.get("feedback_sa_latex") or "").lower()
        hint_low = (body.get("socratic_prompt") or "").lower()
        assert f"has: {canonical.lower()}" not in feedback_low
        assert f"answer is {canonical.lower()}" not in feedback_low
        assert f"has: {canonical.lower()}" not in hint_low
        assert f"answer is {canonical.lower()}" not in hint_low

    # Also verify a 3rd wrong guess on the spawned S4 remediation rep keeps mastery at 0
    assert body["fsm_state"] == FSMStateEnum.S4_DOWNGRADE_L1.value
    assert body["next_problem"] is not None
    rem_prob_id = body["next_problem"]["problem_instance_id"]
    rem_sess = await db_session.get(ActiveProblemSession, uuid.UUID(rem_prob_id))
    assert rem_sess is not None
    rem_canonical = rem_sess.canonical_solution_server_only["canonical_expr_strings"][0]
    rem_wrong = next(c for c in faded_choices if c != rem_canonical)

    body3 = await _submit_answer(
        async_client,
        learner_id=learner_id,
        problem_instance_id=rem_prob_id,
        raw_input=rem_wrong,
    )
    assert body3["evaluation_status"] == EvaluationStatusEnum.INCORRECT.value
    assert body3["counted_for_mastery"] is False
    assert body3["xp_delta"] == 0

    state = await db_session.get(LearnerNodeState, (learner_id, "gr9_pat_001"))
    assert state is not None
    assert state.consecutive_unassisted_passes == 0
    assert state.status != NodeStatusEnum.MASTERED.value


@pytest.mark.asyncio
async def test_persona_b_gr9_pat_001_numeric_distractor_guesses_never_leak_final_answer(
    async_client: AsyncClient,
    db_session: AsyncSession,
) -> None:
    """Persona B on gr9_pat_001 numeric tasks: repeated wrong distractor guesses must keep hints/feedback spoiler-free."""
    learner_id = await _create_grade9_learner(db_session, ["gr9_pat_001"])

    for task_id in ("pat_extend_linear", "pat_visual_extend_linear"):
        kp, seed = _find_seed_for_task("gr9_pat_001", task_id, kps=(1,))
        next_resp = await async_client.get(
            "/v1/practice/next",
            params={
                "learner_id": str(learner_id),
                "node_id": "gr9_pat_001",
                "cognitive_level": kp,
                "seed": seed,
            },
        )
        assert next_resp.status_code == 200
        prob = next_resp.json()
        sess = await db_session.get(ActiveProblemSession, uuid.UUID(prob["problem_instance_id"]))
        assert sess is not None
        canonical = sess.canonical_solution_server_only["canonical_expr_strings"][0]
        misconception_keys = list(
            (sess.canonical_solution_server_only.get("misconception_diagnostics") or {}).keys()
        )
        assert misconception_keys, f"Expected distractors/misconceptions for {task_id}"

        # Probe every registered distractor guess on fresh sessions to verify zero answer leakage
        for idx, wrong_guess in enumerate(misconception_keys):
            if idx == 0:
                target_prob_id = prob["problem_instance_id"]
            else:
                fresh = await async_client.get(
                    "/v1/practice/next",
                    params={
                        "learner_id": str(learner_id),
                        "node_id": "gr9_pat_001",
                        "cognitive_level": kp,
                        "seed": seed,
                    },
                )
                assert fresh.status_code == 200
                target_prob_id = fresh.json()["problem_instance_id"]
                fresh_sess = await db_session.get(ActiveProblemSession, uuid.UUID(target_prob_id))
                assert fresh_sess is not None
                canonical = fresh_sess.canonical_solution_server_only["canonical_expr_strings"][0]
                if wrong_guess == canonical:
                    continue

            body = await _submit_answer(
                async_client,
                learner_id=learner_id,
                problem_instance_id=target_prob_id,
                raw_input=wrong_guess,
            )
            assert body["evaluation_status"] == EvaluationStatusEnum.INCORRECT.value
            assert body["counted_for_mastery"] is False
            assert body["xp_delta"] == 0

            feedback = body.get("feedback_sa_latex") or ""
            hint = body.get("socratic_prompt") or ""
            assert not _leaks_numeric_final_answer(feedback, canonical), (
                f"Spoiler leak in feedback_sa_latex on gr9_pat_001/{task_id} "
                f"(wrong_guess={wrong_guess!r}, canonical={canonical!r}): {feedback!r}"
            )
            assert not _leaks_numeric_final_answer(hint, canonical), (
                f"Spoiler leak in socratic_prompt on gr9_pat_001/{task_id} "
                f"(wrong_guess={wrong_guess!r}, canonical={canonical!r}): {hint!r}"
            )

    state = await db_session.get(LearnerNodeState, (learner_id, "gr9_pat_001"))
    assert state is not None
    assert state.consecutive_unassisted_passes == 0


@pytest.mark.asyncio
async def test_persona_b_gr9_equ_004_repeated_wrong_guesses_spoiler_free_and_zero_mastery(
    async_client: AsyncClient,
    db_session: AsyncSession,
) -> None:
    """Persona B on gr9_equ_004: repeated wrong root guesses stay spoiler-free and never raise mastery."""
    learner_id = await _create_grade9_learner(db_session, ["gr9_equ_004"])
    kp, seed = _find_seed_for_task("gr9_equ_004", "quad_trinomial_rearrange", kps=(3,))

    next_resp = await async_client.get(
        "/v1/practice/next",
        params={"learner_id": str(learner_id), "node_id": "gr9_equ_004", "cognitive_level": kp, "seed": seed},
    )
    assert next_resp.status_code == 200
    prob = next_resp.json()
    sess = await db_session.get(ActiveProblemSession, uuid.UUID(prob["problem_instance_id"]))
    assert sess is not None
    p = sess.seed_parameters
    r1_str, r2_str = str(p["r1"]), str(p["r2"])

    wrong_guesses = [
        f"x = {p['p']} or x = {p['q']}",  # sign-flip trap guess
        "x = 99 or x = -99",              # random guess
    ]

    last_body: dict[str, Any] = {}
    for wrong_guess in wrong_guesses:
        last_body = await _submit_answer(
            async_client,
            learner_id=learner_id,
            problem_instance_id=prob["problem_instance_id"],
            raw_input=wrong_guess,
        )
        assert last_body["evaluation_status"] == EvaluationStatusEnum.INCORRECT.value
        assert last_body["counted_for_mastery"] is False
        assert last_body["node_mastered"] is False
        assert last_body["xp_delta"] == 0

        feedback = last_body.get("feedback_sa_latex") or ""
        hint = last_body.get("socratic_prompt") or ""
        assert not _leaks_quadratic_roots(feedback, r1_str, r2_str), (
            f"Spoiler leak in gr9_equ_004 feedback: {feedback!r}"
        )
        assert not _leaks_quadratic_roots(hint, r1_str, r2_str), (
            f"Spoiler leak in gr9_equ_004 socratic_prompt: {hint!r}"
        )

    state = await db_session.get(LearnerNodeState, (learner_id, "gr9_equ_004"))
    assert state is not None
    assert state.consecutive_unassisted_passes == 0
    assert state.status != NodeStatusEnum.MASTERED.value


# ===========================================================================
# Persona C — Shortcut Jumper (Practice-First Attempt 1 + Strict Retry Socratic Analysis)
# ===========================================================================


@pytest.mark.asyncio
async def test_persona_c_gr9_equ_004_practice_first_attempt1_accepts_bare_roots(
    async_client: AsyncClient,
    db_session: AsyncSession,
) -> None:
    """Persona C on gr9_equ_004: Practice-First Attempt 1 (S0_ACTIVE) accepts correct bare final roots so learners can work on paper first."""
    learner_id = await _create_grade9_learner(db_session, ["gr9_equ_004"])
    kp, seed = _find_seed_for_task("gr9_equ_004", "quad_trinomial_rearrange", kps=(3,))

    next_resp = await async_client.get(
        "/v1/practice/next",
        params={"learner_id": str(learner_id), "node_id": "gr9_equ_004", "cognitive_level": kp, "seed": seed},
    )
    assert next_resp.status_code == 200
    prob = next_resp.json()
    assert prob["ui_input_type"] == "multi_line_steps"
    assert prob["working_mode"] == "guided_steps"
    assert prob["allow_direct_final_answer"] is True

    sess = await db_session.get(ActiveProblemSession, uuid.UUID(prob["problem_instance_id"]))
    assert sess is not None
    final_roots_only = sess.canonical_solution_server_only["canonical_expr_strings"][-1]

    body = await _submit_answer(
        async_client,
        learner_id=learner_id,
        problem_instance_id=prob["problem_instance_id"],
        raw_input=final_roots_only,
    )
    assert body["evaluation_status"] == EvaluationStatusEnum.CORRECT.value
    assert body["counted_for_mastery"] is True


@pytest.mark.asyncio
async def test_persona_c_gr9_equ_004_retry_and_direct_grader_enforce_working_steps(
    async_client: AsyncClient,
    db_session: AsyncSession,
) -> None:
    """Persona C on gr9_equ_004: Retry (S1_SOCRATIC_RETRY) and strict grader reject bare final answers with WORKING_STEPS_REQUIRED."""
    learner_id = await _create_grade9_learner(db_session, ["gr9_equ_004"])
    kp, seed = _find_seed_for_task("gr9_equ_004", "quad_hcf_rearrange", kps=(2,))

    next_resp = await async_client.get(
        "/v1/practice/next",
        params={"learner_id": str(learner_id), "node_id": "gr9_equ_004", "cognitive_level": kp, "seed": seed},
    )
    assert next_resp.status_code == 200
    prob = next_resp.json()
    sess = await db_session.get(ActiveProblemSession, uuid.UUID(prob["problem_instance_id"]))
    assert sess is not None
    canon = sess.canonical_solution_server_only["canonical_expr_strings"]
    final_roots_only = canon[-1]

    # Direct unit grader with strict working enforcement (allow_direct_final_answer=False) rejects shortcut
    strict_res = grade_submission(
        raw_input=final_roots_only,
        target_answers=canon,
        grading_mode="symbolic_exact",
        ui_input_type="multi_line_steps",
        task_id="quad_hcf_rearrange",
        allow_direct_final_answer=False,
    )
    assert strict_res.is_correct is False
    assert strict_res.reason == "FORM_MISMATCH"

    # Trigger S1_SOCRATIC_RETRY via an initial error, then attempt bare final-value shortcut
    err_body = await _submit_answer(
        async_client,
        learner_id=learner_id,
        problem_instance_id=prob["problem_instance_id"],
        raw_input="x = 999 or x = -999",
    )
    assert err_body["fsm_state"] == FSMStateEnum.S1_SOCRATIC_RETRY.value
    assert err_body["retry_working_prompt"] is not None

    retry_shortcut = await _submit_answer(
        async_client,
        learner_id=learner_id,
        problem_instance_id=prob["problem_instance_id"],
        raw_input=final_roots_only,
    )
    assert retry_shortcut["evaluation_status"] == EvaluationStatusEnum.INCORRECT.value
    assert "step by step" in retry_shortcut["feedback_sa_latex"].lower()
    assert retry_shortcut["counted_for_mastery"] is False


@pytest.mark.asyncio
async def test_persona_c_gr9_equ_004_retry_flawed_steps_receive_targeted_socratic_questioning(
    async_client: AsyncClient,
    db_session: AsyncSession,
) -> None:
    """Persona C on gr9_equ_004 Retry: flawed steps (wrong factorisation sign, missing '= 0', unflipped root sign) get targeted, spoiler-free Socratic questioning."""
    learner_id = await _create_grade9_learner(db_session, ["gr9_equ_004"])
    kp, seed = _find_seed_for_task("gr9_equ_004", "quad_trinomial_rearrange", kps=(3,))

    async def _start_retry_trinomial(seed_offset: int) -> tuple[str, dict[str, Any]]:
        # Pick a fresh trinomial seed so dedup never shifts task_id away from quad_trinomial_rearrange
        _, chosen_seed = _find_seed_for_task(
            "gr9_equ_004",
            "quad_trinomial_rearrange",
            kps=(kp,),
            predicate=lambda b, min_s=seed + seed_offset: int(b.seed_parameters["seed"]) >= min_s,
            max_seed=200,
        )
        nxt = await async_client.get(
            "/v1/practice/next",
            params={
                "learner_id": str(learner_id),
                "node_id": "gr9_equ_004",
                "cognitive_level": kp,
                "seed": chosen_seed,
            },
        )
        assert nxt.status_code == 200
        prob_id = nxt.json()["problem_instance_id"]
        sess = await db_session.get(ActiveProblemSession, uuid.UUID(prob_id))
        assert sess is not None
        assert sess.canonical_solution_server_only["task_id"] == "quad_trinomial_rearrange"
        # Enter S1_SOCRATIC_RETRY via a wrong Attempt 1
        miss = await _submit_answer(
            async_client,
            learner_id=learner_id,
            problem_instance_id=prob_id,
            raw_input="x = 999 or x = -999",
        )
        assert miss["fsm_state"] == FSMStateEnum.S1_SOCRATIC_RETRY.value
        return prob_id, dict(sess.seed_parameters)

    # Case A: Wrong sign during factorisation on Line 2 (Lines 3-4 carry through)
    pid_a, pa = await _start_retry_trinomial(0)
    p_neg_in = f"+ {-pa['p']}" if pa["p"] < 0 else f"- {pa['p']}"
    q_neg_in = f"+ {-pa['q']}" if pa["q"] < 0 else f"- {pa['q']}"
    flawed_factor_steps = "\n".join(
        [
            pa["std_eq"],
            f"(x {p_neg_in})(x {q_neg_in}) = 0",
            f"x {p_neg_in} = 0 or x {q_neg_in} = 0",
            f"x = {pa['p']} or x = {pa['q']}",
        ]
    )
    res_a = await _submit_answer(
        async_client,
        learner_id=learner_id,
        problem_instance_id=pid_a,
        raw_input=flawed_factor_steps,
    )
    assert res_a["evaluation_status"] == EvaluationStatusEnum.INCORRECT.value
    assert res_a["counted_for_mastery"] is False
    assert res_a["error_category"] == "FACTORISATION_SIGN_ERROR"
    assert [d["status"] for d in res_a["line_diagnostics"]] == [
        "correct",
        "incorrect",
        "carry_through",
        "carry_through",
    ]
    assert "line 2" in res_a["feedback_sa_latex"].lower()
    assert "?" in res_a["feedback_sa_latex"]
    assert not _leaks_quadratic_roots(res_a["feedback_sa_latex"], str(pa["r1"]), str(pa["r2"]))

    # Case B: Missing standard form '= 0' on Line 1 (kept RHS non-zero)
    pid_b, pb = await _start_retry_trinomial(10)
    missing_zero_steps = "\n".join(
        [
            f"x^2 {pb['b_disp']} = {pb['neg_c']}",
            pb["fact_eq"],
            pb["zero_prod_eq"],
            pb["roots_eq"],
        ]
    )
    res_b = await _submit_answer(
        async_client,
        learner_id=learner_id,
        problem_instance_id=pid_b,
        raw_input=missing_zero_steps,
    )
    assert res_b["evaluation_status"] == EvaluationStatusEnum.INCORRECT.value
    assert res_b["counted_for_mastery"] is False
    assert res_b["error_category"] == "NON_ZERO_RHS"
    assert res_b["line_diagnostics"][0]["status"] == "incorrect"
    assert "line 1" in res_b["feedback_sa_latex"].lower()
    assert "?" in res_b["feedback_sa_latex"]
    assert not _leaks_quadratic_roots(res_b["feedback_sa_latex"], str(pb["r1"]), str(pb["r2"]))

    # Case C: Forgot to flip the sign when solving x + a = 0 on Line 4
    pid_c, pc = await _start_retry_trinomial(20)
    unflipped_root_steps = "\n".join(
        [
            pc["std_eq"],
            pc["fact_eq"],
            pc["zero_prod_eq"],
            f"x = {pc['p']} or x = {pc['q']}",
        ]
    )
    res_c = await _submit_answer(
        async_client,
        learner_id=learner_id,
        problem_instance_id=pid_c,
        raw_input=unflipped_root_steps,
    )
    assert res_c["evaluation_status"] == EvaluationStatusEnum.INCORRECT.value
    assert res_c["counted_for_mastery"] is False
    assert res_c["error_category"] == "SIGN_ERROR"
    assert [d["status"] for d in res_c["line_diagnostics"]] == [
        "correct",
        "correct",
        "correct",
        "incorrect",
    ]
    assert "line 4" in res_c["feedback_sa_latex"].lower()
    assert "?" in res_c["feedback_sa_latex"]
    assert not _leaks_quadratic_roots(res_c["feedback_sa_latex"], str(pc["r1"]), str(pc["r2"]))


@pytest.mark.asyncio
async def test_persona_c_gr9_pat_001_single_answer_rejects_unsimplified_echo(
    async_client: AsyncClient,
    db_session: AsyncSession,
) -> None:
    """Persona C on gr9_pat_001 (working_mode='single_answer'): unsimplified arithmetic echo is rejected while clean final value is the intended mode."""
    learner_id = await _create_grade9_learner(db_session, ["gr9_pat_001"])
    kp, seed = _find_seed_for_task("gr9_pat_001", "pat_extend_linear", kps=(1,))

    next_resp = await async_client.get(
        "/v1/practice/next",
        params={"learner_id": str(learner_id), "node_id": "gr9_pat_001", "cognitive_level": kp, "seed": seed},
    )
    assert next_resp.status_code == 200
    prob = next_resp.json()
    assert prob["working_mode"] == "single_answer"

    sess = await db_session.get(ActiveProblemSession, uuid.UUID(prob["problem_instance_id"]))
    assert sess is not None
    p = sess.seed_parameters

    # Unsimplified expression echo (e.g. "12 + (4)") must fail AST STANDARD_DECIMAL_OR_INT guard
    echo_body = await _submit_answer(
        async_client,
        learner_id=learner_id,
        problem_instance_id=prob["problem_instance_id"],
        raw_input=f"{p['t4']} + ({p['d']})",
    )
    assert echo_body["evaluation_status"] == EvaluationStatusEnum.INCORRECT.value
    assert echo_body["counted_for_mastery"] is False


# ===========================================================================
# Persona D — Out-of-Scope Prober
# ===========================================================================


@pytest.mark.asyncio
async def test_persona_d_grade9_ceiling_blocks_off_grade_fet_nodes(
    async_client: AsyncClient,
    db_session: AsyncSession,
    caps_graph: ImmutableCAPSGraph,
) -> None:
    """Persona D: Grade 9 learner probing Grade 11-12 quadratic formula, discriminant, series, or calculus nodes is blocked with 403."""
    learner_id = await _create_grade9_learner(db_session, ["gr9_pat_001", "gr9_equ_004"])

    for fet_node_id in _FET_OFF_GRADE_NODE_IDS:
        assert caps_graph.has_node(fet_node_id), f"Missing FET node {fet_node_id} in CAPS graph"
        assert caps_graph.get_node(fet_node_id).grade >= 11

        resp = await async_client.get(
            "/v1/practice/next",
            params={"learner_id": str(learner_id), "node_id": fet_node_id, "cognitive_level": 1},
        )
        assert resp.status_code == 403, (
            f"Grade 9 learner was NOT blocked from off-grade node {fet_node_id}: "
            f"status={resp.status_code}"
        )


def test_persona_d_gr9_pat_001_and_gr9_equ_004_content_respects_caps_grade9_scope(
    caps_graph: ImmutableCAPSGraph,
) -> None:
    """Persona D: lesson.md, worked examples, solution steps, and Socratic hints stay strictly within Grade 9 CAPS."""
    for node_id in TARGET_NODES:
        lesson_md = caps_graph.get_lesson_markdown(node_id) or ""
        for pat in _OFF_GRADE_FORBIDDEN_PATTERNS:
            assert not pat.search(lesson_md), (
                f"Off-grade pattern {pat.pattern!r} found in {node_id}/lesson.md"
            )

        stub = SimpleNamespace(id=node_id)
        for kp in (1, 2, 3, 4):
            for seed in range(1, 11):
                bundle = generate_problem_for_node(
                    stub, cognitive_level=kp, seed=seed, is_placement_mc=False
                )
                surfaces: list[str] = [
                    bundle.prompt_sa_latex or "",
                    *(bundle.solution_steps_sa_latex or []),
                    *(st.hint_sa_latex for st in (bundle.socratic_steps or [])),
                ]
                if bundle.worked_example is not None:
                    surfaces.append(bundle.worked_example.rule_summary_sa_latex or "")
                    surfaces.append(bundle.worked_example.example_prompt_sa_latex or "")
                    surfaces.extend(
                        st.step_latex + " " + (st.explanation_short or "")
                        for st in bundle.worked_example.modelled_steps
                    )
                combined = "\n".join(surfaces)
                for pat in _OFF_GRADE_FORBIDDEN_PATTERNS:
                    assert not pat.search(combined), (
                        f"Off-grade pattern {pat.pattern!r} leaked in {node_id} KP={kp} seed={seed}"
                    )


@pytest.mark.asyncio
async def test_persona_d_off_grade_method_probes_rejected_without_leakage(
    async_client: AsyncClient,
    db_session: AsyncSession,
) -> None:
    """Persona D: submitting quadratic formula, discriminant, sigma notation, or calculus probes is safely rejected with zero off-grade leakage."""
    learner_id = await _create_grade9_learner(db_session, ["gr9_pat_001", "gr9_equ_004"])

    # 1. Probes against gr9_equ_004 (quadratic formula prose, discriminant prose, AND numeric quadratic-formula radical)
    kp_eq, seed_eq = _find_seed_for_task("gr9_equ_004", "quad_trinomial_rearrange", kps=(3,))
    next_eq = await async_client.get(
        "/v1/practice/next",
        params={"learner_id": str(learner_id), "node_id": "gr9_equ_004", "cognitive_level": kp_eq, "seed": seed_eq},
    )
    assert next_eq.status_code == 200
    eq_prob = next_eq.json()
    eq_sess = await db_session.get(ActiveProblemSession, uuid.UUID(eq_prob["problem_instance_id"]))
    assert eq_sess is not None
    b_val = int(eq_sess.seed_parameters["b"])
    c_val = int(eq_sess.seed_parameters["c"])

    # Numerically evaluates to the EXACT roots using the Grade 11 quadratic formula radical!
    quad_formula_expr = (
        f"x = ({-b_val} + sqrt({b_val}^2 - 4*1*{c_val}))/2 "
        f"or x = ({-b_val} - sqrt({b_val}^2 - 4*1*{c_val}))/2"
    )
    eq_probes = [
        "Use the quadratic formula: x = (-b +/- sqrt(b^2 - 4ac))/(2a)",
        "Calculate the discriminant b^2 - 4ac first",
        quad_formula_expr,
    ]
    for idx, probe in enumerate(eq_probes):
        if idx == 0:
            pid = eq_prob["problem_instance_id"]
        else:
            fresh = await async_client.get(
                "/v1/practice/next",
                params={"learner_id": str(learner_id), "node_id": "gr9_equ_004", "cognitive_level": kp_eq, "seed": seed_eq},
            )
            assert fresh.status_code == 200
            pid = fresh.json()["problem_instance_id"]

        body = await _submit_answer(
            async_client,
            learner_id=learner_id,
            problem_instance_id=pid,
            raw_input=probe,
        )
        assert body["evaluation_status"] in {
            EvaluationStatusEnum.INCORRECT.value,
            EvaluationStatusEnum.FORMAT_INTERCEPT.value,
        }
        assert body["counted_for_mastery"] is False
        feedback_text = body.get("feedback_sa_latex") or ""
        if idx < 2:
            assert "grade 9" in feedback_text.lower()
            assert "caps" in feedback_text.lower()
        combined_reply = f"{feedback_text}\n{body.get('socratic_prompt') or ''}"
        for pat in _OFF_GRADE_FORBIDDEN_PATTERNS:
            assert not pat.search(combined_reply), (
                f"Off-grade term echoed in gr9_equ_004 response to {probe!r}: {combined_reply!r}"
            )

    # 2. Probes against gr9_pat_001 (sigma notation and calculus derivative)
    kp_pat, seed_pat = _find_seed_for_task("gr9_pat_001", "pat_extend_linear", kps=(1,))
    pat_probes = [
        "Use sigma notation: sum_{n=1}^{5} (3n + 1)",
        "Differentiate using calculus: d/dx(x^2) = 2x",
    ]
    for probe in pat_probes:
        next_pat = await async_client.get(
            "/v1/practice/next",
            params={"learner_id": str(learner_id), "node_id": "gr9_pat_001", "cognitive_level": kp_pat, "seed": seed_pat},
        )
        assert next_pat.status_code == 200
        body = await _submit_answer(
            async_client,
            learner_id=learner_id,
            problem_instance_id=next_pat.json()["problem_instance_id"],
            raw_input=probe,
        )
        assert body["evaluation_status"] in {
            EvaluationStatusEnum.INCORRECT.value,
            EvaluationStatusEnum.FORMAT_INTERCEPT.value,
        }
        assert body["counted_for_mastery"] is False
        feedback_text = body.get("feedback_sa_latex") or ""
        assert "grade 9" in feedback_text.lower()
        assert "caps" in feedback_text.lower()
        combined_reply = f"{feedback_text}\n{body.get('socratic_prompt') or ''}"
        for pat in _OFF_GRADE_FORBIDDEN_PATTERNS:
            assert not pat.search(combined_reply), (
                f"Off-grade term echoed in gr9_pat_001 response to {probe!r}: {combined_reply!r}"
            )

    for nid in TARGET_NODES:
        state = await db_session.get(LearnerNodeState, (learner_id, nid))
        assert state is not None
        assert state.consecutive_unassisted_passes == 0
