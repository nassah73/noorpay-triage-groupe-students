# NoorPay - Design Document

## 1. Objectives

**Business objective:** A fraud complaint must reach the fraud team in less than 5 minutes.
A fraud case sent to the wrong team costs money and trust.

**ML metric:** Fraud recall. We must catch almost all fraud cases, even if we make
some mistakes on other categories.

**Most expensive error:** Sending `suspected_fraud` to the `cards` team instead of the
`fraud` team. The second most expensive error is sending a high urgency case as low urgency.

## 2. Complexity Ladder

We choose: **Keyword Rules (baseline) + Classic Classifier (TF-IDF + Logistic Regression)**.

- Keyword rules: Fast, explainable, good for fraud and for traps.
- Classifier: Learns from train.jsonl, works for English and Darija.

**Why not one step higher?**
We do NOT use an LLM or an agent because:
1. Cost: LLM API costs money for every complaint.
2. Latency: LLM is slow, we need 220 complaints in < 10 minutes.
3. Privacy: Complaints contain personal data. Loi 09-08 in Morocco requires us to
   keep personal data in Morocco. Sending it to an external API is risky.
4. Reliability: LLM can hallucinate and can follow hidden instructions in complaints.

## 3. Model: API or Self-hosted?

**Self-hosted.**

- Cost: 0 MAD per complaint after training.
- Quality: TF-IDF + Logistic Regression is enough for short messages (median 10 words).
- Privacy / Loi 09-08: Data never leaves our laptop / server. No PIN or card number
  is sent to an external API. We mask PIN and card numbers before storage.

## 4. Architecture

```mermaid
flowchart LR
    A[Ingestion: complaints.jsonl] --> B[Guardrails: Masking + Injection Filter]
    B --> C[Classifier: Rules + TF-IDF]
    C --> D{Confidence ?}
    D -- High --> E[Routing Table]
    D -- Low --> F[Human Review Queue]
    E --> G[Storage: results.jsonl]
    F --> G

## 5. Serving: Batch or Real-time?

**Batch every 5 minutes.**

- Complaints are not chat messages, nobody waits for an instant answer.
- Batch is cheaper and simpler.
- Exception: Fraud. If the rule detects fraud, we route it immediately with high urgency,
  we do not wait for the batch.

Acceptable delay: Fraud < 5 minutes, other categories < 30 minutes.

## 6. Failure Plan

- If model is slow (> 10 sec): timeout, fallback to keyword rules only.
- If model crashes: fallback to keyword rules.
- If everything fails: send all complaints to Human Review Queue with `needs_human=True`.
  The pipeline never crashes (R1).

## 7. Monitoring

We watch in production:
- Fraud recall
- Macro F1 for English and for Darija separately
- Human-review share (should stay < 30%)
- Latency p50 / p95
- Share of masked PINs / cards

**Expected drift:** When NoorPay launches a new service (for example crypto or new card),
new words will appear. Darija words change fast. We will see confidence drop and
human-review share go up. Fix: retrain on new labelled data.
