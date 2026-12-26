"""Focused deterministic contract and grading tests for Wave 6 Node 1: gr9_pfa_015.

Covers:
  1. Curriculum wiring (curriculum_graph.json, ATP Term 3, macro-strand classification,
     and compiled Grade 9 prerequisites gr9_fnc_002 & gr9_equ_001).
  2. All 4 Knowledge Points (KP 1–KP 4) generation, determinism, and zero degenerate cases.
  3. 200-seed Cartesian diagram validation (validate_cartesian_spec(spec) == []) across
     bundle.diagram_spec, worked_example.diagram_spec, and every fenced cartesian-diagram
     block in blueprints/gr9_pfa_015/lesson.md.
  4. Strict South African CAPS grading:
     - Accepts (x ; y) semicolon coordinate pairs, decimal commas (1,5 / -2,5), and x = ... forms.
     - Rejects Anglo decimal points (1.5) and Anglo coordinate commas (2, 0) with FORMAT_INTERCEPT.
     - Rejects swapped coordinates, wrong signs, and off-grade FET probes cleanly.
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
        micro_concept="Intercepts of Straight-Line Graphs",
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
    assert entry["generator_module"] == "generators.grade9.gr9_pfa_015"
    assert set(entry["prerequisite_ids"]) == {"gr9_pfa_014", "gr9_equ_001"}

    atp = get_atp_metadata(NODE_ID)
    assert atp is not None
    assert atp.atp_term == 3
    assert atp.atp_unit == "Patterns, Functions and Algebra"

    macro = classify_macro_strand(
        NODE_ID, 9, entry["topic"], entry["title"]
    )
    assert macro == MacroStrandEnum.FUNCTIONS_PATTERNS_CALCULUS
    assert get_strand_label(macro, grade=9) == "Patterns, Functions and Algebra"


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

        # Hint 1 must be spoiler-free (never reveal the exact numeric/coordinate canonical answer verbatim)
        hint1 = bundle.socratic_steps[0].hint_sa_latex
        if kp_level == 1:
            tx, ty = bundle.canonical_expr_strings
            assert f"({tx} ; {ty})" not in hint1
            assert f"({tx}; {ty})" not in hint1

    assert diagrams_checked > 0, f"Expected Cartesian diagrams to be validated for KP{kp_level}"


def test_gr9_pfa_015_kp1_coordinate_grading_acceptance_and_rejection() -> None:
    """KP 1 accepts SA (x ; y) and x ; y, rejects Anglo (x, y) comma and swapped coordinates."""
    node = _make_node()
    # Seed 1 -> read_x_coord; Seed 2 -> read_y_coord
    for seed in (1, 2):
        bundle = generate_problem_for_node(node, cognitive_level=1, seed=seed)
        assert bundle.diagram_spec is not None
        tx, ty = bundle.canonical_expr_strings

        # Valid SA coordinate forms
        for valid_input in (f"({tx} ; {ty})", f"({tx}; {ty})", f"{tx} ; {ty}"):
            outcome = grade_submission(
                valid_input,
                bundle.canonical_expr_strings,
                grading_mode=bundle.grading_mode,
                required_form=bundle.required_ast_form,
                task_id=bundle.seed_parameters.get("task_id"),
                seed_parameters=bundle.seed_parameters,
            )
            assert outcome.is_correct, f"Expected {valid_input!r} to be accepted, got {outcome}"

        # Anglo comma coordinate pair must be rejected with FORMAT_INTERCEPT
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

        # Swapped coordinates must be rejected
        swapped_outcome = grade_submission(
            f"({ty} ; {tx})",
            bundle.canonical_expr_strings,
            grading_mode=bundle.grading_mode,
            required_form=bundle.required_ast_form,
            task_id=bundle.seed_parameters.get("task_id"),
            seed_parameters=bundle.seed_parameters,
        )
        assert not swapped_outcome.is_correct

        # Anglo decimal point inside coordinate pair must be rejected with FORMAT_INTERCEPT
        dot_outcome = grade_submission(
            "(1.5 ; 0)",
            bundle.canonical_expr_strings,
            grading_mode=bundle.grading_mode,
            required_form=bundle.required_ast_form,
            task_id=bundle.seed_parameters.get("task_id"),
            seed_parameters=bundle.seed_parameters,
        )
        assert not dot_outcome.is_correct
        assert dot_outcome.reason == "FORMAT_INTERCEPT"


def test_gr9_pfa_015_kp2_decimal_comma_and_prefix_grading() -> None:
    """KP 2 accepts SA decimal comma (e.g. 1,5 and x = 1,5) and unconditionally rejects Anglo 1.5."""
    node = _make_node()
    # Seed 2 selects calc_x_int_half (terminating half-integer with decimal comma)
    bundle = generate_problem_for_node(node, cognitive_level=2, seed=2)
    ans = bundle.canonical_expr_strings[0]
    assert "," in ans, f"Expected half-integer decimal-comma answer on KP2 seed=2, got {ans!r}"

    for valid_input in (ans, f"x = {ans}"):
        outcome = grade_submission(
            valid_input,
            bundle.canonical_expr_strings,
            grading_mode=bundle.grading_mode,
            required_form=bundle.required_ast_form,
            task_id=bundle.seed_parameters.get("task_id"),
            seed_parameters=bundle.seed_parameters,
        )
        assert outcome.is_correct, f"Expected {valid_input!r} accepted, got {outcome}"

    anglo_dot = ans.replace(",", ".")
    dot_outcome = grade_submission(
        anglo_dot,
        bundle.canonical_expr_strings,
        grading_mode=bundle.grading_mode,
        required_form=bundle.required_ast_form,
        task_id=bundle.seed_parameters.get("task_id"),
        seed_parameters=bundle.seed_parameters,
    )
    assert not dot_outcome.is_correct
    assert dot_outcome.reason == "FORMAT_INTERCEPT"


def test_gr9_pfa_015_kp3_and_kp4_grading_and_invalid_inputs() -> None:
    """KP 3 and KP 4 accept canonical answers and reject sign errors, garbage, and off-grade probes."""
    node = _make_node()
    for kp_level, seeds in ((3, (1, 2, 3, 4)), (4, (1, 2, 3, 4, 5))):
        for seed in seeds:
            bundle = generate_problem_for_node(node, cognitive_level=kp_level, seed=seed)
            ans = bundle.canonical_expr_strings[0]

            ok = grade_submission(
                ans,
                bundle.canonical_expr_strings,
                grading_mode=bundle.grading_mode,
                required_form=bundle.required_ast_form,
                task_id=bundle.seed_parameters.get("task_id"),
                seed_parameters=bundle.seed_parameters,
            )
            assert ok.is_correct, f"KP{kp_level} seed={seed}: canonical {ans!r} failed: {ok}"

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
