#!/bin/bash
set -e

TICKER=$(echo "$1" | tr '[:lower:]' '[:upper:]')

if [ -z "$TICKER" ]; then
  echo "Usage:"
  echo "  bash scripts/run_asset_research.sh AAPL"
  echo "  bash scripts/run_asset_research.sh VOO"
  exit 1
fi

ETF_LIST="VOO VTI QQQ SPY SCHD VEA VWO BND VXUS IVV IWM DIA XLK XLF XLE XLI XLY XLP XLV"

echo "============================================================"
echo "Stock Intel Hedge Fund Brain — Asset Research Router"
echo "Ticker: $TICKER"
echo "Research-only. Paper-trade-only. Not financial advice."
echo "============================================================"

if echo "$ETF_LIST" | grep -wq "$TICKER"; then
  echo ""
  echo "Detected ETF / index fund."
  echo ""

  echo "[1/2] Power Research V2"
  echo "$TICKER" | python scripts/run_power_research_v2.py

  echo ""
  echo "[2/2] Investment Committee Summary"
  echo "$TICKER" | python scripts/run_ic_summary.py

  echo ""
  echo "ETF/index research complete."
  echo "Open:"
  echo "  open final_memos"
  echo "  open investment_committee"
else
  echo ""
  echo "Detected single-company stock."
  echo ""
  bash scripts/run_company_deep_dive.sh "$TICKER"
fi

echo ""
echo "Done."
