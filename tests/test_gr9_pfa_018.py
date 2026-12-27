"""Focused deterministic contract and grading tests for Wave 6 Node 4: gr9_pfa_018.

Covers:
  1. Curriculum wiring (curriculum_graph.json, Term 3 ATP directly after gr9_pfa_017,
     FUNCTIONS_PATTERNS_CALCULUS / "Patterns, Functions and Algebra" strand alignment,
     and compiled Grade 9 prerequisites gr9_pfa_016 & gr9_pfa_017).
  2. All 4 Knowledge Points (KP 1–KP 4) generation, determinism, and non-degenerate lines.
  3. 200-seed Cartesian diagram validation (validate_cartesian_spec(spec) == []) across
     bundle.diagram_spec (when present), worked_example.diagram_spec, and every fenced
     cartesian-diagram block in blueprints/gr9_pfa_018/lesson.md.
  4. Strict South African CAPS straight-line equation grading:
     - Full y = mx + c equivalence: y = 2x - 3 vs y = -3 + 2x, y = -x + 4, y = -3x.
     - Half-integer / fraction gradients: y = 0,5x + 1 vs y = 1/2x + 1 vs y = (1/2)x + 1.
     - Horizontal (y = c) and vertical (x = k) special lines and variable-swap rejection.
     - Unconditional rejection of Anglo decimal points (y = 0.5x + 1) with FORMAT_INTERCEPT.
     - Targeted spoiler-free rejection of swapped m/c, wrong sign on m or c, and missing y = / x =.
     - Off-grade FET probes rejected cleanly without echoing raw learner input.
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
NODE_ID = "gr9_pfa_018"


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


def test_gr9_pfa_018_curriculum_wiring_atp_and_strand_alignment() -> None:
    """gr9_pfa_018 is aligned under Patterns, Functions and Algebra, Term 3 ATP directly after gr9_pfa_017."""
    assert NODE_ID not in GET_TRIG_ANALYTICAL_NODE_IDS

    graph = json.loads((REPO_ROOT / "curriculum_graph.json").read_text(encoding="utf-8"))
    assert NODE_ID in graph["nodes"]
    entry = graph["nodes"][NODE_ID]
    assert entry["grade"] == 9
    assert entry["term"] == 3
    assert entry["topic"] == "Patterns, Functions and Algebra"
    assert entry["generator_module"] == "generators.grade9.gr9_pfa_018"
    assert set(entry["prerequisite_ids"]) == {"gr9_pfa_016", "gr9_pfa_017"}

    atp_14 = get_atp_metadata("gr9_pfa_014")
    atp_15 = get_atp_metadata("gr9_pfa_015")
    atp_16 = get_atp_metadata("gr9_pfa_016")
    atp_17 = get_atp_metadata("gr9_pfa_017")
    atp_18 = get_atp_metadata(NODE_ID)
    assert all(x is not None for x in (atp_14, atp_15, atp_16, atp_17, atp_18))
    assert atp_18 is not None and atp_17 is not None
    assert atp_18.atp_term == 3
    assert atp_18.atp_unit == "Patterns, Functions and Algebra"
    assert atp_18.atp_order == atp_17.atp_order + 1
    assert atp_14.atp_order < atp_15.atp_order < atp_16.atp_order < atp_17.atp_order < atp_18.atp_order

    macro = classify_macro_strand(NODE_ID, 9, entry["topic"], entry["title"])
    assert macro == MacroStrandEnum.FUNCTIONS_PATTERNS_CALCULUS
    assert get_strand_label(macro, grade=9) == "Patterns, Functions and Algebra"


def test_gr9_pfa_018_lesson_headings_and_cartesian_diagrams() -> None:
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
    """200-seed sweep per KP: deterministic, non-degenerate, valid Cartesian specs across all 4 KPs."""
    node = _make_node()
    we_diagrams_checked = 0
    for seed in range(1, 201):
        bundle = generate_problem_for_node(node, cognitive_level=kp_level, seed=seed)
        assert bundle.node_id == NODE_ID
        assert bundle.cognitive_level == kp_level
        assert bundle.canonical_expr_strings and len(bundle.canonical_expr_strings) == 1
        assert "=" in bundle.canonical_expr_strings[0]
        assert bundle.socratic_steps and len(bundle.socratic_steps) >= 2
        assert bundle.worked_example is not None
        assert bundle.mc_options and len(bundle.mc_options) == 4
        assert bundle.worked_example.diagram_spec is not None

        # KP 1 always has a Cartesian diagram on the practice problem
        if kp_level == 1:
            assert bundle.diagram_spec is not None

        # Spoiler-free Hint 1 must never contain the canonical equation answer
        hint1 = bundle.socratic_steps[0].hint_sa_latex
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


def test_gr9_pfa_018_linear_equation_equivalence_and_fraction_shorthand() -> None:
    """Grades full y = mx + c equivalence, term reordering, half-integer/fraction shorthand, and origin lines."""
    # Reordered terms: y = -3 + 2x equivalent to y = 2x - 3
    for user_eq in ("y = 2x - 3", "y = -3 + 2x", "2x - 3 = y"):
        assert grade_submission(user_eq, ["y = 2x - 3"], grading_mode="symbolic_exact").is_correct

    # Half-integer SA decimal comma, fraction shorthand 1/2x, parenthesised (1/2)x, LaTeX \frac{1}{2}x
    for user_eq in (
        "y = 0,5x + 1",
        "y = 1/2x + 1",
        "y = (1/2)x + 1",
        r"y = \frac{1}{2}x + 1",
        "y = 1 + 0,5x",
    ):
        assert grade_submission(user_eq, ["y = 0,5x + 1"], grading_mode="symbolic_exact").is_correct

    # Negative unit and origin lines
    assert grade_submission("y = -x + 4", ["y = -x + 4"], grading_mode="symbolic_exact").is_correct
    assert grade_submission("y = 4 - x", ["y = -x + 4"], grading_mode="symbolic_exact").is_correct
    assert grade_submission("y = -3x", ["y = -3x"], grading_mode="symbolic_exact").is_correct

    # Rational 1/(2x) is NOT falsely accepted as (1/2)x
    assert not grade_submission("y = 1/(2x) + 1", ["y = 0,5x + 1"], grading_mode="symbolic_exact").is_correct


def test_gr9_pfa_018_rejects_anglo_dot_swapped_mc_sign_slips_and_missing_equals() -> None:
    """Rejects Anglo decimal points, swapped m/c, sign errors, missing y = / x =, and off-grade FET probes."""
    # Anglo decimal point -> FORMAT_INTERCEPT
    anglo = grade_submission("y = 0.5x + 1", ["y = 0,5x + 1"], grading_mode="symbolic_exact")
    assert not anglo.is_correct and anglo.reason == "FORMAT_INTERCEPT"

    # Swapped m and c -> targeted spoiler-free feedback
    swapped = grade_submission("y = -3x + 2", ["y = 2x - 3"], grading_mode="symbolic_exact")
    assert not swapped.is_correct
    assert "gradient" in (swapped.detail_message or "").lower()
    assert "y-intercept" in (swapped.detail_message or "").lower()

    # Wrong sign on m
    wrong_m_sign = grade_submission("y = -2x - 3", ["y = 2x - 3"], grading_mode="symbolic_exact")
    assert not wrong_m_sign.is_correct
    assert "sign" in (wrong_m_sign.detail_message or "").lower()

    # Wrong sign on c
    wrong_c_sign = grade_submission("y = 2x + 3", ["y = 2x - 3"], grading_mode="symbolic_exact")
    assert not wrong_c_sign.is_correct
    assert "sign" in (wrong_c_sign.detail_message or "").lower()

    # Missing y =
    missing_eq = grade_submission("2x - 3", ["y = 2x - 3"], grading_mode="symbolic_exact")
    assert not missing_eq.is_correct
    assert "equation" in (missing_eq.detail_message or "").lower()

    # Off-grade FET probe rejected without echoing raw learner input
    probe = grade_submission("use derivative dy/dx = 2", ["y = 2x - 3"], grading_mode="symbolic_exact")
    assert not probe.is_correct
    assert "derivative" not in (probe.detail_message or "").lower()


def test_gr9_pfa_018_kp1_to_kp4_generated_items_and_special_lines() -> None:
    """All 4 KPs generate valid, self-grading equations including special horizontal/vertical lines."""
    node = _make_node()

    # KP 1: graph_int_yint (seed 1), graph_origin_line (seed 2), graph_half_grad (seed 3)
    for seed in (1, 2, 3):
        b = generate_problem_for_node(node, cognitive_level=1, seed=seed)
        assert b.diagram_spec is not None
        assert grade_submission(
            b.canonical_expr_strings[0],
            b.canonical_expr_strings,
            grading_mode=b.grading_mode,
            task_id=b.seed_parameters.get("task_id"),
            seed_parameters=b.seed_parameters,
        ).is_correct

    # KP 2: grad_point_int (seed 1), grad_point_half (seed 2)
    for seed in (1, 2):
        b = generate_problem_for_node(node, cognitive_level=2, seed=seed)
        assert grade_submission(
            b.canonical_expr_strings[0],
            b.canonical_expr_strings,
            grading_mode=b.grading_mode,
            task_id=b.seed_parameters.get("task_id"),
            seed_parameters=b.seed_parameters,
        ).is_correct

    # KP 3: two_points_int (seed 1), table_of_values (seed 2), two_points_half (seed 3)
    for seed in (1, 2, 3):
        b = generate_problem_for_node(node, cognitive_level=3, seed=seed)
        if seed == 2:
            assert "| $x$ (input) |" in b.prompt_sa_latex
        assert grade_submission(
            b.canonical_expr_strings[0],
            b.canonical_expr_strings,
            grading_mode=b.grading_mode,
            task_id=b.seed_parameters.get("task_id"),
            seed_parameters=b.seed_parameters,
        ).is_correct

    # KP 4: special_line_verbal (1), special_line_diagram (2), two_intercepts_diagram (3), unlabelled_yint_graph (4)
    for seed in (1, 2, 3, 4):
        b = generate_problem_for_node(node, cognitive_level=4, seed=seed)
        ans = b.canonical_expr_strings[0]
        assert grade_submission(
            ans,
            b.canonical_expr_strings,
            grading_mode=b.grading_mode,
            task_id=b.seed_parameters.get("task_id"),
            seed_parameters=b.seed_parameters,
        ).is_correct
        if seed in (1, 2):
            swapped_var = ans.replace("y", "x") if ans.startswith("y") else ans.replace("x", "y")
            wrong = grade_submission(
                swapped_var,
                b.canonical_expr_strings,
                grading_mode=b.grading_mode,
                task_id=b.seed_parameters.get("task_id"),
                seed_parameters=b.seed_parameters,
            )
            assert not wrong.is_correct
            assert "horizontal" in (wrong.detail_message or "").lower()
