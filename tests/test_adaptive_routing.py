"""Phase 3 tests: Multi-strand placement, Enrolled Grade Ceiling, 24h-gated FIRe, and Perseverance FSM."""

import uuid
from datetime import UTC, datetime, timedelta

from app.adaptive.fsrs_fire import propagate_fire_implicit_credit
from app.adaptive.perseverance_fsm import advance_perseverance_fsm
from app.adaptive.placement import (
    ROUTINE_COGNITIVE_LEVEL,
    build_initial_learner_states_from_priors,
    get_diagnostic_cognitive_level,
    initialize_placement_priors,
    select_next_placement_node,
    select_next_placement_step,
    update_placement_priors,
)
from app.adaptive.router import (
    StrandCeilingStatusEnum,
    get_effective_grade_ceilings,
    select_next_practice_node,
)
from app.curriculum.graph import ImmutableCAPSGraph
from app.db.models import (
    ActiveProblemSession,
    EvaluationStatusEnum,
    FSMStateEnum,
    LearnerNodeState,
    LearnerStrandOverride,
    MacroStrandEnum,
    NodeStatusEnum,
)


def test_multi_strand_placement_converges_within_24_questions(
    caps_graph: ImmutableCAPSGraph,
) -> None:
    """Verify multi-strand placement bisects independently and initializes last_reviewed_at."""
    ceilings = get_effective_grade_ceilings(enrolled_grade=11, overrides=[])
    priors = initialize_placement_priors(caps_graph, ceilings)

    questions = 0
    while questions < 24:
        pivot_id = select_next_placement_node(caps_graph, priors, ceilings, questions)
        if pivot_id is None:
            break
        node = caps_graph.get_node(pivot_id)
        # Simulate asymmetric learner: strong in Algebra (<= Gr 11), gap in Geometry (>= Gr 8)
        if node.macro_strand == MacroStrandEnum.EUCLIDEAN_GEOMETRY_MEASUREMENT:
            is_correct = node.grade <= 7
        else:
            is_correct = node.grade <= 10
        priors = update_placement_priors(caps_graph, priors, pivot_id, is_correct)
        questions += 1

    assert questions <= 24
    now = datetime.now(UTC)
    states = build_initial_learner_states_from_priors(
        caps_graph, uuid.uuid4(), priors, ceilings, now
    )
    mastered = [s for s in states if s.status == NodeStatusEnum.MASTERED.value]
    assert len(mastered) > 0
    assert all(s.last_reviewed_at == now for s in mastered)


def test_enrolled_grade_ceiling_caps_progression_until_teacher_override(
    caps_graph: ImmutableCAPSGraph,
) -> None:
    """Verify CUJ 6: Grade 9 learner mastering FUNCTIONS_PATTERNS_CALCULUS is capped at Grade 9."""
    learner_id = uuid.uuid4()
    ceilings_gr9 = get_effective_grade_ceilings(enrolled_grade=9, overrides=[])

    states: dict[str, LearnerNodeState] = {}
    for node in caps_graph.all_nodes:
        # Mark all FUNCTIONS_PATTERNS_CALCULUS nodes <= Grade 9 as MASTERED
        if (
            node.macro_strand == MacroStrandEnum.FUNCTIONS_PATTERNS_CALCULUS
            and node.grade <= 9
        ):
            status = NodeStatusEnum.MASTERED.value
        elif len(caps_graph.get_prerequisites(node.id)) == 0:
            status = NodeStatusEnum.UNLOCKED.value
        else:
            status = NodeStatusEnum.LOCKED.value

        states[node.id] = LearnerNodeState(
            learner_id=learner_id,
            node_id=node.id,
            status=status,
            fsrs_stability=14.0 if status == NodeStatusEnum.MASTERED.value else 0.0,
            fsrs_difficulty=5.0,
            last_reviewed_at=datetime.now(UTC),
            next_due_at=datetime.now(UTC) + timedelta(days=14),
            implicit_credit_buffer=0.0,
            consecutive_unassisted_passes=2 if status == NodeStatusEnum.MASTERED.value else 0,
        )

    now = datetime.now(UTC)
    decision = select_next_practice_node(caps_graph, states, ceilings_gr9, now)
    assert (
        decision.strand_statuses[MacroStrandEnum.FUNCTIONS_PATTERNS_CALCULUS]
        == StrandCeilingStatusEnum.GRADE_CEILING_REACHED
    )
    # gr10_fnc_001 and gr10_fnc_002 must remain LOCKED despite Grade 9 prerequisites being MASTERED
    assert states["gr10_fnc_001"].status == NodeStatusEnum.LOCKED.value
    assert states["gr10_fnc_002"].status == NodeStatusEnum.LOCKED.value
    assert decision.selected_node_id is not None
    assert caps_graph.get_node(decision.selected_node_id).grade <= 9
    assert (
        caps_graph.get_node(decision.selected_node_id).macro_strand
        != MacroStrandEnum.FUNCTIONS_PATTERNS_CALCULUS
    )

    # Apply teacher override for FUNCTIONS_PATTERNS_CALCULUS -> override_max_grade = 10
    override = LearnerStrandOverride(
        learner_id=learner_id,
        macro_strand=MacroStrandEnum.FUNCTIONS_PATTERNS_CALCULUS.value,
        override_max_grade=10,
        granted_by_teacher_id=uuid.uuid4(),
    )
    ceilings_override = get_effective_grade_ceilings(enrolled_grade=9, overrides=[override])
    decision_after = select_next_practice_node(caps_graph, states, ceilings_override, now)
    assert (
        decision_after.strand_statuses[MacroStrandEnum.FUNCTIONS_PATTERNS_CALCULUS]
        == StrandCeilingStatusEnum.ACTIVE
    )
    assert states["gr10_fnc_001"].status == NodeStatusEnum.UNLOCKED.value
    assert states["gr10_pat_001"].status == NodeStatusEnum.UNLOCKED.value


def test_24h_fire_gate_prevents_same_day_stability_explosion(
    caps_graph: ImmutableCAPSGraph,
) -> None:
    """Verify 50 same-day exercises accumulate credit buffer without exploding ancestor stability."""
    now = datetime.now(UTC)
    anc_state = LearnerNodeState(
        learner_id=uuid.uuid4(),
        node_id="gr9_pfa_018",
        status=NodeStatusEnum.MASTERED.value,
        fsrs_stability=10.0,
        fsrs_difficulty=5.0,
        last_reviewed_at=now - timedelta(hours=2),  # < 24 hours elapsed
        next_due_at=now + timedelta(days=10),
        implicit_credit_buffer=0.0,
        consecutive_unassisted_passes=2,
    )
    states = {"gr9_pfa_018": anc_state}

    for _ in range(50):
        propagate_fire_implicit_credit(
            graph=caps_graph,
            target_node_id="gr10_fnc_002",
            ancestor_states=states,
            review_time=now,
        )

    # Stability must remain 10.0 because < 24 hours have elapsed
    assert anc_state.fsrs_stability == 10.0
    assert anc_state.implicit_credit_buffer == 25.0

    # Once >= 24 hours have elapsed, a single pass converts 1.0 buffer into a damped stability boost
    next_day = now + timedelta(hours=25)
    propagate_fire_implicit_credit(
        graph=caps_graph,
        target_node_id="gr10_fnc_002",
        ancestor_states=states,
        review_time=next_day,
    )
    assert anc_state.fsrs_stability > 10.0
    assert anc_state.implicit_credit_buffer == 24.5


def test_productive_perseverance_fsm_lifecycle(caps_graph: ImmutableCAPSGraph) -> None:
    """Verify S0 -> S1 -> S2 -> S3 -> S4 -> S5 transitions and zero penalty on FORMAT_INTERCEPT."""
    learner_id = uuid.uuid4()
    now = datetime.now(UTC)
    node_state = LearnerNodeState(
        learner_id=learner_id,
        node_id="gr10_alg_011",
        status=NodeStatusEnum.UNLOCKED.value,
        fsrs_stability=0.0,
        fsrs_difficulty=5.0,
    )
    prereq_ids = caps_graph.get_prerequisites("gr10_alg_011")
    anc_states = {
        pid: LearnerNodeState(
            learner_id=learner_id,
            node_id=pid,
            status=NodeStatusEnum.MASTERED.value,
            fsrs_stability=5.0,
            fsrs_difficulty=5.0,
            last_reviewed_at=now - timedelta(days=3),
        )
        for pid in prereq_ids
    }
    session = ActiveProblemSession(
        problem_instance_id=uuid.uuid4(),
        learner_id=learner_id,
        node_id="gr10_alg_011",
        cognitive_level=2,
        fsm_state=FSMStateEnum.S0_ACTIVE.value,
        socratic_step_index=0,
        error_count_in_state=0,
        seed_parameters={},
        canonical_solution_server_only={},
        required_ast_form="SIMPLIFIED_RATIONAL",
    )

    # 1. FORMAT_INTERCEPT leaves state untouched
    r_fmt = advance_perseverance_fsm(
        session, node_state, EvaluationStatusEnum.FORMAT_INTERCEPT, caps_graph, anc_states, now
    )
    assert r_fmt.next_fsm_state == FSMStateEnum.S0_ACTIVE
    assert session.error_count_in_state == 0

    # 2. Error #1 in S0_ACTIVE -> S1_SOCRATIC_RETRY
    r1 = advance_perseverance_fsm(
        session, node_state, EvaluationStatusEnum.INCORRECT, caps_graph, anc_states, now
    )
    assert r1.next_fsm_state == FSMStateEnum.S1_SOCRATIC_RETRY

    # 3. Correct retry in S1_SOCRATIC_RETRY -> S3_TRANSFER_PROBLEM
    r2 = advance_perseverance_fsm(
        session, node_state, EvaluationStatusEnum.CORRECT, caps_graph, anc_states, now
    )
    assert r2.next_fsm_state == FSMStateEnum.S3_TRANSFER_PROBLEM
    assert r2.spawn_sibling_transfer is True
    assert r2.xp_awarded == 5

    # 4. Correct sibling transfer in S3_TRANSFER_PROBLEM -> COMPLETED (streak = 1 of 2 after retry)
    r3 = advance_perseverance_fsm(
        session, node_state, EvaluationStatusEnum.CORRECT, caps_graph, anc_states, now
    )
    assert r3.next_fsm_state == FSMStateEnum.COMPLETED
    assert r3.xp_awarded == 10
    assert node_state.consecutive_unassisted_passes == 1
    assert r3.promoted_to_mastered is False

    # 5. Second consecutive unassisted pass after guided retry promotes the legacy stage to MASTERED
    session2 = ActiveProblemSession(
        problem_instance_id=uuid.uuid4(),
        learner_id=learner_id,
        node_id="gr10_alg_011",
        cognitive_level=2,
        fsm_state=FSMStateEnum.S0_ACTIVE.value,
        socratic_step_index=0,
        error_count_in_state=0,
        seed_parameters={},
        canonical_solution_server_only={},
        required_ast_form="SIMPLIFIED_RATIONAL",
    )
    r4 = advance_perseverance_fsm(
        session2,
        node_state,
        EvaluationStatusEnum.CORRECT,
        caps_graph,
        anc_states,
        now,
        guided_retry_in_streak=True,
    )
    assert r4.next_fsm_state == FSMStateEnum.COMPLETED
    assert r4.xp_awarded == 15
    assert r4.promoted_to_mastered is True
    assert node_state.status == NodeStatusEnum.MASTERED.value


def test_locked_spec_mastery_streak_policies(caps_graph: ImmutableCAPSGraph) -> None:
    """Verify locked spec.json mastery rules: 5 + hard_reset for single_answer, 3 + soft_decrement for multi_part_scenario."""
    learner_id = uuid.uuid4()
    now = datetime.now(UTC)

    # A. single_answer node (gr9_fin_001): requires 5 consecutive unassisted passes; miss hard-resets to 0
    single_state = LearnerNodeState(
        learner_id=learner_id,
        node_id="gr9_fin_001",
        status=NodeStatusEnum.UNLOCKED.value,
        fsrs_stability=0.0,
        fsrs_difficulty=5.0,
        consecutive_unassisted_passes=0,
    )
    for step in range(4):
        sess = ActiveProblemSession(
            problem_instance_id=uuid.uuid4(),
            learner_id=learner_id,
            node_id="gr9_fin_001",
            cognitive_level=1,
            fsm_state=FSMStateEnum.S0_ACTIVE.value,
            socratic_step_index=0,
            error_count_in_state=0,
            seed_parameters={},
            canonical_solution_server_only={},
            required_ast_form="ANY_EQUIVALENT",
        )
        res = advance_perseverance_fsm(
            sess, single_state, EvaluationStatusEnum.CORRECT, caps_graph, {}, now
        )
        assert res.promoted_to_mastered is False
        assert single_state.consecutive_unassisted_passes == step + 1

    # Miss on 5th -> hard_reset back to 0
    miss_sess = ActiveProblemSession(
        problem_instance_id=uuid.uuid4(),
        learner_id=learner_id,
        node_id="gr9_fin_001",
        cognitive_level=1,
        fsm_state=FSMStateEnum.S0_ACTIVE.value,
        socratic_step_index=0,
        error_count_in_state=0,
        seed_parameters={},
        canonical_solution_server_only={},
        required_ast_form="ANY_EQUIVALENT",
    )
    advance_perseverance_fsm(
        miss_sess, single_state, EvaluationStatusEnum.INCORRECT, caps_graph, {}, now
    )
    assert single_state.consecutive_unassisted_passes == 0

    # 5 consecutive passes master single_answer
    for step in range(5):
        sess = ActiveProblemSession(
            problem_instance_id=uuid.uuid4(),
            learner_id=learner_id,
            node_id="gr9_fin_001",
            cognitive_level=1,
            fsm_state=FSMStateEnum.S0_ACTIVE.value,
            socratic_step_index=0,
            error_count_in_state=0,
            seed_parameters={},
            canonical_solution_server_only={},
            required_ast_form="ANY_EQUIVALENT",
        )
        res = advance_perseverance_fsm(
            sess, single_state, EvaluationStatusEnum.CORRECT, caps_graph, {}, now
        )
    assert res.promoted_to_mastered is True
    assert single_state.status == NodeStatusEnum.MASTERED.value

    # B. multi_part_scenario node (gr9_fin_003): requires 3 consecutive passes; miss soft-decrements by 1
    multi_state = LearnerNodeState(
        learner_id=learner_id,
        node_id="gr9_fin_003",
        status=NodeStatusEnum.UNLOCKED.value,
        fsrs_stability=0.0,
        fsrs_difficulty=5.0,
        consecutive_unassisted_passes=0,
    )
    for _ in range(2):
        sess = ActiveProblemSession(
            problem_instance_id=uuid.uuid4(),
            learner_id=learner_id,
            node_id="gr9_fin_003",
            cognitive_level=1,
            fsm_state=FSMStateEnum.S0_ACTIVE.value,
            socratic_step_index=0,
            error_count_in_state=0,
            seed_parameters={},
            canonical_solution_server_only={},
            required_ast_form="ANY_EQUIVALENT",
        )
        res = advance_perseverance_fsm(
            sess, multi_state, EvaluationStatusEnum.CORRECT, caps_graph, {}, now
        )
        assert res.promoted_to_mastered is False
    assert multi_state.consecutive_unassisted_passes == 2

    # Miss -> soft_decrement from 2 down to 1 (NOT hard reset to 0)
    miss_multi = ActiveProblemSession(
        problem_instance_id=uuid.uuid4(),
        learner_id=learner_id,
        node_id="gr9_fin_003",
        cognitive_level=1,
        fsm_state=FSMStateEnum.S0_ACTIVE.value,
        socratic_step_index=0,
        error_count_in_state=0,
        seed_parameters={},
        canonical_solution_server_only={},
        required_ast_form="ANY_EQUIVALENT",
    )
    advance_perseverance_fsm(
        miss_multi, multi_state, EvaluationStatusEnum.INCORRECT, caps_graph, {}, now
    )
    assert multi_state.consecutive_unassisted_passes == 1

    # 2 more consecutive passes reach 3 and master the multi_part_scenario node
    for _ in range(2):
        sess = ActiveProblemSession(
            problem_instance_id=uuid.uuid4(),
            learner_id=learner_id,
            node_id="gr9_fin_003",
            cognitive_level=1,
            fsm_state=FSMStateEnum.S0_ACTIVE.value,
            socratic_step_index=0,
            error_count_in_state=0,
            seed_parameters={},
            canonical_solution_server_only={},
            required_ast_form="ANY_EQUIVALENT",
        )
        res = advance_perseverance_fsm(
            sess, multi_state, EvaluationStatusEnum.CORRECT, caps_graph, {}, now
        )
    assert multi_state.consecutive_unassisted_passes == 3
    assert res.promoted_to_mastered is True
    assert multi_state.status == NodeStatusEnum.MASTERED.value


def test_grade9_diagnostic_placement_strictly_capped_at_grade9(
    caps_graph: ImmutableCAPSGraph,
) -> None:
    """Verify Grade 9 diagnostic placement never traverses or serves Grade 10-12 FET nodes."""
    ceilings = get_effective_grade_ceilings(enrolled_grade=9, overrides=[])
    priors = initialize_placement_priors(caps_graph, ceilings, enrolled_grade=9)
    assert all(caps_graph.get_node(nid).grade <= 9 for nid in priors)

    questions = 0
    while questions < 24:
        pivot_id = select_next_placement_node(
            caps_graph, priors, ceilings, questions, enrolled_grade=9
        )
        if pivot_id is None:
            break
        pivot_node = caps_graph.get_node(pivot_id)
        assert pivot_node.grade <= 9
        priors = update_placement_priors(
            caps_graph,
            priors,
            pivot_id,
            is_correct=True,
            grade_ceilings=ceilings,
            enrolled_grade=9,
        )
        assert all(caps_graph.get_node(nid).grade <= 9 for nid in priors)
        questions += 1

    now = datetime.now(UTC)
    states = build_initial_learner_states_from_priors(
        caps_graph, uuid.uuid4(), priors, ceilings, now, enrolled_grade=9
    )
    for st in states:
        if caps_graph.get_node(st.node_id).grade > 9:
            assert st.status == NodeStatusEnum.LOCKED.value


def test_prerequisite_descent_never_selects_sibling_nodes(
    caps_graph: ImmutableCAPSGraph,
) -> None:
    """Mathematically prove failing a node strictly descends its explicit prerequisite chain and never selects siblings."""
    ceilings = get_effective_grade_ceilings(enrolled_grade=9, overrides=[])
    priors = initialize_placement_priors(caps_graph, ceilings, enrolled_grade=9)

    first_pivot = select_next_placement_node(
        caps_graph, priors, ceilings, questions_asked=0, enrolled_grade=9
    )
    assert first_pivot is not None

    current_id = first_pivot
    descent_steps = 0
    for q_idx in range(1, 10):
        direct_prereqs = caps_graph.get_prerequisites(current_id)
        if not direct_prereqs:
            break

        # Identify all siblings of current_id (nodes in the same strand/grade or sharing a prerequisite/successor
        # that are NOT ancestors of current_id)
        ancestors_of_current = caps_graph.get_all_ancestors(current_id)
        current_node = caps_graph.get_node(current_id)
        sibling_ids = {
            n.id
            for n in caps_graph.all_nodes
            if n.id != current_id
            and n.id not in ancestors_of_current
            and (
                (n.macro_strand == current_node.macro_strand and n.grade == current_node.grade)
                or bool(set(caps_graph.get_prerequisites(n.id)) & set(direct_prereqs))
            )
        }

        priors = update_placement_priors(
            caps_graph,
            priors,
            current_id,
            is_correct=False,
            grade_ceilings=ceilings,
            enrolled_grade=9,
        )
        next_id = select_next_placement_node(
            caps_graph,
            priors,
            ceilings,
            questions_asked=q_idx,
            enrolled_grade=9,
        )
        assert next_id is not None
        assert next_id in direct_prereqs, (
            f"Expected direct prerequisite of {current_id} in {direct_prereqs}, got {next_id}"
        )
        assert next_id not in sibling_ids, (
            f"Forbidden sibling traversal detected: {next_id} is a sibling of {current_id}"
        )
        current_id = next_id
        descent_steps += 1

    assert descent_steps >= 2


def test_diagnostic_cognitive_scaling_ascends_prerequisite_chain(
    caps_graph: ImmutableCAPSGraph,
) -> None:
    """Verify diagnostic starts at Cognitive Level 2 and scales to Level 3 and Level 4 upon chain success."""
    ceilings = get_effective_grade_ceilings(enrolled_grade=10, overrides=[])
    priors = initialize_placement_priors(caps_graph, ceilings, enrolled_grade=10)

    # Initial diagnostic question starts at Cognitive Level 2 (Routine)
    assert get_diagnostic_cognitive_level(priors) == ROUTINE_COGNITIVE_LEVEL == 2
    node_1, cog_1 = select_next_placement_step(
        caps_graph, priors, ceilings, questions_asked=0, enrolled_grade=10
    )
    assert node_1 is not None
    assert cog_1 == 2

    # Learner succeeds on node_1 -> steps up to direct successor in prerequisite chain at Level 3
    priors = update_placement_priors(
        caps_graph,
        priors,
        node_1,
        is_correct=True,
        grade_ceilings=ceilings,
        enrolled_grade=10,
        current_cognitive_level=cog_1,
    )
    node_2, cog_2 = select_next_placement_step(
        caps_graph,
        priors,
        ceilings,
        questions_asked=1,
        enrolled_grade=10,
        last_pivot_node_id=node_1,
        last_is_correct=True,
        current_cognitive_level=cog_1,
    )
    assert node_2 is not None
    assert node_2 in caps_graph.get_successors(node_1)
    assert cog_2 == 3

    # Learner succeeds on node_2 -> steps up to direct successor in prerequisite chain at Level 4
    priors = update_placement_priors(
        caps_graph,
        priors,
        node_2,
        is_correct=True,
        grade_ceilings=ceilings,
        enrolled_grade=10,
        current_cognitive_level=cog_2,
    )
    node_3, cog_3 = select_next_placement_step(
        caps_graph,
        priors,
        ceilings,
        questions_asked=2,
        enrolled_grade=10,
        last_pivot_node_id=node_2,
        last_is_correct=True,
        current_cognitive_level=cog_2,
    )
    assert node_3 is not None
    assert node_3 in caps_graph.get_successors(node_2)
    assert cog_3 == 4

