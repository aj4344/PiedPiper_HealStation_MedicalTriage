# Frontend Rebuild Blueprint (Backend-Connected)

Date: 2026-04-03
Project root: HealStation AI: Doctor Assistant
Purpose: This document is now a full rebuild specification for creating the frontend from scratch and reconnecting it correctly to the existing FastAPI backend.

---

## 1) What This Document Can Do

This file is intended to be strong enough to feed into a coding tool (Lovable, Cursor, Copilot, etc.) to rebuild a working frontend that reconnects to backend endpoints used by the current runtime app.

It includes:
- Active runtime entry chain and in-use component map
- Exact backend endpoints and request/response contracts used by frontend
- Component-level responsibilities and props
- Core state and event logic
- Rebuild file structure and implementation sequence
- Connection and parity checklists

---

## 2) What This Document Cannot Guarantee Alone

Even with this blueprint, full visual parity (pixel-perfect) is not guaranteed unless you also replicate original styling details and animation tuning.

Backend integration parity is achievable if:
- Endpoint URLs and payloads match this file
- Required fields are respected
- Flow order is implemented exactly

---

## 3) Source-of-Truth Files Used To Build This Blueprint

Backend:
- api.py
- emergency_triage/models.py

Frontend active runtime files:
- frontend/src/main.jsx
- frontend/src/App.jsx
- frontend/src/components/LocationPermission.jsx
- frontend/src/components/DoctorRecommendations.jsx
- frontend/src/components/ui/EmergencyButton.jsx
- frontend/src/components/ui/EmergencyTriage.jsx
- frontend/src/components/ui/DisclaimerModal.jsx
- frontend/src/components/ui/AboutSection.jsx
- frontend/src/components/ui/BuyMeCoffeeSection.jsx
- frontend/src/components/ui/AyushmanBharatCard.jsx
- frontend/src/styles/breakpoints.js
- frontend/src/index.css
- frontend/src/assets/images/GooglePay_QR.png

Tooling/config:
- frontend/package.json
- frontend/vite.config.js

---

## 4) Runtime Entry Chain (Current Truth)

Current app starts from:
1. frontend/src/main.jsx
2. Mounts App from frontend/src/App.jsx

Runtime-reachable component chain:
- App.jsx
  - LocationPermission
  - DoctorRecommendations
  - AboutSection
  - BuyMeCoffeeSection
  - AyushmanBharatCard
  - DisclaimerModal
  - EmergencyButton
    - EmergencyTriage

Important runtime note:
- Three.js folder frontend/src/components/ThreeD is currently not imported by main.jsx or App.jsx and is not part of active runtime path.

---

## 5) Frontend-Backend Contract (Exact Active Endpoints)

## A) Health and connectivity

1. GET /api
Used by App checkApiConnection()
Expected: HTTP 200 and health JSON.

## B) Consultation flow

2. POST /api/transcribe-audio
Content-Type: multipart/form-data
Form fields:
- audio (required file)
- language (optional, default en)

Frontend expectation:
- response.text: transcription string
- response.language: language code

3. POST /api/get-doctor-response
Content-Type: application/json
Body:
- patient_text: string
- language: string (en/hi/mr)
- image_data: string[] (base64 image payloads)
- pdf_data: [{ name: string, data: string }] (base64)
- image_count: number
- pdf_count: number

Frontend expectation:
- doctor_response: string
- audio_url: string | null (typically /api/audio/{filename})
- specialist_recommendation: string | null
- urgency_level: string | null

4. GET /api/audio-status/{filename}
Frontend polls this before trying to play audio.
Expected keys:
- ready: boolean
- status: generating | ready
- file_size: number

5. GET /api/audio/{filename}
Returns audio/mpeg stream for playback and download.

## C) Doctor search flow

6. POST /api/search-doctors
Body fields used by frontend:
- latitude: number
- longitude: number
- specialty: string
- radius: number
- language: string
- sort_by: distance | rating | reviews
- ai_response: string (optional)

Note:
- city_search is a UI mode that switches to endpoint /api/search-doctors-by-city.

Expected response:
- doctors: object[]
- total_found: number
- search_params: object

7. POST /api/search-doctors-by-city
Body fields used by frontend:
- city: string
- specialty: string
- language: string
- sort_by: string
- user_latitude: number | undefined
- user_longitude: number | undefined
- limit: number

Expected response:
- doctors: object[]
- total_found: number
- city_coordinates: object | null
- search_params: object

## D) Emergency triage flow

8. POST /api/emergency-triage
Request model is EmergencyTriageRequest.
Fields relevant to frontend:
- symptoms: string
- language: string
- latitude: number | null
- longitude: number | null
- patient_name: string | null
- family_phone_number: string | null
- send_sms_alert: boolean

Optional model fields also accepted:
- age, gender, vital_signs, medical_history, symptom_duration, ai_analysis

Expected response model: TriageResponse
Core keys used in frontend:
- triage_level: 1..5
- triage_level_name: critical | emergency | urgent | standard | self_care
- triage_color: string
- call_108: boolean
- primary_action: object
- detected_conditions: string[]
- scores: object
  - heart_score
  - befast_score
  - trauma_score
- hospitals: object[]
- nearest_capable_hospital: object | null
- sms_alert_sent: boolean
- sms_alert_phone: string | null
- sms_alert_error: string | null
- disclaimer: string

9. GET /api/emergency-triage/quick?symptoms=...
Used as fallback if full emergency triage request fails.
Expected keys:
- triage_level
- triage_level_name
- triage_color
- call_108
- action
- icon
- matched_keywords

---

## 6) Backend Models You Must Match

From api.py:
- ConsultationRequest
- ConsultationResponse
- TranscriptionResponse
- DoctorSearchRequest
- DoctorSearchResponse
- CitySearchRequest
- CitySearchResponse

From emergency_triage/models.py:
- EmergencyTriageRequest
- TriageResponse
- EmergencyScores
- EmergencyHospital
- EmergencyAction
- VitalSigns

If your generated frontend payloads respect these models, backend connection will be reliable.

---

## 7) Required Frontend Components and Responsibilities

## 7.1 App (main orchestrator)

Primary responsibilities:
- Language selection and disclaimer gating
- API health check
- Voice recording and transcription
- Text input fallback
- Medical file upload and base64 conversion
- Consultation submit pipeline
- Audio readiness polling and playback URL creation
- Doctor recommendation trigger flow
- Modal management

Critical App state groups:
- Theme and language state
- Conversation state
- Diagnosis generation state
- Audio recording/transcribing state
- File upload state
- Location and permission state
- Specialist and urgency state
- Modal visibility state

Critical App handlers:
- checkApiConnection
- handleLanguageSelect
- handleDisclaimerAccept
- startRecording / stopRecording / toggleRecording
- transcribeAudio
- handleFileUpload / removeFile
- pollAudioStatus
- handleSubmit
- resetConsultation
- handleLocationGranted / handleLocationDenied
- handleFindDoctors
- copyToClipboard / downloadAudio / downloadTranscription

## 7.2 LocationPermission

Props:
- onLocationGranted(location)
- onLocationDenied()
- language = en

Behavior:
- Ask browser geolocation
- Return location object { latitude, longitude, accuracy, timestamp }
- On explicit deny, call onLocationDenied
- On geolocation error, user can choose Search by City Instead, which calls onLocationDenied
- In current App flow, denial during Find Doctors keeps the button visible and does not auto-open city search

## 7.3 DoctorRecommendations

Props:
- onClose (optional in current implementation)
- userLocation
- recommendedSpecialty
- diagnosis
- language = en

Behavior:
- Auto-search doctors when location + specialty are available
- Support filter changes distance/rating/reviews/city_search
- Support city + specialty manual search
- Call /api/search-doctors and /api/search-doctors-by-city
- Render doctor cards with call/directions/website actions

## 7.4 EmergencyButton

Props:
- language = en
- showBanner = true
- showQuickActions = true
- compact = false
- apiBaseUrl = http://127.0.0.1:8001

Behavior:
- Opens EmergencyTriage modal
- Provides direct tel:108 quick action

## 7.5 EmergencyTriage

Props:
- isOpen
- onClose
- language = en
- initialSymptoms = ""
- userLocation = null
- apiBaseUrl = http://127.0.0.1:8001

Behavior:
- Collect free-text + quick symptom chips
- Optionally collect patient name + family phone for SMS alerts
- Try geolocation with retries and accuracy fallback
- POST /api/emergency-triage
- Fallback GET /api/emergency-triage/quick on failure
- Render triage actions, scores, nearest hospitals, direction links

## 7.6 DisclaimerModal

Props:
- onAccept
- language = en

Behavior:
- Show legal + privacy notice
- Require consent checkbox before continue

## 7.7 AboutSection

Props:
- onClose

Behavior:
- Informational modal

## 7.8 BuyMeCoffeeSection

Props:
- onClose

Behavior:
- International iframe donation tab
- UPI tab with QR and UPI deep link generation

## 7.9 AyushmanBharatCard

Props:
- onClose
- language = en
- translations object

Behavior:
- Eligibility form simulation flow
- Displays generated sample beneficiary ID and benefit details

---

## 8) Rebuild-From-Scratch File Structure (Minimum)

If deleting frontend completely, recreate at least:

- frontend/package.json
- frontend/vite.config.js
- frontend/index.html
- frontend/src/main.jsx
- frontend/src/index.css
- frontend/src/App.jsx
- frontend/src/components/LocationPermission.jsx
- frontend/src/components/DoctorRecommendations.jsx
- frontend/src/components/ui/AboutSection.jsx
- frontend/src/components/ui/BuyMeCoffeeSection.jsx
- frontend/src/components/ui/AyushmanBharatCard.jsx
- frontend/src/components/ui/DisclaimerModal.jsx
- frontend/src/components/ui/EmergencyButton.jsx
- frontend/src/components/ui/EmergencyTriage.jsx
- frontend/src/styles/breakpoints.js
- frontend/src/assets/images/GooglePay_QR.png

Optional (not required for active runtime parity):
- frontend/src/components/ThreeD/*
- legacy/alternate UI files currently unreachable from App entry chain

---

## 9) Frontend Setup Commands (Scratch Rebuild)

From project root:
1. Create app scaffold in frontend
2. Install runtime dependencies
3. Recreate files listed in section 8
4. Start dev server

Dependencies required (current active runtime):
- react
- react-dom
- axios
- styled-components
- framer-motion
- react-icons
- react-audio-voice-recorder

Current vite server behavior expected:
- Port 3000
- Proxy /api -> http://127.0.0.1:8001

Important integration note:
- Existing App currently uses absolute URLs http://127.0.0.1:8001/... for most calls.
- If rebuilding, keep behavior consistent OR centralize into a single apiBase URL and use it consistently.

---

## 10) Critical Logic Flows You Must Preserve

## 10.1 Language and disclaimer gate
- Start on language selection screen
- After language choose, open disclaimer modal
- App starts only after accept

## 10.2 Consultation pipeline
1. Collect symptoms via voice transcription or text input
2. Optional vital signs append to patient text
3. Optional medical files convert to base64
4. POST consultation payload
5. Save specialist_recommendation and urgency_level
6. If audio_url present, poll /api/audio-status/{filename}
7. Build playable URL and push doctor message to conversation
8. Show Find Doctors button when specialist recommendation exists

## 10.3 Doctor discovery pipeline
- If location not granted, show LocationPermission modal
- On location grant, show DoctorRecommendations
- City search UI exists inside DoctorRecommendations
- Current App mounts DoctorRecommendations only when userLocation exists, so city search becomes reachable after location grant

## 10.4 Emergency pipeline
- EmergencyButton opens EmergencyTriage
- EmergencyTriage posts full emergency request
- Falls back to quick endpoint on error
- Shows call 108 path for critical levels
- Shows hospitals with direction links when available

---

## 11) Data Mapping Notes (Avoid Integration Breaks)

1. Consultation file payloads:
- image_data must be base64 strings without data-url prefix
- pdf_data must include name and base64 data

2. Audio URL handling:
- backend returns /api/audio/{filename} style path
- frontend should prepend backend base URL for browser fetch/playback when needed

3. Emergency result rendering:
- quick fallback response may not include full scores/hospitals
- UI must handle scores null safely

4. Doctor cards:
- backend doctor objects can have mixed optional fields (rating/review_count/hours)
- UI should gracefully render missing fields

---

## 12) Backend Connection Verification Matrix

All active runtime frontend calls mapped to backend routes:

- App -> GET /api : exists
- App -> POST /api/transcribe-audio : exists
- App -> POST /api/get-doctor-response : exists
- App -> GET /api/audio-status/{filename} : exists
- App -> GET /api/audio/{filename} : exists
- DoctorRecommendations -> POST /api/search-doctors : exists
- DoctorRecommendations -> POST /api/search-doctors-by-city : exists
- EmergencyTriage -> POST /api/emergency-triage : exists
- EmergencyTriage -> GET /api/emergency-triage/quick : exists

---

## 13) Manual QA Checklist After Rebuild

## A) App boot and language
- Language selector appears first
- Disclaimer blocks entry until consent

## B) API connectivity
- Health status shows online when backend is running
- Offline status appears if backend down

## C) Consultation
- Voice recording works and transcribes
- Text-only submission works
- Image and PDF upload + submit works
- Doctor response appears in conversation
- Audio playback works

## D) Doctor discovery
- Find Doctors appears after diagnosis
- Location prompt appears if location missing
- Nearby search returns doctors
- City search returns doctors when city+specialty provided (after DoctorRecommendations panel is visible)

## E) Emergency
- Emergency modal opens from button
- Full triage request returns result
- Quick fallback works if full call fails
- Call 108 action visible for high severity

---

## 14) Acceptance Criteria For "Frontend Rebuild Capable"

This document is considered capable for scratch rebuild if generated frontend can:

1. Start from main.jsx and render App flow
2. Complete consultation with /api/transcribe-audio and /api/get-doctor-response
3. Poll /api/audio-status and play /api/audio
4. Trigger doctor search with both location and city modes
5. Execute emergency triage flow including fallback endpoint
6. Keep modal and language/disclaimer behavior functional

Note on parity:
- In the current runtime, city mode is available inside DoctorRecommendations but that panel is gated by location in App. Keep this behavior for strict parity, or relax the App gate if you want city-only search without location.

---

## 15) Important Non-Functional Notes

- Current backend CORS is allow_origins * and supports local frontend integration.
- Backend host/port expected by active frontend is 127.0.0.1:8001.
- Frontend dev server currently uses port 3000.
- Audio output files are generated under audio_outputs and cleaned by backend utility.

---

## 16) Final Honest Assessment

Yes, with this upgraded file, rebuilding frontend from scratch and reconnecting to backend is realistically achievable.

For best results with code-generation tools:
- Treat this file as strict contract + flow spec
- Keep endpoint payloads exactly as defined
- Run the QA checklist in section 13 before accepting output

If this checklist passes, backend connectivity parity should be successful for all active runtime flows.
