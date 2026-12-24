# -*- coding: utf-8 -*-
"""Topic-specific 1-2 minute (230-285 words) deep-dive enrichment for Days 11-365 of reels_365_hi.json.

Reuses classical pure-Devanagari tables from tools/deepdive/deep_tables.py so every rendered
KundliReports Hindi Reel delivers deep classical nuance, strong vs weak signs, career/wealth,
relationships, and timing/practical guidance.
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DD_DIR = os.path.abspath(os.path.join(HERE, "..", "deepdive"))
if DD_DIR not in sys.path:
    sys.path.insert(0, DD_DIR)

from deep_tables import GRAHA_DEEP, HOUSE_DEEP, RASHI_DEEP, NAK_DEEP

HOUSE_KEYS = [
    ("प्रथम भाव", 0), ("पहले भाव", 0), ("द्वितीय भाव", 1), ("दूसरे भाव", 1),
    ("तृतीय भाव", 2), ("तीसरे भाव", 2), ("चतुर्थ भाव", 3), ("चौथे भाव", 3),
    ("पंचम भाव", 4), ("पाँचवें भाव", 4), ("पांचवें भाव", 4), ("षष्ठ भाव", 5), ("छठे भाव", 5),
    ("सप्तम भाव", 6), ("सातवें भाव", 6), ("अष्टम भाव", 7), ("आठवें भाव", 7),
    ("नवम भाव", 8), ("नौवें भाव", 8), ("दशम भाव", 9), ("दसवें भाव", 9),
    ("एकादश भाव", 10), ("ग्यारहवें भाव", 10), ("द्वादश भाव", 11), ("बारहवें भाव", 11),
]


def _find_graha(text):
    for g in ("सूर्य", "चंद्रमा", "चंद्र", "मंगल", "बुध", "बृहस्पति", "गुरु", "शुक्र", "शनि", "राहु", "केतु"):
        if g in text:
            if g == "चंद्र":
                return "चंद्रमा"
            if g == "बृहस्पति":
                return "गुरु"
            return g
    return None


def _find_house(text):
    for k, idx in HOUSE_KEYS:
        if k in text:
            return idx
    return None


def _find_rashi(text):
    for r in RASHI_DEEP:
        if r in text:
            return r
    return None


def _find_nak(text):
    for n in NAK_DEEP:
        if n in text:
            return n
    return None


def _split_cta(vo: str):
    """Split off the closing CTA sentence mentioning कुंडली रिपोर्ट्स डॉट कॉम so we insert deep analysis before it."""
    sents = [s.strip() for s in re.split(r"(?<=[।?!])s+", vo.strip()) if s.strip()]
    if len(sents) >= 2 and "कुंडली रिपोर्ट्स डॉट कॉम" in sents[-1]:
        return " ".join(sents[:-1]), sents[-1]
    return vo.strip(), ""


def enrich_voiceover(day: int, module: str, title_hi: str, subtitle_hi: str, voiceover_hi: str) -> str:
    if day <= 10:
        return voiceover_hi

    body, cta = _split_cta(voiceover_hi)
    ctx = f"{module} {title_hi} {subtitle_hi}"
    g = _find_graha(ctx)
    h = _find_house(ctx)
    r = _find_rashi(ctx)
    nk = _find_nak(ctx)

    additions = []

    if module.startswith("Planet in House:") and g and h is not None:
        gp = GRAHA_DEEP[g]
        hp = HOUSE_DEEP[h]
        additions = [gp["strong_weak"], gp["career"], gp["relation"], hp["timing"]]
    elif module == "12 Bhavas (Houses)" and h is not None:
        hp = HOUSE_DEEP[h]
        additions = [
            hp["class"],
            hp["strong_weak"],
            hp["career_rel"],
            "पारिवारिक और निजी जीवन में इस भाव की मजबूती व्यक्ति को मानसिक सुरक्षा, सही संगति और संतुलित व्यवहार देती है, जबकि पाप प्रभाव होने पर धैर्य और स्पष्ट संवाद अत्यंत आवश्यक हो जाता है।",
            hp["timing"],
        ]
    elif module == "9 Grahas (Planets)" and g:
        gp = GRAHA_DEEP[g]
        additions = [gp["strong_weak"], gp["career"], gp["relation"], gp["timing"]]
    elif module == "27 Nakshatras" and nk:
        lord, deity, sym, gana, car, rel, tim = NAK_DEEP[nk]
        gp = GRAHA_DEEP.get("गुरु" if lord == "बृहस्पति" else lord, GRAHA_DEEP["सूर्य"])
        additions = [
            f"शास्त्रीय दृष्टि से {nk} नक्षत्र का गण {gana} है और इसके स्वामी {lord} की कुंडली में स्थिति तय करती है कि इसके शुभ गुण कितनी सहजता से प्रकट होंगे।",
            gp["strong_weak"],
            f"करियर और धन की दृष्टि से {car}",
            rel,
            tim,
        ]
    elif module == "12 Lagnas (Ascendants)" and r:
        rp = RASHI_DEEP[r]
        additions = [rp["strong_weak"], rp["career"], rp["relation"], rp["timing"]]
    elif module == "40 Major Yogas & Doshas":
        gp = GRAHA_DEEP[g] if g else None
        additions = [
            gp["strong_weak"] if gp else "किसी भी योग या दोष का वास्तविक फल इस बात पर निर्भर करता है कि उसे बनाने वाले ग्रह किस राशि में हैं, उनका अंश बल कितना है और उन पर गुरु या शनि जैसी कौन सी दृष्टि पड़ रही है।",
            gp["career"] if gp else "करियर और धन के स्तर पर जब यह योग बलवान होकर सक्रिय होता है, तो व्यक्ति को सही समय पर उच्च पद, प्रभावशाली पहचान, नए आय स्रोत और समाज में स्थायी सम्मान दिलाता है।",
            gp["relation"] if gp else "रिश्तों और पारिवारिक जीवन में भी कुंडली के इस संयोजन का गहरा असर दिखता है, क्योंकि मानसिक शांति और आर्थिक स्थिरता सीधे दांपत्य और पारिवारिक सामंजस्य को मजबूत बनाती है।",
            "याद रखें कि कुंडली में बना कोई भी योग केवल एक संभावना है; वह वास्तविक घटना तभी बनता है जब संबंधित ग्रहों की महादशा, अंतर्दशा और अनुकूल गोचर एक साथ सक्रिय हों।",
        ]
    elif module == "Mahadasha & Antardasha":
        gp = GRAHA_DEEP[g] if g else GRAHA_DEEP["गुरु"]
        additions = [
            gp["strong_weak"],
            gp["career"],
            gp["relation"],
            "महादशा के भीतर अलग अलग ग्रहों की अंतर्दशाएँ परिणामों का रंग बदलती हैं, इसलिए पूरे समय को एक जैसा मानने के बजाय वर्तमान अंतर्दशा, भाव स्वामित्व और गोचर को साथ मिलाकर देखना चाहिए।",
        ]
    elif module == "Sade Sati, Dhaiya & Gochar":
        gp = GRAHA_DEEP[g] if g else GRAHA_DEEP["शनि"]
        additions = [
            gp["strong_weak"],
            "करियर और धन के क्षेत्र में गोचर का यह चरण शॉर्टकट छोड़कर ठोस परिश्रम, लिखित स्पष्टता और दीर्घकालिक योजना अपनाने वालों को अत्यंत मजबूत पद, अनुभव और स्थायी आर्थिक आधार देता है।",
            "रिश्तों और परिवार में इस दौरान धैर्य, विनम्र वाणी और अपनों के प्रति जिम्मेदारी निभाने से पुराने तनाव सुलझते हैं और वास्तविक भरोसे वाले संबंध और गहरे होकर सामने आते हैं।",
            "सटीक गोचर फल जानने के लिए केवल चंद्र राशि ही नहीं, बल्कि जन्म कुंडली की चल रही महादशा, अष्टकवर्ग बिंदु और लग्न के लिए उस ग्रह के योगकारक स्वभाव को अवश्य परखना चाहिए।",
        ]
    elif module == "Divisional Charts & Advanced Mechanics":
        additions = [
            "वैदिक ज्योतिष में जन्म कुंडली को वृक्ष का तना माना जाता है, जबकि वर्ग कुंडलियाँ और सूक्ष्म सिद्धांत उसकी शाखाओं और फलों की सटीक गुणवत्ता दिखाते हैं।",
            "जब लग्न कुंडली और संबंधित वर्ग कुंडली दोनों में कोई ग्रह बलवान, मित्र राशि और शुभ दृष्टि में हो, तो जीवन के उस क्षेत्र में स्पष्ट, टिकाऊ और बिना अनावश्यक बाधा के परिणाम मिलते हैं।",
            "करियर और धन के निर्णय लेते समय इन सूक्ष्म तकनीकों से यह पहचानना आसान होता है कि किस क्षेत्र में आपकी स्वाभाविक दक्षता सबसे अधिक है और किस वर्ष में विस्तार सुरक्षित रहेगा।",
            "रिश्तों और पारिवारिक जीवन की गहराई समझने में भी ये सिद्धांत केवल ऊपरी लक्षण देखने के बजाय स्थायी सामंजस्य, परिपक्वता और दीर्घकालिक सुख का सही चित्र प्रस्तुत करते हैं।",
        ]
    else:
        # Practical Vedic Jyotish & Life Applications
        gp = GRAHA_DEEP[g] if g else None
        hp = HOUSE_DEEP[h] if h is not None else None
        additions = [
            gp["strong_weak"] if gp else (hp["strong_weak"] if hp else "व्यावहारिक ज्योतिष में किसी भी जीवन प्रश्न का उत्तर केवल एक ग्रह देखकर नहीं, बल्कि संबंधित भाव, भावेश और प्राकृतिक कारक तीनों की संयुक्त शक्ति को परखकर दिया जाता है।"),
            gp["career"] if gp else "करियर और आर्थिक उन्नति के लिए यह जानना अत्यंत उपयोगी होता है कि आपकी कुंडली के कर्म, लाभ और धन भाव किस ग्रह की दशा में सबसे अधिक अनुकूल फल दे रहे हैं।",
            gp["relation"] if gp else "रिश्तों, स्वास्थ्य और पारिवारिक संतुलन में समय से पहले ग्रह संकेत समझ लेने से व्यक्ति धैर्य, सही संवाद और अनुशासित दिनचर्या के माध्यम से कठिन चरणों को सहजता से पार कर लेता है।",
            "सच्चा ज्योतिष भय नहीं बल्कि स्पष्टता और सही समय प्रबंधन देता है, इसलिए हमेशा पूरी कुंडली, नवमांश और वर्तमान महादशा को मिलाकर व्यावहारिक निर्णय लेना चाहिए।",
        ]

    # Add a classical synthesis line if still below 225 words so every Day 11-365 hits ~80-98s cleanly
    additions.append(
        "सटीक फलादेश के लिए हमेशा लग्न कुंडली, चंद्र कुंडली, नवमांश और वर्तमान महादशा चारों को क्रम से मिलाकर देखना ही वैदिक ज्योतिष की सबसे प्रमाणित पद्धति है।"
    )
    parts = [body]
    for a in additions:
        candidate = " ".join(parts + [a] + ([cta] if cta else []))
        if len(candidate.split()) <= 300:
            parts.append(a)
    if cta:
        parts.append(cta)
    return " ".join(parts)
