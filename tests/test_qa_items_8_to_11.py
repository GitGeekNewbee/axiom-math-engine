"""Focused regression tests for QA Items #8–#12 (gr9_alg_010, multi-line grading & leading-1 fractions)."""

from __future__ import annotations

import uuid
from datetime import UTC, datetime
from types import SimpleNamespace

import pytest
from app.db.models import (
    ActiveProblemSession,
    EvaluationStatusEnum,
    LearnerNodeState,
    NodeStatusEnum,
    Profile,
)
from app.generators.grading import grade_multi_line_steps, grade_submission
from app.generators.registry import generate_problem_for_node
from app.generators.spec_engine import evaluate_trap_diagnostics, load_node_spec
from app.notation.ast_forms import RequiredASTForm
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession


def _grade(bundle, raw_input: str | list[str]):
    return grade_submission(
        raw_input=raw_input,
        target_answers=bundle.canonical_expr_strings,
        grading_mode=bundle.grading_mode,
        required_form=bundle.required_ast_form,
        rounding=bundle.rounding,
        ui_input_type=bundle.ui_input_type,
        correct_option_id=bundle.correct_option_id,
        part_grading_modes=bundle.part_grading_modes,
        task_id=bundle.task_id,
        seed_parameters=bundle.seed_parameters,
    )


# ---------------------------------------------------------------------------
# Item #8: gr9_alg_010 KP1 multi_line_steps & Worked Example task alignment
# ---------------------------------------------------------------------------


def test_item8_gr9_alg_010_kp1_simplification_uses_multi_line_steps() -> None:
    """KP1 simplification tasks require multi_line_steps; domain-restriction tasks remain math_input."""
    node = SimpleNamespace(id="gr9_alg_010")
    saw_hcf_simp = False
    saw_restriction = False

    for seed in range(1, 21):
        bundle = generate_problem_for_node(node, cognitive_level=1, seed=seed)
        if bundle.task_id == "simp_hcf_over_monomial":
            saw_hcf_simp = True
            p = bundle.seed_parameters
            assert bundle.ui_input_type == "multi_line_steps"
            assert bundle.expected_arity == 2
            assert len(bundle.canonical_expr_strings) == 2

            # 2-line factored -> simplified progression passes
            assert _grade(bundle, [p["step1"], p["expected"]]).is_correct
            assert _grade(bundle, f"{p['step1']}\n{p['expected']}").is_correct

            # 3-line partial HCF -> full HCF -> simplified progression also passes
            partial_num = f"({p['k']}(x^2 {p['m_str']}x))/({p['den_latex']})"
            assert _grade(bundle, [partial_num, p["step1"], p["expected"]]).is_correct

            # Single-line final answer without working is rejected
            assert not _grade(bundle, p["expected"]).is_correct
            # Echoing unfactored prompt on Line 1 is rejected
            assert not _grade(
                bundle, [f"({p['num_latex']})/({p['den_latex']})", p["expected"]]
            ).is_correct
            # Repeating final answer on both lines is rejected
            assert not _grade(bundle, [p["expected"], p["expected"]]).is_correct
        elif bundle.task_id == "simp_restriction_find":
            saw_restriction = True
            assert bundle.ui_input_type == "math_input"
            assert bundle.expected_arity == 1

    assert saw_hcf_simp and saw_restriction


def test_item8_gr9_alg_010_worked_example_matches_active_task_without_spoilers() -> None:
    """Every gr9_alg_010 bundle pairs its practice task with a concept-matched, non-spoiler worked example."""
    node = SimpleNamespace(id="gr9_alg_010")

    # Specifically verify KP1 Seed 1 (simplification task must NOT show a domain-restriction worked example)
    b_seed1 = generate_problem_for_node(node, cognitive_level=1, seed=1)
    assert b_seed1.task_id == "simp_hcf_over_monomial"
    assert b_seed1.worked_example is not None
    we_prompt_1 = b_seed1.worked_example.example_prompt_sa_latex.lower()
    assert "simplify" in we_prompt_1
    assert "undefined" not in we_prompt_1
    assert b_seed1.worked_example.example_prompt_sa_latex != b_seed1.prompt_sa_latex
    assert (
        b_seed1.worked_example.faded_step_canonical_answer
        != b_seed1.canonical_expr_strings[-1]
    )

    for kp in (1, 2, 3, 4):
        for seed in range(1, 25):
            bundle = generate_problem_for_node(node, cognitive_level=kp, seed=seed)
            we = bundle.worked_example
            assert we is not None
            assert we.example_prompt_sa_latex != bundle.prompt_sa_latex
            assert we.faded_step_canonical_answer != bundle.canonical_expr_strings[-1]

            we_low = we.example_prompt_sa_latex.lower()
            if bundle.task_id == "simp_restriction_find":
                assert "undefined" in we_low
            else:
                assert "undefined" not in we_low
                assert "simplify" in we_low or "factorise" in we_low or "extract" in we_low


# ---------------------------------------------------------------------------
# Item #11: Multi-step intermediate DOTS grading & unbalanced-bracket diagnostics
# ---------------------------------------------------------------------------


def test_item11_three_line_intermediate_dots_and_hcf_progressions_pass() -> None:
    """3-line intermediate HCF/DOTS factorisation progressions pass for algebraic fractions."""
    # Exact problem from QA Item #11: (4x^2 - 8x - 60) / (8x^2 - 200)
    canonical_targets = [
        "(4(x + 3)(x - 5))/(8(x + 5)(x - 5))",
        "(x + 3)/(2(x + 5))",
    ]

    # Progression A: HCF extracted on denominator (DOTS not yet expanded) -> full DOTS -> final
    prog_a = "\n".join(
        [
            "(4(x + 3)(x - 5))/(8(x^2 - 25))",
            "(4(x + 3)(x - 5))/(8(x + 5)(x - 5))",
            "(x + 3)/(2(x + 5))",
        ]
    )
    res_a = grade_submission(
        raw_input=prog_a,
        target_answers=canonical_targets,
        grading_mode="symbolic_exact",
        required_form=RequiredASTForm.SIMPLIFIED_RATIONAL,
        ui_input_type="multi_line_steps",
        task_id="simp_hcf_trinomial_over_hcf_dots",
    )
    assert res_a.is_correct, f"Expected 3-line intermediate DOTS progression to pass: {res_a}"

    # Progression B: HCF extracted from both first -> trinomial + DOTS -> final
    prog_b = "\n".join(
        [
            "(4(x^2 - 2x - 15))/(8(x^2 - 25))",
            "(4(x + 3)(x - 5))/(8(x + 5)(x - 5))",
            "(x + 3)/(2(x + 5))",
        ]
    )
    res_b = grade_multi_line_steps(
        prog_b,
        canonical_targets,
        task_id="simp_hcf_trinomial_over_hcf_dots",
    )
    assert res_b.is_correct, f"Expected HCF-first 3-line progression to pass: {res_b}"

    # Progression C: 4-line HCF -> full factorisation -> cancel binomial -> reduce numeric HCF
    prog_c = "\n".join(
        [
            "(4(x^2 - 2x - 15))/(8(x^2 - 25))",
            "(4(x + 3)(x - 5))/(8(x + 5)(x - 5))",
            "(4(x + 3))/(8(x + 5))",
            "(x + 3)/(2(x + 5))",
        ]
    )
    res_c = grade_multi_line_steps(
        prog_c,
        canonical_targets,
        task_id="simp_hcf_trinomial_over_hcf_dots",
    )
    assert res_c.is_correct, f"Expected 4-line progression to pass: {res_c}"

    # 2-line progression that skips DOTS factorisation completely is still rejected
    skipped_dots = "\n".join(
        [
            "(4(x + 3)(x - 5))/(8(x^2 - 25))",
            "(x + 3)/(2(x + 5))",
        ]
    )
    res_skip = grade_multi_line_steps(
        skipped_dots,
        canonical_targets,
        task_id="simp_hcf_trinomial_over_hcf_dots",
    )
    assert not res_skip.is_correct

    # 3-line progression on simp_trinomial_over_dots (numerator first -> DOTS -> cancel)
    res_tri = grade_multi_line_steps(
        "\n".join(
            [
                "((x + 3)(x + 2))/(x^2 - 4)",
                "((x + 3)(x + 2))/((x + 2)(x - 2))",
                "(x + 3)/(x - 2)",
            ]
        ),
        ["((x + 3)(x + 2))/((x + 2)(x - 2))", "(x + 3)/(x - 2)"],
        task_id="simp_trinomial_over_dots",
    )
    assert res_tri.is_correct, f"Expected 3-line trinomial/DOTS progression to pass: {res_tri}"


def test_item11_unbalanced_brackets_return_specific_line_diagnostics() -> None:
    """Unbalanced '(' or ')' lines report the exact 1-based step number and bracket mismatch."""
    canonical_targets = [
        "(4(x + 3)(x - 5))/(8(x + 5)(x - 5))",
        "(x + 3)/(2(x + 5))",
    ]

    # Line 1 missing closing ')'
    missing_close = "\n".join(
        [
            "(4(x + 3)(x - 5))/(8(x^2 - 25)",
            "(4(x + 3)(x - 5))/(8(x + 5)(x - 5))",
            "(x + 3)/(2(x + 5))",
        ]
    )
    res1 = grade_multi_line_steps(
        missing_close,
        canonical_targets,
        task_id="simp_hcf_trinomial_over_hcf_dots",
    )
    assert not res1.is_correct
    assert res1.reason == "FORMAT_INTERCEPT"
    assert res1.detail_message is not None
    assert "Step 1" in res1.detail_message
    assert "bracket" in res1.detail_message.lower()
    assert "Could not parse your algebraic expression" not in res1.detail_message

    # Line 2 extra closing ')'
    extra_close = "\n".join(
        [
            "(4(x + 3)(x - 5))/(8(x^2 - 25))",
            "(4(x + 3)(x - 5))/(8(x + 5)(x - 5)))",
            "(x + 3)/(2(x + 5))",
        ]
    )
    res2 = grade_multi_line_steps(
        extra_close,
        canonical_targets,
        task_id="simp_hcf_trinomial_over_hcf_dots",
    )
    assert not res2.is_correct
    assert res2.reason == "FORMAT_INTERCEPT"
    assert res2.detail_message is not None
    assert "Step 2" in res2.detail_message
    assert "bracket" in res2.detail_message.lower()

    # Line 3 missing closing ')'
    line3_unmatched = "\n".join(
        [
            "(4(x + 3)(x - 5))/(8(x^2 - 25))",
            "(4(x + 3)(x - 5))/(8(x + 5)(x - 5))",
            "(x + 3)/(2(x + 5)",
        ]
    )
    res3 = grade_multi_line_steps(
        line3_unmatched,
        canonical_targets,
        task_id="simp_hcf_trinomial_over_hcf_dots",
    )
    assert not res3.is_correct
    assert res3.reason == "FORMAT_INTERCEPT"
    assert res3.detail_message is not None
    assert "Step 3" in res3.detail_message
    assert "bracket" in res3.detail_message.lower()


@pytest.mark.asyncio
async def test_item11_live_submit_unbalanced_bracket_returns_format_intercept(
    async_client: AsyncClient,
    db_session: AsyncSession,
) -> None:
    """Live /v1/practice/submit returns FORMAT_INTERCEPT with 1-based step bracket diagnostic."""
    learner_id = uuid.uuid4()
    db_session.add(Profile(id=learner_id, display_name="Thabo", enrolled_grade=9, total_xp=0))
    db_session.add(
        LearnerNodeState(
            learner_id=learner_id,
            node_id="gr9_alg_010",
            status=NodeStatusEnum.UNLOCKED.value,
        )
    )
    await db_session.commit()

    next_resp = await async_client.get(
        "/v1/practice/next",
        params={
            "learner_id": str(learner_id),
            "node_id": "gr9_alg_010",
            "cognitive_level": 1,
            "seed": 1,
        },
    )
    assert next_resp.status_code == 200
    next_data = next_resp.json()
    assert next_data["task_id"] == "simp_hcf_over_monomial"
    assert next_data["ui_input_type"] == "multi_line_steps"
    assert "undefined" not in (next_data["worked_example"]["example_prompt_sa_latex"] or "").lower()

    pid = uuid.UUID(next_data["problem_instance_id"])
    session_row = await db_session.get(ActiveProblemSession, pid)
    assert session_row is not None
    sp = session_row.seed_parameters

    bad_submit = await async_client.post(
        "/v1/practice/submit",
        json={
            "learner_id": str(learner_id),
            "problem_instance_id": str(pid),
            "raw_input": f"({sp['k']}x(x {sp['m_str']})/({sp['den_latex']})\n{sp['expected']}",
            "response_time_ms": 3200,
            "event_id": str(uuid.uuid4()),
            "client_timestamp": datetime.now(UTC).isoformat(),
        },
    )
    assert bad_submit.status_code == 200
    bad_data = bad_submit.json()
    assert bad_data["evaluation_status"] == EvaluationStatusEnum.FORMAT_INTERCEPT.value
    assert "Step 1" in bad_data["feedback_sa_latex"]
    assert "bracket" in bad_data["feedback_sa_latex"].lower()

    # Fixing the bracket immediately succeeds on the same session (no penalty burned!)
    good_submit = await async_client.post(
        "/v1/practice/submit",
        json={
            "learner_id": str(learner_id),
            "problem_instance_id": str(pid),
            "raw_input": f"{sp['step1']}\n{sp['expected']}",
            "response_time_ms": 3500,
            "event_id": str(uuid.uuid4()),
            "client_timestamp": datetime.now(UTC).isoformat(),
        },
    )
    assert good_submit.status_code == 200
    good_data = good_submit.json()
    assert good_data["evaluation_status"] == EvaluationStatusEnum.CORRECT.value
    assert good_data["counted_for_mastery"] is True


# ---------------------------------------------------------------------------
# Item #12: Redundant leading '1' in simplified algebraic fractions
# ---------------------------------------------------------------------------


def test_item12_leading_one_in_simplified_algebraic_fraction_passes_and_hcf_trap_preserved() -> None:
    """Fully reduced answers with redundant leading '1' pass; genuine HCF > 1 still triggers HCF trap."""
    spec_010 = load_node_spec("gr9_alg_010")
    hcf_trap_feedback = next(
        t["feedback"]
        for t in spec_010["trap_diagnostics"]
        if t["trap_id"] == "left_hcf_uncancelled"
    )
    assert (
        "You cancelled the common binomial factor, but a numerical HCF still divides into both the numerator and denominator"
        in hcf_trap_feedback
    )

    # Exact QA Item #12 scenario: (3(x + 2)(x + 3)) / (9(x + 3)(x - 3)) -> (x + 2)/(3(x - 3))
    step1 = "(3(x + 2)(x + 3))/(9(x + 3)(x - 3))"
    canonical_targets = [step1, "(x + 2)/(3(x - 3))"]
    seed_params = {"task_id": "simp_hcf_trinomial_over_hcf_dots", "final_expr": "(x + 2)/(3(x - 3))"}

    for valid_final in (
        "1(x + 2)/(3(x - 3))",
        "(1(x + 2))/(3(x - 3))",
        "1*(x + 2)/(3*(x - 3))",
        r"\frac{1(x + 2)}{3(x - 3)}",
        r"\dfrac{1(x + 2)}{3(x - 3)}",
    ):
        res = grade_submission(
            raw_input=f"{step1}\n{valid_final}",
            target_answers=canonical_targets,
            grading_mode="symbolic_exact",
            required_form=RequiredASTForm.SIMPLIFIED_RATIONAL,
            ui_input_type="multi_line_steps",
            task_id="simp_hcf_trinomial_over_hcf_dots",
            seed_parameters=seed_params,
        )
        assert res.is_correct, f"Expected {valid_final!r} to pass: {res}"
        # Trap diagnostic must NOT fire on a fully reduced answer with a redundant leading 1
        trap_msg = evaluate_trap_diagnostics(
            spec_010["trap_diagnostics"],
            task_id="simp_hcf_trinomial_over_hcf_dots",
            raw_input=f"{step1}\n{valid_final}",
            seed_parameters=seed_params,
            strict=True,
        )
        assert trap_msg is None, f"Unexpected trap for {valid_final!r}: {trap_msg!r}"

    # Genuine numerical HCF > 1 still fails AND still triggers the numerical-HCF trap
    unreduced_input = f"{step1}\n3(x + 2)/(9(x - 3))"
    res_unreduced = grade_submission(
        raw_input=unreduced_input,
        target_answers=canonical_targets,
        grading_mode="symbolic_exact",
        required_form=RequiredASTForm.SIMPLIFIED_RATIONAL,
        ui_input_type="multi_line_steps",
        task_id="simp_hcf_trinomial_over_hcf_dots",
        seed_parameters=seed_params,
    )
    assert not res_unreduced.is_correct
    assert res_unreduced.reason == "FORM_MISMATCH"
    trap_unreduced = evaluate_trap_diagnostics(
        spec_010["trap_diagnostics"],
        task_id="simp_hcf_trinomial_over_hcf_dots",
        raw_input=unreduced_input,
        seed_parameters=seed_params,
        strict=True,
    )
    assert trap_unreduced == hcf_trap_feedback

    # Still reject genuinely unsimplified / malformed forms with '1'
    for bad_final in (
        "1*1(x + 2)/(3(x - 3))",
        "1(x + 2 + 0)/(3(x - 3))",
        "1(x + 2)/(3(x - 3))",  # tested on Step 1 skip below
    )[:2]:
        res_bad = grade_multi_line_steps(
            f"{step1}\n{bad_final}",
            canonical_targets,
            task_id="simp_hcf_trinomial_over_hcf_dots",
        )
        assert not res_bad.is_correct, f"Expected {bad_final!r} to be rejected"

    # Skipping Step 1 by putting 1(x + 2)/(3(x - 3)) on both lines is still rejected
    res_skip = grade_multi_line_steps(
        "1(x + 2)/(3(x - 3))\n1(x + 2)/(3(x - 3))",
        canonical_targets,
        task_id="simp_hcf_trinomial_over_hcf_dots",
    )
    assert not res_skip.is_correct


def test_item12_leading_one_consistent_across_all_alg_frac_factor_cancel_tasks() -> None:
    """Every task in _ALG_FRAC_FACTOR_CANCEL_TASKS handles redundant leading '1' consistently."""
    node_010 = SimpleNamespace(id="gr9_alg_010")
    node_011 = SimpleNamespace(id="gr9_alg_011")

    def _find(node: SimpleNamespace, task_id: str):
        for kp in (1, 2, 3, 4):
            for seed in range(1, 30):
                b = generate_problem_for_node(node, cognitive_level=kp, seed=seed)
                if b.task_id == task_id:
                    return b
        raise AssertionError(f"Task {task_id} not found on {node.id}")

    # 1. simp_hcf_over_monomial -> x + m accepts 1(x + m) and 1x + m, rejects (x + m)/1
    b_hcf = _find(node_010, "simp_hcf_over_monomial")
    p_hcf = b_hcf.seed_parameters
    assert _grade(b_hcf, [p_hcf["step1"], f"1({p_hcf['expected']})"]).is_correct
    assert _grade(b_hcf, [p_hcf["step1"], f"1{p_hcf['expected']}"]).is_correct
    assert not _grade(b_hcf, [p_hcf["step1"], f"({p_hcf['expected']})/1"]).is_correct

    # 2. simp_trinomial_over_dots -> (x + r)/(x + rem) accepts 1(x + r)/(x + rem) & (x + r)/(1(x + rem))
    b_tri = _find(node_010, "simp_trinomial_over_dots")
    p_tri = b_tri.seed_parameters
    assert _grade(
        b_tri, [p_tri["step1"], f"1(x {p_tri['r_str']})/(x {p_tri['rem_str']})"]
    ).is_correct
    assert _grade(
        b_tri, [p_tri["step1"], f"(1(x {p_tri['r_str']}))/(x {p_tri['rem_str']})"]
    ).is_correct
    assert _grade(
        b_tri, [p_tri["step1"], f"(x {p_tri['r_str']})/(1(x {p_tri['rem_str']}))"]
    ).is_correct

    # 3. simp_hcf_trinomial_over_hcf_dots (real generated bundle)
    b_ht = _find(node_010, "simp_hcf_trinomial_over_hcf_dots")
    p_ht = b_ht.seed_parameters
    assert _grade(
        b_ht, [p_ht["step1"], f"1(x {p_ht['r_str']})/({p_ht['m']}(x {p_ht['rem_str']}))"]
    ).is_correct
    assert _grade(
        b_ht, [p_ht["step1"], f"(1(x {p_ht['r_str']}))/({p_ht['m']}(x {p_ht['rem_str']}))"]
    ).is_correct
    unred = f"{p_ht['step1']}\n{p_ht['h']}(x {p_ht['r_str']})/({p_ht['den_lead']}(x {p_ht['rem_str']}))"
    assert not _grade(b_ht, unred).is_correct

    # 4. simp_dots_over_sign_change -> -x - a accepts -1(x + a) and -(1(x + a))
    b_sc = _find(node_010, "simp_dots_over_sign_change")
    p_sc = b_sc.seed_parameters
    assert _grade(b_sc, [p_sc["step1"], f"-1(x + {p_sc['a']})"]).is_correct
    assert _grade(b_sc, [p_sc["step1"], f"-(1(x + {p_sc['a']}))"]).is_correct

    # 5. mul_trinomial_sign_change -> -x - p accepts -1(x + p) and -(1(x + p))
    b_mul = _find(node_011, "mul_trinomial_sign_change")
    p_mul = b_mul.seed_parameters
    assert _grade(b_mul, [p_mul["step1"], f"-1(x {p_mul['p_str']})"]).is_correct
    assert _grade(b_mul, [p_mul["step1"], f"-(1(x {p_mul['p_str']}))"]).is_correct

    # 6. div_hcf_trinomial_dots_exp -> x^(e-1)/m accepts (1x^(e-1))/m and 1(x^(e-1))/m
    b_div_exp = _find(node_011, "div_hcf_trinomial_dots_exp")
    p_de = b_div_exp.seed_parameters
    e_m1 = p_de["e_minus_1"]
    assert _grade(b_div_exp, [p_de["step1"], f"(1x^{e_m1})/{p_de['m']}"]).is_correct
    assert _grade(b_div_exp, [p_de["step1"], f"1(x^{e_m1})/{p_de['m']}"]).is_correct
    # Still rejects unreduced numerical HCF h / mh
    assert not _grade(
        b_div_exp, [p_de["step1"], f"({p_de['h']}x^{e_m1})/{p_de['mh']}"]
    ).is_correct

    # 7. div_dots_hcf_invert -> (kx(x +/- a))/n: uncombined 1*k is rejected, reduced passes
    b_div_d = _find(node_011, "div_dots_hcf_invert")
    p_dd = b_div_d.seed_parameters
    assert _grade(b_div_d, [p_dd["step1"], p_dd["final_expr"]]).is_correct
    assert not _grade(
        b_div_d, [p_dd["step1"], f"(1*{p_dd['k']}x(x {p_dd['rem_str']}))/{p_dd['n']}"]
    ).is_correct
