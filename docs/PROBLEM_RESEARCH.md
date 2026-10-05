# The problem, in the government's own numbers

**KisanCert · SWE3004 Software Design and Development Project · Hariharan S · 22MIS0340**

Every figure in this document comes from a published Government of India source and is
reproducible from `data/real/`. Run `python3 -m src.data.real_sources` to print the
tables; run `python3 -m src.data.extract_real` to rebuild them from the source PDFs.

---

## 1. The scale of the thing

Agricultural credit in India is delivered mainly through the Kisan Credit Card. As at
31 December 2024 there were **7.72 crore operative KCC accounts carrying ₹10.05 lakh
crore** of outstanding credit, up from ₹4.26 lakh crore in March 2014.¹ The Economic
Survey 2024-25 puts the March 2024 position at 7.75 crore accounts and ₹9.81 lakh crore.²

Behind those accounts is a population the NSS 77th round measured directly: **93.09
million agricultural households**, 54.0% of India's 172.44 million rural households
[S1 Statement 1.1.1]. The Agriculture Census counts **146.45 million operational
holdings** over 157.82 million hectares [S2].

Both sources agree on the shape of that population, and the shape is the whole problem.
**86.07% of operational holdings are small or marginal — at or below two hectares** [S2],
and the NSS puts 70.4% of agricultural households below one hectare alone.

---

## 2. What the law gives these farmers

The regulation is not vague, and it is not silent about smallholders. It names them.

| Entitlement | Instrument | Figure |
|---|---|---|
| Priority-sector classification of farm credit to an individual farmer, no per-borrower ceiling | PSL Directions 2025, para 9.1(A), item (v) for KCC loans | — |
| Sub-target for small and marginal farmers within the 18% agriculture target | PSL Directions 2025 | **10% of ANBC** |
| Small and marginal farmer definition | PSL Directions 2025, para 9.4 | **≤ 2 hectares**; landless tenant farmers, oral lessees and share croppers included with no land test |
| Collateral-free agricultural loans | RBI/2024-2025/96, from 01-01-2025 | **₹2,00,000** per borrower |
| KCC eligibility | Master Circular RBI/2018-19/10, Annex para 4 | Owner cultivators **and** tenant farmers, oral lessees, share croppers, SHG and JLG members |
| Concessional interest | MISS FY 2025-26, RBI/2025-26/193 | **7%** up to ₹3,00,000; **4%** effective with the 3% prompt-repayment incentive |
| No credit-score-based refusal of farm loans | Karnataka Finance Dept letter to SLBC; Government of Maharashtra direction, June 2024 | State advisories |

Three of these matter more than the rest, because they are the ones a thin credit file
cannot defeat:

- **Lack of land title is not a lawful ground of refusal.** Para 4 of the KCC Master
  Circular extends eligibility to tenant farmers, oral lessees and share croppers by
  name. A refusal recorded as `no_land_title` against an applicant in one of those
  categories is refusing on a ground the scheme was written to remove.
- **Loans up to ₹2,00,000 carry no collateral requirement.** Demanding security below
  that ceiling is a breach whether or not the loan is sanctioned.
- **Small and marginal farmers have a dedicated 10% sub-target.** The regulation does
  not merely permit lending to them; it requires banks to reach them.

---

## 3. The gap, measured

This is the finding the whole project rests on, and it is a single published table.

**NSS 77th round, Statement 5.8 — where agricultural households' outstanding credit
actually comes from, by size of holding:**

| Size class (ha) | Institutional | Non-institutional | Of which, moneylenders | Mean outstanding loan |
|---|---:|---:|---:|---:|
| **< 0.01** | **28.0%** | **71.8%** | **56.0%** | ₹26,883 |
| 0.01 – 0.40 | 62.5% | 37.6% | 21.1% | ₹33,220 |
| 0.40 – 1.00 | 64.0% | 35.8% | 22.9% | ₹51,933 |
| 1.01 – 2.00 | 70.8% | 29.2% | 20.3% | ₹94,498 |
| 2.01 – 4.00 | 73.0% | 27.0% | 19.9% | ₹1,75,009 |
| **4.01 – 10.00** | **80.5%** | **19.5%** | **14.4%** | ₹3,26,766 |
| All sizes | 69.6% | 30.7% | 20.5% | ₹74,121 |

Read the first and second-to-last rows together. **The households the regulation
protects most explicitly get the least of their credit from the formal system.** A
household possessing under a hundredth of a hectare — which is to say a landless
cultivator, exactly the category KCC para 4 covers by name — takes **28%** of its credit
from institutions and **50.3% from professional moneylenders alone**. A household with
four to ten hectares takes **80.5%** from institutions.

The gradient is monotone across every class up to 10 hectares. It is not noise, and it
is not a small effect: it is a **52-point spread in access to formal credit**, running
in exactly the opposite direction to the 10% small-and-marginal sub-target.

Two more numbers from the same survey fill the picture in:

- **50.2% of agricultural households are indebted**, with a mean outstanding loan of
  **₹74,121** [S1 Statement 5.7]. Indebtedness rises with holding size (38.5% for the
  smallest class, 81.4% for the largest) — the smallest holders borrow *less*, not more,
  which is what constrained access looks like rather than reckless borrowing.
- **Mean monthly income of an agricultural household is ₹10,218**, of which only ₹3,798
  is net receipt from crop production [S1 Statement 5.1A]. In the 0.01–0.40 ha class the
  total is **₹7,522 a month**. These are households for whom the difference between 7%
  and a moneylender's rate is not a rounding error.

And the tenancy data says who these households are: **13.9% of rural households leased
in land** in July–December 2018, averaging 0.481 ha [S1 Statement 2.5]. Of leased area,
**24.0% was on a share-of-produce basis** and **16.5% under no specified terms from
relatives** [S1 Statement 2.6] — the survey's own term for the latter is a *non-recorded*,
that is oral, lease. Share croppers and oral lessees are not an edge case in Indian
agriculture. They are roughly a quarter of all tenancy, and they are the people least
able to produce a land record to a lender.

---

## 4. Why the gap persists

The rules are clear and the exclusion is measured. So the gap is not a drafting problem.

Two things keep it open.

**Underwriting has been automated.** A decision that once involved a branch officer
reading a file is now produced by a statistical model trained on historical repayment
data. Such a model learns, correctly as a matter of statistics, that thin credit files
default more often. It then applies that pattern to the exact population the regulation
protects *because* their files are thin. The model is not malfunctioning. It is doing
what it was trained to do, on a population the law says must be treated differently.

**Nothing checks the ground.** A refusal is recorded with an adverse-action reason code.
Nobody tests that code against the provision that governs it. `no_land_title` against a
share cropper is, on its face, a refusal on a ground the KCC Master Circular removed in
2018 — but no system in the loop asks the question, so the refusal is issued, and the
farmer has no document naming what was breached.

That is the gap this project addresses: **not the rule, and not the model, but the
absence of anything between the model's output and the farmer that tests the ground of a
refusal against the law in force on the day it was made.**

---

## 5. Why existing software does not close it

Four kinds of system are adjacent to this problem and none of them does it.

| What exists | What it produces | What it does not do |
|---|---|---|
| KCC credit-scoring models | A default probability | Never asks whether the refusal that follows is lawful |
| Adverse-action explainers (SHAP, partial dependence) | A ranked statistical attribution | Names a *feature*, not a provision; cannot stop the refusal |
| Rules-as-code / law-as-logic (British Nationality Act 1986; OpenFisca) | An entitlement computed from facts a person supplies | Does not sit in judgment over a third party's automated decision |
| Statutory loan-compliance engines (US 7,752,124) | An internal compliance report on loan *terms* | No model decision as input; nothing the affected person can carry elsewhere |

The missing capability is specific: take the ground the lender recorded, test it against
the provision in force on the decision date, stop the refusal before issuance where the
ground is impermissible, and hand the farmer a record they can verify without the
lender's cooperation.

---

## 6. What data exists, and the one thing that does not

This is the part a reviewer should press on, so it is stated plainly.

**What is real and is used here:**

| Source | What it supplies | Size |
|---|---|---|
| **NSS 77th round (NSO, MoSPI, 2019)** [S1] | State, landholding, farmer category, loan amount, income, tenancy, and the access gradient in §3 | **58,035 households** surveyed |
| **Agriculture Census 2015-16 (DAC&FW)** [S2] | Independent cross-check on the landholding distribution at the 2-hectare PSL boundary | **146.45 million holdings** |
| **UCI Statlog German Credit** [S3] | Real credit files with observed repayment outcomes, used to benchmark the risk model | **1,000 records** |

**What does not exist anywhere in public:** a loan-level dataset recording an Indian
lender's **decision** on an agricultural credit application **together with the
adverse-action reason code** it recorded for a refusal. That record is precisely the
input this system audits. No amount of searching produces it; it sits inside lenders'
origination systems and is not published, in India or anywhere else.

The consequence is honest and unavoidable: three fields in the evaluation corpus are
modelled rather than observed — `credit_score`, `bank_decision` and `deny_reason_code`.
Everything else is drawn from S1 and S2.

The modelling is not left unconstrained. The credit score is latent, and **its
distribution per size class is fitted so that the share of applicants who obtain credit
reproduces the institutional share NSS Statement 5.8 actually measured for that class.**
The score is invented; the rate of access it produces is real, and Part E of the
evaluation harness reports how closely it matches — currently within **0.94 percentage
points** on access and **0.57 points** on the size-class distribution, with the corpus
landing at 87.95% small-and-marginal against the Agriculture Census figure of 86.07%
derived from an entirely separate enumeration.

Getting past this limitation is a data-access problem, not an engineering one. It needs
anonymised decision records through a lead bank or a NABARD arrangement, and that is the
step from TRL 4 to TRL 5.

---

## 7. What this means for the design

The research leads to four design commitments, each of which is visible in the code.

1. **The audited input is the ground the lender recorded, not a model attribution.**
   Reading the ground off a model's largest SHAP contribution is a convenience, and the
   evaluation prices it: even in a corpus constructed favourably to the fallback, the
   inferred ground is wrong in **one refusal in four**. Any outcome derived that way is
   marked `ground_inferred` on the certificate.

2. **The law is applied as it stood on the decision date.** The collateral-free ceiling
   was ₹1,00,000 from June 2010, ₹1,60,000 from February 2019, ₹2,00,000 from January
   2025. A ₹1,80,000 collateral demand is lawful judged as at June 2024 and a breach
   judged as at September 2026. A compliance record that cannot say which version it
   applied cannot be re-checked later.

3. **The gate is one-directional.** It can stop a refusal; it can never create one.
   Priority-sector classification is not an unconditional right to be lent to, and a
   refusal on a ground the rules permit must stand. A compliance auditor that can leave
   an applicant worse off than the lender did is not a compliance auditor.

4. **The output is verifiable without the lender.** A farmer at a grievance desk has no
   access to the bank's model, its training data or its rule base. The certificate is
   hash-chained and signed so that it can be checked with nothing but the record itself
   and a 32-byte public key.

---

## Sources

**S1** NSS Report No. 587, *Situation Assessment of Agricultural Households and Land and
Livestock Holdings of Households in Rural India, 2019*. National Statistical Office,
Ministry of Statistics and Programme Implementation, Government of India, September 2021.
NSS 77th round, January–December 2019; 58,035 households (visit 1), 56,894 (visit 2).

**S2** *Agriculture Census 2015-16 (Phase-I), All India Report on Number and Area of
Operational Holdings*. Agriculture Census Division, Department of Agriculture,
Co-operation & Farmers Welfare, Ministry of Agriculture & Farmers Welfare, 2019.

**S3** Hofmann, H. *Statlog (German Credit Data)*. UCI Machine Learning Repository.
DOI [10.24432/C5NC77](https://doi.org/10.24432/C5NC77).

¹ Press Information Bureau, *Operative Kisan Credit Card (KCC) amount crosses ₹10 Lakh
Crore benefiting 7.72 Crore Farmers*, Ministry of Finance, 2025.

² Press Information Bureau, *7.75 crore Kisan Credit Cards operational as of March 2024:
Economic Survey 2024-25*.

Regulatory instruments are listed in full, with circular numbers and validity windows, in
[`src/rules/kcc_psl.pl`](../src/rules/kcc_psl.pl) and in the README.
Per-table provenance for every figure above is in
[`data/real/SOURCES.md`](../data/real/SOURCES.md).
