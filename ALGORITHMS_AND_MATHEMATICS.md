# 🧮 Algorithms & Mathematics Used in HealStation AI

> **Purpose**: This document explains the custom algorithms and mathematical formulas implemented in our emergency triage system. All code references are actual implementations in our codebase.

---

## 📁 File Structure

| File | Purpose |
|------|---------|
| `emergency_triage/triage_service.py` | Medical scoring algorithms (HEART, BE-FAST, Trauma) |
| `emergency_triage/emergency_classifier.py` | Master classification & triage level determination |
| `emergency_triage/hospital_routing_service.py` | Distance calculation & hospital scoring |
| `emergency_triage/constants.py` | Thresholds, keywords, and configuration |

---

## 1️⃣ HEART Score (Cardiac Risk Assessment)

**File**: `emergency_triage/triage_service.py` (Lines 119-257)

### What is HEART Score?
HEART Score is a clinically validated tool used in emergency rooms to assess chest pain patients. We adapted it for pre-hospital use.

### Original Clinical HEART Score:
| Component | Meaning | Points |
|-----------|---------|--------|
| **H** - History | Symptom characteristics | 0-2 |
| **E** - ECG | Electrocardiogram results | 0-2 |
| **A** - Age | Patient age | 0-2 |
| **R** - Risk Factors | Diabetes, smoking, etc. | 0-2 |
| **T** - Troponin | Blood test marker | 0-2 |

**Total: 0-10 points**

### Our Adaptation (No ECG/Troponin Available):

```
HEART_Score = History_Score + Age_Score + Risk_Score + Severity_Score + Classic_Presentation_Bonus

Where:
  History_Score (0-2):
    = 2 if "crushing" OR "radiating to arm" OR "radiating to jaw" OR "with sweating"
    = 1 if "chest pain" OR "chest discomfort" OR "heaviness"
    = 0 otherwise

  Age_Score (0-2):
    = 2 if age ≥ 65
    = 1 if age ≥ 45
    = 0 if age < 45
    = 1 if age unknown (conservative)

  Risk_Score (0-2):
    = 2 if ≥3 risk factors mentioned
    = 1 if 1-2 risk factors
    = 0 if no risk factors

  Severity_Score (0-2):
    = 2 if "severe" OR "unbearable" OR "worst pain"
    = 1 if "moderate" OR "increasing"
    = 0 otherwise

  Classic_Presentation_Bonus (+2):
    = +2 if ≥2 of: sweating, nausea, arm pain, jaw pain, shortness of breath
    = 0 otherwise

Final Score = min(calculated_score, 10)
```

### Risk Classification:
| Score | Risk Level | Action |
|-------|------------|--------|
| 7-10 | HIGH | 🚨 CALL 108 IMMEDIATELY |
| 4-6 | MODERATE | ⚠️ Seek ER within 1 hour |
| 0-3 | LOW | Consider medical evaluation |

### Code Location:
```python
# File: emergency_triage/triage_service.py
def calculate_heart_score(self, symptoms, age, medical_history) -> HeartScore:
```

---

## 2️⃣ BE-FAST Score (Stroke Detection)

**File**: `emergency_triage/triage_service.py` (Lines 259-364)

### What is BE-FAST?
BE-FAST is the modern expansion of the classic FAST stroke detection mnemonic, adding Balance and Eyes.

### Formula:
```
BE_FAST_Score = B + E + F + A + S + T

Where each component = 1 if detected, 0 otherwise:

  B (Balance):
    = 1 if "loss of balance" OR "dizzy" OR "unsteady" OR "vertigo"

  E (Eyes):
    = 1 if "vision problem" OR "double vision" OR "can't see" OR "blind spot"

  F (Face):
    = 1 if "face droop" OR "facial weakness" OR "smile uneven" OR "face numb"

  A (Arm):
    = 1 if "arm weakness" OR "can't lift arm" OR "one side weak" OR "numbness one side"

  S (Speech):
    = 1 if "slurred speech" OR "can't speak" OR "garbled words" OR "aphasia"

  T (Time/Sudden Onset):
    = 1 if "just started" OR "suddenly" OR "came on fast" OR "within the hour"

Total Score: 0-6
```

### Stroke Likelihood Algorithm:
```python
is_stroke_likely = (
    (F + A + S >= 2)  # Classic FAS symptoms
    OR
    (F + A + S >= 1 AND (B OR E))  # One FAS + Balance/Eye
    OR
    ("stroke" in symptoms OR "TIA" in symptoms)  # Direct mention
)
```

### Risk Classification:
| Condition | Risk Level | Action |
|-----------|------------|--------|
| is_stroke_likely = True | CRITICAL | 🚨 CALL 108! Time is brain tissue! |
| Score ≥ 3 | HIGH | ⚠️ Seek immediate evaluation |
| Score = 2 | MODERATE | Medical evaluation recommended |
| Score ≤ 1 | LOW | Monitor symptoms |

### Golden Hour Warning:
If stroke is likely, display: "Treatment most effective within 4.5 hours of symptom onset. Act NOW!"

---

## 3️⃣ Trauma Score

**File**: `emergency_triage/triage_service.py` (Lines 366-449)

### Formula:
```
Trauma_Score = Mechanism_Score + Bleeding_Score + Consciousness_Score + Injury_Score

Where:
  Mechanism_Score (0-3):
    = 3 if "car accident" OR "fall from height" OR "high speed" OR "crushed"
    = 0 otherwise

  Bleeding_Score (0-3):
    = 3 if "severe bleeding" OR "won't stop bleeding" OR "massive blood"
    = 1 if any bleeding mentioned
    = 0 otherwise

  Consciousness_Score (0-2):
    = 2 if "unconscious" OR "knocked out" OR "blacked out" OR "confused"
    = 0 otherwise

  Injury_Score (0-2):
    = 2 if ≥2 injuries mentioned (broken bone, fracture, wound, etc.)
    = 1 if 1 injury mentioned
    = 0 otherwise

Final Score = min(calculated_score, 10)
```

### Risk Classification:
| Score | Risk Level | Action |
|-------|------------|--------|
| 7-10 | CRITICAL | 🚨 Do NOT move patient. Call 108! |
| 4-6 | HIGH | ⚠️ Seek emergency care immediately |
| 2-3 | MODERATE | Medical evaluation recommended |
| 0-1 | LOW | Monitor, seek care if worsening |

---

## 4️⃣ Overall Score Calculation

**File**: `emergency_triage/triage_service.py` (Lines 52-117)

### Normalization Formula:
```
Normalized_Heart = (HEART_Score / 10) × 10
Normalized_BeFast = (BEFAST_Score / 6) × 10
Normalized_Trauma = (Trauma_Score / 10) × 10

Overall_Score = max(Normalized_Heart, Normalized_BeFast, Normalized_Trauma)
```

### Vital Signs Boost:
```
if vitals_concern == "critical":
    Overall_Score = max(Overall_Score, 9)
elif vitals_concern == "concerning":
    Overall_Score = max(Overall_Score, 6)
```

---

## 5️⃣ Five-Level Triage Classification

**File**: `emergency_triage/constants.py` (Lines 12-100)

Based on Emergency Severity Index (ESI) model:

| Level | Name | Overall Score | Max Wait | Action |
|-------|------|---------------|----------|--------|
| 1 | CRITICAL | ≥8 | 0 min | CALL 108 IMMEDIATELY |
| 2 | EMERGENCY | 6-7 | 10 min | Go to ER NOW |
| 3 | URGENT | 4-5 | 2 hours | Urgent care needed |
| 4 | STANDARD | 2-3 | 24 hours | Schedule appointment |
| 5 | SELF-CARE | 0-1 | 7 days | Home care appropriate |

### Conservative Rule:
```python
# File: emergency_triage/emergency_classifier.py (Line 62)
final_level = min(keyword_level, score_level)
# Always use more severe level (lower number) - better to over-triage than under-triage
```

---

## 6️⃣ Haversine Formula (Distance Calculation)

**File**: `emergency_triage/hospital_routing_service.py` (Lines 552-570)

### Purpose:
Calculate straight-line distance between user and hospital coordinates.

### Formula:
```
a = sin²(Δlat/2) + cos(lat₁) × cos(lat₂) × sin²(Δlon/2)
c = 2 × atan2(√a, √(1-a))
distance = R × c

Where:
  R = 6371 km (Earth's radius)
  lat₁, lon₁ = User coordinates (radians)
  lat₂, lon₂ = Hospital coordinates (radians)
  Δlat = lat₂ - lat₁
  Δlon = lon₂ - lon₁
```

### Python Implementation:
```python
def _haversine(self, lat1, lon1, lat2, lon2) -> float:
    R = 6371  # km
    lat1_rad, lat2_rad = math.radians(lat1), math.radians(lat2)
    delta_lat = math.radians(lat2 - lat1)
    delta_lon = math.radians(lon2 - lon1)
    
    a = (math.sin(delta_lat/2)**2 +
         math.cos(lat1_rad) * math.cos(lat2_rad) * 
         math.sin(delta_lon/2)**2)
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1-a))
    return R * c
```

### Travel Time Estimation:
```
estimated_minutes = distance_km × 2  (assumes ~30 km/h city traffic)
```

---

## 7️⃣ Hospital Match Scoring Algorithm

**File**: `emergency_triage/hospital_routing_service.py` (Lines 487-548)

### Formula:
```
Match_Score = Capability_Score + Distance_Score + Verification_Bonus + Govt_Bonus

Capability_Score:
  +30 if has_emergency_room AND needed
  +20 if has_icu AND needed
  +25 if has_cardiac_care AND needed
  +25 if has_stroke_unit AND needed
  +25 if has_trauma_center AND needed
  +15 if is_24x7 AND needed

Distance_Score:
  +30 if distance ≤ 2 km
  +20 if distance ≤ 5 km
  +10 if distance ≤ 10 km
  +0  if distance > 10 km

Verification_Bonus:
  +10 if hospital data is verified

Govt_Bonus:
  +10 if government hospital (often free emergency care)
```

### Sorting:
```
hospitals.sort(key=(-match_score, distance_km))
# Primary: Higher match score first
# Secondary: Shorter distance first
```

---

## 8️⃣ Vital Signs Thresholds

**File**: `emergency_triage/constants.py` (Lines 330-360)

### Critical Values (Immediate Danger):
| Vital Sign | Critical Low | Critical High |
|------------|--------------|---------------|
| Heart Rate | < 40 bpm | > 150 bpm |
| Systolic BP | < 80 mmHg | > 200 mmHg |
| Diastolic BP | - | > 120 mmHg |
| SpO2 | < 88% | - |
| Temperature | < 35°C | > 40.5°C |
| Respiratory Rate | < 8/min | > 30/min |

### Concerning Values (Needs Attention):
| Vital Sign | Concerning Low | Concerning High |
|------------|----------------|-----------------|
| Heart Rate | < 50 bpm | > 120 bpm |
| SpO2 | < 92% | - |
| Temperature | - | > 39°C |

---

## 9️⃣ Confidence Score Calculation

**File**: `emergency_triage/triage_service.py` (Lines 240-248)

### Formula:
```
confidence = 0.6  # Base confidence

if age_provided:
    confidence += 0.1
if medical_history_provided:
    confidence += 0.1
if symptoms_detected ≥ 3:
    confidence += 0.1

final_confidence = min(confidence, 0.95)  # Cap at 95%
```

---

## 📊 Summary: What's Custom vs API

| Component | Custom Algorithm | API Used |
|-----------|------------------|----------|
| HEART Score | ✅ 100% custom | ❌ None |
| BE-FAST Score | ✅ 100% custom | ❌ None |
| Trauma Score | ✅ 100% custom | ❌ None |
| 5-Level Triage | ✅ 100% custom | ❌ None |
| Vital Signs Assessment | ✅ 100% custom | ❌ None |
| Haversine Distance | ✅ 100% custom | ❌ None |
| Hospital Match Scoring | ✅ 100% custom | ❌ None |
| Speech-to-Text | ❌ | ✅ Whisper |
| AI Text Analysis | ❌ | ✅ Groq LLM |
| Hospital Data | ❌ | ✅ Overpass API |

---

## 🎯 Key Takeaway for Judges

> "Our medical scoring algorithms (HEART, BE-FAST, Trauma, Vital Signs, Triage Classification, Hospital Matching) are **100% custom implementations** based on validated clinical scoring systems. The APIs handle infrastructure (speech recognition, text generation, map data), but the **medical logic is entirely our own code**."

---

*Document generated for HealStation AI Hackathon Submission*
*Last updated: December 25, 2025*
