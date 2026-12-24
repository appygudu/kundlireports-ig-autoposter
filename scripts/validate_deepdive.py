#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Validate data/deepdive_365_hi.json (365-day informative Hindi deep-dive Reel series)."""
import datetime as dt
import json
import os
import re
import sys

REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
PATH = os.path.join(REPO, "data", "deepdive_365_hi.json")
START = dt.date(2026, 12, 25)
DEV_ALLOWED = re.compile(r"^[\u0900-\u097F•\s।?!,;:\-–—‘’“”'\"()]+$")
FORBIDDEN = ["apoorva", "sharma", "appyguru", "uber", "junglee", "adfactors", "krishnomics", "certified"]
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
    for field in ("topic_hi", "voiceover_hi", "caption_ig", "hook_hi"):
        vals = [x.get(field, "").strip() for x in data]
        if len(set(vals)) != len(vals):
            errors.append(f"duplicate {field} values")
    cats = {}
    for x in data:
        d = x.get("day")
        cats[x.get("category")] = cats.get(x.get("category"), 0) + 1
        if x.get("date") != (START + dt.timedelta(days=d - 1)).isoformat():
            errors.append(f"day {d}: wrong date {x.get('date')}")
        for field in ("topic_hi", "hook_hi", "voiceover_hi", "closing_hi", "series_hi"):
            s = (x.get(field) or "").strip()
            if not s:
                errors.append(f"day {d}: empty {field}")
            elif not DEV_ALLOWED.match(s):
                bad = sorted(set(ch for ch in s if not DEV_ALLOWED.match(ch)))
                errors.append(f"day {d}: {field} not pure Devanagari: {bad[:8]}")
        ins = x.get("insights_hi") or []
        if not (6 <= len(ins) <= 8):
            errors.append(f"day {d}: expected 6-8 insights, got {len(ins)}")
        hdrs = x.get("card_headers_hi") or []
        if hdrs and len(hdrs) != len(ins):
            errors.append(f"day {d}: card_headers_hi count {len(hdrs)} != insights {len(ins)}")
        for h in hdrs:
            if not h.strip() or not DEV_ALLOWED.match(h):
                errors.append(f"day {d}: card_header invalid: {h!r}")
        wc = len((x.get("voiceover_hi") or "").split())
        if not (205 <= wc <= 320):
            errors.append(f"day {d}: voiceover_hi word count {wc} outside 205..320 (1-2 min target)")
        for s in ins + (x.get("captions_hi") or []):
            if not s.strip() or not DEV_ALLOWED.match(s):
                errors.append(f"day {d}: insight/caption empty or not pure Devanagari: {s[:40]!r}")
        if "कुंडली रिपोर्ट्स डॉट कॉम" not in x.get("voiceover_hi", ""):
            errors.append(f"day {d}: voiceover closing does not mention kundlireports (spoken)")
        cap = x.get("caption_ig", "")
        if "kundlireports.com" not in cap:
            errors.append(f"day {d}: caption_ig missing kundlireports.com")
        if len(cap) > 2200 or cap.count("#") > 30:
            errors.append(f"day {d}: caption_ig too long / too many hashtags")
        blob = json.dumps(x, ensure_ascii=False).lower()
        if "kundlireports.com/hi" in blob:
            errors.append(f"day {d}: contains kundlireports.com/hi")
        for t in FORBIDDEN:
            if t in blob:
                errors.append(f"day {d}: forbidden term {t!r}")
    if cats != EXPECTED:
        errors.append(f"category breakdown mismatch: {cats}")
    if errors:
        print("DEEP-DIVE VALIDATION FAILED")
        for e in errors[:50]:
            print(" -", e)
        sys.exit(1)
    print(f"DEEP-DIVE VALIDATION OK: {len(data)} unique entries, pure Devanagari scripts, kundlireports.com present, zero kundlireports.com/hi")
    for k, v in sorted(cats.items(), key=lambda kv: -kv[1]):
        print(f"  {k:14s} {v}")


if __name__ == "__main__":
    main()
