from fastapi import APIRouter

from app.api.v1.admin import router as admin_router
from app.api.v1.pricing import router as pricing_router

router = APIRouter()
router.include_router(pricing_router, prefix="/runs", tags=["pricing"])
router.include_router(admin_router, prefix="/admin", tags=["admin"])
