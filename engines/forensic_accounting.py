"""
Forensic Accounting Engine — red-flag checklist with conservative language.
"""

from core.evidence import EvidenceType, SourceTier, label_insight
from engines.base_engine import EngineResult
from providers.data.base_data_provider import DataPacket

FORENSIC_CHECKS = [
    "cash_flow_divergence",
    "revenue_recognition_risk",
    "receivables_acceleration",
    "inventory_buildup",
    "goodwill_impairment_risk",
    "debt_refinancing_pressure",
    "dilution",
    "sbc_burden",
    "aggressive_adjusted_metrics",
    "capitalized_expense_risk",
    "related_party_transaction_risk",
    "auditor_concern",
    "going_concern_language",
    "off_balance_sheet_obligations",
    "legal_regulatory_exposure",
]

VERDICT_LEVELS = [
    "no obvious issue from available data",
    "possible red flag",
    "material concern",
    "severe concern",
    "insufficient evidence",
]


def analyze(packet: DataPacket, document_flags: list = None) -> EngineResult:
    km = packet.data.get("key_metrics") or {}
    insights = []
    weak = []
    flags_found = 0
    document_flags = document_flags or []

    # Market-data heuristic checks (never accuse fraud)
    debt = km.get("debt_to_equity")
    if debt is not None and debt > 150:
        flags_found += 1
        insights.append(
            label_insight(
                f"Elevated debt/equity ({debt:.1f}) — possible red flag; needs deeper review.",
                EvidenceType.INFERENCE,
                SourceTier.TIER_2_MARKET,
                "forensic_accounting_engine",
                "forensic_accounting",
            )
        )

    margin = km.get("profit_margin")
    growth = km.get("revenue_growth")
    if margin is not None and margin < 0:
        flags_found += 1
        insights.append(
            label_insight(
                "Negative profit margin — possible red flag; verify with filings.",
                EvidenceType.INFERENCE,
                SourceTier.TIER_2_MARKET,
                "forensic_accounting_engine",
                "forensic_accounting",
            )
        )

    if growth is not None and growth < -0.1:
        flags_found += 1
        insights.append(
            label_insight(
                "Sharp revenue decline — needs deeper review of recognition and demand.",
                EvidenceType.INFERENCE,
                SourceTier.TIER_2_MARKET,
                "forensic_accounting_engine",
                "forensic_accounting",
            )
        )

    for flag in document_flags:
        flags_found += 1
        insights.append(
            label_insight(
                f"Document scan: {flag} — needs deeper review.",
                EvidenceType.SOURCE_BACKED_FACT if "found in" in flag.lower() else EvidenceType.INFERENCE,
                SourceTier.TIER_0_SEC,
                "document_intelligence",
                "forensic_accounting",
            )
        )

    for check in FORENSIC_CHECKS:
        if check not in [i.metadata.get("check") for i in insights]:
            weak.append(f"{check.replace('_', ' ')} — insufficient evidence without filings")

    if flags_found == 0 and not document_flags:
        verdict = "no obvious issue from available data"
        summary = "No obvious forensic issue from market data alone. Filing review recommended."
    elif flags_found <= 2:
        verdict = "possible red flag"
        summary = f"{flags_found} preliminary signal(s) detected — not conclusive without SEC review."
    elif flags_found <= 4:
        verdict = "material concern"
        summary = f"{flags_found} concern(s) flagged — requires filing-backed verification."
    else:
        verdict = "severe concern"
        summary = f"{flags_found} concern(s) flagged — prioritize SEC and cash-flow review."

    if len(km) < 3:
        verdict = "insufficient evidence"
        summary = "Too little data for forensic accounting conclusions."

    return EngineResult(
        engine_name="forensic_accounting",
        summary=summary,
        insights=insights,
        score={"flags_found": flags_found},
        verdict=verdict,
        weak_areas=weak[:10],
        metadata={"verdict_level": verdict},
    )
