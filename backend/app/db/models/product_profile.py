import uuid
from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Index, Integer, String, Text
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql import func

from app.db.base import Base


class ProductProfile(Base):
    __tablename__ = "product_profiles"
    __table_args__ = (Index("ix_product_profiles_product_condition", "product", "condition", "created_at"),)

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    run_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("pricing_runs.id", ondelete="CASCADE"), nullable=False, unique=True
    )
    category: Mapped[str] = mapped_column(String(50), nullable=False)
    product: Mapped[str] = mapped_column(String(200), nullable=False)
    color: Mapped[str | None] = mapped_column(String(100))
    storage_gb: Mapped[int | None] = mapped_column(Integer)
    condition: Mapped[str | None] = mapped_column(String(20))
    battery_health_pct: Mapped[int | None] = mapped_column(Integer)
    cycle_count: Mapped[int | None] = mapped_column(Integer)
    carrier: Mapped[str | None] = mapped_column(String(50))
    carrier_lock: Mapped[str | None] = mapped_column(String(20))
    repair_history: Mapped[str | None] = mapped_column(String(200))
    auto_corrections_json: Mapped[list] = mapped_column(JSONB, nullable=False, default=list)
    value_drivers_json: Mapped[list] = mapped_column(JSONB, nullable=False, default=list)
    missing_details_json: Mapped[list] = mapped_column(JSONB, nullable=False, default=list)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )

    run: Mapped["PricingRun"] = relationship(back_populates="product_profile")
