#!/usr/bin/env python
"""Debug LLM API call"""

import os
import json
import requests

api_key = os.environ.get("OPENAI_API_KEY")
model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
base_url = os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1")

print(f"API Key set: {bool(api_key)}")
print(f"Model: {model}")
print(f"Base URL: {base_url}")
print()

if not api_key:
    print("❌ No API key found")
    exit(1)

# Simple test call
try:
    print("Testing LLM connection...")
    response = requests.post(
        f"{base_url.rstrip('/')}/chat/completions",
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        json={
            "model": model,
            "messages": [
                {"role": "system", "content": "You are a helpful assistant."},
                {"role": "user", "content": "Say 'Hello' in JSON format: {\"message\": \"...\"}"},
            ],
            "temperature": 0.1,
            "response_format": {"type": "json_object"},
            "max_tokens": 100,
        },
        timeout=30,
    )
    
    print(f"Status Code: {response.status_code}")
    print(f"Response: {response.text}")
    
    if response.status_code == 200:
        payload = response.json()
        print(f"✅ API Call Successful!")
        print(f"Content: {payload['choices'][0]['message']['content']}")
    else:
        print(f"❌ API Error: {response.status_code}")
        
except Exception as e:
    print(f"❌ Exception: {e}")
    import traceback
    traceback.print_exc()
