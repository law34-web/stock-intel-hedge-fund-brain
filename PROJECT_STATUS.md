# Stock Intel Hedge Fund Brain — Project Status

Research-only. Paper-trade-only. Not financial advice.

## Current Status

Working local V1 exists.

## Working commands

### Single company
bash scripts/run_asset_research.sh AAPL

This routes to:
bash scripts/run_company_deep_dive.sh AAPL

Company pipeline:
1. Power Research V2
2. SEC Fetcher
3. SEC Forensic Review
4. Filing Text Review
5. Filing Section Digest
6. Prior-Year Filing Diff
7. Investment Committee Summary

### ETF / index fund
bash scripts/run_asset_research.sh VOO

ETF pipeline:
1. Power Research V2
2. Investment Committee Summary

## Known working examples

- AAPL full company deep dive worked.
- VOO ETF/index flow worked.
- VOO correctly gets ETF IC summary, not company-specific AAPL risks.
- Prior-year 10-K diff worked for AAPL.
- Investment committee summary worked for AAPL and VOO.

## Important folders

Code:
- scripts/
- core/
- engines/
- providers/
- committee/
- reports/
- scoring/

Generated ouuts:
- final_memos/
- sec_outputs/
- filing_reviews/
- filing_texts/
- investment_committee/
- sec_filings/
- data_packets/
- research_outputs/
- institutional_reviews/
- institutional_reports/

## Git notes

V1 local tag:
v1-working-company-diligence

Generated output folders should generally be ignored going forward.

## Next goal

Freeze V1, push to GitHub, have Claude audit only, then build V2 safely.

## Claude instructions

Claude should audit first. Do not edit until approved.
Preserve V1 behavior.
Do not delete working scripts.
Do not redesign everything.
Recommend small, testable improvements.
