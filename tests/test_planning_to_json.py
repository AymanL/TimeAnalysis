import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "planning_to_json.py"

PLANNING = """# Lundi 27

8:30! → Scroll → 8:50 → Hunter x Hunter → 9:30 → Taff → 12:00 → Asr → Courses → 12:30 → Dîner → 13:00 → 00:15!
"""


def run(tmp, *extra):
    planning = Path(tmp) / "Planning.md"
    planning.write_text(PLANNING, encoding="utf-8")
    out = Path(tmp) / "days"
    result = subprocess.run([sys.executable, str(SCRIPT), str(planning), "--out-dir", str(out), *extra],
                            capture_output=True, text=True)
    return result, out


def names(out):
    day = json.loads((out / "2026-07-27.json").read_text(encoding="utf-8"))
    return [a["activity"] for a in day["activities"]]


class ActivityMapTests(unittest.TestCase):
    def test_without_a_map_names_stay_as_logged(self):
        with tempfile.TemporaryDirectory() as tmp:
            result, out = run(tmp, "--map", str(Path(tmp) / "missing.json"))
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(names(out), ["Scroll", "Hunter x Hunter", "Taff", "Asr / Courses", "Dîner"])

    def test_the_map_renames_exact_names_including_joined_ones(self):
        with tempfile.TemporaryDirectory() as tmp:
            amap = Path(tmp) / "map.json"
            amap.write_text(json.dumps({"Hunter x Hunter": "HxH", "Asr / Courses": "Courses", "Dîner": "Repas", "Scr": "X"}),
                            encoding="utf-8")
            result, out = run(tmp, "--map", str(amap))
            self.assertEqual(result.returncode, 0, result.stderr)
            # Exact names only: "Scr" does not touch "Scroll".
            self.assertEqual(names(out), ["Scroll", "HxH", "Taff", "Courses", "Repas"])
            self.assertIn("Hunter x Hunter → HxH", result.stderr)

    def test_dry_run_reports_renames_and_writes_nothing(self):
        with tempfile.TemporaryDirectory() as tmp:
            amap = Path(tmp) / "map.json"
            amap.write_text(json.dumps({"Dîner": "Repas"}), encoding="utf-8")
            result, out = run(tmp, "--map", str(amap), "--dry-run")
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertFalse(out.exists())
            self.assertIn("Dîner → Repas", result.stderr)

    def test_a_name_mapped_to_null_is_dropped_from_the_day(self):
        with tempfile.TemporaryDirectory() as tmp:
            amap = Path(tmp) / "map.json"
            amap.write_text(json.dumps({"Taff": None}), encoding="utf-8")
            result, out = run(tmp, "--map", str(amap))
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(names(out), ["Scroll", "Hunter x Hunter", "Asr / Courses", "Dîner"])
            self.assertIn("Taff → (removed)", result.stderr)

    def test_a_map_that_is_not_names_to_names_is_refused(self):
        with tempfile.TemporaryDirectory() as tmp:
            amap = Path(tmp) / "map.json"
            amap.write_text(json.dumps({"Dîner": ["Repas"]}), encoding="utf-8")
            result, out = run(tmp, "--map", str(amap))
            self.assertNotEqual(result.returncode, 0)
            self.assertFalse(out.exists())


if __name__ == "__main__":
    unittest.main()
