"""Productive Perseverance Finite State Machine (S0..S5), mastery promotion, and XP calculator."""

from collections.abc import Iterable
from dataclasses import dataclass
from datetime import datetime

from app.adaptive.fsrs_fire import (
    apply_explicit_fsrs_review,
    compute_retrievability,
    propagate_fire_implicit_credit,
)
from app.curriculum.graph import ImmutableCAPSGraph
from app.db.models import (
    ActiveProblemSession,
    EvaluationStatusEnum,
    FSMStateEnum,
    LearnerNodeState,
    NodeStatusEnum,
)
from app.generators.spec_engine import (
    has_node_spec,
    load_curriculum_graph,
    load_node_spec,
    validate_locked_mastery_rules,
)

XP_S0_UNASSISTED_PASS: int = 15
XP_SCAFFOLDED_OR_L1_PASS: int = 5
XP_S3_TRANSFER_PASS: int = 10
XP_PENALTY_OR_INTERCEPT: int = 0

# Legacy stage mastery defaults for pre-spec.json nodes:
KP_MASTERY_STREAK: int = 3
KP_MASTERY_STREAK_AFTER_RETRY: int = 2


@dataclass(frozen=True, slots=True)
class MasteryPolicy:
    """Locked mastery streak & reset policy derived from a node's spec.json."""

    working_mode: str
    mastery_streak_required: int
    streak_reset_policy: str  # "hard_reset" | "soft_decrement"
    review_reps_required: int = 2

    def __post_init__(self) -> None:
        validate_locked_mastery_rules(
            working_mode=self.working_mode,
            mastery_streak_required=self.mastery_streak_required,
            streak_reset_policy=self.streak_reset_policy,
        )

    @property
    def streak_required(self) -> int:
        """Alias for ``mastery_streak_required``."""
        return self.mastery_streak_required

    def apply_miss(self, current_streak: int) -> int:
        """Apply locked reset policy on an incorrect or assisted attempt."""
        if self.streak_reset_policy == "soft_decrement":
            return max(0, int(current_streak) - 1)
        return 0


def get_mastery_policy_for_node(node_id: str) -> MasteryPolicy | None:
    """Resolve and validate the locked MasteryPolicy from spec.json / curriculum_graph.json.

    Returns ``None`` for legacy nodes that do not have a Wave 1+ spec.json blueprint.
    """
    if has_node_spec(node_id):
        spec = load_node_spec(node_id)
        return MasteryPolicy(
            working_mode=str(spec["working_mode"]),
            mastery_streak_required=int(spec["mastery_streak_required"]),
            streak_reset_policy=str(spec["streak_reset_policy"]),
            review_reps_required=int(spec.get("review_reps_required", 2)),
        )
    graph_node = load_curriculum_graph().get("nodes", {}).get(node_id)
    if graph_node:
        return MasteryPolicy(
            working_mode=str(graph_node["working_mode"]),
            mastery_streak_required=int(graph_node["mastery_streak_required"]),
            streak_reset_policy=str(graph_node["streak_reset_policy"]),
            review_reps_required=int(graph_node.get("review_reps_required", 2)),
        )
    return None


@dataclass(frozen=True, slots=True)
class FSMTransitionResult:
    """Outcome of a single Productive Perseverance FSM transition."""

    next_fsm_state: FSMStateEnum
    xp_awarded: int
    fsrs_rating: int | None
    socratic_step_index: int
    spawn_sibling_transfer: bool = False
    spawn_remediation_rep: bool = False
    spawn_fresh_rep: bool = False
    promoted_to_mastered: bool = False


@dataclass(frozen=True, slots=True)
class KpMasteryState:
    """Consecutive-unassisted streak for one knowledge point (stage) of a node."""

    streak: int
    required: int
    guided_retry: bool
    mastered: bool


def compute_kp_mastery_state(
    events: Iterable[tuple[str, str] | tuple[str, str, object | None]],
    mastery_policy: MasteryPolicy | None = None,
) -> KpMasteryState:
    """Fold chronological ``(evaluation_status, fsm_state_after[, problem_instance_id])`` events.

    When ``mastery_policy`` is provided (all spec.json nodes), enforces the locked rules:
    - ``single_answer`` / ``guided_steps``: 5 consecutive with ``hard_reset`` (streak -> 0).
    - ``multi_part_scenario``: 3 consecutive with ``soft_decrement`` (streak -> max(0, streak - 1)).

    Events sharing a non-null ``problem_instance_id`` are collapsed so a single problem
    can neither increment the streak more than once nor apply ``apply_miss`` more than once.
    Legacy rows with ``problem_instance_id is None`` (or 2-tuples) retain direct folding.
    FORMAT_INTERCEPT events are ignored. Once mastered, a stage stays mastered.
    """
    streak = 0
    guided = False
    credited_problems: set[object] = set()
    missed_problems: set[object] = set()

    for item in events:
        if len(item) == 3:
            status, state_after, prob_id = item
        else:
            status, state_after = item
            prob_id = None

        if status == EvaluationStatusEnum.FORMAT_INTERCEPT.value:
            continue

        is_unassisted_pass = (
            status == EvaluationStatusEnum.CORRECT.value
            and state_after == FSMStateEnum.COMPLETED.value
        )
        if is_unassisted_pass:
            if prob_id is not None:
                if prob_id in credited_problems or prob_id in missed_problems:
                    continue
                credited_problems.add(prob_id)
            streak += 1
        else:
            if prob_id is not None:
                if prob_id in missed_problems:
                    continue
                missed_problems.add(prob_id)
            if mastery_policy is not None:
                streak = mastery_policy.apply_miss(streak)
            else:
                streak = 0
            guided = True

        if mastery_policy is not None:
            required = mastery_policy.mastery_streak_required
        else:
            required = KP_MASTERY_STREAK_AFTER_RETRY if guided else KP_MASTERY_STREAK
        if streak >= required:
            return KpMasteryState(streak, required, guided, True)

    if mastery_policy is not None:
        required = mastery_policy.mastery_streak_required
    else:
        required = KP_MASTERY_STREAK_AFTER_RETRY if guided else KP_MASTERY_STREAK
    return KpMasteryState(streak, required, guided, False)


def _select_weakest_prerequisite(
    node_id: str,
    graph: ImmutableCAPSGraph,
    prerequisite_states: dict[str, LearnerNodeState],
    now: datetime,
) -> str | None:
    prereq_ids = graph.get_prerequisites(node_id)
    if not prereq_ids:
        return None

    best_prereq: str | None = None
    lowest_r: float = 2.0

    for pid in prereq_ids:
        st = prerequisite_states.get(pid)
        if st is None or st.last_reviewed_at is None or st.fsrs_stability <= 0.0:
            r_val = 0.0
        else:
            elapsed = max(0.0, (now - st.last_reviewed_at).total_seconds() / 86400.0)
            r_val = compute_retrievability(st.fsrs_stability, elapsed)
        if r_val < lowest_r:
            lowest_r = r_val
            best_prereq = pid

    return best_prereq


def _remediation_result(
    session: ActiveProblemSession,
    node_state: LearnerNodeState,
    review_time: datetime,
) -> FSMTransitionResult:
    """Two failed attempts: record FSRS rating=1 lapse and spawn a fresh remediation rep at the same KP."""
    apply_explicit_fsrs_review(node_state, rating=1, review_time=review_time)
    session.fsm_state = FSMStateEnum.S4_DOWNGRADE_L1.value
    session.error_count_in_state = 0
    return FSMTransitionResult(
        next_fsm_state=FSMStateEnum.S4_DOWNGRADE_L1,
        xp_awarded=XP_PENALTY_OR_INTERCEPT,
        fsrs_rating=1,
        socratic_step_index=session.socratic_step_index,
        spawn_remediation_rep=True,
    )


def advance_perseverance_fsm(
    session: ActiveProblemSession,
    node_state: LearnerNodeState,
    eval_status: EvaluationStatusEnum,
    graph: ImmutableCAPSGraph,
    ancestor_states: dict[str, LearnerNodeState],
    review_time: datetime,
    total_socratic_steps: int = 2,
    guided_retry_in_streak: bool = False,
    mastery_policy: MasteryPolicy | None = None,
    allow_guided_correction: bool = False,
    is_slip_retry: bool = False,
    offer_slip_retry: bool = False,
) -> FSMTransitionResult:
    """Execute the deterministic Productive Perseverance state machine transition."""
    current_state = FSMStateEnum(session.fsm_state)
    effective_policy = (
        mastery_policy
        if mastery_policy is not None
        else get_mastery_policy_for_node(session.node_id)
    )

    def _required_streak(*, after_retry: bool = False) -> int:
        if effective_policy is not None:
            return effective_policy.mastery_streak_required
        if after_retry or guided_retry_in_streak:
            return KP_MASTERY_STREAK_AFTER_RETRY
        return KP_MASTERY_STREAK

    def _apply_streak_miss(*, repeat_in_same_problem: bool = False) -> None:
        if effective_policy is not None:
            if repeat_in_same_problem and effective_policy.streak_reset_policy == "soft_decrement":
                return
            node_state.consecutive_unassisted_passes = effective_policy.apply_miss(
                node_state.consecutive_unassisted_passes or 0
            )
        else:
            node_state.consecutive_unassisted_passes = 0

    # Row 1: Any State + FORMAT_INTERCEPT -> Unchanged, 0 penalty
    if eval_status == EvaluationStatusEnum.FORMAT_INTERCEPT:
        return FSMTransitionResult(
            next_fsm_state=current_state,
            xp_awarded=XP_PENALTY_OR_INTERCEPT,
            fsrs_rating=None,
            socratic_step_index=session.socratic_step_index,
        )

    is_correct = eval_status == EvaluationStatusEnum.CORRECT

    # Policy 1: Capped 1-slip retry (valid from the Attempt-1 fork in S0/S3/S4 or legacy S1)
    if is_slip_retry and current_state in {
        FSMStateEnum.S0_ACTIVE,
        FSMStateEnum.S1_SOCRATIC_RETRY,
        FSMStateEnum.S3_TRANSFER_PROBLEM,
        FSMStateEnum.S4_DOWNGRADE_L1,
    }:
        _apply_streak_miss(repeat_in_same_problem=True)
        session.slip_retry_available = False
        session.used_slip_retry = True
        if node_state.status in {
            NodeStatusEnum.UNLOCKED.value,
            NodeStatusEnum.LOCKED.value,
        }:
            node_state.status = NodeStatusEnum.IN_PROGRESS.value
        if is_correct:
            # Quick typing-slip recovery: complete cleanly without step-by-step form
            # and record FSRS rating=2 while keeping unassisted streak integrity intact.
            apply_explicit_fsrs_review(node_state, rating=2, review_time=review_time)
            session.fsm_state = FSMStateEnum.COMPLETED.value
            session.error_count_in_state = 0
            return FSMTransitionResult(
                next_fsm_state=FSMStateEnum.COMPLETED,
                xp_awarded=XP_S3_TRANSFER_PASS,
                fsrs_rating=2,
                socratic_step_index=0,
            )
        # Slip retry also wrong: strictly capped at 1 slip -> transition immediately
        # into S1_SOCRATIC_RETRY (step-by-step working flow) with no hint escalation.
        session.fsm_state = FSMStateEnum.S1_SOCRATIC_RETRY.value
        session.error_count_in_state = 1
        session.socratic_step_index = 0
        return FSMTransitionResult(
            next_fsm_state=FSMStateEnum.S1_SOCRATIC_RETRY,
            xp_awarded=XP_PENALTY_OR_INTERCEPT,
            fsrs_rating=None,
            socratic_step_index=0,
        )

    # State S0_ACTIVE
    if current_state == FSMStateEnum.S0_ACTIVE:
        if (session.error_count_in_state or 0) > 0:
            # Learner already missed Attempt 1 (fork active) and submitted a Path-A retry
            # directly without is_slip_retry=True -> evaluate using S1_SOCRATIC_RETRY rules.
            session.slip_retry_available = False
            _apply_streak_miss(repeat_in_same_problem=True)
            if is_correct:
                apply_explicit_fsrs_review(node_state, rating=2, review_time=review_time)
                session.fsm_state = FSMStateEnum.S3_TRANSFER_PROBLEM.value
                session.error_count_in_state = 0
                return FSMTransitionResult(
                    next_fsm_state=FSMStateEnum.S3_TRANSFER_PROBLEM,
                    xp_awarded=XP_SCAFFOLDED_OR_L1_PASS,
                    fsrs_rating=2,
                    socratic_step_index=session.socratic_step_index,
                    spawn_sibling_transfer=True,
                )
            if allow_guided_correction:
                session.fsm_state = FSMStateEnum.S2_SOCRATIC_GUIDED.value
                session.error_count_in_state = 1
                session.socratic_step_index = 0
                return FSMTransitionResult(
                    next_fsm_state=FSMStateEnum.S2_SOCRATIC_GUIDED,
                    xp_awarded=XP_PENALTY_OR_INTERCEPT,
                    fsrs_rating=None,
                    socratic_step_index=0,
                    spawn_remediation_rep=False,
                )
            return _remediation_result(session, node_state, review_time)

        if is_correct:
            node_state.consecutive_unassisted_passes = (
                node_state.consecutive_unassisted_passes or 0
            ) + 1
            apply_explicit_fsrs_review(node_state, rating=3, review_time=review_time)
            propagate_fire_implicit_credit(
                graph=graph,
                target_node_id=session.node_id,
                ancestor_states=ancestor_states,
                review_time=review_time,
            )
            promoted = node_state.consecutive_unassisted_passes >= _required_streak()
            node_state.status = (
                NodeStatusEnum.MASTERED.value
                if promoted
                else NodeStatusEnum.IN_PROGRESS.value
            )
            session.fsm_state = FSMStateEnum.COMPLETED.value
            return FSMTransitionResult(
                next_fsm_state=FSMStateEnum.COMPLETED,
                xp_awarded=XP_S0_UNASSISTED_PASS,
                fsrs_rating=3,
                socratic_step_index=session.socratic_step_index,
                promoted_to_mastered=promoted,
            )

        # Incorrect on S0_ACTIVE Attempt 1: apply locked reset policy (hard_reset or soft_decrement)
        _apply_streak_miss(repeat_in_same_problem=False)
        session.error_count_in_state = 1
        session.socratic_step_index = 0
        if node_state.status in {NodeStatusEnum.UNLOCKED.value, NodeStatusEnum.LOCKED.value}:
            node_state.status = NodeStatusEnum.IN_PROGRESS.value
        if offer_slip_retry:
            # Typed wrong Attempt 1: keep session in S0_ACTIVE (1-slip retry fork) and do NOT
            # transition straight into S1_SOCRATIC_RETRY until slip fails or learner picks Path A.
            session.fsm_state = FSMStateEnum.S0_ACTIVE.value
            session.slip_retry_available = True
            session.used_slip_retry = False
            return FSMTransitionResult(
                next_fsm_state=FSMStateEnum.S0_ACTIVE,
                xp_awarded=XP_PENALTY_OR_INTERCEPT,
                fsrs_rating=None,
                socratic_step_index=0,
            )
        session.fsm_state = FSMStateEnum.S1_SOCRATIC_RETRY.value
        session.slip_retry_available = False
        return FSMTransitionResult(
            next_fsm_state=FSMStateEnum.S1_SOCRATIC_RETRY,
            xp_awarded=XP_PENALTY_OR_INTERCEPT,
            fsrs_rating=None,
            socratic_step_index=0,
        )

    # State S1_SOCRATIC_RETRY (entered via Path A retry-choice, failed 1-slip retry, or MCQ miss)
    if current_state == FSMStateEnum.S1_SOCRATIC_RETRY:
        _apply_streak_miss(repeat_in_same_problem=True)
        session.slip_retry_available = False
        if is_correct:
            # Assisted pass: never counts toward the streak; a fresh transfer rep follows.
            apply_explicit_fsrs_review(node_state, rating=2, review_time=review_time)
            session.fsm_state = FSMStateEnum.S3_TRANSFER_PROBLEM.value
            session.error_count_in_state = 0
            return FSMTransitionResult(
                next_fsm_state=FSMStateEnum.S3_TRANSFER_PROBLEM,
                xp_awarded=XP_SCAFFOLDED_OR_L1_PASS,
                fsrs_rating=2,
                socratic_step_index=session.socratic_step_index,
                spawn_sibling_transfer=True,
            )

        if allow_guided_correction:
            # Per-line diagnostic or step-working prompt: grant one guided correction
            # attempt on the same problem before lapsing to S4_DOWNGRADE_L1.
            # Keep socratic_step_index = 0 (Hint 1 anti-spoiler) so Step 2 is never spoiled.
            session.fsm_state = FSMStateEnum.S2_SOCRATIC_GUIDED.value
            session.error_count_in_state = 1
            session.socratic_step_index = 0
            return FSMTransitionResult(
                next_fsm_state=FSMStateEnum.S2_SOCRATIC_GUIDED,
                xp_awarded=XP_PENALTY_OR_INTERCEPT,
                fsrs_rating=None,
                socratic_step_index=0,
                spawn_remediation_rep=False,
            )

        # Two failed attempts -> automatic fresh remediation rep at the same KP.
        return _remediation_result(session, node_state, review_time)

    # State S2_SOCRATIC_GUIDED (entered via verified Socratic sub-step or guided correction)
    if current_state == FSMStateEnum.S2_SOCRATIC_GUIDED:
        _apply_streak_miss(repeat_in_same_problem=True)
        session.slip_retry_available = False
        if is_correct:
            # Full valid answer passed the grader (intermediate sub-steps return early on
            # practice.py's sub_step_verified path) -> transition directly to S3_TRANSFER_PROBLEM.
            apply_explicit_fsrs_review(node_state, rating=2, review_time=review_time)
            session.fsm_state = FSMStateEnum.S3_TRANSFER_PROBLEM.value
            session.error_count_in_state = 0
            return FSMTransitionResult(
                next_fsm_state=FSMStateEnum.S3_TRANSFER_PROBLEM,
                xp_awarded=XP_SCAFFOLDED_OR_L1_PASS,
                fsrs_rating=2,
                socratic_step_index=session.socratic_step_index,
                spawn_sibling_transfer=True,
            )

        session.error_count_in_state = (session.error_count_in_state or 0) + 1
        if session.error_count_in_state >= 2:
            return _remediation_result(session, node_state, review_time)
        return FSMTransitionResult(
            next_fsm_state=FSMStateEnum.S2_SOCRATIC_GUIDED,
            xp_awarded=XP_PENALTY_OR_INTERCEPT,
            fsrs_rating=None,
            socratic_step_index=session.socratic_step_index,
        )

    # State S3_TRANSFER_PROBLEM (first rep after a guided retry)
    if current_state == FSMStateEnum.S3_TRANSFER_PROBLEM:
        if (session.error_count_in_state or 0) > 0:
            session.slip_retry_available = False
            _apply_streak_miss(repeat_in_same_problem=True)
            if is_correct:
                apply_explicit_fsrs_review(node_state, rating=2, review_time=review_time)
                session.fsm_state = FSMStateEnum.S3_TRANSFER_PROBLEM.value
                session.error_count_in_state = 0
                return FSMTransitionResult(
                    next_fsm_state=FSMStateEnum.S3_TRANSFER_PROBLEM,
                    xp_awarded=XP_SCAFFOLDED_OR_L1_PASS,
                    fsrs_rating=2,
                    socratic_step_index=session.socratic_step_index,
                    spawn_sibling_transfer=True,
                )
            if allow_guided_correction:
                session.fsm_state = FSMStateEnum.S2_SOCRATIC_GUIDED.value
                session.error_count_in_state = 1
                session.socratic_step_index = 0
                return FSMTransitionResult(
                    next_fsm_state=FSMStateEnum.S2_SOCRATIC_GUIDED,
                    xp_awarded=XP_PENALTY_OR_INTERCEPT,
                    fsrs_rating=None,
                    socratic_step_index=0,
                    spawn_remediation_rep=False,
                )
            return _remediation_result(session, node_state, review_time)

        if is_correct:
            node_state.consecutive_unassisted_passes = (
                node_state.consecutive_unassisted_passes or 0
            ) + 1
            apply_explicit_fsrs_review(node_state, rating=3, review_time=review_time)
            propagate_fire_implicit_credit(
                graph=graph,
                target_node_id=session.node_id,
                ancestor_states=ancestor_states,
                review_time=review_time,
            )
            promoted = node_state.consecutive_unassisted_passes >= _required_streak(
                after_retry=True
            )
            node_state.status = (
                NodeStatusEnum.MASTERED.value
                if promoted
                else NodeStatusEnum.IN_PROGRESS.value
            )
            session.fsm_state = FSMStateEnum.COMPLETED.value
            return FSMTransitionResult(
                next_fsm_state=FSMStateEnum.COMPLETED,
                xp_awarded=XP_S3_TRANSFER_PASS,
                fsrs_rating=3,
                socratic_step_index=session.socratic_step_index,
                promoted_to_mastered=promoted,
            )

        _apply_streak_miss(repeat_in_same_problem=False)
        if offer_slip_retry:
            # Typed wrong Attempt 1 on a fresh transfer rep: offer the spoiler-free 1-slip
            # retry fork instead of immediately locking and revealing the worked solution.
            session.fsm_state = FSMStateEnum.S3_TRANSFER_PROBLEM.value
            session.error_count_in_state = 1
            session.socratic_step_index = 0
            session.slip_retry_available = True
            session.used_slip_retry = False
            return FSMTransitionResult(
                next_fsm_state=FSMStateEnum.S3_TRANSFER_PROBLEM,
                xp_awarded=XP_PENALTY_OR_INTERCEPT,
                fsrs_rating=None,
                socratic_step_index=0,
            )
        session.slip_retry_available = False
        return _remediation_result(session, node_state, review_time)

    # State S4_DOWNGRADE_L1 (name kept for DB compatibility): automatic same-KP remediation rep
    if current_state == FSMStateEnum.S4_DOWNGRADE_L1:
        _apply_streak_miss(repeat_in_same_problem=True)
        if (session.error_count_in_state or 0) > 0:
            session.slip_retry_available = False
            if is_correct:
                session.fsm_state = FSMStateEnum.S0_ACTIVE.value
                session.error_count_in_state = 0
                return FSMTransitionResult(
                    next_fsm_state=FSMStateEnum.S0_ACTIVE,
                    xp_awarded=XP_SCAFFOLDED_OR_L1_PASS,
                    fsrs_rating=None,
                    socratic_step_index=0,
                    spawn_fresh_rep=True,
                )
            if allow_guided_correction:
                session.fsm_state = FSMStateEnum.S2_SOCRATIC_GUIDED.value
                session.error_count_in_state = 1
                session.socratic_step_index = 0
                return FSMTransitionResult(
                    next_fsm_state=FSMStateEnum.S2_SOCRATIC_GUIDED,
                    xp_awarded=XP_PENALTY_OR_INTERCEPT,
                    fsrs_rating=None,
                    socratic_step_index=0,
                    spawn_remediation_rep=False,
                )
            return _remediation_result(session, node_state, review_time)

        if is_correct:
            # Assisted pass: no streak credit; serve another fresh rep at the same KP.
            session.fsm_state = FSMStateEnum.S0_ACTIVE.value
            session.error_count_in_state = 0
            session.slip_retry_available = False
            return FSMTransitionResult(
                next_fsm_state=FSMStateEnum.S0_ACTIVE,
                xp_awarded=XP_SCAFFOLDED_OR_L1_PASS,
                fsrs_rating=None,
                socratic_step_index=0,
                spawn_fresh_rep=True,
            )

        # Missed Attempt 1 on remediation rep (Foundational Builder): offer spoiler-free
        # 1-slip retry fork on typed questions instead of locking or spoiling.
        session.error_count_in_state = 1
        session.socratic_step_index = 0
        if offer_slip_retry:
            session.fsm_state = FSMStateEnum.S4_DOWNGRADE_L1.value
            session.slip_retry_available = True
            session.used_slip_retry = False
            return FSMTransitionResult(
                next_fsm_state=FSMStateEnum.S4_DOWNGRADE_L1,
                xp_awarded=XP_PENALTY_OR_INTERCEPT,
                fsrs_rating=None,
                socratic_step_index=0,
            )
        session.fsm_state = FSMStateEnum.S1_SOCRATIC_RETRY.value
        session.slip_retry_available = False
        return FSMTransitionResult(
            next_fsm_state=FSMStateEnum.S1_SOCRATIC_RETRY,
            xp_awarded=XP_PENALTY_OR_INTERCEPT,
            fsrs_rating=None,
            socratic_step_index=0,
        )


    return FSMTransitionResult(
        next_fsm_state=current_state,
        xp_awarded=0,
        fsrs_rating=None,
        socratic_step_index=session.socratic_step_index,
    )
