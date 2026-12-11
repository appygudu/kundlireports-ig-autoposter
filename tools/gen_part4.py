from gen_part3 import *
def chaldean(name): return sum(CHALDEAN.get(c, 0) for c in name.upper())
# ---------------- NAME NUMEROLOGY ----------------
ex = "RAVI"; exv = chaldean(ex)
add("name", "Name numerology", [
    H("Your name has\na number too", "Your name has a number too. Here's the Chaldean way to find it."),
    L("Chaldean values", ["A I J Q Y = 1   B K R = 2", "C G L S = 3   D M T = 4", "E H N X = 5   U V W = 6", "O Z = 7   F P = 8"], "Each letter gets a value from one to eight. There is no nine."),
    S(f"{exv}→{reduce(exv)}", "Example: RAVI", "R2 + A1 + V6 + I1 = 10 → 1", f"Ravi: two, one, six, one. Ten, so one."),
    T("Use your usual name", "Use the name you sign and are called by.", "Use the name you actually use every day, as you spell it."),
    cta_comment("name number", "Comment your\nname number"),
], "Name number\n(Chaldean)", "Calculate yours in 1 minute", "Name numerology calculator: Chaldean letter values and how to find your name number",
"Chaldean values: A I J Q Y=1 · B K R=2 · C G L S=3 · D M T=4 · E H N X=5 · U V W=6 · O Z=7 · F P=8. Add the letters of the name you use daily and reduce.",
"What's your name number? Comment 👇", tags("num", extra=["#namenumerology"]), share="Save this Chaldean chart 📌", note=NUMNOTE)
add("name", "Name numerology", [
    H("Why Chaldean\nhas no 9", "Why does Chaldean numerology never give a letter the number nine?"),
    T("Sacred 9", "Traditionally, 9 is treated as complete and left unassigned to letters.", "In the tradition, nine is treated as complete, so no letter gets it."),
    T("But totals can be 9", "Your name total can still reduce to 9.", "Your name total can still reduce to nine. Only single letters skip it."),
    T("Vs Pythagorean", "Pythagorean uses 1–9 in sequence. Results differ, so stick to one system.", "Pythagorean numerology uses one to nine in order. Results differ, so stick to one system."),
    cta_save(),
], "Why Chaldean\nskips 9", "A quick numerology fact", "Chaldean vs Pythagorean numerology: why 9 has no letter",
"Chaldean numerology assigns letters values 1–8; 9 is traditionally left unassigned. Pythagorean numerology assigns 1–9 in sequence. Don't mix systems.",
"Chaldean or Pythagorean: which do you use? 👇", tags("num", extra=["#namenumerology"]), share="Send this to a numerology fan 🔁", note=NUMNOTE)
for grp in [(1, 2, 3), (4, 5, 6), (7, 8, 9)]:
    add("name", "Name numerology", [
        H(f"Name number\n{grp[0]}, {grp[1]} or {grp[2]}?", f"Does your name add up to {grp[0]}, {grp[1]} or {grp[2]}? Here's the read."),
        *[T(f"Name {n}  ·  {NUMP[n]}", f"{', '.join(NUMBERS[n][3])}. Supports Mulank {nums(([n]+goods(n))[:3])}.", f"Name {n}: {lst(low(NUMBERS[n][3][:2]))}.") for n in grp],
        cta_comment("name number"),
    ], f"Name numbers\n{grp[0]}, {grp[1]}, {grp[2]}", "What your name total means", f"Name number {grp[0]} {grp[1]} {grp[2]} meaning in Chaldean numerology",
    "\n".join(f"Name {n} ({NUMP[n]}): {', '.join(NUMBERS[n][3])}. Supports Mulank {nums([n]+goods(n))}." for n in grp), "Comment your name number 👇", tags("num", extra=["#namenumerology"]), share="Send this to a friend to check their name 🔁", note=NUMNOTE)
add("name", "Name numerology", [
    H("Should you change\nyour name spelling?", "Thinking of changing your name spelling for luck? Watch this first."),
    T("When it supports", "Name total friendly with your Mulank and Bhagyank.", "A name supports you when its total is friendly with your Mulank and Bhagyank."),
    T("When it resists", "Name total in a classic clash with both numbers.", "It resists when it clashes with both."),
    T("Small tweaks", "Doubling a letter or adding one changes the total. Keep documents consistent.", "Doubling or adding a letter changes the total, but keep your legal documents consistent."),
    T("Honest note", "Spelling is a nudge, not a guarantee.", "A spelling is a nudge, never a guarantee."),
    cta_send("someone planning a name change"),
], "Name spelling\ntweaks", "When it helps, when it doesn't", "Name correction numerology: spelling changes, Mulank and Bhagyank",
"A name total that's friendly with your Mulank and Bhagyank is said to support you. Small spelling changes alter the total, but keep legal documents consistent. It's a nudge, not a guarantee.",
"Have you changed your name spelling? 👇", tags("num", extra=["#namenumerology"]), share="Send this to someone planning a name change 🔁", note=NUMNOTE)
add("name", "Name numerology", [
    H("Naming a business?\nCheck this first", "Naming a business? Check its number before you print anything."),
    T("Step 1", "Add the brand name letters with Chaldean values.", "Add the brand name's letters using Chaldean values."),
    T("Step 2", "Compare with the founder's Mulank and Bhagyank.", "Compare it with the founder's Mulank and Bhagyank."),
    L("Business-friendly totals", ["1: leadership brands", "3: advisory and education", "5: trade and media", "6: design and hospitality"], "Many prefer one, three, five or six, but match it to the founder."),
    T("Reality check", "Product, service and customers matter far more.", "And remember: product, service and customers matter far more."),
    cta_save("Save this before\nyou register", "Save this before you register the name. Link in bio."),
], "Business name\nnumerology", "Check before you register", "Business name numerology: how to choose a brand name number",
"Add the brand name with Chaldean values, then compare with the founder's Mulank and Bhagyank. Product, service and customers matter far more than any number.",
"What's your brand name's number? 👇", tags("num", extra=["#businessname"]), share="Send this to a founder friend 🔁", note=NUMNOTE)

# ---------------- LO SHU ----------------
LOSHU_MISSING = {1:"expressing yourself and communicating feelings",2:"sensitivity, patience and intuition",3:"imagination, planning and memory",
 4:"order, discipline and practicality",5:"balance and emotional steadiness",6:"home, family and responsibility",7:"learning through experience and spiritual trust",
 8:"attention to detail and managing money",9:"ambition, idealism and follow-through"}
add("loshu", "Lo Shu grid", [
    H("Draw your Lo Shu\ngrid in 30 seconds", "Draw your Lo Shu grid in thirty seconds. Grab a pen."),
    L("The grid", ["4   9   2", "3   5   7", "8   1   6"], "The grid is four nine two, three five seven, eight one six."),
    T("Fill it", "Write each digit of your birth date in its box. Ignore zeros.", "Write every digit of your birth date into its box. Ignore zeros."),
    T("Read it", "Repeated numbers are strong. Empty boxes are lessons.", "Repeated numbers are strengths. Empty boxes are lessons to build."),
    cta_comment("missing numbers", "Comment your\nmissing numbers"),
], "Lo Shu grid\nin 30 sec", "4 9 2 · 3 5 7 · 8 1 6", "Lo Shu grid numerology: how to make your grid from your date of birth",
"Lo Shu square: 4 9 2 / 3 5 7 / 8 1 6. Place each digit of your birth date in its box (zeros ignored). Some traditions also add Mulank and Bhagyank.",
"Which numbers are missing in your grid? 👇", tags("num", extra=["#loshugrid"]), share="Save this and draw yours 📌", note=NUMNOTE)
for n in range(1, 10):
    add("loshu", "Lo Shu grid", [
        H(f"Missing {n} in your\nLo Shu grid?", f"No {n} in your birth date? Here's what the Lo Shu grid says."),
        S(str(n), f"Missing {n}", f"Lesson: {LOSHU_MISSING[n]}", f"A missing {n} points to building {LOSHU_MISSING[n]}."),
        T("Not a defect", "A missing number is an area to practise, not a flaw.", "It isn't a defect. It's an area to practise consciously."),
        T("How to balance", f"Habits that use {LOSHU_MISSING[n].split(',')[0].split(' and ')[0]} daily.", f"Build daily habits around {LOSHU_MISSING[n].split(',')[0].split(' and ')[0]}."),
        cta_send(f"someone with no {n} in their birth date"),
    ], f"Missing {n}\nLo Shu", LOSHU_MISSING[n].capitalize(), f"Missing number {n} in Lo Shu grid meaning and remedy habits",
    f"In Lo Shu numerology, a missing {n} suggests building {LOSHU_MISSING[n]}. It's a lesson area, not a defect.", f"Is {n} missing in your grid? 👇", tags("num", extra=["#loshugrid"]), share=f"Send this to someone with no {n} in their birth date 🔁", note=NUMNOTE)
for title, items, vo, cap in [
    ("Rows: mind, heart, hands", ["4-9-2: Mental plane", "3-5-7: Emotional plane", "8-1-6: Practical plane"], "Rows: four nine two is the mind, three five seven the heart, eight one six the hands.", "Rows = Mental (4-9-2), Emotional (3-5-7), Practical (8-1-6)."),
    ("Columns: think, will, act", ["4-3-8: Thought plane", "9-5-1: Will plane", "2-7-6: Action plane"], "Columns: four three eight is thought, nine five one is will, two seven six is action.", "Columns = Thought (4-3-8), Will (9-5-1), Action (2-7-6)."),
    ("The two diagonals", ["4-5-6: Golden (success)", "2-5-8: Silver (property)"], "Diagonals: four five six is the golden plane. Two five eight, the silver plane.", "Diagonals = Golden/success (4-5-6) and Silver/property (2-5-8)."),
    ("Full plane vs empty", ["Full line: natural strength", "Empty line: a lesson", "Most grids have both"], "A complete line is a natural strength. An empty line is a lesson. Most grids have both.", "A complete plane = natural strength; an empty plane = growth area."),
]:
    add("loshu", "Lo Shu grid", [
        H(f"Lo Shu: {title.split(':')[0].lower()}", f"Your Lo Shu grid has hidden lines. Let's read the {title.split(':')[0].lower()}."),
        L(title, items, vo),
        T("How to use it", "Draw your grid and check which lines are complete.", "Draw your grid and check which lines are complete."),
        T("Then go deeper", "Numbers sketch you. Your birth chart shows timing.", "Numbers sketch you. Your birth chart shows the timing."),
        cta_comment("complete planes", "Comment your\nfull planes"),
    ], f"Lo Shu\n{title.split(':')[0]}", title, f"Lo Shu grid planes: {title.lower()}", cap, "Which planes are full in your grid? 👇", tags("num", extra=["#loshugrid"]), share="Save this to read your grid 📌", note=NUMNOTE)

# ---------------- GEMSTONES ----------------
GEMNOTE = "Gemstone use is a traditional practice with no scientific evidence. We don't sell gemstones. Never buy one under pressure."
for gname, hin, pl in GEMS:
    d = GRAHAS[pl]
    extra = (T("The Neelam rule", "Traditionally tried for a few days first, and only after a full chart check.", "Neelam is the one tradition warns most about: chart check first, then a short trial.") if pl == "Saturn" else
             T("Rule first", f"Only if {the(pl)} is a helpful lord for your Lagna.", f"Tradition says wear it only if {the(pl)} is a helpful lord for your Lagna."))
    add("gem", "Gemstones", [
        H(f"{gname} ({hin}):\nbefore you wear it", f"Thinking of wearing {gname}, {hin}? Watch this first."),
        T(f"Stone of {the(pl)}", f"{gname} ({hin}) is linked to {the(pl)} ({d['sk']}).", f"In Jyotish, {gname} is the stone of {the(pl)}."),
        L(f"{The(pl)} signifies", d["kar"][:3], f"{The(pl)} signifies {lst(low(d['kar'][:3]))}."),
        extra,
        T("Honest note", "No scientific proof. Never wear by Sun sign alone.", "There's no scientific proof, and never choose it by Sun sign alone."),
        cta_send(f"someone about to buy {gname}"),
    ], f"{gname}\n({hin})", f"Stone of {the(pl)}", f"{gname} {hin} gemstone in Vedic astrology: who should wear it and safety rules",
    f"{gname} ({hin}) is the traditional gem of {the(pl)}. Jyotish tradition says check your Lagna and the houses {the(pl)} rules before wearing it." + (" Blue Sapphire is traditionally tested on a short trial only after a chart check." if pl == "Saturn" else ""),
    f"Have you been advised to wear {gname}? 👇", tags("gem"), share=f"Send this to someone about to buy {gname} 🔁", note=GEMNOTE)
for hook, hv, scenes, cap, ttl in [
    ("Never buy a gem by\nyour Sun sign", "Never buy a gemstone by your Sun sign. Here's why.",
     [T("What tradition checks", "Lagna, house lordship, and the planet's strength.", "Tradition checks your Lagna, which houses the planet rules, and its strength."),
      T("Same Sun, different charts", "Two Leos can have opposite needs.", "Two people with the same Sun sign can need opposite things."),
      tool("your Lagna", "Find your Lagna first")], "Gem selection in Jyotish is traditionally based on Lagna and house lordship, not Sun sign.", "Gems: never by\nSun sign"),
    ("The 9 Navaratna,\nin 20 seconds", "The nine Navaratna stones, in twenty seconds.",
     [L("Navaratna 1–5", ["Ruby: Sun", "Pearl: Moon", "Red Coral: Mars", "Emerald: Mercury", "Yellow Sapphire: Jupiter"], "Ruby for the Sun, pearl for the Moon, coral for Mars, emerald for Mercury, yellow sapphire for Jupiter."),
      L("Navaratna 6–9", ["Diamond: Venus", "Blue Sapphire: Saturn", "Hessonite: Rahu", "Cat's Eye: Ketu"], "Diamond for Venus, blue sapphire for Saturn, hessonite for Rahu, cat's eye for Ketu.")],
     "Navaratna: Ruby–Sun, Pearl–Moon, Red Coral–Mars, Emerald–Mercury, Yellow Sapphire–Jupiter, Diamond–Venus, Blue Sapphire–Saturn, Hessonite–Rahu, Cat's Eye–Ketu.", "The 9\nNavaratna"),
    ("Strong planet or\nweak planet?", "Gems for a weak planet? Tradition is more careful than that.",
     [T("The classic rule", "Strengthen helpful lords. Be careful with lords of 6, 8, 12.", "Classically, you strengthen helpful lords and avoid boosting difficult house lords."),
      T("Why it matters", "A gem is said to amplify, not fix.", "A gem is said to amplify a planet, good and bad.")], "Classical approach: gems amplify; they're considered only for helpful house lords.", "Gems amplify,\nnot fix"),
    ("Buying a gem?\nAsk for this", "Buying a gemstone? Ask for this one document first.",
     [T("Lab certificate", "From an independent gemological lab.", "Ask for a certificate from an independent gemological lab."),
      T("Check treatment", "Heated, filled or synthetic stones are common.", "Check whether it's heated, glass-filled or synthetic.")], "Always ask for an independent lab certificate and disclosed treatments.", "Buying a gem?\nAsk for this"),
]:
    add("gemsafe", "Gemstones", [H(hook, hv), *scenes, T("Honest note", "No scientific evidence. Never buy under pressure.", "There's no scientific evidence. Never buy under pressure."), cta_send("someone who's buying a gemstone")],
        ttl, "Gemstone safety guide", "Gemstone safety in Vedic astrology: " + hv, cap, "Have you ever been told to wear a gem? 👇", tags("gem"), share="Send this to someone buying a gem 🔁", note=GEMNOTE)
