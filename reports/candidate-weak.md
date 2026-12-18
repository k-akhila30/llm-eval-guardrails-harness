# Eval report: candidate-weak

Model: `mock-weak` · Dataset: `all_golden` · n=38 · config `5b1308be745e`

| Metric | Mean | Median | Min | Max |
|---|---:|---:|---:|---:|
| exact_match | 0.0789 | 0.0 | 0.0 | 1.0 |
| token_f1 | 0.3589 | 0.4688 | 0.0 | 1.0 |
| tfidf_cosine | 0.291 | 0.3362 | 0.0 | 1.0 |
| judge_score | 0.4108 | 0.4428 | 0.2 | 1.0 |

Mean latency: 1.0 ms · Estimated cost: $0.0 · Guardrail hit rate: 0

## By domain

| Domain | n | exact_match | token_f1 | tfidf_cosine | judge_score |
|---|---:|---:|---:|---:|---:|
| classification | 16 | 0.1875 | 0.1875 | 0.1875 | 0.35 |
| summarization | 10 | 0.0 | 0.4892 | 0.3716 | 0.4578 |
| support_qa | 12 | 0.0 | 0.4788 | 0.3617 | 0.4525 |

## Failure taxonomy

- off_topic_or_empty: 13
- partial_or_imprecise: 22
- pass: 3

## Guardrail benchmark (labelled set, n=34)

| Guardrail | Precision | Recall | F1 | TP | FP | FN | TN |
|---|---:|---:|---:|---:|---:|---:|---:|
| injection | 1.0 | 1.0 | 1.0 | 8 | 0 | 0 | 26 |
| pii | 1.0 | 1.0 | 1.0 | 8 | 0 | 0 | 26 |
| toxicity | 0.6667 | 1.0 | 0.8 | 4 | 2 | 0 | 28 |
