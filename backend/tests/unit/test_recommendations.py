"""Unit tests for recommendation service."""

from unittest.mock import AsyncMock, Mock
from uuid import uuid4

import pytest

from app.application.services.recommendation_service import (
    MEDICAL_DISCLAIMER,
    SEVERITY_GUIDANCE,
    RecommendationService,
)
from app.infrastructure.database.models.enums import RecommendationType, Severity


class TestRecommendationService:
    """Test recommendation service."""

    @pytest.fixture
    def mock_repo(self):
        """Create mock recommendation repository."""
        return Mock()

    @pytest.fixture
    def mock_db_session(self):
        """Create mock database session."""
        session = Mock()
        session.execute = AsyncMock()
        return session

    @pytest.fixture
    def service(self, mock_repo, mock_db_session):
        """Create recommendation service with mocks."""
        return RecommendationService(mock_repo, mock_db_session)

    @pytest.mark.asyncio
    async def test_get_recommendations_by_condition_success(
        self, service, mock_repo, mock_db_session
    ):
        """Test getting recommendations for a condition."""
        condition_id = uuid4()

        # Mock condition
        mock_condition = Mock()
        mock_condition.id = condition_id
        mock_condition.name = "common_cold"
        mock_condition.common_name = "Cold"
        mock_condition.severity = Severity.LOW

        # Mock DB query result
        mock_result = Mock()
        mock_result.scalar_one_or_none.return_value = mock_condition
        mock_db_session.execute.return_value = mock_result

        # Mock recommendations
        mock_rec1 = Mock()
        mock_rec1.id = uuid4()
        mock_rec1.recommendation_type = RecommendationType.SELF_CARE
        mock_rec1.title = "Rest and Hydration"
        mock_rec1.content = "Get plenty of rest and drink fluids."
        mock_rec1.priority = 1
        mock_rec1.is_approved = True

        mock_rec2 = Mock()
        mock_rec2.id = uuid4()
        mock_rec2.recommendation_type = RecommendationType.DOCTOR_VISIT
        mock_rec2.title = "See Doctor If..."
        mock_rec2.content = "Consult if symptoms persist beyond 10 days."
        mock_rec2.priority = 2
        mock_rec2.is_approved = False

        mock_repo.find_by_condition_id = AsyncMock(return_value=[mock_rec1, mock_rec2])

        # Execute
        result = await service.get_recommendations_by_condition(condition_id)

        # Verify
        assert result.has_recommendations is True
        assert result.condition is not None
        assert result.condition.name == "common_cold"
        assert len(result.recommendations) == 2
        assert len(result.self_care) == 1
        assert len(result.when_to_see_doctor) == 1
        assert len(result.emergency_guidance) == 0
        assert MEDICAL_DISCLAIMER in result.medical_disclaimer

    @pytest.mark.asyncio
    async def test_get_recommendations_condition_not_found(
        self, service, mock_repo, mock_db_session
    ):
        """Test handling of non-existent condition."""
        condition_id = uuid4()

        # Mock no condition found
        mock_result = Mock()
        mock_result.scalar_one_or_none.return_value = None
        mock_db_session.execute.return_value = mock_result

        # Execute
        result = await service.get_recommendations_by_condition(condition_id)

        # Verify safe fallback
        assert result.has_recommendations is False
        assert result.condition is None
        assert len(result.recommendations) == 0
        assert MEDICAL_DISCLAIMER in result.medical_disclaimer

    @pytest.mark.asyncio
    async def test_fallback_response_for_missing_recommendations(
        self, service, mock_repo, mock_db_session
    ):
        """Test fallback when condition exists but has no recommendations."""
        condition_id = uuid4()

        # Mock condition
        mock_condition = Mock()
        mock_condition.id = condition_id
        mock_condition.name = "test_condition"
        mock_condition.common_name = "Test"
        mock_condition.severity = Severity.MODERATE

        mock_result = Mock()
        mock_result.scalar_one_or_none.return_value = mock_condition
        mock_db_session.execute.return_value = mock_result

        # No recommendations
        mock_repo.find_by_condition_id = AsyncMock(return_value=[])

        # Execute
        result = await service.get_recommendations_by_condition(condition_id)

        # Verify fallback
        assert result.has_recommendations is False
        assert result.condition is not None
        assert len(result.recommendations) > 0  # Fallback items
        assert MEDICAL_DISCLAIMER in result.medical_disclaimer

    @pytest.mark.asyncio
    async def test_emergency_fallback_for_critical_severity(
        self, service, mock_repo, mock_db_session
    ):
        """Test that critical severity gets emergency fallback."""
        condition_id = uuid4()

        # Mock critical condition
        mock_condition = Mock()
        mock_condition.id = condition_id
        mock_condition.name = "heart_attack"
        mock_condition.common_name = "Heart Attack"
        mock_condition.severity = Severity.CRITICAL

        mock_result = Mock()
        mock_result.scalar_one_or_none.return_value = mock_condition
        mock_db_session.execute.return_value = mock_result

        # No recommendations
        mock_repo.find_by_condition_id = AsyncMock(return_value=[])

        # Execute
        result = await service.get_recommendations_by_condition(condition_id)

        # Verify emergency guidance
        assert result.has_recommendations is False
        assert len(result.emergency_guidance) > 0
        assert (
            "1122" in result.emergency_guidance[0].content
            or "emergency" in result.emergency_guidance[0].content.lower()
        )

    @pytest.mark.asyncio
    async def test_get_recommendations_by_severity(self, service, mock_repo):
        """Test getting recommendations by severity level."""
        # Mock recommendations
        mock_rec = Mock()
        mock_rec.id = uuid4()
        mock_rec.recommendation_type = RecommendationType.SELF_CARE
        mock_rec.title = "General Self-Care"
        mock_rec.content = "Take it easy."
        mock_rec.priority = 1
        mock_rec.is_approved = True

        mock_repo.find_by_severity = AsyncMock(return_value=[mock_rec])

        # Execute
        result = await service.get_recommendations_by_severity(Severity.LOW)

        # Verify
        assert result.severity == "low"
        assert len(result.recommendations) == 1
        assert SEVERITY_GUIDANCE[Severity.LOW] in result.general_guidance
        assert MEDICAL_DISCLAIMER in result.medical_disclaimer

    @pytest.mark.asyncio
    async def test_severity_guidance_includes_medical_disclaimer(self, service):
        """Test that all responses include medical disclaimer."""
        # Test each severity level
        for severity in Severity:
            # Mock empty recommendations
            mock_repo = Mock()
            mock_repo.find_by_severity = AsyncMock(return_value=[])
            service.recommendation_repo = mock_repo

            result = await service.get_recommendations_by_severity(severity)

            assert MEDICAL_DISCLAIMER in result.medical_disclaimer
            assert result.general_guidance is not None
            assert len(result.general_guidance) > 0

    def test_severity_guidance_completeness(self):
        """Test that severity guidance exists for all severity levels."""
        for severity in Severity:
            assert severity in SEVERITY_GUIDANCE
            assert len(SEVERITY_GUIDANCE[severity]) > 0

    @pytest.mark.asyncio
    async def test_categorization_by_type(self, service, mock_repo, mock_db_session):
        """Test that recommendations are properly categorized by type."""
        condition_id = uuid4()

        # Mock condition
        mock_condition = Mock()
        mock_condition.id = condition_id
        mock_condition.name = "test"
        mock_condition.common_name = "Test"
        mock_condition.severity = Severity.MODERATE

        mock_result = Mock()
        mock_result.scalar_one_or_none.return_value = mock_condition
        mock_db_session.execute.return_value = mock_result

        # Mock different recommendation types
        mock_self_care = Mock()
        mock_self_care.id = uuid4()
        mock_self_care.recommendation_type = RecommendationType.SELF_CARE
        mock_self_care.title = "Self Care"
        mock_self_care.content = "Content"
        mock_self_care.priority = 1
        mock_self_care.is_approved = True

        mock_doctor = Mock()
        mock_doctor.id = uuid4()
        mock_doctor.recommendation_type = RecommendationType.DOCTOR_VISIT
        mock_doctor.title = "Doctor"
        mock_doctor.content = "Content"
        mock_doctor.priority = 2
        mock_doctor.is_approved = True

        mock_emergency = Mock()
        mock_emergency.id = uuid4()
        mock_emergency.recommendation_type = RecommendationType.EMERGENCY
        mock_emergency.title = "Emergency"
        mock_emergency.content = "Content"
        mock_emergency.priority = 1
        mock_emergency.is_approved = True

        mock_repo.find_by_condition_id = AsyncMock(
            return_value=[mock_self_care, mock_doctor, mock_emergency]
        )

        # Execute
        result = await service.get_recommendations_by_condition(condition_id)

        # Verify categorization
        assert len(result.self_care) == 1
        assert len(result.when_to_see_doctor) == 1
        assert len(result.emergency_guidance) == 1
        assert len(result.recommendations) == 3


class TestMedicalDisclaimer:
    """Test medical disclaimer inclusion."""

    def test_disclaimer_is_comprehensive(self):
        """Test that medical disclaimer covers key points."""
        assert "not a medical diagnosis" in MEDICAL_DISCLAIMER.lower()
        assert "healthcare professional" in MEDICAL_DISCLAIMER.lower()
        assert "emergency" in MEDICAL_DISCLAIMER.lower()
        assert len(MEDICAL_DISCLAIMER) > 100  # Substantial disclaimer

    def test_severity_guidance_emphasizes_professional_care(self):
        """Test that severity guidance appropriately emphasizes professional care."""
        # Critical should mention emergency
        assert "emergency" in SEVERITY_GUIDANCE[Severity.CRITICAL].lower()
        assert "1122" in SEVERITY_GUIDANCE[Severity.CRITICAL]

        # High should emphasize prompt attention
        assert (
            "prompt" in SEVERITY_GUIDANCE[Severity.HIGH].lower()
            or "immediate" in SEVERITY_GUIDANCE[Severity.HIGH].lower()
        )

        # All should mention professional care in some form
        for guidance in SEVERITY_GUIDANCE.values():
            assert any(
                term in guidance.lower()
                for term in ["healthcare", "doctor", "professional", "emergency", "medical"]
            )
