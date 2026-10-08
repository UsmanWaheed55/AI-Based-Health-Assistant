from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
from app.core.logging import setup_logging
from app.core.errors import register_exception_handlers
from app.common.health import router as health_router

setup_logging()

app = FastAPI(
 title='AI Health Assistant API',
 description='Backend API for the AI-Based Health Assistant',
 version='0.1.0',
 docs_url='/docs' if settings.app_env != 'production' else None,
 redoc_url='/redoc' if settings.app_env != 'production' else None,
)

app.add_middleware(
 CORSMiddleware,
 allow_origins=settings.cors_origins_list,
 allow_credentials=True,
 allow_methods=['*'],
 allow_headers=['*'],
)

register_exception_handlers(app)
app.include_router(health_router)
