import uuid
from datetime import datetime

from sqlalchemy import BigInteger, Boolean, DateTime, Float, ForeignKey, Index, Numeric, String, Text
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql import func

from app.db.base import Base


class PriceSample(Base):
    __tablename__ = "price_samples"
    __table_args__ = (
        Index("ix_price_samples_run_id", "run_id"),
        Index("ix_price_samples_source_listed", "source_channel", "listed_at"),
    )

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    run_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("pricing_runs.id", ondelete="CASCADE"), nullable=False
    )
    source_channel: Mapped[str] = mapped_column(String(50), nullable=False)
    listed_price: Mapped[float] = mapped_column(Numeric(10, 2), nullable=False)
    sold_price: Mapped[float | None] = mapped_column(Numeric(10, 2))
    condition: Mapped[str | None] = mapped_column(String(20))
    listed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    url: Mapped[str | None] = mapped_column(Text)
    weight: Mapped[float] = mapped_column(Float, nullable=False, default=1.0)
    is_outlier: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    raw_metadata: Mapped[dict | None] = mapped_column(JSONB)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )

    run: Mapped["PricingRun"] = relationship(back_populates="price_samples")
