from pathlib import Path
import runpy

print("Launching Stock Intel Hedge Fund Brain — Power Research Runner V2")
print("Research-only. Paper-trade-only. Not financial advice.\n")

runpy.run_path(str(Path("scripts/run_power_research_v2.py")), run_name="__main__")
