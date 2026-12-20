"""Targeted unit & API tests for Wave 3D Grade 9 Factorisation nodes (gr9_alg_006–009).

Covers for all 4 nodes:
- Graph wiring (34 compiled blueprint nodes), lesson.md presence, prerequisites, FIRe edge weights,
  target_seconds_per_item, and locked mastery policies.
- SymPy-backed factorisation grading:
  - Commutative factor/bracket order acceptance (e.g. (x + 3)(x - 2) == (x - 2)(x + 3)).
  - Strict rejection of unfactored expressions (prompt echoes) and partially factored expressions
    (remaining numerical/variable HCF, unfactored DOTS, or unfactored trinomials).
  - Multi-line intermediate step verification for gr9_alg_007, gr9_alg_008, and gr9_alg_009.
  - Exact choice string / option ID routing for dots_sum_of_squares_trap_mcq (no SymPy parsing).
- Irreducibility guardrail on gr9_alg_006 hcf_trinomial_positive across 200 seeds.
- Every declared trap_id in all 4 spec.json files (exact feedback + zero canonical false triggers).
- Rule 10 faded-step self-verification on worked_example and twin_example + live practice API flow.
"""

from __future__ import annotations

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
from app.generators.spec_engine import (
    evaluate_trap_diagnostics,
    is_perfect_square,
    load_node_spec,
)
from verify_node import validate_worked_example_faded_step

WAVE3D_NODE_IDS = (
    "gr9_alg_006",
    "gr9_alg_007",
    "gr9_alg_008",
    "gr9_alg_009",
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


def test_wave3d_nodes_graph_wiring_fire_weights_and_policies(
    caps_graph: ImmutableCAPSGraph,
) -> None:
    """Verify all 4 Wave 3D nodes are wired in curriculum_graph.json (34 total) with exact metadata."""
    expected = {
        "gr9_alg_006": (
            MasteryPolicy("single_answer", 5, "hard_reset", 2),
            ("gr9_alg_002", "gr9_alg_005", "gr9_num_004"),
            {"gr9_alg_002": 0.3, "gr9_alg_005": 0.25, "gr9_num_004": 0.15},
            {"gr9_alg_002": 0.4, "gr9_alg_005": 0.35, "gr9_num_004": 0.25},
            60.0,
        ),
        "gr9_alg_007": (
            MasteryPolicy("guided_steps", 5, "hard_reset", 2),
            ("gr9_alg_006", "gr9_alg_002"),
            {"gr9_alg_006": 0.45, "gr9_alg_002": 0.2},
            {"gr9_alg_006": 0.7, "gr9_alg_002": 0.3},
            75.0,
        ),
        "gr9_alg_008": (
            MasteryPolicy("guided_steps", 5, "hard_reset", 2),
            ("gr9_alg_006", "gr9_alg_004", "gr9_int_002"),
            {"gr9_alg_006": 0.3, "gr9_alg_004": 0.3, "gr9_int_002": 0.15},
            {"gr9_alg_006": 0.4, "gr9_alg_004": 0.4, "gr9_int_002": 0.2},
            70.0,
        ),
        "gr9_alg_009": (
            MasteryPolicy("guided_steps", 5, "hard_reset", 2),
            ("gr9_alg_006", "gr9_alg_003"),
            {"gr9_alg_006": 0.3, "gr9_alg_003": 0.4},
            {"gr9_alg_006": 0.4, "gr9_alg_003": 0.6},
            85.0,
        ),
    }

    assert caps_graph.blueprint_node_count >= 34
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


def test_gr9_alg_006_hcf_irreducibility_partial_rejection_and_all_traps() -> None:
    """gr9_alg_006: monomial HCF, irreducibility guardrail, partial/unfactored rejection, and all 3 traps."""
    node_id = "gr9_alg_006"
    tested_traps: set[str] = set()

    # Guardrail check across 200 seeds: hcf_trinomial_positive inner quadratic is always irreducible over Z
    node_stub = SimpleNamespace(id=node_id)
    trinomial_checked = 0
    for kp in (1, 2, 3, 4):
        for seed in range(1, 51):
            b = generate_problem_for_node(node_stub, cognitive_level=kp, seed=seed)
            if b.task_id == "hcf_trinomial_positive":
                trinomial_checked += 1
                a_v, b_v, c_v = b.seed_parameters["a"], b.seed_parameters["b"], b.seed_parameters["c"]
                disc = b_v * b_v - 4 * a_v * c_v
                assert disc < 0 or not is_perfect_square(disc), (
                    f"Reducible trinomial generated: a={a_v}, b={b_v}, c={c_v} (disc={disc})"
                )
    assert trinomial_checked > 0

    # 1. hcf_binomial_placeholder_one + dropped_placeholder_one + partial_hcf_left_inside_bracket
    b_ph = _find_bundle(node_id, "hcf_binomial_placeholder_one")
    p = b_ph.seed_parameters
    assert _grade_bundle(b_ph, p["expected"]).is_correct
    # Commutative factor order accepted
    assert _grade_bundle(b_ph, f"({p['k']}{p['var']} {p['sign_str']} 1)({p['h']}{p['var']})").is_correct
    # Unfactored echo rejected
    echo_res = _grade_bundle(b_ph, p["expr_latex"])
    assert not echo_res.is_correct and echo_res.reason == "FORM_MISMATCH"
    # Partial HCF (only variable extracted, numeric HCF left inside) rejected & triggers trap
    partial_var = f"{p['var']}({p['c1']}{p['var']} {p['sign_str']} {p['h']})"
    part_res = _grade_bundle(b_ph, partial_var)
    assert not part_res.is_correct and part_res.reason == "FORM_MISMATCH"
    assert (
        evaluate_trap_diagnostics(
            b_ph.trap_diagnostics_spec,
            task_id=b_ph.task_id,
            raw_input=partial_var,
            seed_parameters=p,
            strict=True,
        )
        == _expected_trap_feedback(node_id, "partial_hcf_left_inside_bracket")
    )
    tested_traps.add("partial_hcf_left_inside_bracket")

    # Trap: dropped_placeholder_one
    dropped_one = f"{p['h']}{p['var']}({p['k']}{p['var']})"
    assert not _grade_bundle(b_ph, dropped_one).is_correct
    assert (
        evaluate_trap_diagnostics(
            b_ph.trap_diagnostics_spec,
            task_id=b_ph.task_id,
            raw_input=dropped_one,
            seed_parameters=p,
            strict=True,
        )
        == _expected_trap_feedback(node_id, "dropped_placeholder_one")
    )
    tested_traps.add("dropped_placeholder_one")

    # 2. hcf_multivar_binomial: commutative order & partial HCF rejection
    b_mv = _find_bundle(node_id, "hcf_multivar_binomial")
    pm = b_mv.seed_parameters
    assert _grade_bundle(b_mv, pm["expected"]).is_correct
    assert _grade_bundle(b_mv, f"({pm['p']}a {pm['sign_str']} {pm['q']}b)({pm['h']}ba)").is_correct
    # Partial numeric-only or variable-only HCF rejected
    for partial_mv in (
        f"{pm['h']}({pm['p']}a^2b {pm['sign_str']} {pm['q']}ab^2)",
        f"ab({pm['c1']}a {pm['sign_str']} {pm['c2']}b)",
        pm["expr_latex"],
    ):
        res_mv = _grade_bundle(b_mv, partial_mv)
        assert not res_mv.is_correct and res_mv.reason == "FORM_MISMATCH"
        assert (
            evaluate_trap_diagnostics(
                b_mv.trap_diagnostics_spec,
                task_id=b_mv.task_id,
                raw_input=partial_mv,
                seed_parameters=pm,
                strict=True,
            )
            == _expected_trap_feedback(node_id, "partial_hcf_left_inside_bracket")
        )

    # 3. hcf_trinomial_positive
    b_tri = _find_bundle(node_id, "hcf_trinomial_positive")
    pt = b_tri.seed_parameters
    assert _grade_bundle(b_tri, pt["expected"]).is_correct
    assert _grade_bundle(b_tri, f"({pt['t1_in']} - {pt['b']}x + {pt['c']})({pt['h']}x)").is_correct
    assert not _grade_bundle(b_tri, f"x({pt['c1']}x^2 - {pt['c2']}x + {pt['c3']})").is_correct
    assert not _grade_bundle(b_tri, pt["expr_latex"]).is_correct

    # 4. hcf_negative_leading_trinomial + negative_hcf_sign_flip_error
    b_neg = _find_bundle(node_id, "hcf_negative_leading_trinomial")
    pn = b_neg.seed_parameters
    assert _grade_bundle(b_neg, pn["expected"]).is_correct
    assert not _grade_bundle(b_neg, pn["expr_latex"]).is_correct
    for bad_sign in (
        f"-{pn['h']}x({pn['a']}x^2 + x - {pn['c']})",
        f"-{pn['h']}x({pn['a']}x^2 - x - {pn['c']})",
    ):
        assert not _grade_bundle(b_neg, bad_sign).is_correct
        assert (
            evaluate_trap_diagnostics(
                b_neg.trap_diagnostics_spec,
                task_id=b_neg.task_id,
                raw_input=bad_sign,
                seed_parameters=pn,
                strict=True,
            )
            == _expected_trap_feedback(node_id, "negative_hcf_sign_flip_error")
        )
    tested_traps.add("negative_hcf_sign_flip_error")

    assert tested_traps == _all_spec_trap_ids(node_id)


def test_gr9_alg_007_grouping_sign_change_multiline_and_all_traps() -> None:
    """gr9_alg_007: common bracket, sign-change rule, grouping in pairs, commutative order, and all 3 traps."""
    node_id = "gr9_alg_007"
    tested_traps: set[str] = set()

    # 1. grp_common_binomial_bracket (math_input)
    b_cb = _find_bundle(node_id, "grp_common_binomial_bracket")
    pcb = b_cb.seed_parameters
    assert _grade_bundle(b_cb, pcb["expected"]).is_correct
    assert _grade_bundle(
        b_cb, f"({pcb['p']}x {pcb['sign_str']} {pcb['q']})(a + {pcb['k']}b)"
    ).is_correct
    assert not _grade_bundle(b_cb, pcb["expr_latex"]).is_correct

    # 2. grp_sign_change_bracket (multi_line_steps) + forgot_outside_sign_flip_on_subtraction
    b_sc = _find_bundle(node_id, "grp_sign_change_bracket")
    psc = b_sc.seed_parameters
    # Canonical & commuted final brackets & reversed first bracket on Step 1
    for valid_sc in (
        [psc["step1"], psc["final_expr"]],
        [psc["step1"], f"({psc['p']}a {psc['s2']} {psc['q']}b)(x - {psc['k']})"],
        [
            f"-{psc['p']}a({psc['k']} - x) {psc['s1']} {psc['q']}b({psc['k']} - x)",
            psc["final_expr"],
        ],
    ):
        res = _grade_bundle(b_sc, valid_sc)
        assert res.is_correct, f"Expected valid sign-change steps {valid_sc!r} to pass: {res.detail_message}"
    # Reject prompt echo on Step 1, Step 2 duplicate on Step 1, and unfactored Step 2
    assert not _grade_bundle(b_sc, [psc["expr_latex"], psc["final_expr"]]).is_correct
    assert not _grade_bundle(b_sc, [psc["final_expr"], psc["final_expr"]]).is_correct
    assert not _grade_bundle(b_sc, [psc["step1"], psc["step1"]]).is_correct

    bad_sc = f"{psc['step1']}\n(x - {psc['k']})({psc['p']}a {psc['s1']} {psc['q']}b)"
    assert not _grade_bundle(b_sc, bad_sc).is_correct
    assert (
        evaluate_trap_diagnostics(
            b_sc.trap_diagnostics_spec,
            task_id=b_sc.task_id,
            raw_input=bad_sc,
            seed_parameters=psc,
            strict=True,
        )
        == _expected_trap_feedback(node_id, "forgot_outside_sign_flip_on_subtraction")
    )
    tested_traps.add("forgot_outside_sign_flip_on_subtraction")

    # 3. grp_four_terms_in_pairs (multi_line_steps) + stopped_after_pairing
    b_fp = _find_bundle(node_id, "grp_four_terms_in_pairs")
    pfp = b_fp.seed_parameters
    assert _grade_bundle(b_fp, [pfp["step1"], pfp["final_expr"]]).is_correct
    assert _grade_bundle(
        b_fp,
        [
            f"x({pfp['a']}x - {pfp['b']}) + {pfp['c']}({pfp['a']}x - {pfp['b']})",
            f"({pfp['a']}x - {pfp['b']})(x + {pfp['c']})",
        ],
    ).is_correct
    assert not _grade_bundle(b_fp, [pfp["expr_latex"], pfp["final_expr"]]).is_correct
    assert not _grade_bundle(b_fp, [pfp["final_expr"], pfp["final_expr"]]).is_correct

    stopped_pair = f"{pfp['step1']}\n{pfp['step1']}"
    stop_res = _grade_bundle(b_fp, stopped_pair)
    assert not stop_res.is_correct and stop_res.reason == "FORM_MISMATCH"
    assert (
        evaluate_trap_diagnostics(
            b_fp.trap_diagnostics_spec,
            task_id=b_fp.task_id,
            raw_input=stopped_pair,
            seed_parameters=pfp,
            strict=True,
        )
        == _expected_trap_feedback(node_id, "stopped_after_pairing")
    )
    tested_traps.add("stopped_after_pairing")

    # 4. grp_commutative_addition_trap (multi_line_steps) + false_sign_change_on_addition
    b_ca = _find_bundle(node_id, "grp_commutative_addition_trap")
    pca = b_ca.seed_parameters
    assert _grade_bundle(b_ca, [pca["step1"], pca["final_expr"]]).is_correct
    assert _grade_bundle(
        b_ca,
        [f"{pca['p']}m(b + a) - {pca['q']}(b + a)", f"({pca['p']}m - {pca['q']})(b + a)"],
    ).is_correct
    assert not _grade_bundle(b_ca, [pca["expr_latex"], pca["final_expr"]]).is_correct
    assert not _grade_bundle(b_ca, [pca["final_expr"], pca["final_expr"]]).is_correct

    bad_add = f"{pca['step1']}\n(a + b)({pca['p']}m + {pca['q']})"
    assert not _grade_bundle(b_ca, bad_add).is_correct
    assert (
        evaluate_trap_diagnostics(
            b_ca.trap_diagnostics_spec,
            task_id=b_ca.task_id,
            raw_input=bad_add,
            seed_parameters=pca,
            strict=True,
        )
        == _expected_trap_feedback(node_id, "false_sign_change_on_addition")
    )
    tested_traps.add("false_sign_change_on_addition")

    assert tested_traps == _all_spec_trap_ids(node_id)


def test_gr9_alg_008_dots_repeated_mcq_routing_and_all_traps() -> None:
    """gr9_alg_008: pure DOTS, HCF-first, repeated 4th power, SOTS exact MCQ routing, and all 3 traps."""
    node_id = "gr9_alg_008"
    tested_traps: set[str] = set()

    # 1. dots_pure_two_var + halved_coefficients_instead_of_sqrt
    b_pure = _find_bundle(node_id, "dots_pure_two_var")
    pp = b_pure.seed_parameters
    assert _grade_bundle(b_pure, pp["expected"]).is_correct
    assert _grade_bundle(
        b_pure, f"({pp['a']}a - {pp['b_term']})({pp['a']}a + {pp['b_term']})"
    ).is_correct
    assert not _grade_bundle(b_pure, pp["expr_latex"]).is_correct

    half_a = pp["a_sq"] / 2
    half_b = pp["b_sq"] / 2
    bad_halved = f"({half_a}a + {half_b}b)({half_a}a - {half_b}b)"
    assert not _grade_bundle(b_pure, bad_halved).is_correct
    assert (
        evaluate_trap_diagnostics(
            b_pure.trap_diagnostics_spec,
            task_id=b_pure.task_id,
            raw_input=bad_halved,
            seed_parameters=pp,
            strict=True,
        )
        == _expected_trap_feedback(node_id, "halved_coefficients_instead_of_sqrt")
    )
    tested_traps.add("halved_coefficients_instead_of_sqrt")

    # 2. dots_hcf_first_steps + forgot_hcf_or_incomplete_repeated_dots
    b_hcf = _find_bundle(node_id, "dots_hcf_first_steps")
    ph = b_hcf.seed_parameters
    assert _grade_bundle(b_hcf, [ph["step1"], ph["final_expr"]]).is_correct
    assert _grade_bundle(
        b_hcf, [ph["step1"], f"{ph['h']}(x - {ph['k']})(x + {ph['k']})"]
    ).is_correct
    # Reject unfactored prompt echo on Step 1 and Step 2 duplicate on Step 1
    assert not _grade_bundle(b_hcf, [ph["expr_latex"], ph["final_expr"]]).is_correct
    assert not _grade_bundle(b_hcf, [ph["final_expr"], ph["final_expr"]]).is_correct
    # Reject incomplete final step (stopping at HCF or leaving numerical HCF inside bracket)
    for incomplete_hcf in (
        f"{ph['step1']}\n{ph['step1']}",
        f"{ph['step1']}\n({ph['h']}x + {ph['h'] * ph['k']})(x - {ph['k']})",
    ):
        res_inc = _grade_bundle(b_hcf, incomplete_hcf)
        assert not res_inc.is_correct and res_inc.reason == "FORM_MISMATCH"
        assert (
            evaluate_trap_diagnostics(
                b_hcf.trap_diagnostics_spec,
                task_id=b_hcf.task_id,
                raw_input=incomplete_hcf,
                seed_parameters=ph,
                strict=True,
            )
            == _expected_trap_feedback(node_id, "forgot_hcf_or_incomplete_repeated_dots")
        )
    tested_traps.add("forgot_hcf_or_incomplete_repeated_dots")

    # 3. dots_repeated_fourth_power + forgot_hcf_or_incomplete_repeated_dots
    b_rep = _find_bundle(node_id, "dots_repeated_fourth_power")
    pr = b_rep.seed_parameters
    assert _grade_bundle(b_rep, [pr["step1"], pr["final_expr"]]).is_correct
    assert _grade_bundle(
        b_rep,
        [
            f"(x^2 - {pr['k_sq']})(x^2 + {pr['k_sq']})",
            f"(x - {pr['k']})(x + {pr['k']})(x^2 + {pr['k_sq']})",
        ],
    ).is_correct
    assert not _grade_bundle(b_rep, [pr["expr_latex"], pr["final_expr"]]).is_correct
    assert not _grade_bundle(b_rep, [pr["final_expr"], pr["final_expr"]]).is_correct
    incomplete_rep = f"{pr['step1']}\n{pr['step1']}"
    rep_inc_res = _grade_bundle(b_rep, incomplete_rep)
    assert not rep_inc_res.is_correct and rep_inc_res.reason == "FORM_MISMATCH"
    assert (
        evaluate_trap_diagnostics(
            b_rep.trap_diagnostics_spec,
            task_id=b_rep.task_id,
            raw_input=incomplete_rep,
            seed_parameters=pr,
            strict=True,
        )
        == _expected_trap_feedback(node_id, "forgot_hcf_or_incomplete_repeated_dots")
    )

    # 4. dots_sum_of_squares_trap_mcq (single_select_mcq exact string / option ID routing)
    b_sots = _find_bundle(node_id, "dots_sum_of_squares_trap_mcq")
    ps = b_sots.seed_parameters
    assert b_sots.ui_input_type == "single_select_mcq"
    assert _grade_bundle(b_sots, "Cannot be factorised over the real numbers").is_correct
    assert _grade_bundle(b_sots, b_sots.correct_option_id).is_correct
    wrong_choice = f"$(x + {ps['k']})(x - {ps['k']})$"
    assert not _grade_bundle(b_sots, wrong_choice).is_correct
    assert (
        evaluate_trap_diagnostics(
            b_sots.trap_diagnostics_spec,
            task_id=b_sots.task_id,
            raw_input=wrong_choice,
            seed_parameters=ps,
            strict=True,
        )
        == _expected_trap_feedback(node_id, "factored_sum_of_two_squares")
    )
    tested_traps.add("factored_sum_of_two_squares")

    assert tested_traps == _all_spec_trap_ids(node_id)


def test_gr9_alg_008_kp3_mcq_diversity_and_four_way_sub_variants() -> None:
    """gr9_alg_008 Level 3 rotates 4 balanced MCQ sub-variants with matching algebraic twins."""
    node = SimpleNamespace(id="gr9_alg_008")
    seen_variants: dict[str, int] = {}
    correct_labels: list[str] = []
    sots_correct_count = 0
    sots_distractor_count = 0
    sots_phrase = "Cannot be factorised over the real numbers"

    for seed in range(1, 41):
        bundle = generate_problem_for_node(node, cognitive_level=3, seed=seed, is_placement_mc=False)
        assert bundle.ui_input_type == "single_select_mcq"
        variant = bundle.seed_parameters["sub_variant"]
        seen_variants[variant] = seen_variants.get(variant, 0) + 1

        option_labels = {o.option_id: o.label_sa_latex for o in (bundle.mc_options or [])}
        assert bundle.correct_option_id in option_labels
        correct_lbl = option_labels[bundle.correct_option_id]
        correct_labels.append(correct_lbl)
        assert _grade_bundle(bundle, correct_lbl).is_correct
        assert _grade_bundle(bundle, bundle.correct_option_id).is_correct

        if variant == "sum_of_squares":
            assert correct_lbl == sots_phrase
            sots_correct_count += 1
        else:
            assert correct_lbl != sots_phrase
            assert sots_phrase in option_labels.values()
            sots_distractor_count += 1

        we = bundle.worked_example
        assert we is not None
        assert not validate_worked_example_faded_step(we, label=f"gr9_alg_008:KP3:s{seed}")
        if variant == "repeated_dots":
            assert "x^4 -" in we.example_prompt_sa_latex
            assert "(x^2 +" in we.faded_step_canonical_answer
        elif variant == "reversed_dots":
            assert "- x^2" in we.example_prompt_sa_latex
        elif variant == "standard_dots":
            assert "x^2 -" in we.example_prompt_sa_latex

    assert seen_variants == {
        "sum_of_squares": 10,
        "standard_dots": 10,
        "reversed_dots": 10,
        "repeated_dots": 10,
    }
    assert sots_correct_count == 10
    assert sots_distractor_count == 30
    assert len(set(correct_labels)) >= 10


def test_gr9_alg_009_trinomials_commutative_multiline_and_all_traps() -> None:
    """gr9_alg_009: monic (same/opposite signs), HCF-first, negative reordered, and all 2 traps."""
    node_id = "gr9_alg_009"
    tested_traps: set[str] = set()

    # 1. tri_monic_same_signs + wrong_sign_pair_for_c
    b_ss = _find_bundle(node_id, "tri_monic_same_signs")
    pss = b_ss.seed_parameters
    assert _grade_bundle(b_ss, pss["expected"]).is_correct
    assert _grade_bundle(b_ss, f"(x {pss['q_str']})(x {pss['p_str']})").is_correct
    echo_ss = _grade_bundle(b_ss, pss["expr_latex"])
    assert not echo_ss.is_correct and echo_ss.reason == "FORM_MISMATCH"

    opp_q = f"+ {-pss['q']}" if pss["q"] < 0 else f"- {pss['q']}"
    bad_c_sign = f"(x {pss['p_str']})(x {opp_q})"
    assert not _grade_bundle(b_ss, bad_c_sign).is_correct
    assert (
        evaluate_trap_diagnostics(
            b_ss.trap_diagnostics_spec,
            task_id=b_ss.task_id,
            raw_input=bad_c_sign,
            seed_parameters=pss,
            strict=True,
        )
        == _expected_trap_feedback(node_id, "wrong_sign_pair_for_c")
    )
    tested_traps.add("wrong_sign_pair_for_c")

    # 2. tri_monic_opposite_signs
    b_os = _find_bundle(node_id, "tri_monic_opposite_signs")
    pos = b_os.seed_parameters
    assert _grade_bundle(b_os, pos["expected"]).is_correct
    assert _grade_bundle(b_os, f"(x {pos['r2_str']})(x {pos['r1_str']})").is_correct
    assert not _grade_bundle(b_os, pos["expr_latex"]).is_correct
    opp_r2 = f"+ {-pos['r2']}" if pos["r2"] < 0 else f"- {pos['r2']}"
    bad_os_c = f"(x {pos['r1_str']})(x {opp_r2})"
    assert not _grade_bundle(b_os, bad_os_c).is_correct
    assert (
        evaluate_trap_diagnostics(
            b_os.trap_diagnostics_spec,
            task_id=b_os.task_id,
            raw_input=bad_os_c,
            seed_parameters=pos,
            strict=True,
        )
        == _expected_trap_feedback(node_id, "wrong_sign_pair_for_c")
    )

    # 3. tri_hcf_first_monic + dropped_extracted_hcf
    b_hm = _find_bundle(node_id, "tri_hcf_first_monic")
    phm = b_hm.seed_parameters
    assert _grade_bundle(b_hm, [phm["step1"], phm["final_expr"]]).is_correct
    assert _grade_bundle(
        b_hm, [phm["step1"], f"{phm['h']}(x {phm['q_str']})(x {phm['p_str']})"]
    ).is_correct
    assert not _grade_bundle(b_hm, [phm["expr_latex"], phm["final_expr"]]).is_correct
    assert not _grade_bundle(b_hm, [phm["final_expr"], phm["final_expr"]]).is_correct
    assert not _grade_bundle(b_hm, [phm["step1"], phm["step1"]]).is_correct
    # Partial HCF inside one bracket rejected
    assert not _grade_bundle(
        b_hm,
        [phm["step1"], f"({phm['h']}x + {phm['h'] * phm['p']})(x {phm['q_str']})"],
    ).is_correct

    dropped_hcf = f"{phm['step1']}\n(x {phm['p_str']})(x {phm['q_str']})"
    assert not _grade_bundle(b_hm, dropped_hcf).is_correct
    assert (
        evaluate_trap_diagnostics(
            b_hm.trap_diagnostics_spec,
            task_id=b_hm.task_id,
            raw_input=dropped_hcf,
            seed_parameters=phm,
            strict=True,
        )
        == _expected_trap_feedback(node_id, "dropped_extracted_hcf")
    )
    tested_traps.add("dropped_extracted_hcf")

    # 4. tri_neg_leading_reordered + dropped_extracted_hcf
    b_nr = _find_bundle(node_id, "tri_neg_leading_reordered")
    pnr = b_nr.seed_parameters
    assert _grade_bundle(b_nr, [pnr["step1"], pnr["final_expr"]]).is_correct
    assert _grade_bundle(
        b_nr, [pnr["step1"], f"-(x {pnr['q_str']})(x {pnr['p_str']})"]
    ).is_correct
    assert _grade_bundle(
        b_nr, [pnr["step1"], f"({-pnr['p']} - x)(x {pnr['q_str']})"]
    ).is_correct
    assert not _grade_bundle(b_nr, [pnr["expr_latex"], pnr["final_expr"]]).is_correct
    assert not _grade_bundle(b_nr, [pnr["final_expr"], pnr["final_expr"]]).is_correct
    assert not _grade_bundle(b_nr, [pnr["step1"], pnr["step1"]]).is_correct

    dropped_neg = f"{pnr['step1']}\n(x {pnr['p_str']})(x {pnr['q_str']})"
    assert not _grade_bundle(b_nr, dropped_neg).is_correct
    assert (
        evaluate_trap_diagnostics(
            b_nr.trap_diagnostics_spec,
            task_id=b_nr.task_id,
            raw_input=dropped_neg,
            seed_parameters=pnr,
            strict=True,
        )
        == _expected_trap_feedback(node_id, "dropped_extracted_hcf")
    )

    assert tested_traps == _all_spec_trap_ids(node_id)


@pytest.mark.asyncio
async def test_wave3d_live_practice_next_submit_and_example_rule10(
    async_client: AsyncClient,
    db_session: AsyncSession,
) -> None:
    """Verify live /v1/practice/example (Rule 10), /v1/practice/next, and /v1/practice/submit across Wave 3D."""
    learner_id = uuid.uuid4()
    db_session.add(Profile(id=learner_id, display_name="Thabo", enrolled_grade=9, total_xp=0))
    for nid in WAVE3D_NODE_IDS:
        db_session.add(
            LearnerNodeState(
                learner_id=learner_id,
                node_id=nid,
                status=NodeStatusEnum.UNLOCKED.value,
            )
        )
    await db_session.commit()

    # 1. Verify /v1/practice/example passes Rule 10 on all 4 Wave 3D nodes across KP 1..4
    for nid in WAVE3D_NODE_IDS:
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
                "response_time_ms": 4100,
                "event_id": str(uuid.uuid4()),
                "client_timestamp": datetime.now(UTC).isoformat(),
            },
        )
        assert resp.status_code == 200
        return resp.json()

    # 2. gr9_alg_006 live partial-HCF trap + commutative correct submission
    r_a6 = await async_client.get(
        "/v1/practice/next",
        params={"learner_id": str(learner_id), "node_id": "gr9_alg_006", "cognitive_level": 2, "seed": 1},
    )
    assert r_a6.status_code == 200
    pid_a6 = uuid.UUID(r_a6.json()["problem_instance_id"])
    s_a6 = await db_session.get(ActiveProblemSession, pid_a6)
    assert s_a6 is not None
    sp6 = s_a6.seed_parameters
    trap_a6 = await _submit(pid_a6, sp6["expr_latex"])
    assert trap_a6["evaluation_status"] == EvaluationStatusEnum.INCORRECT.value
    assert trap_a6["trap_diagnostic_triggered"] is True
    assert trap_a6["feedback_sa_latex"] == _expected_trap_feedback(
        "gr9_alg_006", "partial_hcf_left_inside_bracket"
    )
    ok_a6 = await _submit(pid_a6, sp6["expected"])
    assert ok_a6["evaluation_status"] == EvaluationStatusEnum.CORRECT.value

    # 3. gr9_alg_008 live SOTS MCQ trap + exact string correct submission
    r_a8 = await async_client.get(
        "/v1/practice/next",
        params={"learner_id": str(learner_id), "node_id": "gr9_alg_008", "cognitive_level": 3, "seed": 1},
    )
    assert r_a8.status_code == 200
    pid_a8 = uuid.UUID(r_a8.json()["problem_instance_id"])
    s_a8 = await db_session.get(ActiveProblemSession, pid_a8)
    assert s_a8 is not None
    sp8 = s_a8.seed_parameters
    trap_a8 = await _submit(pid_a8, f"$(x + {sp8['k']})(x - {sp8['k']})$")
    assert trap_a8["evaluation_status"] == EvaluationStatusEnum.INCORRECT.value
    assert trap_a8["trap_diagnostic_triggered"] is True
    assert trap_a8["feedback_sa_latex"] == _expected_trap_feedback(
        "gr9_alg_008", "factored_sum_of_two_squares"
    )
    ok_a8 = await _submit(pid_a8, "Cannot be factorised over the real numbers")
    assert ok_a8["evaluation_status"] == EvaluationStatusEnum.CORRECT.value

    # 4. gr9_alg_009 live multi-line dropped-HCF trap + commuted bracket correct submission
    r_a9 = await async_client.get(
        "/v1/practice/next",
        params={"learner_id": str(learner_id), "node_id": "gr9_alg_009", "cognitive_level": 2, "seed": 1},
    )
    assert r_a9.status_code == 200
    pid_a9 = uuid.UUID(r_a9.json()["problem_instance_id"])
    s_a9 = await db_session.get(ActiveProblemSession, pid_a9)
    assert s_a9 is not None
    sp9 = s_a9.seed_parameters
    trap_a9 = await _submit(pid_a9, f"{sp9['step1']}\n(x {sp9['p_str']})(x {sp9['q_str']})")
    assert trap_a9["evaluation_status"] == EvaluationStatusEnum.INCORRECT.value
    assert trap_a9["trap_diagnostic_triggered"] is True
    assert trap_a9["feedback_sa_latex"] == _expected_trap_feedback(
        "gr9_alg_009", "dropped_extracted_hcf"
    )
    ok_a9 = await _submit(
        pid_a9, f"{sp9['step1']}\n{sp9['h']}(x {sp9['q_str']})(x {sp9['p_str']})"
    )
    assert ok_a9["evaluation_status"] == EvaluationStatusEnum.CORRECT.value
