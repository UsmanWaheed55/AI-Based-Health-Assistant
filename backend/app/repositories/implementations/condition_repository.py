"""Condition repository implementation."""

from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.domain.interfaces.condition_repository import IConditionRepository
from app.infrastructure.database.models.condition import Condition
from app.infrastructure.database.models.condition_symptom import ConditionSymptom


class ConditionRepository(IConditionRepository):
    """SQLAlchemy implementation of condition repository."""

    def __init__(self, session: AsyncSession):
        """Initialize repository with database session.

        Args:
            session: SQLAlchemy async session
        """
        self.session = session

    async def find_by_symptom_ids(
        self, symptom_ids: list[UUID]
    ) -> list[tuple[Condition, list[ConditionSymptom]]]:
        """Find conditions that match given symptom IDs with their mappings.

        Args:
            symptom_ids: List of symptom UUIDs

        Returns:
            List of tuples (Condition, List of matching ConditionSymptom records)
        """
        if not symptom_ids:
            return []

        # Find all condition_symptom mappings for the given symptoms
        stmt = (
            select(ConditionSymptom)
            .where(ConditionSymptom.symptom_id.in_(symptom_ids))
            .options(selectinload(ConditionSymptom.condition))
        )
        result = await self.session.execute(stmt)
        condition_symptoms = result.scalars().all()

        # Group by condition
        condition_map: dict[UUID, tuple[Condition, list[ConditionSymptom]]] = {}
        for cs in condition_symptoms:
            if cs.condition_id not in condition_map:
                condition_map[cs.condition_id] = (cs.condition, [])
            condition_map[cs.condition_id][1].append(cs)

        return list(condition_map.values())

    async def find_by_id(self, condition_id: UUID) -> Condition | None:
        """Find condition by ID.

        Args:
            condition_id: Condition UUID

        Returns:
            Condition model or None
        """
        stmt = select(Condition).where(Condition.id == condition_id)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()
