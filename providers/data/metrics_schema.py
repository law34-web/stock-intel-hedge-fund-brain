"""
Shared schema for normalized stock metrics.

All data providers should populate the same `key_metrics` and
`price_history_summary` fields so scoring works consistently.
"""

from typing import Any, Optional

KEY_METRIC_FIELDS = [
    "latest_price",
    "fifty_two_week_high",
    "fifty_two_week_low",
    "market_cap",
    "trailing_pe",
    "forward_pe",
    "revenue_growth",
    "profit_margin",
    "debt_to_equity",
    "cash",
]

# Weights for the research confidence scorecard (must sum to 100).
FIELD_WEIGHTS = {
    "latest_price": 12,
    "fifty_two_week_high": 6,
    "fifty_two_week_low": 6,
    "market_cap": 10,
    "trailing_pe": 10,
    "forward_pe": 8,
    "revenue_growth": 10,
    "profit_margin": 10,
    "debt_to_equity": 10,
    "cash": 8,
    "price_history_summary": 10,
}

MIN_FIELDS_FOR_SUCCESS = 5
MIN_FIELDS_FOR_GOOD_PACKET = 8


def empty_key_metrics() -> dict[str, Any]:
    return {field: None for field in KEY_METRIC_FIELDS}


def empty_price_history_summary() -> dict[str, Any]:
    return {
        "period": None,
        "start_date": None,
        "end_date": None,
        "start_price": None,
        "end_price": None,
        "change_pct": None,
        "period_high": None,
        "period_low": None,
        "avg_volume": None,
        "data_points": None,
    }


def merge_key_metrics(base: dict[str, Any], incoming: dict[str, Any]) -> dict[str, Any]:
    """Fill missing base values from incoming (incoming does not overwrite)."""
    merged = dict(base)
    for field in KEY_METRIC_FIELDS:
        if merged.get(field) is None and incoming.get(field) is not None:
            merged[field] = incoming[field]
    return merged


def is_present(value: Any) -> bool:
    if value is None:
        return False
    if isinstance(value, str) and not value.strip():
        return False
    return True


def count_present_fields(data: dict[str, Any]) -> int:
    key_metrics = data.get("key_metrics") or {}
    count = sum(1 for field in KEY_METRIC_FIELDS if is_present(key_metrics.get(field)))
    history = data.get("price_history_summary") or {}
    if is_present(history.get("end_price")) and is_present(history.get("data_points")):
        count += 1  # counts toward price_history_summary weight, not key_metrics list
    return count


def list_present_fields(data: dict[str, Any]) -> list[str]:
    key_metrics = data.get("key_metrics") or {}
    present = [f for f in KEY_METRIC_FIELDS if is_present(key_metrics.get(f))]
    history = data.get("price_history_summary") or {}
    if is_present(history.get("end_price")) and is_present(history.get("data_points")):
        present.append("price_history_summary")
    return present


def list_missing_fields(data: dict[str, Any]) -> list[str]:
    key_metrics = data.get("key_metrics") or {}
    missing = [f for f in KEY_METRIC_FIELDS if not is_present(key_metrics.get(f))]
    history = data.get("price_history_summary") or {}
    if not (is_present(history.get("end_price")) and is_present(history.get("data_points"))):
        missing.append("price_history_summary")
    return missing


def score_data_completeness(data: dict[str, Any]) -> tuple[int, dict[str, int]]:
    """Return (total_score, per-field breakdown)."""
    key_metrics = data.get("key_metrics") or {}
    history = data.get("price_history_summary") or {}
    breakdown: dict[str, int] = {}
    score = 0

    for field, weight in FIELD_WEIGHTS.items():
        if field == "price_history_summary":
            earned = (
                weight
                if is_present(history.get("end_price")) and is_present(history.get("data_points"))
                else 0
            )
        else:
            earned = weight if is_present(key_metrics.get(field)) else 0
        breakdown[field] = earned
        score += earned

    return score, breakdown


def safe_float(value: Any) -> Optional[float]:
    if value is None:
        return None
    try:
        return float(value)
    except (TypeError, ValueError):
        return None
