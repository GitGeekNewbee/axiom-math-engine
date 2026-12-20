"""Targeted unit & API tests for Wave 3B Patterns & Functions nodes (gr9_pat_001–003, gr9_fnc_001–002).

Covers for all 5 nodes:
- Graph wiring, lesson.md presence, prerequisites, exact FIRe edge weights, target_seconds_per_item, and locked mastery policies.
- Valid learner input variants:
  - gr9_pat_001: dynamic MCQ sequence diversity across 200 seeds, MCQ option ID vs label, linear/geometric/Fibonacci/increasing-diff integer inputs.
  - gr9_pat_002: multi_line_steps accepting both ``d = <val>`` / ``<val>``, ``c = <val>`` / ``<val>``, ``T_n = <expr>`` / ``<expr>``, swapped equations, and ``n = <val>`` / ``<val>``.
  - gr9_pat_003: SymPy grading of ``a * r^(n - 1)`` and ``t1 * (1/r_den)^(n - 1)`` (with optional ``T_n = ``, ``\cdot``, ``\dfrac``), strict AST echo rejection (unreduced ratio fractions, unsimplified echoes).
  - gr9_fnc_001: clean omission of coefficient ``1`` when ``a == 1`` in ``fnc_eval_quadratic_neg_input`` solution steps, multi-line inverse steps, and negative input evaluation.
  - gr9_fnc_002: accepting both ``y = <expr>`` and bare ``<expr>`` across all 3 table-to-rule tasks, plus rejecting unsimplified echoes.
- Every declared ``trap_id`` in each node's ``spec.json`` (verifying exact spec feedback and zero false triggers on canonical answers).
- End-to-end ``/v1/practice/next`` + ``/v1/practice/submit`` grading and live trap diagnostic feedback.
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
from app.generators.base import GeneratedProblemBundle
from app.generators.grading import grade_submission
from app.generators.registry import generate_problem_for_node
from app.generators.spec_engine import (
    evaluate_trap_diagnostics,
    load_node_spec,
)

WAVE3B_NODE_IDS = (
    "gr9_pat_001",
    "gr9_pat_002",
    "gr9_pat_003",
    "gr9_fnc_001",
    "gr9_fnc_002",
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


def test_wave3b_nodes_graph_wiring_fire_weights_and_policies(
    caps_graph: ImmutableCAPSGraph,
) -> None:
    """Verify all 5 Wave 3B nodes are wired in curriculum_graph.json with exact FIRe edge weights and locked policies."""
    expected = {
        "gr9_pat_001": (
            MasteryPolicy("single_answer", 5, "hard_reset", 2),
            ("gr8_pfa_001",),
            {"gr8_pfa_001": 0.25},
            {"gr8_pfa_001": 1.0},
            35.0,
        ),
        "gr9_pat_002": (
            MasteryPolicy("guided_steps", 5, "hard_reset", 2),
            ("gr9_pat_001",),
            {"gr9_pat_001": 0.35},
            {"gr9_pat_001": 1.0},
            55.0,
        ),
        "gr9_pat_003": (
            MasteryPolicy("single_answer", 5, "hard_reset", 2),
            ("gr9_pat_002", "gr9_exp_001"),
            {"gr9_pat_002": 0.25, "gr9_exp_001": 0.2},
            {"gr9_pat_002": 1.0, "gr9_exp_001": 0.4},
            60.0,
        ),
        "gr9_fnc_001": (
            MasteryPolicy("guided_steps", 5, "hard_reset", 2),
            ("gr9_int_002", "gr9_pat_002"),
            {"gr9_int_002": 0.25, "gr9_pat_002": 0.2},
            {"gr9_int_002": 0.45, "gr9_pat_002": 0.5},
            45.0,
        ),
        "gr9_fnc_002": (
            MasteryPolicy("single_answer", 5, "hard_reset", 2),
            ("gr9_fnc_001", "gr9_pat_002"),
            {"gr9_fnc_001": 0.35, "gr9_pat_002": 0.3},
            {"gr9_fnc_001": 1.0, "gr9_pat_002": 0.5},
            55.0,
        ),
    }

    assert caps_graph.blueprint_node_count >= 25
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


def test_gr9_pat_001_dynamic_mcq_diversity_variants_and_all_traps() -> None:
    """gr9_pat_001: dynamic MCQ sequences across 200 seeds, echo rejection, and all 2 trap_ids."""
    node_id = "gr9_pat_001"
    tested_traps: set[str] = set()

    # 1. Dynamic MCQ sequence diversity across 200 seeds
    node = SimpleNamespace(id=node_id)
    mcq_seqs: set[str] = set()
    mcq_types: set[str] = set()
    for kp in (1, 2, 3, 4):
        for seed in range(1, 51):
            b = generate_problem_for_node(node, cognitive_level=kp, seed=seed, is_placement_mc=False)
            if b.task_id == "pat_classify_sequence_mcq":
                mcq_seqs.add(str(b.seed_parameters["seq_str"]))
                mcq_types.add(str(b.seed_parameters["seq_type"]))
                assert len(b.mc_options) == 4
    assert len(mcq_seqs) >= 25, f"Expected high MCQ sequence diversity, got {len(mcq_seqs)}"
    assert mcq_types == {"Constant difference", "Constant ratio", "Neither"}

    # Verify MCQ grading by option ID and exact text label
    b_mcq = _find_bundle(node_id, "pat_classify_sequence_mcq")
    assert _grade_bundle(b_mcq, b_mcq.correct_option_id).is_correct
    assert _grade_bundle(b_mcq, b_mcq.canonical_expr_strings[0]).is_correct
    wrong_opt = next(o.option_id for o in b_mcq.mc_options if o.option_id != b_mcq.correct_option_id)
    assert not _grade_bundle(b_mcq, wrong_opt).is_correct

    # 2. pat_extend_linear + trap: subtracted_backwards_t1_minus_t2
    b_lin = _find_bundle(node_id, "pat_extend_linear")
    pl = b_lin.seed_parameters
    assert _grade_bundle(b_lin, str(pl["t5"])).is_correct
    assert _grade_bundle(b_lin, f"T_5 = {pl['t5']}").is_correct
    # Reject unsimplified arithmetic echo
    echo_lin = _grade_bundle(b_lin, f"{pl['t4']} + ({pl['d']})")
    assert not echo_lin.is_correct and echo_lin.reason == "FORM_MISMATCH"
    # Trigger trap
    bad_back = str(pl["t4"] - pl["d"])
    assert not _grade_bundle(b_lin, bad_back).is_correct
    assert (
        evaluate_trap_diagnostics(
            b_lin.trap_diagnostics_spec,
            task_id=b_lin.task_id,
            raw_input=bad_back,
            seed_parameters=pl,
            strict=True,
        )
        == _expected_trap_feedback(node_id, "subtracted_backwards_t1_minus_t2")
    )
    tested_traps.add("subtracted_backwards_t1_minus_t2")

    # 3. pat_extend_geometric, pat_extend_fibonacci_style, pat_extend_increasing_difference
    # + trap: treated_nonlinear_as_linear
    for tid in ("pat_extend_geometric", "pat_extend_fibonacci_style", "pat_extend_increasing_difference"):
        b_nl = _find_bundle(node_id, tid)
        pnl = b_nl.seed_parameters
        assert _grade_bundle(b_nl, b_nl.canonical_expr_strings[0]).is_correct
        assert (
            evaluate_trap_diagnostics(
                b_nl.trap_diagnostics_spec,
                task_id=b_nl.task_id,
                raw_input=b_nl.canonical_expr_strings[0],
                seed_parameters=pnl,
                strict=True,
            )
            is None
        )
        trap_val = str(pnl["t4"] + (pnl["t2"] - pnl["t1"]))
        assert not _grade_bundle(b_nl, trap_val).is_correct
        assert (
            evaluate_trap_diagnostics(
                b_nl.trap_diagnostics_spec,
                task_id=b_nl.task_id,
                raw_input=trap_val,
                seed_parameters=pnl,
                strict=True,
            )
            == _expected_trap_feedback(node_id, "treated_nonlinear_as_linear")
        )
    tested_traps.add("treated_nonlinear_as_linear")

    assert tested_traps == _all_spec_trap_ids(node_id)


def test_gr9_pat_002_multiline_flexible_forms_and_all_traps() -> None:
    """gr9_pat_002: multi_line_steps accepts d=/bare, c=/bare, T_n=/bare; all 2 trap_ids trigger."""
    node_id = "gr9_pat_002"
    tested_traps: set[str] = set()

    # 1 & 2. lin_pat_find_tn_positive_d and lin_pat_find_tn_negative_values
    for tid in ("lin_pat_find_tn_positive_d", "lin_pat_find_tn_negative_values"):
        b_tn = _find_bundle(node_id, tid)
        p = b_tn.seed_parameters
        d, c, rule_rhs, t1 = p["d"], p["c"], p["rule_rhs"], p["t1"]
        for valid_steps in (
            f"d = {d}\nc = {c}\n{rule_rhs}",
            f"{d}\n{c}\n{rule_rhs}",
            f"d = {d}\nc = {c}\nT_n = {rule_rhs}",
            f"{d}\n{c}\nT_{{n}} = {rule_rhs}",
            f"{d} = d\n{c} = c\nTn = {rule_rhs}",
            json.dumps([f"d = {d}", str(c), f"T_n = {rule_rhs}"]),
        ):
            res = _grade_bundle(b_tn, valid_steps)
            assert res.is_correct, f"Expected valid {tid} input {valid_steps!r} to pass: {res.detail_message}"
        # Reject skipped steps
        assert not _grade_bundle(b_tn, rule_rhs).is_correct
        # Canonical never triggers trap
        assert (
            evaluate_trap_diagnostics(
                b_tn.trap_diagnostics_spec,
                task_id=b_tn.task_id,
                raw_input="\n".join(b_tn.canonical_expr_strings),
                seed_parameters=p,
                strict=True,
            )
            is None
        )
        # Trap: used_t1_as_constant_c
        bad_c_sub = f"d = {d}\nc = {t1}\n{d}n + {t1}"
        assert not _grade_bundle(b_tn, bad_c_sub).is_correct
        assert (
            evaluate_trap_diagnostics(
                b_tn.trap_diagnostics_spec,
                task_id=b_tn.task_id,
                raw_input=bad_c_sub,
                seed_parameters=p,
                strict=True,
            )
            == _expected_trap_feedback(node_id, "used_t1_as_constant_c")
        )
    tested_traps.add("used_t1_as_constant_c")

    # 3. lin_pat_evaluate_high_term + trap branch 2 of confused_term_value_and_position_n
    b_eval = _find_bundle(node_id, "lin_pat_evaluate_high_term")
    pe = b_eval.seed_parameters
    assert _grade_bundle(b_eval, str(pe["tk"])).is_correct
    assert not _grade_bundle(b_eval, f"{pe['d']} * {pe['k']} + ({pe['c']})").is_correct
    bad_pos_val = str((pe["k"] - pe["c"]) // pe["d"])
    assert not _grade_bundle(b_eval, bad_pos_val).is_correct
    assert (
        evaluate_trap_diagnostics(
            b_eval.trap_diagnostics_spec,
            task_id=b_eval.task_id,
            raw_input=bad_pos_val,
            seed_parameters=pe,
            strict=True,
        )
        == _expected_trap_feedback(node_id, "confused_term_value_and_position_n")
    )

    # 4. lin_pat_solve_for_n + trap branch 1 of confused_term_value_and_position_n
    b_sol = _find_bundle(node_id, "lin_pat_solve_for_n")
    ps = b_sol.seed_parameters
    for valid_sol in (
        f"{ps['tk']} = {ps['rule_rhs']}\n{ps['d']}n = {ps['dn_rhs']}\nn = {ps['k_pos']}",
        f"{ps['rule_rhs']} = {ps['tk']}\n{ps['dn_rhs']} = {ps['d']}n\n{ps['k_pos']}",
    ):
        assert _grade_bundle(b_sol, valid_sol).is_correct
    bad_sub_n = f"{ps['tk']} = {ps['rule_rhs']}\n{ps['d']}n = {ps['dn_rhs']}\nn = {ps['d'] * ps['tk'] + ps['c']}"
    assert not _grade_bundle(b_sol, bad_sub_n).is_correct
    assert (
        evaluate_trap_diagnostics(
            b_sol.trap_diagnostics_spec,
            task_id=b_sol.task_id,
            raw_input=bad_sub_n,
            seed_parameters=ps,
            strict=True,
        )
        == _expected_trap_feedback(node_id, "confused_term_value_and_position_n")
    )
    tested_traps.add("confused_term_value_and_position_n")

    assert tested_traps == _all_spec_trap_ids(node_id)


def test_gr9_pat_003_geom_sympy_strict_echo_rejection_and_all_traps() -> None:
    """gr9_pat_003: SymPy grading of a*r^(n-1) & t1*(1/r_den)^(n-1), strict AST echo rejection, and all 2 trap_ids."""
    node_id = "gr9_pat_003"
    tested_traps: set[str] = set()

    # 1. geom_find_general_rule (test both a != r and a == r for SymPy simplification equivalence!)
    b_geom = _find_bundle(node_id, "geom_find_general_rule")
    pg = b_geom.seed_parameters
    a, r, t2 = pg["a"], pg["r"], pg["t2"]
    for valid in (
        f"{a} * {r}^(n - 1)",
        rf"{a} \cdot {r}^{{n - 1}}",
        f"T_n = {a} * {r}^(n - 1)",
        f"T_{{n}} = {a} * {r}^(n - 1)",
        f"{r}^(n - 1) * {a}",
    ):
        res = _grade_bundle(b_geom, valid)
        assert res.is_correct, f"Expected valid geometric rule {valid!r} to pass: {res.detail_message}"
    # Strict AST echo rejections
    for echo in (
        f"{a} * ({t2}/{a})^(n - 1)",
        f"{a} * {r}^(n - 1) + 0",
        f"1 * {a} * {r}^(n - 1)",
        f"{a} * {r}^n / {r}",
    ):
        res = _grade_bundle(b_geom, echo)
        assert not res.is_correct, f"Expected unsimplified echo {echo!r} to be rejected"
        assert res.reason == "FORM_MISMATCH"
    # Traps: multiplied_a_and_r_bases & used_exponent_n_instead_of_n_minus_1
    for trap_in, trap_id in (
        (f"{a * r}^(n - 1)", "multiplied_a_and_r_bases"),
        (f"T_n = {a * r}^(n - 1)", "multiplied_a_and_r_bases"),
        (f"{a} * {r}^n", "used_exponent_n_instead_of_n_minus_1"),
        (f"T_n = {a} * {r}^n", "used_exponent_n_instead_of_n_minus_1"),
    ):
        assert not _grade_bundle(b_geom, trap_in).is_correct
        assert (
            evaluate_trap_diagnostics(
                b_geom.trap_diagnostics_spec,
                task_id=b_geom.task_id,
                raw_input=trap_in,
                seed_parameters=pg,
                strict=True,
            )
            == _expected_trap_feedback(node_id, trap_id)
        )
        tested_traps.add(trap_id)

    # Also test a == r case (e.g. a=2, r=2) where SymPy simplifies 4^(n-1) -> 2^(2n-2) and 2*2^n -> 2^(n+1)
    b_same = _find_bundle(
        node_id,
        "geom_find_general_rule",
        predicate=lambda b: b.seed_parameters.get("a") == b.seed_parameters.get("r"),
    )
    psame = b_same.seed_parameters
    assert (
        evaluate_trap_diagnostics(
            b_same.trap_diagnostics_spec,
            task_id=b_same.task_id,
            raw_input=f"{psame['a'] * psame['r']}^(n - 1)",
            seed_parameters=psame,
            strict=True,
        )
        == _expected_trap_feedback(node_id, "multiplied_a_and_r_bases")
    )
    assert (
        evaluate_trap_diagnostics(
            b_same.trap_diagnostics_spec,
            task_id=b_same.task_id,
            raw_input=f"{psame['a']} * {psame['r']}^n",
            seed_parameters=psame,
            strict=True,
        )
        == _expected_trap_feedback(node_id, "used_exponent_n_instead_of_n_minus_1")
    )

    # 2. geom_evaluate_term_tk
    b_tk = _find_bundle(node_id, "geom_evaluate_term_tk")
    ptk = b_tk.seed_parameters
    assert _grade_bundle(b_tk, str(ptk["tk"])).is_correct
    assert not _grade_bundle(b_tk, f"{ptk['a']} * {ptk['r']}^{ptk['k_minus_1']}").is_correct
    assert (
        evaluate_trap_diagnostics(
            b_tk.trap_diagnostics_spec,
            task_id=b_tk.task_id,
            raw_input=str((ptk["a"] * ptk["r"]) ** (ptk["k"] - 1)),
            seed_parameters=ptk,
            strict=True,
        )
        == _expected_trap_feedback(node_id, "multiplied_a_and_r_bases")
    )
    assert (
        evaluate_trap_diagnostics(
            b_tk.trap_diagnostics_spec,
            task_id=b_tk.task_id,
            raw_input=str(ptk["a"] * (ptk["r"] ** ptk["k"])),
            seed_parameters=ptk,
            strict=True,
        )
        == _expected_trap_feedback(node_id, "used_exponent_n_instead_of_n_minus_1")
    )

    # 3. figure_table_find_rule, figure_table_find_figure_number, shifted_square_find_rule
    b_fig = _find_bundle(node_id, "figure_table_find_rule")
    assert _grade_bundle(b_fig, b_fig.canonical_expr_strings[0]).is_correct
    assert _grade_bundle(b_fig, f"T_n = {b_fig.canonical_expr_strings[0]}").is_correct
    assert not _grade_bundle(
        b_fig, f"{b_fig.seed_parameters['d']}(n - 1) + {b_fig.seed_parameters['t1']}"
    ).is_correct

    b_fn = _find_bundle(node_id, "figure_table_find_figure_number")
    assert _grade_bundle(b_fn, str(b_fn.seed_parameters["n_ans"])).is_correct

    b_sq = _find_bundle(node_id, "shifted_square_find_rule")
    assert _grade_bundle(b_sq, b_sq.canonical_expr_strings[0]).is_correct
    assert _grade_bundle(b_sq, f"T_n = {b_sq.canonical_expr_strings[0]}").is_correct

    # 4. geom_unit_fraction_general_term + strict echo rejection + trap 2
    b_uf = _find_bundle(node_id, "geom_unit_fraction_general_term")
    puf = b_uf.seed_parameters
    t1, t2_uf, r_den = puf["t1"], puf["t2"], puf["r_den"]
    for valid in (
        f"{t1} * (1/{r_den})^(n - 1)",
        rf"{t1} \cdot \left(\dfrac{{1}}{{{r_den}}}\right)^{{n - 1}}",
        f"T_n = {t1} * (1/{r_den})^(n - 1)",
    ):
        res = _grade_bundle(b_uf, valid)
        assert res.is_correct, f"Expected unit-fraction rule {valid!r} to pass: {res.detail_message}"
    # Reject unreduced fraction echo t1 * (t2/t1)^(n - 1)
    echo_uf = _grade_bundle(b_uf, f"{t1} * ({t2_uf}/{t1})^(n - 1)")
    assert not echo_uf.is_correct and echo_uf.reason == "FORM_MISMATCH"
    # Trigger trap: used_exponent_n_instead_of_n_minus_1
    bad_uf_exp = f"{t1} * (1/{r_den})^n"
    assert not _grade_bundle(b_uf, bad_uf_exp).is_correct
    assert (
        evaluate_trap_diagnostics(
            b_uf.trap_diagnostics_spec,
            task_id=b_uf.task_id,
            raw_input=bad_uf_exp,
            seed_parameters=puf,
            strict=True,
        )
        == _expected_trap_feedback(node_id, "used_exponent_n_instead_of_n_minus_1")
    )

    assert tested_traps == _all_spec_trap_ids(node_id)


def test_gr9_fnc_001_unit_coeff_omission_variants_and_all_traps() -> None:
    """gr9_fnc_001: omits coeff 1 when a==1 in quadratic steps, inverse multi-line steps, and all 2 trap_ids."""
    node_id = "gr9_fnc_001"
    tested_traps: set[str] = set()

    # 1. fnc_eval_linear_neg_input
    b_lin = _find_bundle(node_id, "fnc_eval_linear_neg_input")
    pl = b_lin.seed_parameters
    assert _grade_bundle(b_lin, str(pl["y_out"])).is_correct
    assert _grade_bundle(b_lin, f"y = {pl['y_out']}").is_correct
    assert not _grade_bundle(b_lin, f"{pl['m']}*({pl['x_in']}) + ({pl['c']})").is_correct

    # 2. fnc_find_input_inverse_steps + trap: substituted_output_as_input
    b_inv = _find_bundle(node_id, "fnc_find_input_inverse_steps")
    pi = b_inv.seed_parameters
    for valid_inv in (
        f"{pi['y_val']} = {pi['rule_rhs']}\n{pi['m']}x = {pi['mx_val']}\nx = {pi['x_sol']}",
        f"{pi['rule_rhs']} = {pi['y_val']}\n{pi['mx_val']} = {pi['m']}x\n{pi['x_sol']}",
    ):
        assert _grade_bundle(b_inv, valid_inv).is_correct
    bad_inv = f"{pi['y_val']} = {pi['rule_rhs']}\n{pi['m']}x = {pi['mx_val']}\nx = {pi['m'] * pi['y_val'] + pi['c']}"
    assert not _grade_bundle(b_inv, bad_inv).is_correct
    assert (
        evaluate_trap_diagnostics(
            b_inv.trap_diagnostics_spec,
            task_id=b_inv.task_id,
            raw_input=bad_inv,
            seed_parameters=pi,
            strict=True,
        )
        == _expected_trap_feedback(node_id, "substituted_output_as_input")
    )
    tested_traps.add("substituted_output_as_input")

    # 3a. fnc_eval_quadratic_neg_input with a == 1 (MUST cleanly omit coefficient 1!)
    b_q1 = _find_bundle(
        node_id,
        "fnc_eval_quadratic_neg_input",
        predicate=lambda b: b.seed_parameters.get("a") == 1,
    )
    pq1 = b_q1.seed_parameters
    assert b_q1.solution_steps_sa_latex is not None
    joined_steps = "\n".join(b_q1.solution_steps_sa_latex)
    assert "1(" not in joined_steps, f"Coefficient 1 must be omitted when a==1: {joined_steps}"
    assert f"({pq1['x_in']})^2" in joined_steps
    assert _grade_bundle(b_q1, str(pq1["y_out"])).is_correct

    # 3b. fnc_eval_quadratic_neg_input with a > 1 + trap: dropped_brackets_on_negative_square
    b_q2 = _find_bundle(
        node_id,
        "fnc_eval_quadratic_neg_input",
        predicate=lambda b: b.seed_parameters.get("a", 1) > 1,
    )
    pq2 = b_q2.seed_parameters
    assert _grade_bundle(b_q2, str(pq2["y_out"])).is_correct
    bad_sq = str(-pq2["a"] * pq2["x_sq"] + pq2["c"])
    assert not _grade_bundle(b_q2, bad_sq).is_correct
    assert (
        evaluate_trap_diagnostics(
            b_q2.trap_diagnostics_spec,
            task_id=b_q2.task_id,
            raw_input=bad_sq,
            seed_parameters=pq2,
            strict=True,
        )
        == _expected_trap_feedback(node_id, "dropped_brackets_on_negative_square")
    )
    tested_traps.add("dropped_brackets_on_negative_square")

    assert tested_traps == _all_spec_trap_ids(node_id)


def test_gr9_fnc_002_accepts_y_equals_or_bare_and_all_traps() -> None:
    """gr9_fnc_002: accepts y = <expr> and bare <expr> on all 3 tasks, and triggers all 2 trap_ids."""
    node_id = "gr9_fnc_002"
    tested_traps: set[str] = set()

    # 1 & 2. Linear table tasks + trap: dropped_constant_c_in_rule
    for tid in ("fnc_rule_from_positive_table", "fnc_rule_from_negative_table"):
        b_lin = _find_bundle(node_id, tid)
        p = b_lin.seed_parameters
        rule_rhs = p["rule_rhs"]
        for valid in (rule_rhs, f"y = {rule_rhs}", f"{rule_rhs} = y"):
            res = _grade_bundle(b_lin, valid)
            assert res.is_correct, f"Expected {valid!r} to pass on {tid}: {res.detail_message}"
        # Reject unexpanded echo
        assert not _grade_bundle(b_lin, f"{p['m']}(x - 1) + {p['y1']}").is_correct
        # Trigger dropped_constant_c_in_rule with both bare and 'y = ' forms
        for bad_no_c in (f"{p['m']}x", f"y = {p['m']}x"):
            assert not _grade_bundle(b_lin, bad_no_c).is_correct
            assert (
                evaluate_trap_diagnostics(
                    b_lin.trap_diagnostics_spec,
                    task_id=b_lin.task_id,
                    raw_input=bad_no_c,
                    seed_parameters=p,
                    strict=True,
                )
                == _expected_trap_feedback(node_id, "dropped_constant_c_in_rule")
            )
    tested_traps.add("dropped_constant_c_in_rule")

    # 3. fnc_rule_from_quadratic_table + trap: forced_linear_rule_on_quadratic_table
    b_quad = _find_bundle(node_id, "fnc_rule_from_quadratic_table")
    pq = b_quad.seed_parameters
    q_rhs = pq["rule_rhs"]
    for valid in (q_rhs, f"y = {q_rhs}", f"{q_rhs} = y"):
        res = _grade_bundle(b_quad, valid)
        assert res.is_correct, f"Expected {valid!r} to pass on quadratic table: {res.detail_message}"
    # Canonical never triggers forced_linear_rule_on_quadratic_table
    assert (
        evaluate_trap_diagnostics(
            b_quad.trap_diagnostics_spec,
            task_id=b_quad.task_id,
            raw_input=q_rhs,
            seed_parameters=pq,
            strict=True,
        )
        is None
    )
    # Trigger forced_linear_rule_on_quadratic_table with both bare and 'y = ' linear rules
    for bad_lin in ("3x + 1", "y = 3x - 2", "2x"):
        assert not _grade_bundle(b_quad, bad_lin).is_correct
        assert (
            evaluate_trap_diagnostics(
                b_quad.trap_diagnostics_spec,
                task_id=b_quad.task_id,
                raw_input=bad_lin,
                seed_parameters=pq,
                strict=True,
            )
            == _expected_trap_feedback(node_id, "forced_linear_rule_on_quadratic_table")
        )
    tested_traps.add("forced_linear_rule_on_quadratic_table")

    assert tested_traps == _all_spec_trap_ids(node_id)


@pytest.mark.asyncio
async def test_wave3b_live_practice_submit_and_trap_feedback(
    async_client: AsyncClient,
    db_session: AsyncSession,
) -> None:
    """Verify live /v1/practice/next + /v1/practice/submit across Wave 3B nodes."""
    learner_id = uuid.uuid4()
    db_session.add(Profile(id=learner_id, display_name="Thabo", enrolled_grade=9, total_xp=0))
    for nid in ("gr9_pat_002", "gr9_pat_003", "gr9_fnc_002"):
        db_session.add(
            LearnerNodeState(
                learner_id=learner_id,
                node_id=nid,
                status=NodeStatusEnum.UNLOCKED.value,
            )
        )
    await db_session.commit()

    async def _submit(pid: uuid.UUID, raw_input: str) -> dict:
        resp = await async_client.post(
            "/v1/practice/submit",
            json={
                "learner_id": str(learner_id),
                "problem_instance_id": str(pid),
                "raw_input": raw_input,
                "response_time_ms": 2500,
                "event_id": str(uuid.uuid4()),
                "client_timestamp": datetime.now(UTC).isoformat(),
            },
        )
        assert resp.status_code == 200
        return resp.json()

    # 1. gr9_pat_002: multi-line flexible submission + used_t1_as_constant_c live trap
    r_p2 = await async_client.get(
        "/v1/practice/next",
        params={"learner_id": str(learner_id), "node_id": "gr9_pat_002", "cognitive_level": 1, "seed": 1},
    )
    assert r_p2.status_code == 200
    pid_p2 = uuid.UUID(r_p2.json()["problem_instance_id"])
    s_p2 = await db_session.get(ActiveProblemSession, pid_p2)
    assert s_p2 is not None
    sp2 = s_p2.seed_parameters

    trap_p2 = await _submit(pid_p2, f"d = {sp2['d']}\nc = {sp2['t1']}\n{sp2['d']}n + {sp2['t1']}")
    assert trap_p2["evaluation_status"] == EvaluationStatusEnum.INCORRECT.value
    assert trap_p2["trap_diagnostic_triggered"] is True
    assert trap_p2["feedback_sa_latex"] == _expected_trap_feedback("gr9_pat_002", "used_t1_as_constant_c")

    ok_p2 = await _submit(pid_p2, f"{sp2['d']}\n{sp2['c']}\nT_n = {sp2['rule_rhs']}")
    assert ok_p2["evaluation_status"] == EvaluationStatusEnum.CORRECT.value

    # 2. gr9_pat_003: geom_find_general_rule live trap + valid T_n = a * r^(n-1)
    r_p3 = await async_client.get(
        "/v1/practice/next",
        params={"learner_id": str(learner_id), "node_id": "gr9_pat_003", "cognitive_level": 1, "seed": 1},
    )
    assert r_p3.status_code == 200
    pid_p3 = uuid.UUID(r_p3.json()["problem_instance_id"])
    s_p3 = await db_session.get(ActiveProblemSession, pid_p3)
    assert s_p3 is not None
    sp3 = s_p3.seed_parameters
    assert sp3["task_id"] == "geom_find_general_rule"

    trap_p3 = await _submit(pid_p3, f"{sp3['a'] * sp3['r']}^(n - 1)")
    assert trap_p3["evaluation_status"] == EvaluationStatusEnum.INCORRECT.value
    assert trap_p3["trap_diagnostic_triggered"] is True
    assert trap_p3["feedback_sa_latex"] == _expected_trap_feedback("gr9_pat_003", "multiplied_a_and_r_bases")

    ok_p3 = await _submit(pid_p3, f"T_n = {sp3['a']} * {sp3['r']}^(n - 1)")
    assert ok_p3["evaluation_status"] == EvaluationStatusEnum.CORRECT.value

    # 3. gr9_fnc_002: quadratic table live trap + valid 'y = x^2 +/- c'
    r_f2 = await async_client.get(
        "/v1/practice/next",
        params={"learner_id": str(learner_id), "node_id": "gr9_fnc_002", "cognitive_level": 3, "seed": 1},
    )
    assert r_f2.status_code == 200
    pid_f2 = uuid.UUID(r_f2.json()["problem_instance_id"])
    s_f2 = await db_session.get(ActiveProblemSession, pid_f2)
    assert s_f2 is not None
    sf2 = s_f2.seed_parameters

    trap_f2 = await _submit(pid_f2, "y = 3x + 1")
    assert trap_f2["evaluation_status"] == EvaluationStatusEnum.INCORRECT.value
    assert trap_f2["trap_diagnostic_triggered"] is True
    assert trap_f2["feedback_sa_latex"] == _expected_trap_feedback(
        "gr9_fnc_002", "forced_linear_rule_on_quadratic_table"
    )

    ok_f2 = await _submit(pid_f2, f"y = {sf2['rule_rhs']}")
    assert ok_f2["evaluation_status"] == EvaluationStatusEnum.CORRECT.value


def test_gr9_fnc_001_step1_accepts_first_inverse_operation_line() -> None:
    """Regression: fnc_find_input_inverse_steps Step 1 accepts valid first inverse-operation equations."""
    # Exact regression case: y = 2x + 4 with y = 18 -> ['2x = 18 - 4', '2x = 14', 'x = 7']
    res = grade_submission(
        raw_input=["2x = 18 - 4", "2x = 14", "x = 7"],
        target_answers=["18 = 2x + 4", "2x = 14", "x = 7"],
        grading_mode="symbolic_exact",
        ui_input_type="multi_line_steps",
        task_id="fnc_find_input_inverse_steps",
        seed_parameters={"m": 2, "c": 4, "y_val": 18, "mx_val": 14, "x_sol": 7},
    )
    assert res.is_correct, f"Expected first inverse-operation line to pass: {res.detail_message}"

    # Swapped sides and negative-c addition form also pass
    res_swapped = grade_submission(
        raw_input="18 - 4 = 2x\n14 = 2x\n7",
        target_answers=["18 = 2x + 4", "2x = 14", "x = 7"],
        grading_mode="symbolic_exact",
        ui_input_type="multi_line_steps",
        task_id="fnc_find_input_inverse_steps",
        seed_parameters={"m": 2, "c": 4, "y_val": 18, "mx_val": 14, "x_sol": 7},
    )
    assert res_swapped.is_correct, res_swapped.detail_message

    res_neg_c = grade_submission(
        raw_input=["3x = 16 + 5", "3x = 21", "x = 7"],
        target_answers=["16 = 3x - 5", "3x = 21", "x = 7"],
        grading_mode="symbolic_exact",
        ui_input_type="multi_line_steps",
        task_id="fnc_find_input_inverse_steps",
        seed_parameters={"m": 3, "c": -5, "y_val": 16, "mx_val": 21, "x_sol": 7},
    )
    assert res_neg_c.is_correct, res_neg_c.detail_message

    # Reject wrong inverse sign and already-simplified Step 2 duplicate on Step 1
    assert not grade_submission(
        raw_input=["2x = 18 + 4", "2x = 14", "x = 7"],
        target_answers=["18 = 2x + 4", "2x = 14", "x = 7"],
        grading_mode="symbolic_exact",
        ui_input_type="multi_line_steps",
        task_id="fnc_find_input_inverse_steps",
        seed_parameters={"m": 2, "c": 4, "y_val": 18, "mx_val": 14, "x_sol": 7},
    ).is_correct
    assert not grade_submission(
        raw_input=["2x = 14", "2x = 14", "x = 7"],
        target_answers=["18 = 2x + 4", "2x = 14", "x = 7"],
        grading_mode="symbolic_exact",
        ui_input_type="multi_line_steps",
        task_id="fnc_find_input_inverse_steps",
        seed_parameters={"m": 2, "c": 4, "y_val": 18, "mx_val": 14, "x_sol": 7},
    ).is_correct

    # Also verify against live generated bundles for both c > 0 and c < 0
    for want_pos_c in (True, False):
        b = _find_bundle(
            "gr9_fnc_001",
            "fnc_find_input_inverse_steps",
            predicate=lambda b, pos=want_pos_c: (b.seed_parameters["c"] > 0) == pos,
        )
        p = b.seed_parameters
        inv_rhs = f"{p['y_val']} - {p['c']}" if p["c"] > 0 else f"{p['y_val']} + {-p['c']}"
        live_res = _grade_bundle(b, [f"{p['m']}x = {inv_rhs}", f"{p['m']}x = {p['mx_val']}", f"x = {p['x_sol']}"])
        assert live_res.is_correct, f"Expected live bundle inverse Step 1 to pass: {live_res.detail_message}"


@pytest.mark.asyncio
async def test_qa_swarm_429_daily_quota_automatic_model_fallback(capsys: pytest.CaptureFixture[str]) -> None:
    """Verify _call_gemini_structured falls back gemini-3.8-flash -> gemini-3.6-flash -> gemini-3.5-flash-lite on 429."""
    from pydantic import BaseModel
    import scripts.qa_swarm as qa_swarm

    class _DummyResp(BaseModel):
        ok: bool

    called_models: list[str] = []

    class _FakeModels:
        def generate_content(self, *, model: str, contents: str, config: object):
            _ = contents, config
            called_models.append(model)
            if model in ("gemini-3.8-flash", "gemini-3.6-flash"):
                raise RuntimeError(
                    "429 RESOURCE_EXHAUSTED: GenerateRequestsPerDayPerProjectPerModel-FreeTier "
                    "retryDelay: '3600s'"
                )
            return SimpleNamespace(text='{"ok": true}')

    fake_client = SimpleNamespace(models=_FakeModels())
    result = await qa_swarm._call_gemini_structured(
        fake_client,  # type: ignore[arg-type]
        system_instruction="test",
        user_prompt="test",
        response_schema=_DummyResp,
        model="gemini-3.8-flash",
        max_attempts=3,
    )
    assert isinstance(result, _DummyResp) and result.ok is True
    assert called_models == ["gemini-3.8-flash", "gemini-3.6-flash", "gemini-3.5-flash-lite"]
    out = capsys.readouterr().out
    assert "[FALLBACK] gemini-3.8-flash" in out and "switching to gemini-3.6-flash" in out
    assert "[FALLBACK] gemini-3.6-flash" in out and "switching to gemini-3.5-flash-lite" in out


def test_gr9_pat_001_worked_and_twin_examples_faded_step_consistency() -> None:
    """Regression: gr9_pat_001 worked_example & twin_example across KP 1..4 match their final modelled step."""
    from app.api.practice import _notebook_extras
    from verify_node import validate_worked_example_faded_step

    node = SimpleNamespace(id="gr9_pat_001")
    for kp in (1, 2, 3, 4):
        for seed in range(1, 51):
            bundle = generate_problem_for_node(
                node, cognitive_level=kp, seed=seed, is_placement_mc=False
            )
            twin = _notebook_extras(node, bundle, seed).get("twin_example")
            for kind, ex in (("worked_example", bundle.worked_example), ("twin_example", twin)):
                assert ex is not None, f"KP={kp} seed={seed} missing {kind}"
                errs = validate_worked_example_faded_step(ex, label=kind)
                assert not errs, f"KP={kp} seed={seed} {kind} failed guardrail: {errs}"

                is_classify = "classified" in ex.example_prompt_sa_latex.lower()
                if is_classify:
                    assert "Classification" in ex.faded_step_prompt_latex
                    assert ex.faded_step_canonical_answer in {
                        "Constant difference",
                        "Constant ratio",
                        "Neither",
                    }
                else:
                    assert "Classification" not in ex.faded_step_prompt_latex, (
                        f"KP={kp} seed={seed} {kind} leaked Classification on next-term prompt: "
                        f"{ex.example_prompt_sa_latex!r} -> {ex.faded_step_prompt_latex!r}"
                    )
                    last_step = ex.modelled_steps[-1].step_latex
                    assert last_step.startswith("$T_"), (
                        f"KP={kp} seed={seed} {kind} dropped final T_n setup equation: {last_step!r}"
                    )

    # Verify KP=1 seed=1 twin_example is a distinct, valid next-term example aligned with its final T_n step
    import sympy

    b1 = generate_problem_for_node(node, cognitive_level=1, seed=1, is_placement_mc=False)
    tw1 = _notebook_extras(node, b1, 1)["twin_example"]
    assert tw1 is not None
    assert tw1.example_prompt_sa_latex != b1.prompt_sa_latex
    assert "classified" not in tw1.example_prompt_sa_latex.lower()
    assert "next term" in tw1.example_prompt_sa_latex.lower()
    assert "Classification" not in tw1.faded_step_prompt_latex
    assert tw1.faded_step_canonical_answer not in b1.canonical_expr_strings

    last_step = tw1.modelled_steps[-1].step_latex
    assert last_step.startswith("$T_") and "=" in last_step
    step_lhs, step_rhs = last_step.strip("$").split("=", 1)
    assert tw1.faded_step_prompt_latex == f"${step_lhs.strip()} = \\square$"
    step_rhs_ascii = step_rhs.replace(r"\times", "*").replace(r"\cdot", "*")
    assert (
        sympy.simplify(
            sympy.sympify(step_rhs_ascii) - sympy.sympify(tw1.faded_step_canonical_answer)
        )
        == 0
    )
    assert validate_worked_example_faded_step(tw1, label="twin_example") == []


