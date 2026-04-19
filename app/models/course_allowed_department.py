from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base

if TYPE_CHECKING:
    from app.models.department import Department


class CourseAllowedDepartment(Base):
    """
    Associative M2M between courses and departments.
    credits_override lets each department offer the course with a different credit count
    (e.g. CS101 is 3 credits for CS dept but 4 for Math dept).
    NULL means the department uses the course's default credits.
    """
    __tablename__ = "course_allowed_departments"

    course_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("courses.id", ondelete="CASCADE"), primary_key=True
    )
    department_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("departments.id", ondelete="CASCADE"), primary_key=True
    )
    credits_override: Mapped[int | None] = mapped_column(Integer, nullable=True)

    department: Mapped[Department] = relationship(
        "Department", foreign_keys=[department_id], lazy="selectin"
    )
