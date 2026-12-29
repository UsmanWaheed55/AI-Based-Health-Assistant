"""Database session management."""

from collections.abc import AsyncGenerator
from typing import Any

from sqlalchemy import text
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
    
    # SQLite-specific settings
    if settings.is_sqlite:
        engine_kwargs["connect_args"] = {"check_same_thread": False}
    else:
        # PostgreSQL-specific settings
        engine_kwargs.update(
            {
                "pool_size": settings.database_pool_size,
                "max_overflow": settings.database_max_overflow,
                "pool_timeout": settings.database_pool_timeout,
                "pool_recycle": settings.database_pool_recycle,
                "pool_pre_ping": True,  # Auto-reconnect on dropped connections
                "connect_args": {"ssl": "require"},  # Required for Neon PostgreSQL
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

    # Seed database if tables are empty (idempotent)
    await _seed_if_empty()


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


async def _seed_if_empty() -> None:
    """Seed database with initial data if tables are empty.

    This function is idempotent - it only seeds if symptom and condition
    tables are empty. Safe to call on every startup.
    """
    import logging

    logger = logging.getLogger(__name__)

    if _session_factory is None:
        logger.warning("Session factory not initialized, skipping seeding")
        return

    try:
        async with _session_factory() as session:
            try:
                # Check if database is already seeded by counting symptoms
                result = await session.execute(text("SELECT COUNT(*) FROM symptoms"))
                symptom_count = result.scalar()

                # Only seed if tables are empty
                if symptom_count == 0:
                    from app.infrastructure.database.seed_service import seed_all

                    logger.info("Database tables are empty, seeding initial data...")

                    # Use run_sync to execute synchronous seed_all function
                    await session.run_sync(lambda sync_session: seed_all(sync_session))
                    await session.commit()

                    logger.info("✓ Database seeding completed successfully")
                else:
                    logger.info(f"Database already seeded ({symptom_count} symptoms found)")
            except Exception as inner_e:
                await session.rollback()
                logger.error(f"Failed to seed database: {inner_e}", exc_info=True)
                # Don't raise - allow app to start even if seeding fails
    except Exception as e:
        logger.error(f"Failed to get database session for seeding: {e}", exc_info=True)
        # Don't raise - allow app to start even if seeding fails
