# Business Inquiry Analyzer

Devatrix Technologies — Engineering Fellowship Program (Cohort 2026–27),
Week 1, Task 1 of 3. AI Engineer & FDE track.

## Problem summary
Software houses receive client inquiries as unstructured messages — emails, form
text and chat messages — with the important details (what service, what kind of
project, budget, currency, deadline) buried in free text, and often some details
missing. Reading and sorting these by hand is slow and error-prone.

This tool uses the Gemini API to convert each unstructured inquiry into a
validated, structured record:

- `service`, `project_type`, `budget`, `currency`, `deadline`, `summary`
- `null` for anything the client did not mention — values are never invented
- `missing_fields` and `needs_review` flag records a human should check

## How it helps a software house
- Inquiries arrive pre-sorted into clean records instead of raw text.
- Missing budget or deadline is flagged immediately, so the sales team knows
  exactly what to ask the client next.
- Records are machine-readable JSON, ready for a CRM, spreadsheet or dashboard.
- Bad model output can never enter the system silently: every response is
  validated with Pydantic, and failures are recorded instead of crashing the run.

## Project structure
- `src/schema.py` — Pydantic schema for one inquiry record
- `src/prompts.py` — the simple prompt and the schema-guided prompt
- `src/analyzer.py` — Gemini call, JSON cleaning, validation, review flags
- `src/main.py` — runs all inquiries from the CSV and exports validated records
- `src/evaluate.py` — compares both prompts on the reserved evaluation set
- `data/inquiries.csv` — 24 fictional inquiries (12 development, 12 evaluation)
  with manually written expected values
- `outputs/validated_records.json` — validated records for all 24 inquiries
- `outputs/evaluation_results.json` — per-inquiry evaluation details
- `reports/comparison_report.md` — simple vs schema-guided comparison report
- `test_gemini.py`, `practice_test.py` — practice steps required by the brief
- `fill_missing.py` — retries only the failed inquiries of a previous main run

## Setup
1. Install Python 3.10 or newer.
2. Install dependencies:
   `pip install -r requirements.txt`
3. Get a free Gemini API key from Google AI Studio (aistudio.google.com).
4. Copy `.env.example` to `.env` and put your key in it:
   `GEMINI_API_KEY=your_gemini_api_key_here`
   `GEMINI_MODEL_ID=gemini-3.6-flash`
   Never commit `.env` — it is listed in `.gitignore`.

## Run
- Analyse all inquiries:
  `python -m src.main`
  Writes `outputs/validated_records.json` and prints a summary
  (this run: 24 success, 0 failed, 16 flagged for review).
- Evaluate both prompts on the 12 reserved inquiries:
  `python -m src.evaluate`
  Writes `outputs/evaluation_results.json`. Progress is saved after every call,
  and re-running the command skips calls that already succeeded.

## Sample output (one validated record)
    {
      "id": 13,
      "split": "eval",
      "service": "web development",
      "project_type": "e-commerce website",
      "budget": 150000.0,
      "currency": "PKR",
      "deadline": "6 weeks",
      "summary": "Client wants an e-commerce website for a clothing store.",
      "missing_fields": [],
      "needs_review": false,
      "status": "success"
    }

## Results summary
- Main run: 24 / 24 inquiries converted to validated records, 16 flagged for
  human review because information was missing from the message.
- Evaluation (12 reserved inquiries): simple prompt 0 / 12 valid outputs
  (responses were not JSON); schema-guided prompt 12 / 12 valid (100%),
  70.0% field accuracy, 18.1s average latency.
- Full comparison: `reports/comparison_report.md`.

## Known limits
- Free-tier Gemini quotas are about 20 requests per day per model on this
  project, and the API sometimes returns temporary 503 "high demand" errors;
  long runs may need to be resumed the next day or on another model.
- Model names change over time (gemini-2.0-flash was retired during this week),
  so the model ID is configurable in `.env`.
- Field accuracy is 70%: the model sometimes phrases a correct value differently
  from the expected wording, and deadline formats vary.
- Latency depends on the model; the thinking-style Flash models used here took
  up to ~18 seconds per inquiry.
