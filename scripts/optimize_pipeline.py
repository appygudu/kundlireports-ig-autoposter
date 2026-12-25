#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Autonomous Daily Self-Improving Optimizer for @kundlireports 365-Day Hindi Reels.

Reads analytics/insights_history.json, posted/*.json, and data/reels_365_hi.json.
1. Scores every published Reel with an age-normalized composite score emphasizing
   saves, shares, watch-time retention, reach/views, comments, and likes.
2. Runs a rolling-window exploration/exploitation bandit update (UCB + softmax
   with a strict 20% exploration floor) across 6 dimensions:
   cluster (curriculum theme), hook_style, visual_preset, caption_style,
   cta_variant, and hashtag_set.
3. Re-ranks upcoming unposted Days 11-365 into schedule_order (preserving
   Days 1-10 untouched and guaranteeing exact 1..365 coverage with 0 duplicates).
4. Saves analytics/performance_state.json and logs daily learnings to
   analytics/improvement_log.md.
"""
import argparse
import collections
import datetime as dt
import glob
import hashlib
import json
import math
import os
import re
import sys

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
DATA_PATH = os.path.join(REPO, "data", "reels_365_hi.json")
POSTED_DIR = os.path.join(REPO, "posted")
DEFAULT_INSIGHTS = os.path.join(REPO, "analytics", "insights_history.json")
DEFAULT_STATE = os.path.join(REPO, "analytics", "performance_state.json")
DEFAULT_LOG = os.path.join(REPO, "analytics", "improvement_log.md")

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from optimizer_presets import (
    CAPTION_STYLES,
    CLUSTER_ORDER,
    CTA_VARIANTS,
    DEFAULT_ARMS,
    HASHTAG_SETS,
    HOOK_STYLES,
    VISUAL_PRESETS,
    module_to_cluster,
)

EXPLORATION_FLOOR = 0.20
ROLLING_WINDOW = 30
RECENCY_DECAY = 0.94
START_DATE = dt.date(2026, 12, 19)
IST = dt.timezone(dt.timedelta(hours=5, minutes=30))


def parse_utc(ts: str):
    if not ts:
        return None
    s = ts.strip().replace("Z", "+00:00")
    try:
        d = dt.datetime.fromisoformat(s)
        if d.tzinfo is None:
            d = d.replace(tzinfo=dt.timezone.utc)
        return d.astimezone(dt.timezone.utc)
    except Exception:
        return None


def compute_reel_raw_score(reel: dict, now_utc: dt.datetime) -> dict:
    """Compute age-normalized composite performance score from live IG metrics."""
    m = reel.get("latest_metrics") or {}
    views = float(m.get("views") or m.get("plays") or 0.0)
    reach = float(m.get("reach") or 0.0)
    likes = float(m.get("likes") or 0.0)
    comments = float(m.get("comments") or 0.0)
    shares = float(m.get("shares") or 0.0)
    saved = float(m.get("saved") or 0.0)
    avg_watch_ms = float(m.get("ig_reels_avg_watch_time") or 0.0)
    avg_watch_s = avg_watch_ms / 1000.0 if avg_watch_ms > 100 else avg_watch_ms

    posted_dt = parse_utc(reel.get("posted_at_utc") or "")
    if posted_dt:
        age_days = max(0.5, (now_utc - posted_dt).total_seconds() / 86400.0)
    else:
        age_days = 2.0

    age_norm = age_days ** 0.55

    eng_points = (saved * 4.5) + (shares * 4.0) + (comments * 2.5) + (likes * 1.0)
    exposure = max(reach, views)
    eng_rate = (eng_points / max(10.0, exposure)) * 100.0 if exposure > 0 else 0.0

    reach_vel = math.log1p(exposure / age_norm) * 12.0
    eng_vel = math.log1p(eng_points / age_norm) * 14.0
    watch_bonus = min(35.0, avg_watch_s * 1.1)

    has_data = (exposure > 0) or (eng_points > 0) or (avg_watch_s > 0)
    raw_score = (reach_vel + eng_vel + min(40.0, eng_rate * 2.2) + watch_bonus) if has_data else 0.0

    return {
        "media_id": reel.get("media_id"),
        "file": reel.get("file", ""),
        "day": reel.get("day"),
        "episode_id": reel.get("episode_id"),
        "series": reel.get("series") or reel.get("source") or "legacy",
        "source": reel.get("source", ""),
        "cluster": reel.get("cluster") or module_to_cluster(reel.get("module", "")),
        "module": reel.get("module", ""),
        "title_hi": reel.get("title_hi", ""),
        "permalink": reel.get("permalink", ""),
        "posted_at_utc": reel.get("posted_at_utc", ""),
        "age_days": round(age_days, 2),
        "views": int(views),
        "reach": int(reach),
        "likes": int(likes),
        "comments": int(comments),
        "shares": int(shares),
        "saved": int(saved),
        "avg_watch_s": round(avg_watch_s, 2),
        "has_data": has_data,
        "raw_score": round(raw_score, 4),
        "arms": reel.get("arms") or {},
    }


def normalize_scores(scored_reels: list):
    with_data = [r for r in scored_reels if r["has_data"]]
    if not with_data:
        for r in scored_reels:
            r["score"] = 50.0
        return
    vals = [r["raw_score"] for r in with_data]
    lo, hi = min(vals), max(vals)
    span = hi - lo
    for r in scored_reels:
        if not r["has_data"]:
            r["score"] = 50.0
        elif span < 1e-6:
            r["score"] = 60.0
        else:
            r["score"] = round(20.0 + 75.0 * ((r["raw_score"] - lo) / span), 2)


def update_bandit_dimension(arm_names: list, observations: list, prior_mean: float = 50.0) -> dict:
    """Rolling-window weighted UCB + Softmax bandit with strict 20% exploration floor."""
    k = len(arm_names)
    stats = {
        a: {"pulls": 0, "weighted_pulls": 0.0, "weighted_sum": 0.0, "mean_score": prior_mean}
        for a in arm_names
    }

    total_pulls = 0
    for rank, (arm, score) in enumerate(observations[:ROLLING_WINDOW]):
        if arm not in stats:
            continue
        w = RECENCY_DECAY ** rank
        stats[arm]["pulls"] += 1
        stats[arm]["weighted_pulls"] += w
        stats[arm]["weighted_sum"] += w * score
        total_pulls += 1

    prior_weight = 1.5
    ucb_vals = {}
    for a in arm_names:
        st = stats[a]
        mean = (prior_weight * prior_mean + st["weighted_sum"]) / (prior_weight + st["weighted_pulls"])
        ucb_bonus = 14.0 * math.sqrt(math.log(total_pulls + 2.0) / (st["pulls"] + 1.0))
        st["mean_score"] = round(mean, 2)
        st["ucb_score"] = round(mean + ucb_bonus, 2)
        ucb_vals[a] = mean + ucb_bonus

    temp = 12.0
    max_u = max(ucb_vals.values())
    exps = {a: math.exp((ucb_vals[a] - max_u) / temp) for a in arm_names}
    sum_exp = sum(exps.values()) or 1.0
    uniform = 1.0 / k

    for a in arm_names:
        exploit_p = exps[a] / sum_exp
        w_final = (1.0 - EXPLORATION_FLOOR) * exploit_p + EXPLORATION_FLOOR * uniform
        stats[a]["weight"] = round(w_final, 4)

    tot_w = sum(stats[a]["weight"] for a in arm_names)
    if tot_w > 0:
        best_a = max(arm_names, key=lambda x: stats[x]["weight"])
        stats[best_a]["weight"] = round(stats[best_a]["weight"] + (1.0 - tot_w), 4)

    return stats


def deterministic_pick(arm_stats: dict, seed_key: str, force_explore: bool = False) -> str:
    arms = list(arm_stats.keys())
    if force_explore:
        min_pulls = min(arm_stats[a]["pulls"] for a in arms)
        candidates = [a for a in arms if arm_stats[a]["pulls"] == min_pulls]
        h = int(hashlib.sha256(seed_key.encode("utf-8")).hexdigest()[:8], 16)
        return candidates[h % len(candidates)]

    h = int(hashlib.sha256(seed_key.encode("utf-8")).hexdigest()[:12], 16)
    u = (h % 1000000) / 1000000.0
    cum = 0.0
    for a in arms:
        cum += arm_stats[a]["weight"]
        if u <= cum:
            return a
    return arms[-1]


def find_posted_hi_episodes() -> tuple:
    posted_slots = {}
    posted_ep_ids = set()
    for path in sorted(glob.glob(os.path.join(POSTED_DIR, "*.json"))):
        try:
            rec = json.load(open(path, encoding="utf-8"))
        except Exception:
            continue
        src = rec.get("source", "")
        fname = os.path.basename(path)
        if src == "render_hi" or fname.startswith("hindi-365-day-"):
            day_slot = rec.get("day")
            ep_id = rec.get("episode_id") or day_slot
            if isinstance(day_slot, int) and 11 <= day_slot <= 365:
                posted_slots[day_slot] = ep_id
            if isinstance(ep_id, int) and 11 <= ep_id <= 365:
                posted_ep_ids.add(ep_id)
    return posted_slots, posted_ep_ids


def build_dynamic_schedule(episodes: list, cluster_stats: dict, posted_slots: dict, posted_ep_ids: set) -> dict:
    """Prioritize unposted Days 11-365 by cluster bandit weights with 20% exploration interleaving."""
    unposted_slots = [d for d in range(11, 366) if d not in posted_slots]
    queues = collections.OrderedDict((c, collections.deque()) for c in CLUSTER_ORDER)

    for ep in sorted(episodes, key=lambda x: x["day"]):
        eid = ep["day"]
        if eid < 11 or eid in posted_ep_ids:
            continue
        c = module_to_cluster(ep["module"])
        if c not in queues:
            queues[c] = collections.deque()
        queues[c].append(eid)

    ranked_clusters = sorted(
        [c for c in queues if queues[c]],
        key=lambda c: (-cluster_stats.get(c, {}).get("weight", 0.0), CLUSTER_ORDER.index(c) if c in CLUSTER_ORDER else 99),
    )

    assigned = {}
    picks_per_cluster = collections.Counter()

    for idx, slot in enumerate(unposted_slots):
        active = [c for c in ranked_clusters if queues[c]]
        if not active:
            break
        if idx % 5 == 4:
            chosen = min(active, key=lambda c: (picks_per_cluster[c], active.index(c)))
        else:
            tot_w = sum(cluster_stats.get(c, {}).get("weight", 0.1) for c in active) or 1.0
            total_picked = sum(picks_per_cluster[c] for c in active) + 1
            chosen = max(
                active,
                key=lambda c: (cluster_stats.get(c, {}).get("weight", 0.1) / tot_w) - (picks_per_cluster[c] / total_picked),
            )
        eid = queues[chosen].popleft()
        assigned[str(slot)] = eid
        picks_per_cluster[chosen] += 1

    upcoming_ids = list(assigned.values())
    assert len(upcoming_ids) == len(set(upcoming_ids)), "INVARIANT FAILED: duplicate episode_id in schedule_order"
    assert posted_ep_ids.isdisjoint(set(upcoming_ids)), "INVARIANT FAILED: already-posted episode re-scheduled"
    full_set = posted_ep_ids | set(upcoming_ids)
    expected_set = set(range(11, 366))
    assert full_set == expected_set, f"INVARIANT FAILED: coverage mismatch (missing={len(expected_set - full_set)}, extra={len(full_set - expected_set)})"
    assert all(11 <= int(k) <= 365 for k in assigned), "INVARIANT FAILED: Day 1-10 slot touched"
    return assigned


def update_improvement_log(log_path: str, today_utc: str, summary: dict):
    header = "# @kundlireports Autonomous Daily Self-Improvement Log\n\n"
    if os.path.exists(log_path):
        existing = open(log_path, encoding="utf-8").read()
        if not existing.startswith("# "):
            existing = header + existing
    else:
        existing = header

    tr = summary.get("top_reel")
    br = summary.get("bottom_reel")
    top_str = (
        f"`{tr['file']}` (score `{tr['score']}`, views={tr['views']}, reach={tr['reach']}, saves={tr['saved']}, shares={tr['shares']})"
        if tr else "None yet"
    )
    bot_str = (
        f"`{br['file']}` (score `{br['score']}`, views={br['views']}, reach={br['reach']})"
        if br else "None yet"
    )
    na = summary["next_arms"]
    sb = summary.get("series_breakdown") or {}
    sb_parts = [
        f"`{s}`: {v['count']} reels (likes={v['total_likes']}, comments={v['total_comments']}, saves={v['total_saved']}, shares={v['total_shares']})"
        for s, v in sb.items()
    ]
    sb_line = " | ".join(sb_parts) if sb_parts else "None yet"
    block = (
        f"## {today_utc} (UTC)\n"
        f"- **Reels analyzed:** {summary['reels_analyzed']} ({summary['reels_with_metrics']} with live IG metrics)\n"
        f"- **Series breakdown:** {sb_line}\n"
        f"- **Top performer:** {top_str}\n"
        f"- **Lowest performer:** {bot_str}\n"
        f"- **Leading curriculum cluster:** `{summary['top_cluster']}` (weight `{summary['top_cluster_weight']:.2%}`)\n"
        f"- **Next adaptive render (Day {summary['next_day']} -> Episode {summary['next_episode_id']}: {summary['next_title_hi']}):** "
        f"hook=`{na['hook_style']}`, visual=`{na['visual_preset']}`, "
        f"caption=`{na['caption_style']}`, cta=`{na['cta_variant']}`, "
        f"hashtags=`{na['hashtag_set']}` (explore_slot=`{summary['next_is_explore']}`)\n"
        f"- **Coverage invariant:** 355/355 Days 11-365 verified unique (Days 1-10 pre-recorded release untouched).\n"
    )

    pattern = rf"## {re.escape(today_utc)} \(UTC\)\n.*?(?=\n## |\Z)"
    if re.search(pattern, existing, flags=re.S):
        updated = re.sub(pattern, block.rstrip(), existing, count=1, flags=re.S) + "\n"
    else:
        updated = existing.rstrip() + "\n\n" + block

    os.makedirs(os.path.dirname(os.path.abspath(log_path)), exist_ok=True)
    with open(log_path, "w", encoding="utf-8") as f:
        f.write(updated)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--insights", default=DEFAULT_INSIGHTS)
    ap.add_argument("--state-out", default=DEFAULT_STATE)
    ap.add_argument("--log-out", default=DEFAULT_LOG)
    ap.add_argument("--dry-run", action="store_true", help="Compute & validate; only write if output paths are custom")
    a = ap.parse_args()

    now_utc = dt.datetime.now(dt.timezone.utc)
    today_utc = now_utc.strftime("%Y-%m-%d")
    today_ist = dt.datetime.now(IST).date()

    episodes = json.load(open(DATA_PATH, encoding="utf-8"))
    ep_by_id = {ep["day"]: ep for ep in episodes}

    if os.path.exists(a.insights):
        history = json.load(open(a.insights, encoding="utf-8"))
    else:
        history = {"reels": {}}

    scored = [compute_reel_raw_score(r, now_utc) for r in (history.get("reels") or {}).values()]
    scored.sort(key=lambda r: r.get("posted_at_utc") or "", reverse=True)
    normalize_scores(scored)

    with_metrics = [r for r in scored if r["has_data"]]
    ranked_by_score = sorted(with_metrics, key=lambda r: r["score"], reverse=True)
    top_reel = ranked_by_score[0] if ranked_by_score else None
    bottom_reel = ranked_by_score[-1] if len(ranked_by_score) > 1 else None

    cluster_obs = [(r["cluster"], r["score"]) for r in with_metrics if r["cluster"] in CLUSTER_ORDER]
    hook_obs = [(r["arms"].get("hook_style"), r["score"]) for r in with_metrics if r["arms"].get("hook_style")]
    visual_obs = [(r["arms"].get("visual_preset"), r["score"]) for r in with_metrics if r["arms"].get("visual_preset")]
    caption_obs = [(r["arms"].get("caption_style"), r["score"]) for r in with_metrics if r["arms"].get("caption_style")]
    cta_obs = [(r["arms"].get("cta_variant"), r["score"]) for r in with_metrics if r["arms"].get("cta_variant")]
    hashtag_obs = [(r["arms"].get("hashtag_set"), r["score"]) for r in with_metrics if r["arms"].get("hashtag_set")]

    bandits = {
        "cluster": update_bandit_dimension(CLUSTER_ORDER, cluster_obs),
        "hook_style": update_bandit_dimension(list(HOOK_STYLES.keys()), hook_obs),
        "visual_preset": update_bandit_dimension(list(VISUAL_PRESETS.keys()), visual_obs),
        "caption_style": update_bandit_dimension(list(CAPTION_STYLES.keys()), caption_obs),
        "cta_variant": update_bandit_dimension(list(CTA_VARIANTS.keys()), cta_obs),
        "hashtag_set": update_bandit_dimension(list(HASHTAG_SETS.keys()), hashtag_obs),
    }

    posted_slots, posted_ep_ids = find_posted_hi_episodes()
    schedule_order = build_dynamic_schedule(episodes, bandits["cluster"], posted_slots, posted_ep_ids)

    today_day = max(11, 1 + (today_ist - START_DATE).days)
    upcoming_arms = {}
    for slot_str in sorted(schedule_order.keys(), key=int)[:30]:
        slot_num = int(slot_str)
        is_explore = (slot_num % 5 == 0)
        upcoming_arms[slot_str] = {
            "hook_style": deterministic_pick(bandits["hook_style"], f"{today_utc}:{slot_num}:hook", is_explore),
            "visual_preset": deterministic_pick(bandits["visual_preset"], f"{today_utc}:{slot_num}:visual", is_explore),
            "caption_style": deterministic_pick(bandits["caption_style"], f"{today_utc}:{slot_num}:caption", is_explore),
            "cta_variant": deterministic_pick(bandits["cta_variant"], f"{today_utc}:{slot_num}:cta", is_explore),
            "hashtag_set": deterministic_pick(bandits["hashtag_set"], f"{today_utc}:{slot_num}:hash", is_explore),
            "explore_slot": is_explore,
        }

    next_day = next((int(k) for k in sorted(schedule_order.keys(), key=int) if int(k) >= today_day), 11)
    next_ep_id = schedule_order.get(str(next_day), next_day)
    next_arms = upcoming_arms.get(str(next_day), dict(DEFAULT_ARMS, explore_slot=False))
    top_cluster = max(CLUSTER_ORDER, key=lambda c: bandits["cluster"][c]["weight"])

    series_breakdown = {}
    for r in scored:
        s = r.get("series") or "legacy"
        b = series_breakdown.setdefault(s, {
            "count": 0, "with_metrics": 0, "total_views": 0, "total_reach": 0,
            "total_likes": 0, "total_comments": 0, "total_saved": 0, "total_shares": 0,
            "avg_score": 0.0, "_score_sum": 0.0,
        })
        b["count"] += 1
        if r["has_data"]:
            b["with_metrics"] += 1
            b["_score_sum"] += r["score"]
        b["total_views"] += r["views"]
        b["total_reach"] += r["reach"]
        b["total_likes"] += r["likes"]
        b["total_comments"] += r["comments"]
        b["total_saved"] += r["saved"]
        b["total_shares"] += r["shares"]
    for s, b in series_breakdown.items():
        b["avg_score"] = round(b["_score_sum"] / b["with_metrics"], 2) if b["with_metrics"] else 0.0
        del b["_score_sum"]

    state = {
        "schema_version": 1,
        "updated_at_utc": now_utc.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "date_utc": today_utc,
        "config": {
            "exploration_floor": EXPLORATION_FLOOR,
            "rolling_window": ROLLING_WINDOW,
            "recency_decay": RECENCY_DECAY,
        },
        "summary": {
            "reels_analyzed": len(scored),
            "reels_with_metrics": len(with_metrics),
            "series_breakdown": series_breakdown,
            "top_cluster": top_cluster,
            "top_cluster_weight": bandits["cluster"][top_cluster]["weight"],
            "next_day": next_day,
            "next_episode_id": next_ep_id,
            "next_title_hi": ep_by_id[next_ep_id]["title_hi"],
            "next_arms": {k: next_arms[k] for k in DEFAULT_ARMS},
            "next_is_explore": bool(next_arms.get("explore_slot")),
            "posted_render_hi_count": len(posted_ep_ids),
            "upcoming_render_hi_count": len(schedule_order),
        },
        "bandits": bandits,
        "upcoming_arms": upcoming_arms,
        "posted_episode_ids": sorted(posted_ep_ids),
        "schedule_order": schedule_order,
        "scored_reels": scored[:50],
    }

    print(
        f"OPTIMIZER: analyzed={len(scored)} (with_metrics={len(with_metrics)}) | "
        f"top_cluster={top_cluster} ({bandits['cluster'][top_cluster]['weight']:.2%}) | "
        f"next Day {next_day} -> Ep {next_ep_id} ({ep_by_id[next_ep_id]['title_hi']}) | "
        f"arms={state['summary']['next_arms']}",
        flush=True,
    )

    write_state = (not a.dry_run) or (os.path.abspath(a.state_out) != os.path.abspath(DEFAULT_STATE))
    write_log = (not a.dry_run) or (os.path.abspath(a.log_out) != os.path.abspath(DEFAULT_LOG))

    if write_state:
        os.makedirs(os.path.dirname(os.path.abspath(a.state_out)), exist_ok=True)
        with open(a.state_out, "w", encoding="utf-8") as f:
            json.dump(state, f, ensure_ascii=False, indent=2)
        print(f"Saved performance state -> {a.state_out}", flush=True)

    if write_log:
        log_summary = dict(state["summary"], top_reel=top_reel, bottom_reel=bottom_reel)
        update_improvement_log(a.log_out, today_utc, log_summary)
        print(f"Updated improvement log -> {a.log_out}", flush=True)


if __name__ == "__main__":
    main()
