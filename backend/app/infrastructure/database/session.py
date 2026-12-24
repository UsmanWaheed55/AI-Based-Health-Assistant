"""Database session management."""

from collections.abc import AsyncGenerator
from typing import Any

from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from app.infrastructure.config.settings import get_settings
from app.infrastructure.database.models.base import Base

# Global session factory
_session_factory: Any | None = None


async def init_database() -> None:
    """Initialize database engine and session factory."""
    global _session_factory

    settings = get_settings()

    engine_kwargs: dict[str, Any] = {"echo": settings.database_echo}
    if not settings.database_url.startswith("sqlite"):
        engine_kwargs.update(
            {
                "pool_size": settings.database_pool_size,
                "max_overflow": settings.database_max_overflow,
                "pool_timeout": settings.database_pool_timeout,
                "pool_recycle": settings.database_pool_recycle,
            }
        )

    engine = create_async_engine(settings.database_url, **engine_kwargs)

    # Explicitly import all model modules so SQLAlchemy registers every table
    from app.infrastructure.database.models import (  # noqa: F401
        emergency_rule,
        prediction,
        recommendation,
        symptom,
        symptom_check,
        user,
    )

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    _session_factory = async_sessionmaker(
        engine,
        class_=AsyncSession,
        expire_on_commit=False,
    )


async def get_db_session() -> AsyncGenerator[AsyncSession, None]:
    """Get database session.

    Yields:
        AsyncSession instance

    Raises:
        RuntimeError: If database not initialized
    """
    if _session_factory is None:
        raise RuntimeError("Database not initialized. Call init_database() first.")

    async with _session_factory() as session:
        yield session


async def check_database_health() -> bool:
    """Check database health.

    Returns:
        True if database is healthy, False otherwise
    """
    try:
        if _session_factory is None:
            return False

        async with _session_factory() as session:
            await session.connection()
            return True
    except Exception:
        return False
