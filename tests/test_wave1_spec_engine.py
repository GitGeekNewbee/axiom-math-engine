"""Unit & integration tests for compiled blueprint nodes (Wave 1 + Wave 2 + Wave 3A), grading modes, and live trap_diagnostics."""

from __future__ import annotations

import importlib
import uuid
from datetime import UTC, datetime
from types import SimpleNamespace

import pytest
from app.adaptive.perseverance_fsm import (
    MasteryPolicy,
    compute_kp_mastery_state,
    get_mastery_policy_for_node,
)
from app.curriculum.graph import ImmutableCAPSGraph
from app.db.models import (
    ActiveProblemSession,
    EvaluationStatusEnum,
    FSMStateEnum,
    LearnerNodeState,
    NodeStatusEnum,
    Profile,
)
from app.generators.grading import GRADING_MODE_REGISTRY, GradingMode, grade_submission
from app.generators.registry import generate_problem_for_node
from app.generators.spec_engine import (
    format_sa_decimal,
    interpolate_target_answer,
    interpolate_template,
    load_curriculum_graph,
    load_node_spec,
    validate_locked_mastery_rules,
)
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession


def test_double_bracket_interpolation_preserves_latex_braces() -> None:
    """[[param]] interpolation replaces parameters without colliding with LaTeX {} braces."""
    tpl = r"Simplify $\sqrt{\frac{[[num]]}{[[k]]}}$ and $\mathbb{N}_0 = \{0; 1; [[n]]\}$."
    rendered = interpolate_template(tpl, {"num": 12, "k": 3, "n": 2})
    assert rendered == r"Simplify $\sqrt{\frac{12}{3}}$ and $\mathbb{N}_0 = \{0; 1; 2\}$."

    assert interpolate_target_answer("[[expected_sets]]", {"expected_sets": ["Q", "R"]}) == ["Q", "R"]
    assert interpolate_target_answer(["[[k]]", "[[k_next]]"], {"k": 3, "k_next": 4}) == ["3", "4"]

    with pytest.raises(KeyError, match="missing_key"):
        interpolate_template("Value is $[[missing_key]]$.", {})


def test_all_seven_grading_modes_registered_and_comma_dot_support() -> None:
    """Verify all 7 grading modes are registered and currency/numeric enforce strict SA decimal commas (,)."""
    expected_modes = {
        GradingMode.SYMBOLIC_EXACT,
        GradingMode.CURRENCY_ROUNDED,
        GradingMode.NUMERIC_ROUNDED,
        GradingMode.RATIO_EXACT,
        GradingMode.SET_CLASSIFICATION,
        GradingMode.INTEGER_BOUNDS,
        GradingMode.PER_TASK,
    }
    assert expected_modes.issubset(GRADING_MODE_REGISTRY.keys())

    # 1. symbolic_exact
    assert grade_submission("3x + 12", ["3*x + 12"], "symbolic_exact").is_correct
    assert not grade_submission("3x + 4", ["3*x + 12"], "symbolic_exact").is_correct

    # 2. currency_rounded (±0.02): accepts SA decimal comma (,) and intercepts Anglo decimal point (.)
    assert grade_submission("R1 250,50", ["1250,50"], "currency_rounded", rounding={"tolerance": 0.02}).is_correct
    assert grade_submission("1250,52", ["1250,50"], "currency_rounded", rounding={"tolerance": 0.02}).is_correct
    assert not grade_submission("1250,90", ["1250,50"], "currency_rounded", rounding={"tolerance": 0.02}).is_correct
    for dot_currency in ("R1250.50", "1250.52"):
        dot_res = grade_submission(dot_currency, ["1250,50"], "currency_rounded", rounding={"tolerance": 0.02})
        assert not dot_res.is_correct
        assert dot_res.reason == "FORMAT_INTERCEPT"
        assert "decimal comma" in (dot_res.detail_message or "").lower()

    # 3. numeric_rounded (±0.01): accepts SA decimal comma (,) and intercepts Anglo decimal point (.)
    assert grade_submission("0,60; 100", ["0,60", "100"], "numeric_rounded", rounding={"tolerance": 0.01}).is_correct
    assert not grade_submission("0,80; 100", ["0,60", "100"], "numeric_rounded", rounding={"tolerance": 0.01}).is_correct
    dot_num = grade_submission("0.60; 100", ["0,60", "100"], "numeric_rounded", rounding={"tolerance": 0.01})
    assert not dot_num.is_correct
    assert dot_num.reason == "FORMAT_INTERCEPT"
    assert "decimal comma" in (dot_num.detail_message or "").lower()

    # 4. ratio_exact (rejects unreduced ratios)
    assert grade_submission("3:5", ["3:5"], "ratio_exact").is_correct
    unreduced = grade_submission("6:10", ["3:5"], "ratio_exact")
    assert not unreduced.is_correct
    assert unreduced.reason == "FORM_MISMATCH"

    # 5. set_classification (order-independent set equality)
    assert grade_submission("R; Q; Z", ["Z", "Q", "R"], "set_classification").is_correct
    assert not grade_submission("N0; Z; Q; R", ["Z", "Q", "R"], "set_classification").is_correct

    # 6. integer_bounds
    assert grade_submission("3; 4", ["3", "4"], "integer_bounds").is_correct
    assert not grade_submission("9; 16", ["3", "4"], "integer_bounds").is_correct

    # 7. per_task multi-part delegation
    assert grade_submission(
        "1500; R6,90; straight line",
        ["1500", "6,90", "Straight line"],
        "per_task",
        rounding={"tolerance": 0.02},
        part_grading_modes=["numeric_rounded", "currency_rounded", "symbolic_exact"],
    ).is_correct
    dot_per_task = grade_submission(
        "1500; R6.90; straight line",
        ["1500", "6,90", "Straight line"],
        "per_task",
        rounding={"tolerance": 0.02},
        part_grading_modes=["numeric_rounded", "currency_rounded", "symbolic_exact"],
    )
    assert not dot_per_task.is_correct
    assert dot_per_task.reason == "FORMAT_INTERCEPT"
    assert "decimal comma" in (dot_per_task.detail_message or "").lower()
    assert not grade_submission(
        "1500; R6,90; Hyperbola",
        ["1500", "6,90", "Straight line"],
        "per_task",
        rounding={"tolerance": 0.02},
        part_grading_modes=["numeric_rounded", "currency_rounded", "symbolic_exact"],
    ).is_correct


def test_locked_mastery_rules_enforced_for_all_16_nodes() -> None:
    """Verify 5 + hard_reset for single_answer/guided_steps and 3 + soft_decrement for multi_part_scenario."""
    with pytest.raises(ValueError, match="Locked mastery rule violation"):
        validate_locked_mastery_rules("single_answer", 3, "hard_reset")
    with pytest.raises(ValueError, match="Locked mastery rule violation"):
        validate_locked_mastery_rules("multi_part_scenario", 3, "hard_reset")

    ok = (EvaluationStatusEnum.CORRECT.value, FSMStateEnum.COMPLETED.value)
    miss = (EvaluationStatusEnum.INCORRECT.value, FSMStateEnum.S1_SOCRATIC_RETRY.value)

    # single_answer (gr9_fin_001): 5 consecutive with hard_reset
    single_policy = get_mastery_policy_for_node("gr9_fin_001")
    assert single_policy == MasteryPolicy("single_answer", 5, "hard_reset", 2)
    st4 = compute_kp_mastery_state([ok, ok, ok, ok], mastery_policy=single_policy)
    assert st4.streak == 4 and st4.required == 5 and not st4.mastered
    st_reset = compute_kp_mastery_state([ok, ok, ok, ok, miss], mastery_policy=single_policy)
    assert st_reset.streak == 0 and not st_reset.mastered
    st5 = compute_kp_mastery_state([ok, ok, ok, ok, ok], mastery_policy=single_policy)
    assert st5.streak == 5 and st5.mastered

    # multi_part_scenario (gr9_fin_003 & gr9_fin_006): 3 consecutive with soft_decrement
    for nid in ("gr9_fin_003", "gr9_fin_006", "gr9_rat_002"):
        multi_policy = get_mastery_policy_for_node(nid)
        assert multi_policy == MasteryPolicy("multi_part_scenario", 3, "soft_decrement", 2)
        st_soft = compute_kp_mastery_state([ok, ok, miss], mastery_policy=multi_policy)
        assert st_soft.streak == 1 and st_soft.required == 3 and not st_soft.mastered
        st_done = compute_kp_mastery_state([ok, ok, miss, ok, ok], mastery_policy=multi_policy)
        assert st_done.streak == 3 and st_done.mastered


def test_all_16_wave1_and_wave2_nodes_wired_into_graph_and_generators(
    caps_graph: ImmutableCAPSGraph,
) -> None:
    """Confirm every compiled blueprint (20+: Wave 1, Wave 2, Wave 3A) is loaded in the graph with lesson.md, prereqs, and FIRe weights."""
    compiled = load_curriculum_graph()
    assert compiled["node_count"] >= 20
    assert len(compiled["nodes"]) == compiled["node_count"]
    assert caps_graph.blueprint_node_count == compiled["node_count"]

    for node_id, meta in compiled["nodes"].items():
        spec = load_node_spec(node_id)
        mod = importlib.import_module(meta["generator_module"])
        assert mod is not None
        assert caps_graph.has_node(node_id)
        assert caps_graph.has_blueprint_node(node_id)
        assert caps_graph.get_prerequisites(node_id) == tuple(meta["prerequisite_ids"])
        assert caps_graph.get_fire_credit_weights(node_id) == meta["fire_credit_weights"]
        lesson_md = caps_graph.get_lesson_markdown(node_id)
        assert lesson_md is not None and "## Key Vocabulary" in lesson_md

        bundle = generate_problem_for_node(SimpleNamespace(id=node_id), cognitive_level=1, seed=1)
        assert bundle.node_id == node_id
        assert bundle.working_mode == spec["working_mode"]
        assert bundle.mastery_streak_required == spec["mastery_streak_required"]
        assert bundle.streak_reset_policy == spec["streak_reset_policy"]


@pytest.mark.asyncio
async def test_curriculum_blueprint_endpoints_and_live_trap_diagnostics_feedback(
    async_client: AsyncClient,
    db_session: AsyncSession,
) -> None:
    """Verify curriculum endpoints serve all compiled blueprints + lesson.md, and /v1/practice/submit returns exact spec trap feedback."""
    # 1. Curriculum blueprints catalog endpoint serves all 20+ nodes
    cat_resp = await async_client.get("/v1/curriculum/blueprints")
    assert cat_resp.status_code == 200
    cat_data = cat_resp.json()
    assert cat_data["node_count"] >= 20
    assert len(cat_data["nodes"]) == cat_data["node_count"]
    assert all(item["has_lesson_markdown"] for item in cat_data["nodes"])

    # 2. Individual lesson endpoint serves full lesson.md, prerequisites, and fire_credit_weights
    lesson_resp = await async_client.get("/v1/curriculum/nodes/gr9_fin_001/lesson")
    assert lesson_resp.status_code == 200
    lesson_data = lesson_resp.json()
    assert lesson_data["prerequisite_ids"] == ["gr9_rat_001"]
    assert lesson_data["fire_credit_weights"] == {"gr9_rat_001": 0.25}
    assert "## Key Vocabulary" in lesson_data["lesson_markdown"]

    # 3. Create learner profile and unlock tested nodes
    learner_id = uuid.uuid4()
    db_session.add(Profile(id=learner_id, display_name="Naledi", enrolled_grade=9, total_xp=0))
    for nid in ("gr9_fin_001", "gr9_rat_001"):
        db_session.add(
            LearnerNodeState(
                learner_id=learner_id,
                node_id=nid,
                status=NodeStatusEnum.UNLOCKED.value,
            )
        )
    await db_session.commit()

    # 4. Live trap test A: gr9_fin_001 VAT-inclusive removal -> subtract 15% directly (price_incl * 0.85)
    fin_spec = load_node_spec("gr9_fin_001")
    expected_vat_feedback = next(
        t["feedback"]
        for t in fin_spec["trap_diagnostics"]
        if t["trap_id"] == "subtracted_15_percent_to_remove_vat"
    )
    next_fin = await async_client.get(
        "/v1/practice/next",
        params={"learner_id": str(learner_id), "node_id": "gr9_fin_001", "cognitive_level": 3, "seed": 1},
    )
    assert next_fin.status_code == 200
    fin_data = next_fin.json()
    assert fin_data["lesson_markdown"] is not None
    fin_pid = uuid.UUID(fin_data["problem_instance_id"])
    fin_session = await db_session.get(ActiveProblemSession, fin_pid)
    assert fin_session is not None
    price_incl = float(fin_session.seed_parameters["price_incl"])
    vat_trap_input = format_sa_decimal(round(price_incl * 0.85, 2), 2)

    sub_fin = await async_client.post(
        "/v1/practice/submit",
        json={
            "learner_id": str(learner_id),
            "problem_instance_id": str(fin_pid),
            "raw_input": vat_trap_input,
            "response_time_ms": 2200,
            "event_id": str(uuid.uuid4()),
            "client_timestamp": datetime.now(UTC).isoformat(),
        },
    )
    assert sub_fin.status_code == 200
    assert sub_fin.json()["evaluation_status"] == EvaluationStatusEnum.INCORRECT.value
    assert sub_fin.json()["feedback_sa_latex"] == expected_vat_feedback

    # 5. Live trap test B: gr9_rat_001 scaling -> invert the ratio fraction ((den / num) * original_value)
    rat_spec = load_node_spec("gr9_rat_001")
    expected_ratio_feedback = next(
        t["feedback"]
        for t in rat_spec["trap_diagnostics"]
        if t["trap_id"] == "inverted_scale_fraction"
    )
    # Find a seed at KP=3 that generates scale_trap_ascending_or_rounded
    rat_pid = None
    rat_session = None
    for seed_try in range(1, 20):
        resp = await async_client.get(
            "/v1/practice/next",
            params={"learner_id": str(learner_id), "node_id": "gr9_rat_001", "cognitive_level": 3, "seed": seed_try},
        )
        assert resp.status_code == 200
        pid_cand = uuid.UUID(resp.json()["problem_instance_id"])
        sess_cand = await db_session.get(ActiveProblemSession, pid_cand)
        if sess_cand and sess_cand.seed_parameters.get("task_id") == "scale_trap_ascending_or_rounded":
            rat_pid = pid_cand
            rat_session = sess_cand
            break
    assert rat_pid is not None and rat_session is not None
    sp = rat_session.seed_parameters
    inverted_val = round((float(sp["den"]) / float(sp["num"])) * float(sp["value"]), 2)
    inverted_input = format_sa_decimal(inverted_val, 2)

    sub_rat = await async_client.post(
        "/v1/practice/submit",
        json={
            "learner_id": str(learner_id),
            "problem_instance_id": str(rat_pid),
            "raw_input": inverted_input,
            "response_time_ms": 2100,
            "event_id": str(uuid.uuid4()),
            "client_timestamp": datetime.now(UTC).isoformat(),
        },
    )
    assert sub_rat.status_code == 200
    assert sub_rat.json()["evaluation_status"] == EvaluationStatusEnum.INCORRECT.value
    assert sub_rat.json()["feedback_sa_latex"] == expected_ratio_feedback


def test_parenthesised_swapped_xy_coordinates_trap_detection() -> None:
    """_split_raw_steps unwraps outer (...) so swapped_xy_coordinates catches (-3 ; -1) and -3; -1."""
    from app.generators.spec_engine import evaluate_trap_diagnostics

    spec = load_node_spec("gr9_pfa_014")
    traps = spec["trap_diagnostics"]
    expected_feedback = next(
        t["feedback"] for t in traps if t["trap_id"] == "swapped_xy_coordinates"
    )
    params = {"task_id": "pfa_read_coords_all_quadrants", "target_x": -1, "target_y": -3}

    for swapped_raw in ("(-3 ; -1)", r"(-3\ ;\ -1)", "-3; -1", "$(-3 ; -1)$"):
        fb = evaluate_trap_diagnostics(
            traps,
            task_id="pfa_read_coords_all_quadrants",
            raw_input=swapped_raw,
            seed_parameters=params,
            strict=True,
        )
        assert fb == expected_feedback, f"Expected swapped_xy_coordinates for {swapped_raw!r}, got {fb!r}"

    # Correct coordinate order must not trigger swapped_xy_coordinates
    assert (
        evaluate_trap_diagnostics(
            traps,
            task_id="pfa_read_coords_all_quadrants",
            raw_input="(-1 ; -3)",
            seed_parameters=params,
            strict=True,
        )
        is None
    )


def test_single_scalar_sign_traps_fire_when_submitted_c_is_none() -> None:
    """Single-scalar sign traps in gr9_pfa_014/015/017 fire cleanly when submitted_c is None."""
    from app.generators.spec_engine import evaluate_trap_diagnostics

    cases = [
        (
            "gr9_pfa_014",
            "wrong_sign_coordinate",
            "pfa_table_method_integer",
            {"task_id": "pfa_table_method_integer", "target_x": 2, "target_y": 5, "ans_float": 5.0},
            "-5",
            "(-5 ; 1)",
        ),
        (
            "gr9_pfa_015",
            "wrong_sign_gradient_or_intercept",
            "pfa_calc_gradient",
            {"task_id": "pfa_calc_gradient", "ans_float": -1.5, "inv_float": -2.0 / 3.0},
            "3/2",
            "(3/2 ; 0)",
        ),
        (
            "gr9_pfa_017",
            "wrong_sign_answer",
            "pfa_origin_and_45_deg_lines",
            {"task_id": "pfa_origin_and_45_deg_lines", "ans_float": 2.0},
            "-2",
            "(-2 ; 1)",
        ),
    ]

    for node_id, trap_id, task_id, params, scalar_wrong, pair_input in cases:
        spec = load_node_spec(node_id)
        traps = spec["trap_diagnostics"]
        expected_fb = next(t["feedback"] for t in traps if t["trap_id"] == trap_id)

        fired = evaluate_trap_diagnostics(
            traps,
            task_id=task_id,
            raw_input=scalar_wrong,
            seed_parameters=params,
            strict=True,
        )
        assert fired == expected_fb, f"{node_id}/{trap_id} failed to fire on {scalar_wrong!r}"

        # Multi-part coordinate input has submitted_c != None so single-scalar sign trap must not fire
        not_fired = evaluate_trap_diagnostics(
            traps,
            task_id=task_id,
            raw_input=pair_input,
            seed_parameters=params,
            strict=True,
        )
        assert not_fired != expected_fb, f"{node_id}/{trap_id} falsely fired on 2-part {pair_input!r}"
