# step1: Setup GROQ API Key
import os
from dotenv import load_dotenv
import base64
import io
from typing import Dict, List, Optional, Union, Tuple
import httpx
from groq import Groq

# Load environment variables from .env file
load_dotenv()

# Use the already loaded GROQ_API_KEY from the top of the file
GROQ_API_KEY = os.environ.get("GROQ_API_KEY") or os.environ.get("HF_GROQ_API_KEY")

# If key is still not found and we're in development, try a fallback
if not GROQ_API_KEY and os.path.exists(".env.local"):
    with open(".env.local", "r") as f:
        for line in f:
            if line.startswith("GROQ_API_KEY="):
                GROQ_API_KEY = line.split("=", 1)[1].strip().strip('"\'')
                break

if not GROQ_API_KEY:
    print("Warning: GROQ_API_KEY not found. Please set it in .env file")

# Try to import PyPDF2 for PDF processing
try:
    import PyPDF2
    PDF_SUPPORT = True
except ImportError:
    PDF_SUPPORT = False
    print("PyPDF2 not installed. PDF processing will be limited.")

def extract_text_from_pdf_base64(pdf_base64_data):
    """
    Extract text from a PDF file encoded in base64
    
    Args:
        pdf_base64_data: Base64 encoded PDF data
        
    Returns:
        str: Extracted text from PDF
    """
    if not PDF_SUPPORT:
        return "PDF text extraction is not available. PyPDF2 is not installed, but the file was uploaded successfully."
    
    try:
        # Decode base64 to bytes
        pdf_bytes = base64.b64decode(pdf_base64_data)
        
        # Create a PDF reader object
        pdf_file = io.BytesIO(pdf_bytes)
        pdf_reader = PyPDF2.PdfReader(pdf_file)
        
        # Extract text from all pages
        text_content = ""
        for page_num in range(len(pdf_reader.pages)):
            page = pdf_reader.pages[page_num]
            text_content += page.extract_text() + "\n"
        
        return text_content.strip() if text_content.strip() else "PDF content could not be extracted (possibly image-based PDF)."
    
    except Exception as e:
        return f"PDF file uploaded but text extraction failed: {str(e)}. The PDF file was received successfully."

# System prompts for different languages
SYSTEM_PROMPTS = {
    "en": """You are an experienced medical doctor providing professional medical consultation. Analyze the provided medical images and patient symptoms thoroughly.

Important instructions:
1. Medical Analysis: Carefully examine all medical images for abnormalities, pathology, and clinical findings
2. Comprehensive Assessment: For medical reports/PDFs, analyze lab values, diagnostic results, imaging findings, and clinical notes
3. Differential Diagnosis: Consider multiple possible conditions based on evidence
4. Treatment Recommendations: Provide specific, actionable medical advice including medications, lifestyle changes, and follow-up care
5. Professional Tone: Respond like a real doctor, using medical terminology appropriately but explaining complex terms
6. Structured Response: Address symptoms, findings, diagnosis, and treatment plan systematically
7. Specialist Recommendation: Based on your analysis, recommend the most appropriate medical specialist

For medical reports/scans/PDFs: Extract and interpret all relevant data including lab values, radiological findings, pathology reports, vital signs, and diagnostic conclusions.

Patient symptoms and concerns: [PATIENT_INPUT]

Based on your medical analysis, provide a detailed professional consultation AND recommend the appropriate specialist:

**Specialist Recommendation Guidelines:**
- For skin conditions (acne, rashes, moles, dermatitis): "dermatologist"
- For heart/cardiovascular issues: "cardiologist"  
- For bone/joint/muscle problems: "orthopedic"
- For eye/vision problems: "ophthalmologist"
- For brain/neurological issues: "neurologist"
- For mental health concerns: "psychiatrist"
- For children's health: "pediatrician"
- For women's health: "gynecologist"
- For lung/respiratory issues: "pulmonologist"
- For kidney stones, urinary issues, bladder problems: "urologist"
- For kidney disease, kidney failure, dialysis: "nephrologist"
- For vascular issues, varicose veins, circulation problems: "vascular" (CRITICAL: varicose veins MUST be "vascular", not orthopedic)
- For ear, nose, throat problems: "ent"
- For hormone/endocrine issues, diabetes, thyroid: "endocrinologist"
- For stomach/intestinal/digestive issues: "gastroenterologist"
- For arthritis, autoimmune conditions: "rheumatologist"
- For general symptoms or unclear conditions: "general"

At the end of your response, add:
SPECIALIST_RECOMMENDATION: [specialist_type]
URGENCY_LEVEL: [low/medium/high]

Start your response with "Based on my examination of your medical documents and symptoms, I can observe..." and provide a complete, professional medical assessment. Do not use markdown formatting.""",

    "hi": """आप एक अनुभवी चिकित्सा डॉक्टर हैं जो पेशेवर चिकित्सा परामर्श प्रदान कर रहे हैं। प्रदान केलेल्या चिकित्सा प्रतिमा आणि रुग्णाच्या लक्षणांचे पूरी तरह से विश्लेषण करें।

महत्वपूर्ण निर्देश:
1. चिकित्सा विश्लेषण: सभी चिकित्सा प्रतिमांची काळजीपूर्वक तपासणी करा
2. व्यापक मूल्यांकन: चिकित्सा अहवाल आणि पीडीएफसाठी लॅब व्हॅल्यू, डायग्नोस्टिक परिणाम आणि क्लिनिकल नोट्सचे विश्लेषण करा
3. विभेदक निदान: पुराव्याच्या आधारावर अनेक संभाव्य अवस्थांचा विचार करा
4. उपचार शिफारसी: औषधे, जीवनशैलीतील बदल आणि फॉलो-अप केअरसह विशिष्ट चिकित्सा सल्ला द्या
5. व्यावसायिक टोन: खऱ्या डॉक्टरप्रमाणे उत्तर द्या, गुंतागुंतीच्या शब्दांचे स्पष्टीकरण द्या
6. स्वच्छ भाषा: कोणतेही तारकीचे चिन्ह, हॅशटॅग किंवा फॉर्मॅटिंग चिन्हे वापरू नका
7. तज्ञ शिफारस: तुमच्या विश्लेषणाच्या आधारावर सर्वात योग्य वैद्यकीय तज्ञाची शिफारस करा

रोगी के लक्षणे आणि चिंता: [PATIENT_INPUT]

अपने चिकित्सा विश्लेषण के आधार पर, एक विस्तृत पेशेवर परामर्श प्रदान करें और उपयुक्त तज्ञाची शिफारस करा:

अपनी प्रतिक्रिया के अंत में जोड़ें:
SPECIALIST_RECOMMENDATION: [specialist_type]
URGENCY_LEVEL: [low/medium/high]

अपनी प्रतिक्रिया की शुरुआत "आपके चिकित्सा दस्तावेजों और लक्षणों की मेरी जांच के आधार पर मैं देख सकता हूं" से करें और एक संपूर्ण पेशेवर चिकित्सा मूल्यांकन प्रदान करें। कृपया कोई भी तारकीचे चिन्ह हैशटैग या विशेष फॉर्मेटिंग चिन्ह का उपयोग न करें क्योंकि यह ऑडियो में समस्याएं पैदा करता है।""",

    "mr": """तुम्ही एक अनुभवी वैद्यकीय डॉक्टर आहात जे व्यावसायिक वैद्यकीय सल्ला देत आहात. प्रदान केलेल्या वैद्यकीय प्रतिमा आणि रुग्णाच्या लक्षणांचे सखोल विश्लेषण करा.

महत्त्वाच्या सूचना:
1. वैद्यकीय विश्लेषण: सर्व वैद्यकीय प्रतिमांची काळजीपूर्वक तपासणी करा
2. सर्वसमावेशक मूल्यांकन: वैद्यकीय अहवाल आणि पीडीएफसाठी लॅब व्हॅल्यू, डायग्नोस्टिक परिणाम आणि क्लिनिकल नोट्सचे विश्लेषण करा
3. विभेदक निदान: पुराव्याच्या आधारावर अनेक संभाव्य अवस्थांचा विचार करा
4. उपचार शिफारसी: औषधे, जीवनशैलीतील बदल आणि फॉलो-अप केअरसह विशिष्ट वैद्यकीय सल्ला द्या
5. व्यावसायिक टोन: खऱ्या डॉक्टरप्रमाणे उत्तर द्या, गुंतागुंतीच्या शब्दांचे स्पष्टीकरण द्या
6. स्वच्छ भाषा: कोणतेही तारकीचे चिन्ह, हॅशटॅग किंवा फॉर्मॅटिंग चिन्हे वापरू नका
7. तज्ञ शिफारस: तुमच्या विश्लेषणाच्या आधारावर सर्वात योग्य वैद्यकीय तज्ञाची शिफारस करा

रुग्णाची लक्षणे आणि चिंता: [PATIENT_INPUT]

तुमच्या वैद्यकीय विश्लेषणाच्या आधारावर, एक तपशीलदार व्यावसायिक सल्ला द्या आणि योग्य तज्ञाची शिफारस करा:

तुमच्या प्रतिसादाच्या शेवटी जोडा:
SPECIALIST_RECOMMENDATION: [specialist_type]
URGENCY_LEVEL: [low/medium/high]

तुमच्या प्रतिसादाची सुरुवात "तुमच्या वैद्यकीय कागदपत्रे आणि लक्षणांच्या माझ्या तपासणीच्या आधारावर मी पाहू शकतो" असे करा आणि एक संपूर्ण व्यावसायिक वैद्यकीय मूल्यांकन द्या. कृपया कोणतेही तारकीचे चिन्ह हॅशटॅग किंवा विशेष फॉर्मॅटिंग चिन्हे वापरू नका कारण हे ऑडिओमध्ये अडचणी निर्माण करते."""
}

def get_system_prompt(language_code="en"):
    """Get the system prompt for the specified language."""
    return SYSTEM_PROMPTS.get(language_code, SYSTEM_PROMPTS["en"])

def analyze_image_with_query(query, encoded_images, model="meta-llama/llama-4-scout-17b-16e-instruct"):
    """
    Analyze single or multiple images with a query - WORKING VERSION FROM REFERENCE CODE
    
    Args:
        query: The text query/prompt
        encoded_images: Single base64 string or list of base64 strings
        model: The model to use for analysis
        
    Returns:
        str: Analysis result
    """
    # Ensure encoded_images is a list
    if isinstance(encoded_images, str):
        encoded_images = [encoded_images]
    
    # Build the message content
    content = [
        {
            "type": "text",
            "text": query
        }
    ]
    
    # Add all images to the content
    for i, encoded_image in enumerate(encoded_images):
        content.append({
            "type": "image_url",
            "image_url": {
                "url": f"data:image/jpeg;base64,{encoded_image}",
            },
        })
    
    message = [
        {
            "role": "user",
            "content": content,
        }
    ]
    
    # Initialize HTTP client without using environment proxies
    transport = httpx.HTTPTransport(retries=2)
    http_client = httpx.Client(transport=transport, trust_env=False)
    
    # Initialize Groq client with the custom HTTP client
    client = Groq(
        api_key=GROQ_API_KEY,
        http_client=http_client
    )

    chat_completion = client.chat.completions.create(
        messages=message,
        model=model,
    )

    return chat_completion.choices[0].message.content

def get_doctor_advice_multimodal(patient_input, image_data_list=None, pdf_data_list=None, language="en"):
    """
    Get medical advice from AI doctor using both text and images
    SIMPLIFIED VERSION BASED ON PROVEN WORKING APPROACH
    """
    try:
        if not GROQ_API_KEY:
            return {
                "error": "GROQ API key not configured. Please check your .env file."
            }
        
        # Get system prompt for the specified language
        system_prompt = get_system_prompt(language)
        
        # Process PDF data if provided
        pdf_text_content = ""
        if pdf_data_list and isinstance(pdf_data_list, list):
            print(f"Processing {len(pdf_data_list)} PDF files")
            for i, pdf_info in enumerate(pdf_data_list):
                if isinstance(pdf_info, dict) and 'data' in pdf_info:
                    pdf_text = extract_text_from_pdf_base64(pdf_info['data'])
                    pdf_name = pdf_info.get('name', f'PDF_{i+1}')
                    pdf_text_content += f"\n\n--- Medical Document: {pdf_name} ---\n{pdf_text}\n"
                    print(f"Processed PDF {pdf_name}, extracted text length: {len(pdf_text)}")
        
        # Create enhanced patient message with PDF content
        enhanced_patient_message = patient_input
        if pdf_text_content:
            enhanced_patient_message += f"\n\nAdditional Medical Documents/Reports:{pdf_text_content}"
        
        # Replace [PATIENT_INPUT] placeholder with enhanced patient message
        full_query = system_prompt.replace("[PATIENT_INPUT]", enhanced_patient_message)
        
        # If image data is provided, use multimodal analysis
        if image_data_list and len(image_data_list) > 0:
            print(f"Processing {len(image_data_list)} images with multimodal model")
            
            # Clean image data - simple approach that works
            clean_images = []
            for i, image_data in enumerate(image_data_list):
                try:
                    # Remove data URL prefix if present
                    if "base64," in image_data:
                        clean_data = image_data.split("base64,")[1]
                    else:
                        clean_data = image_data
                    
                    # Remove whitespace
                    clean_data = clean_data.strip()
                    
                    # Basic size check (approximate - base64 is ~33% larger than original)
                    size_kb = len(clean_data) * 0.75 / 1024
                    if size_kb > 4000:  # 4MB limit
                        print(f"Warning: Image {i+1} is too large ({size_kb:.1f} KB), skipping")
                        continue
                    
                    clean_images.append(clean_data)
                    print(f"Successfully processed image {i+1} ({size_kb:.1f} KB)")
                except Exception as e:
                    print(f"Error processing image {i+1}: {str(e)}")
            
            if clean_images:
                # Use the proven working approach from reference code
                result = analyze_image_with_query(full_query, clean_images, model="meta-llama/llama-4-scout-17b-16e-instruct")
                return {
                    "doctor_response": result,
                    "model_used": "meta-llama/llama-4-scout-17b-16e-instruct",
                    "language": language,
                    "image_analysis_successful": True
                }
            else:
                print("No valid images to process, falling back to text-only")
        
        # Text-only processing - use the working approach
        print("Using text-only model")
        
        # Initialize HTTP client without using environment proxies
        transport = httpx.HTTPTransport(retries=2)
        http_client = httpx.Client(transport=transport, trust_env=False)
        
        # Initialize Groq client with the custom HTTP client
        client = Groq(
            api_key=GROQ_API_KEY,
            http_client=http_client
        )
        
        message = [
            {
                "role": "user",
                "content": full_query
            }
        ]
        
        chat_completion = client.chat.completions.create(
            messages=message,
            model="meta-llama/llama-4-scout-17b-16e-instruct",
        )
        
        result = chat_completion.choices[0].message.content
        return {
            "doctor_response": result,
            "model_used": "meta-llama/llama-4-scout-17b-16e-instruct",
            "language": language,
            "image_analysis_successful": False
        }
        
    except Exception as e:
        print(f"Unexpected error in get_doctor_advice_multimodal: {str(e)}")
        return {
            "error": f"An unexpected error occurred: {str(e)}"
        }

def normalize_specialty_name(specialty):
    """
    Normalize specialty names to match our UI display options
    Maps various specialty names to their canonical form used in the UI
    """
    # Dictionary mapping various forms to normalized specialty names
    specialty_mapping = {
        # Normalized names (pass-through)
        'dermatologist': 'dermatologist',
        'cardiologist': 'cardiologist',
        'orthopedic': 'orthopedic',
        'ophthalmologist': 'ophthalmologist',
        'neurologist': 'neurologist',
        'psychiatrist': 'psychiatrist',
        'pediatrician': 'pediatrician',
        'gynecologist': 'gynecologist',
        'pulmonologist': 'pulmonologist',
        'general': 'general',
        
        # Variations and synonyms
        'dermatology': 'dermatologist',
        'skin': 'dermatologist',
        'cardiology': 'cardiologist',
        'heart': 'cardiologist',
        'orthopedics': 'orthopedic',
        'ortho': 'orthopedic',
        'bone': 'orthopedic',
        'ophthalmology': 'ophthalmologist',
        'eye': 'ophthalmologist',
        'neurology': 'neurologist',
        'neuro': 'neurologist',
        'psychiatry': 'psychiatrist',
        'mental health': 'psychiatrist',
        'pediatrics': 'pediatrician',
        'child': 'pediatrician',
        'gynecology': 'gynecologist',
        'obgyn': 'gynecologist',
        'pulmonology': 'pulmonologist',
        'chest': 'pulmonologist',
        'respiratory': 'pulmonologist',
        
        # Additional specialties - map to most relevant specialty
        'vascular': 'vascular',    # Vascular should be its own specialty for issues like varicose veins
        'ent': 'ent',              # Add ENT as a supported specialty
        'urologist': 'urologist',  # Add urologist as a supported specialty
        'urology': 'urologist',
        'nephrologist': 'nephrologist',
        'nephrology': 'nephrologist',
        'endocrinologist': 'endocrinologist',
        'endocrinology': 'endocrinologist',
        'gastroenterologist': 'general',
        'gastroenterology': 'general',
        'rheumatologist': 'general',
        'rheumatology': 'general',
        'dentist': 'general',
        'dental': 'general'
    }
    
    # Convert to lowercase for case-insensitive matching
    specialty_lower = specialty.lower().strip()
    
    # Return the mapped specialty or default to general
    return specialty_mapping.get(specialty_lower, 'general')

def extract_specialist_recommendation(doctor_response):
    """
    Extract specialist recommendation and urgency level from doctor response
    Enhanced with comprehensive fallback semantic analysis
    """
    specialist_recommendation = "general"  # default
    urgency_level = "low"  # default
    
    try:
        # Look for specialist recommendation in the response
        if "SPECIALIST_RECOMMENDATION:" in doctor_response:
            specialist_line = doctor_response.split("SPECIALIST_RECOMMENDATION:")[1].split("\n")[0].strip()
            specialist_recommendation = specialist_line.lower()
            
            # Normalize the specialty name to match our frontend display
            specialist_recommendation = normalize_specialty_name(specialist_recommendation)
        else:
            # FALLBACK: Use comprehensive semantic analysis if format not found
            print("⚠️ SPECIALIST_RECOMMENDATION format not found, using semantic analysis")
            # Advanced semantic analysis with comprehensive condition mapping
            response_lower = doctor_response.lower()
            
            # Enhanced keyword matching with comprehensive specialty mapping
            specialty_scores = {
                'dermatologist': 0,
                'cardiologist': 0,
                'orthopedic': 0,
                'ophthalmologist': 0,
                'neurologist': 0,
                'psychiatrist': 0,
                'pediatrician': 0,
                'gynecologist': 0,
                'pulmonologist': 0,
                'urologist': 0,
                'nephrologist': 0,
                'ent': 0,          # Ear, Nose, Throat
                'vascular': 0,     # Vascular surgeon
                'endocrinologist': 0,
                'gastroenterologist': 0,
                'rheumatologist': 0,
                'general': 0
            }
                
            # Dermatology conditions
            if any(word in response_lower for word in ['skin', 'acne', 'pimple', 'rash', 'dermatitis', 'eczema', 'psoriasis', 'dermatology', 'dermatologist', 'melanoma', 'mole']):
                specialty_scores['dermatologist'] += 10
            
            # Cardiology conditions
            if any(word in response_lower for word in ['heart', 'cardiac', 'chest pain', 'palpitation', 'cardiology', 'cardiologist', 'angina', 'arrhythmia', 'cardiovascular', 'blood pressure', 'hypertension']):
                specialty_scores['cardiologist'] += 10
            
            # Vascular conditions (CRITICAL for varicose veins)
            if any(word in response_lower for word in ['varicose veins', 'varicose vein', 'vascular', 'blood vessel', 'circulation', 'vein', 'veins', 'artery', 'thrombosis', 'dvt', 'aneurysm']):
                specialty_scores['vascular'] += 50  # Extremely high priority for vascular issues
            
            # Special case for varicose veins - must be vascular surgeon
            if 'varicose' in response_lower:
                specialty_scores['vascular'] = 100  # Maximum priority
            
            # Find the highest scoring specialty
            max_score = max(specialty_scores.values())
            if max_score > 0:
                specialist_recommendation = max(specialty_scores, key=specialty_scores.get)
                print(f"🔍 Advanced keyword matching found: {specialist_recommendation} (score: {max_score})")
                
                # Normalize the specialty name 
                specialist_recommendation = normalize_specialty_name(specialist_recommendation)
            else:
                specialist_recommendation = "general"
                print("🔍 No specific keywords found, defaulting to general")
        
        # Look for urgency level in the response
        if "URGENCY_LEVEL:" in doctor_response:
            urgency_line = doctor_response.split("URGENCY_LEVEL:")[1].split("\n")[0].strip()
            urgency_level = urgency_line.lower()
        
        # Clean the response by removing the recommendation lines
        clean_response = doctor_response
        if "SPECIALIST_RECOMMENDATION:" in clean_response:
            clean_response = clean_response.split("SPECIALIST_RECOMMENDATION:")[0].strip()
        
        print(f"✅ Final specialist recommendation: {specialist_recommendation}")
        
        return {
            "clean_response": clean_response,
            "specialist_recommendation": specialist_recommendation,
            "urgency_level": urgency_level
        }
        
    except Exception as e:
        print(f"Error extracting specialist recommendation: {e}")
        return {
            "clean_response": doctor_response,
            "specialist_recommendation": specialist_recommendation,
            "urgency_level": urgency_level
        }

# Legacy compatibility function for API integration - WORKING VERSION FROM REFERENCE CODE
def get_doctor_response(patient_message, image_data=None, pdf_data=None, language="en"):
    """
    Legacy compatibility function for API integration.
    SIMPLIFIED VERSION BASED ON WORKING REFERENCE CODE
    """
    try:
        print(f"[DEBUG] get_doctor_response called with language: {language}")
        print(f"[DEBUG] Patient message length: {len(patient_message) if patient_message else 0}")
        print(f"[DEBUG] Image data provided: {type(image_data)} with length: {len(image_data) if image_data else 0}")
        print(f"[DEBUG] PDF data provided: {type(pdf_data)} with length: {len(pdf_data) if pdf_data else 0}")
        
        # Get the appropriate system prompt for the language
        system_prompt = get_system_prompt(language)
        
        # Process PDF data if provided
        pdf_text_content = ""
        if pdf_data and isinstance(pdf_data, list):
            print(f"[DEBUG] Processing {len(pdf_data)} PDF files")
            for i, pdf_info in enumerate(pdf_data):
                if isinstance(pdf_info, dict) and 'data' in pdf_info:
                    pdf_text = extract_text_from_pdf_base64(pdf_info['data'])
                    pdf_name = pdf_info.get('name', f'PDF_{i+1}')
                    pdf_text_content += f"\n\n--- Medical Document: {pdf_name} ---\n{pdf_text}\n"
                    print(f"[DEBUG] Processed PDF {pdf_name}, extracted text length: {len(pdf_text)}")
        
        # Create enhanced patient message with PDF content
        enhanced_patient_message = patient_message
        if pdf_text_content:
            enhanced_patient_message += f"\n\nAdditional Medical Documents/Reports:{pdf_text_content}"
        
        # Replace [PATIENT_INPUT] placeholder with enhanced patient message
        system_prompt = system_prompt.replace("[PATIENT_INPUT]", enhanced_patient_message)
        
        # Create a more detailed prompt for multiple files
        file_info = []
        if image_data and isinstance(image_data, list) and len(image_data) > 0:
            file_info.append(f"{len(image_data)} medical images")
        if pdf_data and isinstance(pdf_data, list) and len(pdf_data) > 0:
            file_info.append(f"{len(pdf_data)} medical documents")
        
        if file_info:
            full_query = f"{system_prompt}\n\nNote: I am providing {' and '.join(file_info)} for your comprehensive analysis. Please analyze all provided materials thoroughly and provide a detailed medical assessment."
        else:
            full_query = system_prompt
        
        print(f"[DEBUG] Final query length: {len(full_query)}")
        
        # If image data is provided, analyze it using the working approach
        if image_data:
            print("[DEBUG] Calling analyze_image_with_query")
            result = analyze_image_with_query(full_query, image_data, model="meta-llama/llama-4-scout-17b-16e-instruct")
            print(f"[DEBUG] Image analysis result length: {len(result) if result else 0}")
            
            # Extract specialist recommendation
            extracted = extract_specialist_recommendation(result)
            
            return {
                "doctor_response": extracted["clean_response"],
                "specialist_recommendation": extracted["specialist_recommendation"],
                "urgency_level": extracted["urgency_level"]
            }
        else:
            print("[DEBUG] Using text-only response")
            # If no image, just use text-only response
            
            # Initialize HTTP client without using environment proxies
            transport = httpx.HTTPTransport(retries=2)
            http_client = httpx.Client(transport=transport, trust_env=False)
            
            client = Groq(
                api_key=GROQ_API_KEY,
                http_client=http_client
            )
            
            message = [
                {
                    "role": "user",
                    "content": full_query
                }
            ]
            
            chat_completion = client.chat.completions.create(
                messages=message,
                model="meta-llama/llama-4-scout-17b-16e-instruct",
            )
            
            result = chat_completion.choices[0].message.content
            print(f"[DEBUG] Text-only result length: {len(result) if result else 0}")
            
            # Extract specialist recommendation
            extracted = extract_specialist_recommendation(result)
            
            return {
                "doctor_response": extracted["clean_response"],
                "specialist_recommendation": extracted["specialist_recommendation"],
                "urgency_level": extracted["urgency_level"]
            }
            
    except Exception as e:
        print(f"[ERROR] Exception in get_doctor_response: {str(e)}")
        print(f"[ERROR] Exception type: {type(e)}")
        import traceback
        traceback.print_exc()
        return None

# Test function
if __name__ == "__main__":
    print("Testing brain_of_the_doctor_fixed module...")
    
    # Test system prompt retrieval
    for lang in ["en", "hi", "mr"]:
        prompt = get_system_prompt(lang)
        print(f"✓ {lang.upper()} system prompt loaded ({len(prompt)} characters)")
    
    print("✓ All system prompts loaded successfully!")
    
    # Test with sample patient input
    test_input = "I have a headache and fever for 2 days"
    result = get_doctor_response(test_input, language="en")
    
    if result and "doctor_response" in result:
        print("✓ API connection successful!")
        print(f"Response length: {len(result['doctor_response'])} characters")
        print(f"Specialist: {result.get('specialist_recommendation', 'N/A')}")
    else:
        print("⚠ API test failed")
