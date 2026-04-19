"""create_sections_table

Revision ID: b3c4d5e6f7a8
Revises: a2b3c4d5e6f7
Create Date: 2026-04-13 20:01:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = 'b3c4d5e6f7a8'
down_revision: Union[str, Sequence[str], None] = 'a2b3c4d5e6f7'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        'sections',
        sa.Column('id',             sa.Integer(),      autoincrement=True, nullable=False),
        sa.Column('course_id',      sa.Integer(),      nullable=False),
        sa.Column('semester_id',    sa.Integer(),      nullable=False),
        sa.Column('instructor_id',  sa.Integer(),      nullable=False),
        sa.Column('section_number', sa.Integer(),      nullable=False),
        sa.Column('section_code',   sa.String(30),     nullable=False),
        sa.Column('section_type',   sa.String(20),     nullable=False),
        sa.Column('day_of_week',    sa.String(10),     nullable=False),
        sa.Column('start_time',     sa.Time(),         nullable=False),
        sa.Column('end_time',       sa.Time(),         nullable=False),
        sa.Column('location',       sa.String(100),    nullable=True),
        sa.Column('capacity',       sa.Integer(),      nullable=False),
        sa.Column('is_active',      sa.Boolean(),      server_default='true', nullable=False),
        sa.Column('created_at',     sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at',     sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('created_by',     sa.Integer(),      nullable=True),
        sa.Column('updated_by',     sa.Integer(),      nullable=True),
        sa.CheckConstraint("end_time > start_time",                                                   name='ck_section_times'),
        sa.CheckConstraint("section_type IN ('lecture','tutorial','lab')",                            name='ck_section_type'),
        sa.CheckConstraint("day_of_week IN ('sunday','monday','tuesday','wednesday','thursday','friday','saturday')", name='ck_section_day'),
        sa.CheckConstraint("capacity > 0",                                                            name='ck_section_capacity'),
        sa.ForeignKeyConstraint(['course_id'],     ['courses.id'],     name='fk_section_course_id'),
        sa.ForeignKeyConstraint(['semester_id'],   ['semesters.id'],   name='fk_section_semester_id'),
        sa.ForeignKeyConstraint(['instructor_id'], ['instructors.id'], name='fk_section_instructor_id'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('section_code', 'semester_id', name='uq_section_code_semester'),
    )
    # Single-column
    op.create_index('ix_sections_course_id',     'sections', ['course_id'],     unique=False)
    op.create_index('ix_sections_semester_id',   'sections', ['semester_id'],   unique=False)
    op.create_index('ix_sections_instructor_id', 'sections', ['instructor_id'], unique=False)
    op.create_index('ix_sections_section_type',  'sections', ['section_type'],  unique=False)
    # Composite
    op.create_index('ix_sections_course_semester',          'sections', ['course_id', 'semester_id'],                  unique=False)
    op.create_index('ix_sections_course_semester_type',     'sections', ['course_id', 'semester_id', 'section_type'],  unique=False)
    op.create_index('ix_sections_instructor_semester_day',  'sections', ['instructor_id', 'semester_id', 'day_of_week'], unique=False)


def downgrade() -> None:
    op.drop_index('ix_sections_instructor_semester_day', table_name='sections')
    op.drop_index('ix_sections_course_semester_type',    table_name='sections')
    op.drop_index('ix_sections_course_semester',         table_name='sections')
    op.drop_index('ix_sections_section_type',            table_name='sections')
    op.drop_index('ix_sections_instructor_id',           table_name='sections')
    op.drop_index('ix_sections_semester_id',             table_name='sections')
    op.drop_index('ix_sections_course_id',               table_name='sections')
    op.drop_table('sections')
