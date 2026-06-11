# Research Data Packet: VOO

**Date:** 2026-06-11  
**Provider:** yfinance  
**Data fetch success:** Yes  
**Fields present:** 5

> **Research-only. Paper-trade-only. Not financial advice.**

---

## Summary

This packet contains market and fundamental data pulled for **VOO**
on **2026-06-11**. Use it as input for deep research (Dexter or another brain).
Do not treat this as a trading signal.

---

## Key metrics

| Metric | Value |
|--------|-------|
| Latest price | 669.60 |
| 52-week high | 699.15 |
| 52-week low | 545.75 |
| Market cap | _missing_ |
| Trailing P/E | 27.39 |
| Forward P/E | _missing_ |
| Revenue growth | _missing_ |
| Profit margin | _missing_ |
| Debt / equity | _missing_ |
| Cash | _missing_ |

---

## Price history summary

- **Period:** 6mo
- **Range:** 2025-12-10 → 2026-06-10
- **Start price:** 628.39
- **End price:** 667.05
- **Change:** 6.15%
- **Period high:** 698.26
- **Period low:** 580.93
- **Avg volume:** 9,698,100.80
- **Data points:** 125

---

## Field coverage

**Present:** latest_price, fifty_two_week_high, fifty_two_week_low, trailing_pe, price_history_summary

**Missing:** market_cap, forward_pe, revenue_growth, profit_margin, debt_to_equity, cash

---

## Missing-data warnings

- ⚠️ OpenBB is not installed. Install with: pip install openbb
- ⚠️ Using yfinance fallback (OpenBB not installed).
- ⚠️ Missing fields (6): market_cap, forward_pe, revenue_growth, profit_margin, debt_to_equity, cash

---

## Raw data

```json
{
  "ticker": "VOO",
  "source": "yfinance",
  "key_metrics": {
    "latest_price": 669.6,
    "fifty_two_week_high": 699.15,
    "fifty_two_week_low": 545.75,
    "market_cap": null,
    "trailing_pe": 27.38867,
    "forward_pe": null,
    "revenue_growth": null,
    "profit_margin": null,
    "debt_to_equity": null,
    "cash": null
  },
  "price_history_summary": {
    "period": "6mo",
    "start_date": "2025-12-10",
    "end_date": "2026-06-10",
    "start_price": 628.3923950195312,
    "end_price": 667.0499877929688,
    "change_pct": 6.15,
    "period_high": 698.260009765625,
    "period_low": 580.9299926757812,
    "avg_volume": 9698100.8,
    "data_points": 125
  },
  "raw": {
    "yfinance": {
      "yfinance_info_keys": [
        "allTimeHigh",
        "allTimeLow",
        "ask",
        "askSize",
        "averageDailyVolume10Day",
        "averageDailyVolume3Month",
        "averageVolume",
        "averageVolume10days",
        "beta3Year",
        "bid",
        "bidSize",
        "bookValue",
        "category",
        "companyOfficers",
        "corporateActions",
        "cryptoTradeable",
        "currency",
        "customPriceAlertConfidence",
        "dayHigh",
        "dayLow",
        "dividendYield",
        "epsTrailingTwelveMonths",
        "esgPopulated",
        "exchange",
        "exchangeDataDelayedBy",
        "exchangeTimezoneName",
        "exchangeTimezoneShortName",
        "executiveTeam",
        "fiftyDayAverage",
        "fiftyDayAverageChange",
        "fiftyDayAverageChangePercent",
        "fiftyTwoWeekChangePercent",
        "fiftyTwoWeekHigh",
        "fiftyTwoWeekHighChange",
        "fiftyTwoWeekHighChangePercent",
        "fiftyTwoWeekLow",
        "fiftyTwoWeekLowChange",
        "fiftyTwoWeekLowChangePercent",
        "fiftyTwoWeekRange",
        "financialCurrency",
        "firstTradeDateMilliseconds",
        "fiveYearAverageReturn",
        "fullExchangeName",
        "fundFamily",
        "fundInceptionDate",
        "gmtOffSetMilliseconds",
        "hasPrePostMarketData",
        "language",
        "legalType",
        "longBusinessSummary",
        "longName",
        "market",
        "marketState",
        "maxAge",
        "messageBoardId",
        "navPrice",
        "netAssets",
        "netExpenseRatio",
        "open",
        "phone",
        "previousClose",
        "priceHint",
        "priceToBook",
        "quoteSourceName",
        "quoteType",
        "region",
        "regularMarketChange",
        "regularMarketChangePercent",
        "regularMarketDayHigh",
        "regularMarketDayLow",
        "regularMarketDayRange",
        "regularMarketOpen",
        "regularMarketPreviousClose",
        "regularMarketPrice",
        "regularMarketTime",
        "regularMarketVolume",
        "shortName",
        "sourceInterval",
        "symbol",
        "threeYearAverageReturn",
        "totalAssets",
        "tradeable",
        "trailingAnnualDividendRate",
        "trailingAnnualDividendYield",
        "trailingPE",
        "trailingPegRatio",
        "trailingThreeMonthNavReturns",
        "trailingThreeMonthReturns",
        "triggerable",
        "twoHundredDayAverage",
        "twoHundredDayAverageChange",
        "twoHundredDayAverageChangePercent",
        "typeDisp",
        "volume",
        "yield",
        "ytdReturn"
      ]
    }
  },
  "note": "No live data available yet. Fallback providers may still fill gaps.",
  "fields_present": [
    "latest_price",
    "fifty_two_week_high",
    "fifty_two_week_low",
    "trailing_pe",
    "price_history_summary"
  ],
  "fields_missing": [
    "market_cap",
    "forward_pe",
    "revenue_growth",
    "profit_margin",
    "debt_to_equity",
    "cash"
  ],
  "field_count": 5
}
```

---

> **Research-only. Paper-trade-only. Not financial advice.**
