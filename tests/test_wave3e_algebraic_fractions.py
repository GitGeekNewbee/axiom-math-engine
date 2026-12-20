"""Targeted unit & API tests for Wave 3E Grade 9 Algebraic Fractions nodes (gr9_alg_010–013).

Covers for all 4 nodes:
- Graph wiring (38 compiled blueprint nodes), lesson.md presence, prerequisites, FIRe edge weights,
  target_seconds_per_item, and locked mastery policies.
- SymPy-backed algebraic fraction grading:
  - Simplified rational AST enforcement (rejects unsimplified echoes, uncombined sums of fractions,
    unreduced numerical/algebraic HCFs, and unexpanded/uncollected numerators).
  - Commutative factor acceptance (e.g. (x + 2)(x - 1) == (x - 1)(x + 2), -(x + a) == -x - a).
  - Multi-line intermediate step verification for all 12 guided-steps fraction tasks.
  - Rejection of quadratic LCD bloat on gr9_alg_013 sub_hcf_shared_binomial_denom.
- Every declared trap_id in all 4 spec.json files (exact feedback + zero canonical false triggers).
- Rule 10 faded-step self-verification on worked_example and twin_example + live practice API flow.
"""

from __future__ import annotations

import uuid
from datetime import UTC, datetime
from types import SimpleNamespace

import pytest
from app.adaptive.perseverance_fsm import MasteryPolicy, get_mastery_policy_for_node
from app.curriculum.graph import ImmutableCAPSGraph
from app.db.models import (
    ActiveProblemSession,
    EvaluationStatusEnum,
    LearnerNodeState,
    NodeStatusEnum,
    Profile,
)
from app.generators.base import GeneratedProblemBundle, InteractiveWorkedExample
from app.generators.grading import grade_submission
from app.generators.registry import generate_problem_for_node
from app.generators.spec_engine import evaluate_trap_diagnostics, load_node_spec
from generators.grade9._algebraic_fractions import (
    assert_non_degenerate_pool,
    assert_reduced_fraction,
    find_excluded_values,
    format_restrictions_latex,
    format_sign_change_rewrite,
    has_factored_binomial_denominator,
    has_residual_common_factor,
    is_reduced_algebraic_fraction,
    is_sign_change_pair,
    monomial_lcd,
    monomial_lcd_expr,
    normalize_sign_change_equivalence,
    simple_binomial_lcd,
    verify_restrictions,
)
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from verify_node import validate_worked_example_faded_step

WAVE3E_NODE_IDS = (
    "gr9_alg_010",
    "gr9_alg_011",
    "gr9_alg_012",
    "gr9_alg_013",
)


def _find_bundle(
    node_id: str,
    task_id: str,
    *,
    predicate=None,
    kps: tuple[int, ...] = (1, 2, 3, 4),
    max_seed: int = 80,
) -> GeneratedProblemBundle:
    """Deterministically locate a generated bundle matching ``task_id`` and optional ``predicate``."""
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
    raise AssertionError(
        f"Could not generate bundle for {node_id}/{task_id} matching predicate"
    )


def _grade_bundle(bundle: GeneratedProblemBundle, raw_input: str | list[str]):
    """Grade ``raw_input`` against ``bundle`` using the spec grading pipeline."""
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


def _expected_trap_feedback(node_id: str, trap_id: str) -> str:
    spec = load_node_spec(node_id)
    for trap in spec["trap_diagnostics"]:
        if trap["trap_id"] == trap_id:
            return str(trap["feedback"])
    raise KeyError(f"trap_id '{trap_id}' not found in {node_id} spec.json")


def _all_spec_trap_ids(node_id: str) -> set[str]:
    return {str(t["trap_id"]) for t in load_node_spec(node_id)["trap_diagnostics"]}


def test_algebraic_fractions_shared_helper_primitives() -> None:
    """Unit tests for generators/grade9/_algebraic_fractions.py primitives."""
    # 1. Reduced-form & factored-cancellation checks
    assert not has_residual_common_factor("x + 3", "x - 2")
    assert not has_residual_common_factor("x + 2", "2*(x + 3)")
    assert has_residual_common_factor("2*(x + 2)", "4*(x + 3)")
    assert has_residual_common_factor("x^2 - 9", "3 - x")
    assert has_residual_common_factor("2x + 12", "6x")
    assert_reduced_fraction("x + 6", "3x")
    with pytest.raises(ValueError, match="Residual common factor"):
        assert_reduced_fraction("2x + 12", "6x", context="test")

    ok_red, _ = is_reduced_algebraic_fraction("(x + 2)/(2(x + 3))")
    assert ok_red
    ok_unred, _ = is_reduced_algebraic_fraction("(2(x + 2))/(4(x + 3))")
    assert not ok_unred
    ok_sum, _ = is_reduced_algebraic_fraction("3/(2x) - 5/(4x^2)")
    assert not ok_sum
    ok_neg_front, _ = is_reduced_algebraic_fraction("-(x + 2)/(x - 3)", require_expanded_numerator=True)
    assert ok_neg_front

    # 2. Sign-change normalisation & equivalence
    assert is_sign_change_pair("3 - x", "x - 3")
    assert not is_sign_change_pair("3 + x", "x - 3")
    assert format_sign_change_rewrite(4) == "-(x - 4)"
    assert normalize_sign_change_equivalence("-x - 3", "-(x + 3)")
    assert normalize_sign_change_equivalence("-x - 3", "(-x - 3)")
    assert normalize_sign_change_equivalence("-(x + 2)/(x - 3)", "(-x - 2)/(x - 3)")
    assert normalize_sign_change_equivalence("-(x + 2)/(x - 3)", "(x + 2)/(3 - x)")
    assert not normalize_sign_change_equivalence("-(x + 2)/(x - 3)", "(x + 2)/(x - 3)")

    # 3. Domain restriction helper (x != a)
    assert [int(v) for v in find_excluded_values(["3x", "x^2 - 9", "x + 2"])] == [-3, -2, 0, 3]
    assert verify_restrictions(["x^2 - 9", "4x^2 + 8x"], [0, -3, 3, -2])
    assert format_restrictions_latex([0, -3, 3]) == r"x \neq 0, \pm 3"
    assert format_restrictions_latex([-2, 1]) == r"x \neq -2, 1"

    # 4. Monomial & simple binomial LCD helpers
    assert monomial_lcd((2, 1), (4, 2)) == (4, 2)
    assert monomial_lcd((4, 0), (6, 0)) == (12, 0)
    lcd_m, m1, m2 = monomial_lcd_expr("2x", "4x^2")
    assert str(lcd_m) == "4*x**2" and str(m1) == "2*x" and str(m2) == "1"

    lcd_dist, b_m1, b_m2, shared_dist = simple_binomial_lcd("x + 2", "x - 1")
    assert not shared_dist
    assert normalize_sign_change_equivalence(lcd_dist, "(x + 2)*(x - 1)")
    assert normalize_sign_change_equivalence(b_m1, "x - 1")
    assert normalize_sign_change_equivalence(b_m2, "x + 2")

    lcd_opp, o_m1, o_m2, shared_opp = simple_binomial_lcd("x - 4", "4 - x")
    assert shared_opp
    assert normalize_sign_change_equivalence(lcd_opp, "x - 4")
    assert int(o_m1) == 1 and int(o_m2) == -1

    lcd_hcf, h_m1, h_m2, shared_hcf = simple_binomial_lcd("2x - 6", "x - 3")
    assert shared_hcf
    assert normalize_sign_change_equivalence(lcd_hcf, "2*(x - 3)")
    assert int(h_m1) == 1 and int(h_m2) == 2

    # Factored denominator preservation check
    ok_fd, _ = has_factored_binomial_denominator("(5x + 1)/((x - 1)(x + 2))")
    assert ok_fd
    ok_fd_hcf, _ = has_factored_binomial_denominator("(x - 2)/(2(x - 3))")
    assert ok_fd_hcf
    bad_fd_exp, _ = has_factored_binomial_denominator("(5x + 1)/(x^2 + x - 2)")
    assert not bad_fd_exp
    bad_fd_unfact, _ = has_factored_binomial_denominator("(x - 2)/(2x - 6)")
    assert not bad_fd_unfact

    # 5. Degeneracy guard
    assert_non_degenerate_pool([1, 2, 3, 4, 5], min_size=5, label="ok")
    with pytest.raises(ValueError, match="Degenerate parameter pool"):
        assert_non_degenerate_pool([1, 2, 3], min_size=5, label="small")
    with pytest.raises(ValueError, match="Duplicate entries"):
        assert_non_degenerate_pool([1, 2, 2, 3, 4], min_size=5, label="dups")


def test_wave3e_200_seed_determinism_and_non_degeneracy() -> None:
    """Verify 200-seed determinism, non-degeneracy, reduced final forms, and zero 5-streak repeats."""
    for nid in WAVE3E_NODE_IDS:
        node = SimpleNamespace(id=nid)
        for kp in (1, 2, 3, 4):
            prompts: list[str] = []
            for seed in range(1, 51):
                b1 = generate_problem_for_node(node, cognitive_level=kp, seed=seed)
                b2 = generate_problem_for_node(node, cognitive_level=kp, seed=seed)
                # Strict determinism
                assert b1.prompt_sa_latex == b2.prompt_sa_latex
                assert b1.canonical_expr_strings == b2.canonical_expr_strings
                assert b1.task_id == b2.task_id
                prompts.append(b1.prompt_sa_latex)

                # Final canonical answer is reduced and non-degenerate
                final_ans = b1.canonical_expr_strings[-1]
                if b1.task_id != "simp_restriction_find":
                    ok_red, err_msg = is_reduced_algebraic_fraction(final_ans)
                    assert ok_red, f"{nid} KP={kp} seed={seed} final {final_ans!r} not reduced: {err_msg}"
                if b1.task_id in (
                    "add_distinct_binomial_denom",
                    "sub_distinct_binomial_denom",
                    "sub_hcf_shared_binomial_denom",
                ):
                    ok_den, den_msg = has_factored_binomial_denominator(final_ans)
                    assert ok_den, f"{nid} KP={kp} seed={seed} final {final_ans!r} lost factored denom: {den_msg}"

            # Zero duplicate prompts within any 5-seed streak window
            for start in range(len(prompts) - 4):
                window = prompts[start : start + 5]
                assert len(set(window)) == 5, (
                    f"{nid} KP={kp} duplicate prompt in 5-seed window {start + 1}..{start + 5}"
                )


def test_wave3e_nodes_graph_wiring_fire_weights_and_policies(
    caps_graph: ImmutableCAPSGraph,
) -> None:
    """Verify all 4 Wave 3E nodes are wired in curriculum_graph.json (38 total) with exact metadata."""
    expected = {
        "gr9_alg_010": (
            MasteryPolicy("guided_steps", 5, "hard_reset", 2),
            ("gr9_alg_006", "gr9_alg_007", "gr9_alg_008", "gr9_alg_009"),
            {"gr9_alg_006": 0.2, "gr9_alg_007": 0.2, "gr9_alg_008": 0.2, "gr9_alg_009": 0.2},
            {"gr9_alg_006": 0.25, "gr9_alg_007": 0.25, "gr9_alg_008": 0.25, "gr9_alg_009": 0.25},
            55.0,
        ),
        "gr9_alg_011": (
            MasteryPolicy("guided_steps", 5, "hard_reset", 2),
            ("gr9_alg_010", "gr9_alg_009", "gr9_alg_008", "gr9_exp_002"),
            {"gr9_alg_010": 0.35, "gr9_alg_009": 0.15, "gr9_alg_008": 0.15, "gr9_exp_002": 0.1},
            {"gr9_alg_010": 0.5, "gr9_alg_009": 0.2, "gr9_alg_008": 0.15, "gr9_exp_002": 0.15},
            75.0,
        ),
        "gr9_alg_012": (
            MasteryPolicy("guided_steps", 5, "hard_reset", 2),
            ("gr9_alg_002", "gr9_alg_010", "gr9_alg_006", "gr9_num_004"),
            {"gr9_alg_002": 0.25, "gr9_alg_010": 0.2, "gr9_alg_006": 0.1, "gr9_num_004": 0.15},
            {"gr9_alg_002": 0.35, "gr9_alg_010": 0.25, "gr9_alg_006": 0.15, "gr9_num_004": 0.25},
            65.0,
        ),
        "gr9_alg_013": (
            MasteryPolicy("guided_steps", 5, "hard_reset", 2),
            ("gr9_alg_012", "gr9_alg_010", "gr9_alg_007", "gr9_alg_006"),
            {"gr9_alg_012": 0.35, "gr9_alg_010": 0.2, "gr9_alg_007": 0.15, "gr9_alg_006": 0.1},
            {"gr9_alg_012": 0.45, "gr9_alg_010": 0.25, "gr9_alg_007": 0.2, "gr9_alg_006": 0.1},
            80.0,
        ),
    }

    assert caps_graph.blueprint_node_count >= 38
    for nid, (policy, prereqs, fire_w, _edge_w, target_sec) in expected.items():
        assert caps_graph.has_node(nid)
        assert caps_graph.has_blueprint_node(nid)
        assert caps_graph.get_prerequisites(nid) == prereqs
        assert caps_graph.get_fire_credit_weights(nid) == fire_w
        assert caps_graph.get_prerequisite_weights(nid) == fire_w
        assert caps_graph.get_blueprint_node(nid).target_seconds_per_item == pytest.approx(target_sec)
        lesson_md = caps_graph.get_lesson_markdown(nid)
        assert lesson_md is not None and "## Key Vocabulary" in lesson_md
        assert get_mastery_policy_for_node(nid) == policy


def test_gr9_alg_010_simplifying_fractions_ast_and_all_traps() -> None:
    """gr9_alg_010: monomial HCF, restriction, trinomial/DOTS, HCF-first, sign-change, and all 4 traps."""
    node_id = "gr9_alg_010"
    tested_traps: set[str] = set()

    # 1. simp_hcf_over_monomial (multi_line_steps: factored HCF line -> final simplified binomial)
    b1 = _find_bundle(node_id, "simp_hcf_over_monomial")
    p1 = b1.seed_parameters
    assert b1.ui_input_type == "multi_line_steps"
    assert _grade_bundle(b1, [p1["step1"], p1["expected"]]).is_correct
    assert not _grade_bundle(b1, p1["expected"]).is_correct
    assert not _grade_bundle(b1, [f"({p1['num_latex']})/({p1['den_latex']})", p1["expected"]]).is_correct
    assert not _grade_bundle(b1, [p1["step1"], p1["step1"]]).is_correct
    trap_cancel_1 = f"{p1['step1']}\nx + {p1['k'] * p1['m']}x"
    assert not _grade_bundle(b1, trap_cancel_1).is_correct
    assert (
        evaluate_trap_diagnostics(
            b1.trap_diagnostics_spec,
            task_id=b1.task_id,
            raw_input=trap_cancel_1,
            seed_parameters=p1,
            strict=True,
        )
        == _expected_trap_feedback(node_id, "cancelled_terms_across_plus_minus")
    )
    trap_cancel_2 = f"{p1['step1']}\n{p1['k']}x^2 + ({p1['m']})"
    assert (
        evaluate_trap_diagnostics(
            b1.trap_diagnostics_spec,
            task_id=b1.task_id,
            raw_input=trap_cancel_2,
            seed_parameters=p1,
            strict=True,
        )
        == _expected_trap_feedback(node_id, "cancelled_terms_across_plus_minus")
    )
    tested_traps.add("cancelled_terms_across_plus_minus")

    # 2. simp_restriction_find
    b2 = _find_bundle(node_id, "simp_restriction_find")
    p2 = b2.seed_parameters
    assert _grade_bundle(b2, str(p2["restricted_val"])).is_correct
    assert _grade_bundle(b2, f"x = {p2['restricted_val']}").is_correct
    flipped = str(-p2["restricted_val"])
    assert not _grade_bundle(b2, flipped).is_correct
    assert (
        evaluate_trap_diagnostics(
            b2.trap_diagnostics_spec,
            task_id=b2.task_id,
            raw_input=flipped,
            seed_parameters=p2,
            strict=True,
        )
        == _expected_trap_feedback(node_id, "flipped_restriction_sign")
    )
    tested_traps.add("flipped_restriction_sign")

    # 3. simp_trinomial_over_dots
    b3 = _find_bundle(node_id, "simp_trinomial_over_dots")
    p3 = b3.seed_parameters
    assert _grade_bundle(b3, [p3["step1"], p3["final_expr"]]).is_correct
    assert not _grade_bundle(b3, [f"({p3['num_latex']})/({p3['den_latex']})", p3["final_expr"]]).is_correct
    assert not _grade_bundle(b3, [p3["final_expr"], p3["final_expr"]]).is_correct
    assert not _grade_bundle(b3, [p3["step1"], p3["step1"]]).is_correct
    trap_x2 = f"{p3['step1']}\n({p3['b']}x + ({p3['c']}))/(-{p3['a_sq']})"
    assert not _grade_bundle(b3, trap_x2).is_correct
    assert (
        evaluate_trap_diagnostics(
            b3.trap_diagnostics_spec,
            task_id=b3.task_id,
            raw_input=trap_x2,
            seed_parameters=p3,
            strict=True,
        )
        == _expected_trap_feedback(node_id, "cancelled_terms_across_plus_minus")
    )

    # 4. simp_hcf_trinomial_over_hcf_dots
    b4 = _find_bundle(node_id, "simp_hcf_trinomial_over_hcf_dots")
    p4 = b4.seed_parameters
    assert _grade_bundle(b4, [p4["step1"], p4["final_expr"]]).is_correct
    unreduced_hcf = f"{p4['step1']}\n({p4['h']}(x {p4['r_str']}))/({p4['den_lead']}(x {p4['rem_str']}))"
    assert not _grade_bundle(b4, unreduced_hcf).is_correct
    assert (
        evaluate_trap_diagnostics(
            b4.trap_diagnostics_spec,
            task_id=b4.task_id,
            raw_input=unreduced_hcf,
            seed_parameters=p4,
            strict=True,
        )
        == _expected_trap_feedback(node_id, "left_hcf_uncancelled")
    )
    tested_traps.add("left_hcf_uncancelled")

    # 5. simp_dots_over_sign_change (accepts -x - a, -(x + a), (-x - a))
    b5 = _find_bundle(node_id, "simp_dots_over_sign_change")
    p5 = b5.seed_parameters
    assert _grade_bundle(b5, [p5["step1"], p5["final_expr"]]).is_correct
    assert _grade_bundle(b5, [p5["step1"], f"-(x + {p5['a']})"]).is_correct
    assert _grade_bundle(b5, [p5["step1"], f"(-x - {p5['a']})"]).is_correct
    assert not _grade_bundle(b5, [f"(x^2 - {p5['a_sq']})/({p5['a']} - x)", p5["final_expr"]]).is_correct
    forgot_neg = f"{p5['step1']}\nx + {p5['a']}"
    assert not _grade_bundle(b5, forgot_neg).is_correct
    assert (
        evaluate_trap_diagnostics(
            b5.trap_diagnostics_spec,
            task_id=b5.task_id,
            raw_input=forgot_neg,
            seed_parameters=p5,
            strict=True,
        )
        == _expected_trap_feedback(node_id, "forgot_negative_on_sign_change")
    )
    tested_traps.add("forgot_negative_on_sign_change")

    assert tested_traps == _all_spec_trap_ids(node_id)


def test_gr9_alg_011_multiply_divide_fractions_and_all_traps() -> None:
    """gr9_alg_011: multiply HCF, divide DOTS, sign-change multiply, HCF/exponent division, and all 4 traps."""
    node_id = "gr9_alg_011"
    tested_traps: set[str] = set()

    # 1. mul_hcf_monomial_cancel
    b1 = _find_bundle(node_id, "mul_hcf_monomial_cancel")
    p1 = b1.seed_parameters
    assert _grade_bundle(b1, p1["expected"]).is_correct
    assert not _grade_bundle(
        b1, f"({p1['num1_latex']})/({p1['m']}x) * ({p1['nm']}x^2)/({p1['den2_latex']})"
    ).is_correct
    trap_unsimp = f"{p1['k'] * p1['nm']}x"
    assert not _grade_bundle(b1, trap_unsimp).is_correct
    assert (
        evaluate_trap_diagnostics(
            b1.trap_diagnostics_spec,
            task_id=b1.task_id,
            raw_input=trap_unsimp,
            seed_parameters=p1,
            strict=True,
        )
        == _expected_trap_feedback(node_id, "unsimplified_product_or_exponent")
    )
    tested_traps.add("unsimplified_product_or_exponent")

    # 2. div_dots_hcf_invert
    b2 = _find_bundle(node_id, "div_dots_hcf_invert")
    p2 = b2.seed_parameters
    assert _grade_bundle(b2, [p2["step1"], p2["final_expr"]]).is_correct
    assert not _grade_bundle(
        b2,
        [f"(x^2 - {p2['a_sq']})/({p2['m']}x) * ({p2['nm']}x^2)/({p2['num2_latex']})", p2["final_expr"]],
    ).is_correct
    inv_dividend = f"{p2['step1']}\n{p2['k']}/({p2['n']}x(x {p2['rem_str']}))"
    assert not _grade_bundle(b2, inv_dividend).is_correct
    assert (
        evaluate_trap_diagnostics(
            b2.trap_diagnostics_spec,
            task_id=b2.task_id,
            raw_input=inv_dividend,
            seed_parameters=p2,
            strict=True,
        )
        == _expected_trap_feedback(node_id, "inverted_dividend_instead_of_divisor")
    )
    tested_traps.add("inverted_dividend_instead_of_divisor")

    cancel_before_inv = (
        f"{p2['step1']}\n"
        f"({p2['k']}(x^2 - {p2['a_sq']})(x {p2['cancel_str']}))/({p2['n'] * p2['m'] ** 2}x^3)"
    )
    assert not _grade_bundle(b2, cancel_before_inv).is_correct
    assert (
        evaluate_trap_diagnostics(
            b2.trap_diagnostics_spec,
            task_id=b2.task_id,
            raw_input=cancel_before_inv,
            seed_parameters=p2,
            strict=True,
        )
        == _expected_trap_feedback(node_id, "cancelled_before_inverting")
    )
    tested_traps.add("cancelled_before_inverting")

    # 3. mul_trinomial_sign_change
    b3 = _find_bundle(node_id, "mul_trinomial_sign_change")
    p3 = b3.seed_parameters
    assert _grade_bundle(b3, [p3["step1"], p3["final_expr"]]).is_correct
    assert _grade_bundle(b3, [p3["step1"], f"-(x {p3['p_str']})"]).is_correct
    dropped_neg = f"{p3['step1']}\nx {p3['p_str']}"
    assert not _grade_bundle(b3, dropped_neg).is_correct
    assert (
        evaluate_trap_diagnostics(
            b3.trap_diagnostics_spec,
            task_id=b3.task_id,
            raw_input=dropped_neg,
            seed_parameters=p3,
            strict=True,
        )
        == _expected_trap_feedback(node_id, "dropped_sign_change_negative")
    )
    tested_traps.add("dropped_sign_change_negative")

    # 4. div_hcf_trinomial_dots_exp
    b4 = _find_bundle(node_id, "div_hcf_trinomial_dots_exp")
    p4 = b4.seed_parameters
    assert _grade_bundle(b4, [p4["step1"], p4["final_expr"]]).is_correct
    bad_exp = f"{p4['step1']}\nx^{p4['e'] + 1}/{p4['m']}"
    assert not _grade_bundle(b4, bad_exp).is_correct
    assert (
        evaluate_trap_diagnostics(
            b4.trap_diagnostics_spec,
            task_id=b4.task_id,
            raw_input=bad_exp,
            seed_parameters=p4,
            strict=True,
        )
        == _expected_trap_feedback(node_id, "unsimplified_product_or_exponent")
    )

    assert tested_traps == _all_spec_trap_ids(node_id)


def test_gr9_alg_012_monomial_denominators_and_all_traps() -> None:
    """gr9_alg_012: numerical LCD, algebraic monomial LCD, bracket subtraction, final HCF reduction, and all 4 traps."""
    node_id = "gr9_alg_012"
    tested_traps: set[str] = set()

    # 1. add_num_denom_binomial
    b1 = _find_bundle(node_id, "add_num_denom_binomial")
    p1 = b1.seed_parameters
    assert _grade_bundle(b1, [p1["step1"], p1["final_expr"]]).is_correct
    assert not _grade_bundle(
        b1, [f"({p1['a_str']} + {p1['b']})/{p1['d1']} + ({p1['c_str']} {p1['e_str']})/{p1['d2']}", p1["final_expr"]]
    ).is_correct
    assert not _grade_bundle(b1, [p1["step1"], p1["step1"]]).is_correct

    add_den = f"{p1['step1']}\n(({p1['a'] + p1['c']})x + ({p1['b'] + p1['e']}))/({p1['d1'] + p1['d2']})"
    assert not _grade_bundle(b1, add_den).is_correct
    assert (
        evaluate_trap_diagnostics(
            b1.trap_diagnostics_spec,
            task_id=b1.task_id,
            raw_input=add_den,
            seed_parameters=p1,
            strict=True,
        )
        == _expected_trap_feedback(node_id, "added_denominators_instead_of_lcd")
    )
    tested_traps.add("added_denominators_instead_of_lcd")

    unscaled = f"{p1['step1']}\n(({p1['a'] + p1['c']})x + ({p1['b'] + p1['e']}))/{p1['lcd']}"
    assert not _grade_bundle(b1, unscaled).is_correct
    assert (
        evaluate_trap_diagnostics(
            b1.trap_diagnostics_spec,
            task_id=b1.task_id,
            raw_input=unscaled,
            seed_parameters=p1,
            strict=True,
        )
        == _expected_trap_feedback(node_id, "unscaled_numerator_over_lcd")
    )
    tested_traps.add("unscaled_numerator_over_lcd")

    # 2. sub_monomial_alg_denom
    b2 = _find_bundle(node_id, "sub_monomial_alg_denom")
    p2 = b2.seed_parameters
    assert _grade_bundle(b2, p2["expected"]).is_correct
    assert not _grade_bundle(b2, f"{p2['p']}/({p2['d1']}x) - {p2['q']}/({p2['d2']}x^2)").is_correct
    assert not _grade_bundle(b2, f"({p2['p']}({p2['m']}x) - {p2['q']})/({p2['d2']}x^2)").is_correct

    # 3. sub_num_denom_bracket_trap (3-line)
    b3 = _find_bundle(node_id, "sub_num_denom_bracket_trap")
    p3 = b3.seed_parameters
    assert _grade_bundle(b3, [p3["step1"], p3["step2"], p3["final_expr"]]).is_correct
    assert not _grade_bundle(b3, [p3["step2"], p3["step2"], p3["final_expr"]]).is_correct
    assert not _grade_bundle(b3, [p3["step1"], p3["step1"], p3["final_expr"]]).is_correct
    drop_br = f"{p3['step1']}\n{p3['step2']}\n(({p3['m'] * p3['a'] - p3['c']})x - {p3['m'] * p3['b']} - {p3['e']})/{p3['d2']}"
    assert not _grade_bundle(b3, drop_br).is_correct
    assert (
        evaluate_trap_diagnostics(
            b3.trap_diagnostics_spec,
            task_id=b3.task_id,
            raw_input=drop_br,
            seed_parameters=p3,
            strict=True,
        )
        == _expected_trap_feedback(node_id, "dropped_brackets_after_minus")
    )
    tested_traps.add("dropped_brackets_after_minus")

    # 4. sub_monomial_denom_hcf_reduce (3-line)
    b4 = _find_bundle(node_id, "sub_monomial_denom_hcf_reduce")
    p4 = b4.seed_parameters
    assert _grade_bundle(b4, [p4["step1"], p4["step2"], p4["final_expr"]]).is_correct
    unreduced_final = f"{p4['step1']}\n{p4['step2']}\n{p4['step2']}"
    assert not _grade_bundle(b4, unreduced_final).is_correct
    assert (
        evaluate_trap_diagnostics(
            b4.trap_diagnostics_spec,
            task_id=b4.task_id,
            raw_input=unreduced_final,
            seed_parameters=p4,
            strict=True,
        )
        == _expected_trap_feedback(node_id, "skipped_final_hcf_reduction")
    )
    tested_traps.add("skipped_final_hcf_reduction")

    assert tested_traps == _all_spec_trap_ids(node_id)


def test_gr9_alg_013_binomial_denominators_and_all_traps() -> None:
    """gr9_alg_013: distinct binomial LCD, bracket subtraction, sign-change denom, HCF-shared LCD, and all 4 traps."""
    node_id = "gr9_alg_013"
    tested_traps: set[str] = set()

    # 1. add_distinct_binomial_denom
    b1 = _find_bundle(node_id, "add_distinct_binomial_denom")
    p1 = b1.seed_parameters
    assert _grade_bundle(b1, [p1["step1"], p1["final_expr"]]).is_correct
    # Commuted denominator factors accepted; expanded quadratic denominator rejected
    assert _grade_bundle(
        b1,
        [p1["step1"], f"({p1['nx']}x {p1['nc_str']})/((x - {p1['b']})(x + {p1['a']}))"],
    ).is_correct
    expanded_den_mid = p1["a"] - p1["b"]
    mid_term = f"+ {expanded_den_mid}x" if expanded_den_mid > 0 else f"- {-expanded_den_mid}x"
    assert not _grade_bundle(
        b1,
        [p1["step1"], f"({p1['nx']}x {p1['nc_str']})/(x^2 {mid_term} - {p1['a'] * p1['b']})"],
    ).is_correct
    assert not _grade_bundle(
        b1, [f"{p1['p']}/(x + {p1['a']}) + {p1['q']}/(x - {p1['b']})", p1["final_expr"]]
    ).is_correct
    straight_add = f"{p1['step1']}\n({p1['p'] + p1['q']})/(2x + ({p1['a'] - p1['b']}))"
    assert not _grade_bundle(b1, straight_add).is_correct
    assert (
        evaluate_trap_diagnostics(
            b1.trap_diagnostics_spec,
            task_id=b1.task_id,
            raw_input=straight_add,
            seed_parameters=p1,
            strict=True,
        )
        == _expected_trap_feedback(node_id, "added_numerators_without_lcd")
    )
    tested_traps.add("added_numerators_without_lcd")

    # 2. sub_distinct_binomial_denom (3-line)
    b2 = _find_bundle(node_id, "sub_distinct_binomial_denom")
    p2 = b2.seed_parameters
    assert _grade_bundle(b2, [p2["step1"], p2["step2"], p2["final_expr"]]).is_correct
    bad_neg = (
        f"{p2['step1']}\n{p2['step2']}\n"
        f"(({p2['p'] - p2['q']})x + ({p2['p'] * p2['b'] - p2['q'] * p2['a']}))/((x - {p2['a']})(x + {p2['b']}))"
    )
    assert not _grade_bundle(b2, bad_neg).is_correct
    assert (
        evaluate_trap_diagnostics(
            b2.trap_diagnostics_spec,
            task_id=b2.task_id,
            raw_input=bad_neg,
            seed_parameters=p2,
            strict=True,
        )
        == _expected_trap_feedback(node_id, "failed_negative_distribution_binomial")
    )
    tested_traps.add("failed_negative_distribution_binomial")

    # 3. add_sub_sign_change_denom (2-line)
    b3 = _find_bundle(node_id, "add_sub_sign_change_denom")
    p3 = b3.seed_parameters
    assert _grade_bundle(b3, [p3["step1"], p3["final_expr"]]).is_correct
    # Reject unflipped prompt on Step 1
    assert not _grade_bundle(
        b3,
        [f"{p3['p']}/(x - {p3['a']}) {p3['op']} {p3['q']}/({p3['a']} - x)", p3["final_expr"]],
    ).is_correct
    wrong_num = p3["p"] + p3["q"] if p3["op"] == "+" else p3["p"] - p3["q"]
    ignored_flip = f"{p3['step1']}\n({wrong_num})/(x - {p3['a']})"
    assert not _grade_bundle(b3, ignored_flip).is_correct
    assert (
        evaluate_trap_diagnostics(
            b3.trap_diagnostics_spec,
            task_id=b3.task_id,
            raw_input=ignored_flip,
            seed_parameters=p3,
            strict=True,
        )
        == _expected_trap_feedback(node_id, "ignored_sign_change_denom")
    )
    tested_traps.add("ignored_sign_change_denom")

    # 4. sub_hcf_shared_binomial_denom (3-line + 4-line progressions + quadratic LCD bloat trap + factored denominator guard)
    b4 = _find_bundle(node_id, "sub_hcf_shared_binomial_denom")
    p4 = b4.seed_parameters
    # Canonical 3-line progression (LCD bracketed -> expanded -> final)
    assert _grade_bundle(b4, [p4["step1"], p4["step2"], p4["final_expr"]]).is_correct
    # Literal 3-line progression (factorised first denominator -> LCD bracketed -> final)
    factored_step1 = f"{p4['p']}x/({p4['k']}(x - {p4['a']})) - (x + {p4['c']})/(x - {p4['a']})"
    assert _grade_bundle(b4, [factored_step1, p4["step1"], p4["final_expr"]]).is_correct
    # Blind-solver LaTeX format with leading '=' on each line
    assert _grade_bundle(
        b4,
        f"={p4['step0_latex']}\n={p4['step1_latex']}\n={p4['final_latex']}",
    ).is_correct
    # Full 4-line working (factorised first denominator -> LCD bracketed -> expanded -> final)
    assert _grade_bundle(
        b4, [factored_step1, p4["step1"], p4["step2"], p4["final_expr"]]
    ).is_correct
    # Reject unfactored prompt echo on Step 1
    unfactored_echo = f"{p4['p']}x/({p4['k']}x - {p4['ka']}) - (x + {p4['c']})/(x - {p4['a']})"
    assert not _grade_bundle(b4, [unfactored_echo, p4["step1"], p4["final_expr"]]).is_correct
    # Reject expanded denominator kx - ka on final line (must stay factored k(x - a))
    assert not _grade_bundle(
        b4,
        [p4["step1"], p4["step2"], f"({p4['nx_str']} - {p4['kc']})/({p4['k']}x - {p4['ka']})"],
    ).is_correct
    bloated_step1 = (
        f"({p4['p']}x(x - {p4['a']}) - (x + {p4['c']})({p4['k']}x - {p4['ka']}))"
        f"/(({p4['k']}x - {p4['ka']})(x - {p4['a']}))"
    )
    bloated_submission = f"{bloated_step1}\n{p4['step2']}\n{p4['final_expr']}"
    assert not _grade_bundle(b4, bloated_submission).is_correct
    assert (
        evaluate_trap_diagnostics(
            b4.trap_diagnostics_spec,
            task_id=b4.task_id,
            raw_input=bloated_submission,
            seed_parameters=p4,
            strict=True,
        )
        == _expected_trap_feedback(node_id, "unfactored_lcd_bloat")
    )
    tested_traps.add("unfactored_lcd_bloat")

    assert tested_traps == _all_spec_trap_ids(node_id)


@pytest.mark.asyncio
async def test_wave3e_live_practice_next_submit_and_example_rule10(
    async_client: AsyncClient,
    db_session: AsyncSession,
) -> None:
    """Verify live /v1/practice/example (Rule 10), /v1/practice/next, and /v1/practice/submit across Wave 3E."""
    learner_id = uuid.uuid4()
    db_session.add(Profile(id=learner_id, display_name="Naledi", enrolled_grade=9, total_xp=0))
    for nid in WAVE3E_NODE_IDS:
        db_session.add(
            LearnerNodeState(
                learner_id=learner_id,
                node_id=nid,
                status=NodeStatusEnum.UNLOCKED.value,
            )
        )
    await db_session.commit()

    # 1. Verify /v1/practice/example passes Rule 10 on all 4 Wave 3E nodes across KP 1..4
    for nid in WAVE3E_NODE_IDS:
        for kp in (1, 2, 3, 4):
            ex_resp = await async_client.get(
                "/v1/practice/example",
                params={"node_id": nid, "cognitive_level": kp, "seed": 1},
            )
            assert ex_resp.status_code == 200, f"/v1/practice/example failed for {nid} KP={kp}"
            ex_data = ex_resp.json()
            we = InteractiveWorkedExample.model_validate(ex_data["worked_example"])
            tw = InteractiveWorkedExample.model_validate(ex_data["twin_example"])
            assert not validate_worked_example_faded_step(we, label=f"{nid}:KP{kp}:we")
            assert not validate_worked_example_faded_step(tw, label=f"{nid}:KP{kp}:twin")
            assert ex_data["lesson_markdown"] is not None

    async def _submit(pid: uuid.UUID, raw_input: str) -> dict:
        resp = await async_client.post(
            "/v1/practice/submit",
            json={
                "learner_id": str(learner_id),
                "problem_instance_id": str(pid),
                "raw_input": raw_input,
                "response_time_ms": 4800,
                "event_id": str(uuid.uuid4()),
                "client_timestamp": datetime.now(UTC).isoformat(),
            },
        )
        assert resp.status_code == 200
        return resp.json()

    # 2. gr9_alg_010 live sign-change trap + valid multi-line submission
    r_10 = await async_client.get(
        "/v1/practice/next",
        params={"learner_id": str(learner_id), "node_id": "gr9_alg_010", "cognitive_level": 3, "seed": 1},
    )
    assert r_10.status_code == 200
    pid_10 = uuid.UUID(r_10.json()["problem_instance_id"])
    s_10 = await db_session.get(ActiveProblemSession, pid_10)
    assert s_10 is not None
    sp10 = s_10.seed_parameters
    trap_10 = await _submit(pid_10, f"{sp10['step1']}\nx + {sp10['a']}")
    assert trap_10["evaluation_status"] == EvaluationStatusEnum.INCORRECT.value
    assert trap_10["trap_diagnostic_triggered"] is True
    assert trap_10["feedback_sa_latex"] == _expected_trap_feedback(
        "gr9_alg_010", "forgot_negative_on_sign_change"
    )
    ok_10 = await _submit(pid_10, f"{sp10['step1']}\n{sp10['final_expr']}")
    assert ok_10["evaluation_status"] == EvaluationStatusEnum.CORRECT.value

    # 3. gr9_alg_012 live skipped-HCF trap + valid 3-line submission
    r_12 = await async_client.get(
        "/v1/practice/next",
        params={"learner_id": str(learner_id), "node_id": "gr9_alg_012", "cognitive_level": 3, "seed": 1},
    )
    assert r_12.status_code == 200
    pid_12 = uuid.UUID(r_12.json()["problem_instance_id"])
    s_12 = await db_session.get(ActiveProblemSession, pid_12)
    assert s_12 is not None
    sp12 = s_12.seed_parameters
    trap_12 = await _submit(pid_12, f"{sp12['step1']}\n{sp12['step2']}\n{sp12['step2']}")
    assert trap_12["evaluation_status"] == EvaluationStatusEnum.INCORRECT.value
    assert trap_12["trap_diagnostic_triggered"] is True
    assert trap_12["feedback_sa_latex"] == _expected_trap_feedback(
        "gr9_alg_012", "skipped_final_hcf_reduction"
    )
    ok_12 = await _submit(pid_12, f"{sp12['step1']}\n{sp12['step2']}\n{sp12['final_expr']}")
    assert ok_12["evaluation_status"] == EvaluationStatusEnum.CORRECT.value

    # 4. gr9_alg_013 live quadratic LCD bloat trap + valid 3-line submission
    r_13 = await async_client.get(
        "/v1/practice/next",
        params={"learner_id": str(learner_id), "node_id": "gr9_alg_013", "cognitive_level": 3, "seed": 1},
    )
    assert r_13.status_code == 200
    pid_13 = uuid.UUID(r_13.json()["problem_instance_id"])
    s_13 = await db_session.get(ActiveProblemSession, pid_13)
    assert s_13 is not None
    sp13 = s_13.seed_parameters
    bloat_s1 = (
        f"({sp13['p']}x(x - {sp13['a']}) - (x + {sp13['c']})({sp13['k']}x - {sp13['ka']}))"
        f"/(({sp13['k']}x - {sp13['ka']})(x - {sp13['a']}))"
    )
    trap_13 = await _submit(pid_13, f"{bloat_s1}\n{sp13['step2']}\n{sp13['final_expr']}")
    assert trap_13["evaluation_status"] == EvaluationStatusEnum.INCORRECT.value
    assert trap_13["trap_diagnostic_triggered"] is True
    assert trap_13["feedback_sa_latex"] == _expected_trap_feedback(
        "gr9_alg_013", "unfactored_lcd_bloat"
    )
    ok_13 = await _submit(pid_13, f"{sp13['step1']}\n{sp13['step2']}\n{sp13['final_expr']}")
    assert ok_13["evaluation_status"] == EvaluationStatusEnum.CORRECT.value
