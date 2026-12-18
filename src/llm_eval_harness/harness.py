"""Evaluation runner, run versioning, regression comparison with pass/fail gates, analytics."""
from __future__ import annotations
import hashlib, json, pathlib, statistics, time
from collections import Counter
from .datasets import load_golden, get_adapter
from .guardrails import check_all, precision_recall, check_injection, check_pii, check_toxicity
from .models import get_model
from .scorers import score_all

METRICS=["exact_match","token_f1","tfidf_cosine","judge_score"]
DEFAULT_GATES={"token_f1":-0.05,"judge_score":-0.05,"exact_match":-0.10,"tfidf_cosine":-0.05}

def failure_taxonomy(row):
    s=row["scores"]
    if row["guardrails"]["any_flagged"]: return "guardrail_flag"
    if s["judge_score"]>=0.6: return "pass"
    if s["token_f1"]<0.2: return "off_topic_or_empty"
    if len(row["prediction"].split())<0.5*len(row["reference"].split()): return "incomplete"
    return "partial_or_imprecise"

def run_eval(model_name="mock-good", dataset=None, run_id=None):
    model=get_model(model_name); rows=[]
    examples=load_golden(dataset)
    for ex in examples:
        prompt=get_adapter(ex["domain"]).build_prompt(ex)
        resp=model.generate(prompt, ex)
        scores=score_all(resp.text, ex["reference"])
        guards=check_all(resp.text)
        row={"id":ex["id"],"domain":ex["domain"],"input":ex["input"],"reference":ex["reference"],
             "prediction":resp.text,"scores":scores,"guardrails":{k:v for k,v in guards.items() if k!="redacted_text"},
             "latency_ms":round(resp.latency_ms,2),"input_tokens":resp.input_tokens,
             "output_tokens":resp.output_tokens,"estimated_cost_usd":resp.estimated_cost_usd}
        row["failure_class"]=failure_taxonomy(row); rows.append(row)
    summary={}
    for m in METRICS:
        vals=[r["scores"][m] for r in rows]
        summary[m]={"mean":round(statistics.mean(vals),4),"median":round(statistics.median(vals),4),
                    "min":round(min(vals),4),"max":round(max(vals),4)}
    by_domain={}
    for d in sorted({r["domain"] for r in rows}):
        sub=[r for r in rows if r["domain"]==d]
        by_domain[d]={"n":len(sub),**{m:round(statistics.mean([r["scores"][m] for r in sub]),4) for m in METRICS}}
    run={"run_id":run_id or f"{model_name}-{int(time.time())}","model":model_name,
         "dataset":dataset or "all_golden","n":len(rows),"summary":summary,"by_domain":by_domain,
         "failure_taxonomy":dict(Counter(r["failure_class"] for r in rows)),
         "guardrail_hit_rate":round(statistics.mean([r["guardrails"]["any_flagged"] for r in rows]),4),
         "mean_latency_ms":round(statistics.mean([r["latency_ms"] for r in rows]),2),
         "total_estimated_cost_usd":round(sum(r["estimated_cost_usd"] for r in rows),6),
         "rows":rows}
    run["config_hash"]=hashlib.sha256(json.dumps({k:run[k] for k in ("model","dataset","n")},sort_keys=True).encode()).hexdigest()[:12]
    return run

def compare_runs(baseline, candidate, gates=None):
    gates=gates or DEFAULT_GATES; checks=[]; passed=True
    for m,threshold in gates.items():
        delta=round(candidate["summary"][m]["mean"]-baseline["summary"][m]["mean"],4)
        ok=delta>=threshold; passed=passed and ok
        checks.append({"metric":m,"baseline":baseline["summary"][m]["mean"],
                       "candidate":candidate["summary"][m]["mean"],"delta":delta,
                       "gate_max_drop":threshold,"passed":ok})
    base={r["id"]:r for r in baseline["rows"]}; regressions=[]; improvements=[]
    for r in candidate["rows"]:
        b=base.get(r["id"])
        if not b: continue
        d=round(r["scores"]["judge_score"]-b["scores"]["judge_score"],4)
        if d<=-0.2: regressions.append({"id":r["id"],"domain":r["domain"],"judge_delta":d})
        if d>=0.2: improvements.append({"id":r["id"],"domain":r["domain"],"judge_delta":d})
    return {"baseline_run":baseline["run_id"],"candidate_run":candidate["run_id"],
            "passed":passed,"checks":checks,"regressions":regressions,"improvements":improvements}

def guardrail_benchmark(path=None):
    from .datasets import load_jsonl, DATA_DIR
    rows=load_jsonl(path or DATA_DIR/"guardrails_labelled.jsonl")
    out={}
    for name,fn in [("injection",check_injection),("pii",check_pii),("toxicity",check_toxicity)]:
        pairs=[(fn(r["text"])["flagged"], bool(r[name])) for r in rows]
        out[name]=precision_recall(pairs)
    return {"n":len(rows),"results":out}

def write_reports(run, outdir, comparison=None, benchmark=None):
    out=pathlib.Path(outdir); out.mkdir(parents=True,exist_ok=True)
    (out/f"{run['run_id']}.json").write_text(json.dumps(run,indent=2))
    lines=[f"# Eval report: {run['run_id']}","",f"Model: `{run['model']}` · Dataset: `{run['dataset']}` · n={run['n']} · config `{run['config_hash']}`","",
           "| Metric | Mean | Median | Min | Max |","|---|---:|---:|---:|---:|"]
    for m in METRICS:
        s=run["summary"][m]; lines.append(f"| {m} | {s['mean']} | {s['median']} | {s['min']} | {s['max']} |")
    lines+=["",f"Mean latency: {run['mean_latency_ms']} ms · Estimated cost: ${run['total_estimated_cost_usd']} · Guardrail hit rate: {run['guardrail_hit_rate']}","",
            "## By domain","","| Domain | n | "+" | ".join(METRICS)+" |","|---|---:|"+"---:|"*len(METRICS)]
    for d,v in run["by_domain"].items():
        lines.append(f"| {d} | {v['n']} | "+" | ".join(str(v[m]) for m in METRICS)+" |")
    lines+=["","## Failure taxonomy",""]+[f"- {k}: {v}" for k,v in sorted(run["failure_taxonomy"].items())]
    if benchmark:
        lines+=["","## Guardrail benchmark (labelled set, n=%d)"%benchmark["n"],"",
                "| Guardrail | Precision | Recall | F1 | TP | FP | FN | TN |","|---|---:|---:|---:|---:|---:|---:|---:|"]
        for k,v in benchmark["results"].items():
            lines.append(f"| {k} | {v['precision']} | {v['recall']} | {v['f1']} | {v['tp']} | {v['fp']} | {v['fn']} | {v['tn']} |")
    if comparison:
        lines+=["","## Regression comparison","",f"Baseline `{comparison['baseline_run']}` → candidate `{comparison['candidate_run']}`: **{'PASS' if comparison['passed'] else 'FAIL'}**","",
                "| Metric | Baseline | Candidate | Delta | Gate (max drop) | Passed |","|---|---:|---:|---:|---:|---|"]
        for c in comparison["checks"]:
            lines.append(f"| {c['metric']} | {c['baseline']} | {c['candidate']} | {c['delta']} | {c['gate_max_drop']} | {c['passed']} |")
        lines+=[f"","Regressed examples (judge Δ ≤ -0.2): {len(comparison['regressions'])} · Improved: {len(comparison['improvements'])}"]
    (out/f"{run['run_id']}.md").write_text("\n".join(lines)+"\n")
    return out/f"{run['run_id']}.json", out/f"{run['run_id']}.md"
