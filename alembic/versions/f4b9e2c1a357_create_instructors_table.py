"""create_instructors_table

Revision ID: f4b9e2c1a357
Revises: d785ab70b9ff
Create Date: 2026-04-13 18:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'f4b9e2c1a357'
down_revision: Union[str, Sequence[str], None] = 'd785ab70b9ff'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.create_table(
        'instructors',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('first_name', sa.String(length=100), nullable=False),
        sa.Column('last_name', sa.String(length=100), nullable=False),
        sa.Column('phone', sa.String(length=20), nullable=True),
        sa.Column('hire_date', sa.Date(), nullable=False),
        sa.Column('employment_type', sa.String(length=20), server_default='full_time', nullable=False),
        sa.Column('rank', sa.String(length=50), server_default='lecturer', nullable=False),
        sa.Column('department_id', sa.Integer(), nullable=False),
        sa.Column('is_active', sa.Boolean(), server_default='true', nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('created_by', sa.Integer(), nullable=True),
        sa.Column('updated_by', sa.Integer(), nullable=True),
        sa.CheckConstraint(
            "employment_type IN ('full_time','part_time','adjunct','visiting')",
            name='ck_instructor_employment_type',
        ),
        sa.CheckConstraint(
            "rank IN ('teaching_assistant','lecturer','assistant_professor','associate_professor','professor')",
            name='ck_instructor_rank',
        ),
        sa.ForeignKeyConstraint(['department_id'], ['departments.id'], name='fk_instructor_department_id'),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index('ix_instructors_department_id', 'instructors', ['department_id'], unique=False)
    op.create_index('ix_instructors_is_active', 'instructors', ['is_active'], unique=False)
    op.create_index('ix_instructors_employment_type', 'instructors', ['employment_type'], unique=False)
    op.create_index('ix_instructors_rank', 'instructors', ['rank'], unique=False)


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_index('ix_instructors_rank', table_name='instructors')
    op.drop_index('ix_instructors_employment_type', table_name='instructors')
    op.drop_index('ix_instructors_is_active', table_name='instructors')
    op.drop_index('ix_instructors_department_id', table_name='instructors')
    op.drop_table('instructors')
