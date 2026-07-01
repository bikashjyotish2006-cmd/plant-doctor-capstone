import os
import base64
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

def encode_image(image_bytes: bytes) -> str:
    return base64.b64encode(image_bytes).decode("utf-8")

def analyze_plant_health(image_bytes: bytes, user_description: str):
    base64_image = encode_image(image_bytes)
    
    prompt = f"""
    You are an expert plant doctor. Analyze this image and the user's notes: "{user_description}".
    Provide your output in this clear Markdown structure:
    ### 🌿 Plant Identification
    Identify the common and scientific name.
    ### 📉 Primary Diagnosis
    What is wrong with the plant?
    ### 📋 Prescribed Recovery Plan
    Provide 3-5 actionable steps to fix it.
    """
    
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": prompt},
                    {
                        "type": "image_url",
                        "image_url": {"url": f"data:image/jpeg;base64,{base64_image}"},
                    },
                ],
            }
        ],
        max_tokens=1000,
    )
    return response.choices[0].message.content