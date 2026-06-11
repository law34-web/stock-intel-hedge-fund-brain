"""
Quant / Market Structure Engine.
"""

from core.evidence import EvidenceType, SourceTier, label_insight
from engines.base_engine import EngineResult
from providers.data.base_data_provider import DataPacket


def analyze(packet: DataPacket) -> EngineResult:
    km = packet.data.get("key_metrics") or {}
    hist = packet.data.get("price_history_summary") or {}
    insights = []
    weak = []

    price = km.get("latest_price")
    high52 = km.get("fifty_two_week_high")
    low52 = km.get("fifty_two_week_low")

    if price and high52:
        dist_high = ((price - high52) / high52) * 100
        insights.append(
            label_insight(
                f"Distance from 52-week high: {dist_high:.1f}%",
                EvidenceType.MODEL_DERIVED_ESTIMATE,
                SourceTier.TIER_2_MARKET,
                "market_data",
                "quant_market_structure",
            )
        )
        if dist_high > -5:
            insights.append(
                label_insight(
                    "Near 52-week high — bad-entry-price risk elevated.",
                    EvidenceType.INFERENCE,
                    SourceTier.TIER_4_AI,
                    "quant_engine",
                    "quant_market_structure",
                )
            )

    if price and low52:
        dist_low = ((price - low52) / low52) * 100
        insights.append(
            label_insight(
                f"Distance from 52-week low: +{dist_low:.1f}%",
                EvidenceType.MODEL_DERIVED_ESTIMATE,
                SourceTier.TIER_2_MARKET,
                "market_data",
                "quant_market_structure",
            )
        )

    if hist.get("change_pct") is not None:
        insights.append(
            label_insight(
                f"6-month return: {hist['change_pct']}%",
                EvidenceType.SOURCE_BACKED_FACT,
                SourceTier.TIER_2_MARKET,
                "market_data",
                "quant_market_structure",
            )
        )

    weak.extend([
        "1-year return — needs longer history",
        "Volatility / drawdown — needs options or daily vol data",
        "Market regime context — placeholder",
    ])

    return EngineResult(
        engine_name="quant_market_structure",
        summary="Quant snapshot from available price history." if price else "Insufficient price data.",
        insights=insights,
        verdict="snapshot_available" if price else "insufficient evidence",
        weak_areas=weak,
    )
