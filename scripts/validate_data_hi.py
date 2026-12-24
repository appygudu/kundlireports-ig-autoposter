#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Strict validator for data/reels_365_hi.json, optimizer presets, and performance_state.json."""
import argparse
import collections
import datetime as dt
import json
import os
import re
import sys

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
DATA_PATH = os.path.join(REPO, "data", "reels_365_hi.json")
DEFAULT_STATE = os.path.join(REPO, "analytics", "performance_state.json")

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from optimizer_presets import (
    CAPTION_STYLES,
    CLUSTER_ORDER,
    CTA_VARIANTS,
    FORBIDDEN_TERMS,
    HASHTAG_SETS,
    HOOK_STYLES,
    VISUAL_PRESETS,
    assert_guardrails,
    normalize_tts_hi,
)

VALID_THEMES = {
    "shani_obsidian", "guru_gold", "surya_solar", "chandra_silver",
    "mangal_crimson", "rahu_indigo", "shukra_rose", "budh_emerald",
    "ketu_amber", "vedic_cosmic",
}


def validate_presets(errors: list):
    for name, cfg in HOOK_STYLES.items():
        pfx = cfg.get("tts_prefix", "")
        if pfx:
            try:
                assert_guardrails(normalize_tts_hi(pfx), [cfg.get("visual_badge", "")])
            except ValueError as e:
                errors.append(f"HOOK_STYLES[{name}]: {e}")
    for name, cfg in CTA_VARIANTS.items():
        try:
            assert_guardrails(normalize_tts_hi(cfg["tts_line"]), [], cfg["ig_line"])
        except ValueError as e:
            errors.append(f"CTA_VARIANTS[{name}]: {e}")
        if "kundlireports.com" not in cfg["ig_line"]:
            errors.append(f"CTA_VARIANTS[{name}]: ig_line missing kundlireports.com")
    for name, cfg in CAPTION_STYLES.items():
        low = (cfg.get("prompt_line") or "").lower()
        for t in FORBIDDEN_TERMS:
            if t in low:
                errors.append(f"CAPTION_STYLES[{name}]: forbidden term {t!r}")
    for name, tags in HASHTAG_SETS.items():
        if not tags or len(tags) > 15:
            errors.append(f"HASHTAG_SETS[{name}]: invalid tag count {len(tags)}")
        for tag in tags:
            if not tag.startswith("#"):
                errors.append(f"HASHTAG_SETS[{name}]: tag missing #: {tag!r}")
            for t in FORBIDDEN_TERMS:
                if t in tag.lower():
                    errors.append(f"HASHTAG_SETS[{name}]: forbidden term {t!r}")
    if len(VISUAL_PRESETS) < 2:
        errors.append("VISUAL_PRESETS: must have at least 2 presets")


def validate_state(state_path: str, errors: list):
    if not os.path.exists(state_path):
        return
    raw = open(state_path, encoding="utf-8").read()
    low = raw.lower()
    for term in FORBIDDEN_TERMS:
        if term in low:
            errors.append(f"performance_state.json: forbidden term {term!r}")
    st = json.loads(raw)
    sched = st.get("schedule_order") or {}
    posted_ids = set(st.get("posted_episode_ids") or [])
    upcoming_ids = list(sched.values())

    if len(upcoming_ids) != len(set(upcoming_ids)):
        errors.append("performance_state.json: duplicate episode_id in schedule_order")
    if not posted_ids.isdisjoint(set(upcoming_ids)):
        errors.append("performance_state.json: already-posted episode re-scheduled")
    if (posted_ids | set(upcoming_ids)) != set(range(11, 366)):
        errors.append(f"performance_state.json: Days 11-365 coverage mismatch (got {len(posted_ids | set(upcoming_ids))})")
    for k in sched:
        if not (11 <= int(k) <= 365):
            errors.append(f"performance_state.json: slot {k} outside 11..365 (Days 1-10 must be untouched)")
    bandits = st.get("bandits") or {}
    for dim in ("cluster", "hook_style", "visual_preset", "caption_style", "cta_variant", "hashtag_set"):
        if dim not in bandits:
            errors.append(f"performance_state.json: missing bandit dimension {dim}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--state", default=DEFAULT_STATE, help="Optional performance_state.json path to validate")
    a = ap.parse_args()

    raw = open(DATA_PATH, encoding="utf-8").read()
    low = raw.lower()
    errors = []

    for term in FORBIDDEN_TERMS:
        if term in low:
            errors.append(f"FORBIDDEN term found in JSON: {term!r}")

    data = json.loads(raw)
    if len(data) != 365:
        errors.append(f"Expected 365 episodes, got {len(data)}")

    start = dt.date(2026, 12, 19)
    seen_days, seen_titles, seen_vos = set(), set(), set()
    mod_counts = collections.Counter()
    wc_list = []

    for idx, ep in enumerate(data, 1):
        d = ep.get("day")
        if d != idx or d in seen_days:
            errors.append(f"Index {idx} has invalid/duplicate day={d}")
        seen_days.add(d)

        exp_date = (start + dt.timedelta(days=idx - 1)).isoformat()
        if ep.get("date") != exp_date:
            errors.append(f"Day {d}: expected date {exp_date}, got {ep.get('date')}")

        if d <= 10:
            if ep.get("source") != "prerecorded_release" or ep.get("release_tag") != "hindi-vfx-dec19-28":
                errors.append(f"Day {d}: bad prerecorded source/release_tag")
        else:
            if ep.get("source") != "render_hi":
                errors.append(f"Day {d}: expected source='render_hi', got {ep.get('source')}")

        if ep.get("theme") not in VALID_THEMES:
            errors.append(f"Day {d}: invalid theme {ep.get('theme')}")

        t = ep.get("title_hi", "").strip()
        if not t or t in seen_titles:
            errors.append(f"Day {d}: empty or duplicate title_hi: {t!r}")
        seen_titles.add(t)

        vo = ep.get("voiceover_hi", "").strip()
        if not vo or vo in seen_vos:
            errors.append(f"Day {d}: empty or duplicate voiceover_hi")
        seen_vos.add(vo)

        bad_chars = re.findall(r"[A-Za-z0-9०-९]", vo)
        if bad_chars:
            errors.append(f"Day {d}: forbidden Latin/digit chars in voiceover_hi: {bad_chars[:10]}")
        if "लग्न्" in vo:
            errors.append(f"Day {d}: legacy 'लग्न्' in voiceover_hi (use 'लग्\\u200cन')")
        if re.search(r"लग्न(?!\u200c)", vo):
            errors.append(f"Day {d}: 'लग्न' without ZWNJ in voiceover_hi (use 'लग्\\u200cन')")
        if "\u200c" in vo.replace("लग्\u200cन", ""):
            errors.append(f"Day {d}: stray ZWNJ outside 'लग्\\u200cन' in voiceover_hi")
        for fld in ("title_hi", "subtitle_hi", "hook_hi", "caption_ig"):
            if "\u200c" in ep.get(fld, "") or "लग्न्" in ep.get(fld, ""):
                errors.append(f"Day {d}: {fld} must show clean 'लग्न'")
        for c in ep.get("captions_hi") or []:
            if "\u200c" in c or "लग्न्" in c:
                errors.append(f"Day {d}: caption chunk must show clean 'लग्न': {c!r}")

        wc = len(vo.split())
        wc_list.append(wc)
        if d > 10 and (wc < 205 or wc > 320):
            errors.append(f"Day {d}: voiceover_hi word count {wc} outside 205..320 (1-2 min target)")

        caps = ep.get("captions_hi") or []
        if d <= 10:
            if not (5 <= len(caps) <= 10):
                errors.append(f"Day {d}: captions_hi count={len(caps)} outside 5..10")
        else:
            if not (15 <= len(caps) <= 45):
                errors.append(f"Day {d}: captions_hi count={len(caps)} outside 15..45")

        cap_ig = ep.get("caption_ig", "").strip()
        if not cap_ig or len(cap_ig) > 2200 or cap_ig.count("#") > 30:
            errors.append(f"Day {d}: invalid caption_ig")

        mod_counts[ep.get("module", "?")] += 1

    validate_presets(errors)
    validate_state(a.state, errors)

    print(f"Total episodes: {len(data)} | Date range: {data[0]['date']} .. {data[-1]['date']}")
    print(f"Voiceover word count: min={min(wc_list)}, avg={sum(wc_list)/len(wc_list):.1f}, max={max(wc_list)}")
    print(f"Presets validated: hooks={len(HOOK_STYLES)}, visuals={len(VISUAL_PRESETS)}, captions={len(CAPTION_STYLES)}, ctas={len(CTA_VARIANTS)}, hashtags={len(HASHTAG_SETS)}")
    if os.path.exists(a.state):
        print(f"Performance state validated: {a.state}")
    if errors:
        print(f"\nFAILED with {len(errors)} errors:")
        for e in errors[:30]:
            print("  ERROR:", e)
        sys.exit(1)
    print("\nVALIDATION PASSED: 365/365 episodes + presets + state invariants clean, 0 forbidden terms, 0 Latin/digit chars in voiceover_hi, lagna TTS form = लग्\\u200cन!")


if __name__ == "__main__":
    main()
