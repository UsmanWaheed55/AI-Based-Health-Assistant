"""Symptom analysis service."""

import json
import re
from typing import Any
from uuid import UUID

from app.domain.interfaces.condition_repository import IConditionRepository
from app.domain.interfaces.emergency_rule_repository import IEmergencyRuleRepository
from app.domain.interfaces.symptom_check_repository import ISymptomCheckRepository
from app.domain.interfaces.symptom_repository import ISymptomRepository
from app.infrastructure.database.models.symptom_check import SymptomCheck
from app.presentation.schemas.symptom_check import (
    ConditionMatch,
    EmergencyAlert,
    SymptomCheckRequest,
    SymptomCheckResponse,
)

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
    ):
        """Initialize service with repositories.

        Args:
            symptom_repo: Symptom repository
            condition_repo: Condition repository
            emergency_rule_repo: Emergency rule repository
            symptom_check_repo: Symptom check repository
        """
        self.symptom_repo = symptom_repo
        self.condition_repo = condition_repo
        self.emergency_rule_repo = emergency_rule_repo
        self.symptom_check_repo = symptom_check_repo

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

        # Extract condition IDs for emergency check
        condition_ids = [cond.id for cond, _ in condition_matches]

        # SAFETY FIRST: Check for emergency rules before ranking conditions
        emergency_rules = await self.emergency_rule_repo.find_active_by_condition_ids(condition_ids)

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

        # No emergency - rank conditions by match quality
        ranked_conditions = self._rank_conditions(condition_matches, matched_symptoms)

        return SymptomCheckResponse(
            id=saved_check.id,
            user_id=saved_check.user_id,
            reported_symptoms=saved_check.reported_symptoms,
            is_emergency=False,
            emergency_alert=None,
            possible_conditions=ranked_conditions,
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
            # 1. Number of matching symptoms
            # 2. Weight of matching symptoms
            # 3. Primary symptom matches
            matched_cs = [cs for cs in condition_symptoms if cs.symptom_id in symptom_ids]

            if not matched_cs:
                continue

            # Simple confidence calculation (can be enhanced with ML later)
            total_weight = sum(cs.weight for cs in matched_cs)
            primary_bonus = 0.2 if any(cs.is_primary for cs in matched_cs) else 0.0
            match_ratio = len(matched_cs) / len(condition_symptoms)

            # Confidence formula: weighted average with bonuses
            confidence = min(
                1.0,
                (total_weight / len(matched_cs)) * 0.6 + match_ratio * 0.2 + primary_bonus,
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
