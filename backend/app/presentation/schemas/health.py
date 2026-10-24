"""Health check response schemas."""

from typing import Literal, Optional

from pydantic import BaseModel, Field


class DependencyHealth(BaseModel):
    """Individual dependency health status."""

    status: Literal["healthy", "unavailable"] = Field(..., description="Health status")


class HealthResponse(BaseModel):
    """Health check response."""

    status: Literal["ok", "degraded"] = Field(..., description="Overall status")
    service: str = Field(..., description="Service name")
    environment: str = Field(..., description="Environment name")
    dependencies: Optional[dict[str, DependencyHealth]] = Field(
        None,
        description="Dependency health status",
    )

    class Config:
        """Model config."""

        json_schema_extra = {
            "example": {
                "status": "ok",
                "service": "ai-health-assistant-api",
                "environment": "development",
                "dependencies": {
                    "database": {"status": "healthy"},
                    "redis": {"status": "healthy"},
                },
            }
        }
