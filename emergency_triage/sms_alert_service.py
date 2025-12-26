"""
SMS Alert Service for Emergency Notifications
=============================================
Sends auto-SMS alerts to family members when triage level is CRITICAL.
Uses Fast2SMS API for reliable delivery in India.
"""

import os
import requests
from typing import Optional, Dict, Any
from dataclasses import dataclass
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


@dataclass
class SMSAlertResult:
    """Result of SMS alert attempt"""
    success: bool
    message_id: Optional[str] = None
    error: Optional[str] = None
    provider: str = "fast2sms"


class SMSAlertService:
    """
    SMS Alert Service for emergency notifications.
    Sends emergency SMS with patient info and GPS location to family contacts.
    
    Supports:
    - Fast2SMS for real SMS delivery (requires ₹100 payment)
    - Demo mode for hackathon/testing (free, logs SMS to console)
    """
    
    # Fast2SMS API Configuration
    FAST2SMS_API_URL = "https://www.fast2sms.com/dev/bulkV2"
    
    def __init__(self, api_key: Optional[str] = None, demo_mode: Optional[bool] = None):
        """
        Initialize SMS Alert Service.
        
        Args:
            api_key: Fast2SMS API key (defaults to FAST2SMS_API_KEY env var)
            demo_mode: Enable demo mode (defaults to SMS_DEMO_MODE env var)
        """
        self.api_key = api_key or os.getenv("FAST2SMS_API_KEY")
        
        # Demo mode - set SMS_DEMO_MODE=true in .env for hackathon demos
        demo_env = os.getenv("SMS_DEMO_MODE", "false").lower()
        self.demo_mode = demo_mode if demo_mode is not None else (demo_env in ["true", "1", "yes"])
        
        if self.demo_mode:
            print("📱 [SMS ALERT] Running in DEMO MODE - SMS will be simulated (no real SMS sent)")
        elif not self.api_key:
            print("⚠️ [SMS ALERT] FAST2SMS_API_KEY not configured. SMS alerts will be disabled.")
            print("💡 [SMS ALERT] Tip: Set SMS_DEMO_MODE=true in .env for hackathon demos")
    
    def is_configured(self) -> bool:
        """Check if SMS service is properly configured (either real API or demo mode)"""
        return bool(self.api_key) or self.demo_mode
    
    def format_phone_number(self, phone: str) -> str:
        """
        Format phone number for Fast2SMS (Indian numbers).
        Removes +91, spaces, dashes, and validates format.
        
        Args:
            phone: Phone number in any format
            
        Returns:
            Cleaned 10-digit Indian mobile number
        """
        # Remove all non-digit characters
        cleaned = ''.join(filter(str.isdigit, phone))
        
        # Remove country code if present
        if cleaned.startswith('91') and len(cleaned) == 12:
            cleaned = cleaned[2:]
        elif cleaned.startswith('0') and len(cleaned) == 11:
            cleaned = cleaned[1:]
        
        return cleaned
    
    def create_emergency_message(
        self,
        patient_name: str,
        triage_level_name: str,
        emergency_type: Optional[str],
        latitude: Optional[float],
        longitude: Optional[float],
        language: str = "en",
        hospital_name: Optional[str] = None,
        hospital_address: Optional[str] = None,
        hospital_phone: Optional[str] = None
    ) -> str:
        """
        Create emergency SMS message with GPS location and hospital info.
        
        Args:
            patient_name: Name of the patient
            triage_level_name: Triage level (CRITICAL, EMERGENCY, etc.)
            emergency_type: Type of emergency (cardiac, stroke, trauma, etc.)
            latitude: GPS latitude
            longitude: GPS longitude
            language: Message language (en/hi/mr)
            hospital_name: Recommended hospital name
            hospital_address: Hospital address
            hospital_phone: Hospital contact number
            
        Returns:
            Formatted SMS message string
        """
        # Create Google Maps link if coordinates available
        if latitude and longitude:
            maps_link = f"https://maps.google.com/?q={latitude},{longitude}"
        else:
            maps_link = None
        
        # Emergency type formatting
        emergency_desc = emergency_type.title() if emergency_type else "Medical"
        
        # Hospital info formatting
        hospital_info = ""
        if hospital_name:
            hospital_info = f"\n🏥 NEAREST HOSPITAL:\n{hospital_name}"
            if hospital_address:
                hospital_info += f"\n📍 {hospital_address}"
            if hospital_phone:
                hospital_info += f"\n📞 {hospital_phone}"
        
        # Multi-language support with enhanced formatting
        if language == "hi":
            message = (
                f"🚨🚨🚨 आपातकालीन सूचना 🚨🚨🚨\n"
                f"━━━━━━━━━━━━━━━━━━━━\n"
                f"👤 मरीज: {patient_name}\n"
                f"⚠️ स्थिति: 🔴 {triage_level_name}\n"
                f"🩺 प्रकार: {emergency_desc}\n"
                f"━━━━━━━━━━━━━━━━━━━━"
            )
            if maps_link:
                message += f"\n📍 स्थान: {maps_link}"
            if hospital_name:
                message += f"\n\n🏥 निकटतम अस्पताल:\n{hospital_name}"
                if hospital_address:
                    message += f"\n📍 {hospital_address}"
                if hospital_phone:
                    message += f"\n📞 {hospital_phone}"
            message += (
                f"\n\n⚡ तुरंत कार्रवाई करें!\n"
                f"📞 आपातकालीन: 108\n"
                f"━━━━━━━━━━━━━━━━━━━━\n"
                f"🤖 HealStation AI द्वारा संचालित"
            )
        elif language == "mr":
            message = (
                f"🚨🚨🚨 आणीबाणी सूचना 🚨🚨🚨\n"
                f"━━━━━━━━━━━━━━━━━━━━\n"
                f"👤 रुग्ण: {patient_name}\n"
                f"⚠️ स्थिती: 🔴 {triage_level_name}\n"
                f"🩺 प्रकार: {emergency_desc}\n"
                f"━━━━━━━━━━━━━━━━━━━━"
            )
            if maps_link:
                message += f"\n📍 स्थान: {maps_link}"
            if hospital_name:
                message += f"\n\n🏥 जवळचे रुग्णालय:\n{hospital_name}"
                if hospital_address:
                    message += f"\n📍 {hospital_address}"
                if hospital_phone:
                    message += f"\n📞 {hospital_phone}"
            message += (
                f"\n\n⚡ लगेच कारवाई करा!\n"
                f"📞 आणीबाणी: 108\n"
                f"━━━━━━━━━━━━━━━━━━━━\n"
                f"🤖 HealStation AI द्वारे संचालित"
            )
        else:
            message = (
                f"🚨🚨🚨 EMERGENCY ALERT 🚨🚨🚨\n"
                f"━━━━━━━━━━━━━━━━━━━━━━\n"
                f"👤 Patient: {patient_name}\n"
                f"⚠️ Status: 🔴 {triage_level_name}\n"
                f"🩺 Type: {emergency_desc} Emergency\n"
                f"━━━━━━━━━━━━━━━━━━━━━━"
            )
            if maps_link:
                message += f"\n📍 LIVE LOCATION:\n{maps_link}"
            if hospital_name:
                message += f"\n\n🏥 RECOMMENDED HOSPITAL:\n{hospital_name}"
                if hospital_address:
                    message += f"\n📍 {hospital_address}"
                if hospital_phone:
                    message += f"\n📞 {hospital_phone}"
            message += (
                f"\n\n⚡ IMMEDIATE ACTION REQUIRED!\n"
                f"📞 Emergency Helpline: 108\n"
                f"━━━━━━━━━━━━━━━━━━━━━━\n"
                f"🤖 Powered by HealStation AI"
            )
        
        return message
    
    def send_emergency_sms(
        self,
        family_phone: str,
        patient_name: str,
        triage_level_name: str,
        emergency_type: Optional[str] = None,
        latitude: Optional[float] = None,
        longitude: Optional[float] = None,
        language: str = "en",
        hospital_name: Optional[str] = None,
        hospital_address: Optional[str] = None,
        hospital_phone: Optional[str] = None
    ) -> SMSAlertResult:
        """
        Send emergency SMS alert to family member.
        
        Args:
            family_phone: Family member's phone number
            patient_name: Name of the patient
            triage_level_name: Triage level (CRITICAL, EMERGENCY, etc.)
            emergency_type: Type of emergency (cardiac, stroke, trauma, etc.)
            latitude: GPS latitude for location
            longitude: GPS longitude for location
            language: Message language (en/hi/mr)
            hospital_name: Recommended hospital name
            hospital_address: Hospital address
            hospital_phone: Hospital contact number
            
        Returns:
            SMSAlertResult with success status and details
        """
        if not self.is_configured():
            return SMSAlertResult(
                success=False,
                error="SMS service not configured. Set FAST2SMS_API_KEY environment variable."
            )
        
        # Format phone number
        formatted_phone = self.format_phone_number(family_phone)
        
        # Validate phone number
        if len(formatted_phone) != 10:
            return SMSAlertResult(
                success=False,
                error=f"Invalid phone number format. Expected 10 digits, got {len(formatted_phone)}."
            )
        
        # Create message
        message = self.create_emergency_message(
            patient_name=patient_name,
            triage_level_name=triage_level_name,
            emergency_type=emergency_type,
            latitude=latitude,
            longitude=longitude,
            language=language,
            hospital_name=hospital_name,
            hospital_address=hospital_address,
            hospital_phone=hospital_phone
        )
        
        # DEMO MODE - Simulate SMS for hackathon demos
        if self.demo_mode:
            print(f"\n{'='*60}")
            print(f"📱 [SMS DEMO] Emergency SMS would be sent to: {formatted_phone[:4]}****{formatted_phone[-2:]}")
            print(f"{'='*60}")
            print(f"📨 Message Content:")
            print(f"{'-'*60}")
            print(message)
            print(f"{'='*60}")
            print(f"✅ [SMS DEMO] Demo mode - SMS simulated successfully!")
            print(f"💡 To send real SMS, pay ₹100 on Fast2SMS and set SMS_DEMO_MODE=false\n")
            
            return SMSAlertResult(
                success=True,
                message_id="DEMO_MODE_" + formatted_phone[-4:],
                provider="demo"
            )
        
        try:
            print(f"📱 [SMS ALERT] Sending emergency SMS to {formatted_phone[:4]}****{formatted_phone[-2:]}")
            
            # Send via Fast2SMS Quick SMS route
            response = requests.post(
                self.FAST2SMS_API_URL,
                json={
                    "route": "q",  # Quick SMS route (no DLT required)
                    "message": message,
                    "language": "unicode",  # Support for Hindi/Marathi characters
                    "flash": 0,
                    "numbers": formatted_phone
                },
                headers={
                    "authorization": self.api_key,
                    "Content-Type": "application/json"
                },
                timeout=30
            )
            
            result = response.json()
            
            if result.get("return"):
                print(f"✅ [SMS ALERT] Successfully sent to {formatted_phone[:4]}****{formatted_phone[-2:]}")
                return SMSAlertResult(
                    success=True,
                    message_id=result.get("request_id", "sent"),
                    provider="fast2sms"
                )
            else:
                error_msg = result.get("message", "Unknown error from Fast2SMS")
                print(f"❌ [SMS ALERT] Failed: {error_msg}")
                return SMSAlertResult(
                    success=False,
                    error=error_msg
                )
                
        except requests.exceptions.Timeout:
            print("❌ [SMS ALERT] Timeout - Fast2SMS API not responding")
            return SMSAlertResult(
                success=False,
                error="SMS service timeout. Please try again."
            )
        except requests.exceptions.RequestException as e:
            print(f"❌ [SMS ALERT] Network error: {str(e)}")
            return SMSAlertResult(
                success=False,
                error=f"Network error: {str(e)}"
            )
        except Exception as e:
            print(f"❌ [SMS ALERT] Unexpected error: {str(e)}")
            return SMSAlertResult(
                success=False,
                error=f"Unexpected error: {str(e)}"
            )
    
    def send_multiple_alerts(
        self,
        phone_numbers: list,
        patient_name: str,
        triage_level_name: str,
        emergency_type: Optional[str] = None,
        latitude: Optional[float] = None,
        longitude: Optional[float] = None,
        language: str = "en"
    ) -> Dict[str, SMSAlertResult]:
        """
        Send emergency SMS to multiple family contacts.
        
        Args:
            phone_numbers: List of family phone numbers
            patient_name: Name of the patient
            triage_level_name: Triage level
            emergency_type: Type of emergency
            latitude: GPS latitude
            longitude: GPS longitude
            language: Message language
            
        Returns:
            Dictionary mapping phone numbers to their SMSAlertResult
        """
        results = {}
        
        for phone in phone_numbers:
            results[phone] = self.send_emergency_sms(
                family_phone=phone,
                patient_name=patient_name,
                triage_level_name=triage_level_name,
                emergency_type=emergency_type,
                latitude=latitude,
                longitude=longitude,
                language=language
            )
        
        return results


# Singleton instance for easy import
sms_alert_service = SMSAlertService()


def send_emergency_alert(
    family_phone: str,
    patient_name: str,
    triage_level_name: str,
    emergency_type: Optional[str] = None,
    latitude: Optional[float] = None,
    longitude: Optional[float] = None,
    language: str = "en",
    hospital_name: Optional[str] = None,
    hospital_address: Optional[str] = None,
    hospital_phone: Optional[str] = None
) -> SMSAlertResult:
    """
    Convenience function to send emergency SMS alert.
    
    This is the main function to call from other modules.
    
    Args:
        family_phone: Family member's phone number (Indian mobile)
        patient_name: Name of the patient
        triage_level_name: Triage level (CRITICAL, EMERGENCY, etc.)
        emergency_type: Type of emergency (cardiac, stroke, trauma, etc.)
        latitude: GPS latitude for location sharing
        longitude: GPS longitude for location sharing
        language: Message language (en/hi/mr)
        hospital_name: Recommended hospital name
        hospital_address: Hospital address
        hospital_phone: Hospital contact number
        
    Returns:
        SMSAlertResult with success status
        
    Example:
        >>> result = send_emergency_alert(
        ...     family_phone="+919876543210",
        ...     patient_name="John Doe",
        ...     triage_level_name="CRITICAL",
        ...     emergency_type="cardiac",
        ...     latitude=19.0760,
        ...     longitude=72.8777,
        ...     hospital_name="City Hospital",
        ...     hospital_address="123 Main St"
        ... )
        >>> if result.success:
        ...     print("SMS sent successfully!")
    """
    return sms_alert_service.send_emergency_sms(
        family_phone=family_phone,
        patient_name=patient_name,
        triage_level_name=triage_level_name,
        emergency_type=emergency_type,
        latitude=latitude,
        longitude=longitude,
        language=language,
        hospital_name=hospital_name,
        hospital_address=hospital_address,
        hospital_phone=hospital_phone
    )
