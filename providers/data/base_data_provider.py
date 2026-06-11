"""
Base class for all data providers.

Every data provider (OpenBB today, others later) must follow this pattern
so the rest of the system never needs to change.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any


DISCLAIMER = "Research-only. Paper-trade-only. Not financial advice."


@dataclass
class DataPacket:
    """Standard container for stock data — same shape no matter which provider fetched it."""

    ticker: str
    date: str
    provider_name: str
    data: dict[str, Any] = field(default_factory=dict)
    warnings: list[str] = field(default_factory=list)
    success: bool = False

    def add_warning(self, message: str) -> None:
        self.warnings.append(message)


class BaseDataProvider(ABC):
    """All data providers inherit from this class."""

    @property
    @abstractmethod
    def name(self) -> str:
        """Short name shown in logs and output files (e.g. 'openbb')."""
        ...

    @abstractmethod
    def is_available(self) -> bool:
        """Return True if this provider can run on this machine."""
        ...

    @abstractmethod
    def fetch(self, ticker: str) -> DataPacket:
        """Fetch stock data for a ticker. Always returns a DataPacket, even on failure."""
        ...
