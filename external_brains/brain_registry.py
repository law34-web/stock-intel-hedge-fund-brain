"""
External Brain Router — placeholder slots for future deep-research integrations.
Do not install these repos yet.
"""

EXTERNAL_BRAINS = [
    {
        "name": "Dexter",
        "installed": False,
        "best_use_case": "Deep equity research from structured data packets",
        "required_inputs": ["data_packet", "research_prompt"],
        "expected_outputs": ["final_memo", "bull_bear_cases"],
        "status": "Prompt preparation active locally; external runtime not connected.",
    },
    {
        "name": "OpenBB",
        "installed": False,
        "best_use_case": "Market and fundamental data ingestion",
        "required_inputs": ["ticker"],
        "expected_outputs": ["key_metrics", "price_history"],
        "status": "Used as primary data provider when installed.",
    },
    {
        "name": "AI Hedge Fund",
        "installed": False,
        "best_use_case": "Multi-agent hedge fund style debate",
        "required_inputs": ["ticker", "data_packet", "thesis_question"],
        "expected_outputs": ["committee_views", "investment_memo"],
        "status": "Placeholder — not installed.",
    },
    {
        "name": "due-diligence-agents",
        "installed": False,
        "best_use_case": "Document-heavy due diligence workflows",
        "required_inputs": ["filings", "transcripts", "data_packet"],
        "expected_outputs": ["risk_report", "red_flag_list"],
        "status": "Placeholder — not installed.",
    },
    {
        "name": "Anthropic Financial Services",
        "installed": False,
        "best_use_case": "Enterprise-grade financial analysis with citations",
        "required_inputs": ["documents", "research_question"],
        "expected_outputs": ["cited_analysis", "compliance_review"],
        "status": "Placeholder — not installed.",
    },
    {
        "name": "FinRobot",
        "installed": False,
        "best_use_case": "Financial chain-of-thought multi-agent research",
        "required_inputs": ["ticker", "market_data"],
        "expected_outputs": ["forecast", "report"],
        "status": "Placeholder — not installed.",
    },
    {
        "name": "TradingAgents",
        "installed": False,
        "best_use_case": "Multi-agent market debate (research context only here)",
        "required_inputs": ["ticker", "news", "sentiment"],
        "expected_outputs": ["bull_bear_debate", "trader_summary"],
        "status": "Placeholder — not installed. No trade execution in this system.",
    },
]


def check_installed() -> list[dict]:
    """Update installed flags for known local integrations."""
    brains = [dict(b) for b in EXTERNAL_BRAINS]
    for brain in brains:
        if brain["name"] == "OpenBB":
            try:
                import openbb  # noqa: F401
                brain["installed"] = True
                brain["status"] = "Installed — active as data provider."
            except ImportError:
                pass
        if brain["name"] == "Dexter":
            brain["installed"] = False
            brain["status"] = "Local prompt builder active; external Dexter runtime not wired."
    return brains


def format_brain_section() -> str:
    lines = []
    for b in check_installed():
        lines.append(f"### {b['name']}")
        lines.append(f"- **Installed:** {b['installed']}")
        lines.append(f"- **Best use case:** {b['best_use_case']}")
        lines.append(f"- **Required inputs:** {', '.join(b['required_inputs'])}")
        lines.append(f"- **Expected outputs:** {', '.join(b['expected_outputs'])}")
        lines.append(f"- **Status:** {b['status']}")
        lines.append("")
    return "\n".join(lines)
