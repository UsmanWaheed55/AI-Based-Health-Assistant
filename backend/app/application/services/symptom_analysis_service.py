"""Symptom analysis service."""

import json
import logging
import re
from typing import Any
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.application.services.ml_prediction_service import MLPredictionService
from app.application.services.recommendation_service import RecommendationService
from app.domain.interfaces.condition_repository import IConditionRepository
from app.domain.interfaces.emergency_rule_repository import IEmergencyRuleRepository
from app.domain.interfaces.recommendation_repository import IRecommendationRepository
from app.domain.interfaces.symptom_check_repository import ISymptomCheckRepository
from app.domain.interfaces.symptom_repository import ISymptomRepository
from app.infrastructure.database.models.symptom_check import SymptomCheck
from app.presentation.schemas.symptom_check import (
    ConditionMatch,
    EmergencyAlert,
    RecommendationSummary,
    SymptomCheckRequest,
    SymptomCheckResponse,
)

logger = logging.getLogger(__name__)

MEDICAL_DISCLAIMER = (
    "IMPORTANT MEDICAL DISCLAIMER: This symptom analysis is for informational purposes only "
    "and does NOT constitute medical advice, diagnosis, or treatment. It is not a substitute "
    "for professional medical evaluation. Always consult with a qualified healthcare provider "
    "or doctor for proper medical assessment, diagnosis, and treatment. If you are experiencing "
    "a medical emergency, call emergency services immediately (911 in the US)."
)


class SymptomAnalysisService:
    """Service for analyzing symptoms and matching conditions."""

    def __init__(
        self,
        symptom_repo: ISymptomRepository,
        condition_repo: IConditionRepository,
        emergency_rule_repo: IEmergencyRuleRepository,
        symptom_check_repo: ISymptomCheckRepository,
        db_session: AsyncSession | None = None,
        ml_service: MLPredictionService | None = None,
        recommendation_repo: IRecommendationRepository | None = None,
    ):
        """Initialize service with repositories.

        Args:
            symptom_repo: Symptom repository
            condition_repo: Condition repository
            emergency_rule_repo: Emergency rule repository
            symptom_check_repo: Symptom check repository
            db_session: Database session (optional, for recommendations)
            ml_service: ML prediction service (optional enhancement)
            recommendation_repo: Recommendation repository (optional)
        """
        self.symptom_repo = symptom_repo
        self.condition_repo = condition_repo
        self.emergency_rule_repo = emergency_rule_repo
        self.symptom_check_repo = symptom_check_repo
        self.db_session = db_session
        self.ml_service = ml_service
        self.recommendation_repo = recommendation_repo

        # Initialize ML service if provided
        if self.ml_service:
            try:
                self.ml_service.initialize()
                if self.ml_service.is_available:
                    logger.info("ML prediction service initialized successfully")
            except Exception as e:
                logger.warning(f"ML service initialization failed: {e}")

    def _normalize_symptom_name(self, symptom: str) -> str:
        """Normalize symptom name for matching.

        Args:
            symptom: Raw symptom string

        Returns:
            Normalized symptom name
        """
        # Collapse multiple spaces into single underscore
        return re.sub(r"\s+", "_", symptom.strip().lower())

    async def analyze_symptoms(
        self,
        user_id: UUID,
        request: SymptomCheckRequest,
    ) -> SymptomCheckResponse:
        """Analyze symptoms and return possible conditions with emergency check.

        Args:
            user_id: Authenticated user ID
            request: Symptom check request

        Returns:
            Symptom check response with conditions and emergency alerts
        """
        # Normalize and validate symptoms against seeded data
        normalized_symptoms = [self._normalize_symptom_name(s) for s in request.symptoms]
        matched_symptoms = await self.symptom_repo.find_by_names(normalized_symptoms)

        if not matched_symptoms:
            # No recognized symptoms - still create a record but with empty results
            symptom_check = SymptomCheck(
                user_id=user_id,
                reported_symptoms=request.symptoms,
                session_data=json.dumps({"raw_input": request.model_dump()}),
            )
            saved_check = await self.symptom_check_repo.create(symptom_check)

            return SymptomCheckResponse(
                id=saved_check.id,
                user_id=saved_check.user_id,
                reported_symptoms=saved_check.reported_symptoms,
                is_emergency=False,
                emergency_alert=None,
                possible_conditions=[],
                medical_disclaimer=MEDICAL_DISCLAIMER,
                created_at=saved_check.created_at,
            )

        # Find conditions matching the symptoms
        symptom_ids = [s.id for s in matched_symptoms]
        condition_matches = await self.condition_repo.find_by_symptom_ids(symptom_ids)

        # Rank conditions FIRST to determine which are likely
        ranked_conditions = self._rank_conditions(condition_matches, matched_symptoms)

        # SAFETY FIRST: Check for emergency rules only for high-confidence matches
        # Only check top 2 conditions with:
        # - Confidence >= 0.5 (reasonably confident match)
        # - At least 2 matched symptoms (avoid false positives from single symptom)
        high_confidence_conditions = [
            cond for cond in ranked_conditions[:2] 
            if cond.confidence_score >= 0.5 and len(cond.matched_symptoms) >= 2
        ]
        condition_ids_for_emergency = [cond.condition_id for cond in high_confidence_conditions]
        
        emergency_rules = await self.emergency_rule_repo.find_active_by_condition_ids(
            condition_ids_for_emergency
        )

        # Create symptom check record
        symptom_check = SymptomCheck(
            user_id=user_id,
            reported_symptoms=request.symptoms,
            session_data=json.dumps(
                {
                    "raw_input": request.model_dump(),
                    "matched_symptoms": [s.name for s in matched_symptoms],
                    "matched_symptom_count": len(matched_symptoms),
                }
            ),
        )
        saved_check = await self.symptom_check_repo.create(symptom_check)

        # If emergency detected, return emergency response immediately
        if emergency_rules:
            most_urgent_rule = emergency_rules[0]  # Already sorted by urgency
            return SymptomCheckResponse(
                id=saved_check.id,
                user_id=saved_check.user_id,
                reported_symptoms=saved_check.reported_symptoms,
                is_emergency=True,
                emergency_alert=EmergencyAlert(
                    rule_name=most_urgent_rule.rule_name,
                    urgency=most_urgent_rule.urgency.value,
                    warning=most_urgent_rule.description,
                    action_required=most_urgent_rule.action_required,
                ),
                possible_conditions=[],  # Don't show regular conditions during emergency
                medical_disclaimer=MEDICAL_DISCLAIMER,
                created_at=saved_check.created_at,
            )

        # No emergency - return ranked conditions

        # Optional: Enhance with ML predictions if available
        ml_predictions = None
        ml_model_version = None
        if self.ml_service and self.ml_service.is_available:
            try:
                ml_results = self.ml_service.predict_top_k(normalized_symptoms, k=3)
                # Convert ML results to ConditionMatch format
                ml_predictions = [
                    ConditionMatch(
                        condition_id=UUID("00000000-0000-0000-0000-000000000000"),  # Placeholder
                        condition_name=result.condition_name,
                        common_name=None,
                        confidence_score=round(result.score, 2),
                        severity="unknown",  # ML doesn't have severity context
                        matched_symptoms=normalized_symptoms,
                    )
                    for result in ml_results
                ]
                ml_model_version = self.ml_service.get_model_version()
                logger.info(f"ML predictions added: {len(ml_predictions)} results")
            except Exception as e:
                logger.warning(f"ML prediction failed, continuing with rule-based: {e}")

        # Optional: Get recommendation summary for top condition
        recommendations_summary = None
        if ranked_conditions and self.recommendation_repo and self.db_session:
            top_condition = ranked_conditions[0]
            try:
                recommendations_summary = await self._get_recommendation_summary(
                    top_condition.condition_id
                )
            except Exception as e:
                logger.warning(f"Failed to fetch recommendations: {e}")

        return SymptomCheckResponse(
            id=saved_check.id,
            user_id=saved_check.user_id,
            reported_symptoms=saved_check.reported_symptoms,
            is_emergency=False,
            emergency_alert=None,
            possible_conditions=ranked_conditions,
            ml_predictions=ml_predictions,
            ml_model_version=ml_model_version,
            recommendations_summary=recommendations_summary,
            medical_disclaimer=MEDICAL_DISCLAIMER,
            created_at=saved_check.created_at,
        )

    def _rank_conditions(
        self,
        condition_matches: list[tuple[Any, list[Any]]],
        matched_symptoms: list[Any],
    ) -> list[ConditionMatch]:
        """Rank conditions by match quality.

        Args:
            condition_matches: List of (Condition, List[ConditionSymptom]) tuples
            matched_symptoms: List of matched Symptom models

        Returns:
            Ranked list of ConditionMatch schemas
        """
        symptom_ids = {s.id for s in matched_symptoms}
        ranked = []

        for condition, condition_symptoms in condition_matches:
            # Calculate confidence based on:
            # 1. Number of matching symptoms (absolute count)
            # 2. Weight of matching symptoms
            # 3. Primary symptom matches
            # 4. Match ratio (percentage of condition's symptoms matched)
            matched_cs = [cs for cs in condition_symptoms if cs.symptom_id in symptom_ids]

            if not matched_cs:
                continue

            # Calculate components
            num_matched = len(matched_cs)
            total_condition_symptoms = len(condition_symptoms)
            match_ratio = num_matched / total_condition_symptoms
            avg_weight = sum(cs.weight for cs in matched_cs) / num_matched
            has_primary = any(cs.is_primary for cs in matched_cs)

            # Confidence formula:
            # - Absolute match count is important (40%): rewards matching more symptoms
            # - Average weight (30%): quality of matches
            # - Match ratio (20%): percentage of condition's symptoms matched
            # - Primary symptom bonus (10%): if key symptom is present
            
            # Normalize matched count to 0-1 scale (assume max 10 symptoms)
            normalized_count = min(1.0, num_matched / 5.0)
            
            confidence = min(
                1.0,
                normalized_count * 0.4  # Reward matching multiple symptoms
                + avg_weight * 0.3  # Quality of matches
                + match_ratio * 0.2  # Completeness
                + (0.1 if has_primary else 0.0)  # Primary symptom bonus
            )

            matched_symptom_names = [
                cs.symptom.name if hasattr(cs, "symptom") else cs.symptom_id for cs in matched_cs
            ]

            ranked.append(
                ConditionMatch(
                    condition_id=condition.id,
                    condition_name=condition.name,
                    common_name=condition.common_name,
                    confidence_score=round(confidence, 2),
                    severity=condition.severity.value,
                    matched_symptoms=matched_symptom_names,
                )
            )

        # Sort by confidence (highest first)
        ranked.sort(key=lambda x: x.confidence_score, reverse=True)

        # Return top 5 matches
        return ranked[:5]

    async def get_symptom_check_by_id(
        self,
        check_id: UUID,
        user_id: UUID,
        is_admin: bool = False,
    ) -> SymptomCheck | None:
        """Get symptom check by ID with ownership validation.

        Args:
            check_id: Symptom check UUID
            user_id: Authenticated user ID
            is_admin: Whether user has admin role

        Returns:
            SymptomCheck model or None if not found/unauthorized
        """
        symptom_check = await self.symptom_check_repo.find_by_id(check_id)

        if not symptom_check:
            return None

        # Enforce ownership unless admin
        if not is_admin and symptom_check.user_id != user_id:
            return None

        return symptom_check

    async def _get_recommendation_summary(
        self,
        condition_id: UUID,
    ) -> RecommendationSummary | None:
        """Get recommendation summary for a condition.

        Args:
            condition_id: Condition UUID

        Returns:
            RecommendationSummary or None if unavailable
        """
        if not self.recommendation_repo or not self.db_session:
            return None

        try:
            # Create recommendation service
            rec_service = RecommendationService(
                recommendation_repo=self.recommendation_repo,
                db_session=self.db_session,
            )

            # Get recommendations
            rec_response = await rec_service.get_recommendations_by_condition(condition_id)

            if not rec_response.condition:
                return None

            # Build summary
            return RecommendationSummary(
                condition_id=condition_id,
                condition_name=rec_response.condition.name,
                self_care_count=len(rec_response.self_care),
                doctor_visit_count=len(rec_response.when_to_see_doctor),
                emergency_count=len(rec_response.emergency_guidance),
                has_recommendations=rec_response.has_recommendations,
            )

        except Exception as e:
            logger.error(f"Failed to get recommendation summary: {e}", exc_info=True)
            return None
