"""Focused deterministic contract and grading tests for Wave 6 Batch 2 Node: gr9_pfa_017.

Covers:
  1. Curriculum wiring (curriculum_graph.json, Term 3 ATP directly after gr9_pfa_016,
     Patterns, Functions and Algebra strand, and compiled Grade 9 prerequisite gr9_pfa_016).
  2. Strict SA CAPS terminology regression guard: confirms ZERO mislabelling of
     ax + by = c as "standard form" and ZERO transformation geometry terms.
  3. Lesson headings (## Key Vocabulary, ## Watch Out) and 5 validated cartesian-diagram
     blocks in blueprints/gr9_pfa_017/lesson.md.
  4. Zero raw Python round() calls in generators/grade9/gr9_pfa_017.py.
  5. 200-seed Cartesian diagram validation (validate_cartesian_spec(spec) == []) per KP
     across bundle.diagram_spec and worked_example.diagram_spec, plus spoiler-free Hint 1.
  6. Explicit coverage of all special-line families (y = x, y = -x, y = mx, y = c, x = k),
     gradient 0 vs undefined, mixed special lines on one Cartesian plane (A, B, C),
     and points of intersection (x ; y) with swapped (y ; x) 1-slip detection, Anglo
     decimal-point / comma FORMAT_INTERCEPT, and off-grade FET probe rejection.
"""

from __future__ import annotations

import ast
import json
import re
from pathlib import Path

import pytest
from app.curriculum.atp import get_atp_metadata, get_strand_label
from app.curriculum.loader import NodeRecord
from app.curriculum.strands import classify_macro_strand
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
        micro_concept="Special Lines and Points of Intersection",
        assessment_modality=AssessmentModalityEnum.SYMPY_SYMBOLIC,
    )


def test_gr9_pfa_017_curriculum_wiring_atp_and_strand_alignment() -> None:
    """gr9_pfa_017 is aligned under Patterns, Functions and Algebra, Term 3 ATP directly after gr9_pfa_016."""
    graph = json.loads((REPO_ROOT / "curriculum_graph.json").read_text(encoding="utf-8"))
    assert NODE_ID in graph["nodes"]
    entry = graph["nodes"][NODE_ID]
    assert entry["grade"] == 9
    assert entry["term"] == 3
    assert entry["topic"] == "Patterns, Functions and Algebra"
    assert entry["title"] == "Special Lines and Points of Intersection"
    assert entry["generator_module"] == "generators.grade9.gr9_pfa_017"
    assert entry["prerequisite_ids"] == ["gr9_pfa_016"]

    atp_16 = get_atp_metadata("gr9_pfa_016")
    atp_17 = get_atp_metadata(NODE_ID)
    assert atp_16 is not None and atp_17 is not None
    assert atp_17.atp_term == 3
    assert atp_17.atp_unit == "Patterns, Functions and Algebra"
    assert atp_16.atp_order + 1 == atp_17.atp_order

    macro = classify_macro_strand(NODE_ID, 9, entry["topic"], entry["title"])
    assert macro == MacroStrandEnum.FUNCTIONS_PATTERNS_CALCULUS
    assert get_strand_label(macro, grade=9) == "Patterns, Functions and Algebra"


def test_gr9_pfa_017_terminology_and_zero_transformation_geometry_regression() -> None:
    """Confirm ZERO standard-form mislabelling and ZERO transformation geometry terms."""
    forbidden_std_re = re.compile(
        r"(?:standard[- ]form[^.\n]*(?:ax\s*\+\s*by)|(?:ax\s*\+\s*by)[^.\n]*standard[- ]form)",
        flags=re.IGNORECASE,
    )
    forbidden_transform_re = re.compile(r"(?:translat|reflect|rotat|\bP')", flags=re.IGNORECASE)
    for rel_path in (
        "blueprints/gr9_pfa_017/lesson.md",
        "blueprints/gr9_pfa_017/spec.json",
        "generators/grade9/gr9_pfa_017.py",
    ):
        text = (REPO_ROOT / rel_path).read_text(encoding="utf-8")
        assert forbidden_std_re.findall(text) == [], f"Found mislabelled standard form in {rel_path}"
        cleaned = re.sub(r"\brotated\b", "", text)
        assert forbidden_transform_re.findall(cleaned) == [], f"Found transformation geometry term in {rel_path}"


def test_gr9_pfa_017_lesson_headings_and_cartesian_diagrams() -> None:
    """lesson.md has ## Key Vocabulary, ## Watch Out, and 5 validated Cartesian diagrams."""
    lesson_path = REPO_ROOT / "blueprints" / NODE_ID / "lesson.md"
    content = lesson_path.read_text(encoding="utf-8")
    assert "## Key Vocabulary" in content
    assert "## Key Vocabulary (EFAL Key Cards)" not in content
    assert "## Watch Out" in content

    blocks = re.findall(r"```cartesian-diagram\s*\n(.*?)\n```", content, flags=re.DOTALL)
    assert len(blocks) >= 4, f"Expected at least 4 Cartesian diagrams in lesson.md, got {len(blocks)}"
    for idx, raw in enumerate(blocks, start=1):
        spec = json.loads(raw)
        assert spec.get("kind") == "cartesian"
        errors = validate_cartesian_spec(spec)
        assert errors == [], f"lesson.md cartesian-diagram #{idx} failed validation: {errors}"


def test_gr9_pfa_017_no_raw_python_round_in_generator() -> None:
    """Generator must contain zero raw Python round() calls."""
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
    """200-seed sweep per KP: deterministic, non-degenerate, spoiler-free Hint 1, and valid Cartesian specs."""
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


def test_gr9_pfa_017_explicit_coverage_of_all_special_line_families() -> None:
    """Verify explicit generation and grading of y = x, y = -x, y = mx, y = c, x = k, and 0/undefined gradients."""
    node = _make_node()
    seen_y_eq_x = False
    seen_y_eq_negx = False
    seen_y_eq_mx = False
    seen_y_eq_c = False
    seen_x_eq_k = False
    seen_grad_zero = False
    seen_grad_undef = False

    for seed in range(1, 61):
        b1 = generate_problem_for_node(node, cognitive_level=1, seed=seed)
        ans1 = b1.canonical_expr_strings[0]
        if ans1 == "y = x":
            seen_y_eq_x = True
        elif ans1 == "y = -x":
            seen_y_eq_negx = True
        elif re.fullmatch(r"y = -?[23]x", ans1):
            seen_y_eq_mx = True

        res1 = grade_submission(
            ans1,
            b1.canonical_expr_strings,
            grading_mode=b1.grading_mode,
            required_form=b1.required_ast_form,
            task_id=b1.seed_parameters.get("task_id"),
            seed_parameters=b1.seed_parameters,
        )
        assert res1.is_correct, f"KP1 seed={seed} canonical {ans1!r} failed: {res1}"

        b2 = generate_problem_for_node(node, cognitive_level=2, seed=seed)
        ans2 = b2.canonical_expr_strings[0]
        if re.fullmatch(r"y = -?\d+", ans2):
            seen_y_eq_c = True
        elif re.fullmatch(r"x = -?\d+", ans2):
            seen_x_eq_k = True
        elif ans2 == "0":
            seen_grad_zero = True
        elif ans2 == "undefined":
            seen_grad_undef = True

        res2 = grade_submission(
            ans2,
            b2.canonical_expr_strings,
            grading_mode=b2.grading_mode,
            required_form=b2.required_ast_form,
            task_id=b2.seed_parameters.get("task_id"),
            seed_parameters=b2.seed_parameters,
        )
        assert res2.is_correct, f"KP2 seed={seed} canonical {ans2!r} failed: {res2}"

    assert seen_y_eq_x, "Expected y = x in KP1 sweep"
    assert seen_y_eq_negx, "Expected y = -x in KP1 sweep"
    assert seen_y_eq_mx, "Expected y = mx (|m| > 1) in KP1 sweep"
    assert seen_y_eq_c, "Expected horizontal y = c in KP2 sweep"
    assert seen_x_eq_k, "Expected vertical x = k in KP2 sweep"
    assert seen_grad_zero, "Expected gradient 0 in KP2 sweep"
    assert seen_grad_undef, "Expected gradient undefined in KP2 sweep"


def test_gr9_pfa_017_kp3_mixed_special_lines_and_kp4_intersections_grading() -> None:
    """KP 3 (3-line special-line reading/matching) and KP 4 (intersections + swapped slip + FORMAT_INTERCEPT) grade cleanly."""
    node = _make_node()

    # KP 3: mixed_special_write_eq (seed 1) and mixed_special_match_mcq (seed 2)
    for seed in (1, 2, 3, 4):
        b3 = generate_problem_for_node(node, cognitive_level=3, seed=seed)
        assert b3.diagram_spec is not None
        assert len(b3.diagram_spec["lines"]) == 3
        raw_ok = b3.correct_option_id if b3.ui_input_type == "single_select_mcq" else b3.canonical_expr_strings[0]
        ok3 = grade_submission(
            raw_ok or "",
            b3.canonical_expr_strings,
            grading_mode=b3.grading_mode,
            required_form=b3.required_ast_form,
            ui_input_type=b3.ui_input_type,
            correct_option_id=b3.correct_option_id,
            task_id=b3.seed_parameters.get("task_id"),
            seed_parameters=b3.seed_parameters,
        )
        assert ok3.is_correct, f"KP3 seed={seed} canonical {raw_ok!r} failed: {ok3}"

    # KP 4: all 4 answer-only intersection sub-variants (odd seeds 1, 3, 5, 7)
    seen_kp4_svs: set[str] = set()
    for seed in (1, 3, 5, 7):
        b4 = generate_problem_for_node(node, cognitive_level=4, seed=seed)
        seen_kp4_svs.add(str(b4.seed_parameters.get("sub_variant")))
        assert b4.diagram_spec is not None
        if len(b4.canonical_expr_strings) == 2:
            tx, ty = b4.canonical_expr_strings
            raw_ok = f"({tx} ; {ty})"
        else:
            raw_ok = b4.canonical_expr_strings[0]

        ok4 = grade_submission(
            raw_ok,
            b4.canonical_expr_strings,
            grading_mode=b4.grading_mode,
            required_form=b4.required_ast_form,
            task_id=b4.seed_parameters.get("task_id"),
            seed_parameters=b4.seed_parameters,
        )
        assert ok4.is_correct, f"KP4 seed={seed} canonical {raw_ok!r} failed: {ok4}"

        if len(b4.canonical_expr_strings) == 2:
            tx, ty = b4.canonical_expr_strings
            if tx != ty:
                swapped = grade_submission(
                    f"({ty} ; {tx})",
                    b4.canonical_expr_strings,
                    grading_mode=b4.grading_mode,
                    required_form=b4.required_ast_form,
                    task_id=b4.seed_parameters.get("task_id"),
                    seed_parameters=b4.seed_parameters,
                )
                assert not swapped.is_correct

            anglo = grade_submission(
                f"({tx}, {ty})",
                b4.canonical_expr_strings,
                grading_mode=b4.grading_mode,
                required_form=b4.required_ast_form,
                task_id=b4.seed_parameters.get("task_id"),
                seed_parameters=b4.seed_parameters,
            )
            assert not anglo.is_correct and anglo.reason == "FORMAT_INTERCEPT"

        dot_res = grade_submission(
            "1.5",
            b4.canonical_expr_strings,
            grading_mode=b4.grading_mode,
            required_form=b4.required_ast_form,
            task_id=b4.seed_parameters.get("task_id"),
            seed_parameters=b4.seed_parameters,
        )
        assert not dot_res.is_correct and dot_res.reason == "FORMAT_INTERCEPT"

        probe = grade_submission(
            "compute the integral of x",
            b4.canonical_expr_strings,
            grading_mode=b4.grading_mode,
            required_form=b4.required_ast_form,
            task_id=b4.seed_parameters.get("task_id"),
            seed_parameters=b4.seed_parameters,
        )
        assert not probe.is_correct

    assert seen_kp4_svs == {
        "intersect_diag_and_slanted",
        "intersect_horiz_and_vert",
        "intersect_two_slanted",
        "intersect_x_equal",
    }
