"""Emergency rule repository interface."""

from abc import ABC, abstractmethod
from uuid import UUID

from app.infrastructure.database.models.emergency_rule import EmergencyRule


class IEmergencyRuleRepository(ABC):
    """Interface for emergency rule repository."""

    @abstractmethod
    async def find_active_by_condition_ids(self, condition_ids: list[UUID]) -> list[EmergencyRule]:
        """Find active emergency rules for given condition IDs.

        Args:
            condition_ids: List of condition UUIDs

        Returns:
            List of active EmergencyRule models ordered by urgency (most urgent first)
        """
        pass
