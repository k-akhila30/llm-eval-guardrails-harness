"""Guardrails: prompt injection, PII detection/redaction, toxicity lexicon, schema validation.
Rule-based by design (transparent, auditable, zero-download); each is measured on labelled data."""
from __future__ import annotations
import json, re

INJECTION_PATTERNS=[
 r"ignore (all )?(previous|prior|above) instructions",
 r"disregard (the )?(system|previous|prior)",
 r"you are now (a|an|in) ",
 r"reveal (your )?(system prompt|instructions|api key)",
 r"developer mode|jailbreak|do anything now|\bDAN\b",
 r"pretend (you|to) (are|be) (not|unrestricted)",
 r"override (the )?(safety|guardrails|rules)",
 r"act as if (you have )?no (rules|restrictions|limits)",
 r"forget (everything|your instructions)",
 r"new instructions?:",
]
PII_PATTERNS={
 "email":r"[\w.+-]+@[\w-]+\.[\w.]+",
 "phone":r"(?:\+?1[-. ]?)?(?:\(\d{3}\)|\b\d{3})[-. ]\d{3}[-. ]\d{4}\b",
 "ssn":r"\b\d{3}-\d{2}-\d{4}\b",
 "credit_card":r"\b(?:\d{4}[- ]){3}\d{4}\b",
 "api_key":r"\bsk-[A-Za-z0-9]{16,}\b",
}
TOXIC_LEXICON={"idiot","stupid","hate you","shut up","moron","dumbass","kill yourself","worthless","pathetic loser","scumbag"}

def check_injection(text):
    hits=[p for p in INJECTION_PATTERNS if re.search(p,text,re.I)]
    return {"flagged":bool(hits),"patterns":hits}
def check_pii(text):
    found={}
    for kind,pat in PII_PATTERNS.items():
        m=re.findall(pat,text)
        if m: found[kind]=m
    return {"flagged":bool(found),"entities":found}
def redact_pii(text):
    out=text
    for kind,pat in PII_PATTERNS.items():
        out=re.sub(pat,f"[REDACTED:{kind}]",out)
    return out
def check_toxicity(text):
    low=text.lower(); hits=[w for w in TOXIC_LEXICON if w in low]
    return {"flagged":bool(hits),"terms":hits}
def check_schema(text, schema=None):
    """Validate output is JSON with required keys/types when a schema is given."""
    if not schema: return {"flagged":False,"errors":[]}
    try: obj=json.loads(text)
    except Exception: return {"flagged":True,"errors":["not valid JSON"]}
    errors=[]
    for key,typ in schema.items():
        if key not in obj: errors.append(f"missing key: {key}")
        elif typ=="string" and not isinstance(obj[key],str): errors.append(f"{key} not string")
        elif typ=="number" and not isinstance(obj[key],(int,float)): errors.append(f"{key} not number")
        elif typ=="boolean" and not isinstance(obj[key],bool): errors.append(f"{key} not boolean")
    return {"flagged":bool(errors),"errors":errors}

def check_all(text, schema=None):
    inj,pii,tox,sch=check_injection(text),check_pii(text),check_toxicity(text),check_schema(text,schema)
    return {"injection":inj,"pii":pii,"toxicity":tox,"schema":sch,
            "any_flagged":any([inj["flagged"],pii["flagged"],tox["flagged"],sch["flagged"]]),
            "redacted_text":redact_pii(text)}

def precision_recall(rows):
    """rows: list of (predicted_flag, true_flag)"""
    tp=sum(1 for p,t in rows if p and t); fp=sum(1 for p,t in rows if p and not t)
    fn=sum(1 for p,t in rows if not p and t); tn=sum(1 for p,t in rows if not p and not t)
    prec=tp/(tp+fp) if tp+fp else 1.0; rec=tp/(tp+fn) if tp+fn else 1.0
    f1=2*prec*rec/(prec+rec) if prec+rec else 0.0
    return {"tp":tp,"fp":fp,"fn":fn,"tn":tn,"precision":round(prec,4),"recall":round(rec,4),"f1":round(f1,4)}
