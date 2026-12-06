# Comparison Report — Simple Prompt vs Schema-Guided Prompt

## What was compared
The same 12 reserved evaluation inquiries (ids 13–24 in `data/inquiries.csv`) were run
through the Gemini API twice: once with a simple prompt and once with a schema-guided
prompt. Every output was validated in Python with the Pydantic schema
(`src/schema.py`). An output only counts as "valid" if it parses as JSON and passes
schema validation.

- Simple prompt: "Hey Gemini, give me details from this client's message"
- Schema-guided prompt: asks for JSON only, exact schema field names, budget as a
  plain number, `null` for anything missing, never invent values, and a summary.

## Results

| Measure | Simple prompt | Schema-guided prompt |
|---|---|---|
| Valid outputs | 0 / 12 (0%) | 12 / 12 (100%) |
| Field accuracy (60 field checks) | 0% | 70.0% (42 / 60) |
| Failures | 12 | 0 |
| Average latency | — (no valid outputs) | 18.1 seconds |

Full per-inquiry details are in `outputs/evaluation_results.json`.

## Why the simple prompt failed
All 12 simple-prompt failures were the same error: the response was not valid JSON.
The simple prompt never asks for JSON, so the model answered in plain text and the
program could not turn that text into a record. This is not a model problem — it is a
prompt-design problem. Without a requested structure, the output cannot be validated
or used by any other system.

## Why the schema-guided prompt worked
The schema-guided prompt tells the model the exact output shape before it answers:
field names, JSON only, numbers without commas or currency signs, and `null` instead
of guessed values. Because of that, every response parsed cleanly and passed Pydantic
validation, and missing information stayed missing instead of being invented — for
example, no budget was ever made up for inquiries that did not mention one.

## Field accuracy notes
Schema-guided field accuracy was 70%. The main losses were wording differences
(the model writing a correct idea in different words than the expected value) and a
few deadline formats. Extraction of budget and currency was the most reliable part.

## Main run
Running the schema-guided prompt on all 24 inquiries (`python -m src.main`)
produced 24 / 24 validated records in `outputs/validated_records.json`.
16 records were flagged `needs_review` because at least one important field
(service, project type, budget, currency or deadline) was missing from the client's
message — exactly the cases a human should check before quoting a client.

## Conclusion
Prompt structure decides whether an LLM is useful inside a real tool. The simple
prompt produced text a human could read but a program could not use (0% valid).
The schema-guided prompt produced validated, machine-readable records every time
(100% valid, 70% field accuracy), so it is the approach used by the main tool.

## Known limits of this evaluation
- Free-tier API quotas are about 20 requests per day per model on this project, and
  the API also returns temporary 503 "high demand" errors. Because of this, the work
  was completed across more than one Gemini Flash model (gemini-3.8-flash,
  gemini-3.5-flash-lite and gemini-3.6-flash). For every inquiry, both prompts were
  always run on the same model, so the comparison inside each inquiry is fair.
- gemini-2.0-flash, the model first configured for this project, was retired by
  Google during this week and returns 404. The model ID is configurable in `.env`
  for exactly this reason.
