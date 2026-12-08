"""add status to academic programs

Revision ID: a84f2c91d6e0
Revises: 6071dc0c3f76
Create Date: 2026-12-08
"""

import sqlalchemy as sa

from alembic import op

revision = "a84f2c91d6e0"
down_revision = "6071dc0c3f76"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "academic_programs",
        sa.Column(
            "status",
            sa.String(length=40),
            server_default="active",
            nullable=False,
        ),
    )


def downgrade() -> None:
    op.drop_column("academic_programs", "status")
