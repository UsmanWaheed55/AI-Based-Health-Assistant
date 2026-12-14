"""Health check endpoints."""

from typing import Annotated, Literal

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.infrastructure.cache.redis import check_redis_health
from app.infrastructure.config.settings import get_settings
from app.infrastructure.database.session import check_database_health
from app.presentation.dependencies import get_database
from app.presentation.schemas.health import DependencyHealth, HealthResponse

router = APIRouter(tags=["health"])
DatabaseDep = Annotated[AsyncSession, Depends(get_database)]


@router.get(
    "/health",
    response_model=HealthResponse,
    status_code=status.HTTP_200_OK,
    summary="Basic health check",
    description="Check if API is running (liveness probe)",
)
async def health_check() -> HealthResponse:
    """Basic health check endpoint.

    Returns:
        Health status
    """
    settings = get_settings()

    return HealthResponse(
        status="ok",
        service="ai-health-assistant-api",
        environment=settings.app_env,
        dependencies=None,
    )


@router.get(
    "/health/ready",
    response_model=HealthResponse,
    status_code=status.HTTP_200_OK,
    summary="Readiness check",
    description="Check if API is ready (readiness probe)",
)
async def readiness_check(db: DatabaseDep) -> HealthResponse:
    """Readiness check endpoint with dependency checks.

    Args:
        db: Database session

    Returns:
        Health status with dependencies
    """
    settings = get_settings()

    # Check dependencies
    db_healthy = await check_database_health()
    redis_healthy = await check_redis_health()

    dependencies = {
        "database": DependencyHealth(status="healthy" if db_healthy else "unavailable"),
        "redis": DependencyHealth(status="healthy" if redis_healthy else "unavailable"),
    }

    overall_status: Literal["ok", "degraded"] = (
        "ok" if (db_healthy and redis_healthy) else "degraded"
    )

    return HealthResponse(
        status=overall_status,
        service="ai-health-assistant-api",
        environment=settings.app_env,
        dependencies=dependencies,
    )
