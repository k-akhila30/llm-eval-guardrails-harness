"""CLI: eval run / compare / report / guardrails"""
from __future__ import annotations
import argparse, json, pathlib, sys
from .harness import run_eval, compare_runs, guardrail_benchmark, write_reports

def main(argv=None):
    p=argparse.ArgumentParser(prog="llm-eval",description="Domain-agnostic LLM evaluation, guardrails, and regression harness")
    sub=p.add_subparsers(dest="cmd",required=True)
    r=sub.add_parser("run"); r.add_argument("--model",default="mock-good"); r.add_argument("--dataset",default=None)
    r.add_argument("--run-id",default=None); r.add_argument("--outdir",default="reports")
    c=sub.add_parser("compare"); c.add_argument("baseline"); c.add_argument("candidate")
    g=sub.add_parser("guardrails"); g.add_argument("--text",required=True)
    b=sub.add_parser("benchmark")
    a=p.parse_args(argv)
    if a.cmd=="run":
        run=run_eval(a.model,a.dataset,a.run_id)
        bench=guardrail_benchmark()
        j,m=write_reports(run,a.outdir,benchmark=bench)
        print(json.dumps({k:run[k] for k in ("run_id","model","n","summary","failure_taxonomy","guardrail_hit_rate")},indent=2))
        print(f"Reports: {j} , {m}"); return 0
    if a.cmd=="compare":
        base=json.loads(pathlib.Path(a.baseline).read_text()); cand=json.loads(pathlib.Path(a.candidate).read_text())
        comp=compare_runs(base,cand); print(json.dumps(comp,indent=2))
        return 0 if comp["passed"] else 1
    if a.cmd=="guardrails":
        from .guardrails import check_all; print(json.dumps(check_all(a.text),indent=2)); return 0
    if a.cmd=="benchmark":
        print(json.dumps(guardrail_benchmark(),indent=2)); return 0
if __name__=="__main__": sys.exit(main())
