"""Run from the repo root:  python3 research_notes/.../ml_evaluation_scripts/shap_baseline.py
Synthetic corpus: SHAP-argmax vs recorded reason with constant-guess baseline, per-ground recall, generator-ceiling AUC, farmer_category ablation."""
import os, sys, warnings, math
warnings.filterwarnings("ignore")
ROOT=os.environ.get("KISANCERT_ROOT", os.getcwd())
sys.path.insert(0, ROOT); os.chdir(ROOT)
import numpy as np, pandas as pd, xgboost as xgb
from collections import Counter
from sklearn.metrics import roc_auc_score, cohen_kappa_score
from sklearn.model_selection import train_test_split
from src.model.train import RiskModel, NUMERIC, CATEGORICAL, XGB_PARAMS, feature_frame, _encode
from src.pipeline import REASON_CODE_MAP
df = pd.read_csv("data/synth/kcc_applications.csv"); df = df.where(pd.notna(df), None)
rm = RiskModel()
den = df[(df.bank_decision=="deny") & df.deny_reason_code.notna()].copy()
truth = den.deny_reason_code.str.lower().map(lambda c: REASON_CODE_MAP.get(c,c))
print("denied with recorded reason:", len(den)); print(truth.value_counts().to_dict())
# SHAP top driver for every denied row (native TreeSHAP)
cm = rm.cat_maps
X = pd.DataFrame([{**{c: cm.get(c,{}).get(str(r[c]),-1) for c in CATEGORICAL}, **{c: r[c] for c in NUMERIC}} for _,r in den.iterrows()])[rm.features]
contrib = rm.clf.get_booster().predict(xgb.DMatrix(X, feature_names=rm.features), pred_contribs=True)[:,:-1]
top = pd.Series([rm.features[i] for i in contrib.argmax(1)], index=den.index)
print("SHAP argmax distribution:", top.value_counts().to_dict())
acc = (top==truth).mean(); print("SHAP-argmax match (all denied):", round(acc,3))
maj = truth.value_counts(normalize=True).iloc[0]; print("constant-guess baseline (always 'credit_score'):", round(maj,3), " lift over constant: +%.1f pp" % (100*(acc-maj)))
print("Cohen kappa (SHAP argmax vs recorded):", round(cohen_kappa_score(truth, top),3))
# random 1000 sample as the repo does
for seed in (7, 42):
    s = den.sample(n=min(1000,len(den)), random_state=seed).index
    print("  sample seed",seed,"match", round((top[s]==truth[s]).mean(),3))
# per recorded class recall
print(pd.crosstab(truth, top))
# 'always credit_score' per-class
# --- Bayes-optimal AUC from the generator's own logit
DTI_CEILING=0.60
d = df.copy()
dti = ((d.existing_emi*12 + d.loan_amount*0.10)/d.annual_income.clip(lower=1)).round(3)
ha = d.landholding_acres/2.47105
logit = -1.1 + 1.6*d.prior_default + 2.0*np.maximum(0,dti-DTI_CEILING) + 1.4*(600-d.credit_score)/300.0 - 0.35*np.log1p(ha)
print("\nBayes-optimal (true generator logit) AUC on the corpus:", round(roc_auc_score(d.repay_default_risk, logit),4), " base rate", round(d.repay_default_risk.mean(),3))
# retrain without farmer_category: AUC and importance
feat_all = NUMERIC + CATEGORICAL
Xe, _ = _encode(d[feat_all + ["repay_default_risk"]].copy(), cm)
y = Xe.pop("repay_default_risk").astype(int)
aucs = {}
for name, cols in {"all12": feat_all, "no_farmer_category": [c for c in feat_all if c!="farmer_category"]}.items():
    v=[]
    for seed in range(20):
        a,b,c,e = train_test_split(Xe[cols], y, test_size=0.25, random_state=seed, stratify=y)
        m = xgb.XGBClassifier(**XGB_PARAMS).fit(a,c); v.append(roc_auc_score(e, m.predict_proba(b)[:,1]))
    aucs[name]=(np.mean(v), np.std(v,ddof=1))
    print(f"{name}: AUC over 20 random 75/25 splits {np.mean(v):.4f} +/- {np.std(v,ddof=1):.4f}")
# mean |SHAP| share of farmer_category over all rows
Xall = pd.DataFrame([{**{c: cm.get(c,{}).get(str(r[c]),-1) for c in CATEGORICAL}, **{c: r[c] for c in NUMERIC}} for _,r in d.iterrows()])[rm.features]
cs = rm.clf.get_booster().predict(xgb.DMatrix(Xall, feature_names=rm.features), pred_contribs=True)[:,:-1]
imp = pd.Series(np.abs(cs).mean(0), index=rm.features); print("\nmean|SHAP| share:\n", (imp/imp.sum()).sort_values(ascending=False).round(3).to_string())
# is the model's AUC on the full corpus ~ in-domain 0.65? (train-set AUC leak check skip)
