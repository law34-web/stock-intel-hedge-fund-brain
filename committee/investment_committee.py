"""
Investment Committee — multi-role research deliberation (research labels only).
"""

from core.evidence import EvidenceType, SourceTier, label_insight
from engines.base_engine import EngineResult

DECISION_LABELS = [
    "BUY CANDIDATE",
    "DCA OK",
    "WAIT FOR BETTER PRICE",
    "AVOID",
    "INCOMPLETE RESEARCH",
]


def deliberate(
    routing: dict,
    engine_results: dict,
    data_quality_score: int,
    forensic_verdict: str,
) -> dict:
    """
    Simulate committee roles. Returns views from each role + initial decision.
    All labels are research-only, not real-money instructions.
    """
    ticker = routing.get("primary_ticker") or routing.get("asset_label", "UNKNOWN")
    query_type = routing.get("query_type_label", "UNKNOWN")

    views = {}

    # Bull Analyst
    val = engine_results.get("valuation")
    moat = engine_results.get("moat_competition")
    bull_points = []
    if val and val.insights:
        bull_points.append(val.insights[0].text)
    if moat and moat.insights:
        bull_points.append(moat.insights[0].text)
    views["bull_analyst"] = bull_points or ["Insufficient data for bull case."]

    # Bear Analyst
    forensic = engine_results.get("forensic_accounting")
    quant = engine_results.get("quant_market_structure")
    bear_points = []
    if forensic and forensic.verdict not in ("no obvious issue from available data", "insufficient evidence"):
        bear_points.append(f"Forensic: {forensic.verdict}")
    if quant:
        for ins in quant.insights:
            if "bad-entry" in ins.text.lower():
                bear_points.append(ins.text)
    views["bear_analyst"] = bear_points or ["No strong bear case from available data."]

    # Forensic Auditor
    views["forensic_auditor"] = [f"Forensic verdict: {forensic_verdict}"]

    # Tax Reviewer
    tax = engine_results.get("tax_earnings_quality")
    views["tax_reviewer"] = [tax.summary if tax else "Tax review pending."]

    # Valuation Analyst
    views["valuation_analyst"] = [val.summary if val else "Valuation pending."]

    # Quant Analyst
    views["quant_analyst"] = [quant.summary if quant else "Quant view pending."]

    # Portfolio Manager (initial decision)
    initial = _initial_decision(query_type, data_quality_score, forensic_verdict, engine_results)
    views["portfolio_manager"] = [f"Initial research label: {initial}"]

    # Red Team (filled by challenge_gate)
    views["red_team_reviewer"] = ["Pending red team challenge."]

    # Final Approver
    views["final_approver"] = ["Pending challenge gate and human approval."]

    return {
        "views": views,
        "initial_decision": initial,
        "decision_labels_note": "Research labels only — not real-money instructions.",
        "insights": [
            label_insight(
                f"Committee initial label: {initial}",
                EvidenceType.MODEL_DERIVED_ESTIMATE,
                SourceTier.TIER_4_AI,
                "investment_committee",
                "committee",
            )
        ],
    }


def _initial_decision(query_type, data_quality, forensic_verdict, engine_results) -> str:
    if data_quality < 30:
        return "INCOMPLETE RESEARCH"
    if forensic_verdict in ("severe concern", "material concern"):
        return "AVOID"
    if forensic_verdict == "insufficient evidence" and data_quality < 60:
        return "INCOMPLETE RESEARCH"

    quant = engine_results.get("quant_market_structure")
    near_high = False
    if quant:
        for ins in quant.insights:
            if "bad-entry-price risk elevated" in ins.text.lower():
                near_high = True
            elif "distance from 52-week high" in ins.text.lower() and "%" in ins.text:
                try:
                    pct = float(ins.text.split(":")[-1].replace("%", "").strip())
                    if pct > -5:
                        near_high = True
                except ValueError:
                    pass

    if query_type == "ETF_OR_INDEX_FUND":
        return "DCA OK" if data_quality >= 60 else "INCOMPLETE RESEARCH"

    if near_high:
        return "WAIT FOR BETTER PRICE"
    if data_quality >= 70 and forensic_verdict in ("no obvious issue from available data", "possible red flag"):
        return "BUY CANDIDATE"
    if data_quality >= 50:
        return "DCA OK"
    return "INCOMPLETE RESEARCH"
