#!/usr/bin/env python3
"""Quick import test for integration changes."""

import sys
from pathlib import Path

# Add backend to path
backend_path = Path(__file__).parent / "backend"
sys.path.insert(0, str(backend_path))

print("Testing imports...")

try:
    from app.application.services.symptom_analysis_service import SymptomAnalysisService
    print("✓ SymptomAnalysisService imported")
except Exception as e:
    print(f"✗ SymptomAnalysisService import failed: {e}")
    sys.exit(1)

try:
    from app.presentation.schemas.symptom_check import (
        RecommendationSummary,
        SymptomCheckResponse,
    )
    print("✓ Schema classes imported")
except Exception as e:
    print(f"✗ Schema import failed: {e}")
    sys.exit(1)

try:
    from app.application.services.ml_prediction_service import MLPredictionService
    print("✓ MLPredictionService imported")
except Exception as e:
    print(f"✗ MLPredictionService import failed: {e}")
    sys.exit(1)

try:
    from app.application.services.recommendation_service import RecommendationService
    print("✓ RecommendationService imported")
except Exception as e:
    print(f"✗ RecommendationService import failed: {e}")
    sys.exit(1)

try:
    from app.domain.interfaces.recommendation_repository import IRecommendationRepository
    print("✓ IRecommendationRepository imported")
except Exception as e:
    print(f"✗ IRecommendationRepository import failed: {e}")
    sys.exit(1)

print("\n✓ All imports successful!")
print("Integration code structure is valid.")
