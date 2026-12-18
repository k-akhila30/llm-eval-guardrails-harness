"""Scorers: exact match, token F1, TF-IDF embedding similarity, mock LLM-judge interface."""
from __future__ import annotations
import math, re
from collections import Counter

def normalize(s): return re.sub(r"[^a-z0-9 ]","",s.lower()).split()
def exact_match(pred, ref): return 1.0 if normalize(pred)==normalize(ref) else 0.0
def token_f1(pred, ref):
    p,r=Counter(normalize(pred)),Counter(normalize(ref))
    if not p or not r: return 0.0
    overlap=sum((p&r).values())
    if overlap==0: return 0.0
    prec,rec=overlap/sum(p.values()),overlap/sum(r.values())
    return 2*prec*rec/(prec+rec)
def tfidf_cosine(pred, ref, corpus=None):
    """TF-IDF cosine similarity. No downloads; corpus defaults to the pair itself.
    A drop-in slot for real embeddings (sentence-transformers) when available."""
    docs=[normalize(pred),normalize(ref)]+[normalize(d) for d in (corpus or [])]
    df=Counter()
    for d in docs: df.update(set(d))
    n=len(docs)
    def vec(d):
        tf=Counter(d); return {t:(1+math.log(c))*math.log((1+n)/(1+df[t]))+1 for t,c in tf.items()} if d else {}
    # simpler idf weighting
    def vec2(d):
        tf=Counter(d); out={}
        for t,c in tf.items(): out[t]=(c/max(1,len(d)))*(math.log((1+n)/(1+df[t]))+1)
        return out
    a,b=vec2(docs[0]),vec2(docs[1])
    if not a or not b: return 0.0
    dot=sum(a[t]*b.get(t,0) for t in a)
    na=math.sqrt(sum(v*v for v in a.values())); nb=math.sqrt(sum(v*v for v in b.values()))
    return dot/(na*nb) if na and nb else 0.0

class MockJudge:
    """LLM-as-judge interface with a deterministic offline mock.
    Swap `judge()` for a real model call (see models.OpenAICompatibleModel) in production.
    Rubric: relevance, completeness, faithfulness proxies from lexical overlap + length ratio."""
    name="mock-judge"
    def judge(self, prompt, pred, ref):
        f1=token_f1(pred,ref); cos=tfidf_cosine(pred,ref)
        len_ratio=min(len(normalize(pred)),len(normalize(ref)))/max(1,max(len(normalize(pred)),len(normalize(ref))))
        score=round(0.45*f1+0.35*cos+0.20*len_ratio,4)
        verdict="pass" if score>=0.6 else ("borderline" if score>=0.4 else "fail")
        return {"score":score,"verdict":verdict,
                "rationale":f"f1={f1:.2f} tfidf={cos:.2f} length_ratio={len_ratio:.2f} (mock judge, lexical rubric)"}

def score_all(pred, ref):
    j=MockJudge().judge("",pred,ref)
    return {"exact_match":exact_match(pred,ref),"token_f1":round(token_f1(pred,ref),4),
            "tfidf_cosine":round(tfidf_cosine(pred,ref),4),"judge_score":j["score"],"judge_verdict":j["verdict"]}
