"""Focused deterministic contract and grading tests for Wave 6 Batch 2 Node: gr9_pfa_016.

Covers:
  1. Curriculum wiring (curriculum_graph.json, Term 3 ATP directly after gr9_pfa_015,
     Patterns, Functions and Algebra strand, and prerequisites gr9_pfa_015 & gr9_equ_001).
  2. Strict SA CAPS terminology regression guard: confirms ZERO mislabelling of
     ax + by = c or ax + by + d = 0 as "standard form" (y = mx + c is the ONLY standard form)
     and ZERO transformation geometry terms.
  3. Lesson headings (## Key Vocabulary), Watch Out origin failure section, and 4–5
     validated cartesian-diagram blocks in blueprints/gr9_pfa_016/lesson.md.
  4. Zero raw Python round() calls in generators/grade9/gr9_pfa_016.py.
  5. 200-seed Cartesian diagram validation (validate_cartesian_spec(spec) == []) per KP
     across bundle.diagram_spec and worked_example.diagram_spec, plus spoiler-free Hint 1.
  6. Strict South African CAPS grading across KP1–KP4:
     - KP 1: Reading (a ; 0) and (0 ; b) from graph + swapped (y ; x) slip detection
     - KP 2: Standard form y = mx + c intercepts including SA decimal commas (1,5 ; 0)
     - KP 3: Rearranged equations not yet in standard form
     - KP 4: Matching graph MCQ, identifying origin-line failure MCQ, and second intercept calc
     - Unconditional rejection of Anglo decimal points (1.5) and Anglo coordinate commas (2, 0)
     - Off-grade FET probe rejection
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
NODE_ID = "gr9_pfa_016"


def _make_node() -> NodeRecord:
    return NodeRecord(
        id=NODE_ID,
        grade=9,
        phase=PhaseEnum.SENIOR,
        topic="Patterns, Functions and Algebra",
        macro_strand=MacroStrandEnum.FUNCTIONS_PATTERNS_CALCULUS,
        exam_paper=None,
        micro_concept="The Dual-Intercept Method",
        assessment_modality=AssessmentModalityEnum.SYMPY_SYMBOLIC,
    )


def test_gr9_pfa_016_curriculum_wiring_atp_and_strand_alignment() -> None:
    """gr9_pfa_016 is wired in curriculum_graph.json, Term 3 ATP after gr9_pfa_015, with prereqs gr9_pfa_015 & gr9_equ_001."""
    graph = json.loads((REPO_ROOT / "curriculum_graph.json").read_text(encoding="utf-8"))
    assert NODE_ID in graph["nodes"]
    entry = graph["nodes"][NODE_ID]
    assert entry["grade"] == 9
    assert entry["term"] == 3
    assert entry["topic"] == "Patterns, Functions and Algebra"
    assert entry["title"] == "The Dual-Intercept Method"
    assert entry["generator_module"] == "generators.grade9.gr9_pfa_016"
    assert set(entry["prerequisite_ids"]) == {"gr9_pfa_015", "gr9_equ_001"}

    atp_15 = get_atp_metadata("gr9_pfa_015")
    atp_16 = get_atp_metadata(NODE_ID)
    assert atp_15 is not None and atp_16 is not None
    assert atp_16.atp_term == 3
    assert atp_16.atp_unit == "Patterns, Functions and Algebra"
    assert atp_15.atp_order + 1 == atp_16.atp_order

    macro = classify_macro_strand(NODE_ID, 9, entry["topic"], entry["title"])
    assert macro == MacroStrandEnum.FUNCTIONS_PATTERNS_CALCULUS
    assert get_strand_label(macro, grade=9) == "Patterns, Functions and Algebra"


def test_gr9_pfa_016_standard_form_terminology_regression() -> None:
    """Confirm ZERO mislabelling of ax + by = c or ax + by + d = 0 as standard form, and ZERO transformation geometry."""
    forbidden_std_re = re.compile(
        r"(?:standard[- ]form[^.\n]*(?:ax\s*\+\s*by)|(?:ax\s*\+\s*by)[^.\n]*standard[- ]form)",
        flags=re.IGNORECASE,
    )
    forbidden_transform_re = re.compile(r"(?:translat|reflect|rotat|\bP')", flags=re.IGNORECASE)
    for rel_path in (
        "blueprints/gr9_pfa_016/lesson.md",
        "blueprints/gr9_pfa_016/spec.json",
        "generators/grade9/gr9_pfa_016.py",
    ):
        text = (REPO_ROOT / rel_path).read_text(encoding="utf-8")
        assert forbidden_std_re.findall(text) == [], f"Found mislabelled standard form ax + by = c in {rel_path}"
        cleaned = re.sub(r"\brotated\b", "", text)
        assert forbidden_transform_re.findall(cleaned) == [], f"Found transformation geometry term in {rel_path}"


def test_gr9_pfa_016_lesson_headings_and_cartesian_diagrams() -> None:
    """lesson.md has ## Key Vocabulary, Watch Out origin warning, and 4–5 validated Cartesian diagrams."""
    lesson_path = REPO_ROOT / "blueprints" / NODE_ID / "lesson.md"
    content = lesson_path.read_text(encoding="utf-8")
    assert "## Key Vocabulary" in content
    assert "## Key Vocabulary (EFAL Key Cards)" not in content
    assert "Watch Out" in content
    assert "(0\\ ;\\ 0)" in content

    blocks = re.findall(r"```cartesian-diagram\s*\n(.*?)\n```", content, flags=re.DOTALL)
    assert 4 <= len(blocks) <= 5, f"Expected 4–5 Cartesian diagrams in lesson.md, got {len(blocks)}"
    for idx, raw in enumerate(blocks, start=1):
        spec = json.loads(raw)
        assert spec.get("kind") == "cartesian"
        errors = validate_cartesian_spec(spec)
        assert errors == [], f"lesson.md cartesian-diagram #{idx} failed validation: {errors}"


def test_gr9_pfa_016_no_raw_python_round_in_generator() -> None:
    """Generator must use Decimal + ROUND_HALF_UP and zero raw Python round() calls."""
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

    if kp_level in (1, 4):
        assert diagrams_checked > 0, f"Expected Cartesian diagrams to be validated for KP{kp_level}"


def test_gr9_pfa_016_kp1_graph_intercept_grading_and_swapped_slip() -> None:
    """KP 1 grades (a ; 0) and (0 ; b) from graph, catches swapped (y ; x) slip, and rejects Anglo commas."""
    node = _make_node()
    for seed in (1, 2):
        bundle = generate_problem_for_node(node, cognitive_level=1, seed=seed)
        assert bundle.diagram_spec is not None
        tx, ty = bundle.canonical_expr_strings

        ok = grade_submission(
            f"({tx} ; {ty})",
            bundle.canonical_expr_strings,
            grading_mode=bundle.grading_mode,
            required_form=bundle.required_ast_form,
            task_id=bundle.seed_parameters.get("task_id"),
            seed_parameters=bundle.seed_parameters,
        )
        assert ok.is_correct, f"KP1 seed={seed} canonical failed: {ok}"

        swapped = grade_submission(
            f"({ty} ; {tx})",
            bundle.canonical_expr_strings,
            grading_mode=bundle.grading_mode,
            required_form=bundle.required_ast_form,
            task_id=bundle.seed_parameters.get("task_id"),
            seed_parameters=bundle.seed_parameters,
        )
        assert not swapped.is_correct

        anglo = grade_submission(
            f"({tx}, {ty})",
            bundle.canonical_expr_strings,
            grading_mode=bundle.grading_mode,
            required_form=bundle.required_ast_form,
            task_id=bundle.seed_parameters.get("task_id"),
            seed_parameters=bundle.seed_parameters,
        )
        assert not anglo.is_correct and anglo.reason == "FORMAT_INTERCEPT"


def test_gr9_pfa_016_kp2_kp3_and_kp4_grading_decimal_comma_and_invalid_inputs() -> None:
    """KP 2 (std form + SA decimal comma), KP 3 (rearranged), and KP 4 (match, fails-origin, 2nd intercept) grade cleanly."""
    node = _make_node()
    seen_dec_comma = False
    seen_kp4_svs: set[str] = set()
    for kp_level, seeds in ((2, (1, 2, 3)), (3, (1, 2)), (4, (1, 3, 5))):
        for seed in seeds:
            bundle = generate_problem_for_node(node, cognitive_level=kp_level, seed=seed)
            if kp_level == 4:
                seen_kp4_svs.add(str(bundle.seed_parameters.get("sub_variant")))
            if bundle.ui_input_type == "single_select_mcq":
                raw_ok = bundle.correct_option_id or bundle.canonical_expr_strings[0]
            else:
                tx, ty = bundle.canonical_expr_strings
                if "," in tx or "," in ty:
                    seen_dec_comma = True
                raw_ok = f"({tx} ; {ty})"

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
                    "(1.5 ; 0)",
                    bundle.canonical_expr_strings,
                    grading_mode=bundle.grading_mode,
                    required_form=bundle.required_ast_form,
                    task_id=bundle.seed_parameters.get("task_id"),
                    seed_parameters=bundle.seed_parameters,
                )
                assert not dot_res.is_correct
                assert dot_res.reason == "FORMAT_INTERCEPT"

                probe_res = grade_submission(
                    "find the derivative dy/dx",
                    bundle.canonical_expr_strings,
                    grading_mode=bundle.grading_mode,
                    required_form=bundle.required_ast_form,
                    task_id=bundle.seed_parameters.get("task_id"),
                    seed_parameters=bundle.seed_parameters,
                )
                assert not probe_res.is_correct

    assert seen_dec_comma, "Expected KP 2 seed 3 to produce a clean SA decimal-comma intercept"
    assert seen_kp4_svs == {
        "match_graph_dual_int",
        "fails_origin_mcq",
        "second_intercept_calc",
    }


def test_gr9_pfa_016_fails_origin_mcq_no_inline_option_list() -> None:
    """fails_origin_mcq renders options strictly via mc_options / faded_step_options with no inline A-D list."""
    node = _make_node()
    checked = 0
    inline_option_re = re.compile(r"(?m)^\s*-\s*\$?[A-D]\$?\s*:")
    for seed in range(1, 31):
        bundle = generate_problem_for_node(node, cognitive_level=4, seed=seed)
        if bundle.seed_parameters.get("sub_variant") != "fails_origin_mcq":
            continue
        checked += 1
        assert bundle.ui_input_type == "single_select_mcq"
        assert bundle.mc_options is not None and [o.option_id for o in bundle.mc_options] == [
            "A",
            "B",
            "C",
            "D",
        ]
        assert inline_option_re.search(bundle.prompt_sa_latex) is None, (
            f"Duplicate inline A-D option list in prompt_sa_latex: {bundle.prompt_sa_latex!r}"
        )
        assert "**" not in bundle.prompt_sa_latex
        for line in bundle.prompt_sa_latex.splitlines():
            assert line.count("=") <= 1

        assert bundle.worked_example is not None
        we_prompt = bundle.worked_example.example_prompt_sa_latex
        assert inline_option_re.search(we_prompt) is None, (
            f"Duplicate inline A-D option list in worked example prompt: {we_prompt!r}"
        )
        assert "**" not in we_prompt
        assert bundle.worked_example.faded_step_options is not None
        assert [o.option_id for o in bundle.worked_example.faded_step_options] == [
            "A",
            "B",
            "C",
            "D",
        ]
    assert checked >= 3, "Expected fails_origin_mcq to appear across KP4 seeds 1..30"
