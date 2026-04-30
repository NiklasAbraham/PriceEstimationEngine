import uuid
from datetime import datetime

from sqlalchemy import DateTime, String, Text, Computed
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql import func

from app.db.base import Base


class PricingRun(Base):
    __tablename__ = "pricing_runs"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    raw_query: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[str] = mapped_column(
        String(20), nullable=False, default="pending", index=True
    )
    region: Mapped[str] = mapped_column(String(10), nullable=False, default="US")
    error_message: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    started_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    # Generated column — automatically computed by Postgres; no manual update needed
    total_duration_s: Mapped[float | None] = mapped_column(
        Computed(
            "EXTRACT(EPOCH FROM (completed_at - started_at))",
            persisted=True,
        )
    )

    stages: Mapped[list["PipelineStage"]] = relationship(back_populates="run", cascade="all, delete-orphan")
    product_profile: Mapped["ProductProfile | None"] = relationship(back_populates="run", uselist=False, cascade="all, delete-orphan")
    price_result: Mapped["PriceResult | None"] = relationship(back_populates="run", uselist=False, cascade="all, delete-orphan")
    price_samples: Mapped[list["PriceSample"]] = relationship(back_populates="run", cascade="all, delete-orphan")
