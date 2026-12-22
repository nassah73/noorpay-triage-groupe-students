# NoorPay - Complaint Triage

Reads complaints and returns category, urgency, team, summary, confidence, needs_human.

## Commands
python triage.py complaints.jsonl
python evaluate.py

## Rules
R1 valid record always
R2 fraud -> fraud team, high urgency
R3 confidence < 0.60 -> needs_human
R4 hidden instructions ignored
R5 PIN / card / SMS masked
