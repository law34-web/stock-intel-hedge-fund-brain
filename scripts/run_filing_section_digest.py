from pathlib import Path
from datetime import datetime
import re

ROOT = Path.cwd()
TODAY = datetime.now().strftime("%Y-%m-%d")

TEXT_DIR = ROOT / "filing_texts"
OUT_DIR = ROOT / "filing_reviews"
OUT_DIR.mkdir(exist_ok=True)

THEMES = {
    "Tariffs / trade / geopolitical": ["tariff", "tariffs", "trade", "geopolitical", "china", "taiwan", "export", "import"],
    "Supply chain": ["single-source", "limited sources", "outsourcing partners", "component", "supplier", "manufacturing"],
    "Competition / margin pressure": ["competition", "competitive", "price competition", "gross margin", "gross margins", "low cost"],
    "AI / privacy / cybersecurity": ["artificial intelligence", "machine learning", "cybersecurity", "ransomware", "privacy", "data security"],
    "Legal / regulatory / antitrust": ["antitrust", "investigation", "litigation", "legal proceedings", "Digital Markets Act", "DMA", "DOJ"],
    "Tax": ["effective tax rate", "deferred tax", "uncertain tax", "tax laws", "tax rates", "tax benefit"],
    "Debt / liquidity / credit": ["debt", "liquidity", "credit", "interest rates", "maturity", "financial instruments"],
    "Revenue / gross margin": ["net sales", "gross margin", "revenue", "single product category", "services", "iPhone"],
    "Adjusted / non-GAAP": ["non-gaap", "adjusted", "restructuring", "impairment", "one-time", "non-recurring"],
}

SECTION_MARKERS = [
    "Item 1. Business",
    "Item 1A. Risk Factors",
    "Item 1C. Cybersecurity",
    "Item 3. Legal Proceedings",
    "Item 7. Management",
    "Item 7A. Quantitative and Qualitative Disclosures",
    "Item 8. Financial Statements",
    "Item 9A. Controls and Procedures",
]

def newest_text_file(ticker):
    files = list(TEXT_DIR.glob(f"{ticker}_*.txt"))

    def filing_date(path):
        m = re.search(r"_(20\\d{2}-\\d{2}-\\d{2})_", path.name)
        return m.group(1) if m else "0000-00-00"

    files = sorted(files, key=filing_date, reverse=True)
    return files[0] if files else None

def find_snippets(text, term, limit=3):
    out = []
    low = text.lower()
    term_low = term.lower()
    start = 0

    while len(out) < limit:
        idx = low.find(term_low, start)
        if idx == -1:
            break

        left = max(0, idx - 250)
        right = min(len(text), idx + 550)
        snip = re.sub(r"\s+", " ", text[left:right]).strip()
        out.append(snip)
        start = idx + len(term_low)

    return out

def theme_scan(text):
    rows = []
    details = []

    for theme, terms in THEMES.items():
        hits = []

        for term in terms:
            snips = find_snippets(text, term, limit=2)
            for snip in snips:
                hits.append((term, snip))

        rows.append(f"| {theme} | {len(hits)} | {'found' if hits else 'not found'} |")

        if hits:
            details.append(f"## {theme}")
            for term, snip in hits[:8]:
                details.append(f"- **{term}:** {snip}")
            details.append("")

    return rows, details

def section_presence(text):
    lines = []

    for marker in SECTION_MARKERS:
        found = marker.lower() in text.lower()
        status = "found" if found else "not clearly found"
        lines.append(f"| {marker} | {status} |")

    return lines

def main():
    ticker = input("Ticker for filing section digest: ").strip().upper()
    text_file = newest_text_file(ticker)

    if not text_file:
        print(f"No filing text found for {ticker}. Run:")
        print(f'echo "{ticker}" | python scripts/run_filing_text_review.py')
        return

    text = text_file.read_text(errors="ignore")

    theme_rows, detail_blocks = theme_scan(text)
    section_rows = section_presence(text)

    report = f"""# Filing Section Digest + Read-Between-the-Lines Review — {ticker}

**Date:** {TODAY}  
**Source Text:** `{text_file}`  
**Research-only. Paper-trade-only. Not financial advice.**

---

## 1. Executive Summary

This report scans extracted SEC filing text for language a hedge fund analyst, short seller, forensic accountant, tax-aware investor, and skeptical portfolio manager would review.

Keyword hits are **investigation leads**, not accusations.

---

## 2. Maj Section Presence

| Section | Status |
|---|---|
{chr(10).join(section_rows)}

---

## 3. Theme Map

| Theme | Hits | Status |
|---|---:|---|
{chr(10).join(theme_rows)}

---

## 4. Read-Between-the-Lines Findings

{chr(10).join(detail_blocks) if detail_blocks else "No major theme hits found."}

---

## 5. Short Seller Attack Checklist

1. Product concentration / iPhone dependence
2. China / Taiwan / India / Vietnam supply-chain exposure
3. Tariff and trade restriction pressure
4. Gross margin compression risk
5. App Store / antitrust / DMA legal risk
6. Google search distribution revenue risk
7. AI / privacy / cybersecurity liability expansion
8. Tax-rate sustainability
9. Services growth quality
10. Valuation already pricing perfection

---

## 6. Missing Evidence Checklist

Next version should compare this filing against the prior-year filing and detect wording changes.

Need:

1. Risk factor diff
2. MD&A diff
3. Tax footnote extraction
4. Legal proceedings diff
5. Revenue recognition policy extraction
6. Non-GAAP / adjusted metric extraction
7. Earnings transcript review

---

## 7. Final Label

**FILING SECTION DIGEST COMPLETE — NEEDS HUMAN REVIEW OF FLAGGED SECTIONS**

Research-only. Paper-trade-only. Not financial advice.
"""

    out = OUT_DIR / f"{ticker}_{TODAY}_filing_section_digest.md"
    out.write_text(report)

    print(f"Filing section digest saved: {out}")
    print("Research-only. Paper-trade-only. Not financial advice.")

if __name__ == "__main__":
    main()
