from pydantic import BaseModel, ConfigDict


class AutoCorrection(BaseModel):
    field: str
    original: str
    corrected: str
    reason: str


class ProductProfileRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    category: str
    product: str
    color: str | None
    storage_gb: int | None
    condition: str | None
    battery_health_pct: int | None
    cycle_count: int | None
    carrier: str | None
    carrier_lock: str | None
    repair_history: str | None
    auto_corrections_json: list[dict]
    value_drivers_json: list[str]
    missing_details_json: list[str]
