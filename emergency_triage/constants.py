"""
Emergency Triage Constants
=========================
Keywords, scoring weights, triage levels, and configuration for emergency detection.
"""

from typing import Dict, List, Any

# =============================================================================
# TRIAGE LEVELS (ESI-like 5-level system)
# =============================================================================

TRIAGE_LEVELS: Dict[int, Dict[str, Any]] = {
    1: {
        "name": "critical",
        "display_name": "CRITICAL",
        "display_name_hindi": "गंभीर",
        "display_name_marathi": "गंभीर",
        "color": "#DC2626",  # Red
        "bg_color": "#FEE2E2",
        "description": "Immediate life-threatening condition",
        "description_hindi": "तत्काल जीवन-घातक स्थिति",
        "action": "CALL 108 IMMEDIATELY",
        "action_hindi": "तुरंत 108 पर कॉल करें",
        "action_marathi": "लगेच 108 वर कॉल करा",
        "time_to_care": "Immediate",
        "max_wait_minutes": 0,
        "call_108": True,
        "icon": "🚨",
        "pulse_animation": True
    },
    2: {
        "name": "emergency",
        "display_name": "EMERGENCY",
        "display_name_hindi": "आपातकाल",
        "display_name_marathi": "आणीबाणी",
        "color": "#EA580C",  # Orange
        "bg_color": "#FFEDD5",
        "description": "High risk, needs immediate attention",
        "description_hindi": "उच्च जोखिम, तत्काल ध्यान आवश्यक",
        "action": "Go to Emergency Room NOW",
        "action_hindi": "अभी इमरजेंसी रूम जाएं",
        "action_marathi": "आत्ताच इमर्जन्सी रूममध्ये जा",
        "time_to_care": "Within 10 minutes",
        "max_wait_minutes": 10,
        "call_108": True,
        "icon": "⚠️",
        "pulse_animation": True
    },
    3: {
        "name": "urgent",
        "display_name": "URGENT",
        "display_name_hindi": "तत्काल",
        "display_name_marathi": "तातडीचे",
        "color": "#FACC15",  # Yellow
        "bg_color": "#FEF9C3",
        "description": "Needs prompt medical attention",
        "description_hindi": "शीघ्र चिकित्सा ध्यान आवश्यक",
        "action": "Seek care within 1-2 hours",
        "action_hindi": "1-2 घंटे में देखभाल लें",
        "action_marathi": "1-2 तासात काळजी घ्या",
        "time_to_care": "Within 1-2 hours",
        "max_wait_minutes": 120,
        "call_108": False,
        "icon": "⏰",
        "pulse_animation": False
    },
    4: {
        "name": "standard",
        "display_name": "STANDARD",
        "display_name_hindi": "सामान्य",
        "display_name_marathi": "सामान्य",
        "color": "#22C55E",  # Green
        "bg_color": "#DCFCE7",
        "description": "Can be seen within 24 hours",
        "description_hindi": "24 घंटे में देखा जा सकता है",
        "action": "Schedule appointment",
        "action_hindi": "अपॉइंटमेंट शेड्यूल करें",
        "action_marathi": "भेटीचे वेळापत्रक करा",
        "time_to_care": "Within 24 hours",
        "max_wait_minutes": 1440,
        "call_108": False,
        "icon": "✅",
        "pulse_animation": False
    },
    5: {
        "name": "self_care",
        "display_name": "SELF-CARE",
        "display_name_hindi": "स्वयं-देखभाल",
        "display_name_marathi": "स्वत:ची काळजी",
        "color": "#3B82F6",  # Blue
        "bg_color": "#DBEAFE",
        "description": "Home care appropriate",
        "description_hindi": "घर पर देखभाल उचित",
        "action": "Home care with monitoring",
        "action_hindi": "निगरानी के साथ घर पर देखभाल",
        "action_marathi": "देखरेखीसह घरी काळजी",
        "time_to_care": "When convenient",
        "max_wait_minutes": 10080,  # 7 days
        "call_108": False,
        "icon": "ℹ️",
        "pulse_animation": False
    }
}

# =============================================================================
# KEYWORD TRIAGE (deterministic red-flag screen)
# =============================================================================
# Phrases use the syntax of emergency_triage/text_matching.py:
#   whole words only, "word*" = prefix, "a|b" = alternatives,
#   "~" = up to three filler words, "re:" = raw regex for the whole phrase.
# Negated ("no chest pain") and past ("died of a stroke") mentions are ignored.
#
# This is a red-flag screen, not a diagnosis. When in doubt a phrase belongs
# in the more urgent list: a false alarm costs a phone call, a miss can cost
# a life. New phrases should be checked with evaluation/run_eval.py.

# LEVEL 1 - CRITICAL: immediate threat to life
CRITICAL_KEYWORDS: List[str] = [
    # Cardiac arrest / heart attack
    "cardiac arrest", "heart stopped", "heart has stopped", "no pulse", "no heartbeat",
    "cannot feel ~ pulse|heartbeat", "cannot find ~ pulse|heartbeat",
    "heart attack", "myocardial infarction", "crushing chest pain", "severe chest pain",

    # Stroke (heat stroke / sunstroke are listed separately below)
    r"re:(?<!heat )(?<!sun )strokes?(?!\s+of\s+(?:luck|genius))",
    "brain attack", "mini stroke", "transient ischemic attack", "transient ischaemic attack", "a tia",
    "face ~ droop*", "droop* ~ face", "face ~ crooked|lopsided|twisted", "crooked ~ face",
    "mouth ~ droop*|crooked", "uneven smile", "smile ~ uneven|crooked",
    "slurred speech", "speech ~ slurred", "slurring ~ words|speech",
    "cannot lift ~ arm|arms|hand|leg", "cannot raise ~ arm|arms|hand",
    "cannot move ~ arm|arms|leg|legs|hand|side", "cannot feel ~ arm|leg|face|side",
    "paralysis", "paralysed", "paralyzed", "sudden numbness", "sudden weakness",
    "sudden confusion", "suddenly confused", "worst headache", "thunderclap headache",

    # Breathing
    "not breathing", "stopped breathing",
    "cannot breathe", "cannot breath", "unable to breathe", "unable to breath",
    "not able to breathe|breath", "cannot get ~ air|breath",
    "can hardly breathe", "can barely breathe", "struggling to breathe", "fighting for breath",
    "gasping for air|breath", "choking", "suffocating", "drowning", "drowned",
    "turning blue", "blue lips", "bluish lips", "lips ~ blue|bluish|purple|grey|gray",
    "face ~ turning blue",

    # Severe bleeding / major trauma
    "severe bleeding", "heavy bleeding", "massive bleeding", "uncontrolled bleeding",
    "will not stop bleeding", "bleeding ~ will not stop", "bleeding ~ not stopping",
    "bleeding ~ does not stop", "massive blood loss", "lot of blood", "lots of blood",
    "soaked in blood", "spurting blood", "blood ~ spurting|gushing",
    "major accident", "severe trauma", "hit by ~ car|truck|bus|vehicle|train|bike|motorcycle|lorry|tempo",
    "run over", "fell from ~ height|building|roof|terrace|tree|balcony|floor",
    "fall from height", "stabbed", "stab wound", "gunshot", "been shot", "was shot", "bullet wound",
    "electrocuted", "electric shock", "severe burn*", "badly burn*",

    # Unconscious / unresponsive
    "unconscious", "unresponsive", "not responding", "not waking up", "will not wake up",
    "cannot wake ~ up", "collapsed", "head injury unconscious",
    "baby|infant|newborn|child ~ limp|floppy",

    # Seizure that does not stop
    "seizure|fit|fits|fitting ~ not stopping", "seizure|fit|fits|fitting ~ will not stop",
    "continuous fits", "status epilepticus",

    # Severe allergic reaction
    "anaphylaxis", "anaphylactic", "severe allergic reaction",
    "throat ~ closing", "tongue ~ swelling|swollen",

    # Poisoning / overdose / suicide attempt
    "overdose", "overdosed", r"re:(?<!food )poison(?:ed|ing|ous)?(?!\s+(?:ivy|oak))",
    r"re:(?:took|swallowed|ate|consumed|taken|drank|had)\s+(?:\S+\s+){0,3}?(?:[1-9]\d+|many|handful|bottle|strip|whole|entire|all)\s+(?:\S+\s+){0,3}?(?:pills|tablets|capsules|medicines?|medications?|goli|golis|गोलियां|गोलियाँ|गोळ्या)",
    "pesticide", "insecticide", "organophosphate", "rat poison", "rat kill*",
    "drank|swallowed|consumed|ate|drunk ~ bleach|acid|phenyl|kerosene|harpic|cleaner|pesticide",
    "snake bite", "snakebite", "snake ~ bit|bite|bitten", "bitten by ~ snake",
    "scorpion ~ sting|stung|bite|bit|bitten",
    "suicide attempt", "attempted suicide", "tried to kill ~ myself|himself|herself|themselves",
    "tried to end ~ life", "tried to hang", "slit|slashed|cut ~ wrist|wrists",

    # Heat stroke
    "heat stroke", "heatstroke", "sun stroke", "sunstroke",

    # Hindi
    "सांस नहीं ले पा*", "सांस नहीं आ रही", "सांस नहीं आ रहा", "सांस रुक*", "बेहोश", "होश नहीं",
    "दिल का दौरा", "हार्ट अटैक", "लकवा", "खून ~ नहीं रुक*", "बहुत खून", "गला बंद",
    "जहर", "आत्महत्या", "मुंह ~ टेढा|टेढी", "चेहरा ~ टेढा", "जुबान ~ लड़खड़ा*|लडखडा*",
    "बोल नहीं पा*", "हाथ ~ नहीं उठ*", "सांप ~ काट*", "बिच्छू ~ काट*|डंक*",

    # Hinglish (Hindi typed in English letters)
    "saans|sans|saas|swas ~ nahi|nahin ~ le|aa|aa*", "behosh", "hosh nahi", "dil ka daura",
    "lakwa|lakva", "zeher|zehar|jahar|jeher|zahar", "khoon ~ nahi|nahin ~ ruk*",
    "muh|munh|muhh|chehra ~ tedha|tedhi|terha|tedhaa", "aatmahatya|atmahatya",
    "saanp|saap|sanp ~ kaat*|kaata|kata",

    # Marathi
    "श्वास घेता येत नाही", "श्वास ~ घेता येत नाही", "श्वास घेऊ शकत नाही", "श्वास थांब*",
    "बेशुद्ध", "शुद्ध हरपल*", "हृदयविकाराचा झटका", "हार्ट अटॅक", "अर्धांगवायू",
    "रक्तस्त्राव ~ थांबत नाही", "रक्तस्राव ~ थांबत नाही", "विष", "विषबाधा",
    "तोंड ~ वाकड*", "चेहरा ~ वाकड*", "साप ~ चाव*", "विंचू ~ चाव*|डंख*",
]

# LEVEL 2 - EMERGENCY: high risk, go to emergency care now / call 108
EMERGENCY_KEYWORDS: List[str] = [
    # Chest pain of any kind
    "chest pain", "chest pains", "pain in ~ chest", "chest ~ hurt*|ache|aching|paining",
    "chest tightness", "tight chest", "chest ~ tight", "tightness in ~ chest",
    "chest pressure", "pressure in|on ~ chest", "heaviness in ~ chest", "chest ~ heavy|heaviness",
    "chest discomfort", "discomfort in ~ chest", "chest ~ squeez*|crush*", "squeez* ~ chest",
    "chest ~ burn*", "burn* ~ chest", "elephant ~ chest", "sitting on ~ chest",

    # Neurological
    "sudden severe headache", "severe headache ~ sudden*", "sudden* ~ severe headache",
    "vision loss", "loss of vision", "lost ~ vision|sight", "cannot see", "sudden* ~ blind*",
    "double vision", "one side ~ weak*|numb*", "weak*|numb* ~ one side",
    "half ~ body ~ weak*|numb*", "confusion sudden", "sudden* ~ confus*",
    "seizure", "seizures", "convulsion*", "fits", "having a fit", "epileptic attack",
    "is|was|started|keeps|kept ~ fitting",
    "fainted", "fainting", "passed out", "blacked out", "lost consciousness", "loss of consciousness",
    "head injury", "head trauma",

    # Breathing
    "difficulty breathing", "difficulty in breathing", "trouble breathing", "problem breathing",
    "hard to breathe", "hard to breath", "breathing ~ difficult*|hard|problem*",
    "breathless*", "short of breath", "shortness of breath", "breathing fast", "rapid breathing",
    "fast breathing", "wheezing", "asthma attack",

    # Bleeding
    "vomiting blood", "vomited blood", "blood in ~ vomit", "coughing ~ blood", "coughed ~ blood",
    "bleeding heavily", "blood in stool large amount",

    # Trauma
    "car accident", "road accident", "bike accident", "motorcycle accident", "scooter accident",
    "fell from", "fall from", "bone ~ sticking out", "bone ~ through ~ skin", "deformity",

    # Abdomen
    "severe abdominal pain", "severe stomach pain", "severe ~ abdominal|abdomen|stomach|belly ~ pain",
    "abdominal|stomach|belly ~ pain ~ unbearable|severe", "rigid abdomen", "abdominal swelling sudden",

    # Mental health crisis (also shows the Tele-MANAS helpline)
    "kill myself", "kill himself|herself|themselves", "want to die", "wants to die",
    "end my life", "end it all", "suicidal", "suicide", "self harm", "harming myself",
    "want*|going|thinking|thoughts ~ hurt*|harm* ~ myself", "cutting myself",

    # Children
    "child not responding", "baby not breathing well", "high fever in infant", "newborn emergency",
    "newborn ~ fever", "baby|infant|child|kid ~ breathing ~ fast|difficult*|trouble|hard",

    # Pregnancy
    "heavy bleeding pregnancy", "pregnan* ~ bleeding", "bleeding ~ pregnan*",
    "labor complications", "labour complications", "water broke", "waters broke",
    "baby ~ not moving", "pregnan* ~ fits|seizure|convulsion*", "pregnan* ~ severe headache",

    # Allergy / swelling
    "cannot swallow", "lips ~ swelling|swollen",

    # Blood sugar
    "low sugar", "sugar ~ low", "hypoglycemia", "hypoglycaemia", "sugar ~ very high",

    # Hindi
    "सीने में दर्द", "सीने में ~ दर्द", "छाती में ~ दर्द", "छाती ~ दर्द",
    "सांस लेने में ~ तकलीफ|दिक्कत|परेशानी|मुश्किल", "सांस ~ फूल*", "दम ~ फूल*",
    "मिर्गी", "दौरा पड़*", "दौरा पड*", "खून की उल्टी", "खून ~ उल्टी", "तेज बुखार बच्चे",
    "बच्चे को तेज बुखार", "मरना चाहता|चाहती|चाहते", "जान दे*",

    # Hinglish
    "seene|sine|seena|seenay|chhati|chati|chaati ~ dard|pain",
    "saans|sans|saas ~ lene ~ mein|me ~ dikkat|takleef|taklif|problem|pareshani",
    "saans|sans ~ phool*|fool*", "dum ~ phool*", "jhatke|jhatka", "mirgi",
    "khoon ki ulti", "marna chahta|chahti|chahte", "jaan de*",

    # Marathi
    "छातीत दुखणे", "छातीत ~ दुख*", "छाती ~ दुख*", "छातीत ~ वेदना|कळ",
    "श्वास घेण्यास त्रास", "श्वास ~ त्रास", "धाप ~ लाग*", "दम ~ लाग*",
    "आकडी", "फेफरे", "रक्ताची उलटी", "जीव द्यायचा",
]

# LEVEL 3 - URGENT: needs medical care within 1-2 hours
URGENT_KEYWORDS: List[str] = [
    # Pain
    "severe pain", "unbearable pain", "excruciating", "pain ~ 8|9|10 out of 10",
    "pain score 8", "pain score 9", "moderate chest discomfort",

    # Fever
    "high fever", "fever ~ 103|104|105|106", "fever ~ 39|40|41", "fever with rash", "fever ~ rash",
    "stiff neck", "neck ~ stiff",

    # Infection
    "infection spreading", "red streaks", "pus", "abscess", "wound ~ infected", "infected wound",
    "swollen lymph nodes",

    # Dehydration
    "severe dehydration", "dehydrated", "not urinating", "not peeing", "no urine", "very thirsty",
    "sunken eyes", "dry mouth extreme",

    # Mental health
    "panic attack", "hallucinat*", "psychotic", "seeing things", "hearing voices",

    # Injuries
    "possible fracture", "fracture", "fractured", "broken ~ bone|arm|leg|wrist|ankle|hand|finger",
    "cannot bear weight", "cannot walk", "joint swelling severe", "deep cut", "needs stitches",
    "hit ~ head", "head ~ hit", "accident", "dog bite", "dog bit*", "bitten by ~ dog|monkey|cat|animal",
    "animal bite",

    # Gut
    "severe vomiting", "vomiting ~ not stopping", "vomiting ~ will not stop", "cannot keep ~ down",
    "diarrhea with blood", "diarrhoea with blood", "blood in ~ stool|stools|urine",
    "bloody ~ stool|stools|diarrhea|diarrhoea|urine", "black ~ stool|stools", "severe diarrhea",
    "severe diarrhoea",

    # Eyes
    "eye injury", "chemical in ~ eye|eyes", "sudden vision change", "blurred vision", "blurry vision",

    # Heart rhythm / weakness / dizziness
    "palpitations", "heart ~ pounding|racing", "arm ~ numb*|weak*", "numb* ~ arm",
    "is|seems|looks|feeling|feels|became|getting|very|gets ~ confused", "disoriented",
    "out of breath", "allergic reaction", "pregnan* ~ pain", "face swelling",
    "face ~ swollen|swelling", "throat ~ swelling|swollen",

    # Hindi
    "तेज बुखार", "बहुत तेज बुखार", "उल्टी ~ नहीं रुक*", "उल्टी ~ बंद नहीं", "गंभीर दर्द",
    "बहुत ~ तेज दर्द", "असहनीय दर्द", "दस्त में खून", "पेशाब नहीं", "कुत्ते ने काट*",

    # Hinglish
    "tez bukhar|bukhaar", "ulti ~ nahi|nahin ~ ruk*", "kutte ne kaat*",

    # Marathi
    "तीव्र ताप", "खूप ताप", "जास्त ताप", "उलट्या ~ थांबत नाही*", "कुत्रा ~ चाव*",
]

# LEVEL 5 - SELF-CARE: only offered for clearly minor complaints
SELF_CARE_CUES: List[str] = [
    "mild", "slight", "slightly", "minor", "small cut", "paper cut", "scratch", "runny nose",
    "blocked nose", "stuffy nose", "sneez*", "common cold", "head cold", "have a cold",
    "caught a cold", "itch*", "dry skin",
    "pimple*", "acne", "hiccup*", "bruise*", "dandruff", "chapped lips",
    "हल्का", "हल्की", "जुकाम", "सर्दी", "halka|halki", "zukam|jukam", "sardi",
    "सौम्य", "थोडी", "थोडा",
]

# Words that rule out "self-care" even when a minor cue is present.
SELF_CARE_BLOCKERS: List[str] = [
    "severe", "worse*", "worsening", "blood", "bleed*", "fever", "high", "weeks", "months",
    "pregnan*", "infant", "newborn", "baby", "unbearable", "sudden*", "swelling", "swollen",
    "vomit*", "faint*", "dizzy", "breath*", "chest",
    "बुखार", "ताप", "bukhar", "खून", "khoon",
    # Long-term conditions: a "mild" symptom still deserves a doctor's look
    "hypertension", "high blood pressure", "high bp", "bp patient", "diabetes", "diabetic",
    "sugar patient", "heart", "kidney", "cancer", "chemo*", "transplant", "immun*", "asthma",
    "copd", "steroid*", "elderly", "old age",
]

# =============================================================================
# CARDIAC RED-FLAG SCREEN
# =============================================================================
# Loosely modelled on the history / age / risk-factor parts of the HEART score.
# It is NOT a HEART score: a real one needs an ECG and a troponin blood test.
# Age, risk factors and severity only count when a chest symptom (or at least
# two classic associated symptoms) is present, so "70 years old with a severe
# toothache" no longer reads as a heart attack.

HEART_SCORE_CONFIG = {
    "highly_suspicious_history": [
        "crushing", "squeez*", "chest ~ pressure", "pressure in|on ~ chest",
        "chest ~ tight*", "tightness in ~ chest", "heaviness in ~ chest", "chest ~ heavy",
        "radiat*|spread*|going|goes|moving ~ to ~ arm|arms|jaw|back|shoulder|neck",
        "elephant ~ chest", "sitting on ~ chest", "worse with exertion",
        "worse on ~ walking|exertion|climbing", "woke ~ up ~ chest",
    ],
    "moderately_suspicious_history": [
        "chest pain", "chest pains", "pain in ~ chest", "chest ~ hurt*|ache|aching|paining",
        "chest discomfort", "discomfort in ~ chest", "chest ~ burn*", "burn* ~ chest",
        "सीने में ~ दर्द", "छाती ~ दर्द", "seene|sine|seena|chhati|chati|chaati ~ dard|pain",
        "छातीत ~ दुख*", "छाती ~ दुख*",
    ],
    "risk_factors": [
        "diabetes", "diabetic", "sugar patient", "hypertension", "high blood pressure", "high bp",
        "bp patient", "high cholesterol", "cholesterol", "smoking", "smoker", "smoke*",
        "family history of ~ heart", "previous heart attack", "heart attack", "heart disease",
        "coronary artery disease", "stent", "bypass surgery", "angioplasty", "obese", "obesity",
        "मधुमेह", "डायबिटीज", "शुगर", "बीपी",
    ],
    "severity_indicators": [
        "severe", "worst", "unbearable", "excruciating", "10 out of 10", "really bad",
        "very bad", "terrible", "intense", "can not tolerate", "cannot tolerate",
        "बहुत तेज", "बहुत ज्यादा", "असहनीय", "bahut tez", "bahut zyada|jyada", "खूप",
    ],
    "associated_symptoms": {
        "sweating": ["sweat*", "पसीना", "paseena|pasina", "घाम"],
        "nausea": ["nause*", "vomit*", "उल्टी", "ulti", "मळमळ", "उलटी"],
        "arm": ["arm|arms|shoulder ~ pain|ache|aching|numb*|heavy|tingl*|hurt*", "left arm",
                "radiat*|spread*|going|goes|moving ~ arm|arms|shoulder",
                "pain ~ arm|arms|shoulder", "numb* ~ arm|arms", "हाथ ~ दर्द", "हात ~ दुख*"],
        "jaw": ["jaw", "जबड*"],
        "breathless": ["breathless*", "short of breath", "shortness of breath",
                       "difficulty breathing", "trouble breathing", "hard to breathe",
                       "सांस ~ फूल*", "सांस लेने में ~ तकलीफ|दिक्कत"],
    },
    "age_thresholds": {
        "high_risk": 65,
        "moderate_risk": 45,
        "low_risk": 0
    }
}

# =============================================================================
# STROKE RED-FLAG SCREEN (BE-FAST signs)
# =============================================================================

BEFAST_KEYWORDS = {
    "balance": [
        "balance problem", "loss of balance", "lost ~ balance", "unsteady", "dizzy",
        "dizziness", "vertigo", "falling down", "keep* falling", "coordination problem",
        "cannot walk straight", "stumbling", "चक्कर", "chakkar|chakar",
    ],
    "eyes": [
        "vision problem", "blurry vision", "blurred vision", "double vision", "vision loss",
        "loss of vision", "lost ~ vision|sight", "cannot see", "blind spot", "visual disturbance",
        "sudden* ~ blind*",
    ],
    "face": [
        "face ~ droop*", "droop* ~ face", "face ~ crooked|lopsided|twisted", "crooked ~ face",
        "mouth ~ droop*|crooked", "uneven smile", "smile ~ uneven|crooked", "one side of ~ face",
        "face ~ numb*", "facial ~ weakness|numbness|droop*", "मुंह ~ टेढा|टेढी", "चेहरा ~ टेढा",
        "muh|munh|muhh|chehra ~ tedha|tedhi|terha|tedhaa", "तोंड ~ वाकड*", "चेहरा ~ वाकड*",
    ],
    "arm": [
        "arm ~ weak*|numb*", "weak* ~ arm|arms", "numb* ~ arm|arms", "cannot lift ~ arm|arms|hand",
        "cannot raise ~ arm|arms|hand", "cannot move ~ arm|arms|hand|leg|side",
        "one side ~ weak*|numb*", "weak*|numb* ~ one side", "half ~ body ~ weak*|numb*",
        "cannot grip", "dropping things", "हाथ ~ नहीं उठ*", "हाथ ~ कमजोर|सुन्न",
        "haath|hath ~ kamzor|kamjor|sunn", "haath|hath ~ nahi uth*",
    ],
    "speech": [
        "slurred speech", "speech ~ slurred", "slurring", "cannot speak", "cannot talk",
        "unable to speak", "unable to talk", "trouble speaking", "difficulty speaking",
        "speech difficulty", "garbled", "words ~ jumbled|mixed", "not making sense",
        "confused speech", "aphasia", "word finding difficulty", "जुबान ~ लड़खड़ा*|लडखडा*",
        "बोल नहीं पा*", "bol nahi pa*", "zubaan|jubaan|juban ~ ladkhada*",
    ],
    "time_indicators": [
        "sudden", "suddenly", "just started", "started suddenly", "happened suddenly",
        "came on fast", "within the hour", "just now", "minutes ago", "an hour ago",
        "अचानक", "achanak",
    ],
    "explicit": [
        r"re:(?<!heat )(?<!sun )strokes?(?!\s+of\s+(?:luck|genius))", "brain attack", "mini stroke",
        "transient ischemic attack", "transient ischaemic attack", "a tia", "paralysis",
        "paralysed", "paralyzed", "लकवा", "lakwa|lakva", "अर्धांगवायू",
    ],
}

# =============================================================================
# TRAUMA RED-FLAG SCREEN
# =============================================================================

TRAUMA_KEYWORDS = {
    "mechanism_severe": [
        "car accident", "road accident", "motorcycle accident", "bike accident", "high speed",
        "fall from height", "fell from", "pedestrian hit", "hit by ~ car|truck|bus|vehicle|bike",
        "run over", "ejected from vehicle", "major trauma", "crushed", "stabbed", "gunshot",
    ],
    "bleeding_severe": [
        "severe bleeding", "heavy bleeding", "massive bleeding", "will not stop bleeding",
        "bleeding ~ will not stop", "bleeding ~ not stopping", "massive blood loss",
        "lot of blood", "lots of blood", "soaked in blood", "spurting blood",
    ],
    "bleeding": [
        "bleeding", "bleed*", "blood loss", "losing blood", "hemorrhage", "haemorrhage",
        "खून बह*", "रक्तस्त्राव", "khoon beh*",
    ],
    "consciousness": [
        "unconscious", "knocked out", "blacked out", "lost consciousness", "passed out",
        "confused after", "does not remember", "amnesia", "बेहोश", "behosh", "बेशुद्ध",
    ],
    "injuries": [
        "broken bone", "fracture*", "deformity", "bone ~ sticking out", "open wound",
        "deep wound", "multiple injuries", "spinal injury", "neck injury", "back injury",
        "head injury", "chot", "चोट", "दुखापत",
    ],
}

ALLERGY_TRIGGERS: List[str] = [
    "allerg*", "bee sting", "wasp sting", "stung", "peanut*", "after eating", "after ~ injection",
    "after ~ medicine|tablet|antibiotic", "hives", "एलर्जी", "allergy",
]

RESPIRATORY_KEYWORDS: List[str] = [
    "cannot breathe", "cannot breath", "unable to breathe", "not breathing",
    "difficulty breathing", "difficulty in breathing", "trouble breathing", "hard to breathe",
    "short of breath", "shortness of breath", "breathless*", "gasping", "wheezing", "choking",
    "blue lips", "lips ~ blue|bluish", "suffocating", "asthma attack", "copd exacerbation",
    "oxygen low", "low oxygen", "सांस लेने में ~ तकलीफ|दिक्कत|परेशानी|मुश्किल", "सांस ~ फूल*",
    "सांस नहीं ले पा*", "saans|sans|saas ~ lene ~ mein|me ~ dikkat|takleef|taklif|problem|pareshani",
    "saans|sans ~ phool*|fool*", "saans|sans|saas|swas ~ nahi|nahin ~ le|aa|aa*",
    "श्वास घेता येत नाही", "श्वास ~ त्रास", "धाप ~ लाग*",
]

# =============================================================================
# VITAL SIGNS THRESHOLDS (adult)
# =============================================================================
# Three tiers, checked from most to least severe:
#   critical  -> triage level 1
#   high      -> triage level 2 (call 108 / emergency department now)
#   concerning-> triage level 3 (medical care within 1-2 hours)
# A value outside a "low"/"high" bound triggers the tier.

VITAL_SIGNS_CRITICAL = {
    "heart_rate_low": 40,
    "heart_rate_high": 150,
    "systolic_bp_low": 80,
    "systolic_bp_high": 220,
    "diastolic_bp_high": 130,
    "oxygen_saturation_low": 88,
    "temperature_high": 41.0,  # Celsius
    "temperature_low": 35.0,
    "respiratory_rate_low": 8,
    "respiratory_rate_high": 35
}

VITAL_SIGNS_HIGH = {
    "heart_rate_low": 50,
    "heart_rate_high": 130,
    "systolic_bp_low": 90,
    "systolic_bp_high": 180,
    "diastolic_bp_high": 120,
    "oxygen_saturation_low": 92,
    "temperature_high": 40.0,
    "temperature_low": 35.5,
    "respiratory_rate_low": 10,
    "respiratory_rate_high": 25
}

VITAL_SIGNS_CONCERNING = {
    "heart_rate_low": 50,
    "heart_rate_high": 110,
    "systolic_bp_low": 100,
    "systolic_bp_high": 160,
    "diastolic_bp_high": 100,
    "oxygen_saturation_low": 95,
    "temperature_high": 39.0,
    "temperature_low": 36.0,
    "respiratory_rate_low": 12,
    "respiratory_rate_high": 21
}

# =============================================================================
# EMERGENCY NUMBERS (India)
# =============================================================================

EMERGENCY_NUMBERS = {
    "ambulance": "108",
    "emergency": "112",
    "police": "100",
    "fire": "101",
    "women_helpline": "1091",
    "child_helpline": "1098",
    "mental_health": "14416"  # Tele-MANAS, national 24x7 mental health helpline
}

# =============================================================================
# SPECIALIST MAPPING FOR EMERGENCIES
# =============================================================================

EMERGENCY_SPECIALIST_MAPPING = {
    "cardiac": ["Cardiologist", "Emergency Medicine", "Interventional Cardiologist"],
    "stroke": ["Neurologist", "Emergency Medicine", "Stroke Specialist"],
    "trauma": ["Trauma Surgeon", "Emergency Medicine", "Orthopedic Surgeon"],
    "respiratory": ["Pulmonologist", "Emergency Medicine", "Critical Care"],
    "pediatric": ["Pediatrician", "Pediatric Emergency Medicine"],
    "obstetric": ["Obstetrician", "Gynecologist", "Emergency Medicine"],
    "psychiatric": ["Psychiatrist", "Emergency Psychiatry"],
    "poisoning": ["Emergency Medicine", "Toxicology"],
    "allergic": ["Emergency Medicine", "Allergist"],
    "general": ["Emergency Medicine", "General Physician"]
}

# =============================================================================
# HOSPITAL CAPABILITY REQUIREMENTS BY EMERGENCY TYPE
# =============================================================================

HOSPITAL_REQUIREMENTS = {
    "cardiac": ["emergency_room", "cardiac_care", "icu", "24x7"],
    "stroke": ["emergency_room", "stroke_unit", "icu", "24x7"],
    "trauma": ["emergency_room", "trauma_center", "surgery", "icu", "24x7"],
    "respiratory": ["emergency_room", "icu", "24x7"],
    "general": ["emergency_room", "24x7"]
}
