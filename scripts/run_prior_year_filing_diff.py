from pathlib import Path
from datetime import datetime
import json
import re
import time
import requests
from bs4 import BeautifulSoup

ROOT = Path.cwd()
TODAY = datetime.now().strftime("%Y-%m-%d")

SEC_DIR = ROOT / "sec_filings"
TEXT_DIR = ROOT / "filing_texts"
OUT_DIR = ROOT / "filing_reviews"

TEXT_DIR.mkdir(exist_ok=True)
OUT_DIR.mkdir(exist_ok=True)

HEADERS = {
    "User-Agent": "Stock Intel Hedge Fund Brain justuslaw34@gmail.com",
    "Accept-Encoding": "gzip, deflate",
}

THEMES = {
    "tariffs_trade_geopolitical": ["tariff", "tariffs", "trade", "geopolitical", "china", "taiwan", "export", "import", "restrictions"],
    "supply_chain": ["single-source", "limited sources", "outsourcing partners", "component", "supplier", "manufacturing", "logistics"],
    "competition_margin_pressure": ["competition", "competitive", "price competition", "gross margin", "gross margins", "downward pressure", "low cost"],
    "ai_privacy_cyber": ["artificial intelligence", "machine learning", "cybersecurity", "ransomware", "privacy", "data security", "personal data"],
    "legal_regulatory_antitrust": ["antitrust", "investigation", "litigation", "legal proceedings", "Digital Markets Act", "DMA", "DOJ", "government investigations"],
    "tax": ["effective tax rate", "deferred tax", "uncertain tax", "tax laws", "tax rates", "tax benefit", "valuation allowance"],
    "debt_liquidity_credit": ["debt", "liquidity", "credit", "interest rates", "maturity", "financial instruments"],
    "revenue_gross_margin": ["net sales", "gross margin", "gross margins", "revenue", "single product category", "services", "iPhone"],
    "impairment_inventory": ["impairment", "inventory", "write-down", "write-offs", "purchase commitments", "obsolete"],
}

def clean_html_to_text(html):
    soup = BeautifulSoup(html, "html.parser")
    for tag in soup(["script", "style", "ix:header"]):
        tag.decompose()

    text = soup.get_text("\n")
    text = re.sub(r"\r", "\n", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    text = re.sub(r"[ \t]{2,}", " ", text)
    return text.strip()

def filing_url(packet, filing):
    cik_no_zeros = str(int(packet["cik"]))
    accession_no_dashes = filing["accession"].replace("-", "")
    doc = filing["primary_document"]
    return f"https://www.sec.gov/Archives/edgar/data/{cik_no_zeros}/{accession_no_dashes}/{doc}"

def fetch_or_load_text(packet, filing):
    ticker = packet["ticker"]
    form = filing["form"]
    filing_date = filing["filing_date"]
    doc = filing["primary_document"]

    out_text = TEXT_DIR / f"{ticker}_{form}_{filing_date}_{doc}.txt"

    if out_text.exists():
        return out_text.read_text(errors="ignore"), out_text

    url = filing_url(packet, filing)
    r = requests.get(url, headers=HEADERS, timeout=45)
    r.raise_for_status()
    time.sleep(0.2)

    text = clean_html_to_text(r.text)
    out_text.write_text(text, errors="ignore")
    return text, out_text

def get_two_latest_10ks(packet):
    filings = []

    for filing in packet.get("latest_filings", []):
        if filing.get("form") == "10-K":
            filings.append(filing)

    filings = sorted(filings, key=lambda x: x.get("filing_date", ""), reverse=True)
    return filings[:2]

def count_terms(text):
    low = text.lower()
    output = {}

    for theme, terms in THEMES.items():
        total = 0
        term_counts = {}

        for term in terms:
            count = low.count(term.lower())
            term_counts[term] = count
            total += count

        output[theme] = {
            "total": total,
            "terms": term_counts,
        }

    return output

def make_diff_rows(new_counts, old_counts):
    rows = []
    detail_blocks = []

    for theme in THEMES:
        new_total = new_counts[theme]["total"]
        old_total = old_counts[theme]["total"]
        delta = new_total - old_total

        if delta > 0:
            direction = "increased"
        elif delta < 0:
            direction = "decreased"
        else:
            direction = "flat"

        rows.append(f"| {theme} | {old_total} | {new_total} | {delta:+} | {direction} |")

        changes = []

        for term in THEMES[theme]:
            old_count = old_counts[theme]["terms"].get(term, 0)
            new_count = new_counts[theme]["terms"].get(term, 0)
            diff = new_count - old_count

            if diff != 0:
                changes.append((term, old_count, new_count, diff))

        changes.sort(key=lambda x: abs(x[3]), reverse=True)

        if changes:
            detail_blocks.append(f"### {theme}")
            for term, old_count, new_count, diff in changes[:10]:
                detail_blocks.append(f"- `{term}`: {old_count} → {new_count} ({diff:+})")
            detail_blocks.append("")

    return rows, detail_blocks

def build_report(ticker, new_filing, old_filing, new_path, old_path, new_text, old_text):
    new_counts = count_terms(new_text)
    old_counts = count_terms(old_text)

    rows, detail_blocks = make_diff_rows(new_counts, old_counts)

    biggest = []

    for theme in THEMES:
        new_total = new_counts[theme]["total"]
        old_total = old_counts[theme]["total"]
        delta = new_total - old_total
        biggest.append((theme, old_total, new_total, delta))

    biggest.sort(key=lambda x: abs(x[3]), reverse=True)

    watch_items = [x for x in biggest if abs(x[3]) >= 3][:8]

    if watch_items:
        watch_text = "\n".join(
            [f"- **{theme}** changed by {delta:+} hits ({old_total} → {new_total})."
             for theme, old_total, new_total, delta in watch_items]
        )
    else:
        watch_text = "- No major keyword-count changes detected by V1."

    report = f"""# Prior-Year Filing Diff — {ticker}

**Date:** {TODAY}  
**Latest Filing:** {new_filing.get("form")} filed {new_filing.get("filing_date")}  
**Prior Filing:** {old_filing.get("form")} filed {old_filing.get("filing_date")}  
**Latest Text:** `{new_path}`  
**Prior Text:** `{old_path}`  
**Research-only. Paper-trade-only. Not financial advice.**

---

## 1. Executiummary

This compares the latest 10-K against the prior 10-K using theme-based keyword counts.

This is not a legal/accounting audit. It is a change-detection tool that points a human analyst toward filing language that deserves deeper reading.

---

## 2. Biggest Watch Items

{watch_text}

---

## 3. Theme Diff Table

| Theme | Prior 10-K Hits | Latest 10-K Hits | Delta | Direction |
|---|---:|---:|---:|---|
{chr(10).join(rows)}

---

## 4. Term-Level Changes

{chr(10).join(detail_blocks) if detail_blocks else "No term-level changes detected."}

---

## 5. Read-Between-the-Lines Questions

1. Did legal/regulatory language intensify?
2. Did tariff/trade/geopolitical language expand?
3. Did AI/privacy/cybersecurity risk language expand?
4. Did margin pressure or competition wording increase?
5. Did debt/liquidity/tax language become more prominent?
6. Did inventory/impairment language change?
7. Did management add new language because the risk became more real?
8. Did management remove language that used to be emphasized?

---

## 6. Short Seller / Analyst Follow-Up

If a theme increased materially, inspect the exact filing section around it and ask:

1. Is the language more specific than last year?
2. Is management moving from hypothetical risk to actual event?
3. Does the language connect to current earnings pressure?
4. Is the market already pricing this risk?
5. Does the risk undermine the bull thesis?

---

## 7. Final Label

**PRIOR-YEAR FILING DIFF COMPLETE — NEEDS HUMAN REVIEW OF BIGGEST CHANGES**

Research-only. Paper-trade-only. Not financial advice.
"""

    return report

def main():
    ticker = input("Ticker for prior-year filing diff: ").strip().upper()

    packet_path = SEC_DIR / f"{ticker}_sec_packet.json"

    if not packet_path.exists():
        print(f"No SEC packet found for {ticker}. Run:")
        print(f'echo "{ticker}" | python scripts/sec_fetcher.py')
        return

    packet = json.loads(packet_path.read_text())
    filings = get_two_latest_10ks(packet)

    if len(filings) < 2:
        print("Need at least two 10-K filings in SEC packet.")
        print("Run sec_fetcher again or expand latest_filings to keep more SEC filings.")
        return

    new_filing = filings[0]
    old_filing = filings[1]

    print(f"Loading latest 10-K: {new_filing.get('filing_date')}")
    new_text, new_path = fetch_or_load_text(packet, new_filing)

    print(f"Loading prior 10-K: {old_filing.get('filing_date')}")
    old_text, old_path = fetch_or_load_text(packet, old_filing)

    report = build_report(ticker, new_filing, old_filing, new_path, old_path, new_text, old_text)

    out = OUT_DIR / f"{ticker}_{TODAY}_prior_year_filing_diff.md"
    out.write_text(report)

    print(f"Prior-year filing diff saved: {out}")
    print("Research-only. Paper-trade-only. Not financial advice.")

if __name__ == "__main__":
    main()
