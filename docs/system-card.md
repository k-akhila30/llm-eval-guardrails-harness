# System card — LLM Eval & Guardrails Harness

**Purpose.** Evaluate any LLM-backed feature across domains, detect unsafe inputs/outputs, and block quality regressions in CI — without requiring a paid API key to run, test, or demo.

**What it is / is not.** A harness, not a model. Default adapters (`mock-good`, `mock-weak`) are deterministic simulators for offline testing and regression-gate proof; scores on them demonstrate the harness, not real LLM quality. The optional OpenAI-compatible adapter evaluates a real endpoint when `LLM_API_KEY`/`LLM_BASE_URL`/`LLM_MODEL` are set.

**Scorers.** Exact match, token F1, TF-IDF cosine (offline embedding-similarity slot; swap in sentence-transformers for semantic scoring), and an LLM-judge interface with a deterministic mock judge (lexical rubric). Mock-judge scores correlate with overlap, not truth — calibrate against human labels before trusting gates in production.

**Guardrails.** Transparent rule-based detectors: prompt-injection patterns, PII regexes with redaction, toxicity lexicon, JSON schema validation. Measured precision/recall on the shipped labelled set is in the README. Rule-based guardrails miss paraphrased attacks and novel PII formats; layer a classifier model for production.

**Data.** Handcrafted example golden sets (support QA, summarization, classification) and a handcrafted labelled guardrail set, written for this project — no scraped or personal data. Replace with domain golden sets for real use; keep them versioned and leakage-free.

**Risks & mitigations.** False-positive guardrails blocking benign text (measured, see benchmark); judge bias; metric gaming. Mitigations: gates on multiple metrics, per-example regression lists, human review of borderline verdicts.

**Intended use.** Portfolio demonstration and a starting template for eval-driven development: golden sets → scorers → guardrails → regression gates in CI.
