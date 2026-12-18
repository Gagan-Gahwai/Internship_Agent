import hashlib
import json
import logging
from typing import Any, Callable

from diskcache import Cache

from internship_agent.config import get_settings

log = logging.getLogger(__name__)

_cache: Cache | None = None


def get_cache() -> Cache:
    global _cache
    if _cache is None:
        _cache = Cache(str(get_settings().cache_dir))
    return _cache


def make_key(namespace: str, **params: Any) -> str:
    raw = json.dumps(params, sort_keys=True, default=str)
    digest = hashlib.sha256(raw.encode()).hexdigest()[:16]
    return f"{namespace}:{digest}"


def cached_call(key: str, fn: Callable[[], Any], ttl: int | None = None) -> Any:
    cache = get_cache()
    hit = cache.get(key)
    if hit is not None:
        log.info("cache HIT %s", key)
        return hit
    log.info("cache MISS %s", key)
    value = fn()
    cache.set(key, value, expire=ttl or get_settings().cache_ttl_seconds)
    return value