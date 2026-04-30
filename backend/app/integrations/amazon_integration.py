from app.integrations.base_integration import BaseIntegration, PriceSampleData


class AmazonIntegration(BaseIntegration):
    """Amazon SP-API — provides MSRP anchoring via buybox price.

    Phase 5 implementation: requires seller credentials in .env.
    """

    async def search(self, profile: dict, max_results: int = 50) -> list[PriceSampleData]:
        # TODO Phase 5: implement SP-API CatalogItems + ProductPricing calls
        # Requires: AMAZON_SP_REFRESH_TOKEN, LWA credentials, AWS role
        return []
