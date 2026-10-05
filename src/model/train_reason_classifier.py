"""Train and evaluate the refusal-reason classifier.

    python3 -m src.model.train_reason_classifier

Writes
  models/reason_classifier.joblib        the fitted classifier   (gitignored)
  models/reason_classifier_eval.json     every out-of-fold row   (gitignored)
  eval/reason_classifier_summary.json    compact, committed summary

How the held-out numbers are produced, and why
----------------------------------------------
The data are tiny and mostly written by the person who built the classifier, so a
random train/test split would measure little beyond memorisation of a phrase
template. Two things are done instead.

1. **Leave-one-group-out.** Every row belongs to a group: a regional record
   (patta, chitta, adangal, RTC/pahani, 7/12, khatauni/jamabandi, record of
   rights), a kind of procedural barrier (NOC, no-dues, guarantor, ...), or a
   real-world event. Each group is held out in turn, and the model that scores it
   has never seen that group. "How does it do on pahani if it was never shown
   pahani" is therefore a measured number, not an assumption.

2. **Strata are never blended.** Rows from external sources, rows from the task
   brief, and rows written by the author are scored and reported separately. The
   author-written score is self-consistency. The external rows are the only
   evidence about real text, there are twelve of them, and the summary says what
   twelve rows can and cannot support.

The confidence floor is chosen from the out-of-fold probabilities: the lowest
value at which no row is decided *unsafely* -- a row whose true class is `other`
decided as an actionable ground, or one actionable class decided as the other.
"""
from __future__ import annotations

import os

# These models are a few hundred short strings. Multi-threaded BLAS is about six
# times *slower* on matrices this small (thread oversubscription), and this script
# fits several hundred of them. Must be set before numpy is imported; setdefault
# so a caller can still override.
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

import json
import platform
import sys
from collections import Counter, defaultdict
from math import sqrt

import numpy as np

from src.model.reason_classifier import (
    ACTIONABLE, DATASET_PATH, LABELS, MIN_FLOOR, MODEL_PATH, ReasonClassifier,
    build_pipeline, dataset_sha256, decide, fit, load_dataset, normalise)

SUMMARY_PATH = os.path.join("eval", "reason_classifier_summary.json")
EVAL_PATH = os.path.join("models", "reason_classifier_eval.json")
C_GRID = (0.3, 1.0, 3.0, 10.0, 30.0, 100.0)
FLOOR_GRID = [round(0.50 + 0.01 * i, 2) for i in range(50)]          # 0.50 .. 0.99
EXTERNAL = ("source_institutional", "source_reported",
            "source_verbatim", "source_paraphrase")

#: The subset whose text was fetched and machine-verified as a substring of
#: the saved page. This is the only stratum that measures the classifier on
#: text nobody in this project wrote.
VERIFIED_STATUS = "fetched_and_substring_verified"


def wilson(k: int, n: int, z: float = 1.96):
    if n == 0:
        return None
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return [round(c - h, 3), round(c + h, 3)]


# ---------------------------------------------------------------------------
# Leave-one-group-out
# ---------------------------------------------------------------------------
def logo_scores(rows: list[dict], C: float, held_out_sets=None):
    """Out-of-fold class probabilities for every row.

    held_out_sets: list of group-name lists. Default is one group at a time.
    Rows whose text has no known n-gram in the fold's model get probs=None.
    """
    groups = sorted({r["group"] for r in rows})
    sets = held_out_sets or [[g] for g in groups]
    out = [None] * len(rows)
    why = [""] * len(rows)
    for held in sets:
        held = set(held)
        tr = [r for r in rows if r["group"] not in held]
        idx = [i for i, r in enumerate(rows) if r["group"] in held]
        if not idx:
            continue
        clf = ReasonClassifier(fit(tr, C), floor=MIN_FLOOR)
        for i in idx:
            out[i], why[i] = clf.score(rows[i]["text"])
    return out, why


def logloss(rows, scores) -> float:
    eps = 1e-9
    tot = 0.0
    for r, p in zip(rows, scores):
        tot += -np.log(max((p or {}).get(r["label"], 1 / len(LABELS)), eps))
    return tot / len(rows)


def unsafe(true: str, pred: str | None) -> bool:
    """A decision that could put a wrong protection analysis on a certificate."""
    if pred is None:
        return False
    return pred != true


def decisions(rows, scores, floor):
    return [decide(p, floor).ground if p else None for p in scores]


def choose_floor(views):
    """views: {name: (rows, scores)}. The floor must be clean on every view.

    Unsafe decisions only ever fall as the floor rises, so the answer is the
    lowest floor at which every held-out view has none. Leave-one-group-out is the
    harsh view (the term was never seen); the seen-vocabulary repeats are the
    optimistic one. A floor that is clean on the first but not the second is not
    a floor, which is the mistake a single view invites.
    """
    loo_rows, loo_scores = views["leave_one_group_out"]
    curve = []
    for f in FLOOR_GRID:
        by_view = {name: sum(unsafe(r["label"], d)
                             for r, d in zip(rows, decisions(rows, scores, f)))
                   for name, (rows, scores) in views.items()}
        dec = decisions(loo_rows, loo_scores, f)
        act = [(r, d) for r, d in zip(loo_rows, dec) if r["label"] in ACTIONABLE]
        seen = [v for k, v in by_view.items() if k != "leave_one_group_out"]
        curve.append({"floor": f,
                      "unsafe_leave_one_group_out": by_view["leave_one_group_out"],
                      "unsafe_seen_vocabulary_by_repeat": seen,
                      "unsafe_total": sum(by_view.values()),
                      "actionable_covered_leave_one_group_out":
                          sum(1 for r, d in act if d == r["label"]),
                      "actionable_total": len(act)})
    chosen = next((c["floor"] for c in curve if c["unsafe_total"] == 0), None)
    return chosen, curve


# ---------------------------------------------------------------------------
# Reporting
# ---------------------------------------------------------------------------
def confusion(rows, scores, floor, collapse_other=False):
    """true x decision. Decision columns: landholding, credit_score, abstain."""
    cols = list(ACTIONABLE) + ["abstain"]
    m = {t: {c: 0 for c in cols} for t in LABELS}
    for r, p in zip(rows, scores):
        d = decide(p, floor).ground if p else None
        m[r["label"]][d if d else "abstain"] += 1
    return m


def argmax_confusion(rows, scores):
    m = {t: {c: 0 for c in LABELS + ("no_vocab",)} for t in LABELS}
    for r, p in zip(rows, scores):
        pred = max(p, key=p.get) if p else "no_vocab"
        m[r["label"]][pred] += 1
    return m


def stratum_report(rows, scores, floor):
    n = len(rows)
    if n == 0:
        return {"n": 0}
    am = argmax_confusion(rows, scores)
    correct = sum(am[l][l] for l in LABELS)
    dec = decisions(rows, scores, floor)
    unsafe_n = sum(unsafe(r["label"], d) for r, d in zip(rows, dec))
    act = [(r, d) for r, d in zip(rows, dec) if r["label"] in ACTIONABLE]
    covered = sum(1 for r, d in act if d == r["label"])
    oth = [(r, d) for r, d in zip(rows, dec) if r["label"] == "other"]
    abst = sum(1 for r, d in oth if d is None)
    return {
        "n": n, "by_label": dict(Counter(r["label"] for r in rows)),
        "argmax_accuracy": [correct, n, round(correct / n, 3), wilson(correct, n)],
        "argmax_confusion": am,
        "decision_confusion_at_floor": confusion(rows, scores, floor),
        "unsafe_decisions": unsafe_n,
        "actionable_covered": [covered, len(act), wilson(covered, len(act))] if act else None,
        "other_abstained": [abst, len(oth), wilson(abst, len(oth))] if oth else None,
    }


def per_group(rows, scores, floor):
    by = defaultdict(list)
    for r, p in zip(rows, scores):
        by[r["group"]].append((r, p))
    out = {}
    for g, items in sorted(by.items()):
        label = items[0][0]["label"]
        arg = sum(1 for r, p in items if p and max(p, key=p.get) == label)
        dec_ok = sum(1 for r, p in items
                     if (decide(p, floor).ground if p else None) == (label if label in ACTIONABLE else None))
        out[g] = {"label": label, "n": len(items), "argmax_correct": arg,
                  "decided_correctly_at_floor": dec_ok,
                  "provenance": sorted({r["provenance"] for r, _ in items})}
    return out


def row_table(rows, scores, floor):
    t = []
    for r, p in zip(rows, scores):
        d = decide(p, floor) if p else None
        t.append({"id": r["id"], "text": r["text"], "true": r["label"],
                  "probs": p, "decision": (d.ground if d else None) or "abstain",
                  "correct": ((d.ground if d else None) == (r["label"] if r["label"] in ACTIONABLE else None))})
    return t



def seen_vocab_scores(rows, C, repeats=5, folds=5, seed=0):
    """Repeated stratified k-fold: every group stays in training, only the phrase is
    new. This is the deployment case for a term the model has been shown, and it is
    the optimistic one -- rows in a group are variants of one author's template."""
    from sklearn.model_selection import StratifiedKFold
    y = [r["label"] for r in rows]
    sets = []
    for k in range(repeats):
        sc = [None] * len(rows)
        skf = StratifiedKFold(n_splits=folds, shuffle=True, random_state=seed + k)
        for tr_i, te_i in skf.split(rows, y):
            clf = ReasonClassifier(fit([rows[i] for i in tr_i], C), floor=MIN_FLOOR)
            for i in te_i:
                sc[i] = clf.score(rows[i]["text"])[0]
        sets.append(sc)
    return sets


def seen_vocab_report(rows, score_sets, floor, folds=5):
    per_repeat = []
    for sc in score_sets:
        auth = [(r, s_) for r, s_ in zip(rows, sc) if r["provenance"] == "author_written"]
        rep = stratum_report([r for r, _ in auth], [s_ for _, s_ in auth], floor)
        per_repeat.append({"argmax_accuracy": rep["argmax_accuracy"][2],
                           "unsafe_decisions": rep["unsafe_decisions"],
                           "actionable_covered": rep["actionable_covered"][:2],
                           "other_abstained": rep["other_abstained"][:2]})
    cov = [p["actionable_covered"][0] / p["actionable_covered"][1] for p in per_repeat]
    return {"design": f"{len(score_sets)} x stratified {folds}-fold; author-written rows "
                      "scored; optimistic (rows in a group share an author's template)",
            "floor_used": floor,
            "mean_argmax_accuracy": round(float(np.mean([p["argmax_accuracy"] for p in per_repeat])), 3),
            "mean_actionable_coverage": round(float(np.mean(cov)), 3),
            "unsafe_decisions_per_repeat": [p["unsafe_decisions"] for p in per_repeat],
            "per_repeat": per_repeat}


def _claims(strata: dict, floor: float) -> dict:
    """What the committed numbers do and do not support.

    Computed, not written by hand: an earlier version of this block was a
    hard-coded sentence saying the dataset held no institutional text, and it
    silently became false the moment such text was added.
    """
    ver = strata.get("fetched_verified") or {}
    n = ver.get("n", 0)
    supported = [
        "The pipeline runs end to end and abstains on text it has not seen.",
        "On author-written rows, with whole regional-record and procedural "
        "groups held out, the figures in strata.author_written describe "
        "self-consistency of the author's own labelling.",
    ]
    not_supported = [
        "Accuracy on a bank's own rejection letter. No row is text a bank wrote "
        "to an applicant. The institutional rows are bankers'-committee minutes, "
        "rejection-reason tables and regulator findings -- the nearest public "
        "substitute, in a different register.",
        "Any claim about Indic-script text, which shares no n-grams with the "
        "training data and abstains.",
        "Any claim about the five grounds with no rule behind them; they are "
        "folded into `other` and abstain by design.",
    ]
    if n:
        acc = ver["argmax_accuracy"]
        cov = ver["actionable_covered"] or [0, 0, None]
        supported.append(
            f"On {n} rows fetched from named institutional and press sources and "
            f"machine-checked to appear verbatim in the saved page, the correct "
            f"ground ranked first {acc[0]}/{acc[1]} times ({acc[2]:.1%}, 95% CI "
            f"{acc[3]}), with {ver['unsafe_decisions']} unsafe decisions at the "
            f"floor. See strata.fetched_verified.")
        not_supported.append(
            f"That the classifier is *useful* on real text. At the floor of "
            f"{floor} it acted on {cov[0]} of {cov[1]} actionable real phrasings "
            f"-- it is safe but nearly silent. Ranking the ground correctly and "
            f"being confident enough to say so are different things, and only the "
            f"first is demonstrated.")
    else:
        not_supported.insert(0, "Anything about real text: no row in the dataset "
                                "was fetched and verified.")
    return {"supported": supported, "not_supported": not_supported}


def main() -> None:
    rows_all = load_dataset()
    train_rows = [r for r in rows_all if r["split_role"] == "train_eval"]
    test_only = [r for r in rows_all if r["split_role"] == "test_only"]
    census = Counter((r["provenance"], r["label"]) for r in rows_all)

    # -- choose C by out-of-fold log-loss ----------------------------------
    sweep = {}
    for C in C_GRID:
        sc, _ = logo_scores(train_rows, C)
        sweep[C] = round(logloss(train_rows, sc), 4)
    C = min(sweep, key=sweep.get)
    scores, _why = logo_scores(train_rows, C)

    # -- choose the floor ---------------------------------------------------
    seen_sets = seen_vocab_scores(train_rows, C)
    views = {"leave_one_group_out": (train_rows, scores)}
    for k, sc in enumerate(seen_sets):
        views[f"seen_vocabulary_repeat_{k}"] = (train_rows, sc)
    chosen, curve = choose_floor(views)
    if chosen is None:
        sys.exit("No floor in [0.50, 0.99] gives zero unsafe decisions on every "
                 "held-out view. The classifier is not safe to enable with this "
                 "data; add rows rather than lowering the bar.")
    floor = chosen

    # -- strata -------------------------------------------------------------
    pick = lambda pred: ([r for r in train_rows if pred(r)],
                         [s for r, s in zip(train_rows, scores) if pred(r)])
    strata = {}
    for name, pred in (("author_written", lambda r: r["provenance"] == "author_written"),
                       ("external_all", lambda r: r["provenance"] in EXTERNAL),
                       ("fetched_verified", lambda r: r["fetch_status"] == VERIFIED_STATUS),
                       ("source_institutional", lambda r: r["provenance"] == "source_institutional"),
                       ("source_reported", lambda r: r["provenance"] == "source_reported"),
                       ("source_verbatim", lambda r: r["provenance"] == "source_verbatim"),
                       ("source_paraphrase", lambda r: r["provenance"] == "source_paraphrase"),
                       ("all_train_eval_rows", lambda r: True)):
        rr, ss = pick(pred)
        strata[name] = stratum_report(rr, ss, floor)

    # -- final model, then the rows it has never seen -----------------------
    pipe = fit(train_rows, C)
    final = ReasonClassifier(pipe, floor, meta={
        "dataset_sha256": dataset_sha256(), "C": C, "floor": floor,
        "n_train": len(train_rows),
        "n_by_provenance": dict(Counter(r["provenance"] for r in train_rows)),
        "n_external": sum(1 for r in train_rows if r["provenance"] in EXTERNAL),
        "sklearn": __import__("sklearn").__version__})
    final.save(MODEL_PATH)
    brief_scores = [final.score(r["text"])[0] for r in test_only]
    strata["user_brief_held_out"] = stratum_report(test_only, brief_scores, floor)

    # -- stress: whole topics never seen ------------------------------------
    regional = ["patta", "chitta", "adangal", "pahani_rtc", "seven_twelve",
                "khatauni_jamabandi", "record_of_rights"]
    stress = {}
    for name, held in (("noc_family_never_seen", ["noc_family", "noc_real"]),
                       ("all_regional_record_terms_never_seen", regional)):
        sc, _ = logo_scores(train_rows, C, held_out_sets=[held])
        rr = [(r, s) for r, s in zip(train_rows, sc) if r["group"] in held]
        stress[name] = stratum_report([r for r, _ in rr], [s for _, s in rr], floor)
        stress[name]["held_out_groups"] = held
        if name.startswith("noc"):
            clf = ReasonClassifier(fit([r for r in train_rows if r["group"] not in held], C), floor=MIN_FLOOR)
            probe = [r for r in test_only if r["group"] == "noc_real"]
            stress[name]["brief_noc_phrase"] = [
                {"text": r["text"], "decision": (decide(clf.score(r["text"])[0], floor).ground
                                                 if clf.score(r["text"])[0] else None) or "abstain"}
                for r in probe]

    seen_cv = seen_vocab_report(train_rows, seen_sets, floor)

    # -- the real rows, one by one ------------------------------------------
    ext_rows = [r for r in train_rows if r["provenance"] in EXTERNAL]
    ext_scores = [s for r, s in zip(train_rows, scores) if r["provenance"] in EXTERNAL]
    real_table = row_table(ext_rows, ext_scores, floor)

    hardest = sorted(
        [(max(p.get(a, 0) for a in ACTIONABLE), r) for r, p in zip(train_rows, scores)
         if p and r["label"] == "other"], key=lambda x: -x[0])[:8]

    n_other = sum(1 for r in train_rows if r["label"] == "other")
    support = Counter(r["label"] for r in train_rows if r["provenance"] in EXTERNAL)
    summary = {
        "what_this_is": "Held-out evaluation of the refusal-reason classifier. "
                        "Read `claims` before quoting any number.",
        "dataset": {"path": DATASET_PATH, "sha256": dataset_sha256(),
                    "rows": len(rows_all),
                    "by_provenance_and_label": {f"{p}/{l}": n for (p, l), n in sorted(census.items())},
                    "groups": len({r["group"] for r in rows_all})},
        "model": {"features": "TF-IDF, char_wb n-grams (2,5), sublinear tf",
                  "classifier": "logistic regression, class_weight=balanced",
                  "C_selected": C, "C_sweep_oof_logloss": sweep,
                  "labels": list(LABELS), "actionable": list(ACTIONABLE),
                  "environment": {"python": platform.python_version(),
                                  "sklearn": __import__("sklearn").__version__}},
        "evaluation_design": "leave-one-group-out over train_eval rows: each regional "
                             "record, procedural-barrier family and real-world event is "
                             "held out in turn. Strata reported separately, never blended.",
        "confidence_floor": {
            "value": floor,
            "rule": "lowest floor in 0.50..0.99 at which NO held-out row, in ANY view "
                    "(leave-one-group-out and five seen-vocabulary repeats), is decided "
                    "unsafely: a true `other` decided as an actionable ground, or one "
                    "actionable class decided as the other.",
            "coverage_at_floor": next(c for c in curve if c["floor"] == floor),
            "other_rows_in_calibration_per_view": n_other,
            "false_positive_rate_upper_95_bound_if_zero_observed": round(3 / n_other, 3),
            "selected_on": "all train_eval rows, dominated by author-written text; "
                           "only 2 of the other-class rows are external",
            "curve": [c for c in curve if c["floor"] in
                      (0.5, 0.6, 0.7, 0.75, 0.8, 0.85, 0.9, 0.92, 0.93, 0.94, 0.95, 0.99, floor)],
        },
        "strata": strata,
        "per_group_out_of_fold": per_group(train_rows, scores, floor),
        "stress_unseen_topics": stress,
        "seen_vocabulary_cv": seen_cv,
        "external_rows_one_by_one": real_table,
        "hardest_other_rows_out_of_fold": [
            {"max_actionable_prob": round(float(m), 3), "id": r["id"], "text": r["text"]}
            for m, r in hardest],
        "external_support": dict(support),
        "claims": _claims(strata, floor),
    }
    os.makedirs("eval", exist_ok=True)
    with open(SUMMARY_PATH, "w") as f:
        json.dump(summary, f, indent=2, sort_keys=True)
        f.write("\n")
    os.makedirs("models", exist_ok=True)
    with open(EVAL_PATH, "w") as f:
        json.dump({"floor": floor, "C": C,
                   "oof_rows": row_table(train_rows, scores, floor),
                   "user_brief_rows": row_table(test_only, brief_scores, floor)}, f, indent=1)

    # -- human-readable report ----------------------------------------------
    s = strata
    print("=" * 78)
    print("REASON CLASSIFIER -- held-out evaluation")
    print("=" * 78)
    print(f"dataset   : {len(rows_all)} rows, {summary['dataset']['groups']} groups  "
          f"(sha256 {dataset_sha256()[:12]}…)")
    for (p, l), n in sorted(census.items()):
        print(f"            {p:<18}{l:<14}{n}")
    print(f"C         : {C}   floor: {floor}")
    for name in ("author_written", "fetched_verified", "source_institutional",
                 "source_reported", "source_verbatim", "source_paraphrase",
                 "external_all", "user_brief_held_out"):
        d = s[name]
        if not d.get("n"):
            continue
        a = d["argmax_accuracy"]
        print(f"\n[{name}]  n={d['n']}  argmax accuracy {a[0]}/{a[1]} = {a[2]:.1%}  "
              f"95% CI {a[3]}")
        print(f"   unsafe decisions at floor: {d['unsafe_decisions']}   "
              f"actionable covered: {d['actionable_covered'][:2] if d['actionable_covered'] else '-'}   "
              f"`other` abstained: {d['other_abstained'][:2] if d['other_abstained'] else '-'}")
    print("\nconfusion (author_written, decision at floor)  rows=true  cols=decision")
    cm = s["author_written"]["decision_confusion_at_floor"]
    print(f"{'':<14}{'landholding':>12}{'credit_score':>14}{'abstain':>9}")
    for t in LABELS:
        print(f"{t:<14}{cm[t]['landholding']:>12}{cm[t]['credit_score']:>14}{cm[t]['abstain']:>9}")
    print("\nexternal rows, one by one (never in their own training fold):")
    for r in real_table:
        top = max(r["probs"], key=r["probs"].get) if r["probs"] else "-"
        print(f"   {r['id']:<4} true={r['true']:<13} decision={r['decision']:<13} "
              f"top={top:<12} {r['text'][:52]!r}")
    print("\nstress, whole topics never seen:")
    for k, v in stress.items():
        print(f"   {k}: argmax {v['argmax_accuracy'][0]}/{v['argmax_accuracy'][1]}, "
              f"unsafe {v['unsafe_decisions']}, "
              f"covered {v['actionable_covered'][:2] if v['actionable_covered'] else '-'}, "
              f"other abstained {v['other_abstained'][:2] if v['other_abstained'] else '-'}")
    print(f"\nfloor curve (unsafe: leave-one-group-out | seen-vocabulary repeats):")
    for c in curve:
        if c["floor"] in (0.5, 0.7, 0.8, 0.85, 0.9, floor, 0.95, 0.99):
            print(f"   {c['floor']:.2f}  {c['unsafe_leave_one_group_out']:>3} | "
                  f"{c['unsafe_seen_vocabulary_by_repeat']}   covered "
                  f"{c['actionable_covered_leave_one_group_out']}/{c['actionable_total']}")
    print(f"\nseen-vocabulary CV (phrase new, term already seen; optimistic): "
          f"argmax {seen_cv['mean_argmax_accuracy']:.1%}, actionable coverage at floor "
          f"{seen_cv['mean_actionable_coverage']:.1%}, unsafe per repeat "
          f"{seen_cv['unsafe_decisions_per_repeat']}")
    print(f"\nsaved {MODEL_PATH}\nwrote {SUMMARY_PATH}")


if __name__ == "__main__":
    main()
