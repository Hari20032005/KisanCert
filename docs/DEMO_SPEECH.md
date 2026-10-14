# Website demo — word-for-word

**~10 minutes.** `[CLICK]` = what you do. `>` = what you say.

Before you start: server running at `http://127.0.0.1:8077/`, ledger at **0 certificates**,
tab 2 open on `http://127.0.0.1:8077/certificate/1`.

---

## Opening — 20 sec

> What you're looking at is a grievance desk console. A caseworker enters a lending
> decision that has already been taken by a bank, and the system tells them whether
> that refusal was lawful — and issues a certificate proving the check happened.
>
> **It does not decide the loan. It audits a decision somebody else already made.**

---

## 1 · The flagship case — 2 min

**[CLICK]** preset **"Tenant farmer + collateral"**

> A tenant farmer in Bihar. He farms, but the land isn't in his name, so he has no
> title. He asks for one lakh twenty thousand rupees. The bank refuses, and records
> its reason as `no_land_title`.

**[CLICK]** **"Audit decision →"**

Wait for the result.

> **Mandatory review.** The refusal has been stopped before it was issued.

**[POINT]** at the amber banner.

> The reason is on screen: paragraph 4 of the KCC Master Circular covers tenant
> farmers, oral lessees and share croppers **by name**. So the absence of land title
> is not a lawful ground to refuse this man — and the system doesn't just say that,
> it cites the circular number an ombudsman can look up.

**[POINT]** at **GROUND TESTED → "lender's recorded code"**

> And notice where the ground came from. That's the bank's own recorded reason, not
> something my system guessed.

**[SCROLL]** down to the breaches.

> Now the part I find most useful. It also caught two things that had nothing to do
> with the refusal — the bank demanded collateral on a loan below the two-lakh
> collateral-free ceiling, and it charged nine and a half percent against a
> seven percent concessional rate.
>
> **Those are breaches the farmer would never have known to complain about.**

---

## 2 · When the bank doesn't write a tidy code — 2 min

> That worked because the bank wrote a code my system recognises. A real bank
> doesn't. It writes a sentence.

**[CLICK]** preset **"Refusal in the bank's own words"**, then **"Audit decision →"**

> This bank wrote: *"Applicant could not furnish land ownership documents."* My
> exact-match table has sixteen codes and not one of them matches that sentence.

**[POINT]** at **GROUND TESTED → "read from free text by the classifier"**

> So a text classifier reads a ground out of the words. Character n-grams and
> logistic regression — nothing heavy. Same clause fires, same refusal stopped.
>
> Two things about where it sits. It runs **only after** the exact-code lookup fails,
> so the bank's own recorded reason always wins. And the certificate marks the ground
> as inferred, so a reader knows the bank recorded words, not a category.

**Now the honest half.**

**[CLICK]** into the **Recorded reason code** box, select all, type: `patta not available`

**[CLICK]** **"Audit decision →"**

> This one comes back **deny**. It abstained.
>
> *Patta* is the Tamil Nadu land record. It is exactly the vocabulary this should
> catch — and the model does rank it as a landholding ground correctly. It ranks it
> at 0.987. My confidence floor is 0.99. So it says nothing.
>
> That floor isn't arbitrary, and it isn't a calibrated probability either: it is an
> operating point, the lowest value at which nothing in any held-out view was decided
> unsafely. I harvested thirty-five real refusal phrasings from
> bankers' committee agendas and RBI reports, each one machine-checked to appear
> verbatim in the page I fetched. Adding them forced the floor up from 0.93 to 0.99,
> because nothing lower stayed safe.
>
> At that floor it ranks correctly thirty-one times out of thirty-five, and acts on
> about one case in seventeen. **It is safe and nearly silent. I did not lower the
> floor to make that number look better.**
>
> A confident wrong answer here would put a legal analysis on a signed certificate
> against a ground the law doesn't cover. Silence is the right failure.

---

## 3 · The same facts, two dates — 2 min  ← **the core idea**

**[CLICK]** preset **"Before the registry's KCC rules (2018)"**, then **"Audit decision →"**

> Same farmer. Same land, same loan, same reason recorded by the bank. The only
> thing I've changed is the day it's judged on — January 2018. The Master Circular I
> encode is dated July 2018, so on this date my registry holds no KCC rule.
>
> **Deny.** The system finds no breach and binds to the priority-sector direction that
> *is* in the registry for that date, rather than borrowing a rule it can't date.
> To be precise about what this shows: a 2017 circular had the same paragraph 4, and I
> haven't encoded it. The registry begins where I could verify the instrument.

**[CLICK]** **"Compare on another date"** → a box appears → **type `2026-09-01`** → OK

> And here are both, side by side.

**[POINT]** at the comparison table.

> 2018: lawful outcome **deny**, controlling clause PSL-16, no breaches.
> 2026: **mandatory review**, clause KCC-MC/4, a breach.
>
> **Same facts, different outcome — because the registry's content differs on the
> two dates.** A genuine change in the law is the collateral-free ceiling, which went
> from ₹1.6 lakh to ₹2 lakh on 1 January 2025 — I can show that if you'd like.

**[CLICK]** the **Registry** tab, then the **2018** button.

> Here's why. This is my instrument registry on that date. Four of fourteen
> instruments were in force — and two of those four are placeholders for "nothing
> governs" and "the bank's own policy". So **only two real instruments are in the
> registry for that date**, and neither is a KCC eligibility rule.
>
> Every instrument carries two dates: when it was issued, and when it took effect.
> Those are different. The current collateral circular was issued in December 2024
> but took effect on the first of January 2025 — for three weeks, the old ceiling
> still governed.

---

## 4 · The farmer's side — 1 min

**[SWITCH]** to tab 2 and **reload**. Then switch language to **தமிழ்**.

> The console is for a caseworker. This is the other reader — the farmer, who takes
> this to a grievance forum, such as the RBI Ombudsman or the district
> consultative committee.
>
> Plain language, in his own language, on a phone. The bank's reason in words rather
> than a code. What the rule says. The address of where to take it. A QR code the
> officer can scan.

**[POINT]** at the dashed citation block.

> And the citation stays in **English**. KCC-MC/4, the full circular number. **A
> translated circular number is useless to the officer who has to look it up.**

**[POINT]** at the caution at the top.

> That line says the translation hasn't been checked by a native speaker and English
> is authoritative. I'd rather state that than let someone assume otherwise.

---

## 5 · It can't be quietly altered — 1 min

**[SWITCH]** back to tab 1. Scroll to the bottom of the result.

**[CLICK]** **Verify**

> Valid. The record has not been altered since issue.

**[CLICK]** **Tamper test — flip the decision**

> Now I change one field — the decision from review to approve.
>
> **Altered.** Each record's fingerprint includes the previous record's, so changing
> anything breaks the chain from that point to the end of the ledger. And to forge
> it you'd have to re-sign every record after it, which needs a private key you
> don't have. This catches edits by anyone without that key; it does not catch the
> key holder truncating the ledger, and I'll say so if asked.
>
> Verifying needs the certificate and the issuer's thirty-two byte public key, and the
> verifier takes that key from the key registry, never from the certificate. **No
> model, no training data, no internet** for a Python caller holding the pinned key.
> That matters because the farmer and the ombudsman will never have the bank's model.

---

## 6 · Close — 40 sec

**[CLICK]** the **Ledger** tab → **"Verify the whole chain"**

> And that re-walks the entire ledger and confirms every link.
>
> So: a refusal came in, the system judged it against the circular in force that day,
> stopped it, named the provision, found two breaches nobody had complained about,
> and issued a record the farmer can carry to a grievance forum, and that a Python
> caller holding the issuer's public key can check offline.
>
> **The rules already protected this farmer. The gap was that nobody checked.**

---

# What is novel — say it in this order

If a reviewer asks **"what's actually new here?"**, be exact: **none of these three
properties is new on its own.** The claim is the conjunction, and it is scoped to my
search: among the sixteen works I reviewed, none combines all three for one credit
decision, and I did not find one outside them either. "Found none" means not found.

### 1. A decision is judged against the law of its own day

> Legal informatics has encoded statute as logic since Sergot's British Nationality Act
> work in 1986, has modelled how norms change over time (Palmirani and Brighi; Governatori
> and Rotolo), and rules-as-code engines such as OpenFisca evaluate against dated
> parameters. What the work I surveyed stops short of is binding one individual lending
> decision to the version in force on its date and certifying it. That is the part I did.
>
> Here every instrument carries a validity window, and **no rule in my rule base ever
> names a circular.** Rules name a clause *family*; a registry resolves which version
> governed on the decision date. Fourteen instruments, seven rule families all with a
> supersession chain, spanning 2010 to 2027.
>
> Practically: when the RBI issues a new circular I add **one fact** and edit no rules.
> The 2027 KCC Directions are already loaded and take over on their own.

### 2. A one-way gate: no code path turns an approval into a refusal

> One-way interventions are a known idea: shielding and edit automata restrict a
> controller to safe moves. Among the legal and compliance neuro-symbolic systems I
> reviewed, none restricts its intervention to applicant-favourable moves.
>
> My gate has exactly one branch that changes an outcome: refusal plus unlawful ground
> equals blocked and sent to human review. So the auditor's action set is two things:
> let the decision stand, or escalate a refusal. **No code path converts an approval
> into a refusal, so the auditor cannot create a refusal the lender did not itself
> issue.** That is a design invariant of the control flow, not a statistical property
> and not a threshold someone chose. Its only possible cost to an applicant is review
> latency.
>
> I had that bug once. The auditor converted a bank's approval into a denial because a
> prudential ground happened to hold. A compliance auditor that can worsen an
> applicant's outcome is not a compliance auditor.

### 3. A narrower property: a third party can check it without the lender's model or data

> Signed, offline-checkable records are not new, and I do not claim them as new. The
> narrower point is this. Post-hoc explanation — SHAP, LIME, counterfactuals — requires
> the model to check it. The farmer doesn't have the bank's model. Neither does the
> ombudsman. So an attribution is unfalsifiable to exactly the people who need it.
>
> A certificate here is a hash-chained, Ed25519-signed record. A Python caller holding
> the certificate and the pinned 32-byte public key can verify its authenticity and
> integrity offline; checking in another language needs a standard canonical JSON, RFC
> 8785, which is planned. The verifier never takes its key from the certificate. The
> ledger is tamper-evident against anyone who cannot re-sign it; truncation or
> re-issue by the key holder shows up only through third-party copies or an anchored
> head, which I have not built. And verification does not say the facts entered were
> true.

### The conjunction is the contribution

> Credit-scoring work predicts default. Explainability work explains the model. Legal
> informatics encodes the rule. Each is strong on its own.
>
> **Among the works I reviewed, none binds a live lending decision to a provision as
> that provision stood on the decision date, restricts itself to escalating refusals
> and never creating one, and emits a signed record a third party can check with a
> pinned key. To the best of my search I did not find one elsewhere. That intersection
> is what I built.**

### Three smaller things that are also unusual

- **Abstention as a design property.** The classifier feeds the symbolic layer rather
  than replacing it, and it is allowed to say nothing. Most ML components are not.
- **Three-state verification** — `intact`, `altered`, `unattributable`. The third
  means **unverified**: the hash matches but no key this verifier trusts checks the
  signature. A genuine record with a missing key and a forgery look the same, so the
  verifier says "unverified", not "nothing was altered", and never trusts a key printed
  on the certificate itself.
- **Provenance recorded, not asserted.** Twenty-five encoded items checked against the
  published circular, 23 matched exactly, and the two that didn't were **real defects
  in my code, which I fixed rather than adjusting the quote.**

---

# If they push back

**"This is just a rules engine."**
> A rules engine answers "what does the rule say". This answers "what did the rule say
> on the eleventh of June 2024, was this particular refusal consistent with it, and can
> a stranger check my answer without trusting me". The dated registry and the
> certificate are the parts a plain rules engine doesn't have.

**"Why not just use an LLM?"**
> Because it can't cite, and I'd have no way to show it didn't invent the citation.
> This is a domain where being right 95% of the time means putting a wrong legal
> conclusion on a signed record one time in twenty.

**"Isn't the gate just an if-statement?"**
> Yes — and that's the point. The guarantee is only as strong as it is simple. If the
> property depended on a tuned threshold I couldn't promise it. Because it's one
> branch, I can show you there is no other path.
