"""Main API router."""

from fastapi import APIRouter

from app.presentation.api.v1 import auth, health, users

# Create main router
router = APIRouter(prefix="/api/v1")

# Include routers
router.include_router(health.router)
router.include_router(auth.router)
router.include_router(users.router)
