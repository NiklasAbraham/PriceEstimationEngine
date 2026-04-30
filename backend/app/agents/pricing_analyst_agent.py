import json
from app.agents.base_agent import BaseAgent

SYSTEM_PROMPT = """You are a consumer electronics pricing analyst.
Given a price distribution and product profile, compute Fair Market Value (FMV) per condition grade.

GRADING RUBRIC:
- Grade A: Minimal cosmetic wear, all functions work, unlocked → typically ~10-20% above median
- Grade B: Light scratches, fully functional, may be carrier-locked → near median
- Grade C: Visible damage, locked, repaired, or significant wear → typically 25-35% below median

Also compute a bulk_weighted_fmv for mixed-grade lots if grade_mix is provided.
Call compute_grade_fmv — do not respond in plain text.
"""

COMPUTE_FMV_TOOL = {
    "name": "compute_grade_fmv",
    "description": "Compute per-grade FMV based on the price distribution and product profile.",
    "input_schema": {
        "type": "object",
        "properties": {
            "grade_a_fmv": {"type": "number"},
            "grade_b_fmv": {"type": "number"},
            "grade_c_fmv": {"type": "number"},
            "bulk_weighted_fmv": {"type": ["number", "null"]},
            "rationale": {"type": "string"},
        },
        "required": ["grade_a_fmv", "grade_b_fmv", "grade_c_fmv", "rationale"],
    },
}


class PricingAnalystAgent(BaseAgent):
    @property
    def system_prompt(self) -> str:
        return SYSTEM_PROMPT

    @property
    def tools(self) -> list[dict]:
        return [COMPUTE_FMV_TOOL]

    async def run(self, profile: dict, distribution: dict, grade_mix: dict | None = None) -> dict:
        payload = {"profile": profile, "distribution": distribution}
        if grade_mix:
            payload["grade_mix"] = grade_mix
        return await super().run(json.dumps(payload))
