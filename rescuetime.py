#!/usr/bin/env python3
"""Show which websites and apps filled each Divertissement stretch, from RescueTime.

Usage:
    python3 rescuetime.py pull
    python3 rescuetime.py sites [--week 2026-10-26] [--activity Divertissement]

pull saves RescueTime's 5-minute history, one file per day, in data/rescuetime/.
It fetches from the last saved day (again, in case it was saved unfinished) up
to yesterday. With nothing saved yet it goes back 92 days. The free plan only
keeps three months, so run it at least that often. The API key is read from
data/rescuetime.local.json ({"api_key": "..."}).

sites reads the week's stretches from data/daytrace-dashboard.html (built by
DayTrace's Tools/Dashboard) and lists, for each stretch whose rolled-up
activity is --activity, the minutes spent on each site or app across all Macs
on the RescueTime account. "off the Macs" is the rest of the stretch: the
phone, the TV, or the Mac left idle for more than 5 minutes. Each 5-minute
row is shared with a stretch in proportion to how much of it the stretch covers.
"""
import argparse
import datetime as dt
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from collections import Counter
from pathlib import Path
from zoneinfo import ZoneInfo

API_URL = "https://www.rescuetime.com/anapi/data"
SLOT_SECONDS = 300
FIRST_PULL_DAYS = 92
MIN_SECONDS_SHOWN = 60


def fail(message):
    print(message, file=sys.stderr)
    sys.exit(1)


def days_to_pull(saved_dates, today):
    """Dates to fetch: from the last saved day (or FIRST_PULL_DAYS back) to yesterday."""
    start = max(saved_dates) if saved_dates else today - dt.timedelta(days=FIRST_PULL_DAYS)
    return [start + dt.timedelta(days=i) for i in range((today - start).days)]


def fetch_day(key, date):
    query = urllib.parse.urlencode({
        "key": key, "format": "json", "perspective": "interval", "resolution_time": "minute",
        "restrict_kind": "activity", "restrict_begin": str(date), "restrict_end": str(date),
    })
    with urllib.request.urlopen(f"{API_URL}?{query}", timeout=90) as response:
        data = json.loads(response.read())
    return {"row_headers": data["row_headers"], "rows": data["rows"]}


def pull(args):
    try:
        key = json.loads(Path(args.key_file).read_text(encoding="utf-8"))["api_key"]
    except (OSError, ValueError, KeyError) as err:
        fail(f"cannot read the API key from {args.key_file}: {err}")
    if not key:
        fail(f"{args.key_file} has an empty api_key")
    out = Path(args.dir)
    out.mkdir(parents=True, exist_ok=True)
    saved = [dt.date.fromisoformat(p.stem) for p in out.glob("????-??-??.json")]
    dates = days_to_pull(saved, dt.date.today())
    for date in dates:
        try:
            day = fetch_day(key, date)
        except (urllib.error.URLError, OSError, ValueError, KeyError) as err:
            fail(f"cannot fetch {date} from RescueTime: {err}")
        (out / f"{date}.json").write_text(json.dumps(day, ensure_ascii=False), encoding="utf-8")
        print(f"{date}: {len(day['rows'])} rows")
    if not dates:
        print("Nothing to pull: yesterday is already saved.")


def load_rows(directory, zone):
    """Every saved row as (slot start timestamp, seconds, site or app)."""
    rows = []
    for path in sorted(Path(directory).glob("????-??-??.json")):
        for when, seconds, _people, name, *_ in json.loads(path.read_text(encoding="utf-8"))["rows"]:
            start = dt.datetime.fromisoformat(when).replace(tzinfo=zone).timestamp()
            rows.append((start, seconds, name))
    return rows


def load_dashboard(path):
    html = Path(path).read_text(encoding="utf-8")
    match = re.search(r'<script id="daytrace-data" type="application/json">(.*?)</script>', html, re.S)
    if not match:
        fail(f"{path} has no DayTrace data block")
    data = json.loads(match.group(1))
    return data["report"]["weeks"], ZoneInfo(data.get("timeZone") or "Europe/Paris")


def time_on(rows, start, end):
    """Seconds per site or app between start and end."""
    spent = Counter()
    for slot, seconds, name in rows:
        covered = min(slot + SLOT_SECONDS, end) - max(slot, start)
        if covered > 0:
            spent[name] += seconds * covered / SLOT_SECONDS
    return spent


def describe(spent, length, limit=None):
    kept = [(name, s) for name, s in spent.most_common() if s >= MIN_SECONDS_SHOWN]
    shown = [f"{name} {round(s / 60)}" for name, s in kept[:limit]]
    if limit and len(kept) > limit:
        shown.append(f"other sites {round(sum(s for _, s in kept[limit:]) / 60)}")
    off = length - sum(spent.values())
    if off >= MIN_SECONDS_SHOWN:
        shown.append(f"off the Macs {round(off / 60)}")
    return ", ".join(shown)


def sites(args):
    weeks, zone = load_dashboard(args.dashboard)
    if args.week:
        day = dt.datetime.combine(dt.date.fromisoformat(args.week), dt.time(12), zone).timestamp()
        week = next((w for w in weeks if w["start"] <= day < w["end"]), None)
        if week is None:
            fail(f"the dashboard has no week containing {args.week}")
    else:
        week = weeks[-1]
    rows = load_rows(args.dir, zone)
    stretches = [s for s in week["stretches"] if s["kind"] == "activity" and s["key"] == args.activity]
    total, length = Counter(), 0
    lines = []
    for s in stretches:
        spent = time_on(rows, s["start"], s["end"])
        total.update(spent)
        length += s["end"] - s["start"]
        start, end = dt.datetime.fromtimestamp(s["start"], zone), dt.datetime.fromtimestamp(s["end"], zone)
        label = f" ({s['label']})" if s["label"] != args.activity else ""
        lines.append(f"{start:%a %d %H:%M}-{end:%H:%M}{label}  {round((s['end'] - s['start']) / 60)} min: "
                     f"{describe(spent, s['end'] - s['start'])}")
    first = dt.datetime.fromtimestamp(week["start"], zone)
    print(f"{args.activity}, week of {first:%d %b %Y}: {len(stretches)} stretches, {round(length / 60)} min")
    print(f"Whole week: {describe(total, length, limit=10)}\n")
    print("\n".join(lines))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dir", default="data/rescuetime", help="folder of the saved RescueTime days")
    commands = ap.add_subparsers(dest="command", required=True)
    p = commands.add_parser("pull", help="save new RescueTime days")
    p.add_argument("--key-file", default="data/rescuetime.local.json")
    p.set_defaults(run=pull)
    s = commands.add_parser("sites", help="sites and apps per stretch of one week")
    s.add_argument("--dashboard", default="data/daytrace-dashboard.html")
    s.add_argument("--week", help="any date in the week (default: the dashboard's latest week)")
    s.add_argument("--activity", default="Divertissement", help="rolled-up activity name, as in Recap")
    s.set_defaults(run=sites)
    args = ap.parse_args()
    args.run(args)


if __name__ == "__main__":
    main()
