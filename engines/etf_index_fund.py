"""
ETF / Index Fund Engine.
"""

from core.evidence import EvidenceType, SourceTier, label_insight
from engines.base_engine import EngineResult
from providers.data.base_data_provider import DataPacket


def analyze(packet: DataPacket, ticker: str) -> EngineResult:
    km = packet.data.get("key_metrics") or {}
    hist = packet.data.get("price_history_summary") or {}
    insights = []
    weak = []

    insights.append(
        label_insight(
            f"ETF/index fund review for {ticker}.",
            EvidenceType.SOURCE_BACKED_FACT,
            SourceTier.TIER_2_MARKET,
            "etf_engine",
            "etf_index_fund",
        )
    )

    if km.get("latest_price"):
        insights.append(
            label_insight(
                f"Latest price: ${km['latest_price']:,.2f}",
                EvidenceType.SOURCE_BACKED_FACT,
                SourceTier.TIER_2_MARKET,
                "market_data",
                "etf_index_fund",
            )
        )

    if hist.get("change_pct") is not None:
        ret = hist["change_pct"]
        if ret > 15:
            classification = "speculative satellite (strong recent run)"
            dca = "Consider spacing entries — not ideal to buy aggressively after large run-up."
        elif ret > 0:
            classification = "core/satellite candidate (positive trend)"
            dca = "DCA suitable for long-term hold thesis — research-only."
        else:
            classification = "potential core accumulation (pullback)"
            dca = "DCA may be reasonable if long-term thesis intact."
        insights.append(
            label_insight(
                f"6-month return {ret}% — rough classification: {classification}.",
                EvidenceType.MODEL_DERIVED_ESTIMATE,
                SourceTier.TIER_4_AI,
                "etf_engine",
                "etf_index_fund",
            )
        )
        insights.append(
            label_insight(dca, EvidenceType.INFERENCE, SourceTier.TIER_4_AI, "etf_engine", "etf_index_fund")
        )

    weak.extend([
        "Expense ratio — missing evidence",
        "Index exposure / benchmark — placeholder",
        "Top holdings concentration — placeholder",
        "Overlap risk vs other ETFs — placeholder",
    ])

    return EngineResult(
        engine_name="etf_index_fund",
        summary=f"ETF/index preliminary review for {ticker}.",
        insights=insights,
        verdict="preliminary_etf_review",
        weak_areas=weak,
    )
