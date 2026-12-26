"""
Emergency rules as submitted to the December 2025 hackathon.

Kept only as the baseline for evaluation/run_eval.py. The application uses the
emergency_triage package at the repository root.
"""

from .emergency_classifier import EmergencyClassifier
from .models import EmergencyTriageRequest
from .triage_service import TriageService

__all__ = ["EmergencyClassifier", "EmergencyTriageRequest", "TriageService"]
