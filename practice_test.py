from src.analyzer import analyze_inquiry
from src.schema import BusinessInquiry

sample_messages = [
    "Assalam o Alaikum, I need an e-commerce website for my clothing shop. My budget is 150000 PKR and I need it ready in 6 weeks.",
    "Hi, can you make a mobile app for food delivery? We have not decided the budget yet, please guide us about the cost.",
    "I want something for my business, maybe a website or maybe an app, I am not sure yet. Please contact me.",
]

print("=== Testing 3 sample messages ===")
for message in sample_messages:
    print("\nMessage:", message)
    try:
        record = analyze_inquiry(message, prompt_type="schema")
        print("Record:", record.model_dump())
    except Exception as e:
        print("Failed:", e)

print("\n=== Simulating an invalid response ===")
try:
    bad_record = BusinessInquiry(
        service="web development",
        project_type="e-commerce website",
        budget="fifty thousand",
        currency="PKR",
        deadline="2 weeks",
        summary="Client wants a website.",
    )
    print("Problem: invalid data accepted!")
except Exception as e:
    print("Invalid data rejected. Error type:", type(e).__name__)

print("\n=== Testing empty message ===")
try:
    analyze_inquiry("")
    print("Problem: empty message accepted!")
except Exception as e:
    print("Empty message rejected:", e)