#!/usr/bin/env python
"""
Groq Model Testing Utility
Tests different Groq models to find which ones are currently available
"""

from groq import Groq
import sys

# Your API key
API_KEY = "gsk_YOUR_GROQ_API_KEY_HERE"

# Models to test (in order of recommendation)
MODELS_TO_TEST = [
    "llama-3.3-70b-versatile", # Latest Llama (recommended)
    "gemma-2-9b-it",          # Currently stable
    "gemma-2-27b-it",         # Alternative
    "llama-3.1-8b-instant",   # Latest Llama
    "llama-3.1-70b-versatile", # Older Llama (decommissioned)
    "mixtral-8x7b-32768",     # If still available
    "llama3-70b-8192",        # Older version
]

def test_model(client, model_name):
    """Test if a model is available"""
    try:
        response = client.chat.completions.create(
            model=model_name,
            messages=[
                {"role": "user", "content": "Say 'OK'"}
            ],
            max_tokens=5
        )
        return True, "✅ WORKING"
    except Exception as e:
        error_msg = str(e)
        if "decommissioned" in error_msg:
            return False, "❌ DECOMMISSIONED"
        elif "not found" in error_msg or "does not exist" in error_msg:
            return False, "❌ NOT FOUND"
        else:
            return False, f"❌ ERROR: {error_msg[:50]}"

def main():
    print("=" * 70)
    print("🔍 GROQ MODEL AVAILABILITY TEST")
    print("=" * 70)
    print()

    try:
        client = Groq(api_key=API_KEY)
        print("✅ Groq client initialized\n")
    except Exception as e:
        print(f"❌ Failed to initialize Groq client: {e}")
        sys.exit(1)

    print("Testing models...\n")

    working_models = []
    decommissioned = []
    not_found = []

    for model in MODELS_TO_TEST:
        print(f"Testing {model:30s} ... ", end="", flush=True)
        success, status = test_model(client, model)
        print(status)

        if success:
            working_models.append(model)
        elif "DECOMMISSIONED" in status:
            decommissioned.append(model)
        else:
            not_found.append(model)

    print()
    print("=" * 70)
    print("RESULTS")
    print("=" * 70)

    if working_models:
        print(f"\n✅ WORKING MODELS ({len(working_models)}):")
        for i, model in enumerate(working_models, 1):
            print(f"   {i}. {model} ← USE THIS!")

    if decommissioned:
        print(f"\n❌ DECOMMISSIONED MODELS ({len(decommissioned)}):")
        for model in decommissioned:
            print(f"   • {model}")

    if not_found:
        print(f"\n⚠️  NOT FOUND/UNAVAILABLE ({len(not_found)}):")
        for model in not_found:
            print(f"   • {model}")

    print()
    print("=" * 70)

    if working_models:
        print(f"\n✅ RECOMMENDATION: Use '{working_models[0]}'")
        print(f"\nTo update your config:")
        print(f"  File: backend/config.py")
        print(f"  Line: AI_MODEL = \"{working_models[0]}\"")
    else:
        print("\n❌ No working models found. Please:")
        print("  1. Check your API key is valid")
        print("  2. Visit https://console.groq.com/docs/models for current models")

    print()

if __name__ == "__main__":
    main()

