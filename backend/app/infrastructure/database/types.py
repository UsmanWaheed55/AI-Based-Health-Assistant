"""SQLite-compatible custom types for SQLAlchemy."""

import json
import uuid
from typing import Any

from sqlalchemy import String, TypeDecorator
from sqlalchemy.dialects.postgresql import ARRAY as PG_ARRAY
from sqlalchemy.dialects.postgresql import UUID as PG_UUID


class GUID(TypeDecorator):
    """Platform-independent GUID type.

    Uses PostgreSQL's UUID type when available, otherwise uses
    CHAR(36) storing UUIDs as strings.
    """

    impl = String(36)
    cache_ok = True

    def load_dialect_impl(self, dialect: Any) -> Any:
        """Load dialect-specific implementation."""
        if dialect.name == "postgresql":
            return dialect.type_descriptor(PG_UUID())
        else:
            return dialect.type_descriptor(String(36))

    def process_bind_param(self, value: Any, dialect: Any) -> str | None:
        """Convert UUID to string for storage."""
        if value is None:
            return None
        if isinstance(value, uuid.UUID):
            return str(value)
        return str(uuid.UUID(value))

    def process_result_value(self, value: Any, dialect: Any) -> uuid.UUID | None:
        """Convert string back to UUID."""
        if value is None:
            return None
        if isinstance(value, uuid.UUID):
            return value
        return uuid.UUID(value)


class StringArray(TypeDecorator):
    """Platform-independent string array type.

    Uses PostgreSQL's ARRAY type when available, otherwise uses
    JSON for SQLite.
    """

    impl = String
    cache_ok = True

    def load_dialect_impl(self, dialect: Any) -> Any:
        """Load dialect-specific implementation."""
        if dialect.name == "postgresql":
            return dialect.type_descriptor(PG_ARRAY(String))
        else:
            return dialect.type_descriptor(String)

    def process_bind_param(self, value: list[str] | None, dialect: Any) -> str | list[str] | None:
        """Convert list to JSON string for SQLite."""
        if value is None:
            return None
        if dialect.name == "postgresql":
            return value
        return json.dumps(value)

    def process_result_value(self, value: str | list[str] | None, dialect: Any) -> list[str] | None:
        """Convert JSON string back to list for SQLite."""
        if value is None:
            return None
        if dialect.name == "postgresql":
            # PostgreSQL returns list[str] directly
            if isinstance(value, list):
                return value
            # Shouldn't happen, but handle gracefully
            return None
        # SQLite stores as JSON string
        if isinstance(value, list):
            return value
        if isinstance(value, str):
            parsed = json.loads(value)
            # Ensure we return list[str] or None
            if isinstance(parsed, list):
                return parsed
            return None
        return None
