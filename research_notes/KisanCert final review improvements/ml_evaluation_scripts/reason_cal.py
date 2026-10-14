"""Run from the repo root:  python3 research_notes/.../ml_evaluation_scripts/reason_cal.py
Reason classifier: leave-one-group-out calibration (ECE, log-loss), class_weight comparison, nested Platt/isotonic, reliability bins, risk-coverage, split-conformal."""
import os, sys, json, warnings
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS"): os.environ.setdefault(_v,"1")
warnings.filterwarnings("ignore")
ROOT=os.environ.get("KISANCERT_ROOT", os.getcwd())
sys.path.insert(0, ROOT); os.chdir(ROOT)
import numpy as np
from collections import defaultdict
from src.model.reason_classifier import (load_dataset, normalise, build_pipeline, LABELS, ACTIONABLE)
from sklearn.model_selection import GroupKFold
from sklearn.calibration import CalibratedClassifierCV
from sklearn.isotonic import IsotonicRegression
from sklearn.linear_model import LogisticRegression

rows_all = load_dataset()
rows = [r for r in rows_all if r["split_role"]=="train_eval"]
T = [normalise(r["text"]) for r in rows]; Y = np.array([r["label"] for r in rows]); G = np.array([r["group"] for r in rows])
PROV = np.array([r["provenance"] for r in rows])
print("n rows", len(rows), "groups", len(set(G)))

def logo_probs(C, class_weight="balanced", calib=None):
    P = np.full((len(rows), 3), np.nan); nov = np.zeros(len(rows), bool)
    for g in sorted(set(G)):
        te = np.where(G==g)[0]; tr = np.where(G!=g)[0]
        pipe = build_pipeline(C); pipe.set_params(lr__class_weight=class_weight)
        if calib is None:
            pipe.fit([T[i] for i in tr], Y[tr])
            tf = pipe.named_steps["tfidf"]; X = tf.transform([T[i] for i in te])
            pr = pipe.named_steps["lr"].predict_proba(X)
            cls = list(pipe.named_steps["lr"].classes_)
        else:
            inner = list(GroupKFold(n_splits=5).split(np.zeros(len(tr)), Y[tr], G[tr]))
            cc = CalibratedClassifierCV(pipe, method=calib, cv=inner)
            cc.fit([T[i] for i in tr], Y[tr])
            X = [T[i] for i in te]; pr = cc.predict_proba(X); cls = list(cc.classes_)
            tfv = pipe.named_steps["tfidf"]
        order = [cls.index(l) for l in LABELS]
        for k,i in enumerate(te): P[i] = pr[k][order]
    return P

def ece(conf, correct, bins=10):
    edges = np.linspace(0,1,bins+1); e=0; n=len(conf)
    for lo,hi in zip(edges[:-1],edges[1:]):
        m = (conf>lo)&(conf<=hi) if lo>0 else (conf>=lo)&(conf<=hi)
        if m.sum(): e += m.sum()/n*abs(conf[m].mean()-correct[m].mean())
    return e

def report(name, P):
    idx = {l:i for i,l in enumerate(LABELS)}
    top = P.argmax(1); conf = P.max(1); true = np.array([idx[y] for y in Y])
    correct = (top==true).astype(float)
    logloss = -np.mean(np.log(np.clip(P[np.arange(len(Y)), true],1e-9,1)))
    brier = np.mean(np.sum((P - np.eye(3)[true])**2,1))
    print(f"{name:34s} acc {correct.mean():.3f}  top-label ECE(10 bins) {ece(conf,correct):.3f}  logloss {logloss:.3f}  Brier {brier:.3f}  mean conf {conf.mean():.3f}")
    return conf, correct

out = {}
for cw in ("balanced", None):
    for C in (100.0, 10.0, 1.0):
        P = logo_probs(C, cw); out[(cw,C)] = P
        report(f"LOGO C={C} class_weight={cw}", P)
P100 = out[("balanced",100.0)]
for meth in ("sigmoid","isotonic"):
    Pc = logo_probs(100.0, "balanced", calib=meth); out[("cal",meth)] = Pc
    report(f"LOGO C=100 bal + {meth} (nested)", Pc)

# reliability table for C=100 balanced
conf, correct = report("reliability base", P100)
print("\nReliability (LOGO, C=100, balanced): bin, n, mean_conf, empirical_acc")
for lo,hi in [(0,.5),(.5,.7),(.7,.9),(.9,.95),(.95,.99),(.99,1.0001)]:
    m=(conf>=lo)&(conf<hi)
    if m.sum(): print(f"  [{lo:.2f},{hi:.2f}) n={m.sum():3d} conf={conf[m].mean():.3f} acc={correct[m].mean():.3f}")

# risk-coverage: score = max prob among actionable; act if top is actionable & score>=tau
def rc_curve(P, taus):
    idx = {l:i for i,l in enumerate(LABELS)}
    top = P.argmax(1); conf = P.max(1)
    act_mask_top = np.isin(top, [idx[a] for a in ACTIONABLE])
    res=[]
    for t in taus:
        acts = act_mask_top & (conf>=t)
        n_act = acts.sum()
        unsafe = sum(1 for i in np.where(acts)[0] if LABELS[top[i]]!=Y[i])
        covered_correct = sum(1 for i in np.where(acts)[0] if LABELS[top[i]]==Y[i])
        res.append((t, n_act/len(Y), unsafe, n_act, covered_correct))
    return res
taus = [0.5,0.6,0.7,0.8,0.9,0.95,0.97,0.98,0.99,0.995]
print("\nRisk-coverage (LOGO, C=100 balanced): tau, act-rate(all rows), n_act, unsafe, selective_risk, correct_acts/actionable_total")
nact_total = int(np.isin(Y, ACTIONABLE).sum())
for t,cv,u,na,cc in rc_curve(P100, taus):
    print(f"  tau={t:.3f} act_rate={cv:.3f} n_act={na:3d} unsafe={u:2d} sel_risk={(u/na if na else 0):.3f} recall={cc}/{nact_total}")

# Clopper-Pearson upper bound for 0 unsafe among N 'other' rows (n=116) and among n_act acts
from scipy.stats import beta
def cp_upper(k,n,a=0.05): return 1.0 if k==n else beta.ppf(1-a, k+1, n-k)
print("\nCP 95% one-sided upper bound, 0 unsafe of 116 'other' rows:", round(cp_upper(0,116),4), "; of 32 acts:", round(cp_upper(0,32),4), "; of 3 external acts:", round(cp_upper(0,3),3))

# Conformal (LAC) with group-held-out calibration: for each held-out group g, quantile from other groups' OOF probs
idx = {l:i for i,l in enumerate(LABELS)}
true = np.array([idx[y] for y in Y])
def conformal_eval(P, alpha):
    s = 1 - P[np.arange(len(Y)), true]       # nonconformity on true label
    sets = []; cover=[]
    for g in sorted(set(G)):
        te = np.where(G==g)[0]; cal = np.where(G!=g)[0]
        n = len(cal); k = int(np.ceil((n+1)*(1-alpha)))
        q = np.sort(s[cal])[min(k,n)-1]
        for i in te:
            ps = {j for j in range(3) if 1-P[i,j] <= q}
            sets.append((i, ps)); cover.append(true[i] in ps)
    sets.sort(key=lambda x:x[0])
    sizes = np.array([len(ps) for _,ps in sets])
    single = np.array([len(ps)==1 for _,ps in sets])
    # act = singleton set whose element is actionable
    act = np.array([len(ps)==1 and list(ps)[0] in [idx[a] for a in ACTIONABLE] for _,ps in sets])
    unsafe = sum(1 for (i,ps),a in zip(sets,act) if a and list(ps)[0]!=true[i])
    cov = np.mean(cover)
    print(f"  alpha={alpha:.2f}: empirical coverage {cov:.3f} (target {1-alpha:.2f}); singleton rate {single.mean():.3f}; act rate {act.mean():.3f} ({act.sum()} rows); unsafe among acts {unsafe}; mean set size {sizes.mean():.2f}")
print("\nSplit-conformal (LAC), calibration quantile leaves out the test row's group; probs = LOGO OOF, C=100 balanced")
for a in (0.30,0.20,0.10,0.05,0.01): conformal_eval(P100, a)
print("per-group coverage spread at alpha=0.10:")
