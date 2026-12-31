"""Contract, determinism, diagram-validation, entropy, and trap tests for Wave 8 3D Geometry & Measurement.

Covers Batch 8A (``gr9_ssg_006``, ``gr9_ssg_007``) and Batch 8B
(``gr9_mea_006``, ``gr9_mea_007``, ``gr9_mea_008``).
"""

from __future__ import annotations

import json
import re
from collections import Counter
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
from generators.grade9._solids import validate_solid_diagram_spec
from scripts.lint_blueprint import (
    check_solid_lesson_diagrams,
    has_forbidden_multiple_equals,
    lint_lesson_md,
    lint_spec_json,
)
from scripts.qa_swarm import (
    SampledBundle,
    run_agent2_seed_diversity_and_width,
    synthesize_trap_inputs_for_bundle,
)

REPO_ROOT = Path(__file__).resolve().parents[1]
BLUEPRINTS_DIR = REPO_ROOT / "blueprints"

WAVE_8_BATCH_8A_NODES: tuple[str, ...] = (
    "gr9_ssg_006",
    "gr9_ssg_007",
)

WAVE_8_BATCH_8B_NODES: tuple[str, ...] = (
    "gr9_mea_006",
    "gr9_mea_007",
    "gr9_mea_008",
)

WAVE_8_ALL_NODES: tuple[str, ...] = WAVE_8_BATCH_8A_NODES + WAVE_8_BATCH_8B_NODES

EXPECTED_TRAPS: dict[str, set[str]] = {
    "gr9_ssg_006": {
        "confused_fve_or_visible_only",
        "euler_forgot_plus_two",
        "euler_wrong_sign_two",
        "ngonal_returned_base_sides_or_wrong_formula",
    },
    "gr9_ssg_007": {
        "confused_face_subset_with_total",
        "net_dimension_forgot_factor_or_half_strip",
        "net_dimension_confused_axis_or_area",
    },
    "gr9_mea_006": {
        "used_diameter_as_radius",
        "wrong_number_of_circular_bases",
        "used_volume_instead_of_surface_area",
        "dropped_factor_of_two_in_lateral",
    },
    "gr9_mea_007": {
        "used_diameter_as_radius",
        "forgot_to_square_radius",
        "used_curved_sa_formula_instead_of_volume",
        "capacity_conversion_off_by_thousand",
    },
    "gr9_mea_008": {
        "linear_scaling_trap",
        "radius_linear_scaling_trap",
        "volume_vs_sa_exponent_confusion",
    },
}

_DECIMAL_POINT_RE = re.compile(r"\d+\.\d+")


@pytest.mark.parametrize("node_id", WAVE_8_ALL_NODES)
def test_wave8_blueprint_lint_and_lesson_solid_diagrams(node_id: str) -> None:
    node_dir = BLUEPRINTS_DIR / node_id
    lesson_errs = lint_lesson_md(node_dir / "lesson.md", node_id=node_id)
    spec_errs = lint_spec_json(node_dir / "spec.json", node_id)
    assert lesson_errs == [], f"{node_id} lesson.md lint errors: {lesson_errs}"
    assert spec_errs == [], f"{node_id} spec.json lint errors: {spec_errs}"

    md_text = (node_dir / "lesson.md").read_text(encoding="utf-8")
    # Strict learner-facing vocabulary heading (never EFAL Key Cards)
    assert "## Key Vocabulary" in md_text
    assert "## Key Vocabulary (EFAL Key Cards)" not in md_text
    assert check_solid_lesson_diagrams(md_text) == []

    blocks = re.findall(r"```solid-diagram\s*\n(.*?)\n```", md_text, flags=re.DOTALL)
    assert len(blocks) >= 6, (
        f"{node_id} lesson.md should embed solid-diagram blocks for worked examples & traps"
    )
    for idx, raw_block in enumerate(blocks):
        parsed = json.loads(raw_block)
        assert parsed.get("kind") == "solid"
        errs = validate_solid_diagram_spec(parsed)
        assert errs == [], f"{node_id} lesson.md solid-diagram[{idx}] invalid: {errs}"


@pytest.mark.parametrize("node_id", WAVE_8_ALL_NODES)
def test_wave8_determinism_200_seeds_diagrams_and_grading(node_id: str) -> None:
    node = SimpleNamespace(id=node_id)

    for kp in (1, 2, 3, 4):
        seen_prompts: list[str] = []
        solid_diagram_count = 0

        # Determinism check: identical seed produces byte-identical bundle JSON
        b_a = generate_problem_for_node(node, cognitive_level=kp, seed=17)
        b_b = generate_problem_for_node(node, cognitive_level=kp, seed=17)
        assert b_a.model_dump(mode="json") == b_b.model_dump(mode="json")

        for seed in range(1, 201):
            bundle = generate_problem_for_node(node, cognitive_level=kp, seed=seed)
            seen_prompts.append(bundle.prompt_sa_latex)

            # Every attached diagram_spec must be valid kind='solid'
            if bundle.diagram_spec is not None:
                solid_diagram_count += 1
                assert bundle.diagram_spec.get("kind") == "solid"
                if node_id == "gr9_ssg_007":
                    assert bundle.diagram_spec.get("scene") == "net_2d"
                elif node_id == "gr9_mea_008":
                    assert bundle.diagram_spec.get("scene") == "comparison"
                errs = validate_solid_diagram_spec(bundle.diagram_spec)
                assert errs == [], f"{node_id} KP{kp} seed {seed}: invalid diagram_spec: {errs}"

            assert bundle.worked_example is not None
            if bundle.worked_example.diagram_spec is not None:
                we_errs = validate_solid_diagram_spec(bundle.worked_example.diagram_spec)
                assert we_errs == [], (
                    f"{node_id} KP{kp} seed {seed}: invalid WE diagram_spec: {we_errs}"
                )

            # Zero Anglo decimal points in prompts, options, and solution steps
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
                    f"{node_id} KP{kp} seed {seed}: multiple '=' in step: {step}"
                )

            # Clean deduplicated MCQ options
            if bundle.mc_options:
                labels = [opt.label_sa_latex for opt in bundle.mc_options]
                assert len(labels) == len(set(labels)), (
                    f"{node_id} KP{kp} seed {seed}: duplicate MCQ options: {labels}"
                )

            # Canonical answer grades as CORRECT and never triggers any trap
            canon = bundle.canonical_expr_strings[0]
            mc_opts_dicts = [o.model_dump(mode="json") for o in (bundle.mc_options or [])]
            probe_val = (
                bundle.correct_option_id
                if bundle.ui_input_type == "single_select_mcq" and bundle.correct_option_id
                else canon
            )
            outcome = grade_submission(
                raw_input=probe_val,
                target_answers=bundle.canonical_expr_strings,
                grading_mode=bundle.grading_mode or "symbolic_exact",
                required_form=bundle.required_ast_form,
                rounding=bundle.rounding,
                ui_input_type=bundle.ui_input_type or "math_input",
                correct_option_id=bundle.correct_option_id,
                mc_options=mc_opts_dicts,
                task_id=bundle.task_id,
                seed_parameters=bundle.seed_parameters,
            )
            assert outcome.is_correct, (
                f"{node_id} KP{kp} seed {seed}: canonical {probe_val!r} rejected "
                f"({outcome.reason}: {outcome.detail_message})"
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

            # Strict SA decimal-point rejection on decimal answers
            if bundle.ui_input_type == "math_input" and "," in canon:
                anglo = canon.replace(",", ".")
                dot_outcome = grade_submission(
                    raw_input=anglo,
                    target_answers=bundle.canonical_expr_strings,
                    grading_mode=bundle.grading_mode or "numeric_rounded",
                    required_form=bundle.required_ast_form,
                    rounding=bundle.rounding,
                    ui_input_type="math_input",
                    task_id=bundle.task_id,
                    seed_parameters=bundle.seed_parameters,
                )
                assert not dot_outcome.is_correct
                assert dot_outcome.reason == "FORMAT_INTERCEPT"

        if node_id in ("gr9_ssg_007", "gr9_mea_006", "gr9_mea_007", "gr9_mea_008"):
            assert solid_diagram_count == 200, (
                f"{node_id} KP{kp} must attach a validated kind='solid' diagram on every seed"
            )
        elif kp in (1, 2, 3):
            assert solid_diagram_count >= 50, (
                f"gr9_ssg_006 KP{kp} should attach solid_3d diagrams broadly"
            )

        # Zero 5-seed consecutive identical prompts
        streak = 1
        max_streak = 1
        for prev, curr in zip(seen_prompts, seen_prompts[1:], strict=False):
            if curr == prev:
                streak += 1
                max_streak = max(max_streak, streak)
            else:
                streak = 1
        assert max_streak < 5, f"{node_id} KP{kp} had {max_streak} consecutive identical prompts"


@pytest.mark.parametrize("node_id", WAVE_8_BATCH_8B_NODES)
def test_wave8_batch8b_agent2_entropy_antisp_and_width(node_id: str) -> None:
    """Enforce Batch 8B Agent 2 invariants: <= 12% non-MCQ entropy, 0 anti-spoiler, 0 streak, 0 width."""
    spec = load_node_spec(node_id)
    lesson_md = (BLUEPRINTS_DIR / node_id / "lesson.md").read_text(encoding="utf-8")
    node = SimpleNamespace(id=node_id)

    pool_200: list[SampledBundle] = []
    for kp in (1, 2, 3, 4):
        for seed in range(1, 51):
            bundle = generate_problem_for_node(node, cognitive_level=kp, seed=seed)
            pool_200.append(SampledBundle(kp=kp, seed=seed, bundle=bundle))

    res = run_agent2_seed_diversity_and_width(node_id, spec, lesson_md, pool_200)
    assert res.passed, f"{node_id} Agent 2 failed: {[i.summary for i in res.issues]}"
    assert res.spoiler_collisions == 0, f"{node_id} anti-spoiler collisions: {res.spoiler_collisions}"
    assert res.streak_collisions == 0, f"{node_id} 5-streak collisions: {res.streak_collisions}"
    assert res.mobile_overflow_count == 0, f"{node_id} mobile width overflows: {res.mobile_overflow_count}"

    non_mcq = [
        sb
        for sb in pool_200
        if (sb.bundle.ui_input_type or "math_input") not in ("single_select_mcq", "multi_select_chips")
    ]
    assert len(non_mcq) >= 50
    counts = Counter("; ".join(sb.bundle.canonical_expr_strings).strip() for sb in non_mcq)
    top_ans, top_cnt = counts.most_common(1)[0]
    max_share = top_cnt / len(non_mcq)
    assert max_share <= 0.12, (
        f"{node_id} non-MCQ answer {top_ans!r} share {max_share:.3f} exceeds 0.12 ({top_cnt}/{len(non_mcq)})"
    )


def test_wave8_batch8b_scaling_diagram_radius_only_height_invariant() -> None:
    """When gr9_mea_008 scales radius only on a cylinder, Original and Scaled heights must visually match."""
    node = SimpleNamespace(id="gr9_mea_008")
    checked = 0
    for kp in (1, 2, 3):
        for seed in range(1, 41):
            bundle = generate_problem_for_node(node, cognitive_level=kp, seed=seed)
            params = bundle.seed_parameters or {}
            if params.get("scale_mode") == "radius_only" and bundle.diagram_spec is not None:
                faces = {f["id"]: f["points"] for f in bundle.diagram_spec["faces"]}
                orig_ys = [pt["y"] for pt in faces["orig_body"]]
                scaled_ys = [pt["y"] for pt in faces["scaled_body"]]
                assert min(orig_ys) == min(scaled_ys) and max(orig_ys) == max(scaled_ys), (
                    f"gr9_mea_008 KP{kp} seed {seed}: radius_only cylinder heights mismatched!"
                )
                checked += 1
    assert checked >= 15


@pytest.mark.parametrize("node_id", WAVE_8_ALL_NODES)
def test_wave8_traps_synthesizable_and_fire(node_id: str) -> None:
    spec = load_node_spec(node_id)
    spec_traps = {t["trap_id"]: t for t in spec["trap_diagnostics"]}
    assert set(spec_traps.keys()) == EXPECTED_TRAPS[node_id]

    node = SimpleNamespace(id=node_id)
    bundles_by_task: dict[str, list[object]] = {}
    for kp in (1, 2, 3, 4):
        for seed in range(1, 31):
            bundle = generate_problem_for_node(node, cognitive_level=kp, seed=seed)
            assert bundle.task_id is not None
            bundles_by_task.setdefault(bundle.task_id, []).append(bundle)

    for trap_id, trap in spec_traps.items():
        fired = False
        for tid in trap["applies_to_tasks"]:
            assert tid in bundles_by_task, f"{node_id}: task {tid!r} never generated across seeds 1..30"
            for bundle in bundles_by_task[tid]:
                candidates, err_note = synthesize_trap_inputs_for_bundle(trap, bundle)  # type: ignore[arg-type]
                assert err_note is None, f"{node_id} trap {trap_id} syntax error: {err_note}"
                for cand in candidates:
                    grade_res = grade_submission(
                        raw_input=cand,
                        target_answers=bundle.canonical_expr_strings,  # type: ignore[attr-defined]
                        grading_mode=bundle.grading_mode or "symbolic_exact",  # type: ignore[attr-defined]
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


def test_wave8_atp_and_curriculum_dag_wiring() -> None:
    graph_json = json.loads((REPO_ROOT / "curriculum_graph.json").read_text(encoding="utf-8"))
    for nid in WAVE_8_ALL_NODES:
        assert nid in graph_json["nodes"]
    assert len(graph_json["nodes"]) == 70
    assert set(GRADE_9_ATP_METADATA.keys()) == set(graph_json["nodes"].keys())

    m_s6 = GRADE_9_ATP_METADATA["gr9_ssg_006"]
    m_s7 = GRADE_9_ATP_METADATA["gr9_ssg_007"]
    m_m6 = GRADE_9_ATP_METADATA["gr9_mea_006"]
    m_m7 = GRADE_9_ATP_METADATA["gr9_mea_007"]
    m_m8 = GRADE_9_ATP_METADATA["gr9_mea_008"]
    assert (m_s6.atp_term, m_s6.atp_unit, m_s6.atp_order) == (4, "Geometry of 3D Objects", 66)
    assert (m_s7.atp_term, m_s7.atp_unit, m_s7.atp_order) == (4, "Geometry of 3D Objects", 67)
    assert (m_m6.atp_term, m_m6.atp_unit, m_m6.atp_order) == (4, "Surface Area and Volume of 3D Objects", 68)
    assert (m_m7.atp_term, m_m7.atp_unit, m_m7.atp_order) == (4, "Surface Area and Volume of 3D Objects", 69)
    assert (m_m8.atp_term, m_m8.atp_unit, m_m8.atp_order) == (4, "Surface Area and Volume of 3D Objects", 70)

    # Confirm compiled edges across Wave 8
    compiled_edges = {(e["prerequisite_id"], e["target_id"]) for e in graph_json["edges"]}
    assert ("gr9_mea_001", "gr9_ssg_006") in compiled_edges
    assert ("gr9_ssg_006", "gr9_ssg_007") in compiled_edges
    assert ("gr9_ssg_007", "gr9_mea_006") in compiled_edges
    assert ("gr9_mea_006", "gr9_mea_007") in compiled_edges
    assert ("gr9_mea_007", "gr9_mea_008") in compiled_edges
    assert "gr9_ssg_006" in graph_json["nodes"]["gr9_mea_001"]["unlocks"]
    assert "gr9_ssg_007" in graph_json["nodes"]["gr9_ssg_006"]["unlocks"]
    assert "gr9_mea_006" in graph_json["nodes"]["gr9_ssg_007"]["unlocks"]
    assert "gr9_mea_007" in graph_json["nodes"]["gr9_mea_006"]["unlocks"]
    assert "gr9_mea_008" in graph_json["nodes"]["gr9_mea_007"]["unlocks"]

    # Confirm full merged CAPS DAG preserves all Wave 8 master prerequisites
    caps_nodes, caps_edges = load_and_validate_seed_files(REPO_ROOT)
    bp_records, bp_edges = load_compiled_blueprints(REPO_ROOT)
    _, merged_edges, _ = merge_curriculum_records(caps_nodes, caps_edges, bp_records, bp_edges)
    merged_set = {(e.prerequisite_id, e.target_id) for e in merged_edges}
    assert ("gr7_ssg_003", "gr9_ssg_006") in merged_set
    assert ("gr7_ssg_006", "gr9_ssg_006") in merged_set
    assert ("gr7_ssg_007", "gr9_ssg_007") in merged_set
    assert ("gr9_ssg_006", "gr9_ssg_007") in merged_set
    assert ("gr8_mea_001", "gr9_mea_006") in merged_set
    assert ("gr8_mea_002", "gr9_mea_006") in merged_set
    assert ("gr9_ssg_007", "gr9_mea_006") in merged_set
    assert ("gr8_mea_002", "gr9_mea_007") in merged_set
    assert ("gr8_mea_006", "gr9_mea_007") in merged_set
    assert ("gr8_mea_006", "gr9_mea_008") in merged_set
    assert ("gr9_mea_007", "gr9_mea_008") in merged_set
