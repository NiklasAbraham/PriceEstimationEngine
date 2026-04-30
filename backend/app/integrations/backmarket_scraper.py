import asyncio

from app.integrations.base_integration import BaseIntegration, PriceSampleData


class BackMarketScraper(BaseIntegration):
    """BackMarket refurbished marketplace scraper — fallback, skews Grade B/C."""

    async def search(self, profile: dict, max_results: int = 50) -> list[PriceSampleData]:
        # TODO Phase 5: implement BackMarket scraping
        # Skip for Grade A items (inventory skews refurb)
        await asyncio.sleep(0)  # placeholder
        return []
