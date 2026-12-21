"""ConditionSymptom association model."""

from __future__ import annotations

import uuid
from typing import TYPE_CHECKING

from sqlalchemy import Float, ForeignKey, Index
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.infrastructure.database.models.base import Base, TimestampMixin
from app.infrastructure.database.types import GUID

if TYPE_CHECKING:
    from app.infrastructure.database.models.condition import Condition
    from app.infrastructure.database.models.symptom import Symptom


class ConditionSymptom(Base, TimestampMixin):
    """Association between conditions and symptoms with weight."""

    __tablename__ = "condition_symptoms"

    id: Mapped[uuid.UUID] = mapped_column(
        GUID, primary_key=True, default=uuid.uuid4, nullable=False
    )
    condition_id: Mapped[uuid.UUID] = mapped_column(
        GUID, ForeignKey("conditions.id", ondelete="CASCADE"), nullable=False
    )
    symptom_id: Mapped[uuid.UUID] = mapped_column(
        GUID, ForeignKey("symptoms.id", ondelete="CASCADE"), nullable=False
    )
    weight: Mapped[float] = mapped_column(
        Float, default=1.0, nullable=False, comment="Diagnostic weight (0.0 to 1.0)"
    )
    is_primary: Mapped[bool] = mapped_column(
        default=False, nullable=False, comment="Whether this is a primary/key symptom"
    )

    # Relationships
    condition: Mapped[Condition] = relationship("Condition", back_populates="condition_symptoms")
    symptom: Mapped[Symptom] = relationship("Symptom", back_populates="condition_symptoms")

    __table_args__ = (
        Index("ix_condition_symptoms_condition", "condition_id"),
        Index("ix_condition_symptoms_symptom", "symptom_id"),
        Index("ix_condition_symptoms_weight", "weight"),
    )

    def __repr__(self) -> str:
        """String representation."""
        return (
            f"<ConditionSymptom(condition_id={self.condition_id}, "
            f"symptom_id={self.symptom_id}, weight={self.weight})>"
        )
