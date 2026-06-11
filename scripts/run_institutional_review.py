from pathlib import Path
from datetime import datetime
import subprocess
import re

ROOT = Path.cwd()
TODAY = datetime.now().strftime("%Y-%m-%d")

for folder in ["final_memos", "sec_outputs", "institutional_reviews"]:
    (ROOT / folder).mkdir(exist_ok=True)

ETF_TICKERS = {
    "VOO", "VTI", "QQQ", "SPY", "IVV", "SCHD", "DIA", "IWM",
    "VT", "VEA", "VWO", "BND", "AGG", "XLK", "XLF", "XLV",
    "ARKK", "SMH", "SOXX", "TLT", "SHY", "HYG", "LQD"
}

IGNORE = {
    "THE", "AND", "FOR", "WITH", "THIS", "LIKE", "BUY", "SELL", "HOLD",
    "ETF", "STOCK", "REVIEW", "COMPARE", "VS", "A", "AN", "IS", "TOO",
    "TAX", "AI"
}

def extract_tickers(q):
    tokens = re.findall(r"\b[A-Z]{1,5}\b", q.upper())
    out = []
    for t in tokens:
        if t not in IGNORE and t not in out:
            out.append(t)
    return out

def is_etf(t):
    return t.upper() in ETF_TICKERS

def run_script(script, user_input):
    result = subprocess.run(
        ["python", script],
        input=user_input + "\n",
        text=True,
        capture_output=True
    )
    return result.returncode, result.stdout, result.stderr

def newest_file(folder, pattern):
    files = sorted(Path(folder).glob(pattern), key=lambda p: p.stat().st_mtime, reverse=True)
    return files[0] if files else None

def main():
    print("\nStock Intel Hedge Fund Brain — Institutional Review")
    print("Research-only. Paper-trade-only. Not financial advice.\n")

    query = input("What do you want to analyze? ").strip()
    if not query:
        print("No query entered.")
        return

    tickers = extract_tickers(query)

    print("\n[1/3] Running Power Research V2...")
    rc, out, err = run_script("scripts/run_power_research_v2.py", query)
    print(out)
    if rc != 0:
        print("Power Research V2 failed.")
        print(err)
        return

    sec_reports = []

    print("\n[2/3] Running SEC forensic review where applicable...")
    if not tickers:
        print("No ticker found. Skipping SECeview.")
    else:
        for t in tickers:
            if is_etf(t):
                print(f"{t} looks like an ETF/index fund. Skipping SEC company forensic review.")
                continue

            print(f"Running SEC forensic review for {t}...")
            rc, sec_out, sec_err = run_script("scripts/run_sec_forensic_review.py", t)
            print(sec_out)
            if rc != 0:
                print(f"SEC review failed for {t}.")
                print(sec_err)
            else:
                sec_file = newest_file("sec_outputs", f"{t}_{TODAY}_sec_forensic_review.md")
                if sec_file:
                    sec_reports.append(sec_file)

    print("\n[3/3] Creating institutional bundle summary...")

    if tickers:
        base = "__".join(tickers)
    else:
        base = re.sub(r"[^A-Za-z0-9_-]+", "_", query[:40]).strip("_")

    if tickers and len(tickers) > 1:
        power_file = newest_file("final_memos", f"{'__'.join(tickers)}_{TODAY}_power_research_v2_memo.md")
    elif tickers:
        power_file = newest_file("final_memos", f"{tickers[0]}_{TODAY}_power_research_v2_memo.md")
    else:
        power_file = newest_file("final_memos", f"*{TODAY}_power_research_v2_memo.md")

    bundle_path = ROOT / "institutional_reviews" / f"{base}_{TODAY}_institutional_bundle.md"

    sec_lines = "\n".join([f"- SEC forensic review: `{p}`" for p in sec_reports]) or "- No SEC company forensic review generated."

    bundle = f"""# Institutional Review Bundle — {query}

**Date:** {TODAY}  
**Research-only. Paper-trade-only. Not financial advice.**

---

## 1. Query

{query}

---

## 2. Files Generated

- Power Research Memo: `{power_file if power_file else "not found"}`
{sec_lines}

---

## 3. What This Bundle Means

This bundle combines:

1. Market-data power memo
2. SEC/XBRL forensic review where applicable
3. Red-team caution layer
4. Missing-evidence checklist

---

## 4. Current Capabilities

- stock/ETF/comparison classification
- yfinance market data
- ETF-specific DCA logic
- company-specic valuation/price setup logic
- SEC companyfacts/XBRL fetch
- basic forensic accounting flags
- tax-rate flag placeholder
- final memo creation
- tracker logging

---

## 5. Remaining Missing Pieces

Still not built:
1. Full 10-K / 10-Q text download and section parsing
2. Risk-factor wording comparison
3. Earnings transcript review
4. Real management/governance engine
5. ETF holdings/overlap engine
6. AI Hedge Fund connector
7. due-diligence-agents connector
8. FinRobot / TradingAgents connector

---

## 6. Next Best Upgrade

Next upgrade should be:

**10-K / 10-Q Text Parser + Read-Between-the-Lines Engine V1**

Research-only. Paper-trade-only. Not financial advice.
"""

    bundle_path.write_text(bundle)

    print(f"\nInstitutional bundle saved: {bundle_path}")
    print("\nDone.")
    print("Research-only. Paper-trade-only. Not financial advice.")

if __name__ == "__main__":
    main()
