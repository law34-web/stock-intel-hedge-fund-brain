# Dexter Deep Research Prompt

**Ticker:** AAPL  
**Date:** 2026-06-11  
**Data provider:** openbb

> **Research-only. Paper-trade-only. Not financial advice.**

---

## Your role

You are a hedge fund equity research analyst. Using the data packet below (and your
own knowledge where data is missing), produce a thorough **research-only** memo.

**Do not** give buy/sell/trade commands. **Do not** connect to any brokerage.
All conclusions are for paper-trading thought experiments only.

---

## Data packet (JSON)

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

## Known missing-data warnings

- OpenBB is not installed. Install with: pip install openbb
- Using yfinance fallback (OpenBB not installed).

---

## Required memo sections

Write each section clearly and concisely:

1. **Business overview** — What does the company do? Who are its customers?
2. **Revenue drivers** — What moves the top line? Segment mix?
3. **Margin and profitability quality** — Gross, operating, net margins; trends.
4. **Balance sheet risk** — Debt, liquidity, covenant risk, off-balance-sheet items.
5. **Valuation view** — Multiples vs peers and history; what the market is pricing in.
6. **Competitive position** — Moat, market share, disruption risk.
7. **Management / governance risks** — Incentives, insider activity, board quality.
8. **Tax strategy / effective tax rate** — Only if data is available; flag if not.
9. **Bull case** — Best realistic upside scenario.
10. **Bear case** — Worst realistic downside scenario.
11. **Base case** — Most likely 12–24 month path.
12. **Red flags** — Accounting, legal, competitive, or macro risks.
13. **What the market may be missing** — Variant view.
14. **What would prove the thesis wrong** — Falsification criteria.
15. **Questions a hedge fund analyst would ask management** — At least 5 sharp questions.
16. **Final rating** — Must be exactly one of: PASS | WATCHLIST | INVESTIGATE DEEPER | PAPER TRADE ONLY | INCOMPLETE RESEARCH
17. **Confidence score** — 0–100 (how confident you are in the analysis given available data).
18. **Missing-data warnings** — List anything you could not verify.

---

## Output format

Return a single markdown document with `##` headings for each section.
End with this disclaimer on its own line:

**Research-only. Paper-trade-only. Not financial advice.**
