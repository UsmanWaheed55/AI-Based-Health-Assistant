# ML Training Pipeline

## Overview

This directory contains the machine learning training pipeline for health condition prediction. The model is trained on controlled symptom-condition mappings for educational and demonstration purposes.

## Important Limitations

⚠️ **NOT FOR CLINICAL USE**

- Trained on a small, controlled dataset with limited symptom-condition mappings
- Not validated against real medical data
- Not suitable for clinical decision-making or real medical diagnosis
- Serves as a proof-of-concept for educational/demonstration purposes only
- Always consult qualified healthcare professionals for medical advice

## Training the Model

### Prerequisites

Ensure you have the required dependencies installed:

```bash
cd backend
pip install scikit-learn joblib numpy pandas
```

### Run Training

```bash
cd backend/ml
python train_model.py
```

This will:
1. Load controlled symptom-condition mappings
2. Create binary feature vectors
3. Train and compare Logistic Regression and Random Forest models
4. Evaluate with accuracy, precision, recall, F1, and top-3 accuracy
5. Save the best model and artifacts to `ml/models/`

### Output Artifacts

After training, the following files are generated in `ml/models/`:

- **`model.joblib`**: Trained model (scikit-learn format)
- **`feature_map.json`**: Symptom-to-feature index mapping and condition labels
- **`model_metadata.json`**: Model version, metrics, and limitations

## Model Details

### Training Data

The model is trained on symptom-condition mappings from the seed data:

- **Symptoms**: fever, cough, headache, fatigue, sore_throat, runny_nose, body_aches, nausea, chest_pain, shortness_of_breath
- **Conditions**: common_cold, influenza, migraine, tension_headache, acute_bronchitis
- **Training Examples**: ~17 controlled examples

### Models Compared

1. **Logistic Regression** (baseline)
   - Simple linear model
   - Fast training and inference
   - Good interpretability

2. **Random Forest** (ensemble)
   - 100 trees, max depth 5
   - Handles non-linear patterns
   - Better generalization

### Evaluation Metrics

- **Accuracy**: Overall prediction correctness
- **Macro Precision/Recall/F1**: Class-balanced metrics
- **Top-3 Accuracy**: Whether true condition is in top 3 predictions (most relevant for multi-class ranking)

## Using the Model

The trained model is loaded by `MLPredictionService` in the application layer:

```python
from app.application.services.ml_prediction_service import MLPredictionService

service = MLPredictionService()
if service.initialize():
    results = service.predict_top_k(["fever", "cough", "fatigue"], k=3)
    for result in results:
        print(f"{result.rank}. {result.condition_name}: {result.score:.2%}")
```

## Dataset Limitations

This model is intentionally limited to demonstrate the ML pipeline:

- Small dataset (~17 examples)
- Simplified symptom vocabulary (10 symptoms)
- Limited condition coverage (5 conditions)
- No demographic, temporal, or severity features
- No validation against real medical records

**For production use**, a robust model would require:
- Large, diverse clinical datasets
- Extensive symptom vocabulary
- Demographic and temporal features
- Validation by medical professionals
- Regulatory compliance (FDA, CE marking, etc.)
- Continuous monitoring and retraining

## References

- Seed data: `backend/app/infrastructure/database/seed_data.py`
- Model loader: `backend/app/infrastructure/ml/model_loader.py`
- Prediction service: `backend/app/application/services/ml_prediction_service.py`
