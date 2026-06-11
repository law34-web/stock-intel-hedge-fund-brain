"""
Source Registry — quality hierarchy for all research inputs.
"""

from core.evidence import EvidenceType, Insight, SourceTier, label_insight

SOURCE_TIER_DESCRIPTIONS = {
    SourceTier.TIER_0_SEC: "SEC filings, company filings, audited financial statements",
    SourceTier.TIER_1_COMPANY: "Earnings transcripts, investor presentations, press releases",
    SourceTier.TIER_2_MARKET: "OpenBB, yfinance, and other market data providers",
    SourceTier.TIER_3_NEWS: "Reputable financial and news sources",
    SourceTier.TIER_4_AI: "AI-generated analysis — clearly marked as interpretation",
}

EVIDENCE_TYPE_DESCRIPTIONS = {
    EvidenceType.SOURCE_BACKED_FACT: "Directly supported by a cited source document or data field",
    EvidenceType.MODEL_DERIVED_ESTIMATE: "Computed from available inputs using system rules",
    EvidenceType.INFERENCE: "Reasonable conclusion drawn from multiple facts",
    EvidenceType.ASSUMPTION: "Working hypothesis not yet verified",
    EvidenceType.MISSING_EVIDENCE: "Required data or document not available",
}


def build_source_map(data_source: str, has_documents: bool = False) -> list[Insight]:
    """Build a source map for the final report."""
    insights = [
        label_insight(
            SOURCE_TIER_DESCRIPTIONS[SourceTier.TIER_2_MARKET],
            EvidenceType.SOURCE_BACKED_FACT,
            SourceTier.TIER_2_MARKET,
            data_source,
            section="source_map",
        ),
    ]
    if has_documents:
        insights.append(
            label_insight(
                "User-supplied documents reviewed from documents_to_review/",
                EvidenceType.SOURCE_BACKED_FACT,
                SourceTier.TIER_0_SEC,
                "local_documents",
                section="source_map",
            )
        )
    else:
        insights.append(
            label_insight(
                "No SEC filing or prospectus uploaded for this run.",
                EvidenceType.MISSING_EVIDENCE,
                SourceTier.TIER_0_SEC,
                "sec_filings",
                section="source_map",
            )
        )
    insights.append(
        label_insight(
            "Engine outputs below mix facts, estimates, and inferences — read labels carefully.",
            EvidenceType.INFERENCE,
            SourceTier.TIER_4_AI,
            "institutional_os",
            section="source_map",
        )
    )
    return insights
