#!/usr/bin/env python3
"""Sanity-check data/reels_365.json: 365 unique, complete entries whose assets exist."""
import json, os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'scripts'))
from render_reel import SHOT_FILES
d = json.load(open(os.path.join(ROOT, 'data', 'reels_365.json'), encoding='utf-8'))
err = []
if len(d) != 365: err.append(f'expected 365 entries, got {len(d)}')
if sorted(e['day'] for e in d) != list(range(1, 366)): err.append('days must be exactly 1..365')
for key in ('hook', 'caption'):
    vals = [e[key].strip().lower() for e in d]
    if len(set(vals)) != len(vals): err.append(f'duplicate {key}s found')
vos = [' | '.join(s['vo'] for s in e['scenes']).lower() for e in d]
if len(set(vos)) != len(vos): err.append('duplicate voiceover scripts found')
heads = [e['scenes'][0]['head'].lower() for e in d]
if len(set(heads)) != len(heads): err.append('duplicate on-screen hooks found')
bgs = set(f[:-4] for f in os.listdir(os.path.join(ROOT, 'assets', 'bg')))
for e in d:
    tag = f"day {e['day']}"
    for k in ('pillar', 'hook', 'scenes', 'caption', 'cover_title'):
        if not e.get(k): err.append(f'{tag}: empty {k}')
    sc = e['scenes']
    if not 5 <= len(sc) <= 7: err.append(f'{tag}: {len(sc)} scenes (want 5-7)')
    if sc[0]['kind'] != 'hook' or sc[-1]['kind'] != 'cta': err.append(f'{tag}: must start with hook and end with cta')
    for i, s in enumerate(sc):
        if not s.get('vo', '').strip() or not s.get('head', '').strip(): err.append(f'{tag} scene {i}: empty vo/head')
        if s['bg'] not in bgs: err.append(f'{tag} scene {i}: unknown bg {s["bg"]}')
        for k in ('shot', 'page'):
            if s.get(k) and s[k] not in SHOT_FILES: err.append(f'{tag} scene {i}: unknown {k} {s[k]}')
        if s['kind'] == 'list' and not s.get('items'): err.append(f'{tag} scene {i}: list without items')
    cap = e['caption']
    n_tags = len(re.findall(r'(?<!\w)#\w+', cap))
    if not 5 <= n_tags <= 8 and e['day'] > 3: err.append(f'{tag}: {n_tags} hashtags (want 5-8)')
    if len(cap) > 2200: err.append(f'{tag}: caption {len(cap)} chars > 2200')
    if 'AI' not in cap: err.append(f'{tag}: caption lacks AI disclosure')
    if e['day'] > 3 and not cap.rstrip().endswith('👇'): err.append(f'{tag}: caption must end with a comment question')
    words = sum(len(s['vo'].split()) for s in sc)
    if not 58 <= words <= 85: err.append(f'{tag}: {words} voiceover words (want ~60-82 for 24-31 s)')
if err:
    print('\n'.join(err)); sys.exit(1)
print(f'OK: {len(d)} entries, days 1-365, unique hooks/captions/scripts, all assets present')
