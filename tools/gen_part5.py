from gen_part4 import *
def simple(series, pillar, hook, hook_vo, mids, cta, cover_title, cover_sub, seo, body, q, tg, share=None, note=None):
    add(series, pillar, [H(hook, hook_vo)] + mids + [cta], cover_title, cover_sub, seo, body, q, tg, share=share, note=note)

# ---------------- DOSHAS (calm myth-busting) ----------------
simple("dosha", "Manglik dosha", "Manglik? Don't\npanic yet.", "Told you're Manglik? Don't panic yet.",
 [T("What it is", "Mars in the 1st, 2nd, 4th, 7th, 8th or 12th house.", "Mangal dosha means Mars in certain houses: first, second, fourth, seventh, eighth or twelfth."),
  S("6 of 12", "houses count as Manglik", "so about half of charts qualify from Lagna alone", "That is six of twelve houses, so about half of all charts qualify from the Lagna alone."),
  T("Cancellations", "Classical texts list many exceptions that cancel it.", "Classical texts also list many exceptions that cancel it."),
  G("page-janam-patrika", "Checked properly", "Complete Life Kundli includes a Manglik check with traditional exceptions", "Our Complete Life Kundli checks Manglik with the traditional exceptions.")],
 cta_send("someone stressed about being Manglik"), "Manglik?\nDon't panic", "Exceptions matter", "Manglik dosha explained calmly: houses, exceptions and myths",
 "Mangal dosha = Mars in the 1st, 2nd, 4th, 7th, 8th or 12th (rules vary). Because it's counted in several ways, a large share of charts can qualify, and classical texts list many cancellations. The Complete Life Kundli (₹999) includes a Manglik check with the traditional exceptions.",
 "Were you ever told you're Manglik? 👇", tags("dosha", "love"), share="Send this to someone worried about Manglik dosha 🔁")
simple("dosha", "Manglik dosha", "Manglik + marriage:\nthe honest truth", "Manglik and marriage: here's the honest truth.",
 [T("Matching tradition", "Often both partners being Manglik is treated as balancing.", "Tradition often treats two Manglik partners as balancing each other."),
  T("Look wider", "7th house, its lord, Venus, and dasha timing all matter.", "But the seventh house, its lord, Venus and dasha timing matter just as much."),
  T("No fear", "It's one factor, never a verdict on your marriage.", "It's one factor. Never a verdict on your marriage.")],
 cta_save(), "Manglik and\nmarriage", "One factor, not a verdict", "Manglik dosha and marriage: what really matters in kundli matching",
 "Manglik status is one factor. Traditional matching also weighs the 7th house, its lord, Venus and dasha timing.", "Did Manglik come up in your matchmaking? 👇", tags("dosha", "love"), share="Send this to someone in the middle of matchmaking 🔁")
simple("dosha", "Kaal Sarp", "Kaal Sarp dosha:\nwhat texts say", "Kaal Sarp dosha. What do the classical texts actually say?",
 [T("The idea", "All planets hemmed between Rahu and Ketu.", "The idea: all seven planets sit on one side of the Rahu–Ketu axis."),
  T("The surprise", "It isn't described in the major classical Parashari texts.", "Surprise: it isn't found in the major classical Parashari texts."),
  T("What to do", "Read the whole chart and dashas, not one label.", "Read the whole chart and your dashas, not one scary label.")],
 cta_send("someone told they have Kaal Sarp"), "Kaal Sarp:\nthe facts", "Calm, honest explainer", "Kaal Sarp dosha explained: myth vs classical astrology",
 "Kaal Sarp = all planets between Rahu and Ketu. It's a later tradition and isn't described in major classical texts like BPHS. Read the whole chart.", "Have you been told you have Kaal Sarp dosha? 👇", tags("dosha", "myth"), share="Send this to someone worried about Kaal Sarp 🔁")
simple("dosha", "Pitra dosha", "Pitra dosha:\na calm explainer", "Pitra dosha. A calm, honest explainer.",
 [T("Usual definition", "Sun or 9th house afflicted, often by Rahu or Saturn.", "It usually means the Sun or ninth house afflicted, often by Rahu or Saturn."),
  T("The 9th house", "Father, ancestors, grace and dharma.", "The ninth house covers father, ancestors and grace."),
  T("Healthy view", "Honour your ancestors; don't fear a label.", "The healthy view: honour your ancestors, and don't fear a label.")],
 cta_save(), "Pitra dosha\nexplained", "Calm, honest, classical", "Pitra dosha meaning in Vedic astrology explained calmly",
 "Pitra dosha usually refers to affliction of the Sun or 9th house. Definitions vary. It's a prompt to honour ancestors, not a reason to fear.", "Have you heard of Pitra dosha in your family? 👇", tags("dosha", "myth"), share="Send this to someone anxious about doshas 🔁")
for ph, sign, what in [("Rising", "12th from Moon", "expenses, sleep and letting go"), ("Peak", "over the Moon", "mind, pressure and responsibility"), ("Setting", "2nd from Moon", "family, money and speech")]:
    simple("dosha", "Sade Sati", f"Sade Sati {ph.lower()}\nphase explained", f"The {ph.lower()} phase of Sade Sati. What it usually brings.",
     [S("2½", f"years · {ph} phase", f"Saturn {sign}", f"Each phase lasts about two and a half years. This one: Saturn {sign}."),
      T("Classic themes", what.capitalize() + ".", f"Classic themes: {what}."),
      T("What helps", "Routine, patience, honest effort.", "What helps: routine, patience and honest effort. Saturn rewards discipline.")],
     cta_send("someone in Sade Sati right now"), f"Sade Sati:\n{ph} phase", f"Saturn {sign}", f"Sade Sati {ph.lower()} phase meaning: Saturn {sign}",
     f"Sade Sati {ph.lower()} phase: Saturn transits {sign} (about 2½ years). Classic themes: {what}. Results depend on your full chart and dasha.", "Which Sade Sati phase are you in? 👇", tags("dosha", "moon"), share="Send this to someone in Sade Sati 🔁")

# ---------------- FOREIGN / WEALTH / TIMING ----------------
simple("foreign", "Foreign settlement", "Will you settle\nabroad? Look here", "Will you settle abroad? Jyotish looks at three places.",
 [L("Classic indicators", ["12th house: foreign lands", "9th house: long journeys", "Rahu: foreign links"], "The twelfth house, the ninth house, and Rahu."),
  T("Plus timing", "Dashas linked to these houses often coincide with moves.", "Moves often coincide with dashas linked to these houses."),
  T("Honest note", "Indicators show potential, not visas.", "Indicators show potential. Visas still need paperwork.")],
 cta_send("a friend planning to move abroad"), "Settling\nabroad?", "12th · 9th · Rahu", "Foreign settlement in Vedic astrology: 12th house, 9th house and Rahu",
 "Classical indicators of foreign travel/settlement: 12th house (foreign lands), 9th (long journeys), Rahu (foreign links), plus dashas connected to them.", "Do you want to move abroad? 👇", tags("foreign"), share="Send this to a friend planning to move abroad 🔁")
simple("foreign", "Foreign settlement", "Abroad career:\n4th vs 12th house", "Home or abroad? Your fourth and twelfth houses pull in opposite directions.",
 [T("4th house", "Homeland, roots, home comforts.", "The fourth house is homeland and roots."),
  T("12th house", "Foreign lands, distance, new beginnings far away.", "The twelfth house is foreign lands and distance."),
  T("The balance", "A strong 12th with an active 4th lord often shows a move.", "A strong twelfth, with activity on the fourth lord, is a classic sign of moving away.")],
 cta_comment("12th house sign"), "Home or\nabroad?", "4th vs 12th house", "4th house vs 12th house: settling abroad in Vedic astrology",
 "4th house = homeland and roots. 12th = foreign lands. Their lords and dashas are read together for relocation.", "Which sign is your 12th house? 👇", tags("foreign"), share="Save this to check your chart 📌")
simple("foreign", "Foreign settlement", "Rahu Mahadasha\nand foreign moves", "Running Rahu Mahadasha? Here's why foreign moves come up so often.",
 [S("18", "years of Rahu Mahadasha", "", "Rahu Mahadasha lasts eighteen years."),
  T("Rahu signifies", "The foreign, the unconventional, big ambition.", "Rahu signifies the foreign, the unconventional and big ambition."),
  T("Depends on placement", "Its house, sign and dispositor decide the story.", "Its house, sign and sign lord decide the story.")],
 cta_send("someone running Rahu Mahadasha"), "Rahu dasha\n& abroad", "18 years of Rahu", "Rahu Mahadasha and foreign travel or settlement",
 "Rahu Mahadasha (18 years) is classically linked with foreign connections and unconventional ambition. House, sign and dispositor decide how it plays out.", "Are you in Rahu Mahadasha? 👇", tags("foreign", "dasha"), share="Send this to someone in Rahu Mahadasha 🔁")
simple("late", "Late bloomer", "Late bloomer?\nYour chart may agree", "Feel like a late bloomer? Your chart may agree.",
 [L("Planet maturity ages", ["Jupiter 16 · Sun 22", "Moon 24 · Venus 25", "Mars 28 · Mercury 32", "Saturn 36 · Rahu 42 · Ketu 48"], "Tradition gives each planet a maturity age. Saturn's is thirty-six."),
  T("Saturn-led charts", "Strong Saturn often builds slowly and lasts.", "Saturn-led charts often build slowly and last longer."),
  T("Not too late", "Many charts peak in a later dasha.", "Many charts simply peak in a later dasha.")],
 cta_send("a friend who thinks it's too late"), "Late\nbloomer?", "Planet maturity ages", "Late bloomer in astrology: planetary maturity ages and Saturn",
 "Traditional planetary maturity ages: Jupiter 16, Sun 22, Moon 24, Venus 25, Mars 28, Mercury 32, Saturn 36, Rahu 42, Ketu 48.", "At what age did your life really start moving? 👇", tags("dasha", extra=["#latebloomer"]), share="Send this to a friend who thinks it's too late 🔁")
simple("late", "Late bloomer", "Success after 36?\nHere's why", "Success after thirty-six? There's a Saturn reason.",
 [S("36", "Saturn's maturity age", "in traditional Jyotish", "In tradition, Saturn matures at thirty-six."),
  T("Saturn's style", "Delay, then durability.", "Saturn's style is delay first, then durability."),
  T("Check", "Saturn's house, sign and dasha in your chart.", "Check Saturn's house, sign and dasha in your own chart.")],
 cta_save(), "Success\nafter 36", "Saturn matures late", "Saturn maturity age 36 and late success in Vedic astrology",
 "Saturn's traditional maturity age is 36. Saturn-heavy charts often show slow builds and lasting results.", "Did things change for you after 30? 👇", tags("graha", extra=["#shani"]), share="Send this to someone in their 30s 🔁")
for name, defn, vo, cap in [
    ("Dhana yoga", "Links between lords of 1, 2, 5, 9 and 11.", "Dhana yogas link the lords of the first, second, fifth, ninth and eleventh houses.", "Dhana yoga: connections between the lords of the 1st, 2nd, 5th, 9th and 11th houses."),
    ("Lakshmi yoga", "A strong 9th lord in an angle or trine, with a strong Lagna lord.", "Lakshmi yoga: a strong ninth lord in an angle or trine, with a strong Lagna lord.", "Lakshmi yoga (definitions vary): strong 9th lord in a kendra/trikona in own or exalted sign, with a strong Lagna lord."),
    ("Gajakesari yoga", "Jupiter in an angle from the Moon.", "Gajakesari: Jupiter in an angle from your Moon. It's actually common.", "Gajakesari yoga: Jupiter in a kendra (1, 4, 7, 10) from the Moon. It's common, so strength matters."),
    ("Raja yoga", "An angle lord connected with a trine lord.", "Raja yoga: a lord of an angle connected with a lord of a trine.", "Raja yoga: connection between a kendra lord and a trikona lord."),
]:
    simple("wealth", "Wealth yogas", f"Do you have\n{name}?", f"Do you have {name}? Here's how to spot it.",
     [T(name, defn, vo), T("Strength matters", "Dignity, house and dasha decide if it delivers.", "A yoga delivers only if the planets are strong and their dasha runs."),
      T("Common, not rare", "Most charts have some yoga. Timing is key.", "Most charts have some yoga. Timing is the key."),
      G("page-dasha-periods", "Yogas + timing", "Complete Life Kundli lists yogas and your lifetime dasha timeline", "The Complete Life Kundli lists your yogas and your lifetime dasha timeline.")],
     cta_comment("yogas", f"Comment if you\nhave {name.split()[0]}"), name, "Wealth yoga explained", f"{name} in Vedic astrology: meaning and how to check your kundli", cap + " A yoga delivers mainly when its planets are strong and their dasha runs.",
     f"Do you have {name}? 👇", tags("wealth", "yoga"), share="Save this to check your chart 📌")
for focus, lord, vo2, ttl in [("career switch", "10th lord", "Career shifts often line up with the dasha of the tenth lord or planets in the tenth.", "Career switch\ntiming"),
                              ("promotion", "11th lord", "Gains and promotions often show in the dasha of the eleventh or tenth lord.", "Promotion\ntiming")]:
    simple("timing", "Career timing", f"When will your\n{focus} happen?", f"When will your {focus} happen? Look at your dasha.",
     [T(f"The {lord}", vo2.split(' often')[0] + ".", vo2),
      T("Transits", "Jupiter or Saturn crossing the 10th often coincide.", "Jupiter or Saturn crossing the tenth house often coincides."),
      P("site-reports", "Focused report", "Career and Money Report, five forty-nine rupees, covers these themes.")],
     cta_send("someone waiting for a career move"), ttl, f"Dasha of the {lord}", f"{focus.capitalize()} timing in Vedic astrology: dasha and transits",
     f"{vo2} Transits of Jupiter and Saturn over the 10th are also watched. Career & Money Report: ₹549.", "When did your last career change happen? 👇", tags("career"), share="Send this to someone waiting for a career move 🔁")
for focus, vo2, ttl in [("marriage", "Marriage windows often open in the dasha of the seventh lord, Venus, or planets in the seventh.", "Marriage\ntiming"),
                        ("relationship", "Classically, the double transit of Jupiter and Saturn on the seventh is watched for commitment.", "Double transit\nrule")]:
    simple("timing", "Marriage timing", f"When will your\n{focus} happen?", f"When will your {focus} happen? Here's how Jyotish times it.",
     [T("Dasha first", vo2.split(',')[0] + ".", vo2),
      T("Venus", "The natural significator of marriage for everyone.", "Venus is the natural significator of marriage for everyone."),
      P("site-reports", "Love & Marriage Timing", "The Love and Marriage Timing Report is five forty-nine rupees.")],
     cta_send("a friend waiting to get married"), ttl, "7th lord · Venus · dasha", f"{focus.capitalize()} timing in kundli: dasha and transits explained",
     f"{vo2} Love & Marriage Timing Report: ₹549.", "Comment your 7th house sign 👇", tags("love"), share="Send this to a friend waiting to get married 🔁")

# ---------------- LUCKY DAYS / COLOURS / DIRECTIONS ----------------
for title, items, vo, cap in [
    ("Planet of each weekday", ["Sun: Sunday · Moon: Monday", "Mars: Tuesday · Mercury: Wed", "Jupiter: Thursday", "Venus: Friday · Saturn: Sat"], "Each weekday belongs to a planet. Sunday to the Sun, Saturday to Saturn.", "Weekday rulers: Sun-Sunday, Moon-Monday, Mars-Tuesday, Mercury-Wednesday, Jupiter-Thursday, Venus-Friday, Saturn-Saturday."),
    ("Planet directions", ["Sun: East · Mars: South", "Mercury: North · Saturn: West", "Jupiter: North-east", "Venus: South-east · Rahu: SW"], "Each planet also rules a direction. Jupiter, the north-east.", "Directions: Sun east, Moon north-west, Mars south, Mercury north, Jupiter north-east, Venus south-east, Saturn west, Rahu south-west."),
    ("Planet colours", ["Sun: orange · Moon: white", "Mars: red · Mercury: green", "Jupiter: yellow", "Venus: white · Saturn: dark blue"], "And colours: orange for the Sun, green for Mercury, yellow for Jupiter.", "Traditional colours: Sun orange/red, Moon white, Mars red, Mercury green, Jupiter yellow, Venus white, Saturn dark blue/black."),
]:
    simple("lucky", "Lucky days", f"{title}:\nsave this", f"{title}. Save this cheat sheet.",
     [L(title, items, vo), T("Use your Lagna lord", "Start with your Lagna lord's day and colour.", "Practical tip: start with your Lagna lord's day and colour."),
      T("Keep it practical", "It's a cue for intention, not a rule for fear.", "Use it as a cue for intention, never as a rule for fear.")],
     cta_save(), title, "Jyotish cheat sheet", f"{title} in Vedic astrology cheat sheet", cap, "Which planet rules your Lagna? 👇", tags("graha", extra=["#luckyday"]), share="Save this cheat sheet 📌")
for hook, vo, mids, cap in [
    ("5 non-superstitious\nJyotish habits", "Five Jyotish habits that aren't superstition.",
     [L("Practical habits", ["Know your Lagna & Moon", "Track your dasha", "Plan big moves with timing", "Read, don't fear"], "Know your Lagna and Moon. Track your dasha. Plan big moves. Read, don't fear.")], "Practical Jyotish: know your Lagna and Moon, track your dasha, plan with timing, read without fear."),
    ("Astrology without\nfear: 3 rules", "Three rules for using astrology without fear.",
     [L("Three rules", ["No single factor decides", "Timing beats labels", "Your choices still count"], "No single factor decides. Timing beats labels. And your choices still count.")], "Three rules: no single factor decides, timing beats labels, choices count."),
]:
    simple("lucky", "Practical Jyotish", hook, vo, mids + [T("Start here", "Get your free chart and read it calmly.", "Start with your free chart, and read it calmly."), tool("your Lagna, Moon and dasha", "Start free")],
     cta_save(), hook.replace("\n", " ").split(":")[0][:22], "Practical, calm Jyotish", "Practical Vedic astrology tips without superstition", cap, "Which rule do you need most? 👇", tags("myth"), share="Send this to someone who fears astrology 🔁")
