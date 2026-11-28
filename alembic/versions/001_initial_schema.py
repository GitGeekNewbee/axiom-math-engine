"""Initial 8-table schema for Axiom Adaptive Mathematics Engine.

Revision ID: 001_initial_schema
Revises: None
Create Date: 2026-11-01 13:35:00+02:00
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "001_initial_schema"
down_revision: str | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

JSONVariant = sa.JSON().with_variant(postgresql.JSONB(), "postgresql")


def upgrade() -> None:
    """Create the 8 normalized Axiom tables, constraints, and indexes."""
    # 1. profiles
    op.create_table(
        "profiles",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("display_name", sa.Text(), nullable=False),
        sa.Column("enrolled_grade", sa.SmallInteger(), nullable=False),
        sa.Column("total_xp", sa.Integer(), server_default="0", nullable=False),
        sa.Column("placement_completed", sa.Boolean(), server_default="false", nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("CURRENT_TIMESTAMP"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("CURRENT_TIMESTAMP"),
            nullable=False,
        ),
        sa.CheckConstraint("enrolled_grade BETWEEN 4 AND 12", name="ck_profiles_enrolled_grade"),
        sa.CheckConstraint("total_xp >= 0", name="ck_profiles_total_xp"),
        sa.PrimaryKeyConstraint("id"),
    )

    # 2. curriculum_nodes
    op.create_table(
        "curriculum_nodes",
        sa.Column("id", sa.String(length=64), nullable=False),
        sa.Column("grade", sa.SmallInteger(), nullable=False),
        sa.Column("phase", sa.String(length=32), nullable=False),
        sa.Column("topic", sa.Text(), nullable=False),
        sa.Column("macro_strand", sa.String(length=64), nullable=False),
        sa.Column("exam_paper", sa.SmallInteger(), nullable=True),
        sa.Column("micro_concept", sa.Text(), nullable=False),
        sa.Column("assessment_modality", sa.String(length=64), nullable=False),
        sa.CheckConstraint("grade BETWEEN 4 AND 12", name="ck_curriculum_nodes_grade"),
        sa.CheckConstraint(
            "phase IN ('INTERMEDIATE', 'SENIOR', 'FET')",
            name="ck_curriculum_nodes_phase",
        ),
        sa.CheckConstraint(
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
        sa.CheckConstraint(
            "exam_paper IS NULL OR exam_paper IN (1, 2)",
            name="ck_curriculum_nodes_exam_paper",
        ),
        sa.CheckConstraint(
            "assessment_modality IN ("
            "'SYMPY_SYMBOLIC', "
            "'SYMPY_NUMERIC', "
            "'VISUAL_PARAMETRIC_JSON', "
            "'EUCLIDEAN_INLINE_PROOF', "
            "'CONCEPTUAL_MC'"
            ")",
            name="ck_curriculum_nodes_modality",
        ),
        sa.PrimaryKeyConstraint("id"),
    )

    # 3. curriculum_edges
    op.create_table(
        "curriculum_edges",
        sa.Column("prerequisite_id", sa.String(length=64), nullable=False),
        sa.Column("target_id", sa.String(length=64), nullable=False),
        sa.Column("edge_type", sa.String(length=32), nullable=False),
        sa.Column("implicit_weight", sa.Float(), server_default="0.5", nullable=False),
        sa.CheckConstraint(
            "edge_type IN ('INTRA_PHASE', 'BRIDGE')",
            name="ck_curriculum_edges_edge_type",
        ),
        sa.CheckConstraint(
            "implicit_weight > 0.0 AND implicit_weight <= 1.0",
            name="ck_curriculum_edges_implicit_weight",
        ),
        sa.CheckConstraint(
            "prerequisite_id <> target_id",
            name="ck_curriculum_edges_no_self_loop",
        ),
        sa.ForeignKeyConstraint(
            ["prerequisite_id"],
            ["curriculum_nodes.id"],
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["target_id"],
            ["curriculum_nodes.id"],
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("prerequisite_id", "target_id"),
    )

    # 4. learner_strand_overrides
    op.create_table(
        "learner_strand_overrides",
        sa.Column("learner_id", sa.Uuid(), nullable=False),
        sa.Column("macro_strand", sa.String(length=64), nullable=False),
        sa.Column("override_max_grade", sa.SmallInteger(), nullable=False),
        sa.Column("granted_by_teacher_id", sa.Uuid(), nullable=False),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("CURRENT_TIMESTAMP"),
            nullable=False,
        ),
        sa.CheckConstraint(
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
        sa.CheckConstraint(
            "override_max_grade BETWEEN 4 AND 12",
            name="ck_strand_overrides_max_grade",
        ),
        sa.ForeignKeyConstraint(
            ["learner_id"],
            ["profiles.id"],
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("learner_id", "macro_strand"),
    )

    # 5. placement_sessions
    op.create_table(
        "placement_sessions",
        sa.Column("session_id", sa.Uuid(), nullable=False),
        sa.Column("learner_id", sa.Uuid(), nullable=False),
        sa.Column("status", sa.String(length=32), server_default="IN_PROGRESS", nullable=False),
        sa.Column("questions_asked", sa.SmallInteger(), server_default="0", nullable=False),
        sa.Column("node_priors", JSONVariant, nullable=False),
        sa.Column("current_pivot_node_id", sa.String(length=64), nullable=True),
        sa.Column("current_question_payload", JSONVariant, nullable=True),
        sa.Column("current_correct_option_id", sa.String(length=32), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("CURRENT_TIMESTAMP"),
            nullable=False,
        ),
        sa.CheckConstraint(
            "status IN ('IN_PROGRESS', 'COMPLETED')",
            name="ck_placement_sessions_status",
        ),
        sa.CheckConstraint(
            "questions_asked BETWEEN 0 AND 24",
            name="ck_placement_sessions_questions_asked",
        ),
        sa.ForeignKeyConstraint(["learner_id"], ["profiles.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["current_pivot_node_id"], ["curriculum_nodes.id"]),
        sa.PrimaryKeyConstraint("session_id"),
    )

    # 6. learner_node_states
    op.create_table(
        "learner_node_states",
        sa.Column("learner_id", sa.Uuid(), nullable=False),
        sa.Column("node_id", sa.String(length=64), nullable=False),
        sa.Column("status", sa.String(length=32), server_default="LOCKED", nullable=False),
        sa.Column("fsrs_stability", sa.Float(), server_default="0.0", nullable=False),
        sa.Column("fsrs_difficulty", sa.Float(), server_default="5.0", nullable=False),
        sa.Column("last_reviewed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("next_due_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("implicit_credit_buffer", sa.Float(), server_default="0.0", nullable=False),
        sa.Column(
            "consecutive_unassisted_passes", sa.SmallInteger(), server_default="0", nullable=False
        ),
        sa.CheckConstraint(
            "status IN ('LOCKED', 'UNLOCKED', 'IN_PROGRESS', 'MASTERED')",
            name="ck_learner_node_states_status",
        ),
        sa.CheckConstraint(
            "fsrs_difficulty BETWEEN 1.0 AND 10.0",
            name="ck_learner_node_states_difficulty",
        ),
        sa.CheckConstraint(
            "implicit_credit_buffer >= 0.0",
            name="ck_learner_node_states_credit_buffer",
        ),
        sa.ForeignKeyConstraint(["learner_id"], ["profiles.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["node_id"], ["curriculum_nodes.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("learner_id", "node_id"),
    )
    op.create_index(
        "idx_learner_due",
        "learner_node_states",
        ["learner_id", "status", "next_due_at"],
        unique=False,
    )

    # 7. active_problem_sessions
    op.create_table(
        "active_problem_sessions",
        sa.Column("problem_instance_id", sa.Uuid(), nullable=False),
        sa.Column("learner_id", sa.Uuid(), nullable=False),
        sa.Column("node_id", sa.String(length=64), nullable=False),
        sa.Column("cognitive_level", sa.SmallInteger(), nullable=False),
        sa.Column("fsm_state", sa.String(length=32), server_default="S0_ACTIVE", nullable=False),
        sa.Column("socratic_step_index", sa.SmallInteger(), server_default="0", nullable=False),
        sa.Column("error_count_in_state", sa.SmallInteger(), server_default="0", nullable=False),
        sa.Column("seed_parameters", JSONVariant, nullable=False),
        sa.Column("canonical_solution_server_only", JSONVariant, nullable=False),
        sa.Column("required_ast_form", sa.String(length=64), nullable=False),
        sa.Column("parent_problem_id", sa.Uuid(), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("CURRENT_TIMESTAMP"),
            nullable=False,
        ),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=False),
        sa.CheckConstraint(
            "cognitive_level BETWEEN 1 AND 4",
            name="ck_active_problem_sessions_cognitive_level",
        ),
        sa.CheckConstraint(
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
        sa.ForeignKeyConstraint(["learner_id"], ["profiles.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["node_id"], ["curriculum_nodes.id"]),
        sa.ForeignKeyConstraint(
            ["parent_problem_id"], ["active_problem_sessions.problem_instance_id"]
        ),
        sa.PrimaryKeyConstraint("problem_instance_id"),
    )

    # 8. fsrs_review_events
    op.create_table(
        "fsrs_review_events",
        sa.Column("event_id", sa.Uuid(), nullable=False),
        sa.Column("learner_id", sa.Uuid(), nullable=False),
        sa.Column("node_id", sa.String(length=64), nullable=False),
        sa.Column("problem_instance_id", sa.Uuid(), nullable=False),
        sa.Column("cognitive_level", sa.SmallInteger(), nullable=False),
        sa.Column("fsm_state", sa.String(length=32), nullable=False),
        sa.Column("raw_input", sa.Text(), nullable=False),
        sa.Column("evaluation_status", sa.String(length=32), nullable=False),
        sa.Column("fsrs_rating", sa.SmallInteger(), nullable=True),
        sa.Column("xp_awarded", sa.SmallInteger(), server_default="0", nullable=False),
        sa.Column("response_time_ms", sa.Integer(), nullable=False),
        sa.Column("client_timestamp", sa.DateTime(timezone=True), nullable=False),
        sa.Column(
            "server_received_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("CURRENT_TIMESTAMP"),
            nullable=False,
        ),
        sa.CheckConstraint(
            "cognitive_level BETWEEN 1 AND 4",
            name="ck_fsrs_review_events_cognitive_level",
        ),
        sa.CheckConstraint(
            "evaluation_status IN ('CORRECT', 'INCORRECT', 'FORMAT_INTERCEPT')",
            name="ck_fsrs_review_events_evaluation_status",
        ),
        sa.CheckConstraint(
            "fsrs_rating IS NULL OR fsrs_rating IN (1, 2, 3, 4)",
            name="ck_fsrs_review_events_rating",
        ),
        sa.CheckConstraint(
            "response_time_ms >= 0",
            name="ck_fsrs_review_events_response_time",
        ),
        sa.ForeignKeyConstraint(["learner_id"], ["profiles.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["node_id"], ["curriculum_nodes.id"]),
        sa.PrimaryKeyConstraint("event_id"),
    )
    op.create_index(
        "idx_review_events_learner_time",
        "fsrs_review_events",
        ["learner_id", "client_timestamp"],
        unique=False,
    )


def downgrade() -> None:
    """Drop all 8 Axiom tables and indexes in reverse dependency order."""
    op.drop_index("idx_review_events_learner_time", table_name="fsrs_review_events")
    op.drop_table("fsrs_review_events")
    op.drop_table("active_problem_sessions")
    op.drop_index("idx_learner_due", table_name="learner_node_states")
    op.drop_table("learner_node_states")
    op.drop_table("placement_sessions")
    op.drop_table("learner_strand_overrides")
    op.drop_table("curriculum_edges")
    op.drop_table("curriculum_nodes")
    op.drop_table("profiles")
