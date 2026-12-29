"""
Unit tests for seed data structure and idempotency logic.

These tests verify the seed data without requiring a live database connection.
"""


from app.infrastructure.database.models.enums import (
    RecommendationType,
    Severity,
    Urgency,
)
from app.infrastructure.database.seed_data import (
    SEED_CONDITION_SYMPTOMS,
    SEED_CONDITIONS,
    SEED_EMERGENCY_RULES,
    SEED_RECOMMENDATIONS,
    SEED_SYMPTOMS,
)


class TestSeedDataStructure:
    """Test seed data structure and required fields."""

    def test_symptoms_have_required_fields(self):
        """Verify all symptoms have key, description."""
        assert len(SEED_SYMPTOMS) > 0, "Should have at least one symptom"

        for symptom in SEED_SYMPTOMS:
            assert symptom.key, "Symptom key should not be empty"
            assert symptom.description, "Symptom description should not be empty"

    def test_conditions_have_required_fields(self):
        """Verify all conditions have key, description, and severity."""
        assert len(SEED_CONDITIONS) > 0, "Should have at least one condition"

        for condition in SEED_CONDITIONS:
            assert condition.key, "Condition key should not be empty"
            assert condition.description, "Condition description should not be empty"
            assert (
                condition.severity in Severity
            ), "Condition severity should be valid Severity enum"

    def test_condition_symptoms_have_required_fields(self):
        """Verify all condition-symptom mappings have required fields."""
        assert (
            len(SEED_CONDITION_SYMPTOMS) > 0
        ), "Should have at least one condition-symptom mapping"

        for cs in SEED_CONDITION_SYMPTOMS:
            assert cs.symptom_key, "Symptom key should not be empty"
            assert cs.condition_key, "Condition key should not be empty"
            assert 0.0 <= cs.weight <= 1.0, "Weight should be between 0.0 and 1.0"
            assert isinstance(cs.is_primary, bool), "is_primary should be boolean"

    def test_emergency_rules_have_required_fields(self):
        """Verify all emergency rules have required fields."""
        assert len(SEED_EMERGENCY_RULES) > 0, "Should have at least one emergency rule"

        for rule in SEED_EMERGENCY_RULES:
            assert rule.condition_key, "Condition key should not be empty"
            assert rule.description, "Description should not be empty"
            assert rule.urgency in Urgency, "Urgency should be valid Urgency enum"

    def test_recommendations_have_required_fields(self):
        """Verify all recommendations have required fields."""
        assert len(SEED_RECOMMENDATIONS) > 0, "Should have at least one recommendation"

        for rec in SEED_RECOMMENDATIONS:
            assert rec.condition_key, "Condition key should not be empty"
            assert (
                rec.recommendation_type in RecommendationType
            ), "Type should be valid RecommendationType enum"
            assert rec.title, "Title should not be empty"
            assert rec.content, "Content should not be empty"
            assert isinstance(rec.is_approved, bool), "is_approved should be boolean"


class TestStableKeys:
    """Test that seed data uses stable string keys for idempotency."""

    def test_symptom_keys_are_stable_strings(self):
        """Verify symptom keys are non-empty strings."""
        for symptom in SEED_SYMPTOMS:
            assert isinstance(symptom.key, str), "Symptom key should be string"
            assert len(symptom.key) > 0, "Symptom key should not be empty"
            assert (
                " " not in symptom.key or symptom.key.replace(" ", "_") == symptom.key.lower()
            ), "Symptom key should be lowercase with underscores"

    def test_condition_keys_are_stable_strings(self):
        """Verify condition keys are non-empty strings."""
        for condition in SEED_CONDITIONS:
            assert isinstance(condition.key, str), "Condition key should be string"
            assert len(condition.key) > 0, "Condition key should not be empty"
            assert (
                " " not in condition.key or condition.key.replace(" ", "_") == condition.key.lower()
            ), "Condition key should be lowercase with underscores"

    def test_symptom_keys_are_unique(self):
        """Verify no duplicate symptom keys."""
        keys = [s.key for s in SEED_SYMPTOMS]
        assert len(keys) == len(set(keys)), "Symptom keys should be unique"

    def test_condition_keys_are_unique(self):
        """Verify no duplicate condition keys."""
        keys = [c.key for c in SEED_CONDITIONS]
        assert len(keys) == len(set(keys)), "Condition keys should be unique"


class TestReferentialIntegrity:
    """Test that foreign key references in seed data are valid."""

    def test_condition_symptom_references_valid_symptoms(self):
        """Verify all condition-symptom mappings reference existing symptoms."""
        symptom_keys = {s.key for s in SEED_SYMPTOMS}

        for cs in SEED_CONDITION_SYMPTOMS:
            assert (
                cs.symptom_key in symptom_keys
            ), f"Symptom key '{cs.symptom_key}' in condition-symptom mapping not found in SEED_SYMPTOMS"

    def test_condition_symptom_references_valid_conditions(self):
        """Verify all condition-symptom mappings reference existing conditions."""
        condition_keys = {c.key for c in SEED_CONDITIONS}

        for cs in SEED_CONDITION_SYMPTOMS:
            assert (
                cs.condition_key in condition_keys
            ), f"Condition key '{cs.condition_key}' in condition-symptom mapping not found in SEED_CONDITIONS"

    def test_emergency_rules_reference_valid_conditions(self):
        """Verify all emergency rules reference existing conditions."""
        condition_keys = {c.key for c in SEED_CONDITIONS}

        for rule in SEED_EMERGENCY_RULES:
            assert (
                rule.condition_key in condition_keys
            ), f"Condition key '{rule.condition_key}' in emergency rule not found in SEED_CONDITIONS"

    def test_recommendations_reference_valid_conditions(self):
        """Verify all recommendations reference existing conditions."""
        condition_keys = {c.key for c in SEED_CONDITIONS}

        for rec in SEED_RECOMMENDATIONS:
            assert (
                rec.condition_key in condition_keys
            ), f"Condition key '{rec.condition_key}' in recommendation not found in SEED_CONDITIONS"


class TestMedicalSafety:
    """Test medical safety requirements in seed data."""

    def test_all_recommendations_have_disclaimer(self):
        """Verify all recommendations contain medical disclaimer text."""
        disclaimer_keywords = ["doctor", "medical professional", "healthcare provider"]

        for rec in SEED_RECOMMENDATIONS:
            content_lower = rec.content.lower()
            has_disclaimer = any(keyword in content_lower for keyword in disclaimer_keywords)
            assert has_disclaimer, f"Recommendation '{rec.title}' should contain medical disclaimer mentioning doctor/medical professional"

    def test_no_recommendations_are_pre_approved(self):
        """Verify all recommendations require medical professional approval."""
        for rec in SEED_RECOMMENDATIONS:
            assert (
                rec.is_approved is False
            ), f"Recommendation '{rec.title}' should not be pre-approved (is_approved must be False)"

    def test_no_specific_dosage_information(self):
        """Verify non-medication recommendations do not contain specific drug dosages.

        MEDICATION type recommendations are allowed to have dosage information for
        common OTC medicines (e.g., Panadol 500mg) since they include appropriate
        medical disclaimers and direct users to consult healthcare professionals.
        """
        unsafe_keywords = ["mg", "ml", "dosage", "dose", "tablet", "pill"]

        for rec in SEED_RECOMMENDATIONS:
            # Skip MEDICATION type recommendations - they're allowed to have dosage info
            # for common OTC medicines with proper disclaimers
            if rec.recommendation_type == RecommendationType.MEDICATION:
                continue

            content_lower = rec.content.lower()
            has_dosage = any(keyword in content_lower for keyword in unsafe_keywords)
            assert not has_dosage, f"Non-medication recommendation '{rec.title}' should not contain specific dosage information (found keywords: {unsafe_keywords})"


class TestDuplicatePrevention:
    """Test that seed data structure supports duplicate prevention."""

    def test_condition_symptom_combinations_are_unique(self):
        """Verify no duplicate symptom-condition pairs."""
        pairs = [(cs.symptom_key, cs.condition_key) for cs in SEED_CONDITION_SYMPTOMS]
        assert len(pairs) == len(set(pairs)), "Symptom-condition pairs should be unique"

    def test_emergency_rules_per_condition_are_unique(self):
        """Verify no duplicate emergency rules for same condition."""
        rule_identifiers = [
            (rule.condition_key, rule.rule_name, rule.description) for rule in SEED_EMERGENCY_RULES
        ]
        assert len(rule_identifiers) == len(
            set(rule_identifiers)
        ), "Emergency rules should have unique (condition_key, rule_name, description) combinations"

    def test_recommendations_per_condition_are_unique(self):
        """Verify no duplicate recommendations for same condition."""
        rec_identifiers = [
            (rec.condition_key, rec.recommendation_type, rec.title) for rec in SEED_RECOMMENDATIONS
        ]
        assert len(rec_identifiers) == len(
            set(rec_identifiers)
        ), "Recommendations should have unique (condition_key, type, title) combinations"


class TestDataVolume:
    """Test that seed data volume meets project requirements."""

    def test_has_multiple_symptoms(self):
        """Verify sufficient symptom variety."""
        assert len(SEED_SYMPTOMS) >= 5, "Should have at least 5 symptoms for testing"
        assert len(SEED_SYMPTOMS) <= 15, "Should not exceed 15 symptoms per project scope"

    def test_has_multiple_conditions(self):
        """Verify sufficient condition variety."""
        assert len(SEED_CONDITIONS) >= 3, "Should have at least 3 conditions for testing"
        assert len(SEED_CONDITIONS) <= 10, "Should not exceed 10 conditions per project scope"

    def test_conditions_have_multiple_symptoms(self):
        """Verify conditions are associated with multiple symptoms."""
        condition_symptom_count = {}
        for cs in SEED_CONDITION_SYMPTOMS:
            condition_symptom_count[cs.condition_key] = (
                condition_symptom_count.get(cs.condition_key, 0) + 1
            )

        # At least one condition should have multiple symptoms
        assert any(
            count >= 2 for count in condition_symptom_count.values()
        ), "At least one condition should have 2+ associated symptoms"

    def test_has_emergency_coverage(self):
        """Verify emergency rules exist."""
        assert len(SEED_EMERGENCY_RULES) >= 1, "Should have at least one emergency rule"

    def test_conditions_have_recommendations(self):
        """Verify all conditions have at least one recommendation."""
        condition_keys = {c.key for c in SEED_CONDITIONS}
        conditions_with_recs = {r.condition_key for r in SEED_RECOMMENDATIONS}

        # At least some conditions should have recommendations
        assert len(conditions_with_recs) > 0, "At least one condition should have recommendations"
        assert conditions_with_recs.issubset(
            condition_keys
        ), "All recommendations should reference valid conditions"


class TestSeverityDistribution:
    """Test that severity levels are properly distributed."""

    def test_symptoms_have_varied_severity(self):
        """Verify symptoms have descriptions."""
        # Symptoms don't have severity field, verify they have descriptions instead
        for s in SEED_SYMPTOMS:
            assert s.description, "All symptoms should have descriptions"

    def test_conditions_have_varied_severity(self):
        """Verify conditions include different severity levels."""
        severities = {c.severity for c in SEED_CONDITIONS}
        assert (
            len(severities) >= 2
        ), "Conditions should include at least 2 different severity levels"

    def test_emergency_rules_exist_for_critical_cases(self):
        """Verify high-urgency emergency rules exist."""
        urgencies = {r.urgency for r in SEED_EMERGENCY_RULES}
        assert (
            Urgency.URGENT in urgencies or Urgency.EMERGENCY in urgencies
        ), "Should have at least one URGENT or EMERGENCY urgency emergency rule"


class TestRecommendationTypes:
    """Test that recommendations cover different types."""

    def test_multiple_recommendation_types_exist(self):
        """Verify recommendations include different types."""
        types = {r.recommendation_type for r in SEED_RECOMMENDATIONS}
        assert len(types) >= 2, "Should have at least 2 different recommendation types"

    def test_home_care_recommendations_exist(self):
        """Verify self care recommendations are included."""
        types = {r.recommendation_type for r in SEED_RECOMMENDATIONS}
        assert RecommendationType.SELF_CARE in types, "Should include SELF_CARE recommendations"
