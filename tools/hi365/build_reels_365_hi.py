#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build data/reels_365_hi.json from modular Hindi Vedic astrology curriculum parts."""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)

import part1_intro_bhava_graha as p1
import part2a_planets_in_houses_1 as p2a
import part2b_planets_in_houses_2 as p2b
import part2c_planets_in_houses_3 as p2c
import part3_nakshatra_lagna as p3
import part4_yogas_doshas as p4
import part5_dasha_gochar as p5
import part6_varga_practical as p6

def main():
    items = []
    for mod in (p1, p2a, p2b, p2c, p3, p4, p5, p6):
        part = mod.build()
        items.extend(part)
    items.sort(key=lambda x: x["day"])
    out_path = os.path.join(REPO, "data", "reels_365_hi.json")
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(items, f, ensure_ascii=False, indent=2)
    print(f"Wrote {len(items)} episodes to {out_path} ({os.path.getsize(out_path):,} bytes)")

if __name__ == "__main__":
    main()
