"""Unit tests for ML prediction service."""

from pathlib import Path

import joblib
import numpy as np
import pytest

from app.application.services.ml_prediction_service import MLPredictionService


class _DummyModel:
    def __init__(self, probs):
        self._probs = probs

    def predict_proba(self, X):  # noqa: N803
        return np.array(self._probs)


class TestMLPredictionService:
    """Test ML prediction service."""

    @pytest.fixture
    def mock_model_artifacts(self, tmp_path: Path):
        """Create mock model artifacts for testing."""
        # Create mock model
        mock_model = _DummyModel([[0.1, 0.3, 0.5, 0.05, 0.05]])

        # Save model
        model_path = tmp_path / "model.joblib"
        joblib.dump(mock_model, model_path)

        # Create feature map
        feature_map = {
            "symptoms": {
                "fever": 0,
                "cough": 1,
                "headache": 2,
                "fatigue": 3,
            },
            "conditions": {
                "0": "common_cold",
                "1": "influenza",
                "2": "migraine",
                "3": "tension_headache",
                "4": "acute_bronchitis",
            },
            "n_features": 4,
            "n_classes": 5,
        }

        import json

        feature_map_path = tmp_path / "feature_map.json"
        with open(feature_map_path, "w") as f:
            json.dump(feature_map, f)

        # Create metadata
        metadata = {
            "model_version": "1.0.0",
            "model_type": "test_model",
            "medical_disclaimer": "This is a test disclaimer",
        }

        metadata_path = tmp_path / "model_metadata.json"
        with open(metadata_path, "w") as f:
            json.dump(metadata, f)

        return tmp_path

    def test_service_initialization_success(self, mock_model_artifacts: Path):
        """Test successful service initialization."""
        service = MLPredictionService(model_path=str(mock_model_artifacts))
        assert service.initialize() is True
        assert service.is_available is True

    def test_service_initialization_missing_model(self, tmp_path: Path):
        """Test initialization with missing model."""
        service = MLPredictionService(model_path=str(tmp_path))
        assert service.initialize() is False
        assert service.is_available is False

    def test_encode_symptoms(self, mock_model_artifacts: Path):
        """Test symptom encoding to feature vector."""
        service = MLPredictionService(model_path=str(mock_model_artifacts))
        service.initialize()

        # Test with recognized symptoms
        symptoms = ["fever", "cough"]
        encoded = service._encode_symptoms(symptoms)

        assert encoded.shape == (1, 4)
        assert encoded[0][0] == 1  # fever
        assert encoded[0][1] == 1  # cough
        assert encoded[0][2] == 0  # headache
        assert encoded[0][3] == 0  # fatigue

    def test_encode_symptoms_normalization(self, mock_model_artifacts: Path):
        """Test symptom name normalization during encoding."""
        service = MLPredictionService(model_path=str(mock_model_artifacts))
        service.initialize()

        # Test with uppercase and spaces
        symptoms = ["FEVER", "  Cough  ", "Head Ache"]  # "Head Ache" won't match "headache"
        encoded = service._encode_symptoms(symptoms)

        assert encoded[0][0] == 1  # fever (normalized)
        assert encoded[0][1] == 1  # cough (normalized)
        assert encoded[0][2] == 0  # headache won't match "head_ache"

    def test_predict_top_k(self, mock_model_artifacts: Path):
        """Test top-k prediction."""
        service = MLPredictionService(model_path=str(mock_model_artifacts))
        service.initialize()

        symptoms = ["fever", "cough"]
        results = service.predict_top_k(symptoms, k=3)

        assert len(results) == 3
        # Check results are ranked by score (descending)
        assert results[0].score >= results[1].score >= results[2].score
        # Check rank assignment
        assert results[0].rank == 1
        assert results[1].rank == 2
        assert results[2].rank == 3
        # Highest score should be for class 2 (migraine) based on mock
        assert results[0].condition_id == "migraine"
        assert results[0].score == 0.5

    def test_predict_without_initialization(self):
        """Test prediction fails without initialization."""
        service = MLPredictionService(model_path="/nonexistent")

        with pytest.raises(RuntimeError, match="not initialized"):
            service.predict_top_k(["fever"])

    def test_get_model_version(self, mock_model_artifacts: Path):
        """Test getting model version."""
        service = MLPredictionService(model_path=str(mock_model_artifacts))

        # Before initialization
        assert service.get_model_version() == "N/A"

        # After initialization
        service.initialize()
        assert service.get_model_version() == "1.0.0"

    def test_get_medical_disclaimer(self, mock_model_artifacts: Path):
        """Test getting medical disclaimer."""
        service = MLPredictionService(model_path=str(mock_model_artifacts))
        service.initialize()

        disclaimer = service.get_medical_disclaimer()
        assert "test disclaimer" in disclaimer.lower()

    def test_missing_model_fallback(self, tmp_path: Path):
        """Test graceful fallback when model is missing."""
        service = MLPredictionService(model_path=str(tmp_path))

        # Initialize should fail gracefully
        assert service.initialize() is False
        assert service.is_available is False

        # Attempting prediction should raise clear error
        with pytest.raises(RuntimeError, match="not initialized"):
            service.predict_top_k(["fever"])


class _DummyModel:
    def __init__(self, probs):
        self._probs = probs

    def predict_proba(self, X):  # noqa: N803
        return np.array(self._probs)


class TestFeatureEncoding:
    """Test feature encoding logic."""

    def test_binary_encoding(self, tmp_path: Path):
        """Test that feature encoding produces binary vectors."""
        import json

        # Create minimal feature map
        feature_map = {
            "symptoms": {"symptom_a": 0, "symptom_b": 1, "symptom_c": 2},
            "conditions": {"0": "condition_x"},
            "n_features": 3,
            "n_classes": 1,
        }

        feature_map_path = tmp_path / "feature_map.json"
        with open(feature_map_path, "w") as f:
            json.dump(feature_map, f)

        # Create dummy model
        mock_model = _DummyModel([[1.0]])

        model_path = tmp_path / "model.joblib"
        joblib.dump(mock_model, model_path)

        # Test encoding
        service = MLPredictionService(model_path=str(tmp_path))
        service.initialize()

        encoded = service._encode_symptoms(["symptom_a", "symptom_c"])

        # Should be binary
        assert np.all((encoded == 0) | (encoded == 1))
        # Correct features set
        assert encoded[0][0] == 1  # symptom_a
        assert encoded[0][1] == 0  # symptom_b
        assert encoded[0][2] == 1  # symptom_c

    def test_unrecognized_symptoms_ignored(self, tmp_path: Path):
        """Test that unrecognized symptoms are safely ignored."""
        import json

        feature_map = {
            "symptoms": {"known_symptom": 0},
            "conditions": {"0": "condition"},
            "n_features": 1,
            "n_classes": 1,
        }

        feature_map_path = tmp_path / "feature_map.json"
        with open(feature_map_path, "w") as f:
            json.dump(feature_map, f)

        mock_model = _DummyModel([[1.0]])

        model_path = tmp_path / "model.joblib"
        joblib.dump(mock_model, model_path)

        service = MLPredictionService(model_path=str(tmp_path))
        service.initialize()

        # Include both known and unknown symptoms
        encoded = service._encode_symptoms(["known_symptom", "unknown_symptom", "another_unknown"])

        # Should only encode known symptom
        assert encoded.shape == (1, 1)
        assert encoded[0][0] == 1
