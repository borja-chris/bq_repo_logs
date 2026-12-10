# 2027 Marathon Season Build Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Make the repo run a second season (`plans/2027-marathon/`) next to the finished 2026 block, log gym and jump-rope sessions as cross-training, and write the break weeks plus the first four running weeks.

**Architecture:**
- A new `scripts/seasons.py` registry replaces every hard-coded `plans/2026-half-marathon` path.
- Week lookup, past-week sync, BLOCK_OVERVIEW, STATUS block position and the README pace reference each resolve the season for the week in hand.
- Cross-training is an activity-classification concern inside ingest: zero/absent distance, kept out of mileage and pace, labelled by sport.
- Season content is markdown that Claude authors from the values pinned in Task 4.

**Tech Stack:** Python 3.12 (`.venv/bin/python`), pytest, markdown plan/log files, `bash scripts/ingest.sh`.

**Spec:** `docs/superpowers/specs/2026-12-10-2027-marathon-season-design.md` (approved 2026-12-10)

## Global Constraints

- Past 2026 weeks must keep syncing unchanged: after Tasks 1–3, `bash scripts/ingest.sh --sync-only` produces **no diff** in `logs/weekly/week_2026-0*.md`, `logs/weekly/week_2026-1[01]-*.md`, or `plans/2026-half-marathon/BLOCK_OVERVIEW.md`.
- Ingest still fails loudly when an imported activity lands in a week with no plan (do not weaken `load_week_plan`'s `SystemExit`).
- Strength = COROS sportType 402, jump rope = 901; both are cross-training, excluded from running mileage.
- Marathon date `2027-12-05` is provisional; block start `2027-08-02`; 18-week block.
- Never `git add -A` / `git add .`; stage explicit paths. Sub-agents never commit; the Tech Lead commits after each task's gate and pushes to `main`.
- Regeneration only via `bash scripts/ingest.sh --sync-only`.
- Full verification: `.venv/bin/python -m pytest tests/ -q && .venv/bin/python scripts/check_markdown_links.py && .venv/bin/python scripts/status_digest.py`.

## Review Focus

1. **2026 history drift.** A refactor that changes a 2026 week's log or overview by even one byte is a data-safety failure. Expect zero diff (Task 1 Step 6, Task 2 Step 6).
2. **Distance-less FIT.** A jump-rope or strength FIT with no `total_distance` must ingest without exceptions. It shows as 0 mi on its day (Task 3).
3. **Run + rope on one day.** Day mileage = the run only. Pace = run duration / run distance; the rope minutes must not slow the shown pace (Task 3).
4. **Week outside every season.** For an unknown week, `has_week_plan` returns False and `season_for_week` never crashes (Task 1).
5. **Break-week rendering.** All-"Off" weeks render README/STATUS without error. `test_plan_paces` accepts an `Off …` cell but still flags a running cell that has no `/mi` (Task 4).

---

### Task 1: Season registry and multi-season week lookup

**Files:**
- Create: `scripts/seasons.py`
- Modify: `scripts/weekly_plan.py:9-11,68-107`, `scripts/ingest_coros_fit.py:403-419` (`past_weeks_with_plan_and_log`)
- Test: `tests/test_seasons.py` (new); update `tests/test_block_overview.py`, `tests/test_plan_paces.py` and any test that monkeypatches `weekly_plan.WEEKS_DIR` so they patch the registry instead. No test may be deleted.

**Interfaces:**
- Produces, in `scripts/seasons.py`:
  - `@dataclass(frozen=True) class Season`. Fields:
    - `slug: str`, `label: str`, `plan_dir: Path`
    - `first_week: date`, `block_start: date`, `race_day: date`
    - `block_weeks: int`, `race_provisional: bool`
    - `pre_block_label: str`, `pre_block_path: Path | None`
  - Properties: `weeks_dir -> Path` (`plan_dir / "weeks"`) and `framework_path -> Path` (`plan_dir / "03_framework.md"`).
  - `SEASONS: tuple[Season, ...]`, ordered oldest → newest, with exactly these values:
    - `Season("2026-half-marathon", "2026 half-marathon block", REPO_ROOT/"plans"/"2026-half-marathon", date.min, date(2026,8,3), date(2026,12,6), 18, False, "pre-block ramp", REPO_ROOT/"plans"/"2026-half-marathon"/"01_pre_block_ramp.md")`
    - `Season("2027-marathon", "2027 marathon season", REPO_ROOT/"plans"/"2027-marathon", date(2026,12,7), date(2027,8,2), date(2027,12,5), 18, True, "base phase", None)`
  - `season_for_week(week_start: date) -> Season`: the newest season whose `first_week <= week_start`.
  - `all_week_files() -> list[Path]`: `week_*.md` across every season's `weeks_dir` that exists, sorted by filename.
- Changes in `weekly_plan.py`:
  - `parse_week_file(target_week)` looks in `season_for_week(target_week).weeks_dir`.
  - `parse_pre_block_week` uses that season's `pre_block_path` and returns None when it is None.
  - `source_relpath` is built from the season's `plan_dir` relative to `REPO_ROOT`.
  - Keep `PLAN_DIR`/`WEEKS_DIR` as names bound to the 2026 season, for back-compat only. No production code may read them after this task.
- Change in `past_weeks_with_plan_and_log`: iterate `all_week_files()` instead of `plans_dir.glob`.

- [ ] **Step 1: Write failing tests** in `tests/test_seasons.py`:
  - `test_season_for_week_boundaries`: `season_for_week(date(2026,11,30)).slug == "2026-half-marathon"`, `season_for_week(date(2026,12,7)).slug == "2027-marathon"`, and `season_for_week(date(2020,1,6)).slug == "2026-half-marathon"`.
  - `test_parse_week_file_finds_second_season`, using `tmp_path` and a monkeypatched `SEASONS`: a week file under the second season's `weeks/` parses, with `source_relpath` ending `weeks/week_2026-12-07.md`.
  - `test_has_week_plan_false_outside_any_file`: with no file present, `has_week_plan(date(2027,6,7)) is False` and nothing raises.
  - `test_past_weeks_spans_seasons`: plan + log present for one week in each season, and `past_weeks_with_plan_and_log` returns both.
- [ ] **Step 2: Run** `.venv/bin/python -m pytest tests/test_seasons.py -q`. Expected: FAIL (`ModuleNotFoundError: seasons`).
- [ ] **Step 3: Implement** `scripts/seasons.py` and the `weekly_plan.py` / `ingest_coros_fit.py` changes per Interfaces. Repoint the existing tests' monkeypatching to the registry.
- [ ] **Step 4: Run** the full suite. Expected: all pass.
- [ ] **Step 5: Run** `bash scripts/ingest.sh --sync-only`. The baseline is the committed tree, so nothing needs saving first.
- [ ] **Step 6: Check for zero drift.** Run `git status --short logs/ plans/ README.md STATUS.md`. Expected: no 2026 week log or `plans/2026-half-marathon/BLOCK_OVERVIEW.md` changes. A `STATUS.md` date-only change is acceptable. Save the output to the artifact dir.
- [ ] **Step 7: Tech Lead commits** the explicit paths: `scripts/seasons.py scripts/weekly_plan.py scripts/ingest_coros_fit.py tests/...`

### Task 2: Season-aware STATUS, BLOCK_OVERVIEW and pace reference

**Files:**
- Modify:
  - `scripts/status_digest.py:20-22,92-102`
  - `scripts/block_overview.py:15-25,160-171`
  - `scripts/weekly_entries.py:17,639-661`
  - `scripts/ingest.sh:40-46` (comment only)
- Test: `tests/test_status_digest.py`, `tests/test_block_overview.py`, `tests/test_pace_reference.py`

**Interfaces:**
- Consumes: `seasons.SEASONS`, `season_for_week`, `Season.weeks_dir`, `Season.framework_path` (Task 1).
- Produces:
  - `status_digest.block_position_lines(current_start: date) -> list[str]`, which uses `season_for_week(current_start)`.
  - `block_overview.write_overviews() -> list[Path]`, which writes `<plan_dir>/BLOCK_OVERVIEW.md` for every season whose `weeks_dir` has ≥1 week file. It raises `SystemExit("No week files found …")` only when **no** season has any.
  - `weekly_entries.update_pace_reference(week_start: date) -> None`, which reads `season_for_week(week_start).framework_path`. The caller in `ingest_coros_fit.sync_week` passes the week being synced.

- [ ] **Step 1: Write failing tests:**
  - `test_block_position_2027_base_phase`: for `current_start=date(2027,1,4)` the lines contain exactly `- 2027 marathon season: base phase (block starts 2027-08-02, race 2027-12-05, provisional)` and a grid link `plans/2027-marathon/BLOCK_OVERVIEW.md`.
  - `test_block_position_2026_unchanged`: for `date(2026,11,16)` the output equals today's literal: `- 2026 half-marathon block: week 16 of 18 (starts 2026-08-03, race 2026-12-06)`.
  - `test_overview_per_season`: with tmp week files in two seasons, `write_overviews()` returns both overview paths.
  - `test_pace_reference_uses_week_season`: the Source link points at `plans/2027-marathon/03_framework.md#pace-guide` for a 2027 week and at `plans/2026-half-marathon/03_framework.md#pace-guide` for a 2026 week.
- [ ] **Step 2: Run** those tests. Expected: FAIL.
- [ ] **Step 3: Implement** per Interfaces.
  - Delete `BLOCK_START`/`RACE_DAY`/`BLOCK_WEEKS`.
  - The `", provisional"` suffix appears only when `race_provisional` is set.
  - If a season has no `framework_path` file, `update_pace_reference` leaves the README pace block untouched rather than raising. 2027 gets its file in Task 4.
- [ ] **Step 4: Run** the full suite. Expected: all pass.
- [ ] **Step 5: Run** `bash scripts/ingest.sh --sync-only`.
- [ ] **Step 6: Check for zero drift** with the same check as Task 1 Step 6. `plans/2026-half-marathon/BLOCK_OVERVIEW.md` must be unchanged.
- [ ] **Step 7: Tech Lead commits.**

### Task 3: Cross-training ingest (strength 402, jump rope 901)

**Files:**
- Modify:
  - `scripts/ingest_coros_fit_weather.py:57-68` (`distance_mi`, `completed_label`)
  - `scripts/ingest_coros_fit.py:156-195` (`aggregate_completed_label`, `upsert_activity_entries`) and `plan_check_lines` (~line 288)
  - `docs/import_runbook.md` (query codes and the quirk section)
  - `.claude/agents/importer-sonnet.md` (nothing unless it lists sport codes)
- Test: `tests/test_ingest_coros_fit.py`

**Interfaces:**
- Produces, in `ingest_coros_fit_weather.py`:
  - `CROSS_TRAINING_LABELS: dict[str, str]`, mapping the FIT `sport`/`sub_sport` strings to labels:
    - `"training"`+`"strength_training"` → `"strength"`
    - `"jumprope"` / `"jump_rope"` → `"jump rope"`
  - `is_cross_training(row: dict) -> bool`: True when sport/sub_sport maps in `CROSS_TRAINING_LABELS`, **or** when `sport` is not running/walking/hiking/"" and `distance_mi` is empty or 0.
    - No real COROS 402/901 FIT exists yet (queried 2023-01-01 → 2026-12-10: none), so the distance fallback is the safety net.
    - Unknown sport strings must log as cross-training, not crash.
  - `Activity.completed_label` for cross-training returns `"{label} {M:SS or H:MM:SS} (cross-training)"`, e.g. `"jump rope 12:00 (cross-training)"`.
  - `Activity.distance_mi` returns `0.0` for cross-training.
- In `upsert_activity_entries`:
  - Distance and pace come from non-cross-training activities only.
  - Time stays the total of all activities.
  - A cross-training-only day gets `entry.distance = "0.00 mi"` and `entry.pace = ""`.
  - `aggregate_completed_label` says `"activities"` when the day mixes kinds.
- `plan_check_lines`: cross-training never produces a mileage over/under flag.
- Runbook query list becomes `[100, 101, 102, 103, 104, 900, 402, 901]`. Update the "Known reporting quirk" to say strength and rope are excluded from mileage, while hikes and walks are still included.

- [ ] **Step 1: Write failing tests** (fixtures are hand-built rows; no FIT needed):
  - `test_rope_row_without_distance_is_cross_training`: row `{"sport": "jumprope", "distance_mi": "", "duration_s": "720"}` → `is_cross_training` True, `distance_mi == 0.0`, `completed_label == "jump rope 12:00 (cross-training)"`.
  - `test_strength_row`: `{"sport": "training", "sub_sport": "strength_training", "distance_mi": "", "duration_s": "2700"}` → label `"strength 45:00 (cross-training)"`.
  - `test_unknown_zero_distance_sport_is_cross_training`: `{"sport": "fitness_equipment", "distance_mi": "0.00"}` → True.
  - `test_mixed_day_pace_uses_run_only`: a run of 3.00 mi in 30:00 plus rope of 10:00 → `entry.distance == "3.00 mi"`, `entry.pace == "10:00/mi"`, `entry.time == "40:00"`.
  - `test_rope_only_day`: `entry.distance == "0.00 mi"`, `entry.pace == ""`.
  - `test_plan_check_ignores_cross_training`: a rope-only day on an `Off` plan row yields no `+`/`-` mileage flag.
- [ ] **Step 2: Run** those tests. Expected: FAIL.
- [ ] **Step 3: Implement** per Interfaces, then edit the runbook.
- [ ] **Step 4: Run** the full suite plus `bash scripts/ingest.sh --sync-only`. Expected: all pass and zero 2026 drift (same check as Task 1 Step 6).
- [ ] **Step 5: Tech Lead commits.**

### Task 4: 2027 season content: folder, break weeks, first four running weeks

Authored by the Tech Lead (coaching content), not delegated. Folds in the `test_plan_paces` rule change it depends on.

**Files:**
- Create:
  - `plans/2027-marathon/README.md`: season overview, with the phase table copied from the spec's "Season shape", Goal A, gym/rope rules, the shin rule, Portugal 03-10 → 03-20 and the Chicago spectator weekend (October, date TBC).
  - `plans/2027-marathon/03_framework.md`, with a `## Pace Guide` table in the 2026 file's 3-column format (`| Run Type | Pace | Basis |`). Rows:
    - Recovery `11:00-11:45/mi`
    - Easy aerobic `10:30-11:30/mi`
    - Long run `9:30-11:00/mi`
    - Strides `6:11-6:41/mi`
    - Half-marathon pace (current) `8:10-8:20/mi`
    - Threshold `7:51-8:13/mi`
    - Basis text: 2026-12-06 chip 1:47:37 (8:13/mi) and `race_equivalency.py half 1:47:37`.
    - A one-line note that Goal A HMP 7:10/mi is a target, not a training pace yet.
  - `plans/2027-marathon/weeks/week_2026-12-07.md`, `…12-14`, `…12-21`, `…12-28` (break weeks 1–4)
  - `plans/2027-marathon/weeks/week_2027-01-04.md`, `…01-11`, `…01-18`, `…01-25` (weeks 5–8)
- Modify:
  - `tests/test_plan_paces.py`: skip a cell whose lowercased text **starts with** `"off"`, not only one that equals it.
  - `sources/00_canonical_context.md`: add the 2027 goal and season frame; move the 2026 "current" lines under a history bullet.
  - `decisions/2026-12-10_post_race_two_weeks_off.md`: change to four weeks without running (home trip 12-11 → 01-03, jump rope continues).
- Create: `decisions/2026-12-10_2027_season_plan.md` (decision-gate format: approach C, Goal A 1:33:56, gym/rope, provisional race date).

**Week-file format:** mirror `plans/2026-half-marathon/weeks/week_2026-11-30.md` exactly: `# Week N - YYYY-MM-DD`, the `Target mileage` and `Primary purpose` bullets, then the 4-column table. N counts from the season start (break weeks 1–4, running weeks 5–8).

**Break weeks 1–4:**
- Target `0 (no running)`.
- Purpose:
  - Week 1: `post-race break; no running`
  - Weeks 2–4: `home trip break; no running, jump rope only`
- Every day: Run `Off`, Purpose `Break`, Notes `Jump rope optional: start at a few minutes, build slowly; stop if calves/shins complain.` (Week 1's Mon–Thu are already past; keep them Off.)

**Running weeks.** Running days are Tue/Wed/Thu/Sat/Sun. Mon is `Off + gym A (lower body + core) + jump rope N min warm-up`. Fri is `Off`. Thu carries `+ gym B after` in the Run cell. Every running cell carries a `/mi` pace.

| Week | Target | Tue | Wed | Thu (+gym B) | Sat | Sun | Rope |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 5 · 2027-01-04 | about 14 | 2 mi easy | 3 mi easy | 2 mi easy | 3 mi easy | 4 mi long @ 10:30-11:30/mi | 3 min |
| 6 · 2027-01-11 | about 17 | 3 mi easy | 3 mi easy + 4 x 20 s strides @ 6:11-6:41/mi | 3 mi easy | 3 mi easy | 5 mi long | 5 min |
| 7 · 2027-01-18 | about 20 | 4 mi easy + 4 x 20 s strides | 3 mi easy | 4 mi easy | 3 mi easy | 6 mi long | 6-8 min |
| 8 · 2027-01-25 | about 15 (cutback) | 3 mi easy | 3 mi easy + 4 x 20 s strides | 3 mi easy | 2 mi easy | 4 mi long | 5 min |

- "easy" = `@ 10:30-11:30/mi`. "long" = `@ 9:30-11:00/mi` from week 6 on; week 5's long run stays at the easy band.
- Primary purposes:
  - Week 5: `return to running after 4 weeks off; easy only, gym starts`
  - Week 6: `build; strides return`
  - Week 7: `build`
  - Week 8: `cutback`
- Every running week's Notes for Sun: `Ramp holds (repeat this week) on any shin pain during/after a run or next-morning tenderness.`

- [ ] **Step 1:** Change the `test_plan_paces` skip rule. Run it on the existing tree. Expected: PASS.
- [ ] **Step 2:** Write the two season docs and the 8 week files from the values above.
- [ ] **Step 3:** Run `.venv/bin/python -m pytest tests/test_plan_paces.py -q`. Expected: PASS. Temporarily set Tue of week 5 to `2 mi easy`; it should FAIL. Then revert (mutation evidence).
- [ ] **Step 4:** Write the canonical-context and decision edits.
- [ ] **Step 5:** Run `bash scripts/ingest.sh --sync-only`. Expected:
  - `logs/weekly/week_2026-12-07.md` is created.
  - README's current-week block shows week 1 (all Off).
  - README's Pace Reference cites `plans/2027-marathon/03_framework.md`.
  - `plans/2027-marathon/BLOCK_OVERVIEW.md` is written.
  - STATUS reads `2027 marathon season: base phase …`.
- [ ] **Step 6:** Run the full verification one-liner once. Expected: all pass, links OK.
- [ ] **Step 7: Tech Lead commits and pushes.**
