"""
Build a research data packet markdown file from a DataPacket object.
"""

import json
from pathlib import Path
from typing import Optional

from providers.data.base_data_provider import DataPacket, DISCLAIMER
from providers.data.metrics_schema import KEY_METRIC_FIELDS


def _format_key_metrics_table(key_metrics: dict) -> str:
    lines = ["| Metric | Value |", "|--------|-------|"]
    labels = {
        "latest_price": "Latest price",
        "fifty_two_week_high": "52-week high",
        "fifty_two_week_low": "52-week low",
        "market_cap": "Market cap",
        "trailing_pe": "Trailing P/E",
        "forward_pe": "Forward P/E",
        "revenue_growth": "Revenue growth",
        "profit_margin": "Profit margin",
        "debt_to_equity": "Debt / equity",
        "cash": "Cash",
    }
    for field in KEY_METRIC_FIELDS:
        value = key_metrics.get(field)
        display = _format_value(field, value)
        lines.append(f"| {labels.get(field, field)} | {display} |")
    return "\n".join(lines)


def _format_value(field: str, value) -> str:
    if value is None:
        return "_missing_"
    if field == "market_cap" and isinstance(value, (int, float)):
        if value >= 1_000_000_000_000:
            return f"${value / 1_000_000_000_000:.2f}T"
        if value >= 1_000_000_000:
            return f"${value / 1_000_000_000:.2f}B"
        if value >= 1_000_000:
            return f"${value / 1_000_000:.2f}M"
    if field in ("revenue_growth", "profit_margin", "change_pct") and isinstance(value, (int, float)):
        return f"{value * 100:.2f}%" if abs(value) <= 1 else f"{value:.2f}%"
    if field == "cash" and isinstance(value, (int, float)):
        return _format_value("market_cap", value)
    if isinstance(value, float):
        return f"{value:,.2f}"
    return str(value)


def _format_price_history(summary: dict) -> str:
    if not summary or summary.get("end_price") is None:
        return "_No price history summary available._"

    lines = [
        f"- **Period:** {summary.get('period', 'n/a')}",
        f"- **Range:** {summary.get('start_date', '?')} → {summary.get('end_date', '?')}",
        f"- **Start price:** {_format_value('latest_price', summary.get('start_price'))}",
        f"- **End price:** {_format_value('latest_price', summary.get('end_price'))}",
        f"- **Change:** {_format_value('change_pct', summary.get('change_pct'))}",
        f"- **Period high:** {_format_value('latest_price', summary.get('period_high'))}",
        f"- **Period low:** {_format_value('latest_price', summary.get('period_low'))}",
        f"- **Avg volume:** {_format_value('latest_price', summary.get('avg_volume'))}",
        f"- **Data points:** {summary.get('data_points', 'n/a')}",
    ]
    return "\n".join(lines)


def build_packet_markdown(packet: DataPacket) -> str:
    """Turn a DataPacket into a readable markdown research packet."""
    warnings = "\n".join(f"- ⚠️ {w}" for w in packet.warnings) or "- None"

    key_metrics = packet.data.get("key_metrics") or {}
    price_history = packet.data.get("price_history_summary") or {}
    fields_present = packet.data.get("fields_present") or []
    fields_missing = packet.data.get("fields_missing") or []
    data_source = packet.data.get("source", packet.provider_name)

    metrics_table = _format_key_metrics_table(key_metrics)
    history_block = _format_price_history(price_history)

    present_list = ", ".join(fields_present) if fields_present else "none"
    missing_list = ", ".join(fields_missing) if fields_missing else "none"

    data_block = json.dumps(packet.data, indent=2, default=str)

    return f"""# Research Data Packet: {packet.ticker}

**Date:** {packet.date}  
**Provider:** {data_source}  
**Data fetch success:** {"Yes" if packet.success else "No (placeholder / partial)"}  
**Fields present:** {len(fields_present)}

> **{DISCLAIMER}**

---

## Summary

This packet contains market and fundamental data pulled for **{packet.ticker}**
on **{packet.date}**. Use it as input for deep research (Dexter or another brain).
Do not treat this as a trading signal.

---

## Key metrics

{metrics_table}

---

## Price history summary

{history_block}

---

## Field coverage

**Present:** {present_list}

**Missing:** {missing_list}

---

## Missing-data warnings

{warnings}

---

## Raw data

```json
{data_block}
```

---

> **{DISCLAIMER}**
"""


def save_data_packet(packet: DataPacket, output_dir: Optional[Path] = None) -> Path:
    """Save the packet to data_packets/{ticker}_{date}_research_packet.md"""
    if output_dir is None:
        output_dir = Path("data_packets")

    output_dir.mkdir(parents=True, exist_ok=True)
    filename = f"{packet.ticker}_{packet.date}_research_packet.md"
    path = output_dir / filename
    path.write_text(build_packet_markdown(packet), encoding="utf-8")
    return path
