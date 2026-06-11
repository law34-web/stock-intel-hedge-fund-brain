"""
Financial Statement Quality Engine — analyzes margin, cash, and quality metrics.
"""

from core.evidence import EvidenceType, SourceTier, label_insight
from engines.base_engine import EngineResult
from providers.data.base_data_provider import DataPacket


CHECKS = [
    ("revenue_growth", "Revenue growth"),
    ("profit_margin", "Net / profit margin"),
    ("debt_to_equity", "Debt / equity"),
    ("cash", "Cash position"),
    ("trailing_pe", "Trailing P/E (earnings quality context)"),
]


def analyze(packet: DataPacket) -> EngineResult:
    km = packet.data.get("key_metrics") or {}
    insights = []
    weak = []
    present = 0

    for field, label in CHECKS:
        val = km.get(field)
        if val is not None:
            present += 1
            insights.append(
                label_insight(
                    f"{label}: {val}",
                    EvidenceType.SOURCE_BACKED_FACT,
                    SourceTier.TIER_2_MARKET,
                    packet.data.get("source", "market_data"),
                    "financial_statement_quality",
                )
            )
        else:
            weak.append(f"{label} — missing evidence")

    # Model-derived quality flags from available data
    margin = km.get("profit_margin")
    growth = km.get("revenue_growth")
    if margin is not None and growth is not None:
        if margin > 0 and growth > 0:
            insights.append(
                label_insight(
                    "Positive revenue growth with positive margins — preliminary quality signal.",
                    EvidenceType.MODEL_DERIVED_ESTIMATE,
                    SourceTier.TIER_4_AI,
                    "financial_statement_quality_engine",
                    "financial_statement_quality",
                )
            )
        elif growth > 0 and margin is not None and margin < 0:
            insights.append(
                label_insight(
                    "Revenue growing but margins negative — possible red flag; needs deeper review.",
                    EvidenceType.INFERENCE,
                    SourceTier.TIER_4_AI,
                    "financial_statement_quality_engine",
                    "financial_statement_quality",
                )
            )

    missing_advanced = [
        "free cash flow", "cash conversion", "operating cash flow vs net income",
        "capex intensity", "ROIC", "interest coverage", "current ratio",
        "share count trend", "SBC", "goodwill/intangibles",
        "receivables vs revenue", "inventory vs sales", "adjusted EBITDA",
    ]
    for item in missing_advanced:
        weak.append(f"{item} — requires SEC filing / deeper data")

    if present >= 4:
        verdict = "Adequate market-data snapshot; filing-level review still needed."
    elif present >= 1:
        verdict = "Thin data — statement quality cannot be assessed confidently."
    else:
        verdict = "Insufficient evidence for financial statement quality review."

    return EngineResult(
        engine_name="financial_statement_quality",
        summary=verdict,
        insights=insights,
        score={"fields_available": present, "max_checks": len(CHECKS)},
        verdict=verdict,
        weak_areas=weak[:8],
    )
