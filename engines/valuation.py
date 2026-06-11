"""
Valuation Engine — snapshot with bull/base/bear zones. No false precision.
"""

from core.evidence import EvidenceType, SourceTier, label_insight
from engines.base_engine import EngineResult
from providers.data.base_data_provider import DataPacket


def analyze(packet: DataPacket) -> EngineResult:
    km = packet.data.get("key_metrics") or {}
    insights = []
    weak = []

    price = km.get("latest_price")
    pe = km.get("trailing_pe")
    fpe = km.get("forward_pe")
    high52 = km.get("fifty_two_week_high")
    low52 = km.get("fifty_two_week_low")

    if price is not None:
        insights.append(
            label_insight(
                f"Current price: ${price:,.2f}",
                EvidenceType.SOURCE_BACKED_FACT,
                SourceTier.TIER_2_MARKET,
                "market_data",
                "valuation",
            )
        )

    if pe is not None:
        zone = "expensive zone" if pe > 35 else "moderate zone" if pe > 20 else "attractive zone (preliminary)"
        insights.append(
            label_insight(
                f"Trailing P/E {pe:.1f} — rough classification: {zone}.",
                EvidenceType.MODEL_DERIVED_ESTIMATE,
                SourceTier.TIER_4_AI,
                "valuation_engine",
                "valuation",
            )
        )

    if fpe is not None and pe is not None:
        if fpe < pe * 0.85:
            insights.append(
                label_insight(
                    "Forward P/E below trailing — market may expect earnings growth.",
                    EvidenceType.INFERENCE,
                    SourceTier.TIER_4_AI,
                    "valuation_engine",
                    "valuation",
                )
            )

    if price and high52 and low52 and high52 > low52:
        pct_from_high = ((price - high52) / high52) * 100
        pct_from_low = ((price - low52) / low52) * 100
        insights.append(
            label_insight(
                f"Price is {pct_from_high:.1f}% from 52-week high, {pct_from_low:.1f}% above 52-week low.",
                EvidenceType.MODEL_DERIVED_ESTIMATE,
                SourceTier.TIER_2_MARKET,
                "market_data",
                "valuation",
            )
        )

    weak.extend([
        "Peer comparison — placeholder (no peer set configured)",
        "DCF / fair value model — insufficient filing inputs",
        "Historical valuation bands — needs multi-year data",
    ])

    insights.extend([
        label_insight("Bull case assumption: growth re-accelerates, margins hold.", EvidenceType.ASSUMPTION, SourceTier.TIER_4_AI, "valuation_engine", "valuation"),
        label_insight("Base case assumption: current multiples roughly fair.", EvidenceType.ASSUMPTION, SourceTier.TIER_4_AI, "valuation_engine", "valuation"),
        label_insight("Bear case assumption: multiple compression on growth scare.", EvidenceType.ASSUMPTION, SourceTier.TIER_4_AI, "valuation_engine", "valuation"),
    ])

    summary = "Valuation snapshot available from market data." if price else "Insufficient data for valuation view."
    return EngineResult(
        engine_name="valuation",
        summary=summary,
        insights=insights,
        verdict="preliminary_snapshot" if price else "insufficient evidence",
        weak_areas=weak,
    )
