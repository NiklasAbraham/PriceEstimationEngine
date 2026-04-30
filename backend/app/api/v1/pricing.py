import asyncio
import json
import uuid
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import StreamingResponse
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models.pricing_run import PricingRun
from app.dependencies import get_db, get_redis
from app.schemas.pricing_run import PricingRunCreate, PricingRunCreateResponse, PricingRunRead
from app.worker.tasks import run_pricing_pipeline

router = APIRouter()


@router.post("", response_model=PricingRunCreateResponse, status_code=status.HTTP_202_ACCEPTED)
async def create_run(
    body: PricingRunCreate,
    db: AsyncSession = Depends(get_db),
):
    run = PricingRun(raw_query=body.raw_query, region=body.region, status="pending")
    db.add(run)
    await db.commit()
    await db.refresh(run)

    run_pricing_pipeline.delay(str(run.id), body.raw_query, body.region)

    return PricingRunCreateResponse(
        run_id=run.id,
        status=run.status,
        created_at=run.created_at,
    )


@router.get("/{run_id}/stream")
async def stream_run(run_id: str, r=Depends(get_redis)):
    async def event_generator():
        pubsub = r.pubsub()
        await pubsub.subscribe(f"sse:{run_id}")
        try:
            while True:
                try:
                    message = await asyncio.wait_for(pubsub.get_message(ignore_subscribe_messages=True), timeout=15.0)
                    if message and message["type"] == "message":
                        data = message["data"]
                        event_data = json.loads(data)
                        event_type = event_data.get("type", "message")
                        yield f"event: {event_type}\ndata: {data}\n\n"
                        if event_type in ("run_completed", "run_error"):
                            break
                except asyncio.TimeoutError:
                    # Keepalive to prevent proxy timeout
                    yield ": keepalive\n\n"
        finally:
            await pubsub.unsubscribe(f"sse:{run_id}")
            await pubsub.aclose()

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )


@router.get("/{run_id}", response_model=PricingRunRead)
async def get_run(run_id: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(PricingRun).where(PricingRun.id == uuid.UUID(run_id)))
    run = result.scalar_one_or_none()
    if not run:
        raise HTTPException(status_code=404, detail="Run not found")
    return run
