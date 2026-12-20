"""ML model training pipeline for health condition prediction.

IMPORTANT LIMITATIONS:
- This model is trained on a small, controlled dataset with limited symptom-condition mappings
- It is NOT suitable for clinical use or real medical diagnosis
- The model serves as a proof-of-concept for educational/demonstration purposes only
- Always consult qualified healthcare professionals for medical advice
"""

import json
import logging
from pathlib import Path
from typing import Any

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    precision_recall_fscore_support,
)
from sklearn.model_selection import train_test_split

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Project root and paths
BACKEND_DIR = Path(__file__).parent.parent
ML_DIR = BACKEND_DIR / "ml"
MODEL_DIR = ML_DIR / "models"
MODEL_DIR.mkdir(parents=True, exist_ok=True)


def load_training_data() -> tuple[list[str], list[str], list[tuple[str, list[str]]]]:
    """Load controlled symptom-condition mappings from seed data.

    Returns:
        Tuple of (all_symptoms, all_conditions, training_examples)
    """
    # Controlled symptom vocabulary (from seed_data.py)
    symptoms = [
        "fever",
        "cough",
        "headache",
        "fatigue",
        "sore_throat",
        "runny_nose",
        "body_aches",
        "nausea",
        "chest_pain",
        "shortness_of_breath",
    ]

    # Condition labels (from seed_data.py)
    conditions = [
        "common_cold",
        "influenza",
        "migraine",
        "tension_headache",
        "acute_bronchitis",
    ]

    # Training examples based on ConditionSymptom mappings
    training_data = [
        # Common Cold
        ("common_cold", ["runny_nose", "sore_throat", "cough"]),
        ("common_cold", ["runny_nose", "sore_throat", "fatigue"]),
        ("common_cold", ["runny_nose", "cough"]),
        ("common_cold", ["sore_throat", "cough", "fatigue"]),
        # Influenza
        ("influenza", ["fever", "body_aches", "fatigue"]),
        ("influenza", ["fever", "body_aches", "cough"]),
        ("influenza", ["fever", "body_aches", "fatigue", "headache"]),
        ("influenza", ["fever", "fatigue", "cough", "sore_throat"]),
        ("influenza", ["body_aches", "fever", "headache"]),
        # Migraine
        ("migraine", ["headache", "nausea"]),
        ("migraine", ["headache"]),
        # Tension Headache
        ("tension_headache", ["headache", "fatigue"]),
        ("tension_headache", ["headache"]),
        # Acute Bronchitis
        ("acute_bronchitis", ["cough", "shortness_of_breath"]),
        ("acute_bronchitis", ["cough", "chest_pain", "fatigue"]),
        ("acute_bronchitis", ["cough", "shortness_of_breath", "chest_pain"]),
        ("acute_bronchitis", ["cough", "fatigue"]),
    ]

    logger.info(f"Loaded {len(symptoms)} symptoms, {len(conditions)} conditions")
    logger.info(f"Generated {len(training_data)} training examples")

    return symptoms, conditions, training_data


def create_feature_vectors(
    training_data: list[tuple[str, list[str]]],
    symptom_map: dict[str, int],
    condition_map: dict[str, int],
) -> tuple[np.ndarray, np.ndarray]:
    """Convert symptom-condition pairs to binary feature vectors.

    Args:
        training_data: List of (condition, symptoms) tuples
        symptom_map: Mapping of symptom names to feature indices
        condition_map: Mapping of condition names to class labels

    Returns:
        Tuple of (X, y) arrays
    """
    n_symptoms = len(symptom_map)
    X = []
    y = []

    for condition, symptoms_list in training_data:
        # Create binary feature vector
        feature_vector = np.zeros(n_symptoms, dtype=int)
        for symptom in symptoms_list:
            if symptom in symptom_map:
                feature_vector[symptom_map[symptom]] = 1

        X.append(feature_vector)
        y.append(condition_map[condition])

    return np.array(X), np.array(y)


def calculate_top_k_accuracy(y_true: np.ndarray, y_pred_proba: np.ndarray, k: int = 3) -> float:
    """Calculate top-k accuracy.

    Args:
        y_true: True class labels
        y_pred_proba: Predicted probabilities for each class
        k: Number of top predictions to consider

    Returns:
        Top-k accuracy score
    """
    top_k_preds = np.argsort(y_pred_proba, axis=1)[:, -k:]
    correct = sum(y_true[i] in top_k_preds[i] for i in range(len(y_true)))
    return correct / len(y_true)


def train_and_evaluate_models(
    X_train: np.ndarray,
    X_test: np.ndarray,
    y_train: np.ndarray,
    y_test: np.ndarray,
    condition_names: list[str],
) -> dict[str, Any]:
    """Train and compare multiple models.

    Args:
        X_train: Training features
        X_test: Test features
        y_train: Training labels
        y_test: Test labels
        condition_names: List of condition names for reporting

    Returns:
        Dictionary with best model and metrics
    """
    models = {
        "logistic_regression": LogisticRegression(
            max_iter=1000, random_state=42, class_weight="balanced"
        ),
        "random_forest": RandomForestClassifier(
            n_estimators=100, random_state=42, class_weight="balanced", max_depth=5
        ),
    }

    results = {}

    for name, model in models.items():
        logger.info(f"\nTraining {name}...")
        model.fit(X_train, y_train)

        # Predictions
        y_pred = model.predict(X_test)
        y_pred_proba = model.predict_proba(X_test)

        # Metrics
        accuracy = accuracy_score(y_test, y_pred)
        precision, recall, f1, _ = precision_recall_fscore_support(
            y_test, y_pred, average="macro", zero_division=0
        )
        top3_acc = calculate_top_k_accuracy(y_test, y_pred_proba, k=3)

        results[name] = {
            "model": model,
            "accuracy": accuracy,
            "precision": precision,
            "recall": recall,
            "f1": f1,
            "top3_accuracy": top3_acc,
        }

        logger.info(f"  Accuracy: {accuracy:.3f}")
        logger.info(f"  Macro Precision: {precision:.3f}")
        logger.info(f"  Macro Recall: {recall:.3f}")
        logger.info(f"  Macro F1: {f1:.3f}")
        logger.info(f"  Top-3 Accuracy: {top3_acc:.3f}")

        # Detailed classification report
        logger.info(f"\nClassification Report for {name}:")
        logger.info(
            "\n"
            + classification_report(y_test, y_pred, target_names=condition_names, zero_division=0)
        )

    # Select best model based on top-3 accuracy (most relevant for our use case)
    best_model_name = max(results.keys(), key=lambda k: results[k]["top3_accuracy"])
    logger.info(f"\nBest model: {best_model_name}")

    return {
        "best_model_name": best_model_name,
        "best_model": results[best_model_name]["model"],
        "metrics": {k: v for k, v in results[best_model_name].items() if k != "model"},
        "all_results": results,
    }


def save_artifacts(
    model: Any,
    symptom_map: dict[str, int],
    condition_map: dict[str, int],
    metrics: dict[str, float],
    model_name: str,
) -> None:
    """Save model artifacts and metadata.

    Args:
        model: Trained model
        symptom_map: Feature mapping
        condition_map: Class label mapping
        metrics: Model performance metrics
        model_name: Name of the model type
    """
    # Save model
    model_path = MODEL_DIR / "model.joblib"
    joblib.dump(model, model_path)
    logger.info(f"Model saved to {model_path}")

    # Save feature map
    feature_map = {
        "symptoms": symptom_map,
        "conditions": {v: k for k, v in condition_map.items()},  # Reverse for inference
        "n_features": len(symptom_map),
        "n_classes": len(condition_map),
    }
    feature_map_path = MODEL_DIR / "feature_map.json"
    with open(feature_map_path, "w") as f:
        json.dump(feature_map, f, indent=2)
    logger.info(f"Feature map saved to {feature_map_path}")

    # Save model metadata
    metadata = {
        "model_version": "1.0.0",
        "model_type": model_name,
        "metrics": metrics,
        "limitations": [
            "Trained on small controlled dataset",
            "Not suitable for clinical use",
            "Educational/demonstration purposes only",
            "Limited symptom-condition coverage",
        ],
        "medical_disclaimer": "This is not a medical diagnosis. Always consult qualified healthcare professionals.",
    }
    metadata_path = MODEL_DIR / "model_metadata.json"
    with open(metadata_path, "w") as f:
        json.dump(metadata, f, indent=2)
    logger.info(f"Metadata saved to {metadata_path}")


def main() -> None:
    """Main training pipeline."""
    logger.info("=" * 60)
    logger.info("ML Model Training Pipeline")
    logger.info("=" * 60)

    # Load data
    symptoms, conditions, training_data = load_training_data()

    # Create mappings
    symptom_map = {symptom: idx for idx, symptom in enumerate(symptoms)}
    condition_map = {condition: idx for idx, condition in enumerate(conditions)}

    # Create feature vectors
    X, y = create_feature_vectors(training_data, symptom_map, condition_map)

    logger.info(f"\nDataset shape: X={X.shape}, y={y.shape}")

    # Split data (80/20 split)
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    logger.info(f"Training set: {X_train.shape[0]} samples")
    logger.info(f"Test set: {X_test.shape[0]} samples")

    # Train and evaluate models
    results = train_and_evaluate_models(X_train, X_test, y_train, y_test, conditions)

    # Save artifacts
    save_artifacts(
        results["best_model"],
        symptom_map,
        condition_map,
        results["metrics"],
        results["best_model_name"],
    )

    logger.info("\n" + "=" * 60)
    logger.info("Training complete!")
    logger.info("=" * 60)


if __name__ == "__main__":
    main()
