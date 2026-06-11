"""
Management / Governance Engine.
"""

from core.evidence import EvidenceType, SourceTier, label_insight
from engines.base_engine import EngineResult
from providers.data.base_data_provider import DataPacket


def analyze(packet: DataPacket, document_flags: list = None) -> EngineResult:
    document_flags = document_flags or []
    insights = []
    weak = []

    for item in [
        "insider ownership", "insider selling", "compensation incentives",
        "buyback quality", "dilution history", "M&A discipline",
        "related-party transactions", "management credibility",
    ]:
        weak.append(f"{item} — missing evidence without filings")

    for flag in document_flags:
        if any(k in flag.lower() for k in ["management", "incentive", "related-party", "governance", "compensation"]):
            insights.append(
                label_insight(
                    f"Document signal: {flag}",
                    EvidenceType.INFERENCE,
                    SourceTier.TIER_0_SEC,
                    "document_intelligence",
                    "management_governance",
                )
            )

    insights.append(
        label_insight(
            "Governance review requires proxy statement, 10-K, and insider filing data.",
            EvidenceType.MISSING_EVIDENCE,
            SourceTier.TIER_0_SEC,
            "sec_filings",
            "management_governance",
        )
    )

    return EngineResult(
        engine_name="management_governance",
        summary="Management/governance review incomplete without Tier-0 documents.",
        insights=insights,
        verdict="insufficient evidence",
        weak_areas=weak,
    )
