# ============================== COVER PAGE ==================================
C = WD_ALIGN_PARAGRAPH.CENTER
TITLE = ("KisanCert: A Neuro-Symbolic Entitlement-Compliance Auditor for "
         "Indian Agricultural Credit")
STUDENT, REGNO = "HARIHARAN S", "22MIS0340"
GUIDE, DESIG = "Dr. Priya V", "Assistant Professor Senior Grade"

def cover(page_two=False):
    P(TITLE, bold=True, size=18, align=C, space_before=36, space_after=14, line=1.3)
    P("SWE3004 – Software Design and Development Project", bold=True, size=16,
      align=C, space_after=30, line=1.3)
    P("Submitted in partial fulfillment of the requirements for the degree of",
      size=13, align=C, space_after=12)
    P("Master of Technology in Software Engineering", bold=True, size=17,
      align=C, space_after=6)
    P("in", size=14, align=C, space_after=6)
    P("Department of Software and Systems Engineering", bold=True, size=15,
      align=C, space_after=26)
    P("by", size=13, align=C, space_after=10)
    P(STUDENT, bold=True, size=16, align=C, space_after=4)
    P(REGNO, bold=True, size=15, align=C, space_after=26)
    P("Under the guidance of", size=13, align=C, space_after=8)
    P(GUIDE, bold=True, size=15, align=C, space_after=3)
    P(DESIG, size=13, align=C, space_after=3)
    P("Department of Software and Systems Engineering", size=13, align=C,
      space_after=30)
    P("School of Computer Science Engineering and Information Systems",
      bold=True, size=12.5, align=C, space_after=4)
    P("VIT, Vellore", bold=True, size=12.5, align=C, space_after=24)
    P("October, 2026", size=12.5, align=C, space_after=0)

cover(); PAGEBREAK()
cover(page_two=True); PAGEBREAK()

# ============================== DECLARATION =================================
P("DECLARATION", bold=True, size=14, align=C, caps=True, space_after=20)
RICH([("I hereby declare that the SWE3004 – Software Design and "
       "Development Project entitled ", False),
      (f"“{TITLE}”", True),
      (" submitted by me, for the award of the degree of Master of Technology "
       "in Software Engineering to VIT is a record of bonafide work carried "
       "out by me under the supervision of ", False),
      (GUIDE + ".", True)], space_after=14, indent=True)
P("I further declare that the work reported in this project has not been "
  "submitted and will not be submitted, either in part or in full, for the "
  "award of any other degree or diploma in this institute or any other "
  "institute or university.", space_after=40, indent=True)
P("Place: Vellore", align=WD_ALIGN_PARAGRAPH.LEFT, space_after=4)
P("Date:", align=WD_ALIGN_PARAGRAPH.LEFT, space_after=50)
P("Signature of the Candidate", bold=True, align=WD_ALIGN_PARAGRAPH.RIGHT,
  space_after=4)
P(f"{STUDENT}  ({REGNO})", align=WD_ALIGN_PARAGRAPH.RIGHT, space_after=0)
PAGEBREAK()

# ============================== CERTIFICATE =================================
P("CERTIFICATE", bold=True, size=14, align=C, caps=True, space_after=20)
RICH([("This is to certify that the SWE3004 – Software Design and "
       "Development Project entitled ", False),
      (f"“{TITLE}”", True),
      (" submitted by ", False), (f"{STUDENT} ({REGNO})", True),
      (", School of Computer Science Engineering and Information Systems, VIT, "
       "for the award of the degree of Master of Technology in Software "
       "Engineering, is a record of bonafide work carried out by him under my "
       "supervision during the period 01.07.2026 to 31.10.2026, as per the VIT "
       "code of academic and research ethics.", False)],
     space_after=14, indent=True)
P("The contents of this report have not been submitted and will not be "
  "submitted either in part or in full, for the award of any other degree or "
  "diploma in this institute or any other institute or university. The project "
  "report fulfills the requirements and regulations of the University and in my "
  "opinion meets the necessary standards for submission.", space_after=36,
  indent=True)
P("Place: Vellore", align=WD_ALIGN_PARAGRAPH.LEFT, space_after=4)
P("Date:", align=WD_ALIGN_PARAGRAPH.LEFT, space_after=46)
P("Signature of the Guide", bold=True, align=WD_ALIGN_PARAGRAPH.LEFT,
  space_after=3)
P(f"{GUIDE}, {DESIG}", align=WD_ALIGN_PARAGRAPH.LEFT, space_after=44)
p = P(align=WD_ALIGN_PARAGRAPH.LEFT, space_after=46)
_run(p, "Internal Examiner", bold=True); _run(p, "\t\t\t\t")
_run(p, "External Examiner", bold=True)
P("Head of the Department", bold=True, align=C, space_after=3)
P("Department of Software and Systems Engineering", align=C, space_after=0)
PAGEBREAK()

# ============================ ACKNOWLEDGEMENT ===============================
P("ACKNOWLEDGEMENT", bold=True, size=14, align=C, caps=True, space_after=20)
P(f"It is my pleasure to express with a deep sense of gratitude to my project "
  f"guide {GUIDE}, {DESIG}, Department of Software and Systems Engineering, "
  f"School of Computer Science Engineering and Information Systems, VIT, for "
  f"her constant guidance, continual encouragement and understanding. More "
  f"than anything else, she taught me to let the evidence lead, and to write "
  f"down what the system does rather than what I hoped it would do.",
  indent=True, space_after=12)
P("I would like to express my heartfelt gratitude to Honourable Chancellor "
  "Dr. G. Viswanathan; respected Vice Presidents Mr. Sankar Viswanathan, "
  "Dr. Sekar Viswanathan, Mr. G. V. Selvam; Vice Chancellor and Pro-Vice "
  "Chancellor of VIT, Vellore, for providing an environment in which an "
  "undergraduate project could be taken as far as this one went.",
  indent=True, space_after=12)
P("My whole-hearted thanks to Dean Dr. Daphne Lopez, School of Computer "
  "Science Engineering and Information Systems, and to the Head of the "
  "Department of Software and Systems Engineering, for the facilities and the "
  "freedom extended to me through the course of this work.",
  indent=True, space_after=12)
P("I am grateful to the Reserve Bank of India, the National Statistical "
  "Office and the Ministry of Agriculture and Farmers Welfare, whose "
  "circulars, survey reports and census tables are published openly. This "
  "project would not have been possible on invented data, and it did not have "
  "to be.", indent=True, space_after=12)
P("It is indeed a pleasure to thank my parents and friends, who persuaded and "
  "encouraged me to take up and complete this work.", indent=True,
  space_after=34)
P("Place: Vellore", align=WD_ALIGN_PARAGRAPH.LEFT, space_after=4)
p = P(align=WD_ALIGN_PARAGRAPH.LEFT, space_after=0)
_run(p, "Date:"); _run(p, "\t\t\t\t\t\t"); _run(p, STUDENT, bold=True)
PAGEBREAK()

# ========================== EXECUTIVE SUMMARY ===============================
P("EXECUTIVE SUMMARY", bold=True, size=14, align=C, caps=True, space_after=20)
P("Indian banking law already protects the smallest farmers. The Reserve Bank "
  "of India's Master Circular on the Kisan Credit Card Scheme covers tenant "
  "farmers, oral lessees and share croppers by name; collateral is barred "
  "below a stated ceiling and a concessional rate is payable. Yet the National "
  "Sample Survey 77th round, covering 58,035 rural households, records that a "
  "cultivator holding under one-hundredth of a hectare draws 28.0 per cent of "
  "credit from institutional sources against 80.5 per cent for a holder of "
  "four to ten hectares. The gap is not in the rule. No mechanism checks "
  "whether an individual refusal obeyed the rule in force on the day it was "
  "taken.", indent=False, space_after=12)
P("KisanCert is a neuro-symbolic compliance auditor that closes that gap. A "
  "gradient-boosted model stands in for the lender's risk engine; a rule base "
  "in SWI-Prolog encodes fourteen dated RBI instruments; and a one-directional "
  "gate can stop a refusal resting on an impermissible ground but can never "
  "create one. Each assessment is bound to a citable provision and written to "
  "a hash-chained, Ed25519-signed ledger that any party can verify offline. "
  "Because every instrument carries its validity window, a decision is judged "
  "against the law of its own date and reproduces byte for byte afterwards.",
  indent=True, space_after=12)
P("Evaluation rests on published government data throughout. Twenty-two golden "
  "cases written by hand from circular text pass, tamper detection is 100 per "
  "cent over 100 mutations, and the governing provision is correct at all 53 "
  "registry boundaries. Twenty-four defects were found and fixed, four sharing "
  "one pattern: a silent fallback where a refusal was required.",
  indent=True, space_after=0)
PAGEBREAK()

# ================================ CONTENTS ==================================
P("CONTENTS", bold=True, size=14, align=C, caps=True, space_after=16)

def toc_row(label, page, *, bold=False, left=0.0):
    p = d.add_paragraph()
    f = p.paragraph_format
    f.line_spacing = 1.5; f.space_after = Pt(2); f.left_indent = Inches(left)
    f.tab_stops.add_tab_stop(Inches(5.3), 2, 1)        # right-aligned, dotted
    _run(p, label, bold=bold)
    _run(p, "\t" + page, bold=bold)

toc_row("Acknowledgement", "iv")
toc_row("Executive Summary", "v")
toc_row("List of Figures", "viii")
toc_row("List of Tables", "ix")
toc_row("List of Abbreviations", "x")
toc_row("Symbols and Notations", "xi")
P("", space_after=6, line=1.0)
CONTENTS = [
 ("1", "INTRODUCTION", "1", [
    ("1.1", "Background", "1"), ("1.2", "Objective", "4"),
    ("1.3", "Motivation", "6"), ("1.4", "Scope of the Work", "8"),
    ("1.5", "Organisation of the Report", "9")]),
 ("2", "LITERATURE REVIEW", "10", [
    ("2.1", "Law as Executable Logic", "10"),
    ("2.2", "Neuro-Symbolic Integration", "13"),
    ("2.3", "Explanation and Algorithmic Accountability", "15"),
    ("2.4", "Agricultural Credit Exclusion in India", "17"),
    ("2.5", "Findings of the Survey", "19"),
    ("2.6", "The Gap Identified", "22")]),
 ("3", "DESIGN APPROACH AND DETAILS", "24", [
    ("3.1", "Design Approach", "24"),
    ("3.2", "Materials and Methods", "28"),
    ("3.3", "Codes and Standards", "33"),
    ("3.4", "Constraints, Alternatives and Tradeoffs", "35")]),
 ("4", "SCHEDULE, TASKS AND MILESTONES", "40", [
    ("4.1", "Work Breakdown", "40"), ("4.2", "Milestones and Evidence", "42"),
    ("4.3", "Risk Register", "44")]),
 ("5", "SYSTEM IMPLEMENTATION", "46", [
    ("5.1", "Layer 1 — Ground Resolution", "46"),
    ("5.2", "Layer 2 — The Dated Instrument Registry", "49"),
    ("5.3", "Layer 3 — The One-Directional Gate", "53"),
    ("5.4", "Layer 4 — The Certificate Ledger", "55"),
    ("5.5", "Layer 5 — Verification", "58"),
    ("5.6", "Layer 6 — Interfaces", "60")]),
 ("6", "PROJECT DEMONSTRATION", "63", [
    ("6.1", "Running the System", "63"),
    ("6.2", "The Flagship Case", "64"),
    ("6.3", "The Same Facts on Two Dates", "66"),
    ("6.4", "Tamper Detection", "68"),
    ("6.5", "The Farmer's Certificate", "69")]),
 ("7", "RESULT AND DISCUSSION", "71", [
    ("7.1", "Evaluation Design", "71"),
    ("7.2", "Results by Track", "73"),
    ("7.3", "Defects Found and Fixed", "78"),
    ("7.4", "Discussion", "82"),
    ("7.5", "Limitations", "85")]),
 ("8", "SUMMARY", "88", []),
]
for num, title, pg, subs in CONTENTS:
    toc_row(f"{num}.  {title}", pg, bold=True)
    for sn, st, sp in subs:
        toc_row(f"{sn}  {st}", sp, left=0.35)
P("", space_after=4, line=1.0)
toc_row("REFERENCES", "91", bold=True)
toc_row("APPENDIX A", "95", bold=True)
PAGEBREAK()

# ===================== LISTS OF FIGURES AND TABLES ==========================
# Filled after the chapters are built; placeholders are replaced at the end.
LOF_ANCHOR = P("@@LIST_OF_FIGURES@@", space_after=0)
PAGEBREAK()
LOT_ANCHOR = P("@@LIST_OF_TABLES@@", space_after=0)
PAGEBREAK()

# ========================= LIST OF ABBREVIATIONS ============================
P("LIST OF ABBREVIATIONS", bold=True, size=14, align=C, caps=True,
  space_after=18)
ABBR = [
 ("AgCensus", "Agriculture Census of India"),
 ("API", "Application Programming Interface"),
 ("AUC", "Area Under the Receiver Operating Characteristic Curve"),
 ("CRI", "Computer Related Inventions"),
 ("CVD", "Colour Vision Deficiency"),
 ("DTI", "Debt to Income ratio"),
 ("Ed25519", "Edwards-curve Digital Signature Algorithm, Curve25519"),
 ("FIDD", "Financial Inclusion and Development Department, RBI"),
 ("IDF", "Invention Disclosure Form"),
 ("JLG", "Joint Liability Group"),
 ("KCC", "Kisan Credit Card"),
 ("LEC", "Loan Eligibility Card"),
 ("MISS", "Modified Interest Subvention Scheme"),
 ("NABARD", "National Bank for Agriculture and Rural Development"),
 ("NSS", "National Sample Survey"),
 ("NSSO", "National Statistical Office"),
 ("PSL", "Priority Sector Lending"),
 ("RB-IOS", "Reserve Bank Integrated Ombudsman Scheme"),
 ("RBI", "Reserve Bank of India"),
 ("SHAP", "SHapley Additive exPlanations"),
 ("SHG", "Self Help Group"),
 ("SLBC", "State Level Bankers' Committee"),
 ("SMF", "Small and Marginal Farmer"),
 ("SHA-256", "Secure Hash Algorithm, 256-bit digest"),
 ("TF-IDF", "Term Frequency – Inverse Document Frequency"),
 ("TRL", "Technology Readiness Level"),
 ("XGBoost", "Extreme Gradient Boosting"),
]
for a, full in ABBR:
    p = d.add_paragraph()
    f = p.paragraph_format
    f.line_spacing = 1.5; f.space_after = Pt(1)
    f.tab_stops.add_tab_stop(Inches(1.5))
    _run(p, a, bold=True); _run(p, "\t" + full)
PAGEBREAK()

# ========================= SYMBOLS AND NOTATIONS ============================
P("SYMBOLS AND NOTATIONS", bold=True, size=14, align=C, caps=True,
  space_after=18)
SYMS = [
 ("D", "the decision date of the lending decision under audit"),
 ("I", "an instrument in the registry, carrying a validity window"),
 ("[f, u)", "the window during which an instrument is in force; f inclusive, "
            "u exclusive"),
 ("w(I)", "the legal weight of instrument I: binding, advisory or policy"),
 ("g", "the ground recorded by the lender for a refusal"),
 ("C(D)", "the clause in force for a given family on date D"),
 ("H(·)", "the SHA-256 digest function"),
 ("hₙ", "the hash of the n-th certificate in the ledger"),
 ("σₙ", "the Ed25519 signature over the n-th signed payload"),
 ("τ", "the confidence floor below which the text classifier abstains"),
 ("p̂", "the probability of default returned by the risk model"),
]
for s_, meaning in SYMS:
    p = d.add_paragraph()
    f = p.paragraph_format
    f.line_spacing = 1.5; f.space_after = Pt(1)
    f.tab_stops.add_tab_stop(Inches(1.3))
    _run(p, s_, bold=True); _run(p, "\t" + meaning)
