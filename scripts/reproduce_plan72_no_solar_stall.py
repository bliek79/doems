"""Stress-reproduce Alpha 8.11 Plan72 stall without changing production code.

Synthetic inputs are NOT the user's live Home Assistant forecast.
Each case is run in a fresh subprocess with a hard 125-second timeout.
"""
from datetime import datetime, timedelta, timezone
from concurrent.futures import ProcessPoolExecutor, TimeoutError
import json
import multiprocessing as mp
import sys
import time
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
import importlib.util
spec=importlib.util.spec_from_file_location("doems_78_planner",ROOT/"custom_components"/"doems"/"planner_72h.py")
native=importlib.util.module_from_spec(spec)
sys.modules[spec.name]=native
spec.loader.exec_module(native)

NOW=datetime(2026,12,15,8,15,tzinfo=timezone.utc)

def run_case(name):
    start=time.perf_counter()
    home=[];solar=[];prices=[]
    for i in range(288):
        stamp=NOW+timedelta(minutes=15*i)
        # 72 hours with NO USABLE SOLAR, like the live Energy Need reason.
        # All values are synthetic. Vary SOC, quarter prices and load.
        if name=="no_solar_constant_load":
            consumption=.25; price=.25
        elif name=="no_solar_alternating_prices":
            consumption=.35;price=.07 if i%2==0 else .60
        elif name=="no_solar_peak_load":
            consumption=.65 if i%12<8 else .10
            price=.04+(i*37%113)/180
        elif name=="no_solar_price_valleys":
            consumption=.30 if i%96<48 else .12
            price=.03 if i%48 in (4,5,6,7,30,31,32,33) else .55
        elif name=="no_solar_fine_grained":
            consumption=.45 if i%96<70 else .20
            price=.06+(i*53%289)/500
        else:
            raise ValueError(name)
        home.append(dict(start=stamp,energy_kwh=consumption))
        solar.append(dict(start=stamp,energy_kwh=0))
        prices.append(dict(start=stamp,import_all_in=price,export_all_in=.03,kind="known"))
    soc=12 if name!="no_solar_constant_load" else 60
    kwargs=dict(now=NOW,soc_percent=soc,capacity_kwh=7.1,
        min_soc_percent=10,reserve_percent=2,charge_efficiency=.92,
        discharge_efficiency=.92,max_charge_power_w=3200,max_discharge_power_w=3200,
        minimum_trade_margin=.10,trade_enabled=True,execution_buffer_percent=2)
    result=native.calculate_plan72(home,solar,prices,practical_windows=True,
        **kwargs)
    return dict(case=name,seconds=round(time.perf_counter()-start,3),
        status=result.get("status"),reason=result.get("reason"),
        valid=result.get("valid"),windows=len(result.get("action_windows",[])),
        safety=result.get("reserve_satisfied"))

if __name__=="__main__":
    names=["no_solar_constant_load","no_solar_alternating_prices",
           "no_solar_peak_load","no_solar_price_valleys","no_solar_fine_grained"]
    ctx=mp.get_context("spawn")
    for name in names:
        with ProcessPoolExecutor(max_workers=1,mp_context=ctx) as pool:
            future=pool.submit(run_case,name)
            try:
                result=future.result(timeout=125)
                print(json.dumps(result),flush=True)
            except TimeoutError:
                print(json.dumps(dict(case=name,timeout_seconds=125,reproduced_stall=True)),flush=True)
                for process in pool._processes.values():
                    process.terminate()
                pool.shutdown(wait=False,cancel_futures=True)
            except Exception as exc:
                print(json.dumps(dict(case=name,error=repr(exc))),flush=True)
                raise
