import uuid
from datetime import datetime
from pydantic import BaseModel, ConfigDict


class PricingRunCreate(BaseModel):
    raw_query: str
    region: str = "US"


class PricingRunRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    raw_query: str
    status: str
    region: str
    error_message: str | None
    created_at: datetime
    started_at: datetime | None
    completed_at: datetime | None
    total_duration_s: float | None


class PricingRunListItem(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    raw_query: str
    status: str
    region: str
    created_at: datetime
    total_duration_s: float | None


class PricingRunCreateResponse(BaseModel):
    run_id: uuid.UUID
    status: str
    created_at: datetime
