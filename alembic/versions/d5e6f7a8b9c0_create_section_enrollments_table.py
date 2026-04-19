"""create_section_enrollments_table

Revision ID: d5e6f7a8b9c0
Revises: c4d5e6f7a8b9
Create Date: 2026-04-13 21:01:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = 'd5e6f7a8b9c0'
down_revision: Union[str, Sequence[str], None] = 'c4d5e6f7a8b9'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        'section_enrollments',
        sa.Column('id',            sa.Integer(),               autoincrement=True, nullable=False),
        sa.Column('enrollment_id', sa.Integer(),               nullable=False),
        sa.Column('section_id',    sa.Integer(),               nullable=False),
        sa.Column('created_at',    sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('created_by',    sa.Integer(),               nullable=True),
        sa.ForeignKeyConstraint(
            ['enrollment_id'], ['enrollments.id'],
            name='fk_section_enrollment_enrollment_id',
            ondelete='CASCADE',
        ),
        sa.ForeignKeyConstraint(
            ['section_id'], ['sections.id'],
            name='fk_section_enrollment_section_id',
        ),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('enrollment_id', 'section_id', name='uq_section_enrollment'),
    )
    op.create_index('ix_section_enrollments_enrollment_id', 'section_enrollments', ['enrollment_id'], unique=False)
    op.create_index('ix_section_enrollments_section_id',    'section_enrollments', ['section_id'],    unique=False)


def downgrade() -> None:
    op.drop_index('ix_section_enrollments_section_id',    table_name='section_enrollments')
    op.drop_index('ix_section_enrollments_enrollment_id', table_name='section_enrollments')
    op.drop_table('section_enrollments')
