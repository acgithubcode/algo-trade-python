"""create broker tables

Revision ID: 20260627_0002
Revises: 20260626_0001
Create Date: 2026-06-27
"""

from collections.abc import Sequence

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision: str = "20260627_0002"
down_revision: str | None = "20260626_0001"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

supported_broker = postgresql.ENUM(
    "ZERODHA",
    "UPSTOX",
    name="supported_broker",
    create_type=False,
)


def upgrade() -> None:
    postgresql.ENUM("ZERODHA", "UPSTOX", name="supported_broker").create(
        op.get_bind(),
        checkfirst=True,
    )
    op.create_table(
        "brokers",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("name", supported_broker, nullable=False),
        sa.Column("display_name", sa.String(length=80), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_brokers_id"), "brokers", ["id"], unique=False)
    op.create_index(op.f("ix_brokers_name"), "brokers", ["name"], unique=True)
    op.bulk_insert(
        sa.table(
            "brokers",
            sa.column("name", supported_broker),
            sa.column("display_name", sa.String()),
            sa.column("is_active", sa.Boolean()),
        ),
        [
            {"name": "ZERODHA", "display_name": "Zerodha", "is_active": True},
            {"name": "UPSTOX", "display_name": "Upstox", "is_active": True},
        ],
    )

    op.create_table(
        "broker_sessions",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("broker_id", sa.Integer(), nullable=False),
        sa.Column("encrypted_access_token", sa.String(length=2048), nullable=True),
        sa.Column("is_connected", sa.Boolean(), nullable=False),
        sa.Column("connected_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("disconnected_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(["broker_id"], ["brokers.id"]),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("user_id", "broker_id", name="uq_broker_sessions_user_broker"),
    )
    op.create_index(
        op.f("ix_broker_sessions_broker_id"),
        "broker_sessions",
        ["broker_id"],
        unique=False,
    )
    op.create_index(op.f("ix_broker_sessions_id"), "broker_sessions", ["id"], unique=False)
    op.create_index(
        op.f("ix_broker_sessions_user_id"),
        "broker_sessions",
        ["user_id"],
        unique=False,
    )


def downgrade() -> None:
    op.drop_index(op.f("ix_broker_sessions_user_id"), table_name="broker_sessions")
    op.drop_index(op.f("ix_broker_sessions_id"), table_name="broker_sessions")
    op.drop_index(op.f("ix_broker_sessions_broker_id"), table_name="broker_sessions")
    op.drop_table("broker_sessions")
    op.drop_index(op.f("ix_brokers_name"), table_name="brokers")
    op.drop_index(op.f("ix_brokers_id"), table_name="brokers")
    op.drop_table("brokers")
    postgresql.ENUM("ZERODHA", "UPSTOX", name="supported_broker").drop(
        op.get_bind(),
        checkfirst=True,
    )
