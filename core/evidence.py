"""
Evidence labeling — separates facts from assumptions.

Every insight in the institutional OS must carry an evidence type.
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Optional


DISCLAIMER = "Research-only. Paper-trade-only. Not financial advice."


class EvidenceType(str, Enum):
    SOURCE_BACKED_FACT = "source-backed fact"
    MODEL_DERIVED_ESTIMATE = "model-derived estimate"
    INFERENCE = "inference"
    ASSUMPTION = "assumption"
    MISSING_EVIDENCE = "missing evidence"


class SourceTier(int, Enum):
    TIER_0_SEC = 0  # SEC filings, audited financials
    TIER_1_COMPANY = 1  # transcripts, presentations, press releases
    TIER_2_MARKET = 2  # OpenBB, yfinance, market data
    TIER_3_NEWS = 3  # reputable financial/news
    TIER_4_AI = 4  # AI-generated interpretation


@dataclass
class Insight:
    """A single labeled research insight."""

    text: str
    evidence_type: EvidenceType
    source_tier: SourceTier
    source_name: str = ""
    section: str = ""
    confidence: Optional[int] = None
    metadata: dict[str, Any] = field(default_factory=dict)

    def format_line(self) -> str:
        tier = f"T{self.source_tier.value}"
        return f"[{self.evidence_type.value} | {tier} | {self.source_name}] {self.text}"


def label_insight(
    text: str,
    evidence_type: EvidenceType,
    source_tier: SourceTier,
    source_name: str = "",
    section: str = "",
) -> Insight:
    return Insight(
        text=text,
        evidence_type=evidence_type,
        source_tier=source_tier,
        source_name=source_name,
        section=section,
    )
