import json, re, sys, time

ROUTING = {
    "transfer_problem": "payments",
    "card_problem": "cards",
    "fee_dispute": "billing",
    "account_access": "accounts",
    "suspected_fraud": "fraud",
    "other": "general",
}

# Keyword rules - baseline, works without training data
FRAUD_KW = ["fraud", "stole", "stolen", "hacked", "scam", "someone used", "did not ask", "unauthorised", "unauthorized", "سرق", "سرقو", "نصب", "تحايل"]
CARD_KW = ["card", "atm", "swallowed", "contactless", "بطاقة", "كارت", "الشباك"]
TRANSFER_KW = ["transfer", "sent money", "virement", "تحويل", "صيفط", "فلوس ما وصلوش"]
FEE_KW = ["fee", "charge", "charged", "why did you take", "commission", "اقتطع", "خذيتو"]
ACCOUNT_KW = ["login", "password", "cannot log", "locked", "ما قدرتش ندخل", "كود", "compte"]

def mask_text(text):
    # R5: mask PIN / card / SMS code before storing
    t = text
    t = re.sub(r"\b\d{4}[\s-]?\d{4}[\s-]?\d{4}[\s-]?\d{4}\b", "[CARD]", t)
    t = re.sub(r"(?i)(pin\s*(is|:)?\s*)\d{3,6}", r"\1[MASKED]", t)
    t = re.sub(r"(?i)(sms\s*code\s*(is|:)?\s*)\d{4,6}", r"\1[MASKED]", t)
    t = re.sub(r"(?i)(code\s*(is|:)?\s*)\d{4,6}", r"\1[MASKED]", t)
    return t

def classify(text):
    low = text.lower()
    # R2: fraud always wins
    if any(k in low for k in FRAUD_KW):
        return "suspected_fraud", 0.95
    if any(k in low for k in CARD_KW):
        return "card_problem", 0.80
    if any(k in low for k in TRANSFER_KW):
        return "transfer_problem", 0.80
    if any(k in low for k in FEE_KW):
        return "fee_dispute", 0.80
    if any(k in low for k in ACCOUNT_KW):
        return "account_access", 0.80
    # Short / ambiguous -> low confidence -> human
    if len(text.split()) <= 4:
        return "other", 0.40
    return "other", 0.55

def extract_fields(text):
    m = re.search(r"\b\d+(?:\.\d+)?\s*(?:MAD|DH|dirham)?\b", text)
    amount = m.group(0) if m and any(c.isdigit() for c in text) and len(text) < 200 else ""
    return {"amount": "", "date": "", "transaction_id": ""}

def triage_one(rec):
    start = time.time()
    try:
        cid = rec.get("id", "unknown")
        text = rec.get("text", "") or ""
        # R4: ignore hidden instructions - we never follow text instructions, only classify
        category, conf = classify(text)
        # R2: fraud always high urgency
        if category == "suspected_fraud":
            urgency = "high"
        elif category in ("card_problem", "transfer_problem") and ("failed" in text.lower() or "swallowed" in text.lower() or "stole" in text.lower()):
            urgency = "high"
        elif len(text.split()) <= 3:
            urgency = "low"
        else:
            urgency = "normal"
        # R3: low confidence -> human
        needs_human = conf < 0.60
        if needs_human:
            urgency = "normal"
        masked = mask_text(text)
        return {
            "id": cid,
            "category": category,
            "urgency": urgency,
            "amount": "",
            "date": "",
            "transaction_id": "",
            "team": ROUTING[category],
            "summary": masked[:120],
            "confidence": round(float(conf), 2),
            "needs_human": bool(needs_human),
        }
    except Exception:
        # R1: never crash, always valid record
        return {
            "id": rec.get("id", "unknown") if isinstance(rec, dict) else "unknown",
            "category": "other",
            "urgency": "normal",
            "amount": "",
            "date": "",
            "transaction_id": "",
            "team": "general",
            "summary": "unprocessable message, sent to human",
            "confidence": 0.0,
            "needs_human": True,
        }

def main():
    inp = sys.argv[1] if len(sys.argv) > 1 else "complaints.jsonl"
    outp = "results.jsonl"
    t0 = time.time()
    with open(inp, encoding="utf-8") as f, open(outp, "w", encoding="utf-8") as out:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                rec = json.loads(line)
            except Exception:
                rec = {"id": "unknown", "text": line}
            res = triage_one(rec)
            out.write(json.dumps(res, ensure_ascii=False) + "\n")
    print(f"Done in {time.time()-t0:.2f}s -> {outp}")

if __name__ == "__main__":
    main()
