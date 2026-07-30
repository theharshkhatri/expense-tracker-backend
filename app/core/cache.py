"""Redis caching client and helpers."""

import json
import logging
from typing import Any, Optional

import redis
from pydantic import BaseModel

from app.core.config import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()

redis_client = None

if settings.redis_url:
    try:
        redis_client = redis.from_url(
            settings.redis_url,
            encoding="utf-8",
            decode_responses=True,
        )
    except Exception as e:
        logger.warning("Failed to initialize Redis client: %s", str(e))


def get_cache(key: str) -> Optional[Any]:
    """Retrieve and deserialize a value from Redis."""
    if not redis_client:
        return None

    try:
        val = redis_client.get(key)
        if val:
            return json.loads(val)
    except Exception:
        logger.warning("Failed to retrieve cache for key: %s", key, exc_info=True)
    return None


def set_cache(key: str, value: Any, ttl: int = 300) -> None:
    """Serialize and store a value in Redis with a TTL."""
    if not redis_client:
        return

    try:
        # Handle Pydantic models automatically
        if isinstance(value, BaseModel):
            serialized_val = value.model_dump_json()
        elif isinstance(value, list) and len(value) > 0 and isinstance(value[0], BaseModel):
            serialized_val = json.dumps([item.model_dump() for item in value])
        else:
            serialized_val = json.dumps(value)

        redis_client.setex(key, ttl, serialized_val)
    except Exception:
        logger.warning("Failed to set cache for key: %s", key, exc_info=True)


def delete_cache(key: str) -> None:
    """Delete a specific key from Redis."""
    if not redis_client:
        return

    try:
        redis_client.delete(key)
    except Exception:
        logger.warning("Failed to delete cache for key: %s", key, exc_info=True)


def delete_pattern(pattern: str) -> None:
    """Delete all keys matching a pattern."""
    if not redis_client:
        return

    try:
        # Use scan_iter for safe pattern matching
        keys = []
        for key in redis_client.scan_iter(match=pattern):
            keys.append(key)
            
        if keys:
            redis_client.delete(*keys)
    except Exception:
        logger.warning("Failed to delete cache pattern: %s", pattern, exc_info=True)
