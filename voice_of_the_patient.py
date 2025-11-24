#step1 : Setup Audio recorder (ffmpeg & portaudio)

import os
import logging
import httpx
import re
from groq import Groq
from dotenv import load_dotenv

# Configure logging
logging.basicConfig(level=logging.INFO,format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Load environment variables
load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")

# Common transcription corrections for Marathi and Hindi
TRANSCRIPTION_CORRECTIONS = {
    'mr': {
        # Common misheard words in Marathi
        'माला': ['मला', 'माळा', 'मालाह'],
        'मला': ['माला', 'मलाह', 'मलां'],
        'काय': ['काई', 'काइ', 'कै'],
        'झाले': ['जाले', 'जाळे', 'झालं'],
        'आहे': ['आहै', 'आये', 'आहेत'],
        'छातीत': ['चांदात', 'छाती', 'छातित'],
        'अंगात': ['अंगत', 'अंगाते', 'अंगामध्ये'],
        'आज': ['बगुन', 'बघुन', 'आजं'],
        'बघून': ['बगुन', 'बग्न', 'बाघुन'],
        'समस्या': ['समस्या', 'समसिया', 'समस्यां'],
        'वैद्यकीय': ['वैद्य', 'वैद्यकिय', 'वैदिकीय'],
        'तपासणी': ['तपासनी', 'तपास', 'तपासण्या'],
        'लक्षणे': ['लक्षणं', 'लक्षन', 'लक्षण'],
        'दुखते': ['दुखतं', 'दुखात', 'दुखत'],
        'त्रास': ['त्रासं', 'त्रासत', 'त्रास'],
    },
    'hi': {
        # Common misheard words in Hindi
        'मुझे': ['मुझ', 'मुझको', 'मुझसे'],
        'क्या': ['क्यां', 'कै', 'क्या'],
        'हुआ': ['हुवा', 'हुया', 'हुवा'],
        'है': ['हैं', 'हे', 'है'],
        'छाती': ['छाति', 'छातीं', 'छात'],
        'आज': ['आजं', 'आज़', 'आज'],
        'देखकर': ['देख', 'देखकरके', 'देखकर'],
        'समस्या': ['समसिया', 'समस्यां', 'समस्या'],
        'जांच': ['जाँच', 'जान्च', 'जांच'],
        'लक्षण': ['लक्षणं', 'लछन', 'लक्षण'],
        'दर्द': ['दर्दं', 'दरद', 'दर्द'],
        'परेशानी': ['परेशनी', 'परेशानीं', 'परेशानी'],
    }
}

def improve_transcription(text, language_code="en"):
    """
    Improve transcription accuracy by correcting common misheard words
    especially for Marathi and Hindi languages.
    """
    if language_code not in TRANSCRIPTION_CORRECTIONS:
        return text
    
    corrections = TRANSCRIPTION_CORRECTIONS[language_code]
    improved_text = text
    
    # Apply corrections
    for correct_word, variations in corrections.items():
        for variation in variations:
            # Case-insensitive replacement
            pattern = r'\b' + re.escape(variation) + r'\b'
            improved_text = re.sub(pattern, correct_word, improved_text, flags=re.IGNORECASE)
    
    # Additional cleanup for better medical context
    if language_code == 'mr':
        # Fix common medical term misunderstandings
        improved_text = re.sub(r'\b(माला|मला)\s+(काय|काई)\s+(जाले|झाले)\b', 
                              'मला काय झाले', improved_text, flags=re.IGNORECASE)
        improved_text = re.sub(r'\b(बगुन|आज)\s+(माला|मला)\b', 
                              'आज मला', improved_text, flags=re.IGNORECASE)
        
        # Fix common misinterpretations where English words creep in
        improved_text = re.sub(r'\bThe patient may mention\b.*?symptoms\.?\s*', '', improved_text, flags=re.IGNORECASE)
        improved_text = re.sub(r'\bbody parts,?\s*pain,?\s*medical conditions,?\s*and symptoms\.?\s*', '', improved_text, flags=re.IGNORECASE)
        
    elif language_code == 'hi':
        # Fix common medical term misunderstandings for Hindi
        improved_text = re.sub(r'\b(मुझे|मुझको)\s+(क्या|क्यां)\s+(हुआ|हुवा)\b', 
                              'मुझे क्या हुआ', improved_text, flags=re.IGNORECASE)
        improved_text = re.sub(r'\b(आज|आजं)\s+(मुझे|मुझको)\b', 
                              'आज मुझे', improved_text, flags=re.IGNORECASE)
        
        # Fix common misinterpretations where English words creep in
        improved_text = re.sub(r'\bThe patient may mention\b.*?symptoms\.?\s*', '', improved_text, flags=re.IGNORECASE)
        improved_text = re.sub(r'\bbody parts,?\s*pain,?\s*medical conditions,?\s*and symptoms\.?\s*', '', improved_text, flags=re.IGNORECASE)
    
    elif language_code == 'hi':
        # Fix common medical term misunderstandings
        improved_text = re.sub(r'\b(मुझे|मुझको)\s+(क्या|कै)\s+(हुआ|हुवा)\b', 
                              'मुझे क्या हुआ', improved_text, flags=re.IGNORECASE)
    
    return improved_text

# Use the already loaded GROQ_API_KEY from the top of the file
# GROQ_API_KEY was already loaded at line 15 with load_dotenv()

# Explicitly create an httpx client that does NOT trust the environment's proxy settings.
# This is a robust way to avoid proxy-related issues inside Docker.
transport = httpx.HTTPTransport(retries=2)
http_client = httpx.Client(transport=transport, trust_env=False)

client = Groq(
    api_key=GROQ_API_KEY,
    http_client=http_client,
)

def transcribe_with_groq(audio_path, language_code="en"):
    """
    Transcribes the given audio file using the Groq API with improved accuracy
    for Marathi and Hindi languages.
    
    Args:
        audio_path: Path to the audio file
        language_code: ISO language code ("en", "hi", "mr") for directing Whisper to use 
                      a specific language model. Uses standard ISO codes directly.
    """
    stt_model = "whisper-large-v3"
    if not GROQ_API_KEY:
        logger.error("GROQ_API_KEY not found.")
        return "ERROR: Groq API key is not configured."

    if not audio_path or not os.path.exists(audio_path):
        logger.warning(f"No audio path provided or file does not exist: {audio_path}")
        return "ERROR: No audio file submitted or file not found."

    try:
        # Language-specific prompts to improve transcription accuracy
        prompts = {
            "en": "This is a medical consultation where a patient is describing their symptoms and health concerns to a doctor. The patient may mention body parts, pain, medical conditions, and symptoms.",
            "hi": "यह एक चिकित्सा परामर्श है जहाँ एक मरीज़ अपने लक्षणों और स्वास्थ्य संबंधी चिंताओं के बारे में डॉक्टर को बता रहा है। मरीज़ शरीर के अंगों, दर्द, चिकित्सा स्थितियों और लक्षणों का उल्लेख कर सकता है।",
            "mr": "हे एक वैद्यकीय सल्लामसलत आहे जिथे एक रुग्ण त्यांच्या लक्षणांचे आणि आरोग्याच्या समस्यांचे वर्णन डॉक्टरांना करत आहे. रुग्ण शरीराचे अवयव, वेदना, वैद्यकीय स्थिती आणि लक्षणांचा उल्लेख करू शकतो."
        }
        
        # Get the appropriate prompt for the language
        prompt = prompts.get(language_code, prompts["en"])
        
        logger.info(f"Using language code: {language_code}")
        logger.info(f"Using prompt: {prompt[:100]}...")
        
        # Open the audio file and send to Groq API
        with open(audio_path, "rb") as file:
            # If language code is specified, pass it as a parameter for better accuracy
            if language_code:
                transcription = client.audio.transcriptions.create(
                    file=(os.path.basename(audio_path), file.read()),
                    model=stt_model,
                    language=language_code,
                    prompt=prompt
                )
            else:
                # If no language specified, let Whisper auto-detect
                transcription = client.audio.transcriptions.create(
                    file=(os.path.basename(audio_path), file.read()),
                    model=stt_model
                )
        
        # Get the raw transcription
        raw_text = transcription.text
        logger.info(f"Raw transcription: {raw_text}")
        
        # Improve transcription accuracy for local languages
        improved_text = improve_transcription(raw_text, language_code)
        logger.info(f"Improved transcription: {improved_text}")
        
        logger.info("Transcription successful.")
        return improved_text
        
    except Exception as e:
        logger.error(f"An error occurred during transcription: {e}")
        return f"ERROR: An error occurred during transcription: {e}"

# Test the complete workflow
if __name__ == "__main__":
    try:
        audio_filepath="patient_voice_test_for_patient.wav"
        
        # Transcribe the recorded audio
        patient_text = transcribe_with_groq(audio_filepath)
        
        if patient_text:
            print(f"\nPatient said: {patient_text}")
        else:
            print("Failed to transcribe audio")
            
    except FileNotFoundError:
        print(f"Audio file {audio_filepath} not found. Make sure recording completed successfully.")
    except Exception as e:
        logger.error(f"An error occurred: {e}")

