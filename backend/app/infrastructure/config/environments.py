"""Environment-specific configuration."""

from enum import Enum


class Environment(str, Enum):
    """Application environment."""

    DEVELOPMENT = "development"
    STAGING = "staging"
    PRODUCTION = "production"
    TESTING = "testing"


def is_production(env: str) -> bool:
    """Check if environment is production.

    Args:
        env: Environment name

    Returns:
        True if production, False otherwise
    """
    return env.lower() == Environment.PRODUCTION.value


def is_development(env: str) -> bool:
    """Check if environment is development.

    Args:
        env: Environment name

    Returns:
        True if development, False otherwise
    """
    return env.lower() == Environment.DEVELOPMENT.value
