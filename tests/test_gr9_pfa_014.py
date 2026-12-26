"""Focused deterministic contract and grading tests for Wave 6 Entry Bridge Node: gr9_pfa_014.

Covers:
  1. Curriculum wiring (curriculum_graph.json, Term 3 ATP directly before gr9_pfa_015 and
     gr9_pfa_016, FUNCTIONS_PATTERNS_CALCULUS / "Patterns, Functions and Algebra" strand,
     prerequisites gr9_fnc_001 & gr9_fnc_002, and unlocks gr9_pfa_015 & gr9_pfa_016).
  2. All 4 Knowledge Points (KP 1–KP 4) generation, determinism, and zero degenerate points.
  3. 200-seed Cartesian diagram validation (validate_cartesian_spec(spec) == []) across
     bundle.diagram_spec, worked_example.diagram_spec, and every fenced cartesian-diagram
     block in blueprints/gr9_pfa_014/lesson.md.
  4. Strict South African CAPS grading:
     - Accepts (x ; y) semicolon coordinate pairs, decimal commas (1,5 / -2,5), and letter MCQs.
     - Explicitly catches swapped (y ; x) coordinates with targeted horizontal-first feedback.
     - Unconditionally rejects Anglo decimal points (1.5) and Anglo coordinate commas (2, 3)
       with FORMAT_INTERCEPT.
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
NODE_ID = "gr9_pfa_014"


def _make_node() -> NodeRecord:
    return NodeRecord(
        id=NODE_ID,
        grade=9,
        phase=PhaseEnum.SENIOR,
        topic="Patterns, Functions and Algebra",
        macro_strand=MacroStrandEnum.FUNCTIONS_PATTERNS_CALCULUS,
        exam_paper=None,
        micro_concept="Plotting Coordinates From Tables on the Cartesian Plane",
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
    assert entry["generator_module"] == "generators.grade9.gr9_pfa_014"
    assert set(entry["prerequisite_ids"]) == {"gr9_fnc_001", "gr9_fnc_002"}
    assert set(entry["unlocks"]) == {"gr9_pfa_015", "gr9_pfa_016"}

    # Confirm gr9_pfa_015 and gr9_pfa_016 both require gr9_pfa_014
    assert "gr9_pfa_014" in graph["nodes"]["gr9_pfa_015"]["prerequisite_ids"]
    assert "gr9_pfa_014" in graph["nodes"]["gr9_pfa_016"]["prerequisite_ids"]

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


def test_gr9_pfa_014_lesson_headings_and_cartesian_diagrams() -> None:
    """lesson.md has ## Key Vocabulary and every fenced cartesian-diagram passes validate_cartesian_spec."""
    lesson_path = REPO_ROOT / "blueprints" / NODE_ID / "lesson.md"
    content = lesson_path.read_text(encoding="utf-8")
    assert "## Key Vocabulary" in content
    assert "## Key Vocabulary (EFAL Key Cards)" not in content

    blocks = re.findall(r"```cartesian-diagram\s*\n(.*?)\n```", content, flags=re.DOTALL)
    assert len(blocks) >= 4, f"Expected at least 4 Cartesian diagrams in lesson.md, got {len(blocks)}"
    for idx, raw in enumerate(blocks, start=1):
        spec = json.loads(raw)
        assert spec.get("kind") == "cartesian"
        errors = validate_cartesian_spec(spec)
        assert errors == [], f"lesson.md cartesian-diagram #{idx} failed validation: {errors}"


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

        # Hint 1 must never reveal exact coordinate answer verbatim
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

        # Anglo comma pair rejected with FORMAT_INTERCEPT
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

        # Anglo decimal point inside coordinate pair rejected with FORMAT_INTERCEPT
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

        # Swapped (y ; x) explicitly caught with targeted horizontal-first feedback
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


def test_gr9_pfa_014_kp2_table_decimal_comma_and_ordered_pair_grading() -> None:
    """KP 2 accepts SA decimal commas and (x ; y) ordered pairs, and rejects Anglo decimal points."""
    node = _make_node()
    # Seed 1: table_missing_y_int; Seed 2: table_to_ordered_pair; Seed 3: table_missing_y_half
    b_int = generate_problem_for_node(node, cognitive_level=2, seed=1)
    assert len(b_int.canonical_expr_strings) == 1
    assert grade_submission(
        b_int.canonical_expr_strings[0],
        b_int.canonical_expr_strings,
        grading_mode=b_int.grading_mode,
        required_form=b_int.required_ast_form,
        task_id=b_int.seed_parameters.get("task_id"),
        seed_parameters=b_int.seed_parameters,
    ).is_correct

    b_pair = generate_problem_for_node(node, cognitive_level=2, seed=2)
    assert len(b_pair.canonical_expr_strings) == 2
    tx, ty = b_pair.canonical_expr_strings
    assert grade_submission(
        f"({tx} ; {ty})",
        b_pair.canonical_expr_strings,
        grading_mode=b_pair.grading_mode,
        required_form=b_pair.required_ast_form,
        task_id=b_pair.seed_parameters.get("task_id"),
        seed_parameters=b_pair.seed_parameters,
    ).is_correct
    swapped = grade_submission(
        f"({ty} ; {tx})",
        b_pair.canonical_expr_strings,
        grading_mode=b_pair.grading_mode,
        required_form=b_pair.required_ast_form,
        task_id=b_pair.seed_parameters.get("task_id"),
        seed_parameters=b_pair.seed_parameters,
    )
    assert not swapped.is_correct
    assert "horizontal x-value first" in (swapped.detail_message or "").lower()

    b_half = generate_problem_for_node(node, cognitive_level=2, seed=3)
    ans_half = b_half.canonical_expr_strings[0]
    assert "," in ans_half, f"Expected decimal-comma answer on KP2 seed=3, got {ans_half!r}"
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
    assert not dot_res.is_correct
    assert dot_res.reason == "FORMAT_INTERCEPT"


def test_gr9_pfa_014_kp3_and_kp4_grading_mcq_translation_and_invalid_inputs() -> None:
    """KP 3 (table-graph & point letter MCQ) and KP 4 (missing k & translation) grade cleanly."""
    node = _make_node()
    # KP 3: seeds 1 (missing table y), 2 (coord for domain x), 3 (identify letter A/B/C/D)
    for seed in (1, 2, 3):
        bundle = generate_problem_for_node(node, cognitive_level=3, seed=seed)
        assert bundle.diagram_spec is not None
        if len(bundle.canonical_expr_strings) == 2:
            raw_ok = f"({bundle.canonical_expr_strings[0]} ; {bundle.canonical_expr_strings[1]})"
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
        assert ok.is_correct, f"KP3 seed={seed} canonical {raw_ok!r} failed: {ok}"

    # KP 4: seeds 1 (missing x), 2 (missing y), 3 (translation on plane)
    for seed in (1, 2, 3):
        bundle = generate_problem_for_node(node, cognitive_level=4, seed=seed)
        if len(bundle.canonical_expr_strings) == 2:
            tx, ty = bundle.canonical_expr_strings
            raw_ok = f"({tx} ; {ty})"
            assert bundle.diagram_spec is not None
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
        assert ok.is_correct, f"KP4 seed={seed} canonical {raw_ok!r} failed: {ok}"

        # Anglo decimal point always rejected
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

        # Off-grade FET probe rejected cleanly without echoing raw input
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
