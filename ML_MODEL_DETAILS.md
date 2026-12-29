# ML Model Details Documentation

## Overview

MediNova AI Health Assistant uses a **hybrid symptom analysis system**:
1. **Rule-Based System** (Primary): Database-driven condition matching with weighted symptoms
2. **Machine Learning Enhancement** (Optional): Scikit-learn trained classifier for top-k predictions

The ML model is trained on a **small, controlled synthetic dataset** and serves as a **proof-of-concept** for educational/demonstration purposes only. It is **NOT suitable for clinical use**.

---

## Dataset Information

### Dataset Source

**Location**: `backend/ml/train_model.py` (lines 28-74)

**Type**: **SYNTHETIC DATASET** - Generated programmatically inside `train_model.py`

**❌ NO EXTERNAL CSV OR JSON FILES EXIST** - The training data is hardcoded within the training script.

### Dataset Composition

**Total Training Examples**: 17 symptom-condition pairs

#### Symptoms Vocabulary (10 symptoms)
```python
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
```

#### Conditions (5 classes)
```python
conditions = [
    "common_cold",
    "influenza",
    "migraine",
    "tension_headache",
    "acute_bronchitis",
]
```

#### Training Examples Breakdown

| Condition | Example Count | Example Symptom Combinations |
|-----------|---------------|------------------------------|
| **common_cold** | 4 | - [runny_nose, sore_throat, cough]<br>- [runny_nose, sore_throat, fatigue]<br>- [runny_nose, cough]<br>- [sore_throat, cough, fatigue] |
| **influenza** | 5 | - [fever, body_aches, fatigue]<br>- [fever, body_aches, cough]<br>- [fever, body_aches, fatigue, headache]<br>- [fever, fatigue, cough, sore_throat]<br>- [body_aches, fever, headache] |
| **migraine** | 2 | - [headache, nausea]<br>- [headache] |
| **tension_headache** | 2 | - [headache, fatigue]<br>- [headache] |
| **acute_bronchitis** | 4 | - [cough, shortness_of_breath]<br>- [cough, chest_pain, fatigue]<br>- [cough, shortness_of_breath, chest_pain]<br>- [cough, fatigue] |

**Total**: 17 labeled examples

---

## Feature Engineering

### Feature Representation

**Type**: **Binary Feature Vectors** (One-Hot Encoding for symptoms)

**Feature Dimensionality**: 10 features (one per symptom)

**Encoding Method**: `create_feature_vectors()` function (lines 76-104)

```python
# Example: User reports ["fever", "cough", "fatigue"]
# Symptom mapping: {fever: 0, cough: 1, headache: 2, fatigue: 3, ...}
# Feature vector: [1, 1, 0, 1, 0, 0, 0, 0, 0, 0]
#                  ^  ^     ^
#               fever cough fatigue
```

**Key Properties**:
- Each feature is binary: 1 = symptom present, 0 = symptom absent
- No continuous/numerical features
- No feature scaling required (already 0/1)
- Sparse representation for typical symptom sets (3-5 symptoms)

### Feature Extraction Process

```python
def create_feature_vectors(training_data, symptom_map, condition_map):
    n_symptoms = len(symptom_map)  # 10
    X = []  # Feature vectors
    y = []  # Class labels
    
    for condition, symptoms_list in training_data:
        # Initialize zero vector
        feature_vector = np.zeros(n_symptoms, dtype=int)
        
        # Set 1 for each present symptom
        for symptom in symptoms_list:
            if symptom in symptom_map:
                feature_vector[symptom_map[symptom]] = 1
        
        X.append(feature_vector)
        y.append(condition_map[condition])
    
    return np.array(X), np.array(y)
```

**Output**:
- `X`: Shape `(17, 10)` - 17 examples, 10 binary features
- `y`: Shape `(17,)` - Class labels (0-4 for 5 conditions)

---

## ML Algorithms

### Model Training Pipeline

**Location**: `backend/ml/train_model.py` → `train_and_evaluate_models()` (lines 134-191)

### Algorithms Evaluated

#### 1. Logistic Regression
```python
LogisticRegression(
    max_iter=1000,
    random_state=42,
    class_weight="balanced"  # Handle class imbalance
)
```

**Characteristics**:
- Linear classification model
- Multi-class classification (one-vs-rest)
- Balanced class weights to compensate for unequal training examples
- Fast training and inference

#### 2. Random Forest Classifier (Selected as Best Model)
```python
RandomForestClassifier(
    n_estimators=100,        # 100 decision trees
    random_state=42,
    class_weight="balanced", # Handle class imbalance
    max_depth=5             # Prevent overfitting on small dataset
)
```

**Characteristics**:
- Ensemble of 100 decision trees
- Voting mechanism for final prediction
- Balanced class weights
- Max depth limited to 5 to prevent overfitting on small dataset
- Provides probability estimates via soft voting

**Why Random Forest Was Selected**:
- **Higher Top-3 Accuracy**: Best metric for multi-class ranking
- **Handles Non-Linear Patterns**: Better captures symptom interactions
- **Robust to Noise**: Ensemble averaging reduces variance
- **Probabilistic Output**: Provides confidence scores for each condition

---

## Model Training Configuration

### Train-Test Split

```python
train_test_split(
    X, y,
    test_size=0.2,          # 80% train, 20% test
    random_state=42,        # Reproducible splits
    stratify=y              # Maintain class distribution
)
```

**Resulting Split**:
- **Training Set**: ~14 examples (80% of 17)
- **Test Set**: ~3 examples (20% of 17)

**⚠️ CRITICAL LIMITATION**: Extremely small test set (3 examples) makes evaluation metrics unreliable.

### Hyperparameters

**Random Forest** (selected model):
- `n_estimators`: 100 trees
- `max_depth`: 5 levels
- `class_weight`: "balanced"
- `random_state`: 42
- `criterion`: "gini" (default)
- `min_samples_split`: 2 (default)
- `min_samples_leaf`: 1 (default)

**Logistic Regression**:
- `max_iter`: 1000 iterations
- `class_weight`: "balanced"
- `solver`: "lbfgs" (default)
- `multi_class`: "auto" (one-vs-rest)

---

## Evaluation Metrics

### Metrics Computed

**Function**: `train_and_evaluate_models()` (lines 134-191)

#### 1. Accuracy (Standard Classification Accuracy)
```python
accuracy = accuracy_score(y_test, y_pred)
```
**Definition**: Percentage of correct predictions

**Formula**: `(True Positives + True Negatives) / Total Samples`

#### 2. Macro Precision
```python
precision, _, _, _ = precision_recall_fscore_support(
    y_test, y_pred, 
    average="macro", 
    zero_division=0
)
```
**Definition**: Average precision across all classes (unweighted)

**Formula**: `mean(precision_per_class)`

#### 3. Macro Recall
**Definition**: Average recall across all classes (unweighted)

**Formula**: `mean(recall_per_class)`

#### 4. Macro F1-Score
**Definition**: Harmonic mean of precision and recall

**Formula**: `2 * (precision * recall) / (precision + recall)`

#### 5. Top-K Accuracy (PRIMARY METRIC)
```python
def calculate_top_k_accuracy(y_true, y_pred_proba, k=3):
    top_k_preds = np.argsort(y_pred_proba, axis=1)[:, -k:]
    correct = sum(y_true[i] in top_k_preds[i] for i in range(len(y_true)))
    return correct / len(y_true)
```

**Definition**: Percentage of samples where true label appears in top-k predictions

**Use Case**: Most relevant for symptom checker (show top 3 possible conditions)

**Example**: User has influenza → Model predicts [influenza, common_cold, acute_bronchitis] → ✅ Correct (influenza in top-3)

### Model Selection Criteria

**Best Model Selection** (line 189):
```python
best_model_name = max(results.keys(), key=lambda k: results[k]["top3_accuracy"])
```

**Rationale**: Top-3 accuracy is the most clinically relevant metric because:
- Symptom checkers show multiple possible conditions (not single prediction)
- Users benefit from differential diagnosis (top 3-5 conditions)
- Reduces risk of missing correct diagnosis due to symptom overlap

---

## Model Artifacts

### Saved Files

**Output Directory**: `backend/ml/models/`

#### 1. model.joblib
**Format**: Joblib-serialized scikit-learn model

**Contents**: Trained Random Forest classifier with all 100 decision trees

**Size**: ~1-2 MB

**Loading**:
```python
import joblib
model = joblib.load("ml/models/model.joblib")
```

#### 2. feature_map.json
**Format**: JSON

**Contents**:
```json
{
  "symptoms": {
    "fever": 0,
    "cough": 1,
    "headache": 2,
    ...
  },
  "conditions": {
    "0": "common_cold",
    "1": "influenza",
    "2": "migraine",
    ...
  },
  "n_features": 10,
  "n_classes": 5
}
```

**Purpose**: Maps symptom names to feature indices and class labels to condition names

#### 3. model_metadata.json
**Format**: JSON

**Contents**:
```json
{
  "model_version": "1.0.0",
  "model_type": "random_forest",
  "metrics": {
    "accuracy": 0.xxx,
    "precision": 0.xxx,
    "recall": 0.xxx,
    "f1": 0.xxx,
    "top3_accuracy": 0.xxx
  },
  "limitations": [
    "Trained on small controlled dataset",
    "Not suitable for clinical use",
    "Educational/demonstration purposes only",
    "Limited symptom-condition coverage"
  ],
  "medical_disclaimer": "This is not a medical diagnosis. Always consult qualified healthcare professionals."
}
```

**Purpose**: Model versioning, performance metrics, and disclaimers

---

## Inference Pipeline

### ML Prediction Service

**Location**: `backend/app/application/services/ml_prediction_service.py`

**Integration Point**: `SymptomAnalysisService` (optional enhancement)

### Prediction Workflow

```python
# 1. User submits symptoms: ["fever", "cough", "fatigue"]
raw_symptoms = ["fever", "cough", "fatigue"]

# 2. Normalize symptoms (spaces to underscores, lowercase)
normalized = ["fever", "cough", "fatigue"]

# 3. Create binary feature vector
# symptom_map = {fever: 0, cough: 1, headache: 2, fatigue: 3, ...}
feature_vector = [1, 1, 0, 1, 0, 0, 0, 0, 0, 0]
#                 ^  ^     ^
#              fever cough fatigue

# 4. Model prediction (Random Forest)
probabilities = model.predict_proba([feature_vector])
# Output: [[0.05, 0.75, 0.10, 0.05, 0.05]]
#          ^     ^     ^     ^     ^
#         cold  flu  migraine tension bronchitis

# 5. Get top-k predictions (k=3)
top_k_indices = np.argsort(probabilities[0])[-3:][::-1]
# [1, 2, 0]  -> [influenza, migraine, common_cold]

# 6. Return predictions with confidence scores
predictions = [
    {"condition": "influenza", "score": 0.75},
    {"condition": "migraine", "score": 0.10},
    {"condition": "common_cold", "score": 0.05}
]
```

### Integration with Rule-Based System

**Location**: `backend/app/application/services/symptom_analysis_service.py` (lines 199-213)

```python
# STEP 1: Rule-based condition matching (PRIMARY)
ranked_conditions = self._rank_conditions(condition_matches, matched_symptoms)

# STEP 2: Optional ML enhancement
if self.ml_service and self.ml_service.is_available:
    try:
        ml_results = self.ml_service.predict_top_k(normalized_symptoms, k=3)
        ml_predictions = [...]
        ml_model_version = self.ml_service.get_model_version()
    except Exception as e:
        logger.warning(f"ML prediction failed, continuing with rule-based: {e}")
```

**Key Points**:
- ML predictions are **supplementary** (not primary)
- Rule-based system **always runs** (database-driven matching)
- ML failures do **not break** symptom checking
- Both predictions shown to user for comparison

---

## Triage Logic

### 4-Level Triage System

**Location**: `backend/app/application/services/symptom_analysis_service.py` → `_determine_triage_level()` (lines 142-178)

**Levels**:
1. **LEVEL_1_SELF_CARE**: Low severity, home management
2. **LEVEL_2_ROUTINE_DOCTOR**: Moderate severity, schedule doctor visit
3. **LEVEL_3_URGENT**: High severity, seek medical care today
4. **LEVEL_4_EMERGENCY**: Critical, call 1122 immediately

### Triage Decision Tree

```
IF emergency_detected (chest pain, breathing difficulty, etc.)
    → LEVEL 4 (EMERGENCY)

ELSE IF no conditions matched
    → LEVEL 1 (SELF_CARE)

ELSE:
    top_condition_severity = ranked_conditions[0].severity
    top_condition_confidence = ranked_conditions[0].confidence_score
    
    IF severity == "critical"
        → LEVEL 4 (EMERGENCY)
    
    ELSE IF severity == "high" OR (severity == "moderate" AND confidence >= 0.7)
        → LEVEL 3 (URGENT)
    
    ELSE IF severity == "moderate" OR (severity == "low" AND confidence >= 0.7)
        → LEVEL 2 (ROUTINE_DOCTOR)
    
    ELSE
        → LEVEL 1 (SELF_CARE)
```

**Emergency Detection** (runs BEFORE ML/rule-based matching):
- Hardcoded life-threatening symptoms: chest_pain, shortness_of_breath, loss_of_consciousness, etc.
- Database emergency rules: Condition-specific urgent alerts
- **Priority**: Safety over accuracy - false positives acceptable

### Specialist Recommendation

**Location**: `symptom_analysis_service.py` → `_get_recommended_specialist()` (lines 180-199)

**Method**: Regex pattern matching on condition name + common name

**Specialist Mapping** (13 specialties):
```python
SPECIALIST_MAPPING = {
    r"heart|cardiac|chest pain": "Cardiologist",
    r"lung|respiratory|breathing|asthma": "Pulmonologist",
    r"stomach|gastro|digestive|abdominal": "Gastroenterologist",
    r"headache|migraine|seizure|stroke": "Neurologist",
    r"skin|rash|derma|acne": "Dermatologist",
    r"ear|nose|throat|sinus": "ENT Specialist",
    r"bone|joint|muscle|arthritis": "Orthopedic Specialist",
    r"diabetes|thyroid|hormone": "Endocrinologist",
    r"kidney|renal|urin": "Nephrologist",
    r"eye|vision": "Ophthalmologist",
    r".*": "General Physician"  # Default
}
```

**Example**: Condition "influenza" → Matches `r"respiratory"` → "Pulmonologist"

---

## Confidence Scoring (Rule-Based System)

### Formula

**Location**: `symptom_analysis_service.py` → `_rank_conditions()` (lines 365-416)

```python
confidence = min(1.0,
    normalized_count * 0.4   # 40%: Absolute match count
    + avg_weight * 0.3       # 30%: Average symptom weight
    + match_ratio * 0.2      # 20%: Percentage of condition symptoms matched
    + (0.1 if has_primary else 0.0)  # 10%: Primary symptom bonus
)
```

**Components**:
1. **Normalized Count** (40% weight):
   - `normalized_count = min(1.0, num_matched / 5.0)`
   - Rewards matching multiple symptoms
   - Caps at 5 symptoms (100% score)

2. **Average Weight** (30% weight):
   - `avg_weight = sum(cs.weight for cs in matched_cs) / num_matched`
   - Quality of matches (from `condition_symptoms.weight`)
   - Higher weights = more diagnostic value

3. **Match Ratio** (20% weight):
   - `match_ratio = num_matched / total_condition_symptoms`
   - Completeness of condition coverage
   - 100% if all condition symptoms matched

4. **Primary Symptom Bonus** (10% weight):
   - +0.1 if any `condition_symptoms.is_primary == True`
   - Key symptom presence increases confidence

**Example**:
```
User symptoms: [fever, cough, fatigue]
Condition: Influenza (requires [fever, body_aches, fatigue, headache])

num_matched = 2 (fever, fatigue)
total_condition_symptoms = 4
avg_weight = (0.9 + 0.8) / 2 = 0.85
match_ratio = 2/4 = 0.5
has_primary = True (fever is primary)

confidence = min(1.0,
    min(1.0, 2/5) * 0.4     # 0.4 * 0.4 = 0.16
    + 0.85 * 0.3            # 0.255
    + 0.5 * 0.2             # 0.10
    + 0.1                   # 0.10
) = 0.615 ≈ 0.62 (62% confidence)
```

---

## Preprocessing Steps

### Input Normalization

**Function**: `SymptomAnalysisService._normalize_symptom_name()` (line 134)

```python
def _normalize_symptom_name(self, symptom: str) -> str:
    # "Chest Pain" → "chest_pain"
    return re.sub(r"\s+", "_", symptom.strip().lower())
```

**Transformations**:
1. Convert to lowercase: "Fever" → "fever"
2. Strip whitespace: " cough " → "cough"
3. Replace spaces with underscores: "sore throat" → "sore_throat"
4. Collapse multiple spaces: "chest  pain" → "chest_pain"

### Urdu/Roman Urdu Mapping

**Location**: `backend/app/application/services/urdu_symptom_mapper.py`

**Purpose**: Map Urdu and Roman Urdu symptoms to English equivalents

**Examples**:
- "bukhar" → "fever"
- "بخار" → "fever"
- "khansi" → "cough"
- "khasi" → "cough"
- "sar dard" → "headache"

**Pipeline**:
```
User Input: ["bukhar", "khansi", "thakan"]
    ↓
Urdu Mapper: ["fever", "cough", "fatigue"]
    ↓
Normalizer: ["fever", "cough", "fatigue"]
    ↓
Database Lookup: Match against symptom.name
```

---

## Medical Disclaimer

**Location**: `symptom_analysis_service.py` (lines 24-32)

```python
MEDICAL_DISCLAIMER = (
    "IMPORTANT MEDICAL DISCLAIMER: This symptom analysis is for informational purposes only "
    "and does NOT constitute medical advice, diagnosis, or treatment. It is not a substitute "
    "for professional medical evaluation. Always consult with a qualified healthcare provider "
    "or doctor for proper medical assessment, diagnosis, and treatment. If you are experiencing "
    "a medical emergency, call 1122 (Pakistan Rescue Services) immediately."
)
```

**Display**: Included in every `SymptomCheckResponse` schema

---

## Model Limitations

### Training Data Limitations
1. **Tiny Dataset**: Only 17 training examples
2. **Limited Coverage**: Only 5 conditions and 10 symptoms
3. **Synthetic Data**: Not real patient data
4. **No Validation Set**: Only train/test split (no cross-validation)
5. **Class Imbalance**: Unequal examples per condition

### Model Architecture Limitations
1. **No Deep Learning**: Simple tree-based ensemble
2. **No Sequential Modeling**: Symptoms treated independently
3. **No Demographic Features**: Age, gender, medical history ignored
4. **Binary Features Only**: No continuous features (temperature, blood pressure, etc.)
5. **No Multi-Label**: Assumes single condition (patients may have multiple)

### Deployment Limitations
1. **Not FDA/CE Approved**: Not a medical device
2. **No Clinical Validation**: Never tested on real patients
3. **No Safety Testing**: Risk assessment not performed
4. **Educational Only**: Proof-of-concept, not production-ready
5. **Requires Medical Review**: All predictions must be verified by healthcare professionals

### Accuracy Limitations
**Expected Performance** (on small test set):
- Accuracy: 60-80% (unreliable due to tiny test set)
- Top-3 Accuracy: 80-95%
- Precision/Recall: Varies by class (some conditions have 0 test examples)

**Production Deployment Requirements**:
- Minimum 1,000-10,000 real patient cases
- Clinical validation on independent test set
- Regulatory approval (FDA Class II/III or equivalent)
- Ongoing monitoring and retraining
- Integration with EHR systems

---

## Model Versioning

**Current Version**: `1.0.0` (from `model_metadata.json`)

**Versioning Strategy**:
- Major version: Breaking changes to feature schema or model type
- Minor version: Retraining with new data or hyperparameter tuning
- Patch version: Bug fixes in preprocessing or inference

**Model Update Workflow**:
1. Retrain model: `python backend/ml/train_model.py`
2. Artifacts saved to `backend/ml/models/`
3. Update `model_version` in metadata
4. Restart backend service to load new model
5. Monitor prediction quality and performance

---

## Future Enhancements

### Short-Term
1. **Expand Dataset**: Add 50-100 more symptom-condition pairs
2. **Add More Symptoms**: Increase vocabulary to 50-100 symptoms
3. **Cross-Validation**: 5-fold CV for better evaluation
4. **Hyperparameter Tuning**: Grid search for optimal parameters

### Medium-Term
1. **Deep Learning**: LSTM/Transformer for sequential symptom modeling
2. **Demographic Features**: Age, gender, BMI, medical history
3. **Multi-Label Classification**: Predict multiple co-occurring conditions
4. **Confidence Calibration**: Platt scaling or isotonic regression

### Long-Term
1. **Real Patient Data**: Partner with hospitals for IRB-approved dataset
2. **Active Learning**: Human-in-the-loop annotation and feedback
3. **Explainability**: SHAP/LIME for symptom contribution analysis
4. **Continual Learning**: Online updates as new data arrives
5. **Clinical Trials**: Prospective validation study with control group

---

## Code Locations Summary

| Component | File | Lines |
|-----------|------|-------|
| Training Pipeline | `backend/ml/train_model.py` | 1-266 |
| Dataset Generation | `backend/ml/train_model.py` | 28-74 |
| Feature Engineering | `backend/ml/train_model.py` | 76-104 |
| Model Training | `backend/ml/train_model.py` | 134-191 |
| ML Prediction Service | `backend/app/application/services/ml_prediction_service.py` | Full file |
| Symptom Analysis (Primary) | `backend/app/application/services/symptom_analysis_service.py` | Full file |
| Triage Logic | `symptom_analysis_service.py` | 142-178 |
| Confidence Scoring | `symptom_analysis_service.py` | 365-416 |
| Emergency Detection | `symptom_analysis_service.py` | 251-321 |
| Urdu Mapping | `backend/app/application/services/urdu_symptom_mapper.py` | Full file |
| Seed Data | `backend/app/infrastructure/database/seed_data.py` | Full file |

---

## Conclusion

The ML model serves as a **supplementary prediction system** alongside the primary **rule-based database matching**. It demonstrates machine learning integration but **must not be used for clinical decision-making**. All predictions require verification by qualified healthcare professionals.

**Primary Recommendation**: Use the **rule-based system** (database-driven symptom matching) as the main diagnostic logic, and treat ML predictions as **educational demonstrations** of AI integration.
