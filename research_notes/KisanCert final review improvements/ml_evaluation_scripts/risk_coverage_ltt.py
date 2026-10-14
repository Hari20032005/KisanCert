"""Run from the repo root:  python3 research_notes/.../ml_evaluation_scripts/risk_coverage_ltt.py
Reason classifier: risk-coverage + reliability figure and a Learn-then-Test (Clopper-Pearson, fixed-sequence) floor. Writes risk_coverage.png to the cwd."""
"""Risk-coverage curve + Learn-then-Test style floor for the refusal-reason classifier.
Run from the repo root:  python3 risk_coverage_ltt.py
Uses only the repo's own functions and the leave-one-group-out out-of-fold probabilities."""
import os, sys, warnings
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS"): os.environ.setdefault(_v,"1")
warnings.filterwarnings("ignore")
ROOT=os.environ.get("KISANCERT_ROOT", os.getcwd())
sys.path.insert(0, ROOT); os.chdir(ROOT)
import numpy as np
from scipy.stats import beta
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from src.model.reason_classifier import load_dataset, normalise, build_pipeline, LABELS, ACTIONABLE

rows = [r for r in load_dataset() if r["split_role"]=="train_eval"]
T=[normalise(r["text"]) for r in rows]; Y=np.array([r["label"] for r in rows]); G=np.array([r["group"] for r in rows])
EXT = np.array([r["provenance"] in ("source_institutional","source_reported") for r in rows])

# 1. LOGO out-of-fold probabilities (same as the repo's evaluation)
P = np.zeros((len(rows),3))
for g in sorted(set(G)):
    te=np.where(G==g)[0]; tr=np.where(G!=g)[0]
    pipe=build_pipeline(100.0); pipe.fit([T[i] for i in tr], Y[tr])
    cls=list(pipe.named_steps["lr"].classes_); order=[cls.index(l) for l in LABELS]
    pr=pipe.predict_proba([T[i] for i in te])
    for k,i in enumerate(te): P[i]=pr[k][order]
top=P.argmax(1); conf=P.max(1)
top_lab=np.array([LABELS[i] for i in top])
actionable_top=np.isin(top_lab, ACTIONABLE)
unsafe_if_act = actionable_top & (top_lab!=Y)

taus=np.round(np.arange(0.50,1.0,0.005),3)
def cp_upper(k,n,delta): return 1.0 if k>=n else beta.ppf(1-delta, k+1, n-k)

# 2. Risk-coverage: coverage = share of ACTIONABLE rows correctly acted on (useful coverage),
#    risk = unsafe actions / all rows (per-item loss, what a certificate would carry)
cov=[]; risk=[]; sel_risk=[]; nact=[]
for t in taus:
    a = actionable_top & (conf>=t)
    cov.append(np.mean(a & (top_lab==Y) & np.isin(Y,ACTIONABLE)) / np.mean(np.isin(Y,ACTIONABLE)))
    risk.append(np.mean(a & (top_lab!=Y)))
    nact.append(a.sum()); sel_risk.append(((a&(top_lab!=Y)).sum()/a.sum()) if a.sum() else 0.0)
cov=np.array(cov); risk=np.array(risk)

# 3. Learn-then-Test, fixed-sequence: walk tau from high to low, keep lowering while
#    the exact (Clopper-Pearson) upper bound on P(unsafe action) stays <= alpha.
def ltt_floor(alpha, delta, loss_mask=None, rows_mask=None):
    n = len(Y) if rows_mask is None else rows_mask.sum()
    chosen=None
    for t in sorted(taus, reverse=True):
        a = actionable_top & (conf>=t) & (top_lab!=Y)
        k = a.sum() if rows_mask is None else (a & rows_mask).sum()
        if cp_upper(int(k), int(n), delta) <= alpha: chosen=t
        else: break
    return chosen

print("tau  coverage_of_actionable  unsafe_per_row  n_unsafe  acts  selective_risk  CP95_upper(per-row)")
for t in (0.90,0.95,0.97,0.98,0.99):
    i=list(taus).index(t); k=int(round(risk[i]*len(Y)))
    print(f"{t:.3f}   {cov[i]:.3f}   {risk[i]:.4f}   {k}  {nact[i]}  {sel_risk[i]:.3f}  {cp_upper(k,len(Y),0.05):.4f}")
for alpha in (0.01,0.02,0.03,0.05):
    f=ltt_floor(alpha,0.05)
    if f:
        i=list(taus).index(f); print(f"LTT (delta=0.05): P(unsafe action) <= {alpha:.2f} -> floor {f:.3f}, covers {cov[i]:.3f} of actionable rows ({nact[i]} acts)")
    else: print(f"LTT: alpha={alpha}: no tau certifies it")

# 4. External-only view
ext_act = actionable_top & (conf>=0.99) & EXT
print("external rows n", EXT.sum(), "acts at .99:", ext_act.sum(), "unsafe among them:", (ext_act & (top_lab!=Y)).sum())
ext_top1 = (top_lab[EXT]==Y[EXT]).mean(); print("external top-1 acc", round(ext_top1,3), "n", EXT.sum())

# 5. Figure
fig,ax=plt.subplots(1,2,figsize=(10,4))
ax[0].plot(risk*100, cov*100, drawstyle="steps-post", color="#1f4e79")
for t in (0.90,0.97,0.99):
    i=list(taus).index(t); ax[0].annotate(f"floor {t}", (risk[i]*100, cov[i]*100), textcoords="offset points", xytext=(6,-4), fontsize=8); ax[0].plot(risk[i]*100, cov[i]*100,"o",color="#c0392b",ms=4)
ax[0].set_xlabel("Unsafe actions, % of all test rows (leave-one-group-out)"); ax[0].set_ylabel("Actionable refusals correctly named, %"); ax[0].set_title("Risk-coverage curve"); ax[0].grid(alpha=.3)
ax[1].plot([0,1],[0,1],"k:",lw=1)
bins=np.array([0.5,0.7,0.9,0.95,0.99,1.0001]); mids=[];accs=[];ns=[]
correct=(top_lab==Y)
for lo,hi in zip(bins[:-1],bins[1:]):
    m=(conf>=lo)&(conf<hi)
    if m.sum(): mids.append(conf[m].mean()); accs.append(correct[m].mean()); ns.append(m.sum())
ax[1].plot(mids,accs,"o-",color="#1f4e79")
for x,yv,n in zip(mids,accs,ns): ax[1].annotate(f"n={n}",(x,yv),textcoords="offset points",xytext=(4,-10),fontsize=7)
ax[1].set_xlabel("Predicted top-class probability"); ax[1].set_ylabel("Observed accuracy"); ax[1].set_title("Reliability (LOGO)"); ax[1].grid(alpha=.3)
plt.tight_layout(); out="risk_coverage.png"; plt.savefig(out,dpi=130); print("saved",out)
