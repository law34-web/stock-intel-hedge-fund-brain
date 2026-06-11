"""
Challenge + Approval Gate — red team challenge before final output.
"""

from committee.investment_committee import DECISION_LABELS

APPROVAL_STATUSES = [
    "DRAFT DECISION",
    "CHALLENGED",
    "NEEDS MORE RESEARCH",
    "APPROVED FOR WATCHLIST",
    "APPROVED FOR PAPER TRACKING",
    "REJECTED",
]


def challenge(
    initial_decision: str,
    engine_results: dict,
    committee: dict,
    data_quality_score: int,
) -> dict:
    """Run red team challenge and produce revised decision."""
    weak_areas = _collect_weak_areas(engine_results)
    top_10_weak = weak_areas[:10]
    missing_evidence = _missing_evidence_checklist(engine_results)

    red_team_points = [
        f"Initial label '{initial_decision}' may be too optimistic given data gaps.",
        f"Only {data_quality_score}/100 data quality — filing review missing.",
        "Market data alone cannot confirm earnings quality or governance.",
        "Forensic conclusions are preliminary without audited statements.",
        "Tax analysis incomplete — EPS sustainability unverified.",
    ]
    if committee.get("views", {}).get("bear_analyst"):
        red_team_points.extend(committee["views"]["bear_analyst"][:3])

    revised = _revise_decision(initial_decision, data_quality_score, top_10_weak)

    if data_quality_score < 40:
        approval = "NEEDS MORE RESEARCH"
    elif revised in ("AVOID",):
        approval = "REJECTED"
    elif revised == "INCOMPLETE RESEARCH":
        approval = "NEEDS MORE RESEARCH"
    elif revised in ("BUY CANDIDATE", "DCA OK"):
        approval = "APPROVED FOR PAPER TRACKING"
    elif revised == "WAIT FOR BETTER PRICE":
        approval = "APPROVED FOR WATCHLIST"
    else:
        approval = "CHALLENGED"

    return {
        "initial_decision": initial_decision,
        "red_team_challenge": red_team_points,
        "red_team_verdict": "CHALLENGED — decision revised downward if data thin.",
        "top_10_weak_areas": top_10_weak,
        "missing_evidence_checklist": missing_evidence,
        "revised_decision": revised,
        "approval_status": approval,
        "human_approval_status": approval,
        "human_notes_placeholder": "[Human reviewer: add notes here]",
    }


def _collect_weak_areas(engine_results: dict) -> list:
    areas = []
    for result in engine_results.values():
        if result and hasattr(result, "weak_areas"):
            areas.extend(result.weak_areas)
    return areas


def _missing_evidence_checklist(engine_results: dict) -> list:
    checklist = [
        "SEC 10-K / 10-Q not reviewed" ,
        "Earnings transcript not reviewed",
        "Proxy statement / governance data missing",
        "Insider transaction history missing",
        "Peer valuation comparison not configured",
        "Cash flow statement quality unverified",
        "Tax footnotes unreviewed",
        "Auditor opinion not reviewed",
    ]
    doc = engine_results.get("document_intelligence")
    if doc and doc.verdict == "documents_reviewed":
        checklist[0] = "SEC filing review — partial (user documents scanned)"
    return checklist


def _revise_decision(initial: str, data_quality: int, weak_areas: list) -> str:
    if initial not in DECISION_LABELS:
        return "INCOMPLETE RESEARCH"
    if data_quality < 40:
        return "INCOMPLETE RESEARCH"
    if len(weak_areas) >= 8 and initial == "BUY CANDIDATE":
        return "WAIT FOR BETTER PRICE"
    if len(weak_areas) >= 12 and initial in ("BUY CANDIDATE", "DCA OK"):
        return "INCOMPLETE RESEARCH"
    return initial
