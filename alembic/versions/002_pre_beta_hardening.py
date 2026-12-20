"""Pre-beta hardening: additive OIDC profile columns and FSRS event columns.

Revision ID: 002_pre_beta_hardening
Revises: 001_initial_schema
Create Date: 2026-12-20 18:00:00+02:00
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "002_pre_beta_hardening"
down_revision: str | None = "001_initial_schema"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Add P0.1 OIDC identity columns to profiles and review tracking columns to fsrs_review_events."""
    offline = bool(op.get_context().as_sql)
    inspector = None if offline else sa.inspect(op.get_bind())

    profile_cols = (
        set()
        if inspector is None
        else {c["name"] for c in inspector.get_columns("profiles")}
    )
    profile_indexes = (
        set()
        if inspector is None
        else {idx["name"] for idx in inspector.get_indexes("profiles")}
    )

    if "email" not in profile_cols:
        op.add_column("profiles", sa.Column("email", sa.String(length=255), nullable=True))
    if "ix_profiles_email" not in profile_indexes:
        op.create_index("ix_profiles_email", "profiles", ["email"], unique=True)

    if "google_sub" not in profile_cols:
        op.add_column("profiles", sa.Column("google_sub", sa.String(length=255), nullable=True))
    if "ix_profiles_google_sub" not in profile_indexes:
        op.create_index("ix_profiles_google_sub", "profiles", ["google_sub"], unique=True)

    if "role" not in profile_cols:
        op.add_column(
            "profiles",
            sa.Column(
                "role",
                sa.String(length=32),
                nullable=False,
                server_default="student",
            ),
        )

    event_cols = (
        {"problem_instance_id"}
        if inspector is None
        else {c["name"] for c in inspector.get_columns("fsrs_review_events")}
    )
    event_indexes = (
        set()
        if inspector is None
        else {idx["name"] for idx in inspector.get_indexes("fsrs_review_events")}
    )

    if "problem_instance_id" not in event_cols:
        op.add_column(
            "fsrs_review_events",
            sa.Column("problem_instance_id", sa.Uuid(), nullable=True),
        )
    else:
        with op.batch_alter_table("fsrs_review_events") as batch_op:
            batch_op.alter_column(
                "problem_instance_id",
                existing_type=sa.Uuid(),
                nullable=True,
            )

    if "ix_fsrs_review_events_problem_instance_id" not in event_indexes:
        op.create_index(
            "ix_fsrs_review_events_problem_instance_id",
            "fsrs_review_events",
            ["problem_instance_id"],
            unique=False,
        )

    if "hint_assisted" not in event_cols:
        op.add_column(
            "fsrs_review_events",
            sa.Column(
                "hint_assisted",
                sa.Boolean(),
                nullable=False,
                server_default=sa.false(),
            ),
        )


def downgrade() -> None:
    """Revert P0.1 additive columns and indexes cleanly back to 001_initial_schema."""
    offline = bool(op.get_context().as_sql)
    inspector = None if offline else sa.inspect(op.get_bind())

    event_cols = (
        {"problem_instance_id", "hint_assisted"}
        if inspector is None
        else {c["name"] for c in inspector.get_columns("fsrs_review_events")}
    )
    event_indexes = (
        {"ix_fsrs_review_events_problem_instance_id"}
        if inspector is None
        else {idx["name"] for idx in inspector.get_indexes("fsrs_review_events")}
    )

    if "hint_assisted" in event_cols:
        with op.batch_alter_table("fsrs_review_events") as batch_op:
            batch_op.drop_column("hint_assisted")

    if "ix_fsrs_review_events_problem_instance_id" in event_indexes:
        op.drop_index(
            "ix_fsrs_review_events_problem_instance_id",
            table_name="fsrs_review_events",
        )

    if "problem_instance_id" in event_cols:
        with op.batch_alter_table("fsrs_review_events") as batch_op:
            batch_op.alter_column(
                "problem_instance_id",
                existing_type=sa.Uuid(),
                nullable=False,
            )

    profile_cols = (
        {"email", "google_sub", "role"}
        if inspector is None
        else {c["name"] for c in inspector.get_columns("profiles")}
    )
    profile_indexes = (
        {"ix_profiles_email", "ix_profiles_google_sub"}
        if inspector is None
        else {idx["name"] for idx in inspector.get_indexes("profiles")}
    )

    if "ix_profiles_google_sub" in profile_indexes:
        op.drop_index("ix_profiles_google_sub", table_name="profiles")
    if "ix_profiles_email" in profile_indexes:
        op.drop_index("ix_profiles_email", table_name="profiles")

    with op.batch_alter_table("profiles") as batch_op:
        if "role" in profile_cols:
            batch_op.drop_column("role")
        if "google_sub" in profile_cols:
            batch_op.drop_column("google_sub")
        if "email" in profile_cols:
            batch_op.drop_column("email")
