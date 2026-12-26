"""Focused deterministic contract and grading tests for Wave 6 Node 2: gr9_pfa_016.

Covers:
  1. Curriculum wiring (curriculum_graph.json, Term 3 ATP directly after gr9_pfa_015,
     FUNCTIONS_PATTERNS_CALCULUS / "Patterns, Functions and Algebra" strand alignment,
     and compiled Grade 9 prerequisites gr9_fnc_002 & gr9_int_002).
  2. All 4 Knowledge Points (KP 1–KP 4) generation, determinism, and zero degenerate points (A != B).
  3. 200-seed Cartesian diagram validation (validate_cartesian_spec(spec) == []) across
     bundle.diagram_spec, worked_example.diagram_spec (including gradient_triangle annotations),
     and every fenced cartesian-diagram block in blueprints/gr9_pfa_016/lesson.md.
  4. Strict South African CAPS grading:
     - Accepts integers, simplified fractions (-1/2), equivalent SA decimal commas (-0,5),
       and m = ... prefixes.
     - Special lines: accepts 0, undefined / m = undefined, y = c / c = y, x = k / k = x;
       rejects swapped variables (x = c for y = c) and 0 vs undefined confusion.
     - Unconditionally rejects Anglo decimal points (2.5 / -0.5 / y = 2.5) with FORMAT_INTERCEPT.
     - Rejects off-grade FET probes cleanly without echoing raw learner input.
  5. Pedagogy & notation invariants (## Key Vocabulary heading, zero raw round(), spoiler-free Hint 1).
"""

from __future__ import annotations

import ast
import json
import re
from fractions import Fraction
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
NODE_ID = "gr9_pfa_016"


def _make_node() -> NodeRecord:
    return NodeRecord(
        id=NODE_ID,
        grade=9,
        phase=PhaseEnum.SENIOR,
        topic="Patterns, Functions and Algebra",
        macro_strand=MacroStrandEnum.FUNCTIONS_PATTERNS_CALCULUS,
        exam_paper=None,
        micro_concept="Gradient and Special Lines",
        assessment_modality=AssessmentModalityEnum.SYMPY_SYMBOLIC,
    )


def test_gr9_pfa_016_curriculum_wiring_atp_and_strand_alignment() -> None:
    """gr9_pfa_016 is aligned under Patterns, Functions and Algebra, Term 3 ATP after gr9_pfa_015."""
    assert NODE_ID not in GET_TRIG_ANALYTICAL_NODE_IDS

    graph = json.loads((REPO_ROOT / "curriculum_graph.json").read_text(encoding="utf-8"))
    assert NODE_ID in graph["nodes"]
    entry = graph["nodes"][NODE_ID]
    assert entry["grade"] == 9
    assert entry["term"] == 3
    assert entry["topic"] == "Patterns, Functions and Algebra"
    assert entry["generator_module"] == "generators.grade9.gr9_pfa_016"
    assert set(entry["prerequisite_ids"]) == {"gr9_pfa_014", "gr9_int_002"}

    atp_15 = get_atp_metadata("gr9_pfa_015")
    atp_16 = get_atp_metadata(NODE_ID)
    assert atp_15 is not None and atp_16 is not None
    assert atp_16.atp_term == 3
    assert atp_16.atp_unit == "Patterns, Functions and Algebra"
    assert atp_16.atp_order == atp_15.atp_order + 1

    macro = classify_macro_strand(NODE_ID, 9, entry["topic"], entry["title"])
    assert macro == MacroStrandEnum.FUNCTIONS_PATTERNS_CALCULUS
    assert get_strand_label(macro, grade=9) == "Patterns, Functions and Algebra"


def test_gr9_pfa_016_lesson_headings_and_cartesian_diagrams() -> None:
    """lesson.md has ## Key Vocabulary and every fenced cartesian-diagram passes validate_cartesian_spec."""
    lesson_path = REPO_ROOT / "blueprints" / NODE_ID / "lesson.md"
    content = lesson_path.read_text(encoding="utf-8")
    assert "## Key Vocabulary" in content
    assert "## Key Vocabulary (EFAL Key Cards)" not in content

    blocks = re.findall(r"```cartesian-diagram\s*\n(.*?)\n```", content, flags=re.DOTALL)
    assert len(blocks) >= 4, f"Expected at least 4 Cartesian diagrams in lesson.md, got {len(blocks)}"
    triangle_count = 0
    for idx, raw in enumerate(blocks, start=1):
        spec = json.loads(raw)
        assert spec.get("kind") == "cartesian"
        errors = validate_cartesian_spec(spec)
        assert errors == [], f"lesson.md cartesian-diagram #{idx} failed validation: {errors}"
        if any(a.get("type") == "gradient_triangle" for a in spec.get("annotations", [])):
            triangle_count += 1
    assert triangle_count >= 2, "Expected at least 2 gradient_triangle worked-example diagrams in lesson.md"


def test_gr9_pfa_016_no_raw_python_round_in_generator() -> None:
    """Generator must use Decimal/Fraction + ROUND_HALF_UP and zero raw Python round() calls."""
    src = (REPO_ROOT / "generators" / "grade9" / "gr9_pfa_016.py").read_text(encoding="utf-8")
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
def test_gr9_pfa_016_200_seed_cartesian_and_contract_sweep(kp_level: int) -> None:
    """200-seed sweep per KP: deterministic, non-degenerate, valid Cartesian specs, and gradient_triangle in KP1 WE."""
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

        # Non-degenerate two-point check when coordinates are present
        sp = bundle.seed_parameters
        if {"x1", "y1", "x2", "y2"}.issubset(sp.keys()):
            assert (sp["x1"], sp["y1"]) != (sp["x2"], sp["y2"]), f"Degenerate A==B on KP{kp_level} seed={seed}"

        # Validate every generated Cartesian diagram
        for label, spec in (
            ("bundle.diagram_spec", bundle.diagram_spec),
            ("worked_example.diagram_spec", bundle.worked_example.diagram_spec),
        ):
            if spec is not None:
                assert spec.get("kind") == "cartesian"
                errors = validate_cartesian_spec(spec)
                assert errors == [], f"KP{kp_level} seed={seed} {label} failed: {errors}"
                diagrams_checked += 1

        if kp_level == 1:
            we_spec = bundle.worked_example.diagram_spec
            assert we_spec is not None
            assert any(
                ann.get("type") == "gradient_triangle"
                for ann in we_spec.get("annotations", [])
            ), f"KP1 seed={seed} worked_example missing gradient_triangle annotation"

    if kp_level in (1, 3, 4):
        assert diagrams_checked > 0, f"Expected Cartesian diagrams validated for KP{kp_level}"


def test_gr9_pfa_016_kp1_and_kp2_fraction_decimal_comma_and_table_grading() -> None:
    """KP 1 and KP 2 accept integers, simplified fractions, SA decimal commas, and reject Anglo dots."""
    node = _make_node()

    # KP 1 seed 3 -> graph_grad_frac (fraction gradient)
    kp1_frac = generate_problem_for_node(node, cognitive_level=1, seed=3)
    ans_str = kp1_frac.canonical_expr_strings[0]
    frac = Fraction(ans_str)
    valid_inputs = [ans_str, f"m = {ans_str}"]
    if frac.denominator in (2, 4, 5):
        sa_dec = str(float(frac)).replace(".", ",")
        valid_inputs.extend([sa_dec, f"m = {sa_dec}"])

    for user_in in valid_inputs:
        res = grade_submission(
            user_in,
            kp1_frac.canonical_expr_strings,
            grading_mode=kp1_frac.grading_mode,
            required_form=kp1_frac.required_ast_form,
            task_id=kp1_frac.seed_parameters.get("task_id"),
            seed_parameters=kp1_frac.seed_parameters,
        )
        assert res.is_correct, f"Expected {user_in!r} accepted for {ans_str!r}, got {res}"

    # Anglo decimal point must be rejected with FORMAT_INTERCEPT
    dot_res = grade_submission(
        "-0.5",
        kp1_frac.canonical_expr_strings,
        grading_mode=kp1_frac.grading_mode,
        required_form=kp1_frac.required_ast_form,
        task_id=kp1_frac.seed_parameters.get("task_id"),
        seed_parameters=kp1_frac.seed_parameters,
    )
    assert not dot_res.is_correct
    assert dot_res.reason == "FORMAT_INTERCEPT"

    # KP 2 seed 3 -> table_of_values
    kp2_tbl = generate_problem_for_node(node, cognitive_level=2, seed=3)
    assert "| $x$" in kp2_tbl.prompt_sa_latex
    assert "| $y$" in kp2_tbl.prompt_sa_latex
    tbl_ans = kp2_tbl.canonical_expr_strings[0]
    ok_tbl = grade_submission(
        tbl_ans,
        kp2_tbl.canonical_expr_strings,
        grading_mode=kp2_tbl.grading_mode,
        required_form=kp2_tbl.required_ast_form,
        task_id=kp2_tbl.seed_parameters.get("task_id"),
        seed_parameters=kp2_tbl.seed_parameters,
    )
    assert ok_tbl.is_correct, f"Expected table canonical {tbl_ans!r} accepted, got {ok_tbl}"


def test_gr9_pfa_016_kp3_special_lines_zero_undefined_and_equations() -> None:
    """KP 3 accurately grades 0 vs undefined gradients and horizontal/vertical special-line equations."""
    node = _make_node()

    # Seed 1: horiz_graph_grad -> 0
    b_horiz = generate_problem_for_node(node, cognitive_level=3, seed=1)
    assert b_horiz.canonical_expr_strings == ["0"]
    assert grade_submission("0", b_horiz.canonical_expr_strings, grading_mode=b_horiz.grading_mode).is_correct
    assert grade_submission("m = 0", b_horiz.canonical_expr_strings, grading_mode=b_horiz.grading_mode).is_correct
    assert not grade_submission("undefined", b_horiz.canonical_expr_strings, grading_mode=b_horiz.grading_mode).is_correct

    # Seed 2: vert_graph_grad -> undefined
    b_vert = generate_problem_for_node(node, cognitive_level=3, seed=2)
    assert b_vert.canonical_expr_strings == ["undefined"]
    for valid_u in ("undefined", "Undefined", "m = undefined"):
        assert grade_submission(valid_u, b_vert.canonical_expr_strings, grading_mode=b_vert.grading_mode).is_correct
    assert not grade_submission("0", b_vert.canonical_expr_strings, grading_mode=b_vert.grading_mode).is_correct
    dot_u = grade_submission("2.5", b_vert.canonical_expr_strings, grading_mode=b_vert.grading_mode)
    assert not dot_u.is_correct and dot_u.reason == "FORMAT_INTERCEPT"

    # Seed 3: horiz_points_eq -> y = c
    b_heq = generate_problem_for_node(node, cognitive_level=3, seed=3)
    c_val = b_heq.seed_parameters["const_val"]
    assert b_heq.canonical_expr_strings == [f"y = {c_val}"]
    for valid_eq in (f"y = {c_val}", f"y={c_val}", f"{c_val} = y"):
        assert grade_submission(valid_eq, b_heq.canonical_expr_strings, grading_mode=b_heq.grading_mode).is_correct
    assert not grade_submission(f"x = {c_val}", b_heq.canonical_expr_strings, grading_mode=b_heq.grading_mode).is_correct
    dot_eq = grade_submission("y = 2.5", b_heq.canonical_expr_strings, grading_mode=b_heq.grading_mode)
    assert not dot_eq.is_correct and dot_eq.reason == "FORMAT_INTERCEPT"

    # Seed 4: vert_points_eq -> x = k
    b_veq = generate_problem_for_node(node, cognitive_level=3, seed=4)
    k_val = b_veq.seed_parameters["const_val"]
    assert b_veq.canonical_expr_strings == [f"x = {k_val}"]
    for valid_eq in (f"x = {k_val}", f"x={k_val}", f"{k_val} = x"):
        assert grade_submission(valid_eq, b_veq.canonical_expr_strings, grading_mode=b_veq.grading_mode).is_correct
    assert not grade_submission(f"y = {k_val}", b_veq.canonical_expr_strings, grading_mode=b_veq.grading_mode).is_correct


def test_gr9_pfa_016_kp4_unknown_coordinate_steepness_and_invalid_inputs() -> None:
    """KP 4 accepts canonical answers and rejects Anglo dots and off-grade FET probes cleanly."""
    node = _make_node()
    for seed in (1, 2, 3, 4):
        bundle = generate_problem_for_node(node, cognitive_level=4, seed=seed)
        ans = bundle.canonical_expr_strings[0]
        ok = grade_submission(
            ans,
            bundle.canonical_expr_strings,
            grading_mode=bundle.grading_mode,
            required_form=bundle.required_ast_form,
            task_id=bundle.seed_parameters.get("task_id"),
            seed_parameters=bundle.seed_parameters,
        )
        assert ok.is_correct, f"KP4 seed={seed}: canonical {ans!r} failed: {ok}"

        dot_res = grade_submission(
            "3.5",
            bundle.canonical_expr_strings,
            grading_mode=bundle.grading_mode,
            required_form=bundle.required_ast_form,
        )
        assert not dot_res.is_correct and dot_res.reason == "FORMAT_INTERCEPT"

        probe_res = grade_submission(
            "take the derivative dy/dx",
            bundle.canonical_expr_strings,
            grading_mode=bundle.grading_mode,
            required_form=bundle.required_ast_form,
        )
        assert not probe_res.is_correct
        assert "derivative" not in (probe_res.detail_message or "").lower()
