import json
import re
from datetime import datetime, timezone

import httpx
from bs4 import BeautifulSoup

from app.integrations.base_integration import BaseIntegration, PriceSampleData

# Major US metro slugs — dispatcher picks relevant ones based on region
US_METROS = [
    "newyork", "losangeles", "chicago", "sfbay", "seattle",
    "miami", "boston", "dallas", "houston", "atlanta",
]

HEADERS = {
    "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/120 Safari/537.36",
    "Accept-Language": "en-US,en;q=0.9",
}

# Keyword noise that indicates an irrelevant listing (cases, cables, etc.)
NOISE_WORDS = {"case", "cable", "charger", "screen protector", "tempered", "magsafe", "repair"}


def _build_query(profile: dict) -> str:
    parts = [profile.get("product", "")]
    if profile.get("storage_gb"):
        parts.append(f"{profile['storage_gb']}gb")
    return " ".join(p for p in parts if p)


def _is_noise(title: str) -> bool:
    t = title.lower()
    return any(w in t for w in NOISE_WORDS)


def _parse_json_ld(html: str, profile: dict, metro: str) -> list[PriceSampleData]:
    soup = BeautifulSoup(html, "html.parser")
    samples: list[PriceSampleData] = []

    # Craigslist embeds full listing data as JSON-LD ItemList in a <script> tag
    for script in soup.find_all("script"):
        text = script.string or ""
        if '"ItemList"' not in text and '"itemListElement"' not in text:
            continue
        try:
            data = json.loads(text)
        except json.JSONDecodeError:
            continue

        for item in data.get("itemListElement", []):
            product = item.get("item", {})
            name = product.get("name", "")
            if not name or _is_noise(name):
                continue

            offer = product.get("offers", {})
            price_str = offer.get("price")
            if not price_str:
                continue

            try:
                price = float(price_str)
            except (ValueError, TypeError):
                continue

            if price <= 0:
                continue

            samples.append(
                PriceSampleData(
                    source_channel="craigslist",
                    listed_price=price,
                    sold_price=None,  # Craigslist is listing prices, not sold
                    condition=profile.get("condition"),
                    listed_at=datetime.now(timezone.utc),
                    url=None,
                    raw_metadata={"title": name, "metro": metro},
                )
            )

    return samples


class CraigslistScraper(BaseIntegration):
    """Craigslist mobile electronics listings — listing prices across US metros.

    Note: these are asking prices, not sold prices. Weight is lower than eBay sold.
    Uses JSON-LD structured data embedded in the search results page — no brittle CSS selectors.
    """

    async def search(self, profile: dict, max_results: int = 50) -> list[PriceSampleData]:
        query = _build_query(profile)
        all_samples: list[PriceSampleData] = []

        # Sample a few metros to get geographic price spread
        metros_to_check = US_METROS[:4]

        async with httpx.AsyncClient(timeout=15.0, headers=HEADERS, follow_redirects=True) as client:
            for metro in metros_to_check:
                if len(all_samples) >= max_results:
                    break
                try:
                    url = f"https://{metro}.craigslist.org/search/moa"
                    r = await client.get(url, params={"query": query})
                    r.raise_for_status()
                    samples = _parse_json_ld(r.text, profile, metro)
                    all_samples.extend(samples)
                except Exception:
                    continue

        return all_samples[:max_results]
