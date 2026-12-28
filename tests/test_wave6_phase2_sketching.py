"""Wave 6 Phase 2A: Option B Pen-and-Paper Sketching end-to-end backend tests.

Covers:
1. GET /v1/practice/next omits solution_visual_spec, canonical_x, canonical_y,
   server_line_equations, and self_check_items (strict server-side spoiler gate).
2. POST /v1/practice/submit:
   - Attempt 1 wrong anchor -> 1-slip retry fork (still spoiler-free, targeted hint ONLY
     on incorrect anchor, explicit COORDINATE_SWAP detection).
   - Attempt 2 right anchors -> reveals solution_visual_spec + 3 self_check_items +
     awaiting_self_check == True.
   - Retries exhausted -> reveals solution_visual_spec + worked solution steps +
     awaiting_self_check == False + sub_variant preserved for "Try a Similar Problem".
3. POST /v1/practice/sketch-self-check:
   - outcome == "matched" -> next_action == "advance"
   - outcome == "mismatch" -> next_action == "spawn_twin_sub_variant" locked to same sub_variant
     with a spoiler-free twin next_problem.
4. GET /v1/practice/inspector/answer returns canonical_anchors and solution_visual_spec.
5. Anchor grading edge cases across all 4 rules (exact_coordinate, on_line_not_origin,
   on_line_positive_x, on_line_distinct), SA decimal comma & dot normalisation, malformed input
   rejection, and all 3 permanent verify_node.py sketching guards across gr9_pfa_014..017.
"""

from __future__ import annotations

import asyncio
import uuid
from collections import Counter
from collections.abc import AsyncGenerator
from pathlib import Path
from typing import Any

from app.api.practice import (
    MCQ_UI_INPUT_TYPES,
    _bundle_dedup_key,
    _generate_deduped_bundle,
    _normalise_latex_key,
    _session_dedup_key,
)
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
    SketchAnchorSpec,
    SketchBoundsSpec,
    SketchSelfCheckItem,
    SketchTaskSpec,
)
from app.generators.grading import grade_sketch_anchors
from app.generators.registry import generate_problem_for_node
from app.main import create_app
from fastapi.testclient import TestClient
from generators.grade9._cartesian import build_cartesian_spec, make_cartesian_line
from scripts.verify_node import (
    check_sketch_anchor_grading_guard,
    check_sketch_no_pre_submit_spoiler_guard,
    check_sketch_self_check_guard,
)
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

_ROOT_DIR = Path(__file__).resolve().parent.parent

_SKETCH_TARGETS: list[tuple[str, int, str]] = [
    ("gr9_pfa_014", 3, "sketch_table_method"),
    ("gr9_pfa_015", 4, "sketch_gradient_intercept"),
    ("gr9_pfa_016", 4, "sketch_dual_intercept"),
    ("gr9_pfa_017", 4, "sketch_proportional_line"),
    ("gr9_pfa_017", 4, "sketch_horiz_vert_line"),
    ("gr9_pfa_017", 4, "sketch_two_lines_intersection"),
]


def _make_test_client(caps_graph: ImmutableCAPSGraph, learner_id: uuid.UUID):
    """Build an isolated in-memory SQLite FastAPI TestClient for end-to-end sketching tests."""
    engine = create_async_engine("sqlite+aiosqlite:///:memory:", future=True)
    session_maker = async_sessionmaker(bind=engine, class_=AsyncSession, expire_on_commit=False)
    nodes, edges = load_and_validate_seed_files(_ROOT_DIR)

    async def _init_db() -> None:
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
        async with session_maker() as session:
            await seed_curriculum_to_db(session, nodes, edges)
            session.add(
                Profile(
                    id=learner_id,
                    display_name="Phase 2A Sketch Tester",
                    enrolled_grade=9,
                    total_xp=0,
                )
            )
            for nid in ("gr9_pfa_014", "gr9_pfa_015", "gr9_pfa_016", "gr9_pfa_017"):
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
    return app, engine


def _assert_no_pre_submit_spoilers(next_payload: dict[str, Any]) -> None:
    """Assert GET /v1/practice/next obeys the strict server-side spoiler gate."""
    assert next_payload["response_type"] == "sketch_with_self_check"
    assert next_payload["ui_input_type"] == "sketch_with_self_check"
    assert next_payload["solution_visual_spec"] is None
    assert next_payload["diagram_spec"] is None
    assert "self_check_items" not in next_payload
    assert "server_line_equations" not in next_payload

    sp = next_payload["sketch_prompt"]
    assert sp is not None
    assert sp["anchor_mode"] in {"single", "pair"}
    assert "solution_visual_spec" not in sp
    assert "server_line_equations" not in sp
    assert "self_check_items" not in sp
    assert sp["anchors"]
    for a in sp["anchors"]:
        assert set(a.keys()) == {"anchor_id", "label_sa_latex", "x_fixed", "y_fixed"}
        assert "canonical_x" not in a
        assert "canonical_y" not in a


# ---------------------------------------------------------------------------
# End-to-End FastAPI TestClient Tests
# ---------------------------------------------------------------------------


def test_sketch_end_to_end_spoiler_gate_retry_reveal_self_check_and_inspector(
    caps_graph: ImmutableCAPSGraph,
) -> None:
    """Full Option B lifecycle across gr9_pfa_014..017 via FastAPI TestClient."""
    learner_id = uuid.UUID("00000000-0000-4000-8000-000000000201")
    app, engine = _make_test_client(caps_graph, learner_id)

    try:
        with TestClient(app) as client:
            for idx, (node_id, kp, sub_variant) in enumerate(_SKETCH_TARGETS, start=1):
                # 1. GET /v1/practice/next -> strictly spoiler-free
                r_next = client.get(
                    "/v1/practice/next",
                    params={
                        "learner_id": str(learner_id),
                        "node_id": node_id,
                        "cognitive_level": kp,
                        "seed": idx + 3,
                        "sub_variant": sub_variant,
                    },
                )
                assert r_next.status_code == 200, r_next.text
                prob = r_next.json()
                _assert_no_pre_submit_spoilers(prob)
                assert prob["sub_variant"] == sub_variant
                session_id = prob["problem_instance_id"]

                # 2. GET /v1/practice/inspector/answer -> returns canonical_anchors & solution_visual_spec
                r_insp = client.get(
                    "/v1/practice/inspector/answer",
                    params={"problem_instance_id": session_id},
                )
                assert r_insp.status_code == 200, r_insp.text
                insp = r_insp.json()
                canonical_anchors = insp["canonical_anchors"]
                assert canonical_anchors and len(canonical_anchors) == len(prob["sketch_prompt"]["anchors"])
                assert insp["solution_visual_spec"] is not None
                assert insp["solution_visual_spec"]["kind"] == "cartesian"
                assert len(insp["solution_visual_spec"]["lines"]) >= 1

                # 3. Attempt 1 wrong anchor (swapped where cx != cy, else +1) -> 1-slip retry fork, still spoiler-free
                wrong_answers = []
                expect_swap = False
                for a_idx, ca in enumerate(canonical_anchors):
                    if a_idx == 0:
                        if ca["canonical_x"] != ca["canonical_y"] and ca["rule"] == "exact_coordinate":
                            wrong_answers.append(
                                {
                                    "anchor_id": ca["anchor_id"],
                                    "x": ca["canonical_y"],
                                    "y": ca["canonical_x"],
                                }
                            )
                            expect_swap = True
                        else:
                            wrong_answers.append(
                                {
                                    "anchor_id": ca["anchor_id"],
                                    "x": "99",
                                    "y": "99",
                                }
                            )
                    else:
                        wrong_answers.append(
                            {
                                "anchor_id": ca["anchor_id"],
                                "x": ca["canonical_x"],
                                "y": ca["canonical_y"],
                            }
                        )

                r_att1 = client.post(
                    "/v1/practice/submit",
                    json={
                        "learner_id": str(learner_id),
                        "problem_instance_id": session_id,
                        "raw_input": "",
                        "anchor_answers": wrong_answers,
                        "response_time_ms": 1800,
                        "event_id": str(uuid.uuid4()),
                        "client_timestamp": utc_now().isoformat(),
                    },
                )
                assert r_att1.status_code == 200, r_att1.text
                att1 = r_att1.json()
                assert att1["is_correct"] is False
                assert att1["evaluation_status"] == EvaluationStatusEnum.INCORRECT.value
                assert att1["awaiting_self_check"] is False
                assert att1["reveal_sketch"] is False
                assert att1["solution_visual_spec"] is None
                assert att1["self_check_items"] == []
                assert att1["slip_retry_available"] is True
                assert att1["retry_fork_active"] is True

                anchor_res_1 = att1["anchor_results"]
                assert anchor_res_1 and len(anchor_res_1) == len(canonical_anchors)
                assert anchor_res_1[0]["is_correct"] is False
                assert anchor_res_1[0]["hint_sa_latex"]
                if expect_swap:
                    assert anchor_res_1[0]["misconception_code"] == "COORDINATE_SWAP"
                if len(anchor_res_1) == 2:
                    assert anchor_res_1[1]["is_correct"] is True
                    assert anchor_res_1[1]["hint_sa_latex"] is None

                # Ensure self-check is blocked before anchor gate passes
                r_sc_early = client.post(
                    "/v1/practice/sketch-self-check",
                    json={
                        "session_id": session_id,
                        "attempt_id": str(uuid.uuid4()),
                        "outcome": "matched",
                        "checked_ids": [],
                        "failed_check_ids": [],
                    },
                )
                assert r_sc_early.status_code == 409

                # 4. Attempt 2 right anchors (via 1-slip retry) -> reveals solution_visual_spec + 3 self_check_items
                right_answers = [
                    {
                        "anchor_id": ca["anchor_id"],
                        "x": ca["canonical_x"],
                        "y": ca["canonical_y"],
                    }
                    for ca in canonical_anchors
                ]
                pass_attempt_id = str(uuid.uuid4())
                r_att2 = client.post(
                    "/v1/practice/submit",
                    json={
                        "learner_id": str(learner_id),
                        "problem_instance_id": session_id,
                        "raw_input": "",
                        "anchor_answers": right_answers,
                        "is_slip_retry": True,
                        "response_time_ms": 2200,
                        "event_id": pass_attempt_id,
                        "client_timestamp": utc_now().isoformat(),
                    },
                )
                assert r_att2.status_code == 200, r_att2.text
                att2 = r_att2.json()
                assert att2["is_correct"] is True
                assert att2["evaluation_status"] == EvaluationStatusEnum.CORRECT.value
                assert att2["awaiting_self_check"] is True
                assert att2["reveal_sketch"] is True
                assert att2["solution_visual_spec"] is not None
                assert att2["solution_visual_spec"]["kind"] == "cartesian"
                assert len(att2["self_check_items"]) == 3
                assert all(r["is_correct"] for r in att2["anchor_results"])

                all_check_ids = [c["check_id"] for c in att2["self_check_items"]]

                # 5. POST /v1/practice/sketch-self-check -> test both matched and mismatch branches
                if idx % 2 == 1:
                    r_sc = client.post(
                        "/v1/practice/sketch-self-check",
                        json={
                            "session_id": session_id,
                            "attempt_id": pass_attempt_id,
                            "outcome": "matched",
                            "checked_ids": all_check_ids,
                            "failed_check_ids": [],
                        },
                    )
                    assert r_sc.status_code == 200, r_sc.text
                    sc = r_sc.json()
                    assert sc["outcome"] == "matched"
                    assert sc["next_action"] == "advance"
                    assert sc["next_problem"] is None
                else:
                    r_sc = client.post(
                        "/v1/practice/sketch-self-check",
                        json={
                            "session_id": session_id,
                            "attempt_id": pass_attempt_id,
                            "outcome": "mismatch",
                            "checked_ids": all_check_ids[:2],
                            "failed_check_ids": [all_check_ids[2]],
                        },
                    )
                    assert r_sc.status_code == 200, r_sc.text
                    sc = r_sc.json()
                    assert sc["outcome"] == "mismatch"
                    assert sc["next_action"] == "spawn_twin_sub_variant"
                    assert sc["recommended_sub_variant"] == sub_variant
                    twin = sc["next_problem"]
                    assert twin is not None
                    assert twin["sub_variant"] == sub_variant
                    assert twin["problem_instance_id"] != session_id
                    _assert_no_pre_submit_spoilers(twin)
    finally:
        asyncio.run(engine.dispose())


def test_sketch_retries_exhausted_reveals_solution_and_preserves_sub_variant(
    caps_graph: ImmutableCAPSGraph,
) -> None:
    """When retries are exhausted on a sketch task, server reveals graph & steps and spawns locked twin."""
    learner_id = uuid.UUID("00000000-0000-4000-8000-000000000202")
    app, engine = _make_test_client(caps_graph, learner_id)

    try:
        with TestClient(app) as client:
            r_next = client.get(
                "/v1/practice/next",
                params={
                    "learner_id": str(learner_id),
                    "node_id": "gr9_pfa_016",
                    "cognitive_level": 4,
                    "seed": 4,
                    "sub_variant": "sketch_dual_intercept",
                },
            )
            assert r_next.status_code == 200
            prob = r_next.json()
            _assert_no_pre_submit_spoilers(prob)
            session_id = prob["problem_instance_id"]
            wrong_answers = [
                {"anchor_id": a["anchor_id"], "x": "99", "y": "99"}
                for a in prob["sketch_prompt"]["anchors"]
            ]

            # Attempt 1 wrong -> 1-slip retry fork, NO reveal
            r1 = client.post(
                "/v1/practice/submit",
                json={
                    "learner_id": str(learner_id),
                    "problem_instance_id": session_id,
                    "raw_input": "",
                    "anchor_answers": wrong_answers,
                    "response_time_ms": 1200,
                    "event_id": str(uuid.uuid4()),
                    "client_timestamp": utc_now().isoformat(),
                },
            )
            assert r1.status_code == 200
            b1 = r1.json()
            assert b1["reveal_sketch"] is False
            assert b1["solution_visual_spec"] is None
            assert b1["awaiting_self_check"] is False

            # Attempt 2 wrong (Path A, not slip retry) -> retries exhausted -> reveal solution & twin rep
            r2 = client.post(
                "/v1/practice/submit",
                json={
                    "learner_id": str(learner_id),
                    "problem_instance_id": session_id,
                    "raw_input": "",
                    "anchor_answers": wrong_answers,
                    "response_time_ms": 1500,
                    "event_id": str(uuid.uuid4()),
                    "client_timestamp": utc_now().isoformat(),
                },
            )
            assert r2.status_code == 200
            b2 = r2.json()
            assert b2["is_correct"] is False
            assert b2["reveal_sketch"] is True
            assert b2["awaiting_self_check"] is False
            assert b2["solution_visual_spec"] is not None
            assert b2["solution_visual_spec"]["kind"] == "cartesian"
            assert b2["solution_steps_sa_latex"]
            assert b2["sub_variant"] == "sketch_dual_intercept"
            assert b2["next_problem"] is not None
            assert b2["next_problem"]["sub_variant"] == "sketch_dual_intercept"
            _assert_no_pre_submit_spoilers(b2["next_problem"])
    finally:
        asyncio.run(engine.dispose())


# ---------------------------------------------------------------------------
# Anchor Grader Unit Tests (Fraction / Decimal Normalisation & All 4 Rules)
# ---------------------------------------------------------------------------


def _dummy_cartesian() -> dict[str, Any]:
    domain = {"xMin": -5, "xMax": 5, "yMin": -5, "yMax": 5, "xStep": 1, "yStep": 1}
    return build_cartesian_spec(
        domain=domain,
        axes={"xLabel": "x", "yLabel": "y", "originLabel": "0"},
        lines=[make_cartesian_line("l1", domain=domain, slope=2, y_intercept=-3, label="y = 2x - 3")],
        points=[],
        alt_text="Straight line y = 2x - 3.",
    )


def _dummy_checks() -> list[SketchSelfCheckItem]:
    return [
        SketchSelfCheckItem(check_id="c1", label_sa_latex="Axes labelled $x$ and $y$.", category="axes"),
        SketchSelfCheckItem(check_id="c2", label_sa_latex="Points plotted accurately.", category="points"),
        SketchSelfCheckItem(check_id="c3", label_sa_latex="Straight ruler line with arrowheads.", category="line"),
    ]


def test_anchor_grading_decimal_comma_dot_and_malformed_rejection() -> None:
    """SA decimal comma (1,5), dot (1.5), and fractions (3/2) pass; malformed strings fail cleanly."""
    task = SketchTaskSpec(
        anchor_mode="single",
        grid_hint=SketchBoundsSpec(x_min=-5, x_max=5, y_min=-5, y_max=5, step=1),
        anchors=[
            SketchAnchorSpec(
                anchor_id="x_int",
                label_sa_latex="$x$-intercept",
                rule="exact_coordinate",
                canonical_x="1,5",
                canonical_y="0",
                y_fixed="0",
                error_hint_sa_latex="Let $y = 0$ and solve for $x$.",
            )
        ],
        self_check_items=_dummy_checks(),
        server_line_equations=["y = 2x - 3"],
        solution_visual_spec=_dummy_cartesian(),
    )

    for ok_x in ("1,5", "1.5", "3/2", r"\frac{3}{2}", " 1,50 "):
        res = grade_sketch_anchors(task, anchor_answers=[{"anchor_id": "x_int", "x": ok_x, "y": "0"}])
        assert res.is_correct, f"Expected {ok_x!r} to be accepted"

    # Explicit COORDINATE_SWAP
    swapped = grade_sketch_anchors(task, anchor_answers=[{"anchor_id": "x_int", "x": "0", "y": "1,5"}])
    assert not swapped.is_correct
    assert swapped.misconception_code == "COORDINATE_SWAP"

    # Malformed strings rejected cleanly
    for bad_x in ("", "abc", "1,2,3", "1.2.3", "3/0", "NaN", "inf", "1;5"):
        res = grade_sketch_anchors(task, anchor_answers=[{"anchor_id": "x_int", "x": bad_x, "y": "0"}])
        assert not res.is_correct, f"Expected {bad_x!r} to be rejected"
        assert res.misconception_code == "INVALID_NUMBER"


def test_anchor_grading_on_line_rules_and_distinct_enforcement() -> None:
    """Verify on_line_not_origin, on_line_positive_x, and on_line_distinct duplicate rejection."""
    # on_line_positive_x for y = 2x - 3
    task_pos = SketchTaskSpec(
        anchor_mode="single",
        grid_hint=SketchBoundsSpec(x_min=-5, x_max=5, y_min=-5, y_max=5, step=1),
        anchors=[
            SketchAnchorSpec(
                anchor_id="pt",
                label_sa_latex="Second point ($x > 0$)",
                rule="on_line_positive_x",
                canonical_x="1",
                canonical_y="-1",
                error_hint_sa_latex="Step right from the $y$-intercept.",
            )
        ],
        self_check_items=_dummy_checks(),
        server_line_equations=["y = 2x - 3"],
        solution_visual_spec=_dummy_cartesian(),
    )
    assert grade_sketch_anchors(task_pos, anchor_answers=[{"anchor_id": "pt", "x": "2", "y": "1"}]).is_correct
    assert grade_sketch_anchors(task_pos, anchor_answers=[{"anchor_id": "pt", "x": "3", "y": "3"}]).is_correct
    neg_x = grade_sketch_anchors(task_pos, anchor_answers=[{"anchor_id": "pt", "x": "-1", "y": "-5"}])
    assert not neg_x.is_correct and neg_x.misconception_code == "NON_POSITIVE_X"
    oob = grade_sketch_anchors(task_pos, anchor_answers=[{"anchor_id": "pt", "x": "10", "y": "17"}])
    assert not oob.is_correct and oob.misconception_code == "OUT_OF_BOUNDS"

    # on_line_distinct for horizontal y = 3
    task_hv = SketchTaskSpec(
        anchor_mode="pair",
        grid_hint=SketchBoundsSpec(x_min=-5, x_max=5, y_min=-5, y_max=5, step=1),
        anchors=[
            SketchAnchorSpec(
                anchor_id="pt_1",
                label_sa_latex="Point 1",
                rule="on_line_distinct",
                canonical_x="0",
                canonical_y="3",
                error_hint_sa_latex="Keep $y = 3$.",
            ),
            SketchAnchorSpec(
                anchor_id="pt_2",
                label_sa_latex="Point 2",
                rule="on_line_distinct",
                canonical_x="2",
                canonical_y="3",
                must_differ_from_anchor_id="pt_1",
                error_hint_sa_latex="Keep $y = 3$ with a different $x$-value.",
            ),
        ],
        self_check_items=_dummy_checks(),
        server_line_equations=["y = 3"],
        solution_visual_spec=_dummy_cartesian(),
    )
    assert grade_sketch_anchors(
        task_hv,
        anchor_answers=[
            {"anchor_id": "pt_1", "x": "-4", "y": "3"},
            {"anchor_id": "pt_2", "x": "5", "y": "3"},
        ],
    ).is_correct
    dup = grade_sketch_anchors(
        task_hv,
        anchor_answers=[
            {"anchor_id": "pt_1", "x": "2", "y": "3"},
            {"anchor_id": "pt_2", "x": "2", "y": "3"},
        ],
    )
    assert not dup.is_correct
    assert dup.misconception_code == "DUPLICATE_POINT"
    assert dup.anchor_results[0].is_correct is True
    assert dup.anchor_results[1].is_correct is False


def test_verify_node_sketch_guards_clean_on_all_four_nodes(
    caps_graph: ImmutableCAPSGraph,
) -> None:
    """All 3 permanent verify_node sketching guards produce 0 findings on gr9_pfa_014..017."""
    sketch_bundles_checked = 0
    for node_id in ("gr9_pfa_014", "gr9_pfa_015", "gr9_pfa_016", "gr9_pfa_017"):
        node = caps_graph.get_node(node_id)
        for kp in (3, 4):
            for seed in range(1, 29):
                bundle = generate_problem_for_node(node, cognitive_level=kp, seed=seed)
                if bundle.response_type == "sketch_with_self_check":
                    sketch_bundles_checked += 1
                    assert check_sketch_no_pre_submit_spoiler_guard(bundle, node_id=node_id, tier=kp, seed=seed) == []
                    assert check_sketch_anchor_grading_guard(bundle, node_id=node_id, tier=kp, seed=seed) == []
                    assert check_sketch_self_check_guard(bundle, node_id=node_id, tier=kp, seed=seed) == []

    assert sketch_bundles_checked >= 20


def test_sketch_50_percent_mix_and_even_sub_variant_balance(
    caps_graph: ImmutableCAPSGraph,
) -> None:
    """Confirm deterministic 50% sketching / 50% answer-only balance across 100 seeds in all 4 target KPs."""
    expected_specs: list[tuple[str, int, set[str], set[str]]] = [
        (
            "gr9_pfa_014",
            3,
            {"sketch_table_method"},
            {"table_missing_y_int", "table_to_ordered_pair_int", "table_rearranged_eq_int"},
        ),
        (
            "gr9_pfa_015",
            4,
            {"sketch_gradient_intercept"},
            {"step_from_y_int_std", "step_from_y_int_rearranged", "match_eq_to_line"},
        ),
        (
            "gr9_pfa_016",
            4,
            {"sketch_dual_intercept"},
            {"match_graph_dual_int", "fails_origin_mcq", "second_intercept_calc"},
        ),
        (
            "gr9_pfa_017",
            4,
            {"sketch_proportional_line", "sketch_horiz_vert_line", "sketch_two_lines_intersection"},
            {
                "intersect_diag_and_slanted",
                "intersect_horiz_and_vert",
                "intersect_two_slanted",
                "intersect_x_equal",
            },
        ),
    ]

    for node_id, kp, sketch_svs, answer_svs in expected_specs:
        node = caps_graph.get_node(node_id)
        counts: Counter[str] = Counter()
        sketch_total = 0
        answer_total = 0

        for seed in range(1, 101):
            bundle = generate_problem_for_node(node, cognitive_level=kp, seed=seed)
            sv = str(bundle.seed_parameters.get("sub_variant"))
            counts[sv] += 1
            if bundle.response_type == "sketch_with_self_check":
                sketch_total += 1
                assert sv in sketch_svs
            else:
                answer_total += 1
                assert sv in answer_svs

        assert sketch_total == 50, f"{node_id} KP{kp} sketching count={sketch_total}"
        assert answer_total == 50, f"{node_id} KP{kp} answer-only count={answer_total}"
        assert set(counts.keys()) == sketch_svs | answer_svs

        sketch_counts = [counts[sv] for sv in sketch_svs]
        assert max(sketch_counts) - min(sketch_counts) <= 1, f"{node_id} KP{kp} sketch imbalance: {counts}"
        answer_counts = [counts[sv] for sv in answer_svs]
        assert max(answer_counts) - min(answer_counts) <= 1, f"{node_id} KP{kp} answer imbalance: {counts}"


def test_phase0_sub_variant_twin_locking_all_four_kps(
    caps_graph: ImmutableCAPSGraph,
) -> None:
    """Phase 0 sub_variant twin-locking finds fresh distinct seeds quickly for every sub-variant."""
    kp_variants: list[tuple[str, int, tuple[str, ...]]] = [
        (
            "gr9_pfa_014",
            3,
            (
                "sketch_table_method",
                "table_missing_y_int",
                "table_to_ordered_pair_int",
                "table_rearranged_eq_int",
            ),
        ),
        (
            "gr9_pfa_015",
            4,
            (
                "sketch_gradient_intercept",
                "step_from_y_int_std",
                "step_from_y_int_rearranged",
                "match_eq_to_line",
            ),
        ),
        (
            "gr9_pfa_016",
            4,
            (
                "sketch_dual_intercept",
                "match_graph_dual_int",
                "fails_origin_mcq",
                "second_intercept_calc",
            ),
        ),
        (
            "gr9_pfa_017",
            4,
            (
                "sketch_proportional_line",
                "sketch_horiz_vert_line",
                "sketch_two_lines_intersection",
                "intersect_diag_and_slanted",
                "intersect_horiz_and_vert",
                "intersect_two_slanted",
                "intersect_x_equal",
            ),
        ),
    ]

    for node_id, kp, variants in kp_variants:
        node = caps_graph.get_node(node_id)
        for sv in variants:
            b1 = _generate_deduped_bundle(
                node,
                cognitive_level=kp,
                seed=1,
                seen_problem_latex=set(),
                required_sub_variant=sv,
            )
            assert b1.seed_parameters.get("sub_variant") == sv

            seen = {_bundle_dedup_key(b1)}
            b2 = _generate_deduped_bundle(
                node,
                cognitive_level=kp,
                seed=1,
                seen_problem_latex=seen,
                required_sub_variant=sv,
            )
            assert b2.seed_parameters.get("sub_variant") == sv
            assert _bundle_dedup_key(b2) != _bundle_dedup_key(b1)
            if _normalise_latex_key(b2.prompt_sa_latex) == _normalise_latex_key(b1.prompt_sa_latex):
                assert b1.ui_input_type in MCQ_UI_INPUT_TYPES
                opts1 = sorted(
                    _normalise_latex_key(o.label_sa_latex) for o in (b1.mc_options or [])
                )
                opts2 = sorted(
                    _normalise_latex_key(o.label_sa_latex) for o in (b2.mc_options or [])
                )
                assert opts1 and opts2 and opts2 != opts1


def test_fixed_stem_mcq_dedup_live_session_and_shuffle_invariance(
    caps_graph: ImmutableCAPSGraph,
) -> None:
    """Fixed-stem MCQs (fails_origin_mcq) deduplicate by equation set, ignore option order, and spawn fresh twins live."""
    node = caps_graph.get_node("gr9_pfa_016")
    b1 = _generate_deduped_bundle(
        node,
        cognitive_level=4,
        seed=1,
        seen_problem_latex=set(),
        required_sub_variant="fails_origin_mcq",
    )
    assert b1.seed_parameters.get("sub_variant") == "fails_origin_mcq"
    assert b1.mc_options and len(b1.mc_options) == 4

    # 1. Re-ordering the exact same 4 equation options yields an identical session/bundle fingerprint.
    reversed_opts = [
        {"option_id": lt, "label_sa_latex": opt.label_sa_latex}
        for lt, opt in zip(("A", "B", "C", "D"), reversed(b1.mc_options), strict=True)
    ]
    assert _session_dedup_key(
        {
            "prompt_sa_latex": b1.prompt_sa_latex,
            "ui_input_type": b1.ui_input_type,
            "mc_options": reversed_opts,
        }
    ) == _bundle_dedup_key(b1)

    # 2. Non-MCQ items ignore hidden placement mc_options so identical stems still deduplicate.
    sketch_b = _generate_deduped_bundle(
        node,
        cognitive_level=4,
        seed=1,
        seen_problem_latex=set(),
        required_sub_variant="sketch_dual_intercept",
    )
    assert _bundle_dedup_key(sketch_b) == _normalise_latex_key(sketch_b.prompt_sa_latex)

    # 3. End-to-end live session: failing fails_origin_mcq spawns a fresh twin with a different equation set,
    #    and a subsequent /next request with the same seed also deduplicates via _load_seen_problem_latex.
    learner_id = uuid.uuid4()
    app, engine = _make_test_client(caps_graph, learner_id)
    try:
        with TestClient(app) as client:
            next_res = client.get(
                "/v1/practice/next",
                params={
                    "learner_id": str(learner_id),
                    "node_id": "gr9_pfa_016",
                    "cognitive_level": 4,
                    "sub_variant": "fails_origin_mcq",
                    "seed": 3,
                },
            )
            assert next_res.status_code == 200
            first_prob = next_res.json()
            assert first_prob["sub_variant"] == "fails_origin_mcq"
            first_opts = sorted(
                _normalise_latex_key(o["label_sa_latex"]) for o in first_prob["mc_options"]
            )

            # Pick a guaranteed wrong option via the inspector endpoint.
            ans_res = client.get(
                "/v1/practice/inspector/answer",
                params={"problem_instance_id": first_prob["problem_instance_id"]},
            )
            assert ans_res.status_code == 200
            correct_opt_id = ans_res.json()["correct_option_id"]
            wrong_opt_id = next(
                o["option_id"]
                for o in first_prob["mc_options"]
                if o["option_id"] != correct_opt_id
            )

            sub_res = client.post(
                "/v1/practice/submit",
                json={
                    "learner_id": str(learner_id),
                    "problem_instance_id": first_prob["problem_instance_id"],
                    "raw_input": wrong_opt_id,
                    "event_id": str(uuid.uuid4()),
                    "client_timestamp": utc_now().isoformat(),
                },
            )
            assert sub_res.status_code == 200
            sub_body = sub_res.json()
            assert sub_body["is_correct"] is False
            twin_prob = sub_body["next_problem"]
            if twin_prob is None:
                sub2_res = client.post(
                    "/v1/practice/submit",
                    json={
                        "learner_id": str(learner_id),
                        "problem_instance_id": first_prob["problem_instance_id"],
                        "raw_input": wrong_opt_id,
                        "event_id": str(uuid.uuid4()),
                        "client_timestamp": utc_now().isoformat(),
                    },
                )
                assert sub2_res.status_code == 200
                sub2_body = sub2_res.json()
                assert sub2_body["is_correct"] is False
                twin_prob = sub2_body["next_problem"]
            assert twin_prob is not None
            assert twin_prob["sub_variant"] == "fails_origin_mcq"
            twin_opts = sorted(
                _normalise_latex_key(o["label_sa_latex"]) for o in twin_prob["mc_options"]
            )
            assert twin_opts != first_opts

            # Subsequent /next with the exact same seed=3 must skip the already-seen equation set.
            next_again_res = client.get(
                "/v1/practice/next",
                params={
                    "learner_id": str(learner_id),
                    "node_id": "gr9_pfa_016",
                    "cognitive_level": 4,
                    "sub_variant": "fails_origin_mcq",
                    "seed": 3,
                },
            )
            assert next_again_res.status_code == 200
            next_again_prob = next_again_res.json()
            assert next_again_prob["sub_variant"] == "fails_origin_mcq"
            next_again_opts = sorted(
                _normalise_latex_key(o["label_sa_latex"]) for o in next_again_prob["mc_options"]
            )
            assert next_again_opts != first_opts
    finally:
        asyncio.run(engine.dispose())
