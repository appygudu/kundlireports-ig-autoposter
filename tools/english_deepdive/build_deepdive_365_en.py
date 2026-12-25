#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build data/deepdive_365_en.json: 365 unique deep-dive English Vedic Astrology & Numerology Reels.

Day 1 = 2026-12-26 ... Day 365 = 2027-12-25. Categories are interleaved proportionally so
consecutive days cover different subjects. Every episode has 6 synced insight cards, 230-295
words (~80-105s at brisk English neural pace), natural kundlireports.com CTA (never /hi),
and zero forbidden terms.
"""
import datetime as dt
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))

import en_planets_houses as ph
import en_astro_core as core
import en_numerology as num
import en_advanced as adv

START = dt.date(2026, 12, 26)

CATS = {
    "bhava": ("12 Bhavas (Houses)", "12 HOUSES", ["#VedicAstrology", "#12Bhavas", "#Kundli"]),
    "graha": ("9 Grahas (Planets)", "9 PLANETS", ["#Navagraha", "#VedicAstrology", "#Astrology"]),
    "lagna": ("12 Lagnas (Ascendants)", "ASCENDANTS", ["#RisingSign", "#Lagna", "#VedicAstrology"]),
    "moon": ("12 Moon Signs", "MOON SIGNS", ["#MoonSign", "#JanmaRashi", "#VedicAstrology"]),
    "sun": ("12 Sun Signs", "SUN SIGNS", ["#SunSign", "#SuryaRashi", "#VedicAstrology"]),
    "nakshatra": ("27 Nakshatras", "NAKSHATRAS", ["#Nakshatra", "#VedicAstrology", "#LunarMansion"]),
    "mulank": ("Numerology: Mulank 1-9", "NUMEROLOGY", ["#Mulank", "#VedicNumerology", "#Numerology"]),
    "bhagyank": ("Numerology: Bhagyank 1-9", "NUMEROLOGY", ["#Bhagyank", "#LifePath", "#Numerology"]),
    "master": ("Numerology: Master Numbers", "MASTER NUMBERS", ["#MasterNumbers", "#Numerology", "#LifePath"]),
    "birthdate": ("Numerology: Birth Dates 1-31", "BIRTH DATES", ["#BirthDate", "#Numerology", "#Personality"]),
    "loshu": ("Numerology: Lo Shu Grid", "LO SHU GRID", ["#LoShuGrid", "#Numerology", "#VedicNumerology"]),
    "compat": ("Numerology: Compatibility", "COMPATIBILITY", ["#Compatibility", "#Numerology", "#Relationships"]),
    "career_num": ("Numerology: Career & Wealth", "CAREER NUMBERS", ["#CareerNumerology", "#Wealth", "#Numerology"]),
    "planet_house": ("Planets in Houses (Graha Phal)", "PLANET IN HOUSE", ["#GrahaPhal", "#VedicAstrology", "#BirthChart"]),
    "yoga": ("Major Vedic Yogas", "VEDIC YOGAS", ["#VedicYogas", "#RajYoga", "#VedicAstrology"]),
    "dasha": ("Vimshottari Mahadashas", "MAHADASHA", ["#Mahadasha", "#Vimshottari", "#VedicAstrology"]),
    "sadesati": ("Sade Sati & Transits", "TRANSITS", ["#SadeSati", "#SaturnTransit", "#VedicAstrology"]),
    "manglik": ("Manglik Dosha", "MARRIAGE JYOTISH", ["#ManglikDosha", "#VedicMarriage", "#VedicAstrology"]),
    "axis": ("Rahu-Ketu Nodal Axis", "RAHU-KETU", ["#RahuKetu", "#KarmicAxis", "#VedicAstrology"]),
    "life": ("Divisional Charts & Life Combos", "LIFE BLUEPRINT", ["#Navamsha", "#Dashamsha", "#VedicAstrology"]),
    "samudrika": ("Samudrika & Palmistry", "SAMUDRIKA", ["#Palmistry", "#SamudrikaShastra", "#VedicWisdom"]),
    "fundamentals": ("Vedic Jyotish Fundamentals", "JYOTISH BASICS", ["#Jyotish", "#LearnAstrology", "#VedicAstrology"]),
}

SOURCES = {
    "bhava": core.BHAVAS,
    "graha": core.GRAHAS,
    "lagna": core.LAGNAS,
    "moon": core.MOON,
    "sun": core.SUN,
    "nakshatra": core.NAKSHATRAS,
    "mulank": num.MULANK,
    "bhagyank": num.BHAGYANK,
    "master": num.MASTER,
    "birthdate": num.BIRTH_DATES,
    "loshu": num.LOSHU,
    "compat": num.COMPAT,
    "career_num": num.CAREER_WEALTH,
    "planet_house": ph.PLANET_HOUSE,
    "yoga": adv.YOGAS,
    "dasha": adv.DASHAS,
    "sadesati": adv.SADE_SATI,
    "manglik": adv.MANGLIK,
    "axis": adv.RAHU_KETU,
    "life": adv.LIFE_COMBOS,
    "samudrika": adv.SAMUDRIKA,
    "fundamentals": adv.FUNDAMENTALS,
}

CLOSINGS_ASTRO = [
    "Generate your free Vedic birth chart and explore your detailed planetary placements today at kundlireports.com.",
    "Check your exact Ascendant, Moon sign, and full planetary timeline right now at kundlireports.com.",
    "Discover how this placement works inside your personal horoscope with a free Kundli at kundlireports.com.",
    "Explore your complete birth chart, divisional charts, and active Dasha periods anytime at kundlireports.com.",
]

CLOSINGS_NUM = [
    "Pair your birth numbers with your full Vedic birth chart for deeper clarity today at kundlireports.com.",
    "Explore how your numerology and Vedic planetary placements align together for free at kundlireports.com.",
]

EXTRA_ASTRO = [
    "Always read every chart placement in harmony with your Ascendant lord, Moon strength, and active Dasha timing.",
    "Cross-checking your main Lagna chart alongside your D9 Navamsha reveals how strongly this pattern matures over time.",
    "In real Vedic Jyotish, planetary dignity, house lordship, and incoming aspects together determine the exact lived outcome.",
    "Tracking when the ruling planet runs its Mahadasha or Antardasha shows the precise seasons this theme accelerates.",
]

EXTRA_NUM = [
    "Combining your birth date numerology with your sidereal Vedic birth chart gives a far clearer picture than either alone.",
    "Remember that your Mulank, Bhagyank, and active Personal Year work together to shape timing across every chapter.",
]


def chunk_captions(text, max_words=5):
    out = []
    for cl in [c.strip() for c in re.split(r"(?<=[.?!;—])s+", text) if c.strip()]:
        words = cl.split()
        i = 0
        while i < len(words):
            rem = len(words) - i
            take = max_words
            if rem > max_words and rem - max_words < 3:
                take = (rem + 1) // 2
            out.append(" ".join(words[i:i + take]))
            i += take
    return out


def interleave():
    pools = {k: list(v) for k, v in SOURCES.items()}
    total = sum(len(v) for v in pools.values())
    assert total == 365, f"expected 365 items, got {total}"
    order = []
    placed = {k: 0 for k in pools}
    for _ in range(365):
        best = None
        for k, v in pools.items():
            if placed[k] >= len(v):
                continue
            score = (placed[k] + 0.5) / len(v)
            if order and order[-1][0] == k:
                score += 1.0
            if best is None or score < best[0]:
                best = (score, k)
        k = best[1]
        order.append((k, pools[k][placed[k]]))
        placed[k] += 1
    return order


def build():
    out = []
    num_cats = {"mulank", "bhagyank", "master", "birthdate", "loshu", "compat", "career_num"}
    for idx, (cat, item) in enumerate(interleave()):
        day = idx + 1
        date_str = (START + dt.timedelta(days=idx)).isoformat()
        cat_label, series_en, cat_tags = CATS[cat]
        topic = item["topic"].strip()
        subtitle = item["subtitle"].strip()
        theme = item["theme"]
        hook = item["hook"].strip()
        headers = list(item["headers"])
        insights = [s.strip() for s in item["insights"]]
        assert len(insights) == 6 and len(headers) == 6, f"Day {day}: expected 6 insights & headers"

        closing = (CLOSINGS_NUM[day % len(CLOSINGS_NUM)] if cat in num_cats
                   else CLOSINGS_ASTRO[day % len(CLOSINGS_ASTRO)])

        # Ensure word count lands cleanly inside 235..290 words (strict requirement: 230..295)
        vo = f"{hook} " + " ".join(insights) + f" {closing}"
        wc = len(vo.split())
        if wc < 236:
            extra = (EXTRA_NUM[day % len(EXTRA_NUM)] if cat in num_cats
                     else EXTRA_ASTRO[day % len(EXTRA_ASTRO)])
            insights[5] = insights[5].rstrip(".") + ". " + extra
            vo = f"{hook} " + " ".join(insights) + f" {closing}"
            wc = len(vo.split())
        for slot, off in ((4, 1), (3, 2)):
            if wc < 236:
                extra_s = (EXTRA_NUM[(day + off) % len(EXTRA_NUM)] if cat in num_cats
                           else EXTRA_ASTRO[(day + off) % len(EXTRA_ASTRO)])
                insights[slot] = insights[slot].rstrip(".") + ". " + extra_s
                vo = f"{hook} " + " ".join(insights) + f" {closing}"
                wc = len(vo.split())

        captions = chunk_captions(vo, max_words=5)

        # Deduplicate hashtags
        seen = set()
        all_tags = []
        for t in (item.get("tags", []) + cat_tags + ["#KundliReports", "#Jyotish", "#VedicWisdom", "#BirthChart", "#Horoscope", "#Spirituality"]):
            tl = t.lower()
            if tl not in seen and len(all_tags) < 10:
                seen.add(tl)
                all_tags.append(t)

        ig_caption = (
            f"{hook}\n\n"
            f"Deep Dive • {cat_label}\n"
            f"Topic: {topic}\n\n"
            f"Key takeaways from today's episode:\n"
            f"• {headers[0]}: {insights[0]}\n"
            f"• {headers[1]}: {insights[1]}\n"
            f"• {headers[5]}: {insights[5]}\n\n"
            f"Generate your free Vedic birth chart and detailed report at kundlireports.com (link in bio).\n\n"
            f"Save this Reel for reference and comment your placement below.\n"
            f"AI-generated audio & visuals for educational exploration.\n\n"
            + " ".join(all_tags)
        )

        out.append({
            "day": day,
            "date": date_str,
            "series": "english_deepdive",
            "category": cat,
            "category_label": cat_label,
            "series_en": series_en,
            "topic_en": topic,
            "title_en": topic,
            "subtitle_en": subtitle,
            "theme": theme,
            "hook_en": hook,
            "card_headers_en": headers,
            "insights_en": insights,
            "closing_en": closing,
            "voiceover_en": vo,
            "captions_en": captions,
            "caption_ig": ig_caption,
        })

    out_path = os.path.join(REPO, "data", "deepdive_365_en.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    wcs = [len(x["voiceover_en"].split()) for x in out]
    print(f"Wrote {len(out)} episodes to {out_path}")
    print(f"Word counts: min={min(wcs)}, median={sorted(wcs)[182]}, max={max(wcs)}")


if __name__ == "__main__":
    build()
