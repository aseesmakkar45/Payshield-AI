"""
PayShield AI - In-Memory Cache Layer
Provides TTL-based caching for user profiles, receiver trust, and model objects.
"""

import time
from typing import Any, Dict, Optional


class CacheEntry:
    """Single cache entry with TTL."""

    def __init__(self, value: Any, ttl_seconds: int = 60):
        self.value = value
        self.expires_at = time.time() + ttl_seconds

    @property
    def is_expired(self) -> bool:
        return time.time() > self.expires_at


class InMemoryCache:
    """Simple in-memory cache with TTL support."""

    def __init__(self):
        self._store: Dict[str, CacheEntry] = {}
        self._hits = 0
        self._misses = 0

    def get(self, key: str) -> Optional[Any]:
        """Get value from cache. Returns None if expired or missing."""
        entry = self._store.get(key)
        if entry is None or entry.is_expired:
            if entry and entry.is_expired:
                del self._store[key]
            self._misses += 1
            return None
        self._hits += 1
        return entry.value

    def set(self, key: str, value: Any, ttl: int = 60):
        """Set value in cache with TTL in seconds."""
        self._store[key] = CacheEntry(value, ttl)

    def invalidate(self, key: str):
        """Remove a key from cache."""
        self._store.pop(key, None)

    def clear(self):
        """Clear entire cache."""
        self._store.clear()
        self._hits = 0
        self._misses = 0

    @property
    def stats(self) -> dict:
        """Return cache statistics."""
        total = self._hits + self._misses
        return {
            "hits": self._hits,
            "misses": self._misses,
            "hit_rate": round(self._hits / total, 3) if total > 0 else 0,
            "size": len(self._store),
        }


# Global cache instances
user_profile_cache = InMemoryCache()
receiver_trust_cache = InMemoryCache()
graph_cache = InMemoryCache()
