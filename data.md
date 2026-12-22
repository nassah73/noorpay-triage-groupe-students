# Data Exploration

Source: noorpay-data.zip - BANKING77 (English) + ArBanking77 (Darija), relabelled for NoorPay.
We did not change labels or taxonomy.md. Dev is only for measuring.

## Counts (from Appendix A of the assignment)

| Category | Train EN | Train Darija | Dev EN | Dev Darija | Team |
| --- | --- | --- | --- | --- | --- |
| card_problem | 2764 | 884 | 86 | 93 | cards |
| transfer_problem | 2400 | 686 | 75 | 73 | payments |
| fee_dispute | 1808 | 449 | 57 | 48 | billing |
| other | 1116 | 355 | 35 | 38 | general |
| account_access | 743 | 243 | 23 | 26 | accounts |
| suspected_fraud | 767 | 219 | 24 | 23 | fraud |
| Total | 9598 | 2836 | 300 | 301 | - |

Train total: 12434. Dev total: 601.

## What it means for the design

1. Imbalanced: cards + transfers = more than half. Fraud is only 8%.
   Accuracy alone hides fraud failures, so we report macro F1 and fraud recall.
2. Darija is 23% of train but 50% of dev. A model good in English can fail in Darija,
   so we report English and Darija separately.
3. Messages are short: median 10 words EN, 7 words Darija. Only 1.8% contain a digit,
   so amount / date / transaction_id are usually empty.
4. Urgency: 20% high, 52% normal, 27% low. It follows from intent.

## 5 doubtful labels

1. Darija crypto messages labelled `beneficiary_not_allowed` -> `transfer_problem`,
   but the user talks about buying crypto, not a transfer.
2. `card_swallowed` vs `contactless_not_working` in Darija: same words "card did not work"
   appear with two different intents.
3. Short "my card" messages: could be `card_problem` or `other`, label depends on one word.
4. Fee messages: "why did you take money?" could be `fee_dispute` or `suspected_fraud`.
5. Login messages in Darija: "ma qdrtch ndkhol" could be `account_access` or `other`.

We keep the labels as given. Some of our "errors" are errors in the data.
