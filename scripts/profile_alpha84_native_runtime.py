"""Reproduce Alpha84 reference vs DOEMS 8.11 native runtime, timing each stage.

Diagnostics only. Does not change strategy or authorize battery execution.
"""
import cProfile
import importlib.util
import io
import json
from pathlib import Path
import pstats
from time import perf_counter

root = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("chain_diagnostic", root / "scripts" / "verify_alpha84_repaired_chain.py")
verify = importlib.util.module_from_spec(spec)
spec.loader.exec_module(verify)

def run_case(name, rows, soc):
    profiler = cProfile.Profile()
    start = perf_counter()
    profiler.enable()
    report = verify.compare_case(rows, soc)
    profiler.disable()
    duration = perf_counter() - start
    out = io.StringIO()
    pstats.Stats(profiler, stream=out).sort_stats("cumtime").print_stats(35)
    diag = report["diagnostic"]
    print(json.dumps({"scenario":name,"duration_s":round(duration,3),
        "original_vs_source_deviations":diag["hourly_source_difference_count"],
        "source_vs_physical_deviations":diag["source_native_difference_count"],
        "candidate_counts":diag["candidate_counts"]},sort_keys=True),flush=True)
    print(out.getvalue(),flush=True)
    return duration

if __name__ == "__main__":
    cases=verify.scenarios()
    for name in ("safety_valley", "no_solar", "trading", "solar_surplus"):
        if name in cases:
            rows,soc=cases[name]
            run_case(name,rows,soc)
