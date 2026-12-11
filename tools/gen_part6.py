from gen_part5 import *
# ---------------- NAKSHATRAS (54) ----------------
for k, (nm, lord, deity, sym, span, theme) in enumerate(NAKSHATRAS):
    yrs = GRAHAS[lord]["years"]; th = theme.split(", ")
    simple("nak", "Nakshatra", f"Born in {nm}?", f"Born in {nm} nakshatra? This is your birth star.",
     [T(nm, f"Nakshatra {k+1} of 27  ·  {span}", f"{nm} is nakshatra {k+1} of twenty-seven."),
      L("Its signature", [f"Lord: {lord}", f"Deity: {deity.split(',')[0]}", f"Symbol: {sym}"], f"Its lord is {lord}, its deity {deity}, its symbol {sym}."),
      T("Core themes", theme + ".", f"Core themes: {lst(low(th))}."),
      tool("your nakshatra and pada", "Find your nakshatra")],
     cta_send(f"someone born in {nm}"), nm, f"Lord {lord} · {span}", f"{nm} nakshatra in Vedic astrology: lord, deity, symbol and traits",
     f"{nm} is the {ORD.get(k+1, str(k+1)+'th') if k < 12 else str(k+1)+('st' if (k+1)%10==1 and k+1!=11 else 'nd' if (k+1)%10==2 and k+1!=12 else 'rd' if (k+1)%10==3 and k+1!=13 else 'th')} of 27 nakshatras ({span}).\nLord: {lord} · Deity: {deity} · Symbol: {sym}\nThemes: {theme}.",
     f"Is {nm} your birth star? Comment your nakshatra 👇", tags("nak"), share=f"Send this to someone born in {nm} 🔁")
    nxt = DASHA_ORDER[(DASHA_ORDER.index(lord) + 1) % 9]
    simple("nak2", "Nakshatra", f"{nm} natives:\nyour first dasha", f"Born in {nm}? Your life starts in {lord} Mahadasha.",
     [S(str(yrs), f"years: {lord} Mahadasha", "minus the part already used up at birth", f"{lord} Mahadasha runs {NUM_WORDS[yrs]} years in full, minus what was used before birth."),
      T("Why", f"Vimshottari starts from the lord of your Moon's nakshatra: {lord}.", f"Vimshottari dasha starts from the lord of your Moon's nakshatra. For {nm}, that's {lord}."),
      T("What comes next", f"After {lord} comes {nxt} Mahadasha.", f"Next in line is {nxt} Mahadasha."),
      tool("your exact dasha dates", "See your dates free")],
     cta_send(f"a {nm} native"), f"{nm}:\nfirst dasha", f"{lord} → {nxt}", f"{nm} nakshatra birth dasha: {lord} Mahadasha and what follows",
     f"For Moon in {nm}, Vimshottari dasha starts with {lord} ({yrs} years in full, minus the portion elapsed at birth), followed by {nxt}.",
     f"Which Mahadasha are you running now? 👇", tags("nak", "dasha"), share=f"Send this to a {nm} native 🔁")

# ---------------- HOUSES (24) ----------------
for n in range(1, 13):
    nm, short, sig, kar, rep = HOUSES[n]; grp = house_groups(n)
    simple("house", "Houses", f"Your {ORD[n]} house\nin 25 seconds", f"Your {ORD_SPOKEN[n]} house, explained in twenty-five seconds.",
     [T(f"{ORD[n]} house", f"{nm}: {short.lower()}", f"The {ORD_SPOKEN[n]} house is {nm}: {short.lower()}."),
      L("It covers", sig, f"It covers {lst(low(sig))}."),
      T("Empty house?", "Not a problem. Read its lord instead.", "Empty house? Not a problem. Its lord tells the story."),
      tool(f"which sign is your {ORD_SPOKEN[n]} house", "Check your houses")],
     cta_comment(f"{ORD[n]} house sign"), f"{ORD[n]} house", short, f"{ORD[n]} house in Vedic astrology ({nm}): meaning and significations",
     f"{ORD[n]} house ({nm}) = {short.lower()}.\n• " + "\n• ".join(sig) + "\n\nAn empty house isn't a problem; read its lord.",
     f"Which sign is your {ORD[n]} house? 👇", tags("house"), share="Save this 12-house series 📌")
    simple("house2", "Houses", f"{ORD[n]} house:\nthe hidden rules", f"Three rules about your {ORD_SPOKEN[n]} house most people miss.",
     [L("Category", grp or ["Panapara / Apoklima"], f"First, its category: {lst([g.split(' (')[0] for g in grp]) if grp else 'a supporting house'}."),
      T("Karaka", f"Natural significator: {kar}.", f"Second, its natural significator is {kar}."),
      T("Deep dive", f"Covered in the {rep}.", f"Third, it's covered in depth in the {rep}.")],
     cta_send(f"someone curious about their {ORD[n]} house"), f"{ORD[n]} house:\nhidden rules", ", ".join(g.split(' (')[0] for g in grp) or "Supporting house", f"{ORD[n]} house karaka and category in Jyotish",
     f"{ORD[n]} house category: {', '.join(grp) if grp else 'supporting house'}. Karaka: {kar}.", f"What planets sit in your {ORD[n]} house? 👇", tags("house"), share="Save this 📌")

# ---------------- GRAHAS ----------------
for pl in ["Sun","Moon","Mars","Mercury","Jupiter","Venus","Saturn","Rahu","Ketu"]:
    d = GRAHAS[pl]; yrs = d["years"]
    if d["exalt"]:
        dign = T("Strong and weak", f"Exalted in {d['exalt']}, debilitated in {d['debil']}. Own: {', '.join(d['own'])}.", f"It is exalted in {d['exalt']} and debilitated in {d['debil']}.")
    else:
        dign = T("A shadow point", "A lunar node, not a physical planet. Acts through its sign lord.", f"{pl} is a lunar node, not a physical body. It acts through its sign lord.")
    simple("graha", "Planets", f"{The(pl)} in your chart\nruns this", f"{The(pl)} in your chart quietly runs these parts of life.",
     [T(f"{The(pl)}  ·  {d['sk']}", "One of the nine grahas", f"In Jyotish, {the(pl)} is {d['sk']}."),
      L("Signifies", d["kar"], f"It signifies {lst(low(d['kar']))}."), dign, tool(f"where {the(pl)} sits", "Find it free")],
     cta_comment(f"{pl} sign"), f"{The(pl)}\n({d['sk']})", ", ".join(d["kar"][:2]), f"{pl} ({d['sk']}) in Vedic astrology: significations and dignity",
     f"{The(pl)} ({d['sk']}) signifies: " + ", ".join(d["kar"]) + "." + (f" Exalted in {d['exalt']}, debilitated in {d['debil']}." if d["exalt"] else " Rahu and Ketu are lunar nodes; texts differ on their exaltation."),
     f"Which sign is your {pl} in? 👇", tags("graha"), share="Save this planet series 📌")
    simple("mahadasha", "Mahadasha", f"Running {pl}\nMahadasha?", f"Running {pl} Mahadasha? Send this to yourself.",
     [S(str(yrs), f"years · {pl} Mahadasha", "in the 120-year Vimshottari cycle", f"{pl} Mahadasha lasts {NUM_WORDS[yrs]} years."),
      L("Typical themes", d["themes"], f"Typical themes: {lst(low(d['themes']))}."),
      T("Your version", f"Depends on {the(pl)}'s house, sign, and lordship in your chart.", f"Your version depends on {the(pl)}'s house, sign and lordship."),
      G("page-dasha-timeline", "Your timeline", "Mahadasha Report ₹399 · Complete Life Kundli ₹999", "The Mahadasha Report, three ninety-nine rupees, maps it for your chart.")],
     cta_send(f"someone in {pl} Mahadasha"), f"{pl}\nMahadasha", f"{yrs} years · {', '.join(d['themes'][:2])}", f"{pl} Mahadasha: {yrs} years, effects and what to expect",
     f"{pl} Mahadasha lasts {yrs} years. Typical themes: {', '.join(d['themes'])}. Results depend on the planet's house, sign and lordship in your chart. Mahadasha Report: ₹399.",
     f"Who's running {pl} Mahadasha right now? 👇", tags("dasha", "graha"), share=f"Send this to someone in {pl} Mahadasha 🔁")
    if d["friends"] or d["enemies"]:
        simple("graha2", "Planets", f"{The(pl)}'s friends\nand enemies", f"Planets have friends and enemies. Here's {the(pl)}'s list.",
         [L("Friends", d["friends"], f"Friends: {lst(d['friends'])}."),
          L("Neutral / enemies", [f"Neutral: {', '.join(d['neutral']) or '—'}", f"Enemies: {', '.join(d['enemies']) or 'none'}"], f"Neutral: {lst(d['neutral'])}. " + (f"Enemies: {lst(d['enemies'])}." if d['enemies'] else "And no enemies at all.")),
          T("Why it matters", "A planet in a friend's sign tends to feel at ease.", "A planet in a friend's sign tends to work more easily.")],
         cta_save(), f"{The(pl)}'s\nfriends", "Natural planetary friendships", f"{pl} friends and enemies in Vedic astrology (naisargika maitri)",
         f"{The(pl)}: friends {', '.join(d['friends'])}; neutral {', '.join(d['neutral'])}; enemies {', '.join(d['enemies']) or 'none'} (Parashari natural friendship).",
         f"Is your {pl} in a friend's sign? 👇", tags("graha"), share="Save this planet friendship series 📌")
for pl, asp, sp in [("Mars", "4th and 8th", "fourth and eighth"), ("Jupiter", "5th and 9th", "fifth and ninth"), ("Saturn", "3rd and 10th", "third and tenth")]:
    simple("graha2", "Planets", f"{pl}'s special\naspects", f"{pl} doesn't just look across the chart. It has special aspects.",
     [T("Every planet", "Aspects the 7th house from itself.", "Every planet aspects the seventh house from itself."),
      S(asp.replace(" and ", "+"), f"{pl} also aspects", f"the {asp} houses from itself", f"{pl} also aspects the {sp} houses from itself."),
      T("Use it", "Check which of your houses fall under it.", "Check which of your houses fall under its gaze.")],
     cta_save(), f"{pl}'s\naspects", f"{asp} + 7th", f"{pl} special aspects ({asp}) in Vedic astrology", f"{pl} aspects the 7th from itself and also the {asp} houses.", f"Which houses does your {pl} aspect? 👇", tags("graha"), share="Save this 📌")
