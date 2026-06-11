"""
Dexter research brain — the first deep-research engine.

Dexter does not run automatically here. This module prepares a prompt file
you can paste into Dexter (or any LLM) to do the deep research.
"""

import json
from pathlib import Path

from providers.data.base_data_provider import DataPacket
from providers.brains.base_research_brain import BaseResearchBrain

MEMO_SECTIONS = [
    "1. Business overview",
    "2. Revenue drivers",
    "3. Margin and profitability quality",
    "4. Balance sheet risk",
    "5. Valuation view",
    "6. Competitive position",
    "7. Management / governance risks",
    "8. Tax strategy / effective tax rate questions (if data available)",
    "9. Bull case",
    "10. Bear case",
    "11. Base case",
    "12. Red flags",
    "13. What the market may be missing",
    "14. What would prove the thesis wrong",
    "15. Questions a hedge fund analyst would ask management",
    "16. Final rating",
    "17. Confidence score (0–100)",
    "18. Missing-data warnings",
]

VALID_RATINGS = [
    "PASS",
    "WATCHLIST",
    "INVESTIGATE DEEPER",
    "PAPER TRADE ONLY",
    "INCOMPLETE RESEARCH",
]


class DexterBrain(BaseResearchBrain):
    """Prepares Dexter-ready prompts and memo templates."""

    @property
    def name(self) -> str:
        return "dexter"

    def is_available(self) -> bool:
        # Dexter runs externally; we always prepare prompts locally.
        return True

    def create_research_prompt(
        self, packet: DataPacket, prompts_dir: Path, output_dir: Path
    ) -> Path:
        template_path = prompts_dir / "dexter_research_prompt.md"
        template = template_path.read_text(encoding="utf-8") if template_path.exists() else ""

        data_json = json.dumps(packet.data, indent=2, default=str)
        warnings_text = "\n".join(f"- {w}" for w in packet.warnings) or "- None"

        prompt_body = template.replace("{{TICKER}}", packet.ticker)
        prompt_body = prompt_body.replace("{{DATE}}", packet.date)
        prompt_body = prompt_body.replace("{{DATA_JSON}}", data_json)
        prompt_body = prompt_body.replace("{{WARNINGS}}", warnings_text)
        prompt_body = prompt_body.replace("{{PROVIDER}}", packet.provider_name)

        output_dir.mkdir(parents=True, exist_ok=True)
        output_path = output_dir / f"{packet.ticker}_{packet.date}_dexter_prompt.md"
        output_path.write_text(prompt_body, encoding="utf-8")
        return output_path

    def create_final_memo(self, packet: DataPacket, output_dir: Path) -> Path:
        output_dir.mkdir(parents=True, exist_ok=True)
        memo_path = output_dir / f"{packet.ticker}_{packet.date}_final_memo.md"

        sections = "\n\n".join(
            f"## {title}\n\n_[To be completed by research brain]_\n"
            for title in MEMO_SECTIONS
        )

        warnings_block = "\n".join(f"- {w}" for w in packet.warnings) or "- None at packet creation time."

        memo = f"""# Final Research Memo: {packet.ticker}

**Date:** {packet.date}  
**Data provider:** {packet.provider_name}  
**Research brain:** dexter (template — fill in after deep research)

{self.disclaimer_block()}

---

{sections}

---

## Rating guidance

Final rating must be exactly one of:

{chr(10).join(f'- {r}' for r in VALID_RATINGS)}

---

## Missing-data warnings (from data packet)

{warnings_block}

---

{self.disclaimer_block()}
"""
        memo_path.write_text(memo, encoding="utf-8")
        return memo_path
