# -*- coding: utf-8 -*-
"""Build KisanCert_Walkthrough.ipynb -- the project explained cell by cell."""
import nbformat as nbf
import os

PROJ = "/Users/hariharansundaramoorthy/Documents/my projects/kisancert"
OUT  = os.path.join(PROJ, "KisanCert_Walkthrough.ipynb")
nb = nbf.v4.new_notebook()
C = []
def md(t):  C.append(nbf.v4.new_markdown_cell(t.strip("\n")))
def code(t): C.append(nbf.v4.new_code_cell(t.strip("\n")))

# ===================== 0 · TITLE ==========================================
md(r"""
# KisanCert — the whole project, cell by cell

**A neuro-symbolic entitlement-compliance auditor for Indian agricultural credit**
SWE3004 Software Design and Development Project · Hariharan S · 22MIS0340

---

This notebook walks the system from the data at the bottom to a signed certificate at
the top. Run it top to bottom; every cell uses the project's real code, not a
simplified copy of it.

| Section | What it covers |
|---|---|
| 1 | Setup, and checking the environment is sane |
| 2 | The problem — real Government survey data |
| 3 | **Dataset processing** — PDF to table, with the checks that catch a bad parse |
| 4 | Where every number in the corpus comes from, and whether it calibrates |
| 5 | **L2** the symbolic rule base, and how Prolog works |
| 6 | The dated registry — the same facts under two different laws |
| 7 | **L1** the risk model, and why it is deliberately ordinary |
| 8 | **L1** the free-text classifier, and its negative result |
| 9 | **L3** the gate, and proving it one-directional |
| 10 | **L4/L5** the certificate, the hash chain, and tampering |
| 11 | How the system was evaluated |
| 12 | What it still gets wrong |
| 13 | A playground — change the inputs yourself |

**Kernel:** select **KisanCert (Python 3.10)**. If it is missing, run this once in a
terminal from the project folder:

```bash
python3 -m ipykernel install --user --name kisancert --display-name "KisanCert (Python 3.10)"
```
""")

# ===================== 1 · SETUP ==========================================
md(r"""
## 1 · Setup

Two things have to be true before anything else works: the project must be importable,
and SWI-Prolog must be installed, because the rule base genuinely runs in Prolog rather
than being simulated in Python.
""")
code(r"""
import os, sys, json, subprocess, warnings
warnings.filterwarnings("ignore")

# Run from the project root wherever the notebook was opened from.
PROJ = os.path.abspath(os.getcwd())
while not os.path.exists(os.path.join(PROJ, "src", "rules", "kcc_psl.pl")):
    parent = os.path.dirname(PROJ)
    if parent == PROJ:
        raise RuntimeError("Run this notebook from inside the kisancert project folder.")
    PROJ = parent
os.chdir(PROJ); sys.path.insert(0, PROJ)
print("project root :", PROJ)
print("python       :", sys.version.split()[0])

swipl = subprocess.run(["swipl", "--version"], capture_output=True, text=True)
print("swi-prolog   :", swipl.stdout.strip() or "NOT FOUND -- install it before continuing")
""")

md(r"""
### What the project is made of

Worth seeing the proportions. The Prolog file is small; that is the point — the law is
compact when written as rules, and the surrounding Python is mostly plumbing and tests.
""")
code(r"""
import glob
rows = []
for label, pattern in [("Prolog rule base", "src/rules/*.pl"),
                       ("Python (src)",     "src/**/*.py"),
                       ("Evaluation",       "eval/*.py"),
                       ("Tests",            "tests/*.py")]:
    n = sum(sum(1 for _ in open(f, encoding="utf-8"))
            for f in glob.glob(pattern, recursive=True))
    rows.append((label, n))
width = max(len(r[0]) for r in rows)
for label, n in rows:
    print(f"  {label:<{width}}  {n:6,} lines  {'#' * (n // 150)}")
n_instr = sum(1 for l in open("src/rules/kcc_psl.pl", encoding="utf-8")
              if l.startswith("instrument('"))
print(f"\n  instruments encoded: {n_instr}")
""")
# ===================== 2 · THE PROBLEM ====================================
md(r"""
---
## 2 · The problem

Indian banking law **already** protects the smallest farmers. The RBI's Kisan Credit Card
Master Circular says, at paragraph 4, that the scheme covers *owner cultivators, tenant
farmers, oral lessees, share croppers* and members of SHGs and JLGs.

So a farmer who works land he does not own is explicitly eligible. **Not owning land is
not a lawful reason to refuse him.**

Now look at what actually happens. This is the National Sample Survey 77th round — a
Government of India survey of 58,035 rural households. These are not illustrative numbers:
they are parsed from the published PDF, whose SHA-256 is recorded in the
repository so anyone can confirm they have the same document I did.
""")
code(r"""
from src.data import real_sources as rs

print(rs.summary())
""")

md(r"""
Read the first row against the second-to-last.

A cultivator with **under one-hundredth of a hectare** — landless in all but name — draws
28% of his credit from institutions and 56% from moneylenders. A farmer with four to ten
hectares draws over 80% from institutions.

That gap runs in exactly the **opposite** direction to the RBI's own rule that banks must
lend a defined share of their credit to small and marginal farmers.
""")
code(r"""
import matplotlib.pyplot as plt

inst_by  = rs.institutional_share_by_size_class()
money_by = rs.moneylender_share_by_size_class()
classes  = [c for c in inst_by if c != "allsizes"]
inst     = [inst_by[c]  * 100 for c in classes]
money    = [money_by[c] * 100 for c in classes]

fig, ax = plt.subplots(figsize=(9.5, 4.2))
x = range(len(classes))
ax.bar([i - 0.2 for i in x], inst,  0.4, label="institutional (banks, co-ops)", color="#2d6a4f")
ax.bar([i + 0.2 for i in x], money, 0.4, label="moneylenders",                  color="#b0702c")
ax.set_xticks(list(x)); ax.set_xticklabels(classes, rotation=30, ha="right")
ax.set_ylabel("share of credit  (%)")
ax.set_title("Where farm credit comes from, by landholding — NSS 77th round (n = 58,035)")
ax.legend(frameon=False); ax.spines[["top", "right"]].set_visible(False)
ax.grid(axis="y", alpha=.25)
plt.tight_layout(); plt.show()

print(f"  smallest holding : {inst[0]:.1f}% from banks, {money[0]:.1f}% from moneylenders")
print(f"  largest spread   : {max(inst) - min(inst):.1f} percentage points")
""")

md(r"""
**The gap is not in the rule. The gap is that nobody checks whether an individual refusal
obeyed the rule.**

Supervision works on totals — a bank missed a target, a penalty is issued. A total never
tells *one farmer* whether the reason he was given was lawful. That is the hole this
project fills.
""")

# ===================== 3 · THE DATA =======================================
md(r"""
---
## 3 · Dataset processing — from a government PDF to a usable table

This is the part a reviewer will press hardest on, because it is the part that is
usually hand-waved. The chain has four stages and every one of them is in the
repository:

```
  government PDF  ->  extract_real.py  ->  data/real/*.csv  ->  real_sources.py  ->  corpus
   (69 MB, 2 docs)     parse + assert        9 tables           typed loaders      5,000 rows
```

Nothing is transcribed by hand. Delete the CSVs, re-run the extractor, and they are
rebuilt from the PDFs.

### Stage 1 — the sources, named and addressable
""")
code(r"""
from src.data.fetch_real import SOURCES, RAW_DIR, sha256
import os

for src_ in SOURCES:
    print(f"  {src_['name']}")
    print(f"     {src_['title'][:94]}")
    print(f"     {src_['publisher']}")
    print(f"     {src_['url']}")
    print()
print(f"  downloaded into {RAW_DIR}/ by:  python3 -m src.data.fetch_real")
print("  (gitignored -- 69 MB of PDF does not belong in a repository)")
""")

md(r"""
### Stage 2 — is this the same document the project was built from?

The SHA-256 of each PDF is written down in `data/real/SOURCES.md`. That is a weaker
guarantee than enforcing it in code — `fetch_real.py` will not refuse a file that differs
— but it is enough for a reader to confirm they are looking at the same bytes.

Let us actually check, rather than assert it.
""")
code(r"""
import re
doc = open("data/real/SOURCES.md", encoding="utf-8").read()
recorded = re.findall(r"sha256 ([0-9a-f]{64})", doc)
print(f"  {len(recorded)} checksums recorded in SOURCES.md\n")

for src_, want in zip(SOURCES, recorded):
    path = os.path.join(RAW_DIR, src_["name"])
    if not os.path.exists(path):
        print(f"  {src_['name']:<42} not downloaded on this machine")
        continue
    got = sha256(path)
    print(f"  {src_['name']}")
    print(f"     recorded {want[:48]}...")
    print(f"     on disk  {got[:48]}...")
    print(f"     {os.path.getsize(path):>12,} bytes   {'MATCH' if got == want else 'DIFFERS'}\n")
""")

md(r"""
### Stage 3 — parsing, and the assertions that stop a silent drift

Parsing a table out of a PDF is brittle: a layout change moves a column and the extractor
keeps running, quietly producing wrong numbers. So each extractor **asserts against a
figure printed in the report itself**. If the parse drifts, the build fails loudly rather
than producing a plausible-looking table.

These are the real assertions, read out of the extractor:
""")
code(r"""
import re
ex = open("src/data/extract_real.py", encoding="utf-8").read()
for line in ex.splitlines():
    t = line.strip()
    if t.startswith("assert ") and ("==" in t or "<" in t):
        print("  " + t[:112])
""")

md(r"""
Read a couple of them. `rows[-1][1] == 74121` is the all-India mean outstanding loan;
`holdings["All Sizes"] == 146454` is the total number of operational holdings in thousands
— 146.45 million. Those are numbers printed in the published reports. If the parser ever
returned something else, extraction would stop.

### Stage 4 — the nine extracted tables
""")
code(r"""
import glob, csv as _csv
print(f"{'file':<44}{'rows':>6}  columns")
print("-" * 96)
for f in sorted(glob.glob("data/real/*.csv")):
    with open(f, encoding="utf-8") as fh:
        rdr = list(_csv.reader(fh))
    head, body = rdr[0], rdr[1:]
    print(f"  {os.path.basename(f):<42}{len(body):>6}  {', '.join(head[:5])[:46]}")
""")
code(r"""
# Every CSV opens with a comment naming the exact statement it came from.
path = "data/real/nss77_loan_source_by_size_class.csv"
with open(path, encoding="utf-8") as fh:
    raw = [r for r in _csv.reader(fh)]
provenance = raw[0][0]
head, body = raw[1], raw[2:]
print("  provenance line:")
print(f"    {provenance}\n")

cols = ["size_class_ha", "institutional_pct", "non_institutional_pct",
        "agricultural_moneylender", "avg_outstanding_loan_rs"]
idx = [head.index(c) for c in cols]
print("  " + "".join(f"{c.replace('_',' ')[:19]:<21}" for c in cols))
print("  " + "-" * (21 * len(cols)))
for r in body:
    print("  " + "".join(f"{r[i]:<21}" for i in idx))
""")

md(r"""
Those two columns are the 28% and the 80.5% from section 2 — parsed, not typed.

### Stage 5 — loaders, then the corpus

`real_sources.py` turns those CSVs into typed Python, and `augment.py` samples a corpus
from them. Only now does anything get *generated*, and only the lender's decision layer
is modelled; every characteristic of the farmer traces back up this chain to a government
table.

---
## 4 · Where every number comes from

This is the first question a reviewer asks, so be precise. The answer has **two halves**,
and giving only one of them would be false.

**The population is real.** Size class, indebtedness, institutional access, income, state
weights and farmer categories are all sampled from published NSS 77 marginals, then
cross-checked against the Agriculture Census — a completely separate source.

**The bank's decision layer is modelled**, because no public dataset anywhere records an
individual Indian farm-credit refusal together with the reason given for it. That layer
has exactly **one** free parameter, and it is *fitted by bisection* to reproduce a
measured quantity rather than chosen by hand.
""")
code(r"""
from src.data.augment import generate, calibration_report, smf_share

rows = generate(5000, seed=42)           # the evaluation corpus, reproducibly seeded
print(f"generated {len(rows):,} applications\n")

ex = rows[0]
for k, v in list(vars(ex).items())[:12]:
    print(f"  {k:<22} {v}")
""")

md(r"""
### Does the generated corpus actually match the real marginals?

This is the check that matters. If the corpus drifted from the survey it was built from,
every number computed on it afterwards would be decorative.

`access` is the share of credit coming from institutions — the one quantity the model's
single free parameter is fitted to. `share` is how much of the population each size class
holds.
""")
code(r"""
rep = calibration_report(rows)

# A proportion estimated from a handful of rows is noise, so the headline
# figure is taken over classes with enough rows to estimate one -- exactly the
# n >= 50 rule the project's own Part E uses. Thin classes are marked, not
# hidden, and the all-classes figure is printed underneath.
MIN_N = 50
print(f"{'size class':<14}{'n':>6}{'access pub':>12}{'corpus':>9}{'diff':>8}"
      f"{'share pub':>11}{'corpus':>9}{'diff':>8}")
print("-" * 79)
worst_a = worst_s = worst_any = 0.0
thin = []
for r in rep:
    da = abs(r["access_corpus"] - r["access_published"]) * 100
    ds = abs(r["share_corpus"]  - r["share_published"])  * 100
    worst_any = max(worst_any, da)
    if r["n"] >= MIN_N:
        worst_a, worst_s = max(worst_a, da), max(worst_s, ds)
    else:
        thin.append(f"{r['size_class']} (n={r['n']})")
    mark = "" if r["n"] >= MIN_N else "  *"
    print(f"{r['size_class']:<14}{r['n']:>6}{r['access_published']*100:>11.1f}%"
          f"{r['access_corpus']*100:>8.1f}%{da:>7.2f}"
          f"{r['share_published']*100:>10.1f}%{r['share_corpus']*100:>8.1f}%{ds:>7.2f}{mark}")
print("-" * 79)
if thin:
    print(f"  * too few rows to estimate a proportion: {', '.join(thin)}")
print(f"  largest access deviation (n >= {MIN_N}) : {worst_a:.2f} points")
print(f"  largest share deviation  (n >= {MIN_N}) : {worst_s:.2f} points")
print(f"  largest access deviation, all classes : {worst_any:.2f} points")
"""
)

md(r"""
Two classes carry only a few dozen rows out of five thousand, because that is how rare
they are in the real population — a proportion estimated from twenty-two rows is noise,
not a measurement. They are marked `*` and excluded from the headline figure, and the
all-classes number is printed underneath so nothing is hidden.

This is the same `n >= 50` rule the project's own evaluation uses, so the notebook and
`python3 -m eval.evaluate` report the same thing. If they disagreed, one of them would
be wrong.
""")

md(r"""
### The independent cross-check

Institutional access was *fitted*, so agreeing with it only shows the fitting worked. The
small-and-marginal share was **not** fitted to anything — it falls out of the size-class
sampling — and the Agriculture Census is a different survey entirely, covering 146.45
million holdings rather than 58,035 households.

So this comparison is the one that could genuinely have failed.
""")
code(r"""
corpus_smf  = smf_share(rows) * 100
census_smf  = rs.agcensus_small_marginal_share() * 100
print(f"  small & marginal share, generated corpus : {corpus_smf:.2f}%")
print(f"  small & marginal share, Agriculture Census: {census_smf:.2f}%   (independent)")
print(f"  difference                                : {abs(corpus_smf - census_smf):.2f} points")
""")
# ===================== 4 · L2 THE RULE BASE ===============================
md(r"""
---
## 5 · L2 — the symbolic engine

This is the heart of the project, so it is worth understanding how it works rather than
just that it does.

### Prolog in sixty seconds

Prolog is a **logic** language. You state facts and rules and then ask questions; you
never write loops. A **fact** is simply true:

```prolog
eligible_category(tenant_farmer).
```

A **rule** uses `:-` for *if*, and a comma for *and*:

```prolog
kcc_eligible(F) :-
    occupation(F, farmer),
    farmer_category(F, C),
    eligible_category(C).
```

Read aloud: *"F is KCC-eligible if F's occupation is farmer, and F's category is C, and C
is an eligible category."* Prolog then searches for values making that true. You do not
tell it how to search.

**Why this suits law:** a statute is already a list of conditions. Paragraph 4 lists
categories; the code lists the same categories, in the same order. A reader can hold the
circular beside the code and check them line by line. That property is called
**isomorphism**, and it is the project's central methodological commitment.
""")
code(r"""
# The eligibility rule, straight out of the rule base -- not retyped for the notebook.
src = open("src/rules/kcc_psl.pl", encoding="utf-8").read()
start = src.index("% ELIGIBILITY")
print(src[start - 75: src.index("kcc_eligible(F) :-") + 120])
""")

md(r"""
### The instrument registry

Here is what makes this different from an ordinary rule engine. Every RBI circular is a
**fact carrying its own validity window**, so the engine can be asked what the law was on
a particular day rather than only what it is now.
""")
code(r"""
i = src.index("instrument('COLL-19'")
print(src[i: src.index("instrument('PSL-16'")].rstrip())
print("...\n")
j = src.index("collateral_free_ceiling(Date, 200000)")
print(src[j: src.index("\n\n", j)])
""")

md(r"""
Two things to notice.

`@=<` compares **as text**. That is correct for ISO dates, because `'2024-06-01'` sorts
before `'2025-01-01'` as a string. *Remember this* — section 12 shows the bug it caused.

The `!` is a **cut**: "stop searching, this is the answer." Without it Prolog would keep
looking and could return an older ceiling as a second solution.
""")
code(r"""
from src.rules.engine import EntitlementEngine

engine = EntitlementEngine()          # loads SWI-Prolog and consults the rule base
print("rule base loaded\n")

for date in ["2018-01-01", "2024-06-01", "2026-09-01"]:
    live = [x["tag"] for x in engine.instruments_in_force(date) if x["in_force"]]
    fams = engine.governing_clauses(date)
    print(f"  on {date}:  {len(live):2} instruments in force")
    print(f"      {', '.join(live)}")
    print(f"      governing clause families: {', '.join(sorted(fams))}\n")
""")

md(r"""
Look at **2018-01-01**. Only four instruments were in force, and `kcc_eligibility` is not
among the governing families — the registry's KCC instrument is the Master Circular of July
2018. (An earlier Master Circular, RBI/2017-18/4 of 3 July 2017, carried the same paragraph 4;
it is not encoded, so the registry begins where its first verified KCC instrument does.)

The system says so, rather than quietly applying a rule it cannot date. That is the
behaviour section 6 turns into a demonstration.
""")

# ===================== 5 · THE SAME FACTS, TWO DATES ======================
md(r"""
---
## 6 · The same facts, under two different laws

Now the payoff. One farmer, one application, one recorded reason — judged on four
different dates.
""")
code(r"""
from src.pipeline import KisanCert
kc = KisanCert()

TENANT = dict(occupation="farmer", farmer_category="tenant_farmer",
              activity="crop_production", kcc_registered=1, crop="paddy",
              landholding_acres=0, state="Bihar", annual_income=200000,
              existing_emi=1000, loan_amount=120000, credit_score=700,
              prior_default=0, collateral_demanded=0, rate_charged=7.0,
              repaid_on_time=1)

print("A tenant farmer in Bihar, no land in his own name, refused for 'no_land_title'.\n")
print(f"{'decision date':<16}{'OUTCOME':<20}{'settled by':<24}protected")
print("-" * 72)
for d in ["2018-01-01", "2018-09-01", "2024-06-01", "2026-09-01"]:
    r = kc.audit(TENANT, bank_decision="deny",
                 deny_reason_code="no_land_title", decision_date=d)
    print(f"{d:<16}{r.final_decision.upper():<20}{r.controlling_clause:<24}{r.unlawful_denial}")
""")

md(r"""
**Same facts, different outcome — because the registry's content differs.**

In January 2018 the registry holds no KCC eligibility rule, so no breach is found and the
refusal stands in the registry's terms; the engine binds to the priority-sector direction
that *is* in the registry for that date rather than borrowing a rule it cannot date. From
September 2018 the Master Circular is in the registry, paragraph 4 covers him, and the
refusal is stopped. This shows the dated registry at work; it is not a claim that the law
changed in 2018 (the 2017 circular had the same paragraph 4). A genuine change in the law
is the collateral-free ceiling, which rose from Rs 1,60,000 to Rs 2,00,000 on 1 January 2025.

A decision is judged against the registry's law for **the day it was taken**, not today's
law. Very few compliance systems do this; most encode only the current rule.
""")
# ===================== 6 · L1 THE RISK MODEL ==============================
md(r"""
---
## 7 · L1 — the risk model, and why it is deliberately ordinary

The "neuro" half. An XGBoost classifier over twelve features, with SHAP attribution.

The important point, and the one to make before a reviewer asks: **this model is the
thing being audited, not the contribution.** It stands in for the credit engine a bank
already runs. Nothing is claimed for it, and it is never permitted to decide a question
of law.
""")
code(r"""
import json
meta = json.load(open("models/risk_meta.json"))
print("  the twelve features the bank's model is allowed to use:\n")
for f in meta["features"]:
    print(f"    {f}")
""")

md(r"""
### Training it on real credit data, live

The model that scores farmers is trained on my own corpus, so measuring it there is
circular: it would only show the model learned my generator. The escape is to fit the
**same configuration** on data where the outcome was genuinely observed.

**UCI Statlog (German Credit)** — 1,000 real credit applications, each with the
repayment outcome actually recorded. Published by Hofmann, DOI 10.24432/C5NC77.
""")
code(r"""
from src.model.train import load_german_credit, XGB_PARAMS

X, y = load_german_credit()
print(f"  {X.shape[0]:,} applications, {X.shape[1]} attributes")
print(f"  label: published coding is 1 = good, 2 = bad; recoded here so that 1 = bad credit (default)")
print(f"  class balance: {y.mean():.1%} bad, {1 - y.mean():.1%} good\n")
print("  the first few attributes:")
for c in list(X.columns)[:8]:
    print(f"    {c}")
print(f"    ... and {X.shape[1] - 8} more\n")
print("  model configuration (identical to the one used on the farmer corpus):")
for k, v in XGB_PARAMS.items():
    print(f"    {k:<20} {v}")
""")

code(r"""
# Fit it here, in front of you -- this takes well under a second.
import time
from sklearn.model_selection import train_test_split
from sklearn.metrics import roc_auc_score, accuracy_score, roc_curve
import xgboost as xgb

Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.25, random_state=42, stratify=y)
t0 = time.time()
gc_clf = xgb.XGBClassifier(**XGB_PARAMS)
gc_clf.fit(Xtr, ytr)
proba = gc_clf.predict_proba(Xte)[:, 1]

auc = roc_auc_score(yte, proba)
acc = accuracy_score(yte, (proba >= 0.5).astype(int))
print(f"  trained on {len(Xtr)} applications, tested on {len(Xte)}, in {time.time()-t0:.2f}s\n")
print(f"    AUC       {auc:.4f}")
print(f"    accuracy  {acc:.4f}")
print("\n  These are real repayment outcomes. Nothing about the farmer corpus entered this.")
""")

md(r"""
An AUC of 0.82 means: take one applicant who defaulted and one who did not, and the model
gives the defaulter the higher risk score **82% of the time**. For credit scoring that is
a respectable, ordinary result — which is exactly the claim being made.
""")
code(r"""
import matplotlib.pyplot as plt
import numpy as np

fpr, tpr, _ = roc_curve(yte, proba)
imp = sorted(zip(X.columns, gc_clf.feature_importances_), key=lambda t: -t[1])[:10]

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.5, 4.2))

ax1.plot(fpr, tpr, color="#2d6a4f", lw=2, label=f"AUC = {auc:.4f}")
ax1.plot([0, 1], [0, 1], "--", color="#b0b8b2", lw=1, label="random (AUC 0.50)")
ax1.set_xlabel("false positive rate"); ax1.set_ylabel("true positive rate")
ax1.set_title("ROC \u2014 UCI German Credit, held-out quarter")
ax1.legend(frameon=False, loc="lower right")
ax1.spines[["top", "right"]].set_visible(False)

names = [n for n, _ in imp][::-1]
vals  = [v for _, v in imp][::-1]
ax2.barh(range(len(names)), vals, color="#2d6a4f")
ax2.set_yticks(range(len(names))); ax2.set_yticklabels(names, fontsize=8.5)
ax2.set_xlabel("importance"); ax2.set_title("What the model leans on")
ax2.spines[["top", "right"]].set_visible(False)

plt.tight_layout(); plt.show()
""")

md(r"""
### The comparison that matters

Now the same model configuration measured **in-domain** — on the farmer corpus, against
a label this project generated. The model below is the one actually deployed; it is loaded
from disk and nothing is retrained.
""")
code(r"""
import pandas as pd
from src.model.train import feature_frame, TARGET, RiskModel

df   = pd.read_csv("data/synth/kcc_applications.csv")
Xc   = feature_frame(df, meta["cat_maps"])[meta["features"]]
yc   = df[TARGET]
_, Xcte, _, ycte = train_test_split(Xc, yc, test_size=0.25, random_state=42, stratify=yc)
pc   = RiskModel().clf.predict_proba(Xcte)[:, 1]
auc_in = roc_auc_score(ycte, pc)

print(f"  {'measured against':<34}{'AUC':>8}   what it tells you")
print("  " + "-" * 86)
print(f"  {'UCI German Credit (real outcomes)':<34}{auc:>8.4f}   the configuration is a sound credit model")
print(f"  {'the farmer corpus (modelled label)':<34}{auc_in:>8.4f}   only that it learned my own generator")
""")

md(r"""
**Say both numbers.** The weaker one is reported deliberately: an in-domain score measured
against a label you generated yourself is close to meaningless, and quietly dropping it
would be the dishonest move.

One more thing worth being clear about: **the model just fitted on German Credit is thrown
away.** It is never saved and never used to judge a farmer — the two populations and
feature sets have nothing in common. What is kept is the number. It validates the
*method*, not the data.
""")
code(r"""
pred = kc.model.predict(TENANT)
print("  what the deployed risk model says about our tenant farmer:")
for k, v in pred.items():
    if k != "shap":
        print(f"    {k:<14} {v}")
print("\n  Note `top_driver`. Where a lender records no reason at all, the system falls")
print("  back to this -- and marks the certificate `ground_inferred: true`, because an")
print("  attribution is a guess about a model, not a reason a bank gave.")
""")

# ===================== 7 · THE CLASSIFIER =================================
md(r"""
---
## 8 · L1 — reading the bank's own words

A real bank does not write `no_land_title` into a box. It writes a sentence.

The exact-string map holds sixteen codes. Anything else used to fall straight through:
no rule tested it, and **the farmer silently lost the protection the system exists to
give**. A second model closes that: TF-IDF character n-grams and logistic regression,
reading a ground out of free text.

It sits **after** the exact-code lookup, so a recorded code always wins.
""")
code(r"""
from src.pipeline import resolve_ground, REASON_CODE_MAP
from src.model.reason_classifier import ReasonClassifier

clf = ReasonClassifier.load()
print(f"  classifier loaded, confidence floor = {clf.floor}\n")

for text in ["no_land_title",
             "Applicant could not furnish land ownership documents",
             "CIBIL below cut-off",
             "patta not available",
             "NOC not provided from cooperative society"]:
    ground, source, inferred = resolve_ground(text, None, clf)
    probs, _ = clf.score(text)
    top = max(probs, key=probs.get) if probs else "-"
    p = probs[top] if probs else float("nan")
    print(f"  {text[:52]:<54}")
    print(f"      -> ground {str(ground)[:22]:<24} via {source}")
    print(f"         model ranked {top} at {p:.3f}\n")
""")

md(r"""
### The honest half

Look at **`patta not available`**. *Patta* is the Tamil Nadu land record — exactly the
vocabulary this is supposed to catch. The model ranks it `landholding` **correctly**, at
0.987. The floor is 0.99. So it abstains.

That floor is not arbitrary. 35 real refusal phrasings were harvested from State Level
Bankers' Committee agendas and RBI reports, each machine-checked to appear verbatim in the
page it was fetched from. Adding them forced the floor up from 0.93 to 0.99, because
nothing lower stayed safe on every held-out view.
""")
code(r"""
s = json.load(open("eval/reason_classifier_summary.json"))
v = s["strata"]["fetched_verified"]
acc, cov = v["argmax_accuracy"], v["actionable_covered"]
print(f"  on {v['n']} rows of real, fetched, verbatim-checked text:")
print(f"    correct ground ranked first : {acc[0]}/{acc[1]} = {acc[2]:.1%}   95% CI {acc[3]}")
print(f"    unsafe decisions            : {v['unsafe_decisions']}")
print(f"    acted on at the floor       : {cov[0]} of {cov[1]}")
print(f"\n  floor: {s['confidence_floor']['coverage_at_floor']['floor']}")
print("\n  " + "\n  ".join(s["claims"]["not_supported"][-1].split(". ")))
""")

md(r"""
**It is safe and nearly silent.** The floor was not lowered to make the coverage look
better — a floor that is clean on every held-out view is the rule the project set itself.

This is the only part of the project that produced a negative result, and saying so
plainly is more convincing than any accuracy figure would have been.
""")

# ===================== 8 · THE GATE =======================================
md(r"""
---
## 9 · L3 — the gate

The most important twenty lines in the project. Everything else is machinery; this is the
safety property.
""")
code(r"""
import inspect
from src.gate.gating import apply_gate
print(inspect.getsource(apply_gate))
""")

md(r"""
One branch can change the outcome, and only when the bank **denied**. Everything else
stands as the lender decided it.

**There is no code path from approve to deny.** Not a threshold, not a setting — a
design invariant of the control flow that you can read in ten seconds.

Why it matters: a compliance auditor that could turn an approval into a refusal would be
**unsafe at any accuracy**. Let us not take that on faith.
""")
code(r"""
from src.rules.engine import EntitlementEngine
import itertools

# Exhaustive over the gate's whole input space.
outcomes = []
for bank, unlawful in itertools.product(["approve", "deny"], [True, False]):
    g = apply_gate(bank, "mandatory_review", unlawful, "KCC-MC/4")
    outcomes.append((bank, unlawful, g.final_decision, g.gated))

print(f"{'bank said':<12}{'unlawful?':<12}{'final':<20}gated")
print("-" * 52)
worsened = 0
for bank, unlawful, final, gated in outcomes:
    if bank == "approve" and final != "approve":
        worsened += 1
    print(f"{bank:<12}{str(unlawful):<12}{final:<20}{gated}")
print("-" * 52)
print(f"  approvals turned into refusals: {worsened}   <- must be 0")
""")

md(r"""
That is the whole input space of the gate, exhaustively. But the gate is only safe if the
*pipeline around it* is too, so the evaluation also measures it over the full corpus:
**approvals never turned into refusals, 665 of 665; unlawful refusals stopped, 56 of 56.**
""")
# ===================== 9 · THE CERTIFICATE ================================
md(r"""
---
## 10 · L4 and L5 — the certificate

Two mechanisms, often confused. Know the difference.

**A hash chain** — each record's fingerprint includes the previous record's. Edit record
2 and record 3's `prev_hash` stops matching. You cannot quietly rewrite history; you would
have to redo every record after it.

**An Ed25519 signature** — proves the record came from the holder of the private key.
Checking it needs only the **32-byte public key**.

Together: *this record has not changed since issue, and it came from this issuer.*

What it does **not** prove: that the facts the bank entered were true. The certificate
says so on its face.
""")
code(r"""
import tempfile, os
from src.cert.certificate import CertificateAuthority

# A scratch ledger, so the notebook never touches the project's own.
tmp = tempfile.mkdtemp(prefix="kc_nb_")
ca  = CertificateAuthority(db_path=os.path.join(tmp, "ledger.db"),
                           key_dir=os.path.join(tmp, "keys"))
print("issuing into a scratch ledger:", tmp)

result = kc.audit(TENANT, app_id="NB-001", bank_decision="deny",
                  deny_reason_code="no_land_title", decision_date="2026-09-01")
cert = ca.issue(result.__dict__)
PUBKEY = ca.public_key_hex()          # the 32-byte public key, as hex
print(f"\n  certificate #{cert['seq']}")
for k in ("app_id", "issued_at", "prev_hash", "hash", "signature"):
    print(f"    {k:<12} {str(cert[k])[:60]}")
""")

md(r"""
### Now try to tamper with it
""")
code(r"""
import copy
from src.cert.verify import verify_certificate

good = verify_certificate(cert, PUBKEY)
print("  untouched certificate")
print(f"      integrity : {good['integrity']}")
print(f"      ok        : {good['ok']}")

forged = copy.deepcopy(cert)
forged["payload"]["final_decision"] = "deny"      # make the refusal look lawful
bad = verify_certificate(forged, PUBKEY)
print("\n  one word changed: 'mandatory_review' -> 'deny'")
print(f"      integrity : {bad['integrity']}")
print(f"      ok        : {bad['ok']}")
for r in bad["reasons"]:
    print(f"      reason    : {r}")

print("\n  Verifying needed the certificate and this, and nothing else:")
print(f"      public key: {PUBKEY}  ({len(bytes.fromhex(PUBKEY))} bytes)")
""")

# ===================== 10 · EVALUATION ====================================
md(r"""
---
## 11 · How it was evaluated

Six tracks. The one thing to understand is which of them is **weak**, because a reviewer
who spots that before you admit it will discount everything else.
""")
code(r"""
TRACKS = [
 ("A", "Independent golden cases", "22 cases written by hand from instrument text",
       "22 / 22", "STRONGEST -- can genuinely fail"),
 ("B", "Corpus consistency", "Prolog engine vs an independent Python mirror, n=1000",
       "100% on nine measures", "consistency check, NOT validation"),
 ("C", "Certificate integrity", "100 mutations across six payload fields",
       "100 / 100 detected", "by construction"),
 ("D", "Temporal correctness", "governing clause at every registry boundary",
       "53/53 and 13/13", "strong"),
 ("E", "Corpus calibration", "corpus marginals vs NSS 77 and AgCensus",
       "max deviation 0.94 pts", "external check"),
 ("F", "Reproducibility", "re-run after the registry gains later law",
       "5 / 5 byte-identical", "strong"),
]
print(f"{'':3}{'track':<26}{'result':<24}weight as evidence")
print("-" * 92)
for t, name, what, res, weight in TRACKS:
    print(f"{t:<3}{name:<26}{res:<24}{weight}")
    print(f"{'':3}{what}")
""")

md(r"""
### Why track B's 100% is not what it looks like

Track B compares the Prolog engine against a Python mirror. Both implement **the same
reading of the same circulars**. Two implementations agreeing tells you they agree — it
does not tell you the reading is right.

It is still worth running: it caught a real defect. But **track A** — 22 cases where a
human wrote the expected outcome from the circular text *before* running the engine — is
where the engine can actually be shown wrong.

Say this yourself, before being asked. It is the most credible thing in the whole defence.
""")
code(r"""
# The golden cases are data, so they can be inspected rather than taken on trust.
from eval.golden_cases import GOLDEN_CASES, GOLDEN_DATE
print(f"  {len(GOLDEN_CASES)} golden cases, all judged as at {GOLDEN_DATE}\n")
g = GOLDEN_CASES[0]
for k, v in list(g.items())[:9]:
    print(f"    {k:<22} {str(v)[:70]}")
""")

# ===================== 11 · WHAT IT GETS WRONG ============================
md(r"""
---
## 12 · What it still gets wrong

Four limits. State them before you are asked — an undeclared limitation that a reviewer
finds costs you every other claim.

### 1. Defect 16 — the bug that defeated the system's own purpose

Dates compare as text, which is correct for ISO format. But `01/09/2026` — the ordinary
Indian way of writing a date — sorted **before every instrument in the registry**. No law
in force, no protection, and a tenant farmer refused for having no land title was left
refused. No error was raised. It silently produced the wrong answer on the exact case the
system exists to catch.
""")
code(r"""
from src.rules.engine import InvalidDecisionDate

for d in ["2026-09-01", "01/09/2026", "2026-02-30", "garbage"]:
    try:
        r = kc.audit(TENANT, bank_decision="deny",
                     deny_reason_code="no_land_title", decision_date=d)
        print(f"  {d:<14} -> {r.final_decision}")
    except InvalidDecisionDate as e:
        print(f"  {d:<14} -> REFUSED: {str(e)[:62]}")
""")

md(r"""
It now **refuses** rather than guessing, and 26 tests cover the behaviour. Four of the
nineteen defects found shared that shape: *a silent fallback where there should have been
a refusal.*

### 2. A lender can defeat the gate

The auditor checks the ground the bank **states**, not the ground it **acted on**. A bank
determined to refuse unlawfully can write a permitted reason code instead. There is a
partial mitigation — the certificate reports when the recorded ground is contradicted by
the applicant's own file — but it is a mitigation and is described as one.

### 3. The classifier is safe but nearly silent

Covered in section 8. Acts on one real case in seventeen.

### 4. One ground is accepted but never tested
""")
code(r"""
from src.pipeline import KNOWN_GROUNDS, REASON_CODE_MAP
unreached = sorted(set(KNOWN_GROUNDS) - set(REASON_CODE_MAP.values()))
print("  grounds no reason code reaches:", unreached, "\n")

OWNER = dict(TENANT, farmer_category="owner_cultivator", landholding_acres=1.5)
r = kc.audit(OWNER, bank_decision="deny",
             deny_reason_code="kcc_registered", decision_date="2026-09-01")
print(f"  a PSL-entitled farmer refused purely for not holding a KCC:")
print(f"    psl_entitled    {r.psl_entitled}")
print(f"    unlawful_denial {r.unlawful_denial}")
print(f"    outcome         {r.final_decision}   <- he is left refused")
""")

md(r"""
No rule was written for this, because no circular in hand settles whether it is lawful.
Inventing one is precisely the error that defects 18 and 19 were about. It is recorded as
a third known gap and pinned by a test instead.

**TRL 4** — validated in the laboratory. The step to TRL 5 needs real bank decision
records, which is a data-access problem rather than a programming one.
""")

# ===================== 12 · PLAYGROUND ====================================
md(r"""
---
## 13 · Playground

Change anything below and re-run. This is the cell to leave open if someone asks
*"what if the farmer were…?"*
""")
code(r"""
application = dict(
    occupation        = "farmer",
    farmer_category   = "tenant_farmer",   # owner_cultivator | tenant_farmer | oral_lessee | share_cropper
    activity          = "crop_production",
    kcc_registered    = 1,
    crop              = "paddy",
    landholding_acres = 0,
    state             = "Bihar",
    annual_income     = 200000,
    existing_emi      = 1000,
    loan_amount       = 120000,
    credit_score      = 700,
    prior_default     = 0,
    collateral_demanded = 1,               # 1 = the bank took security
    rate_charged      = 9.5,               # the concessional rate is 7.0
    repaid_on_time    = 1,
)
BANK_DECISION = "deny"                      # "approve" | "deny"
REASON        = "no_land_title"             # a code, free text, or "" for none
ON_DATE       = "2026-09-01"

r = kc.audit(application, app_id="PLAYGROUND", bank_decision=BANK_DECISION,
             deny_reason_code=REASON or None, decision_date=ON_DATE)

print(f"  the bank decided      : {r.bank_decision}")
print(f"  THE LAWFUL OUTCOME    : {r.final_decision.upper()}")
print(f"  settled by            : {r.controlling_clause}")
print(f"  citation              : {r.citation[:72]}")
print(f"  law applied as at     : {r.law_as_at}")
print(f"  ground / how we know  : {r.ground} / {r.ground_source}")
print(f"  entitled to PSL       : {r.psl_entitled}")
print(f"  collateral-free       : {r.collateral_free}")
print(f"  effective rate        : {r.effective_rate}%")
if r.violations:
    print("\n  breaches found:")
    for v in r.violations:
        print(f"    {v['clause']:<28} {v['description'][:66]}")
else:
    print("\n  no breaches found")
""")

md(r"""
### Things worth trying

| Change | What you should see |
|---|---|
| `ON_DATE = "2018-01-01"` | the refusal **stands** — the registry holds no KCC rule before July 2018 |
| `BANK_DECISION = "approve"` | the approval survives, breaches still listed |
| `REASON = "Applicant could not furnish land ownership documents"` | `classified_from_text` |
| `REASON = "patta not available"` | abstains — correct reading, below the floor |
| `collateral_demanded = 0, rate_charged = 7.0` | the two extra breaches disappear |
| `farmer_category = "owner_cultivator", landholding_acres = 5` | no longer small/marginal |
| `ON_DATE = "01/09/2026"` | **raises** rather than guessing |

---

## In one paragraph

Indian banking law already protects the smallest farmers; nobody checks whether individual
refusals obey it. KisanCert audits one decision against the RBI instruments **in force on
the day it was taken**, binds the result to a citable provision, guarantees it can only
ever help the applicant, and issues a certificate that a third party can verify without
the bank's model, data or cooperation.
""")

nb["cells"] = C
nb.metadata.kernelspec = {"name": "kisancert",
                          "display_name": "KisanCert (Python 3.10)",
                          "language": "python"}
nbf.write(nb, OUT)
print(f"wrote {OUT}  ({len(C)} cells: "
      f"{sum(1 for c in C if c.cell_type=='code')} code, "
      f"{sum(1 for c in C if c.cell_type=='markdown')} markdown)")
