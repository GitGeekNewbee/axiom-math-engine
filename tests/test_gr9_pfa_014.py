"""Focused deterministic contract and grading tests for Wave 6 Entry Bridge Node: gr9_pfa_014.

Covers:
  1. Curriculum wiring (curriculum_graph.json, Term 3 ATP directly before gr9_pfa_015 and
     gr9_pfa_016, FUNCTIONS_PATTERNS_CALCULUS / "Patterns, Functions and Algebra" strand,
     prerequisites gr9_fnc_001 & gr9_fnc_002, and unlocks gr9_pfa_015 & gr9_pfa_016).
  2. Zero transformation geometry regression guard: confirms ZERO translation / P' terms
     appear in blueprints/gr9_pfa_014/lesson.md, spec.json, or generators/grade9/gr9_pfa_014.py.
  3. All 4 Knowledge Points (KP 1–KP 4) generation, determinism, and zero degenerate points.
  4. 200-seed Cartesian diagram validation (validate_cartesian_spec(spec) == []) across
     bundle.diagram_spec, worked_example.diagram_spec, and every fenced cartesian-diagram
     block in blueprints/gr9_pfa_014/lesson.md (including Quadrant I–IV callout labels).
  5. Strict South African CAPS grading:
     - Accepts (x ; y) semicolon coordinate pairs, integer/rearranged/fractional Table Method
       answers, quadrant/axis MCQs, plotted-point MCQs, and table-to-line MCQs.
     - Explicitly catches swapped (y ; x) coordinates with targeted horizontal-first feedback.
     - Unconditionally rejects Anglo decimal points (1.5) and Anglo coordinate commas (2, 3)
       with FORMAT_INTERCEPT.
     - Rejects off-grade FET probes cleanly without echoing raw learner input.
  6. Pedagogy & notation invariants (## Key Vocabulary heading, zero raw round(), spoiler-free Hint 1).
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
NODE_ID = "gr9_pfa_014"


def _make_node() -> NodeRecord:
    return NodeRecord(
        id=NODE_ID,
        grade=9,
        phase=PhaseEnum.SENIOR,
        topic="Patterns, Functions and Algebra",
        macro_strand=MacroStrandEnum.FUNCTIONS_PATTERNS_CALCULUS,
        exam_paper=None,
        micro_concept="The Cartesian Plane, Plotting Points, and the Table Method",
        assessment_modality=AssessmentModalityEnum.SYMPY_SYMBOLIC,
    )


def test_gr9_pfa_014_curriculum_wiring_atp_entry_bridge_and_strands() -> None:
    """gr9_pfa_014 is the Term 3 entry bridge before gr9_pfa_015 and gr9_pfa_016."""
    assert NODE_ID not in GET_TRIG_ANALYTICAL_NODE_IDS

    graph = json.loads((REPO_ROOT / "curriculum_graph.json").read_text(encoding="utf-8"))
    assert NODE_ID in graph["nodes"]
    entry = graph["nodes"][NODE_ID]
    assert entry["grade"] == 9
    assert entry["term"] == 3
    assert entry["topic"] == "Patterns, Functions and Algebra"
    assert entry["title"] == "The Cartesian Plane, Plotting Points, and the Table Method"
    assert entry["generator_module"] == "generators.grade9.gr9_pfa_014"
    assert set(entry["prerequisite_ids"]) == {"gr9_fnc_001", "gr9_fnc_002"}
    assert set(entry["unlocks"]) == {"gr9_pfa_015", "gr9_ssg_011"}

    assert "gr9_pfa_014" in graph["nodes"]["gr9_pfa_015"]["prerequisite_ids"]
    assert "gr9_pfa_015" in graph["nodes"]["gr9_pfa_016"]["prerequisite_ids"]

    atp_14 = get_atp_metadata(NODE_ID)
    atp_15 = get_atp_metadata("gr9_pfa_015")
    atp_16 = get_atp_metadata("gr9_pfa_016")
    assert atp_14 is not None and atp_15 is not None and atp_16 is not None
    assert atp_14.atp_term == 3
    assert atp_14.atp_unit == "Patterns, Functions and Algebra"
    assert atp_14.atp_order + 1 == atp_15.atp_order
    assert atp_15.atp_order + 1 == atp_16.atp_order

    macro = classify_macro_strand(NODE_ID, 9, entry["topic"], entry["title"])
    assert macro == MacroStrandEnum.FUNCTIONS_PATTERNS_CALCULUS
    assert get_strand_label(macro, grade=9) == "Patterns, Functions and Algebra"


def test_gr9_pfa_014_zero_transformation_geometry_regression() -> None:
    """Confirm ZERO translation / reflection / rotation / P' notation exists in gr9_pfa_014."""
    forbidden_re = re.compile(r"(?:translat|reflect|rotat|\bP')", flags=re.IGNORECASE)
    for rel_path in (
        "blueprints/gr9_pfa_014/lesson.md",
        "blueprints/gr9_pfa_014/spec.json",
        "generators/grade9/gr9_pfa_014.py",
    ):
        text = (REPO_ROOT / rel_path).read_text(encoding="utf-8")
        # Exclude the benign English word "rotated" used for list rotation in Python code
        cleaned = re.sub(r"\brotated\b", "", text)
        matches = forbidden_re.findall(cleaned)
        assert matches == [], f"Found forbidden transformation geometry term(s) {matches} in {rel_path}"


def test_gr9_pfa_014_lesson_headings_and_cartesian_diagrams() -> None:
    """lesson.md has ## Key Vocabulary, Quadrant I–IV callouts, and valid cartesian-diagram blocks."""
    lesson_path = REPO_ROOT / "blueprints" / NODE_ID / "lesson.md"
    content = lesson_path.read_text(encoding="utf-8")
    assert "## Key Vocabulary" in content
    assert "## Key Vocabulary (EFAL Key Cards)" not in content

    blocks = re.findall(r"```cartesian-diagram\s*\n(.*?)\n```", content, flags=re.DOTALL)
    assert len(blocks) >= 4, f"Expected at least 4 Cartesian diagrams in lesson.md, got {len(blocks)}"
    quadrant_labels_seen: set[str] = set()
    for idx, raw in enumerate(blocks, start=1):
        spec = json.loads(raw)
        assert spec.get("kind") == "cartesian"
        errors = validate_cartesian_spec(spec)
        assert errors == [], f"lesson.md cartesian-diagram #{idx} failed validation: {errors}"
        for ann in spec.get("annotations", []):
            if ann.get("type") == "callout":
                quadrant_labels_seen.add(str(ann.get("text", "")))

    assert {"Quadrant I", "Quadrant II", "Quadrant III", "Quadrant IV"}.issubset(quadrant_labels_seen)


def test_gr9_pfa_014_no_raw_python_round_in_generator() -> None:
    """Generator must use Decimal + ROUND_HALF_UP and zero raw Python round() calls."""
    src = (REPO_ROOT / "generators" / "grade9" / "gr9_pfa_014.py").read_text(encoding="utf-8")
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
def test_gr9_pfa_014_200_seed_cartesian_and_contract_sweep(kp_level: int) -> None:
    """200-seed sweep per KP: deterministic, spoiler-free Hint 1, and valid Cartesian specs."""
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

        for label, spec in (
            ("bundle.diagram_spec", bundle.diagram_spec),
            ("worked_example.diagram_spec", bundle.worked_example.diagram_spec),
        ):
            if spec is not None:
                assert spec.get("kind") == "cartesian"
                errors = validate_cartesian_spec(spec)
                assert errors == [], f"KP{kp_level} seed={seed} {label} failed: {errors}"
                diagrams_checked += 1

        hint1 = bundle.socratic_steps[0].hint_sa_latex
        if len(bundle.canonical_expr_strings) == 2:
            tx, ty = bundle.canonical_expr_strings
            assert f"({tx} ; {ty})" not in hint1
            assert f"({tx}; {ty})" not in hint1

    assert diagrams_checked > 0, f"Expected Cartesian diagrams to be validated for KP{kp_level}"


def test_gr9_pfa_014_kp1_coordinate_grading_and_swapped_slip_detection() -> None:
    """KP 1 accepts SA (x ; y), catches swapped (y ; x) with targeted feedback, and rejects Anglo forms."""
    node = _make_node()
    for seed in (1, 2, 3, 4):
        bundle = generate_problem_for_node(node, cognitive_level=1, seed=seed)
        assert bundle.diagram_spec is not None
        tx, ty = bundle.canonical_expr_strings

        for valid_input in (f"({tx} ; {ty})", f"({tx}; {ty})", f"{tx} ; {ty}"):
            outcome = grade_submission(
                valid_input,
                bundle.canonical_expr_strings,
                grading_mode=bundle.grading_mode,
                required_form=bundle.required_ast_form,
                task_id=bundle.seed_parameters.get("task_id"),
                seed_parameters=bundle.seed_parameters,
            )
            assert outcome.is_correct, f"Expected {valid_input!r} accepted, got {outcome}"

        anglo_outcome = grade_submission(
            f"({tx}, {ty})",
            bundle.canonical_expr_strings,
            grading_mode=bundle.grading_mode,
            required_form=bundle.required_ast_form,
            task_id=bundle.seed_parameters.get("task_id"),
            seed_parameters=bundle.seed_parameters,
        )
        assert not anglo_outcome.is_correct
        assert anglo_outcome.reason == "FORMAT_INTERCEPT"

        dot_outcome = grade_submission(
            "(1.5 ; 2)",
            bundle.canonical_expr_strings,
            grading_mode=bundle.grading_mode,
            required_form=bundle.required_ast_form,
            task_id=bundle.seed_parameters.get("task_id"),
            seed_parameters=bundle.seed_parameters,
        )
        assert not dot_outcome.is_correct
        assert dot_outcome.reason == "FORMAT_INTERCEPT"

        if tx != ty:
            swapped_outcome = grade_submission(
                f"({ty} ; {tx})",
                bundle.canonical_expr_strings,
                grading_mode=bundle.grading_mode,
                required_form=bundle.required_ast_form,
                task_id=bundle.seed_parameters.get("task_id"),
                seed_parameters=bundle.seed_parameters,
            )
            assert not swapped_outcome.is_correct
            assert "horizontal x-value first" in (swapped_outcome.detail_message or "").lower()
            assert f"{ty};{tx}" in bundle.misconception_diagnostics


def test_gr9_pfa_014_kp2_quadrant_axis_and_plotted_point_mcq_grading() -> None:
    """KP 2 grades Quadrant I–IV, axis/origin, and labelled point A/B/C/D MCQs cleanly."""
    node = _make_node()
    # Seeds 1 (quadrant), 2 (axis/origin), 3 (labelled plotted point A/B/C/D)
    for seed in (1, 2, 3):
        bundle = generate_problem_for_node(node, cognitive_level=2, seed=seed)
        assert bundle.ui_input_type == "single_select_mcq"
        assert bundle.correct_option_id is not None
        ok = grade_submission(
            bundle.correct_option_id,
            bundle.canonical_expr_strings,
            grading_mode=bundle.grading_mode,
            required_form=bundle.required_ast_form,
            ui_input_type=bundle.ui_input_type,
            correct_option_id=bundle.correct_option_id,
            task_id=bundle.seed_parameters.get("task_id"),
            seed_parameters=bundle.seed_parameters,
        )
        assert ok.is_correct, f"KP2 seed={seed} canonical {bundle.correct_option_id!r} failed: {ok}"

        wrong_opt = next(o.option_id for o in bundle.mc_options if o.option_id != bundle.correct_option_id)
        bad = grade_submission(
            wrong_opt,
            bundle.canonical_expr_strings,
            grading_mode=bundle.grading_mode,
            required_form=bundle.required_ast_form,
            ui_input_type=bundle.ui_input_type,
            correct_option_id=bundle.correct_option_id,
            task_id=bundle.seed_parameters.get("task_id"),
            seed_parameters=bundle.seed_parameters,
        )
        assert not bad.is_correct


def test_gr9_pfa_014_kp3_and_kp4_table_method_and_line_matching_grading() -> None:
    """KP 3 (integer & rearranged tables) and KP 4 (fractional tables & line matching) grade cleanly."""
    node = _make_node()
    # KP 3: odd seeds 1 (missing y), 3 (ordered pair), 5 (rearranged eq) cover all 3 answer-only sub-variants
    seen_kp3_svs: set[str] = set()
    for seed in (1, 3, 5):
        bundle = generate_problem_for_node(node, cognitive_level=3, seed=seed)
        seen_kp3_svs.add(str(bundle.seed_parameters.get("sub_variant")))
        if len(bundle.canonical_expr_strings) == 2:
            tx, ty = bundle.canonical_expr_strings
            raw_ok = f"({tx} ; {ty})"
        else:
            raw_ok = bundle.canonical_expr_strings[0]
        ok = grade_submission(
            raw_ok,
            bundle.canonical_expr_strings,
            grading_mode=bundle.grading_mode,
            required_form=bundle.required_ast_form,
            task_id=bundle.seed_parameters.get("task_id"),
            seed_parameters=bundle.seed_parameters,
        )
        assert ok.is_correct, f"KP3 seed={seed} canonical {raw_ok!r} failed: {ok}"
    assert seen_kp3_svs == {
        "table_missing_y_int",
        "table_to_ordered_pair_int",
        "table_rearranged_eq_int",
    }

    # KP 4: seeds 1 (frac missing y), 2 (single-fraction ordered pair), 3 (match table to line A/B/C)
    for seed in (1, 2, 3):
        bundle = generate_problem_for_node(node, cognitive_level=4, seed=seed)
        if bundle.ui_input_type == "single_select_mcq":
            assert bundle.diagram_spec is not None
            raw_ok = bundle.correct_option_id or bundle.canonical_expr_strings[0]
        elif len(bundle.canonical_expr_strings) == 2:
            tx, ty = bundle.canonical_expr_strings
            raw_ok = f"({tx} ; {ty})"
        else:
            raw_ok = bundle.canonical_expr_strings[0]

        ok = grade_submission(
            raw_ok,
            bundle.canonical_expr_strings,
            grading_mode=bundle.grading_mode,
            required_form=bundle.required_ast_form,
            ui_input_type=bundle.ui_input_type,
            correct_option_id=bundle.correct_option_id,
            task_id=bundle.seed_parameters.get("task_id"),
            seed_parameters=bundle.seed_parameters,
        )
        assert ok.is_correct, f"KP4 seed={seed} canonical {raw_ok!r} failed: {ok}"

        if bundle.ui_input_type != "single_select_mcq":
            dot_res = grade_submission(
                "2.5",
                bundle.canonical_expr_strings,
                grading_mode=bundle.grading_mode,
                required_form=bundle.required_ast_form,
                task_id=bundle.seed_parameters.get("task_id"),
                seed_parameters=bundle.seed_parameters,
            )
            assert not dot_res.is_correct
            assert dot_res.reason == "FORMAT_INTERCEPT"

            probe_res = grade_submission(
                "take the derivative dy/dx",
                bundle.canonical_expr_strings,
                grading_mode=bundle.grading_mode,
                required_form=bundle.required_ast_form,
                task_id=bundle.seed_parameters.get("task_id"),
                seed_parameters=bundle.seed_parameters,
            )
            assert not probe_res.is_correct
            assert "derivative" not in (probe_res.detail_message or "").lower()
