import copy
import csv
import json
from pathlib import Path
import sys
import tempfile
import unittest
from urllib.parse import parse_qs, urlsplit

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / ".agents" / "skills" / "travel-companion" / "scripts"
sys.path.insert(0, str(SCRIPTS))

from sync_trip_outputs import build, projections


class SyncTripOutputsTest(unittest.TestCase):
    def setUp(self):
        self.trip = json.loads((ROOT / "examples" / "city-weekend.json").read_text(encoding="utf-8"))

    def test_versioned_bundle_updates_only_changed_day(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source, dest = root / "trip.json", root / "out"
            source.write_text(json.dumps(self.trip), encoding="utf-8")
            first = build(source, dest)
            active = dest / "current"
            before = active.resolve()
            old_maps = json.loads((active / "maps.json").read_text(encoding="utf-8"))
            self.trip["days"][0]["stops"][1]["start"] = "16:00"
            self.trip["days"][0]["stops"][1]["note"] = "Changed performance entrance"
            self.trip["days"][0]["stops"][1]["leg"]["destination"] = "Haymarket, London"
            source.write_text(json.dumps(self.trip), encoding="utf-8")
            second = build(source, dest)
            self.assertNotEqual(before, active.resolve())
            self.assertEqual(second["day_changes"]["changed"], ["day-london"])
            self.assertEqual(second["day_changes"]["unchanged"], ["day-munich"])
            values = {e["stop_id"]: (uid, e) for uid, e in second["calendar_events"].items()}
            uid, item = values["demo-theater"]
            self.assertIn(uid, first["calendar_events"])
            self.assertEqual(item["sequence"], 1)
            self.assertEqual(values["demo-marienplatz"][1]["sequence"], 0)
            self.assertFalse(second["live_updates_performed"])
            self.assertEqual(second["outputs"]["google_my_maps"]["city_csv"], ["maps/london.csv", "maps/munich.csv"])
            with (active / "maps" / "london.csv").open(newline="", encoding="utf-8") as f:
                rows = list(csv.DictReader(f))
            self.assertEqual(rows[-1]["Address"], "Haymarket, London")
            self.assertEqual(rows[-1]["Date"], "2030-10-19")
            self.assertIn("https://www.google.com/maps/dir/", rows[-1]["Navigation"])
            self.assertEqual(second["outputs"]["google_my_maps"]["status"], "generated_local_not_imported")
            self.assertEqual(old_maps["days"][1], json.loads((active / "maps.json").read_text())["days"][1])
            self.assertIn("Changed performance entrance", (active / "handbook.html").read_text())
            self.assertIn(b"DTSTART:20301019T150000Z\r\n", (active / "calendar.ics").read_bytes())
            self.assertNotIn("Changed performance entrance", (before / "handbook.html").read_text())

    def test_legacy_optional_and_explicit_options_remain_separate(self):
        day = self.trip["days"][1]
        day["stops"][-1].update(calendar_option="A", start="14:00", end="15:00")
        alternative = copy.deepcopy(day["stops"][-1])
        alternative.update(id="other-optional", calendar_option="B", title="另一条路线" * 20)
        alternative["leg"]["destination"] = "Königsplatz, Munich"
        day["stops"].append(alternative)
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "trip.json"
            source.write_text(json.dumps(self.trip), encoding="utf-8")
            report = build(source, root / "out", handbook_url="https://handbook.example/trip")
            current = root / "out/current"
            text = (current / "calendar.ics").read_bytes()
            blocks = text.split(b"BEGIN:VEVENT")
            self.assertEqual(sum(b"TRANSP:TRANSPARENT" in block for block in blocks), 2)
            self.assertEqual(sum(b"STATUS:TENTATIVE" in block and b"TRANSP:TRANSPARENT" in block for block in blocks), 2)
            self.assertTrue(all(len(line) <= 75 for line in text.split(b"\r\n")))
            text.decode("utf-8")
            self.assertIn(b"URL:https://handbook.example/trip#day-munich", text)
            self.assertIn(b"#day-munich", (current / "maps.json").read_bytes())
            self.assertFalse(report["live_updates_performed"])
            stops = json.loads((current / "maps.json").read_text())["days"][1]["optional_stops"]
            self.assertEqual([stop["option"] for stop in stops], ["A", "B"])
            self.assertEqual(parse_qs(urlsplit(stops[-1]["directions_url"]).query)["destination"], ["Königsplatz, Munich"])

    def test_dst_gap_and_removed_event_are_reported_not_guessed(self):
        self.trip["days"][0]["date"] = "2030-03-31"
        self.trip["days"][0]["stops"][0]["start"] = "01:30"
        _, _, _, initial = projections(self.trip, None)
        self.assertIn({"stop_id": "demo-gallery", "reason": "ambiguous_or_invalid_local_time"}, initial["calendar_omissions"])
        theater_uid = next(uid for uid, e in initial["calendar_events"].items() if e["stop_id"] == "demo-theater")
        self.trip["days"][0]["stops"].pop()
        _, _, _, updated = projections(self.trip, initial)
        self.assertEqual(updated["calendar_removed_uids"], [theater_uid])
        self.assertFalse(updated["calendar_events"][theater_uid]["active"])

    def test_invalid_revision_does_not_change_current_pointer(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "trip.json"
            source.write_text(json.dumps(self.trip), encoding="utf-8")
            build(source, root / "out")
            current = root / "out/current"
            before = current.resolve()
            self.trip["days"][0]["stops"][0]["status"] = "unknown"
            source.write_text(json.dumps(self.trip), encoding="utf-8")
            with self.assertRaises(ValueError):
                build(source, root / "out")
            self.assertEqual(current.resolve(), before)


if __name__ == "__main__":
    unittest.main()
