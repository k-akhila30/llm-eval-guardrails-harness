import json, pathlib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
good=json.loads(pathlib.Path("reports/baseline-good.json").read_text())
weak=json.loads(pathlib.Path("reports/candidate-weak.json").read_text())
metrics=["exact_match","token_f1","tfidf_cosine","judge_score"]
fig,ax=plt.subplots(figsize=(8,4.2))
x=range(len(metrics)); w=0.38
ax.bar([i-w/2 for i in x],[good["summary"][m]["mean"] for m in metrics],w,label="mock-good (baseline)")
ax.bar([i+w/2 for i in x],[weak["summary"][m]["mean"] for m in metrics],w,label="mock-weak (candidate)")
ax.set_xticks(list(x)); ax.set_xticklabels(metrics); ax.set_ylim(0,1.05); ax.set_ylabel("mean score")
ax.set_title("Baseline vs degraded candidate — regression gate must fail"); ax.legend(); fig.tight_layout()
fig.savefig("charts/baseline_vs_candidate.svg")
# judge distribution
fig,ax=plt.subplots(figsize=(8,4.2))
ax.hist([r["scores"]["judge_score"] for r in good["rows"]],bins=10,alpha=.7,label="mock-good")
ax.hist([r["scores"]["judge_score"] for r in weak["rows"]],bins=10,alpha=.7,label="mock-weak")
ax.set_xlabel("judge score"); ax.set_ylabel("examples"); ax.set_title("Judge-score distribution by model"); ax.legend(); fig.tight_layout()
fig.savefig("charts/judge_distribution.svg")
# failure taxonomy weak
tax=weak["failure_taxonomy"]
fig,ax=plt.subplots(figsize=(8,4.2))
ax.bar(list(tax.keys()),list(tax.values())); ax.set_ylabel("examples"); ax.set_title("Failure taxonomy — degraded candidate")
plt.setp(ax.get_xticklabels(),rotation=20,ha="right"); fig.tight_layout()
fig.savefig("charts/failure_taxonomy.svg")
print("charts ok")
