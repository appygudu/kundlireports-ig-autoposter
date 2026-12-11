"""Knowledge base for the 365 Reel scripts.
Astrology content is classical Parashari / Vimshottari material, phrased as tradition ("classical texts say"),
never as guaranteed prediction. Site facts come only from kundlireports.com (reviewed 11 Dec 2026)."""

SIGNS = [  # english, sanskrit, ruler, element, modality, lagna traits, moon (emotional) traits
 ("Aries","Mesha","Mars","fire","movable",["Initiative","Courage","Directness","Quick starts"],["Quick to feel, quick to move on","Needs action to process emotions","Honest, sometimes blunt"]),
 ("Taurus","Vrishabha","Venus","earth","fixed",["Steadiness","Patience","Loyalty","Love of beauty"],["Seeks emotional security","Calm, slow to anger","Comforted by routine and beauty"]),
 ("Gemini","Mithuna","Mercury","air","dual",["Curiosity","Wit","Adaptability","Love of words"],["Thinks through feelings","Needs conversation","Restless when bored"]),
 ("Cancer","Karka","Moon","water","movable",["Nurturing","Sensitivity","Strong memory","Home-centred"],["Deeply caring","Moods follow the tides","Protective of loved ones"]),
 ("Leo","Simha","Sun","fire","fixed",["Dignity","Leadership","Warmth","Self-expression"],["Generous with affection","Needs to feel valued","Proud, loyal heart"]),
 ("Virgo","Kanya","Mercury","earth","dual",["Analysis","Precision","Service","Practical skill"],["Shows care through help","Worries when things feel messy","Calmed by order"]),
 ("Libra","Tula","Venus","air","movable",["Balance","Diplomacy","Aesthetics","Partnership"],["Seeks harmony","Dislikes conflict","Feels best in good company"]),
 ("Scorpio","Vrishchika","Mars","water","fixed",["Intensity","Depth","Privacy","Resilience"],["Feels deeply, shows little","Loyal, all-or-nothing","Classically a challenging Moon placement"]),
 ("Sagittarius","Dhanu","Jupiter","fire","dual",["Idealism","Learning","Travel","Candour"],["Optimistic","Needs freedom and meaning","Lifted by learning and travel"]),
 ("Capricorn","Makara","Saturn","earth","movable",["Ambition","Discipline","Patience","Pragmatism"],["Reserved with feelings","Finds calm in duty","Matures with time"]),
 ("Aquarius","Kumbha","Saturn","air","fixed",["Independence","Originality","Ideals","Detachment"],["Needs space","Feels for causes and groups","Thinks before feeling"]),
 ("Pisces","Meena","Jupiter","water","dual",["Compassion","Imagination","Intuition","Spiritual pull"],["Empathic, absorbs moods","Dreamy and creative","Needs quiet to recharge"]),
]
SIGN_INDEX = {s[0]: i for i, s in enumerate(SIGNS)}
def sign_at(lagna_idx, house):  # house 1..12 -> sign tuple
    return SIGNS[(lagna_idx + house - 1) % 12]

ORD = {1:"1st",2:"2nd",3:"3rd",4:"4th",5:"5th",6:"6th",7:"7th",8:"8th",9:"9th",10:"10th",11:"11th",12:"12th"}
ORD_SPOKEN = {1:"first",2:"second",3:"third",4:"fourth",5:"fifth",6:"sixth",7:"seventh",8:"eighth",9:"ninth",10:"tenth",11:"eleventh",12:"twelfth"}

HOUSES = {  # name, short title, significations, karaka(s), report tie
 1:("Tanu bhava","The self",["Body and vitality","Temperament","Overall direction of life"],"the Sun","Lagna Report"),
 2:("Dhana bhava","Wealth and family",["Accumulated wealth","Family","Speech","Food habits"],"Jupiter","Career & Money Report"),
 3:("Sahaja bhava","Courage and effort",["Courage and initiative","Siblings","Communication","Short journeys"],"Mars","Complete Life Kundli"),
 4:("Sukha bhava","Home and heart",["Mother","Home and property","Vehicles","Inner peace"],"the Moon","Complete Life Kundli"),
 5:("Putra bhava","Creativity and children",["Children","Intelligence","Creativity","Past merit (purva punya)"],"Jupiter","Complete Life Kundli"),
 6:("Ripu bhava","Obstacles and service",["Competition","Debts","Health routines","Service and daily work"],"Mars and Saturn","Complete Life Kundli"),
 7:("Kalatra bhava","Partnership",["Marriage","Business partners","Contracts","Public dealings"],"Venus","Love & Marriage Timing Report"),
 8:("Randhra bhava","Transformation",["Longevity","Sudden change","Hidden matters","Inheritance"],"Saturn","Complete Life Kundli"),
 9:("Dharma bhava","Fortune and wisdom",["Luck and grace","Father and teachers","Higher learning","Long journeys"],"Jupiter","Complete Life Kundli"),
 10:("Karma bhava","Career and status",["Profession","Reputation","Authority","Public action"],"the Sun, Mercury, Jupiter and Saturn","Career & Money Report"),
 11:("Labha bhava","Gains",["Income and gains","Networks and friends","Elder siblings","Fulfilled wishes"],"Jupiter","Career & Money Report"),
 12:("Vyaya bhava","Release",["Expenses","Foreign lands","Sleep and retreat","Liberation (moksha)"],"Saturn","Complete Life Kundli"),
}
def house_groups(n):
    g = []
    if n in (1,4,7,10): g.append("Kendra (angle)")
    if n in (1,5,9): g.append("Trikona (trine)")
    if n in (6,8,12): g.append("Dusthana (difficult house)")
    if n in (3,6,10,11): g.append("Upachaya (improves with time)")
    if n in (2,7): g.append("Maraka house")
    return g

GRAHAS = {
 "Sun":dict(sk="Surya",kar=["Soul and self-confidence","Father and authority","Vitality","Government"],exalt="Aries",debil="Libra",own=["Leo"],
            friends=["Moon","Mars","Jupiter"],neutral=["Mercury"],enemies=["Venus","Saturn"],years=6,themes=["Recognition","Authority","Self-definition"]),
 "Moon":dict(sk="Chandra",kar=["Mind and emotions","Mother","Comfort","Public mood"],exalt="Taurus",debil="Scorpio",own=["Cancer"],
            friends=["Sun","Mercury"],neutral=["Mars","Jupiter","Venus","Saturn"],enemies=[],years=10,themes=["Emotions","Home and family","Public life"]),
 "Mars":dict(sk="Mangal",kar=["Energy and courage","Siblings","Land and property","Technical skill"],exalt="Capricorn",debil="Cancer",own=["Aries","Scorpio"],
            friends=["Sun","Moon","Jupiter"],neutral=["Venus","Saturn"],enemies=["Mercury"],years=7,themes=["Drive","Competition","Property"]),
 "Mercury":dict(sk="Budha",kar=["Intellect and speech","Commerce","Writing","Learning skills"],exalt="Virgo",debil="Pisces",own=["Gemini","Virgo"],
            friends=["Sun","Venus"],neutral=["Mars","Jupiter","Saturn"],enemies=["Moon"],years=17,themes=["Learning","Business","Communication"]),
 "Jupiter":dict(sk="Guru",kar=["Wisdom and teachers","Children","Wealth","Dharma"],exalt="Cancer",debil="Capricorn",own=["Sagittarius","Pisces"],
            friends=["Sun","Moon","Mars"],neutral=["Saturn"],enemies=["Mercury","Venus"],years=16,themes=["Growth","Teachers and guidance","Family expansion"]),
 "Venus":dict(sk="Shukra",kar=["Love and marriage","Art and beauty","Comforts","Vehicles"],exalt="Pisces",debil="Virgo",own=["Taurus","Libra"],
            friends=["Mercury","Saturn"],neutral=["Mars","Jupiter"],enemies=["Sun","Moon"],years=20,themes=["Relationships","Creativity","Comforts"]),
 "Saturn":dict(sk="Shani",kar=["Discipline and duty","Longevity","Hard work","Patience"],exalt="Libra",debil="Aries",own=["Capricorn","Aquarius"],
            friends=["Mercury","Venus"],neutral=["Jupiter"],enemies=["Sun","Moon","Mars"],years=19,themes=["Responsibility","Structure","Slow, lasting results"]),
 "Rahu":dict(sk="Rahu",kar=["Ambition and obsession","The unconventional","Foreign things","Technology"],exalt=None,debil=None,own=[],
            friends=[],neutral=[],enemies=[],years=18,themes=["Sudden ambition","Foreign links","Breaking norms"]),
 "Ketu":dict(sk="Ketu",kar=["Detachment","Spirituality","Past skills","Research and insight"],exalt=None,debil=None,own=[],
            friends=[],neutral=[],enemies=[],years=7,themes=["Letting go","Inner search","Unexpected turns"]),
}
DASHA_ORDER = ["Ketu","Venus","Sun","Moon","Mars","Rahu","Jupiter","Saturn","Mercury"]
NUM_WORDS = {6:"six",7:"seven",10:"ten",16:"sixteen",17:"seventeen",18:"eighteen",19:"nineteen",20:"twenty"}

NAKSHATRAS = [  # name, lord, deity, symbol, span
 ("Ashwini","Ketu","the Ashwini Kumaras, healers of the gods","a horse's head","Aries 0°–13°20′","Speed, healing, new beginnings"),
 ("Bharani","Venus","Yama, lord of dharma","the yoni","Aries 13°20′–26°40′","Restraint, creation, responsibility"),
 ("Krittika","Sun","Agni, the fire god","a razor or flame","Aries 26°40′–Taurus 10°","Sharpness, purification, standards"),
 ("Rohini","Moon","Brahma, the creator","an ox cart","Taurus 10°–23°20′","Growth, beauty, fertility"),
 ("Mrigashira","Mars","Soma","a deer's head","Taurus 23°20′–Gemini 6°40′","Searching, curiosity, gentleness"),
 ("Ardra","Rahu","Rudra, the storm","a teardrop","Gemini 6°40′–20°","Storms, effort, renewal"),
 ("Punarvasu","Jupiter","Aditi, mother of the gods","a quiver of arrows","Gemini 20°–Cancer 3°20′","Return, renewal, generosity"),
 ("Pushya","Saturn","Brihaspati, teacher of the gods","a cow's udder","Cancer 3°20′–16°40′","Nourishment, care, tradition"),
 ("Ashlesha","Mercury","the Nagas, serpent deities","a coiled serpent","Cancer 16°40′–30°","Insight, intensity, hidden depth"),
 ("Magha","Ketu","the Pitrs, the ancestors","a royal throne","Leo 0°–13°20′","Lineage, honour, authority"),
 ("Purva Phalguni","Venus","Bhaga, god of delight","the front legs of a bed","Leo 13°20′–26°40′","Rest, pleasure, creativity"),
 ("Uttara Phalguni","Sun","Aryaman, god of contracts","the back legs of a bed","Leo 26°40′–Virgo 10°","Commitment, patronage, kindness"),
 ("Hasta","Moon","Savitar, the sun god","an open hand","Virgo 10°–23°20′","Skill, craft, dexterity"),
 ("Chitra","Mars","Vishvakarma, the divine architect","a bright jewel","Virgo 23°20′–Libra 6°40′","Design, beauty, building"),
 ("Swati","Rahu","Vayu, the wind","a young shoot swaying in the wind","Libra 6°40′–20°","Independence, flexibility, trade"),
 ("Vishakha","Jupiter","Indra and Agni","a triumphal arch","Libra 20°–Scorpio 3°20′","Goals, determination, focus"),
 ("Anuradha","Saturn","Mitra, god of friendship","a lotus","Scorpio 3°20′–16°40′","Devotion, friendship, persistence"),
 ("Jyeshtha","Mercury","Indra, king of the gods","a round amulet","Scorpio 16°40′–30°","Seniority, protection, responsibility"),
 ("Mula","Ketu","Nirriti","a tied bunch of roots","Sagittarius 0°–13°20′","Roots, investigation, uprooting"),
 ("Purva Ashadha","Venus","Apas, the waters","a winnowing fan","Sagittarius 13°20′–26°40′","Conviction, purification, energy"),
 ("Uttara Ashadha","Sun","the Vishvadevas","an elephant's tusk","Sagittarius 26°40′–Capricorn 10°","Lasting victory, ethics, endurance"),
 ("Shravana","Moon","Vishnu","an ear","Capricorn 10°–23°20′","Listening, learning, connection"),
 ("Dhanishta","Mars","the eight Vasus","a drum","Capricorn 23°20′–Aquarius 6°40′","Rhythm, music, prosperity"),
 ("Shatabhisha","Rahu","Varuna, lord of the waters","an empty circle","Aquarius 6°40′–20°","Healing, secrecy, independence"),
 ("Purva Bhadrapada","Jupiter","Aja Ekapada, the one-footed goat","a sword","Aquarius 20°–Pisces 3°20′","Intensity, idealism, transformation"),
 ("Uttara Bhadrapada","Saturn","Ahir Budhnya, serpent of the deep","the back legs of a funeral cot","Pisces 3°20′–16°40′","Depth, patience, wisdom"),
 ("Revati","Mercury","Pushan, protector of travellers","a fish","Pisces 16°40′–30°","Safe journeys, nourishment, completion"),
]

# ---------- Numerology (Indian / Vedic tradition; Chaldean letter values for names) ----------
NUMBERS = {  # planet, lucky day, colours, strengths, blind spots, work fit
 1:("Sun","Sunday","gold and orange",["Leadership","Self-belief","Initiative"],["Ego clashes","Impatience with slow people"],["Leadership roles","Government","Own venture"]),
 2:("Moon","Monday","white and silver",["Empathy","Imagination","Diplomacy"],["Mood swings","Overthinking"],["Counselling","Creative work","Hospitality"]),
 3:("Jupiter","Thursday","yellow",["Wisdom","Teaching","Optimism"],["Preachiness","Over-commitment"],["Teaching","Law and advisory","Finance"]),
 4:("Rahu","Saturday","grey and electric blue",["Original thinking","Hard work","Systems"],["Sudden ups and downs","Rebelling against rules"],["Technology","Research","Unconventional fields"]),
 5:("Mercury","Wednesday","green",["Quick mind","Communication","Business sense"],["Restlessness","Scattered focus"],["Sales and media","Trade","Writing"]),
 6:("Venus","Friday","white and pastel pink",["Charm","Aesthetics","Loyalty in love"],["Indulgence","People-pleasing"],["Design and fashion","Arts","Luxury and hospitality"]),
 7:("Ketu","Monday","smoky grey and light green",["Intuition","Research","Spiritual depth"],["Detachment","Feeling misunderstood"],["Research","Healing","Spiritual or analytical work"]),
 8:("Saturn","Saturday","dark blue and black",["Endurance","Discipline","Long-term building"],["Delays","Carrying too much alone"],["Law and administration","Industry","Real estate"]),
 9:("Mars","Tuesday","red",["Courage","Energy","Protectiveness"],["Anger","Rushing in"],["Defence and sport","Engineering","Surgery and emergency work"]),
}
MULANK_DATES = {n:[d for d in range(1,32) if (d-1)%9+1==n] for n in range(1,10)}
CHALDEAN = dict(A=1,I=1,J=1,Q=1,Y=1,B=2,K=2,R=2,C=3,G=3,L=3,S=3,D=4,M=4,T=4,E=5,H=5,N=5,X=5,U=6,V=6,W=6,O=7,Z=7,F=8,P=8)
def reduce(n):
    while n>9: n=sum(int(c) for c in str(n))
    return n
# Number harmony follows Parashari natural planetary friendships for 1,2,3,5,6,8,9.
# 4 (Rahu) and 7 (Ketu) have no agreed friendship table; most Indian numerologists pair 4 with 1, 5, 6 and 7, and treat 4 with 8 cautiously.
GEMS = [  # name, hindi, planet
 ("Ruby","Manik","Sun"),("Pearl","Moti","Moon"),("Red Coral","Moonga","Mars"),("Emerald","Panna","Mercury"),
 ("Yellow Sapphire","Pukhraj","Jupiter"),("Diamond","Heera","Venus"),("Blue Sapphire","Neelam","Saturn"),
 ("Hessonite","Gomed","Rahu"),("Cat's Eye","Lehsunia","Ketu"),
]
SIDEREAL_SUN = {"Aries":"about 14 Apr – 14 May","Taurus":"about 15 May – 14 Jun","Gemini":"about 15 Jun – 16 Jul","Cancer":"about 17 Jul – 16 Aug",
 "Leo":"about 17 Aug – 16 Sep","Virgo":"about 17 Sep – 16 Oct","Libra":"about 17 Oct – 15 Nov","Scorpio":"about 16 Nov – 15 Dec",
 "Sagittarius":"about 16 Dec – 13 Jan","Capricorn":"about 14 Jan – 12 Feb","Aquarius":"about 13 Feb – 13 Mar","Pisces":"about 14 Mar – 13 Apr"}
