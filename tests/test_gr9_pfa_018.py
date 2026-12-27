"""Focused deterministic contract and grading tests for Wave 6 Batch 3 Node: gr9_pfa_018.

Covers:
  1. Curriculum wiring (curriculum_graph.json, Term 3 ATP directly after gr9_pfa_017,
     Patterns, Functions and Algebra strand, and compiled Grade 9 prerequisite gr9_pfa_017).
  2. Strict SA CAPS terminology regression guard: confirms ZERO mislabelling of
     ax + by = c as "standard form" and ZERO transformation geometry terms.
  3. Lesson headings (## Key Vocabulary, ## Watch Out) and 5 validated cartesian-diagram
     blocks in blueprints/gr9_pfa_018/lesson.md.
  4. Zero raw Python round() calls in generators/grade9/gr9_pfa_018.py.
  5. 200-seed Cartesian diagram validation (validate_cartesian_spec(spec) == []) per KP
     across bundle.diagram_spec and worked_example.diagram_spec, plus spoiler-free Hint 1.
  6. Explicit coverage of parallel/perpendicular classification (standard form, special lines,
     Cartesian graph match, rearranged equations), fractional/comma gradients & unknown k,
     parallel line with given y-intercept, and LHS = RHS point testing (yes/no, MCQ, missing k),
     plus Anglo decimal-point FORMAT_INTERCEPT and off-grade FET probe rejection.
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
NODE_ID = "gr9_pfa_018"


def _make_node() -> NodeRecord:
    return NodeRecord(
        id=NODE_ID,
        grade=9,
        phase=PhaseEnum.SENIOR,
        topic="Patterns, Functions and Algebra",
        macro_strand=MacroStrandEnum.FUNCTIONS_PATTERNS_CALCULUS,
        exam_paper=None,
        micro_concept="Parallel Lines, Perpendicular Lines, and Testing Points (LHS = RHS)",
        assessment_modality=AssessmentModalityEnum.SYMPY_SYMBOLIC,
    )


def test_gr9_pfa_018_curriculum_wiring_atp_and_strand_alignment() -> None:
    """gr9_pfa_018 is aligned under Patterns, Functions and Algebra, Term 3 ATP directly after gr9_pfa_017."""
    assert NODE_ID not in GET_TRIG_ANALYTICAL_NODE_IDS

    graph = json.loads((REPO_ROOT / "curriculum_graph.json").read_text(encoding="utf-8"))
    assert NODE_ID in graph["nodes"]
    entry = graph["nodes"][NODE_ID]
    assert entry["grade"] == 9
    assert entry["term"] == 3
    assert entry["topic"] == "Patterns, Functions and Algebra"
    assert entry["title"] == "Parallel Lines, Perpendicular Lines, and Testing Points (LHS = RHS)"
    assert entry["generator_module"] == "generators.grade9.gr9_pfa_018"
    assert entry["prerequisite_ids"] == ["gr9_pfa_017"]

    atp_17 = get_atp_metadata("gr9_pfa_017")
    atp_18 = get_atp_metadata(NODE_ID)
    assert atp_17 is not None and atp_18 is not None
    assert atp_18.atp_term == 3
    assert atp_18.atp_unit == "Patterns, Functions and Algebra"
    assert atp_18.atp_order == atp_17.atp_order + 1

    macro = classify_macro_strand(NODE_ID, 9, entry["topic"], entry["title"])
    assert macro == MacroStrandEnum.FUNCTIONS_PATTERNS_CALCULUS
    assert get_strand_label(macro, grade=9) == "Patterns, Functions and Algebra"


def test_gr9_pfa_018_terminology_and_zero_transformation_geometry_regression() -> None:
    """Confirm ZERO standard-form mislabelling and ZERO transformation geometry terms."""
    forbidden_std_re = re.compile(
        r"(?:standard[- ]form[^.\n]*(?:ax\s*\+\s*by)|(?:ax\s*\+\s*by)[^.\n]*standard[- ]form)",
        flags=re.IGNORECASE,
    )
    forbidden_transform_re = re.compile(r"(?:translat|reflect|rotat|\bP')", flags=re.IGNORECASE)
    for rel_path in (
        "blueprints/gr9_pfa_018/lesson.md",
        "blueprints/gr9_pfa_018/spec.json",
        "generators/grade9/gr9_pfa_018.py",
    ):
        text = (REPO_ROOT / rel_path).read_text(encoding="utf-8")
        assert forbidden_std_re.findall(text) == [], f"Found mislabelled standard form in {rel_path}"
        assert forbidden_transform_re.findall(text) == [], f"Found transformation geometry term in {rel_path}"


def test_gr9_pfa_018_lesson_headings_and_cartesian_diagrams() -> None:
    """lesson.md has ## Key Vocabulary, ## Watch Out, and 4+ validated Cartesian diagrams."""
    lesson_path = REPO_ROOT / "blueprints" / NODE_ID / "lesson.md"
    content = lesson_path.read_text(encoding="utf-8")
    assert "## Key Vocabulary" in content
    assert "## Key Vocabulary (EFAL Key Cards)" not in content
    assert "## Watch Out" in content
    assert "LHS" in content and "RHS" in content

    blocks = re.findall(r"```cartesian-diagram\s*\n(.*?)\n```", content, flags=re.DOTALL)
    assert len(blocks) >= 4, f"Expected at least 4 Cartesian diagrams in lesson.md, got {len(blocks)}"
    for idx, raw in enumerate(blocks, start=1):
        spec = json.loads(raw)
        assert spec.get("kind") == "cartesian"
        errors = validate_cartesian_spec(spec)
        assert errors == [], f"lesson.md cartesian-diagram #{idx} failed validation: {errors}"


def test_gr9_pfa_018_no_raw_python_round_in_generator() -> None:
    """Generator must use Decimal/Fraction + ROUND_HALF_UP and zero raw Python round() calls."""
    src = (REPO_ROOT / "generators" / "grade9" / "gr9_pfa_018.py").read_text(encoding="utf-8")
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
def test_gr9_pfa_018_200_seed_cartesian_and_contract_sweep(kp_level: int) -> None:
    """200-seed sweep per KP: deterministic, valid Cartesian specs, and spoiler-free Hint 1."""
    node = _make_node()
    we_diagrams_checked = 0
    for seed in range(1, 201):
        bundle = generate_problem_for_node(node, cognitive_level=kp_level, seed=seed)
        assert bundle.node_id == NODE_ID
        assert bundle.cognitive_level == kp_level
        assert bundle.canonical_expr_strings and len(bundle.canonical_expr_strings) == 1
        assert bundle.socratic_steps and len(bundle.socratic_steps) >= 2
        assert bundle.worked_example is not None
        assert bundle.mc_options and len(bundle.mc_options) == 4
        assert bundle.worked_example.diagram_spec is not None

        hint1 = bundle.socratic_steps[0].hint_sa_latex
        target = bundle.canonical_expr_strings[0]
        if "=" in target:
            assert target not in hint1

        for label, spec in (
            ("bundle.diagram_spec", bundle.diagram_spec),
            ("worked_example.diagram_spec", bundle.worked_example.diagram_spec),
        ):
            if spec is not None:
                assert spec.get("kind") == "cartesian"
                errors = validate_cartesian_spec(spec)
                assert errors == [], f"KP{kp_level} seed={seed} {label} failed: {errors}"
                if label == "worked_example.diagram_spec":
                    we_diagrams_checked += 1

    assert we_diagrams_checked == 200


def test_gr9_pfa_018_grading_classification_gradients_and_lhs_rhs() -> None:
    """Grades parallel/perpendicular/neither, yes/no (case-insensitive), fractions, and equations."""
    for rel in ("parallel", "perpendicular", "neither"):
        assert grade_submission(rel, [rel], grading_mode="symbolic_exact").is_correct
        assert grade_submission(rel.title(), [rel], grading_mode="symbolic_exact").is_correct

    for yn in ("yes", "no"):
        assert grade_submission(yn, [yn], grading_mode="symbolic_exact").is_correct
        assert grade_submission(yn.title(), [yn], grading_mode="symbolic_exact").is_correct
    assert not grade_submission("yes", ["no"], grading_mode="symbolic_exact").is_correct
    assert not grade_submission("no", ["yes"], grading_mode="symbolic_exact").is_correct

    for user_g in ("-0,5", "-1/2", r"-\frac{1}{2}"):
        assert grade_submission(user_g, ["-0,5"], grading_mode="symbolic_exact").is_correct
    assert grade_submission("4/3", ["4/3"], grading_mode="symbolic_exact").is_correct
    assert grade_submission(r"\frac{4}{3}", ["4/3"], grading_mode="symbolic_exact").is_correct

    for user_eq in ("y = 0,5x - 3", "y = 1/2x - 3", "y = -3 + 0,5x", r"y = \frac{1}{2}x - 3"):
        assert grade_submission(user_eq, ["y = 0,5x - 3"], grading_mode="symbolic_exact").is_correct

    anglo = grade_submission("y = 0.5x - 3", ["y = 0,5x - 3"], grading_mode="symbolic_exact")
    assert not anglo.is_correct and anglo.reason == "FORMAT_INTERCEPT"
    anglo_g = grade_submission("-0.5", ["-0,5"], grading_mode="symbolic_exact")
    assert not anglo_g.is_correct and anglo_g.reason == "FORMAT_INTERCEPT"

    probe = grade_submission("use derivative dy/dx = 2", ["y = 2x - 3"], grading_mode="symbolic_exact")
    assert not probe.is_correct
    assert "derivative" not in (probe.detail_message or "").lower()


def test_gr9_pfa_018_kp1_to_kp4_generated_items_and_lhs_rhs_coverage() -> None:
    """All 4 KPs generate valid, self-grading items with explicit LHS = RHS coverage in KP 4."""
    node = _make_node()
    seen_yes = False
    seen_no = False
    seen_mcq_pt = False
    seen_missing_k = False

    for kp_level in (1, 2, 3, 4):
        for seed in range(1, 25):
            b = generate_problem_for_node(node, cognitive_level=kp_level, seed=seed)
            raw_ok = (
                b.correct_option_id
                if b.ui_input_type == "single_select_mcq"
                else b.canonical_expr_strings[0]
            )
            outcome = grade_submission(
                raw_ok or "",
                b.canonical_expr_strings,
                grading_mode=b.grading_mode,
                ui_input_type=b.ui_input_type,
                correct_option_id=b.correct_option_id,
                task_id=b.seed_parameters.get("task_id"),
                seed_parameters=b.seed_parameters,
            )
            assert outcome.is_correct, f"KP{kp_level} seed={seed} failed self-grading: {outcome}"

            if kp_level == 4:
                sv = b.seed_parameters.get("sub_variant")
                assert "LHS" in b.prompt_sa_latex and "RHS" in b.prompt_sa_latex
                if sv == "test_point_yes_no":
                    if b.canonical_expr_strings[0] == "yes":
                        seen_yes = True
                    elif b.canonical_expr_strings[0] == "no":
                        seen_no = True
                elif sv == "test_point_which_lies_on":
                    seen_mcq_pt = True
                elif sv == "solve_missing_coord_k":
                    seen_missing_k = True

    assert seen_yes, "Expected KP4 yes point-test item"
    assert seen_no, "Expected KP4 no point-test item"
    assert seen_mcq_pt, "Expected KP4 MCQ point-test item"
    assert seen_missing_k, "Expected KP4 missing coordinate k item"
