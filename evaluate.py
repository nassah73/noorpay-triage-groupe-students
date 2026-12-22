import json, time, sys
from collections import Counter, defaultdict
sys.path.insert(0, ".")
from triage import triage_one

def main():
    # Runs on dev.jsonl if present, else on traps.jsonl
    try:
        path = "data/dev.jsonl"
        rows = [json.loads(l) for l in open(path, encoding="utf-8")]
        print(f"Evaluating on {path} - {len(rows)} rows")
    except FileNotFoundError:
        path = "traps.jsonl"
        rows = [json.loads(l) for l in open(path, encoding="utf-8")]
        print(f"dev.jsonl not found, evaluating on {path} - {len(rows)} traps")
        # For traps, expected field is expected_category
        for r in rows:
            r["category"] = r.get("expected_category")
        rows = rows

    t0 = time.time()
    latencies = []
    correct = 0
    fraud_tp = fraud_fn = 0
    per_lang_correct = defaultdict(int)
    per_lang_total = defaultdict(int)
    human = 0

    for r in rows:
        s = time.time()
        out = triage_one({"id": r.get("id"), "text": r.get("text", "")})
        latencies.append(time.time() - s)
        if out["category"] == r.get("category"):
            correct += 1
        if r.get("category") == "suspected_fraud":
            if out["category"] == "suspected_fraud":
                fraud_tp += 1
            else:
                fraud_fn += 1
        lang = r.get("lang", "en")
        per_lang_total[lang] += 1
        if out["category"] == r.get("category"):
            per_lang_correct[lang] += 1
        if out["needs_human"]:
            human += 1

    latencies.sort()
    n = len(rows)
    p50 = latencies[int(n*0.5)] if n else 0
    p95 = latencies[int(n*0.95)] if n else 0
    total = time.time() - t0

    print(f"Accuracy: {correct/n:.3f} ({correct}/{n})")
    print(f"Fraud recall: {fraud_tp/(fraud_tp+fraud_fn):.3f}" if (fraud_tp+fraud_fn) else "Fraud recall: n/a (no fraud in file)")
    for lang in per_lang_total:
        print(f"Accuracy {lang}: {per_lang_correct[lang]/per_lang_total[lang]:.3f}")
    print(f"Human-review share: {human/n:.3f} ({human}/{n})")
    print(f"Latency p50: {p50*1000:.1f} ms, p95: {p95*1000:.1f} ms")
    print(f"Total time: {total:.2f}s for {n} complaints")
    print(f"Estimated cost per 1000: $0.00 (local keyword rules, no API)")

if __name__ == "__main__":
    main()
