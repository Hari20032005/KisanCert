"""Extract the real statistical tables KisanCert calibrates against.

Sources (both are Government of India publications, downloaded by
``src/data/fetch_real.py`` into ``data/real/raw/``):

  NSS-587   NSS Report No. 587, "Situation Assessment of Agricultural Households
            and Land and Livestock Holdings of Households in Rural India, 2019",
            National Statistical Office, MoSPI, September 2021. NSS 77th round,
            January-December 2019, 58,035 rural households in visit 1 and 56,894
            in visit 2.

  AGCEN-16  Agriculture Census 2015-16 (Phase-I), All India Report on Number and
            Area of Operational Holdings, Agriculture Census Division, DAC&FW,
            Ministry of Agriculture & Farmers Welfare, 2019. 146.45 million
            operational holdings.

The tables are parsed out of the published PDFs rather than transcribed, so the
numbers in ``data/real/*.csv`` can be re-derived from the source documents at any
time. Every emitted CSV carries the statement number it came from.

Run:  python3 -m src.data.extract_real
"""
from __future__ import annotations

import csv
import os
import re
import subprocess
import sys

RAW_DIR = os.path.join("data", "real", "raw")
OUT_DIR = os.path.join("data", "real")
NSS_PDF = os.path.join(RAW_DIR, "nss_report_587_sas_2019.pdf")
AGCEN_PDF = os.path.join(RAW_DIR, "agcensus_2015_16_all_india_report.pdf")

#: NSS 77 size classes of land possessed, in hectares. `hi` is exclusive.
SIZE_CLASSES = [
    ("<0.01", 0.000, 0.01),
    ("0.01-0.40", 0.01, 0.40),
    ("0.40-1.00", 0.40, 1.00),
    ("1.01-2.00", 1.00, 2.00),
    ("2.01-4.00", 2.00, 4.00),
    ("4.01-10.00", 4.00, 10.00),
    ("10.00+", 10.00, 25.00),
]


def _pdftotext(pdf: str, first: int, last: int) -> list[str]:
    """Layout-preserving text of a page range. Requires poppler's pdftotext."""
    if not os.path.exists(pdf):
        sys.exit(f"missing {pdf} — run: python3 -m src.data.fetch_real")
    out = subprocess.run(
        ["pdftotext", "-f", str(first), "-l", str(last), "-layout", pdf, "-"],
        capture_output=True, text=True, check=True)
    return out.stdout.splitlines()


def _nums(line: str) -> list[float]:
    """Every number on a line, with Indian-style thousands separators removed."""
    return [float(t.replace(",", ""))
            for t in re.findall(r"-?[\d,]+\.?\d*", line)
            if re.search(r"\d", t)]


def _find(lines: list[str], pattern: str, start: int = 0) -> int:
    rx = re.compile(pattern)
    for i in range(start, len(lines)):
        if rx.search(lines[i]):
            return i
    raise LookupError(f"pattern not found: {pattern}")


def _write(name: str, header: list[str], rows: list[list], note: str) -> None:
    path = os.path.join(OUT_DIR, name)
    with open(path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow([f"# {note}"])
        w.writerow(header)
        w.writerows(rows)
    print(f"  {path:<52} {len(rows)} rows")


# -------------------------------------------------------------------------
# NSS-587 Statement 5.7 — indebtedness by size class of land possessed
# -------------------------------------------------------------------------
def extract_indebtedness(lines: list[str]) -> None:
    i = _find(lines, r"Statement 5\.7:\s*Percentage of indebted")
    rows = []
    for line in lines[i:i + 60]:
        m = re.match(r"\s*(<\s*0\.01|[\d.]+\s*-\s*[\d.]+|10\.00\s*\+|all sizes)\s+(.*)",
                     line)
        if not m:
            continue
        label = re.sub(r"\s+", "", m.group(1))
        vals = _nums(m.group(2))
        if len(vals) < 3:
            continue
        rows.append([label, int(vals[0]), vals[1], vals[2]])
        if label == "allsizes":
            break
    assert len(rows) == 8, f"expected 7 size classes + all, got {len(rows)}"
    assert rows[-1][1] == 74121, f"all-sizes mean loan should be 74121, got {rows[-1][1]}"
    _write("nss77_indebtedness_by_size_class.csv",
           ["size_class_ha", "avg_outstanding_loan_rs", "pct_indebted",
            "pct_distribution_of_indebted_hh"], rows,
           "NSS Report 587, Statement 5.7 (NSS 77th round, 2019). "
           "Avg outstanding loan and share indebted, by size class of land possessed.")


# -------------------------------------------------------------------------
# NSS-587 Statement 5.8 — institutional vs non-institutional, by size class
# -------------------------------------------------------------------------
def extract_loan_source(lines: list[str]) -> None:
    i = _find(lines, r"Statement 5\.8:\s*Percentage distribution of amount")
    cols = ["scheduled_commercial_bank", "regional_rural_bank", "cooperative_society",
            "cooperative_bank", "shg", "other_institutional",
            "agricultural_moneylender", "professional_moneylender",
            "relatives_and_friends", "other_non_institutional"]
    rows = []
    for line in lines[i:i + 60]:
        m = re.match(r"\s*(<\s*0\.01|[\d.]+\s*-\s*[\d.]+|10\.00\s*\+|all sizes)\s+(.*)",
                     line)
        if not m:
            continue
        label = re.sub(r"\s+", "", m.group(1))
        vals = _nums(m.group(2))
        if len(vals) < 12:
            continue
        share = vals[:10]
        inst = round(sum(share[:6]), 1)
        non_inst = round(sum(share[6:]), 1)
        rows.append([label] + share + [inst, non_inst, int(vals[11])])
        if label == "allsizes":
            break
    assert len(rows) == 8, f"expected 8 rows, got {len(rows)}"
    assert abs(rows[-1][11] - 69.6) < 0.35, f"all-sizes institutional share {rows[-1][11]}"
    _write("nss77_loan_source_by_size_class.csv",
           ["size_class_ha"] + cols +
           ["institutional_pct", "non_institutional_pct", "avg_outstanding_loan_rs"],
           rows,
           "NSS Report 587, Statement 5.8 (NSS 77th round, 2019). Percentage "
           "distribution of outstanding loan amount by source, by size class.")


# -------------------------------------------------------------------------
# NSS-587 Statement 5.1A — average monthly income by size class
# -------------------------------------------------------------------------
def extract_income(lines: list[str]) -> None:
    i = _find(lines, r"Statement 5\.1A:\s*Average monthly income")
    rows = []
    for line in lines[i:i + 60]:
        m = re.match(r"\s*(<\s*0\.01|[\d.]+\s*-\s*[\d.]+|10\.00\s*\+|all sizes)\s+(.*)",
                     line)
        if not m:
            continue
        label = re.sub(r"\s+", "", m.group(1))
        vals = _nums(m.group(2))
        if len(vals) < 6:
            continue
        rows.append([label] + [int(v) for v in vals[:6]])
        if label == "allsizes":
            break
    assert len(rows) == 8, f"expected 8 rows, got {len(rows)}"
    assert rows[-1][6] == 10218, f"all-sizes total income should be 10218, got {rows[-1][6]}"
    _write("nss77_income_by_size_class.csv",
           ["size_class_ha", "wages", "leasing_out_land", "crop_production",
            "farming_of_animals", "non_farm_business", "total_monthly_income_rs"],
           rows,
           "NSS Report 587, Statement 5.1A (NSS 77th round, 2019). Average monthly "
           "income per agricultural household by source, by size class "
           "('paid out expenses' approach).")


# -------------------------------------------------------------------------
# NSS-587 Statement 1.3.1 — size-class distribution of agri households by state
# -------------------------------------------------------------------------
def extract_size_class_by_state(lines: list[str]) -> None:
    i = _find(lines, r"Statement 1\.3\.1:\s*Percentage distribution of agricultural households")
    rows = []
    for line in lines[i:i + 60]:
        m = re.match(r"\s*([A-Za-z][A-Za-z&.\s]+?)\s{2,}([\d.\s]+)$", line)
        if not m:
            continue
        state = re.sub(r"\s+", " ", m.group(1)).strip()
        vals = _nums(m.group(2))
        if len(vals) != 8 or abs(vals[7] - 100.0) > 0.6:
            continue
        rows.append([state] + vals[:7])
        if state.lower().startswith("all india"):
            break
    assert any(r[0].lower().startswith("all india") for r in rows), "all-India row missing"
    assert len(rows) >= 28, f"expected >=28 state rows, got {len(rows)}"
    _write("nss77_size_class_by_state.csv",
           ["state"] + [c[0] for c in SIZE_CLASSES], rows,
           "NSS Report 587, Statement 1.3.1 (NSS 77th round, visit 1, 2019). "
           "Percentage distribution of agricultural households by size class of "
           "land possessed (ha), by State.")


# -------------------------------------------------------------------------
# NSS-587 Statement 5.8.1 — loan source by state
# -------------------------------------------------------------------------
def extract_loan_source_by_state(lines: list[str]) -> None:
    i = _find(lines, r"Statement 5\.8\.1:\s*Percentage distribution of amount")
    rows = []
    for line in lines[i:i + 60]:
        m = re.match(r"\s*([A-Za-z][A-Za-z&.\s]+?)\s{2,}([\d.\s]+)$", line)
        if not m:
            continue
        state = re.sub(r"\s+", " ", m.group(1)).strip()
        vals = _nums(m.group(2))
        if len(vals) != 11 or abs(vals[10] - 100.0) > 0.6:
            continue
        inst = round(sum(vals[:6]), 1)
        non_inst = round(sum(vals[6:10]), 1)
        rows.append([state] + vals[:10] + [inst, non_inst])
        if state.lower().startswith("all india"):
            break
    assert any(r[0].lower().startswith("all india") for r in rows), "all-India row missing"
    _write("nss77_loan_source_by_state.csv",
           ["state", "scheduled_commercial_bank", "regional_rural_bank",
            "cooperative_society", "cooperative_bank", "shg", "other_institutional",
            "agricultural_moneylender", "professional_moneylender",
            "relatives_and_friends", "other_non_institutional",
            "institutional_pct", "non_institutional_pct"], rows,
           "NSS Report 587, Statement 5.8.1 (NSS 77th round, visit 1, 2019). "
           "Percentage distribution of outstanding loan amount by source, by State.")


# -------------------------------------------------------------------------
# NSS-587 Statements 2.5 and 2.6 — tenancy
# -------------------------------------------------------------------------
def extract_tenancy(lines: list[str]) -> None:
    i = _find(lines, r"Statement 2\.6:\s*Percentage distribution of area of leased-out land")
    terms = []
    for line in lines[i:i + 40]:
        m = re.match(r"\s*(fixed money|fixed produce|share of produce|"
                     r"under no specific terms from relatives|other)\s+([\d.\s]+)$", line)
        if not m:
            continue
        vals = _nums(m.group(2))
        if len(vals) < 2:
            continue
        terms.append([m.group(1), vals[0], vals[1]])
    assert len(terms) == 5, f"expected 5 lease terms, got {len(terms)}"
    _write("nss77_lease_terms.csv",
           ["terms_of_lease", "pct_area_jul18_dec18", "pct_area_jan19_jun19"], terms,
           "NSS Report 587, Statement 2.6 (NSS 77th round, 2019). Percentage "
           "distribution of leased-out area by terms of lease. 'share of produce' "
           "is the share-cropper category of KCC Master Circular para 4.")

    j = _find(lines, r"Statement 2\.5:\s*Leased-out land and leased-in land")
    block = "\n".join(lines[j:j + 20])
    pct = re.search(r"percentage\s+of\s+households\s*\n?\s*reporting\s+([\d.]+)\s+([\d.]+)"
                    r"\s+([\d.]+)\s+([\d.]+)", block)
    area = re.search(r"average area per reported\s*\n?\s*household \(ha\.\)\s+"
                     r"([\d.]+)\s+([\d.]+)\s+([\d.]+)\s+([\d.]+)", block)
    if not (pct and area):
        # layout splits the label across lines; fall back to positional scan
        vals = [_nums(l) for l in lines[j:j + 20]]
        cand = [v for v in vals if len(v) == 4]
        assert len(cand) >= 3, "could not locate Statement 2.5 numbers"
        _, pct_v, area_v = cand[0], cand[1], cand[2]
    else:
        pct_v = [float(x) for x in pct.groups()]
        area_v = [float(x) for x in area.groups()]
    _write("nss77_tenancy.csv",
           ["indicator", "leased_in_jul18_dec18", "leased_in_jan19_jun19",
            "leased_out_jul18_dec18", "leased_out_jan19_jun19"],
           [["pct_households_reporting"] + pct_v,
            ["avg_area_per_reported_household_ha"] + area_v],
           "NSS Report 587, Statement 2.5 (NSS 77th round, 2019). Incidence and "
           "extent of tenancy among rural households.")


# -------------------------------------------------------------------------
# AGCEN-16 — all-India operational holdings by size group
# -------------------------------------------------------------------------
def extract_agcensus(lines: list[str]) -> None:
    """Table 1(a)/(b)/(c): holdings, area and average size by size group, 1970-71
    to 2015-16. Only the final column (2015-16) is kept.

    Note the size groups match PSL-25 para 9.4 exactly at the boundary that
    matters: 'Marginal' is below 1 hectare and 'Small' is 1 to 2 hectares, which
    is the small-and-marginal-farmer test the rule base applies.
    """
    groups = ["Marginal", "Small", "Semi-Medium", "Medium", "Large"]
    #: each table is a block of the five groups followed by an 'All Sizes' row
    blocks: list[dict] = []
    cur: dict = {}
    for line in lines:
        m = re.match(r"\s*\d?\s*(Marginal|Small|Semi-Medium|Medium|Large|All Sizes)\s+([\d.\s]+)$",
                     line)
        if not m:
            continue
        name, vals = m.group(1), _nums(m.group(2))
        if len(vals) != 10:
            continue
        cur[name] = vals[-1]                      # 2015-16 is the last column
        if name == "All Sizes":
            blocks.append(cur)
            cur = {}
    assert len(blocks) >= 3, f"expected 3 AgCensus tables, found {len(blocks)}"
    holdings, area, avg_size = blocks[0], blocks[1], blocks[2]
    assert holdings["All Sizes"] == 146454, f"total holdings {holdings['All Sizes']}"
    assert area["All Sizes"] == 157817, f"total area {area['All Sizes']}"

    total = holdings["All Sizes"]
    rows = []
    for g in groups:
        n = holdings[g]
        rows.append([g, int(n), int(area[g]), avg_size[g], round(100 * n / total, 2)])
    smf = round(100 * (holdings["Marginal"] + holdings["Small"]) / total, 2)
    assert abs(smf - 86.08) < 0.05, f"small+marginal share {smf}, expected 86.08"
    rows.append(["All Sizes", int(total), int(area["All Sizes"]),
                 avg_size["All Sizes"], 100.0])
    _write("agcensus_2015_16_size_groups.csv",
           ["size_group", "holdings_thousands", "area_operated_thousand_ha",
            "avg_size_ha", "pct_of_holdings"], rows,
           "Agriculture Census 2015-16 (Phase-I), All India Report, Tables 1(a)-(c), "
           "2015-16 column. Size groups: Marginal <1 ha, Small 1-2 ha, Semi-Medium "
           "2-4 ha, Medium 4-10 ha, Large 10+ ha. Small and marginal together are "
           f"{smf}% of all operational holdings.")


# -------------------------------------------------------------------------
# NSS-587 Statement 1.1.1 — estimated agricultural households by state
# -------------------------------------------------------------------------
def extract_agri_households_by_state(lines: list[str]) -> None:
    i = _find(lines, r"Statement 1\.1\.1:\s*Estimates and percentage of agricultural")
    rows = []
    for line in lines[i:i + 60]:
        m = re.match(r"\s*([A-Za-z][A-Za-z&.\s]+?)\s{2,}([\d,.\s]+)$", line)
        if not m:
            continue
        state = re.sub(r"\s+", " ", m.group(1)).strip()
        vals = _nums(m.group(2))
        if len(vals) != 6 or abs(vals[5] - 100.0) > 0.6:
            continue
        # columns: agri hh ('00), non-agri hh ('00), rural hh ('00), pct agri, pct non-agri, 100
        rows.append([state, int(vals[0]), int(vals[2]), vals[3]])
        if state.lower().startswith("all india"):
            break
    assert rows and rows[-1][0].lower().startswith("all india"), "all-India row missing"
    assert rows[-1][1] == 930935, f"all-India agri households {rows[-1][1]} != 930935"
    _write("nss77_agri_households_by_state.csv",
           ["state", "agricultural_households_hundreds", "rural_households_hundreds",
            "pct_agricultural"], rows,
           "NSS Report 587, Statement 1.1.1 (NSS 77th round, visit 1, 2019). "
           "Estimated number of agricultural households by State, in hundreds. "
           "All-India total 9,30,935 hundred = 93.09 million agricultural households.")


def main() -> None:
    os.makedirs(OUT_DIR, exist_ok=True)
    print("Extracting real statistical tables")
    print("  source: NSS Report No. 587 (NSO, MoSPI, 2021) — NSS 77th round 2019")
    nss = _pdftotext(NSS_PDF, 1, 200)
    extract_indebtedness(nss)
    extract_loan_source(nss)
    extract_income(nss)
    extract_size_class_by_state(nss)
    extract_loan_source_by_state(nss)
    extract_tenancy(nss)
    extract_agri_households_by_state(nss)
    print("  source: Agriculture Census 2015-16 (Phase-I), All India Report")
    agc = _pdftotext(AGCEN_PDF, 1, 40)
    extract_agcensus(agc)
    print("done")


if __name__ == "__main__":
    main()
