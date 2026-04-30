from datetime import datetime
from pydantic import BaseModel, ConfigDict


class PipelineStageRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    stage_name: str
    status: str
    started_at: datetime
    completed_at: datetime | None
    duration_s: float | None
    token_usage_json: dict | None
    error_message: str | None


class AdminMetrics(BaseModel):
    total_runs: int
    success_rate: float
    avg_duration_s: float | None
    runs_last_24h: int


class PaginatedRuns(BaseModel):
    items: list
    total: int
    page: int
    limit: int
