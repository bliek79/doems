# DOEMS 3.0 - original Anker EMS Alpha84 source-parity restoration (work in progress)

## Explicit user contract
- No own strategy, new optimiser, trading rule, safety rule, or new architecture.
- Original `bliek79/dummy-os-anker-ems` tag `0.0.1-alpha.84` commit `6ff976ab8e0b3a9641c32372dc8d2fdafc55db7d` is the authoritative functional reference.
- Preserve native 15-minute prices without averaging and join contiguous executable windows.
- Preserve all three persistent manual/automatic slots, protected manual priority, H7/H8 responsibilities, original forecast and safety constraints.
- Do not publish, merge, or enable battery execution until the complete real HA chain is validated.

## Live incident (15-16 December 2026)
Installed DOEMS v0.3.0-alpha.8.11, Energy Need ready/valid,
Plan72 calculating > 581 s, 3 stale discards, requested generation 9,
Action Bridge invalid / plan72_recalculation_pending, Plan Store blocked.
These facts do not prove which function is slow; source code must be profiled.

## Source audit findings
Original Alpha84 `planner_preview.py` chooses cheapest feasible interval
with latest-on-ties and computes safety energy. The DOEMS native quarter
`alpha84_planning.py` had a second, separately designed exhaustive
contiguous-window cost search before its existing cheapest-interval
allocation. This extra search was not present in the frozen Alpha84 source.
The original Alpha84 policy must select intervals; the existing Bridge
may group adjacent selected intervals into executable actions.

A separate DOEMS-only
`planner_72h.py::_reconcile_alpha84_physical_safety` adds physical
safety commands after the source strategy, with nested trial simulations.
It remains in the current branch until its effect on source parity,
physical feasibility and tests is proven; it is **not** authorized as
an alternative strategy.

## Investigated and rejected: interval-only source rollback
The experimental deletion of the DOEMS quarter-window optimiser was tested
and **reverted byte-for-byte** to published Alpha 8.11 because it violated
the approved contiguous-window requirement: three fragmented actions were
selected where one continuous executable window was required.
The frozen-source hash gate also correctly rejected the change.
Original hourly Alpha84 source tests passed but are insufficient to
approve the native quarter result.

Reproducible 288-distinct-price benchmark:
- Published Alpha 8.11 source 12.855 s, full native Plan72 13.695 s.
- Experimental interval-only source 16.401 s, native 17.225 s.
- Published native `_simulate_safety` ran 3506 times; experiment 4251.
- The physical safety reconciliation was <1 s in this scenario.

This benchmark does **not** reproduce the live 581–623 second workload.
Therefore the exact live bottleneck remains open and no production code
change is approved. The source-parity restoration branch is a diagnostic
record only; do not merge or publish it as a fix.

## Verification required
1. Compare exact original Alpha84 reference outputs against DOEMS
   for every hour-equivalent case; compare native-quarter pricing
   against same original priority rules without invented tolerances.
2. Profile true 288 distinct-quarter-price and safety-need scenarios.
3. Prove no loss of 72h plan actions, safety, trade, SOC, manual
   commitments, three slots, persistent Store, or Scheduler.
4. Prove full Python 3.12/3.13/3.14 regressions, original source
   hash locks and physical observer-only mode.
5. Confirm live Home Assistant calculation time, stale discards,
   Bridge validity, Store ready and all three slots after installation.
6. Treat any regression or source difference as a release blocker.

No release tag or Home Assistant deployment is authorized by this
diagnostic branch.
