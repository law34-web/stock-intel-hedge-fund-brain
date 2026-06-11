# Dexter Deep Research Prompt

**Ticker:** VOO  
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

## Known missing-data warnings

- OpenBB is not installed. Install with: pip install openbb
- Using yfinance fallback (OpenBB not installed).
- Missing fields (6): market_cap, forward_pe, revenue_growth, profit_margin, debt_to_equity, cash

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
