#!/usr/bin/env python3
"""Work out which 365-day Hindi Vedic Astrology Reel to post today (IST calendar date).

Schedule: START_DATE=2026-12-19 (Day 1) .. 2027-12-18 (Day 365), driven by data/reels_365_hi.json:
  - Days 1-10 (2026-12-19..2026-12-28): source=prerecorded_release (release hindi-vfx-dec19-28)
      marker: posted/hindi-vfx-dec19-28-day-XX.json (100% unchanged)
  - Days 11-365 (2026-12-29..2027-12-18): source=render_hi (scripts/render_reel_hi.py, hi-IN-MadhurNeural)
      Reads analytics/performance_state.json (falling back gracefully to sequential order &
      default presets if absent) to resolve episode_id and adaptive experiment arms.
      marker: posted/hindi-365-day-XXX.json
  - Outside 1..365: skips cleanly. Never falls back to old English render_reel.py.
"""
import datetime as dt
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from optimizer_presets import (
    CAPTION_STYLES,
    CTA_VARIANTS,
    DEFAULT_ARMS,
    HASHTAG_SETS,
    HOOK_STYLES,
    VISUAL_PRESETS,
)

IST = dt.timezone(dt.timedelta(hours=5, minutes=30))
REPO = (os.environ.get("GITHUB_REPOSITORY") or "appygudu/kundlireports-ig-autoposter").strip()
BATCH = (os.environ.get("BATCH_NAME") or "hindi-vfx-dec19-28").strip()
START = dt.date.fromisoformat((os.environ.get("START_DATE") or "2026-12-19").strip())
TOTAL_DAYS = int((os.environ.get("TOTAL_DAYS") or "365").strip())
override = (os.environ.get("DAY_OVERRIDE") or "").strip() or (os.environ.get("DAY_NUMBER") or "").strip()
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
source = "skip"
release_tag = BATCH
marker = ""
slug = f"day-{day:03d}"
day2 = f"{day:02d}"
video_url = cover_url = caption_url = ""
episode_id = day
arms = dict(DEFAULT_ARMS)

if not skip:
    repo_root = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
    data_path = os.path.join(repo_root, "data", "reels_365_hi.json")
    episodes = json.load(open(data_path, encoding="utf-8"))
    ep_by_id = {x["day"]: x for x in episodes}
    ep = ep_by_id.get(day)
    if not ep:
        raise SystemExit(f"day {day} missing from data/reels_365_hi.json")
    source = ep["source"]
    if source == "prerecorded_release":
        release_tag = ep.get("release_tag") or BATCH
        slug = f"day-{day2}"
        marker = f"{release_tag}-day-{day2}"
        base = f"https://github.com/{REPO}/releases/download/{release_tag}"
        video_url = f"{base}/day-{day2}-reel.mp4"
        cover_url = f"{base}/day-{day2}-cover.jpg"
        caption_url = f"{base}/day-{day2}-caption.txt"
    elif source == "render_hi":
        slug = f"day-{day:03d}"
        marker = f"hindi-365-day-{day:03d}"
        state_path = os.path.join(repo_root, "analytics", "performance_state.json")
        if os.path.exists(state_path):
            try:
                state = json.load(open(state_path, encoding="utf-8"))
                sched = state.get("schedule_order") or {}
                mapped = sched.get(str(day))
                if isinstance(mapped, int) and 11 <= mapped <= 365 and mapped in ep_by_id:
                    episode_id = mapped
                u_arms = (state.get("upcoming_arms") or {}).get(str(day)) or (state.get("summary") or {}).get("next_arms") or {}
                valid_maps = {
                    "hook_style": HOOK_STYLES,
                    "visual_preset": VISUAL_PRESETS,
                    "caption_style": CAPTION_STYLES,
                    "cta_variant": CTA_VARIANTS,
                    "hashtag_set": HASHTAG_SETS,
                }
                for k, vmap in valid_maps.items():
                    if u_arms.get(k) in vmap:
                        arms[k] = u_arms[k]
            except Exception as e:
                print(f"::warning::Failed to read analytics/performance_state.json ({e}); using sequential fallback.")
    else:
        raise SystemExit(f"unsupported source: {source!r}")
else:
    print("Outside 365-day Hindi Reel schedule window — skipping")

print(
    f"today(IST)={today} start={START} day={day} episode_id={episode_id} source={source} "
    f"slug={slug} marker={marker or '-'} arms={arms if source == 'render_hi' else '-'} "
    f"override={override or '-'} skip={str(skip).lower()}"
)

out = os.environ.get("GITHUB_OUTPUT")
if out:
    with open(out, "a", encoding="utf-8") as f:
        f.write(f"day={day}\nday2={day2}\nepisode_id={episode_id}\nskip={str(skip).lower()}\nslug={slug}\n")
        f.write(f"marker={marker}\nsource={source}\nbatch={release_tag}\n")
        for k, v in arms.items():
            f.write(f"{k}={v}\n")
        if video_url:
            f.write(f"video_url={video_url}\ncover_url={cover_url}\ncaption_url={caption_url}\n")
