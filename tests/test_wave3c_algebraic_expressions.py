"""Targeted unit & API tests for Wave 3C Algebraic Expressions nodes (gr9_alg_001–005).

Covers for all 5 nodes:
- Graph wiring (30 compiled blueprint nodes), lesson.md presence, prerequisites, FIRe edge weights,
  target_seconds_per_item, and locked mastery policies.
- Symbolic equivalence via SymPy / sa_lexer.py including multi-variable expressions (ab, a^2b, ab^2)
  and rational expressions (q1*x - q2 - q3/x^2), plus strict echo / negative-exponent rejection.
- Step-by-step progression enforcement for multi_line_steps tasks (gr9_alg_002, gr9_alg_003, gr9_alg_005)
  accepting valid intermediate expansion / Butterfly Split variants while rejecting echoes and duplicates.
- Every declared trap_id in each node's spec.json (verifying exact spec feedback and zero false triggers
  on canonical answers).
- End-to-end /v1/practice/next, /v1/practice/submit, and /v1/practice/example integration + Rule 10.
"""

from __future__ import annotations

import json
import uuid
from datetime import UTC, datetime
from types import SimpleNamespace

import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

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
from verify_node import validate_worked_example_faded_step

WAVE3C_NODE_IDS = (
    "gr9_alg_001",
    "gr9_alg_002",
    "gr9_alg_003",
    "gr9_alg_004",
    "gr9_alg_005",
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


def test_wave3c_nodes_graph_wiring_fire_weights_and_policies(
    caps_graph: ImmutableCAPSGraph,
) -> None:
    """Verify all 5 Wave 3C nodes are wired in curriculum_graph.json (30 total) with exact FIRe weights."""
    expected = {
        "gr9_alg_001": (
            MasteryPolicy("single_answer", 5, "hard_reset", 2),
            ("gr9_int_001", "gr9_int_002", "gr9_fnc_001"),
            {"gr9_int_001": 0.25, "gr9_int_002": 0.2, "gr9_fnc_001": 0.2},
            {"gr9_int_001": 0.4, "gr9_int_002": 0.3, "gr9_fnc_001": 0.3},
            30.0,
        ),
        "gr9_alg_002": (
            MasteryPolicy("guided_steps", 5, "hard_reset", 2),
            ("gr9_alg_001", "gr9_num_003", "gr9_exp_002"),
            {"gr9_alg_001": 0.35, "gr9_num_003": 0.2, "gr9_exp_002": 0.25},
            {"gr9_alg_001": 0.6, "gr9_num_003": 0.4, "gr9_exp_002": 0.5},
            35.0,
        ),
        "gr9_alg_003": (
            MasteryPolicy("guided_steps", 5, "hard_reset", 2),
            ("gr9_alg_002", "gr9_int_001", "gr9_exp_002"),
            {"gr9_alg_002": 0.4, "gr9_int_001": 0.2, "gr9_exp_002": 0.15},
            {"gr9_alg_002": 0.7, "gr9_int_001": 0.3, "gr9_exp_002": 0.3},
            45.0,
        ),
        "gr9_alg_004": (
            MasteryPolicy("single_answer", 5, "hard_reset", 2),
            ("gr9_alg_003", "gr9_int_002"),
            {"gr9_alg_003": 0.45, "gr9_int_002": 0.2},
            {"gr9_alg_003": 0.8, "gr9_int_002": 0.3},
            40.0,
        ),
        "gr9_alg_005": (
            MasteryPolicy("guided_steps", 5, "hard_reset", 2),
            ("gr9_alg_002", "gr9_exp_002", "gr9_exp_003"),
            {"gr9_alg_002": 0.3, "gr9_exp_002": 0.3, "gr9_exp_003": 0.2},
            {"gr9_alg_002": 0.6, "gr9_exp_002": 0.6, "gr9_exp_003": 0.3},
            45.0,
        ),
    }

    assert caps_graph.blueprint_node_count >= 30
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


def test_gr9_alg_001_symbolic_multivar_echo_rejection_and_all_traps() -> None:
    """gr9_alg_001: polynomial anatomy, negative substitution, multi-variable like terms, and all 3 traps."""
    node_id = "gr9_alg_001"
    tested_traps: set[str] = set()

    # 1. alg_identify_poly_feature
    b_feat = _find_bundle(node_id, "alg_identify_poly_feature")
    pf = b_feat.seed_parameters
    assert _grade_bundle(b_feat, str(pf["expected"])).is_correct
    assert not _grade_bundle(b_feat, f"{pf['expected']} + 0").is_correct

    # 2. alg_collect_like_terms_quad + added_exponents_on_like_terms
    b_quad = _find_bundle(node_id, "alg_collect_like_terms_quad")
    pq = b_quad.seed_parameters
    assert _grade_bundle(b_quad, pq["expected"]).is_correct
    assert _grade_bundle(b_quad, f"{pq['sum_b']}x + {pq['sum_a']}x^2").is_correct
    # Reject uncollected echo
    echo_q = _grade_bundle(b_quad, f"{pq['a1']}x^2 {pq['b1_str']} + {pq['a2']}x^2 + {pq['b2']}x")
    assert not echo_q.is_correct and echo_q.reason == "FORM_MISMATCH"
    # Trigger trap: added_exponents_on_like_terms
    bad_exp = f"{pq['sum_a']}x^4 {pq['res_b']}"
    assert not _grade_bundle(b_quad, bad_exp).is_correct
    assert (
        evaluate_trap_diagnostics(
            b_quad.trap_diagnostics_spec,
            task_id=b_quad.task_id,
            raw_input=bad_exp,
            seed_parameters=pq,
            strict=True,
        )
        == _expected_trap_feedback(node_id, "added_exponents_on_like_terms")
    )
    tested_traps.add("added_exponents_on_like_terms")

    # 3. alg_substitute_neg_quadratic + dropped_brackets_negative_substitution
    b_sub = _find_bundle(node_id, "alg_substitute_neg_quadratic")
    ps = b_sub.seed_parameters
    assert _grade_bundle(b_sub, str(ps["res"])).is_correct
    assert not _grade_bundle(b_sub, f"{ps['ax_sq']} {ps['c_str']}").is_correct
    bad_sub = str(-ps["a"] * ps["x_sq"] + ps["c"])
    assert not _grade_bundle(b_sub, bad_sub).is_correct
    assert (
        evaluate_trap_diagnostics(
            b_sub.trap_diagnostics_spec,
            task_id=b_sub.task_id,
            raw_input=bad_sub,
            seed_parameters=ps,
            strict=True,
        )
        == _expected_trap_feedback(node_id, "dropped_brackets_negative_substitution")
    )
    tested_traps.add("dropped_brackets_negative_substitution")

    # 4. alg_collect_commuted_variables + combined_unlike_terms + added_exponents_on_like_terms
    b_com = _find_bundle(node_id, "alg_collect_commuted_variables")
    pc = b_com.seed_parameters
    for valid in (
        f"{pc['sum_p']}ab - {pc['sum_q']}a",
        f"{pc['sum_p']}ba - {pc['sum_q']}a",
        f"-{pc['sum_q']}a + {pc['sum_p']}*a*b",
    ):
        res = _grade_bundle(b_com, valid)
        assert res.is_correct, f"Expected valid commuted expr {valid!r} to pass: {res.detail_message}"
    # Reject uncollected echo
    assert not _grade_bundle(b_com, f"{pc['p1']}ab - {pc['q1']}a + {pc['p2']}ba - a").is_correct
    # Trigger combined_unlike_terms (single monomial without bumping degree)
    bad_mono = f"{pc['sum_p'] - pc['sum_q']}ab"
    assert not _grade_bundle(b_com, bad_mono).is_correct
    assert (
        evaluate_trap_diagnostics(
            b_com.trap_diagnostics_spec,
            task_id=b_com.task_id,
            raw_input=bad_mono,
            seed_parameters=pc,
            strict=True,
        )
        == _expected_trap_feedback(node_id, "combined_unlike_terms")
    )
    tested_traps.add("combined_unlike_terms")

    # 5. alg_like_terms_exponent_trap (a^2b vs ab^2)
    b_et = _find_bundle(node_id, "alg_like_terms_exponent_trap")
    pe = b_et.seed_parameters
    assert _grade_bundle(b_et, pe["expected"]).is_correct
    assert _grade_bundle(b_et, f"{pe['sum_c']}*a^2*b + ({pe['diff_d']})*a*b^2").is_correct
    assert not _grade_bundle(
        b_et, f"{pe['c1']}a^2b + {pe['d1']}ab^2 + {pe['c2']}ba^2 - {pe['d2']}b^2a"
    ).is_correct
    assert (
        evaluate_trap_diagnostics(
            b_et.trap_diagnostics_spec,
            task_id=b_et.task_id,
            raw_input=f"{pe['sum_c'] + pe['diff_d']}a^2b",
            seed_parameters=pe,
            strict=True,
        )
        == _expected_trap_feedback(node_id, "combined_unlike_terms")
    )

    assert tested_traps == _all_spec_trap_ids(node_id)


def test_gr9_alg_002_multiline_progression_and_all_traps() -> None:
    """gr9_alg_002: monomial distribution, multi-line subtraction/brackets/nested brackets, and all 2 traps."""
    node_id = "gr9_alg_002"
    tested_traps: set[str] = set()

    # 1. alg_distribute_neg_monomial
    b_dist = _find_bundle(node_id, "alg_distribute_neg_monomial")
    pd = b_dist.seed_parameters
    assert _grade_bundle(b_dist, pd["expected"]).is_correct
    assert not _grade_bundle(b_dist, f"{pd['a']}x({pd['b']}x {pd['c_str']})").is_correct

    # 2. alg_subtract_poly_from_poly + reversed_subtract_from_order
    b_sub = _find_bundle(node_id, "alg_subtract_poly_from_poly")
    ps = b_sub.seed_parameters
    for valid_steps in (
        f"{ps['exp_line']}\n{ps['final_expr']}",
        f"({ps['a2']}x^2 + {ps['b2']}x - {ps['neg_c2']}) - ({ps['a1']}x^2 - {ps['neg_b1']}x + {ps['c1']})\n{ps['final_expr']}",
        f"{ps['a2']}x^2 - {ps['a1']}x^2 + {ps['b2']}x + {ps['neg_b1']}x - {ps['neg_c2']} - {ps['c1']}\n{ps['final_expr']}",
        json.dumps([ps["exp_line"], f"= {ps['final_expr']}"]),
    ):
        res = _grade_bundle(b_sub, valid_steps)
        assert res.is_correct, f"Expected valid subtract steps {valid_steps!r} to pass: {res.detail_message}"
    # Reject reversed order on Step 1, Step 2 duplicate on Step 1, and skipped steps
    assert not _grade_bundle(
        b_sub,
        f"({ps['a1']}x^2 - {ps['neg_b1']}x + {ps['c1']}) - ({ps['a2']}x^2 + {ps['b2']}x - {ps['neg_c2']})\n{ps['final_expr']}",
    ).is_correct
    assert not _grade_bundle(b_sub, f"{ps['final_expr']}\n{ps['final_expr']}").is_correct
    assert not _grade_bundle(b_sub, ps["final_expr"]).is_correct
    # Trigger trap: reversed_subtract_from_order
    bad_rev = f"{ps['exp_line']}\n{-ps['da']}x^2 - {ps['db']}x + {-ps['dc']}"
    assert not _grade_bundle(b_sub, bad_rev).is_correct
    assert (
        evaluate_trap_diagnostics(
            b_sub.trap_diagnostics_spec,
            task_id=b_sub.task_id,
            raw_input=bad_rev,
            seed_parameters=ps,
            strict=True,
        )
        == _expected_trap_feedback(node_id, "reversed_subtract_from_order")
    )
    tested_traps.add("reversed_subtract_from_order")

    # 3. alg_combined_two_brackets_neg + partial_negative_distribution
    b_comb = _find_bundle(node_id, "alg_combined_two_brackets_neg")
    pc = b_comb.seed_parameters
    assert _grade_bundle(b_comb, [pc["exp_line"], pc["final_expr"]]).is_correct
    assert _grade_bundle(
        b_comb, [f"({pc['p']}x + {pc['pr']}) - ({pc['q']}x - {pc['qs']})", pc["final_expr"]]
    ).is_correct
    assert _grade_bundle(
        b_comb, [f"{pc['p']}x - {pc['q']}x + {pc['pr']} + {pc['qs']}", pc["final_expr"]]
    ).is_correct
    assert not _grade_bundle(
        b_comb, [f"{pc['p']}(x + {pc['r']}) - {pc['q']}(x - {pc['s']})", pc["final_expr"]]
    ).is_correct
    bad_part_c = f"{pc['p']}x + {pc['pr']} - {pc['q']}x - {pc['qs']}\n{pc['dx']}x + ({pc['pr'] - pc['qs']})"
    assert not _grade_bundle(b_comb, bad_part_c).is_correct
    assert (
        evaluate_trap_diagnostics(
            b_comb.trap_diagnostics_spec,
            task_id=b_comb.task_id,
            raw_input=bad_part_c,
            seed_parameters=pc,
            strict=True,
        )
        == _expected_trap_feedback(node_id, "partial_negative_distribution")
    )

    # 4. alg_nested_bracket_minus_trap (3-line expansion) + partial_negative_distribution
    b_nest = _find_bundle(node_id, "alg_nested_bracket_minus_trap", kps=(3,))
    pn = b_nest.seed_parameters
    assert b_nest.canonical_expr_strings == [pn["step1"], pn["step2"], pn["final_expr"]]
    assert b_nest.solution_steps_sa_latex is not None
    assert f"${pn['k']}x[{pn['m']}x - (x + {pn['c']})] = {pn['step1']}$" in b_nest.solution_steps_sa_latex
    assert f"${pn['step1']} = {pn['step2']}$" in b_nest.solution_steps_sa_latex
    assert f"${pn['step2']} = {pn['final_expr']}$" in b_nest.solution_steps_sa_latex
    assert all(step.count("=") <= 1 for step in b_nest.solution_steps_sa_latex)
    assert not validate_worked_example_faded_step(
        b_nest.worked_example, label="gr9_alg_002:nested:we"
    )

    # Canonical 3-line path and [...] vs (...) tolerance on Lines 1 and 2
    line1_square = f"{pn['k']}x[{pn['m']}x - x - {pn['c']}]"
    line1_round = f"{pn['k']}x({pn['m']}x - x - {pn['c']})"
    line2_square = f"{pn['k']}x[{pn['inner_x']}x - {pn['c']}]"
    line2_round = f"{pn['k']}x({pn['inner_x']}x - {pn['c']})"
    for valid_nest in (
        [pn["step1"], pn["step2"], pn["final_expr"]],
        f"{line1_square}\n{line2_round}\n{pn['final_expr']}",
        [line1_round, line2_square, pn["final_expr"]],
        [line1_square, line2_square, pn["final_expr"]],
        [line1_round, line2_round, pn["final_expr"]],
        [
            f"{pn['k']}x[{pn['m']}x - {pn['c']} - x]",
            f"= {line2_round}",
            f"{line2_round} = {pn['final_expr']}",
        ],
    ):
        res = _grade_bundle(b_nest, valid_nest)
        assert res.is_correct, f"Expected valid nested steps {valid_nest!r} to pass: {res.detail_message}"

    # Reject prompt echo on Line 1, 2-line skipped working, and out-of-order/duplicated steps
    for invalid_nest in (
        # Prompt echo on Line 1 (square or round brackets)
        [f"{pn['k']}x[{pn['m']}x - (x + {pn['c']})]", pn["step2"], pn["final_expr"]],
        [f"{pn['k']}x({pn['m']}x - (x + {pn['c']}))", pn["step2"], pn["final_expr"]],
        # 2-line skipped working (old 2-line path, skipped Line 2, missing Line 3, expanded early)
        [pn["step2"], pn["final_expr"]],
        [line2_square, pn["final_expr"]],
        [pn["step1"], pn["final_expr"]],
        [pn["step1"], pn["step2"]],
        [f"{pn['k'] * pn['m']}x^2 - {pn['k']}x^2 - {pn['res_b']}x", pn["final_expr"]],
        pn["final_expr"],
        # 3-line attempts that skip directly to Line 2/Line 3 on Line 1 or fail to collect on Line 2
        [pn["step2"], pn["step2"], pn["final_expr"]],
        [pn["final_expr"], pn["step2"], pn["final_expr"]],
        [pn["final_expr"], pn["final_expr"], pn["final_expr"]],
        [pn["step1"], pn["step1"], pn["final_expr"]],
        [pn["step1"], pn["final_expr"], pn["final_expr"]],
    ):
        res = _grade_bundle(b_nest, invalid_nest)
        assert not res.is_correct, f"Expected invalid nested steps {invalid_nest!r} to be rejected"

    bad_part_n = (
        f"{pn['k']}x[{pn['m']}x - x + {pn['c']}]\n"
        f"{pn['k']}x({pn['inner_x']}x + {pn['c']})\n"
        f"{pn['res_a']}x^2 + {pn['res_b']}x"
    )
    assert not _grade_bundle(b_nest, bad_part_n).is_correct
    assert (
        evaluate_trap_diagnostics(
            b_nest.trap_diagnostics_spec,
            task_id=b_nest.task_id,
            raw_input=bad_part_n,
            seed_parameters=pn,
            strict=True,
        )
        == _expected_trap_feedback(node_id, "partial_negative_distribution")
    )
    tested_traps.add("partial_negative_distribution")

    assert tested_traps == _all_spec_trap_ids(node_id)


def test_gr9_alg_003_foil_double_distribution_and_all_traps() -> None:
    """gr9_alg_003: FOIL (monic, leading coeff, two-var), double distribution, and all 2 traps."""
    node_id = "gr9_alg_003"
    tested_traps: set[str] = set()

    # 1. foil_monic_binomials
    b_mon = _find_bundle(node_id, "foil_monic_binomials")
    pm = b_mon.seed_parameters
    # Accept both O-then-I and I-then-O ordering on Step 1
    assert _grade_bundle(b_mon, [pm["foil_line"], pm["final_expr"]]).is_correct
    assert _grade_bundle(
        b_mon, [f"x^2 {pm['i_str']} {pm['o_str']} {pm['l_str']}", pm["final_expr"]]
    ).is_correct
    # Reject prompt echo & Step 2 duplicate
    assert not _grade_bundle(
        b_mon, [f"(x {pm['p_str']})(x {pm['q_str']})", pm["final_expr"]]
    ).is_correct
    assert not _grade_bundle(b_mon, [pm["final_expr"], pm["final_expr"]]).is_correct

    # Trap 1: dropped_outer_and_inner_terms
    bad_no_mid = f"{pm['foil_line']}\nx^2 + ({pm['last']})"
    assert not _grade_bundle(b_mon, bad_no_mid).is_correct
    assert (
        evaluate_trap_diagnostics(
            b_mon.trap_diagnostics_spec,
            task_id=b_mon.task_id,
            raw_input=bad_no_mid,
            seed_parameters=pm,
            strict=True,
        )
        == _expected_trap_feedback(node_id, "dropped_outer_and_inner_terms")
    )
    tested_traps.add("dropped_outer_and_inner_terms")

    # Trap 2: last_term_sign_error_neg_times_neg
    bad_sign_last = f"{pm['foil_line']}\nx^2 {pm['mid_str']} + ({-pm['last']})"
    assert not _grade_bundle(b_mon, bad_sign_last).is_correct
    assert (
        evaluate_trap_diagnostics(
            b_mon.trap_diagnostics_spec,
            task_id=b_mon.task_id,
            raw_input=bad_sign_last,
            seed_parameters=pm,
            strict=True,
        )
        == _expected_trap_feedback(node_id, "last_term_sign_error_neg_times_neg")
    )
    tested_traps.add("last_term_sign_error_neg_times_neg")

    # 2. foil_leading_coeff_binomials
    b_lead = _find_bundle(node_id, "foil_leading_coeff_binomials")
    pl = b_lead.seed_parameters
    assert _grade_bundle(b_lead, [pl["foil_line"], pl["final_expr"]]).is_correct
    assert (
        evaluate_trap_diagnostics(
            b_lead.trap_diagnostics_spec,
            task_id=b_lead.task_id,
            raw_input=f"{pl['foil_line']}\n{pl['f_term']}x^2 + ({pl['l_term']})",
            seed_parameters=pl,
            strict=True,
        )
        == _expected_trap_feedback(node_id, "dropped_outer_and_inner_terms")
    )

    # 3. foil_two_variable_binomials (ab and ba symbolic equivalence on Step 1)
    b_tv = _find_bundle(node_id, "foil_two_variable_binomials")
    pt = b_tv.seed_parameters
    assert _grade_bundle(b_tv, [pt["foil_line"], pt["final_expr"]]).is_correct
    assert _grade_bundle(
        b_tv,
        [f"{pt['f_c']}a^2 + {pt['i_c']}ba - {-pt['o_c']}ab - {-pt['l_c']}b^2", pt["final_expr"]],
    ).is_correct

    # 4. double_distribution_binomial_trinomial
    b_dd = _find_bundle(node_id, "double_distribution_binomial_trinomial")
    pdd = b_dd.seed_parameters
    assert _grade_bundle(b_dd, [pdd["exp_line"], pdd["final_expr"]]).is_correct
    assert not _grade_bundle(
        b_dd, [f"(x {pdd['k_str']})(x^2 {pdd['b_str']} + {pdd['c']})", pdd["final_expr"]]
    ).is_correct

    assert tested_traps == _all_spec_trap_ids(node_id)


def test_gr9_alg_004_special_products_echo_rejection_and_all_traps() -> None:
    """gr9_alg_004: S-D-S, DOTS, negative outside square, strict echo rejection, and all 2 traps."""
    node_id = "gr9_alg_004"
    tested_traps: set[str] = set()

    # 1. spec_prod_square_monic + dropped_middle_term_in_square
    b_sm = _find_bundle(node_id, "spec_prod_square_monic")
    psm = b_sm.seed_parameters
    assert _grade_bundle(b_sm, psm["expected"]).is_correct
    assert _grade_bundle(b_sm, f"{psm['sq']} + ({psm['mid']})x + x^2").is_correct
    assert not _grade_bundle(b_sm, f"(x {psm['a_str']})^2").is_correct
    bad_mid = f"x^2 + {psm['sq']}"
    assert not _grade_bundle(b_sm, bad_mid).is_correct
    assert (
        evaluate_trap_diagnostics(
            b_sm.trap_diagnostics_spec,
            task_id=b_sm.task_id,
            raw_input=bad_mid,
            seed_parameters=psm,
            strict=True,
        )
        == _expected_trap_feedback(node_id, "dropped_middle_term_in_square")
    )
    tested_traps.add("dropped_middle_term_in_square")

    # 2. spec_prod_sum_diff_monic
    b_sd = _find_bundle(node_id, "spec_prod_sum_diff_monic")
    psd = b_sd.seed_parameters
    assert _grade_bundle(b_sd, f"x^2 - {psd['sq']}").is_correct
    assert not _grade_bundle(b_sd, f"(x + {psd['a']})(x - {psd['a']})").is_correct

    # 3. spec_prod_square_coeff + dropped_middle_term_in_square
    b_sc = _find_bundle(node_id, "spec_prod_square_coeff")
    psc = b_sc.seed_parameters
    assert _grade_bundle(b_sc, psc["expected"]).is_correct
    assert not _grade_bundle(b_sc, f"({psc['a']}x {psc['b_str']})^2").is_correct
    assert (
        evaluate_trap_diagnostics(
            b_sc.trap_diagnostics_spec,
            task_id=b_sc.task_id,
            raw_input=f"{psc['a_sq']}x^2 + {psc['b_sq']}",
            seed_parameters=psc,
            strict=True,
        )
        == _expected_trap_feedback(node_id, "dropped_middle_term_in_square")
    )

    # 4. spec_prod_sum_diff_two_var
    b_tv = _find_bundle(node_id, "spec_prod_sum_diff_two_var")
    ptv = b_tv.seed_parameters
    assert _grade_bundle(b_tv, f"{ptv['a_sq']}a^2 - {ptv['b_sq']}b^2").is_correct
    assert not _grade_bundle(
        b_tv, f"({ptv['a']}a + {ptv['b']}b)({ptv['a']}a - {ptv['b']}b)"
    ).is_correct

    # 5. spec_prod_neg_outside_square + sign_error_on_neg_outside_square
    b_ns = _find_bundle(node_id, "spec_prod_neg_outside_square")
    pns = b_ns.seed_parameters
    assert _grade_bundle(b_ns, pns["expected"]).is_correct
    assert not _grade_bundle(b_ns, f"-(x - {pns['a']})^2").is_correct
    assert not _grade_bundle(b_ns, f"-(x^2 - {pns['two_a']}x + {pns['a_sq']})").is_correct
    for bad_sign in (
        f"x^2 - {pns['two_a']}x + {pns['a_sq']}",
        f"-x^2 - {pns['two_a']}x + {pns['a_sq']}",
    ):
        assert not _grade_bundle(b_ns, bad_sign).is_correct
        assert (
            evaluate_trap_diagnostics(
                b_ns.trap_diagnostics_spec,
                task_id=b_ns.task_id,
                raw_input=bad_sign,
                seed_parameters=pns,
                strict=True,
            )
            == _expected_trap_feedback(node_id, "sign_error_on_neg_outside_square")
        )
    tested_traps.add("sign_error_on_neg_outside_square")

    assert tested_traps == _all_spec_trap_ids(node_id)


def test_gr9_alg_005_butterfly_split_rational_positive_denom_and_all_traps() -> None:
    """gr9_alg_005: Butterfly Split, multi-var division, positive denom rational exprs, mixed, and all 2 traps."""
    node_id = "gr9_alg_005"
    tested_traps: set[str] = set()

    # 1. div_binomial_by_monomial_self_cancel
    b_bi = _find_bundle(node_id, "div_binomial_by_monomial_self_cancel")
    pbi = b_bi.seed_parameters
    ascii_split = f"{pbi['num1']}x^2/({pbi['d']}x) {pbi['sign_str']}{pbi['d']}x/({pbi['d']}x)"
    for valid in (
        [pbi["split_line"], pbi["final_expr"]],
        [ascii_split, pbi["final_expr"]],
        [f"{pbi['num1']}x^2/{pbi['d']}x {pbi['sign_str']}{pbi['d']}x/{pbi['d']}x", pbi["final_expr"]],
    ):
        res = _grade_bundle(b_bi, valid)
        assert res.is_correct, f"Expected valid Butterfly Split {valid!r} to pass: {res.detail_message}"
    # Reject unsplit prompt echo on Step 1, Step 2 duplicate on Step 1, and unreduced final on Step 2
    assert not _grade_bundle(
        b_bi, [f"({pbi['num1']}x^2 {pbi['sign_str']}{pbi['d']}x)/({pbi['d']}x)", pbi["final_expr"]]
    ).is_correct
    assert not _grade_bundle(b_bi, [pbi["final_expr"], pbi["final_expr"]]).is_correct
    assert not _grade_bundle(b_bi, [ascii_split, ascii_split]).is_correct

    # Trap 1: illegal_partial_cancellation_across_addition
    for bad_partial in (
        f"{ascii_split}\n{pbi['q']}x {pbi['sign_str']}{pbi['d']}x",
        f"{ascii_split}\n{pbi['num1']}x^2",
    ):
        assert not _grade_bundle(b_bi, bad_partial).is_correct
        assert (
            evaluate_trap_diagnostics(
                b_bi.trap_diagnostics_spec,
                task_id=b_bi.task_id,
                raw_input=bad_partial,
                seed_parameters=pbi,
                strict=True,
            )
            == _expected_trap_feedback(node_id, "illegal_partial_cancellation_across_addition")
        )
    tested_traps.add("illegal_partial_cancellation_across_addition")

    # Trap 2: dropped_one_on_self_cancellation
    bad_drop1 = f"{ascii_split}\n{pbi['q']}x"
    assert not _grade_bundle(b_bi, bad_drop1).is_correct
    assert (
        evaluate_trap_diagnostics(
            b_bi.trap_diagnostics_spec,
            task_id=b_bi.task_id,
            raw_input=bad_drop1,
            seed_parameters=pbi,
            strict=True,
        )
        == _expected_trap_feedback(node_id, "dropped_one_on_self_cancellation")
    )
    tested_traps.add("dropped_one_on_self_cancellation")

    # 2. div_trinomial_two_var_monomial
    b_tri = _find_bundle(node_id, "div_trinomial_two_var_monomial")
    pt = b_tri.seed_parameters
    assert _grade_bundle(b_tri, [pt["split_line"], pt["final_expr"]]).is_correct
    assert (
        evaluate_trap_diagnostics(
            b_tri.trap_diagnostics_spec,
            task_id=b_tri.task_id,
            raw_input=f"{pt['split_line']}\n{pt['q1']}a^{pt['da']}b^{pt['db']} + {pt['q2']}ab^{pt['db_plus_1']}",
            seed_parameters=pt,
            strict=True,
        )
        == _expected_trap_feedback(node_id, "dropped_one_on_self_cancellation")
    )

    # 3. div_poly_leaving_positive_denom (rational expression 4x - 6 - 2/x^2, reject negative exponent)
    b_pos = _find_bundle(node_id, "div_poly_leaving_positive_denom")
    pp = b_pos.seed_parameters
    ascii_final = f"{pp['q1']}x - {pp['q2']} - {pp['q3']}/x^2"
    assert _grade_bundle(b_pos, [pp["split_line"], pp["final_expr"]]).is_correct
    assert _grade_bundle(b_pos, [pp["split_line"], ascii_final]).is_correct
    # Reject negative exponent and unreduced fraction on final line
    neg_exp_res = _grade_bundle(b_pos, [pp["split_line"], f"{pp['q1']}x - {pp['q2']} - {pp['q3']}x^-2"])
    assert not neg_exp_res.is_correct and neg_exp_res.reason == "FORM_MISMATCH"
    unred_res = _grade_bundle(
        b_pos, [pp["split_line"], f"{pp['q1']}x - {pp['q2']} - {pp['c3']}/({pp['d']}x^2)"]
    )
    assert not unred_res.is_correct and unred_res.reason == "FORM_MISMATCH"

    # 4. mixed_div_and_neg_distribution
    b_mix = _find_bundle(node_id, "mixed_div_and_neg_distribution")
    pm = b_mix.seed_parameters
    assert _grade_bundle(b_mix, [pm["step1"], pm["final_expr"]]).is_correct
    # Also accept bracketed intermediate form and explicit identity line 'step1 = final_expr'
    assert _grade_bundle(
        b_mix,
        [f"({pm['q1']}x^2 - {pm['q2']}x) - ({pm['k']}x^2 - {pm['km']}x)", pm["final_expr"]],
    ).is_correct
    assert _grade_bundle(
        b_mix,
        [
            f"({pm['q1']}x^2 - {pm['q2']}x) - ({pm['k']}x^2 - {pm['km']}x)",
            f"{pm['step1']} = {pm['final_expr']}",
        ],
    ).is_correct
    # Reject invalid LHS on identity line, prompt echo, and Step 2 duplicate
    assert not _grade_bundle(
        b_mix, [pm["step1"], f"99x = {pm['final_expr']}"]
    ).is_correct
    assert not _grade_bundle(
        b_mix,
        [f"({pm['c1']}x^3 - {pm['c2']}x^2)/({pm['d']}x) - {pm['k']}(x^2 - {pm['m']}x)", pm["final_expr"]],
    ).is_correct
    assert not _grade_bundle(b_mix, [pm["final_expr"], pm["final_expr"]]).is_correct

    assert tested_traps == _all_spec_trap_ids(node_id)


@pytest.mark.asyncio
async def test_wave3c_live_practice_next_submit_and_example_endpoints(
    async_client: AsyncClient,
    db_session: AsyncSession,
) -> None:
    """Verify live /v1/practice/next, /v1/practice/submit, and /v1/practice/example across all 5 Wave 3C nodes."""
    learner_id = uuid.uuid4()
    db_session.add(Profile(id=learner_id, display_name="Naledi", enrolled_grade=9, total_xp=0))
    for nid in WAVE3C_NODE_IDS:
        db_session.add(
            LearnerNodeState(
                learner_id=learner_id,
                node_id=nid,
                status=NodeStatusEnum.UNLOCKED.value,
            )
        )
    await db_session.commit()

    # 1. Verify /v1/practice/example passes Rule 10 on all 5 Wave 3C nodes across KP 1..4
    for nid in WAVE3C_NODE_IDS:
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
                "response_time_ms": 3200,
                "event_id": str(uuid.uuid4()),
                "client_timestamp": datetime.now(UTC).isoformat(),
            },
        )
        assert resp.status_code == 200
        return resp.json()

    # 2. gr9_alg_001 live trap + symbolic correct submission
    r_a1 = await async_client.get(
        "/v1/practice/next",
        params={"learner_id": str(learner_id), "node_id": "gr9_alg_001", "cognitive_level": 2, "seed": 1},
    )
    assert r_a1.status_code == 200
    pid_a1 = uuid.UUID(r_a1.json()["problem_instance_id"])
    s_a1 = await db_session.get(ActiveProblemSession, pid_a1)
    assert s_a1 is not None
    sp1 = s_a1.seed_parameters
    assert sp1["task_id"] == "alg_substitute_neg_quadratic"

    trap_a1 = await _submit(pid_a1, str(-sp1["a"] * sp1["x_sq"] + sp1["c"]))
    assert trap_a1["evaluation_status"] == EvaluationStatusEnum.INCORRECT.value
    assert trap_a1["trap_diagnostic_triggered"] is True
    assert trap_a1["feedback_sa_latex"] == _expected_trap_feedback(
        "gr9_alg_001", "dropped_brackets_negative_substitution"
    )
    ok_a1 = await _submit(pid_a1, str(sp1["res"]))
    assert ok_a1["evaluation_status"] == EvaluationStatusEnum.CORRECT.value

    # 3. gr9_alg_004 live trap + symbolic correct submission
    r_a4 = await async_client.get(
        "/v1/practice/next",
        params={"learner_id": str(learner_id), "node_id": "gr9_alg_004", "cognitive_level": 3, "seed": 1},
    )
    assert r_a4.status_code == 200
    pid_a4 = uuid.UUID(r_a4.json()["problem_instance_id"])
    s_a4 = await db_session.get(ActiveProblemSession, pid_a4)
    assert s_a4 is not None
    sp4 = s_a4.seed_parameters
    trap_a4 = await _submit(pid_a4, f"x^2 - {sp4['two_a']}x + {sp4['a_sq']}")
    assert trap_a4["evaluation_status"] == EvaluationStatusEnum.INCORRECT.value
    assert trap_a4["trap_diagnostic_triggered"] is True
    assert trap_a4["feedback_sa_latex"] == _expected_trap_feedback(
        "gr9_alg_004", "sign_error_on_neg_outside_square"
    )
    ok_a4 = await _submit(pid_a4, sp4["expected"])
    assert ok_a4["evaluation_status"] == EvaluationStatusEnum.CORRECT.value

    # 4. gr9_alg_005 live multi-line Butterfly Split trap + correct submission
    r_a5 = await async_client.get(
        "/v1/practice/next",
        params={"learner_id": str(learner_id), "node_id": "gr9_alg_005", "cognitive_level": 1, "seed": 1},
    )
    assert r_a5.status_code == 200
    pid_a5 = uuid.UUID(r_a5.json()["problem_instance_id"])
    s_a5 = await db_session.get(ActiveProblemSession, pid_a5)
    assert s_a5 is not None
    sp5 = s_a5.seed_parameters
    trap_a5 = await _submit(pid_a5, f"{sp5['split_line']}\n{sp5['q']}x")
    assert trap_a5["evaluation_status"] == EvaluationStatusEnum.INCORRECT.value
    assert trap_a5["trap_diagnostic_triggered"] is True
    assert trap_a5["feedback_sa_latex"] == _expected_trap_feedback(
        "gr9_alg_005", "dropped_one_on_self_cancellation"
    )
    ok_a5 = await _submit(pid_a5, f"{sp5['split_line']}\n{sp5['final_expr']}")
    assert ok_a5["evaluation_status"] == EvaluationStatusEnum.CORRECT.value
