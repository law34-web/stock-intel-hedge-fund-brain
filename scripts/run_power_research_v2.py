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
TODAY = datetime.now().strftime("%Y-%m-%d")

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

ETF_TICKERS = {
    "VOO", "VTI", "QQQ", "SPY", "IVV", "SCHD", "DIA", "IWM",
    "VT", "VEA", "VWO", "BND", "AGG", "XLK", "XLF", "XLV",
    "ARKK", "SMH", "SOXX", "TLT", "SHY", "HYG", "LQD"
}

IGNORE_TOKENS = {
    "THE", "AND", "FOR", "WITH", "THIS", "LIKE", "BUY", "SELL", "HOLD",
    "ETF", "STOCK", "REVIEW", "COMPARE", "VS", "A", "AN", "IS", "TOO",
    "TAX", "QQ", "AI"
}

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

def extract_tickers(q: str):
    tokens = re.findall(r"\b[A-Z]{1,5}\b", q.upper())
    tickers = []
    for t in tokens:
        if t not in IGNORE_TOKENS and t not in tickers:
            tickers.append(t)
    return tickers

def classify_query(q: str):
    q_low = q.lower()
    tickers = extract_tickers(q)

    if any(x in q_low for x in ["compare", " vs ", " versus "]):
        return "COMPARISON"

    if any(x in q_low for x in ["prospectus", "s-1", "10-k", "10-q", "filing", "annual report", "offering memo"]):
        return "PROSPECTUS_OR_FILING_REVIEW"

    if any(x in q_low for x in ["forensic", "playing games", "accounting", "fraud", "earnings quality", "cash flow", "short seller"]):
        return "FORENSIC_ACCOUNTING_REVIEW"

    if "tax" in q_low:
        return "TAX_STRATEGY_REVIEW"

    if tickers and tickers[0] in ETF_TICKERS:
        return "ETF_OR_INDEX_FUND"

    if tickers:
        return "SINGLE_STOCK"

    return "GENERAL_INVESTMENT_QUESTION"

def fetch_packet(ticker: str):
    packet = {
        "ticker": ticker,
        "fields": {},
        "history": {},
        "warnings": [],
    }

    if yf is None:
        packet["warnings"].append("yfinance not installed.")
        return packet

    try:
        tk = yf.Ticker(ticker)
        info = tk.info or {}
    except Exception as e:
        packet["warnings"].append(f"Could not fetch yfinance info: {e}")
        info = {}

    field_map = {
        "shortName": "name",
        "longName": "long_name",
        "quoteType": "quote_type",
        "category": "fund_category",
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
        "yield": "fund_yield",
        "annualHoldingsTurnover": "holdings_turnover",
        "beta3Year": "beta_3y",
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
                six_start = float(close.iloc[max(0, len(close)-126)])

                packet["history"] = {
                    "one_year_return": (end / start - 1) if start else None,
                    "six_month_return": (end / six_start - 1) if six_start else None,
                    "one_year_high": high,
                    "one_year_low": low,
                    "distance_from_high": (end / high - 1) if high else None,
                    "distance_from_low": (end / low - 1) if low else None,
                }
    except Exception as e:
        packet["warnings"].append(f"Could not fetch price history: {e}")

    return packet

def is_etf(ticker, packet):
    quote_type = str(packet["fields"].get("quote_type") or "").upper()
    return ticker in ETF_TICKERS or quote_type in {"ETF", "MUTUALFUND"}

def data_quality(ticker, packet):
    f = packet["fields"]
    h = packet["history"]

    if is_etf(ticker, packet):
        checks = [
            f.get("regular_market_price") or f.get("current_price"),
            f.get("52_week_high") or h.get("one_year_high"),
            f.get("52_week_low") or h.get("one_year_low"),
            h.get("one_year_return"),
            h.get("six_month_return"),
            h.get("distance_from_high"),
            h.get("distance_from_low"),
        ]
    else:
        checks = [
            f.get("current_price") or f.get("regular_market_price"),
            f.get("52_week_high"),
            f.get("52_week_low"),
            f.get("market_cap"),
            f.get("trailing_pe") or f.get("forward_pe"),
            f.get("profit_margin"),
            f.get("revenue_growth"),
            f.get("total_cash"),
            f.get("total_debt"),
            f.get("free_cash_flow"),
            f.get("operating_cash_flow"),
            f.get("shares_outstanding"),
            h.get("one_year_return"),
            h.get("six_month_return"),
        ]

    present = sum(1 for x in checks if x is not None)
    total = len(checks)
    return round((present / total) * 100), present, total

def decision_for_single(query_type, ticker, packet):
    dq, present, total = data_quality(ticker, packet)
    f = packet["fields"]
    h = packet["history"]

    if is_etf(ticker, packet):
        if dq >= 45:
            return "DCA OK", min(82, dq), "ETF/index-fund style review. Use DCA framework, watch concentration/drawdown risk."
        return "INCOMPLETE RESEARCH", 35, "ETF market data is too incomplete."

    if query_type in ["FORENSIC_ACCOUNTING_REVIEW", "TAX_STRATEGY_REVIEW", "PROSPECTUS_OR_FILING_REVIEW"]:
        if dq >= 70:
            return "INCOMPLETE RESEARCH", 65, "Specialized review needs SEC filings/source docs before a strong conclusion."
        return "INCOMPLETE RESEARCH", 35, "Specialized review needs filings and better data."

    if dq < 40:
        return "INCOMPLETE RESEARCH", 30, "Data quality too weak."

    pe = f.get("trailing_pe") or f.get("forward_pe")
    debt_to_equity = f.get("debt_to_equity")
    profit_margin = f.get("profit_margin")
    revenue_growth = f.get("revenue_growth")
    distance_high = h.get("distance_from_high")
    fcf = f.get("free_cash_flow")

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
    if fcf is not None and fcf > 0:
        positives.append("free cash flow appears positive")

    if len(red_flags) >= 2:
        return "WAIT FOR BETTER PRICE", min(72, dq), "Good asset may still be a bad entry if valuation/price setup is stretched."

    if len(positives) >= 2 and len(red_flags) == 0:
        return "BUY CANDIDATE", min(78, dq), "Research-only buy candidate based on available data, pending filing review."

    return "WAIT FOR BETTER PRICE", min(70, dq), "Mixed evidence. More work needed before stronger label."

def metric_table(ticker, packet):
    f = packet["fields"]
    h = packet["history"]
    price = f.get("current_price") or f.get("regular_market_price")
    return f"""
| Metric | {ticker} |
|---|---:|
| Name | {f.get("name") or f.get("long_name") or "N/A"} |
| Quote Type | {f.get("quote_type") or "N/A"} |
| Current Price | {money(price)} |
| 52-Week High | {money(f.get("52_week_high") or h.get("one_year_high"))} |
| 52-Week Low | {money(f.get("52_week_low") or h.get("one_year_low"))} |
| 1-Year Return | {pct(h.get("one_year_return"))} |
| 6-Month Return | {pct(h.get("six_month_return"))} |
| Distance From 1Y High | {pct(h.get("distance_from_high"))} |
| Distance From 1Y Low | {pct(h.get("distance_from_low"))} |
| Market Cap | {money(f.get("market_cap"))} |
| Trailing P/E | {f.get("trailing_pe") or "N/A"} |
| Forward P/E | {f.get("forward_pe") or "N/A"} |
| Revenue Growth | {pct(f.get("revenue_growth"))} |
| Profit Margin | {pct(f.get("profit_margin"))} |
| Free Cash Flow | {money(f.get("free_cash_flow"))} |
| Debt/Equity | {f.get("debt_to_equity") or "N/A"} |
"""

def build_report(query, query_type, tickers, packets):
    primary = tickers[0] if tickers else None

    decisions = []
    qualities = []

    for t in tickers:
        d, c, r = decision_for_single(query_type, t, packets[t])
        dq, present, total = data_quality(t, packets[t])
        decisions.append((t, d, c, r, dq, present, total))
        qualities.append(dq)

    if not tickers:
        final_decision = "INCOMPLETE RESEARCH"
        confidence = 20
        data_quality_score = 0
        conclusion = "No ticker identified. This needs manual research or document intake."
    elif query_type == "COMPARISON":
        data_quality_score = round(sum(qualities) / len(qualities))
        all_etf = all(is_etf(t, packets[t]) for t in tickers)
        if all_etf and data_quality_score >= 45:
            final_decision = "DCA OK"
            confidence = min(80, data_quality_score)
            conclusion = "Comparison is ETF/index-fund based. DCA may be reasonable, but allocation depends on risk, concentration, overlap, and time horizon."
        else:
            final_decision = "INCOMPLETE RESEARCH"
            confidence = min(65, data_quality_score)
            conclusion = "Comparison needs deeper side-by-side research before a stronger label."
    else:
        t, final_decision, confidence, conclusion, data_quality_score, present, total = decisions[0]

    asset_line = ", ".join(tickers) if tickers else "Unknown"

    sections = []
    for t in tickers:
        d, c, r = decision_for_single(query_type, t, packets[t])
        dq, present, total = data_quality(t, packets[t])
        sections.append(f"""
### {t} Snapshot

**Single-Asset Label:** {d}  
**Single-Asset Confidence:** {c}/100  
**Data Quality:** {dq}/100 ({present}/{total})  
**Reason:** {r}

{metric_table(t, packets[t])}
""")

    report = f"""# Institutional Power Research Memo — {query}

**Date:** {TODAY}  
**Research-only. Paper-trade-only. Not financial advice.**

---

## 1. Executive Summary

**Query:** {query}  
**Query Type:** {query_type}  
**Asset(s) Identified:** {asset_line}  
**AI Research Decision:** **{final_decision}**  
**Confidence Score:** **{confidence}/100**  
**Data Quality Score:** **{data_quality_score}/100**

**Plain-English conclusion:**  
{conclusion}

This is a research label only. It is not a real-money trade instruction.

---

## 2. Source Map

| Source | Tier | Use |
|---|---:|---|
| yfinance | Tier 2 | Market data / basic security data |
| OpenBB | Tier 2 | Existing project data provider placeholder |
| SEC filings | Tier 0 | Not connected in this runner |
| AI interpretation | Tier 4 | Clearly marked as inference |

Evidence categories:
- Source-backed fact: fetched market data
- Inference: valuation/quality interpretation
- Missing evidence: SEC filing, transcript, footnotes, holdings detail

---

## 3. Asset Data

{''.join(sections) if sections else "No ticker data available."}

---

## 4. Business / Fund Reality

For a company, this requires 10-K/10-Q review.  
For an ETF/index fund, this requires holdings, index methodology, sector concentration, expense ratio, and overlap review.

Current runner provides preliminary market-data review only.

---

## 5. Financial Statement Quality

For individual companies, still needs:
1. Multi-year financial statements
2. Cash flow vs net income
3. Share count trend
4. Debt maturity schedule
5. Stock-based compensation
6. Receivables vs revenue
7. Inventory vs sales

For ETFs, replace this with:
1. Holdings
2. Index exposure
3. Concentration
4. Expense ratio
5. Overlap with current portfolio
6. Drawdown history

---

## 6. Forensic Accounting Review

**Current status:** preliminary.

No fraud conclusion can be made from this runner.

Needed:
- SEC filing review
- Footnotes
- Revenue recognition policy
- Auditor language
- Related-party transactions
- Legal proceedings
- Non-GAAP reconciliation

---

## 7. Tax Strategy / Earnings Quality Review

**Current status:** missing source evidence.

Needed:
- Effective tax rate
- Deferred tax assets/liabilities
- Tax footnote
- One-time tax benefits
- Foreign/jurisdiction exposure
- Uncertain tax positions

---

## 8. Valuation View

For stocks:
- Multiples and price momentum are preliminary only.
- Exact fair value requires bull/base/bear assumptions.

For ETFs:
- Valuation is less about one company and more about market exposure, concentration, fees, and time horizon.

---

## 9. Quant / Historical View

The report includes:
- 1-year return
- 6-month return
- distance from one-year high
- distance from one-year low

This helps flag bad-entry-price risk.

---

## 10. Bull Case

Potential bull case requires:
1. Durable growth or diversified exposure
2. Reasonable valuation or disciplined DCA
3. Strong cash flow or broad index quality
4. No major hidden risks
5. Good long-term risk/reward

---

## 11. Bear Case

Potential bear case:
1. Overpaying despite quality
2. Hidden accounting weakness
3. High concentration risk
4. Downside if multiples compress
5. Missing evidence causes false confidence

---

## 12. Variant Perception

Key question:
**What is the market missing that is not obvious from headline data?**

Current answer:
Not enough source evidence yet. Need filings, holdings, transcripts, and deeper comparison engine.

---

## 13. Red Team Challenge

The biggest challenge to this output:
- It is still market-data heavy.
- It does not yet read SEC filings.
- It does not yet compare filing wording across years.
- It does not yet inspect tax footnotes.
- It does not yet use AI Hedge Fund, FinRobot, TradingAgents, or due-diligence-agents.

---

## 14. Top 10 Weak Areas

1. SEC filings not connected
2. ETF holdings not connected
3. Peer/competitor data missing
4. Tax footnotes missing
5. Governance data missing
6. Insider transactions missing
7. Transcript review missing
8. Related-party review missing
9. Multi-year trend analysis limited
10. External brain connectors not installed

---

## 15. Missing Evidence Checklist

Before trusting a conclusion, check:
- 10-K
- 10-Q
- earnings transcript
- investor presentation
- holdings/expense ratio for ETFs
- cash flow statement
- tax footnote
- debt maturity schedule
- share count history
- management compensation

---

## 16. Questions to Ask Management

1. What is the highest-quality source of growth?
2. What metric best reflects true economic performance?
3. What risks are investors underestimating?
4. Are adjusted metrics becoming too important?
5. What would hurt margins most?
6. Are tax benefits sustainable?
7. How do you think about dilution and buybacks?
8. What changed in risk factors year over year?

---

## 17. Buy / Wait / Avoid Framework

Final research label: **{final_decision}**

Labels:
- BUY CANDIDATE = attractive research candidate, not a trade order
- DCA OK = broad ETF/index-fund style accumulation framework
- WAIT FOR BETTER PRICE = good asset, questionable entry
- AVOID = serious concerns
- INCOMPLETE RESEARCH = not enough evidence

---

## 18. Human Approval Gate

**Status:** {"APPROVED FOR PAPER TRACKING" if final_decision in ["BUY CANDIDATE", "DCA OK", "WAIT FOR BETTER PRICE"] else "NEEDS MORE RESEARCH"}

Human review required before any real-world decision.

---

**Research-only. Paper-trade-only. Not financial advice.**
"""
    return report, final_decision, confidence, data_quality_score

def save_tracker(query, query_type, tickers, decision, confidence, dq):
    path = ROOT / "tracker" / "decision_log.csv"
    exists = path.exists()
    fields = [
        "date", "user_query", "query_type", "ticker_or_asset",
        "revised_decision", "confidence", "data_quality_score",
        "approval_status", "human_notes",
        "30_day_review", "90_day_review", "180_day_review", "365_day_review"
    ]

    with open(path, "a", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        if not exists:
            writer.writeheader()
        writer.writerow({
            "date": TODAY,
            "user_query": query,
            "query_type": query_type,
            "ticker_or_asset": ",".join(tickers),
            "revised_decision": decision,
            "confidence": confidence,
            "data_quality_score": dq,
            "approval_status": "APPROVED FOR PAPER TRACKING" if decision in ["BUY CANDIDATE", "DCA OK", "WAIT FOR BETTER PRICE"] else "NEEDS MORE RESEARCH",
            "human_notes": "",
            "30_day_review": "",
            "90_day_review": "",
            "180_day_review": "",
            "365_day_review": "",
        })

def main():
    print("\nStock Intel Hedge Fund Brain — Power Research Runner V2")
    print("Research-only. Paper-trade-only. Not financial advice.\n")

    query = input("What do you want to analyze? ").strip()
    if not query:
        print("No query entered.")
        return

    query_type = classify_query(query)
    tickers = extract_tickers(query)

    if query_type != "COMPARISON" and len(tickers) > 1:
        tickers = tickers[:1]

    print(f"\nQuery Type: {query_type}")
    print(f"Ticker/Asset(s): {', '.join(tickers) if tickers else 'Unknown'}")

    packets = {}
    for t in tickers:
        print(f"Fetching {t}...")
        packets[t] = fetch_packet(t)

    report, decision, confidence, dq = build_report(query, query_type, tickers, packets)

    if tickers:
        base_name = "__".join(tickers) if query_type == "COMPARISON" else tickers[0]
    else:
        base_name = re.sub(r"[^A-Za-z0-9_-]+", "_", query[:40]).strip("_")

    memo_path = ROOT / "final_memos" / f"{base_name}_{TODAY}_power_research_v2_memo.md"
    memo_path.write_text(report)

    save_tracker(query, query_type, tickers, decision, confidence, dq)

    print("\nResearch complete.")
    print(f"AI Research Decision: {decision}")
    print(f"Confidence: {confidence}/100")
    print(f"Data Quality: {dq}/100")
    print(f"Final memo saved: {memo_path}")
    print("Tracker updated: tracker/decision_log.csv")
    print("\nResearch-only. Paper-trade-only. Not financial advice.")

if __name__ == "__main__":
    main()
