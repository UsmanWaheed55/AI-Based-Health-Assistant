"""ML-based condition prediction service."""

import logging

import numpy as np  # type: ignore[import-not-found]

from app.infrastructure.ml.model_loader import ModelLoader

logger = logging.getLogger(__name__)

MEDICAL_DISCLAIMER = (
    "IMPORTANT: This is not a medical diagnosis. This prediction is based on a machine learning "
    "model trained on limited data for educational/demonstration purposes only. It should NOT be "
    "used for clinical decision-making. Always consult qualified healthcare professionals for "
    "proper medical assessment, diagnosis, and treatment."
)


class PredictionResult:
    """ML prediction result."""

    def __init__(
        self,
        condition_id: str,
        condition_name: str,
        score: float,
        rank: int,
    ):
        """Initialize prediction result.

        Args:
            condition_id: Condition identifier
            condition_name: Human-readable condition name
            score: Prediction confidence score (0-1)
            rank: Rank in prediction (1=highest)
        """
        self.condition_id = condition_id
        self.condition_name = condition_name
        self.score = score
        self.rank = rank


class MLPredictionService:
    """Service for ML-based health condition prediction."""

    def __init__(self, model_path: str | None = None):
        """Initialize prediction service.

        Args:
            model_path: Optional path to model directory
        """
        self.model_loader = ModelLoader(model_path)
        self._is_initialized = False

    def initialize(self) -> bool:
        """Initialize the service by loading the model.

        Returns:
            True if successful, False otherwise
        """
        if self._is_initialized:
            return True

        success = self.model_loader.load()
        if success:
            self._is_initialized = True
            logger.info("ML prediction service initialized successfully")
        else:
            logger.warning(
                f"ML prediction service could not load model: {self.model_loader.load_error}"
            )

        return success

    def _encode_symptoms(self, symptoms: list[str]) -> np.ndarray:
        """Encode symptoms into binary feature vector.

        Args:
            symptoms: List of symptom names

        Returns:
            Binary feature vector
        """
        if not self._is_initialized:
            raise RuntimeError("Service not initialized")

        feature_map = self.model_loader.feature_map
        symptom_to_idx = feature_map["symptoms"]
        n_features = feature_map["n_features"]

        # Create binary vector
        feature_vector = np.zeros(n_features, dtype=int)

        # Normalize symptom names (lowercase, strip, replace spaces with underscores)
        normalized_symptoms = [s.lower().strip().replace(" ", "_") for s in symptoms]

        # Set features for recognized symptoms
        for symptom in normalized_symptoms:
            if symptom in symptom_to_idx:
                feature_vector[symptom_to_idx[symptom]] = 1

        return feature_vector.reshape(1, -1)

    def predict_top_k(self, symptoms: list[str], k: int = 3) -> list[PredictionResult]:
        """Predict top-k most likely conditions.

        Args:
            symptoms: List of reported symptoms
            k: Number of top predictions to return

        Returns:
            List of PredictionResult objects, ranked by score

        Raises:
            RuntimeError: If service not initialized or prediction fails
        """
        if not self._is_initialized:
            raise RuntimeError(
                "ML prediction service not initialized. Model artifacts may be missing."
            )

        try:
            # Encode symptoms
            X = self._encode_symptoms(symptoms)  # noqa: N806

            # Get predictions
            model = self.model_loader.model
            probabilities = model.predict_proba(X)[0]

            # Get top-k predictions
            top_k_indices = np.argsort(probabilities)[-k:][::-1]

            # Build results
            condition_map = self.model_loader.feature_map["conditions"]
            results = []

            for rank, idx in enumerate(top_k_indices, start=1):
                condition_id = condition_map[str(idx)]
                score = float(probabilities[idx])

                # Convert condition_id to human-readable name
                condition_name = condition_id.replace("_", " ").title()

                results.append(
                    PredictionResult(
                        condition_id=condition_id,
                        condition_name=condition_name,
                        score=score,
                        rank=rank,
                    )
                )

            return results

        except Exception as e:
            logger.error(f"Prediction failed: {str(e)}", exc_info=True)
            raise RuntimeError(f"Prediction failed: {str(e)}") from e

    def get_model_version(self) -> str:
        """Get model version.

        Returns:
            Model version string
        """
        if not self._is_initialized:
            return "N/A"

        return self.model_loader.metadata.get("model_version", "unknown")  # type: ignore[no-any-return]

    def get_medical_disclaimer(self) -> str:
        """Get medical disclaimer text.

        Returns:
            Medical disclaimer
        """
        # Use model metadata disclaimer if available, otherwise use default
        if self._is_initialized and "medical_disclaimer" in self.model_loader.metadata:
            return self.model_loader.metadata["medical_disclaimer"]  # type: ignore[no-any-return]
        return MEDICAL_DISCLAIMER

    @property
    def is_available(self) -> bool:
        """Check if ML prediction is available."""
        return self._is_initialized
