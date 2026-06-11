"""
Simple research-only risk gate.

This does NOT block trades (there is no brokerage). It assigns a preliminary
rating based on how complete the normalized data packet is.
"""

from providers.data.base_data_provider import DataPacket
from providers.data.metrics_schema import (
    MIN_FIELDS_FOR_GOOD_PACKET,
    MIN_FIELDS_FOR_SUCCESS,
    list_missing_fields,
    list_present_fields,
)

VALID_RATINGS = [
    "PASS",
    "WATCHLIST",
    "INVESTIGATE DEEPER",
    "PAPER TRADE ONLY",
    "INCOMPLETE RESEARCH",
]


def apply_risk_gate(packet: DataPacket) -> dict:
    """
    Return a simple gate result with rating, reason, and flags.

    Rules (based on normalized key_metrics + price history):
    - Fewer than 3 fields       → INCOMPLETE RESEARCH
    - 3–4 fields                → INVESTIGATE DEEPER
    - 5–7 fields                → WATCHLIST
    - 8+ fields with price      → PAPER TRADE ONLY (research-only default)
    """
    flags: list[str] = []
    present = list_present_fields(packet.data)
    missing = list_missing_fields(packet.data)
    field_count = len(present)
    has_price = "latest_price" in present

    if field_count < 3:
        rating = "INCOMPLETE RESEARCH"
        reason = "Too little data to form a view. Check OpenBB/yfinance setup."
        flags.append("heavy_missing_data")
    elif field_count < MIN_FIELDS_FOR_SUCCESS:
        rating = "INVESTIGATE DEEPER"
        reason = "Data is thin. Manual research required before any paper-trade idea."
        flags.append("partial_data")
    elif field_count < MIN_FIELDS_FOR_GOOD_PACKET or not has_price:
        rating = "WATCHLIST"
        reason = "Some key data points are still missing. Worth tracking, not acting on yet."
        flags.append("some_missing_data")
    else:
        rating = "PAPER TRADE ONLY"
        reason = (
            "Data packet looks usable for research. "
            "Any hypothetical position must stay on paper only."
        )

    return {
        "rating": rating,
        "reason": reason,
        "flags": flags,
        "fields_present": present,
        "fields_missing": missing,
        "field_count": field_count,
        "missing_field_count": len(missing),
        "research_only": True,
        "disclaimer": "Research-only. Paper-trade-only. Not financial advice.",
    }
