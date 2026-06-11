# Institutional Power Research Memo — cp scripts/run_research.py scripts/run_research_legacy.py

**Date:** 2026-06-11  
**Research-only. Paper-trade-only. Not financial advice.**

---

## 1. Executive Summary

**Query:** cp scripts/run_research.py scripts/run_research_legacy.py  
**Query Type:** SINGLE_STOCK  
**Asset(s) Identified:** CP  
**AI Research Decision:** **WAIT FOR BETTER PRICE**  
**Confidence Score:** **70/100**  
**Data Quality Score:** **100/100**

**Plain-English conclusion:**  
Mixed evidence. More work needed before stronger label.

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


### CP Snapshot

**Single-Asset Label:** WAIT FOR BETTER PRICE  
**Single-Asset Confidence:** 70/100  
**Data Quality:** 100/100 (14/14)  
**Reason:** Mixed evidence. More work needed before stronger label.


| Metric | CP |
|---|---:|
| Name | Canadian Pacific Kansas City Li |
| Quote Type | EQUITY |
| Current Price | $89.08 |
| 52-Week High | $91.50 |
| 52-Week Low | $68.42 |
| 1-Year Return | 11.01% |
| 6-Month Return | 19.18% |
| Distance From 1Y High | -2.39% |
| Distance From 1Y Low | 29.60% |
| Market Cap | $79.08B |
| Trailing P/E | 27.664907 |
| Forward P/E | 21.114555 |
| Revenue Growth | -2.50% |
| Profit Margin | 27.21% |
| Free Cash Flow | $1.90B |
| Debt/Equity | 51.291 |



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

Final research label: **WAIT FOR BETTER PRICE**

Labels:
- BUY CANDIDATE = attractive research candidate, not a trade order
- DCA OK = broad ETF/index-fund style accumulation framework
- WAIT FOR BETTER PRICE = good asset, questionable entry
- AVOID = serious concerns
- INCOMPLETE RESEARCH = not enough evidence

---

## 18. Human Approval Gate

**Status:** APPROVED FOR PAPER TRACKING

Human review required before any real-world decision.

---

**Research-only. Paper-trade-only. Not financial advice.**
