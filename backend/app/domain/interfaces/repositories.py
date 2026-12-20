"""Repository interfaces for domain layer."""

from abc import ABC, abstractmethod
from typing import Any


class IBaseRepository(ABC):
    """Base repository interface.

    All repositories should inherit from this.
    """

    @abstractmethod
    async def save(self, entity: Any) -> Any:
        """Save an entity.

        Args:
            entity: Entity to save

        Returns:
            Saved entity
        """
        pass

    @abstractmethod
    async def get_by_id(self, entity_id: str) -> Any:
        """Get entity by ID.

        Args:
            entity_id: Entity ID

        Returns:
            Entity or None
        """
        pass

    @abstractmethod
    async def delete(self, entity_id: str) -> bool:
        """Delete an entity.

        Args:
            entity_id: Entity ID

        Returns:
            True if deleted, False otherwise
        """
        pass
