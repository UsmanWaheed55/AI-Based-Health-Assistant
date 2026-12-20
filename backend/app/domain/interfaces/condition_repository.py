"""Condition repository interface."""

from abc import ABC, abstractmethod
from uuid import UUID

from app.infrastructure.database.models.condition import Condition
from app.infrastructure.database.models.condition_symptom import ConditionSymptom


class IConditionRepository(ABC):
    """Interface for condition repository."""

    @abstractmethod
    async def find_by_symptom_ids(
        self, symptom_ids: list[UUID]
    ) -> list[tuple[Condition, list[ConditionSymptom]]]:
        """Find conditions that match given symptom IDs with their mappings.

        Args:
            symptom_ids: List of symptom UUIDs

        Returns:
            List of tuples (Condition, List of matching ConditionSymptom records)
        """
        pass

    @abstractmethod
    async def find_by_id(self, condition_id: UUID) -> Condition | None:
        """Find condition by ID.

        Args:
            condition_id: Condition UUID

        Returns:
            Condition model or None
        """
        pass
