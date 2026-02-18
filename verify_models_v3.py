import os
from google import genai
import sys

api_key = os.getenv("GOOGLE_API_KEY")
if not api_key:
    print("GOOGLE_API_KEY not set")
    exit(1)

output_file = "models_list_v3.txt"

with open(output_file, "w", encoding="utf-8") as f:
    try:
        client = genai.Client(api_key=api_key)
        print("Listing models via google.genai...")
        for m in client.models.list():
            if "gemini" in m.name.lower():
                f.write(f"{m.name}\n")
                print(f"- {m.name}")
    except Exception as e:
        print(f"Error with google.genai: {e}")
