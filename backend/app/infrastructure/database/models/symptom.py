"""Symptom model."""

from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import Index, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.infrastructure.database.models.base import Base, TimestampMixin, UUIDMixin

if TYPE_CHECKING:
    from app.infrastructure.database.models.condition_symptom import ConditionSymptom


class Symptom(Base, UUIDMixin, TimestampMixin):
    """Symptom model."""

    __tablename__ = "symptoms"

    name: Mapped[str] = mapped_column(String(255), unique=True, nullable=False, index=True)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    common_name: Mapped[str | None] = mapped_column(String(255), nullable=True)

    # Relationships
    condition_symptoms: Mapped[list[ConditionSymptom]] = relationship(
        "ConditionSymptom", back_populates="symptom", cascade="all, delete-orphan"
    )

    __table_args__ = (Index("ix_symptoms_name", "name"),)

    def __repr__(self) -> str:
        """String representation."""
        return f"<Symptom(id={self.id}, name={self.name})>"
