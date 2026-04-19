from datetime import date

from sqlalchemy import Boolean, CheckConstraint, Date, ForeignKey, Index, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import AuditMixin, Base, TimestampMixin

EMPLOYMENT_TYPES = ("full_time", "part_time", "adjunct", "visiting")
RANKS = ("teaching_assistant", "lecturer", "assistant_professor", "associate_professor", "professor")


class Instructor(Base, TimestampMixin, AuditMixin):
    __tablename__ = "instructors"
    __table_args__ = (
        CheckConstraint(
            "employment_type IN ('full_time','part_time','adjunct','visiting')",
            name="ck_instructor_employment_type",
        ),
        CheckConstraint(
            "rank IN ('teaching_assistant','lecturer','assistant_professor','associate_professor','professor')",
            name="ck_instructor_rank",
        ),
        Index("ix_instructors_department_id", "department_id"),
        Index("ix_instructors_is_active", "is_active"),
        Index("ix_instructors_employment_type", "employment_type"),
        Index("ix_instructors_rank", "rank"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    first_name: Mapped[str] = mapped_column(String(100), nullable=False)
    last_name: Mapped[str] = mapped_column(String(100), nullable=False)
    phone: Mapped[str | None] = mapped_column(String(20), nullable=True)
    hire_date: Mapped[date] = mapped_column(Date, nullable=False)
    employment_type: Mapped[str] = mapped_column(
        String(20), nullable=False, default="full_time", server_default="full_time"
    )
    rank: Mapped[str] = mapped_column(
        String(50), nullable=False, default="lecturer", server_default="lecturer"
    )
    department_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("departments.id"), nullable=False
    )
    is_active: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=True, server_default="true"
    )
