#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Deep-Dive informative Hindi Reel renderer (1080x1920, 30fps) for data/deepdive_365_hi.json.

Reuses the proven cosmic visuals, HarfBuzz/raqm Devanagari shaping, ambient drone and caption
alignment of scripts/render_reel_hi.py, but draws its own educational layout (series/category
header, topic title, key-insight card, kundlireports.com footer) and speaks with
hi-IN-MadhurNeural at a brisk native pace (rate +30%, brisk native pace).

Usage:
  python3 scripts/render_deepdive_hi.py --day 1 --out out/deepdive-day-001
"""
import argparse
import asyncio
import json
import math
import os
import re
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
from optimizer_presets import normalize_tts_hi, vis_lagna  # noqa: E402

DATA_PATH = os.path.join(REPO, "data", "deepdive_365_hi.json")
W, H, FPS = 1080, 1920, 30
VOICE = "hi-IN-MadhurNeural"
TTS_RATE = os.environ.get("DEEPDIVE_TTS_RATE", "+30%")
SITE = "kundlireports.com"
SERIES_BADGE = "डीप डाइव • जानकारी श्रृंखला"

FORBIDDEN = ["apoorva", "sharma", "appyguru", "uber", "junglee", "adfactors", "krishnomics",
             "certified", "kundlireports.com/hi"]


def guard(texts, ig_caption=""):
    combined = "\n".join(list(texts) + [ig_caption])
    low = combined.lower()
    for t in FORBIDDEN:
        if t in low:
            raise ValueError(f"GUARDRAIL VIOLATION: {t!r}")
    if ig_caption:
        if SITE not in ig_caption:
            raise ValueError("GUARDRAIL VIOLATION: IG caption missing kundlireports.com")
        if len(ig_caption) > 2200 or ig_caption.count("#") > 30:
            raise ValueError("GUARDRAIL VIOLATION: IG caption length/hashtags")


def load_episode(day):
    data = json.load(open(DATA_PATH, encoding="utf-8"))
    ep = next((x for x in data if x["day"] == day), None)
    if not ep:
        raise SystemExit(f"Deep-dive day {day} not found in {DATA_PATH}")
    return ep


async def synth_tts(text, out_mp3):
    """hi-IN-MadhurNeural at a brisk pace, with retries (the free speech service sometimes drops a request)."""
    text = normalize_tts_hi(text)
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
            if os.path.getsize(out_mp3) > 1000:
                return boundaries
        except Exception as e:  # noqa: BLE001
            last = e
        await asyncio.sleep(2 + attempt * 2)
    raise RuntimeError(f"TTS failed after retries: {last}")


def _pill(d, text, font, cx, y, h, fill, outline, text_fill, pad=30):
    bb = d.textbbox((0, 0), text, font=font)
    tw = bb[2] - bb[0]
    x1 = cx - tw // 2 - pad
    d.rounded_rectangle((x1, y, x1 + tw + 2 * pad, y + h), radius=h // 2, fill=fill, outline=outline, width=2)
    d.text((cx - tw // 2 - bb[0], y + (h - (bb[3] - bb[1])) // 2 - bb[1]), text, font=font, fill=text_fill)
    return x1, x1 + tw + 2 * pad


def make_hud(ep):
    """Educational layout inside the 9:16 safe zone: AI label, series header, topic, key-insight card, site footer."""
    th = base.THEMES[ep["theme"]]
    acc = th["accent"]
    soft = th["accent_soft"]
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img, "RGBA")

    f_ai = base.load_font("Inter-Variable.ttf", 24, weight=600)
    f_small = base.load_font("NotoSansDevanagari.ttf", 28, weight=700)
    f_series = base.load_font("NotoSansDevanagari.ttf", 38, weight=800)
    f_sub = base.load_font("NotoSansDevanagari.ttf", 34, weight=600)
    f_site = base.load_font("Inter-Variable.ttf", 34, weight=700)
    f_site_hi = base.load_font("NotoSansDevanagari.ttf", 28, weight=600)
    f_card_h = base.load_font("NotoSansDevanagari.ttf", 30, weight=700)
    f_card = base.load_font("NotoSansDevanagari.ttf", 36, weight=600)

    # top row
    d.rounded_rectangle((90, 262, 288, 308), radius=23, fill=(8, 10, 22, 175), outline=(*soft, 115), width=2)
    d.text((114, 270), "AI-generated", font=f_ai, fill=(235, 240, 255, 220))
    day_label = f"दिन {ep['day']}"
    bb = d.textbbox((0, 0), day_label, font=f_small)
    rw = bb[2] - bb[0] + 44
    d.rounded_rectangle((990 - rw, 260, 990, 310), radius=25, fill=(10, 12, 26, 185), outline=(*acc, 165), width=2)
    d.text((990 - rw + 22, 268), day_label, font=f_small, fill=(*acc, 245))

    # series / category header
    _pill(d, SERIES_BADGE, f_series, W // 2, 330, 64, (14, 16, 32, 225), (*acc, 220), (*acc, 255), pad=36)

    # topic title (shrink if long)
    title = vis_lagna(ep["title_hi"])
    size = 76
    while True:
        f_title = base.load_font("NotoSerifDevanagari.ttf", size, weight=800)
        if len(base.wrap_text(d, title, f_title, 900)) <= 2 or size <= 52:
            break
        size -= 4
    ny = base.draw_centered_text(d, title, 424, f_title, (255, 248, 232, 255), max_w=900, line_gap=10)
    ny = base.draw_centered_text(d, vis_lagna(ep["subtitle_hi"]), ny + 8, f_sub, (*soft, 240), max_w=880, line_gap=6)
    d.line((380, ny + 18, 700, ny + 18), fill=(*acc, 140), width=2)

    # key-insight card (lower middle, above captions which sit at y~1050? -> card placed under captions)
    insights = [vis_lagna(s) for s in ep["insights_hi"]]
    card_top, card_bot = 1330, 1330  # placeholder, computed below
    return img, d, dict(acc=acc, soft=soft, f_card_h=f_card_h, f_card=f_card, f_site=f_site,
                        f_site_hi=f_site_hi, insights=insights)


def finish_hud(img, st, ep):
    d = ImageDraw.Draw(img, "RGBA")
    acc, soft = st["acc"], st["soft"]
    # footer pill: kundlireports.com
    _pill(d, SITE, st["f_site"], W // 2, 1452, 62, (10, 12, 24, 225), (*acc, 220), (*acc, 255), pad=40)
    base.draw_centered_text(d, "मुफ्त जन्म कुंडली और विस्तृत रिपोर्ट", 1406, st["f_site_hi"], (235, 240, 255, 225),
                            max_w=860, shadow=True)
    return img


def make_insight_card(text, idx, n, theme_key, header_hi=None):
    """Key-insight card shown in sync with each insight (1080x390 RGBA)."""
    th = base.THEMES[theme_key]
    acc = th["accent"]
    cw, ch = W, 390
    img = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    d = ImageDraw.Draw(img, "RGBA")
    f_h = base.load_font("NotoSansDevanagari.ttf", 30, weight=800)
    size = 40
    while True:
        f = base.load_font("NotoSansDevanagari.ttf", size, weight=600)
        lines = base.wrap_text(d, text, f, 820)
        if len(lines) <= 5 or size <= 28:
            break
        size -= 2
    sizes = [d.textbbox((0, 0), ln, font=f) for ln in lines]
    lhs = [b[3] - b[1] for b in sizes]
    gap = 12
    text_h = sum(lhs) + gap * (len(lines) - 1)
    head_h = 46
    box_h = min(ch - 10, text_h + head_h + 52)
    box_w = 900
    bx1, by1 = (cw - box_w) // 2, (ch - box_h) // 2
    glow = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow, "RGBA")
    gd.rounded_rectangle((bx1 - 6, by1 - 6, bx1 + box_w + 6, by1 + box_h + 6), radius=36, fill=(*acc, 55))
    img = Image.alpha_composite(img, glow.filter(ImageFilter.GaussianBlur(14)))
    d = ImageDraw.Draw(img, "RGBA")
    d.rounded_rectangle((bx1, by1, bx1 + box_w, by1 + box_h), radius=32, fill=(8, 10, 22, 226), outline=(*acc, 225), width=3)
    head = f"{idx} / {n} • {header_hi}" if header_hi else f"मुख्य बात {idx} / {n}"
    hb = d.textbbox((0, 0), head, font=f_h)
    d.text(((cw - (hb[2] - hb[0])) // 2 - hb[0], by1 + 20 - hb[1]), head, font=f_h, fill=(*acc, 255))
    y = by1 + 20 + head_h + 6
    for ln, b, lh in zip(lines, sizes, lhs):
        tw = b[2] - b[0]
        d.text(((cw - tw) // 2 - b[0], y - b[1]), ln, font=f, fill=(255, 252, 245, 255))
        y += lh + gap
    return img


def make_cover(ep, bg_rgb, mandala):
    th = base.THEMES[ep["theme"]]
    acc = th["accent"]
    bw, bh = bg_rgb.size
    left, top = (bw - W) // 2, (bh - H) // 2
    cover = bg_rgb.crop((left, top, left + W, top + H)).convert("RGBA")
    m = mandala.resize((880, 880), Image.Resampling.LANCZOS)
    cover.alpha_composite(m, ((W - 880) // 2, 500))
    shade = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shade, "RGBA")
    sd.rounded_rectangle((84, 520, 996, 1380), radius=48, fill=(6, 8, 18, 182), outline=(*acc, 210), width=3)
    cover = Image.alpha_composite(cover, shade)
    d = ImageDraw.Draw(cover, "RGBA")
    f_k = base.load_font("NotoSansDevanagari.ttf", 38, weight=700)
    f_s = base.load_font("NotoSansDevanagari.ttf", 42, weight=600)
    f_u = base.load_font("Inter-Variable.ttf", 36, weight=700)
    _pill(d, SERIES_BADGE, f_k, W // 2, 575, 66, (14, 16, 32, 232), (*acc, 220), (*acc, 255), pad=34)
    title_clean = vis_lagna(ep["title_hi"])
    tsize = 88
    while True:
        f_t = base.load_font("NotoSerifDevanagari.ttf", tsize, weight=800)
        if len(base.wrap_text(d, title_clean, f_t, 820)) <= 2 or tsize <= 64:
            break
        tsize -= 4
    ny = base.draw_centered_text(d, title_clean, 700, f_t, (255, 250, 238, 255), max_w=820, line_gap=18)
    ny = base.draw_centered_text(d, vis_lagna(ep["subtitle_hi"]), ny + 22, f_s, (*acc, 250), max_w=800, line_gap=14)
    d.line((340, ny + 28, 740, ny + 28), fill=(*acc, 190), width=3)
    uy = min(1230, max(ny + 64, 1160))
    _pill(d, SITE, f_u, W // 2, uy, 74, (10, 12, 24, 235), (*acc, 235), (*acc, 255), pad=38)
    cover.convert("RGB").save(ep["_cover_path"], "JPEG", quality=92, progressive=False, subsampling=0)


def sentence_spans(text, boundaries, voice_dur, pad_start):
    """Approximate start/end of each spoken sentence by mapping sentence character shares onto
    the word-boundary timeline (edge-tts word boundaries carry no punctuation)."""
    sents = [x.strip() for x in re.split(r"(?<=[।?!])\s+", text) if x.strip()]
    if not boundaries or not sents:
        return []
    total_b = sum(max(1, len(b[2])) for b in boundaries)
    timeline = []
    acc = 0
    for s, e, txt in boundaries:
        a0 = acc / total_b
        acc += max(1, len(txt))
        timeline.append((a0, acc / total_b, s, e))

    def t_at(r):
        for a0, a1, s, e in timeline:
            if r <= a1:
                if a1 <= a0:
                    return s
                return s + (e - s) * max(0.0, (r - a0) / (a1 - a0))
        return voice_dur

    total_c = sum(max(1, len(x)) for x in sents)
    spans, c = [], 0
    for x in sents:
        s0 = t_at(c / total_c)
        c += max(1, len(x))
        s1 = t_at(c / total_c)
        spans.append((s0 + pad_start, s1 + pad_start))
    return spans


def render(day, out_dir):
    t0 = time.time()
    ep = load_episode(day)
    tts_text = vis_lagna(ep["voiceover_hi"]).strip()
    ig_caption = ep["caption_ig"].strip()
    guard([tts_text, ep["title_hi"], ep["subtitle_hi"]] + ep["insights_hi"] + ep["captions_hi"], ig_caption)

    os.makedirs(out_dir, exist_ok=True)
    tmp = tempfile.mkdtemp(prefix=f"kr_dd_{day}_")
    try:
        raw = os.path.join(tmp, "voice_raw.mp3")
        boundaries = asyncio.run(synth_tts(tts_text, raw))
        voice_dur = base.probe_duration(raw)
        pad_start, pad_end = 0.30, 0.9
        total_dur = round(voice_dur + pad_start + pad_end, 2)
        words = len(tts_text.split())
        wpm = round(words / voice_dur * 60, 1)
        print(f"Deep-dive day {day}: TTS {voice_dur:.2f}s, {words} words, {wpm} WPM, rate {TTS_RATE} -> total {total_dur:.2f}s", flush=True)

        amb = os.path.join(tmp, "ambient.wav")
        base.synth_ambient_wav(total_dur, amb, seed=day * 131)
        audio = os.path.join(tmp, "audio_master.m4a")
        subprocess.run([
            "ffmpeg", "-y", "-v", "error", "-i", raw, "-i", amb, "-filter_complex",
            f"[0:a]aresample=48000,aformat=channel_layouts=stereo,highpass=f=80,adelay={int(pad_start*1000)}|{int(pad_start*1000)},apad=whole_dur={total_dur:.2f}[v];"
            f"[1:a]aresample=48000,aformat=channel_layouts=stereo,volume=0.12[a];"
            f"[v][a]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11[out]",
            "-map", "[out]", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2", audio], check=True)

        bg = base.make_nebula_bg(ep["theme"], seed=day * 991)
        bg_path = os.path.join(tmp, "bg.png")
        bg.save(bg_path, "PNG")
        mandala = base.make_vedic_mandala(ep["theme"], size=760)
        mandala_path = os.path.join(tmp, "mandala.png")
        mandala.save(mandala_path, "PNG")

        hud, _, st = make_hud(ep)
        hud = finish_hud(hud, st, ep)
        hud_path = os.path.join(tmp, "hud.png")
        hud.save(hud_path, "PNG")

        cover_path = os.path.join(out_dir, "cover.jpg")
        ep["_cover_path"] = cover_path
        make_cover(ep, bg, base.make_vedic_mandala(ep["theme"], size=900))

        # insight cards timed accurately by character-share across [hook] + insights + [closing]
        insights = [vis_lagna(s) for s in ep["insights_hi"]]
        card_headers = [vis_lagna(h) for h in (ep.get("card_headers_hi") or [])]
        segs = [vis_lagna(ep["hook_hi"])] + insights + [vis_lagna(ep["closing_hi"])]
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
            make_insight_card(insights[i], i + 1, len(insights), ep["theme"], header_hi=hdr).save(cp, "PNG")
            cards.append((cp, s, e + 0.12))

        caps = [vis_lagna(c) for c in ep["captions_hi"]]
        timings = base.align_captions(caps, boundaries, voice_dur, pad_start=pad_start)
        cap_paths = []
        for i, c in enumerate(caps):
            cp = os.path.join(tmp, f"cap_{i:02d}.png")
            base.make_caption_png(c, ep["theme"], cp)
            cap_paths.append(cp)

        reel_path = os.path.join(out_dir, "reel.mp4")
        preset = os.environ.get("X264_PRESET", "medium")
        acc_hex = "0x%02x%02x%02x" % tuple(th for th in base.THEMES[ep["theme"]]["accent"])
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
            fc.append(f"[{prev}][{idx}:v]overlay=x=0:y=700:eof_action=repeat:enable='between(t,{s:.2f},{e:.2f})':format=auto[{nxt}]")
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
            "day": day, "series": "deepdive", "date": ep["date"], "category": ep["category"],
            "topic_hi": ep["title_hi"], "theme": ep["theme"], "voice": VOICE, "tts_rate": TTS_RATE,
            "voice_duration_s": round(voice_dur, 2), "voice_words": words, "voice_wpm": wpm,
            "duration_s": total_dur, "insight_cards": len(cards), "sentence_spans": len(spans),
            "render_seconds": round(time.time() - t0, 2),
        }
        with open(os.path.join(out_dir, "meta.json"), "w", encoding="utf-8") as f:
            json.dump(meta, f, ensure_ascii=False, indent=2)
        print(f"DONE deep-dive day {day} ({ep['title_hi']}) in {time.time()-t0:.1f}s -> {reel_path} "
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
