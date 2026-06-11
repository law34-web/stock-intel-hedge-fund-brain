# Research Data Packet: AAPL

**Date:** 2026-06-11  
**Provider:** yfinance  
**Data fetch success:** Yes  
**Fields present:** 11

> **Research-only. Paper-trade-only. Not financial advice.**

---

## Summary

This packet contains market and fundamental data pulled for **AAPL**
on **2026-06-11**. Use it as input for deep research (Dexter or another brain).
Do not treat this as a trading signal.

---

## Key metrics

| Metric | Value |
|--------|-------|
| Latest price | 291.67 |
| 52-week high | 317.40 |
| 52-week low | 195.07 |
| Market cap | $4.28T |
| Trailing P/E | 35.35 |
| Forward P/E | 30.40 |
| Revenue growth | 16.60% |
| Profit margin | 27.15% |
| Debt / equity | 79.55 |
| Cash | $68.51B |

---

## Price history summary

- **Period:** 6mo
- **Range:** 2025-12-10 → 2026-06-10
- **Start price:** 278.26
- **End price:** 291.58
- **Change:** 4.79%
- **Period high:** 315.20
- **Period low:** 246.24
- **Avg volume:** 47,135,509.60
- **Data points:** 125

---

## Field coverage

**Present:** latest_price, fifty_two_week_high, fifty_two_week_low, market_cap, trailing_pe, forward_pe, revenue_growth, profit_margin, debt_to_equity, cash, price_history_summary

**Missing:** none

---

## Missing-data warnings

- ⚠️ OpenBB is not installed. Install with: pip install openbb
- ⚠️ Using yfinance fallback (OpenBB not installed).

---

## Raw data

```json
{
  "ticker": "AAPL",
  "source": "yfinance",
  "key_metrics": {
    "latest_price": 291.67,
    "fifty_two_week_high": 317.4,
    "fifty_two_week_low": 195.07,
    "market_cap": 4283861303296.0,
    "trailing_pe": 35.353943,
    "forward_pe": 30.397871,
    "revenue_growth": 0.166,
    "profit_margin": 0.27152002,
    "debt_to_equity": 79.548,
    "cash": 68507000832.0
  },
  "price_history_summary": {
    "period": "6mo",
    "start_date": "2025-12-10",
    "end_date": "2026-06-10",
    "start_price": 278.26300048828125,
    "end_price": 291.5799865722656,
    "change_pct": 4.79,
    "period_high": 315.20001220703125,
    "period_low": 246.2425079345703,
    "avg_volume": 47135509.6,
    "data_points": 125
  },
  "raw": {
    "yfinance": {
      "yfinance_info_keys": [
        "52WeekChange",
        "SandP52WeekChange",
        "address1",
        "allTimeHigh",
        "allTimeLow",
        "ask",
        "askSize",
        "auditRisk",
        "averageAnalystRating",
        "averageDailyVolume10Day",
        "averageDailyVolume3Month",
        "averageVolume",
        "averageVolume10days",
        "beta",
        "bid",
        "bidSize",
        "boardRisk",
        "bookValue",
        "city",
        "companyOfficers",
        "compensationAsOfEpochDate",
        "compensationRisk",
        "corporateActions",
        "country",
        "cryptoTradeable",
        "currency",
        "currentPrice",
        "currentRatio",
        "customPriceAlertConfidence",
        "dateShortInterest",
        "dayHigh",
        "dayLow",
        "debtToEquity",
        "displayName",
        "dividendDate",
        "dividendRate",
        "dividendYield",
        "earningsCallTimestampEnd",
        "earningsCallTimestampStart",
        "earningsGrowth",
        "earningsQuarterlyGrowth",
        "earningsTimestamp",
        "earningsTimestampEnd",
        "earningsTimestampStart",
        "ebitda",
        "ebitdaMargins",
        "enterpriseToEbitda",
        "enterpriseToRevenue",
        "enterpriseValue",
        "epsCurrentYear",
        "epsForward",
        "epsTrailingTwelveMonths",
        "esgPopulated",
        "exDividendDate",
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
        "fiveYearAvgDividendYield",
        "floatShares",
        "forwardEps",
        "forwardPE",
        "freeCashflow",
        "fullExchangeName",
        "fullTimeEmployees",
        "gmtOffSetMilliseconds",
        "governanceEpochDate",
        "grossMargins",
        "grossProfits",
        "hasPrePostMarketData",
        "heldPercentInsiders",
        "heldPercentInstitutions",
        "impliedSharesOutstanding",
        "industry",
        "industryDisp",
        "industryKey",
        "irWebsite",
        "isEarningsDateEstimate",
        "language",
        "lastDividendDate",
        "lastDividendValue",
        "lastFiscalYearEnd",
        "lastSplitDate",
        "lastSplitFactor",
        "longBusinessSummary",
        "longName",
        "market",
        "marketCap",
        "marketState",
        "maxAge",
        "messageBoardId",
        "mostRecentQuarter",
        "netIncomeToCommon",
        "nextFiscalYearEnd",
        "nonDilutedMarketCap",
        "numberOfAnalystOpinions",
        "open",
        "operatingCashflow",
        "operatingMargins",
        "overallRisk",
        "payoutRatio",
        "pegRatio",
        "phone",
        "previousClose",
        "priceEpsCurrentYear",
        "priceHint",
        "priceToBook",
        "priceToSalesTrailing12Months",
        "profitMargins",
        "quickRatio",
        "quoteSourceName",
        "quoteType",
        "recommendationKey",
        "recommendationMean",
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
        "returnOnAssets",
        "returnOnEquity",
        "revenueGrowth",
        "revenuePerShare",
        "sector",
        "sectorDisp",
        "sectorKey",
        "shareHolderRightsRisk",
        "sharesOutstanding",
        "sharesPercentSharesOut",
        "sharesShort",
        "sharesShortPreviousMonthDate",
        "sharesShortPriorMonth",
        "shortName",
        "shortPercentOfFloat",
        "shortRatio",
        "sourceInterval",
        "state",
        "symbol",
        "targetHighPrice",
        "targetLowPrice",
        "targetMeanPrice",
        "targetMedianPrice",
        "totalCash",
        "totalCashPerShare",
        "totalDebt",
        "totalRevenue",
        "tradeable",
        "trailingAnnualDividendRate",
        "trailingAnnualDividendYield",
        "trailingEps",
        "trailingPE",
        "trailingPegRatio",
        "triggerable",
        "twoHundredDayAverage",
        "twoHundredDayAverageChange",
        "twoHundredDayAverageChangePercent",
        "typeDisp",
        "volume",
        "website",
        "zip"
      ]
    }
  },
  "note": "No live data available yet. Fallback providers may still fill gaps.",
  "fields_present": [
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
    "price_history_summary"
  ],
  "fields_missing": [],
  "field_count": 11
}
```

---

> **Research-only. Paper-trade-only. Not financial advice.**
