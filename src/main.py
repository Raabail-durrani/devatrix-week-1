import csv
import json
import os

from src.analyzer import analyze_inquiry

INPUT_FILE = "data/inquiries.csv"
OUTPUT_FILE = "outputs/validated_records.json"


def main():
    records = []
    failed = []

    with open(INPUT_FILE, newline="", encoding="utf-8") as file:
        rows = list(csv.DictReader(file))

    print(f"Total inquiries: {len(rows)}")

    for row in rows:
        print(f"Processing {row['id']} ({row['split']})...")
        try:
            record = analyze_inquiry(row["message"], prompt_type="schema")
            result = {
                "id": int(row["id"]),
                "split": row["split"],
                "message": row["message"],
            }
            result.update(record.model_dump())
            result["status"] = "success"
            records.append(result)
        except Exception as e:
            failed.append({
                "id": int(row["id"]),
                "split": row["split"],
                "message": row["message"],
                "status": "failed",
                "error": str(e),
            })
            print(f"  Failed: {e}")

    os.makedirs("outputs", exist_ok=True)
    with open(OUTPUT_FILE, "w", encoding="utf-8") as file:
        json.dump({"records": records, "failed": failed}, file, indent=2, ensure_ascii=False)

    review_count = sum(1 for r in records if r["needs_review"])
    print(f"\nDone. Success: {len(records)}, Failed: {len(failed)}, Needs review: {review_count}")
    print(f"Saved to {OUTPUT_FILE}")


if __name__ == "__main__":
    main()