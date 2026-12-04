"""Generate a versioned local handbook, Maps manifest and Calendar ICS from one trip.

Calendars are handoff files, not account writes. Optional candidate stops may set
calendar_option to A or B for tentative/free events. Preserve trip and stop IDs.
"""
import argparse
import csv
from datetime import datetime, timezone
import hashlib
import io
import json
import os
from pathlib import Path
import re
import shutil
import tempfile
from urllib.parse import urlencode, urlsplit
from uuid import uuid4
from zoneinfo import ZoneInfo

from travel_companion import ACTIVE, render, review

UTC = timezone.utc


def json_text(value):
    return json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n"


def digest(value):
    return hashlib.sha256(json_text(value).encode("utf-8")).hexdigest()


def directions(leg):
    query = {"api": "1", "destination": leg["destination"], "travelmode": leg["mode"]}
    if "origin" in leg:
        query["origin"] = leg["origin"]
    return "https://www.google.com/maps/dir/?" + urlencode(query)


def utc_time(day, clock):
    local = datetime.fromisoformat(f"{day['date']}T{clock}")
    zone = ZoneInfo(day["timezone"])
    variants = set()
    for fold in (0, 1):
        value = local.replace(tzinfo=zone, fold=fold).astimezone(UTC)
        if value.astimezone(zone).replace(tzinfo=None) == local:
            variants.add(value)
    if len(variants) != 1:
        return None
    return variants.pop().strftime("%Y%m%dT%H%M%SZ")


def text_value(value):
    return value.replace("\\", "\\\\").replace("\r\n", "\n").replace("\r", "\n").replace("\n", "\\n").replace(";", "\\;").replace(",", "\\,")


def fold_line(value):
    result = []
    part = ""
    count = 0
    for character in value:
        size = len(character.encode("utf-8"))
        if count + size > 75:
            result.append(part)
            part, count = " ", 1
        part += character
        count += size
    return "\r\n".join(result + [part])


def calendar(events, stamp):
    lines = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//Travel Companion//Local handoff//EN", "CALSCALE:GREGORIAN"]
    for item in events:
        lines += [
            "BEGIN:VEVENT", f"UID:{item['uid']}", f"DTSTAMP:{stamp}",
            f"SEQUENCE:{item['sequence']}", f"DTSTART:{item['start']}",
            "SUMMARY:" + text_value(item["title"]),
            "DESCRIPTION:" + text_value(item["description"]),
            f"STATUS:{item['status']}", f"TRANSP:{item['transparency']}",
            "CLASS:PRIVATE",
        ]
        if item["end"]:
            lines.append(f"DTEND:{item['end']}")
        if item["location"]:
            lines.append("LOCATION:" + text_value(item["location"]))
        if item["handbook_url"]:
            lines.append("URL:" + item["handbook_url"])
        lines.append("END:VEVENT")
    lines.append("END:VCALENDAR")
    return "\r\n".join(fold_line(line) for line in lines) + "\r\n"


def projections(trip, previous, handbook_url=None):
    if previous and (previous.get("schema") != 1 or previous.get("trip_id") != trip["id"]):
        raise ValueError("Previous receipt belongs to another trip or schema")
    if handbook_url:
        url = urlsplit(handbook_url)
        if (url.scheme != "https" or not url.hostname or url.username or url.password
                or url.fragment or re.search(r"[\x00-\x20\x7f]", handbook_url)):
            raise ValueError("--handbook-url must be an HTTPS URL without credentials or a fragment")
    warnings = review(trip)
    prior_events = previous.get("calendar_events", {}) if previous else {}
    prior_days = previous.get("days", {}) if previous else {}
    map_days, events, warnings_calendar, map_omissions = [], [], [], []
    event_index = {}
    cities = {city["id"]: city["name"] for city in trip["cities"]}
    for day in sorted(trip["days"], key=lambda day: day["date"]):
        day_anchor = f"handbook.html#{day['id']}"
        day_url = f"{handbook_url}#{day['id']}" if handbook_url else None
        map_day = {
            "day_id": day["id"], "date": day["date"], "city": cities[day["city"]], "city_id": day["city"],
            "timezone": day["timezone"], "day_title": day["title"],
            "handbook_anchor": day_anchor, "handbook_url": day_url,
            "main_stops": [], "optional_stops": [],
        }
        event_start = len(events)
        for position, stop in enumerate(day["stops"], start=1):
            leg = stop.get("leg")
            option = stop.get("calendar_option")
            if "calendar_option" in stop and (stop["status"] != "candidate" or option not in ("A", "B")):
                raise ValueError(f"{stop['id']}: calendar_option must be A or B on a candidate")
            active = stop["status"] in ACTIVE
            routes = directions(leg) if leg else None
            address = stop.get("location") or (leg["destination"] if leg else None)
            if address is not None and (not isinstance(address, str) or not address.strip()):
                raise ValueError(f"{stop['id']}: location must be a nonempty address")
            if address:
                map_day["main_stops" if active else "optional_stops"].append({
                    "id": stop["id"], "order": position, "title": stop["title"],
                    "status": stop["status"], "option": option, "note": stop["note"],
                    "address": address, "mode": leg["mode"] if leg else None,
                    "origin": leg.get("origin") if leg else None, "directions_url": routes,
                })
            else:
                map_omissions.append({"stop_id": stop["id"], "reason": "missing_address"})
            if not (active or option):
                continue
            if not stop.get("start"):
                warnings_calendar.append({"stop_id": stop["id"], "reason": "missing_start"})
                continue
            start = utc_time(day, stop["start"])
            end = utc_time(day, stop["end"]) if stop.get("end") else None
            if start is None or ("end" in stop and (end is None or end <= start)):
                warnings_calendar.append({"stop_id": stop["id"], "reason": "ambiguous_or_invalid_local_time"})
                continue
            uid = f"{digest([trip['id'], stop['id']])[:32]}@travel-companion.invalid"
            description = stop["note"]
            if option:
                description += "\nMutually exclusive option; do not select both A and B."
            if routes:
                description += f"\nDirections: {routes}"
            if day_url:
                description += f"\nDay handbook: {day_url}"
            event = {
                "uid": uid, "day_id": day["id"], "stop_id": stop["id"],
                "title": (f"[{option}] " if option else "") + stop["title"],
                "description": description, "handbook_url": day_url,
                "start": start, "end": end, "location": address,
                "status": "TENTATIVE" if option or stop["status"] == "planned" else "CONFIRMED",
                "transparency": "TRANSPARENT" if option else "OPAQUE",
            }
            fingerprint = digest(event)
            prior = prior_events.get(uid)
            sequence = 0
            if prior:
                sequence = prior["sequence"] + (prior["fingerprint"] != fingerprint or not prior.get("active", True))
            event["sequence"] = sequence
            events.append(event)
            event_index[uid] = {"sequence": sequence, "fingerprint": fingerprint, "active": True, "day_id": day["id"], "stop_id": stop["id"]}
        map_day["calendar_uids"] = [e["uid"] for e in events[event_start:]]
        map_days.append(map_day)
    for uid, prior in prior_events.items():
        if uid not in event_index:
            event_index[uid] = {**prior, "active": False}
    maps = {"schema": 1, "trip_id": trip["id"], "days": map_days, "status": "local_navigation_manifest_not_imported"}
    day_index = {}
    for instance, day in zip(map_days, sorted(trip["days"], key=lambda day: day["date"])):
        ids = instance["calendar_uids"]
        day_index[day["id"]] = {
            "date": day["date"],
            "fingerprint": digest([day, instance, [event_index[uid]["fingerprint"] for uid in ids]]),
        }
    differences = {
        "added": sorted(set(day_index) - set(prior_days)),
        "changed": sorted(k for k in set(day_index) & set(prior_days) if day_index[k] != prior_days[k]),
        "removed": sorted(set(prior_days) - set(day_index)),
        "unchanged": sorted(k for k in set(day_index) & set(prior_days) if day_index[k] == prior_days[k]),
    }
    receipt = {
        "schema": 1, "trip_id": trip["id"], "input_sha256": digest(trip),
        "days": day_index, "day_changes": differences, "calendar_events": event_index,
        "calendar_removed_uids": sorted(uid for uid, prior in prior_events.items() if prior.get("active", True) and not event_index[uid]["active"]),
        "calendar_omissions": warnings_calendar, "map_omissions": map_omissions,
        "outputs": {
            "website": {"file": "handbook.html", "status": "generated_local_not_deployed"},
            "google_my_maps": {"file": "maps.json", "city_csv": sorted(city_csvs(maps)), "status": "generated_local_not_imported"},
            "google_calendar": {"file": "calendar.ics", "status": "generated_local_not_imported"},
            "pdf_wallet": {"status": "not_generated_refresh_separately_if_affected"},
        },
        "live_updates_performed": False,
        "warnings": [{"day_id": day, "message": warning} for day, warning in warnings],
    }
    return warnings, maps, events, receipt


def csv_cell(value):
    # Prevent formula interpretation if the import source is opened in a spreadsheet.
    return "'" + value if value.lstrip().startswith(("=", "+", "-", "@")) else value


def city_csvs(maps):
    cities = {}
    for day in maps["days"]:
        rows = cities.setdefault(day["city_id"], [])
        stops = sorted(day["main_stops"] + day["optional_stops"], key=lambda stop: stop["order"])
        for stop in stops:
            suffix = f" [{stop['option']}]" if stop["option"] else ""
            title = f"{day['date']} · {stop['order']:02d}{suffix} · {stop['title']}"
            rows.append([title, stop["address"], day["date"], stop["status"], stop["note"], stop["directions_url"] or "", "", day["handbook_url"] or ""])
    files = {}
    for city, rows in cities.items():
        if not rows:
            continue
        with io.StringIO(newline="") as output:
            writer = csv.writer(output)
            writer.writerow(["Marker", "Address", "Date", "Category", "Route and notes", "Navigation", "Source", "Day handbook"])
            writer.writerows([csv_cell(value) for value in row] for row in rows)
            files[f"maps/{city}.csv"] = output.getvalue()
    return files


def site(trip, warnings):
    html = render(trip, warnings)
    links = ('<p class="output-handoff"><a href="maps.json">Daily Maps manifest</a> · '
             '<a href="calendar.ics">Calendar handoff (ICS)</a>. These files are not synced to an account.</p>')
    return html.replace('<section id="days"><h2>Daily briefings</h2>', '<section id="days"><h2>Daily briefings</h2>' + links, 1)


def build(trip_file, output, previous_path=None, handbook_url=None):
    trip_file, output = Path(trip_file), Path(output)
    current = output / "current"
    if current.exists() and not current.is_symlink():
        raise ValueError("Expected current to be absent or a symlink; will not replace a real directory")
    if trip_file.resolve().is_relative_to(current.resolve()):
        raise ValueError("Keep canonical trip JSON outside the promoted current folder")
    trip = json.loads(trip_file.read_text(encoding="utf-8"))
    previous_path = Path(previous_path) if previous_path else current / "receipt.json"
    previous = json.loads(previous_path.read_text(encoding="utf-8")) if previous_path.exists() else None
    warnings, maps, events, receipt = projections(trip, previous, handbook_url)
    stamp = datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ")
    artifacts = {"handbook.html": site(trip, warnings), "maps.json": json_text(maps), "calendar.ics": calendar(events, stamp), "receipt.json": json_text(receipt)}
    artifacts.update(city_csvs(maps))
    versions = output / "versions"
    versions.mkdir(parents=True, exist_ok=True, mode=0o700)
    staging = Path(tempfile.mkdtemp(prefix=".pending-", dir=versions))
    name = f"{receipt['input_sha256'][:12]}-{uuid4().hex[:12]}"
    version = versions / name
    pending_link = output / f".promote-{name}"
    try:
        for file, content in artifacts.items():
            target = staging / file
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(content.encode("utf-8"))
        staging.rename(version)
        pending_link.symlink_to(Path("versions") / name, target_is_directory=True)
        os.replace(pending_link, current)
    finally:
        if staging.exists():
            shutil.rmtree(staging)
        if pending_link.is_symlink():
            pending_link.unlink()
    return receipt


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("trip", type=Path, help="private canonical trip.json")
    parser.add_argument("--output-dir", type=Path, required=True, help="private bundle directory; read current/ after build")
    parser.add_argument("--previous-receipt", type=Path, help="compare with this receipt instead of current/receipt.json")
    parser.add_argument("--handbook-url", help="optional already-accessible private HTTPS handbook URL for day backlinks")
    args = parser.parse_args()
    if args.previous_receipt is not None and not args.previous_receipt.is_file():
        parser.error("--previous-receipt must point to an existing file")
    try:
        receipt = build(args.trip, args.output_dir, args.previous_receipt, args.handbook_url)
    except (ValueError, OSError, KeyError, TypeError, AttributeError) as error:
        parser.exit(2, f"Cannot build output bundle: {error}\n")
    print(f"Built local bundle: {args.output_dir / 'current'} (no account writes)")
    print("Day changes: " + ", ".join(f"{key}={len(value)}" for key, value in receipt["day_changes"].items()))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
