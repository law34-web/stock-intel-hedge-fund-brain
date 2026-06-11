#!/usr/bin/env python3
"""
Document review entry point.

Run with:  python scripts/run_document_review.py

Place files in documents_to_review/ (10-K, 10-Q, S-1, prospectus, transcripts).
Outputs go to document_outputs/, filing_reviews/, prospectus_reviews/, transcript_reviews/.

Research-only. Paper-trade-only. Not financial advice.
"""

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from engines.document_intelligence import review_documents

DISCLAIMER = "Research-only. Paper-trade-only. Not financial advice."


def main() -> None:
    print()
    print("=" * 70)
    print("  Stock Intel Hedge Fund Brain — Document Review")
    print(f"  {DISCLAIMER}")
    print("=" * 70)
    print()
    print("Scanning documents_to_review/ ...")
    print()

    result = review_documents(
        PROJECT_ROOT / "documents_to_review",
        PROJECT_ROOT / "document_outputs",
        PROJECT_ROOT / "filing_reviews",
        PROJECT_ROOT / "prospectus_reviews",
        PROJECT_ROOT / "transcript_reviews",
    )

    engine = result.get("engine_result")
    if not result.get("documents_processed"):
        print("No documents found.")
        print()
        print("Add files to:")
        print(f"  {PROJECT_ROOT / 'documents_to_review'}")
        print()
        print("Supported: .txt, .md, .csv, .pdf (install pypdf for PDF)")
        return

    print(f"Processed {len(result['documents_processed'])} document(s)")
    print(f"Topic flags detected: {len(result['all_flags'])}")
    print()
    for doc in result["documents_processed"]:
        print(f"  • {doc['filename']} ({doc['type']})")
        print(f"    Extracted: {doc['extracted']}")
        print(f"    Review:    {doc['review']}")
        if doc["flags"]:
            for flag in doc["flags"][:5]:
                print(f"    Flag: {flag}")
        print()

    if engine:
        print(f"Summary: {engine.summary}")
    print()
    print(f"  {DISCLAIMER}")
    print()


if __name__ == "__main__":
    main()
