"""Differential test: exact Alpha 8.11 source output vs prefix-reuse-only revision.

The original published source is loaded from the immutable Git tag
v0.3.0-alpha.8.11; not modified or duplicated. Compare every preview
field and safety allocation (NOT rounded summaries or just chosen slots).
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
from math import sin, pi
from pathlib import Path
import subprocess
import time
import types

ROOT = Path(__file__).resolve().parents[1]
RELATIVE = "custom_components/doems/alpha84_planning.py"
TAG = "v0.3.0-alpha.8.11"
OLD_SHA = "e80b5a3c31cf95711384ebc6f81f5d82bbc861bf"
NOW = datetime(2026, 12, 15, 8, 15, tzinfo=timezone.utc)


def load_module(name, source):
    module = types.ModuleType(name)
    exec(compile(source, name, "exec"), module.__dict__)
    return module


def price(i, mode):
    if mode == "quarter":
        return .23 + .11 * sin(2*pi*i/79) + .05*sin(2*pi*i/11)
    if mode == "hour":
        j = i // 4
        return .23 + .11 * sin(2*pi*j/24) + .05*sin(2*pi*j/5)
    return .30


def build_rows(home, mode, interval):
    at = NOW if interval == 15 else NOW.replace(minute=0)
    count = 72 * 60 // interval
    rows = []
    for i in range(count):
        instant = at + timedelta(minutes=interval * i)
        p = price(i if interval==15 else 4*i, mode)
        rows.append(dict(time=instant.isoformat(), home_consumption_kwh=home,
                         solar_kwh=0., import_price=p, export_price=p-.05,
                         price_source="known_pt15m" if interval==15 else "known_hourly"))
    return rows,at


def run(module, rows, at, soc, interval):
    kwargs = dict(now=at, interval_minutes=interval, capacity_kwh=7.1,
                  min_soc_percent=5)
    need = module.build_energy_need_analysis(rows, soc, 7, **kwargs)
    began = time.perf_counter()
    preview = module.build_planner_preview(rows, need, soc, 92, 92, .1,
                                           3200, 3200, **kwargs)
    elapsed = time.perf_counter()-began
    return need, preview,elapsed


def main():
    old_blob = subprocess.check_output(["git", "rev-parse",f"{TAG}:{RELATIVE}"],
                                       cwd=ROOT, text=True).strip()
    assert old_blob == OLD_SHA, "Original release source was not byte-verified"
    original_source = subprocess.check_output(
        ["git","show",f"{TAG}:{RELATIVE}"],cwd=ROOT,text=True)
    revised_source = (ROOT / RELATIVE).read_text()
    original = load_module("h8_original_alpha811", original_source)
    revised = load_module("h8_source_with_memoized_trials", revised_source)
    for name,home,soc,mode,interval in [
        ("reference_hourly", .46, 25., "hour", 60),
        ("low_home_15m", .045, 50., "quarter", 15),
        ("winter_15m", .115, 25., "quarter", 15),
        ("equal_hour_prices_15m", .115, 25., "hour", 15),
    ]:
        rows,at=build_rows(home,mode,interval)
        old_need,old_preview,old_time=run(original,rows,at,soc,interval)
        new_need,new_preview,new_time=run(revised,rows,at,soc,interval)
        assert old_need==new_need, f"Energy Need changed: {name}"
        if old_preview!=new_preview:
            for field in old_preview:
                if old_preview[field] != new_preview.get(field):
                    raise AssertionError(f"Original Alpha 8.11 output changed: {name}.{field}")
            raise AssertionError(f"New extra output fields were added: {name}")
        print(f"EXACT_PARITY {name} PASS original={old_time:.3f}s "
              f"revised={new_time:.3f}s speedup={old_time/max(new_time,1e-8):.2f}x",flush=True)


if __name__=="__main__":
    main()
