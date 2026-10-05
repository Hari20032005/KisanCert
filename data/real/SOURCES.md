# Real data sources

Every number in `data/real/*.csv` is extracted from a published Government of
India document by `src/data/extract_real.py`. Nothing here is transcribed by
hand, and nothing here is simulated. Re-run the extractor and the CSVs are
rebuilt from the PDFs.

```bash
python3 -m src.data.fetch_real      # download the two source PDFs (~72 MB)
python3 -m src.data.extract_real    # rebuild every CSV from them
```

The PDFs land in `data/real/raw/` and are gitignored; the extracted CSVs are
committed so the repository is usable without the download.

---

## S1 · NSS Report No. 587 (NSS 77th round)

**Situation Assessment of Agricultural Households and Land and Livestock
Holdings of Households in Rural India, 2019.**
National Statistical Office, Ministry of Statistics and Programme
Implementation, Government of India. Published September 2021.

- Survey period: 1 January – 31 December 2019, covering agricultural year 2018-19
- Sample: **58,035 households** in 5,940 first-stage units (visit 1);
  **56,894 households** in 5,894 first-stage units (visit 2)
- Coverage: rural India, all States and Union Territories
- Estimated population: 93.09 million agricultural households, 54.0% of
  172.44 million rural households
- `sha256 119bbf39626de4a58ec183cf2d327f6a9916116dbe3367570c0952d40f9dcd05`

| File | Source statement | What it gives |
|---|---|---|
| `nss77_agri_households_by_state.csv` | Statement 1.1.1 | Agricultural households by State — supplies the **state sampling weights** |
| `nss77_size_class_by_state.csv` | Statement 1.3.1 | Size-class distribution of agricultural households by State — supplies the **landholding distribution** |
| `nss77_income_by_size_class.csv` | Statement 5.1A | Average monthly income by source and size class — supplies **annual income** |
| `nss77_indebtedness_by_size_class.csv` | Statement 5.7 | Share indebted and average outstanding loan by size class — supplies **loan amount** |
| `nss77_loan_source_by_size_class.csv` | Statement 5.8 | Institutional vs non-institutional loan share by size class — the **calibration target** for access to formal credit |
| `nss77_loan_source_by_state.csv` | Statement 5.8.1 | The same by State |
| `nss77_tenancy.csv` | Statement 2.5 | Incidence and extent of leased-in land |
| `nss77_lease_terms.csv` | Statement 2.6 | Terms of lease — supplies the **farmer category** split |

## S2 · Agriculture Census 2015-16 (Phase-I)

**All India Report on Number and Area of Operational Holdings.**
Agriculture Census Division, Department of Agriculture, Co-operation & Farmers
Welfare, Ministry of Agriculture & Farmers Welfare, Government of India, 2019.

- **146.45 million** operational holdings over **157.82 million hectares**
- `sha256 fb01bcb922a38ef964a2ca2fddada5540426bf5b06317d931425ae8d699d6405`
- Mirrored in the FAO World Census of Agriculture 2020 collection, because
  `agcensus.nic.in` is frequently unreachable from outside India

| File | Source table | What it gives |
|---|---|---|
| `agcensus_2015_16_size_groups.csv` | Tables 1(a)-(c), 2015-16 column | Holdings, area and average size by size group — **independent cross-check** on the NSS landholding distribution |

The Agriculture Census size groups coincide exactly with the boundary PSL-25
para 9.4 turns on: *Marginal* is below 1 hectare and *Small* is 1 to 2
hectares. Small and marginal holdings together are **86.07%** of all operational
holdings, which the extractor asserts against the published figure of 86.08%.

## S3 · UCI Statlog (German Credit Data)

Hofmann, H. *Statlog (German Credit Data)*, UCI Machine Learning Repository,
DOI [10.24432/C5NC77](https://doi.org/10.24432/C5NC77).

- **1,000 real credit applications with observed good/bad outcomes**, 20 attributes
- Held in `data/raw/` (gitignored; see `.gitignore`)
- Used to train and score the credit-risk model as an **external benchmark on
  real repayment outcomes**, so the reported AUC is not measured on data the
  project generated

---

## What these sources do not supply

No public dataset anywhere records, at loan level, **the lender's decision on an
Indian agricultural credit application together with the adverse-action reason
code recorded for a refusal.** That is the input this system audits, and its
absence is the binding constraint on the evaluation, not an oversight.

Three fields are therefore modelled rather than sampled from a source, and they
are marked as such throughout:

| Field | Status | How it is constrained |
|---|---|---|
| `credit_score` | modelled | Latent. Its distribution per size class is **fitted so that the resulting share of applicants obtaining formal credit reproduces the institutional share NSS Statement 5.8 actually reports for that size class.** The score is unobserved; the access rate it produces is real. |
| `bank_decision` | modelled | Follows from the score and the prudential test, subject to the same calibration target. |
| `deny_reason_code` | modelled | Category mix set by hand; no published distribution of adverse-action reason codes for Indian agricultural credit exists. |

Everything else — state, landholding, farmer category, activity, loan amount,
income — is drawn from S1 and S2. `src/data/augment.py` records which source
each field came from, and `eval/evaluate.py` Part E reports how closely the
generated corpus reproduces the published marginals.
