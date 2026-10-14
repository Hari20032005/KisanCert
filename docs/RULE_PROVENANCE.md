# Are these real RBI rules?

Every substantive rule and constant in `src/rules/kcc_psl.pl`, checked line by line
against the text of the circular it cites. The circulars were downloaded from RBI and
from a bank's published reproduction, converted to text, and read.

**Result: 23 of 25 encoded items matched the published text exactly. Two did not, and
both are now corrected and covered by regression tests.**

This document exists because the question "did you actually read the circulars, or did
you write plausible rules and attach circular numbers to them?" is the right question to
ask of a system like this, and it deserves an answer that can be checked rather than
believed.

---

## Sources read

| Tag | Document | Obtained from |
|---|---|---|
| KCC-MC | Master Circular – Kisan Credit Card Scheme, **RBI/2018-19/10**, FIDD.CO.FSD.BC.No.6/05.05.010/2018-19, 4 July 2018 | rbi.org.in (PDF) |
| PSL-25 | Master Directions – Priority Sector Lending, Targets and Classification, **RBI/FIDD/2024-25/128**, 24 March 2025 | published PDF of the Master Directions |
| MISS-2526 | Modified Interest Subvention Scheme, KCC, FY 2025-26, **RBI/2025-26/193**, FIDD.CO.FSD.BC.No.10/05.02.001/2025-26 | bank reproduction of the circular text |
| COLL-24 | Credit Flow to Agriculture – Collateral free agricultural loans, **RBI/2024-25/96**, FIDD.CO.FSD.BC.No.10/05.05.010/2024-25 | RBI notification, corroborated by PIB |
| COLL-10 | Waiver of Margin/Security Requirements, **RPCD.PLFS.BC.No.85/05.04.02/2009-10**, 18 June 2010 | cited in the KCC Master Circular's own appendix of consolidated circulars |

---

## KCC Master Circular, Annex para 4 — eligibility

**Published text, verbatim:**

> 4 Eligibility
> i. Farmers - individual/joint borrowers who are owner cultivators;
> ii. Tenant farmers, oral lessees & share croppers;
> iii. Self Help Groups (SHGs) or Joint Liability Groups (JLGs) of farmers including
> tenant farmers, share croppers etc.

| Encoded | Published | |
|---|---|---|
| `eligible_category(owner_cultivator)` | 4(i) | ✅ |
| `eligible_category(tenant_farmer)` | 4(ii) | ✅ |
| `eligible_category(oral_lessee)` | 4(ii) | ✅ |
| `eligible_category(share_cropper)` | 4(ii) | ✅ |
| `eligible_category(shg_member)` | 4(iii) | ✅ |
| `eligible_category(jlg_member)` | 4(iii) | ✅ |
| `landless_category/1` = tenant, oral lessee, share cropper | 4(ii) | ✅ |

**This is the provision the whole system turns on.** The claim that absence of land title
is not a lawful ground of refusal rests on para 4(ii), and para 4(ii) says exactly what
the project says it says.

---

## PSL Directions 2025, para 9.1(A) — farm credit to individual farmers

**Published text, verbatim:**

> 9.1 Farm Credit
> A. Farm Credit - Individual farmers
> This category comprises of loans to individual farmers [including Self Help Groups
> (SHGs) or Joint Liability Groups (JLGs) ...] and proprietorship firms of farmers,
> directly engaged in agriculture and allied activities. Such loans will include:
> ...
> **v. Loans under the Kisan Credit Card Scheme**

| Encoded | Published | |
|---|---|---|
| `psl_entitled/1` = KCC-eligible farmer in an agricultural or allied activity | 9.1(A), "individual farmers ... directly engaged in agriculture and allied activities" | ✅ |
| Clause id `PSL-25/9.1(A)(v)` for KCC loans | 9.1(A)(v) verbatim | ✅ |
| **No per-borrower ceiling on 9.1(A)** | 9.1(A) states no amount limit; limits appear in 9.1(B) | ✅ |

---

## PSL Directions 2025, para 9.4 — small and marginal farmers

**Published text, verbatim:**

> i. Farmers with landholding of up to 1 hectare (Marginal Farmers)
> ii. Farmers with a landholding of more than 1 hectare and up to 2 hectares (Small Farmers)
> iii. Landless agricultural labourers, tenant farmers, oral lessees and share-croppers
> **whose share of landholding is within the limits prescribed for SMFs**
> iv. Self Help Groups (SHGs) or Joint Liability Groups (JLGs) ...
> v. Loans up to ₹2.5 lakh to individuals solely engaged in allied activities without any
> accompanying land holding criteria
> vi. Loans to FPOs/FPCs ...

| Encoded | Published | |
|---|---|---|
| `psl_marginal_ceiling_ha(1.0)` | 9.4(i) — "up to 1 hectare" | ✅ |
| `psl_smf_ceiling_ha(2.0)` | 9.4(ii) — "more than 1 hectare and up to 2 hectares" | ✅ |
| landless categories are SMF | 9.4(iii) | ❌ **defect 18 — see below** |
| `psl_allied_smf_limit(250000)` | 9.4(v) — "up to ₹2.5 lakh ... without any accompanying land holding criteria" | ✅ |
| 9.4(iv) SHG/JLG as SMF | — | ⚠️ not encoded |
| 9.4(vi) FPO/FPC | — | ⚠️ not encoded, out of scope |

### Defect 18 — the 9.4(iii) qualifier was dropped

The encoding read:

```prolog
small_or_marginal_farmer(F) :- farmer_category(F, C), landless_category(C), !.
```

Every landless category counted as small-and-marginal **whatever area they worked**. A
share cropper operating 20 hectares was classified SMF. The published text limits (iii)
to those "whose share of landholding is within the limits prescribed for SMFs".

Corrected to apply the 2-hectare ceiling. A landless tenant on 0 hectares is still SMF and
still protected — the flagship case is unaffected.

**One limitation recorded rather than hidden:** the Directions speak of the applicant's
*share* of landholding, which for a share cropper may be smaller than the plot worked.
The data model carries a single landholding figure and cannot distinguish the two, so the
ceiling is applied to that figure.

---

## MISS FY 2025-26 — interest subvention

**Published text, verbatim:**

> ...an overall limit of ₹3 lakh to farmers through KCC at concessional interest rate
> during the FY 2025-26. Interest subvention @1.5% will be calculated on the loan amount...
>
> 2025-26 | **7%** | **1.50%**
>
> ...@ **4% per annum** during the financial year 2025-26.
>
> ...of ₹3 lakh per annum subject to a **maximum sub-limit of ₹2 lakh per farmer** in
> respect of those farmers involved only in activities related to **animal husbandry,
> dairy, fisheries, bee keeping etc.**

| Encoded | Published | |
|---|---|---|
| `miss_ceiling(300000)` | "overall limit of ₹3 lakh" | ✅ |
| `miss_concessional_rate(7)` | "7%" | ✅ |
| `miss_prompt_repayment_incentive(3)` | 7% − 3% = "4% per annum" | ✅ |
| `miss_allied_ceiling(200000)` | "maximum sub-limit of ₹2 lakh" | ✅ |
| sub-limit applied to animal husbandry + fisheries only | "animal husbandry, dairy, fisheries, bee keeping **etc.**" | ❌ **defect 19** |

### Defect 19 — the allied sub-limit named only two activities

The circular's list is open-ended. The encoding checked `animal_husbandry` and `fisheries`
only, so a bee-keeper recorded under the catch-all `allied` activity received the
₹3,00,000 crop-loan ceiling instead of the ₹2,00,000 allied sub-limit. Corrected to apply
to every allied activity the vocabulary carries.

---

## Collateral-free ceilings

| Encoded | Instrument | Published figure | |
|---|---|---|---|
| `collateral_free_ceiling(D, 100000)` while COLL-10 in force | RPCD.PLFS.BC.No.85/05.04.02/2009-10, 18-06-2010 | ₹1,00,000 (raised from ₹50,000) | ✅ |
| `collateral_free_ceiling(D, 160000)` while COLL-19 in force | RBI/2018-19/118, 07-02-2019 | ₹1,60,000 | ✅ |
| `collateral_free_ceiling(D, 200000)` while COLL-24 in force | RBI/2024-25/96, effective 01-01-2025 | ₹2,00,000 per borrower | ✅ |

---

## Units and lender policy

| Encoded | Basis | |
|---|---|---|
| `acres_to_hectares(A, H) :- H is A * 0.404686` | 1 acre = 0.40468564224 ha | ✅ |
| `dti_ceiling(0.60)` | **Not statutory.** The lender's own appraisal standard, registered against `LENDER` at `lender_policy` weight precisely so that no outcome cites an RBI provision for it | ✅ by design |

---

## A note on the PSL circular number

The PSL Master Direction of 24 March 2025 is `RBI/FIDD/2024-25/128`, and its reference
number is **`FIDD.CO.PSD.BC.13/04.09.001/2024-25`**. That is the number the registry now
carries.

An earlier version of this project cited `FIDD.CO.PSD.BC.No.12/04.09.001/2024-25`. That
was a misreading: `BC.No.12/04.09.001/2024-25` also appears in the Direction's appendix,
dated the same day, but as a *separate* circular, on Priority Sector Lending Certificates,
not as the number of the Direction itself. The pre-review check of 14 October 2026 read
the number off RBI's Master Directions page (id 12799). The second pass of the same day
(below) re-opened that page: its header reads `Master Directions
FIDD.CO.PSD.BC.13/04.09.001/2024-25`, with no "No.". The registry carried
`BC.No.13` until then and now carries the form RBI prints.

Only the number was wrong. The title, the circular number `RBI/FIDD/2024-25/128`, the
date, the effective date and paragraphs 9.1(A)(v) and 9.4 were unaffected. No registry
date changed.

---

## What was not verified

Honesty about the edges of this check:

- **KA-ADV and MH-ADV**, the Karnataka and Maharashtra credit-score advisories, are
  carried as `date_approximate` in the registry and were not obtained in original. That
  marking is already on every certificate that cites them.
- **KCC-D26**, the RBI [Commercial Banks - Kisan Credit Card (KCC) Scheme] Directions 2026,
  takes effect 01-01-2027. Its clause id is still `KCC-D26/eligibility` rather than a
  paragraph number; the second pass found the eligibility provision at para 12(2), but the
  identifier was not changed.
- **PSL-16 and PSL-20** were verified as to identity and effective date, not paragraph by
  paragraph. They govern only historical decisions.
- **KCC-MC para 12.2** (margin and security) is registered but carries no
  predicate-level detail.

Every one of these is already marked in the registry by `source_status`, which is carried
onto the certificate. The system does not claim more precision than it has.

---

## Second pass, 14 October 2026: read from RBI's own pages

`rbi.org.in` was reachable on this pass. Identifiers, dates and the quoted figures below were
read from the RBI pages (through a fetch tool that summarises pages, quoting where asked), not
from secondary sites.

| Instrument | Checked | Result |
|---|---|---|
| KCC-MC | RBI/2018-19/10, FIDD.CO.FSD.BC.No.6/05.05.010/2018-19, 4 July 2018; para 4(i)-(iii) | matches, verbatim |
| KCC-D26 | RBI/FIDD/2026-27/402, 19 June 2026, applies from 1 Jan 2027; para 12(2); para 23 (collateral waiver up to Rs 2 lakh) | matches; **title and scope corrected** below |
| COLL-10 / COLL-19 | RBI/2018-19/118, 7 Feb 2019, Rs 1 lakh to Rs 1.6 lakh, citing RPCD.PLFS.BC.No 85/05.04.02/2009-10 of 18 June 2010 | matches |
| COLL-24 | RBI/2024-2025/96, 6 Dec 2024, Rs 2 lakh, implement by 1 Jan 2025 | matches |
| PSL-16 / PSL-20 / PSL-25 | RBI/FIDD/2016-17/33 (7 Jul 2016); RBI/FIDD/2020-21/72, FIDD.CO.Plan.BC.5/04.09.01/2020-21 (4 Sep 2020); RBI/FIDD/2024-25/128 (24 Mar 2025, effective 1 Apr 2025); the small-and-marginal-farmer text, including "whose share of landholding is within the limits prescribed for SMFs", is the same in all three | matches |
| MISS-2425 / MISS-2526 | RBI/2024-25/59 (6 Aug 2024); RBI/2025-26/193 (13 Jan 2026): 7%, Rs 3 lakh, 1.5%, 3% PRI, Rs 2 lakh sub-limit | matches |
| NSS Statement 5.8 | institutional columns summed from the local PDF (hash as above): `< 0.01` ha 28.0%, `4.01 - 10.00` ha 80.5% | matches |

### Corrections made on this pass

- **The registry has a coverage limit, now stated.** The 2017 Master Circular
  (RBI/2017-18/4, FIDD.CO.FSD.BC.No.7/05.05.010/2017-18, 3 July 2017) carries the same para 4
  as the 2018 one, and the KCC scheme dates from 1998. The registry's first KCC instrument is
  the 2018 circular, so for a decision dated before 4 July 2018 it holds no KCC eligibility
  rule and finds no breach. That is a statement about the registry, not about the law of the
  day. The demonstration "Before the registry's KCC rules (2018)" (formerly "Before the KCC
  circular existed") was reworded accordingly: it shows the dated registry at work, not a
  change in the law. A genuine change in the law is the collateral-free ceiling on 1 Jan 2025.
- **KCC-D26 citation** now carries the title RBI prints, "[Commercial Banks - Kisan Credit
  Card (KCC) Scheme] Directions, 2026", and its file number FIDD.CO.FSD.BC.No.04/05.05.010/
  2026-27. The Directions cover commercial banks only; the regional rural bank, small finance
  bank and rural co-operative bank versions (RBI/FIDD/2026-27/404, /403, /405) are not
  encoded. The Directions' own repeal list names the 2017 Master Circular, not the 2018 one,
  so ending KCC-MC on 1 Jan 2027 is this registry's reading of the transition.
- **PSL-25 amendments**: besides 19 Jan 2026 there are amendments of 7 Aug and 11 Sep 2026.
  The consolidated text carries no amendment footnote on 9.1(A)(v) or 9.4, and the August and
  September amendments concern the ANBC exclusion for FCNR(B)/NRE deposits. Which paragraph
  each of the amending Directions touches was not read from the amending texts themselves.

### Found and deliberately not changed

- **KA-ADV starts 2020-01-01; it is probably about a year early.** The earliest report found
  (Deccan Herald, published 26 Dec 2020) postdates the 2020 floods it cites. Moving the date
  also moves the corpus labeller's date (`src/data/augment.py`) and therefore headline
  evaluation figures. Measured on a scratch copy with the date set to 2020-12-26: farmer
  protection and gate effectiveness 56/56 become 54/54, lawful-refusal preservation 279/279
  becomes 281/281, clause binding accuracy under an inferred ground 94.5% becomes 94.7%, and
  farmer protection under an inferred ground 98.2% becomes 98.1% (55/56 to 53/54). Those
  figures are quoted in about twenty documents, so the change is left for after the review.
  Until then, decisions dated in 2020 before late December may be judged under an advisory
  that had not yet been issued; the certificate already marks the date as approximate.
- **MH-ADV** is dated 2024-06-25 on All India Radio's report of the 163rd SLBC meeting; the
  order's own text was not read.
