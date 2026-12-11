"""Builds data/reels_365.json. Run: python3 tools/build_dataset.py"""
import json, os, re, sys, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gen_part8 as G
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FLAG = json.load(open(os.path.join(ROOT, "tools", "flagship.json"), encoding="utf-8"))

# spread each series evenly across the year (stable, deterministic interleave)
by = collections.OrderedDict()
for series, r in G.REELS: by.setdefault(series, []).append(r)
keyed = []
for si, (series, items) in enumerate(by.items()):
    n = len(items)
    for k, r in enumerate(items):
        keyed.append(((k + 0.5) / n + si * 0.0007, series, r))
keyed.sort(key=lambda x: x[0])
# avoid the same series twice in a row
order = []
pool = keyed[:]
while pool:
    for j, item in enumerate(pool):
        if not order or order[-1][1] != item[1] or j == len(pool) - 1:
            order.append(pool.pop(j)); break
BEATS = [
 ("Save this", "Come back to it when you open your chart.", "Save this, and come back to it when you open your own chart."),
 ("Share this", "Someone you know needs this today.", "Share this with the one friend who always asks about astrology."),
 ("Check yours", "It takes under a minute, free.", "Check this in your own chart. It takes under a minute, and it's free."),
 ("Remember", "One factor never decides a whole chart.", "Remember: one factor never decides a whole chart. Read it together."),
 ("Your turn", "Find it in your chart, then comment.", "Your turn: find this in your chart, then tell us what you see."),
 ("Save for later", "Your future self will thank you.", "Save this for later. It's easy to forget, and useful to know."),
 ("Send it on", "To family who still read Sun signs.", "Send this to family who still read only their Sun sign."),
 ("Quick tip", "Use your exact birth time.", "Quick tip: use your exact birth time, from a certificate if possible."),
]
def words(e): return sum(len(s["vo"].split()) for s in e["scenes"])
bi = 0
def pad(r):
    global bi
    while words(r) < 64 and len(r["scenes"]) < 7:
        h, sub, vo = BEATS[bi % len(BEATS)]; bi += 1
        r["scenes"].insert(len(r["scenes"]) - 1, dict(kind="title", bg="starmap" if bi % 2 else "navagraha", head=h, sub=sub, vo=vo))
    return r
order = [(k, s, pad(r)) for k, s, r in order]
out = []
for d, e in enumerate(FLAG, 1):
    e = dict(e); e["day"] = d; e["series"] = "flagship"; out.append(e)
for i, (_, series, r) in enumerate(order):
    e = dict(day=len(out) + 1, series=series, **r); out.append(e)
for e in out:
    e["vo_words"] = sum(len(s["vo"].split()) for s in e["scenes"])
json.dump(out, open(os.path.join(ROOT, "data", "reels_365.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(len(out), "entries")
