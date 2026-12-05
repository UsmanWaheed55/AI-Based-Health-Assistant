"""Enums for database models."""

import enum


class UserRole(str, enum.Enum):
    """User role enumeration."""

    USER = "user"
    ADMIN = "admin"
    DOCTOR = "doctor"


class Severity(str, enum.Enum):
    """Severity level enumeration."""

    LOW = "low"
    MODERATE = "moderate"
    HIGH = "high"
    CRITICAL = "critical"


class Urgency(str, enum.Enum):
    """Urgency level enumeration."""

    ROUTINE = "routine"
    URGENT = "urgent"
    EMERGENCY = "emergency"


class RecommendationType(str, enum.Enum):
    """Recommendation type enumeration."""

    SELF_CARE = "self_care"
    DOCTOR_VISIT = "doctor_visit"
    EMERGENCY = "emergency"
    LIFESTYLE = "lifestyle"
    MEDICATION = "medication"
    DIAGNOSTIC_TEST = "diagnostic_test"
