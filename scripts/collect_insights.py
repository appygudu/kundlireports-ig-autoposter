#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Daily Instagram Graph API Insights Collector for @kundlireports Reels.

Reads all published records in posted/*.json, pulls live media fields and Reels
insights from the Instagram Graph API (gracefully handling unsupported/deprecated
metrics per API version), and saves idempotent daily snapshots + deltas into
analytics/insights_history.json.

Only Python standard library is used.
"""
import argparse
import datetime as dt
import glob
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
POSTED_DIR = os.path.join(REPO, "posted")
DATA_PATH = os.path.join(REPO, "data", "reels_365_hi.json")
DEFAULT_OUT = os.path.join(REPO, "analytics", "insights_history.json")

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from optimizer_presets import DEFAULT_ARMS, module_to_cluster

BASE = os.environ.get("IG_API_BASE", "").strip() or "https://graph.facebook.com/v21.0"
TOKEN = os.environ.get("IG_ACCESS_TOKEN", "").strip()

REELS_METRICS = [
    "views",
    "plays",
    "reach",
    "likes",
    "comments",
    "shares",
    "saved",
    "total_interactions",
    "ig_reels_avg_watch_time",
    "ig_reels_video_view_total_time",
]

NUMERIC_DELTA_KEYS = [
    "views", "plays", "reach", "likes", "comments",
    "shares", "saved", "total_interactions",
    "ig_reels_avg_watch_time", "ig_reels_video_view_total_time",
]


def _redact(s: str) -> str:
    return s.replace(TOKEN, "***") if TOKEN else s


def api_get(path: str, params: dict, tries: int = 3):
    q = dict(params)
    q["access_token"] = TOKEN
    url = f"{BASE.rstrip('/')}/{path.lstrip('/')}?{urllib.parse.urlencode(q)}"
    for attempt in range(tries):
        try:
            req = urllib.request.Request(url, method="GET")
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.loads(r.read().decode("utf-8")), None
        except urllib.error.HTTPError as e:
            body = _redact(e.read().decode("utf-8", errors="replace"))
            transient = e.code >= 500 or e.code == 429 or '"is_transient":true' in body
            if not transient or attempt == tries - 1:
                return None, f"HTTP {e.code}: {body[:280]}"
        except urllib.error.URLError as e:
            if attempt == tries - 1:
                return None, f"network error: {_redact(str(e))[:200]}"
        time.sleep(min(20, 2 * (attempt + 1)))
    return None, "unknown error"


def parse_insights_payload(payload: dict) -> dict:
    out = {}
    for item in (payload or {}).get("data", []):
        name = item.get("name")
        vals = item.get("values") or []
        if name and vals:
            v = vals[0].get("value")
            if isinstance(v, (int, float)):
                out[name] = v
    return out


def fetch_media_insights(media_id: str) -> dict:
    """Fetch basic fields + Reels insights with automatic per-metric fallback."""
    metrics = {}
    skipped = {}
    media_fields = {}

    # 1. Basic media fields
    mdata, merr = api_get(
        media_id,
        {"fields": "id,caption,like_count,comments_count,timestamp,permalink,media_type,media_product_type"},
    )
    if mdata:
        media_fields = {
            "timestamp": mdata.get("timestamp"),
            "permalink": mdata.get("permalink"),
            "media_type": mdata.get("media_type"),
            "media_product_type": mdata.get("media_product_type"),
            "like_count": mdata.get("like_count"),
            "comments_count": mdata.get("comments_count"),
        }
        if isinstance(mdata.get("like_count"), (int, float)):
            metrics["likes"] = mdata["like_count"]
        if isinstance(mdata.get("comments_count"), (int, float)):
            metrics["comments"] = mdata["comments_count"]
    elif merr:
        skipped["_media_fields"] = merr

    # 2. Try batch insights request first (fast, low rate-limit cost)
    idata, ierr = api_get(f"{media_id}/insights", {"metric": ",".join(REELS_METRICS)})
    if idata:
        metrics.update(parse_insights_payload(idata))
    else:
        # Automatic per-metric fallback so unsupported metrics (e.g., plays vs views) never block supported ones
        for m in REELS_METRICS:
            single, serr = api_get(f"{media_id}/insights", {"metric": m}, tries=2)
            if single:
                metrics.update(parse_insights_payload(single))
            else:
                skipped[m] = serr or "unavailable"

    return {
        "media_fields": media_fields,
        "metrics": metrics,
        "skipped_metrics": skipped,
    }


DEEPDIVE_HI_PATH = os.path.join(REPO, "data", "deepdive_365_hi.json")
DEEPDIVE_EN_PATH = os.path.join(REPO, "data", "deepdive_365_en.json")


def _infer_series(rel_path: str, rec: dict, source: str) -> str:
    rel = rel_path.replace("\\", "/")
    if rel.startswith("deepdive/") or rec.get("series") == "deepdive":
        return "deepdive_hi"
    if rel.startswith("english/") or rec.get("series") == "english_deepdive":
        return "english_deepdive"
    if source == "render_hi":
        return "daily_hi"
    if source in ("prerecorded_release", "hindi-batch"):
        return "prerecorded_hi"
    return "legacy"


def load_posted_records() -> list:
    episodes_hi = {}
    if os.path.exists(DATA_PATH):
        for ep in json.load(open(DATA_PATH, encoding="utf-8")):
            episodes_hi[ep["day"]] = ep

    episodes_dd_hi = {}
    if os.path.exists(DEEPDIVE_HI_PATH):
        for ep in json.load(open(DEEPDIVE_HI_PATH, encoding="utf-8")):
            episodes_dd_hi[ep["day"]] = ep

    episodes_dd_en = {}
    if os.path.exists(DEEPDIVE_EN_PATH):
        for ep in json.load(open(DEEPDIVE_EN_PATH, encoding="utf-8")):
            episodes_dd_en[ep["day"]] = ep

    paths = sorted(set(
        glob.glob(os.path.join(POSTED_DIR, "*.json"))
        + glob.glob(os.path.join(POSTED_DIR, "deepdive", "*.json"))
        + glob.glob(os.path.join(POSTED_DIR, "english", "*.json"))
    ))

    records = []
    for path in paths:
        try:
            rec = json.load(open(path, encoding="utf-8"))
        except Exception as e:
            print(f"::warning::Skipping unreadable posted file {path}: {e}", file=sys.stderr)
            continue
        mid = str(rec.get("media_id") or "").strip()
        if not mid:
            continue
        rel_file = os.path.relpath(path, POSTED_DIR).replace("\\", "/")
        fname = os.path.basename(path)
        source = rec.get("source") or rec.get("series") or ("legacy" if fname.startswith("day-00") else "unknown")
        series = _infer_series(rel_file, rec, source)
        day_num = rec.get("day")

        if series == "deepdive_hi":
            ep_obj = episodes_dd_hi.get(day_num) if isinstance(day_num, int) else None
            episode_id = day_num
            module = rec.get("category") or (ep_obj.get("category_label") if ep_obj else "Deep-Dive Hindi")
            cluster = rec.get("cluster") or module_to_cluster(module)
            title = rec.get("topic_hi") or (ep_obj.get("title_hi") if ep_obj else "")
        elif series == "english_deepdive":
            ep_obj = episodes_dd_en.get(day_num) if isinstance(day_num, int) else None
            episode_id = day_num
            module = rec.get("category") or (ep_obj.get("category_label") if ep_obj else "Deep-Dive English")
            cluster = rec.get("cluster") or module_to_cluster(module)
            title = rec.get("topic_en") or (ep_obj.get("title_en") if ep_obj else "")
        else:
            episode_id = rec.get("episode_id") or (day_num if source in ("render_hi", "prerecorded_release", "hindi-batch") else None)
            ep_obj = episodes_hi.get(episode_id) if isinstance(episode_id, int) else None
            module = rec.get("module") or (ep_obj.get("module") if ep_obj else rec.get("pillar") or "Pre-recorded / Legacy")
            cluster = rec.get("cluster") or module_to_cluster(module)
            title = rec.get("title_hi") or (ep_obj.get("title_hi") if ep_obj else rec.get("hook", ""))

        arms = {}
        for k, default_v in DEFAULT_ARMS.items():
            if rec.get(k):
                arms[k] = rec[k]

        records.append({
            "file": rel_file,
            "media_id": mid,
            "permalink": rec.get("permalink", ""),
            "posted_at_utc": rec.get("posted_at_utc", ""),
            "day": day_num,
            "episode_id": episode_id,
            "series": series,
            "source": source,
            "batch": rec.get("batch") or rec.get("release") or "",
            "module": module,
            "cluster": cluster,
            "title_hi": title,
            "arms": arms,
        })
    return records


def compute_deltas(cur: dict, prev: dict) -> dict:
    deltas = {}
    if not prev:
        return deltas
    for k in NUMERIC_DELTA_KEYS:
        if isinstance(cur.get(k), (int, float)) and isinstance(prev.get(k), (int, float)):
            deltas[k] = round(cur[k] - prev[k], 2)
    return deltas


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=DEFAULT_OUT, help="Path to write insights_history.json")
    ap.add_argument("--history-in", default=DEFAULT_OUT, help="Existing history file to merge into")
    ap.add_argument("--dry-run", action="store_true", help="Fetch live insights read-only; only write if --out differs from default")
    a = ap.parse_args()

    today_utc = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d")
    now_iso = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    if os.path.exists(a.history_in):
        history = json.load(open(a.history_in, encoding="utf-8"))
    else:
        history = {"schema_version": 1, "updated_at_utc": now_iso, "reels": {}}

    records = load_posted_records()
    print(f"Found {len(records)} published Reels across all series in posted/ (date={today_utc})", flush=True)

    if not TOKEN:
        print("::warning::IG_ACCESS_TOKEN not set; skipping live Graph API fetch and preserving existing history.", file=sys.stderr)

    fetched_ok = 0
    for rec in records:
        mid = rec["media_id"]
        entry = history["reels"].get(mid) or {
            "media_id": mid,
            "snapshots": [],
        }
        # Refresh metadata from posted/*.json
        entry.update({
            "file": rec["file"],
            "permalink": rec["permalink"],
            "posted_at_utc": rec["posted_at_utc"],
            "day": rec["day"],
            "episode_id": rec["episode_id"],
            "series": rec["series"],
            "source": rec["source"],
            "batch": rec["batch"],
            "module": rec["module"],
            "cluster": rec["cluster"],
            "title_hi": rec["title_hi"],
            "arms": rec["arms"],
        })

        if TOKEN:
            res = fetch_media_insights(mid)
            metrics = res["metrics"]
            if res["media_fields"].get("permalink") and not entry.get("permalink"):
                entry["permalink"] = res["media_fields"]["permalink"]
            if res["media_fields"].get("timestamp") and not entry.get("posted_at_utc"):
                entry["posted_at_utc"] = res["media_fields"]["timestamp"]

            snaps = entry.get("snapshots") or []
            # Find previous snapshot from an earlier date for delta calculation
            prev_snaps = [s for s in snaps if s.get("date_utc") != today_utc]
            prev_metrics = prev_snaps[-1]["metrics"] if prev_snaps else {}
            snap = {
                "date_utc": today_utc,
                "fetched_at_utc": now_iso,
                "metrics": metrics,
                "deltas": compute_deltas(metrics, prev_metrics),
                "skipped_metrics": res["skipped_metrics"],
            }
            # Idempotent per UTC date
            snaps = prev_snaps + [snap]
            entry["snapshots"] = snaps[-90:]  # retain up to 90 daily snapshots per Reel
            entry["latest_metrics"] = metrics
            entry["latest_deltas"] = snap["deltas"]
            entry["last_fetched_utc"] = now_iso
            if metrics:
                fetched_ok += 1

            views_disp = metrics.get("views", metrics.get("plays", "-"))
            print(
                f"  [{rec['file']}] id={mid} | views={views_disp} reach={metrics.get('reach','-')} "
                f"likes={metrics.get('likes','-')} comments={metrics.get('comments','-')} "
                f"shares={metrics.get('shares','-')} saved={metrics.get('saved','-')} "
                f"avg_watch_ms={metrics.get('ig_reels_avg_watch_time','-')} "
                f"(skipped={len(res['skipped_metrics'])})",
                flush=True,
            )

        history["reels"][mid] = entry

    history["updated_at_utc"] = now_iso
    history["total_reels_tracked"] = len(history["reels"])
    history["last_fetch_count"] = fetched_ok

    should_write = (not a.dry_run) or (os.path.abspath(a.out) != os.path.abspath(DEFAULT_OUT))
    if should_write:
        os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
        with open(a.out, "w", encoding="utf-8") as f:
            json.dump(history, f, ensure_ascii=False, indent=2)
        print(f"Saved insights history ({len(history['reels'])} reels, {fetched_ok} live-fetched) -> {a.out}", flush=True)
    else:
        print(f"DRY-RUN: {len(history['reels'])} reels tracked, {fetched_ok} live-fetched (not writing {DEFAULT_OUT})", flush=True)


if __name__ == "__main__":
    main()
