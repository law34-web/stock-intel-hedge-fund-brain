"""
Institutional tracker — extended decision_log.csv with backward compatibility.
"""

import csv
from datetime import datetime
from pathlib import Path
from typing import Optional

DISCLAIMER = "Research-only. Paper-trade-only. Not financial advice."

# Extended schema (preserves legacy columns)
FIELDNAMES = [
    "timestamp",
    "ticker",
    "date",
    "preliminary_rating",
    "confidence_score",
    "data_provider",
    "research_brain",
    "notes",
    "disclaimer",
    # Institutional OS extensions
    "user_query",
    "query_type",
    "ticker_or_asset",
    "price_at_review",
    "initial_decision",
    "revised_decision",
    "data_quality_score",
    "top_weak_area",
    "red_team_verdict",
    "approval_status",
    "human_notes",
    "review_30d",
    "review_90d",
    "review_180d",
    "review_365d",
]


def log_decision(log_path: Path, row: dict) -> None:
    """Append a row, migrating header if needed."""
    log_path.parent.mkdir(parents=True, exist_ok=True)

    existing_rows = []
    existing_fields = []
    if log_path.exists() and log_path.stat().st_size > 0:
        with open(log_path, "r", newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            existing_fields = reader.fieldnames or []
            existing_rows = list(reader)

    # Rewrite with extended header if needed
    if set(FIELDNAMES) - set(existing_fields or []):
        with open(log_path, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=FIELDNAMES, extrasaction="ignore")
            writer.writeheader()
            for old_row in existing_rows:
                writer.writerow(_normalize_row(old_row))
            writer.writerow(_normalize_row(row))
    else:
        with open(log_path, "a", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=FIELDNAMES, extrasaction="ignore")
            if not existing_fields:
                writer.writeheader()
            writer.writerow(_normalize_row(row))


def _normalize_row(row: dict) -> dict:
    normalized = {field: row.get(field, "") for field in FIELDNAMES}
    normalized.setdefault("disclaimer", DISCLAIMER)
    normalized.setdefault("timestamp", datetime.now().isoformat(timespec="seconds"))
    return normalized


def build_tracker_row(
    routing: dict,
    packet,
    legacy_rating: str,
    confidence: int,
    provider: str,
    brain: str,
    challenge: dict,
    data_quality_score: int,
    notes: str,
) -> dict:
    price = None
    if packet:
        price = (packet.data.get("key_metrics") or {}).get("latest_price")

    return {
        "timestamp": datetime.now().isoformat(timespec="seconds"),
        "ticker": packet.ticker if packet else routing.get("primary_ticker", ""),
        "date": packet.date if packet else datetime.now().date().isoformat(),
        "preliminary_rating": legacy_rating,
        "confidence_score": confidence,
        "data_provider": provider,
        "research_brain": brain,
        "notes": notes,
        "disclaimer": DISCLAIMER,
        "user_query": routing.get("raw_input", ""),
        "query_type": routing.get("query_type_label", ""),
        "ticker_or_asset": routing.get("asset_label", ""),
        "price_at_review": price if price is not None else "",
        "initial_decision": challenge.get("initial_decision", ""),
        "revised_decision": challenge.get("revised_decision", ""),
        "data_quality_score": data_quality_score,
        "top_weak_area": (challenge.get("top_10_weak_areas") or [""])[0],
        "red_team_verdict": challenge.get("red_team_verdict", ""),
        "approval_status": challenge.get("approval_status", "DRAFT DECISION"),
        "human_notes": "",
        "review_30d": "",
        "review_90d": "",
        "review_180d": "",
        "review_365d": "",
    }
