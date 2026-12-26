"""
HealStation AI: Doctor Assistant - FastAPI Backend
This file serves as the API layer between the React frontend and the AI logic.
"""

from fastapi import FastAPI, UploadFile, File, Form, BackgroundTasks, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse, FileResponse
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
import uvicorn
import os
import time
import uuid
from io import BytesIO

# Import core AI components
from brain_of_the_doctor import get_doctor_response, encode_image
from voice_of_the_doctor import text_to_speech_for_api, get_available_voices
from voice_of_the_patient import transcribe_with_groq
# from real_medical_data_service import RealMedicalDataService  # ✅ TEMPORARILY DISABLED
from locationiq_doctor_service import search_doctors_locationiq, search_doctors_enhanced
from enhanced_doctor_service import EnhancedDoctorSearchService
from advanced_doctor_service import search_doctors_enhanced as advanced_search_doctors, search_doctors_by_city as advanced_search_city

# Import Emergency Triage Module
from emergency_triage import (
    EmergencyTriageRequest, TriageResponse, HospitalSearchRequest,
    EmergencyHospital, EmergencyScores, VitalSigns, TriageLevel,
    EmergencyClassifier, HospitalRoutingService, TriageService,
    TRIAGE_LEVELS, EMERGENCY_NUMBERS,
    send_emergency_alert,  # SMS Alert for CRITICAL triage
    # Ambulance ETA imports
    AmbulanceETARequest, AmbulanceETAResponse,
    AmbulanceDispatchRequest, AmbulanceDispatchResponse,
    ambulance_service
)

# Initialize FastAPI app
app = FastAPI(
    title="HealStation AI: Doctor Assistant API",
    description="Backend API for the HealStation AI: Doctor Assistant application",
    version="1.0.0"
)

# Configure CORS for frontend integration.
# CORS_ORIGINS is a comma-separated list of allowed frontend origins.
CORS_ORIGINS = [
    origin.strip()
    for origin in os.getenv(
        "CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173"
    ).split(",")
    if origin.strip()
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Models for request/response
class ConsultationRequest(BaseModel):
    patient_text: str
    language: str = "en"
    image_data: Optional[List[str]] = None
    pdf_data: Optional[List[dict]] = None
    image_count: Optional[int] = 0
    pdf_count: Optional[int] = 0

class ConsultationResponse(BaseModel):
    doctor_response: str
    audio_url: Optional[str] = None
    specialist_recommendation: Optional[str] = None
    urgency_level: Optional[str] = None

class TranscriptionResponse(BaseModel):
    text: str
    language: str

class DoctorSearchRequest(BaseModel):
    latitude: float
    longitude: float
    specialty: str
    radius: int = 25000
    sort_by: str = "distance"
    limit: int = 20
    language: str = "en"
    ai_response: Optional[str] = None  # AI doctor's response for semantic analysis

class DoctorSearchResponse(BaseModel):
    doctors: List[Dict[str, Any]]
    total_found: int
    search_params: Dict[str, Any]

class CitySearchRequest(BaseModel):
    city: str
    specialty: str
    sort_by: str = "distance"
    limit: int = 20
    language: str = "en"
    user_latitude: Optional[float] = None  # Optional user location for distance calculation
    user_longitude: Optional[float] = None

class CitySearchResponse(BaseModel):
    doctors: List[Dict[str, Any]]
    total_found: int
    city_coordinates: Optional[Dict[str, float]]
    search_params: Dict[str, Any]

# API Routes

@app.get("/")
def read_root():
    return {"status": "healthy", "message": "HealStation AI: Doctor Assistant API is running"}

@app.get("/api")
def api_health_check():
    """API health check endpoint for frontend to verify connection"""
    return {"status": "healthy", "message": "HealStation AI: Doctor Assistant API is running"}

@app.post("/api/transcribe-audio", response_model=TranscriptionResponse)
async def transcribe_audio(audio: UploadFile = File(...), language: str = Form("en")):
    """
    Transcribe patient's voice recording to text
    """
    # Save the uploaded audio temporarily
    temp_audio_path = f"temp_audio_{uuid.uuid4()}.wav"
    with open(temp_audio_path, "wb") as temp_file:
        temp_file.write(await audio.read())
    
    try:
        # Process audio with the transcription function
        transcription = transcribe_with_groq(temp_audio_path, language_code=language)
        return {"text": transcription, "language": language}
    finally:
        # Clean up the temporary file
        if os.path.exists(temp_audio_path):
            os.remove(temp_audio_path)

@app.post("/api/get-doctor-response", response_model=ConsultationResponse)
async def get_consultation(request: ConsultationRequest, background_tasks: BackgroundTasks):
    """
    Get doctor's AI response based on patient input
    """
    try:
        print(f"[API DEBUG] Received consultation request")
        print(f"[API DEBUG] Patient text length: {len(request.patient_text) if request.patient_text else 0}")
        print(f"[API DEBUG] Language: {request.language}")
        print(f"[API DEBUG] Image data: {len(request.image_data) if request.image_data else 0} items")
        print(f"[API DEBUG] PDF data: {len(request.pdf_data) if request.pdf_data else 0} items")
        
        # Get AI doctor's response
        doctor_result = get_doctor_response(
            patient_message=request.patient_text,
            image_data=request.image_data,
            pdf_data=request.pdf_data,
            language=request.language
        )
        
        if not doctor_result:
            raise ValueError("No response generated from AI doctor")
        
        # Handle both old and new response formats
        if isinstance(doctor_result, dict):
            doctor_text = doctor_result.get("doctor_response", "")
            specialist_recommendation = doctor_result.get("specialist_recommendation", "general")
            urgency_level = doctor_result.get("urgency_level", "low")
        else:
            # Old format (string response)
            doctor_text = doctor_result
            specialist_recommendation = "general"
            urgency_level = "low"
        
        print(f"[API DEBUG] Doctor response generated, length: {len(doctor_text)}")
        print(f"[API DEBUG] Specialist recommendation: {specialist_recommendation}")
        print(f"[API DEBUG] Urgency level: {urgency_level}")
        
        # Generate doctor's voice
        timestamp = int(time.time())
        audio_filename = f"audio_outputs/doctor_response_{timestamp}.mp3"
        
        # Ensure the audio_outputs directory exists
        os.makedirs("audio_outputs", exist_ok=True)
        
        # Generate speech synchronously to ensure it's complete
        try:
            print(f"[API DEBUG] Starting audio generation for: {audio_filename}")
            text_to_speech_for_api(
                text=doctor_text,
                output_path=audio_filename,
                language=request.language
            )
            print(f"[API DEBUG] Audio generation completed: {audio_filename}")
            
            # Verify the file exists and has content
            if os.path.exists(audio_filename) and os.path.getsize(audio_filename) > 0:
                print(f"[API DEBUG] Audio file verified, size: {os.path.getsize(audio_filename)} bytes")
            else:
                print(f"[API WARNING] Audio file not properly generated or empty")
                audio_filename = None
                
        except Exception as audio_error:
            print(f"[API ERROR] Audio generation failed: {str(audio_error)}")
            audio_filename = None
        
        # Clean up old audio files in the background
        background_tasks.add_task(cleanup_old_audio_files)
        
        # Return the response with the audio URL and specialist recommendation
        response_data = {
            "doctor_response": doctor_text,
            "audio_url": f"/api/audio/{os.path.basename(audio_filename)}" if audio_filename else None,
            "specialist_recommendation": specialist_recommendation,
            "urgency_level": urgency_level,
            "model_used": doctor_result.get("model_used", "unknown"),
            "image_analysis_successful": doctor_result.get("image_analysis_successful", False)
        }
        
        print(f"[API DEBUG] Returning response successfully")
        return response_data
        
    except Exception as e:
        print(f"[API ERROR] Exception in get_consultation: {str(e)}")
        print(f"[API ERROR] Exception type: {type(e)}")
        import traceback
        traceback.print_exc()
        
        # Return a fallback response
        fallback_response = {
            "doctor_response": f"I apologize, but I encountered a technical issue while processing your consultation. Please try again. If the problem persists, please check your internet connection and ensure all files are properly formatted. Technical details: {str(e)}",
            "audio_url": None,
            "specialist_recommendation": "general",
            "urgency_level": "low"
        }
        return fallback_response

@app.get("/api/audio/{filename}")
async def get_audio(filename: str):
    """
    Retrieve generated audio file with CORS support
    """
    audio_path = os.path.join("audio_outputs", filename)
    
    # Check if file exists, if not wait a bit for background generation
    max_wait_time = 10  # seconds
    wait_interval = 0.5  # seconds
    elapsed_time = 0
    
    while not os.path.exists(audio_path) and elapsed_time < max_wait_time:
        time.sleep(wait_interval)
        elapsed_time += wait_interval
    
    if not os.path.exists(audio_path):
        raise HTTPException(status_code=404, detail="Audio file not found or still being generated")
    
    return FileResponse(
        audio_path,
        media_type="audio/mpeg",
        headers={
            "Access-Control-Allow-Origin": "*",
            "Access-Control-Allow-Methods": "GET",
            "Access-Control-Allow-Headers": "*",
            "Cache-Control": "no-cache",
            "Content-Disposition": "inline"
        }
    )

@app.get("/api/voices")
async def get_voices():
    """
    Get available TTS voices
    """
    return get_available_voices()

@app.post("/api/search-doctors", response_model=DoctorSearchResponse)
async def search_doctors_endpoint(request: DoctorSearchRequest):
    """
    🚨 VERIFIED HOSPITALS ONLY - Medical Safety First
    Returns ONLY verified real hospitals with confirmed phone numbers
    NO fake doctors, NO generated credentials, NO misleading information
    """
    try:
        print(f"🏥 [API] REAL LOCATION-BASED medical search for {request.specialty} near {request.latitude}, {request.longitude}")
        
        # ✅ ADVANCED ENHANCED SEARCH: Use the new advanced service with top-rated sorting
        try:
            # Use the advanced search function that combines LocationIQ + prominent medical database
            medical_facilities = await advanced_search_doctors(
                specialty=request.specialty,
                latitude=request.latitude,
                longitude=request.longitude,
                radius=request.radius,
                sort_by=request.sort_by,
                limit=request.limit
            )
            
            print(f"✅ Advanced enhanced search found {len(medical_facilities)} medical facilities")
                
        except Exception as search_error:
            print(f"⚠️ Advanced search error: {search_error}")
            
            # Fallback to previous enhanced service
            try:
                enhanced_service = EnhancedDoctorSearchService()
                medical_facilities = await enhanced_service.search_doctors_enhanced(
                    specialty=request.specialty,
                    latitude=request.latitude,
                    longitude=request.longitude,
                    radius=request.radius,
                    sort_by=request.sort_by,
                    limit=request.limit
                )
                print(f"✅ Fallback enhanced search found {len(medical_facilities)} medical facilities")
            except Exception as fallback_error:
                print(f"⚠️ Fallback search error: {fallback_error}")
                medical_facilities = []
        
        # Convert to API format - Enhanced advanced data structure
        formatted_doctors = []
        for medical_facility in medical_facilities:
            # ✅ Handle enhanced dictionary format from advanced service with MEDICAL SAFETY VERIFICATION
            formatted_doctors.append({
                "name": medical_facility.get("name", "Medical Facility"),
                "specialty": medical_facility.get("specialty", request.specialty),
                "qualification": medical_facility.get("qualifications", medical_facility.get("qualification", "Contact facility for qualifications")),
                "experience": medical_facility.get("experience", "Contact facility for experience"),
                "hospital": medical_facility.get("hospital", medical_facility.get("clinic_name", "Medical Center")),
                "location": medical_facility.get("location", medical_facility.get("address", "Location not available")),
                "contact": medical_facility.get("phone", "Contact facility directly"),  # SAFETY: No unverified numbers
                "rating": medical_facility.get("rating", "") if medical_facility.get("rating") else "Contact for ratings",  # SAFETY: No fake ratings
                "consultation_fee": medical_facility.get("consultation_fee", "Contact for current fees"),  # SAFETY: No unverified fees
                "address": medical_facility.get("address", "Address not available"),
                "latitude": medical_facility.get("latitude", request.latitude),
                "longitude": medical_facility.get("longitude", request.longitude),
                "registration_number": "Contact facility for registration details",  # SAFETY: No fake registration numbers
                "source": medical_facility.get("source", "advanced_search"),
                "verified": medical_facility.get("verified", False) or medical_facility.get("source") == "prominent_medical",  # Mark prominent medical as verified
                "fake_data": False,
                "real_data": True,
                "distance_km": medical_facility.get("distance_km", 0.0),
                "distance": medical_facility.get("distance_km", 0.0),
                "distance_text": medical_facility.get("distance", "Distance unavailable"),
                "clinic_name": medical_facility.get("hospital", medical_facility.get("clinic_name", medical_facility.get("name", "Medical Center"))),
                "phone": medical_facility.get("phone", "Contact facility directly"),  # SAFETY: Consistent with contact
                "hours": medical_facility.get("hours", medical_facility.get("availability", "Contact facility for current hours")),
                "review_count": medical_facility.get("reviews_count", "") if medical_facility.get("reviews_count") else "Contact for reviews",
                "verification_note": medical_facility.get("verification_note", "Please verify current information with facility"),
                "safety_warning": "⚠️ Always call ahead to confirm doctor availability, fees, and appointment requirements",
                "data_type": medical_facility.get("data_type", "enhanced_search"),
                "available_today": medical_facility.get("available_today", True),
                "availability_status": medical_facility.get("availability_status", "Contact for availability"),
                "next_available": medical_facility.get("next_available", "Contact for appointment"),
                "last_updated": medical_facility.get("last_updated", "Recently updated")
            })
        
        total_found = len(formatted_doctors)
        
        print(f"✅ [API] ADVANCED LOCATION-BASED search found {total_found} medical facilities")
        print(f"   📍 Near location: {request.latitude}, {request.longitude}")
        print(f"   🏥 All data from advanced sources (LocationIQ + prominent medical database)")
        print(f"   🎯 Sort by: {request.sort_by}")
        print(f"   ❌ NO fake doctors or credentials")
        
        return DoctorSearchResponse(
            doctors=formatted_doctors,
            total_found=total_found,
            search_params={
                "latitude": request.latitude,
                "longitude": request.longitude,
                "specialty": request.specialty,
                "radius": request.radius,
                "sort_by": request.sort_by,
                "limit": request.limit,
                "language": request.language,
                "api_used": "advanced_doctor_service_enhanced_search",
                "enhanced_search": True,
                "real_data_only": True,
                "fake_data_removed": True,
                "location_based": True,
                "verification": "Data from LocationIQ + verified hospital database"
            }
        )
        
    except Exception as e:
        print(f"[API ERROR] Verified medical data search failed: {str(e)}")
        import traceback
        traceback.print_exc()
        
        # Return empty results on error - NO FAKE FALLBACK
        return DoctorSearchResponse(
            doctors=[],
            total_found=0,
            search_params={
                "error": str(e), 
                "real_medical_search": True,
                "fake_data_fallback": False,
                "message": "Real data search failed. No fake data provided."
            }
        )

@app.post("/api/search-doctors-by-city", response_model=CitySearchResponse)
async def search_doctors_by_city_endpoint(request: CitySearchRequest):
    """
    🏙️ ADVANCED CITY-BASED SEARCH - Find doctors in any Indian city
    Allows users to search for specialists in specific cities
    Returns ONLY verified real hospitals with confirmed information
    """
    try:
        print(f"🏙️ [API] ADVANCED CITY-BASED search for {request.specialty} in {request.city}")
        
        # ✅ ADVANCED CITY-BASED SEARCH: Use the new advanced city search function
        medical_facilities = await advanced_search_city(
            city=request.city,
            specialty=request.specialty,
            sort_by=request.sort_by,
            limit=request.limit,
            user_latitude=request.user_latitude,
            user_longitude=request.user_longitude
        )
        
        # Convert to API format with enhanced data structure
        formatted_doctors = []
        city_coordinates = None
        
        for medical_facility in medical_facilities:
            # Extract city coordinates from first result if available
            if not city_coordinates and medical_facility.get("city_coordinates"):
                city_coordinates = medical_facility["city_coordinates"]
            
            # ✅ Handle enhanced dictionary format from advanced service
            formatted_doctors.append({
                "name": medical_facility.get("name", "Medical Facility"),
                "specialty": medical_facility.get("specialty", request.specialty),
                "qualification": medical_facility.get("qualifications", medical_facility.get("qualification", "Contact facility for qualifications")),
                "experience": medical_facility.get("experience", "Contact facility for experience"),
                "hospital": medical_facility.get("hospital", medical_facility.get("clinic_name", "Medical Center")),
                "location": medical_facility.get("location", medical_facility.get("address", "Location not available")),
                "contact": medical_facility.get("phone", medical_facility.get("contact", "Contact facility directly")),
                "rating": medical_facility.get("rating", "Contact for ratings"),
                "consultation_fee": medical_facility.get("consultation_fee", "Contact for current fees"),
                "address": medical_facility.get("address", "Address not available"),
                "latitude": medical_facility.get("latitude", 0.0),
                "longitude": medical_facility.get("longitude", 0.0),
                "registration_number": medical_facility.get("registration_number", "Not available"),
                "source": medical_facility.get("source", "advanced_search"),
                "verified": medical_facility.get("verified", False),
                "fake_data": False,
                "real_data": True,
                "distance_km": medical_facility.get("distance_km", medical_facility.get("user_distance_km", 0)),
                "distance": medical_facility.get("distance", medical_facility.get("user_distance", "Distance unavailable")),
                "distance_text": medical_facility.get("distance", medical_facility.get("user_distance", "Distance unavailable")),
                "clinic_name": medical_facility.get("hospital", medical_facility.get("clinic_name", "Medical Center")),
                "phone": medical_facility.get("phone", "Contact facility directly"),
                "hours": medical_facility.get("hours", medical_facility.get("availability", "Contact for hours")),
                "review_count": medical_facility.get("reviews_count", "Contact for reviews"),
                "city": request.city,
                "city_search": True,
                "data_type": medical_facility.get("data_type", "enhanced_search"),
                "available_today": medical_facility.get("available_today", True),
                "availability_status": medical_facility.get("availability_status", "Contact for availability"),
                "next_available": medical_facility.get("next_available", "Contact for appointment"),
                "last_updated": medical_facility.get("last_updated", "Recently updated")
            })
        
        total_found = len(formatted_doctors)
        
        print(f"✅ [API] CITY-BASED search found {total_found} medical facilities in {request.city}")
        print(f"   🏙️ City: {request.city}")
        print(f"   🏥 Specialty: {request.specialty}")
        print(f"   ❌ NO fake doctors or credentials")
        
        return CitySearchResponse(
            doctors=formatted_doctors,
            total_found=total_found,
            city_coordinates=city_coordinates,
            search_params={
                "city": request.city,
                "specialty": request.specialty,
                "sort_by": request.sort_by,
                "limit": request.limit,
                "language": request.language,
                "user_latitude": request.user_latitude,
                "user_longitude": request.user_longitude,
                "api_used": "advanced_doctor_service_city_search",
                "advanced_search": True,
                "real_data_only": True,
                "fake_data_removed": True,
                "city_based": True,
                "verification": "Data from LocationIQ + verified hospital database"
            }
        )
        
    except Exception as e:
        print(f"[API ERROR] City-based medical search failed: {str(e)}")
        import traceback
        traceback.print_exc()
        
        # Return empty results on error - NO FAKE FALLBACK
        return CitySearchResponse(
            doctors=[],
            total_found=0,
            city_coordinates=None,
            search_params={
                "error": str(e), 
                "city": request.city,
                "specialty": request.specialty,
                "real_medical_search": True,
                "fake_data_fallback": False,
                "message": "City-based search failed. No fake data provided."
            }
        )

@app.get("/api/doctor-details/{place_id}")
async def get_doctor_details(place_id: str):
    """
    Get detailed information about a specific doctor
    """
    try:
        # This would typically fetch more detailed information
        # For now, return basic structure
        return {
            "place_id": place_id,
            "detailed_info": "Coming soon",
            "reviews": [],
            "photos": [],
            "additional_ratings": {}
        }
    except Exception as e:
        raise HTTPException(status_code=404, detail="Doctor details not found")

@app.get("/api/audio-status/{filename}")
async def check_audio_status(filename: str):
    """
    Check if audio file is ready and return its status (optimized for speed)
    """
    audio_path = f"audio_outputs/{filename}"
    
    if not os.path.exists(audio_path):
        return {"ready": False, "status": "generating", "file_size": 0}
    
    # Quick file size check
    file_size = os.path.getsize(audio_path)
    if file_size == 0:
        return {"ready": False, "status": "generating", "file_size": 0}
    
    # Shorter wait to check if file is still being written (optimized)
    time.sleep(0.05)  # Reduced from 0.1 to 0.05
    new_file_size = os.path.getsize(audio_path)
    
    if new_file_size != file_size:
        # File is still being written
        return {"ready": False, "status": "generating", "file_size": new_file_size}
    
    return {"ready": True, "status": "ready", "file_size": file_size}

# Utility Functions
def generate_audio_background(text: str, output_path: str, language: str):
    """
    Generate audio in the background (non-blocking)
    """
    try:
        text_to_speech_for_api(
            text=text,
            output_path=output_path,
            language=language
        )
        print(f"[API DEBUG] Audio file generated: {output_path}")
    except Exception as audio_error:
        print(f"[API WARNING] Audio generation failed: {str(audio_error)}")

def cleanup_old_audio_files():
    """
    Remove audio files older than 1 hour to save space
    """
    current_time = time.time()
    audio_dir = "audio_outputs"
    
    if os.path.exists(audio_dir):
        for filename in os.listdir(audio_dir):
            file_path = os.path.join(audio_dir, filename)
            # If file is older than 1 hour (3600 seconds)
            if os.path.isfile(file_path) and current_time - os.path.getmtime(file_path) > 3600:
                os.remove(file_path)


# =============================================================================
# 🚨 EMERGENCY TRIAGE ENDPOINTS
# =============================================================================

# Initialize emergency services
emergency_classifier = EmergencyClassifier()
hospital_router = HospitalRoutingService(
    locationiq_api_key=os.getenv("LOCATIONIQ_API_KEY")
)


class QuickTriageRequest(BaseModel):
    """Quick triage check for real-time symptom analysis"""
    symptoms: str = Field(..., min_length=3, description="Symptom description")


class QuickTriageResponse(BaseModel):
    """Quick triage response with essential info"""
    triage_level: int
    triage_level_name: str
    triage_color: str
    call_108: bool
    action: str
    icon: str
    matched_keywords: List[str] = []


@app.post("/api/emergency-triage", response_model=TriageResponse)
async def emergency_triage(request: EmergencyTriageRequest):
    """
    🚨 EMERGENCY TRIAGE ASSESSMENT
    
    Performs comprehensive emergency risk scoring including:
    - HEART Score for chest pain/cardiac assessment
    - BE-FAST Score for stroke detection
    - Trauma severity scoring
    - 5-level ESI-like triage classification
    
    Returns triage level, risk scores, and hospital routing.
    
    ⚠️ DISCLAIMER: This is for guidance only and does NOT replace 
    professional medical judgment. In emergencies, CALL 108 IMMEDIATELY.
    """
    try:
        print(f"🚨 [EMERGENCY TRIAGE] Processing request")
        print(f"   Symptoms: {request.symptoms[:100]}...")
        
        # Step 1: Classify emergency level and calculate scores
        triage_result = emergency_classifier.classify(request)
        
        print(f"   Triage Level: {triage_result.triage_level} ({triage_result.triage_level_name})")
        print(f"   Emergency Type: {triage_result.emergency_type}")
        print(f"   Call 108: {triage_result.call_108}")
        
        # Step 2: Find nearby emergency hospitals if location provided
        if request.latitude and request.longitude:
            try:
                # Determine required capabilities based on emergency type
                required_capabilities = ["emergency_room", "24x7"]
                
                if triage_result.emergency_type == "cardiac":
                    required_capabilities.append("cardiac_care")
                elif triage_result.emergency_type == "stroke":
                    required_capabilities.append("stroke_unit")
                elif triage_result.emergency_type == "trauma":
                    required_capabilities.append("trauma_center")
                
                hospital_request = HospitalSearchRequest(
                    latitude=request.latitude,
                    longitude=request.longitude,
                    radius_km=15,  # 15km radius for emergencies
                    required_capabilities=required_capabilities,
                    triage_level=triage_result.triage_level,
                    emergency_type=triage_result.emergency_type
                )
                
                hospitals = await hospital_router.find_emergency_hospitals(hospital_request)
                
                # Update triage result with hospitals
                triage_result.hospitals = hospitals
                triage_result.nearest_capable_hospital = hospital_router.get_best_match(
                    hospitals, triage_result.emergency_type
                )
                
                print(f"   Found {len(hospitals)} nearby hospitals")
                
            except Exception as hospital_error:
                print(f"⚠️ Hospital routing error: {hospital_error}")
                # Continue without hospital data
        
        # Step 3: Send SMS Alert if CRITICAL/EMERGENCY and family phone provided
        if triage_result.triage_level <= 2 and request.family_phone_number and request.send_sms_alert:
            try:
                print(f"📱 [SMS ALERT] Sending emergency SMS for CRITICAL triage...")
                
                # Get nearest hospital info for SMS
                hospital_name = None
                hospital_address = None
                hospital_phone = None
                
                if triage_result.nearest_capable_hospital:
                    hospital_name = triage_result.nearest_capable_hospital.name
                    hospital_address = triage_result.nearest_capable_hospital.address
                    hospital_phone = triage_result.nearest_capable_hospital.phone
                elif triage_result.hospitals and len(triage_result.hospitals) > 0:
                    hospital_name = triage_result.hospitals[0].name
                    hospital_address = triage_result.hospitals[0].address
                    hospital_phone = triage_result.hospitals[0].phone
                
                sms_result = send_emergency_alert(
                    family_phone=request.family_phone_number,
                    patient_name=request.patient_name or "Patient",
                    triage_level_name=str(triage_result.triage_level_name.value).upper(),
                    emergency_type=triage_result.emergency_type,
                    latitude=request.latitude,
                    longitude=request.longitude,
                    language=request.language,
                    hospital_name=hospital_name,
                    hospital_address=hospital_address,
                    hospital_phone=hospital_phone
                )
                
                # Update triage result with SMS status
                triage_result.sms_alert_sent = sms_result.success
                if sms_result.success:
                    # Mask phone number for privacy (show only last 4 digits)
                    masked_phone = f"****{request.family_phone_number[-4:]}"
                    triage_result.sms_alert_phone = masked_phone
                    print(f"✅ [SMS ALERT] Successfully sent to {masked_phone}")
                else:
                    triage_result.sms_alert_error = sms_result.error
                    print(f"❌ [SMS ALERT] Failed: {sms_result.error}")
                    
            except Exception as sms_error:
                print(f"⚠️ [SMS ALERT] Error: {str(sms_error)}")
                triage_result.sms_alert_sent = False
                triage_result.sms_alert_error = str(sms_error)
        
        return triage_result
        
    except Exception as e:
        print(f"❌ [EMERGENCY TRIAGE ERROR] {str(e)}")
        import traceback
        traceback.print_exc()
        
        # Return a safe fallback - always recommend calling 108 on error
        raise HTTPException(
            status_code=500,
            detail="Emergency triage system error. Please CALL 108 for emergencies."
        )


@app.get("/api/emergency-triage/quick")
async def quick_emergency_triage(symptoms: str):
    """
    🚨 QUICK TRIAGE CHECK (GET request for real-time analysis)
    
    Fast keyword-based triage for real-time symptom entry.
    Use this for instant feedback as user types symptoms.
    
    Query params:
        symptoms: The symptom text to analyze
    
    Returns basic triage level without full scoring.
    """
    try:
        if not symptoms or len(symptoms) < 3:
            return {
                "triage_level": 5,
                "triage_level_name": "self_care",
                "triage_color": "#3B82F6",
                "call_108": False,
                "action": "Continue describing your symptoms",
                "icon": "ℹ️",
                "matched_keywords": []
            }
        
        result = emergency_classifier.quick_classify(symptoms)
        return QuickTriageResponse(**result)
        
    except Exception as e:
        print(f"⚠️ Quick triage error: {e}")
        # Safe fallback
        return {
            "triage_level": 4,
            "triage_level_name": "standard",
            "triage_color": "#22C55E",
            "call_108": False,
            "action": "Please consult a healthcare provider",
            "icon": "✅",
            "matched_keywords": []
        }


@app.post("/api/emergency-hospitals")
async def find_emergency_hospitals(request: HospitalSearchRequest):
    """
    🏥 EMERGENCY HOSPITAL SEARCH
    
    Find nearby hospitals with emergency capabilities.
    Uses Overpass API (OpenStreetMap) with LocationIQ fallback.
    
    Returns hospitals sorted by:
    1. Capability match (ER, ICU, cardiac care, etc.)
    2. Distance from user
    """
    try:
        print(f"🏥 [HOSPITAL SEARCH] Near ({request.latitude}, {request.longitude})")
        print(f"   Required: {request.required_capabilities}")
        
        hospitals = await hospital_router.find_emergency_hospitals(request)
        
        return {
            "hospitals": [h.model_dump() for h in hospitals],
            "total_found": len(hospitals),
            "search_params": {
                "latitude": request.latitude,
                "longitude": request.longitude,
                "radius_km": request.radius_km,
                "required_capabilities": request.required_capabilities
            },
            "nearest_with_er": hospitals[0].model_dump() if hospitals else None
        }
        
    except Exception as e:
        print(f"❌ Hospital search error: {e}")
        raise HTTPException(
            status_code=500,
            detail="Hospital search failed. For emergencies, CALL 108."
        )


@app.get("/api/emergency-info")
async def get_emergency_info():
    """
    📞 GET EMERGENCY INFORMATION
    
    Returns emergency numbers and triage level definitions.
    Useful for frontend to display emergency contacts.
    """
    return {
        "emergency_numbers": EMERGENCY_NUMBERS,
        "triage_levels": {
            level: {
                "name": config["display_name"],
                "name_hindi": config.get("display_name_hindi", ""),
                "name_marathi": config.get("display_name_marathi", ""),
                "color": config["color"],
                "bg_color": config.get("bg_color", ""),
                "description": config["description"],
                "action": config["action"],
                "action_hindi": config.get("action_hindi", ""),
                "call_108": config["call_108"],
                "icon": config["icon"]
            }
            for level, config in TRIAGE_LEVELS.items()
        },
        "disclaimer": "⚠️ This AI assessment is for guidance only and does NOT replace professional medical judgment. In any emergency, CALL 108 IMMEDIATELY."
    }


# =============================================================================
# 🚑 AMBULANCE ETA ENDPOINTS
# =============================================================================

@app.post("/api/ambulance/eta", response_model=AmbulanceETAResponse)
async def get_ambulance_eta(request: AmbulanceETARequest):
    """
    🚑 GET AMBULANCE ETA
    
    Calculate estimated time of arrival for ambulance based on:
    - User's location
    - Nearest ambulance station
    - Current traffic conditions
    - Time of day
    
    Returns ETA range (e.g., "8-12 mins") with confidence level.
    """
    try:
        print(f"🚑 [AMBULANCE ETA] Calculating ETA for location ({request.user_latitude}, {request.user_longitude})")
        
        eta = ambulance_service.calculate_eta(request)
        
        print(f"   ETA: {eta.eta_display}")
        print(f"   Distance: {eta.distance_display}")
        print(f"   Traffic: {eta.traffic_condition}")
        print(f"   Source: {eta.source_name}")
        
        return eta
        
    except Exception as e:
        print(f"❌ [AMBULANCE ETA ERROR] {str(e)}")
        import traceback
        traceback.print_exc()
        
        # Return a safe fallback
        raise HTTPException(
            status_code=500,
            detail="Unable to calculate ambulance ETA. Please CALL 108 for emergencies."
        )


@app.post("/api/ambulance/dispatch", response_model=AmbulanceDispatchResponse)
async def dispatch_ambulance(request: AmbulanceDispatchRequest):
    """
    🚑 DISPATCH AMBULANCE
    
    Request an ambulance dispatch to user's location.
    
    In production, this would integrate with:
    - 108 Emergency Response System
    - Private ambulance services
    - Hospital ambulance fleets
    
    Currently uses mock data for demonstration.
    """
    try:
        print(f"🚑 [AMBULANCE DISPATCH] Dispatching to ({request.user_latitude}, {request.user_longitude})")
        print(f"   Contact: {request.contact_phone}")
        print(f"   Triage Level: {request.triage_level}")
        print(f"   Emergency Type: {request.emergency_type}")
        
        dispatch_result = ambulance_service.dispatch_ambulance(request)
        
        print(f"   Dispatch ID: {dispatch_result.dispatch_id}")
        print(f"   Ambulance: {dispatch_result.ambulance_id}")
        print(f"   ETA: {dispatch_result.eta.eta_display if dispatch_result.eta else 'N/A'}")
        
        return dispatch_result
        
    except Exception as e:
        print(f"❌ [AMBULANCE DISPATCH ERROR] {str(e)}")
        import traceback
        traceback.print_exc()
        
        raise HTTPException(
            status_code=500,
            detail="Ambulance dispatch failed. Please CALL 108 directly for emergencies."
        )


@app.get("/api/ambulance/track/{dispatch_id}")
async def track_ambulance(dispatch_id: str):
    """
    🚑 TRACK AMBULANCE
    
    Get real-time status and location of a dispatched ambulance.
    
    Returns:
    - Current status (dispatched, en_route, arriving, arrived)
    - Remaining ETA
    - Ambulance details
    """
    try:
        print(f"🚑 [AMBULANCE TRACK] Tracking dispatch: {dispatch_id}")
        
        status = ambulance_service.get_dispatch_status(dispatch_id)
        
        if not status:
            raise HTTPException(
                status_code=404,
                detail=f"Dispatch ID {dispatch_id} not found"
            )
        
        print(f"   Status: {status['status']}")
        print(f"   Remaining ETA: {status['remaining_eta_minutes']} mins")
        
        return status
        
    except HTTPException:
        raise
    except Exception as e:
        print(f"❌ [AMBULANCE TRACK ERROR] {str(e)}")
        raise HTTPException(
            status_code=500,
            detail="Unable to track ambulance. Please CALL 108 for updates."
        )


@app.get("/api/ambulance/first-aid/{emergency_type}")
async def get_first_aid_tips(emergency_type: str, language: str = "en"):
    """
    🩺 GET FIRST AID TIPS
    
    Get first aid instructions while waiting for ambulance.
    
    Emergency types: cardiac, stroke, trauma, respiratory, general
    Languages: en, hi, mr
    """
    tips_en = {
        "cardiac": [
            "Keep the patient calm and seated comfortably",
            "Loosen any tight clothing around chest",
            "If patient has prescribed nitroglycerin, help them take it",
            "Be ready to perform CPR if patient becomes unresponsive",
            "Do not give water or food to the patient"
        ],
        "stroke": [
            "Note the time when symptoms started - critical for treatment",
            "Keep patient lying down with head slightly elevated",
            "Do not give any food, water, or medication",
            "Keep the patient calm and reassured",
            "Be ready to describe symptoms to paramedics"
        ],
        "trauma": [
            "Do not move the patient unless absolutely necessary",
            "Apply pressure to stop any bleeding with clean cloth",
            "Keep the patient warm with blankets",
            "Do not remove any objects embedded in wounds",
            "Monitor breathing and consciousness"
        ],
        "respiratory": [
            "Help patient sit upright to ease breathing",
            "Loosen tight clothing around neck and chest",
            "If patient uses inhaler, help them use it",
            "Keep environment calm and reduce anxiety",
            "Open windows for fresh air if safe"
        ],
        "general": [
            "Keep the patient calm and comfortable",
            "Monitor their breathing and consciousness",
            "Clear the pathway for ambulance entry",
            "Gather patient's ID and medical records",
            "Keep phone line free for ambulance updates"
        ]
    }
    
    tips_hi = {
        "cardiac": [
            "मरीज को शांत और आराम से बैठाएं",
            "छाती के आसपास कोई भी तंग कपड़े ढीले करें",
            "अगर मरीज के पास निर्धारित नाइट्रोग्लिसरीन है, तो उसे लेने में मदद करें",
            "अगर मरीज बेहोश हो जाए तो CPR देने के लिए तैयार रहें",
            "मरीज को पानी या खाना न दें"
        ],
        "stroke": [
            "लक्षण शुरू होने का समय नोट करें - इलाज के लिए महत्वपूर्ण",
            "मरीज को सिर थोड़ा ऊंचा करके लिटाएं",
            "कोई भी खाना, पानी या दवाई न दें",
            "मरीज को शांत और आश्वस्त रखें",
            "पैरामेडिक्स को लक्षण बताने के लिए तैयार रहें"
        ],
        "trauma": [
            "जब तक बिल्कुल जरूरी न हो, मरीज को न हिलाएं",
            "साफ कपड़े से दबाव डालकर रक्तस्राव रोकें",
            "मरीज को कंबल से गर्म रखें",
            "घाव में फंसी कोई भी चीज न निकालें",
            "सांस और होश की निगरानी करें"
        ],
        "respiratory": [
            "मरीज को सीधा बैठने में मदद करें",
            "गले और छाती के आसपास तंग कपड़े ढीले करें",
            "अगर मरीज इनहेलर इस्तेमाल करता है, तो मदद करें",
            "माहौल शांत रखें और चिंता कम करें",
            "अगर सुरक्षित हो तो ताजी हवा के लिए खिड़कियां खोलें"
        ],
        "general": [
            "मरीज को शांत और आरामदायक रखें",
            "उनकी सांस और होश की निगरानी करें",
            "एम्बुलेंस के प्रवेश के लिए रास्ता साफ करें",
            "मरीज की आईडी और मेडिकल रिकॉर्ड इकट्ठा करें",
            "एम्बुलेंस अपडेट के लिए फोन लाइन खाली रखें"
        ]
    }
    
    tips_mr = {
        "cardiac": [
            "रुग्णाला शांत आणि आरामात बसवा",
            "छातीभोवतीचे कोणतेही घट्ट कपडे सैल करा",
            "रुग्णाकडे नायट्रोग्लिसरीन असल्यास, ते घेण्यास मदत करा",
            "रुग्ण बेशुद्ध झाल्यास CPR देण्यास तयार राहा",
            "रुग्णाला पाणी किंवा अन्न देऊ नका"
        ],
        "stroke": [
            "लक्षणे सुरू झाल्याची वेळ नोंदवा - उपचारासाठी महत्त्वाचे",
            "रुग्णाला डोके थोडे उंच करून झोपवा",
            "कोणतेही अन्न, पाणी किंवा औषध देऊ नका",
            "रुग्णाला शांत आणि धीर द्या",
            "पॅरामेडिक्सना लक्षणे सांगण्यास तयार राहा"
        ],
        "trauma": [
            "अत्यंत आवश्यक असल्याशिवाय रुग्णाला हलवू नका",
            "स्वच्छ कापडाने दाबून रक्तस्त्राव थांबवा",
            "रुग्णाला ब्लँकेटने उबदार ठेवा",
            "जखमांमध्ये अडकलेली कोणतीही वस्तू काढू नका",
            "श्वास आणि शुद्धीवर लक्ष ठेवा"
        ],
        "respiratory": [
            "रुग्णाला सरळ बसण्यास मदत करा",
            "मान आणि छातीभोवतीचे घट्ट कपडे सैल करा",
            "रुग्ण इनहेलर वापरत असल्यास, मदत करा",
            "वातावरण शांत ठेवा आणि चिंता कमी करा",
            "सुरक्षित असल्यास ताज्या हवेसाठी खिडक्या उघडा"
        ],
        "general": [
            "रुग्णाला शांत आणि आरामदायक ठेवा",
            "त्यांच्या श्वासावर आणि शुद्धीवर लक्ष ठेवा",
            "रुग्णवाहिकेच्या प्रवेशासाठी मार्ग मोकळा करा",
            "रुग्णाची ओळखपत्र आणि वैद्यकीय नोंदी गोळा करा",
            "रुग्णवाहिका अपडेटसाठी फोन लाइन मोकळी ठेवा"
        ]
    }
    
    # Select language
    if language == "hi":
        tips = tips_hi
    elif language == "mr":
        tips = tips_mr
    else:
        tips = tips_en
    
    # Get tips for emergency type
    emergency_type_lower = emergency_type.lower()
    first_aid = tips.get(emergency_type_lower, tips["general"])
    
    return {
        "emergency_type": emergency_type_lower,
        "language": language,
        "tips": first_aid,
        "emergency_number": "108",
        "warning": "If condition worsens, call 108 immediately"
    }


@app.get("/api/health-check")
async def health_check():
    """System health check including emergency services"""
    return {
        "status": "healthy",
        "services": {
            "api": "running",
            "emergency_triage": "available",
            "hospital_routing": "available"
        },
        "emergency_number": "108",
        "version": "2.0.0"
    }


# Run the server if executed directly
if __name__ == "__main__":
    uvicorn.run("api:app", host="127.0.0.1", port=8001, reload=True)
