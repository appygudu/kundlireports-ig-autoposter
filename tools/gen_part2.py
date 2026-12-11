from gen_part1 import *

def lst(xs):
    xs = list(xs)
    return xs[0] if len(xs) == 1 else ", ".join(xs[:-1]) + " and " + xs[-1]
def low(xs): return [x[0].lower() + x[1:] if not x.split()[0].isupper() and x.split()[0] not in ("Vimshottari",) else x for x in xs]
PN = {"Sun":1,"Moon":2,"Jupiter":3,"Rahu":4,"Mercury":5,"Venus":6,"Ketu":7,"Saturn":8,"Mars":9}
def the(p): return "the " + p if p in ("Sun","Moon") else p
def The(p): return "The " + p if p in ("Sun","Moon") else p

# ---------------- LAGNA (24) ----------------
for i, (sg, sk, ru, el, mo, tr, mt) in enumerate(SIGNS):
    add("lagna", "Lagna", [
        H(f"{sg} rising?\nRead this.", f"{sg} rising? This matters more than your Sun sign."),
        T(f"{sk} Lagna", f"Ruled by {the(ru)}  ·  {el} sign  ·  {mo}", f"{sg} Lagna, called {sk}, is ruled by {the(ru)}: a {mo} {el} sign."),
        L("Classical traits", tr, f"Classical traits: {lst(low(tr))}."),
        T("Your key planet", f"{The(ru)} rules your 1st house. Its house and sign colour everything.", f"Your Lagna lord is {the(ru)}. Where it sits shows how these traits play out."),
        tool("your Lagna and Lagna lord", "Find your Lagna"),
        cta_comment("Lagna", f"{sg} rising?\nComment below"),
    ], f"{sg}\nrising", f"{sk} Lagna  ·  ruled by {the(ru)}",
    f"{sg} Lagna (ascendant) in Vedic astrology: traits, ruling planet and why it matters | {sk} lagna",
    f"Your Lagna is the sign rising in the east at your birth. For {sg} rising ({sk}), the Lagna lord is {the(ru)}.\n\nClassical traits: {', '.join(low(tr))}.\n\nHow {the(ru)} is placed by house and sign shows how strongly these show up.",
    f"Are you {sg} rising? Comment your Lagna 👇", tags("lagna"), share=f"Send this to a {sg} rising friend 🔁")
    l5, l9, l10, l4, l7 = (sign_at(i, h)[2] for h in (5, 9, 10, 4, 7))
    yk = [p for p in {l4, l7, l10} if p in (l5, l9)]
    tenth = sign_at(i, 10)
    sc = [H(f"{sg} rising:\nyour lucky planets", f"{sg} rising? These are your most helpful planets."),
          T("Trine lords", f"5th lord: {the(l5)}  ·  9th lord: {the(l9)}", f"Classical texts favour the lords of the fifth and ninth houses. For you: {the(l5)} and {the(l9)}.")]
    if yk:
        sc.append(S("★", f"{yk[0]} is your yogakaraka", "It rules both an angle and a trine", f"And {yk[0]} is your yogakaraka: it rules both an angle and a trine."))
    else:
        sc.append(T("No single yogakaraka", "No one planet rules both an angle and a trine here", "No single planet rules both an angle and a trine for you, so read each lord on its own."))
    sc += [T(f"Career: {tenth[0]}", f"Your 10th house is {tenth[0]}, ruled by {the(l10)}", f"Your career house is {tenth[0]}, ruled by {the(l10)}. Watch its dashas."),
           tool("your full chart", "Check placements"), cta_save()]
    add("lagna2", "Lagna", sc, f"{sg} rising:\nlucky planets", f"5th lord {l5} · 9th lord {l9}",
        f"{sg} ascendant lucky planets, yogakaraka and career house in Vedic astrology",
        f"For {sg} Lagna, the trine lords are {the(l5)} (5th) and {the(l9)} (9th). " + (f"{yk[0]} is the yogakaraka, ruling a kendra and a trikona. " if yk else "No single planet is yogakaraka. ") + f"The 10th house (career) is {tenth[0]}, ruled by {the(l10)}.",
        f"{sg} rising: which of these planets is strong in your chart? Comment 👇", tags("lagna", "career"), share="Save this to check against your own chart 📌")

# ---------------- SUN SIGNS (12) ----------------
for sg, sk, ru, el, mo, tr, mt in SIGNS:
    dates = SIDEREAL_SUN[sg]
    dig = "exalted" if sg == "Aries" else "debilitated" if sg == "Libra" else "in its own sign" if sg == "Leo" else None
    rel = "a friend" if ru in GRAHAS["Sun"]["friends"] else "an enemy" if ru in GRAHAS["Sun"]["enemies"] else "neutral" if ru in GRAHAS["Sun"]["neutral"] else "itself"
    dline = (f"Here the Sun is {dig}." if dig else f"Sign lord {ru} is {rel} of the Sun.")
    add("sun", "Sun sign", [
        H(f"Born {dates.replace('about ','')}?", f"Born between {dates.replace('about ','')}? Your Vedic Sun is in {sg}."),
        T(f"Vedic Sun: {sg}", f"Sidereal Sun in {sk}: {dates}", "Vedic astrology is sidereal, so most Western Sun signs shift back one."),
        L(f"Surya in {sg}", tr[:3], f"The Sun shows ego, vitality and purpose. In {sg}, it leans to {lst(low(tr[:3]))}."),
        T("Dignity", dline, dline),
        tool("your sidereal Sun", "Check your Vedic Sun"),
        cta_send("a friend born in these dates"),
    ], f"Vedic Sun\nin {sg}", dates.capitalize(), f"Vedic Sun sign {sg} ({sk}) dates and meaning | sidereal zodiac",
    f"In the sidereal (Vedic) zodiac the Sun is in {sg} {dates}. Exact dates shift by a day year to year.\n\nThe Sun (Surya) shows ego, vitality and purpose. {dline}",
    "Did your Sun sign change in Vedic astrology? Comment 👇", tags("sun"), share="Send this to someone born in these dates 🔁")

# ---------------- MOON SIGNS (24) ----------------
for i, (sg, sk, ru, el, mo, tr, mt) in enumerate(SIGNS):
    dig = "exalted" if sg == "Taurus" else "debilitated" if sg == "Scorpio" else "in its own sign" if sg == "Cancer" else None
    add("moon", "Moon sign", [
        H(f"{sk} Rashi?\nThis is your mind.", f"Moon in {sg}? This is how your mind is wired."),
        T(f"Moon in {sg}", f"{sk} Rashi  ·  ruled by {the(ru)}", f"In Jyotish, your Moon sign, or rashi, shows the mind. Yours is {sk}, ruled by {the(ru)}."),
        L("Emotional wiring", mt, f"Classically: {lst(low(mt))}."),
        T("Peace trigger", ("The Moon is " + dig + " here. " if dig else "") + f"Calm comes through {low(tr)[1]} and {low(tr)[3]}.", f"Your peace comes through {low(tr)[1]} and {low(tr)[3]}. Daily Vedic horoscopes use this sign."),
        tool("your Moon sign and nakshatra", "Find your Rashi"),
        cta_comment("Moon sign", f"{sk} Rashi?\nComment below"),
    ], f"Moon in\n{sg}", f"{sk} Rashi  ·  emotional wiring", f"{sg} Moon sign ({sk} rashi) in Vedic astrology: mind, emotions and peace",
    f"Your rashi is the sign your Moon occupied at birth. Moon in {sg} ({sk}), ruled by {the(ru)}:\n• " + "\n• ".join(mt),
    f"Is your Moon in {sg}? Comment your rashi 👇", tags("moon"), share=f"Send this to a {sk} rashi friend 🔁")
    s12, s1, s2 = SIGNS[(i - 1) % 12][0], sg, SIGNS[(i + 1) % 12][0]
    add("sadesati", "Sade Sati", [
        H(f"{sk} Moon:\nyour Sade Sati map", f"{sg} Moon? Here's exactly when Sade Sati applies to you."),
        S("7½", "years of Sade Sati", "Saturn crossing 3 signs around your Moon", "Sade Sati is about seven and a half years: Saturn crossing three signs around your Moon."),
        L("Your three phases", [f"Rising: Saturn in {s12}", f"Peak: Saturn in {s1}", f"Setting: Saturn in {s2}"], f"For you: Saturn in {s12}, then {s1}, then {s2}."),
        T("Not a curse", "Classically it brings pressure, responsibility and maturity, shaped by your whole chart.", "It is not a curse. It tests and matures, and your dasha and Saturn's strength shape it."),
        tool("your Moon sign", "Know your Moon"),
        cta_send(f"a {sg} Moon friend"),
    ], f"{sk} Moon\nSade Sati", f"Saturn in {s12} → {s1} → {s2}", f"Sade Sati for {sg} Moon sign ({sk}): the three phases explained",
    f"Sade Sati is Saturn's roughly 7½-year transit through the 12th, 1st and 2nd signs from your Moon. For {sg} Moon: Saturn in {s12} (rising), {s1} (peak), {s2} (setting). Each phase lasts about 2½ years.\n\nIt is a period of pressure and maturing, not a fixed misfortune; results depend on the full chart and running dasha.",
    f"Have you been through Sade Sati? Which phase felt hardest? 👇", tags("moon", extra=["#shani"]), share=f"Send this to a {sg} Moon friend 🔁")
