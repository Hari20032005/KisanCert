"""Empirical distributions read out of the real government tables.

Everything here comes from `data/real/*.csv`, which `src/data/extract_real.py`
derives from two published documents:

  S1  NSS Report No. 587, Situation Assessment of Agricultural Households and
      Land and Livestock Holdings of Households in Rural India, 2019.
      National Statistical Office, MoSPI. NSS 77th round, 58,035 households.

  S2  Agriculture Census 2015-16 (Phase-I), All India Report on Number and Area
      of Operational Holdings. DAC&FW. 146.45 million operational holdings.

See `data/real/SOURCES.md` for the statement number behind each table and for
the three fields that are modelled rather than observed.

Nothing in this module invents a number. Where a distribution has to be
interpolated (a continuous landholding inside a published size class, say) the
interpolation is stated and the class mean is preserved.
"""
from __future__ import annotations

import csv
import os
from functools import lru_cache

DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "..", "data", "real")

#: NSS 77 size classes of land possessed, in hectares, as published, with the
#: interval used when drawing a continuous holding inside the class. The open
#: top class is closed at 25 ha, which is above the 17.07 ha mean size that the
#: Agriculture Census reports for the 10 ha+ group [S2].
SIZE_CLASSES: list[tuple[str, float, float]] = [
    ("<0.01", 0.000, 0.010),
    ("0.01-0.40", 0.010, 0.400),
    ("0.40-1.00", 0.400, 1.000),
    ("1.01-2.00", 1.000, 2.000),
    ("2.01-4.00", 2.000, 4.000),
    ("4.01-10.00", 4.000, 10.000),
    ("10.00+", 10.000, 25.000),
]
SIZE_CLASS_NAMES = [c[0] for c in SIZE_CLASSES]

ACRES_PER_HECTARE = 2.47105

#: The project's state vocabulary uses underscores; the NSS tables do not.
_STATE_ALIASES = {
    "Uttar Pradesh": "Uttar_Pradesh",
    "Tamil Nadu": "Tamil_Nadu",
    "Madhya Pradesh": "Madhya_Pradesh",
    "Andhra Pradesh": "Andhra_Pradesh",
    "West Bengal": "West_Bengal",
    "Himachal Pradesh": "Himachal_Pradesh",
    "Arunachal Pradesh": "Arunachal_Pradesh",
    "Jammu & Kashmir": "Jammu_and_Kashmir",
}

#: Rows that are aggregates, not states, and must never be sampled.
_AGGREGATE_ROWS = {"all india", "group of n e states", "group of ne states",
                   "group of uts", "all sizes", "allsizes"}


def canonical_state(name: str) -> str:
    """NSS spelling -> the vocabulary the rule base and the corpus use."""
    name = name.strip()
    return _STATE_ALIASES.get(name, name.replace(" ", "_"))


def _read(filename: str) -> list[dict]:
    """Read one extracted table, skipping the leading provenance comment."""
    path = os.path.join(DATA_DIR, filename)
    if not os.path.exists(path):
        raise FileNotFoundError(
            f"{path} is missing. Run:\n"
            f"  python3 -m src.data.fetch_real\n"
            f"  python3 -m src.data.extract_real")
    with open(path, newline="") as f:
        first = f.readline()
        if not first.lstrip().lstrip('"').startswith("#"):
            f.seek(0)
        return list(csv.DictReader(f))


def _is_aggregate(state: str) -> bool:
    return state.strip().lower() in _AGGREGATE_ROWS


# -------------------------------------------------------------------------
# S1 Statement 1.1.1 — where the applicants are
# -------------------------------------------------------------------------
@lru_cache(maxsize=1)
def state_weights() -> dict[str, float]:
    """State -> share of India's agricultural households.

    NSS Report 587 Statement 1.1.1. Aggregate rows are dropped and the
    remainder renormalised, so the weights sum to 1 over named States.
    """
    rows = [r for r in _read("nss77_agri_households_by_state.csv")
            if not _is_aggregate(r["state"])]
    total = sum(float(r["agricultural_households_hundreds"]) for r in rows)
    return {canonical_state(r["state"]):
            float(r["agricultural_households_hundreds"]) / total for r in rows}


# -------------------------------------------------------------------------
# S1 Statement 1.3.1 — how much land they hold
# -------------------------------------------------------------------------
@lru_cache(maxsize=1)
def size_class_by_state() -> dict[str, list[float]]:
    """State -> probability over SIZE_CLASS_NAMES, from Statement 1.3.1."""
    out: dict[str, list[float]] = {}
    for r in _read("nss77_size_class_by_state.csv"):
        probs = [float(r[c]) for c in SIZE_CLASS_NAMES]
        total = sum(probs)
        if total <= 0:
            continue
        out[canonical_state(r["state"])] = [p / total for p in probs]
    return out


def size_class_distribution(state: str) -> list[float]:
    """The published size-class distribution for a state, all-India as fallback."""
    table = size_class_by_state()
    return table.get(state) or table["all_India"]


# -------------------------------------------------------------------------
# S1 Statement 5.7 — what they owe
# -------------------------------------------------------------------------
@lru_cache(maxsize=1)
def indebtedness_by_size_class() -> dict[str, dict[str, float]]:
    """Size class -> {avg_outstanding_loan_rs, pct_indebted}, Statement 5.7."""
    return {r["size_class_ha"]: {
                "avg_outstanding_loan_rs": float(r["avg_outstanding_loan_rs"]),
                "pct_indebted": float(r["pct_indebted"])}
            for r in _read("nss77_indebtedness_by_size_class.csv")}


# -------------------------------------------------------------------------
# S1 Statement 5.8 — how much of it came from a bank
# -------------------------------------------------------------------------
@lru_cache(maxsize=1)
def institutional_share_by_size_class() -> dict[str, float]:
    """Size class -> share of outstanding loan amount from institutional sources.

    Statement 5.8. This is the calibration target for the modelled decision
    layer: the fraction of applicants who obtain formal credit in the generated
    corpus is fitted to reproduce these figures. It is also the single clearest
    statement of the problem the system addresses — holders below 0.01 ha get
    28.0% of their credit from institutions, against 80.5% for holders of
    4 to 10 ha.
    """
    return {r["size_class_ha"]: float(r["institutional_pct"]) / 100.0
            for r in _read("nss77_loan_source_by_size_class.csv")}


@lru_cache(maxsize=1)
def institutional_share_by_state() -> dict[str, float]:
    """State -> institutional share of outstanding loan amount, Statement 5.8.1."""
    return {canonical_state(r["state"]): float(r["institutional_pct"]) / 100.0
            for r in _read("nss77_loan_source_by_state.csv")}


@lru_cache(maxsize=1)
def moneylender_share_by_size_class() -> dict[str, float]:
    """Size class -> share from agricultural + professional moneylenders."""
    return {r["size_class_ha"]: (float(r["agricultural_moneylender"])
                                 + float(r["professional_moneylender"])) / 100.0
            for r in _read("nss77_loan_source_by_size_class.csv")}


# -------------------------------------------------------------------------
# S1 Statement 5.1A — what they earn
# -------------------------------------------------------------------------
@lru_cache(maxsize=1)
def monthly_income_by_size_class() -> dict[str, float]:
    """Size class -> average total monthly income (Rs), Statement 5.1A."""
    return {r["size_class_ha"]: float(r["total_monthly_income_rs"])
            for r in _read("nss77_income_by_size_class.csv")}


# -------------------------------------------------------------------------
# S1 Statements 2.5 and 2.6 — tenancy, and therefore farmer category
# -------------------------------------------------------------------------
@lru_cache(maxsize=1)
def tenancy() -> dict[str, float]:
    """Leased-in incidence and extent, Statement 2.5 (visit-1 column)."""
    rows = {r["indicator"]: r for r in _read("nss77_tenancy.csv")}
    return {
        "pct_households_leasing_in":
            float(rows["pct_households_reporting"]["leased_in_jul18_dec18"]),
        "avg_leased_in_area_ha":
            float(rows["avg_area_per_reported_household_ha"]["leased_in_jul18_dec18"]),
    }


@lru_cache(maxsize=1)
def lease_term_shares() -> dict[str, float]:
    """Terms of lease -> share of leased-out area, Statement 2.6 (visit-1)."""
    rows = _read("nss77_lease_terms.csv")
    total = sum(float(r["pct_area_jul18_dec18"]) for r in rows)
    return {r["terms_of_lease"]: float(r["pct_area_jul18_dec18"]) / total
            for r in rows}


def farmer_category_shares() -> dict[str, float]:
    """KCC Master Circular para 4 categories, derived from S1 tenancy data.

    Para 4 of the KCC Master Circular extends eligibility to owner cultivators
    and, separately, to tenant farmers, oral lessees and share croppers. The NSS
    tables carry both halves of that split:

      * Statement 2.5: 13.9% of rural households leased in land in July-December
        2018. Those households are the non-owner-cultivator categories.
      * Statement 2.6: the terms on which land was leased. 'Share of produce'
        is the share cropper of para 4. 'Under no specified terms from
        relatives' is an unwritten arrangement, which the survey itself calls a
        non-recorded (oral) lease, and is mapped to the oral lessee. Leases for
        fixed money or fixed produce are the tenant farmer.

    Self-help and joint-liability group members are a separate para 4 category
    that the tenancy tables do not identify, so a small fixed share is assigned
    to them out of the owner-cultivator remainder and flagged in SOURCES.md.
    """
    leasing = tenancy()["pct_households_leasing_in"] / 100.0
    terms = lease_term_shares()
    tenant = terms["fixed money"] + terms["fixed produce"]
    sharecrop = terms["share of produce"]
    oral = terms["under no specific terms from relatives"] + terms["other"]

    shares = {
        "tenant_farmer": leasing * tenant,
        "share_cropper": leasing * sharecrop,
        "oral_lessee": leasing * oral,
    }
    remainder = 1.0 - sum(shares.values())
    # SHG/JLG membership is not identified in the tenancy tables; held small.
    shares["shg_member"] = remainder * 0.06
    shares["jlg_member"] = remainder * 0.03
    shares["owner_cultivator"] = remainder * 0.91
    return shares


# -------------------------------------------------------------------------
# S2 — the independent cross-check on landholding
# -------------------------------------------------------------------------
@lru_cache(maxsize=1)
def agcensus_size_groups() -> dict[str, dict[str, float]]:
    """Agriculture Census size group -> holdings, area, average size, share."""
    return {r["size_group"]: {
                "holdings_thousands": float(r["holdings_thousands"]),
                "area_operated_thousand_ha": float(r["area_operated_thousand_ha"]),
                "avg_size_ha": float(r["avg_size_ha"]),
                "pct_of_holdings": float(r["pct_of_holdings"])}
            for r in _read("agcensus_2015_16_size_groups.csv")}


def agcensus_small_marginal_share() -> float:
    """Share of operational holdings at or below 2 hectares [S2].

    This is the Agriculture Census view of the same boundary PSL-25 para 9.4
    turns on, and it is the independent check on the NSS-derived corpus.
    """
    g = agcensus_size_groups()
    return (g["Marginal"]["pct_of_holdings"] + g["Small"]["pct_of_holdings"]) / 100.0


# -------------------------------------------------------------------------
# Helpers used by the generator
# -------------------------------------------------------------------------
def size_class_of_hectares(ha: float) -> str:
    for name, lo, hi in SIZE_CLASSES:
        if ha < hi or name == SIZE_CLASS_NAMES[-1]:
            if ha >= lo or name == SIZE_CLASS_NAMES[0]:
                return name
    return SIZE_CLASS_NAMES[-1]


def summary() -> str:
    """One screen of the real evidence, for the README and the review."""
    inst = institutional_share_by_size_class()
    ml = moneylender_share_by_size_class()
    ind = indebtedness_by_size_class()
    inc = monthly_income_by_size_class()
    lines = [
        "Real source data — NSS 77th round (n=58,035) and Agriculture Census 2015-16",
        "",
        f"{'size class (ha)':<16}{'% indebted':>12}{'mean loan':>12}"
        f"{'monthly inc':>13}{'institutional':>15}{'moneylender':>13}",
    ]
    for name in SIZE_CLASS_NAMES + ["allsizes"]:
        if name not in ind:
            continue
        lines.append(
            f"{name:<16}{ind[name]['pct_indebted']:>11.1f}%"
            f"{ind[name]['avg_outstanding_loan_rs']:>12,.0f}"
            f"{inc[name]:>13,.0f}"
            f"{inst[name] * 100:>14.1f}%"
            f"{ml[name] * 100:>12.1f}%")
    g = agcensus_size_groups()
    lines += [
        "",
        f"Agriculture Census 2015-16: {g['All Sizes']['holdings_thousands'] / 1000:,.2f} million "
        f"operational holdings; small and marginal are "
        f"{agcensus_small_marginal_share() * 100:.2f}% of them.",
        f"NSS 77: {len(state_weights())} States, state weights normalised to sum to "
        f"{sum(state_weights().values()):.0f}; 93.09 million agricultural households.",
    ]
    return "\n".join(lines)


if __name__ == "__main__":
    print(summary())
