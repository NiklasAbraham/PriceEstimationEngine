import asyncio
import logging
import time

from app.services.sse_publisher import publish
from app.worker.celery_app import celery_app

logger = logging.getLogger(__name__)


@celery_app.task(name="run_pricing_pipeline", bind=True, max_retries=0)
def run_pricing_pipeline(self, run_id: str, raw_query: str, region: str = "US") -> None:
    """Main Celery task: runs the 5-stage pricing pipeline for a single request."""
    asyncio.run(_pipeline(run_id, raw_query, region))


async def _pipeline(run_id: str, raw_query: str, region: str) -> None:
    from app.pipeline import (
        stage_analyzing,
        stage_dispatching,
        stage_fusing,
        stage_planning,
        stage_price_lookup,
    )

    try:
        # Stage 1: Analyze input → ProductProfile
        analyze_result = await stage_analyzing.run(run_id, raw_query)
        profile = analyze_result["profile"]

        # Stage 2: Check price cache
        cached = stage_price_lookup.run(run_id, profile)
        if cached:
            publish(run_id, {"type": "price_ready", "result": cached})
            publish(run_id, {"type": "run_completed", "run_id": run_id, "total_duration_s": None})
            return

        # Stage 3: Plan which channels to query
        channels = await stage_planning.run(run_id, profile)

        # Stage 4: Dispatch to marketplace integrations in parallel
        samples = await stage_dispatching.run(run_id, profile, channels)

        # Stage 5: Fuse results into price distribution + forecast
        stage_fusing.run(run_id, profile, samples)

        publish(run_id, {"type": "run_completed", "run_id": run_id, "total_duration_s": None})

    except Exception as exc:
        logger.exception("Pipeline failed for run %s", run_id)
        publish(run_id, {
            "type": "run_error",
            "run_id": run_id,
            "error": str(exc),
            "stage": "unknown",
        })
