from __future__ import annotations

from datetime import date, datetime
from typing import TYPE_CHECKING

from sqlalchemy import (
    CheckConstraint, Date, DateTime, ForeignKey, Index,
    Integer, String, UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import AuditMixin, Base, TimestampMixin

if TYPE_CHECKING:
    from app.models.section_enrollment import SectionEnrollment


class Enrollment(Base, TimestampMixin, AuditMixin):
    __tablename__ = "enrollments"
    __table_args__ = (
        UniqueConstraint("student_id", "course_id", "semester_id", name="uq_enrollment_student_course_semester"),
        CheckConstraint(
            "status IN ('active','completed','dropped','withdrawn','failed')",
            name="ck_enrollment_status",
        ),
        CheckConstraint(
            "grade IS NULL OR grade IN ('A+','A','A-','B+','B','B-','C+','C','C-','D+','D','D-','F','W','I')",
            name="ck_enrollment_grade",
        ),
        Index("ix_enrollments_student_id", "student_id"),
        Index("ix_enrollments_course_id", "course_id"),
        Index("ix_enrollments_semester_id", "semester_id"),
        Index("ix_enrollments_status", "status"),
        Index("ix_enrollments_student_semester", "student_id", "semester_id"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    student_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("students.id"), nullable=False
    )
    course_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("courses.id"), nullable=False
    )
    semester_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("semesters.id"), nullable=False
    )
    enrollment_date: Mapped[date] = mapped_column(Date, nullable=False)
    status: Mapped[str] = mapped_column(
        String(20), nullable=False, default="active", server_default="active"
    )
    grade: Mapped[str | None] = mapped_column(String(2), nullable=True)
    grade_date: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )

    section_enrollments: Mapped[list[SectionEnrollment]] = relationship(
        "SectionEnrollment", back_populates="enrollment", lazy="selectin",
        cascade="all, delete-orphan",
    )
