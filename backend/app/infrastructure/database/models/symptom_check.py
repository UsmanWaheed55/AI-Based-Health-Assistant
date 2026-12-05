"""SymptomCheck model."""

from __future__ import annotations

import uuid
from typing import TYPE_CHECKING

from sqlalchemy import ARRAY, ForeignKey, Index, String, Uuid
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.infrastructure.database.models.base import Base, TimestampMixin

if TYPE_CHECKING:
    from app.infrastructure.database.models.prediction import Prediction
    from app.infrastructure.database.models.user import User


class SymptomCheck(Base, TimestampMixin):
    """User symptom check session model."""

    __tablename__ = "symptom_checks"

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid, primary_key=True, default=uuid.uuid4, nullable=False
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        Uuid, ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    reported_symptoms: Mapped[list[str]] = mapped_column(
        ARRAY(String), nullable=False, comment="List of symptom IDs reported by user"
    )
    session_data: Mapped[str | None] = mapped_column(
        String, nullable=True, comment="JSON session data for multi-step checks"
    )

    # Relationships
    user: Mapped[User] = relationship("User", back_populates="symptom_checks")
    predictions: Mapped[list[Prediction]] = relationship(
        "Prediction", back_populates="symptom_check", cascade="all, delete-orphan"
    )

    __table_args__ = (
        Index("ix_symptom_checks_user", "user_id"),
        Index("ix_symptom_checks_created", "created_at"),
    )

    def __repr__(self) -> str:
        """String representation."""
        return f"<SymptomCheck(id={self.id}, user_id={self.user_id})>"
