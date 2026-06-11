"""
Data Layer Plugin Registry — future source slots (not required for V1).
"""

PLUGINS = [
    {"name": "sec_companyfacts", "status": "placeholder", "requires_paid_api": False,
     "description": "SEC XBRL companyfacts API for audited financials"},
    {"name": "edgar_filings", "status": "placeholder", "requires_paid_api": False,
     "description": "EDGAR filing retrieval (10-K, 10-Q, S-1)"},
    {"name": "earnings_transcripts", "status": "placeholder", "requires_paid_api": False,
     "description": "Earnings call transcript ingestion"},
    {"name": "insider_transactions", "status": "placeholder", "requires_paid_api": False,
     "description": "Form 4 insider buy/sell data"},
    {"name": "institutional_ownership", "status": "placeholder", "requires_paid_api": False,
     "description": "13F institutional holdings"},
    {"name": "short_interest", "status": "placeholder", "requires_paid_api": False,
     "description": "Short interest and days to cover"},
    {"name": "analyst_estimates", "status": "placeholder", "requires_paid_api": False,
     "description": "Consensus estimates and revisions"},
    {"name": "options_volatility", "status": "placeholder", "requires_paid_api": False,
     "description": "Implied vol and options market structure"},
    {"name": "macro_sector", "status": "placeholder", "requires_paid_api": False,
     "description": "Macro and sector regime context"},
]


def format_plugin_status() -> str:
    lines = ["| Plugin | Status | Paid API | Description |", "|--------|--------|----------|-------------|"]
    for p in PLUGINS:
        paid = "Yes" if p["requires_paid_api"] else "No"
        lines.append(f"| {p['name']} | {p['status']} | {paid} | {p['description']} |")
    return "\n".join(lines)
