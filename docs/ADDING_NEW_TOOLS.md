# Adding New Tools (Simple Guide)

**Research-only. Paper-trade-only. Not financial advice.**

This system is built in **modules**. You can swap in better tools later without
rebuilding everything. There are three types of modules:

| Type | What it does | Folder |
|------|--------------|--------|
| Data provider | Fetches stock/market data | `providers/data/` |
| Research brain | Does deep research analysis | `providers/brains/` |
| Scoring module | Rates risk and data quality | `scoring/` |

Every module must produce the **same final memo format** and write to the **same tracker log**.

---

## 1. Adding a new data provider

A data provider pulls numbers and facts about a stock (price, financials, etc.).

### Steps

1. **Create a new file** in `providers/data/`, for example:
   ```
   providers/data/my_new_provider.py
   ```

2. **Copy the pattern** from `openbb_provider.py`. Your class must:
   - Inherit from `BaseDataProvider` (in `base_data_provider.py`)
   - Implement three things:
     - `name` — a short label like `"my_new_provider"`
     - `is_available()` — return `True` if the tool is installed and ready
     - `fetch(ticker)` — return a `DataPacket` (always, even on failure)

3. **On failure, never crash.** Return a clean packet with warnings, just like OpenBB does.

4. **Wire it up** in `scripts/run_research.py`:
   - Import your new provider
   - Use it instead of (or alongside) `OpenBBProvider`

### Example skeleton

```python
from providers.data.base_data_provider import BaseDataProvider, DataPacket

class MyNewProvider(BaseDataProvider):
    @property
    def name(self):
        return "my_new_provider"

    def is_available(self):
        # Check if your tool is installed
        return True

    def fetch(self, ticker):
        packet = DataPacket(ticker=ticker.upper(), date="...", provider_name=self.name)
        # ... fetch data into packet.data ...
        return packet
```

---

## 2. Adding a new research brain

A research brain takes a data packet and produces deep analysis (prompts, memos).

Dexter is the first brain. It prepares a prompt you paste into an external tool.

### Steps

1. **Create a new file** in `providers/brains/`, for example:
   ```
   providers/brains/my_new_brain.py
   ```

2. **Copy the pattern** from `dexter_brain.py`. Your class must:
   - Inherit from `BaseResearchBrain` (in `base_research_brain.py`)
   - Implement:
     - `name` — a short label
     - `is_available()` — return `True` if ready
     - `create_research_prompt(packet, prompts_dir, output_dir)` — save a prompt file
     - `create_final_memo(packet, output_dir)` — save a memo template

3. **Keep the same 18 memo sections** (see `dexter_brain.py` → `MEMO_SECTIONS`).

4. **Use only these final ratings:**
   - PASS
   - WATCHLIST
   - INVESTIGATE DEEPER
   - PAPER TRADE ONLY
   - INCOMPLETE RESEARCH

5. **Wire it up** in `scripts/run_research.py` — import and call your brain instead of `DexterBrain`.

---

## 3. Adding a new scoring module

Scoring modules rate data quality and apply research-only risk gates. They do **not** place trades.

### Steps

1. **Create a new file** in `scoring/`, for example:
   ```
   scoring/my_custom_gate.py
   ```

2. **Follow the pattern** from `risk_gate.py` and `scorecard.py`:
   - Accept a `DataPacket` as input
   - Return a dictionary with at least: `rating`, `reason`, `disclaimer`
   - Only use the five valid ratings listed above

3. **Wire it up** in `scripts/run_research.py` — call your module after data is fetched.

### What scoring should NOT do

- Connect to a brokerage
- Generate buy/sell commands
- Auto-trade anything

---

## Checklist before you ship a new module

- [ ] Works even when data is missing (graceful fallbacks)
- [ ] Outputs go to the standard folders (`data_packets/`, `research_outputs/`, `final_memos/`)
- [ ] A row is added to `tracker/decision_log.csv`
- [ ] Final memo has all 18 sections
- [ ] Every output includes: **Research-only. Paper-trade-only. Not financial advice.**
- [ ] Final rating is one of the five allowed values

---

## Questions?

Open `README.md` for how to run the system, or look at the existing OpenBB + Dexter
files as working examples.
