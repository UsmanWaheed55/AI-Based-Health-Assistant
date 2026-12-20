"""Recommendation endpoints."""

from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.application.services.recommendation_service import RecommendationService
from app.infrastructure.database.models.enums import Severity
from app.presentation.dependencies import get_database
from app.presentation.dependencies.auth import CurrentUser
from app.presentation.schemas.recommendation import (
    RecommendationsResponse,
    SeverityBasedResponse,
)
from app.repositories.implementations.recommendation_repository import (
    RecommendationRepository,
)

router = APIRouter(prefix="/recommendations", tags=["recommendations"])


def get_recommendation_service(
    db: Annotated[AsyncSession, Depends(get_database)],
) -> RecommendationService:
    """Get recommendation service with dependencies.

    Args:
        db: Database session

    Returns:
        RecommendationService instance
    """
    return RecommendationService(
        recommendation_repo=RecommendationRepository(db),
        db_session=db,
    )


@router.get(
    "/condition/{condition_id}",
    response_model=RecommendationsResponse,
    status_code=status.HTTP_200_OK,
    summary="Get recommendations for a condition",
    description="Retrieve health recommendations for a specific condition",
)
async def get_condition_recommendations(
    condition_id: UUID,
    current_user: CurrentUser,
    service: Annotated[RecommendationService, Depends(get_recommendation_service)],
) -> RecommendationsResponse:
    """Get recommendations for a specific condition.

    Returns categorized recommendations including:
    - Self-care guidance
    - When to see a doctor
    - Emergency red-flag instructions

    Args:
        condition_id: Condition UUID
        current_user: Authenticated user
        service: Recommendation service

    Returns:
        RecommendationsResponse with categorized recommendations
    """
    return await service.get_recommendations_by_condition(condition_id)


@router.get(
    "/severity/{severity}",
    response_model=SeverityBasedResponse,
    status_code=status.HTTP_200_OK,
    summary="Get recommendations by severity",
    description="Retrieve recommendations for a severity level (low, moderate, high, critical)",
)
async def get_severity_recommendations(
    severity: str,
    current_user: CurrentUser,
    service: Annotated[RecommendationService, Depends(get_recommendation_service)],
) -> SeverityBasedResponse:
    """Get recommendations based on severity level.

    Args:
        severity: Severity level (low, moderate, high, critical)
        current_user: Authenticated user
        service: Recommendation service

    Returns:
        SeverityBasedResponse with severity-appropriate guidance

    Raises:
        HTTPException: If severity level is invalid
    """
    try:
        severity_enum = Severity(severity.lower())
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid severity level. Must be one of: {', '.join(s.value for s in Severity)}",
        ) from None

    return await service.get_recommendations_by_severity(severity_enum)
