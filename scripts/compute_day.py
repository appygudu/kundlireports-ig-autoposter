#!/usr/bin/env python3
"""Work out which Reel day to post today (IST calendar date).
Day = START_DAY + (today_IST - START_DATE). Defaults: START_DATE=2026-12-12, START_DAY=1, so
2026-12-12 -> Day 1, 2026-12-13 -> Day 2, 2026-12-14 -> Day 3 (the pre-rendered flagship Reels,
taken from the permanent 'flagship-days-1-3' GitHub Release), 2026-12-15 -> Day 4, ... through Day 365.
Writes day=<n>, skip=<true|false>, slug=day-NNN and source=<flagship|render> to $GITHUB_OUTPUT.
source=flagship means Days 1-3: no rendering, publish the pre-rendered release assets.
Optional TODAY=YYYY-MM-DD overrides today's IST date (for local dry-run checks only)."""
import datetime as dt, os
IST = dt.timezone(dt.timedelta(hours=5, minutes=30))
FLAGSHIP_DAYS = (1, 2, 3)
FLAGSHIP_TAG = 'flagship-days-1-3'
start = dt.date.fromisoformat((os.environ.get('START_DATE') or '2026-12-12').strip())
start_day = int((os.environ.get('START_DAY') or '1').strip())
last = int((os.environ.get('LAST_DAY') or '365').strip())
override = (os.environ.get('DAY_NUMBER') or '').strip()
today_override = (os.environ.get('TODAY') or '').strip()
today = dt.date.fromisoformat(today_override) if today_override else dt.datetime.now(IST).date()
day = int(override) if override else start_day + (today - start).days
skip = not (1 <= day <= last) or (not override and day < start_day)
reason = '' if not skip else ('before start date' if day < start_day else 'past last day (series complete)')
source = 'flagship' if day in FLAGSHIP_DAYS else 'render'
print(f'today(IST)={today} start={start} day={day} skip={skip} source={source} {reason}'.rstrip())
out = os.environ.get('GITHUB_OUTPUT')
if out:
    with open(out, 'a') as f:
        f.write(f'day={day}\nskip={str(skip).lower()}\nslug=day-{day:03d}\nsource={source}\nflagship_tag={FLAGSHIP_TAG}\n')
