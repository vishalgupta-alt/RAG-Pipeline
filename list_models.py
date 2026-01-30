import os
import google.generativeai as genai

api_key = input("Enter your Google API Key: ").strip()
os.environ["GOOGLE_API_KEY"] = api_key
genai.configure(api_key=api_key)

print("Listing available models...")
try:
    for m in genai.list_models():
        if 'generateContent' in m.supported_generation_methods:
            print(f"Name: {m.name}")
except Exception as e:
    print(f"Error: {e}")
