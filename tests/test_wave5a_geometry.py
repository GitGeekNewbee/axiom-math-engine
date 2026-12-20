"""Behavioural, geometry-contract, and async API tests for Wave 5A Euclidean Geometry.

Covers all 4 Wave 5A Grade 9 nodes (gr9_ssg_008, gr9_ssg_001, gr9_ssg_002, gr9_ssg_014):
- Valid diagram_spec v1.1 (validate_diagram_spec == []) on bundle, worked_example, and twin_example.
- Valid active_highlight_ids referencing existing IDs in each example's diagram_spec.
- Zero variable-vs-vertex letter clashes (case-insensitive) and zero duplicate prompt streaks.
- Statement & Reason Picker contract (4-5 canonical SA CAPS reasons, never listing both
  interchangeable isosceles reasons simultaneously) and diagnostic grading:
  right-value/wrong-reason (REASON_MISMATCH), wrong-value/right-reason (STATEMENT_MISMATCH),
  both-right (MATCH).
- Drawn-vs-labelled angle accuracy (<= 3.0 deg) on gr9_ssg_014 irregular quadrilaterals & pentagons.
- All declared trap_diagnostics across all 4 spec.json files (exact feedback + zero canonical hits).
- Full async /v1/practice/next + /v1/practice/submit round-trip via ASGITransport(app=create_app())
  and AsyncClient.
"""

from __future__ import annotations

import json
import uuid
from collections.abc import AsyncGenerator
from datetime import UTC, datetime
from pathlib import Path
from types import SimpleNamespace

import pytest
from app.api.practice import _notebook_extras
from app.curriculum.graph import ImmutableCAPSGraph
from app.curriculum.loader import load_and_validate_seed_files, seed_curriculum_to_db
from app.db.models import (
    ActiveProblemSession,
    Base,
    EvaluationStatusEnum,
    LearnerNodeState,
    NodeStatusEnum,
    Profile,
)
from app.db.session import get_db_session
from app.generators.base import GeneratedProblemBundle, InteractiveWorkedExample
from app.generators.grading import grade_submission, parse_statement_reason_rows
from app.generators.registry import generate_problem_for_node
from app.generators.spec_engine import evaluate_trap_diagnostics, load_node_spec
from app.main import create_app
from generators.grade9._caps_reasons import (
    has_competing_isosceles_reasons,
    is_valid_caps_reason,
    normalise_caps_reason,
    reasons_equivalent,
)
from generators.grade9._geometry import compute_angle_degrees
from generators.grade9._geometry_layout import validate_diagram_spec
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from verify_node import check_geometry_contract_guard, validate_worked_example_faded_step

WAVE5A_NODE_IDS: tuple[str, ...] = (
    "gr9_ssg_008",
    "gr9_ssg_009",
    "gr9_ssg_010",
    "gr9_ssg_001",
    "gr9_ssg_005",
    "gr9_ssg_002",
    "gr9_ssg_014",
)

_ROOT_DIR = Path(__file__).resolve().parent.parent


def _find_bundle(
    node_id: str,
    task_id: str,
    *,
    kps: tuple[int, ...] = (1, 2, 3, 4),
    max_seed: int = 40,
) -> GeneratedProblemBundle:
    node = SimpleNamespace(id=node_id)
    for kp in kps:
        for seed in range(1, max_seed + 1):
            bundle = generate_problem_for_node(
                node, cognitive_level=kp, seed=seed, is_placement_mc=False
            )
            if bundle.task_id == task_id:
                return bundle
    raise AssertionError(f"Could not generate bundle for {node_id}/{task_id}")


def _expected_trap_feedback(node_id: str, trap_id: str) -> str:
    spec = load_node_spec(node_id)
    for trap in spec["trap_diagnostics"]:
        if trap["trap_id"] == trap_id:
            return str(trap["feedback"])
    raise KeyError(f"trap_id '{trap_id}' not found in {node_id} spec.json")


def _all_spec_trap_ids(node_id: str) -> set[str]:
    return {str(t["trap_id"]) for t in load_node_spec(node_id)["trap_diagnostics"]}


def _grade_bundle(bundle: GeneratedProblemBundle, raw_input: str):
    return grade_submission(
        raw_input=raw_input,
        target_answers=bundle.canonical_expr_strings,
        grading_mode=bundle.grading_mode,
        required_form=bundle.required_ast_form,
        rounding=bundle.rounding,
        ui_input_type=bundle.ui_input_type,
        correct_option_id=bundle.correct_option_id,
        part_grading_modes=bundle.part_grading_modes,
        task_id=bundle.task_id,
        seed_parameters=bundle.seed_parameters,
        statement_reason_spec=bundle.statement_reason_spec,
    )


@pytest.mark.parametrize("node_id", WAVE5A_NODE_IDS)
def test_wave5a_diagrams_highlights_reason_banks_and_zero_streaks(node_id: str) -> None:
    """Verify diagram_spec, active_highlight_ids, reason_bank hygiene, and rotation across KP1-KP4."""
    node = SimpleNamespace(id=node_id)
    seen_tasks: set[str] = set()

    for kp in (1, 2, 3, 4):
        prev_prompt: str | None = None
        for seed in range(1, 13):
            bundle = generate_problem_for_node(
                node, cognitive_level=kp, seed=seed, is_placement_mc=False
            )
            assert bundle.task_id is not None
            seen_tasks.add(bundle.task_id)

            # Zero adjacent duplicate prompts across consecutive seeds
            assert bundle.prompt_sa_latex != prev_prompt, (
                f"Duplicate consecutive prompt on {node_id} KP{kp} seed={seed}"
            )
            prev_prompt = bundle.prompt_sa_latex

            # Valid diagram_spec on bundle, worked_example, and twin_example
            assert bundle.diagram_spec is not None
            assert validate_diagram_spec(bundle.diagram_spec) == []
            if node_id == "gr9_ssg_010":
                assert all(
                    int(seg.get("parallelMarks", 0)) == 0
                    for seg in bundle.diagram_spec.get("segments", [])
                ), f"Converse node gr9_ssg_010 must never draw parallel arrows (KP{kp} seed={seed})"

            we = bundle.worked_example
            assert we is not None and we.diagram_spec is not None
            assert validate_diagram_spec(we.diagram_spec) == []
            assert not validate_worked_example_faded_step(we, label=f"{node_id}:KP{kp}:we")
            assert all(step.active_highlight_ids for step in we.modelled_steps)

            twin = _notebook_extras(node, bundle, seed).get("twin_example")
            assert twin is not None and twin.diagram_spec is not None
            assert validate_diagram_spec(twin.diagram_spec) == []
            assert not validate_worked_example_faded_step(twin, label=f"{node_id}:KP{kp}:twin")
            assert all(step.active_highlight_ids for step in twin.modelled_steps)

            # Geometry contract guard (diagrams, active_highlight_ids, clashes, CAPS reasons)
            guard_findings = check_geometry_contract_guard(
                bundle, twin_example=twin, node_id=node_id, tier=kp, seed=seed
            )
            assert guard_findings == [], f"Guard findings for {node_id} KP{kp} seed={seed}: {guard_findings}"

            # Statement & Reason Picker contract assertions
            if bundle.ui_input_type == "statement_reason_picker":
                sr = bundle.statement_reason_spec
                assert sr is not None
                assert sr.mode == "single_step_reason"
                assert 4 <= len(sr.reason_bank) <= 5
                assert not has_competing_isosceles_reasons(sr.reason_bank)
                assert all(is_valid_caps_reason(r) for r in sr.reason_bank)

    # Every task declared in spec.json must be reachable
    spec = load_node_spec(node_id)
    expected_tasks = {
        task["task_id"]
        for tier in spec["difficulty_ladder"].values()
        for task in tier["tasks"]
    }
    assert seen_tasks == expected_tasks


@pytest.mark.parametrize("node_id", WAVE5A_NODE_IDS)
def test_wave5a_statement_reason_diagnostic_grading(node_id: str) -> None:
    """Test right-value/wrong-reason, wrong-value/right-reason, and both-right on every Wave 5A node."""
    node = SimpleNamespace(id=node_id)
    tested_sr = 0
    for kp in (1, 2, 3, 4):
        for seed in range(1, 6):
            bundle = generate_problem_for_node(
                node, cognitive_level=kp, seed=seed, is_placement_mc=False
            )
            if bundle.ui_input_type != "statement_reason_picker":
                continue
            tested_sr += 1
            assert bundle.statement_reason_spec is not None
            rows = parse_statement_reason_rows(bundle.canonical_expr_strings)
            assert rows is not None and len(rows) == 1
            stmt = rows[0]["statement"]
            correct_reason = rows[0]["reason"]
            accepted_reasons = list(
                bundle.accepted_reasons
                or bundle.statement_reason_spec.accepted_reasons
                or [correct_reason]
            )
            wrong_reason = next(
                r
                for r in bundle.statement_reason_spec.reason_bank
                if not any(reasons_equivalent(r, acc) for acc in accepted_reasons)
            )
            stmt_num = stmt.rstrip("°").strip()
            suffix = bundle.statement_reason_spec.rows[0].unit_suffix or ""
            stmt_with_unit = (
                stmt
                if (not suffix or suffix != "°" or stmt.endswith("°"))
                else f"{stmt}{suffix}"
            )
            digits_only = stmt_num.replace(" ", "")
            if digits_only.lstrip("-").isdigit():
                wrong_val = (
                    f"{int(digits_only) + 17}°"
                    if suffix == "°"
                    else f"{int(digits_only) + 17}"
                )
            else:
                wrong_val = "sqrt(997)"

            # 1. Both right (JSON payload with degree symbol if unit_suffix == '°')
            both_right = json.dumps(
                [{"row_id": "r1", "statement": stmt_with_unit, "reason": correct_reason}]
            )
            out_ok = _grade_bundle(bundle, both_right)
            assert out_ok.is_correct is True
            assert out_ok.reason == "MATCH"

            # 1b. Degree-symbol enforcement for Phase 2A straight/parallel/converse angle tasks
            if suffix == "°" and stmt.endswith("°"):
                missing_deg = json.dumps(
                    [{"row_id": "r1", "statement": stmt_num, "reason": correct_reason}]
                )
                out_deg = _grade_bundle(bundle, missing_deg)
                assert out_deg.is_correct is False
                assert out_deg.reason == "MISSING_DEGREE_SYMBOL"

            # 2. Right value + wrong reason -> REASON_MISMATCH
            right_val_wrong_reason = json.dumps(
                [{"row_id": "r1", "statement": stmt_with_unit, "reason": wrong_reason}]
            )
            out_r = _grade_bundle(bundle, right_val_wrong_reason)
            assert out_r.is_correct is False
            assert out_r.reason == "REASON_MISMATCH"

            # 3. Wrong value + right reason -> STATEMENT_MISMATCH
            wrong_val_right_reason = json.dumps(
                [{"row_id": "r1", "statement": wrong_val, "reason": correct_reason}]
            )
            out_s = _grade_bundle(bundle, wrong_val_right_reason)
            assert out_s.is_correct is False
            assert out_s.reason == "STATEMENT_MISMATCH"

    assert tested_sr >= 4


def test_wave5a_gr9_ssg_014_irregular_polygon_drawn_angles_within_3_degrees() -> None:
    """Verify drawn interior angles of irregular quads/pentagons match labelled values within <= 3°."""
    for task_id in (
        "irregular_quad_missing_sr",
        "irregular_pentagon_missing_sr",
        "irregular_quad_algebraic_sr",
    ):
        for seed in range(1, 20):
            node = SimpleNamespace(id="gr9_ssg_014")
            kp = 3 if task_id == "irregular_quad_missing_sr" else 4
            bundle = generate_problem_for_node(node, cognitive_level=kp, seed=seed)
            if bundle.task_id != task_id:
                continue
            spec = bundle.diagram_spec
            assert spec is not None
            pts = spec["points"]
            p = bundle.seed_parameters
            if task_id == "irregular_quad_missing_sr":
                expected = [int(p["a"]), int(p["b"]), int(p["c"]), int(p["x_val"])]
            elif task_id == "irregular_pentagon_missing_sr":
                expected = [int(p["a"]), int(p["b"]), int(p["c"]), int(p["d"]), int(p["x_val"])]
            else:
                expected = [int(p["ang1"]), int(p["ang2"]), int(p["a"]), int(p["b"])]

            assert len(spec["angles"]) == len(expected)
            for ang, exp_deg in zip(spec["angles"], expected, strict=True):
                v = (float(pts[ang["vertex"]]["x"]), float(pts[ang["vertex"]]["y"]))
                r1 = (float(pts[ang["ray1"]]["x"]), float(pts[ang["ray1"]]["y"]))
                r2 = (float(pts[ang["ray2"]]["x"]), float(pts[ang["ray2"]]["y"]))
                drawn = compute_angle_degrees(v, r1, r2)
                assert abs(drawn - float(exp_deg)) <= 3.0, (
                    f"{task_id} seed={seed}: drawn={drawn:.2f}° vs labelled={exp_deg}°"
                )


def test_wave5a_all_trap_diagnostics_fire_accurately() -> None:
    """Verify every declared trap_id across all 4 Wave 5A specs fires exact feedback."""
    # --- gr9_ssg_008 ---
    tested_008: set[str] = set()
    b_str = _find_bundle("gr9_ssg_008", "straight_line_angles_sr")
    p = b_str.seed_parameters
    trap_in = f"{360 - p['a']} | ∠s on a str. line"
    assert (
        evaluate_trap_diagnostics(
            b_str.trap_diagnostics_spec, task_id=b_str.task_id, raw_input=trap_in, seed_parameters=p, strict=True
        )
        == _expected_trap_feedback("gr9_ssg_008", "straight_line_point_sum_swap")
    )
    tested_008.add("straight_line_point_sum_swap")

    trap_eq = f"{p['a']} | ∠s on a str. line"
    assert (
        evaluate_trap_diagnostics(
            b_str.trap_diagnostics_spec, task_id=b_str.task_id, raw_input=trap_eq, seed_parameters=p, strict=True
        )
        == _expected_trap_feedback("gr9_ssg_008", "straight_line_treated_as_equal")
    )
    tested_008.add("straight_line_treated_as_equal")

    b_comp = _find_bundle("gr9_ssg_008", "complementary_right_angle_sr")
    p = b_comp.seed_parameters
    assert (
        evaluate_trap_diagnostics(
            b_comp.trap_diagnostics_spec,
            task_id=b_comp.task_id,
            raw_input=f"{180 - p['a']} | adj. compl. ∠s",
            seed_parameters=p,
            strict=True,
        )
        == _expected_trap_feedback("gr9_ssg_008", "complementary_used_180")
    )
    tested_008.add("complementary_used_180")
    assert tested_008 == _all_spec_trap_ids("gr9_ssg_008")

    # --- gr9_ssg_009 ---
    tested_009: set[str] = set()
    b_coint = _find_bundle("gr9_ssg_009", "parallel_coint_numeric_sr")
    p = b_coint.seed_parameters
    coint_r = parse_statement_reason_rows(b_coint.canonical_expr_strings)[0]["reason"]
    trap_in = json.dumps([{"row_id": "r1", "statement": f"{p['a']}°", "reason": coint_r}])
    assert (
        evaluate_trap_diagnostics(
            b_coint.trap_diagnostics_spec, task_id=b_coint.task_id, raw_input=trap_in, seed_parameters=p, strict=True
        )
        == _expected_trap_feedback("gr9_ssg_009", "coint_treated_as_equal")
    )
    tested_009.add("coint_treated_as_equal")

    b_corr = _find_bundle("gr9_ssg_009", "parallel_corr_numeric_sr")
    p = b_corr.seed_parameters
    corr_r = parse_statement_reason_rows(b_corr.canonical_expr_strings)[0]["reason"]
    assert (
        evaluate_trap_diagnostics(
            b_corr.trap_diagnostics_spec,
            task_id=b_corr.task_id,
            raw_input=json.dumps([{"row_id": "r1", "statement": f"{180 - p['a']}°", "reason": corr_r}]),
            seed_parameters=p,
            strict=True,
        )
        == _expected_trap_feedback("gr9_ssg_009", "corr_or_alt_subtracted_180")
    )
    tested_009.add("corr_or_alt_subtracted_180")

    b_zig = _find_bundle("gr9_ssg_009", "parallel_zigzag_crook_calc")
    p = b_zig.seed_parameters
    assert (
        evaluate_trap_diagnostics(
            b_zig.trap_diagnostics_spec,
            task_id=b_zig.task_id,
            raw_input=str(abs(p["a"] - p["b"])),
            seed_parameters=p,
            strict=True,
        )
        == _expected_trap_feedback("gr9_ssg_009", "zigzag_crook_subtracted")
    )
    tested_009.add("zigzag_crook_subtracted")
    assert tested_009 == _all_spec_trap_ids("gr9_ssg_009")

    # --- gr9_ssg_010 ---
    tested_010: set[str] = set()
    b_c_coint = _find_bundle("gr9_ssg_010", "converse_parallel_required_coint_sr")
    p = b_c_coint.seed_parameters
    assert (
        evaluate_trap_diagnostics(
            b_c_coint.trap_diagnostics_spec,
            task_id=b_c_coint.task_id,
            raw_input=json.dumps([{"row_id": "r1", "statement": f"{p['a']}°", "reason": "co-int. ∠s supp."}]),
            seed_parameters=p,
            strict=True,
        )
        == _expected_trap_feedback("gr9_ssg_010", "converse_coint_set_equal")
    )
    tested_010.add("converse_coint_set_equal")

    b_c_str = _find_bundle("gr9_ssg_010", "converse_straight_line_required_sr")
    p = b_c_str.seed_parameters
    assert (
        evaluate_trap_diagnostics(
            b_c_str.trap_diagnostics_spec,
            task_id=b_c_str.task_id,
            raw_input=json.dumps([{"row_id": "r1", "statement": f"{360 - p['a']}°", "reason": "adj. ∠s supp."}]),
            seed_parameters=p,
            strict=True,
        )
        == _expected_trap_feedback("gr9_ssg_010", "converse_straight_line_used_360")
    )
    tested_010.add("converse_straight_line_used_360")

    b_c_two = _find_bundle("gr9_ssg_010", "converse_twostep_alt_sr")
    p = b_c_two.seed_parameters
    assert (
        evaluate_trap_diagnostics(
            b_c_two.trap_diagnostics_spec,
            task_id=b_c_two.task_id,
            raw_input=json.dumps([{"row_id": "r1", "statement": f"{p['c']}°", "reason": "alt. ∠s ="}]),
            seed_parameters=p,
            strict=True,
        )
        == _expected_trap_feedback("gr9_ssg_010", "converse_twostep_copied_adjacent")
    )
    tested_010.add("converse_twostep_copied_adjacent")
    assert tested_010 == _all_spec_trap_ids("gr9_ssg_010")

    # --- gr9_ssg_001 ---
    tested_001: set[str] = set()
    b_ext = _find_bundle("gr9_ssg_001", "exterior_angle_find_ext_sr")
    p = b_ext.seed_parameters
    assert (
        evaluate_trap_diagnostics(
            b_ext.trap_diagnostics_spec,
            task_id=b_ext.task_id,
            raw_input=f"{180 - p['a'] - p['b']} | ext. ∠ of △",
            seed_parameters=p,
            strict=True,
        )
        == _expected_trap_feedback("gr9_ssg_001", "exterior_adjacent_confusion")
    )
    tested_001.add("exterior_adjacent_confusion")

    b_iso = _find_bundle("gr9_ssg_001", "triangle_isosceles_find_base_calc")
    p = b_iso.seed_parameters
    assert (
        evaluate_trap_diagnostics(
            b_iso.trap_diagnostics_spec,
            task_id=b_iso.task_id,
            raw_input=str(180 - p["apex"]),
            seed_parameters=p,
            strict=True,
        )
        == _expected_trap_feedback("gr9_ssg_001", "isosceles_forgot_divide_by_two")
    )
    tested_001.add("isosceles_forgot_divide_by_two")

    b_sum = _find_bundle("gr9_ssg_001", "triangle_interior_sum_sr")
    p = b_sum.seed_parameters
    assert (
        evaluate_trap_diagnostics(
            b_sum.trap_diagnostics_spec,
            task_id=b_sum.task_id,
            raw_input=f"{360 - p['a'] - p['b']} | sum of ∠s in △",
            seed_parameters=p,
            strict=True,
        )
        == _expected_trap_feedback("gr9_ssg_001", "triangle_sum_used_360")
    )
    tested_001.add("triangle_sum_used_360")
    assert tested_001 == _all_spec_trap_ids("gr9_ssg_001")

    # --- gr9_ssg_005 ---
    tested_005: set[str] = set()
    b_p_leg = _find_bundle("gr9_ssg_005", "pythagoras_shorter_side_triple_sr")
    p = b_p_leg.seed_parameters
    assert (
        evaluate_trap_diagnostics(
            b_p_leg.trap_diagnostics_spec,
            task_id=b_p_leg.task_id,
            raw_input=f"{p['c'] * p['c'] + p['b'] * p['b']} | Pythagoras",
            seed_parameters=p,
            strict=True,
        )
        == _expected_trap_feedback("gr9_ssg_005", "pythagoras_added_instead_of_subtracted")
    )
    tested_005.add("pythagoras_added_instead_of_subtracted")

    b_p_hyp = _find_bundle("gr9_ssg_005", "pythagoras_hypotenuse_triple_sr")
    p = b_p_hyp.seed_parameters
    assert (
        evaluate_trap_diagnostics(
            b_p_hyp.trap_diagnostics_spec,
            task_id=b_p_hyp.task_id,
            raw_input=f"{p['a'] * p['a'] + p['b'] * p['b']} | Pythagoras",
            seed_parameters=p,
            strict=True,
        )
        == _expected_trap_feedback("gr9_ssg_005", "pythagoras_forgot_square_root")
    )
    tested_005.add("pythagoras_forgot_square_root")

    assert (
        evaluate_trap_diagnostics(
            b_p_hyp.trap_diagnostics_spec,
            task_id=b_p_hyp.task_id,
            raw_input=f"{p['a'] + p['b']} | Pythagoras",
            seed_parameters=p,
            strict=True,
        )
        == _expected_trap_feedback("gr9_ssg_005", "pythagoras_added_sides_without_squaring")
    )
    tested_005.add("pythagoras_added_sides_without_squaring")
    assert tested_005 == _all_spec_trap_ids("gr9_ssg_005")

    # --- gr9_ssg_002 ---
    tested_002: set[str] = set()
    b_pg = _find_bundle("gr9_ssg_002", "parallelogram_opp_angles_sr")
    p = b_pg.seed_parameters
    trap_val = (180 - p["a"] - p["c"]) / p["m"]
    assert (
        evaluate_trap_diagnostics(
            b_pg.trap_diagnostics_spec,
            task_id=b_pg.task_id,
            raw_input=f"{trap_val}° | opp. ∠s of ∥gram",
            seed_parameters=p,
            strict=True,
        )
        == _expected_trap_feedback("gr9_ssg_002", "parallelogram_opp_angles_sum_180")
    )
    tested_002.add("parallelogram_opp_angles_sum_180")

    b_rh = _find_bundle("gr9_ssg_002", "rhombus_diags_perp_sr")
    p = b_rh.seed_parameters
    trap_val = (180 - p["c"]) / p["m"]
    assert (
        evaluate_trap_diagnostics(
            b_rh.trap_diagnostics_spec,
            task_id=b_rh.task_id,
            raw_input=f"{trap_val} | diags of rhombus bisect at 90°",
            seed_parameters=p,
            strict=True,
        )
        == _expected_trap_feedback("gr9_ssg_002", "rhombus_square_diags_assumed_180")
    )
    tested_002.add("rhombus_square_diags_assumed_180")

    b_kf = _find_bundle("gr9_ssg_002", "kite_full_quad_angle_calc")
    p = b_kf.seed_parameters
    assert (
        evaluate_trap_diagnostics(
            b_kf.trap_diagnostics_spec,
            task_id=b_kf.task_id,
            raw_input=str(360 - p["a"] - p["c"]),
            seed_parameters=p,
            strict=True,
        )
        == _expected_trap_feedback("gr9_ssg_002", "kite_forgot_divide_by_two")
    )
    tested_002.add("kite_forgot_divide_by_two")
    assert tested_002 == _all_spec_trap_ids("gr9_ssg_002")

    # --- gr9_ssg_014 ---
    tested_014: set[str] = set()
    b_ps = _find_bundle("gr9_ssg_014", "polygon_interior_sum_sr")
    p = b_ps.seed_parameters
    assert (
        evaluate_trap_diagnostics(
            b_ps.trap_diagnostics_spec,
            task_id=b_ps.task_id,
            raw_input=f"{p['n'] * 180} | sum of int. ∠s of n-gon = (n - 2) × 180°",
            seed_parameters=p,
            strict=True,
        )
        == _expected_trap_feedback("gr9_ssg_014", "polygon_forgot_minus_two")
    )
    tested_014.add("polygon_forgot_minus_two")

    b_rp = _find_bundle("gr9_ssg_014", "regular_polygon_interior_sr")
    p = b_rp.seed_parameters
    assert (
        evaluate_trap_diagnostics(
            b_rp.trap_diagnostics_spec,
            task_id=b_rp.task_id,
            raw_input=f"{p['S']} | regular polygon: equal int. ∠s",
            seed_parameters=p,
            strict=True,
        )
        == _expected_trap_feedback("gr9_ssg_014", "regular_polygon_sum_not_single")
    )
    tested_014.add("regular_polygon_sum_not_single")

    b_ip = _find_bundle("gr9_ssg_014", "irregular_pentagon_missing_sr")
    p = b_ip.seed_parameters
    assert (
        evaluate_trap_diagnostics(
            b_ip.trap_diagnostics_spec,
            task_id=b_ip.task_id,
            raw_input=f"{720 - p['known_sum']} | sum of int. ∠s of pentagon = 540°",
            seed_parameters=p,
            strict=True,
        )
        == _expected_trap_feedback("gr9_ssg_014", "pentagon_used_hexagon_sum")
    )
    tested_014.add("pentagon_used_hexagon_sum")
    assert tested_014 == _all_spec_trap_ids("gr9_ssg_014")


@pytest.mark.asyncio
async def test_wave5a_async_practice_next_and_submit_roundtrip() -> None:
    """Full async /v1/practice/next + /v1/practice/submit round-trip for all 4 Wave 5A nodes."""
    nodes, edges = load_and_validate_seed_files(_ROOT_DIR)
    graph = ImmutableCAPSGraph.from_records(nodes, edges)

    engine = create_async_engine("sqlite+aiosqlite:///:memory:", future=True)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    session_maker = async_sessionmaker(bind=engine, class_=AsyncSession, expire_on_commit=False)

    async with session_maker() as db_session:
        await seed_curriculum_to_db(db_session, nodes, edges)
        learner_id = uuid.uuid4()
        db_session.add(Profile(id=learner_id, display_name="Amahle", enrolled_grade=9, total_xp=0))
        for nid in WAVE5A_NODE_IDS:
            db_session.add(
                LearnerNodeState(
                    learner_id=learner_id,
                    node_id=nid,
                    status=NodeStatusEnum.UNLOCKED.value,
                )
            )
        await db_session.commit()

        app = create_app()
        app.state.caps_graph = graph

        async def _override_get_db() -> AsyncGenerator[AsyncSession, None]:
            yield db_session

        app.dependency_overrides[get_db_session] = _override_get_db

        async with AsyncClient(
            transport=ASGITransport(app=app), base_url="http://testserver"
        ) as client:
            for node_id in WAVE5A_NODE_IDS:
                resp_next = await client.get(
                    "/v1/practice/next",
                    params={
                        "learner_id": str(learner_id),
                        "node_id": node_id,
                        "cognitive_level": 1,
                        "seed": 1,
                    },
                )
                assert resp_next.status_code == 200, f"/v1/practice/next failed for {node_id}"
                data = resp_next.json()

                # Client payload includes valid diagram_spec, worked_example, twin_example, statement_reason_spec
                assert data["diagram_spec"] is not None
                assert validate_diagram_spec(data["diagram_spec"]) == []
                assert data["statement_reason_spec"] is not None
                assert "canonical_expr_strings" not in data

                we = InteractiveWorkedExample.model_validate(data["worked_example"])
                twin = InteractiveWorkedExample.model_validate(data["twin_example"])
                assert we.diagram_spec is not None and validate_diagram_spec(we.diagram_spec) == []
                assert twin.diagram_spec is not None and validate_diagram_spec(twin.diagram_spec) == []

                pid = uuid.UUID(data["problem_instance_id"])
                sess = await db_session.get(ActiveProblemSession, pid)
                assert sess is not None
                canon = sess.canonical_solution_server_only["canonical_expr_strings"]
                parsed_rows = parse_statement_reason_rows(canon)
                assert parsed_rows is not None and len(parsed_rows) == 1
                exp_stmt = parsed_rows[0]["statement"]
                row_suffix = (data["statement_reason_spec"]["rows"][0].get("unit_suffix") or "")
                exp_stmt_deg = (
                    exp_stmt
                    if (row_suffix != "°" or exp_stmt.endswith("°"))
                    else f"{exp_stmt}°"
                )
                exp_reason = parsed_rows[0]["reason"]
                bank = data["statement_reason_spec"]["reason_bank"]
                assert normalise_caps_reason(exp_reason) in {
                    normalise_caps_reason(r) for r in bank
                }
                accepted_rs = (
                    data["statement_reason_spec"].get("accepted_reasons") or [exp_reason]
                )
                wrong_reason = next(
                    r for r in bank if not any(reasons_equivalent(r, acc) for acc in accepted_rs)
                )

                # Submit right value + wrong reason -> INCORRECT with reason feedback
                resp_wrong = await client.post(
                    "/v1/practice/submit",
                    json={
                        "learner_id": str(learner_id),
                        "problem_instance_id": str(pid),
                        "raw_input": json.dumps(
                            [{"row_id": "r1", "statement": exp_stmt_deg, "reason": wrong_reason}]
                        ),
                        "response_time_ms": 4800,
                        "event_id": str(uuid.uuid4()),
                        "client_timestamp": datetime.now(UTC).isoformat(),
                    },
                )
                assert resp_wrong.status_code == 200
                wrong_json = resp_wrong.json()
                assert wrong_json["evaluation_status"] == EvaluationStatusEnum.INCORRECT.value
                assert "reason" in wrong_json["feedback_sa_latex"].lower()

                # Submit both right -> CORRECT (using retry_working_spec steps when configured)
                retry_spec = sess.canonical_solution_server_only.get("retry_working_spec")
                if retry_spec and retry_spec.get("steps"):
                    s1 = retry_spec["steps"][0]
                    ok_payload_rows = [
                        {
                            "row_id": s1.get("row_id", "s1"),
                            "statement": s1["equation"],
                            "reason": s1.get("reason") or exp_reason,
                        },
                        {
                            "row_id": retry_spec["steps"][-1].get("row_id", "s2"),
                            "statement": exp_stmt_deg,
                            "reason": exp_reason,
                        },
                    ]
                else:
                    ok_payload_rows = [
                        {"row_id": "r1", "statement": exp_stmt_deg, "reason": exp_reason}
                    ]

                resp_ok = await client.post(
                    "/v1/practice/submit",
                    json={
                        "learner_id": str(learner_id),
                        "problem_instance_id": str(pid),
                        "raw_input": json.dumps(ok_payload_rows),
                        "response_time_ms": 5100,
                        "event_id": str(uuid.uuid4()),
                        "client_timestamp": datetime.now(UTC).isoformat(),
                    },
                )
                assert resp_ok.status_code == 200
                ok_json = resp_ok.json()
                assert ok_json["evaluation_status"] == EvaluationStatusEnum.CORRECT.value

    await engine.dispose()


def test_phase2b_gr9_ssg_005_pythagoras_and_converse_contract() -> None:
    """Verify gr9_ssg_005 Pythagoras right-angle markers, converse zero-90°-spoiler, and length grading."""
    # Right-angled Pythagoras tasks must draw a kind='right' marker and pass without '°'
    for task_id in (
        "pythagoras_hypotenuse_triple_sr",
        "pythagoras_shorter_side_triple_sr",
        "pythagoras_hypotenuse_decimal_calc",
        "pythagoras_shorter_side_decimal_calc",
        "pythagoras_surd_exact_sr",
    ):
        b = _find_bundle("gr9_ssg_005", task_id)
        assert b.diagram_spec is not None
        assert any(
            str(ang.get("kind", "")).lower() == "right"
            for ang in b.diagram_spec.get("angles", [])
        ), f"Expected right-angle marker on {task_id}"
        assert b.seed_parameters.get("require_degree_symbol") is False
        assert b.retry_working_spec is not None
        assert b.accepted_setups is not None and len(b.accepted_setups) >= 2

    # Converse tasks must NEVER draw a 90° right-angle marker before proving it
    for conv_task in ("pythagoras_converse_test_mcq", "pythagoras_converse_required_sr"):
        b_conv = _find_bundle("gr9_ssg_005", conv_task, kps=(4,))
        assert b_conv.diagram_spec is not None
        assert all(
            str(ang.get("kind", "")).lower() != "right"
            for ang in b_conv.diagram_spec.get("angles", [])
        ), f"Converse task {conv_task} must not draw a 90° square marker"

    # Decimal-comma rounding (ROUND_HALF_UP) grades cleanly without degree symbol
    b_dec = _find_bundle("gr9_ssg_005", "pythagoras_hypotenuse_decimal_calc", kps=(2,))
    out_dec = _grade_bundle(b_dec, b_dec.canonical_expr_strings[0])
    assert out_dec.is_correct is True


def test_phase2b_gr9_ssg_002_trapezium_diagonal_halo_and_para_gram() -> None:
    """Verify gr9_ssg_002 Trapezium task, diagonal labelHalo, and zero legacy ∥m notation."""
    from generators.grade9._geometry_layout import validate_internal_diagonal_label_placement

    # 1. Trapezium task has exactly one pair of parallel arrows and co-int. ∠s reason
    b_trap = _find_bundle("gr9_ssg_002", "trapezium_coint_angles_sr", kps=(1,))
    assert b_trap.diagram_spec is not None
    parallel_segs = [
        s for s in b_trap.diagram_spec["segments"] if int(s.get("parallelMarks", 0)) > 0
    ]
    assert len(parallel_segs) == 2
    assert b_trap.statement_reason_spec is not None
    assert "co-int. ∠s;" in b_trap.canonical_expr_strings[0]

    # 2. Internal diagonal half-segments use labelHalo=True and pass Guard 3
    b_diag = _find_bundle("gr9_ssg_002", "parallelogram_diags_bisect_sr", kps=(1,))
    assert b_diag.diagram_spec is not None
    labeled_internals = [
        s
        for s in b_diag.diagram_spec["segments"]
        if s.get("style") == "internal" and s.get("label")
    ]
    assert len(labeled_internals) == 2
    assert all(s.get("labelHalo") is True for s in labeled_internals)
    assert validate_internal_diagonal_label_placement(b_diag.diagram_spec) == []

    # 3. Zero primary displayed '∥m' or '\\parallel\\text{m}' across gr9_ssg_002 bundles
    node = SimpleNamespace(id="gr9_ssg_002")
    for kp in (1, 2, 3, 4):
        for seed in range(1, 10):
            b = generate_problem_for_node(node, cognitive_level=kp, seed=seed)
            joined = " ".join(
                [
                    b.prompt_sa_latex,
                    *b.canonical_expr_strings,
                    *b.solution_steps_sa_latex,
                    *(b.statement_reason_spec.reason_bank if b.statement_reason_spec else []),
                ]
            )
            assert "∥m" not in joined
            assert r"\parallel\text{m}" not in joined


def test_phase2b_gr9_ssg_001_classification_and_equilateral_multipath() -> None:
    """Verify gr9_ssg_001 side/angle classification MCQ and equilateral multi-path accepted_setups."""
    b_cls = _find_bundle("gr9_ssg_001", "triangle_classify_mcq", kps=(1,))
    assert b_cls.ui_input_type == "single_select_mcq"
    assert b_cls.mc_options is not None and len(b_cls.mc_options) == 4

    b_eq = _find_bundle("gr9_ssg_001", "triangle_equilateral_algebra_sr", kps=(1,))
    assert b_eq.accepted_setups is not None
    eq_reasons = {r for setup in b_eq.accepted_setups for r in setup.get("reasons", [])}
    assert "equilateral △" in eq_reasons
    assert "sum of ∠s in △" in eq_reasons
    assert any("= 60" in str(setup.get("equation", "")) for setup in b_eq.accepted_setups)
    assert any("= 180" in str(setup.get("equation", "")) for setup in b_eq.accepted_setups)
