from pathlib import Path
import json
import time
import requests

ROOT = Path.cwd()
SEC_DIR = ROOT / "sec_filings"
SEC_DIR.mkdir(exist_ok=True)

HEADERS = {
    "User-Agent": "Stock Intel Hedge Fund Brain justuslaw34@gmail.com",
    "Accept-Encoding": "gzip, deflate",
}

def get_ticker_map():
    path = SEC_DIR / "company_tickers.json"
    if path.exists():
        return json.loads(path.read_text())

    url = "https://www.sec.gov/files/company_tickers.json"
    r = requests.get(url, headers=HEADERS, timeout=30)
    r.raise_for_status()
    path.write_text(r.text)
    time.sleep(0.2)
    return r.json()

def ticker_to_cik(ticker: str):
    ticker = ticker.upper().strip()
    data = get_ticker_map()

    for _, row in data.items():
        if row.get("ticker", "").upper() == ticker:
            return str(row["cik_str"]).zfill(10), row.get("title")
    return None, None

def get_submissions(cik10: str):
    path = SEC_DIR / f"CIK{cik10}_submissions.json"
    if path.exists():
        return json.loads(path.read_text())

    url = f"https://data.sec.gov/submissions/CIK{cik10}.json"
    r = requests.get(url, headers=HEADERS, timeout=30)
    r.raise_for_status()
    path.write_text(r.text)
    time.sleep(0.2)
    return r.json()

def get_companyfacts(cik10: str):
    cik10 = str(cik10).zfill(10)
    path = SEC_DIR / f"CIK{cik10}_companyfacts.json"
    if path.exists():
        return json.loads(path.read_text())

    url = f"https://data.sec.gov/api/xbrl/companyfacts/CIK{cik10}.json"
    r = requests.get(url, headers=HEADERS, timeout=30)

    if r.status_code == 404:
        return {"facts": {}, "warning": f"No companyfacts found for CIK{cik10}"}

    r.raise_for_status()
    path.write_text(r.text)
    time.sleep(0.2)
    return r.json()

def latest_filings(submissions, forms=("10-K", "10-Q", "S-1")):
    recent = submissions.get("filings", {}).get("recent", {})
    forms_list = recent.get("form", [])
    dates = recent.get("filingDate", [])
    accession = recent.get("accessionNumber", [])
    primary_docs = recent.get("primaryDocument", [])

    out = []
    for i, form in enumerate(forms_list):
        if form in forms:
            out.append({
                "form": form,
                "filing_date": dates[i] if i < len(dates) else "",
                "accession": accession[i] if i < len(accession) else "",
                "primary_document": primary_docs[i] if i < len(primary_docs) else "",
            })
    return out[:50]

def extract_recent_us_gaap_metrics(companyfacts):
    facts = companyfacts.get("facts", {}).get("us-gaap", {})
    wanted = {
        "Revenues": "revenue",
        "RevenueFromContractWithCustomerExcludingAssessedTax": "revenue_contract",
        "NetIncomeLoss": "net_income",
        "NetCashProvidedByUsedInOperatingActivities": "operating_cash_flow",
        "Assets": "assets",
        "Liabilities": "liabilities",
        "StockholdersEquity": "stockholders_equity",
        "CashAndCashEquivalentsAtCarryingValue": "cash",
        "LongTermDebtCurrent": "current_long_term_debt",
        "LongTermDebtNoncurrent": "long_term_debt",
        "AccountsReceivableNetCurrent": "accounts_receivable",
        "InventoryNet": "inventory",
        "Goodwill": "goodwill",
        "CommonStocksIncludingAdditionalPaidInCapital": "common_stock_apic",
        "WeightedAverageNumberOfDilutedSharesOutstanding": "diluted_shares",
        "IncomeTaxExpenseBenefit": "income_tax_expense",
        "IncomeLossFromContinuingOperationsBeforeIncomeTaxesExtraordinaryItemsNoncontrollingInterest": "pretax_income",
    }

    result = {}
    for tag, label in wanted.items():
        item = facts.get(tag)
        if not item:
            continue

        units = item.get("units", {})
        unit_values = []
        for unit, arr in units.items():
            for row in arr:
                if "val" in row and "end" in row:
                    unit_values.append({
                        "tag": tag,
                        "label": label,
                        "unit": unit,
                        "val": row.get("val"),
                        "end": row.get("end"),
                        "fy": row.get("fy"),
                        "fp": row.get("fp"),
                        "form": row.get("form"),
                        "filed": row.get("filed"),
                    })

        unit_values = sorted(unit_values, key=lambda x: (x.get("end") or "", x.get("filed") or ""), reverse=True)
        if unit_values:
            result[label] = unit_values[:5]

    return result

def sec_packet_for_ticker(ticker: str):
    cik10, company = ticker_to_cik(ticker)
    if not cik10:
        return {"ticker": ticker, "error": "CIK not found"}

    submissions = get_submissions(cik10)
    facts = get_companyfacts(cik10)

    return {
        "ticker": ticker.upper(),
        "company": company,
        "cik": cik10,
        "latest_filings": latest_filings(submissions),
        "recent_metrics": extract_recent_us_gaap_metrics(facts),
    }

def main():
    ticker = input("Ticker for SEC fetch: ").strip().upper()
    packet = sec_packet_for_ticker(ticker)

    out = SEC_DIR / f"{ticker}_sec_packet.json"
    out.write_text(json.dumps(packet, indent=2))

    print(f"Saved SEC packet: {out}")
    if packet.get("error"):
        print(packet["error"])
        return

    print(f"Company: {packet.get('company')}")
    print(f"CIK: {packet.get('cik')}")
    print("Latest filings:")
    for f in packet.get("latest_filings", [])[:5]:
        print(f"  {f['form']} | {f['filing_date']} | {f['primary_document']}")

if __name__ == "__main__":
    main()
