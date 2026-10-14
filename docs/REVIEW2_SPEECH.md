# Review 2 — word-for-word speech

20 slides, about 13 minutes. Then the demo.

Pace: one slide per 35–40 seconds. **Pause after every bolded sentence.**

---

## 1 · Title — 20 sec

> Good morning. I'm Hariharan, 22MIS0340, guided by Dr. Priya V.
>
> My project is KisanCert — a neuro-symbolic entitlement-compliance auditor for
> Indian agricultural credit.
>
> In one line: when a bank refuses a farm loan, **this checks whether that refusal
> was lawful, and issues a certificate proving the check happened.**

---

## 2 · The protection exists, the verification does not — 45 sec

> This is the NSS 77th round — a Government of India survey of 58,035 rural
> households. It shows where farm credit actually comes from.
>
> A farmer holding under a hundredth of a hectare gets **28%** of his credit from
> banks, and 56% from moneylenders. A farmer with four to ten hectares gets **80%**
> from banks.
>
> That's a 52-point gap — and it runs in exactly the opposite direction to the RBI's
> own rule, which requires banks to lend a fixed share to small and marginal farmers.
>
> **The protection exists. Nobody verifies it.**

---

## 3 · The rule already covers the people being refused — 40 sec

> This is paragraph 4 of the Kisan Credit Card Master Circular. It covers tenant
> farmers, oral lessees and share croppers **by name**.
>
> So a landless tenant farmer refused for having no land title has been refused on a
> ground the circular already rules out.
>
> **The gap is not the rule. The gap is that no one checks whether a refusal obeyed
> it.** That is the whole project.

---

## 4 · Why this is not a machine-learning problem — 45 sec

> I want to be direct about this, because it's the question I'd ask.
>
> Compliance is not a prediction. Given the facts and the provision, the provision
> settles the matter — there is nothing to estimate. A model that is 95% accurate
> about the law is simply wrong 5% of the time, and it cannot cite anything.
>
> So the statistical layer here is deliberately ordinary. It stands in for the risk
> engine a lender already runs. **The contribution is the symbolic layer** — the part
> that can name the provision it applied.

---

## 5 · Objectives — 35 sec

> Five objectives, and I wrote each one with a criterion that can **fail**.
>
> Not "build a rule engine", but "every outcome resolves to a named instrument, or
> the system says no instrument governs". Not "add explainability", but "a Python
> caller holding the certificate and the issuer's public key can verify it offline".
>
> An objective that cannot fail is not an objective. Every one of these is tested.

---

## 6 · Literature — 35 sec

> Sixteen works across four strands: agricultural credit scoring, explainability in
> credit decisions, legal informatics, and neuro-symbolic methods.
>
> The credit-scoring work predicts default. The explainability work — SHAP, LIME,
> counterfactuals — explains the model. The legal-informatics work encodes statutes
> as logic.
>
> Each strand is strong on its own.

---

## 7 · The gap — 45 sec

> But none of them occupies this cell.
>
> Explainability tells you **which feature** drove a decision. It cannot tell you
> whether the decision was **lawful** — a feature attribution is not a legal ground.
>
> Legal informatics has modelled how norms change over time, and rules-as-code
> engines such as OpenFisca evaluate against dated parameters. What the work I surveyed
> stops short of is binding one individual lending decision to the version in force on
> its date, and certifying that.
>
> **My gap is the conjunction: a live decision, bound to a provision, as that
> provision stood on the day the decision was taken, with a record of the check.**
> Each piece has prior art. To the best of my search, I did not find them combined.
> That's what I built.

---

## 8 · System architecture — 50 sec

> Six layers.
>
> Layer 1 is the risk model — XGBoost, standing in for the bank's engine. Layer 2 is
> the symbolic entitlement engine in Prolog. Layer 3 is the gate. Layers 4 to 6 are
> the certificate, verification, and the two interfaces.
>
> The important thing on this slide is this: **the statistical and symbolic sides
> meet exactly once, at the gate — and that meeting is one-directional.**
>
> The model never decides lawfulness. It cannot. It has no access to a citation.

---

## 9 · Every instrument carries its own validity window — 50 sec

> Every instrument in my registry carries **two different dates**: when it was issued,
> and when it took effect.
>
> Look at COLL-24 — issued the sixth of December 2024, but in force only from the
> first of January 2025. For those three weeks, the old one-lakh-sixty ceiling still
> governed. A system using the issue date gets those three weeks wrong.
>
> And notice the subtitle: **no rule in my rule base ever names a circular.** Rules
> name a clause *family*; the registry resolves which version governed on the day.
>
> So when the RBI issues a new circular, I add one fact. I edit no rules. The 2027
> KCC Directions are already loaded and take over on their own.
>
> Fourteen instruments, seven rule families, 2010 to 2027.

---

## 10 · The one-directional gate — 40 sec

> The gate is the only place the system changes an outcome, and it has exactly one
> branch: if the bank refused, **and** the rules say that ground is impermissible,
> the refusal is blocked and sent to human review.
>
> By construction, the auditor's action set is two things: let the decision stand, or
> escalate a refusal to mandatory human review. No code path converts an approval into
> a refusal, so the auditor cannot create a refusal the lender did not itself issue.
> I had that bug once — the auditor converted a bank's approval into a denial because a
> prudential ground happened to hold.
>
> **This is a design invariant, not a statistical property**, and it is a property of
> the control flow, not a tuned threshold. Its only possible cost to an applicant is
> review latency. The 665-out-of-665 figure is a regression count that checks the
> invariant; it is not the argument for it.

---

## 11 · The same facts, judged on two dates — 45 sec

> This is the clearest demonstration of the whole idea.
>
> Same farmer, same land, same loan, same reason recorded by the bank. The **only**
> thing I change is the day it's judged on.
>
> In January 2018 my registry holds no KCC rule: the Master Circular I encode is dated
> July 2018. So the system finds no breach and binds to the priority-sector direction
> that *is* in the registry for that date, rather than borrowing a rule it can't date.
> A 2017 circular had the same paragraph 4; I haven't encoded it, and I'll say so if
> asked.
>
> On the later date, the 2018 circular is in the registry, paragraph 4 covers him, and
> the refusal is stopped.
>
> **Same facts, different outcome, because the registry's content differs.** I'll show
> you this live in a moment.

---

## 12 · A certificate a third party can check — 50 sec

> Every audited decision becomes a signed certificate in a hash-chained, signed ledger,
> in the spirit of git and of the signed-checkpoint idea behind Certificate
> Transparency. Unlike Certificate Transparency it has no Merkle proofs, no independent
> monitors and no witnesses.
>
> Two mechanisms, answering two different questions. A **SHA-256 hash chain** answers
> "does this record still match what was issued" — each record's hash covers the
> previous one, so altering record seven breaks every record after it. An **Ed25519
> signature** answers "was it signed by the key I trust". That is an authenticity
> check. I do not claim non-repudiation, or that it is a statutory electronic
> signature.
>
> I used asymmetric signing rather than a shared secret for a specific reason: a
> reader must be able to **verify** a certificate without holding a key that could
> **forge** one. And the verifier never takes its key from the certificate itself: a
> forger would print their own. The key comes from the key registry, or the reader
> pins it.
>
> A Python caller holding the certificate and the pinned 32-byte public key can verify
> authenticity and integrity offline: no model, no data, no internet. Checking in
> another language needs a standard canonical JSON, RFC 8785, which is planned.
>
> Tamper detection is a hundred out of a hundred, and I want to be exact about what
> that means: no false negatives for edits to a certificate by someone without the
> key. That follows from SHA-256 and Ed25519 by construction. It does not cover
> truncating the ledger or re-issuing a record by the key holder; that needs copies
> held by a third party, or an externally anchored head, and that is future work.

---

## 13 · Two readers, two interfaces — 35 sec

> Two people read this, and they need different things.
>
> A grievance-desk caseworker needs the clause, the predicate, the margin, the raw
> certificate. The farmer needs plain language, in his own language, on a phone, and
> the address of where to take it.
>
> One assessment, two renderings. The citation stays in English in both — **a
> translated circular number is useless to the officer who has to look it up.**

---

## 14 · Rules read off the circular, not from memory — 40 sec

> This is the part I'd want a reviewer to press me on, so I'll raise it myself.
>
> Every rule was built by downloading the instrument from rbi.org.in, converting it
> to text, locating the governing sentence, and quoting it beside the encoded
> predicate.
>
> Twenty-three of twenty-five matched exactly. **Two did not — and I fixed the code,
> not the quote.** One of them had me comparing acres against a threshold the
> circular states in hectares, which wrongly excluded every farmer holding between
> two and about five acres.

---

## 15 · The population is real; the decision layer is modelled — 45 sec

> I want to be precise here, because it would be easy to overclaim.
>
> The **population** is real — 58,035 households, every characteristic traced to a
> named table in a named government report. Landholding, tenancy, income,
> indebtedness, state.
>
> The **bank's decision layer is modelled**, because no such data is public anywhere
> in India. Its one free parameter is fitted to a real measured quantity, and the
> evaluation reports how close it lands — within 0.94 percentage points.
>
> I also benchmarked the risk model on UCI German Credit — a thousand real credit
> files with observed outcomes. AUC 0.82 on one split; about 0.78 averaged over a
> hundred random splits, so 0.82 was a favourable draw. **That is the only AUC I
> measure against real outcomes, and I infer nothing from it about Indian farm
> lending.** The in-domain 0.65 measures self-consistency, and sits near the ceiling
> that the corpus's own label noise sets, 0.68. I report it as such.

---

## 16 · Six evaluation tracks — 40 sec

> Six tracks, weighted by what can actually fail.
>
> 717 automated tests. The headline numbers are high, but I'd point you at the
> **22 hand-written golden cases** instead — written from the circular text rather
> than from my own code. That's where the engine can genuinely be wrong, and that is
> the number that should carry weight.
>
> The 100% figures are two implementations of the same reading agreeing. That's a
> consistency check, not validation — though it did catch a real defect.

---

## 17 · A defect that defeated the system's own purpose — 55 sec

> This is the most instructive result in the project, and it's a failure.
>
> Dates in the rule engine are compared as text. That's correct for ISO format. But
> watch what happened with **01/09/2026** — the ordinary way we write a date in India.
>
> It sorted *before* every instrument in the registry. So no law was in force, no
> protection applied, and a tenant farmer refused for having no land title was **left
> refused**.
>
> It raised no error. It produced a confident, wrong answer — on the exact case the
> system was built for.
>
> It now refuses any non-ISO date rather than interpreting it. **That's one of
> nineteen defects I found in my own system. Four shared a pattern: a silent fallback
> where there should have been a refusal.**

---

## 18 · Tested against real reported incidents — 40 sec

> Eight fact patterns reconstructed from named sources — a Maharashtra government
> order, the Tamil Nadu farmers' protest, an RBI penalty on Union Bank for taking
> collateral it shouldn't have.
>
> **Six are addressed. Two are not, and I've documented both.**
>
> Tamil Nadu has no standing direction like Karnataka's, so I didn't invent one. And
> when a cooperative demands a no-objection certificate, that isn't a *reason* at all
> — so a reason-based auditor structurally cannot see it. That's a limit of the whole
> approach, not a missing rule.

---

## 19 · Limitations, stated plainly — 50 sec

> Five, honestly.
>
> One — there's an attack that defeats the whole thing. A bank that wants to refuse
> unlawfully can simply write a different reason code. **The system checks what the
> bank says, not what it did.**
>
> Two — the reading of the law is one person's work. It needs a second reader.
>
> Three — the free-text classifier is safe but nearly silent. At the confidence floor
> that keeps it safe, it acts on about one case in seventeen. I did not lower the
> floor to improve that number.
>
> Four — the translations aren't native-speaker verified, and the interface says so.
>
> Five — the ledger is tamper-evident against anyone who cannot re-sign it. The key
> holder could truncate it or re-issue a record, and only third-party copies or an
> externally anchored head would show that. I have not built that.
>
> **TRL 4 — validated in the laboratory.** The step to TRL 5 needs real bank records,
> which is a data-access problem, not a programming one.

---

## 20 · Where the project stands — 35 sec

> All fifteen requirements from the Review-1 proposal are implemented and evidenced.
> 717 tests, six evaluation tracks, 22 of 22 golden cases.
>
> Next: a second reader for the law, and native-speaker verification of the
> translations.
>
> I'll close where I started. **The rules already protect these farmers. The gap was
> that nobody checked. Now something does — and it leaves a signed record a third
> party can check.**
>
> I have a live demonstration ready if you'd like to see it.

---

# Four answers to have ready

**"Why is the accuracy exactly 100%?"**
> Compliance isn't a prediction — given correct facts and a correct reading, the
> provision decides the matter. That 100% is two implementations of the same reading
> agreeing: a consistency check, not validation. The 22 golden cases are where the
> engine can actually fail.

**"Where is the 'neuro' in neuro-symbolic?"**
> Two places, doing different jobs. The risk model is the thing being *audited* — it
> stands in for the bank's engine, and on real German repayment data it scores AUC
> about 0.78 over a hundred random splits. The text classifier reads the bank's free-text reason into the vocabulary the rules
> understand. Both feed the symbolic layer; neither overrides it.

**"Is the dataset real or synthetic?"**
> The population is real — 58,035 households, every characteristic from a named
> government table. The bank's decision layer is modelled because no such data is
> public, and its one free parameter is fitted to a real measured quantity, landing
> within 0.94 percentage points.

**"What's genuinely new here?"**
> Binding a live lending decision to the provision as it stood on the decision date,
> and issuing a signed record of that check. Dated evaluation of law, one-way
> interventions and signed records each have prior art, and I say so. To the best of my
> search, I did not find a work that combines them for a single lending decision. That
> conjunction, over RBI agricultural-credit instruments, is the contribution.
> Explainability says which feature mattered; legal informatics encodes the rule;
> neither, as far as I found, connects a real refusal to a dated provision and records
> the connection in a signed certificate.
