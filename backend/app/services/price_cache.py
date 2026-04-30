import json
from typing import Any

import redis as sync_redis

from app.config import settings

CACHE_TTL_SECONDS = 6 * 3600  # 6 hours


def _cache_key(product: str, storage_gb: int | None, condition: str | None) -> str:
    slug = product.lower().replace(" ", "-")
    return f"price_cache:{slug}:{storage_gb or 'any'}:{condition or 'any'}"


def get_cached_price(product: str, storage_gb: int | None, condition: str | None) -> dict | None:
    r = sync_redis.from_url(settings.redis_url, decode_responses=True)
    key = _cache_key(product, storage_gb, condition)
    value = r.get(key)
    r.close()
    return json.loads(value) if value else None


def set_cached_price(product: str, storage_gb: int | None, condition: str | None, data: dict) -> None:
    r = sync_redis.from_url(settings.redis_url, decode_responses=True)
    key = _cache_key(product, storage_gb, condition)
    r.setex(key, CACHE_TTL_SECONDS, json.dumps(data))
    r.close()
