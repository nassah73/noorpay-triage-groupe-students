"""Amount, date, transaction ID and summary (text already masked)."""
import re

AMOUNT = re.compile(
    r"(?i)(?:[$€£]\s?\d+(?:[.,]\d+)?|\d+(?:[.,]\d+)?\s?(?:(?:mad|dhs?|dirhams?|eur|euros?|usd|dollars?|pounds?)\b|[$€£]|درهم))")
DATE = re.compile(r"\b(?:\d{4}-\d{2}-\d{2}|\d{1,2}[/-]\d{1,2}[/-]\d{2,4})\b")
TXN = re.compile(r"(?i)\b(?:txn|trx|ref)[-_ :#]*(?=[A-Z0-9]*\d)[A-Z0-9]{4,}\b")

def _first(pattern, text):
    m = pattern.search(text)
    return m.group(0) if m else ""

def extract(text):
    return {"amount": _first(AMOUNT, text), "date": _first(DATE, text),
            "transaction_id": _first(TXN, text)}

def summarize(text, category):
    short = " ".join(text.split())[:100]
    return f"{category.replace('_', ' ')}: {short}"
