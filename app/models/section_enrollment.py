from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import DateTime, ForeignKey, Index, Integer, UniqueConstraint, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base

if TYPE_CHECKING:
    from app.models.enrollment import Enrollment


class SectionEnrollment(Base):
    __tablename__ = "section_enrollments"
    __table_args__ = (
        UniqueConstraint("enrollment_id", "section_id", name="uq_section_enrollment"),
        Index("ix_section_enrollments_enrollment_id", "enrollment_id"),
        Index("ix_section_enrollments_section_id", "section_id"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    enrollment_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("enrollments.id", ondelete="CASCADE"), nullable=False
    )
    section_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("sections.id"), nullable=False
    )
    created_at: Mapped[object] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    created_by: Mapped[int | None] = mapped_column(Integer, nullable=True)

    enrollment: Mapped[Enrollment] = relationship(
        "Enrollment", back_populates="section_enrollments"
    )
