"""Unit tests for condition ranking logic."""

import pytest
from unittest.mock import Mock
from uuid import uuid4

from app.application.services.symptom_analysis_service import SymptomAnalysisService
from app.infrastructure.database.models.enums import Severity


class TestConditionRanking:
    """Test condition ranking algorithm."""

    def test_rank_by_confidence_descending(self):
        """Test that conditions are ranked by confidence score."""
        service = SymptomAnalysisService(None, None, None, None)  # type: ignore

        # Mock conditions with different match qualities
        condition1 = Mock(
            id=uuid4(),
            name="common_cold",
            common_name="Cold",
            severity=Severity.LOW,
        )
        condition2 = Mock(
            id=uuid4(),
            name="influenza",
            common_name="Flu",
            severity=Severity.MODERATE,
        )

        # Mock condition symptoms
        symptom1_id = uuid4()
        symptom2_id = uuid4()

        cs1 = Mock(symptom_id=symptom1_id, weight=0.9, is_primary=True)
        cs2 = Mock(symptom_id=symptom2_id, weight=0.6, is_primary=False)
        cs3 = Mock(symptom_id=symptom1_id, weight=0.5, is_primary=False)

        condition_matches = [
            (condition1, [cs1, cs2]),  # Higher quality match
            (condition2, [cs3]),       # Lower quality match
        ]

        matched_symptoms = [
            Mock(id=symptom1_id, name="fever"),
            Mock(id=symptom2_id, name="cough"),
        ]

        ranked = service._rank_conditions(condition_matches, matched_symptoms)

        assert len(ranked) == 2
        assert ranked[0].confidence_score >= ranked[1].confidence_score
        assert ranked[0].condition_name == "common_cold"

    def test_primary_symptom_bonus(self):
        """Test that primary symptoms increase confidence."""
        service = SymptomAnalysisService(None, None, None, None)  # type: ignore

        condition = Mock(
            id=uuid4(),
            name="test_condition",
            common_name="Test",
            severity=Severity.LOW,
        )

        symptom_id = uuid4()
        
        # With primary symptom
        cs_primary = Mock(symptom_id=symptom_id, weight=0.5, is_primary=True)
        # Without primary symptom
        cs_normal = Mock(symptom_id=symptom_id, weight=0.5, is_primary=False)

        matched_symptoms = [Mock(id=symptom_id, name="test")]

        ranked_with_primary = service._rank_conditions(
            [(condition, [cs_primary])],
            matched_symptoms,
        )
        ranked_without_primary = service._rank_conditions(
            [(condition, [cs_normal])],
            matched_symptoms,
        )

        assert ranked_with_primary[0].confidence_score > ranked_without_primary[0].confidence_score

    def test_top_5_limit(self):
        """Test that only top 5 conditions are returned."""
        service = SymptomAnalysisService(None, None, None, None)  # type: ignore

        symptom_id = uuid4()
        matched_symptoms = [Mock(id=symptom_id, name="fever")]

        # Create 10 mock conditions
        condition_matches = []
        for i in range(10):
            condition = Mock(
                id=uuid4(),
                name=f"condition_{i}",
                common_name=f"Condition {i}",
                severity=Severity.MODERATE,
            )
            cs = Mock(symptom_id=symptom_id, weight=0.7, is_primary=False)
            condition_matches.append((condition, [cs]))

        ranked = service._rank_conditions(condition_matches, matched_symptoms)

        assert len(ranked) <= 5
