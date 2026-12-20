"""Symptom repository interface."""

from abc import ABC, abstractmethod
from uuid import UUID

from app.infrastructure.database.models.symptom import Symptom


class ISymptomRepository(ABC):
    """Interface for symptom repository."""

    @abstractmethod
    async def find_by_names(self, symptom_names: list[str]) -> list[Symptom]:
        """Find symptoms by their names (case-insensitive).

        Args:
            symptom_names: List of symptom names to search for

        Returns:
            List of matching Symptom models
        """
        pass

    @abstractmethod
    async def find_by_id(self, symptom_id: UUID) -> Symptom | None:
        """Find symptom by ID.

        Args:
            symptom_id: Symptom UUID

        Returns:
            Symptom model or None
        """
        pass
