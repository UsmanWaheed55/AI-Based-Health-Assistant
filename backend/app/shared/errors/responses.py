"""Standard error response models."""

from datetime import datetime
from typing import Any, Optional

from pydantic import BaseModel, Field

from app.shared.errors.codes import ErrorCode


class ErrorDetails(BaseModel):
    """Error response details."""

    code: ErrorCode = Field(..., description="Error code")
    message: str = Field(..., description="Error message")
    details: dict[str, Any] = Field(default_factory=dict, description="Additional details")
    request_id: str = Field(..., description="Request ID for tracking")
    timestamp: datetime = Field(default_factory=datetime.utcnow, description="Error timestamp")

    class Config:
        """Model config."""

        json_schema_extra = {
            "example": {
                "code": "VALIDATION_ERROR",
                "message": "Request validation failed",
                "details": {"field": "email", "reason": "Invalid format"},
                "request_id": "req-12345",
                "timestamp": "2024-01-15T10:30:00Z",
            }
        }


class ErrorResponse(BaseModel):
    """Standard error response wrapper."""

    error: ErrorDetails = Field(..., description="Error details")

    class Config:
        """Model config."""

        json_schema_extra = {
            "example": {
                "error": {
                    "code": "VALIDATION_ERROR",
                    "message": "Request validation failed",
                    "details": {},
                    "request_id": "req-12345",
                    "timestamp": "2024-01-15T10:30:00Z",
                }
            }
        }
