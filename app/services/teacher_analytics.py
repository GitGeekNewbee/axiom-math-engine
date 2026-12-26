"""Educator Dashboard analytics, triage, integrity context, and parent summary service.

All class metrics, medians, triage queues, trouble spots, and leaderboards strictly
filter to ``Profile.role == "student"`` so Teacher God Mode activity never pollutes
class analytics. Daily homework and streak boundaries follow SAST (UTC+2).
"""

from __future__ import annotations

import re
import statistics
import uuid
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import UTC, date, datetime, timedelta, timezone
from decimal import Decimal
from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.adaptive.fsrs_fire import compute_retrievability
from app.api.practice import compute_streak
from app.curriculum.atp import (
    GET_MACRO_STRAND_LABELS,
    get_atp_metadata,
    get_atp_sort_key,
    get_strand_label,
)
from app.curriculum.graph import ImmutableCAPSGraph
from app.curriculum.loader import load_compiled_blueprints
from app.db.models import (
    ClassNodeUnlock,
    CurriculumEdge,
    CurriculumNode,
    EvaluationStatusEnum,
    FSMStateEnum,
    FSRSReviewEvent,
    LearnerNodeState,
    LearnerStrandOverride,
    MacroStrandEnum,
    NodeStatusEnum,
    Profile,
    utc_now,
)
from app.generators.spec_engine import format_sa_thousands, round_half_up

SAST_TZ = timezone(timedelta(hours=2))

# Cap each item's response_time_ms at 5 minutes (300 000 ms) to exclude idle tabs.
RESPONSE_TIME_CAP_MS = 300_000
DEFAULT_TARGET_SECONDS_PER_ITEM = 45.0
FIRE_OVERDUE_RETRIEVABILITY_THRESHOLD = 0.75
BATCH_ENTRY_GAP_SECONDS = 15.0

MACRO_STRAND_LABELS: dict[str, str] = dict(GET_MACRO_STRAND_LABELS)


@dataclass(frozen=True, slots=True)
class _NodeMeta:
    node_id: str
    title: str
    topic: str
    macro_strand: str
    exam_paper: int | None
    grade: int
    term: int | None
    display_order: int | None
    atp_term: int | None
    atp_unit: str | None
    atp_order: int | None
    target_seconds_per_item: float | None
    prerequisite_ids: tuple[str, ...]
    unlocks: tuple[str, ...]


def _ensure_utc(dt: datetime) -> datetime:
    """Normalise naive datetimes (e.g. from SQLite) to UTC-aware datetimes."""
    if dt.tzinfo is None:
        return dt.replace(tzinfo=UTC)
    return dt.astimezone(UTC)


def _to_sast(dt: datetime) -> datetime:
    """Convert any datetime to South African Standard Time (UTC+2)."""
    return _ensure_utc(dt).astimezone(SAST_TZ)


def _event_timestamp_utc(ev: FSRSReviewEvent) -> datetime:
    """Return the canonical UTC timestamp for a review event."""
    raw = ev.client_timestamp or ev.server_received_at
    return _ensure_utc(raw)


def _capped_ms(response_time_ms: int | None) -> int:
    """Clamp response_time_ms to [0, 300 000] ms."""
    if response_time_ms is None:
        return 0
    return max(0, min(int(response_time_ms), RESPONSE_TIME_CAP_MS))


def format_sa_number_text(value: int | float | Decimal, decimal_places: int = 1) -> str:
    """Format a scalar number using SA CAPS conventions (decimal comma, space thousands, ROUND_HALF_UP)."""
    return format_sa_thousands(value, decimal_places=decimal_places)


def format_sa_pct(value: float | None, decimal_places: int = 1) -> str:
    """Format a percentage with SA decimal comma and ROUND_HALF_UP (or em-dash when None)."""
    if value is None:
        return "—"
    return f"{format_sa_thousands(value, decimal_places=decimal_places)}%"


def format_sa_minutes(value: float) -> str:
    """Format active minutes using SA decimal comma."""
    return f"{format_sa_thousands(value, decimal_places=1)} min"


def format_sa_seconds(value: float | None) -> str:
    """Format seconds using SA decimal comma."""
    if value is None:
        return "—"
    return f"{format_sa_thousands(value, decimal_places=1)} s"


def format_sa_math_expression(raw: str) -> str:
    """Apply SA CAPS formatting to a canonical answer string (decimal commas, ^ powers)."""
    text = raw.replace("**", "^")
    return re.sub(r"(\d)\.(?=\d)", r"\1,", text)


def _exam_paper_label(exam_paper: int | None) -> str:
    if exam_paper == 1:
        return "Paper 1"
    if exam_paper == 2:
        return "Paper 2"
    return "GET (Senior Phase)"


def _is_mastered_node_overdue(state: LearnerNodeState, now_utc: datetime) -> tuple[bool, float]:
    """Check whether a MASTERED LearnerNodeState is overdue for FIRe spaced review.

    Returns ``(is_overdue, retrievability)``.
    """
    if state.status != NodeStatusEnum.MASTERED.value:
        return False, 0.0

    is_past_due = state.next_due_at is not None and _ensure_utc(state.next_due_at) <= now_utc

    retrievability = 1.0
    is_low_retrievability = False
    if state.last_reviewed_at is not None and (state.fsrs_stability or 0.0) > 0.0:
        elapsed_days = max(
            0.0,
            (now_utc - _ensure_utc(state.last_reviewed_at)).total_seconds() / 86400.0,
        )
        retrievability = compute_retrievability(float(state.fsrs_stability), elapsed_days)
        is_low_retrievability = retrievability < FIRE_OVERDUE_RETRIEVABILITY_THRESHOLD
    elif is_past_due:
        retrievability = 0.0

    return (is_past_due or is_low_retrievability), float(round_half_up(retrievability, 3))


async def _load_curriculum_catalog(
    db: AsyncSession,
    grade: int | None,
    graph: ImmutableCAPSGraph | None = None,
) -> tuple[list[_NodeMeta], dict[str, _NodeMeta]]:
    """Build ordered grade curriculum nodes and a full lookup map across all known nodes."""
    all_meta: dict[str, _NodeMeta] = {}
    grade_bp_nodes: list[_NodeMeta] = []

    if graph is not None:
        compiled_bps = list(graph.compiled_blueprint_nodes)
    else:
        compiled_bps, _ = load_compiled_blueprints()
        compiled_bps = [bp for bp in compiled_bps if bp.is_compiled]

    bp_by_id = {bp.node.id: bp for bp in compiled_bps}

    # Load DB curriculum nodes and edges so non-blueprint nodes are always resolvable
    db_nodes = list((await db.execute(select(CurriculumNode))).scalars().all())
    db_edges = list((await db.execute(select(CurriculumEdge))).scalars().all())
    prereqs_from_db: dict[str, list[str]] = defaultdict(list)
    unlocks_from_db: dict[str, list[str]] = defaultdict(list)
    for edge in db_edges:
        prereqs_from_db[edge.target_id].append(edge.prerequisite_id)
        unlocks_from_db[edge.prerequisite_id].append(edge.target_id)

    for row in db_nodes:
        bp = bp_by_id.get(row.id)
        atp = get_atp_metadata(row.id)
        if bp is not None:
            meta = _NodeMeta(
                node_id=bp.node.id,
                title=bp.title,
                topic=bp.node.topic,
                macro_strand=bp.node.macro_strand.value,
                exam_paper=bp.node.exam_paper,
                grade=bp.node.grade,
                term=bp.term,
                display_order=bp.display_order,
                atp_term=atp.atp_term if atp is not None else bp.term,
                atp_unit=atp.atp_unit if atp is not None else bp.node.topic,
                atp_order=atp.atp_order if atp is not None else bp.display_order,
                target_seconds_per_item=bp.target_seconds_per_item,
                prerequisite_ids=tuple(bp.prerequisite_ids),
                unlocks=tuple(bp.unlocks),
            )
        else:
            meta = _NodeMeta(
                node_id=row.id,
                title=row.micro_concept or row.topic or row.id,
                topic=row.topic,
                macro_strand=row.macro_strand,
                exam_paper=row.exam_paper,
                grade=int(row.grade),
                term=atp.atp_term if atp is not None else None,
                display_order=atp.atp_order if atp is not None else None,
                atp_term=atp.atp_term if atp is not None else None,
                atp_unit=atp.atp_unit if atp is not None else row.topic,
                atp_order=atp.atp_order if atp is not None else None,
                target_seconds_per_item=None,
                prerequisite_ids=tuple(sorted(prereqs_from_db.get(row.id, ()))),
                unlocks=tuple(sorted(unlocks_from_db.get(row.id, ()))),
            )
        all_meta[row.id] = meta

    # Ensure every compiled blueprint is represented even if not yet seeded in DB
    for bp in compiled_bps:
        atp = get_atp_metadata(bp.node.id)
        meta = _NodeMeta(
            node_id=bp.node.id,
            title=bp.title,
            topic=bp.node.topic,
            macro_strand=bp.node.macro_strand.value,
            exam_paper=bp.node.exam_paper,
            grade=bp.node.grade,
            term=bp.term,
            display_order=bp.display_order,
            atp_term=atp.atp_term if atp is not None else bp.term,
            atp_unit=atp.atp_unit if atp is not None else bp.node.topic,
            atp_order=atp.atp_order if atp is not None else bp.display_order,
            target_seconds_per_item=bp.target_seconds_per_item,
            prerequisite_ids=tuple(bp.prerequisite_ids),
            unlocks=tuple(bp.unlocks),
        )
        all_meta[bp.node.id] = meta
        if grade is None or bp.node.grade == grade:
            grade_bp_nodes.append(meta)

    if grade_bp_nodes:
        grade_bp_nodes.sort(
            key=lambda n: get_atp_sort_key(
                n.node_id,
                grade=n.grade,
                term=n.term,
                display_order=n.display_order,
            )
        )
        return grade_bp_nodes, all_meta

    # Fallback for grades without compiled blueprints (e.g. Grades 4-8, 10-12)
    fallback_nodes = [
        meta
        for meta in all_meta.values()
        if grade is None or meta.grade == grade
    ]
    fallback_nodes.sort(key=lambda n: (n.grade, n.macro_strand, n.node_id))
    return fallback_nodes, all_meta


async def _load_students(db: AsyncSession, grade: int | None) -> list[Profile]:
    """Load strictly student-role profiles (never teachers or admins)."""
    stmt = select(Profile).where(Profile.role == "student")
    if grade is not None:
        stmt = stmt.where(Profile.enrolled_grade == grade)
    stmt = stmt.order_by(Profile.display_name, Profile.id)
    return list((await db.execute(stmt)).scalars().all())


async def _load_student_events(
    db: AsyncSession,
    student_ids: list[uuid.UUID],
) -> list[FSRSReviewEvent]:
    """Load all review events strictly for the provided student IDs."""
    if not student_ids:
        return []
    stmt = (
        select(FSRSReviewEvent)
        .where(FSRSReviewEvent.learner_id.in_(student_ids))
        .order_by(FSRSReviewEvent.client_timestamp, FSRSReviewEvent.event_id)
    )
    return list((await db.execute(stmt)).scalars().all())


async def _load_student_states(
    db: AsyncSession,
    student_ids: list[uuid.UUID],
) -> dict[uuid.UUID, dict[str, LearnerNodeState]]:
    """Load LearnerNodeState rows keyed by learner_id -> node_id."""
    if not student_ids:
        return {}
    stmt = select(LearnerNodeState).where(LearnerNodeState.learner_id.in_(student_ids))
    rows = list((await db.execute(stmt)).scalars().all())
    by_learner: dict[uuid.UUID, dict[str, LearnerNodeState]] = defaultdict(dict)
    for row in rows:
        by_learner[row.learner_id][row.node_id] = row
    return by_learner


def _resolve_node_title(node_id: str, all_meta: dict[str, _NodeMeta]) -> str:
    meta = all_meta.get(node_id)
    return meta.title if meta is not None else node_id


def _resolve_node_topic(node_id: str, all_meta: dict[str, _NodeMeta]) -> str:
    meta = all_meta.get(node_id)
    return meta.topic if meta is not None else "Mathematics"


def _compute_top_bottleneck(
    students: list[Profile],
    grade_nodes: list[_NodeMeta],
    all_meta: dict[str, _NodeMeta],
    states_by_learner: dict[uuid.UUID, dict[str, LearnerNodeState]],
) -> dict[str, Any] | None:
    """Identify the single upstream prerequisite blocking the most downstream locked learner-node links."""
    if not students or not grade_nodes:
        return None

    grade_node_ids = {n.node_id for n in grade_nodes}
    blocked_links_count: Counter[str] = Counter()
    affected_learners: dict[str, set[uuid.UUID]] = defaultdict(set)
    blocked_targets: dict[str, set[str]] = defaultdict(set)

    for student in students:
        l_states = states_by_learner.get(student.id, {})
        for node in grade_nodes:
            if not node.prerequisite_ids:
                continue
            st = l_states.get(node.node_id)
            is_locked = st is None or st.status == NodeStatusEnum.LOCKED.value
            if not is_locked:
                continue
            for prereq_id in node.prerequisite_ids:
                if prereq_id not in grade_node_ids and prereq_id not in all_meta:
                    continue
                p_state = l_states.get(prereq_id)
                if p_state is None or p_state.status != NodeStatusEnum.MASTERED.value:
                    blocked_links_count[prereq_id] += 1
                    affected_learners[prereq_id].add(student.id)
                    blocked_targets[prereq_id].add(node.node_id)

    if not blocked_links_count:
        return None

    top_prereq_id = max(
        blocked_links_count.keys(),
        key=lambda pid: (
            blocked_links_count[pid],
            len(affected_learners[pid]),
            len(blocked_targets[pid]),
            pid,
        ),
    )
    meta = all_meta.get(top_prereq_id)
    downstream_items = [
        {
            "node_id": tid,
            "title": _resolve_node_title(tid, all_meta),
        }
        for tid in sorted(blocked_targets[top_prereq_id])
    ]
    macro_strand_val = meta.macro_strand if meta else MacroStrandEnum.NUMBERS_ALGEBRA.value
    node_grade = meta.grade if meta else None
    strand_label = get_strand_label(macro_strand_val, grade=node_grade)
    return {
        "node_id": top_prereq_id,
        "title": meta.title if meta else top_prereq_id,
        "topic": meta.topic if meta else "Mathematics",
        "macro_strand": macro_strand_val,
        "macro_strand_label": strand_label,
        "strand": strand_label,
        "atp_term": meta.atp_term if meta else None,
        "atp_unit": meta.atp_unit if meta else None,
        "atp_order": meta.atp_order if meta else None,
        "blocked_learner_node_links": int(blocked_links_count[top_prereq_id]),
        "affected_learners_count": len(affected_learners[top_prereq_id]),
        "blocked_downstream_nodes": downstream_items,
    }


async def get_morning_overview(
    db: AsyncSession,
    target_date: date | None = None,
    grade: int = 9,
    *,
    graph: ImmutableCAPSGraph | None = None,
    now: datetime | None = None,
) -> dict[str, Any]:
    """Compute the Morning Door-Check, Needs Attention Today triage queue, and top prerequisite bottleneck."""
    now_utc = _ensure_utc(now) if now is not None else utc_now()
    now_sast = now_utc.astimezone(SAST_TZ)
    door_check_date = target_date if target_date is not None else (now_sast.date() - timedelta(days=1))

    grade_nodes, all_meta = await _load_curriculum_catalog(db, grade=grade, graph=graph)
    students = await _load_students(db, grade=grade)
    student_ids = [s.id for s in students]
    all_events = await _load_student_events(db, student_ids)
    states_by_learner = await _load_student_states(db, student_ids)

    events_by_learner: dict[uuid.UUID, list[FSRSReviewEvent]] = defaultdict(list)
    for ev in all_events:
        events_by_learner[ev.learner_id].append(ev)

    recent_7d_cutoff = now_utc - timedelta(days=7)
    door_check_rows: list[dict[str, Any]] = []
    needs_attention: list[dict[str, Any]] = []

    completed_count = 0
    partial_count = 0
    not_started_count = 0
    class_questions = 0
    class_xp = 0
    class_capped_ms = 0

    for student in students:
        s_events = events_by_learner.get(student.id, [])
        l_states = states_by_learner.get(student.id, {})

        # Overall latest activity timestamp
        last_active_utc: datetime | None = None
        target_day_events: list[FSRSReviewEvent] = []
        recent_7d_events: list[FSRSReviewEvent] = []

        for ev in s_events:
            ev_utc = _event_timestamp_utc(ev)
            if last_active_utc is None or ev_utc > last_active_utc:
                last_active_utc = ev_utc
            if ev_utc.astimezone(SAST_TZ).date() == door_check_date:
                target_day_events.append(ev)
            if recent_7d_cutoff <= ev_utc <= now_utc:
                recent_7d_events.append(ev)

        # Morning Door-Check metrics for target_date (SAST)
        q_count = len(target_day_events)
        correct_cnt = sum(
            1
            for ev in target_day_events
            if ev.evaluation_status == EvaluationStatusEnum.CORRECT.value
        )
        xp_sum = sum(int(ev.xp_awarded or 0) for ev in target_day_events)
        capped_ms_sum = sum(_capped_ms(ev.response_time_ms) for ev in target_day_events)
        active_min = float(round_half_up(capped_ms_sum / 60_000.0, 1))
        accuracy_pct = (
            float(round_half_up((correct_cnt / q_count) * 100.0, 1)) if q_count > 0 else None
        )
        practised_node_ids = sorted({ev.node_id for ev in target_day_events})

        if q_count >= 5 or xp_sum >= 40:
            door_status = "completed"
            completed_count += 1
        elif q_count > 0 or xp_sum > 0:
            door_status = "partial"
            partial_count += 1
        else:
            door_status = "not_started"
            not_started_count += 1

        class_questions += q_count
        class_xp += xp_sum
        class_capped_ms += capped_ms_sum

        door_check_rows.append(
            {
                "learner_id": str(student.id),
                "display_name": student.display_name,
                "email": student.email,
                "enrolled_grade": int(student.enrolled_grade),
                "status": door_status,
                "questions_answered": q_count,
                "correct_count": correct_cnt,
                "accuracy_pct": accuracy_pct,
                "accuracy_sa": format_sa_pct(accuracy_pct),
                "xp_earned": xp_sum,
                "active_minutes": active_min,
                "active_minutes_sa": format_sa_minutes(active_min),
                "nodes_practised": practised_node_ids,
                "nodes_practised_titles": [
                    _resolve_node_title(nid, all_meta) for nid in practised_node_ids
                ],
                "last_active_at": last_active_utc.isoformat() if last_active_utc else None,
            }
        )

        # Needs Attention Today triage flags
        flags: list[dict[str, Any]] = []

        # 1. Inactive >= 3 days (or never active)
        if last_active_utc is None:
            flags.append(
                {
                    "code": "inactive",
                    "label": "Inactive learner",
                    "detail": "Never active on Axiom.",
                    "severity": "high",
                }
            )
        else:
            days_inactive = (now_sast.date() - last_active_utc.astimezone(SAST_TZ).date()).days
            if days_inactive >= 3:
                flags.append(
                    {
                        "code": "inactive",
                        "label": "Inactive learner",
                        "detail": f"No practice recorded for {days_inactive} days.",
                        "severity": "high",
                    }
                )

        # 2. >= 3 incorrect attempts on the same node/KP in the last 7 days
        incorrect_by_node_kp: Counter[tuple[str, int]] = Counter()
        for ev in recent_7d_events:
            if ev.evaluation_status == EvaluationStatusEnum.INCORRECT.value:
                incorrect_by_node_kp[(ev.node_id, int(ev.cognitive_level))] += 1

        repeated_stuck = [
            (nid, kp, cnt)
            for (nid, kp), cnt in incorrect_by_node_kp.items()
            if cnt >= 3
        ]
        if repeated_stuck:
            repeated_stuck.sort(key=lambda item: (-item[2], item[0], item[1]))
            top_nid, top_kp, top_cnt = repeated_stuck[0]
            flags.append(
                {
                    "code": "repeated_incorrect",
                    "label": "Stuck on concept",
                    "detail": (
                        f"{top_cnt} incorrect attempts on {_resolve_node_title(top_nid, all_meta)} "
                        f"(KP {top_kp}) in the last 7 days."
                    ),
                    "severity": "high",
                    "node_id": top_nid,
                    "kp": top_kp,
                    "incorrect_count": top_cnt,
                }
            )

        # 3. >= 40% hint_assisted ratio (min 4 recent attempts)
        recent_count = len(recent_7d_events)
        if recent_count >= 4:
            hint_cnt = sum(1 for ev in recent_7d_events if bool(ev.hint_assisted))
            hint_ratio = hint_cnt / recent_count
            if hint_ratio >= 0.40:
                hint_pct = float(round_half_up(hint_ratio * 100.0, 1))
                flags.append(
                    {
                        "code": "high_hint_dependency",
                        "label": "High hint reliance",
                        "detail": (
                            f"{format_sa_pct(hint_pct)} of recent attempts ({hint_cnt} of "
                            f"{recent_count}) used hints."
                        ),
                        "severity": "medium",
                        "hint_ratio_pct": hint_pct,
                    }
                )

        # 4. >= 25% FORMAT_INTERCEPT ratio (SA CAPS notation friction)
        if recent_count > 0:
            fmt_cnt = sum(
                1
                for ev in recent_7d_events
                if ev.evaluation_status == EvaluationStatusEnum.FORMAT_INTERCEPT.value
            )
            fmt_ratio = fmt_cnt / recent_count
            if fmt_cnt >= 1 and fmt_ratio >= 0.25:
                fmt_pct = float(round_half_up(fmt_ratio * 100.0, 1))
                flags.append(
                    {
                        "code": "format_intercept_friction",
                        "label": "SA CAPS notation friction",
                        "detail": (
                            f"{format_sa_pct(fmt_pct)} of recent attempts ({fmt_cnt} of "
                            f"{recent_count}) triggered a notation check (e.g. decimal comma or format)."
                        ),
                        "severity": "medium",
                        "format_intercept_pct": fmt_pct,
                    }
                )

        # 5. >= 2 mastered nodes overdue for FIRe spaced review
        overdue_nodes: list[str] = []
        for nid, st in l_states.items():
            is_overdue, _ = _is_mastered_node_overdue(st, now_utc)
            if is_overdue:
                overdue_nodes.append(nid)
        if len(overdue_nodes) >= 2:
            overdue_nodes.sort()
            flags.append(
                {
                    "code": "fire_review_overdue",
                    "label": "FIRe review overdue",
                    "detail": (
                        f"{len(overdue_nodes)} mastered nodes are overdue for FIRe spaced review."
                    ),
                    "severity": "medium",
                    "overdue_count": len(overdue_nodes),
                    "overdue_node_ids": overdue_nodes,
                }
            )

        if flags:
            severity_weight = sum(2 if f["severity"] == "high" else 1 for f in flags)
            needs_attention.append(
                {
                    "learner_id": str(student.id),
                    "display_name": student.display_name,
                    "enrolled_grade": int(student.enrolled_grade),
                    "priority_score": severity_weight,
                    "flag_codes": [f["code"] for f in flags],
                    "flags": flags,
                    "last_active_at": last_active_utc.isoformat() if last_active_utc else None,
                }
            )

    needs_attention.sort(key=lambda item: (-item["priority_score"], item["display_name"]))
    status_order = {"not_started": 0, "partial": 1, "completed": 2}
    door_check_rows.sort(key=lambda r: (status_order[r["status"]], r["display_name"]))

    total_students = len(students)
    completion_rate = (
        float(round_half_up((completed_count / total_students) * 100.0, 1))
        if total_students > 0
        else 0.0
    )
    class_active_min = float(round_half_up(class_capped_ms / 60_000.0, 1))

    top_bottleneck = _compute_top_bottleneck(
        students=students,
        grade_nodes=grade_nodes,
        all_meta=all_meta,
        states_by_learner=states_by_learner,
    )

    return {
        "grade": grade,
        "target_date": door_check_date.isoformat(),
        "timezone": "SAST (UTC+2)",
        "generated_at": now_utc.isoformat(),
        "summary": {
            "total_students": total_students,
            "completed_count": completed_count,
            "partial_count": partial_count,
            "not_started_count": not_started_count,
            "completion_rate_pct": completion_rate,
            "completion_rate_sa": format_sa_pct(completion_rate),
            "class_questions_answered": class_questions,
            "class_xp_earned": class_xp,
            "class_active_minutes": class_active_min,
            "class_active_minutes_sa": format_sa_minutes(class_active_min),
            "needs_attention_count": len(needs_attention),
        },
        "door_check": door_check_rows,
        "needs_attention": needs_attention,
        "top_bottleneck": top_bottleneck,
    }


async def get_mastery_and_trouble_spots(
    db: AsyncSession,
    grade: int = 9,
    *,
    graph: ImmutableCAPSGraph | None = None,
    now: datetime | None = None,
) -> dict[str, Any]:
    """Return macro-strand/exam-paper progress, class-by-node mastery matrix, and IXL-style trouble spots."""
    now_utc = _ensure_utc(now) if now is not None else utc_now()
    cutoff_30d = now_utc - timedelta(days=30)

    grade_nodes, all_meta = await _load_curriculum_catalog(db, grade=grade, graph=graph)
    students = await _load_students(db, grade=grade)
    student_ids = [s.id for s in students]
    all_events = await _load_student_events(db, student_ids)
    states_by_learner = await _load_student_states(db, student_ids)
    unlock_res = await db.execute(
        select(ClassNodeUnlock.node_id).where(
            ClassNodeUnlock.enrolled_grade == grade,
            ClassNodeUnlock.cohort_key == "default",
            ClassNodeUnlock.is_unlocked.is_(True),
        )
    )
    class_unlocked_node_ids = {str(nid) for nid in unlock_res.scalars().all()}

    # Gather 30-day events per (learner, node) and wrong answers per node
    events_30d_by_learner_node: dict[tuple[uuid.UUID, str], list[FSRSReviewEvent]] = defaultdict(list)
    wrong_inputs_by_node: dict[str, Counter[str]] = defaultdict(Counter)
    wrong_learners_by_node_input: dict[tuple[str, str], set[uuid.UUID]] = defaultdict(set)
    events_30d_by_node: dict[str, list[FSRSReviewEvent]] = defaultdict(list)

    for ev in all_events:
        ev_utc = _event_timestamp_utc(ev)
        if cutoff_30d <= ev_utc <= now_utc:
            events_30d_by_learner_node[(ev.learner_id, ev.node_id)].append(ev)
            events_30d_by_node[ev.node_id].append(ev)
            if ev.evaluation_status == EvaluationStatusEnum.INCORRECT.value:
                cleaned = (ev.raw_input or "").strip()
                if cleaned:
                    wrong_inputs_by_node[ev.node_id][cleaned] += 1
                    wrong_learners_by_node_input[(ev.node_id, cleaned)].add(ev.learner_id)

    # Build class-by-node mastery matrix
    node_status_counts: dict[str, Counter[str]] = {n.node_id: Counter() for n in grade_nodes}
    matrix_rows: list[dict[str, Any]] = []

    for student in students:
        l_states = states_by_learner.get(student.id, {})
        cells: dict[str, str] = {}
        learner_mastered = 0

        for node in grade_nodes:
            st = l_states.get(node.node_id)
            recent_node_evs = events_30d_by_learner_node.get((student.id, node.node_id), [])
            incorrect_30d = sum(
                1
                for ev in recent_node_evs
                if ev.evaluation_status == EvaluationStatusEnum.INCORRECT.value
            )

            if st is not None and st.status == NodeStatusEnum.MASTERED.value:
                is_overdue, _ = _is_mastered_node_overdue(st, now_utc)
                cell_status = "due_review" if is_overdue else "mastered"
                learner_mastered += 1
            elif incorrect_30d >= 3:
                cell_status = "struggling"
            elif (st is not None and st.status == NodeStatusEnum.IN_PROGRESS.value) or (
                st is not None
                and st.status == NodeStatusEnum.UNLOCKED.value
                and len(recent_node_evs) > 0
            ):
                cell_status = "in_progress"
            elif st is not None and st.status == NodeStatusEnum.UNLOCKED.value:
                cell_status = "unlocked"
            else:
                cell_status = "locked"

            cells[node.node_id] = cell_status
            node_status_counts[node.node_id][cell_status] += 1

        total_nodes = len(grade_nodes)
        m_pct = (
            float(round_half_up((learner_mastered / total_nodes) * 100.0, 1))
            if total_nodes > 0
            else 0.0
        )
        matrix_rows.append(
            {
                "learner_id": str(student.id),
                "display_name": student.display_name,
                "mastered_count": learner_mastered,
                "total_nodes": total_nodes,
                "mastery_pct": m_pct,
                "mastery_sa": format_sa_pct(m_pct),
                "cells": cells,
            }
        )

    total_students = len(students)
    node_summaries: list[dict[str, Any]] = []
    strand_acc: dict[str, dict[str, Any]] = {}
    paper_acc: dict[int | None, dict[str, Any]] = {}

    for node in grade_nodes:
        counts = node_status_counts[node.node_id]
        mastered_plus_due = counts["mastered"] + counts["due_review"]
        node_mastery_pct = (
            float(round_half_up((mastered_plus_due / total_students) * 100.0, 1))
            if total_students > 0
            else 0.0
        )
        strand_label = get_strand_label(node.macro_strand, grade=node.grade)
        node_summaries.append(
            {
                "node_id": node.node_id,
                "title": node.title,
                "topic": node.topic,
                "macro_strand": node.macro_strand,
                "macro_strand_label": strand_label,
                "strand": strand_label,
                "exam_paper": node.exam_paper,
                "exam_paper_label": _exam_paper_label(node.exam_paper),
                "term": node.term,
                "atp_term": node.atp_term,
                "atp_unit": node.atp_unit,
                "atp_order": node.atp_order,
                "grade": node.grade,
                "mastered_count": counts["mastered"],
                "due_review_count": counts["due_review"],
                "in_progress_count": counts["in_progress"],
                "struggling_count": counts["struggling"],
                "unlocked_count": counts["unlocked"],
                "locked_count": counts["locked"],
                "mastery_pct": node_mastery_pct,
                "mastery_sa": format_sa_pct(node_mastery_pct),
                "teacher_unlocked": node.node_id in class_unlocked_node_ids,
            }
        )

        # Accumulate macro_strand progress
        s_bucket = strand_acc.setdefault(
            node.macro_strand,
            {
                "macro_strand": node.macro_strand,
                "label": strand_label,
                "strand": strand_label,
                "exam_papers": set(),
                "node_count": 0,
                "mastered_cells": 0,
                "due_review_cells": 0,
                "in_progress_cells": 0,
                "struggling_cells": 0,
                "total_cells": 0,
            },
        )
        s_bucket["exam_papers"].add(node.exam_paper)
        s_bucket["node_count"] += 1
        s_bucket["mastered_cells"] += counts["mastered"]
        s_bucket["due_review_cells"] += counts["due_review"]
        s_bucket["in_progress_cells"] += counts["in_progress"]
        s_bucket["struggling_cells"] += counts["struggling"]
        s_bucket["total_cells"] += total_students

        # Accumulate exam_paper progress
        p_bucket = paper_acc.setdefault(
            node.exam_paper,
            {
                "exam_paper": node.exam_paper,
                "label": _exam_paper_label(node.exam_paper),
                "node_count": 0,
                "mastered_cells": 0,
                "due_review_cells": 0,
                "struggling_cells": 0,
                "total_cells": 0,
            },
        )
        p_bucket["node_count"] += 1
        p_bucket["mastered_cells"] += counts["mastered"]
        p_bucket["due_review_cells"] += counts["due_review"]
        p_bucket["struggling_cells"] += counts["struggling"]
        p_bucket["total_cells"] += total_students

    strand_progress: list[dict[str, Any]] = []
    for strand_key in sorted(strand_acc.keys()):
        b = strand_acc[strand_key]
        achieved = b["mastered_cells"] + b["due_review_cells"]
        pct = (
            float(round_half_up((achieved / b["total_cells"]) * 100.0, 1))
            if b["total_cells"] > 0
            else 0.0
        )
        papers = sorted(p for p in b["exam_papers"] if p is not None)
        strand_progress.append(
            {
                "macro_strand": b["macro_strand"],
                "label": b["label"],
                "strand": b["strand"],
                "exam_paper": papers[0] if len(papers) == 1 else None,
                "exam_papers": papers,
                "node_count": b["node_count"],
                "mastered_cells": b["mastered_cells"],
                "due_review_cells": b["due_review_cells"],
                "in_progress_cells": b["in_progress_cells"],
                "struggling_cells": b["struggling_cells"],
                "total_cells": b["total_cells"],
                "mastery_pct": pct,
                "mastery_sa": format_sa_pct(pct),
            }
        )

    exam_paper_progress: list[dict[str, Any]] = []
    for p_key in sorted(paper_acc.keys(), key=lambda x: (x is None, x or 0)):
        b = paper_acc[p_key]
        achieved = b["mastered_cells"] + b["due_review_cells"]
        pct = (
            float(round_half_up((achieved / b["total_cells"]) * 100.0, 1))
            if b["total_cells"] > 0
            else 0.0
        )
        exam_paper_progress.append(
            {
                "exam_paper": b["exam_paper"],
                "label": b["label"],
                "node_count": b["node_count"],
                "mastered_cells": b["mastered_cells"],
                "due_review_cells": b["due_review_cells"],
                "struggling_cells": b["struggling_cells"],
                "total_cells": b["total_cells"],
                "mastery_pct": pct,
                "mastery_sa": format_sa_pct(pct),
            }
        )

    # IXL-style Trouble Spots across the last 30 days
    student_by_id = {s.id: s for s in students}
    trouble_spots: list[dict[str, Any]] = []
    for node_id, node_evs in events_30d_by_node.items():
        per_learner: dict[uuid.UUID, list[FSRSReviewEvent]] = defaultdict(list)
        for ev in node_evs:
            per_learner[ev.learner_id].append(ev)

        stuck_learners: list[dict[str, Any]] = []
        total_incorrect = 0
        for lid, levs in per_learner.items():
            inc_cnt = sum(
                1 for ev in levs if ev.evaluation_status == EvaluationStatusEnum.INCORRECT.value
            )
            total_incorrect += inc_cnt
            l_state = states_by_learner.get(lid, {}).get(node_id)
            is_mastered = l_state is not None and l_state.status == NodeStatusEnum.MASTERED.value
            if inc_cnt >= 3 or (inc_cnt >= 2 and not is_mastered):
                correct_cnt = sum(
                    1
                    for ev in levs
                    if ev.evaluation_status == EvaluationStatusEnum.CORRECT.value
                )
                acc = float(round_half_up((correct_cnt / len(levs)) * 100.0, 1)) if levs else 0.0
                last_ts = max(_event_timestamp_utc(ev) for ev in levs)
                stuck_learners.append(
                    {
                        "learner_id": str(lid),
                        "display_name": student_by_id[lid].display_name,
                        "incorrect_count": inc_cnt,
                        "total_attempts": len(levs),
                        "accuracy_pct": acc,
                        "accuracy_sa": format_sa_pct(acc),
                        "last_attempt_at": last_ts.isoformat(),
                    }
                )

        if not stuck_learners:
            continue

        stuck_learners.sort(key=lambda x: (-x["incorrect_count"], x["display_name"]))
        top_wrong = [
            {
                "raw_input": raw_ans,
                "count": int(cnt),
                "learner_count": len(wrong_learners_by_node_input[(node_id, raw_ans)]),
            }
            for raw_ans, cnt in sorted(
                wrong_inputs_by_node[node_id].items(),
                key=lambda pair: (-pair[1], pair[0]),
            )[:5]
        ]
        meta = all_meta.get(node_id)
        ts_macro_strand = (
            meta.macro_strand if meta else MacroStrandEnum.NUMBERS_ALGEBRA.value
        )
        ts_strand_label = get_strand_label(ts_macro_strand, grade=meta.grade if meta else grade)
        trouble_spots.append(
            {
                "node_id": node_id,
                "title": meta.title if meta else node_id,
                "topic": meta.topic if meta else "Mathematics",
                "macro_strand": ts_macro_strand,
                "macro_strand_label": ts_strand_label,
                "strand": ts_strand_label,
                "atp_term": meta.atp_term if meta else None,
                "atp_unit": meta.atp_unit if meta else None,
                "atp_order": meta.atp_order if meta else None,
                "exam_paper": meta.exam_paper if meta else None,
                "stuck_learners_count": len(stuck_learners),
                "total_incorrect_attempts": total_incorrect,
                "stuck_learners": stuck_learners,
                "common_wrong_answers": top_wrong,
            }
        )

    trouble_spots.sort(
        key=lambda t: (-t["stuck_learners_count"], -t["total_incorrect_attempts"], t["node_id"])
    )

    return {
        "grade": grade,
        "generated_at": now_utc.isoformat(),
        "total_students": total_students,
        "total_nodes": len(grade_nodes),
        "strand_progress": strand_progress,
        "exam_paper_progress": exam_paper_progress,
        "nodes": node_summaries,
        "matrix": matrix_rows,
        "trouble_spots": trouble_spots,
    }


async def get_activity_and_integrity(
    db: AsyncSession,
    days: int = 7,
    grade: int = 9,
    *,
    graph: ImmutableCAPSGraph | None = None,
    now: datetime | None = None,
) -> dict[str, Any]:
    """Compute per-student engagement, Time vs Accuracy quadrants, soft integrity context, and bookwork spot-checks."""
    now_utc = _ensure_utc(now) if now is not None else utc_now()
    now_sast = now_utc.astimezone(SAST_TZ)
    cutoff_utc = now_utc - timedelta(days=days)

    _, all_meta = await _load_curriculum_catalog(db, grade=grade, graph=graph)
    students = await _load_students(db, grade=grade)
    student_ids = [s.id for s in students]
    all_events = await _load_student_events(db, student_ids)

    all_events_by_learner: dict[uuid.UUID, list[FSRSReviewEvent]] = defaultdict(list)
    window_events_by_learner: dict[uuid.UUID, list[FSRSReviewEvent]] = defaultdict(list)
    window_times_by_node: dict[str, list[float]] = defaultdict(list)
    window_learners_by_node: dict[str, set[uuid.UUID]] = defaultdict(set)

    for ev in all_events:
        all_events_by_learner[ev.learner_id].append(ev)
        ev_utc = _event_timestamp_utc(ev)
        if cutoff_utc <= ev_utc <= now_utc:
            window_events_by_learner[ev.learner_id].append(ev)
            secs = _capped_ms(ev.response_time_ms) / 1000.0
            window_times_by_node[ev.node_id].append(secs)
            window_learners_by_node[ev.node_id].add(ev.learner_id)

    # Node benchmark seconds: class median across >= 2 distinct students (>= 3 attempts),
    # otherwise fallback to node target_seconds_per_item or 45 s.
    node_benchmarks: dict[str, float] = {}
    for nid, times in window_times_by_node.items():
        meta = all_meta.get(nid)
        fallback = (
            float(meta.target_seconds_per_item)
            if meta is not None and meta.target_seconds_per_item is not None
            else DEFAULT_TARGET_SECONDS_PER_ITEM
        )
        if len(window_learners_by_node[nid]) >= 2 and len(times) >= 3:
            node_benchmarks[nid] = float(statistics.median(times))
        else:
            node_benchmarks[nid] = fallback

    def _benchmark_for_node(nid: str) -> float:
        if nid in node_benchmarks:
            return node_benchmarks[nid]
        meta = all_meta.get(nid)
        if meta is not None and meta.target_seconds_per_item is not None:
            return float(meta.target_seconds_per_item)
        return DEFAULT_TARGET_SECONDS_PER_ITEM

    quadrant_counts: Counter[str] = Counter()
    learner_rows: list[dict[str, Any]] = []

    for student in students:
        s_all_events = all_events_by_learner.get(student.id, [])
        s_win_events = window_events_by_learner.get(student.id, [])
        s_win_events.sort(key=lambda ev: (_event_timestamp_utc(ev), str(ev.event_id)))

        # SAST daily streak across full learner history
        active_sast_dates: set[date] = set()
        for ev in s_all_events:
            if (ev.xp_awarded or 0) > 0 or ev.evaluation_status == EvaluationStatusEnum.CORRECT.value:
                active_sast_dates.add(_event_timestamp_utc(ev).astimezone(SAST_TZ).date())
        streak_days, streak_freeze_active = compute_streak(active_sast_dates, now_sast.date())

        q_count = len(s_win_events)
        active_days = len(
            {_event_timestamp_utc(ev).astimezone(SAST_TZ).date() for ev in s_win_events}
        )
        capped_ms_sum = sum(_capped_ms(ev.response_time_ms) for ev in s_win_events)
        active_minutes = float(round_half_up(capped_ms_sum / 60_000.0, 1))
        correct_cnt = sum(
            1 for ev in s_win_events if ev.evaluation_status == EvaluationStatusEnum.CORRECT.value
        )
        accuracy_pct = (
            float(round_half_up((correct_cnt / q_count) * 100.0, 1)) if q_count > 0 else None
        )
        hints_used = sum(1 for ev in s_win_events if bool(ev.hint_assisted))
        slip_retries_used = sum(1 for ev in s_win_events if bool(ev.used_slip_retry))
        socratic_retries = sum(
            1
            for ev in s_win_events
            if ev.fsm_state
            in {FSMStateEnum.S1_SOCRATIC_RETRY.value, FSMStateEnum.S2_SOCRATIC_GUIDED.value}
        )
        socratic_recoveries = sum(
            1
            for ev in s_win_events
            if ev.fsm_state == FSMStateEnum.S3_TRANSFER_PROBLEM.value
            and ev.evaluation_status == EvaluationStatusEnum.CORRECT.value
        )

        # Response time vs node class median (or target_seconds_per_item / 45 s)
        item_seconds = [_capped_ms(ev.response_time_ms) / 1000.0 for ev in s_win_events]
        item_benchmarks = [_benchmark_for_node(ev.node_id) for ev in s_win_events]
        median_rt_s = (
            float(round_half_up(statistics.median(item_seconds), 1)) if item_seconds else None
        )
        benchmark_median_s = (
            float(round_half_up(statistics.median(item_benchmarks), 1))
            if item_benchmarks
            else None
        )

        if q_count < 3 or median_rt_s is None or benchmark_median_s is None or accuracy_pct is None:
            quadrant = "insufficient_data"
        else:
            is_fast = median_rt_s <= benchmark_median_s
            is_accurate = accuracy_pct >= 75.0
            if is_fast and is_accurate:
                quadrant = "fluent"
            elif (not is_fast) and is_accurate:
                quadrant = "methodical"
            elif is_fast and (not is_accurate):
                quadrant = "rushing"
            else:
                quadrant = "struggling"

        quadrant_counts[quadrant] += 1

        # Soft AI-use / integrity review indicator (never a hard accusation)
        fast_unassisted_correct = 0
        for ev, secs, bench_s in zip(s_win_events, item_seconds, item_benchmarks, strict=True):
            if (
                ev.evaluation_status == EvaluationStatusEnum.CORRECT.value
                and not bool(ev.hint_assisted)
                and bench_s > 0.0
                and secs < (0.35 * bench_s)
            ):
                fast_unassisted_correct += 1

        batch_entry_bursts = 0
        for idx in range(1, len(s_win_events)):
            prev_ts = _event_timestamp_utc(s_win_events[idx - 1])
            curr_ts = _event_timestamp_utc(s_win_events[idx])
            gap_s = (curr_ts - prev_ts).total_seconds()
            if 0.0 <= gap_s <= BATCH_ENTRY_GAP_SECONDS:
                batch_entry_bursts += 1

        integrity_review_suggested = (
            fast_unassisted_correct >= 3
            and accuracy_pct is not None
            and accuracy_pct >= 85.0
            and hints_used == 0
        )

        integrity_context: str | None = None
        if integrity_review_suggested:
            base_note = (
                f"Suggested for a quick exercise-book verification: {fast_unassisted_correct} "
                f"unassisted correct answers were submitted faster than 35% of the node benchmark "
                f"with {format_sa_pct(accuracy_pct)} accuracy and 0 hints."
            )
            if batch_entry_bursts > 0:
                integrity_context = (
                    f"{base_note} Note: {batch_entry_bursts} rapid consecutive submissions "
                    f"(within 15 s) were observed, which is consistent with paper-first batch entry "
                    f"where learners complete working in their exercise book before typing answers in."
                )
            else:
                integrity_context = (
                    f"{base_note} Ask to glance at the learner's exercise-book working during "
                    f"the next lesson rather than assuming unauthorised assistance."
                )
        elif batch_entry_bursts > 0:
            integrity_context = (
                f"No review suggested. {batch_entry_bursts} rapid consecutive submissions "
                f"(within 15 s) were detected, consistent with paper-first batch entry."
            )

        # Up to 2 recent correct items for next-morning exercise-book verification
        recent_correct = [
            ev
            for ev in reversed(s_win_events)
            if ev.evaluation_status == EvaluationStatusEnum.CORRECT.value
        ][:2]
        bookwork_spot_checks = [
            {
                "node_id": ev.node_id,
                "node_title": _resolve_node_title(ev.node_id, all_meta),
                "topic": _resolve_node_topic(ev.node_id, all_meta),
                "kp": int(ev.cognitive_level),
                "raw_input": ev.raw_input,
                "response_time_s": float(round_half_up(_capped_ms(ev.response_time_ms) / 1000.0, 1)),
                "response_time_sa": format_sa_seconds(_capped_ms(ev.response_time_ms) / 1000.0),
                "timestamp": _event_timestamp_utc(ev).isoformat(),
            }
            for ev in recent_correct
        ]

        learner_rows.append(
            {
                "learner_id": str(student.id),
                "display_name": student.display_name,
                "enrolled_grade": int(student.enrolled_grade),
                "active_minutes": active_minutes,
                "active_minutes_sa": format_sa_minutes(active_minutes),
                "active_days": active_days,
                "streak_days": streak_days,
                "streak_freeze_active": streak_freeze_active,
                "questions_answered": q_count,
                "correct_count": correct_cnt,
                "accuracy_pct": accuracy_pct,
                "accuracy_sa": format_sa_pct(accuracy_pct),
                "hints_used": hints_used,
                "slip_retries_used": slip_retries_used,
                "socratic_retries": socratic_retries,
                "socratic_recoveries": socratic_recoveries,
                "median_response_time_s": median_rt_s,
                "median_response_time_sa": format_sa_seconds(median_rt_s),
                "benchmark_median_time_s": benchmark_median_s,
                "benchmark_median_time_sa": format_sa_seconds(benchmark_median_s),
                "quadrant": quadrant,
                "integrity_review_suggested": integrity_review_suggested,
                "fast_unassisted_correct_count": fast_unassisted_correct,
                "batch_entry_bursts": batch_entry_bursts,
                "integrity_context": integrity_context,
                "bookwork_spot_checks": bookwork_spot_checks,
            }
        )

    return {
        "grade": grade,
        "days": days,
        "timezone": "SAST (UTC+2)",
        "generated_at": now_utc.isoformat(),
        "total_students": len(students),
        "quadrant_summary": {
            "fluent": quadrant_counts["fluent"],
            "methodical": quadrant_counts["methodical"],
            "rushing": quadrant_counts["rushing"],
            "struggling": quadrant_counts["struggling"],
            "insufficient_data": quadrant_counts["insufficient_data"],
        },
        "integrity_review_count": sum(
            1 for r in learner_rows if r["integrity_review_suggested"]
        ),
        "learners": learner_rows,
    }


_LEADERBOARD_WINDOW_SPEC: dict[str, tuple[str, int, str]] = {
    "week": ("weekly", 7, "xp"),
    "weekly": ("weekly", 7, "xp"),
    "term": ("term", 90, "mastered_nodes"),
    "year": ("year", 365, "mastered_nodes"),
}

_LEADERBOARD_SORT_ALIASES: dict[str, str] = {
    "mastered_nodes": "mastered_nodes",
    "socratic_recoveries": "socratic_recoveries",
    "streak_days": "streak_days",
    "daily_streak": "streak_days",
    "xp": "xp",
}


def _resolve_leaderboard_window_and_sort(
    window: str,
    sort_by: str | None = None,
    rank_by: str | None = None,
) -> tuple[str, int, str]:
    """Resolve canonical window ('weekly'|'term'|'year'), window_days, and effective sort key."""
    if window not in _LEADERBOARD_WINDOW_SPEC:
        raise ValueError(
            f"Unsupported leaderboard window '{window}'; expected 'weekly', 'term', or 'year'."
        )
    canonical_window, window_days, default_sort = _LEADERBOARD_WINDOW_SPEC[window]
    explicit_sort = rank_by if rank_by is not None else sort_by
    if explicit_sort is None:
        effective_sort = default_sort
    else:
        if explicit_sort not in _LEADERBOARD_SORT_ALIASES:
            raise ValueError(
                f"Unsupported sort_by '{explicit_sort}'; expected one of "
                f"{sorted(_LEADERBOARD_SORT_ALIASES)}."
            )
        effective_sort = _LEADERBOARD_SORT_ALIASES[explicit_sort]
    return canonical_window, window_days, effective_sort


def _leaderboard_sort_key(entry: dict[str, Any], effective_sort: str) -> tuple:
    """Deterministic tie-breaking key matching pedagogical defaults per window and sort option."""
    acc_key = float(entry["accuracy"]) if entry["accuracy"] is not None else -1.0
    if effective_sort == "xp":
        return (
            -int(entry["xp"]),
            -int(entry["mastered_nodes"]),
            -acc_key,
            -int(entry["streak_days"]),
            entry["display_name"],
        )
    if effective_sort == "mastered_nodes":
        return (
            -int(entry["mastered_nodes"]),
            -int(entry["xp"]),
            -acc_key,
            -int(entry["streak_days"]),
            entry["display_name"],
        )
    if effective_sort == "socratic_recoveries":
        return (
            -int(entry["socratic_recoveries"]),
            -int(entry["mastered_nodes"]),
            -int(entry["xp"]),
            -acc_key,
            -int(entry["streak_days"]),
            entry["display_name"],
        )
    return (
        -int(entry["streak_days"]),
        -int(entry["mastered_nodes"]),
        -int(entry["xp"]),
        -acc_key,
        entry["display_name"],
    )


async def _compute_ranked_student_entries(
    db: AsyncSession,
    *,
    window_days: int,
    effective_sort: str,
    grade: int,
    now_utc: datetime,
) -> list[dict[str, Any]]:
    """Compute ranked student-only leaderboard entries for a grade and time window."""
    now_sast = now_utc.astimezone(SAST_TZ)
    cutoff_utc = now_utc - timedelta(days=window_days)

    students = await _load_students(db, grade=grade)
    student_ids = [s.id for s in students]
    all_events = await _load_student_events(db, student_ids)
    states_by_learner = await _load_student_states(db, student_ids)

    all_events_by_learner: dict[uuid.UUID, list[FSRSReviewEvent]] = defaultdict(list)
    for ev in all_events:
        all_events_by_learner[ev.learner_id].append(ev)

    entries: list[dict[str, Any]] = []
    for student in students:
        s_events = all_events_by_learner.get(student.id, [])
        l_states = states_by_learner.get(student.id, {})

        active_sast_dates: set[date] = set()
        window_xp = 0
        window_questions = 0
        window_correct = 0
        window_socratic_recoveries = 0

        for ev in s_events:
            ev_utc = _event_timestamp_utc(ev)
            if (ev.xp_awarded or 0) > 0 or ev.evaluation_status == EvaluationStatusEnum.CORRECT.value:
                active_sast_dates.add(ev_utc.astimezone(SAST_TZ).date())
            if cutoff_utc <= ev_utc <= now_utc:
                window_questions += 1
                window_xp += int(ev.xp_awarded or 0)
                if ev.evaluation_status == EvaluationStatusEnum.CORRECT.value:
                    window_correct += 1
                if (
                    ev.fsm_state == FSMStateEnum.S3_TRANSFER_PROBLEM.value
                    and ev.evaluation_status == EvaluationStatusEnum.CORRECT.value
                ):
                    window_socratic_recoveries += 1

        streak_days, streak_freeze_active = compute_streak(active_sast_dates, now_sast.date())
        mastered_nodes = sum(
            1 for st in l_states.values() if st.status == NodeStatusEnum.MASTERED.value
        )
        mastered_in_window = sum(
            1
            for st in l_states.values()
            if st.status == NodeStatusEnum.MASTERED.value
            and st.last_reviewed_at is not None
            and cutoff_utc <= _ensure_utc(st.last_reviewed_at) <= now_utc
        )
        accuracy_pct = (
            float(round_half_up((window_correct / window_questions) * 100.0, 1))
            if window_questions > 0
            else None
        )

        entries.append(
            {
                "learner_id": str(student.id),
                "display_name": student.display_name,
                "enrolled_grade": int(student.enrolled_grade),
                "mastered_nodes": mastered_nodes,
                "mastered_nodes_in_window": mastered_in_window,
                "socratic_recoveries": window_socratic_recoveries,
                "streak_days": streak_days,
                "daily_streak": streak_days,
                "streak_freeze_active": streak_freeze_active,
                "xp": window_xp,
                "xp_sa": format_sa_thousands(window_xp, decimal_places=0),
                "total_xp": int(student.total_xp or 0),
                "questions_answered": window_questions,
                "accuracy": accuracy_pct,
                "accuracy_sa": format_sa_pct(accuracy_pct),
            }
        )

    entries.sort(key=lambda e: _leaderboard_sort_key(e, effective_sort))
    for rank_idx, entry in enumerate(entries, start=1):
        entry["rank"] = rank_idx
    return entries


async def get_educator_leaderboard(
    db: AsyncSession,
    window: str = "weekly",
    sort_by: str | None = None,
    grade: int = 9,
    *,
    rank_by: str | None = None,
    graph: ImmutableCAPSGraph | None = None,
    now: datetime | None = None,
) -> dict[str, Any]:
    """Rank the full student roster across weekly (7d), term (90d), or year (365d) windows."""
    canonical_window, window_days, effective_sort = _resolve_leaderboard_window_and_sort(
        window, sort_by=sort_by, rank_by=rank_by
    )
    now_utc = _ensure_utc(now) if now is not None else utc_now()
    entries = await _compute_ranked_student_entries(
        db,
        window_days=window_days,
        effective_sort=effective_sort,
        grade=grade,
        now_utc=now_utc,
    )

    return {
        "grade": grade,
        "window": canonical_window,
        "window_days": window_days,
        "sort_by": effective_sort,
        "generated_at": now_utc.isoformat(),
        "total_students": len(entries),
        "entries": entries,
    }


async def get_learner_leaderboard(
    db: AsyncSession,
    learner_id: uuid.UUID,
    window: str = "weekly",
    sort_by: str | None = None,
    *,
    rank_by: str | None = None,
    grade: int | None = None,
    now: datetime | None = None,
) -> dict[str, Any]:
    """Return Top 5 student-only standings plus private personal_standing for the authenticated learner."""
    canonical_window, window_days, effective_sort = _resolve_leaderboard_window_and_sort(
        window, sort_by=sort_by, rank_by=rank_by
    )
    now_utc = _ensure_utc(now) if now is not None else utc_now()

    profile = await db.get(Profile, learner_id)
    effective_grade = (
        int(grade)
        if grade is not None
        else (int(profile.enrolled_grade) if profile is not None else 9)
    )

    all_entries = await _compute_ranked_student_entries(
        db,
        window_days=window_days,
        effective_sort=effective_sort,
        grade=effective_grade,
        now_utc=now_utc,
    )

    learner_id_str = str(learner_id)
    my_entry = next((e for e in all_entries if e["learner_id"] == learner_id_str), None)

    if my_entry is not None:
        my_rank: int | None = int(my_entry["rank"])
        my_mastered = int(my_entry["mastered_nodes"])
        my_xp = int(my_entry["xp"])
        my_accuracy: float | None = my_entry["accuracy"]
        in_top_5 = my_rank <= 5
    else:
        # Privately compute standing metrics even if caller is outside the student cohort
        cutoff_utc = now_utc - timedelta(days=window_days)
        ev_rows = list(
            (
                await db.execute(
                    select(FSRSReviewEvent).where(FSRSReviewEvent.learner_id == learner_id)
                )
            )
            .scalars()
            .all()
        )
        st_rows = list(
            (
                await db.execute(
                    select(LearnerNodeState).where(LearnerNodeState.learner_id == learner_id)
                )
            )
            .scalars()
            .all()
        )
        my_rank = None
        my_mastered = sum(1 for st in st_rows if st.status == NodeStatusEnum.MASTERED.value)
        win_evs = [
            ev for ev in ev_rows if cutoff_utc <= _event_timestamp_utc(ev) <= now_utc
        ]
        my_xp = sum(int(ev.xp_awarded or 0) for ev in win_evs)
        win_correct = sum(
            1 for ev in win_evs if ev.evaluation_status == EvaluationStatusEnum.CORRECT.value
        )
        my_accuracy = (
            float(round_half_up((win_correct / len(win_evs)) * 100.0, 1))
            if win_evs
            else None
        )
        in_top_5 = False

    if in_top_5 or len(all_entries) < 5:
        nodes_behind_top_5 = 0
        xp_behind_top_5 = 0
    else:
        fifth = all_entries[4]
        nodes_behind_top_5 = max(0, int(fifth["mastered_nodes"]) - my_mastered)
        xp_behind_top_5 = max(0, int(fifth["xp"]) - my_xp)

    top_5_entries = [
        {
            "rank": int(entry["rank"]),
            "display_name": entry["display_name"],
            "mastered_nodes": int(entry["mastered_nodes"]),
            "xp": int(entry["xp"]),
            "xp_sa": entry["xp_sa"],
            "accuracy": entry["accuracy"],
            "accuracy_sa": entry["accuracy_sa"],
            "streak_days": int(entry["streak_days"]),
            "daily_streak": int(entry["daily_streak"]),
            "socratic_recoveries": int(entry["socratic_recoveries"]),
            "is_current_learner": entry["learner_id"] == learner_id_str,
        }
        for entry in all_entries[:5]
    ]

    return {
        "grade": effective_grade,
        "window": canonical_window,
        "window_days": window_days,
        "sort_by": effective_sort,
        "generated_at": now_utc.isoformat(),
        "total_students": len(all_entries),
        "entries": top_5_entries,
        "personal_standing": {
            "rank": my_rank,
            "mastered_nodes": my_mastered,
            "xp": my_xp,
            "accuracy": my_accuracy,
            "nodes_behind_top_5": nodes_behind_top_5,
            "xp_behind_top_5": xp_behind_top_5,
            "in_top_5": in_top_5,
        },
    }


def _compose_parent_email(
    *,
    profile: Profile,
    days: int,
    questions_answered: int,
    accuracy_pct: float | None,
    active_minutes: float,
    xp_earned: int,
    streak_days: int,
    mastered_titles: list[str],
    practised_titles: list[str],
    overdue_count: int,
) -> dict[str, str]:
    """Compose an email-ready parent summary in SA English with decimal commas."""
    first_name = (profile.display_name or "your child").strip().split()[0]
    accuracy_text = format_sa_pct(accuracy_pct) if accuracy_pct is not None else "no scored items yet"
    minutes_text = format_sa_thousands(active_minutes, decimal_places=1)
    xp_text = format_sa_thousands(xp_earned, decimal_places=0)
    total_xp_text = format_sa_thousands(int(profile.total_xp or 0), decimal_places=0)

    subject = (
        f"Harvest Combined School — Grade {profile.enrolled_grade} Mathematics Progress Update "
        f"for {profile.display_name}"
    )

    lines: list[str] = [
        "Dear Parent / Guardian,",
        "",
        (
            f"Here is a brief update on {profile.display_name}'s Grade {profile.enrolled_grade} "
            f"Mathematics practice on the Harvest Combined School Axiom programme over the "
            f"last {days} days."
        ),
        "",
        f"Recent Practice Summary (Last {days} Days):",
        f"- Questions practised: {format_sa_thousands(questions_answered, decimal_places=0)}",
        f"- Accuracy: {accuracy_text}",
        f"- Active practice time: {minutes_text} minutes",
        f"- XP earned: {xp_text} XP (Total programme XP: {total_xp_text} XP)",
        f"- Current SAST study streak: {streak_days} day{'s' if streak_days != 1 else ''}",
        f"- CAPS topics mastered to date: {format_sa_thousands(len(mastered_titles), decimal_places=0)}",
    ]

    if practised_titles:
        top_topics = ", ".join(practised_titles[:4])
        lines.append(f"- Recent focus areas: {top_topics}")

    lines.append("")
    if questions_answered == 0:
        lines.append(
            f"{first_name} has not logged practice on Axiom during the past {days} days. "
            "Please help set aside 15 to 20 minutes this evening to practise and record "
            "clear step-by-step exercise-book working."
        )
    elif accuracy_pct is not None and accuracy_pct >= 75.0:
        lines.append(
            f"{first_name} is making steady progress and working accurately. "
            "Please encourage them to continue showing full step-by-step working in their "
            "Mathematics exercise book for every question, as neat exercise-book working "
            "builds strong exam habits."
        )
    else:
        lines.append(
            f"{first_name} has been putting in effort, though some recent concepts still need "
            "consolidation. Please ask them to walk you through two questions in their "
            "Mathematics exercise book so we can check each written step together in class."
        )

    if overdue_count >= 2:
        lines.append(
            f"Note: {first_name} also has {overdue_count} previously mastered CAPS topics due "
            "for a short FIRe spaced review to keep those skills sharp."
        )

    lines.extend(
        [
            "",
            "Please reply to this email if you have any questions or would like to organise a brief chat.",
            "",
            "Kind regards,",
            "Mathematics Department",
            "Harvest Combined School",
        ]
    )

    return {
        "channel": "email",
        "subject": subject,
        "body": "\n".join(lines),
    }


async def get_learner_detail_and_parent_email(
    db: AsyncSession,
    learner_id: uuid.UUID,
    days: int = 7,
    *,
    graph: ImmutableCAPSGraph | None = None,
    now: datetime | None = None,
) -> dict[str, Any] | None:
    """Return full learner detail, overrides, 60-item attempt timeline, and email-ready parent summary."""
    profile = await db.get(Profile, learner_id)
    if profile is None:
        return None

    now_utc = _ensure_utc(now) if now is not None else utc_now()
    now_sast = now_utc.astimezone(SAST_TZ)
    cutoff_utc = now_utc - timedelta(days=days)

    _, all_meta = await _load_curriculum_catalog(
        db, grade=int(profile.enrolled_grade), graph=graph
    )

    states_res = await db.execute(
        select(LearnerNodeState).where(LearnerNodeState.learner_id == learner_id)
    )
    states = list(states_res.scalars().all())

    ov_res = await db.execute(
        select(LearnerStrandOverride)
        .where(LearnerStrandOverride.learner_id == learner_id)
        .order_by(LearnerStrandOverride.macro_strand)
    )
    overrides = list(ov_res.scalars().all())

    events_res = await db.execute(
        select(FSRSReviewEvent)
        .where(FSRSReviewEvent.learner_id == learner_id)
        .order_by(FSRSReviewEvent.client_timestamp.desc(), FSRSReviewEvent.event_id.desc())
    )
    all_events_desc = list(events_res.scalars().all())

    active_sast_dates: set[date] = set()
    win_events: list[FSRSReviewEvent] = []
    for ev in all_events_desc:
        ev_utc = _event_timestamp_utc(ev)
        if (ev.xp_awarded or 0) > 0 or ev.evaluation_status == EvaluationStatusEnum.CORRECT.value:
            active_sast_dates.add(ev_utc.astimezone(SAST_TZ).date())
        if cutoff_utc <= ev_utc <= now_utc:
            win_events.append(ev)

    streak_days, streak_freeze_active = compute_streak(active_sast_dates, now_sast.date())

    q_count = len(win_events)
    correct_cnt = sum(
        1 for ev in win_events if ev.evaluation_status == EvaluationStatusEnum.CORRECT.value
    )
    accuracy_pct = (
        float(round_half_up((correct_cnt / q_count) * 100.0, 1)) if q_count > 0 else None
    )
    xp_earned = sum(int(ev.xp_awarded or 0) for ev in win_events)
    capped_ms_sum = sum(_capped_ms(ev.response_time_ms) for ev in win_events)
    active_minutes = float(round_half_up(capped_ms_sum / 60_000.0, 1))
    active_days = len({_event_timestamp_utc(ev).astimezone(SAST_TZ).date() for ev in win_events})
    hints_used = sum(1 for ev in win_events if bool(ev.hint_assisted))
    slip_retries_used = sum(1 for ev in win_events if bool(ev.used_slip_retry))
    format_intercepts = sum(
        1
        for ev in win_events
        if ev.evaluation_status == EvaluationStatusEnum.FORMAT_INTERCEPT.value
    )
    socratic_recoveries = sum(
        1
        for ev in win_events
        if ev.fsm_state == FSMStateEnum.S3_TRANSFER_PROBLEM.value
        and ev.evaluation_status == EvaluationStatusEnum.CORRECT.value
    )

    mastered_nodes: list[dict[str, Any]] = []
    overdue_count = 0
    for st in states:
        if st.status != NodeStatusEnum.MASTERED.value:
            continue
        is_overdue, retrievability = _is_mastered_node_overdue(st, now_utc)
        if is_overdue:
            overdue_count += 1
        meta = all_meta.get(st.node_id)
        m_macro = meta.macro_strand if meta else MacroStrandEnum.NUMBERS_ALGEBRA.value
        m_grade = meta.grade if meta else int(profile.enrolled_grade)
        m_strand_label = get_strand_label(m_macro, grade=m_grade)
        mastered_nodes.append(
            {
                "node_id": st.node_id,
                "title": meta.title if meta else st.node_id,
                "topic": meta.topic if meta else "Mathematics",
                "macro_strand": m_macro,
                "macro_strand_label": m_strand_label,
                "strand": m_strand_label,
                "atp_term": meta.atp_term if meta else None,
                "atp_unit": meta.atp_unit if meta else None,
                "atp_order": meta.atp_order if meta else None,
                "grade": m_grade,
                "last_reviewed_at": (
                    _ensure_utc(st.last_reviewed_at).isoformat()
                    if st.last_reviewed_at is not None
                    else None
                ),
                "next_due_at": (
                    _ensure_utc(st.next_due_at).isoformat()
                    if st.next_due_at is not None
                    else None
                ),
                "retrievability": retrievability,
                "is_overdue": is_overdue,
            }
        )
    mastered_nodes.sort(
        key=lambda m: get_atp_sort_key(
            m["node_id"],
            grade=m["grade"],
            term=m["atp_term"],
            display_order=m["atp_order"],
        )
    )

    override_rows = [
        {
            "macro_strand": ov.macro_strand,
            "macro_strand_label": get_strand_label(
                ov.macro_strand, grade=int(profile.enrolled_grade)
            ),
            "strand": get_strand_label(
                ov.macro_strand, grade=int(profile.enrolled_grade)
            ),
            "override_max_grade": int(ov.override_max_grade),
            "granted_by_teacher_id": str(ov.granted_by_teacher_id),
            "updated_at": _ensure_utc(ov.updated_at).isoformat(),
        }
        for ov in overrides
    ]

    recent_timeline: list[dict[str, Any]] = []
    for ev in all_events_desc[:60]:
        ev_utc = _event_timestamp_utc(ev)
        ev_sast = ev_utc.astimezone(SAST_TZ)
        rt_s = float(round_half_up(_capped_ms(ev.response_time_ms) / 1000.0, 1))
        recent_timeline.append(
            {
                "event_id": str(ev.event_id),
                "timestamp": ev_utc.isoformat(),
                "timestamp_sast": ev_sast.strftime("%Y-%m-%d %H:%M SAST"),
                "node_id": ev.node_id,
                "node_title": _resolve_node_title(ev.node_id, all_meta),
                "topic": _resolve_node_topic(ev.node_id, all_meta),
                "kp": int(ev.cognitive_level),
                "fsm_state": ev.fsm_state,
                "evaluation_status": ev.evaluation_status,
                "raw_input": ev.raw_input,
                "xp_awarded": int(ev.xp_awarded or 0),
                "hint_assisted": bool(ev.hint_assisted),
                "used_slip_retry": bool(ev.used_slip_retry),
                "response_time_ms": int(ev.response_time_ms or 0),
                "response_time_s": rt_s,
                "response_time_sa": format_sa_seconds(rt_s),
            }
        )

    practised_titles: list[str] = []
    seen_titles: set[str] = set()
    for ev in win_events:
        title = _resolve_node_title(ev.node_id, all_meta)
        if title not in seen_titles:
            seen_titles.add(title)
            practised_titles.append(title)

    parent_email = _compose_parent_email(
        profile=profile,
        days=days,
        questions_answered=q_count,
        accuracy_pct=accuracy_pct,
        active_minutes=active_minutes,
        xp_earned=xp_earned,
        streak_days=streak_days,
        mastered_titles=[m["title"] for m in mastered_nodes],
        practised_titles=practised_titles,
        overdue_count=overdue_count,
    )

    return {
        "profile": {
            "learner_id": str(profile.id),
            "display_name": profile.display_name,
            "email": profile.email,
            "role": profile.role,
            "enrolled_grade": int(profile.enrolled_grade),
            "total_xp": int(profile.total_xp or 0),
            "total_xp_sa": format_sa_thousands(int(profile.total_xp or 0), decimal_places=0),
            "placement_completed": bool(profile.placement_completed),
            "created_at": _ensure_utc(profile.created_at).isoformat(),
        },
        "window_days": days,
        "summary": {
            "questions_answered": q_count,
            "correct_count": correct_cnt,
            "accuracy_pct": accuracy_pct,
            "accuracy_sa": format_sa_pct(accuracy_pct),
            "xp_earned": xp_earned,
            "xp_earned_sa": format_sa_thousands(xp_earned, decimal_places=0),
            "active_minutes": active_minutes,
            "active_minutes_sa": format_sa_minutes(active_minutes),
            "active_days": active_days,
            "streak_days": streak_days,
            "streak_freeze_active": streak_freeze_active,
            "hints_used": hints_used,
            "slip_retries_used": slip_retries_used,
            "format_intercepts": format_intercepts,
            "socratic_recoveries": socratic_recoveries,
            "mastered_nodes_count": len(mastered_nodes),
            "overdue_fire_reviews_count": overdue_count,
        },
        "mastered_nodes": mastered_nodes,
        "strand_overrides": override_rows,
        "recent_timeline": recent_timeline,
        "parent_email": parent_email,
    }
