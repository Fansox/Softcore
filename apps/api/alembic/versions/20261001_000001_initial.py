"""initial

Revision ID: 20261001_000001
Revises: 
Create Date: 2026-10-01 00:00:01
"""

from alembic import op

from app.core.database import Base
from app.models import *  # noqa

revision = '20261001_000001'
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    bind = op.get_bind()
    Base.metadata.create_all(bind=bind)


def downgrade() -> None:
    bind = op.get_bind()
    Base.metadata.drop_all(bind=bind)
