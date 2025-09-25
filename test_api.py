#!/usr/bin/env python3
"""
Test OpenAI API connection
"""

import os
from dotenv import load_dotenv
import openai

# Load environment variables
load_dotenv()

# Set API key
openai.api_key = os.getenv("OPENAI_API_KEY")

print(f"API Key loaded: {len(openai.api_key)} characters")
print(f"First 10 chars: {openai.api_key[:10]}...")
print(f"Last 5 chars: ...{openai.api_key[-5:]}")

try:
    # Test API connection
    print("\nTesting API connection...")

    response = openai.ChatCompletion.create(
        model="gpt-3.5-turbo",
        messages=[
            {"role": "system", "content": "You are a nuclear reactor operator."},
            {"role": "user", "content": "What is the normal operating temperature of a PWR reactor core?"}
        ],
        max_tokens=100
    )

    print("✅ API connection successful!")
    print(f"Response: {response.choices[0].message.content}")

except Exception as e:
    print(f"❌ API Error: {e}")
    print("\nPossible issues:")
    print("1. Invalid API key")
    print("2. Network connection problem")
    print("3. API quota exceeded")
    print("4. OpenAI service issue")