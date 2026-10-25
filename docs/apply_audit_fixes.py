# -*- coding: utf-8 -*-
"""Apply the factual corrections found by the report-vs-repository audit."""
import copy
import docx
from docx.shared import Pt

DOCX = "docs/SWE3004_Final_Report_KisanCert_22MIS0340_Final.docx"
d = docx.Document(DOCX)


def replace_para(p, old, new):
    full = p.text
    if old not in full:
        raise SystemExit(f"NOT FOUND: {old!r} in {full[:120]!r}")
    full = full.replace(old, new)
    if not p.runs:
        p.add_run(full)
        return
    p.runs[0].text = full
    for r in p.runs[1:]:
        r._element.getparent().remove(r._element)


def replace_all(old, new, expected=None):
    hits = 0
    paras = list(d.paragraphs)
    for tb in d.tables:
        for row in tb.rows:
            for cell in row.cells:
                paras.extend(cell.paragraphs)
    for p in paras:
        if old in p.text:
            full = p.text.replace(old, new)
            if p.runs:
                p.runs[0].text = full
                for r in p.runs[1:]:
                    r._element.getparent().remove(r._element)
            else:
                p.add_run(full)
            hits += 1
    if expected is not None and hits != expected:
        raise SystemExit(f"expected {expected} hits for {old!r}, got {hits}")
    return hits


def set_cell(cell, text):
    p = cell.paragraphs[0]
    for extra in cell.paragraphs[1:]:
        extra._p.getparent().remove(extra._p)
    if p.runs:
        p.runs[0].text = text
        for r in p.runs[1:]:
            r._element.getparent().remove(r._element)
    else:
        p.add_run(text)


def rewrite_code(cell, lines):
    p0 = cell.paragraphs[0]
    ppr = copy.deepcopy(p0._p.pPr) if p0._p.pPr is not None else None
    for p in list(cell.paragraphs):
        p._p.getparent().remove(p._p)
    for line in lines:
        p = cell.add_paragraph()
        if ppr is not None:
            p._p.insert(0, copy.deepcopy(ppr))
        r = p.add_run(line)
        r.font.name = "Consolas"
        r.font.size = Pt(9)


# ---- narrative corrections -------------------------------------------------
replace_all("encodes fourteen dated RBI instruments",
            "encodes fourteen dated instruments, ten of them RBI directions", 1)
replace_all("Fourteen central instruments and two state advisories are encoded",
            "Ten RBI instruments and two state advisories are encoded, with two "
            "recorded non-statutory bases", 1)
replace_all("the reason given in Section 5.12",
            "the reason given in Section 4.12", 1)
replace_all("a rule base of fourteen dated instruments",
            "a rule base of fourteen registry entries", 1)
replace_all("Fourteen instruments are encoded", "Fourteen registry entries are encoded", 1)
replace_all("Every instrument is a fact", "Every registry entry is a fact")
replace_all("Table 4.3 lists every instrument encoded",
            "Table 4.3 lists every registry entry encoded", 1)
replace_all("The Fourteen Encoded Instruments and Their Validity Windows",
            "The Fourteen Registry Entries and Their Validity Windows", 2)
replace_all("drawn across the period the registry spans",
            "drawn across 2019 to 2027", 1)
replace_all("5.6 milliseconds", "5.4 milliseconds", 1)
replace_all("work was carried out in nine phases between July and October 2026",
            "work was carried out over fourteen weeks between July and October 2026", 1)
replace_all("grows by roughly one kilobyte per assessment",
            "grows by roughly two kilobytes per assessment", 1)
replace_all("XGBoost                   2.x; the stand-in risk model", "XGBoost 3.x; the stand-in risk model")
for p in d.paragraphs:
    if "XGBoost" in p.text and "2.x" in p.text:
        replace_para(p, "2.x", "3.x")
replace_all("14 instruments; 23 of 25 provisions verbatim",
            "14 registry entries; 23 of 25 provisions verbatim", 1)
replace_all("14 instruments; 23 of 25 verbatim",
            "14 registry entries; 23 of 25 verbatim", 1)
replace_all("5.6 ms median", "5.4 ms median", 2)
replace_all("14 instruments; 66 temporal assertions",
            "14 registry entries; 66 temporal assertions", 1)
replace_all("14 instruments; 7 of 7 families",
            "14 registry entries; 7 of 7 families", 1)
replace_all("14 instruments; defects 11 to 13",
            "14 registry entries; defects 11 to 13", 1)

# ---- Table 4.3 dates ------------------------------------------------------
t43 = d.tables[15]
for row in t43.rows[1:]:
    tag = row.cells[0].text.strip()
    if tag == "PSL-20":
        set_cell(row.cells[2], "2020-09-04 to 2025-04-01")
    elif tag == "PSL-25":
        set_cell(row.cells[2], "From 2025-04-01")
    elif tag == "KA-ADV":
        set_cell(row.cells[2], "From 2020-01-01")

# ---- Table 5.6: fourteen numbered weeks ----------------------------------
t56 = d.tables[23]
for i, row in enumerate(t56.rows[1:], 1):
    set_cell(row.cells[0], str(i))

# ---- Table 7.8: the eight reconstructed cases, as encoded ----------------
t78 = d.tables[34]
rows = [
    ("R1", "Karnataka: owner-cultivator refused on a credit-bureau score, "
           "despite the State's written direction to banks",
     "Addressed: refusal blocked under the Karnataka advisory, its "
     "non-binding weight stated"),
    ("R2", "Maharashtra: the same ground after the State's June 2024 direction",
     "Addressed: refusal blocked under the Maharashtra direction"),
    ("R3", "Tamil Nadu: cooperative society refuses a paddy farmer for want "
           "of a credit score; no standing State direction",
     "Known gap: no instrument in the registry disallows this ground in "
     "Tamil Nadu"),
    ("R4", "Tenant farmer refused for want of land records",
     "Addressed: refusal blocked under KCC-MC para 4(ii), which names "
     "tenant farmers"),
    ("R5", "Share cropper refused because the landowner would not sign the "
           "eligibility card",
     "Addressed: the category is named in the scheme and the refusal is "
     "blocked"),
    ("R6", "Collateral taken on a Rs 1,20,000 crop loan that was sanctioned",
     "Addressed: approval stands and the collateral breach is recorded "
     "under COLL-24"),
    ("R7", "The same collateral demand on a Rs 1,80,000 loan sanctioned in "
           "June 2024",
     "Addressed: no breach on that date, because the ceiling was then "
     "Rs 1,60,000"),
    ("R8", "Cooperative society requires a no-objection certificate from a "
           "nationalised bank",
     "Known gap: no encoded instrument addresses an NOC demand, so the "
     "refusal stands"),
]
for row, (case, fact, outcome) in zip(t78.rows[1:], rows):
    set_cell(row.cells[0], case)
    set_cell(row.cells[1], fact)
    set_cell(row.cells[2], outcome)

gap = ("The second gap is a limit of coverage rather than of reasoning. An NOC "
       "demand is a ground the auditor can see, but the registry contains no "
       "instrument that speaks to it, and a rule base cannot infer an "
       "entitlement from silence. Closing the gap would mean encoding the State "
       "cooperative department's circular, which was not available in verified "
       "form; inventing a rule from a newspaper report would have been worse "
       "than recording the gap.")
for p in d.paragraphs:
    if p.text.startswith("The second gap is worth stating precisely"):
        replace_para(p, p.text, gap)
        break
else:
    raise SystemExit("gap paragraph not found")

# ---- code listings --------------------------------------------------------
rewrite_code(d.tables[13].rows[0].cells[0], [
    "% Collateral demanded at or below the ceiling in force on the date.",
    "violation(F, Clause, 'Collateral demanded on an agricultural loan at or",
    "                      below the collateral-free ceiling') :-",
    "    collateral_free(F),",
    "    collateral_demanded(F, 1),",
    "    app_clause(F, collateral_breach, Clause).",
])

rewrite_code(d.tables[14].rows[0].cells[0], [
    "def apply_gate(bank_decision, lawful_decision, unlawful_denial,",
    "               controlling_clause):",
    '    """Enforce the lawful outcome where, and only where, a refusal is',
    '    unlawful."""',
    "    redressal = _REDRESSAL.get(controlling_clause, _OMBUDSMAN)",
    "",
    '    if bank_decision == "deny" and unlawful_denial:',
    "        return GateOutcome(",
    "            final_decision=lawful_decision,",
    "            gated=True,",
    "            redressal_channel=redressal,",
    '            rationale=(f"Refusal blocked: the ground given is "',
    '                       f"impermissible under {controlling_clause}. "',
    '                       f"Escalated to mandatory human review."),',
    "        )",
    "",
    "    # Every other case stands as the lender decided it.",
    "    return GateOutcome(",
    "        final_decision=bank_decision,",
    "        gated=False,",
    "        redressal_channel=redressal,",
    '        rationale=(f"Lender decision upheld; controlling provision "',
    '                   f"{controlling_clause}."),',
    "    )",
])

rewrite_code(d.tables[44].rows[0].cells[0], [
    "def verify_certificate(cert, pubkey_hex):",
    '    """Verify one certificate; return {ok, reasons, integrity}."""',
    "    require_certificate_shape(cert)",
    "    reasons = []",
    "    intact = content_is_intact(cert)",
    "    if not intact:",
    '        reasons.append("hash mismatch -- contents were altered")',
    "",
    "    signature_ok = True",
    "    try:",
    "        pub = _pubkey_from_hex(pubkey_hex)",
    '        pub.verify(bytes.fromhex(cert["signature"]),',
    '                   bytes.fromhex(cert["hash"]))',
    "    except (InvalidSignature, ValueError, TypeError):",
    "        signature_ok = False",
    '        reasons.append("signature does not verify against this key")',
    "",
    "    if not intact:",
    '        integrity = "altered"',
    "    elif signature_ok:",
    '        integrity = "intact"',
    "    else:",
    '        integrity = "unattributable"',
    '    return {"ok": not reasons, "reasons": reasons,',
    '            "integrity": integrity}',
])

# Listing 5.2 predicate name
for row in d.tables[41].rows:
    for c in row.cells:
        for p in c.paragraphs:
            if "kcc_covered_category" in p.text:
                replace_para(p, "kcc_covered_category", "eligible_category")

# Table 4.5 assertions: match src/data/extract_real.py
rewrite_code(d.tables[45].rows[0].cells[0], [
    "# Assertions that fail the extraction if the parse drifts.",
    "assert rows[-1][1] == 74121                 # all-sizes mean loan",
    "assert abs(rows[-1][11] - 69.6) < 0.35      # institutional share",
    'assert holdings["All Sizes"] == 146454      # thousand holdings',
    "assert abs(smf - 86.08) < 0.05              # small + marginal share",
])

d.save(DOCX)
print("audit fixes applied")
