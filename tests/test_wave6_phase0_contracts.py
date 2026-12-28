"""Phase 0 contract tests & regression guard tests for Defects #1, #3, #8 and the 5 new verify_node guards."""

from __future__ import annotations

import asyncio
import uuid
from collections.abc import AsyncGenerator
from pathlib import Path

import pytest
from app.curriculum.graph import ImmutableCAPSGraph
from app.curriculum.loader import load_and_validate_seed_files, seed_curriculum_to_db
from app.db.models import (
    Base,
    EvaluationStatusEnum,
    LearnerNodeState,
    NodeStatusEnum,
    Profile,
    utc_now,
)
from app.db.session import get_db_session
from app.generators.base import (
    GeneratedProblemBundle,
    InteractiveWorkedExample,
    MultipleChoiceOption,
    SocraticStepServerOnly,
    WorkedExampleStep,
)
from app.generators.grading import grade_faded_step, grade_submission
from app.main import create_app
from fastapi.testclient import TestClient
from httpx import AsyncClient
from scripts.verify_node import (
    check_faded_step_input_guard,
    check_grade9_caps_function_notation_guard,
    check_mcq_end_to_end_grading_guard,
    check_mcq_letter_id_guard,
    check_raw_markdown_leak_guard,
    check_single_equals_per_line_guard,
    validate_worked_example_faded_step,
)
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

_ROOT_DIR = Path(__file__).resolve().parent.parent


async def _setup_learner(
    db: AsyncSession,
    *,
    unlock_nodes: tuple[str, ...] = (),
) -> uuid.UUID:
    learner_id = uuid.uuid4()
    db.add(
        Profile(
            id=learner_id,
            display_name="Phase 0 Tester",
            enrolled_grade=9,
            total_xp=0,
        )
    )
    for nid in unlock_nodes:
        db.add(
            LearnerNodeState(
                learner_id=learner_id,
                node_id=nid,
                status=NodeStatusEnum.UNLOCKED.value,
            )
        )
    await db.commit()
    return learner_id


# ---------------------------------------------------------------------------
# Defect #1: single_select_mcq end-to-end FastAPI TestClient & AsyncClient tests
# ---------------------------------------------------------------------------


def test_single_select_mcq_end_to_end_testclient(caps_graph: ImmutableCAPSGraph) -> None:
    """FastAPI TestClient end-to-end verification of /v1/practice/submit for single_select_mcq.

    Covers both Wave 6 MCQs (including y-axis/Point/Line labels) and Wave 1-5 MCQs:
    the declared correct choice grades CORRECT (is_correct == True) and every distractor
    grades INCORRECT (is_correct == False).
    """
    engine = create_async_engine("sqlite+aiosqlite:///:memory:", future=True)
    session_maker = async_sessionmaker(bind=engine, class_=AsyncSession, expire_on_commit=False)
    nodes, edges = load_and_validate_seed_files(_ROOT_DIR)
    learner_id = uuid.uuid4()

    async def _init_db() -> None:
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
        async with session_maker() as session:
            await seed_curriculum_to_db(session, nodes, edges)
            session.add(
                Profile(
                    id=learner_id,
                    display_name="TestClient MCQ Tester",
                    enrolled_grade=9,
                    total_xp=0,
                )
            )
            for nid in ("gr9_pat_001", "gr9_ssg_003", "gr9_pfa_014", "gr9_pfa_015", "gr9_pfa_018"):
                session.add(
                    LearnerNodeState(
                        learner_id=learner_id,
                        node_id=nid,
                        status=NodeStatusEnum.UNLOCKED.value,
                    )
                )
            await session.commit()

    asyncio.run(_init_db())

    app = create_app()
    app.state.caps_graph = caps_graph

    async def _override_db() -> AsyncGenerator[AsyncSession, None]:
        async with session_maker() as session:
            yield session
            await session.commit()

    app.dependency_overrides[get_db_session] = _override_db

    test_targets = [
        ("gr9_pat_001", 2, 2, None),                        # Waves 1-5 MCQ
        ("gr9_ssg_003", 1, 1, None),                        # Waves 1-5 Geometry MCQ
        ("gr9_pfa_014", 2, 2, "identify_axis_or_origin"),   # Wave 6 axis/origin MCQ ($y$-axis / $x$-axis)
        ("gr9_pfa_014", 2, 3, "match_coord_to_letter"),     # Wave 6 Point A/B/C/D MCQ
        ("gr9_pfa_014", 4, 3, "match_table_to_line"),       # Wave 6 Line A/B/C/None MCQ
        ("gr9_pfa_015", 1, 1, "classify_gradient_type"),    # Wave 6 gradient classification MCQ
        ("gr9_pfa_018", 1, 4, "graph_identify_par_perp"),   # Wave 6 parallel/perpendicular graph MCQ
    ]

    try:
        with TestClient(app) as client:
            for t_idx, (node_id, kp, seed, sub_variant) in enumerate(test_targets, start=1):
                base_params: dict[str, str | int] = {
                    "node_id": node_id,
                    "cognitive_level": kp,
                    "seed": seed,
                }
                if sub_variant is not None:
                    base_params["sub_variant"] = sub_variant

                # 1. Verify correct choice grades CORRECT (both by option_id and by label_sa_latex)
                # Use a fresh inspector learner UUID per probe so seen_problem_latex never shifts the seed.
                for mode_idx, submit_mode in enumerate(("option_id", "label_sa_latex"), start=1):
                    probe_learner = f"00000000-0000-4000-8000-{t_idx:02d}{kp:02d}{seed:02d}0000{mode_idx:02d}"
                    next_res = client.get(
                        "/v1/practice/next",
                        params={"learner_id": probe_learner, **base_params},
                    )
                    assert next_res.status_code == 200
                    prob = next_res.json()
                    assert prob["ui_input_type"] == "single_select_mcq", (
                        f"Expected MCQ for {node_id} KP{kp} seed={seed}, got {prob['ui_input_type']}"
                    )
                    pid = prob["problem_instance_id"]
                    mc_options = prob["mc_options"]
                    assert mc_options and len(mc_options) >= 2

                    ans_res = client.get(
                        "/v1/practice/inspector/answer",
                        params={"problem_instance_id": pid},
                    )
                    assert ans_res.status_code == 200
                    correct_id = ans_res.json()["correct_option_id"]
                    correct_opt = next(
                        o for o in mc_options if o["option_id"].upper() == correct_id.upper()
                    )

                    raw_val = (
                        correct_opt["option_id"]
                        if submit_mode == "option_id"
                        else correct_opt["label_sa_latex"]
                    )
                    sub_res = client.post(
                        "/v1/practice/submit",
                        json={
                            "learner_id": probe_learner,
                            "problem_instance_id": pid,
                            "raw_input": raw_val,
                            "response_time_ms": 1500,
                            "event_id": str(uuid.uuid4()),
                            "client_timestamp": utc_now().isoformat(),
                        },
                    )
                    assert sub_res.status_code == 200
                    body = sub_res.json()
                    assert body["evaluation_status"] == EvaluationStatusEnum.CORRECT.value, (
                        f"{node_id} KP{kp} seed={seed} ({submit_mode}={raw_val!r}) "
                        f"unexpectedly graded {body['evaluation_status']}: {body['feedback_sa_latex']}"
                    )

                # 2. Verify EVERY distractor grades INCORRECT (by option_id AND by label_sa_latex)
                probe_learner_base = f"00000000-0000-4000-8000-{t_idx:02d}{kp:02d}{seed:02d}000090"
                probe_res = client.get(
                    "/v1/practice/next",
                    params={"learner_id": probe_learner_base, **base_params},
                )
                probe_prob = probe_res.json()
                probe_ans = client.get(
                    "/v1/practice/inspector/answer",
                    params={"problem_instance_id": probe_prob["problem_instance_id"]},
                ).json()
                correct_id = probe_ans["correct_option_id"]
                distractors = [
                    o
                    for o in probe_prob["mc_options"]
                    if o["option_id"].upper() != correct_id.upper()
                ]
                assert len(distractors) >= 1

                for d_idx, dist in enumerate(distractors, start=1):
                    for dm_idx, d_val in enumerate((dist["option_id"], dist["label_sa_latex"]), start=1):
                        d_learner = f"00000000-0000-4000-8000-{t_idx:02d}{kp:02d}{seed:02d}00{d_idx:02d}{dm_idx:02d}"
                        fresh_prob = client.get(
                            "/v1/practice/next",
                            params={"learner_id": d_learner, **base_params},
                        ).json()
                        sub_dist = client.post(
                            "/v1/practice/submit",
                            json={
                                "learner_id": d_learner,
                                "problem_instance_id": fresh_prob["problem_instance_id"],
                                "raw_input": d_val,
                                "response_time_ms": 1500,
                                "event_id": str(uuid.uuid4()),
                                "client_timestamp": utc_now().isoformat(),
                            },
                        )
                        assert sub_dist.status_code == 200
                        assert sub_dist.json()["evaluation_status"] == EvaluationStatusEnum.INCORRECT.value, (
                            f"Distractor {d_val!r} falsely graded CORRECT on {node_id} KP{kp} seed={seed}"
                        )
    finally:
        asyncio.run(engine.dispose())


# ---------------------------------------------------------------------------
# Defect #3: Genuine faded_step grading & verify_node contract tests
# ---------------------------------------------------------------------------


def test_faded_step_coordinate_pair_grading() -> None:
    """Coordinate pair (x ; y) accepts SA semicolon form with flexible spacing and rejects swaps/dots."""
    assert grade_faded_step("(-3 ; 2)", "(-3 ; 2)", faded_step_input_type="coordinate").is_correct
    assert grade_faded_step("(-3;2)", "(-3 ; 2)", faded_step_input_type="coordinate").is_correct
    assert grade_faded_step("( -3 ;  2 )", "(-3 ; 2)").is_correct
    assert grade_faded_step("-3 ; 2", "(-3 ; 2)").is_correct
    assert grade_faded_step("(1,5 ; -2,5)", "(1,5 ; -2,5)").is_correct
    assert grade_faded_step("(3/2 ; -5/2)", "(1,5 ; -2,5)").is_correct

    # Reject swapped (y ; x)
    swapped = grade_faded_step("(2 ; -3)", "(-3 ; 2)")
    assert not swapped.is_correct
    assert "order" in (swapped.detail_message or "").lower()

    # Reject decimal point (SA CAPS FORMAT_INTERCEPT)
    dot_res = grade_faded_step("(1.5 ; -2.5)", "(1,5 ; -2,5)")
    assert not dot_res.is_correct
    assert dot_res.reason == "FORMAT_INTERCEPT"


def test_faded_step_straight_line_equation_grading() -> None:
    """Straight-line equations (y = mx + c, y = mx, y = c, x = k) grade algebraically with strict var check."""
    assert grade_faded_step("y = 2x - 3", "y = 2x - 3", faded_step_input_type="equation").is_correct
    assert grade_faded_step("y = -3 + 2x", "y = 2x - 3").is_correct
    assert grade_faded_step("y = -0,5x + 1", "y = -(1/2)x + 1").is_correct
    assert grade_faded_step("y = -1/2x + 1", "y = -0,5x + 1").is_correct
    assert grade_faded_step("y = 3x", "y = 3x").is_correct
    assert grade_faded_step("y = 4", "y = 4", faded_step_input_type="equation").is_correct
    assert grade_faded_step("x = -2", "x = -2", faded_step_input_type="equation").is_correct

    # Strictly distinguish horizontal y = -2 from vertical x = -2
    assert not grade_faded_step("y = -2", "x = -2", faded_step_input_type="equation").is_correct
    assert not grade_faded_step("x = 4", "y = 4", faded_step_input_type="equation").is_correct
    # Reject bare numeric value when full equation is required
    assert not grade_faded_step("-2", "x = -2", faded_step_input_type="equation").is_correct
    # Reject decimal point
    dot_eq = grade_faded_step("y = -0.5x + 1", "y = -0,5x + 1")
    assert not dot_eq.is_correct
    assert dot_eq.reason == "FORMAT_INTERCEPT"


def test_faded_step_categorical_mcq_grading() -> None:
    """Categorical/MCQ faded steps with clean A-D options grade both option_id and label accurately."""
    opts = [
        MultipleChoiceOption(option_id="A", label_sa_latex="Parallel"),
        MultipleChoiceOption(option_id="B", label_sa_latex="Perpendicular"),
        MultipleChoiceOption(option_id="C", label_sa_latex="Neither"),
        MultipleChoiceOption(option_id="D", label_sa_latex="Vertical"),
    ]
    assert grade_faded_step("B", "B", faded_step_input_type="mcq", faded_step_options=opts).is_correct
    assert grade_faded_step(
        "Perpendicular", "B", faded_step_input_type="mcq", faded_step_options=opts
    ).is_correct
    for bad in ("A", "C", "D", "Parallel", "Neither", "Vertical"):
        assert not grade_faded_step(
            bad, "B", faded_step_input_type="mcq", faded_step_options=opts
        ).is_correct


def test_faded_step_genuine_numeric_grading() -> None:
    """Genuine numeric faded steps accept SA decimal commas and equivalent fractions."""
    assert grade_faded_step("-1,5", "-1,5", faded_step_input_type="numeric").is_correct
    assert grade_faded_step("-3/2", "-1,5", faded_step_input_type="numeric").is_correct
    assert not grade_faded_step("1,5", "-1,5", faded_step_input_type="numeric").is_correct


def test_faded_step_guard_allows_genuine_contracts_and_blocks_bad_ones() -> None:
    """faded_step_input_guard accepts coordinate, equation, and A-D MCQ steps while staying strict."""
    coord_we = InteractiveWorkedExample(
        rule_summary_sa_latex="Write coordinates as $(x\\ ;\\ y)$.",
        example_prompt_sa_latex="Read point $A$ from the plane.",
        modelled_steps=[
            WorkedExampleStep(step_latex="$x = -3$", explanation_short="Read horizontal value"),
            WorkedExampleStep(step_latex="$y = 2$", explanation_short="Read vertical value"),
        ],
        faded_step_prompt_latex=r"$\text{Coordinates of } A:\ \square$",
        faded_step_canonical_answer="(-3 ; 2)",
        faded_step_input_type="coordinate",
    )
    assert check_faded_step_input_guard(coord_we, node_id="gr9_pfa_014", tier=1, seed=1) == []
    assert validate_worked_example_faded_step(coord_we) == []

    eq_we = InteractiveWorkedExample(
        rule_summary_sa_latex="Substitute $m$ and $c$ into $y = mx + c$.",
        example_prompt_sa_latex="Find the equation of the line with $m = 2$ and $c = -3$.",
        modelled_steps=[
            WorkedExampleStep(step_latex="$m = 2$", explanation_short="Identify gradient"),
            WorkedExampleStep(step_latex="$c = -3$", explanation_short="Identify y-intercept"),
        ],
        faded_step_prompt_latex=r"$\text{Equation}:\ \square$",
        faded_step_canonical_answer="y = 2x - 3",
        faded_step_input_type="equation",
    )
    assert check_faded_step_input_guard(eq_we, node_id="gr9_pfa_019", tier=1, seed=1) == []
    assert validate_worked_example_faded_step(eq_we) == []

    # Reject full equation paired with '= \square' (would render y = y = 2x - 3)
    bad_eq_we = eq_we.model_copy(update={"faded_step_prompt_latex": r"$y = \square$"})
    assert len(check_faded_step_input_guard(bad_eq_we, node_id="gr9_pfa_019", tier=1, seed=1)) == 1

    mcq_we = InteractiveWorkedExample(
        rule_summary_sa_latex="Compare gradients to classify lines.",
        example_prompt_sa_latex="Classify $y = 2x + 1$ and $y = -\\dfrac{1}{2}x + 3$.",
        modelled_steps=[
            WorkedExampleStep(
                step_latex=r"$m_1 \times m_2 = 2 \times \left(-\dfrac{1}{2}\right)$",
                explanation_short="Multiply gradients",
            ),
        ],
        faded_step_prompt_latex=r"$\text{Classification}:\ \square$",
        faded_step_canonical_answer="B",
        faded_step_input_type="mcq",
        faded_step_options=[
            MultipleChoiceOption(option_id="A", label_sa_latex="Parallel"),
            MultipleChoiceOption(option_id="B", label_sa_latex="Perpendicular"),
            MultipleChoiceOption(option_id="C", label_sa_latex="Neither"),
            MultipleChoiceOption(option_id="D", label_sa_latex="Coincident"),
        ],
    )
    assert check_faded_step_input_guard(mcq_we, node_id="gr9_pfa_018", tier=1, seed=1) == []
    assert validate_worked_example_faded_step(mcq_we) == []

    # Reject bad non-letter option IDs on faded_step_options
    bad_mcq_we = mcq_we.model_copy(
        update={
            "faded_step_canonical_answer": "parallel",
            "faded_step_options": [
                MultipleChoiceOption(option_id="parallel", label_sa_latex="Parallel"),
                MultipleChoiceOption(option_id="perpendicular", label_sa_latex="Perpendicular"),
            ],
        }
    )
    assert len(check_faded_step_input_guard(bad_mcq_we, node_id="gr9_pfa_018", tier=1, seed=1)) == 1


# ---------------------------------------------------------------------------
# Defect #8: sub_variant twin locking on "Try a Similar Problem"
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_try_similar_problem_preserves_sub_variant_and_produces_distinct_instances(
    async_client: AsyncClient,
    db_session: AsyncSession,
) -> None:
    """Failing a gr9_pfa_014 KP 4 match_table_to_line MCQ locks next_problem to match_table_to_line."""
    learner_id = await _setup_learner(
        db_session, unlock_nodes=("gr9_pfa_014", "gr9_num_001")
    )

    # Seed 3 on gr9_pfa_014 KP 4 is match_table_to_line (single_select_mcq)
    r_next = await async_client.get(
        "/v1/practice/next",
        params={
            "learner_id": str(learner_id),
            "node_id": "gr9_pfa_014",
            "cognitive_level": 4,
            "seed": 3,
        },
    )
    assert r_next.status_code == 200
    prob1 = r_next.json()
    assert prob1["sub_variant"] == "match_table_to_line"
    assert prob1["ui_input_type"] == "single_select_mcq"

    # Intentionally submit a distractor to trigger solution reveal + Try a Similar Problem twin
    ans1 = (
        await async_client.get(
            "/v1/practice/inspector/answer",
            params={"problem_instance_id": prob1["problem_instance_id"]},
        )
    ).json()
    wrong_opt = next(
        o["option_id"]
        for o in prob1["mc_options"]
        if o["option_id"].upper() != ans1["correct_option_id"].upper()
    )
    sub1 = await async_client.post(
        "/v1/practice/submit",
        json={
            "learner_id": str(learner_id),
            "problem_instance_id": prob1["problem_instance_id"],
            "raw_input": wrong_opt,
            "response_time_ms": 2000,
            "event_id": str(uuid.uuid4()),
            "client_timestamp": utc_now().isoformat(),
        },
    )
    assert sub1.status_code == 200
    sub1_body = sub1.json()
    assert sub1_body["evaluation_status"] == EvaluationStatusEnum.INCORRECT.value
    twin = sub1_body["next_problem"]
    if twin is None:
        sub2 = await async_client.post(
            "/v1/practice/submit",
            json={
                "learner_id": str(learner_id),
                "problem_instance_id": prob1["problem_instance_id"],
                "raw_input": wrong_opt,
                "response_time_ms": 2000,
                "event_id": str(uuid.uuid4()),
                "client_timestamp": utc_now().isoformat(),
            },
        )
        assert sub2.status_code == 200
        sub2_body = sub2.json()
        assert sub2_body["evaluation_status"] == EvaluationStatusEnum.INCORRECT.value
        twin = sub2_body["next_problem"]
    assert twin is not None
    assert twin["node_id"] == "gr9_pfa_014"
    assert twin["cognitive_level"] == 4
    assert twin["sub_variant"] == "match_table_to_line"
    assert twin["ui_input_type"] == "single_select_mcq"
    assert twin["prompt_sa_latex"] != prob1["prompt_sa_latex"]

    # Repeated /v1/practice/next calls with explicit sub_variant stay locked across seeds
    seen_prompts = {prob1["prompt_sa_latex"], twin["prompt_sa_latex"]}
    for seed in (10, 11, 12, 13):
        res = await async_client.get(
            "/v1/practice/next",
            params={
                "learner_id": str(learner_id),
                "node_id": "gr9_pfa_014",
                "cognitive_level": 4,
                "seed": seed,
                "sub_variant": "match_table_to_line",
            },
        )
        assert res.status_code == 200
        item = res.json()
        assert item["sub_variant"] == "match_table_to_line"
        assert item["ui_input_type"] == "single_select_mcq"
        seen_prompts.add(item["prompt_sa_latex"])
    assert len(seen_prompts) >= 3

    # Graceful fallback for legacy nodes that do not define sub_variant
    legacy_res = await async_client.get(
        "/v1/practice/next",
        params={
            "learner_id": str(learner_id),
            "node_id": "gr9_num_001",
            "cognitive_level": 1,
            "seed": 1,
            "sub_variant": "nonexistent_legacy_variant",
        },
    )
    assert legacy_res.status_code == 200
    assert legacy_res.json()["node_id"] == "gr9_num_001"
    assert legacy_res.json()["prompt_sa_latex"]


# ---------------------------------------------------------------------------
# Five Permanent Regression Guards Unit Tests
# ---------------------------------------------------------------------------


def test_five_permanent_regression_guards() -> None:
    """Verify all 5 new verify_node guards catch their target defects with zero false positives."""
    # 1. mcq_letter_id_guard
    bad_mcq = GeneratedProblemBundle(
        node_id="gr9_pfa_014",
        cognitive_level=2,
        prompt_sa_latex="Where does $(0\\ ;\\ 4)$ lie?",
        ui_input_type="single_select_mcq",
        grading_mode="symbolic_exact",
        mc_options=[
            MultipleChoiceOption(option_id="x-axis", label_sa_latex="$x$-axis"),
            MultipleChoiceOption(option_id="y-axis", label_sa_latex="$y$-axis"),
            MultipleChoiceOption(option_id="origin", label_sa_latex="Origin"),
            MultipleChoiceOption(option_id="Quadrant I", label_sa_latex="Quadrant I"),
        ],
        correct_option_id="y-axis",
        canonical_expr_strings=["y-axis"],
    )
    assert len(check_mcq_letter_id_guard(bad_mcq)) == 1

    good_mcq = bad_mcq.model_copy(
        update={
            "mc_options": [
                MultipleChoiceOption(option_id="A", label_sa_latex="$x$-axis"),
                MultipleChoiceOption(option_id="B", label_sa_latex="$y$-axis"),
                MultipleChoiceOption(option_id="C", label_sa_latex="Origin"),
                MultipleChoiceOption(option_id="D", label_sa_latex="Quadrant I"),
            ],
            "correct_option_id": "B",
            "canonical_expr_strings": ["B"],
        }
    )
    assert check_mcq_letter_id_guard(good_mcq) == []

    # 2. mcq_end_to_end_grading_guard
    assert check_mcq_end_to_end_grading_guard(good_mcq) == []
    broken_mcq = good_mcq.model_copy(update={"correct_option_id": "Z"})
    assert len(check_mcq_end_to_end_grading_guard(broken_mcq)) >= 1

    # 3. single_equals_per_line_guard
    multi_eq_bundle = GeneratedProblemBundle(
        node_id="gr9_pfa_019",
        cognitive_level=3,
        prompt_sa_latex="Find the equation of the line through $(-2\\ ;\\ 7)$ and $(2\\ ;\\ 1)$.",
        solution_steps_sa_latex=[
            r"Calculate gradient: $m = \dfrac{1 - 7}{2 - (-2)}$, so $m = -1{,}5$.",
            r"Substitute $(2\ ;\ 1)$: $7 = 3 + c$, so $c = 4$.",
            r"Check inequality $x \neq 0$ and $m \leq 2$ cleanly.",
        ],
        canonical_expr_strings=["y = -1,5x + 4"],
    )
    eq_findings = check_single_equals_per_line_guard(multi_eq_bundle)
    assert len(eq_findings) == 2

    # 4. raw_markdown_leak_guard
    leak_bundle = GeneratedProblemBundle(
        node_id="gr9_pfa_015",
        cognitive_level=1,
        prompt_sa_latex="Is the gradient **positive** or **negative**?",
        solution_steps_sa_latex=["The line is **rising** from left to right."],
        socratic_steps=[
            SocraticStepServerOnly(
                step_index=0,
                hint_sa_latex="Look from **left to right**.",
                expected_sub_answer_exprs=["A"],
            )
        ],
        canonical_expr_strings=["A"],
    )
    assert len(check_raw_markdown_leak_guard(leak_bundle)) == 3

    # 5. grade9_caps_function_notation_guard
    fn_bundle = GeneratedProblemBundle(
        node_id="gr9_pfa_017",
        cognitive_level=4,
        prompt_sa_latex="Find where $f(x) = 2x + 3$ meets $g(x) = x + 1$, and evaluate $f(2)$.",
        canonical_expr_strings=["(-2 ; -1)"],
    )
    assert len(check_grade9_caps_function_notation_guard(fn_bundle)) == 1
    clean_gr9_bundle = fn_bundle.model_copy(
        update={
            "prompt_sa_latex": "Find where line $f$ ($y = 2x + 3$) meets line $g$ ($y = x + 1$).",
        }
    )
    assert check_grade9_caps_function_notation_guard(clean_gr9_bundle) == []
    # grade_submission sanity check on distractor rejection
    assert not grade_submission(
        "A",
        ["B"],
        ui_input_type="single_select_mcq",
        correct_option_id="B",
        mc_options=[o.model_dump() for o in good_mcq.mc_options or []],
    ).is_correct
