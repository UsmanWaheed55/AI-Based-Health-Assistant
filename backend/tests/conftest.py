"""Pytest configuration and fixtures."""

import pytest
from httpx import AsyncClient

from app.infrastructure.database.session import init_database
from app.main import app


@pytest.fixture(scope="session", autouse=True)
async def initialize_database():
    """Initialize database before all tests."""
    await init_database()
    yield


@pytest.fixture
async def client() -> AsyncClient:
    """Create test client."""
    async with AsyncClient(app=app, base_url="http://test") as client:
        yield client


@pytest.fixture
def anyio_backend():
    """Use asyncio as backend for async tests."""
    return "asyncio"
