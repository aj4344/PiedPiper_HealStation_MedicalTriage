#!/usr/bin/env python3
"""
Get current Groq models list to update our configuration
"""

import os
import requests
from dotenv import load_dotenv

load_dotenv()

def get_groq_models():
    """Get current available models from Groq API"""
    api_key = os.environ.get("GROQ_API_KEY")
    if not api_key:
        print("❌ No GROQ_API_KEY found")
        return
    
    url = "https://api.groq.com/openai/v1/models"
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    
    try:
        response = requests.get(url, headers=headers)
        response.raise_for_status()
        
        models = response.json()
        print("🔍 Current Available Groq Models:")
        print("=" * 60)
        
        text_models = []
        vision_models = []
        
        for model in models.get('data', []):
            model_id = model.get('id', '')
            created = model.get('created', '')
            
            # Check if it's likely a vision model
            if any(keyword in model_id.lower() for keyword in ['vision', 'scout', 'maverick', 'multimodal']):
                vision_models.append(model_id)
                print(f"🖼️  VISION: {model_id}")
            else:
                text_models.append(model_id)
                print(f"📝 TEXT:   {model_id}")
        
        print("\n" + "=" * 60)
        print("📋 RECOMMENDED CONFIGURATION:")
        print("=" * 60)
        
        # Recommend best models
        if text_models:
            recommended_text = None
            for model in text_models:
                if 'llama-3.3-70b' in model:
                    recommended_text = model
                    break
                elif 'llama-3.1-70b' in model:
                    recommended_text = model
                elif 'mixtral' in model:
                    recommended_text = model
            
            print(f"✅ GROQ_TEXT_MODEL={recommended_text or text_models[0]}")
        
        if vision_models:
            recommended_vision = None
            for model in vision_models:
                if 'scout' in model:
                    recommended_vision = model
                    break
                elif 'maverick' in model:
                    recommended_vision = model
            
            print(f"✅ GROQ_VISION_MODEL={recommended_vision or vision_models[0]}")
        
        print("\n💡 Copy these to your .env file!")
        
    except Exception as e:
        print(f"❌ Error fetching models: {e}")

if __name__ == "__main__":
    get_groq_models()
