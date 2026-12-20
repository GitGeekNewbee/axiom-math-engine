"""Next-node adaptive scheduler enforcing the Enrolled Grade Ceiling per curriculum strand."""

from collections.abc import Sequence
from dataclasses import dataclass
from datetime import UTC, datetime
from enum import StrEnum

from app.adaptive.fsrs_fire import compute_retrievability
from app.config import get_settings
from app.curriculum.graph import ImmutableCAPSGraph
from app.db.models import (
    LearnerNodeState,
    LearnerStrandOverride,
    MacroStrandEnum,
    NodeStatusEnum,
)


def _ensure_utc(dt: datetime) -> datetime:
    """Normalize naive datetimes (e.g. from SQLite) to UTC-aware datetimes."""
    if dt.tzinfo is None:
        return dt.replace(tzinfo=UTC)
    return dt


class StrandCeilingStatusEnum(StrEnum):
    """Per-strand progression status relative to the learner's effective grade ceiling."""

    ACTIVE = "ACTIVE"
    GRADE_CEILING_REACHED = "GRADE_CEILING_REACHED"


@dataclass(frozen=True, slots=True)
class RoutingDecision:
    """Result of selecting the next practice node for a learner."""

    selected_node_id: str | None
    macro_strand: MacroStrandEnum | None
    cognitive_level: int
    strand_statuses: dict[MacroStrandEnum, StrandCeilingStatusEnum]
    effective_grade_ceilings: dict[MacroStrandEnum, int]
    is_spaced_repetition_review: bool = False


def get_effective_grade_ceilings(
    enrolled_grade: int,
    overrides: Sequence[LearnerStrandOverride],
) -> dict[MacroStrandEnum, int]:
    """Compute G_max(L, M) = max(enrolled_grade, override_max_grade) for all 6 macro-strands."""
    ceilings: dict[MacroStrandEnum, int] = {
        strand: enrolled_grade for strand in MacroStrandEnum
    }
    for ov in overrides:
        strand = MacroStrandEnum(ov.macro_strand)
        ceilings[strand] = max(enrolled_grade, int(ov.override_max_grade))
    return ceilings


def unlock_eligible_successors(
    graph: ImmutableCAPSGraph,
    learner_states: dict[str, LearnerNodeState],
    grade_ceilings: dict[MacroStrandEnum, int],
    compiled_only: bool = False,
) -> list[str]:
    """Unlock LOCKED nodes whose prerequisites are all MASTERED and whose grade <= G_max(L, M)."""
    newly_unlocked: list[str] = []
    if compiled_only:
        compiled_bps = graph.compiled_blueprint_nodes
        compiled_ids = {bp.node.id for bp in compiled_bps}
        for bp in compiled_bps:
            node = bp.node
            state = learner_states.get(node.id)
            if state is None or state.status != NodeStatusEnum.LOCKED.value:
                continue
            ceiling = grade_ceilings.get(node.macro_strand, 12)
            if node.grade > ceiling:
                continue
            compiled_prereqs = [p for p in bp.prerequisite_ids if p in compiled_ids]
            if all(
                learner_states.get(p) is not None
                and learner_states[p].status == NodeStatusEnum.MASTERED.value
                for p in compiled_prereqs
            ):
                state.status = NodeStatusEnum.UNLOCKED.value
                newly_unlocked.append(node.id)
        return newly_unlocked

    all_graph_nodes = [*graph.all_nodes, *(bp.node for bp in graph.all_blueprint_nodes)]
    for node in all_graph_nodes:
        state = learner_states.get(node.id)
        if state is None or state.status != NodeStatusEnum.LOCKED.value:
            continue
        ceiling = grade_ceilings.get(node.macro_strand, 12)
        if node.grade > ceiling:
            continue
        prereqs = graph.get_prerequisites(node.id)
        if all(
            learner_states.get(p) is not None
            and learner_states[p].status == NodeStatusEnum.MASTERED.value
            for p in prereqs
        ):
            state.status = NodeStatusEnum.UNLOCKED.value
            newly_unlocked.append(node.id)
    return newly_unlocked


def compute_strand_ceiling_statuses(
    graph: ImmutableCAPSGraph,
    learner_states: dict[str, LearnerNodeState],
    grade_ceilings: dict[MacroStrandEnum, int],
    compiled_only: bool = False,
) -> dict[MacroStrandEnum, StrandCeilingStatusEnum]:
    """Return ACTIVE or GRADE_CEILING_REACHED for each macro-strand."""
    statuses: dict[MacroStrandEnum, StrandCeilingStatusEnum] = {}
    if compiled_only:
        compiled_bps = graph.compiled_blueprint_nodes
        for strand in MacroStrandEnum:
            ceiling = grade_ceilings.get(strand, 12)
            strand_node_ids = [
                bp.node.id
                for bp in compiled_bps
                if bp.node.macro_strand == strand and bp.node.grade <= ceiling
            ]
            if not strand_node_ids:
                statuses[strand] = StrandCeilingStatusEnum.GRADE_CEILING_REACHED
                continue
            all_mastered = all(
                learner_states.get(nid) is not None
                and learner_states[nid].status == NodeStatusEnum.MASTERED.value
                for nid in strand_node_ids
            )
            statuses[strand] = (
                StrandCeilingStatusEnum.GRADE_CEILING_REACHED
                if all_mastered
                else StrandCeilingStatusEnum.ACTIVE
            )
        return statuses

    for strand in MacroStrandEnum:
        ceiling = grade_ceilings.get(strand, 12)
        strand_node_ids = graph.get_strand_subgraph_nodes(strand, ceiling)
        if not strand_node_ids:
            statuses[strand] = StrandCeilingStatusEnum.GRADE_CEILING_REACHED
            continue
        all_mastered = all(
            learner_states.get(nid) is not None
            and learner_states[nid].status == NodeStatusEnum.MASTERED.value
            for nid in strand_node_ids
        )
        statuses[strand] = (
            StrandCeilingStatusEnum.GRADE_CEILING_REACHED
            if all_mastered
            else StrandCeilingStatusEnum.ACTIVE
        )
    return statuses


def _initial_cognitive_level(state: LearnerNodeState) -> int:
    return 3 if (state.consecutive_unassisted_passes or 0) >= 1 else 2


def get_due_review_node_ids(
    graph: ImmutableCAPSGraph,
    learner_states: dict[str, LearnerNodeState],
    grade_ceilings: dict[MacroStrandEnum, int],
    now: datetime,
    *,
    compiled_only: bool = False,
) -> list[str]:
    """Return overdue MASTERED node IDs sorted by lowest retrievability, then (topo_index, node_id)."""
    now_utc = _ensure_utc(now)
    settings = get_settings()
    overdue_candidates: list[tuple[float, int, str]] = []

    if compiled_only:
        compiled_bps = graph.compiled_blueprint_nodes
        for idx, bp in enumerate(compiled_bps):
            nid = bp.node.id
            st = learner_states.get(nid)
            if st is None or st.status != NodeStatusEnum.MASTERED.value:
                continue
            node = bp.node
            if node.grade > grade_ceilings.get(node.macro_strand, 12):
                continue
            if st.last_reviewed_at is None or (st.fsrs_stability or 0.0) <= 0.0:
                continue
            last_rev_utc = _ensure_utc(st.last_reviewed_at)
            elapsed_days = max(0.0, (now_utc - last_rev_utc).total_seconds() / 86400.0)
            r_val = compute_retrievability(st.fsrs_stability, elapsed_days)
            is_due_time = (
                st.next_due_at is not None and _ensure_utc(st.next_due_at) <= now_utc
            )
            if r_val < settings.fsrs_retention_threshold or is_due_time:
                overdue_candidates.append((r_val, idx, nid))
    else:
        all_topo_nodes = [*graph.all_nodes, *(bp.node for bp in graph.all_blueprint_nodes)]
        topo_index = {node.id: idx for idx, node in enumerate(all_topo_nodes)}
        for nid, st in learner_states.items():
            if st.status != NodeStatusEnum.MASTERED.value or not graph.has_node(nid):
                continue
            node = graph.get_node(nid)
            if node.grade > grade_ceilings.get(node.macro_strand, 12):
                continue
            if st.last_reviewed_at is None or (st.fsrs_stability or 0.0) <= 0.0:
                continue
            last_rev_utc = _ensure_utc(st.last_reviewed_at)
            elapsed_days = max(0.0, (now_utc - last_rev_utc).total_seconds() / 86400.0)
            r_val = compute_retrievability(st.fsrs_stability, elapsed_days)
            is_due_time = (
                st.next_due_at is not None and _ensure_utc(st.next_due_at) <= now_utc
            )
            if r_val < settings.fsrs_retention_threshold or is_due_time:
                overdue_candidates.append((r_val, topo_index[nid], nid))

    overdue_candidates.sort()
    return [nid for _, _, nid in overdue_candidates]


def select_next_practice_node(
    graph: ImmutableCAPSGraph,
    learner_states: dict[str, LearnerNodeState],
    grade_ceilings: dict[MacroStrandEnum, int],
    now: datetime,
    compiled_only: bool = False,
) -> RoutingDecision:
    """Select the next practice node while enforcing the Enrolled Grade Ceiling per strand."""
    now_utc = _ensure_utc(now)
    unlock_eligible_successors(
        graph, learner_states, grade_ceilings, compiled_only=compiled_only
    )
    strand_statuses = compute_strand_ceiling_statuses(
        graph, learner_states, grade_ceilings, compiled_only=compiled_only
    )

    compiled_bps = graph.compiled_blueprint_nodes if compiled_only else ()
    compiled_node_map = {bp.node.id: bp.node for bp in compiled_bps}
    if compiled_only:
        topo_index = {bp.node.id: idx for idx, bp in enumerate(compiled_bps)}
    else:
        all_topo_nodes = [*graph.all_nodes, *(bp.node for bp in graph.all_blueprint_nodes)]
        topo_index = {node.id: idx for idx, node in enumerate(all_topo_nodes)}

    # Priority 1: Active IN_PROGRESS node (e.g. regression target or unfinished skill) <= G_max
    in_progress_candidates: list[tuple[int, int, str]] = []
    if compiled_only:
        for bp in compiled_bps:
            nid = bp.node.id
            st = learner_states.get(nid)
            if st is None or st.status != NodeStatusEnum.IN_PROGRESS.value:
                continue
            node = bp.node
            if node.grade <= grade_ceilings.get(node.macro_strand, 12):
                in_progress_candidates.append((node.grade, topo_index[nid], nid))
    else:
        for nid, st in learner_states.items():
            if st.status != NodeStatusEnum.IN_PROGRESS.value:
                continue
            node = graph.get_node(nid)
            if node.grade <= grade_ceilings.get(node.macro_strand, 12):
                in_progress_candidates.append((node.grade, topo_index[nid], nid))

    if in_progress_candidates:
        in_progress_candidates.sort()
        chosen_id = in_progress_candidates[0][2]
        chosen_node = (
            compiled_node_map[chosen_id] if compiled_only else graph.get_node(chosen_id)
        )
        return RoutingDecision(
            selected_node_id=chosen_id,
            macro_strand=chosen_node.macro_strand,
            cognitive_level=_initial_cognitive_level(learner_states[chosen_id]),
            strand_statuses=strand_statuses,
            effective_grade_ceilings=grade_ceilings,
            is_spaced_repetition_review=False,
        )

    # Priority 2: Overdue FSRS review (status == MASTERED and R_v(now) < 0.90 or due) <= G_max
    due_review_ids = get_due_review_node_ids(
        graph, learner_states, grade_ceilings, now_utc, compiled_only=compiled_only
    )
    if due_review_ids:
        chosen_id = due_review_ids[0]
        chosen_node = (
            compiled_node_map[chosen_id] if compiled_only else graph.get_node(chosen_id)
        )
        review_cognitive_level = max(
            3, _initial_cognitive_level(learner_states[chosen_id])
        )
        return RoutingDecision(
            selected_node_id=chosen_id,
            macro_strand=chosen_node.macro_strand,
            cognitive_level=review_cognitive_level,
            strand_statuses=strand_statuses,
            effective_grade_ceilings=grade_ceilings,
            is_spaced_repetition_review=True,
        )

    # Priority 3: UNLOCKED frontier node in an ACTIVE strand (fewest mastered nodes first)
    mastered_count_by_strand: dict[MacroStrandEnum, int] = {s: 0 for s in MacroStrandEnum}
    unlocked_by_strand: dict[MacroStrandEnum, list[tuple[int, int, str]]] = {
        s: [] for s in MacroStrandEnum
    }

    if compiled_only:
        for bp in compiled_bps:
            nid = bp.node.id
            st = learner_states.get(nid)
            if st is None:
                continue
            node = bp.node
            if node.grade > grade_ceilings.get(node.macro_strand, 12):
                continue
            if st.status == NodeStatusEnum.MASTERED.value:
                mastered_count_by_strand[node.macro_strand] += 1
            elif (
                st.status == NodeStatusEnum.UNLOCKED.value
                and strand_statuses[node.macro_strand] == StrandCeilingStatusEnum.ACTIVE
            ):
                unlocked_by_strand[node.macro_strand].append(
                    (node.grade, topo_index[nid], nid)
                )
    else:
        for nid, st in learner_states.items():
            node = graph.get_node(nid)
            if node.grade > grade_ceilings.get(node.macro_strand, 12):
                continue
            if st.status == NodeStatusEnum.MASTERED.value:
                mastered_count_by_strand[node.macro_strand] += 1
            elif (
                st.status == NodeStatusEnum.UNLOCKED.value
                and strand_statuses[node.macro_strand] == StrandCeilingStatusEnum.ACTIVE
            ):
                unlocked_by_strand[node.macro_strand].append(
                    (node.grade, topo_index[nid], nid)
                )

    eligible_strands = [s for s, items in unlocked_by_strand.items() if items]
    if eligible_strands:
        eligible_strands.sort(key=lambda s: (mastered_count_by_strand[s], s.value))
        target_strand = eligible_strands[0]
        candidates = unlocked_by_strand[target_strand]
        candidates.sort()
        chosen_id = candidates[0][2]
        return RoutingDecision(
            selected_node_id=chosen_id,
            macro_strand=target_strand,
            cognitive_level=_initial_cognitive_level(learner_states[chosen_id]),
            strand_statuses=strand_statuses,
            effective_grade_ceilings=grade_ceilings,
            is_spaced_repetition_review=False,
        )

    return RoutingDecision(
        selected_node_id=None,
        macro_strand=None,
        cognitive_level=2,
        strand_statuses=strand_statuses,
        effective_grade_ceilings=grade_ceilings,
        is_spaced_repetition_review=False,
    )