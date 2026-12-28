"""Recommendation service for health guidance."""

from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.domain.interfaces.recommendation_repository import IRecommendationRepository
from app.infrastructure.database.models.condition import Condition
from app.infrastructure.database.models.enums import RecommendationType, Severity
from app.presentation.schemas.recommendation import (
    ConditionInfo,
    RecommendationItem,
    RecommendationsResponse,
    SeverityBasedResponse,
)

MEDICAL_DISCLAIMER = (
    "IMPORTANT MEDICAL DISCLAIMER: This is not a medical diagnosis or treatment plan. "
    "These recommendations are for informational purposes only and should not replace "
    "professional medical advice. Always consult a qualified healthcare professional "
    "for proper medical assessment, diagnosis, and treatment. If you are experiencing "
    "a medical emergency, call 1122 (Pakistan Rescue Services) immediately."
)

# Severity-based general guidance
SEVERITY_GUIDANCE = {
    Severity.LOW: (
        "Low severity conditions are typically mild and may resolve on their own with rest and "
        "basic self-care. However, if symptoms persist beyond a few days or worsen, consult a "
        "healthcare provider."
    ),
    Severity.MODERATE: (
        "Moderate severity conditions warrant attention and may require medical evaluation. "
        "Monitor your symptoms closely and schedule an appointment with a healthcare provider "
        "if symptoms persist or worsen."
    ),
    Severity.HIGH: (
        "High severity conditions require prompt medical attention. Contact your healthcare "
        "provider as soon as possible or visit an urgent care facility. Do not delay seeking "
        "medical care."
    ),
    Severity.CRITICAL: (
        "CRITICAL: This is a medical emergency. Call 1122 (Pakistan Rescue Services) immediately or "
        "go to the nearest emergency room. Do not attempt to drive yourself. These conditions "
        "require immediate medical intervention."
    ),
}


class RecommendationService:
    """Service for retrieving and formatting health recommendations."""

    def __init__(
        self,
        recommendation_repo: IRecommendationRepository,
        db_session: AsyncSession,
    ):
        """Initialize service with repository.

        Args:
            recommendation_repo: Recommendation repository
            db_session: Database session for additional queries
        """
        self.recommendation_repo = recommendation_repo
        self.db_session = db_session

    async def get_recommendations_by_condition(
        self,
        condition_id: UUID,
    ) -> RecommendationsResponse:
        """Get recommendations for a specific condition.

        Args:
            condition_id: Condition UUID

        Returns:
            RecommendationsResponse with categorized recommendations
        """
        # Fetch condition details
        stmt = select(Condition).where(Condition.id == condition_id)
        result = await self.db_session.execute(stmt)
        condition = result.scalar_one_or_none()

        if not condition:
            # Condition not found - return safe fallback
            return RecommendationsResponse(
                condition=None,
                recommendations=[],
                self_care=[],
                when_to_see_doctor=[],
                emergency_guidance=[],
                medical_disclaimer=MEDICAL_DISCLAIMER,
                has_recommendations=False,
            )

        # Fetch recommendations
        recommendations = await self.recommendation_repo.find_by_condition_id(condition_id)

        # Build condition info
        condition_info = ConditionInfo(
            id=condition.id,
            name=condition.name,
            common_name=condition.common_name,
            severity=condition.severity.value,
        )

        # Categorize recommendations
        self_care_items = []
        doctor_visit_items = []
        emergency_items = []
        all_items = []

        for rec in recommendations:
            item = RecommendationItem(
                id=rec.id,
                type=rec.recommendation_type.value,
                title=rec.title,
                content=rec.content,
                priority=rec.priority,
                is_approved=rec.is_approved,
            )
            all_items.append(item)

            # Categorize by type
            if rec.recommendation_type == RecommendationType.SELF_CARE:
                self_care_items.append(item)
            elif rec.recommendation_type == RecommendationType.DOCTOR_VISIT:
                doctor_visit_items.append(item)
            elif rec.recommendation_type == RecommendationType.EMERGENCY:
                emergency_items.append(item)

        # If no recommendations found, provide severity-based fallback
        if not recommendations:
            return self._create_fallback_response(condition_info)

        return RecommendationsResponse(
            condition=condition_info,
            recommendations=all_items,
            self_care=self_care_items,
            when_to_see_doctor=doctor_visit_items,
            emergency_guidance=emergency_items,
            medical_disclaimer=MEDICAL_DISCLAIMER,
            has_recommendations=True,
        )

    async def get_recommendations_by_severity(
        self,
        severity: Severity,
    ) -> SeverityBasedResponse:
        """Get recommendations for a severity level.

        Args:
            severity: Severity level

        Returns:
            SeverityBasedResponse with recommendations
        """
        # Fetch recommendations for this severity level
        recommendations = await self.recommendation_repo.find_by_severity(severity)

        # Convert to schema
        rec_items = [
            RecommendationItem(
                id=rec.id,
                type=rec.recommendation_type.value,
                title=rec.title,
                content=rec.content,
                priority=rec.priority,
                is_approved=rec.is_approved,
            )
            for rec in recommendations
        ]

        # Get general guidance for severity
        general_guidance = SEVERITY_GUIDANCE.get(
            severity,
            "Consult a healthcare professional for proper medical assessment.",
        )

        return SeverityBasedResponse(
            severity=severity.value,
            general_guidance=general_guidance,
            recommendations=rec_items,
            medical_disclaimer=MEDICAL_DISCLAIMER,
        )

    def _create_fallback_response(
        self,
        condition_info: ConditionInfo,
    ) -> RecommendationsResponse:
        """Create safe fallback response when no recommendations exist.

        Args:
            condition_info: Condition information

        Returns:
            RecommendationsResponse with severity-based guidance
        """
        severity = Severity(condition_info.severity)

        # Create generic recommendations based on severity
        fallback_items = []

        if severity in (Severity.CRITICAL, Severity.HIGH):
            # High/Critical: Emphasize seeking immediate care
            fallback_items.append(
                RecommendationItem(
                    id=UUID("00000000-0000-0000-0000-000000000001"),
                    type="emergency",
                    title="Seek Immediate Medical Attention",
                    content=SEVERITY_GUIDANCE[severity],
                    priority=1,
                    is_approved=False,
                )
            )
        else:
            # Low/Moderate: Provide general guidance
            fallback_items.append(
                RecommendationItem(
                    id=UUID("00000000-0000-0000-0000-000000000002"),
                    type="doctor_visit",
                    title="Consult Healthcare Provider",
                    content=(
                        f"{SEVERITY_GUIDANCE[severity]} "
                        "Specific recommendations for this condition are not yet available. "
                        "Please consult a healthcare professional for personalized advice."
                    ),
                    priority=1,
                    is_approved=False,
                )
            )

        return RecommendationsResponse(
            condition=condition_info,
            recommendations=fallback_items,
            self_care=[],
            when_to_see_doctor=fallback_items if severity != Severity.CRITICAL else [],
            emergency_guidance=fallback_items if severity == Severity.CRITICAL else [],
            medical_disclaimer=MEDICAL_DISCLAIMER,
            has_recommendations=False,  # No actual DB recommendations
        )
