# Source audit: DOEMS 0.3.0-alpha.7.8 versus original Anker EMS Alpha84
Date: 16 December 2026. **No production code changed.**

## Immutable references
- DOEMS: `bliek79/doems` tag `v0.3.0-alpha.7.8`.
- Anker: `bliek79/dummy-os-anker-ems` commit `6ff976ab8e0b3a9641c32372dc8d2fdafc55db7d` (tag `0.0.1-alpha.84`).
- The frozen `tests/fixtures/alpha84/planner_preview.py` in DOEMS 7.8 is **byte-identical** to Anker's `custom_components/anker_ems/planner_preview.py` at this commit (same git blob `678ee33756e7f8a06d4fe5af9f02f9abe44e6f25`). This proves the reference fixture is genuine, **not** that the production planner uses it.

## Source findings by responsibility

| Responsibility | DOEMS Alpha 7.8 | Anker Alpha84 | Audit verdict |
|---|---|---|---|
| Solar / home forecast | DOEMS `solar_forecast.py`, `energy_forecast.py` | `home_forecast.py`, forecast adapter | Different implementations. Output equivalence not proven. |
| Energy Need | `energy_need.py` (3446 chars) | `energy_need.py` (6881 chars) | Different code and API, no complete behavioral parity proof. |
| Safety planning | `planner_72h.py::_safety_windows` (DOEMS-native quarter-aligned) | `planner_preview.py::build_planner_preview`, `_simulate_safety` | DOEMS has independent quarter-based scheduling implementation. Source is not a port. One Alpha84 safety test compares selected hours, not the full plan. |
| Trading | DOEMS `_trade_windows` / `_trade_schedule` | Anker `planner_preview.py`, `planner_72h.py`, `planner_multirate.py` | Different implementation; trade decisions, reserve, and ordering not proven equivalent. |
| 72h projection | DOEMS `calculate_plan72`, 71652 characters | Anker `build_72h_plan_preview`, 31888 characters | Not equivalent source or API. Different SOC/energy flow model. |
| Quarter prices | DOEMS native 288 quarter slots, `quarter_windows_v1` | Anker Alpha84 uses multirate planner/72h preview with hourly-or-native-price handling | Quarter support is not proof of same decision rules. |
| Action Bridge | DOEMS `build_action_bridge` (23587 chars) | Anker `build_planner_action_bridge` (31176 chars) | Different candidate mapping, no full end-to-end equivalence test established. |
| 3-slot persistence | Both `AnkerEmsPlanStore` but 30136 vs 21311 chars | Three persistent slots | Shared class name does not prove exact lifecycle semantics. DOEMS H7 persistence and manual protection exist; complete Alpha84 equivalence unproven. |
| Store writer | DOEMS `plan_store_writer.py`, blocks invalid/mismatched generations | Anker planner/bridge/slot integration | DOEMS-specific generation/fingerprint consistency contract. |
| Scheduler | No `custom_components/doems/scheduler.py` in 7.8 source tree | Anker `scheduler.py` with `AnkerEmsScheduler.evaluate` | **Not implemented as same component in DOEMS 7.8.** |
| Physical execution | DOEMS Plan72 explicitly `observational_only=True`, `execution_enabled=False` | Anker `execution.py` controller with `async_execute_automatic_plan`, `async_stop` | **Deliberate project-stage difference**; physical authority remains with Anker. Not full functional parity. |

## Direct code evidence
- DOEMS `planner_72h.py` contains independent `_Model.simulate`, `_safety_schedule`, `_trade_schedule`, `_safety_windows`, `_trade_windows`, `_compact_windows`, `calculate_plan72`.
- Anker has separate `planner_preview.py::build_planner_preview`, `planner_72h.py::build_72h_plan_preview`, `planner_multirate.py::compute_alpha80_planner_bundle`, and `planner_action_bridge.py::build_planner_action_bridge`.
- DOEMS `tests/test_alpha84_safety_strategy.py` extracts and runs the **actual frozen Anker source** and compares selected cheapest safety hours in some tests; that is **partial parity only**. This file itself says: "Alpha84 cheapest-feasible safety selection, adapted to native quarters." Its tests do not establish full source-equivalence of trade, SOC projection, 3 slots, or scheduler.
- DOEMS 7.8 Plan72 outputs explicitly `observational_only=True`, `execution_enabled=False`.
- Original Anker execution controller exists and handles physical commands; no equivalent DOEMS execution controller is present in the 7.8 source tree.

## Independent benchmark (not parity evidence)
Identical synthetic 288-quarter no-solar forecast inputs:
- DOEMS 7.8: 3.526, 4.467, 6.628, 5.120, 3.530 s, all ready/valid.
- DOEMS 8.11: 8.476 s on constant case, four other cases exceeded 150 s.
- DOEMS 7.8 returned 96-144 action windows in these scenarios. Fast runtime **does not** mean original Anker strategy, practical contiguous commands, or three-slot outputs match.
- GitHub Actions: https://github.com/bliek79/doems/actions/runs/49773570288

## Overall verdict
**NO: Alpha 7.8 cannot be signed off as a complete faithful copy of Anker Alpha84.**
It has a real frozen Alpha84 fixture and limited targeted parity tests, but a separate native Plan72 planner, different Bridge and energy need, and no identical Scheduler or execution component. It is a fast baseline, not a fully validated functional baseline.

## Mandatory next verification before design or rollback
1. Define a canonical set of *actual Anker Alpha84* input/output decisions and compare on identical energy need, SOC, prices, forecast, manual slots, and 72h horizon.
2. Prove safety/deadline, cheapest charge choice, trade/discharge, reserve, SOC trajectories, full action candidate mapping, manual priority, and three-slot persistence.
3. Isolate *necessary* 15-minute adaptations from independently designed decisions. Every non-equivalent strategy rule must be removed or explicitly approved.
4. Scheduler and physical execution must be treated as separate project-stage responsibilities, not silently counted as equivalent.
5. No source modification, tag, installation, or release is authorized by this audit.
