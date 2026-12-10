# Decision Gate - 2026-12-10

## Decision

After the 2026-12-06 half marathon, stop writing forward week plans and take
about two weeks fully off running. No week 19+ plan files are created for the
recovery period; planning resumes when the next cycle is chosen.

## Facts

- The 2026 half-marathon block ended with race week 18 (`week_2026-11-30.md`);
  the race was Sunday 2026-12-06.
- No runs are recorded in COROS from 2026-12-07 through the import on 2026-12-10.
- `scripts/ingest.sh` previously required a plan for the current week and failed
  with `No week plan found for 2026-12-07`. Ingest was changed to skip the
  current week when it has no plan, so imports keep working through unplanned
  periods. An imported run in a week with no plan still fails loudly.

## Preference

The runner usually takes two weeks off after half and full marathons.

## Risk

Low. A short full break after a goal race is normal recovery. Fitness lost over
two weeks is modest and comes back during the first weeks of the next cycle.
The shin-splint history (since 2026-08-12) is a reason to rest, not to rush back.

## Adaptation

- If any running happens during the break, it is easy and unstructured. Claude
  adds a minimal recovery entry for that week at import time so ingest can place
  it; the operator still only drops `.fit` files.
- The next cycle (goal race, framework, start date) is a separate decision with
  its own record.

## Final Call

Two weeks off; no forward plans until the next cycle is chosen.
