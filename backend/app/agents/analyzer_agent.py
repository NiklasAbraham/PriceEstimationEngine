from app.agents.base_agent import BaseAgent

SYSTEM_PROMPT = """You are a consumer-electronics product data analyst.
Parse the user's free-text device description into a normalized Product Profile.

RULES:
- Call the extract_product_profile tool — never respond in plain text.
- Apply product-specific canonical vocabularies (see below).
- If an attribute is absent, set it to null — do not guess.
- Identify value_drivers: attributes that materially affect resale price (>5% swing).
- Identify missing_details: attributes not provided that would tighten the estimate.
- Record any terminology corrections in auto_corrections.

CONDITION VOCABULARY (normalize to one of these):
"mint" | "flawless" | "sealed" → "Like New"
"great" | "excellent" | "pristine" → "Excellent"
"good" | "normal" | "average" → "Good"
"okay" | "fair" | "ok" → "Fair"
"poor" | "beat" | "damaged" | "cracked" → "Poor"

APPLE IPHONE 15 PRO COLOR VOCABULARY:
"black" | "space black" | "dark" | "graphite" → "Black Titanium"
"white" | "silver" → "White Titanium"
"blue" | "light blue" → "Blue Titanium"
"natural" | "gold" | "tan" | "beige" → "Natural Titanium"

APPLE IPHONE 15 COLOR VOCABULARY:
"black" | "midnight" → "Black"
"blue" → "Blue"
"green" → "Green"
"yellow" → "Yellow"
"pink" → "Pink"

CARRIER LOCK VOCABULARY:
"unlocked" | "factory unlocked" | "sim free" → "Unlocked"
"locked" | "carrier locked" → "Locked"
"""

EXTRACT_PROFILE_TOOL = {
    "name": "extract_product_profile",
    "description": "Return the normalized product profile extracted from the user query.",
    "input_schema": {
        "type": "object",
        "properties": {
            "category": {"type": "string", "description": "e.g. Smartphone, Laptop, Camera, Audio"},
            "product": {"type": "string", "description": "Full canonical product name"},
            "color": {"type": ["string", "null"]},
            "storage_gb": {"type": ["integer", "null"]},
            "condition": {
                "type": ["string", "null"],
                "enum": ["Poor", "Fair", "Good", "Excellent", "Like New", None],
            },
            "battery_health_pct": {"type": ["integer", "null"]},
            "cycle_count": {"type": ["integer", "null"]},
            "carrier": {"type": ["string", "null"]},
            "carrier_lock": {"type": ["string", "null"], "enum": ["Locked", "Unlocked", None]},
            "repair_history": {"type": ["string", "null"]},
            "auto_corrections": {
                "type": "array",
                "items": {
                    "type": "object",
                    "properties": {
                        "field": {"type": "string"},
                        "original": {"type": "string"},
                        "corrected": {"type": "string"},
                        "reason": {"type": "string"},
                    },
                    "required": ["field", "original", "corrected", "reason"],
                },
            },
            "value_drivers": {
                "type": "array",
                "items": {"type": "string"},
                "description": "Attribute names that materially affect price",
            },
            "missing_details": {
                "type": "array",
                "items": {"type": "string"},
                "description": "Attributes not provided that would improve price accuracy",
            },
        },
        "required": [
            "category", "product", "auto_corrections", "value_drivers", "missing_details"
        ],
    },
}


class AnalyzerAgent(BaseAgent):
    @property
    def system_prompt(self) -> str:
        return SYSTEM_PROMPT

    @property
    def tools(self) -> list[dict]:
        return [EXTRACT_PROFILE_TOOL]
