"""EmergencyRule model."""

from __future__ import annotations

import uuid
from typing import TYPE_CHECKING

from sqlalchemy import Enum, ForeignKey, Index, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.infrastructure.database.models.base import Base, TimestampMixin
from app.infrastructure.database.models.enums import Urgency
from app.infrastructure.database.types import GUID

if TYPE_CHECKING:
    from app.infrastructure.database.models.condition import Condition


class EmergencyRule(Base, TimestampMixin):
    """Emergency rule for critical symptom combinations."""

    __tablename__ = "emergency_rules"

    id: Mapped[uuid.UUID] = mapped_column(
        GUID, primary_key=True, default=uuid.uuid4, nullable=False
    )
    condition_id: Mapped[uuid.UUID] = mapped_column(
        GUID, ForeignKey("conditions.id", ondelete="CASCADE"), nullable=False
    )
    rule_name: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    urgency: Mapped[Urgency] = mapped_column(
        Enum(Urgency, values_callable=lambda x: [e.value for e in x]),
        default=Urgency.URGENT,
        nullable=False,
    )
    action_required: Mapped[str] = mapped_column(
        Text, nullable=False, comment="Required immediate action"
    )
    is_active: Mapped[bool] = mapped_column(default=True, nullable=False)

    # Relationships
    condition: Mapped[Condition] = relationship("Condition", back_populates="emergency_rules")

    __table_args__ = (
        Index("ix_emergency_rules_condition", "condition_id"),
        Index("ix_emergency_rules_urgency", "urgency"),
        Index("ix_emergency_rules_active", "is_active"),
    )

    def __repr__(self) -> str:
        """String representation."""
        return f"<EmergencyRule(id={self.id}, rule_name={self.rule_name}, urgency={self.urgency})>"
