"""
Research quality scorecard.

Gives a simple 0–100 confidence score based on normalized key metrics.
This is NOT a buy/sell score — it measures how complete the data packet is.
"""

from providers.data.base_data_provider import DataPacket
from providers.data.metrics_schema import (
    FIELD_WEIGHTS,
    list_missing_fields,
    list_present_fields,
    score_data_completeness,
)


def build_scorecard(packet: DataPacket, gate_result: dict) -> dict:
    """
    Return a scorecard dict with confidence score and breakdown.
    """
    score, breakdown = score_data_completeness(packet.data)
    present = list_present_fields(packet.data)
    missing = list_missing_fields(packet.data)

    # Cap score when almost nothing was fetched
    if len(present) <= 2:
        score = min(score, 20)
    elif not packet.success:
        score = min(score, 50)

    return {
        "confidence_score": score,
        "max_score": sum(FIELD_WEIGHTS.values()),
        "breakdown": breakdown,
        "fields_present": present,
        "fields_missing": missing,
        "field_count": len(present),
        "preliminary_rating": gate_result["rating"],
        "data_provider": packet.data.get("source", packet.provider_name),
        "warning_count": len(packet.warnings),
        "disclaimer": "Research-only. Paper-trade-only. Not financial advice.",
    }
