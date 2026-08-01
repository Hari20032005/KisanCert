"""KisanCert — neural credit-risk model (Layer 1).

Trains an XGBoost classifier to predict default risk from *legitimate* risk features
only (it never sees PSL status or the ground-truth clause columns). SHAP is used to
extract the top driver of each decision — this is how we later detect the unlawful
pattern "denial driven by credit_score for a PSL-entitled farmer".

The neural model is deliberately secondary: it simulates the bank's risk engine. The
novelty of KisanCert lives in the symbolic + certificate layers, not here.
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
    clf = xgb.XGBClassifier(
        n_estimators=250, max_depth=4, learning_rate=0.08,
        subsample=0.9, colsample_bytree=0.9, eval_metric="logloss",
        random_state=42,
    )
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
    res = train()
    print(f"Trained XGBoost risk model:")
    print(f"  AUC      : {res.auc:.4f}")
    print(f"  Accuracy : {res.accuracy:.4f}")
    print(f"  n_train  : {res.n_train}   n_test: {res.n_test}")
    print(f"  saved    : {MODEL_PATH}")

    # smoke test: an entitled thin-file farmer the bank would deny on credit_score
    rm = RiskModel()
    demo = {"occupation": "farmer", "kcc_registered": 1, "landholding_acres": 2.0,
            "crop": "paddy", "state": "Karnataka", "annual_income": 180000,
            "existing_emi": 1500, "loan_amount": 150000, "credit_score": 610, "prior_default": 0}
    print("  demo predict:", rm.predict(demo))
