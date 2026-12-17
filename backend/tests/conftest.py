"""Pytest configuration and fixtures."""

import pytest
import pytest_asyncio
from httpx import AsyncClient
from sqlalchemy import text

from app.infrastructure.database.session import get_db_session, init_database
from app.main import app


@pytest_asyncio.fixture(scope="session", loop_scope="session", autouse=True)
async def initialize_database():
    """Initialize database before all tests."""
    await init_database()
    yield


@pytest_asyncio.fixture
async def client() -> AsyncClient:
    """Create test client."""
    async with AsyncClient(app=app, base_url="http://test") as client:
        yield client


@pytest.fixture
def anyio_backend():
    """Use asyncio as backend for async tests."""
    return "asyncio"


@pytest_asyncio.fixture(autouse=True)
async def cleanup_test_data():
    """Clean up test data after each test."""
    yield
    # Cleanup after test
    async for session in get_db_session():
        try:
            # Clean up users table (adjust table names as needed)
            await session.execute(text("DELETE FROM users WHERE email LIKE '%@example.com%'"))
            await session.commit()
        except Exception:
            await session.rollback()
        finally:
            await session.close()
        break
