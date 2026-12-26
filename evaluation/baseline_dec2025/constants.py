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
# EMERGENCY KEYWORDS (Keyword-based detection - works even if AI fails)
# =============================================================================

# LEVEL 1 - CRITICAL: Immediate life-threatening
CRITICAL_KEYWORDS: List[str] = [
    # Cardiac arrest / Heart attack
    "cardiac arrest", "heart stopped", "not breathing", "no pulse",
    "heart attack", "severe chest pain", "crushing chest pain",
    
    # Stroke
    "stroke", "face drooping", "face droop", "can't move arm",
    "slurred speech", "sudden confusion", "worst headache of my life",
    
    # Respiratory failure
    "can't breathe", "cannot breathe", "stopped breathing",
    "choking", "drowning", "suffocating", "turning blue", "blue lips",
    
    # Severe bleeding / Trauma
    "severe bleeding", "won't stop bleeding", "massive blood loss",
    "major accident", "severe trauma", "head injury unconscious",
    
    # Unconsciousness
    "unconscious", "not responding", "won't wake up", "collapsed",
    "passed out", "fainted and not waking",
    
    # Allergic reaction
    "anaphylaxis", "throat closing", "severe allergic reaction",
    "can't swallow", "face swelling",
    
    # Poisoning / Overdose
    "overdose", "poison", "poisoning", "suicide attempt",
    
    # Hindi keywords
    "सांस नहीं ले पा रहा", "बेहोश", "दिल का दौरा", "खून नहीं रुक रहा",
    "गला बंद हो रहा", "सांस रुक गई",
    
    # Marathi keywords
    "श्वास घेता येत नाही", "बेशुद्ध", "हृदयविकाराचा झटका"
]

# LEVEL 2 - EMERGENCY: High risk, needs immediate attention
EMERGENCY_KEYWORDS: List[str] = [
    # Cardiac concerns (not yet critical)
    "chest pain", "chest tightness", "chest pressure",
    "heart racing", "palpitations severe", "arm pain with chest",
    "jaw pain with chest", "sweating with chest pain",
    
    # Neurological
    "sudden severe headache", "thunderclap headache",
    "vision loss sudden", "can't see", "double vision sudden",
    "weakness one side", "numbness one side", "confusion sudden",
    "seizure", "convulsion", "fitting",
    
    # Respiratory
    "difficulty breathing", "shortness of breath severe",
    "breathing fast", "gasping", "wheezing severe",
    "asthma attack severe",
    
    # Bleeding
    "bleeding heavily", "blood in stool large amount",
    "vomiting blood", "coughing blood",
    
    # Trauma
    "head injury", "car accident", "fall from height",
    "broken bone visible", "deformity after injury",
    
    # Abdominal
    "severe abdominal pain", "stomach pain unbearable",
    "rigid abdomen", "abdominal swelling sudden",
    
    # Pediatric
    "child not responding", "baby not breathing well",
    "high fever in infant", "newborn emergency",
    
    # Obstetric
    "heavy bleeding pregnancy", "labor complications",
    "water broke early", "baby not moving",
    
    # Hindi
    "सीने में दर्द", "सांस लेने में तकलीफ", "तेज बुखार बच्चे को",
    
    # Marathi
    "छातीत दुखणे", "श्वास घेण्यास त्रास"
]

# LEVEL 3 - URGENT: Needs prompt attention
URGENT_KEYWORDS: List[str] = [
    # Moderate pain
    "severe pain", "pain score 8", "pain score 9", "unbearable pain",
    "moderate chest discomfort", "chest discomfort",
    
    # Fever
    "high fever", "fever 103", "fever 104", "fever 39", "fever 40",
    "fever with rash", "fever with stiff neck",
    
    # Infection signs
    "infection spreading", "red streaks", "pus", "abscess",
    "wound infected", "swollen lymph nodes",
    
    # Dehydration
    "severe dehydration", "not urinating", "very thirsty",
    "sunken eyes", "dry mouth extreme",
    
    # Mental health
    "suicidal thoughts", "self harm", "panic attack severe",
    "psychotic symptoms", "hallucinations",
    
    # Injuries
    "possible fracture", "can't bear weight", "joint swelling severe",
    "deep cut", "needs stitches",
    
    # GI issues
    "severe vomiting", "can't keep water down",
    "diarrhea with blood", "severe diarrhea",
    
    # Eye
    "eye injury", "chemical in eye", "sudden vision change",
    
    # Hindi
    "तेज बुखार", "उल्टी नहीं रुक रही", "गंभीर दर्द",
    
    # Marathi
    "तीव्र ताप", "उलट्या थांबत नाहीत"
]

# =============================================================================
# HEART SCORE CONFIGURATION (Chest Pain Assessment)
# =============================================================================

HEART_SCORE_CONFIG = {
    "highly_suspicious_history": [
        "crushing", "squeezing", "pressure", "tightness",
        "radiating to arm", "radiating to jaw", "radiating to back",
        "with sweating", "with nausea", "with vomiting",
        "worse with exertion", "woke up from sleep"
    ],
    "moderately_suspicious_history": [
        "chest pain", "chest discomfort", "burning chest",
        "heaviness in chest", "dull ache"
    ],
    "low_suspicious_history": [
        "sharp pain", "stabbing", "pinpoint pain",
        "worse with breathing", "worse with movement",
        "reproduced by pressing"
    ],
    "risk_factors": [
        "diabetes", "diabetic", "hypertension", "high blood pressure",
        "high cholesterol", "smoking", "smoker", "family history of heart",
        "previous heart attack", "coronary artery disease", "obesity"
    ],
    "severity_indicators": [
        "severe", "worst", "unbearable", "10 out of 10",
        "can't tolerate", "excruciating"
    ],
    "age_thresholds": {
        "high_risk": 65,
        "moderate_risk": 45,
        "low_risk": 0
    }
}

# =============================================================================
# BE-FAST KEYWORDS (Stroke Assessment)
# =============================================================================

BEFAST_KEYWORDS = {
    "balance": [
        "balance problem", "loss of balance", "unsteady", "dizzy",
        "dizziness sudden", "vertigo sudden", "falling", "coordination problem",
        "can't walk straight", "stumbling"
    ],
    "eyes": [
        "vision problem", "blurry vision sudden", "double vision",
        "vision loss", "can't see", "blind spot", "visual disturbance"
    ],
    "face": [
        "face droop", "face drooping", "facial weakness", "smile uneven",
        "one side of face", "face numb", "facial numbness"
    ],
    "arm": [
        "arm weakness", "arm numb", "can't lift arm", "arm tingling",
        "arm weak", "one arm weak", "one side weak", "weakness one side",
        "can't grip", "dropping things"
    ],
    "speech": [
        "slurred speech", "can't speak", "speech difficulty",
        "confused speech", "garbled words", "trouble speaking",
        "word finding difficulty", "aphasia"
    ],
    "time_indicators": [
        "just started", "started suddenly", "happened suddenly",
        "came on fast", "within the hour", "just now"
    ]
}

# =============================================================================
# TRAUMA KEYWORDS
# =============================================================================

TRAUMA_KEYWORDS = {
    "mechanism_severe": [
        "car accident", "motorcycle accident", "high speed",
        "fall from height", "fell from", "pedestrian hit",
        "ejected from vehicle", "major trauma", "crushed"
    ],
    "bleeding": [
        "bleeding", "blood", "won't stop bleeding", "hemorrhage",
        "blood loss", "bleeding heavily", "soaked in blood"
    ],
    "consciousness": [
        "unconscious", "knocked out", "blacked out", "lost consciousness",
        "confused after", "doesn't remember", "amnesia"
    ],
    "injuries": [
        "broken bone", "fracture", "deformity", "bone sticking out",
        "open wound", "deep wound", "multiple injuries",
        "spinal injury", "neck injury", "back injury"
    ]
}

# =============================================================================
# VITAL SIGNS THRESHOLDS
# =============================================================================

VITAL_SIGNS_CRITICAL = {
    "heart_rate_low": 40,
    "heart_rate_high": 150,
    "systolic_bp_low": 80,
    "systolic_bp_high": 200,
    "diastolic_bp_high": 120,
    "oxygen_saturation_low": 88,
    "temperature_high": 40.5,  # Celsius
    "temperature_low": 35.0,
    "respiratory_rate_low": 8,
    "respiratory_rate_high": 30
}

VITAL_SIGNS_CONCERNING = {
    "heart_rate_low": 50,
    "heart_rate_high": 120,
    "systolic_bp_low": 90,
    "systolic_bp_high": 160,
    "diastolic_bp_high": 100,
    "oxygen_saturation_low": 92,
    "temperature_high": 39.0,
    "respiratory_rate_high": 24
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
    "mental_health": "9152987821"  # iCall (TISS) psychosocial helpline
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
