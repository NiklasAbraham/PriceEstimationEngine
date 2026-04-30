import redis
import sqlalchemy
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.dependencies import get_db, get_redis

router = APIRouter()


@router.get("/health")
async def health(
    db: AsyncSession = Depends(get_db),
    r=Depends(get_redis),
):
    db_status = "ok"
    redis_status = "ok"

    try:
        await db.execute(sqlalchemy.text("SELECT 1"))
    except Exception:
        db_status = "error"

    try:
        await r.ping()
    except Exception:
        redis_status = "error"

    return {"status": "ok", "db": db_status, "redis": redis_status}
