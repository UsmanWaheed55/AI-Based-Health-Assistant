"""Symptom check repository interface."""

from abc import ABC, abstractmethod
from uuid import UUID

from app.infrastructure.database.models.symptom_check import SymptomCheck


class ISymptomCheckRepository(ABC):
    """Interface for symptom check repository."""

    @abstractmethod
    async def create(self, symptom_check: SymptomCheck) -> SymptomCheck:
        """Create a new symptom check record.

        Args:
            symptom_check: SymptomCheck model to persist

        Returns:
            Persisted SymptomCheck model
        """
        pass

    @abstractmethod
    async def find_by_id(self, check_id: UUID) -> SymptomCheck | None:
        """Find symptom check by ID.

        Args:
            check_id: SymptomCheck UUID

        Returns:
            SymptomCheck model or None
        """
        pass

    @abstractmethod
    async def find_by_user_id(self, user_id: UUID, limit: int = 10) -> list[SymptomCheck]:
        """Find symptom checks for a user.

        Args:
            user_id: User UUID
            limit: Maximum number of records to return

        Returns:
            List of SymptomCheck models
        """
        pass
