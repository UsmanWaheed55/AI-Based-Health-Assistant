"""Seed data for health assistant database.

This module contains initial data for symptoms, conditions, and recommendations.
Data is structured to support idempotent seeding (can run multiple times without duplicates).
"""

from dataclasses import dataclass

from app.infrastructure.database.models.enums import (
    RecommendationType,
    Severity,
    Urgency,
)


@dataclass
class SymptomData:
    """Seed data for a symptom."""

    key: str  # Stable unique identifier (used as name in DB)
    description: str
    common_name: str | None = None


@dataclass
class ConditionData:
    """Seed data for a condition."""

    key: str  # Stable unique identifier (used as name in DB)
    description: str
    severity: Severity
    icd_code: str | None = None
    common_name: str | None = None


@dataclass
class ConditionSymptomData:
    """Seed data for condition-symptom mapping."""

    symptom_key: str
    condition_key: str
    weight: float = 1.0  # 0.0 to 1.0
    is_primary: bool = False


@dataclass
class EmergencyRuleData:
    """Seed data for emergency rule."""

    condition_key: str
    rule_name: str
    description: str
    urgency: Urgency
    action_required: str


@dataclass
class RecommendationData:
    """Seed data for recommendation."""

    condition_key: str
    recommendation_type: RecommendationType
    title: str
    content: str
    is_approved: bool = False


# Seed Symptoms
SEED_SYMPTOMS = [
    SymptomData(
        key="fever",
        description="Elevated body temperature above 100.4°F (38°C)",
        common_name="High temperature",
    ),
    SymptomData(
        key="cough",
        description="Sudden expulsion of air from the lungs",
        common_name="Persistent cough",
    ),
    SymptomData(
        key="headache",
        description="Pain or discomfort in the head or face area",
        common_name="Head pain",
    ),
    SymptomData(
        key="fatigue",
        description="Extreme tiredness or lack of energy",
        common_name="Tiredness",
    ),
    SymptomData(
        key="sore_throat",
        description="Pain, scratchiness, or irritation of the throat",
        common_name="Throat pain",
    ),
    SymptomData(
        key="runny_nose",
        description="Excess nasal drainage",
        common_name="Nasal congestion",
    ),
    SymptomData(
        key="body_aches",
        description="Muscle pain throughout the body",
        common_name="Muscle aches",
    ),
    SymptomData(
        key="nausea",
        description="Feeling of sickness with an inclination to vomit",
        common_name="Upset stomach",
    ),
    SymptomData(
        key="chest_pain",
        description="Discomfort or pain in the chest area",
        common_name="Chest discomfort",
    ),
    SymptomData(
        key="shortness_of_breath",
        description="Difficulty breathing or feeling breathless",
        common_name="Breathing difficulty",
    ),
]

# Seed Conditions
SEED_CONDITIONS = [
    ConditionData(
        key="common_cold",
        description="Viral infection of the upper respiratory tract",
        severity=Severity.LOW,
        icd_code="J00",
        common_name="Cold",
    ),
    ConditionData(
        key="influenza",
        description="Viral infection affecting the respiratory system",
        severity=Severity.MODERATE,
        icd_code="J11",
        common_name="Flu",
    ),
    ConditionData(
        key="migraine",
        description="Severe recurring headache with possible visual disturbances",
        severity=Severity.MODERATE,
        icd_code="G43",
        common_name="Severe headache",
    ),
    ConditionData(
        key="tension_headache",
        description="Common headache caused by muscle tension",
        severity=Severity.LOW,
        icd_code="G44.2",
        common_name="Stress headache",
    ),
    ConditionData(
        key="acute_bronchitis",
        description="Inflammation of the bronchial tubes",
        severity=Severity.MODERATE,
        icd_code="J20",
        common_name="Chest cold",
    ),
]

# Seed Condition-Symptom Mappings
SEED_CONDITION_SYMPTOMS = [
    # Common Cold
    ConditionSymptomData("runny_nose", "common_cold", weight=0.9, is_primary=True),
    ConditionSymptomData("sore_throat", "common_cold", weight=0.7),
    ConditionSymptomData("cough", "common_cold", weight=0.6),
    ConditionSymptomData("fatigue", "common_cold", weight=0.4),
    # Influenza
    ConditionSymptomData("fever", "influenza", weight=0.9, is_primary=True),
    ConditionSymptomData("body_aches", "influenza", weight=0.8, is_primary=True),
    ConditionSymptomData("fatigue", "influenza", weight=0.8),
    ConditionSymptomData("cough", "influenza", weight=0.7),
    ConditionSymptomData("headache", "influenza", weight=0.6),
    ConditionSymptomData("sore_throat", "influenza", weight=0.5),
    # Migraine
    ConditionSymptomData("headache", "migraine", weight=1.0, is_primary=True),
    ConditionSymptomData("nausea", "migraine", weight=0.6),
    # Tension Headache
    ConditionSymptomData("headache", "tension_headache", weight=1.0, is_primary=True),
    ConditionSymptomData("fatigue", "tension_headache", weight=0.4),
    # Acute Bronchitis
    ConditionSymptomData("cough", "acute_bronchitis", weight=0.9, is_primary=True),
    ConditionSymptomData("chest_pain", "acute_bronchitis", weight=0.6),
    ConditionSymptomData("fatigue", "acute_bronchitis", weight=0.5),
    ConditionSymptomData("shortness_of_breath", "acute_bronchitis", weight=0.7),
]

# Seed Emergency Rules
SEED_EMERGENCY_RULES = [
    EmergencyRuleData(
        condition_key="acute_bronchitis",
        rule_name="Severe Chest Pain Alert",
        description="Severe or persistent chest pain may indicate serious complications requiring immediate medical attention",
        urgency=Urgency.EMERGENCY,
        action_required="Seek immediate emergency medical attention. Call emergency services if pain is severe or worsening.",
    ),
    EmergencyRuleData(
        condition_key="acute_bronchitis",
        rule_name="Severe Breathing Difficulty",
        description="Severe difficulty breathing, inability to catch breath, or bluish lips/fingernails",
        urgency=Urgency.EMERGENCY,
        action_required="Call emergency services immediately. This requires urgent medical care.",
    ),
]

# Seed Recommendations
DISCLAIMER = (
    "IMPORTANT: This recommendation is preliminary and for informational purposes only. "
    "It does not constitute medical advice, diagnosis, or treatment. "
    "Always consult with a qualified healthcare professional or doctor for proper medical evaluation."
)

SEED_RECOMMENDATIONS = [
    RecommendationData(
        condition_key="common_cold",
        recommendation_type=RecommendationType.SELF_CARE,
        title="Rest and Hydration",
        content=f"Get adequate rest and drink plenty of fluids. {DISCLAIMER}",
        is_approved=False,
    ),
    RecommendationData(
        condition_key="common_cold",
        recommendation_type=RecommendationType.DOCTOR_VISIT,
        title="Monitor Symptoms",
        content=f"If symptoms persist beyond 10 days or worsen, consult a healthcare provider or doctor. {DISCLAIMER}",
        is_approved=False,
    ),
    RecommendationData(
        condition_key="influenza",
        recommendation_type=RecommendationType.DOCTOR_VISIT,
        title="Consult Healthcare Provider",
        content=f"Schedule an appointment with your doctor for proper diagnosis and treatment options. {DISCLAIMER}",
        is_approved=False,
    ),
    RecommendationData(
        condition_key="influenza",
        recommendation_type=RecommendationType.SELF_CARE,
        title="Rest and Recovery",
        content=f"Stay home, rest, and avoid contact with others to prevent spread. Consult a medical professional if symptoms worsen. {DISCLAIMER}",
        is_approved=False,
    ),
    RecommendationData(
        condition_key="migraine",
        recommendation_type=RecommendationType.DOCTOR_VISIT,
        title="Medical Evaluation Recommended",
        content=f"Consult a healthcare provider or doctor for proper diagnosis and treatment plan. {DISCLAIMER}",
        is_approved=False,
    ),
    RecommendationData(
        condition_key="tension_headache",
        recommendation_type=RecommendationType.LIFESTYLE,
        title="Stress Management",
        content=f"Consider stress reduction techniques and adequate sleep. Consult a healthcare provider if headaches persist. {DISCLAIMER}",
        is_approved=False,
    ),
    RecommendationData(
        condition_key="acute_bronchitis",
        recommendation_type=RecommendationType.DOCTOR_VISIT,
        title="Medical Consultation Required",
        content=f"Schedule appointment with healthcare provider or doctor for proper evaluation. {DISCLAIMER}",
        is_approved=False,
    ),
    RecommendationData(
        condition_key="acute_bronchitis",
        recommendation_type=RecommendationType.EMERGENCY,
        title="Emergency Signs",
        content=f"Seek emergency care if experiencing severe chest pain, difficulty breathing, or high fever. Contact a medical professional immediately. {DISCLAIMER}",
        is_approved=False,
    ),
]
