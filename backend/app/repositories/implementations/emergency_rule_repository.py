"""Emergency rule repository implementation."""

from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.domain.interfaces.emergency_rule_repository import IEmergencyRuleRepository
from app.infrastructure.database.models.emergency_rule import EmergencyRule
from app.infrastructure.database.models.enums import Urgency


class EmergencyRuleRepository(IEmergencyRuleRepository):
    """SQLAlchemy implementation of emergency rule repository."""

    def __init__(self, session: AsyncSession):
        """Initialize repository with database session.

        Args:
            session: SQLAlchemy async session
        """
        self.session = session

    async def find_active_by_condition_ids(self, condition_ids: list[UUID]) -> list[EmergencyRule]:
        """Find active emergency rules for given condition IDs.

        Args:
            condition_ids: List of condition UUIDs

        Returns:
            List of active EmergencyRule models ordered by urgency (most urgent first)
        """
        if not condition_ids:
            return []

        # Order by urgency: EMERGENCY > URGENT > ROUTINE
        urgency_order = {
            Urgency.EMERGENCY: 1,
            Urgency.URGENT: 2,
            Urgency.ROUTINE: 3,
        }

        stmt = select(EmergencyRule).where(
            EmergencyRule.condition_id.in_(condition_ids),
            EmergencyRule.is_active == True,  # noqa: E712
        )
        result = await self.session.execute(stmt)
        rules = list(result.scalars().all())

        # Sort by urgency in Python (most urgent first)
        rules.sort(key=lambda r: urgency_order.get(r.urgency, 999))

        return rules
