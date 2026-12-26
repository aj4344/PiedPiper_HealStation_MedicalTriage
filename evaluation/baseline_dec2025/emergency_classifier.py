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
        Perform complete emergency classification.
        
        This uses a dual-layer approach:
        1. Keyword-based detection (fast, reliable failsafe)
        2. Scoring algorithms (nuanced assessment)
        
        The more severe result is used (conservative approach).
        
        Args:
            request: EmergencyTriageRequest with symptoms and optional data
            
        Returns:
            Complete TriageResponse with level, scores, and recommendations
        """
        symptoms = request.symptoms
        
        # Layer 1: Quick keyword check (failsafe)
        keyword_level, matched_keywords = self.triage_service.quick_keyword_check(symptoms)
        
        # Layer 2: Detailed scoring
        scores = self.triage_service.calculate_all_scores(
            symptoms=symptoms,
            age=request.age,
            vital_signs=request.vital_signs,
            medical_history=request.medical_history
        )
        
        # Determine triage level from scores
        score_level = self._score_to_level(scores)
        
        # Use the more severe (lower number) of keyword vs score assessment
        # This is conservative - better to over-triage than under-triage
        final_level = min(keyword_level, score_level)
        
        # Determine emergency type
        emergency_type = self._determine_emergency_type(scores, symptoms)
        
        # Detect conditions
        detected_conditions = self._detect_conditions(scores, matched_keywords)
        
        # Get triage level config
        level_config = TRIAGE_LEVELS[final_level]
        
        # Determine if 108 should be called
        call_108 = final_level <= 2 or level_config["call_108"]
        
        # Determine time sensitivity
        time_sensitivity = self._determine_time_sensitivity(final_level)
        
        # Generate actions
        primary_action = self._generate_primary_action(
            final_level, emergency_type, call_108, request.language
        )
        secondary_actions = self._generate_secondary_actions(
            final_level, emergency_type, request.language
        )
        
        # Generate specialist recommendation
        specialist = self._get_specialist_recommendation(emergency_type)
        
        # Generate preliminary assessment text
        assessment = self._generate_assessment(
            scores, detected_conditions, final_level, request.language
        )
        
        # Calculate confidence
        confidence = self._calculate_confidence(scores, request)
        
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
            hospitals=[],  # Will be filled by hospital routing service
            nearest_capable_hospital=None,
            specialist_recommendation=specialist,
            preliminary_assessment=assessment,
            assessed_at=datetime.now(),
            confidence=confidence
        )
    
    def _score_to_level(self, scores: EmergencyScores) -> int:
        """Convert overall score to triage level"""
        overall = scores.overall_score
        
        # Check for specific critical conditions first
        if scores.befast_score and scores.befast_score.is_stroke_likely:
            return 1  # Stroke is always critical
        
        if scores.heart_score and scores.heart_score.risk_level == "HIGH":
            return 1  # High cardiac risk is critical
        
        if scores.trauma_score and scores.trauma_score.risk_level == "CRITICAL":
            return 1
        
        if scores.vitals_concern_level == "critical":
            return 1
        
        # Score-based classification
        if overall >= 8:
            return 1  # Critical
        elif overall >= 6:
            return 2  # Emergency
        elif overall >= 4:
            return 3  # Urgent
        elif overall >= 2:
            return 4  # Standard
        else:
            return 5  # Self-care
    
    def _determine_emergency_type(
        self,
        scores: EmergencyScores,
        symptoms: str
    ) -> Optional[str]:
        """Determine the primary emergency type"""
        symptoms_lower = symptoms.lower()
        
        # Check stroke first (time-critical)
        if scores.is_stroke_concern:
            return "stroke"
        
        # Check cardiac
        if scores.is_cardiac_concern:
            return "cardiac"
        
        # Check trauma
        if scores.is_trauma_concern:
            return "trauma"
        
        # Check respiratory
        if scores.is_respiratory_concern:
            return "respiratory"
        
        # Check for other emergencies based on keywords
        if any(kw in symptoms_lower for kw in ["pregnant", "pregnancy", "labor", "baby coming"]):
            return "obstetric"
        
        if any(kw in symptoms_lower for kw in ["child", "infant", "baby", "pediatric"]):
            return "pediatric"
        
        if any(kw in symptoms_lower for kw in ["suicidal", "self harm", "suicide", "kill myself"]):
            return "psychiatric"
        
        # General emergency
        if scores.overall_score >= 5:
            return "general"
        
        return None
    
    def _detect_conditions(
        self,
        scores: EmergencyScores,
        matched_keywords: List[str]
    ) -> List[str]:
        """Compile list of detected conditions"""
        conditions = []
        
        if scores.is_cardiac_concern:
            conditions.append("Potential cardiac event")
        
        if scores.is_stroke_concern:
            conditions.append("Possible stroke (BE-FAST positive)")
        
        if scores.is_trauma_concern:
            conditions.append("Significant trauma")
        
        if scores.is_respiratory_concern:
            conditions.append("Respiratory distress")
        
        if scores.vitals_concern_level == "critical":
            conditions.append("Critical vital signs")
        elif scores.vitals_concern_level == "concerning":
            conditions.append("Abnormal vital signs")
        
        # Add specific symptoms detected
        if scores.heart_score and scores.heart_score.symptoms_detected:
            for s in scores.heart_score.symptoms_detected[:3]:
                conditions.append(f"Cardiac indicator: {s}")
        
        if scores.befast_score and scores.befast_score.symptoms_detected:
            for s in scores.befast_score.symptoms_detected[:3]:
                conditions.append(f"Stroke indicator: {s}")
        
        return conditions[:10]  # Limit to top 10
    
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
                action_text="🧠 Mental Health Helpline",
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
        
        # Risk scores summary
        parts.append("**Risk Assessment:**")
        parts.append(f"• Overall Risk Score: {scores.overall_score}/10 ({scores.overall_risk_level})")
        
        if scores.heart_score and scores.is_cardiac_concern:
            parts.append(f"• Cardiac Risk: {scores.heart_score.risk_level} (Score: {scores.heart_score.score}/{scores.heart_score.max_score})")
        
        if scores.befast_score and scores.is_stroke_concern:
            parts.append(f"• Stroke Risk: {scores.befast_score.risk_level} (BE-FAST Score: {scores.befast_score.score}/{scores.befast_score.max_score})")
        
        if scores.trauma_score and scores.is_trauma_concern:
            parts.append(f"• Trauma Severity: {scores.trauma_score.risk_level} (Score: {scores.trauma_score.score}/{scores.trauma_score.max_score})")
        
        parts.append("")
        
        # Recommendation
        parts.append("**Recommended Action:**")
        parts.append(level_config["action"])
        
        return "\n".join(parts)
    
    def _calculate_confidence(
        self,
        scores: EmergencyScores,
        request: EmergencyTriageRequest
    ) -> float:
        """Calculate overall confidence in the assessment"""
        base_confidence = 0.6
        
        # More data = higher confidence
        if request.age:
            base_confidence += 0.05
        
        if request.vital_signs:
            base_confidence += 0.1
        
        if request.medical_history:
            base_confidence += 0.05
        
        if request.symptom_duration:
            base_confidence += 0.05
        
        # Clearer detection = higher confidence
        if scores.overall_score >= 8 or scores.overall_score <= 2:
            base_confidence += 0.1  # Clear cases
        
        return min(base_confidence, 0.95)
    
    def quick_classify(self, symptoms: str) -> Dict[str, Any]:
        """
        Quick classification for real-time feedback.
        Uses only keyword matching for speed.
        
        Returns:
            Dict with level, call_108, and basic message
        """
        level, keywords = self.triage_service.quick_keyword_check(symptoms)
        level_config = TRIAGE_LEVELS[level]
        
        return {
            "triage_level": level,
            "triage_level_name": level_config["name"],
            "triage_color": level_config["color"],
            "call_108": level_config["call_108"],
            "action": level_config["action"],
            "matched_keywords": keywords[:5],
            "icon": level_config["icon"]
        }
