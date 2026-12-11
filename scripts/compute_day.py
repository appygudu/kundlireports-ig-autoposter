#!/usr/bin/env python3
"""Work out which Reel day to post today (IST calendar date).
Day = START_DAY + (today_IST - START_DATE). Defaults: START_DATE=2026-12-15, START_DAY=4
(Days 1-3 are the flagship Reels posted manually on 12-14 Dec 2026), so the automation posts Days 4..365.
Writes day=<n> and skip=<true|false> to $GITHUB_OUTPUT."""
import datetime as dt, os, sys
IST = dt.timezone(dt.timedelta(hours=5, minutes=30))
start = dt.date.fromisoformat((os.environ.get('START_DATE') or '2026-12-15').strip())
start_day = int((os.environ.get('START_DAY') or '4').strip())
last = int((os.environ.get('LAST_DAY') or '365').strip())
override = (os.environ.get('DAY_NUMBER') or '').strip()
today = dt.datetime.now(IST).date()
day = int(override) if override else start_day + (today - start).days
skip = not (1 <= day <= last) or (not override and day < start_day)
reason = '' if not skip else ('before start date' if day < start_day else 'past last day (series complete)')
print(f'today(IST)={today} start={start} day={day} skip={skip} {reason}')
out = os.environ.get('GITHUB_OUTPUT')
if out:
    with open(out, 'a') as f: f.write(f'day={day}\nskip={str(skip).lower()}\nslug=day-{day:03d}\n')
