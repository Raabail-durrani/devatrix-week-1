import os
from google import genai
from dotenv import load_dotenv


load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")
model_id = os.getenv("GEMINI_MODEL_ID")

if not api_key:
    print("Error: API key not found. check .env file")
    exit()


client = genai.Client(api_key=api_key)

response = client.models.generate_content(
    model=model_id,
    contents="Hello, in one line introduce yourslef"
)

print(response.text)