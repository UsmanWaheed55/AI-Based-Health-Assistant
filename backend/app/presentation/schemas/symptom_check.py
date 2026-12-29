"""Symptom check request/response schemas."""

from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, Field, field_validator


class SymptomCheckRequest(BaseModel):
    """Request schema for symptom check."""

    symptoms: list[str] = Field(
        ...,
        min_length=1,
        max_length=20,
        description="List of reported symptoms",
    )
    duration_days: int | None = Field(
        None,
        ge=0,
        le=365,
        description="How many days symptoms have been present",
    )
    severity: Literal["mild", "moderate", "severe"] | None = Field(
        None,
        description="Overall severity assessment by user",
    )
    age_group: Literal["child", "adult", "senior"] | None = Field(
        None,
        description="Age group for context (optional)",
    )

    @field_validator("symptoms")
    @classmethod
    def validate_symptoms_not_empty(cls, v: list[str]) -> list[str]:
        """Validate that symptoms list is not empty and items are non-empty strings."""
        if not v:
            raise ValueError("At least one symptom must be provided")

        cleaned = [s.strip() for s in v if s and s.strip()]
        if not cleaned:
            raise ValueError("All symptoms cannot be empty strings")

        return cleaned


class ConditionMatch(BaseModel):
    """Matched condition with confidence score."""

    condition_id: UUID = Field(..., description="Condition UUID")
    condition_name: str = Field(..., description="Condition name")
    common_name: str | None = Field(None, description="Common/layman name")
    confidence_score: float = Field(..., ge=0.0, le=1.0, description="Match confidence")
    severity: str = Field(..., description="Condition severity")
    matched_symptoms: list[str] = Field(..., description="Symptoms that matched")
    recommended_specialist: str | None = Field(None, description="Recommended medical specialist")


class EmergencyAlert(BaseModel):
    """Emergency rule alert."""

    rule_name: str = Field(..., description="Emergency rule name")
    urgency: str = Field(..., description="Urgency level")
    warning: str = Field(..., description="Warning message")
    action_required: str = Field(..., description="Required immediate action")


class RecommendationItem(BaseModel):
    """Individual recommendation item."""

    id: UUID = Field(..., description="Recommendation UUID")
    recommendation_type: str = Field(..., description="Type of recommendation")
    title: str = Field(..., description="Recommendation title")
    content: str = Field(..., description="Recommendation content/description")
    is_approved: bool = Field(..., description="Whether approved by medical professional")


class ConditionRecommendations(BaseModel):
    """Recommendations for a specific condition."""

    condition_id: UUID = Field(..., description="Condition UUID")
    condition_name: str = Field(..., description="Condition name")
    recommendations: list[RecommendationItem] = Field(..., description="List of recommendations")


class RecommendationSummary(BaseModel):
    """Summary of recommendations for a condition."""

    condition_id: UUID = Field(..., description="Condition UUID")
    condition_name: str = Field(..., description="Condition name")
    self_care_count: int = Field(0, description="Number of self-care recommendations")
    doctor_visit_count: int = Field(0, description="Number of doctor visit recommendations")
    emergency_count: int = Field(0, description="Number of emergency recommendations")
    has_recommendations: bool = Field(..., description="Whether recommendations are available")


class SymptomCheckResponse(BaseModel):
    """Response schema for symptom check."""

    id: UUID = Field(..., description="Symptom check ID")
    user_id: UUID = Field(..., description="User ID")
    reported_symptoms: list[str] = Field(..., description="Symptoms reported")
    is_emergency: bool = Field(..., description="Whether emergency detected")
    triage_level: int = Field(1, ge=1, le=4, description="Triage level (1-4)")
    triage_label: str = Field("LEVEL_1_SELF_CARE", description="Triage level label")
    emergency_alert: EmergencyAlert | None = Field(
        None,
        description="Emergency alert if applicable",
    )
    possible_conditions: list[ConditionMatch] = Field(
        default_factory=list,
        description="Ranked possible conditions",
    )
    ml_predictions: list[ConditionMatch] | None = Field(
        default=None,
        description="ML-based predictions (optional enhancement)",
    )
    ml_model_version: str | None = Field(
        default=None,
        description="ML model version if used",
    )
    recommendations_summary: RecommendationSummary | None = Field(
        default=None,
        description="Summary of available recommendations for top condition",
    )
    recommendations: list[ConditionRecommendations] = Field(
        default_factory=list,
        description="Detailed recommendations for matched conditions",
    )
    medical_disclaimer: str = Field(
        ...,
        description="Medical disclaimer",
    )
    created_at: datetime = Field(..., description="Check timestamp")

    class Config:
        """Pydantic config."""

        from_attributes = True


class SymptomCheckDetailResponse(SymptomCheckResponse):
    """Detailed symptom check response with session data."""

    session_data: str | None = Field(None, description="Session metadata")
