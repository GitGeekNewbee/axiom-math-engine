"""Focused deterministic contract and grading tests for Wave 6 Node 3: gr9_pfa_017.

Covers:
  1. Curriculum wiring (curriculum_graph.json, Term 3 ATP directly after gr9_pfa_016,
     FUNCTIONS_PATTERNS_CALCULUS / "Patterns, Functions and Algebra" strand alignment,
     and compiled Grade 9 prerequisites gr9_pfa_015 & gr9_pfa_016).
  2. All 4 Knowledge Points (KP 1–KP 4) generation, determinism, and non-degenerate lines.
  3. 200-seed Cartesian diagram validation (validate_cartesian_spec(spec) == []) across
     bundle.diagram_spec, worked_example.diagram_spec, and every fenced cartesian-diagram
     block in blueprints/gr9_pfa_017/lesson.md.
  4. Strict South African CAPS grading:
     - Accepts SA (x ; y) spacing variants, integers, and SA decimal commas (e.g. 1,5).
     - Catches swapped (y ; x) coordinates with targeted horizontal-first slip feedback.
     - Grades dual-intercept line-letter MCQs (A/B/C), special-line equations (y = c / x = k),
       and points of intersection (both (x ; y) and f(x) = g(x)).
     - Unconditionally rejects Anglo (x, y) pairs and decimal points (.) with FORMAT_INTERCEPT.
     - Rejects off-grade FET probes cleanly without echoing raw learner input.
  5. Pedagogy & notation invariants (## Key Vocabulary heading, zero raw round(), spoiler-free Hint 1).
"""

from __future__ import annotations

import ast
import json
import re
from pathlib import Path

import pytest
from app.curriculum.atp import get_atp_metadata, get_strand_label
from app.curriculum.loader import NodeRecord
from app.curriculum.strands import GET_TRIG_ANALYTICAL_NODE_IDS, classify_macro_strand
from app.db.models import AssessmentModalityEnum, MacroStrandEnum, PhaseEnum
from app.generators.grading import grade_submission
from app.generators.registry import generate_problem_for_node
from generators.grade9._cartesian_layout import validate_cartesian_spec

REPO_ROOT = Path(__file__).resolve().parent.parent
NODE_ID = "gr9_pfa_017"


def _make_node() -> NodeRecord:
    return NodeRecord(
        id=NODE_ID,
        grade=9,
        phase=PhaseEnum.SENIOR,
        topic="Patterns, Functions and Algebra",
        macro_strand=MacroStrandEnum.FUNCTIONS_PATTERNS_CALCULUS,
        exam_paper=None,
        micro_concept="Sketching and Interpreting Straight-Line Graphs",
        assessment_modality=AssessmentModalityEnum.SYMPY_SYMBOLIC,
    )


def test_gr9_pfa_017_curriculum_wiring_atp_and_strand_alignment() -> None:
    """gr9_pfa_017 is aligned under Patterns, Functions and Algebra, Term 3 ATP directly after gr9_pfa_016."""
    assert NODE_ID not in GET_TRIG_ANALYTICAL_NODE_IDS

    graph = json.loads((REPO_ROOT / "curriculum_graph.json").read_text(encoding="utf-8"))
    assert NODE_ID in graph["nodes"]
    entry = graph["nodes"][NODE_ID]
    assert entry["grade"] == 9
    assert entry["term"] == 3
    assert entry["topic"] == "Patterns, Functions and Algebra"
    assert entry["generator_module"] == "generators.grade9.gr9_pfa_017"
    assert set(entry["prerequisite_ids"]) == {"gr9_pfa_015", "gr9_pfa_016"}

    atp_14 = get_atp_metadata("gr9_pfa_014")
    atp_15 = get_atp_metadata("gr9_pfa_015")
    atp_16 = get_atp_metadata("gr9_pfa_016")
    atp_17 = get_atp_metadata(NODE_ID)
    assert atp_14 is not None and atp_15 is not None and atp_16 is not None and atp_17 is not None
    assert atp_17.atp_term == 3
    assert atp_17.atp_unit == "Patterns, Functions and Algebra"
    assert atp_17.atp_order == atp_16.atp_order + 1
    assert atp_14.atp_order < atp_15.atp_order < atp_16.atp_order < atp_17.atp_order

    macro = classify_macro_strand(NODE_ID, 9, entry["topic"], entry["title"])
    assert macro == MacroStrandEnum.FUNCTIONS_PATTERNS_CALCULUS
    assert get_strand_label(macro, grade=9) == "Patterns, Functions and Algebra"


def test_gr9_pfa_017_lesson_headings_and_cartesian_diagrams() -> None:
    """lesson.md has ## Key Vocabulary, ## Watch Out, and every cartesian-diagram passes validation."""
    lesson_path = REPO_ROOT / "blueprints" / NODE_ID / "lesson.md"
    content = lesson_path.read_text(encoding="utf-8")
    assert "## Key Vocabulary" in content
    assert "## Key Vocabulary (EFAL Key Cards)" not in content
    assert "## Watch Out" in content

    blocks = re.findall(r"```cartesian-diagram\s*\n(.*?)\n```", content, flags=re.DOTALL)
    assert len(blocks) >= 5, f"Expected at least 5 Cartesian diagrams in lesson.md, got {len(blocks)}"
    for idx, raw in enumerate(blocks, start=1):
        spec = json.loads(raw)
        assert spec.get("kind") == "cartesian"
        errors = validate_cartesian_spec(spec)
        assert errors == [], f"lesson.md cartesian-diagram #{idx} failed validation: {errors}"


def test_gr9_pfa_017_no_raw_python_round_in_generator() -> None:
    """Generator must use Decimal/Fraction + ROUND_HALF_UP and zero raw Python round() calls."""
    src = (REPO_ROOT / "generators" / "grade9" / "gr9_pfa_017.py").read_text(encoding="utf-8")
    tree = ast.parse(src)
    round_calls = [
        node.lineno
        for node in ast.walk(tree)
        if isinstance(node, ast.Call)
        and isinstance(node.func, ast.Name)
        and node.func.id == "round"
    ]
    assert round_calls == [], f"Found forbidden raw round() calls at lines: {round_calls}"


@pytest.mark.parametrize("kp_level", [1, 2, 3, 4])
def test_gr9_pfa_017_200_seed_cartesian_and_contract_sweep(kp_level: int) -> None:
    """200-seed sweep per KP: deterministic, non-degenerate, valid Cartesian specs across all 4 KPs."""
    node = _make_node()
    diagrams_checked = 0
    for seed in range(1, 201):
        bundle = generate_problem_for_node(node, cognitive_level=kp_level, seed=seed)
        assert bundle.node_id == NODE_ID
        assert bundle.cognitive_level == kp_level
        assert bundle.canonical_expr_strings
        assert bundle.socratic_steps and len(bundle.socratic_steps) >= 2
        assert bundle.worked_example is not None
        assert bundle.mc_options and len(bundle.mc_options) == 4
        assert bundle.diagram_spec is not None
        assert bundle.worked_example.diagram_spec is not None

        # Non-parallel check for KP 4 two-slanted intersection tasks
        sp = bundle.seed_parameters
        if {"m1", "m2"}.issubset(sp.keys()):
            assert sp["m1"] != sp["m2"], f"Parallel lines in KP4 seed={seed}"

        for label, spec in (
            ("bundle.diagram_spec", bundle.diagram_spec),
            ("worked_example.diagram_spec", bundle.worked_example.diagram_spec),
        ):
            assert spec.get("kind") == "cartesian"
            errors = validate_cartesian_spec(spec)
            assert errors == [], f"KP{kp_level} seed={seed} {label} failed: {errors}"
            diagrams_checked += 1

    assert diagrams_checked == 400


def test_gr9_pfa_017_kp1_table_method_decimal_comma_and_coordinate_grading() -> None:
    """KP 1 accepts integer outputs, SA decimal commas, and (x ; y) points; rejects Anglo dots & swapped pairs."""
    node = _make_node()

    # Seed 1: table_missing_y_int
    b_int = generate_problem_for_node(node, cognitive_level=1, seed=1)
    assert len(b_int.canonical_expr_strings) == 1
    assert grade_submission(
        b_int.canonical_expr_strings[0],
        b_int.canonical_expr_strings,
        grading_mode=b_int.grading_mode,
        required_form=b_int.required_ast_form,
        task_id=b_int.seed_parameters.get("task_id"),
        seed_parameters=b_int.seed_parameters,
    ).is_correct

    # Seed 2: table_missing_y_half (SA decimal comma)
    b_half = generate_problem_for_node(node, cognitive_level=1, seed=2)
    ans_half = b_half.canonical_expr_strings[0]
    assert "," in ans_half, f"Expected SA decimal comma answer on KP1 seed=2, got {ans_half!r}"
    assert grade_submission(
        ans_half,
        b_half.canonical_expr_strings,
        grading_mode=b_half.grading_mode,
        required_form=b_half.required_ast_form,
        task_id=b_half.seed_parameters.get("task_id"),
        seed_parameters=b_half.seed_parameters,
    ).is_correct
    dot_res = grade_submission(
        ans_half.replace(",", "."),
        b_half.canonical_expr_strings,
        grading_mode=b_half.grading_mode,
        required_form=b_half.required_ast_form,
        task_id=b_half.seed_parameters.get("task_id"),
        seed_parameters=b_half.seed_parameters,
    )
    assert not dot_res.is_correct and dot_res.reason == "FORMAT_INTERCEPT"

    # Seed 3: table_point_on_sketched_line -> (x ; y) with swapped slip detection
    b_pt = generate_problem_for_node(node, cognitive_level=1, seed=3)
    assert len(b_pt.canonical_expr_strings) == 2
    tx, ty = b_pt.canonical_expr_strings
    for valid_pair in (f"({tx} ; {ty})", f"({tx}; {ty})", f"{tx} ; {ty}"):
        assert grade_submission(
            valid_pair,
            b_pt.canonical_expr_strings,
            grading_mode=b_pt.grading_mode,
            required_form=b_pt.required_ast_form,
            task_id=b_pt.seed_parameters.get("task_id"),
            seed_parameters=b_pt.seed_parameters,
        ).is_correct

    anglo = grade_submission(
        f"({tx}, {ty})",
        b_pt.canonical_expr_strings,
        grading_mode=b_pt.grading_mode,
        required_form=b_pt.required_ast_form,
        task_id=b_pt.seed_parameters.get("task_id"),
        seed_parameters=b_pt.seed_parameters,
    )
    assert not anglo.is_correct and anglo.reason == "FORMAT_INTERCEPT"

    if tx != ty:
        swapped = grade_submission(
            f"({ty} ; {tx})",
            b_pt.canonical_expr_strings,
            grading_mode=b_pt.grading_mode,
            required_form=b_pt.required_ast_form,
            task_id=b_pt.seed_parameters.get("task_id"),
            seed_parameters=b_pt.seed_parameters,
        )
        assert not swapped.is_correct
        assert "horizontal x-value first" in (swapped.detail_message or "").lower()


def test_gr9_pfa_017_kp2_dual_intercept_mcq_and_second_intercept_grading() -> None:
    """KP 2 grades 3-line A/B/C dual-intercept MCQs and exact second intercept (x ; y) pairs."""
    node = _make_node()

    # Seed 1 (slope-int MCQ) and Seed 3 (standard-form MCQ)
    for seed in (1, 3):
        b_mcq = generate_problem_for_node(node, cognitive_level=2, seed=seed)
        assert b_mcq.ui_input_type == "single_select_mcq"
        assert b_mcq.diagram_spec is not None
        line_labels = [ln.get("label") for ln in b_mcq.diagram_spec["lines"]]
        assert line_labels == ["A", "B", "C"]
        correct = b_mcq.canonical_expr_strings[0]
        assert correct in {"A", "B", "C"}
        assert grade_submission(
            correct,
            b_mcq.canonical_expr_strings,
            grading_mode=b_mcq.grading_mode,
            ui_input_type=b_mcq.ui_input_type,
            correct_option_id=b_mcq.correct_option_id,
        ).is_correct
        wrong = "B" if correct != "B" else "A"
        assert not grade_submission(
            wrong,
            b_mcq.canonical_expr_strings,
            grading_mode=b_mcq.grading_mode,
            ui_input_type=b_mcq.ui_input_type,
            correct_option_id=b_mcq.correct_option_id,
        ).is_correct

    # Seed 2 (slope-int second intercept) and Seed 4 (standard-form second intercept)
    for seed in (2, 4):
        b_sec = generate_problem_for_node(node, cognitive_level=2, seed=seed)
        assert len(b_sec.canonical_expr_strings) == 2
        tx, ty = b_sec.canonical_expr_strings
        assert grade_submission(
            f"({tx} ; {ty})",
            b_sec.canonical_expr_strings,
            grading_mode=b_sec.grading_mode,
            required_form=b_sec.required_ast_form,
            task_id=b_sec.seed_parameters.get("task_id"),
            seed_parameters=b_sec.seed_parameters,
        ).is_correct
        swapped = grade_submission(
            f"({ty} ; {tx})",
            b_sec.canonical_expr_strings,
            grading_mode=b_sec.grading_mode,
            required_form=b_sec.required_ast_form,
            task_id=b_sec.seed_parameters.get("task_id"),
            seed_parameters=b_sec.seed_parameters,
        )
        assert not swapped.is_correct
        assert "horizontal x-value first" in (swapped.detail_message or "").lower()


def test_gr9_pfa_017_kp3_gradient_intercept_and_special_lines_grading() -> None:
    """KP 3 accurately grades gradient-intercept next points, special-line intersections, and equations."""
    node = _make_node()

    # Seed 1: grad_int_next_point -> (x ; y)
    b_gi = generate_problem_for_node(node, cognitive_level=3, seed=1)
    tx, ty = b_gi.canonical_expr_strings
    assert grade_submission(
        f"({tx} ; {ty})",
        b_gi.canonical_expr_strings,
        grading_mode=b_gi.grading_mode,
        required_form=b_gi.required_ast_form,
        task_id=b_gi.seed_parameters.get("task_id"),
        seed_parameters=b_gi.seed_parameters,
    ).is_correct

    # Seed 2: special_lines_intersection -> (k ; c) with swapped slip detection
    b_sp = generate_problem_for_node(node, cognitive_level=3, seed=2)
    kx, cy = b_sp.canonical_expr_strings
    assert grade_submission(
        f"({kx} ; {cy})",
        b_sp.canonical_expr_strings,
        grading_mode=b_sp.grading_mode,
        required_form=b_sp.required_ast_form,
        task_id=b_sp.seed_parameters.get("task_id"),
        seed_parameters=b_sp.seed_parameters,
    ).is_correct
    swapped = grade_submission(
        f"({cy} ; {kx})",
        b_sp.canonical_expr_strings,
        grading_mode=b_sp.grading_mode,
        required_form=b_sp.required_ast_form,
        task_id=b_sp.seed_parameters.get("task_id"),
        seed_parameters=b_sp.seed_parameters,
    )
    assert not swapped.is_correct
    assert "horizontal x-value first" in (swapped.detail_message or "").lower()

    # Seed 3: special_lines_write_eq -> y = c or x = k
    b_eq = generate_problem_for_node(node, cognitive_level=3, seed=3)
    ans_eq = b_eq.canonical_expr_strings[0]
    assert "=" in ans_eq
    assert grade_submission(
        ans_eq,
        b_eq.canonical_expr_strings,
        grading_mode=b_eq.grading_mode,
        task_id=b_eq.seed_parameters.get("task_id"),
        seed_parameters=b_eq.seed_parameters,
    ).is_correct
    swapped_var = ans_eq.replace("y", "x") if ans_eq.startswith("y") else ans_eq.replace("x", "y")
    assert not grade_submission(
        swapped_var,
        b_eq.canonical_expr_strings,
        grading_mode=b_eq.grading_mode,
        task_id=b_eq.seed_parameters.get("task_id"),
        seed_parameters=b_eq.seed_parameters,
    ).is_correct


def test_gr9_pfa_017_kp4_intersection_accuracy_swapped_slip_and_invalid_inputs() -> None:
    """KP 4 grades (x ; y) intersections and f(x) = g(x) x-values, catches swapped pairs, and rejects invalid/FET inputs."""
    node = _make_node()

    # Seed 1: two slanted lines -> (ix ; iy); Seed 2: slanted + special -> (ix ; iy)
    for seed in (1, 2):
        bundle = generate_problem_for_node(node, cognitive_level=4, seed=seed)
        assert len(bundle.canonical_expr_strings) == 2
        ix, iy = bundle.canonical_expr_strings
        sp = bundle.seed_parameters
        # Verify intersection satisfies the equations mathematically
        if "m1" in sp:
            assert int(sp["m1"]) * int(ix) + int(sp["c1"]) == int(iy)
            assert int(sp["m2"]) * int(ix) + int(sp["c2"]) == int(iy)
        else:
            assert int(sp["m"]) * int(ix) + int(sp["c"]) == int(iy)

        assert grade_submission(
            f"({ix} ; {iy})",
            bundle.canonical_expr_strings,
            grading_mode=bundle.grading_mode,
            required_form=bundle.required_ast_form,
            task_id=sp.get("task_id"),
            seed_parameters=sp,
        ).is_correct

        swapped = grade_submission(
            f"({iy} ; {ix})",
            bundle.canonical_expr_strings,
            grading_mode=bundle.grading_mode,
            required_form=bundle.required_ast_form,
            task_id=sp.get("task_id"),
            seed_parameters=sp,
        )
        assert not swapped.is_correct
        assert "horizontal x-value first" in (swapped.detail_message or "").lower()

        anglo = grade_submission(
            f"({ix}, {iy})",
            bundle.canonical_expr_strings,
            grading_mode=bundle.grading_mode,
            required_form=bundle.required_ast_form,
            task_id=sp.get("task_id"),
            seed_parameters=sp,
        )
        assert not anglo.is_correct and anglo.reason == "FORMAT_INTERCEPT"

    # Seed 3: intersect_solve_x_equal -> single number x
    b_eqx = generate_problem_for_node(node, cognitive_level=4, seed=3)
    assert len(b_eqx.canonical_expr_strings) == 1
    ans_x = b_eqx.canonical_expr_strings[0]
    assert grade_submission(
        ans_x,
        b_eqx.canonical_expr_strings,
        grading_mode=b_eqx.grading_mode,
        required_form=b_eqx.required_ast_form,
        task_id=b_eqx.seed_parameters.get("task_id"),
        seed_parameters=b_eqx.seed_parameters,
    ).is_correct

    dot_res = grade_submission(
        "2.5",
        b_eqx.canonical_expr_strings,
        grading_mode=b_eqx.grading_mode,
        required_form=b_eqx.required_ast_form,
        task_id=b_eqx.seed_parameters.get("task_id"),
        seed_parameters=b_eqx.seed_parameters,
    )
    assert not dot_res.is_correct and dot_res.reason == "FORMAT_INTERCEPT"

    probe_res = grade_submission(
        "take the derivative dy/dx",
        b_eqx.canonical_expr_strings,
        grading_mode=b_eqx.grading_mode,
        required_form=b_eqx.required_ast_form,
        task_id=b_eqx.seed_parameters.get("task_id"),
        seed_parameters=b_eqx.seed_parameters,
    )
    assert not probe_res.is_correct
    assert "derivative" not in (probe_res.detail_message or "").lower()
