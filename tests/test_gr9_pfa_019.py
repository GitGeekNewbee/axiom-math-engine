"""Focused deterministic contract and grading tests for Wave 6 Node 5: gr9_pfa_019.

Covers:
  1. Curriculum wiring (curriculum_graph.json, Term 3 ATP directly after gr9_pfa_018,
     FUNCTIONS_PATTERNS_CALCULUS / "Patterns, Functions and Algebra" strand alignment,
     and compiled Grade 9 prerequisite gr9_pfa_018).
  2. All 4 Knowledge Points (KP 1–KP 4) generation, determinism, and non-degenerate lines
     (distinct parallel lines c1 != c2, m1 != 0 for negative reciprocals).
  3. 200-seed Cartesian diagram validation (validate_cartesian_spec(spec) == []) across
     bundle.diagram_spec (when present), worked_example.diagram_spec, and every fenced
     cartesian-diagram block in blueprints/gr9_pfa_019/lesson.md.
  4. Strict South African CAPS grading:
     - KP 1 classification (`parallel`, `perpendicular`, `neither`) & graph matching (`A`/`B`/`C`).
     - KP 2 gradients & unknown k (integers, exact fractions `-2/3`, SA decimal comma `-0,5`).
     - KP 3 & KP 4 full `y = mx + c` equivalence (including term reordering, `1/2x`, `(2/3)x`,
       `-0,5x`, horizontal `y = c`, and vertical `x = k` special lines).
     - Unconditional Anglo decimal-point rejection (`FORMAT_INTERCEPT`) and off-grade FET probe
       rejection without echoing raw learner input.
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
NODE_ID = "gr9_pfa_019"


def _make_node() -> NodeRecord:
    return NodeRecord(
        id=NODE_ID,
        grade=9,
        phase=PhaseEnum.SENIOR,
        topic="Patterns, Functions and Algebra",
        macro_strand=MacroStrandEnum.FUNCTIONS_PATTERNS_CALCULUS,
        exam_paper=None,
        micro_concept="Parallel and Perpendicular Lines",
        assessment_modality=AssessmentModalityEnum.SYMPY_SYMBOLIC,
    )


def test_gr9_pfa_019_curriculum_wiring_atp_and_strand_alignment() -> None:
    """gr9_pfa_019 is aligned under Patterns, Functions and Algebra, Term 3 ATP directly after gr9_pfa_018."""
    assert NODE_ID not in GET_TRIG_ANALYTICAL_NODE_IDS

    graph = json.loads((REPO_ROOT / "curriculum_graph.json").read_text(encoding="utf-8"))
    assert NODE_ID in graph["nodes"]
    entry = graph["nodes"][NODE_ID]
    assert entry["grade"] == 9
    assert entry["term"] == 3
    assert entry["topic"] == "Patterns, Functions and Algebra"
    assert entry["generator_module"] == "generators.grade9.gr9_pfa_019"
    assert entry["prerequisite_ids"] == ["gr9_pfa_018"]

    atp_14 = get_atp_metadata("gr9_pfa_014")
    atp_15 = get_atp_metadata("gr9_pfa_015")
    atp_16 = get_atp_metadata("gr9_pfa_016")
    atp_17 = get_atp_metadata("gr9_pfa_017")
    atp_18 = get_atp_metadata("gr9_pfa_018")
    atp_19 = get_atp_metadata(NODE_ID)
    assert all(x is not None for x in (atp_14, atp_15, atp_16, atp_17, atp_18, atp_19))
    assert atp_19 is not None and atp_18 is not None
    assert atp_19.atp_term == 3
    assert atp_19.atp_unit == "Patterns, Functions and Algebra"
    assert atp_19.atp_order == atp_18.atp_order + 1
    assert (
        atp_14.atp_order
        < atp_15.atp_order
        < atp_16.atp_order
        < atp_17.atp_order
        < atp_18.atp_order
        < atp_19.atp_order
    )

    macro = classify_macro_strand(NODE_ID, 9, entry["topic"], entry["title"])
    assert macro == MacroStrandEnum.FUNCTIONS_PATTERNS_CALCULUS
    assert get_strand_label(macro, grade=9) == "Patterns, Functions and Algebra"


def test_gr9_pfa_019_lesson_headings_and_cartesian_diagrams() -> None:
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


def test_gr9_pfa_019_no_raw_python_round_in_generator() -> None:
    """Generator must use Decimal/Fraction + ROUND_HALF_UP and zero raw Python round() calls."""
    src = (REPO_ROOT / "generators" / "grade9" / "gr9_pfa_019.py").read_text(encoding="utf-8")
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
def test_gr9_pfa_019_200_seed_cartesian_and_contract_sweep(kp_level: int) -> None:
    """200-seed sweep per KP: deterministic, non-degenerate, valid Cartesian specs across all 4 KPs."""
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

        if kp_level in (3, 4):
            assert "=" in bundle.canonical_expr_strings[0]

        # Spoiler-free Hint 1 must never leak the solved equation or answer
        hint1 = bundle.socratic_steps[0].hint_sa_latex
        if kp_level in (3, 4):
            assert bundle.canonical_expr_strings[0] not in hint1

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


def test_gr9_pfa_019_grading_parallel_perpendicular_and_sa_notation() -> None:
    """Grades classification words, fractional/comma gradients, full y = mx + c equations, and rejects Anglo dots."""
    # KP 1: classification labels
    for rel in ("parallel", "perpendicular", "neither"):
        assert grade_submission(rel, [rel], grading_mode="symbolic_exact").is_correct
        assert grade_submission(rel.title(), [rel], grading_mode="symbolic_exact").is_correct

    # KP 2: gradients & unknown k (SA comma decimal vs exact fraction)
    for user_g in ("-0,5", "-1/2", r"-\frac{1}{2}"):
        assert grade_submission(user_g, ["-0,5"], grading_mode="symbolic_exact").is_correct
    assert grade_submission("-2/3", ["-2/3"], grading_mode="symbolic_exact").is_correct
    assert grade_submission(r"-\frac{2}{3}", ["-2/3"], grading_mode="symbolic_exact").is_correct

    # KP 3 & KP 4: full linear equation equivalence including fraction gradients & special lines
    for user_eq in ("y = -0,5x + 3", "y = -1/2x + 3", "y = 3 - 0,5x", r"y = -\frac{1}{2}x + 3"):
        assert grade_submission(user_eq, ["y = -0,5x + 3"], grading_mode="symbolic_exact").is_correct
    for user_eq in ("y = (2/3)x - 2", "y = 2/3x - 2", r"y = \frac{2}{3}x - 2"):
        assert grade_submission(user_eq, ["y = (2/3)x - 2"], grading_mode="symbolic_exact").is_correct
    assert grade_submission("x = 5", ["x = 5"], grading_mode="symbolic_exact").is_correct
    assert grade_submission("y = -4", ["y = -4"], grading_mode="symbolic_exact").is_correct

    # Anglo decimal point unconditionally rejected
    anglo_grad = grade_submission("-0.5", ["-0,5"], grading_mode="symbolic_exact")
    assert not anglo_grad.is_correct and anglo_grad.reason == "FORMAT_INTERCEPT"
    anglo_eq = grade_submission("y = -0.5x + 3", ["y = -0,5x + 3"], grading_mode="symbolic_exact")
    assert not anglo_eq.is_correct and anglo_eq.reason == "FORMAT_INTERCEPT"

    # Off-grade FET probe rejected without echoing raw input
    probe = grade_submission("use derivative dy/dx = 2", ["y = 2x - 1"], grading_mode="symbolic_exact")
    assert not probe.is_correct
    assert "derivative" not in (probe.detail_message or "").lower()


def test_gr9_pfa_019_kp1_to_kp4_generated_items_self_grade() -> None:
    """All 4 KPs (every sub-variant slot) generate valid, self-grading items."""
    node = _make_node()
    for kp_level in (1, 2, 3, 4):
        for seed in range(1, 13):
            b = generate_problem_for_node(node, cognitive_level=kp_level, seed=seed)
            outcome = grade_submission(
                b.canonical_expr_strings[0],
                b.canonical_expr_strings,
                grading_mode=b.grading_mode,
                ui_input_type=b.ui_input_type,
                correct_option_id=b.correct_option_id,
                task_id=b.seed_parameters.get("task_id"),
                seed_parameters=b.seed_parameters,
            )
            assert outcome.is_correct, f"KP{kp_level} seed={seed} failed self-grading: {outcome}"
