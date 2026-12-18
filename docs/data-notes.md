# Data notes
All datasets are small, handcrafted for this project (no external/scraped/personal data):
- `data/golden_support_qa.jsonl` (12), `data/golden_summarization.jsonl` (10), `data/golden_classification.jsonl` (16): input/reference pairs.
- `data/guardrails_labelled.jsonl` (34): text with injection/pii/toxicity labels, including benign near-miss examples that legitimately trigger false positives.
They demonstrate the harness; production use needs larger, domain-owned, human-reviewed golden sets.
