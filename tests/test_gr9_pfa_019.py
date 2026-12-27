"""Focused deterministic contract and grading tests for Wave 6 Batch 3 Capstone Node: gr9_pfa_019.

Covers:
  1. Curriculum wiring (curriculum_graph.json, Term 3 ATP directly after gr9_pfa_018,
     Patterns, Functions and Algebra strand, and compiled Grade 9 prerequisite gr9_pfa_018).
  2. Strict SA CAPS terminology regression guard: confirms ZERO mislabelling of
     ax + by = c as "standard form" and ZERO transformation geometry terms.
  3. Lesson headings (## Key Vocabulary, ## Watch Out) and 5 validated cartesian-diagram
     blocks in blueprints/gr9_pfa_019/lesson.md (including integrated multi-line graph).
  4. Zero raw Python round() calls in generators/grade9/gr9_pfa_019.py.
  5. 200-seed Cartesian diagram validation (validate_cartesian_spec(spec) == []) per KP
     across bundle.diagram_spec and worked_example.diagram_spec, plus spoiler-free Hint 1.
  6. Explicit coverage of Method 1 (graph/intercepts), Method 2 (gradient + point),
     Method 3 (two points & 4-column table), and KP 4 Capstone (parallel/perpendicular
     through a point + integrated multi-line exam graph equation of g & intercept A),
     linear equation equivalence, Anglo decimal-point FORMAT_INTERCEPT, and FET probe rejection.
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
        micro_concept="Determining the Equation of a Straight Line",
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
    assert entry["title"] == "Determining the Equation of a Straight Line"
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


def test_gr9_pfa_019_terminology_and_zero_transformation_geometry_regression() -> None:
    """Confirm ZERO standard-form mislabelling and ZERO transformation geometry terms."""
    forbidden_std_re = re.compile(
        r"(?:standard[- ]form[^.\n]*(?:ax\s*\+\s*by)|(?:ax\s*\+\s*by)[^.\n]*standard[- ]form)",
        flags=re.IGNORECASE,
    )
    forbidden_transform_re = re.compile(r"(?:translat|reflect|rotat|\bP')", flags=re.IGNORECASE)
    for rel_path in (
        "blueprints/gr9_pfa_019/lesson.md",
        "blueprints/gr9_pfa_019/spec.json",
        "generators/grade9/gr9_pfa_019.py",
    ):
        text = (REPO_ROOT / rel_path).read_text(encoding="utf-8")
        assert forbidden_std_re.findall(text) == [], f"Found mislabelled standard form in {rel_path}"
        assert forbidden_transform_re.findall(text) == [], f"Found transformation geometry term in {rel_path}"


def test_gr9_pfa_019_lesson_headings_and_cartesian_diagrams() -> None:
    """lesson.md has ## Key Vocabulary, ## Watch Out, and 5 validated Cartesian diagrams."""
    lesson_path = REPO_ROOT / "blueprints" / NODE_ID / "lesson.md"
    content = lesson_path.read_text(encoding="utf-8")
    assert "## Key Vocabulary" in content
    assert "## Key Vocabulary (EFAL Key Cards)" not in content
    assert "## Watch Out" in content

    blocks = re.findall(r"```cartesian-diagram\s*\n(.*?)\n```", content, flags=re.DOTALL)
    assert len(blocks) >= 5, f"Expected at least 5 Cartesian diagrams in lesson.md, got {len(blocks)}"
    found_multiline = False
    for idx, raw in enumerate(blocks, start=1):
        spec = json.loads(raw)
        assert spec.get("kind") == "cartesian"
        errors = validate_cartesian_spec(spec)
        assert errors == [], f"lesson.md cartesian-diagram #{idx} failed validation: {errors}"
        if len(spec.get("lines", [])) >= 3:
            found_multiline = True
    assert found_multiline, "Expected an integrated multi-line Cartesian diagram (3+ lines) in lesson.md"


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
    """200-seed sweep per KP: deterministic, valid Cartesian specs, and spoiler-free Hint 1."""
    node = _make_node()
    we_diagrams_checked = 0
    for seed in range(1, 201):
        bundle = generate_problem_for_node(node, cognitive_level=kp_level, seed=seed)
        assert bundle.node_id == NODE_ID
        assert bundle.cognitive_level == kp_level
        assert bundle.canonical_expr_strings
        assert bundle.socratic_steps and len(bundle.socratic_steps) >= 2
        assert bundle.worked_example is not None
        assert bundle.mc_options and len(bundle.mc_options) == 4
        assert bundle.worked_example.diagram_spec is not None

        if kp_level == 1:
            assert bundle.diagram_spec is not None

        hint1 = bundle.socratic_steps[0].hint_sa_latex
        if len(bundle.canonical_expr_strings) == 1 and "=" in bundle.canonical_expr_strings[0]:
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


def test_gr9_pfa_019_linear_equation_equivalence_and_sa_notation() -> None:
    """Grades full y = mx + c equivalence, fraction shorthand, special lines, and rejects Anglo dots."""
    for user_eq in ("y = 2x - 3", "y = -3 + 2x", "2x - 3 = y"):
        assert grade_submission(user_eq, ["y = 2x - 3"], grading_mode="symbolic_exact").is_correct

    for user_eq in (
        "y = 0,5x + 1",
        "y = 1/2x + 1",
        "y = (1/2)x + 1",
        r"y = \frac{1}{2}x + 1",
        "y = 1 + 0,5x",
    ):
        assert grade_submission(user_eq, ["y = 0,5x + 1"], grading_mode="symbolic_exact").is_correct

    for user_eq in ("y = (2/3)x - 2", "y = 2/3x - 2", r"y = \frac{2}{3}x - 2"):
        assert grade_submission(user_eq, ["y = (2/3)x - 2"], grading_mode="symbolic_exact").is_correct

    assert grade_submission("x = 5", ["x = 5"], grading_mode="symbolic_exact").is_correct
    assert grade_submission("y = -4", ["y = -4"], grading_mode="symbolic_exact").is_correct

    anglo = grade_submission("y = 0.5x + 1", ["y = 0,5x + 1"], grading_mode="symbolic_exact")
    assert not anglo.is_correct and anglo.reason == "FORMAT_INTERCEPT"

    probe = grade_submission("use derivative dy/dx = 2", ["y = 2x - 3"], grading_mode="symbolic_exact")
    assert not probe.is_correct
    assert "derivative" not in (probe.detail_message or "").lower()


def test_gr9_pfa_019_all_methods_par_perp_and_multiline_coverage() -> None:
    """Verifies Method 1-3, table of values, parallel/perpendicular through point, and integrated multi-line graph."""
    node = _make_node()
    seen_table = False
    seen_par = False
    seen_perp = False
    seen_multiline_eq = False
    seen_multiline_int = False

    for kp_level in (1, 2, 3, 4):
        for seed in range(1, 21):
            b = generate_problem_for_node(node, cognitive_level=kp_level, seed=seed)
            sv = b.seed_parameters.get("sub_variant")
            if len(b.canonical_expr_strings) == 2:
                tx, ty = b.canonical_expr_strings
                raw_ok = f"({tx} ; {ty})"
            else:
                raw_ok = b.canonical_expr_strings[0]

            outcome = grade_submission(
                raw_ok,
                b.canonical_expr_strings,
                grading_mode=b.grading_mode,
                task_id=b.seed_parameters.get("task_id"),
                seed_parameters=b.seed_parameters,
            )
            assert outcome.is_correct, f"KP{kp_level} seed={seed} ({sv}) failed self-grading: {outcome}"

            if sv == "method3_table_of_values":
                assert "| $x$ (input) |" in b.prompt_sa_latex
                seen_table = True
            elif sv == "capstone_parallel_through_pt":
                seen_par = True
            elif sv == "capstone_perp_through_pt":
                seen_perp = True
            elif sv == "capstone_multiline_eq_g":
                assert b.diagram_spec is not None and len(b.diagram_spec["lines"]) == 3
                seen_multiline_eq = True
            elif sv == "capstone_multiline_intercept_a":
                assert b.diagram_spec is not None and len(b.diagram_spec["lines"]) == 3
                tx, ty = b.canonical_expr_strings
                anglo_coord = grade_submission(
                    f"({tx}, {ty})",
                    b.canonical_expr_strings,
                    grading_mode=b.grading_mode,
                    task_id=b.seed_parameters.get("task_id"),
                    seed_parameters=b.seed_parameters,
                )
                assert not anglo_coord.is_correct and anglo_coord.reason == "FORMAT_INTERCEPT"
                seen_multiline_int = True

    assert seen_table, "Expected Method 3 table of values item"
    assert seen_par, "Expected KP4 parallel line through point item"
    assert seen_perp, "Expected KP4 perpendicular line through point item"
    assert seen_multiline_eq, "Expected KP4 integrated multi-line equation of g item"
    assert seen_multiline_int, "Expected KP4 integrated multi-line intercept A item"
