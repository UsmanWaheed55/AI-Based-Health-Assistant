"""Prediction model."""

from __future__ import annotations

import uuid
from typing import TYPE_CHECKING

from sqlalchemy import Float, ForeignKey, Index, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.infrastructure.database.models.base import Base, TimestampMixin
from app.infrastructure.database.types import GUID

if TYPE_CHECKING:
    from app.infrastructure.database.models.condition import Condition
    from app.infrastructure.database.models.symptom_check import SymptomCheck
    from app.infrastructure.database.models.user import User


class Prediction(Base, TimestampMixin):
    """Disease prediction result model."""

    __tablename__ = "predictions"

    id: Mapped[uuid.UUID] = mapped_column(
        GUID, primary_key=True, default=uuid.uuid4, nullable=False
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        GUID, ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    symptom_check_id: Mapped[uuid.UUID] = mapped_column(
        GUID, ForeignKey("symptom_checks.id", ondelete="CASCADE"), nullable=False
    )
    condition_id: Mapped[uuid.UUID] = mapped_column(
        GUID, ForeignKey("conditions.id", ondelete="RESTRICT"), nullable=False
    )
    confidence_score: Mapped[float] = mapped_column(
        Float, nullable=False, comment="Prediction confidence (0.0 to 1.0)"
    )
    model_version: Mapped[str | None] = mapped_column(
        String(50), nullable=True, comment="ML model version used"
    )
    is_reviewed: Mapped[bool] = mapped_column(
        default=False, nullable=False, comment="Reviewed by medical professional"
    )

    # Relationships
    user: Mapped[User] = relationship("User", back_populates="predictions")
    symptom_check: Mapped[SymptomCheck] = relationship("SymptomCheck", back_populates="predictions")
    condition: Mapped[Condition] = relationship("Condition", back_populates="predictions")

    __table_args__ = (
        Index("ix_predictions_user", "user_id"),
        Index("ix_predictions_symptom_check", "symptom_check_id"),
        Index("ix_predictions_condition", "condition_id"),
        Index("ix_predictions_confidence", "confidence_score"),
        Index("ix_predictions_created", "created_at"),
    )

    def __repr__(self) -> str:
        """String representation."""
        return (
            f"<Prediction(id={self.id}, condition_id={self.condition_id}, "
            f"confidence={self.confidence_score})>"
        )
