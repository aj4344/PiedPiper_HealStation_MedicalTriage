# if you dont use pipenv uncomment the following:
# from dotenv import load_dotenv
# load_dotenv()

import asyncio
import edge_tts
from gtts import gTTS
import os
import re

# Function to clean text for better audio generation
def clean_text_for_audio(text, language="en"):
    """
    Clean text to remove markdown formatting and improve audio quality,
    especially for Marathi and Hindi languages.
    """
    # Remove markdown formatting
    text = re.sub(r'\*\*([^*]+)\*\*', r'\1', text)  # Remove bold **text**
    text = re.sub(r'\*([^*]+)\*', r'\1', text)      # Remove italic *text*
    text = re.sub(r'#+\s*', '', text)               # Remove headers ###
    text = re.sub(r'`([^`]+)`', r'\1', text)        # Remove code blocks
    text = re.sub(r'\[([^\]]+)\]\([^)]+\)', r'\1', text)  # Remove links [text](url)
    
    # Remove markdown lists and formatting
    text = re.sub(r'^\s*[-*+]\s+', '', text, flags=re.MULTILINE)  # Remove bullet points
    text = re.sub(r'^\s*\d+\.\s+', '', text, flags=re.MULTILINE)  # Remove numbered lists
    
    # Language-specific cleaning for better pronunciation
    if language in ['mr', 'hi']:  # Marathi and Hindi
        # Replace common markdown symbols that cause repetition
        text = re.sub(r'[#*_`~]+', ' ', text)
        # Remove excessive punctuation that causes audio issues
        text = re.sub(r'[−–—]+', '-', text)  # Replace em/en dashes with hyphen
        text = re.sub(r'•', '', text)  # Remove bullet symbols
        # Clean up whitespace
        text = re.sub(r'\s+', ' ', text)
        text = text.strip()
        
        # Improve readability for TTS
        text = text.replace('/', ' किंवा ' if language == 'mr' else ' या ')
        text = text.replace('&', ' आणि ' if language == 'mr' else ' और ')
        
    # General cleanup
    text = re.sub(r'\n\s*\n', '\n', text)  # Remove extra newlines
    text = re.sub(r'\s+', ' ', text)       # Normalize whitespace
    text = text.strip()
    
    return text

# Configuration for the doctor's voice
# Voice configurations for different languages
VOICE_CONFIG = {
    "en": {
        "edge_voice": "en-US-GuyNeural",
        "gtts_lang": "en",
        "rate": "-4%",
        "pitch": "+0Hz",
        "volume": "+0%"
    },
    "hi": {
        "edge_voice": "hi-IN-MadhurNeural",  # Hindi male voice
        "gtts_lang": "hi",
        "rate": "-2%",
        "pitch": "+0Hz",
        "volume": "+0%"
    },
    "mr": {
        "edge_voice": None,  # Edge TTS doesn't have a Marathi voice
        "gtts_lang": "mr",
        "rate": "0%",
        "pitch": "+0Hz",
        "volume": "+0%"
    }
}

# Legacy settings for backward compatibility
DOCTOR_VOICE = "en-US-GuyNeural"
VOICE_RATE = "-4%"
VOICE_PITCH = "+0Hz"
VOICE_VOLUME = "+0%"

async def _main_tts(text, output_filepath, lang='en'):
    """Asynchronous function to handle TTS generation."""
    try:
        # Attempt to use the high-quality Edge-TTS voice if available for this language
        edge_voice = VOICE_CONFIG[lang]["edge_voice"]
        
        # Only use Edge-TTS if a voice is specified for this language
        if edge_voice is not None:
            rate = VOICE_CONFIG[lang]["rate"]
            pitch = VOICE_CONFIG[lang]["pitch"]
            volume = VOICE_CONFIG[lang]["volume"]
            
            communicate = edge_tts.Communicate(text, edge_voice, rate=rate, pitch=pitch, volume=volume)
            await communicate.save(output_filepath)
            print(f"Successfully generated Edge TTS speech to {output_filepath}")
            return output_filepath, None
        else:
            # If no Edge-TTS voice is available for this language, go straight to gTTS
            print(f"No Edge-TTS voice available for language '{lang}'. Using gTTS instead.")
            raise ValueError("No Edge-TTS voice available for this language")
    except Exception as e:
        # If Edge-TTS fails or is not available, use gTTS
        if "No Edge-TTS voice available for this language" in str(e):
            print(f"Using gTTS for language '{lang}' as primary TTS engine.")
        else:
            print(f"Error generating Edge TTS speech: {e}")
            print("Using gTTS fallback for speech generation.")
        
        try:
            gtts_lang = VOICE_CONFIG[lang]["gtts_lang"]
            tts = gTTS(text=text, lang=gtts_lang, slow=False)
            tts.save(output_filepath)
            print(f"Successfully generated gTTS speech to {output_filepath}")
            return output_filepath, None
        except Exception as gtts_error:
            error_message = f"gTTS fallback also failed: {gtts_error}"
            print(error_message)
            return None, error_message

def _text_to_speech_core(text, output_filepath, lang='en'):
    """
    Synchronous wrapper to run the async TTS function with improved text cleaning.
    This creates and manages the necessary asyncio event loop.
    """
    # Clean the text before generating audio
    cleaned_text = clean_text_for_audio(text, lang)
    print(f"[TTS DEBUG] Original text length: {len(text)}")
    print(f"[TTS DEBUG] Cleaned text length: {len(cleaned_text)}")
    
    try:
        # Check if we're already in an async event loop
        try:
            loop = asyncio.get_running_loop()
            # If we're in an event loop, run in a thread pool
            import threading
            result = [None]
            error = [None]
            
            def run_in_thread():
                try:
                    # Create a new event loop in the thread
                    new_loop = asyncio.new_event_loop()
                    asyncio.set_event_loop(new_loop)
                    result[0] = new_loop.run_until_complete(_main_tts(cleaned_text, output_filepath, lang))
                    new_loop.close()
                except Exception as e:
                    error[0] = e
            
            thread = threading.Thread(target=run_in_thread)
            thread.start()
            thread.join()
            
            if error[0]:
                raise error[0]
            return result[0]
            
        except RuntimeError:
            # No event loop running, safe to use asyncio.run()
            return asyncio.run(_main_tts(cleaned_text, output_filepath, lang))
    except Exception as e:
        error_message = f"An error occurred in the TTS process: {e}"
        print(error_message)
        return None, error_message

def generate_doctor_voice(text: str, output_filepath: str = "current_doctor_response.mp3", lang='en'):
    """
    Generate speech using Edge TTS with a guaranteed deep male voice.
    
    Args:
        text (str): The text to convert to speech
        output_filepath (str): Where to save the generated audio
        lang (str): Language code for the voice (e.g., 'en' for English)
        
    Returns:
        str: Path to the generated audio file
    """
    output_path, error = _text_to_speech_core(text, output_filepath, lang)
    if error:
        print(f"Failed to generate speech: {error}")
    return output_path

def speak_as_doctor(text: str, lang='en'):
    """
    Makes the doctor speak with a deep male voice.
    
    Args:
        text (str): The text to be spoken
        lang (str): Language code for the voice (e.g., 'en' for English)
        
    Returns:
        bool: True if successful, False otherwise
    """
    print(f"Doctor AI (Deep Male Voice): {text}")
    
    # Generate speech with Edge TTS
    output_path = generate_doctor_voice(text, lang=lang)
    
    if not output_path or not os.path.exists(output_path):
        print("Failed to generate doctor's voice.")
        return False
    
    try:
        # Play the generated speech
        from playsound import playsound
        playsound(output_path)
        return True
    except Exception as e:
        print(f"Error playing audio: {e}")
        return False

def get_doctor_voice_for_ui(text: str, output_filepath: str = "doctor_response.mp3", language_code="en"):
    """
    Generate speech for the doctor's response for the UI.
    Uses language-specific voices.
    
    Args:
        text (str): The text to be spoken
        output_filepath (str): The path where to save the file
        language_code (str): Language code ("en", "hi", "mr")
        
    Returns:
        str: Path to the audio file for the UI
    """
    print(f"Generating doctor voice for UI in {language_code}: {text[:50]}...")
    
    # Generate speech with Edge TTS - don't play it automatically for UI
    output_path = generate_doctor_voice(text, output_filepath, lang=language_code)
    
    if not output_path or not os.path.exists(output_path):
        print(f"Failed to generate doctor's voice for UI in {language_code}.")
        # Use a simple fallback in case of failure
        from gtts import gTTS
        try:
            # Get language code for gTTS
            gtts_lang = VOICE_CONFIG[language_code]["gtts_lang"]
            audioobj = gTTS(text=text, lang=gtts_lang, slow=False)
            audioobj.save(output_filepath)
            print(f"Used gTTS fallback for UI audio in {language_code}")
            return output_filepath
        except Exception as e:
            print(f"All TTS methods failed for {language_code}: {e}")
            return None
    
    return output_path

# --- Legacy functions for compatibility ---
def generate_speech(text: str, output_filepath: str):
    """Legacy function for compatibility"""
    return generate_doctor_voice(text, output_filepath)

def text_to_speech_with_gtts(input_text, output_filepath):
    """Legacy function for compatibility"""
    return generate_doctor_voice(input_text, output_filepath)

def text_to_speech_with_gtts_old(input_text, output_filepath):
    """Legacy function for compatibility"""
    return generate_doctor_voice(input_text, output_filepath)

# Add required functions for API compatibility
def text_to_speech_for_api(text, output_path, language="en"):
    """API function for text-to-speech generation - renamed to avoid conflicts"""
    return get_doctor_voice_for_ui(text, output_path, language_code=language)

def get_available_voices():
    """Return available voices for the UI"""
    available_voices = {}
    for lang_code, config in VOICE_CONFIG.items():
        available_voices[lang_code] = {
            "name": f"{lang_code.upper()} - {config.get('edge_voice', 'Default')}",
            "is_neural": config.get('edge_voice') is not None
        }
    return available_voices

# --- Main execution for testing ---
if __name__ == "__main__":
    test_message = "Hello, I am Doctor Jones. I will analyze your symptoms and provide medical advice based on what I see."
    print("\n=== Doctor AI Voice System Test ===")
    
    print("\nGenerating and playing doctor's voice:")
    speak_as_doctor(test_message)