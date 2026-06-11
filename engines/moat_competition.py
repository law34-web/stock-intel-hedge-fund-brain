"""
Moat / Competition Engine.
"""

from core.evidence import EvidenceType, SourceTier, label_insight
from engines.base_engine import EngineResult
from providers.data.base_data_provider import DataPacket


def analyze(packet: DataPacket) -> EngineResult:
    km = packet.data.get("key_metrics") or {}
    insights = []
    weak = []

    margin = km.get("profit_margin")
    growth = km.get("revenue_growth")

    if margin is not None and margin > 0.15:
        insights.append(
            label_insight(
                "High profit margin may indicate pricing power or cost advantage — preliminary moat signal.",
                EvidenceType.INFERENCE,
                SourceTier.TIER_4_AI,
                "moat_engine",
                "moat_competition",
            )
        )
    elif margin is not None:
        insights.append(
            label_insight(
                "Lower margins — competitive pressure possible; needs segment-level review.",
                EvidenceType.INFERENCE,
                SourceTier.TIER_4_AI,
                "moat_engine",
                "moat_competition",
            )
        )

    if growth is not None and growth > 0.1:
        insights.append(
            label_insight(
                "Solid revenue growth — moat may be strengthening if margins hold.",
                EvidenceType.INFERENCE,
                SourceTier.TIER_4_AI,
                "moat_engine",
                "moat_competition",
            )
        )

    for item in [
        "switching costs", "network effects", "brand strength",
        "regulatory advantage", "distribution advantage", "disruption risk",
    ]:
        weak.append(f"{item} — needs qualitative filing/transcript review")

    return EngineResult(
        engine_name="moat_competition",
        summary="Preliminary moat view from margins/growth only.",
        insights=insights,
        verdict="preliminary_inference",
        weak_areas=weak,
    )
