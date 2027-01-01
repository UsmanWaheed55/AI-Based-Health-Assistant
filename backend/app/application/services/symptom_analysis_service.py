"""Symptom analysis service."""

import json
import logging
import re
from typing import Any
from uuid import UUID, uuid4

from sqlalchemy.ext.asyncio import AsyncSession

from app.application.services.ml_prediction_service import MLPredictionService
from app.application.services.recommendation_service import RecommendationService
from app.application.services.urdu_symptom_mapper import urdu_mapper
from app.domain.interfaces.condition_repository import IConditionRepository
from app.domain.interfaces.emergency_rule_repository import IEmergencyRuleRepository
from app.domain.interfaces.recommendation_repository import IRecommendationRepository
from app.domain.interfaces.symptom_check_repository import ISymptomCheckRepository
from app.domain.interfaces.symptom_repository import ISymptomRepository
from app.infrastructure.ai.gemini_service import GeminiService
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
    "a medical emergency, call 1122 (Pakistan Rescue Services) immediately."
)

# Triage level definitions
TRIAGE_LEVELS = {
    1: "LEVEL_1_SELF_CARE",
    2: "LEVEL_2_ROUTINE_DOCTOR",
    3: "LEVEL_3_URGENT",
    4: "LEVEL_4_EMERGENCY",
}

# Specialist mapping by condition name patterns
SPECIALIST_MAPPING = {
    # Cardiology
    r"heart|cardiac|chest pain|hypertension|blood pressure": "Cardiologist",
    # Pulmonology
    r"lung|respiratory|breathing|asthma|bronchitis|pneumonia": "Pulmonologist",
    # Gastroenterology
    r"stomach|gastro|digestive|abdominal|liver|intestin|diarrhea|constipation": "Gastroenterologist",
    # Neurology
    r"headache|migraine|seizure|stroke|neurological|nerve|brain": "Neurologist",
    # Dermatology
    r"skin|rash|derma|acne|eczema|psoriasis": "Dermatologist",
    # ENT (Ear, Nose, Throat)
    r"ear|nose|throat|sinus|tonsil|hearing": "ENT Specialist",
    # Orthopedics
    r"bone|joint|muscle|back pain|arthritis|fracture|sprain": "Orthopedic Specialist",
    # Endocrinology
    r"diabetes|thyroid|hormone|endocrine": "Endocrinologist",
    # Nephrology
    r"kidney|renal|urin": "Nephrologist",
    # Ophthalmology
    r"eye|vision|ophthalm": "Ophthalmologist",
    # General (default)
    r".*": "General Physician",
}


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
        gemini_service: GeminiService | None = None,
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
            gemini_service: Gemini AI fallback service (optional)
        """
        self.symptom_repo = symptom_repo
        self.condition_repo = condition_repo
        self.emergency_rule_repo = emergency_rule_repo
        self.symptom_check_repo = symptom_check_repo
        self.db_session = db_session
        self.ml_service = ml_service
        self.recommendation_repo = recommendation_repo
        self.gemini_service = gemini_service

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

    def _determine_triage_level(
        self,
        is_emergency: bool,
        ranked_conditions: list[ConditionMatch],
    ) -> tuple[int, str]:
        """Determine triage level based on emergency status and condition severity.

        Args:
            is_emergency: Whether emergency detected
            ranked_conditions: List of ranked condition matches

        Returns:
            Tuple of (triage_level: int, triage_label: str)
        """
        # LEVEL 4: Emergency - immediate medical attention
        if is_emergency:
            return (4, TRIAGE_LEVELS[4])

        # No conditions matched
        if not ranked_conditions:
            return (1, TRIAGE_LEVELS[1])

        # Check top condition severity
        top_condition = ranked_conditions[0]
        severity = top_condition.severity.lower()

        # LEVEL 4: Critical severity only
        if severity == "critical":
            return (4, TRIAGE_LEVELS[4])

        # LEVEL 3: High severity with very high confidence (>=0.75)
        # More conservative to avoid over-triaging single symptoms
        if severity == "high" and top_condition.confidence_score >= 0.75:
            return (3, TRIAGE_LEVELS[3])

        # LEVEL 2: Moderate/high severity or low severity with very high confidence
        if severity in ("moderate", "high") or (
            severity == "low" and top_condition.confidence_score >= 0.8
        ):
            return (2, TRIAGE_LEVELS[2])

        # LEVEL 1: Low severity, low confidence - self-care
        return (1, TRIAGE_LEVELS[1])

    def _get_recommended_specialist(self, condition_name: str, common_name: str | None) -> str:
        """Get recommended specialist based on condition name.

        Args:
            condition_name: Medical condition name
            common_name: Common/layman name

        Returns:
            Recommended specialist type
        """
        # Combine condition name and common name for better matching
        search_text = f"{condition_name} {common_name or ''}".lower()

        # Match against specialist patterns
        for pattern, specialist in SPECIALIST_MAPPING.items():
            if re.search(pattern, search_text, re.IGNORECASE):
                return specialist

        # Default to General Physician
        return "General Physician"

    def _format_condition_name(self, name: str) -> str:
        """Format condition name from snake_case to Title Case.

        Args:
            name: Condition name (e.g., 'tension_headache', 'common_cold')

        Returns:
            Formatted name (e.g., 'Tension Headache', 'Common Cold')
        """
        # Replace underscores with spaces and capitalize each word
        return name.replace("_", " ").title()

    async def _try_gemini_fallback(self, symptoms: list[str]) -> list[ConditionMatch]:
        """Try Gemini AI as fallback when database has no matches.

        Args:
            symptoms: List of symptom strings from user

        Returns:
            List of ConditionMatch objects from Gemini, or empty list
        """
        if not self.gemini_service or not self.gemini_service.is_available():
            return []

        try:
            gemini_response = await self.gemini_service.analyze_symptoms_fallback(symptoms)

            if not gemini_response or "conditions" not in gemini_response:
                return []

            # Map Gemini response to ConditionMatch objects
            condition_matches = []
            for condition_data in gemini_response["conditions"]:
                try:
                    condition_match = ConditionMatch(
                        condition_id=uuid4(),  # Generate UUID for Pydantic validation
                        condition_name=condition_data.get("condition_name", "Unknown Condition"),
                        common_name=condition_data.get("common_name"),
                        confidence_score=float(condition_data.get("confidence_score", 0.5)),
                        severity=condition_data.get("severity", "moderate"),
                        matched_symptoms=condition_data.get("matched_symptoms", symptoms),
                        recommended_specialist=condition_data.get("recommended_specialist"),
                    )
                    condition_matches.append(condition_match)

                except Exception as e:
                    logger.warning(f"Failed to parse Gemini condition data: {e}")
                    continue

            return condition_matches

        except Exception as e:
            logger.error(f"Gemini fallback failed: {e}", exc_info=True)
            return []

    def _build_gemini_response(
        self,
        saved_check: SymptomCheck,
        gemini_conditions: list[ConditionMatch],
    ) -> SymptomCheckResponse:
        """Build response from Gemini AI fallback results.

        Args:
            saved_check: Saved symptom check record
            gemini_conditions: Conditions from Gemini AI

        Returns:
            Symptom check response with Gemini results
        """
        # Determine triage from top condition severity
        triage_level = 2  # Default to moderate
        if gemini_conditions:
            top_severity = gemini_conditions[0].severity.lower()
            if top_severity == "critical" or top_severity == "severe":
                triage_level = 3
            elif top_severity == "mild":
                triage_level = 1

        return SymptomCheckResponse(
            id=saved_check.id,
            user_id=saved_check.user_id,
            reported_symptoms=saved_check.reported_symptoms,
            is_emergency=False,  # Emergencies handled separately before Gemini
            triage_level=triage_level,
            triage_label=TRIAGE_LEVELS.get(triage_level, TRIAGE_LEVELS[1]),
            emergency_alert=None,
            possible_conditions=gemini_conditions,
            recommendations=[],
            medical_disclaimer=MEDICAL_DISCLAIMER + " [AI-generated analysis]",
            created_at=saved_check.created_at,
        )

    async def _process_emergency_check(
        self,
        user_id: UUID,
        request: SymptomCheckRequest,
        normalized_symptoms: list[str],
    ) -> tuple[SymptomCheck, EmergencyAlert | None]:
        """Check for emergency symptoms and create symptom check record.

        Args:
            user_id: Authenticated user ID
            request: Symptom check request
            normalized_symptoms: Normalized symptom names

        Returns:
            Tuple of (saved symptom check, emergency alert if any)
        """
        # CRITICAL SAFETY CHECK: Check for emergency symptoms BEFORE anything else
        # First check hardcoded life-threatening symptoms
        emergency_alert = self._check_emergency_symptoms(normalized_symptoms)

        # If no hardcoded emergency, check database emergency rules
        if not emergency_alert:
            emergency_alert = await self._check_database_emergency_rules(normalized_symptoms)

        # Create symptom check record immediately (for audit trail)
        symptom_check = SymptomCheck(
            user_id=user_id,
            reported_symptoms=request.symptoms,
            session_data=json.dumps(
                {
                    "raw_input": request.model_dump(),
                    "normalized_symptoms": normalized_symptoms,
                    "emergency_detected": emergency_alert is not None,
                }
            ),
        )
        saved_check = await self.symptom_check_repo.create(symptom_check)

        return saved_check, emergency_alert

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
        # STEP 1: Normalize symptoms - handle Urdu, Roman Urdu, and English
        # First apply Urdu/Roman Urdu mapping to get English equivalents
        urdu_normalized_symptoms = urdu_mapper.normalize_symptoms_list(request.symptoms)

        # Then apply standard normalization (spaces to underscores, lowercase)
        normalized_symptoms = [self._normalize_symptom_name(s) for s in urdu_normalized_symptoms]

        # STEP 2: Check for emergency and create symptom check record
        saved_check, emergency_alert = await self._process_emergency_check(
            user_id, request, normalized_symptoms
        )

        # If emergency detected, return IMMEDIATELY without further processing
        if emergency_alert:
            return SymptomCheckResponse(
                id=saved_check.id,
                user_id=saved_check.user_id,
                reported_symptoms=saved_check.reported_symptoms,
                is_emergency=True,
                triage_level=4,
                triage_label=TRIAGE_LEVELS[4],
                emergency_alert=emergency_alert,
                possible_conditions=[],  # Don't show regular conditions during emergency
                recommendations=[],
                medical_disclaimer=MEDICAL_DISCLAIMER,
                created_at=saved_check.created_at,
            )

        # No emergency - continue with normal symptom analysis
        matched_symptoms = await self.symptom_repo.find_by_names(normalized_symptoms)

        # GEMINI AI FALLBACK: If no symptoms matched in database, try Gemini
        if not matched_symptoms:
            logger.info(
                f"No DB matches for symptoms: {normalized_symptoms}, trying Gemini fallback"
            )
            gemini_conditions = await self._try_gemini_fallback(request.symptoms)

            if gemini_conditions:
                logger.info(f"Gemini AI returned {len(gemini_conditions)} conditions")
                return self._build_gemini_response(saved_check, gemini_conditions)

            # No Gemini results either - return empty
            return SymptomCheckResponse(
                id=saved_check.id,
                user_id=saved_check.user_id,
                reported_symptoms=saved_check.reported_symptoms,
                is_emergency=False,
                triage_level=1,
                triage_label=TRIAGE_LEVELS[1],
                emergency_alert=None,
                possible_conditions=[],
                recommendations=[],
                medical_disclaimer=MEDICAL_DISCLAIMER,
                created_at=saved_check.created_at,
            )

        # Find conditions matching the symptoms
        symptom_ids = [s.id for s in matched_symptoms]
        condition_matches = await self.condition_repo.find_by_symptom_ids(symptom_ids)

        # GEMINI AI FALLBACK: If no conditions matched, try Gemini
        if not condition_matches:
            logger.info("No DB condition matches for symptoms, trying Gemini fallback")
            gemini_conditions = await self._try_gemini_fallback(request.symptoms)

            if gemini_conditions:
                logger.info(f"Gemini AI returned {len(gemini_conditions)} conditions")
                return self._build_gemini_response(saved_check, gemini_conditions)

        # Rank conditions
        ranked_conditions = self._rank_conditions(condition_matches, matched_symptoms)

        # Optional: Enhance with ML predictions and recommendations
        (
            ml_predictions,
            ml_model_version,
            recommendations_list,
            recommendations_summary,
        ) = await self._enhance_with_ml_and_recommendations(normalized_symptoms, ranked_conditions)

        # Determine triage level
        triage_level, triage_label = self._determine_triage_level(False, ranked_conditions)

        return SymptomCheckResponse(
            id=saved_check.id,
            user_id=saved_check.user_id,
            reported_symptoms=saved_check.reported_symptoms,
            is_emergency=False,
            triage_level=triage_level,
            triage_label=triage_label,
            emergency_alert=None,
            possible_conditions=ranked_conditions,
            ml_predictions=ml_predictions,
            ml_model_version=ml_model_version,
            recommendations=recommendations_list,
            recommendations_summary=recommendations_summary,
            medical_disclaimer=MEDICAL_DISCLAIMER,
            created_at=saved_check.created_at,
        )

    async def _enhance_with_ml_and_recommendations(
        self,
        normalized_symptoms: list[str],
        ranked_conditions: list[ConditionMatch],
    ) -> tuple[
        list[ConditionMatch] | None, str | None, list, RecommendationSummary | None
    ]:
        """Enhance results with ML predictions and recommendations.

        Args:
            normalized_symptoms: Normalized symptom names
            ranked_conditions: Ranked condition matches from database

        Returns:
            Tuple of (ml_predictions, ml_model_version, recommendations_list, recommendations_summary)
        """
        # Optional: Enhance with ML predictions if available
        ml_predictions = None
        ml_model_version = None
        if self.ml_service and self.ml_service.is_available:
            try:
                ml_results = self.ml_service.predict_top_k(normalized_symptoms, k=3)
                ml_predictions = [
                    ConditionMatch(
                        condition_id=UUID("00000000-0000-0000-0000-000000000000"),
                        condition_name=self._format_condition_name(result.condition_name),
                        common_name=None,
                        confidence_score=round(result.score, 2),
                        severity="unknown",
                        matched_symptoms=normalized_symptoms,
                        recommended_specialist=None,
                    )
                    for result in ml_results
                ]
                ml_model_version = self.ml_service.get_model_version()
                logger.info(f"ML predictions added: {len(ml_predictions)} results")
            except Exception as e:
                logger.warning(f"ML prediction failed, continuing with rule-based: {e}")

        # Optional: Get recommendations for all matched conditions
        recommendations_list = []
        if ranked_conditions and self.recommendation_repo and self.db_session:
            try:
                recommendations_list = await self._get_condition_recommendations(
                    [c.condition_id for c in ranked_conditions[:3]]  # Top 3 conditions
                )
            except Exception as e:
                logger.warning(f"Failed to fetch recommendations: {e}")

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

        return ml_predictions, ml_model_version, recommendations_list, recommendations_summary

    def _check_emergency_symptoms(self, normalized_symptoms: list[str]) -> EmergencyAlert | None:
        """Check if any symptoms indicate an emergency situation.

        CRITICAL SAFETY: This checks for life-threatening symptoms BEFORE
        any condition matching or ML processing.

        Args:
            normalized_symptoms: List of normalized symptom names

        Returns:
            EmergencyAlert if emergency detected, None otherwise
        """
        # Convert to set for O(1) lookup
        symptom_set = set(normalized_symptoms)

        # CRITICAL: Chest pain - possible heart attack or cardiac emergency
        chest_pain_variants = {
            "chest_pain",
            "chest_discomfort",
            "tight_chest",
            "chest_pressure",
            "crushing_chest_pain",
        }
        if symptom_set & chest_pain_variants:  # Set intersection
            return EmergencyAlert(
                rule_name="Cardiac Emergency - Chest Pain",
                urgency="emergency",
                warning="Chest pain can be a sign of a heart attack or other serious cardiac condition. This requires immediate medical evaluation.",
                action_required="🚨 CALL 1122 (Pakistan Rescue Services) OR GO TO THE NEAREST EMERGENCY ROOM IMMEDIATELY. Do not drive yourself. If alone, call 1122 first. If with others, have someone drive you while you call 1122.",
            )

        # CRITICAL: Shortness of breath - possible respiratory emergency
        breathing_variants = {
            "shortness_of_breath",
            "difficulty_breathing",
            "cant_breathe",
            "gasping_for_air",
            "breathing_difficulty",
            "dyspnea",
        }
        if symptom_set & breathing_variants:
            return EmergencyAlert(
                rule_name="Respiratory Emergency - Breathing Difficulty",
                urgency="emergency",
                warning="Severe difficulty breathing can indicate a life-threatening respiratory emergency including asthma attack, allergic reaction, heart failure, or pulmonary embolism.",
                action_required="🚨 CALL 1122 (Pakistan Rescue Services) IMMEDIATELY. If you have an inhaler prescribed for breathing emergencies, use it now. Sit upright and try to stay calm. Do not lie down.",
            )

        # CRITICAL: Stroke symptoms
        stroke_variants = {
            "face_drooping",
            "arm_weakness",
            "slurred_speech",
            "sudden_confusion",
            "sudden_vision_loss",
            "sudden_severe_headache",
        }
        if symptom_set & stroke_variants:
            return EmergencyAlert(
                rule_name="Possible Stroke - FAST Alert",
                urgency="emergency",
                warning="These symptoms may indicate a stroke. Time is critical - brain cells die every minute without treatment.",
                action_required="🚨 CALL 1122 (Pakistan Rescue Services) IMMEDIATELY. Note the time symptoms started. Do not drive. F.A.S.T: Face drooping, Arm weakness, Speech difficulty, Time to call 1122.",
            )

        # CRITICAL: Severe bleeding
        bleeding_variants = {
            "severe_bleeding",
            "uncontrolled_bleeding",
            "heavy_bleeding",
            "bleeding_wont_stop",
        }
        if symptom_set & bleeding_variants:
            return EmergencyAlert(
                rule_name="Severe Bleeding Emergency",
                urgency="emergency",
                warning="Severe or uncontrolled bleeding can lead to shock and death if not treated immediately.",
                action_required="🚨 CALL 1122 (Pakistan Rescue Services) NOW. Apply direct pressure to the wound with a clean cloth. Do not remove the cloth if it becomes soaked - add more on top. Keep pressure until help arrives.",
            )

        # CRITICAL: Severe allergic reaction
        allergic_variants = {
            "throat_swelling",
            "tongue_swelling",
            "severe_rash",
            "hives",
            "facial_swelling",
            "anaphylaxis",
        }
        if symptom_set & allergic_variants:
            # Check if combined with breathing issues for anaphylaxis
            if symptom_set & breathing_variants:
                return EmergencyAlert(
                    rule_name="Anaphylaxis - Severe Allergic Reaction",
                    urgency="emergency",
                    warning="Anaphylaxis is a life-threatening allergic reaction that can cause airway closure and death within minutes.",
                    action_required="🚨 CALL 1122 (Pakistan Rescue Services) IMMEDIATELY. Use EpiPen if available (inject into outer thigh). Lie down with legs elevated unless having trouble breathing. Do not stand up quickly.",
                )

        # CRITICAL: Loss of consciousness
        consciousness_variants = {
            "unconscious",
            "passed_out",
            "loss_of_consciousness",
            "fainting",
            "unresponsive",
        }
        if symptom_set & consciousness_variants:
            return EmergencyAlert(
                rule_name="Loss of Consciousness Emergency",
                urgency="emergency",
                warning="Loss of consciousness can indicate serious medical emergency including heart attack, stroke, severe bleeding, or other life-threatening conditions.",
                action_required="🚨 CALL 1122 (Pakistan Rescue Services) IMMEDIATELY. If person is unconscious, check if breathing. If not breathing normally, start CPR if trained. Place in recovery position if breathing.",
            )

        # CRITICAL: Seizure
        seizure_variants = {
            "seizure",
            "convulsions",
            "uncontrolled_shaking",
            "epileptic_fit",
        }
        if symptom_set & seizure_variants:
            return EmergencyAlert(
                rule_name="Seizure Emergency",
                urgency="emergency",
                warning="Seizures require immediate medical attention, especially if this is the first seizure or lasts more than 5 minutes.",
                action_required="🚨 CALL 1122 (Pakistan Rescue Services). Keep person safe - move objects away. Do not restrain or put anything in mouth. Time the seizure. After seizure, place in recovery position.",
            )

        return None

    def _is_condition_qualified_for_emergency(
        self, condition_symptoms: list, symptom_ids: list[UUID]
    ) -> bool:
        """Check if a condition qualifies for emergency alert.

        A condition qualifies if:
        - It has 60%+ match ratio (no primary symptoms), OR
        - It has a primary symptom matched + 40%+ match ratio

        Args:
            condition_symptoms: List of ConditionSymptom objects
            symptom_ids: List of matched symptom IDs (UUIDs)

        Returns:
            True if condition qualifies for emergency alert
        """
        matched_cs = [cs for cs in condition_symptoms if cs.symptom_id in symptom_ids]
        if not matched_cs:
            return False

        # Calculate match ratio
        match_ratio = len(matched_cs) / len(condition_symptoms)

        # Check for primary symptom match
        primary_symptoms = [cs for cs in condition_symptoms if cs.is_primary]
        primary_matched = any(cs.symptom_id in symptom_ids for cs in primary_symptoms)

        # Apply qualification rules
        if primary_symptoms:
            # Condition has primary symptoms - require at least one primary match + 40% ratio
            return primary_matched and match_ratio >= 0.4
        else:
            # Condition has no primary symptoms - require 60% match ratio
            return match_ratio >= 0.6

    async def _check_database_emergency_rules(
        self, normalized_symptoms: list[str]
    ) -> EmergencyAlert | None:
        """Check database emergency rules for matching symptoms.

        This is checked AFTER hardcoded emergency symptoms but BEFORE
        normal condition matching.

        Args:
            normalized_symptoms: List of normalized symptom names

        Returns:
            EmergencyAlert if database rule triggered, None otherwise
        """
        # Find symptoms in database that match the normalized names
        matched_symptoms = await self.symptom_repo.find_by_names(normalized_symptoms)

        if not matched_symptoms:
            return None

        # Find conditions that match these symptoms
        symptom_ids = [s.id for s in matched_symptoms]
        condition_matches = await self.condition_repo.find_by_symptom_ids(symptom_ids)

        if not condition_matches:
            return None

        # STRICT FILTERING: Only trigger emergency for conditions where user has
        # a significant proportion of the condition's symptoms (at least 60% match)
        # AND at least one primary symptom must be matched
        # This prevents false alarms from partial/unrelated matches like single cough or fatigue
        qualified_condition_ids = []
        for condition, condition_symptoms in condition_matches:
            if self._is_condition_qualified_for_emergency(condition_symptoms, symptom_ids):
                qualified_condition_ids.append(condition.id)

        if not qualified_condition_ids:
            return None

        # Check for emergency rules only for qualified conditions
        active_emergency_rules = await self.emergency_rule_repo.find_active_by_condition_ids(
            qualified_condition_ids
        )

        # If any active emergency rule exists, trigger emergency
        # Rules are already sorted by urgency (most urgent first)
        if active_emergency_rules:
            rule = active_emergency_rules[0]

            # CRITICAL SAFETY CHECK: Verify the emergency alert is appropriate
            # For "Chest Pain" alerts, user MUST have actually entered chest pain symptoms
            if "chest pain" in rule.rule_name.lower() or "cardiac" in rule.rule_name.lower():
                # Check if user actually has chest pain symptoms
                chest_pain_symptoms = {
                    "chest_pain",
                    "chest_discomfort",
                    "tight_chest",
                    "chest_pressure",
                    "crushing_chest_pain",
                }
                if not (set(normalized_symptoms) & chest_pain_symptoms):
                    # User didn't enter chest pain - don't trigger chest pain alert
                    # This prevents false alarms from conditions like acute_bronchitis
                    # when user only enters "cough" or "fatigue"
                    return None

            return EmergencyAlert(
                rule_name=rule.rule_name,
                urgency=rule.urgency.value,  # Use enum value directly (lowercase)
                warning=rule.description or "This condition requires immediate medical attention.",
                action_required=rule.action_required or "Seek emergency medical care immediately.",
            )

        return None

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

            # Confidence formula with better differentiation:
            # - Absolute match count (35%): rewards matching more symptoms
            # - Average weight (30%): quality of matches
            # - Match ratio (25%): percentage of condition's symptoms matched
            # - Primary symptom bonus (8%): if key symptom is present
            # - Specificity bonus (2%): rewards conditions with fewer total symptoms (more specific)

            # Normalize matched count to 0-1 scale (assume max 10 symptoms)
            normalized_count = min(1.0, num_matched / 5.0)

            # Specificity: conditions with fewer symptoms are more specific
            # If a condition has 2 symptoms and both match, it's more specific than
            # a condition with 10 symptoms where 2 match
            specificity = 1.0 / (1.0 + (total_condition_symptoms - num_matched) * 0.1)

            # Base confidence calculation
            confidence = (
                normalized_count * 0.35  # Match count importance
                + avg_weight * 0.30  # Quality of matches
                + match_ratio * 0.25  # Completeness
                + (0.08 if has_primary else 0.0)  # Primary symptom bonus
                + specificity * 0.02  # Specificity bonus
            )

            # Cap at 1.0
            confidence = min(1.0, confidence)

            matched_symptom_names = [
                cs.symptom.name if hasattr(cs, "symptom") else cs.symptom_id for cs in matched_cs
            ]

            # Get recommended specialist
            specialist = self._get_recommended_specialist(condition.name, condition.common_name)

            ranked.append(
                ConditionMatch(
                    condition_id=condition.id,
                    condition_name=self._format_condition_name(condition.name),
                    common_name=condition.common_name,
                    confidence_score=round(confidence, 2),
                    severity=condition.severity.value,
                    matched_symptoms=matched_symptom_names,
                    recommended_specialist=specialist,
                )
            )

        # Sort by confidence (highest first), then by number of matched symptoms as tie-breaker
        # This ensures conditions with same confidence but more symptom matches rank higher
        ranked.sort(key=lambda x: (x.confidence_score, len(x.matched_symptoms)), reverse=True)

        # Apply ranking adjustment for better differentiation
        # Reduce scores slightly for lower-ranked items to create visible separation
        for i, condition in enumerate(ranked):
            if i > 0:
                # Apply a small penalty (1-3%) to lower ranks to differentiate scores
                # This creates natural separation while maintaining relative ordering
                rank_penalty = i * 0.015  # 1.5% per rank
                adjusted_score = max(0.0, condition.confidence_score - rank_penalty)
                condition.confidence_score = round(adjusted_score, 2)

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

    async def _get_condition_recommendations(
        self,
        condition_ids: list[UUID],
    ) -> list:
        """Get detailed recommendations for multiple conditions.

        Args:
            condition_ids: List of condition UUIDs

        Returns:
            List of ConditionRecommendations
        """
        from app.presentation.schemas.symptom_check import (
            ConditionRecommendations,
            RecommendationItem,
        )

        if not self.recommendation_repo or not self.db_session:
            return []

        try:
            from sqlalchemy import select

            from app.infrastructure.database.models.recommendation import Recommendation

            recommendations_list = []

            for condition_id in condition_ids:
                # Fetch recommendations for this condition
                stmt = (
                    select(Recommendation)
                    .where(Recommendation.condition_id == condition_id)
                    .order_by(Recommendation.recommendation_type)
                )
                result = await self.db_session.execute(stmt)
                recommendations = result.scalars().all()

                if recommendations:
                    # Also get condition name
                    condition = await self.condition_repo.find_by_id(condition_id)
                    condition_name = condition.name if condition else "Unknown"

                    recommendation_items = [
                        RecommendationItem(
                            id=rec.id,
                            recommendation_type=rec.recommendation_type.value,
                            title=rec.title,
                            content=rec.content,
                            is_approved=rec.is_approved,
                        )
                        for rec in recommendations
                    ]

                    recommendations_list.append(
                        ConditionRecommendations(
                            condition_id=condition_id,
                            condition_name=condition_name,
                            recommendations=recommendation_items,
                        )
                    )

            return recommendations_list

        except Exception as e:
            logger.error(f"Failed to get condition recommendations: {e}", exc_info=True)
            return []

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
