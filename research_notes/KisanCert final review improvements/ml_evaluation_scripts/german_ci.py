"""Run from the repo root:  python3 research_notes/.../ml_evaluation_scripts/german_ci.py
German Credit: reproduce 0.8219, DeLong/bootstrap/Hanley-McNeil CIs, split-to-split variability, repeated-CV, LR baseline, protected-attribute ablation."""
import os, sys, json, warnings
warnings.filterwarnings("ignore")
sys.path.insert(0, os.environ.get("KISANCERT_ROOT", os.getcwd()))
os.chdir(os.environ.get("KISANCERT_ROOT", os.getcwd()))
import numpy as np, pandas as pd, xgboost as xgb
from sklearn.model_selection import train_test_split, RepeatedStratifiedKFold
from sklearn.metrics import roc_auc_score, accuracy_score
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import make_pipeline
from src.model.train import load_german_credit, XGB_PARAMS, _GERMAN_NUMERIC

X, y = load_german_credit()
Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.25, random_state=42, stratify=y)
clf = xgb.XGBClassifier(**XGB_PARAMS).fit(Xtr, ytr)
p = clf.predict_proba(Xte)[:,1]
auc = roc_auc_score(yte, p); acc = accuracy_score(yte, p>=.5)
print("repro AUC %.4f acc %.4f  n_test=%d pos=%d (%.1f%%)  majority-class acc=%.3f" % (auc, acc, len(yte), yte.sum(), 100*yte.mean(), 1-yte.mean()))

# DeLong (single AUC) variance
def delong_ci(y_true, score, alpha=0.05):
    y_true = np.asarray(y_true); score = np.asarray(score)
    pos = score[y_true==1]; neg = score[y_true==0]
    m, n = len(pos), len(neg)
    # placement values
    psi = lambda a,b: (a>b)*1.0 + (a==b)*0.5
    V10 = np.array([psi(pp, neg).mean() for pp in pos])   # per positive
    V01 = np.array([psi(pos, nn).mean() for nn in neg])   # per negative
    auc = V10.mean()
    s10 = V10.var(ddof=1); s01 = V01.var(ddof=1)
    se = np.sqrt(s10/m + s01/n)
    from scipy.stats import norm
    z = norm.ppf(1-alpha/2)
    return auc, se, (auc - z*se, auc + z*se)
a, se, ci = delong_ci(yte, p)
print("DeLong: AUC %.4f SE %.4f 95%% CI [%.3f, %.3f] width %.3f" % (a, se, ci[0], ci[1], ci[1]-ci[0]))

# Hanley-McNeil
def hm_se(A, m, n):
    Q1 = A/(2-A); Q2 = 2*A*A/(1+A)
    return np.sqrt((A*(1-A) + (m-1)*(Q1-A*A) + (n-1)*(Q2-A*A))/(m*n))
m = int(yte.sum()); n = len(yte)-m
se_hm = hm_se(auc, m, n)
print("Hanley-McNeil SE %.4f 95%% CI [%.3f, %.3f]" % (se_hm, auc-1.96*se_hm, auc+1.96*se_hm))

# bootstrap
rng = np.random.default_rng(0)
B=5000; bs=[]
yt = np.asarray(yte); pp = np.asarray(p)
for _ in range(B):
    idx = rng.integers(0, len(yt), len(yt))
    if yt[idx].min()==yt[idx].max(): continue
    bs.append(roc_auc_score(yt[idx], pp[idx]))
bs=np.array(bs)
print("Bootstrap percentile 95%% CI [%.3f, %.3f] width %.3f, SE %.4f (B=%d)" % (*np.percentile(bs,[2.5,97.5]), np.diff(np.percentile(bs,[2.5,97.5]))[0], bs.std(), len(bs)))

# generic: width at AUC=.82 for n=250, 30% pos, via HM
for A in (0.78,0.80,0.82):
    s = hm_se(A, 75, 175); print("HM n=250 pos=75: AUC=%.2f SE=%.4f CI +/- %.3f" % (A, s, 1.96*s))

# variability over random splits with same config
aucs=[]; accs=[]
for seed in range(300):
    a_,b_,c_,d_ = train_test_split(X, y, test_size=0.25, random_state=1000+seed, stratify=y)
    m_ = xgb.XGBClassifier(**{**XGB_PARAMS,"random_state":42}).fit(a_,c_)
    pr = m_.predict_proba(b_)[:,1]
    aucs.append(roc_auc_score(d_, pr)); accs.append(accuracy_score(d_, pr>=.5))
aucs=np.array(aucs)
print("300 random 75/25 stratified splits: AUC mean %.4f SD %.4f  2.5-97.5 pct [%.3f, %.3f]  min %.3f max %.3f; acc mean %.3f" % (aucs.mean(), aucs.std(ddof=1), *np.percentile(aucs,[2.5,97.5]), aucs.min(), aucs.max(), np.mean(accs)))
print("fraction of random splits with AUC >= 0.8219: %.3f ; seed-42 percentile: %.1f" % ((aucs>=auc).mean(), 100*(aucs<auc).mean()))

# Repeated 10-fold CV (10x) pooled-per-fold AUC for XGB config, and LR baseline
rskf = RepeatedStratifiedKFold(n_splits=5, n_repeats=10, random_state=0)
cat_cols = [c for c in X.columns if c not in _GERMAN_NUMERIC]
num_cols = [c for c in X.columns if c in _GERMAN_NUMERIC]
def lr_pipe():
    ct = ColumnTransformer([("num", StandardScaler(), num_cols), ("cat", OneHotEncoder(handle_unknown="ignore"), cat_cols)])
    return make_pipeline(ct, LogisticRegression(max_iter=2000, C=1.0))
res = {"xgb":[], "lr":[]}
for tr, te in rskf.split(X, y):
    m_ = xgb.XGBClassifier(**XGB_PARAMS).fit(X.iloc[tr], y.iloc[tr])
    res["xgb"].append(roc_auc_score(y.iloc[te], m_.predict_proba(X.iloc[te])[:,1]))
    l_ = lr_pipe().fit(X.iloc[tr], y.iloc[tr])
    res["lr"].append(roc_auc_score(y.iloc[te], l_.predict_proba(X.iloc[te])[:,1]))
for k,v in res.items():
    v=np.array(v); print("5x10 repeated 5-fold CV %s: mean AUC %.4f, SD over folds %.4f (fold n=200)" % (k, v.mean(), v.std(ddof=1)))
# LR on seed-42 split
l_ = lr_pipe().fit(Xtr, ytr); print("LR (one-hot) on seed-42 split: AUC %.4f acc %.3f" % (roc_auc_score(yte, l_.predict_proba(Xte)[:,1]), accuracy_score(yte, l_.predict(Xte))))

# ablation: drop protected attrs
drop = ["personal_status_sex","foreign_worker"]
Xtr2, Xte2 = Xtr.drop(columns=drop), Xte.drop(columns=drop)
c2 = xgb.XGBClassifier(**XGB_PARAMS).fit(Xtr2, ytr)
print("XGB w/o personal_status_sex, foreign_worker on seed-42 split: AUC %.4f" % roc_auc_score(yte, c2.predict_proba(Xte2)[:,1]))
r2=[]
for tr, te in rskf.split(X, y):
    m_ = xgb.XGBClassifier(**XGB_PARAMS).fit(X.drop(columns=drop).iloc[tr], y.iloc[tr])
    r2.append(roc_auc_score(y.iloc[te], m_.predict_proba(X.drop(columns=drop).iloc[te])[:,1]))
print("5x10 CV XGB w/o protected attrs: mean AUC %.4f" % np.mean(r2))
