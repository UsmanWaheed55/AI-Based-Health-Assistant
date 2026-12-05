"""Domain-specific exceptions."""

from app.shared.errors.exceptions import DomainError


class HealthCheckException(DomainError):
    """Exception for health check failures."""

    pass
