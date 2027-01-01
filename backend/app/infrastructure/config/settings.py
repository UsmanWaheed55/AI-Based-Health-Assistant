"""Centralized application settings."""

import os
from typing import Any

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # Application
    app_name: str = "AI Health Assistant API"
    app_env: str = "development"
    debug: bool = True
    api_v1_prefix: str = "/api/v1"

    # Database
    database_url: str = "sqlite+aiosqlite:///./local_dev.db"
    database_echo: bool = False
    database_pool_size: int = 5
    database_max_overflow: int = 10
    database_pool_timeout: int = 30
    database_pool_recycle: int = 3600

    # Redis
    redis_url: str = "redis://localhost:6379/0"
    redis_timeout: int = 30
    redis_retry_on_timeout: bool = True

    # Security
    jwt_secret: str = "change-this-only-for-local-development"
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 30

    # CORS
    cors_origins: str = "http://localhost:3000,http://localhost:8000,https://ai-based-health-assistant-i2nh.vercel.app"

    # Logging
    log_level: str = "INFO"

    # External APIs (optional in development)
    groq_api_key: str = ""
    groq_model: str = ""
    google_maps_api_key: str = ""

    # Gemini AI Fallback (optional)
    gemini_api_key: str | None = None
    gemini_model: str = "gemini-2.0-flash-exp"

    # ML
    ml_model_path: str = "ml/artifacts/health_model.joblib"

    def __init__(self, **kwargs: Any) -> None:
        """Initialize settings and handle DATABASE_URL conversion."""
        super().__init__(**kwargs)

        # Check for DATABASE_URL environment variable (Vercel/Neon convention)
        env_database_url = os.getenv("DATABASE_URL")
        if env_database_url:
            # Replace postgres:// with postgresql:// for SQLAlchemy compatibility
            if env_database_url.startswith("postgres://"):
                env_database_url = env_database_url.replace("postgres://", "postgresql://", 1)

            # Use asyncpg driver for PostgreSQL
            if env_database_url.startswith("postgresql://") and "+asyncpg" not in env_database_url:
                env_database_url = env_database_url.replace(
                    "postgresql://", "postgresql+asyncpg://", 1
                )

            # Strip unsupported asyncpg query parameters (sslmode, channel_binding)
            # These are psycopg2 parameters that asyncpg doesn't support
            if "?" in env_database_url:
                from urllib.parse import parse_qs, urlencode, urlparse, urlunparse

                parsed = urlparse(env_database_url)
                query_params = parse_qs(parsed.query)

                # Remove unsupported parameters
                query_params.pop("sslmode", None)
                query_params.pop("channel_binding", None)

                # Rebuild URL with cleaned query string
                new_query = urlencode(query_params, doseq=True)
                env_database_url = urlunparse(
                    (
                        parsed.scheme,
                        parsed.netloc,
                        parsed.path,
                        parsed.params,
                        new_query,
                        parsed.fragment,
                    )
                )

            self.database_url = env_database_url

    @property
    def cors_origins_list(self) -> list[str]:
        """Get CORS origins as list."""
        return [origin.strip() for origin in self.cors_origins.split(",")]

    @property
    def is_production(self) -> bool:
        """Check if running in production."""
        return self.app_env == "production"

    @property
    def is_development(self) -> bool:
        """Check if running in development."""
        return self.app_env == "development"

    @property
    def is_sqlite(self) -> bool:
        """Check if using SQLite database."""
        return self.database_url.startswith("sqlite")


# Global settings instance
_settings: Settings | None = None


def get_settings() -> Settings:
    """Get or create global settings instance.

    Returns:
        Settings instance
    """
    global _settings
    if _settings is None:
        _settings = Settings()
    return _settings


def reload_settings() -> None:
    """Reload settings (mainly for testing)."""
    global _settings
    _settings = None
