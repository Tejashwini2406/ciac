"""Redis cache utilities for CIAC-Net Shore."""
import json
import logging
from typing import Any, Optional

import redis

from config import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()


class Cache:
    """Redis cache wrapper."""

    def __init__(self):
        self.redis_client = redis.from_url(settings.redis_url)
        self.ttl = settings.redis_cache_ttl

    def get(self, key: str) -> Optional[Any]:
        """Get value from cache."""
        try:
            value = self.redis_client.get(key)
            if value:
                return json.loads(value)
            return None
        except Exception as e:
            logger.error(f"Cache get error: {e}")
            return None

    def set(self, key: str, value: Any, ttl: Optional[int] = None) -> bool:
        """Set value in cache with TTL."""
        try:
            serialized = json.dumps(value)
            return self.redis_client.set(key, serialized, ex=ttl or self.ttl)
        except Exception as e:
            logger.error(f"Cache set error: {e}")
            return False

    def delete(self, key: str) -> bool:
        """Delete key from cache."""
        try:
            return bool(self.redis_client.delete(key))
        except Exception as e:
            logger.error(f"Cache delete error: {e}")
            return False

    def exists(self, key: str) -> bool:
        """Check if key exists in cache."""
        try:
            return bool(self.redis_client.exists(key))
        except Exception as e:
            logger.error(f"Cache exists error: {e}")
            return False

    def clear(self) -> bool:
        """Clear all cache."""
        try:
            return bool(self.redis_client.flushdb())
        except Exception as e:
            logger.error(f"Cache clear error: {e}")
            return False


# Global cache instance
cache = Cache()


def get_cache() -> Cache:
    """Get cache instance."""
    return cache
