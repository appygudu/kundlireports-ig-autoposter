#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""English Deep-Dive Reel renderer (1080x1920, 30fps) for data/deepdive_365_en.json.

Matches the exact visual standard of scripts/render_deepdive_hi.py (animated cosmic nebula,
rotating Vedic mandala, 9:16 safe-zone HUD, 6 synced insight cards, kinetic captions,
kundlireports.com footer, custom 1080x1920 baseline JPEG cover, -14 LUFS stereo audio)
with crisp English typography and en-US-AndrewMultilingualNeural (+12% brisk pace) + retries.

Usage:
  python3 scripts/render_english_reel.py --day 1 --out out/en-day-001
"""
import argparse
import asyncio
import json
import math
import os
import shutil
import subprocess
import sys
import tempfile
import time

import edge_tts
from PIL import Image, ImageDraw, ImageFilter

SCRIPTS = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(SCRIPTS, ".."))
sys.path.insert(0, SCRIPTS)

import render_reel_hi as base  # noqa: E402

DATA_PATH = os.path.join(REPO, "data", "deepdive_365_en.json")
W, H, FPS = 1080, 1920, 30
VOICE = "en-US-AndrewMultilingualNeural"
TTS_RATE = os.environ.get("ENGLISH_TTS_RATE", "+35%")
SITE = "kundlireports.com"
SERIES_BADGE = "VEDIC DEEP DIVE  •  ENGLISH"

FORBIDDEN = [
    "apoorva", "sharma", "appyguru", "uber", "junglee",
    "adfactors", "krishnomics", "certified", "kundlireports.com/hi",
]


def guard(texts, ig_caption=""):
    combined = "\n".join(list(texts) + [ig_caption])
    low = combined.lower()
    for t in FORBIDDEN:
        if t in low:
            raise ValueError(f"GUARDRAIL VIOLATION: {t!r}")
    if ig_caption:
        if SITE not in ig_caption.lower():
            raise ValueError("GUARDRAIL VIOLATION: IG caption missing kundlireports.com")
        if len(ig_caption) > 2200 or ig_caption.count("#") > 30:
            raise ValueError("GUARDRAIL VIOLATION: IG caption length/hashtags")


def load_episode(day):
    data = json.load(open(DATA_PATH, encoding="utf-8"))
    ep = next((x for x in data if x["day"] == day), None)
    if not ep:
        raise SystemExit(f"English deep-dive day {day} not found in {DATA_PATH}")
    return ep


async def synth_tts(text, out_mp3):
    """en-US-AndrewMultilingualNeural at brisk pace with exponential-backoff retries."""
    last = None
    for attempt in range(8):
        try:
            comm = edge_tts.Communicate(text, VOICE, rate=TTS_RATE, pitch="+0Hz", boundary="WordBoundary")
            boundaries = []
            with open(out_mp3, "wb") as f:
                async for chunk in comm.stream():
                    if chunk.get("type") == "audio":
                        f.write(chunk["data"])
                    elif chunk.get("type") in ("WordBoundary", "SentenceBoundary"):
                        s = chunk.get("offset", 0) / 1e7
                        boundaries.append((s, s + chunk.get("duration", 0) / 1e7, chunk.get("text", "")))
            if os.path.exists(out_mp3) and os.path.getsize(out_mp3) > 1000:
                return boundaries
        except Exception as e:  # noqa: BLE001
            last = e
        delay = min(30, 2 ** min(attempt + 1, 5))
        print(f"edge-tts attempt {attempt + 1} failed ({last}); retrying in {delay}s...", flush=True)
        await asyncio.sleep(delay)
    raise RuntimeError(f"TTS failed after retries: {last}")


def _pill(d, text, font, cx, y, h, fill, outline, text_fill, pad=30):
    bb = d.textbbox((0, 0), text, font=font)
    tw = bb[2] - bb[0]
    x1 = cx - tw // 2 - pad
    d.rounded_rectangle((x1, y, x1 + tw + 2 * pad, y + h), radius=h // 2, fill=fill, outline=outline, width=2)
    d.text((cx - tw // 2 - bb[0], y + (h - (bb[3] - bb[1])) // 2 - bb[1]), text, font=font, fill=text_fill)
    return x1, x1 + tw + 2 * pad


def make_hud(ep):
    """Educational layout inside 9:16 safe zones: AI badge, day pill, series badge, title, footer."""
    th = base.THEMES[ep["theme"]]
    acc = th["accent"]
    soft = th["accent_soft"]
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img, "RGBA")

    f_ai = base.load_font("Inter-Variable.ttf", 24, weight=600)
    f_day = base.load_font("Inter-Variable.ttf", 26, weight=700)
    f_series = base.load_font("Inter-Variable.ttf", 30, weight=800)
    f_sub = base.load_font("Inter-Variable.ttf", 32, weight=600)
    f_site = base.load_font("Inter-Variable.ttf", 34, weight=700)
    f_site_sub = base.load_font("Inter-Variable.ttf", 26, weight=600)

    # Top row inside safe zone (y=260..310)
    d.rounded_rectangle((90, 262, 288, 308), radius=23, fill=(8, 10, 22, 175), outline=(*soft, 115), width=2)
    d.text((114, 270), "AI-generated", font=f_ai, fill=(235, 240, 255, 220))

    day_label = f"DAY {ep['day']}"
    bb = d.textbbox((0, 0), day_label, font=f_day)
    rw = bb[2] - bb[0] + 44
    d.rounded_rectangle((990 - rw, 260, 990, 310), radius=25, fill=(10, 12, 26, 185), outline=(*acc, 165), width=2)
    d.text((990 - rw + 22 - bb[0], 260 + (50 - (bb[3] - bb[1])) // 2 - bb[1]), day_label, font=f_day, fill=(*acc, 245))

    # Series pill
    _pill(d, SERIES_BADGE, f_series, W // 2, 332, 60, (14, 16, 32, 225), (*acc, 220), (*acc, 255), pad=36)

    # Topic title (auto-shrink to max 2 lines)
    title = ep["title_en"]
    size = 78
    while True:
        f_title = base.load_font("CormorantGaramond-Variable.ttf", size, weight=700)
        if len(base.wrap_text(d, title, f_title, 900)) <= 2 or size <= 50:
            break
        size -= 4
    ny = base.draw_centered_text(d, title, 418, f_title, (255, 248, 232, 255), max_w=900, line_gap=10)
    ny = base.draw_centered_text(d, ep["subtitle_en"], ny + 10, f_sub, (*soft, 240), max_w=880, line_gap=6)
    d.line((380, ny + 18, 700, ny + 18), fill=(*acc, 140), width=2)

    # Footer pill: kundlireports.com (above bottom safe line)
    base.draw_centered_text(d, "Free Vedic Birth Chart & Detailed Reports", 1408, f_site_sub,
                            (235, 240, 255, 225), max_w=860, shadow=True)
    _pill(d, SITE, f_site, W // 2, 1452, 62, (10, 12, 24, 225), (*acc, 220), (*acc, 255), pad=40)
    return img


def make_insight_card(text, idx, n, theme_key, header_en=None):
    """Synced key-insight card (1080x390 RGBA) positioned below kinetic captions."""
    th = base.THEMES[theme_key]
    acc = th["accent"]
    cw, ch = W, 390
    img = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    d = ImageDraw.Draw(img, "RGBA")
    f_h = base.load_font("Inter-Variable.ttf", 28, weight=800)
    size = 34
    while True:
        f = base.load_font("Inter-Variable.ttf", size, weight=500)
        lines = base.wrap_text(d, text, f, 820)
        if len(lines) <= 6 or size <= 24:
            break
        size -= 2
    sizes = [d.textbbox((0, 0), ln, font=f) for ln in lines]
    lhs = [b[3] - b[1] for b in sizes]
    gap = 10
    text_h = sum(lhs) + gap * max(0, len(lines) - 1)
    head_h = 42
    box_h = min(ch - 10, text_h + head_h + 52)
    box_w = 900
    bx1, by1 = (cw - box_w) // 2, (ch - box_h) // 2

    glow = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow, "RGBA")
    gd.rounded_rectangle((bx1 - 6, by1 - 6, bx1 + box_w + 6, by1 + box_h + 6), radius=36, fill=(*acc, 55))
    img = Image.alpha_composite(img, glow.filter(ImageFilter.GaussianBlur(14)))
    d = ImageDraw.Draw(img, "RGBA")
    d.rounded_rectangle((bx1, by1, bx1 + box_w, by1 + box_h), radius=32, fill=(8, 10, 22, 228), outline=(*acc, 225), width=3)

    head = f"{idx} / {n}  •  {header_en.upper()}" if header_en else f"KEY INSIGHT  {idx} / {n}"
    hb = d.textbbox((0, 0), head, font=f_h)
    d.text(((cw - (hb[2] - hb[0])) // 2 - hb[0], by1 + 20 - hb[1]), head, font=f_h, fill=(*acc, 255))
    y = by1 + 20 + head_h + 6
    for ln, b, lh in zip(lines, sizes, lhs):
        tw = b[2] - b[0]
        d.text(((cw - tw) // 2 - b[0], y - b[1]), ln, font=f, fill=(255, 252, 245, 255))
        y += lh + gap
    return img


def make_caption_png_en(text, theme_key, out_path):
    """Render crisp English kinetic caption card (1080x260 RGBA)."""
    th = base.THEMES[theme_key]
    acc = th["accent"]
    cw, ch = W, 260
    img = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    d = ImageDraw.Draw(img, "RGBA")

    f_cap = base.load_font("Inter-Variable.ttf", 48, weight=800)
    lines = base.wrap_text(d, text, f_cap, max_w=820)
    if len(lines) > 2:
        f_cap = base.load_font("Inter-Variable.ttf", 40, weight=800)
        lines = base.wrap_text(d, text, f_cap, max_w=840)

    line_sizes = [d.textbbox((0, 0), ln, font=f_cap) for ln in lines]
    max_tw = max((b[2] - b[0]) for b in line_sizes)
    line_hs = [(b[3] - b[1]) for b in line_sizes]
    gap = 14
    total_h = sum(line_hs) + gap * max(0, len(lines) - 1)

    pad_x, pad_y = 44, 28
    bx1 = max(84, (cw - max_tw) // 2 - pad_x)
    bx2 = min(cw - 84, (cw + max_tw) // 2 + pad_x)
    by1 = (ch - total_h) // 2 - pad_y
    by2 = (ch + total_h) // 2 + pad_y

    glow = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow, "RGBA")
    gd.rounded_rectangle((bx1 - 6, by1 - 6, bx2 + 6, by2 + 6), radius=34, fill=(*acc, 60))
    img = Image.alpha_composite(img, glow.filter(ImageFilter.GaussianBlur(14)))
    d = ImageDraw.Draw(img, "RGBA")
    d.rounded_rectangle((bx1, by1, bx2, by2), radius=30, fill=(6, 8, 18, 224), outline=(*acc, 230), width=3)

    y = by1 + pad_y
    for ln, b, lh in zip(lines, line_sizes, line_hs):
        tw = b[2] - b[0]
        d.text(((cw - tw) // 2 - b[0], y - b[1]), ln, font=f_cap, fill=(255, 250, 240, 255))
        y += lh + gap
    img.save(out_path, "PNG")


def make_cover(ep, bg_rgb, mandala, out_path):
    th = base.THEMES[ep["theme"]]
    acc = th["accent"]
    bw, bh = bg_rgb.size
    left, top = (bw - W) // 2, (bh - H) // 2
    cover = bg_rgb.crop((left, top, left + W, top + H)).convert("RGBA")
    m = mandala.resize((880, 880), Image.Resampling.LANCZOS)
    cover.alpha_composite(m, ((W - 880) // 2, 500))
    shade = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shade, "RGBA")
    sd.rounded_rectangle((84, 520, 996, 1380), radius=48, fill=(6, 8, 18, 185), outline=(*acc, 210), width=3)
    cover = Image.alpha_composite(cover, shade)
    d = ImageDraw.Draw(cover, "RGBA")
    f_k = base.load_font("Inter-Variable.ttf", 32, weight=800)
    f_s = base.load_font("Inter-Variable.ttf", 38, weight=600)
    f_u = base.load_font("Inter-Variable.ttf", 36, weight=700)
    _pill(d, SERIES_BADGE, f_k, W // 2, 578, 64, (14, 16, 32, 225), (*acc, 210), (*acc, 255), pad=34)

    title = ep["title_en"]
    size = 92
    while True:
        f_t = base.load_font("CormorantGaramond-Variable.ttf", size, weight=700)
        if len(base.wrap_text(d, title, f_t, 820)) <= 2 or size <= 60:
            break
        size -= 4
    ny = base.draw_centered_text(d, title, 706, f_t, (255, 250, 238, 255), max_w=820, line_gap=16)
    ny = base.draw_centered_text(d, ep["subtitle_en"], ny + 26, f_s, (*acc, 250), max_w=800, line_gap=12)
    d.line((340, ny + 32, 740, ny + 32), fill=(*acc, 190), width=3)
    uy = min(1235, max(ny + 72, 1165))
    _pill(d, SITE, f_u, W // 2, uy, 74, (10, 12, 24, 235), (*acc, 235), (*acc, 255), pad=38)
    cover.convert("RGB").save(out_path, "JPEG", quality=92, progressive=False, subsampling=0)


def render(day, out_dir):
    t0 = time.time()
    ep = load_episode(day)
    tts_text = ep["voiceover_en"].strip()
    ig_caption = ep["caption_ig"].strip()
    guard([tts_text, ep["title_en"], ep["subtitle_en"]] + ep["insights_en"] + ep["captions_en"], ig_caption)

    os.makedirs(out_dir, exist_ok=True)
    tmp = tempfile.mkdtemp(prefix=f"kr_en_{day}_")
    try:
        raw = os.path.join(tmp, "voice_raw.mp3")
        boundaries = asyncio.run(synth_tts(tts_text, raw))
        voice_dur = base.probe_duration(raw)
        pad_start, pad_end = 0.30, 0.90
        total_dur = round(voice_dur + pad_start + pad_end, 2)
        words = len(tts_text.split())
        wpm = round(words / voice_dur * 60, 1)
        print(f"English day {day}: TTS {voice_dur:.2f}s, {words} words, {wpm} WPM, rate {TTS_RATE} -> total {total_dur:.2f}s", flush=True)
        if not (65.0 <= total_dur <= 115.0):
            raise RuntimeError(f"Duration {total_dur}s outside strict 65..115s window")

        amb = os.path.join(tmp, "ambient.wav")
        base.synth_ambient_wav(total_dur, amb, seed=day * 157)
        audio = os.path.join(tmp, "audio_master.m4a")
        subprocess.run([
            "ffmpeg", "-y", "-v", "error", "-i", raw, "-i", amb, "-filter_complex",
            f"[0:a]aresample=48000,aformat=channel_layouts=stereo,highpass=f=80,adelay={int(pad_start*1000)}|{int(pad_start*1000)},apad=whole_dur={total_dur:.2f}[v];"
            f"[1:a]aresample=48000,aformat=channel_layouts=stereo,volume=0.12[a];"
            f"[v][a]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11[out]",
            "-map", "[out]", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2", audio], check=True)

        bg = base.make_nebula_bg(ep["theme"], seed=day * 1009)
        bg_path = os.path.join(tmp, "bg.png")
        bg.save(bg_path, "PNG")
        mandala = base.make_vedic_mandala(ep["theme"], size=760)
        mandala_path = os.path.join(tmp, "mandala.png")
        mandala.save(mandala_path, "PNG")

        hud = make_hud(ep)
        hud_path = os.path.join(tmp, "hud.png")
        hud.save(hud_path, "PNG")

        cover_path = os.path.join(out_dir, "cover.jpg")
        make_cover(ep, bg, base.make_vedic_mandala(ep["theme"], size=900), cover_path)

        # Sync 6 insight cards across [hook] + 6 insights + [closing]
        insights = list(ep["insights_en"])
        card_headers = list(ep.get("card_headers_en") or [])
        segs = [ep["hook_en"]] + insights + [ep["closing_en"]]
        total_b = sum(max(1, len(b[2])) for b in boundaries) if boundaries else 0
        timeline = []
        acc_b = 0
        for s_b, e_b, txt_b in boundaries:
            a0 = acc_b / total_b
            acc_b += max(1, len(txt_b))
            timeline.append((a0, acc_b / total_b, s_b, e_b))

        def _t_at(r):
            for a0, a1, s_b, e_b in timeline:
                if r <= a1:
                    return s_b if a1 <= a0 else s_b + (e_b - s_b) * max(0.0, (r - a0) / (a1 - a0))
            return voice_dur

        total_c = sum(max(1, len(x)) for x in segs)
        spans, c_acc = [], 0
        for seg in segs:
            s0 = _t_at(c_acc / total_c) if timeline else (c_acc / total_c) * voice_dur
            c_acc += max(1, len(seg))
            s1 = _t_at(c_acc / total_c) if timeline else (c_acc / total_c) * voice_dur
            spans.append((s0 + pad_start, s1 + pad_start))

        mid = spans[1:1 + len(insights)]
        cards = []
        for i, (s, e) in enumerate(mid):
            cp = os.path.join(tmp, f"ins_{i:02d}.png")
            hdr = card_headers[i] if i < len(card_headers) else None
            make_insight_card(insights[i], i + 1, len(insights), ep["theme"], header_en=hdr).save(cp, "PNG")
            cards.append((cp, s, e + 0.12))

        caps = list(ep["captions_en"])
        timings = base.align_captions(caps, boundaries, voice_dur, pad_start=pad_start)
        cap_paths = []
        for i, c in enumerate(caps):
            cp = os.path.join(tmp, f"cap_{i:02d}.png")
            make_caption_png_en(c, ep["theme"], cp)
            cap_paths.append(cp)

        reel_path = os.path.join(out_dir, "reel.mp4")
        preset = os.environ.get("X264_PRESET", "medium")
        acc_hex = "0x%02x%02x%02x" % tuple(base.THEMES[ep["theme"]]["accent"])
        n_frames = int(math.ceil(total_dur * FPS))
        cmd = ["ffmpeg", "-y", "-v", "error", "-i", bg_path, "-i", mandala_path, "-i", hud_path, "-i", audio]
        for cp, _, _ in cards:
            cmd += ["-i", cp]
        for cp in cap_paths:
            cmd += ["-i", cp]
        fc = [
            f"[0:v]loop=loop={n_frames}:size=1:start=0,setpts=N/({FPS}*TB),crop=1080:1920:x='108+80*sin(t*0.18)':y='192+110*cos(t*0.14)',format=yuv420p[bg]",
            f"[1:v]format=rgba,loop=loop={n_frames}:size=1:start=0,setpts=N/({FPS}*TB),rotate='t*0.12':c=none:ow=760:oh=760[mand]",
            "[bg][mand]overlay=x=(W-w)/2:y=560:format=auto[v1]",
            "[v1][2:v]overlay=0:0:eof_action=repeat:format=auto[v2]",
        ]
        prev = "v2"
        idx = 4
        for k, (_, s, e) in enumerate(cards):
            nxt = f"vi{k}"
            fc.append(f"[{prev}][{idx}:v]overlay=x=0:y=965:eof_action=repeat:enable='between(t,{s:.2f},{e:.2f})':format=auto[{nxt}]")
            prev = nxt
            idx += 1
        for k, (s, e) in enumerate(timings):
            nxt = f"vc{k}"
            fc.append(f"[{prev}][{idx}:v]overlay=x=0:y=690:eof_action=repeat:enable='between(t,{s:.2f},{e:.2f})':format=auto[{nxt}]")
            prev = nxt
            idx += 1
        fc.append(
            f"color=c={acc_hex}:s=800x6:r={FPS}:d={total_dur:.2f}[pb_fg];"
            f"color=c=white@0.22:s=800x6:r={FPS}:d={total_dur:.2f},format=rgba[pb_bg];"
            f"[pb_fg]format=rgba[pb_fg_a];[pb_fg_a][pb_bg]hstack=inputs=2[pb_strip];"
            f"[pb_strip]crop=800:6:x='max(0,800-800*t/{total_dur:.2f})':y=0[pbar]")
        fc.append(f"[{prev}][pbar]overlay=x=140:y=1532:format=auto,fade=t=in:st=0:d=0.35,"
                  f"fade=t=out:st={max(0, total_dur-0.45):.2f}:d=0.45,format=yuv420p[vout]")
        cmd += ["-filter_complex", ";".join(fc), "-map", "[vout]", "-map", "3:a",
                "-c:v", "libx264", "-profile:v", "high", "-level", "4.1", "-preset", preset, "-crf", "19",
                "-r", str(FPS), "-pix_fmt", "yuv420p", "-movflags", "+faststart", "-c:a", "copy",
                "-t", f"{total_dur:.2f}", reel_path]
        subprocess.run(cmd, check=True)

        with open(os.path.join(out_dir, "caption.txt"), "w", encoding="utf-8") as f:
            f.write(ig_caption + "\n")
        meta = {
            "day": day, "series": "english_deepdive", "date": ep["date"], "category": ep["category"],
            "topic_en": ep["title_en"], "theme": ep["theme"], "voice": VOICE, "tts_rate": TTS_RATE,
            "voice_duration_s": round(voice_dur, 2), "voice_words": words, "voice_wpm": wpm,
            "duration_s": total_dur, "insight_cards": len(cards), "caption_chunks": len(caps),
            "render_seconds": round(time.time() - t0, 2),
        }
        with open(os.path.join(out_dir, "meta.json"), "w", encoding="utf-8") as f:
            json.dump(meta, f, ensure_ascii=False, indent=2)
        print(f"DONE English day {day} ({ep['title_en']}) in {time.time()-t0:.1f}s -> {reel_path} "
              f"({os.path.getsize(reel_path):,} bytes)", flush=True)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--day", type=int, required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    if not (1 <= a.day <= 365):
        raise SystemExit("day must be 1..365")
    render(a.day, a.out)


if __name__ == "__main__":
    main()
