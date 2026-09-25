"""initial audit schema"""
from alembic import op
import sqlalchemy as sa

revision = "0001_initial"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "prediction_audit",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("request_id", sa.String(length=64), nullable=False),
        sa.Column("model_name", sa.String(length=255), nullable=False),
        sa.Column("model_alias", sa.String(length=64), nullable=False),
        sa.Column("prediction", sa.Float(), nullable=False),
        sa.Column("latency_ms", sa.Float(), nullable=False),
        sa.Column("source", sa.String(length=32), nullable=False),
        sa.Column("payload", sa.JSON(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_index("ix_prediction_audit_request_id", "prediction_audit", ["request_id"])
    op.create_index("ix_prediction_audit_created_at", "prediction_audit", ["created_at"])
    op.create_table(
        "system_event",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("event_type", sa.String(length=100), nullable=False),
        sa.Column("severity", sa.String(length=20), nullable=False),
        sa.Column("message", sa.Text(), nullable=False),
        sa.Column("metadata_json", sa.JSON(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_index("ix_system_event_event_type", "system_event", ["event_type"])
    op.create_index("ix_system_event_created_at", "system_event", ["created_at"])


def downgrade() -> None:
    op.drop_index("ix_system_event_created_at", table_name="system_event")
    op.drop_index("ix_system_event_event_type", table_name="system_event")
    op.drop_table("system_event")
    op.drop_index("ix_prediction_audit_created_at", table_name="prediction_audit")
    op.drop_index("ix_prediction_audit_request_id", table_name="prediction_audit")
    op.drop_table("prediction_audit")
