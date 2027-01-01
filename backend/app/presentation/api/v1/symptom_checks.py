"""Symptom check endpoints."""

from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.application.services.symptom_analysis_service import SymptomAnalysisService
from app.infrastructure.ai.gemini_service import GeminiService
from app.infrastructure.config.settings import get_settings
from app.infrastructure.database.models.prediction import Prediction
from app.presentation.dependencies import get_database
from app.presentation.dependencies.auth import CurrentUser
from app.presentation.schemas.symptom_check import (
    SymptomCheckDetailResponse,
    SymptomCheckRequest,
    SymptomCheckResponse,
)
from app.repositories.implementations.condition_repository import ConditionRepository
from app.repositories.implementations.emergency_rule_repository import (
    EmergencyRuleRepository,
)
from app.repositories.implementations.symptom_check_repository import (
    SymptomCheckRepository,
)
from app.repositories.implementations.symptom_repository import SymptomRepository

router = APIRouter(prefix="/symptom-checks", tags=["symptom-checks"])


def get_symptom_analysis_service(
    db: Annotated[AsyncSession, Depends(get_database)],
) -> SymptomAnalysisService:
    """Get symptom analysis service with dependencies.

    Args:
        db: Database session

    Returns:
        SymptomAnalysisService instance
    """
    settings = get_settings()
    gemini_service = GeminiService(
        api_key=settings.gemini_api_key,
        model=settings.gemini_model,
    )

    return SymptomAnalysisService(
        symptom_repo=SymptomRepository(db),
        condition_repo=ConditionRepository(db),
        emergency_rule_repo=EmergencyRuleRepository(db),
        symptom_check_repo=SymptomCheckRepository(db),
        gemini_service=gemini_service,
    )


@router.post(
    "",
    response_model=SymptomCheckResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Analyze symptoms",
    description="Submit symptoms for analysis and get possible conditions with emergency check",
)
async def analyze_symptoms(
    request: SymptomCheckRequest,
    current_user: CurrentUser,
    service: Annotated[SymptomAnalysisService, Depends(get_symptom_analysis_service)],
) -> SymptomCheckResponse:
    """Analyze symptoms and return possible conditions.

    Emergency rules are evaluated first. If triggered, returns emergency alert
    and skips normal condition ranking.

    Args:
        request: Symptom check request
        current_user: Authenticated user
        service: Symptom analysis service

    Returns:
        Symptom check response with conditions or emergency alert

    Raises:
        HTTPException: If validation fails
    """
    return await service.analyze_symptoms(
        user_id=current_user.id,
        request=request,
    )


@router.get(
    "",
    response_model=list[SymptomCheckResponse],
    status_code=status.HTTP_200_OK,
    summary="Get symptom check history",
    description="Retrieve all symptom checks for the authenticated user",
)
async def get_symptom_check_history(
    current_user: CurrentUser,
    service: Annotated[SymptomAnalysisService, Depends(get_symptom_analysis_service)],
    db: Annotated[AsyncSession, Depends(get_database)],
) -> list[SymptomCheckResponse]:
    """Get all symptom checks for the authenticated user.

    Args:
        current_user: Authenticated user
        service: Symptom analysis service
        db: Database session

    Returns:
        List of symptom checks with predictions

    Raises:
        HTTPException: If error occurs
    """
    from sqlalchemy import select
    from sqlalchemy.orm import selectinload

    from app.infrastructure.database.models.symptom_check import SymptomCheck
    from app.presentation.schemas.symptom_check import ConditionMatch

    # Get all checks for this user with predictions
    stmt = (
        select(SymptomCheck)
        .where(SymptomCheck.user_id == current_user.id)
        .options(selectinload(SymptomCheck.predictions).selectinload(Prediction.condition))
        .order_by(SymptomCheck.created_at.desc())
    )

    result = await db.execute(stmt)
    checks = result.scalars().all()

    # Convert to response format with predictions
    responses = []
    for check in checks:
        # Convert predictions to condition matches
        possible_conditions = []
        for prediction in sorted(check.predictions, key=lambda p: p.confidence_score, reverse=True):
            if prediction.condition:
                possible_conditions.append(
                    ConditionMatch(
                        condition_id=prediction.condition.id,  # Already a UUID
                        condition_name=prediction.condition.name,
                        common_name=prediction.condition.common_name,
                        confidence_score=prediction.confidence_score,
                        severity=prediction.condition.severity.value,
                        matched_symptoms=[],  # Historical data - symptoms already in check
                        recommended_specialist=None,  # Historical data - not stored
                    )
                )

        responses.append(
            SymptomCheckResponse(
                id=check.id,
                user_id=check.user_id,
                reported_symptoms=check.reported_symptoms,
                is_emergency=False,  # Historical data - stored separately if needed
                triage_level=1,  # Historical data - default to level 1
                triage_label="LEVEL_1_SELF_CARE",  # Historical data - default
                emergency_alert=None,
                possible_conditions=possible_conditions,
                medical_disclaimer="Historical record - consult a healthcare provider for current assessment.",
                created_at=check.created_at,
            )
        )

    return responses


@router.get(
    "/{check_id}",
    response_model=SymptomCheckDetailResponse,
    status_code=status.HTTP_200_OK,
    summary="Get symptom check details",
    description="Retrieve a specific symptom check by ID (owner or admin only)",
)
async def get_symptom_check(
    check_id: UUID,
    current_user: CurrentUser,
    service: Annotated[SymptomAnalysisService, Depends(get_symptom_analysis_service)],
) -> SymptomCheckDetailResponse:
    """Get symptom check by ID with ownership validation.

    Args:
        check_id: Symptom check UUID
        current_user: Authenticated user
        service: Symptom analysis service

    Returns:
        Symptom check details

    Raises:
        HTTPException: If not found or unauthorized
    """
    from app.infrastructure.database.models.enums import UserRole

    is_admin = current_user.role == UserRole.ADMIN
    symptom_check = await service.get_symptom_check_by_id(
        check_id=check_id,
        user_id=current_user.id,
        is_admin=is_admin,
    )

    if not symptom_check:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Symptom check not found or access denied",
        )

    # Parse stored session data for the response
    return SymptomCheckDetailResponse(
        id=symptom_check.id,
        user_id=symptom_check.user_id,
        reported_symptoms=symptom_check.reported_symptoms,
        is_emergency=False,  # Reconstruct from data if needed
        triage_level=1,  # Historical data - default to level 1
        triage_label="LEVEL_1_SELF_CARE",  # Historical data - default
        emergency_alert=None,
        possible_conditions=[],  # Stored checks don't re-calculate
        medical_disclaimer="Historical record - consult a healthcare provider for current assessment.",
        created_at=symptom_check.created_at,
        session_data=symptom_check.session_data,
    )
