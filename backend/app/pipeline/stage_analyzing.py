import time

from app.agents.analyzer_agent import AnalyzerAgent
from app.services.sse_publisher import publish


async def run(run_id: str, raw_query: str) -> dict:
    publish(run_id, {"type": "stage_update", "stage": "analyzing", "status": "started", "ts": time.time()})
    t0 = time.time()

    agent = AnalyzerAgent()
    profile = await agent.run(raw_query)

    duration = round(time.time() - t0, 2)
    publish(run_id, {
        "type": "stage_update",
        "stage": "analyzing",
        "status": "completed",
        "duration_s": duration,
        "ts": time.time(),
    })
    publish(run_id, {
        "type": "profile_ready",
        "profile": profile,
        "auto_corrections": profile.pop("auto_corrections", []),
        "value_drivers": profile.pop("value_drivers", []),
        "missing_details": profile.pop("missing_details", []),
    })

    return {
        "profile": profile,
        "token_usage": agent.last_token_usage,
        "duration_s": duration,
    }
