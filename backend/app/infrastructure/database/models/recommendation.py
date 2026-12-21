"""Recommendation model."""

from __future__ import annotations

import uuid
from typing import TYPE_CHECKING

from sqlalchemy import Boolean, Enum, ForeignKey, Index, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.infrastructure.database.models.base import Base, TimestampMixin
from app.infrastructure.database.models.enums import RecommendationType
from app.infrastructure.database.types import GUID

if TYPE_CHECKING:
    from app.infrastructure.database.models.condition import Condition


class Recommendation(Base, TimestampMixin):
    """Health recommendation model."""

    __tablename__ = "recommendations"

    id: Mapped[uuid.UUID] = mapped_column(
        GUID, primary_key=True, default=uuid.uuid4, nullable=False
    )
    condition_id: Mapped[uuid.UUID] = mapped_column(
        GUID, ForeignKey("conditions.id", ondelete="CASCADE"), nullable=False
    )
    recommendation_type: Mapped[RecommendationType] = mapped_column(
        Enum(RecommendationType, values_callable=lambda x: [e.value for e in x]),
        nullable=False,
    )
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    content: Mapped[str] = mapped_column(
        Text,
        nullable=False,
        comment="Preliminary recommendation content - requires medical professional review",
    )
    is_approved: Mapped[bool] = mapped_column(
        Boolean, default=False, nullable=False, comment="Approved by medical professional"
    )
    priority: Mapped[int] = mapped_column(
        default=5, nullable=False, comment="Display priority (1=highest, 10=lowest)"
    )
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    # Relationships
    condition: Mapped[Condition] = relationship("Condition", back_populates="recommendations")

    __table_args__ = (
        Index("ix_recommendations_condition", "condition_id"),
        Index("ix_recommendations_type", "recommendation_type"),
        Index("ix_recommendations_approved", "is_approved"),
        Index("ix_recommendations_active", "is_active"),
    )

    def __repr__(self) -> str:
        """String representation."""
        return (
            f"<Recommendation(id={self.id}, title={self.title}, "
            f"type={self.recommendation_type})>"
        )
