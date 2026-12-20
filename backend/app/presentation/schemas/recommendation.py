"""Recommendation request/response schemas."""

from uuid import UUID

from pydantic import BaseModel, Field


class RecommendationItem(BaseModel):
    """Individual recommendation item."""

    id: UUID = Field(..., description="Recommendation ID")
    type: str = Field(..., description="Recommendation type")
    title: str = Field(..., description="Recommendation title")
    content: str = Field(..., description="Recommendation content")
    priority: int = Field(..., description="Display priority (1=highest)")
    is_approved: bool = Field(..., description="Medical professional approval status")

    class Config:
        """Pydantic config."""

        from_attributes = True


class ConditionInfo(BaseModel):
    """Condition information."""

    id: UUID = Field(..., description="Condition ID")
    name: str = Field(..., description="Condition name")
    common_name: str | None = Field(None, description="Common/layman name")
    severity: str | None = Field(None, description="Severity level")


class RecommendationsResponse(BaseModel):
    """Response schema for recommendations."""

    condition: ConditionInfo | None = Field(None, description="Condition information")
    severity: str | None = Field(default=None, description="Severity level queried")
    recommendations: list[RecommendationItem] = Field(
        default_factory=list,
        description="List of recommendations",
    )
    self_care: list[RecommendationItem] = Field(
        default_factory=list,
        description="Self-care recommendations",
    )
    when_to_see_doctor: list[RecommendationItem] = Field(
        default_factory=list,
        description="Doctor visit guidance",
    )
    emergency_guidance: list[RecommendationItem] = Field(
        default_factory=list,
        description="Emergency red-flag instructions",
    )
    medical_disclaimer: str = Field(
        ...,
        description="Medical disclaimer",
    )
    has_recommendations: bool = Field(
        ...,
        description="Whether any recommendations were found",
    )


class SeverityBasedResponse(BaseModel):
    """Response for severity-based recommendations."""

    severity: str | None = Field(None, description="Severity level")
    general_guidance: str = Field(..., description="General severity-based guidance")
    recommendations: list[RecommendationItem] = Field(
        default_factory=list,
        description="Recommendations for this severity level",
    )
    medical_disclaimer: str = Field(..., description="Medical disclaimer")
