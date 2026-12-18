#!/usr/bin/env python3
"""Work out which native-Hindi batch Reel to post today (IST calendar date).

Batch: BATCH_NAME=hindi-vfx-dec19-28, START_DATE=2026-12-19, BATCH_DAYS=10
  2026-12-19 -> Day 01, 2026-12-20 -> Day 02, ... 2026-12-28 -> Day 10.
Outside the window (day < 1 or day > BATCH_DAYS) the job skips cleanly. There is NO fallback
to the old render_reel.py / reels_365.json (en-US-AndrewNeural) generator.

Idempotency marker: posted/<BATCH_NAME>-day-XX.json (never collides with old posted/day-00X.json).

Day number inputs: DAY_OVERRIDE (preferred) or DAY_NUMBER (legacy alias), 1..BATCH_DAYS.
TODAY=YYYY-MM-DD overrides today's IST date (local checks only).
Writes to $GITHUB_OUTPUT: day, day2, skip, slug, marker, source, batch, video_url, cover_url, caption_url.
"""
import datetime as dt, os

IST = dt.timezone(dt.timedelta(hours=5, minutes=30))
BATCH = (os.environ.get('BATCH_NAME') or 'hindi-vfx-dec19-28').strip()
REPO = (os.environ.get('GITHUB_REPOSITORY') or 'appygudu/kundlireports-ig-autoposter').strip()
start = dt.date.fromisoformat((os.environ.get('START_DATE') or '2026-12-19').strip())
days = int((os.environ.get('BATCH_DAYS') or '10').strip())
override = (os.environ.get('DAY_OVERRIDE') or '').strip() or (os.environ.get('DAY_NUMBER') or '').strip()
today_override = (os.environ.get('TODAY') or '').strip()
today = dt.date.fromisoformat(today_override) if today_override else dt.datetime.now(IST).date()

if override:
    try:
        day = int(override)
    except ValueError:
        raise SystemExit(f'invalid day override: {override!r}')
else:
    day = 1 + (today - start).days

skip = not (1 <= day <= days)
if skip:
    print('Outside scheduled native-Hindi batch window — skipping')
print(f'today(IST)={today} batch={BATCH} start={start} days={days} day={day} override={override or "-"} skip={str(skip).lower()}')

day2 = f'{day:02d}'
base = f'https://github.com/{REPO}/releases/download/{BATCH}'
out = os.environ.get('GITHUB_OUTPUT')
if out:
    with open(out, 'a') as f:
        f.write(f'day={day}\nday2={day2}\nskip={str(skip).lower()}\nslug=day-{day2}\n')
        f.write(f'marker={BATCH}-day-{day2}\nsource=hindi-batch\nbatch={BATCH}\n')
        if not skip:
            f.write(f'video_url={base}/day-{day2}-reel.mp4\ncover_url={base}/day-{day2}-cover.jpg\ncaption_url={base}/day-{day2}-caption.txt\n')
