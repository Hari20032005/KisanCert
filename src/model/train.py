"""KisanCert — neural credit-risk model (Layer 1).

Trains an XGBoost classifier to predict default risk from *legitimate* risk features
only (it never sees PSL status or the ground-truth clause columns). SHAP is used to
extract the top driver of each decision — this is how we later detect the unlawful
pattern "denial driven by credit_score for a PSL-entitled farmer".

The neural model is deliberately secondary: it stands in for the lender's own risk
engine, and nothing is claimed in it. The novelty of KisanCert lives in the symbolic
and certificate layers.

Two numbers, and only one of them is external evidence
------------------------------------------------------
``train()`` fits the in-domain model on the calibrated corpus. Its repayment label
is modelled, so its AUC measures self-consistency and is reported as such.

``benchmark_german_credit()`` fits the *same configuration* on the UCI Statlog
German Credit data — 1,000 real credit applications with observed good/bad
outcomes (Hofmann, UCI ML Repository, DOI 10.24432/C5NC77). That AUC is measured
against repayment outcomes this project did not generate, and it is the number to
quote when asked whether the risk layer works on real data.
"""
from __future__ import annotations

import json
import os
from dataclasses import dataclass

import numpy as np
import pandas as pd
import xgboost as xgb
from sklearn.metrics import roc_auc_score, accuracy_score
from sklearn.model_selection import train_test_split

MODEL_DIR = "models"
MODEL_PATH = os.path.join(MODEL_DIR, "risk_xgb.json")
META_PATH = os.path.join(MODEL_DIR, "risk_meta.json")
BENCHMARK_PATH = os.path.join(MODEL_DIR, "german_credit_benchmark.json")
GERMAN_CREDIT_PATH = os.path.join("data", "raw", "german.data")

#: XGBoost configuration, shared by the in-domain model and the benchmark so the
#: two numbers are comparable.
XGB_PARAMS = dict(n_estimators=250, max_depth=4, learning_rate=0.08,
                  subsample=0.9, colsample_bytree=0.9, eval_metric="logloss",
                  random_state=42)

# Features the bank's risk model is allowed to use (NO PSL / ground-truth leakage).
NUMERIC = ["landholding_acres", "annual_income", "existing_emi", "loan_amount",
           "credit_score", "prior_default", "kcc_registered"]
CATEGORICAL = ["occupation", "farmer_category", "activity", "crop", "state"]
TARGET = "repay_default_risk"
DECISION_THRESHOLD = 0.5


def _encode(df: pd.DataFrame, cat_maps: dict | None = None):
    """One-hot-free ordinal encoding of categoricals (kept simple + explainable)."""
    df = df.copy()
    if cat_maps is None:
        cat_maps = {c: {v: i for i, v in enumerate(sorted(df[c].astype(str).unique()))}
                    for c in CATEGORICAL}
    for c in CATEGORICAL:
        df[c] = df[c].astype(str).map(lambda v: cat_maps[c].get(v, -1))
    return df, cat_maps


def feature_frame(df: pd.DataFrame, cat_maps: dict) -> pd.DataFrame:
    df, _ = _encode(df, cat_maps)
    return df[NUMERIC + CATEGORICAL]


@dataclass
class TrainResult:
    auc: float
    accuracy: float
    n_train: int
    n_test: int


def train(csv_path: str = "data/synth/kcc_applications.csv") -> TrainResult:
    df = pd.read_csv(csv_path)
    df_enc, cat_maps = _encode(df)
    X = df_enc[NUMERIC + CATEGORICAL]
    y = df_enc[TARGET].astype(int)

    Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.25, random_state=42, stratify=y)
    clf = xgb.XGBClassifier(**XGB_PARAMS)
    clf.fit(Xtr, ytr)
    proba = clf.predict_proba(Xte)[:, 1]
    auc = roc_auc_score(yte, proba)
    acc = accuracy_score(yte, (proba >= DECISION_THRESHOLD).astype(int))

    os.makedirs(MODEL_DIR, exist_ok=True)
    clf.save_model(MODEL_PATH)
    with open(META_PATH, "w") as f:
        json.dump({"cat_maps": cat_maps, "numeric": NUMERIC, "categorical": CATEGORICAL,
                   "threshold": DECISION_THRESHOLD, "features": NUMERIC + CATEGORICAL}, f, indent=2)
    return TrainResult(auc=auc, accuracy=acc, n_train=len(Xtr), n_test=len(Xte))


# ---------------------------------------------------------------------------
# External benchmark on real repayment outcomes
# ---------------------------------------------------------------------------
#: The 20 attributes of the Statlog German Credit data, in file order. Seven are
#: numeric; the rest are the A-coded qualitative attributes described in
#: data/raw/german.doc.
_GERMAN_COLUMNS = [
    "checking_status", "duration_months", "credit_history", "purpose",
    "credit_amount", "savings_status", "employment_since", "installment_rate",
    "personal_status_sex", "other_debtors", "residence_since", "property",
    "age_years", "other_installment_plans", "housing", "existing_credits",
    "job", "dependents", "telephone", "foreign_worker",
]
_GERMAN_NUMERIC = {"duration_months", "credit_amount", "installment_rate",
                   "residence_since", "age_years", "existing_credits", "dependents"}


def load_german_credit(path: str = GERMAN_CREDIT_PATH) -> tuple[pd.DataFrame, pd.Series]:
    """UCI Statlog German Credit: 1,000 applications, real good/bad outcomes.

    The published label is 1 = good credit, 2 = bad credit. It is recoded so
    that 1 means the outcome the risk model predicts, which is default.
    """
    if not os.path.exists(path):
        raise FileNotFoundError(
            f"{path} is missing. Download the Statlog (German Credit Data) set "
            f"from the UCI Machine Learning Repository "
            f"(https://archive.ics.uci.edu/dataset/144) into data/raw/.")
    df = pd.read_csv(path, sep=r"\s+", header=None,
                     names=_GERMAN_COLUMNS + ["label"])
    y = (df.pop("label").astype(int) == 2).astype(int)      # 2 = bad credit
    for c in df.columns:
        if c not in _GERMAN_NUMERIC:
            df[c] = df[c].astype("category").cat.codes
    return df, y


#: What the benchmark JSON says about the label. The published coding is the reverse
#: of the one the risk model predicts, so the loader recodes it.
GERMAN_LABEL_NOTE = ("published coding is 1 = good credit, 2 = bad credit; "
                     "recoded here so that 1 = bad credit (default)")


def benchmark_german_credit(path: str = GERMAN_CREDIT_PATH) -> TrainResult:
    """Fit the same configuration on real repayment outcomes and report AUC.

    This is the external check on the risk layer. Nothing about the farmer
    corpus enters it; the data are 1,000 real credit files with the outcome
    actually observed.
    """
    X, y = load_german_credit(path)
    Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.25, random_state=42,
                                          stratify=y)
    clf = xgb.XGBClassifier(**XGB_PARAMS)
    clf.fit(Xtr, ytr)
    proba = clf.predict_proba(Xte)[:, 1]
    res = TrainResult(auc=roc_auc_score(yte, proba),
                      accuracy=accuracy_score(yte, (proba >= 0.5).astype(int)),
                      n_train=len(Xtr), n_test=len(Xte))
    os.makedirs(MODEL_DIR, exist_ok=True)
    with open(BENCHMARK_PATH, "w") as f:
        json.dump({
            "dataset": "UCI Statlog (German Credit Data)",
            "citation": "Hofmann, H. UCI Machine Learning Repository. "
                        "DOI 10.24432/C5NC77",
            "n_total": len(X), "n_train": res.n_train, "n_test": res.n_test,
            "label": GERMAN_LABEL_NOTE,
            "auc": round(res.auc, 4), "accuracy": round(res.accuracy, 4),
            "note": "Real repayment outcomes, not generated by this project.",
        }, f, indent=2)
    return res


class RiskModel:
    """Loads the trained model and exposes bank-style decision + SHAP top driver."""

    def __init__(self, model_path: str = MODEL_PATH, meta_path: str = META_PATH):
        with open(meta_path) as f:
            self.meta = json.load(f)
        self.features = self.meta["features"]
        self.cat_maps = self.meta["cat_maps"]
        self.threshold = self.meta["threshold"]
        self.clf = xgb.XGBClassifier()
        self.clf.load_model(model_path)
        self._explainer = None

    def _row_to_features(self, app: dict) -> pd.DataFrame:
        row = {}
        for c in CATEGORICAL:
            row[c] = self.cat_maps.get(c, {}).get(str(app.get(c)), -1)
        for c in NUMERIC:
            row[c] = app.get(c, 0)
        return pd.DataFrame([row])[self.features]

    def predict(self, app: dict) -> dict:
        """Return {p_default, decision, top_driver, driver_shap, shap}.

        decision: bank's risk decision ('approve'/'deny') BEFORE any compliance check.
        top_driver: the feature contributing most toward a 'deny' (highest positive SHAP).

        Uses XGBoost's *native* SHAP (booster pred_contribs) rather than the `shap`
        package, which avoids a base_score parsing incompatibility with xgboost 3.x.
        """
        X = self._row_to_features(app)
        p = float(self.clf.predict_proba(X)[:, 1][0])
        decision = "deny" if p >= self.threshold else "approve"

        booster = self.clf.get_booster()
        dm = xgb.DMatrix(X, feature_names=self.features)
        contribs = booster.predict(dm, pred_contribs=True)[0]  # len = n_features + 1 (bias last)
        contrib = contribs[:-1]
        idx = int(np.argmax(contrib))  # feature pushing default risk UP the most
        top_driver = self.features[idx]
        return {
            "p_default": round(p, 4),
            "decision": decision,
            "top_driver": top_driver,
            "driver_shap": round(float(contrib[idx]), 4),
            "shap": {f: round(float(v), 4) for f, v in zip(self.features, contrib)},
        }


if __name__ == "__main__":
    print("A. External benchmark — UCI Statlog German Credit (real outcomes)")
    try:
        b = benchmark_german_credit()
        print(f"  AUC      : {b.auc:.4f}     <- measured on real repayment outcomes")
        print(f"  Accuracy : {b.accuracy:.4f}")
        print(f"  n_train  : {b.n_train}   n_test: {b.n_test}")
        print(f"  saved    : {BENCHMARK_PATH}")
    except FileNotFoundError as e:
        print(f"  skipped: {e}")

    print("\nB. In-domain model — calibrated agricultural corpus")
    res = train()
    print(f"  AUC      : {res.auc:.4f}     <- modelled label; self-consistency only")
    print(f"  Accuracy : {res.accuracy:.4f}")
    print(f"  n_train  : {res.n_train}   n_test: {res.n_test}")
    print(f"  saved    : {MODEL_PATH}")

    # smoke test: an entitled thin-file farmer the bank would deny on credit_score
    rm = RiskModel()
    demo = {"occupation": "farmer", "kcc_registered": 1, "landholding_acres": 2.0,
            "crop": "paddy", "state": "Karnataka", "annual_income": 180000,
            "existing_emi": 1500, "loan_amount": 150000, "credit_score": 610, "prior_default": 0}
    print("  demo predict:", rm.predict(demo))
