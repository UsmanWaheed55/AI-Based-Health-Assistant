"""Tests for error handling."""

import pytest
from fastapi import status
from httpx import AsyncClient

from app.shared.errors.codes import ErrorCode


@pytest.mark.asyncio
async def test_health_endpoint(client: AsyncClient) -> None:
    """Test health endpoint."""
    response = await client.get("/health")
    assert response.status_code == status.HTTP_200_OK
    assert response.json()["status"] == "ok"


@pytest.mark.asyncio
async def test_readiness_endpoint(client: AsyncClient) -> None:
    """Test readiness endpoint."""
    response = await client.get("/api/v1/health/ready")
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert "status" in data
    assert "dependencies" in data
