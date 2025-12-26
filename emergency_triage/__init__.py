"""
Emergency Triage Module
======================
Production-grade emergency risk scoring and hospital routing for HealStation AI.

This module provides:
- HEART Score for chest pain/cardiac assessment
- BE-FAST Score for stroke assessment  
- Trauma severity scoring
- 5-level ESI-like triage classification
- Emergency hospital routing via Overpass API
"""

from .models import (
    VitalSigns,
    EmergencyTriageRequest,
    HeartScore,
    BeFastScore,
    TraumaScore,
    EmergencyScores,
    TriageLevel,
    EmergencyHospital,
    TriageResponse,
    HospitalSearchRequest,
    EmergencyAction,
    # Ambulance ETA Models
    AmbulanceStatus,
    TrafficCondition,
    AmbulanceETARequest,
    AmbulanceETAResponse,
    AmbulanceDispatchRequest,
    AmbulanceDispatchResponse
)

from .constants import (
    TRIAGE_LEVELS,
    CRITICAL_KEYWORDS,
    EMERGENCY_KEYWORDS,
    URGENT_KEYWORDS,
    HEART_SCORE_CONFIG,
    BEFAST_KEYWORDS,
    TRAUMA_KEYWORDS,
    EMERGENCY_NUMBERS
)

from .triage_service import TriageService
from .emergency_classifier import EmergencyClassifier
from .hospital_routing_service import HospitalRoutingService
from .sms_alert_service import SMSAlertService, send_emergency_alert, SMSAlertResult
from .ambulance_eta_service import AmbulanceETAService, ambulance_service

__all__ = [
    # Models
    'VitalSigns',
    'EmergencyTriageRequest',
    'HeartScore',
    'BeFastScore', 
    'TraumaScore',
    'EmergencyScores',
    'TriageLevel',
    'EmergencyHospital',
    'TriageResponse',
    'HospitalSearchRequest',
    'EmergencyAction',
    
    # Constants
    'TRIAGE_LEVELS',
    'CRITICAL_KEYWORDS',
    'EMERGENCY_KEYWORDS',
    'URGENT_KEYWORDS',
    'EMERGENCY_NUMBERS',
    
    # Services
    'TriageService',
    'EmergencyClassifier',
    'HospitalRoutingService',
    'SMSAlertService',
    'send_emergency_alert',
    'SMSAlertResult',
    # Ambulance ETA
    'AmbulanceStatus',
    'TrafficCondition',
    'AmbulanceETARequest',
    'AmbulanceETAResponse',
    'AmbulanceDispatchRequest',
    'AmbulanceDispatchResponse',
    'AmbulanceETAService',
    'ambulance_service'
]
