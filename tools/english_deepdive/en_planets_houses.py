#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""108 unique Planet-in-House (9 Grahas x 12 Bhavas) deep-dive lessons in English."""

PLANETS = [
    {
        "key": "Sun",
        "sanskrit": "Surya",
        "theme": "surya_solar",
        "karaka": "soul, vitality, father, leadership, and inner authority",
        "strong": "quiet confidence, moral backbone, clear purpose, and natural respect from peers and elders",
        "weak": "rigid pride, impatience with authority, burnout, or a restless need for external validation",
        "career": "administration, executive leadership, medicine, policy, government service, and independent decision-making roles",
        "rel": "a deep bond with the father, clear family standards, and a need for mutual respect rather than ego battles",
        "maturity": "age 22",
        "remedy": "offering morning water to the rising Sun, honoring your word, and balancing ambition with genuine humility",
    },
    {
        "key": "Moon",
        "sanskrit": "Chandra",
        "theme": "chandra_silver",
        "karaka": "mind, emotional memory, mother, intuition, and inner nourishment",
        "strong": "emotional poise, quick empathy, creative imagination, and an instinctive sense of timing with people",
        "weak": "mood swings, overthinking late at night, absorbing other people's stress, or attaching security to approval",
        "career": "counseling, hospitality, design, healthcare, public relations, writing, and people-centered brand building",
        "rel": "warm loyalty, protective affection, strong ties to the mother, and a need for emotional safety at home",
        "maturity": "age 24",
        "remedy": "protecting your sleep rhythm, staying hydrated, practicing quiet breathwork, and caring for elders with patience",
    },
    {
        "key": "Mars",
        "sanskrit": "Mangal",
        "theme": "mangal_crimson",
        "karaka": "courage, drive, physical energy, engineering focus, and decisive action",
        "strong": "fearless initiative, sharp problem-solving under pressure, athletic stamina, and protective loyalty",
        "weak": "hair-trigger anger, impulsive shortcuts, sharp words in conflict, or burning energy on unnecessary fights",
        "career": "engineering, surgery, defense, real estate, operations, athletics, and high-stakes entrepreneurship",
        "rel": "passionate devotion and fierce protection, which thrives when directness is softened by patience and listening",
        "maturity": "age 28",
        "remedy": "channeling excess heat into daily physical exercise, pausing before reacting, and using strength to protect rather than dominate",
    },
    {
        "key": "Mercury",
        "sanskrit": "Budh",
        "theme": "budh_emerald",
        "karaka": "intellect, speech, commerce, analytical skill, and adaptability",
        "strong": "razor-sharp articulation, fast learning, clever negotiation, and the ability to turn ideas into practical systems",
        "weak": "mental restlessness, scattered focus across too many tabs, nervous over-analysis, or overly sarcastic humor",
        "career": "finance, software, law, journalism, consulting, marketing, trading, and data-driven business strategy",
        "rel": "playful curiosity, witty conversation, and lasting closeness built through honest dialogue and shared learning",
        "maturity": "age 32",
        "remedy": "writing ideas down to clear mental clutter, speaking with precision, and mentoring younger learners",
    },
    {
        "key": "Jupiter",
        "sanskrit": "Guru",
        "theme": "guru_gold",
        "karaka": "wisdom, dharma, higher learning, expansion, and ethical prosperity",
        "strong": "generous vision, sound judgment, natural mentorship, and steady growth backed by integrity and grace",
        "weak": "over-optimism without execution, preachiness, complacency, or promising more than your schedule allows",
        "career": "teaching, law, advisory, finance, research, publishing, coaching, and ethical organizational leadership",
        "rel": "warm guidance, shared values, loyalty to family traditions, and a partner who grows alongside your ideals",
        "maturity": "age 16",
        "remedy": "respecting teachers, studying timeless texts, keeping promises strictly, and pairing big vision with daily discipline",
    },
    {
        "key": "Venus",
        "sanskrit": "Shukra",
        "theme": "shukra_rose",
        "karaka": "love, aesthetics, harmony, material comfort, and creative refinement",
        "strong": "effortless charm, refined taste, diplomatic grace, and the ability to attract abundance through beauty and rapport",
        "weak": "people-pleasing, over-indulgence in luxury, avoiding tough conversations, or tying self-worth to romance",
        "career": "design, media, luxury brands, architecture, hospitality, arts, diplomacy, and client-facing wealth roles",
        "rel": "deep romance, sensual warmth, devotion to partnership, and a home filled with calm, art, and mutual care",
        "maturity": "age 25",
        "remedy": "cultivating gratitude for simple beauty, maintaining clean surroundings, and practicing honest emotional boundaries",
    },
    {
        "key": "Saturn",
        "sanskrit": "Shani",
        "theme": "shani_obsidian",
        "karaka": "karma, discipline, endurance, structure, and long-term mastery",
        "strong": "unshakeable grit, methodical craftsmanship, quiet authority, and wealth or status that endures for decades",
        "weak": "chronic self-doubt, fear of delay, emotional rigidity, or carrying heavy duties without asking for support",
        "career": "law, infrastructure, governance, engineering, audit, research, operations, and long-horizon institution building",
        "rel": "slow-burning, deeply loyal commitment that values reliability, maturity, and actions far more than flashy promises",
        "maturity": "age 36",
        "remedy": "showing up consistently even on hard days, treating service workers with deep respect, and embracing patient mastery",
    },
    {
        "key": "Rahu",
        "sanskrit": "Rahu",
        "theme": "rahu_indigo",
        "karaka": "ambition, innovation, foreign horizons, obsession, and breaking convention",
        "strong": "magnetic originality, fearless reinvention, viral reach, and rapid breakthroughs in emerging or global fields",
        "weak": "restless craving, chasing illusions, cutting ethical corners, or feeling dissatisfied even right after a big win",
        "career": "technology, media, international trade, research, aviation, psychology, and unconventional startup leadership",
        "rel": "intense, magnetic, sometimes unconventional bonds that demand radical honesty to stay grounded and stable",
        "maturity": "age 42",
        "remedy": "verifying facts before leaping, keeping routines anchored, avoiding shortcuts, and pairing bold ambition with ethics",
    },
    {
        "key": "Ketu",
        "sanskrit": "Ketu",
        "theme": "ketu_amber",
        "karaka": "detachment, past-life mastery, spiritual insight, research, and liberation",
        "strong": "piercing intuition, effortless skill in niche subjects, quiet fearlessness, and freedom from superficial drama",
        "weak": "sudden detachment from goals, feeling misunderstood, scattered motivation, or pulling away when closeness deepens",
        "career": "deep research, data science, healing, spiritual teaching, coding, investigation, and behind-the-scenes mastery",
        "rel": "soulful, low-drama bonds that flourish when personal space is respected and expectations stay clear and gentle",
        "maturity": "age 48",
        "remedy": "grounding spiritual insight in daily habits, completing what you start, and practicing quiet mindfulness without isolating",
    },
]

HOUSES = [
    (1, "1st House", "Tanu Bhava", "identity, physical vitality, first impressions, and personal direction",
     "shapes how the world reads you in the first five seconds and how you steer major life choices",
     "your self-image, health baseline, and independent initiative"),
    (2, "2nd House", "Dhana Bhava", "accumulated wealth, speech, family roots, and personal values",
     "directly colors your tone of voice, savings habits, food preferences, and relationship with early family lineage",
     "financial reserves, persuasive speech, and family harmony"),
    (3, "3rd House", "Sahaja Bhava", "courage, self-effort, communication, siblings, and hands-on skills",
     "activates bold initiative, short travels, writing, digital media, and the grit to build momentum from scratch",
     "daily willpower, creative expression, and entrepreneurial hustle"),
    (4, "4th House", "Sukha Bhava", "inner peace, home, mother, property, vehicles, and emotional foundation",
     "anchors your private sanctuary, real-estate instincts, academic roots, and how calm your mind feels behind closed doors",
     "domestic contentment, real estate, and emotional resilience"),
    (5, "5th House", "Putra Bhava", "intelligence, creativity, romance, children, and past-life merit",
     "illuminates your original ideas, speculative judgment, joyful self-expression, and devotion to craft or mentorship",
     "creative brilliance, romance, education, and strategic intuition"),
    (6, "6th House", "Ari Bhava", "daily service, health routines, problem-solving, competition, and resilience",
     "turns obstacles, rivals, and complex workflows into arenas where disciplined effort wins lasting victories",
     "work ethic, legal or analytical edge, debt management, and physical stamina"),
    (7, "7th House", "Yuvati Bhava", "marriage, committed partnerships, business alliances, and public dealings",
     "acts as a mirror through your spouse, clients, and collaborators, shaping how you negotiate equality and trust",
     "marital harmony, client magnetism, and contract negotiations"),
    (8, "8th House", "Randhra Bhava", "transformation, shared resources, research, longevity, and hidden truths",
     "pulls you beneath the surface toward deep psychology, inheritance, joint finances, crisis mastery, and reinvention",
     "investigative depth, joint wealth, and resilience during sudden turning points"),
    (9, "9th House", "Dharma Bhava", "higher wisdom, fortune, long-distance travel, mentors, and life philosophy",
     "expands your worldview through teachers, publishing, global horizons, and alignment with a higher ethical purpose",
     "good fortune, higher education, international growth, and dharmic clarity"),
    (10, "10th House", "Karma Bhava", "career, public reputation, authority, and visible worldly achievement",
     "places your work on a public stage, governing ambition, professional legacy, and how leaders recognize your output",
     "career ascent, social standing, and executive responsibility"),
    (11, "11th House", "Labha Bhava", "gains, income streams, influential networks, and fulfilled ambitions",
     "multiplies results through communities, elder siblings, scalable earnings, and long-range goals turning into reality",
     "cash flow, strategic alliances, and large-scale aspirations"),
    (12, "12th House", "Vyaya Bhava", "foreign lands, solitude, subconscious depth, sleep, and spiritual release",
     "draws growth through international connections, behind-the-scenes mastery, charitable giving, and deep inner retreat",
     "global opportunities, mindful spending, restful sleep, and quiet spiritual clarity"),
]

HEADERS = [
    "Core Placement",
    "Strengths & Gifts",
    "Shadow & Challenges",
    "Career & Wealth",
    "Relationships & Family",
    "Timing & Remedies",
]

PLANET_HOUSE = []
for p in PLANETS:
    for h_num, h_ord, h_skt, h_domain, h_effect, h_focus in HOUSES:
        topic = f"{p['key']} in the {h_ord}"
        subtitle = f"{p['sanskrit']} in {h_skt} • Graha Phal"
        hook = f"What really happens in your birth chart when {p['key']} sits in the {h_ord}?"
        ins1 = (
            f"In Vedic astrology, {p['key']} ({p['sanskrit']}) represents {p['karaka']}. "
            f"Placed in the {h_ord} ({h_skt}), which governs {h_domain}, this placement {h_effect}."
        )
        ins2 = (
            f"When {p['key']} is well-dignified here, it awakens {p['strong']}. "
            f"Over time, this becomes a signature strength in {h_focus}."
        )
        ins3 = (
            f"When stressed or afflicted in the {h_ord}, the shadow side surfaces as {p['weak']}. "
            f"Recognizing this early turns friction into conscious self-mastery."
        )
        ins4 = (
            f"For career and material growth, {p['key']} in the {h_ord} favors {p['career']}. "
            f"Breakthroughs arrive fastest when you align daily execution with {h_focus}."
        )
        ins5 = (
            f"In relationships and family life, this placement brings {p['rel']}. "
            f"Because the {h_ord} touches {h_domain}, honest communication and steady boundaries keep your closest ties thriving."
        )
        ins6 = (
            f"{p['key']} reaches natural planetary maturity around {p['maturity']}, and its {h_ord} themes intensify during {p['key']} Mahadasha, Antardasha, or major transits. "
            f"Practical alignment starts with {p['remedy']}."
        )
        PLANET_HOUSE.append({
            "topic": topic,
            "subtitle": subtitle,
            "theme": p["theme"],
            "hook": hook,
            "headers": HEADERS,
            "insights": [ins1, ins2, ins3, ins4, ins5, ins6],
            "tags": [f"#{p['key']}In{h_num}thHouse" if h_num > 3 else f"#{p['key']}In{h_ord.replace(' ', '')}", f"#{p['sanskrit']}", "#VedicAstrology"],
        })
