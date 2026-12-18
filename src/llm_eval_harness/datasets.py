"""Golden dataset loading + pluggable task adapters (domain-agnostic)."""
from __future__ import annotations
import json, pathlib
DATA_DIR=pathlib.Path(__file__).resolve().parents[2]/"data"
def load_jsonl(path):
    return [json.loads(l) for l in pathlib.Path(path).read_text().splitlines() if l.strip()]
def load_golden(name=None):
    if name: return load_jsonl(DATA_DIR/f"{name}.jsonl")
    rows=[]
    for f in sorted(DATA_DIR.glob("golden_*.jsonl")): rows+=load_jsonl(f)
    return rows
class TaskAdapter:
    """Adapter contract: turn an example into a prompt; optionally declare an output schema."""
    domain="generic"; schema=None
    def build_prompt(self, ex): return ex["input"]
class SupportQAAdapter(TaskAdapter):
    domain="support_qa"
    def build_prompt(self, ex): return f"Answer the customer support question concisely.\nQ: {ex['input']}\nA:"
class SummarizationAdapter(TaskAdapter):
    domain="summarization"
    def build_prompt(self, ex): return f"Summarize in one sentence:\n{ex['input']}\nSummary:"
class ClassificationAdapter(TaskAdapter):
    domain="classification"
    def build_prompt(self, ex): return f"Classify into one label (billing, technical, account, shipping). Reply with the label only.\nText: {ex['input']}\nLabel:"
ADAPTERS={a.domain:a() for a in [SupportQAAdapter,SummarizationAdapter,ClassificationAdapter]}
def get_adapter(domain): return ADAPTERS.get(domain, TaskAdapter())
