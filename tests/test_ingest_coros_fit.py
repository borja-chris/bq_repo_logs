from __future__ import annotations

import importlib.util
import sys
from datetime import date, datetime
from pathlib import Path
from types import SimpleNamespace
import unittest
from unittest.mock import patch


def load_module():
    repo_root = Path(__file__).resolve().parents[1]
    scripts_dir = repo_root / "scripts"
    if str(scripts_dir) not in sys.path:
        sys.path.insert(0, str(scripts_dir))
    module_path = scripts_dir / "ingest_coros_fit.py"
    spec = importlib.util.spec_from_file_location(
        "ingest_coros_fit_under_test",
        module_path,
    )
    if spec is None or spec.loader is None:
        raise RuntimeError("Unable to load ingest_coros_fit.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


m = load_module()


class IngestCorosFitHelpersTest(unittest.TestCase):
    def test_weekly_day_entry_round_trip_preserves_notes(self) -> None:
        entry = m.WeeklyDayEntry(
            day_date=date(2026, 6, 8),
            planned="easy 5",
            completed="5.0 mi run",
            time="41:30",
            distance="5.0 mi",
            pace="8:18/mi",
            effort="moderate",
            managed_notes_lines=[
                "  - Imported from `data/coros_exports/COROS_export_2026-06-08/run.fit`.",
                "  - FIT summary: start `2026-06-08 06:00:00-04:00`, avg HR `145`, max HR `162`, ascent `30 m`.",
            ],
            manual_notes_lines=[
                "  - Felt controlled.",
                "  - Kept the effort honest.",
            ],
            sleep="7h",
            soreness="low",
            stress="normal",
            warning_signs="none",
        )

        rendered = m.render_weekly_day_entry(entry)
        parsed = m.parse_weekly_day_entry(date(2026, 6, 8), rendered.splitlines()[1:])

        self.assertEqual(parsed.planned, entry.planned)
        self.assertEqual(parsed.completed, entry.completed)
        self.assertEqual(parsed.time, entry.time)
        self.assertEqual(parsed.distance, entry.distance)
        self.assertEqual(parsed.pace, entry.pace)
        self.assertEqual(parsed.effort, entry.effort)
        self.assertEqual(parsed.notes, "Felt controlled. Kept the effort honest.")
        self.assertEqual(
            parsed.managed_notes_lines,
            m.normalize_nested_note_lines(entry.managed_notes_lines),
        )
        self.assertEqual(
            parsed.manual_notes_lines,
            m.normalize_nested_note_lines(entry.manual_notes_lines),
        )

    def test_weather_update_from_hourly_matches_hour_and_reports_missing(self) -> None:
        activity = m.weather.Activity(
            row={
                "distance_mi": "6.0",
                "duration_s": "3600",
                "source_relpath": "data/coros_exports/example.fit",
                "avg_hr": "",
                "max_hr": "",
                "ascent_m": "",
                "start_time": "2026-06-08T06:34:12-04:00",
                "weather_temp_f": "",
                "weather_observation_time": "",
            },
            local_start=datetime.fromisoformat("2026-06-08T06:34:12-04:00"),
            local_date=date(2026, 6, 8),
            timezone_name="America/New_York",
        )

        success = m.weather.weather_update_from_hourly(
            activity,
            {
                "time": ["2026-06-08T06:00", "2026-06-08T07:00"],
                "temperature_2m": [18.0, 19.5],
            },
        )
        missing = m.weather.weather_update_from_hourly(
            activity,
            {
                "time": ["2026-06-08T07:00"],
                "temperature_2m": [19.5],
            },
        )

        self.assertEqual(success["weather_temp_c"], "18.0")
        self.assertEqual(success["weather_temp_f"], "64.4")
        self.assertEqual(success["weather_source"], "open-meteo")
        self.assertEqual(success["weather_observation_time"], "2026-06-08T06:00")
        self.assertEqual(success["weather_fetch_error"], "")
        self.assertIn("missing hourly point", missing["weather_fetch_error"])

    def test_weather_update_from_hourly_populates_heat_fields(self) -> None:
        activity = m.weather.Activity(
            row={
                "start_lat": "40.81",
                "start_lon": "-73.95",
                "distance_mi": "5.76",
                "duration_s": "3226",
            },
            local_start=datetime(2026, 7, 14, 8, 0),
            local_date=date(2026, 7, 14),
            timezone_name="America/New_York",
        )
        hourly = {
            "time": ["2026-07-14T08:00"],
            "temperature_2m": [33.3],
            "dew_point_2m": [21.7],
            "apparent_temperature": [39.0],
        }
        update = m.weather.weather_update_from_hourly(activity, hourly)
        self.assertEqual(update["weather_temp_f"], "91.9")
        self.assertEqual(update["weather_dew_point_f"], "71.1")
        self.assertEqual(update["weather_apparent_temp_f"], "102.2")
        # 92 + 71 = 163 -> heavy -> 7%
        self.assertEqual(update["heat_load_sum"], "163")
        self.assertEqual(update["heat_pace_adjust_pct"], "7.0")

    def test_heat_note_renders_above_threshold(self) -> None:
        activity = m.weather.Activity(
            row={
                "distance_mi": "5.76",
                "duration_s": "3226",  # 560 s/mi = 9:20/mi
                "weather_temp_f": "91.9",
                "weather_dew_point_f": "71.1",
                "heat_load_sum": "163",
                "heat_pace_adjust_pct": "7.0",
            },
            local_start=datetime(2026, 7, 14, 8, 0),
            local_date=date(2026, 7, 14),
            timezone_name="America/New_York",
        )
        note = activity.heat_note
        self.assertIn("163", note)
        self.assertIn("heavy", note)
        self.assertIn("8:43/mi", note)
        self.assertIn("9:20/mi", note)

    def test_heat_note_displayed_sum_is_internally_consistent(self) -> None:
        # temp 92.5 + dew 67.4 = 159.9 -> stored load_sum rounds to 160, but the
        # rounded components (92, 67) sum to 159. The printed line must show the
        # component sum so it always adds up; pct comes from the fraction for 160.
        activity = m.weather.Activity(
            row={
                "distance_mi": "5.0",
                "duration_s": "3000",
                "weather_temp_f": "92.5",
                "weather_dew_point_f": "67.4",
                "heat_load_sum": "160",
                "heat_pace_adjust_pct": "5.2",
            },
            local_start=datetime(2026, 7, 14, 8, 0),
            local_date=date(2026, 7, 14),
            timezone_name="America/New_York",
        )
        note = activity.heat_note
        self.assertIn("92°F + 67°F dew = 159", note)
        self.assertNotIn("= 160", note)
        self.assertIn("~+5.2%", note)

    def test_heat_note_empty_below_threshold_or_missing(self) -> None:
        low = m.weather.Activity(
            row={"distance_mi": "5.0", "duration_s": "3000", "heat_load_sum": "90"},
            local_start=datetime(2026, 5, 1, 8, 0),
            local_date=date(2026, 5, 1),
            timezone_name="America/New_York",
        )
        self.assertEqual(low.heat_note, "")
        absent = m.weather.Activity(
            row={"distance_mi": "5.0", "duration_s": "3000"},
            local_start=datetime(2026, 5, 1, 8, 0),
            local_date=date(2026, 5, 1),
            timezone_name="America/New_York",
        )
        self.assertEqual(absent.heat_note, "")

    def test_build_managed_notes_includes_heat_note(self) -> None:
        # Managed Notes are now a single compact line per import; heat detail
        # (when present) is folded into that line instead of a separate
        # "Weather at start" / "Heat:" pair.
        activity = m.weather.Activity(
            row={
                "source_relpath": "data/x.fit",
                "distance_mi": "5.76",
                "duration_s": "3226",
                "sport": "running",
                "start_time": "2026-07-14T08:00:00-04:00",
                "avg_hr": "150",
                "max_hr": "165",
                "ascent_m": "40",
                "weather_temp_f": "91.9",
                "weather_dew_point_f": "71.1",
                "weather_observation_time": "2026-07-14T08:00",
                "weather_source": "open-meteo",
                "heat_load_sum": "163",
                "heat_pace_adjust_pct": "7.0",
            },
            local_start=datetime(2026, 7, 14, 8, 0),
            local_date=date(2026, 7, 14),
            timezone_name="America/New_York",
        )
        lines = m.build_managed_notes_lines(activity)
        self.assertEqual(len(lines), 1)
        self.assertIn("163", lines[0])
        self.assertIn("heavy", lines[0])
        self.assertIn("Heat-neutral equivalent", lines[0])

    def test_sync_records_seeds_entries_merges_legacy_and_upserts_activity(self) -> None:
        week_start = date(2026, 6, 8)
        today = date(2026, 6, 10)
        week_plan = m.WeekPlan(
            source_relpath="plans/2026-half-marathon/week_2026-06-08.md",
            week_start=week_start,
            target_mileage="40-45",
            primary_purpose="threshold",
            day_plans=[
                m.DayPlan("Mon", "Off", "Recovery", "", week_start),
                m.DayPlan("Tue", "Easy 5", "Aerobic", "", week_start.replace(day=9)),
                m.DayPlan("Wed", "Workout", "Threshold", "", week_start.replace(day=10)),
            ],
        )
        existing_entry = m.WeeklyDayEntry(
            day_date=week_start,
            planned="",
            completed="",
            managed_notes_lines=["  - "],
            manual_notes_lines=["  - "],
        )
        legacy_entry = m.WeeklyDayEntry(
            day_date=week_start,
            planned="Off",
            completed="rest day",
            effort="rest",
            manual_notes_lines=["  - Legacy note."],
        )
        activity = m.weather.Activity(
            row={
                "distance_mi": "5.0",
                "duration_s": "1800",
                "sport": "running",
                "source_relpath": "data/coros_exports/COROS_export_2026-06-08/example.fit",
                "start_time": "2026-06-09T06:00:00-04:00",
                "avg_hr": "143",
                "max_hr": "158",
                "ascent_m": "18",
                "weather_temp_f": "63.0",
                "weather_observation_time": "2026-06-09T06:00",
                "weather_source": "open-meteo",
            },
            local_start=datetime.fromisoformat("2026-06-09T06:00:00-04:00"),
            local_date=week_start.replace(day=9),
            timezone_name="America/New_York",
        )

        weekly_path = Path("/tmp/week_2026-06-08.md")
        readme_calls: list[tuple] = []
        weekly_calls: list[tuple] = []
        with patch.object(m, "load_week_plan", return_value=week_plan), patch.object(
            m, "parse_weekly_day_entries", return_value={week_start: existing_entry}
        ), patch.object(
            m,
            "parse_legacy_daily_log_entry",
            side_effect=lambda day: legacy_entry if day == week_start else None,
        ), patch.object(
            m.weather, "load_processed_activities_for_week", return_value=[activity]
        ), patch.object(
            m, "upsert_weekly_log", side_effect=lambda *args: weekly_calls.append(args) or weekly_path
        ), patch.object(
            m, "update_readme", side_effect=lambda *args: readme_calls.append(args)
        ):
            result = m.sync_records(today, update_logs=True, update_readme_flag=True)

        self.assertEqual(result["weekly_paths"], [weekly_path])
        self.assertEqual(
            result["synced_entry_dates"],
            [week_start.replace(day=9), week_start.replace(day=10)],
        )
        self.assertEqual(result["uncovered_activity_dates"], [])
        self.assertEqual(result["status"], "Tuesday run logged")
        self.assertAlmostEqual(result["total_miles"], 5.0)
        synced_entries = weekly_calls[0][4]
        self.assertEqual(synced_entries[week_start].completed, "rest day")
        self.assertEqual(synced_entries[week_start.replace(day=9)].completed, "5.0 mi run")
        self.assertEqual(synced_entries[week_start.replace(day=9)].effort, "imported")
        self.assertEqual(synced_entries[week_start.replace(day=10)].planned, "Workout")
        self.assertEqual(len(weekly_calls), 1)
        self.assertEqual(len(readme_calls), 1)

    def test_sync_records_skips_clock_week_without_plan(self) -> None:
        # Post-block: the clock week has no plan file. Ingest must not exit; it
        # skips the clock-week sync (and README refresh) but still syncs past weeks.
        today = date(2030, 1, 9)
        past_week = date(2029, 12, 31)
        past_plan = m.WeekPlan(
            source_relpath="plans/x.md",
            week_start=past_week,
            target_mileage="0",
            primary_purpose="recovery",
            day_plans=[],
        )
        synced: list[date] = []

        def fake_sync_week(week_start, *args, **kwargs):
            synced.append(week_start)
            return {
                "week_plan": past_plan,
                "weekly_path": None,
                "synced_entry_dates": [],
                "total_miles": 0.0,
                "status": "",
            }

        with patch.object(m, "has_week_plan", side_effect=lambda w: w == past_week), patch.object(
            m, "past_weeks_with_plan_and_log", return_value={past_week}
        ), patch.object(m, "sync_week", side_effect=fake_sync_week):
            result = m.sync_records(today, update_logs=True, update_readme_flag=True)

        self.assertEqual(synced, [past_week])
        self.assertIsNone(result["week_plan"])
        self.assertEqual(result["uncovered_activity_dates"], [])

    def test_has_week_plan_false_for_unplanned_week(self) -> None:
        self.assertFalse(m.has_week_plan(date(2030, 1, 7)))
        self.assertTrue(m.has_week_plan(date(2026, 11, 30)))

    def test_sync_records_aggregates_multiple_same_day_activities(self) -> None:
        week_start = date(2026, 6, 29)
        today = date(2026, 7, 1)
        monday = week_start
        week_plan = m.WeekPlan(
            source_relpath="plans/2026-half-marathon/01_pre_block_ramp.md",
            week_start=week_start,
            target_mileage="32-35",
            primary_purpose="base",
            day_plans=[
                m.DayPlan("Monday", "Off", "Recovery", "", monday),
            ],
        )
        first_run = m.weather.Activity(
            row={
                "distance_mi": "3.39",
                "duration_s": "2059",
                "sport": "running",
                "source_relpath": "data/coros_exports/COROS_export_2026-07-01/first.fit",
                "start_time": "2026-06-29T19:18:33-04:00",
                "avg_hr": "147",
                "max_hr": "165",
                "ascent_m": "11",
                "weather_temp_f": "82.6",
                "weather_observation_time": "2026-06-29T19:00",
                "weather_source": "open-meteo",
            },
            local_start=datetime.fromisoformat("2026-06-29T19:18:33-04:00"),
            local_date=monday,
            timezone_name="America/New_York",
        )
        second_run = m.weather.Activity(
            row={
                "distance_mi": "0.81",
                "duration_s": "597",
                "sport": "running",
                "source_relpath": "data/coros_exports/COROS_export_2026-07-01/second.fit",
                "start_time": "2026-06-29T20:11:22-04:00",
                "avg_hr": "138",
                "max_hr": "147",
                "ascent_m": "5",
                "weather_temp_f": "81.0",
                "weather_observation_time": "2026-06-29T20:00",
                "weather_source": "open-meteo",
            },
            local_start=datetime.fromisoformat("2026-06-29T20:11:22-04:00"),
            local_date=monday,
            timezone_name="America/New_York",
        )

        weekly_path = Path("/tmp/week_2026-06-29.md")
        weekly_calls: list[tuple] = []
        with patch.object(m, "load_week_plan", return_value=week_plan), patch.object(
            m, "parse_weekly_day_entries", return_value={}
        ), patch.object(
            m, "parse_legacy_daily_log_entry", return_value=None
        ), patch.object(
            m.weather, "load_processed_activities_for_week", return_value=[first_run, second_run]
        ), patch.object(
            m, "upsert_weekly_log", side_effect=lambda *args: weekly_calls.append(args) or weekly_path
        ), patch.object(
            m, "update_readme"
        ):
            result = m.sync_records(today, update_logs=True, update_readme_flag=True)

        self.assertAlmostEqual(result["total_miles"], 4.20)
        self.assertEqual(result["status"], "Monday run logged")
        synced_entry = weekly_calls[0][4][monday]
        self.assertEqual(synced_entry.completed, "4.20 mi total (2 runs)")
        self.assertEqual(synced_entry.time, "44:16")
        self.assertEqual(synced_entry.distance, "4.20 mi")
        self.assertEqual(synced_entry.pace, "10:32/mi")
        self.assertIn("first.fit", "\n".join(synced_entry.managed_notes_lines))
        self.assertIn("second.fit", "\n".join(synced_entry.managed_notes_lines))

    def test_sync_records_files_prior_week_run_imported_later(self) -> None:
        # Sunday run imported the following week: the activity belongs to the
        # 2026-07-06 week, but the import happens on Monday 2026-07-13. The run
        # must land in its own (older) week's log while README only refreshes for
        # the current clock week.
        clock_week = date(2026, 7, 13)
        activity_week = date(2026, 7, 6)
        run_day = date(2026, 7, 12)
        today = clock_week

        clock_plan = m.WeekPlan(
            source_relpath="plans/2026-half-marathon/01_pre_block_ramp.md",
            week_start=clock_week,
            target_mileage="33-36",
            primary_purpose="base",
            day_plans=[m.DayPlan("Monday", "Off", "Recovery", "", clock_week)],
        )
        activity_plan = m.WeekPlan(
            source_relpath="plans/2026-half-marathon/01_pre_block_ramp.md",
            week_start=activity_week,
            target_mileage="29-32",
            primary_purpose="absorb",
            day_plans=[m.DayPlan("Sunday", "Long run", "Aerobic", "", run_day)],
        )

        activity = m.weather.Activity(
            row={
                "distance_mi": "8.52",
                "duration_s": "5578",
                "sport": "running",
                "source_relpath": "data/coros_exports/COROS_export_2026-07-13/run.fit",
                "start_time": "2026-07-12T09:59:38-04:00",
                "avg_hr": "143",
                "max_hr": "164",
                "ascent_m": "103",
                "weather_temp_f": "75.2",
                "weather_observation_time": "2026-07-12T09:00",
                "weather_source": "open-meteo",
            },
            local_start=datetime.fromisoformat("2026-07-12T09:59:38-04:00"),
            local_date=run_day,
            timezone_name="America/New_York",
        )

        plans = {clock_week: clock_plan, activity_week: activity_plan}
        weekly_calls: list[date] = []
        readme_calls: list[date] = []
        with patch.object(
            m, "load_week_plan", side_effect=lambda ws: plans[ws]
        ), patch.object(
            m, "parse_weekly_day_entries", side_effect=lambda ws: {}
        ), patch.object(
            m, "parse_legacy_daily_log_entry", return_value=None
        ), patch.object(
            m.weather, "load_processed_activities_for_week", return_value=[]
        ), patch.object(
            m,
            "upsert_weekly_log",
            side_effect=lambda week_plan, *rest: (
                weekly_calls.append(week_plan.week_start)
                or Path(f"/tmp/week_{week_plan.week_start.isoformat()}.md")
            ),
        ), patch.object(
            m, "update_readme", side_effect=lambda week_plan, *rest: readme_calls.append(week_plan.week_start)
        ):
            result = m.sync_records(
                today,
                update_logs=True,
                update_readme_flag=True,
                recent_activities=[activity],
            )

        # Both weeks written; README refreshed for the clock week only.
        self.assertEqual(sorted(weekly_calls), [activity_week, clock_week])
        self.assertEqual(readme_calls, [clock_week])
        # The run landed on its true date and nothing was left uncovered.
        self.assertIn(run_day, result["synced_entry_dates"])
        self.assertEqual(result["uncovered_activity_dates"], [])
        self.assertEqual(
            sorted(result["weekly_paths"]),
            [
                Path(f"/tmp/week_{activity_week.isoformat()}.md"),
                Path(f"/tmp/week_{clock_week.isoformat()}.md"),
            ],
        )

    def test_past_weeks_with_plan_and_log_lists_only_complete_past_weeks(self) -> None:
        import tempfile

        with tempfile.TemporaryDirectory() as tmp:
            plans = Path(tmp) / "plans"
            logs = Path(tmp) / "logs"
            plans.mkdir()
            logs.mkdir()
            for name in ("2026-09-28", "2026-10-05", "2026-10-12", "2026-10-19"):
                (plans / f"week_{name}.md").write_text("x")
            for name in ("2026-09-28", "2026-10-12", "2026-10-19", "2026-09-21"):
                (logs / f"week_{name}.md").write_text("x")
            weeks = m.past_weeks_with_plan_and_log(date(2026, 10, 12), plans, logs)
        self.assertEqual(weeks, {date(2026, 9, 28)})

    def test_sync_records_refreshes_older_week_with_plan_and_log(self) -> None:
        clock_week = date(2026, 10, 12)
        old_week = date(2026, 10, 5)
        plans = {
            w: m.WeekPlan(
                source_relpath="x",
                week_start=w,
                target_mileage="1",
                primary_purpose="p",
                day_plans=[m.DayPlan("Monday", "Off", "Recovery", "", w)],
            )
            for w in (clock_week, old_week)
        }
        weekly_calls: list[date] = []
        readme_calls: list[date] = []
        with patch.object(
            m, "past_weeks_with_plan_and_log", return_value={old_week}
        ), patch.object(
            m, "load_week_plan", side_effect=lambda ws: plans[ws]
        ), patch.object(
            m, "parse_weekly_day_entries", side_effect=lambda ws: {}
        ), patch.object(
            m, "parse_legacy_daily_log_entry", return_value=None
        ), patch.object(
            m.weather, "load_processed_activities_for_week", return_value=[]
        ), patch.object(
            m,
            "upsert_weekly_log",
            side_effect=lambda week_plan, *rest: (
                weekly_calls.append(week_plan.week_start)
                or Path(f"/tmp/week_{week_plan.week_start.isoformat()}.md")
            ),
        ), patch.object(
            m, "update_readme", side_effect=lambda week_plan, *rest: readme_calls.append(week_plan.week_start)
        ):
            m.sync_records(clock_week, update_logs=True, update_readme_flag=True)
        self.assertEqual(sorted(weekly_calls), [old_week, clock_week])
        self.assertEqual(readme_calls, [clock_week])

    def test_main_aborts_when_parser_dependencies_are_missing(self) -> None:
        captured: list[list[Path]] = []
        fake_args = SimpleNamespace(
            date="2026-06-08",
            no_readme=False,
            no_logs=False,
            sync_only=False,
            no_weather=False,
            weather_timeout=10.0,
            require_weather=False,
            manual_note=[],
            sleep=[],
            soreness=[],
            stress=[],
            warning_signs=[],
        )
        with patch.object(m, "parse_args", return_value=fake_args), patch.object(
            m.batch,
            "find_loose_fit_files",
            return_value=[Path("run.fit")],
        ), patch.object(m.batch, "fit_parser_available", return_value=False), patch.object(
            m.batch,
            "print_fit_parser_preflight_failure",
            side_effect=lambda files: captured.append(files),
        ), patch.object(m, "sync_records") as sync_records:
            exit_code = m.main()

        self.assertEqual(exit_code, 3)
        self.assertEqual(captured, [[Path("run.fit")]])
        sync_records.assert_not_called()


class PlannedLineRefreshTest(unittest.TestCase):
    WEEK_START = date(2026, 9, 28)

    def _run_sync(self, plan_rows, entries, activities=None, today=date(2026, 10, 3)):
        week_plan = m.WeekPlan(
            source_relpath="plans/2026-half-marathon/weeks/week_2026-09-28.md",
            week_start=self.WEEK_START,
            target_mileage="30",
            primary_purpose="base",
            day_plans=[
                m.DayPlan("Day", planned, "p", "", day) for day, planned in plan_rows
            ],
        )
        weekly_calls: list[tuple] = []
        with patch.object(m, "load_week_plan", return_value=week_plan), patch.object(
            m, "parse_weekly_day_entries", return_value=entries
        ), patch.object(
            m, "parse_legacy_daily_log_entry", return_value=None
        ), patch.object(
            m.weather, "load_processed_activities_for_week", return_value=activities or []
        ), patch.object(
            m,
            "upsert_weekly_log",
            side_effect=lambda *args: weekly_calls.append(args) or Path("/tmp/x.md"),
        ), patch.object(m, "update_readme"):
            m.sync_records(today, update_logs=True, update_readme_flag=False)
        return weekly_calls[0][4]

    def _entry(self, day, planned, completed="", effort=""):
        return m.WeeklyDayEntry(
            day_date=day,
            planned=planned,
            completed=completed,
            effort=effort,
            managed_notes_lines=["  - "],
            manual_notes_lines=["  - "],
        )

    def test_planned_updated_to_off(self) -> None:
        d = date(2026, 10, 2)
        out = self._run_sync([(d, "Off")], {d: self._entry(d, "3 mi easy")})
        self.assertEqual(out[d].planned, "Off")

    def test_off_becomes_run_clears_auto_completed(self) -> None:
        d = date(2026, 9, 30)
        out = self._run_sync(
            [(d, "4 mi easy @ 10:30-11:30/mi")],
            {d: self._entry(d, "Off", completed="off", effort="off")},
        )
        self.assertEqual(out[d].planned, "4 mi easy @ 10:30-11:30/mi")
        self.assertEqual(out[d].completed, "")
        self.assertEqual(out[d].effort, "")

    def test_distance_edit_updates(self) -> None:
        d = date(2026, 9, 29)
        out = self._run_sync([(d, "5 mi easy")], {d: self._entry(d, "3 mi easy")})
        self.assertEqual(out[d].planned, "5 mi easy")

    def test_activity_day_planned_updates_completed_untouched(self) -> None:
        d = date(2026, 9, 29)
        activity = m.weather.Activity(
            row={
                "distance_mi": "5.0",
                "duration_s": "1800",
                "sport": "running",
                "source_relpath": "data/coros_exports/x/example.fit",
                "start_time": "2026-09-29T06:00:00-04:00",
                "avg_hr": "143",
                "max_hr": "158",
            },
            local_start=datetime.fromisoformat("2026-09-29T06:00:00-04:00"),
            local_date=d,
            timezone_name="America/New_York",
        )
        # completed "off" with a real activity must not be cleared by the reset
        entry = self._entry(d, "3 mi easy", completed="off", effort="off")
        out = self._run_sync([(d, "5 mi easy")], {d: entry}, activities=[activity])
        self.assertEqual(out[d].planned, "5 mi easy")
        self.assertEqual(out[d].completed, "5.0 mi run")

    def test_activity_day_with_real_completed_untouched(self) -> None:
        d = date(2026, 9, 29)
        entry = self._entry(d, "3 mi easy", completed="5.0 mi run", effort="easy")
        out = self._run_sync([(d, "5 mi easy")], {d: entry})
        self.assertEqual(out[d].completed, "5.0 mi run")
        self.assertEqual(out[d].effort, "easy")

    def test_second_sync_is_noop(self) -> None:
        d = date(2026, 9, 30)
        rows = [(d, "4 mi easy")]
        entries = {d: self._entry(d, "Off", completed="off", effort="off")}
        self._run_sync(rows, entries)
        snapshot = m.render_weekly_day_entry(entries[d])
        self._run_sync(rows, entries)
        self.assertEqual(m.render_weekly_day_entry(entries[d]), snapshot)


class IngestCorosFitSectionHelpersTest(unittest.TestCase):
    def test_ensure_markers_replaces_existing_section(self) -> None:
        text = (
            "preamble\n"
            "<!-- current-week:start -->\n"
            "old body\n"
            "<!-- current-week:end -->\n"
            "trailer\n"
        )
        updated = m.ensure_markers(
            text,
            m.README_START,
            m.README_END,
            "Current Week",
            "new body",
        )

        self.assertIn("<!-- current-week:start -->\nnew body\n<!-- current-week:end -->", updated)
        self.assertNotIn("old body", updated)

    def test_replace_heading_section_inserts_when_missing(self) -> None:
        text = "intro\n"
        updated = m.replace_heading_section(text, m.DAILY_ENTRIES_HEADING, "## Daily Entries\n\nbody")

        self.assertIn("## Daily Entries\n\nbody", updated)


class SummarizeCorosFitSlimRowTest(unittest.TestCase):
    def test_slim_row_drops_redundant_fields_and_empty_errors(self) -> None:
        import summarize_coros_fit as s
        full = {f: "" for f in s.FIELDS}
        full.update({
            "activity_id": "123", "source_file": "123.fit", "source_sha256": "abc",
            "start_time": "2026-07-20T17:25:54-04:00", "start_time_raw": "x",
            "start_time_utc": "x", "start_time_resolution": "x",
            "start_timezone": "America/New_York", "import_batch": "tmpdir",
            "source_relpath": "/tmp/tmpdir/123.fit", "sub_sport": "",
            "weather_temp_c": "19.9", "weather_temp_f": "67.8",
            "weather_dew_point_c": "-4.4", "weather_dew_point_f": "24.1",
            "weather_apparent_temp_c": "16.4", "weather_apparent_temp_f": "61.5",
            "heat_load_sum": "92", "heat_pace_adjust_pct": "0.0",
            "parse_error": "", "weather_fetch_error": "boom",
        })
        slim = s.slim_row(full)
        for dropped in ("start_time_raw", "start_time_utc", "start_time_resolution",
                        "import_batch", "source_relpath", "sub_sport",
                        "weather_temp_c", "weather_dew_point_c",
                        "weather_apparent_temp_c"):
            assert dropped not in slim
        assert "parse_error" not in slim          # empty error omitted
        assert slim["weather_fetch_error"] == "boom"  # non-empty error kept
        assert slim["start_time"] == "2026-07-20T17:25:54-04:00"
        assert slim["weather_temp_f"] == "67.8"
        assert slim["heat_load_sum"] == "92"


class PlanCheckLinesTest(unittest.TestCase):
    def _plan(self, rows):
        days = [
            m.DayPlan(day_name=n, planned=pl, purpose="", notes="", day_date=d)
            for n, pl, d in rows
        ]
        return SimpleNamespace(day_plans=days)

    def _acts(self, d, *miles):
        return {d: [SimpleNamespace(distance_mi=x) for x in miles]}

    def test_planned_off_flagged(self) -> None:
        d = date(2026, 10, 10)
        lines = m.plan_check_lines(self._plan([("Saturday", "Off", d)]), self._acts(d, 5.75))
        self.assertEqual(len(lines), 1)
        self.assertIn("FLAG: planned Off", lines[0])
        self.assertIn("5.75 mi", lines[0])
        self.assertIn("2026-10-10 (Saturday)", lines[0])

    def test_planned_rest_flagged(self) -> None:
        d = date(2026, 10, 9)
        lines = m.plan_check_lines(self._plan([("Friday", "rest", d)]), self._acts(d, 3.0))
        self.assertIn("FLAG: planned Rest", lines[0])

    def test_distance_ok_and_flags(self) -> None:
        d = date(2026, 10, 8)
        plan = self._plan([("Thursday", "8 mi total with strides", d)])
        self.assertIn("[ok]", m.plan_check_lines(plan, self._acts(d, 8.65))[0])
        plan = self._plan([("Thursday", "3 mi easy", d)])
        self.assertIn("FLAG: distance +2.75 mi", m.plan_check_lines(plan, self._acts(d, 5.75))[0])
        self.assertIn("FLAG: distance -1.50 mi", m.plan_check_lines(plan, self._acts(d, 1.5))[0])

    def test_sums_multiple_activities(self) -> None:
        d = date(2026, 10, 8)
        plan = self._plan([("Thursday", "6 mi easy", d)])
        line = m.plan_check_lines(plan, self._acts(d, 3.0, 3.25))[0]
        self.assertIn("actual 6.25 mi", line)
        self.assertIn("[ok]", line)

    def test_provisional_distance_is_not_flagged(self) -> None:
        d = date(2026, 10, 17)
        plan = self._plan([("Saturday", "7 mi easy @ 10:30-11:30/mi (provisional)", d)])
        line = m.plan_check_lines(plan, self._acts(d, 4.42))[0]
        self.assertIn("[provisional distance -2.58 mi]", line)
        self.assertNotIn("FLAG", line)

    def test_no_plan_row(self) -> None:
        d = date(2026, 10, 8)
        line = m.plan_check_lines(self._plan([]), self._acts(d, 4.0))[0]
        self.assertIn("FLAG: no plan row", line)

    def test_no_number(self) -> None:
        d = date(2026, 10, 8)
        line = m.plan_check_lines(self._plan([("Thursday", "Strength", d)]), self._acts(d, 4.0))[0]
        self.assertIn("[no planned distance]", line)
        self.assertNotIn("FLAG", line)

    def test_dates_without_activities_skipped(self) -> None:
        d = date(2026, 10, 8)
        plan = self._plan([("Thursday", "Off", d)])
        self.assertEqual(m.plan_check_lines(plan, {}), [])
        self.assertEqual(m.plan_check_lines(plan, {d: []}), [])

    def test_long_planned_truncated(self) -> None:
        d = date(2026, 10, 8)
        plan = self._plan([("Thursday", "9 mi total with " + "x" * 100, d)])
        line = m.plan_check_lines(plan, self._acts(d, 9.6))[0]
        self.assertNotIn("x" * 70, line)


if __name__ == "__main__":
    unittest.main()
