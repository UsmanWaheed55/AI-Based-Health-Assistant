"""Condition model."""

from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import Enum, Index, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.infrastructure.database.models.base import Base, TimestampMixin, UUIDMixin
from app.infrastructure.database.models.enums import Severity

if TYPE_CHECKING:
    from app.infrastructure.database.models.condition_symptom import ConditionSymptom
    from app.infrastructure.database.models.emergency_rule import EmergencyRule
    from app.infrastructure.database.models.prediction import Prediction
    from app.infrastructure.database.models.recommendation import Recommendation


class Condition(Base, UUIDMixin, TimestampMixin):
    """Condition (disease/disorder) model."""

    __tablename__ = "conditions"

    name: Mapped[str] = mapped_column(String(255), unique=True, nullable=False, index=True)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    severity: Mapped[Severity] = mapped_column(
        Enum(Severity, values_callable=lambda x: [e.value for e in x]),
        default=Severity.MODERATE,
        nullable=False,
    )
    icd_code: Mapped[str | None] = mapped_column(String(50), nullable=True, index=True)
    common_name: Mapped[str | None] = mapped_column(String(255), nullable=True)

    # Relationships
    condition_symptoms: Mapped[list[ConditionSymptom]] = relationship(
        "ConditionSymptom", back_populates="condition", cascade="all, delete-orphan"
    )
    emergency_rules: Mapped[list[EmergencyRule]] = relationship(
        "EmergencyRule", back_populates="condition", cascade="all, delete-orphan"
    )
    recommendations: Mapped[list[Recommendation]] = relationship(
        "Recommendation", back_populates="condition", cascade="all, delete-orphan"
    )
    predictions: Mapped[list[Prediction]] = relationship("Prediction", back_populates="condition")

    __table_args__ = (
        Index("ix_conditions_name", "name"),
        Index("ix_conditions_severity", "severity"),
    )

    def __repr__(self) -> str:
        """String representation."""
        return f"<Condition(id={self.id}, name={self.name}, severity={self.severity})>"
