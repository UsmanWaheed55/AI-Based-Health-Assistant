"""ML model loader for health condition prediction."""

import json
import logging
from pathlib import Path
from typing import Any

import joblib  # type: ignore[import-not-found]

logger = logging.getLogger(__name__)


class ModelLoader:
    """Loads and manages ML model artifacts."""

    def __init__(self, model_path: str | None = None):
        """Initialize model loader.

        Args:
            model_path: Path to model directory (defaults to backend/ml/models/)
        """
        if model_path:
            self.model_dir = Path(model_path)
        else:
            # Default to backend/ml/models/
            backend_dir = Path(__file__).parent.parent.parent.parent
            self.model_dir = backend_dir / "ml" / "models"

        self._model: Any | None = None
        self._feature_map: dict[str, Any] | None = None
        self._metadata: dict[str, Any] | None = None
        self._load_error: str | None = None

    def load(self) -> bool:
        """Load model artifacts.

        Returns:
            True if successful, False otherwise
        """
        try:
            # Load model
            model_path = self.model_dir / "model.joblib"
            if not model_path.exists():
                self._load_error = f"Model file not found: {model_path}"
                logger.warning(self._load_error)
                return False

            self._model = joblib.load(model_path)
            logger.info(f"Model loaded from {model_path}")

            # Load feature map
            feature_map_path = self.model_dir / "feature_map.json"
            if not feature_map_path.exists():
                self._load_error = f"Feature map not found: {feature_map_path}"
                logger.warning(self._load_error)
                return False

            with open(feature_map_path) as f:
                self._feature_map = json.load(f)
            logger.info(f"Feature map loaded from {feature_map_path}")

            # Load metadata (optional)
            metadata_path = self.model_dir / "model_metadata.json"
            if metadata_path.exists():
                with open(metadata_path) as f:
                    self._metadata = json.load(f)
                logger.info(f"Metadata loaded from {metadata_path}")
            else:
                self._metadata = {}

            return True

        except Exception as e:
            self._load_error = f"Failed to load model: {str(e)}"
            logger.error(self._load_error, exc_info=True)
            return False

    @property
    def is_loaded(self) -> bool:
        """Check if model is loaded."""
        return self._model is not None and self._feature_map is not None

    @property
    def model(self) -> Any:
        """Get loaded model."""
        if not self.is_loaded:
            raise RuntimeError(f"Model not loaded: {self._load_error}")
        return self._model

    @property
    def feature_map(self) -> dict[str, Any]:
        """Get feature map."""
        if not self.is_loaded:
            raise RuntimeError(f"Model not loaded: {self._load_error}")
        return self._feature_map  # type: ignore

    @property
    def metadata(self) -> dict[str, Any]:
        """Get model metadata."""
        if not self.is_loaded:
            raise RuntimeError(f"Model not loaded: {self._load_error}")
        return self._metadata  # type: ignore

    @property
    def load_error(self) -> str | None:
        """Get load error message if any."""
        return self._load_error
