"""init

Revision ID: 0001_init
Revises: 
Create Date: 2026-02-19

"""

from __future__ import annotations

import sqlalchemy as sa
from alembic import op


revision = "0001_init"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "users",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("tg_id", sa.BigInteger(), nullable=False),
        sa.Column("username", sa.String(length=64), nullable=True),
        sa.Column("first_name", sa.String(length=64), nullable=True),
        sa.Column("phone", sa.String(length=32), nullable=True),
        sa.Column("is_blocked", sa.Boolean(), nullable=False, server_default=sa.text("false")),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.UniqueConstraint("tg_id", name="uq_users_tg_id"),
    )
    op.create_index("ix_users_tg_id", "users", ["tg_id"])

    op.create_table(
        "admins",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("tg_id", sa.BigInteger(), nullable=False),
        sa.Column("name", sa.String(length=128), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.text("true")),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.UniqueConstraint("tg_id", name="uq_admins_tg_id"),
    )
    op.create_index("ix_admins_tg_id", "admins", ["tg_id"])

    op.create_table(
        "body_types",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("name", sa.String(length=64), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.text("true")),
        sa.UniqueConstraint("name", name="uq_body_types_name"),
    )
    op.create_index("ix_body_types_name", "body_types", ["name"])

    op.execute("CREATE TYPE time_slot_status AS ENUM ('available', 'blocked', 'booked')")
    op.execute("CREATE TYPE appointment_status AS ENUM ('active', 'canceled')")
    op.execute("CREATE TYPE broadcast_status AS ENUM ('draft', 'queued', 'sent', 'failed')")

    op.create_table(
        "time_slots",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("date", sa.Date(), nullable=False),
        sa.Column("time", sa.Time(), nullable=False),
        sa.Column("status", sa.Enum(name="time_slot_status"), nullable=False, server_default="available"),
        sa.UniqueConstraint("date", "time", name="uq_time_slots_date_time"),
    )
    op.create_index("ix_time_slots_date", "time_slots", ["date"])
    op.create_index("ix_time_slots_time", "time_slots", ["time"])
    op.create_index("ix_time_slots_status", "time_slots", ["status"])

    op.create_table(
        "appointments",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("body_type_id", sa.Integer(), sa.ForeignKey("body_types.id", ondelete="RESTRICT"), nullable=False),
        sa.Column("time_slot_id", sa.Integer(), sa.ForeignKey("time_slots.id", ondelete="RESTRICT"), nullable=False),
        sa.Column("phone", sa.String(length=32), nullable=False),
        sa.Column("status", sa.Enum(name="appointment_status"), nullable=False, server_default="active"),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column("canceled_at", sa.DateTime(timezone=True), nullable=True),
    )
    op.create_index("ix_appointments_time_slot_id", "appointments", ["time_slot_id"])
    op.create_index("ix_appointments_status", "appointments", ["status"])

    op.create_table(
        "broadcasts",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("text", sa.Text(), nullable=False),
        sa.Column("button_text", sa.String(length=64), nullable=True),
        sa.Column("button_url", sa.String(length=512), nullable=True),
        sa.Column("status", sa.Enum(name="broadcast_status"), nullable=False, server_default="draft"),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column("sent_at", sa.DateTime(timezone=True), nullable=True),
    )
    op.create_index("ix_broadcasts_status", "broadcasts", ["status"])


def downgrade() -> None:
    op.drop_index("ix_broadcasts_status", table_name="broadcasts")
    op.drop_table("broadcasts")

    op.drop_index("ix_appointments_status", table_name="appointments")
    op.drop_index("ix_appointments_time_slot_id", table_name="appointments")
    op.drop_table("appointments")

    op.drop_index("ix_time_slots_status", table_name="time_slots")
    op.drop_index("ix_time_slots_time", table_name="time_slots")
    op.drop_index("ix_time_slots_date", table_name="time_slots")
    op.drop_table("time_slots")

    op.execute("DROP TYPE broadcast_status")
    op.execute("DROP TYPE appointment_status")
    op.execute("DROP TYPE time_slot_status")

    op.drop_index("ix_body_types_name", table_name="body_types")
    op.drop_table("body_types")

    op.drop_index("ix_admins_tg_id", table_name="admins")
    op.drop_table("admins")

    op.drop_index("ix_users_tg_id", table_name="users")
    op.drop_table("users")
