"""
Read-Between-the-Lines Engine — wording and disclosure change detection.
"""

from core.evidence import EvidenceType, SourceTier, label_insight
from engines.base_engine import EngineResult


def analyze(document_text: str = "", document_flags: list = None) -> EngineResult:
    document_flags = document_flags or []
    insights = []
    weak = []

    rbtl_keywords = {
        "adjusted": "Excessive adjusted metrics language — needs deeper review.",
        "non-gaap": "Management emphasizing non-GAAP — compare to GAAP carefully.",
        "temporary": "'Temporary' issues — check if becoming recurring.",
        "related party": "Related-party language found — source-backed concern area.",
        "going concern": "Going-concern language — material concern area.",
        "risk factors": "Risk factor section present — compare length/specificity across filings.",
        "forward-looking": "Promotional forward-looking language — verify against numbers.",
    }

    lower = document_text.lower() if document_text else ""
    for keyword, message in rbtl_keywords.items():
        if keyword in lower:
            insights.append(
                label_insight(
                    message,
                    EvidenceType.SOURCE_BACKED_FACT if document_text else EvidenceType.MISSING_EVIDENCE,
                    SourceTier.TIER_0_SEC if document_text else SourceTier.TIER_4_AI,
                    "document_text" if document_text else "missing_document",
                    "read_between_lines",
                )
            )

    for flag in document_flags:
        insights.append(
            label_insight(
                f"Disclosure signal: {flag}",
                EvidenceType.INFERENCE,
                SourceTier.TIER_0_SEC,
                "document_intelligence",
                "read_between_lines",
            )
        )

    if not document_text:
        weak.append("No filing/transcript text supplied — wording-change analysis unavailable")
        insights.append(
            label_insight(
                "What a short seller would attack: unverified without filing review.",
                EvidenceType.ASSUMPTION,
                SourceTier.TIER_4_AI,
                "read_between_lines_engine",
                "read_between_lines",
            )
        )
        insights.append(
            label_insight(
                "What a hedge fund analyst would ask privately: capital allocation, unit economics, churn.",
                EvidenceType.ASSUMPTION,
                SourceTier.TIER_4_AI,
                "read_between_lines_engine",
                "read_between_lines",
            )
        )

    return EngineResult(
        engine_name="read_between_lines",
        summary="Read-between-the-lines review from documents." if document_text else "Awaiting filing/transcript for deep language analysis.",
        insights=insights,
        verdict="document_review_available" if document_text else "insufficient evidence",
        weak_areas=weak,
    )
