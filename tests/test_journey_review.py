"""Synthetic traversal of the replan release gate: select B, preserve shared anchor."""
import json
from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".agents/skills/travel-companion/scripts"))

from sync_trip_outputs import build


class JourneyReviewTest(unittest.TestCase):
    def test_pick_b_without_disturbing_shared_booking_or_second_day(self):
        trip = json.loads((ROOT / "examples/city-weekend.json").read_text(encoding="utf-8"))
        first = trip["days"][0]
        first["delivery_links"] = {"map": "https://example.test/private-map",
                                   "calendar": "https://example.test/private-calendar",
                                   "pdf": "https://example.test/private-wallet"}
        option = {"status": "candidate", "start": "09:30", "end": "10:30", "note": "Synthetic morning option"}
        first["stops"][0:0] = [
            {**option, "id": "walk-a", "title": "Outdoor walk", "calendar_option": "A",
             "leg": {"mode": "walking", "destination": "St James's Park, London"}},
            {**option, "id": "walk-b", "title": "Indoor exhibition", "calendar_option": "B",
             "leg": {"mode": "walking", "destination": "Somerset House, Strand, London"}},
        ]
        with tempfile.TemporaryDirectory() as tmp:
            src, dst = Path(tmp) / "trip.json", Path(tmp) / "package"
            def generate():
                src.write_text(json.dumps(trip), encoding="utf-8")
                return build(src, dst, handbook_url="https://example.test/private-handbook")
            initial = generate()
            current = dst / "current"
            original_html = (current / "handbook.html").read_text(encoding="utf-8")
            self.assertIn("Option A", original_html)
            self.assertIn("Option B", original_html)
            self.assertIn("What to look for", original_html)
            self.assertIn("District sketch", original_html)
            self.assertIn('href="https://example.test/private-wallet"', original_html)
            self.assertEqual((current / "calendar.ics").read_text().count("TRANSP:TRANSPARENT"), 2)
            first["stops"].pop(0)
            selected = first["stops"][0]
            selected.pop("calendar_option")
            selected.update(start="10:00", end="10:45", status="planned")
            first["route"] = "Indoor exhibition → gallery district → timed performance."
            revised = generate()
            by_stop = lambda result: {event["stop_id"]: (uid, event)
                                      for uid, event in result["calendar_events"].items()}
            before, after = by_stop(initial), by_stop(revised)
            self.assertEqual(after["demo-theater"], before["demo-theater"])
            self.assertEqual(after["walk-b"][0], before["walk-b"][0])
            self.assertEqual(after["walk-b"][1]["sequence"], 1)
            self.assertEqual(revised["calendar_removed_uids"], [before["walk-a"][0]])
            self.assertEqual(revised["day_changes"]["changed"], ["day-london"])
            self.assertEqual(revised["day_changes"]["unchanged"], ["day-munich"])
            self.assertFalse(revised["live_updates_performed"])
            self.assertIn("not_generated", revised["outputs"]["pdf_wallet"]["status"])
            self.assertNotIn("Outdoor walk", (current / "handbook.html").read_text())
            self.assertNotIn("Outdoor walk", (current / "maps/london.csv").read_text())
            self.assertIn("Indoor exhibition", (current / "maps/london.csv").read_text())
            self.assertIn("https://example.test/private-handbook#day-london", (current / "maps/london.csv").read_text())
            self.assertIn("Day handbook: https://example.test/private-handbook#day-london",
                          (current / "calendar.ics").read_text())
