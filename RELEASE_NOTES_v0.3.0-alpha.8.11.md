# DOEMS 3.0 0.3.0-alpha.8.11 — H7 manual terminal-slot recovery

**Narrow observer-only pre-release** built directly on published
`v0.3.0-alpha.8.10` (commit `8cea175c287b77198c4886671392a8f55ce8f124`).
It fixes a live three-slot assignment defect, without carrying forward
unfinished H5.4/H5.6 or H8 experimental source modifications.

## Reproduced live fault (15 December 2026)

- Slot 1 was correctly automatic `laden/pending`.
- Slots 2 and 3 were manual `geen/geannuleerd`, but were incorrectly
  treated as permanently occupied.
- The Plan Store was `ready` and storage revision was 6861;
  `ready` did **not** mean all three slots could be allocated.

## Exact fix against original Anker EMS Alpha84

- `plan_slot_assignment.py` allows empty or terminal manually owned
  `geannuleerd`, `voltooid` and `fout` slots to be reused, consistently
  with the original Alpha84 Store contract.
- `plan_store.py` applies the matching rule to the **persisted** Store
  write, not just the Bridge preview.
- Manual plans with actionable `concept`, `pending` or `actief`
  states remain protected. The existing due/active automatic slot
  retains its identity and is never displaced by a new candidate.
- Stable identity and priority are preserved across storage commits
  and restarts.

## Verification

- Exact incident regression: one automatic pending slot, two cancelled
  manual empty slots, **12 eligible candidates** => all three slots
  assigned and **9 overflow**, with slot 1 unchanged.
- Terminal manual plans retaining an earlier `laden` or `ontladen`
  action can also be reused once definitively cancelled/completed/failed.
- Isolated tests verify manual protection, revisions and Store restart.
- Exact source hashes of the two reviewed changes are locked:
  `plan_slot_assignment.py`:
  `ca76ff02cca22c29be0d7f6ea490ddb270ad3250`.
  `plan_store.py`:
  `6c5b2dcf106270f149c67f533a63bf199d5460a9`.
- Development CI at `046e1d674f918eae72d12ab84b2692fe1d81444c`:
  Python 3.12/3.13/3.14 each **34 targeted tests and 950 full
  regressions passed**, Foundation CI and general DOEMS CI both green.
- This release separately repeats the complete Python matrix, targeted
  H7 and H5.1–H5.3 regressions, original protected-source contract,
  clean source packaging and SHA256 provenance **before publication**.

## Everything else remains unchanged

- Alpha 8.10 H5.1 safety choice, H5.2 timing and H5.3 SOC resolution.
- Solar Forecast Remaining Today and all prior integrated sensors.
- Original Alpha84 strategy, actual 15-minute prices and contiguous
  windows, Scheduler and all 24 slot-related entities and 6 diagnostics.
- The complete Plan72 calculator, runtime, Bridge and Store Writer.
- **No physical battery execution authority.** No change in Home
  Assistant until the user explicitly installs this version.
- Existing releases/tags, GitHub main and historic H7 approval untouched.

## Still open

The observed first slot had `requested_energy_kwh = 4.436` but
`planned_energy_kwh = 1.5814933837429097`; `energy_shortfall_kwh =
2.8545066162570905`. **This H5.6 physical capacity/SOC issue is
not repaired or approved here.** H8 Scheduler chain, live acceptation
and physical execution remain separate tasks.

After installation, validate that slots 2 and 3 are automatically
reused **when there are eligible future candidates** and verify their
`origin`, `lifecycle_status`, `planner_identity` and Store overflow.
