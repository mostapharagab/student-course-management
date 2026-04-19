from datetime import date

from sqlalchemy import CheckConstraint, Date, ForeignKey, Index, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import AuditMixin, Base, TimestampMixin

ENROLLMENT_STATUSES = ("active", "graduated", "suspended", "withdrawn", "on_leave")


class Student(Base, TimestampMixin, AuditMixin):
    __tablename__ = "students"
    __table_args__ = (
        CheckConstraint(
            "enrollment_status IN ('active','graduated','suspended','withdrawn','on_leave')",
            name="ck_student_enrollment_status",
        ),
        Index("ix_students_enrollment_no", "enrollment_no", unique=True),
        Index("ix_students_department_id", "department_id"),
        Index("ix_students_enrollment_status", "enrollment_status"),
        Index("ix_students_class_year", "class_year"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    enrollment_no: Mapped[str] = mapped_column(String(20), unique=True, nullable=False)
    first_name: Mapped[str] = mapped_column(String(100), nullable=False)
    last_name: Mapped[str] = mapped_column(String(100), nullable=False)
    phone: Mapped[str | None] = mapped_column(String(20), nullable=True)
    date_of_birth: Mapped[date | None] = mapped_column(Date, nullable=True)
    address: Mapped[str | None] = mapped_column(Text, nullable=True)
    class_year: Mapped[int] = mapped_column(Integer, nullable=False)
    department_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("departments.id"), nullable=False
    )
    enrollment_status: Mapped[str] = mapped_column(
        String(20), nullable=False, default="active", server_default="active"
    )
