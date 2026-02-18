from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import HumanMessage
import os

api_key = os.getenv("GOOGLE_API_KEY")
model_name = "gemini-3-flash-preview"

print(f"Testing model: {model_name}")

llm = ChatGoogleGenerativeAI(
    temperature=0, 
    model="models/gemini-3-flash-preview",
    google_api_key=api_key
)

try:
    # 1x1 red pixel
    img_base64 = "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8BQDwAEhQGAhKmMIQAAAABJRU5ErkJggg=="
    
    msg = HumanMessage(
        content=[
            {"type": "text", "text": "What color is this?"},
            {"type": "image_url", "image_url": {"url": f"data:image/png;base64,{img_base64}"}}
        ]
    )
    response = llm.invoke([msg])
    print(f"Success! Response: {response.content}")
except Exception as e:
    print(f"Error: {e}")
