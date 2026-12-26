"""
Emergency Triage Models
======================
Pydantic models for emergency triage requests, responses, and scoring.
"""

from pydantic import BaseModel, Field, field_validator, model_validator
from typing import Optional, List, Dict, Any
from enum import Enum
from datetime import datetime


class TriageLevel(str, Enum):
    """ESI-like 5-level triage classification"""
    CRITICAL = "critical"      # Level 1 - Immediate life threat
    EMERGENCY = "emergency"    # Level 2 - High risk, needs immediate attention
    URGENT = "urgent"          # Level 3 - Needs prompt care (1-2 hours)
    STANDARD = "standard"      # Level 4 - Can wait (24 hours)
    SELF_CARE = "self_care"    # Level 5 - Home care appropriate


# Values outside these ranges cannot come from a living patient (or are typos).
# They are ignored and reported back, instead of failing the whole triage
# request with a 422 the way strict bounds did (SpO2 45% or a heart rate of
# 25 are real emergencies and must be accepted).
_VITAL_PLAUSIBLE_RANGES = {
    "blood_pressure_systolic": (20, 300),
    "blood_pressure_diastolic": (10, 200),
    "heart_rate": (10, 300),
    "temperature_celsius": (25, 45),
    "oxygen_saturation": (30, 100),
    "respiratory_rate": (1, 80),
}


class VitalSigns(BaseModel):
    """Patient vital signs (adult thresholds are applied in triage_service)"""
    blood_pressure_systolic: Optional[float] = Field(None, description="Systolic BP in mmHg")
    blood_pressure_diastolic: Optional[float] = Field(None, description="Diastolic BP in mmHg")
    heart_rate: Optional[float] = Field(None, description="Heart rate in beats per minute")
    temperature_celsius: Optional[float] = Field(
        None, description="Body temperature in °C (values from 90 to 113 are read as °F and converted)"
    )
    oxygen_saturation: Optional[float] = Field(None, description="SpO2 percentage")
    respiratory_rate: Optional[float] = Field(None, description="Breaths per minute")
    ignored_values: List[str] = Field(
        default_factory=list, description="Values that were not plausible and were ignored"
    )

    @model_validator(mode="before")
    @classmethod
    def _clean_values(cls, data: Any) -> Any:
        if not isinstance(data, dict):
            return data
        data = dict(data)
        ignored = list(data.get("ignored_values") or [])
        for field, (low, high) in _VITAL_PLAUSIBLE_RANGES.items():
            raw = data.get(field)
            if raw is None or (isinstance(raw, str) and not raw.strip()):
                data[field] = None
                continue
            try:
                value = float(raw)
            except (TypeError, ValueError):
                ignored.append(f"{field}={raw!r} (not a number)")
                data[field] = None
                continue
            if value != value:  # NaN
                ignored.append(f"{field}=NaN")
                data[field] = None
                continue
            if field == "temperature_celsius" and 90 <= value <= 113:
                value = round((value - 32) * 5 / 9, 1)  # entered in Fahrenheit
            if not low <= value <= high:
                ignored.append(f"{field}={value:g} (outside {low}-{high})")
                data[field] = None
                continue
            data[field] = value
        data["ignored_values"] = ignored
        return data


class EmergencyTriageRequest(BaseModel):
    """Request model for emergency triage assessment"""
    symptoms: str = Field(..., min_length=3, description="Patient's symptoms description (first 5000 characters are used)")
    age: Optional[int] = Field(None, ge=0, le=120, description="Patient age in years")
    gender: Optional[str] = Field(None, description="Patient gender: male/female/other")
    vital_signs: Optional[VitalSigns] = None
    medical_history: Optional[List[str]] = Field(default=[], description="List of pre-existing conditions")
    symptom_duration: Optional[str] = Field(None, description="How long symptoms have been present")
    language: str = Field(default="en", description="Response language: en/hi/mr")
    
    # Location for hospital routing
    latitude: Optional[float] = Field(None, ge=-90, le=90)
    longitude: Optional[float] = Field(None, ge=-180, le=180)
    
    # Optional AI analysis for enhanced classification
    ai_analysis: Optional[str] = Field(None, description="AI doctor's analysis if already performed")
    
    # Family contact for emergency SMS alerts
    patient_name: Optional[str] = Field(None, description="Patient's name for emergency alerts")
    family_phone_number: Optional[str] = Field(None, description="Family member's phone number for emergency SMS (+91...)")
    send_sms_alert: bool = Field(default=True, description="Whether to send SMS alert on critical triage")

    @field_validator("symptoms")
    @classmethod
    def _limit_symptoms(cls, value: str) -> str:
        # Truncate rather than reject: a too-long description must never block triage.
        return value[:5000]


class HeartScore(BaseModel):
    """Modified HEART Score for pre-hospital cardiac assessment"""
    score: int = Field(..., ge=0, le=10, description="Total HEART score (0-10)")
    max_score: int = Field(default=10)
    risk_level: str = Field(..., description="LOW/MODERATE/HIGH")
    
    # Component scores
    history_score: int = Field(..., ge=0, le=2, description="Symptom history score")
    age_score: int = Field(..., ge=0, le=2, description="Age-based risk score")
    risk_factors_score: int = Field(..., ge=0, le=2, description="Risk factors score")
    severity_score: int = Field(..., ge=0, le=2, description="Symptom severity score")
    
    # Additional info
    symptoms_detected: List[str] = Field(default=[])
    recommendation: str
    confidence: Optional[float] = Field(default=None, description="Not provided: this screen is not calibrated")


class BeFastScore(BaseModel):
    """BE-FAST Score for stroke assessment"""
    score: int = Field(..., ge=0, le=6, description="Total BE-FAST score (0-6)")
    max_score: int = Field(default=6)
    risk_level: str = Field(..., description="LOW/MODERATE/HIGH/CRITICAL")
    is_stroke_likely: bool = Field(default=False)
    
    # Component detection
    balance_issues: bool = Field(default=False)
    eye_symptoms: bool = Field(default=False)
    face_drooping: bool = Field(default=False)
    arm_weakness: bool = Field(default=False)
    speech_difficulty: bool = Field(default=False)
    time_critical: bool = Field(default=False)
    
    symptoms_detected: List[str] = Field(default=[])
    recommendation: str
    golden_hour_warning: Optional[str] = None
    confidence: Optional[float] = Field(default=None, description="Not provided: this screen is not calibrated")


class TraumaScore(BaseModel):
    """Trauma severity assessment"""
    score: int = Field(..., ge=0, le=10, description="Trauma severity (0-10)")
    max_score: int = Field(default=10)
    risk_level: str = Field(..., description="LOW/MODERATE/HIGH/CRITICAL")
    
    # Assessment components
    mechanism_severe: bool = Field(default=False, description="High-energy mechanism")
    bleeding_severe: bool = Field(default=False)
    consciousness_altered: bool = Field(default=False)
    multiple_injuries: bool = Field(default=False)
    
    symptoms_detected: List[str] = Field(default=[])
    recommendation: str
    confidence: Optional[float] = Field(default=None, description="Not provided: this screen is not calibrated")


class EmergencyScores(BaseModel):
    """Combined emergency scores"""
    overall_score: int = Field(..., ge=0, le=10, description="Overall risk score")
    overall_risk_level: str = Field(..., description="Combined risk assessment")
    
    # Individual condition scores
    heart_score: Optional[HeartScore] = None
    befast_score: Optional[BeFastScore] = None
    trauma_score: Optional[TraumaScore] = None
    
    # Vital signs assessment: "critical" | "high" | "concerning" | "normal"
    vitals_concern_level: Optional[str] = None
    vitals_findings: List[str] = Field(default=[])
    
    # Detection flags
    is_cardiac_concern: bool = Field(default=False)
    is_stroke_concern: bool = Field(default=False)
    is_trauma_concern: bool = Field(default=False)
    is_respiratory_concern: bool = Field(default=False)


class EmergencyHospital(BaseModel):
    """Hospital with emergency capabilities"""
    id: str
    name: str
    address: str
    latitude: float
    longitude: float
    
    # Contact
    phone: Optional[str] = None
    emergency_phone: Optional[str] = None
    
    # Distance
    distance_km: float
    distance_text: str
    estimated_travel_time: Optional[str] = None
    
    # Capabilities
    has_emergency_room: bool = Field(default=True)
    has_icu: bool = Field(default=False)
    has_cardiac_care: bool = Field(default=False)
    has_stroke_unit: bool = Field(default=False)
    has_trauma_center: bool = Field(default=False)
    is_24x7: bool = Field(default=True)
    
    # Metadata
    operator: Optional[str] = None
    operator_type: Optional[str] = None  # "government", "private"
    source: str = Field(default="OpenStreetMap")
    verified: bool = Field(default=False)
    
    # Matching score for routing
    match_score: int = Field(default=0, description="How well hospital matches needs")
    match_reason: Optional[str] = None


class EmergencyAction(BaseModel):
    """Recommended action for the user"""
    action_type: str  # "call_108", "go_to_er", "seek_care", "self_care", "schedule"
    action_text: str
    action_text_hindi: Optional[str] = None
    action_text_marathi: Optional[str] = None
    urgency: str
    icon: str
    call_number: Optional[str] = None
    hospital: Optional[EmergencyHospital] = None


class HospitalSearchRequest(BaseModel):
    """Request for hospital search"""
    latitude: float = Field(..., ge=-90, le=90)
    longitude: float = Field(..., ge=-180, le=180)
    radius_km: int = Field(default=10, ge=1, le=50)
    required_capabilities: List[str] = Field(default=["emergency_room"])
    triage_level: Optional[int] = Field(None, ge=1, le=5)
    emergency_type: Optional[str] = None
    language: str = Field(default="en")


class AmbulanceStatus(str, Enum):
    """Ambulance dispatch and tracking status"""
    SEARCHING = "searching"        # Finding nearest ambulance
    DISPATCHED = "dispatched"      # Ambulance assigned and en route
    EN_ROUTE = "en_route"          # Ambulance on the way
    ARRIVING = "arriving"          # Ambulance very close (< 2 mins)
    ARRIVED = "arrived"            # Ambulance has reached
    CANCELLED = "cancelled"        # Request cancelled
    UNAVAILABLE = "unavailable"    # No ambulance available


class TrafficCondition(str, Enum):
    """Traffic condition levels"""
    CLEAR = "clear"              # Free flowing
    LIGHT = "light"              # Slightly busy
    MODERATE = "moderate"        # Normal traffic
    HEAVY = "heavy"              # Congested
    SEVERE = "severe"            # Major delays/jams
    UNKNOWN = "unknown"          # Unable to determine


class AmbulanceETARequest(BaseModel):
    """Request for ambulance ETA calculation"""
    user_latitude: float = Field(..., ge=-90, le=90)
    user_longitude: float = Field(..., ge=-180, le=180)
    hospital_latitude: Optional[float] = Field(None, ge=-90, le=90)
    hospital_longitude: Optional[float] = Field(None, ge=-180, le=180)
    hospital_id: Optional[str] = None
    triage_level: int = Field(default=2, ge=1, le=5)
    emergency_type: Optional[str] = None


class AmbulanceETAResponse(BaseModel):
    """Response with ambulance ETA and tracking info"""
    # ETA Information
    eta_min_minutes: int = Field(..., ge=0, description="Minimum ETA in minutes")
    eta_max_minutes: int = Field(..., ge=0, description="Maximum ETA in minutes")
    eta_display: str = Field(..., description="Display text like '8-12 mins'")
    
    # Distance
    distance_km: float = Field(..., ge=0, description="Distance in kilometers")
    distance_display: str = Field(..., description="Display text like '3.2 km'")
    
    # Traffic & Conditions
    traffic_condition: TrafficCondition = TrafficCondition.UNKNOWN
    traffic_delay_minutes: int = Field(default=0, ge=0)
    
    # Ambulance Status
    status: AmbulanceStatus = AmbulanceStatus.SEARCHING
    ambulance_id: Optional[str] = None
    ambulance_type: str = Field(default="BLS", description="BLS/ALS/Mobile ICU")
    ambulance_phone: Optional[str] = None
    driver_name: Optional[str] = None
    
    # Source Location (ambulance station/hospital)
    source_name: str = Field(default="Nearest Station")
    source_latitude: Optional[float] = None
    source_longitude: Optional[float] = None
    
    # Confidence
    confidence: str = Field(default="medium", description="high/medium/low")
    confidence_reason: Optional[str] = None
    
    # Timestamps
    calculated_at: datetime = Field(default_factory=datetime.now)
    last_updated: Optional[datetime] = None
    
    # First Aid Tips while waiting
    first_aid_tips: List[str] = Field(default=[])
    
    # Emergency Backup
    emergency_number: str = Field(default="108")
    backup_message: str = Field(default="If condition worsens, call 108 directly")


class AmbulanceDispatchRequest(BaseModel):
    """Request to dispatch an ambulance"""
    user_latitude: float = Field(..., ge=-90, le=90)
    user_longitude: float = Field(..., ge=-180, le=180)
    user_address: Optional[str] = None
    landmark: Optional[str] = None
    patient_name: Optional[str] = None
    patient_phone: Optional[str] = None
    contact_phone: str = Field(..., description="Contact number for ambulance")
    triage_level: int = Field(default=1, ge=1, le=5)
    emergency_type: Optional[str] = None
    symptoms: Optional[str] = None
    hospital_id: Optional[str] = None
    language: str = Field(default="en")


class AmbulanceDispatchResponse(BaseModel):
    """Response after ambulance dispatch"""
    success: bool
    dispatch_id: str
    ambulance_id: Optional[str] = None
    eta: Optional[AmbulanceETAResponse] = None
    message: str
    message_hindi: Optional[str] = None
    message_marathi: Optional[str] = None
    tracking_url: Optional[str] = None
    
    # Actions for user
    actions: List[str] = Field(default=[
        "Stay calm and keep the phone line free",
        "Keep the patient comfortable",
        "Clear the pathway for ambulance entry",
        "Gather patient's ID and medical records if available"
    ])


class TriageResponse(BaseModel):
    """Complete triage assessment response"""
    # Core classification
    triage_level: int = Field(..., ge=1, le=5, description="1=Critical, 5=Self-care")
    triage_level_name: TriageLevel
    triage_color: str
    
    # Scoring
    scores: EmergencyScores
    
    # Emergency type detection
    emergency_type: Optional[str] = None  # "cardiac", "stroke", "trauma", "respiratory", "other"
    detected_conditions: List[str] = Field(default=[])
    
    # Critical recommendations
    call_108: bool = Field(default=False)
    time_sensitivity: str  # "immediate", "within_1_hour", "within_24_hours", "scheduled"
    
    # Actions
    primary_action: EmergencyAction
    secondary_actions: List[EmergencyAction] = Field(default=[])
    
    # Hospital routing
    hospitals: List[EmergencyHospital] = Field(default=[])
    nearest_capable_hospital: Optional[EmergencyHospital] = None
    
    # Medical recommendation
    specialist_recommendation: Optional[str] = None
    preliminary_assessment: str
    
    # Disclaimers (ALWAYS PRESENT)
    disclaimer: str = Field(
        default="⚠️ This AI assessment is for guidance only and does NOT replace professional medical judgment. In any emergency, CALL 108 IMMEDIATELY."
    )
    
    # SMS Alert Status
    sms_alert_sent: bool = Field(default=False, description="Whether emergency SMS was sent to family")
    sms_alert_phone: Optional[str] = Field(None, description="Phone number SMS was sent to (masked)")
    sms_alert_error: Optional[str] = Field(None, description="Error message if SMS failed")
    
    # Metadata
    assessed_at: datetime = Field(default_factory=datetime.now)
    confidence: Optional[float] = Field(
        default=None,
        description="Not provided: keyword screens have no calibrated confidence"
    )
