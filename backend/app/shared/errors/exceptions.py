"""Custom exceptions for domain and application."""

from typing import Any

from app.shared.errors.codes import ErrorCode


class ApplicationError(Exception):
    """Base application exception."""

    def __init__(
        self,
        code: ErrorCode,
        message: str,
        details: dict[str, Any] | None = None,
    ) -> None:
        """Initialize application exception.

        Args:
            code: Error code
            message: Error message
            details: Additional error details
        """
        self.code = code
        self.message = message
        self.details = details or {}
        super().__init__(self.message)


class DomainError(ApplicationError):
    """Exception for domain business rule violations."""

    pass


class RequestValidationError(ApplicationError):
    """Exception for validation errors."""

    def __init__(
        self,
        message: str = "Request validation failed",
        details: dict[str, Any] | None = None,
    ) -> None:
        """Initialize validation exception."""
        super().__init__(
            code=ErrorCode.VALIDATION_ERROR,
            message=message,
            details=details,
        )


class NotFoundError(ApplicationError):
    """Exception for not found errors."""

    def __init__(
        self,
        message: str = "Resource not found",
        details: dict[str, Any] | None = None,
    ) -> None:
        """Initialize not found exception."""
        super().__init__(
            code=ErrorCode.NOT_FOUND,
            message=message,
            details=details,
        )


class UnauthorizedError(ApplicationError):
    """Exception for authentication errors."""

    def __init__(
        self,
        message: str = "Authentication required",
        details: dict[str, Any] | None = None,
    ) -> None:
        """Initialize unauthorized exception."""
        super().__init__(
            code=ErrorCode.UNAUTHORIZED,
            message=message,
            details=details,
        )


class ForbiddenError(ApplicationError):
    """Exception for authorization errors."""

    def __init__(
        self,
        message: str = "Access forbidden",
        details: dict[str, Any] | None = None,
    ) -> None:
        """Initialize forbidden exception."""
        super().__init__(
            code=ErrorCode.FORBIDDEN,
            message=message,
            details=details,
        )


class ConflictError(ApplicationError):
    """Exception for resource conflicts."""

    def __init__(
        self,
        message: str = "Resource conflict",
        details: dict[str, Any] | None = None,
    ) -> None:
        """Initialize conflict exception."""
        super().__init__(
            code=ErrorCode.CONFLICT,
            message=message,
            details=details,
        )


class DatabaseError(ApplicationError):
    """Exception for database errors."""

    def __init__(
        self,
        message: str = "Database error occurred",
        details: dict[str, Any] | None = None,
    ) -> None:
        """Initialize database exception."""
        super().__init__(
            code=ErrorCode.DATABASE_ERROR,
            message=message,
            details=details,
        )


class ExternalServiceError(ApplicationError):
    """Exception for external service failures."""

    def __init__(
        self,
        message: str = "External service error",
        details: dict[str, Any] | None = None,
    ) -> None:
        """Initialize external service exception."""
        super().__init__(
            code=ErrorCode.EXTERNAL_SERVICE_ERROR,
            message=message,
            details=details,
        )
