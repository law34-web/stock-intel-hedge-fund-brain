"""
Institutional Investment Intelligence OS — orchestrates all engines and committee.

Called by run_research.py after the legacy pipeline completes.
"""

from pathlib import Path
from typing import Optional

from core.query_router import QueryType
from core.source_registry import build_source_map
from committee.challenge_gate import challenge
from committee.investment_committee import deliberate
from engines import (
    document_intelligence,
    etf_index_fund,
    financial_statement_quality,
    forensic_accounting,
    management_governance,
    moat_competition,
    quant_market_structure,
    read_between_lines,
    tax_earnings_quality,
    valuation,
)
from providers.data.base_data_provider import DataPacket
from reports.institutional_report import save_report
from scoring.scorecard import build_scorecard
from scoring.risk_gate import apply_risk_gate


def run_os(
    project_root: Path,
    routing: dict,
    packet: Optional[DataPacket],
    legacy_gate: Optional[dict] = None,
    legacy_scorecard: Optional[dict] = None,
) -> dict:
    """Run full institutional OS and return context dict."""
    doc_flags = []
    combined_doc_text = ""

    # Document intelligence (scan documents_to_review if present)
    doc_review = document_intelligence.review_documents(
        project_root / "documents_to_review",
        project_root / "document_outputs",
        project_root / "filing_reviews",
        project_root / "prospectus_reviews",
        project_root / "transcript_reviews",
    )
    doc_engine = doc_review.get("engine_result")
    doc_flags = doc_review.get("all_flags", [])
    if doc_engine and doc_engine.metadata.get("combined_text"):
        combined_doc_text = doc_engine.metadata["combined_text"]

    engine_results = {}

    if packet:
        engine_results["financial_statement_quality"] = financial_statement_quality.analyze(packet)
        engine_results["forensic_accounting"] = forensic_accounting.analyze(packet, doc_flags)
        engine_results["tax_earnings_quality"] = tax_earnings_quality.analyze(packet)
        engine_results["valuation"] = valuation.analyze(packet)
        engine_results["quant_market_structure"] = quant_market_structure.analyze(packet)
        engine_results["management_governance"] = management_governance.analyze(packet, doc_flags)
        engine_results["moat_competition"] = moat_competition.analyze(packet)

        query_type = routing.get("query_type")
        if query_type == QueryType.ETF_OR_INDEX_FUND or query_type == QueryType.COMPARISON:
            ticker = routing.get("primary_ticker") or packet.ticker
            engine_results["etf_index_fund"] = etf_index_fund.analyze(packet, ticker)

    engine_results["read_between_lines"] = read_between_lines.analyze(combined_doc_text, doc_flags)
    if doc_engine:
        engine_results["document_intelligence"] = doc_engine

    # Scores
    if packet and legacy_gate and legacy_scorecard:
        gate = legacy_gate
        scorecard = legacy_scorecard
    elif packet:
        gate = apply_risk_gate(packet)
        scorecard = build_scorecard(packet, gate)
    else:
        gate = {"rating": "INCOMPLETE RESEARCH", "reason": "No market data packet."}
        scorecard = {"confidence_score": 0, "max_score": 100}

    data_quality_score = scorecard.get("confidence_score", 0)
    forensic_verdict = engine_results.get("forensic_accounting", {})
    forensic_verdict_str = forensic_verdict.verdict if hasattr(forensic_verdict, "verdict") else "insufficient evidence"

    committee = deliberate(routing, engine_results, data_quality_score, forensic_verdict_str)
    challenge_result = challenge(
        committee["initial_decision"],
        engine_results,
        committee,
        data_quality_score,
    )

    has_docs = bool(doc_review.get("documents_processed"))
    source_map = build_source_map(
        packet.data.get("source", "none") if packet else "none",
        has_documents=has_docs,
    )

    executive_summary = _build_executive_summary(routing, packet, challenge_result, data_quality_score)
    variant = "Market may be overlooking filing-level risks not visible in price data alone."
    falsification = [
        "Revenue growth re-accelerates for 2+ quarters",
        "Margins expand vs prior year",
        "Forensic flags disproven by audited cash flows",
        "Valuation multiple compresses below peer median",
    ]
    mgmt_questions = [
        "What drove the largest margin change in the last 4 quarters?",
        "How do you measure returns on invested capital?",
        "What are the top 3 capital allocation priorities?",
        "Any related-party transactions above 1% of revenue?",
        "What KPIs changed in reporting this year vs last?",
        "Where is cash flow diverging from net income, if at all?",
        "What would cause you to cut guidance?",
        "How sustainable is the current effective tax rate?",
    ]

    context = {
        "routing": routing,
        "packet": packet,
        "engine_results": engine_results,
        "committee": committee,
        "challenge": challenge_result,
        "source_map": source_map,
        "data_quality_score": data_quality_score,
        "confidence_score": data_quality_score,
        "executive_summary": executive_summary,
        "business_reality": _business_reality(packet, routing),
        "variant_perception": variant,
        "falsification_points": falsification,
        "management_questions": mgmt_questions,
        "legacy_gate": gate,
        "legacy_scorecard": scorecard,
        "doc_review": doc_review,
    }

    report_path = save_report(context, project_root / "institutional_reports")
    context["report_path"] = report_path
    return context


def _build_executive_summary(routing, packet, challenge, dqs) -> str:
    ticker = packet.ticker if packet else routing.get("asset_label", "N/A")
    revised = challenge.get("revised_decision", "INCOMPLETE RESEARCH")
    return (
        f"Institutional research review for **{ticker}** "
        f"({routing.get('query_type_label', 'UNKNOWN')}). "
        f"Data quality: {dqs}/100. "
        f"AI research label: **{revised}** (research-only). "
        f"Approval: {challenge.get('approval_status', 'DRAFT DECISION')}. "
        f"Filing review recommended before any paper-trade tracking."
    )


def _business_reality(packet, routing) -> str:
    if not packet:
        return "No market data packet — business reality requires manual research."
    km = packet.data.get("key_metrics") or {}
    parts = [f"Ticker **{packet.ticker}**."]
    if km.get("market_cap"):
        parts.append(f"Market cap from market data: {km['market_cap']:,.0f}.")
    if km.get("revenue_growth") is not None:
        parts.append(f"Revenue growth signal: {km['revenue_growth']}.")
    parts.append("Full business reality assessment requires 10-K, investor deck, and transcript.")
    return " ".join(parts)
