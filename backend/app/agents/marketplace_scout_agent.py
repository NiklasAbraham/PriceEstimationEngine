import json
from app.agents.base_agent import BaseAgent

SYSTEM_PROMPT = """You are a marketplace demand analyst.
Given a product profile and target market, estimate demand metrics for that market.

Metrics to return:
- activeBuyerCount: estimated number of active buyers for this SKU in this market
- weeklyVolume: estimated units transacted per week
- liquidityScore: 0-100 score (100 = sells instantly, 0 = no buyers)
- notes: any relevant market-specific observations

Call report_market_demand — do not respond in plain text.
"""

REPORT_DEMAND_TOOL = {
    "name": "report_market_demand",
    "description": "Report demand metrics for the product in the specified market.",
    "input_schema": {
        "type": "object",
        "properties": {
            "activeBuyerCount": {"type": "integer"},
            "weeklyVolume": {"type": "integer"},
            "liquidityScore": {"type": "integer", "minimum": 0, "maximum": 100},
            "notes": {"type": "string"},
        },
        "required": ["activeBuyerCount", "weeklyVolume", "liquidityScore", "notes"],
    },
}


class MarketplaceScoutAgent(BaseAgent):
    @property
    def system_prompt(self) -> str:
        return SYSTEM_PROMPT

    @property
    def tools(self) -> list[dict]:
        return [REPORT_DEMAND_TOOL]

    async def run(self, profile: dict, market: str) -> dict:
        return await super().run(json.dumps({"profile": profile, "market": market}))
