"""Classroom UX policies: 1-slip retry fork columns and class-level teacher unlocks.

Revision ID: 003_classroom_ux_slip_and_class_unlock
Revises: 002_pre_beta_hardening
Create Date: 2026-12-25 12:00:00+02:00
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "003_classroom_ux_slip_and_class_unlock"
down_revision: str | None = "002_pre_beta_hardening"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Add 1-slip retry telemetry columns, profile cohort_key, and class_node_unlocks table."""
    ctx = op.get_context()
    offline = bool(ctx.as_sql)
    bind = None if offline else op.get_bind()
    dialect_name = bind.dialect.name if bind is not None else ctx.dialect.name
    if dialect_name == "postgresql":
        op.execute(
            "ALTER TABLE alembic_version ALTER COLUMN version_num TYPE VARCHAR(128)"
        )
    inspector = None if bind is None else sa.inspect(bind)

    profile_cols = (
        set()
        if inspector is None
        else {c["name"] for c in inspector.get_columns("profiles")}
    )
    if "cohort_key" not in profile_cols:
        op.add_column(
            "profiles",
            sa.Column("cohort_key", sa.String(length=64), nullable=True),
        )

    session_cols = (
        set()
        if inspector is None
        else {c["name"] for c in inspector.get_columns("active_problem_sessions")}
    )
    if "slip_retry_available" not in session_cols:
        op.add_column(
            "active_problem_sessions",
            sa.Column(
                "slip_retry_available",
                sa.Boolean(),
                nullable=False,
                server_default=sa.false(),
            ),
        )
    if "used_slip_retry" not in session_cols:
        op.add_column(
            "active_problem_sessions",
            sa.Column(
                "used_slip_retry",
                sa.Boolean(),
                nullable=False,
                server_default=sa.false(),
            ),
        )

    event_cols = (
        set()
        if inspector is None
        else {c["name"] for c in inspector.get_columns("fsrs_review_events")}
    )
    if "used_slip_retry" not in event_cols:
        op.add_column(
            "fsrs_review_events",
            sa.Column(
                "used_slip_retry",
                sa.Boolean(),
                nullable=False,
                server_default=sa.false(),
            ),
        )

    existing_tables = (
        set() if inspector is None else set(inspector.get_table_names())
    )
    if "class_node_unlocks" not in existing_tables:
        op.create_table(
            "class_node_unlocks",
            sa.Column("node_id", sa.String(length=64), nullable=False),
            sa.Column("enrolled_grade", sa.SmallInteger(), nullable=False),
            sa.Column(
                "cohort_key",
                sa.String(length=64),
                nullable=False,
                server_default="default",
            ),
            sa.Column(
                "is_unlocked",
                sa.Boolean(),
                nullable=False,
                server_default=sa.true(),
            ),
            sa.Column("unlocked_by_teacher_id", sa.Uuid(), nullable=False),
            sa.Column(
                "unlocked_at",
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
            sa.CheckConstraint(
                "enrolled_grade BETWEEN 4 AND 12",
                name="ck_class_node_unlocks_grade",
            ),
            sa.ForeignKeyConstraint(
                ["node_id"],
                ["curriculum_nodes.id"],
                ondelete="CASCADE",
            ),
            sa.PrimaryKeyConstraint("node_id", "enrolled_grade", "cohort_key"),
        )
        op.create_index(
            "idx_class_node_unlocks_grade_cohort",
            "class_node_unlocks",
            ["enrolled_grade", "cohort_key"],
            unique=False,
        )


def downgrade() -> None:
    """Revert Classroom UX columns and class_node_unlocks table cleanly back to 002."""
    offline = bool(op.get_context().as_sql)
    inspector = None if offline else sa.inspect(op.get_bind())

    existing_tables = (
        {"class_node_unlocks"}
        if inspector is None
        else set(inspector.get_table_names())
    )
    if "class_node_unlocks" in existing_tables:
        indexes = (
            {"idx_class_node_unlocks_grade_cohort"}
            if inspector is None
            else {idx["name"] for idx in inspector.get_indexes("class_node_unlocks")}
        )
        if "idx_class_node_unlocks_grade_cohort" in indexes:
            op.drop_index(
                "idx_class_node_unlocks_grade_cohort",
                table_name="class_node_unlocks",
            )
        op.drop_table("class_node_unlocks")

    event_cols = (
        {"used_slip_retry"}
        if inspector is None
        else {c["name"] for c in inspector.get_columns("fsrs_review_events")}
    )
    if "used_slip_retry" in event_cols:
        with op.batch_alter_table("fsrs_review_events") as batch_op:
            batch_op.drop_column("used_slip_retry")

    session_cols = (
        {"slip_retry_available", "used_slip_retry"}
        if inspector is None
        else {c["name"] for c in inspector.get_columns("active_problem_sessions")}
    )
    with op.batch_alter_table("active_problem_sessions") as batch_op:
        if "used_slip_retry" in session_cols:
            batch_op.drop_column("used_slip_retry")
        if "slip_retry_available" in session_cols:
            batch_op.drop_column("slip_retry_available")

    profile_cols = (
        {"cohort_key"}
        if inspector is None
        else {c["name"] for c in inspector.get_columns("profiles")}
    )
    if "cohort_key" in profile_cols:
        with op.batch_alter_table("profiles") as batch_op:
            batch_op.drop_column("cohort_key")
