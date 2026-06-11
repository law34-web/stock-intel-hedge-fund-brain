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

KEYWORD_GROUPS = {
    "going_concern": [
        "going concern", "substantial doubt", "continue as a going concern"
    ],
    "revenue_recognition": [
        "revenue recognition", "contract assets", "contract liabilities",
        "performance obligation", "variable consideration"
    ],
    "legal_regulatory": [
        "legal proceedings", "litigation", "regulatory", "investigation",
        "subpoena", "settlement", "antitrust"
    ],
    "related_party": [
        "related party", "related-party", "affiliates", "family member"
    ],
    "debt_liquidity": [
        "debt covenant", "covenant", "liquidity", "refinancing",
        "maturity", "credit facility", "default"
    ],
    "tax": [
        "effective tax rate", "deferred tax", "uncertain tax",
        "tax benefit", "valuation allowance", "foreign tax"
    ],
    "non_gaap_adjusted": [
        "non-gaap", "adjusted ebitda", "adjusted net income",
        "restructuring", "impairment", "one-time", "non-recurring"
    ],
    "customer_concentration": [
        "customer concentration", "major customer", "significant customer",
        "10% of revenue", "ten percent of revenue"
    ],
    "inventory_receivables": [
        "inventory", "accounts receivable", "allowance for doubtful",
        "obsolete inventory", "write-down"
    ],
    "goodwill_intangibles": [
        "goodwill", "intangible assets", "impairment", "indefinite-lived"
    ],
}

def clean_html_to_text(html):
    soup = BeautifulSoup(html, "html.parser")

    for tag in soup(["script", "style", "ix:header"]):
        tag.decompose()

    text = soup.get_text("\n")
    text = re.sub(r"\n{3,}", "\n\n", text)
    text = re.sub(r"[ \t]{2,}", " ", text)
    return text.strip()

def load_sec_packet(ticker):
    path = SEC_DIR / f"{ticker}_sec_packet.json"
    if not path.exists:
        raise FileNotFoundError(f"SEC packet not found for {ticker}. Run: echo \"{ticker}\" | python scripts/sec_fetcher.py")

    return json.loads(path.read_text())

def get_latest_filing(packet, form_preference=("10-K", "10-Q")):
    filings = packet.get("latest_filings", [])
    for wanted in form_preference:
        for filing in filings:
            if filing.get("form") == wanted:
                return filing
    return filings[0] if filings else None

def filing_url(packet, filing):
    cik_no_zeros = str(int(packet["cik"]))
    accession_no_dashes = filing["accession"].replace("-", "")
    doc = filing["primary_document"]
    return f"https://www.sec.gov/Archives/edgar/data/{cik_no_zeros}/{accession_no_dashes}/{doc}"

def fetch_filing_text(packet, filing):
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

def snippets_for_keywords(text, terms, max_snips=5):
    text_low = text.lower()
    snippets = []

    for term in terms:
        term_low = term.lower()
        start = 0

        while True:
            idx = text_low.find(term_low, start)
            if idx == -1:
                break

            left = max(0, idx - 350)
            right = min(len(text), idx + 650)
            snippet = text[left:right].replace("\n", " ")
            snippet = re.sub(r"\s+", " ", snippet).strip()

            snippets.append({
                "term": term,
                "snippet": snippet
            })

            start = idx + len(term_low)
            if len(snippets) >= max_snips:
                return snippets

    return snippets

def analyze_text(text):
    findings = {}
    for group, terms in KEYWORD_GROUPS.items():
        snips = snippets_for_keywords(text, terms, max_snips=4)
        findings[group] = {
            "count": len(snips),
            "snippets": snips
        }
    return findings

def severity_for_group(group, count):
    if count == 0:
        return "not found in keyword scan"

    if group in ["going_concern", "related_party", "legal_regulatory", "debt_liquidity"]:
        return "needs deeper review"

    if group in ["non_gaap_adjusted", "tax", "revenue_recognition"]:
        return "watch item"

    return "found"

def build_report(packet, filing, text_path, findings):
    ticker = packet["ticker"]
    company = packet.get("company")
    form = filing.get("form")
    filing_date = filing.get("filing_date")

    rows = []
    details = []

    for group, data in findings.items():
        count = data["count"]
        severity = severity_for_group(group, count)

        rows.append(f"| {group} | {count} | {severity} |")

        if count:
            detail = [f"### {group}"]
            for s in data["snippets"]:
                detail.append(f"- **Term:** `{s['term']}`\n  - Snippet: {s['snippet']}")
            details.append("\n".join(detail))

    detail_text = "\n\n".join(details) if details else "No keyword-based read-between-lines items found."

    report = f"""# Filing Text Review — {ticker}

**Date:** {TODAY}  
**Company:** {company}  
**CIK:** {packet.get("cik")}  
**Filing Reviewed:** {form} filed {filing_date}  
**Primary Document:** {filing.get("primary_document")}  
**Extracted Text File:** `{text_path}`  
**Research-only. Paper-trade-only. Not financial advice*

---

## 1. Executive Summary

This is a V1 filing-language review. It scans the actual SEC filing text for language that a hedge fund analyst, short seller, forensic accountant, or skeptical investor would want to inspect.

This is not a legal/accounting audit. Keyword hits are **not accusations**. They are places to review deeper.

---

## 2. Read-Between-the-Lines Keyword Map

| Area | Hits | Review Status |
|---|---:|---|
{chr(10).join(rows)}

---

## 3. Key Filing-Language Findings

{detail_text}

---

## 4. What This Could Mean

Potential interpretations:

1. **Revenue recognition hits** may mean revenue accounting needs review.
2. **Legal/regulatory hits** may point to litigation or regulatory exposure.
3. **Debt/liquidity hits** may point to financing or covenant risk.
4. **Tax hits** may indicate earnings quality or tax-rate sustainability questions.
5. **Non-GAAP / adjusted hits** may indicate management is emphasizing adjusted performance.
6. **Goodwill/intangible hits** may point to acquisition or impairment risk.
7. **Related-party hits** may point to governance/conflict review needs.

Do not treat keyword hits as proof. Treat them as investigation leads.

---

## 5. Questions a Hedge Fund Analyst Would Ask

1. Which risk factors became more specific versus prior filings?
2. Did management change how it describes revenue recognition?
3. Are legal/regulatory disclosures becoming more severe?
4. Are tax benefits sustainable or one-time?
5. Are adjusted metrics being emphasized more than GAAP metrics?
6. Are goodwill/intangible balances at impairment risk?
7. Are there customer concentration issues?
8. Are debt covenants or maturity schedules becoming more important?
9. Did management stop discussing any important KPI?
10. What would a short seller attack first?

---

## 6. Missing Evidence Checklist

Still needed for a stronger review:

- Prior-year filing comparison
- Exact section extraction
- Risk factor diff
- Management discussion and analysis comparison
- Footnote-specific tax review
- Non-GAAP reconciliation extraction
- Earnings transcript review

---

## 7. Final Review Label

**Label:** FILING TEXT REVIEW COMPLETE — NEEDS HUMAN READING OF FLAGGED SNIPPETS

Research-only. Paper-trade-only. Not financial advice.
"""
    return report

def main():
    ticker = input("Ticker for filing text review: ").strip().upper()
    packet_path = SEC_DIR / f"{ticker}_sec_packet.json"

    if not packet_path.exists():
        print(f"No SEC packet found for {ticker}. Running sec_fetcher first is required:")
        print(f'echo "{ticker}" | python scripts/sec_fetcher.py')
        return

    packet = json.loads(packet_path.read_text())
    filing = get_latest_filing(packet, form_preference=("10-K", "10-Q"))

    if not filing:
        print("No 10-K or 10-Q found in SEC packet.")
        return

    print(f"Fetching/reading {filing['form']} {filing['filing_date']} for {ticker}...")
    text, text_path = fetch_filing_text(packet, filing)

    findings = analyze_text(text)
    report = build_report(packet, filing, text_path, findings)

    out = OUT_DIR / f"{ticker}_{filing['form']}_{filing['filing_date']}_{TODAY}_filing_text_review.md"
    out.write_text(report)

    print(f"Filing text review saved: {out}")
    print(f"Extracted text saved: {text_path}")
    print("Research-only. Paper-trade-only. Not financial advice.")

if __name__ == "__main__":
    main()
