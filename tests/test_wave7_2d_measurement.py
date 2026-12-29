"""Focused contract and trap tests for Wave 7 (gr9_mea_001–gr9_mea_005, gr9_mea_009)."""

from __future__ import annotations

import json
import re
from pathlib import Path
from types import SimpleNamespace

import pytest
from app.curriculum.atp import GRADE_9_ATP_METADATA
from app.curriculum.loader import (
    load_and_validate_seed_files,
    load_compiled_blueprints,
    merge_curriculum_records,
)
from app.generators.grading import grade_submission
from app.generators.registry import generate_problem_for_node
from app.generators.spec_engine import evaluate_trap_diagnostics, load_node_spec
from generators.grade9._geometry_layout import validate_diagram_spec
from scripts.lint_blueprint import has_forbidden_multiple_equals, lint_lesson_md, lint_spec_json
from scripts.qa_swarm import synthesize_trap_inputs_for_bundle

REPO_ROOT = Path(__file__).resolve().parents[1]
BLUEPRINTS_DIR = REPO_ROOT / "blueprints"

WAVE_7_NODES: tuple[str, ...] = (
    "gr9_mea_001",
    "gr9_mea_002",
    "gr9_mea_003",
    "gr9_mea_004",
    "gr9_mea_005",
    "gr9_mea_009",
)

EXPECTED_TRAPS: dict[str, set[str]] = {
    "gr9_mea_001": {
        "used_slant_side_as_height",
        "confused_perimeter_and_area",
        "forgot_unit_conversion",
        "multiplied_instead_of_divided",
    },
    "gr9_mea_002": {
        "forgot_half_in_diagonal_formula",
        "used_half_diagonals_as_full",
        "forgot_to_double_pythagoras_half_diagonal",
        "used_side_as_height",
    },
    "gr9_mea_003": {
        "forgot_half_in_diagonal_formula",
        "doubled_asymmetric_main_segment",
        "used_adjacent_sides_for_area",
        "perimeter_added_sides_once",
    },
    "gr9_mea_004": {
        "multiplied_parallel_sides",
        "forgot_half_in_trapezium_formula",
        "forgot_brackets_in_sum",
        "used_slant_side_as_height",
    },
    "gr9_mea_005": {
        "linear_scaling_for_area",
        "squared_scaling_for_perimeter",
        "confused_single_vs_both_dimensions",
        "confused_factor_with_percentage_increase",
    },
    "gr9_mea_009": {
        "added_instead_of_subtracted_shorter_side",
        "forgot_square_root",
        "forgot_to_halve_isosceles_base",
        "included_internal_edge_in_perimeter",
    },
}

_DECIMAL_POINT_RE = re.compile(r"\d+\.\d+")


@pytest.mark.parametrize("node_id", WAVE_7_NODES)
def test_wave7_blueprint_lint_clean(node_id: str) -> None:
    node_dir = BLUEPRINTS_DIR / node_id
    lesson_errs = lint_lesson_md(node_dir / "lesson.md", node_id=node_id)
    spec_errs = lint_spec_json(node_dir / "spec.json", node_id)
    assert lesson_errs == [], f"{node_id} lesson.md lint errors: {lesson_errs}"
    assert spec_errs == [], f"{node_id} spec.json lint errors: {spec_errs}"

    # Verify every embedded geometry-diagram block in lesson.md passes strict audit.
    md_text = (node_dir / "lesson.md").read_text(encoding="utf-8")
    blocks = re.findall(r"```geometry-diagram\s*\n(.*?)\n```", md_text, flags=re.DOTALL)
    assert len(blocks) >= 5, f"{node_id} lesson.md should embed diagrams for worked examples and traps"
    for idx, raw_block in enumerate(blocks):
        parsed = json.loads(raw_block)
        assert parsed.get("kind") == "euclidean"
        errs = validate_diagram_spec(parsed, strict_audit=True)
        assert errs == [], f"{node_id} lesson.md diagram[{idx}] invalid: {errs}"


@pytest.mark.parametrize("node_id", WAVE_7_NODES)
def test_wave7_200_seed_generation_diagrams_formatting_and_grading(node_id: str) -> None:
    node = SimpleNamespace(id=node_id)

    for kp in (1, 2, 3, 4):
        seen_prompts: list[str] = []
        for seed in range(1, 201):
            bundle = generate_problem_for_node(node, cognitive_level=kp, seed=seed)
            seen_prompts.append(bundle.prompt_sa_latex)

            # Valid kind="euclidean" diagram on every practice problem & worked example
            assert bundle.diagram_spec is not None
            assert bundle.diagram_spec.get("kind") == "euclidean"
            assert bundle.worked_example is not None
            assert bundle.worked_example.diagram_spec is not None
            assert bundle.worked_example.diagram_spec.get("kind") == "euclidean"

            # Strict audit check on sampled seeds (full 200 seeds are already audited by build_validated_diagram)
            if seed <= 25:
                assert validate_diagram_spec(bundle.diagram_spec, strict_audit=True) == []
                assert validate_diagram_spec(bundle.worked_example.diagram_spec, strict_audit=True) == []

            # Zero Anglo decimal points in prompts, solution steps, and worked example
            assert not _DECIMAL_POINT_RE.search(bundle.prompt_sa_latex), (
                f"{node_id} KP{kp} seed {seed}: decimal point in prompt: {bundle.prompt_sa_latex}"
            )
            for step in bundle.solution_steps_sa_latex or []:
                assert not _DECIMAL_POINT_RE.search(step), (
                    f"{node_id} KP{kp} seed {seed}: decimal point in step: {step}"
                )
                assert len(step) <= 95, (
                    f"{node_id} KP{kp} seed {seed}: step exceeds 95 chars ({len(step)}): {step}"
                )
                assert not has_forbidden_multiple_equals(step), (
                    f"{node_id} KP{kp} seed {seed}: multiple '=' signs in step: {step}"
                )

            # Worked example anti-spoiler separation
            assert bundle.worked_example.example_prompt_sa_latex != bundle.prompt_sa_latex
            assert bundle.worked_example.faded_step_canonical_answer != bundle.canonical_expr_strings[0]

            # Canonical answer grades as CORRECT and never triggers any trap
            canon = bundle.canonical_expr_strings[0]
            outcome = grade_submission(
                raw_input=canon,
                target_answers=bundle.canonical_expr_strings,
                grading_mode=bundle.grading_mode or "numeric_rounded",
                required_form=bundle.required_ast_form,
                rounding=bundle.rounding,
                ui_input_type=bundle.ui_input_type or "math_input",
                correct_option_id=bundle.correct_option_id,
                task_id=bundle.task_id,
                seed_parameters=bundle.seed_parameters,
            )
            assert outcome.is_correct, (
                f"{node_id} KP{kp} seed {seed}: canonical {canon!r} rejected ({outcome.reason}: {outcome.detail_message})"
            )

            trap_hit = evaluate_trap_diagnostics(
                bundle.trap_diagnostics_spec,
                task_id=bundle.task_id,
                raw_input=canon,
                seed_parameters=bundle.seed_parameters,
                strict=True,
            )
            assert trap_hit is None, (
                f"{node_id} KP{kp} seed {seed}: canonical {canon!r} falsely fired trap: {trap_hit}"
            )

            # Strict SA decimal-point rejection probe on decimal answers
            if "," in canon:
                anglo = canon.replace(",", ".")
                dot_outcome = grade_submission(
                    raw_input=anglo,
                    target_answers=bundle.canonical_expr_strings,
                    grading_mode=bundle.grading_mode or "numeric_rounded",
                    required_form=bundle.required_ast_form,
                    rounding=bundle.rounding,
                    ui_input_type=bundle.ui_input_type or "math_input",
                    correct_option_id=bundle.correct_option_id,
                    task_id=bundle.task_id,
                    seed_parameters=bundle.seed_parameters,
                )
                assert not dot_outcome.is_correct
                assert dot_outcome.reason == "FORMAT_INTERCEPT"

        # Zero 5-seed consecutive prompt repeats
        streak = 1
        max_streak = 1
        for prev, curr in zip(seen_prompts, seen_prompts[1:], strict=False):
            if curr == prev:
                streak += 1
                max_streak = max(max_streak, streak)
            else:
                streak = 1
        assert max_streak < 5, f"{node_id} KP{kp} had {max_streak} consecutive identical prompts"


@pytest.mark.parametrize("node_id", WAVE_7_NODES)
def test_wave7_all_traps_synthesizable_and_fire(node_id: str) -> None:
    spec = load_node_spec(node_id)
    spec_traps = {t["trap_id"]: t for t in spec["trap_diagnostics"]}
    assert set(spec_traps.keys()) == EXPECTED_TRAPS[node_id]

    node = SimpleNamespace(id=node_id)
    bundles_by_task: dict[str, list[object]] = {}
    for kp in (1, 2, 3, 4):
        for seed in range(1, 25):
            bundle = generate_problem_for_node(node, cognitive_level=kp, seed=seed)
            assert bundle.task_id is not None
            bundles_by_task.setdefault(bundle.task_id, []).append(bundle)

    for trap_id, trap in spec_traps.items():
        fired = False
        for tid in trap["applies_to_tasks"]:
            assert tid in bundles_by_task, f"{node_id}: task {tid!r} never generated across seeds 1..24"
            for bundle in bundles_by_task[tid]:
                candidates, err_note = synthesize_trap_inputs_for_bundle(trap, bundle)  # type: ignore[arg-type]
                assert err_note is None, f"{node_id} trap {trap_id} syntax error: {err_note}"
                for cand in candidates:
                    # Synthesized trap input must NOT grade as correct!
                    grade_res = grade_submission(
                        raw_input=cand,
                        target_answers=bundle.canonical_expr_strings,  # type: ignore[attr-defined]
                        grading_mode=bundle.grading_mode or "numeric_rounded",  # type: ignore[attr-defined]
                        required_form=bundle.required_ast_form,  # type: ignore[attr-defined]
                        rounding=bundle.rounding,  # type: ignore[attr-defined]
                        ui_input_type=bundle.ui_input_type or "math_input",  # type: ignore[attr-defined]
                        task_id=bundle.task_id,  # type: ignore[attr-defined]
                        seed_parameters=bundle.seed_parameters,  # type: ignore[attr-defined]
                    )
                    assert not grade_res.is_correct, (
                        f"{node_id} trap {trap_id} on {tid}: synthesized trap {cand!r} graded as CORRECT!"
                    )
                    fb = evaluate_trap_diagnostics(
                        [trap],
                        task_id=bundle.task_id,  # type: ignore[attr-defined]
                        raw_input=cand,
                        seed_parameters=bundle.seed_parameters,  # type: ignore[attr-defined]
                        strict=True,
                    )
                    if fb == trap["feedback"]:
                        fired = True
                        break
                if fired:
                    break
            if fired:
                break
        assert fired, f"{node_id}: trap {trap_id!r} never fired on synthesized trap inputs"


def test_wave7_atp_wiring_and_grade10_bridge_edges() -> None:
    """Verify all 6 Wave 7 nodes are wired in Term 3 ATP and gr9_mea_009 Grade 10 bridges remain intact."""
    graph_json = json.loads((REPO_ROOT / "curriculum_graph.json").read_text(encoding="utf-8"))
    assert graph_json["node_count"] == 65
    assert set(GRADE_9_ATP_METADATA.keys()) == set(graph_json["nodes"].keys())

    for nid in WAVE_7_NODES:
        meta = GRADE_9_ATP_METADATA[nid]
        assert meta.atp_term == 3
        assert meta.atp_unit == "Area and Perimeter of 2D Shapes"

    # Every compiled edge respects sequential ATP order
    for edge in graph_json["edges"]:
        u, v = edge["prerequisite_id"], edge["target_id"]
        assert GRADE_9_ATP_METADATA[u].atp_order < GRADE_9_ATP_METADATA[v].atp_order

    # Verify merged CAPS graph preserves gr9_mea_009's outgoing Grade 10 bridge edges
    caps_nodes, caps_edges = load_and_validate_seed_files(REPO_ROOT)
    bp_records, bp_edges = load_compiled_blueprints(REPO_ROOT)
    _, merged_edges, _ = merge_curriculum_records(caps_nodes, caps_edges, bp_records, bp_edges)
    mea_009_outgoing = {e.target_id for e in merged_edges if e.prerequisite_id == "gr9_mea_009"}
    assert {"gr10_ana_001", "gr10_trg_001"}.issubset(mea_009_outgoing), (
        f"Missing Grade 10 bridge edges from gr9_mea_009: found {mea_009_outgoing}"
    )
