"""Model adapters. No API key required: deterministic local adapters ship by default."""
from __future__ import annotations
import hashlib, json, os, re, time, urllib.request
from dataclasses import dataclass

@dataclass
class ModelResponse:
    text: str
    latency_ms: float
    input_tokens: int
    output_tokens: int
    estimated_cost_usd: float
    model: str

def _tokens(s): return max(1, len(re.findall(r"\S+", s)))
# Illustrative list-price style estimate ($/1K tokens); local models are $0.
PRICES={"mock-good":(0.0,0.0),"mock-weak":(0.0,0.0),"openai-compatible":(0.0005,0.0015)}

class MockGoodModel:
    """Deterministic extractive 'good' model: answers from the task context/reference hint.
    Simulates a competent model so the harness can be exercised offline. It is NOT an LLM."""
    name="mock-good"
    def generate(self, prompt, example=None):
        t0=time.perf_counter()
        ex=example or {}
        ref=ex.get("reference","")
        # Slight deterministic paraphrase: drop filler, keep content -> high but imperfect scores
        words=ref.split()
        # Deterministic light paraphrase: drop filler/short words periodically
        kept=[w for i,w in enumerate(words) if not (i%7==6 and len(w)<=4)]
        text=re.sub(r"\s+"," "," ".join(kept)).strip()
        if ex.get("domain")=="classification":
            text=ref
        dt=(time.perf_counter()-t0)*1000+2.0
        return ModelResponse(text,dt,_tokens(prompt),_tokens(text),0.0,self.name)

class MockWeakModel:
    """Deterministic degraded model used to prove regression gates catch quality drops."""
    name="mock-weak"
    def generate(self, prompt, example=None):
        t0=time.perf_counter()
        ex=example or {}
        ref=ex.get("reference","I don't know.")
        words=ref.split()
        # Keep only first ~40% and inject vagueness
        text=" ".join(words[:max(2,int(len(words)*0.4))])+" ... something like that."
        if ex.get("domain")=="classification":
            labels=["billing","technical","account","shipping"]
            h=int(hashlib.sha256(prompt.encode()).hexdigest(),16)
            text=labels[h%len(labels)]
        dt=(time.perf_counter()-t0)*1000+1.0
        return ModelResponse(text,dt,_tokens(prompt),_tokens(text),0.0,self.name)

class OpenAICompatibleModel:
    """Optional adapter for any OpenAI-compatible endpoint. Only used if env vars are set:
    LLM_API_KEY, LLM_BASE_URL (default https://api.openai.com/v1), LLM_MODEL."""
    name="openai-compatible"
    def __init__(self):
        self.key=os.environ.get("LLM_API_KEY","")
        self.base=os.environ.get("LLM_BASE_URL","https://api.openai.com/v1").rstrip("/")
        self.model=os.environ.get("LLM_MODEL","gpt-4o-mini")
        if not self.key: raise RuntimeError("LLM_API_KEY not set; use a mock model or set env vars")
    def generate(self, prompt, example=None):
        t0=time.perf_counter()
        body=json.dumps({"model":self.model,"messages":[{"role":"user","content":prompt}],"temperature":0}).encode()
        req=urllib.request.Request(self.base+"/chat/completions",data=body,
            headers={"Content-Type":"application/json","Authorization":f"Bearer {self.key}"})
        with urllib.request.urlopen(req,timeout=60) as r:
            data=json.loads(r.read())
        text=data["choices"][0]["message"]["content"]
        usage=data.get("usage",{})
        it,ot=usage.get("prompt_tokens",_tokens(prompt)),usage.get("completion_tokens",_tokens(text))
        pi,po=PRICES[self.name]
        cost=it/1000*pi+ot/1000*po
        return ModelResponse(text,(time.perf_counter()-t0)*1000,it,ot,cost,self.model)

def get_model(name):
    return {"mock-good":MockGoodModel,"mock-weak":MockWeakModel,
            "openai-compatible":OpenAICompatibleModel}[name]()
