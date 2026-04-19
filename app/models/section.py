from datetime import time as time_type

from sqlalchemy import (
    Boolean, CheckConstraint, ForeignKey, Index, Integer,
    String, Time, UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import AuditMixin, Base, TimestampMixin


class Section(Base, TimestampMixin, AuditMixin):
    __tablename__ = "sections"
    __table_args__ = (
        UniqueConstraint("section_code", "semester_id", name="uq_section_code_semester"),
        CheckConstraint("end_time > start_time", name="ck_section_times"),
        CheckConstraint(
            "section_type IN ('lecture','tutorial','lab')",
            name="ck_section_type",
        ),
        CheckConstraint(
            "day_of_week IN ('sunday','monday','tuesday','wednesday','thursday','friday','saturday')",
            name="ck_section_day",
        ),
        CheckConstraint("capacity > 0", name="ck_section_capacity"),
        # Single-column indexes
        Index("ix_sections_course_id",      "course_id"),
        Index("ix_sections_semester_id",    "semester_id"),
        Index("ix_sections_instructor_id",  "instructor_id"),
        Index("ix_sections_section_type",   "section_type"),
        # Composite indexes
        Index("ix_sections_course_semester",      "course_id", "semester_id"),
        Index("ix_sections_course_semester_type", "course_id", "semester_id", "section_type"),
        Index("ix_sections_instructor_semester_day", "instructor_id", "semester_id", "day_of_week"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    course_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("courses.id"), nullable=False
    )
    semester_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("semesters.id"), nullable=False
    )
    instructor_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("instructors.id"), nullable=False
    )

    # section_number groups all types of the same cohort together:
    # CS201-LEC-01, CS201-TUT-01, CS201-LAB-01 all share section_number=1.
    # A student enrolling in "section 1 of CS201" gets all three.
    section_number: Mapped[int] = mapped_column(Integer, nullable=False)
    section_code: Mapped[str] = mapped_column(String(30), nullable=False)
    section_type: Mapped[str] = mapped_column(String(20), nullable=False)
    day_of_week: Mapped[str] = mapped_column(String(10), nullable=False)
    start_time: Mapped[time_type] = mapped_column(Time, nullable=False)
    end_time: Mapped[time_type] = mapped_column(Time, nullable=False)
    location: Mapped[str | None] = mapped_column(String(100), nullable=True)
    capacity: Mapped[int] = mapped_column(Integer, nullable=False)
    is_active: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=True, server_default="true"
    )
