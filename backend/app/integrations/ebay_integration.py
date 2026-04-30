from datetime import datetime, timezone

import httpx

from app.config import settings
from app.integrations.base_integration import BaseIntegration, PriceSampleData

EBAY_FINDING_URL = "https://svcs.ebay.com/services/search/FindingService/v1"


class EbayIntegration(BaseIntegration):
    """eBay Finding API — queries completed (sold) listings for real transaction prices."""

    def _build_keyword(self, profile: dict) -> str:
        parts = [profile.get("product", "")]
        if profile.get("storage_gb"):
            parts.append(f"{profile['storage_gb']}gb")
        if profile.get("condition"):
            parts.append(profile["condition"])
        return " ".join(parts)

    def _map_condition(self, profile: dict) -> str | None:
        condition_map = {
            "Like New": "1000",  # eBay condition ID: New
            "Excellent": "2000",  # Manufacturer refurbished / Excellent
            "Good": "3000",  # Used
            "Fair": "4000",  # Very Good
            "Poor": "7000",  # For parts or not working
        }
        return condition_map.get(profile.get("condition", ""))

    async def search(self, profile: dict, max_results: int = 50) -> list[PriceSampleData]:
        keyword = self._build_keyword(profile)
        params = {
            "OPERATION-NAME": "findCompletedItems",
            "SERVICE-VERSION": "1.0.0",
            "SECURITY-APPNAME": settings.ebay_app_id,
            "RESPONSE-DATA-FORMAT": "JSON",
            "keywords": keyword,
            "itemFilter(0).name": "SoldItemsOnly",
            "itemFilter(0).value": "true",
            "paginationInput.entriesPerPage": str(max_results),
            "sortOrder": "EndTimeSoonest",
        }

        condition_id = self._map_condition(profile)
        if condition_id:
            params["itemFilter(1).name"] = "Condition"
            params["itemFilter(1).value"] = condition_id

        async with httpx.AsyncClient(timeout=15.0) as client:
            response = await client.get(EBAY_FINDING_URL, params=params)
            response.raise_for_status()
            data = response.json()

        samples: list[PriceSampleData] = []
        search_result = data.get("findCompletedItemsResponse", [{}])[0]
        items = (
            search_result.get("searchResult", [{}])[0]
            .get("item", [])
        )

        for item in items:
            try:
                price = float(
                    item["sellingStatus"][0]["convertedCurrentPrice"][0]["__value__"]
                )
                listed_at_str = item.get("listingInfo", [{}])[0].get("endTime", [None])[0]
                listed_at = datetime.fromisoformat(listed_at_str) if listed_at_str else None

                samples.append(
                    PriceSampleData(
                        source_channel="ebay",
                        listed_price=price,
                        sold_price=price,  # completed listing = sold price
                        condition=profile.get("condition"),
                        listed_at=listed_at,
                        url=item.get("viewItemURL", [None])[0],
                        raw_metadata={"ebay_item_id": item.get("itemId", [None])[0]},
                    )
                )
            except (KeyError, IndexError, ValueError):
                continue

        return samples
