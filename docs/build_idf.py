# -*- coding: utf-8 -*-
"""Build the IDF-B invention disclosure for KisanCert.

Regenerates the Word document from source so it can be rebuilt whenever the
results or the rule base change. Diagrams are pulled from docs/diagrams/*.png,
which are rendered from the .excalidraw sources by docs/diagrams/render.py.

Usage:  python3 docs/build_idf.py [output.docx]
"""
import os
import sys

from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

HERE = os.path.dirname(os.path.abspath(__file__))
DIAG = os.path.join(HERE, "diagrams")
DEFAULT_OUT = os.path.join(
    os.path.expanduser("~"), "Documents", "my projects", "ganga",
    "IDF-B_11_KisanCert_Neuro-Symbolic_Agricultural_Credit.docx")

doc = Document()
n = doc.styles["Normal"]
n.font.name = "Calibri"; n.font.size = Pt(10.5)
n.element.rPr.rFonts.set(qn("w:eastAsia"), "Calibri")
for s in doc.sections:
    s.top_margin = Inches(0.7); s.bottom_margin = Inches(0.7)
    s.left_margin = Inches(0.8); s.right_margin = Inches(0.8)

HEAD = RGBColor(0x1F, 0x3B, 0x73)
GREY = RGBColor(0x80, 0x80, 0x80)
CAP = RGBColor(0x55, 0x55, 0x55)


def shade(cell, hexc):
    tcPr = cell._tc.get_or_add_tcPr()
    sh = OxmlElement("w:shd"); sh.set(qn("w:val"), "clear")
    sh.set(qn("w:color"), "auto"); sh.set(qn("w:fill"), hexc)
    tcPr.append(sh)


def setc(cell, text, bold=False, size=9.5):
    cell.text = ""
    p = cell.paragraphs[0]
    for i, line in enumerate(str(text).split("\n")):
        r = (p if i == 0 else cell.add_paragraph()).add_run(line)
        r.bold = bold; r.font.size = Pt(size); r.font.name = "Calibri"


def H(text):
    p = doc.add_paragraph(); p.paragraph_format.space_before = Pt(11)
    p.paragraph_format.space_after = Pt(2)
    r = p.add_run(text); r.bold = True; r.font.size = Pt(11.5); r.font.color.rgb = HEAD


def body(text, space=5, size=10.5):
    p = doc.add_paragraph(); p.paragraph_format.space_after = Pt(space)
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.add_run(text).font.size = Pt(size)


def num(items, size=10.5):
    for it in items:
        p = doc.add_paragraph(style="List Number"); p.paragraph_format.space_after = Pt(3)
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.add_run(it).font.size = Pt(size)


def center(text, size=12, bold=True, color=None, space=2):
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(space)
    r = p.add_run(text); r.bold = bold; r.font.size = Pt(size)
    if color: r.font.color.rgb = color


def figure(fname, caption, width_in=6.4):
    path = os.path.join(DIAG, fname)
    if not os.path.exists(path):
        raise SystemExit(f"missing diagram {path}; run docs/diagrams/render.py first")
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(9); p.paragraph_format.space_after = Pt(3)
    p.add_run().add_picture(path, width=Inches(width_in))
    c = doc.add_paragraph(); c.alignment = WD_ALIGN_PARAGRAPH.CENTER
    c.paragraph_format.space_after = Pt(11)
    r = c.add_run(caption); r.italic = True; r.font.size = Pt(9); r.font.color.rgb = CAP


# ---------------- header ----------------
center("Invention Disclosure Format (IDF)-B", 13, True, HEAD, 6)
meta = doc.add_table(rows=0, cols=4); meta.style = "Table Grid"
for k1, v1, k2, v2 in [("Document No.", "IDF-B-KE-11", "Issue Date", "01/08/2026"),
                       ("Acceptability Level", "HIGH", "TRL", "4")]:
    c = meta.add_row().cells
    setc(c[0], k1, True); shade(c[0], "E7ECF5"); setc(c[1], v1)
    setc(c[2], k2, True); shade(c[2], "E7ECF5"); setc(c[3], v2)
for i, w in enumerate([1.4, 2.3, 1.4, 1.6]):
    for r in meta.rows: r.cells[i].width = Inches(w)
doc.add_paragraph()

H("Title of the Invention:")
body("Neuro-Symbolic Entitlement-Compliance Auditor for Priority-Sector Agricultural Credit, "
     "with Verifiable Statutory Compliance Certificates for Kisan Credit Card Decisions")

H("Field / Area of Invention:")
body("Financial Services / AgriFinTech - Priority Sector Lending, Kisan Credit Card, "
     "Digital Lending Governance, Responsible AI in Finance (RBI / NABARD ecosystem)")

# ---------------- prior art ----------------
H("Prior Patents and Publications from Literature")
body("The table sets out the closest prior art in three groups: credit scoring for the KCC "
     "scheme, adverse-action explanation patents, and the older tradition of encoding "
     "legislation as executable logic. The last group is included because it is the most "
     "serious challenge to novelty and is often overlooked.", 4)

pa = doc.add_table(rows=1, cols=4); pa.style = "Table Grid"
for i, h in enumerate(["Patent / Reference", "Title", "Key Features", "Limitations vs. This Invention"]):
    setc(pa.rows[0].cells[i], h, True, 9); shade(pa.rows[0].cells[i], "D9E2F3")

for r0, r1, r2, r3 in [
 ("Sergot, Sadri, Kowalski, Kriwaczek, Hammond & Cory (1986),\nCommun. ACM 29(5) 370-386,\nDOI 10.1145/5689.5920",
  "The British Nationality Act as a logic program",
  "Encodes a statute as executable Prolog clauses and answers entitlement queries about "
  "individuals from the encoded law",
  "Establishes law-as-logic, which this invention uses rather than claims. It reasons over "
  "facts supplied by a person: there is no machine-learning decision to audit, no ground "
  "extracted from a model, no gate on an automated decision, and no signed artifact"),
 ("OpenFisca (open source, openfisca.org), deployed by France and New Zealand",
  "Rules-as-code engine for tax and benefit legislation",
  "Encodes benefit and tax rules as executable code and computes an individual's entitlement",
  "Computes an entitlement in a government simulator. It does not audit a third party's "
  "automated decision, does not detect an unlawful refusal, does not block it before "
  "issuance, and issues no tamper-evident certificate"),
 ("DOI 10.1016/j.iimb.2026.100676\nPanja & Chowdhury (2026), IIMB Management Review",
  "Contextual agricultural credit scoring model (CACSM) for the Kisan Credit Card scheme "
  "using NLP and machine learning",
  "Predicts default probability and a repayment-intention score for KCC lending",
  "Produces a score. It does not test whether a refusal is lawful, cites no governing "
  "provision, cannot stop a refusal, and issues no verifiable record"),
 ("DOI 10.1016/j.pacfin.2024.102612\nChai, Abedin, Yang & Shi (2025), Pacific-Basin Finance Journal",
  "Farmers' credit risk evaluation with an explainable hybrid ensemble approach in microfinance",
  "Explainable ensemble scoring farmer default risk with SHAP-style feature importances",
  "Explains a statistical score, not a legal outcome. No rule engine, no entitlement test, "
  "no gate, no certificate"),
 ("US 11,922,495 B1 - Block, Inc. (Square)",
  "Automatically determining adverse-action reason codes using SHAP values and "
  "partial-dependence plots",
  "Generates readable reason codes for a denial from the model's own attributions",
  "Reason codes are statistical attributions, not named statutory provisions. No symbolic "
  "reasoning, no pre-issuance gate, no cryptographic proof. US context, not KCC or PSL"),
 ("US 12,050,975 B2 - Capital One / Discover",
  "Adverse-action reason codes via grouped partial-dependence plots and game-theoretic "
  "contribution scores",
  "Clusters variables and ranks contributions to produce adverse-action codes",
  "Same limitation: a ranked attribution, not a clause-anchored, gated and verifiable "
  "entitlement decision"),
]:
    c = pa.add_row().cells
    for i, t in enumerate((r0, r1, r2, r3)):
        setc(c[i], t, size=8.5)
for i, w in enumerate([1.55, 1.85, 1.85, 2.25]):
    for r in pa.rows: r.cells[i].width = Inches(w)

body("", 2)
body("Taken together the prior art divides cleanly. Law-as-logic systems reason about a person "
     "from facts a person supplies. Credit-scoring and adverse-action systems act on a lender's "
     "model but explain it only in statistical terms. Nothing found in the search takes the "
     "ground on which an automated lending decision was made, tests that ground against the "
     "governing provision, stops the decision when the ground is impermissible, and issues a "
     "signed certificate the affected farmer can carry to a grievance forum. A search of the "
     "Indian Patent Office database for \"Kisan Credit Card compliance certificate\" and for "
     "\"priority sector lending neuro-symbolic\" returned no matching filing.")

# ---------------- instruments ----------------
H("Regulatory Instruments Encoded by the Invention")
body("Every clause identifier emitted by the system resolves to one of the following, so a "
     "certificate cites a document the reader can retrieve. Legal weight is carried through to "
     "the certificate because a binding direction and a state advisory do not rank equally.", 4)
inst = doc.add_table(rows=1, cols=4); inst.style = "Table Grid"
for i, h in enumerate(["Tag", "Instrument", "Date", "Weight"]):
    setc(inst.rows[0].cells[i], h, True, 9); shade(inst.rows[0].cells[i], "D9E2F3")
for tag, name, date, wt in [
 ("KCC-MC", "Master Circular - Kisan Credit Card (KCC) Scheme, "
            "FIDD.CO.FSD.BC.No.6/05.05.010/2018-19. Extends eligibility to tenant farmers, "
            "oral lessees, share croppers and members of self-help and joint-liability groups.",
  "04-07-2018", "binding"),
 ("COLL-24", "Credit Flow to Agriculture - Collateral free agricultural loans, RBI/2024-2025/96, "
             "FIDD.CO.FSD.BC.No.10/05.05.010/2024-25. Raises the collateral-free ceiling from "
             "Rs 1,60,000 to Rs 2,00,000 per borrower with effect from 01-01-2025.",
  "06-12-2024", "binding"),
 ("PSL-25", "Reserve Bank of India (Priority Sector Lending - Targets and Classification) "
            "Directions, 2025, effective 01-04-2025, superseding "
            "FIDD.CO.Plan.BC.5/04.09.01/2020-21.", "24-03-2025", "binding"),
 ("MISS-25", "Modified Interest Subvention Scheme for short-term loans through the Kisan Credit "
             "Card, FY 2025-26. Concessional rate of 7 per cent up to Rs 3,00,000, interest "
             "subvention of 1.5 per cent to lenders, prompt-repayment incentive of 3 per cent "
             "giving an effective 4 per cent. Loans taken exclusively for animal husbandry or "
             "fisheries carry the benefit up to Rs 2,00,000.", "2025-26", "binding"),
 ("KA-ADV", "Karnataka State advisory instructing banks not to apply credit scores to farm loan "
            "decisions. Recorded at lower weight than an RBI direction and reported as such on "
            "the certificate.", "2021", "state advisory"),
]:
    c = inst.add_row().cells
    setc(c[0], tag, size=8.5); setc(c[1], name, size=8.5)
    setc(c[2], date, size=8.5); setc(c[3], wt, size=8.5)
for i, w in enumerate([0.85, 4.55, 0.95, 1.15]):
    for r in inst.rows: r.cells[i].width = Inches(w)

# ---------------- summary ----------------
H("Summary and Background of the Invention (Gap / Novelty)")
body("Farmers who qualify for priority-sector credit are refused because a lender's scoring "
     "model reads a thin credit file as high risk. The rules do not permit this. A registered "
     "Kisan Credit Card holder whose crop loan sits within the Modified Interest Subvention "
     "Scheme ceiling of Rs 3,00,000 holds an entitlement, and under RBI/2024-2025/96 loans up "
     "to Rs 2,00,000 carry no collateral requirement from 01-01-2025. The Master Circular on "
     "the KCC scheme extends eligibility to tenant farmers, oral lessees and share croppers, so "
     "absence of land title is not a lawful ground either. Karnataka went as far as instructing "
     "banks in writing to stop applying credit scores to farm loans. The gap is enforcement, "
     "not the rule.")
body("Existing software does not close it. A KCC scoring model predicts a default probability. "
     "An attribution method reports which input moved that probability. Neither asks whether the "
     "resulting refusal is lawful, neither names the provision that settles the question, and "
     "neither can stop the refusal before it reaches the farmer. Systems that do encode law as "
     "logic, from the British Nationality Act work of 1986 to present-day rules-as-code engines, "
     "answer questions about a person from facts a person supplies; they do not sit in judgment "
     "over a lender's automated decision.")
body("This invention supplies the missing layer. A symbolic engine holds the KCC, priority-sector "
     "and interest-subvention rules as executable predicates, each resolving to a named RBI "
     "instrument. For every application it derives the controlling provision. Where a lender's "
     "model would refuse an entitled farmer on a ground the rules disallow, a constraint gate "
     "blocks the refusal before issuance and routes the case to mandatory human review. The "
     "outcome is written to an append-only ledger as a certificate that is hash-chained and "
     "signed, which a farmer, a grievance officer or an auditor can verify later without access "
     "to the lender's model. The same engine also reports breaches that survive an approval, "
     "such as collateral demanded below the statutory ceiling or interest charged above the "
     "concessional rate.")

# ---------------- objectives ----------------
H("Objective(s) of Invention")
num([
 "Encode the RBI Kisan Credit Card, Priority Sector Lending and Modified Interest Subvention "
 "provisions as executable predicates in which every clause resolves to a citable instrument, "
 "so a decision can be traced to the circular that governs it.",
 "Take the ground on which a lender's automated model refused an application and test that "
 "ground against the governing provision.",
 "Block a refusal that rests on an impermissible ground before it is issued, escalating the "
 "case to mandatory human review rather than explaining the refusal after the event.",
 "Detect breaches that persist alongside an approval, including a collateral demand below the "
 "Rs 2,00,000 ceiling and interest above the concessional rate.",
 "Issue a hash-chained, digitally signed compliance certificate that any party can verify "
 "offline, and rank a binding RBI direction above a state advisory where both bear on a case.",
])

# ---------------- working principle ----------------
H("Working Principle of the Invention (in brief)")
body("An application carries the applicant's category (owner cultivator, tenant farmer, oral "
     "lessee, share cropper, or a member of a self-help or joint-liability group), KCC "
     "registration, activity, landholding, income, existing obligations, requested amount, "
     "credit score, prior-default flag, whether collateral was demanded and the rate charged. A "
     "gradient-boosted model returns a default probability and, through its contribution "
     "vector, the feature that pushed hardest toward refusal. Those facts, the lender's "
     "decision and that ground are asserted into a SWI-Prolog knowledge base holding the "
     "encoded rules. The engine derives eligibility, priority-sector entitlement, "
     "collateral-free status, subvention eligibility and the effective rate, then the "
     "controlling provision and every breach that holds. Where the lender refused and the "
     "lawful outcome is not refusal, the refusal is marked unlawful, the gate substitutes the "
     "lawful outcome, and the unlawful refusal never leaves the system. The certificate "
     "authority then appends the record to a ledger, hashes it together with the previous "
     "record's hash, and signs the result with an Ed25519 key.")

figure("fig2_gate.png",
       "Figure 1. The gate. The same entitled farmer, refused on two different grounds. A "
       "permitted ground stands; an impermissible one is stopped before the refusal is issued.",
       6.2)

# ---------------- detail ----------------
H("Description of the Invention in Detail")
body("SYSTEM COMPONENTS:", 3)
for head, txt in [
 ("1. Neural risk model.",
  "A gradient-boosted classifier over tabular application features returns a default "
  "probability, and its contribution vector gives the leading ground for a refusal. The model "
  "is deliberately ordinary; it stands in for the lender's existing engine."),
 ("2. Symbolic entitlement engine.",
  "A SWI-Prolog rule base encodes the provisions as predicates including kcc_eligible/1, "
  "psl_entitled/1, collateral_free/1, subvention_eligible/1, effective_rate/2, violation/3 and "
  "controlling_clause/3. An instrument registry maps every clause identifier to a citable "
  "circular with its date and legal weight, so the engine emits a citation rather than a label. "
  "A wrapper asserts the facts, runs the queries, reads the derivation for an explanation "
  "trace, and retracts the facts so the engine is reusable."),
 ("3. Binding and constraint gate.",
  "Binding attaches the controlling provision together with the predicate, the observed value, "
  "the threshold and the margin. Where several breaches hold at once, the breach that concerns "
  "the decision under audit controls, while the others remain on the record. The gate compares "
  "the lender's decision with the lawful decision and enforces the latter."),
 ("4. Verifiable compliance certificate.",
  "Each decision becomes a payload holding the outcome, the provision, the citation and its "
  "legal weight, the predicate, the observed value and threshold, every breach, the redressal "
  "channel and the model version. The authority appends it to a ledger, links it by SHA-256 "
  "hash to the previous record, and signs the hash with an Ed25519 key."),
 ("5. Verification service.",
  "A verifier recomputes the hash from the certificate's own fields and checks the signature "
  "against the issuer's public key. A chain verifier re-walks the ledger and reports the first "
  "broken link. Neither needs the lender's model or data."),
 ("6. Application interface.",
  "A service exposes audit, verify and ledger-verify endpoints and serves a browser form. A "
  "caseworker enters an application, sees the outcome, the cited instrument and the "
  "certificate, and can run the verification and tamper checks in the browser."),
]:
    p = doc.add_paragraph(); p.paragraph_format.space_after = Pt(4)
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    r = p.add_run(head + " "); r.bold = True; r.font.size = Pt(10.5)
    p.add_run(txt).font.size = Pt(10.5)

figure("fig3_certificate.png",
       "Figure 2. Certificate integrity. Editing any field changes that record's hash, which "
       "invalidates its signature and breaks every link after it.", 6.4)

H("System Architecture Explanation")
body("Input: the application record together with the lender's automated decision.\n"
     "Layer 1, neural: default probability and the leading ground for refusal.\n"
     "Layer 2, symbolic: entitlement, effective rate, controlling provision and breaches, each "
     "carrying a citation and a legal weight.\n"
     "Layer 3, gate: an unlawful refusal is blocked and escalated to mandatory review.\n"
     "Layer 4, certificate: hash-chained and signed record in an append-only ledger.\n"
     "Layer 5, verification: per-certificate and whole-chain tamper checks.\n"
     "Layer 6, interface: audit and verification endpoints with a browser form.\n"
     "Deployment: a lender, a NABARD grievance desk or a district-level committee runs the "
     "auditor over live or contested decisions and hands the farmer a verifiable certificate.")

figure("fig1_architecture.png",
       "Figure 3. System architecture. The lender's decision enters at the left; what leaves at "
       "the right is a lawful outcome bound to a citable provision.", 6.4)

# ---------------- validation ----------------
H("Experimental Validation Results")
body("Validation runs on two tracks because they carry different weight. The first is a set of "
     "twelve cases written by hand from the text of the instruments, covering tenant farmers "
     "without title, collateral demanded above and below the ceiling, the lower subvention "
     "sub-ceiling for animal husbandry and fisheries, rate overcharge, prior default, high debt "
     "ratio, self-help group membership, and applicants outside the scheme. These are "
     "independent of the data generator, so the engine can fail them and a misreading of the "
     "rules would show. The second is a synthetic corpus of 5,000 applications with the lawful "
     "outcome and controlling provision recorded per row. Agreement there is a consistency "
     "check between two implementations of the same reading, not external validation, and is "
     "reported as such. No public loan-level KCC dataset exists; the next stage requires "
     "anonymised decision records through a lead bank or NABARD arrangement.")

H("Results and Observations")
res = doc.add_table(rows=1, cols=2); res.style = "Table Grid"
setc(res.rows[0].cells[0], "Measure", True); shade(res.rows[0].cells[0], "D9E2F3")
setc(res.rows[0].cells[1], "Result", True); shade(res.rows[0].cells[1], "D9E2F3")
for k, v in [
 ("Independent golden cases passed (hand-written from the instruments)", "12 of 12"),
 ("Controlling-provision binding accuracy", "100.0% (400/400)"),
 ("Priority-sector entitlement agreement with corpus labels", "100.0% (1000/1000)"),
 ("Collateral-free status agreement", "100.0% (1000/1000)"),
 ("Subvention eligibility agreement", "100.0% (1000/1000)"),
 ("Entitled thin-file farmers not left refused", "100.0% (240/240)"),
 ("Genuine refusals upheld (no over-protection)", "100.0% (479/479)"),
 ("Unlawful refusals blocked before issuance", "100.0% (128/128)"),
 ("Certificate tamper detection under field mutation", "100.0% (100/100)"),
 ("Divergence between the model ground and an assumed ground", "81.7% (402/492)"),
 ("Neural risk model, held-out AUC", "0.70"),
 ("Automated test suite", "28 of 28 passing"),
]:
    c = res.add_row().cells; setc(c[0], k); setc(c[1], v)
res.rows[0].cells[0].width = Inches(4.7); res.rows[0].cells[1].width = Inches(2.1)

body("", 3)
body("Two observations matter more than the headline percentages. First, the exact figures on "
     "entitlement and gating are deterministic rather than fitted. Compliance is not a "
     "prediction: where the facts are right the encoded provision decides the matter, so the "
     "engine is correct by construction. What the invention adds is a citable and verifiable "
     "record, not a higher accuracy score, and the moderate discriminative power of the neural "
     "model does not disturb the entitlement decision.")
body("Second, the divergence figure is a finding against the prototype and is reported "
     "deliberately. Taking the leading contribution of the model as the lender's ground for "
     "refusal is a convenience, and in 81.7 per cent of refusals that inferred ground differs "
     "from the one a simple reading of the file would assume. The measurement therefore shows "
     "that an inferred ground is too loose to rest a legal conclusion on. In deployment the "
     "lender's own recorded reason code should feed the same predicate, which the engine "
     "accepts without modification; the inferred ground is a stand-in used only where no "
     "recorded reason is available. The certificate also proves only that a record has not "
     "been altered since issue. It does not attest that the facts entered were true, and the "
     "trust model assumes the issuing key is held honestly.")

H("Technology Readiness Confirmation")
body("TRL 4, validated in the laboratory. The neural model, the symbolic engine with its "
     "instrument registry, the gate, the signed ledger and the verification service are "
     "implemented and exercised together, against both an independent case set and a synthetic "
     "corpus. Reaching TRL 5 requires anonymised live decision records and a field trial with a "
     "lead bank or a grievance desk.")

trl = doc.add_table(rows=2, cols=9); trl.style = "Table Grid"
labels = ["TRL 1", "TRL 2", "TRL 3", "TRL 4", "TRL 5", "TRL 6", "TRL 7", "TRL 8", "TRL 9"]
descs = ["Basic principles", "Concept formulated", "Proof of concept", "Validated in lab",
         "Validated in relevant env", "Demonstrated in relevant env", "Prototype in operation",
         "System qualified", "Proven in operation"]
for i in range(9):
    setc(trl.rows[0].cells[i], labels[i], True, 8)
    setc(trl.rows[1].cells[i], descs[i], size=7.5)
    if i == 3:
        shade(trl.rows[0].cells[i], "C6E0B4"); shade(trl.rows[1].cells[i], "E2EFDA")

H("What Aspect(s) of the Invention Need(s) Protection?")
num([
 "The method of testing the ground on which a machine-learning model refused a credit "
 "application against the statutory provision governing that ground, and identifying the "
 "controlling provision for the decision.",
 "The constraint gate that blocks an impermissible refusal of an entitled applicant before it "
 "is issued and substitutes the lawful outcome, as distinct from explaining the refusal after "
 "the event.",
 "The verifiable compliance certificate: a hash-chained, digitally signed record binding the "
 "outcome to a named instrument, its legal weight, the predicate and the observed margin, "
 "verifiable offline without access to the lender's model.",
 "The rule base with its instrument registry, in which every clause resolves to a citable "
 "circular with a date and a legal weight, and a binding direction outranks a state advisory.",
 "The detection of breaches that persist alongside an approval, including a collateral demand "
 "below the statutory ceiling and interest above the concessional rate.",
 "The system and apparatus combining the neural model, the entitlement engine, the gate and "
 "the certificate ledger for auditing agricultural credit decisions.",
])

H("India Patent Eligibility Note (Section 3(k) Analysis)")
body("Section 3(k) of the Patents Act, 1970 excludes a computer programme as such and a "
     "mathematical method. The claims here are directed to more than a programme or a score. "
     "The output is a cryptographically verifiable certificate whose integrity can be checked "
     "by a party holding neither the model nor the data, which is a concrete artifact rather "
     "than an abstraction, and the gate produces a technical effect by preventing a "
     "non-compliant decision from being issued at all. Claims should be drafted apparatus "
     "first, as a system comprising the entitlement engine with its instrument registry, the "
     "gate and the certificate authority, supported by a method claim reciting measurable "
     "outputs: the provision identifier, its legal weight, the observed value and threshold, "
     "the hash and the signature. On that drafting the invention answers the technical-effect "
     "test in the Office guidelines on computer-related inventions and falls outside the "
     "exclusion. The distinction from the law-as-logic prior art should be stated in the "
     "specification rather than left to the examiner: those systems reason about an applicant "
     "from supplied facts, whereas this one adjudicates another system's automated decision "
     "and produces a verifiable instrument of that adjudication.")

body("", 4)
center("END OF INVENTION DISCLOSURE DOCUMENT", 9.5, False, GREY, 2)

out = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_OUT
doc.save(out)
print("SAVED:", out)
