# Stock Intel Hedge Fund Brain

**Research-only. Paper-trade-only. Not financial advice.**

A local, modular **Institutional Investment Intelligence OS**. It combines market
data, multi-engine analysis, investment committee deliberation, document review,
and standardized research reports — without connecting to any brokerage or placing trades.

---

## What this does

1. Accepts **any research input** — ticker, ETF, comparison, or plain-English question
2. **Routes** the query to the right workflow (stock, ETF, forensic, tax, filing, etc.)
3. Pulls data via **OpenBB** + **yfinance** fallback
4. Runs **11 analysis engines** (forensic, valuation, quant, moat, governance, etc.)
5. Runs an **investment committee** + **red team challenge gate**
6. Produces legacy outputs (data packet, Dexter prompt, memo template)
7. Produces an **institutional report** in `institutional_reports/`
8. Logs everything in `tracker/decision_log.csv`

See [docs/INSTITUTIONAL_OS.md](docs/INSTITUTIONAL_OS.md) for the full architecture.

---

## What this does NOT do

- No brokerage connection
- No auto-trading
- No buy/sell commands
- No dashboard (yet)
- No paid tools required

---

## Folder structure

```
core/                  ← Universal input, query router, source registry
engines/               ← 11 institutional analysis engines
committee/             ← Investment committee + challenge gate
reports/               ← Institutional final report builder
external_brains/       ← Future brain integrations (placeholders)
plugins/               ← Future SEC/EDGAR data slots (placeholders)
data_packets/          ← Raw research data packets (legacy)
research_outputs/      ← Dexter prompts (legacy)
final_memos/           ← Memo templates (legacy)
institutional_reports/ ← Full institutional research reports
documents_to_review/   ← Drop filings here
document_outputs/      ← Extracted document text
filing_reviews/        ← 10-K / 10-Q reviews
prospectus_reviews/    ← S-1 / prospectus reviews
transcript_reviews/    ← Earnings transcript reviews
tracker/               ← Extended decision log (CSV)
scripts/               ← run_research.py, run_document_review.py
providers/data/        ← OpenBB + yfinance (working)
providers/brains/      ← Dexter prompt builder (working)
scoring/               ← Risk gate and scorecard
prompts/               ← Prompt templates
docs/                  ← Architecture documentation
watchlist.csv          ← Your watchlist
```

---

## Quick start (Mac)

### 1. Open Terminal and go to the project folder

```bash
cd "/Users/justusrobeson/Documents/AI/Stock Intel Hedge Fund Brain"
```

### 2. (Recommended) Create a virtual environment

```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install data tools (recommended)

```bash
pip install openbb yfinance
```

- **OpenBB** is tried first for market data.
- **yfinance** is the free fallback when OpenBB returns incomplete data.

If both are missing, the system still runs — but with placeholder packets and
clear missing-data warnings.

### 4. Run the research OS

```bash
python scripts/run_research.py
```

Enter any input when prompted — e.g. `AAPL`, `VOO vs QQQ`, or `AAPL forensic red flags`.

### 5. (Optional) Review documents

Place 10-K, 10-Q, S-1, or transcript files in `documents_to_review/`, then:

```bash
python scripts/run_document_review.py
```

---

## Output files (per run)

For ticker `AAPL` on date `2026-06-11`, you will get:

| File | Location |
|------|----------|
| Data packet | `data_packets/AAPL_2026-06-11_research_packet.md` |
| Dexter prompt | `research_outputs/AAPL_2026-06-11_dexter_prompt.md` |
| Final memo | `final_memos/AAPL_2026-06-11_final_memo.md` |
| Tracker row | `tracker/decision_log.csv` (appended) |

---

## Final rating options

Every memo must end with exactly one of these ratings:

- **PASS** — Not interesting enough to pursue
- **WATCHLIST** — Worth tracking, not acting on yet
- **INVESTIGATE DEEPER** — Needs more manual research
- **PAPER TRADE ONLY** — Interesting for hypothetical paper trading only
- **INCOMPLETE RESEARCH** — Not enough data to form a view

---

## Adding better tools later

See [docs/ADDING_NEW_TOOLS.md](docs/ADDING_NEW_TOOLS.md) for simple instructions on adding:

- A new data provider
- A new research brain
- A new scoring module

---

## Environment variables

Copy `.env.example` to `.env` if you add paid tools later:

```bash
cp .env.example .env
```

Nothing is required for the free first version.

---

## Disclaimer

This system is for **personal research and education only**. It does not provide
financial advice. Any hypothetical positions must stay on **paper only**.

**Research-only. Paper-trade-only. Not financial advice.**
