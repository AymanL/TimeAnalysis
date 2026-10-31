import datetime as dt
import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "rescuetime.py"
PARIS = ZoneInfo("Europe/Paris")

spec = importlib.util.spec_from_file_location("rescuetime", SCRIPT)
rescuetime = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rescuetime)


def at(text):
    return dt.datetime.fromisoformat(text).replace(tzinfo=PARIS).timestamp()


def stretch(key, start, end, label=None, kind="activity"):
    return {"kind": kind, "key": key, "label": label or key, "start": at(start), "end": at(end)}


class DaysToPull(unittest.TestCase):
    def test_refetches_the_last_saved_day_up_to_yesterday(self):
        days = rescuetime.days_to_pull([dt.date(2026, 10, 1), dt.date(2026, 10, 28)], dt.date(2026, 10, 31))
        self.assertEqual(days, [dt.date(2026, 10, 28), dt.date(2026, 10, 29), dt.date(2026, 10, 30)])

    def test_first_pull_goes_back_92_days(self):
        days = rescuetime.days_to_pull([], dt.date(2026, 10, 31))
        self.assertEqual((days[0], days[-1], len(days)), (dt.date(2026, 7, 31), dt.date(2026, 10, 30), 92))

    def test_nothing_when_yesterday_was_pulled_today(self):
        self.assertEqual(rescuetime.days_to_pull([dt.date(2026, 10, 31)], dt.date(2026, 10, 31)), [])


class Sites(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)
        (self.dir / "rt").mkdir()
        rows = [
            ["2026-10-26T19:00:00", 300, 1, "x.com", "News", -2],
            ["2026-10-26T19:05:00", 240, 1, "twitch.tv", "Video", -2],
            ["2026-10-26T19:05:00", 60, 1, "x.com", "News", -2],
            ["2026-10-26T19:10:00", 300, 1, "airflow", "Video", -2],
            ["2026-10-26T09:00:00", 300, 1, "Visual Studio Code", "Code", 2],
        ]
        (self.dir / "rt" / "2026-10-26.json").write_text(json.dumps({"row_headers": [], "rows": rows}))
        week = {
            "start": at("2026-10-26T04:00:00"), "end": at("2026-11-02T04:00:00"),
            "stretches": [
                stretch("Work", "2026-10-26T09:00:00", "2026-10-26T10:00:00", label="Work from Home"),
                stretch("Divertissement", "2026-10-26T19:00:00", "2026-10-26T19:10:00"),
                stretch("Divertissement", "2026-10-26T19:10:00", "2026-10-26T19:30:00", label="Youtube"),
                stretch("Divertissement", "2026-10-26T23:00:00", "2026-10-27T07:00:00", kind="sleep"),
            ],
        }
        data = {"pulledAt": 0, "timeZone": "Europe/Paris", "report": {"now": 0, "weeks": [week]}}
        (self.dir / "dash.html").write_text(
            f'<script id="daytrace-data" type="application/json">{json.dumps(data)}</script>')

    def tearDown(self):
        self.tmp.cleanup()

    def run_sites(self, *extra):
        return subprocess.run(
            [sys.executable, str(SCRIPT), "--dir", str(self.dir / "rt"), "sites",
             "--dashboard", str(self.dir / "dash.html"), *extra],
            capture_output=True, text=True,
        )

    def test_lists_sites_per_stretch_and_the_time_off_the_macs(self):
        result = self.run_sites()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.splitlines(), [
            "Divertissement, week of 26 Oct 2026: 2 stretches, 30 min",
            "Whole week: x.com 6, airflow 5, twitch.tv 4, off the Macs 15",
            "",
            "Mon 26 19:00-19:10  10 min: x.com 6, twitch.tv 4",
            "Mon 26 19:10-19:30 (Youtube)  20 min: airflow 5, off the Macs 15",
        ])

    def test_another_activity(self):
        result = self.run_sites("--activity", "Work")
        self.assertIn("Mon 26 09:00-10:00 (Work from Home)  60 min: Visual Studio Code 5, off the Macs 55",
                      result.stdout)

    def test_a_week_the_dashboard_does_not_have(self):
        result = self.run_sites("--week", "2026-09-01")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("no week containing 2026-09-01", result.stderr)

    def test_a_slot_half_covered_counts_half(self):
        spent = rescuetime.time_on([(at("2026-10-26T19:00:00"), 300, "x.com")],
                                   at("2026-10-26T19:02:30"), at("2026-10-26T20:00:00"))
        self.assertEqual(spent["x.com"], 150)


if __name__ == "__main__":
    unittest.main()
