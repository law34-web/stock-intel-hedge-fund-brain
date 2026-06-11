#!/bin/bash
set -e

TICKER="$1"

if [ -z "$TICKER" ]; then
  echo "Usage: bash scripts/run_company_deep_dive.sh AAPL"
  exit 1
fi

echo "============================================================"
echo "Stock Intel Hedge Fund Brain — Company Deep Dive"
echo "Ticker: $TICKER"
echo "Research-only. Paper-trade-only. Not financial advice."
echo "============================================================"

echo ""
echo "[1/7] Power Research V2"
echo "$TICKER" | python scripts/run_power_research_v2.py

echo ""
echo "[2/7] SEC Fetcher"
rm -f "sec_filings/${TICKER}_sec_packet.json"
echo "$TICKER" | python scripts/sec_fetcher.py

echo ""
echo "[3/7] SEC Forensic Review"
echo "$TICKER" | python scripts/run_sec_forensic_review.py

echo ""
echo "[4/7] Filing Text Review"
echo "$TICKER" | python scripts/run_filing_text_review.py

echo ""
echo "[5/7] Filing Section Digest"
if [ -f scripts/run_filing_section_digest.py ]; then
  echo "$TICKER" | python scripts/run_filing_section_digest.py || true
else
  echo "Skipping filing section digest — script not found."
fi

echo ""
echo "[6/7] Prior-Year Filing Diff"
echo "$TICKER" | python scripts/run_prior_year_filing_diff.py

echo ""
echo "[7/7] Investment Committee Summary"
echo "$TICKER" | python scripts/run_ic_summary.py

echo ""
echo "============================================================"
echo "Company deep dive complete."
echo "Open these folders:"
echo "  open final_memos"
echo "  open sec_outputs"
echo "  open filing_reviews"
echo "  open investment_committee"
echo "  open institutional_reviews"
echo "============================================================"
