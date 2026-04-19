from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import AuditMixin, Base, TimestampMixin

if TYPE_CHECKING:
    from app.models.instructor import Instructor


class Department(Base, TimestampMixin, AuditMixin):
    __tablename__ = "departments"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    code: Mapped[str] = mapped_column(String(10), unique=True, nullable=False, index=True)
    head_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("instructors.id", name="fk_department_head_id"), nullable=True
    )

    head: Mapped[Instructor | None] = relationship(
        "Instructor", foreign_keys=[head_id], lazy="selectin"
    )
