import json

import redis as sync_redis

from app.config import settings


def publish(run_id: str, event: dict) -> None:
    """Publish an SSE event to the Redis pub/sub channel for a run.

    Uses a synchronous Redis client because this runs inside a Celery task.
    """
    r = sync_redis.from_url(settings.redis_url, decode_responses=True)
    r.publish(f"sse:{run_id}", json.dumps(event))
    r.close()
