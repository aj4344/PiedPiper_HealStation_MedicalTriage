# 🩺 HealStation AI: Doctor Assistant

> **AI-Powered Medical Consultation System with Voice, Vision, and Location-Based Doctor Recommendations**

A comprehensive multimodal AI medical consultation platform that combines Groq's advanced LLM technology with real-time doctor discovery, voice interaction, and medical document analysis.

[![Python](https://img.shields.io/badge/Python-3.10+-blue.svg)](https://www.python.org/)
[![React](https://img.shields.io/badge/React-19.1.0-61DAFB.svg)](https://reactjs.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.110.0-009688.svg)](https://fastapi.tiangolo.com/)
[![Groq](https://img.shields.io/badge/Groq-LLM-orange.svg)](https://groq.com/)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)

---

## Architecture

```mermaid
flowchart LR
    subgraph Frontend["React Frontend (Vite, :5173)"]
        UI["App.jsx + UI Components"]
        Upload["Voice / Text / Image / PDF Input"]
    end

    subgraph Backend["FastAPI Backend (Python, :8001)"]
        API["api.py Endpoints"]
        Brain["brain_of_the_doctor.py"]
        STT["voice_of_the_patient.py (Whisper)"]
        TTS["voice_of_the_doctor.py (Edge-TTS/gTTS)"]
        Search["advanced_doctor_service.py + locationiq_doctor_service.py"]
        Triage["emergency_triage/*"]
    end

    subgraph External["External Services"]
        Groq["Groq API (LLM + STT)"]
        Loc["LocationIQ + OpenStreetMap"]
    end

    UI --> Upload
    Upload --> API
    API --> Brain
    API --> STT
    API --> TTS
    API --> Search
    API --> Triage
    Brain --> Groq
    STT --> Groq
    Search --> Loc
    Triage --> Loc
```

---

## Prerequisites

- Python 3.10 or newer
- Node.js 18 or newer
- npm (or pnpm/yarn)
- Groq API key (required)
- LocationIQ API key (required for doctor and hospital search)

---

## Installation

### **Step 1: Clone Repository**

```bash
git clone git@github.com:aj4344/HealStation-AI-Doctor-Assistant.git

# Navigate into the project directory
cd HealStation-AI-Doctor-Assistant
```

---

### **Step 2: Backend Setup (Python)**

#### **Option A: Windows**
```cmd
# Create virtual environment
py -m venv .venv

# Activate virtual environment
.venv\Scripts\activate

# Upgrade pip
py -m pip install --upgrade pip

# Install dependencies
py -m pip install -r requirements.txt
```

#### **Option B: macOS/Linux**
```bash
# Create virtual environment
python3 -m venv .venv

# Activate virtual environment
source .venv/bin/activate

# Upgrade pip
pip install --upgrade pip

# Install dependencies
pip install -r requirements.txt
```

**⚠️ Troubleshooting PyAudio (Windows):**
If `PyAudio` installation fails:
```cmd
# Install precompiled wheel
pip install pipwin
pipwin install pyaudio
```

---

### **Step 3: Configure Environment Variables**

#### **Copy the example file:**
```bash
# Windows
copy .env.example .env

# macOS/Linux
cp .env.example .env
```

#### **Edit `.env` file and add your API keys:**

Open `.env` in any text editor and replace placeholders:

```env
# REQUIRED: Get from https://console.groq.com/keys
GROQ_API_KEY=gsk_your_actual_groq_api_key_here

# REQUIRED: Get from https://locationiq.com/
LOCATIONIQ_API_KEY=pk.ece_your_actual_locationiq_key_here
```

#### **🔑 How to Get API Keys:**

<details>
<summary><b>📍 Groq API Key (Free - REQUIRED)</b></summary>

1. Visit [console.groq.com](https://console.groq.com/keys)
2. Sign up with Google/GitHub (no credit card needed)
3. Click **"Create API Key"**
4. Copy the key (starts with `gsk_`)
5. Paste into `.env` file

**Free Tier:**
- 30 requests/minute
- Llama-4-Scout, Llama-3.3, Whisper models
- Sufficient for development and testing

</details>

<details>
<summary><b>🗺️ LocationIQ API Key (Free - REQUIRED)</b></summary>

1. Visit [locationiq.com](https://locationiq.com/)
2. Click **"Get Free API Access"**
3. Sign up (no credit card required)
4. Go to **Dashboard** → Copy your API key (starts with `pk.ece`)
5. Paste into `.env` file

**Free Tier:**
- 5,000 requests/day (150,000/month)
- OpenStreetMap data
- Worldwide coverage

</details>

---

### **Step 4: Frontend Setup (React + Vite)**

```bash
# Navigate to frontend directory
cd frontend

# Install dependencies (choose one)
npm install          # Using npm (recommended)
# or
pnpm install         # Using pnpm (faster)
# or
yarn install         # Using yarn

# Return to project root
cd ..
```

---

## ▶️ Running the Application

### **Method 1: Manual Start (Recommended for Development)**

You need **TWO terminal windows** running simultaneously:

#### **Terminal 1️⃣ - Start Backend (Python/FastAPI)**

```bash
# Make sure virtual environment is activated
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate

# Start FastAPI server
py api.py           # Windows
# or
python3 api.py      # macOS/Linux

# You should see:
# INFO:     Uvicorn running on http://127.0.0.1:8001
# INFO:     Application startup complete.
```

**Backend will be accessible at:** `http://127.0.0.1:8001`

**Test backend:**
```bash
# In a new terminal
curl http://127.0.0.1:8001/
# Should return: {"message":"Welcome to HealStation AI: Doctor Assistant API"}
```

#### **Terminal 2️⃣ - Start Frontend (React/Vite)**

```bash
# Navigate to frontend
cd frontend

# Start Vite dev server
npm run dev         # Using npm

# You should see:
# VITE v7.0.0  ready in XXX ms
# ➜  Local:   http://localhost:5173/
# ➜  Network: use --host to expose
```

**Frontend will be accessible at:** `http://localhost:5173`

**Open in browser:**
```
http://localhost:5173
```

---

### **Method 2: Optional Local Automation (User-Created)**

This repository currently does not include committed startup batch scripts.

If you want one-command startup on Windows, create your own local script (for example `start_all.bat`) and run backend + frontend commands from this README.

---

## ✅ Verification Checklist

After starting both servers, verify everything works:

- [ ] **Backend Running**: Visit `http://127.0.0.1:8001` → See welcome message
- [ ] **Frontend Running**: Visit `http://localhost:5173` → See app interface
- [ ] **API Connection**: Check browser console → No CORS errors
- [ ] **Environment Variables**: Backend logs don't show "API key missing"
- [ ] **Groq API**: Try voice recording → Transcription works
- [ ] **LocationIQ API**: Click "Find Doctors" → Results appear

---

## 🎯 First-Time Usage

### **Test the Application:**

1. **Select Language:** Choose English, Hindi (हिंदी), or Marathi (मराठी)
2. **Accept Disclaimer:** Read and accept the medical disclaimer
3. **Record Symptoms:** Click microphone and describe symptoms (or type)
4. **Upload Files (Optional):** Add medical images/PDFs
5. **Get Diagnosis:** Click "Get Triage Assessment"
6. **View Results:** See AI analysis with urgency level
7. **Find Doctors:** Click "Find Nearby Doctors & Hospitals"
8. **Check Ayushman Bharat:** Test health insurance eligibility

### **Sample Test Data:**

**Test Case 1: High Urgency**
```
Symptoms: "Severe chest pain, shortness of breath, sweating, I'm 52 years old"
Expected: HIGH urgency banner, Cardiologist recommendation
```

**Test Case 2: Medium Urgency**
```
Symptoms: "Persistent fever for 3 days, cough, body aches"
Expected: MEDIUM urgency, General Physician recommendation
```

**Test Case 3: Low Urgency**
```
Symptoms: "Minor skin rash on arm, no pain, started yesterday"
Expected: LOW urgency, Dermatologist recommendation
```

---

## 🛑 Stopping the Application

### **Method 1: Terminal**
- Press `Ctrl+C` in each terminal window
- Type `deactivate` to exit Python virtual environment

### **Method 2: Task Manager (Windows)**
```cmd
# Kill backend
taskkill /F /IM python.exe

# Kill frontend
taskkill /F /IM node.exe
```

### **Method 3: Activity Monitor (Mac)**
- Open Activity Monitor
- Search for "python" and "node"
- Force quit both processes

---

## 🔧 Development Commands

### **Backend Commands**
```bash
# Activate virtual environment
.venv\Scripts\activate  # Windows
source .venv/bin/activate  # Unix

# Install new package
pip install package-name
pip freeze > requirements.txt  # Update requirements

# Run with auto-reload
uvicorn api:app --reload --port 8001

# Check Python version
py --version
```

### **Frontend Commands**
```bash
cd frontend

# Development server
npm run dev

# Production build
npm run build

# Preview production build
npm run preview

# Lint code
npm run lint

# Install new package
npm install package-name
```

---

## 📦 Project Structure

```
HealStation-AI-Doctor-Assistant/
│
├── 📄 api.py                    # FastAPI backend server (port 8001)
├── 🧠 brain_of_the_doctor.py    # Core AI medical logic
├── 🎤 voice_of_the_patient.py   # Speech-to-text (Groq Whisper)
├── 🔊 voice_of_the_doctor.py    # Text-to-speech (Edge-TTS)
│
├── 🏥 Doctor Search Services
│   ├── advanced_doctor_service.py     # Primary search (1000+ hospitals)
│   ├── locationiq_doctor_service.py   # LocationIQ integration
│   └── enhanced_doctor_service.py     # Fallback service
│
├── 📦 Configuration
│   ├── .env.example             # Environment variables template
│   ├── .gitignore               # Git ignore rules
│   ├── requirements.txt         # Python dependencies
│   └── README.md                # This file
│
├── 🎨 frontend/                 # React + Vite application
│   ├── src/
│   │   ├── App.jsx              # Main React component (2770 lines)
│   │   ├── components/          # Reusable UI components
│   │   │   ├── DoctorRecommendations.jsx
│   │   │   ├── LocationPermission.jsx
│   │   │   └── ui/
│   │   │       ├── AboutSection.jsx
│   │   │       ├── AyushmanBharatCard.jsx
│   │   │       ├── DisclaimerModal.jsx
│   │   │       └── BuyMeCoffeeSection.jsx
│   │   ├── styles/              # Theme and breakpoints
│   │   └── constants/           # Translations
│   │
│   ├── package.json             # Node dependencies
│   └── vite.config.js           # Vite configuration
│
└── 📄 VIDEO_SCRIPT_HACKATHON.md # Demo video script
```

---

## 🔑 API Keys Setup

### 1. Groq API (Required - FREE)

**Get Your Key:**
1. Visit [console.groq.com](https://console.groq.com/keys)
2. Sign up for free account
3. Generate API key
4. Add to `.env`: `GROQ_API_KEY=gsk_...`

**What Groq Powers:**
- ✅ Medical consultation (Llama-4-Scout-17B multimodal)
- ✅ Text analysis (Llama-3.3-70B)
- ✅ Voice transcription (Whisper-Large-V3)

**Free Tier:**
- 30 requests/minute
- Sufficient for testing and development

### 2. LocationIQ API (Required for Doctor Search - FREE)

**Get Your Key:**
1. Visit [locationiq.com](https://locationiq.com/)
2. Sign up (no credit card required)
3. Get API key from dashboard
4. Add to `.env`: `LOCATIONIQ_API_KEY=pk.ece...`

**What LocationIQ Powers:**
- ✅ Real medical facility discovery
- ✅ Hospital/clinic location data
- ✅ Distance calculations
- ✅ OpenStreetMap integration

**Free Tier:**
- 5,000 requests/day (150,000/month)
- No payment method required
- Worldwide coverage

---

## 📊 API Endpoints

### Backend API (Port 8001)

#### 1. Core Health Endpoints
```
GET /
GET /api
GET /api/health-check
```

#### 2. Voice Transcription Endpoint
```
POST /api/transcribe-audio
Content-Type: multipart/form-data

Form fields:
  - audio: file (required)
  - language: en|hi|mr (optional, default: en)

Response:
{
  "text": "transcribed text",
  "language": "en"
}
```

#### 3. AI Consultation Endpoint
```
POST /api/get-doctor-response
Content-Type: application/json

Body:
{
  "patient_text": "string (required)",
  "language": "en|hi|mr",
  "image_data": ["base64_image_1", "base64_image_2"],
  "pdf_data": [{"name": "report.pdf", "data": "base64_pdf"}],
  "image_count": 0,
  "pdf_count": 0
}

Response:
{
  "doctor_response": "string",
  "audio_url": "/api/audio/doctor_response_<timestamp>.mp3",
  "specialist_recommendation": "cardiologist",
  "urgency_level": "low|medium|high"
}
```

#### 4. Audio Playback / Status Endpoints
```
GET /api/audio/{filename}        # streams MP3
GET /api/audio-status/{filename} # { ready, status, file_size }
GET /api/voices                  # supported TTS voices by language
```

#### 5. Doctor Discovery Endpoints
```
POST /api/search-doctors
Content-Type: application/json

Body:
{
  "latitude": 18.5204,
  "longitude": 73.8567,
  "specialty": "cardiologist",
  "radius": 25000,
  "sort_by": "distance|rating|reviews|availability|experience",
  "limit": 20,
  "language": "en",
  "ai_response": "optional diagnosis text"
}
```

```
POST /api/search-doctors-by-city
Content-Type: application/json

Body:
{
  "city": "Mumbai",
  "specialty": "dermatologist",
  "sort_by": "distance|rating|reviews|availability|experience",
  "limit": 20,
  "language": "en",
  "user_latitude": 18.5204,
  "user_longitude": 73.8567
}
```

```
GET /api/doctor-details/{place_id}
```

#### 6. Emergency Triage Endpoints
```
POST /api/emergency-triage
Content-Type: application/json

Body:
{
  "symptoms": "string (required)",
  "age": 52,
  "gender": "male|female|other",
  "vital_signs": {
    "blood_pressure_systolic": 140,
    "blood_pressure_diastolic": 90,
    "heart_rate": 98,
    "temperature_celsius": 38.2,
    "oxygen_saturation": 95,
    "respiratory_rate": 20
  },
  "medical_history": ["diabetes", "hypertension"],
  "symptom_duration": "2 hours",
  "language": "en|hi|mr",
  "latitude": 18.5204,
  "longitude": 73.8567,
  "ai_analysis": "optional prior AI analysis"
}
```

```
GET /api/emergency-triage/quick?symptoms=...
POST /api/emergency-hospitals
GET /api/emergency-info
```

---

## 🧩 Complete Code Reference (Function and Module Index)

This section is generated from the current source code and is the most accurate technical reference in this repository.

### Backend (Python) - Files, Classes, and Functions

#### `api.py` (FastAPI entrypoint)
- Pydantic request/response models:
  - `ConsultationRequest`, `ConsultationResponse`, `TranscriptionResponse`
  - `DoctorSearchRequest`, `DoctorSearchResponse`
  - `CitySearchRequest`, `CitySearchResponse`
  - `QuickTriageRequest`, `QuickTriageResponse`
- HTTP route handlers:
  - `read_root()` -> `GET /`
  - `api_health_check()` -> `GET /api`
  - `transcribe_audio(...)` -> `POST /api/transcribe-audio`
  - `get_consultation(...)` -> `POST /api/get-doctor-response`
  - `get_audio(filename)` -> `GET /api/audio/{filename}`
  - `get_voices()` -> `GET /api/voices`
  - `search_doctors_endpoint(request)` -> `POST /api/search-doctors`
  - `search_doctors_by_city_endpoint(request)` -> `POST /api/search-doctors-by-city`
  - `get_doctor_details(place_id)` -> `GET /api/doctor-details/{place_id}`
  - `check_audio_status(filename)` -> `GET /api/audio-status/{filename}`
  - `emergency_triage(request)` -> `POST /api/emergency-triage`
  - `quick_emergency_triage(symptoms)` -> `GET /api/emergency-triage/quick`
  - `find_emergency_hospitals(request)` -> `POST /api/emergency-hospitals`
  - `get_emergency_info()` -> `GET /api/emergency-info`
  - `health_check()` -> `GET /api/health-check`
- Utility functions:
  - `generate_audio_background(text, output_path, language)`
  - `cleanup_old_audio_files()`

#### `brain_of_the_doctor.py` (primary AI consultation logic)
- Prompt and model utilities:
  - `get_system_prompt(language_code="en")`
- AI generation functions:
  - `get_doctor_advice_multimodal(patient_input, image_data_list=None, pdf_data_list=None, language="en")`
  - `get_doctor_advice_text_only(patient_input, language="en")`
- Post-processing and compatibility:
  - `extract_specialist_recommendation(doctor_response)`
  - `get_doctor_response(patient_message, image_data=None, pdf_data=None, language="en")`
  - `encode_image(image_path)`

#### `voice_of_the_patient.py` (speech-to-text)
- `improve_transcription(text, language_code="en")`
  - Corrects common Marathi/Hindi misheard words and cleans noisy text.
- `transcribe_with_groq(audio_path, language_code="en")`
  - Uses Groq Whisper (`whisper-large-v3`) with language-specific prompt hints.

#### `voice_of_the_doctor.py` (text-to-speech)
- Text cleaning and TTS core:
  - `clean_text_for_audio(text, language="en")`
  - `_main_tts(text, output_filepath, lang='en')`
  - `_text_to_speech_core(text, output_filepath, lang='en')`
- Public TTS helpers:
  - `generate_doctor_voice(...)`
  - `speak_as_doctor(...)`
  - `get_doctor_voice_for_ui(...)`
  - `text_to_speech_for_api(text, output_path, language="en")`
  - `get_available_voices()`
- Legacy wrappers retained for compatibility:
  - `generate_speech(...)`, `text_to_speech_with_gtts(...)`, `text_to_speech_with_gtts_old(...)`

#### `advanced_doctor_service.py` (primary doctor search implementation)
- Class: `AdvancedDoctorSearchService`
- Key methods:
  - `_calculate_distance(...)`, `_calculate_distance_km(...)`
  - `_determine_city(...)`
  - `_get_prominent_doctors(...)`
  - `_is_available_today(...)`
  - `_get_verified_rating(...)`, `_get_verified_reviews_count(...)`
  - `_get_verified_hours()`, `_get_verified_availability()`
  - `search_doctors_enhanced(...)`
  - `_apply_advanced_sorting(doctors, sort_by)`
  - `search_doctors_by_city(...)`
  - `_geocode_city(city)`
- Module-level async wrappers:
  - `search_doctors_enhanced(...)`
  - `search_doctors_by_city(...)`
  - `test_advanced_search()`

#### `locationiq_doctor_service.py` (LocationIQ / OpenStreetMap integration)
- Class: `LocationIQDoctorService`
- Key methods:
  - `_get_viewbox(...)`, `_calculate_distance(...)`
  - `_is_valid_medical_facility(place_name, address)`
  - `_get_local_area_name(...)`
  - `_filter_by_distance(...)`
  - `_build_search_strategies(...)`
  - `_format_doctor_result(...)`
  - `search_doctors_by_category(...)`
  - `search_doctors(...)`
  - `_determine_city(...)`
  - `_get_real_doctors_for_city(...)`
  - `search_doctors_enhanced(...)`
- Module-level async wrappers:
  - `search_doctors_locationiq(...)`
  - `search_doctors_enhanced(...)`
  - `test_real_data_search()`, `test_locationiq_service()`

#### `enhanced_doctor_service.py` (older combined search layer)
- Class: `EnhancedDoctorSearchService`
- Methods:
  - `_calculate_distance(...)`
  - `_determine_city(...)`
  - `_get_prominent_doctors(...)`
  - `search_doctors_enhanced(...)`
- Module-level wrappers:
  - `search_doctors_enhanced(...)`, `test_enhanced_search()`

#### `emergency_triage/` package

- `constants.py`
  - Defines `TRIAGE_LEVELS`, keyword sets (`CRITICAL_KEYWORDS`, `EMERGENCY_KEYWORDS`, `URGENT_KEYWORDS`), HEART/BE-FAST/TRAUMA configs, vital thresholds, emergency numbers, specialist mapping, and hospital capability requirements.

- `models.py`
  - Pydantic models and enums:
    - `TriageLevel`, `VitalSigns`, `EmergencyTriageRequest`
    - `HeartScore`, `BeFastScore`, `TraumaScore`, `EmergencyScores`
    - `EmergencyHospital`, `EmergencyAction`, `HospitalSearchRequest`, `TriageResponse`

- `triage_service.py`
  - Class: `TriageService`
  - Scoring methods:
    - `calculate_all_scores(...)`
    - `calculate_heart_score(...)`
    - `calculate_befast_score(...)`
    - `calculate_trauma_score(...)`
    - `quick_keyword_check(symptoms)`
  - Internal helpers:
    - `_compile_patterns()`, `_assess_vital_signs(vitals)`, `_check_respiratory_concern(symptoms)`

- `emergency_classifier.py`
  - Class: `EmergencyClassifier`
  - Main APIs:
    - `classify(request)`
    - `quick_classify(symptoms)`
  - Internal decision helpers:
    - `_score_to_level(scores)`
    - `_determine_emergency_type(...)`
    - `_detect_conditions(...)`
    - `_determine_time_sensitivity(level)`
    - `_generate_primary_action(...)`
    - `_generate_secondary_actions(...)`
    - `_get_specialist_recommendation(emergency_type)`
    - `_generate_assessment(...)`
    - `_calculate_confidence(...)`

- `hospital_routing_service.py`
  - Class: `HospitalRoutingService`
  - Multi-source routing methods:
    - `find_emergency_hospitals(request)`
    - `_search_overpass(...)`
    - `_parse_overpass_response(...)`
    - `_build_address_from_tags(tags)`
    - `_search_locationiq(...)`
    - `_get_static_hospitals(...)`
    - `_score_and_sort(...)`
    - `_haversine(...)`
    - `get_nearest_hospital(hospitals)`
    - `get_best_match(hospitals, emergency_type)`

#### Utility and test scripts (backend)
- `test_emergency_triage.py` - end-to-end tests for scoring, classification, vitals, and hospital routing.
- `test_sorting_fix.py` - validates sorting modes (`distance`, `rating`, `reviews`, city-based).
- `get_groq_models.py` - fetches model list from Groq API and prints recommended env values.
- `quick_test.py` - quick smoke test of prominent doctor list in `EnhancedDoctorSearchService`.
- `debug_groq_simple.py` - API connectivity and model sanity checks.
- `debug_vision_detailed.py` - focused vision-model debugging with image payload tests.
- `brain_of_the_doctor_fixed.py` - alternate/legacy AI pipeline retained for reference/debug workflows.

---

### Frontend (React) - Files, Components, and Key Functions

#### Core app files
- `frontend/src/main.jsx`
  - React root bootstrap; renders `<App />` in `StrictMode`.
- `frontend/src/App.jsx` (main app orchestrator)
  - Internal components: `DiagnosisLoading`, `AudioPlayer`.
  - Major handlers/functions:
    - `checkApiConnection()`
    - `handleLanguageSelect(...)`, `handleDisclaimerAccept()`
    - `startRecording()`, `stopRecording()`, `toggleRecording()`
    - `transcribeAudio(audioBlob)`
    - `handleFileUpload(...)`, `removeFile(index)`
    - `pollAudioStatus(filename, maxAttempts)`
    - `handleSubmit()`
    - `resetConsultation()`
    - `handleLocationGranted(location)`, `handleLocationDenied()`
    - `handleFindDoctors()`
    - `copyToClipboard(text)`, `downloadAudio(...)`, `downloadTranscription()`

#### Shared component folder: `frontend/src/components/`
- `ConsultationPanel.jsx`
  - Export: `ConsultationPanel`
  - Functions: `handleRecordingComplete(...)`, `handleImageUpload(...)`, `handleSubmit(...)`, `toggleAudio()`, `handleAudioEnded()`.
- `DoctorRecommendations.jsx`
  - Export: default `DoctorRecommendations`
  - Functions: `searchDoctors()`, `searchDoctorsByCity()`, `handleFilterChange(...)`, `renderStars(...)`, `getDirections(...)`, `callDoctor(...)`, `visitWebsite(...)`.
- `LocationPermission.jsx`
  - Export: default `LocationPermission`
  - Functions: `requestLocation()`, `handleDeny()`, `handleSearchByCity()`.
- `Header.jsx` -> export `Header`
- `Footer.jsx` -> export `Footer`
- `Sidebar.jsx` -> export `Sidebar`
- `LoadingSpinner.jsx` -> export `LoadingSpinner`
- `GlowCard.jsx` -> export default `GlowCard`
- `TestComponent.jsx` -> export default `TestComponent`

#### UI component folder: `frontend/src/components/ui/`
- `EmergencyButton.jsx`
  - Exports: `EmergencyButton`, `FloatingEmergencyButton`, default export.
  - Integrates `EmergencyTriage` modal and one-tap 108 call action.
- `EmergencyTriage.jsx`
  - Exports: `EmergencyTriage`, default export.
  - Core functions: `requestLocation(...)`, `toggleQuickSymptom(...)`, `performTriage(...)`, `openDirections(hospital)`.
  - Calls: `/api/emergency-triage`, `/api/emergency-triage/quick`.
- `DisclaimerModal.jsx` - user consent modal for medical/legal/privacy terms.
- `AboutSection.jsx` - project overview/about modal.
- `AyushmanBharatCard.jsx`
  - Eligibility checker UI with `handleInputChange(...)`, `checkEligibility(...)`, `generateBeneficiaryID()`.
- `BuyMeCoffeeSection.jsx`
  - Support modal with payment UI and `generateUPILink()`.
- `DiagnosisLoading.jsx` - enhanced loading overlay animations.
- `EnhancedAudioRecorder.jsx` - alternate recorder (`stopRecording`, `clearRecording`, `togglePlayback`, `downloadAudio`, `formatTime`).
- `EnhancedFileUpload.jsx` - drag/drop file intake (`handleDragOver`, `handleDragLeave`, `handleDrop`, `handleFileSelect`, `handleFiles`, `removeFile`, `formatFileSize`, `getFileIcon`).
- `EnhancedHeader.jsx` - alternate responsive header.
- `modern-ui.jsx`
  - Utility: `cn(...)`
  - Exports reusable design primitives: `Card`, `CardHeader`, `CardContent`, `CardTitle`, `CardDescription`, `Input`, `Textarea`, `Button`, `Badge`, `Separator`, `Skeleton`, `Alert`, `AlertTitle`, `AlertDescription`.
- `ModernPatientPanel.jsx`, `ModernDoctorPanel.jsx`, `QuickWelcome.jsx`, `WelcomeLanding.jsx`
  - Alternate/newer UX building blocks and onboarding surfaces.

#### 3D component folder: `frontend/src/components/ThreeD/`
- `MedicalScene.jsx` -> export default `ThreeDMedicalCanvas`
- `LoadingAnimation.jsx` -> export default `ThreeDLoadingCanvas`
- `VoiceInput3D.jsx` -> export default `VoiceInput3DCanvas`
- `FileUpload3D.jsx` -> export default `FileUpload3DCanvas`
- `DoctorAnalysis3D.jsx` -> export default `DoctorAnalysis3DCanvas`
- `EnhancedMedicalCanvas.jsx` -> export default `EnhancedMedicalCanvas`
- `Enhanced3DFileUpload.jsx` -> export default `Enhanced3DFileUpload`
- `index.js`
  - Re-exports: `ThreeDMedicalCanvas`, `ThreeDLoadingCanvas`, `VoiceInput3DCanvas`, `FileUpload3DCanvas`, `DoctorAnalysis3DCanvas`.

#### Constants and styling
- `frontend/src/constants/translations.js` -> export `TRANSLATIONS` (EN/HI/MR UI copy).
- `frontend/src/styles/themes.js` -> exports `lightTheme`, `darkTheme`, `glassMorphismTheme`.
- `frontend/src/styles/breakpoints.js` -> exports `breakpoints`, `media` helpers.
- `frontend/src/TestApp.jsx` -> simple test harness mounting `TestComponent`.

---

### Environment Variables (code-verified)

Required:
- `GROQ_API_KEY` - used by `brain_of_the_doctor.py`, `voice_of_the_patient.py`, debug scripts.
- `LOCATIONIQ_API_KEY` - used by doctor search and emergency hospital routing.

Optional model overrides:
- `STT_MODEL` (default: `whisper-large-v3`)
- `AI_TEXT_MODEL` (default: `llama-3.3-70b-versatile`)
- `AI_VISION_MODEL` (default: `meta-llama/llama-4-scout-17b-16e-instruct`)

---

### Runtime Data Flow (actual implementation)

1. User records audio or enters text in frontend.
2. Audio (if present) -> `POST /api/transcribe-audio`.
3. Consultation payload (text + optional image/pdf base64) -> `POST /api/get-doctor-response`.
4. Backend AI pipeline (`brain_of_the_doctor.py`) returns structured diagnosis + specialist + urgency.
5. Backend TTS pipeline (`voice_of_the_doctor.py`) generates MP3 in `audio_outputs/`.
6. Frontend polls `GET /api/audio-status/{filename}` and then plays `GET /api/audio/{filename}`.
7. If user chooses doctor discovery, frontend calls:
   - `POST /api/search-doctors` (location-based), or
   - `POST /api/search-doctors-by-city` (city query).
8. Emergency flow uses `EmergencyButton` / `EmergencyTriage` and calls:
   - `POST /api/emergency-triage` (full), fallback `GET /api/emergency-triage/quick`.
   - Optional hospital lookup via `POST /api/emergency-hospitals`.

---

## 🎯 Features in Detail

### 1. AI Medical Consultation

**How It Works:**
1. Patient records symptoms via voice or text
2. Optionally uploads medical images/PDFs
3. Groq's Llama-4-Scout analyzes multimodal input
4. AI generates professional medical assessment
5. System identifies appropriate specialist
6. Response converted to audio (Edge-TTS)
7. Audio delivered with text transcript

**Supported Specialties (20+):**
- Dermatologist (skin conditions)
- Cardiologist (heart issues)
- Orthopedic (bones/joints)
- Neurologist (brain/nervous system)
- Pediatrician (children's health)
- Gynecologist (women's health)
- Ophthalmologist (eye conditions)
- Pulmonologist (lungs/respiratory)
- Urologist (urinary system)
- Nephrologist (kidney disease)
- ENT (ear/nose/throat)
- Gastroenterologist (digestive system)
- Psychiatrist (mental health)
- Endocrinologist (hormones/diabetes)
- Rheumatologist (autoimmune)
- And more...

### 2. Location-Based Doctor Discovery (Fixed 11/23/2025)

**What Was Fixed:**
- ✅ Sorting algorithm now handles mixed data types (numeric ratings + "Contact for ratings" strings)
- ✅ Added safe numeric extraction helpers
- ✅ Fixed `available_today` boolean vs string issue
- ✅ Top-rated and most-reviewed sorting now works correctly
- ✅ All 4 sorting modes verified: distance, rating, reviews, city-based

**Data Sources:**
1. **Prominent Medical Database**: 1000+ verified hospitals in Indian cities
2. **LocationIQ API**: Real-time medical facilities from OpenStreetMap
3. **Enhanced Fallback**: Additional search when needed

**Search Capabilities:**
- Find doctors within 50km radius
- Search specific cities without GPS
- Filter by specialty (20+ options)
- Sort by: nearest, top-rated, most-reviewed, availability
- Semantic matching from AI diagnosis
- Distance calculation to user location
- Phone numbers and addresses included

**Medical Safety:**
- ✅ NO fake data generation
- ✅ Only verified facilities shown
- ✅ Unverified facilities marked "Contact for ratings"
- ✅ Real phone numbers and addresses
- ✅ Source attribution (LocationIQ vs database)

### 3. Voice Interaction

**Speech-to-Text:**
- Engine: Groq Whisper-Large-V3
- Languages: English, Hindi, Marathi
- Real-time transcription
- Smart corrections for Indian languages
- Handles medical terminology

**Text-to-Speech:**
- Primary: Edge-TTS (Microsoft)
- Fallback: gTTS (Google)
- Natural medical voices
- Language-specific voices
- Markdown cleaning for better audio

**Voice Options (Code-Verified):**
- English: `en-US-GuyNeural` (Edge-TTS)
- Hindi: `hi-IN-MadhurNeural` (Edge-TTS)
- Marathi: `gTTS` fallback (`mr`) because Edge-TTS Marathi voice is not configured

### 4. Medical Document Processing

**Supported Files:**
- **Images**: JPG, PNG, JPEG, WebP (X-rays, skin photos, medical scans)
- **PDFs**: Lab reports, medical records, prescriptions
- **Limit**: 8 files total per consultation
- **Processing**: Base64 encoding for secure transmission

**Analysis:**
- Extract lab values and ranges
- Identify abnormalities in images
- Interpret diagnostic conclusions
- Cross-reference with symptoms

---

## 🌍 Multilingual Support

### Supported Languages

| Language | Code | UI | Voice Input | Voice Output | Medical Terms |
|----------|------|----|-----------|--------------|--------------| 
| English | `en` | ✅ | ✅ | ✅ | ✅ |
| Hindi (हिंदी) | `hi` | ✅ | ✅ | ✅ | ✅ |
| Marathi (मराठी) | `mr` | ✅ | ✅ | ✅ | ✅ |

### Translation Coverage
- All UI elements
- System prompts
- Medical responses
- Error messages
- Loading states
- Button labels

---

## 🛠️ Technology Stack

### Backend
- **Framework**: FastAPI 0.110.0
- **Server**: Uvicorn (ASGI)
- **AI/LLM**: Groq (Llama-4-Scout, Llama-3.3, Whisper-v3)
- **TTS**: Edge-TTS 6.1.10, gTTS 2.5.1
- **PDF Processing**: PyPDF2 3.0.1
- **HTTP Client**: aiohttp 3.8.6, httpx 0.27.0
- **Environment**: python-dotenv 1.0.1

### Frontend
- **Framework**: React 19.1.0
- **Build Tool**: Vite 7.0.0
- **Styling**: Styled Components 6.1.19
- **Animations**: Framer Motion 12.19.2
- **HTTP Client**: Axios 1.10.0
- **Voice Recording**: react-audio-voice-recorder 2.2.0
- **Icons**: React Icons 5.5.0

### APIs & Services
- **AI**: Groq Cloud (Free tier)
- **Location**: LocationIQ (Free 5K/day)
- **Maps Data**: OpenStreetMap

---

## 🧪 Testing

### Manual Testing

**Test Consultation:**
```bash
# Terminal 1
py api.py

# Terminal 2 (from frontend/)
npm run dev

# Open browser: http://localhost:5173
# Test: Record voice → Upload image → Get diagnosis
```

**Test Doctor Search:**
```bash
# After getting diagnosis, click "Find Nearby Doctors"
# Allow location access or search by city
# Test sorting: Distance, Rating, Reviews
```

### API Testing

**Using curl:**
```bash
# Health check
curl http://127.0.0.1:8001/

# Doctor search (replace coordinates)
curl -X POST http://127.0.0.1:8001/api/search-doctors \
  -H "Content-Type: application/json" \
  -d '{
    "latitude": 18.5204,
    "longitude": 73.8567,
    "specialty": "cardiologist",
    "sort_by": "rating",
    "limit": 5
  }'
```

**Using Python:**
```python
import asyncio
from advanced_doctor_service import search_doctors_enhanced

async def test():
    doctors = await search_doctors_enhanced(
        specialty='cardiologist',
        latitude=18.5204,
        longitude=73.8567,
        sort_by='rating',
        limit=5
    )
    print(f"Found {len(doctors)} doctors")
    for doc in doctors:
        print(f"{doc['name']} - {doc['rating']}⭐ - {doc['distance_km']}km")

asyncio.run(test())
```

---

## 📝 Usage Examples

### Example 1: Voice Consultation
```
1. Select language: English
2. Click microphone → Record: "I have chest pain and shortness of breath"
3. Upload X-ray image (optional)
4. Click "Get Doctor's Diagnosis"
5. Receive: AI analysis + audio response + specialist recommendation
6. Click "Find Nearby Doctors" → Location-based cardiologists
```

### Example 2: Text + PDF Consultation
```
1. Select language: Hindi
2. Type symptoms in text box
3. Upload lab report PDF
4. Get comprehensive analysis in Hindi
5. Audio plays in Hindi voice
6. Search for specialists in your city
```

### Example 3: City-Based Doctor Search
```
1. Complete consultation
2. Get specialist recommendation
3. Search by city: "Mumbai"
4. Sort by: "Top Rated"
5. View doctors with verified ratings and contact info
```

---

## 🔒 Security & Privacy

### Data Handling
- ✅ Audio files deleted after 1 hour automatically
- ✅ No patient data stored permanently
- ✅ Secure Base64 encoding for files
- ✅ CORS configured for frontend origin
- ✅ Environment variables for sensitive keys
- ✅ No fake medical data generation

### API Security
- Rate limiting on Groq API (30 req/min)
- LocationIQ rate limit (5K/day)
- Input validation on all endpoints
- File size limits enforced
- Secure multipart form handling

### Medical Disclaimer
⚠️ **IMPORTANT**: This AI tool is for educational and informational purposes only. It is NOT a substitute for professional medical advice, diagnosis, or treatment. Always consult with qualified healthcare professionals for medical concerns.

---

## 🐛 Troubleshooting

### Common Issues

**1. Backend won't start**
```bash
# Check Python version
py --version  # Should be 3.10+

# Check if port 8001 is in use
netstat -ano | findstr :8001

# Kill process if needed
taskkill /PID <PID> /F

# Reinstall dependencies
pip install -r requirements.txt --force-reinstall
```

**2. Frontend won't start**
```bash
# Clear cache
npm cache clean --force

# Delete node_modules and reinstall
rm -rf node_modules package-lock.json
npm install

# Try different port
npm run dev -- --port 3000
```

**3. Audio recording not working**
```bash
# Check browser permissions
# Chrome: Settings → Privacy → Site Settings → Microphone
# Allow microphone access for localhost

# Check if PyAudio is installed
pip show pyaudio
```

**4. Doctor search returns no results**
```bash
# Check LocationIQ API key
# Open .env and verify LOCATIONIQ_API_KEY is set

# Test API key
curl "https://us1.locationiq.com/v1/search.php?key=YOUR_KEY&q=hospital&format=json"

# Check console for errors
```

**5. Groq API errors**
```bash
# Verify API key
curl -H "Authorization: Bearer YOUR_GROQ_KEY" https://api.groq.com/openai/v1/models

# Check rate limits (30 req/min on free tier)
# Wait 1 minute and try again
```

**6. Sorting not working correctly**
✅ **Fixed on 11/23/2025**
- Updated `advanced_doctor_service.py`
- Added safe numeric extraction helpers
- Now handles mixed data types properly

---

## 📦 Maintenance & Cleanup

### Current Repository State

No automated cleanup scripts are currently committed in this repository.

Recommended maintenance practices:
- Remove stale files only after running tests and manual API checks
- Keep `audio_outputs/` trimmed if it grows too large
- Re-run `test_emergency_triage.py` and `test_sorting_fix.py` after major backend changes

---

## 🚀 Deployment

### Production Considerations

**Backend:**
- Use Gunicorn with Uvicorn workers
- Set `reload=False` in production
- Configure proper CORS origins
- Use environment-specific .env files
- Set up logging and monitoring
- Implement rate limiting
- Use HTTPS

**Frontend:**
- Build for production: `npm run build`
- Serve via Nginx or Apache
- Configure environment variables
- Enable compression (gzip)
- Use CDN for assets
- Implement caching headers

**API Keys:**
- Never commit `.env` to Git
- Use secret management services
- Rotate keys periodically
- Monitor usage and limits

---

## 🤝 Contributing

Contributions are welcome! Please follow these guidelines:

1. Fork the repository
2. Create feature branch: `git checkout -b feature/amazing-feature`
3. Commit changes: `git commit -m 'Add amazing feature'`
4. Push to branch: `git push origin feature/amazing-feature`
5. Open a Pull Request

### Development Setup
```bash
# Install dev dependencies
pip install -r requirements-dev.txt

# Run linters
black brain_of_the_doctor.py
flake8 api.py

# Frontend linting
npm run lint
```

---

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

---

## 👥 Authors

- **AJ** - *Initial work* - [@aj4344](https://github.com/aj4344)

---

## 🙏 Acknowledgments

- **Groq** - For providing fast, free LLM inference
- **LocationIQ** - For free location and mapping services
- **OpenStreetMap** - For medical facility data
- **Microsoft Edge-TTS** - For high-quality text-to-speech
- **Meta** - For Llama models
- **FastAPI** - For the excellent Python framework
- **React** - For the powerful UI library

---

## 📊 Project Stats

- **Total Lines of Code**: ~15,000+
- **Backend Files**: 8 core Python modules
- **Frontend Components**: 10+ React components
- **API Endpoints**: 7 main endpoints
- **Supported Languages**: 3 (EN, HI, MR)
- **Supported Specialties**: 20+
- **Medical Facilities Database**: 1000+ hospitals
- **Last Major Update**: November 23, 2025 (Doctor search sorting fix)

---

## 🔮 Future Roadmap

- [ ] Add more Indian languages (Tamil, Telugu, Bengali)
- [ ] Implement appointment booking system
- [ ] Add telemedicine video consultation
- [ ] Integrate with ABDM (Ayushman Bharat Digital Mission)
- [ ] Add prescription generation
- [ ] Implement medical history tracking
- [ ] Add symptoms checker with visual body map
- [ ] Mobile app (React Native)
- [ ] Doctor rating and review system
- [ ] Integration with hospital management systems
- [ ] Offline mode with cached data
- [ ] Multi-factor authentication
- [ ] Electronic health records (EHR) support

---

## 📞 Support

For issues, questions, or feedback:
- 🐛 **Bug Reports**: [GitHub Issues](https://github.com/aj4344/Doctor_AI_with_Eyes_and_Ears/issues)
- 💬 **Discussions**: [GitHub Discussions](https://github.com/aj4344/Doctor_AI_with_Eyes_and_Ears/discussions)
- 📧 **Email**: Contact via GitHub profile

---

## ⭐ Show Your Support

If you find this project helpful, please consider:
- ⭐ Starring the repository
- 🔀 Forking for your own use
- 🐛 Reporting bugs
- 💡 Suggesting features
- 📣 Sharing with others

---

<div align="center">

**Made with ❤️ and 🤖 AI**

*HealStation AI: Doctor Assistant - Revolutionizing Medical Consultation*

</div>


