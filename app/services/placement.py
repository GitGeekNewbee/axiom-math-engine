"""Rigorous Adaptive Diagnostic Placement Engine with Strict Prerequisite Descent and Cognitive Scaling."""

import uuid
from datetime import datetime, timedelta

from app.config import get_settings
from app.curriculum.graph import ImmutableCAPSGraph
from app.db.models import LearnerNodeState, MacroStrandEnum, NodeStatusEnum

ROUTINE_COGNITIVE_LEVEL: int = 2
MAX_DIAGNOSTIC_COGNITIVE_LEVEL: int = 4


class PlacementPriorsDict(dict[str, float]):
    """Dictionary of node_id -> mastery prior that also tracks active DAG chain state."""

    def __init__(
        self,
        mapping: dict[str, float] | None = None,
        *,
        last_pivot_node_id: str | None = None,
        last_is_correct: bool | None = None,
        cognitive_level: int = ROUTINE_COGNITIVE_LEVEL,
        consecutive_successes: int = 0,
    ) -> None:
        super().__init__(mapping or {})
        self.last_pivot_node_id: str | None = last_pivot_node_id
        self.last_is_correct: bool | None = last_is_correct
        self.cognitive_level: int = cognitive_level
        self.consecutive_successes: int = consecutive_successes


def _resolve_strand_ceiling(
    strand: MacroStrandEnum,
    grade_ceilings: dict[MacroStrandEnum, int],
    enrolled_grade: int | None = None,
) -> int:
    """Resolve the strict upper grade bound for a strand during diagnostic placement."""
    default_ceiling = (
        enrolled_grade
        if enrolled_grade is not None
        else min(grade_ceilings.values(), default=12)
    )
    ceiling = int(grade_ceilings.get(strand, default_ceiling))
    if enrolled_grade is not None:
        ceiling = min(ceiling, int(enrolled_grade))
    return ceiling


def _extract_traversal_history(
    node_priors: dict[str, float],
) -> list[tuple[int, str, bool]]:
    """Recover ordered (step_idx, node_id, is_correct) history encoded in node_priors."""
    history: list[tuple[int, str, bool]] = []
    for nid, prob in node_priors.items():
        if 0.0 < prob < 0.045:
            step_idx = int(round((0.04 - prob) * 1000))
            if step_idx >= 1:
                history.append((step_idx, nid, False))
        elif 0.955 < prob < 1.0:
            step_idx = int(round((prob - 0.96) * 1000))
            if step_idx >= 1:
                history.append((step_idx, nid, True))
    history.sort(key=lambda item: (item[0], item[1]))
    return history


def initialize_placement_priors(
    graph: ImmutableCAPSGraph,
    grade_ceilings: dict[MacroStrandEnum, int],
    enrolled_grade: int | None = None,
) -> PlacementPriorsDict:
    """Initialize mastery probability P(v) = 0.5 for all nodes within each strand's grade ceiling."""
    priors: dict[str, float] = {}
    for strand in MacroStrandEnum:
        ceiling = _resolve_strand_ceiling(strand, grade_ceilings, enrolled_grade)
        for node_id in graph.get_strand_subgraph_nodes(strand, ceiling):
            if graph.get_node(node_id).grade <= ceiling:
                priors[node_id] = 0.5
    return PlacementPriorsDict(
        priors,
        last_pivot_node_id=None,
        last_is_correct=None,
        cognitive_level=ROUTINE_COGNITIVE_LEVEL,
        consecutive_successes=0,
    )


def get_diagnostic_cognitive_level(
    node_priors: dict[str, float],
    *,
    last_is_correct: bool | None = None,
    current_cognitive_level: int | None = None,
    ContinuingChain: bool = True,
) -> int:
    """Compute the cognitive level (starting at Level 2, scaling to 3 and 4 on chain success)."""
    if not ContinuingChain:
        return ROUTINE_COGNITIVE_LEVEL

    if last_is_correct is not None and current_cognitive_level is not None:
        if last_is_correct:
            return min(
                MAX_DIAGNOSTIC_COGNITIVE_LEVEL,
                max(ROUTINE_COGNITIVE_LEVEL + 1, int(current_cognitive_level) + 1),
            )
        return ROUTINE_COGNITIVE_LEVEL

    if isinstance(node_priors, PlacementPriorsDict) and last_is_correct is None:
        return int(node_priors.cognitive_level)

    history = _extract_traversal_history(node_priors)
    if not history:
        return ROUTINE_COGNITIVE_LEVEL

    level = ROUTINE_COGNITIVE_LEVEL
    for _, _, passed in history:
        if passed:
            level = min(MAX_DIAGNOSTIC_COGNITIVE_LEVEL, level + 1)
        else:
            level = ROUTINE_COGNITIVE_LEVEL
    return level


def _select_direct_prerequisite_descent(
    graph: ImmutableCAPSGraph,
    failed_node_id: str,
    node_priors: dict[str, float],
    grade_ceilings: dict[MacroStrandEnum, int],
    enrolled_grade: int | None,
    low: float,
    high: float,
    visited_pivots: set[str],
) -> str | None:
    """Step down directly to an explicitly mapped prerequisite node of failed_node_id."""
    if not graph.has_node(failed_node_id):
        return None

    failed_node = graph.get_node(failed_node_id)
    direct_prereqs = graph.get_prerequisites(failed_node_id)

    eligible_direct: list[str] = []
    for pid in direct_prereqs:
        if pid in visited_pivots or not graph.has_node(pid):
            continue
        p_node = graph.get_node(pid)
        p_ceiling = _resolve_strand_ceiling(
            p_node.macro_strand, grade_ceilings, enrolled_grade
        )
        if p_node.grade <= p_ceiling and low < node_priors.get(pid, 0.5) < high:
            eligible_direct.append(pid)

    if eligible_direct:
        def _rank_prereq(pid: str) -> tuple[int, int, int, int, str]:
            p_node = graph.get_node(pid)
            p_prereqs = graph.get_prerequisites(pid)
            has_uncertain_child_prereq = any(
                low < node_priors.get(pp, 0.5) < high for pp in p_prereqs
            )
            same_strand = p_node.macro_strand == failed_node.macro_strand
            uncertain_anc_count = sum(
                1
                for aid in graph.get_all_ancestors(pid)
                if low < node_priors.get(aid, 0.5) < high
            )
            return (
                -int(same_strand),
                -int(has_uncertain_child_prereq),
                -int(len(p_prereqs) > 0),
                -p_node.grade,
                pid if uncertain_anc_count >= 0 else pid,
            )

        eligible_direct.sort(key=_rank_prereq)
        return eligible_direct[0]

    return None


def _select_direct_successor_ascent(
    graph: ImmutableCAPSGraph,
    passed_node_id: str,
    node_priors: dict[str, float],
    grade_ceilings: dict[MacroStrandEnum, int],
    enrolled_grade: int | None,
    low: float,
    high: float,
    visited_pivots: set[str],
) -> str | None:
    """Step up the prerequisite chain to a direct successor of passed_node_id if no successor was failed."""
    if not graph.has_node(passed_node_id):
        return None

    passed_node = graph.get_node(passed_node_id)
    direct_successors = graph.get_successors(passed_node_id)

    # If any direct successor of passed_node_id was already failed, the mastery boundary
    # on this chain (passed_node -> failed_successor) has been pinned; do not traverse sideways
    # to a sibling successor of passed_node_id.
    if any(node_priors.get(sid, 0.5) <= low for sid in direct_successors):
        return None

    eligible_successors: list[str] = []
    for sid in direct_successors:
        if sid in visited_pivots or not graph.has_node(sid):
            continue
        s_node = graph.get_node(sid)
        s_ceiling = _resolve_strand_ceiling(
            s_node.macro_strand, grade_ceilings, enrolled_grade
        )
        if s_node.grade <= s_ceiling and low < node_priors.get(sid, 0.5) < high:
            eligible_successors.append(sid)

    if eligible_successors:
        def _rank_successor(sid: str) -> tuple[int, int, int, int, str]:
            s_node = graph.get_node(sid)
            s_ceiling = _resolve_strand_ceiling(
                s_node.macro_strand, grade_ceilings, enrolled_grade
            )
            s_succs = graph.get_successors(sid)
            has_uncertain_next_succ = any(
                graph.get_node(ss).grade <= s_ceiling
                and low < node_priors.get(ss, 0.5) < high
                for ss in s_succs
            )
            same_strand = s_node.macro_strand == passed_node.macro_strand
            uncertain_desc_count = sum(
                1
                for did in graph.get_all_descendants(sid)
                if graph.get_node(did).grade <= s_ceiling
                and low < node_priors.get(did, 0.5) < high
            )
            return (
                -int(same_strand),
                -int(has_uncertain_next_succ),
                s_node.grade,
                -uncertain_desc_count,
                sid,
            )

        eligible_successors.sort(key=_rank_successor)
        return eligible_successors[0]

    return None


def _select_initial_strand_chain_pivot(
    graph: ImmutableCAPSGraph,
    strand_uncertain: set[str],
    target_ceiling: int,
    node_priors: dict[str, float],
    low: float,
    high: float,
    visited_pivots: set[str],
) -> str | None:
    """Select an initial pivot node for an undiagnosed strand that sits inside a multi-hop chain."""
    best_node: str | None = None
    best_score: tuple[int, int, int, int, int, str] | None = None

    for candidate_id in sorted(strand_uncertain):
        if candidate_id in visited_pivots:
            continue
        c_node = graph.get_node(candidate_id)
        if c_node.grade > target_ceiling:
            continue

        direct_prereqs = [
            pid
            for pid in graph.get_prerequisites(candidate_id)
            if graph.get_node(pid).grade <= target_ceiling
            and low < node_priors.get(pid, 0.5) < high
        ]
        direct_succs = [
            sid
            for sid in graph.get_successors(candidate_id)
            if graph.get_node(sid).grade <= target_ceiling
            and low < node_priors.get(sid, 0.5) < high
        ]

        has_direct_prereq = len(direct_prereqs) > 0
        has_one_step_chain = has_direct_prereq and len(direct_succs) > 0
        has_two_step_chain = (
            any(
                any(
                    low < node_priors.get(pp, 0.5) < high
                    for pp in graph.get_prerequisites(pid)
                )
                for pid in direct_prereqs
            )
            and any(
                any(
                    graph.get_node(ss).grade <= target_ceiling
                    and low < node_priors.get(ss, 0.5) < high
                    for ss in graph.get_successors(sid)
                )
                for sid in direct_succs
            )
        )

        anc_count = len(
            {
                aid
                for aid in (graph.get_all_ancestors(candidate_id) & strand_uncertain)
                if graph.get_node(aid).grade <= target_ceiling
            }
        )
        desc_count = len(
            {
                did
                for did in (graph.get_all_descendants(candidate_id) & strand_uncertain)
                if graph.get_node(did).grade <= target_ceiling
            }
        )
        imbalance = abs(anc_count - desc_count)
        coverage_neg = -(anc_count + desc_count)

        score = (
            -int(has_two_step_chain),
            -int(has_one_step_chain),
            -int(has_direct_prereq),
            imbalance,
            coverage_neg,
            candidate_id,
        )
        if best_score is None or score < best_score:
            best_score = score
            best_node = candidate_id

    return best_node


def select_next_placement_node(
    graph: ImmutableCAPSGraph,
    node_priors: dict[str, float],
    grade_ceilings: dict[MacroStrandEnum, int],
    questions_asked: int,
    enrolled_grade: int | None = None,
    last_pivot_node_id: str | None = None,
    last_is_correct: bool | None = None,
) -> str | None:
    """Select the next diagnostic node via Strict Prerequisite Descent (on fail) or Chain Ascent (on pass)."""
    settings = get_settings()
    if questions_asked >= settings.placement_max_questions:
        return None

    low = settings.placement_certainty_low
    high = settings.placement_certainty_high

    history = _extract_traversal_history(node_priors)
    visited_pivots: set[str] = {nid for _, nid, _ in history}

    effective_last_pivot = last_pivot_node_id
    effective_last_correct = last_is_correct

    if effective_last_pivot is None and isinstance(node_priors, PlacementPriorsDict):
        effective_last_pivot = node_priors.last_pivot_node_id
    if effective_last_correct is None and isinstance(node_priors, PlacementPriorsDict):
        effective_last_correct = node_priors.last_is_correct

    if effective_last_pivot is None and history:
        _, effective_last_pivot, effective_last_correct = history[-1]
    elif effective_last_pivot is not None and effective_last_correct is None:
        if effective_last_pivot in node_priors:
            prob = node_priors[effective_last_pivot]
            if prob <= low:
                effective_last_correct = False
            elif prob >= high:
                effective_last_correct = True

    if effective_last_pivot is not None:
        visited_pivots.add(effective_last_pivot)

    # 1. Active Prerequisite Chain Traversal (Descent on Failure, Ascent on Success)
    if effective_last_pivot is not None and effective_last_correct is not None:
        if not effective_last_correct:
            # STRICT PREREQUISITE DESCENT: Step down directly to an explicit prerequisite
            prereq_id = _select_direct_prerequisite_descent(
                graph=graph,
                failed_node_id=effective_last_pivot,
                node_priors=node_priors,
                grade_ceilings=grade_ceilings,
                enrolled_grade=enrolled_grade,
                low=low,
                high=high,
                visited_pivots=visited_pivots,
            )
            if prereq_id is not None:
                return prereq_id
        else:
            # PREREQUISITE CHAIN ASCENT: Step up directly to an explicit successor
            succ_id = _select_direct_successor_ascent(
                graph=graph,
                passed_node_id=effective_last_pivot,
                node_priors=node_priors,
                grade_ceilings=grade_ceilings,
                enrolled_grade=enrolled_grade,
                low=low,
                high=high,
                visited_pivots=visited_pivots,
            )
            if succ_id is not None:
                return succ_id

    # 2. Current strand's prerequisite chain has terminated (or session is starting).
    # Forbidden: Never select a sideways sibling node in a strand whose chain has already been entered.
    diagnosed_strands: set[MacroStrandEnum] = set()
    for vid in visited_pivots:
        if graph.has_node(vid):
            diagnosed_strands.add(graph.get_node(vid).macro_strand)

    uncertain_by_strand: dict[MacroStrandEnum, set[str]] = {}
    for strand in MacroStrandEnum:
        if strand in diagnosed_strands:
            continue
        ceiling = _resolve_strand_ceiling(strand, grade_ceilings, enrolled_grade)
        strand_nodes = graph.get_strand_subgraph_nodes(strand, ceiling)
        uncertain = {
            nid
            for nid in strand_nodes
            if graph.get_node(nid).grade <= ceiling
            and low < node_priors.get(nid, 0.5) < high
            and nid not in visited_pivots
        }
        if uncertain:
            uncertain_by_strand[strand] = uncertain

    if not uncertain_by_strand:
        return None

    target_strand = max(
        uncertain_by_strand.keys(),
        key=lambda m: len(uncertain_by_strand[m]),
    )
    target_ceiling = _resolve_strand_ceiling(target_strand, grade_ceilings, enrolled_grade)
    return _select_initial_strand_chain_pivot(
        graph=graph,
        strand_uncertain=uncertain_by_strand[target_strand],
        target_ceiling=target_ceiling,
        node_priors=node_priors,
        low=low,
        high=high,
        visited_pivots=visited_pivots,
    )


def select_next_placement_step(
    graph: ImmutableCAPSGraph,
    node_priors: dict[str, float],
    grade_ceilings: dict[MacroStrandEnum, int],
    questions_asked: int,
    enrolled_grade: int | None = None,
    last_pivot_node_id: str | None = None,
    last_is_correct: bool | None = None,
    current_cognitive_level: int | None = None,
) -> tuple[str | None, int]:
    """Select the next diagnostic node ID and its scaled cognitive level (2 -> 3 -> 4)."""
    next_node_id = select_next_placement_node(
        graph=graph,
        node_priors=node_priors,
        grade_ceilings=grade_ceilings,
        questions_asked=questions_asked,
        enrolled_grade=enrolled_grade,
        last_pivot_node_id=last_pivot_node_id,
        last_is_correct=last_is_correct,
    )
    if next_node_id is None:
        return None, ROUTINE_COGNITIVE_LEVEL

    effective_last_pivot = last_pivot_node_id
    if effective_last_pivot is None and isinstance(node_priors, PlacementPriorsDict):
        effective_last_pivot = node_priors.last_pivot_node_id
    if effective_last_pivot is None:
        history = _extract_traversal_history(node_priors)
        if history:
            _, effective_last_pivot, _ = history[-1]

    # Check if next_node_id is continuing up the prerequisite chain of effective_last_pivot
    continuing_up_chain = (
        effective_last_pivot is not None
        and graph.has_node(effective_last_pivot)
        and next_node_id in graph.get_all_descendants(effective_last_pivot)
    )
    cog_level = get_diagnostic_cognitive_level(
        node_priors,
        last_is_correct=last_is_correct,
        current_cognitive_level=current_cognitive_level,
        ContinuingChain=continuing_up_chain,
    )
    return next_node_id, cog_level


def update_placement_priors(
    graph: ImmutableCAPSGraph,
    node_priors: dict[str, float],
    pivot_node_id: str,
    is_correct: bool,
    grade_ceilings: dict[MacroStrandEnum, int] | None = None,
    enrolled_grade: int | None = None,
    current_cognitive_level: int | None = None,
) -> PlacementPriorsDict:
    """Update node_priors monotonically along ancestor/descendant chains and scale cognitive load."""
    history = _extract_traversal_history(node_priors)
    next_step_idx = (history[-1][0] + 1) if history else 1

    prev_cog = (
        int(current_cognitive_level)
        if current_cognitive_level is not None
        else (
            int(node_priors.cognitive_level)
            if isinstance(node_priors, PlacementPriorsDict)
            else get_diagnostic_cognitive_level(node_priors)
        )
    )
    prev_streak = (
        int(node_priors.consecutive_successes)
        if isinstance(node_priors, PlacementPriorsDict)
        else 0
    )

    updated: dict[str, float] = {}
    for nid, prob in node_priors.items():
        if not graph.has_node(nid):
            continue
        node = graph.get_node(nid)
        if grade_ceilings is not None or enrolled_grade is not None:
            ceiling = _resolve_strand_ceiling(
                node.macro_strand, grade_ceilings or {}, enrolled_grade
            )
            if node.grade > ceiling:
                continue
        updated[nid] = prob

    if is_correct:
        for anc_id in graph.get_all_ancestors(pivot_node_id):
            if anc_id in updated:
                updated[anc_id] = max(updated[anc_id], 0.95)
        if pivot_node_id in updated:
            updated[pivot_node_id] = round(0.96 + min(next_step_idx, 35) * 0.001, 6)
        next_streak = prev_streak + 1
        next_cog = min(
            MAX_DIAGNOSTIC_COGNITIVE_LEVEL,
            max(ROUTINE_COGNITIVE_LEVEL + 1, prev_cog + 1),
        )
    else:
        for desc_id in graph.get_all_descendants(pivot_node_id):
            if desc_id in updated:
                updated[desc_id] = min(updated[desc_id], 0.05)
        if pivot_node_id in updated:
            updated[pivot_node_id] = round(0.04 - min(next_step_idx, 35) * 0.001, 6)
        next_streak = 0
        next_cog = ROUTINE_COGNITIVE_LEVEL

    return PlacementPriorsDict(
        updated,
        last_pivot_node_id=pivot_node_id,
        last_is_correct=is_correct,
        cognitive_level=next_cog,
        consecutive_successes=next_streak,
    )


def build_initial_learner_states_from_priors(
    graph: ImmutableCAPSGraph,
    learner_id: uuid.UUID,
    node_priors: dict[str, float],
    grade_ceilings: dict[MacroStrandEnum, int],
    now: datetime,
    enrolled_grade: int | None = None,
) -> list[LearnerNodeState]:
    """Seed LearnerNodeState records for all 605 nodes from completed placement priors."""
    settings = get_settings()
    high = settings.placement_certainty_high
    initial_s0 = settings.placement_initial_stability_days

    mastered_ids: set[str] = {
        nid
        for nid, prob in node_priors.items()
        if prob >= high
        and graph.has_node(nid)
        and graph.get_node(nid).grade
        <= _resolve_strand_ceiling(
            graph.get_node(nid).macro_strand, grade_ceilings, enrolled_grade
        )
    }

    states: list[LearnerNodeState] = []
    for node in graph.all_nodes:
        ceiling = _resolve_strand_ceiling(node.macro_strand, grade_ceilings, enrolled_grade)
        if node.id in mastered_ids:
            states.append(
                LearnerNodeState(
                    learner_id=learner_id,
                    node_id=node.id,
                    status=NodeStatusEnum.MASTERED.value,
                    fsrs_stability=initial_s0,
                    fsrs_difficulty=5.0,
                    last_reviewed_at=now,
                    next_due_at=now + timedelta(days=initial_s0),
                    implicit_credit_buffer=0.0,
                    consecutive_unassisted_passes=2,
                )
            )
        else:
            prereqs = graph.get_prerequisites(node.id)
            can_unlock = node.grade <= ceiling and all(p in mastered_ids for p in prereqs)
            states.append(
                LearnerNodeState(
                    learner_id=learner_id,
                    node_id=node.id,
                    status=(
                        NodeStatusEnum.UNLOCKED.value
                        if can_unlock
                        else NodeStatusEnum.LOCKED.value
                    ),
                    fsrs_stability=0.0,
                    fsrs_difficulty=5.0,
                    last_reviewed_at=None,
                    next_due_at=None,
                    implicit_credit_buffer=0.0,
                    consecutive_unassisted_passes=0,
                )
            )

    return states
