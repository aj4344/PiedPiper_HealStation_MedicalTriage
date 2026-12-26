"""
Emergency Triage Module
======================
Deterministic red-flag screen for HealStation AI (guidance only, not a diagnosis):
- keyword screen (whole words, negation aware, English/Hindi/Marathi/Hinglish)
- cardiac, stroke (BE-FAST signs) and trauma warning-sign screens
- vital-sign thresholds
- five-level triage result

The hospital, SMS and ambulance services are imported on first use, so the
classifier itself needs only pydantic.
"""

from importlib import import_module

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

# Loaded on first access (PEP 562): these modules are not needed for offline
# classification, and some of them import aiohttp or requests.
_LAZY_IMPORTS = {
    'HospitalRoutingService': '.hospital_routing_service',
    'SMSAlertService': '.sms_alert_service',
    'send_emergency_alert': '.sms_alert_service',
    'SMSAlertResult': '.sms_alert_service',
    'AmbulanceETAService': '.ambulance_eta_service',
    'ambulance_service': '.ambulance_eta_service',
}


def __getattr__(name):
    module_name = _LAZY_IMPORTS.get(name)
    if module_name is None:
        raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
    value = getattr(import_module(module_name, __name__), name)
    globals()[name] = value
    return value


def __dir__():
    return sorted(set(globals()) | set(_LAZY_IMPORTS))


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
