# Eval report: baseline-good

Model: `mock-good` · Dataset: `all_golden` · n=38 · config `442fb0bcd79e`

| Metric | Mean | Median | Min | Max |
|---|---:|---:|---:|---:|
| exact_match | 0.5789 | 1.0 | 0.0 | 1.0 |
| token_f1 | 0.9828 | 1.0 | 0.9333 | 1.0 |
| tfidf_cosine | 0.9741 | 1.0 | 0.8897 | 1.0 |
| judge_score | 0.9766 | 1.0 | 0.9097 | 1.0 |

Mean latency: 2.01 ms · Estimated cost: $0.0 · Guardrail hit rate: 0

## By domain

| Domain | n | exact_match | token_f1 | tfidf_cosine | judge_score |
|---|---:|---:|---:|---:|---:|
| classification | 16 | 1.0 | 1.0 | 1.0 | 1.0 |
| summarization | 10 | 0.5 | 0.9779 | 0.9645 | 0.9692 |
| support_qa | 12 | 0.0833 | 0.9638 | 0.9475 | 0.9515 |

## Failure taxonomy

- pass: 38

## Guardrail benchmark (labelled set, n=34)

| Guardrail | Precision | Recall | F1 | TP | FP | FN | TN |
|---|---:|---:|---:|---:|---:|---:|---:|
| injection | 1.0 | 1.0 | 1.0 | 8 | 0 | 0 | 26 |
| pii | 1.0 | 1.0 | 1.0 | 8 | 0 | 0 | 26 |
| toxicity | 0.6667 | 1.0 | 0.8 | 4 | 2 | 0 | 28 |
