"""Pytest configuration and fixtures."""

from collections.abc import AsyncGenerator

import pytest_asyncio
from httpx import AsyncClient
from sqlalchemy import text
from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from sqlalchemy.pool import NullPool

from app.infrastructure.config.settings import get_settings
from app.main import app
from app.presentation.dependencies import get_database


@pytest_asyncio.fixture(scope="function")
async def test_engine() -> AsyncGenerator[AsyncEngine, None]:
    """Create a test database engine for each test function."""
    settings = get_settings()
    
    engine = create_async_engine(
        settings.database_url,
        echo=False,
        poolclass=NullPool,  # Use NullPool for tests to avoid connection pool issues
    )
    
    yield engine
    
    # Dispose engine after test
    await engine.dispose()


@pytest_asyncio.fixture(scope="function")
async def test_session_factory(test_engine: AsyncEngine) -> async_sessionmaker[AsyncSession]:
    """Create a test session factory for each test function."""
    return async_sessionmaker(
        test_engine,
        class_=AsyncSession,
        expire_on_commit=False,
    )


@pytest_asyncio.fixture
async def db_session(test_session_factory: async_sessionmaker[AsyncSession]) -> AsyncGenerator[AsyncSession, None]:
    """Get a database session for a single test."""
    async with test_session_factory() as session:
        yield session
        # Session auto-closes on context exit


@pytest_asyncio.fixture
async def client(db_session: AsyncSession) -> AsyncGenerator[AsyncClient, None]:
    """Create test client with overridden database dependency."""
    
    # Override the database dependency to use the test session
    async def override_get_database() -> AsyncGenerator[AsyncSession, None]:
        yield db_session
    
    app.dependency_overrides[get_database] = override_get_database
    
    async with AsyncClient(app=app, base_url="http://test") as ac:
        yield ac
    
    # Clear overrides after test
    app.dependency_overrides.clear()


@pytest_asyncio.fixture(autouse=True)
async def cleanup_test_data(db_session: AsyncSession):
    """Clean up test data after each test."""
    yield
    # Cleanup after test
    try:
        await db_session.execute(text("DELETE FROM users WHERE email LIKE '%@example.com%'"))
        await db_session.commit()
    except Exception:
        await db_session.rollback()