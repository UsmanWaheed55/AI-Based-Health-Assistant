import logging
from typing import Optional
import redis.asyncio as aioredis
from app.core.config import settings

logger = logging.getLogger(__name__)

_redis_client: Optional[aioredis.Redis] = None


async def get_redis() -> Optional[aioredis.Redis]:
 global _redis_client
 if _redis_client is None:
 try:
 _redis_client = aioredis.from_url(
 settings.redis_url,
 encoding='utf-8',
 decode_responses=True,
 )
 await _redis_client.ping()
 except Exception as exc:
 logger.warning('Redis unavailable, continuing without cache: %s', exc)
 _redis_client = None
 return _redis_client


async def close_redis() -> None:
 global _redis_client
 if _redis_client:
 await _redis_client.aclose()
 _redis_client = None
