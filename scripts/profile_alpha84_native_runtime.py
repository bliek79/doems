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

    # A true 288-point varying-price run, unlike hourly-expanded oracle data.
    # Preserve the source safety-valley loads; vary only within-hour prices.
    from datetime import datetime, timedelta
    base_rows, soc = cases["safety_valley"]
    forecast = []
    home = []
    solar = []
    prices = []
    for h, row in enumerate(base_rows):
        hour = datetime.fromisoformat(row["time"])
        for q in range(4):
            stamp = hour + timedelta(minutes=15*q)
            import_price = float(row["import_price"]) + (q - 1.5) * 0.008 + (h % 7) * .0001
            export_price = float(row["export_price"]) + (q - 1.5) * .002
            forecast.append(dict(time=stamp.isoformat(),
                home_consumption_kwh=float(row["home_consumption_kwh"])/4,
                solar_kwh=float(row["solar_kwh"])/4,
                import_price=import_price, export_price=export_price, price_source="known"))
            home.append(dict(start=stamp,energy_kwh=float(row["home_consumption_kwh"])/4))
            solar.append(dict(start=stamp,energy_kwh=float(row["solar_kwh"])/4))
            prices.append(dict(start=stamp,import_all_in=import_price,export_all_in=export_price,kind="known"))
    kwargs=dict(now=verify.NOW,soc_percent=soc,capacity_kwh=7.2,
        min_soc_percent=5,reserve_percent=5,charge_efficiency=.92,
        discharge_efficiency=.92,max_charge_power_w=3200,max_discharge_power_w=3200,
        minimum_trade_margin=.1,trade_enabled=True,execution_buffer_percent=0)
    for label, func in (
        ("288-quarter-varying-source",lambda:verify.bundle.compute_strategy_bundle(forecast,**kwargs)),
        ("288-quarter-varying-native",lambda:verify.native.calculate_plan72(home,solar,prices,
            practical_windows=True,strategy_factory=verify.bundle.compute_strategy_bundle,**kwargs)),
    ):
        profiler=cProfile.Profile()
        start=perf_counter()
        profiler.enable()
        result=func()
        profiler.disable()
        elapsed=perf_counter()-start
        out=io.StringIO()
        pstats.Stats(profiler,stream=out).sort_stats("cumtime").print_stats(30)
        print(json.dumps({"scenario":label,"duration_s":round(elapsed,3),
            "valid":result.get("valid",result.get("plan72",{}).get("auto_plan_72h_valid")),
            "candidate_count":len(result.get("action_windows",result.get("action_bridge",{}).get("auto_bridge_candidates",[])))},sort_keys=True),flush=True)
        print(out.getvalue(),flush=True)
