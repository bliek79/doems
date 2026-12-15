"""Diagnostic only: profile pure published Alpha 8.11 DOEMS Plan72 on varied quarter tariffs.

No Home Assistant import, recorder reads, integration setup, Store writes,
scheduler use or battery actuation. Use small independent synthetic winter
snapshots to separate economic Alpha84 choice from native physical replay.
These cases are NOT the user's live private forecast.
"""
from __future__ import annotations

import cProfile
from datetime import datetime, timedelta, timezone
import importlib
import io
import json
from pathlib import Path
import pstats
import signal
import sys
import time
import types
from math import sin, pi

ROOT = Path(__file__).resolve().parents[1]
package_name = "doems_plan72_perf"
package = types.ModuleType(package_name)
package.__path__ = [str(ROOT / "custom_components/doems")]
sys.modules[package_name] = package
planner = importlib.import_module(package_name + ".planner_72h")
bundle = importlib.import_module(package_name + ".alpha84_bundle")
START = datetime(2026, 12, 15, 8, 15, tzinfo=timezone.utc)
QUARTERS = 288
MAX_SECONDS = 32


def forecast(home_kwh, price_pattern="quarter"):
    stamps = [START + timedelta(minutes=15 * i) for i in range(QUARTERS)]
    home = [{"start":s,"energy_kwh":home_kwh} for s in stamps]
    solar = [{"start":s,"energy_kwh":0.0} for s in stamps]
    prices = []
    for i, t in enumerate(stamps):
        hour = i // 4
        if price_pattern == "quarter":
            import_price = .23 + .11 * sin(2*pi*i/79) + .05*sin(2*pi*i/11)
        elif price_pattern == "hour":
            import_price = .23 + .11 * sin(2*pi*hour/24) + .05*sin(2*pi*hour/5)
        else:
            import_price = .30
        prices.append({"start":t,"import_all_in":import_price,
                       "export_all_in":import_price - .05,"kind":"known_pt15m"})
    return home, solar, prices


def timeout(_signum, _frame):
    raise TimeoutError("synthetic 32-second per-case profiling guard")


def check_case(name, home_quarter, soc, prices="quarter", trade=False):
    data = forecast(home_quarter, prices)
    parameters = dict(now=START, soc_percent=soc, capacity_kwh=7.1,
                      min_soc_percent=5, reserve_percent=7,
                      charge_efficiency=.92, discharge_efficiency=.92,
                      max_charge_power_w=3200, max_discharge_power_w=3200,
                      minimum_trade_margin=.10, trade_enabled=trade,
                      practical_windows=True,
                      strategy_factory=bundle.compute_strategy_bundle)
    profiler = cProfile.Profile()
    before = time.perf_counter()
    result = {"scenario":name, "home_kwh_each_quarter":home_quarter,
              "starting_soc_percent":soc,"price_resolution":prices,
              "trade_enabled":trade}
    previous_handler = signal.signal(signal.SIGALRM, timeout)
    signal.setitimer(signal.ITIMER_REAL, MAX_SECONDS)
    try:
        profiler.enable()
        plan = planner.calculate_plan72(*data, **parameters)
        result["valid"] = plan.get("valid")
        result["reason"] = plan.get("reason")
        result["action_window_count"] = plan.get("action_window_count")
    except TimeoutError as e:
        result["timeout"] = str(e)
    finally:
        profiler.disable()
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, previous_handler)
        result["wall_seconds"] = round(time.perf_counter() - before, 3)
    output = io.StringIO()
    pstats.Stats(profiler, stream=output).strip_dirs().sort_stats("cumulative").print_stats(26)
    result["top_cumulative_calls"] = output.getvalue()
    print("CASE", name, "wall",result["wall_seconds"],"timedout",bool(result.get("timeout")),
          "valid",result.get("valid"),"actions",result.get("action_window_count"),flush=True)
    print(result["top_cumulative_calls"],flush=True)
    return result


def main():
    report = []
    for args in (
        ("no_solar_low_home_varying_quarters", .045, 50, "quarter", False),
        ("no_solar_winter_varying_quarters", .115, 25, "quarter", False),
        ("no_solar_winter_equal_hour_prices", .115, 25, "hour", False),
        ("no_solar_winter_varying_with_trade", .115, 25, "quarter", True),
    ):
        report.append(check_case(*args))
        output = ROOT / "build/h8-plan72-profile.json"
        output.parent.mkdir(exist_ok=True)
        output.write_text(json.dumps(report,indent=2,ensure_ascii=False)+"\n")
    print("COMPLETED_CASES",len(report),flush=True)


if __name__ == "__main__":
    main()
