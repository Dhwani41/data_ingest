import os
from google import genai

api_key = os.getenv("GOOGLE_API_KEY")
if not api_key:
    print("GOOGLE_API_KEY not set")
    exit(1)

try:
    client = genai.Client(api_key=api_key)
    print("Listing models via google.genai...")
    for m in client.models.list():
        print(f"- {m.name}")
except Exception as e:
    print(f"Error with google.genai: {e}")

# Fallback check for older SDK just in case it's installed under a different name or path issue
try:
    import google.generativeai as old_genai
    old_genai.configure(api_key=api_key)
    print("Listing models via google.generativeai...")
    for m in old_genai.list_models():
        print(f"- {m.name}")
except ImportError:
    pass
except Exception as e:
    print(f"Error with google.generativeai: {e}")
