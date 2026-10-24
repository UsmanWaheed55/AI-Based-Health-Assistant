"""Custom exceptions for domain and application."""

from typing import Any, Optional

from app.shared.errors.codes import ErrorCode


class ApplicationException(Exception):
    """Base application exception."""

    def __init__(
        self,
        code: ErrorCode,
        message: str,
        details: Optional[dict[str, Any]] = None,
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


class DomainException(ApplicationException):
    """Exception for domain business rule violations."""

    pass


class ValidationException(ApplicationException):
    """Exception for validation errors."""

    def __init__(
        self,
        message: str = "Request validation failed",
        details: Optional[dict[str, Any]] = None,
    ) -> None:
        """Initialize validation exception."""
        super().__init__(
            code=ErrorCode.VALIDATION_ERROR,
            message=message,
            details=details,
        )


class NotFoundException(ApplicationException):
    """Exception for not found errors."""

    def __init__(
        self,
        message: str = "Resource not found",
        details: Optional[dict[str, Any]] = None,
    ) -> None:
        """Initialize not found exception."""
        super().__init__(
            code=ErrorCode.NOT_FOUND,
            message=message,
            details=details,
        )


class UnauthorizedException(ApplicationException):
    """Exception for authentication errors."""

    def __init__(
        self,
        message: str = "Authentication required",
        details: Optional[dict[str, Any]] = None,
    ) -> None:
        """Initialize unauthorized exception."""
        super().__init__(
            code=ErrorCode.UNAUTHORIZED,
            message=message,
            details=details,
        )


class ForbiddenException(ApplicationException):
    """Exception for authorization errors."""

    def __init__(
        self,
        message: str = "Access forbidden",
        details: Optional[dict[str, Any]] = None,
    ) -> None:
        """Initialize forbidden exception."""
        super().__init__(
            code=ErrorCode.FORBIDDEN,
            message=message,
            details=details,
        )


class ConflictException(ApplicationException):
    """Exception for resource conflicts."""

    def __init__(
        self,
        message: str = "Resource conflict",
        details: Optional[dict[str, Any]] = None,
    ) -> None:
        """Initialize conflict exception."""
        super().__init__(
            code=ErrorCode.CONFLICT,
            message=message,
            details=details,
        )


class DatabaseException(ApplicationException):
    """Exception for database errors."""

    def __init__(
        self,
        message: str = "Database error occurred",
        details: Optional[dict[str, Any]] = None,
    ) -> None:
        """Initialize database exception."""
        super().__init__(
            code=ErrorCode.DATABASE_ERROR,
            message=message,
            details=details,
        )


class ExternalServiceException(ApplicationException):
    """Exception for external service failures."""

    def __init__(
        self,
        message: str = "External service error",
        details: Optional[dict[str, Any]] = None,
    ) -> None:
        """Initialize external service exception."""
        super().__init__(
            code=ErrorCode.EXTERNAL_SERVICE_ERROR,
            message=message,
            details=details,
        )
