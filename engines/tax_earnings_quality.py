"""
Tax Strategy / Earnings Quality Engine.
"""

from core.evidence import EvidenceType, SourceTier, label_insight
from engines.base_engine import EngineResult
from providers.data.base_data_provider import DataPacket


def analyze(packet: DataPacket) -> EngineResult:
    km = packet.data.get("key_metrics") or {}
    insights = []
    weak = []

    pe = km.get("trailing_pe")
    margin = km.get("profit_margin")

    if pe is not None:
        insights.append(
            label_insight(
                f"Trailing P/E {pe:.2f} — market pricing earnings; tax rate not yet verified.",
                EvidenceType.SOURCE_BACKED_FACT,
                SourceTier.TIER_2_MARKET,
                "market_data",
                "tax_earnings_quality",
            )
        )

    if margin is not None:
        insights.append(
            label_insight(
                f"Profit margin {margin:.2%}" if abs(margin) <= 1 else f"Profit margin {margin}",
                EvidenceType.SOURCE_BACKED_FACT,
                SourceTier.TIER_2_MARKET,
                "market_data",
                "tax_earnings_quality",
            )
        )

    tax_items = [
        "effective tax rate", "tax-rate volatility", "deferred tax assets",
        "deferred tax liabilities", "valuation allowance", "uncertain tax positions",
        "foreign jurisdiction exposure", "one-time tax gains", "EPS tax flattery",
    ]
    for item in tax_items:
        weak.append(f"{item} — missing evidence (requires 10-K / 10-Q)")

    insights.append(
        label_insight(
            "Cannot assess tax-driven earnings quality without filing data.",
            EvidenceType.MISSING_EVIDENCE,
            SourceTier.TIER_0_SEC,
            "sec_filings",
            "tax_earnings_quality",
        )
    )

    return EngineResult(
        engine_name="tax_earnings_quality",
        summary="Tax and earnings quality review incomplete — upload 10-K/10-Q for Tier-0 analysis.",
        insights=insights,
        verdict="insufficient evidence",
        weak_areas=weak,
    )
