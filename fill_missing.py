import csv
import json
import time

from src.analyzer import analyze_inquiry

OUTPUT_FILE = "outputs/validated_records.json"
INPUT_FILE = "data/inquiries.csv"

with open(OUTPUT_FILE, encoding="utf-8") as file:
    data = json.load(file)

records = data["records"]
failed = data["failed"]
failed_ids = [item["id"] for item in failed]
print(f"Records already done: {len(records)}")
print(f"Failed ids to retry: {failed_ids}")

if not failed_ids:
    print("Nothing to fill.")
    exit()

with open(INPUT_FILE, newline="", encoding="utf-8") as file:
    rows = {int(row["id"]): row for row in csv.DictReader(file)}

still_failed = []
for fid in failed_ids:
    row = rows[fid]
    print(f"Retrying {fid} ({row['split']})...")
    try:
        record = analyze_inquiry(row["message"], prompt_type="schema")
        result = {
            "id": fid,
            "split": row["split"],
            "message": row["message"],
        }
        result.update(record.model_dump())
        result["status"] = "success"
        records.append(result)
        print(f"  Done {fid}")
    except Exception as e:
        still_failed.append({
            "id": fid,
            "split": row["split"],
            "message": row["message"],
            "status": "failed",
            "error": str(e),
        })
        print(f"  Still failed {fid}: {e}")
    time.sleep(6)

records.sort(key=lambda r: r["id"])
with open(OUTPUT_FILE, "w", encoding="utf-8") as file:
    json.dump({"records": records, "failed": still_failed}, file, indent=2, ensure_ascii=False)

review_count = sum(1 for r in records if r["needs_review"])
print(f"\nDone. Success: {len(records)}, Failed: {len(still_failed)}, Needs review: {review_count}")
print(f"Saved to {OUTPUT_FILE}")