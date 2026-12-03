"""add email and contact_type to leads

Revision ID: 0002
Revises: 0001
Create Date: 2026-01-01
"""
from alembic import op
import sqlalchemy as sa

revision = "0002"
down_revision = "0001"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("leads", sa.Column("contact_type", sa.String(20), nullable=False, server_default="phone"))
    op.add_column("leads", sa.Column("email", sa.String(120), nullable=True))
    op.alter_column("leads", "phone", existing_type=sa.String(40), nullable=True)


def downgrade() -> None:
    op.alter_column("leads", "phone", existing_type=sa.String(40), nullable=False)
    op.drop_column("leads", "email")
    op.drop_column("leads", "contact_type")
