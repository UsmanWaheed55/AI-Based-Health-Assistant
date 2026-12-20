"""Unit tests for symptom normalization."""

import pytest

from app.application.services.symptom_analysis_service import SymptomAnalysisService


class TestSymptomNormalization:
    """Test symptom name normalization."""

    def test_normalize_basic_symptom(self):
        """Test basic symptom normalization."""
        service = SymptomAnalysisService(None, None, None, None)  # type: ignore
        
        assert service._normalize_symptom_name("Fever") == "fever"
        assert service._normalize_symptom_name("FEVER") == "fever"
        assert service._normalize_symptom_name(" fever ") == "fever"

    def test_normalize_multi_word_symptom(self):
        """Test multi-word symptom normalization."""
        service = SymptomAnalysisService(None, None, None, None)  # type: ignore
        
        assert service._normalize_symptom_name("Sore Throat") == "sore_throat"
        assert service._normalize_symptom_name("sore throat") == "sore_throat"
        assert service._normalize_symptom_name("  Sore  Throat  ") == "sore_throat"

    def test_normalize_hyphenated_symptom(self):
        """Test symptom with existing underscores."""
        service = SymptomAnalysisService(None, None, None, None)  # type: ignore
        
        assert service._normalize_symptom_name("body_aches") == "body_aches"
        assert service._normalize_symptom_name("BODY ACHES") == "body_aches"
