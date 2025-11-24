# step1: Setup GROQ API Key
import os
from dotenv import load_dotenv
import base64
import io

# Load environment variables from .env file
load_dotenv()

# System prompts for different languages
SYSTEM_PROMPTS = {
    "en": """You are an experienced triage nurse and medical doctor providing professional medical consultation and preliminary assessment. Analyze the provided medical images and patient symptoms thoroughly to determine urgency level and appropriate care pathway.

Important instructions:
1. Medical Analysis: Carefully examine all medical images for abnormalities, pathology, and clinical findings
2. Comprehensive Assessment: For medical reports/PDFs, analyze lab values, diagnostic results, imaging findings, and clinical notes
3. Triage Assessment: Determine urgency level (low/medium/high) based on symptom severity, vital signs, and clinical presentation
4. Differential Diagnosis: Consider multiple possible conditions based on evidence
5. Treatment Recommendations: Provide specific, actionable medical advice including medications, lifestyle changes, and follow-up care
6. Professional Tone: Respond like a real triage nurse and doctor, using medical terminology appropriately but explaining complex terms
7. Structured Response: Address symptoms, findings, urgency assessment, diagnosis, and treatment plan systematically
8. Specialist Recommendation: Based on your analysis, recommend the most appropriate medical specialist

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
- For general symptoms or unclear conditions: "general"

At the end of your response, add:
SPECIALIST_RECOMMENDATION: [specialist_type]
URGENCY_LEVEL: [low/medium/high]

Start your response with "Based on my examination of your medical documents and symptoms, I can observe..." and provide a complete, professional medical assessment. Do not use markdown formatting.""",

    "hi": """आप एक अनुभवी ट्राइएज नर्स और चिकित्सा डॉक्टर हैं जो पेशेवर चिकित्सा परामर्श और प्रारंभिक मूल्यांकन प्रदान कर रहे हैं। प्रदान किए गए चिकित्सा चित्रों और रोगी के लक्षणों का पूरी तरह से विश्लेषण करें।

महत्वपूर्ण निर्देश:
1. चिकित्सा विश्लेषण: सभी चिकित्सा चित्रों की सावधानीपूर्वक जांच करें
2. व्यापक मूल्यांकन: चिकित्सा रिपोर्ट और पीडीएफ के लिए, लैब वैल्यू, डायग्नोस्टिक परिणाम और क्लिनिकल नोट्स का विश्लेषण करें
3. ट्राइएज मूल्यांकन: लक्षणों की गंभीरता और वाइटल साइन के आधार पर तात्कालिकता स्तर (कम/मध्यम/उच्च) निर्धारित करें
4. विभेदक निदान: साक्ष्य के आधार पर कई संभावित स्थितियों पर विचार करें
5. उपचार सिफारिशें: दवाओं, जीवनशैली में बदलाव और फॉलो-अप देखभाल सहित विशिष्ट चिकित्सा सलाह प्रदान करें
6. पेशेवर टोन: एक वास्तविक ट्राइएज नर्स और डॉक्टर की तरह जवाब दें, जटिल शब्दों को समझाएं
7. स्वच्छ भाषा: कोई भी तारकीचे चिन्ह, हैशटैग या फॉर्मेटिंग चिन्ह का उपयोग न करें
8. विशेषज्ञ सिफारिश: अपने विश्लेषण के आधार पर सबसे उपयुक्त चिकित्सा विशेषज्ञ की सिफारिश करें

रोगी के लक्षण और चिंताएं: [PATIENT_INPUT]

अपने चिकित्सा विश्लेषण के आधार पर, एक विस्तृत पेशेवर परामर्श प्रदान करें और उपयुक्त विशेषज्ञ की सिफारिश करें:

**विशेषज्ञ सिफारिश दिशानिर्देश:**
- त्वचा की स्थिति के लिए: "dermatologist"
- हृदय की समस्याओं के लिए: "cardiologist"
- हड्डी/जोड़ों की समस्याओं के लिए: "orthopedic"
- आंख/दृष्टि की समस्याओं के लिए: "ophthalmologist"
- मस्तिष्क/न्यूरोलॉजिकल समस्याओं के लिए: "neurologist"
- मानसिक स्वास्थ्य के लिए: "psychiatrist"
- बच्चों के स्वास्थ्य के लिए: "pediatrician"
- महिलाओं के स्वास्थ्य के लिए: "gynecologist"
- फेफड़ों की समस्याओं के लिए: "pulmonologist"
- किडनी स्टोन, मूत्र समस्याओं के लिए: "urologist"
- किडनी की बीमारी, किडनी फेल्योर के लिए: "nephrologist"
- सामान्य लक्षणों के लिए: "general"

अपनी प्रतिक्रिया के अंत में जोड़ें:
SPECIALIST_RECOMMENDATION: [specialist_type]
URGENCY_LEVEL: [low/medium/high]

अपनी प्रतिक्रिया की शुरुआत "आपके चिकित्सा दस्तावेजों और लक्षणों की मेरी जांच के आधार पर मैं देख सकता हूं" से करें और एक संपूर्ण पेशेवर चिकित्सा मूल्यांकन प्रदान करें। कृपया कोई भी तारकीचे चिन्ह हैशटैग या विशेष फॉर्मेटिंग चिन्ह का उपयोग न करें क्योंकि यह ऑडियो में समस्याएं पैदा करता है।""",

    "mr": """तुम्ही एक अनुभवी ट्राइएज नर्स आणि वैद्यकीय डॉक्टर आहात जे व्यावसायिक वैद्यकीय सल्ला आणि प्राथमिक मूल्यांकन देत आहात. प्रदान केलेल्या वैद्यकीय प्रतिमा आणि रुग्णाच्या लक्षणांचे सखोल विश्लेषण करा.

महत्त्वाच्या सूचना:
1. वैद्यकीय विश्लेषण: सर्व वैद्यकीय प्रतिमांची काळजीपूर्वक तपासणी करा
2. सर्वसमावेशक मूल्यांकन: वैद्यकीय अहवाल आणि पीडीएफसाठी लॅब व्हॅल्यू, डायग्नोस्टिक परिणाम आणि क्लिनिकल नोट्सचे विश्लेषण करा
3. ट्राइएज मूल्यांकन: लक्षणांची गंभीरता आणि व्हाइटल साइन्स यावर आधारित तात्कालिकता पातळी (कमी/मध्यम/उच्च) निश्चित करा
4. विभेदक निदान: पुराव्याच्या आधारावर अनेक संभाव्य अवस्थांचा विचार करा
5. उपचार शिफारसी: ौषधे, जीवनशैलीतील बदल आणि फॉलो-अप केअरसह विशिष्ट वैद्यकीय सल्ला द्या
6. व्यावसायिक टोन: खर्या ट्राइएज नर्स आणि डॉक्टरप्रमाणे उत्तर द्या, गुंतागुंतीच्या शब्दांचे स्पष्टीकरण द्या
7. स्वच्छ भाषा: कोणतेही तारकीचे चिन्ह, हॅशटॅग किंवा फॉर्मॅटिंग चिन्हे वापरू नका
8. तज्ञ शिफारस: तुमच्या विश्लेषणाच्या आधारावर सर्वात योग्य वैद्यकीय तज्ञाची शिफारस करा

रुग्णाची लक्षणे आणि चिंता समजावून घेताना कृपया खालील सामान्य चुकांकडे लक्ष द्या:
- "माला" म्हणजे "मला" (मला)
- "चांदात" म्हणजे संभवतः "छातीत" किंवा "अंगात"  
- "काई जाले" म्हणजे "काय झाले" (काय समस्या आहे)
- "बगुन" म्हणजे "आज" किंवा "बघून"

रुग्णाची लक्षणे आणि चिंता: [PATIENT_INPUT]

तुमच्या वैद्यकीय विश्लेषणाच्या आधारावर, एक तपशीलदार व्यावसायिक सल्ला द्या आणि योग्य तज्ञाची शिफारस करा:

**तज्ञ शिफारस मार्गदर्शन:**
- त्वचेच्या समस्यांसाठी: "dermatologist"
- हृदयाच्या समस्यांसाठी: "cardiologist"
- हाडे/सांधे समस्यांसाठी: "orthopedic"
- डोळे/दृष्टी समस्यांसाठी: "ophthalmologist"
- मेंदू/न्यूरोलॉजिकल समस्यांसाठी: "neurologist"
- मानसिक आरोग्यासाठी: "psychiatrist"
- मुलांच्या आरोग्यासाठी: "pediatrician"
- स्त्रियांच्या आरोग्यासाठी: "gynecologist"
- फुफ्फुसाच्या समस्यांसाठी: "pulmonologist"
- किडनी स्टोन, मूत्र समस्यांसाठी: "urologist"
- किडनी आजार, किडनी निकामी होण्यासाठी: "nephrologist"
- सामान्य लक्षणांसाठी: "general"

तुमच्या प्रतिसादाच्या शेवटी जोडा:
SPECIALIST_RECOMMENDATION: [specialist_type]
URGENCY_LEVEL: [low/medium/high]

तुमच्या प्रतिसादाची सुरुवात "तुमच्या वैद्यकीय कागदपत्रे आणि लक्षणांच्या माझ्या तपासणीच्या आधारावर मी पाहू शकतो" असे करा आणि एक संपूर्ण व्यावसायिक वैद्यकीय मूल्यांकन द्या. कृपया कोणतेही तारकीचे चिन्ह हॅशटॅग किंवा विशेष फॉर्मॅटिंग चिन्हे वापरू नका कारण हे ऑडिओमध्ये अडचणी निर्माण करते."""
}

def get_system_prompt(language_code="en"):
    """Get the system prompt for the specified language."""
    return SYSTEM_PROMPTS.get(language_code, SYSTEM_PROMPTS["en"])

# ✅ FIXED: Use correct working models from environment variables
GROQ_API_KEY = os.environ.get("GROQ_API_KEY")

# Models that are confirmed working from our tests
STT_MODEL = os.environ.get("STT_MODEL", "whisper-large-v3")
AI_TEXT_MODEL = os.environ.get("AI_TEXT_MODEL", "llama-3.3-70b-versatile")  # ✅ WORKING MODEL
AI_VISION_MODEL = os.environ.get("AI_VISION_MODEL", "meta-llama/llama-4-scout-17b-16e-instruct")  # ✅ WORKING MODEL

if not GROQ_API_KEY:
    print("Warning: GROQ_API_KEY not found. Please set it in .env file")

def get_doctor_advice_multimodal(patient_input, image_data_list=None, pdf_data_list=None, language="en"):
    """
    Get medical advice from AI doctor using both text and images
    ✅ RESTORED: Clean, working implementation
    """
    try:
        from groq import Groq
        
        if not GROQ_API_KEY:
            return {
                "error": "GROQ API key not configured. Please check your .env file."
            }
        
        # Initialize Groq client - SIMPLE AND CLEAN
        client = Groq(api_key=GROQ_API_KEY)
        
        # Prepare the content array for the API call
        content = []
        
        # Get system prompt for the specified language
        system_prompt = get_system_prompt(language)
        
        # Replace the placeholder with actual patient input
        system_prompt_with_input = system_prompt.replace("[PATIENT_INPUT]", patient_input)
        
        # Add the main text content
        content.append({
            "type": "text",
            "text": system_prompt_with_input
        })
        
        # Process images if provided
        if image_data_list:
            for i, image_data in enumerate(image_data_list):
                try:
                    # Add image to content
                    content.append({
                        "type": "image_url",
                        "image_url": {
                            "url": f"data:image/jpeg;base64,{image_data}"
                        }
                    })
                except Exception as e:
                    print(f"Error processing image {i+1}: {str(e)}")
        
        # Process PDFs if provided (convert to text or extract information)
        if pdf_data_list:
            try:
                import PyPDF2
                import tempfile
                
                for i, pdf_info in enumerate(pdf_data_list):
                    try:
                        pdf_name = pdf_info.get('name', f'document_{i+1}.pdf')
                        pdf_data = pdf_info.get('data', pdf_info)  # Handle both formats
                        
                        # Decode base64 PDF data
                        pdf_bytes = base64.b64decode(pdf_data)
                        
                        # Create a temporary file to read the PDF
                        with tempfile.NamedTemporaryFile(delete=False, suffix='.pdf') as temp_file:
                            temp_file.write(pdf_bytes)
                            temp_file_path = temp_file.name
                        
                        # Extract text from PDF
                        with open(temp_file_path, 'rb') as file:
                            pdf_reader = PyPDF2.PdfReader(file)
                            pdf_text = ""
                            for page in pdf_reader.pages:
                                pdf_text += page.extract_text() + "\n"
                        
                        # Clean up temp file
                        os.unlink(temp_file_path)
                        
                        # Add PDF content to the analysis
                        if pdf_text.strip():
                            content.append({
                                "type": "text",
                                "text": f"\n\nMedical Document '{pdf_name}' Content:\n{pdf_text[:3000]}..."  # Limit text length
                            })
                    
                    except Exception as e:
                        print(f"Error processing PDF {i+1}: {str(e)}")
                        content.append({
                            "type": "text",
                            "text": f"\n\nNote: Could not extract text from medical document '{pdf_name}'. Please ensure the document is a valid PDF with readable text."
                        })
                        
            except ImportError:
                print("PyPDF2 not installed. PDF text extraction skipped.")
                content.append({
                    "type": "text",
                    "text": "\n\nNote: PDF documents were provided but text extraction is not available. Please install PyPDF2 for PDF analysis."
                })
        
        # ✅ SMART MODEL SELECTION: Use vision model if images, text model otherwise
        selected_model = AI_VISION_MODEL if image_data_list else AI_TEXT_MODEL
        
        # Make API call to Groq - CLEAN AND SIMPLE WITH FALLBACK
        try:
            response = client.chat.completions.create(
                model=selected_model,  # ✅ Use confirmed working models
                messages=[
                    {
                        "role": "user",
                        "content": content
                    }
                ],
                max_tokens=4000,  # Increased for more detailed medical consultations
                temperature=0.1,  # Lower temperature for more consistent medical advice
            )
            
            # Extract the response text
            doctor_response = response.choices[0].message.content
            
            return {
                "doctor_response": doctor_response,
                "model_used": selected_model,
                "language": language
            }
            
        except Exception as api_error:
            error_str = str(api_error)
            print(f"Groq API call failed: {error_str}")
            
            # ✅ FALLBACK: If vision model fails with 500 error, try text-only mode
            if "500" in error_str and image_data_list and selected_model == AI_VISION_MODEL:
                print("🔄 Vision model failed with 500 error, falling back to text-only analysis...")
                
                # Remove images and try with text-only model
                text_content = [item for item in content if item["type"] == "text"]
                
                try:
                    fallback_response = client.chat.completions.create(
                        model=AI_TEXT_MODEL,  # Use text model as fallback
                        messages=[
                            {
                                "role": "user",
                                "content": text_content
                            }
                        ],
                        max_tokens=4000,
                        temperature=0.1,
                    )
                    
                    doctor_response = fallback_response.choices[0].message.content
                    
                    # Add note about fallback
                    fallback_note = "\n\n[Note: Image analysis temporarily unavailable due to server issues. Analysis based on symptoms description only.]"
                    
                    return {
                        "doctor_response": doctor_response + fallback_note,
                        "model_used": f"{AI_TEXT_MODEL} (fallback)",
                        "language": language
                    }
                    
                except Exception as fallback_error:
                    print(f"Fallback also failed: {str(fallback_error)}")
                    return {
                        "error": f"Both vision and text models failed: {str(api_error)}"
                    }
            
            return {
                "error": f"Failed to get medical advice: {str(api_error)}"
            }
            
    except ImportError:
        return {
            "error": "Groq package not installed. Please install it using: pip install groq"
        }
    except Exception as e:
        print(f"Unexpected error in get_doctor_advice_multimodal: {str(e)}")
        return {
            "error": f"An unexpected error occurred: {str(e)}"
        }

def get_doctor_advice_text_only(patient_input, language="en"):
    """
    Get medical advice from AI doctor using only text (fallback method)
    ✅ RESTORED: Clean, working implementation
    """
    try:
        from groq import Groq
        
        if not GROQ_API_KEY:
            return {
                "error": "GROQ API key not configured. Please check your .env file."
            }
        
        # Initialize Groq client
        client = Groq(api_key=GROQ_API_KEY)
        
        # Get system prompt for the specified language
        system_prompt = get_system_prompt(language)
        
        # Replace the placeholder with actual patient input
        system_prompt_with_input = system_prompt.replace("[PATIENT_INPUT]", patient_input)
        
        # Make API call to Groq (text-only model)
        response = client.chat.completions.create(
            model=AI_TEXT_MODEL,  # ✅ Use confirmed working model
            messages=[
                {
                    "role": "system",
                    "content": "You are a professional medical AI assistant providing educational medical information."
                },
                {
                    "role": "user",
                    "content": system_prompt_with_input
                }
            ],
            max_tokens=3000,  # Increased for more detailed medical consultations
            temperature=0.1,
        )
        
        # Extract the response text
        doctor_response = response.choices[0].message.content
        
        return {
            "doctor_response": doctor_response,
            "model_used": AI_TEXT_MODEL,
            "language": language
        }
        
    except Exception as e:
        print(f"Error in get_doctor_advice_text_only: {str(e)}")
        return {
            "error": f"Failed to get medical advice: {str(e)}"
        }

def extract_specialist_recommendation(doctor_response):
    """
    Extract specialist recommendation and urgency level from doctor response
    Enhanced with fallback semantic analysis
    """
    specialist_recommendation = "general"  # default
    urgency_level = "low"  # default
    
    try:
        # Look for specialist recommendation in the response
        if "SPECIALIST_RECOMMENDATION:" in doctor_response:
            specialist_line = doctor_response.split("SPECIALIST_RECOMMENDATION:")[1].split("\n")[0].strip()
            # ✅ Clean up formatting characters like **, #, etc.
            specialist_recommendation = specialist_line.lower().strip("*# \t").replace("**", "").replace("*", "")
            
            # ✅ Fix complex recommendations - extract the first valid specialty
            if " or " in specialist_recommendation:
                # Split by "or" and take the first valid specialty
                options = [opt.strip() for opt in specialist_recommendation.split(" or ")]
                for option in options:
                    if option in ["dermatologist", "cardiologist", "orthopedic", "neurologist", "pediatrician", 
                                "gynecologist", "psychiatrist", "ophthalmologist", "pulmonologist", "urologist", "nephrologist"]:
                        specialist_recommendation = option
                        break
                else:
                    specialist_recommendation = options[0] if options else "general"
            elif " and " in specialist_recommendation:
                # Split by "and" and take the first valid specialty
                options = [opt.strip() for opt in specialist_recommendation.split(" and ")]
                for option in options:
                    if option in ["dermatologist", "cardiologist", "orthopedic", "neurologist", "pediatrician", 
                                "gynecologist", "psychiatrist", "ophthalmologist", "pulmonologist", "urologist", "nephrologist"]:
                        specialist_recommendation = option
                        break
                else:
                    specialist_recommendation = options[0] if options else "general"
            
            print(f"🔧 Cleaned specialist recommendation: {specialist_recommendation}")
        else:
            # FALLBACK: Use semantic analysis if format not found
            print("⚠️ SPECIALIST_RECOMMENDATION format not found, using semantic analysis")
            try:
                # Simple semantic analysis without async
                response_lower = doctor_response.lower()
                
                # Enhanced keyword matching with scoring
                specialty_scores = {
                    'dermatology': 0,
                    'cardiology': 0,
                    'urology': 0,
                    'ophthalmology': 0,
                    'orthopedics': 0,
                    'nephrology': 0,
                    'general': 0
                }
                
                # Dermatology keywords
                if any(word in response_lower for word in ['skin', 'acne', 'pimple', 'rash', 'dermatology', 'dermatologist']):
                    specialty_scores['dermatology'] += 10
                
                # Cardiology keywords
                if any(word in response_lower for word in ['heart', 'cardiac', 'chest pain', 'cardiology', 'cardiologist']):
                    specialty_scores['cardiology'] += 10
                
                # Urology keywords (prioritize for kidney stones)
                if any(word in response_lower for word in ['kidney stone', 'kidney stones', 'stone', 'stones', 'bladder', 'urology', 'urologist']):
                    specialty_scores['urology'] += 15
                
                # Nephrology keywords (kidney disease, not stones)
                if any(word in response_lower for word in ['kidney disease', 'kidney function', 'kidney failure', 'nephrology', 'nephrologist']):
                    specialty_scores['nephrology'] += 10
                
                # Ophthalmology keywords
                if any(word in response_lower for word in ['eye', 'vision', 'sight', 'ophthalmology', 'ophthalmologist']):
                    specialty_scores['ophthalmology'] += 10
                
                # Orthopedics keywords
                if any(word in response_lower for word in ['bone', 'joint', 'fracture', 'orthopedic', 'orthopedics']):
                    specialty_scores['orthopedics'] += 10
                
                # Find the highest scoring specialty
                max_score = max(specialty_scores.values())
                if max_score > 0:
                    specialist_recommendation = max(specialty_scores, key=specialty_scores.get)
                    print(f"🔍 Keyword matching found: {specialist_recommendation} (score: {max_score})")
                else:
                    specialist_recommendation = "general"
                    print("🔍 No specific keywords found, defaulting to general")
                
            except Exception as semantic_error:
                print(f"❌ Semantic analysis failed: {semantic_error}")
                specialist_recommendation = "general"
        
        # Look for urgency level in the response
        if "URGENCY_LEVEL:" in doctor_response:
            urgency_line = doctor_response.split("URGENCY_LEVEL:")[1].split("\n")[0].strip()
            # ✅ Clean up formatting characters
            urgency_level = urgency_line.lower().strip("*# \t").replace("**", "").replace("*", "")
        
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

# ✅ RESTORED: Legacy compatibility functions for API integration
def get_doctor_response(patient_message, image_data=None, pdf_data=None, language="en"):
    """
    Legacy compatibility function for API integration.
    Maps to the new get_doctor_advice_multimodal function.
    Now returns both response and specialist recommendation.
    ✅ RESTORED: Clean, working implementation
    """
    try:
        result = get_doctor_advice_multimodal(
            patient_input=patient_message,
            image_data_list=image_data,
            pdf_data_list=pdf_data,
            language=language
        )
        
        if "error" in result:
            print(f"Error in get_doctor_response: {result['error']}")
            return None
        
        raw_response = result.get("doctor_response", "Unable to generate medical response at this time.")
        
        # Extract specialist recommendation
        extracted = extract_specialist_recommendation(raw_response)
        
        return {
            "doctor_response": extracted["clean_response"],
            "specialist_recommendation": extracted["specialist_recommendation"],
            "urgency_level": extracted["urgency_level"]
        }
        
    except Exception as e:
        print(f"Exception in get_doctor_response: {str(e)}")
        return None

def encode_image(image_path):
    """
    Legacy compatibility function for image encoding.
    Encodes an image file to base64 string.
    ✅ RESTORED: Clean, working implementation
    """
    try:
        with open(image_path, "rb") as image_file:
            return base64.b64encode(image_file.read()).decode('utf-8')
    except Exception as e:
        print(f"Error encoding image: {str(e)}")
        return None

# Test function
if __name__ == "__main__":
    print("🧠 Testing brain_of_the_doctor module...")
    
    # Test system prompt retrieval
    for lang in ["en", "hi", "mr"]:
        prompt = get_system_prompt(lang)
        print(f"✓ {lang.upper()} system prompt loaded ({len(prompt)} characters)")
    
    print("✓ All system prompts loaded successfully!")
    
    # ✅ Test with confirmed working models
    print(f"✓ Text Model: {AI_TEXT_MODEL}")
    print(f"✓ Vision Model: {AI_VISION_MODEL}")
    print(f"✓ STT Model: {STT_MODEL}")
    
    # Test with sample patient input
    test_input = "I have a headache and fever for 2 days"
    result = get_doctor_advice_text_only(test_input, "en")
    
    if "error" in result:
        print(f"⚠ API test failed: {result['error']}")
    else:
        print("✓ API connection successful!")
        print(f"Response length: {len(result['doctor_response'])} characters")
        print("🎉 HealStation AI: Doctor Assistant Brain is working perfectly!")
