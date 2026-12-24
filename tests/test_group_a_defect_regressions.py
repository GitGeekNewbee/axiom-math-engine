"""Targeted regression tests for the 5 confirmed Group A QA defects.

Covers:
1. gr9_num_003: Reject unsimplified echo inputs on evaluate_identity_or_zero_rule and
   simplify_addition_outside_bracket; valid Python trigger_condition for dropped_second_term_distribution.
2. gr9_num_004: Strict prime-factorisation AST guard on prime_factorise_exponential and
   prime_factorise_with_larger_primes; bound helper evaluation for used_composite_or_one_in_prime_factorisation.
3. gr9_fin_001: Exact CP/SP/percentage consistency on fin_percentage_profit_or_loss.
4. gr9_rat_004: Exact Decimal arithmetic without premature integer truncation on
   indirect_prop_speed_and_decimal_time.
5. gr9_exp_004: Allow valid unreduced numeric division in Step 1 of exp_eq_with_coefficient
   inside grade_multi_line_steps without tripping the exponential Pow guard.
"""

from __future__ import annotations

import ast
from decimal import ROUND_HALF_UP, Decimal
from types import SimpleNamespace

from app.generators.base import GeneratedProblemBundle
from app.generators.grading import grade_multi_line_steps, grade_submission
from app.generators.registry import generate_problem_for_node
from app.generators.spec_engine import evaluate_trap_diagnostics, load_node_spec
from app.notation.ast_forms import RequiredASTForm


def _find_bundle(
    node_id: str,
    task_id: str,
    *,
    predicate=None,
    kps: tuple[int, ...] = (1, 2, 3, 4),
    max_seed: int = 120,
) -> GeneratedProblemBundle:
    node = SimpleNamespace(id=node_id)
    for kp in kps:
        for seed in range(1, max_seed + 1):
            bundle = generate_problem_for_node(
                node, cognitive_level=kp, seed=seed, is_placement_mc=False
            )
            if bundle.task_id != task_id:
                continue
            if predicate is None or predicate(bundle):
                return bundle
    raise AssertionError(f"Could not find bundle for {node_id}/{task_id}")


def _grade(bundle: GeneratedProblemBundle, raw_input: str):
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


def _trap_feedback(node_id: str, trap_id: str) -> str:
    spec = load_node_spec(node_id)
    for trap in spec["trap_diagnostics"]:
        if trap["trap_id"] == trap_id:
            return str(trap["feedback"])
    raise KeyError(f"trap_id '{trap_id}' not found in {node_id}")


# ---------------------------------------------------------------------------
# Defect 1: gr9_num_003
# ---------------------------------------------------------------------------


def test_gr9_num_003_rejects_unsimplified_echo_inputs() -> None:
    """Reject unsimplified echo inputs on evaluate_identity_or_zero_rule and simplify_addition_outside_bracket."""
    b_times_one = _find_bundle(
        "gr9_num_003",
        "evaluate_identity_or_zero_rule",
        predicate=lambda b: b.seed_parameters.get("rule_type") == "times_one",
    )
    a_val = b_times_one.seed_parameters["a"]
    assert b_times_one.required_ast_form == RequiredASTForm.STANDARD_DECIMAL_OR_INT
    assert _grade(b_times_one, str(a_val)).is_correct

    for echo in (f"{a_val} * 1", rf"{a_val} \times 1", f"{a_val} + 0", f"1 * {a_val}"):
        res = _grade(b_times_one, echo)
        assert not res.is_correct, f"Echo input {echo!r} must be rejected"
        assert res.reason == "FORM_MISMATCH"

    b_times_zero = _find_bundle(
        "gr9_num_003",
        "evaluate_identity_or_zero_rule",
        predicate=lambda b: b.seed_parameters.get("rule_type") == "times_zero",
    )
    a0 = b_times_zero.seed_parameters["a"]
    assert _grade(b_times_zero, "0").is_correct
    res_zero_echo = _grade(b_times_zero, f"{a0} * 0")
    assert not res_zero_echo.is_correct and res_zero_echo.reason == "FORM_MISMATCH"

    b_add = _find_bundle("gr9_num_003", "simplify_addition_outside_bracket")
    pa = b_add.seed_parameters
    a, b, var, csum = pa["a"], pa["b"], pa["var"], pa["const_sum"]
    assert _grade(b_add, f"{var} + {csum}").is_correct
    assert _grade(b_add, f"{csum} + {var}").is_correct

    for echo in (f"{a} + ({var} + {b})", f"{a} + {var} + {b}", f"{var} + {a} + {b}"):
        res = _grade(b_add, echo)
        assert not res.is_correct, f"Unsimplified input {echo!r} must be rejected"
        assert res.reason == "FORM_MISMATCH"


def test_gr9_num_003_dropped_second_term_distribution_trap_valid_and_triggers() -> None:
    """dropped_second_term_distribution trigger_condition is valid Python and triggers across all 3 tasks."""
    spec = load_node_spec("gr9_num_003")
    trap = next(
        t for t in spec["trap_diagnostics"] if t["trap_id"] == "dropped_second_term_distribution"
    )
    # Must parse cleanly as valid Python expression
    ast.parse(trap["trigger_condition"], mode="eval")
    expected_fb = _trap_feedback("gr9_num_003", "dropped_second_term_distribution")

    for tid in ("expand_left_distribution", "expand_right_distribution"):
        bundle = _find_bundle("gr9_num_003", tid)
        p = bundle.seed_parameters
        wrong_input = f"{p['a']}*{p['var']} + {p['b']}"
        assert not _grade(bundle, wrong_input).is_correct
        fb = evaluate_trap_diagnostics(
            bundle.trap_diagnostics_spec,
            task_id=bundle.task_id,
            raw_input=wrong_input,
            seed_parameters=p,
            strict=True,
        )
        assert fb == expected_fb
        # Canonical must never trigger the trap
        assert (
            evaluate_trap_diagnostics(
                bundle.trap_diagnostics_spec,
                task_id=bundle.task_id,
                raw_input=bundle.canonical_expr_strings[0],
                seed_parameters=p,
                strict=True,
            )
            is None
        )

    b_coeff = _find_bundle("gr9_num_003", "expand_coefficient_inside_bracket")
    pc = b_coeff.seed_parameters
    wrong_coeff = f"{pc['a'] * pc['coeff']}*{pc['var']} + {pc['b']}"
    assert not _grade(b_coeff, wrong_coeff).is_correct
    fb_c = evaluate_trap_diagnostics(
        b_coeff.trap_diagnostics_spec,
        task_id=b_coeff.task_id,
        raw_input=wrong_coeff,
        seed_parameters=pc,
        strict=True,
    )
    assert fb_c == expected_fb
    assert (
        evaluate_trap_diagnostics(
            b_coeff.trap_diagnostics_spec,
            task_id=b_coeff.task_id,
            raw_input=b_coeff.canonical_expr_strings[0],
            seed_parameters=pc,
            strict=True,
        )
        is None
    )


# ---------------------------------------------------------------------------
# Defect 2: gr9_num_004
# ---------------------------------------------------------------------------


def test_gr9_num_004_prime_factorisation_ast_guard_and_trap() -> None:
    """Reject composite integers and '1 * n' on prime factorisation tasks and trigger trap cleanly."""
    expected_fb = _trap_feedback("gr9_num_004", "used_composite_or_one_in_prime_factorisation")

    # 1. prime_factorise_exponential
    b_exp = _find_bundle("gr9_num_004", "prime_factorise_exponential")
    pe = b_exp.seed_parameters
    n_exp = pe["n"]
    assert b_exp.required_ast_form == RequiredASTForm.PRIME_FACTORISATION
    assert _grade(b_exp, b_exp.canonical_expr_strings[0]).is_correct
    assert _grade(b_exp, pe["expected_factorisation"]).is_correct

    # Reject raw composite integer, 1 * n, partial composite factorisation, and 1 * canonical
    for bad in (
        str(n_exp),
        f"1 * {n_exp}",
        f"2 * {n_exp // 2}",
        f"1 * {b_exp.canonical_expr_strings[0]}",
    ):
        res = _grade(b_exp, bad)
        assert not res.is_correct, f"Expected {bad!r} to be rejected on prime_factorise_exponential"
        assert res.reason == "FORM_MISMATCH"
        fb = evaluate_trap_diagnostics(
            b_exp.trap_diagnostics_spec,
            task_id=b_exp.task_id,
            raw_input=bad,
            seed_parameters=pe,
            strict=True,
        )
        assert fb == expected_fb, f"Expected trap feedback for {bad!r}, got {fb!r}"

    # Canonical valid answer must NEVER trigger used_composite_or_one_in_prime_factorisation
    assert (
        evaluate_trap_diagnostics(
            b_exp.trap_diagnostics_spec,
            task_id=b_exp.task_id,
            raw_input=b_exp.canonical_expr_strings[0],
            seed_parameters=pe,
            strict=True,
        )
        is None
    )

    # 2. prime_factorise_with_larger_primes
    b_lrg = _find_bundle("gr9_num_004", "prime_factorise_with_larger_primes")
    pl = b_lrg.seed_parameters
    p1, p2, p3, n_lrg = pl["p1"], pl["p2"], pl["p3"], pl["n"]
    assert b_lrg.required_ast_form == RequiredASTForm.PRIME_FACTORISATION
    assert _grade(b_lrg, f"{p1} * {p2} * {p3}").is_correct
    assert _grade(b_lrg, f"{p3} * {p1} * {p2}").is_correct

    for bad in (str(n_lrg), f"1 * {n_lrg}", f"{p1 * p2} * {p3}", f"1 * {p1} * {p2} * {p3}"):
        res = _grade(b_lrg, bad)
        assert not res.is_correct, f"Expected {bad!r} to be rejected on prime_factorise_with_larger_primes"
        assert res.reason == "FORM_MISMATCH"
        fb = evaluate_trap_diagnostics(
            b_lrg.trap_diagnostics_spec,
            task_id=b_lrg.task_id,
            raw_input=bad,
            seed_parameters=pl,
            strict=True,
        )
        assert fb == expected_fb

    assert (
        evaluate_trap_diagnostics(
            b_lrg.trap_diagnostics_spec,
            task_id=b_lrg.task_id,
            raw_input=b_lrg.canonical_expr_strings[0],
            seed_parameters=pl,
            strict=True,
        )
        is None
    )


# ---------------------------------------------------------------------------
# Defect 3: gr9_fin_001
# ---------------------------------------------------------------------------


def test_gr9_fin_001_percentage_profit_or_loss_exact_consistency() -> None:
    """Every fin_percentage_profit_or_loss seed has exact CP/SP matching its target integer percentage."""
    node = SimpleNamespace(id="gr9_fin_001")
    checked = 0
    for seed in range(1, 101):
        bundle = generate_problem_for_node(node, cognitive_level=2, seed=seed, is_placement_mc=False)
        if bundle.task_id != "fin_percentage_profit_or_loss":
            continue
        checked += 1
        p = bundle.seed_parameters
        cp, sp, diff, pct = p["cp"], p["sp"], p["diff"], p["pct"]
        assert (cp * pct) % 100 == 0, f"seed={seed}: cp={cp}, pct={pct} produces fractional Rand"
        assert abs(sp - cp) == diff
        true_pct = (Decimal(abs(sp - cp)) / Decimal(cp)) * Decimal(100)
        assert true_pct == Decimal(pct)
        assert bundle.canonical_expr_strings == [str(pct)]
        assert _grade(bundle, f"{pct},00").is_correct
        assert _grade(bundle, str(pct)).is_correct

    assert checked >= 20


# ---------------------------------------------------------------------------
# Defect 4: gr9_rat_004
# ---------------------------------------------------------------------------


def test_gr9_rat_004_indirect_prop_speed_and_decimal_time_exact_decimal() -> None:
    """No premature integer truncation of k; 75 km/h * 3,5 h yields k=262,5 and t2=2,63 (accepting 2,625)."""
    node = SimpleNamespace(id="gr9_rat_004")
    saw_half_k = False
    for seed in range(1, 101):
        bundle = generate_problem_for_node(node, cognitive_level=2, seed=seed, is_placement_mc=False)
        assert bundle.task_id == "indirect_prop_speed_and_decimal_time"
        p = bundle.seed_parameters
        exact_k = Decimal(p["s1"]) * Decimal(str(p["t1"]))
        exact_t2 = exact_k / Decimal(p["s2"])
        expected_t2_2dp = exact_t2.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

        assert Decimal(str(p["dist"])) == exact_k
        assert Decimal(str(p["t2"])) == expected_t2_2dp

        if p["s1"] == 75 and p["t1"] == 3.5 and p["s2"] == 100:
            saw_half_k = True
            assert bundle.canonical_expr_strings == ["262,5", "2,63"]
            assert _grade(bundle, "262,5; 2,63").is_correct
            assert _grade(bundle, "262,50; 2,63").is_correct
            assert _grade(bundle, "262,5; 2,625").is_correct
            dot_res = _grade(bundle, "262.5; 2.63")
            assert not dot_res.is_correct
            assert dot_res.reason == "FORMAT_INTERCEPT"
            assert "decimal comma" in (dot_res.detail_message or "").lower()
            # Old truncated answer must be rejected
            assert not _grade(bundle, "262; 2,62").is_correct

    assert saw_half_k, "Expected (s1=75, t1=3.5, s2=100) to be sampled within 100 seeds"


# ---------------------------------------------------------------------------
# Defect 5: gr9_exp_004
# ---------------------------------------------------------------------------


def test_gr9_exp_004_allows_unreduced_division_in_step_1_and_guards_powers() -> None:
    """Step 1 unreduced division like 5^x = 375/3 passes without falsely triggering the Pow guard."""
    # Exact 3 cases flagged by QA Blind Solver
    cases = [
        (
            ["5^{x} = 125", "5^{x} = 5^{3}", "3"],
            "5^x = 375/3\n5^x = 5^3\nx = 3",
        ),
        (
            ["3^{x - 1} = 27", "3^{x - 1} = 3^{3}", "4"],
            "3^(x-1) = 54/2\n3^(x-1) = 3^3\nx = 4",
        ),
        (
            ["2^{x} = 16", "2^{x} = 2^{4}", "4"],
            "2^x = 80/5\n2^x = 2^4\nx = 4",
        ),
        (
            ["5^{x} = 125", "5^{x} = 5^{3}", "3"],
            r"5^x = \dfrac{375}{3}" + "\n5^x = 5^3\n3",
        ),
    ]
    for targets, submission in cases:
        outcome = grade_multi_line_steps(submission, targets)
        assert outcome.is_correct, f"Expected valid division step to pass: {outcome.detail_message}"

    # Wrong numeric division must still fail
    bad_div = grade_multi_line_steps(
        "5^x = 375/2\n5^x = 5^3\nx = 3",
        ["5^{x} = 125", "5^{x} = 5^{3}", "3"],
    )
    assert not bad_div.is_correct

    # Explicit negative exponent syntax on RHS must still fail Step 1
    bad_neg_exp = grade_multi_line_steps(
        "5^x = 375 * 3^(-1)\n5^x = 5^3\nx = 3",
        ["5^{x} = 125", "5^{x} = 5^{3}", "3"],
    )
    assert not bad_neg_exp.is_correct

    # Failing to drop equal bases on an exponent-equating step must STILL be rejected with exact guidance
    undropped = grade_multi_line_steps(
        "3^(x-1) = 3^3\n3^(x-1) = 3^3\nx = 4",
        ["3^{x - 1} = 3^{3}", "x - 1 = 3", "4"],
    )
    assert not undropped.is_correct
    assert "Drop the equal bases" in (undropped.detail_message or "")


# ---------------------------------------------------------------------------
# Defect 6: Deterministic Faded-Step Self-Verification Guardrail (Gate 2 + Gate 4)
# ---------------------------------------------------------------------------


def test_faded_step_guardrail_rejects_mismatched_worked_example_in_verify_node_and_qa_swarm() -> None:
    """Deliberately mismatched faded steps fail both verify_node guardrail and qa_swarm Agent 1 (CRITICAL)."""
    from app.generators.base import InteractiveWorkedExample, WorkedExampleStep
    from scripts.qa_swarm import SampledBundle, run_agent1_adversarial_grader

    from verify_node import validate_worked_example_faded_step

    # 1. Stale 'Classification = \square' on linear next-term example (-9; -12; -15; -18 -> T_5 = -21)
    stale_classif_we = InteractiveWorkedExample(
        rule_summary_sa_latex="Test rule summary.",
        example_prompt_sa_latex=r"Find the next term in the linear sequence: $-9; -12; -15; -18; \dots$",
        modelled_steps=[
            WorkedExampleStep(step_latex=r"$d = -3$", explanation_short="Calculate"),
            WorkedExampleStep(step_latex=r"$T_5 = -18 - 3$", explanation_short="Calculate"),
        ],
        faded_step_prompt_latex=r"$\text{Classification} = \square$",
        faded_step_canonical_answer="Constant difference",
        notebook_title="Extending and Classifying Number Patterns",
    )
    errs_stale = validate_worked_example_faded_step(stale_classif_we, label="worked_example")
    assert errs_stale, "Stale Classification label on next-term example must fail guardrail"
    assert any("Classification" in e for e in errs_stale)

    # 2. Matching prompt ($T_5 = \square$) but wrong canonical answer (-15 instead of -21)
    wrong_val_we = stale_classif_we.model_copy(
        update={
            "faded_step_prompt_latex": r"$T_5 = \square$",
            "faded_step_canonical_answer": "-15",
        }
    )
    errs_val = validate_worked_example_faded_step(wrong_val_we, label="worked_example")
    assert errs_val, "Wrong numeric canonical answer against final equation RHS must fail guardrail"

    # 3. Empty canonical answer must fail guardrail
    empty_ans_we = stale_classif_we.model_copy(
        update={
            "faded_step_prompt_latex": r"$T_5 = \square$",
            "faded_step_canonical_answer": "   ",
        }
    )
    errs_empty = validate_worked_example_faded_step(empty_ans_we, label="worked_example")
    assert errs_empty, "Empty faded_step_canonical_answer must fail guardrail"

    # 4. Contradictory prose final step (constant difference prose paired with Constant ratio answer)
    bad_prose_we = InteractiveWorkedExample(
        rule_summary_sa_latex="Test rule summary.",
        example_prompt_sa_latex=r"How should the sequence $-6; -11; -16; -21; \dots$ be classified?",
        modelled_steps=[
            WorkedExampleStep(
                step_latex=r"Consecutive differences are all equal: $d = -5$.",
                explanation_short="Subtract",
            )
        ],
        faded_step_prompt_latex=r"$\text{Classification} = \square$",
        faded_step_canonical_answer="Constant ratio",
        notebook_title="Extending and Classifying Number Patterns",
    )
    errs_prose = validate_worked_example_faded_step(bad_prose_we, label="worked_example")
    assert errs_prose, "Contradictory prose final step must fail guardrail"

    # 5. Control: valid next-term example passes cleanly
    valid_we = stale_classif_we.model_copy(
        update={
            "faded_step_prompt_latex": r"$T_5 = \square$",
            "faded_step_canonical_answer": "-21",
        }
    )
    assert validate_worked_example_faded_step(valid_we, label="worked_example") == []

    # 6. QA Swarm Agent 1 raises a CRITICAL 'faded_step_mismatch' defect on a corrupted bundle
    spec = load_node_spec("gr9_pat_001")
    good_bundle = _find_bundle("gr9_pat_001", "pat_extend_linear")
    corrupted_bundle = good_bundle.model_copy(update={"worked_example": stale_classif_we})
    by_task = {"pat_extend_linear": [SampledBundle(kp=1, seed=1, bundle=corrupted_bundle)]}
    a1_res = run_agent1_adversarial_grader("gr9_pat_001", spec, by_task)
    assert not a1_res.passed
    faded_issues = [
        it
        for it in a1_res.issues
        if it.category == "faded_step_mismatch" and it.severity == "critical"
    ]
    assert faded_issues, f"Expected CRITICAL faded_step_mismatch issue from Agent 1, got {a1_res.issues!r}"

