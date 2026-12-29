"""FastAPI application factory and setup."""

import logging
from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.infrastructure.cache.redis import close_redis, init_redis
from app.infrastructure.config.settings import get_settings
from app.infrastructure.database.session import init_database
from app.infrastructure.logging.setup import setup_logging
from app.presentation.api.router import router as api_router
from app.shared.errors.handlers import register_exception_handlers

# Setup logging before anything else
setup_logging()
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """Application lifespan handler."""
    # Startup
    logger.info("Starting up application")
    await init_database()
    await init_redis()
    logger.info("Application startup complete")

    yield

    # Shutdown
    logger.info("Shutting down application")
    await close_redis()
    logger.info("Application shutdown complete")


def create_app() -> FastAPI:
    """Create and configure FastAPI application.

    Returns:
        FastAPI application instance
    """
    settings = get_settings()

    app = FastAPI(
        title=settings.app_name,
        description="Industry-grade backend with five-layer architecture",
        version="0.1.0",
        docs_url="/docs" if not settings.is_production else None,
        redoc_url="/redoc" if not settings.is_production else None,
        openapi_url="/openapi.json" if not settings.is_production else None,
        lifespan=lifespan,
    )

    # CORS middleware - MUST be added before other middleware
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins_list,
        allow_origin_regex=r"https://.*\.vercel\.app",  # Allow all Vercel preview deployments
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Exception handlers
    register_exception_handlers(app)

    # API routes
    app.include_router(api_router)

    # Basic health endpoint at root
    @app.get("/health", tags=["health"])
    async def basic_health() -> dict[str, str]:
        """Basic liveness probe."""
        return {
            "status": "ok",
            "service": settings.app_name,
            "environment": settings.app_env,
        }

    return app


# Create application instance
app = create_app()
