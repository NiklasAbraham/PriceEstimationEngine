import time

from app.agents.planner_agent import PlannerAgent
from app.services.sse_publisher import publish


async def run(run_id: str, profile: dict) -> list[str]:
    publish(run_id, {"type": "stage_update", "stage": "planning", "status": "started", "ts": time.time()})
    t0 = time.time()

    agent = PlannerAgent()
    channels = await agent.run(profile)

    duration = round(time.time() - t0, 2)
    publish(run_id, {
        "type": "stage_update",
        "stage": "planning",
        "status": "completed",
        "duration_s": duration,
        "ts": time.time(),
    })
    return channels
