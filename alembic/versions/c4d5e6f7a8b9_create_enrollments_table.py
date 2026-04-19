"""create_enrollments_table

Revision ID: c4d5e6f7a8b9
Revises: b3c4d5e6f7a8
Create Date: 2026-04-13 21:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = 'c4d5e6f7a8b9'
down_revision: Union[str, Sequence[str], None] = 'b3c4d5e6f7a8'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        'enrollments',
        sa.Column('id',              sa.Integer(),                  autoincrement=True, nullable=False),
        sa.Column('student_id',      sa.Integer(),                  nullable=False),
        sa.Column('course_id',       sa.Integer(),                  nullable=False),
        sa.Column('semester_id',     sa.Integer(),                  nullable=False),
        sa.Column('enrollment_date', sa.Date(),                     nullable=False),
        sa.Column('status',          sa.String(20),                 nullable=False, server_default='active'),
        sa.Column('grade',           sa.String(2),                  nullable=True),
        sa.Column('grade_date',      sa.DateTime(timezone=True),    nullable=True),
        sa.Column('created_at',      sa.DateTime(timezone=True),    server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at',      sa.DateTime(timezone=True),    server_default=sa.text('now()'), nullable=False),
        sa.Column('created_by',      sa.Integer(),                  nullable=True),
        sa.Column('updated_by',      sa.Integer(),                  nullable=True),
        sa.CheckConstraint(
            "status IN ('active','completed','dropped','withdrawn','failed')",
            name='ck_enrollment_status',
        ),
        sa.CheckConstraint(
            "grade IS NULL OR grade IN ('A+','A','A-','B+','B','B-','C+','C','C-','D+','D','D-','F','W','I')",
            name='ck_enrollment_grade',
        ),
        sa.ForeignKeyConstraint(['student_id'],  ['students.id'],  name='fk_enrollment_student_id'),
        sa.ForeignKeyConstraint(['course_id'],   ['courses.id'],   name='fk_enrollment_course_id'),
        sa.ForeignKeyConstraint(['semester_id'], ['semesters.id'], name='fk_enrollment_semester_id'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('student_id', 'course_id', 'semester_id', name='uq_enrollment_student_course_semester'),
    )
    op.create_index('ix_enrollments_student_id',       'enrollments', ['student_id'],                   unique=False)
    op.create_index('ix_enrollments_course_id',        'enrollments', ['course_id'],                    unique=False)
    op.create_index('ix_enrollments_semester_id',      'enrollments', ['semester_id'],                  unique=False)
    op.create_index('ix_enrollments_status',           'enrollments', ['status'],                       unique=False)
    op.create_index('ix_enrollments_student_semester', 'enrollments', ['student_id', 'semester_id'],    unique=False)


def downgrade() -> None:
    op.drop_index('ix_enrollments_student_semester', table_name='enrollments')
    op.drop_index('ix_enrollments_status',           table_name='enrollments')
    op.drop_index('ix_enrollments_semester_id',      table_name='enrollments')
    op.drop_index('ix_enrollments_course_id',        table_name='enrollments')
    op.drop_index('ix_enrollments_student_id',       table_name='enrollments')
    op.drop_table('enrollments')
