"""Main API router."""

from fastapi import APIRouter

from app.presentation.api.v1 import health

# Create main router
router = APIRouter(prefix="/api/v1")

# Include routers
router.include_router(health.router)
