from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class PriceSampleData:
    source_channel: str
    listed_price: float
    sold_price: float | None = None
    condition: str | None = None
    listed_at: datetime | None = None
    url: str | None = None
    raw_metadata: dict = field(default_factory=dict)


class BaseIntegration(ABC):
    """All marketplace integrations implement this interface."""

    @abstractmethod
    async def search(self, profile: dict, max_results: int = 50) -> list[PriceSampleData]:
        ...
