"""Unit tests for confidence score differentiation."""

from uuid import uuid4

from app.application.services.symptom_analysis_service import SymptomAnalysisService


def test_confidence_scores_should_be_differentiated():
    """Test that multiple conditions with similar symptoms get different confidence scores."""

    # Mock data setup
    class MockSymptom:
        def __init__(self, symptom_id, name: str):
            self.id = symptom_id
            self.name = name

    class MockConditionSymptom:
        def __init__(
            self, symptom_id, symptom_name: str, weight: float = 1.0, is_primary: bool = False
        ):
            self.symptom_id = symptom_id
            self.symptom = MockSymptom(symptom_id, symptom_name)
            self.weight = weight
            self.is_primary = is_primary

    class MockCondition:
        def __init__(self, condition_id, name: str, common_name: str, severity: str):
            self.id = condition_id
            self.name = name
            self.common_name = common_name
            self.severity = type("obj", (object,), {"value": severity})()

    # Create UUIDs for symptoms and conditions
    s1_id = uuid4()
    s2_id = uuid4()
    s3_id = uuid4()
    s4_id = uuid4()
    s5_id = uuid4()

    c1_id = uuid4()
    c2_id = uuid4()
    c3_id = uuid4()

    # Create matched symptoms
    matched_symptoms = [
        MockSymptom(s1_id, "fever"),
        MockSymptom(s2_id, "cough"),
    ]

    # Create three conditions with similar symptom patterns
    # Condition 1: fever + cough (2 symptoms total) - Most specific
    condition1 = MockCondition(c1_id, "common_cold", "Cold", "low")
    condition1_symptoms = [
        MockConditionSymptom(s1_id, "fever", weight=0.9, is_primary=True),
        MockConditionSymptom(s2_id, "cough", weight=0.8),
    ]

    # Condition 2: fever + cough + fatigue (3 symptoms total) - Less specific
    condition2 = MockCondition(c2_id, "influenza", "Flu", "moderate")
    condition2_symptoms = [
        MockConditionSymptom(s1_id, "fever", weight=0.9, is_primary=True),
        MockConditionSymptom(s2_id, "cough", weight=0.8),
        MockConditionSymptom(s3_id, "fatigue", weight=0.7),  # User doesn't have this
    ]

    # Condition 3: fever + cough + headache + fatigue (4 symptoms) - Least specific
    condition3 = MockCondition(c3_id, "viral_infection", "Viral Infection", "moderate")
    condition3_symptoms = [
        MockConditionSymptom(s1_id, "fever", weight=0.8),
        MockConditionSymptom(s2_id, "cough", weight=0.7),
        MockConditionSymptom(s4_id, "headache", weight=0.6),
        MockConditionSymptom(s5_id, "fatigue", weight=0.6),
    ]

    condition_matches = [
        (condition1, condition1_symptoms),
        (condition2, condition2_symptoms),
        (condition3, condition3_symptoms),
    ]

    # Create service instance (we only need the _rank_conditions method)
    service = SymptomAnalysisService(
        symptom_repo=None,  # type: ignore
        condition_repo=None,  # type: ignore
        emergency_rule_repo=None,  # type: ignore
        symptom_check_repo=None,  # type: ignore
    )

    # Rank conditions
    ranked = service._rank_conditions(condition_matches, matched_symptoms)

    # Assertions
    assert len(ranked) == 3, "Should return 3 ranked conditions"

    # Verify scores are differentiated (not all the same)
    scores = [c.confidence_score for c in ranked]
    assert (
        len(set(scores)) == 3
    ), f"All three conditions should have different scores, got: {scores}"

    # Verify scores are in descending order
    assert (
        scores[0] > scores[1]
    ), f"First condition should have higher score than second: {scores[0]} vs {scores[1]}"
    assert (
        scores[1] > scores[2]
    ), f"Second condition should have higher score than third: {scores[1]} vs {scores[2]}"

    # Verify most specific condition (condition1 with 2/2 match) ranks highest
    assert (
        ranked[0].condition_name == "Common Cold"
    ), f"Most specific condition should rank first, got: {ranked[0].condition_name}"

    # Verify scores are realistic (between 0.0 and 1.0)
    for condition in ranked:
        assert (
            0.0 <= condition.confidence_score <= 1.0
        ), f"Score should be between 0 and 1: {condition.confidence_score}"


def test_rank_penalty_creates_visible_separation():
    """Test that the ranking penalty creates visible score separation."""

    class MockSymptom:
        def __init__(self, symptom_id, name: str):
            self.id = symptom_id
            self.name = name

    class MockConditionSymptom:
        def __init__(self, symptom_id, symptom_name: str, weight: float = 1.0):
            self.symptom_id = symptom_id
            self.symptom = MockSymptom(symptom_id, symptom_name)
            self.weight = weight
            self.is_primary = False

    class MockCondition:
        def __init__(self, condition_id, name: str):
            self.id = condition_id
            self.name = name
            self.common_name = name
            self.severity = type("obj", (object,), {"value": "moderate"})()

    # Create UUIDs
    s1_id = uuid4()
    c0_id = uuid4()
    c1_id = uuid4()
    c2_id = uuid4()

    matched_symptoms = [MockSymptom(s1_id, "fever")]

    # Create 3 conditions with identical base scores
    conditions = []
    for i, cid in enumerate([c0_id, c1_id, c2_id]):
        condition = MockCondition(cid, f"condition_{i}")
        symptoms = [MockConditionSymptom(s1_id, "fever", weight=0.9)]
        conditions.append((condition, symptoms))

    service = SymptomAnalysisService(
        symptom_repo=None,  # type: ignore
        condition_repo=None,  # type: ignore
        emergency_rule_repo=None,  # type: ignore
        symptom_check_repo=None,  # type: ignore
    )

    ranked = service._rank_conditions(conditions, matched_symptoms)

    # Verify scores decrease by rank
    assert (
        ranked[0].confidence_score > ranked[1].confidence_score
    ), "Rank 1 should be higher than rank 2"
    assert (
        ranked[1].confidence_score > ranked[2].confidence_score
    ), "Rank 2 should be higher than rank 3"

    # Verify penalties are approximately 1.5% per rank
    score_diff_1_2 = ranked[0].confidence_score - ranked[1].confidence_score
    score_diff_2_3 = ranked[1].confidence_score - ranked[2].confidence_score

    # Differences should be close to 1.5% (0.015) - allow for floating point precision
    assert (
        0.01 <= score_diff_1_2 <= 0.025
    ), f"Score difference should be ~1.5%, got {score_diff_1_2}"
    assert (
        0.01 <= score_diff_2_3 <= 0.025
    ), f"Score difference should be ~1.5%, got {score_diff_2_3}"
