"""SQLAlchemy 2.0 Declarative ORM models for the 8 Axiom PostgreSQL tables."""

import uuid
from datetime import datetime, timedelta
from enum import StrEnum
from typing import Any

from sqlalchemy import (
    JSON,
    Boolean,
    CheckConstraint,
    DateTime,
    Float,
    ForeignKey,
    Index,
    Integer,
    SmallInteger,
    String,
    Text,
    Uuid,
    false,
    true,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

from app.core.clock import get_utc_now


def utc_now() -> datetime:
    """Return timezone-aware current UTC timestamp."""
    return get_utc_now()


def default_session_expiry() -> datetime:
    """Return timezone-aware UTC timestamp 24 hours in the future."""
    return utc_now() + timedelta(hours=24)


JSONVariant = JSON().with_variant(JSONB(), "postgresql")


class PhaseEnum(StrEnum):
    """CAPS schooling phase."""

    INTERMEDIATE = "INTERMEDIATE"  # Grades 4-6
    SENIOR = "SENIOR"  # Grades 7-9
    FET = "FET"  # Grades 10-12


class MacroStrandEnum(StrEnum):
    """Six canonical cross-phase curriculum strands (Grades 4-12)."""

    NUMBERS_ALGEBRA = "NUMBERS_ALGEBRA"
    FUNCTIONS_PATTERNS_CALCULUS = "FUNCTIONS_PATTERNS_CALCULUS"
    EUCLIDEAN_GEOMETRY_MEASUREMENT = "EUCLIDEAN_GEOMETRY_MEASUREMENT"
    TRIGONOMETRY_ANALYTICAL = "TRIGONOMETRY_ANALYTICAL"
    FINANCE = "FINANCE"
    DATA_STATISTICS_PROBABILITY = "DATA_STATISTICS_PROBABILITY"


class AssessmentModalityEnum(StrEnum):
    """Assessment generation and grading modality."""

    SYMPY_SYMBOLIC = "SYMPY_SYMBOLIC"
    SYMPY_NUMERIC = "SYMPY_NUMERIC"
    VISUAL_PARAMETRIC_JSON = "VISUAL_PARAMETRIC_JSON"
    EUCLIDEAN_INLINE_PROOF = "EUCLIDEAN_INLINE_PROOF"
    CONCEPTUAL_MC = "CONCEPTUAL_MC"


class EdgeTypeEnum(StrEnum):
    """Curriculum edge origin type."""

    INTRA_PHASE = "INTRA_PHASE"
    BRIDGE = "BRIDGE"


class NodeStatusEnum(StrEnum):
    """Learner mastery status on a single curriculum node."""

    LOCKED = "LOCKED"
    UNLOCKED = "UNLOCKED"
    IN_PROGRESS = "IN_PROGRESS"
    MASTERED = "MASTERED"


class PlacementStatusEnum(StrEnum):
    """Diagnostic placement session lifecycle state."""

    IN_PROGRESS = "IN_PROGRESS"
    COMPLETED = "COMPLETED"


class FSMStateEnum(StrEnum):
    """Productive Perseverance Finite State Machine states."""

    S0_ACTIVE = "S0_ACTIVE"
    S1_SOCRATIC_RETRY = "S1_SOCRATIC_RETRY"
    S2_SOCRATIC_GUIDED = "S2_SOCRATIC_GUIDED"
    S3_TRANSFER_PROBLEM = "S3_TRANSFER_PROBLEM"
    S4_DOWNGRADE_L1 = "S4_DOWNGRADE_L1"
    S5_PREREQ_REGRESS = "S5_PREREQ_REGRESS"
    COMPLETED = "COMPLETED"


class EvaluationStatusEnum(StrEnum):
    """Server-side answer evaluation result."""

    CORRECT = "CORRECT"
    INCORRECT = "INCORRECT"
    FORMAT_INTERCEPT = "FORMAT_INTERCEPT"


class Base(DeclarativeBase):
    """Declarative base for all Axiom ORM models."""


class Profile(Base):
    """1. Learner Profiles (includes enrolled_grade for Enrolled Grade Ceiling enforcement)."""

    __tablename__ = "profiles"
    __table_args__ = (
        CheckConstraint("enrolled_grade BETWEEN 4 AND 12", name="ck_profiles_enrolled_grade"),
        CheckConstraint("total_xp >= 0", name="ck_profiles_total_xp"),
    )

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    display_name: Mapped[str] = mapped_column(Text, nullable=False)
    enrolled_grade: Mapped[int] = mapped_column(SmallInteger, nullable=False)
    total_xp: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    placement_completed: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    email: Mapped[str | None] = mapped_column(
        String(255), nullable=True, unique=True, index=True, default=None
    )
    google_sub: Mapped[str | None] = mapped_column(
        String(255), nullable=True, unique=True, index=True, default=None
    )
    role: Mapped[str] = mapped_column(
        String(32), nullable=False, default="student", server_default="student"
    )
    cohort_key: Mapped[str | None] = mapped_column(
        String(64), nullable=True, default=None
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=utc_now
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=utc_now, onupdate=utc_now
    )


class CurriculumNode(Base):
    """2. Static 605-Node Curriculum Catalog."""

    __tablename__ = "curriculum_nodes"
    __table_args__ = (
        CheckConstraint("grade BETWEEN 4 AND 12", name="ck_curriculum_nodes_grade"),
        CheckConstraint(
            "phase IN ('INTERMEDIATE', 'SENIOR', 'FET')",
            name="ck_curriculum_nodes_phase",
        ),
        CheckConstraint(
            "macro_strand IN ("
            "'NUMBERS_ALGEBRA', "
            "'FUNCTIONS_PATTERNS_CALCULUS', "
            "'EUCLIDEAN_GEOMETRY_MEASUREMENT', "
            "'TRIGONOMETRY_ANALYTICAL', "
            "'FINANCE', "
            "'DATA_STATISTICS_PROBABILITY'"
            ")",
            name="ck_curriculum_nodes_macro_strand",
        ),
        CheckConstraint(
            "exam_paper IS NULL OR exam_paper IN (1, 2)",
            name="ck_curriculum_nodes_exam_paper",
        ),
        CheckConstraint(
            "assessment_modality IN ("
            "'SYMPY_SYMBOLIC', "
            "'SYMPY_NUMERIC', "
            "'VISUAL_PARAMETRIC_JSON', "
            "'EUCLIDEAN_INLINE_PROOF', "
            "'CONCEPTUAL_MC'"
            ")",
            name="ck_curriculum_nodes_modality",
        ),
    )

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    grade: Mapped[int] = mapped_column(SmallInteger, nullable=False)
    phase: Mapped[str] = mapped_column(String(32), nullable=False)
    topic: Mapped[str] = mapped_column(Text, nullable=False)
    macro_strand: Mapped[str] = mapped_column(String(64), nullable=False)
    exam_paper: Mapped[int | None] = mapped_column(SmallInteger, nullable=True)
    micro_concept: Mapped[str] = mapped_column(Text, nullable=False)
    assessment_modality: Mapped[str] = mapped_column(String(64), nullable=False)


class CurriculumEdge(Base):
    """3. Normalized Directed Curriculum Edges (Merged via Set Union)."""

    __tablename__ = "curriculum_edges"
    __table_args__ = (
        CheckConstraint(
            "edge_type IN ('INTRA_PHASE', 'BRIDGE')",
            name="ck_curriculum_edges_edge_type",
        ),
        CheckConstraint(
            "implicit_weight >= 0.0 AND implicit_weight <= 1.0",
            name="ck_curriculum_edges_implicit_weight",
        ),
        CheckConstraint(
            "prerequisite_id <> target_id",
            name="ck_curriculum_edges_no_self_loop",
        ),
    )

    prerequisite_id: Mapped[str] = mapped_column(
        String(64),
        ForeignKey("curriculum_nodes.id", ondelete="CASCADE"),
        primary_key=True,
    )
    target_id: Mapped[str] = mapped_column(
        String(64),
        ForeignKey("curriculum_nodes.id", ondelete="CASCADE"),
        primary_key=True,
    )
    edge_type: Mapped[str] = mapped_column(String(32), nullable=False)
    implicit_weight: Mapped[float] = mapped_column(Float, nullable=False, default=1.0)


class LearnerStrandOverride(Base):
    """4. Teacher Grade-Ceiling Overrides (Per Learner and Macro-Strand)."""

    __tablename__ = "learner_strand_overrides"
    __table_args__ = (
        CheckConstraint(
            "macro_strand IN ("
            "'NUMBERS_ALGEBRA', "
            "'FUNCTIONS_PATTERNS_CALCULUS', "
            "'EUCLIDEAN_GEOMETRY_MEASUREMENT', "
            "'TRIGONOMETRY_ANALYTICAL', "
            "'FINANCE', "
            "'DATA_STATISTICS_PROBABILITY'"
            ")",
            name="ck_strand_overrides_macro_strand",
        ),
        CheckConstraint(
            "override_max_grade BETWEEN 4 AND 12",
            name="ck_strand_overrides_max_grade",
        ),
    )

    learner_id: Mapped[uuid.UUID] = mapped_column(
        Uuid,
        ForeignKey("profiles.id", ondelete="CASCADE"),
        primary_key=True,
    )
    macro_strand: Mapped[str] = mapped_column(String(64), primary_key=True)
    override_max_grade: Mapped[int] = mapped_column(SmallInteger, nullable=False)
    granted_by_teacher_id: Mapped[uuid.UUID] = mapped_column(Uuid, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=utc_now, onupdate=utc_now
    )


class PlacementSession(Base):
    """5. Multi-Strand Diagnostic Placement Sessions."""

    __tablename__ = "placement_sessions"
    __table_args__ = (
        CheckConstraint(
            "status IN ('IN_PROGRESS', 'COMPLETED')",
            name="ck_placement_sessions_status",
        ),
        CheckConstraint(
            "questions_asked BETWEEN 0 AND 24",
            name="ck_placement_sessions_questions_asked",
        ),
    )

    session_id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    learner_id: Mapped[uuid.UUID] = mapped_column(
        Uuid,
        ForeignKey("profiles.id", ondelete="CASCADE"),
        nullable=False,
    )
    status: Mapped[str] = mapped_column(
        String(32), nullable=False, default=PlacementStatusEnum.IN_PROGRESS.value
    )
    questions_asked: Mapped[int] = mapped_column(SmallInteger, nullable=False, default=0)
    node_priors: Mapped[dict[str, float]] = mapped_column(JSONVariant, nullable=False)
    current_pivot_node_id: Mapped[str | None] = mapped_column(
        String(64),
        ForeignKey("curriculum_nodes.id"),
        nullable=True,
    )
    current_question_payload: Mapped[dict[str, Any] | None] = mapped_column(
        JSONVariant, nullable=True
    )
    current_correct_option_id: Mapped[str | None] = mapped_column(String(32), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=utc_now
    )


class LearnerNodeState(Base):
    """6. Dynamic Learner Node Mastery & FSRS/FIRe State."""

    __tablename__ = "learner_node_states"
    __table_args__ = (
        CheckConstraint(
            "status IN ('LOCKED', 'UNLOCKED', 'IN_PROGRESS', 'MASTERED')",
            name="ck_learner_node_states_status",
        ),
        CheckConstraint(
            "fsrs_difficulty BETWEEN 1.0 AND 10.0",
            name="ck_learner_node_states_difficulty",
        ),
        CheckConstraint(
            "implicit_credit_buffer >= 0.0",
            name="ck_learner_node_states_credit_buffer",
        ),
        Index("idx_learner_due", "learner_id", "status", "next_due_at"),
    )

    learner_id: Mapped[uuid.UUID] = mapped_column(
        Uuid,
        ForeignKey("profiles.id", ondelete="CASCADE"),
        primary_key=True,
    )
    node_id: Mapped[str] = mapped_column(
        String(64),
        ForeignKey("curriculum_nodes.id", ondelete="CASCADE"),
        primary_key=True,
    )
    status: Mapped[str] = mapped_column(
        String(32), nullable=False, default=NodeStatusEnum.LOCKED.value
    )
    fsrs_stability: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    fsrs_difficulty: Mapped[float] = mapped_column(Float, nullable=False, default=5.0)
    last_reviewed_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    next_due_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    implicit_credit_buffer: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    consecutive_unassisted_passes: Mapped[int] = mapped_column(
        SmallInteger, nullable=False, default=0
    )


class ActiveProblemSession(Base):
    """7. Server-Side Active Problem Sessions (Zero Client Answer Exposure + Perseverance FSM)."""

    __tablename__ = "active_problem_sessions"
    __table_args__ = (
        CheckConstraint(
            "cognitive_level BETWEEN 1 AND 4",
            name="ck_active_problem_sessions_cognitive_level",
        ),
        CheckConstraint(
            "fsm_state IN ("
            "'S0_ACTIVE', "
            "'S1_SOCRATIC_RETRY', "
            "'S2_SOCRATIC_GUIDED', "
            "'S3_TRANSFER_PROBLEM', "
            "'S4_DOWNGRADE_L1', "
            "'S5_PREREQ_REGRESS', "
            "'COMPLETED'"
            ")",
            name="ck_active_problem_sessions_fsm_state",
        ),
    )

    problem_instance_id: Mapped[uuid.UUID] = mapped_column(
        Uuid, primary_key=True, default=uuid.uuid4
    )
    learner_id: Mapped[uuid.UUID] = mapped_column(
        Uuid,
        ForeignKey("profiles.id", ondelete="CASCADE"),
        nullable=False,
    )
    node_id: Mapped[str] = mapped_column(
        String(64),
        ForeignKey("curriculum_nodes.id"),
        nullable=False,
    )
    cognitive_level: Mapped[int] = mapped_column(SmallInteger, nullable=False)
    fsm_state: Mapped[str] = mapped_column(
        String(32), nullable=False, default=FSMStateEnum.S0_ACTIVE.value
    )
    socratic_step_index: Mapped[int] = mapped_column(SmallInteger, nullable=False, default=0)
    error_count_in_state: Mapped[int] = mapped_column(SmallInteger, nullable=False, default=0)
    slip_retry_available: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=False, server_default=false()
    )
    used_slip_retry: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=False, server_default=false()
    )
    seed_parameters: Mapped[dict[str, Any]] = mapped_column(JSONVariant, nullable=False)
    canonical_solution_server_only: Mapped[dict[str, Any]] = mapped_column(
        JSONVariant, nullable=False
    )
    required_ast_form: Mapped[str] = mapped_column(String(64), nullable=False)
    parent_problem_id: Mapped[uuid.UUID | None] = mapped_column(
        Uuid,
        ForeignKey("active_problem_sessions.problem_instance_id"),
        nullable=True,
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=utc_now
    )
    expires_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=default_session_expiry
    )


class FSRSReviewEvent(Base):
    """8. Immutable Append-Only FSRS Review & Telemetry Log (Keyed by UUIDv7 event_id)."""

    __tablename__ = "fsrs_review_events"
    __table_args__ = (
        CheckConstraint(
            "cognitive_level BETWEEN 1 AND 4",
            name="ck_fsrs_review_events_cognitive_level",
        ),
        CheckConstraint(
            "evaluation_status IN ('CORRECT', 'INCORRECT', 'FORMAT_INTERCEPT')",
            name="ck_fsrs_review_events_evaluation_status",
        ),
        CheckConstraint(
            "fsrs_rating IS NULL OR fsrs_rating IN (1, 2, 3, 4)",
            name="ck_fsrs_review_events_rating",
        ),
        CheckConstraint(
            "response_time_ms >= 0",
            name="ck_fsrs_review_events_response_time",
        ),
        Index("idx_review_events_learner_time", "learner_id", "client_timestamp"),
    )

    event_id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True)
    learner_id: Mapped[uuid.UUID] = mapped_column(
        Uuid,
        ForeignKey("profiles.id", ondelete="CASCADE"),
        nullable=False,
    )
    node_id: Mapped[str] = mapped_column(
        String(64),
        ForeignKey("curriculum_nodes.id"),
        nullable=False,
    )
    problem_instance_id: Mapped[uuid.UUID | None] = mapped_column(
        Uuid, nullable=True, index=True
    )
    cognitive_level: Mapped[int] = mapped_column(SmallInteger, nullable=False)
    fsm_state: Mapped[str] = mapped_column(String(32), nullable=False)
    raw_input: Mapped[str] = mapped_column(Text, nullable=False)
    evaluation_status: Mapped[str] = mapped_column(String(32), nullable=False)
    fsrs_rating: Mapped[int | None] = mapped_column(SmallInteger, nullable=True)
    xp_awarded: Mapped[int] = mapped_column(SmallInteger, nullable=False, default=0)
    hint_assisted: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=False, server_default=false()
    )
    used_slip_retry: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=False, server_default=false()
    )
    response_time_ms: Mapped[int] = mapped_column(Integer, nullable=False)
    client_timestamp: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    server_received_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=utc_now
    )


class ClassNodeUnlock(Base):
    """9. Class/Cohort-Level Teacher Node Unlocks (Grants Access Only, Never Mastery)."""

    __tablename__ = "class_node_unlocks"
    __table_args__ = (
        CheckConstraint("enrolled_grade BETWEEN 4 AND 12", name="ck_class_node_unlocks_grade"),
        Index("idx_class_node_unlocks_grade_cohort", "enrolled_grade", "cohort_key"),
    )

    node_id: Mapped[str] = mapped_column(
        String(64),
        ForeignKey("curriculum_nodes.id", ondelete="CASCADE"),
        primary_key=True,
    )
    enrolled_grade: Mapped[int] = mapped_column(SmallInteger, primary_key=True)
    cohort_key: Mapped[str] = mapped_column(
        String(64), primary_key=True, default="default", server_default="default"
    )
    is_unlocked: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=True, server_default=true()
    )
    unlocked_by_teacher_id: Mapped[uuid.UUID] = mapped_column(Uuid, nullable=False)
    unlocked_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=utc_now
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=utc_now, onupdate=utc_now
    )
