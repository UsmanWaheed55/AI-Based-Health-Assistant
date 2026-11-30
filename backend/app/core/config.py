"""Centralized application settings."""

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    app_env: str = "development"
    database_url: str = (
        "postgresql+asyncpg://health_user:health_password@localhost:5432/health_assistant"
    )
    redis_url: str = "redis://localhost:6379/0"
    jwt_secret: str = "change-this-in-local-env"
    cors_origins: str = "http://localhost:3000"
    groq_api_key: str = ""
    groq_model: str = ""
    google_maps_api_key: str = ""
    model_path: str = "ml/artifacts/health_model.joblib"
    log_level: str = "INFO"

    @property
    def cors_origins_list(self) -> list[str]:
        """Get CORS origins as list."""
        return [o.strip() for o in self.cors_origins.split(",")]


settings = Settings()
