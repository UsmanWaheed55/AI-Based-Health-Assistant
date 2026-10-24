"""Result wrapper for use case responses."""

from dataclasses import dataclass
from typing import Any, Generic, TypeVar

T = TypeVar("T")


@dataclass
class Result(Generic[T]):
    """Result wrapper for use case responses.

    Attributes:
        success: Whether the operation was successful
        value: The result value if successful
        error: The error message if failed
    """

    success: bool
    value: T | None = None
    error: str | None = None

    @staticmethod
    def ok(value: T) -> "Result[T]":
        """Create a successful result.

        Args:
            value: Result value

        Returns:
            Successful Result
        """
        return Result(success=True, value=value)

    @staticmethod
    def fail(error: str) -> "Result[Any]":
        """Create a failed result.

        Args:
            error: Error message

        Returns:
            Failed Result
        """
        return Result(success=False, error=error)
