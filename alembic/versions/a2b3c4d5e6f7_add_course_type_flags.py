"""add_course_type_flags

Revision ID: a2b3c4d5e6f7
Revises: c5d6e7f8a901
Create Date: 2026-04-13 20:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = 'a2b3c4d5e6f7'
down_revision: Union[str, Sequence[str], None] = 'c5d6e7f8a901'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column('courses', sa.Column('has_lecture',  sa.Boolean(), server_default='true',  nullable=False))
    op.add_column('courses', sa.Column('has_tutorial', sa.Boolean(), server_default='false', nullable=False))
    op.add_column('courses', sa.Column('has_lab',      sa.Boolean(), server_default='false', nullable=False))


def downgrade() -> None:
    op.drop_column('courses', 'has_lab')
    op.drop_column('courses', 'has_tutorial')
    op.drop_column('courses', 'has_lecture')
