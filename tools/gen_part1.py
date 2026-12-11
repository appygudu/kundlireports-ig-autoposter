import itertools, json, re, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kb import *

BGS = ["starmap","astrolabe","temple","navagraha","mandala","manuscript","hourglass","moon","dawn"]
_bgc = itertools.count()
def bg(x=None): return x or BGS[next(_bgc) % len(BGS)]
def H(head, vo, b=None): return dict(kind="hook", bg=bg(b), head=head, sub="", vo=vo)
def T(head, sub, vo, b=None): return dict(kind="title", bg=bg(b), head=head, sub=sub, vo=vo)
def L(head, items, vo, b=None): return dict(kind="list", bg=bg(b), head=head, items=items, vo=vo)
def S(big, head, sub, vo, b=None): return dict(kind="stat", bg=bg(b), big=big, head=head, sub=sub, vo=vo)
def P(shot, head, vo, b="temple"): return dict(kind="phone", bg=b, shot=shot, head=head, sub="", vo=vo)
def G(page, head, sub, vo, b="manuscript"): return dict(kind="page", bg=b, page=page, head=head, sub=sub, vo=vo)
def C(head, sub, vo, b="mandala"): return dict(kind="cta", bg=b, head=head, sub=sub, vo=vo)

TOOL_LINE = "Find yours free on Kundli Reports. No sign-up."
def tool(what="your chart", head="Check it free"):
    return P("kundli-result", head, f"See {what} free on Kundli Reports. No sign-up needed.")
def cta_save(head="Save this.\nCheck yours.", vo="Save this, and check your chart free. Link in bio."):
    return C(head, "Free kundli  ·  link in bio", vo)
def cta_send(who, head=None):
    return C(head or "Send this to\nsomeone who needs it", "Free kundli  ·  link in bio", f"Send this to {who}. Free kundli, link in bio.")
def cta_comment(what, head=None):
    return C(head or f"Comment your\n{what}", "Free kundli  ·  link in bio", f"Comment your {what} below. Free kundli in bio.")

TAGS = {
 "core": ["#vedicastrology","#jyotish","#kundli","#astrologyindia"],
 "lagna": ["#lagna","#ascendant","#birthchart"], "moon": ["#moonsign","#rashi","#sadesati"],
 "sun": ["#sunsign","#siderealastrology","#zodiac"], "nak": ["#nakshatra","#birthstar","#moonsign"],
 "house": ["#12houses","#birthchart","#astrologyhouses"], "graha": ["#navagraha","#planets","#mahadasha"],
 "dasha": ["#mahadasha","#dasha","#timing"], "yoga": ["#rajyoga","#yogas","#birthchart"],
 "varga": ["#navamsa","#d9chart","#d10chart"], "myth": ["#astrologyfacts","#mythbusting","#birthchart"],
 "num": ["#numerology","#mulank","#bhagyank","#luckynumber"], "gem": ["#gemstones","#ratna","#navaratna"],
 "tool": ["#freekundli","#janamkundli","#birthchart"], "report": ["#kundlireport","#janamkundli","#freekundli"],
 "dosha": ["#manglik","#kaalsarp","#sadesati"], "panchang": ["#panchang","#tithi","#hinducalendar"],
 "career": ["#careerastrology","#10thhouse","#mahadasha"], "love": ["#marriageastrology","#7thhouse","#kundlimatching"],
 "foreign": ["#foreignsettlement","#12thhouse","#rahu"], "wealth": ["#dhanyoga","#wealthastrology","#rajyoga"],
}
def tags(*keys, extra=()):
    out = []
    for t in list(extra) + [x for k in keys for x in TAGS[k]] + TAGS["core"] + ["#kundlireports"]:
        if t not in out: out.append(t)
    # 5-8 hashtags, keep #kundlireports
    out = [t for t in out if t != "#kundlireports"][:7] + ["#kundlireports"]
    return out

DISCLAIMER = "Astrology and numerology are traditional systems for guidance and self-reflection; they are not scientifically validated and no outcome is guaranteed."
AI_LINE = "AI disclosure: visuals and voiceover in this Reel were made with AI tools."

def caption(seo, body, question, tagl, share=None, extra_note=None):
    parts = [seo, "", body.strip(), "", "👉 Free kundli (Lagna, Moon sign, Nakshatra, dasha): link in bio · kundlireports.com",
             "📩 Detailed PDF reports from ₹199, emailed within 24 hours."]
    if share: parts += ["", share]
    parts += ["", DISCLAIMER]
    if extra_note: parts.append(extra_note)
    parts += [AI_LINE, "", " ".join(tagl), "", question]
    return "\n".join(parts)

REELS = []  # (series, dict)
def add(series, pillar, scenes, cover_title, cover_sub, seo, body, question, tagl, share=None, kicker=None, note=None):
    REELS.append((series, dict(pillar=pillar, hook=scenes[0]["vo"], scenes=scenes, cover_title=cover_title, cover_sub=cover_sub,
        cover_kicker=kicker or pillar.upper(),
        caption=caption(seo, body, question, tagl, share, note))))
