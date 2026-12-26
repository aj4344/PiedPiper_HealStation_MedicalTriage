"""
Emergency Classifier
====================
Master classification logic that combines all scoring methods
to determine overall triage level and recommendations.
"""

from typing import Optional, List, Dict, Any
from datetime import datetime

from .models import (
    EmergencyTriageRequest, TriageResponse, EmergencyScores,
    EmergencyAction, TriageLevel, VitalSigns
)
from .constants import (
    TRIAGE_LEVELS, EMERGENCY_SPECIALIST_MAPPING, EMERGENCY_NUMBERS
)
from .triage_service import TriageService


class EmergencyClassifier:
    """
    Master emergency classification service.
    Combines keyword detection, scoring algorithms, and optional AI analysis
    to determine triage level and generate recommendations.
    """
    
    def __init__(self):
        self.triage_service = TriageService()
    
    def classify(
        self,
        request: EmergencyTriageRequest
    ) -> TriageResponse:
        """
        Run the deterministic red-flag screen.

        1. Keyword check (whole words, negation aware, en/hi/mr/Hinglish)
        2. Cardiac / stroke / trauma screens and vital signs
        3. Age and context rules

        The most urgent result wins: over-triage costs a phone call,
        under-triage can cost a life.
        """
        symptoms = request.symptoms
        service = self.triage_service

        keyword_level, matched_keywords, rule_labels = service.keyword_assessment(symptoms)

        scores = service.calculate_all_scores(
            symptoms=symptoms,
            age=request.age,
            vital_signs=request.vital_signs,
            medical_history=request.medical_history
        )
        score_level = self._score_to_level(scores)

        final_level = min(keyword_level, score_level)
        context_notes: List[str] = []

        # Poisoning, overdose and suicide attempts are always critical; suicidal
        # thoughts are at least an emergency.
        if service.mentions_poisoning(symptoms):
            final_level = min(final_level, 1)
        if service.mentions_suicide(symptoms):
            final_level = min(final_level, 2)

        # Infants and the very old can deteriorate quickly.
        age = request.age
        fever = service.mentions_fever(symptoms)
        if age is not None and age < 1 and fever:
            if final_level > 3:
                context_notes.append("Fever in a baby under 1 year needs a doctor today")
            final_level = min(final_level, 3)
        if final_level == 5 and age is not None and (age < 1 or age >= 75):
            final_level = 4

        emergency_type = self._determine_emergency_type(scores, symptoms)
        if final_level <= 2 and emergency_type is None:
            emergency_type = "general"
        elif final_level >= 4 and emergency_type in ("pediatric", "obstetric", "general"):
            emergency_type = None

        detected_conditions = self._detect_conditions(
            scores, matched_keywords + context_notes, request
        )

        level_config = TRIAGE_LEVELS[final_level]
        call_108 = final_level <= 2 or level_config["call_108"]
        time_sensitivity = self._determine_time_sensitivity(final_level)

        primary_action = self._generate_primary_action(
            final_level, emergency_type, call_108, request.language
        )
        secondary_actions = self._generate_secondary_actions(
            final_level, emergency_type, request.language
        )
        if service.mentions_suicide(symptoms) and emergency_type != "psychiatric":
            secondary_actions += [
                act for act in self._generate_secondary_actions(final_level, "psychiatric", request.language)
                if act.action_type == "mental_health"
            ]
        specialist = self._get_specialist_recommendation(emergency_type)
        assessment = self._generate_assessment(
            scores, detected_conditions, final_level, request.language
        )

        return TriageResponse(
            triage_level=final_level,
            triage_level_name=TriageLevel(level_config["name"]),
            triage_color=level_config["color"],
            scores=scores,
            emergency_type=emergency_type,
            detected_conditions=detected_conditions,
            call_108=call_108,
            time_sensitivity=time_sensitivity,
            primary_action=primary_action,
            secondary_actions=secondary_actions,
            hospitals=[],  # filled in by the hospital routing service
            nearest_capable_hospital=None,
            specialist_recommendation=specialist,
            preliminary_assessment=assessment,
            assessed_at=datetime.now(),
        )

    def _score_to_level(self, scores: EmergencyScores) -> int:
        """Map the screens and vital signs to a triage level."""
        level = 5

        if scores.befast_score and scores.befast_score.is_stroke_likely:
            level = 1
        if scores.heart_score:
            if scores.heart_score.risk_level == "HIGH":
                level = min(level, 1)
            elif scores.heart_score.risk_level == "MODERATE":
                level = min(level, 2)
            elif scores.heart_score.history_score > 0:
                level = min(level, 2)  # any chest symptom: call 108 / go to the ED
        if scores.trauma_score:
            if scores.trauma_score.risk_level == "CRITICAL":
                level = min(level, 1)
            elif scores.trauma_score.risk_level == "HIGH":
                level = min(level, 2)
        if scores.befast_score and scores.befast_score.risk_level == "HIGH":
            level = min(level, 2)
        if scores.is_respiratory_concern:
            level = min(level, 2)

        vitals_level = {"critical": 1, "high": 2, "concerning": 3}.get(scores.vitals_concern_level or "")
        if vitals_level:
            level = min(level, vitals_level)

        overall = scores.overall_score
        if overall >= 8:
            level = min(level, 1)
        elif overall >= 6:
            level = min(level, 2)
        elif overall >= 4:
            level = min(level, 3)
        elif overall >= 2:
            level = min(level, 4)
        return level

    def _determine_emergency_type(
        self,
        scores: EmergencyScores,
        symptoms: str
    ) -> Optional[str]:
        """Pick the main emergency type (used to choose a capable hospital)."""
        service = self.triage_service
        heart = scores.heart_score
        befast = scores.befast_score
        chest = heart is not None and heart.history_score > 0

        if scores.is_stroke_concern and befast is not None:
            # Chest pain with arm numbness is cardiac, not stroke, unless face or speech is affected too.
            stroke_specific = befast.face_drooping or befast.speech_difficulty or "stroke_mentioned" in befast.symptoms_detected
            if stroke_specific or not (chest and scores.is_cardiac_concern):
                return "stroke"
        if scores.is_cardiac_concern or chest:
            return "cardiac"
        if service.mentions_poisoning(symptoms):
            return "poisoning"
        if scores.is_trauma_concern:
            return "trauma"
        if scores.is_respiratory_concern:
            return "respiratory"
        if service.mentions_suicide(symptoms):
            return "psychiatric"
        if service.mentions_pregnancy(symptoms):
            return "obstetric"
        if service.mentions_child(symptoms):
            return "pediatric"
        if scores.overall_score >= 5:
            return "general"
        return None

    def _detect_conditions(
        self,
        scores: EmergencyScores,
        matched_keywords: List[str],
        request: Optional[EmergencyTriageRequest] = None
    ) -> List[str]:
        """Warning signs found, in plain words."""
        conditions = []

        if scores.is_stroke_concern:
            conditions.append("Possible stroke (BE-FAST warning signs)")
        if scores.is_cardiac_concern:
            conditions.append("Possible heart problem (chest warning signs)")
        if scores.is_trauma_concern:
            conditions.append("Significant injury")
        if scores.is_respiratory_concern:
            conditions.append("Breathing difficulty")

        if scores.vitals_concern_level in ("critical", "high", "concerning"):
            conditions.extend(f"Vital sign: {f}" for f in scores.vitals_findings[:3])
        if request is not None and request.vital_signs and request.vital_signs.ignored_values:
            conditions.append(
                "Ignored implausible vital sign values: " + ", ".join(request.vital_signs.ignored_values[:3])
            )

        for keyword in matched_keywords[:5]:
            entry = f"Warning sign: {keyword}"
            if keyword[:1].isupper():
                entry = keyword  # rule labels are already sentences
            if entry not in conditions:
                conditions.append(entry)

        return conditions[:10]

    def _determine_time_sensitivity(self, level: int) -> str:
        """Determine time sensitivity based on triage level"""
        if level == 1:
            return "immediate"
        elif level == 2:
            return "within_10_minutes"
        elif level == 3:
            return "within_1_hour"
        elif level == 4:
            return "within_24_hours"
        else:
            return "scheduled"
    
    def _generate_primary_action(
        self,
        level: int,
        emergency_type: Optional[str],
        call_108: bool,
        language: str
    ) -> EmergencyAction:
        """Generate primary action recommendation"""
        level_config = TRIAGE_LEVELS[level]
        
        if call_108:
            return EmergencyAction(
                action_type="call_108",
                action_text="📞 CALL 108 NOW",
                action_text_hindi="📞 अभी 108 पर कॉल करें",
                action_text_marathi="📞 आत्ताच 108 वर कॉल करा",
                urgency="immediate",
                icon="🚨",
                call_number=EMERGENCY_NUMBERS["ambulance"]
            )
        elif level == 3:
            return EmergencyAction(
                action_type="go_to_er",
                action_text="🏥 Go to Emergency Room",
                action_text_hindi="🏥 इमरजेंसी रूम जाएं",
                action_text_marathi="🏥 इमर्जन्सी रूममध्ये जा",
                urgency="urgent",
                icon="⚠️"
            )
        elif level == 4:
            return EmergencyAction(
                action_type="schedule",
                action_text="📅 Schedule Doctor Appointment",
                action_text_hindi="📅 डॉक्टर से अपॉइंटमेंट लें",
                action_text_marathi="📅 डॉक्टरांची भेट घ्या",
                urgency="standard",
                icon="✅"
            )
        else:
            return EmergencyAction(
                action_type="self_care",
                action_text="🏠 Home Care & Monitor",
                action_text_hindi="🏠 घर पर देखभाल करें",
                action_text_marathi="🏠 घरी काळजी घ्या",
                urgency="low",
                icon="ℹ️"
            )
    
    def _generate_secondary_actions(
        self,
        level: int,
        emergency_type: Optional[str],
        language: str
    ) -> List[EmergencyAction]:
        """Generate secondary action recommendations"""
        actions = []
        
        if level <= 2:
            # For critical/emergency, add "Find nearest ER"
            actions.append(EmergencyAction(
                action_type="find_er",
                action_text="🗺️ Find Nearest Emergency Room",
                action_text_hindi="🗺️ निकटतम इमरजेंसी खोजें",
                action_text_marathi="🗺️ जवळचे इमर्जन्सी शोधा",
                urgency="immediate",
                icon="🏥"
            ))
        
        if level <= 3:
            # Add emergency helpline
            actions.append(EmergencyAction(
                action_type="call_112",
                action_text="📞 Emergency Helpline: 112",
                urgency="backup",
                icon="📞",
                call_number="112"
            ))
        
        if emergency_type == "psychiatric":
            actions.append(EmergencyAction(
                action_type="mental_health",
                action_text="🧠 Tele-MANAS mental health helpline (24x7, free): 14416",
                action_text_hindi="🧠 टेली-मानस मानसिक स्वास्थ्य हेल्पलाइन (24x7, निःशुल्क): 14416",
                action_text_marathi="🧠 टेली-मानस मानसिक आरोग्य हेल्पलाइन (24x7, मोफत): 14416",
                urgency="supportive",
                icon="💚",
                call_number=EMERGENCY_NUMBERS["mental_health"]
            ))
        
        return actions
    
    def _get_specialist_recommendation(self, emergency_type: Optional[str]) -> Optional[str]:
        """Get specialist recommendation based on emergency type"""
        if not emergency_type:
            return "General Physician"
        
        specialists = EMERGENCY_SPECIALIST_MAPPING.get(emergency_type, ["General Physician"])
        return specialists[0] if specialists else "Emergency Medicine"
    
    def _generate_assessment(
        self,
        scores: EmergencyScores,
        conditions: List[str],
        level: int,
        language: str
    ) -> str:
        """Generate preliminary assessment text"""
        level_config = TRIAGE_LEVELS[level]
        
        parts = []
        
        # Level description
        parts.append(f"**Triage Level: {level_config['display_name']}**")
        parts.append(level_config["description"])
        parts.append("")
        
        # Key findings
        if conditions:
            parts.append("**Key Findings:**")
            for c in conditions[:5]:
                parts.append(f"• {c}")
            parts.append("")
        
        # Screen summary (keyword screens, not validated clinical scores)
        parts.append("**Red-flag screen (not a diagnosis):**")
        if scores.heart_score and scores.is_cardiac_concern:
            parts.append(f"• Heart warning signs: {scores.heart_score.risk_level}")
        if scores.befast_score and scores.is_stroke_concern:
            parts.append(f"• Stroke warning signs (BE-FAST): {scores.befast_score.risk_level}")
        if scores.trauma_score and scores.is_trauma_concern:
            parts.append(f"• Injury warning signs: {scores.trauma_score.risk_level}")
        if scores.vitals_concern_level and scores.vitals_concern_level != "normal":
            parts.append(f"• Vital signs: {scores.vitals_concern_level}")
        if len(parts) and parts[-1] == "**Red-flag screen (not a diagnosis):**":
            parts.append("• No specific warning signs matched. This screen can miss things: trust how the patient looks.")

        parts.append("")

        # Recommendation
        parts.append("**Recommended Action:**")
        parts.append(level_config["action"])
        
        return "\n".join(parts)
    
    def quick_classify(self, symptoms: str) -> Dict[str, Any]:
        """
        Quick classification for real-time feedback.
        Uses only keyword matching for speed.
        
        Returns:
            Dict with level, call_108, and basic message
        """
        level, keywords = self.triage_service.quick_keyword_check(symptoms)
        if self.triage_service.mentions_poisoning(symptoms):
            level = min(level, 1)
        if self.triage_service.mentions_suicide(symptoms):
            level = min(level, 2)
        level_config = TRIAGE_LEVELS[level]
        
        return {
            "triage_level": level,
            "triage_level_name": level_config["name"],
            "triage_color": level_config["color"],
            "call_108": level <= 2 or level_config["call_108"],
            "action": level_config["action"],
            "matched_keywords": keywords[:5],
            "icon": level_config["icon"]
        }
