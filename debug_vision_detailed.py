#!/usr/bin/env python3
"""
🔧 VISION MODEL DEBUG - Fix image data format
Testing Groq vision models with proper image format
"""

import os
import base64
from dotenv import load_dotenv
load_dotenv()

from groq import Groq

client = Groq(api_key=os.environ.get("GROQ_API_KEY"))

def test_vision_with_real_image():
    """Test vision models with the actual acne.jpeg file"""
    
    # Check if we have the test image
    if not os.path.exists("acne.jpeg"):
        print("❌ No acne.jpeg test image found")
        return False
    
    print("📷 Loading acne.jpeg for vision test...")
    
    try:
        # Read and encode the real image
        with open("acne.jpeg", "rb") as image_file:
            image_data = image_file.read()
            encoded_image = base64.b64encode(image_data).decode('utf-8')
        
        print(f"✅ Image loaded: {len(encoded_image)} characters")
        
        # Test Scout model
        print("\n🔍 Testing Scout with real medical image...")
        
        content = [
            {"type": "text", "text": "What medical condition do you see in this image? Provide a brief medical analysis."},
            {
                "type": "image_url", 
                "image_url": {
                    "url": f"data:image/jpeg;base64,{encoded_image}"
                }
            }
        ]
        
        response = client.chat.completions.create(
            model="meta-llama/llama-4-scout-17b-16e-instruct",
            messages=[{"role": "user", "content": content}],
            max_tokens=200
        )
        
        print("✅ SCOUT VISION WORKING!")
        print(f"Response: {response.choices[0].message.content}")
        return True
        
    except Exception as e:
        print(f"❌ Vision test failed: {e}")
        return False

def test_different_image_formats():
    """Test with different image formats to see what works"""
    
    # Test 1: Larger valid PNG (3x3 pixels)
    valid_png = "iVBORw0KGgoAAAANSUhEUgAAAAMAAAADCAYAAABWKLW/AAAAGElEQVR42mNk+M9AxsCEgYGBgYmBgQEACwwBAO9x+WsAAAAASUVORK5CYII="
    
    print("🔍 Testing with 3x3 PNG...")
    try:
        content = [
            {"type": "text", "text": "Describe this image."},
            {"type": "image_url", "image_url": {"url": f"data:image/png;base64,{valid_png}"}}
        ]
        
        response = client.chat.completions.create(
            model="meta-llama/llama-4-scout-17b-16e-instruct",
            messages=[{"role": "user", "content": content}],
            max_tokens=50
        )
        
        print("✅ 3x3 PNG works!")
        print(f"Response: {response.choices[0].message.content}")
        return True
        
    except Exception as e:
        print(f"❌ 3x3 PNG failed: {e}")
        return False

if __name__ == "__main__":
    print("🔧 VISION MODEL DEBUG TEST")
    print("=" * 50)
    
    # Test 1: With real medical image
    real_image_works = test_vision_with_real_image()
    
    # Test 2: With different formats
    if not real_image_works:
        print("\n🔍 Trying different image formats...")
        format_works = test_different_image_formats()
    
    print("\n📋 VISION TEST SUMMARY:")
    print(f"Real medical image: {'✅ WORKS' if real_image_works else '❌ FAILED'}")
    
    if real_image_works:
        print("\n🎉 VISION MODELS ARE WORKING!")
        print("The issue was with our test image format.")
        print("✅ meta-llama/llama-4-scout-17b-16e-instruct - CONFIRMED WORKING")
    else:
        print("\n⚠️ Vision models may need investigation")
