# Institutional Investment Intelligence OS

**Research-only. Paper-trade-only. Not financial advice.**

This document describes the upgraded architecture. The original ticker pipeline is **preserved**.

---

## Architecture layers

| Layer | Folder | Purpose |
|-------|--------|---------|
| Universal Input | `core/universal_input.py` | Accept ticker, ETF, question, comparison |
| Query Router | `core/query_router.py` | Classify into 10 query types |
| Source Registry | `core/source_registry.py` | Tier 0–4 source hierarchy |
| Evidence Labels | `core/evidence.py` | Fact vs inference vs assumption |
| Data Layer | `providers/data/` | OpenBB + yfinance (working) |
| Data Plugins | `plugins/` | SEC, EDGAR, transcripts (placeholders) |
| Engines | `engines/` | 11 analysis engines |
| Document Intelligence | `engines/document_intelligence.py` | Scan `documents_to_review/` |
| External Brains | `external_brains/` | Dexter, AI Hedge Fund, etc. (placeholders) |
| Investment Committee | `committee/` | Bull, Bear, Forensic, Tax, PM, Red Team |
| Challenge Gate | `committee/challenge_gate.py` | Red team + approval status |
| Final Report | `reports/` | 30-section institutional report |
| Tracker | `tracker/tracker.py` | Extended CSV log |

---

## Commands

```bash
# Full research OS (legacy + institutional)
python scripts/run_research.py

# Document-only review
python scripts/run_document_review.py
```

---

## Decision labels (research only)

- BUY CANDIDATE
- DCA OK
- WAIT FOR BETTER PRICE
- AVOID
- INCOMPLETE RESEARCH

These are **not** real-money instructions.

---

## Approval statuses

- DRAFT DECISION
- CHALLENGED
- NEEDS MORE RESEARCH
- APPROVED FOR WATCHLIST
- APPROVED FOR PAPER TRACKING
- REJECTED

---

## Output folders

| Folder | Contents |
|--------|----------|
| `data_packets/` | Market data packets (legacy) |
| `research_outputs/` | Dexter prompts (legacy) |
| `final_memos/` | Memo templates (legacy) |
| `institutional_reports/` | Full institutional report |
| `documents_to_review/` | Drop filings here |
| `document_outputs/` | Extracted text |
| `filing_reviews/` | 10-K / 10-Q reviews |
| `prospectus_reviews/` | S-1 / prospectus reviews |
| `transcript_reviews/` | Earnings transcript reviews |
| `tracker/` | decision_log.csv |

---

## Test inputs

| Input | Expected route |
|-------|----------------|
| `AAPL` | SINGLE_STOCK |
| `VOO` | ETF_OR_INDEX_FUND |
| `VOO vs QQQ` | COMPARISON |
| `Is AAPL overvalued?` | GENERAL_INVESTMENT_QUESTION |
| `AAPL forensic accounting red flags` | FORENSIC_ACCOUNTING_REVIEW |
| `AAPL effective tax rate` | TAX_STRATEGY_REVIEW |
| `Review AAPL 10-K` | PROSPECTUS_OR_FILING_REVIEW |

---

## Adding future tools

See also `docs/ADDING_NEW_TOOLS.md` for data providers, brains, and scoring modules.
