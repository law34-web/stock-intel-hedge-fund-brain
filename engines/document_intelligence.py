"""
Document Intelligence Layer — extract and scan documents in documents_to_review/.
"""

import re
from pathlib import Path
from typing import Optional

from core.evidence import EvidenceType, SourceTier, label_insight
from engines.base_engine import EngineResult

DOCUMENT_SCAN_PATTERNS = {
    "use of proceeds": r"use of proceeds",
    "dilution": r"\b(dilution|dilutive)\b",
    "capital structure": r"capital structure",
    "preferred stock": r"preferred stock",
    "warrants": r"\bwarrants?\b",
    "convertibles": r"\bconvertible\b",
    "related-party transactions": r"related[- ]party",
    "management incentives": r"(management incentives|executive compensation)",
    "legal proceedings": r"legal proceedings",
    "risk factors": r"risk factors",
    "customer concentration": r"customer concentration",
    "supplier concentration": r"supplier concentration",
    "liquidity warnings": r"(liquidity|going concern|substantial doubt)",
    "going-concern language": r"going concern",
    "auditor changes": r"(auditor change|independent registered public accounting firm)",
    "revenue recognition": r"revenue recognition",
    "debt covenant": r"(debt covenant|covenant compliance)",
    "tax contingencies": r"(tax contingenc|uncertain tax position)",
    "aggressive adjustments": r"(non-gaap|adjusted ebitda|adjusted earnings)",
    "promotional language": r"(revolutionary|best.in.class|unprecedented|blockbuster)",
}


def extract_text(file_path: Path) -> str:
    """Extract text from txt, md, csv, or pdf (if library available)."""
    suffix = file_path.suffix.lower()
    if suffix in (".txt", ".md", ".csv"):
        return file_path.read_text(encoding="utf-8", errors="ignore")
    if suffix == ".pdf":
        try:
            from pypdf import PdfReader
            reader = PdfReader(str(file_path))
            return "\n".join(page.extract_text() or "" for page in reader.pages)
        except ImportError:
            return f"[PDF file: {file_path.name} — install pypdf for text extraction]"
        except Exception as exc:
            return f"[PDF extraction failed: {exc}]"
    return f"[Unsupported file type: {suffix}]"


def scan_document(text: str) -> list[str]:
    """Return list of detected topic flags."""
    lower = text.lower()
    flags = []
    for label, pattern in DOCUMENT_SCAN_PATTERNS.items():
        if re.search(pattern, lower, re.I):
            flags.append(f"{label} — language found in document")
    return flags


def classify_document(filename: str) -> str:
    lower = filename.lower()
    if any(k in lower for k in ("10-k", "10k", "s-1", "s1", "prospectus", "filing")):
        return "filing"
    if any(k in lower for k in ("transcript", "earnings", "deck", "presentation")):
        return "transcript"
    return "general"


def review_documents(
    docs_dir: Path,
    output_dir: Path,
    filing_dir: Path,
    prospectus_dir: Path,
    transcript_dir: Path,
) -> dict:
    """
    Process all documents in docs_dir.
    Returns aggregated review context for the institutional OS.
    """
    docs_dir.mkdir(parents=True, exist_ok=True)
    output_dir.mkdir(parents=True, exist_ok=True)
    filing_dir.mkdir(parents=True, exist_ok=True)
    prospectus_dir.mkdir(parents=True, exist_ok=True)
    transcript_dir.mkdir(parents=True, exist_ok=True)

    results = {
        "documents_processed": [],
        "all_flags": [],
        "combined_text_length": 0,
        "engine_result": None,
    }

    files = sorted(
        f for f in docs_dir.iterdir()
        if f.is_file() and not f.name.startswith(".")
    )

    if not files:
        results["engine_result"] = EngineResult(
            engine_name="document_intelligence",
            summary="No documents found in documents_to_review/.",
            insights=[
                label_insight(
                    "Place 10-K, 10-Q, S-1, prospectus, or transcript files in documents_to_review/.",
                    EvidenceType.MISSING_EVIDENCE,
                    SourceTier.TIER_0_SEC,
                    "documents_to_review",
                    "document_intelligence",
                )
            ],
            verdict="no_documents",
        )
        return results

    all_text = []
    for file_path in files:
        text = extract_text(file_path)
        flags = scan_document(text) if not text.startswith("[") else []
        doc_type = classify_document(file_path.name)

        extracted_path = output_dir / f"{file_path.stem}_extracted.txt"
        extracted_path.write_text(text[:500000], encoding="utf-8")

        review_body = _format_review(file_path.name, doc_type, flags, text)
        if doc_type == "filing":
            review_path = filing_dir / f"{file_path.stem}_review.md"
        elif doc_type == "transcript":
            review_path = transcript_dir / f"{file_path.stem}_review.md"
        else:
            review_path = prospectus_dir / f"{file_path.stem}_review.md"
        review_path.write_text(review_body, encoding="utf-8")

        results["documents_processed"].append({
            "filename": file_path.name,
            "type": doc_type,
            "flags": flags,
            "extracted": str(extracted_path),
            "review": str(review_path),
        })
        results["all_flags"].extend(flags)
        results["combined_text_length"] += len(text)
        all_text.append(text)

    combined = "\n".join(all_text)
    insights = [
        label_insight(
            f"Processed {len(files)} document(s), {results['combined_text_length']:,} chars extracted.",
            EvidenceType.SOURCE_BACKED_FACT,
            SourceTier.TIER_0_SEC,
            "document_intelligence",
            "document_intelligence",
        )
    ]
    for flag in results["all_flags"][:15]:
        insights.append(
            label_insight(flag, EvidenceType.SOURCE_BACKED_FACT, SourceTier.TIER_0_SEC, "document_scan", "document_intelligence")
        )

    results["engine_result"] = EngineResult(
        engine_name="document_intelligence",
        summary=f"Reviewed {len(files)} document(s); {len(results['all_flags'])} topic flag(s) detected.",
        insights=insights,
        verdict="documents_reviewed",
        metadata={"combined_text": combined[:100000]},
    )
    return results


def _format_review(filename: str, doc_type: str, flags: list, text: str) -> str:
    flag_block = "\n".join(f"- {f}" for f in flags) or "- No automated flags detected (manual review still required)"
    preview = text[:3000].strip()
    return f"""# Document Review: {filename}

**Type:** {doc_type}  
**Research-only. Paper-trade-only. Not financial advice.**

## Detected topics

{flag_block}

## Text preview (first 3,000 chars)

```
{preview}
```

## Reviewer notes

- [ ] Facts separated from assumptions
- [ ] Source-backed concerns only
- [ ] No fraud accusations without evidence
- [ ] Needs deeper review items identified

---
**Research-only. Paper-trade-only. Not financial advice.**
"""
