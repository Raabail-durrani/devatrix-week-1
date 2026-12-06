import os
import json
import time
from dotenv import load_dotenv
from google import genai
from pydantic import ValidationError

from src.schema import BusinessInquiry
from src.prompts import get_simple_prompt, get_schema_prompt

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")
model_id = os.getenv("GEMINI_MODEL_ID")

if not api_key:
    print("Error: API key not found. Check .env file.")
    exit()

client = genai.Client(api_key=api_key)

IMPORTANT_FIELDS = ["service", "project_type", "budget", "currency", "deadline"]


def clean_json_text(text):
    text = text.strip()
    if text.startswith("```"):
        text = text.replace("```json", "").replace("```", "").strip()
    return text


def analyze_inquiry(message, prompt_type="schema"):
    if not message or not message.strip():
        raise ValueError("Empty message: not mentioned.")

    if prompt_type == "simple":
        prompt = get_simple_prompt(message)
    else:
        prompt = get_schema_prompt(message)

    try:
        response = client.models.generate_content(model=model_id, contents=prompt)
    except Exception as e:
        raise RuntimeError(f"Gemini API error: {e}")

    raw_text = clean_json_text(response.text)

    try:
        data = json.loads(raw_text)
    except json.JSONDecodeError:
        raise ValueError(f"gemini response is not valid JSON: {raw_text}")

    try:
        record = BusinessInquiry(**data)
    except ValidationError as e:
        raise ValueError(f"record doesn't fulfil schema: {e}")

    missing = []
    for field in IMPORTANT_FIELDS:
        if getattr(record, field) is None:
            missing.append(field)
    record.missing_fields = missing
    record.needs_review = len(missing) > 0

    return record