from datetime import date

from sqlalchemy import Boolean, CheckConstraint, Date, Index, Integer, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import AuditMixin, Base, TimestampMixin


class Semester(Base, TimestampMixin, AuditMixin):
    __tablename__ = "semesters"
    __table_args__ = (
        CheckConstraint("end_date > start_date", name="ck_semester_dates"),
        UniqueConstraint("name", "year", name="uq_semester_name_year"),
        Index("ix_semesters_is_active", "is_active"),
        Index("ix_semesters_year", "year"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(50), nullable=False)
    year: Mapped[int] = mapped_column(Integer, nullable=False)
    start_date: Mapped[date] = mapped_column(Date, nullable=False)
    end_date: Mapped[date] = mapped_column(Date, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=False, server_default="false", nullable=False)
