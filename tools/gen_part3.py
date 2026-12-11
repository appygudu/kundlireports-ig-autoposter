from gen_part2 import *
NUMP = {n: NUMBERS[n][0] for n in NUMBERS}
def harmony(a, b):
    """good / mixed / caution between two numbers, from Parashari natural friendships (4, 7 by common numerology practice)."""
    if a == b: return "good"
    special = {4: ([1, 5, 6, 7], [8]), 7: ([1, 2, 4], [8])}
    for x, y in ((a, b), (b, a)):
        if x in special:
            g, c = special[x]
            return "good" if y in g else "caution" if y in c else "mixed"
    pa, pb = NUMP[a], NUMP[b]
    if pb in GRAHAS[pa]["enemies"] or pa in GRAHAS[pb]["enemies"]: return "caution"
    if pb in GRAHAS[pa]["friends"] and pa in GRAHAS[pb]["friends"]: return "good"
    return "mixed"
def goods(n): return [m for m in range(1, 10) if m != n and harmony(n, m) == "good"]
def cautions(n): return [m for m in range(1, 10) if harmony(n, m) == "caution"]
def nums(xs): return lst([str(x) for x in xs]) if xs else "none"
NUMNOTE = "Number–planet pairings follow Indian (Vedic) numerology; harmony is based on classical planetary friendships, and traditions differ."

for n in range(1, 10):
    pl, day, col, st, bs, work = NUMBERS[n]
    dates = MULANK_DATES[n]
    add("mulank", "Mulank", [
        H(f"Born on the\n{', '.join(map(str, dates))}?", f"Born on the {lst([str(d) for d in dates])}? You are Mulank {n}."),
        S(str(n), f"Mulank {n}  ·  {pl}", "Your birth date reduced to one digit", f"Mulank is your birth date reduced to one digit. Number {n} is linked to {the(pl)}."),
        L("Strengths", st, f"Strengths: {lst(low(st))}."),
        L("Blind spots", bs, f"Watch for {lst(low(bs))}."),
        T("Work and luck", f"Suits: {', '.join(work)}.  Day: {day}.  Colour: {col}.", f"Good fit: {low(work)[0]}. Traditional lucky day {day}, colour {col}."),
        cta_send(f"someone born on the {dates[0]}th".replace("1th", "1st").replace("2th", "2nd").replace("3th", "3rd"), "Send this to\na Mulank " + str(n)),
    ], f"Mulank {n}", f"Born on {', '.join(map(str, dates))}  ·  {pl}", f"Mulank {n} numerology: birth number {n} personality, career, lucky day and colour",
    f"Mulank (birth number) {n} = born on the {', '.join(map(str, dates))} of any month. Ruled by {the(pl)}.\n\nStrengths: {', '.join(st)}\nWatch for: {', '.join(bs)}\nWork fit: {', '.join(work)}\nTraditional lucky day: {day} · colour: {col}",
    "What's your Mulank? Comment the number 👇", tags("num"), share=f"Send this to someone born on the {dates[0]}th 🔁".replace("1th","1st").replace("2th","2nd").replace("3th","3rd"), note=NUMNOTE)
for n in range(1, 10):
    pl, day, col, st, bs, work = NUMBERS[n]
    add("bhagyank", "Bhagyank", [
        H(f"Bhagyank {n}:\nyour life path", f"Your full birth date adds up to {n}? This is your destiny number."),
        T("How to find it", "Add every digit of your full date of birth, then reduce to one digit.", "Add every digit of your full birth date, and keep reducing to one digit. That's Bhagyank."),
        S(str(n), f"Destiny of {the(pl)}", f"Path themes: {', '.join(low(st))}", f"Bhagyank {n} follows {the(pl)}: a life built through {lst(low(st))}."),
        T("Turning points", f"Growth comes when you work on: {', '.join(low(bs))}.", f"Turning points often come when you outgrow {low(bs)[0]} and {low(bs)[1]}."),
        T("Mulank vs Bhagyank", "Mulank shapes personality. Bhagyank shows the longer path.", "Your Mulank is personality. Your Bhagyank is the longer road."),
        cta_comment("Bhagyank", f"Bhagyank {n}?\nComment below"),
    ], f"Bhagyank {n}", f"Destiny number  ·  {pl}", f"Bhagyank {n} (destiny / life path number) in Indian numerology: meaning and how to calculate",
    f"Bhagyank = sum of all digits of your full birth date, reduced to one digit. Example: 16-08-1992 → 1+6+0+8+1+9+9+2 = 36 → 9.\n\nBhagyank {n} is linked to {the(pl)}. Path themes: {', '.join(st)}. Growth edges: {', '.join(bs)}.",
    "Comment your Mulank and Bhagyank 👇", tags("num"), share=f"Send this to a Bhagyank {n} friend 🔁", note=NUMNOTE)
add("numhow", "Numerology", [
    H("Mulank or Bhagyank:\nwhich is you?", "Mulank or Bhagyank? Most people mix them up."),
    T("Mulank", "Birth date only. Born on the 28th: 2 + 8 = 10, then 1.", "Mulank uses only your birth date. Born on the twenty-eighth? Two plus eight is ten, so Mulank one."),
    T("Bhagyank", "Full date. 16-08-1992 → 36 → 9.", "Bhagyank uses the full date. Sixteen August 1992 adds to thirty-six, so nine."),
    T("Read both", "Mulank: how you show up. Bhagyank: where life pulls you.", "Mulank is how you show up. Bhagyank is where life keeps pulling you."),
    cta_comment("Mulank and Bhagyank", "Comment both\nnumbers"),
], "Mulank vs\nBhagyank", "Calculate both in 20 seconds", "How to calculate Mulank and Bhagyank (birth number and destiny number) with examples",
"Mulank = birth date reduced (28 → 2+8 = 10 → 1).\nBhagyank = full birth date reduced (16-08-1992 → 36 → 9).", "Comment your Mulank + Bhagyank 👇", tags("num"), share="Save this so you never mix them up 📌", note=NUMNOTE)
for a, b, theme in [(1, 9, "love"), (2, 8, "marriage"), (5, 6, "business"), (3, 6, "love"), (1, 8, "business"), (2, 5, "marriage"), (4, 8, "business")]:
    h = harmony(a, b); pa, pb = NUMP[a], NUMP[b]
    verdict = {"good": "Natural allies", "mixed": "Workable mix", "caution": "Handle with care"}[h]
    why = {"good": f"{The(pa)} and {the(pb)} are classical friends.", "mixed": f"{The(pa)} and {the(pb)} are neutral to one another.",
           "caution": f"{The(pa)} and {the(pb)} don't sit easily together classically."}[h]
    if 4 in (a, b) and 8 in (a, b): why = "Rahu and Saturn: many numerologists treat this pair cautiously."
    add("combo", "Numerology", [
        H(f"{a} + {b} in {theme}?", f"Number {a} with number {b} in {theme}? Here's the honest read."),
        S(f"{a}+{b}", verdict, why, f"{why} Verdict: {verdict.lower()}."),
        T("What helps", "Clear roles, respect for each other's pace, and honest talk.", "What helps: clear roles, respect for each other's pace, and honest talk."),
        T("Numbers aren't enough", f"Real {theme} matching uses both full charts: Moon, 7th house, Venus and dasha.", f"Numbers are a start. Real {theme} matching compares both full birth charts."),
        tool("both charts", "Compare charts free"),
        cta_send(f"your {theme} partner", "Send this to\nyour other number"),
    ], f"{a} + {b}\nin {theme}", verdict, f"Numerology compatibility {a} and {b} for {theme} | Mulank Bhagyank match",
    f"{a} ({pa}) + {b} ({pb}): {verdict}. {why}\n\nNumbers give a quick feel. Real compatibility needs both charts.", f"Comment your number and your partner's 👇", tags("num", "love"), share="Send this to your partner 🔁", note=NUMNOTE)

# vehicle numbers
add("vehicle", "Vehicle number", [
    H("Your car number\nhas a number", "Your car number has a hidden number. Here's how to find it."),
    T("Step 1", "Take the digits of the registration: MH 01 AB 2345.", "Take the digits of your registration. MH zero one AB two three four five."),
    S("15→6", "Add and reduce", "0+1+2+3+4+5 = 15 → 1+5 = 6", "Add them: fifteen. Reduce: one plus five, six."),
    T("Step 2", "Compare it with your Mulank. Friendly pairs feel easier.", "Then compare it with your Mulank. Some pairs are friendly, some need care."),
    cta_save("Save this for\nyour next car", "Save this before you pick your next number. Link in bio."),
], "Car number\nnumerology", "How to calculate in 10 seconds", "Vehicle number numerology: how to calculate your car or bike number total",
"Add the digits of the registration number and reduce to one digit (some traditions also add letters using Chaldean values). Compare the total with your Mulank.", "What does your car number add up to? Comment 👇", tags("num", extra=["#vehiclenumber"]), share="Save this before booking a fancy number 📌", note=NUMNOTE)
for n in range(1, 10):
    pl = NUMP[n]; g = goods(n); c = cautions(n)
    add("vehicle", "Vehicle number", [
        H(f"Car number adds\nup to {n}?", f"Does your vehicle number add up to {n}? Read this before you drive."),
        S(str(n), f"Vehicle total {n}  ·  {pl}", f"Traditional colour: {NUMBERS[n][2]}", f"A total of {n} carries {the(pl)}'s energy: {lst(low(NUMBERS[n][3][:2]))}."),
        L("Pairs well with Mulank", [f"Mulank {x}" for x in g[:4]] or ["Your own number"], f"It suits Mulank {nums(g[:4])}."),
        T("Watch the pairing", f"Mulank {nums(c)}: traditionally less smooth." if c else "No classic clash; read it with your chart.", (f"With Mulank {nums(c)}, traditions advise care. " if c else "") + "Drive safe, always."),
        cta_comment("vehicle total", "Comment your\nvehicle total"),
    ], f"Vehicle\nnumber {n}", f"{pl}  ·  best with Mulank {nums(g[:3])}", f"Lucky vehicle number {n} numerology: which Mulank it suits",
    f"Vehicle total {n} ({pl}). Traditionally pairs well with Mulank {nums(g)}" + (f"; less smooth with Mulank {nums(c)}." if c else ".") + "\n\nNo number replaces safe driving, insurance and maintenance.",
    "What's your vehicle total and your Mulank? 👇", tags("num", extra=["#vehiclenumber"]), share=f"Send this to a friend whose car adds up to {n} 🔁", note=NUMNOTE)
# mobile numbers
add("mobile", "Mobile number", [
    H("Your phone number\nadds up to this", "Your phone number adds up to one digit. Do you know yours?"),
    T("How to", "Add all 10 digits. Reduce to one digit.", "Add all ten digits of your mobile number, then reduce to a single digit."),
    S("45→9", "Example", "98201 34567 → 45 → 4+5 = 9", "For example, nine eight two zero one, three four five six seven adds to forty-five. So, nine."),
    T("Then match", "Compare the total with your Mulank and Bhagyank.", "Compare that total with your Mulank and Bhagyank."),
    cta_comment("phone total", "Comment your\nphone total"),
], "Mobile number\nnumerology", "Find your phone's number", "Mobile number numerology: how to calculate your phone number total",
"Add all 10 digits of your mobile number and reduce to one digit. Then compare with your Mulank and Bhagyank.", "What does your mobile number add up to? 👇", tags("num", extra=["#mobilenumerology"]), share="Save this and check your number 📌", note=NUMNOTE)
for grp in [(1, 2, 3), (4, 5, 6), (7, 8, 9)]:
    items = [f"Mulank {n}: total {nums(([n] + goods(n))[:3])}" for n in grp]
    add("mobile", "Mobile number", [
        H(f"Mulank {grp[0]}, {grp[1]} or {grp[2]}?\nCheck your phone", f"Mulank {grp[0]}, {grp[1]} or {grp[2]}? Your phone total might suit you."),
        L("Friendly phone totals", items, "Here are the friendlier mobile totals for each."),
        T("Why", "Based on classical friendships between the planets behind each number.", "These follow the classical friendships between the planets behind each number."),
        T("Honest note", "A number won't change your fate. Don't pay for 'lucky' SIMs.", "A number won't change your fate. Never pay extra for a so-called lucky SIM."),
        cta_send(f"a Mulank {grp[0]}, {grp[1]} or {grp[2]} friend"),
    ], f"Phone numbers\nfor Mulank {grp[0]}–{grp[2]}", "Friendly mobile totals", f"Lucky mobile number for Mulank {grp[0]}, {grp[1]}, {grp[2]} in numerology",
    "\n".join(items), "Comment your Mulank and phone total 👇", tags("num", extra=["#mobilenumerology"]), share="Send this to a friend with these numbers 🔁", note=NUMNOTE)
# house numbers
HOUSE_THEMES = {1:"independence and fresh starts",2:"harmony and partnership",3:"learning and growth",4:"structure and hard work",5:"activity and social life",6:"family and comfort",7:"quiet and reflection",8:"ambition and discipline",9:"energy and generosity"}
add("housenum", "House number", [
    H("Your flat number\nhas a vibe", "Your flat number has a number vibe. Here's how to read it."),
    T("Use your own door", "Flat 1204 → 1+2+0+4 = 7. Use the flat number, not the building.", "Use your own flat number. Twelve oh four: one, two, zero, four. Seven."),
    L("Themes 1 to 9", [f"{n}: {HOUSE_THEMES[n].split(' and ')[0]}" for n in (1, 2, 3, 4, 5)], "One is independence, two harmony, three learning, four structure, five activity."),
    L("Themes 6 to 9", [f"{n}: {HOUSE_THEMES[n].split(' and ')[0]}" for n in (6, 7, 8, 9)], "Six is family, seven quiet, eight ambition, nine energy."),
    cta_comment("flat number total", "Comment your\nflat total"),
], "House number\nnumerology", "Read your flat number", "House number numerology: how to calculate your flat or home number",
"Add the digits of your flat or house number and reduce. Themes: " + "; ".join(f"{n} {t}" for n, t in HOUSE_THEMES.items()) + ".", "What does your flat number add up to? 👇", tags("num", extra=["#housenumber"]), share="Save this before you sign your next lease 📌", note=NUMNOTE)
for grp in [(1, 2, 3), (4, 5, 6), (7, 8, 9)]:
    add("housenum", "House number", [
        H(f"Home number {grp[0]}, {grp[1]} or {grp[2]}?", f"Does your home add up to {grp[0]}, {grp[1]} or {grp[2]}? Here's what it suits."),
        *[T(f"Home {n}", f"{HOUSE_THEMES[n].capitalize()}. Suits Mulank {nums(goods(n)[:3])}.", f"Home {n}: {HOUSE_THEMES[n]}. Suits Mulank {nums(goods(n)[:3])}.") for n in grp],
        cta_send("someone house-hunting"),
    ], f"Homes {grp[0]}, {grp[1]}, {grp[2]}", "What your home number suits", f"House number {grp[0]} {grp[1]} {grp[2]} numerology meaning",
    "\n".join(f"Home {n}: {HOUSE_THEMES[n]} · suits Mulank {nums(goods(n))}" for n in grp), "Which number is your home? 👇", tags("num", extra=["#housenumber"]), share="Send this to someone house-hunting 🔁", note=NUMNOTE)
