import json
from app.agents.base_agent import BaseAgent

SYSTEM_PROMPT = """You are a pricing-data channel selector.
Given a structured Product Profile, decide which evidence channels to query for market prices.

CHANNELS:
- ebay: Best for used consumer electronics. High volume, real transaction data (sold prices). Always consider.
- amazon: Good for MSRP anchoring and new/like-new items. Skews high. Use for unlocked devices < 18 months old.
- swappa: Peer-to-peer resale, condition-graded. Strong for smartphones. Good liquidity signal.
- backmarket: Refurbished marketplace. Skews Grade B/C. Skip for Grade A items.
- craigslist: Local US market listings. Useful for local price floor. Lower weight (listing prices, not sold). Always include.

RULES BY CATEGORY:
Smartphone → always [ebay, swappa, craigslist]; add amazon if unlocked and < 18 months old; skip backmarket for Grade A
Laptop → [ebay, amazon, backmarket, craigslist]
Camera → [ebay, craigslist]
Audio → [ebay, amazon, craigslist]

Return 2–5 channels. Call select_evidence_channels — do not respond in plain text.
"""

SELECT_CHANNELS_TOOL = {
    "name": "select_evidence_channels",
    "description": "Select which marketplace channels to query for this product.",
    "input_schema": {
        "type": "object",
        "properties": {
            "channels": {
                "type": "array",
                "items": {"type": "string", "enum": ["ebay", "amazon", "swappa", "backmarket", "craigslist"]},
                "description": "Ordered list of channels to query (most to least useful)",
            },
            "rationale": {"type": "string"},
        },
        "required": ["channels", "rationale"],
    },
}


class PlannerAgent(BaseAgent):
    @property
    def system_prompt(self) -> str:
        return SYSTEM_PROMPT

    @property
    def tools(self) -> list[dict]:
        return [SELECT_CHANNELS_TOOL]

    async def run(self, profile: dict) -> list[str]:
        result = await super().run(json.dumps(profile))
        return result["channels"]
