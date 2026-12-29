"""Centralized application settings."""

import os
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
    cors_origins: str = "http://localhost:3000,http://localhost:8000"

    # Logging
    log_level: str = "INFO"

    # External APIs (optional in development)
    groq_api_key: str = ""
    groq_model: str = ""
    google_maps_api_key: str = ""

    # ML
    ml_model_path: str = "ml/artifacts/health_model.joblib"

    def __init__(self, **kwargs):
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
                env_database_url = env_database_url.replace("postgresql://", "postgresql+asyncpg://", 1)
            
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
