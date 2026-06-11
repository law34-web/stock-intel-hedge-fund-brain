"""
Institutional Final Report — 48-section hedge-fund-style research output.
"""

from datetime import date
from pathlib import Path
from typing import Any

from core.evidence import DISCLAIMER
from external_brains.brain_registry import format_brain_section
from plugins.registry import format_plugin_status


def build_report(context: dict) -> str:
    """Build the full institutional markdown report from OS context."""
    r = context
    routing = r.get("routing", {})
    packet = r.get("packet")
    ticker = packet.ticker if packet else routing.get("asset_label", "N/A")
    price = (packet.data.get("key_metrics") or {}).get("latest_price") if packet else None
    price_str = f"${price:,.2f}" if price else "N/A"

    sections = []

    def add(title: str, body: str):
        sections.append(f"## {title}\n\n{body}\n")

    add("1. Executive Summary", r.get("executive_summary", "_Pending_"))
    add("2. Query Type", routing.get("query_type_label", "UNKNOWN"))
    add("3. Asset / Company Identified", f"**{ticker}** — user input: _{routing.get('raw_input', '')}_")
    add("4. Source Map", _format_insights(r.get("source_map", [])))
    add("5. Data Quality Score", f"**{r.get('data_quality_score', 0)}/100**")
    add("6. Business Reality", r.get("business_reality", "_Requires filing and transcript review._"))
    add("7. Financial Statement Quality", _engine_section(r, "financial_statement_quality"))
    add("8. Forensic Accounting Review", _engine_section(r, "forensic_accounting"))
    add("9. Tax Strategy / Earnings Quality Review", _engine_section(r, "tax_earnings_quality"))
    add("10. Valuation View", _engine_section(r, "valuation"))
    add("11. Quant / Historical View", _engine_section(r, "quant_market_structure"))
    add("12. Management / Governance Review", _engine_section(r, "management_governance"))
    add("13. Moat / Competition Review", _engine_section(r, "moat_competition"))
    add("14. Read-Between-the-Lines Findings", _engine_section(r, "read_between_lines"))
    add("15. External Brain Views", format_brain_section())
    add("16. Bull Case", _committee_view(r, "bull_analyst"))
    add("17. Bear Case", _committee_view(r, "bear_analyst"))
    add("18. Variant Perception: What the Market May Be Missing", r.get("variant_perception", "_To be developed after filing review._"))
    add("19. What Could Prove This Wrong", _format_list(r.get("falsification_points", [])))
    add("20. Buy / Wait / Avoid Framework", _decision_framework(r))
    add("21. Red Team Challenge", _format_list(r.get("challenge", {}).get("red_team_challenge", [])))
    add("22. Top 10 Weak Areas", _format_list(r.get("challenge", {}).get("top_10_weak_areas", [])))
    add("23. Missing Evidence Checklist", _format_checklist(r.get("challenge", {}).get("missing_evidence_checklist", [])))
    add("24. Questions to Ask Management", _format_list(r.get("management_questions", [])))
    add("25. AI Research Decision", f"**{r.get('challenge', {}).get('revised_decision', 'INCOMPLETE RESEARCH')}**  \n_Research label only — not a real-money instruction._")
    add("26. Confidence Score", f"**{r.get('confidence_score', 0)}/100**")
    add("27. Human Approval Gate", f"**{r.get('challenge', {}).get('approval_status', 'DRAFT DECISION')}**  \n{r.get('challenge', {}).get('human_notes_placeholder', '')}")
    add("28. Tracker Notes", f"Price at review: {price_str}. See tracker/decision_log.csv.")
    add("29. Data Layer Plugins (Future)", format_plugin_status())
    add("30. Research-Only Disclaimer", f"**{DISCLAIMER}**")

    body = "\n---\n\n".join(sections)
    return f"""# Institutional Research Report: {ticker}

**Date:** {date.today().isoformat()}  
**Query:** {routing.get('raw_input', '')}  
**Price at review:** {price_str}

> **{DISCLAIMER}**

---

{body}

---

> **{DISCLAIMER}**
"""


def save_report(context: dict, output_dir: Path) -> Path:
    output_dir.mkdir(parents=True, exist_ok=True)
    ticker = context.get("routing", {}).get("primary_ticker") or "QUERY"
    today = date.today().isoformat()
    path = output_dir / f"{ticker}_{today}_institutional_report.md"
    path.write_text(build_report(context), encoding="utf-8")
    return path


def _engine_section(ctx: dict, key: str) -> str:
    er = ctx.get("engine_results", {}).get(key)
    if not er:
        return "_Engine not run._"
    lines = [f"**Verdict:** {er.verdict}", f"**Summary:** {er.summary}", ""]
    for ins in er.insights[:12]:
        lines.append(f"- {ins.format_line()}")
    return "\n".join(lines)


def _committee_view(ctx: dict, role: str) -> str:
    views = ctx.get("committee", {}).get("views", {}).get(role, [])
    return _format_list(views)


def _decision_framework(ctx: dict) -> str:
    ch = ctx.get("challenge", {})
    return (
        f"- **Initial decision:** {ch.get('initial_decision', 'N/A')}\n"
        f"- **Revised decision:** {ch.get('revised_decision', 'N/A')}\n"
        f"- **Approval status:** {ch.get('approval_status', 'DRAFT DECISION')}\n"
        f"\n_Valid research labels: BUY CANDIDATE | DCA OK | WAIT FOR BETTER PRICE | AVOID | INCOMPLETE RESEARCH_"
    )


def _format_insights(insights: list) -> str:
    if not insights:
        return "_No sources mapped._"
    return "\n".join(f"- {i.format_line()}" for i in insights)


def _format_list(items: list) -> str:
    if not items:
        return "_None identified._"
    return "\n".join(f"- {item}" for item in items)


def _format_checklist(items: list) -> str:
    if not items:
        return "_None._"
    return "\n".join(f"- [ ] {item}" for item in items)
