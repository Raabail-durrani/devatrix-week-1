def get_simple_prompt(message):
    return f"Hey Gemini, give me details from this client's message: {message}"


def get_schema_prompt(message):
    return f"""Follow these instructions
- only answer in JSON
- no extra explanation of any kind
- write field name with its value like, "service": xyz, "project_type": xyz, "budget": xyz, "currency": xyz, "deadline": xyz, "summary": xyz
- budget must be a numerical value, no commas, no currency signs
- if any field is missing write null in it, no need to fill it with anything
- don't invent anything by yourself, if anything is not mentioned by client write null
- giving a summary at the end is must
- Client's message "{message}"
"""