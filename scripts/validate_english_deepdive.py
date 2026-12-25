#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Validate data/deepdive_365_en.json (365-day English Vedic Astrology & Numerology deep-dive series)."""
import datetime as dt
import json
import os
import sys

REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
PATH = os.path.join(REPO, "data", "deepdive_365_en.json")
START = dt.date(2026, 12, 26)
FORBIDDEN = [
    "apoorva", "sharma", "appyguru", "uber", "junglee",
    "adfactors", "krishnomics", "certified", "kundlireports.com/hi",
]
EXPECTED = {
    "bhava": 12, "graha": 9, "lagna": 12, "moon": 12, "sun": 12, "nakshatra": 27,
    "mulank": 9, "bhagyank": 9, "master": 3, "birthdate": 31, "loshu": 18, "compat": 8,
    "career_num": 8, "planet_house": 108, "yoga": 18, "dasha": 9, "sadesati": 7, "manglik": 4,
    "axis": 7, "life": 18, "samudrika": 15, "fundamentals": 9,
}


def main():
    errors = []
    data = json.load(open(PATH, encoding="utf-8"))
    if len(data) != 365:
        errors.append(f"expected 365 entries, got {len(data)}")
    if [x.get("day") for x in data] != list(range(1, 366)):
        errors.append("days are not exactly 1..365 in order")
    for field in ("topic_en", "voiceover_en", "caption_ig", "hook_en"):
        vals = [x.get(field, "").strip() for x in data]
        if len(set(vals)) != len(vals):
            errors.append(f"duplicate {field} values ({len(vals) - len(set(vals))} dupes)")

    cats = {}
    wcs = []
    for x in data:
        d = x.get("day")
        cats[x.get("category")] = cats.get(x.get("category"), 0) + 1
        if x.get("date") != (START + dt.timedelta(days=d - 1)).isoformat():
            errors.append(f"day {d}: wrong date {x.get('date')}")
        ins = x.get("insights_en") or []
        hdrs = x.get("card_headers_en") or []
        if len(ins) != 6:
            errors.append(f"day {d}: expected 6 insights, got {len(ins)}")
        if len(hdrs) != 6:
            errors.append(f"day {d}: expected 6 card headers, got {len(hdrs)}")
        vo = (x.get("voiceover_en") or "").strip()
        wc = len(vo.split())
        wcs.append(wc)
        if not (230 <= wc <= 295):
            errors.append(f"day {d} ({x.get('topic_en')}): word count {wc} outside 230..295")
        if "kundlireports.com" not in vo.lower():
            errors.append(f"day {d}: voiceover missing kundlireports.com")
        cap = x.get("caption_ig", "")
        if "kundlireports.com" not in cap.lower():
            errors.append(f"day {d}: caption_ig missing kundlireports.com")
        if "ai-generated" not in cap.lower():
            errors.append(f"day {d}: caption_ig missing AI-generated disclosure")
        if len(cap) > 2200 or cap.count("#") > 30:
            errors.append(f"day {d}: caption_ig too long ({len(cap)}) / too many hashtags ({cap.count('#')})")
        blob = json.dumps(x, ensure_ascii=False).lower()
        for t in FORBIDDEN:
            if t in blob:
                errors.append(f"day {d}: forbidden term {t!r}")

    if cats != EXPECTED:
        errors.append(f"category breakdown mismatch: {cats}")
    if errors:
        print("ENGLISH DEEP-DIVE VALIDATION FAILED")
        for e in errors[:50]:
            print(" -", e)
        sys.exit(1)
    print(f"ENGLISH DEEP-DIVE VALIDATION OK: 365/365 unique episodes, "
          f"words {min(wcs)}..{max(wcs)} (median {sorted(wcs)[182]}), "
          f"6 insight cards each, kundlireports.com present, 0 forbidden terms, 0 /hi links")


if __name__ == "__main__":
    main()
