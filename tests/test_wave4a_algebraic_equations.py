"""Targeted unit & API tests for Wave 4A Grade 9 Algebraic Equations (gr9_equ_001–005).

Covers for all 5 nodes:
- Compiled curriculum graph counts (>= 43 nodes, >= 84 edges, 0 cycles), exact prerequisite_ids,
  prerequisite_weights, fire_credit_weights, target_seconds_per_item, lesson.md, and MasteryPolicy.
- 200-seed generation smoke tests per node verifying zero crashes, zero worked-example collisions,
  strictly single '=' per line (with SA quadratic 'or' exemption), clean negative fractions,
  gr9_equ_001 a != b & KP1/KP2 worked-example alignment, gr9_equ_002/003 \\cancel{} board method,
  gr9_equ_003 no '(where x ≠ ...)' spoiler in prompts, gr9_equ_004 no 'smaller/larger root' wording,
  gr9_equ_005 full contextual sentences, zero 5-streak duplicate prompts, and high seed diversity.
- Equation & multi-part grading support across all 5 nodes:
  - gr9_equ_001 linear equation multi-line steps (3-line CAPS & condensed 2-line progressions).
  - gr9_equ_002 explicit \\frac{LCD}{1} clearing lines, condensed cleared lines, balancing steps.
  - gr9_equ_003 Line 1 restriction ('x != k', 'x ≠ k', 'Restriction: x ≠ k') + clearing & solving,
    extraneous-root MCQ, and restriction value input.
  - gr9_equ_004 multi_line_steps CAPS quadratic progression (std_zero, fact_zero with AST guard,
    zero-product 'or' line in any order, optional linear step, final roots in any order with
    'or' / ',' / ';', optional '∴', and repeated roots).
  - gr9_equ_005 3-stage multi_part_inputs (Part 1 equation, Part 2 multi-line solving steps,
    Part 3/4 contextual answers including full consecutive integer lists and sentences).
- Every declared trap_id in all 5 spec.json files (exact feedback + zero canonical false triggers).
- Live FastAPI /v1/practice/example (Rule 10), /v1/practice/next, and /v1/practice/submit flows.
"""

from __future__ import annotations

import json
import re
import uuid
from datetime import UTC, datetime
from pathlib import Path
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
from app.generators.spec_engine import (
    CURRICULUM_GRAPH_PATH,
    evaluate_trap_diagnostics,
    load_node_spec,
)
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from scripts.build_graph import detect_cycles
from scripts.lint_blueprint import has_forbidden_multiple_equals
from verify_node import validate_worked_example_faded_step

WAVE4A_NODE_IDS = (
    "gr9_equ_001",
    "gr9_equ_002",
    "gr9_equ_003",
    "gr9_equ_004",
    "gr9_equ_005",
)


def _find_bundle(
    node_id: str,
    task_id: str,
    *,
    predicate=None,
    kps: tuple[int, ...] = (1, 2, 3, 4),
    max_seed: int = 120,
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


def test_wave4a_graph_counts_cycles_and_exact_metadata(
    caps_graph: ImmutableCAPSGraph,
) -> None:
    """Assert forward-compatible graph counts (>= 43 nodes, >= 84 edges, 0 cycles) and exact Wave 4A metadata."""
    graph_json = json.loads(Path(CURRICULUM_GRAPH_PATH).read_text(encoding="utf-8"))
    assert graph_json["node_count"] >= 43
    assert graph_json["edge_count"] >= 84
    assert len(graph_json["nodes"]) >= 43
    assert len(graph_json["edges"]) >= 84
    assert detect_cycles(graph_json["nodes"]) == []
    assert caps_graph.blueprint_node_count >= 43

    expected = {
        "gr9_equ_001": (
            MasteryPolicy("guided_steps", 5, "hard_reset", 2),
            ("gr9_alg_002", "gr9_int_001"),
            {"gr9_alg_002": 0.4, "gr9_int_001": 0.25},
            {"gr9_alg_002": 0.65, "gr9_int_001": 0.35},
            65.0,
        ),
        "gr9_equ_002": (
            MasteryPolicy("guided_steps", 5, "hard_reset", 2),
            ("gr9_equ_001", "gr9_num_004", "gr9_alg_012"),
            {"gr9_equ_001": 0.35, "gr9_num_004": 0.15, "gr9_alg_012": 0.2},
            {"gr9_equ_001": 0.5, "gr9_num_004": 0.2, "gr9_alg_012": 0.3},
            75.0,
        ),
        "gr9_equ_003": (
            MasteryPolicy("guided_steps", 5, "hard_reset", 2),
            ("gr9_equ_002", "gr9_alg_013", "gr9_num_001"),
            {"gr9_equ_002": 0.35, "gr9_alg_013": 0.25, "gr9_num_001": 0.1},
            {"gr9_equ_002": 0.5, "gr9_alg_013": 0.35, "gr9_num_001": 0.15},
            80.0,
        ),
        "gr9_equ_004": (
            MasteryPolicy("guided_steps", 5, "hard_reset", 2),
            ("gr9_equ_001", "gr9_alg_006", "gr9_alg_008", "gr9_alg_009"),
            {"gr9_equ_001": 0.25, "gr9_alg_006": 0.2, "gr9_alg_008": 0.15, "gr9_alg_009": 0.15},
            {"gr9_equ_001": 0.35, "gr9_alg_006": 0.25, "gr9_alg_008": 0.2, "gr9_alg_009": 0.2},
            75.0,
        ),
        "gr9_equ_005": (
            MasteryPolicy("multi_part_scenario", 3, "soft_decrement", 2),
            ("gr9_equ_001", "gr9_alg_001"),
            {"gr9_equ_001": 0.45, "gr9_alg_001": 0.25},
            {"gr9_equ_001": 0.7, "gr9_alg_001": 0.3},
            120.0,
        ),
    }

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


def test_wave4a_200_seed_smoke_hygiene_exclusions_and_diversity() -> None:
    """200-seed smoke test per node: determinism, exclusions, CAPS hygiene, polish & diversity."""
    monomial_lcd_tuples: set[tuple] = set()
    age_future_tuples: set[tuple] = set()

    for nid in WAVE4A_NODE_IDS:
        node = SimpleNamespace(id=nid)
        for kp in (1, 2, 3, 4):
            prompts: list[str] = []
            for seed in range(1, 51):
                b1 = generate_problem_for_node(node, cognitive_level=kp, seed=seed)
                b2 = generate_problem_for_node(node, cognitive_level=kp, seed=seed)
                assert b1.prompt_sa_latex == b2.prompt_sa_latex
                assert b1.canonical_expr_strings == b2.canonical_expr_strings
                assert b1.task_id == b2.task_id
                prompts.append(b1.prompt_sa_latex)

                # Strictly single '=' per line (exempting SA quadratic 'or' equations)
                for step_line in b1.solution_steps_sa_latex or []:
                    assert not has_forbidden_multiple_equals(step_line), (
                        f"{nid} KP={kp} seed={seed} forbidden multiple '=' in step: {step_line!r}"
                    )
                    if r"\cancel{" not in step_line:
                        assert len(step_line) <= 115, (
                            f"{nid} KP={kp} seed={seed} step too wide ({len(step_line)}): {step_line!r}"
                        )
                    # Negative fractions must be formatted as -\dfrac{n}{d}, never \dfrac{-n}{d}
                    assert r"\dfrac{-" not in step_line and r"\frac{-" not in step_line

                # Node-specific Wave 4A pedagogical polish checks
                p = b1.seed_parameters
                tid = b1.task_id
                if nid == "gr9_equ_001":
                    if kp == 1:
                        assert tid == "solve_linear_both_sides"
                        assert "(" not in b1.worked_example.example_prompt_sa_latex
                    elif kp == 2:
                        assert tid == "solve_linear_single_brackets"
                        assert "(" in b1.worked_example.example_prompt_sa_latex
                elif nid == "gr9_equ_002":
                    assert any(r"\cancel{" in s for s in (b1.solution_steps_sa_latex or []))
                    assert any(r"\cancel{" in st.step_latex for st in b1.worked_example.modelled_steps)
                elif nid == "gr9_equ_003":
                    assert "(where" not in b1.prompt_sa_latex.lower()
                    if tid in (
                        "solve_var_denom_monomial",
                        "solve_var_denom_monomial_lcd",
                        "solve_var_denom_binomial_valid",
                    ):
                        assert b1.canonical_expr_strings[0].startswith("x !=")
                        assert any(r"\cancel{" in st.step_latex for st in b1.worked_example.modelled_steps)
                elif nid == "gr9_equ_004":
                    assert "smaller root" not in b1.prompt_sa_latex.lower()
                    assert "larger root" not in b1.prompt_sa_latex.lower()
                    assert b1.ui_input_type == "multi_line_steps"
                    assert r"\text{or}" in b1.solution_steps_sa_latex[-1]
                    assert " or " in b1.worked_example.faded_step_canonical_answer
                elif nid == "gr9_equ_005":
                    assert "first value" not in b1.prompt_sa_latex.lower()
                    assert "second value" not in b1.prompt_sa_latex.lower()
                    assert b1.solution_steps_sa_latex[-1].endswith(".")

                # Verify worked example exclusions & constraints
                if tid == "solve_linear_both_sides":
                    assert not (p["a"] == 5 and p["b"] == 2 and p["c"] == 2 and p["d"] == 11)
                    assert not (p["a"] == 6 and p["b"] == -2 and p["c"] == 4 and p["d"] == 10)
                elif tid == "solve_linear_single_brackets":
                    assert p["a"] != p["b"], f"Degenerate identical brackets generated: {b1.prompt_sa_latex}"
                elif tid == "solve_linear_negative_bracket":
                    assert not (
                        p["k"] == 15 and p["m"] == 1 and p["a"] == 2
                        and p["b"] == -4 and p["c"] == 3 and p["d"] == 1
                    )
                elif tid == "solve_linear_nested_brackets":
                    assert not (
                        p["p"] == 2 and p["q"] == 3 and p["r"] == 2
                        and p["s"] == -1 and p["t"] == 4
                    )
                elif tid == "solve_frac_sum_const":
                    assert not (p["a"] == 2 and p["b"] == 3 and p["c"] == 5)
                elif tid == "solve_frac_cross_binomial":
                    assert not (p["p"] == 2 and p["q"] == 3 and p["a"] == 1 and p["b"] == -1)
                    assert not (p["p"] == 3 and p["q"] == 5 and p["a"] == -1 and p["b"] == 1)
                elif tid == "solve_frac_binomial_sub_const":
                    assert not (
                        p["p"] == 2 and p["q"] == 4 and p["a"] == 2
                        and p["b"] == -1 and p["c"] == 2
                    )
                elif tid == "solve_frac_three_terms_mixed":
                    assert not (
                        p["p"] == 4 and p["q"] == 5 and p["a"] == 3
                        and p["b"] == -2 and p["c"] == 2 and p["d"] == -1
                    )
                elif tid == "solve_var_denom_monomial":
                    assert not (p["a"] == 4 and p["b"] == 2 and p["c"] == 10)
                elif tid == "solve_var_denom_monomial_lcd":
                    assert not (
                        p["k"] == 2 and p["d"] == 4 and p["a"] == 5
                        and p["b"] == 1 and p["c"] == 7
                    )
                    monomial_lcd_tuples.add((p["k"], p["d"], p["a"], p["b"], p["c"], p["x_sol"]))
                elif tid == "state_restriction_value":
                    assert p["restricted_val"] not in (5, -1, 2)
                elif tid == "solve_var_denom_binomial_valid":
                    assert not (p["a"] == -2 and p["p"] == 3 and p["k"] == 2 and p["q"] == 7)
                elif tid == "solve_var_denom_extraneous_mcq":
                    assert not (p["a"] == 5 and p["p"] == 3 and p["q"] == 8)
                elif tid == "quad_prefactored_roots":
                    assert not (p["a"] == 2 and p["b"] == 1 and p["c"] == -3)
                    assert "/" in b1.canonical_expr_strings[-1]
                    assert r"\dfrac{" in b1.solution_steps_sa_latex[-1]
                elif tid == "quad_hcf_rearrange":
                    assert p["k"] not in (5, 12)
                elif tid == "quad_dots_rearrange":
                    assert not (p["a"] == 5 and p["b"] == 4)
                    assert not (p["a"] == 1 and p["b"] == 8)
                elif tid == "quad_trinomial_rearrange":
                    assert not (p["p"] == 3 and p["q"] == 2)
                    assert not (p["p"] == 7 and p["q"] == 3)
                elif tid == "quad_expand_non_zero_rhs":
                    assert not (p["p"] == 7 and p["q"] == 3)
                elif tid == "word_consecutive_integers":
                    assert p["x_val"] not in (23, 41)
                elif tid == "word_number_translation":
                    assert not (p["k"] == 7 and p["m"] == 8 and p["x_val"] == 4)
                elif tid == "word_rectangle_perimeter":
                    assert not (p["width"] == 8 and p["diff"] == 5)
                    assert not (p["width"] == 7 and p["diff"] == 4)
                elif tid == "word_consecutive_even_odd":
                    assert not (p["parity"] == "even" and p["x_val"] == 34)
                    assert not (p["parity"] == "odd" and p["x_val"] == 27)
                elif tid == "word_age_future_ratio":
                    assert not (p["k1"] == 3 and p["k2"] == 2 and p["years"] == 10)
                    assert not (p["k1"] == 4 and p["k2"] == 3 and p["years"] == 6)
                    age_future_tuples.add((p["k1"], p["k2"], p["years"], p["child_age"]))

            # Zero duplicate prompts in any 5-seed streak window
            for start in range(len(prompts) - 4):
                assert len(set(prompts[start : start + 5])) == 5, (
                    f"{nid} KP={kp} duplicate prompt in 5-seed window {start + 1}..{start + 5}"
                )

    # High seed diversity on tightly constrained tasks
    assert len(monomial_lcd_tuples) >= 15, f"Low diversity on monomial_lcd: {len(monomial_lcd_tuples)}"
    assert len(age_future_tuples) >= 12, f"Low diversity on word_age_future_ratio: {len(age_future_tuples)}"


def test_gr9_equ_001_linear_equations_brackets_grading_and_all_traps() -> None:
    """gr9_equ_001: 3-line & 2-line balancing, single brackets (a != b), negative/nested brackets, all 3 traps."""
    node_id = "gr9_equ_001"
    tested_traps: set[str] = set()

    # 1. solve_linear_both_sides
    b1 = _find_bundle(node_id, "solve_linear_both_sides", kps=(1,))
    p1 = b1.seed_parameters
    # Explicit 3-line CAPS balancing progression
    assert _grade_bundle(b1, [p1["step0"], p1["step1"], f"x = {p1['x_sol']}"]).is_correct
    # Condensed 2-line progression
    assert _grade_bundle(b1, [p1["step1"], f"x = {p1['x_sol']}"]).is_correct
    # Swapped final (k = x) and bare final
    assert _grade_bundle(b1, [p1["step0"], p1["step1"], f"{p1['x_sol']} = x"]).is_correct
    assert _grade_bundle(b1, [p1["step1"], str(p1["x_sol"])]).is_correct
    # Reject raw prompt echo on Step 1
    assert not _grade_bundle(
        b1, [f"{p1['a']}x {p1['b_disp']} = {p1['c']}x {p1['d_disp']}", f"x = {p1['x_sol']}"]
    ).is_correct
    # Reject unsimplified fraction on final line
    assert not _grade_bundle(
        b1, [p1["step1"], f"x = {p1['x_sol'] * 2}/2"]
    ).is_correct
    # Trap: inverse_operation_sign_error
    trap_inv1 = f"{p1['step1']}\nx = {(p1['d'] + p1['b'])}/{p1['diff']}"
    assert not _grade_bundle(b1, trap_inv1).is_correct
    assert (
        evaluate_trap_diagnostics(
            b1.trap_diagnostics_spec, task_id=b1.task_id, raw_input=trap_inv1, seed_parameters=p1, strict=True
        )
        == _expected_trap_feedback(node_id, "inverse_operation_sign_error")
    )
    tested_traps.add("inverse_operation_sign_error")

    # 2. solve_linear_single_brackets (a != b guaranteed)
    b2 = _find_bundle(node_id, "solve_linear_single_brackets", kps=(2,))
    p2 = b2.seed_parameters
    assert p2["a"] != p2["b"]
    assert _grade_bundle(b2, [p2["step1"], p2["step2"], f"x = {p2['x_sol']}"]).is_correct
    assert _grade_bundle(b2, [p2["step1"], f"x = {p2['x_sol']}"]).is_correct
    assert not _grade_bundle(
        b2, [f"{p2['p']}(x {p2['a_in']}) = {p2['q']}(x {p2['b_in']})", p2["step2"], f"x = {p2['x_sol']}"]
    ).is_correct
    trap_inv2 = f"{p2['step1']}\n{p2['step2']}\nx = {(p2['qb'] + p2['pa'])}/{p2['diff']}"
    assert (
        evaluate_trap_diagnostics(
            b2.trap_diagnostics_spec, task_id=b2.task_id, raw_input=trap_inv2, seed_parameters=p2, strict=True
        )
        == _expected_trap_feedback(node_id, "inverse_operation_sign_error")
    )

    # 3. solve_linear_negative_bracket
    b3 = _find_bundle(node_id, "solve_linear_negative_bracket")
    p3 = b3.seed_parameters
    assert _grade_bundle(b3, [p3["step1"], p3["step2"], f"x = {p3['x_ans']}"]).is_correct
    assert _grade_bundle(b3, [p3["step1"], f"{p3['den']}x = {p3['num']}", f"{p3['x_ans']} = x"]).is_correct
    assert not _grade_bundle(
        b3, [p3["step1"], p3["step2"], f"x = {p3['s_num'] * 2}/{p3['s_den'] * 2}"]
    ).is_correct
    trap_neg1 = (
        f"{p3['step1']}\n{p3['step2']}\n"
        f"x = {p3['k'] + p3['m'] * p3['b'] - p3['c'] * p3['d']}/{p3['c'] + p3['m'] * p3['a']}"
    )
    assert not _grade_bundle(b3, trap_neg1).is_correct
    assert (
        evaluate_trap_diagnostics(
            b3.trap_diagnostics_spec, task_id=b3.task_id, raw_input=trap_neg1, seed_parameters=p3, strict=True
        )
        == _expected_trap_feedback(node_id, "negative_bracket_sign_drop")
    )
    tested_traps.add("negative_bracket_sign_drop")

    # 4. solve_linear_nested_brackets
    b4 = _find_bundle(node_id, "solve_linear_nested_brackets")
    p4 = b4.seed_parameters
    assert _grade_bundle(b4, [p4["step1"], p4["step2"], p4["step3"], f"x = {p4['x_ans']}"]).is_correct
    assert _grade_bundle(
        b4, [p4["step1"], p4["step2"], p4["step3"], f"{p4['p_inner_c']} = {p4['den']}x", f"x = {p4['x_ans']}"]
    ).is_correct
    assert _grade_bundle(b4, [p4["step2"], p4["step3"], f"x = {p4['x_ans']}"]).is_correct
    assert not _grade_bundle(
        b4,
        [f"{p4['p']}[{p4['q']} - {p4['r']}(x {p4['s_in']})] = {p4['t']}x", p4["step2"], p4["step3"], f"x = {p4['x_ans']}"],
    ).is_correct
    trap_neg2 = (
        f"{p4['step1']}\n{p4['step2']}\n{p4['step3']}\n"
        f"x = {p4['p'] * (p4['q'] + p4['r'] * p4['s'])}/{p4['t'] + p4['p'] * p4['r']}"
    )
    assert (
        evaluate_trap_diagnostics(
            b4.trap_diagnostics_spec, task_id=b4.task_id, raw_input=trap_neg2, seed_parameters=p4, strict=True
        )
        == _expected_trap_feedback(node_id, "negative_bracket_sign_drop")
    )
    trap_outer = (
        f"{p4['step1']}\n{p4['step2']}\n{p4['step3']}\n"
        f"x = {p4['p'] * p4['q'] - p4['p'] * p4['r'] * p4['s']}/{p4['t'] + p4['p'] * p4['p'] * p4['r']}"
    )
    assert not _grade_bundle(b4, trap_outer).is_correct
    assert (
        evaluate_trap_diagnostics(
            b4.trap_diagnostics_spec, task_id=b4.task_id, raw_input=trap_outer, seed_parameters=p4, strict=True
        )
        == _expected_trap_feedback(node_id, "nested_bracket_outer_before_inner")
    )
    tested_traps.add("nested_bracket_outer_before_inner")

    assert tested_traps == _all_spec_trap_ids(node_id)


def test_gr9_equ_002_linear_equations_fractions_grading_and_all_traps() -> None:
    """gr9_equ_002: explicit LCD/1 clearing, condensed cleared, balancing steps, and both traps."""
    node_id = "gr9_equ_002"
    tested_traps: set[str] = set()

    # 1. solve_frac_sum_const
    b1 = _find_bundle(node_id, "solve_frac_sum_const")
    p1 = b1.seed_parameters
    # Condensed cleared progression
    assert _grade_bundle(b1, [p1["step1"], p1["step2"], f"x = {p1['x_sol']}"]).is_correct
    # Explicit (LCD/1) clearing line followed by cleared line and balancing
    explicit_lcd_ascii = (
        f"({p1['L']}/1)*(x/{p1['a']}) + ({p1['L']}/1)*(x/{p1['b']}) = ({p1['L']}/1)*({p1['c']}/1)"
    )
    assert _grade_bundle(
        b1, [explicit_lcd_ascii, p1["step1"], p1["step2"], f"x = {p1['x_sol']}"]
    ).is_correct
    explicit_lcd_latex = (
        rf"\frac{{{p1['L']}}}{{1}} \times \frac{{x}}{{{p1['a']}}} + \frac{{{p1['L']}}}{{1}} \times \frac{{x}}{{{p1['b']}}} = \frac{{{p1['L']}}}{{1}} \times \frac{{{p1['c']}}}{{1}}"
    )
    assert _grade_bundle(
        b1, [explicit_lcd_latex, p1["step1"], p1["step2"], f"x = {p1['x_sol']}"]
    ).is_correct
    # Reject explicit LCD line alone without showing cleared denominator-free line
    assert not _grade_bundle(b1, [explicit_lcd_ascii, f"x = {p1['x_sol']}"]).is_correct
    # Reject un-cleared fraction on Step 1
    assert not _grade_bundle(
        b1, [f"x/{p1['a']} + x/{p1['b']} = {p1['c']}", p1["step2"], f"x = {p1['x_sol']}"]
    ).is_correct
    trap_lcd1 = f"{p1['step1']}\n{p1['step2']}\nx = {p1['c']}/{p1['sum_m']}"
    assert not _grade_bundle(b1, trap_lcd1).is_correct
    assert (
        evaluate_trap_diagnostics(
            b1.trap_diagnostics_spec, task_id=b1.task_id, raw_input=trap_lcd1, seed_parameters=p1, strict=True
        )
        == _expected_trap_feedback(node_id, "forgot_lcd_on_constant")
    )
    tested_traps.add("forgot_lcd_on_constant")

    # 2. solve_frac_cross_binomial (with explicit balancing step!)
    b2 = _find_bundle(node_id, "solve_frac_cross_binomial")
    p2 = b2.seed_parameters
    assert _grade_bundle(b2, [p2["step1"], p2["step2"], f"x = {p2['x_ans']}"]).is_correct
    assert _grade_bundle(
        b2,
        [p2["step1"], p2["step2"], p2["balance_step"], f"{p2['diff_x_str']} = {p2['rhs_const']}", f"{p2['x_ans']} = x"],
    ).is_correct
    assert not _grade_bundle(
        b2, [f"(x {p2['a_in']})/{p2['p']} = (x {p2['b_in']})/{p2['q']}", p2["step2"], f"x = {p2['x_ans']}"]
    ).is_correct

    # 3. solve_frac_binomial_sub_const
    b3 = _find_bundle(node_id, "solve_frac_binomial_sub_const")
    p3 = b3.seed_parameters
    assert _grade_bundle(b3, [p3["step1"], p3["step2"], p3["balance_step"], f"x = {p3['x_ans']}"]).is_correct
    trap_lcd2 = f"{p3['step1']}\n{p3['step2']}\nx = {p3['c'] - p3['lhs_c']}/{p3['diff']}"
    assert (
        evaluate_trap_diagnostics(
            b3.trap_diagnostics_spec, task_id=b3.task_id, raw_input=trap_lcd2, seed_parameters=p3, strict=True
        )
        == _expected_trap_feedback(node_id, "forgot_lcd_on_constant")
    )
    trap_br1 = f"{p3['step1']}\n{p3['step2']}\nx = {p3['cL'] - (p3['mpa'] + p3['mq'] * p3['b'])}/{p3['diff']}"
    assert not _grade_bundle(b3, trap_br1).is_correct
    assert (
        evaluate_trap_diagnostics(
            b3.trap_diagnostics_spec, task_id=b3.task_id, raw_input=trap_br1, seed_parameters=p3, strict=True
        )
        == _expected_trap_feedback(node_id, "dropped_brackets_after_minus_fraction")
    )
    tested_traps.add("dropped_brackets_after_minus_fraction")

    # 4. solve_frac_three_terms_mixed
    b4 = _find_bundle(node_id, "solve_frac_three_terms_mixed")
    p4 = b4.seed_parameters
    assert _grade_bundle(b4, [p4["step1"], p4["step2"], p4["balance_step"], f"x = {p4['x_ans']}"]).is_correct
    trap_lcd3 = f"{p4['step1']}\n{p4['step2']}\nx = {p4['k'] - p4['const_lhs']}/{p4['x_coeff']}"
    assert (
        evaluate_trap_diagnostics(
            b4.trap_diagnostics_spec, task_id=b4.task_id, raw_input=trap_lcd3, seed_parameters=p4, strict=True
        )
        == _expected_trap_feedback(node_id, "forgot_lcd_on_constant")
    )
    trap_br2 = f"{p4['step1']}\n{p4['step2']}\nx = {p4['kr'] - (p4['mpb'] + p4['mq'] * p4['d'])}/{p4['x_coeff']}"
    assert (
        evaluate_trap_diagnostics(
            b4.trap_diagnostics_spec, task_id=b4.task_id, raw_input=trap_br2, seed_parameters=p4, strict=True
        )
        == _expected_trap_feedback(node_id, "dropped_brackets_after_minus_fraction")
    )

    assert tested_traps == _all_spec_trap_ids(node_id)


def test_gr9_equ_003_variable_denominators_grading_and_all_traps() -> None:
    """gr9_equ_003: Line 1 restriction + clearing/solving, restriction input, extraneous MCQ, all 3 traps."""
    node_id = "gr9_equ_003"
    tested_traps: set[str] = set()

    # 1. solve_var_denom_monomial (Line 1 = restriction!)
    b1 = _find_bundle(node_id, "solve_var_denom_monomial")
    p1 = b1.seed_parameters
    assert "(where" not in b1.prompt_sa_latex.lower()
    assert _grade_bundle(b1, ["x != 0", p1["step1"], p1["step2"], f"x = {p1['x_sol']}"]).is_correct
    assert _grade_bundle(b1, ["x ≠ 0", p1["step1"], p1["step2"], f"x = {p1['x_sol']}"]).is_correct
    assert _grade_bundle(b1, ["Restriction: x ≠ 0", p1["step1"], p1["step2"], f"x = {p1['x_sol']}"]).is_correct
    # Explicit (x/1) clearing line after Line 1 restriction
    assert _grade_bundle(
        b1,
        [
            "x != 0",
            f"(x/1)*({p1['a']}/x) + (x/1)*({p1['b']}/1) = (x/1)*({p1['c']}/x)",
            p1["step1"],
            p1["step2"],
            f"x = {p1['x_sol']}",
        ],
    ).is_correct
    # Reject missing Line 1 restriction
    assert not _grade_bundle(b1, [p1["step1"], p1["step2"], f"x = {p1['x_sol']}"]).is_correct
    # Reject un-cleared fraction after restriction
    assert not _grade_bundle(
        b1, ["x != 0", f"{p1['a']}/x + {p1['b']} = {p1['c']}/x", p1["step2"], f"x = {p1['x_sol']}"]
    ).is_correct
    trap_vd1 = f"x != 0\n{p1['step1']}\n{p1['step2']}\nx = {p1['c'] - p1['a'] - p1['b']}"
    assert not _grade_bundle(b1, trap_vd1).is_correct
    assert (
        evaluate_trap_diagnostics(
            b1.trap_diagnostics_spec, task_id=b1.task_id, raw_input=trap_vd1, seed_parameters=p1, strict=True
        )
        == _expected_trap_feedback(node_id, "forgot_lcd_on_constant_var_denom")
    )
    tested_traps.add("forgot_lcd_on_constant_var_denom")

    # 2. solve_var_denom_monomial_lcd
    b2 = _find_bundle(node_id, "solve_var_denom_monomial_lcd")
    p2 = b2.seed_parameters
    assert _grade_bundle(b2, ["x != 0", p2["step1"], p2["step2"], f"x = {p2['x_sol']}"]).is_correct
    assert _grade_bundle(b2, ["Restriction: x ≠ 0", p2["step2"], f"{p2['x_sol']} = x"]).is_correct

    # 3. state_restriction_value
    b3 = _find_bundle(node_id, "state_restriction_value")
    p3 = b3.seed_parameters
    assert _grade_bundle(b3, str(p3["restricted_val"])).is_correct
    assert _grade_bundle(b3, f"x = {p3['restricted_val']}").is_correct
    assert _grade_bundle(b3, f"{p3['restricted_val']} = x").is_correct
    trap_sign1 = str(p3["a"])
    assert not _grade_bundle(b3, trap_sign1).is_correct
    assert (
        evaluate_trap_diagnostics(
            b3.trap_diagnostics_spec, task_id=b3.task_id, raw_input=trap_sign1, seed_parameters=p3, strict=True
        )
        == _expected_trap_feedback(node_id, "wrong_sign_binomial_restriction")
    )
    tested_traps.add("wrong_sign_binomial_restriction")

    # 4. solve_var_denom_binomial_valid (Line 1 = binomial restriction!)
    b4 = _find_bundle(node_id, "solve_var_denom_binomial_valid")
    p4 = b4.seed_parameters
    assert "(where" not in b4.prompt_sa_latex.lower()
    assert _grade_bundle(
        b4, [f"x != {p4['restricted_val']}", p4["step1"], p4["step2"], p4["step3"], f"x = {p4['x_sol']}"]
    ).is_correct
    assert _grade_bundle(
        b4, [f"Restriction: x ≠ {p4['restricted_val']}", p4["step1"], p4["step2"], f"x = {p4['x_sol']}"]
    ).is_correct
    # Reject wrong restriction sign
    assert not _grade_bundle(
        b4, [f"x != {p4['a']}", p4["step1"], p4["step2"], p4["step3"], f"x = {p4['x_sol']}"]
    ).is_correct
    trap_vd2 = f"x != {p4['restricted_val']}\n{p4['step1']}\n{p4['step2']}\nx = {p4['q'] - p4['p'] - p4['k']}"
    assert (
        evaluate_trap_diagnostics(
            b4.trap_diagnostics_spec, task_id=b4.task_id, raw_input=trap_vd2, seed_parameters=p4, strict=True
        )
        == _expected_trap_feedback(node_id, "forgot_lcd_on_constant_var_denom")
    )

    # 5. solve_var_denom_extraneous_mcq (both extraneous=True and extraneous=False)
    b5_ext = _find_bundle(
        node_id, "solve_var_denom_extraneous_mcq", predicate=lambda b: b.seed_parameters["is_extraneous"] is True
    )
    p5e = b5_ext.seed_parameters
    assert _grade_bundle(b5_ext, "No Solution").is_correct
    assert _grade_bundle(b5_ext, "no solution").is_correct
    assert _grade_bundle(b5_ext, b5_ext.correct_option_id).is_correct
    assert not _grade_bundle(b5_ext, f"x = {p5e['a']}").is_correct
    assert (
        evaluate_trap_diagnostics(
            b5_ext.trap_diagnostics_spec,
            task_id=b5_ext.task_id,
            raw_input=f"$x = {p5e['a']}$",
            seed_parameters=p5e,
            strict=True,
        )
        == _expected_trap_feedback(node_id, "accepted_extraneous_root")
    )
    tested_traps.add("accepted_extraneous_root")
    assert (
        evaluate_trap_diagnostics(
            b5_ext.trap_diagnostics_spec,
            task_id=b5_ext.task_id,
            raw_input=f"x = {p5e['alt1']}",
            seed_parameters=p5e,
            strict=True,
        )
        == _expected_trap_feedback(node_id, "wrong_sign_binomial_restriction")
    )

    b5_val = _find_bundle(
        node_id, "solve_var_denom_extraneous_mcq", predicate=lambda b: b.seed_parameters["is_extraneous"] is False
    )
    p5v = b5_val.seed_parameters
    assert _grade_bundle(b5_val, f"x = {p5v['cand']}").is_correct
    assert _grade_bundle(b5_val, f"$x={p5v['cand']}$").is_correct
    assert _grade_bundle(b5_val, b5_val.correct_option_id).is_correct
    assert not _grade_bundle(b5_val, "No Solution").is_correct

    assert tested_traps == _all_spec_trap_ids(node_id)


def test_gr9_equ_004_quadratic_factorisation_grading_and_all_traps() -> None:
    """gr9_equ_004: multi_line_steps CAPS progression, any-order roots, repeated roots, and all 3 traps."""
    node_id = "gr9_equ_004"
    tested_traps: set[str] = set()

    # 1. quad_prefactored_roots
    b1 = _find_bundle(node_id, "quad_prefactored_roots")
    p1 = b1.seed_parameters
    assert b1.ui_input_type == "multi_line_steps"
    assert _grade_bundle(b1, [p1["zero_prod_eq"], p1["roots_eq"]]).is_correct
    # Swapped factor order + intermediate linear line with ∴ + swapped root order + comma/semicolon
    assert _grade_bundle(
        b1,
        [
            f"x {p1['c_in']} = 0 or {p1['a']}x {p1['b_in']} = 0",
            f"∴ {p1['a']}x = {p1['neg_b']} or x = {p1['r2']}",
            f"∴ x = {p1['r2']} or x = {p1['r1_str']}",
        ],
    ).is_correct
    assert _grade_bundle(
        b1, [p1["zero_prod_eq"], f"x = {p1['r2']}, x = {p1['r1_str']}"]
    ).is_correct
    assert _grade_bundle(
        b1, f"{p1['zero_prod_eq']}\nx = {p1['r2']}; x = {p1['r1_str']}"
    ).is_correct
    # Reject missing zero-product line
    assert not _grade_bundle(b1, [p1["roots_eq"]]).is_correct
    trap_sign_pre = f"{p1['zero_prod_eq']}\nx = {p1['r1_str']} or x = {p1['c']}"
    assert not _grade_bundle(b1, trap_sign_pre).is_correct
    assert (
        evaluate_trap_diagnostics(
            b1.trap_diagnostics_spec, task_id=b1.task_id, raw_input=trap_sign_pre, seed_parameters=p1, strict=True
        )
        == _expected_trap_feedback(node_id, "forgot_sign_flip_on_factor_root")
    )
    tested_traps.add("forgot_sign_flip_on_factor_root")

    # 2. quad_hcf_rearrange
    b2 = _find_bundle(node_id, "quad_hcf_rearrange")
    p2 = b2.seed_parameters
    assert _grade_bundle(
        b2, [p2["std_eq"], p2["fact_eq"], p2["zero_prod_eq"], p2["roots_eq"]]
    ).is_correct
    # Accept 0 = ..., commuted (x - k)x = 0, reversed zero-product, reversed roots with ∴
    assert _grade_bundle(
        b2,
        [
            f"0 = x^2 {p2['k_disp']}x",
            f"0 = (x {p2['k_in']})x",
            f"x {p2['k_in']} = 0 or x = 0",
            f"∴ x = {p2['k']} or x = 0",
        ],
    ).is_correct
    # Reject non-zero RHS on Step 1
    assert not _grade_bundle(
        b2, [f"x^2 = {p2['k']}x", p2["fact_eq"], p2["zero_prod_eq"], p2["roots_eq"]]
    ).is_correct
    # Reject unfactored quadratic on Step 2
    assert not _grade_bundle(
        b2, [p2["std_eq"], p2["std_eq"], p2["zero_prod_eq"], p2["roots_eq"]]
    ).is_correct
    trap_drop1 = f"{p2['std_eq']}\n{p2['fact_eq']}\n{p2['zero_prod_eq']}\nx = {p2['k']}"
    assert not _grade_bundle(b2, trap_drop1).is_correct
    assert (
        evaluate_trap_diagnostics(
            b2.trap_diagnostics_spec, task_id=b2.task_id, raw_input=trap_drop1, seed_parameters=p2, strict=True
        )
        == _expected_trap_feedback(node_id, "dropped_zero_or_negative_root")
    )
    tested_traps.add("dropped_zero_or_negative_root")

    # 3. quad_dots_rearrange
    b3 = _find_bundle(node_id, "quad_dots_rearrange")
    p3 = b3.seed_parameters
    assert _grade_bundle(
        b3, [p3["std_eq"], p3["fact_eq"], p3["zero_prod_eq"], p3["roots_eq"]]
    ).is_correct
    assert _grade_bundle(
        b3,
        [
            p3["std_eq"],
            f"0 = ({p3['a_str']}x - {p3['b']})({p3['a_str']}x + {p3['b']})",
            f"{p3['a_str']}x - {p3['b']} = 0 or {p3['a_str']}x + {p3['b']} = 0",
            f"x = {p3['r_pos']} or x = {p3['r_neg']}",
        ],
    ).is_correct
    # Reject unfactored a^2x^2 - b^2 = 0 on Step 2
    assert not _grade_bundle(
        b3, [p3["std_eq"], p3["std_eq"], p3["zero_prod_eq"], p3["roots_eq"]]
    ).is_correct
    trap_drop2 = f"{p3['std_eq']}\n{p3['fact_eq']}\n{p3['zero_prod_eq']}\nx = {p3['r_pos']}"
    assert not _grade_bundle(b3, trap_drop2).is_correct
    assert (
        evaluate_trap_diagnostics(
            b3.trap_diagnostics_spec, task_id=b3.task_id, raw_input=trap_drop2, seed_parameters=p3, strict=True
        )
        == _expected_trap_feedback(node_id, "dropped_zero_or_negative_root")
    )

    # 4. quad_trinomial_rearrange
    b4 = _find_bundle(node_id, "quad_trinomial_rearrange")
    p4 = b4.seed_parameters
    assert _grade_bundle(
        b4, [p4["std_eq"], p4["fact_eq"], p4["zero_prod_eq"], p4["roots_eq"]]
    ).is_correct
    assert _grade_bundle(
        b4,
        [
            f"0 = x^2 {p4['b_disp']} {p4['c_disp']}",
            f"(x {p4['q_in']})(x {p4['p_in']}) = 0",
            f"x {p4['q_in']} = 0 or x {p4['p_in']} = 0",
            f"x = {p4['r2']} or x = {p4['r1']}",
        ],
    ).is_correct
    assert not _grade_bundle(
        b4, [p4["std_eq"], p4["std_eq"], p4["zero_prod_eq"], p4["roots_eq"]]
    ).is_correct
    trap_sign_tri = f"{p4['std_eq']}\n{p4['fact_eq']}\n{p4['zero_prod_eq']}\nx = {p4['p']} or x = {p4['q']}"
    assert (
        evaluate_trap_diagnostics(
            b4.trap_diagnostics_spec, task_id=b4.task_id, raw_input=trap_sign_tri, seed_parameters=p4, strict=True
        )
        == _expected_trap_feedback(node_id, "forgot_sign_flip_on_factor_root")
    )

    # 5. quad_expand_non_zero_rhs (with optional leading expansion line)
    b5 = _find_bundle(node_id, "quad_expand_non_zero_rhs")
    p5 = b5.seed_parameters
    assert _grade_bundle(
        b5, [p5["std_eq"], p5["fact_eq"], p5["zero_prod_eq"], p5["roots_eq"]]
    ).is_correct
    assert _grade_bundle(
        b5,
        [
            f"x^2 {p5['b_disp']} = {p5['neg_c']}",
            p5["std_eq"],
            p5["fact_eq"],
            p5["zero_prod_eq"],
            f"∴ x = {p5['r2']} or x = {p5['r1']}",
        ],
    ).is_correct
    # Reject unexpanded x(x + b) + c = 0 on Step 1
    assert not _grade_bundle(
        b5, [f"x(x {p5['b_in']}) {p5['c_disp']} = 0", p5["fact_eq"], p5["zero_prod_eq"], p5["roots_eq"]]
    ).is_correct
    trap_nz = f"{p5['std_eq']}\n{p5['fact_eq']}\n{p5['zero_prod_eq']}\nx = {p5['neg_c']} or x = {p5['neg_c'] - p5['b']}"
    assert not _grade_bundle(b5, trap_nz).is_correct
    assert (
        evaluate_trap_diagnostics(
            b5.trap_diagnostics_spec, task_id=b5.task_id, raw_input=trap_nz, seed_parameters=p5, strict=True
        )
        == _expected_trap_feedback(node_id, "zero_product_non_zero_rhs")
    )
    tested_traps.add("zero_product_non_zero_rhs")

    # 6. Repeated root acceptance (single 'x = 7' and 'x = 7 or x = 7')
    rep_targets = ["x^2 - 14x + 49 = 0", "(x - 7)(x - 7) = 0", "x - 7 = 0 or x - 7 = 0", "x = 7"]
    assert grade_submission(
        raw_input=["x^2 - 14x + 49 = 0", "(x - 7)(x - 7) = 0", "x - 7 = 0", "x = 7"],
        target_answers=rep_targets,
        grading_mode="symbolic_exact",
        ui_input_type="multi_line_steps",
        task_id="quad_trinomial_rearrange",
    ).is_correct
    assert grade_submission(
        raw_input=["x^2 - 14x + 49 = 0", "(x - 7)(x - 7) = 0", "x - 7 = 0 or x - 7 = 0", "∴ x = 7 or x = 7"],
        target_answers=rep_targets,
        grading_mode="symbolic_exact",
        ui_input_type="multi_line_steps",
        task_id="quad_trinomial_rearrange",
    ).is_correct

    assert tested_traps == _all_spec_trap_ids(node_id)


def test_gr9_equ_005_word_problems_grading_and_all_traps() -> None:
    """gr9_equ_005: 3-stage setup + multi-line working + contextual final answers, and all 4 traps."""
    node_id = "gr9_equ_005"
    tested_traps: set[str] = set()

    # 1. word_consecutive_integers (3 parts: equation; multi-line solve; all three integers)
    b1 = _find_bundle(node_id, "word_consecutive_integers")
    p1 = b1.seed_parameters
    assert _grade_bundle(b1, [p1["eq_str"], p1["solve_steps"], p1["all_three"]]).is_correct
    # Accept 'and' and full sentence on Part 3, plus equivalent Part 1 setup
    assert _grade_bundle(
        b1,
        [
            f"x + x + 1 + x + 2 = {p1['total']}",
            f"3x = {p1['rhs_sub']}\nx = {p1['x_val']}",
            f"The integers are {p1['x_val']}, {p1['middle']} and {p1['largest']}",
        ],
    ).is_correct
    assert _grade_bundle(
        b1,
        [
            f"{p1['total']} = 3x + 3",
            f"3x = {p1['rhs_sub']}\n{p1['x_val']} = x",
            f"{p1['x_val']}, {p1['middle']} and {p1['largest']}",
        ],
    ).is_correct
    # Reject trivial solved x = k on Part 1, single-line Part 2, or single value on Part 3
    assert not _grade_bundle(b1, [f"x = {p1['x_val']}", p1["solve_steps"], p1["all_three"]]).is_correct
    assert not _grade_bundle(b1, [p1["eq_str"], f"x = {p1['x_val']}", p1["all_three"]]).is_correct
    trap_stop1 = f"{p1['eq_str']}; {p1['solve_steps']}; {p1['x_val']}"
    assert not _grade_bundle(b1, trap_stop1).is_correct
    assert (
        evaluate_trap_diagnostics(
            b1.trap_diagnostics_spec, task_id=b1.task_id, raw_input=trap_stop1, seed_parameters=p1, strict=True
        )
        == _expected_trap_feedback(node_id, "stopped_at_x_instead_of_context")
    )
    tested_traps.add("stopped_at_x_instead_of_context")

    # 2. word_number_translation (3 parts: equation; multi-line solve; The Number)
    b2 = _find_bundle(node_id, "word_number_translation")
    p2 = b2.seed_parameters
    assert _grade_bundle(b2, [p2["eq_str"], p2["solve_steps"], str(p2["x_val"])]).is_correct
    assert _grade_bundle(
        b2,
        [
            f"{p2['rhs']} = {p2['k']}x - {p2['m']}",
            f"{p2['k']}x = {p2['rhs']} + {p2['m']}\n{p2['k']}x = {p2['kx']}\nx = {p2['x_val']}",
            f"The number is {p2['x_val']}",
        ],
    ).is_correct

    # 3. word_rectangle_perimeter (4 parts: equation; multi-line solve; Width (cm); Length (cm))
    b3 = _find_bundle(node_id, "word_rectangle_perimeter")
    p3 = b3.seed_parameters
    assert _grade_bundle(
        b3, [p3["eq_str"], p3["solve_steps"], str(p3["width"]), str(p3["length"])]
    ).is_correct
    assert _grade_bundle(
        b3,
        [
            f"2x + 2(x + {p3['diff']}) = {p3['perim']}",
            f"4x + {p3['two_diff']} = {p3['perim']}\n4x = {p3['four_w']}\nx = {p3['width']}",
            f"{p3['width']} cm",
            f"{p3['length']} cm",
        ],
    ).is_correct
    half_x = (p3["perim"] - p3["diff"]) / 2
    trap_half = (
        f"(x + {p3['diff']}) + x = {p3['perim']}; "
        f"2x + {p3['diff']} = {p3['perim']}\nx = {half_x}; {half_x}; {p3['length']}"
    )
    assert not _grade_bundle(b3, trap_half).is_correct
    assert (
        evaluate_trap_diagnostics(
            b3.trap_diagnostics_spec, task_id=b3.task_id, raw_input=trap_half, seed_parameters=p3, strict=True
        )
        == _expected_trap_feedback(node_id, "half_perimeter_trap")
    )
    tested_traps.add("half_perimeter_trap")

    # 4. word_consecutive_even_odd (3 parts: equation; multi-line solve; all three integers)
    b4 = _find_bundle(node_id, "word_consecutive_even_odd")
    p4 = b4.seed_parameters
    assert _grade_bundle(b4, [p4["eq_str"], p4["solve_steps"], p4["all_three"]]).is_correct
    assert _grade_bundle(
        b4,
        [
            p4["eq_str"],
            p4["solve_steps"],
            f"The integers are {p4['x_val']}, {p4['middle']} and {p4['largest']}",
        ],
    ).is_correct
    wrong_x = (p4["total"] - 3) / 3
    trap_step1 = (
        f"x + (x + 1) + (x + 2) = {p4['total']}; "
        f"3x + 3 = {p4['total']}\nx = {wrong_x}; {p4['all_three']}"
    )
    assert not _grade_bundle(b4, trap_step1).is_correct
    assert (
        evaluate_trap_diagnostics(
            b4.trap_diagnostics_spec, task_id=b4.task_id, raw_input=trap_step1, seed_parameters=p4, strict=True
        )
        == _expected_trap_feedback(node_id, "even_odd_step_one_trap")
    )
    tested_traps.add("even_odd_step_one_trap")

    # 5. word_age_future_ratio (4 parts: equation; multi-line solve; Child's Age; Parent's Age)
    b5 = _find_bundle(node_id, "word_age_future_ratio")
    p5 = b5.seed_parameters
    assert _grade_bundle(
        b5, [p5["eq_str"], p5["solve_steps"], str(p5["child_age"]), str(p5["parent_age"])]
    ).is_correct
    assert _grade_bundle(
        b5,
        [
            f"{p5['k2']}(x + {p5['years']}) = {p5['k1']}x + {p5['years']}",
            p5["solve_steps"],
            f"{p5['child_age']} years",
            f"{p5['parent_age']} years",
        ],
    ).is_correct
    wrong_age = p5["years"] / (p5["k2"] - p5["k1"])
    trap_age = (
        f"{p5['k1']}x + {p5['years']} = {p5['k2']}x; "
        f"{p5['k1']}x - {p5['k2']}x = -{p5['years']}\nx = {wrong_age}; {wrong_age}; {p5['parent_age']}"
    )
    assert not _grade_bundle(b5, trap_age).is_correct
    assert (
        evaluate_trap_diagnostics(
            b5.trap_diagnostics_spec, task_id=b5.task_id, raw_input=trap_age, seed_parameters=p5, strict=True
        )
        == _expected_trap_feedback(node_id, "age_shift_one_person_only")
    )
    tested_traps.add("age_shift_one_person_only")

    assert tested_traps == _all_spec_trap_ids(node_id)


@pytest.mark.asyncio
async def test_wave4a_live_practice_next_submit_and_example_rule10(
    async_client: AsyncClient,
    db_session: AsyncSession,
) -> None:
    """Verify live /v1/practice/example (Rule 10), /v1/practice/next, and /v1/practice/submit across Wave 4A."""
    learner_id = uuid.uuid4()
    db_session.add(Profile(id=learner_id, display_name="Thabo", enrolled_grade=9, total_xp=0))
    for nid in WAVE4A_NODE_IDS:
        db_session.add(
            LearnerNodeState(
                learner_id=learner_id,
                node_id=nid,
                status=NodeStatusEnum.UNLOCKED.value,
            )
        )
    await db_session.commit()

    # 1. Verify /v1/practice/example passes Rule 10 on all 5 Wave 4A nodes across KP 1..4
    for nid in WAVE4A_NODE_IDS:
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
                "response_time_ms": 5200,
                "event_id": str(uuid.uuid4()),
                "client_timestamp": datetime.now(UTC).isoformat(),
            },
        )
        assert resp.status_code == 200
        return resp.json()

    # 2. gr9_equ_001 live multi-line submission (3-line CAPS progression)
    r_01 = await async_client.get(
        "/v1/practice/next",
        params={"learner_id": str(learner_id), "node_id": "gr9_equ_001", "cognitive_level": 1, "seed": 1},
    )
    assert r_01.status_code == 200
    pid_01 = uuid.UUID(r_01.json()["problem_instance_id"])
    s_01 = await db_session.get(ActiveProblemSession, pid_01)
    assert s_01 is not None
    sp01 = s_01.seed_parameters
    ok_01 = await _submit(pid_01, f"{sp01['step0']}\n{sp01['step1']}\nx = {sp01['x_sol']}")
    assert ok_01["evaluation_status"] == EvaluationStatusEnum.CORRECT.value

    # 3. gr9_equ_003 KP4 extraneous MCQ live trap (via option_id!) + correct 'No Solution'
    r_03 = await async_client.get(
        "/v1/practice/next",
        params={"learner_id": str(learner_id), "node_id": "gr9_equ_003", "cognitive_level": 4, "seed": 1},
    )
    assert r_03.status_code == 200
    d_03 = r_03.json()
    pid_03 = uuid.UUID(d_03["problem_instance_id"])
    s_03 = await db_session.get(ActiveProblemSession, pid_03)
    assert s_03 is not None and d_03["task_id"] == "solve_var_denom_extraneous_mcq"
    sp03 = s_03.seed_parameters
    ext_opt_id = next(
        o["option_id"]
        for o in d_03["mc_options"]
        if re.sub(r"^\$+|\$+$", "", o["label_sa_latex"]).strip() == f"x = {sp03['a']}"
    )
    trap_03 = await _submit(pid_03, ext_opt_id)
    assert trap_03["evaluation_status"] == EvaluationStatusEnum.INCORRECT.value
    assert trap_03["trap_diagnostic_triggered"] is True
    assert trap_03["feedback_sa_latex"] == _expected_trap_feedback(
        "gr9_equ_003", "accepted_extraneous_root"
    )
    ok_03 = await _submit(pid_03, "no solution")
    assert ok_03["evaluation_status"] == EvaluationStatusEnum.CORRECT.value

    # 4. gr9_equ_004 live unfactored rejection + valid multi_line_steps submission (swapped roots)
    r_04 = await async_client.get(
        "/v1/practice/next",
        params={"learner_id": str(learner_id), "node_id": "gr9_equ_004", "cognitive_level": 4, "seed": 1},
    )
    assert r_04.status_code == 200
    pid_04 = uuid.UUID(r_04.json()["problem_instance_id"])
    s_04 = await db_session.get(ActiveProblemSession, pid_04)
    assert s_04 is not None
    sp04 = s_04.seed_parameters
    bad_04 = await _submit(
        pid_04, f"{sp04['std_eq']}\n{sp04['std_eq']}\n{sp04['zero_prod_eq']}\n{sp04['roots_eq']}"
    )
    assert bad_04["evaluation_status"] == EvaluationStatusEnum.INCORRECT.value
    ok_04 = await _submit(
        pid_04,
        f"{sp04['std_eq']}\n{sp04['fact_eq']}\n{sp04['zero_prod_eq']}\n∴ x = {sp04['r2']} or x = {sp04['r1']}",
    )
    assert ok_04["evaluation_status"] == EvaluationStatusEnum.CORRECT.value

    # 5. gr9_equ_005 live trap + valid 3-stage multi-part submission
    r_05 = await async_client.get(
        "/v1/practice/next",
        params={"learner_id": str(learner_id), "node_id": "gr9_equ_005", "cognitive_level": 4, "seed": 1},
    )
    assert r_05.status_code == 200
    pid_05 = uuid.UUID(r_05.json()["problem_instance_id"])
    s_05 = await db_session.get(ActiveProblemSession, pid_05)
    assert s_05 is not None
    sp05 = s_05.seed_parameters
    trap_05 = await _submit(
        pid_05, f"{sp05['eq_str']}; {sp05['solve_steps']}; {sp05['child_age']}; {sp05['child_age']}"
    )
    assert trap_05["evaluation_status"] == EvaluationStatusEnum.INCORRECT.value
    assert trap_05["trap_diagnostic_triggered"] is True
    assert trap_05["feedback_sa_latex"] == _expected_trap_feedback(
        "gr9_equ_005", "stopped_at_x_instead_of_context"
    )
    ok_05 = await _submit(
        pid_05,
        f"{sp05['k2']}(x + {sp05['years']}) = {sp05['k1']}x + {sp05['years']}; {sp05['solve_steps']}; {sp05['child_age']} years; {sp05['parent_age']} years",
    )
    assert ok_05["evaluation_status"] == EvaluationStatusEnum.CORRECT.value
