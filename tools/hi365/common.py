# -*- coding: utf-8 -*-
"""Shared helpers for building data/reels_365_hi.json."""
import datetime as dt
import re
from enrich_hi365 import enrich_voiceover

START_DATE = dt.date(2026, 12, 19)

VALID_THEMES = {
    "shani_obsidian",
    "guru_gold",
    "surya_solar",
    "chandra_silver",
    "mangal_crimson",
    "rahu_indigo",
    "shukra_rose",
    "budh_emerald",
    "ketu_amber",
    "vedic_cosmic",
}

ZWNJ = "\u200c"
LAGN_TTS = "लग्" + ZWNJ + "न"  # Option D: hi-IN-MadhurNeural says native "Lagn", never "Lagan"


def vis_lagna(x: str) -> str:
    """On-screen text always shows standard clean लग्न (no halant, no ZWNJ)."""
    return x.replace(LAGN_TTS, "लग्न").replace("लग्न्", "लग्न").replace(ZWNJ, "")


def sanitize_tts_hi(text: str) -> str:
    """Ensure pure Devanagari TTS script tuned for hi-IN-MadhurNeural."""
    s = " ".join(text.strip().split())
    s = s.replace("लग्नेश", "लग्न् के स्वामी")
    # लग्न् / plain लग्न (not लग्ना..लग्नौ) -> लग्<ZWNJ>न ; लग्नों / लग्न्स्थ follow automatically
    s = s.replace("लग्न्", LAGN_TTS)
    # any remaining plain लग्न (incl. plural लग्नों) that is not already ZWNJ-normalized
    s = re.sub(r"लग्न(?!\u200c)", LAGN_TTS, s)
    return s

def make_captions(voiceover_hi: str, explicit=None, max_chunks: int = 9):
    """Build crisp Devanagari visual caption chunks."""
    if explicit:
        return [vis_lagna(c).strip() for c in explicit if c.strip()]
    # Display version restores standard 'लग्न' for visual reading
    vis = vis_lagna(voiceover_hi)
    # Split on sentence / clause boundaries first, then pack into 3-5 word chunks
    raw_clauses = [c.strip() for c in re.split(r"[।?!,;—]+", vis) if c.strip()]
    chunks = []
    for clause in raw_clauses:
        words = clause.split()
        i = 0
        while i < len(words):
            rem = len(words) - i
            if rem <= 5:
                chunks.append(" ".join(words[i:]))
                break
            elif rem <= 8:
                mid = rem // 2
                chunks.append(" ".join(words[i:i+mid]))
                i += mid
            else:
                chunks.append(" ".join(words[i:i+4]))
                i += 4
    # Merge if > max_chunks
    while len(chunks) > max_chunks:
        # merge shortest adjacent pair
        best = min(range(len(chunks) - 1), key=lambda k: len(chunks[k].split()) + len(chunks[k+1].split()))
        chunks[best] = chunks[best] + " " + chunks[best+1]
        del chunks[best+1]
    return chunks

def make_ig_caption(title_hi: str, hook_hi: str, bullets: list, cta_line: str, extra_tags: list):
    base_tags = [
        "#वैदिकज्योतिष", "#कुंडली", "#ज्योतिषशास्त्र",
        "#KundliReports", "#VedicAstrology", "#Jyotish", "#HindiAstrology",
    ]
    tags = []
    for t in extra_tags + base_tags:
        if t not in tags:
            tags.append(t)
    tag_str = " ".join(tags[:14])
    bullet_block = "\n".join(f"• {b}" for b in bullets)
    cap = (
        f"{hook_hi}\n\n"
        f"📌 {title_hi}\n"
        f"{bullet_block}\n\n"
        f"🔮 {cta_line}\n"
        f"👉 मुफ्त जन्म कुंडली और विस्तृत रिपोर्ट: https://kundlireports.com/\n\n"
        f"🤖 AI-सहायता प्राप्त विज़ुअल्स और वॉइसओवर\n\n"
        f"{tag_str}"
    )
    return cap

def ep(day: int, module: str, title_hi: str, subtitle_hi: str, theme: str,
       hook_hi: str, voiceover_hi: str, bullets: list, extra_tags: list,
       cta_line: str = "अपनी जन्म कुंडली में इस योग और ग्रह स्थिति को गहराई से जानें।",
       source: str = "render_hi", release_tag: str = None,
       caption_ig_override: str = None, captions_override: list = None):
    assert theme in VALID_THEMES, f"Invalid theme: {theme}"
    date_str = (START_DATE + dt.timedelta(days=day - 1)).isoformat()
    vo_raw = enrich_voiceover(day, module, title_hi, subtitle_hi, voiceover_hi) if day > 10 else voiceover_hi
    vo = sanitize_tts_hi(vo_raw)
    caps = make_captions(vo, captions_override, max_chunks=36 if day > 10 else 9)
    cap_ig = caption_ig_override if caption_ig_override else make_ig_caption(
        title_hi, hook_hi, bullets, cta_line, extra_tags
    )
    vis_clean = vis_lagna
    obj = {
        "day": day,
        "date": date_str,
        "source": source,
        "module": module,
        "title_hi": vis_clean(title_hi),
        "subtitle_hi": vis_clean(subtitle_hi),
        "theme": theme,
        "hook_hi": vis_clean(hook_hi),
        "voiceover_hi": vo,
        "captions_hi": [vis_clean(c) for c in caps],
        "caption_ig": vis_clean(cap_ig),
    }
    if release_tag:
        obj["release_tag"] = release_tag
    return obj
