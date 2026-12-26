"""Phase 1 Backend Overhaul verification suite:
1. Deterministic DBE CAPS Grade 9 ATP ordering & strand rename.
2. Print Studio print-safe wording normaliser & number-set memo LaTeX.
3. 3-window leaderboard (`weekly`, `term`, `year`), personal standing & XP anti-farming guard.
4. Pattern diagram payload & prompt-to-diagram wording consistency (`gr9_pat_001`–`gr9_pat_003`).
"""

from __future__ import annotations

import json
import re
import uuid
from collections.abc import Generator
from datetime import UTC, datetime, timedelta
from pathlib import Path
from types import SimpleNamespace

import pytest
from app.api.teacher import _unescaped_dollar_positions
from app.config import get_settings
from app.core.auth import create_access_token
from app.curriculum.atp import GRADE_9_ATP_METADATA, get_atp_metadata, get_strand_label
from app.curriculum.graph import ImmutableCAPSGraph
from app.db.models import (
    ActiveProblemSession,
    EvaluationStatusEnum,
    FSMStateEnum,
    FSRSReviewEvent,
    LearnerNodeState,
    MacroStrandEnum,
    NodeStatusEnum,
    Profile,
    utc_now,
)
from app.generators.registry import generate_problem_for_node
from generators.grade9._geometry_layout import validate_diagram_spec
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession


@pytest.fixture(autouse=True)
def _reset_settings_cache() -> Generator[None, None, None]:
    get_settings.cache_clear()
    yield
    get_settings.cache_clear()


def _make_token(user_id: uuid.UUID, role: str, name: str = "User") -> str:
    return create_access_token(
        user_id=user_id,
        email=f"{role}.{str(user_id)[:8]}@harvestschools.org.za",
        role=role,
        display_name=name,
    )


def _add_event(
    db: AsyncSession,
    *,
    learner_id: uuid.UUID,
    node_id: str,
    ts: datetime,
    evaluation_status: str = EvaluationStatusEnum.CORRECT.value,
    fsm_state: str = FSMStateEnum.COMPLETED.value,
    cognitive_level: int = 1,
    raw_input: str = "42",
    xp_awarded: int = 15,
    response_time_ms: int = 25_000,
) -> FSRSReviewEvent:
    ev = FSRSReviewEvent(
        event_id=uuid.uuid4(),
        learner_id=learner_id,
        node_id=node_id,
        problem_instance_id=uuid.uuid4(),
        cognitive_level=cognitive_level,
        fsm_state=fsm_state,
        raw_input=raw_input,
        evaluation_status=evaluation_status,
        fsrs_rating=3 if evaluation_status == EvaluationStatusEnum.CORRECT.value else 1,
        xp_awarded=xp_awarded,
        hint_assisted=False,
        response_time_ms=response_time_ms,
        client_timestamp=ts,
        server_received_at=ts,
    )
    db.add(ev)
    return ev


# ---------------------------------------------------------------------------
# 1. Deterministic DBE CAPS Grade 9 ATP Ordering & Strand Rename
# ---------------------------------------------------------------------------


def test_all_53_grade9_nodes_have_valid_sequential_atp_metadata_and_no_calculus_strand(
    caps_graph: ImmutableCAPSGraph,
) -> None:
    """All 53 Grade 9 blueprints have valid atp_term (1..4), non-empty atp_unit, unique 1..53 atp_order, and zero 'Calculus' labels."""
    graph_json = json.loads(Path("curriculum_graph.json").read_text(encoding="utf-8"))
    compiled_ids = set(graph_json["nodes"].keys())
    assert len(compiled_ids) == 53
    assert set(GRADE_9_ATP_METADATA.keys()) == compiled_ids

    orders: list[int] = []
    for node_id in compiled_ids:
        meta = get_atp_metadata(node_id)
        assert meta is not None
        assert meta.atp_term in (1, 2, 3, 4)
        assert isinstance(meta.atp_unit, str) and meta.atp_unit.strip()
        orders.append(meta.atp_order)

    assert sorted(orders) == list(range(1, 54))

    # Every directed edge in the 53-node Grade 9 DAG must respect ATP teaching order
    for edge in graph_json["edges"]:
        u, v = edge["prerequisite_id"], edge["target_id"]
        assert GRADE_9_ATP_METADATA[u].atp_order < GRADE_9_ATP_METADATA[v].atp_order, (
            f"ATP order violates prerequisite edge {u} -> {v}"
        )

    # Zero "Calculus" strand labels anywhere in Grade 9
    for strand in MacroStrandEnum:
        label = get_strand_label(strand, grade=9)
        assert "calculus" not in label.lower(), f"Grade 9 strand label leaked Calculus: {label!r}"
    assert (
        get_strand_label(MacroStrandEnum.FUNCTIONS_PATTERNS_CALCULUS, grade=9)
        == "Patterns, Functions and Algebra"
    )
    # FET Grade 12 retains Calculus label
    assert (
        get_strand_label(MacroStrandEnum.FUNCTIONS_PATTERNS_CALCULUS, grade=12)
        == "Functions, Patterns and Calculus"
    )

    # ImmutableCAPSGraph compiled blueprints are ordered strictly by atp_order 1..53
    graph_orders = [GRADE_9_ATP_METADATA[bp.node.id].atp_order for bp in caps_graph.compiled_blueprint_nodes]
    assert graph_orders == list(range(1, 54))


@pytest.mark.asyncio
async def test_atp_metadata_and_strand_rename_exposed_across_teacher_and_learner_endpoints(
    async_client: AsyncClient,
    db_session: AsyncSession,
) -> None:
    """Teacher mastery, class-unlocks, learner dashboard, and curriculum blueprints share identical ATP order and zero Calculus labels."""
    teacher_id = uuid.uuid4()
    learner_id = uuid.uuid4()
    db_session.add_all(
        [
            Profile(id=teacher_id, display_name="Ms Dlamini", enrolled_grade=9, role="teacher"),
            Profile(id=learner_id, display_name="Thabo Mokoena", enrolled_grade=9, role="student"),
        ]
    )
    await db_session.commit()

    teacher_headers = {"Authorization": f"Bearer {_make_token(teacher_id, 'teacher', 'Ms Dlamini')}"}
    student_headers = {"Authorization": f"Bearer {_make_token(learner_id, 'student', 'Thabo')}"}

    # Unlock two topics out of alphabetical order to confirm ATP ordering
    for nid in ("gr9_ssg_008", "gr9_num_001"):
        r_put = await async_client.put(
            f"/v1/teacher/class-unlocks/{nid}",
            json={"unlocked": True, "grade": 9},
            headers=teacher_headers,
        )
        assert r_put.status_code == 200
        put_data = r_put.json()
        assert put_data["atp_order"] == GRADE_9_ATP_METADATA[nid].atp_order
        assert put_data["atp_term"] == GRADE_9_ATP_METADATA[nid].atp_term
        assert put_data["atp_unit"] == GRADE_9_ATP_METADATA[nid].atp_unit
        assert "calculus" not in (put_data["strand"] or "").lower()

    # 1. Teacher mastery payload
    r_mastery = await async_client.get("/v1/teacher/mastery", params={"grade": 9}, headers=teacher_headers)
    assert r_mastery.status_code == 200
    mastery_data = r_mastery.json()
    mastery_orders = [n["atp_order"] for n in mastery_data["nodes"]]
    assert mastery_orders == list(range(1, 54))
    assert all(n["atp_term"] in (1, 2, 3, 4) and n["atp_unit"] for n in mastery_data["nodes"])
    for sp in mastery_data["strand_progress"]:
        assert "calculus" not in sp["label"].lower()
        assert "calculus" not in sp["strand"].lower()
    for n in mastery_data["nodes"]:
        assert "calculus" not in n["macro_strand_label"].lower()
        assert "calculus" not in n["strand"].lower()
    pat_node = next(n for n in mastery_data["nodes"] if n["node_id"] == "gr9_pat_001")
    assert pat_node["strand"] == "Patterns, Functions and Algebra"
    assert pat_node["macro_strand_label"] == "Patterns, Functions and Algebra"

    # 2. Teacher class-unlocks topic list payload
    r_unlocks = await async_client.get(
        "/v1/teacher/class-unlocks", params={"grade": 9}, headers=teacher_headers
    )
    assert r_unlocks.status_code == 200
    unlock_data = r_unlocks.json()
    assert unlock_data["unlocked_node_ids"] == ["gr9_num_001", "gr9_ssg_008"]
    assert [t["atp_order"] for t in unlock_data["topics"]] == list(range(1, 54))
    assert all("calculus" not in t["strand"].lower() for t in unlock_data["topics"])

    # 3. Learner dashboard payload
    r_dash = await async_client.get(
        "/v1/practice/dashboard",
        params={"learner_id": str(learner_id)},
        headers=student_headers,
    )
    assert r_dash.status_code == 200
    dash_data = r_dash.json()
    assert [lesson["atp_order"] for lesson in dash_data["lessons"]] == list(range(1, 54))
    assert [lesson["node_id"] for lesson in dash_data["lessons"]] == [
        n["node_id"] for n in mastery_data["nodes"]
    ]
    assert all("calculus" not in (lesson["strand"] or "").lower() for lesson in dash_data["lessons"])

    # 4. Curriculum blueprints payload
    r_bp = await async_client.get("/v1/curriculum/blueprints", headers=student_headers)
    assert r_bp.status_code == 200
    bp_nodes = r_bp.json()["nodes"]
    assert [b["atp_order"] for b in bp_nodes] == list(range(1, 54))
    assert all("calculus" not in b["strand"].lower() for b in bp_nodes)


# ---------------------------------------------------------------------------
# 2. Print Studio: Print-Safe Wording Normaliser & Number-Set Memo LaTeX
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_print_studio_normaliser_zero_select_all_and_number_set_latex_and_interactive_untouched(
    async_client: AsyncClient,
) -> None:
    """Print Studio rewrites non-MCQ prompts to print-safe wording and blackboard-bold LaTeX without altering interactive practice."""
    teacher_id = uuid.uuid4()
    teacher_headers = {"Authorization": f"Bearer {_make_token(teacher_id, 'teacher', 'Ms Naidoo')}"}

    # 1. gr9_num_001 across all 4 KPs (multi_select_chips -> non-MCQ in Print Studio)
    resp = await async_client.get(
        "/v1/teacher/curriculum/nodes/gr9_num_001/pack",
        params={"kp1": 6, "kp2": 4, "kp3": 4, "kp4": 4, "seed": 1},
        headers=teacher_headers,
    )
    assert resp.status_code == 200
    pack = resp.json()
    assert pack["count"] == 18

    saw_blackboard_bold = False
    for w_item, m_item in zip(pack["worksheet_items"], pack["memo_items"], strict=True):
        assert w_item["ui_input_type"] != "single_select_mcq"
        prompt = w_item["prompt_sa_latex"]
        assert "select all" not in prompt.lower(), f"Leaked 'Select all' in worksheet: {prompt!r}"
        assert not re.search(r"\b(?:click|tap|enter|choose the)\b", prompt, re.IGNORECASE), (
            f"Leaked digital verb in worksheet: {prompt!r}"
        )
        if "number sets" in prompt.lower():
            assert r"$\mathbb{N}, \mathbb{N}_0, \mathbb{Z}, \mathbb{Q}, \mathbb{Q}', \mathbb{R}$" in prompt

        final_ans = m_item["final_answer_sa"]
        assert "select all" not in final_ans.lower()
        assert len(_unescaped_dollar_positions(final_ans)) % 2 == 0
        if final_ans not in {"Non-Real", "Undefined"}:
            saw_blackboard_bold = True
            assert r"\mathbb{" in final_ans, f"Expected blackboard-bold LaTeX in memo: {final_ans!r}"
            assert not re.search(r"(?<!\\)\bN0\b", final_ans), f"Plain N0 leaked: {final_ans!r}"
            assert not re.search(r"(?<!\\)\bQ;\s*R\b", final_ans), f"Plain Q; R leaked: {final_ans!r}"
            for can_ans in m_item["canonical_answers_sa"]:
                assert r"\mathbb{" in can_ans

        for step in m_item["worked_steps_sa"]:
            assert "select all" not in step.lower()
            assert len(_unescaped_dollar_positions(step)) % 2 == 0
        for s_step in m_item["socratic_steps"]:
            assert "select all" not in s_step["hint_sa_latex"].lower()

    assert saw_blackboard_bold is True

    # 2. Additional non-MCQ nodes with "Enter ..." / "select the SA CAPS reason"
    for nid in ("gr9_equ_003", "gr9_num_002", "gr9_fnc_002", "gr9_pat_002", "gr9_ssg_008", "gr9_ssg_014"):
        r_other = await async_client.get(
            f"/v1/teacher/curriculum/nodes/{nid}/pack",
            params={"kp1": 2, "kp2": 2, "kp3": 2, "seed": 5},
            headers=teacher_headers,
        )
        assert r_other.status_code == 200
        for w_item in r_other.json()["worksheet_items"]:
            if w_item["ui_input_type"] != "single_select_mcq":
                p_txt = w_item["prompt_sa_latex"]
                assert "select all" not in p_txt.lower(), f"{nid} leaked Select all: {p_txt!r}"
                assert "select the sa caps reason" not in p_txt.lower(), f"{nid} leaked select reason: {p_txt!r}"
                assert not re.search(r"\benter\s+(?:the|only|\$)", p_txt, re.IGNORECASE), (
                    f"{nid} leaked Enter verb: {p_txt!r}"
                )

    # 3. True single_select_mcq items retain original prompt and printed mc_options
    r_mcq = await async_client.get(
        "/v1/teacher/curriculum/nodes/gr9_ssg_010/pack",
        params={"kp": 1, "count": 4, "seed": 1},
        headers=teacher_headers,
    )
    assert r_mcq.status_code == 200
    for w_item in r_mcq.json()["worksheet_items"]:
        if w_item["ui_input_type"] == "single_select_mcq":
            assert w_item["mc_options"] is not None and len(w_item["mc_options"]) >= 2

    # 4. Interactive practice prompt for gr9_num_001 remains untouched!
    interactive_bundle = generate_problem_for_node(
        SimpleNamespace(id="gr9_num_001"),
        cognitive_level=1,
        seed=1,
        is_placement_mc=False,
    )
    assert interactive_bundle.prompt_sa_latex.startswith("Select all number sets to which")
    assert interactive_bundle.canonical_expr_strings == ["N", "N0", "Z", "Q", "R"]


# ---------------------------------------------------------------------------
# 3. Leaderboard (`year` Window, Defaults, Personal Standing) & XP Anti-Farming
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_leaderboard_three_windows_defaults_sorts_and_personal_standing(
    async_client: AsyncClient,
    db_session: AsyncSession,
) -> None:
    """Verify weekly/term/year default sort rules, all 4 teacher sort options, and learner personal_standing."""
    teacher_id = uuid.uuid4()
    students = [
        (uuid.uuid4(), "A. Sipho"),
        (uuid.uuid4(), "B. Lerato"),
        (uuid.uuid4(), "C. Kabelo"),
        (uuid.uuid4(), "D. Zanele"),
        (uuid.uuid4(), "E. Nadia"),
        (uuid.uuid4(), "F. Bongani"),  # 6th place -> outside Top 5
    ]

    db_session.add(
        Profile(id=teacher_id, display_name="Mr Botha", enrolled_grade=9, total_xp=9999, role="teacher")
    )
    for sid, name in students:
        db_session.add(Profile(id=sid, display_name=name, enrolled_grade=9, total_xp=0, role="student"))

    now_utc = utc_now()
    all_53_sample = [
        "gr9_num_001", "gr9_num_002", "gr9_num_003", "gr9_num_004",
        "gr9_int_001", "gr9_int_002", "gr9_exp_001", "gr9_exp_002",
    ]

    def _give_mastered(sid: uuid.UUID, count: int) -> None:
        for nid in all_53_sample[:count]:
            db_session.add(
                LearnerNodeState(
                    learner_id=sid,
                    node_id=nid,
                    status=NodeStatusEnum.MASTERED.value,
                    last_reviewed_at=now_utc - timedelta(days=5),
                )
            )

    # A. Sipho: 5 mastered, 100 XP 200 days ago (year only!), 100% accuracy in year
    _give_mastered(students[0][0], 5)
    _add_event(db_session, learner_id=students[0][0], node_id="gr9_num_001", ts=now_utc - timedelta(days=200), xp_awarded=100)

    # B. Lerato: 5 mastered, 100 XP 200 days ago, 50% accuracy in year (loses year tie-break to Sipho on accuracy!)
    _give_mastered(students[1][0], 5)
    _add_event(db_session, learner_id=students[1][0], node_id="gr9_num_001", ts=now_utc - timedelta(days=200), xp_awarded=100)
    _add_event(
        db_session,
        learner_id=students[1][0],
        node_id="gr9_num_002",
        ts=now_utc - timedelta(days=200),
        evaluation_status=EvaluationStatusEnum.INCORRECT.value,
        xp_awarded=0,
    )

    # C. Kabelo: 4 mastered, 60 XP 40 days ago (term & year), 3 Socratic recoveries this week
    _give_mastered(students[2][0], 4)
    _add_event(db_session, learner_id=students[2][0], node_id="gr9_num_001", ts=now_utc - timedelta(days=40), xp_awarded=60)
    for i in range(3):
        _add_event(
            db_session,
            learner_id=students[2][0],
            node_id="gr9_int_001",
            ts=now_utc - timedelta(hours=i + 1),
            fsm_state=FSMStateEnum.S3_TRANSFER_PROBLEM.value,
            evaluation_status=EvaluationStatusEnum.CORRECT.value,
            xp_awarded=10,
        )

    # D. Zanele: 3 mastered, huge weekly XP (250 XP) + 4-day daily streak
    _give_mastered(students[3][0], 3)
    for d_off in range(4):
        _add_event(
            db_session,
            learner_id=students[3][0],
            node_id="gr9_exp_001",
            ts=now_utc - timedelta(days=d_off),
            xp_awarded=60 if d_off < 3 else 70,
        )

    # E. Nadia: 2 mastered, 40 XP this week (5th place in year!)
    _give_mastered(students[4][0], 2)
    _add_event(db_session, learner_id=students[4][0], node_id="gr9_num_001", ts=now_utc - timedelta(days=1), xp_awarded=40)

    # F. Bongani: 1 mastered, 15 XP this week (6th place -> outside Top 5!)
    _give_mastered(students[5][0], 1)
    _add_event(db_session, learner_id=students[5][0], node_id="gr9_num_001", ts=now_utc - timedelta(days=1), xp_awarded=15)

    await db_session.commit()

    teacher_headers = {"Authorization": f"Bearer {_make_token(teacher_id, 'teacher', 'Mr Botha')}"}

    # 1. Teacher default sort for weekly -> xp (Zanele #1 with 250 XP)
    r_wk = await async_client.get("/v1/teacher/leaderboard", params={"window": "weekly"}, headers=teacher_headers)
    assert r_wk.status_code == 200
    wk_data = r_wk.json()
    assert wk_data["window"] == "weekly"
    assert wk_data["sort_by"] == "xp"
    assert wk_data["entries"][0]["display_name"] == "D. Zanele"

    # 2. Teacher default sort for term -> mastered_nodes tie-broken by xp
    r_term = await async_client.get("/v1/teacher/leaderboard", params={"window": "term"}, headers=teacher_headers)
    assert r_term.status_code == 200
    term_data = r_term.json()
    assert term_data["window"] == "term"
    assert term_data["sort_by"] == "mastered_nodes"
    assert term_data["entries"][0]["mastered_nodes"] == 5

    # 3. Teacher default sort for year -> mastered_nodes, then xp, then accuracy (Sipho beats Lerato on accuracy!)
    r_yr = await async_client.get("/v1/teacher/leaderboard", params={"window": "year"}, headers=teacher_headers)
    assert r_yr.status_code == 200
    yr_data = r_yr.json()
    assert yr_data["window"] == "year"
    assert yr_data["sort_by"] == "mastered_nodes"
    assert yr_data["entries"][0]["display_name"] == "A. Sipho"
    assert yr_data["entries"][1]["display_name"] == "B. Lerato"
    assert yr_data["entries"][0]["xp"] == 100  # Includes 200-day-old event!
    assert yr_data["entries"][0]["accuracy"] == 100.0
    assert yr_data["entries"][1]["accuracy"] == 50.0

    # 4. All 4 teacher sort options across all 3 windows (including daily_streak alias)
    for win in ("weekly", "term", "year"):
        for sort_opt in ("mastered_nodes", "socratic_recoveries", "daily_streak", "xp"):
            r_opt = await async_client.get(
                "/v1/teacher/leaderboard",
                params={"window": win, "sort_by": sort_opt},
                headers=teacher_headers,
            )
            assert r_opt.status_code == 200
            entries = r_opt.json()["entries"]
            assert len(entries) == 6
            assert all(e["display_name"] != "Mr Botha" for e in entries)
            if sort_opt == "socratic_recoveries":
                assert entries[0]["display_name"] == "C. Kabelo"
            elif sort_opt == "daily_streak":
                assert entries[0]["display_name"] == "D. Zanele"

    # 5. Learner personal_standing for 6th-place student (outside Top 5) on window=year
    bongani_id = students[5][0]
    bongani_headers = {"Authorization": f"Bearer {_make_token(bongani_id, 'student', 'F. Bongani')}"}
    r_l6 = await async_client.get(
        "/v1/practice/leaderboard",
        params={"learner_id": str(bongani_id), "window": "year"},
        headers=bongani_headers,
    )
    assert r_l6.status_code == 200
    l6 = r_l6.json()
    assert l6["window"] == "year"
    assert l6["sort_by"] == "mastered_nodes"
    assert len(l6["entries"]) == 5
    ps6 = l6["personal_standing"]
    assert ps6["rank"] == 6
    assert ps6["in_top_5"] is False
    assert ps6["mastered_nodes"] == 1
    assert ps6["xp"] == 15
    assert ps6["accuracy"] == 100.0
    assert ps6["nodes_behind_top_5"] == 1  # 5th place Nadia has 2 mastered -> 2 - 1 = 1
    assert ps6["xp_behind_top_5"] == 25  # 5th place Nadia has 40 XP -> 40 - 15 = 25

    # 6. Learner personal_standing for Top-5 student (Sipho #1) on window=year
    sipho_id = students[0][0]
    sipho_headers = {"Authorization": f"Bearer {_make_token(sipho_id, 'student', 'A. Sipho')}"}
    r_l1 = await async_client.get(
        "/v1/practice/leaderboard",
        params={"learner_id": str(sipho_id), "window": "year"},
        headers=sipho_headers,
    )
    assert r_l1.status_code == 200
    ps1 = r_l1.json()["personal_standing"]
    assert ps1["rank"] == 1
    assert ps1["in_top_5"] is True
    assert ps1["nodes_behind_top_5"] == 0
    assert ps1["xp_behind_top_5"] == 0


@pytest.mark.asyncio
async def test_xp_anti_farming_blocks_non_due_mastered_replays_but_allows_new_mastery_and_due_reviews(
    async_client: AsyncClient,
    db_session: AsyncSession,
) -> None:
    """Replaying an already-mastered, non-due node awards 0 XP; unmastered progression and due reviews award full XP."""
    learner_id = uuid.uuid4()
    now_utc = utc_now()
    db_session.add(
        Profile(
            id=learner_id,
            display_name="Anti-Farm Student",
            enrolled_grade=9,
            total_xp=0,
            role="student",
        )
    )
    db_session.add_all(
        [
            # 1. Unmastered node (UNLOCKED) -> earns full XP
            LearnerNodeState(
                learner_id=learner_id,
                node_id="gr9_pat_001",
                status=NodeStatusEnum.UNLOCKED.value,
                fsrs_stability=0.0,
                fsrs_difficulty=5.0,
                consecutive_unassisted_passes=0,
            ),
            # 2. Already MASTERED and NOT due (next_due_at 14 days in future, high stability) -> 0 XP on replay
            LearnerNodeState(
                learner_id=learner_id,
                node_id="gr9_num_001",
                status=NodeStatusEnum.MASTERED.value,
                fsrs_stability=20.0,
                fsrs_difficulty=5.0,
                last_reviewed_at=now_utc - timedelta(hours=1),
                next_due_at=now_utc + timedelta(days=14),
                consecutive_unassisted_passes=5,
            ),
            # 3. Already MASTERED and DUE (next_due_at in the past) -> earns XP once, then 0 XP on immediate replay
            LearnerNodeState(
                learner_id=learner_id,
                node_id="gr9_num_002",
                status=NodeStatusEnum.MASTERED.value,
                fsrs_stability=4.0,
                fsrs_difficulty=5.0,
                last_reviewed_at=now_utc - timedelta(days=10),
                next_due_at=now_utc - timedelta(days=2),
                consecutive_unassisted_passes=5,
            ),
        ]
    )
    await db_session.commit()

    async def _answer_correctly(node_id: str, seed: int) -> dict:
        nxt = await async_client.get(
            "/v1/practice/next",
            params={"learner_id": str(learner_id), "node_id": node_id, "cognitive_level": 1, "seed": seed},
        )
        assert nxt.status_code == 200
        prob = nxt.json()
        sess = await db_session.get(ActiveProblemSession, uuid.UUID(prob["problem_instance_id"]))
        assert sess is not None
        canon = sess.canonical_solution_server_only["canonical_expr_strings"]
        raw = "; ".join(canon)
        sub = await async_client.post(
            "/v1/practice/submit",
            json={
                "learner_id": str(learner_id),
                "problem_instance_id": prob["problem_instance_id"],
                "raw_input": raw,
                "response_time_ms": 15_000,
                "event_id": str(uuid.uuid4()),
                "client_timestamp": datetime.now(UTC).isoformat(),
            },
        )
        assert sub.status_code == 200
        return sub.json()

    # 1. Unmastered node -> awards full 15 XP
    r_new = await _answer_correctly("gr9_pat_001", seed=1)
    assert r_new["evaluation_status"] == EvaluationStatusEnum.CORRECT.value
    assert r_new["xp_delta"] == 15
    assert r_new["total_xp"] == 15

    # 2. Already-mastered, non-due node replayed repeatedly -> 0 XP every time, still graded CORRECT
    for rep_seed in (1, 2, 3):
        r_farm = await _answer_correctly("gr9_num_001", seed=rep_seed)
        assert r_farm["evaluation_status"] == EvaluationStatusEnum.CORRECT.value
        assert r_farm["xp_delta"] == 0
        assert r_farm["total_xp"] == 15

    # 3. Already-mastered, DUE spaced review -> awards full 15 XP
    r_due = await _answer_correctly("gr9_num_002", seed=1)
    assert r_due["evaluation_status"] == EvaluationStatusEnum.CORRECT.value
    assert r_due["xp_delta"] == 15
    assert r_due["total_xp"] == 30

    # 4. Immediately replaying the just-reviewed node (no longer due) -> 0 XP
    r_due_replay = await _answer_correctly("gr9_num_002", seed=2)
    assert r_due_replay["evaluation_status"] == EvaluationStatusEnum.CORRECT.value
    assert r_due_replay["xp_delta"] == 0
    assert r_due_replay["total_xp"] == 30


# ---------------------------------------------------------------------------
# 4. Pattern Diagrams & Prompt Wording Audit (`gr9_pat_001`–`gr9_pat_003`)
# ---------------------------------------------------------------------------


def _count_dots_per_figure(spec: dict) -> list[int]:
    captions = spec["captions"]
    counts = [0 for _ in captions]
    for dot in spec["dots"]:
        nearest = min(range(len(captions)), key=lambda i: abs(float(dot["x"]) - float(captions[i]["x"])))
        counts[nearest] += 1
    return counts


def _count_segments_per_figure(spec: dict) -> list[int]:
    num_figs = len(spec["captions"])
    return [
        sum(1 for seg in spec["segments"] if str(seg.get("id", "")).startswith(f"f{fig}_"))
        for fig in range(1, num_figs + 1)
    ]


def _count_polygons_per_figure(spec: dict) -> list[int]:
    num_figs = len(spec["captions"])
    return [
        sum(
            1
            for poly in spec["polygons"]
            if poly.get("vertices") and str(poly["vertices"][0]).startswith(f"f{fig}_")
        )
        for fig in range(1, num_figs + 1)
    ]


@pytest.mark.parametrize("node_id", ["gr9_pat_001", "gr9_pat_002", "gr9_pat_003"])
def test_pattern_diagrams_and_prompts_match_across_seeds(node_id: str) -> None:
    """Every visual problem in gr9_pat_001–003 emits a valid, non-empty diagram_spec matching its sequence and prompt."""
    node = SimpleNamespace(id=node_id)
    visual_checked = 0

    for kp in (1, 2, 3, 4):
        for seed in range(1, 31):
            bundle = generate_problem_for_node(node, cognitive_level=kp, seed=seed, is_placement_mc=False)
            spec = bundle.diagram_spec
            if spec is None:
                continue
            visual_checked += 1

            # 1. Valid schema & non-empty viewBox + captions
            assert validate_diagram_spec(spec) == [], f"{node_id} KP{kp} seed={seed} invalid diagram_spec"
            assert spec["kind"] == "euclidean"
            assert spec["viewBox"]["width"] > 0 and spec["viewBox"]["height"] > 0
            assert [c["text"] for c in spec["captions"]] == ["Fig. 1", "Fig. 2", "Fig. 3"]

            params = bundle.seed_parameters
            vkey = str(params["visual_key"])
            expected_counts = [int(params["t1"]), int(params["t2"]), int(params["t3"])]

            # 2. Exact visual count matches [t1, t2, t3]
            if vkey.startswith("match_"):
                assert _count_segments_per_figure(spec) == expected_counts
                assert all(pt.get("hideLabel") is True for pt in spec["points"].values())
            elif vkey.startswith("sq_tiles_"):
                assert _count_polygons_per_figure(spec) == expected_counts
                assert all(pt.get("hideLabel") is True for pt in spec["points"].values())
            else:
                assert len(spec.get("dots", [])) == sum(expected_counts)
                assert _count_dots_per_figure(spec) == expected_counts

            # 3. Prompt wording consistency (never plain "square dot arrays" / "square tile grids" when shifted c > 0)
            prompt = bundle.prompt_sa_latex
            assert f"${expected_counts[0]}$" in prompt
            assert f"${expected_counts[1]}$" in prompt

            if vkey.startswith("sq_dots_") and not vkey.endswith("_0"):
                assert "extra dot" in prompt.lower(), (
                    f"Shifted square dot pattern {vkey} ({expected_counts}) missing extra-dot wording: {prompt!r}"
                )
            if vkey.startswith("sq_tiles_") and not vkey.endswith("_0"):
                assert "extra tile" in prompt.lower(), (
                    f"Shifted square tile pattern {vkey} ({expected_counts}) missing extra-tile wording: {prompt!r}"
                )
            if bundle.task_id == "pat_visual_classify_mcq":
                assert "doubling" not in prompt.lower()
                assert "tripling" not in prompt.lower()

    assert visual_checked >= 15
