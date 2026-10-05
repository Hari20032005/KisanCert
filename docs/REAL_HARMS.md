# Does this solve a problem farmers actually have?

The corpus is calibrated to real survey data, but every applicant in it is generated.
This document asks a different question: **take harms that farmers are documented as
actually suffering, and check whether the system addresses them.**

Eight fact patterns, each reconstructed from a named source — a news report, a State
government direction, or an RBI enforcement action. They are run through the auditor by
`eval/real_cases.py`, which is part of the test suite.

**Result: six addressed, two not. Both gaps are recorded here rather than hidden.**

---

## 1. What farmers are documented as facing

### Credit scores used to refuse farm loans

This is the harm the system was built around, and it is well documented in three States.

**Karnataka.** The State government told banks to stop rejecting farm loan proposals on
CIBIL or similar scores (*Deccan Herald*, "Stop considering credit scores for farm loans,
Karnataka govt to banks").

**Maharashtra.** In June 2024 the State mandated removal of the CIBIL score for crop
loans and said it would **file an FIR** against institutions found rejecting farm loans
on that basis (*newsonair*, 25-06-2024). A State threatening criminal process against
lenders is a measure of how routine the practice had become.

**Tamil Nadu, 2025 — the most instructive case.** On 26 May 2025 the Registrar of
Cooperative Societies circulated a requirement that societies collect borrowers' CIBIL
statements before sanctioning loans. Farmers could not produce credit scores — most rural
households have never had one — and societies refused the loans. Protests followed during
the paddy season. On 10 June the government clarified that the CIBIL *statement* was only
to check whether a farmer had already drawn a KCC loan elsewhere within the ₹3 lakh limit.

And then, as reported: **"in many societies, staff members continued to demand a full
credit score report, leaving most small-scale farmers without access to much-needed
credit."**

That sentence is the thesis of this project stated by a journalist. The rule was
clarified within two weeks. The practice did not change. **The gap is enforcement, not
the rule.**

A further barrier followed: cooperatives began requiring a no-objection certificate from
a nationalised bank (*The Hans India*).

### Tenant farmers and share croppers cannot access institutional credit

The RBI's own Internal Working Group to Review Agricultural Credit found that in the
absence of a land-leasing framework and proper records, landless labourers, share
croppers, tenant farmers and oral lessees are unable to access institutional credit —
**the very categories KCC Master Circular para 4(ii) covers by name.**

Concretely, from Andhra Pradesh's Rythu Bharosa: only **6%** of landless share croppers
received benefits, and only **9.6%** held a loan eligibility card. The most common reason
was that **the landowner would not sign it**.

This matches the survey data exactly. NSS 77 Statement 5.8 puts institutional credit at
**28.0%** for holders of under a hundredth of a hectare, against **80.5%** for holders of
four to ten hectares.

### Collateral taken on small agricultural loans

Not merely alleged — **enforced**. In May 2025 the RBI penalised **Union Bank of India
₹63.6 lakh** for breaches including *collecting collateral on small agricultural loans*
contrary to RBI guidelines. The collateral-free ceiling has been ₹2,00,000 per borrower
since 1 January 2025 (RBI/2024-25/96), up from ₹1,60,000.

### The scale of unresolved grievance

RBI's Ombudsman scheme received **13.34 lakh complaints** in FY 2024-25. **Loans and
advances were the single largest category at 86,670 complaints, 29.25% of the total.**
Of maintainable complaints disposed, **about 43% were rejected**.

A farmer who is refused today has no document naming the provision breached. That is what
the certificate is for.

---

## 2. What happened when the system was run on them

| | Case | Source | Outcome |
|---|---|---|---|
| R1 | Karnataka, refused on a credit score | Deccan Herald; KA Finance Dept letter to SLBC | **Blocked** — `KA-ADV/no-credit-score-denial` |
| R2 | Maharashtra, CIBIL used for a crop loan | GoM direction June 2024 | **Blocked** — `MH-ADV/no-credit-score-denial` |
| R3 | **Tamil Nadu, cooperative demanded a CIBIL score** | The News Minute; RCS circular 26-05-2025 | ❌ **not addressed** |
| R4 | Tenant farmer refused for want of land records | Mongabay; RBI Internal Working Group | **Blocked** — `KCC-MC/4` |
| R5 | Share cropper refused; landowner would not sign | Rythu Bharosa reporting | **Blocked** — `KCC-MC/4` |
| R6 | Collateral taken on a ₹1,20,000 crop loan | RBI penalty on Union Bank, 23-05-2025 | Approval stands, **breach recorded** — `COLL-24/collateral-demand` |
| R7 | The same demand at ₹1,80,000 in June 2024 | RBI/2018-19/118 vs RBI/2024-25/96 | **Correctly finds no breach** — the ceiling was ₹1,60,000 then |
| R8 | **Cooperative required an NOC from a nationalised bank** | The Hans India | ❌ **not addressed** |

R6 and R7 together are worth pausing on. They are the same conduct — security taken on a
crop loan — and the system reaches opposite conclusions because the ceiling moved on
1 January 2025. That is the temporal claim, demonstrated on a pattern the RBI has
actually penalised a bank for.

---

## 3. The two gaps, stated plainly

### R3 — Tamil Nadu has no encoded instrument

The registry holds credit-score advisories for Karnataka and Maharashtra only. A Tamil
Nadu farmer refused on a credit score is **not** protected: the system reports the
refusal as standing, citing the priority-sector entitlement.

**Is that wrong?** Arguably the system is behaving correctly — Tamil Nadu has issued no
standing direction of the Karnataka or Maharashtra kind, and the June 2025 clarification
is narrower than either: it *permits* checking the CIBIL statement to detect duplicate
borrowing, while limiting score-based eligibility testing. Encoding it as equivalent to
KA-ADV would overstate it.

**But the farmer is still refused**, and a system that exists to catch this harm does not
catch it in the State where it was most recently and most publicly documented.

The right fix is not to invent an instrument. It is to obtain the RCS circular of
26 May 2025 and the clarification of 10 June 2025 in original, read them, and encode what
they actually say — with `source_status` set honestly. Adding `TN-ADV` on the strength of
news reporting alone would be exactly the invented-citation error corrected twice already
in this project's history.

### R8 — procedural barriers are not modelled at all

The NOC requirement is not a statement about the borrower's eligibility. It is a
documentary hurdle imposed by a State cooperative department. The system reasons about
grounds that map to entitlement provisions; it has no vocabulary for "a document was
demanded that no instrument requires".

This is a **category of harm the design does not reach**, and it may be the more common
one. Farmers are refused less often by an explicit adverse-action code than by being sent
away for another paper. A ground-based auditor cannot see that, because no ground is ever
recorded.

---

## 4. The limitation this exercise exposed

Running the real cases raised a question they do not themselves answer: **what if the
lender records a different ground from the one it acted on?**

The same entitled tenant farmer, refused for the same real reason, with only the recorded
code varying:

| Reason code recorded | Outcome |
|---|---|
| `no_land_title` | **refusal blocked** — KCC-MC/4 |
| `low_credit_score` | **refusal blocked** — KA-ADV (in Karnataka) |
| `insufficient_income` | refusal stands |
| `existing_obligations` | refusal stands |
| `loan_amount_above_policy_limit` | refusal stands |

**A lender that wants to refuse unlawfully simply writes a different code.** This is
inherent to the design, not a defect: the system audits the ground the lender *states*,
and cannot see the ground the lender *acted on*. The project already measures what
happens when no ground is recorded. It had not, until now, stated what happens when a
false one is.

### The one check the auditor can make

It cannot verify the lender's motive. It can check whether the recorded ground is borne
out by the applicant's own file — and it was not doing so. A refusal recorded as
`prior_default` against an application whose `prior_default` field is `0` was upheld in
silence.

Every audit now carries `ground_supported` and a note:

| Recorded ground | Application says | Verdict |
|---|---|---|
| `prior_default` | `prior_default = 0` | **not borne out** |
| `insufficient_income` | debt-to-income 0.03, ceiling 0.60 | **not borne out** |
| `existing_obligations` | EMI 0 | **not borne out** |
| `low_credit_score` | score 780, cutoff 600 | **not borne out** |
| `no_land_title` | — | not testable from the form |
| `prior_default` | `prior_default = 1` | borne out |

**This does not change the gate and does not make a refusal unlawful.** A lender may hold
information the application does not carry, and whether a contradicted ground defeats a
refusal is a question for a grievance officer, not for an auditor. What it stops is the
certificate passing over in silence a ground the applicant's own file refutes.

---

## 5. What this exercise establishes, and what it does not

**Establishes.** The harms are real, documented, and current — a State threatening FIRs in
2024, a protest during the 2025 paddy season, an RBI penalty in 2025, and the RBI's own
working group on tenant farmers. Where the system has an encoded provision, it reaches
the right answer on the reported facts, including the temporal distinction between
otherwise identical conduct.

**Does not establish.** Eight reconstructed cases are not a field trial. The fact patterns
were assembled by the same person who wrote the rules, from press reporting rather than
from loan files, and the parameters not stated in the reporting were chosen. What they
demonstrate is that the system is aimed at harms that exist, not that it would perform at
this rate on real decision records.

**And the honest headline:** two of eight documented harms are not addressed at all; one
of them — the procedural barrier — points at a limit of the whole approach rather than a
missing instrument; and a lender determined to refuse unlawfully can defeat the gate by
recording a permitted ground, which no amount of rule encoding can fix.
