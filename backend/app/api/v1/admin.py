import uuid
from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models.pipeline_stage import PipelineStage
from app.db.models.price_result import PriceResult
from app.db.models.pricing_run import PricingRun
from app.db.models.product_profile import ProductProfile
from app.dependencies import get_db, require_admin
from app.schemas.pipeline import AdminMetrics, PaginatedRuns
from app.schemas.pricing_run import PricingRunListItem
from app.services.llm_config import (
    OLLAMA_SUGGESTED_MODELS,
    get_llm_config,
    set_llm_config,
)

router = APIRouter(dependencies=[Depends(require_admin)])


class LLMConfigUpdate(BaseModel):
    provider: str
    model: str | None = None


@router.get("/config")
async def get_config():
    cfg = get_llm_config()
    return {**cfg, "suggested_ollama_models": OLLAMA_SUGGESTED_MODELS}


@router.post("/config")
async def update_config(body: LLMConfigUpdate):
    if body.provider not in ("anthropic", "ollama"):
        raise HTTPException(status_code=400, detail="provider must be 'anthropic' or 'ollama'")
    return set_llm_config(body.provider, body.model)


@router.get("/runs", response_model=PaginatedRuns)
async def list_runs(
    page: int = 1,
    limit: int = 20,
    status: str | None = None,
    search: str | None = None,
    db: AsyncSession = Depends(get_db),
):
    query = select(PricingRun).order_by(PricingRun.created_at.desc())
    if status:
        query = query.where(PricingRun.status == status)
    if search:
        query = query.where(PricingRun.raw_query.ilike(f"%{search}%"))

    total_result = await db.execute(select(func.count()).select_from(query.subquery()))
    total = total_result.scalar()

    query = query.offset((page - 1) * limit).limit(limit)
    result = await db.execute(query)
    runs = result.scalars().all()

    return PaginatedRuns(
        items=[PricingRunListItem.model_validate(r) for r in runs],
        total=total,
        page=page,
        limit=limit,
    )


@router.get("/runs/{run_id}")
async def get_run_detail(run_id: str, db: AsyncSession = Depends(get_db)):
    run_result = await db.execute(select(PricingRun).where(PricingRun.id == uuid.UUID(run_id)))
    run = run_result.scalar_one_or_none()
    if not run:
        raise HTTPException(status_code=404, detail="Run not found")

    stages_result = await db.execute(
        select(PipelineStage).where(PipelineStage.run_id == run.id).order_by(PipelineStage.started_at)
    )
    stages = stages_result.scalars().all()

    profile_result = await db.execute(select(ProductProfile).where(ProductProfile.run_id == run.id))
    profile = profile_result.scalar_one_or_none()

    price_result_q = await db.execute(select(PriceResult).where(PriceResult.run_id == run.id))
    price_result = price_result_q.scalar_one_or_none()

    return {
        "run": run,
        "stages": stages,
        "product_profile": profile,
        "price_result": price_result,
    }


@router.get("/metrics", response_model=AdminMetrics)
async def get_metrics(db: AsyncSession = Depends(get_db)):
    total = (await db.execute(select(func.count(PricingRun.id)))).scalar()
    completed = (await db.execute(select(func.count(PricingRun.id)).where(PricingRun.status == "completed"))).scalar()
    avg_dur = (await db.execute(select(func.avg(PricingRun.total_duration_s)).where(PricingRun.total_duration_s.isnot(None)))).scalar()
    cutoff = datetime.now(timezone.utc) - timedelta(hours=24)
    recent = (await db.execute(select(func.count(PricingRun.id)).where(PricingRun.created_at >= cutoff))).scalar()

    return AdminMetrics(
        total_runs=total or 0,
        success_rate=round(completed / total, 4) if total else 0.0,
        avg_duration_s=float(avg_dur) if avg_dur else None,
        runs_last_24h=recent or 0,
    )
