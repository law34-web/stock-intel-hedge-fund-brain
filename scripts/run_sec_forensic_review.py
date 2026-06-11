from pathlib import Path
from datetime import datetime
import json
import runpy
import importlib.util

ROOT = Path.cwd()
TODAY = datetime.now().strftime("%Y-%m-%d")
OUT_DIR = ROOT / "sec_outputs"
OUT_DIR.mkdir(exist_ok=True)

spec = importlib.util.spec_from_file_location("sec_fetcher", ROOT / "scripts" / "sec_fetcher.py")
sec_fetcher = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sec_fetcher)

def latest_val(metrics, label):
    rows = metrics.get(label, [])
    if not rows:
        return None
    return rows[0].get("val")

def prior_val(metrics, label):
    rows = metrics.get(label, [])
    if len(rows) < 2:
        return None
    return rows[1].get("val")

def growth(current, prior):
    try:
        if current is None or prior in [None, 0]:
            return None
        return (current / prior) - 1
    except Exception:
        return None

def pct(x):
    if x is None:
        return "N/A"
    try:
        return f"{x*100:.2f}%"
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
        return f"${x:,.0f}"
    except Exception:
        return str(x)

def flag(label, severity, detail):
    return {"label": label, "severity": severity, "detail": detail}

def analyze(packet):
    m = packet.get("recent_metrics", {})
    flags = []

    revenue = latest_val(m, "revenue") or latest_val(m, "revenue_contract")
    revenue_prior = prior_val(m, "revenue") or prior_val(m, "revenue_contract")
    net_income = latest_val(m, "net_income")
    ocf = latest_val(m, "operating_cash_flow")
    ar = latest_val(m, "accounts_receivable")
    ar_prior = prior_val(m, "accounts_receivable")
    inv = latest_val(m, "inventory")
    inv_prior = prior_val(m, "inventory")
    goodwill = latest_val(m, "goodwill")
    assets = latest_val(m, "assets")
    tax = latest_val(m, "income_tax_expense")
    pretax = latest_val(m, "pretax_income")
    shares = latest_val(m, "diluted_shares")
    shares_prior = prior_val(m, "diluted_shares")

    if net_income is not None and ocf is not None:
        if net_income > 0 and ocf < net_income * 0.6:
            flags.append(flag(
                "Cash flow vs net income mismatch",
                "possible red flag",
                f"Operating cash flow {money(ocf)} is materially below net income {money(net_income)}."
            ))

    rev_growth = growth(revenue, revenue_prior)
    ar_growth = growth(ar, ar_prior)
    inv_growth = growth(inv, inv_prior)
    share_growth = growth(shares, shares_prior)

    if rev_growth is not None and ar_growth is not None and ar_growth > rev_growth + 0.15:
        flags.append(flag(
            "Receivables growing faster than revenue",
            "possible red flag",
            f"Receivables growth {pct(ar_growth)} vs revenue growth {pct(rev_growth)}."
        ))

    if rev_growth is not None and inv_growth is not None and inv_growth > rev_growth + 0.15:
        flags.append(flag(
            "Inventory growing faster than revenue",
            "needs deeper review",
            f"Inventory growth {pct(inv_growth)} vs revenue growth {pct(rev_growth)}."
        ))

    if goodwill is not None and assets not in [None, 0] and goodwill / assets > 0.25:
        flags.append(flag(
            "Goodwill concentration",
            "needs deeper review",
            f"Goodwill is {pct(goodwill/assets)} of assets."
        ))

    if share_growth is not None and share_growth > 0.05:
        flags.append(flag(
            "Share dilution",
            "needs deeper review",
            f"Diluted shares increased by {pct(share_growth)}."
        ))

    effective_tax_rate = None
    if tax is not None and pretax not in [None, 0]:
        effective_tax_rate = tax / pretax
        if effective_tax_rate < 0.05:
            flags.append(flag(
                "Very low effective tax rate",
                "needs deeper review",
                f"Effective tax rate appears very low at {pct(effective_tax_rate)}."
            ))
        elif effective_tax_rate > 0.35:
            flags.append(flag(
                "High effective tax rate",
                "needs deeper review",
                f"Effective tax rate appears high at {pct(effective_tax_rate)}."
            ))

    return {
        "metrics": {
            "revenue": revenue,
            "revenue_growth": rev_growth,
            "net_income": net_income,
            "operating_cash_flow": ocf,
            "accounts_receivable": ar,
            "receivables_growth": ar_growth,
            "inventory": inv,
            "inventory_growth": inv_growth,
            "goodwill": goodwill,
            "assets": assets,
            "diluted_shares": shares,
            "share_growth": share_growth,
            "effective_tax_rate": effective_tax_rate,
        },
        "flags": flags,
    }

def build_report(packet, analysis):
    metrics = analysis["metrics"]
    flags = analysis["flags"]

    if len(flags) == 0:
        verdict = "NO OBVIOUS SEC/XBRL RED FLAGS FROM AVAILABLE DATA"
        status = "APPROVED FOR WATCHLIST"
    elif any(f["severity"] == "possible red flag" for f in flags):
        verdict = "NEEDS MORE RESEARCH"
        status = "NEEDS MORE RESEARCH"
    else:
        verdict = "WATCHLIST WITH QUESTIONS"
        status = "CHALLENGED"

    flags_md = "\n".join(
        [f"- **{x['label']}** — {x['severity']}: {x['detail']}" for x in flags]
    ) or "- No obvious forensic flags from the limited XBRL checks."

    filings_md = "\n".join(
        [f"- {f['form']} | {f['filing_date']} | {f['primary_document']}" for f in packet.get("latest_filings", [])[:8]]
    ) or "- No filings found."

    return f"""# SEC Forensic Review — {packet.get('ticker')}

**Date:** {TODAY}  
**Company:** {packet.get('company')}  
**CIK:** {packet.get('cik')}  
**Research-only. Paper-trade-only. Not financial advice.**

---

## 1. Executive Summary

**SEC/XBRL Forensic Verdict:** {verdict}  
**Human Approval Status:** {status}

This review uses SEC companyfacts/XBRL-style data. It is not a full legal/accounting audit.

---

## 2. Latest SEC Filings

{filings_md}

---

## 3. Key SEC/XBRL Metrics

| Metric | Value |
|---|---:|
| Revenue | {money(metrics.get('revenue'))} |
| Revenue Growth | {pct(metrics.get('revenue_growth'))} |
| Net Income | {money(metrics.get('net_income'))} |
| Operating Cash Flow | {money(metrics.get('operating_cash_flow'))} |
| Accounts Receivable | {money(metrics.get('accounts_receivable'))} |
| Receivables Growth | {pct(metrics.get('receivables_growth'))} |
| Inventory | {money(metrics.get('inventory'))} |
| Inventory Growth | {pct(metrics.get('inventory_growth'))} |
| Goodwill | {money(metrics.get('goodwill'))} |
| Assets | {money(metrics.get('assets'))} |
| Diluted Shares | {metrics.get('diluted_shares') or 'N/A'} |
| Share Growth | {pct(metrics.get('share_growth'))} |
| Effective Tax Rate | {pct(metrics.get('effective_tax_rate'))} |

---

## 4. Forensic Accounting Flags

{flags_md}

---

## 5. Tax / Earnings Quality Flags

Review effective tax rate, one-time tax benefits, deferred tax assets/liabilities, and uncertain tax positions in the 10-K footnotes. This V1 only checks basic XBRL fields.

---

## 6. Read-Between-the-Lines Still Needed

This V1 does not yet compare actual filing wording year-over-year.

Still needed:
1. Risk factor wording changes
2. Revenue recognition policy review
3. Non-GAAP reconciliation
4. Segment disclosure changes
5. Related-party transactions
6. Legal proceedings
7. Debt covenant language
8. Management tone / promotional language

---

## 7. Questions a Hedge Fund Analyst Would Ask

1. Why did operating cash flow differ from net income?
2. Are receivables growing faster than sales?
3. Are inventories building ahead of demand?
4. Are tax benefits sustainable?
5. Is share count rising?
6. Is goodwill at risk of impairment?
7. What risks became more specific in the latest filing?
8. What metric did management stop emphasizing?

---

## 8. Final Research Label

**Label:** {verdict}

Research-only. Paper-trade-only. Not financial advice.
"""

def main():
    ticker = input("Ticker for SEC forensic review: ").strip().upper()
    packet = sec_fetcher.sec_packet_for_ticker(ticker)

    if packet.get("error"):
        print(packet["error"])
        return

    analysis = analyze(packet)
    report = build_report(packet, analysis)

    out = OUT_DIR / f"{ticker}_{TODAY}_sec_forensic_review.md"
    out.write_text(report)

    print(f"SEC forensic review saved: {out}")
    print("Flags:")
    if analysis["flags"]:
        for f in analysis["flags"]:
            print(f" - {f['label']}: {f['severity']}")
    else:
        print(" - No obvious flags from available XBRL checks.")
    print("Research-only. Paper-trade-only. Not financial advice.")

if __name__ == "__main__":
    main()
