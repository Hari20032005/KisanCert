"""Free-text refusal reason -> the ground the rule base can reason over.

A lender's adverse-action reason arrives as a code (``no_land_title``) or, far
more often in practice, as the words a loan officer typed ("patta not available",
"Adangal does not show applicant as cultivator"). The exact-string map in
``src.pipeline.REASON_CODE_MAP`` sees only the first kind. For the second it
returns the text unchanged, the rule base matches no violation rule, and the
farmer loses a protection the law gives them without anyone being told.

This module proposes a ground from the text. It does not decide lawfulness: the
Prolog rule base and the gate do that, and the classifier cannot create a
refusal, only widen what the existing rules can see.

What it will and will not say
-----------------------------
Three classes are learned: ``landholding``, ``credit_score`` and ``other``. Only
the first two are ever returned as a ground, because only those two are tested by
any violation rule (V2 and V3 in ``kcc_psl.pl``). Everything else -- the other
five grounds in ``KNOWN_GROUNDS``, procedural barriers such as a no-objection
certificate, and anything outside the vocabulary -- is ``other``, and for ``other``
the classifier *abstains*: the caller behaves exactly as it did before this module
existed.

Abstention is the safety property. A confident wrong answer is worse than silence:
it would put a protection analysis, on a certificate, against a ground the law
does not cover. A prediction is therefore returned only when its probability
reaches a floor chosen from held-out data (``train_reason_classifier.py``).

What the training data is, and is not
-------------------------------------
Every row in ``data/reasons/refusal_phrasings.csv`` carries a provenance tier.
At the time of writing almost all of it is ``author_written``. A handful of rows
come from named external sources and none is bank-authored text. A score on the
author-written rows measures self-consistency, not accuracy on real bank text,
and the evaluation reports the tiers separately for that reason. Read
``eval/reason_classifier_summary.json`` before relying on any number here.

Scope: Latin-script text. Text in Devanagari, Tamil or Kannada script shares no
character n-grams with the training data and abstains.
"""
from __future__ import annotations

import csv
import hashlib
import os
import re
import unicodedata
from dataclasses import dataclass, field
from typing import Optional

MODEL_DIR = "models"
MODEL_PATH = os.path.join(MODEL_DIR, "reason_classifier.joblib")
DATASET_PATH = os.path.join("data", "reasons", "refusal_phrasings.csv")

LABELS = ("landholding", "credit_score", "other")
#: The only grounds the classifier will ever propose. Both are in KNOWN_GROUNDS
#: and both are consumed by a violation rule.
ACTIONABLE = ("landholding", "credit_score")

#: Longer text is truncated before classification. A reason field is a phrase, not
#: a letter, and an unbounded input is not something to feed a model.
MAX_CHARS = 300

#: Safety lower bound on the floor. With three classes a probability above 0.5 is
#: a majority, so a floor under it could not mean "confident". The data-derived
#: floor is never allowed below this.
MIN_FLOOR = 0.50


class ReasonClassifierError(RuntimeError):
    """The classifier artifact exists but cannot be used."""


def normalise(text: str) -> str:
    """Lower-case, unify Unicode, turn codes into words, collapse whitespace.

    ``no_land_title`` and ``no land title`` must look alike to the model, and a
    bank-specific snake_case code is exactly the thing this is for. Slashes are
    kept because ``7/12`` is a land record, not punctuation.
    """
    t = unicodedata.normalize("NFKC", str(text)).lower()
    t = re.sub(r"[_\-]+", " ", t)
    t = re.sub(r"\s+", " ", t).strip()
    return t[:MAX_CHARS]


@dataclass(frozen=True)
class Classification:
    #: The proposed ground, or None when the classifier abstained.
    ground: Optional[str]
    #: Probability of the most likely class, whether or not it was acted on.
    confidence: float
    #: Most likely class, including ``other``.
    top_label: str
    #: Why there is no ground: "", "below_floor", "other", "no_known_vocabulary",
    #: "too_short".
    abstain_reason: str
    probabilities: dict = field(default_factory=dict)

    @property
    def abstained(self) -> bool:
        return self.ground is None


def _abstain(reason: str, label: str = "other", conf: float = 0.0,
             probs: Optional[dict] = None) -> Classification:
    return Classification(None, conf, label, reason, probs or {})


def decide(probs: dict, floor: float) -> Classification:
    """The one decision rule: act on the top class only if it is actionable and
    its probability reaches the floor; otherwise abstain."""
    top = max(probs, key=probs.get)
    conf = probs[top]
    if top not in ACTIONABLE:
        return _abstain("other", top, conf, probs)
    if conf < floor:
        return _abstain("below_floor", top, conf, probs)
    return Classification(top, conf, top, "", probs)


def build_pipeline(C: float = 10.0):
    """TF-IDF over character n-grams, then logistic regression. Nothing heavier."""
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.linear_model import LogisticRegression
    from sklearn.pipeline import Pipeline
    return Pipeline([
        ("tfidf", TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 5),
                                  sublinear_tf=True, lowercase=False, min_df=1)),
        ("lr", LogisticRegression(C=C, class_weight="balanced", max_iter=5000)),
    ])


class ReasonClassifier:
    """A fitted pipeline plus the confidence floor it is allowed to act at."""

    def __init__(self, pipeline, floor: float, meta: Optional[dict] = None):
        if not MIN_FLOOR <= floor < 1.0:
            raise ValueError(f"floor must be in [{MIN_FLOOR}, 1.0); got {floor}")
        self.pipeline = pipeline
        self.floor = float(floor)
        self.meta = dict(meta or {})
        # sklearn hands back numpy strings. They are `str` subclasses, so they
        # serialise, but `repr` shows `np.str_('landholding')` and that is what
        # reached a certificate note before this was a plain str.
        self._classes = [str(c) for c in pipeline.named_steps["lr"].classes_]

    # -- inference ---------------------------------------------------------
    def score(self, text: str) -> tuple[Optional[dict], str]:
        """Class probabilities for `text`, or (None, why) when there is nothing to
        score. Kept apart from the decision so an evaluation can apply the same
        decision rule to out-of-fold probabilities."""
        t = normalise(text)
        if len(t) < 3:
            return None, "too_short"
        X = self.pipeline.named_steps["tfidf"].transform([t])
        if X.nnz == 0:
            # Not one character n-gram was ever seen in training. The linear
            # layer would return its intercept, which is a prior, not evidence.
            return None, "no_known_vocabulary"
        proba = self.pipeline.named_steps["lr"].predict_proba(X)[0]
        return {c: round(float(p), 4) for c, p in zip(self._classes, proba)}, ""

    def classify(self, text: str) -> Classification:
        probs, why = self.score(text)
        if probs is None:
            return _abstain(why)
        return decide(probs, self.floor)

    # -- persistence -------------------------------------------------------
    def save(self, path: str = MODEL_PATH) -> str:
        import joblib
        os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
        joblib.dump({"pipeline": self.pipeline, "floor": self.floor,
                     "meta": self.meta}, path)
        return path

    @classmethod
    def load(cls, path: str = MODEL_PATH) -> Optional["ReasonClassifier"]:
        """Load the trained classifier, or None when none has been trained.

        A missing artifact is not an error: the classifier is opt-in and the
        system behaves exactly as it did without it. An artifact that exists but
        cannot be read *is* an error -- silently running without a protection the
        operator believes is on is the failure this project keeps finding.
        """
        if not os.path.exists(path):
            return None
        try:
            import joblib
            blob = joblib.load(path)
            return cls(blob["pipeline"], blob["floor"], blob.get("meta"))
        except Exception as exc:  # noqa: BLE001 - re-raised with context
            raise ReasonClassifierError(
                f"{path} exists but could not be loaded ({exc!r}). Re-train it "
                f"with: python3 -m src.model.train_reason_classifier") from exc


# ---------------------------------------------------------------------------
# Dataset
# ---------------------------------------------------------------------------
#: Ordered strongest-evidence first. The two `source_institutional` /
#: `source_reported` tiers were added when real text was harvested: every row in
#: them was fetched with curl and machine-checked to appear verbatim in the saved
#: page (`fetch_status = fetched_and_substring_verified`). The older
#: `source_verbatim` / `source_paraphrase` tiers are weaker -- for those the
#: original page was never opened, and the file says so.
PROVENANCE_TIERS = ("source_institutional", "source_reported",
                    "source_verbatim", "source_paraphrase", "user_brief",
                    "author_written")


def load_dataset(path: str = DATASET_PATH) -> list[dict]:
    with open(path, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    for r in rows:
        if r["label"] not in LABELS:
            raise ValueError(f"{r['id']}: label {r['label']!r} not in {LABELS}")
        if r["provenance"] not in PROVENANCE_TIERS:
            raise ValueError(f"{r['id']}: provenance {r['provenance']!r} unknown")
        if not r["group"]:
            raise ValueError(f"{r['id']}: every row needs a group")
    return rows


def dataset_sha256(path: str = DATASET_PATH) -> str:
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def fit(rows: list[dict], C: float = 10.0):
    pipe = build_pipeline(C)
    pipe.fit([normalise(r["text"]) for r in rows], [r["label"] for r in rows])
    return pipe
