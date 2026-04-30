from typing import Literal
from pydantic import BaseModel


class SSEStageUpdate(BaseModel):
    type: Literal["stage_update"] = "stage_update"
    stage: Literal["analyzing", "price_lookup", "planning", "dispatching", "fusing"]
    status: Literal["started", "completed", "error"]
    duration_s: float | None = None
    ts: float


class SSEProfileReady(BaseModel):
    type: Literal["profile_ready"] = "profile_ready"
    profile: dict
    auto_corrections: list[dict]
    value_drivers: list[str]
    missing_details: list[str]


class SSEPriceReady(BaseModel):
    type: Literal["price_ready"] = "price_ready"
    result: dict


class SSERunCompleted(BaseModel):
    type: Literal["run_completed"] = "run_completed"
    run_id: str
    total_duration_s: float | None


class SSERunError(BaseModel):
    type: Literal["run_error"] = "run_error"
    run_id: str
    error: str
    stage: str


SSEEvent = SSEStageUpdate | SSEProfileReady | SSEPriceReady | SSERunCompleted | SSERunError
