"""
run_all.py - Runs the eight sections, saves the figures and the numbers.

    python run_all.py          everything (a few minutes)
    python run_all.py 3 5      only sections 3 and 5

Logic:  for each section   compute() once  ->  plot()  ->  numbers to results/
"""
import importlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "strategies"))
import numpy as np                                       # noqa: E402

SECTIONS = {1: "s1_the_account", 2: "s2_trend_and_levels", 3: "s3_impulses", 4: "s4_patterns",
            5: "s5_indicators", 6: "s6_volume", 7: "s7_capital", 8: "s8_long_run"}


def clean(x):
    """Keeps only plain numbers and text: JSON does not understand arrays or our dataclasses."""
    if isinstance(x, dict):
        y = {" ".join(map(str, k)) if isinstance(k, tuple) else str(k): clean(v) for k, v in x.items()}
        return {k: v for k, v in y.items() if v is not None}
    if isinstance(x, (bool, int, str)): return x
    if isinstance(x, (float, np.floating)): return round(float(x), 4)
    if isinstance(x, tuple): return [clean(v) for v in x]
    return None                                          # arrays, trades and series are not saved


if __name__ == "__main__":
    wanted = [int(a) for a in sys.argv[1:]] or list(SECTIONS)
    for k in wanted:
        module = importlib.import_module(SECTIONS[k])
        res = module.compute()
        module.plot(res)
        (ROOT / "results" / f"{SECTIONS[k]}.json").write_text(json.dumps(clean(res), indent=1, ensure_ascii=False))
        print(f"section {k} done", flush=True)
