#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""GitHub Actions-ready Native Hindi Vedic Astrology Reel Renderer (1080x1920, 30fps).

Usage:
  python3 scripts/render_reel_hi.py --day 11 --out out/day-011
"""
import argparse
import asyncio
import json
import math
import os
import random
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import time
import wave

import edge_tts
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, features

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from optimizer_presets import (
    CAPTION_STYLES,
    CTA_VARIANTS,
    DEFAULT_ARMS,
    HASHTAG_SETS,
    HOOK_STYLES,
    VISUAL_PRESETS,
    assert_guardrails,
    module_to_cluster,
    normalize_tts_hi,
    vis_lagna,
)
DATA_PATH = os.path.join(REPO, "data", "reels_365_hi.json")
FONT_DIR = os.path.join(REPO, "assets", "fonts")

W, H = 1080, 1920
FPS = 30
VOICE = "hi-IN-MadhurNeural"
TTS_RATE = os.environ.get("REEL_TTS_RATE", "+30%")

THEMES = {
    "shani_obsidian": {
        "bg_top": (7, 10, 24), "bg_mid": (15, 22, 48), "bg_bot": (5, 7, 16),
        "nebula1": (45, 70, 155), "nebula2": (110, 82, 40),
        "accent": (235, 195, 105), "accent_soft": (145, 175, 255),
        "orb_core": (180, 200, 255), "orb_mid": (65, 95, 190), "orb_ring": (235, 195, 105),
    },
    "guru_gold": {
        "bg_top": (18, 12, 6), "bg_mid": (42, 26, 10), "bg_bot": (10, 7, 4),
        "nebula1": (185, 125, 30), "nebula2": (115, 55, 20),
        "accent": (255, 212, 102), "accent_soft": (255, 232, 170),
        "orb_core": (255, 242, 195), "orb_mid": (220, 150, 35), "orb_ring": (255, 215, 110),
    },
    "surya_solar": {
        "bg_top": (22, 9, 6), "bg_mid": (58, 22, 10), "bg_bot": (12, 5, 4),
        "nebula1": (215, 92, 25), "nebula2": (165, 45, 18),
        "accent": (255, 198, 88), "accent_soft": (255, 220, 150),
        "orb_core": (255, 245, 200), "orb_mid": (245, 125, 30), "orb_ring": (255, 200, 90),
    },
    "chandra_silver": {
        "bg_top": (7, 14, 26), "bg_mid": (18, 36, 62), "bg_bot": (6, 10, 18),
        "nebula1": (70, 130, 195), "nebula2": (125, 160, 210),
        "accent": (225, 238, 255), "accent_soft": (165, 205, 245),
        "orb_core": (248, 252, 255), "orb_mid": (150, 190, 235), "orb_ring": (225, 238, 255),
    },
    "mangal_crimson": {
        "bg_top": (20, 6, 10), "bg_mid": (55, 14, 22), "bg_bot": (10, 4, 7),
        "nebula1": (190, 42, 52), "nebula2": (130, 38, 20),
        "accent": (255, 185, 110), "accent_soft": (255, 145, 135),
        "orb_core": (255, 215, 190), "orb_mid": (210, 58, 48), "orb_ring": (255, 185, 110),
    },
    "rahu_indigo": {
        "bg_top": (9, 7, 26), "bg_mid": (28, 18, 66), "bg_bot": (6, 5, 16),
        "nebula1": (105, 58, 205), "nebula2": (40, 115, 180),
        "accent": (218, 190, 255), "accent_soft": (140, 210, 255),
        "orb_core": (220, 205, 255), "orb_mid": (110, 65, 215), "orb_ring": (165, 215, 255),
    },
    "shukra_rose": {
        "bg_top": (22, 8, 20), "bg_mid": (56, 18, 46), "bg_bot": (12, 5, 12),
        "nebula1": (195, 70, 140), "nebula2": (130, 60, 155),
        "accent": (255, 210, 165), "accent_soft": (255, 175, 215),
        "orb_core": (255, 238, 245), "orb_mid": (220, 95, 160), "orb_ring": (255, 210, 165),
    },
    "budh_emerald": {
        "bg_top": (6, 20, 16), "bg_mid": (14, 48, 38), "bg_bot": (4, 12, 10),
        "nebula1": (35, 160, 120), "nebula2": (28, 110, 135),
        "accent": (235, 215, 125), "accent_soft": (145, 245, 205),
        "orb_core": (220, 255, 240), "orb_mid": (45, 175, 130), "orb_ring": (235, 215, 125),
    },
    "ketu_amber": {
        "bg_top": (18, 11, 14), "bg_mid": (46, 26, 24), "bg_bot": (10, 6, 8),
        "nebula1": (175, 95, 45), "nebula2": (110, 52, 88),
        "accent": (255, 205, 125), "accent_soft": (235, 175, 145),
        "orb_core": (255, 235, 205), "orb_mid": (195, 110, 52), "orb_ring": (255, 205, 125),
    },
    "vedic_cosmic": {
        "bg_top": (8, 10, 28), "bg_mid": (24, 20, 58), "bg_bot": (6, 7, 18),
        "nebula1": (120, 75, 195), "nebula2": (185, 130, 45),
        "accent": (250, 208, 115), "accent_soft": (190, 185, 255),
        "orb_core": (255, 244, 210), "orb_mid": (145, 100, 215), "orb_ring": (250, 208, 115),
    },
}


def load_font(name: str, size: int, weight: int = 700):
    candidates = [
        os.path.join(FONT_DIR, name),
        "/usr/share/fonts/truetype/noto/NotoSansDevanagari-Bold.ttf",
        "/usr/share/fonts/truetype/noto/NotoSerifDevanagari-Bold.ttf",
    ]
    path = None
    for c in candidates:
        if os.path.exists(c):
            path = c
            break
    if not path:
        raise RuntimeError(f"Font not found: {name}")
    layout = ImageFont.Layout.RAQM if features.check("raqm") else ImageFont.Layout.BASIC
    font = ImageFont.truetype(path, size, layout_engine=layout)
    try:
        axes = font.get_variation_axes()
        if axes:
            vals = []
            for ax in axes:
                an = ax["name"].decode("utf-8", "ignore").lower() if isinstance(ax["name"], bytes) else str(ax["name"]).lower()
                if "weight" in an:
                    vals.append(max(ax["minimum"], min(ax["maximum"], weight)))
                else:
                    vals.append(ax["default"])
            font.set_variation_by_axes(vals)
    except Exception:
        pass
    return font


def wrap_text(draw: ImageDraw.ImageDraw, text: str, font, max_w: int):
    words = text.split()
    lines = []
    cur = ""
    for w in words:
        test = f"{cur} {w}".strip()
        bbox = draw.textbbox((0, 0), test, font=font)
        if bbox[2] - bbox[0] <= max_w or not cur:
            cur = test
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def draw_centered_text(draw, text, y, font, fill, max_w=860, line_gap=14, shadow=True):
    lines = wrap_text(draw, text, font, max_w)
    cur_y = y
    for line in lines:
        bbox = draw.textbbox((0, 0), line, font=font)
        tw = bbox[2] - bbox[0]
        th = bbox[3] - bbox[1]
        x = (W - tw) // 2 - bbox[0]
        if shadow:
            draw.text((x + 3, cur_y + 4), line, font=font, fill=(0, 0, 0, 195))
            draw.text((x, cur_y + 2), line, font=font, fill=(0, 0, 0, 130))
        draw.text((x, cur_y), line, font=font, fill=fill)
        cur_y += th + line_gap
    return cur_y


def make_nebula_bg(theme_key: str, seed: int, width=1296, height=2304):
    th = THEMES[theme_key]
    rng = np.random.default_rng(seed)

    # Vertical 3-stop gradient
    y = np.linspace(0.0, 1.0, height, dtype=np.float32)[:, None]
    x = np.linspace(0.0, 1.0, width, dtype=np.float32)[None, :]

    top = np.array(th["bg_top"], dtype=np.float32)
    mid = np.array(th["bg_mid"], dtype=np.float32)
    bot = np.array(th["bg_bot"], dtype=np.float32)

    img = np.zeros((height, width, 3), dtype=np.float32)
    mask_top = y < 0.48
    t1 = np.clip(y / 0.48, 0.0, 1.0)
    t2 = np.clip((y - 0.48) / 0.52, 0.0, 1.0)
    for c in range(3):
        col_top = top[c] * (1.0 - t1) + mid[c] * t1
        col_bot = mid[c] * (1.0 - t2) + bot[c] * t2
        img[:, :, c] = np.where(mask_top, col_top, col_bot)

    # Volumetric nebula clouds (additive Gaussian blobs)
    clouds = [
        (0.50, 0.34, 0.42, 0.24, th["nebula1"], 0.48),
        (0.25, 0.62, 0.38, 0.22, th["nebula2"], 0.35),
        (0.78, 0.72, 0.36, 0.20, th["nebula1"], 0.28),
        (0.50, 0.46, 0.26, 0.16, th["accent"], 0.18),
    ]
    for cx, cy, rx, ry, col, strength in clouds:
        dx = (x - cx) / rx
        dy = (y - cy) / ry
        g = np.exp(-0.5 * (dx * dx + dy * dy)) * strength
        for c in range(3):
            img[:, :, c] += g * col[c]

    # Subtle radial vignette
    vx = (x - 0.5) * 1.45
    vy = (y - 0.48) * 1.35
    vig = np.clip(1.0 - 0.38 * (vx * vx + vy * vy), 0.42, 1.0)
    img *= vig[:, :, None]

    pil = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8), mode="RGB")

    # Starfield + warm gold bokeh particles
    draw = ImageDraw.Draw(pil, "RGBA")
    for _ in range(380):
        sx = int(rng.integers(0, width))
        sy = int(rng.integers(0, height))
        r = float(rng.choice([1.0, 1.2, 1.6, 2.2], p=[0.55, 0.25, 0.14, 0.06]))
        a = int(rng.integers(70, 235))
        col = th["accent_soft"] if rng.random() < 0.35 else (255, 255, 255)
        draw.ellipse((sx - r, sy - r, sx + r, sy + r), fill=(*col, a))

    # Soft bokeh dust
    bokeh = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    bd = ImageDraw.Draw(bokeh, "RGBA")
    for _ in range(28):
        bx = int(rng.integers(80, width - 80))
        by = int(rng.integers(120, height - 120))
        br = int(rng.integers(10, 32))
        col = th["accent"] if rng.random() < 0.6 else th["accent_soft"]
        bd.ellipse((bx - br, by - br, bx + br, by + br), fill=(*col, int(rng.integers(18, 45))))
    bokeh = bokeh.filter(ImageFilter.GaussianBlur(10))
    pil = Image.alpha_composite(pil.convert("RGBA"), bokeh).convert("RGB")
    return pil


def make_vedic_mandala(theme_key: str, size=940):
    """Rotating sacred Vedic Kundli diamond + 12-house Zodiac wheel + glowing planetary orb."""
    th = THEMES[theme_key]
    acc = th["accent"]
    soft = th["accent_soft"]
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    cx = cy = size // 2

    # Outer soft aura
    glow = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow, "RGBA")
    for rad, alpha, col in [
        (size * 0.44, 24, th["nebula1"]),
        (size * 0.34, 34, th["orb_mid"]),
        (size * 0.22, 65, acc),
    ]:
        gd.ellipse((cx - rad, cy - rad, cx + rad, cy + rad), fill=(*col, alpha))
    glow = glow.filter(ImageFilter.GaussianBlur(42))
    img = Image.alpha_composite(img, glow)

    d = ImageDraw.Draw(img, "RGBA")

    # Concentric zodiac orbital rings
    for r, w, alpha in [
        (int(size * 0.45), 3, 150),
        (int(size * 0.43), 1, 95),
        (int(size * 0.37), 2, 130),
        (int(size * 0.30), 2, 110),
        (int(size * 0.19), 2, 140),
    ]:
        d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=(*acc, alpha), width=w)

    # 12 Zodiac radial spokes & 27 Nakshatra outer ticks
    r_in, r_out = int(size * 0.30), int(size * 0.45)
    for i in range(12):
        ang = math.radians(i * 30)
        x1, y1 = cx + r_in * math.cos(ang), cy + r_in * math.sin(ang)
        x2, y2 = cx + r_out * math.cos(ang), cy + r_out * math.sin(ang)
        d.line((x1, y1, x2, y2), fill=(*acc, 115), width=2)
        # Small glowing star node on the ring
        nx, ny = cx + int(size * 0.37) * math.cos(ang), cy + int(size * 0.37) * math.sin(ang)
        d.ellipse((nx - 4, ny - 4, nx + 4, ny + 4), fill=(*soft, 210))

    for i in range(27):
        ang = math.radians(i * (360.0 / 27.0))
        x1, y1 = cx + int(size * 0.43) * math.cos(ang), cy + int(size * 0.43) * math.sin(ang)
        x2, y2 = cx + int(size * 0.45) * math.cos(ang), cy + int(size * 0.45) * math.sin(ang)
        d.line((x1, y1, x2, y2), fill=(*soft, 120), width=2)

    # North Indian Vedic Kundli diamond chart nested inside
    sq = int(size * 0.21)
    pts = [(cx - sq, cy - sq), (cx + sq, cy - sq), (cx + sq, cy + sq), (cx - sq, cy + sq)]
    d.polygon(pts, outline=(*acc, 175), width=2)
    d.line((cx - sq, cy - sq, cx + sq, cy + sq), fill=(*acc, 140), width=2)
    d.line((cx + sq, cy - sq, cx - sq, cy + sq), fill=(*acc, 140), width=2)
    diamond = [(cx, cy - sq), (cx + sq, cy), (cx, cy + sq), (cx - sq, cy)]
    d.polygon(diamond, outline=(*acc, 205), width=3)

    # 8-pointed Sri-inspired star petals
    for rot in (0, 45):
        r_pet = int(size * 0.295)
        poly = []
        for k in range(4):
            a = math.radians(rot + k * 90)
            poly.append((cx + r_pet * math.cos(a), cy + r_pet * math.sin(a)))
        d.polygon(poly, outline=(*soft, 85), width=1)

    # Central glowing planetary orb
    orb = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    od = ImageDraw.Draw(orb, "RGBA")
    for rad, col, alpha in [
        (92, th["orb_mid"], 110),
        (68, th["orb_mid"], 210),
        (52, th["orb_ring"], 235),
        (36, th["orb_core"], 255),
    ]:
        od.ellipse((cx - rad, cy - rad, cx + rad, cy + rad), fill=(*col, alpha))
    orb = orb.filter(ImageFilter.GaussianBlur(6))
    img = Image.alpha_composite(img, orb)

    # Crisp specular highlight inside orb
    d2 = ImageDraw.Draw(img, "RGBA")
    d2.ellipse((cx - 18, cy - 22, cx + 6, cy + 2), fill=(255, 255, 255, 210))
    return img


def _boost_rgb(rgb, factor: float):
    return tuple(max(0, min(255, int(round(c * factor)))) for c in rgb)

def make_hud_overlay(ep: dict, display_day: int = None, badge_text: str = "वैदिक ज्योतिष", accent_boost: float = 1.0):
    """Static luxury editorial HUD strictly inside 9:16 safe zones (x: 90..990, y: 260..1480)."""
    th = THEMES[ep["theme"]]
    acc = _boost_rgb(th["accent"], accent_boost)
    soft = th["accent_soft"]

    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img, "RGBA")

    # Top-left AI badge & Top-right Day badge (inside y>=265, x:90..990)
    f_badge_en = load_font("Inter-Variable.ttf", 24, weight=600)
    f_badge_hi = load_font("NotoSansDevanagari.ttf", 26, weight=700)

    # Left pill: AI-generated
    d.rounded_rectangle((96, 268, 294, 314), radius=23, fill=(8, 10, 22, 175), outline=(*soft, 115), width=2)
    d.text((120, 276), "AI-generated", font=f_badge_en, fill=(235, 240, 255, 220))

    # Right pill: वैदिक ज्योतिष
    day_label = f"{badge_text} • दिन {display_day or ep['day']}"
    bb = d.textbbox((0, 0), day_label, font=f_badge_hi)
    rw = bb[2] - bb[0] + 46
    rx1 = 984 - rw
    d.rounded_rectangle((rx1, 266, 984, 316), radius=25, fill=(10, 12, 26, 185), outline=(*acc, 165), width=2)
    d.text((rx1 + 23, 274), day_label, font=f_badge_hi, fill=(*acc, 245))

    # Editorial Title & Subtitle (y=350..530)
    f_title = load_font("NotoSerifDevanagari.ttf", 68, weight=800)
    f_sub = load_font("NotoSansDevanagari.ttf", 36, weight=600)

    next_y = draw_centered_text(d, ep["title_hi"], 356, f_title, (255, 248, 232, 255), max_w=880, line_gap=10)
    draw_centered_text(d, ep["subtitle_hi"], next_y + 6, f_sub, (*acc, 240), max_w=860, line_gap=8)

    # Subtle ornamental divider line
    div_y = next_y + 66
    d.line((360, div_y, 720, div_y), fill=(*acc, 130), width=2)
    d.ellipse((535, div_y - 5, 545, div_y + 5), fill=(*acc, 235))

    # Bottom safe footer pill (y=1392..1458, strictly above bottom 1480 safe line)
    f_cta = load_font("Inter-Variable.ttf", 32, weight=700)
    f_cta_hi = load_font("NotoSansDevanagari.ttf", 28, weight=600)

    cta_text = "kundlireports.com/"
    cbb = d.textbbox((0, 0), cta_text, font=f_cta)
    cw = cbb[2] - cbb[0] + 72
    cx1 = (W - cw) // 2
    d.rounded_rectangle((cx1, 1392, cx1 + cw, 1456), radius=32, fill=(10, 12, 24, 210), outline=(*acc, 210), width=2)
    d.text((cx1 + 36, 1404), cta_text, font=f_cta, fill=(*acc, 255))

    sub_cta = "मुफ्त जन्म कुंडली और विस्तृत रिपोर्ट"
    draw_centered_text(d, sub_cta, 1344, f_cta_hi, (235, 240, 255, 220), max_w=860, shadow=True)

    return img


def make_caption_png(text: str, theme_key: str, out_path: str):
    """Render a crisp HarfBuzz-shaped Devanagari kinetic caption card (1080x280 RGBA)."""
    th = THEMES[theme_key]
    acc = th["accent"]
    cw, ch = W, 280
    img = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    d = ImageDraw.Draw(img, "RGBA")

    f_cap = load_font("NotoSansDevanagari.ttf", 54, weight=800)
    lines = wrap_text(d, text, f_cap, max_w=810)
    if len(lines) > 2:
        f_cap = load_font("NotoSansDevanagari.ttf", 46, weight=800)
        lines = wrap_text(d, text, f_cap, max_w=830)

    line_sizes = [d.textbbox((0, 0), ln, font=f_cap) for ln in lines]
    max_tw = max((b[2] - b[0]) for b in line_sizes)
    line_hs = [(b[3] - b[1]) for b in line_sizes]
    gap = 16
    total_h = sum(line_hs) + gap * (len(lines) - 1)

    pad_x, pad_y = 48, 30
    box_w = min(890, max_tw + pad_x * 2)
    box_h = min(250, total_h + pad_y * 2)
    bx1 = (cw - box_w) // 2
    by1 = (ch - box_h) // 2

    # Soft glow behind card
    glow = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow, "RGBA")
    gd.rounded_rectangle((bx1 - 6, by1 - 6, bx1 + box_w + 6, by1 + box_h + 6), radius=34, fill=(*acc, 55))
    glow = glow.filter(ImageFilter.GaussianBlur(14))
    img = Image.alpha_composite(img, glow)

    d = ImageDraw.Draw(img, "RGBA")
    d.rounded_rectangle((bx1, by1, bx1 + box_w, by1 + box_h), radius=30, fill=(8, 10, 22, 224), outline=(*acc, 225), width=3)

    cur_y = by1 + (box_h - total_h) // 2
    for ln, b, lh in zip(lines, line_sizes, line_hs):
        tw = b[2] - b[0]
        tx = (cw - tw) // 2 - b[0]
        ty = cur_y - b[1]
        d.text((tx + 2, ty + 3), ln, font=f_cap, fill=(0, 0, 0, 210))
        d.text((tx, ty), ln, font=f_cap, fill=(255, 252, 245, 255))
        cur_y += lh + gap

    img.save(out_path, "PNG")


def make_cover_jpg(ep: dict, bg_rgb: Image.Image, mandala_rgba: Image.Image, out_path: str):
    """Custom 1080x1920 baseline RGB JPEG cover centered safely for 1:1 profile grid crop (y: 420..1500)."""
    th = THEMES[ep["theme"]]
    acc = th["accent"]

    # Center crop background to 1080x1920
    bw, bh = bg_rgb.size
    left = (bw - W) // 2
    top = (bh - H) // 2
    cover = bg_rgb.crop((left, top, left + W, top + H)).convert("RGBA")

    # Place radiant mandala centered inside 1:1 grid crop (y=960)
    m_small = mandala_rgba.resize((880, 880), Image.Resampling.LANCZOS)
    cover.alpha_composite(m_small, ((W - 880) // 2, 500))

    # High-contrast editorial card behind title inside 1:1 crop (y: 420..1500)
    shade = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shade, "RGBA")
    sd.rounded_rectangle((84, 520, 996, 1380), radius=48, fill=(6, 8, 18, 182), outline=(*acc, 210), width=3)
    cover = Image.alpha_composite(cover, shade)

    d = ImageDraw.Draw(cover, "RGBA")
    f_kicker = load_font("NotoSansDevanagari.ttf", 36, weight=700)
    f_sub = load_font("NotoSansDevanagari.ttf", 44, weight=600)
    f_url = load_font("Inter-Variable.ttf", 36, weight=700)

    # Kicker pill
    kicker = "वैदिक ज्योतिष • विशेष श्रृंखला"
    kbb = d.textbbox((0, 0), kicker, font=f_kicker)
    kw = kbb[2] - kbb[0] + 64
    kx1 = (W - kw) // 2
    d.rounded_rectangle((kx1, 580, kx1 + kw, 646), radius=33, fill=(14, 16, 32, 232), outline=(*acc, 220), width=2)
    d.text((kx1 + 32, 591), kicker, font=f_kicker, fill=(*acc, 255))

    # Dynamic bold title centered inside 1:1 square (never crowds crop)
    title_clean = vis_lagna(ep["title_hi"])
    tsize = 88
    while True:
        f_title = load_font("NotoSerifDevanagari.ttf", tsize, weight=800)
        if len(wrap_text(d, title_clean, f_title, 820)) <= 2 or tsize <= 64:
            break
        tsize -= 4
    ny = draw_centered_text(d, title_clean, 706, f_title, (255, 250, 238, 255), max_w=820, line_gap=18)
    ny = draw_centered_text(d, vis_lagna(ep["subtitle_hi"]), ny + 22, f_sub, (*acc, 250), max_w=800, line_gap=14)

    # Ornamental divider
    d.line((340, ny + 28, 740, ny + 28), fill=(*acc, 195), width=3)

    # Clean URL pill inside 1:1 square (y <= 1340, no trailing slash)
    url = "kundlireports.com"
    ubb = d.textbbox((0, 0), url, font=f_url)
    uw = ubb[2] - ubb[0] + 76
    ux1 = (W - uw) // 2
    uy1 = min(1240, max(ny + 64, 1180))
    d.rounded_rectangle((ux1, uy1, ux1 + uw, uy1 + 74), radius=37, fill=(10, 12, 24, 235), outline=(*acc, 235), width=3)
    d.text((ux1 + 38, uy1 + 15), url, font=f_url, fill=(*acc, 255))

    cover.convert("RGB").save(out_path, "JPEG", quality=92, progressive=False, subsampling=0)


async def synth_tts(text: str, out_mp3: str):
    """Synthesize native Hindi voiceover with hi-IN-MadhurNeural and capture word timings (with retries)."""
    text = normalize_tts_hi(text)
    last_err = None
    for attempt in range(8):
        try:
            comm = edge_tts.Communicate(text, VOICE, rate=TTS_RATE, pitch="+0Hz", boundary="WordBoundary")
            boundaries = []
            with open(out_mp3, "wb") as f:
                async for chunk in comm.stream():
                    ctype = chunk.get("type")
                    if ctype == "audio":
                        f.write(chunk["data"])
                    elif ctype in ("WordBoundary", "SentenceBoundary"):
                        off_s = chunk.get("offset", 0) / 1e7
                        dur_s = chunk.get("duration", 0) / 1e7
                        boundaries.append((off_s, off_s + dur_s, chunk.get("text", "")))
            if os.path.getsize(out_mp3) > 1000:
                return boundaries
        except Exception as e:  # noqa: BLE001
            last_err = e
        await asyncio.sleep(2 + attempt * 2)
    raise RuntimeError(f"TTS failed after retries: {last_err}")


def probe_duration(path: str) -> float:
    out = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "default=noprint_wrappers=1:nokey=1", path],
        text=True,
    ).strip()
    return float(out)


def synth_ambient_wav(duration_s: float, out_wav: str, seed: int):
    """Synthesize a warm, subtle Vedic cosmic tanpura drone + soft opening chime (48kHz stereo)."""
    sr = 48000
    n = int(sr * duration_s)
    t = np.linspace(0.0, duration_s, n, dtype=np.float32)

    # Subtle tanpura-inspired Sa-Pa-Sa drone (C2=65.4Hz, G2=98.0Hz, C3=130.8Hz, G3=196.0Hz)
    base_f = 65.41 if (seed % 2 == 0) else 73.42  # C2 or D2
    lfo1 = 0.75 + 0.25 * np.sin(2.0 * np.pi * 0.11 * t)
    lfo2 = 0.75 + 0.25 * np.sin(2.0 * np.pi * 0.08 * t + 1.4)

    drone_l = (
        0.34 * np.sin(2.0 * np.pi * base_f * t) * lfo1
        + 0.22 * np.sin(2.0 * np.pi * (base_f * 1.5) * t + 0.3) * lfo2
        + 0.16 * np.sin(2.0 * np.pi * (base_f * 2.0) * t + 0.7) * lfo1
        + 0.08 * np.sin(2.0 * np.pi * (base_f * 3.0) * t) * lfo2
    )
    drone_r = (
        0.34 * np.sin(2.0 * np.pi * (base_f * 1.0015) * t + 0.2) * lfo2
        + 0.22 * np.sin(2.0 * np.pi * (base_f * 1.501) * t + 0.5) * lfo1
        + 0.16 * np.sin(2.0 * np.pi * (base_f * 2.001) * t + 1.0) * lfo2
        + 0.08 * np.sin(2.0 * np.pi * (base_f * 3.001) * t) * lfo1
    )

    # Soft resonant opening shimmer bell (0.0 .. 2.8s)
    chime_env = np.exp(-t * 1.4) * (1.0 - np.exp(-t * 25.0))
    chime = (
        0.18 * np.sin(2.0 * np.pi * (base_f * 8.0) * t)
        + 0.10 * np.sin(2.0 * np.pi * (base_f * 12.0) * t)
    ) * chime_env

    # Gentle fade-in and fade-out
    env = np.ones(n, dtype=np.float32)
    fi = min(n, int(sr * 1.2))
    fo = min(n, int(sr * 1.8))
    env[:fi] = np.linspace(0.0, 1.0, fi, dtype=np.float32)
    env[-fo:] = np.linspace(1.0, 0.0, fo, dtype=np.float32)

    left = (drone_l + chime) * env * 0.18
    right = (drone_r + chime * 0.95) * env * 0.18

    stereo = np.stack([left, right], axis=1)
    pcm = np.clip(stereo * 32767.0, -32767, 32767).astype(np.int16)
    with wave.open(out_wav, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(pcm.tobytes())


def align_captions(captions: list, boundaries: list, voice_dur: float, pad_start: float = 0.25):
    """Map caption chunks to exact start/end seconds using word boundaries (or proportional fallback)."""
    n_caps = len(captions)
    if not n_caps:
        return []

    # Use word boundaries if available and sufficiently populated
    if len(boundaries) >= max(4, n_caps):
        # Assign cumulative character ratios of captions to cumulative character positions of boundaries
        total_b_chars = sum(max(1, len(b[2])) for b in boundaries)
        total_c_chars = sum(max(1, len(c)) for c in captions)
        b_cum = []
        acc = 0
        for s, e, txt in boundaries:
            acc += max(1, len(txt))
            b_cum.append((acc / total_b_chars, s, e))

        timings = []
        c_acc = 0
        prev_end = pad_start
        for idx, cap in enumerate(captions):
            c_acc += max(1, len(cap))
            ratio = c_acc / total_c_chars
            # Find boundary matching ratio
            end_t = voice_dur + pad_start
            for br, bs, be in b_cum:
                if br >= ratio:
                    end_t = be + pad_start
                    break
            if idx == n_caps - 1:
                end_t = voice_dur + pad_start + 0.35
            start_t = prev_end
            if end_t <= start_t + 0.8:
                end_t = start_t + 0.8
            timings.append((start_t, end_t))
            prev_end = end_t
        return timings

    # Clean proportional fallback
    total_chars = sum(max(1, len(c)) for c in captions)
    timings = []
    cur = pad_start
    for idx, cap in enumerate(captions):
        frac = max(1, len(cap)) / total_chars
        seg = voice_dur * frac
        end_t = cur + seg + (0.35 if idx == n_caps - 1 else 0.0)
        timings.append((cur, end_t))
        cur = end_t
    return timings


def build_adaptive_texts(ep: dict, hook_style: str, visual_preset: str, caption_style: str, cta_variant: str, hashtag_set: str):
    """Apply optimizer arms to TTS voiceover, visual captions, and IG caption with strict guardrails."""
    h_cfg = HOOK_STYLES.get(hook_style) or HOOK_STYLES[DEFAULT_ARMS["hook_style"]]
    v_cfg = VISUAL_PRESETS.get(visual_preset) or VISUAL_PRESETS[DEFAULT_ARMS["visual_preset"]]
    c_cfg = CAPTION_STYLES.get(caption_style) or CAPTION_STYLES[DEFAULT_ARMS["caption_style"]]
    cta_cfg = CTA_VARIANTS.get(cta_variant) or CTA_VARIANTS[DEFAULT_ARMS["cta_variant"]]
    tags = HASHTAG_SETS.get(hashtag_set) or HASHTAG_SETS[DEFAULT_ARMS["hashtag_set"]]

    # 1. Adapt TTS voiceover (pure Devanagari + ZWNJ lagna normalization)
    base_vo = ep["voiceover_hi"].strip()
    if cta_variant != DEFAULT_ARMS["cta_variant"]:
        # Replace final sentence (the default kundlireports.com CTA sentence) with chosen CTA variant
        sents = [x.strip() for x in re.split(r"(?<=।)\s+", base_vo) if x.strip()]
        if len(sents) >= 2 and "कुंडली रिपोर्ट्स डॉट कॉम" in sents[-1]:
            base_vo = " ".join(sents[:-1] + [cta_cfg["tts_line"]])
    tts_text = normalize_tts_hi((h_cfg["tts_prefix"] + base_vo).strip())

    # 2. Build clean visual caption chunks respecting visual_preset density
    vis_text = vis_lagna(tts_text)
    max_w = int(v_cfg["caption_max_words"])
    raw_clauses = [c.strip() for c in re.split(r"[।?!,;—]+", vis_text) if c.strip()]
    chunks = []
    for cl in raw_clauses:
        words = cl.split()
        i = 0
        while i < len(words):
            rem = len(words) - i
            if rem <= max_w:
                chunks.append(" ".join(words[i:]))
                break
            chunks.append(" ".join(words[i:i + max_w]))
            i += max_w
    while len(chunks) > 36:
        best = min(range(len(chunks) - 1), key=lambda k: len(chunks[k].split()) + len(chunks[k + 1].split()))
        chunks[best] = chunks[best] + " " + chunks[best + 1]
        del chunks[best + 1]
    captions_vis = [vis_lagna(c) for c in chunks] if chunks else [vis_lagna(c) for c in ep["captions_hi"]]

    # 3. Build Instagram caption with selected caption_style, cta_variant, and hashtag_set
    orig_lines = [ln.strip() for ln in ep["caption_ig"].splitlines() if ln.strip()]
    bullets = [ln for ln in orig_lines if ln.startswith("•")]
    if not bullets:
        bullets = [f"• {vis_lagna(ep['subtitle_hi'])}"]
    orig_tags = re.findall(r"#[\w\u0900-\u097F]+", ep["caption_ig"])
    # Pick 1 topic-specific tag from the episode + 4 tight niche tags = 5 total
    topic_tags = [t for t in orig_tags if t not in tags][:1]
    merged_tags = []
    for t in topic_tags + list(tags):
        if t not in merged_tags:
            merged_tags.append(t)
    tag_str = " ".join(merged_tags[:5])

    parts = [vis_lagna(ep["hook_hi"]), ""]
    parts.append(f"{c_cfg['header_icon']} {vis_lagna(ep['title_hi'])}")
    parts.extend(bullets[:3])
    parts.append("")
    if c_cfg["prompt_line"]:
        parts.append(c_cfg["prompt_line"])
    parts.append(cta_cfg["ig_line"])
    parts.append("")
    parts.append("🤖 AI-सहायता प्राप्त विज़ुअल्स और वॉइसओवर")
    parts.append("")
    parts.append(tag_str)
    ig_caption = vis_lagna("\n".join(parts))

    # Strict runtime guardrail enforcement before touching TTS or ffmpeg!
    assert_guardrails(
        tts_text,
        visual_texts=[vis_lagna(ep["title_hi"]), vis_lagna(ep["subtitle_hi"]), h_cfg["visual_badge"]] + captions_vis,
        ig_caption=ig_caption,
    )
    return tts_text, captions_vis, ig_caption, h_cfg, v_cfg


def render_episode(
    day: int,
    out_dir: str,
    episode_id: int = None,
    hook_style: str = DEFAULT_ARMS["hook_style"],
    visual_preset: str = DEFAULT_ARMS["visual_preset"],
    caption_style: str = DEFAULT_ARMS["caption_style"],
    cta_variant: str = DEFAULT_ARMS["cta_variant"],
    hashtag_set: str = DEFAULT_ARMS["hashtag_set"],
):
    t0 = time.time()
    target_ep_id = episode_id if episode_id is not None else day
    data = json.load(open(DATA_PATH, encoding="utf-8"))
    ep = next((x for x in data if x["day"] == target_ep_id), None)
    if not ep:
        raise SystemExit(f"Episode {target_ep_id} not found in {DATA_PATH}")

    tts_text, caps, ig_caption, h_cfg, v_cfg = build_adaptive_texts(
        ep, hook_style, visual_preset, caption_style, cta_variant, hashtag_set
    )

    os.makedirs(out_dir, exist_ok=True)
    tmp = tempfile.mkdtemp(prefix=f"kr_hi_d{day}_e{target_ep_id}_")
    try:
        # 1. Synthesize native Hindi TTS (always hi-IN-MadhurNeural, +0%, +0Hz)
        raw_voice_mp3 = os.path.join(tmp, "voice_raw.mp3")
        boundaries = asyncio.run(synth_tts(tts_text, raw_voice_mp3))
        voice_dur = probe_duration(raw_voice_mp3)
        pad_start = 0.30
        pad_end = 1.10
        total_dur = round(voice_dur + pad_start + pad_end, 2)
        print(
            f"Day {day} (Ep {target_ep_id}): TTS synthesized ({voice_dur:.2f}s, {len(boundaries)} boundaries) "
            f"arms=[{hook_style}/{visual_preset}/{caption_style}/{cta_variant}/{hashtag_set}] -> total {total_dur:.2f}s",
            flush=True,
        )

        # 2. Synthesize ambient Vedic drone + mix & normalize audio to -14 LUFS
        amb_wav = os.path.join(tmp, "ambient.wav")
        synth_ambient_wav(total_dur, amb_wav, seed=target_ep_id * 137)
        final_audio = os.path.join(tmp, "audio_master.m4a")
        amb_vol = float(v_cfg["ambient_vol"])

        audio_cmd = [
            "ffmpeg", "-y", "-v", "error",
            "-i", raw_voice_mp3,
            "-i", amb_wav,
            "-filter_complex",
            f"[0:a]aresample=48000,aformat=channel_layouts=stereo,highpass=f=80,adelay={int(pad_start*1000)}|{int(pad_start*1000)},apad=whole_dur={total_dur:.2f}[v];"
            f"[1:a]aresample=48000,aformat=channel_layouts=stereo,volume={amb_vol:.2f}[a];"
            f"[v][a]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11[out]",
            "-map", "[out]", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
            final_audio,
        ]
        subprocess.run(audio_cmd, check=True)

        # 3. Generate procedural cosmic layers + custom cover + caption PNGs
        bg_img = make_nebula_bg(ep["theme"], seed=target_ep_id * 997)
        bg_path = os.path.join(tmp, "bg.png")
        bg_img.save(bg_path, "PNG")

        mandala_img = make_vedic_mandala(ep["theme"], size=900)
        mandala_path = os.path.join(tmp, "mandala.png")
        mandala_img.save(mandala_path, "PNG")

        hud_img = make_hud_overlay(
            ep,
            display_day=day,
            badge_text=h_cfg["visual_badge"],
            accent_boost=float(v_cfg["accent_boost"]),
        )
        hud_path = os.path.join(tmp, "hud.png")
        hud_img.save(hud_path, "PNG")

        cover_path = os.path.join(out_dir, "cover.jpg")
        make_cover_jpg(ep, bg_img, mandala_img, cover_path)

        timings = align_captions(caps, boundaries, voice_dur, pad_start=pad_start)
        cap_paths = []
        for idx, ctext in enumerate(caps):
            cp = os.path.join(tmp, f"cap_{idx:02d}.png")
            make_caption_png(ctext, ep["theme"], cp)
            cap_paths.append(cp)

        # 4. Composite & encode 1080x1920 30fps H.264 High yuv420p MP4 via ffmpeg
        reel_path = os.path.join(out_dir, "reel.mp4")
        preset = os.environ.get("X264_PRESET", "medium")
        acc_rgb = _boost_rgb(THEMES[ep["theme"]]["accent"], float(v_cfg["accent_boost"]))
        acc_hex = "0x%02x%02x%02x" % acc_rgb
        mand_speed = float(v_cfg["mandala_speed"])
        pan_x = round(88.0 * float(v_cfg["bg_pan_amp"]), 1)
        pan_y = round(120.0 * float(v_cfg["bg_pan_amp"]), 1)

        n_frames = int(math.ceil(total_dur * FPS))
        cmd = [
            "ffmpeg", "-y", "-v", "error",
            "-i", bg_path,
            "-i", mandala_path,
            "-i", hud_path,
            "-i", final_audio,
        ]
        for cp in cap_paths:
            cmd.extend(["-i", cp])

        fc = []
        fc.append(
            f"[0:v]loop=loop={n_frames}:size=1:start=0,setpts=N/({FPS}*TB),"
            f"crop=1080:1920:x='108+{pan_x}*sin(t*0.18)':y='192+{pan_y}*cos(t*0.14)',format=yuv420p[bg]"
        )
        fc.append(
            f"[1:v]format=rgba,loop=loop={n_frames}:size=1:start=0,setpts=N/({FPS}*TB),"
            f"rotate='t*{mand_speed:.3f}':c=none:ow=900:oh=900[mand]"
        )
        fc.append("[bg][mand]overlay=x=(W-w)/2:y=465:format=auto[v1]")
        fc.append("[v1][2:v]overlay=0:0:eof_action=repeat:format=auto[v2]")

        prev = "v2"
        for idx, (st, en) in enumerate(timings):
            inp_idx = 4 + idx
            nxt = f"vc{idx}"
            fc.append(
                f"[{prev}][{inp_idx}:v]overlay=x=0:y=1050:eof_action=repeat:enable='between(t,{st:.2f},{en:.2f})':format=auto[{nxt}]"
            )
            prev = nxt

        fc.append(
            f"color=c={acc_hex}:s=800x6:r={FPS}:d={total_dur:.2f}[pb_fg];"
            f"color=c=white@0.22:s=800x6:r={FPS}:d={total_dur:.2f},format=rgba[pb_bg];"
            f"[pb_fg]format=rgba[pb_fg_a];"
            f"[pb_fg_a][pb_bg]hstack=inputs=2[pb_strip];"
            f"[pb_strip]crop=800:6:x='max(0,800-800*t/{total_dur:.2f})':y=0[pbar]"
        )
        fc.append(
            f"[{prev}][pbar]overlay=x=140:y=1474:format=auto,"
            f"fade=t=in:st=0:d=0.35,fade=t=out:st={max(0, total_dur-0.45):.2f}:d=0.45,format=yuv420p[vout]"
        )

        cmd.extend([
            "-filter_complex", ";".join(fc),
            "-map", "[vout]", "-map", "3:a",
            "-c:v", "libx264", "-profile:v", "high", "-level", "4.1",
            "-preset", preset, "-crf", "19", "-r", str(FPS),
            "-pix_fmt", "yuv420p", "-movflags", "+faststart",
            "-c:a", "copy", "-t", f"{total_dur:.2f}",
            reel_path,
        ])
        subprocess.run(cmd, check=True)

        # 5. Write Instagram caption + meta.json + info.json
        cap_path = os.path.join(out_dir, "caption.txt")
        with open(cap_path, "w", encoding="utf-8") as f:
            f.write(ig_caption.strip() + "\n")

        meta = {
            "day": day,
            "episode_id": target_ep_id,
            "date": ep["date"],
            "source": "render_hi",
            "voice": VOICE,
            "module": ep["module"],
            "cluster": module_to_cluster(ep["module"]),
            "title_hi": vis_lagna(ep["title_hi"]),
            "theme": ep["theme"],
            "hook_style": hook_style,
            "visual_preset": visual_preset,
            "caption_style": caption_style,
            "cta_variant": cta_variant,
            "hashtag_set": hashtag_set,
            "duration_s": total_dur,
            "render_seconds": round(time.time() - t0, 2),
        }
        for fname in ("meta.json", "info.json"):
            with open(os.path.join(out_dir, fname), "w", encoding="utf-8") as f:
                json.dump(meta, f, ensure_ascii=False, indent=2)

        print(
            f"DONE Day {day} / Ep {target_ep_id} ({ep['title_hi']}) in {time.time()-t0:.1f}s -> "
            f"{reel_path} ({os.path.getsize(reel_path):,} bytes), cover ({os.path.getsize(cover_path):,} bytes)",
            flush=True,
        )
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--day", type=int, required=True, help="Scheduled slot day (11-365)")
    ap.add_argument("--episode-id", type=int, default=None, help="Episode ID in reels_365_hi.json (defaults to --day)")
    ap.add_argument("--out", required=True)
    ap.add_argument("--hook-style", default=DEFAULT_ARMS["hook_style"])
    ap.add_argument("--visual-preset", default=DEFAULT_ARMS["visual_preset"])
    ap.add_argument("--caption-style", default=DEFAULT_ARMS["caption_style"])
    ap.add_argument("--cta-variant", default=DEFAULT_ARMS["cta_variant"])
    ap.add_argument("--hashtag-set", default=DEFAULT_ARMS["hashtag_set"])
    a = ap.parse_args()
    render_episode(
        day=a.day,
        out_dir=a.out,
        episode_id=a.episode_id,
        hook_style=a.hook_style,
        visual_preset=a.visual_preset,
        caption_style=a.caption_style,
        cta_variant=a.cta_variant,
        hashtag_set=a.hashtag_set,
    )


if __name__ == "__main__":
    main()
