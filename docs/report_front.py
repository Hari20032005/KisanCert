# ============================== COVER PAGE ==================================
C = WD_ALIGN_PARAGRAPH.CENTER
TITLE = ("KisanCert: A Neuro-Symbolic Entitlement-Compliance Auditor for "
         "Indian Agricultural Credit")
STUDENT, REGNO = "HARIHARAN S", "22MIS0340"
GUIDE, DESIG = "Dr. Priya V", "Assistant Professor Senior Grade"

def cover(page_two=False):
    P(TITLE, bold=True, size=18, align=C, space_before=18, space_after=10, line=1.15)
    P("SWE3004 – Software Design and Development Project", bold=True, size=16,
      align=C, space_after=22, line=1.15)
    P("Submitted in partial fulfillment of the requirements for the degree of",
      italic=True, size=13, align=C, space_after=10)
    P("Master of Technology in Software Engineering", bold=True, size=18,
      align=C, space_after=6)
    P("in", size=14, align=C, space_after=4)
    P("Department of Software and Systems Engineering", bold=True, size=16,
      align=C, space_after=18)
    P("by", italic=True, size=13, align=C, space_after=8)
    P(STUDENT, bold=True, size=15, align=C, space_after=2)
    P(REGNO, bold=True, size=15, align=C, space_after=18)
    P("Under the guidance of", bold=True, size=14, align=C, space_after=6)
    P(GUIDE, bold=True, size=15, align=C, space_after=2)
    P(DESIG, size=13, align=C, space_after=2)
    P("Department of Software and Systems Engineering", size=12, align=C,
      space_after=16)
    P("School of Computer Science Engineering and Information Systems",
      bold=True, size=11.5, align=C, space_after=3)
    P("VIT, Vellore", bold=True, size=11.5, align=C, space_after=6)
    logo = d.add_paragraph()
    logo.alignment = C
    logo.paragraph_format.line_spacing = 1.0
    logo.paragraph_format.space_after = Pt(10)
    logo.add_run().add_picture(os.path.join(PROJ, "docs", "vit_logo.jpeg"),
                               width=Inches(2.4))
    P("October, 2026", size=12, align=C, space_after=0)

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
BM(P("ACKNOWLEDGEMENT", bold=True, size=14, align=C, caps=True, space_after=20), "tocfmack")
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
  "Chancellor of VIT, Vellore, for providing an environment in which a "
  "student project could be taken as far as this one went.",
  indent=True, space_after=12)
P("My whole-hearted thanks to Dean Dr. Daphne Lopez, School of Computer "
  "Science Engineering and Information Systems; to the Head of the Department "
  "of Software and Systems Engineering, Dr. Thanapal P; to the MTech Software "
  "Engineering Project Coordinators, Dr. Thilagavathi M and Dr. Brijendra "
  "Singh; to the SCORE School Project Coordinator, Dr. Karthikeyan P; and to "
  "all faculty and staff, for the facilities and the freedom extended to me "
  "through the course of this work.",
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
BM(P("Executive Summary", bold=True, size=14, align=C, space_after=20), "tocfmexec")
P("Indian banking law protects the smallest farmers: the Reserve Bank of "
  "India's Master Circular on the Kisan Credit Card Scheme covers tenant "
  "farmers, oral lessees and share croppers by name. Yet the National Sample "
  "Survey 77th round shows a cultivator holding under one-hundredth of a "
  "hectare drawing 28.0 per cent of credit from institutions, against 80.5 per "
  "cent for a holder of four to ten hectares. Nothing checks whether a refusal "
  "obeyed the rule in force on the day it was taken.", indent=False,
  space_after=12)
P("KisanCert, a neuro-symbolic compliance auditor, closes that gap. A "
  "gradient-boosted model stands in for the lender's risk engine; an SWI-Prolog "
  "rule base encodes fourteen dated RBI instruments; a one-directional gate can "
  "stop an unlawful refusal but cannot create one. Each assessment is bound to "
  "a citable provision and written to a hash-chained, Ed25519-signed ledger "
  "that a holder of the issuer's public key can verify. A decision is judged "
  "against the law of its own date.", indent=True, space_after=12)
P("Twenty-two hand-written golden cases pass, the right provision governs at "
  "all 53 registry boundaries, and 717 automated tests pass. Twenty-five "
  "defects were found and fixed, including a shared-engine race, a "
  "certificate-forgery path and a request that could freeze the service.",
  indent=True, space_after=0)
PAGEBREAK()

# ================================ CONTENTS ==================================
BM(P("CONTENTS", bold=True, size=14, align=C, caps=True, space_after=16), "tocfmtoc")

# The Contents is generated from the headings and their measured pages; see
# fill_contents() in build_report.py.
CONTENTS_ANCHOR = P("@@CONTENTS@@", space_after=0)
PAGEBREAK()

# ===================== LISTS OF FIGURES AND TABLES ==========================
# Filled after the chapters are built; placeholders are replaced at the end.
LOF_ANCHOR = P("@@LIST_OF_FIGURES@@", space_after=0)
PAGEBREAK()
LOT_ANCHOR = P("@@LIST_OF_TABLES@@", space_after=0)
PAGEBREAK()

# ========================= LIST OF ABBREVIATIONS ============================
BM(P("List of Abbreviations", bold=True, size=14, align=C, space_after=18),
  "tocfmabbr")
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
 ("JSON", "JavaScript Object Notation"),
 ("KCC", "Kisan Credit Card"),
 ("LEC", "Loan Eligibility Card"),
 ("MISS", "Modified Interest Subvention Scheme"),
 ("NABARD", "National Bank for Agriculture and Rural Development"),
 ("NSS", "National Sample Survey"),
 ("NSSO", "National Statistical Office"),
 ("PSL", "Priority Sector Lending"),
 ("RB-IOS", "Reserve Bank Integrated Ombudsman Scheme"),
 ("RBI", "Reserve Bank of India"),
 ("RFC", "Request for Comments (Internet Engineering Task Force)"),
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
    _run(p, a); _run(p, "\t" + full)
PAGEBREAK()

# ========================= SYMBOLS AND NOTATIONS ============================
BM(P("Symbols and Notations", bold=True, size=14, align=C, space_after=18),
  "tocfmsym")
SYMS = [
 ("D", "the decision date of the lending decision under audit"),
 ("I", "an instrument in the registry, carrying a validity window"),
 ("F", "a clause family: the successive versions of one rule"),
 ("f_{I}, u_{I}", "the date from which instrument I is in force (inclusive) and the "
                  "date until which (exclusive; open if there is none)"),
 ("I^{*}", "the instrument of a family that governs on date D"),
 ("C(D)", "the clause in force for a family on date D: the clause I^{*} carries"),
 ("w(I)", "the legal weight of instrument I: binding, advisory or policy"),
 ("g", "the ground on which a refusal rests, recorded by the lender or resolved "
       "by the system"),
 ("x", "the lender's free text accompanying a refusal"),
 ("ĉ", "the ground class the text classifier ranks first"),
 ("G", "the grounds the classifier may act on: landholding and credit_score"),
 ("P(c | x)", "the probability the classifier assigns to class c given the text x"),
 ("τ", "the confidence floor below which the text classifier abstains"),
 ("p̂", "the probability of default returned by the risk model"),
 ("n", "the position of a record in the ledger, its sequence number"),
 ("a_{n}, t_{n}, π_{n}", "the application identifier, issue time and payload of record n"),
 ("canon(·)", "the canonical JSON encoding: sorted keys, no insignificant whitespace"),
 ("H(·)", "the SHA-256 digest function"),
 ("h_{n}", "the hash of the n-th certificate in the ledger"),
 ("sk, pk", "the issuer's Ed25519 signing key and public key"),
 ("σ_{n}", "the Ed25519 signature over the hash of the n-th certificate"),
]
for s_, meaning in SYMS:
    p = d.add_paragraph()
    f = p.paragraph_format
    f.line_spacing = 1.5; f.space_after = Pt(1)
    f.tab_stops.add_tab_stop(Inches(1.5))
    f.left_indent = Inches(1.5); f.first_line_indent = Inches(-1.5)
    SYMRUNS(p, s_, bold=True); SYMRUNS(p, "\t" + meaning)
