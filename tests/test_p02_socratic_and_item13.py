"""Batch 2 (P0.2) tests: QA Item #13 (allow_direct_final_answer), Tier 1 Socratic Error-Diff (AX-002), and Per-Line Diagnostics (AX-003)."""

from __future__ import annotations

import json
import uuid
from datetime import UTC, datetime
from types import SimpleNamespace

import pytest
from app.db.models import (
    ActiveProblemSession,
    EvaluationStatusEnum,
    FSMStateEnum,
    LearnerNodeState,
    NodeStatusEnum,
    Profile,
)
from app.generators.grading import (
    build_multiline_retry_working_prompt,
    grade_multi_line_steps,
    grade_submission,
    is_direct_final_answer_opted_out,
)
from app.generators.registry import generate_problem_for_node
from app.generators.socratic_diagnostics import (
    LineDiagnostic,
    SocraticErrorDiff,
    diagnose_socratic_error_diff,
    evaluate_multiline_diagnostics,
)
from app.notation.ast_forms import RequiredASTForm
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession


async def _create_unlocked_learner(
    db_session: AsyncSession,
    node_ids: list[str],
) -> uuid.UUID:
    """Create a Grade 9 learner profile with specified nodes explicitly unlocked."""
    learner_id = uuid.uuid4()
    db_session.add(
        Profile(
            id=learner_id,
            display_name="Batch 2 Test Learner",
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
# 1. QA Item #13: allow_direct_final_answer (Unit Tests)
# ---------------------------------------------------------------------------


def test_item13_default_retains_strict_multiline_rejection() -> None:
    """Direct unit calls with default allow_direct_final_answer=False still reject 1-line answers."""
    # Linear equation multi-line
    res_lin = grade_multi_line_steps(
        "x = 4",
        ["3x = 12", "x = 4"],
        task_id="solve_linear_both_sides",
    )
    assert not res_lin.is_correct

    # Quadratic equation multi-line
    res_quad = grade_multi_line_steps(
        "x = -2 or x = 3",
        ["x^2 - x - 6 = 0", "(x + 2)(x - 3) = 0", "x + 2 = 0 or x - 3 = 0", "x = -2 or x = 3"],
        task_id="quad_trinomial_rearrange",
    )
    assert not res_quad.is_correct

    # Algebraic expansion multi-line
    res_alg = grade_multi_line_steps(
        "3x^2 + 7x - 7",
        ["5x^2 + 4x - 2 - 2x^2 + 3x - 5", "3x^2 + 7x - 7"],
        task_id="alg_subtract_poly_from_poly",
    )
    assert not res_alg.is_correct

    # Factorisation multi-line
    res_fac = grade_multi_line_steps(
        "2(x + 3)(x - 3)",
        ["2(x^2 - 9)", "2(x + 3)(x - 3)"],
        task_id="dots_hcf_first_steps",
    )
    assert not res_fac.is_correct


def test_item13_direct_final_answer_accepts_valid_single_line_and_preserves_ast_guards() -> None:
    """allow_direct_final_answer=True accepts valid final answers while rejecting unsimplified/unfactored echoes."""
    # Linear equation: accepts valid final value, rejects unsimplified or equation echo, rejects [final, final]
    assert grade_multi_line_steps(
        "x = 4",
        ["3x = 12", "x = 4"],
        task_id="solve_linear_both_sides",
        allow_direct_final_answer=True,
    ).is_correct
    assert grade_multi_line_steps(
        "4",
        ["3x = 12", "x = 4"],
        task_id="solve_linear_both_sides",
        allow_direct_final_answer=True,
    ).is_correct
    assert not grade_multi_line_steps(
        "x = 12/3",
        ["3x = 12", "x = 4"],
        task_id="solve_linear_both_sides",
        allow_direct_final_answer=True,
    ).is_correct
    assert not grade_multi_line_steps(
        "5x + 3 = 2x + 15",
        ["3x = 12", "x = 4"],
        task_id="solve_linear_both_sides",
        allow_direct_final_answer=True,
    ).is_correct
    assert not grade_multi_line_steps(
        "x = 4\nx = 4",
        ["3x = 12", "x = 4"],
        task_id="solve_linear_both_sides",
        allow_direct_final_answer=True,
    ).is_correct

    # Quadratic equation: accepts both roots, rejects single root when 2 distinct roots exist
    quad_targets = [
        "x^2 - x - 6 = 0",
        "(x + 2)(x - 3) = 0",
        "x + 2 = 0 or x - 3 = 0",
        "x = -2 or x = 3",
    ]
    assert grade_multi_line_steps(
        "x = 3 or x = -2",
        quad_targets,
        task_id="quad_trinomial_rearrange",
        allow_direct_final_answer=True,
    ).is_correct
    assert not grade_multi_line_steps(
        "x = 3",
        quad_targets,
        task_id="quad_trinomial_rearrange",
        allow_direct_final_answer=True,
    ).is_correct

    # Factorisation: accepts completely factored product, rejects unfactored / partially factored echo
    assert grade_multi_line_steps(
        "2(x + 3)(x - 3)",
        ["2(x^2 - 9)", "2(x + 3)(x - 3)"],
        task_id="dots_hcf_first_steps",
        required_form=RequiredASTForm.FACTORED_PRODUCT,
        allow_direct_final_answer=True,
    ).is_correct
    assert not grade_multi_line_steps(
        "2(x^2 - 9)",
        ["2(x^2 - 9)", "2(x + 3)(x - 3)"],
        task_id="dots_hcf_first_steps",
        required_form=RequiredASTForm.FACTORED_PRODUCT,
        allow_direct_final_answer=True,
    ).is_correct
    assert not grade_multi_line_steps(
        "2x^2 - 18",
        ["2(x^2 - 9)", "2(x + 3)(x - 3)"],
        task_id="dots_hcf_first_steps",
        required_form=RequiredASTForm.FACTORED_PRODUCT,
        allow_direct_final_answer=True,
    ).is_correct

    # Algebraic expansion: accepts simplified polynomial, rejects unexpanded / uncollected echo
    assert grade_multi_line_steps(
        "3x^2 + 7x - 7",
        ["5x^2 + 4x - 2 - 2x^2 + 3x - 5", "3x^2 + 7x - 7"],
        task_id="alg_subtract_poly_from_poly",
        allow_direct_final_answer=True,
    ).is_correct
    assert not grade_multi_line_steps(
        "5x^2 + 4x - 2 - 2x^2 + 3x - 5",
        ["5x^2 + 4x - 2 - 2x^2 + 3x - 5", "3x^2 + 7x - 7"],
        task_id="alg_subtract_poly_from_poly",
        allow_direct_final_answer=True,
    ).is_correct


def test_item13_retry_rejects_single_line_with_working_steps_required() -> None:
    """Retry states (S1_SOCRATIC_RETRY / S2_SOCRATIC_GUIDED) reject 1-line answers with WORKING_STEPS_REQUIRED."""
    for state in ("S1_SOCRATIC_RETRY", "S2_SOCRATIC_GUIDED"):
        res_lin = grade_submission(
            "x = 4",
            ["3x = 12", "x = 4"],
            grading_mode="symbolic_exact",
            ui_input_type="multi_line_steps",
            task_id="solve_linear_both_sides",
            fsm_state=state,
            allow_direct_final_answer=False,
        )
        assert not res_lin.is_correct
        assert res_lin.reason == "WORKING_STEPS_REQUIRED"
        assert res_lin.detail_message is not None
        assert "step by step" in res_lin.detail_message.lower()

        res_alg = grade_submission(
            "3x^2 + 7x - 7",
            ["5x^2 + 4x - 2 - 2x^2 + 3x - 5", "3x^2 + 7x - 7"],
            grading_mode="symbolic_exact",
            ui_input_type="multi_line_steps",
            task_id="alg_subtract_poly_from_poly",
            fsm_state=state,
            allow_direct_final_answer=False,
        )
        assert not res_alg.is_correct
        assert res_alg.reason == "WORKING_STEPS_REQUIRED"


def test_item13_explicit_opt_outs_helper_and_retry_prompt() -> None:
    """gr9_equ_003 and formal proofs are opted out; non-opted-out multi-line tasks get client-safe retry prompt."""
    assert is_direct_final_answer_opted_out(node_id="gr9_equ_003") is True
    assert is_direct_final_answer_opted_out(task_id="solve_var_denom_monomial") is True
    assert is_direct_final_answer_opted_out(statement_reason_spec={"mode": "two_part_proof"}) is True
    assert is_direct_final_answer_opted_out(assessment_modality="EUCLIDEAN_INLINE_PROOF") is True
    assert is_direct_final_answer_opted_out(node_id="gr9_equ_001", task_id="solve_linear_both_sides") is False

    # Even if allow_direct_final_answer=True is passed, gr9_equ_003 MUST reject 1-line answers
    res_vd = grade_multi_line_steps(
        "x = 3",
        ["x != 0", "4 + 2x = 10", "x = 3"],
        task_id="solve_var_denom_monomial",
        allow_direct_final_answer=True,
    )
    assert not res_vd.is_correct

    prompt = build_multiline_retry_working_prompt(
        {
            "ui_input_type": "multi_line_steps",
            "node_id": "gr9_equ_001",
            "task_id": "solve_linear_both_sides",
            "canonical_expr_strings": ["3x = 12", "x = 4"],
        }
    )
    assert prompt is not None
    assert prompt["mode"] == "multi_line_steps"
    assert prompt["min_rows"] == 2
    assert "3x = 12" not in prompt["prompt_hint"]
    assert "x = 4" not in prompt["prompt_hint"]

    assert (
        build_multiline_retry_working_prompt(
            {
                "ui_input_type": "multi_line_steps",
                "node_id": "gr9_equ_003",
                "task_id": "solve_var_denom_monomial",
                "canonical_expr_strings": ["x != 0", "4 + 2x = 10", "x = 3"],
            }
        )
        is None
    )


# ---------------------------------------------------------------------------
# 2. Tier 1 SymPy/AST Error-Diff Socratic Engine (AX-002)
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("submitted", "target", "prev_valid", "prompt_ctx", "expected_cat"),
    [
        ("-7", "7", None, None, "SIGN_ERROR"),
        ("x = -4", "x = 4", "3x = 12", None, "SIGN_ERROR"),
        ("-3x + 5", "3x - 5", None, None, "SIGN_ERROR"),
        ("3/2", "2/3", None, None, "RECIPROCAL_FLIP"),
        ("x = 2/5", "x = 5/2", "2x = 5", None, "RECIPROCAL_FLIP"),
        ("(x - 1)/(x + 2)", "(x + 2)/(x - 1)", None, None, "RECIPROCAL_FLIP"),
        ("x = 36", "x = 4", "3x = 12", None, "INVERSE_OPERATION_SWAP"),
        ("x = 17", "x = 7", "x + 5 = 12", None, "INVERSE_OPERATION_SWAP"),
        ("x = 7", "x = 17", "x - 5 = 12", None, "INVERSE_OPERATION_SWAP"),
        ("3x + 4", "3x + 12", "3(x + 4)", None, "INCOMPLETE_DISTRIBUTION"),
        ("2x + 3 = 10", "2x + 6 = 10", "2(x + 3) = 10", None, "INCOMPLETE_DISTRIBUTION"),
        ("-2x - 5", "-2x + 5", "-(2x - 5)", None, "INCOMPLETE_DISTRIBUTION"),
        ("3x + 4", "3x + 12", None, "Expand and simplify: $3(x + 4)$", "INCOMPLETE_DISTRIBUTION"),
        ("x^2", "2x", None, None, "EXPONENT_OR_LIKE_TERMS_CONFUSION"),
        ("5x^2", "5x", None, None, "EXPONENT_OR_LIKE_TERMS_CONFUSION"),
        ("x^6", "x^5", None, None, "EXPONENT_OR_LIKE_TERMS_CONFUSION"),
        ("2^6", "2^5", None, None, "EXPONENT_OR_LIKE_TERMS_CONFUSION"),
        ("3x + 5", "3x + 9", None, None, "CONSTANT_ARITHMETIC_SLIP"),
        ("2x^2 - 4x + 1", "2x^2 - 4x - 3", None, None, "CONSTANT_ARITHMETIC_SLIP"),
        ("6x", "5x", None, None, "COEFFICIENT_SLIP"),
        ("4x^2", "8x^2", None, None, "COEFFICIENT_SLIP"),
        ("5x + 3", "4x + 3", None, None, "COEFFICIENT_SLIP"),
    ],
)
def test_ax002_tier1_socratic_error_diff_classifiers(
    submitted: str,
    target: str,
    prev_valid: str | None,
    prompt_ctx: str | None,
    expected_cat: str,
) -> None:
    """All 7 deterministic Tier 1 classifiers emit targeted Socratic questions without leaking answers."""
    diff = diagnose_socratic_error_diff(
        submitted,
        target,
        previous_valid_raw=prev_valid,
        prompt_context=prompt_ctx,
    )
    assert isinstance(diff, SocraticErrorDiff)
    assert diff.error_category == expected_cat
    q = diff.socratic_question_sa_latex
    assert "?" in q
    assert "look at the example" not in q.lower()
    # Canonical target answer must never be leaked inside the Socratic question
    assert target.strip() not in q


def test_ax002_safe_on_equivalent_and_malformed_inputs() -> None:
    """Equivalent answers and unparseable junk return None safely without crashing."""
    assert diagnose_socratic_error_diff("2x + 6", "6 + 2x") is None
    assert diagnose_socratic_error_diff("x = 4", "4") is None
    assert diagnose_socratic_error_diff(")))(((", "2x + 6") is None
    assert diagnose_socratic_error_diff("", "2x + 6") is None
    assert diagnose_socratic_error_diff("hello world !!!", "3x + 1") is None


# ---------------------------------------------------------------------------
# 3. Per-Line Diagnostics (AX-003)
# ---------------------------------------------------------------------------


def test_ax003_per_line_diagnostics_correct_incorrect_carry_through() -> None:
    """Line 1 correct, Line 2 sign error, Line 3 carry-through returns ['correct', 'incorrect', 'carry_through']."""
    # Equation: 5x + 3 = 2x + 15 -> 3x = 12 -> x = 4
    user_steps = [
        "5x - 2x = 15 - 3",  # Line 1: correct (root = 4)
        "3x = -12",          # Line 2: sign error (root = -4)
        "x = -4",            # Line 3: carries through Line 2 (root = -4)
    ]
    targets = ["3x = 12", "x = 4"]

    diags = evaluate_multiline_diagnostics(
        user_steps,
        targets,
        task_id="solve_linear_both_sides",
    )
    assert len(diags) == 3
    assert all(isinstance(d, LineDiagnostic) for d in diags)
    assert [d.line_index for d in diags] == [0, 1, 2]
    assert [d.step_number for d in diags] == [1, 2, 3]
    assert [d.status for d in diags] == ["correct", "incorrect", "carry_through"]

    # Line 1: concise encouragement
    assert "correct" in diags[0].feedback_sa_latex.lower()
    assert diags[0].error_category is None

    # Line 2: targeted SIGN_ERROR Socratic question
    assert diags[1].error_category == "SIGN_ERROR"
    assert "?" in diags[1].feedback_sa_latex
    assert "sign" in diags[1].feedback_sa_latex.lower()
    assert "look at the example" not in diags[1].feedback_sa_latex.lower()

    # Line 3: carry-through guidance
    assert diags[2].error_category is None
    assert "follows correctly" in diags[2].feedback_sa_latex.lower()
    assert "earlier error" in diags[2].feedback_sa_latex.lower()


def test_ax003_algebraic_multiline_diagnostics_and_carry_through() -> None:
    """Algebraic simplification evaluates all lines and detects carry-through after a constant slip."""
    # Target: (5x^2 + 4x - 2) - (2x^2 - 3x + 5) = 3x^2 + 7x - 7
    user_steps = [
        "5x^2 + 4x - 2 - 2x^2 + 3x - 5",  # Line 1: correct
        "3x^2 + 7x + 3",                  # Line 2: constant arithmetic slip (-2 - 5 miscomputed as +3)
        "7x + 3x^2 + 3",                  # Line 3: equivalent to Line 2 (carry-through)
    ]
    targets = ["5x^2 + 4x - 2 - 2x^2 + 3x - 5", "3x^2 + 7x - 7"]

    diags = evaluate_multiline_diagnostics(
        user_steps,
        targets,
        task_id="alg_subtract_poly_from_poly",
    )
    assert [d.status for d in diags] == ["correct", "incorrect", "carry_through"]
    assert diags[1].error_category == "CONSTANT_ARITHMETIC_SLIP"
    assert "?" in diags[1].feedback_sa_latex


# ---------------------------------------------------------------------------
# 4. End-to-End Async API Tests (/v1/practice/next & /v1/practice/submit)
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_item13_api_attempt1_accepts_single_line_and_rejects_echo(
    async_client: AsyncClient,
    db_session: AsyncSession,
) -> None:
    """Attempt 1 (S0_ACTIVE) accepts a valid 1-line final answer on multi_line_steps and rejects unsimplified echoes."""
    learner_id = await _create_unlocked_learner(db_session, ["gr9_equ_001", "gr9_alg_002"])

    # A) gr9_equ_001 (Linear Equations): Attempt 1 accepts 1-line final answer
    next_eq = await async_client.get(
        "/v1/practice/next",
        params={"learner_id": str(learner_id), "node_id": "gr9_equ_001", "cognitive_level": 1, "seed": 1},
    )
    assert next_eq.status_code == 200
    eq_data = next_eq.json()
    assert eq_data["ui_input_type"] == "multi_line_steps"
    assert eq_data["allow_direct_final_answer"] is True

    sess_eq = await db_session.get(ActiveProblemSession, uuid.UUID(eq_data["problem_instance_id"]))
    assert sess_eq is not None
    final_ans_eq = sess_eq.canonical_solution_server_only["canonical_expr_strings"][-1]

    sub_eq = await async_client.post(
        "/v1/practice/submit",
        json={
            "learner_id": str(learner_id),
            "problem_instance_id": eq_data["problem_instance_id"],
            "raw_input": final_ans_eq,
            "event_id": str(uuid.uuid4()),
            "client_timestamp": datetime.now(UTC).isoformat(),
        },
    )
    assert sub_eq.status_code == 200
    assert sub_eq.json()["evaluation_status"] == EvaluationStatusEnum.CORRECT.value

    # B) gr9_alg_002 (KP2 multi_line_steps): rejects uncollected echo, accepts simplified 1-line answer
    next_alg = await async_client.get(
        "/v1/practice/next",
        params={"learner_id": str(learner_id), "node_id": "gr9_alg_002", "cognitive_level": 2, "seed": 1},
    )
    assert next_alg.status_code == 200
    alg_data = next_alg.json()
    assert alg_data["ui_input_type"] == "multi_line_steps"
    assert alg_data["allow_direct_final_answer"] is True

    sess_alg = await db_session.get(ActiveProblemSession, uuid.UUID(alg_data["problem_instance_id"]))
    assert sess_alg is not None
    canon_alg = sess_alg.canonical_solution_server_only["canonical_expr_strings"]
    uncollected_step1 = canon_alg[0]
    final_alg = canon_alg[-1]

    # Uncollected Step 1 echo alone on Attempt 1 must be rejected and offer the 1-slip retry fork
    sub_echo = await async_client.post(
        "/v1/practice/submit",
        json={
            "learner_id": str(learner_id),
            "problem_instance_id": alg_data["problem_instance_id"],
            "raw_input": uncollected_step1,
            "event_id": str(uuid.uuid4()),
            "client_timestamp": datetime.now(UTC).isoformat(),
        },
    )
    assert sub_echo.status_code == 200
    echo_body = sub_echo.json()
    assert echo_body["evaluation_status"] == EvaluationStatusEnum.INCORRECT.value
    assert echo_body["fsm_state"] == FSMStateEnum.S0_ACTIVE.value
    assert echo_body["retry_fork_active"] is True
    assert echo_body["slip_retry_available"] is True

    choice_alg = await async_client.post(
        "/v1/practice/retry-choice",
        json={
            "learner_id": str(learner_id),
            "problem_instance_id": alg_data["problem_instance_id"],
            "choice": "step_by_step",
        },
    )
    assert choice_alg.status_code == 200
    assert choice_alg.json()["fsm_state"] == FSMStateEnum.S1_SOCRATIC_RETRY.value
    assert choice_alg.json()["retry_working_prompt"] is not None
    assert choice_alg.json()["retry_working_prompt"]["mode"] == "multi_line_steps"

    # Fresh gr9_alg_002 problem: simplified 1-line final answer succeeds on Attempt 1
    next_alg2 = await async_client.get(
        "/v1/practice/next",
        params={"learner_id": str(learner_id), "node_id": "gr9_alg_002", "cognitive_level": 2, "seed": 2},
    )
    assert next_alg2.status_code == 200
    alg2_data = next_alg2.json()
    sess_alg2 = await db_session.get(ActiveProblemSession, uuid.UUID(alg2_data["problem_instance_id"]))
    assert sess_alg2 is not None
    final_alg2 = sess_alg2.canonical_solution_server_only["canonical_expr_strings"][-1]

    sub_alg_ok = await async_client.post(
        "/v1/practice/submit",
        json={
            "learner_id": str(learner_id),
            "problem_instance_id": alg2_data["problem_instance_id"],
            "raw_input": final_alg2,
            "event_id": str(uuid.uuid4()),
            "client_timestamp": datetime.now(UTC).isoformat(),
        },
    )
    assert sub_alg_ok.status_code == 200
    assert sub_alg_ok.json()["evaluation_status"] == EvaluationStatusEnum.CORRECT.value
    assert final_alg != ""


@pytest.mark.asyncio
async def test_item13_api_retry_requires_working_steps_and_returns_diagnostics(
    async_client: AsyncClient,
    db_session: AsyncSession,
) -> None:
    """Retry rejects bare 1-line final answer with WORKING_STEPS_REQUIRED; multi-line error returns line_diagnostics."""
    learner_id = await _create_unlocked_learner(db_session, ["gr9_equ_001"])

    # 1. Start a gr9_equ_001 session
    next_res = await async_client.get(
        "/v1/practice/next",
        params={"learner_id": str(learner_id), "node_id": "gr9_equ_001", "cognitive_level": 1, "seed": 3},
    )
    assert next_res.status_code == 200
    prob = next_res.json()
    sess = await db_session.get(ActiveProblemSession, uuid.UUID(prob["problem_instance_id"]))
    assert sess is not None
    canon = sess.canonical_solution_server_only["canonical_expr_strings"]
    final_ans = canon[-1]  # e.g. "x = 4"
    val_str = final_ans.split("=")[-1].strip()
    neg_val = f"-({val_str})" if not val_str.startswith("-") else val_str[1:]

    # 2. Attempt 1: submit opposite sign -> 1-slip retry fork + SIGN_ERROR (then Path A -> S1_SOCRATIC_RETRY + retry_working_prompt)
    sub1 = await async_client.post(
        "/v1/practice/submit",
        json={
            "learner_id": str(learner_id),
            "problem_instance_id": prob["problem_instance_id"],
            "raw_input": f"x = {neg_val}",
            "event_id": str(uuid.uuid4()),
            "client_timestamp": datetime.now(UTC).isoformat(),
        },
    )
    assert sub1.status_code == 200
    body1 = sub1.json()
    assert body1["evaluation_status"] == EvaluationStatusEnum.INCORRECT.value
    assert body1["fsm_state"] == FSMStateEnum.S0_ACTIVE.value
    assert body1["retry_fork_active"] is True
    assert body1["slip_retry_available"] is True
    assert body1["error_category"] == "SIGN_ERROR"
    assert "?" in body1["feedback_sa_latex"]

    choice1 = await async_client.post(
        "/v1/practice/retry-choice",
        json={
            "learner_id": str(learner_id),
            "problem_instance_id": prob["problem_instance_id"],
            "choice": "step_by_step",
        },
    )
    assert choice1.status_code == 200
    c1_body = choice1.json()
    assert c1_body["fsm_state"] == FSMStateEnum.S1_SOCRATIC_RETRY.value
    assert c1_body["retry_working_prompt"] is not None
    assert c1_body["retry_working_prompt"]["mode"] == "multi_line_steps"
    assert c1_body["retry_working_prompt"]["min_rows"] >= 2

    # 3. Retry (S1_SOCRATIC_RETRY): bare 1-line final answer (even correct!) is rejected with WORKING_STEPS_REQUIRED
    sub2 = await async_client.post(
        "/v1/practice/submit",
        json={
            "learner_id": str(learner_id),
            "problem_instance_id": prob["problem_instance_id"],
            "raw_input": final_ans,
            "event_id": str(uuid.uuid4()),
            "client_timestamp": datetime.now(UTC).isoformat(),
        },
    )
    assert sub2.status_code == 200
    body2 = sub2.json()
    assert body2["evaluation_status"] == EvaluationStatusEnum.INCORRECT.value
    assert "step by step" in body2["feedback_sa_latex"].lower()
    assert body2["trap_diagnostic_triggered"] is True

    # 3b. Retry (S1_SOCRATIC_RETRY) with proper multi-line working IS accepted
    next_ok = await async_client.get(
        "/v1/practice/next",
        params={"learner_id": str(learner_id), "node_id": "gr9_equ_001", "cognitive_level": 1, "seed": 4},
    )
    assert next_ok.status_code == 200
    prob_ok = next_ok.json()
    sess_ok = await db_session.get(ActiveProblemSession, uuid.UUID(prob_ok["problem_instance_id"]))
    assert sess_ok is not None
    canon_ok = sess_ok.canonical_solution_server_only["canonical_expr_strings"]
    # Trigger 1-slip fork then enter S1_SOCRATIC_RETRY via step_by_step
    sub_err = await async_client.post(
        "/v1/practice/submit",
        json={
            "learner_id": str(learner_id),
            "problem_instance_id": prob_ok["problem_instance_id"],
            "raw_input": "x = 999",
            "event_id": str(uuid.uuid4()),
            "client_timestamp": datetime.now(UTC).isoformat(),
        },
    )
    assert sub_err.status_code == 200
    assert sub_err.json()["fsm_state"] == FSMStateEnum.S0_ACTIVE.value
    assert sub_err.json()["retry_fork_active"] is True
    choice_ok = await async_client.post(
        "/v1/practice/retry-choice",
        json={
            "learner_id": str(learner_id),
            "problem_instance_id": prob_ok["problem_instance_id"],
            "choice": "step_by_step",
        },
    )
    assert choice_ok.status_code == 200
    assert choice_ok.json()["fsm_state"] == FSMStateEnum.S1_SOCRATIC_RETRY.value
    assert choice_ok.json()["retry_working_prompt"] is not None
    # Now submit full multi-line steps in S1_SOCRATIC_RETRY -> CORRECT
    sub_pass = await async_client.post(
        "/v1/practice/submit",
        json={
            "learner_id": str(learner_id),
            "problem_instance_id": prob_ok["problem_instance_id"],
            "raw_input": "\n".join(canon_ok),
            "event_id": str(uuid.uuid4()),
            "client_timestamp": datetime.now(UTC).isoformat(),
        },
    )
    assert sub_pass.status_code == 200
    assert sub_pass.json()["evaluation_status"] == EvaluationStatusEnum.CORRECT.value

    # 4. Multi-line submission with Line 1 correct, Line 2 sign error, Line 3 carry-through -> line_diagnostics!
    next_res2 = await async_client.get(
        "/v1/practice/next",
        params={"learner_id": str(learner_id), "node_id": "gr9_equ_001", "cognitive_level": 1, "seed": 5},
    )
    assert next_res2.status_code == 200
    prob2 = next_res2.json()
    sess2 = await db_session.get(ActiveProblemSession, uuid.UUID(prob2["problem_instance_id"]))
    assert sess2 is not None
    p2 = sess2.seed_parameters
    a_val, b_val, c_val, d_val = int(p2["a"]), int(p2["b"]), int(p2["c"]), int(p2["d"])
    coeff = a_val - c_val
    rhs_val = d_val - b_val
    # Line 1: valid rearrangement; Line 2: negated RHS (sign error); Line 3: carries through Line 2
    line1 = f"{a_val}x - {c_val}x = {d_val} - ({b_val})"
    line2 = f"{coeff}x = {-rhs_val}"
    line3 = f"x = {-rhs_val}/{coeff}"

    sub_ml = await async_client.post(
        "/v1/practice/submit",
        json={
            "learner_id": str(learner_id),
            "problem_instance_id": prob2["problem_instance_id"],
            "raw_input": f"{line1}\n{line2}\n{line3}",
            "event_id": str(uuid.uuid4()),
            "client_timestamp": datetime.now(UTC).isoformat(),
        },
    )
    assert sub_ml.status_code == 200
    ml_body = sub_ml.json()
    assert ml_body["evaluation_status"] == EvaluationStatusEnum.INCORRECT.value
    assert ml_body["line_diagnostics"] is not None
    assert len(ml_body["line_diagnostics"]) == 3
    assert [d["status"] for d in ml_body["line_diagnostics"]] == [
        "correct",
        "incorrect",
        "carry_through",
    ]
    assert ml_body["error_category"] == "SIGN_ERROR"
    assert "?" in ml_body["line_diagnostics"][1]["feedback_sa_latex"]


@pytest.mark.asyncio
async def test_item13_api_opt_outs_gr9_equ_003_and_two_part_proof(
    async_client: AsyncClient,
    db_session: AsyncSession,
) -> None:
    """gr9_equ_003 (domain restriction) and Wave 5B two_part_proof NEVER allow direct 1-line answers on Attempt 1."""
    learner_id = await _create_unlocked_learner(db_session, ["gr9_equ_003", "gr9_ssg_003"])

    # A) gr9_equ_003: allow_direct_final_answer is False and 1-line final answer is rejected on Attempt 1
    next_vd = await async_client.get(
        "/v1/practice/next",
        params={"learner_id": str(learner_id), "node_id": "gr9_equ_003", "cognitive_level": 1, "seed": 1},
    )
    assert next_vd.status_code == 200
    vd_data = next_vd.json()
    assert vd_data["ui_input_type"] == "multi_line_steps"
    assert vd_data["allow_direct_final_answer"] is False

    sess_vd = await db_session.get(ActiveProblemSession, uuid.UUID(vd_data["problem_instance_id"]))
    assert sess_vd is not None
    vd_final = sess_vd.canonical_solution_server_only["canonical_expr_strings"][-1]

    sub_vd = await async_client.post(
        "/v1/practice/submit",
        json={
            "learner_id": str(learner_id),
            "problem_instance_id": vd_data["problem_instance_id"],
            "raw_input": vd_final,
            "event_id": str(uuid.uuid4()),
            "client_timestamp": datetime.now(UTC).isoformat(),
        },
    )
    assert sub_vd.status_code == 200
    assert sub_vd.json()["evaluation_status"] == EvaluationStatusEnum.INCORRECT.value

    # B) Wave 5B formal proof (two_part_proof) on gr9_ssg_003: allow_direct_final_answer is False
    proof_kp: int | None = None
    proof_seed: int | None = None
    node_stub = SimpleNamespace(id="gr9_ssg_003")
    for kp in (2, 3, 4, 1):
        for s in range(1, 10):
            b = generate_problem_for_node(node_stub, cognitive_level=kp, seed=s)
            if b.statement_reason_spec is not None and b.statement_reason_spec.mode == "two_part_proof":
                proof_kp, proof_seed = kp, s
                break
        if proof_kp is not None:
            break
    assert proof_kp is not None and proof_seed is not None

    next_pf = await async_client.get(
        "/v1/practice/next",
        params={
            "learner_id": str(learner_id),
            "node_id": "gr9_ssg_003",
            "cognitive_level": proof_kp,
            "seed": proof_seed,
        },
    )
    assert next_pf.status_code == 200
    pf_data = next_pf.json()
    assert pf_data["statement_reason_spec"] is not None
    assert pf_data["statement_reason_spec"]["mode"] == "two_part_proof"
    assert pf_data["allow_direct_final_answer"] is False

    sess_pf = await db_session.get(ActiveProblemSession, uuid.UUID(pf_data["problem_instance_id"]))
    assert sess_pf is not None
    pf_raw = sess_pf.canonical_solution_server_only["canonical_expr_strings"][-1]
    # Submit ONLY the bare final conclusion statement (1 line, without proof rows)
    pf_rows = json.loads(pf_raw)
    pf_bare_conclusion = str(pf_rows[-1]["statement"])

    sub_pf = await async_client.post(
        "/v1/practice/submit",
        json={
            "learner_id": str(learner_id),
            "problem_instance_id": pf_data["problem_instance_id"],
            "raw_input": pf_bare_conclusion,
            "event_id": str(uuid.uuid4()),
            "client_timestamp": datetime.now(UTC).isoformat(),
        },
    )
    assert sub_pf.status_code == 200
    assert sub_pf.json()["evaluation_status"] in {
        EvaluationStatusEnum.INCORRECT.value,
        EvaluationStatusEnum.FORMAT_INTERCEPT.value,
    }
