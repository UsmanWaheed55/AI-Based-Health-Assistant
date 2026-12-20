"""Symptom check repository implementation."""

from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.domain.interfaces.symptom_check_repository import ISymptomCheckRepository
from app.infrastructure.database.models.symptom_check import SymptomCheck


class SymptomCheckRepository(ISymptomCheckRepository):
    """SQLAlchemy implementation of symptom check repository."""

    def __init__(self, session: AsyncSession):
        """Initialize repository with database session.

        Args:
            session: SQLAlchemy async session
        """
        self.session = session

    async def create(self, symptom_check: SymptomCheck) -> SymptomCheck:
        """Create a new symptom check record.

        Args:
            symptom_check: SymptomCheck model to persist

        Returns:
            Persisted SymptomCheck model
        """
        self.session.add(symptom_check)
        await self.session.commit()
        await self.session.refresh(symptom_check)
        return symptom_check

    async def find_by_id(self, check_id: UUID) -> SymptomCheck | None:
        """Find symptom check by ID.

        Args:
            check_id: SymptomCheck UUID

        Returns:
            SymptomCheck model or None
        """
        stmt = select(SymptomCheck).where(SymptomCheck.id == check_id)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def find_by_user_id(self, user_id: UUID, limit: int = 10) -> list[SymptomCheck]:
        """Find symptom checks for a user.

        Args:
            user_id: User UUID
            limit: Maximum number of records to return

        Returns:
            List of SymptomCheck models
        """
        stmt = (
            select(SymptomCheck)
            .where(SymptomCheck.user_id == user_id)
            .order_by(SymptomCheck.created_at.desc())
            .limit(limit)
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())
