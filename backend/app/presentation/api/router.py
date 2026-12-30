"""Main API router."""

from fastapi import APIRouter

from app.presentation.api.v1 import admin, auth, health, recommendations, symptom_checks, users

# Create main router
router = APIRouter(prefix="/api/v1")

# Include routers
router.include_router(health.router)
router.include_router(auth.router)
router.include_router(users.router)
router.include_router(symptom_checks.router)
router.include_router(recommendations.router)
router.include_router(admin.router)
