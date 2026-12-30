"""Admin dashboard schemas."""

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, EmailStr


class UserStatsSchema(BaseModel):
    """User statistics for admin dashboard."""

    id: UUID
    email: EmailStr
    full_name: str
    role: str
    is_active: bool
    is_verified: bool
    created_at: datetime
    total_checks: int

    model_config = ConfigDict(from_attributes=True)


class RecentCheckSchema(BaseModel):
    """Recent symptom check for admin dashboard."""

    id: UUID
    user_email: EmailStr
    user_name: str
    reported_symptoms: list[str]
    top_condition: str | None
    confidence_score: float | None
    is_emergency: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class DashboardStatsSchema(BaseModel):
    """Dashboard statistics summary."""

    total_users: int
    total_checks: int
    total_emergency_alerts: int
    checks_last_24h: int
    new_users_last_7d: int
    active_users_last_30d: int


class AdminDashboardResponse(BaseModel):
    """Complete admin dashboard response."""

    stats: DashboardStatsSchema
    recent_users: list[UserStatsSchema]
    recent_checks: list[RecentCheckSchema]
