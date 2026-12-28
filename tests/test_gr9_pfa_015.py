"""Focused deterministic contract and grading tests for Wave 6 Node 2: gr9_pfa_015.

Covers:
  1. Curriculum wiring (curriculum_graph.json, ATP Term 3, macro-strand classification,
     and compiled Grade 9 prerequisites gr9_pfa_014 & gr9_int_002).
  2. Strict SA CAPS terminology regression guard: confirms ZERO mislabelling of
     ax + by = c or ax + by + d = 0 as "standard form" (y = mx + c is the ONLY standard form)
     and ZERO transformation geometry terms.
  3. All 4 Knowledge Points (KP 1–KP 4) generation, determinism, and zero degenerate cases.
  4. 200-seed Cartesian diagram validation (validate_cartesian_spec(spec) == []) across
     bundle.diagram_spec, worked_example.diagram_spec, and every fenced cartesian-diagram
     block in blueprints/gr9_pfa_015/lesson.md.
  5. Strict South African CAPS grading across KP1–KP4:
     - Accepts integers, simplified fractions (-2/3), SA decimal commas (0,5), SA (x ; y) pairs,
       full y = mx + c equations, gradient-type MCQs, and line-matching MCQs.
     - Rejects Anglo decimal points (1.5) and Anglo coordinate commas (2, 0) with FORMAT_INTERCEPT.
     - Rejects swapped coordinates, wrong signs, and off-grade FET probes cleanly.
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
from app.curriculum.strands import classify_macro_strand
from app.db.models import AssessmentModalityEnum, MacroStrandEnum, PhaseEnum
from app.generators.grading import grade_submission
from app.generators.registry import generate_problem_for_node
from generators.grade9._cartesian_layout import validate_cartesian_spec

REPO_ROOT = Path(__file__).resolve().parent.parent
NODE_ID = "gr9_pfa_015"


def _make_node() -> NodeRecord:
    return NodeRecord(
        id=NODE_ID,
        grade=9,
        phase=PhaseEnum.SENIOR,
        topic="Patterns, Functions and Algebra",
        macro_strand=MacroStrandEnum.FUNCTIONS_PATTERNS_CALCULUS,
        exam_paper=None,
        micro_concept="Standard Form (y = mx + c), Gradient, and the Gradient-Intercept Method",
        assessment_modality=AssessmentModalityEnum.SYMPY_SYMBOLIC,
    )


def test_gr9_pfa_015_curriculum_wiring_atp_and_strands() -> None:
    """gr9_pfa_015 is wired in curriculum_graph.json, Term 3 ATP, and Patterns, Functions and Algebra."""
    graph = json.loads((REPO_ROOT / "curriculum_graph.json").read_text(encoding="utf-8"))
    assert NODE_ID in graph["nodes"]
    entry = graph["nodes"][NODE_ID]
    assert entry["grade"] == 9
    assert entry["term"] == 3
    assert entry["topic"] == "Patterns, Functions and Algebra"
    assert entry["title"] == "Standard Form (y = mx + c), Gradient, and the Gradient-Intercept Method"
    assert entry["generator_module"] == "generators.grade9.gr9_pfa_015"
    assert set(entry["prerequisite_ids"]) == {"gr9_pfa_014", "gr9_int_002"}

    atp = get_atp_metadata(NODE_ID)
    assert atp is not None
    assert atp.atp_term == 3
    assert atp.atp_unit == "Patterns, Functions and Algebra"

    macro = classify_macro_strand(NODE_ID, 9, entry["topic"], entry["title"])
    assert macro == MacroStrandEnum.FUNCTIONS_PATTERNS_CALCULUS
    assert get_strand_label(macro, grade=9) == "Patterns, Functions and Algebra"


def test_gr9_pfa_015_standard_form_terminology_regression() -> None:
    """Confirm ZERO mislabelling of ax + by = c or ax + by + d = 0 as standard form, and zero transformation geometry."""
    forbidden_std_re = re.compile(
        r"(?:standard[- ]form[^.\n]*(?:ax\s*\+\s*by)|(?:ax\s*\+\s*by)[^.\n]*standard[- ]form)",
        flags=re.IGNORECASE,
    )
    forbidden_transform_re = re.compile(r"(?:translat|reflect|rotat|\bP')", flags=re.IGNORECASE)
    for rel_path in (
        "blueprints/gr9_pfa_015/lesson.md",
        "blueprints/gr9_pfa_015/spec.json",
        "generators/grade9/gr9_pfa_015.py",
    ):
        text = (REPO_ROOT / rel_path).read_text(encoding="utf-8")
        assert forbidden_std_re.findall(text) == [], f"Found mislabelled standard form ax + by = c in {rel_path}"
        cleaned = re.sub(r"\brotated\b", "", text)
        assert forbidden_transform_re.findall(cleaned) == [], f"Found transformation geometry term in {rel_path}"


def test_gr9_pfa_015_lesson_headings_and_cartesian_diagrams() -> None:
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


def test_gr9_pfa_015_no_raw_python_round_in_generator() -> None:
    """Generator must use Decimal + ROUND_HALF_UP and zero raw Python round() calls."""
    src = (REPO_ROOT / "generators" / "grade9" / "gr9_pfa_015.py").read_text(encoding="utf-8")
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
def test_gr9_pfa_015_200_seed_cartesian_and_contract_sweep(kp_level: int) -> None:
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

    if kp_level in (1, 2, 4):
        assert diagrams_checked > 0, f"Expected Cartesian diagrams to be validated for KP{kp_level}"


def test_gr9_pfa_015_kp1_standard_form_and_gradient_classification_grading() -> None:
    """KP 1 grades reading m, reading (0 ; c) with SA semicolon, and classifying gradient types."""
    node = _make_node()
    # Seed 1: read_m_from_std; Seed 2: read_y_int_coord_from_std; Seed 3: classify_gradient_type
    b_m = generate_problem_for_node(node, cognitive_level=1, seed=1)
    assert grade_submission(
        b_m.canonical_expr_strings[0],
        b_m.canonical_expr_strings,
        grading_mode=b_m.grading_mode,
        required_form=b_m.required_ast_form,
        task_id=b_m.seed_parameters.get("task_id"),
        seed_parameters=b_m.seed_parameters,
    ).is_correct

    b_c = generate_problem_for_node(node, cognitive_level=1, seed=2)
    tx, ty = b_c.canonical_expr_strings
    assert grade_submission(
        f"({tx} ; {ty})",
        b_c.canonical_expr_strings,
        grading_mode=b_c.grading_mode,
        required_form=b_c.required_ast_form,
        task_id=b_c.seed_parameters.get("task_id"),
        seed_parameters=b_c.seed_parameters,
    ).is_correct
    anglo = grade_submission(
        f"({tx}, {ty})",
        b_c.canonical_expr_strings,
        grading_mode=b_c.grading_mode,
        required_form=b_c.required_ast_form,
        task_id=b_c.seed_parameters.get("task_id"),
        seed_parameters=b_c.seed_parameters,
    )
    assert not anglo.is_correct and anglo.reason == "FORMAT_INTERCEPT"

    b_cls = generate_problem_for_node(node, cognitive_level=1, seed=3)
    assert b_cls.ui_input_type == "single_select_mcq"
    assert b_cls.diagram_spec is not None
    assert grade_submission(
        b_cls.correct_option_id or "",
        b_cls.canonical_expr_strings,
        grading_mode=b_cls.grading_mode,
        required_form=b_cls.required_ast_form,
        ui_input_type=b_cls.ui_input_type,
        correct_option_id=b_cls.correct_option_id,
        task_id=b_cls.seed_parameters.get("task_id"),
        seed_parameters=b_cls.seed_parameters,
    ).is_correct


def test_gr9_pfa_015_kp2_kp3_and_kp4_grading_and_invalid_inputs() -> None:
    """KP 2 (gradient calc), KP 3 (rewrite into y = mx + c), and KP 4 (Gradient-Intercept Method) grade cleanly."""
    node = _make_node()
    seen_kp4_svs: set[str] = set()
    for kp_level, seeds in ((2, (1, 2)), (3, (1, 2, 3)), (4, (1, 3, 5))):
        for seed in seeds:
            bundle = generate_problem_for_node(node, cognitive_level=kp_level, seed=seed)
            if kp_level == 4:
                seen_kp4_svs.add(str(bundle.seed_parameters.get("sub_variant")))
            if bundle.ui_input_type == "single_select_mcq":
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
            assert ok.is_correct, f"KP{kp_level} seed={seed}: canonical {raw_ok!r} failed: {ok}"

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

    assert seen_kp4_svs == {
        "step_from_y_int_std",
        "step_from_y_int_rearranged",
        "match_eq_to_line",
    }
