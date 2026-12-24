#!/usr/bin/env python3
"""Work out which Deep-Dive informative Hindi Reel to post today (IST calendar date).

START_DATE=2026-12-25 (Day 1) .. 2027-12-24 (Day 365), driven by data/deepdive_365_hi.json.
Runs from .github/workflows/daily-deepdive-reel.yml at 05:30 UTC (1:30 PM SGT), independent of
the existing Daily Reel workflow. Outside 1..365 the run skips cleanly.
Marker: posted/deepdive/deepdive-day-XXX.json (sub-folder, so the Daily Optimize loop ignores it).
"""
import datetime as dt
import json
import os

IST = dt.timezone(dt.timedelta(hours=5, minutes=30))
START = dt.date.fromisoformat((os.environ.get("START_DATE") or "2026-12-25").strip())
TOTAL_DAYS = int((os.environ.get("TOTAL_DAYS") or "365").strip())
override = (os.environ.get("DAY_OVERRIDE") or "").strip()
today_override = (os.environ.get("TODAY") or "").strip()
today = dt.date.fromisoformat(today_override) if today_override else dt.datetime.now(IST).date()

if override:
    try:
        day = int(override)
    except ValueError:
        raise SystemExit(f"invalid day override: {override!r}")
else:
    day = 1 + (today - START).days

skip = not (1 <= day <= TOTAL_DAYS)
if not skip:
    repo_root = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
    eps = json.load(open(os.path.join(repo_root, "data", "deepdive_365_hi.json"), encoding="utf-8"))
    if not any(x["day"] == day for x in eps):
        raise SystemExit(f"day {day} missing from data/deepdive_365_hi.json")
else:
    print("Outside 365-day Deep-Dive Reel schedule window — skipping")

slug = f"deepdive-day-{day:03d}"
marker = f"deepdive/deepdive-day-{day:03d}"
print(f"today(IST)={today} start={START} day={day} slug={slug} marker={marker} override={override or '-'} skip={str(skip).lower()}")

out = os.environ.get("GITHUB_OUTPUT")
if out:
    with open(out, "a", encoding="utf-8") as f:
        f.write(f"day={day}\nskip={str(skip).lower()}\nslug={slug}\nmarker={marker}\n")
