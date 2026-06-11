"""
Query Router — classifies every user input into a research workflow.
"""

import re
from enum import Enum
from typing import Optional


class QueryType(str, Enum):
    SINGLE_STOCK = "SINGLE_STOCK"
    ETF_OR_INDEX_FUND = "ETF_OR_INDEX_FUND"
    COMPARISON = "COMPARISON"
    GENERAL_INVESTMENT_QUESTION = "GENERAL_INVESTMENT_QUESTION"
    FORENSIC_ACCOUNTING_REVIEW = "FORENSIC_ACCOUNTING_REVIEW"
    TAX_STRATEGY_REVIEW = "TAX_STRATEGY_REVIEW"
    PROSPECTUS_OR_FILING_REVIEW = "PROSPECTUS_OR_FILING_REVIEW"
    EARNINGS_TRANSCRIPT_REVIEW = "EARNINGS_TRANSCRIPT_REVIEW"
    MANAGEMENT_GOVERNANCE_REVIEW = "MANAGEMENT_GOVERNANCE_REVIEW"
    UNKNOWN = "UNKNOWN"


KNOWN_ETFS = {
    "VOO", "QQQ", "SPY", "VTI", "IVV", "SCHD", "VGT", "ARKK", "IWM", "DIA",
    "VEA", "VWO", "BND", "AGG", "XLK", "XLF", "XLE", "SMH", "SOXX",
}

FORENSIC_KEYWORDS = [
    "forensic", "red flag", "fraud", "accounting", "revenue recognition",
    "cash flow divergence", "receivables", "going concern", "auditor",
    "related-party", "dilution", "goodwill", "restatement",
]

TAX_KEYWORDS = [
    "tax", "effective tax rate", "deferred tax", "valuation allowance",
    "uncertain tax position", "eps flattered",
]

GOVERNANCE_KEYWORDS = [
    "governance", "management", "insider", "compensation", "board",
    "related party", "capital allocation", "buyback",
]

FILING_KEYWORDS = [
    "10-k", "10k", "10-q", "10q", "s-1", "s1", "prospectus", "filing", "sec",
]

TRANSCRIPT_KEYWORDS = [
    "earnings call", "transcript", "investor deck", "presentation",
]

COMPARISON_PATTERN = re.compile(
    r"\b(\w{1,5})\s+(?:vs\.?|versus|compared to|or)\s+(\w{1,5})\b", re.I
)
TICKER_PATTERN = re.compile(r"^[A-Z]{1,5}$")


def classify_query(user_input: str) -> dict:
    """
    Classify user input and extract entities.

    Returns dict with query_type, tickers, comparison_pair, raw_input, asset_label.
    """
    raw = user_input.strip()
    lower = raw.lower()

    # Comparison (e.g. VOO vs QQQ)
    comp_match = COMPARISON_PATTERN.search(raw)
    if comp_match:
        left, right = comp_match.group(1).upper(), comp_match.group(2).upper()
        return _result(QueryType.COMPARISON, raw, tickers=[left, right], pair=(left, right))

    # Filing / prospectus review
    if any(k in lower for k in FILING_KEYWORDS):
        ticker = _extract_ticker(raw)
        return _result(QueryType.PROSPECTUS_OR_FILING_REVIEW, raw, tickers=[ticker] if ticker else [])

    # Earnings transcript
    if any(k in lower for k in TRANSCRIPT_KEYWORDS):
        ticker = _extract_ticker(raw)
        return _result(QueryType.EARNINGS_TRANSCRIPT_REVIEW, raw, tickers=[ticker] if ticker else [])

    # Forensic accounting
    if any(k in lower for k in FORENSIC_KEYWORDS):
        ticker = _extract_ticker(raw)
        return _result(QueryType.FORENSIC_ACCOUNTING_REVIEW, raw, tickers=[ticker] if ticker else [])

    # Tax strategy
    if any(k in lower for k in TAX_KEYWORDS):
        ticker = _extract_ticker(raw)
        return _result(QueryType.TAX_STRATEGY_REVIEW, raw, tickers=[ticker] if ticker else [])

    # Management / governance
    if any(k in lower for k in GOVERNANCE_KEYWORDS):
        ticker = _extract_ticker(raw)
        return _result(QueryType.MANAGEMENT_GOVERNANCE_REVIEW, raw, tickers=[ticker] if ticker else [])

    # Plain ticker or ETF symbol
    token = raw.upper().split()[0] if raw.split() else raw.upper()
    if TICKER_PATTERN.match(token):
        if token in KNOWN_ETFS:
            return _result(QueryType.ETF_OR_INDEX_FUND, raw, tickers=[token])
        return _result(QueryType.SINGLE_STOCK, raw, tickers=[token])

    # Extract embedded ticker from question
    embedded = _extract_ticker(raw)
    if embedded:
        if embedded in KNOWN_ETFS:
            return _result(QueryType.ETF_OR_INDEX_FUND, raw, tickers=[embedded])
        return _result(QueryType.SINGLE_STOCK, raw, tickers=[embedded])

    if "?" in raw or len(raw.split()) > 3:
        return _result(QueryType.GENERAL_INVESTMENT_QUESTION, raw, tickers=[])

    return _result(QueryType.UNKNOWN, raw, tickers=[])


def _extract_ticker(text: str) -> Optional[str]:
    words = re.findall(r"\b[A-Z]{1,5}\b", text.upper())
    for w in words:
        if w in KNOWN_ETFS or (len(w) >= 2 and w.isalpha()):
            return w
    return None


def _result(
    query_type: QueryType,
    raw: str,
    tickers: Optional[list] = None,
    pair: Optional[tuple] = None,
) -> dict:
    tickers = tickers or []
    asset = tickers[0] if tickers else raw[:60]
    return {
        "query_type": query_type,
        "query_type_label": query_type.value,
        "raw_input": raw,
        "tickers": tickers,
        "comparison_pair": pair,
        "asset_label": asset,
        "primary_ticker": tickers[0] if tickers else None,
    }
