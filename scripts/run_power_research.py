from pathlib import Path
from datetime import datetime
import csv
import re
import math

try:
    import yfinance as yf
except Exception:
    yf = None

ROOT = Path.cwd()
for folder in [
    "final_memos",
    "research_outputs",
    "data_packets",
    "tracker",
    "documents_to_review",
    "document_outputs",
    "prospectus_reviews",
]:
    (ROOT / folder).mkdir(exist_ok=True)

TODAY = datetime.now().strftime("%Y-%m-%d")

ETF_TICKERS = {
    "VOO", "VTI", "QQQ", "SPY", "IVV", "SCHD", "DIA", "IWM",
    "VT", "VEA", "VWO", "BND", "AGG", "XLK", "XLF", "XLV"
}

def classify_query(q: str):
    q_clean = q.strip()
    q_low = q_clean.lower()

    if any(x in q_low for x in ["compare", " vs ", " versus "]):
        return "COMPARISON"

    if any(x in q_low for x in ["prospectus", "s-1", "10-k", "10-q", "filing", "annual report", "offering memo"]):
        return "PROSPECTUS_OR_FILING_REVIEW"

    if any(x in q_low for x in ["forensic", "playing games", "accounting", "fraud", "earnings quality", "cash flow"]):
        return "FORENSIC_ACCOUNTING_REVIEW"

    if "tax" in q_low:
        return "TAX_STRATEGY_REVIEW"

    ticker = extract_ticker(q_clean)
    if ticker in ETF_TICKERS:
        return "ETF_OR_INDEX_FUND"

    if ticker:
        return "SINGLE_STOCK"

    return "GENERAL_INVESTMENT_QUESTION"

def extract_ticker(q: str):
    tokens = re.findall(r"\b[A-Z]{1,5}\b", q.upper())
    ignore = {"THE", "AND", "FOR", "WITH", "THIS", "LIKE", "BUY", "SELL", "HOLD", "ETF"}
    tokens = [t for t in tokens if t not in ignore]
    return tokens[0] if tokens else None

def safe_num(x):
    try:
        if x is None:
            return None
        if isinstance(x, float) and math.isnan(x):
            return None
        return x
    except Exception:
        return None

def pct(x):
    if x is None:
        return "N/A"
    try:
        return f"{x * 100:.2f}%"
    except Exception:
        return "N/A"

def money(x):
    if x is None:
        return "N/A"
    try:
        x = float(x)
        if abs(x) >= 1_000_000_000_000:
            return f"${x/1_000_000_000_000:.2f}T"
        if abs(x) >= 1_000_000_000:
            return f"${x/1_000_000_000:.2f}B"
        if abs(x) >= 1_000_000:
            return f"${x/1_000_000:.2f}M"
        return f"${x:,.2f}"
    except Exception:
        return str(x)

def fetch_yfinance_packet(ticker: str):
    packet = {
        "ticker": ticker,
        "source": "yfinance",
        "fields": {},
        "warnings": [],
        "history_summary": {},
    }

    if yf is None:
        packet["warnings"].append("yfinance is not installed.")
        return packet

    try:
        tk = yf.Ticker(ticker)
        info = tk.info or {}
    except Exception as e:
        packet["warnings"].append(f"Could not fetch yfinance info: {e}")
        info = {}

    field_map = {
        "shortName": "name",
        "quoteType": "quote_type",
        "currentPrice": "current_price",
        "regularMarketPrice": "regular_market_price",
        "fiftyTwoWeekHigh": "52_week_high",
        "fiftyTwoWeekLow": "52_week_low",
        "marketCap": "market_cap",
        "trailingPE": "trailing_pe",
        "forwardPE": "forward_pe",
        "priceToBook": "price_to_book",
        "profitMargins": "profit_margin",
        "grossMargins": "gross_margin",
        "operatingMargins": "operating_margin",
        "revenueGrowth": "revenue_growth",
        "earningsGrowth": "earnings_growth",
        "totalCash": "total_cash",
        "totalDebt": "total_debt",
        "debtToEquity": "debt_to_equity",
        "freeCashflow": "free_cash_flow",
        "operatingCashflow": "operating_cash_flow",
        "sharesOutstanding": "shares_outstanding",
        "enterpriseValue": "enterprise_value",
        "dividendYield": "dividend_yield",
        "expenseRatio": "expense_ratio",
        "category": "fund_category",
    }

    for src, dest in field_map.items():
        packet["fields"][dest] = safe_num(info.get(src))

    try:
        hist = tk.history(period="1y")
        if hist is not None and len(hist) > 0:
            close = hist["Close"].dropna()
            if len(close) > 0:
                start = float(close.iloc[0])
                end = float(close.iloc[-1])
                high = float(close.max())
                low = float(close.min())
                six_month_close = float(close.iloc[max(0, len(close)-126)])
                packet["history_summary"] = {
                    "one_year_return": (end / start - 1) if start else None,
                    "six_month_return": (end / six_month_close - 1) if six_month_close else None,
                    "one_year_high": high,
                    "one_year_low": low,
                    "distance_from_high": (end / high - 1) if high else None,
                    "distance_from_low": (end / low - 1) if low else None,
                }
    except Exception as e:
        packet["warnings"].append(f"Could not fetch price history: {e}")

    return packet

def data_quality(packet):
    important = [
        "current_price", "regular_market_price", "52_week_high", "52_week_low",
        "market_cap", "trailing_pe", "forward_pe", "profit_margin",
        "revenue_growth", "total_cash", "total_debt", "free_cash_flow",
        "operating_cash_flow", "shares_outstanding"
    ]
    present = 0
    for k in important:
        if packet["fields"].get(k) is not None:
            present += 1
    score = round((present / len(important)) * 100)
    return score, present, len(important)

def decision_logic(query_type, packet, dq_score):
    f = packet["fields"]
    h = packet["history_summary"]

    current_price = f.get("current_price") or f.get("regular_market_price")
    pe = f.get("trailing_pe") or f.get("forward_pe")
    debt_to_equity = f.get("debt_to_equity")
    profit_margin = f.get("profit_margin")
    revenue_growth = f.get("revenue_growth")
    distance_high = h.get("distance_from_high")

    if dq_score < 35:
        return "INCOMPLETE RESEARCH", 30, "Data quality is too weak to support a high-conviction research label."

    if query_type == "ETF_OR_INDEX_FUND":
        return "DCA OK", min(80, dq_score), "Broad ETF/index-fund style review. DCA may be suitable depending on your allocation and time horizon."

    if query_type in ["FORENSIC_ACCOUNTING_REVIEW", "TAX_STRATEGY_REVIEW", "PROSPECTUS_OR_FILING_REVIEW"]:
        return "INCOMPLETE RESEARCH", min(65, dq_score), "Specialized review requires SEC filings or source documents before trusting a conclusion."

    red_flags = []
    positives = []

    if pe is not None and pe > 35:
        red_flags.append("valuation multiple appears elevated")
    if distance_high is not None and distance_high > -0.08:
        red_flags.append("price is close to one-year high")
    if debt_to_equity is not None and debt_to_equity > 150:
        red_flags.append("debt/equity may be high")
    if profit_margin is not None and profit_margin > 0.15:
        positives.append("profit margin appears strong")
    if revenue_growth is not None and revenue_growth > 0.05:
        positives.append("revenue growth appears positive")
    if f.get("free_cash_flow") is not None and f.get("free_cash_flow") > 0:
        positives.append("free cash flow appears positive")

    if len(red_flags) >= 2:
        return "WAIT FOR BETTER PRICE", min(72, dq_score), "Good asset may still be a bad entry if valuation/price setup is stretched."

    if len(positives) >= 2 and len(red_flags) == 0:
        return "BUY CANDIDATE", min(78, dq_score), "Available data supports a research-only buy candidate label, subject to deeper filing review."

    return "WAIT FOR BETTER PRICE", min(70, dq_score), "Mixed evidence. More research needed before a stronger label."

def build_report(query, query_type, ticker, packet):
    dq_score, present, total = data_quality(packet)
    decision, confidence, reason = decision_logic(query_type, packet, dq_score)

    f = packet["fields"]
    h = packet["history_summary"]

    current_price = f.get("current_price") or f.get("regular_market_price")

    report = f"""# Institutional Research Report — {query}

**Date:** {TODAY}  
**Research-only. Paper-trade-only. Not financial advice.**

---

## 1. Executive Summary

**Query:** {query}  
**Query Type:** {query_type}  
**Asset / Company Identified:** {ticker or "Unknown"}  
**AI Research Decision:** **{decision}**  
**Confidence Score:** **{confidence}/100**

**Plain-English conclusion:**  
{reason}

This is not a real-money trade instruction. This is a research label for your tracker.

---

## 2. Source Map

| Source | Tier | Use |
|---|---:|---|
| yfinance | Tier 2 | Market data / basic company data |
| OpenBB | Tier 2 | Placeholder / existing project data source |
| SEC filings | Tier 0 | Not yet connected in this manual runner |
| AI interpretation | Tier 4 | Clearly marked as inference |

**Evidence discipline:**  
- Source-backed facts are only the available market-data fields.
- Any accounting, tax, or governance interpretation is preliminary.
- Missing SEC filings lower confidence.

---

## 3. Data Quality Score

**Score:** {dq_score}/100 **Fields present:** {present}/{total}

**Warnings:**  
{chr(10).join("- " + w for w in packet.get("warnings", [])) if packet.get("warnings") else "- No major fetch warnings."}

---

## 4. Data Snapshot

| Metric | Value |
|---|---:|
| Current Price | {money(current_price)} |
| 52-Week High | {money(f.get("52_week_high"))} |
| 52-Week Low | {money(f.get("52_week_low"))} |
| Market Cap | {money(f.get("market_cap"))} |
| Trailing P/E | {f.get("trailing_pe") or "N/A"} |
| Forward P/E | {f.get("forward_pe") or "N/A"} |
| Price/Book | {f.get("price_to_book") or "N/A"} |
| Revenue Growth | {pct(f.get("revenue_growth"))} |
| Profit Margin | {pct(f.get("profit_margin"))} |
| Gross Margin | {pct(f.get("gross_margin"))} |
| Operating Margin | {pct(f.get("operating_margin"))} |
| Total Cash | {money(f.get("total_cash"))} |
| Total Debt | {money(f.get("total_debt"))} |
| Debt/Equity | {f.get("debt_to_equity") or "N/A"} |
| Free Cash Flow | {money(f.get("free_cash_flow"))} |
| Operating Cash Flow | {money(f.get("operating_cash_flow"))} |

---

## 5. Business Reality

Preliminary company/fund identification comes from market data only.

**Needs deeper review:**  
- Actual business model from 10-K / annual report
- Segment revenue
- Customer concentration
- Revenue durability
- Cyclical vs recurring revenue

---

## 6. Financial Statement Quality

**Preliminary observations:**
- Profit margin: {pct(f.get("profit_margin"))}
- Free cash flow: {money(f.get("free_cash_flow"))}
- Operating cash flow: {money(f.get("operating_cash_flow"))}
- Debt/equity: {f.get("debt_to_equity") or "N/A"}

**Missing evidence checklist:**
- Multi-year income statement
- Multi-year cash flow statement
- Share count trend
- Stock-based compensation
- Receivables vs revenue growth
- Inventory vs sales growth

---

## 7. Forensic Accounting Review

**Current status:** preliminary only.

Potential checks still needed:
1. Cash flow vs net income
2. Receivables growing faster than revenue
3. Inventory buildup
4. Goodwill/intangible buildup
5. Debt refinancing pressure
6. Dilution
7. Stock-based compensation
8. One-time gains
9. Adjusted EBITDA games
10. Revenue recognition language

**Finding:** No fraud conclusion can be made from this data. SEC filings are required.

---

## 8. Tax Strategy / Earnings Quality Review

**Current status:** not enough data.

Needs:
- Effective tax rate
- Deferred tax assets
- Deferred tax liabilities
- Tax benefits boosting EPS
- One-time tax gains
- Foreign tax exposure
- Uncertain tax positions

**Finding:** Missing evidence. Do not trust tax-quality conclusions yet.

---

## 9. Valuation View

**Preliminary valuation signal:**
- P/E: {f.get("trailing_pe") or f.get("forward_pe") or "N/A"}
- Price near 1Y high: {pct(h.get("distance_from_high"))}
- Price above 1Y low: {pct(h.get("distance_from_low"))}

**Interpretation:**  
If valuation multiples are elevated and price is close to recent highs, the system should prefer **WAIT FOR BETTER PRICE** unless business quality and growth are exceptional.

---

## 10. Quant / Historical View

| Metric | Value |
|---|---:|
| 1-Year Return | {pct(h.get("one_year_return"))} |
| 6-Month Return | {pct(h.get("six_month_return"))} |
| Distance From 1Y High | {pct(h.get("distance_from_high"))} |
| Distance From 1Y Low | {pct(h.get("distance_from_low"))} |

---

## 11. Management / Governance Review

**Current status:** missing evidence.

Needs:
- Insider ownership
- Insider selling
- Compensation incentives
- Buyback quality
- Dilution history
- Related-party transactions
- Management credibility

---

## 12. Moat / Competition Review

**Current status:** qualitative review required.

Needs:
- Pricing power
- Switching costs
- Network effects
- Brand strength
- Cost advantage
- Regulatory advantage
- Competitive threats

---

## 13. Read-Between-the-Lines Findings

Not yet available without filings/transcripts.

Need to compare:
- prior 10-K vs current 10-K
- risk factor wording changes
- disappearing KPIs
- more aggressive adjusted metrics
- management emphasis shifts
- evasive language in transcripts

---

## 14. Bull Case

A reasonable bull case would require:
1. Durable revenue growth
2. Strong cash conversion
3. Expanding margins
4. Clean balance sheet
5. Reasonable valuation
6. Management aligned with shareholders

---

## 15. Bear Case

A reasonable bear case would include:
1. Valuation already prices in too much optimism
2. Cash flow weaker than reported earnings
3. Debt or dilution risk
4. Margins unsustainable
5. Accounting/tax quality concerns
6. Competitive pressure

---

## 16. Variant Perception — What the Market May Be Missing

Possible hidden upside/downside cannot be trusted until filings and transcripts are reviewed.

Key question:
**Is the market mispricing quality, growth durability, or risk?**

---

## 17. Red Team Challenge

The strongest challenge to the current decision:

- Data is incomplete.
- SEC filings are not yet reviewed.
- Forensic accounting review is preliminary.
- Tax review is missing.
- Governance review is missing.
- Valuation precision is limited.

---

## 1 Top 10 Weak Areas

1. SEC filing review missing
2. Multi-year financials missing
3. Cash flow vs net income not fully tested
4. Share dilution trend missing
5. Effective tax rate review missing
6. Management/governance review missing
7. Related-party transaction review missing
8. Segment economics missing
9. Peer comparison missing
10. Thesis not yet tracked over time

---

## 19. Missing Evidence Checklist

Before trusting this conclusion, review:
- Latest 10-K
- Latest 10-Q
- Earnings transcript
- Cash flow statement
- Share count history
- Tax footnote
- Debt maturity schedule
- Risk factors
- Insider transactions
- Management compensation

---

## 20. Questions to Ask Management

1. What are the highest-quality sources of revenue growth?
2. What is the biggest risk to margin durability?
3. Why should investors trust adjusted metrics?
4. Are tax benefits sustainable?
5. What drives free cash flow conversion?
6. How do you think about buybacks vs reinvestment?
7. What risks are investors underestimating?
8. What metric best shows true business health?

---

## 21. Buy / Wait / Avoid Framework

**Research Decision:** {decision}

**Framework:**
- BUY CANDIDATE: only when valuation, quality, cash flow, and risk all support it.
- DCA OK: mainly for diversified ETFs/index funds.
- WAIT FOR BETTER PRICE: good asset but questionable entry price.
- AVOID: major quality, balance sheet, accounting, or valuation concerns.
- INCOMPLETE RESEARCH: not enough source-backed evidence.

---

## 22. Human Approval Gate

**Status:** {"APPROVED FOR PAPER TRACKING" if decision in ["BUY CANDIDATE", "DCA OK", "WAIT FOR BETTER PRICE"] else "NEEDS MORE RESEARCH"}

Human must approve before any real-world action.

---

## 23. Tracker Notes

This report should be tracked and reviewed after:
- 30 days
- 90 days
- 180 days
- 365 days

---

**Research-only. Paper-trade-only. Not financial advice.**
"""
    return report, decision, confidence, dq_score

def save_tracker(query, query_type, ticker, decision, confidence, dq_score, price):
    path = ROOT / "tracker" / "decision_log.csv"
    exists = path.exists()
    fields = [
        "date", "user_query", "query_type", "ticker_or_asset", "price_at_review",
        "revised_decision", "confidence", "data_quality_score", "approval_status",
        "human_notes", "30_day_review", "90_day_review", "180_day_review", "365_day_review"
    ]

    with open(path, "a", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        if not exists:
            writer.writeheader()
        writer.writerow({
            "date": TODAY,
            "user_query": query,
            "query_type": query_type,
            "ticker_or_asset": ticker or "",
            "price_at_review": price or "",
            "revised_decision": decision,
            "confidence": confidence,
            "data_quality_score": dq_score,
            "approval_status": "APPROVED FOR PAPER TRACKING" if decision in ["BUY CANDIDATE", "DCA OK", "WAIT FOR BETTER PRICE"] else "NEEDS MORE RESEARCH",
            "human_notes": "",
            "30_day_review": "",
            "90_day_review": "",
            "180_day_review": "",
            "365_day_review": "",
        })

def main():
    print("\nStock Intel Hedge Fund Brain — Power Research Runner")
    print("Research-only. Paper-trade-only. Not financial advice.\n")

    query = input("What do you want to analyze? ").strip()
    if not query:
        print("No query entered.")
        return

    query_type = classify_query(query)
    ticker = extract_ticker(query)

    print(f"\nQuery Type: {query_type}")
    print(f"Ticker/Asset: {ticker or 'Unknown'}")

    packet = fetch_yfinance_packet(ticker) if ticker else {
        "ticker": None,
        "source": "manual",
        "fields": {},
        "warnings": ["No ticker identified. Report will be mostly a research framework."],
        "history_summary": {},
    }

    report, decision, confidence, dq_score = build_report(query, query_type, ticker, packet)

    safe_name = re.sub(r"[^A-Za-z0-9_-]+", "_", ticker or que[:30]).strip("_")
    memo_path = ROOT / "final_memos" / f"{safe_name}_{TODAY}_power_research_memo.md"

    with open(memo_path, "w") as f:
        f.write(report)

    price = packet["fields"].get("current_price") or packet["fields"].get("regular_market_price")
    save_tracker(query, query_type, ticker, decision, confidence, dq_score, price)

    print("\nResearch complete.")
    print(f"AI Research Decision: {decision}")
    print(f"Confidence: {confidence}/100")
    print(f"Data Quality: {dq_score}/100")
    print(f"Final memo saved: {memo_path}")
    print("Tracker updated: tracker/decision_log.csv")
    print("\nResearch-only. Paper-trade-only. Not financial advice.")

if __name__ == "__main__":
    main()
