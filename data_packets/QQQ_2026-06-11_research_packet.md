# Research Data Packet: QQQ

**Date:** 2026-06-11  
**Provider:** yfinance  
**Data fetch success:** Yes  
**Fields present:** 5

> **Research-only. Paper-trade-only. Not financial advice.**

---

## Summary

This packet contains market and fundamental data pulled for **QQQ**
on **2026-06-11**. Use it as input for deep research (Dexter or another brain).
Do not treat this as a trading signal.

---

## Key metrics

| Metric | Value |
|--------|-------|
| Latest price | 701.22 |
| 52-week high | 748.65 |
| 52-week low | 523.65 |
| Market cap | _missing_ |
| Trailing P/E | 31.29 |
| Forward P/E | _missing_ |
| Revenue growth | _missing_ |
| Profit margin | _missing_ |
| Debt / equity | _missing_ |
| Cash | _missing_ |

---

## Price history summary

- **Period:** 6mo
- **Range:** 2025-12-10 → 2026-06-10
- **Start price:** 626.01
- **End price:** 693.69
- **Change:** 10.81%
- **Period high:** 746.16
- **Period low:** 558.28
- **Avg volume:** 55,327,059.20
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
  "ticker": "QQQ",
  "source": "yfinance",
  "key_metrics": {
    "latest_price": 701.22,
    "fifty_two_week_high": 748.65,
    "fifty_two_week_low": 523.65,
    "market_cap": null,
    "trailing_pe": 31.293694,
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
    "start_price": 626.0130615234375,
    "end_price": 693.6900024414062,
    "change_pct": 10.81,
    "period_high": 746.1599731445312,
    "period_low": 558.280029296875,
    "avg_volume": 55327059.2,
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
        "sharesOutstanding",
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
