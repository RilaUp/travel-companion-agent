from html.parser import HTMLParser
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from urllib.parse import parse_qs, urlsplit

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / ".agents/skills/travel-companion/scripts/travel_companion.py"
EXAMPLE = ROOT / "examples/city-weekend.json"
SPEC = importlib.util.spec_from_file_location("companion", SCRIPT)
companion = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(companion)


class CompanionTest(unittest.TestCase):
    def setUp(self):
        self.trip = json.loads(EXAMPLE.read_text(encoding="utf-8"))

    def test_example_builds_without_open_issues(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "nested" / "handbook.html"
            result = subprocess.run(
                [sys.executable, str(SCRIPT), "build", str(EXAMPLE), "--output", str(output)],
                text=True, capture_output=True, check=True,
            )
            self.assertIn("0 items to review", result.stdout)
            html = output.read_text(encoding="utf-8")
        for term in ("Explore your options", "Sample timed performance", "What to check",
                     "Download planning feedback", "Map from current location"):
            self.assertIn(term, html)

    def test_structured_guide_and_private_day_links_render(self):
        day = self.trip["days"][0]
        day["delivery_links"] = {"map": "https://example.test/map",
                                 "calendar": "https://example.test/calendar",
                                 "pdf": "https://example.test/wallet"}
        day["stops"][0]["look_for"] = "Read the facade <before> going inside."
        self.trip["cities"][0]["district_sketch"] = [
            {"name": "West End", "relationship": "North of Trafalgar Square"}]
        markup = companion.render(self.trip, companion.review(self.trip))
        self.assertIn('aria-label="Day delivery"', markup)
        for url in day["delivery_links"].values():
            self.assertIn(f'href="{url}"', markup)
        self.assertIn('District sketch (not to scale)', markup)
        self.assertIn('facade &lt;before&gt;', markup)
        day["delivery_links"]["map"] = "javascript:alert(1)"
        with self.assertRaisesRegex(ValueError, "HTTPS"):
            companion.review(self.trip)

    def test_ui_components_are_embedded_in_every_handbook(self):
        markup = companion.render(self.trip, [(self.trip["days"][0]["id"], "Check this connection")])
        css = (companion.ASSETS / "tc-components.css").read_text(encoding="utf-8")
        self.assertIn(css, markup)
        for role in ('tc-handbook', 'tc-title', 'tc-nav', 'tc-row', 'tc-disclosure', 'tc-notice--warning'):
            self.assertRegex(markup, r'class="[^"]*\b' + role + r'\b')

    def test_ui_sync_detects_drift_and_busts_cache(self):
        script = SCRIPT.with_name("sync_ui.py")
        with tempfile.TemporaryDirectory() as directory:
            site = Path(directory)
            index = site / "index.html"
            index.write_text('<link rel="stylesheet" href="tc-components.css?v=old">')
            run = lambda *args: subprocess.run([sys.executable, str(script), str(site), *args], capture_output=True)
            self.assertEqual(run("--check").returncode, 1)
            self.assertEqual(run().returncode, 0)
            self.assertEqual(run("--check").returncode, 0)
            self.assertNotIn("?v=old", index.read_text())

    def test_blanks_work_without_fabricated_content(self):
        template = json.loads((companion.ASSETS / "trip-template.json").read_text(encoding="utf-8"))
        self.assertEqual(companion.review(template), [])
        rendered = companion.render(template, [])
        self.assertIn("Dates are still open", rendered)
        self.assertIn("No tasks recorded yet", rendered)

    def test_buffer_surfaces_in_review_and_rendered_day(self):
        day = self.trip["days"][0]
        day["stops"][0]["end"] = "15:00"
        warnings = companion.review(self.trip)
        self.assertEqual(warnings[0][0], day["id"])
        self.assertIn("30 more minutes", warnings[0][1])
        self.assertIn("Check before you go", companion.render(self.trip, warnings))

    def test_candidate_does_not_replace_explicit_origin(self):
        stops = self.trip["days"][0]["stops"]
        stops.insert(1, {
            "id": "optional-shop", "title": "Shop", "status": "candidate",
            "start": "15:00", "end": "16:00", "note": "Only if skipping the show.",
        })
        self.assertEqual(companion.review(self.trip), [])
        stops[2]["leg"]["from_stop"] = "optional-shop"
        with self.assertRaisesRegex(ValueError, "preceding active stop"):
            companion.review(self.trip)

    def test_unverified_stop_does_not_replace_explicit_origin(self):
        stops = self.trip["days"][0]["stops"]
        stops.insert(1, {"id": "pending-check", "title": "Visit", "status": "needs_check", "note": "Unknown hours."})
        warnings = companion.review(self.trip)
        self.assertEqual(len(warnings), 1)
        self.assertIn("Unknown hours.", warnings[0][1])

    def test_untimed_stop_does_not_erase_known_overlap(self):
        stops = self.trip["days"][0]["stops"]
        stops.insert(1, {"id": "lunch", "title": "Lunch", "status": "planned", "note": "Time unknown."})
        stops[2].pop("leg")
        stops[2]["start"] = "12:15"
        warnings = companion.review(self.trip)
        self.assertIn("45 more minutes", warnings[0][1])

    def test_null_leg_builds_without_link(self):
        stop = self.trip["days"][0]["stops"][0]
        stop["leg"] = None
        companion.review(self.trip)
        self.assertNotIn("Map from", companion.render_stop(stop))

    def test_missing_buffer_at_anchor_warns(self):
        self.trip["days"][0]["stops"][1].pop("leg")
        warnings = companion.review(self.trip)
        self.assertIn("verify the approach", warnings[0][1])

    def test_maps_query_preserves_entrance_and_mode(self):
        document = AnchorParser()
        document.feed(companion.maps_link({"destination": "Sainsbury Wing, London & courtyard", "mode": "walking"}))
        query = parse_qs(urlsplit(document.href).query)
        self.assertEqual(query["destination"], ["Sainsbury Wing, London & courtyard"])
        self.assertEqual(query["travelmode"], ["walking"])
        self.assertNotIn("origin", query)

    def test_rejects_bad_booked_record_and_link(self):
        stop = self.trip["days"][0]["stops"][1]
        stop.pop("evidence")
        with self.assertRaisesRegex(ValueError, "evidence"):
            companion.review(self.trip)
        stop["evidence"] = "Fictional ticket"
        self.trip["cities"][0]["stories"][0]["url"] = "javascript:alert(1)"
        with self.assertRaisesRegex(ValueError, "HTTPS"):
            companion.review(self.trip)

    def test_untrusted_titles_are_escaped(self):
        self.trip["title"] = "<script>alert(9)</script>"
        html = companion.render(self.trip, companion.review(self.trip))
        self.assertIn("&lt;script&gt;alert(9)&lt;/script&gt;", html)
        self.assertNotIn("<script>alert(9)", html)


class AnchorParser(HTMLParser):
    def handle_starttag(self, tag, attrs):
        if tag == "a":
            self.href = dict(attrs)["href"]


if __name__ == "__main__":
    unittest.main()
