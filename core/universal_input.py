"""
Universal Input Layer — accepts tickers, questions, comparisons, and document hints.
"""

from core.query_router import QueryType, classify_query

DISCLAIMER = "Research-only. Paper-trade-only. Not financial advice."


def prompt_for_input() -> str:
    """Ask the user for any supported research input."""
    print()
    print("=" * 70)
    print("  Stock Intel Hedge Fund Brain — Institutional Research OS")
    print(f"  {DISCLAIMER}")
    print("=" * 70)
    print()
    print("Enter any of the following:")
    print("  • Stock ticker          (e.g. AAPL)")
    print("  • ETF / index fund      (e.g. VOO)")
    print("  • Comparison            (e.g. VOO vs QQQ)")
    print("  • Investment question   (e.g. Is AAPL overvalued?)")
    print("  • Forensic question     (e.g. AAPL cash flow red flags)")
    print("  • Tax question          (e.g. AAPL effective tax rate concerns)")
    print("  • Filing review hint    (e.g. Review AAPL 10-K in documents_to_review/)")
    print()
    user_input = input("Your input: ").strip()
    if not user_input:
        print("No input entered. Exiting.")
        raise SystemExit(1)
    return user_input


def parse_input(user_input: str) -> dict:
    """Parse and classify universal input."""
    routing = classify_query(user_input)
    routing["disclaimer"] = DISCLAIMER
    return routing
