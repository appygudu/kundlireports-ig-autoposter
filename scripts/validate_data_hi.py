#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Strict validator for data/reels_365_hi.json."""
import collections
import datetime as dt
import json
import os
import re
import sys

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
DATA_PATH = os.path.join(REPO, "data", "reels_365_hi.json")

FORBIDDEN = [
    "apoorva", "sharma", "appyguru", "uber", "junglee",
    "adfactors", "krishnomics", "certified", "10,000+", "lakh", "million",
]

VALID_THEMES = {
    "shani_obsidian", "guru_gold", "surya_solar", "chandra_silver",
    "mangal_crimson", "rahu_indigo", "shukra_rose", "budh_emerald",
    "ketu_amber", "vedic_cosmic",
}

def main():
    raw = open(DATA_PATH, encoding="utf-8").read()
    low = raw.lower()
    errors = []

    for term in FORBIDDEN:
        if term in low:
            errors.append(f"FORBIDDEN term found in JSON: {term!r}")

    data = json.loads(raw)
    if len(data) != 365:
        errors.append(f"Expected 365 episodes, got {len(data)}")

    start = dt.date(2026, 12, 19)
    seen_days = set()
    seen_titles = set()
    seen_vos = set()
    mod_counts = collections.Counter()
    wc_list = []

    for idx, ep in enumerate(data, 1):
        d = ep.get("day")
        if d != idx:
            errors.append(f"Index {idx} has day={d}")
        if d in seen_days:
            errors.append(f"Duplicate day={d}")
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

        # Check plain 'लग्न' without halant or matra in voiceover_hi
        if "लग्न्" in vo:
            errors.append(f"Day {d}: legacy 'लग्न्' in voiceover_hi (use 'लग्\u200cन')")
        if re.search(r"लग्न(?!\u200c)", vo):
            errors.append(f"Day {d}: 'लग्न' without ZWNJ in voiceover_hi (use 'लग्\u200cन')")
        if "\u200c" in vo.replace("लग्\u200cन", ""):
            errors.append(f"Day {d}: stray ZWNJ outside 'लग्\u200cन' in voiceover_hi")
        for fld in ("title_hi", "subtitle_hi", "hook_hi", "caption_ig"):
            if "\u200c" in ep.get(fld, "") or "लग्न्" in ep.get(fld, ""):
                errors.append(f"Day {d}: {fld} must show clean 'लग्न'")
        for c in ep.get("captions_hi") or []:
            if "\u200c" in c or "लग्न्" in c:
                errors.append(f"Day {d}: caption chunk must show clean 'लग्न': {c!r}")

        wc = len(vo.split())
        wc_list.append(wc)
        if d > 10 and (wc < 50 or wc > 115):
            errors.append(f"Day {d}: voiceover_hi word count {wc} outside 50..115")

        caps = ep.get("captions_hi") or []
        if not (5 <= len(caps) <= 10):
            errors.append(f"Day {d}: captions_hi count={len(caps)} outside 5..10")

        cap_ig = ep.get("caption_ig", "").strip()
        if not cap_ig:
            errors.append(f"Day {d}: empty caption_ig")
        if len(cap_ig) > 2200:
            errors.append(f"Day {d}: caption_ig too long ({len(cap_ig)})")
        if cap_ig.count("#") > 30:
            errors.append(f"Day {d}: too many hashtags ({cap_ig.count('#')})")

        mod_counts[ep.get("module", "?")] += 1

    print(f"Total episodes: {len(data)}")
    print(f"Date range: {data[0]['date']} .. {data[-1]['date']}")
    print(f"Voiceover word count: min={min(wc_list)}, avg={sum(wc_list)/len(wc_list):.1f}, max={max(wc_list)}")
    print("Modules:")
    for k, v in mod_counts.items():
        print(f"  - {k}: {v}")
    if errors:
        print(f"\nFAILED with {len(errors)} errors:")
        for e in errors[:30]:
            print("  ERROR:", e)
        sys.exit(1)
    print("\nVALIDATION PASSED: 365/365 episodes clean, 0 forbidden terms, 0 Latin/digit chars in voiceover_hi, lagna TTS form = लग्\\u200cन!")

if __name__ == "__main__":
    main()
