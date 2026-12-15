# DOEMS 3.0 - H7/H8 three-slot incident and Alpha84 terminal-slot repair

Date of live incident: **15 December 2026**, Home Assistant installed release **v0.3.0-alpha.8.10**.
Source baseline: published release tag `v0.3.0-alpha.8.10`,
commit `8cea175c287b77198c4886671392a8f55ce8f124`.
Original strategy reference: `bliek79/dummy-os-anker-ems`, original
Alpha84 tag `0.0.1-alpha.84` commit `6ff976ab8e0b3a9641c32372dc8d2fdafc55db7d`.

## Live user evidence at 06:55 Netherlands time

| Slot | Origin | Action | Lifecycle | Actual behavior in 8.10 |
| --- | --- | --- | --- | --- |
| 1 | automatic_72h_planner | laden | pending | Correctly owned and protected |
| 2 | manual | geen | geannuleerd | Wrongly marked unavailable to auto planner |
| 3 | manual | geen | geannuleerd | Wrongly marked unavailable to auto planner |

`sensor.doems_plan_store_status=ready`, storage revision 6861. This is
NOT proof of three functional automatic slots.
Slot 1 scheduled `2026-12-15T08:45:00Z`, `power_start_time=08:47Z`,
`planned_end_time=14:00Z`, `source_plan_generation=110`,
`origin=automatic_72h_planner`, `lifecycle_status=pending`.
No physical execution is authorized, both
`physical_execution_authority=false` and `execution_enabled=false`.

A separate **unresolved** observation is that slot 1 requests
`requested_energy_kwh=4.436` but physically plans
`planned_energy_kwh=1.5814933837429097`,
`energy_shortfall_kwh=2.8545066162570905`,
while target SOC is 100% and projected end SOC ~58.116%.
Do not misclassify that physical shortfall as this slot-ownership fix.
It requires source-vs-physical H5.6 analysis.

## Reproduced code defect in Alpha 8.10

1. `plan_slot_assignment.py` selected a manual slot as available
   only if `action in {None,geen}` AND lifecycle status was
   `concept`. This excluded the two live `manual/geen/geannuleerd`
   slots and artificially restricted a three-slot planner to one slot.
2. `plan_store.py` independently used the same wrong rule in
   `async_sync_automatic_plans`. Repairing only the preview would not
   suffice: the persistent Store would still reject the proposals.
3. These two **specific** divergences from original Alpha84 were already
   identified and corrected in *unmerged draft* PR #114 in November 2026.
   The 8.10 release shipped without those particular Store fixes.
4. Existing `pending` and `actief` manually owned plans remain
   **protected**. Only empty or terminal
   (`geannuleerd`, `voltooid`, `fout`) manual slots are reusable.
   An actionable manual `concept` remains protected.

## Exact isolated correction

On this branch, only the previously reviewed PR #114 versions of:
- `custom_components/doems/plan_slot_assignment.py`, Git blob
  `ca76ff02cca22c29be0d7f6ea490ddb270ad3250`.
- `custom_components/doems/plan_store.py`, Git blob
  `6c5b2dcf106270f149c67f533a63bf199d5460a9`.

Both are exact file copies from the reviewed repair draft, verified
against the published 8.10 base to differ **only at the terminal manual
reusable decision**. No other PR #114 changes were brought over.

## Acceptance and safeguards

- `tests/test_plan_slot_assignment_ch7.py`: 12 eligible candidate
  windows, one protected automatic `pending` slot, two cancelled
  manual empty slots must produce **3 assigned slots and overflow 9**.
- `tests/test_plan_store_persistence_ch7.py`: real Store Writer must
  persist three assignments, preserve existing slot-1 identity, report
  overflow 9, survive restart, and protect other live manual actions.
- Terminal manual plans retain action text after cancellation/finish/
  fault and still become reusable, while manual `pending`,
  `actief` and actionable `concept` plans stay protected.
- The release validator preserves unchanged source hashes of
  Plan72, original Alpha84 strategy adapter, H7/H8 Scheduler,
  Action Bridge, Store Writer, and all existing entity IDs.
  Only the two intentionally modified Store/assignment hashes
  receive updated locks.
- Run the full Python 3.12/3.13/3.14 regression matrix before
  proposing publication; no physical battery commands in the tests.
- **Not automatically fixed or validated:** actual HA installation,
  number of current eligible forecast candidates, H8 due actions,
  the slot-1 energy shortfall, physical SOC trajectory, and all H5.6
  follow-up items.

Release and merge remain blocked pending review; do not overwrite
installed Alpha 8.10, H7 historical approved tags, or GitHub main
until the exact release is separately tested and approved.
