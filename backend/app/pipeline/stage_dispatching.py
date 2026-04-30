import asyncio
import logging
import time

from app.integrations.amazon_integration import AmazonIntegration
from app.integrations.backmarket_scraper import BackMarketScraper
from app.integrations.base_integration import PriceSampleData
from app.integrations.craigslist_scraper import CraigslistScraper
from app.integrations.ebay_integration import EbayIntegration
from app.integrations.swappa_scraper import SwappaScraper
from app.services.sse_publisher import publish

logger = logging.getLogger(__name__)

INTEGRATIONS = {
    "ebay": EbayIntegration,
    "amazon": AmazonIntegration,
    "swappa": SwappaScraper,
    "backmarket": BackMarketScraper,
    "craigslist": CraigslistScraper,
}


async def run(run_id: str, profile: dict, channels: list[str]) -> list[PriceSampleData]:
    publish(run_id, {"type": "stage_update", "stage": "dispatching", "status": "started", "ts": time.time()})
    t0 = time.time()

    tasks = [
        INTEGRATIONS[ch]().search(profile)
        for ch in channels
        if ch in INTEGRATIONS
    ]
    results = await asyncio.gather(*tasks, return_exceptions=True)

    all_samples: list[PriceSampleData] = []
    for channel, result in zip(channels, results):
        if isinstance(result, Exception):
            logger.error("Integration %s failed for run %s: %s", channel, run_id, result)
        else:
            all_samples.extend(result)

    duration = round(time.time() - t0, 2)
    publish(run_id, {
        "type": "stage_update",
        "stage": "dispatching",
        "status": "completed",
        "duration_s": duration,
        "ts": time.time(),
    })
    return all_samples
