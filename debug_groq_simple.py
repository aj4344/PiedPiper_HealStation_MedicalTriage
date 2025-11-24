#!/usr/bin/env python3
"""
🔧 GROQ API DEBUG TEST
Simple test to debug the Groq API connection issue
"""

import os
from dotenv import load_dotenv
load_dotenv()

# Test basic Groq connection
try:
    from groq import Groq
    print("✅ Groq library imported successfully")
except ImportError as e:
    print(f"❌ Groq import failed: {e}")
    exit(1)

# Get API key
api_key = os.environ.get("GROQ_API_KEY")
if not api_key:
    print("❌ No GROQ_API_KEY found in environment")
    exit(1)

print(f"✅ API Key found: {api_key[:10]}...{api_key[-10:]}")

# Test 1: Basic client without httpx
print("\n🔬 Test 1: Basic Groq client (no httpx)")
try:
    client = Groq(api_key=api_key)
    print("✅ Basic client created successfully")
    
    response = client.chat.completions.create(
        model="llama-3.1-70b-versatile",
        messages=[{"role": "user", "content": "Hello, just say 'Hi' back"}],
        max_tokens=10
    )
    print(f"✅ Basic text response: {response.choices[0].message.content}")
    
except Exception as e:
    print(f"❌ Basic client failed: {e}")

# Test 2: Client with httpx
print("\n🔬 Test 2: Groq client with httpx")
try:
    import httpx
    transport = httpx.HTTPTransport(retries=2)
    http_client = httpx.Client(transport=transport, trust_env=False)
    
    client = Groq(api_key=api_key, http_client=http_client)
    print("✅ HTTPx client created successfully")
    
    response = client.chat.completions.create(
        model="llama-3.1-70b-versatile",
        messages=[{"role": "user", "content": "Hello, just say 'Hi' back"}],
        max_tokens=10
    )
    print(f"✅ HTTPx text response: {response.choices[0].message.content}")
    
except Exception as e:
    print(f"❌ HTTPx client failed: {e}")

# Test 3: Vision model
print("\n🔬 Test 3: Groq vision model test")
try:
    client = Groq(api_key=api_key)
    
    # Simple vision test with a small base64 image (1x1 pixel)
    tiny_image = "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8/5+hHgAHggJ/PchI7wAAAABJRU5ErkJggg=="
    
    content = [
        {"type": "text", "text": "What do you see in this image?"},
        {
            "type": "image_url",
            "image_url": {
                "url": f"data:image/png;base64,{tiny_image}"
            }
        }
    ]
    
    response = client.chat.completions.create(
        model="meta-llama/llama-4-scout-17b-16e-instruct",
        messages=[{"role": "user", "content": content}],
        max_tokens=50
    )
    print(f"✅ Vision response: {response.choices[0].message.content}")
    
except Exception as e:
    print(f"❌ Vision test failed: {e}")

print("\n🔚 Debug test complete!")
