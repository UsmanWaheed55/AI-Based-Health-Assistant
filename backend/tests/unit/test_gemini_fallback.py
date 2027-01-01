"""Unit tests for Gemini AI fallback functionality."""

import json
from unittest.mock import AsyncMock, Mock, patch

import httpx
import pytest

from app.infrastructure.ai.gemini_service import GeminiService
from app.presentation.schemas.symptom_check import ConditionMatch


class TestGeminiService:
    """Tests for GeminiService."""

    @pytest.fixture
    def gemini_service(self):
        """Create GeminiService instance for testing."""
        return GeminiService(
            api_key="test_api_key_12345",
            model="gemini-2.0-flash-exp",
        )

    @pytest.fixture
    def mock_gemini_response(self):
        """Sample Gemini API response."""
        return {
            "conditions": [
                {
                    "condition_name": "Seasonal Allergies",
                    "common_name": "Hay Fever",
                    "confidence_score": 0.72,
                    "severity": "mild",
                    "matched_symptoms": ["sneezing", "runny nose", "itchy eyes"],
                    "recommended_specialist": "Allergist",
                }
            ]
        }

    @pytest.mark.asyncio
    async def test_gemini_service_initialization(self):
        """Test GeminiService initialization."""
        service = GeminiService(api_key="test_key", model="gemini-2.0-flash-exp")
        assert service.api_key == "test_key"
        assert service.model == "gemini-2.0-flash-exp"
        assert service.base_url == "https://generativelanguage.googleapis.com/v1beta/models"

    @pytest.mark.asyncio
    async def test_gemini_service_no_api_key(self):
        """Test GeminiService handles missing API key gracefully."""
        service = GeminiService(api_key=None, model="gemini-2.0-flash-exp")
        result = await service.analyze_symptoms_fallback(["fever", "headache"])
        assert result is None

    @pytest.mark.asyncio
    async def test_analyze_symptoms_fallback_success(self, gemini_service, mock_gemini_response):
        """Test successful Gemini fallback analysis."""
        with patch.object(
            gemini_service, "_call_gemini_api", return_value=json.dumps(mock_gemini_response)
        ):
            result = await gemini_service.analyze_symptoms_fallback(
                ["sneezing", "runny nose", "itchy eyes"]
            )

            assert result is not None
            assert "conditions" in result
            assert len(result["conditions"]) == 1
            assert result["conditions"][0]["condition_name"] == "Seasonal Allergies"
            assert result["conditions"][0]["common_name"] == "Hay Fever"
            assert result["conditions"][0]["confidence_score"] == 0.72
            assert result["conditions"][0]["severity"] == "mild"

    @pytest.mark.asyncio
    async def test_analyze_symptoms_fallback_api_failure(self, gemini_service):
        """Test Gemini fallback handles API failure gracefully."""
        with patch.object(gemini_service, "_call_gemini_api", return_value=None):
            result = await gemini_service.analyze_symptoms_fallback(["fever", "cough"])
            assert result is None

    @pytest.mark.asyncio
    async def test_call_gemini_api_success(self, gemini_service):
        """Test successful Gemini API call."""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "candidates": [
                {"content": {"parts": [{"text": '{"condition_name": "Test Condition"}'}]}}
            ]
        }

        with patch("httpx.AsyncClient.post", return_value=mock_response):
            result = await gemini_service._call_gemini_api("test prompt")
            assert result == '{"condition_name": "Test Condition"}'

    @pytest.mark.asyncio
    async def test_call_gemini_api_http_error(self, gemini_service):
        """Test Gemini API call handles HTTP errors."""
        with patch(
            "httpx.AsyncClient.post",
            side_effect=httpx.HTTPStatusError(
                "Error", request=Mock(), response=Mock(status_code=429)
            ),
        ):
            result = await gemini_service._call_gemini_api("test prompt")
            assert result is None

    @pytest.mark.asyncio
    async def test_call_gemini_api_timeout(self, gemini_service):
        """Test Gemini API call handles timeout."""
        with patch(
            "httpx.AsyncClient.post",
            side_effect=httpx.TimeoutException("Timeout"),
        ):
            result = await gemini_service._call_gemini_api("test prompt")
            assert result is None

    @pytest.mark.asyncio
    async def test_parse_json_response_clean_json(self, gemini_service):
        """Test parsing clean JSON response."""
        json_str = '{"conditions": [{"condition_name": "Test", "severity": "mild"}]}'
        result = gemini_service._parse_json_response(json_str)
        assert result == {"conditions": [{"condition_name": "Test", "severity": "mild"}]}

    @pytest.mark.asyncio
    async def test_parse_json_response_with_markdown_fences(self, gemini_service):
        """Test parsing JSON wrapped in markdown code fences."""
        json_str = '```json\n{"conditions": [{"condition_name": "Test"}]}\n```'
        result = gemini_service._parse_json_response(json_str)
        assert result == {"conditions": [{"condition_name": "Test"}]}

    @pytest.mark.asyncio
    async def test_parse_json_response_with_plain_markdown(self, gemini_service):
        """Test parsing JSON wrapped in plain markdown fences."""
        json_str = '```\n{"conditions": [{"condition_name": "Test"}]}\n```'
        result = gemini_service._parse_json_response(json_str)
        assert result == {"conditions": [{"condition_name": "Test"}]}

    @pytest.mark.asyncio
    async def test_parse_json_response_invalid_json(self, gemini_service):
        """Test parsing invalid JSON returns None."""
        json_str = '{"condition_name": invalid json}'
        result = gemini_service._parse_json_response(json_str)
        assert result is None

    @pytest.mark.asyncio
    async def test_parse_json_response_empty_string(self, gemini_service):
        """Test parsing empty string returns None."""
        result = gemini_service._parse_json_response("")
        assert result is None


class TestSymptomAnalysisServiceGeminiFallback:
    """Tests for SymptomAnalysisService with Gemini fallback."""

    @pytest.mark.asyncio
    async def test_try_gemini_fallback_success(self):
        """Test _try_gemini_fallback converts Gemini response to ConditionMatch."""
        from app.application.services.symptom_analysis_service import SymptomAnalysisService

        # Mock dependencies
        mock_symptom_repo = Mock()
        mock_condition_repo = Mock()
        mock_emergency_repo = Mock()
        mock_check_repo = Mock()
        mock_gemini_service = Mock()

        # Mock Gemini response with conditions array
        mock_gemini_response = {
            "conditions": [
                {
                    "condition_name": "Migraine",
                    "common_name": "Severe Headache",
                    "confidence_score": 0.78,
                    "severity": "moderate",
                    "matched_symptoms": ["severe headache", "nausea"],
                    "recommended_specialist": "Neurologist",
                }
            ]
        }
        mock_gemini_service.analyze_symptoms_fallback = AsyncMock(
            return_value=mock_gemini_response
        )

        # Create service
        service = SymptomAnalysisService(
            symptom_repo=mock_symptom_repo,
            condition_repo=mock_condition_repo,
            emergency_rule_repo=mock_emergency_repo,
            symptom_check_repo=mock_check_repo,
            gemini_service=mock_gemini_service,
        )

        # Test fallback
        result = await service._try_gemini_fallback(["severe headache", "nausea"])

        # Verify result
        assert len(result) == 1
        condition_match = result[0]
        assert isinstance(condition_match, ConditionMatch)
        assert condition_match.condition_name == "Migraine"
        assert condition_match.common_name == "Severe Headache"
        assert condition_match.confidence_score == 0.78
        assert condition_match.severity == "moderate"
        assert condition_match.matched_symptoms == ["severe headache", "nausea"]

    @pytest.mark.asyncio
    async def test_try_gemini_fallback_no_gemini_service(self):
        """Test _try_gemini_fallback returns empty list when no GeminiService."""
        from app.application.services.symptom_analysis_service import SymptomAnalysisService

        # Mock dependencies
        mock_symptom_repo = Mock()
        mock_condition_repo = Mock()
        mock_emergency_repo = Mock()
        mock_check_repo = Mock()

        # Create service without GeminiService
        service = SymptomAnalysisService(
            symptom_repo=mock_symptom_repo,
            condition_repo=mock_condition_repo,
            emergency_rule_repo=mock_emergency_repo,
            symptom_check_repo=mock_check_repo,
            gemini_service=None,
        )

        # Test fallback
        result = await service._try_gemini_fallback(["fever", "cough"])

        # Verify empty result
        assert result == []

    @pytest.mark.asyncio
    async def test_try_gemini_fallback_api_failure(self):
        """Test _try_gemini_fallback handles API failure gracefully."""
        from app.application.services.symptom_analysis_service import SymptomAnalysisService

        # Mock dependencies
        mock_symptom_repo = Mock()
        mock_condition_repo = Mock()
        mock_emergency_repo = Mock()
        mock_check_repo = Mock()
        mock_gemini_service = Mock()

        # Mock Gemini API failure
        mock_gemini_service.analyze_symptoms_fallback = AsyncMock(return_value=None)

        # Create service
        service = SymptomAnalysisService(
            symptom_repo=mock_symptom_repo,
            condition_repo=mock_condition_repo,
            emergency_rule_repo=mock_emergency_repo,
            symptom_check_repo=mock_check_repo,
            gemini_service=mock_gemini_service,
        )

        # Test fallback
        result = await service._try_gemini_fallback(["fever", "cough"])

        # Verify empty result
        assert result == []

    @pytest.mark.asyncio
    async def test_gemini_fallback_missing_required_fields(self):
        """Test _try_gemini_fallback handles missing required fields."""
        from app.application.services.symptom_analysis_service import SymptomAnalysisService

        # Mock dependencies
        mock_symptom_repo = Mock()
        mock_condition_repo = Mock()
        mock_emergency_repo = Mock()
        mock_check_repo = Mock()
        mock_gemini_service = Mock()

        # Mock Gemini response missing required conditions array
        mock_gemini_response = {
            "condition_name": "Test",
            # Missing required 'conditions' array
        }
        mock_gemini_service.analyze_symptoms_fallback = AsyncMock(
            return_value=mock_gemini_response
        )

        # Create service
        service = SymptomAnalysisService(
            symptom_repo=mock_symptom_repo,
            condition_repo=mock_condition_repo,
            emergency_rule_repo=mock_emergency_repo,
            symptom_check_repo=mock_check_repo,
            gemini_service=mock_gemini_service,
        )

        # Test fallback - should handle gracefully
        result = await service._try_gemini_fallback(["fever"])

        # Verify empty result when validation fails
        assert result == []
