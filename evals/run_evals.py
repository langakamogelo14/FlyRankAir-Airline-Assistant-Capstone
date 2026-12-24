import json
import sys
import time
from pathlib import Path
from backend.services.classifier import classify_message

DATASET = Path("evals/dataset.jsonl")
REPORT_DIR = Path("evals/reports")


def main() -> None:
    rows = [json.loads(line) for line in DATASET.read_text(encoding="utf-8").splitlines() if line.strip()]
    cat_correct = 0
    urg_correct = 0
    schema_pass = 0
    latencies = []

    for row in rows:
        t0 = time.perf_counter()
        try:
            pred = classify_message(row["text"])
            schema_pass += 1
            if pred.category == row["category"]:
                cat_correct += 1
            if pred.urgency == row["urgency"]:
                urg_correct += 1
        except Exception as exc:
            print(f"FAIL on '{row['text']}': {exc}")
        latencies.append((time.perf_counter() - t0) * 1000)

    n = len(rows)
    report = {
        "total": n,
        "category_accuracy": round(cat_correct / n, 3),
        "urgency_accuracy": round(urg_correct / n, 3),
        "schema_pass_rate": round(schema_pass / n, 3),
        "avg_latency_ms": round(sum(latencies) / n, 2),
    }

    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    (REPORT_DIR / "latest.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))

    if report["category_accuracy"] < 0.85 or report["schema_pass_rate"] < 1.0:
        sys.exit(1)


if __name__ == "__main__":
    main()
