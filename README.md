# BQ Repo Log

Current status at a glance: [STATUS.md](STATUS.md) (generated; regenerate via `scripts/status_digest.py`).

System of record for a multi-year Boston Marathon qualifying attempt.

Current working frame:

- BQ category: Male 35-39
- Posted BQ standard: 3:00:00
- Practical planning target: approximately 2:55:00 or faster
- Current Goal A race: half marathon on 2026-12-06
- Current preferred framework: Hanson-inspired half-marathon training

Use `sources/` for durable planning context, `plans/` for upcoming training, `logs/` for completed work, `retros/` for reviews, and `decisions/` for meaningful changes to the plan.
The active weekly log lives in `logs/weekly/week_YYYY-MM-DD.md`; daily entries are appended under the weekly summary there. Any `logs/daily/` content is historical only.

## Home Trip Jump Rope (2026-12-14 → 2027-01-03)

No running until 2027-01-04. Rope is the only training: 30 min/day (not counting stretching), Sundays off.
Full plan and rationale: [decisions/2026-12-14_home_trip_jump_rope_regimen.md](decisions/2026-12-14_home_trip_jump_rope_regimen.md).

| Block | Time | Content |
| --- | --- | --- |
| Prep | 0–5 min | Ankle circles; 2×15 calf raises; 2×15 tib raises; 1 min easy two-foot bounce |
| Rope main set | 5–25 min | Interval set for the week (below) |
| Strength finisher | 25–30 min | Alternate days. **A:** single-leg calf raises 2×12/leg, split squats 2×10/leg. **B:** glute bridges 2×15, side plank 2×30s/side, tib raises 1×20 |

| Week | Main set (20 min) | Jumping time |
| --- | --- | --- |
| Mon 2026-12-14 → Sun 12-20 | 20 × (30s jump / 30s rest) | 10:00 |
| Mon 2026-12-21 → Sun 12-27 | 20 × (40s / 20s); 2 days/wk speed up every 4th round | 13:20 |
| Mon 2026-12-28 → Sun 2027-01-03 | 10 × (90s / 30s); 2 days/wk speed up every 4th round | 15:00 |

- **Hold:** any shin pain during or after a session, or shin tenderness the next morning: repeat the current week's set.
- **Stop:** pain that changes how you jump, or lasts more than 2 days: stop jumping and get it checked by a professional.
- **From 2027-01-04:** rope drops to 5–15 min about 2×/wk alongside running.
- Log on the watch as COROS Jump Rope.

## Current Week

<!-- current-week:start -->
Source: [week_2026-11-16.md](plans/2026-half-marathon/weeks/week_2026-11-16.md)

Week of `2026-11-16`

- Target mileage: `about 33-37`
- Actual mileage so far: `0.00`
- Primary purpose: post-Japan re-entry with SOS restored; last full SOS week before cruise
- Week status: `No days logged yet`

| Day | Planned | Actual | Notes |
| --- | --- | --- | --- |
| Monday | 3 mi recovery @ 11:00-11:45/mi | x | x |
| Tuesday | 7 mi total with 4 x 1 mi strength @ 8:05-8:15/mi, 400m jog recovery (~2:50) between reps, easy miles @ 10:30-11:30/mi | x | x |
| Wednesday | Off | x | x |
| Thursday | 8 mi total with 6 mi @ HMP 8:10-8:20/mi, easy miles @ 10:30-11:30/mi | x | x |
| Friday | 4 mi easy @ 10:30-11:30/mi | x | x |
| Saturday | 11 mi long @ 9:30-11:00/mi, all easy, by effort on hills | x | x |
| Sunday | 4 mi easy @ 10:30-11:30/mi (optional), deck or treadmill; otherwise off | x | x |

This block mirrors the active weekly log summary for the current week. Daily entries for the week live in `logs/weekly/week_YYYY-MM-DD.md`.
<!-- current-week:end -->

## Pace Reference

<!-- pace-reference:start -->
Source: [03_framework.md](plans/2026-half-marathon/03_framework.md#pace-guide)

| Run Type | Pace |
| --- | --- |
| Recovery | 11:00-11:45/mi |
| Easy aerobic | 10:30-11:30/mi |
| Long run | 9:30-11:00/mi |
| Half-marathon pace (HMP) | 8:10-8:20/mi |
| Threshold (~1-hr effort) | 7:53-8:15/mi |
| Strength reps | 8:05-8:15/mi |
| Speed reps | 7:15-7:44/mi |

Hansons tempo runs are run at HMP. Rep target times and recovery jogs: see the source.
<!-- pace-reference:end -->

## Workflow

See [docs/repo_workflow.md](docs/repo_workflow.md) for the operating loop, COROS import steps, and archive rules. Keep tooling AI-tool-agnostic.
