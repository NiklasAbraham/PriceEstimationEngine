from pydantic import BaseModel, ConfigDict


class ForecastPoint(BaseModel):
    date: str
    price: float
    lower: float
    upper: float


class PriceResultRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    p10: float
    p25: float
    p50: float
    p75: float
    p90: float
    grade_a_fmv: float | None
    grade_b_fmv: float | None
    grade_c_fmv: float | None
    bulk_weighted_fmv: float | None
    sample_count: int
    confidence: str
    forecast_json: list[dict] | None
