"""
yfinance fallback data provider.

Used when OpenBB does not return enough detail. Free and research-only.
"""

from datetime import date, timedelta
from typing import Any

from providers.data.metrics_schema import (
    empty_key_metrics,
    empty_price_history_summary,
    safe_float,
)


def is_available() -> bool:
    try:
        import yfinance  # noqa: F401
        return True
    except ImportError:
        return False


def fetch(ticker: str) -> tuple[dict[str, Any], list[str]]:
    """
    Fetch normalized metrics via yfinance.

    Returns (data_dict, warnings).
    """
    warnings: list[str] = []
    symbol = ticker.upper()

    if not is_available():
        warnings.append("yfinance is not installed. Install with: pip install yfinance")
        return _empty_result(symbol), warnings

    try:
        import yfinance as yf

        stock = yf.Ticker(symbol)
        info = stock.info or {}
        key_metrics = _extract_key_metrics(info)
        price_history, hist_warnings = _extract_price_history(stock)
        warnings.extend(hist_warnings)

        if not any(v is not None for v in key_metrics.values()):
            warnings.append("yfinance returned no usable key metrics for this ticker.")

        return {
            "ticker": symbol,
            "source": "yfinance",
            "key_metrics": key_metrics,
            "price_history_summary": price_history,
            "raw": {"yfinance_info_keys": sorted(info.keys()) if info else []},
        }, warnings

    except Exception as exc:
        warnings.append(f"yfinance fetch failed: {exc}")
        return _empty_result(symbol), warnings


def _empty_result(symbol: str) -> dict[str, Any]:
    return {
        "ticker": symbol,
        "source": "yfinance",
        "key_metrics": empty_key_metrics(),
        "price_history_summary": empty_price_history_summary(),
        "raw": {},
    }


def _extract_key_metrics(info: dict) -> dict[str, Any]:
    """Map yfinance info fields to our normalized schema."""
    latest = safe_float(
        info.get("currentPrice")
        or info.get("regularMarketPrice")
        or info.get("previousClose")
    )
    return {
        "latest_price": latest,
        "fifty_two_week_high": safe_float(info.get("fiftyTwoWeekHigh")),
        "fifty_two_week_low": safe_float(info.get("fiftyTwoWeekLow")),
        "market_cap": safe_float(info.get("marketCap")),
        "trailing_pe": safe_float(info.get("trailingPE")),
        "forward_pe": safe_float(info.get("forwardPE")),
        "revenue_growth": safe_float(info.get("revenueGrowth")),
        "profit_margin": safe_float(info.get("profitMargins")),
        "debt_to_equity": safe_float(info.get("debtToEquity")),
        "cash": safe_float(info.get("totalCash")),
    }


def _extract_price_history(stock: Any) -> tuple[dict[str, Any], list[str]]:
    """Build a 6-month price history summary."""
    warnings: list[str] = []
    summary = empty_price_history_summary()

    try:
        end = date.today()
        start = end - timedelta(days=183)
        hist = stock.history(start=start.isoformat(), end=end.isoformat(), auto_adjust=True)

        if hist is None or hist.empty:
            warnings.append("yfinance price history unavailable.")
            return summary, warnings

        closes = hist["Close"].dropna()
        volumes = hist["Volume"].dropna() if "Volume" in hist.columns else None

        start_price = safe_float(closes.iloc[0])
        end_price = safe_float(closes.iloc[-1])
        change_pct = None
        if start_price and end_price and start_price != 0:
            change_pct = round(((end_price - start_price) / start_price) * 100, 2)

        summary = {
            "period": "6mo",
            "start_date": str(closes.index[0].date()),
            "end_date": str(closes.index[-1].date()),
            "start_price": start_price,
            "end_price": end_price,
            "change_pct": change_pct,
            "period_high": safe_float(closes.max()),
            "period_low": safe_float(closes.min()),
            "avg_volume": safe_float(volumes.mean()) if volumes is not None and not volumes.empty else None,
            "data_points": len(closes),
        }
    except Exception as exc:
        warnings.append(f"yfinance price history failed: {exc}")

    return summary, warnings
