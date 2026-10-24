"""Redis cache management."""

from typing import Any, Optional

import redis.asyncio as redis
from redis.asyncio import Redis

from app.infrastructure.config.settings import get_settings

# Global Redis client
_redis_client: Optional[Redis] = None  # type: ignore


async def init_redis() -> None:
    """Initialize Redis client."""
    global _redis_client

    settings = get_settings()

    _redis_client = await redis.from_url(
        settings.redis_url,
        encoding="utf8",
        decode_responses=True,
        socket_timeout=settings.redis_timeout,
        retry_on_timeout=settings.redis_retry_on_timeout,
    )


async def close_redis() -> None:
    """Close Redis client."""
    global _redis_client

    if _redis_client:
        await _redis_client.close()
        _redis_client = None


async def get_redis() -> Optional[Redis]:  # type: ignore
    """Get Redis client.

    Returns:
        Redis client or None if not initialized
    """
    return _redis_client


async def check_redis_health() -> bool:
    """Check Redis health.

    Returns:
        True if Redis is healthy, False otherwise
    """
    try:
        if _redis_client is None:
            return False

        await _redis_client.ping()
        return True
    except Exception:
        return False


async def cache_get(key: str) -> Optional[Any]:
    """Get value from cache.

    Args:
        key: Cache key

    Returns:
        Cached value or None
    """
    client = await get_redis()
    if not client:
        return None

    try:
        return await client.get(key)
    except Exception:
        return None


async def cache_set(key: str, value: Any, ttl: int = 3600) -> bool:
    """Set value in cache.

    Args:
        key: Cache key
        value: Value to cache
        ttl: Time to live in seconds

    Returns:
        True if successful, False otherwise
    """
    client = await get_redis()
    if not client:
        return False

    try:
        await client.setex(key, ttl, value)
        return True
    except Exception:
        return False


async def cache_delete(key: str) -> bool:
    """Delete value from cache.

    Args:
        key: Cache key

    Returns:
        True if successful, False otherwise
    """
    client = await get_redis()
    if not client:
        return False

    try:
        await client.delete(key)
        return True
    except Exception:
        return False
