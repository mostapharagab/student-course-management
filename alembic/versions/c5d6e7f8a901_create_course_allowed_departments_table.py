"""create_course_allowed_departments_table

Revision ID: c5d6e7f8a901
Revises: d8e9f0a1b234
Create Date: 2026-04-13 19:32:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = 'c5d6e7f8a901'
down_revision: Union[str, Sequence[str], None] = 'd8e9f0a1b234'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        'course_allowed_departments',
        sa.Column('course_id', sa.Integer(), nullable=False),
        sa.Column('department_id', sa.Integer(), nullable=False),
        sa.Column('credits_override', sa.Integer(), nullable=True),
        sa.ForeignKeyConstraint(
            ['course_id'], ['courses.id'],
            name='fk_allowed_dept_course_id', ondelete='CASCADE',
        ),
        sa.ForeignKeyConstraint(
            ['department_id'], ['departments.id'],
            name='fk_allowed_dept_department_id', ondelete='CASCADE',
        ),
        sa.PrimaryKeyConstraint('course_id', 'department_id'),
    )


def downgrade() -> None:
    op.drop_table('course_allowed_departments')
