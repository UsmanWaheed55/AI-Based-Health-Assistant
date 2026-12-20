"""Unit tests for condition ranking logic."""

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
        condition1 = Mock()
        condition1.id = uuid4()
        condition1.name = "common_cold"
        condition1.common_name = "Cold"
        condition1.severity = Severity.LOW

        condition2 = Mock()
        condition2.id = uuid4()
        condition2.name = "influenza"
        condition2.common_name = "Flu"
        condition2.severity = Severity.MODERATE

        # Mock condition symptoms
        symptom1_id = uuid4()
        symptom2_id = uuid4()

        # Create symptom mocks for the condition_symptom relationships
        symptom1_mock = Mock()
        symptom1_mock.name = "fever"
        symptom2_mock = Mock()
        symptom2_mock.name = "cough"

        cs1 = Mock()
        cs1.symptom_id = symptom1_id
        cs1.weight = 0.9
        cs1.is_primary = True
        cs1.symptom = symptom1_mock

        cs2 = Mock()
        cs2.symptom_id = symptom2_id
        cs2.weight = 0.6
        cs2.is_primary = False
        cs2.symptom = symptom2_mock

        cs3 = Mock()
        cs3.symptom_id = symptom1_id
        cs3.weight = 0.5
        cs3.is_primary = False
        cs3.symptom = symptom1_mock

        condition_matches = [
            (condition1, [cs1, cs2]),  # Higher quality match
            (condition2, [cs3]),  # Lower quality match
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

        condition = Mock()
        condition.id = uuid4()
        condition.name = "test_condition"
        condition.common_name = "Test"
        condition.severity = Severity.LOW

        symptom_id = uuid4()

        symptom_mock = Mock()
        symptom_mock.name = "test"

        # With primary symptom
        cs_primary = Mock()
        cs_primary.symptom_id = symptom_id
        cs_primary.weight = 0.5
        cs_primary.is_primary = True
        cs_primary.symptom = symptom_mock

        # Without primary symptom
        cs_normal = Mock()
        cs_normal.symptom_id = symptom_id
        cs_normal.weight = 0.5
        cs_normal.is_primary = False
        cs_normal.symptom = symptom_mock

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

        symptom_mock = Mock()
        symptom_mock.name = "fever"

        # Create 10 mock conditions
        condition_matches = []
        for i in range(10):
            condition = Mock()
            condition.id = uuid4()
            condition.name = f"condition_{i}"
            condition.common_name = f"Condition {i}"
            condition.severity = Severity.MODERATE

            cs = Mock()
            cs.symptom_id = symptom_id
            cs.weight = 0.7
            cs.is_primary = False
            cs.symptom = symptom_mock

            condition_matches.append((condition, [cs]))

        ranked = service._rank_conditions(condition_matches, matched_symptoms)

        assert len(ranked) <= 5
