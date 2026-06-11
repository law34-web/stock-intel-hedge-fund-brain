from pathlib import Path
from datetime import datetime
import re

ROOT = Path.cwd()
TODAY = datetime.now().strftime("%Y-%m-%d")

OUT_DIR = ROOT / "investment_committee"
OUT_DIR.mkdir(exist_ok=True)

def newest(pattern):
    files = sorted(ROOT.glob(pattern), key=lambda p: p.stat().st_mtime, reverse=True)
    return files[0] if files else None

def read(path):
    return path.read_text(errors="ignore") if path and path.exists() else ""

def grab_lines(text, keys, limit=20):
    if isinstance(keys, str):
        keys = [keys]
    rows = []
    for line in text.splitlines():
        for key in keys:
            if key.lower() in line.lower():
                rows.append(line.strip())
                break
        if len(rows) >= limit:
            break
    return rows

def extract_decision(power_text):
    keys = [
        "AI Research Decision",
        "Confidence Score",
        "Confidence:",
        "Data Quality Score",
        "Data Quality:",
        "Plain-English conclusion",
        "Query Type",
        "Ticker/Asset"
    ]
    lines = grab_lines(power_text, keys, limit=20)
    return "\n".join(lines) if lines else "Decision lines not found."

def extract_biggest_watch_items(diff_text):
    m = re.search(r"## 2\. Biggest Watch Items(.*?)(?:---|## 3\.)", diff_text, flags=re.S)
    if not m:
        return "- No prior-year filing watch items found."
    block = m.group(1).strip()
    return block if block else "- No prior-year filing watch items found."

def extract_keyword_map(filing_text):
    m = re.search(r"## 2\. Read-Between-the-Lines Keyword Map(.*?)(?:---|## 3\.)", filing_text, flags=re.S)
    if not m:
        return "No company filing keyword map available."
    return m.group(1).strip()

def is_etf_or_index(power_text, ticker, sec, filing, diff):
    text = power_text.lower()
    if "etf_or_index_fund" in text:
        return True
    if "dca ok" in text and not sec and not filing and not diff:
        return True
    common_etfs = {"VOO", "VTI", "QQQ", "SPY", "SCHD", "VEA", "VWO", "BND", "VXUS", "IVV"}
    return ticker.upper() in common_etfs and not sec and not filing and not diff

def build_etf_report(ticker, power, power_text):
    decision_block = extract_decision(power_text)

    return f"""# Investment Committee Summary — {ticker}

**Date:** {TODAY}  
**Asset Type:** ETF / Index Fund  
**Research-only. Paper-trade-only. Not financial advice.**

---

## 1. IC Decision Snapshot

{decision_block}

**Working IC View:**  
This is an ETF/index-fund allocation memo, not a single-company diligence memo.

---

## 2. Files Reviewed

- Power memo: `{power}`
- SEC forensic review: `Not applicable for ETF/index fund in current V1 pipeline`
- Filing text review: `Not applicable`
- Filing section digest: `Not applicable`
- Prior-year filing diff: `Not applicable`

---

## 3. What Actually Matters for {ticker}

For an ETF/index fund, the key question is not “is the company good?” The key question is:

**Is this a good long-term allocation vehicle at tht position size and buying rhythm?**

Primary diligence items:

1. Expense ratio.
2. Index tracked.
3. Diversification.
4. Top holdings concentration.
5. Sector concentration.
6. Tax efficiency.
7. Liquidity and bid/ask spread.
8. Long-term drawdown tolerance.
9. Whether to lump sum or dollar-cost average.
10. Fit with the rest of the portfolio.

---

## 4. Main Risks

1. Market-wide valuation risk.
2. Concentration in mega-cap technology names.
3. Sequence-of-returns risk if buying heavily before a drawdown.
4. Behavioral risk — selling during volatility.
5. Overlap risk if the portfolio already owns similar funds or large-cap tech stocks.

---

## 5. Bull Case

1. Low-cost broad market exposure.
2. Strong diversification versus single-stock picking.
3. Simple dollar-cost averaging vehicle.
4. Lower company-specific blowup risk.
5. Historically strong long-term U.S. equity compounding.

---

## 6. Missing Evidence Before Stronger Decision

Add later:

1. Current price versus 52-week range.
2. Expense rao.
3. Top 10 holdings.
4. Sector exposure.
5. 1-year, 3-year, 5-year, and 10-year return history.
6. Max drawdown.
7. Portfolio overlap with existing holdings.
8. Comparison versus QQQ, VTI, SPY, and SCHD.

---

## 7. Final IC Label

**Label:** DCA OK  
**Confidence:** Medium-High  
**Reason:** The V1 system treats {ticker} as an ETF/index-fund allocation candidate. Company-level SEC forensic review is intentionally skipped because this is not a single operating company.

Research-only. Paper-trade-only. Not financial advice.
"""

def build_company_report(ticker, power, sec, filing, section, diff, power_text, sec_text, filing_text, diff_text):
    decision_block = extract_decision(power_text)
    watch_items = extract_biggest_watch_items(diff_text)
    keyword_map = extract_keyword_map(filing_text)

    sec_flags = "\n".join(
        grab_lines(sec_text, ["No obvious", "red flag", "Flags:"], limit=10)
    )
    if not sec_flags:
        sec_flags = "No SEC forensic flag summary found."

    return f"""# Investment Committee Summary — {ticker}

**Date:** {TODAY}  
**Asset Type:** Single Company  
**Research-only. Paper-trade-only. Not financial advice.**

---

## 1. IC Decision Snapshot

{decision_block}

**Working IC View:**  
Do not make a real-money decision from this alone. This is a paper-tracking / watchlist research memo.

---

## 2. Files Reviewed

- Power memo: `{power}`
- SEC forensic review: `{sec}`
- Filing text review: `{filing}`
- Filing section digest: `{section}`
- Prior-year filing diff: `{diff}`

---

## 3. Biggest Filing Change Signals

{watch_items}

---

## 4. Filing-Language Keyword Map

{keyword_map}

---

## 5. SEC / XBRL Forensic Summary

{sec_flags}

---

## 6. What Actually Matters

The strongest signals to review manually are the biggest filing-language changes and any SEC/XBRL forensic flags. Treat keyword hits as investigation leads, not accusations.

---

## 7. Short Seller Attack Angle

A skeptical analyst would ask:

1. Did risk-factor language become more specific?
2. Did lel/regulatory language intensify?
3. Did margin pressure language increase?
4. Did liquidity, debt, tax, or impairment language worsen?
5. Is management moving from hypothetical risk to actual event?
6. Is the market already pricing the risk?

---

## 8. Bull Case Angle

The bull case should be judged against:

1. Revenue durability.
2. Margin quality.
3. Balance-sheet strength.
4. Cash generation.
5. Competitive advantage.
6. Valuation.
7. Whether SEC-language risks are manageable.

---

## 9. Missing Evidence Before Stronger Decision

Needed next:

1. Exact legal proceedings section.
2. Exact tax footnote.
3. Sentence-by-sentence risk factor diff.
4. Earnings transcript review.
5. Valuation model.
6. Peer comparison.
7. Analyst expectations layer.

---

## 10. Final IC Label

**Label:** Review Required  
**Confidence:** Medium  
**Reason:** Single-company diligence requires manual review of the filing-language changes, forensic checks, valuation, and transcript evidence.

Research-only. Paper-trade-only. Not financial advice.
"""

def main():
    ticker = input("Ticker for IC summary: ").strip().upper()

    power = newest(f"final_memos/{ticker}_*_power_research_v2_memo.md")
    sec = newest(f"sec_outputs/{ticker}_*_sec_forensic_review.md")
    filing = newest(f"filing_reviews/{ticker}_10-K_*_filing_text_review.md")
    section = newest(f"filing_reviews/{ticker}_*_filing_section_digest.md")
    diff = newest(f"filing_reviews/{ticker}_*_prior_year_filing_diff.md")

    power_text = read(power)
    sec_text = read(sec)
    filing_text = read(filing)
    diff_text = read(diff)

    if is_etf_or_index(power_text, ticker, sec, filing, diff):
        report = build_etf_report(ticker, power, power_text)
    else:
        report = build_company_report(
            ticker, power, sec, filing, section, diff,
            power_text, sec_text, filing_text, diff_text
        )

    out = OUT_DIR / f"{ticker}_{TODAY}_investment_committee_summary.md"
    out.write_text(report)

    print(f"Investment committee summary saved: {out}")
    print("Research-only. Paper-trade-only. Not financial advice.")

if __name__ == "__main__":
    main()
