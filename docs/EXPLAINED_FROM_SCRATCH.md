# KisanCert, explained from scratch

**A guide to the project for someone who has never seen it.**
Read this end to end and you will be able to explain the project, defend the design
choices, and answer the questions a reviewer will actually ask.

---

## 1. The one-sentence version

> When a bank refuses a farmer a loan, this system checks whether the **reason the bank
> gave** was a reason the law actually allows — using the law as it stood on the day the
> decision was made — stops the refusal if it wasn't, and hands the farmer a signed
> document naming the rule that was broken.

Everything below is detail on that sentence.

---

## 2. The problem, told as a story

Ramesh farms two acres in Bihar. The land is not in his name — he is a **tenant farmer**,
cultivating land he leases. He applies for a ₹1,20,000 crop loan under the Kisan Credit
Card scheme.

The bank refuses him. The reason recorded: **"no land title."**

Here is the thing. The RBI's Master Circular on the KCC scheme, at **paragraph 4**, says
in plain words that the scheme covers:

> *"Tenant farmers, oral lessees & share croppers"*

So the reason the bank gave is a reason the rules were specifically written to remove.
But nobody checks. Ramesh is told no, he doesn't know the circular exists, and he goes to
a moneylender instead.

### This is not hypothetical

The numbers say it is routine. The NSS 77th round — a Government of India survey of
**58,035 rural households** — asked where farmers' credit actually comes from:

| Land held | From banks & co-operatives | From moneylenders |
|---|---:|---:|
| **Under 0.01 hectare** (landless, like Ramesh) | **28%** | **56%** |
| 1 to 2 hectares | 71% | 20% |
| **4 to 10 hectares** | **80%** | **14%** |

Read the first and last rows. **The farmers the law protects most explicitly get the
least from the formal banking system.** That is a 52-point gap, and it runs in exactly
the opposite direction to the RBI's own rule that banks must lend 10% of their credit to
small and marginal farmers.

And it is current:

- **Maharashtra, 2024** — the state government ordered banks to stop using CIBIL scores
  for crop loans, and said it would **file police complaints** against banks that did.
- **Tamil Nadu, 2025** — cooperative societies demanded credit scores; farmers protested
  during the paddy season; the government clarified the rule within two weeks. Reporters
  found staff *still* demanding credit reports afterwards.
- **May 2025** — the RBI **fined Union Bank of India ₹63.6 lakh**, partly for taking
  collateral on small agricultural loans when the rules forbid it.

### So what exactly is broken?

Not the rules. The rules are clear and written down.

**What's missing is anything that checks whether a refusal obeyed them.** A bank's
computer produces a "no." Nobody asks the computer *"is that reason legal?"* And the
farmer receives no document he could take to anyone.

**That gap is the project.**

---

## 3. Why don't existing systems do this?

Four kinds of software live near this problem. None does it.

| What exists | What it produces | What it misses |
|---|---|---|
| Credit scoring for KCC | A default probability | Never asks if the refusal was lawful |
| SHAP / explainable AI | "Your credit score mattered most" | Names a *number*, not a *law*. Can't stop anything |
| Rules-as-code (e.g. tax/benefit engines) | Your entitlement, from facts you supply | Doesn't judge someone else's decision |
| Loan compliance checkers (US patent 7,752,124) | An internal report on the loan's *terms* | No model decision as input; nothing the farmer can carry |

The missing capability is specific: **take the reason a lender recorded, test it against
the provision in force on that date, stop the refusal before it's issued, and give the
farmer a verifiable record.**

---

## 4. The big idea: neuro-symbolic

The name of the project is *neuro-symbolic*. Two kinds of AI, doing different jobs.

**Neural (the statistical part).** A machine-learning model that predicts default risk
from data. This is what banks already use. In this project it is **the thing being
audited**, not the contribution. It is deliberately ordinary.

**Symbolic (the logic part).** The RBI rules, written as **executable logic** a computer
can reason with. Not "learned from data" — *written down from the circulars*, the way a
lawyer would read them. This part is precise, explainable, and always gives the same
answer for the same facts.

> **Analogy.** The neural part is like an experienced loan officer who has a gut feel for
> risk from years of files. The symbolic part is the rulebook on the desk. The project's
> claim is that the gut feel should not be allowed to override the rulebook — and that
> right now, nothing checks.

**This distinction matters and your guide will probe it.** Say plainly: *the neural layer
is the subject under audit, not the contribution.*

---

## 5. Architecture: six layers

Think of it as an assembly line. An application and a bank's decision go in one end; a
lawful outcome and a signed certificate come out the other.

```
  INPUT: the application + what the bank decided + why + the date

    │
    ▼
  L1  GROUND RESOLUTION      What reason did the bank give?
    │                        (prefer the bank's recorded code;
    │                         fall back to the model, and say so)
    ▼
  L2  SYMBOLIC ENGINE        Is that reason allowed, under the law
    │   + DATED REGISTRY     that was in force on that date?
    │
    ▼
  L3  THE GATE               If not allowed → stop the refusal,
    │                        send it to a human. One-directional.
    ▼
  L4  CERTIFICATE            Write it into a tamper-proof ledger,
    │                        signed.
    ▼
  L5  VERIFICATION           A holder of the issuer's public key can check it later.
    │
    ▼
  L6  INTERFACE              Caseworker console + farmer's page
```

### L1 — Ground resolution: *what reason did the bank give?*

The **ground** is the reason for the refusal. Where does it come from?

- **Best:** the bank's own recorded adverse-action code (e.g. `no_land_title`). This is
  what a real integration provides.
- **Fallback:** if there is no code, guess it from the risk model's biggest contributing
  factor — and **mark the result as "inferred"** so a reader knows to discount it.

Why does this matter? Because the project *measured* how bad the fallback is. Over 1,000
applications, the inferred ground matches the bank's own recorded reason only **74% of
the time** — wrong in one refusal in four. That is why the recorded code is primary.

### L2 — The symbolic engine: *is that reason allowed?*

This is the heart. The RBI rules are written in **Prolog**, a logic programming language.

A rule looks like this (simplified):

```prolog
eligible_category(tenant_farmer).      % from KCC Master Circular para 4(ii)
eligible_category(oral_lessee).
eligible_category(share_cropper).
```

and a violation rule:

```prolog
% It is a breach to refuse an entitled farmer with no land title,
% on the ground of landholding.
violation(F, Clause, 'Entitled farmer without land title denied on landholding') :-
    psl_entitled(F),
    farmer_category(F, C), landless_category(C),
    bank_decision(F, deny),
    deny_driver(F, landholding),
    \+ bad_repayment_capacity(F),
    app_clause(F, kcc_eligibility, Clause).
```

Read it aloud: *"it is a violation if the farmer is entitled, is in a landless category,
was refused, the reason was landholding, and there is no genuine repayment problem."*

**The dated instrument registry — the clever part.**

Laws change. The collateral-free limit was ₹1,00,000 from 2010, ₹1,60,000 from 2019,
₹2,00,000 from January 2025. So a decision must be judged against the law **on the day it
was made**, not today's law.

Every rule in the registry carries a validity window:

```prolog
instrument('COLL-19', 'RBI/2018-19/118 ...', '2019-02-07', '2019-02-07',
           '2025-01-01', binding, verified).
instrument('COLL-24', 'RBI/2024-2025/96 ...', '2024-12-06', '2025-01-01',
           open, binding, verified).
```

> **Analogy.** Like knowing which edition of a textbook was prescribed in which year. You
> don't mark a 2024 exam against the 2026 syllabus.

**The result:** the same ₹1,80,000 collateral demand is **lawful in June 2024** (the limit
was ₹1,60,000, so the loan was above it) and **a breach in September 2026** (the limit is
now ₹2,00,000). Same facts, opposite answers, because the law moved.

There are **14 instruments** encoded, and all **7 rule families** have more than one
version, so the system genuinely handles laws superseding each other.

### L3 — The gate: *stop it before it reaches the farmer*

If the refusal rests on a disallowed ground, the gate **blocks it** and routes the case to
a human.

**The critical design rule: the gate is one-directional. It can stop a refusal. It can
never create one.**

Why? Because an earlier version *could* turn an approval into a refusal — if the bank said
yes but a prudential ground happened to hold, the system flipped it to no. That is wrong
twice over: a bank may lend to whomever it likes, and a permitted reason to refuse never
*requires* refusing.

> **A compliance auditor that can leave the applicant worse off than the bank did is not a
> compliance auditor.**

That sentence is worth memorising. It is the clearest statement of the design philosophy.

### L4 — The certificate: *a record that cannot be quietly changed*

Every audited decision is written to a hash-chained, signed ledger as a certificate that is:

- **Hash-chained** — each record's fingerprint includes the previous record's fingerprint
- **Digitally signed** — with an Ed25519 cryptographic key

> **Analogy.** A bound register where each page quotes the previous page's serial number.
> Tear out or alter a page and every page after it stops matching. The signature is the
> issuer's seal on top.

Signing keys also carry validity windows and a status, so a key can be **rotated** or
**revoked** and a reader is told which.

### L5 — Verification: *a reader can check it, without the bank's model*

To verify a certificate you need **only the certificate and the issuer's 32-byte public
key** (a Python caller can do it offline). No access to the bank's model, its training
data, or the rule base. The verifier never takes its key from the certificate itself: a
forger would print their own. Today the reference verifier is Python; checking in another
language needs a standard canonical JSON (RFC 8785), which is planned.

The verifier gives one of three answers, and the distinction matters:

| Verdict | Meaning |
|---|---|
| **intact** | Contents match the hash, and the signature checks out under a key the verifier trusts |
| **altered** | The contents no longer match the hash: the record was edited |
| **unattributable** | **Unverified.** The hash matches, but no key the verifier trusts checks the signature |

The third state is *not* "nothing was edited". A hash can be recomputed by anyone who edits
a record, so a matching hash alone proves nothing. A genuine record whose key is missing,
and a forgery signed with someone else's key, look the same here. The verifier says it
cannot establish integrity or origin, and does not accuse or reassure.

### L6 — Two interfaces, two readers

**The caseworker console (`/`)** is dense on purpose — clause ids, the registry, the
ledger, the audit log. Its user is a grievance-desk officer or a bank, because only they
hold the inputs (the decision, the reason code, the date).

**The farmer's certificate page (`/certificate/<n>`)** is for the person the certificate
is about. Plain language, large type for a phone, in **English, हिन्दी, ಕನ್ನಡ, मराठी or
தமிழ்**, with a QR code an officer can scan. **The citation is never translated** — a
translated circular number is useless to the officer who must look it up.

---

## 6. The dataset — the question your guide will ask first

### The honest problem

**No public dataset anywhere records an Indian bank's loan decision together with the
reason code it recorded.** That is exactly what this system audits. It sits inside banks'
systems and is not published.

So what do you do? You don't invent data and hope nobody notices. You use **real data for
everything real data exists for**, and you state precisely what had to be modelled.

### Three real datasets

| Source | Size | What it gives |
|---|---|---|
| **NSS 77th round** (National Statistical Office, 2019) | **58,035 households** | Where farmers live, how much land they hold, their income, loan sizes, tenancy |
| **Agriculture Census 2015-16** | **146.45 million holdings** | An *independent* check on the landholding figures |
| **UCI German Credit** | **1,000 real loan outcomes** | Trains and tests the risk model on real repayment data |

Every table is **extracted from the published PDFs by program**, and the extractor checks
each figure against the number the report prints. Nothing was typed in by hand. Delete the
CSVs and one command rebuilds them identically.

### What had to be modelled — and how it was constrained

Three fields don't exist in any source: the **credit score**, the **bank's decision**, and
the **reason code**.

Here is the important bit. The credit score isn't invented freely. It is **fitted so that
the proportion of farmers who get bank credit in the simulation matches the proportion NSS
actually measured** for each landholding size.

> **Analogy.** You don't know each student's marks, but you know the real pass rate per
> class. You generate marks so the pass rates come out right. The individual marks are
> made up; the pass rates are real.

**How close does it get?**

| Check | Result |
|---|---|
| Access to bank credit, vs NSS | within **0.94 percentage points** |
| Distribution of farm sizes, vs NSS | within **0.57 points** |
| Small & marginal farmers | **87.95%** vs Agriculture Census **86.07%** |

That last row is the strongest: the Agriculture Census counted 146 million holdings in a
completely separate exercise from the survey, and the simulated population lands within
two points of it.

### How to say this to your guide

> *"The population is real — every characteristic traces to a named table in a named
> government report. The bank's decision layer is modelled, because no such data exists in
> public anywhere in the world, and its one free parameter is fitted to a real measured
> quantity. Part E of the evaluation reports how close it lands, so you can check the
> claim rather than take my word for it."*

---

## 7. Walking through one case, end to end

Ramesh, from Section 2. Here is what the system does.

**Input**
```
farmer_category : tenant_farmer
landholding     : 0 acres
state           : Bihar
loan_amount     : ₹1,20,000
bank_decision   : deny
reason recorded : no_land_title
decision_date   : 2026-09-01
```

**L1** — a reason code was supplied, so the ground is `landholding`, source
`recorded_reason_code`, **not inferred**.

**L2** — the engine asks, as at 1 September 2026:
- Is he KCC-eligible? *Yes — `tenant_farmer` is in para 4(ii).*
- Is he priority-sector entitled? *Yes — farm credit to an individual farmer, PSL-25 para 9.1(A)(v).*
- Which eligibility rule was in force that day? *KCC-MC/4 (the 2026 Directions start 1 Jan 2027).*
- Does a violation hold? *Yes — entitled, landless category, refused on landholding, no genuine repayment problem.*

**L3** — the refusal rests on a disallowed ground → **blocked**, sent to human review.

**L4** — a certificate is issued recording the outcome, the clause `KCC-MC/4`, the full
citation, the date of law applied, and that the ground came from the bank's own code.

**L5/L6** — Ramesh opens `/certificate/1` on his phone, in Hindi:

> **बैंक का इनकार रोक दिया गया**
> The bank said: *"ज़मीन आपके अपने नाम पर नहीं है"*
> The rule: the KCC scheme covers tenant farmers by name.
> Take this to: RBI Ombudsman under the Reserve Bank - Integrated Ombudsman Scheme, 2026 (cms.rbi.org.in); District Level Consultative Committee.

**Total time: about 5 milliseconds** (median 5.4 ms, p95 6.0 ms over 200 runs).

---

## 8. Methodology — how it was built and checked

### Rules were read off the circulars, not remembered

The actual RBI circulars were downloaded and **every encoded rule compared to the
paragraph it cites**. Of 25 encoded items, **23 matched the published text exactly and 2
did not** — both were corrected. The full comparison, with quotations, is in
[`RULE_PROVENANCE.md`](RULE_PROVENANCE.md).

Example of a caught error: PSL para 9.4(iii) says landless categories count as small and
marginal *"whose share of landholding is within the limits prescribed for SMFs."* The code
had dropped the qualifier, so a share cropper farming 20 hectares was classified small.

### Nineteen defects found and fixed, each with a regression test

This is the most distinctive thing about the project and you should lead with it.

| Found by | Defects |
|---|---|
| Re-reading circulars against the code | 1–10, 18, 19 |
| Testing the registry's date boundaries | 11 |
| Giving the corpus real decision dates | 12 |
| Auditing what happens when the registry grows | 13 |
| Running the browser interface for real | 14 |
| Deliberately trying to break the inputs | 15–17 |

**The most serious was defect 16.** Dates are compared as text, so `01/09/2026` — the
ordinary Indian date format — sorted *before* every rule in the registry. Result: no law
in force, no protection, and **a tenant farmer refused on "no land title" was left
refused.** It produced no error. It just quietly gave the wrong answer.

**A pattern runs through 11, 13, 16 and 17: a silent fallback where there should have been
a refusal.** Each produced a confident answer instead of an error. All are now raises.

### Six evidence tracks, of unequal weight

| Track | What it proves | Result |
|---|---|---|
| **A. Golden cases** | 22 cases hand-written from the circulars — the engine can genuinely fail them | **22/22** |
| **B. Corpus** | 1,000 applications, run with and without a reason code | 100% / 94.5% |
| **C. Tamper** | Can an edited certificate be detected? | **100/100** |
| **D. Time** | Is the right law picked at every date boundary? | **53/53** + 13/13 |
| **E. Calibration** | Does the population match the real survey? | within **0.94 pts** |
| **F. Reproducibility** | Re-run an audit after the law changes → same record? | **byte-identical** |

Plus **269 automated tests**, and **8 real reported cases**.

**Be honest about track B.** The corpus labels come from a second implementation of the
same reading of the same circulars by the same person. Two implementations agreeing is
worth something — it caught defect 12 — **but it is not proof the reading is right.** The
22 golden cases are the meaningful test.

### Tested against real reported harms

Eight fact patterns reconstructed from actual news reports and RBI enforcement actions.
**Six addressed, two not** — and the two gaps are documented rather than hidden. Details in
[`REAL_HARMS.md`](REAL_HARMS.md).

---

## 9. What the project honestly cannot do

Say these before your guide finds them. It is far stronger than being caught out.

1. **A bank can defeat it by writing a different reason code.** Refuse Ramesh but record
   `insufficient_income` instead of `no_land_title`, and the system upholds the refusal.
   It audits what the bank *says*, not what the bank *did*. *(Partial answer: the system
   now flags a reason the applicant's own file contradicts — e.g. "prior default" recorded
   against someone with no prior default.)*

2. **Procedural barriers are invisible to it.** In Tamil Nadu, cooperatives began
   demanding a no-objection certificate. That isn't a "reason" at all, so a reason-based
   auditor can't see it — and being sent away for another document is probably the
   *commonest* way farmers are refused.

3. **It has never seen a real loan file.** TRL 4 — validated in the lab. Reaching TRL 5
   needs anonymised records through a bank or NABARD. That is a data-access problem, not a
   programming one.

4. **Nobody runs it.** No bank is integrated. A compliance auditor nothing is plugged into
   protects zero farmers, however correct it is.

5. **The certificate proves the record wasn't changed — not that the facts were true.**

---

## 10. Questions your guide will ask

**"Why is the accuracy exactly 100%? That's suspicious."**
> Because compliance isn't a prediction. Given correct facts and a correct reading, the
> provision decides the matter — there's nothing to be uncertain about. The 100% is two
> implementations of the same reading agreeing, which is a consistency check, not
> validation. The 22 hand-written golden cases are where the engine can actually fail.

**"Is this real data or synthetic?"**
> Both, and the split is documented. The population — 58,035 households — is real. The
> bank's decision layer is modelled because that data exists nowhere in public, and its
> one free parameter is fitted to a real measured quantity. Part E reports how close.

**"Where is the 'neuro' in neuro-symbolic?"**
> The neural model is the thing being audited, not the contribution. It stands in for the
> bank's existing risk engine. Its AUC on real German repayment data is about 0.79 over 100 random splits (0.82 on one); in-domain it's 0.65
> on a modelled label, which says nothing about the world and is reported as such.

**"What stops a bank from just lying about the reason?"**
> Nothing, and that's the honest limit. The system checks the stated ground. It does now
> flag a ground the applicant's own file contradicts, which is the one check it can make.

**"Why Prolog and not Python?"**
> Because the rules are logical relations, not procedures. In Prolog you write *what is
> true*, and the engine works out the consequences and can show its reasoning. That trace
> is what lets a certificate say *why*.

**"Has anyone checked your reading of the law?"**
> No — and that is the biggest remaining gap. One person read the circulars. The encoded
> rules were independently re-verified against the published text, which found two errors,
> but a second human reader has not reviewed the interpretation. *(If you do one more thing
> before your review, do this.)*

---

## 11. Two-minute version, for the start of the meeting

> Farmers who are legally entitled to credit get refused for reasons the RBI's own rules
> forbid — most often because they have no land title, which the KCC scheme explicitly
> covers. Government survey data shows landless cultivators get 28% of their credit from
> banks against 80% for larger farmers, and this is current: Maharashtra threatened police
> action over it in 2024, Tamil Nadu farmers protested in 2025, and the RBI fined Union
> Bank ₹63.6 lakh last year for taking collateral it shouldn't have.
>
> Existing software predicts default risk or explains a model's output. None asks whether
> the refusal was *lawful*.
>
> My system encodes the RBI rules as executable logic, with every rule carrying the dates
> it was in force, so a decision is judged against the law of the day it was made. It takes
> the reason the bank recorded, tests it against the governing provision, blocks the
> refusal if the reason isn't allowed, and issues a tamper-evident signed certificate the
> farmer can carry to a grievance forum and a holder of the issuer's public key can verify offline.
>
> It's validated six ways, including 22 cases hand-written from the circulars and eight
> reconstructed from real reported incidents. I found and fixed 19 defects — the worst was
> a date written in the normal Indian format silently producing the wrong law. It's at
> TRL 4; the next step needs real bank records.

---

## Where to look in the code

| To see | Open |
|---|---|
| The RBI rules as logic | `src/rules/kcc_psl.pl` |
| The dated registry | same file, "INSTRUMENT REGISTRY" |
| The one-directional gate | `src/gate/gating.py` |
| The certificate & key registry | `src/cert/certificate.py` |
| The three-verdict verifier | `src/cert/verify.py` |
| Real data extraction | `src/data/extract_real.py` |
| The calibrated population | `src/data/augment.py` |
| The evidence | `eval/evaluate.py`, `eval/golden_cases.py`, `eval/real_cases.py` |
| Rules vs published text | `docs/RULE_PROVENANCE.md` |
| Real harms | `docs/REAL_HARMS.md` |
