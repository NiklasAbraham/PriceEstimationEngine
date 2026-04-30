import uuid
from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Integer, Numeric, String
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql import func

from app.db.base import Base


class PriceResult(Base):
    __tablename__ = "price_results"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    run_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("pricing_runs.id", ondelete="CASCADE"), nullable=False, unique=True
    )
    p10: Mapped[float] = mapped_column(Numeric(10, 2), nullable=False)
    p25: Mapped[float] = mapped_column(Numeric(10, 2), nullable=False)
    p50: Mapped[float] = mapped_column(Numeric(10, 2), nullable=False)
    p75: Mapped[float] = mapped_column(Numeric(10, 2), nullable=False)
    p90: Mapped[float] = mapped_column(Numeric(10, 2), nullable=False)
    grade_a_fmv: Mapped[float | None] = mapped_column(Numeric(10, 2))
    grade_b_fmv: Mapped[float | None] = mapped_column(Numeric(10, 2))
    grade_c_fmv: Mapped[float | None] = mapped_column(Numeric(10, 2))
    bulk_weighted_fmv: Mapped[float | None] = mapped_column(Numeric(10, 2))
    sample_count: Mapped[int] = mapped_column(Integer, nullable=False)
    confidence: Mapped[str] = mapped_column(String(10), nullable=False)
    distribution_params_json: Mapped[dict | None] = mapped_column(JSONB)
    forecast_json: Mapped[list | None] = mapped_column(JSONB)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )

    run: Mapped["PricingRun"] = relationship(back_populates="price_result")
