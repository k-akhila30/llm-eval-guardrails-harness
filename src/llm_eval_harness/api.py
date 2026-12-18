"""FastAPI service: /health, /evaluate, /guardrails/check"""
from __future__ import annotations
try:
    from fastapi import FastAPI
    from pydantic import BaseModel
except ImportError as e:  # pragma: no cover
    raise ImportError("Install API extras: pip install -e '.[api]'") from e
from .guardrails import check_all
from .harness import run_eval, guardrail_benchmark
from .scorers import score_all

app=FastAPI(title="LLM Eval & Guardrails Harness",version="0.1.0")
class EvalRequest(BaseModel):
    prediction: str; reference: str; prompt: str=""
class GuardrailRequest(BaseModel):
    text: str; schema_: dict|None=None
@app.get("/health")
def health(): return {"status":"ok","service":"llm-eval-guardrails-harness"}
@app.post("/evaluate")
def evaluate(req: EvalRequest):
    return {"scores":score_all(req.prediction,req.reference),"guardrails":check_all(req.prediction)}
@app.post("/guardrails/check")
def guardrails(req: GuardrailRequest):
    return check_all(req.text, req.schema_)
@app.get("/benchmark/guardrails")
def benchmark(): return guardrail_benchmark()
@app.post("/runs/{model}")
def run(model: str):
    r=run_eval(model); return {k:r[k] for k in ("run_id","model","n","summary","failure_taxonomy")}
