import csv
import json
import os
import time

from src.analyzer import analyze_inquiry

INPUT_FILE = "data/inquiries.csv"
OUTPUT_FILE = "outputs/evaluation_results.json"
FIELDS = ["service", "project_type", "budget", "currency", "deadline"]
PROMPT_TYPES = ["simple", "schema"]


def normalize(value):
    if value is None:
        return ""
    return str(value).strip().lower()


def field_correct(field, expected, actual):
    if field == "budget":
        if expected is None or expected == "":
            return actual is None
        if actual is None:
            return False
        try:
            return float(expected) == float(actual)
        except (TypeError, ValueError):
            return False

    if field == "currency":
        if expected is None or expected == "":
            return actual is None
        if actual is None:
            return False
        return normalize(expected) == normalize(actual)

    exp = normalize(expected)
    act = normalize(actual)
    if exp == "":
        return act == ""
    if act == "":
        return False
    return exp in act or act in exp


def load_done():
    done = {pt: {} for pt in PROMPT_TYPES}
    if os.path.exists(OUTPUT_FILE):
        with open(OUTPUT_FILE, encoding="utf-8") as file:
            saved = json.load(file)
        for pt in PROMPT_TYPES:
            for detail in saved.get(pt, {}).get("details", []):
                if detail.get("status") == "success":
                    done[pt][detail["id"]] = detail
    return done


def build_summary(prompt_type, done_details, failures, total_rows):
    details = list(done_details.values())
    valid = len(details)
    correct = {field: 0 for field in FIELDS}
    total_checked = 0
    total_time = 0.0
    for detail in details:
        total_time += detail.get("latency_seconds", 0)
        for field in FIELDS:
            total_checked += 1
            if detail.get("fields", {}).get(field) == "correct":
                correct[field] += 1
    total_correct = sum(correct.values())
    return {
        "prompt_type": prompt_type,
        "total": total_rows,
        "valid_outputs": valid,
        "valid_rate_percent": round(valid / total_rows * 100, 1) if total_rows else 0,
        "field_correct": correct,
        "total_fields_checked": total_checked,
        "total_fields_correct": total_correct,
        "field_accuracy_percent": round(total_correct / total_checked * 100, 1) if total_checked else 0,
        "avg_latency_seconds": round(total_time / valid, 1) if valid else 0,
        "failures": failures,
        "details": details,
    }


def save_results(done, failures, total_rows):
    results = {}
    for pt in PROMPT_TYPES:
        results[pt] = build_summary(pt, done[pt], failures[pt], total_rows)
    os.makedirs("outputs", exist_ok=True)
    with open(OUTPUT_FILE, "w", encoding="utf-8") as file:
        json.dump(results, file, indent=2, ensure_ascii=False)
    return results


def main():
    with open(INPUT_FILE, newline="", encoding="utf-8") as file:
        rows = [row for row in csv.DictReader(file) if row["split"] == "eval"]

    done = load_done()
    failures = {pt: [] for pt in PROMPT_TYPES}
    print(f"Evaluation rows: {len(rows)}")
    already = sum(len(done[pt]) for pt in PROMPT_TYPES)
    print(f"Already completed calls: {already} (wont be done again)\n")

    for row in rows:
        rid = int(row["id"])
        for pt in PROMPT_TYPES:
            if rid in done[pt]:
                print(f"[{pt}] {rid} already done, skip")
                continue
            print(f"[{pt}] Processing {rid}...")
            call_start = time.time()
            try:
                record = analyze_inquiry(row["message"], prompt_type=pt)
                latency = time.time() - call_start
                data = record.model_dump()
                result = {
                    "id": rid,
                    "status": "success",
                    "latency_seconds": round(latency, 2),
                    "actual": data,
                    "fields": {},
                }
                for field in FIELDS:
                    ok = field_correct(field, row[f"expected_{field}"], data.get(field))
                    result["fields"][field] = "correct" if ok else "wrong"
                done[pt][rid] = result
            except Exception as e:
                failures[pt].append({"id": rid, "error": str(e)})
                print(f"  Failed: {e}")
            save_results(done, failures, len(rows))
            time.sleep(6)

    results = save_results(done, failures, len(rows))
    print()
    for pt, summary in results.items():
        print(f"{pt}: valid {summary['valid_outputs']}/{summary['total']} "
              f"({summary['valid_rate_percent']}%), field accuracy "
              f"{summary['field_accuracy_percent']}%, avg latency "
              f"{summary['avg_latency_seconds']}s, failures {len(summary['failures'])}")
    print(f"\nSaved to {OUTPUT_FILE}")


if __name__ == "__main__":
    main()