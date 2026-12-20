"""create health assistant tables

Revision ID: a1b2c3d4e5f6
Revises: 
Create Date: 2025-01-23 12:00:00.000000

"""

from typing import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = "a1b2c3d4e5f6"
down_revision: str | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Create all tables for health assistant."""
    # Create enums
    op.execute("CREATE TYPE userrole AS ENUM ('user', 'admin', 'doctor')")
    op.execute("CREATE TYPE severity AS ENUM ('low', 'moderate', 'high', 'critical')")
    op.execute("CREATE TYPE urgency AS ENUM ('routine', 'urgent', 'emergency')")
    op.execute(
        "CREATE TYPE recommendationtype AS ENUM ('self_care', 'doctor_visit', 'emergency', 'lifestyle', 'medication', 'diagnostic_test')"
    )

    # Create users table
    op.create_table(
        "users",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("email", sa.String(length=255), nullable=False),
        sa.Column("password_hash", sa.String(length=255), nullable=False),
        sa.Column("full_name", sa.String(length=255), nullable=False),
        sa.Column("role", postgresql.ENUM(name="userrole", create_type=False), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False),
        sa.Column("is_verified", sa.Boolean(), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("email"),
    )
    op.create_index(op.f("ix_users_email"), "users", ["email"], unique=False)
    op.create_index("ix_users_email_active", "users", ["email", "is_active"], unique=False)

    # Create symptoms table
    op.create_table(
        "symptoms",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("name", sa.String(length=255), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("common_name", sa.String(length=255), nullable=True),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("name"),
    )
    op.create_index("ix_symptoms_name", "symptoms", ["name"], unique=False)

    # Create conditions table
    op.create_table(
        "conditions",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("name", sa.String(length=255), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("severity", postgresql.ENUM(name="severity", create_type=False), nullable=False),
        sa.Column("icd_code", sa.String(length=50), nullable=True),
        sa.Column("common_name", sa.String(length=255), nullable=True),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("name"),
    )
    op.create_index("ix_conditions_name", "conditions", ["name"], unique=False)
    op.create_index("ix_conditions_severity", "conditions", ["severity"], unique=False)
    op.create_index(op.f("ix_conditions_icd_code"), "conditions", ["icd_code"], unique=False)

    # Create condition_symptoms table
    op.create_table(
        "condition_symptoms",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("condition_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("symptom_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("weight", sa.Float(), nullable=False),
        sa.Column("is_primary", sa.Boolean(), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(["condition_id"], ["conditions.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["symptom_id"], ["symptoms.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        "ix_condition_symptoms_condition", "condition_symptoms", ["condition_id"], unique=False
    )
    op.create_index(
        "ix_condition_symptoms_symptom", "condition_symptoms", ["symptom_id"], unique=False
    )
    op.create_index(
        "ix_condition_symptoms_weight", "condition_symptoms", ["weight"], unique=False
    )

    # Create emergency_rules table
    op.create_table(
        "emergency_rules",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("condition_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("rule_name", sa.String(length=255), nullable=False),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column("urgency", postgresql.ENUM(name="urgency", create_type=False), nullable=False),
        sa.Column("action_required", sa.Text(), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(["condition_id"], ["conditions.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        "ix_emergency_rules_active", "emergency_rules", ["is_active"], unique=False
    )
    op.create_index(
        "ix_emergency_rules_condition", "emergency_rules", ["condition_id"], unique=False
    )
    op.create_index(op.f("ix_emergency_rules_rule_name"), "emergency_rules", ["rule_name"], unique=False)
    op.create_index("ix_emergency_rules_urgency", "emergency_rules", ["urgency"], unique=False)

    # Create recommendations table
    op.create_table(
        "recommendations",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("condition_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column(
            "recommendation_type", postgresql.ENUM(name="recommendationtype", create_type=False), nullable=False
        ),
        sa.Column("title", sa.String(length=255), nullable=False),
        sa.Column("content", sa.Text(), nullable=False),
        sa.Column("is_approved", sa.Boolean(), nullable=False),
        sa.Column("priority", sa.Integer(), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(["condition_id"], ["conditions.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        "ix_recommendations_active", "recommendations", ["is_active"], unique=False
    )
    op.create_index(
        "ix_recommendations_approved", "recommendations", ["is_approved"], unique=False
    )
    op.create_index(
        "ix_recommendations_condition", "recommendations", ["condition_id"], unique=False
    )
    op.create_index(
        "ix_recommendations_type", "recommendations", ["recommendation_type"], unique=False
    )

    # Create symptom_checks table
    op.create_table(
        "symptom_checks",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("user_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("reported_symptoms", postgresql.ARRAY(sa.String()), nullable=False),
        sa.Column("session_data", sa.String(), nullable=True),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        "ix_symptom_checks_created", "symptom_checks", ["created_at"], unique=False
    )
    op.create_index("ix_symptom_checks_user", "symptom_checks", ["user_id"], unique=False)

    # Create predictions table
    op.create_table(
        "predictions",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("user_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("symptom_check_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("condition_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("confidence_score", sa.Float(), nullable=False),
        sa.Column("model_version", sa.String(length=50), nullable=True),
        sa.Column("is_reviewed", sa.Boolean(), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(["condition_id"], ["conditions.id"], ondelete="RESTRICT"),
        sa.ForeignKeyConstraint(
            ["symptom_check_id"], ["symptom_checks.id"], ondelete="CASCADE"
        ),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_predictions_condition", "predictions", ["condition_id"], unique=False)
    op.create_index(
        "ix_predictions_confidence", "predictions", ["confidence_score"], unique=False
    )
    op.create_index("ix_predictions_created", "predictions", ["created_at"], unique=False)
    op.create_index(
        "ix_predictions_symptom_check", "predictions", ["symptom_check_id"], unique=False
    )
    op.create_index("ix_predictions_user", "predictions", ["user_id"], unique=False)


def downgrade() -> None:
    """Drop all tables."""
    op.drop_table("predictions")
    op.drop_table("symptom_checks")
    op.drop_table("recommendations")
    op.drop_table("emergency_rules")
    op.drop_table("condition_symptoms")
    op.drop_table("conditions")
    op.drop_table("symptoms")
    op.drop_table("users")
    op.execute("DROP TYPE IF EXISTS recommendationtype")
    op.execute("DROP TYPE IF EXISTS urgency")
    op.execute("DROP TYPE IF EXISTS severity")
    op.execute("DROP TYPE IF EXISTS userrole")

