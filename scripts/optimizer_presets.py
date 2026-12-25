#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Shared experiment arms, curriculum cluster mapping, and strict guardrails
for the autonomous 365-day Hindi Vedic Astrology Reels self-improvement loop.
"""
import re

ZWNJ = "\u200c"
LAGN_TTS = "लग्" + ZWNJ + "न"

FORBIDDEN_TERMS = [
    "apoorva", "sharma", "appyguru", "uber", "junglee",
    "adfactors", "krishnomics", "certified", "10,000+", "lakh", "million",
    "kundlireports.com/hi",
]

# 10 canonical curriculum clusters covering all Days 11-365
CLUSTER_ORDER = [
    "12 Bhavas (Houses)",
    "9 Grahas (Planets)",
    "Planet in House (108)",
    "27 Nakshatras",
    "12 Lagnas (Ascendants)",
    "40 Major Yogas & Doshas",
    "Mahadasha & Antardasha",
    "Sade Sati, Dhaiya & Gochar",
    "Divisional Charts & Advanced Mechanics",
    "Practical Vedic Jyotish & Life Applications",
]

def module_to_cluster(module: str) -> str:
    m = (module or "").strip()
    if m.startswith("Planet in House"):
        return "Planet in House (108)"
    if m in CLUSTER_ORDER:
        return m
    return "Other"

def normalize_tts_hi(text: str) -> str:
    """TTS-only normalization: लग्न् / plain लग्न -> लग्<U+200C ZWNJ>न.
    Produces smooth native 'Lagn' in hi-IN-MadhurNeural without ever saying 'Lagan'.
    """
    s = " ".join((text or "").strip().split())
    s = s.replace("लग्नेश", "लग्न् के स्वामी")
    s = s.replace("लग्न्", LAGN_TTS)
    s = re.sub(r"लग्न(?!\u200c)", LAGN_TTS, s)
    return s

def vis_lagna(text: str) -> str:
    """Ensure visual text always shows standard clean लग्न (no ZWNJ, no halant)."""
    return (text or "").replace(LAGN_TTS, "लग्न").replace("लग्न्", "लग्न").replace(ZWNJ, "")

# --- Dimension 1: Hook Styles (100% pure Devanagari, zero Latin/digits) ---
HOOK_STYLES = {
    "direct_curiosity": {
        "label": "Direct Curiosity (episode native hook)",
        "tts_prefix": "",
        "visual_badge": "वैदिक ज्योतिष",
    },
    "myth_buster": {
        "label": "Myth Buster Opener",
        "tts_prefix": "अक्सर लोग इस ज्योतिषीय संकेत को गलत समझ लेते हैं। ",
        "visual_badge": "ज्योतिष का सच",
    },
    "urgent_timing": {
        "label": "Timely Insight Opener",
        "tts_prefix": "यह वैदिक सूत्र हर व्यक्ति को अपनी कुंडली में अवश्य देखना चाहिए। ",
        "visual_badge": "अहम वैदिक सूत्र",
    },
    "deep_secret": {
        "label": "Deep Shastra Secret Opener",
        "tts_prefix": "वैदिक शास्त्रों का यह गहरा रहस्य बहुत कम लोग जानते हैं। ",
        "visual_badge": "गहरा वैदिक रहस्य",
    },
}

# --- Dimension 2: Visual & Pacing Presets (applied in render_reel_hi.py) ---
VISUAL_PRESETS = {
    "cosmic_classic": {
        "label": "Cosmic Classic (balanced mandala & pacing)",
        "mandala_speed": 0.13,
        "bg_pan_amp": 1.00,
        "ambient_vol": 0.14,
        "caption_max_words": 5,
        "accent_boost": 1.00,
    },
    "high_contrast_gold": {
        "label": "High Contrast Gold (brighter accent, crisp focus)",
        "mandala_speed": 0.16,
        "bg_pan_amp": 1.12,
        "ambient_vol": 0.12,
        "caption_max_words": 4,
        "accent_boost": 1.15,
    },
    "fast_kinetic": {
        "label": "Fast Kinetic (faster mandala & punchier captions)",
        "mandala_speed": 0.21,
        "bg_pan_amp": 1.22,
        "ambient_vol": 0.15,
        "caption_max_words": 3,
        "accent_boost": 1.10,
    },
    "meditative_deep": {
        "label": "Meditative Deep (serene slow motion & warm drone)",
        "mandala_speed": 0.08,
        "bg_pan_amp": 0.80,
        "ambient_vol": 0.16,
        "caption_max_words": 5,
        "accent_boost": 0.94,
    },
}

# --- Dimension 3: Instagram Caption Styles (all include Comment + Save + Share triggers) ---
CAPTION_STYLES = {
    "story_bullets": {
        "label": "Story Hook + Bullet Takeaways",
        "header_icon": "📌",
        "prompt_line": "💬 अपना लग्न या राशि नीचे कमेंट करें 👇 • 🔖 इसे सेव करें और अपने करीबियों के साथ शेयर करें 📲",
    },
    "question_led": {
        "label": "Question-Led Engagement",
        "header_icon": "❓",
        "prompt_line": "💬 कमेंट में बताएं — क्या आपकी कुंडली में यह योग है? 👇 • 🔖 सेव करें और किसी एक दोस्त को शेयर करें 📲",
    },
    "save_checklist": {
        "label": "Saveable Checklist Format",
        "header_icon": "🔖",
        "prompt_line": "🔖 कुंडली मिलाते समय काम आने के लिए इसे अभी सेव करें, परिवार को शेयर करें 📲 और अपनी राशि कमेंट करें 👇",
    },
    "deep_breakdown": {
        "label": "Structured Vedic Breakdown",
        "header_icon": "🪐",
        "prompt_line": "✨ मुख्य वैदिक सूत्र पढ़ें — 💬 अपना मूलांक या लग्न कमेंट करें 👇 • 🔖 सेव और शेयर करें 📲",
    },
}

# --- Dimension 4: CTA Variants (pure Devanagari TTS + clean kundlireports.com IG CTA) ---
CTA_VARIANTS = {
    "free_kundli": {
        "label": "Free Kundli Direct CTA",
        "tts_line": "अपनी जन्म कुंडली में यह स्थिति आज ही कुंडली रिपोर्ट्स डॉट कॉम पर निशुल्क देखें।",
        "ig_line": "👉 मुफ्त जन्म कुंडली और विस्तृत रिपोर्ट: https://kundlireports.com (लिंक बायो में)",
    },
    "save_and_check": {
        "label": "Save + Check Kundli CTA",
        "tts_line": "इस जानकारी को सेव करें और अपनी पूरी जन्म कुंडली कुंडली रिपोर्ट्स डॉट कॉम पर निशुल्क जांचें।",
        "ig_line": "🔖 इस रील को सेव करें और अपनी कुंडली निशुल्क देखें: https://kundlireports.com",
    },
    "share_family": {
        "label": "Share + Full Report CTA",
        "tts_line": "इसे अपने परिवार के साथ साझा करें और सटीक वैदिक रिपोर्ट कुंडली रिपोर्ट्स डॉट कॉम पर प्राप्त करें।",
        "ig_line": "📲 परिवार के साथ शेयर करें और अपनी वैदिक रिपोर्ट देखें: https://kundlireports.com",
    },
    "dasha_focus": {
        "label": "Dasha & Planet Strength CTA",
        "tts_line": "अपनी वर्तमान महादशा और ग्रह बल की सटीक गणना आज ही कुंडली रिपोर्ट्स डॉट कॉम पर देखें।",
        "ig_line": "⏳ अपनी महादशा, नवमांश और ग्रह बल जानें: https://kundlireports.com",
    },
}

# --- Dimension 5: Hashtag Sets (tight 5-tag niche strategy for 2025/2026 Reels discovery) ---
HASHTAG_SETS = {
    "vedic_core": [
        "#वैदिकज्योतिष", "#कुंडली", "#KundliReports", "#VedicAstrology", "#Jyotish",
    ],
    "kundli_discovery": [
        "#जन्मकुंडली", "#ग्रहयोग", "#KundliReports", "#Kundli", "#AstrologyHindi",
    ],
    "planetary_depth": [
        "#नवग्रह", "#दशाफल", "#KundliReports", "#VedicJyotish", "#AstrologyReels",
    ],
    "spiritual_growth": [
        "#वैदिकज्ञान", "#ग्रहदशा", "#KundliReports", "#VedicWisdom", "#JyotishShastra",
    ],
}

DEFAULT_ARMS = {
    "hook_style": "direct_curiosity",
    "visual_preset": "cosmic_classic",
    "caption_style": "story_bullets",
    "cta_variant": "free_kundli",
    "hashtag_set": "vedic_core",
}

def assert_guardrails(tts_text: str, visual_texts=None, ig_caption: str = ""):
    """Strict runtime guardrail assertion before rendering or publishing."""
    combined = "\n".join([tts_text or "", ig_caption or ""] + list(visual_texts or []))
    low = combined.lower()
    for term in FORBIDDEN_TERMS:
        if term in low:
            raise ValueError(f"GUARDRAIL VIOLATION: forbidden term {term!r} found")

    bad_tts = re.findall(r"[A-Za-z0-9०-९]", tts_text or "")
    if bad_tts:
        raise ValueError(f"GUARDRAIL VIOLATION: Latin/digit chars in TTS text: {bad_tts[:10]}")

    if "लग्न्" in (tts_text or ""):
        raise ValueError("GUARDRAIL VIOLATION: legacy 'लग्न्' in TTS text; must be normalized to 'लग्\\u200cन'")

    if re.search(r"लग्न(?!\u200c)", tts_text or ""):
        raise ValueError("GUARDRAIL VIOLATION: un-normalized 'लग्न' in TTS text; must use ZWNJ 'लग्\\u200cन'")

    for vt in (visual_texts or []):
        if ZWNJ in (vt or "") or "लग्न्" in (vt or ""):
            raise ValueError(f"GUARDRAIL VIOLATION: visual text must display clean 'लग्न': {vt!r}")

    if ig_caption:
        if len(ig_caption) > 2200:
            raise ValueError(f"GUARDRAIL VIOLATION: IG caption too long ({len(ig_caption)} > 2200)")
        if ig_caption.count("#") > 30:
            raise ValueError(f"GUARDRAIL VIOLATION: too many hashtags ({ig_caption.count('#')} > 30)")
