"""Symptom repository implementation."""

from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.domain.interfaces.symptom_repository import ISymptomRepository
from app.infrastructure.database.models.symptom import Symptom


class SymptomRepository(ISymptomRepository):
    """SQLAlchemy implementation of symptom repository."""

    def __init__(self, session: AsyncSession):
        """Initialize repository with database session.

        Args:
            session: SQLAlchemy async session
        """
        self.session = session

    async def find_by_names(self, symptom_names: list[str]) -> list[Symptom]:
        """Find symptoms by their names (case-insensitive).

        Args:
            symptom_names: List of symptom names to search for

        Returns:
            List of matching Symptom models
        """
        if not symptom_names:
            return []

        # Normalize names to lowercase for comparison
        normalized_names = [name.lower().strip().replace(" ", "_") for name in symptom_names]

        stmt = select(Symptom).where(func.lower(Symptom.name).in_(normalized_names))
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def find_by_id(self, symptom_id: UUID) -> Symptom | None:
        """Find symptom by ID.

        Args:
            symptom_id: Symptom UUID

        Returns:
            Symptom model or None
        """
        stmt = select(Symptom).where(Symptom.id == symptom_id)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()
