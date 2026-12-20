"""Recommendation repository interface."""

from abc import ABC, abstractmethod
from uuid import UUID

from app.infrastructure.database.models.enums import RecommendationType, Severity
from app.infrastructure.database.models.recommendation import Recommendation


class IRecommendationRepository(ABC):
    """Interface for recommendation repository."""

    @abstractmethod
    async def find_by_condition_id(self, condition_id: UUID) -> list[Recommendation]:
        """Find active recommendations for a specific condition.

        Args:
            condition_id: Condition UUID

        Returns:
            List of Recommendation models ordered by priority
        """
        pass

    @abstractmethod
    async def find_by_severity(self, severity: Severity) -> list[Recommendation]:
        """Find recommendations for conditions with given severity level.

        Args:
            severity: Severity level

        Returns:
            List of Recommendation models ordered by priority
        """
        pass

    @abstractmethod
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
        pass
