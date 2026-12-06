"""Dependency injection for presentation layer."""

from collections.abc import AsyncGenerator

from sqlalchemy.ext.asyncio import AsyncSession

from app.infrastructure.database.session import get_db_session


async def get_database() -> AsyncGenerator[AsyncSession, None]:
    """Get database session dependency.

    Yields:
        AsyncSession instance
    """
    async for session in get_db_session():
        yield session
