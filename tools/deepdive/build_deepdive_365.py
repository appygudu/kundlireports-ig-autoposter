#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build data/deepdive_365_hi.json: 365 unique informative Hindi deep-dive Reel lessons.

Day 1 = 2026-12-25 ... Day 365 = 2027-12-24. Categories are interleaved so consecutive
days cover different subjects.
"""
import datetime as dt
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))

import kb_part1 as p1
import kb_part2 as p2
import kb_part3 as p3
import kb_part4 as p4
import kb_planets_houses as ph
import deep_enrich

START = dt.date(2026, 12, 25)

# category key -> (category label, Devanagari series label, theme, extra hashtags)
CATS = {
    "bhava": ("12 Bhavas (Houses) Deep Dive", "बारह भाव", "surya_solar", ["#भाव", "#बारहभाव", "#कुंडली"]),
    "graha": ("9 Grahas (Planets) Deep Dive", "नवग्रह", "guru_gold", ["#नवग्रह", "#ग्रह", "#ज्योतिष"]),
    "lagna": ("12 Lagnas (Ascendants) Deep Dive", "लग्न", "mangal_crimson", ["#लग्न", "#लग्नफल", "#व्यक्तित्व"]),
    "moon": ("12 Moon Signs Deep Dive", "चन्द्र राशि", "chandra_silver", ["#चंद्रराशि", "#राशिफल", "#मन"]),
    "sun": ("12 Sun Signs Deep Dive", "सूर्य राशि", "surya_solar", ["#सूर्यराशि", "#व्यक्तित्व", "#राशि"]),
    "nakshatra": ("27 Nakshatras Deep Dive", "नक्षत्र", "vedic_cosmic", ["#नक्षत्र", "#जन्मनक्षत्र", "#व्यक्तित्व"]),
    "mulank": ("Numerology: Mulank 1-9", "अंक ज्योतिष • मूलांक", "budh_emerald", ["#अंकज्योतिष", "#मूलांक", "#numerology"]),
    "bhagyank": ("Numerology: Bhagyank 1-9", "अंक ज्योतिष • भाग्यांक", "budh_emerald", ["#अंकज्योतिष", "#भाग्यांक", "#numerology"]),
    "master": ("Numerology: Master Numbers", "अंक ज्योतिष • मास्टर अंक", "rahu_indigo", ["#अंकज्योतिष", "#मास्टरअंक", "#numerology"]),
    "birthdate": ("Numerology: Birth Date Personalities 1-31", "अंक ज्योतिष • जन्म तारीख़", "shukra_rose", ["#अंकज्योतिष", "#जन्मतिथि", "#numerology"]),
    "loshu": ("Numerology: Lo Shu Grid, Missing Numbers & Arrows", "अंक ज्योतिष • लो शू ग्रिड", "ketu_amber", ["#लोशूग्रिड", "#अंकज्योतिष", "#numerology"]),
    "compat": ("Numerology: Compatibility", "अंक ज्योतिष • अनुकूलता", "shukra_rose", ["#अनुकूलता", "#अंकज्योतिष", "#रिश्ते"]),
    "career_num": ("Numerology: Career & Wealth Numbers", "अंक ज्योतिष • करियर और धन", "guru_gold", ["#करियर", "#धन", "#अंकज्योतिष"]),
    "planet_house": ("Planets in Houses (Graha Phal)", "ग्रह फल", "rahu_indigo", ["#ग्रहफल", "#ग्रह", "#भाव"]),
    "yoga": ("Major Yogas", "योग", "guru_gold", ["#राजयोग", "#कुंडलीयोग", "#ज्योतिष"]),
    "dasha": ("Mahadashas", "महादशा", "shani_obsidian", ["#महादशा", "#दशा", "#विंशोत्तरी"]),
    "sadesati": ("Sade Sati & Dhaiya", "साढ़े साती", "shani_obsidian", ["#साढ़ेसाती", "#शनि", "#ढैय्या"]),
    "manglik": ("Manglik Dosha", "मांगलिक दोष", "mangal_crimson", ["#मांगलिक", "#मंगलदोष", "#विवाह"]),
    "axis": ("Rahu-Ketu Axis", "राहु केतु धुरी", "rahu_indigo", ["#राहु", "#केतु", "#राहुकेतु"]),
    "life": ("Marriage, Career & Wealth Combinations", "जीवन योग", "vedic_cosmic", ["#विवाह", "#करियर", "#धन"]),
    "samudrika": ("Samudrika, Hastrekha & Swapna Shastra", "सामुद्रिक शास्त्र", "ketu_amber", ["#सामुद्रिकशास्त्र", "#हस्तरेखा", "#स्वप्नशास्त्र"]),
    "fundamentals": ("Vedic Jyotish Fundamentals", "ज्योतिष की बुनियाद", "vedic_cosmic", ["#वैदिकज्योतिष", "#कुंडली", "#ज्योतिषशास्त्र"]),
}

SOURCES = {
    "bhava": p1.BHAVAS, "graha": p1.GRAHAS, "lagna": p1.LAGNAS, "moon": p1.MOON, "sun": p1.SUN,
    "nakshatra": p2.NAKSHATRAS, "mulank": p2.MULANK, "bhagyank": p2.BHAGYANK, "master": p2.MASTER,
    "birthdate": p3.BIRTH_DATES, "loshu": p3.LOSHU_INTRO + p3.LOSHU_MISSING + p3.LOSHU_ARROWS,
    "compat": p3.COMPAT, "career_num": p3.CAREER_WEALTH,
    "planet_house": ph.PLANET_HOUSE, "yoga": p4.YOGAS, "dasha": p4.DASHAS, "sadesati": p4.SADE_SATI,
    "manglik": p4.MANGLIK, "axis": p4.RAHU_KETU, "life": p4.LIFE_COMBOS, "samudrika": p4.SAMUDRIKA,
    "fundamentals": p4.FUNDAMENTALS,
}

CLOSINGS = [
    "अपनी कुंडली का गहरा विश्लेषण कुंडली रिपोर्ट्स डॉट कॉम पर करें।",
    "अपनी जन्म कुंडली की पूरी जानकारी कुंडली रिपोर्ट्स डॉट कॉम पर देखें।",
    "अपनी कुंडली को विस्तार से समझने के लिए कुंडली रिपोर्ट्स डॉट कॉम पर जाएँ।",
    "अपनी जन्म कुंडली और ग्रहों की स्थिति कुंडली रिपोर्ट्स डॉट कॉम पर जानें।",
]
NUM_CLOSINGS = [
    "अपने अंक और कुंडली का गहरा विश्लेषण कुंडली रिपोर्ट्स डॉट कॉम पर करें।",
    "अपनी जन्मतिथि और कुंडली की पूरी जानकारी कुंडली रिपोर्ट्स डॉट कॉम पर देखें।",
]


def chunks(text, max_words=6):
    import re
    out = []
    for cl in [c.strip() for c in re.split(r"[।?!]+", text) if c.strip()]:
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
    for day in range(365):
        # pick the category most "behind" its proportional pace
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
    for idx, (cat, item) in enumerate(interleave()):
        day = idx + 1
        label, series, theme, tags = CATS[cat]
        topic, hook = item[0], item[1]
        raw_insights = list(item[2:])
        insights, card_headers = deep_enrich.enrich(cat, topic, hook, raw_insights)
        numerology = cat in ("mulank", "bhagyank", "master", "birthdate", "loshu", "compat", "career_num")
        closing = (NUM_CLOSINGS if numerology else CLOSINGS)[day % (len(NUM_CLOSINGS) if numerology else len(CLOSINGS))]
        vo = " ".join([hook] + insights + [closing])
        # Concise 1-sentence bullet per card so IG caption stays rich & well under 2200 chars
        points = []
        for hdr, s in zip(card_headers, insights):
            first_sent = s.split("।")[0].strip()
            points.append(f"{hdr}: {first_sent}")
        ig_lines = [hook, "", f"📚 डीप डाइव • {series}", f"🔎 {topic}", ""]
        ig_lines += [f"• {p}" for p in points]
        ig_lines += ["", "👉 और गहराई से जानें: https://kundlireports.com", "",
                     "🤖 विज़ुअल्स और आवाज़ AI से तैयार किए गए हैं।", "",
                     " ".join(dict.fromkeys(tags + ["#KundliReports", "#ज्योतिष", "#वैदिकज्योतिष", "#Kundli", "#HindiAstrology"]))]
        out.append({
            "day": day,
            "date": (START + dt.timedelta(days=day - 1)).isoformat(),
            "series": "deepdive",
            "category": cat,
            "category_label": label,
            "series_hi": series,
            "topic_hi": topic,
            "title_hi": topic,
            "subtitle_hi": f"डीप डाइव • {series}",
            "theme": theme,
            "hook_hi": hook,
            "card_headers_hi": card_headers,
            "insights_hi": insights,
            "closing_hi": closing,
            "voiceover_hi": vo,
            "captions_hi": chunks(vo),
            "caption_ig": "\n".join(ig_lines),
        })
    return out


if __name__ == "__main__":
    data = build()
    path = os.path.join(REPO, "data", "deepdive_365_hi.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
        f.write("\n")
    print(f"wrote {len(data)} entries -> {path}")
