"""Connects all the steps. Never crashes (R1)."""
import importlib
import json
import sys
import time
from concurrent.futures import ThreadPoolExecutor

from .guardrails import mask, remove_injections
from .extraction import extract, summarize
from .routing import TEAMS, is_fraud, urgency, needs_human

TIMEOUT = 5  # seconds per message
POOL = ThreadPoolExecutor(max_workers=4)

def load(name):
    """Load Person 2's classify(text) -> (category, confidence)."""
    try:
        return importlib.import_module(f"classification.{name}").classify
    except Exception as e:
        print(f"[warning] {name} unavailable: {e}", file=sys.stderr)
        return None

CLASSIFIERS = [f for f in (load("embedding_classifier"), load("keyword_classifier")) if f]

def classify(text):
    # try the best classifier first, then the baseline
    for fn in CLASSIFIERS:
        try:
            category, conf = POOL.submit(fn, text).result(timeout=TIMEOUT)
            if category in TEAMS:
                return category, max(0.0, min(1.0, float(conf)))
        except Exception as e:
            print(f"[warning] fallback: {e!r}", file=sys.stderr)
    return "other", 0.0

def record(cid, category, urg, conf, human, summary, fields):
    return {"id": cid, "category": category, "urgency": urg, **fields,
            "team": TEAMS[category], "summary": summary,
            "confidence": round(conf, 2), "needs_human": human}

def triage_one(rec):
    cid = rec.get("id", "unknown") if isinstance(rec, dict) else "unknown"
    try:
        raw = str(rec.get("text") or "")[:5000]
        clean = remove_injections(raw)        # R4
        category, conf = classify(clean)
        if is_fraud(clean):                   # R2
            category, conf = "suspected_fraud", max(conf, 0.95)
        safe = mask(clean)                    # R5
        human = needs_human(conf, clean)      # R3
        return record(cid, category, urgency(category, clean), conf, human,
                      summarize(safe, category), extract(safe))
    except Exception as e:                    # R1
        print(f"[error] {cid}: {type(e).__name__}", file=sys.stderr)
        return record(cid, "other", "normal", 0.0, True,
                      "unprocessable message, sent to human",
                      {"amount": "", "date": "", "transaction_id": ""})

def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "complaints.jsonl"
    start = time.time()
    with open(path, encoding="utf-8", errors="replace") as f, \
         open("results.jsonl", "w", encoding="utf-8") as out:
        for line in f:
            if not line.strip():
                continue
            try:
                rec = json.loads(line)
            except ValueError:
                rec = None
            out.write(json.dumps(triage_one(rec), ensure_ascii=False) + "\n")
    print(f"Done in {time.time() - start:.2f}s -> results.jsonl")
