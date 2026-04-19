"""create_course_prerequisites_table

Revision ID: d8e9f0a1b234
Revises: e1f2a3b4c567
Create Date: 2026-04-13 19:31:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = 'd8e9f0a1b234'
down_revision: Union[str, Sequence[str], None] = 'e1f2a3b4c567'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        'course_prerequisites',
        sa.Column('course_id', sa.Integer(), nullable=False),
        sa.Column('prerequisite_id', sa.Integer(), nullable=False),
        sa.ForeignKeyConstraint(
            ['course_id'], ['courses.id'],
            name='fk_prereq_course_id', ondelete='CASCADE',
        ),
        sa.ForeignKeyConstraint(
            ['prerequisite_id'], ['courses.id'],
            name='fk_prereq_prerequisite_id', ondelete='CASCADE',
        ),
        sa.PrimaryKeyConstraint('course_id', 'prerequisite_id'),
    )


def downgrade() -> None:
    op.drop_table('course_prerequisites')
