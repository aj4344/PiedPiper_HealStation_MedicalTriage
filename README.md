# 🩺 HealStation AI: Doctor Assistant

> **AI-Powered Medical Consultation System with Voice, Vision, and Location-Based Doctor Recommendations**

A comprehensive multimodal AI medical consultation platform that combines Groq's advanced LLM technology with real-time doctor discovery, voice interaction, and medical document analysis.

[![Python](https://img.shields.io/badge/Python-3.10+-blue.svg)](https://www.python.org/)
[![React](https://img.shields.io/badge/React-19.1.0-61DAFB.svg)](https://reactjs.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.110.0-009688.svg)](https://fastapi.tiangolo.com/)
[![Groq](https://img.shields.io/badge/Groq-LLM-orange.svg)](https://groq.com/)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)

---

## 🌟 Key Features

### 🤖 AI Medical Consultation
- **Advanced LLM Analysis**: Powered by Groq's Llama-4-Scout-17B (vision) and Llama-3.3-70B (text)
- **Multimodal Input**: Supports text, voice, medical images, and PDF reports
- **Professional Medical Assessment**: Comprehensive diagnosis with specialist recommendations
- **Smart Specialist Matching**: Automatically identifies the appropriate medical specialist (20+ specialties)
- **Urgency Level Assessment**: Categorizes cases as low/medium/high urgency

### 🎤 Voice Interaction
- **Real-time Speech-to-Text**: Groq Whisper-Large-V3 for accurate transcription
- **Natural Text-to-Speech**: Edge-TTS with high-quality medical voices
- **Multilingual Support**: English, Hindi (हिंदी), and Marathi (मराठी)
- **Audio Playback**: Built-in audio player with playback controls
- **Transcription Corrections**: Smart corrections for common Indian language misheard words

### 🏥 Location-Based Doctor Discovery
- **Real Medical Facilities**: Powered by LocationIQ + OpenStreetMap (NO fake data)
- **Comprehensive Database**: 1000+ prominent hospitals across major Indian cities
- **Smart Sorting**: Sort by distance, rating, reviews, or availability
- **City-Based Search**: Find specialists in any city without GPS
- **Semantic Analysis**: AI analyzes symptoms to suggest best-matching doctors
- **Live Verification**: Real-time data from verified medical facilities

### 📊 Medical Document Analysis
- **Image Analysis**: X-rays, skin conditions, lab reports, medical scans
- **PDF Processing**: Extract and interpret lab values, diagnostic results
- **Multi-file Support**: Upload up to 8 medical documents simultaneously
- **Base64 Encoding**: Secure file handling and transmission

### 🌍 Multilingual Interface
- **Complete Translation**: All UI elements translated
- **Language-Specific TTS Voices**: Native voices for each language
- **Smart Text Cleaning**: Markdown removal for better audio quality
- **Cultural Adaptations**: Language-specific medical terminology

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    FRONTEND (React + Vite)                  │
│  ┌──────────────┐  ┌──────────────┐  ┌─────────────────┐  │
│  │  Voice Input │  │ File Upload  │  │ Location Access │  │
│  │  Recording   │  │ Images/PDFs  │  │  GPS/City       │  │
│  └──────────────┘  └──────────────┘  └─────────────────┘  │
└─────────────────────────┬───────────────────────────────────┘
                          │ HTTP/REST API
┌─────────────────────────▼───────────────────────────────────┐
│                 BACKEND (FastAPI - Python)                  │
│  ┌─────────────────────────────────────────────────────┐   │
│  │           Core AI Components                        │   │
│  │  • brain_of_the_doctor.py    (Medical AI Logic)    │   │
│  │  • voice_of_the_patient.py   (Speech-to-Text)      │   │
│  │  • voice_of_the_doctor.py    (Text-to-Speech)      │   │
│  └─────────────────────────────────────────────────────┘   │
│  ┌─────────────────────────────────────────────────────┐   │
│  │       Doctor Search Services (Fixed 11/23/25)       │   │
│  │  • advanced_doctor_service.py   (Primary)          │   │
│  │  • locationiq_doctor_service.py (LocationIQ API)   │   │
│  │  • enhanced_doctor_service.py   (Fallback)         │   │
│  └─────────────────────────────────────────────────────┘   │
└─────────────────────────┬───────────────────────────────────┘
                          │
        ┌─────────────────┴─────────────────┐
        │                                   │
┌───────▼────────┐                 ┌────────▼─────────┐
│  Groq AI API   │                 │  LocationIQ API  │
│  • Llama-4     │                 │  • OpenStreetMap │
│  • Whisper-v3  │                 │  • 5K free/day   │
└────────────────┘                 └──────────────────┘
```

---

## 📁 Project Structure

```
HealStation_AI_Doctor_Assistant/
│
├── 📄 api.py                          # FastAPI backend server (port 8001)
├── 🧠 brain_of_the_doctor.py          # Core AI medical consultation logic
├── 🎤 voice_of_the_patient.py         # Speech-to-text transcription
├── 🔊 voice_of_the_doctor.py          # Text-to-speech generation
│
├── 🏥 Doctor Search Services (Location-based recommendations)
│   ├── advanced_doctor_service.py     # Primary service (1000+ hospitals)
│   ├── locationiq_doctor_service.py   # LocationIQ API integration
│   └── enhanced_doctor_service.py     # Fallback search service
│
├── 📦 requirements.txt                # Python dependencies
├── 🔐 .env.example                    # Environment variables template
│
├── 🎨 frontend/                       # React application
│   ├── src/
│   │   ├── App.jsx                    # Main React component (2440 lines)
│   │   ├── components/
│   │   │   ├── DoctorRecommendations.jsx  # Doctor search UI
│   │   │   ├── LocationPermission.jsx     # GPS permission handler
│   │   │   ├── ConsultationPanel.jsx      # Chat interface
│   │   │   └── ...
│   │   ├── styles/                    # Styled components
│   │   └── hooks/                     # Custom React hooks
│   │
│   ├── package.json                   # Frontend dependencies
│   └── vite.config.js                 # Vite configuration
│
├── 🔧 Batch Scripts (Windows)
│   ├── cleanup_project.bat            # Safe file cleanup script
│   ├── verify_before_cleanup.bat      # Pre-cleanup safety check
│   └── CLEANUP_INSTRUCTIONS.bat       # Cleanup guide
│
└── 📄 Documentation
    ├── README.md                      # This file
    ├── CLEANUP_GUIDE.md               # File cleanup documentation
    └── .github/instructions/          # Project context instructions
```

---

## 🚀 Quick Start Guide

### 📋 Prerequisites

Before you begin, ensure you have the following installed:

| Requirement | Version | Download Link | Notes |
|------------|---------|---------------|-------|
| **Python** | 3.10+ (works with 3.13) | [python.org](https://www.python.org/downloads/) | Use `py` on Windows, `python3` on Unix |
| **Node.js** | 18+ or 20+ LTS | [nodejs.org](https://nodejs.org/) | Includes npm package manager |
| **Git** | Latest | [git-scm.com](https://git-scm.com/) | For cloning the repository |
| **Groq API Key** | Free tier | [console.groq.com](https://console.groq.com/keys) | **REQUIRED** - No credit card needed |
| **LocationIQ API Key** | Free tier (5K/day) | [locationiq.com](https://locationiq.com/) | **REQUIRED** - No credit card needed |

---

## 📥 Installation Steps

### **Step 1: Clone the Repository**

```bash
# Using HTTPS
git clone https://github.com/aj4344/HealStation-AI-Doctor-Assistant.git

# Or using SSH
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

### **Method 2: Automated Start (Windows Only)**

If you're on Windows, we provide batch scripts:

#### **Option A: Using Batch Files**
```cmd
# Start backend (opens new window)
run_backend.bat

# Start frontend (opens new window)
run_frontend.bat
```

#### **Option B: Single Command Start**
Create `start_all.bat`:
```batch
@echo off
echo Starting HealStation AI...
start cmd /k "cd /d %~dp0 && .venv\Scripts\activate && py api.py"
timeout /t 3
start cmd /k "cd /d %~dp0\frontend && npm run dev"
echo Both servers starting...
```

---

### **Method 3: Using VS Code Tasks (All Platforms)**

If using Visual Studio Code:

1. Press `Ctrl+Shift+P` (Windows/Linux) or `Cmd+Shift+P` (Mac)
2. Type: **"Tasks: Run Task"**
3. Select: **"Run MedMind AI"**

This runs both servers from `.vscode/tasks.json`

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

#### Health Check
```
GET /
GET /api
```

#### Medical Consultation
```
POST /api/consultation
Content-Type: multipart/form-data

Body:
  - audio_file: audio (optional)
  - patient_text: string (required if no audio)
  - language: en|hi|mr (default: en)
  - images: file[] (optional, max 8)
  - pdfs: file[] (optional, max 8)

Response:
{
  "doctor_response": "string",
  "audio_url": "string",
  "specialist_recommendation": "cardiologist",
  "urgency_level": "medium"
}
```

#### Audio Transcription
```
POST /api/transcribe
Content-Type: multipart/form-data

Body:
  - audio_file: audio
  - language: en|hi|mr (default: en)

Response:
{
  "text": "transcribed text",
  "language": "en"
}
```

#### Doctor Search (Location-based)
```
POST /api/search-doctors
Content-Type: application/json

Body:
{
  "latitude": 18.5204,
  "longitude": 73.8567,
  "specialty": "cardiologist",
  "sort_by": "distance|rating|reviews",
  "limit": 20,
  "language": "en",
  "ai_response": "optional AI diagnosis text"
}

Response:
{
  "doctors": [
    {
      "name": "Dr. John Doe",
      "specialty": "Cardiologist",
      "hospital": "City Hospital",
      "address": "123 Main St, Pune",
      "phone": "+91 20 1234 5678",
      "rating": 4.8,
      "reviews_count": 245,
      "distance_km": 2.5,
      "consultation_fee": "₹1000",
      "experience": "15+ years",
      "available_today": true,
      "source": "locationiq|prominent_medical"
    }
  ],
  "total_found": 15,
  "search_params": { ... }
}
```

#### City-Based Search
```
POST /api/search-doctors-by-city
Content-Type: application/json

Body:
{
  "city": "Mumbai",
  "specialty": "dermatologist",
  "sort_by": "rating",
  "limit": 10,
  "user_latitude": 18.5204,  // optional
  "user_longitude": 73.8567   // optional
}

Response: (same as location-based search)
```

#### Audio File Access
```
GET /api/audio/{filename}
Response: audio/mpeg file
```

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

**Voice Options:**
- English: `en-US-ChristopherNeural` (male)
- Hindi: `hi-IN-MadhurNeural` (male)
- Marathi: `mr-IN-ManoharNeural` (male)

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

### Safe File Cleanup

The project includes automated cleanup scripts:

```cmd
# Read instructions first
CLEANUP_INSTRUCTIONS.bat

# Verify safety before cleanup
verify_before_cleanup.bat

# Execute cleanup (removes 22 unused files)
cleanup_project.bat
```

**Files Safe to Delete:**
- Backup code files (3)
- Debug scripts (3)
- Unused services (5)
- Test output JSON (2)
- Temp config files (3)
- Generated audio (5)
- Redundant batch files (1)

**See**: `CLEANUP_GUIDE.md` for detailed documentation.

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


