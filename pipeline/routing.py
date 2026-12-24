"""Team, urgency (R2) and human queue (R3). Table from taxonomy.md."""
import re

TEAMS = {"transfer_problem": "payments", "card_problem": "cards",
         "fee_dispute": "billing", "account_access": "accounts",
         "suspected_fraud": "fraud", "other": "general"}
THRESHOLD = 0.60
FRAUD = re.compile(
    r"(?i)(fraud|stolen|\bstole\b|hacked|scam|someone (used|took|is in)|did ?n[o']t (ask|make|authori)|"
    r"(don'?t|do not) recogni[sz]e|unauthori[sz]ed|lost (my )?(card|phone)|(card|phone).{0,15}\blost\b|سرق|تسرق)")
HIGH = re.compile(
    r"(?i)(fail|swallow|blocked|missing|lost money|twice|not received|forgot|تبلوك|مابلوك|مشاو)")
LOW = re.compile(r"(?i)^\W*(what|how|can i|is there|do you|which|where|hello|win\b)")

def is_fraud(text):
    return bool(FRAUD.search(text))

def urgency(category, text):
    if category == "suspected_fraud" or HIGH.search(text):
        return "high"
    if category == "other" or LOW.search(text):
        return "low"
    return "normal"

def needs_human(confidence, text):
    # very short message or low confidence
    return confidence < THRESHOLD or len(text.split()) < 3
