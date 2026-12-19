"""Pytest configuration and fixtures."""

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

# Test-specific engine and session factory (function-scoped to avoid loop conflicts)
_test_engine: AsyncEngine | None = None
_test_session_factory: async_sessionmaker[AsyncSession] | None = None


@pytest_asyncio.fixture(scope="function")
async def test_engine() -> AsyncEngine:
    """Create a test database engine for each test function."""
    global _test_engine
    settings = get_settings()
    
    _test_engine = create_async_engine(
        settings.database_url,
        echo=False,
        poolclass=NullPool,  # Use NullPool for tests to avoid connection pool issues
    )
    
    yield _test_engine
    
    # Dispose engine after test
    await _test_engine.dispose()
    _test_engine = None


@pytest_asyncio.fixture(scope="function")
async def test_session_factory(test_engine: AsyncEngine) -> async_sessionmaker[AsyncSession]:
    """Create a test session factory for each test function."""
    global _test_session_factory
    
    _test_session_factory = async_sessionmaker(
        test_engine,
        class_=AsyncSession,
        expire_on_commit=False,
    )
    
    yield _test_session_factory
    _test_session_factory = None


@pytest_asyncio.fixture
async def db_session(test_session_factory: async_sessionmaker[AsyncSession]) -> AsyncSession:
    """Get a database session for a single test."""
    async with test_session_factory() as session:
        yield session
        # Session auto-closes on context exit


@pytest_asyncio.fixture
async def client() -> AsyncClient:
    """Create test client."""
    async with AsyncClient(app=app, base_url="http://test") as client:
        yield client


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