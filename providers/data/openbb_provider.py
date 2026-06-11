"""
OpenBB data provider — the first (and default) data source.

Tries OpenBB first, then fills gaps with yfinance when key fields are missing.
"""

from datetime import date, timedelta
from typing import Any, Optional

from providers.data import yfinance_provider
from providers.data.base_data_provider import BaseDataProvider, DataPacket
from providers.data.metrics_schema import (
    MIN_FIELDS_FOR_SUCCESS,
    empty_key_metrics,
    empty_price_history_summary,
    list_missing_fields,
    list_present_fields,
    merge_key_metrics,
    safe_float,
)


class OpenBBProvider(BaseDataProvider):
    """Pulls stock and market data through OpenBB, with yfinance fallback."""

    @property
    def name(self) -> str:
        return "openbb"

    def is_available(self) -> bool:
        try:
            import openbb  # noqa: F401
            return True
        except ImportError:
            return False

    def fetch(self, ticker: str) -> DataPacket:
        today = date.today().isoformat()
        packet = DataPacket(
            ticker=ticker.upper(),
            date=today,
            provider_name=self.name,
        )

        if not self.is_available():
            packet.add_warning(
                "OpenBB is not installed. Install with: pip install openbb"
            )
            packet = self._apply_yfinance_fallback(packet, reason="openbb_missing")
            self._finalize_packet(packet)
            return packet

        try:
            packet.data = self._fetch_from_openbb(ticker)
        except Exception as exc:
            packet.add_warning(f"OpenBB data fetch failed: {exc}")
            packet.data = self._empty_packet_data(ticker)

        # Surface internal fetch warnings on the packet
        for warning in packet.data.pop("_fetch_warnings", []):
            packet.add_warning(warning)

        present_before = list_present_fields(packet.data)
        if len(present_before) < MIN_FIELDS_FOR_SUCCESS:
            packet = self._apply_yfinance_fallback(
                packet,
                reason="openbb_insufficient",
            )

        self._finalize_packet(packet)
        return packet

    def _apply_yfinance_fallback(self, packet: DataPacket, reason: str) -> DataPacket:
        """Merge yfinance data when OpenBB is missing or incomplete."""
        if reason == "openbb_missing":
            packet.data = self._empty_packet_data(packet.ticker)

        if not yfinance_provider.is_available():
            packet.add_warning(
                "yfinance fallback unavailable. Install with: pip install yfinance"
            )
            return packet

        yf_data, yf_warnings = yfinance_provider.fetch(packet.ticker)
        for warning in yf_warnings:
            packet.add_warning(warning)

        packet.data["key_metrics"] = merge_key_metrics(
            packet.data.get("key_metrics") or empty_key_metrics(),
            yf_data.get("key_metrics") or {},
        )

        if not packet.data.get("price_history_summary") or not _history_is_usable(
            packet.data.get("price_history_summary")
        ):
            packet.data["price_history_summary"] = yf_data.get(
                "price_history_summary", empty_price_history_summary()
            )

        packet.data.setdefault("raw", {})
        packet.data["raw"]["yfinance"] = yf_data.get("raw", {})

        sources = {packet.data.get("source", "openbb")}
        if yf_data.get("source"):
            sources.add(yf_data["source"])
        packet.data["source"] = "+".join(sorted(s for s in sources if s and s != "placeholder"))
        if not packet.data["source"]:
            packet.data["source"] = "yfinance"

        if reason == "openbb_insufficient":
            packet.add_warning(
                "OpenBB returned incomplete data — yfinance fallback applied."
            )
        elif reason == "openbb_missing":
            packet.add_warning("Using yfinance fallback (OpenBB not installed).")

        return packet

    def _finalize_packet(self, packet: DataPacket) -> None:
        """Set success flag and field inventory based on actual data present."""
        present = list_present_fields(packet.data)
        missing = list_missing_fields(packet.data)

        packet.data["fields_present"] = present
        packet.data["fields_missing"] = missing
        packet.data["field_count"] = len(present)

        packet.success = len(present) >= MIN_FIELDS_FOR_SUCCESS

        if missing:
            packet.add_warning(
                f"Missing fields ({len(missing)}): {', '.join(missing)}"
            )

    def _fetch_from_openbb(self, ticker: str) -> dict:
        """Try OpenBB endpoints and normalize into key_metrics."""
        from openbb import obb

        symbol = ticker.upper()
        warnings: list[str] = []
        key_metrics = empty_key_metrics()
        price_history = empty_price_history_summary()
        raw: dict[str, Any] = {}

        # --- Quote / latest price ---
        quote_data = _try_openbb(
            lambda: obb.equity.price.quote(symbol=symbol),
            "quote",
            warnings,
        )
        if quote_data:
            raw["openbb_quote"] = quote_data
            key_metrics = merge_key_metrics(key_metrics, _metrics_from_quote(quote_data))

        # --- Historical prices (often more reliable than quote) ---
        hist_data = _try_openbb(
            lambda: obb.equity.price.historical(
                symbol=symbol,
                start_date=(date.today() - timedelta(days=183)).isoformat(),
                end_date=date.today().isoformat(),
                interval="1d",
            ),
            "historical",
            warnings,
        )
        if hist_data:
            raw["openbb_historical"] = _truncate_raw(hist_data, max_rows=5)
            hist_metrics, hist_summary = _metrics_from_historical(hist_data)
            key_metrics = merge_key_metrics(key_metrics, hist_metrics)
            if _history_is_usable(hist_summary):
                price_history = hist_summary

        # --- Company profile ---
        profile_data = _try_openbb(
            lambda: obb.equity.profile(symbol=symbol),
            "profile",
            warnings,
        )
        if profile_data:
            raw["openbb_profile"] = profile_data
            key_metrics = merge_key_metrics(key_metrics, _metrics_from_profile(profile_data))

        # --- Fundamental metrics / ratios ---
        metrics_data = _try_openbb(
            lambda: obb.equity.fundamental.metrics(symbol=symbol),
            "metrics",
            warnings,
        )
        if metrics_data:
            raw["openbb_metrics"] = metrics_data
            key_metrics = merge_key_metrics(key_metrics, _metrics_from_fundamentals(metrics_data))

        ratios_data = _try_openbb(
            lambda: obb.equity.fundamental.ratios(symbol=symbol, period="annual", limit=1),
            "ratios",
            warnings,
        )
        if ratios_data:
            raw["openbb_ratios"] = ratios_data
            key_metrics = merge_key_metrics(key_metrics, _metrics_from_fundamentals(ratios_data))

        return {
            "ticker": symbol,
            "source": "openbb",
            "key_metrics": key_metrics,
            "price_history_summary": price_history,
            "raw": raw,
            "_fetch_warnings": warnings,
        }

    def _empty_packet_data(self, ticker: str) -> dict:
        return {
            "ticker": ticker.upper(),
            "source": "placeholder",
            "key_metrics": empty_key_metrics(),
            "price_history_summary": empty_price_history_summary(),
            "raw": {},
            "note": "No live data available yet. Fallback providers may still fill gaps.",
        }


def _history_is_usable(summary: Optional[dict]) -> bool:
    if not summary:
        return False
    return summary.get("end_price") is not None and summary.get("data_points")


def _try_openbb(callable_fn, label: str, warnings: list[str]) -> Optional[Any]:
    try:
        response = callable_fn()
        data = _openbb_to_data(response)
        if data:
            return data
        warnings.append(f"OpenBB {label}: no results returned.")
    except Exception as exc:
        warnings.append(f"OpenBB {label} unavailable: {exc}")
    return None


def _openbb_to_data(response: Any) -> Any:
    """Convert an OpenBB response object to plain Python data."""
    if response is None:
        return None

    if hasattr(response, "to_df"):
        try:
            df = response.to_df()
            if df is not None and not df.empty:
                return df.to_dict(orient="records")
        except Exception:
            pass

    if hasattr(response, "results") and response.results:
        results = response.results
        rows = []
        for item in results:
            if hasattr(item, "model_dump"):
                rows.append(item.model_dump())
            elif hasattr(item, "__dict__"):
                rows.append({k: v for k, v in item.__dict__.items() if not k.startswith("_")})
            else:
                rows.append(item)
        return rows

    if hasattr(response, "to_dict"):
        try:
            return response.to_dict()
        except Exception:
            pass

    if isinstance(response, (dict, list)):
        return response

    return str(response)


def _truncate_raw(data: Any, max_rows: int = 5) -> Any:
    if isinstance(data, list) and len(data) > max_rows:
        return data[:max_rows]
    return data


def _first_row(data: Any) -> dict:
    if isinstance(data, list) and data:
        row = data[0]
        return row if isinstance(row, dict) else {}
    if isinstance(data, dict):
        return data
    return {}


def _find_numeric(row: dict, *keys: str) -> Optional[float]:
    for key in keys:
        for candidate in (key, key.lower(), key.upper()):
            if candidate in row and row[candidate] is not None:
                val = safe_float(row[candidate])
                if val is not None:
                    return val
    return None


def _metrics_from_quote(data: Any) -> dict[str, Any]:
    row = _first_row(data)
    return {
        "latest_price": _find_numeric(
            row, "price", "last", "close", "last_price", "regular_market_price"
        ),
        "fifty_two_week_high": _find_numeric(row, "year_high", "fifty_two_week_high", "52_week_high"),
        "fifty_two_week_low": _find_numeric(row, "year_low", "fifty_two_week_low", "52_week_low"),
        "market_cap": _find_numeric(row, "market_cap", "marketcap"),
    }


def _metrics_from_profile(data: Any) -> dict[str, Any]:
    row = _first_row(data)
    return {
        "market_cap": _find_numeric(row, "market_cap", "marketcap", "mkt_cap"),
    }


def _metrics_from_fundamentals(data: Any) -> dict[str, Any]:
    row = _first_row(data)
    return {
        "trailing_pe": _find_numeric(row, "pe_ratio", "trailing_pe", "price_earnings_ratio", "pe"),
        "forward_pe": _find_numeric(row, "forward_pe", "forward_pe_ratio"),
        "revenue_growth": _find_numeric(row, "revenue_growth", "revenue_growth_rate"),
        "profit_margin": _find_numeric(row, "profit_margin", "net_margin", "net_profit_margin"),
        "debt_to_equity": _find_numeric(row, "debt_to_equity", "debt_equity_ratio"),
        "cash": _find_numeric(row, "cash", "cash_and_equivalents", "total_cash"),
    }


def _metrics_from_historical(data: Any) -> tuple[dict[str, Any], dict[str, Any]]:
    rows = data if isinstance(data, list) else [data] if isinstance(data, dict) else []
    if not rows:
        return {}, empty_price_history_summary()

    # Normalize row keys to lowercase for lookup
    normalized = []
    for row in rows:
        if isinstance(row, dict):
            normalized.append({str(k).lower(): v for k, v in row.items()})

    if not normalized:
        return {}, empty_price_history_summary()

    closes = [
        safe_float(r.get("close") or r.get("adj_close") or r.get("adj close"))
        for r in normalized
    ]
    closes = [c for c in closes if c is not None]
    if not closes:
        return {}, empty_price_history_summary()

    start_price = closes[0]
    end_price = closes[-1]
    change_pct = None
    if start_price and end_price and start_price != 0:
        change_pct = round(((end_price - start_price) / start_price) * 100, 2)

    volumes = [
        safe_float(r.get("volume"))
        for r in normalized
        if r.get("volume") is not None
    ]

    first_row = normalized[0]
    last_row = normalized[-1]

    key_metrics = {
        "latest_price": end_price,
        "fifty_two_week_high": max(closes) if closes else None,
        "fifty_two_week_low": min(closes) if closes else None,
    }

    summary = {
        "period": "6mo",
        "start_date": str(first_row.get("date") or first_row.get("datetime") or ""),
        "end_date": str(last_row.get("date") or last_row.get("datetime") or ""),
        "start_price": start_price,
        "end_price": end_price,
        "change_pct": change_pct,
        "period_high": max(closes),
        "period_low": min(closes),
        "avg_volume": round(sum(volumes) / len(volumes), 2) if volumes else None,
        "data_points": len(closes),
    }

    return key_metrics, summary
