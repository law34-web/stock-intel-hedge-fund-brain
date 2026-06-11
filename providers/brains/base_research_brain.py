"""
Base class for all research brains.

A "brain" takes a data packet and produces research outputs
(prompts, memos, analysis). Dexter is the first brain; others can be added later.
"""

from abc import ABC, abstractmethod
from pathlib import Path

from providers.data.base_data_provider import DataPacket, DISCLAIMER


class BaseResearchBrain(ABC):
    """All research brains inherit from this class."""

    @property
    @abstractmethod
    def name(self) -> str:
        """Short name shown in logs and output files (e.g. 'dexter')."""
        ...

    @abstractmethod
    def is_available(self) -> bool:
        """Return True if this brain can run on this machine."""
        ...

    @abstractmethod
    def create_research_prompt(
        self, packet: DataPacket, prompts_dir: Path, output_dir: Path
    ) -> Path:
        """Build a research-ready prompt file and return its path."""
        ...

    @abstractmethod
    def create_final_memo(self, packet: DataPacket, output_dir: Path) -> Path:
        """Build a final memo template and return its path."""
        ...

    def disclaimer_block(self) -> str:
        return f"> **{DISCLAIMER}**"
