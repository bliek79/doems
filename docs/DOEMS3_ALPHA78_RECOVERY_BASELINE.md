# DOEMS 3.0 - Alpha 7.8 recovery baseline, 16 December 2026

## Scope and safeguards
- This is a source-isolated GitHub test, NOT a Home Assistant rollback.
- Base: exact published `v0.3.0-alpha.7.8`.
- The only additions on this branch are a synthetic benchmark script and CI workflow.
- Installed `v0.3.0-alpha.8.11` is unchanged. No physical battery control enabled.

## Reproduced 72-hour / 288-quarter / no-usable-solar cases
Same synthetic forecast and quarter prices, capacity 7.1 kWh, max charge/discharge 3200 W. Original Alpha 7.8 does not accept `execution_buffer_percent` and does not have the Alpha84 strategy_factory route; these are **not identical strategies**.

| Case | Alpha 7.8 seconds | Alpha 8.11 seconds |
|---|---:|---:|
| constant load/price | 3.526 | 8.476 |
| alternating quarter prices | 4.467 | >150 timeout |
| peak load | 6.628 | >150 timeout |
| cheap valleys | 5.120 | >150 timeout |
| fine-grained quarter prices | 3.530 | >150 timeout |

7.8 output: valid, ready, reserve satisfied on all five. It produced 96-144 action windows (unmerged / numerous), which is NOT evidence that three usable executable slots or Alpha84 contiguous-window decisions are satisfied. Alpha 8.11 constant-load case returned limited/remaining_physical_shortfall, six windows; thus functional outputs differ.

Alpha 8.11 stack sampling in four >150s cases showed:
`planner_72h.calculate_plan72` ->
`alpha84_bundle.compute_strategy_bundle` ->
`alpha84_planning.build_planner_preview` ->
`_simulate_safety`, during candidate-window evaluation.

## Source difference
`alpha84_planning.py` (1605 lines) and `alpha84_bundle.py` (106 lines) were added after Alpha 7.8. Plan72 and its runtime also changed. Removing Alpha84 route entirely is NOT an authorized fix: original Anker EMS strategy, quarter pricing, physical contiguous windows and H7/H8 responsibilities remain user requirements.

## Decision
Alpha 7.8 is now a **verified fast recovery baseline** but NOT a proven functional replacement for installed Alpha 8.11. Next development must port the original Anker EMS source decisions into the 7.8 baseline with 15-minute prices and contiguous windows, then compare full outputs and 3-slot lifecycle, rather than copying the slow 8.11 implementation or inventing a new strategy. The live Home Assistant rollback is not authorized by this benchmark alone.

CI baseline: https://github.com/bliek79/doems/actions/runs/49773570288
8.11 CI: https://github.com/bliek79/doems/actions/runs/49770725824
8.11 stacks: https://github.com/bliek79/doems/actions/runs/49771327862
