"""Review and render the public-facing projection of a private trip plan."""

import argparse
from datetime import date
from html import escape
import json
from pathlib import Path
import re
import sys
from urllib.parse import urlencode, urlsplit
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

STATUS = {
    "booked": "Booked",
    "confirmed": "Confirmed by traveler",
    "planned": "Planned",
    "candidate": "Optional",
    "needs_check": "Needs verification",
}
ACTIVE = {"booked", "confirmed", "planned"}
DELIVERY_LINKS = {"map": "Open day map", "calendar": "Open calendar", "pdf": "Open itinerary and tickets"}
MODES = {"walking", "transit", "driving", "bicycling"}
ASSETS = Path(__file__).resolve().parent.parent / "assets"
ID_PATTERN = re.compile(r"[a-z][a-z0-9-]*", re.ASCII)


def required(record, key, kind):
    value = record.get(key)
    if type(value) is not kind or (kind is str and not value.strip()):
        raise ValueError(f"Expected {kind.__name__} for {key}")
    return value


def identifier(record, seen):
    value = required(record, "id", str)
    if not ID_PATTERN.fullmatch(value) or value in seen:
        raise ValueError(f"Invalid or duplicate ID: {value}")
    seen.add(value)
    return value


def iso_date(value):
    if not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", value):
        raise ValueError(f"Expected YYYY-MM-DD: {value}")
    return date.fromisoformat(value)


def minutes(value):
    if not re.fullmatch(r"(?:[01][0-9]|2[0-3]):[0-5][0-9]", value):
        raise ValueError(f"Expected HH:MM: {value}")
    hour, minute = map(int, value.split(":"))
    return hour * 60 + minute


def check_link(record):
    required(record, "label", str)
    url = urlsplit(required(record, "url", str))
    if url.scheme != "https" or not url.hostname or url.username or url.password:
        raise ValueError("Resource links must use HTTPS without embedded credentials")


def review(trip):
    warnings = []
    used_ids = set()
    if required(trip, "schema", int) != 1:
        raise ValueError("Unsupported schema version")
    identifier(trip, used_ids)
    required(trip, "title", str)
    required(trip, "intro", str)
    city_ids = set()
    for city in required(trip, "cities", list):
        city_ids.add(identifier(city, used_ids))
        for key in ("name", "lead", "orientation"):
            required(city, key, str)
        if "district_sketch" in city:
            for district in required(city, "district_sketch", list):
                for key in ("name", "relationship"):
                    required(district, key, str)
        for story in required(city, "stories", list):
            required(story, "title", str)
            required(story, "text", str)
            check_link(story)
            iso_date(required(story, "checked", str))
        for option in required(city, "options", list):
            identifier(option, used_ids)
            for key in ("title", "fit", "tradeoff"):
                required(option, key, str)
            check_link(option)

    dates = set()
    for day in required(trip, "days", list):
        day_id = identifier(day, used_ids)
        on = required(day, "date", str)
        iso_date(on)
        if on in dates:
            raise ValueError(f"Duplicate local date: {on}")
        dates.add(on)
        if required(day, "city", str) not in city_ids:
            raise ValueError(f"Unknown city on {on}")
        try:
            ZoneInfo(required(day, "timezone", str))
        except ZoneInfoNotFoundError as error:
            raise ValueError(f"Unknown timezone on {on}") from error
        for key in ("title", "lead", "route", "pace", "fallback"):
            required(day, key, str)
        if "delivery_links" in day:
            for kind, url in required(day, "delivery_links", dict).items():
                if kind not in DELIVERY_LINKS:
                    raise ValueError(f"Unknown delivery link type: {kind}")
                check_link({"label": DELIVERY_LINKS[kind], "url": url})
        for resource in day.get("resources", []):
            check_link(resource)
        previous_end = None
        latest_end = None
        previous_id = None
        earlier_active = False
        for stop in required(day, "stops", list):
            stop_id = identifier(stop, used_ids)
            required(stop, "title", str)
            required(stop, "note", str)
            if "look_for" in stop:
                required(stop, "look_for", str)
            status = required(stop, "status", str)
            if status not in STATUS:
                raise ValueError(f"Unknown status: {status}")
            start = minutes(stop["start"]) if "start" in stop else None
            end = minutes(stop["end"]) if "end" in stop else None
            if end is not None and (start is None or end <= start):
                raise ValueError(f"{stop_id} needs an end after its start")
            if status == "booked":
                required(stop, "evidence", str)
                if start is None:
                    raise ValueError(f"Booked stop {stop_id} needs a time")
            if status == "needs_check":
                warnings.append((day_id, f"Verify {stop['title']}. {stop['note']}"))
            leg = stop.get("leg")
            if leg is not None:
                required(leg, "destination", str)
                if required(leg, "mode", str) not in MODES:
                    raise ValueError(f"Unsupported travel mode on {stop_id}")
                if "origin" in leg:
                    required(leg, "origin", str)
                for key in ("minutes", "buffer"):
                    if key in leg and required(leg, key, int) < 0:
                        raise ValueError(f"{stop_id} has a negative {key}")
                if "from_stop" in leg:
                    if status not in ACTIVE or not previous_id or leg["from_stop"] != previous_id:
                        raise ValueError(f"{stop_id} must link to the preceding active stop")
                    required(leg, "origin", str)
                    required(leg, "minutes", int)
                    required(leg, "buffer", int)
            if status not in ACTIVE:
                continue
            earliest = latest_end
            if previous_end is not None and leg and "from_stop" in leg:
                with_buffer = previous_end + leg["minutes"] + leg["buffer"]
                earliest = max(earliest, with_buffer) if earliest is not None else with_buffer
            if earliest is not None and start is not None and start < earliest:
                deficit = earliest - start
                warnings.append((day_id, f"{stop['title']}: allow {deficit} more minutes for overlap, travel or arrival buffer."))
            if status in {"booked", "confirmed"} and earlier_active:
                if not leg or "from_stop" not in leg or previous_end is None or start is None:
                    warnings.append((day_id, f"{stop['title']}: verify the approach and arrival buffer."))
            previous_end = end if end is not None else start
            if previous_end is not None:
                latest_end = max(latest_end, previous_end) if latest_end is not None else previous_end
            previous_id = stop_id
            earlier_active = True
    for task in required(trip, "tasks", list):
        identifier(task, used_ids)
        for key in ("title", "due", "note"):
            required(task, key, str)
        if required(task, "priority", str) not in {"P0", "P1", "P2"}:
            raise ValueError("Task priority must be P0, P1 or P2")
    return warnings


def external(url, label):
    return f'<a href="{escape(url)}" target="_blank" rel="noreferrer noopener">{escape(label)}</a>'


def maps_link(leg):
    query = {"api": "1", "destination": leg["destination"], "travelmode": leg["mode"]}
    if "origin" in leg:
        query["origin"] = leg["origin"]
    label = f"Map from {leg['origin']}" if "origin" in leg else "Map from current location"
    return external("https://www.google.com/maps/dir/?" + urlencode(query), label)


def render_city(city):
    stories = "".join(
        f"""<article class="tc-row"><h3 class="tc-row-title">{escape(story['title'])}</h3><p>{escape(story['text'])}</p>
<small>{external(story['url'], story['label'])} · checked {escape(story['checked'])}</small></article>"""
        for story in city["stories"]
    )
    options = "".join(
        f"""<article class="tc-row"><h3 class="tc-row-title">{escape(option['title'])}</h3><p>{escape(option['fit'])}</p>
<p>{escape(option['tradeoff'])}</p>{external(option['url'], option['label'])}
<label class="interest"><input type="checkbox" data-value="interest:{escape(option['id'])}"> I'm interested</label></article>"""
        for option in city["options"]
    )
    sketch_items = "".join(
        f"<li><strong>{escape(item['name'])}</strong>: {escape(item['relationship'])}</li>"
        for item in city.get("district_sketch", [])
    )
    sketch = (f'<details class="tc-disclosure tc-rule"><summary>District sketch (not to scale)</summary>'
              f'<ol>{sketch_items}</ol></details>') if sketch_items else ""
    return f"""<section class="panel tc-section tc-rule" id="{escape(city['id'])}">
<h2 class="tc-section-title">{escape(city['name'])}</h2><p class="lead">{escape(city['lead'])}</p>
<p>{escape(city['orientation'])}</p>{sketch}<details class="tc-disclosure tc-rule"><summary>Read the local story</summary>{stories}</details>
<h3 class="subheading">Explore your options</h3><p>Interests are saved here for discussion.</p>
<div class="options tc-list">{options}</div></section>"""


def render_stop(stop):
    tag = STATUS[stop["status"]]
    if stop.get("calendar_option") in ("A", "B"):
        tag += " · Option " + stop["calendar_option"]
    tag = escape(tag)
    clock = "–".join(escape(stop[field]) for field in ("start", "end") if field in stop)
    leg = stop.get("leg")
    route = maps_link(leg) if leg is not None else ""
    look = f"<p><strong>What to look for.</strong> {escape(stop['look_for'])}</p>" if stop.get("look_for") else ""
    return f"""<li class="tc-row"><div class="stop-head"><span>{clock}</span><b>{escape(stop['title'])}</b>
<span class="status">{tag}</span></div><p>{escape(stop['note'])}</p>{look}{route}</li>"""


def render_day(day, warnings):
    issues = "".join(f"<li>{escape(message)}</li>" for day_id, message in warnings if day_id == day["id"])
    stops = "".join(render_stop(stop) for stop in day["stops"])
    resources = "".join(f"<li>{external(r['url'], r['label'])}</li>" for r in day.get("resources", []))
    links = " · ".join(
        external(day["delivery_links"][kind], label) for kind, label in DELIVERY_LINKS.items()
        if kind in day.get("delivery_links", {})
    )
    delivery_nav = f'<nav aria-label="Day delivery">{links}</nav>' if links else ""
    issue_section = f'<aside class="tc-notice tc-notice--warning"><h3>Check before you go</h3><ul>{issues}</ul></aside>' if issues else ""
    resource_section = f'<details class="tc-disclosure tc-rule"><summary>Read or listen on site</summary><ul>{resources}</ul></details>' if resources else ""
    return f"""<section class="panel tc-section tc-rule" id="{escape(day['id'])}">
<p class="date">{escape(day['date'])} · {escape(day['timezone'])}</p><h2 class="tc-section-title">{escape(day['title'])}</h2>
{delivery_nav}{issue_section}<p class="lead">{escape(day['lead'])}</p><p>{escape(day['route'])}</p>
<p><strong>Pace.</strong> {escape(day['pace'])}</p><p><strong>If plans change.</strong> {escape(day['fallback'])}</p>
<ol class="stops tc-list tc-list--plain">{stops}</ol>{resource_section}</section>"""


def render_task(task):
    return f"""<div class="task tc-row"><label><input type="checkbox" data-value="task:{escape(task['id'])}">
<strong>{escape(task['title'])}</strong></label><p>{escape(task['priority'])} · {escape(task['due'])}</p>
<details class="tc-disclosure tc-rule"><summary>What to check</summary><p>{escape(task['note'])}</p></details></div>"""


def render(trip, warnings):
    cities = sorted(trip["cities"], key=lambda city: city["name"])
    days = sorted(trip["days"], key=lambda day: day["date"])

    def section_links(records, key):
        return " · ".join(f'<a href="#{escape(item["id"])}">{escape(item[key])}</a>' for item in records)

    tasks = sorted(trip["tasks"], key=lambda task: task["priority"])
    styles = "\n".join((ASSETS / name).read_text(encoding="utf-8") for name in ("handbook.css", "tc-components.css"))
    script = (ASSETS / "handbook.js").read_text(encoding="utf-8")
    title = escape(trip["title"])
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="referrer" content="no-referrer"><title>{title}</title><style>{styles}</style></head>
<body class="tc-handbook" data-trip="{escape(trip['id'])}"><a class="skip" href="#main">Skip to content</a><header><div class="wrap">
<a class="brand" href="#main">Travel Companion</a><nav class="tc-nav tc-nav--site" aria-label="Handbook">
<a href="#days">Days</a><a href="#cities">Cities</a><a href="#prepare">Prepare</a></nav></div></header>
<main class="wrap tc-main" id="main"><section class="hero"><h1 class="tc-title">{title}</h1><p class="lead">{escape(trip['intro'])}</p></section>
<section id="days"><h2>Daily briefings</h2><p class="jump-links">{section_links(days, 'date') or 'Dates are still open.'}</p>
{''.join(render_day(day, warnings) for day in days)}</section>
<section id="cities"><h2>Find your bearings</h2><p class="jump-links">{section_links(cities, 'name') or 'Add a destination to start exploring.'}</p>
{''.join(render_city(city) for city in cities)}</section>
<section id="prepare"><h2 class="tc-section-title">Get ready</h2><div class="tc-list">{''.join(render_task(task) for task in tasks) or '<p>No tasks recorded yet.</p>'}</div></section>
<section id="feedback"><h2>Share what should change</h2>
<p>Download your checked tasks, interests and note to bring back into your planning conversation.</p>
<label for="feedback-note">Feedback for your companion</label><textarea id="feedback-note" rows="3"></textarea>
<button type="button" id="export">Download planning feedback</button><p id="save-status" role="status"></p></section></main>
<footer class="wrap">Times are local to each day. Maps and linked resources need a connection. Choices and checkmarks are stored in this browser when supported.</footer>
<script>{script}</script></body></html>"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("review", "build"))
    parser.add_argument("trip", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    if args.action == "build" and args.output is None:
        parser.error("build requires --output")
    if args.output is not None and args.output.resolve() == args.trip.resolve():
        parser.error("--output must differ from the input")
    try:
        with args.trip.open(encoding="utf-8") as source:
            trip = json.load(source)
        warnings = review(trip)
        if args.action == "build":
            args.output.parent.mkdir(parents=True, exist_ok=True)
            args.output.write_text(render(trip, warnings), encoding="utf-8")
            print(f"Built {args.output}")
        print(f"{len(trip['cities'])} destinations, {len(trip['days'])} days, {len(warnings)} items to review")
        for day_id, message in warnings:
            print(f"- {day_id}: {message}")
    except (ValueError, OSError, KeyError, TypeError, AttributeError) as error:
        print(f"Invalid trip: {error}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
