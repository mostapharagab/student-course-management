"""create_students_table

Revision ID: b5e6a7d8c901
Revises: c7d3e8f2b419
Create Date: 2026-04-13 19:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'b5e6a7d8c901'
down_revision: Union[str, Sequence[str], None] = 'c7d3e8f2b419'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.create_table(
        'students',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('enrollment_no', sa.String(length=20), nullable=False),
        sa.Column('first_name', sa.String(length=100), nullable=False),
        sa.Column('last_name', sa.String(length=100), nullable=False),
        sa.Column('phone', sa.String(length=20), nullable=True),
        sa.Column('date_of_birth', sa.Date(), nullable=True),
        sa.Column('address', sa.Text(), nullable=True),
        sa.Column('class_year', sa.Integer(), nullable=False),
        sa.Column('department_id', sa.Integer(), nullable=False),
        sa.Column('enrollment_status', sa.String(length=20), server_default='active', nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('created_by', sa.Integer(), nullable=True),
        sa.Column('updated_by', sa.Integer(), nullable=True),
        sa.CheckConstraint(
            "enrollment_status IN ('active','graduated','suspended','withdrawn','on_leave')",
            name='ck_student_enrollment_status',
        ),
        sa.ForeignKeyConstraint(['department_id'], ['departments.id'], name='fk_student_department_id'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('enrollment_no', name='uq_student_enrollment_no'),
    )
    op.create_index('ix_students_enrollment_no', 'students', ['enrollment_no'], unique=True)
    op.create_index('ix_students_department_id', 'students', ['department_id'], unique=False)
    op.create_index('ix_students_enrollment_status', 'students', ['enrollment_status'], unique=False)
    op.create_index('ix_students_class_year', 'students', ['class_year'], unique=False)


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_index('ix_students_class_year', table_name='students')
    op.drop_index('ix_students_enrollment_status', table_name='students')
    op.drop_index('ix_students_department_id', table_name='students')
    op.drop_index('ix_students_enrollment_no', table_name='students')
    op.drop_table('students')
