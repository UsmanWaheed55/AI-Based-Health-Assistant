"""Recommendation repository implementation."""

from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.domain.interfaces.recommendation_repository import IRecommendationRepository
from app.infrastructure.database.models.condition import Condition
from app.infrastructure.database.models.enums import RecommendationType, Severity
from app.infrastructure.database.models.recommendation import Recommendation


class RecommendationRepository(IRecommendationRepository):
    """SQLAlchemy implementation of recommendation repository."""

    def __init__(self, session: AsyncSession):
        """Initialize repository with database session.

        Args:
            session: SQLAlchemy async session
        """
        self.session = session

    async def find_by_condition_id(self, condition_id: UUID) -> list[Recommendation]:
        """Find active recommendations for a specific condition.

        Args:
            condition_id: Condition UUID

        Returns:
            List of Recommendation models ordered by priority
        """
        stmt = (
            select(Recommendation)
            .where(
                Recommendation.condition_id == condition_id,
                Recommendation.is_active == True,  # noqa: E712
            )
            .order_by(Recommendation.priority.asc(), Recommendation.created_at.desc())
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def find_by_severity(self, severity: Severity) -> list[Recommendation]:
        """Find recommendations for conditions with given severity level.

        Args:
            severity: Severity level

        Returns:
            List of Recommendation models ordered by priority
        """
        stmt = (
            select(Recommendation)
            .join(Condition, Recommendation.condition_id == Condition.id)
            .where(
                Condition.severity == severity,
                Recommendation.is_active == True,  # noqa: E712
            )
            .options(selectinload(Recommendation.condition))
            .order_by(Recommendation.priority.asc(), Recommendation.created_at.desc())
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def find_by_type(
        self, condition_id: UUID, recommendation_type: RecommendationType
    ) -> list[Recommendation]:
        """Find recommendations of specific type for a condition.

        Args:
            condition_id: Condition UUID
            recommendation_type: Type of recommendation

        Returns:
            List of Recommendation models
        """
        stmt = (
            select(Recommendation)
            .where(
                Recommendation.condition_id == condition_id,
                Recommendation.recommendation_type == recommendation_type,
                Recommendation.is_active == True,  # noqa: E712
            )
            .order_by(Recommendation.priority.asc())
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())
