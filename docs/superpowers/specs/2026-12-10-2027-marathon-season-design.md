# 2027 Marathon Season — Design

Date: 2026-12-10. Status: approved by operator 2026-12-10.

## Intent and the why

Run a full marathon in December 2027 after a real year-long buildup. The
runner's only marathon so far is NYC 2023-11-05 (3:53:03 chip), and they ran it
without the base they have now. "Proper" for this season means **arriving at
the marathon-specific block with a steady ~40 mi/wk base**, not starting the
block from ~25 mi/wk with gaps. The half marathon is what the runner finds most
exciting, so the season includes a summer half that is a real race, not a
throwaway.

This season is one step in the multi-year BQ arc (`sources/00_canonical_context.md`:
3:00 standard, ~2:55 practical target, sub-1:33 half checkpoint). It is not
expected to produce a BQ.

## Where the runner is (facts, 2026-12-10)

- 2026-12-06 half: 1:47:37 chip, negative split (8:23 / 8:09 / 8:06 per 4.37 mi).
- Equivalents: `race_equivalency.py` gives a 3:44:22 marathon; COROS fitness
  assessment predicts 3:42:49 (VO2max 49, threshold pace 4:43/km ≈ 7:36/mi).
- 2026 weekly mileage mostly 20–35 mi; high week 43.75 mi (week of 2026-10-05).
  Disruptions: shin splints from 2026-08-12, Japan travel Oct–Nov, cruise late Nov.
- Known limiter: consistency after gaps (canonical context).

## Goals

- Finish the 2027 marathon with a big PR over 3:53:03. The goal time is set
  after the summer half, not now.
- Reach the marathon block (Mon 2027-08-02) at ~40 mi/wk sustained, with no
  shin flare-up.
- Race the summer half hard as a fitness benchmark and to set marathon paces.
- **Summer half Goal A: 1:33:56 (7:10/mi)** (operator, 2026-12-10).
  - Derivation: the half equivalent of a 2:55:00 marathon (the practical BQ
    target) is 1:23:56 from `race_equivalency.py`. Goal A adds 10 min to that.
  - It is 13:41 faster than the 2026-12-06 chip time (1:47:37, 8:13/mi), and
    it sits next to the arc's sub-1:33 half checkpoint.

## Non-goals

- No BQ attempt in 2027.
- No separate half-specific training block in the spring. The half runs off
  marathon-base fitness.
- No second peak before the summer half.

## Anti-goals (failure even if the plan "works")

- Ramping volume so fast that the shins flare and cost weeks. The limiter is
  consistency, so a missed month is worse than a slow ramp.
- A base phase that turns into a string of hard sessions. Base is mostly easy.

## Constraints

- **No running 2026-12-07 → 2027-01-03.** The operator's two-weeks-off habit
  after goal races (`decisions/2026-12-10_post_race_two_weeks_off.md`) runs
  straight into a trip home, 2026-12-11 → 2027-01-03, with no running.
  **Jump rope continues during the trip** (operator). That makes four weeks
  without running. The decision record is updated to match.
- **Portugal 2027-03-10 (Wed) → 2027-03-20 (Sat), tentative: full break, no
  running.**
- Marathon date is a placeholder: **Sun 2027-12-05** (first Sunday of December).
  The race is not chosen yet. Every block date shifts with it.
- Framework: Hansons (operator preference). Marathon block = 18 weeks, long run
  capped at 16 mi, 6 days/wk in block.
- Existing gates still apply: 58–60 mpw gate (`docs/decision_formats.md`),
  cutbacks trim easy days first and protect SOS and the long run.
- Operator boundary: the operator only drops `.fit` files; everything else is
  Claude's.

## Approaches considered

- **A. Spring half goal block, then marathon block.** Base Jan–Feb, a 12–14
  week Hansons half block peaking in April or May, a rebuild, then the
  marathon block. It has a dedicated half PR shot, but it creates two peaks
  and a taper/recovery dip that hits the known consistency limiter.
  The March trip would also land mid-block.
- **B. Long base, half as an in-block tune-up.** One continuous base build,
  with the half raced around block week 10–12 the way Hansons places it. This
  gives the most consistency, but there is nothing to race until fall.
- **C. Long base plus a summer half, then the block. (Chosen.)** The same
  continuous base as B, with a half raced hard in late June or July off a
  one-week mini-taper. It keeps one peak, gives a mid-year race and gives real
  data for marathon paces. The trade-off is a strong half rather than an
  all-time best. Chosen by the operator on 2026-12-10; March travel fits
  because it falls in base, with no race-specific work to protect.

## Season shape (decided)

| Phase | Dates | Shape |
| --- | --- | --- |
| Off / home trip | 2026-12-07 → Sun 2027-01-03 | No running. Jump rope only during the home trip (12-11 → 01-03). |
| Return to run + Base I | Mon 2027-01-04 → Sun 2027-03-07 | 9 weeks. 5 days/wk, easy plus strides. ~12–15 mi in week 1, building to ~30 mi. Long run to ~8–10 mi. Gym starts this week. |
| Pre-trip / trip | Mon 03-08 → Sat 03-20 | Normal Mon–Tue easy, then the full break. |
| Re-entry | week of Mon 2027-03-22 | Reduced re-entry week, then resume the ramp. |
| Base II | Apr → late Jun | ~30 → 40 mi; hills and light tempo early. In the last 6–8 weeks before the half, 1 SOS/wk of half-specific work (threshold, then HMP toward 7:10/mi). Long run to 10–12 mi. |
| Summer half | one Sunday, late Jun–mid Jul (race TBD) | One-week mini-taper, race hard, one easy week after. |
| Marathon block | Mon 2027-08-02 → Sun 2027-12-05 | 18-week Hansons; peak ~50–55 mi; 58–60 only via the gate. |

## Strength and jump rope (operator, 2026-12-10)

- **Gym strength during base only.** Strength sessions run through Base I and
  Base II. **No gym sessions during the marathon block** (operator decision).
  - Claude's calls:
    - 2 sessions/wk, heavy lower body (squat or deadlift pattern, lunges,
      calf raises) plus core.
    - Sessions go on easy or rest days, never the day before the long run.
    - Taper to 1 session/wk in the last ~2 weeks of July, then stop at
      2027-08-02.
    - Rationale: strength training improves running economy (Blagrove et al.
      2018, *Sports Medicine*, systematic review). Calf and lower-leg strength
      supports the shin history.
- **Jump rope for variety.** The operator's purpose is variety. It is not
  meant to cut mileage substantially or to reduce impact. Base-phase mileage
  targets therefore stay as written (~40 mi by late June).
  - Claude's calls:
    - Short sessions (5–15 min) about 2×/wk during base, after an easy run or
      as the warm-up on gym days.
    - During the home trip (no running), rope is the only training. Start at a
      few minutes and build slowly. Sessions on most days are fine if the
      calves and shins stay quiet.
    - Rope minutes do not count toward weekly mileage.
    - Build rope volume gradually from a few minutes, because it loads calves
      and shins. It is covered by the same shin warning-sign rule.
    - Default is to drop it with the gym at the block start. Keeping it as an
      occasional warm-up in the block is the operator's call.
    - Plyometric work also supports running economy (Saunders et al. 2006;
      Spurrs et al. 2003).

## Operator inputs (answered 2026-12-10)

- **Shins:** they feel great after the race, with no shin-splint symptoms.
  Base I starts on the normal ramp, not a return-from-injury protocol. The
  warning-sign rule below still applies.
- **Other 2027 travel:** none planned except a Chicago trip to spectate the
  Chicago Marathon. The race is in October, usually the second Sunday;
  confirm the 2027 date when it is published. On the placeholder calendar
  that weekend falls around block week 10. Claude's call: treat it as a
  travel weekend. Keep the week's volume. Move the long run off race-day
  Sunday (to Saturday morning, or to Monday after travel). Keep SOS on
  non-travel days. There is no cutback unless the trip itself forces one.

## Claude's calls (correctable)

- **Ramp rule.** Mileage goes up only when the prior week landed without shin
  warning signs. Every 4th week is a cutback. The ramp is decided week by
  week, not fixed in advance (shin history from 2026-08-12).
- **Re-entry after Portugal.** The first week back runs at about 60–70% of the
  last full pre-trip week, with no workouts. This mirrors the post-Japan
  re-entry used in weeks 16–17 of 2026.
- **Summer half selection.** It must leave at least two weeks between race day
  and 2027-08-02 (taper is in the week before; one easy week after). The
  latest workable race date is Sun 2027-07-18.
- **Half-specific work for Goal A** (operator-confirmed 2026-12-10). 1:33:56 is aggressive off base fitness
  alone. The last 6–8 weeks of Base II therefore carry one half-specific SOS
  per week:
  - Threshold reps early.
  - HMP segments building toward 7:10/mi later.
  - Paces are reset from a spring check-in (5K or 10K time trial).
  - Easy volume and the single season peak are unchanged.
  - This is still option C, not a separate half block.
- **Marathon goal time.** Set from the summer half result through
  `race_equivalency.py`, with a decision record at that point.
- **Plan files are written on a rolling basis.**
  - During base: write about 4 weeks ahead and refresh as weeks land.
  - Marathon block: write all 18 week files after the summer half.
  - The season overview is written now.
- **In-block tune-up.** An optional 10K or similar can be decided during the
  block. It is not planned now.
- **Shin warning-sign rule.** The ramp holds when there is any shin pain during
  or after a run, or tenderness the next morning. A hold means the next week
  repeats the current week's volume. Pain that changes stride, or that persists
  for more than 2 days, means stopping running and getting professional
  evaluation. Notes are logged through `--warning-signs` at import.
- **Race date stays provisional.** All dates assume Sun 2027-12-05 until a race
  is picked. Base-phase week files do not depend on it. The block start
  (18 weeks back from race day) and the latest half date (race day minus
  20 weeks) are recomputed when the race is chosen. The race must be chosen
  before the marathon block's week files are written.
- **Peak mileage.** ~50–55 mi is the expected peak. 58–60 mi is open only
  through the existing gate, as in 2026. It is not a hard cap, and it is not
  a commitment.
- **Summer half heat.** Prefer an early-morning start or a cooler course. The
  goal time comes from the heat-adjusted result, using the ingest weather
  adjustment, not the raw clock. If race-day conditions make the result
  unusable, a late-July threshold time trial replaces it as the pace anchor.
- **Half-to-block gap.** Base II reaches ~40 mi before the half's taper week.
  Any weeks between the post-race easy week and 2027-08-02 hold ~35–40 mi of
  easy running plus strides. Hansons block weeks 1–5 are easy anyway.

## Repo changes the build needs

- **New plan folder** for the season, e.g. `plans/2027-marathon/`, with a
  season overview, week files and its own `BLOCK_OVERVIEW.md`. The 2026
  half-marathon folder stays as history.
- **Multi-season script support.** `scripts/weekly_plan.py` hard-codes
  `plans/2026-half-marathon` (`WEEKS_DIR`, `PRE_BLOCK_PLAN_PATH`), and so do
  `status_digest.py`, `weekly_entries.py`, `block_overview.py`, `ingest.sh` and
  `tests/test_status_digest.py`. Week lookup must find a week file in any
  season folder, and STATUS / BLOCK_OVERVIEW must follow the active season.
  The past 2026 weeks must keep syncing unchanged.
- **Canonical context update.** Add the 2027 goal, season frame, phase dates
  and constraints, and retire the 2026 "current" lines to history.
- **Decision record** for the season plan, choosing C.
- **Logging strength and jump rope.** `docs/import_runbook.md` currently
  queries only sport codes 100–104 and 900. COROS codes 402 (strength) and
  901 (jump rope) would be missed. The import must fetch and log them as
  cross-training: shown on the day, excluded from running mileage, and never
  breaking ingest when a FIT file has no distance. Whether week-plan Run
  cells carry gym and rope prescriptions, or they go in a separate column or
  line, is left to the builder.
- **Break weeks that have jump rope.** Ingest fails loudly when an imported
  activity lands in a week with no plan (kept on purpose). Jump rope during
  the home trip would land in the weeks of 2026-12-07, 12-14, 12-21 and
  12-28.
  - Claude's call: give those four weeks minimal "break" plan files in the new
    season folder. Every day is "Off (jump rope optional)" and the mileage
    target is 0.
  - This gives the rope logs a home without weakening the loud failure. It
    is a logging shell, not a return to forward planning.
  - These files must exist before the first post-break import.

## Left to the builder

- Exact folder and file names inside the new season folder, and how the
  scripts pick the "active" season (config constant, newest folder, or a date
  lookup).
- Exact day-by-day contents of the first rolling 4 running weeks (from 2027-01-04),
  within the phase rules above.
- How the season overview renders the phase table.
