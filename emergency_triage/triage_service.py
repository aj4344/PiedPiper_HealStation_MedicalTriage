"""
Triage Service
==============
Deterministic red-flag screening for emergency triage.

Three screens look for warning signs in the patient's own words:

* a cardiac screen (loosely based on the history, age and risk-factor parts
  of the HEART score; a real HEART score needs an ECG and a troponin test),
* a stroke screen built on the BE-FAST signs,
* a trauma screen.

Vital signs, when given, are checked against adult thresholds.

None of this is a diagnosis or a validated clinical score. It is a
conservative screen meant to send people with warning signs to care quickly.
Text matching lives in text_matching.py: whole words only, with negated
("no chest pain") and past ("father died of a stroke") mentions ignored.
"""

from typing import List, Optional, Tuple

from .models import (
    HeartScore, BeFastScore, TraumaScore, EmergencyScores, VitalSigns
)
from .constants import (
    HEART_SCORE_CONFIG, BEFAST_KEYWORDS, TRAUMA_KEYWORDS, RESPIRATORY_KEYWORDS,
    ALLERGY_TRIGGERS, VITAL_SIGNS_CRITICAL, VITAL_SIGNS_HIGH, VITAL_SIGNS_CONCERNING,
    CRITICAL_KEYWORDS, EMERGENCY_KEYWORDS, URGENT_KEYWORDS,
    SELF_CARE_CUES, SELF_CARE_BLOCKERS,
)
from .text_matching import (
    normalize, active_phrases, active_snippets, mentioned_phrases, has_active, find_mentions,
)


FEVER_PHRASES = [
    "fever", "feverish", "high temperature", "temperature", "बुखार", "bukhar|bukhaar", "ताप", "ज्वर",
]
STIFF_NECK_PHRASES = ["stiff neck", "neck ~ stiff", "cannot bend ~ neck", "गर्दन ~ अकड़*|अकड*", "मान ~ ताठ*"]
ALTERED_MIND_PHRASES = [
    "confus*", "disoriented", "drowsy", "very sleepy", "hard to wake", "not making sense", "delirious",
    "बेहोशी", "होश में नहीं",
]
AIRWAY_SWELLING_PHRASES = [
    "throat ~ swelling|swollen|tight|closing", "tongue ~ swelling|swollen", "lips ~ swelling|swollen",
    "face ~ swelling|swollen", "swollen ~ face|lips|tongue|throat", "cannot swallow",
]
CHILD_PHRASES = ["baby", "infant", "newborn", "toddler", "my child", "my son", "my daughter", "बच्चा", "बच्चे", "बाळ"]
SUICIDE_PHRASES = [
    "kill myself", "kill himself|herself|themselves", "want to die", "wants to die", "end my life",
    "end it all", "suicidal", "suicide", "self harm", "harming myself", "cutting myself",
    "want*|going|thinking|thoughts ~ hurt*|harm* ~ myself", "tried to kill", "tried to end ~ life",
    "tried to hang", "आत्महत्या", "aatmahatya|atmahatya", "मरना चाहता|चाहती|चाहते", "जान दे*",
    "marna chahta|chahti|chahte", "jaan de*", "जीव द्यायचा",
]
POISONING_PHRASES = [
    "overdose", "overdosed",
    r"re:(?:took|swallowed|ate|consumed|taken|drank|had)\s+(?:\S+\s+){0,3}?(?:[1-9]\d+|many|handful|bottle|strip|whole|entire|all)\s+(?:\S+\s+){0,3}?(?:pills|tablets|capsules|medicines?|medications?|goli|golis|गोलियां|गोलियाँ|गोळ्या)",
    "drank|swallowed|consumed|ate|drunk ~ bleach|acid|phenyl|kerosene|harpic|cleaner|pesticide", "pesticide", "insecticide", "organophosphate", "rat poison", "rat kill*",
    r"re:(?<!food )poison(?:ed|ing|ous)?(?!\s+(?:ivy|oak))", "जहर", "zeher|zehar|jahar|jeher|zahar",
    "विष", "विषबाधा", "snake bite", "snakebite", "snake ~ bit|bite|bitten", "bitten by ~ snake",
    "सांप ~ काट*", "saanp|saap|sanp ~ kaat*|kaata|kata", "साप ~ चाव*",
]
PREGNANCY_PHRASES = ["pregnan*", "labor", "labour", "water broke", "waters broke", "गर्भवती", "प्रेग्नेंट", "गरोदर"]


class TriageService:
    """
    Deterministic red-flag screen for emergency triage.

    IMPORTANT: guidance only. It does not replace a clinician's judgment.
    When unsure it errs towards the more urgent level.
    """

    # ------------------------------------------------------------------ #
    # Combined screen
    # ------------------------------------------------------------------ #
    def calculate_all_scores(
        self,
        symptoms: str,
        age: Optional[int] = None,
        vital_signs: Optional[VitalSigns] = None,
        medical_history: Optional[List[str]] = None
    ) -> EmergencyScores:
        """Run every screen on the symptom text and vital signs."""
        text = normalize(symptoms)

        heart_score = self.calculate_heart_score(text, age, medical_history)
        befast_score = self.calculate_befast_score(text)
        trauma_score = self.calculate_trauma_score(text)

        vitals_concern = None
        vitals_findings: List[str] = []
        if vital_signs:
            vitals_concern, vitals_findings = self.assess_vital_signs(vital_signs, age)

        normalized_scores = [
            (heart_score.score / heart_score.max_score) * 10,
            (befast_score.score / befast_score.max_score) * 10,
            (trauma_score.score / trauma_score.max_score) * 10,
        ]
        overall_score = int(max(normalized_scores))

        if befast_score.is_stroke_likely or heart_score.risk_level == "HIGH" \
                or trauma_score.risk_level == "CRITICAL":
            overall_score = max(overall_score, 8)

        if vitals_concern == "critical":
            overall_score = max(overall_score, 9)
        elif vitals_concern == "high":
            overall_score = max(overall_score, 7)
        elif vitals_concern == "concerning":
            overall_score = max(overall_score, 5)

        if overall_score >= 8:
            overall_risk = "CRITICAL"
        elif overall_score >= 6:
            overall_risk = "HIGH"
        elif overall_score >= 4:
            overall_risk = "MODERATE"
        elif overall_score >= 2:
            overall_risk = "LOW"
        else:
            overall_risk = "MINIMAL"

        return EmergencyScores(
            overall_score=min(overall_score, 10),
            overall_risk_level=overall_risk,
            heart_score=heart_score,
            befast_score=befast_score,
            trauma_score=trauma_score,
            vitals_concern_level=vitals_concern,
            vitals_findings=vitals_findings,
            is_cardiac_concern=heart_score.risk_level in ("MODERATE", "HIGH"),
            is_stroke_concern=befast_score.is_stroke_likely,
            is_trauma_concern=trauma_score.score >= 5 or trauma_score.mechanism_severe or trauma_score.bleeding_severe,
            is_respiratory_concern=self._check_respiratory_concern(text),
        )

    # ------------------------------------------------------------------ #
    # Cardiac red-flag screen
    # ------------------------------------------------------------------ #
    def calculate_heart_score(
        self,
        symptoms: str,
        age: Optional[int] = None,
        medical_history: Optional[List[str]] = None
    ) -> HeartScore:
        """
        Cardiac red-flag screen, 0-10.

        Only counts when a chest symptom is present, or when arm, jaw or
        breathlessness come together with another classic sign (sweating,
        nausea). Age, risk factors and severity words then raise the score.
        Without that gate a 70-year-old with "severe toothache" and high
        blood pressure used to read as a heart attack.
        """
        text = normalize(symptoms)
        config = HEART_SCORE_CONFIG
        detected: List[str] = []

        high = active_snippets(text, config["highly_suspicious_history"], normalized=True)
        moderate = active_snippets(text, config["moderately_suspicious_history"], normalized=True)
        history_score = 2 if high else (1 if moderate else 0)
        detected.extend(high or moderate)

        associated = [
            name for name, phrases in config["associated_symptoms"].items()
            if has_active(text, phrases, normalized=True)
        ]
        classic_without_chest = len(associated) >= 2 and bool(
            {"arm", "jaw", "breathless"} & set(associated)
        )
        relevant = history_score > 0 or classic_without_chest

        if not relevant:
            return HeartScore(
                score=0, max_score=10, risk_level="LOW",
                history_score=0, age_score=0, risk_factors_score=0, severity_score=0,
                symptoms_detected=[],
                recommendation="No chest or heart warning signs found in the description.",
            )

        if age is None:
            age_score = 1  # unknown age: assume middle risk
        elif age >= config["age_thresholds"]["high_risk"]:
            age_score = 2
        elif age >= config["age_thresholds"]["moderate_risk"]:
            age_score = 1
        else:
            age_score = 0

        risk_text = text + " . " + " . ".join(normalize(h) for h in (medical_history or []))
        risks = mentioned_phrases(risk_text, config["risk_factors"], normalized=True)
        risk_score = 2 if len(risks) >= 3 else (1 if risks else 0)
        detected.extend(f"risk factor: {r.replace('*', '')}" for r in risks[:3])

        if has_active(text, config["severity_indicators"], normalized=True):
            severity_score = 2
        elif has_active(text, ["moderate", "increasing", "getting worse", "worsening"], normalized=True):
            severity_score = 1
        else:
            severity_score = 0

        if len(associated) >= 2:
            classic_bonus = 2
        elif len(associated) == 1 and history_score > 0:
            classic_bonus = 1
        else:
            classic_bonus = 0
        detected.extend(f"with {a}" for a in associated)

        score = min(history_score + age_score + risk_score + severity_score + classic_bonus, 10)
        if classic_without_chest:
            score = max(score, 4)  # arm/jaw pain or breathlessness with sweating: treat as cardiac

        if score >= 7:
            risk_level = "HIGH"
            recommendation = "🚨 Call 108 now. These are warning signs of a heart attack."
        elif score >= 4:
            risk_level = "MODERATE"
            recommendation = "🚨 Chest symptoms with risk factors: call 108 or go to an emergency department now."
        else:
            risk_level = "LOW"
            recommendation = "⚠️ Chest symptoms need a doctor's check today. Call 108 if they get worse."

        return HeartScore(
            score=score,
            max_score=10,
            risk_level=risk_level,
            history_score=history_score,
            age_score=age_score,
            risk_factors_score=risk_score,
            severity_score=severity_score,
            symptoms_detected=detected,
            recommendation=recommendation,
        )

    # ------------------------------------------------------------------ #
    # Stroke screen (BE-FAST signs)
    # ------------------------------------------------------------------ #
    def calculate_befast_score(self, symptoms: str) -> BeFastScore:
        """
        Count BE-FAST signs (Balance, Eyes, Face, Arm, Speech, Time).
        Stroke is flagged when two of face/arm/speech are present, when one of
        them comes with balance, vision or a sudden onset, or when the patient
        names a stroke directly.
        """
        text = normalize(symptoms)
        detected: List[str] = []

        def sign(key: str, label: str) -> bool:
            found = has_active(text, BEFAST_KEYWORDS[key], normalized=True)
            if found:
                detected.append(label)
            return found

        balance_issues = sign("balance", "balance_issues")
        eye_symptoms = sign("eyes", "eye_symptoms")
        face_drooping = sign("face", "face_drooping")
        arm_weakness = sign("arm", "arm_weakness")
        speech_difficulty = sign("speech", "speech_difficulty")
        time_critical = sign("time_indicators", "sudden_onset")
        explicit = has_active(text, BEFAST_KEYWORDS["explicit"], normalized=True)
        if explicit:
            detected.append("stroke_mentioned")

        score = sum([balance_issues, eye_symptoms, face_drooping,
                     arm_weakness, speech_difficulty, time_critical])

        core = sum([face_drooping, arm_weakness, speech_difficulty])
        is_stroke_likely = core >= 2 or (
            core >= 1 and (balance_issues or eye_symptoms or time_critical)
        ) or explicit
        if explicit:
            score = max(score, 4)

        if is_stroke_likely:
            risk_level = "CRITICAL"
            recommendation = "🚨 Possible stroke: call 108 now. Note the time the symptoms started."
            golden_hour = "Clot-busting treatment works best within 4.5 hours of the first symptom. Do not wait."
        elif score >= 3:
            risk_level = "HIGH"
            recommendation = "⚠️ Several stroke warning signs: go to an emergency department now."
            golden_hour = "Early assessment matters. Do not delay."
        elif score >= 2:
            risk_level = "MODERATE"
            recommendation = "Nervous-system symptoms found. See a doctor today; call 108 if face, arm or speech change."
            golden_hour = None
        else:
            risk_level = "LOW"
            recommendation = "No stroke warning signs found. Call 108 at once if face, arm or speech change."
            golden_hour = None

        return BeFastScore(
            score=min(score, 6),
            max_score=6,
            risk_level=risk_level,
            is_stroke_likely=is_stroke_likely,
            balance_issues=balance_issues,
            eye_symptoms=eye_symptoms,
            face_drooping=face_drooping,
            arm_weakness=arm_weakness,
            speech_difficulty=speech_difficulty,
            time_critical=time_critical,
            symptoms_detected=detected,
            recommendation=recommendation,
            golden_hour_warning=golden_hour,
        )

    # ------------------------------------------------------------------ #
    # Trauma screen
    # ------------------------------------------------------------------ #
    def calculate_trauma_score(self, symptoms: str) -> TraumaScore:
        """Trauma warning signs: mechanism, bleeding, consciousness, injuries (0-10)."""
        text = normalize(symptoms)
        detected: List[str] = []
        score = 0

        mechanism_severe = has_active(text, TRAUMA_KEYWORDS["mechanism_severe"], normalized=True)
        if mechanism_severe:
            score += 3
            detected.append("high_energy_mechanism")

        bleeding_severe = has_active(text, TRAUMA_KEYWORDS["bleeding_severe"], normalized=True)
        if bleeding_severe:
            score += 3
            detected.append("severe_bleeding")
        elif has_active(text, TRAUMA_KEYWORDS["bleeding"], normalized=True):
            score += 1
            detected.append("bleeding")

        consciousness_altered = has_active(text, TRAUMA_KEYWORDS["consciousness"], normalized=True)
        if consciousness_altered:
            score += 2
            detected.append("altered_consciousness")

        injuries = active_phrases(text, TRAUMA_KEYWORDS["injuries"], normalized=True)
        if len(injuries) >= 2:
            score += 2
            detected.append("multiple_injuries")
        elif injuries:
            score += 1
            detected.append("injury_present")

        score = min(score, 10)

        if score >= 7:
            risk_level = "CRITICAL"
            recommendation = "🚨 Serious injury: call 108 now. Do not move the person if the neck or back may be hurt."
        elif score >= 4:
            risk_level = "HIGH"
            recommendation = "⚠️ Significant injury: go to an emergency department now."
        elif score >= 2:
            risk_level = "MODERATE"
            recommendation = "Injury present: get it checked by a doctor."
        else:
            risk_level = "LOW"
            recommendation = "No serious injury signs found."

        return TraumaScore(
            score=score,
            max_score=10,
            risk_level=risk_level,
            mechanism_severe=mechanism_severe,
            bleeding_severe=bleeding_severe,
            consciousness_altered=consciousness_altered,
            multiple_injuries="multiple_injuries" in detected,
            symptoms_detected=detected,
            recommendation=recommendation,
        )

    # ------------------------------------------------------------------ #
    # Vital signs
    # ------------------------------------------------------------------ #
    def assess_vital_signs(
        self, vitals: VitalSigns, age: Optional[int] = None
    ) -> Tuple[str, List[str]]:
        """
        Check vital signs against adult thresholds.

        Returns ("critical" | "high" | "concerning" | "normal", findings).
        Heart and breathing rate limits are for adults, so they are not
        applied to children under 12.
        """
        adult = age is None or age >= 12
        tiers = [("critical", VITAL_SIGNS_CRITICAL), ("high", VITAL_SIGNS_HIGH),
                 ("concerning", VITAL_SIGNS_CONCERNING)]
        rank = {"normal": 0, "concerning": 1, "high": 2, "critical": 3}

        checks = [
            ("heart_rate", vitals.heart_rate, "Heart rate", "/min", adult),
            ("systolic_bp", vitals.blood_pressure_systolic, "Systolic blood pressure", " mmHg", True),
            ("diastolic_bp", vitals.blood_pressure_diastolic, "Diastolic blood pressure", " mmHg", True),
            ("oxygen_saturation", vitals.oxygen_saturation, "Oxygen saturation", "%", True),
            ("temperature", vitals.temperature_celsius, "Temperature", " °C", True),
            ("respiratory_rate", vitals.respiratory_rate, "Breathing rate", "/min", adult),
        ]

        worst = "normal"
        findings: List[str] = []
        concerning_count = 0
        for key, value, label, unit, applies in checks:
            if value is None or not applies:
                continue
            for tier, limits in tiers:
                low = limits.get(f"{key}_low")
                high = limits.get(f"{key}_high")
                if (low is not None and value < low) or (high is not None and value > high):
                    findings.append(f"{label} {value:g}{unit} ({tier})")
                    concerning_count += 1
                    if rank[tier] > rank[worst]:
                        worst = tier
                    break

        # Several abnormal values together are more serious than any one alone
        # (NEWS2 / qSOFA idea): fast breathing with low blood pressure, or 3+ abnormal values.
        rr, sbp = vitals.respiratory_rate, vitals.blood_pressure_systolic
        if adult and rr is not None and sbp is not None and rr >= 22 and sbp <= 100 and rank[worst] < 2:
            worst = "high"
            findings.append("Fast breathing with low blood pressure (possible sepsis or shock)")
        if concerning_count >= 3 and rank[worst] < 2:
            worst = "high"
            findings.append("Three or more abnormal vital signs")

        return worst, findings

    def _assess_vital_signs(self, vitals: VitalSigns, age: Optional[int] = None) -> str:
        """Backward-compatible wrapper: returns only the concern level."""
        return self.assess_vital_signs(vitals, age)[0]

    def _check_respiratory_concern(self, symptoms: str) -> bool:
        return has_active(symptoms, RESPIRATORY_KEYWORDS)

    # ------------------------------------------------------------------ #
    # Keyword failsafe
    # ------------------------------------------------------------------ #
    def keyword_assessment(self, symptoms: str) -> Tuple[int, List[str], List[str]]:
        """
        Keyword red-flag check. Works with no AI and no network.

        Returns (triage_level, the patient's words that matched, rule labels).
        """
        text = normalize(symptoms)
        rules: List[str] = []
        level = 4

        def bump(new_level: int, label: str):
            nonlocal level
            rules.append(label)
            level = min(level, new_level)

        critical = active_snippets(text, CRITICAL_KEYWORDS, normalized=True)
        emergency = active_snippets(text, EMERGENCY_KEYWORDS, normalized=True)
        urgent = active_snippets(text, URGENT_KEYWORDS, normalized=True)

        if critical:
            level = 1
            matched = critical
        elif emergency:
            level = 2
            matched = emergency
        elif urgent:
            level = 3
            matched = urgent
        else:
            matched = []

        # Combinations that are dangerous even though each part looks mild.
        if has_active(text, ALLERGY_TRIGGERS, normalized=True) and (
            has_active(text, AIRWAY_SWELLING_PHRASES, normalized=True)
            or has_active(text, RESPIRATORY_KEYWORDS, normalized=True)
        ):
            bump(1, "Allergy with swelling or breathing trouble (possible anaphylaxis)")

        fever = has_active(text, FEVER_PHRASES, normalized=True)
        if fever and has_active(text, STIFF_NECK_PHRASES, normalized=True):
            bump(2, "Fever with stiff neck (possible meningitis)")
        if fever and has_active(text, ALTERED_MIND_PHRASES, normalized=True):
            bump(2, "Fever with confusion or drowsiness")
        if fever and has_active(text, ["rash", "spots", "दाने", "चकत्ते", "पुरळ"], normalized=True) \
                and has_active(text, CHILD_PHRASES, normalized=True):
            bump(2, "Child with fever and rash")

        if level == 4:
            cues = active_phrases(text, SELF_CARE_CUES, normalized=True)
            blockers = [m for m in find_mentions(text, SELF_CARE_BLOCKERS, normalized=True) if not m.negated]
            if cues and not blockers:
                level = 5

        return level, matched + [r for r in rules if r not in matched], rules

    def quick_keyword_check(self, symptoms: str) -> Tuple[int, List[str]]:
        """Keyword failsafe: (triage_level, matched words)."""
        level, matched, _ = self.keyword_assessment(symptoms)
        return level, matched

    # ------------------------------------------------------------------ #
    # Helpers used by the classifier
    # ------------------------------------------------------------------ #
    @staticmethod
    def mentions_suicide(symptoms: str) -> bool:
        return has_active(symptoms, SUICIDE_PHRASES)

    @staticmethod
    def mentions_poisoning(symptoms: str) -> bool:
        return has_active(symptoms, POISONING_PHRASES)

    @staticmethod
    def mentions_pregnancy(symptoms: str) -> bool:
        return has_active(symptoms, PREGNANCY_PHRASES)

    @staticmethod
    def mentions_child(symptoms: str) -> bool:
        return has_active(symptoms, CHILD_PHRASES)

    @staticmethod
    def mentions_fever(symptoms: str) -> bool:
        return has_active(symptoms, FEVER_PHRASES)
