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
the number off RBI's Master Directions page (id 12799). It was **not** re-opened when the
correction was made, because `rbi.org.in` was not reachable from the build environment, so
the number rests on that earlier reading; check it against the page before it goes into a
patent specification.

Only the number was wrong. The title, the circular number `RBI/FIDD/2024-25/128`, the
date, the effective date and paragraphs 9.1(A)(v) and 9.4 were unaffected. No registry
date changed.

---

## What was not verified

Honesty about the edges of this check:

- **KA-ADV and MH-ADV**, the Karnataka and Maharashtra credit-score advisories, are
  carried as `date_approximate` in the registry and were not obtained in original. That
  marking is already on every certificate that cites them.
- **KCC-D26**, the RBI (Kisan Credit Card) Directions 2026, takes effect 01-01-2027. Its
  clause id is `KCC-D26/eligibility` rather than a paragraph number, precisely because the
  paragraph has not been verified.
- **PSL-16 and PSL-20** were verified as to identity and effective date, not paragraph by
  paragraph. They govern only historical decisions.
- **KCC-MC para 12.2** (margin and security) is registered but carries no
  predicate-level detail.

Every one of these is already marked in the registry by `source_status`, which is carried
onto the certificate. The system does not claim more precision than it has.
