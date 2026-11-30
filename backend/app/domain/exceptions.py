"""Domain-specific exceptions."""

from app.shared.errors.exceptions import DomainException


class HealthCheckException(DomainException):
    """Exception for health check failures."""

    pass
