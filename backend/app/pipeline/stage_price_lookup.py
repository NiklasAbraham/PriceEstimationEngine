import time

from app.services.price_cache import get_cached_price
from app.services.sse_publisher import publish


def run(run_id: str, profile: dict) -> dict | None:
    """Check Redis cache for a recent price result for this product + condition.

    Returns cached result dict if hit, None if miss.
    """
    publish(run_id, {"type": "stage_update", "stage": "price_lookup", "status": "started", "ts": time.time()})
    t0 = time.time()

    cached = get_cached_price(
        product=profile.get("product", ""),
        storage_gb=profile.get("storage_gb"),
        condition=profile.get("condition"),
    )

    duration = round(time.time() - t0, 2)
    publish(run_id, {
        "type": "stage_update",
        "stage": "price_lookup",
        "status": "completed",
        "duration_s": duration,
        "ts": time.time(),
    })

    return cached
