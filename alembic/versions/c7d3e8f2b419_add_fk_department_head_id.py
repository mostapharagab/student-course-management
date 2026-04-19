"""add_fk_department_head_id

Revision ID: c7d3e8f2b419
Revises: f4b9e2c1a357
Create Date: 2026-04-13 18:30:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'c7d3e8f2b419'
down_revision: Union[str, Sequence[str], None] = 'f4b9e2c1a357'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Add FK constraint from departments.head_id to instructors.id."""
    op.create_foreign_key(
        'fk_department_head_id',
        'departments', 'instructors',
        ['head_id'], ['id'],
    )


def downgrade() -> None:
    """Drop FK constraint from departments.head_id."""
    op.drop_constraint('fk_department_head_id', 'departments', type_='foreignkey')
