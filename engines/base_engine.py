"""Shared engine result structure."""

from dataclasses import dataclass, field
from typing import Any

from core.evidence import Insight


@dataclass
class EngineResult:
    engine_name: str
    summary: str
    insights: list[Insight] = field(default_factory=list)
    score: Any = None
    verdict: str = ""
    weak_areas: list[str] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict:
        return {
            "engine_name": self.engine_name,
            "summary": self.summary,
            "insights": [i.format_line() for i in self.insights],
            "score": self.score,
            "verdict": self.verdict,
            "weak_areas": self.weak_areas,
            "metadata": self.metadata,
        }
