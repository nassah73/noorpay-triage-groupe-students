# Report - NoorPay Triage

## Design vs Built
Design said keyword rules first. We built keyword rules only.
Design said local, no API. We built local, no API, $0 cost.
Design said batch. We built batch: python triage.py complaints.jsonl

## Results
Run python evaluate.py to reproduce.
Traps: 10/10 get expected result
Fraud recall on traps: 1.0
Human-review: 2/10 traps
Cost per 1000: $0.00

## 2 Failures
1. My card did not work -> confidence 0.40, needs_human True. Fix: send to human.
2. Why did you take money? -> could be fee or fraud. We choose fee. Fix: if did not ask + money, upgrade to fraud.

## AI tools
We used Meta AI for help writing code and docs. Traps were written by us.
