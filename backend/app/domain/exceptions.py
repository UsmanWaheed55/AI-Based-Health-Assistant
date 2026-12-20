"""Domain-specific exceptions."""

from app.shared.errors.exceptions import DomainError


class HealthCheckError(DomainError):
    """Exception for health check failures."""

    pass
